"""e677 — Ba1 핵심 팩터: 소형주 프리미엄(SMB)이 양인가(1926-2026 일별).

f = 252 * mean(SMB) %p/년 (Fama-French 일별 SMB, %/일). 양수 = 소형주 프리미엄.
δ* 4.00 %p/년. BLOCK=63, B=2000, seed=677001.
자료: ff_factors_daily.csv 1926-07-01~2026-09-30.
사용: /home/rakazo/venv/bin/python driver.py [power|main|sens|selftest]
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

DELTA = 4.0
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 677001
HALF = "1977-01-01"


def load():
    ff = pd.read_csv(FF, skiprows=4)
    ff.columns = [c.strip() for c in ff.columns]
    ff = ff.rename(columns={ff.columns[0]: "Date"})
    ff["Date"] = pd.to_datetime(ff["Date"].astype(str), format="%Y%m%d", errors="coerce")
    for c in ("Mkt-RF", "SMB", "HML", "RF"):
        ff[c] = pd.to_numeric(ff[c], errors="coerce")
    ff = ff.dropna(subset=["Date", "SMB"]).sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
    ok = (ff["SMB"].to_numpy(float) > -50) & (ff["SMB"].to_numpy(float) < 50)
    return ff.loc[ok].reset_index(drop=True)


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
    c = tr["adjclose"].to_numpy(float)
    yrs = len(c) / 252.0
    mult = c[-1] / c[0]
    mdd = float((c / np.maximum.accumulate(c) - 1).min())
    return {"multiple": round(float(mult), 4), "cagr_pct": round(float((mult ** (1 / yrs) - 1) * 100), 4),
            "mdd_pct": round(float(mdd * 100), 4),
            "window": [str(tr["date"].iloc[0].date()), str(tr["date"].iloc[-1].date())]}


def main(mode="main"):
    ff = load()
    dates = ff["Date"].to_numpy()
    r = ff["SMB"].to_numpy(float)
    n = len(r)
    if mode == "power":
        v = boot(r, n, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        out = {"experiment": "e677_ba1_smb_premium", "rows": n,
               "dates": [str(dates[0].astype("datetime64[D]")), str(dates[-1].astype("datetime64[D]"))],
               "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4), "delta": DELTA,
               "feasible": bool(K_MDE * se <= DELTA)}
        print(json.dumps(out, indent=1))
        (D / "power_out.txt").write_text(json.dumps(out, indent=1))
        return
    if mode == "selftest":
        f = f_stat(r)
        rt = r + 0.01
        out = {"direct_f": round(f, 4), "match": bool(abs(f - 252.0 * float(r.mean())) < 1e-12),
               "toy_delta_f": round(f_stat(rt) - f, 4), "toy_expected": 2.52,
               "rows": n, "first": str(dates[0].astype("datetime64[D]")),
               "last": str(dates[-1].astype("datetime64[D]")),
               "smb_min": round(float(r.min()), 4), "smb_max": round(float(r.max()), 4)}
        print(json.dumps(out, indent=1))
        (D / "selftest_out.txt").write_text(json.dumps(out, indent=1))
        return
    if mode == "sens":
        f = f_stat(r)
        out = {}
        for blk, sd in ((21, SEED_B + 1), (126, SEED_B + 2), (252, SEED_B + 3), (63, SEED_B + 4)):
            v = boot(r, n, 1000, sd, block=blk)
            out["block%d" % blk] = {"se": round(float(np.nanstd(v, ddof=1)), 4),
                                    "p": round(float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1)), 4)}
        yrs = ff["Date"].dt.year.to_numpy()
        for a, b in ((1926, 1959), (1960, 1989), (1990, 2009), (2010, 2026)):
            m = (yrs >= a) & (yrs <= b)
            out["%d_%d" % (a, b)] = {"f": round(f_stat(r[m]), 4), "n": int(m.sum())}
        out["median_annual"] = round(float(252 * np.median(r)), 4)
        q05, q95 = np.percentile(r, [5, 95])
        out["trim5_mean_annual"] = round(f_stat(r[(r >= q05) & (r <= q95)]), 4)
        out["bh_total_return"] = bh_tr("1988-01-04", "2026-11-18")
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return
    f = f_stat(r)
    v = boot(r, n, B, SEED_B)
    se = float(np.nanstd(v, ddof=1))
    mde = K_MDE * se
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    lo, hi = np.percentile(v - f, [2.5, 97.5])
    dd = ff["Date"]
    m1 = (dd < pd.Timestamp(HALF)).to_numpy()
    f1 = f_stat(r[m1]); f2 = f_stat(r[~m1])
    if mde > DELTA:
        rule = "폐기"
    elif f >= DELTA and p < .05 and f1 > 0 and f2 > 0:
        rule = "1"
    elif abs(f) < DELTA:
        rule = "2"
    elif f <= -DELTA and p < .05 and f1 < 0 and f2 < 0:
        rule = "3"
    else:
        rule = "4"
    out = {"experiment": "e677_ba1_smb_premium", "window": [str(dates[0].astype("datetime64[D]")), str(dates[-1].astype("datetime64[D]"))],
           "rows": n, "f": round(f, 4), "se": round(se, 4), "mde": round(mde, 4), "delta": DELTA,
           "p_boot": round(p, 4), "ci95": [round(f + lo, 4), round(f + hi, 4)],
           "half": {"split": HALF, "f1": round(f1, 4), "f2": round(f2, 4)},
           "verdict": {"1": "규칙 1 — 가설 방향", "2": "규칙 2 — 차이 없음", "3": "규칙 3 — 반대 방향",
                       "4": "규칙 4 — 그 밖", "폐기": "검정력 폐기 — 판정 없음"}[rule], "rule": rule}
    print(json.dumps(out, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
