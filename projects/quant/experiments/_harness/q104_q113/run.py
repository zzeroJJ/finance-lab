#!/usr/bin/env python3
"""q104~q113 — 새 아이디어 5건과 그것을 C0와 섞은 조합 5건.

사전등록: projects/quant/prereg.md §q104~q113.
f = CAGR(L*) − CAGR(C0), L* = MDD 가 C0보다 나쁘지 않은 가장 큰 L(1.00~3.00, 0.25 간격).
창 2004-01-02~2026-11-30, 편도 5bp, 조달 T-bill + 0.4%p.
"""
from __future__ import annotations

import json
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
NBOOT, BLOCK, SEED = 2000, 12, 20261207
BP = 5.0

os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["C0_EXE_LAG"] = "0"
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402

RAW = REPO / "data/raw"
BOARD = REPO / "projects/quant/knowledge/board/equity_daily.csv"


def met(r) -> tuple[float, float, float]:
    r = np.asarray(r, dtype=float)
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


def price(fn: str, col: str = "close") -> pd.Series:
    d = pd.read_csv(RAW / fn)
    d.columns = [c.strip().lower() for c in d.columns]
    dc = "date" if "date" in d.columns else "observation_date"
    d[dc] = pd.to_datetime(d[dc])
    s = pd.to_numeric(d.set_index(dc)[col], errors="coerce")
    return s[~s.index.duplicated(keep="last")].sort_index().dropna()


def build(cal: pd.DatetimeIndex) -> tuple[pd.DataFrame, pd.Series]:
    brd = pd.read_csv(BOARD, parse_dates=["date"]).set_index("date").reindex(cal).ffill()
    rets = pd.DataFrame({k: brd[k].pct_change().fillna(0.0) for k in ("C0", "EQ3T", "LB1", "B0", "B1")})
    tb = pd.Series(A.R_TB.reindex(cal).ffill().fillna(0.0), index=cal)
    spx = rets["B0"]
    px = (1.0 + spx).cumprod()
    tbv = tb.to_numpy()
    spv = spx.to_numpy()

    def lag(w: np.ndarray) -> np.ndarray:
        """오늘 종가로 오늘 수익을 먹지 않도록 하루 밀어 쓴다."""
        out = np.empty_like(w)
        out[0] = 0.0
        out[1:] = w[:-1]
        return out

    def book(w: np.ndarray) -> pd.Series:
        return pd.Series(tbv + lag(w) * (spv - tbv), index=cal)

    # q104 52주 신고가 근접 (George & Hwang 2004)
    hi252 = px.rolling(252, min_periods=252).max()
    w104 = np.nan_to_num(np.clip((px / hi252 - 0.80).to_numpy() / 0.20, 0.0, 1.0), nan=0.0)

    # q105 변동성 관리 (Moreira & Muir 2017): 지난 20일 실현변동성의 역수 배율
    vol20 = spx.rolling(20, min_periods=20).std() * np.sqrt(252.0)
    w105 = np.nan_to_num(np.clip(0.13 / vol20.to_numpy(), 0.2, 2.0), nan=0.0)

    # q106 CPPI (Black & Jones 1986, Perold 1986): 바닥 = 최고가의 80%, 승수 3
    V = 1.0
    peak = 1.0
    r106 = np.zeros(len(cal))
    for t in range(len(cal)):
        floor = 0.80 * peak
        expo = float(np.clip(3.0 * (V - floor) / V, 0.0, 1.5)) if V > 0 else 0.0
        rr = tbv[t] + expo * (spv[t] - tbv[t])
        V *= 1.0 + rr
        peak = max(peak, V)
        r106[t] = rr
    b106 = pd.Series(r106, index=cal)

    # q107 10년물 추세 단독 (Moskowitz·Ooi·Pedersen 2012)
    b10 = rets["C0"] * 0.0
    bond = pd.Series(A.R_B10.reindex(cal).fillna(0.0), index=cal)
    bp_ = (1.0 + bond).cumprod()
    b12 = bp_ / bp_.shift(252) - 1.0
    w107 = np.nan_to_num(np.clip(b12.to_numpy() / 0.05, 0.0, 1.0), nan=0.0)
    b107 = pd.Series(tbv + lag(w107) * (bond.to_numpy() - tbv), index=cal)

    # q108 연준 정책금리 사이클 (DFF 12개월 변화)
    dff = price("dff_fred.csv", "dff") if (RAW / "dff_fred.csv").exists() else None
    if dff is None:
        cand = sorted(RAW.glob("dff*.csv"))
        dff = price(cand[0].name, "dff")
    ff = pd.Series(dff.reindex(cal).ffill().to_numpy(), index=cal)
    chg = (ff - ff.shift(252)).to_numpy()
    w108 = np.nan_to_num(np.clip((0.25 - chg) / 0.75, 0.0, 1.0), nan=0.0)
    b108 = book(w108)

    return pd.DataFrame({"C0": rets["C0"], "EQ3T": rets["EQ3T"], "LB1": rets["LB1"],
                         "B0": rets["B0"], "B1": rets["B1"],
                         "HIGH52": book(w104), "VOLMGD": book(w105), "CPPI": b106,
                         "BONDTR": b107, "FEDCYC": b108}), tb


