"""q047 — 배율 2.086의 장중 낙폭이 유지증거금 문턱에 닿는가.

사전등록: projects/quant/prereg.md §q047_intraday_margin (91597ad).

기초 혼합(무배율): EQ3T = 1/3 C0 + 1/3 G + 1/3 T, LB1 = 1/2 C0 + 1/2 T
일별 수익: 그 달의 고정 비중 × 자산 일별 수익. 장중 저가는 같은 비중 × 자산 장중저가 수익.
배율: r(L) = L*r - (L-1)*(rf_d + s/12/21)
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


def ohlc(name: str) -> pd.DataFrame:
    df = pd.read_csv(RAW / name, parse_dates=["date"]).set_index("date")
    for c in ("open", "high", "low", "close"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def intraday_factor(name: str) -> pd.Series:
    """장중 저가 수익(low / 직전 종가 - 1). OHLC가 합성인 파일은 None."""
    df = ohlc(name)
    same = (df["high"] == df["low"]) & (df["low"] == df["close"])
    if same.mean() > 0.5:            # 합성 OHLC
        return None
    f = df["low"] / df["close"].shift(1) - 1.0
    return f.dropna()


def monthly_weights() -> dict:
    """C0·G·T의 월별 비중(월말 결정 → 다음 달 적용)."""
    b = Q6B.monthly_books(0)
    m = b["m"]
    # C0: 목표 가중치(SPX, B10)
    c0 = b["C0"].copy()
    c0.index = pd.DatetimeIndex(c0.index)
    # G: 금 추세 카드 gross(0 또는 1)
    tb = S.tb_month()
    _, g_gross = S.gold_card(tb, BP)
    _, t_gross = S.tsmom_card(tb, BP)
    tw, _ = S.tsmom_card(tb, BP)
    return {"C0": c0, "G": g_gross, "T": None}


def main() -> dict:
    A.COST_BPS = BP
    tb = S.tb_month()
    idx = A.R_SPX.index

    # ---- 자산 일별 수익과 장중저가 수익
    px = {"SPX": A.R_SPX, "B10": A.R_B10, "GOLD": A.gold_d.pct_change()}
    px["GOLD"] = px["GOLD"].reindex(idx).fillna(0.0)
    lowf = {
        "SPX": intraday_factor("spy_yahoo_1d.csv"),
        "B10": intraday_factor("tlt_yahoo_1d.csv"),
        "GOLD": intraday_factor("gld_yahoo_1d.csv"),
    }
    for k, v in lowf.items():
        print("lowfx", k, "None" if v is None else f"{len(v)} {v.index[0].date()}~{v.index[-1].date()}", flush=True)

    # ---- 슬리브 월 비중
    b = Q6B.monthly_books(0)
    c0w = b["C0"].copy()
    c0w.index = pd.DatetimeIndex(c0w.index)              # SPX, B10
    _, gw = S.gold_card(tb, BP)                          # 0/1
    tw_ret, _ = S.tsmom_card(tb, BP)
    # TSMOM 자산 비중 재계산(카드와 같은 규칙)
    cols = {
        "SPX": S.mret_daily(A.R_SPX),
        "BOND": S.mret_daily(A.R_B10),
        "GOLD": S.month_ret(A.gold_d),
        "COM": S.month_ret(S.price("spgsci_yahoo_1d.csv")),
        "USD": S.month_ret(S.price("dxy_yahoo_1d.csv")),
    }
    EX = pd.DataFrame({k: v.reindex(S.PIDX) for k, v in cols.items()})
    for k in ("SPX", "BOND", "GOLD"):
        EX[k] = EX[k] - tb.reindex(S.PIDX)
    EX = EX.dropna()
    f = pd.DataFrame(0.0, index=EX.index, columns=EX.columns)
    for L in (1, 3, 12):
        f += ((1.0 + EX).rolling(L, min_periods=L).apply(np.prod, raw=True) - 1.0 > 0).astype(float) / 3.0
    iv = 1.0 / EX.rolling(12, min_periods=12).std()
    Wt = f * iv.div(iv.sum(axis=1), axis=0)
    Wt = Wt.shift(1)                                     # 다음 달 적용

    # ---- 월 비중을 일별로 전개
    def spread(monthly: pd.DataFrame) -> pd.DataFrame:
        mm = monthly.copy()
        mm.index = pd.PeriodIndex(mm.index, freq="M")
        d = pd.DataFrame(index=idx)
        pi = pd.PeriodIndex(idx, freq="M")
        for c in mm.columns:
            d[c] = pd.Series(mm[c].reindex(pi).to_numpy(), index=idx).ffill().fillna(0.0)
        return d

    wr_c0 = spread(pd.DataFrame({"SPX": c0w["SPX"], "B10": c0w["B10"]}))
    gw_s = gw.copy()
    gw_s.index = pd.PeriodIndex(gw_s.index, freq="M")
    wr_g = spread(pd.DataFrame({"GOLD": gw_s}))
    wr_t = spread(Wt.rename(columns={"BOND": "B10", "COM": "COM", "USD": "USD"}))

    # 자산 일별 수익 행렬(SPX, B10, GOLD, COM, USD)
    R = pd.DataFrame({"SPX": A.R_SPX, "B10": A.R_B10, "GOLD": A.gold_d.pct_change(),
                      "COM": S.price("spgsci_yahoo_1d.csv").pct_change(),
                      "USD": S.price("dxy_yahoo_1d.csv").pct_change()}).reindex(idx).fillna(0.0)

    # 장중 저가 수익 행렬
    RL = R.copy()
    for k, f_ in lowf.items():
        if f_ is not None:
            RL[k] = f_.reindex(idx).fillna(R[k])

    def book_returns(w_mix: dict) -> tuple[pd.Series, pd.Series]:
        """w_mix: {'C0': a, 'G': b, 'T': c}. 일별 (종가수익, 장중저가수익)."""
        w_close = (wr_c0.mul(w_mix["C0"]).reindex(columns=R.columns).fillna(0.0)
                   + wr_g.mul(w_mix["G"]).reindex(columns=R.columns).fillna(0.0)
                   + wr_t.mul(w_mix["T"]).reindex(columns=R.columns).fillna(0.0))
        rc = (w_close * R[R.columns]).sum(axis=1)
        rl = (w_close * RL[R.columns]).sum(axis=1)
        return rc, rl

    tb_d = A.R_TB.reindex(idx).fillna(0.0)

    def path(r_unlev: pd.Series, L: float, s: float) -> pd.Series:
        fin = (L - 1.0) * (tb_d.reindex(r_unlev.index).fillna(0.0) + s / 12.0 / 21.0)
        return L * r_unlev - fin

    def mdd(x: pd.Series) -> float:
        e = (1.0 + x).cumprod()
        return float((e / e.cummax() - 1.0).min()) * 100.0

    def intra_mdd(r_close: pd.Series, r_low: pd.Series, L: float, s: float) -> float:
        """장중 저가로 만든 경로의 최대 하락. 저가는 전일 종가 기준."""
        fin = (L - 1.0) * (tb_d.reindex(r_close.index).fillna(0.0) + s / 12.0 / 21.0)
        worst = 0.0
        lev_c = L * r_close.to_numpy() - fin.to_numpy()
        lev_l = L * r_low.to_numpy() - fin.to_numpy()
        e = 1.0
        peak = 1.0
        for c, l in zip(lev_c, lev_l):
            lo = e * (1.0 + l)          # 장중 저점
            worst = min(worst, lo / peak - 1.0)
            e = e * (1.0 + c)
            peak = max(peak, e)
        return worst * 100.0

    d_star = (1.0 / LEV - MM) / (1.0 - MM) * 100.0

    books = {"EQ3T": {"C0": 1 / 3, "G": 1 / 3, "T": 1 / 3}, "LB1": {"C0": 0.5, "G": 0.0, "T": 0.5}}
    per = {}
    out = {"d_star": round(d_star, 2), "lev": LEV, "spread": SPREAD, "mm": MM, "books": {}}
    for nm, wm in books.items():
        rc, rl = book_returns(wm)
        # 창 제한
        sel = (rc.index >= pd.Timestamp(LO)) & (rc.index <= pd.Timestamp(HI + "-31"))
        rc, rl = rc[sel], rl[sel]
        d = {}
        for L in (1.0, LEV):
            for s in (0.004, SPREAD):
                x = path(rc, L, s)
                d[f"L{L:.3f}_s{s}"] = {
                    "close_mdd": round(mdd(x), 2),
                    "intra_mdd": round(intra_mdd(rc, rl, L, s), 2),
                }
        base = d[f"L{LEV:.3f}_s{SPREAD}"]
        d["amplify_ratio"] = round(base["intra_mdd"] / d[f"L1.000_s{SPREAD}"]["intra_mdd"], 3) if d[f"L1.000_s{SPREAD}"]["intra_mdd"] else None
        # f = d_star - 장중 하락폭(기초 혼합, 무배율)
        unlev_intra = -d["L1.000_s0.004"]["intra_mdd"]
        d["underlying_intra_dd"] = round(unlev_intra, 2)
        d["f"] = round(d_star - unlev_intra, 2)
        d["verdict"] = ("채택: 여유 > 5%p" if d["f"] > 5.0
                        else "조건부: 문턱 안이나 여유 5%p 미만" if d["f"] > 0 else "기각: 문턱을 넘는다")
        # 부기: 매일 리밸런스하지 않을 때의 증거금 비율(엄격한 쪽, 판정에 안 씀)
        cap = []
        P = LEV            # 진입 시 포지션 = L * 자본(자본 1)
        D = LEV - 1.0      # 차입 잔고(고정)
        ratio_min = 1.0
        n_days = 0
        for r_ in rc.to_numpy():
            P *= (1.0 + r_)
            D *= (1.0 + SPREAD / 12.0 / 21.0 + 0.0)
            n_days += 1
            ratio_min = min(ratio_min, (P - D) / P)
            cap.append((P - D) / P)
        d["margin_no_rebal_min"] = round(ratio_min * 100.0, 2)
        d["margin_call_days"] = int(sum(1 for x in cap if x < MM))
        out["books"][nm] = d
        print(nm, json.dumps(d, ensure_ascii=False), flush=True)

    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("d_star", round(d_star, 2))
    return out


if __name__ == "__main__":
    main()
