"""q021 — 장단기 금리차 국면을 C0 주식 노출에 얹는다.

사전등록: projects/quant/prereg.md §q021_term_spread.
실행: /home/rakazo/venv/bin/python run.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LO, HI = "1953-01-31", "2026-09-30"
SPLIT_A = ("1953-01-31", "1990-05-31")
SPLIT_B = ("1990-06-30", "2026-09-30")
SUBS = (("1953-01-31", "1979-12-31"), ("1980-01-31", "1999-12-31"),
        ("2000-01-31", "2026-09-30"))
LONG = ("1934-01-31", "2026-09-30")
COST_BPS = 10.0
B1_COST_BPS = 5.0
BORROW = 0.004
SEED = 20261117
BLOCK = 24
BOOT = 2000
SELF = 60
JUDGE = "S_L035_EXP"
CELLS = [
    ("S_L035_R120", 0.35, "roll", 120),
    ("S_L035_EXP", 0.35, "exp", 0),
    ("S_L070_R120", 0.70, "roll", 120),
    ("S_L070_EXP", 0.70, "exp", 0),
]


def load() -> pd.DataFrame:
    d = pd.read_csv(HERE / "data_monthly.csv", index_col=0, parse_dates=True).sort_index()
    d = d[~d.index.duplicated(keep="last")]
    d["rf"] = d["r_cash"].fillna(0.0)
    d["fund"] = d["rf"] + BORROW / 12.0
    return d


# ---------------------------------------------------------------- 기본 계산


def metrics(r: pd.Series, rf: pd.Series, lo: str = LO, hi: str = HI) -> dict:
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


def cost_series(w: pd.DataFrame, bps: float) -> pd.Series:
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


def c0_weights(d: pd.DataFrame, w: int = 12, mult: float = 1.5) -> pd.DataFrame:
    """C0: 12개월 SMA 추세 + EY 1.5배(q013~q020와 같은 축약)."""
    sma = d["sp_price"].rolling(w, min_periods=w).mean()
    sig = (d["sp_price"] > sma).astype(float).where(sma.notna())
    base = sig.shift(1)
    ey = (1.0 / d["cape"]) * 100.0
    cond = (ey > d["gs10"]).astype(float).where(d["cape"].notna(), 0.0).shift(1)
    stock = base.copy()
    lev = (base > 0) & (cond > 0)
    stock[lev] = mult
    return weights_by_stock(stock)


def c0_sma_only(d: pd.DataFrame, w: int = 12) -> pd.DataFrame:
    sma = d["sp_price"].rolling(w, min_periods=w).mean()
    sig = (d["sp_price"] > sma).astype(float).where(sma.notna())
    return weights_by_stock(sig.shift(1))


def zscore_of(raw: pd.Series, kind: str, win: int = 120, minp: int = 60) -> pd.Series:
    if kind == "roll":
        mean = raw.rolling(win, min_periods=win).mean()
        sd = raw.rolling(win, min_periods=win).std(ddof=1)
    else:
        mean = raw.expanding(min_periods=minp).mean()
        sd = raw.expanding(min_periods=minp).std(ddof=1)
    return (raw - mean) / sd.where(sd > 0)


def cand(d: pd.DataFrame, lam: float, kind: str, win: int = 120) -> tuple[pd.DataFrame, pd.Series]:
    """신호가 아직 없는 달(f NaN)은 틸트 없이 m=1.0으로 둔다(현금으로 비우지 않는다)."""
    f = zscore_of(d["spread"], kind, win)
    m = (1.0 + lam * f).clip(lower=0.0, upper=1.5).where(f.notna(), 1.0)
    return weights_by_stock(m.shift(1).fillna(1.0)), f


def c0l_series(r_c0: pd.Series, d: pd.DataFrame, w_c0: pd.DataFrame, w_v: pd.DataFrame,
               lo: str = LO, hi: str = HI) -> tuple[pd.Series, float]:
    """C0L: C0를 상수 k로 노출 맞춤. k<1 잔여분은 rf, k>1 초과분은 rf+0.4%/12 조달."""
    base = float(w_c0["stock"].loc[lo:hi].mean())
    k = float(w_v["stock"].loc[lo:hi].mean() / base) if base else np.nan
    rf = d["rf"].fillna(0.0)
    fund = d["fund"]
    rate = fund if k > 1.0 else rf
    return r_c0 + (k - 1.0) * (r_c0 - rate), k


# ---------------------------------------------------------------- 통계


def sharpe_of(x: np.ndarray, f: np.ndarray) -> float:
    ex = x - f
    sd = ex.std(ddof=1)
    return float(ex.mean() / sd * np.sqrt(12)) if sd else np.nan


def mbb_pair(a: pd.Series, fa: pd.Series, b: pd.Series, fb: pd.Series,
             block: int = BLOCK, boots: int = BOOT, seed: int = SEED) -> dict:
    x, fx = a.to_numpy(float), fa.to_numpy(float)
    y, fy = b.to_numpy(float), fb.to_numpy(float)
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
              block: int = BLOCK, boots: int = BOOT, seed: int = SEED) -> dict:
    """ΔSharpe 주입 검출률(문턱 +0.050)."""
    x, fx = a.to_numpy(float), fa.to_numpy(float)
    y, fy = b.to_numpy(float), fb.to_numpy(float)
    n = len(x)
    nb = int(np.ceil(n / block))
    out = {}
    for delta in (0.0, 0.025, 0.05, 0.10):
        rng = np.random.default_rng(seed + 1)
        hits = 0
        add = delta / np.sqrt(12)
        for _ in range(SELF):
            starts = rng.integers(0, n - block + 1, nb)
            idx = np.concatenate([np.arange(s, s + block) for s in starts])[:n]
            d = sharpe_of(x[idx] + add, fx[idx]) - sharpe_of(y[idx], fy[idx])
            hits += int(d >= 0.05)
        out[str(delta)] = round(hits / SELF, 3)
    return {"threshold": 0.05, "reps": SELF, "detect": out}


def persistence(x: pd.Series, lag: int = 24) -> dict:
    v = x.dropna().to_numpy(float)
    n = len(v)
    dev = v - v.mean()
    rho1 = float(np.corrcoef(dev[:-1], dev[1:])[0, 1])
    iid = np.sqrt((dev @ dev) / (n * (n - 1)))
    var = (dev @ dev) / n
    s = 0.0
    for l in range(1, lag + 1):
        if l >= n:
            break
        g = float(dev[l:] @ dev[:n - l]) / n
        s += (1 - l / (lag + 1)) * g
    nw = np.sqrt(max(var + 2 * s, 0.0) / n)
    return {"rho1": round(rho1, 4), "se_iid": round(float(iid), 6),
            "se_nw": round(float(nw), 6), "nw_over_iid": round(float(nw / iid), 3), "lag": lag}


def mechanism(f: pd.Series, d: pd.DataFrame) -> dict:
    ex = d["r_stock"] - d["rf"].fillna(0.0)
    res = {}
    for h, lab in ((1, "m1"), (3, "m3"), (12, "m12")):
        y = (1 + ex).rolling(h).apply(np.prod, raw=True).shift(-h) - 1
        df = pd.DataFrame({"f": f, "y": y}).loc[LO:HI].dropna()
        x = df["f"].to_numpy(float)
        yy = df["y"].to_numpy(float)
        xc = x - x.mean()
        beta = float((xc @ (yy - yy.mean())) / (xc @ xc))
        resid = (yy - yy.mean()) - beta * xc
        se = float(np.sqrt(resid @ resid / (len(x) - 2) / (xc @ xc)))
        res[lab] = {"beta": round(beta, 6), "t": round(beta / se, 2),
                    "r2": round(float(1 - (resid @ resid) / ((yy - yy.mean()) @ (yy - yy.mean()))), 4),
                    "n": int(len(x))}
    # 금리차 수준 자체의 예측력(참고)
    df = pd.DataFrame({"x": d["spread"], "y": ex.shift(-1)}).loc[LO:HI].dropna()
    x = df["x"].to_numpy(float)
    yy = df["y"].to_numpy(float)
    xc = x - x.mean()
    beta = float((xc @ (yy - yy.mean())) / (xc @ xc))
    resid = (yy - yy.mean()) - beta * xc
    se = float(np.sqrt(resid @ resid / (len(x) - 2) / (xc @ xc)))
    res["level_next_month"] = {"beta": round(beta, 8), "t": round(beta / se, 2),
                               "r2": round(float(1 - (resid @ resid) / ((yy - yy.mean()) @ (yy - yy.mean()))), 4),
                               "n": int(len(x))}
    return res


def diag(w: pd.DataFrame, f: pd.Series, lo: str = LO, hi: str = HI) -> dict:
    wl = w.loc[lo:hi]
    fl = f.loc[lo:hi].dropna()
    yrs = len(wl) / 12.0
    return {
        "mean_stock": round(float(wl["stock"].mean()), 3),
        "share_zero": round(float((wl["stock"] <= 0.0).mean()), 3),
        "share_levered": round(float((wl["stock"] > 1.0).mean()), 3),
        "activation_share": round(float((fl.abs() >= 1.0).mean()), 3),
        "f_mean": round(float(fl.mean()), 3),
        "f_sd": round(float(fl.std(ddof=1)), 3),
        "turnover_yr": round(float(wl[["stock", "bond", "cash"]].diff().abs().sum(axis=1).sum() / yrs), 3),
    }


def window_stats(r_v: pd.Series, r_c0: pd.Series, r_l: pd.Series,
                 w_v: pd.DataFrame, w_c0: pd.DataFrame, lo: str, hi: str) -> dict:
    sl = slice(lo, hi)
    return {
        "cand": round(float((1 + r_v.loc[sl]).prod() - 1) * 100, 2),
        "c0": round(float((1 + r_c0.loc[sl]).prod() - 1) * 100, 2),
        "c0l": round(float((1 + r_l.loc[sl]).prod() - 1) * 100, 2),
        "cand_stock": round(float(w_v["stock"].loc[sl].mean()), 3),
        "c0_stock": round(float(w_c0["stock"].loc[sl].mean()), 3),
        "months": int(len(r_v.loc[sl])),
    }


# ---------------------------------------------------------------- 실행


def main() -> None:
    d = load()
    rf = d["rf"].fillna(0.0)

    b0_w = pd.DataFrame({"stock": 1.0, "bond": 0.0, "cash": 0.0}, index=d.index)
    b1_w = pd.DataFrame({"stock": 0.6, "bond": 0.4, "cash": 0.0}, index=d.index)
    c0_w = c0_weights(d)
    c0s_w = c0_sma_only(d)

    r_b0 = simulate(b0_w, d)
    r_b1 = simulate(b1_w, d, B1_COST_BPS)
    r_c0 = simulate(c0_w, d)
    r_c0s = simulate(c0s_w, d)

    out: dict = {
        "id": "q021_term_spread",
        "prereg": "TBD",
        "eval": {"main": [LO, HI], "half_a": list(SPLIT_A), "half_b": list(SPLIT_B),
                 "subs": [list(s) for s in SUBS], "long": list(LONG)},
        "cost_bps_oneway": COST_BPS, "b1_cost_bps": B1_COST_BPS, "borrow_annual": BORROW,
        "seed": SEED, "block_months": BLOCK, "boot_reps": BOOT,
        "sign_conv": "d_sharpe = Sharpe(V) - Sharpe(C0L); d_cagr = CAGR(V) - CAGR(C0L); "
                     "d_mdd = MDD(V) - MDD(C0L). 양수가 개선",
        "judge_cell": JUDGE,
        "books": {}, "cells": {}, "diag": {}, "mech": {}, "robust": {},
        "validation": {}, "judge": {}, "verdict": {},
    }
    out["books"]["B0"] = metrics(r_b0, rf)
    out["books"]["B1"] = metrics(r_b1, rf)
    out["books"]["C0"] = metrics(r_c0, rf)

    # 재현 점검: C0는 q020과 같은 구성이라 1926~ 수치가 같아야 한다.
    out["validation"] = {
        "q020_C0_full": {"target": {"cagr": 13.62, "mdd": -58.13, "sharpe": 0.655, "months": 1203,
                                    "note": "q020 result.json books.C0 (1926-07-31~2026-09-30)"},
                         "mine_C0": metrics(r_c0, rf, "1926-07-31", "2026-09-30")},
        "q019_C0_2000": {"target": {"cagr": 12.69, "mdd": -29.69, "vol": 14.42, "months": 321},
                         "mine_C0": metrics(r_c0, rf, "2000-01-31", "2026-09-30")},
        "spread_check": "data_check.json의 DGS10 대 GS10 상관 1.0000, TB3MS 대 DTB3 상관 1.0000",
    }

    for name, lam, kind, win in CELLS:
        w, f = cand(d, lam, kind, win)
        r_v = simulate(w, d)
        r_l, k = c0l_series(r_c0, d, c0_w, w)
        mv = metrics(r_v, rf)
        ml = metrics(r_l, rf)
        row = dict(mv)
        row["k"] = round(k, 4)
        row["c0l_cagr"] = ml["cagr"]
        row["c0l_mdd"] = ml["mdd"]
        row["c0l_sharpe"] = ml["sharpe"]
        row["d_cagr"] = round(mv["cagr"] - ml["cagr"], 2)
        row["d_mdd"] = round(mv["mdd"] - ml["mdd"], 2)
        row["d_sharpe"] = round(mv["sharpe"] - ml["sharpe"], 3)
        row["d_calmar_desc"] = round(mv["calmar"] - ml["calmar"], 3)
        row["half_a_d_sharpe"] = round(metrics(r_v, rf, *SPLIT_A)["sharpe"]
                                       - metrics(r_l, rf, *SPLIT_A)["sharpe"], 3)
        row["half_b_d_sharpe"] = round(metrics(r_v, rf, *SPLIT_B)["sharpe"]
                                       - metrics(r_l, rf, *SPLIT_B)["sharpe"], 3)
        row["c0l_metrics"] = ml
        out["cells"][name] = row
        out["diag"][name] = diag(w, f)
        out["mech"][name] = mechanism(f, d)

        if name == JUDGE:
            sl = slice(LO, HI)
            boot = mbb_pair(r_v.loc[sl], rf.loc[sl], r_l.loc[sl], rf.loc[sl])
            st = self_test(r_v.loc[sl], rf.loc[sl], r_l.loc[sl], rf.loc[sl])
            out["judge"] = {
                "cell": name, "boot": boot, "selftest": st,
                "persist_signal": persistence(f.loc[sl].dropna()),
                "persist_cand": persistence(r_v.loc[sl]),
                "persist_c0l": persistence(r_l.loc[sl]),
                "d_return_persist": persistence(r_v.loc[sl] - r_l.loc[sl]),
            }
            eq = (1 + r_v.loc[sl]).cumprod()
            dd = eq / eq.cummax() - 1.0
            trough = dd.idxmin()
            peak = eq.loc[:trough].idxmax()
            out["judge"]["worst"] = {
                "peak": str(peak.date()), "trough": str(trough.date()),
                "v_window": round(float(eq.loc[trough] / eq.loc[peak] - 1) * 100, 2),
                **window_stats(r_v, r_c0, r_l, w, c0_w, peak, trough),
            }
            out["judge"]["splits"] = {
                "half_a": window_stats(r_v, r_c0, r_l, w, c0_w, *SPLIT_A),
                "half_b": window_stats(r_v, r_c0, r_l, w, c0_w, *SPLIT_B),
            }
            out["judge"]["episodes"] = {
                "1979-08-31_1982-07-31": window_stats(r_v, r_c0, r_l, w, c0_w,
                                                      "1979-08-31", "1982-07-31"),
                "2000-08-31_2003-02-28": window_stats(r_v, r_c0, r_l, w, c0_w,
                                                      "2000-08-31", "2003-02-28"),
                "2007-10-31_2009-02-28": window_stats(r_v, r_c0, r_l, w, c0_w,
                                                      "2007-10-31", "2009-02-28"),
                "2022-07-31_2024-08-31": window_stats(r_v, r_c0, r_l, w, c0_w,
                                                      "2022-07-31", "2024-08-31"),
            }
            # R1 비용
            out["robust"]["R1_cost"] = {}
            for bps in (5.0, 20.0):
                rv2 = simulate(w, d, bps)
                rl2, _ = c0l_series(simulate(c0_w, d, bps), d, c0_w, w)
                out["robust"]["R1_cost"][f"{bps:.0f}bp"] = {
                    "cagr": round(metrics(rv2, rf)["cagr"], 2),
                    "mdd": round(metrics(rv2, rf)["mdd"], 2),
                    "sharpe": metrics(rv2, rf)["sharpe"],
                    "d_cagr": round(metrics(rv2, rf)["cagr"] - metrics(rl2, rf)["cagr"], 2),
                    "d_sharpe": round(metrics(rv2, rf)["sharpe"] - metrics(rl2, rf)["sharpe"], 3),
                }
            # R2 장기 구간(1934~, 금리 페깅 포함) 방향 참고
            out["robust"]["R2_long"] = {
                "window": list(LONG),
                "cand": metrics(r_v, rf, *LONG),
                "c0l": metrics(r_l, rf, *LONG),
                "d_cagr": round(metrics(r_v, rf, *LONG)["cagr"] - metrics(r_l, rf, *LONG)["cagr"], 2),
                "d_sharpe": round(metrics(r_v, rf, *LONG)["sharpe"] - metrics(r_l, rf, *LONG)["sharpe"], 3),
                "d_mdd": round(metrics(r_v, rf, *LONG)["mdd"] - metrics(r_l, rf, *LONG)["mdd"], 2),
            }
            # R3 격자 밖 λ
            out["robust"]["R3_lambda"] = {}
            for lam in (1.0, 2.0):
                w2, _ = cand(d, lam, "exp", 0)
                rv2 = simulate(w2, d)
                rl2, k2 = c0l_series(r_c0, d, c0_w, w2)
                out["robust"]["R3_lambda"][f"{lam:.1f}"] = {
                    "mean_stock": round(float(w2["stock"].loc[sl].mean()), 3), "k": round(k2, 4),
                    "cagr": round(metrics(rv2, rf)["cagr"], 2),
                    "mdd": round(metrics(rv2, rf)["mdd"], 2),
                    "sharpe": metrics(rv2, rf)["sharpe"],
                    "d_cagr": round(metrics(rv2, rf)["cagr"] - metrics(rl2, rf)["cagr"], 2),
                    "d_sharpe": round(metrics(rv2, rf)["sharpe"] - metrics(rl2, rf)["sharpe"], 3),
                    "d_mdd": round(metrics(rv2, rf)["mdd"] - metrics(rl2, rf)["mdd"], 2),
                }
            # R4 서브 구간
            out["robust"]["R4_subs"] = {}
            for lo, hi in SUBS:
                out["robust"]["R4_subs"][f"{lo[:4]}-{hi[:4]}"] = {
                    "d_sharpe": round(metrics(r_v, rf, lo, hi)["sharpe"]
                                      - metrics(r_l, rf, lo, hi)["sharpe"], 3),
                    "d_cagr": round(metrics(r_v, rf, lo, hi)["cagr"]
                                    - metrics(r_l, rf, lo, hi)["cagr"], 2),
                    "d_mdd": round(metrics(r_v, rf, lo, hi)["mdd"]
                                   - metrics(r_l, rf, lo, hi)["mdd"], 2),
                }
            # R5 EY 레버리지 제거 기준선
            r_ls, ks = c0l_series(r_c0s, d, c0s_w, w)
            out["robust"]["R5_sma_only"] = {
                "c0s": metrics(r_c0s, rf), "c0s_k": round(ks, 4),
                "cand": mv, "c0s_l": metrics(r_ls, rf),
                "d_cagr": round(mv["cagr"] - metrics(r_ls, rf)["cagr"], 2),
                "d_sharpe": round(mv["sharpe"] - metrics(r_ls, rf)["sharpe"], 3),
                "d_mdd": round(mv["mdd"] - metrics(r_ls, rf)["mdd"], 2),
            }

    j = out["cells"][JUDGE]
    detect = out["judge"]["selftest"]["detect"]["0.05"]
    cond = {
        "c1_d_sharpe_ge_0050": bool(j["d_sharpe"] >= 0.050),
        "c2_d_cagr_ge_0": bool(j["d_cagr"] >= 0.0),
        "c3_d_mdd_gt_0": bool(j["d_mdd"] > 0.0),
        "c4_boot_p_lt_010": bool(out["judge"]["boot"]["p_cagr_le0"] < 0.10),
        "c5_halves_d_sharpe_gt_0": bool(j["half_a_d_sharpe"] > 0 and j["half_b_d_sharpe"] > 0),
    }
    passed = bool(all(cond.values()))
    underpowered = bool(detect < 0.5)
    if passed:
        label = "입증"
    elif underpowered:
        label = "판정 불가"
    else:
        label = "미입증"
    out["verdict"] = {"conditions": cond, "pass": passed,
                      "detect_at_threshold": detect,
                      "underpowered_rule": "자기검정 검출률(0.05 주입) < 0.5 이면 미달을 판정 불가로 적는다",
                      "label": label}

    (HERE / "result.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({k: out[k] for k in ("books", "cells", "judge", "verdict", "validation")},
                     indent=2, ensure_ascii=False))
    print(json.dumps({"robust": out["robust"], "diag": out["diag"], "mech": out["mech"]},
                     indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
