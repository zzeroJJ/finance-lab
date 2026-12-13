"""r207: 이평선10 위에 변동성 타깃을 얹으면 초과 샤프가 더 오르는가.

사전등록 projects/recession/prereg.md ## r207.
w_t = s_t * min(1, sigma*/v_t), v_t = 최근 12개월 x 표준편차(연율, delay 1개월)
r_t = rf_t + w_t*(x_t - rf_t) - 0.10*|w_t - w_{t-1}|
f   = SR_ex(변동성 판) - SR_ex(단순 이평선10 판)
판정: A f>0 두 행, B 120개월 블록 p<.025(Holm m=2), C 반쪽 둘 다>0, D MDE80<=0.10
"""
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import projx as P  # noqa: E402

COST = 0.10
BLOCK = 120
REPS = 2000
Z80 = 2.8016
DELTA = 0.10
START = P.mk("1927-12-01")
END = P.mk("2026-10-01")
VOLWIN = 12
ROWS = {"R1": 10.0, "R2": 12.0}
OUT = os.path.join(ROOT, "log", "recession-bot", "voltarget_r207.json")


def srex(ser_ex):
    """초과수익 계열의 연율 샤프."""
    s = ser_ex.std(ddof=1)
    return float(np.sqrt(12.0) * ser_ex.mean() / s) if s > 0 else 0.0


def cagr(r):
    n = len(r)
    return float((np.prod(1.0 + r / 100.0) ** (12.0 / n) - 1.0) * 100.0)


def mdd(r):
    c = np.cumprod(1.0 + r / 100.0)
    return float((c / np.maximum.accumulate(c) - 1.0).min() * 100.0)


def account(x, rf, w, cost=COST):
    prev = np.concatenate(([1.0], w[:-1]))
    return rf + w * (x - rf) - cost * np.abs(w - prev)


def vol_scale(x, target):
    """v_t = SD(x[t-11..t])*sqrt(12), 한 달 delay. 앞부분은 관측된 창만 쓴다."""
    n = len(x)
    v = np.full(n, np.nan)
    for i in range(n):
        lo = max(0, i - VOLWIN + 1)
        seg = x[lo:i + 1]
        if i >= VOLWIN:
            v[i] = float(np.std(seg, ddof=1) * np.sqrt(12.0))
    # delay 1개월
    vd = np.concatenate(([np.nan], v[:-1]))
    sc = np.ones(n)
    m = ~np.isnan(vd) & (vd > 0)
    sc[m] = np.minimum(1.0, target / vd[m])
    return sc


def boot_diff(a, b, block=BLOCK, reps=REPS, seed=207001):
    n = len(a)
    nb = n // block
    edges = [(k * block, min((k + 1) * block, n)) for k in range(nb + (1 if n % block else 0))]
    T = []
    for lo, hi in edges:
        aa, bb = a[lo:hi], b[lo:hi]
        T.append((len(aa), aa.sum(), (aa ** 2).sum(), bb.sum(), (bb ** 2).sum()))
    T = np.array(T, dtype=float)
    rng = np.random.default_rng(seed)
    pick = rng.integers(0, len(T), (reps, len(T)))
    nn = T[pick, 0].sum(1)
    sr_a = _sr(T[pick, 1].sum(1), T[pick, 2].sum(1), nn)
    sr_b = _sr(T[pick, 3].sum(1), T[pick, 4].sum(1), nn)
    return sr_a - sr_b


def _sr(s1, s2, n):
    mean = s1 / n
    var = np.maximum((s2 - n * mean ** 2) / (n - 1.0), 1e-18)
    return np.sqrt(12.0) * mean / np.sqrt(var)


def align(ser):
    m = ser["month"]
    keep = (m >= START) & (m < END)
    return {k: ser[k][keep] for k in ("month", "x", "cash")}


