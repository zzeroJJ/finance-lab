"""e622 — A9 TOM 프리미엄의 2013년 이후 붕괴가 미국 밖 15개 시장에서도 같은가.

f = [mean(y|TOM)−mean(y|¬TOM)]_post − [같은 차이]_pre, bp/일.
pre = 1990-01-02~2012-12-31, post = 2013-01-02~2026-10-22.
y = 1e4·Δlog(Close), 시장 평균 제거, 비미국 15시장 패널. m = TOM(e458 정의 그대로).

사용: python3 driver.py [power|main|sens|selftest]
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

START, PRE_END, POST_START, HALF_CUT, END = "1990-01-02", "2012-12-31", "2013-01-02", "2019-07-01", "2026-10-22"
K_MDE, BLOCK, B_BOOT = 2.8, 21, 2000
SEED_B = 622001
GAPMAX, RCLIP = 10, 2500.0
NAMES = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse",
         "hsi", "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]
EUROPE = ["aex", "fchi", "gdaxi", "ibex", "ssmi", "ftse"]
ASIA = ["axjo", "bsesn", "hsi", "ks11", "sti", "twii", "n225"]
AMER = ["bvsp", "gsptse"]


def rets(path):
    df = pd.read_csv(path, parse_dates=["Date"])
    df = df[["Date", "Close"]].dropna().sort_values("Date")
    d = df["Date"].values.astype("datetime64[D]")
    c = df["Close"].values.astype(float)
    gap = np.r_[99, np.diff(d.astype("int64"))]
    y = np.r_[np.nan, 1e4 * np.diff(np.log(c))]
    ok = (gap <= GAPMAX) & np.isfinite(y) & (np.abs(np.nan_to_num(y)) <= RCLIP)
    return d[ok], y[ok]


def tom_mask():
    spec = importlib.util.spec_from_file_location("e458", E458 / "driver.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    dates, r, mm, rfb, sha, miss = m.build()
    dates = np.asarray(dates)
    if dates.dtype.kind == "i":
        dates = dates.astype("datetime64[D]")
    return pd.Series(np.asarray(mm["TOM"], bool), index=pd.DatetimeIndex(dates)), sha


def build(names=NAMES):
    M, sha = tom_mask()
    frames = []
    for nm in names:
        p = BUNDLE / f"{nm}.csv"
        d, y = rets(p)
        k = (d >= np.datetime64(START)) & (d <= np.datetime64(END))
        d, y = d[k], y[k]
        f = pd.DataFrame({"date": d, "market": nm, "y": y})
        f["tom"] = M.reindex(pd.DatetimeIndex(d)).fillna(False).to_numpy(bool)
        frames.append(f)
    P = pd.concat(frames, ignore_index=True)
    P["y"] = P["y"] - P.groupby("market")["y"].transform("mean")
    P["post"] = P["date"] >= np.datetime64(POST_START)
    return P, sha


def diff_mean(P):
    a = P[P["tom"].to_numpy(bool)]
    b = P[~P["tom"].to_numpy(bool)]
    pa = a["post"].to_numpy(bool)
    pb = b["post"].to_numpy(bool)
    return (a["y"].to_numpy()[pa].mean() - b["y"].to_numpy()[pb].mean(),
            a["y"].to_numpy()[~pa].mean() - b["y"].to_numpy()[~pb].mean(),
            int(pa.sum()), int((~pa).sum()), int((~pb).sum()))


def f_stat(P):
    p, q, n1, n0, nb = diff_mean(P)
    return float(p - q), n1, n0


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
    res = {"experiment": "e622_nous_tom_collapse", "window": [START, END],
           "pre": [START, PRE_END], "post": [POST_START, END],
           "rows": int(len(P)), "dates": int(P["date"].nunique()),
           "markets": len(NAMES), "n_tom": int(P["tom"].sum()), "sha": sha[:16] if isinstance(sha, str) else sha}

    if mode == "power":
        v = boot(P, 400, SEED_B)
        se = float(v.std(ddof=1)) if len(v) > 5 else float("nan")
        _, n1, n0 = f_stat(P) if False else (None, int(P[(P["tom"]) & P["post"]].shape[0]), int(P[(P["tom"]) & ~P["post"]].shape[0]))
        res.update({"se": round(se, 4), "mde": round(K_MDE * se, 4) if np.isfinite(se) else None,
                    "n_tom_post": n1, "n_tom_pre": n0, "f_hidden": True})
        print(json.dumps(res, indent=1, ensure_ascii=False))
        return res

    f, n1, n0 = f_stat(P)
    v = boot(P, B_BOOT, SEED_B)
    se = float(v.std(ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    res.update({"f": round(f, 4), "se": round(se, 4), "mde": round(K_MDE * se, 4),
                "p_boot": round(p, 4), "n_tom_post": n1, "n_tom_pre": n0,
                "ci95": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]})

    # post halves: split post at HALF_CUT; each half DiD = post-half diff - pre diff
    a = P[P["tom"].to_numpy(bool)]
    b = P[~P["tom"].to_numpy(bool)]
    pre_diff = a.loc[~a["post"], "y"].mean() - b.loc[~b["post"], "y"].mean()
    half = []
    for lo, hi in [(POST_START, HALF_CUT), (HALF_CUT, END)]:
        am = (a["date"] >= np.datetime64(lo)) & (a["date"] < np.datetime64(hi))
        bm = (b["date"] >= np.datetime64(lo)) & (b["date"] < np.datetime64(hi))
        half.append(round(float(a.loc[am, "y"].mean() - b.loc[bm, "y"].mean() - pre_diff), 4))
    res["half"] = half

    if mode == "sens":
        out = {}
        for label, names in [("europe6", EUROPE), ("asia7", ASIA), ("amer2", AMER)]:
            Pn, _ = build(names)
            out[label] = round(f_stat(Pn)[0], 4)
        res["region"] = out
        blk = {}
        for bk, sd in [(63, 622002), (126, 622003)]:
            vv = boot(P, 1000, sd, block=bk)
            blk[str(bk)] = {"se": round(float(vv.std(ddof=1)), 4),
                            "p": round(float((np.sum(np.abs(vv - f) >= abs(f)) + 1) / (len(vv) + 1)), 4)}
        res["blocks"] = blk
        res["n_feasible"] = int(res["mde"] <= 12.0)

    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def selftest():
    rng = np.random.default_rng(7)
    n = 1200
    P = pd.DataFrame({"date": pd.date_range("2000-01-01", periods=n).values,
                      "market": "x", "tom": rng.random(n) < 0.25,
                      "y": rng.normal(0, 10, n)})
    P["y"] = P["y"] + np.where(P["tom"], -3.0, 0.0)
    P["post"] = np.arange(n) >= n // 2
    f, _, _ = f_stat(P)
    print(json.dumps({"selftest_f": round(f, 4), "ok": bool(abs(f) < 5)}))


if __name__ == "__main__":
    m = sys.argv[1] if len(sys.argv) > 1 else "main"
    selftest() if m == "selftest" else main(m)
