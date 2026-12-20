"""e625 — Aa2 산업 모멘텀 알파: FF49 산업 12-1개월 상위−하위 스프레드가 4팩터 통제 뒤에도 양인가.

Fama-French 49개 산업 가치가중 일별 수익(1926-07-01~2026-09-30), 비용 전 스프레드.
y_t = 상위 5분위 등가중 − 하위 5분위 등가중 일별 수익(%), e602·e624와 같다.
x_t = [1, Mkt-RF, SMB, HML, Mom] (%) Fama-French 일별 요인.
f = 100·OLS 절편(알파) bp/일. 양수 = 4팩터 통제 뒤 모멘텀 알파.
DELTA는 검정력 점검 뒤 사전등록에서 잠근다. BLOCK=63, B=2000, seed=625001.
사용: /home/rakazo/venv/bin/python driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수만 출력하고 f 점값은 내지 않는다.
"""
import io
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
FF49 = ROOT / "data/raw/french_49_industry_daily.zip"
FF3 = ROOT / "data/raw/ff_factors_daily.csv"
MOM = ROOT / "data/raw/ff_momentum_daily.csv"
TR = ROOT / "data/raw/sp500_tr_yahoo_1d.csv"

DELTA = 2.00
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 625001
HALF = "1977-01-01"
STEP = 21
MIN_N = 35


def load_industry():
    with zipfile.ZipFile(FF49) as z:
        txt = z.read("49_Industry_Portfolios_Daily.csv").decode("latin1").splitlines()
    raw = pd.read_csv(io.StringIO("\n".join(txt[9:])), low_memory=False)
    raw = raw.rename(columns={raw.columns[0]: "date"})
    raw["date"] = pd.to_datetime(raw["date"].astype(str), format="%Y%m%d", errors="coerce")
    raw = raw.dropna(subset=["date"]).drop_duplicates("date").sort_values("date").reset_index(drop=True)
    V = raw.drop(columns=["date"]).apply(pd.to_numeric, errors="coerce").to_numpy(float).copy()
    V[V < -90] = np.nan
    V[np.abs(V) >= 500] = np.nan
    return raw["date"], V


def build_spread(V, cost_bp=0.0):
    """e602·e624와 같은 산업 모멘텀 스프레드(%). 반환: 날짜, 일별 스프레드, 기간 목록."""
    N, K = V.shape
    ok = ~np.isnan(V)
    logr = np.zeros_like(V)
    logr[ok] = np.log1p(V[ok] / 100.0)
    s_list, d_list, periods = [], [], []
    prev_w = np.zeros(K)
    t = 252
    while t + STEP < N:
        a, b = t - 251, t - 20
        idx = np.where(ok[a:b].all(axis=0))[0]
        if len(idx) >= MIN_N:
            sig = logr[t - 251:t - 20].sum(axis=0)
            order = idx[np.argsort(sig[idx], kind="stable")]
            q = len(idx) // 5
            bot, top = order[:q], order[-q:]
            w = np.zeros(K)
            w[top] = 1.0 / q
            w[bot] = -1.0 / q
            turnover = float(np.sum(np.abs(w - prev_w)))
            prev_w = w
            cost_day = 100.0 * (cost_bp / 10000.0) * turnover / STEP
            for d in range(t + 1, t + 1 + STEP):
                rt, rb = V[d, top], V[d, bot]
                rt, rb = rt[~np.isnan(rt)], rb[~np.isnan(rb)]
                s = float(np.mean(rt) - np.mean(rb)) if len(rt) and len(rb) else np.nan
                s_list.append(s - cost_day)
                d_list.append(d)
            periods.append({"t": int(t), "n": int(len(idx)), "q": int(q), "turnover": turnover})
        t += STEP
    return np.array(d_list, dtype=int), np.array(s_list, float), periods


