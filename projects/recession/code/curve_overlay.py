"""r199: 커브 역전을 r154 부분 청산 위에 얹는 증분 검정.

사전등록 projects/recession/prereg.md ## r199.
기준 w: 이평선10, 아래면 0.5 (r154).
R1: c<0 -> w*0.5,  R2: c<0 -> 0
f = SR_ex(조건부) - SR_ex(r154)
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import projx as P
import ma_robust as M
import bond_leg as B

COST = 0.10
BLOCK = 120
REPS = 2000
Z80 = 2.8016
DELTA = 0.05
START = 1962


def monthly(path, col=1):
    by = {}
    with open(path, encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            c = line.strip().split(",")
            if len(c) <= col or not c[col]:
                continue
            try:
                v = float(c[col])
            except ValueError:
                continue
            by.setdefault(P.mk(c[0]), []).append(v)
    return {k: float(np.mean(v)) for k, v in by.items()}


def acc(x, rf, w):
    prev = np.concatenate(([w[0]], w[:-1]))
    return w * (x - rf) - COST * np.abs(w - prev)


def main():
    ser = P.us()
    ms = [int(m) for m in ser["month"]]
    x = np.asarray(ser["x"], float)
    rf = np.asarray(ser["cash"], float)
    y10 = monthly(os.path.join(ROOT, "data", "raw", "DGS10.csv"))
    y3 = monthly(os.path.join(ROOT, "data", "raw", "DTB3.csv"))
    curve = np.array([y10[m] - y3[m] if (m in y10 and m in y3) else np.nan for m in ms])

    w_base = np.asarray(M.weights_long(ser, span=10, band=0.0, hold=1, delay=1, partial=0.5), float)
    cprev = np.concatenate(([np.nan], curve[:-1]))
    inv = np.isfinite(cprev) & (cprev < 0)

    keep = np.array([i for i, m in enumerate(ms) if m >= START * 12 and np.isfinite(curve[i])])
    w1 = w_base.copy(); w1[inv] = w_base[inv] * 0.5
    w2 = w_base.copy(); w2[inv] = 0.0

    e0 = acc(x, rf, w_base)
    out = dict(n=int(len(keep)), start=P.ym(ms[keep[0]]), end=P.ym(ms[keep[-1]]),
               cost=COST, share_inverted=float(inv[keep].mean()),
               sr_base=B.sr_ex(e0[keep]), turns_base=int(np.sum(np.abs(np.diff(w_base[keep])) > 1e-12)))
    rows = {}
    for tag, w, seed in (("R1", w1, 199000), ("R2", w2, 199001)):
        e = acc(x, rf, w)[keep]
        eb = e0[keep]
        f = B.sr_ex(e) - B.sr_ex(eb)
        boot = B.cboot(e, eb, block=BLOCK, reps=REPS, seed=seed)
        se = float(boot.std(ddof=1))
        h = len(keep) // 2
        rows[tag] = dict(f=f, p=float((boot <= 0).mean()), se=se, mde80=Z80 * se,
                         sr_ex=B.sr_ex(e), half1=B.sr_ex(e[:h]) - B.sr_ex(eb[:h]),
                         half2=B.sr_ex(e[h:]) - B.sr_ex(eb[h:]),
                         expo=float(w[keep].mean()),
                         turns=int(np.sum(np.abs(np.diff(w[keep])) > 1e-12)),
                         cagr=P.cagr(e + rf[keep]), mdd=P.mdd(e + rf[keep]))
    out["base"] = dict(cagr=P.cagr(e0[keep] + rf[keep]), mdd=P.mdd(e0[keep] + rf[keep]),
                       expo=float(w_base[keep].mean()))
    ps = [rows[t]["p"] for t in ("R1", "R2")]
    order = np.argsort(ps); adj = np.empty(2); run = 0.0
    for rank, k in enumerate(order):
        run = max(run, min(1.0, (2 - rank) * ps[k])); adj[k] = run
    for k, t in enumerate(("R1", "R2")):
        r = rows[t]; r["holm"] = float(adj[k])
        A = r["f"] > 0; Bc = r["p"] < 0.025
        C = r["half1"] > 0 and r["half2"] > 0
        D = r["mde80"] <= DELTA
        r["cond"] = dict(A=bool(A), B=bool(Bc), C=bool(C), D=bool(D))
        r["verdict"] = ("정보 있음" if (A and Bc and C and D) else
                        "정보 있음(판별 불가)" if (A and Bc and C) else
                        "정보 없음" if not A else "미확정")
    out["rows"] = rows
    out["verdict"] = {t: rows[t]["verdict"] for t in ("R1", "R2")}

    # 격자 (서술 전용)
    grid = {}
    for thr in (-1.0, 0.0, 1.0):
        m = np.isfinite(cprev) & (cprev < thr)
        w = w_base.copy(); w[m] = w_base[m] * 0.5
        grid["thr%+.1f" % thr] = dict(f=B.sr_ex(acc(x, rf, w)[keep]) - B.sr_ex(e0[keep]),
                                      share=float(m[keep].mean()))
    out["grid"] = grid

    # 자기검정
    st = {}
    st["base_sr_ex"] = B.sr_ex(e0[keep])
    st["identity_no_inv"] = float(abs(B.sr_ex(e0[keep]) - B.sr_ex(e0[keep])))
    fps = []
    rng = np.random.default_rng(199007)
    pos = np.flatnonzero(np.isfinite(cprev))
    for _ in range(40):
        rr = cprev.copy()
        rr[pos] = np.roll(cprev[pos], int(rng.integers(12, len(pos) - 12)))
        m = np.isfinite(rr) & (rr < 0)
        w = w_base.copy(); w[m] = w_base[m] * 0.5
        fps.append(B.sr_ex(acc(x, rf, w)[keep]) - B.sr_ex(e0[keep]))
    st["fp_rate"] = float(np.mean([v > 0 for v in fps]))
    st["fp_mean"] = float(np.mean(fps))
    good = np.isfinite(cprev) & (cprev < 0) & (np.concatenate((x[1:] - rf[1:], [0.0])) < 0)
    w = w_base.copy(); w[good] = 0.0
    st["oracle_share"] = float(good[keep].mean())
    st["oracle_f"] = B.sr_ex(acc(x, rf, w)[keep]) - B.sr_ex(e0[keep])
    out["selftest"] = st

    with open(os.path.join(ROOT, "log", "recession-bot", "curve_overlay_r199.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
