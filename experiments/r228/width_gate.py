"""r228: 팩터 슬리브 12단계(청산 계좌 폭) — 이평선10 청산이 깔린 계좌에서 모멘텀 슬리브 폭을 키우면 초과 샤프가 더 오르는가.

사전등록 projects/recession/prereg.md ## r228.
계좌(w) : r = (1-w)*g_t*x + w*(Mom+rf) + (1-(1-w)*g_t-w)*rf - 0.001*sum|dw| - (0.005/12)*w
g_t     : 월말 종가가 10개월 이평선 위면 1, 아래면 0 (신호 t, 수익 t+1)
f       = SR_ex(계좌 w) - SR_ex(계좌 w-0.10), 1927-12~2026-09, 1,186개월, 창 끝 2026-09
판정: A 두 행 다 f>0, B p_boot<.025(Holm m=2), C 반쪽 넷 다>0, D 두 행 MDE80<=0.10
"""
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RAW = os.path.join(ROOT, "data", "raw")
OUT = HERE
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))
import projx as P  # noqa: E402
import ma_robust as M  # noqa: E402

COST = 0.10
INT_COST = 0.005
BLOCK = 120
REPS = 2000
Z80 = 2.8016
DELTA = 0.10
SPAN = 10
START = 1927 * 12 + 11  # 1927-12
END = 2026 * 12 + 8     # 2026-09


def sr_ex(e):
    s = e.std(ddof=1)
    return float(np.sqrt(12.0) * e.mean() / s) if s else 0.0


def ymd_key(d):
    """YYYYMMDD 또는 YYYY-MM-DD -> YYYY*12+(M-1)."""
    d = d.strip()
    if "-" in d:
        y, m = d.split("-")[:2]
        return int(y) * 12 + int(m) - 1
    return int(d[:4]) * 12 + int(d[4:6]) - 1


def daily_monthly(path, col):
    by_m = {}
    head = None
    ci = None
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            c = line.strip().split(",")
            if head is None:
                h = [x.strip().lower() for x in c]
                if col.lower() in h:
                    head = c
                    ci = h.index(col.lower())
                continue
            if ci is None or len(c) <= ci:
                continue
            try:
                v = float(c[ci])
            except ValueError:
                continue
            if v in (-99.99, -999.0):
                continue
            by_m.setdefault(ymd_key(c[0]), []).append(v)
    out = {}
    for k, vals in by_m.items():
        p = 1.0
        for v in vals:
            p *= 1.0 + v / 100.0
        out[k] = 100.0 * (p - 1.0)
    return out


def arm(X, RF, FAC, W, a, b, cost=COST, int_cost=INT_COST):
    """a=시장 다리 승수(이평선 게이트 곱), b=모멘텀 비중. 매월 말 목표 복원, 드리프트 반영 회전."""
    n = len(X)
    rp = np.empty(n)
    turn = np.empty(n)
    wm, wf = a * W[0], b
    wc = 1.0 - wm - wf
    for i in range(n):
        tm, tf = a * W[i], b
        tc = 1.0 - tm - tf
        dw = abs(tm - wm) + abs(tf - wf) + abs(tc - wc)
        rp[i] = tm * X[i] + tf * (FAC[i] + RF[i]) + tc * RF[i] - cost / 100.0 * dw - (int_cost / 12.0) * tf
        d = 1.0 + rp[i] / 100.0
        wm = tm * (1.0 + X[i] / 100.0) / d
        wf = tf * (1.0 + (FAC[i] + RF[i]) / 100.0) / d
        wc = tc * (1.0 + RF[i] / 100.0) / d
        turn[i] = dw
    return rp, rp - RF, turn


def cboot(er, eb, block=BLOCK, reps=REPS, seed=0):
    n = len(er)
    nb = n // block
    rng = np.random.default_rng(seed)
    out = np.empty(reps)
    for j in range(reps):
        st = rng.integers(0, n, nb)
        idx = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()
        out[j] = sr_ex(er[idx]) - sr_ex(eb[idx])
    return out


def evaluate(er, eb, seed):
    f = sr_ex(er) - sr_ex(eb)
    out = cboot(er, eb, seed=seed)
    se = float(out.std(ddof=1))
    h = len(er) // 2
    return dict(n=int(len(er)), f=f, p=float((out <= 0.0).mean()), se=se, mde80=Z80 * se,
                sr_ex=float(sr_ex(er)), sr_ex_base=float(sr_ex(eb)),
                half1=sr_ex(er[:h]) - sr_ex(eb[:h]), half2=sr_ex(er[h:]) - sr_ex(eb[h:])), out


def rho1(x):
    x = x - x.mean()
    return float((x[1:] * x[:-1]).sum() / (x * x).sum())


def hac_ratio(x, L=12):
    x = x - x.mean()
    n = len(x)
    g0 = float((x * x).sum() / n)
    s = g0
    for k in range(1, L + 1):
        gk = float((x[k:] * x[:-k]).sum() / n)
        s += 2.0 * (1.0 - k / (L + 1.0)) * gk
    return float(np.sqrt(max(s, 0.0) / n) / np.sqrt(g0 / n))