def load_factors():
    f3 = pd.read_csv(FF3, skiprows=4, encoding="latin1")
    f3 = f3.rename(columns={f3.columns[0]: "date"})
    f3["date"] = pd.to_numeric(f3["date"], errors="coerce")
    f3 = f3.dropna(subset=["date"]).drop_duplicates("date").set_index("date")
    for c in ("Mkt-RF", "SMB", "HML", "RF"):
        f3[c] = pd.to_numeric(f3[c], errors="coerce")
    mom = pd.read_csv(MOM, skiprows=13, encoding="latin1")
    mom = mom.rename(columns={mom.columns[0]: "date"})
    mom["date"] = pd.to_numeric(mom["date"], errors="coerce")
    mom = mom.dropna(subset=["date"]).drop_duplicates("date").set_index("date")
    mom["Mom"] = pd.to_numeric(mom["Mom"], errors="coerce")
    j = f3.join(mom[["Mom"]], how="inner").dropna()
    j = j[(j[["Mkt-RF", "SMB", "HML", "Mom"]].abs() < 500).all(axis=1)]
    return j


def prepare(cost_bp=0.0):
    raw_dates, V = load_industry()
    di, s, periods = build_spread(V, cost_bp=cost_bp)
    key = pd.to_datetime(raw_dates.iloc[di]).dt.strftime("%Y%m%d").astype(int).to_numpy()
    fac = load_factors()
    df = pd.DataFrame({"date": key, "y": s}).join(fac, on="date").dropna()
    y = df["y"].to_numpy(float)
    X = np.column_stack([np.ones(len(df)), df[["Mkt-RF", "SMB", "HML", "Mom"]].to_numpy(float)])
    return df["date"].to_numpy(int), y, X, periods


def alpha_of(y, X):
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    return beta


def f_stat(y, X):
    return 100.0 * float(alpha_of(y, X)[0])


