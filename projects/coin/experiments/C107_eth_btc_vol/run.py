#!/usr/bin/env python3
"""C107 ETH 내재변동성이 BTC 대비 쌀 때 ETH/BTC 비중을 키운다.

사전등록 projects/coin/prereg.md §C107.
w = clip(0.5 - (q_eth - q_btc), 0, 1), 수익 = w·r_ethbtc + (1-w)·r_cash.
판정: ΔCalmar >= 0.15, ΔMDD >= 0, ΔCAGR >= 0, 부트 p < .10, 반쪽 둘 다 > 0.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ENG = ROOT / "projects" / "coin" / "code" / "v8"
RAW = ENG / "cache" / "raw"
sys.path.insert(0, str(ENG))
sys.path.insert(0, str(ROOT / "projects" / "coin" / "experiments" / "C102_new_family"))
import run as R102          # noqa: E402

LO, HI = "2022-03-01", "2026-12-11"
HALF = "2024-06-01"
QW, QMIN = 252, 200
DCAL, P_THR = 0.15, 0.10


def pct(s: pd.Series) -> pd.Series:
    return s.rolling(QW, min_periods=QMIN).apply(lambda a: (a[:-1] < a[-1]).mean(), raw=True).shift(1)


def main() -> int:
    L = []
    rd = lambda n: pd.read_csv(RAW / n, parse_dates=["date"], index_col="date").close.astype(float).sort_index()
    eth, btc = rd("spot_ethusdt_binance_1d.csv"), rd("spot_btcusdt_binance_1d.csv")
    dvb, dve = rd("btc_dvol_daily.csv"), rd("eth_dvol_daily.csv")
    cash = pd.read_csv(RAW / "cash_DTB3.csv", parse_dates=["observation_date"],
                       index_col="observation_date").DTB3.astype(float) / 100 / 365

    idx = btc.index.intersection(eth.index)
    r_eth = eth.reindex(idx).pct_change()
    r_btc = btc.reindex(idx).pct_change()
    r_pair = (1 + r_eth) / (1 + r_btc) - 1
    r_cash = cash.reindex(idx).ffill().fillna(0)

    qb = pct(dvb.reindex(idx).ffill())
    qe = pct(dve.reindex(idx).ffill())
    w = (0.5 - (qe - qb)).clip(0, 1)

    book = w.shift(1).fillna(0.5) * r_pair + (1 - w.shift(1).fillna(0.5)) * r_cash
    wbar = float(w.loc[LO:HI].mean())
    ctrl = wbar * r_pair + (1 - wbar) * r_cash

    a = book.loc[LO:HI].dropna()
    b = ctrl.reindex(a.index)
    sa, sb = R102.stats(a), R102.stats(b)
    d = sa["calmar"] - sb["calmar"]
    p, se = R102.boot(a, b)
    hf = a.index < pd.Timestamp(HALF)
    d1 = R102.stats(a[hf])["calmar"] - R102.stats(b[hf])["calmar"]
    d2 = R102.stats(a[~hf])["calmar"] - R102.stats(b[~hf])["calmar"]
    dmdd = (sa["mdd"] - sb["mdd"]) * 100
    dcagr = (sa["cagr"] - sb["cagr"]) * 100
    ok = (d >= DCAL and dmdd >= 0 and dcagr >= 0 and p < P_THR and d1 > 0 and d2 > 0)

    L.append(f"C107 ETH/BTC 상대 변동성  창 {a.index[0].date()}~{a.index[-1].date()} {len(a)}일  반쪽 {HALF}")
    L.append(f"  주 책 {sa['cagr']*100:.2f}%/{sa['mdd']*100:.2f}%/{sa['calmar']:.4f}  평균 w {wbar:.4f}")
    L.append(f"  대조   {sb['cagr']*100:.2f}%/{sb['mdd']*100:.2f}%/{sb['calmar']:.4f}")
    L.append(f"  ΔCalmar {d:+.4f}  ΔMDD {dmdd:+.4f}pp  ΔCAGR {dcagr:+.4f}pp")
    L.append(f"  부트 p {p:.4f}  MDE {2.8*se:.4f}  반쪽 {d1:+.4f}/{d2:+.4f}")
    L.append(f"  w 분포: 중앙 {float(w.loc[LO:HI].median()):.3f}  10분위 {float(w.loc[LO:HI].quantile(.1)):.3f}  "
             f"90분위 {float(w.loc[LO:HI].quantile(.9)):.3f}")
    L.append(f"  조건 {{'dcalmar': {d>=DCAL}, 'dmdd': {dmdd>=0}, 'dcagr': {dcagr>=0}, "
             f"'p': {p<P_THR}, 'halves': {d1>0 and d2>0}}}")
    L.append(f"  판정 {'통과' if ok else '미달'}")

    out = dict(experiment="C107", prereg="c826c15", kind="timing", grade=None,
               window=[LO, HI], half=HALF, n_days=int(len(a)),
               book={k: round(v, 6) for k, v in sa.items()},
               control={k: round(v, 6) for k, v in sb.items()},
               d_calmar=round(d, 4), d_mdd_pp=round(dmdd, 4), d_cagr_pp=round(dcagr, 4),
               p=round(p, 4), mde=round(2.8 * se, 4), halves=[round(d1, 4), round(d2, 4)],
               mean_w=round(wbar, 4), verdict="통과" if ok else "미달",
               trial=dict(trial_from=515, trial_to=516))
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    (HERE / "run.log").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
