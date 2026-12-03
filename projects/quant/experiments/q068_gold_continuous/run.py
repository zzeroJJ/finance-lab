#!/usr/bin/env python3
"""q068 — 금 다리를 연속 노출로 바꾸면 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q068_gold_continuous (9dbe66f).

f = Calmar(G변형) − Calmar(G0). G1 변동성목표 10%(상한 2), G2 3개월 평균, G3 히스테리시스.
창 2004-01-02~2026-11-30, 배율 1.0, 결정일 종가, 비용 0.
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

LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
THR = 0.02
ALPHA = 0.10
NBOOT, BLOCK = 2000, 12
SEED = 20261204

os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["C0_EXE_LAG"] = "0"
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402


def met(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def main() -> int:
    A.COST_BPS = 0.0
    tb_d = pd.DatetimeIndex(A.R_TB.index)
    tb = A.R_TB.copy()
    tb.index = tb_d
    gold = A.gold_d.copy()
    gold.index = pd.DatetimeIndex(gold.index)
    gret = gold.pct_change().reindex(tb_d).fillna(0.0)

    gp = S.month_px(gold)
    tb_m = S.tb_month()
    ex12 = gp / gp.shift(12) - (1.0 + tb_m).cumprod() / (1.0 + tb_m).cumprod().shift(12)
    vol36 = gp.pct_change().rolling(36, min_periods=24).std() * np.sqrt(12.0)
    on = (ex12 > 0).astype(float).where(ex12.notna()).fillna(0.0)

    W = {"G0": on}
    W["G1"] = (on * (0.10 / vol36).clip(upper=2.0)).fillna(0.0)
    W["G2"] = on.rolling(3, min_periods=1).mean()
    # 히스테리시스: 초과수익 > 0 진입, -0.05 아래로 내려가야 청산
    state = []
    cur = 0.0
    for v in ex12.fillna(0.0).to_numpy(float):
        if cur == 0.0 and v > 0:
            cur = 1.0
        elif cur > 0.0 and v < -0.05:
            cur = 0.0
        state.append(cur)
    W["G3"] = pd.Series(state, index=ex12.index)

    per = pd.PeriodIndex(tb_d, freq="M")
    sel = (tb_d >= LO) & (tb_d <= HI)
    I = tb_d[sel]
    tb_v = tb.reindex(tb_d).fillna(0.0).to_numpy(float)[sel]
    gr = gret.to_numpy(float)[sel]

    legs = {}
    for nm, w in W.items():
        wm = w.shift(1).fillna(0.0)
        wm.index = pd.PeriodIndex(wm.index, freq="M")
        wd = wm.reindex(per).ffill().fillna(0.0).to_numpy(float)[sel]
        legs[nm] = tb_v + wd * (gr - tb_v)

    base = met(legs["G0"])
    res = {"window": [str(I[0].date()), str(I[-1].date())], "days": int(len(I)),
           "thr": THR, "alpha": ALPHA,
           "base": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3)},
           "bands": {}}

    m1 = (I >= H1[0]) & (I <= H1[1])
    m2 = (I >= H2[0]) & (I <= H2[1])
    for nm in ("G1", "G2", "G3"):
        r = legs[nm]
        m = met(r)
        f = m[2] - base[2]
        a = met(r[m1]); b = met(r[m2])
        f1, f2 = a[2] - met(legs["G0"][m1])[2], b[2] - met(legs["G0"][m2])[2]
        p0 = boot_f(r, legs["G0"], I)
        res["bands"][nm] = {
            "cagr": round(m[0], 2), "mdd": round(m[1], 2), "calmar": round(m[2], 3),
            "f": round(f, 4), "p_f_le0": round(p0, 3),
            "h1_f": round(f1, 4), "h2_f": round(f2, 4),
            "half_same_sign": bool(f1 * f2 > 0),
            "exposure_mean": round(float(np.mean(legs[nm] != tb_v)), 3),
            "pass": bool(f > THR and p0 < ALPHA and f1 * f2 > 0),
        }

    ok = [k for k, v in res["bands"].items() if v["pass"]]
    res["verdict"] = ("채택 " + ",".join(sorted(ok, key=lambda k: -res["bands"][k]["f"]))) if ok else "기각"
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

    print("창", res["window"][0], "~", res["window"][1], res["days"], "행")
    print("G0 기준 %.2f / %.2f  Calmar %.3f" % (base[0], base[1], base[2]))
    for nm in ("G1", "G2", "G3"):
        v = res["bands"][nm]
        print("%-3s CAGR %6.2f  MDD %7.2f  Calmar %.3f  f %+0.4f  p %.3f  반쪽 %+0.3f·%+0.3f %s  %s"
              % (nm, v["cagr"], v["mdd"], v["calmar"], v["f"], v["p_f_le0"],
                 v["h1_f"], v["h2_f"], v["half_same_sign"], "채택" if v["pass"] else "미달"))
    print("판정:", res["verdict"])
    return 0


def boot_f(a: np.ndarray, bser: np.ndarray, idx: pd.DatetimeIndex) -> float:
    months = pd.PeriodIndex(idx, freq="M")
    order = np.unique(months)
    pos = {m: np.where(months == m)[0] for m in order}
    rng = np.random.default_rng(SEED)
    n = len(order)
    nb = int(np.ceil(n / BLOCK))
    fs = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, max(n - BLOCK + 1, 1), size=nb)
        take = np.concatenate([order[s:s + BLOCK] for s in st])
        rows = np.concatenate([pos[m] for m in take])
        fs[i] = met(a[rows])[2] - met(bser[rows])[2]
    return float((fs <= 0).mean())


if __name__ == "__main__":
    raise SystemExit(main())
