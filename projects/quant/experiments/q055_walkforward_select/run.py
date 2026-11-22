"""q055 — 과거 5년 성과로 매년 책을 다시 고르면 C0 1배를 이기는가.

사전등록: projects/quant/prereg.md §q055_walkforward_select.

후보 12개는 전부 기존 사전등록 실험의 고정 규칙이다(새 파라미터 없음).
매년 12월까지의 60개월 자료로 점수를 내고 다음 1~12월 그 책을 쓴다.
규칙 A: 60개월 Sharpe 최대. 규칙 B: 60개월 MDD 최소(낙폭 얕은 책).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "projects/quant/code"))
sys.path.insert(0, str(REPO / "projects/quant/lib"))

import c0_books as Q6B  # noqa: E402

A = __import__("c0_lib")
A.COST_BPS = 0.0
import c0_lib as A  # noqa: E402,E402
import sleeves as S  # noqa: E402

A.COST_BPS = 0.0
BP = 0.0                      # 판정은 거래비용 0 (연 1회 교체라 무시)
SPREAD = 0.020                # 조달 스프레드 2.0%/yr
LO, HI = "2004-01", "2026-08"
WF_LO, WF_HI = "2010-01", "2026-08"
SCORE_WIN = 60
BLOCK, NBOOT = 12, 2000
THR_MDD = 0.10


def month_idx(r: pd.Series) -> pd.Series:
    r = r.copy()
    r.index = pd.PeriodIndex(r.index, freq="M")
    return r.groupby(level=0).last()


def cards(tb: pd.Series):
    b = Q6B.monthly_books(0)
    m = b["m"]
    c0 = month_idx(S.mret_daily(A.simulate(Q6B.ASSETS[["SPX", "B10"]], b["C0"],
                                          fin_mode="tb")["r"]))
    g = month_idx(S.gold_card(tb, BP)[0])
    t = month_idx(S.tsmom_card(tb, BP)[0])

    # RP3T: 역변동성 × 12개월 추세 (c0_books의 RP 가중치 그대로)
    px = pd.DataFrame({"SPX": m["spx_tr"], "B10": m["b10"], "GOLD": m["gold"]}, index=m.index)
    w_rp = b["RP"]
    w_rp.index = pd.PeriodIndex(w_rp.index, freq="M")
    r_asset = px.pct_change()
    r_asset.index = pd.PeriodIndex(r_asset.index, freq="M")
    tb_m = tb.copy()
    tb_m.index = pd.PeriodIndex(tb_m.index, freq="M")
    w_use = w_rp.groupby(level=0).last().shift(1)
    idx = w_use.index.intersection(r_asset.index)
    w_use = w_use.reindex(idx).fillna(0.0)
    gross = w_use.sum(axis=1)
    rp = (w_use * r_asset.reindex(idx)[["SPX", "B10", "GOLD"]]).sum(axis=1) \
        + (1.0 - gross).clip(lower=0.0) * tb_m.reindex(idx).fillna(0.0)
    return c0, g, t, rp


def mix(c0: pd.Series, g: pd.Series, t: pd.Series, rp: pd.Series) -> dict:
    D = pd.DataFrame({"C0": c0, "G": g, "T": t}).dropna()
    eq3t = (D * (1.0 / 3.0)).sum(axis=1)
    D2 = pd.DataFrame({"C0": c0, "T": t}).dropna()
    lb1 = (D2 * 0.5).sum(axis=1)
    return {"EQ3T": eq3t, "LB1": lb1, "RP": rp.dropna()}


def lev(M: pd.Series, L: float, tb: pd.Series) -> pd.Series:
    fin = tb.reindex(M.index).fillna(0.0) + SPREAD / 12.0
    return L * M - (L - 1.0) * fin


def stats(r: pd.Series, tb: pd.Series) -> dict:
    r = r.dropna()
    if len(r) < 24:
        return {}
    eq = (1.0 + r).cumprod()
    yrs = len(r) / 12.0
    cagr = float(eq.iloc[-1] ** (1.0 / yrs) - 1.0) * 100
    mdd = float((eq / eq.cummax() - 1.0).min()) * 100
    tbm = tb.copy()
    tbm.index = pd.PeriodIndex(tbm.index, freq="M")
    ex = r - tbm.reindex(r.index).fillna(0.0)
    sd = float(ex.std(ddof=1))
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2),
            "sharpe": round(float(ex.mean() / sd * np.sqrt(12.0)), 3) if sd else None,
            "vol": round(sd * np.sqrt(12.0) * 100, 2), "months": int(len(r)),
            "start": str(r.index[0]), "end": str(r.index[-1])}


def score(r: pd.Series, tb: pd.Series, rule: str) -> float:
    s = stats(r, tb)
    if not s:
        return -np.inf
    return s["sharpe"] if rule == "A" else -s["mdd"]


def block_boot(j: pd.DataFrame, seed: int = 7) -> float:
    """짝 블록 부트스트랩: p(ΔMDD <= 0)."""
    a = j.iloc[:, 0].to_numpy(float)
    b = j.iloc[:, 1].to_numpy(float)
    n = len(a)
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / BLOCK))
    out = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n - BLOCK, nb)
        pos = np.concatenate([np.arange(s, s + BLOCK) for s in st])[:n]
        ea = np.cumprod(1.0 + a[pos])
        eb = np.cumprod(1.0 + b[pos])
        ma = float((ea / np.maximum.accumulate(ea) - 1.0).min()) * 100
        mb = float((eb / np.maximum.accumulate(eb) - 1.0).min()) * 100
        out[i] = ma - mb
    return float((out <= 0.0).mean()), float(np.median(out))


def boot_cagr(j: pd.DataFrame, seed: int = 13) -> float:
    a = j.iloc[:, 0].to_numpy(float)
    b = j.iloc[:, 1].to_numpy(float)
    n = len(a)
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / BLOCK))
    yrs = n / 12.0
    out = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n - BLOCK, nb)
        pos = np.concatenate([np.arange(s, s + BLOCK) for s in st])[:n]
        ca = float(np.prod(1.0 + a[pos])) ** (1.0 / yrs)
        cb = float(np.prod(1.0 + b[pos])) ** (1.0 / yrs)
        out[i] = ca - cb
    return float((out <= 0.0).mean()), float(np.median(out))


def walk_forward(cands: dict, tb: pd.Series, rule: str, lo: pd.Period, hi: pd.Period):
    picks, parts = [], []
    for y in range(lo.year, hi.year + 1):
        dec = pd.Period(f"{y}-12", "M")
        hist_lo = dec - (SCORE_WIN - 1)
        hist = pd.DataFrame({k: v.reindex(pd.period_range(hist_lo, dec, freq="M"))
                             for k, v in cands.items()}).dropna()
        if len(hist) < SCORE_WIN:
            continue
        sc = {k: score(hist[k], tb, rule) for k in hist.columns}
        best = max(sc, key=sc.get)
        nxt = pd.period_range(pd.Period(f"{y + 1}-01", "M"),
                              min(pd.Period(f"{y + 1}-12", "M"), hi), freq="M")
        seg = cands[best].reindex(nxt)
        parts.append(seg)
        picks.append({"score_year": y, "pick": best, "sharpe": sc[best],
                      "apply": [str(nxt[0]), str(nxt[-1])]})
    return pd.concat(parts).dropna(), picks


def main() -> dict:
    tb = S.tb_month()
    c0, g, t, rp = cards(tb)
    mx = mix(c0, g, t, rp)

    cands = {}
    for L in (1.0, 1.5, 3.0):
        cands[f"C0_L{L:g}"] = lev(c0, L, tb)
    for L in (1.0, 1.5, 2.086, 3.0):
        cands[f"EQ3T_L{L:g}"] = lev(mx["EQ3T"], L, tb)
    for L in (1.0, 1.5, 2.086, 3.0):
        cands[f"LB1_L{L:g}"] = lev(mx["LB1"], L, tb)
    cands["RP_L1.5"] = lev(mx["RP"], 1.5, tb)

    lo, hi = pd.Period(LO, "M"), pd.Period(HI, "M")
    cands = {k: v[(v.index >= lo) & (v.index <= hi)].dropna() for k, v in cands.items()}

    wlo, whi = pd.Period(WF_LO, "M"), pd.Period(WF_HI, "M")
    base = cands["C0_L1"].reindex(pd.period_range(wlo, whi, freq="M"))

    spx_m = month_idx(S.mret_daily(A.R_SPX))
    b1 = 0.6 * spx_m + 0.4 * month_idx(S.mret_daily(A.R_B10))

    out = {"window": [LO, HI], "wf_window": [WF_LO, WF_HI],
           "n_candidates": len(cands), "candidates": list(cands),
           "score_win": SCORE_WIN, "spread": SPREAD, "bp": BP,
           "benchmarks": {
               "B0_spx_full": stats(spx_m[(spx_m.index >= lo) & (spx_m.index <= hi)], tb),
               "B1_60_40_full": stats(b1[(b1.index >= lo) & (b1.index <= hi)], tb),
               "C0_1x_full": stats(cands["C0_L1"], tb),
               "C0_1x_wfwin": stats(base, tb)},
           "rules": {}}

    for rule in ("A", "B"):
        wf, picks = walk_forward(cands, tb, rule, lo, whi)
        wf = wf[(wf.index >= wlo) & (wf.index <= whi)]
        H1 = (WF_LO, "2018-04")
        H2 = ("2018-05", WF_HI)
        d = pd.concat([wf, base], axis=1, join="inner").dropna()
        p_mdd, med_mdd = block_boot(d)
        p_cagr, med_cagr = boot_cagr(d)
        s_wf, s_b = stats(wf, tb), stats(base, tb)
        h1 = pd.concat([wf[(wf.index >= pd.Period(H1[0], "M")) & (wf.index <= pd.Period(H1[1], "M"))],
                        base[(base.index >= pd.Period(H1[0], "M")) & (base.index <= pd.Period(H1[1], "M"))]],
                       axis=1, join="inner").dropna()
        h2 = pd.concat([wf[(wf.index >= pd.Period(H2[0], "M")) & (wf.index <= pd.Period(H2[1], "M"))],
                        base[(base.index >= pd.Period(H2[0], "M")) & (base.index <= pd.Period(H2[1], "M"))]],
                       axis=1, join="inner").dropna()

        def dpair(x):
            sa, sb = stats(x.iloc[:, 0], tb), stats(x.iloc[:, 1], tb)
            return round(sa["cagr"] - sb["cagr"], 2), round(sa["mdd"] - sb["mdd"], 2)

        dc_h1, dm_h1 = dpair(h1)
        dc_h2, dm_h2 = dpair(h2)
        d_cagr = round(s_wf["cagr"] - s_b["cagr"], 2)
        d_mdd = round(s_wf["mdd"] - s_b["mdd"], 2)
        sign_ok = (np.sign(dc_h1) == np.sign(dc_h2)) and (np.sign(dm_h1) == np.sign(dm_h2))
        f = min(d_cagr, d_mdd)
        passed = bool(f > 0 and p_mdd < THR_MDD and sign_ok)
        out["rules"][rule] = {
            "wf": s_wf, "base": s_b, "d_cagr": d_cagr, "d_mdd": d_mdd, "f": f,
            "p_mdd": p_mdd, "med_mdd": med_mdd, "p_cagr": p_cagr, "med_cagr": med_cagr,
            "H1": {"d_cagr": dc_h1, "d_mdd": dm_h1},
            "H2": {"d_cagr": dc_h2, "d_mdd": dm_h2},
            "sign_ok": bool(sign_ok), "pass": passed,
            "picks": picks,
            "pick_counts": {k: sum(1 for p in picks if p["pick"] == k)
                            for k in sorted({p["pick"] for p in picks})},
        }
        print(rule, json.dumps(out["rules"][rule], ensure_ascii=False)[:400], flush=True)

    npass = [r for r, v in out["rules"].items() if v["pass"]]
    out["verdict"] = ("채택: 규칙 " + ", ".join(npass)) if npass else \
        "기각: 두 선택 규칙 다 f 문턱 미달 또는 부호 불일치"
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1),
                                      encoding="utf-8")
    print(out["verdict"])
    return out


if __name__ == "__main__":
    main()
