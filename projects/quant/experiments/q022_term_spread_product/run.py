"""q022 — 금리차를 C0 주식 비중에 곱하는 얹기(multiplicative).

사전등록: projects/quant/prereg.md §q022_term_spread_product.
실행: /home/rakazo/venv/bin/python run.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LO, HI = "1936-01-31", "2026-09-30"
SPLIT_A = ("1936-01-31", "1981-05-31")
SPLIT_B = ("1981-06-30", "2026-09-30")
SUBS = (("1936-01-31", "1969-12-31"), ("1970-01-31", "1999-12-31"),
        ("2000-01-31", "2026-09-30"))
COST_BPS = 10.0
B1_COST_BPS = 5.0
BORROW = 0.004
SEED = 20261117
BLOCK = 24
BOOT = 2000
SELF = 60
JUDGE = "P_L035_EXP"
CELLS = [
    ("P_L035_EXP", 0.35, "exp", 0),
    ("P_L035_R120", 0.35, "roll", 120),
    ("P_L025_EXP", 0.25, "exp", 0),
    ("P_L025_R120", 0.25, "roll", 120),
]
DIAG_LAMBDA = (0.10, 0.25, 0.35, 0.70, -0.35)


# ---------------------------------------------------------------- 자료·기본

def load() -> pd.DataFrame:
    d = pd.read_csv(HERE / "data_monthly.csv", index_col=0, parse_dates=True).sort_index()
    d = d[~d.index.duplicated(keep="last")]
    d["rf"] = d["r_cash"].fillna(0.0)
    d["fund"] = d["rf"] + BORROW / 12.0
    return d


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


def c0_stock(d: pd.DataFrame, w: int = 12, mult: float = 1.5) -> pd.Series:
    """C0 주식 비중(0·1·1.5). q013~q021과 같은 축약."""
    sma = d["sp_price"].rolling(w, min_periods=w).mean()
    sig = (d["sp_price"] > sma).astype(float).where(sma.notna())
    base = sig.shift(1)
    ey = (1.0 / d["cape"]) * 100.0
    cond = (ey > d["gs10"]).astype(float).where(d["cape"].notna(), 0.0).shift(1)
    stock = base.copy()
    lev = (base > 0) & (cond > 0)
    stock[lev] = mult
    return stock


def c0_sma_only_stock(d: pd.DataFrame, w: int = 12) -> pd.Series:
    sma = d["sp_price"].rolling(w, min_periods=w).mean()
    sig = (d["sp_price"] > sma).astype(float).where(sma.notna())
    return sig.shift(1)


def zscore_of(raw: pd.Series, kind: str, win: int = 120, minp: int = 24) -> pd.Series:
    if kind == "roll":
        mean = raw.rolling(win, min_periods=win).mean()
        sd = raw.rolling(win, min_periods=win).std(ddof=1)
    else:
        mean = raw.expanding(min_periods=minp).mean()
        sd = raw.expanding(min_periods=minp).std(ddof=1)
    return (raw - mean) / sd.where(sd > 0)


def overlay_stock(d: pd.DataFrame, m0: pd.Series, lam: float, kind: str,
                  win: int = 120) -> tuple[pd.Series, pd.Series]:
    """m = clip(m0·(1+λf), 0, 1.5).

    m0는 이미 t-1 결정을 t월에 적용한 비중이다(c0_stock 안에서 1회 시프트).
    그래서 여기서 m0를 다시 시프트하지 않고, f만 1회 시프트해 t-1 값으로 쓴다.
    f가 없는 달은 m0 그대로(틸트 없음).
    """
    f = zscore_of(d["spread"], kind, win)
    f_dec = f.shift(1)
    factor = (1.0 + lam * f_dec).where(f_dec.notna(), 1.0)
    m = (m0 * factor).clip(lower=0.0, upper=1.5)
    return m, f


def c0l_series(r_c0: pd.Series, d: pd.DataFrame, s_c0: pd.Series, s_v: pd.Series,
               lo: str = LO, hi: str = HI) -> tuple[pd.Series, float]:
    """C0L: C0를 상수 k로 노출 맞춤. k<1 잔여는 rf, k>1 초과는 rf+0.4%/12 조달."""
    base = float(s_c0.loc[lo:hi].mean())
    k = float(s_v.loc[lo:hi].mean() / base) if base else np.nan
    rf = d["rf"].fillna(0.0)
    rate = d["fund"] if k > 1.0 else rf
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
              block: int = BLOCK, boots: int = BOOT, seed: int = SEED) -> dict:
    x, fx = a.to_numpy(float), fa.to_numpy(float)
    y, fy = b.to_numpy(float), fb.to_numpy(float)
    if not (np.isfinite(x).all() and np.isfinite(y).all()):
        raise ValueError("self_test: 입력에 NaN/Inf. 판정 구간으로 잘라서 넘겨라.")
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


def mechanism(f: pd.Series, d: pd.DataFrame, s_c0: pd.Series) -> dict:
    ex = d["r_stock"] - d["rf"].fillna(0.0)
    res = {"all_months": {}}
    for h, lab in ((1, "m1"), (12, "m12")):
        y = (1 + ex).rolling(h).apply(np.prod, raw=True).shift(-h) - 1
        res["all_months"][lab] = regression(y.loc[LO:HI], f.loc[LO:HI])
    # C0가 주식을 들고 있는 달만: 곱셈 얹기가 실제로 움직이는 구간
    # s_c0는 이미 t-1 결정을 t월에 적용한 값이다. 다시 시프트하지 않는다.
    on = (s_c0 > 0)
    res["c0_on_months"] = {}
    for h, lab in ((1, "m1"), (12, "m12")):
        y = (1 + ex).rolling(h).apply(np.prod, raw=True).shift(-h) - 1
        res["c0_on_months"][lab] = regression(y.where(on).loc[LO:HI], f.loc[LO:HI])
    res["share_c0_on"] = round(float(on.loc[LO:HI].mean()), 3)
    res["note"] = ("f는 t월 z, y는 t+1월 수익 시작. 결정시점 정합.")
    return res


def diag(w: pd.DataFrame, m0: pd.Series, f: pd.Series, lo: str = LO, hi: str = HI) -> dict:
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


def episode_monthly(r_v: pd.Series, r_c0: pd.Series, s_v: pd.Series, s_c0: pd.Series,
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


# ---------------------------------------------------------------- 실행

def main() -> None:
    d = load()
    rf = d["rf"].fillna(0.0)

    b0_w = pd.DataFrame({"stock": 1.0, "bond": 0.0, "cash": 0.0}, index=d.index)
    b1_w = pd.DataFrame({"stock": 0.6, "bond": 0.4, "cash": 0.0}, index=d.index)
    s0 = c0_stock(d)
    s0s = c0_sma_only_stock(d)
    c0_w = weights_by_stock(s0)
    r_b0 = simulate(b0_w, d)
    r_b1 = simulate(b1_w, d, B1_COST_BPS)
    r_c0 = simulate(c0_w, d)

    out: dict = {
        "id": "q022_term_spread_product",
        "prereg": "TBD",
        "eval": {"main": [LO, HI], "half_a": list(SPLIT_A), "half_b": list(SPLIT_B),
                 "subs": [list(s) for s in SUBS]},
        "cost_bps_oneway": COST_BPS, "b1_cost_bps": B1_COST_BPS, "borrow_annual": BORROW,
        "seed": SEED, "block_months": BLOCK, "boot_reps": BOOT,
        "judge_cell": JUDGE,
        "books": {
            "B0": metrics(r_b0, rf),
            "B1": metrics(r_b1, rf),
            "C0": metrics(r_c0, rf),
        },
        "validation": {
            "q020_C0_full": {"target": {"cagr": 13.62, "mdd": -58.13, "sharpe": 0.655,
                                        "months": 1203,
                                        "note": "q020 result.json books.C0 (1926-07-31~2026-09-30)"},
                             "mine_C0": metrics(r_c0, rf, "1926-07-31", "2026-09-30")},
            "spread_check": "data_check.json 참조(DGS10 대 GS10, DTB3 대 TB3MS 상관 1.0000)",
        },
        "cells": {}, "diag_lambda": {}, "robust": {},
    }

    halves = {}
    for name, lam, kind, win in CELLS:
        m_v, f = overlay_stock(d, s0, lam, kind, win)
        w_v = weights_by_stock(m_v)
        r_v = simulate(w_v, d)
        r_l, k = c0l_series(r_c0, d, s0, m_v)
        mv = metrics(r_v, rf)
        ml = metrics(r_l, rf)
        row = dict(mv)
        row.update({
            "k": round(k, 4),
            "c0l_cagr": ml["cagr"], "c0l_mdd": ml["mdd"], "c0l_vol": ml["vol"],
            "c0l_sharpe": ml["sharpe"], "c0l_calmar": ml["calmar"],
            "d_cagr": round(mv["cagr"] - ml["cagr"], 2),
            "d_mdd": round(mv["mdd"] - ml["mdd"], 2),
            "d_sharpe": round(mv["sharpe"] - ml["sharpe"], 3),
            "d_calmar": round(mv["calmar"] - ml["calmar"], 3),
            "half_a_d_sharpe": round(metrics(r_v, rf, *SPLIT_A)["sharpe"]
                                     - metrics(r_l, rf, *SPLIT_A)["sharpe"], 3),
            "half_b_d_sharpe": round(metrics(r_v, rf, *SPLIT_B)["sharpe"]
                                     - metrics(r_l, rf, *SPLIT_B)["sharpe"], 3),
            "diag": diag(w_v, s0, f),
        })
        out["cells"][name] = row
        halves[name] = (r_v, r_l, m_v, f)
        if name == JUDGE:
            a_v, b_l = r_v.loc[LO:HI], r_l.loc[LO:HI]
            out["judge_stats"] = mbb_pair(a_v, rf.loc[a_v.index], b_l, rf.loc[b_l.index])
            out["selftest"] = self_test(a_v, rf.loc[a_v.index], b_l, rf.loc[b_l.index])
            out["persistence_f"] = persistence(f)
            out["mech"] = mechanism(f, d, s0)
            out["episodes"] = {
                "1929_1932": episode_monthly(r_v, r_l, m_v, s0, "1929-08-31", "1932-06-30"),
                "1973_1974": episode_monthly(r_v, r_l, m_v, s0, "1973-01-31", "1974-12-31"),
                "2000_2002": episode_monthly(r_v, r_l, m_v, s0, "2000-08-31", "2002-12-31"),
                "2008": episode_monthly(r_v, r_l, m_v, s0, "2007-10-31", "2009-02-28"),
                "2022": episode_monthly(r_v, r_l, m_v, s0, "2022-01-31", "2022-12-31"),
            }

    # 판정
    j = out["cells"][JUDGE]
    st = out["judge_stats"]
    checks = {
        "d_sharpe_ge_0050": j["d_sharpe"] >= 0.050,
        "d_cagr_ge_0": j["d_cagr"] >= 0.0,
        "d_mdd_gt_0": j["d_mdd"] > 0.0,
        "p_cagr_le0_lt_010": st["p_cagr_le0"] < 0.10,
        "halves_both_positive": (j["half_a_d_sharpe"] > 0) and (j["half_b_d_sharpe"] > 0),
    }
    out["judge"] = checks
    out["verdict"] = ("통과" if all(checks.values()) else "미입증")
    out["checks_passed"] = int(sum(checks.values()))

    # 진단: λ 방향, 비용, SMA만, 부분구간
    out["diag_lambda"] = {}
    for lam in DIAG_LAMBDA:
        m_v, _ = overlay_stock(d, s0, lam, "exp")
        r_v = simulate(weights_by_stock(m_v), d)
        r_l, k = c0l_series(r_c0, d, s0, m_v)
        mv, ml = metrics(r_v, rf), metrics(r_l, rf)
        out["diag_lambda"][str(lam)] = {
            "cagr": mv["cagr"], "mdd": mv["mdd"], "sharpe": mv["sharpe"],
            "d_cagr": round(mv["cagr"] - ml["cagr"], 2),
            "d_mdd": round(mv["mdd"] - ml["mdd"], 2),
            "d_sharpe": round(mv["sharpe"] - ml["sharpe"], 3),
            "mean_stock": round(float(m_v.loc[LO:HI].mean()), 3), "k": round(k, 4),
        }

    r_v, r_l, m_v, _ = halves[JUDGE]
    cost = {}
    for bps in (5.0, 20.0):
        rv = simulate(weights_by_stock(m_v), d, bps)
        rl = simulate(c0_w, d, bps)
        rl, _ = c0l_series(rl, d, s0, m_v)
        cost[f"{int(bps)}bps"] = {"d_cagr": round(metrics(rv, rf)["cagr"] - metrics(rl, rf)["cagr"], 2),
                                  "d_sharpe": round(metrics(rv, rf)["sharpe"] - metrics(rl, rf)["sharpe"], 3)}
    out["robust"]["cost"] = cost

    # SMA만 쓴 C0 기준
    w_s = weights_by_stock(s0s)
    r_s = simulate(w_s, d)
    m_vs, _ = overlay_stock(d, s0s, 0.35, "exp")
    r_vs = simulate(weights_by_stock(m_vs), d)
    r_ls, ks = c0l_series(r_s, d, s0s, m_vs)
    out["robust"]["sma_only"] = {
        "base": metrics(r_s, rf), "overlay": metrics(r_vs, rf),
        "d_cagr": round(metrics(r_vs, rf)["cagr"] - metrics(r_ls, rf)["cagr"], 2),
        "d_sharpe": round(metrics(r_vs, rf)["sharpe"] - metrics(r_ls, rf)["sharpe"], 3),
        "d_mdd": round(metrics(r_vs, rf)["mdd"] - metrics(r_ls, rf)["mdd"], 2), "k": round(ks, 4),
    }

    out["robust"]["subs"] = {}
    for lo, hi in SUBS:
        out["robust"]["subs"][f"{lo[:4]}_{hi[:4]}"] = {
            "d_cagr": round(metrics(r_v, rf, lo, hi)["cagr"] - metrics(r_l, rf, lo, hi)["cagr"], 2),
            "d_sharpe": round(metrics(r_v, rf, lo, hi)["sharpe"] - metrics(r_l, rf, lo, hi)["sharpe"], 3),
            "d_mdd": round(metrics(r_v, rf, lo, hi)["mdd"] - metrics(r_l, rf, lo, hi)["mdd"], 2),
        }

    # 유효 시험 수 점검: 네 칸 ΔSharpe 부호·순위
    signs = {k: np.sign(v["d_sharpe"]) for k, v in out["cells"].items()}
    out["grid_uniform"] = len(set(signs.values())) == 1

    (HERE / "result.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({k: out[k] for k in ("books", "validation", "verdict", "judge",
                                          "checks_passed", "grid_uniform")},
                     indent=2, ensure_ascii=False))
    print(json.dumps({k: {kk: v[kk] for kk in
                          ("cagr", "mdd", "sharpe", "k", "c0l_cagr", "c0l_mdd", "c0l_sharpe",
                           "d_cagr", "d_mdd", "d_sharpe", "half_a_d_sharpe", "half_b_d_sharpe")}
                      for k, v in out["cells"].items()}, indent=2, ensure_ascii=False))
    print(json.dumps({"judge_stats": out["judge_stats"], "selftest": out["selftest"],
                      "persistence": out["persistence_f"], "mech": out["mech"]},
                     indent=2, ensure_ascii=False))
    print(json.dumps({"diag_lambda": out["diag_lambda"], "robust": out["robust"],
                      "episodes": out["episodes"]}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
