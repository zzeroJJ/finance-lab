"""q019 — 라이브 신호를 C0에 얹기: 업종 모멘텀 틸트 × VRP 게이트 (2×2, N=4).

사전등록: projects/quant/prereg.md §q019_live_overlay (3bb5829 계열, 실행 전 커밋).
실행: /home/rakazo/venv/bin/python run.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LO, HI = "2000-01-31", "2026-09-30"
HALF_A = ("2000-01-31", "2013-05-31")
HALF_B = ("2013-06-30", "2026-10-31")
LONG_LO = "1992-01-31"
COST_BPS = 10.0
B1_COST_BPS = 5.0
SEED = 20261117
BLOCK = 24
BOOT = 2000
LOOK = 12
LAM_S = 0.5
LAM_V = 0.35
MINP = 24
CAP = 1.5
BORROW = 0.004
C1_MIN = 0.020
SECTORS = ("XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY")
SCOLS = [f"r_{s}" for s in SECTORS]
JUDGE = "OV_TG"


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


def z_expanding(x: pd.Series, minp: int = MINP) -> pd.Series:
    mu = x.expanding(min_periods=minp).mean()
    sd = x.expanding(min_periods=minp).std()
    return (x - mu) / sd


def c0_weights(d: pd.DataFrame, w: int = 12) -> pd.DataFrame:
    sma = d["sp_price"].rolling(w, min_periods=w).mean()
    sig = (d["sp_price"] > sma).astype(float).where(sma.notna())
    base = sig.shift(1)
    ey = 100.0 / d["cape"]
    cond = ((ey > d["gs10"]) & d["cape"].notna()).shift(1).fillna(False)
    stock = base.where(~((base > 0) & cond), 1.5).fillna(0.0)
    return pd.DataFrame({"stock": stock}, index=d.index)


def mom_z(R: pd.DataFrame, look: int = LOOK) -> pd.DataFrame:
    cum = (1 + R).rolling(look, min_periods=look).apply(np.prod, raw=True) - 1
    mu = cum.mean(axis=1)
    sd = cum.std(axis=1, ddof=1)
    return cum.sub(mu, axis=0).div(sd, axis=0)


def tilt_w(f: pd.DataFrame, lam: float = LAM_S) -> pd.DataFrame:
    raw = (1.0 + lam * f.clip(-1.5, 1.5)).clip(lower=0.0)
    tot = raw.sum(axis=1)
    return raw.div(tot.where(tot > 0), axis=0).where(f.notna())


def apply_gate(m0: pd.Series, zv: pd.Series, lam: float = LAM_V) -> pd.Series:
    g = 1.0 + lam * zv.clip(-3, 3)
    return (m0 * g).clip(lower=0.0, upper=CAP)


def simulate(d: pd.DataFrame, stock: pd.Series, sleeve: pd.DataFrame | None = None,
             lo: str = LO, hi: str = HI, cost_bps: float = COST_BPS) -> pd.Series:
    stock = stock.reindex(d.index).clip(lower=0.0, upper=CAP)
    bond = (1.0 - stock).clip(lower=0.0)
    cash = -(stock - 1.0).clip(lower=0.0)
    if sleeve is None:
        r_eq = d["r_stock"]
        turn_sleeve = pd.Series(0.0, index=d.index)
    else:
        w = sleeve.reindex(d.index).shift(1)
        r_eq = (w * d[SCOLS]).sum(axis=1, min_count=1)
        mgross = pd.concat([stock, stock.shift(1)], axis=1).max(axis=1)
        turn_sleeve = (w - w.shift(1)).abs().sum(axis=1).fillna(0.0) * mgross.fillna(0.0)
    core = pd.concat([stock.rename("s"), bond.rename("b"), cash.rename("c")], axis=1)
    turn_core = core.diff().abs().sum(axis=1).fillna(0.0)
    r = stock * r_eq.fillna(0.0) + bond * d["r_bond"].fillna(0.0)
    r = r + cash.clip(lower=0.0) * d["r_cash"].fillna(0.0)
    r = r - (-cash).clip(lower=0.0) * (d["rf"].fillna(0.0) / 100.0 + BORROW / 12.0)
    r = r - (turn_core + turn_sleeve) * cost_bps / 1e4
    return r.loc[lo:hi]


def cagr_arr(x: np.ndarray) -> float:
    return float(np.prod(1 + x) ** (12.0 / len(x)) - 1) * 100


def mdd_arr(x: np.ndarray) -> float:
    eq = np.cumprod(1 + x)
    return float((eq / np.maximum.accumulate(eq) - 1).min()) * 100


def calmar_arr(x: np.ndarray) -> float:
    m = mdd_arr(x)
    return cagr_arr(x) / abs(m) if m else np.nan


def boot_pair(a: pd.Series, b: pd.Series, rng, block: int = BLOCK, reps: int = BOOT) -> dict:
    z = pd.concat([a, b], axis=1).dropna()
    xa, xb = z.iloc[:, 0].to_numpy(), z.iloc[:, 1].to_numpy()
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
            "sd": round(float(out.std(ddof=1)), 4),
            "mde": round(float(out.std(ddof=1) * 2.8), 3),
            "n_months": int(n)}


def ols_t(y: pd.Series, x: pd.Series) -> dict:
    z = pd.concat([y, x], axis=1).dropna()
    yv, xv = z.iloc[:, 0].to_numpy(dtype=float), z.iloc[:, 1].to_numpy(dtype=float)
    if len(yv) < 12:
        return {}
    xm = np.column_stack([np.ones(len(xv)), xv])
    beta, *_ = np.linalg.lstsq(xm, yv, rcond=None)
    resid = yv - xm @ beta
    s2 = resid @ resid / (len(yv) - 2)
    se = float(np.sqrt(s2 * np.linalg.inv(xm.T @ xm)[1, 1]))
    r2 = 1 - (resid @ resid) / float(((yv - yv.mean()) ** 2).sum())
    return {"slope": round(float(beta[1]), 5), "t": round(float(beta[1] / se), 2),
            "r2": round(float(r2), 4), "n": int(len(yv))}


def fama_macbeth(R: pd.DataFrame, f: pd.DataFrame) -> dict:
    nxt = R.shift(-1)
    yy = nxt.sub(nxt.mean(axis=1), axis=0)
    slopes = []
    for dt in f.index:
        if dt not in yy.index:
            continue
        yv = yy.loc[dt].to_numpy(dtype=float)
        xv = f.loc[dt].to_numpy(dtype=float)
        ok = np.isfinite(yv) & np.isfinite(xv)
        if ok.sum() < 8:
            continue
        beta, *_ = np.linalg.lstsq(np.column_stack([np.ones(ok.sum()), xv[ok]]), yv[ok], rcond=None)
        slopes.append(beta[1])
    s = np.array(slopes)
    return {"months": int(len(s)), "mean_slope": round(float(s.mean()), 5),
            "t": round(float(s.mean() / (s.std(ddof=1) / np.sqrt(len(s)))), 2)}


def rho1(x: pd.Series) -> float:
    x = x.dropna()
    return round(float(x.autocorr(1)), 3)


def nw_ratio(x: pd.Series, lag: int = 24) -> float:
    x = x.dropna().to_numpy()
    n = len(x)
    xc = x - x.mean()
    g0 = float(xc @ xc) / n
    var = g0
    for l in range(1, lag + 1):
        gl = float(xc[l:] @ xc[:-l]) / n
        var += 2 * (1 - l / (lag + 1)) * gl
    return round(float(np.sqrt(var / g0)), 3)


def self_test(R: pd.DataFrame, m0: pd.Series, zv: pd.Series, rng) -> dict:
    """합성 업종 수익으로 위양성률과 검출률. 게이트·C0 비중은 실제 값 유지."""
    mu = float(R.mean().mean())
    sd = float(R.std(axis=0).mean())
    n, k = R.shape
    look = LOOK

    def run_once(rows: np.ndarray) -> dict:
        Rf = pd.DataFrame(rows, index=R.index, columns=R.columns)
        f = mom_z(Rf, look)
        w = tilt_w(f, LAM_S)
        w.columns = SCOLS
        m = apply_gate(m0, zv)
        rv = simulate(d_glob, m, w)
        rb = C0L_JUDGE
        mv = metrics(rv, LO, HI)
        mb = metrics(rb, LO, HI)
        return {"d_calmar": mv["calmar"] - mb["calmar"], "d_cagr": mv["cagr"] - mb["cagr"]}

    fp = pd.DataFrame([run_once(rng.normal(mu, sd, size=(n, k))) for _ in range(100)])
    power = {}
    for kappa in (0.005, 0.010, 0.020):
        hits = 0
        for _ in range(60):
            eps = rng.normal(mu, sd, size=(n, k))
            f = mom_z(pd.DataFrame(eps, index=R.index, columns=R.columns), look)
            inj = eps.copy()
            fv = f.to_numpy()
            for t in range(1, n):
                if np.isfinite(fv[t - 1]).all():
                    inj[t] = inj[t] + kappa * fv[t - 1]
            res = run_once(inj)
            if res["d_calmar"] >= C1_MIN and res["d_cagr"] >= 0:
                hits += 1
        power[f"kappa_{kappa:.3f}"] = round(hits / 60, 3)
    return {"false_positive_rate": round(float(((fp["d_calmar"] >= C1_MIN) & (fp["d_cagr"] >= 0)).mean()), 3),
            "fp_median_d_calmar": round(float(fp["d_calmar"].median()), 4),
            "power": power, "reps_fp": 100, "reps_power": 60}


C0L_JUDGE = None
c0_stock_mean = None
funding = None
d_glob = None


def main() -> int:
    global C0L_JUDGE, c0_stock_mean, funding, d_glob
    rng = np.random.default_rng(SEED)
    d = load()
    d_glob = d
    RALL = d[SCOLS].copy()
    RALL.columns = list(SECTORS)
    R = RALL.loc[LO:HI]

    m0 = c0_weights(d)["stock"]
    c0_r = simulate(d, m0)
    funding = d["rf"].fillna(0.0) / 100.0 + BORROW / 12.0
    c0_stock_mean = float(m0.loc[LO:HI].mean())

    b0 = d["r_stock"].loc[LO:HI]
    wb1 = d["r_stock"] * 0.6 + d["r_bond"] * 0.4
    b1 = (wb1 - (pd.Series(0.6, index=d.index).diff().abs().fillna(0.0)
                 + pd.Series(0.4, index=d.index).diff().abs().fillna(0.0)) * B1_COST_BPS / 1e4).loc[LO:HI]

    f = mom_z(RALL, LOOK)
    ws = tilt_w(f, LAM_S)
    ws.columns = SCOLS
    zv = z_expanding(d["vrp"])
    zv_a = zv.shift(1)

    books: dict[str, pd.Series] = {"C0": c0_r.loc[LO:HI], "B0": b0, "B1": b1}
    books["OV_T"] = simulate(d, m0, ws)
    books["OV_G"] = simulate(d, apply_gate(m0, zv_a), None)
    books["OV_TG"] = simulate(d, apply_gate(m0, zv_a), ws)
    ew = pd.DataFrame(1.0 / len(SECTORS), index=d.index, columns=SCOLS)
    books["EW_S"] = simulate(d, m0, ew)

    stocks = {"C0": m0, "OV_T": m0, "OV_G": apply_gate(m0, zv_a), "OV_TG": apply_gate(m0, zv_a),
              "EW_S": m0}
    c0l_map: dict[str, pd.Series] = {}
    k_map: dict[str, float] = {}
    for key, st in stocks.items():
        k = float(st.loc[LO:HI].mean()) / c0_stock_mean
        c0l_map[key] = c0_r.loc[LO:HI] + (k - 1.0) * (c0_r.loc[LO:HI] - funding.loc[LO:HI])
        k_map[key] = round(k, 4)
    C0L_JUDGE = c0l_map[JUDGE]

    out: dict = {"id": "q019_live_overlay", "prereg": "TBD",
                 "eval": {"main": [LO, HI], "half_a": list(HALF_A), "half_b": list(HALF_B),
                          "gate_long": [LONG_LO, HI]},
                 "cost_bps_oneway": COST_BPS, "b1_cost_bps": B1_COST_BPS,
                 "seed": SEED, "block_months": BLOCK, "boot_reps": BOOT,
                 "grid": {"lam_s": LAM_S, "lam_v": LAM_V, "lookback": LOOK, "z_minp": MINP, "cap": CAP},
                 "data": ("sector_spdr_1d_20261113(9종 조정종가) + cboe_vix_history(VIX) "
                          "+ sp500_yahoo_1d(^GSPC) + q015 캐시(주식·채권·현금 월별, Shiller GS10·CAPE)"),
                 "sign_conv": "d_calmar = Calmar(V) - Calmar(C0L); d_mdd = MDD(V) - MDD(C0L). 양수가 개선",
                 "judge_cell": JUDGE,
                 "books": {}, "c0l": {}, "judge": {}, "robust": {}, "diag": {}, "mech": {}, "selftest": {}}

    for key, r in books.items():
        out["books"][key] = metrics(r, LO, HI)
    for key in stocks:
        out["c0l"][key] = {"k": k_map[key], "metrics": metrics(c0l_map[key], LO, HI)}
    out["books"]["C0L_TG"] = metrics(c0l_map[JUDGE], LO, HI)

    # 판정
    mv = metrics(books[JUDGE], LO, HI)
    mb = metrics(c0l_map[JUDGE], LO, HI)
    boot = boot_pair(books[JUDGE], c0l_map[JUDGE], rng)
    halves = {}
    for tag, (a, b) in {"a": HALF_A, "b": HALF_B}.items():
        ma, mbb = metrics(books[JUDGE], a, b), metrics(c0l_map[JUDGE], a, b)
        halves[tag] = {"v": ma, "base": mbb,
                       "d_calmar": round(ma["calmar"] - mbb["calmar"], 3),
                       "d_cagr": round(ma["cagr"] - mbb["cagr"], 2),
                       "d_mdd": round(ma["mdd"] - mbb["mdd"], 2)}
    conds = {
        "c1_d_calmar_ge_0020": round(mv["calmar"] - mb["calmar"], 3) >= C1_MIN,
        "c2_d_cagr_ge_0": round(mv["cagr"] - mb["cagr"], 2) >= 0.0,
        "c3_d_mdd_gt_0": round(mv["mdd"] - mb["mdd"], 2) > 0.0,
        "c4_boot_p_lt_010": boot["p_le0"] < 0.10,
        "c5_halves_both_positive": halves["a"]["d_calmar"] > 0 and halves["b"]["d_calmar"] > 0,
    }
    out["judge"] = {"cell": JUDGE, "v": mv, "base": mb,
                    "d_calmar": round(mv["calmar"] - mb["calmar"], 3),
                    "d_cagr": round(mv["cagr"] - mb["cagr"], 2),
                    "d_mdd": round(mv["mdd"] - mb["mdd"], 2),
                    "boot": boot, "halves": halves, "conditions": conds,
                    "verdict": "통과" if all(conds.values()) else "미입증"}

    for key in ("OV_T", "OV_G", "EW_S"):
        m = metrics(books[key], LO, HI)
        b = metrics(c0l_map[key], LO, HI)
        out["books"][key]["d_calmar_vs_c0l"] = round(m["calmar"] - b["calmar"], 3)
        out["books"][key]["d_cagr_vs_c0l"] = round(m["cagr"] - b["cagr"], 2)
        out["books"][key]["d_mdd_vs_c0l"] = round(m["mdd"] - b["mdd"], 2)
        out["books"][key]["d_calmar_vs_c0"] = round(m["calmar"] - c0_r.loc[LO:HI].pipe(lambda s: metrics(s, LO, HI)["calmar"]), 3)

    # 강건성
    rob: dict = {}
    for cb in (5.0, 20.0):
        rv = simulate(d, apply_gate(m0, zv_a), ws, cost_bps=cb)
        rob[f"cost_{int(cb)}bp"] = metrics(rv, LO, HI)
    rob["cost_5bp"]["d_calmar_vs_c0l"] = round(metrics(simulate(d, apply_gate(m0, zv_a), ws, cost_bps=5.0), LO, HI)["calmar"] - metrics(c0l_map[JUDGE], LO, HI)["calmar"], 3)
    rob["cost_20bp"]["d_calmar_vs_c0l"] = round(metrics(simulate(d, apply_gate(m0, zv_a), ws, cost_bps=20.0), LO, HI)["calmar"] - metrics(c0l_map[JUDGE], LO, HI)["calmar"], 3)
    for lam_s in (0.25, 1.0):
        w2 = tilt_w(f, lam_s)
        w2.columns = SCOLS
        m = metrics(simulate(d, apply_gate(m0, zv_a), w2), LO, HI)
        rob[f"lam_s_{lam_s}"] = m
        rob[f"lam_s_{lam_s}"]["d_calmar_vs_c0l"] = round(m["calmar"] - metrics(c0l_map[JUDGE], LO, HI)["calmar"], 3)
    for lam_v in (0.70,):
        mm = apply_gate(m0, zv_a, lam_v)
        rv = simulate(d, mm, ws)
        k = float(mm.loc[LO:HI].mean()) / c0_stock_mean
        base = c0_r.loc[LO:HI] + (k - 1.0) * (c0_r.loc[LO:HI] - funding.loc[LO:HI])
        rob[f"lam_v_{lam_v}"] = metrics(rv, LO, HI)
        rob[f"lam_v_{lam_v}"]["k"] = round(k, 3)
        rob[f"lam_v_{lam_v}"]["d_calmar_vs_c0l"] = round(metrics(rv, LO, HI)["calmar"] - metrics(base, LO, HI)["calmar"], 3)
    # 게이트만 장기 표본
    g_long = simulate(d, apply_gate(m0, zv_a), None, lo=LONG_LO, hi=HI)
    k_long = float(apply_gate(m0, zv_a).loc[LONG_LO:HI].mean()) / float(m0.loc[LONG_LO:HI].mean())
    c0_full = simulate(d, m0, lo=LONG_LO, hi=HI)
    base_long = c0_full + (k_long - 1.0) * (c0_full - funding.loc[LONG_LO:HI])
    rob["gate_only_long"] = {"v": metrics(g_long, LONG_LO, HI), "base": metrics(base_long, LONG_LO, HI),
                             "d_calmar_vs_c0l": round(metrics(g_long, LONG_LO, HI)["calmar"] - metrics(base_long, LONG_LO, HI)["calmar"], 3),
                             "d_cagr_vs_c0l": round(metrics(g_long, LONG_LO, HI)["cagr"] - metrics(base_long, LONG_LO, HI)["cagr"], 2),
                             "k": round(k_long, 3)}
    # 틸트 대 동일가중
    mt, me = metrics(books["OV_T"], LO, HI), metrics(books["EW_S"], LO, HI)
    rob["tilt_vs_ew"] = {"d_calmar": round(mt["calmar"] - me["calmar"], 3),
                         "d_cagr": round(mt["cagr"] - me["cagr"], 2),
                         "d_mdd": round(mt["mdd"] - me["mdd"], 2)}
    # 후반부만
    late = ("2013-06-30", HI)
    rob["late_only_tg"] = {"v": metrics(books["OV_TG"], *late), "base": metrics(c0l_map[JUDGE], *late)}
    rob["late_only_tg"]["d_calmar"] = round(rob["late_only_tg"]["v"]["calmar"] - rob["late_only_tg"]["base"]["calmar"], 3)
    out["robust"] = rob

    # 진단
    m_tg = apply_gate(m0, zv_a)
    wgt = ws.reindex(d.index)
    eff_n = 1.0 / (wgt ** 2).sum(axis=1)
    out["diag"] = {
        "avg_stock_c0": round(float(m0.loc[LO:HI].mean()), 3),
        "avg_stock_tg": round(float(m_tg.loc[LO:HI].mean()), 3),
        "lev_share_c0": round(float((m0.loc[LO:HI] > 1.0).mean()), 3),
        "lev_share_tg": round(float((m_tg.loc[LO:HI] > 1.0).mean()), 3),
        "zero_share_tg": round(float((m_tg.loc[LO:HI] <= 0.0).mean()), 3),
        "eff_n_mean": round(float(eff_n.loc[LO:HI].mean()), 2),
        "max_w_mean": round(float(wgt.loc[LO:HI].max(axis=1).mean()), 3),
        "tilt_month_share": round(float((f.loc[LO:HI].max(axis=1) >= 1.0).mean()), 3),
        "gate_month_share": round(float((zv.loc[LO:HI] >= 1.0).mean()), 3),
        "turnover_yr_c0": round(float(pd.concat([m0.rename("s"), (1 - m0).clip(lower=0).rename("b"), (-(m0 - 1)).clip(lower=0).rename("c")], axis=1).loc[LO:HI].diff().abs().sum(axis=1).mean() * 12), 2),
        "turnover_yr_tg": round(float(pd.concat([m_tg.rename("s"), (1 - m_tg).clip(lower=0).rename("b"), (-(m_tg - 1)).clip(lower=0).rename("c")], axis=1).loc[LO:HI].diff().abs().sum(axis=1).mean() * 12), 2),
        "turnover_yr_sleeve": round(float((wgt - wgt.shift(1)).abs().sum(axis=1).loc[LO:HI].mean() * 12), 2),
        "rho1_judge": rho1(books[JUDGE]),
        "rho1_c0l": rho1(c0l_map[JUDGE]),
        "nw_ratio_judge": nw_ratio(books[JUDGE]),
        "nw_ratio_c0l": nw_ratio(c0l_map[JUDGE]),
    }
    # 낙폭 구간
    eq = (1 + books[JUDGE]).cumprod()
    dd = eq / eq.cummax() - 1
    trough = dd.idxmin()
    peak = eq.loc[:trough].idxmax()
    out["diag"]["worst_dd"] = {"peak": str(peak.date()), "trough": str(trough.date()),
                              "dd": round(float(dd.min()) * 100, 2),
                              "c0l_same": round(float(((1 + c0l_map[JUDGE].loc[peak:trough]).cumprod().iloc[-1] - 1) * 100), 2)}

    # 기전
    out["mech"] = {
        "tilt_next_month_sector": fama_macbeth(R, f),
        "gate_next_month_equity_excess": ols_t((d["r_stock"] - d["r_bond"]).loc[LO:HI], zv_a.loc[LO:HI]),
    }

    out["selftest"] = self_test(R, m0, zv_a, rng)

    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps({k: out[k] for k in ("judge",)}, ensure_ascii=False, indent=1))
    print(json.dumps(out["books"], ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