def mix_returns(books: pd.DataFrame, w: dict, cal: pd.DatetimeIndex, tb: pd.Series, bp: float) -> pd.Series:
    cols = list(w)
    N = np.array([w[c] for c in cols], dtype=float)
    N = N / N.sum()
    R = books[cols].to_numpy(float)
    h = np.zeros(len(cols))
    r = np.zeros(len(cal))
    c = bp / 1e4
    mends = set(cal.get_indexer(cal.to_series().resample("ME").last().values))
    for t in range(len(cal)):
        cash = 1.0 - h.sum()
        R_t = float(h @ R[t]) + cash * float(tb.iloc[t])
        if 1.0 + R_t > 0:
            h = h * (1.0 + R[t]) / (1.0 + R_t)
        if t in mends:
            tr = float(np.abs(N - h).sum())
            if tr > 1e-12:
                R_t = (1.0 + R_t) * (1.0 - c * tr) - 1.0
                h = N.copy()
        r[t] = R_t
    return pd.Series(r, index=cal)


def lever(r: pd.Series, tb: pd.Series, L: float) -> pd.Series:
    return tb + L * (r - tb) - max(0.0, L - 1.0) * FIN / 252.0


CASES = {
    "q104_high52": {"HIGH52": 1.0},
    "q105_volmgd": {"VOLMGD": 1.0},
    "q106_cppi": {"CPPI": 1.0},
    "q107_bondtr": {"BONDTR": 1.0},
    "q108_fedcyc": {"FEDCYC": 1.0},
    "q109_mix": {"C0": 0.5, "HIGH52": 0.5},
    "q110_mix": {"C0": 0.5, "VOLMGD": 0.5},
    "q111_mix": {"C0": 0.5, "CPPI": 0.5},
    "q112_mix": {"C0": 0.5, "BONDTR": 0.5},
    "q113_mix": {"C0": 0.5, "FEDCYC": 0.5},
}


def main() -> int:
    A.COST_BPS = BP
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= LO) & (cal <= HI)]
    books, tb = build(cal)
    base = books["C0"]
    m_base = met(base)
    mb = monthly(base)

    out = {"window": [str(cal[0].date()), str(cal[-1].date())], "days": int(len(cal)),
           "cost_bps": BP, "fin": FIN, "thr": THR, "lgrid": LGRID, "seed": SEED,
           "base": {"cagr": round(m_base[0], 2), "mdd": round(m_base[1], 2),
                    "calmar": round(m_base[2], 3)}, "results": {}}
    for k, w in CASES.items():
        if len(w) == 1:
            rm = books[[*w][0]]
        else:
            rm = mix_returns(books, w, cal, tb, BP)
        grid = {}
        for L in LGRID:
            mm = met(lever(rm, tb, L))
            grid[L] = (round(mm[0], 2), round(mm[1], 2))
        okL = [L for L in LGRID if grid[L][1] >= m_base[1]]
        Ls = max(okL) if okL else LGRID[0]
        rl = lever(rm, tb, Ls)
        mc = met(rl)
        f = mc[0] - m_base[0]
        p = boot_p_cagr(monthly(rl), mb, BLOCK, NBOOT, SEED)
        i1 = (cal >= H1[0]) & (cal <= H1[1])
        i2 = (cal >= H2[0]) & (cal <= H2[1])
        f1 = met(rl[i1])[0] - met(base[i1])[0]
        f2 = met(rl[i2])[0] - met(base[i2])[0]
        ok = (f >= THR) and (mc[1] >= m_base[1]) and (p < ALPHA) and (f1 > 0) and (f2 > 0)
        mu = met(rm)
        out["results"][k] = {"weights": w, "L_star": Ls, "cagr": round(mc[0], 2),
                             "mdd": round(mc[1], 2), "calmar": round(mc[2], 3),
                             "f": round(f, 2), "p": round(p, 3), "h1": round(f1, 2),
                             "h2": round(f2, 2), "pass": bool(ok),
                             "unlev": {"cagr": round(mu[0], 2), "mdd": round(mu[1], 2),
                                       "calmar": round(mu[2], 3)},
                             "grid": {str(L): grid[L] for L in LGRID}}
    for c in ("B0", "B1", "EQ3T", "LB1"):
        mm = met(books[c])
        out["ref_" + c] = {"cagr": round(mm[0], 2), "mdd": round(mm[1], 2)}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    print("기준 C0  CAGR %.2f  MDD %.2f  Calmar %.3f" % m_base)
    print("%-13s %5s %7s %7s %6s %7s %6s %6s %6s  %s" %
          ("실험", "L*", "CAGR", "MDD", "f", "무배율C", "무배율M", "앞", "뒤", "판정"))
    for k, d in out["results"].items():
        print("%-13s %5.2f %7.2f %7.2f %6.2f %7.2f %6.2f %6.2f %6.2f  %s"
              % (k, d["L_star"], d["cagr"], d["mdd"], d["f"], d["unlev"]["cagr"],
                 d["unlev"]["mdd"], d["h1"], d["h2"], "채택" if d["pass"] else "미달"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
