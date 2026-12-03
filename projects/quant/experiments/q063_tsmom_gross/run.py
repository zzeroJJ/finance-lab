#!/usr/bin/env python3
"""q063 — T 다리 총노출을 1.0으로 올리면 EQ3T가 좋아지는가.

사전등록: projects/quant/prereg.md §q063_tsmom_gross (a9a62ec).

f = CAGR(EQ3T′) − CAGR(EQ3T). T 다리 수익을 k 배로: r_T' = tb + k·(r_T − tb).
판정 f > +1.0%p, p(f*<=0) < 0.10, ΔMDD >= -2.0%p, 반쪽 부호 일치.
창 2004-01-02~2026-11-30, 배율 2.086, 결정일 종가, 비용 0.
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
MDDG = -2.0
ALPHA = 0.10
NBOOT, BLOCK = 2000, 12
SEED = 20261203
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


def main() -> int:
    A.COST_BPS = 0.0
    Q54 = load(REPO / "projects/quant/experiments/q054_daily_brake/run.py", "q54")
    Q51 = load(REPO / "projects/quant/experiments/q051_turnover_cost/run.py", "q51")

    tb_m = S.tb_month()
    D = Q54.daily_assets(tb_m)
    idx = pd.DatetimeIndex(D["tb"].index)
    tb = D["tb"].reindex(idx).fillna(0.0)
    C0 = D["C0"].reindex(idx).ffill().fillna(0.0)
    G = D["G"].reindex(idx).ffill().fillna(0.0)
    T = D["T"].reindex(idx).ffill().fillna(0.0)
    tex = (T - tb)                                     # T 다리의 초과수익

    per = pd.PeriodIndex(idx, freq="M")
    W, _, _ = Q51.tsmom_weights(tb_m)
    gross = W.sum(axis=1)
    gross.index = pd.PeriodIndex(gross.index, freq="M")
    tex_m = tex.groupby(per).apply(lambda x: (1.0 + x).prod() - 1.0)

    sel = (idx >= LO) & (idx <= HI)
    I = idx[sel]
    Tb = tb[sel].to_numpy(float)

    def book(k_daily: np.ndarray) -> np.ndarray:
        tprime = tb.to_numpy(float) + k_daily * tex.to_numpy(float)
        mix = (C0.to_numpy(float) + G.to_numpy(float) + tprime) / 3.0
        r, _, _ = Q54.path(mix[sel], Tb, np.ones(sel.sum()), "fixed")
        return r

    base_r = book(np.ones(len(idx)))
    base = metrics(base_r)

    def k_from_series(s_m: pd.Series) -> np.ndarray:
        """월별 k 를 다음 달 일별로 편다."""
        s_m = s_m.copy()
        s_m.index = pd.PeriodIndex(s_m.index, freq="M")
        out = s_m.reindex(per).ffill().fillna(1.0).to_numpy(float)
        return out

    g_mean36 = gross.rolling(36, min_periods=24).mean()
    k_dyn = (1.0 / g_mean36).clip(upper=VCAP)
    vol36 = tex_m.rolling(36, min_periods=24).std() * np.sqrt(12.0)
    k_vol = (VTGT / vol36).clip(upper=VCAP)

    specs = {
        "k2": np.full(len(idx), 2.0),
        "kdyn": k_from_series(k_dyn),
        "kvol8": k_from_series(k_vol),
    }

    res = {"window": [str(I[0].date()), str(I[-1].date())], "days": int(len(I)),
           "thr": THR, "mdd_guard": MDDG, "alpha": ALPHA,
           "base": {"cagr": round(base[0], 2), "mdd": round(base[1], 2)},
           "k_mean": {}, "bands": {}}

    for nm, kd in specs.items():
        r = book(kd)
        m = metrics(r)
        f = m[0] - base[0]
        dmdd = m[1] - base[1]
        h1 = metrics(r[(I >= H1[0]) & (I <= H1[1])])
        h2 = metrics(r[(I >= H2[0]) & (I <= H2[1])])
        b1 = metrics(base_r[(I >= H1[0]) & (I <= H1[1])])
        b2 = metrics(base_r[(I >= H2[0]) & (I <= H2[1])])
        f1, f2 = h1[0] - b1[0], h2[0] - b2[0]
        p0 = boot_f(r, base_r, I)
        res["k_mean"][nm] = round(float(kd[sel].mean()), 3)
        res["bands"][nm] = {
            "cagr": round(m[0], 2), "mdd": round(m[1], 2),
            "f": round(f, 2), "dmdd": round(dmdd, 2), "p_f_le0": round(p0, 3),
            "h1_f": round(f1, 2), "h2_f": round(f2, 2),
            "half_same_sign": bool(f1 * f2 > 0),
            "pass": bool(f > THR and p0 < ALPHA and dmdd >= MDDG and f1 * f2 > 0),
        }

    passed = [k for k, v in res["bands"].items() if v["pass"]]
    res["verdict"] = ("채택 " + ",".join(passed)) if passed else "기각"
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

    print("창", res["window"][0], "~", res["window"][1], res["days"], "행")
    print("기준 EQ3T %.2f / %.2f" % (base[0], base[1]))
    for nm in specs:
        v = res["bands"][nm]
        print("%-6s k평균 %.2f  CAGR %6.2f  MDD %7.2f  f %+5.2f  dMDD %+5.2f  p %.3f  "
              "반쪽 %+5.2f·%+5.2f %s  %s"
              % (nm, res["k_mean"][nm], v["cagr"], v["mdd"], v["f"], v["dmdd"], v["p_f_le0"],
                 v["h1_f"], v["h2_f"], v["half_same_sign"], "채택" if v["pass"] else "미달"))
    print("판정:", res["verdict"])
    return 0


def boot_f(a: np.ndarray, bser: np.ndarray, idx: pd.DatetimeIndex) -> float:
    """12개월 짝 블록 부트스트랩. p(f* <= 0), f = CAGR 차."""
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


if __name__ == "__main__":
    raise SystemExit(main())
