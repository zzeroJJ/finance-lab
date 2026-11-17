"""q017 — 신용 스프레드 코어: Baa−10년 스프레드 z로 주식 비중을 정하는 판.

사전등록: projects/quant/prereg.md §q017_credit_spread (커밋 91c2c87, 실행 나중).
실행: /home/rakazo/venv/bin/python run.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LO, HI = "1929-01-31", "2026-08-31"
HALF_A = ("1929-01-31", "1977-10-31")
HALF_B = ("1977-11-30", "2026-08-31")
R360_LO = "1949-01-31"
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
    return pd.read_csv(HERE / "data_monthly.csv", index_col=0, parse_dates=True)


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
    lg = np.log(d["cspread"].dropna())
    if mode == "EX":
        mu = lg.expanding(min_periods=MINP).mean()
        sd = lg.expanding(min_periods=MINP).std()
    elif mode == "R360":
        mu = lg.rolling(ROLL, min_periods=ROLL).mean()
        sd = lg.rolling(ROLL, min_periods=ROLL).std()
    else:
        raise ValueError(mode)
    return ((lg - mu) / sd).reindex(d.index)


def _bonds_cash(stock: pd.Series) -> pd.DataFrame:
    stock = stock.clip(lower=0.0, upper=1.5)
    cash = -(stock - 1.0).clip(lower=0.0)
    bond = (1.0 - stock).clip(lower=0.0)
    return pd.DataFrame({"stock": stock, "bond": bond, "cash": cash}, index=stock.index)


def weights_trend(d: pd.DataFrame, w: int = 12, ey_lev: bool = True) -> pd.DataFrame:
    sma = d["sp_price"].rolling(w, min_periods=w).mean()
    sig = (d["sp_price"] > sma).astype(float).where(sma.notna())
    stock = sig.shift(1)
    if ey_lev:
        ey = 100.0 / d["cape"]
        cond = ((ey > d["gs10"]) & d["cape"].notna()).shift(1).fillna(False)
        stock = stock.where(~((stock > 0) & cond), 1.5)
    return _bonds_cash(stock.fillna(0.0))


def weights_credit(d: pd.DataFrame, mode: str, lam: float, cap: float = 1.5):
    f = z_series(d, mode)
    w = (1.0 + lam * f).clip(lower=0.0, upper=cap)
    w = w.where(f.notna()).shift(1)
    return _bonds_cash(w), f.shift(1)


def weights_fixed(stock_frac: float) -> dict:
    return {"stock": stock_frac, "bond": 1.0 - stock_frac, "cash": 0.0}


def simulate(d: pd.DataFrame, wdf, lo: str = LO, hi: str = HI,
             cost_bps: float = COST_BPS, borrow_spread: float = 0.0) -> pd.Series:
    if isinstance(wdf, dict):
        wdf = pd.DataFrame([wdf], index=d.index).ffill()
    w = wdf.reindex(d.index).ffill().fillna({"stock": 0.0, "bond": 0.0, "cash": 0.0})
    prev = w.shift(1).fillna(0.0)
    turn = (w - prev).abs().sum(axis=1).fillna(0.0)
    r = w["stock"] * d["r_stock"] + w["bond"] * d["r_bond"]
    r = r + w["cash"].clip(lower=0.0) * d["r_cash"].fillna(0.0)
    r = r - (-w["cash"]).clip(lower=0.0) * (d["rf"].fillna(0.0) / 100.0 + borrow_spread / 12.0)
    return (r - turn * cost_bps / 1e4).loc[lo:hi]


def cagr_arr(x: np.ndarray) -> float:
    return float(np.prod(1 + x) ** (12.0 / len(x)) - 1) * 100


def mdd_arr(x: np.ndarray) -> float:
    eq = np.cumprod(1 + x)
    return float((eq / np.maximum.accumulate(eq) - 1).min()) * 100


def calmar_arr(x: np.ndarray) -> float:
    m = mdd_arr(x)
    return cagr_arr(x) / abs(m) if m else np.nan


def boot_calmar(a: pd.Series, b: pd.Series, rng, block: int = BLOCK, reps: int = BOOT) -> dict:
    xa, xb = a.to_numpy(), b.to_numpy()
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
            "q95": round(float(np.quantile(out, 0.95)), 4),
            "n_months": int(n)}


def ols_t(y: pd.Series, x: pd.Series) -> dict:
    z = pd.concat([y, x], axis=1).dropna()
    yv, xv = z.iloc[:, 0].to_numpy(), z.iloc[:, 1].to_numpy()
    if len(yv) < 12:
        return {}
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
    out: dict = {"id": "q017_credit_spread", "prereg": "91c2c87",
                 "eval": {"main": [LO, HI], "half_a": list(HALF_A), "half_b": list(HALF_B),
                          "r360": [R360_LO, HI], "post": list(POST)},
                 "cost_bps_oneway": COST_BPS, "seed": SEED, "block_months": BLOCK, "boot_reps": BOOT,
                 "data": "FRED BAA(1919-01~) 월별 + Shiller GS10/CAPE/주가 + FF Mkt-RF/RF, 채권은 GS10 par 10년 근사",
                 "sign_conv": "d_mdd = MDD(V) - MDD(C0L). 양수가 낙폭 개선(%p)",
                 "signal": "CS = BAA - GS10, f = log CS 확장창 z (최소 120개월) / 360개월 롤링"}

    trend = weights_trend(d, 12)
    books: dict = {"B0": weights_fixed(1.0), "B1": weights_fixed(0.6), "C0L": trend}
    fseries: dict = {}
    for mode in ("EX", "R360"):
        for lam in LAMS:
            key = f"C_{mode}_{int(round(lam * 100)):03d}"
            w, f = weights_credit(d, mode, lam)
            books[key] = w
            fseries[key] = f
    books["C_nolev"], _ = weights_credit(d, "EX", 0.35, cap=1.0)

    series = {k: simulate(d, v, borrow_spread=BORROW_SPREAD if k.startswith("C_") else 0.0,
                          lo=(R360_LO if k.startswith("C_R360") else LO))
              for k, v in books.items()}

    tab: dict = {}
    for k, s in series.items():
        lo_k = R360_LO if k.startswith("C_R360") else LO
        tab[k] = {"main": metrics(s, lo_k, HI), "half_a": metrics(s, *HALF_A),
                  "half_b": metrics(s, *HALF_B), "post": metrics(s, *POST),
                  "r360": metrics(s, R360_LO, HI)}
    base = tab["C0L"]
    for k in tab:
        for seg in ("main", "half_a", "half_b", "post", "r360"):
            if not tab[k][seg]:
                continue
            b_ref = base["r360"] if (seg == "main" and k.startswith("C_R360")) else base[seg]
            tab[k][seg]["d_cagr_vs_c0l"] = round(tab[k][seg]["cagr"] - b_ref["cagr"], 2)
            tab[k][seg]["d_cagr_vs_b0"] = round(tab[k][seg]["cagr"] - tab["B0"][seg]["cagr"], 2)
            if seg == "main" and k.startswith("C_R360"):
                tab[k][seg]["d_cagr_vs_b0"] = round(tab[k][seg]["cagr"] - tab["B0"]["r360"]["cagr"], 2)
            tab[k][seg]["d_mdd_vs_c0l"] = round(tab[k][seg]["mdd"] - b_ref["mdd"], 2)
            tab[k][seg]["d_calmar_vs_c0l"] = round(tab[k][seg]["calmar"] - b_ref["calmar"], 3)
    out["table"] = tab

    main_key = "C_EX_035"
    a = series[main_key].loc[LO:HI]
    b = series["C0L"].loc[LO:HI]
    out["boot"] = {main_key: boot_calmar(a, b, rng)}
    for k in ("C_EX_070", "C_R360_035", "C_R360_070"):
        lo = R360_LO if k.startswith("C_R360") else LO
        out["boot"][k] = boot_calmar(series[k].loc[lo:HI], series["C0L"].loc[lo:HI], rng)

    out["boot"]["half"] = {
        "A": boot_calmar(series[main_key].loc[HALF_A[0]:HALF_A[1]], series["C0L"].loc[HALF_A[0]:HALF_A[1]], rng),
        "B": boot_calmar(series[main_key].loc[HALF_B[0]:HALF_B[1]], series["C0L"].loc[HALF_B[0]:HALF_B[1]], rng)}

    # 진단
    diag: dict = {"C0L": {"avg_stock_w": round(float(trend.loc[LO:HI, "stock"].mean()), 3)}}
    for mode in ("EX", "R360"):
        for lam in LAMS:
            key = f"C_{mode}_{int(round(lam * 100)):03d}"
            lo = R360_LO if mode == "R360" else LO
            w = books[key].loc[lo:HI]
            f = fseries[key].loc[lo:HI]
            turn = (w - w.shift(1)).abs().sum(axis=1).fillna(0.0)
            diag[key] = {"window": [lo, HI],
                         "avg_stock_w": round(float(w["stock"].mean()), 3),
                         "share_f_ge_1": round(float((f >= 1.0).mean()), 3),
                         "share_f_ge_2": round(float((f >= 2.0).mean()), 3),
                         "share_f_le_m1": round(float((f <= -1.0).mean()), 3),
                         "share_lev": round(float((w["stock"] > 1.0).mean()), 3),
                         "share_zero": round(float((w["stock"] <= 0.0).mean()), 3),
                         "turnover_yr": round(float(turn.mean() * 12), 3)}
    out["diag"] = diag

    # 예측력: f(EX)를 다음 달 초과수익, 12개월 앞 누적 초과수익에 회귀
    exc = (d["r_stock"] - d["r_bond"]).reindex(d.index)
    f_ex = fseries["C_EX_035"]
    out["predict"] = {}
    for h in (1, 12):
        y = exc[::-1].rolling(h).sum()[::-1].shift(-h + 1) if h > 1 else exc.shift(-1)
        y = y.reindex(d.index)
        out["predict"][f"exc_{h}m"] = ols_t(y.loc[LO:HI], f_ex.loc[LO:HI])
    out["predict"]["corr_cs_vs_next_exc"] = round(float(np.corrcoef(
        d["cspread"].loc[LO:HI].shift(1).dropna().to_numpy(),
        exc.loc[LO:HI].reindex(d["cspread"].loc[LO:HI].shift(1).dropna().index).to_numpy())[0, 1]), 4)

    # 강건성 (판정 미사용)
    rob: dict = {}
    for cb in (5.0, 10.0, 20.0):
        s_m = simulate(d, books[main_key], borrow_spread=BORROW_SPREAD, cost_bps=cb)
        s_c = simulate(d, trend, cost_bps=cb)
        m1, m0 = metrics(s_m, LO, HI), metrics(s_c, LO, HI)
        rob[f"cost_{int(cb)}bp"] = {"calmar": m1["calmar"], "d_calmar": round(m1["calmar"] - m0["calmar"], 3),
                                    "cagr": m1["cagr"], "mdd": m1["mdd"]}
    for lam in (0.20, 0.50, -0.35):
        w, _ = weights_credit(d, "EX", lam)
        s = simulate(d, w, borrow_spread=BORROW_SPREAD)
        m1 = metrics(s, LO, HI)
        rob[f"lam_{lam:+.2f}"] = {"cagr": m1["cagr"], "mdd": m1["mdd"], "calmar": m1["calmar"],
                                  "d_calmar": round(m1["calmar"] - base["main"]["calmar"], 3),
                                  "d_cagr": round(m1["cagr"] - base["main"]["cagr"], 2)}
    # 기준선 민감도: SMA만 (EY 레버리지 없음)
    trend_sma = weights_trend(d, 12, ey_lev=False)
    s_sma = simulate(d, trend_sma)
    m_sma = metrics(s_sma, LO, HI)
    rob["c0_sma_only"] = {"cagr": m_sma["cagr"], "mdd": m_sma["mdd"], "calmar": m_sma["calmar"],
                          "d_calmar_vs_c0l": round(m_sma["calmar"] - base["main"]["calmar"], 3)}
    out["robust"] = rob

    # 발동월 조건부 성과: f>=2 구간과 f<=-1 구간의 다음 달 초과수익
    cond: dict = {}
    for label, mask in (("f_ge_2", f_ex >= 2.0), ("f_le_m1", f_ex <= -1.0), ("all", f_ex.notna())):
        idx = mask.reindex(d.index).fillna(False).loc[LO:HI]
        sub = exc.loc[LO:HI][idx]
        cond[label] = {"months": int(len(sub)),
                       "mean_exc_m": round(float(sub.mean()) * 100, 3) if len(sub) else None}
    out["conditional"] = cond

    # 최악 낙폭 구간 (주 판정 칸)
    eq = (1 + a).cumprod()
    dd = eq / eq.cummax() - 1
    trough = dd.idxmin()
    peak = eq.loc[:trough].idxmax()
    out["worst_dd"] = {"peak": str(peak.date()), "trough": str(trough.date()),
                       "depth": round(float(dd.min()) * 100, 2)}
    wmain = books[main_key].loc[LO:HI, "stock"]
    out["worst_dd"]["avg_stock_w_in_dd"] = round(float(wmain.loc[peak:trough].mean()), 3)
    out["worst_dd"]["c0l_same"] = {"peak": str((1 + b).cumprod().loc[:trough].idxmax().date()),
                                   "mdd": metrics(b, LO, HI)["mdd"]}

    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print(json.dumps({k: out[k] for k in ("table", "boot", "diag", "predict", "robust",
                                          "conditional", "worst_dd")}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
