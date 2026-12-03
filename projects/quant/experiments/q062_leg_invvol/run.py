#!/usr/bin/env python3
"""q062 — EQ3T 다리 가중을 역변동성으로 바꾸면 낙폭이 얕아지는가.

사전등록: projects/quant/prereg.md §q062_leg_invvol (17f0885).

f = MDD(역변동성 판) − MDD(등가중 EQ3T).
다리별 월별 수익의 36개월(최소 24) 표준편차로 w = (1/σ)/Σ(1/σ).
창 2004-01-02~2026-11-30, 배율 2.086, 결정일 종가(MOC), 비용 0.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "projects/quant/code"))

LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
THR = 1.0
CHR = -1.0
ALPHA = 0.10
NBOOT, BLOCK = 2000, 12
SEED = 20261203
LEG = ("C0", "G", "T")
CAP = (0.10, 0.55)

os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["C0_EXE_LAG"] = "0"
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402


def load_q54():
    p = REPO / "projects/quant/experiments/q054_daily_brake/run.py"
    spec = importlib.util.spec_from_file_location("q54_daily_brake", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def metrics(r: np.ndarray) -> tuple[float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd


def slice_metrics(r: np.ndarray, idx: pd.DatetimeIndex, lo: str, hi: str) -> tuple[float, float]:
    sel = (idx >= lo) & (idx <= hi)
    return metrics(r[sel])


def vol_weights(mr: pd.DataFrame, win: int, minp: int, cap: tuple[float, float] | None) -> pd.DataFrame:
    vol = mr.rolling(win, min_periods=minp).std()
    inv = (1.0 / vol).replace([np.inf, -np.inf], np.nan)
    w = inv.div(inv.sum(axis=1), axis=0)
    if cap is not None:
        for _ in range(3):
            w = w.clip(lower=cap[0], upper=cap[1])
            w = w.div(w.sum(axis=1), axis=0)
    return w


def apply_daily(w: pd.DataFrame, per: pd.PeriodIndex, legs: dict[str, np.ndarray]) -> np.ndarray:
    """월별 무게(그 달까지의 정보)를 다음 달 일별 수익에 적용한다."""
    wa = w.shift(1)
    out = np.zeros(len(per))
    for c in LEG:
        s = pd.Series(wa[c].reindex(per).fillna(0.0).to_numpy(float), index=per)
        out += s.to_numpy(float) * legs[c]
    return out


def main() -> int:
    A.COST_BPS = 0.0
    Q54 = load_q54()
    D = Q54.daily_assets(S.tb_month())
    idx = pd.DatetimeIndex(D["tb"].index)
    tb = D["tb"].reindex(idx).fillna(0.0).to_numpy(float)
    legs = {c: D[c].reindex(idx).ffill().fillna(0.0).to_numpy(float) for c in LEG}

    per = pd.PeriodIndex(idx, freq="M")
    mr = pd.DataFrame({c: (1.0 + pd.Series(legs[c], index=idx)).groupby(per).prod() - 1.0 for c in LEG})

    sel = (idx >= LO) & (idx <= HI)
    I = idx[sel]
    T = tb[sel]

    eq_mix = sum(legs[c] for c in LEG) / 3.0
    r_eq, _, _ = Q54.path(eq_mix[sel], T, np.ones(sel.sum()), "fixed")
    base = metrics(r_eq)

    res = {"window": [str(I[0].date()), str(I[-1].date())], "days": int(len(I)),
           "thr": THR, "alpha": ALPHA, "chr": CHR,
           "base": {"cagr": round(base[0], 2), "mdd": round(base[1], 2)},
           "weights_mean": {}, "bands": {}}

    specs = {"ivw36": (36, 24, None), "ivw12": (12, 12, None), "ivw36cap": (36, 24, CAP)}
    for nm, (win, minp, cap) in specs.items():
        w = vol_weights(mr, win, minp, cap)
        res["weights_mean"][nm] = {c: round(float(w[c].dropna().mean()), 3) for c in LEG}
        mix = apply_daily(w, per, legs)
        r, _, _ = Q54.path(mix[sel], T, np.ones(sel.sum()), "fixed")

        m = metrics(r)
        f = m[1] - base[1]
        h1 = slice_metrics(r, I, *H1)
        h2 = slice_metrics(r, I, *H2)
        b1 = slice_metrics(r_eq, I, *H1)
        b2 = slice_metrics(r_eq, I, *H2)
        f1, f2 = h1[1] - b1[1], h2[1] - b2[1]
        p_zero = boot_f(r, r_eq, I)
        res["bands"][nm] = {
            "cagr": round(m[0], 2), "mdd": round(m[1], 2),
            "f": round(f, 2), "dcagr": round(m[0] - base[0], 2),
            "p_f_le0": round(p_zero, 3),
            "h1_f": round(f1, 2), "h2_f": round(f2, 2),
            "half_same_sign": bool(f1 * f2 > 0),
            "pass": bool(f > THR and p_zero < ALPHA and (m[0] - base[0]) > CHR and f1 * f2 > 0),
        }

    passed = [k for k, v in res["bands"].items() if v["pass"]]
    res["verdict"] = ("채택 " + ",".join(passed)) if passed else "기각"

    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print("창", res["window"][0], "~", res["window"][1], res["days"], "행")
    print("등가중 기준 %.2f / %.2f" % (base[0], base[1]))
    for nm in specs:
        v = res["bands"][nm]
        wm = res["weights_mean"][nm]
        print("%-9s 평균무게 C0 %.2f G %.2f T %.2f  CAGR %6.2f  MDD %7.2f  f %+5.2f  "
              "dCAGR %+5.2f  p %.3f  반쪽 %+5.2f·%+5.2f %s  %s"
              % (nm, wm["C0"], wm["G"], wm["T"], v["cagr"], v["mdd"], v["f"], v["dcagr"],
                 v["p_f_le0"], v["h1_f"], v["h2_f"], v["half_same_sign"],
                 "채택" if v["pass"] else "미달"))
    print("판정:", res["verdict"])
    return 0


def boot_f(a: np.ndarray, bser: np.ndarray, idx: pd.DatetimeIndex) -> float:
    """12개월 짝 블록 부트스트랩. p(f* <= 0)."""
    months = pd.PeriodIndex(idx, freq="M")
    order = np.unique(months)
    pos = {m: np.where(months == m)[0] for m in order}
    rng = np.random.default_rng(SEED)
    n = len(order)
    nb = int(np.ceil(n / BLOCK))
    fs = np.empty(NBOOT)
    for i in range(NBOOT):
        starts = rng.integers(0, max(n - BLOCK + 1, 1), size=nb)
        take = np.concatenate([order[s:s + BLOCK] for s in starts])
        rows = np.concatenate([pos[m] for m in take])
        fs[i] = metrics(a[rows])[1] - metrics(bser[rows])[1]
    return float((fs <= 0).mean())


if __name__ == "__main__":
    raise SystemExit(main())
