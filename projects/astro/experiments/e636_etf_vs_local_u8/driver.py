"""e636 — A9 8마스크 합집합(TOM 제외)의 2013년 이후 마스크일 프리미엄이
미국 상장 국가 ETF에서 같은 나라 현지 지수보다 10.00bp/일 이상 큰가.

f = mean_m [ (mean(y_etf|U8) - mean(y_etf|~U8)) - (mean(y_idx|U8) - mean(y_idx|~U8)) ]
    = 같은 날짜 짝 12개국(ETF-현지 지수)의 프리미엄 차이 평균, bp/일.
y = 1e4·Δlog(Close), 간격 10일 초과·|y|>2500 결측, ETF와 현지 지수 모두 자기 전일 종가 기준.
U8 = e458 A9 9마스크 중 TOM을 뺀 8개 합집합.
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
EW = ROOT / "data/raw/e307_ew_20261113"
IDX = ROOT / "data/raw/e307_idx15_20261113"
E458 = D.parent / "e458_phpre_book_marginal"

START, POST_START, HALF_CUT, END = "2013-01-02", "2013-01-02", "2019-07-01", "2026-11-12"
K_MDE, BLOCK, B_BOOT = 2.8, 21, 2000
SEED_B = 636001
GAPMAX, RCLIP = 10, 2500.0
PAIRS = [("EWA", "axjo"), ("EWG", "gdaxi"), ("EWH", "hsi"), ("EWJ", "n225"),
         ("EWL", "ssmi"), ("EWN", "aex"), ("EWP", "ibex"), ("EWQ", "fchi"),
         ("EWS", "sti"), ("EWT", "twii"), ("EWY", "ks11"), ("EWZ", "bvsp")]
M9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]


def rets(path):
    df = pd.read_csv(path, usecols=["Date", "Close"], parse_dates=["Date"])
    df = df.dropna(subset=["Date", "Close"]).sort_values("Date").drop_duplicates("Date")
    d = df["Date"].values.astype("datetime64[D]")
    c = df["Close"].values.astype(float)
    keep = np.r_[False, np.diff(d.astype("int64")) <= GAPMAX]
    d, c = d[keep], c[keep]
    gap = np.r_[99, np.diff(d.astype("int64"))]
    y = np.r_[np.nan, 1e4 * np.diff(np.log(c))]
    ok = (gap > 0) & (gap <= GAPMAX) & np.isfinite(y) & (np.abs(np.nan_to_num(y)) <= RCLIP)
    return pd.DataFrame({"date": d[ok], "y": y[ok]})


def union8():
    spec = importlib.util.spec_from_file_location("e458", E458 / "driver.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    dates, r, mm, rfb, sha, miss = m.build()
    dates = np.asarray(dates)
    if dates.dtype.kind == "i":
        dates = dates.astype("datetime64[D]")
    U = np.zeros(len(dates), bool)
    for k in M9:
        if k == "TOM":
            continue
        U |= np.asarray(mm[k], bool)
    return pd.Series(U, index=pd.DatetimeIndex(dates)), sha


def build():
    U8, sha = union8()
    frames = []
    for etf, idx in PAIRS:
        e = rets(EW / f"{etf}.csv").rename(columns={"y": "ye"})
        i = rets(IDX / f"{idx}.csv").rename(columns={"y": "yi"})
        m = e.merge(i, on="date", how="inner")
        m = m[(m["date"] >= np.datetime64(POST_START)) & (m["date"] <= np.datetime64(END))]
        m["u8"] = U8.reindex(pd.DatetimeIndex(m["date"])).fillna(False).to_numpy(bool)
        m["pair"] = f"{etf}-{idx}"
        # signed long rows: +etf, -idx so pooled difference == difference of premia
        frames.append(pd.DataFrame({"date": m["date"], "pair": m["pair"], "u8": m["u8"], "y": m["ye"]}))
        frames.append(pd.DataFrame({"date": m["date"], "pair": m["pair"], "u8": m["u8"], "y": -m["yi"]}))
    P = pd.concat(frames, ignore_index=True)
    return P, sha


def f_stat(P):
    """equal-weight across pairs: mean over pairs of (mean y|u8 - mean y|~u8)."""
    a = P[P["u8"].to_numpy(bool)].groupby("pair")["y"].mean()
    b = P[~P["u8"].to_numpy(bool)].groupby("pair")["y"].mean()
    diff = a - b
    return float(diff.mean()), dict(diff.round(3))


def boot(P, B, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    dates = np.unique(P["date"].to_numpy())
    n = len(dates)
    nb = int(np.ceil(n / block))
    pos = {d: k for k, d in enumerate(dates)}
    di = P["date"].map(pos).to_numpy()
    out = []
    for _ in range(B):
        st = rng.integers(0, nb, nb)
        keep = np.zeros(n, bool)
        for s in st:
            keep[s * block:min(s * block + block, n)] = True
        Q = P[keep[di]]
        if Q.empty:
            continue
        f, _ = f_stat(Q)
        if np.isfinite(f):
            out.append(f)
    return np.array(out)


def main(mode="main"):
    P, sha = build()
    res = {"experiment": "e636_etf_vs_local_u8", "window": [POST_START, END],
           "rows": int(len(P) // 2), "dates": int(P["date"].nunique()),
           "pairs": len(PAIRS), "n_u8_days": int(P.drop_duplicates("date")["u8"].sum()),
           "sha": sha[:16] if isinstance(sha, str) else sha}

    if mode == "power":
        v = boot(P, 400, SEED_B)
        se = float(v.std(ddof=1)) if len(v) > 5 else float("nan")
        res.update({"se": round(se, 4), "mde": round(K_MDE * se, 4) if np.isfinite(se) else None,
                    "f_hidden": True})
        print(json.dumps(res, indent=1, ensure_ascii=False))
        return res

    f, per_pair = f_stat(P)
    v = boot(P, B_BOOT, SEED_B)
    se = float(v.std(ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    res.update({"f": round(f, 4), "se": round(se, 4), "mde": round(K_MDE * se, 4),
                "p_boot": round(p, 4),
                "ci95": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]})
    a = P[P["u8"].to_numpy(bool)]
    b = P[~P["u8"].to_numpy(bool)]
    half = []
    for lo, hi in [(POST_START, HALF_CUT), (HALF_CUT, "2027-01-01")]:
        A = a[(a["date"] >= np.datetime64(lo)) & (a["date"] < np.datetime64(hi))]
        Bq = b[(b["date"] >= np.datetime64(lo)) & (b["date"] < np.datetime64(hi))]
        d = A.groupby("pair")["y"].mean() - Bq.groupby("pair")["y"].mean()
        half.append(round(float(d.mean()), 4))
    res["half"] = half
    res["per_pair"] = per_pair
    res["n_pair_pos"] = int(sum(1 for x in per_pair.values() if x > 0))

    if mode == "sens":
        blk = {}
        for bk, sd in [(63, 636002), (126, 636003)]:
            vv = boot(P, 1000, sd, block=bk)
            blk[str(bk)] = {"se": round(float(vv.std(ddof=1)), 4),
                            "p": round(float((np.sum(np.abs(vv - f) >= abs(f)) + 1) / (len(vv) + 1)), 4)}
        res["blocks"] = blk
        # separate legs: etf premium and local index premium
        pe, pi = {}, {}
        for etf, idx in PAIRS:
            Q = P[P["pair"] == f"{etf}-{idx}"]
            fq, _ = f_stat(Q)
            pe[f"{etf}-{idx}"] = round(fq, 3)
        res["paired_diff"] = pe

    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def selftest():
    rng = np.random.default_rng(7)
    days = pd.date_range("2013-01-01", periods=3000).values
    pairs = ["p1", "p2", "p3"]
    rows = []
    u8d = rng.random(len(days)) < 0.25
    for p in pairs:
        for s in (1, -1):
            rows.append(pd.DataFrame({"date": days, "pair": p, "u8": u8d,
                                      "y": rng.normal(0, 10, len(days)) + (8.5 if s == 1 else 0.0) * u8d}))
    P = pd.concat(rows, ignore_index=True)
    f, _ = f_stat(P)
    print(json.dumps({"selftest_f": round(f, 4), "ok": bool(f > 0)}))


if __name__ == "__main__":
    m = sys.argv[1] if len(sys.argv) > 1 else "main"
    selftest() if m == "selftest" else main(m)
