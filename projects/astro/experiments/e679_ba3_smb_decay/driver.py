"""e679 — Ba3 감쇠·편향: 소형주 프리미엄(SMB)이 1993년 이후 감쇠했는가.

f = 252 * (mean(SMB 1926-07-01~1992-12-31) - mean(SMB 1993-01-01~2026-09-30)) %p/년.
양수 = 게재(1993) 전보다 이후 프리미엄이 작다. δ* 8.00 %p/년.
자료: ff_factors_daily.csv 1926-07-01~2026-09-30. BLOCK=63, B=2000, seed=679001.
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

DELTA = 8.0
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 679001
CUT = np.datetime64("1993-01-01")
HALF = "1977-01-01"


def load():
    ff = pd.read_csv(FF, skiprows=4)
    ff.columns = [c.strip() for c in ff.columns]
    ff = ff.rename(columns={ff.columns[0]: "Date"})
    ff["Date"] = pd.to_datetime(ff["Date"].astype(str), format="%Y%m%d", errors="coerce")
    ff["SMB"] = pd.to_numeric(ff["SMB"], errors="coerce")
    ff = ff.dropna(subset=["Date", "SMB"]).sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
    ok = (ff["SMB"].to_numpy(float) > -50) & (ff["SMB"].to_numpy(float) < 50)
    return ff.loc[ok].reset_index(drop=True)


def f_from(dates, r):
    pre = dates < CUT
    return 252.0 * (float(r[pre].mean()) - float(r[~pre].mean()))


def boot(dates, r, nb, seed, block=BLOCK):
    n = len(r)
    d64 = dates.astype("datetime64[D]").astype("int64")
    rng = np.random.default_rng(seed)
    out = np.empty(nb)
    for b in range(nb):
        st = rng.integers(0, n, int(np.ceil(n / block)))
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        dd = d64[ii].astype("datetime64[D]")
        rr = r[ii]
        pre = dd < CUT
        out[b] = 252.0 * (rr[pre].mean() - rr[~pre].mean()) if pre.any() and (~pre).any() else np.nan
    return out


def main(mode="main"):
    ff = load()
    dates = ff["Date"].to_numpy().astype("datetime64[D]")
    r = ff["SMB"].to_numpy(float)
    n = len(r)
    f = f_from(dates, r)
    if mode == "power":
        v = boot(dates, r, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        out = {"experiment": "e679_ba3_smb_decay", "rows": n,
               "pre": int((dates < CUT).sum()), "post": int((dates >= CUT).sum()),
               "dates": [str(dates[0]), str(dates[-1])],
               "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4), "delta": DELTA,
               "feasible": bool(K_MDE * se <= DELTA)}
        print(json.dumps(out, indent=1))
        (D / "power_out.txt").write_text(json.dumps(out, indent=1))
        return
    if mode == "selftest":
        out = {"f": round(f, 4), "direct": bool(abs(f - 252.0 * (r[dates < CUT].mean() - r[dates >= CUT].mean())) < 1e-12),
               "rows": n, "pre": int((dates < CUT).sum()), "post": int((dates >= CUT).sum()),
               "first": str(dates[0]), "last": str(dates[-1]), "toy_note": "constant shift 0"}
        print(json.dumps(out, indent=1))
        (D / "selftest_out.txt").write_text(json.dumps(out, indent=1))
        return
    if mode == "sens":
        out = {}
        for blk, sd in ((21, SEED_B + 1), (126, SEED_B + 2), (252, SEED_B + 3), (63, SEED_B + 4)):
            v = boot(dates, r, 1000, sd, block=blk)
            out["block%d" % blk] = {"se": round(float(np.nanstd(v, ddof=1)), 4),
                                    "p": round(float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1)), 4)}
        for cut in ("1983-01-01", "1993-01-01", "2003-01-01"):
            cc = np.datetime64(cut)
            pre = dates < cc
            out["cut_" + cut[:4]] = round(252.0 * (r[pre].mean() - r[~pre].mean()), 4)
        out["median_pre"] = round(252 * float(np.median(r[dates < CUT])), 4)
        out["median_post"] = round(252 * float(np.median(r[dates >= CUT])), 4)
        tr = pd.read_csv(TR, parse_dates=["date"])[["date", "adjclose"]].dropna().sort_values("date")
        tr = tr[(tr["date"] >= "1988-01-04") & (tr["date"] <= "2026-11-18")]
        c = tr["adjclose"].to_numpy(float)
        out["bh_tr"] = {"multiple": round(float(c[-1] / c[0]), 4),
                        "cagr_pct": round(float((((c[-1] / c[0]) ** (252.0 / len(c))) - 1) * 100), 4),
                        "mdd_pct": round(float((c / np.maximum.accumulate(c) - 1).min() * 100), 4)}
        print(json.dumps(out, indent=1))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1))
        return
    v = boot(dates, r, B, SEED_B)
    se = float(np.nanstd(v, ddof=1))
    mde = K_MDE * se
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    lo, hi = np.percentile(v - f, [2.5, 97.5])
    hc = np.datetime64(HALF)
    f1 = f_from(dates[dates < hc], r[dates < hc])
    f2 = f_from(dates[dates >= hc], r[dates >= hc])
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
    out = {"experiment": "e679_ba3_smb_decay", "window": [str(dates[0]), str(dates[-1])],
           "rows": n, "pre_rows": int((dates < CUT).sum()), "post_rows": int((dates >= CUT).sum()),
           "pre_annual": round(252.0 * float(r[dates < CUT].mean()), 4),
           "post_annual": round(252.0 * float(r[dates >= CUT].mean()), 4),
           "f": round(f, 4), "se": round(se, 4), "mde": round(mde, 4), "delta": DELTA,
           "p_boot": round(p, 4), "ci95": [round(f + lo, 4), round(f + hi, 4)],
           "half": {"split": HALF, "f1": round(f1, 4), "f2": round(f2, 4)},
           "verdict": {"1": "규칙 1 — 가설 방향", "2": "규칙 2 — 차이 없음", "3": "규칙 3 — 반대 방향",
                       "4": "규칙 4 — 그 밖", "폐기": "검정력 폐기 — 판정 없음"}[rule], "rule": rule,
           "feasible": bool(mde <= DELTA)}
    print(json.dumps(out, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
