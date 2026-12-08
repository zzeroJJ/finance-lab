#!/usr/bin/env python3
"""q115 — 풋 다리를 매일 평가하면 q094·q099의 낙폭이 얼마나 깊어지는가.

사전등록: projects/quant/prereg.md §q115_put_mtm.
q094 = C0 0.5 + 풋매도 0.5 (L 1.75), q099 = LB1 0.5 + 풋매도 0.5 (L 2.00).
풋 다리를 (가) 만기 손익만, (나) 매일 블랙숄즈 재평가 두 판으로 잰다.
창 2004-01-02~2026-11-30, 5bp, 조달 0.4%p. 측정이라 등급 없음.
"""
from __future__ import annotations

import importlib.util
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
HARNESS = REPO / "projects/quant/experiments/_harness/q094_q103/run.py"
spec = importlib.util.spec_from_file_location("q94", HARNESS)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

L_OF = {"q094_mix": 1.75, "q099_mix": 2.00}
MIX_OF = {"q094_mix": {"C0": 0.5, "PUTS": 0.5}, "q099_mix": {"LB1": 0.5, "PUTS": 0.5}}


def bs_put_scaled(sig: float, r: float, T: float, x: float, k: float) -> float:
    """기초자산을 x(행사가/기초 비율)로 본 풋 가격. 배당 0, 콜과 풋 패리티의 표준식."""
    if sig <= 0.005 or T <= 0:
        return max(0.0, k - x)
    st = sig * math.sqrt(T)
    keff = k / x
    d1 = (math.log(1.0 / keff) + (r + 0.5 * sig * sig) * T) / st
    d2 = d1 - st
    return x * (keff * math.exp(-r * T) * m.ncdf(-d2) - m.ncdf(-d1))


def puts_daily(cal, spx, vix, tb) -> pd.Series:
    """현금 담보 5% 외가격 1개월 풋 매도. 매일 재평가."""
    px = (1.0 + spx).cumprod()
    cum = np.ones(len(cal))
    mends = cal.get_indexer(cal.to_series().resample("ME").last().values)
    idx = {d: i for i, d in enumerate(cal)}
    val = np.ones(len(cal))
    nav = 1.0
    r_out = np.zeros(len(cal))
    for a, b in zip(mends[:-1], mends[1:]):
        if a < 0 or b <= a:
            continue
        T0 = (cal[b] - cal[a]).days / 365.0
        sig0 = float(vix.iloc[a]) / 100.0 if np.isfinite(vix.iloc[a]) else 0.20
        r0 = float(tb.iloc[a]) * 252.0
        pr = bs_put_scaled(sig0, r0, T0, 1.0, m.K_PUT)
        s0 = float(px.iloc[a])
        prev = 1.0
        for t in range(a + 1, b + 1):
            days = (cal[t] - cal[a]).days
            T = max(0.0, T0 - days / 365.0)
            sig = float(vix.iloc[t]) / 100.0 if np.isfinite(vix.iloc[t]) else sig0
            r = float(tb.iloc[t]) * 252.0
            x = float(px.iloc[t]) / s0
            growth = float(np.prod(1.0 + tb.iloc[a + 1:t + 1].to_numpy(float)))
            if t == b:
                payoff = max(0.0, m.K_PUT - x)
                v = growth * (1.0 + pr - payoff)
            else:
                v = growth * (1.0 + pr - bs_put_scaled(sig, r, T, x, m.K_PUT))
            r_out[t] = v / prev - 1.0
            prev = v
        nav *= prev
    return pd.Series(r_out, index=cal)


def main() -> int:
    m.A.COST_BPS = m.BP
    cal = pd.DatetimeIndex(m.A.CAL)
    cal = cal[(cal >= m.LO) & (cal <= m.HI)]
    books, tb = m.build_books(cal)
    base = books["C0"]
    mb = m.monthly(base)
    m_base = m.met(base.to_numpy(float))

    spx = books["B0"] if "B0" in books else None
    board = pd.read_csv(m.BOARD, parse_dates=["date"]).set_index("date").reindex(cal).ffill()
    spx = board["B0"].pct_change().fillna(0.0)
    vix = m.price("vix_yahoo_1d.csv").reindex(cal).ffill()

    daily = puts_daily(cal, spx, vix, tb)
    out = {"window": [str(cal[0].date()), str(cal[-1].date())], "days": int(len(cal)),
           "cost_bps": m.BP, "fin": m.FIN, "thr": m.THR, "seed": m.SEED,
           "base": {"cagr": round(m_base[0], 2), "mdd": round(m_base[1], 2),
                    "calmar": round(m_base[2], 3)},
           "put_only": {"expiry": [round(x, 2) for x in m.met(books["PUTS"].to_numpy(float))],
                        "daily": [round(x, 2) for x in m.met(daily.to_numpy(float))]},
           "results": {}}
    b2 = books.copy()
    b2["PUTS_D"] = daily
    for k, w in MIX_OF.items():
        w_d = {("PUTS_D" if c == "PUTS" else c): v for c, v in w.items()}
        for tag, bk, ww in (("만기", b2, {c: v for c, v in w.items()}),
                            ("매일", b2, w_d)):
            rm = m.mix_returns(bk, ww, cal, tb, m.BP)
            rl = m.lever(rm, tb, L_OF[k])
            mc = m.met(rl.to_numpy(float))
            f = mc[0] - m_base[0]
            p = m.boot_p_cagr(m.monthly(rl), mb, m.BLOCK, m.NBOOT, m.SEED)
            i1 = (cal >= m.H1[0]) & (cal <= m.H1[1])
            i2 = (cal >= m.H2[0]) & (cal <= m.H2[1])
            f1 = m.met(rl[i1].to_numpy(float))[0] - m.met(base[i1].to_numpy(float))[0]
            f2 = m.met(rl[i2].to_numpy(float))[0] - m.met(base[i2].to_numpy(float))[0]
            out["results"][f"{k}_{tag}"] = {
                "L": L_OF[k], "cagr": round(mc[0], 2), "mdd": round(mc[1], 2),
                "calmar": round(mc[2], 3), "f": round(f, 2), "p": round(p, 3),
                "h1": round(f1, 2), "h2": round(f2, 2),
                "beats_both": bool(mc[0] > m_base[0] and mc[1] >= m_base[1])}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("기준 C0  %.2f  %.2f  %.3f" % m_base)
    print("풋 단독  만기 %s   매일 %s" % (out["put_only"]["expiry"], out["put_only"]["daily"]))
    for k, d in out["results"].items():
        print("%-14s L %.2f  CAGR %6.2f  MDD %7.2f  Calmar %5.3f  f %6.2f  p %5.3f  앞 %5.2f 뒤 %5.2f  %s"
              % (k, d["L"], d["cagr"], d["mdd"], d["calmar"], d["f"], d["p"], d["h1"],
                 d["h2"], "이김" if d["beats_both"] else "짐"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