def run_row(A, w_base, target, tag, seed):
    x, rf = A["x"], A["cash"]
    sc = vol_scale(x, target)
    w = w_base * sc
    r_v = account(x, rf, w)
    r_b = account(x, rf, w_base)
    e_v, e_b = r_v - rf, r_b - rf
    diff = boot_diff(e_v, e_b, seed=seed)
    p = float((diff <= 0.0).mean())
    half = len(e_v) // 2
    f = srex(e_v) - srex(e_b)
    g = float(w.mean())
    r_g = rf + g * (x - rf)
    return {
        "tag": tag, "target": target, "n": int(len(r_v)),
        "window": [P.ym(int(A["month"][0])), P.ym(int(A["month"][-1]))],
        "f": float(f), "p": p, "se": float(diff.std(ddof=1)),
        "mde80": float(Z80 * diff.std(ddof=1)),
        "ci95": [float(np.percentile(diff, 2.5)), float(np.percentile(diff, 97.5))],
        "half1": float(srex(e_v[:half]) - srex(e_b[:half])),
        "half2": float(srex(e_v[half:]) - srex(e_b[half:])),
        "sr_vol": srex(e_v), "sr_base": srex(e_b),
        "cagr_vol": cagr(r_v), "cagr_base": cagr(r_b),
        "mdd_vol": mdd(r_v), "mdd_base": mdd(r_b),
        "expo_vol": float(w.mean()), "expo_base": float(w_base.mean()),
        "vol_ann_vol": float(np.std(e_v, ddof=1) * np.sqrt(12.0)),
        "vol_ann_base": float(np.std(e_b, ddof=1) * np.sqrt(12.0)),
        "sr_const_g": srex(r_g - rf), "cagr_const_g": cagr(r_g), "mdd_const_g": mdd(r_g),
        "boot": diff,
        "e_v": e_v, "e_b": e_b, "w": w,
    }


