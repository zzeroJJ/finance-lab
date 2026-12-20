"""e595 — Ba2 팩터 타이밍·밸류: HML(밸류 팩터)의 과거 12-1개월 수익이 낮을수록 다음 21거래일 HML 수익이 높은가.

x_t = 100*(L_{t-21} - L_{t-252}) = 과거 12-1개월 HML 누적 로그수익(%p, 최근 21일 제외), L=ln 누적.
r21_t = 1e4*(L_{t+21} - L_t) bp = 다음 21거래일 HML 누적 로그수익.
f = 10 * slope(r21 on x) / 21, bp/일 per 10%p 과거 HML(단순 OLS, 절편 포함).
음수 = 과거 HML이 낮을수록 다음 21거래일 HML이 높다(역추세 타이밍).
자료: Fama-French 3요인 일별(HML, %/일), 1926-07-01~2026-09-30.
BLOCK=63 메인(겹치는 21일 앞수익), 21·126·252 강건성.

사용: /home/rakazo/venv/bin/python driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수만 출력하고 f 점값은 내지 않는다.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
FF = ROOT / "data/raw/ff_factors_daily.csv"
TR = ROOT / "data/raw/sp500_tr_yahoo_1d.csv"

H = 21
DELTA = 1.50
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 595001


def load():
    ff = pd.read_csv(FF, skiprows=4)
    ff.columns = [c.strip() for c in ff.columns]
    ff = ff.rename(columns={ff.columns[0]: "Date"})
    ff["Date"] = pd.to_datetime(ff["Date"].astype(str), format="%Y%m%d", errors="coerce")
    ff = ff.dropna(subset=["Date", "HML"]).sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
    hml = ff["HML"].to_numpy(float)
    hml = hml[(hml > -50) & (hml < 50)]  # -99.99/-999 결측 표시 제거
    ff = ff.loc[(ff["HML"].to_numpy(float) > -50) & (ff["HML"].to_numpy(float) < 50)].reset_index(drop=True)
    lg = np.log1p(ff["HML"].to_numpy(float) / 100.0).cumsum()
    ff["L"] = lg
    ff["x"] = 100.0 * (lg_lag21(ff) - lg_lag252(ff))
    ff["r21"] = 1e4 * (shift_back(ff, -H) - lg)
    d = ff.dropna(subset=["x", "r21"]).reset_index(drop=True)
    return d["Date"].to_numpy(), d["r21"].to_numpy(float), d["x"].to_numpy(float), d


def lg_lag21(ff):
    return ff["L"].shift(21)


def lg_lag252(ff):
    return ff["L"].shift(252)


def shift_back(ff, k):
    return ff["L"].shift(k)


def f_stat(r, x):
    xm = x - x.mean()
    ym = r - r.mean()
    vx = float((xm * xm).sum())
    if vx <= 0:
        return np.nan
    b = float((xm * ym).sum()) / vx
    return 10.0 * b / H


def boot(r, x, n, nb, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    out = np.empty(nb)
    for b in range(nb):
        st = rng.integers(0, n, int(np.ceil(n / block)))
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out[b] = f_stat(r[ii], x[ii])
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
    dates, r, x, d = load()
    n = len(r)
    if mode == "power":
        v = boot(r, x, n, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        out = {"experiment": "e595_ba2_factor_timing", "rows": n,
               "dates": [str(dates[0].astype("datetime64[D]")), str(dates[-1].astype("datetime64[D]"))],
               "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
               "delta": DELTA, "feasible": bool(K_MDE * se <= DELTA)}
        print(json.dumps(out, indent=1))
        (D / "power_out.txt").write_text(json.dumps({"se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
                                                      "rows": n}, indent=1))
        return

    if mode == "sens":
        out = {}
        f = f_stat(r, x)
        for blk, sd in ((21, SEED_B + 1), (126, SEED_B + 2), (252, SEED_B + 3), (63, SEED_B + 4)):
            v = boot(r, x, n, 1000, sd, block=blk)
            out[f"block{blk}"] = {"se": round(float(np.nanstd(v, ddof=1)), 4),
                                  "p": round(float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1)), 4)}
        xr = pd.Series(x).rank(pct=True).to_numpy()
        out["x_rank_variant"] = {"f_per10pct_rank": round(f_stat(r, xr), 4)}
        lo, hi = np.percentile(x, 20), np.percentile(x, 80)
        out["top20_vs_bottom20"] = {"f_bp_per_day": round(float((r[x >= hi].mean() - r[x <= lo].mean()) / H), 4),
                                     "n_top": int((x >= hi).sum()), "n_bottom": int((x <= lo).sum()),
                                     "mean_r21_top_bp": round(float(r[x >= hi].mean()), 2),
                                     "mean_r21_bottom_bp": round(float(r[x <= lo].mean()), 2)}
        yrs = pd.to_datetime(dates).year.to_numpy()
        for lo_y, hi_y in ((1930, 1959), (1960, 1989), (1990, 2009), (2010, 2026)):
            m = (yrs >= lo_y) & (yrs <= hi_y)
            out[f"{lo_y}_{hi_y}"] = {"f": round(f_stat(r[m], x[m]), 4)}
        dt = pd.to_datetime(dates)
        crisis = ((dt >= "1973-01-01") & (dt <= "1974-12-31")) | ((dt >= "2007-10-01") & (dt <= "2009-06-30")) | ((dt >= "2020-02-01") & (dt <= "2020-06-30"))
        cm = ~np.asarray(crisis)
        out["excl_crisis"] = {"f": round(f_stat(r[cm], x[cm]), 4)}
        out["bh_total_return"] = bh_tr(pd.Timestamp("1988-01-04"), pd.Timestamp("2026-09-23"))
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return

    if mode == "selftest":
        f = f_stat(r, x)
        xm = x - x.mean(); ym = r - r.mean()
        b_direct = float((xm * ym).sum()) / float((xm * xm).sum())
        f_direct = 10.0 * b_direct / H
        rt = r.copy(); rt += 2.1 * x
        out = {"direct_f": round(f, 4), "match": bool(abs(f - f_direct) < 1e-12),
               "toy_shift_delta_f": round(f_stat(rt, x) - f, 4),
               "toy_expected": round(10.0 * 2.1 / H, 4),
               "rows": n, "first": str(dates[0].astype("datetime64[D]")),
               "last": str(dates[-1].astype("datetime64[D]")),
               "x_min": round(float(x.min()), 4), "x_max": round(float(x.max()), 4)}
        print(json.dumps(out, indent=1))
        (D / "selftest_out.txt").write_text(json.dumps(out, indent=1))
        return

    f = f_stat(r, x)
    v = boot(r, x, n, B, SEED_B)
    se = float(np.nanstd(v, ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    h = dates < np.datetime64(HALF)
    h1 = f_stat(r[h], x[h]); h2 = f_stat(r[~h], x[~h])
    lo, hi = np.percentile(x, 20), np.percentile(x, 80)
    res = {"experiment": "e595_ba2_factor_timing", "rows": n, "f": round(f, 4), "se": round(se, 4),
           "mde": round(K_MDE * se, 4), "delta": DELTA, "p": p,
           "ci": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)],
           "half1": round(h1, 4), "half2": round(h2, 4),
           "mean_r21_bp": round(float(r.mean()), 2),
           "mean_r21_top20_bp": round(float(r[x >= hi].mean()), 2),
           "mean_r21_bottom20_bp": round(float(r[x <= lo].mean()), 2),
           "n_top20": int((x >= hi).sum()), "n_bottom20": int((x <= lo).sum()),
           "first": str(dates[0].astype("datetime64[D]")), "last_signal": str(dates[-1].astype("datetime64[D]")),
           "bh_total_return": bh_tr(pd.Timestamp("1988-01-04"), pd.Timestamp("2026-09-23"))}
    res["verdict"] = ("규칙 1 — 역추세 타이밍 있음" if f <= -DELTA and p < .05 and h1 < 0 and h2 < 0
                      else "규칙 2 — 차이 없음" if abs(f) < DELTA and K_MDE * se <= DELTA
                      else "규칙 3 — 추세 지속(반대)" if f >= DELTA and p < .05 and h1 > 0 and h2 > 0
                      else "규칙 4 — 그 밖")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


HALF = "1977-01-01"

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
