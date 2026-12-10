"""r174: 실시간 빈티지로 다시 잰 낙폭 90분위 예측 (r030 재검).

사전등록 projects/recession/prereg.md ## r174. 잠근 문턱만 쓴다.
y_t = 향후 12개월 B0 최대낙폭(%). M1 = 절편 + vol12 + ddpeak.
M2_rt = M1 + [spread, cape, dunemp_rt, ipyoy_rt]. 뒤 둘은 원점 월말 빈티지 값.
판정량 f = 1 - PL(M2_rt)/PL(M1), tau 0.90.
"""
import csv
import datetime as dt
import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
RAW = os.path.join(ROOT, "data", "raw")
R27 = os.path.join(ROOT, "projects", "recession", "experiments", "r027")
sys.path.insert(0, R27)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R27RUN = load("r027run", os.path.join(R27, "run.py"))

MIN_TRAIN = 240
TAU = 0.90
BLOCK = 18
REPS = 2000
SEED = 174001
ORIGIN_START = "1970-01"
ORIGIN_END = "2024-09"


def mk(code):
    y, m = code.split("-")
    return int(y) * 12 + int(m) - 1


def ym(k):
    return "%04d-%02d" % (k // 12, k % 12 + 1)


def daynum(s):
    d = dt.date.fromisoformat(s)
    return d.toordinal()


def month_end_day(k):
    y, m = k // 12, k % 12 + 1
    if m == 12:
        nxt = dt.date(y + 1, 1, 1)
    else:
        nxt = dt.date(y, m + 1, 1)
    return (nxt - dt.timedelta(days=1)).toordinal()


def month_mid_day(k):
    return dt.date(k // 12, k % 12 + 1, 15).toordinal()


def pinball(y, q, tau=TAU):
    u = y - q
    return np.where(u >= 0, tau * u, (tau - 1.0) * u)


def fit_q(y, X):
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ b
    return b, float(np.quantile(e, TAU))


def indpro_vintages():
    """{obs_k: [(rs_day, re_day, value), ...]} — 값 없음('.') 행은 버린다."""
    out = {}
    with open(os.path.join(RAW, "indpro_alfred_vintages.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            v = r["value"].strip()
            if v in ("", "."):
                continue
            try:
                val = float(v)
            except ValueError:
                continue
            k = mk(r["observation_date"][:7])
            out.setdefault(k, []).append(
                (daynum(r["realtime_start"]), daynum(r["realtime_end"]), val))
    for k in out:
        out[k].sort()
    return out


def unrate_vintages():
    """(obs_k 목록, 빈티지 일자 배열, 행렬) — 넓은 형식 CSV."""
    with open(os.path.join(RAW, "unrate_alfred_vintages_20261116.csv"), encoding="utf-8") as fh:
        rd = csv.reader(fh)
        head = next(rd)
        vdays = np.array([daynum("%s-%s-%s" % (c.split("_")[1][:4], c.split("_")[1][4:6],
                                               c.split("_")[1][6:8])) for c in head[1:]])
        obs, mat = [], []
        for row in rd:
            if not row or not row[0]:
                continue
            obs.append(mk(row[0][:7]))
            vals = []
            for c in row[1:]:
                c = c.strip()
                vals.append(np.nan if c in ("", ".") else float(c))
            mat.append(vals)
    return obs, vdays, np.array(mat, dtype=float)


def pick_col(vdays, v):
    j = int(np.searchsorted(vdays, v, side="right") - 1)
    return j


def look_indpro(idx, o_k, v):
    for rs, re_, val in idx.get(o_k, []):
        if rs <= v <= re_:
            return val
    return np.nan


def rt_series(month, vday_fn):
    n = len(month)
    ip = indpro_vintages()
    uobs, uvdays, umat = unrate_vintages()
    upos = {k: i for i, k in enumerate(uobs)}
    dU = np.full(n, np.nan)
    dIP = np.full(n, np.nan)
    for i in range(n):
        v = vday_fn(month[i])
        j = pick_col(uvdays, v)
        if j < 0:
            continue
        k1, k13 = month[i] - 1, month[i] - 13
        if k1 in upos and k13 in upos:
            a = umat[upos[k1], j]
            b = umat[upos[k13], j]
            if np.isfinite(a) and np.isfinite(b):
                dU[i] = a - b
        a = look_indpro(ip, k1, v)
        b = look_indpro(ip, k13, v)
        if np.isfinite(a) and np.isfinite(b) and b > 0:
            dIP[i] = 100.0 * (a / b - 1.0)
    return dU, dIP


def losses(month, y, X0list, X1, X2list, origins):
    """M0 상수, M1, M2들 — 원점별 핀볼 손실. X2list는 (손실열, 예측열) 쌍 목록."""
    L0, L1, L2 = [], [], {k: [] for k in X2list}
    qs = {k: [] for k in X2list}
    q1 = []
    ys = []
    for i in origins:
        tr = slice(0, i)
        ytr = y[tr]
        q0 = float(np.quantile(ytr, TAU))
        b1, e1 = fit_q(ytr, X1[tr])
        p1 = float(X1[i] @ b1) + e1
        L0.append(float(pinball(y[i], q0)))
        L1.append(float(pinball(y[i], p1)))
        q1.append(p1)
        for key, X2 in X2list.items():
            b2, e2 = fit_q(ytr, X2[tr])
            p2 = float(X2[i] @ b2) + e2
            L2[key].append(float(pinball(y[i], p2)))
            qs[key].append(p2)
        ys.append(y[i])
    return (np.array(L0), np.array(L1),
            {k: np.array(v) for k, v in L2.items()},
            np.array(ys), np.array(q1), {k: np.array(v) for k, v in qs.items()})


def boot_p(L2, L1, block=BLOCK, reps=REPS, seed=SEED):
    m = len(L2)
    nb = int(np.ceil(m / block))
    rng = np.random.default_rng(seed)
    d = L2 - L1
    fs = np.empty(reps)
    for r in range(reps):
        starts = rng.integers(0, m - block + 1, nb)
        ii = np.concatenate([np.arange(s, s + block) for s in starts])[:m]
        fs[r] = -d[ii].mean() / L1[ii].mean()
    return float(np.mean(fs <= 0.0)), float(np.quantile(fs, .05)), float(np.quantile(fs, .50))


def build():
    d = R27RUN.build()
    month = d["month"]
    dU, dIP = rt_series(month, month_end_day)
    dU15, dIP15 = rt_series(month, month_mid_day)
    return d, dU, dIP, dU15, dIP15


def main():
    d, dU, dIP, dU15, dIP15 = build()
    month = d["month"]
    y = d["y"]
    vol12 = d["vol12"]
    ddpeak = d["ddpeak"]
    spread = d["spread"]
    cape = d["cape"]
    dunemp = d["dunemp"]
    ipyoy = d["ipyoy"]

    n = len(month)
    ok = np.isfinite(np.column_stack(
        [y, vol12, ddpeak, spread, cape, dunemp, ipyoy, dU, dIP])).all(1)
    idx = np.flatnonzero(ok)
    month_i = month[idx]
    y_i = y[idx]
    one = np.ones((len(idx), 1))
    X1 = np.column_stack([one, vol12[idx], ddpeak[idx]])
    X2_fin = np.column_stack([X1, spread[idx], cape[idx], dunemp[idx], ipyoy[idx]])
    X2_rt = np.column_stack([X1, spread[idx], cape[idx], dU[idx], dIP[idx]])
    X2_rt2 = np.column_stack([X1, dU[idx], dIP[idx]])
    X2_rt15 = np.column_stack([X1, spread[idx], cape[idx], dU15[idx], dIP15[idx]])

    k0, k1 = mk(ORIGIN_START), mk(ORIGIN_END)
    origins = [i for i in range(len(idx)) if k0 <= month_i[i] <= k1 and i >= MIN_TRAIN]

    L0, L1, L2, ys, q1, qs = losses(
        month_i, y_i, None, X1,
        {"fin": X2_fin, "rt": X2_rt, "rt2": X2_rt2}, origins)

    # 공표 지연 스트레스(t월 15일 빈티지)는 자기 표본으로 따로 잰다.
    ok15 = ok & np.isfinite(dU15) & np.isfinite(dIP15)
    idx15 = np.flatnonzero(ok15)
    one15 = np.ones((len(idx15), 1))
    X1_15 = np.column_stack([one15, vol12[idx15], ddpeak[idx15]])
    X2_15 = np.column_stack([X1_15, spread[idx15], cape[idx15], dU15[idx15], dIP15[idx15]])
    month_15 = month[idx15]
    origins15 = [i for i in range(len(idx15)) if k0 <= month_15[i] <= k1 and i >= MIN_TRAIN]
    _L0, _L1, _L2, _ys, _q1, _qs = losses(
        month_15, y[idx15], None, X1_15, {"rt15": X2_15}, origins15)

    def f_of(a, b):
        return float(1.0 - a.mean() / b.mean())

    f_rt = f_of(L2["rt"], L1)
    f0_rt = f_of(L2["rt"], L0)
    f_fin = f_of(L2["fin"], L1)
    f_rt_vs_fin = f_of(L2["rt"], L2["fin"])
    f_rt2 = f_of(L2["rt2"], L1)
    f_rt15 = f_of(_L2["rt15"], _L1)

    p_rt, q05, q50 = boot_p(L2["rt"], L1)
    p_rt2, _, _ = boot_p(L2["rt2"], L1, seed=SEED + 2)
    p_rt15, _, _ = boot_p(_L2["rt15"], _L1, seed=SEED + 3)
    p_fin, _, _ = boot_p(L2["fin"], L1, seed=SEED + 4)

    m = len(origins)
    half = m // 2
    fh = [f_of(L2["rt"][:half], L1[:half]), f_of(L2["rt"][half:], L1[half:])]
    fh0 = [f_of(L2["rt"][:half], L0[:half]), f_of(L2["rt"][half:], L0[half:])]
    fh_fin = [f_of(L2["fin"][:half], L1[:half]), f_of(L2["fin"][half:], L1[half:])]

    cond = {
        "f_positive": bool(f_rt > 0),
        "boot_p_below_05": bool(p_rt < .05),
        "halves_positive": bool(all(v > 0 for v in fh)),
        "f0_positive": bool(f0_rt > 0),
    }
    core = cond["f_positive"] and cond["f0_positive"]
    soft = cond["boot_p_below_05"] and cond["halves_positive"]
    verdict = "정보 있음" if (core and soft) else ("미확정" if core else "정보 없음")

    # 지속성: 손실 차의 1차 자기상관
    dL = L2["rt"] - L1
    rho1 = float(np.corrcoef(dL[:-1], dL[1:])[0, 1])

    # 개정 폭: 실시간과 최종값 차이
    rev = {
        "dunemp_mean_abs_diff": float(np.nanmean(np.abs(dU[idx] - dunemp[idx]))),
        "dunemp_frac_diff_gt_0.05": float(np.mean(np.abs(dU[idx] - dunemp[idx]) > 0.05)),
        "ipyoy_mean_abs_diff": float(np.nanmean(np.abs(dIP[idx] - ipyoy[idx]))),
        "ipyoy_frac_diff_gt_0.2": float(np.mean(np.abs(dIP[idx] - ipyoy[idx]) > 0.2)),
        "dunemp15_mean_abs_diff": float(np.nanmean(np.abs(dU15[idx] - dunemp[idx]))),
        "ipyoy15_mean_abs_diff": float(np.nanmean(np.abs(dIP15[idx] - ipyoy[idx]))),
    }

    out = {
        "experiment": "r174",
        "tau": TAU,
        "sample_start": ym(month_i[0]),
        "sample_end": ym(month_i[-1]),
        "origin_start": ym(month_i[origins[0]]),
        "origin_end": ym(month_i[origins[-1]]),
        "n_origins": int(m),
        "train_min": MIN_TRAIN,
        "window_end_target": ym(int(month_i[-1]) + 12),
        "y_mean_eval": float(ys.mean()),
        "pinball_M0": float(L0.mean()),
        "pinball_M1": float(L1.mean()),
        "pinball_M2_rt": float(L2["rt"].mean()),
        "pinball_M2_fin": float(L2["fin"].mean()),
        "f": f_rt,
        "f0": f0_rt,
        "f_final": f_fin,
        "f_rt_vs_final": f_rt_vs_fin,
        "f_rt2": f_rt2,
        "f_rt15": f_rt15,
        "n_origins_rt15": int(len(origins15)),
        "origin15_start": ym(month_15[origins15[0]]) if origins15 else None,
        "boot": {"block": BLOCK, "reps": REPS, "seed": SEED, "p": p_rt,
                 "q05": q05, "q50": q50,
                 "p_final": p_fin, "p_rt2": p_rt2, "p_rt15": p_rt15},
        "halves_f": fh,
        "halves_f0": fh0,
        "halves_f_final": fh_fin,
        "half_split_month": ym(int(month_i[origins[half]])),
        "coverage_M1": float(np.mean(ys <= q1)),
        "coverage_M2_rt": float(np.mean(ys <= qs["rt"])),
        "rho1_loss_diff": rho1,
        "revision": rev,
        "conditions": cond,
        "verdict": verdict,
    }
    with open(os.path.join(HERE, "result.json"), "w") as fh_:
        json.dump(out, fh_, indent=2, ensure_ascii=False)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
