#!/usr/bin/env python3
"""q057 — 세 다리의 집행 시점을 통일하면 곡선이 바뀌는가.

사전등록: projects/quant/prereg.md §q057_execution_timing (e7097bb).

현행(C): C0 는 결정일 다음 거래일 종가 체결(c0_lib.simulate 의 exe[p+1]),
금·TSMOM 은 결정일 종가 체결(q054.daily_assets 가 다음 달 첫 거래일부터 적용).
A(전부 당일 종가): C0 exe[p], 금·TSMOM 하루 앞.
B(전부 익일 종가): C0 exe[p+1], 금·TSMOM 하루 뒤.

f = CAGR(안) − CAGR(현행). 같은 창 2004-01-02~2026-11-30, 회전 0bp,
배율 2.086, 조달 T-bill + 2.0%/yr.
검산: C 가 커밋된 equity_daily.csv(2026-11-30)와 0.05%p 안쪽이어야 한다.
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
sys.path.insert(0, str(REPO / "projects/quant/experiments/q051_turnover_cost"))

LO, HI = "2004-01-01", "2026-11-30"
H1 = ("2004-01-01", "2015-04-30")
H2 = ("2015-05-01", "2026-11-30")
LEV = 2.086
NBOOT, BLOCK = 2000, 12
THR = 0.30

os.environ["C0_END"] = HI
os.environ.setdefault("C0_LIVE_TAIL", "1")
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402
import c0_books as Q6B  # noqa: E402
import sleeves as S  # noqa: E402
import run as Q51  # noqa: E402

A.COST_BPS = 0.0

import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "q54_run", REPO / "projects/quant/experiments/q054_daily_brake/run.py")
Q54 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(Q54)


def sim_lag(assets: pd.DataFrame, tgt: pd.DataFrame, lag: int) -> pd.Series:
    """c0_lib.simulate 의 고정 비용판. exe 를 결정일 + lag 에 놓는다."""
    idx = assets.index
    tgt = tgt.reindex(columns=assets.columns, fill_value=0.0)
    Aa = assets.to_numpy(float)
    pos = idx.get_indexer(tgt.index)
    if (pos < 0).any():
        raise SystemExit("결정일이 달력에 없다")
    exe = {}
    for p, row in zip(pos, tgt.to_numpy(float)):
        if p + lag < len(idx):
            exe[p + lag] = row
    n, k = Aa.shape
    h = np.zeros(k)
    r = np.zeros(n)
    tb = A.R_TB.reindex(idx).to_numpy(float)
    fin = tb + A.TB / 252.0
    for t in range(n):
        cash = 1.0 - h.sum()
        R = float(h @ Aa[t]) + (cash * (fin[t] if cash < 0 else tb[t]))
        if 1.0 + R > 0:
            h = h * (1.0 + Aa[t]) / (1.0 + R)
        if t in exe:
            h = exe[t].copy()
        r[t] = R
    return pd.Series(r, index=idx)


def legs(lag_c0: int, lag_gt: int) -> dict:
    """세 다리의 일별 수익. lag 은 거래일 수(0=결정일 종가, 1=다음 거래일 종가)."""
    tb_m = S.tb_month()
    tb_d = A.R_TB.copy()
    tb_d.index = pd.DatetimeIndex(tb_d.index)
    b = Q6B.monthly_books(0)

    c0 = sim_lag(Q6B.ASSETS[["SPX", "B10"]], b["C0"], lag_c0)
    c0.index = pd.DatetimeIndex(c0.index)

    g_r, g_w = S.gold_card(tb_m, 0.0)
    gold_d = A.gold_d.copy()
    gold_d.index = pd.DatetimeIndex(gold_d.index)
    gold_ret = gold_d.pct_change().reindex(tb_d.index).fillna(0.0)
    gw = g_w.copy()
    gw.index = pd.PeriodIndex(gw.index, freq="M")
    per = pd.PeriodIndex(tb_d.index, freq="M")
    w_gold = pd.Series(gw.reindex(per).fillna(0.0).to_numpy(), index=tb_d.index)
    if lag_gt:
        w_gold = w_gold.shift(1).fillna(0.0)

    W, _, _ = Q51.tsmom_weights(tb_m)
    Wl = W.shift(1)
    Wl.index = pd.PeriodIndex(Wl.index, freq="M")
    px = {
        "SPX": A.R_SPX, "BOND": A.R_B10,
        "GOLD": gold_ret,
        "COM": S.price("spgsci_yahoo_1d.csv").pct_change(),
        "USD": S.price("dxy_yahoo_1d.csv").pct_change(),
    }
    Rd = pd.DataFrame({k: v.reindex(tb_d.index).fillna(0.0) for k, v in px.items()})
    Wd = pd.DataFrame({k: pd.Series(Wl[k].reindex(per).fillna(0.0).to_numpy(),
                                    index=tb_d.index)
                       for k in ("SPX", "BOND", "GOLD", "COM", "USD")})
    if lag_gt:
        Wd = Wd.shift(1).fillna(0.0)
    gross = Wd.abs().sum(axis=1)
    tsm = (Wd * Rd).sum(axis=1) + (1.0 - gross).clip(lower=0.0) * tb_d

    return {"C0": c0, "G": gold_ret.pipe(lambda x: tb_d + w_gold * (x - tb_d)),
            "T": tsm, "tb": tb_d}


def build(lag_c0: int, lag_gt: int) -> dict:
    D = legs(lag_c0, lag_gt)
    idx = D["tb"].index
    sel = (idx >= LO) & (idx <= HI)
    idx = idx[sel]
    C = {k: D[k].reindex(idx).ffill().fillna(0.0).to_numpy(float) for k in ("C0", "G", "T")}
    tb = D["tb"].reindex(idx).to_numpy(float)
    out = {"C0": C["C0"]}
    for nm, w in (("EQ3T", {"C0": 1 / 3, "G": 1 / 3, "T": 1 / 3}),
                  ("LB1", {"C0": 0.5, "T": 0.5})):
        M = sum(w[c] * C[c] for c in w)
        r, _, _ = Q54.path(M, tb, np.ones(len(M)), "fixed")
        out[nm] = r
    return {"idx": idx, "tb": tb, "r": out}


def stats(r: np.ndarray) -> dict:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return {"cagr": cagr, "mdd": mdd}


def boot_f(a_daily: np.ndarray, b_daily: np.ndarray, idx: pd.DatetimeIndex,
           seed: int = 20261202) -> tuple[float, float]:
    """12개월 짝 블록 부트스트랩. 반환 (p(f*<=0), p(|f*|<THR))."""
    ma = (pd.Series(1.0 + a_daily, index=idx)
          .resample(pd.offsets.MonthEnd()).prod() - 1.0).dropna()
    mb = (pd.Series(1.0 + b_daily, index=idx)
          .resample(pd.offsets.MonthEnd()).prod() - 1.0).dropna()
    n = min(len(ma), len(mb))
    va, vb = ma.to_numpy()[:n], mb.to_numpy()[:n]
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / BLOCK))
    fs = np.empty(NBOOT)
    for i in range(NBOOT):
        starts = rng.integers(0, max(n - BLOCK + 1, 1), size=nb)
        pos = np.concatenate([np.arange(s, min(s + BLOCK, n)) for s in starts])[:n]
        ca = np.prod(1.0 + va[pos])
        cb = np.prod(1.0 + vb[pos])
        yrs = n / 12.0
        fs[i] = (ca ** (1.0 / yrs) - cb ** (1.0 / yrs)) * 100.0
    return float((fs <= 0).mean()), float((np.abs(fs) < THR).mean())


def main() -> int:
    C = build(1, 0)   # 현행
    A_ = build(0, 0)  # 전부 당일 종가
    B_ = build(1, 1)  # 전부 익일 종가

    ref = {"C0": (12.49, -27.10), "EQ3T": (14.45, -29.98), "LB1": (13.57, -29.82)}
    res = {"window": [str(C["idx"][0].date()), str(C["idx"][-1].date())],
           "days": int(len(C["idx"])), "lev": LEV, "thr": THR,
           "anchor": {}, "series": {}}
    worst = 0.0
    for nm in ("C0", "EQ3T", "LB1"):
        s = stats(C["r"][nm])
        d = max(abs(s["cagr"] - ref[nm][0]), abs(s["mdd"] - ref[nm][1]))
        worst = max(worst, d)
        res["anchor"][nm] = {"cagr": round(s["cagr"], 2), "mdd": round(s["mdd"], 2),
                             "ref": list(ref[nm]), "diff": round(d, 2)}
        if d > 0.05:
            raise SystemExit("%s 검산 실패: %.2f/%.2f 대 %s" % (nm, s["cagr"], s["mdd"], ref[nm]))
    res["anchor"]["max_abs_diff"] = round(worst, 2)

    for nm in ("C0", "EQ3T", "LB1"):
        sc = stats(C["r"][nm])
        row = {"cur": {"cagr": round(sc["cagr"], 2), "mdd": round(sc["mdd"], 2)}}
        for tag, X in (("A_당일종가", A_), ("B_익일종가", B_)):
            sx = stats(X["r"][nm])
            f = sx["cagr"] - sc["cagr"]
            p_zero, p_thr = boot_f(X["r"][nm], C["r"][nm], C["idx"])
            h1 = stats_slice(X["r"][nm], C["r"][nm], C["idx"], *H1)
            h2 = stats_slice(X["r"][nm], C["r"][nm], C["idx"], *H2)
            row[tag] = {"cagr": round(sx["cagr"], 2), "mdd": round(sx["mdd"], 2),
                        "f": round(f, 2),
                        "dmdd": round(sx["mdd"] - sc["mdd"], 2),
                        "p_f_le0": round(p_zero, 4), "p_abs_lt_thr": round(p_thr, 4),
                        "h1_f": h1, "h2_f": h2,
                        "half_same_sign": bool(h1 * h2 > 0)}
        res["series"][nm] = row

    out = HERE / "result.json"
    out.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

    print("창", res["window"][0], "~", res["window"][1], res["days"], "행")
    print("검산 최대 차이 %.2f%%p (허용 0.05)" % worst)
    for nm, row in res["series"].items():
        print("%-4s 현행 %.2f/%7.2f" % (nm, row["cur"]["cagr"], row["cur"]["mdd"]))
        for tag in ("A_당일종가", "B_익일종가"):
            v = row[tag]
            print("   %-9s %6.2f/%7.2f  f %+5.2f  dMDD %+5.2f  p(f<=0) %.3f  반쪽 %+5.2f·%+5.2f %s"
                  % (tag, v["cagr"], v["mdd"], v["f"], v["dmdd"], v["p_f_le0"],
                     v["h1_f"], v["h2_f"], "일치" if v["half_same_sign"] else "불일치"))
    print("결과:", out)
    return 0


def stats_slice(a: np.ndarray, b: np.ndarray, idx: pd.DatetimeIndex,
                lo: str, hi: str) -> float:
    sel = (idx >= lo) & (idx <= hi)
    sa = stats(a[sel])
    sb = stats(b[sel])
    return round(sa["cagr"] - sb["cagr"], 2)


if __name__ == "__main__":
    raise SystemExit(main())
