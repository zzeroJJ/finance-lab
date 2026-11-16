"""q015 — 밸류에이션 회귀 코어: log CAPE z로 주식 비중을 정하는 판.

사전등록: projects/quant/prereg.md §q015_valuation_regression (커밋 먼저, 실행 나중).
실행: /home/rakazo/venv/bin/python run.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LO, HI = "1926-07-31", "2026-08-31"
HALF_A = ("1926-07-31", "1976-06-30")
HALF_B = ("1976-07-31", "2026-08-31")
POST = ("1990-01-31", "2026-08-31")
COST_BPS = 10.0
SEED = 20261116
BLOCK = 24
BOOT = 2000
MINP = 120          # 확장창 z 최소 관측
ROLL = 360          # 30년 롤링
LAMS = (0.35, 0.70)
BORROW_SPREAD = 0.004  # 연 0.4%


def load() -> pd.DataFrame:
    d = pd.read_csv(HERE / "data_monthly.csv", index_col=0, parse_dates=True)
    return d


def metrics(r: pd.Series, lo: str, hi: str) -> dict:
    x = r.loc[lo:hi].dropna()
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


def z_series(d: pd.DataFrame, mode: str) -> pd.Series:
    lg = np.log(d["cape"].dropna())
    if mode == "EX":
        mu = lg.expanding(min_periods=MINP).mean()
        sd = lg.expanding(min_periods=MINP).std()
    elif mode == "R30":
        mu = lg.rolling(ROLL, min_periods=ROLL).mean()
        sd = lg.rolling(ROLL, min_periods=ROLL).std()
    else:
        raise ValueError(mode)
    z = (lg - mu) / sd
    return z.reindex(d.index)


def _bonds_cash(stock: pd.Series) -> pd.DataFrame:
    stock = stock.clip(lower=0.0, upper=1.5)
    cash = -(stock - 1.0).clip(lower=0.0)
    bond = (1.0 - stock).clip(lower=0.0)
    return pd.DataFrame({"stock": stock, "bond": bond, "cash": cash}, index=stock.index)


def weights_trend(d: pd.DataFrame, w: int = 12) -> pd.DataFrame:
    """C0L: 12개월 SMA 추세 + EY 1.5배 (q013·q014와 같은 축약)."""
    sma = d["sp_price"].rolling(w, min_periods=w).mean()
    sig = (d["sp_price"] > sma).astype(float).where(sma.notna())
    base = sig.shift(1)
    ey = 100.0 / d["cape"]
    cond = ((ey > d["gs10"]) & d["cape"].notna()).shift(1).fillna(False)
    stock = base.copy()
    stock = stock.where(~((stock > 0) & cond), 1.5)
    return _bonds_cash(stock.fillna(0.0))


def weights_valuation(d: pd.DataFrame, mode: str, lam: float, cap: float = 1.5) -> tuple[pd.DataFrame, pd.Series]:
    f = z_series(d, mode)
    raw = (1.0 - lam * f).clip(lower=0.0, upper=cap)
    w = raw.copy()
    w = w.where(f.notna())
    w = w.shift(1)          # t월 말 신호 -> t+1월 보유
    return _bonds_cash(w), f.shift(1)


def weights_fixed(stock_frac: float) -> dict:
    return {"stock": stock_frac, "bond": 1.0 - stock_frac, "cash": 0.0}


def simulate(d: pd.DataFrame, wdf: pd.DataFrame | dict, lo: str = LO, hi: str = HI,
             cost_bps: float = COST_BPS, borrow_spread: float = 0.0) -> pd.Series:
    if isinstance(wdf, dict):
        wdf = pd.DataFrame([wdf], index=d.index).ffill()
    w = wdf.reindex(d.index).ffill()
    w = w.fillna({"stock": 0.0, "bond": 0.0, "cash": 0.0})
    prev = w.shift(1).fillna(0.0)
    turn = (w - prev).abs().sum(axis=1).fillna(0.0)
    r = w["stock"] * d["r_stock"] + w["bond"] * d["r_bond"]
    r = r + w["cash"].clip(lower=0.0) * d["r_cash"].fillna(0.0)
    r = r - (-w["cash"]).clip(lower=0.0) * (d["rf"].fillna(0.0) / 100.0 + borrow_spread / 12.0)
    r = r - turn * cost_bps / 1e4
    return r.loc[lo:hi]


def cagr_arr(x: np.ndarray) -> float:
    return float(np.prod(1 + x) ** (12.0 / len(x)) - 1) * 100


def mdd_arr(x: np.ndarray) -> float:
    eq = np.cumprod(1 + x)
    peak = np.maximum.accumulate(eq)
    return float((eq / peak - 1).min()) * 100


def calmar_arr(x: np.ndarray) -> float:
    m = mdd_arr(x)
    return cagr_arr(x) / abs(m) if m else np.nan


def boot_calmar(a: pd.Series, b: pd.Series, rng, block: int = BLOCK, reps: int = BOOT) -> dict:
    """짝지은 월별 차이를 블록 재표집해 ΔCalmar 분포. 같은 블록 인덱스를 양쪽에 쓴다."""
    xa = a.to_numpy(); xb = b.to_numpy()
    n = len(xa)
    nb = int(np.ceil(n / block))
    out = np.empty(reps)
    for i in range(reps):
        s = rng.integers(0, n - block + 1, nb)
        idx = np.concatenate([np.arange(j, j + block) for j in s])[:n]
        out[i] = calmar_arr(xa[idx]) - calmar_arr(xb[idx])
    return {"p_le0": round(float(np.mean(out <= 0)), 4),
            "median": round(float(np.median(out)), 4),
            "q05": round(float(np.quantile(out, 0.05)), 4),
            "q95": round(float(np.quantile(out, 0.95)), 4)}


def ols_t(y: pd.Series, x: pd.Series) -> dict:
    z = pd.concat([y, x], axis=1).dropna()
    yv = z.iloc[:, 0].to_numpy(); xv = z.iloc[:, 1].to_numpy()
    xm = np.column_stack([np.ones(len(xv)), xv])
    beta, *_ = np.linalg.lstsq(xm, yv, rcond=None)
    resid = yv - xm @ beta
    s2 = resid @ resid / (len(yv) - 2)
    se = float(np.sqrt(s2 * np.linalg.inv(xm.T @ xm)[1, 1]))
    r2 = 1 - (resid @ resid) / float(((yv - yv.mean()) ** 2).sum())
    return {"slope": round(float(beta[1]), 4), "t": round(float(beta[1] / se), 2),
            "r2": round(float(r2), 4), "n": int(len(yv))}


def main() -> int:
    rng = np.random.default_rng(SEED)
    d = load()
    out: dict = {"prereg": "TBD", "id": "q015_valuation_regression",
                 "eval": {"main": [LO, HI], "half_a": list(HALF_A), "half_b": list(HALF_B),
                          "post": list(POST)},
                 "cost_bps_oneway": COST_BPS, "seed": SEED, "block_months": BLOCK, "boot": BOOT,
                 "data": "Shiller 월별 CAPE·GS10·주가 + FF 월별 Mkt-RF/RF, 채권은 GS10 par 10년 근사",
                 "sign_conv": "d_mdd = MDD(V) - MDD(C0L). 양수가 낙폭 개선(%p)"}

    trend = weights_trend(d, 12)
    books: dict[str, object] = {"B0": weights_fixed(1.0), "B1": weights_fixed(0.6), "C0L": trend}
    fseries: dict[str, pd.Series] = {}
    for mode in ("EX", "R30"):
        for lam in LAMS:
            key = f"V_{mode}_{int(round(lam * 100)):03d}"
            w, f = weights_valuation(d, mode, lam)
            books[key] = w
            fseries[key] = f
    w_nolev, f_nolev = weights_valuation(d, "EX", 0.35, cap=1.0)
    books["V_nolev"] = w_nolev

    series = {k: simulate(d, v, borrow_spread=BORROW_SPREAD if k.startswith("V_") else 0.0)
              for k, v in books.items()}

    tab: dict = {}
    for k, s in series.items():
        tab[k] = {"main": metrics(s, LO, HI), "half_a": metrics(s, *HALF_A),
                  "half_b": metrics(s, *HALF_B), "post": metrics(s, *POST)}
    base = tab["C0L"]
    for k in tab:
        for seg in ("main", "half_a", "half_b", "post"):
            tab[k][seg]["d_cagr_vs_c0l"] = round(tab[k][seg]["cagr"] - base[seg]["cagr"], 2)
            tab[k][seg]["d_cagr_vs_b0"] = round(tab[k][seg]["cagr"] - tab["B0"][seg]["cagr"], 2)
            tab[k][seg]["d_mdd"] = round(tab[k][seg]["mdd"] - base[seg]["mdd"], 2)
    out["table"] = tab

    # 진단: 회전·노출
    diag: dict = {"C0L": {"avg_stock_w": round(float(trend.loc[LO:HI, "stock"].mean()), 3)}}
    for mode in ("EX", "R30"):
        for lam in LAMS:
            key = f"V_{mode}_{int(round(lam * 100)):03d}"
            w = books[key].loc[LO:HI]
            f = fseries[key].loc[LO:HI]
            diag[key] = {
                "avg_stock_w": round(float(w["stock"].mean()), 3),
                "share_f_ge_1": round(float((f >= 1.0).mean()), 3),
                "share_f_ge_2": round(float((f >= 2.0).mean()), 3),
                "share_lev": round(float((w["stock"] > 1.0).mean()), 3),
                "share_zero": round(float((w["stock"] <= 0.0).mean()), 3),
                "turnover_yr": round(float(w.diff().abs().sum(axis=1).sum() / (len(w) / 12.0)), 3),
            }
    out["diag"] = diag

    # 예측력 진단(판정 미사용): 다음 달 주식-채권, 5년 앞 주식 초과수익
    fwd1 = (d["r_stock"] - d["r_bond"]).shift(-1)
    r5 = ((1 + d["r_stock"]).rolling(60).apply(np.prod, raw=True).shift(-60) - 1)
    b5 = ((1 + d["r_bond"]).rolling(60).apply(np.prod, raw=True).shift(-60) - 1)
    fwd5 = r5 - b5
    pred: dict = {}
    for mode in ("EX", "R30"):
        f = z_series(d, mode)
        pred[f"{mode}_fwd1"] = ols_t(fwd1.loc[LO:HI], f.loc[LO:HI])
        pred[f"{mode}_fwd5"] = ols_t(fwd5.loc[LO:HI], f.loc[LO:HI])
    out["predictive"] = pred

    # 부트스트랩: ΔCalmar
    out["boot"] = {}
    for mode in ("EX", "R30"):
        for lam in LAMS:
            key = f"V_{mode}_{int(round(lam * 100)):03d}"
            out["boot"][key] = boot_calmar(series[key], series["C0L"], rng)

    # 강건성 R1 비용, R2 듀레이션은 r_bond 재계산이 필요해 별도 스크립트에서
    cost_tab: dict = {}
    for cb in (5.0, 10.0, 20.0):
        s = simulate(d, books["V_EX_035"], cost_bps=cb)
        cost_tab[f"{int(cb)}bp"] = {"V": metrics(s, LO, HI),
                                   "d_cagr": round(metrics(s, LO, HI)["cagr"] - base["main"]["cagr"], 2)}
        cost_tab[f"{int(cb)}bp"]["B0"] = metrics(simulate(d, books["B0"], cost_bps=cb), LO, HI)["cagr"]
    out["robust_cost"] = cost_tab

    # 판정
    s = tab["V_EX_035"]
    cond = {
        "c1_d_cagr_ge_0": bool(s["main"]["d_cagr_vs_c0l"] >= 0.0),
        "c2_d_mdd_gt_0": bool(s["main"]["d_mdd"] > 0.0),
        "c3_boot_calmar_p_lt_010": bool(out["boot"]["V_EX_035"]["p_le0"] < 0.10),
        "c4_both_halves_d_cagr_gt_0": bool(s["half_a"]["d_cagr_vs_c0l"] > 0 and s["half_b"]["d_cagr_vs_c0l"] > 0),
    }
    out["verdict"] = {"conditions": cond, "pass": bool(all(cond.values())),
                      "signs_of_other_cells": {
                          k: tab[k]["main"]["d_cagr_vs_c0l"]
                          for k in ("V_EX_070", "V_R30_035", "V_R30_070")}}

    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str),
                                      encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
