"""q010 — R0468 초과수익의 에피소드 수에 맞춘 유의성(이동 블록 부트스트랩 + DSR).

사전등록 없는 점검(후보 B). 새 신호를 만들지 않는다. 이미 있는 책 두 개
(C0, CUT50 수리 후 q008 정의)의 일별 수익을 블록으로 다시 뽑아 ΔCAGR 분포를 낸다.

실행: /home/rakazo/venv/bin/python run.py
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
Q8 = HERE.parent / "q008_asof_splice_repair"

spec = importlib.util.spec_from_file_location("q8run", Q8 / "run.py")
Q8R = importlib.util.module_from_spec(spec)
sys.modules["q8run"] = Q8R
spec.loader.exec_module(Q8R)  # type: ignore[union-attr]

A = Q8R.A
Q6RUN = Q8R.Q6RUN
KS = A.KS
HOLD = Q8R.HOLD
BAD = Q8R.BAD
rng = np.random.default_rng(20261116)


def cagr_of(r: np.ndarray) -> float:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    return float(eq[-1] ** (1.0 / yrs) - 1.0) if eq[-1] > 0 else np.nan


def mdd_of(r: np.ndarray) -> float:
    eq = np.cumprod(1.0 + r)
    peak = np.maximum.accumulate(eq)
    return float((eq / peak - 1.0).min())


def sharpe_of(r: np.ndarray) -> float:
    s = r.std(ddof=1)
    return float(r.mean() / s * np.sqrt(252)) if s > 0 else np.nan


def main() -> int:
    # ---- 1. 책 두 개의 일별 수익(11 오프셋 평균) 재구성
    c0_ser, cut_ser, rows, trial_sr = [], [], [], []
    for k in KS:
        books = Q6RUN.monthly_books(k)
        D = pd.DatetimeIndex(books["C0"].index)
        sn = [Q8R.state_new(pd.Timestamp(d)) for d in D]
        w = Q8R.cut(books["C0"], sn, BAD)
        s0 = A.simulate(Q6RUN.ASSETS[["SPX", "B10"]], books["C0"], fin_mode="tb")["r"]
        s1 = A.simulate(Q6RUN.ASSETS[["SPX", "B10"]], w, fin_mode="tb")["r"]
        c0_ser.append(s0)
        cut_ser.append(s1)
        trial_sr.append(sharpe_of(s1.loc[HOLD[0]:HOLD[1]].fillna(0.0).to_numpy()))

        # 월별 상태 분해 재계산(문서 §2 재확인용)
        st = [Q8R.state_new(pd.Timestamp(d)) for d in D]
        df = pd.DataFrame({"state": st}, index=D)
        df["bad"] = [s in BAD if s is not None else False for s in st]
        df["mon"] = df.index.to_period("M")
        rows.append(df.groupby("mon")["bad"].max())

    c0 = pd.concat(c0_ser, axis=1).mean(axis=1)
    cu = pd.concat(cut_ser, axis=1).mean(axis=1)
    c0 = c0.loc[HOLD[0]:HOLD[1]]
    cu = cu.loc[HOLD[0]:HOLD[1]]
    c0 = c0.fillna(0.0)
    cu = cu.fillna(0.0)
    x0, x1 = c0.to_numpy(), cu.to_numpy()

    mbad = pd.DataFrame(rows).mean(axis=0) >= 0.5
    n_month = int(len(mbad))
    n_bad = int(mbad.sum())

    base = {
        "c0_cagr": round((np.prod(1 + x0) ** (252 / len(x0)) - 1) * 100, 2),
        "cut_cagr": round((np.prod(1 + x1) ** (252 / len(x1)) - 1) * 100, 2),
        "n_days": int(len(x0)),
        "months": n_month,
        "bad_months": n_bad,
        "bad_share_pct": round(100 * n_bad / n_month, 2),
    }
    base["d_cagr"] = round(base["cut_cagr"] - base["c0_cagr"], 2)

    # ---- 2. 이동 블록 부트스트랩
    T = len(x0)
    B = 2000
    out = {"base": base, "grid": {}}
    for L in (21, 63, 126, 252):
        nblk = int(np.ceil(T / L))
        dC, dM, dS = np.empty(B), np.empty(B), np.empty(B)
        for b in range(B):
            starts = rng.integers(0, T - L + 1, nblk)
            idx = np.concatenate([np.arange(s, s + L) for s in starts])[:T]
            a, bb = x0[idx], x1[idx]
            dC[b] = cagr_of(bb) - cagr_of(a)
            dM[b] = mdd_of(bb) - mdd_of(a)
            dS[b] = sharpe_of(bb) - sharpe_of(a)
        out["grid"][f"L{L}"] = {
            "p_dcagr_le0": round(float((dC <= 0).mean()), 3),
            "p_dmdd_le0": round(float((dM <= 0).mean()), 3),
            "p_dsr_le0": round(float((dS <= 0).mean()), 3),
            "d_cagr_ci90": [round(float(np.percentile(dC, 5)), 3), round(float(np.percentile(dC, 95)), 3)],
            "d_cagr_mean": round(float(dC.mean()), 3),
            "d_cagr_sd": round(float(dC.std(ddof=1)), 3),
            "dmdd_ci90": [round(float(np.percentile(dM, 5)), 3), round(float(np.percentile(dM, 95)), 3)],
        }

    # ---- 3. DSR (Bailey·López de Prado): 격자 크기를 밝힌 상태
    from math import erf, sqrt

    def Phi(z: float) -> float:
        return 0.5 * (1.0 + erf(z / sqrt(2.0)))

    def PhiInv(p: float) -> float:
        lo, hi = -10.0, 10.0
        for _ in range(200):
            mid = (lo + hi) / 2
            if Phi(mid) < p:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    r = x1
    sr_d = float(r.mean() / r.std(ddof=1))
    g3 = float(pd.Series(r).skew())
    g4 = float(pd.Series(r).kurtosis() + 3.0)
    var_sr = float(np.var(trial_sr, ddof=1))
    gam = 0.5772156649
    dsr = {}
    for N in (1, 11, 25, 100):
        z = (1 - gam) * PhiInv(1 - 1.0 / N) + gam * PhiInv(1 - 1.0 / (N * np.e))
        sr0 = sqrt(var_sr) * z if N > 1 else 0.0
        den = sqrt(max(1e-12, 1 - g3 * sr_d + (g4 - 1) / 4 * sr_d ** 2))
        stat = (sr_d - sr0) * sqrt(T - 1) / den
        dsr[f"N{N}"] = round(Phi(stat), 3)
    out["dsr_level_sensitivity"] = {
        "sr_daily": round(sr_d, 5),
        "sr_ann": round(sr_d * sqrt(252), 3),
        "skew": round(g3, 3),
        "kurt": round(g4, 3),
        "trial_sr_sd": round(sqrt(var_sr), 4),
        "trials": [round(s, 3) for s in trial_sr],
        "dsr_by_N": dsr,
        "note": "trial_sr_sd는 11개 오프셋 판본의 연율 Sharpe 표준편차다. N은 격자 크기 가정.",
    }

    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
