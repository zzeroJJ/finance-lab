#!/usr/bin/env python3
"""q094~q103 — 저낙폭 책을 섞고 배율을 맞추면 C0를 이기는가.

사전등록: projects/quant/prereg.md §q094~q103.
f = CAGR(L*) − CAGR(C0), L* = MDD 가 C0보다 나쁘지 않은 가장 큰 L(1.00~3.00, 0.25 간격).
창 2004-01-02~2026-11-30, 5bp, 조달 T-bill + 0.4%p.
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
sys.path.insert(0, str(REPO / "projects/quant/code"))

LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
THR, ALPHA, FIN = 0.50, 0.10, 0.004
LGRID = [round(1.0 + 0.25 * i, 2) for i in range(9)]
K_PUT = 0.95
NBOOT, BLOCK, SEED = 2000, 12, 20261207
BP = 5.0

os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["C0_EXE_LAG"] = "0"
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402

RAW = REPO / "data/raw"
BOARD = REPO / "projects/quant/knowledge/board/equity_daily.csv"


def met(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def monthly(r: pd.Series) -> np.ndarray:
    return ((1.0 + r).resample("ME").prod() - 1.0).to_numpy(float)


def cagr_of(m: np.ndarray) -> float:
    return float(np.cumprod(1.0 + m)[-1] ** (12.0 / len(m)) - 1.0) * 100.0


def boot_p_cagr(a: np.ndarray, b: np.ndarray, block: int, nb: int, seed: int) -> float:
    rng = np.random.default_rng(seed)
    n = len(a)
    k = n // block
    if k < 2:
        return float("nan")
    fs = np.empty(nb)
    for i in range(nb):
        starts = rng.integers(0, n - block, size=k)
        idx = np.concatenate([np.arange(s, s + block) for s in starts])
        fs[i] = cagr_of(a[idx]) - cagr_of(b[idx])
    return float((fs <= 0).mean())


def ncdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def bs_put(sigma: float, r: float, T: float, k: float = K_PUT) -> float:
    if sigma <= 0 or T <= 0:
        return 0.0
    st = sigma * math.sqrt(T)
    d1 = (math.log(1.0 / k) + (r + 0.5 * sigma * sigma) * T) / st
    return k * math.exp(-r * T) * ncdf(-(d1 - st)) - ncdf(-d1)


def price(fn: str, col: str = "close") -> pd.Series:
    d = pd.read_csv(RAW / fn)
    d.columns = [c.strip().lower() for c in d.columns]
    dc = "date" if "date" in d.columns else "observation_date"
    d[dc] = pd.to_datetime(d[dc])
    s = pd.to_numeric(d.set_index(dc)[col], errors="coerce")
    return s[~s.index.duplicated(keep="last")].sort_index().dropna()


def build_books(cal: pd.DatetimeIndex) -> pd.DataFrame:
    brd = pd.read_csv(BOARD, parse_dates=["date"]).set_index("date")
    brd = brd.reindex(cal).ffill()
    rets = pd.DataFrame({k: brd[k].pct_change().fillna(0.0) for k in ("C0", "EQ3T", "LB1")})

    spx = rets["C0"] * 0.0 + rets["B0"] if "B0" in rets else None
    spx = brd["B0"].pct_change().fillna(0.0)
    tb = A.R_TB.reindex(cal).ffill().fillna(0.0)

    # 풋 매도: 5% 외가격 1개월 SPX 풋을 현금 담보로 매도
    vix = price("vix_yahoo_1d.csv").reindex(cal).ffill()
    px = (1.0 + spx).cumprod()
    ps = tb.copy() * 0.0
    prem = np.zeros(len(cal))
    mends = cal.get_indexer(cal.to_series().resample("ME").last().values)
    for a, b in zip(mends[:-1], mends[1:]):
        if a < 0 or b <= a:
            continue
        T = (cal[b] - cal[a]).days / 365.0
        sig = float(vix.iloc[a]) / 100.0 if np.isfinite(vix.iloc[a]) else 0.20
        pr = bs_put(sig, float(tb.iloc[a]) * 252.0, T)
        payoff = max(0.0, K_PUT - float(px.iloc[b]) / float(px.iloc[a]))
        prem[a + 1] += pr
        prem[b] -= payoff
    put_sell = tb + pd.Series(prem, index=cal)

    # 역변동성 5자산 월간
    gold = A.gold_d.pct_change()
    com = price("spgsci_yahoo_1d.csv").pct_change()
    usd = price("dxy_yahoo_1d.csv").pct_change()
    U = pd.DataFrame({"S": spx, "B10": A.R_B10.reindex(cal).fillna(0.0),
                      "GOLD": gold.reindex(cal), "COM": com.reindex(cal),
                      "USD": usd.reindex(cal)}).reindex(cal).fillna(0.0)
    mret = (1.0 + U).groupby(pd.PeriodIndex(cal, freq="M")).prod() - 1.0
    iv = 1.0 / mret.rolling(36, min_periods=36).std()
    W = iv.div(iv.sum(axis=1), axis=0).dropna(how="all").shift(1).dropna(how="all")  # 다음 달 적용
    rp = pd.Series(0.0, index=cal)
    for m, w in W.iterrows():
        mask = pd.PeriodIndex(cal, freq="M") == m
        r = (U[mask] * w.reindex(U.columns).fillna(0.0)).sum(axis=1)
        rp[mask] = r.to_numpy()
    rp = rp + tb * (1.0 - 1.0)  # gross 1.0, 현금 몫 없음

    # 낙폭 브레이크: C0 고점 대비 낙폭 10%→25%에서 노출 1→0
    eqc = (1.0 + rets["C0"]).cumprod()
    dd = (eqc / eqc.cummax() - 1.0).to_numpy()
    m = np.clip((0.25 + dd) / 0.15, 0.0, 1.0)
    m = np.concatenate([[0.0], m[:-1]])  # 하루 밀기
    ddb = tb + m * (rets["C0"].to_numpy() - tb.to_numpy())
    ddb = pd.Series(ddb, index=cal)

    # 금모멘텀
    gp = (1.0 + gold.reindex(cal).fillna(0.0)).cumprod()
    g12 = (gp / gp.shift(252) - 1.0)
    wg = np.nan_to_num(np.clip((g12 / 0.10).to_numpy(), 0.0, 1.0), nan=0.0)
    wg = np.concatenate([[0.0], wg[:-1]])  # 하루 밀기
    gm = tb + wg * (gold.reindex(cal).fillna(0.0).to_numpy() - tb.to_numpy())
    gm = pd.Series(gm, index=cal)

    return pd.DataFrame({"C0": rets["C0"], "EQ3T": rets["EQ3T"], "LB1": rets["LB1"],
                         "B1": brd["B1"].pct_change().fillna(0.0), "PUTS": put_sell,
                         "RP": rp, "DDB": ddb, "GOLD": gm}), tb


def mix_returns(books: pd.DataFrame, w: dict, cal: pd.DatetimeIndex, tb: pd.Series, bp: float) -> pd.Series:
    cols = list(w)
    tgt = np.array([w[c] for c in cols], dtype=float)
    R = books[cols].to_numpy(float)
    n = len(cal)
    h = np.zeros(len(cols))
    r = np.zeros(n)
    turn = np.zeros(n)
    c = bp / 1e4
    mends = set(cal.get_indexer(cal.to_series().resample("ME").last().values))
    N = tgt / tgt.sum() if tgt.sum() > 0 else tgt
    for t in range(n):
        cash = 1.0 - h.sum()
        R_t = float(h @ R[t]) + cash * float(tb.iloc[t])
        if 1.0 + R_t > 0:
            h = h * (1.0 + R[t]) / (1.0 + R_t)
        if t in mends:
            tr = float(np.abs(N - h).sum())
            if tr > 1e-12:
                R_t = (1.0 + R_t) * (1.0 - c * tr) - 1.0
                turn[t] = tr
                h = N.copy()
        r[t] = R_t
    return pd.Series(r, index=cal)


def lever(r: pd.Series, tb: pd.Series, L: float) -> pd.Series:
    ex = r - tb
    return tb + L * ex - max(0.0, L - 1.0) * FIN / 252.0


MIXES = {
    "q094_mix": {"C0": 0.5, "PUTS": 0.5},
    "q095_mix": {"C0": 0.7, "PUTS": 0.3},
    "q096_mix": {"C0": 0.5, "RP": 0.5},
    "q097_mix": {"C0": 0.7, "RP": 0.3},
    "q098_mix": {"C0": 0.5, "DDB": 0.5},
    "q099_mix": {"LB1": 0.5, "PUTS": 0.5},
    "q100_mix": {"EQ3T": 0.5, "PUTS": 0.5},
    "q101_mix": {"C0": 0.4, "PUTS": 0.3, "RP": 0.3},
    "q102_mix": {"C0": 0.5, "GOLD": 0.5},
    "q103_mix": {"C0": 0.5, "B1": 0.5},
}


def main() -> int:
    A.COST_BPS = BP
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= LO) & (cal <= HI)]
    books, tb = build_books(cal)
    base = books["C0"]
    m_base = met(base.to_numpy(float))
    mb = monthly(base)

    out = {"window": [str(cal[0].date()), str(cal[-1].date())], "days": int(len(cal)),
           "cost_bps": BP, "fin": FIN, "thr": THR, "lgrid": LGRID, "seed": SEED,
           "base": {"cagr": round(m_base[0], 2), "mdd": round(m_base[1], 2),
                    "calmar": round(m_base[2], 3)},
           "results": {}}
    for k, w in MIXES.items():
        rm = mix_returns(books, w, cal, tb, BP)
        rows = {}
        for L in LGRID:
            rl = lever(rm, tb, L)
            mm = met(rl.to_numpy(float))
            rows[L] = (round(mm[0], 2), round(mm[1], 2))
        okL = [L for L in LGRID if rows[L][1] >= m_base[1]]
        Ls = max(okL) if okL else LGRID[0]
        rl = lever(rm, tb, Ls)
        mc = met(rl.to_numpy(float))
        f = mc[0] - m_base[0]
        p = boot_p_cagr(monthly(rl), mb, BLOCK, NBOOT, SEED)
        i1 = (cal >= H1[0]) & (cal <= H1[1])
        i2 = (cal >= H2[0]) & (cal <= H2[1])
        f1 = met(rl[i1].to_numpy(float))[0] - met(base[i1].to_numpy(float))[0]
        f2 = met(rl[i2].to_numpy(float))[0] - met(base[i2].to_numpy(float))[0]
        ok = (f >= THR) and (mc[1] >= m_base[1]) and (p < ALPHA) and (f1 > 0) and (f2 > 0)
        out["results"][k] = {"weights": w, "L_star": Ls, "cagr": round(mc[0], 2),
                             "mdd": round(mc[1], 2), "calmar": round(mc[2], 3),
                             "f": round(f, 2), "p": round(p, 3), "h1": round(f1, 2),
                             "h2": round(f2, 2), "pass": bool(ok),
                             "unlev": {"cagr": round(met(rm.to_numpy(float))[0], 2),
                                       "mdd": round(met(rm.to_numpy(float))[1], 2)},
                             "grid": {str(L): rows[L] for L in LGRID}}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("기준 C0  CAGR %.2f  MDD %.2f  Calmar %.3f" % m_base)
    print("%-12s %6s %7s %7s %6s %7s %6s %6s %6s  %s" %
          ("실험", "L*", "CAGR", "MDD", "f", "무배율C", "무배율M", "앞", "뒤", "판정"))
    for k, d in out["results"].items():
        print("%-12s %6.2f %7.2f %7.2f %6.2f %7.2f %6.2f %6.2f %6.2f  %s"
              % (k, d["L_star"], d["cagr"], d["mdd"], d["f"], d["unlev"]["cagr"],
                 d["unlev"]["mdd"], d["h1"], d["h2"], "채택" if d["pass"] else "미달"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
