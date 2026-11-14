"""q006 실행 본체. 자료·규칙은 `projects/quant/code/c0_lib.py`, 책 조립은 `c0_books.py`를 쓴다.

2026-11-14 구조 통일(D-0062)로 공용 부분을 `projects/quant/code/`로 올렸다. 계산식은 그대로다.
실행: /home/rakazo/venv/bin/python run.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "projects/quant/code"))

import c0_books as Q6B  # noqa: E402
import c0_lib as A  # noqa: E402

CAL = A.CAL
KS = A.KS
ASSETS = Q6B.ASSETS
monthly_books = Q6B.monthly_books
combine = Q6B.combine
OUT = HERE


def run():
    per_k = {n: {} for n in ("B0", "B1", "C0", "C0_y10", "R0430", "R0572", "R0563")}
    turns = {n: {} for n in per_k}
    detail = {}
    for k in KS:
        b = monthly_books(k)
        D = pd.DatetimeIndex(b["m"]["D"])
        # B0 / B1
        b0 = pd.DataFrame({"SPX": 1.0}, index=D)
        b1 = pd.DataFrame({"SPX": 0.6, "B10": 0.4}, index=D)
        # C0
        s_c0 = A.simulate(ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")
        s_c0y = A.simulate(ASSETS[["SPX", "B10"]], b["C0"], fin_mode="y10")
        # R0430 = C0/금추세 50/50
        mix = combine([b["C0"] * 0.5, b["G"] * 0.5], D)
        r_mix = A.simulate(ASSETS, mix, fin_mode="tb")["r"]
        # R0572 = C0/RP3T 50/50
        mix2 = combine([b["C0"] * 0.5, b["RP"] * 0.5], D)
        r_mix2 = A.simulate(ASSETS, mix2, fin_mode="tb")["r"]
        # R0563
        s563 = A.simulate(ASSETS, b["R0563"], fin_mode="tb")
        r_563 = s563["r"]

        for nm, sim in (("B0", A.simulate(ASSETS[["SPX"]], b0)),
                        ("B1", A.simulate(ASSETS[["SPX", "B10"]], b1)),
                        ("C0", s_c0), ("C0_y10", s_c0y)):
            per_k[nm][k] = sim["r"]
            turns[nm][k] = sim["turn"]
        per_k["R0430"][k] = A.leverage_overlay(r_mix)
        per_k["R0572"][k] = A.leverage_overlay(r_mix2)
        per_k["R0563"][k] = A.leverage_overlay(r_563)
        def mturn(w: pd.DataFrame) -> pd.Series:
            d = w.reindex(columns=ASSETS.columns).fillna(0.0).sort_index()
            ch = d.diff().abs().sum(axis=1).fillna(d.iloc[0].abs().sum())
            s = pd.Series(0.0, index=CAL)
            s.loc[d.index] = ch.to_numpy()
            return s
        turns["R0430"][k] = mturn(mix)
        turns["R0572"][k] = mturn(mix2)
        turns["R0563"][k] = s563["turn"]
        if k == 0:
            detail = {"branches": b["T"]["branch"].value_counts().to_dict(),
                      "c0_last": {"S": float(b["C0"]["SPX"].iloc[-1]), "B": float(b["C0"]["B10"].iloc[-1]),
                                  "date": str(b["C0"].index[-1].date())},
                      "mix_gross": float(mix.sum(axis=1).max()),
                      "mix2_gross": float(mix2.sum(axis=1).max()),
                      "avg_rp_gross": float(b["RP"].sum(axis=1).mean()),
                      "avg_g_gold": float(b["G"]["GOLD"].mean())}

    out = {"params": {"cost_bps": A.COST_BPS, "ks": list(KS), "main_start": A.MAIN_START,
                      "repro_start": A.REPRO_START, "end": A.END, "tv": A.TV, "tb_spread": A.TB,
                      "tb_alt": A.TB_ALT},
           "books": {}, "detail": detail, "data_hashes": {}}
    for nm, d in per_k.items():
        r = pd.concat(d.values(), axis=1).mean(axis=1)
        book = {"reality_11off": A.metrics(r), "k0": A.metrics(d[0]),
                "half1": A.metrics(r, A.MAIN_START), "half2": A.metrics(r, "2016-01-01")}
        book["turnover"] = A.turnover_annual(pd.concat(turns[nm].values(), axis=1).mean(axis=1))
        out["books"][nm] = book
    # 재현 대조: C0 1990~
    out["books"]["C0"]["repro_1990"] = A.metrics(pd.concat(per_k["C0"].values(), axis=1).mean(axis=1), A.REPRO_START)
    out["books"]["C0_y10"]["repro_1990"] = A.metrics(pd.concat(per_k["C0_y10"].values(), axis=1).mean(axis=1), A.REPRO_START)
    out["books"]["B0"]["repro_1990"] = A.metrics(pd.concat(per_k["B0"].values(), axis=1).mean(axis=1), A.REPRO_START)
    # 반쪽 Δ (C0 대비): 2004-2015 / 2016-2026 은 half1/half2로 계산해 results.md에서 뺀다
    out["series_monthly"] = {nm: ((1.0 + pd.concat(d.values(), axis=1).mean(axis=1))
                                  .resample("ME").prod() - 1.0).round(6).to_dict()
                             for nm, d in per_k.items()}
    out["series_monthly"] = {nm: {str(k.date()): v for k, v in s.items()} for nm, s in out["series_monthly"].items()}
    for fn in ("sp500_tr_yahoo_1d.csv", "sp500_yahoo_1d.csv", "fred_dgs10_20261113.csv",
               "dtb3_fred_20261113.csv", "shiller_ie_data_monthly.csv",
               "fid_select_adjclose_20261113.csv.gz", "gold_gcf_yahoo_1d.csv",
               "gold_gcf_yahoo_1d_20261027.csv", "tlt_yahoo_1d.csv", "ief_yahoo_1d.csv"):
        out["data_hashes"][fn] = A.sha(A.RAW / fn)
    (OUT / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    for nm, b in out["books"].items():
        print(nm, b["reality_11off"], "k0", b["k0"]["cagr"], b["k0"]["mdd"], b["turnover"])
    print("detail", detail)
    return out


if __name__ == "__main__":
    run()
