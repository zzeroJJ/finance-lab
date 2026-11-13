"""q006 실행 본체. analyze.py의 자료·규칙을 그대로 쓰고 책을 조립한다."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import analyze as A

CAL = A.CAL
KS = A.KS

ASSETS = pd.DataFrame({"SPX": A.R_SPX, "B10": A.R_B10, "GOLD": A.gold_d.pct_change().fillna(0.0)})
for name in A.sect_d.columns:
    ASSETS[name] = A.sect_d[name].pct_change().fillna(0.0)
ASSETS = ASSETS.fillna(0.0)


def monthly_books(k: int):
    """k 오프셋에서 책별 목표 가중치(인덱스 = 결정일 D)."""
    m, sect_m = A.monthly_view(k)
    T = A.c0_targets(m)                      # index lab, cols S,B,D
    w_c0 = pd.DataFrame({"SPX": T["S"].to_numpy(), "B10": T["B"].to_numpy()}, index=pd.DatetimeIndex(T["D"]))
    w_c0 = w_c0[~w_c0.index.duplicated(keep="last")]

    # --- 금 추세 슬리브 G: 12개월 초과수익 > 0 & 36개월 변동성 10% 목표(상한 2) ---
    gp, tbi = m["gold"], m["tbill_idx"]
    g_exc12 = gp / gp.shift(12) - tbi / tbi.shift(12)
    g_vol = gp.pct_change().rolling(36, min_periods=24).std() * np.sqrt(12)
    g_scale = (0.10 / g_vol).clip(upper=2.0)
    g_w = g_scale.where(g_exc12 > 0, 0.0).fillna(0.0)
    w_g = pd.DataFrame({"GOLD": g_w.to_numpy()}, index=pd.DatetimeIndex(m["D"]))

    # --- RP3T: 역변동성(36개월, 최소 24) × 12개월 추세 ---
    px = pd.DataFrame({"SPX": m["spx_tr"], "B10": m["b10"], "GOLD": m["gold"]}, index=m.index)
    tbpx = m["tbill_idx"]
    ret = pd.DataFrame({c: px[c].pct_change() - tbpx.pct_change() for c in px})
    vol = ret.rolling(36, min_periods=24).std()
    inv = (1.0 / vol).replace([np.inf, -np.inf], np.nan)
    w = inv.div(inv.sum(axis=1), axis=0)
    mom12 = px.pct_change(12).sub(tbpx.pct_change(12), axis=0)
    w = w.where(mom12 > 0, 0.0).fillna(0.0)
    w_rp = pd.DataFrame(w.to_numpy(), index=pd.DatetimeIndex(m["D"]), columns=["SPX", "B10", "GOLD"])

    # --- R0563 대체판: C0의 S를 섹터 12개월 수익 상위 5 동일가중으로 ---
    sec_ret12 = sect_m / sect_m.shift(12) - 1.0
    rows = {}
    for i, d in enumerate(pd.DatetimeIndex(T["D"])):
        lab = T.index[i]
        s_w = float(T["S"].iloc[i])
        cand = sec_ret12.loc[lab].dropna()
        if len(cand) < 5:
            rows[d] = {"SPX": s_w}
            continue
        top = cand.nlargest(5).index
        rows[d] = {c: s_w / 5.0 for c in top}
    w_563 = pd.DataFrame.from_dict(rows, orient="index").fillna(0.0)
    w_563["B10"] = T["B"].to_numpy()

    return {"m": m, "T": T, "C0": w_c0, "G": w_g, "RP": w_rp, "R0563": w_563}


def combine(cols: dict, dates) -> pd.DataFrame:
    out = pd.DataFrame(0.0, index=pd.DatetimeIndex(dates), columns=list(ASSETS.columns))
    for w in cols:
        for c in w.columns:
            out[c] = out[c].add(w[c].reindex(out.index).fillna(0.0), fill_value=0.0)
    return out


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
    (A.OUT / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    for nm, b in out["books"].items():
        print(nm, b["reality_11off"], "k0", b["k0"]["cagr"], b["k0"]["mdd"], b["turnover"])
    print("detail", detail)
    return out


if __name__ == "__main__":
    run()
