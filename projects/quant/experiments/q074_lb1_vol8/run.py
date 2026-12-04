#!/usr/bin/env python3
"""q074 — LB1의 T 노출을 변동성 목표 8%로 올리고 배율을 낮추면 CAGR이 남는가.

사전등록: projects/quant/prereg.md §q074_lb1_vol8.

f = CAGR(L*) − CAGR(LB1 기준). L* 은 MDD 가 기준선 MDD 에 가장 가까운 배율(1.20~2.30, 0.02).
창 2004-01-02~2026-11-30, 결정일 종가, 비용 0.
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
LEV_BASE = 2.086
SPREAD = 0.020
LGRID = np.round(np.arange(1.20, 2.3001, 0.02), 4)
THR = 0.50
THR_OOS = 0.30
ALPHA = 0.10
NBOOT, BLOCK = 2000, 12
SEED = 20261205
VCAP = 3.0
VTGT = 0.08

os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["C0_EXE_LAG"] = "0"
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def metrics(r: np.ndarray) -> tuple[float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd


def lever(mix: np.ndarray, tb: np.ndarray, L: float) -> np.ndarray:
    return L * mix - (L - 1.0) * (tb + SPREAD / 252.0)


def boot_f(a: np.ndarray, bser: np.ndarray, idx: pd.DatetimeIndex) -> float:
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
        fs[i] = metrics(a[rows])[0] - metrics(bser[rows])[0]
    return float((fs <= 0).mean())


def pick_L(mix: np.ndarray, tb: np.ndarray, target: float) -> tuple[float, tuple[float, float]]:
    best = None
    for L in LGRID:
        m = metrics(lever(mix, tb, float(L)))
        gap = abs(m[1] - target)
        if best is None or gap < best[0] - 1e-12:
            best = (gap, float(L), m)
    return best[1], best[2]


def main() -> int:
    A.COST_BPS = 0.0
    Q54 = load(REPO / "projects/quant/experiments/q054_daily_brake/run.py", "q54")
    Q51 = load(REPO / "projects/quant/experiments/q051_turnover_cost/run.py", "q51")

    tb_m = S.tb_month()
    D = Q54.daily_assets(tb_m)
    idx = pd.DatetimeIndex(D["tb"].index)
    tb = D["tb"].reindex(idx).fillna(0.0)
    C0 = D["C0"].reindex(idx).ffill().fillna(0.0)
    T = D["T"].reindex(idx).ffill().fillna(0.0)
    tex = T - tb

    per = pd.PeriodIndex(idx, freq="M")
    tex_m = tex.groupby(per).apply(lambda x: (1.0 + x).prod() - 1.0)
    vol36 = tex_m.rolling(36, min_periods=24).std() * np.sqrt(12.0)
    k = (VTGT / vol36).clip(upper=VCAP)
    k.index = pd.PeriodIndex(k.index, freq="M")
    kd = k.shift(1).reindex(per).ffill().fillna(1.0).to_numpy(float)

    sel = (idx >= LO) & (idx <= HI)
    I = idx[sel]
    Tb = tb[sel].to_numpy(float)
    tbv = tb.to_numpy(float)

    # 기준 LB1
    mix_base = ((C0.to_numpy(float) + T.to_numpy(float)) / 2.0)[sel]
    r_base = lever(mix_base, Tb, LEV_BASE)
    base = metrics(r_base)

    # 후보: T′ = tb + k x 초과수익
    tprime = tbv + kd * tex.to_numpy(float)
    mix_c = ((C0.to_numpy(float) + tprime) / 2.0)[sel]
    L, m = pick_L(mix_c, Tb, base[1])
    r_c = lever(mix_c, Tb, L)

    f = m[0] - base[0]
    m1 = (I >= H1[0]) & (I <= H1[1])
    m2 = (I >= H2[0]) & (I <= H2[1])
    f1 = metrics(r_c[m1])[0] - metrics(r_base[m1])[0]
    f2 = metrics(r_c[m2])[0] - metrics(r_base[m2])[0]

    # 이월 칸: 앞 절반에서 L 을 고르고 뒤 절반에 그대로 쓴다
    La, ma = pick_L(mix_c[m1], Tb[m1], metrics(r_base[m1])[1])
    r_oos = lever(mix_c[m2], Tb[m2], La)
    f_oos = metrics(r_oos)[0] - metrics(r_base[m2])[0]

    p = boot_f(r_c, r_base, I)
    ok = bool(f > THR and p < ALPHA and f1 * f2 > 0 and f_oos > THR_OOS)

    res = {"window": [str(I[0].date()), str(I[-1].date())], "days": int(len(I)),
           "thr": THR, "thr_oos": THR_OOS, "alpha": ALPHA,
           "base": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "lev": LEV_BASE},
           "cand": {"L_star": round(L, 2), "cagr": round(m[0], 2), "mdd": round(m[1], 2),
                    "calmar": round(m[0] / abs(m[1]), 3),
                    "f": round(f, 2), "p_f_le0": round(p, 3),
                    "h1_f": round(f1, 2), "h2_f": round(f2, 2),
                    "half_same_sign": bool(f1 * f2 > 0),
                    "carry": {"L_selected": round(La, 2), "f_oos": round(f_oos, 2)},
                    "pass": ok},
           "verdict": "채택" if ok else "기각",
           "base_calmar": round(base[0] / abs(base[1]), 3)}
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

    print("창 %s ~ %s, %d행" % (res["window"][0], res["window"][1], res["days"]))
    print("기준 LB1 %.2f / %.2f (Calmar %.3f, L %.3f)"
          % (base[0], base[1], res["base_calmar"], LEV_BASE))
    print("후보  L* %.2f  CAGR %.2f  MDD %.2f  Calmar %.3f  f %+.2f  p %.3f  반쪽 %+.2f·%+.2f"
          % (L, m[0], m[1], m[0] / abs(m[1]), f, p, f1, f2))
    print("이월  앞에서 고른 L* %.2f 로 뒤 절반 f %+.2f" % (La, f_oos))
    print("판정:", res["verdict"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
