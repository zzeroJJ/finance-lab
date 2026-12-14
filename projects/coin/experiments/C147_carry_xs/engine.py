"""공용 패널 엔진 (C147·C148).

kl 일봉 종가·거래대금, fr 펀딩을 날짜별로 직접 읽어 만든다.
펀딩은 하루 정산 합(8시간 환산이 아니라 실제 지불 합)으로 쓴다.
30일(30회) 이상 같은 값이 이어지는 구간은 NaN 으로 마스킹한다(퇴화신호).
"""
from __future__ import annotations

import glob
import os
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path("/home/rakazo/coin-frontier-data/cache/raw/um")
CACHE = Path("/tmp/xs_panel.pkl")


def _load_kl() -> tuple[pd.DataFrame, pd.DataFrame]:
    close, qv = {}, {}
    for f in sorted(glob.glob(str(RAW / "kl" / "*.csv"))):
        s = os.path.basename(f)[:-4]
        if "_" in s or "SETTLED" in s:
            continue
        d = pd.read_csv(f, header=None, usecols=[0, 4, 7],
                        names=["t", "c", "qv"]).drop_duplicates("t")
        d["date"] = pd.to_datetime(d["t"], unit="ms", utc=True).dt.tz_localize(None).dt.normalize()
        close[s] = d.set_index("date")["c"].astype(float)
        qv[s] = d.set_index("date")["qv"].astype(float)
    C = pd.DataFrame(close).sort_index()
    Q = pd.DataFrame(qv).reindex(C.index)
    return C, Q


def _load_fund() -> pd.DataFrame:
    out = {}
    for f in sorted(glob.glob(str(RAW / "fr" / "*.csv"))):
        s = os.path.basename(f)[:-4]
        if "SETTLED" in s:
            continue
        d = pd.read_csv(f, header=None, names=["t", "interval", "rate"])
        if not len(d):
            continue
        d["date"] = pd.to_datetime(d["t"], unit="ms", utc=True).dt.tz_localize(None).dt.normalize()
        g = d.groupby("date")["rate"].sum()
        r = d["rate"].to_numpy()
        if len(r) > 200:
            chg = np.flatnonzero(np.diff(r) != 0)
            run = np.r_[-1, chg, len(r) - 1]
            seg = np.diff(run)
            if seg.max() >= 30:
                # 상수 구간에 해당하는 날짜는 마스킹
                starts = run[:-1][seg >= 30]
                ends = run[1:][seg >= 30]
                mask_dates = []
                for a, b in zip(starts, ends):
                    mask_dates.append(d["date"].iloc[a:b + 1])
                if mask_dates:
                    bad = pd.concat(mask_dates).unique()
                    g = g.drop(index=bad, errors="ignore")
        out[s] = g
    F = pd.DataFrame(out).sort_index()
    return F


def panels(refresh: bool = False) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    if CACHE.exists() and not refresh:
        d = pd.read_pickle(CACHE)
        return d["close"], d["qv"], d["fund"]
    C, Q = _load_kl()
    F = _load_fund().reindex(C.index)
    pd.to_pickle({"close": C, "qv": Q, "fund": F}, CACHE)
    return C, Q, F


def eligible(C: pd.DataFrame, Q: pd.DataFrame, min_vol: float = 5e6, age: int = 182) -> pd.DataFrame:
    age_n = C.notna().cumsum()
    qv_med = Q.rolling(90, min_periods=30).median()
    return (age_n >= age) & C.notna() & (qv_med >= min_vol)


def weekly_dates(idx: pd.DatetimeIndex) -> pd.DatetimeIndex:
    d = pd.Series(0, index=idx)
    return idx[(d.index.dayofweek == 0)]


def run_book(C: pd.DataFrame, F: pd.DataFrame, weights_fn, cost_bp: float,
             rebal: pd.DatetimeIndex) -> dict:
    """weights_fn(t) -> Series(weights, gross 1) at rebalance date t (정보는 t 까지)."""
    r = C.pct_change(fill_method=None)
    idx = C.index
    w_cur = pd.Series(dtype=float)
    pnl, cost_series, fund_series = [], [], []
    w_hist = {}
    for i, t in enumerate(idx):
        if t in rebal:
            w_new = weights_fn(t)
            turn = float((w_new.reindex(w_cur.index.union(w_new.index)).fillna(0)
                          - w_cur.reindex(w_cur.index.union(w_new.index)).fillna(0)).abs().sum())
            w_cur = w_new
            w_hist[t] = w_cur
        else:
            turn = 0.0
        if i == 0:
            pnl.append(0.0); cost_series.append(0.0); fund_series.append(0.0)
            continue
        pr = float((w_cur * r.loc[t].reindex(w_cur.index).fillna(0.0)).sum())
        pf = float((w_cur * F.loc[t].reindex(w_cur.index).fillna(0.0)).sum())
        pnl.append(pr)
        fund_series.append(-pf)          # 롱은 펀딩 지불, 숏은 수취
        cost_series.append(turn * cost_bp / 1e4)
    net = pd.Series(np.array(pnl) + np.array(fund_series) - np.array(cost_series), index=idx)
    return {"net": net, "gross": pd.Series(pnl, index=idx), "fund": pd.Series(fund_series, index=idx),
            "cost": pd.Series(cost_series, index=idx), "weights": w_hist}


def stats(net: pd.Series) -> dict:
    eq = (1 + net).cumprod()
    yrs = len(net) / 365.25
    cagr = float(eq.iloc[-1] ** (1 / yrs) - 1) if eq.iloc[-1] > 0 else -1.0
    mdd = float((eq / eq.cummax() - 1).min())
    return dict(cagr=cagr, mdd=mdd, calmar=(cagr / abs(mdd) if mdd else np.nan),
                ann_pct=float(net.mean() * 365.25 * 100))
