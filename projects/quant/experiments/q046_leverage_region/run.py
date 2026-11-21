"""q046 — 18~20% 구간은 배율에서 나온다. 조달을 올려도 남는가.

사전등록: projects/quant/prereg.md §q046_leverage_region (fc2aa5a).

혼합(총수익 규약): EQ3T = 1/3 C0 + 1/3 G + 1/3 T, LB1 = 1/2 C0 + 1/2 T
배율: r(L, s) = L*M - (L-1)*(rf + s/12)
판정: f_i = CAGR_i(L=2.086, s=2.0%) - CAGR_C0(L=1),  그리고 MDD_i(2.086) > -50%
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
import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402

BP = 5.0
LO, HI = "2004-01", "2026-08"
L_JUDGE = 2.086
S_JUDGE = 0.020
L_GRID = [1.00, 1.25, 1.50, 1.75, 2.00, 2.25, 2.50, 2.75, 3.00]
S_GRID = [0.004, 0.012, 0.020]
ASSETS = Q6B.ASSETS


def total_with_cash(card) -> pd.Series:
    ret, wts = card
    if isinstance(wts, pd.Series):
        gross = wts.abs()
    else:
        gross = wts.abs().sum(axis=1)
    tb = S.tb_month()
    cash = (1.0 - gross).clip(lower=0.0) * tb.reindex(ret.index).fillna(0.0)
    return ret + cash


def month_idx(r: pd.Series) -> pd.Series:
    r = r.copy()
    r.index = pd.PeriodIndex(r.index, freq="M")
    return r.groupby(level=0).last()


def metrics(r: pd.Series, rf: pd.Series) -> dict:
    r = r[(r.index >= pd.Period(LO, "M")) & (r.index <= pd.Period(HI, "M"))].dropna()
    n = len(r)
    eq = (1.0 + r).cumprod()
    cagr = (eq.iloc[-1] ** (12.0 / n) - 1.0) * 100.0
    mdd = ((eq / eq.cummax()) - 1.0).min() * 100.0
    ex = r - rf.reindex(r.index).fillna(0.0)
    sharpe = float(ex.mean() / ex.std() * np.sqrt(12)) if ex.std() > 0 else np.nan
    return {"cagr": round(float(cagr), 2), "mdd": round(float(mdd), 2),
            "sharpe": round(float(sharpe), 3),
            "vol": round(float(r.std() * np.sqrt(12) * 100), 2), "months": int(n)}


def main() -> dict:
    A.COST_BPS = BP
    tb = S.tb_month()
    rfm = month_idx(tb)
    b = Q6B.monthly_books(0)
    D0 = pd.DatetimeIndex(b["m"]["D"])

    c0 = S.mret_daily(A.simulate(ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")["r"])
    G = month_idx(total_with_cash(S.gold_card(tb, BP)))
    T = month_idx(total_with_cash(S.tsmom_card(tb, BP)))
    C0m = month_idx(c0)

    idx = C0m.index.intersection(G.index).intersection(T.index)
    C0m, G, T = C0m.reindex(idx), G.reindex(idx), T.reindex(idx)
    rf = rfm.reindex(idx).fillna(0.0)

    mixes = {"EQ3T": (C0m + G + T) / 3.0, "LB1": 0.5 * C0m + 0.5 * T}

    # 기준선
    b0 = month_idx(S.mret_daily(A.simulate(ASSETS[["SPX"]], pd.DataFrame({"SPX": 1.0}, index=D0), fin_mode="tb")["r"]))
    b1 = month_idx(S.mret_daily(A.simulate(ASSETS[["SPX", "B10"]],
                                           pd.DataFrame({"SPX": 0.6, "B10": 0.4}, index=D0), fin_mode="tb")["r"]))
    out = {"baselines": {"B0": metrics(b0, rf), "B1": metrics(b1, rf), "C0": metrics(C0m, rf)},
           "window": [LO, HI], "L_judge": L_JUDGE, "S_judge": S_JUDGE, "grid": {}, "judge": {}}
    print("baselines", json.dumps(out["baselines"], ensure_ascii=False), flush=True)

    for nm, M in mixes.items():
        cells = {}
        for s in S_GRID:
            for L in L_GRID:
                r = L * M - (L - 1.0) * (rf + s / 12.0)
                cells[f"L{L:.2f}_s{s*100:.1f}"] = metrics(r, rf)
        # Sharpe 최대 배율(조달 0.4% 기준)
        sc = {L: cells[f"L{L:.2f}_s0.4"]["sharpe"] for L in L_GRID}
        Ls = max(sc, key=lambda k: sc[k])
        # 판정값
        rj = L_JUDGE * M - (L_JUDGE - 1.0) * (rf + S_JUDGE / 12.0)
        mj = metrics(rj, rf)
        # 손익분기 스프레드(f = 0), 0~20% 이분 탐색
        base = out["baselines"]["C0"]["cagr"]

        def fval(s: float) -> float:
            r = L_JUDGE * M - (L_JUDGE - 1.0) * (rf + s / 12.0)
            return metrics(r, rf)["cagr"] - base

        lo_, hi_ = 0.0, 0.20
        sstar = None
        if fval(0.020) >= 0:
            sstar = float("nan")  # 20%에서도 남음
        elif fval(0.0) < 0:
            sstar = -1.0            # 무비용에서도 못 넘음
        else:
            for _ in range(60):
                mid = (lo_ + hi_) / 2
                if fval(mid) >= 0:
                    lo_ = mid
                else:
                    hi_ = mid
            sstar = lo_
        out["grid"][nm] = cells
        out["judge"][nm] = {"f": round(mj["cagr"] - base, 2), "at_s2.0": mj,
                            "L_star": Ls, "s_star": (None if sstar != sstar else round(sstar * 100, 2)),
                            "mdd_judge": mj["mdd"]}
        print(nm, "f", out["judge"][nm]["f"], "MDD", mj["mdd"],
              "L*", Ls, "s*", out["judge"][nm]["s_star"], flush=True)

    ok = all(v["f"] >= 0 and v["mdd_judge"] > -50.0 for v in out["judge"].values())
    out["verdict"] = ("채택: 조달 2.0%에서도 두 책이 C0를 앞서고 마진콜 문턱 밖이다" if ok
                      else "기각: 조달을 올리면 배율 구간이 C0를 못 넘거나 문턱에 닿는다")
    (HERE / "result.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    print(out["verdict"])
    return out


if __name__ == "__main__":
    main()
