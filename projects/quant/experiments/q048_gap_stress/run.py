"""q048 — 시가가 문턱 아래로 열리는 날이 있는가(갭 스트레스).

사전등록: projects/quant/prereg.md §q048_gap_stress (93c1ac2).

시가 갭 경로: g_t = Σ w_i · (open_i,t / close_i,t-1 − 1), 비중은 월 고정.
포지션 P *= (1+g), 차입 D는 조달 2.0%/yr 일할 누적.
증거금 비율 = (P − D)/P. 문턱 25%.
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
LEV = 2.086
SPREAD = 0.020
MM = 0.25
RAW = REPO / "data/raw"
FILES = {"SPX": "spy_yahoo_1d.csv", "B10": "tlt_yahoo_1d.csv", "GOLD": "gld_yahoo_1d.csv",
         "COM": "spgsci_yahoo_1d.csv", "USD": "dxy_yahoo_1d.csv"}


def ohlc(name: str) -> pd.DataFrame:
    df = pd.read_csv(RAW / name, parse_dates=["date"]).set_index("date")
    for c in ("open", "high", "low", "close"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df.dropna(subset=["open", "close"])


def open_gap(name: str) -> pd.Series | None:
    """시가 갭(open / 직전 종가 − 1). OHLC가 합성인 파일은 None."""
    df = ohlc(name)
    same = (df["high"] == df["low"]) & (df["low"] == df["close"])
    if same.mean() > 0.5:
        return None
    g = df["open"] / df["close"].shift(1) - 1.0
    return g.dropna()


def main() -> dict:
    A.COST_BPS = BP
    tb = S.tb_month()
    idx = A.R_SPX.index

    # ---- 자산 일별 수익과 시가 갭
    R = pd.DataFrame({"SPX": A.R_SPX, "B10": A.R_B10, "GOLD": A.gold_d.pct_change(),
                      "COM": S.price("spgsci_yahoo_1d.csv").pct_change(),
                      "USD": S.price("dxy_yahoo_1d.csv").pct_change()}).reindex(idx).fillna(0.0)
    G = pd.DataFrame(0.0, index=idx, columns=R.columns)
    for k, fn in FILES.items():
        g = open_gap(fn)
        if g is None:
            print("gapfx", k, "합성 OHLC → 0", flush=True)
            continue
        G[k] = g.reindex(idx).fillna(0.0)
        print("gapfx", k, f"{len(g)} {g.index[0].date()}~{g.index[-1].date()}", flush=True)

    # ---- 슬리브 월 비중 (q047과 같은 규칙)
    b = Q6B.monthly_books(0)
    c0w = b["C0"].copy()
    c0w.index = pd.DatetimeIndex(c0w.index)
    _, gw = S.gold_card(tb, BP)

    cols = {"SPX": S.mret_daily(A.R_SPX), "BOND": S.mret_daily(A.R_B10),
            "GOLD": S.month_ret(A.gold_d), "COM": S.month_ret(S.price("spgsci_yahoo_1d.csv")),
            "USD": S.month_ret(S.price("dxy_yahoo_1d.csv"))}
    EX = pd.DataFrame({k: v.reindex(S.PIDX) for k, v in cols.items()})
    for k in ("SPX", "BOND", "GOLD"):
        EX[k] = EX[k] - tb.reindex(S.PIDX)
    EX = EX.dropna()
    f = pd.DataFrame(0.0, index=EX.index, columns=EX.columns)
    for L in (1, 3, 12):
        f += ((1.0 + EX).rolling(L, min_periods=L).apply(np.prod, raw=True) - 1.0 > 0).astype(float) / 3.0
    iv = 1.0 / EX.rolling(12, min_periods=12).std()
    Wt = (f * iv.div(iv.sum(axis=1), axis=0)).shift(1)

    def spread(monthly: pd.DataFrame) -> pd.DataFrame:
        mm = monthly.copy()
        mm.index = pd.PeriodIndex(mm.index, freq="M")
        out = pd.DataFrame(index=idx)
        pi = pd.PeriodIndex(idx, freq="M")
        for c in mm.columns:
            out[c] = pd.Series(mm[c].reindex(pi).to_numpy(), index=idx).ffill().fillna(0.0)
        return out

    wr_c0 = spread(pd.DataFrame({"SPX": c0w["SPX"], "B10": c0w["B10"]}))
    gws = gw.copy()
    gws.index = pd.PeriodIndex(gws.index, freq="M")
    wr_g = spread(pd.DataFrame({"GOLD": gws}))
    wr_t = spread(Wt.rename(columns={"BOND": "B10"}))

    def weights(w_mix: dict) -> pd.DataFrame:
        return (wr_c0.mul(w_mix["C0"]).reindex(columns=R.columns).fillna(0.0)
                + wr_g.mul(w_mix["G"]).reindex(columns=R.columns).fillna(0.0)
                + wr_t.mul(w_mix["T"]).reindex(columns=R.columns).fillna(0.0))

    tb_d = A.R_TB.reindex(idx).fillna(0.0)
    d_star = (1.0 / LEV - MM) / (1.0 - MM) * 100.0

    books = {"EQ3T": {"C0": 1 / 3, "G": 1 / 3, "T": 1 / 3},
             "LB1": {"C0": 0.5, "G": 0.0, "T": 0.5}}
    out = {"exp": "q048_gap_stress", "prereg": "93c1ac2", "lev": LEV, "spread": SPREAD,
           "mm": MM, "d_star": round(d_star, 2), "books": {}}

    for nm, wm in books.items():
        W = weights(wm)
        rg = (W * G[W.columns]).sum(axis=1)
        sel = (rg.index >= pd.Timestamp(LO)) & (rg.index <= pd.Timestamp(HI + "-31"))
        rg = rg[sel]

        # 시가 기준 증거금 경로: 진입 시 배율만 맞추고 차입은 고정
        P = LEV
        D = LEV - 1.0
        ratios = []
        worst = (9.9, None)
        for ts, g in zip(rg.index, rg.to_numpy()):
            P *= (1.0 + g)
            D *= (1.0 + SPREAD / 12.0 / 21.0)
            ratio = (P - D) / P
            ratios.append(ratio)
            worst = min(worst, (ratio, ts))
        ratios = np.array(ratios)
        below = np.where(ratios < MM)[0]
        below30 = np.where(ratios < 0.30)[0]
        f_stat = float(ratios.min()) * 100.0 - MM * 100.0
        d = {
            "days": int(len(rg)),
            "margin_min_pct": round(float(ratios.min()) * 100.0, 2),
            "margin_min_date": str(worst[1].date()),
            "days_below_25": int(len(below)),
            "days_below_30": int(len(below30)),
            "f": round(f_stat, 2),
            "worst_gap_pct": round(float(rg.min()) * 100.0, 2),
            "worst_gap_date": str(rg.idxmin().date()),
            "gap_eq_10pct_days": int((rg <= -0.10).sum()),
            "verdict": ("채택: 여유 > 5%p" if f_stat > 5.0
                        else "조건부: 문턱 안이나 5%p 미만" if f_stat > 0 else "기각: 문턱을 넘는다"),
        }
        # 결정론 스트레스: 한 번의 시가 하락이 몇 %여야 문턱인가(최악 관측점 기준)
        p_w = LEV * float(np.prod(1.0 + rg.to_numpy()[: int(np.argmin(ratios)) + 1]))
        d_w = LEV - 1.0
        need = None
        for x in np.arange(0.0, 0.9, 0.001):
            p2 = p_w * (1.0 - x)
            if (p2 - d_w) / p2 < MM:
                need = x * 100.0
                break
        d["breach_single_drop_pct"] = None if need is None else round(need, 1)
        out["books"][nm] = d
        print(nm, json.dumps(d, ensure_ascii=False), flush=True)

    # 명명 스트레스(창 밖 사건 포함, 서술)
    hist = {"1987-10-19": -20.5, "2008-10-15": -9.0, "2020-03-16": -12.0}
    out["named_stress"] = {}
    for k, v in hist.items():
        P = LEV * (1.0 + v / 100.0)
        out["named_stress"][k] = round((P - (LEV - 1.0)) / P * 100.0, 2)

    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("d_star", round(d_star, 2), "named", out["named_stress"])
    return out


if __name__ == "__main__":
    main()
