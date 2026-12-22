#!/usr/bin/env python3
"""astro 조건부 신호 스캐너 — 미국장 종가 뒤 조건을 계산해 '다음 거래일 발동'을 알린다.

규칙 2개(둘 다 이미 잠근 정의를 그대로 옮김, 새 추정 없음):
1) REBOUND 급락 다음 날: e354/e364·보드 signals.csv REBOUND.
   r_t = ln(Close_t/Close_{t-1}), sd_t = 직전 60거래일 표준편차(min 40),
   r_t < -4*sd_t 인 날의 '다음 거래일'이 마스크일. 자료 sp500_yahoo_1d close.
2) 5일 반전: e675 Ab1.
   x_t = 100*ln(TR_t/TR_{t-5}), 올해 이전 연도 x의 20백분위 이하인 날 ->
   t+1 종가 진입, t+6 종가 청산(5거래일 보유). 자료 sp500_tr_yahoo_1d adjclose.

사용: /home/rakazo/venv/bin/python projects/astro/tools/scan_conditional.py
출력: 최신 거래일 기준 각 규칙의 값·문턱·발동 여부, 최근 발동 이력.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
PX = ROOT / "data/raw/sp500_yahoo_1d.csv"
TR = ROOT / "data/raw/sp500_tr_yahoo_1d.csv"


def rebound():
    d = pd.read_csv(PX, parse_dates=["date"])[["date", "close"]].dropna()
    d = d[d["close"] > 0].sort_values("date").drop_duplicates("date").reset_index(drop=True)
    c = d["close"].to_numpy(float)
    r = np.log(c[1:] / c[:-1])
    dates = d["date"].to_numpy()[1:]
    sd = pd.Series(r).rolling(60, min_periods=40).std().to_numpy()
    crash = r < -4.0 * sd
    # mask day i+1 when crash at i
    out = {"name": "REBOUND 급락 다음 날(e354/e364)",
           "asof": str(pd.Timestamp(dates[-1]).date()),
           "last_return_pct": round(float(r[-1] * 100), 4),
           "sd60_pct": round(float(sd[-1] * 100), 4),
           "threshold_pct": round(float(-4 * sd[-1] * 100), 4),
           "triggered_for_next_session": bool(crash[-1]),
           "n_trigger_since_1970": int(np.nansum(crash)),
           "recent": [str(pd.Timestamp(dates[i + 1]).date()) for i in np.where(crash)[0][-5:] if i + 1 < len(dates)]}
    return out


def reversal_5d():
    d = pd.read_csv(TR, parse_dates=["date"])[["date", "adjclose"]].dropna()
    d = d[d["adjclose"] > 0].sort_values("date").drop_duplicates("date").reset_index(drop=True)
    c = d["adjclose"].to_numpy(float)
    dates = d["date"].to_numpy()
    x = 100.0 * (np.log(c[5:]) - np.log(c[:-5]))
    xd = dates[5:]
    yr = pd.DatetimeIndex(xd).year.to_numpy()
    cur = yr[-1]
    prev = x[yr < cur]
    q20 = float(np.percentile(prev, 20))
    val = float(x[-1])
    trig = val <= q20
    # recent triggers (same expanding rule)
    hits = []
    for yy in np.unique(yr):
        p = x[yr < yy]
        if len(p) < 250:
            continue
        q = np.percentile(p, 20)
        idx = np.where((yr == yy) & (x <= q))[0]
        hits.extend(idx.tolist())
    recent = [str(pd.Timestamp(xd[i]).date()) for i in sorted(hits)[-5:]]
    return {"name": "5일 반전(e675 Ab1)",
            "asof": str(pd.Timestamp(xd[-1]).date()),
            "ret5_pct": round(val, 4),
            "q20_prev_years_pct": round(q20, 4),
            "triggered": bool(trig),
            "entry": "next close (t+1)",
            "exit": "t+6 close (5 sessions)",
            "n_trigger_since_1988": int(len(hits)),
            "recent": recent}


def main():
    res = [rebound(), reversal_5d()]
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
