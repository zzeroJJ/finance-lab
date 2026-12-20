"""e600 — Ba1 핵심 팩터: 밸류 팩터(HML) 프리미엄이 양인가(1926-2026 일별).

f = 252 * mean(HML) %p/년 (HML 일별 %/일 평균의 연율 환산).
양수 = 밸류 프리미엄 존재. δ* 4.00 %p/년.
자료: Fama-French 3요인 일별(HML, Mkt-RF, SMB, RF, %/일), 1926-07-01~2026-09-30.
BLOCK=63, B=2000, seed=600001.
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

DELTA = 4.00
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 600001
HALF = "1977-01-01"


def load():
    ff = pd.read_csv(FF, skiprows=4)
    ff.columns = [c.strip() for c in ff.columns]
    ff = ff.rename(columns={ff.columns[0]: "Date"})
    ff["Date"] = pd.to_datetime(ff["Date"].astype(str), format="%Y%m%d", errors="coerce")
    ff = ff.dropna(subset=["Date", "HML"]).sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
    ok = (ff["HML"].to_numpy(float) > -50) & (ff["HML"].to_numpy(float) < 50)
    ff = ff.loc[ok].reset_index(drop=True)
    for c in ("Mkt-RF", "SMB", "RF"):
        ff[c] = pd.to_numeric(ff[c], errors="coerce")
    return ff


def f_stat(r):
    return 252.0 * float(np.mean(r))


def boot(r, n, nb, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    out = np.empty(nb)
    for b in range(nb):
        st = rng.integers(0, n, int(np.ceil(n / block)))
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out[b] = f_stat(r[ii])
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
    ff = load()
    dates = ff["Date"].to_numpy()
    r = ff["HML"].to_numpy(float)
    n = len(r)
    if mode == "power":
        v = boot(r, n, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        out = {"experiment": "e600_ba1_value_premium", "rows": n,
               "dates": [str(dates[0].astype("datetime64[D]")), str(dates[-1].astype("datetime64[D]"))],
               "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
               "delta": DELTA, "feasible": bool(K_MDE * se <= DELTA)}
        print(json.dumps(out, indent=1))
        (D / "power_out.txt").write_text(json.dumps({"se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
                                                      "rows": n}, indent=1))
        return
    if mode == "sens":
        f = f_stat(r)
        out = {}
        for blk, sd in ((21, SEED_B + 1), (126, SEED_B + 2), (252, SEED_B + 3), (63, SEED_B + 4)):
            v = boot(r, n, 1000, sd, block=blk)
            out[f"block{blk}"] = {"se": round(float(np.nanstd(v, ddof=1)), 4),
                                  "p": round(float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1)), 4)}
        out["median_annual"] = round(float(252 * np.median(r)), 4)
        q05, q95 = np.percentile(r, [5, 95])
        out["trim5_mean_annual"] = round(f_stat(r[(r >= q05) & (r <= q95)]), 4)
        yrs = ff["Date"].dt.year.to_numpy()
        for lo_y, hi_y in ((1926, 1959), (1960, 1989), (1990, 2009), (2010, 2026)):
            m = (yrs >= lo_y) & (yrs <= hi_y)
            out[f"{lo_y}_{hi_y}"] = {"f": round(f_stat(r[m]), 4), "n": int(m.sum())}
        dt = ff["Date"]
        crisis = ((dt >= "1973-01-01") & (dt <= "1974-12-31")) | ((dt >= "2007-10-01") & (dt <= "2009-06-30")) | ((dt >= "2020-02-01") & (dt <= "2020-06-30"))
        cm = ~np.asarray(crisis)
        out["excl_crisis"] = {"f": round(f_stat(r[cm]), 4)}
        out["smb_mean_annual"] = round(f_stat(ff["SMB"].dropna().to_numpy(float)), 4)
        out["mkt_rf_mean_annual"] = round(f_stat(ff["Mkt-RF"].dropna().to_numpy(float)), 4)
        out["bh_total_return"] = bh_tr(pd.Timestamp("1988-01-04"), pd.Timestamp("2026-09-23"))
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if mode == "selftest":
        f = f_stat(r)
        f_direct = 252.0 * float(r.sum()) / n
        rt = r + 0.01  # +1bp/day
        out = {"direct_f": round(f, 4), "match": bool(abs(f - f_direct) < 1e-12),
               "toy_shift_delta_f": round(f_stat(rt) - f, 4), "toy_expected": 2.52,
               "rows": n, "first": str(dates[0].astype("datetime64[D]")),
               "last": str(dates[-1].astype("datetime64[D]")),
               "hml_min": round(float(r.min()), 4), "hml_max": round(float(r.max()), 4)}
        print(json.dumps(out, indent=1))
        (D / "selftest_out.txt").write_text(json.dumps(out, indent=1))
        return
    f = f_stat(r)
    v = boot(r, n, B, SEED_B)
    se = float(np.nanstd(v, ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    h = dates < np.datetime64(HALF)
    h1 = f_stat(r[h]); h2 = f_stat(r[~h])
    res = {"experiment": "e600_ba1_value_premium", "rows": n, "f": round(f, 4), "se": round(se, 4),
           "mde": round(K_MDE * se, 4), "delta": DELTA, "p": p,
           "ci": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)],
           "half1": round(h1, 4), "half2": round(h2, 4),
           "mean_daily_bp": round(float(r.mean() * 100), 4),
           "positive_share_pct": round(float((r > 0).mean() * 100), 2),
           "first": str(dates[0].astype("datetime64[D]")), "last": str(dates[-1].astype("datetime64[D]")),
           "bh_total_return": bh_tr(pd.Timestamp("1988-01-04"), pd.Timestamp("2026-09-23"))}
    res["verdict"] = ("규칙 1 — 밸류 프리미엄 있음" if f >= DELTA and p < .05 and h1 > 0 and h2 > 0
                      else "규칙 2 — 차이 없음" if abs(f) < DELTA and K_MDE * se <= DELTA
                      else "규칙 3 — 음의 프리미엄" if f <= -DELTA and p < .05 and h1 < 0 and h2 < 0
                      else "규칙 4 — 그 밖")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
