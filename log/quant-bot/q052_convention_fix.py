"""정정 — q046·q050·q051을 총수익 규약 B(카드 그대로, 현금 이중 가산 없음)로 다시 계산.

배경: total_with_cash()가 카드가 이미 포함한 T-bill을 한 번 더 더했다(gold 보유0월 수익-tb 최대차 0.0으로 확인).
영향: EQ3T·LB1 성과를 1배에서 약 0.4%p, 2.086배에서 약 0.9%p 올렸다. C0·B0·B1은 영향 없다.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = Path("/home/rakazo/bots/cmwc4awwnzdyavx4uu5l05d2p/finance-lab")
sys.path.insert(0, str(REPO / "projects/quant/code"))
sys.path.insert(0, str(REPO / "projects/quant/lib"))
sys.path.insert(0, str(REPO / "projects/quant/experiments/q051_turnover_cost"))

import c0_lib as A  # noqa: E402
import run as Q51  # noqa: E402
import sleeves as S  # noqa: E402

BP = 5.0
LO, HI = "2004-01", "2026-08"
LEV = 2.086
SPREAD = 0.020
LEVELS = (5.0, 10.0, 20.0, 30.0, 50.0)


def stat(r, tb):
    r = r.dropna()
    eq = (1.0 + r).cumprod()
    cagr = float(eq.iloc[-1] ** (12.0 / len(r)) - 1.0) * 100
    mdd = float((eq / eq.cummax() - 1.0).min()) * 100
    ex = r - tb.reindex(r.index).fillna(0.0)
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2),
            "sharpe": round(float(ex.mean() / ex.std() * np.sqrt(12)), 3)}


def lev_path(M, gross, tb_, Lser, bp, legto=None, spread=SPREAD):
    idx = M.index
    fin = tb_.reindex(idx).fillna(0.0) + spread / 12.0
    lt = legto.reindex(idx).fillna(0.0) if legto is not None else 0.0 * M
    cost = (Lser * lt + Lser.diff().abs().fillna(0.0) * gross.reindex(idx).fillna(0.0)) * bp / 1e4
    return Lser * M - (Lser - 1.0) * fin - cost


tb = S.tb_month()
Wc, Wg, Wt, R, chk = Q51.build(tb)
lo, hi = pd.Period(LO, "M"), pd.Period(HI, "M")
R = R[(R.index >= lo) & (R.index <= hi)]

G = Q51.month_idx(S.gold_card(tb, BP)[0])
T = Q51.month_idx(S.tsmom_card(tb, BP)[0])
D = pd.DataFrame({"C0": R["C0"], "G": G, "T": T}).reindex(R.index).dropna()

gross = {"EQ3T": (Q51.leg_turnover(Wc).reindex(D.index) + Q51.leg_turnover(Wg).reindex(D.index)
                  + Q51.leg_turnover(Wt).reindex(D.index)) / 3.0,
         "LB1": (Q51.leg_turnover(Wc).reindex(D.index) * 0.5
                 + Q51.leg_turnover(Wt).reindex(D.index) * 0.5)}
mix = {"EQ3T": (D["C0"] + D["G"] + D["T"]) / 3.0, "LB1": 0.5 * D["C0"] + 0.5 * D["T"]}

out = {"diag": {"tsmom_check": chk.to_dict(), "window": [LO, HI],
                "note": "총수익 규약 B(카드 그대로). total_with_cash 이중 가산 제거."},
       "c0": stat(D["C0"], tb), "books": {}}

spx_m = S.mret_daily(A.R_SPX)
spx_m.index = pd.PeriodIndex(spx_m.index, freq="M")

for nm, M in mix.items():
    g = gross[nm]
    Lfix = pd.Series(float(LEV), index=M.index)
    d = {}
    for s in (0.004, 0.020):
        d[f"q046_fixed_s{s*100:.1f}"] = stat(lev_path(M, g, tb, Lfix, BP, spread=s), tb)
    legto = {"EQ3T": (Q51.leg_turnover(Wc).reindex(M.index) / 3.0
                      + Q51.leg_turnover(Wg).reindex(M.index) / 3.0
                      + Q51.leg_turnover(Wt).reindex(M.index) / 3.0),
             "LB1": (Q51.leg_turnover(Wc).reindex(M.index) * 0.5
                     + Q51.leg_turnover(Wt).reindex(M.index) * 0.5)}[nm]
    for lvl in LEVELS:
        d[f"q051_bp{lvl:.0f}"] = stat(lev_path(M, g, tb, Lfix, lvl, legto=legto), tb)
    r_spx = spx_m.groupby(level=0).last().reindex(M.index).fillna(0.0)
    px = (1.0 + r_spx).cumprod()
    trend = (px > px.rolling(12).mean()).fillna(False)
    vol36 = M.rolling(36).std(ddof=1)
    lowvol = (vol36 < vol36.rolling(60).median()).fillna(False)
    for cname, on in {"trend": trend, "vol": lowvol,
                      "and": trend & lowvol, "or": trend | lowvol}.items():
        raw = pd.Series(np.where(on.to_numpy(), 2.5, 1.0), index=M.index).shift(1)
        k = LEV / float(raw.mean())
        d[f"q050_{cname}"] = stat(lev_path(M, g, tb, raw * k, BP, legto=legto), tb)
    out["books"][nm] = d
    print(nm, json.dumps(d, ensure_ascii=False), flush=True)

(HERE / "q052_convention_fix.json").write_text(json.dumps(out, ensure_ascii=False, indent=1),
                                                encoding="utf-8")
print("saved")
