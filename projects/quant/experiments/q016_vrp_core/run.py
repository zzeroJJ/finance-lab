"""q016 — 분산위험프리미엄 코어: 내재분산과 실현분산의 격차로 주식 비중을 정하는 판.

사전등록: projects/quant/prereg.md §q016_vrp_core (커밋 e2b2a35 먼저, 실행 나중).
실행: /home/rakazo/venv/bin/python run.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LO, HI = "1992-01-31", "2026-08-31"
HALF_A = ("1992-01-31", "2009-04-30")
HALF_B = ("2009-05-31", "2026-08-31")
COST_BPS = 10.0
SEED = 20261116
BLOCK = 24
BOOT = 2000
MINP = 24
LAMS = (0.35, 0.70)
RVW = (21, 63)
BORROW_SPREAD = 0.004
JUDGE = "V_R21_035"
C1_MIN = 0.020


def load() -> pd.DataFrame:
    return pd.read_csv(HERE / "data_signal.csv", index_col=0, parse_dates=True)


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


def _split(stock: pd.Series) -> pd.DataFrame:
    stock = stock.clip(lower=0.0, upper=1.5)
    cash = -(stock - 1.0).clip(lower=0.0)
    bond = (1.0 - stock).clip(lower=0.0)
    return pd.DataFrame({"stock": stock, "bond": bond, "cash": cash}, index=stock.index)


def weights_c0l(d: pd.DataFrame, w: int = 12) -> pd.DataFrame:
    sma = d["sp_price"].rolling(w, min_periods=w).mean()
    sig = (d["sp_price"] > sma).astype(float).where(sma.notna())
    base = sig.shift(1)
    ey = 100.0 / d["cape"]
    cond = ((ey > d["gs10"]) & d["cape"].notna()).shift(1).fillna(False)
    stock = base.copy()
    stock = stock.where(~((stock > 0) & cond), 1.5)
    return _split(stock.fillna(0.0))


def weights_c0sma(d: pd.DataFrame, w: int = 12) -> pd.DataFrame:
    sma = d["sp_price"].rolling(w, min_periods=w).mean()
    sig = (d["sp_price"] > sma).astype(float).where(sma.notna())
    return _split(sig.shift(1))


def weights_vrp(d: pd.DataFrame, rw: int, lam: float, cap: float = 1.5) -> tuple[pd.DataFrame, pd.Series]:
    col = f"vrp{rw}"
    f = z_expanding(d[col])
    m = (1.0 + lam * f).clip(lower=0.0, upper=cap)
    m = m.where(f.notna()).shift(1)
    return _split(m), f.shift(1)


def simulate(d: pd.DataFrame, wdf: pd.DataFrame | dict, lo: str = LO, hi: str = HI,
             cost_bps: float = COST_BPS, borrow_spread: float = 0.0) -> pd.Series:
    if isinstance(wdf, dict):
        wdf = pd.DataFrame([wdf], index=d.index).ffill()
    w = wdf.reindex(d.index).ffill()
    prev = w.shift(1)
    turn = (w - prev).abs().sum(axis=1)
    turn = turn.fillna(0.0).where(w["stock"].notna(), 0.0)
    r = w["stock"] * d["r_stock"] + w["bond"] * d["r_bond"]
    r = r + w["cash"].clip(lower=0.0) * d["r_cash"].fillna(0.0)
    r = r - (-w["cash"]).clip(lower=0.0) * (d["rf"].fillna(0.0) / 100.0 + borrow_spread / 12.0)
    r = r - turn * cost_bps / 1e4
    return r.loc[lo:hi]


def cagr_arr(x: np.ndarray) -> float:
    return float(np.prod(1 + x) ** (12.0 / len(x)) - 1) * 100


def mdd_arr(x: np.ndarray) -> float:
    eq = np.cumprod(1 + x)
    return float((eq / np.maximum.accumulate(eq) - 1).min()) * 100


def calmar_arr(x: np.ndarray) -> float:
    m = mdd_arr(x)
    return cagr_arr(x) / abs(m) if m else np.nan


def boot_pair(a: pd.Series, b: pd.Series, rng) -> dict:
    z = pd.concat([a, b], axis=1).dropna()
    xa = z.iloc[:, 0].to_numpy()
    xb = z.iloc[:, 1].to_numpy()
    n = len(xa)
    nb = int(np.ceil(n / BLOCK))
    out = np.empty(BOOT)
    for i in range(BOOT):
        s = rng.integers(0, n - BLOCK + 1, nb)
        idx = np.concatenate([np.arange(j, j + BLOCK) for j in s])[:n]
        out[i] = calmar_arr(xa[idx]) - calmar_arr(xb[idx])
    return {"p_le0": round(float(np.mean(out <= 0)), 4),
            "p_le_neg_c1": round(float(np.mean(out < C1_MIN)), 4),
            "median": round(float(np.median(out)), 4),
            "q05": round(float(np.quantile(out, 0.05)), 4),
            "q95": round(float(np.quantile(out, 0.95)), 4),
            "n_months": int(n)}


def ols_t(y: pd.Series, x: pd.Series) -> dict:
    z = pd.concat([y, x], axis=1).dropna()
    yv = z.iloc[:, 0].to_numpy()
    xv = z.iloc[:, 1].to_numpy()
    xm = np.column_stack([np.ones(len(xv)), xv])
    beta, *_ = np.linalg.lstsq(xm, yv, rcond=None)
    resid = yv - xm @ beta
    s2 = resid @ resid / (len(yv) - 2)
    se = float(np.sqrt(s2 * np.linalg.inv(xm.T @ xm)[1, 1]))
    r2 = 1 - (resid @ resid) / float(((yv - yv.mean()) ** 2).sum())
    return {"slope": round(float(beta[1]), 5), "t": round(float(beta[1] / se), 2),
            "r2": round(float(r2), 4), "n": int(len(yv))}


def main() -> int:
    rng = np.random.default_rng(SEED)
    d = load()
    out: dict = {"id": "q016_vrp_core", "prereg": "e2b2a35",
                 "eval": {"main": [LO, HI], "half_a": list(HALF_A), "half_b": list(HALF_B)},
                 "cost_bps_oneway": COST_BPS, "seed": SEED, "block_months": BLOCK, "boot": BOOT,
                 "data": ("cboe_vix_history(VIX 일별) + sp500_yahoo_1d(^GSPC 일별 종가) "
                          "+ shiller_ie_data_monthly + FF 월별 Mkt-RF/RF, 채권은 GS10 par 10년 근사"),
                 "sign_conv": "d_calmar = Calmar(V) - Calmar(C0L); d_mdd = MDD(V) - MDD(C0L). 양수가 개선",
                 "judge_cell": JUDGE}

    c0l = weights_c0l(d)
    books: dict[str, object] = {
        "B0": {"stock": 1.0, "bond": 0.0, "cash": 0.0},
        "B1": {"stock": 0.6, "bond": 0.4, "cash": 0.0},
        "C0L": c0l,
        "C0_sma": weights_c0sma(d),
    }
    fmap: dict[str, pd.Series] = {}
    for rw in RVW:
        for lam in LAMS:
            k = f"V_R{rw}_{int(round(lam * 100)):03d}"
            w, f = weights_vrp(d, rw, lam)
            books[k] = w
            fmap[k] = f
    books["V_nolev"] = weights_vrp(d, 21, 0.35, cap=1.0)[0]

    series = {k: simulate(d, v, borrow_spread=BORROW_SPREAD if k.startswith("V_") else 0.0)
              for k, v in books.items()}

    # 칸별 유효 시작(가중치가 있는 첫 달)
    start = {}
    for k, v in books.items():
        if isinstance(v, pd.DataFrame):
            s = v["stock"].dropna()
            start[k] = str(s.index[0].date()) if len(s) else None
    out["valid_start"] = start

    tab: dict = {}
    for k, s in series.items():
        seg = {"main": metrics(s, LO, HI), "half_a": metrics(s, *HALF_A), "half_b": metrics(s, *HALF_B)}
        if k.startswith("V_R63"):
            # RV63은 워밍업이 2개월 길어 자체 유효 구간으로 잰다(방향용)
            lo = max(LO, start[k])
            seg["main"] = metrics(s, lo, HI)
            seg["half_a"] = metrics(s, lo, HALF_A[1])
        tab[k] = seg
    for k in tab:
        base_main = metrics(series["C0L"], max(LO, start.get(k, LO)), HI)
        tab[k]["main"]["d_cagr_vs_c0l"] = round(tab[k]["main"]["cagr"] - base_main["cagr"], 2)
        tab[k]["main"]["d_mdd_vs_c0l"] = round(tab[k]["main"]["mdd"] - base_main["mdd"], 2)
        tab[k]["main"]["d_calmar_vs_c0l"] = round(tab[k]["main"]["calmar"] - base_main["calmar"], 3)
        tab[k]["main"]["d_cagr_vs_b0"] = round(tab[k]["main"]["cagr"]
                                                - metrics(series["B0"], max(LO, start.get(k, LO)), HI)["cagr"], 2)
        for h in ("half_a", "half_b"):
            b = metrics(series["C0L"], *{"half_a": HALF_A, "half_b": HALF_B}[h])
            if tab[k][h]:
                tab[k][h]["d_calmar_vs_c0l"] = round(tab[k][h]["calmar"] - b["calmar"], 3)
                tab[k][h]["d_cagr_vs_c0l"] = round(tab[k][h]["cagr"] - b["cagr"], 2)
    out["table"] = tab

    # 진단
    diag: dict = {}
    for k in [x for x in books if x.startswith("V_")]:
        w = books[k].loc[start[k]:HI]
        f = fmap.get(k)
        diag[k] = {
            "avg_stock_w": round(float(w["stock"].mean()), 3),
            "share_f_ge_1": round(float((f.loc[start[k]:HI] >= 1.0).mean()), 3) if f is not None else None,
            "share_lev": round(float((w["stock"] > 1.0).mean()), 3),
            "share_zero": round(float((w["stock"] <= 0.0).mean()), 3),
            "turnover_yr": round(float(w.diff().abs().sum(axis=1).sum() / (len(w) / 12.0)), 3),
        }
    diag["C0L"] = {"avg_stock_w": round(float(c0l.loc[LO:HI, "stock"].mean()), 3),
                   "share_lev": round(float((c0l.loc[LO:HI, "stock"] > 1.0).mean()), 3),
                   "share_zero": round(float((c0l.loc[LO:HI, "stock"] <= 0.0).mean()), 3),
                   "turnover_yr": round(float(c0l.loc[LO:HI].diff().abs().sum(axis=1).sum()
                                               / (len(c0l.loc[LO:HI]) / 12.0)), 3)}
    out["diag"] = diag

    # 예측력
    f21 = z_expanding(d["vrp21"])
    f63 = z_expanding(d["vrp63"])
    fwd1 = (d["r_stock"] - d["r_bond"]).shift(-1)
    pred = {
        "fwd1_excess_vrp21": ols_t(fwd1.loc[LO:HI], f21.loc[LO:HI]),
        "fwd1_excess_vrp63": ols_t(fwd1.loc[LO:HI], f63.loc[LO:HI]),
        "fwd1_rv_vrp21": ols_t(d["rv_next"].loc[LO:HI], f21.loc[LO:HI]),
        "fwd1_excess_level21": ols_t(fwd1.loc[LO:HI], d["vrp21"].loc[LO:HI]),
        "corr_fwd1_vrp21": round(float(fwd1.loc[LO:HI].corr(d["vrp21"].loc[LO:HI])), 4),
    }
    out["predictive"] = pred

    # 부트스트랩 (주 판정 + 격자 방향)
    out["boot"] = {}
    for rw in RVW:
        for lam in LAMS:
            k = f"V_R{rw}_{int(round(lam * 100)):03d}"
            out["boot"][k] = boot_pair(series[k], series["C0L"], rng)

    # 강건성
    rob: dict = {}
    rob["cost"] = {}
    for cb in (5.0, 10.0, 20.0):
        s = simulate(d, books[JUDGE], cost_bps=cb, borrow_spread=BORROW_SPREAD)
        m = metrics(s, LO, HI)
        rob["cost"][f"{int(cb)}bp"] = {"cagr": m["cagr"], "mdd": m["mdd"], "calmar": m["calmar"],
                                       "d_calmar": round(m["calmar"] - metrics(series["C0L"], LO, HI)["calmar"], 3)}
    rob["lam_offgrid"] = {}
    for lam in (0.20, 0.50):
        w, _ = weights_vrp(d, 21, lam)
        s = simulate(d, w, borrow_spread=BORROW_SPREAD)
        m = metrics(s, LO, HI)
        rob["lam_offgrid"][f"{lam:.2f}"] = {"cagr": m["cagr"], "mdd": m["mdd"], "calmar": m["calmar"],
                                           "d_calmar": round(m["calmar"] - metrics(series["C0L"], LO, HI)["calmar"], 3)}
    zf = f21.shift(1)
    exc = (d["r_stock"] - d["r_bond"]).loc[LO:HI]
    for tag, mask in (("f_ge_2", zf >= 2.0), ("f_le_-1", zf <= -1.0), ("all", zf.notna())):
        x = exc.where(mask.loc[LO:HI]).dropna()
        rob[tag] = {"months": int(len(x)), "mean_excess_m": round(float(x.mean()) * 100, 3),
                    "hit": round(float((x > 0).mean()), 3)}
    m_sma = metrics(series["C0_sma"], LO, HI)
    m_v = metrics(series[JUDGE], LO, HI)
    rob["vs_c0_sma"] = {"c0_sma_calmar": m_sma["calmar"], "c0_sma_cagr": m_sma["cagr"],
                        "c0_sma_mdd": m_sma["mdd"],
                        "d_calmar": round(m_v["calmar"] - m_sma["calmar"], 3),
                        "d_cagr": round(m_v["cagr"] - m_sma["cagr"], 2)}
    out["robust"] = rob

    j = tab[JUDGE]
    b = out["boot"][JUDGE]
    cond = {
        "c1_d_calmar_ge_0020": bool(j["main"]["d_calmar_vs_c0l"] >= C1_MIN),
        "c2_d_cagr_ge_0": bool(j["main"]["d_cagr_vs_c0l"] >= 0.0),
        "c3_d_mdd_gt_0": bool(j["main"]["d_mdd_vs_c0l"] > 0.0),
        "c4_boot_p_lt_010": bool(b["p_le0"] < 0.10),
        "c5_halves_d_calmar_gt_0": bool(j["half_a"]["d_calmar_vs_c0l"] > 0
                                        and j["half_b"]["d_calmar_vs_c0l"] > 0),
    }
    out["judgment"] = {"cell": JUDGE, "conditions": cond, "pass": bool(all(cond.values()))}
    out["verdict"] = "PASS" if all(cond.values()) else "미입증(FAIL)"

    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print(json.dumps({"judgment": out["judgment"], "verdict": out["verdict"],
                      "main": j["main"], "boot": b, "diag_JUDGE": diag[JUDGE],
                      "valid_start": start}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
