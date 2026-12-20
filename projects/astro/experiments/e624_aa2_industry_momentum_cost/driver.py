"""e624 — Aa2 산업 모멘텀 비용 후: 12-1개월 산업 모멘텀 스프레드가 편도 10bp 거래비용 뒤에도 남는가.

Fama-French 49개 산업 가치가중 일별 수익(1926-07-01~2026-09-30).
매 21거래일 형성 t에서 x_i = sum(ln(1+r_i/100)) over [t-251, t-21] (12-1, 231일).
형성 창 231일이 모두 관측된 산업만 유효. 유효 산업 n>=35이면 n//5개씩 5분위로
나눠 상위 분위 등가중 수익 − 하위 분위 등가중 수익을 다음 21거래일 [t+1, t+21]
매일 계산한다. 각 리밸런싱에서 직전 보유 대비 거래 회전율을 계산해 편도 10bp 비용을 21거래일에 균등 배분해 차감한다.
f = 순 스프레드 일별 평균 × 100, 단위 bp/일. 양수 = 모멘텀.
DELTA는 검정력 점검 뒤 사전등록에서 잠근다. BLOCK=63, B=2000, seed=624001.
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
TR = ROOT / "data/raw/sp500_tr_yahoo_1d.csv"

DELTA = 2.00
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 624001
COST_BP = 10.0
HALF = "1977-01-01"
FORM = 231       # 12-1 formation window length
STEP = 21        # rebalance and holding length
MIN_N = 35


def load():
    with zipfile.ZipFile(FF49) as z:
        txt = z.read("49_Industry_Portfolios_Daily.csv").decode("latin1").splitlines()
    raw = pd.read_csv(io.StringIO("\n".join(txt[9:])), low_memory=False)
    raw = raw.rename(columns={raw.columns[0]: "date"})
    raw["date"] = pd.to_datetime(raw["date"].astype(str), format="%Y%m%d", errors="coerce")
    raw = raw.dropna(subset=["date"]).drop_duplicates("date").sort_values("date").reset_index(drop=True)
    V = raw.drop(columns=["date"]).apply(pd.to_numeric, errors="coerce").to_numpy(float).copy()
    V[V < -90] = np.nan
    V[np.abs(V) >= 500] = np.nan
    return raw["date"], V, list(raw.columns[1:])


def build_series(V, skip=21, n_top=None, cost_bp=COST_BP):
    """Return arrays hold_dates, net spread(%) per holding day, period list."""
    N, K = V.shape
    ok = ~np.isnan(V)
    logr = np.zeros_like(V)
    pos = ~np.isnan(V)
    logr[pos] = np.log1p(V[pos] / 100.0)
    spread_days = []
    dates_days = []
    periods = []
    prev_w = np.zeros(K, dtype=float)
    t = FORM + 21  # earliest t with t-251 >= 0 is 251; use t=252
    t = 252
    while t + STEP < N:
        a, b = t - 251, t - 20  # [t-251, t-21] inclusive
        valid = ok[a:b].all(axis=0)
        idx = np.where(valid)[0]
        if len(idx) >= MIN_N:
            sig = logr[t - 251:t - 20].sum(axis=0)
            order = idx[np.argsort(sig[idx], kind="stable")]
            q = n_top if n_top is not None else len(idx) // 5
            bot = order[:q]
            top = order[-q:]
            bot = order[:q]
            w = np.zeros(K, dtype=float)
            w[top] = 1.0 / q
            w[bot] = -1.0 / q
            turnover = float(np.sum(np.abs(w - prev_w)))
            prev_w = w
            cost_pct_day = 100.0 * (cost_bp / 10000.0) * turnover / STEP
            hd = np.arange(t + 1, t + 1 + STEP)
            for d in hd:
                rt = V[d, top]
                rb = V[d, bot]
                rt = rt[~np.isnan(rt)]
                rb = rb[~np.isnan(rb)]
                s = float(np.mean(rt) - np.mean(rb)) if len(rt) and len(rb) else np.nan
                spread_days.append(s - cost_pct_day)
                dates_days.append(d)
            periods.append({"t": int(t), "n": int(len(idx)), "q": int(q), "turnover": turnover})
        t += STEP
    return np.array(dates_days, dtype=int), np.array(spread_days, dtype=float), periods


def f_stat(dates, s, dates_all, s_all):
    return 100.0 * float(np.mean(s))


def boot(dates, s, dates_all, n, nb, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    out = np.empty(nb)
    for b in range(nb):
        st = rng.integers(0, n, int(np.ceil(n / block)))
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out[b] = 100.0 * float(np.mean(s[ii]))
    return out


def bh_tr(start, end):
    tr = pd.read_csv(TR, parse_dates=["date"])[["date", "adjclose"]].dropna()
    tr = tr.sort_values("date").drop_duplicates("date")
    tr = tr[(tr["date"] >= start) & (tr["date"] <= end)]
    closes = tr["adjclose"].to_numpy(float)
    trr = closes[-1] / closes[0]
    years = len(closes) / 252.0
    cagr = trr ** (1 / years) - 1
    peak = np.maximum.accumulate(closes)
    mdd = float((closes / peak - 1).min())
    return {"multiple": round(float(trr), 4), "cagr_pct": round(float(cagr * 100), 4),
            "mdd_pct": round(float(mdd * 100), 4),
            "window": [str(tr["date"].iloc[0].date()), str(tr["date"].iloc[-1].date())]}


def main(mode="main"):
    dates_all, V, cols = load()
    dates, s, periods = build_series(V)
    n = len(s)
    if mode == "power":
        v = boot(dates, s, dates_all, n, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        out = {"experiment": "e624_aa2_industry_momentum_cost", "rows": n, "periods": len(periods),
               "dates": [str(dates_all.iloc[dates[0]].date()), str(dates_all.iloc[dates[-1]].date())],
               "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
               "delta": DELTA, "feasible": bool(K_MDE * se <= DELTA)}
        print(json.dumps(out, indent=1))
        (D / "power_out.txt").write_text(json.dumps(out, indent=1))
        return
    if mode == "selftest":
        f = 100.0 * float(np.mean(s))
        f_direct = 100.0 * float(np.nansum(s) / np.sum(~np.isnan(s)))
        rt = s + 0.01  # +1bp/day (0.01 %)
        _, s0, _ = build_series(V, cost_bp=0.0)
        f0 = 100.0 * float(np.mean(s0))
        out = {"direct_f": round(f, 4), "match": bool(abs(f - f_direct) < 1e-10),
               "gross_f_0bp": round(f0, 4), "gross_match_e602": bool(abs(f0 - 3.4157) < 0.01),
               "toy_shift_delta_f": round(100.0 * float(np.mean(rt)) - f, 4), "toy_expected": 1.0,
               "rows": n, "periods": len(periods),
               "first": str(dates_all.iloc[dates[0]].date()), "last": str(dates_all.iloc[dates[-1]].date()),
               "first_period_t": str(dates_all.iloc[periods[0]["t"]].date()),
               "last_period_t": str(dates_all.iloc[periods[-1]["t"]].date()),
               "nan_spread": int(np.isnan(s).sum()),
               "min_n": int(min(p["n"] for p in periods)),
               "max_q": int(max(p["q"] for p in periods)),
               "nonoverlap_ok": bool(all(periods[k]["t"] + STEP == periods[k + 1]["t"] for k in range(len(periods) - 1))),
               "spread_min": round(float(np.nanmin(s)), 4), "spread_max": round(float(np.nanmax(s)), 4)}
        print(json.dumps(out, indent=1))
        (D / "selftest_out.txt").write_text(json.dumps(out, indent=1))
        return
    f = 100.0 * float(np.mean(s))
    if mode == "sens":
        out = {}
        for blk, sd in ((21, SEED_B + 1), (126, SEED_B + 2), (252, SEED_B + 3), (63, SEED_B + 4)):
            v = boot(dates, s, dates_all, n, 1000, sd, block=blk)
            out[f"block{blk}"] = {"se": round(float(np.nanstd(v, ddof=1)), 4),
                                  "p": round(float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1)), 4)}
        out["median_bp"] = round(float(100.0 * np.nanmedian(s)), 4)
        q05, q95 = np.nanpercentile(s, [5, 95])
        out["trim5_mean_bp"] = round(100.0 * float(np.nanmean(s[(s >= q05) & (s <= q95)])), 4)
        dd = dates_all.iloc[dates].dt.year.to_numpy()
        for lo_y, hi_y in ((1927, 1959), (1960, 1989), (1990, 2009), (2010, 2026)):
            m = (dd >= lo_y) & (dd <= hi_y)
            out[f"{lo_y}_{hi_y}"] = {"f": round(100.0 * float(np.nanmean(s[m])), 4), "n": int(m.sum())}
        dts = dates_all.iloc[dates]
        crisis = ((dts >= "1973-01-01") & (dts <= "1974-12-31")) | ((dts >= "2007-10-01") & (dts <= "2009-06-30")) | ((dts >= "2020-02-02") & (dts <= "2020-06-30"))
        cm = ~np.asarray(crisis)
        out["excl_crisis"] = {"f": round(100.0 * float(np.nanmean(s[cm])), 4)}
        # decile variant top5/bottom5
        d2, s2, _ = build_series(V, n_top=5)
        out["decile_top5"] = {"f": round(100.0 * float(np.nanmean(s2)), 4), "rows": int(len(s2))}
        # 49-industry equal-weight section? second section equal weighted is after line 26350; not parsed.
        out["bh_total_return"] = bh_tr(pd.Timestamp("1988-01-04"), dates_all.iloc[-1])
        out["avg_turnover"] = round(float(np.mean([p["turnover"] for p in periods])), 4)
        for cb in (0.0, 5.0, 20.0):
            _, sc, pc = build_series(V, cost_bp=cb)
            out[f"cost_{cb:g}bp"] = {"f": round(100.0 * float(np.nanmean(sc)), 4), "rows": int(len(sc)), "avg_turnover": round(float(np.mean([p["turnover"] for p in pc])), 4)}
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return
    # main
    v = boot(dates, s, dates_all, n, B, SEED_B)
    se = float(np.nanstd(v, ddof=1))
    mde = K_MDE * se
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    lo, hi = np.percentile(v - f, [2.5, 97.5])
    lo, hi = f + lo, f + hi
    dts = dates_all.iloc[dates]
    m1 = np.asarray(dts < pd.Timestamp(HALF))
    m2 = ~m1
    f1 = 100.0 * float(np.nanmean(s[m1]))
    f2 = 100.0 * float(np.nanmean(s[m2]))
    # persistence of spread series
    x = s - np.mean(s)
    rho1 = float(np.sum(x[1:] * x[:-1]) / np.sum(x * x))
    out = {
        "experiment": "e624_aa2_industry_momentum_cost",
        "f_bp_day": round(f, 4), "se_boot": round(se, 4), "mde": round(mde, 4),
        "delta": DELTA, "p_boot": round(p, 4),
        "ci95": [round(lo, 4), round(hi, 4)],
        "half": {"split": HALF, "f1": round(f1, 4), "f2": round(f2, 4), "n1": int(m1.sum()), "n2": int(m2.sum())},
        "rows": n, "periods": len(periods),
        "window": [str(dts.iloc[0].date()), str(dts.iloc[-1].date())],
        "first_period_t": str(dates_all.iloc[periods[0]["t"]].date()),
        "last_period_t": str(dates_all.iloc[periods[-1]["t"]].date()),
        "rho1": round(rho1, 4), "mean_spread_pct": round(float(np.mean(s)), 5),
        "avg_q": round(float(np.mean([p["q"] for p in periods])), 2),
        "avg_turnover": round(float(np.mean([p["turnover"] for p in periods])), 4),
        "avg_n": round(float(np.mean([p["n"] for p in periods])), 2),
        "bh_total_return": bh_tr(pd.Timestamp("1988-01-04"), dates_all.iloc[-1]),
    }
    if mde <= DELTA and abs(f) < DELTA:
        rule = 2
    elif mde <= DELTA and f >= DELTA and p < 0.05 and f1 > 0 and f2 > 0:
        rule = 1
    elif mde <= DELTA and f <= -DELTA and p < 0.05 and f1 < 0 and f2 < 0:
        rule = 3
    elif mde > DELTA:
        rule = 0
    else:
        rule = 4
    out["rule"] = rule
    print(json.dumps(out, indent=1, ensure_ascii=False))
    (D / "main_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    (D / "result.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    main(mode)
