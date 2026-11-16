"""q013 — 표본 확대: 12개월 SMA 추세 코어를 1926-07~1989-12에서 다시 잰다.

사전등록: projects/quant/prereg.md §q013_long_sample_trend.
실행: /home/rakazo/venv/bin/python run.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PRE = ("1926-07-31", "1989-12-31")
POST = ("1990-01-31", "2026-08-31")
SPLIT_A = ("1926-07-31", "1957-12-31")
SPLIT_B = ("1958-01-31", "1989-12-31")
COST_BPS = 10.0
SEED = 20261116
BLOCK = 24
BOOT = 2000


def load() -> pd.DataFrame:
    d = pd.read_csv(HERE / "data_monthly.csv", index_col=0, parse_dates=True)
    return d.dropna(subset=["r_stock", "r_bond", "sp_price"])


def metrics(r: pd.Series, lo: str, hi: str) -> dict:
    x = r.loc[lo:hi].fillna(0.0)
    if len(x) < 12:
        return {}
    eq = (1 + x).cumprod()
    yrs = len(x) / 12.0
    cagr = float(eq.iloc[-1] ** (1 / yrs) - 1) * 100
    mdd = float((eq / eq.cummax() - 1).min()) * 100
    vol = float(x.std(ddof=1) * np.sqrt(12)) * 100
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2), "vol": round(vol, 2),
            "calmar": round(cagr / abs(mdd), 3) if mdd else None,
            "months": int(len(x)), "end": str(x.index[-1].date())}


def weights_book(d: pd.DataFrame, w: int) -> pd.DataFrame:
    """SMA 추세 코어의 월별 목표 비중. t월 말 신호 -> t+1월 수익."""
    sma = d["sp_price"].rolling(w, min_periods=w).mean()
    sig = (d["sp_price"] > sma).astype(float)
    sig = sig.where(sma.notna())
    ws = sig.shift(1)
    wdf = pd.DataFrame({"stock": ws, "bond": 1.0 - ws}, index=d.index)
    return wdf


def weights_ey(d: pd.DataFrame, w: int = 12, mult: float = 1.5) -> pd.DataFrame:
    """추세 코어 + EY 레버리지(C0의 EY 분기 축약). 주식 모드이고 EY>y10이면 주식 1.5배."""
    base = weights_book(d, w)
    ey = (1.0 / d["cape"]) * 100.0
    cond = (ey > d["gs10"]).astype(float)
    cond = cond.where(d["cape"].notna(), 0.0).shift(1)
    stock = base["stock"].copy()
    levor = (stock > 0) & (cond > 0)
    stock[levor] = mult
    out = pd.DataFrame({"stock": stock, "bond": 1.0 - stock.clip(upper=1.0), "cash": -1.0 * (stock > 1) * (stock - 1.0)})
    out["bond"] = (1.0 - out["stock"]).clip(lower=0.0)
    return out


def weights_fixed(stock_frac: float) -> dict:
    return {"stock": stock_frac, "bond": 1.0 - stock_frac}


def simulate(d: pd.DataFrame, wdf: pd.DataFrame | dict, lo: str, hi: str, cost_bps: float = COST_BPS) -> pd.Series:
    if isinstance(wdf, dict):
        wdf = pd.DataFrame([wdf], index=d.index).ffill()
    w = wdf.reindex(d.index).ffill()
    prev = w.shift(1)
    turn = (w - prev).abs().sum(axis=1).fillna(0.0)
    r = (w["stock"].fillna(0) * d["r_stock"] + w["bond"].fillna(0) * d["r_bond"])
    if "cash" in w.columns:
        r = r + w["cash"].fillna(0) * d["r_cash"]
    r = r - turn * cost_bps / 1e4
    return r.loc[lo:hi]


def cagr_arr(x: np.ndarray) -> float:
    eq = np.cumprod(1 + x)
    return float(eq[-1] ** (12.0 / len(x)) - 1) * 100


def mdd_arr(x: np.ndarray) -> float:
    eq = np.cumprod(1 + x)
    return float((eq / np.maximum.accumulate(eq) - 1).min()) * 100


def book_arr(pr: np.ndarray, rs: np.ndarray, rb: np.ndarray, w: int, cost: float) -> np.ndarray:
    """재표집된 경로에서 SMA 신호를 다시 만들어 책 수익을 낸다."""
    p = np.cumprod(1 + pr)
    s = pd.Series(p).rolling(w, min_periods=w).mean().to_numpy()
    sig = np.where(np.isnan(s), np.nan, (p > s).astype(float))
    wgt = np.concatenate([[np.nan], sig[:-1]])
    wgt = np.where(np.isnan(wgt), 0.0, wgt)
    r = wgt * rs + (1 - wgt) * rb
    turn = np.abs(np.diff(np.concatenate([[0.0], wgt])))
    return r - turn * cost


def mbb(d: pd.DataFrame, w: int, lo: str, hi: str, rng, block: int = BLOCK, reps: int = BOOT) -> dict:
    seg = d.loc[lo:hi]
    pr = seg["pr"].to_numpy()
    rs = seg["r_stock"].to_numpy()
    rb = seg["r_bond"].to_numpy()
    n = len(seg)
    nb = int(np.ceil(n / block))
    out = np.empty(reps)
    for i in range(reps):
        starts = rng.integers(0, n - block + 1, nb)
        idx = np.concatenate([np.arange(s, s + block) for s in starts])[:n]
        a = cagr_arr(book_arr(pr[idx], rs[idx], rb[idx], w, COST_BPS / 1e4))
        b = cagr_arr(rs[idx])
        out[i] = a - b
    return {"p_le0": round(float((out <= 0).mean()), 4),
            "median": round(float(np.median(out)), 2),
            "q05": round(float(np.quantile(out, 0.05)), 2),
            "q95": round(float(np.quantile(out, 0.95)), 2)}


def main() -> int:
    rng = np.random.default_rng(SEED)
    d = load()
    out: dict = {"prereg": "TBD", "eval": {"pre": PRE, "post": POST},
                 "cost_bps_oneway": COST_BPS, "seed": SEED, "block_months": BLOCK, "boot": BOOT,
                 "data": "Shiller 월별 주가·GS10, FF 월별 Mkt-RF+RF, 채권은 par 10년 근사",
                 "sign_conv": "d_mdd = MDD(B0) - MDD(book). 양수가 낙폭 개선(개선폭 %p)"}

    books = {
        "B0": weights_fixed(1.0),
        "B1": weights_fixed(0.6),
        "T6": weights_book(d, 6),
        "T12": weights_book(d, 12),
        "T24": weights_book(d, 24),
        "C0L": weights_ey(d, 12),
    }
    series = {k: simulate(d, v, PRE[0], POST[1]) for k, v in books.items()}

    tab = {}
    for k, s in series.items():
        tab[k] = {"pre": metrics(s, *PRE), "post": metrics(s, *POST),
                  "split_a": metrics(s, *SPLIT_A), "split_b": metrics(s, *SPLIT_B)}
    base = tab["B0"]
    for k in tab:
        for seg in ("pre", "post", "split_a", "split_b"):
            tab[k][seg]["d_cagr"] = round(tab[k][seg]["cagr"] - base[seg]["cagr"], 2)
            tab[k][seg]["d_mdd"] = round(tab[k][seg]["mdd"] - base[seg]["mdd"], 2)
            tab[k][seg]["d_mdd_literal"] = round(base[seg]["mdd"] - tab[k][seg]["mdd"], 2)
    out["table"] = tab

    # 회전 진단
    diag = {}
    for k in ("T6", "T12", "T24", "C0L"):
        w = books[k].reindex(d.index).ffill()
        seg = w.loc[PRE[0]:PRE[1]]
        diag[k] = {
            "switch_months": int((seg["stock"].diff().abs() > 1e-9).sum()),
            "share_in_bond": round(float((seg["stock"] < 0.5).mean()), 3),
            "avg_stock_w": round(float(seg["stock"].mean()), 3),
        }
    out["diag"] = diag

    # 부트스트랩(S1 = T12 대 B0)
    out["boot_T12_pre"] = mbb(d, 12, *PRE, rng)
    out["boot_T12_post"] = mbb(d, 12, *POST, rng)
    for w in (6, 24):
        out[f"boot_T{w}_pre"] = mbb(d, w, *PRE, rng)
    out["boot_C0L_pre"] = mbb(d, 12, *PRE, rng, reps=500)

    # 강건성: 비용, 듀레이션
    rob = {}
    for c in (5.0, 10.0, 20.0):
        s = simulate(d, books["T12"], *PRE, cost_bps=c)
        rob[f"cost_{int(c)}bp"] = {"d_cagr": round(metrics(s, *PRE)["cagr"] - metrics(series["B0"], *PRE)["cagr"], 2)}
    out["robust_cost"] = rob

    dur = {}
    for D in (5.0, 7.0, 10.0):
        rb = d["gs10"].shift(1) / 1200.0 - D * d["dy10"] / 100.0
        dd = d.copy()
        dd["r_bond"] = rb
        dd = dd.dropna(subset=["r_bond"])
        b0 = simulate(dd, weights_fixed(1.0), *PRE)
        b12 = simulate(dd, weights_book(dd, 12), *PRE)
        dur[f"D{int(D)}"] = {"bond_cagr": metrics(dd["r_bond"], *PRE)["cagr"],
                             "T12_cagr": metrics(b12, *PRE)["cagr"],
                             "T12_mdd": metrics(b12, *PRE)["mdd"],
                             "d_cagr_vs_B0": round(metrics(b12, *PRE)["cagr"] - metrics(b0, *PRE)["cagr"], 2)}
    out["robust_duration"] = dur

    # 판정
    s1 = tab["T12"]["pre"]
    s1p = tab["T12"]["post"]
    cond = {
        "c1_d_cagr_pre_gt0": bool(s1["d_cagr"] > 0),
        "c2_boot_p_lt010": bool(out["boot_T12_pre"]["p_le0"] < 0.10),
        "c3_d_mdd_pre_gt0": bool(s1["d_mdd"] > 0),
        "c4_post_sign_match": bool(s1p["d_cagr"] > 0),
    }
    out["verdict"] = {"conditions": cond, "pass": bool(all(cond.values()))}
    print(json.dumps(out, ensure_ascii=False, indent=1, default=str))
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
