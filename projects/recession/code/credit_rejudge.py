"""r185: 신용 스프레드 노출 계열 재판정 — 초과수익 샤프로도 접히는가.

사전등록 projects/recession/prereg.md ## r185.
신호 s_t = BAA_t - GS10_t (%p), z = 직전 60개월 표준화.
R1 감축: w = clip(1 - z/2), R2 증액: w = clip(1 + z/2).
계좌 e_t = w_t x_t - 0.1|w_t - w_{t-1}| (초과수익, rf = cash).
주 통계량 f = SR_ex(규칙) - SR_ex(B0), SR_ex(a) = sqrt(12)*mean(a)/sd(a).
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lab3 as L  # noqa: E402

START = 1926 * 12 + 6          # 1926-07, F-F 시작
WARM = 60                      # z 워밍업
COST = 0.1
BLOCK = 120
REPS = 2000
SEED = 185000
DELTA = 0.20
ALPHA = 0.05


def build():
    sh = L.load_shiller()
    baa = L.load_series_1col("baa_fred.csv", "BAA")
    ser = L.ff_ser(START, 2026 * 12 + 9)
    gs = L.align(ser, {k: v["gs10"] for k, v in sh.items()})
    bb = L.align(ser, baa)
    spread = bb - gs
    z = L.trailing_z(spread)
    return ser, spread, z


def sr_ex(e):
    s = e.std(ddof=1)
    return float(np.sqrt(12.0) * e.mean() / s) if s else 0.0


def sr_of(r):
    s = r.std(ddof=1)
    return float(np.sqrt(12.0) * r.mean() / s) if s else 0.0


def mdd(r):
    eq = np.cumprod(1.0 + r / 100.0)
    peak = np.maximum.accumulate(eq)
    return float((eq / peak - 1.0).min() * 100.0)


def cagr(r):
    n = len(r)
    return float(((np.prod(1.0 + r / 100.0)) ** (12.0 / n) - 1.0) * 100.0)


def excess(w, x, cost=COST):
    prev = np.concatenate(([w[0]], w[:-1]))
    return w * x - cost * np.abs(w - prev)


def boot_f(w, x, reps=REPS, block=BLOCK, seed=SEED):
    e_r = excess(w, x)
    e_b = x
    f0 = sr_ex(e_r) - sr_ex(e_b)
    n = len(x)
    nb = n // block
    rng = np.random.default_rng(seed)
    out = np.empty(reps)
    for b in range(reps):
        starts = rng.integers(0, n - block + 1, size=nb)
        idx = np.concatenate([np.arange(s, s + block) for s in starts])
        out[b] = sr_ex(e_r[idx]) - sr_ex(e_b[idx])
    return float(f0), out


def main():
    ser, spread, z = build()
    s = {k: v[WARM:] for k, v in ser.items()}
    zz = z[WARM:]
    x = s["x"]
    cash = s["cash"]
    n = len(x)

    w1 = L.weights_from_z(z)[WARM:]                # 감축 (r023과 같은 정렬)
    w2 = L.weights_from_z(-z)[WARM:]               # 증액
    ok = np.flatnonzero(~np.isnan(x))
    x = x[ok]
    cash = cash[ok]
    w1 = w1[ok]
    w2 = w2[ok]
    n = len(x)

    res = {"exp": "r185", "window": {"first": L.ym(int(s["month"][0])),
                                     "last": L.ym(int(s["month"][n - 1])),
                                     "n": n, "window_end": "2026-09"},
           "signal": {"name": "BAA-GS10", "mean": float(np.nanmean(spread[WARM:WARM + n])),
                      "sd": float(np.nanstd(spread[WARM:WARM + n], ddof=1))},
           "rules": {}}

    e_b0 = x
    sr_b0 = sr_ex(e_b0)
    res["sr_ex_b0"] = sr_b0
    res["b0"] = {"sr_acct": sr_of(cash + x), "mdd": mdd(cash + x), "cagr": cagr(cash + x)}

    for name, w, label in (("R1", w1, "감축"), ("R2", w2, "증액")):
        e = excess(w, x)
        f, dist = boot_f(w, x)
        p = float((dist <= 0).mean())
        se = float(dist.std(ddof=1))
        half = n // 2
        f_h = []
        for seg in (slice(0, half), slice(n - half, n)):
            f_h.append(sr_ex(e[seg]) - sr_ex(e_b0[seg]))
        res["rules"][name] = {
            "label": label, "exposure_mean": float(w.mean()),
            "exposure_min": float(w.min()), "exposure_max": float(w.max()),
            "sr_ex": sr_ex(e), "f": f, "p_boot": p, "se_boot": se,
            "mde80": 2.8016 * se, "ci95": [float(np.quantile(dist, .025)),
                                            float(np.quantile(dist, .975))],
            "halves": f_h,
            "sr_acct": sr_of(e + cash), "mdd_acct": mdd(e + cash),
            "cagr_acct": cagr(e + cash),
        }

    # Holm m=2
    ps = sorted([(v["p_boot"], k) for k, v in res["rules"].items()])
    holm = {}
    for i, (p, k) in enumerate(ps):
        thr = ALPHA / (2 - i)
        holm[k] = {"p": p, "threshold": thr, "pass": bool(p < thr)}
    res["holm"] = holm

    verdicts = {}
    for k, v in res["rules"].items():
        A = v["f"] > 0
        B = holm[k]["pass"]
        C = v["halves"][0] > 0 and v["halves"][1] > 0
        Dd = v["mde80"] <= DELTA
        if A and B and C and Dd:
            lab = "정보 있음"
        elif A and B and C and not Dd:
            lab = "정보 있음(판별 불가)"
        elif not A:
            lab = "정보 없음"
        else:
            lab = "미확정"
        verdicts[k] = {"A": A, "B": B, "C": C, "D": Dd, "label": lab}
    res["verdict"] = verdicts

    # 서술: 비용·블록·제외 표본
    desc = {}
    for name, w in (("R1", w1), ("R2", w2)):
        row = {}
        for cost in (0.0, 0.5):
            row["cost_%s" % cost] = sr_ex(excess(w, x, cost)) - sr_b0
        for blk in (36, 60):
            ff, dd = boot_f(w, x, reps=1000, block=blk, seed=SEED + 7)
            row["block_%d_p" % blk] = float((dd <= 0).mean())
            row["block_%d_q05" % blk] = float(np.quantile(dd, .05))
        m = (s["month"] < 1929 * 12 + 8) | (s["month"] > 1933 * 12 + 3)
        row["ex_1929_33"] = sr_ex(e[m]) - sr_ex(e_b0[m])
        e = excess(w, x)
        for i in range(0, n, 120):
            seg = slice(i, min(i + 120, n))
            if seg.stop - seg.start >= 24:
                row["seg_%d" % i] = sr_ex(e[seg]) - sr_ex(e_b0[seg])
        desc[name] = row
    res["descriptive"] = desc

    # 자기검정
    st = {}
    # 재현 r023: 계좌 샤프·MDD·CAGR·노출
    r1_acct = cash + excess(w1, x)
    st["repro_r023"] = {"sr_rule": sr_of(r1_acct), "sr_b0": sr_of(cash + x),
                        "cagr_rule": cagr(r1_acct), "cagr_b0": cagr(cash + x),
                        "mdd_rule": mdd(r1_acct), "mdd_b0": mdd(cash + x),
                        "expo": float(w1.mean())}
    # w≡1
    ones = np.ones(n)
    st["f_w1"] = sr_ex(excess(ones, x)) - sr_b0
    # 거울 일관성
    st["mirror_gap"] = float(np.max(np.abs((w1 + w2) - 2.0)))
    # 위양성
    rng = np.random.default_rng(SEED)
    fp = []
    for j in range(40):
        wj = rng.permutation(w1)
        fj, dj = boot_f(wj, x, reps=300, block=BLOCK, seed=SEED + j)
        pj = float((dj <= 0).mean())
        fp.append({"j": j, "f": fj, "p": pj, "A": bool(fj > 0), "B": bool(pj < .025)})
    st["false_positive"] = {"rate_A": float(np.mean([r["A"] for r in fp])),
                            "rate_AB": float(np.mean([r["A"] and r["B"] for r in fp]))}
    # 오라클
    wo = (x > 0).astype(float)      # 완전 예지: t월 부호를 t월 초에 안다
    fo, do = boot_f(wo, x, reps=300, seed=SEED + 99)
    st["oracle"] = {"f": fo, "p": float((do <= 0).mean()), "A": bool(fo > 0)}
    # 결정성
    f2, _ = boot_f(w1, x)
    st["determinism_gap"] = float(abs(f2 - res["rules"]["R1"]["f"]))
    res["selftest"] = st

    with open(os.path.join(HERE, "..", "experiments", "r185", "result.json"), "w") as fh:
        json.dump(res, fh, indent=2, ensure_ascii=False)
    print(json.dumps({"window": res["window"], "sr_ex_b0": sr_b0,
                      "rules": {k: {kk: v[kk] for kk in ("f", "p_boot", "mde80", "halves", "exposure_mean")}
                                for k, v in res["rules"].items()},
                      "verdict": verdicts, "holm": holm,
                      "st": {k: st[k] for k in ("repro_r023", "f_w1", "false_positive", "oracle")}},
                     indent=1, ensure_ascii=False))


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "..", "experiments", "r185"), exist_ok=True)
    main()