def main():
    s = P.us()
    mon0 = np.array([int(m) for m in s["month"]])
    x0 = np.array([float(v) for v in s["x"]])
    rf0 = np.array([float(v) for v in s["cash"]])
    w0 = M.weights_long(s, span=SPAN, delay=1)
    mm = daily_monthly(os.path.join(RAW, "ff_momentum_daily.csv"), "Mom")

    keep = [i for i, m in enumerate(mon0) if START <= m <= END and m in mm]
    MON = mon0[keep]
    X = x0[keep]
    RF = rf0[keep]
    FAC = np.array([mm[m] for m in MON])
    W = w0[keep]

    # 폭 0 = 청산 단독 계좌(r223 기준선). 자기검정 기준값.
    rp0, e0, turn0 = arm(X, RF, FAC, W, 1.0, 0.0)

    grid = {}
    for w in (0.10, 0.20, 0.30, 0.40, 0.50):
        rp, e, turn = arm(X, RF, FAC, W, 1.0 - w, w)
        grid[w] = dict(rp=rp, e=e, turn=turn, sr_ex=sr_ex(e),
                       cagr=float(P.cagr(rp)), mdd=float(P.mdd(rp)),
                       turn_ann=float(turn.mean() * 12.0))

    rows = {}
    boots = {}
    for tag, (wt, wb) in (("R1", (0.30, 0.20)), ("R2", (0.40, 0.30))):
        ev, boot = evaluate(grid[wt]["e"], grid[wb]["e"], 228000 + int(wt * 1000))
        ev["width"] = wt
        ev["width_base"] = wb
        rows[tag] = ev
        boots[tag] = boot

    A = all(rows[t]["f"] > 0 for t in rows)
    Bc = all(rows[t]["p"] < .025 for t in rows)
    C = all(rows[t]["half1"] > 0 and rows[t]["half2"] > 0 for t in rows)
    D = all(rows[t]["mde80"] <= DELTA for t in rows)
    if A and Bc and C and D:
        v = "정보 있음"
    elif A and Bc and C:
        v = "정보 있음(판별 불가)"
    elif not A:
        v = "정보 없음"
    else:
        v = "미확정"

    out = {"prereg": "TBD", "window": [P.ym(int(MON[0])), P.ym(int(MON[-1]))],
           "n_months": int(len(MON)), "delta_star": DELTA, "cost_bp": COST, "span": SPAN,
           "int_cost": INT_COST, "verdict": v,
           "flags": dict(A=bool(A), B=bool(Bc), C=bool(C), D=bool(D)),
           "rows": rows,
           "grid": {("%.2f" % w): dict(sr_ex=grid[w]["sr_ex"], cagr=grid[w]["cagr"],
                                       mdd=grid[w]["mdd"], turn_ann=grid[w]["turn_ann"])
                    for w in grid},
           "increments": {("%.2f->%.2f" % (a, b)): grid[b]["sr_ex"] - grid[a]["sr_ex"]
                          for a, b in ((0.10, 0.20), (0.20, 0.30), (0.30, 0.40), (0.40, 0.50))},
           "gate": dict(off_share=float((W < 0.5).mean()),
                        off_mkt_mean=float(X[W < 0.5].mean()),
                        on_mkt_mean=float(X[W > 0.5].mean()),
                        off_fac_mean=float(FAC[W < 0.5].mean()),
                        on_fac_mean=float(FAC[W > 0.5].mean())),
           "disp": {}, "sens": {}, "selfcheck": {}}

    for t in rows:
        out["rows"][t]["ci95"] = [float(np.percentile(boots[t], 2.5)),
                                  float(np.percentile(boots[t], 97.5))]
        out["disp"][t] = dict(rho1=rho1(grid[rows[t]["width"]]["e"]),
                              hac=hac_ratio(grid[rows[t]["width"]]["e"]),
                              cagr=grid[rows[t]["width"]]["cagr"],
                              cagr_base=grid[rows[t]["width_base"]]["cagr"],
                              mdd=grid[rows[t]["width"]]["mdd"],
                              mdd_base=grid[rows[t]["width_base"]]["mdd"],
                              turn_ann=grid[rows[t]["width"]]["turn_ann"],
                              turn_ann_base=grid[rows[t]["width_base"]]["turn_ann"])

    # 민감도
    sens = {}
    for c in (0.0, 0.25, 0.50):
        _, e30, _ = arm(X, RF, FAC, W, 0.70, 0.30, cost=c)
        _, e20, _ = arm(X, RF, FAC, W, 0.80, 0.20, cost=c)
        _, e40, _ = arm(X, RF, FAC, W, 0.60, 0.40, cost=c)
        sens["cost%.2f" % c] = {"R1": sr_ex(e30) - sr_ex(e20), "R2": sr_ex(e40) - sr_ex(e30)}
    for ic in (0.0, 0.0015, 0.0100):
        _, e30, _ = arm(X, RF, FAC, W, 0.70, 0.30, int_cost=ic)
        _, e20, _ = arm(X, RF, FAC, W, 0.80, 0.20, int_cost=ic)
        _, e40, _ = arm(X, RF, FAC, W, 0.60, 0.40, int_cost=ic)
        sens["int%.2f%%" % (ic * 100)] = {"R1": sr_ex(e30) - sr_ex(e20),
                                          "R2": sr_ex(e40) - sr_ex(e30)}
    for y0 in (1950, 1990):
        k = int(np.searchsorted(MON, y0 * 12))
        _, e20, _ = arm(X[k:], RF[k:], FAC[k:], W[k:], 0.80, 0.20)
        _, e30, _ = arm(X[k:], RF[k:], FAC[k:], W[k:], 0.70, 0.30)
        _, e40, _ = arm(X[k:], RF[k:], FAC[k:], W[k:], 0.60, 0.40)
        sens["from%d" % y0] = {"R1": sr_ex(e30) - sr_ex(e20), "R2": sr_ex(e40) - sr_ex(e30)}
    keep33 = ~np.array([(1929 * 12 <= m <= 1933 * 12 + 11) for m in MON])
    _, e20, _ = arm(X[keep33], RF[keep33], FAC[keep33], W[keep33], 0.80, 0.20)
    _, e30, _ = arm(X[keep33], RF[keep33], FAC[keep33], W[keep33], 0.70, 0.30)
    _, e40, _ = arm(X[keep33], RF[keep33], FAC[keep33], W[keep33], 0.60, 0.40)
    sens["no1929_33"] = {"R1": sr_ex(e30) - sr_ex(e20), "R2": sr_ex(e40) - sr_ex(e30)}
    sh = []
    for sft in range(20, 60):
        _, ea, _ = arm(X, RF, np.roll(FAC, sft), W, 0.70, 0.30)
        _, eb, _ = arm(X, RF, np.roll(FAC, sft), W, 0.80, 0.20)
        sh.append(sr_ex(ea) - sr_ex(eb))
    sh = np.array(sh)
    sens["placebo"] = {"mean": float(sh.mean()), "sd": float(sh.std(ddof=1)),
                       "pctile": float((sh < rows["R1"]["f"]).mean()),
                       "note": "순환 이동은 팩터 평균을 보존해 무정보"}
    out["sens"] = sens

    # 자기검정
    out["selfcheck"]["identity_same_width"] = float(grid[0.30]["sr_ex"] - sr_ex(grid[0.30]["e"]))
    out["selfcheck"]["width_zero_sr_ex"] = float(sr_ex(e0))
    out["selfcheck"]["width_zero_cagr"] = float(P.cagr(rp0))
    out["selfcheck"]["width_zero_mdd"] = float(P.mdd(rp0))
    out["selfcheck"]["repro_r223_r1"] = float(grid[0.20]["sr_ex"] - sr_ex(e0))
    out["selfcheck"]["repro_r223_r1_gap"] = float(grid[0.20]["sr_ex"] - sr_ex(e0) - 0.0923)
    ones = np.ones(len(MON))
    _, e_bh, _ = arm(X, RF, FAC, ones, 1.0, 0.0)
    out["selfcheck"]["buyhold_sr_ex"] = float(sr_ex(e_bh))
    out["selfcheck"]["month_gap_max"] = int(np.max(np.diff(MON)))
    out["selfcheck"]["month_head"] = P.ym(int(MON[0]))
    out["selfcheck"]["month_tail"] = P.ym(int(MON[-1]))
    out["data_hashes"] = {n: hashlib.md5(open(os.path.join(RAW, f), "rb").read()).hexdigest()
                          for n, f in (("ff_factors_daily", "ff_factors_daily.csv"),
                                       ("ff_momentum_daily", "ff_momentum_daily.csv"))}

    os.makedirs(OUT, exist_ok=True)
    js = json.dumps(out, indent=1, ensure_ascii=False, default=float)
    open(os.path.join(OUT, "result.json"), "w", encoding="utf-8").write(js)
    print("md5", hashlib.md5(js.encode("utf-8")).hexdigest())
    for t in ("R1", "R2"):
        ev = rows[t]
        print("%s f %.4f p %.4f mde %.4f halves %.4f %.4f SR %.4f 대 %.4f ci [%.4f,%.4f]" % (
            t, ev["f"], ev["p"], ev["mde80"], ev["half1"], ev["half2"],
            ev["sr_ex"], ev["sr_ex_base"], ev["ci95"][0], ev["ci95"][1]))
    print("판정", v, json.dumps(out["flags"]))
    print("창 %s~%s n %d 게이트 꺼짐 %.4f" % (P.ym(int(MON[0])), P.ym(int(MON[-1])), len(MON), out["gate"]["off_share"]))
    print("grid", json.dumps(out["grid"], ensure_ascii=False, default=float))
    print("incr", json.dumps(out["increments"], ensure_ascii=False, default=float))
    print("selfcheck", json.dumps(out["selfcheck"], ensure_ascii=False, default=float))
    print("sens", json.dumps(sens, ensure_ascii=False, default=float))


if __name__ == "__main__":
    main()
