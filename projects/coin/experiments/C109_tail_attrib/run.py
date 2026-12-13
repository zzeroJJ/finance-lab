#!/usr/bin/env python3
"""C109 R0131 꼬리 10일 귀속 분해. 사전등록 prereg.md §C109.

f = Σ_{t∉Top10}[ln(1+r0131) − ln(1+rB0)]  (Top10 = r0131 상위 10일)
판정: f>0 & 반쪽 둘 다>0 → 꼬리 밖 알파 있음
      f<=0 & 반쪽 둘 다<=0 → 알파는 꼬리 자체
      부호 갈리면 판별 불가
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
BOOK = Path("/home/rakazo/coin-frontier-data/cache/computed/r0131_daily.csv")
SPOT = Path("/home/rakazo/coin-frontier-data/cache/raw/spot_btcusdt_binance_1d.csv")
HALF = pd.Timestamp("2023-06-22")


def cagr_mdd(r: np.ndarray) -> tuple[float, float]:
    r = np.asarray(r, dtype=float)
    eq = np.cumprod(1 + r)
    yrs = len(r) / 365.25
    c = eq[-1] ** (1 / yrs) - 1 if eq[-1] > 0 else -1.0
    peak = np.maximum.accumulate(eq)
    return float(c), float((eq / peak - 1).min())


def main() -> int:
    b = pd.read_csv(BOOK, index_col=0, parse_dates=True)
    rb = b.iloc[:, 0].astype(float)
    rb = rb.loc["2020-01-01":].dropna()

    s = pd.read_csv(SPOT, index_col=0, parse_dates=True)
    px = s["close"].astype(float).sort_index()
    r0_all = px.pct_change().dropna()
    r0 = r0_all.reindex(rb.index)
    miss = int(r0.isna().sum())
    r0 = r0.fillna(0.0)

    lb = np.log1p(rb.to_numpy())
    l0 = np.log1p(r0.to_numpy())
    d = lb - l0
    idx = rb.index

    top = rb.nlargest(10).index
    mask = np.isin(idx, top)
    f_all = float(d.sum())
    f_tail = float(d[mask].sum())
    f_off = float(d[~mask].sum())

    cb, mb = cagr_mdd(rb.to_numpy())
    c0, m0 = cagr_mdd(r0.to_numpy())

    halves = []
    for name, sl in (("h1", idx < HALF), ("h2", idx >= HALF)):
        m = (~mask) & np.asarray(sl)
        halves.append((name, int(m.sum()), float(d[m].sum())))

    sign_ok_pos = f_off > 0 and all(x[2] > 0 for x in halves)
    sign_ok_neg = f_off <= 0 and all(x[2] <= 0 for x in halves)
    verdict = "꼬리 밖 알파 있음" if sign_ok_pos else ("알파는 꼬리 자체" if sign_ok_neg else "판별 불가")

    top0 = r0.nlargest(10).index
    overlap = len(set(top).intersection(set(top0)))
    top_sum_b = float(rb.loc[top].sum())
    top_sum_0 = float(r0.loc[top].sum())

    # 자기검정
    eq_b = float(np.exp(lb.sum()))
    eq_0 = float(np.exp(l0.sum()))
    chk1 = abs(f_all - (np.log(eq_b) - np.log(eq_0)))
    chk2 = abs((f_all - f_tail) - f_off)
    chk3 = miss

    L = []
    L.append(f"C109 R0131 꼬리 귀속 분해  창 {idx[0].date()}~{idx[-1].date()} {len(idx)}일")
    L.append(f"  기준 R0131 {cb*100:.2f}%/{mb*100:.2f}%   B0 {c0*100:.2f}%/{m0*100:.2f}%")
    L.append(f"  f_all {f_all*100:+.2f}%  f_tail {f_tail*100:+.2f}%  f_off {f_off*100:+.2f}%")
    L.append(f"  반쪽 f_off  " + "  ".join(f"{n}({k}일) {v*100:+.2f}%" for n, k, v in halves))
    L.append(f"  겹침 상위10일 {overlap}/10  꼬리10일 합 R0131 {top_sum_b*100:.2f}% 대 B0 {top_sum_0*100:.2f}%")
    L.append(f"  자기검정 f_all 대 로그지수차 {chk1:.2e}  f_all−f_tail−f_off {chk2:.2e}  B0 빈 날 {chk3}")
    L.append(f"  판정 {verdict}")

    out = dict(experiment="C109", prereg="7e06019", kind="measurement", grade=None,
               window=[str(idx[0].date()), str(idx[-1].date())], n_days=int(len(idx)),
               base=dict(r0131=dict(cagr=round(cb, 4), mdd=round(mb, 4)),
                         b0=dict(cagr=round(c0, 4), mdd=round(m0, 4))),
               f_all=round(f_all, 4), f_tail=round(f_tail, 4), f_off=round(f_off, 4),
               halves=[dict(name=n, n_days=k, f_off=round(v, 4)) for n, k, v in halves],
               overlap_top10=overlap,
               top10_sum=dict(r0131=round(top_sum_b, 4), b0=round(top_sum_0, 4)),
               selftest=dict(log_eq_diff=round(chk1, 12), decomp_gap=round(chk2, 12), missing_b0_days=chk3),
               verdict=verdict, trial=dict(trial_from=516, trial_to=516))
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    (HERE / "run.log").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