def boot(y, X, n, nb, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    out = np.empty(nb)
    for b in range(nb):
        st = rng.integers(0, n, int(np.ceil(n / block)))
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out[b] = f_stat(y[ii], X[ii])
    return out


def bh_tr(start, end):
    tr = pd.read_csv(TR, parse_dates=["date"])[["date", "adjclose"]].dropna()
    tr = tr.sort_values("date").drop_duplicates("date")
    tr = tr[(tr["date"] >= start) & (tr["date"] <= end)]
    c = tr["adjclose"].to_numpy(float)
    trr = c[-1] / c[0]
    years = len(c) / 252.0
    cagr = trr ** (1 / years) - 1
    peak = np.maximum.accumulate(c)
    mdd = float((c / peak - 1).min())
    return {"multiple": round(float(trr), 4), "cagr_pct": round(float(cagr * 100), 4),
            "mdd_pct": round(float(mdd * 100), 4),
            "window": [str(tr["date"].iloc[0].date()), str(tr["date"].iloc[-1].date())]}


def main(mode="main"):
    dates, y, X, periods = prepare()
    n = len(y)
    ds = pd.to_datetime(dates.astype(str), format="%Y%m%d")
    if mode == "power":
        v = boot(y, X, n, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        out = {"experiment": "e625_aa2_industry_momentum_alpha", "rows": n, "periods": len(periods),
               "dates": [str(ds[0].date()), str(ds[-1].date())],
               "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4)}
        print(json.dumps(out, indent=1))
        (D / "power_out.txt").write_text(json.dumps(out, indent=1))
        return

    f = f_stat(y, X)
    if mode == "sens":
        out = {"alpha_bp": round(f, 4)}
        for blk, sd in ((21, SEED_B + 1), (126, SEED_B + 2), (252, SEED_B + 3), (63, SEED_B + 4)):
            v = boot(y, X, n, 1000, sd, block=blk)
            out[f"block{blk}"] = {"se": round(float(np.nanstd(v, ddof=1)), 4),
                                  "p": round(float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1)), 4)}
        for lab, m in (("first_half", ds < HALF), ("second_half", ds >= HALF)):
            out[lab] = {"alpha_bp": round(f_stat(y[m], X[m]), 4), "rows": int(m.sum())}
        for lo_y, hi_y in ((1927, 1959), (1960, 1979), (1980, 1999), (2000, 2026)):
            m = ((ds.dt.year >= lo_y) & (ds.dt.year <= hi_y)).to_numpy()
            out[f"{lo_y}_{hi_y}"] = {"alpha_bp": round(f_stat(y[m], X[m]), 4), "rows": int(m.sum())}
        crisis = (((ds >= "1929-10-01") & (ds <= "1932-12-31")) | ((ds >= "1973-01-01") & (ds <= "1974-12-31"))
                  | ((ds >= "2007-10-01") & (ds <= "2009-06-30")) | ((ds >= "2020-02-01") & (ds <= "2020-06-30"))).to_numpy()
        out["excl_crisis_alpha_bp"] = round(f_stat(y[~crisis], X[~crisis]), 4)
        # 10bp 비용 후 알파
        d2, y2, X2, _ = prepare(cost_bp=10.0)
        out["cost10_alpha_bp"] = round(f_stat(y2, X2), 4)
        out["cost10_rows"] = int(len(y2))
        out["factors_mean_pct"] = {c: round(float(X[:, i + 1].mean()), 4) for i, c in enumerate(("Mkt-RF", "SMB", "HML", "Mom"))}
        out["spread_mean_bp"] = round(100.0 * float(y.mean()), 4)
        out["spread_rho1"] = round(float(pd.Series(y).autocorr(1)), 4)
        out["_dates"] = [str(ds[0].date()), str(ds[-1].date())]
        out["_bh_total_return"] = bh_tr("1988-01-04", "2026-09-30")
        out["_bh_same_window_note"] = "S&P 총수익 자료 시작 1988-01-04"
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        out.pop("_dates", None)
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return

    if mode == "selftest":
        beta = alpha_of(y, X)
        f_direct = 100.0 * float(np.linalg.solve(X.T @ X, X.T @ y)[0])
        toy_X = X.copy()
        toy_y = y + 0.5 * X[:, 4] * 0.01
        b_toy = alpha_of(toy_y, toy_X)
        out = {"direct_f": round(f, 4), "solve_f": round(f_direct, 4), "match": bool(abs(f - f_direct) < 1e-9),
               "toy_shift_beta_mom": round(float(b_toy[4] - beta[4]), 6), "toy_expected": 0.01,
               "toy_alpha_delta_bp": round(float(100.0 * (b_toy[0] - beta[0])), 6),
               "rows": n, "periods": len(periods),
               "first": str(ds[0].date()), "last": str(ds[-1].date()),
               "betas": {"mkt": round(float(beta[1]), 4), "smb": round(float(beta[2]), 4),
                         "hml": round(float(beta[3]), 4), "mom": round(float(beta[4]), 4)},
               "r2": round(float(1 - np.var(y - X @ beta) / np.var(y)), 4)}
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "selftest_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return

    # main
    v = boot(y, X, n, B, SEED_B)
    se = float(np.nanstd(v, ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (B + 1))
    mde = K_MDE * se
    m1 = (ds < HALF).to_numpy()
    m2 = ~m1
    f1, f2 = f_stat(y[m1], X[m1]), f_stat(y[m2], X[m2])
    beta = alpha_of(y, X)
    res = {"experiment": "e625_aa2_industry_momentum_alpha", "delta_star": DELTA, "rows": n, "periods": len(periods),
           "dates": [str(ds[0].date()), str(ds[-1].date())],
           "f_alpha_bp_day": round(f, 4), "se_boot": round(se, 4), "mde": round(mde, 4), "p_boot": round(p, 4),
           "ci95": [round(f - 1.96 * se, 4), round(f + 1.96 * se, 4)],
           "halves": {"cut": HALF, "first": round(f1, 4), "second": round(f2, 4)},
           "betas": {"mkt": round(float(beta[1]), 4), "smb": round(float(beta[2]), 4),
                     "hml": round(float(beta[3]), 4), "mom": round(float(beta[4]), 4)},
           "seed": SEED_B, "block": BLOCK, "B": B,
           "bh_total_return": bh_tr("1988-01-04", "2026-09-30")}
    print(json.dumps(res, indent=1, ensure_ascii=False))
    (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    (D / "main_out.txt").write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
