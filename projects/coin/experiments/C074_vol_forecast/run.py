#!/usr/bin/env python3
"""C074 변동성 예측(HAR)으로 R0131 책 배율 조절. 사전등록 projects/coin/prereg.md §C074, 78b2f7a.

σ̂_t = sqrt(a + b1*RV1 + b5*RV5 + b22*RV22), 계수는 500일 이상 확장 창·월 1회 재적합(t-1까지).
m_t = clip(σ_target/σ̂_t, 0.5, 1.5). 책 r_M = r_cash + m(r0131 - r_cash) - 차입 - 회전.
대조는 t-1 까지 확장 평균 배율을 상수로 쓰는 책.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = Path("/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw")
DVOL = Path("/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/projects/coin/experiments/C072_put_sell/data/dvol_btc.csv")

WIN_START = "2021-07-01"
WIN_END = "2026-12-05"
HALF = "2024-03-18"
TARGETS = [0.30, 0.40, 0.50]
SOURCES = ["har", "dvol"]
BORROW_SPREAD = 0.0050
TURN_COST = 0.0005
MIN_TRAIN = 500


def load() -> tuple[pd.Series, pd.Series, pd.Series]:
    r = pd.read_csv(RAW / "cache/computed/r0131_daily.csv" if False else "/home/rakazo/tmp/cf_v8/coin-frontier/cache/computed/r0131_daily.csv")
    r.columns = ["date", "ret"]
    r["date"] = pd.to_datetime(r["date"])
    r = r.set_index("date")["ret"].astype(float)

    c = pd.read_csv(RAW / "cash_DTB3.csv")
    c.columns = ["date", "rate"]
    c["date"] = pd.to_datetime(c["date"])
    c = c.set_index("date")["rate"].astype(float)
    cash = (c.reindex(r.index).ffill() / 100.0) / 365.0

    b = pd.read_csv(RAW / "spot_btcusdt_binance_1d.csv")
    b.columns = ["date", "open", "high", "low", "close", "vol"]
    b["date"] = pd.to_datetime(b["date"])
    b = b.set_index("date")["close"].astype(float)
    return r, cash, b


def rv_frame(close: pd.Series) -> pd.DataFrame:
    lr = np.log(close / close.shift(1))
    out = pd.DataFrame(index=close.index)
    for k in (1, 5, 22):
        out[f"RV{k}"] = np.sqrt(365.25 * (lr**2).rolling(k).mean())
    return out


def har_forecast(rv: pd.DataFrame, idx: pd.DatetimeIndex) -> pd.Series:
    """t 일 예측: t-1 까지 정보로 적합한 계수를 t-1 행에 적용. 월 바뀔 때 재적합."""
    d = rv.dropna().copy()
    d["y"] = d["RV1"].shift(-1)
    d = d.dropna()
    X = d[["RV1", "RV5", "RV22"]].to_numpy()
    X = np.column_stack([np.ones(len(X)), X])
    y = d["y"].to_numpy()
    dates = d.index
    pred = pd.Series(np.nan, index=rv.index)
    coef = None
    min_train = MIN_TRAIN
    last_refit = None
    for t in rv.index:
        if t not in dates:
            continue
        pos = dates.get_loc(t)
        if pos + 1 < min_train:
            continue
        month = (t.year, t.month)
        if coef is None or month != last_refit:
            Xs, ys = X[: pos + 1], y[: pos + 1]
            beta, *_ = np.linalg.lstsq(Xs, ys, rcond=None)
            coef = beta
            last_refit = month
        pred[t] = float(np.dot(X[pos], coef))
    pred = pred.clip(lower=1e-4)
    return pred.reindex(idx).ffill()


def stats(a: np.ndarray) -> dict:
    lvl = np.cumprod(1 + a)
    n = len(a)
    cagr = float(lvl[-1] ** (365.25 / n) - 1)
    mdd = float((lvl / np.maximum.accumulate(lvl) - 1).min())
    return dict(cagr=cagr, mdd=mdd, calmar=cagr / abs(mdd) if mdd < -1e-9 else float("nan"))


def boot_p(rm: pd.Series, rc: pd.Series, block: int = 20, reps: int = 2000, seed: int = 74) -> float:
    d = (rm - rc).to_numpy()
    n = len(d)
    rng = np.random.default_rng(seed)
    nb = int(math.ceil(n / block))
    out = np.empty(reps)
    for i in range(reps):
        starts = rng.integers(0, n - block, size=nb)
        idx = np.concatenate([np.arange(s, s + block) for s in starts])[:n]
        rb = rc.to_numpy()[idx]
        mb = rb + d[idx]
        out[i] = stats(mb)["calmar"] - stats(rb)["calmar"]
    return float(np.mean(out <= 0))


def book(r0131: pd.Series, cash: pd.Series, m: pd.Series) -> pd.Series:
    ex = r0131 - cash
    borrow = np.where(m > 1, (m - 1) * (cash + BORROW_SPREAD / 365.0), 0.0)
    turn = m.diff().abs().fillna(0.0) * TURN_COST
    return cash + m * ex - borrow - turn


def run_cell(r0131: pd.Series, cash: pd.Series, sig: pd.Series, target: float, src: str) -> dict:
    m = (target / sig).clip(0.5, 1.5)
    # 대조: t-1 까지의 확장 평균 배율을 상수로. 선견 없음(shift).
    mbar = m.expanding(min_periods=20).mean().shift(1).fillna(1.0)
    rM = book(r0131, cash, m)
    rC = book(r0131, cash, mbar)
    win = (r0131.index >= WIN_START) & (r0131.index <= WIN_END)
    rm, rc = rM[win], rC[win]
    sM, sC = stats(rm.to_numpy()), stats(rc.to_numpy())
    h1 = rm.index < pd.Timestamp(HALF)
    d1 = stats(rm[h1].to_numpy())["calmar"] - stats(rc[h1].to_numpy())["calmar"]
    d2 = stats(rm[~h1].to_numpy())["calmar"] - stats(rc[~h1].to_numpy())["calmar"]
    return dict(target=target, source=src, n=int(win.sum()),
                M={k: round(v, 6) for k, v in sM.items()},
                C={k: round(v, 6) for k, v in sC.items()},
                dcalmar=round(sM["calmar"] - sC["calmar"], 4),
                dcagr=round(sM["cagr"] - sC["cagr"], 4),
                dmdds=round(sM["mdd"] - sC["mdd"], 4),
                p=round(boot_p(rm, rc), 4),
                half=[round(d1, 4), round(d2, 4)],
                mean_m=round(float(m[win].mean()), 4),
                frac_lo=round(float((m[win] <= 0.5 + 1e-9).mean()), 4),
                frac_hi=round(float((m[win] >= 1.5 - 1e-9).mean()), 4),
                mean_mbar=round(float(mbar[win].mean()), 4))


def main() -> int:
    r0131, cash, close = load()
    rv = rv_frame(close)
    sig_har = har_forecast(rv, r0131.index)
    dv = pd.read_csv(DVOL, parse_dates=["date"]).set_index("date")["dvol"].astype(float) / 100.0
    sig_dvol = dv.reindex(r0131.index).ffill().shift(1)
    rows = []
    for src, sig in (("har", sig_har), ("dvol", sig_dvol)):
        for t in TARGETS:
            rows.append(run_cell(r0131, cash, sig, t, src))
    base = stats(r0131[(r0131.index >= WIN_START) & (r0131.index <= WIN_END)].to_numpy())
    res = dict(prereg="78b2f7a", window=[WIN_START, WIN_END], half=HALF,
               R0131={k: round(v, 6) for k, v in base.items()},
               params=dict(targets=TARGETS, cap=[0.5, 1.5], borrow_spread=BORROW_SPREAD,
                           turn_cost=TURN_COST, min_train=MIN_TRAIN),
               cells=rows)
    (HERE / "result.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print(f"표본 {WIN_START} ~ {WIN_END}  {res['cells'][0]['n']}일")
    print(f"R0131 CAGR {base['cagr']*100:.2f}%  MDD {base['mdd']*100:.2f}%  Calmar {base['calmar']:.4f}")
    print(f"{'src':>5} {'tgt':>5} {'CAGR%':>7} {'MDD%':>7} {'Calmar':>7} {'dCal':>7} {'p':>6} {'반쪽':>15} {'m':>5} {'lo':>5} {'hi':>5}")
    for c in rows:
        print(f"{c['source']:>5} {c['target']:>5.2f} {c['M']['cagr']*100:>7.2f} {c['M']['mdd']*100:>7.2f} "
              f"{c['M']['calmar']:>7.4f} {c['dcalmar']:>+7.3f} {c['p']:>6.3f} "
              f"{c['half'][0]:>+7.3f}/{c['half'][1]:>+7.3f} {c['mean_m']:>5.2f} {c['frac_lo']:>5.2f} {c['frac_hi']:>5.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
