"""e603 — Eb3 재현·감쇠: 모멘텀(UMD) 프리미엄이 게재(1993) 이후 감쇠했는가.

f = 252*(mean(Mom 1994-01-01 이후) - mean(Mom 1993-12-31 이전)) %p/년.
음수 = 게재 이후 프리미엄 감소. δ* 는 검정력 점검 뒤 잠금.
자료: Fama-French momentum factor daily(Mom), 1926-11-03~2026-09-30.
BLOCK=63, B=2000, seed=603001.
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
FF = ROOT / "data/raw/ff_momentum_daily.csv"
TR = ROOT / "data/raw/sp500_tr_yahoo_1d.csv"

DELTA = 9.00
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 603001
CUT = "1994-01-01"
H1A, H1B = ("1926-11-03", "1960-12-31"), ("1994-01-01", "2010-12-31")
H2A, H2B = ("1961-01-01", "1993-12-31"), ("2011-01-01", "2026-09-30")


def load():
    lines = Path(FF).read_text(errors="ignore").splitlines()
    hdr = next(i for i, ln in enumerate(lines) if ln.strip() == ",Mom")
    ff = pd.read_csv(FF, skiprows=hdr)
    ff.columns = [c.strip() for c in ff.columns]
    ff = ff.rename(columns={ff.columns[0]: "Date"})
    ff["Date"] = pd.to_datetime(ff["Date"].astype(str), format="%Y%m%d", errors="coerce")
    ff = ff.dropna(subset=["Date", "Mom"]).sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
    ff["Mom"] = pd.to_numeric(ff["Mom"], errors="coerce")
    ok = (ff["Mom"].to_numpy(float) > -50) & (ff["Mom"].to_numpy(float) < 50)
    ff = ff.loc[ok].reset_index(drop=True)
    return ff


def f_from(pre, post):
    return 252.0 * (float(np.mean(post)) - float(np.mean(pre)))


def boot_diff(pre, post, nb, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    pre_v = np.empty((nb, len(pre)))
    post_v = np.empty((nb, len(post)))
    for b in range(nb):
        for arr, store in ((pre, pre_v), (post, post_v)):
            n = len(arr)
            st = rng.integers(0, n, int(np.ceil(n / block)))
            ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
            store[b] = arr[ii]
    return 252.0 * (post_v.mean(axis=1) - pre_v.mean(axis=1))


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
    dates = ff["Date"]
    r = ff["Mom"].to_numpy(float)
    pre = r[(dates < CUT).to_numpy()]
    post = r[(dates >= CUT).to_numpy()]
    n = len(r)
    if mode == "power":
        v = boot_diff(pre, post, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        out = {"experiment": "e603_eb3_momentum_decay", "rows": n, "pre": len(pre), "post": len(post),
               "dates": [str(dates.iloc[0].date()), str(dates.iloc[-1].date())],
               "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
               "delta": DELTA, "feasible": bool(K_MDE * se <= DELTA)}
        print(json.dumps(out, indent=1))
        (D / "power_out.txt").write_text(json.dumps({"se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
                                                      "rows": n, "pre": len(pre), "post": len(post)}, indent=1))
        return
    f = f_from(pre, post)
    if mode == "main":
        v = boot_diff(pre, post, B, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
        lo, hi = np.percentile(v - f + f, [2.5, 97.5])
        def seg(a, b):
            return r[((dates >= a) & (dates <= b)).to_numpy()]
        h1 = f_from(seg(*H1A), seg(*H1B))
        h2 = f_from(seg(*H2A), seg(*H2B))
        out = {"experiment": "e603_eb3_momentum_decay", "rows": n, "pre_n": len(pre), "post_n": len(post),
               "dates": [str(dates.iloc[0].date()), str(dates.iloc[-1].date())], "cut": CUT,
               "f": round(f, 4), "se": round(se, 4), "mde": round(K_MDE * se, 4), "delta": DELTA,
               "p_main": round(p, 4), "ci95": [round(float(lo), 4), round(float(hi), 4)],
               "pre_annual": round(252 * float(pre.mean()), 4),
               "post_annual": round(252 * float(post.mean()), 4),
               "halves": [round(h1, 4), round(h2, 4)],
               "rule": ("1" if (f <= -DELTA and p < .05 and h1 < 0 and h2 < 0) else
                        "2" if (abs(f) < DELTA and K_MDE * se <= DELTA) else
                        "3" if (f >= DELTA and p < .05 and h1 > 0 and h2 > 0) else "4")}
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "main_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "result.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if mode == "sens":
        out = {}
        for blk, sd in ((21, SEED_B + 1), (126, SEED_B + 2), (252, SEED_B + 3), (63, SEED_B + 4)):
            v = boot_diff(pre, post, 1000, sd, block=blk)
            out[f"block{blk}"] = {"se": round(float(np.nanstd(v, ddof=1)), 4),
                                  "p": round(float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1)), 4)}
        q05, q95 = np.percentile(r, [5, 95])
        adj = 252.0 * (float(np.mean(post[(post >= q05) & (post <= q95)])) - float(np.mean(pre[(pre >= q05) & (pre <= q95)])))
        out["trim5_f"] = round(adj, 4)
        out["median_pre_post"] = [round(252 * float(np.median(pre)), 4), round(252 * float(np.median(post)), 4)]
        for c in ("1992-01-01", "1994-01-01", "1996-01-01"):
            out[f"cut_{c[:4]}"] = round(f_from(r[(dates < c).to_numpy()], r[(dates >= c).to_numpy()]), 4)
        crisis = ((dates >= "1973-01-01") & (dates <= "1974-12-31")) | ((dates >= "2007-10-01") & (dates <= "2009-06-30")) | ((dates >= "2020-02-01") & (dates <= "2020-06-30"))
        cm = ~np.asarray(crisis)
        out["excl_crisis"] = round(f_from(r[(cm) & (dates < CUT).to_numpy()], r[(cm) & (dates >= CUT).to_numpy()]), 4)
        out["bh_total_return"] = bh_tr(pd.Timestamp("1988-01-04"), pd.Timestamp("2026-09-23"))
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if mode == "selftest":
        f_direct = 252.0 * (float(post.sum()) / len(post) - float(pre.sum()) / len(pre))
        rt = r.copy()
        rt[(dates >= CUT).to_numpy()] += 0.01
        f_toy = 252.0 * (float(rt[(dates >= CUT).to_numpy()].mean()) - float(rt[(dates < CUT).to_numpy()].mean()))
        out = {"direct_f": round(f, 4), "match": bool(abs(f - f_direct) < 1e-12),
               "toy_f": round(f_toy, 4), "toy_delta": round(f_toy - f, 4), "toy_expected": 2.52,
               "rows": n, "pre_n": len(pre), "post_n": len(post),
               "first": str(dates.iloc[0].date()), "last": str(dates.iloc[-1].date()),
               "mom_min": round(float(r.min()), 4), "mom_max": round(float(r.max()), 4)}
        print(json.dumps(out, indent=1))
        (D / "selftest_out.txt").write_text(json.dumps(out, indent=1))
        return


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
