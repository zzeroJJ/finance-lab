#!/usr/bin/env python3
"""q059 — 섹터 로테이션을 C0의 주식 다리에 넣으면 낙폭이 2.0%p 이상 얕아지는가.

사전등록: projects/quant/prereg.md §q059_sector_rotation (ba11cee).

f = MDD(대체판) − MDD(C0). 9개 원섹터 12-1 모멘텀 상위 k 동일가중, k=2·3·5.
창 1999-01-04~2026-11-12(섹터 스냅샷이 11-12에서 끊긴다), 집행은 결정일 종가.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "projects/quant/code"))
sys.path.insert(0, str(REPO / "projects/quant/lib"))

LO, HI = "1999-01-04", "2026-11-12"
H1 = ("1999-01-04", "2012-12-31")
H2 = ("2013-01-01", "2026-11-12")
SEC = REPO / "data/raw/sector_spdr_1d_20261113"
SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
KS = [2, 3, 5]
BP = 5.0
NBOOT, BLOCK = 2000, 12
THR = 2.0
CHR = -1.0
ALPHA = 0.10

os.environ["C0_END"] = HI
os.environ.setdefault("C0_LIVE_TAIL", "1")
os.environ["C0_EXE_LAG"] = "0"
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402
import c0_books as Q6B  # noqa: E402


def sec_daily() -> pd.DataFrame:
    out = {}
    for k in SECTORS:
        df = pd.read_csv(SEC / (k + ".csv"))
        df.columns = [c.strip().lower() for c in df.columns]
        df["date"] = pd.to_datetime(df["date"])
        s = pd.to_numeric(df.set_index("date")["adjclose"], errors="coerce").dropna()
        out[k] = s
    px = pd.DataFrame(out).sort_index()
    px = px.reindex(A.R_SPX.index).ffill()
    return px.pct_change().fillna(0.0)


def metrics(r: np.ndarray) -> tuple[float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd


def main() -> int:
    A.COST_BPS = 0.0
    rd = sec_daily()                    # 일별 섹터 수익
    px = (1.0 + rd).cumprod()           # 일별 조정종가 대용(수익률 누적)
    me = px.resample(pd.offsets.MonthEnd()).last()
    mom = (me.shift(1) / me.shift(12) - 1.0).dropna(how="all")

    b = Q6B.monthly_books(0)
    c0w = b["C0"].copy()
    c0w.index = pd.PeriodIndex(pd.DatetimeIndex(c0w.index), freq="M")
    c0w = c0w[~c0w.index.duplicated(keep="last")]

    idx = A.R_SPX.index
    idx = idx[(idx >= LO) & (idx <= HI)]
    per = pd.PeriodIndex(idx, freq="M")
    prev = per - 1

    tb = A.R_TB.reindex(idx).fillna(0.0).to_numpy(float)
    b10 = A.R_B10.reindex(idx).fillna(0.0).to_numpy(float)
    c0 = A.simulate(Q6B.ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")["r"]
    c0.index = pd.DatetimeIndex(c0.index)
    c0 = c0.reindex(idx).fillna(0.0).to_numpy(float)

    ws = pd.Series(c0w["SPX"].reindex(prev).fillna(0.0).to_numpy(float), index=idx) if "SPX" in c0w.columns else None
    wb = pd.Series(c0w["B10"].reindex(prev).fillna(0.0).to_numpy(float), index=idx) if "B10" in c0w.columns else None
    if ws is None or wb is None:
        raise SystemExit("C0 장부에 SPX·B10 칸이 없습니다: " + str(list(c0w.columns)))

    S = rd.reindex(idx).fillna(0.0)
    res = {"window": [str(idx[0].date()), str(idx[-1].date())], "days": int(len(idx)),
           "thr": THR, "alpha": ALPHA, "chr": CHR, "bands": {}}
    base = metrics(c0)
    res["base"] = {"cagr": round(base[0], 2), "mdd": round(base[1], 2),
                   "window": res["window"]}

    for k in KS:
        # 월말 M 에서 상위 k, 다음 달 보유
        W = pd.DataFrame(0.0, index=pd.PeriodIndex(mom.index, freq="M"), columns=SECTORS)
        for mdate, row in mom.iterrows():
            top = row.dropna().sort_values(ascending=False).index[:k]
            if len(top) == 0:
                continue
            W.loc[pd.Period(mdate, freq="M"), top] = 1.0 / len(top)
        Wd = W.reindex(prev).fillna(0.0)
        Wd.index = idx
        basket = (Wd.to_numpy(float) * S.to_numpy(float)).sum(axis=1)

        gross = ws.to_numpy(float) * basket + wb.to_numpy(float) * b10
        cash = (1.0 - ws.to_numpy(float) - wb.to_numpy(float))
        r = gross + cash * tb

        # 바스켓 회전 비용: 월 첫 거래일에 5bp x Σ|Δw|
        turn = W.diff().abs().sum(axis=1).fillna(0.0)   # 월별 바스켓 회전
        cost = ws.to_numpy(float) * turn.reindex(per).fillna(0.0).to_numpy(float) * BP / 1e4
        r = r - cost

        m = metrics(r)
        f = m[1] - base[1]
        h1 = slice_metrics(r, idx, *H1)
        h2 = slice_metrics(r, idx, *H2)
        b1 = slice_metrics(c0, idx, *H1)
        b2 = slice_metrics(c0, idx, *H2)
        f1, f2 = h1[1] - b1[1], h2[1] - b2[1]
        p_zero = boot_f(r, c0, idx)
        res["bands"]["k=%d" % k] = {
            "cagr": round(m[0], 2), "mdd": round(m[1], 2),
            "f": round(f, 2), "dcagr": round(m[0] - base[0], 2),
            "p_f_le0": round(p_zero, 3),
            "h1_mdd": round(h1[1], 2), "h2_mdd": round(h2[1], 2),
            "h1_f": round(f1, 2), "h2_f": round(f2, 2),
            "half_same_sign": bool(f1 * f2 > 0),
            "pass": bool(f > THR and p_zero < ALPHA and (m[0] - base[0]) > CHR
                         and f1 * f2 > 0),
        }

    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2),
                                      encoding="utf-8")
    print("창", res["window"][0], "~", res["window"][1], res["days"], "행")
    print("C0 기준 %.2f / %.2f" % (base[0], base[1]))
    for nm, v in res["bands"].items():
        print("%-4s CAGR %6.2f  MDD %7.2f  f %+5.2f  dCAGR %+5.2f  p %.3f  "
              "반쪽 %+5.2f·%+5.2f %s  %s"
              % (nm, v["cagr"], v["mdd"], v["f"], v["dcagr"], v["p_f_le0"],
                 v["h1_f"], v["h2_f"], v["half_same_sign"], "채택" if v["pass"] else "미달"))
    return 0


def slice_metrics(r: np.ndarray, idx: pd.DatetimeIndex, lo: str, hi: str) -> tuple[float, float]:
    sel = (idx >= lo) & (idx <= hi)
    return metrics(r[sel])


def boot_f(a: np.ndarray, bser: np.ndarray, idx: pd.DatetimeIndex) -> float:
    """12개월 짝 블록 부트스트랩. p(f* <= 0)."""
    months = pd.PeriodIndex(idx, freq="M")
    order = np.unique(months)
    pos = {m: np.where(months == m)[0] for m in order}
    rng = np.random.default_rng(20261203)
    n = len(order)
    nb = int(np.ceil(n / BLOCK))
    fs = np.empty(NBOOT)
    for i in range(NBOOT):
        starts = rng.integers(0, max(n - BLOCK + 1, 1), size=nb)
        take = np.concatenate([order[s:s + BLOCK] for s in starts])
        rows = np.concatenate([pos[m] for m in take])
        ma = metrics(a[rows])
        mb = metrics(bser[rows])
        fs[i] = ma[1] - mb[1]
    return float((fs <= 0).mean())


if __name__ == "__main__":
    raise SystemExit(main())
