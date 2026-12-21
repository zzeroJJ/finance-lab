"""e656 — TOM을 뺀 A9 8마스크 합집합 U8의 단일 마스크일(k=1) 523일 중 둘째로 많은
WOM1xDOWW 133일을 빼고 남은 390일에도 2013년 이후 S&P 500 총수익 프리미엄이
10.00bp/일 이상 남는가.

f = mean(y|U8 ∩ k=1 ∩ ¬WOM1xDOWW) - mean(y|non-U8), bp/일, 표본 2013-01-02~2026-11-12,
y = clip(1e4·Δln(adjclose), P1, P99) 후 표본 평균 제거, sp500_tr_yahoo_1d(총수익 지수).
U8 = e458 A9 9마스크 중 TOM을 뺀 8개 합집합. k=그날 발동한 U8 마스크 수. 비마스크 = U8 밖.
간격 10일 초과·|y|>2500 결측.

사용: /home/rakazo/venv/bin/python driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수만 출력하고 f 점값은 내지 않는다.
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
SPX = ROOT / "data/raw/sp500_yahoo_1d.csv"
SPXTR = ROOT / "data/raw/sp500_tr_yahoo_1d.csv"
E458 = D.parent / "e458_phpre_book_marginal"

START, HALF_CUT, END = "2013-01-02", "2019-07-01", "2026-11-12"
K_MDE, BLOCK, B_BOOT = 2.8, 21, 2000
SEED_B = 656001
GAPMAX, RCLIP = 10, 2500.0
DELTA = 10.00
M9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
DROP = "WOM1xDOWW"


def masks():
    spec = importlib.util.spec_from_file_location("e458", E458 / "driver.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    dates, r, mm, rfb, sha, miss = m.build()
    dates = np.asarray(dates)
    if dates.dtype.kind == "i":
        dates = dates.astype("datetime64[D]")
    idx = pd.DatetimeIndex(dates)
    U8 = pd.Series(False, index=idx)
    K = pd.Series(0, index=idx)
    for k in M9:
        if k == "TOM":
            continue
        v = pd.Series(np.asarray(mm[k], bool), index=idx)
        U8 |= v
        K += v.astype(int)
    DROP_S = pd.Series(np.asarray(mm[DROP], bool), index=idx)
    return U8, K, DROP_S, sha


def build():
    U8, K, DROP_S, sha = masks()
    df = pd.read_csv(SPXTR, usecols=["date", "adjclose"], parse_dates=["date"]).dropna().sort_values("date")
    d = df["date"].values.astype("datetime64[D]")
    c = df["adjclose"].values.astype(float)
    gap = np.r_[99, np.diff(d.astype("int64"))]
    r = np.r_[np.nan, 1e4 * np.diff(np.log(c))]
    ok = (gap <= GAPMAX) & np.isfinite(r) & (np.abs(np.nan_to_num(r)) <= RCLIP)
    d, r = d[ok], r[ok]
    k = (d >= np.datetime64(START)) & (d <= np.datetime64(END))
    P = pd.DataFrame({"date": pd.to_datetime(d[k]), "y": r[k]})
    ix = pd.DatetimeIndex(P["date"])
    P["u8"] = U8.reindex(ix).fillna(False).to_numpy(bool)
    P["k"] = K.reindex(ix).fillna(0).to_numpy(int)
    P["drop"] = DROP_S.reindex(ix).fillna(False).to_numpy(bool)
    lo, hi = np.percentile(P["y"].to_numpy(float), [1.0, 99.0])
    P["y"] = P["y"].clip(lower=lo, upper=hi)
    P["y"] = P["y"] - P["y"].mean()
    P["single"] = (P["u8"] & (P["k"] == 1)).to_numpy(bool)
    P["test"] = (P["single"] & (~P["drop"])).to_numpy(bool)
    P["base"] = (~P["u8"]).to_numpy(bool)
    return P, sha


def f_stat(P):
    a = P.loc[P["test"], "y"]
    b = P.loc[P["base"], "y"]
    if len(a) < 10 or len(b) < 30:
        return float("nan")
    v = float(a.mean() - b.mean())
    return v if np.isfinite(v) else float("nan")


def boot(P, B, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    dates = np.unique(P["date"].to_numpy())
    n = len(dates)
    nb = int(np.ceil(n / block))
    pos = {d: i for i, d in enumerate(dates)}
    di = P["date"].map(pos).to_numpy()
    out = []
    for _ in range(B):
        st = rng.integers(0, nb, nb)
        keep = np.zeros(n, bool)
        for s in st:
            keep[s * block:min(s * block + block, n)] = True
        Q = P[keep[di]]
        f = f_stat(Q)
        if np.isfinite(f):
            out.append(f)
    return np.array(out)


def bench():
    out = {}
    for nm, path, col in [("spx_price", SPX, "close"), ("spx_tr", SPXTR, "adjclose")]:
        df = pd.read_csv(path, parse_dates=["date"])
        df = df[["date", col]].dropna().sort_values("date")
        df = df[(df["date"] >= START) & (df["date"] <= END)]
        v = df[col].values.astype(float)
        d = df["date"].values
        mult = v[-1] / v[0]
        yrs = (d[-1] - d[0]).astype("timedelta64[D]").astype(int) / 365.25
        cagr = mult ** (1 / yrs) - 1
        mdd = float(np.min(v / np.maximum.accumulate(v) - 1))
        out[nm] = {"rows": int(len(v)), "first": str(d[0])[:10], "last": str(d[-1])[:10],
                   "multiple": round(float(mult), 4), "cagr_pct": round(100 * float(cagr), 4),
                   "mdd_pct": round(100 * mdd, 4)}
    return out


def main(mode="main"):
    P, sha = build()
    res = {"experiment": "e656_a9_union8_k1_drop_wom1doww", "window": [START, END],
           "rows": int(len(P)), "dates": int(P["date"].nunique()),
           "n_test": int(P["test"].sum()), "n_base": int(P["base"].sum()),
           "n_u8": int(P["u8"].sum()), "n_single_in_u8": int(P["single"].sum()),
           "n_overlap_in_u8": int((P["u8"] & (P["k"] >= 2)).sum()),
           "n_drop_in_single": int((P["single"] & P["drop"]).sum()),
           "share_test_pct": round(100 * float(P["test"].mean()), 4),
           "sha": sha[:16] if isinstance(sha, str) else sha}

    if mode == "power":
        v = boot(P, 400, SEED_B)
        se = float(v.std(ddof=1)) if len(v) > 5 else float("nan")
        res.update({"se": round(se, 4), "mde": round(K_MDE * se, 4) if np.isfinite(se) else None,
                    "f_hidden": True})
        print(json.dumps(res, indent=1, ensure_ascii=False))
        return res

    f = f_stat(P)
    v = boot(P, B_BOOT, SEED_B)
    se = float(v.std(ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    res.update({"f": round(f, 4), "se": round(se, 4), "mde": round(K_MDE * se, 4),
                "p_boot": round(p, 4),
                "ci95": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]})
    half = []
    for lo, hi in [(START, HALF_CUT), (HALF_CUT, "2027-01-01")]:
        m = (P["date"] >= np.datetime64(lo)) & (P["date"] < np.datetime64(hi))
        half.append(round(f_stat(P[m]), 4))
    res["half"] = half

    if mode == "sens":
        blk = {}
        for bk, sd in [(63, 656002), (126, 656003)]:
            vv = boot(P, 1000, sd, block=bk)
            blk[str(bk)] = {"se": round(float(vv.std(ddof=1)), 4),
                            "p": round(float((np.sum(np.abs(vv - f) >= abs(f)) + 1) / (len(vv) + 1)), 4)}
        res["blocks"] = blk
        yr = pd.to_datetime(P["date"]).dt.year
        yrs = {}
        for y0, y1, lab in [(2013, 2019, "2013_2019"), (2020, 2026, "2020_2026")]:
            m = ((yr >= y0) & (yr <= y1)).to_numpy(bool)
            yrs[lab] = round(f_stat(P[m]), 4)
        res["periods"] = yrs
        m = (yr != 2020).to_numpy(bool)
        res["ex2020_f"] = round(f_stat(P[m]), 4)
        res["test_dates"] = int(P.loc[P["test"], "date"].nunique())
        res["share_test_days_pct"] = round(100 * res["test_dates"] / res["dates"], 4)
        res["u8_dates"] = int(P.loc[P["u8"], "date"].nunique())
        res["single_in_u8_dates"] = int(P.loc[P["single"], "date"].nunique())
        res["overlap_in_u8_dates"] = int(P.loc[P["u8"] & (P["k"] >= 2), "date"].nunique())
        Q = P.copy()
        Q["test"] = (Q["test"] & (Q["date"] >= np.datetime64("2020-01-01"))).to_numpy(bool)
        res["ex2020_single_f"] = round(f_stat(Q), 4)
        Q2 = P.copy()
        Q2["test"] = (Q2["u8"] & (Q2["k"] >= 2)).to_numpy(bool)
        res["overlap_only_f"] = round(f_stat(Q2), 4)
        res["overlap_only_n_test"] = int(Q2["test"].sum())
        Q3 = P.copy()
        Q3["test"] = (Q3["single"] & Q3["drop"]).to_numpy(bool)
        res["dropped_single_only_f"] = round(f_stat(Q3), 4)
        res["dropped_single_only_n_test"] = int(Q3["test"].sum())
        res["bench"] = bench()
        res["feasible"] = bool(res["mde"] <= DELTA)

    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def selftest():
    rng = np.random.default_rng(7)
    days = pd.date_range("2013-01-02", periods=3500)
    n = 3500
    test = rng.random(n) < 0.11
    y = rng.normal(0, 5, n)
    y[test] += 11.0
    P = pd.DataFrame({"date": days, "y": y, "test": test, "base": ~test})
    f = f_stat(P)
    P2, sha = build()
    resid = float(abs(P2["y"].mean()))
    print(json.dumps({"selftest_f": round(f, 4), "ok": bool(abs(f - 11.0) < 2.0),
                      "mean_resid": resid, "rows_full": int(len(P2)),
                      "dates_full": int(P2["date"].nunique()),
                      "n_test": int(P2["test"].sum()),
                      "n_single": int(P2["single"].sum()),
                      "n_drop_in_single": int((P2["single"] & P2["drop"]).sum()),
                      "n_u8": int(P2["u8"].sum()),
                      "overlap_in_u8": int((P2["u8"] & (P2["k"] >= 2)).sum()),
                      "test_subset_of_single": bool((P2["test"] <= P2["single"]).all()),
                      "test_disjoint_drop": bool(not (P2["test"] & P2["drop"]).any()),
                      "test_disjoint_overlap": bool(not (P2["test"] & (P2["k"] >= 2)).any())}, ensure_ascii=False))


if __name__ == "__main__":
    m = sys.argv[1] if len(sys.argv) > 1 else "main"
    if m == "selftest":
        selftest()
    else:
        main(m)
