"""슬리브 기계 — q031·q032 공용. `zzeroJJ/0001_quant` 원 코드의 월별 이식.

이식 원본
- `lab_harness/r494_lib.py` `mixn`  : n성분 혼합 + 변동성 목표 L + 조달·회전 비용
- `lab_harness/inst88.py`  `tsmom` : 5자산 TSMOM, 모드 "VS"(1·3·12개월 부호 × 역변동성)
- `lab_harness/tr92.py`    `run_w` : 0/1 카드(금 추세) 실행과 비용

규약
- 수익은 소수. 월 인덱스는 `PeriodIndex(freq="M")`.
- 슬리브 카드(G·T)는 월말(k=0) 카드 하나이고, C0 카드만 오프셋 k마다 다시 만든다(r494_lib와 같다).
- 모든 신호는 t월 값으로 t+1월에 적용한다(시프트는 함수 안에서 1회).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import c0_lib as A

ME = pd.DatetimeIndex(A.ME)
PIDX = pd.PeriodIndex(ME, freq="M")


# ---------------------------------------------------------------- 자료
def price(fn: str, col: str = "close") -> pd.Series:
    p = A.RAW / fn
    d = pd.read_csv(p)
    d.columns = [c.strip().lower() for c in d.columns]
    dc = "date" if "date" in d.columns else "observation_date"
    d[dc] = pd.to_datetime(d[dc])
    if col not in d.columns:
        col = "close"
    s = pd.to_numeric(d.set_index(dc)[col], errors="coerce")
    return s[~s.index.duplicated(keep="last")].sort_index().dropna()


def month_px(s: pd.Series) -> pd.Series:
    """월말 결정일(ME)에 그 시점까지의 마지막 값을 붙인다."""
    return pd.Series(A.asof(s, ME), index=PIDX)


def month_ret(s: pd.Series) -> pd.Series:
    return month_px(s).pct_change()


def mret_daily(r_daily: pd.Series) -> pd.Series:
    """일별 수익 → 월별 수익(기하)."""
    g = (1.0 + r_daily.fillna(0.0)).groupby(pd.PeriodIndex(r_daily.index, freq="M")).prod() - 1.0
    return g


def tb_month() -> pd.Series:
    """T-bill 월 수익(R_TB 일별을 월 합산)."""
    s = A.R_TB.groupby(pd.PeriodIndex(A.R_TB.index, freq="M")).sum()
    return s


# ---------------------------------------------------------------- 카드
def gold_card(tb: pd.Series, bp: float = 5.0, gold: pd.Series | None = None) -> tuple[pd.Series, pd.Series]:
    """R0430 금 추세 카드: 12개월 초과수익 > 0이면 금, 아니면 현금.

    반환 (월 수익, gross). gross는 0 아니면 1.
    `gold`를 주면 A.gold_d 대신 그 계열을 쓴다(q033 스플라이스).
    """
    gp = month_px(A.gold_d if gold is None else gold)
    exc12 = gp / gp.shift(12) - (1.0 + tb).cumprod() / (1.0 + tb).cumprod().shift(12)
    W = pd.Series(np.where(exc12 > 0, 1.0, 0.0), index=PIDX).where(exc12.notna())
    W = W.fillna(0.0)
    ex = gp.pct_change() - tb.reindex(PIDX)
    Wh = W.shift(1).fillna(0.0)
    turn = W.diff().abs().fillna(W.abs()).shift(1).fillna(0.0)
    r = tb.reindex(PIDX) + Wh * ex - turn * bp / 1e4
    return r.dropna(), Wh


def tsmom_card(tb: pd.Series, bp: float, cols: dict | None = None,
               gold: pd.Series | None = None) -> tuple[pd.Series, pd.Series]:
    """R0362 TSMOM 카드(모드 VS). 자산별 f=(1[r1>0]+1[r3>0]+1[r12>0])/3,
    W_i = f_i (1/σ12_i) / Σ_j (1/σ12_j), 다음 달 적용, gross = Σ|W|.
    """
    if cols is None:
        cols = {
            "SPX": mret_daily(A.R_SPX),
            "BOND": mret_daily(A.R_B10),
            "GOLD": month_ret(A.gold_d if gold is None else gold),
            "COM": month_ret(price("spgsci_yahoo_1d.csv")),
            "USD": month_ret(price("dxy_yahoo_1d.csv")),
        }
    EX = pd.DataFrame({k: v.reindex(PIDX) for k, v in cols.items()})
    for k in ("SPX", "BOND", "GOLD"):
        EX[k] = EX[k] - tb.reindex(PIDX)
    EX = EX.dropna()
    f = pd.DataFrame(0.0, index=EX.index, columns=EX.columns)
    for L in (1, 3, 12):
        f += ((1.0 + EX).rolling(L, min_periods=L).apply(np.prod, raw=True) - 1.0 > 0).astype(float) / 3.0
    good = ((1.0 + EX).rolling(12, min_periods=12).apply(np.prod, raw=True)).notna().all(axis=1)
    iv = 1.0 / EX.rolling(12, min_periods=12).std()
    W = f * iv.div(iv.sum(axis=1), axis=0)
    W = W[good]
    Wh = W.shift(1).dropna(how="all")
    turn = W.diff().abs().sum(axis=1).shift(1).reindex(Wh.index).fillna(0.0)
    r = tb.reindex(Wh.index) + (Wh * EX.reindex(Wh.index)).sum(axis=1) - turn * bp / 1e4
    g = W.abs().sum(axis=1).shift(1).reindex(Wh.index).fillna(0.0)
    return r.dropna(), g


# ---------------------------------------------------------------- 혼합
def mixn(cards: dict, w: dict | float, gross: dict | None = None, tb: pd.Series | None = None,
         bp: float = 5.0, tv: float = A.TV, cap: float = A.MAX_GROSS, lmax: float = 4.0,
         tb_fin: float = 0.004, vol_win: int = 36) -> tuple[pd.Series, pd.Series]:
    """r494_lib.mixn 이식. 반환 (월 수익, 적용 레버리지 L)."""
    gross = gross or {}
    D = pd.DataFrame(cards).dropna()
    W = pd.Series({k: (w[k] if isinstance(w, dict) else w) for k in D.columns})
    B = (D * W).sum(axis=1)
    gcols = {}
    for k in D.columns:
        if k in gross:
            gcols[k] = gross[k].reindex(D.index).fillna(1.0)
        else:
            gcols[k] = pd.Series(1.0, index=D.index)
    g = pd.DataFrame(gcols)
    sg = B.rolling(vol_win, min_periods=12).std() * np.sqrt(12.0)
    cp = (cap / (W * g).sum(axis=1)).clip(upper=lmax)
    L = pd.concat([tv / sg, cp], axis=1).min(axis=1).shift(1).dropna()
    t = (tb.reindex(D.index) if tb is not None else pd.Series(0.0, index=D.index))
    Bb, tt = B.reindex(L.index), t.reindex(L.index)
    e = (L - 1.0).clip(lower=0.0)
    r = np.where(L >= 1.0, L * Bb - e * (tt + tb_fin / 12.0), L * Bb + (1.0 - L) * tt)
    r = pd.Series(r, index=L.index)
    drift = (pd.DataFrame({k: W[k] * (1.0 + D[k].reindex(L.index)) for k in D.columns})
             .div(1.0 + Bb, axis=0).sub(W, axis=1)).abs().sum(axis=1)
    cost = (L.diff().abs().fillna(L.iloc[0] - 1.0).clip(lower=0.0) + L * drift) * bp / 1e4
    return (r - cost).dropna(), L


# ---------------------------------------------------------------- 성과
def metrics_m(r: pd.Series, tb: pd.Series, lo: str, hi: str, min_months: int = 12) -> dict:
    x = r[(r.index >= pd.Period(lo, "M")) & (r.index <= pd.Period(hi, "M"))].dropna()
    if len(x) < min_months:
        return {}
    eq = (1.0 + x).cumprod()
    yrs = len(x) / 12.0
    cagr = float(eq.iloc[-1] ** (1.0 / yrs) - 1.0) * 100
    mdd = float((eq / eq.cummax() - 1.0).min()) * 100
    ex = x - tb.reindex(x.index).fillna(0.0)
    sd = float(ex.std(ddof=1))
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2), "sharpe": round(float(ex.mean() / sd * np.sqrt(12.0)), 3) if sd else None,
            "vol": round(float(x.std(ddof=1) * np.sqrt(12.0)) * 100, 2), "months": int(len(x)),
            "start": str(x.index[0]), "end": str(x.index[-1])}


def avg_over_k(series: dict) -> pd.Series:
    return pd.concat(series.values(), axis=1).mean(axis=1)


# ---------------------------------------------------------------- ETF 슬리브 (C4)
ETF = {"IEF": ("ief_yahoo_1d.csv", "adjclose"), "BWX": ("bwx_yahoo_1d.csv", "adjclose"),
       "DBC": ("dbc_yahoo_1d.csv", "adjclose"), "GLD": ("gld_yahoo_1d.csv", "adjclose"),
       "USO": ("uso_yahoo_1d.csv", "adjclose")}


def etf_card(tb: pd.Series, bp: float = 5.0, look: int = 3) -> tuple[pd.Series, pd.Series]:
    """R0273-ETF 슬리브: 5 ETF 각각 look개월 초과수익 > 0이면 1/5, 아니면 현금.

    반환 (월 수익, gross=Σ|w|).
    """
    R = pd.DataFrame({k: month_ret(price(fn, col)) for k, (fn, col) in ETF.items()})
    R = R.reindex(PIDX)
    EX = R.sub(tb.reindex(PIDX), axis=0)
    exc = (1.0 + EX).rolling(look, min_periods=look).apply(np.prod, raw=True) - 1.0
    W = pd.DataFrame(np.where(exc > 0, 1.0 / len(ETF), 0.0), index=exc.index, columns=exc.columns).where(exc.notna())
    W = W.dropna(how="any")
    Wh = W.shift(1).dropna(how="all")
    turn = W.diff().abs().sum(axis=1).shift(1).reindex(Wh.index).fillna(W.abs().sum(axis=1).mean())
    r = tb.reindex(Wh.index) + (Wh * EX.reindex(Wh.index)).sum(axis=1) - turn * bp / 1e4
    return r.dropna(), Wh.abs().sum(axis=1)
