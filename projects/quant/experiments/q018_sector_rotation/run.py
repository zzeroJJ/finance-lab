"""q018 — 섹터·팩터 로테이션: 12업종 단면 모멘텀 틸트 판.

사전등록: projects/quant/prereg.md §q018_sector_rotation (커밋 먼저, 실행 나중).
실행: /home/rakazo/venv/bin/python run.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LO, HI = "1927-07-31", "2026-09-30"
HALF_A = ("1927-07-31", "1976-12-31")
HALF_B = ("1977-01-31", "2026-09-30")
POST = ("1999-01-31", "2026-09-30")
COST_BPS = 10.0
B1_COST_BPS = 5.0
SEED = 20261116
BLOCK = 24
BOOT = 2000
LOOKBACKS = (6, 12)
LAMS = (0.5, 1.0)
PRIMARY = (12, 0.5)
BORROW_SPREAD = 0.004
IND = ("nodur", "durbl", "manuf", "enrgy", "chems", "buseq", "telcm", "utils", "shops", "hlth", "money", "other")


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


def simulate(R: pd.DataFrame, w: pd.DataFrame, cost_bps: float, lo: str = LO, hi: str = HI) -> pd.Series:
    """w는 t월 말에 정해 t+1월 보유. 첫 유효 행 앞은 현금(수익 0)."""
    w = w.reindex(R.index).fillna(0.0)
    prev = w.shift(1).fillna(0.0)
    turn = (w - prev).abs().sum(axis=1).fillna(0.0)
    r = (prev * R.fillna(0.0)).sum(axis=1) - turn * cost_bps / 1e4
    return r.loc[lo:hi]


def momentum_z(R: pd.DataFrame, lookback: int) -> pd.DataFrame:
    """f = 단면 z. 12개월(또는 6개월) 누적수익을 그 달 단면 평균·표준편차로 표준화."""
    cum = (1 + R).rolling(lookback, min_periods=lookback).apply(np.prod, raw=True) - 1
    mu = cum.mean(axis=1)
    sd = cum.std(axis=1, ddof=1)
    return cum.sub(mu, axis=0).div(sd, axis=0)


def tilt_weights(f: pd.DataFrame, lam: float, cap: float = 1.5) -> pd.DataFrame:
    """w_i ∝ max(0, 1 + λ f_i), 합 1. 연속 틸트. 상한 cap은 정규화 뒤 적용하지 않는다(합 1 유지)."""
    raw = (1.0 + lam * f.clip(-cap, cap)).clip(lower=0.0)
    tot = raw.sum(axis=1)
    w = raw.div(tot.where(tot > 0), axis=0)
    return w.where(f.notna())


def exp_weights(f: pd.DataFrame, lam: float) -> pd.DataFrame:
    e = np.exp(lam * f.clip(-2.0, 2.0))
    return e.div(e.sum(axis=1), axis=0).where(f.notna())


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


def fama_macbeth(R: pd.DataFrame, f: pd.DataFrame) -> dict:
    """매월 단면 회귀: (다음 달 업종 수익 − 단면 평균) = a + b·f_i. b의 평균과 t."""
    nxt = R.shift(-1)
    yy = nxt.sub(nxt.mean(axis=1), axis=0)
    slopes, ns = [], 0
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
        ns += 1
    s = np.array(slopes)
    return {"months": int(ns), "mean_slope": round(float(s.mean()), 5),
            "t": round(float(s.mean() / (s.std(ddof=1) / np.sqrt(len(s)))), 2)}


def weights_trend(d: pd.DataFrame, w: int = 12) -> pd.DataFrame:
    """C0L — 12개월 SMA 추세 + EY 1.5배. q013~q017과 같은 계열."""
    sma = d["sp_price"].rolling(w, min_periods=w).mean()
    sig = (d["sp_price"] > sma).astype(float).where(sma.notna())
    stock = sig.shift(1)
    ey = 100.0 / d["cape"]
    cond = ((ey > d["gs10"]) & d["cape"].notna()).shift(1).fillna(False)
    stock = stock.where(~((stock > 0) & cond), 1.5)
    stock = stock.fillna(0.0)
    cash = -(stock - 1.0).clip(lower=0.0)
    bond = (1.0 - stock).clip(lower=0.0)
    return pd.DataFrame({"stock": stock, "bond": bond, "cash": cash}, index=stock.index)


def core_returns(d: pd.DataFrame) -> dict:
    trend = weights_trend(d)
    r_stock, r_bond, rf = d["r_stock"], d["r_bond"], d["rf"].fillna(0.0) / 100.0
    prev = trend.shift(1).fillna(0.0)
    turn = (trend - prev).abs().sum(axis=1).fillna(0.0)
    c0l = (prev["stock"] * r_stock + prev["bond"] * r_bond
           - (-prev["cash"]).clip(lower=0.0) * (rf + BORROW_SPREAD / 12.0)
           + prev["cash"].clip(lower=0.0) * 0.0)
    c0l = (c0l - turn * COST_BPS / 1e4).loc[LO:HI]
    b0 = r_stock.loc[LO:HI]
    wb1 = pd.DataFrame({"s": 0.6, "b": 0.4}, index=d.index)
    pb1 = wb1.shift(1).fillna({"s": 0.0, "b": 0.0})
    tb1 = (wb1 - pb1).abs().sum(axis=1).fillna(0.0)
    b1 = (pb1["s"] * r_stock + pb1["b"] * r_bond - tb1 * B1_COST_BPS / 1e4).loc[LO:HI]
    return {"B0": b0, "B1": b1, "C0L": c0l, "C0L_weights": trend}


def selftest(R: pd.DataFrame, rng) -> dict:
    """합성 자료: (a) 위양성 비율 (b) 효과 주입 검출률. 주 판정 칸만."""
    look, lam = PRIMARY
    mu = float(R.mean(axis=0).mean())
    sd = float(R.std(axis=0).mean())
    n, k = R.shape

    def run_once(rows: np.ndarray) -> dict:
        Rf = pd.DataFrame(rows, index=R.index, columns=R.columns)
        f = momentum_z(Rf, look)
        w = tilt_weights(f, lam)
        ew = pd.DataFrame(1.0 / k, index=R.index, columns=R.columns)
        rv = simulate(Rf, w, COST_BPS)
        rb = simulate(Rf, ew, COST_BPS)
        mv, mb = metrics(rv, LO, HI), metrics(rb, LO, HI)
        return {"d_calmar": mv["calmar"] - mb["calmar"], "d_cagr": mv["cagr"] - mb["cagr"]}

    fp = []
    for _ in range(100):
        fp.append(run_once(rng.normal(mu, sd, size=(n, k))))
    fpdf = pd.DataFrame(fp)
    false_pos = float(((fpdf["d_calmar"] >= 0.020) & (fpdf["d_cagr"] >= 0.0)).mean())

    power = {}
    for kappa in (0.005, 0.010, 0.020):
        hits = 0
        for _ in range(60):
            eps = rng.normal(mu, sd, size=(n, k))
            f = momentum_z(pd.DataFrame(eps, index=R.index, columns=R.columns), look)
            inj = eps.copy()
            fv = f.to_numpy()
            for t in range(1, n):
                if np.isfinite(fv[t - 1]).all():
                    inj[t] = inj[t] + kappa * fv[t - 1]
            res = run_once(inj)
            if res["d_calmar"] >= 0.020 and res["d_cagr"] >= 0.0:
                hits += 1
        power[f"kappa_{kappa:.3f}"] = round(hits / 60, 3)
    return {"false_positive_rate": round(false_pos, 3), "fp_d_calmar_median": round(float(fpdf["d_calmar"].median()), 4),
            "power_calmar_cagr": power, "reps_fp": 100, "reps_power": 60}


def main() -> int:
    rng = np.random.default_rng(SEED)
    d = load()
    cols = [f"r_{c}" for c in IND]
    R = d[cols].copy()
    R.columns = list(IND)
    R = R.loc[LO:HI]

    cores = core_returns(d)
    books: dict[str, pd.Series] = {k: cores[k] for k in ("B0", "B1", "C0L")}
    ew = pd.DataFrame(1.0 / len(IND), index=R.index, columns=R.columns)
    books["EW_S"] = simulate(R, ew, COST_BPS)
    fs, ws = {}, {}
    for look in LOOKBACKS:
        f = momentum_z(R, look)
        for lam in LAMS:
            key = f"S_L{look}_lam{int(round(lam * 100)):03d}"
            ws[key] = tilt_weights(f, lam)
            books[key] = simulate(R, ws[key], COST_BPS)
        fs[look] = f

    out: dict = {"id": "q018_sector_rotation", "prereg": "TBD",
                 "eval": {"main": [LO, HI], "half_a": list(HALF_A), "half_b": list(HALF_B), "post": list(POST)},
                 "cost_bps_oneway": COST_BPS, "b1_cost_bps": B1_COST_BPS,
                 "seed": SEED, "block_months": BLOCK, "boot_reps": BOOT,
                 "data": "FF 12_Industry_Portfolios_daily 가치가중(1926-07~2026-09) 월별 복리 + q015 캐시(FF Mkt-RF+RF, Shiller GS10·CAPE·주가)",
                 "sign_conv": "d_mdd = MDD(V) - MDD(EW_S). 양수가 낙폭 개선(%p)",
                 "signal": "f_i = 단면 z(업종 i의 6·12개월 누적수익), w_i ∝ max(0, 1+λ f_i), 합 1, 비용 편도 10bp"}

    tab: dict = {}
    for k, s in books.items():
        tab[k] = {"main": metrics(s, LO, HI), "half_a": metrics(s, *HALF_A),
                  "half_b": metrics(s, *HALF_B), "post": metrics(s, *POST)}
    base_ew, base_c0 = tab["EW_S"], tab["C0L"]
    for k in tab:
        for seg in ("main", "half_a", "half_b", "post"):
            if not tab[k][seg]:
                continue
            m, be, bc = tab[k][seg], base_ew[seg], base_c0[seg]
            m["d_cagr_vs_ew"] = round(m["cagr"] - be["cagr"], 2)
            m["d_mdd_vs_ew"] = round(m["mdd"] - be["mdd"], 2)
            m["d_calmar_vs_ew"] = round(m["calmar"] - be["calmar"], 3)
            m["d_cagr_vs_c0l"] = round(m["cagr"] - bc["cagr"], 2)
            m["d_mdd_vs_c0l"] = round(m["mdd"] - bc["mdd"], 2)
            m["d_calmar_vs_c0l"] = round(m["calmar"] - bc["calmar"], 3)
    out["table"] = tab

    main_key = f"S_L{PRIMARY[0]}_lam{int(round(PRIMARY[1] * 100)):03d}"
    out["main_key"] = main_key
    mv, ew_r = books[main_key], books["EW_S"]
    out["boot"] = {main_key: boot_calmar(mv, ew_r, rng)}
    for look in LOOKBACKS:
        for lam in LAMS:
            k = f"S_L{look}_lam{int(round(lam * 100)):03d}"
            if k != main_key:
                out["boot"][k] = boot_calmar(books[k], ew_r, rng)
    out["boot"]["half"] = {
        "A": boot_calmar(mv.loc[HALF_A[0]:HALF_A[1]], ew_r.loc[HALF_A[0]:HALF_A[1]], rng),
        "B": boot_calmar(mv.loc[HALF_B[0]:HALF_B[1]], ew_r.loc[HALF_B[0]:HALF_B[1]], rng)}

    f_main = fs[PRIMARY[0]]
    w_main = ws[main_key]
    turn = (w_main - w_main.shift(1)).abs().sum(axis=1).fillna(0.0)
    eff = 1.0 / (w_main ** 2).sum(axis=1)
    out["diag"] = {
        "turnover_yr": round(float(turn.mean() * 12), 3),
        "avg_effective_n": round(float(eff.mean()), 2),
        "share_f_ge_1": round(float((f_main.max(axis=1) >= 1.0).mean()), 3),
        "share_zero_weight": round(float((w_main <= 1e-9).sum().sum() / w_main.notna().sum().sum()), 3),
        "max_weight_mean": round(float(w_main.max(axis=1).mean()), 3),
        "ew_turnover_yr": round(float((ew - ew.shift(1)).abs().sum(axis=1).fillna(0.0).mean() * 12), 3),
    }

    # 기전: 단면 모멘텀 예측력 (Fama-MacBeth)
    out["mech"] = {"L6": fama_macbeth(R, fs[6]), "L12": fama_macbeth(R, fs[12])}
    # 산업별 평균 비중 (주 판정 칸)
    out["mech"]["avg_w_by_industry"] = {c: round(float(w_main[c].mean()), 3) for c in IND}

    # 강건성 (판정 미사용)
    rob: dict = {}
    for cb in (5.0, 10.0, 20.0):
        s = simulate(R, w_main, cb)
        m = metrics(s, LO, HI)
        rob[f"cost_{int(cb)}bp"] = {"calmar": m["calmar"], "cagr": m["cagr"], "mdd": m["mdd"],
                                    "d_calmar_vs_ew": round(m["calmar"] - base_ew["main"]["calmar"], 3)}
    for lam in (0.25, 1.5, -0.5):
        w = tilt_weights(fs[12], lam)
        s = simulate(R, w, COST_BPS)
        m = metrics(s, LO, HI)
        rob[f"lam_{lam:+.2f}"] = {"cagr": m["cagr"], "mdd": m["mdd"], "calmar": m["calmar"],
                                  "d_calmar_vs_ew": round(m["calmar"] - base_ew["main"]["calmar"], 3),
                                  "d_cagr_vs_ew": round(m["cagr"] - base_ew["main"]["cagr"], 2)}
    w_exp = exp_weights(fs[12], 0.5)
    m_exp = metrics(simulate(R, w_exp, COST_BPS), LO, HI)
    rob["exp_tilt_lam0.5"] = {"calmar": m_exp["calmar"], "cagr": m_exp["cagr"], "mdd": m_exp["mdd"],
                              "d_calmar_vs_ew": round(m_exp["calmar"] - base_ew["main"]["calmar"], 3)}
    # 6·12 혼합 점수
    f_mix = (fs[6].add(fs[12]) / 2.0)
    w_mix = tilt_weights(f_mix, 0.5)
    m_mix = metrics(simulate(R, w_mix, COST_BPS), LO, HI)
    rob["mix_6_12_lam0.5"] = {"calmar": m_mix["calmar"], "cagr": m_mix["cagr"], "mdd": m_mix["mdd"],
                              "d_calmar_vs_ew": round(m_mix["calmar"] - base_ew["main"]["calmar"], 3)}
    # 반대 방향(모멘텀 대신 반전)
    w_rev = tilt_weights(fs[12], -0.5)
    m_rev = metrics(simulate(R, w_rev, COST_BPS), LO, HI)
    rob["reverse_lam_m0.5"] = {"calmar": m_rev["calmar"], "cagr": m_rev["cagr"], "mdd": m_rev["mdd"],
                               "d_calmar_vs_ew": round(m_rev["calmar"] - base_ew["main"]["calmar"], 3)}
    # 보조 패널: 섹터 SPDR 11종 (1999-01~2026-09)
    etf_path = HERE / "data_etf.csv"
    if etf_path.exists():
        E = pd.read_csv(etf_path, index_col=0, parse_dates=True).loc[POST[0]:HI]
        E = E[[c for c in E.columns if E[c].notna().any()]]
        ew_e = pd.DataFrame(1.0 / E.shape[1], index=E.index, columns=E.columns)
        rob["etf_panel"] = {"months": int(len(E)), "industries": int(E.shape[1]),
                            "start": str(E.index[0].date()), "end": str(E.index[-1].date())}
        base_e = metrics(simulate(E, ew_e, COST_BPS), POST[0], HI)
        rob["etf_panel"]["ew"] = base_e
        for lam in LAMS:
            fe = momentum_z(E, 12)
            we = tilt_weights(fe, lam)
            me = metrics(simulate(E, we, COST_BPS), POST[0], HI)
            rob["etf_panel"][f"lam_{lam:.1f}"] = {
                "cagr": me["cagr"], "mdd": me["mdd"], "calmar": me["calmar"],
                "d_calmar_vs_ew": round(me["calmar"] - base_e["calmar"], 3),
                "d_cagr_vs_ew": round(me["cagr"] - base_e["cagr"], 2)}
    out["robust"] = rob

    # 최악 낙폭 구간
    eq = (1 + mv).cumprod()
    dd = eq / eq.cummax() - 1
    trough = dd.idxmin()
    peak = eq.loc[:trough].idxmax()
    out["worst_dd"] = {"peak": str(peak.date()), "trough": str(trough.date()),
                       "depth": round(float(dd.min()) * 100, 2),
                       "ew_same_window": metrics(ew_r.loc[peak:trough], peak.strftime("%Y-%m-%d"), trough.strftime("%Y-%m-%d"))}

    # 판정
    m, h = tab[main_key]["main"], tab[main_key]
    cond = {
        "c1_d_calmar_ge_0.020": bool((m["d_calmar_vs_ew"] or -9) >= 0.020),
        "c2_d_cagr_ge_0": bool((m["d_cagr_vs_ew"] or -9) >= 0.0),
        "c3_d_mdd_gt_0": bool((m["d_mdd_vs_ew"] or -9) > 0.0),
        "c4_boot_p_lt_0.10": bool(out["boot"][main_key]["p_le0"] < 0.10),
        "c5_halves_d_calmar_gt_0": bool(h["half_a"]["d_calmar_vs_ew"] > 0 and h["half_b"]["d_calmar_vs_ew"] > 0),
        "c6_beats_c0l": bool(m["calmar"] > base_c0["main"]["calmar"]),
    }
    out["verdict"] = {"conditions": cond, "pass": bool(all(cond.values())),
                      "n_conditions": len(cond), "n_met": int(sum(cond.values()))}
    out["selftest"] = selftest(R, rng)

    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print(json.dumps({k: out[k] for k in ("table", "boot", "diag", "mech", "robust", "worst_dd",
                                          "verdict", "selftest")}, ensure_ascii=False, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
