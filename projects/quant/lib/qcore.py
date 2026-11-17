"""quant 공통 하네스 — q021·q022에서 검증된 함수를 그대로 옮긴 것.

판정 규약
- 수익은 모두 소수, 금리는 %.
- 결정은 t월 말, 적용은 t+1월. 신호 함수 안에서 시프트는 정확히 1회만 건다.
- 비용은 편도 10bp(회전율 기준), B1은 5bp. 레버리지 조달은 rf + 0.4%/12.
- 창 끝은 항상 결과에 함께 적는다.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

BORROW = 0.004
COST_BPS = 10.0
B1_COST_BPS = 5.0
BLOCK = 24
BOOT = 2000
SELF = 60
SEED = 20261117


# ---------------------------------------------------------------- 자료

def load_monthly(path, rf_from_cash: bool = True) -> pd.DataFrame:
    d = pd.read_csv(path, index_col=0, parse_dates=True).sort_index()
    d = d[~d.index.duplicated(keep="last")]
    if rf_from_cash:
        d["rf"] = d["r_cash"].fillna(0.0)
    d["fund"] = d["rf"] + BORROW / 12.0
    return d


# ---------------------------------------------------------------- 성과

def metrics(r: pd.Series, rf: pd.Series, lo: str, hi: str) -> dict:
    x = r.loc[lo:hi].dropna()
    f = rf.loc[x.index].fillna(0.0)
    yrs = len(x) / 12.0
    eq = (1 + x).cumprod()
    cagr = float(eq.iloc[-1] ** (1 / yrs) - 1) * 100
    mdd = float((eq / eq.cummax() - 1).min()) * 100
    ex = x - f
    sd = float(ex.std(ddof=1))
    return {
        "cagr": round(cagr, 2),
        "mdd": round(mdd, 2),
        "vol": round(float(x.std(ddof=1) * np.sqrt(12)) * 100, 2),
        "sharpe": round(float(ex.mean() / sd * np.sqrt(12)), 3) if sd else None,
        "calmar": round(cagr / abs(mdd), 3) if mdd else None,
        "months": int(len(x)),
        "start": str(x.index[0].date()),
        "end": str(x.index[-1].date()),
    }


def cost_series(w: pd.DataFrame, bps: float = COST_BPS) -> pd.Series:
    turn = (w - w.shift(1)).abs().sum(axis=1).fillna(w.abs().sum(axis=1))
    return turn * bps / 1e4


def simulate(w: pd.DataFrame, d: pd.DataFrame, bps: float = COST_BPS) -> pd.Series:
    w = w.reindex(d.index).fillna(0.0)
    rf = d["rf"].fillna(0.0)
    fund = d["fund"]
    cash = w["cash"]
    r = (w["stock"] * d["r_stock"]
         + w["bond"] * d["r_bond"]
         + cash.clip(lower=0.0) * rf
         + cash.clip(upper=0.0) * fund)
    return r - cost_series(w, bps)


def weights_by_stock(s: pd.Series) -> pd.DataFrame:
    s = s.clip(lower=0.0)
    bond = (1.0 - s).clip(lower=0.0, upper=1.0)
    cash = (1.0 - s).clip(upper=0.0)
    return pd.DataFrame({"stock": s, "bond": bond, "cash": cash})


def c0_stock(d: pd.DataFrame, w: int = 12, mult: float = 1.5) -> pd.Series:
    """C0 주식 비중(0·1·1.5). 12개월 SMA와 EY>GS10에 1.5배."""
    sma = d["sp_price"].rolling(w, min_periods=w).mean()
    sig = (d["sp_price"] > sma).astype(float).where(sma.notna())
    base = sig.shift(1)
    ey = (1.0 / d["cape"]) * 100.0
    cond = (ey > d["gs10"]).astype(float).where(d["cape"].notna(), 0.0).shift(1)
    stock = base.copy()
    stock[(base > 0) & (cond > 0)] = mult
    return stock


def c0l_series(r_c0: pd.Series, d: pd.DataFrame, s_c0: pd.Series, s_v: pd.Series,
               lo: str, hi: str) -> tuple[pd.Series, float]:
    """C0L: C0를 상수 k로 노출 맞춤. k<1 잔여는 rf, k>1 초과는 rf+0.4%/12 조달."""
    base = float(s_c0.loc[lo:hi].mean())
    k = float(s_v.loc[lo:hi].mean() / base) if base else np.nan
    rate = d["fund"] if k > 1.0 else d["rf"]
    return r_c0 + (k - 1.0) * (r_c0 - rate), k


def books(d: pd.DataFrame, rf: pd.Series, lo: str, hi: str) -> dict:
    b0 = pd.DataFrame({"stock": 1.0, "bond": 0.0, "cash": 0.0}, index=d.index)
    b1 = pd.DataFrame({"stock": 0.6, "bond": 0.4, "cash": 0.0}, index=d.index)
    r_b0 = simulate(b0, d)
    r_b1 = simulate(b1, d, B1_COST_BPS)
    r_c0 = simulate(weights_by_stock(c0_stock(d)), d)
    return {
        "B0": metrics(r_b0, rf, lo, hi),
        "B1": metrics(r_b1, rf, lo, hi),
        "C0": metrics(r_c0, rf, lo, hi),
    }, r_c0


# ---------------------------------------------------------------- 통계

def zscore_of(raw: pd.Series, kind: str, win: int = 120, minp: int = 24) -> pd.Series:
    if kind == "roll":
        mean = raw.rolling(win, min_periods=win).mean()
        sd = raw.rolling(win, min_periods=win).std(ddof=1)
    else:
        mean = raw.expanding(min_periods=minp).mean()
        sd = raw.expanding(min_periods=minp).std(ddof=1)
    return (raw - mean) / sd.where(sd > 0)


def sharpe_of(x: np.ndarray, f: np.ndarray) -> float:
    ex = x - f
    sd = ex.std(ddof=1)
    return float(ex.mean() / sd * np.sqrt(12)) if sd else np.nan


def mbb_pair(a: pd.Series, fa: pd.Series, b: pd.Series, fb: pd.Series,
             block: int = BLOCK, boots: int = BOOT, seed: int = SEED) -> dict:
    x, fx = a.to_numpy(float), fa.to_numpy(float)
    y, fy = b.to_numpy(float), fb.to_numpy(float)
    if not (np.isfinite(x).all() and np.isfinite(y).all()
            and np.isfinite(fx).all() and np.isfinite(fy).all()):
        raise ValueError("mbb_pair: 입력에 NaN/Inf. 판정 구간으로 잘라서 넘겨라.")
    n = len(x)
    nb = int(np.ceil(n / block))
    rng = np.random.default_rng(seed)
    dc, ds = [], []
    for _ in range(boots):
        starts = rng.integers(0, n - block + 1, nb)
        idx = np.concatenate([np.arange(s, s + block) for s in starts])[:n]
        xa, ya = x[idx], y[idx]
        dc.append((np.prod(1 + xa) ** (12 / n) - 1) - (np.prod(1 + ya) ** (12 / n) - 1))
        ds.append(sharpe_of(xa, fx[idx]) - sharpe_of(ya, fy[idx]))
    dc = np.array(dc) * 100
    ds = np.array(ds)
    return {
        "p_cagr_le0": round(float((dc <= 0).mean()), 4),
        "p_sharpe_le0": round(float((ds <= 0).mean()), 4),
        "sd_cagr": round(float(dc.std(ddof=1)), 3),
        "sd_sharpe": round(float(ds.std(ddof=1)), 4),
        "ci_cagr": [round(float(np.percentile(dc, 5)), 2), round(float(np.percentile(dc, 95)), 2)],
        "ci_sharpe": [round(float(np.percentile(ds, 5)), 3), round(float(np.percentile(ds, 95)), 3)],
        "blocks": block, "reps": boots, "seed": seed,
    }


def self_test(a: pd.Series, fa: pd.Series, b: pd.Series, fb: pd.Series,
              threshold: float, block: int = BLOCK, boots: int = BOOT,
              seed: int = SEED) -> dict:
    x, fx = a.to_numpy(float), fa.to_numpy(float)
    y, fy = b.to_numpy(float), fb.to_numpy(float)
    if not (np.isfinite(x).all() and np.isfinite(y).all()):
        raise ValueError("self_test: 입력에 NaN/Inf.")
    n = len(x)
    nb = int(np.ceil(n / block))
    out = {}
    for delta in (0.0, 0.025, threshold / 2, threshold, threshold * 2):
        rng = np.random.default_rng(seed + 1)
        hits = 0
        add = delta / np.sqrt(12)
        for _ in range(SELF):
            starts = rng.integers(0, n - block + 1, nb)
            idx = np.concatenate([np.arange(s, s + block) for s in starts])[:n]
            dsh = sharpe_of(x[idx] + add, fx[idx]) - sharpe_of(y[idx], fy[idx])
            hits += int(dsh >= threshold)
        out[str(round(delta, 4))] = round(hits / SELF, 3)
    return {"threshold": threshold, "reps": SELF, "detect": out}


def regression(y: pd.Series, x: pd.Series) -> dict:
    df = pd.DataFrame({"x": x, "y": y}).dropna()
    xv = df["x"].to_numpy(float)
    yv = df["y"].to_numpy(float)
    xc = xv - xv.mean()
    beta = float((xc @ (yv - yv.mean())) / (xc @ xc))
    resid = (yv - yv.mean()) - beta * xc
    se = float(np.sqrt(resid @ resid / (len(xv) - 2) / (xc @ xc)))
    return {"beta": round(beta, 6), "t": round(beta / se, 2),
            "r2": round(float(1 - (resid @ resid) / ((yv - yv.mean()) @ (yv - yv.mean()))), 4),
            "n": int(len(xv))}


def diag(w: pd.DataFrame, m0: pd.Series, f: pd.Series, lo: str, hi: str) -> dict:
    wl = w.loc[lo:hi]
    sl = m0.loc[lo:hi]
    fl = f.loc[lo:hi].dropna()
    yrs = len(wl) / 12.0
    return {
        "mean_stock": round(float(wl["stock"].mean()), 3),
        "mean_stock_c0": round(float(sl.mean()), 3),
        "share_zero": round(float((wl["stock"] <= 1e-9).mean()), 3),
        "share_levered": round(float((wl["stock"] > 1.0 + 1e-9).mean()), 3),
        "activation_share": round(float((fl.abs() >= 1.0).mean()), 3),
        "f_mean": round(float(fl.mean()), 3),
        "f_sd": round(float(fl.std(ddof=1)), 3),
        "months_changed": int((wl["stock"] - sl).abs().gt(1e-9).sum()),
        "turnover_yr": round(float(wl[["stock", "bond", "cash"]].diff().abs().sum(axis=1).sum() / yrs), 3),
    }


def episode(r_v: pd.Series, r_c0: pd.Series, s_v: pd.Series, s_c0: pd.Series,
            lo: str, hi: str) -> dict:
    sl = slice(lo, hi)
    a = r_v.loc[sl]
    b = r_c0.loc[sl]
    eqa = (1 + a).cumprod()
    eqb = (1 + b).cumprod()
    return {
        "cand": round(float(eqa.iloc[-1] - 1) * 100, 2),
        "c0": round(float(eqb.iloc[-1] - 1) * 100, 2),
        "cand_mdd": round(float((eqa / eqa.cummax() - 1).min()) * 100, 2),
        "c0_mdd": round(float((eqb / eqb.cummax() - 1).min()) * 100, 2),
        "cand_stock": round(float(s_v.loc[sl].mean()), 3),
        "c0_stock": round(float(s_c0.loc[sl].mean()), 3),
        "months": int(len(a)),
    }


def judge_cell(res: dict, threshold: float) -> dict:
    return {
        f"d_sharpe_ge_{threshold:.3f}": bool(res["d_sharpe"] >= threshold),
        "d_cagr_ge_0": bool(res["d_cagr"] >= 0.0),
        "d_mdd_gt_0": bool(res["d_mdd"] > 0.0),
        "p_sharpe_le0_lt_010": bool(res["p_sharpe_le0"] < 0.10),
        "halves_both_positive": bool(res["half_a_d_sharpe"] > 0 and res["half_b_d_sharpe"] > 0),
    }
