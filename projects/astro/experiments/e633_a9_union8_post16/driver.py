"""e633 — TOM을 뺀 A9 8마스크 합집합의 2013년 이후 프리미엄이 16시장 패널에서 남는가.

f = mean(y|U8) − mean(y|¬U8) on 2013-01-02~2026-10-22, bp/일.
U8 = e458 A9 9마스크 중 TOM을 뺀 8개 합집합.
y = 1e4·Δlog(Close), 시장 평균 제거, 16시장 패널(e569·e627·e628과 같은 표본),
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
BUNDLE = ROOT / "data/raw/global_index_bundle_20261022"
E458 = D.parent / "e458_phpre_book_marginal"

START, POST_START, HALF_CUT, END = "1990-01-02", "2013-01-02", "2019-07-01", "2026-10-22"
K_MDE, BLOCK, B_BOOT = 2.8, 21, 2000
SEED_B = 633001
GAPMAX, RCLIP = 10, 2500.0
NAMES = ["gspc", "aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse",
         "hsi", "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]
M9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]


def rets(path):
    df = pd.read_csv(path, parse_dates=["Date"])
    df = df[["Date", "Close"]].dropna().sort_values("Date")
    d = df["Date"].values.astype("datetime64[D]")
    c = df["Close"].values.astype(float)
    gap = np.r_[99, np.diff(d.astype("int64"))]
    y = np.r_[np.nan, 1e4 * np.diff(np.log(c))]
    ok = (gap <= GAPMAX) & np.isfinite(y) & (np.abs(np.nan_to_num(y)) <= RCLIP)
    return d[ok], y[ok]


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


def build(names=NAMES):
    U8, sha = union8()
    frames = []
    for nm in names:
        p = ROOT / "data/raw/sp500_yahoo_1d_20261022.csv" if nm == "gspc" else (BUNDLE / f"{nm}.csv")
        d, y = rets(p)
        k = (d >= np.datetime64(START)) & (d <= np.datetime64(END))
        d, y = d[k], y[k]
        f = pd.DataFrame({"date": d, "market": nm, "y": y})
        f["u8"] = U8.reindex(pd.DatetimeIndex(d)).fillna(False).to_numpy(bool)
        frames.append(f)
    P = pd.concat(frames, ignore_index=True)
    P["y"] = P["y"] - P.groupby("market")["y"].transform("mean")
    return P, sha


def f_stat(P):
    a = P[P["u8"].to_numpy(bool)]
    b = P[~P["u8"].to_numpy(bool)]
    return float(a["y"].mean() - b["y"].mean()), int(len(a)), int(len(b))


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
        if Q.empty:
            continue
        f, _, _ = f_stat(Q)
        if np.isfinite(f):
            out.append(f)
    return np.array(out)


def main(mode="main"):
    P, sha = build()
    P = P[P["date"] >= np.datetime64(POST_START)].reset_index(drop=True)
    res = {"experiment": "e633_a9_union8_post16", "window": [POST_START, END],
           "rows": int(len(P)), "dates": int(P["date"].nunique()),
           "markets": len(NAMES), "n_u8": int(P["u8"].sum()), "sha": sha[:16] if isinstance(sha, str) else sha}

    if mode == "power":
        v = boot(P, 400, SEED_B)
        se = float(v.std(ddof=1)) if len(v) > 5 else float("nan")
        res.update({"se": round(se, 4), "mde": round(K_MDE * se, 4) if np.isfinite(se) else None,
                    "n_u8_post": int(P["u8"].sum()), "n_non_post": int((~P["u8"]).sum()), "f_hidden": True})
        print(json.dumps(res, indent=1, ensure_ascii=False))
        return res

    f, n1, n0 = f_stat(P)
    v = boot(P, B_BOOT, SEED_B)
    se = float(v.std(ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    res.update({"f": round(f, 4), "se": round(se, 4), "mde": round(K_MDE * se, 4),
                "p_boot": round(p, 4), "n_u8_post": n1, "n_non_post": n0,
                "ci95": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]})

    a = P[P["u8"].to_numpy(bool)]
    b = P[~P["u8"].to_numpy(bool)]
    half = []
    for lo, hi in [(POST_START, HALF_CUT), (HALF_CUT, "2027-01-01")]:
        am = (a["date"] >= np.datetime64(lo)) & (a["date"] < np.datetime64(hi))
        bm = (b["date"] >= np.datetime64(lo)) & (b["date"] < np.datetime64(hi))
        half.append(round(float(a.loc[am, "y"].mean() - b.loc[bm, "y"].mean()), 4))
    res["half"] = half

    if mode == "sens":
        blk = {}
        for bk, sd in [(63, 633002), (126, 633003)]:
            vv = boot(P, 1000, sd, block=bk)
            blk[str(bk)] = {"se": round(float(vv.std(ddof=1)), 4),
                            "p": round(float((np.sum(np.abs(vv - f) >= abs(f)) + 1) / (len(vv) + 1)), 4)}
        res["blocks"] = blk
        pm = {}
        for nm in NAMES:
            Q = P[P.market == nm]
            fa, _, _ = f_stat(Q)
            pm[nm] = round(fa, 3)
        res["per_market"] = pm
        res["n_positive"] = int(sum(1 for x in pm.values() if x > 0))
        res["n_feasible"] = int(res["mde"] <= 8.0)

    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def selftest():
    rng = np.random.default_rng(7)
    days = pd.date_range("2013-01-01", periods=4000).values
    n = 4000 * 4
    P = pd.DataFrame({"date": np.repeat(days, 4),
                      "market": np.tile(["a", "b", "c", "d"], 4000),
                      "u8": rng.random(n) < 0.25,
                      "y": rng.normal(0, 10, n)})
    P.loc[P["u8"], "y"] += 8.5
    f, _, _ = f_stat(P)
    print(json.dumps({"selftest_f": round(f, 4), "ok": bool(f > 0)}))


if __name__ == "__main__":
    m = sys.argv[1] if len(sys.argv) > 1 else "main"
    selftest() if m == "selftest" else main(m)
