"""r192: r191의 낙폭 맞춤 복리 격차가 시점 정보인가, 같은 노출 다중집합의 무작위 청산도 만드는 값인가.

사전등록 projects/recession/prereg.md ## r192.
gap(w) = CAGR(r(w)) - CAGR(r_c**),  r(w)_t = rf + w*(x-rf) - 0.10*|dw|
c** = argmin_c |MDD(c) - MDD(w)|, 동률이면 큰 c
주 통계량: d = f_rule - mean(gap_plc),  p_perm = (1+#{gap_plc >= f_rule})/401
판정: A d>0, B p_perm<.01667, C 반쪽 둘 다 d>0, D MDE80<=1.00
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import world as W  # noqa: E402
import decade as D  # noqa: E402
import cash_leg as CL  # noqa: E402
import panel_etf as PEt  # noqa: E402
import dd_frontier as DF  # noqa: E402

COST = 0.10
GRID = DF.GRID
Z80 = DF.Z80
DELTA = 1.00
NPLC = 400
BLK = 24
SEED = 192000
OUT = os.path.join(ROOT, "log", "recession-bot", "placebo_gap_r192.json")
ROWS = {
    "R1_ma10": dict(span=10, partial=1.0, seed=192000),
    "R2_ma6": dict(span=6, partial=1.0, seed=192100),
    "R3_ma10_p50": dict(span=10, partial=0.5, seed=192200),
}


def build():
    rf = CL.load_rf_monthly()
    sers = PEt.etf_series(PEt.MONTHLY16)
    out = {}
    for name, cfg in ROWS.items():
        mw = PEt.panel_w(sers, cfg["span"], cfg["partial"])
        sers2 = PEt.etf_series(PEt.MONTHLY16)
        ps = W.panel_series(list(sers2.values()))
        A = PEt.align(ps, mw, rf)
        out[name] = A
    return out


def acc_rule(A, w, cost=COST):
    prev = np.concatenate(([w[0]], w[:-1]))
    return A["rf"] + w * (A["x"] - A["rf"]) - cost * np.abs(w - prev)


def acc_c(A, c):
    return A["rf"] + c * (A["x"] - A["rf"])


def mdd_of(r):
    c = np.cumprod(1.0 + r / 100.0)
    return float((c / np.maximum.accumulate(c) - 1.0).min() * 100.0)


def mdd_rows(R):
    """R: (k, n) -> MDD per row (%)."""
    c = np.cumprod(1.0 + R / 100.0, axis=1)
    return ((c / np.maximum.accumulate(c, axis=1)) - 1.0).min(axis=1) * 100.0


def cagr_rows(R):
    n = R.shape[1]
    prod = np.cumprod(1.0 + R / 100.0, axis=1)[:, -1]
    return 100.0 * (np.power(np.maximum(prod, 1e-12), 12.0 / n) - 1.0)


def pick_c_multi(A, Wm):
    """Wm: (k, n) exposure paths -> (c** per path, own MDD, |gap|)."""
    k = Wm.shape[0]
    mdds = mdd_rows(acc_rule_multi(A, Wm))
    best = np.full(k, np.inf)
    bestc = np.zeros(k)
    bestgap = np.zeros(k)
    for c in GRID:
        rc = A["rf"][None, :] + c * (A["x"] - A["rf"])[None, :]
        d = np.abs(mdd_rows(rc) - mdds)
        better = d <= best + 1e-15   # 동률이면 큰 c (격자 오름차순)
        best = np.where(better, d, best)
        bestc = np.where(better, c, bestc)
        bestgap = np.where(better, d, bestgap)
    return bestc, mdds, bestgap


def acc_rule_multi(A, Wm, cost=COST):
    prev = np.concatenate((Wm[:, :1], Wm[:, :-1]), axis=1)
    return A["rf"][None, :] + Wm * (A["x"] - A["rf"])[None, :] - cost * np.abs(Wm - prev)


def gaps_for(A, Wm):
    """Vector of gap(w) = CAGR(rule) - CAGR(c**) for each row of Wm."""
    R = acc_rule_multi(A, Wm)
    cs, mdds, _ = pick_c_multi(A, Wm)
    RC = A["rf"][None, :] + cs[:, None] * (A["x"] - A["rf"])[None, :]
    return cagr_rows(R) - cagr_rows(RC), cs, mdds


def block_shuffle_placebos(w, rng, nplc=NPLC, blk=BLK):
    """블록 교환: 앞부분 blk 단위 블록 + 꼬리 블록, 순서를 섞어 다중집합 보존."""
    n = len(w)
    nb = n // blk
    idx, start = [], 0
    for _ in range(nb):
        idx.append(np.arange(start, start + blk))
        start += blk
    if start < n:
        idx.append(np.arange(start, n))
    out = []
    m = len(idx)
    for _ in range(nplc):
        order = rng.permutation(m)
        out.append(np.concatenate([w[idx[i]] for i in order]))
    return np.vstack(out)


def cbb_index(n, rng, block=BLK):
    starts = np.arange(n)
    out = []
    total = 0
    while total < n:
        s = int(rng.integers(0, n))
        L = min(block, n - total)
        out.append((s + np.arange(L)) % n)
        total += L
    return np.concatenate(out)[:n]


def evaluate(A, tag, seed):
    w = A["w"]
    n = len(w)
    r_rule = acc_rule(A, w)
    f, cs, mdds = gaps_for(A, w[None, :])
    f = float(f[0])
    c_star = float(cs[0])
    rng = np.random.default_rng(seed)
    P = block_shuffle_placebos(w, rng)
    gapP, csP, mddP = gaps_for(A, P)
    d = float(f - gapP.mean())
    p_perm = float((1 + int((gapP >= f).sum())) / (NPLC + 1))
    # 짝 부트스트랩 (c** 전표본 고정)
    rc_rule = acc_c(A, c_star)
    RC_P = A["rf"][None, :] + csP[:, None] * (A["x"] - A["rf"])[None, :]
    R_P = acc_rule_multi(A, P)
    rng2 = np.random.default_rng(seed + 7)
    B = 500
    dbs = np.empty(B)
    for j in range(B):
        ix = cbb_index(n, rng2)
        f_r = CL.cagr(r_rule[ix]) - CL.cagr(rc_rule[ix])
        g_p = float(cagr_rows(R_P[:, ix]).mean() - cagr_rows(RC_P[:, ix]).mean())
        dbs[j] = f_r - g_p
    se = float(dbs.std(ddof=1))
    # 반쪽
    h = n // 2
    halves = []
    for sl in (slice(0, h), slice(h, n)):
        Ah = {k: (v[sl] if isinstance(v, np.ndarray) else v) for k, v in A.items()}
        fh = float(gaps_for(Ah, w[None, sl])[0][0])
        gh, _, _ = gaps_for(Ah, P[:, sl])
        halves.append(fh - float(gh.mean()))
    ess_rows_check = None
    return dict(tag=tag, n=int(n), f=f, c_star=c_star, mdd_rule=float(mdd_of(r_rule)),
                cagr_rule=float(CL.cagr(r_rule)), cagr_c=float(CL.cagr(rc_rule)),
                cagr_b0=float(CL.cagr(acc_c(A, 1.0))), mdd_b0=float(mdd_of(acc_c(A, 1.0))),
                plc_gap_mean=float(gapP.mean()), plc_gap_sd=float(gapP.std(ddof=1)),
                plc_gap_q05=float(np.quantile(gapP, .05)), plc_gap_q95=float(np.quantile(gapP, .95)),
                plc_c_mean=float(csP.mean()), plc_c_q05=float(np.quantile(csP, .05)),
                plc_c_q95=float(np.quantile(csP, .95)), plc_mdd_mean=float(mddP.mean()),
                d=d, p_perm=p_perm, se_boot=se, mde80=float(Z80 * se),
                p_boot=float((dbs <= 0.0).mean()), d_q025=float(np.quantile(dbs, .025)),
                d_q975=float(np.quantile(dbs, .975)), half1=halves[0], half2=halves[1],
                expo=float(w.mean()), ess=ess_rows_check)


def verdict(ev):
    A = ev["d"] > 0
    B = ev["p_perm"] < .05 / 3.0
    C = ev["half1"] > 0 and ev["half2"] > 0
    Dd = ev["mde80"] <= DELTA
    if A and B and C and Dd:
        v = "정보 있음"
    elif A and B and C:
        v = "정보 있음(판별 불가)"
    elif A:
        v = "미확정"
    else:
        v = "정보 없음"
    return dict(A=A, B=B, C=C, D=Dd, verdict=v)


def main():
    data = build()
    res = {}
    for tag, A in data.items():
        ev = evaluate(A, tag, ROWS[tag]["seed"])
        ev.update(verdict(ev))
        res[tag] = ev
        print(tag, json.dumps({k: (round(v, 6) if isinstance(v, float) else v) for k, v in ev.items()}, ensure_ascii=False))

    # 자기검정 1: 재현 (r191 f)
    recon = {t: res[t]["f"] for t in res}
    # 자기검정 2: 항등식
    A1 = data["R1_ma10"]
    ident = float(CL.cagr(acc_c(A1, 1.0)) - CL.cagr(A1["x"]))
    # 자기검정 3: 교환성 (무작위 대조 40개를 가짜 규칙으로)
    exch = {}
    for tag in ("R1_ma10", "R3_ma10_p50"):
        A = data[tag]
        w = A["w"]
        n = len(w)
        rng = np.random.default_rng(ROWS[tag]["seed"] + 55)
        P = block_shuffle_placebos(w, rng)
        gapP, _, _ = gaps_for(A, P)
        passes = 0
        for j in range(40):
            fj = float(gapP[j])
            rest = np.delete(gapP, j)
            pj = (1 + int((rest >= fj).sum())) / (len(rest) + 1)
            ev = dict(d=1.0, p_perm=pj, half1=1.0, half2=1.0, mde80=0.0)
            vv = verdict(ev)
            if vv["A"] and vv["B"]:
                passes += 1
        exch[tag] = passes / 40.0
    # 자기검정 4: 오라클
    A = data["R1_ma10"]
    w_or = (A["x"] > A["rf"]).astype(float)
    r_or = acc_rule(A, w_or)
    f_or, c_or, _ = gaps_for(A, w_or[None, :])
    rng = np.random.default_rng(192999)
    P = block_shuffle_placebos(A["w"], rng, nplc=200)
    gapP, _, _ = gaps_for(A, P)
    p_or = (1 + int((gapP >= float(f_or[0])).sum())) / 201
    oracle = dict(f=float(f_or[0]), c_star=float(c_or[0]), p_perm=float(p_or),
                  cagr=float(CL.cagr(r_or)), mean_expo=float(w_or.mean()))
    # 결정성
    ev2 = evaluate(data["R1_ma10"], "R1_ma10", ROWS["R1_ma10"]["seed"])
    det = float(abs(ev2["d"] - res["R1_ma10"]["d"]))

    out = dict(recon=recon, identity=ident, exchange=exch, oracle=oracle, determinism=det,
               rows=res, meta=dict(n=int(len(A["x"])), window_end="2026-10", cost=COST,
                                   nplc=NPLC, block=BLK, seed=SEED, delta=DELTA))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("SELFTEST", json.dumps(dict(recon=recon, identity=ident, exchange=exch, oracle=oracle, det=det),
                                 ensure_ascii=False))


if __name__ == "__main__":
    main()
