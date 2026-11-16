"""q012 — C0 변동성 스케일링.

사전등록: projects/quant/prereg.md §q012_vol_scaling (커밋 e937c2a).
실행: /home/rakazo/venv/bin/python run.py

책: C0(기준), VOL(W,T). σ는 C0 일별 수익의 트레일링 W거래일 표준편차,
σ*는 결정일까지 σ의 확장창 중앙값, m = clip(T*σ*/σ, 0.5, 1.5).
여섯 칸(창 20·60·120 × T 1.0·0.8) 전부에서 네 조건을 만족해야 통과.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from math import erf, sqrt
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "projects/quant/code"))

import c0_books as BOOKS  # noqa: E402

Q8 = REPO / "projects/quant/experiments/q008_asof_splice_repair"
spec = importlib.util.spec_from_file_location("q8run", Q8 / "run.py")
Q8R = importlib.util.module_from_spec(spec)
sys.modules["q8run"] = Q8R
spec.loader.exec_module(Q8R)  # type: ignore[union-attr]

A = Q8R.A
KS = A.KS
HOLD = ("1990-01-02", "2026-08-31")
SPLIT = (("1990-01-02", "2008-12-31"), ("2009-01-01", "2026-08-31"))
SEED = 20261116
BASE_COST = A.COST_BPS
WINDOWS = (20, 60, 120)
TARGETS = (1.0, 0.8)


# ---------------------------------------------------------------- 지표
def metrics(r: pd.Series, lo: str = HOLD[0], hi: str = HOLD[1]) -> dict:
    x = r[(r.index >= lo) & (r.index <= hi)].fillna(0.0)
    if len(x) < 2:
        return {}
    eq = (1.0 + x).cumprod()
    yrs = (x.index[-1] - x.index[0]).days / 365.25
    cagr = float(eq.iloc[-1] ** (1.0 / yrs) - 1.0)
    mdd = float((eq / eq.cummax() - 1.0).min())
    mr = (1.0 + x).resample("ME").prod() - 1.0
    tbm = A.R_TB[(A.R_TB.index >= lo) & (A.R_TB.index <= hi)].resample("ME").sum()
    ex = (mr - tbm.reindex(mr.index).fillna(0.0)).dropna()
    sharpe = float(ex.mean() / ex.std() * np.sqrt(12))
    return {"cagr": round(cagr * 100, 2), "mdd": round(mdd * 100, 2), "sharpe": round(sharpe, 3),
            "n_days": int(len(x)), "start": str(x.index[0].date()), "end": str(x.index[-1].date())}


def cagr_arr(r: np.ndarray) -> float:
    eq = np.cumprod(1.0 + r)
    return float(eq[-1] ** (252.0 / len(r)) - 1.0) if eq[-1] > 0 else np.nan


def mdd_arr(r: np.ndarray) -> float:
    eq = np.cumprod(1.0 + r)
    return float((eq / np.maximum.accumulate(eq) - 1.0).min())


def calmar_arr(r: np.ndarray) -> float:
    m = mdd_arr(r)
    return cagr_arr(r) / abs(m) if m < 0 else np.nan


def avg_series(d: dict) -> pd.Series:
    return pd.concat([d[k] for k in KS], axis=1).mean(axis=1)


# ---------------------------------------------------------------- 스케일
def scale_weights(w: pd.DataFrame, r_c0: pd.Series, W: int, T: float,
                  cap: float = 1.5, floor: float = 0.5) -> tuple[pd.DataFrame, np.ndarray, int]:
    sig = r_c0.rolling(W, min_periods=W).std()
    sD = sig.reindex(w.index).to_numpy(dtype=float)
    m = np.ones(len(w))
    for i in range(len(w)):
        s = sD[i]
        if not np.isfinite(s) or s <= 0:
            continue
        hist = sD[: i + 1]
        hist = hist[np.isfinite(hist)]
        med = float(np.median(hist))
        m[i] = float(np.clip(T * med / s, floor, cap))
    w2 = w.mul(m, axis=0)
    # 상한: 사전등록 §3 min(상한)=2.0. 행 gross가 2.0을 넘으면 그 행만 비례로 줄인다.
    g = w2.sum(axis=1).to_numpy(dtype=float)
    over = np.where(g > 2.0 + 1e-12)[0]
    for i in over:
        w2.iloc[i] = w2.iloc[i] * (2.0 / g[i])
    return w2, m, int(len(over))


def boot_p(x: np.ndarray, y: np.ndarray, L: int, B: int, seed: int) -> dict:
    """이동 블록 부트스트랩. 두 책에 같은 블록 인덱스. p(ΔCalmar ≤ 0)."""
    n = len(x)
    nb = int(np.ceil(n / L))
    rng = np.random.default_rng(seed)
    off = np.arange(L)
    d = np.empty(B)
    for b in range(B):
        st = rng.integers(0, n, nb)
        idx = ((st[:, None] + off[None, :]) % n).ravel()[:n]
        cs, cb = calmar_arr(x[idx]), calmar_arr(y[idx])
        d[b] = cs - cb
    return {"p": float(np.mean(d <= 0)), "mean": float(np.mean(d)),
            "lo": float(np.percentile(d, 5)), "hi": float(np.percentile(d, 95))}


def main() -> int:
    out = {"prereg": "e937c2a", "hold": HOLD, "seed": SEED, "end_label": "2026-08-31",
           "windows": list(WINDOWS), "targets": list(TARGETS),
           "def": "sigma=trailing W-day std of C0 daily ret; sigma*=expanding median of sigma at decision dates; "
                  "m=clip(T*sigma*/sigma,0.5,1.5) on C0 weight row; fin_mode=tb",
           "cells": {}}

    # ---- 오프셋별 C0
    cache = {}
    per_k = {"c0": {}, "b0": {}, "b1": {}}
    for k in KS:
        b = BOOKS.monthly_books(k)
        D = pd.DatetimeIndex(b["C0"].index)
        s0 = A.simulate(BOOKS.ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")
        per_k["c0"][k] = s0["r"]
        b0 = pd.DataFrame({"SPX": 1.0}, index=D)
        b1 = pd.DataFrame({"SPX": 0.6, "B10": 0.4}, index=D)
        per_k["b0"][k] = A.simulate(BOOKS.ASSETS[["SPX"]], b0)["r"]
        per_k["b1"][k] = A.simulate(BOOKS.ASSETS[["SPX", "B10"]], b1)["r"]
        cache[k] = {"w": b["C0"], "r": s0["r"], "D": D}

    base_r = avg_series(per_k["c0"])
    base = metrics(base_r)
    out["base"] = {"C0": base,
                   "B0": metrics(avg_series(per_k["b0"])),
                   "B1": metrics(avg_series(per_k["b1"]))}
    x0 = base_r[(base_r.index >= HOLD[0]) & (base_r.index <= HOLD[1])].fillna(0.0).to_numpy()

    def run_cell(W: int, T: float, cap: float = 1.5) -> dict:
        pk, ms, turn = {}, [], []
        for k in KS:
            c = cache[k]
            w2, m, _ = scale_weights(c["w"], c["r"], W, T, cap)
            sim = A.simulate(BOOKS.ASSETS[["SPX", "B10"]], w2, fin_mode="tb")
            pk[k] = sim["r"]
            ms.append(m)
            turn.append(float(sim["turn"].loc[HOLD[0]:HOLD[1]].sum()))
        mm = metrics(avg_series(pk))
        m_all = np.concatenate(ms)
        mm["d_cagr"] = round(mm["cagr"] - base["cagr"], 2)
        mm["d_mdd"] = round(mm["mdd"] - base["mdd"], 2)
        mm["d_sharpe"] = round(mm["sharpe"] - base["sharpe"], 3)
        mm["m_below1_months"] = int(np.sum(m_all < 1.0 - 1e-9))
        mm["m_above1_months"] = int(np.sum(m_all > 1.0 + 1e-9))
        mm["m_months_total"] = int(len(m_all))
        mm["m_mean"] = round(float(np.mean(m_all)), 3)
        mm["turn_avg"] = round(float(np.mean(turn)), 3)
        ser = avg_series(pk)
        xv = ser[(ser.index >= HOLD[0]) & (ser.index <= HOLD[1])].fillna(0.0).to_numpy()
        # 반쪽 분할
        hs = {}
        for lo, hi in SPLIT:
            a = ser[(ser.index >= lo) & (ser.index <= hi)].fillna(0.0).to_numpy()
            b0 = base_r[(base_r.index >= lo) & (base_r.index <= hi)].fillna(0.0).to_numpy()
            hs[f"{lo}~{hi}"] = {"calmar": round(calmar_arr(a), 3), "calmar_c0": round(calmar_arr(b0), 3),
                                "d_calmar": round(calmar_arr(a) - calmar_arr(b0), 3)}
        mm["halves"] = hs
        return {"metrics": mm, "x": xv, "ser": ser}

    # ---- 여섯 칸
    for W in WINDOWS:
        for T in TARGETS:
            tag = f"W{W}_T{T}"
            cell = run_cell(W, T)
            bt = boot_p(cell["x"], x0, 252, 2000, SEED)
            m = cell["metrics"]
            half_ok = all(v["d_calmar"] > 0 for v in m["halves"].values())
            cond = {
                "d_mdd_ok": bool(m["d_mdd"] <= -2.0),
                "d_cagr_ok": bool(m["d_cagr"] >= -0.30),
                "p_ok": bool(bt["p"] < 0.10),
                "half_ok": bool(half_ok),
            }
            m["boot"] = bt
            m["cond"] = cond
            m["pass"] = bool(all(cond.values()))
            out["cells"][tag] = m
            print(tag, json.dumps({k: m[k] for k in ("cagr", "mdd", "sharpe", "d_cagr", "d_mdd",
                                                     "d_sharpe", "m_below1_months", "m_mean",
                                                     "boot", "cond", "pass")}, ensure_ascii=False))

    verdict = "pass" if all(v["pass"] for v in out["cells"].values()) else "unproven"
    out["verdict"] = verdict
    out["n_tests"] = len(out["cells"])

    # ---- 강건성 (판정 미사용)
    rob = {"boot_L": {}, "cost": {}, "cap": {}}
    # 시리즈 캐시를 다시 만들어 재사용
    series_cache = {}
    for W in WINDOWS:
        for T in TARGETS:
            tag = f"W{W}_T{T}"
            pk = {}
            for k in KS:
                c = cache[k]
                w2, _, _ = scale_weights(c["w"], c["r"], W, T)
                pk[k] = A.simulate(BOOKS.ASSETS[["SPX", "B10"]], w2, fin_mode="tb")["r"]
            s = avg_series(pk)
            series_cache[tag] = (s, s[(s.index >= HOLD[0]) & (s.index <= HOLD[1])].fillna(0.0).to_numpy())
    for L in (21, 63, 126):
        rob["boot_L"][str(L)] = {}
        for tag, (s, xv) in series_cache.items():
            r = boot_p(xv, x0, L, 2000, SEED)
            rob["boot_L"][str(L)][tag] = {"p": r["p"], "mean": r["mean"]}

    for cbp in (10.0, 20.0):
        A.COST_BPS = cbp
        rob["cost"][str(cbp)] = {}
        for W in WINDOWS:
            for T in TARGETS:
                cell = run_cell(W, T)
                rob["cost"][str(cbp)][f"W{W}_T{T}"] = {
                    "cagr": cell["metrics"]["cagr"], "mdd": cell["metrics"]["mdd"],
                    "d_cagr": cell["metrics"]["d_cagr"], "d_mdd": cell["metrics"]["d_mdd"]}
        A.COST_BPS = BASE_COST

    for cap in (1.0, 1.25):
        rob["cap"][str(cap)] = {}
        for W in WINDOWS:
            for T in TARGETS:
                cell = run_cell(W, T, cap=cap)
                rob["cap"][str(cap)][f"W{W}_T{T}"] = {
                    "cagr": cell["metrics"]["cagr"], "mdd": cell["metrics"]["mdd"],
                    "d_cagr": cell["metrics"]["d_cagr"], "d_mdd": cell["metrics"]["d_mdd"],
                    "m_mean": cell["metrics"]["m_mean"]}
    out["robust"] = rob

    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("verdict", verdict, "n", out["n_tests"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
