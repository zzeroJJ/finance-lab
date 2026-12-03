#!/usr/bin/env python3
"""q067 — 같은 낙폭으로 배율을 맞추면 T 비중 큰 조합이 이기는가.

사전등록: projects/quant/prereg.md §q067_mix_riskmatched (9d0c8fd).

비중 5% 격자 231개 × 배율 1.00~3.20. 전체 창 MDD 를 −28.64 에 맞춘 L* 에서 CAGR 을 견준다.
판정: f > +0.50%p 이고 반쪽 두 창도 기준선보다 높은 조합이 12개 이상.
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
STEP = 0.05
LGRID = np.round(np.arange(1.00, 3.2001, 0.02), 4)
THR = 0.50
MINN = 12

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


def met(r: np.ndarray) -> tuple[float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    return (float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0,
            float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0)


def main() -> int:
    A.COST_BPS = 0.0
    Q54 = load(REPO / "projects/quant/experiments/q054_daily_brake/run.py", "q54")
    D = Q54.daily_assets(S.tb_month())
    idx = pd.DatetimeIndex(D["tb"].index)
    tb = D["tb"].reindex(idx).fillna(0.0)
    C0 = D["C0"].reindex(idx).ffill().fillna(0.0).to_numpy(float)
    G = D["G"].reindex(idx).ffill().fillna(0.0).to_numpy(float)
    T = D["T"].reindex(idx).ffill().fillna(0.0).to_numpy(float)

    sel = (idx >= LO) & (idx <= HI)
    I = idx[sel]
    Tb = tb[sel].to_numpy(float)
    c0, g, t = C0[sel], G[sel], T[sel]
    m1 = (I >= H1[0]) & (I <= H1[1])
    m2 = (I >= H2[0]) & (I <= H2[1])

    eq3t = LEV_BASE * (c0 + g + t) / 3.0 - (LEV_BASE - 1.0) * (Tb + SPREAD / 252.0)
    base = met(eq3t)
    b1 = met(eq3t[m1])
    b2 = met(eq3t[m2])
    target = base[1]

    rows = []
    steps = np.round(np.arange(0.0, 1.0001, STEP), 2)
    for w0 in steps:
        for w1 in steps:
            w2 = round(1.0 - w0 - w1, 2)
            if w2 < -1e-9 or w2 > 1.0:
                continue
            w2 = max(w2, 0.0)
            mix = w0 * c0 + w1 * g + w2 * t
            best = None
            for L in LGRID:
                L = float(L)
                r = L * mix - (L - 1.0) * (Tb + SPREAD / 252.0)
                m = met(r)
                gap = abs(m[1] - target)
                if best is None or gap < best[0] - 1e-12:
                    best = (gap, L, m, r)
            _, L, m, r = best
            f = m[0] - base[0]
            a = met(r[m1])
            bb = met(r[m2])
            rows.append({"w": [round(w0, 2), round(w1, 2), round(w2, 2)], "L": round(L, 2),
                         "cagr": round(m[0], 2), "mdd": round(m[1], 2), "f": round(f, 2),
                         "h1_f": round(a[0] - b1[0], 2), "h2_f": round(bb[0] - b2[0], 2),
                         "pass": bool(f > THR and a[0] > b1[0] and bb[0] > b2[0]),
                         "lev_ok": bool(L <= LEV_BASE + 1e-9)})

    rows.sort(key=lambda d: -d["f"])
    npass = sum(1 for d in rows if d["pass"])
    npass_lev = sum(1 for d in rows if d["pass"] and d["lev_ok"])
    if npass >= MINN and npass_lev >= MINN:
        verdict = "우월 조합 있음"
    elif npass >= MINN:
        verdict = "우연 범위(배율 2.086 밖)"
    elif npass > 0:
        verdict = "우연 범위"
    else:
        verdict = "없음"

    res = {"window": [str(I[0].date()), str(I[-1].date())], "days": int(len(I)),
           "thr": THR, "min_n": MINN, "mdd_target": round(target, 2),
           "base": {"cagr": round(base[0], 2), "mdd": round(base[1], 2),
                    "h1": round(b1[0], 2), "h2": round(b2[0], 2)},
           "n_pass": npass, "n_pass_lev": npass_lev, "verdict": verdict,
           "top": rows[:15], "grid": rows}
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

    print("창", res["window"][0], "~", res["window"][1], res["days"], "행, 조합", len(rows))
    print("기준 EQ3T %6.2f / %7.2f   앞 %6.2f  뒤 %6.2f   목표 MDD %.2f"
          % (base[0], base[1], b1[0], b2[0], target))
    print("통과", npass, "개 (배율 2.086 이내", npass_lev, "개)")
    for d in rows[:10]:
        print("  w C0 %.2f G %.2f T %.2f  L* %.2f  CAGR %6.2f  MDD %7.2f  f %+5.2f  반쪽 %+5.2f·%+5.2f  %s"
              % (d["w"][0], d["w"][1], d["w"][2], d["L"], d["cagr"], d["mdd"], d["f"],
                 d["h1_f"], d["h2_f"], "통과" if d["pass"] else ""))
    print("판정:", verdict)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
