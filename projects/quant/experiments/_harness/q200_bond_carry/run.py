#!/usr/bin/env python3
"""q200 — 국채 캐리 기울기 슬리브를 더하면 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q200_bond_carry.
문헌: Koijen, Moskowitz, Pedersen, Vrugt (2018, JFE) "Carry" — 캐리는 여러 자산군에서
횡단면·시계열 모두 수익을 예측하고, 캐리 하락은 침체·유동성 위기와 겹친다.
이 하네스에서 아직 안 건드린 축이 수익 원천 쪽 캐리다(축소 계열 다섯 번 실패 뒤).

정의: slope_t = 10년 − 3개월(일별), f_t = 5년 백분위 순위를 [-1, 1]로 편 값(연속).
슬리브 = 0.25 * f_t * (10년 초과수익). LB1 = 0.5 C0 + 0.5 T′ + 슬리브, 롱 노출 2.0으로 재정규화.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
sys.path.insert(0, str(REPO / "projects/quant/code"))
os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = "2026-11-30"

import equity_daily as E  # noqa: E402
import sleeves as S  # noqa: E402
import c0_lib as A  # noqa: E402

LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
THR, ALPHA, NBOOT, BLOCK, SEED = 0.020, 0.10, 2000, 12, 20261209
LEV, VOL_K_TGT, VOL_K_CAP = 1.47, 0.08, 3.0
TARGET_LONG = 2.0
SLV = 0.25
RAW = REPO / "data/raw"


def metrics(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def boot_p(a: np.ndarray, b: np.ndarray, idx: pd.DatetimeIndex) -> float:
    per = pd.PeriodIndex(idx, freq="M")
    order = np.unique(per)
    rng = np.random.default_rng(SEED)
    n = len(order)
    nb = int(np.ceil(n / BLOCK))
    fs = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n - BLOCK + 1, nb)
        take = np.concatenate([order[s:s + BLOCK] for s in st])[:n]
        pos = {m: np.where(per == m)[0] for m in np.unique(take)}
        s = 0.0
        for m in take:
            p = pos[m]
            s += float(np.sum(a[p] - b[p]))
        fs[i] = s
    lo_, hi_ = np.percentile(fs, [5, 95])
    return float(min((fs <= 0).mean(), (fs >= 0).mean()) * 2.0) if lo_ * hi_ > 0 else 1.0


def long_t_series(idx: pd.DatetimeIndex) -> np.ndarray:
    """T′ 다리 일별 롱 노출. 보드 LB1 장부(배율 1.47, 혼합 0.5/0.5)에서 되돌린다."""
    w = pd.read_csv(REPO / "projects/quant/knowledge/board/weights_monthly.csv", parse_dates=["decision_date"])
    w = w[(w.book == "LB1")].set_index("decision_date").sort_index()
    lg = w[["SPX", "B10", "GOLD", "COM", "USD"]].sum(axis=1)
    lt = ((lg / LEV) - 0.5) / 0.5
    return lt.reindex(idx, method="ffill").fillna(1.0).to_numpy(float)


def legs() -> tuple[pd.DatetimeIndex, np.ndarray, dict]:
    A.COST_BPS = 0.0
    D = E.load_q54().daily_assets(S.tb_month())
    idx = pd.DatetimeIndex(D["tb"].index)
    full = pd.DatetimeIndex(D["tb"].index)
    tb = D["tb"].reindex(idx).fillna(0.0).to_numpy(float)
    tb_f = D["tb"].reindex(full).fillna(0.0)
    tex_f = D["T"].reindex(full).ffill().fillna(0.0) - tb_f
    per_f = pd.PeriodIndex(full, freq="M")
    texm = tex_f.groupby(per_f).apply(lambda x: (1.0 + x).prod() - 1.0)
    vol36 = texm.rolling(36, min_periods=24).std() * np.sqrt(12.0)
    kk = (VOL_K_TGT / vol36).clip(upper=VOL_K_CAP)
    kk.index = pd.PeriodIndex(kk.index, freq="M")
    kd = kk.shift(1).reindex(per_f).ffill().fillna(1.0)
    Kv = pd.Series(np.asarray(kd, dtype=float), index=full)
    C = {c: D[c].reindex(idx).ffill().fillna(0.0).to_numpy(float) for c in ("C0", "G")}
    C["T_k"] = (tb_f + Kv * tex_f).reindex(idx).ffill().fillna(0.0).to_numpy(float)
    C["bond"] = (D["B10"] if "B10" in D else D["C0"]).reindex(idx).ffill().fillna(0.0).to_numpy(float)
    return idx, tb, C


def slope_series(idx: pd.DatetimeIndex) -> pd.Series:
    y10 = pd.read_csv(RAW / "DGS10.csv", parse_dates=["observation_date"]).set_index("observation_date")["DGS10"]
    b3 = pd.read_csv(RAW / "DTB3.csv", parse_dates=["observation_date"]).set_index("observation_date")["DTB3"]
    s = (y10.astype(float) - b3.astype(float)).reindex(idx).ffill()
    return s


def main() -> int:
    idx0, tb0, C0 = legs()
    m = (idx0 >= LO) & (idx0 <= HI)
    idx = idx0[m]
    tb = tb0[m]
    C = {k: v[m] for k, v in C0.items()}
    lt = long_t_series(idx)
    sl = slope_series(idx)
    # 5년(1260거래일) 백분위 순위. 전일까지의 값만 쓴다.
    rank = sl.rolling(1260, min_periods=252).apply(lambda w: (w[:-1] < w[-1]).mean(), raw=True).shift(1)
    f = (2.0 * rank - 1.0).fillna(0.0).to_numpy(float)

    base = 0.5 * C["C0"] + 0.5 * C["T_k"]
    sleeve = SLV * f * (C["bond"] - tb)
    long_base = 0.5 * 1.0 + 0.5 * lt
    long_new = np.abs(long_base + SLV * f)
    Lb = TARGET_LONG / float(np.mean(long_base))
    Ln = TARGET_LONG / float(np.mean(long_new))

    rb = Lb * base - (Lb - 1.0) * (tb + 0.02 / 252.0)
    rn = Ln * (base + sleeve) - (Ln - 1.0) * (tb + 0.02 / 252.0)

    mb, mn = metrics(rb), metrics(rn)
    p = boot_p(rn, rb, idx)
    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    h1 = metrics(rn[i1])[2] - metrics(rb[i1])[2]
    h2 = metrics(rn[i2])[2] - metrics(rb[i2])[2]
    fcal = mn[2] - mb[2]
    ok = (fcal >= THR) and (p <= ALPHA) and (mn[1] >= mb[1]) and (h1 > 0) and (h2 > 0)

    out = {"window": [LO, HI], "days": int(len(idx)), "slv": SLV, "Lb": round(float(Lb),3), "Ln": round(float(Ln),3),
           "base": {"cagr": round(mb[0], 2), "mdd": round(mb[1], 2), "calmar": round(mb[2], 3)},
           "carry": {"cagr": round(mn[0], 2), "mdd": round(mn[1], 2), "calmar": round(mn[2], 3)},
           "dcalmar": round(fcal, 3), "dmdd": round(mn[1] - mb[1], 2), "p": round(p, 4),
           "h1": round(h1, 3), "h2": round(h2, 3),
           "f_mean": round(float(np.abs(f).mean()), 3),
           "corr_base": round(float(np.corrcoef(rb, rn)[0, 1]), 3),
           "verdict": "채택" if ok else "미달"}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
