#!/usr/bin/env python3
"""q060 — EY 1.5배 분기는 낙폭을 1.0%p 이상 얕게 만드는가.

사전등록: projects/quant/prereg.md §q060_ey_branch (d19dea2).

f = MDD(변형) − MDD(현행 C0). 변형 셋: EY 끔(추세 상태로 복귀), EY 1.25, EY 1.75.
창 2004-01-02~2026-11-30, 배율 1.0, 결정일 종가(MOC), 편도 5bp.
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

LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
THR = 1.0
ALPHA = 0.10
NBOOT, BLOCK = 2000, 12
SEED = 20261203

os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["C0_EXE_LAG"] = "0"
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402
import c0_books as Q6B  # noqa: E402


def metrics(r: np.ndarray) -> tuple[float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd


def slice_r(r: np.ndarray, idx: pd.DatetimeIndex, lo: str, hi: str) -> np.ndarray:
    sel = (idx >= lo) & (idx <= hi)
    return r[sel]


def mdd_of(r: np.ndarray) -> float:
    eq = np.cumprod(1.0 + r)
    return float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0


def block_index(idx: pd.DatetimeIndex) -> list[np.ndarray]:
    """12개월 블록. 창 안의 월 목록을 겹치지 않게 자른다(마지막 블록은 짧을 수 있다)."""
    per = pd.PeriodIndex(idx, freq="M")
    uniq = list(dict.fromkeys(per))
    out = []
    for i in range(0, len(uniq), BLOCK):
        block = set(uniq[i:i + BLOCK])
        out.append(np.where(per.isin(list(block)))[0])
    return out


def boot_f(cand: np.ndarray, base: np.ndarray, blocks: list[np.ndarray], rng) -> tuple[float, float]:
    """p(f* >= 0), p(f* <= 0). 짝을 맞춰 같은 블록을 두 곡선에서 함께 뽑는다."""
    nb = len(blocks)
    ge, le = 0, 0
    for _ in range(NBOOT):
        pick = rng.integers(0, nb, nb)
        ii = np.concatenate([blocks[j] for j in pick])
        f = mdd_of(cand[ii]) - mdd_of(base[ii])
        ge += f >= 0
        le += f <= 0
    return ge / NBOOT, le / NBOOT


def main() -> int:
    b = Q6B.monthly_books(0)
    T, m = b["T"], b["m"]
    up = A.sma_state(m["spx_price"].astype(float), 12)          # index = 월 라벨
    up_v = up.reindex(T.index).to_numpy(float)

    D = pd.DatetimeIndex(T["D"])
    base = pd.DataFrame({"SPX": T["S"].to_numpy(float), "B10": T["B"].to_numpy(float)}, index=D)
    trend = pd.DataFrame({"SPX": up_v, "B10": 1.0 - up_v}, index=D)
    df = pd.concat([base.add_prefix("b_"), trend.add_prefix("t_")], axis=1)
    df = df[~df.index.duplicated(keep="last")]
    base = df[["b_SPX", "b_B10"]].rename(columns={"b_SPX": "SPX", "b_B10": "B10"})
    trend = df[["t_SPX", "t_B10"]].rename(columns={"t_SPX": "SPX", "t_B10": "B10"})

    ey = (base["SPX"] - 1.5).abs() < 1e-12
    ey &= base["B10"].abs() < 1e-12
    if not ey.any():
        raise SystemExit("EY 분기 월이 없다")

    idx_all = A.R_SPX.index
    wmask = (idx_all >= LO) & (idx_all <= HI)
    per_dec = pd.PeriodIndex(base.index, freq="M")
    ey_in_win = ey[(per_dec >= pd.Period(LO[:7], "M")) & (per_dec <= pd.Period(HI[:7], "M"))]

    assets = Q6B.ASSETS[["SPX", "B10"]]

    def run(tgt: pd.DataFrame) -> np.ndarray:
        r = A.simulate(assets, tgt, fin_mode="tb")["r"]
        r.index = pd.DatetimeIndex(r.index)
        return r.reindex(idx_all[wmask]).fillna(0.0).to_numpy(float)

    idx = idx_all[wmask]
    r_base = run(base)

    variants = {"ey_off": trend.copy(), "ey_125": base.copy(), "ey_175": base.copy()}
    for name, tgt in variants.items():
        sel = ey.reindex(tgt.index).fillna(False).to_numpy(bool)
        if name == "ey_off":
            tgt.loc[sel, "SPX"] = trend.loc[sel, "SPX"].to_numpy(float)
            tgt.loc[sel, "B10"] = trend.loc[sel, "B10"].to_numpy(float)
        else:
            lv = 1.25 if name == "ey_125" else 1.75
            tgt.loc[sel, "SPX"] = lv
            tgt.loc[sel, "B10"] = 0.0

    base_m = metrics(r_base)
    blocks = block_index(idx)
    rng = np.random.default_rng(SEED)

    res = {
        "window": [str(idx[0].date()), str(idx[-1].date())],
        "days": int(len(idx)),
        "thr": THR, "alpha": ALPHA,
        "ey_months_window": int(ey_in_win.sum()),
        "ey_share": round(float(ey_in_win.mean()), 3),
        "base": {"cagr": round(base_m[0], 2), "mdd": round(base_m[1], 2)},
        "bands": {},
    }

    for name, tgt in variants.items():
        r = run(tgt)
        mm = metrics(r)
        f = mm[1] - base_m[1]
        b1 = slice_r(r, idx, *H1), slice_r(r_base, idx, *H1)
        b2 = slice_r(r, idx, *H2), slice_r(r_base, idx, *H2)
        f1 = mdd_of(b1[0]) - mdd_of(b1[1])
        f2 = mdd_of(b2[0]) - mdd_of(b2[1])
        p_ge, p_le = boot_f(r, r_base, blocks, rng)
        keep = bool(f <= -THR and p_ge < ALPHA and f1 * f2 > 0)
        drop = bool(f >= THR and p_le < ALPHA and f1 * f2 > 0)
        res["bands"][name] = {
            "cagr": round(mm[0], 2), "mdd": round(mm[1], 2),
            "f": round(f, 2), "dcagr": round(mm[0] - base_m[0], 2),
            "p_f_ge0": round(p_ge, 3), "p_f_le0": round(p_le, 3),
            "h1_f": round(f1, 2), "h2_f": round(f2, 2),
            "half_same_sign": bool(f1 * f2 > 0),
            "keep": keep, "drop": drop,
        }

    prim = res["bands"]["ey_off"]
    if prim["keep"]:
        verdict = "유지"
    elif prim["drop"]:
        verdict = "제거 검토"
    elif prim["f"] < 0 and prim["p_f_ge0"] < ALPHA and prim["half_same_sign"]:
        verdict = "약한 유지"
    else:
        verdict = "측정만"
    res["verdict"] = verdict

    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
