"""q006 진단 — 재현 대조(M1), 근사 오차(M6), 반쪽(M7), 순위(M5), 규칙 공백 점검."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "projects/quant/code"))
import c0_lib as A  # noqa: E402  공용 자료·규칙(D-0062)
import run as R

res = json.loads((A.OUT / "result.json").read_text())
out = {}

# ---- M6-a: 10년물 합성 대 실측 ETF (2004-01-02~) ----
def cagr(s: pd.Series, start="2004-01-02") -> float:
    x = s[(s.index >= start) & (s.index <= A.END)].fillna(0.0)
    yrs = (x.index[-1] - x.index[0]).days / 365.25
    return float(((1.0 + x).cumprod().iloc[-1]) ** (1.0 / yrs) - 1.0) * 100


b10_tr = (1.0 + A.R_B10).cumprod().pct_change().fillna(0.0)
out["bond_synth_vs_etf"] = {
    "synth_10y_cagr": round(cagr(b10_tr), 2),
    "ief_adjclose_cagr": round(cagr(A.ief.pct_change().reindex(A.CAL).fillna(0.0)), 2),
    "tlt_adjclose_cagr": round(cagr(A.tlt.pct_change().reindex(A.CAL).fillna(0.0)), 2),
    "ief_years": [str(A.ief.index[0].date()), str(A.ief.index[-1].date())],
}

# ---- M6-b: 금 연결 구간 값 차 ----
ov = A.gold_old.index.intersection(A.gold_new.index)
diff = (A.gold_new.reindex(ov) / A.gold_old.reindex(ov) - 1.0).abs()
out["gold_splice"] = {"overlap_days": int(len(ov)), "max_rel_diff": float(diff.max()),
                      "median_rel_diff": float(diff.median()),
                      "first_new": str(A.gold_new.index[0].date())}

# ---- 사후 진단: 혼합의 TV 전후 MDD와 평균 배율 ----
det = {}
for k in (0,):
    b = R.monthly_books(k)
    D = pd.DatetimeIndex(b["m"]["D"])
    mix = R.combine([b["C0"] * 0.5, b["G"] * 0.5], D)
    r_mix = A.simulate(A.__dict__["ASSETS"] if False else R.ASSETS, mix, fin_mode="tb")["r"]
    sc = A.leverage_overlay(r_mix)  # 주의: 이것은 수익 시리즈이고 배율이 아니다
    rm = r_mix[(r_mix.index >= A.MAIN_START)]
    eqm = (1.0 + rm).cumprod()
    det["R0430_unlevered"] = {"cagr": round(cagr(rm), 2), "mdd": round(float((eqm / eqm.cummax() - 1).min()) * 100, 2)}
    sel = sc[(sc.index >= A.MAIN_START)]
    det["R0430_scale"] = {"mean": round(float(sel.mean()), 3), "p10": round(float(sel.quantile(0.1)), 3),
                          "p90": round(float(sel.quantile(0.9)), 3), "max": round(float(sel.max()), 3)}
    # 금 슬리브 단독 낙폭
    g = b["G"]["GOLD"].reindex(D)
    gr = (g.shift(1).fillna(0.0) * R.ASSETS["GOLD"].reindex(D).replace(0.0, np.nan)).fillna(0.0)
    det["G_sleeve_avg_weight"] = round(float(g.mean()), 3)
out["posthoc"] = det

# ---- M5: 순위 대조 ----
imported = {"C0": 12.06, "R0430": 13.76, "R0572": 14.46, "R0563": 13.62}
mine = {k: res["books"][k]["reality_11off"]["cagr"] for k in imported}
imp_rank = pd.Series(imported).rank()
my_rank = pd.Series(mine).rank()
out["M5"] = {"imported": imported, "mine": mine,
             "spearman": round(float(imp_rank.corr(my_rank, method="pearson")), 3),
             "order_imported": list(pd.Series(imported).sort_values(ascending=False).index),
             "order_mine": list(pd.Series(mine).sort_values(ascending=False).index)}

# ---- M7: 반쪽 ΔCAGR(C0 대비) ----
h = {}
for nm, b in res["books"].items():
    h[nm] = {"h1_cagr": b["half1"]["cagr"], "h2_cagr": b["half2"]["cagr"]}
c0 = h["C0"]
out["M7"] = {nm: {"h1_pp": round(v["h1_cagr"] - c0["h1_cagr"], 2), "h2_pp": round(v["h2_cagr"] - c0["h2_cagr"], 2)}
             for nm, v in h.items()}

# ---- M1: 재현 판정 ----
c0r = res["books"]["C0"]["repro_1990"]
d = {"d_cagr": round(c0r["cagr"] - 12.06, 2), "d_mdd": round(c0r["mdd"] + 27.9, 2), "d_sharpe": round(c0r["sharpe"] - 0.72, 3)}
d["ok"] = bool(abs(d["d_cagr"]) <= 2.0 and abs(d["d_mdd"]) <= 5.0 and abs(d["d_sharpe"]) <= 0.15)
out["M1"] = {"mine_1990": c0r, "imported": {"cagr": 12.06, "mdd": -27.9, "sharpe": 0.72}, **d}
out["M1_alt_fin"] = res["books"]["C0_y10"]["repro_1990"]

(A.OUT / "diagnostics.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(json.dumps(out, ensure_ascii=False, indent=1))