def main():
    ser = P.us()
    A = align(ser)
    f_ma = P.ma_f(ser["price"], 10)
    w_all = P.weights_ma(f_ma)
    keep = (ser["month"] >= START) & (ser["month"] < END)
    w_base = w_all[keep]

    out = {"rows": [], "descriptive": [], "checks": {}}
    eff = {}
    for tag, target in ROWS.items():
        row = run_row(A, w_base, target, tag, 207001 + int(target))
        out["rows"].append({k: v for k, v in row.items() if k not in ("boot", "e_v", "e_b", "w")})
        eff[tag] = row
        print("%s target %.0f %s~%s n%d f %+.4f p %.4f half %+.4f/%+.4f SR %.4f vs %.4f mde %.4f expo %.3f/%.3f" % (
            tag, target, row["window"][0], row["window"][1], row["n"], row["f"], row["p"],
            row["half1"], row["half2"], row["sr_vol"], row["sr_base"], row["mde80"],
            row["expo_vol"], row["expo_base"]))

    # Holm m=2
    ps = sorted([(r["p"], r["tag"]) for r in out["rows"]])
    holm = {}
    for i, (p, tag) in enumerate(ps):
        holm[tag] = min(1.0, p * (2 - i))
    for r in out["rows"]:
        r["holm"] = holm[r["tag"]]

    # ESS
    r1, r2 = eff["R1"]["e_v"], eff["R2"]["e_v"]
    rho = float(np.corrcoef(r1, r2)[0, 1])
    ess = 2.0 / (1.0 + (2 - 1) * rho)

    # 서술: 같은 평균 노출 고정 계좌는 row에 이미 있음. 비용·부분 창·1929-33 제외
    x, rf = A["x"], A["cash"]
    months = A["month"]
    for tag, target in ROWS.items():
        row = eff[tag]
        for c in (0.0, 0.25, 0.5):
            r_v = account(x, rf, row["w"], cost=c)
            r_b = account(x, rf, w_base, cost=c)
            out["descriptive"].append({"tag": tag, "kind": "cost", "cost_bp": c * 10,
                                       "f": srex(r_v - rf) - srex(r_b - rf)})
        for lo, hi, name in (("1990-01", "2026-10", "1990~"), ("2000-01", "2026-10", "2000~")):
            m = (months >= P.mk(lo + "-01")) & (months < P.mk(hi + "-01"))
            out["descriptive"].append({"tag": tag, "kind": "period", "name": name,
                                       "f": srex(row["e_v"][m]) - srex(row["e_b"][m]),
                                       "n": int(m.sum())})
        m = ~((months >= P.mk("1929-01-01")) & (months < P.mk("1934-01-01")))
        out["descriptive"].append({"tag": tag, "kind": "period", "name": "1929-33 제외",
                                   "f": srex(row["e_v"][m]) - srex(row["e_b"][m]), "n": int(m.sum())})

    # 자기검정 1: sigma* 거대 -> f = 0
    sc_big = vol_scale(x, 1e6)
    out["checks"]["identity_big_target"] = float(np.max(np.abs(sc_big - 1.0)))

    # 자기검정 2: 단조 증가 가격 -> s=1, 변동성 판 = 타깃 단독 계좌
    fake = {"month": months, "price": np.cumprod(np.ones(len(months)) * 1.01),
            "x": np.full(len(months), 1.0) + np.linspace(-0.3, 0.3, len(months)), "cash": np.full(len(months), 0.3)}
    wf = P.weights_ma(P.ma_f(fake["price"], 10))
    scf = vol_scale(fake["x"], 10.0)
    lh = account(fake["x"], fake["cash"], wf * scf) - fake["cash"]
    rh = account(fake["x"], fake["cash"], scf) - fake["cash"]
    out["checks"]["identity_monotone_price"] = float(np.max(np.abs(lh - rh)))

    # 재현: 기준 판 SR_ex (r186 r019 f_ex 행 0.5870 / +0.1462)
    out["checks"]["base_srex"] = eff["R1"]["sr_base"]
    b0 = srex(x - rf)
    out["checks"]["b0_srex"] = b0
    out["checks"]["base_f_vs_b0"] = eff["R1"]["sr_base"] - b0

    # 검출: 오라클(다음 달 x-rf>=0을 미리 앎)
    ok = (x - rf) >= 0
    w_or = ok.astype(float)
    r_or = account(x, rf, w_or)
    out["checks"]["oracle_f"] = srex(r_or - rf) - eff["R1"]["sr_base"]

    # 위양성: 상태 run 길이를 보존하고 위치만 무작위로 바꾼 신호 40개
    rng = np.random.default_rng(207777)
    runs = []
    cur = w_base[0]
    ln = 0
    for v in w_base:
        if v == cur:
            ln += 1
        else:
            runs.append((cur, ln))
            cur, ln = v, 1
    runs.append((cur, ln))
    pos = 0.0
    hits = 0
    base_sr = eff["R1"]["sr_base"]
    for k in range(40):
        blocks = [r for r in runs if r[0] == 1.0]
        zblocks = [r[1] for r in runs if r[0] == 0.0]
        perm = rng.permutation(len(runs))
        seq = np.concatenate([np.full(runs[i][1], runs[i][0]) for i in perm])
        if len(seq) != len(w_base):
            seq = seq[:len(w_base)]
        sc = vol_scale(x, 10.0)
        r_v = account(x, rf, seq * sc)
        if srex(r_v - rf) > base_sr:
            hits += 1
    pos = hits / 40.0
    out["checks"]["false_positive"] = float(pos)
    out["checks"]["ess"] = float(ess)
    out["checks"]["rho"] = rho
    out["checks"]["verdict_inputs"] = {
        "A": bool(all(r["f"] > 0 for r in out["rows"])),
        "B": bool(all(r["holm"] < 0.025 for r in out["rows"])),
        "C": bool(all(r["half1"] > 0 and r["half2"] > 0 for r in out["rows"])),
        "D": bool(all(r["mde80"] <= DELTA for r in out["rows"])),
    }
    print("checks", json.dumps({k: v for k, v in out["checks"].items() if k != "verdict_inputs"}, ensure_ascii=False))
    print("verdict", out["checks"]["verdict_inputs"])

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    body = json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True)
    open(OUT, "w", encoding="utf-8").write(body)
    print("md5", hashlib.md5(body.encode("utf-8")).hexdigest())


if __name__ == "__main__":
    main()
