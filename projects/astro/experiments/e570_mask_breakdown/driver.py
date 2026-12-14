"""e570 — 2013년 이후 A9 프리미엄 붕괴가 어느 마스크에서 왔는가 (마스크별 DiD).

f_m = [mean(y|m) − mean(y|¬m)]_post − [같은 차이]_pre, bp/일.
post = 2013-01-02~2026-10-22, pre = 1990-01-02~2012-12-31.
y = 1e4·Δlog(Close), 시장 평균 제거, 16시장 패널. m = A9 9개 각각(e458 정의 그대로).

사용: python driver.py [power|main|sens|selftest]
power 모드는 마스크별 SD·SE·MDE·일수만 출력하고 f 점값을 내지 않는다.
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

START, PRE_END, POST_START, END = "1990-01-02", "2012-12-31", "2013-01-02", "2026-10-22"
K_MDE, BLOCK, B_BOOT = 2.8, 21, 2000
SEED_B = 570001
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


def masks():
    spec = importlib.util.spec_from_file_location("e458", E458 / "driver.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    dates, r, mm, rfb, sha, miss = m.build()
    dates = np.asarray(dates)
    if dates.dtype.kind == "i":
        dates = dates.astype("datetime64[D]")
    return pd.DataFrame({k: np.asarray(mm[k], bool) for k in M9},
                        index=pd.DatetimeIndex(dates)), sha


def build():
    M, sha = masks()
    frames = []
    for nm in NAMES:
        p = ROOT / "data/raw/sp500_yahoo_1d_20261022.csv" if nm == "gspc" else (BUNDLE / f"{nm}.csv")
        d, y = rets(p)
        k = (d >= np.datetime64(START)) & (d <= np.datetime64(END))
        d, y = d[k], y[k]
        f = pd.DataFrame({"date": d, "market": nm, "y": y})
        idx = pd.DatetimeIndex(d)
        for mk in M9:
            f[mk] = M.reindex(idx)[mk].fillna(False).to_numpy(bool)
        frames.append(f)
    P = pd.concat(frames, ignore_index=True)
    P["y"] = P["y"] - P.groupby("market")["y"].transform("mean")
    P["post"] = P["date"] >= np.datetime64(POST_START)
    return P, sha


def diff_mean(P, mk):
    """(post 차이, pre 차이) 및 각 셀 크기."""
    a = P[P[mk].to_numpy(bool)]
    b = P[~P[mk].to_numpy(bool)]
    pa = a["post"].to_numpy(bool)
    pb = b["post"].to_numpy(bool)
    return ((a["y"].to_numpy()[pa].mean() - b["y"].to_numpy()[pb].mean()),
            (a["y"].to_numpy()[~pa].mean() - b["y"].to_numpy()[~pb].mean()),
            int(pa.sum()), int((~pa).sum()))


def f_stat(P, mk):
    p, q, n1, n0 = diff_mean(P, mk)
    return float(p - q), n1, n0


def boot(P, mk, B, seed):
    """날짜 블록 재표집: 날짜를 21개 묶음으로 뽑아 그 날짜 행을 통째로."""
    rng = np.random.default_rng(seed)
    dates = np.unique(P["date"].to_numpy())
    n = len(dates)
    nb = int(np.ceil(n / BLOCK))
    pos = {d: i for i, d in enumerate(dates)}
    di = P["date"].map(pos).to_numpy()
    out = []
    for _ in range(B):
        st = rng.integers(0, nb, nb)
        keep = np.zeros(n, bool)
        for s in st:
            keep[s * BLOCK:min(s * BLOCK + BLOCK, n)] = True
        Q = P[keep[di]]
        if Q.empty:
            continue
        try:
            f, _, _ = f_stat(Q, mk)
            if np.isfinite(f):
                out.append(f)
        except Exception:
            continue
    return np.array(out)


def main(mode="main"):
    P, sha = build()
    res = {"experiment": "e570_mask_breakdown", "window": [START, END],
           "pre": [START, PRE_END], "post": [POST_START, END],
           "rows": int(len(P)), "dates": int(P["date"].nunique()), "sha": sha[:16]}

    if mode == "power":
        cell = {}
        for mk in M9:
            f, n1, n0 = f_stat(P, mk)
            v = boot(P, mk, 400, SEED_B)
            se = float(v.std(ddof=1)) if len(v) > 5 else float("nan")
            cell[mk] = {"n_post": n1, "n_pre": n0, "se": round(se, 4),
                        "mde": round(K_MDE * se, 4) if np.isfinite(se) else None}
        res["cells"] = cell
        res["f_hidden"] = True
        print(json.dumps(res, indent=1, ensure_ascii=False))
        return res

    cell = {}
    for i, mk in enumerate(M9):
        f, n1, n0 = f_stat(P, mk)
        v = boot(P, mk, B_BOOT, SEED_B + i)
        se = float(v.std(ddof=1)) if len(v) > 5 else float("nan")
        p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1)) if len(v) > 5 else float("nan")
        cell[mk] = {"f": round(f, 4), "se": round(se, 4),
                    "mde": round(K_MDE * se, 4) if np.isfinite(se) else None,
                    "p_boot": p, "n_post": n1, "n_pre": n0}
    # Holm m=9
    order = sorted([k for k in cell if np.isfinite(cell[k]["p_boot"])], key=lambda k: cell[k]["p_boot"])
    mrun = 0.0
    for j, k in enumerate(order):
        adj = min(1.0, (9 - j) * cell[k]["p_boot"])
        mrun = max(mrun, adj)
        cell[k]["p_holm"] = round(mrun, 4)
    res["cells"] = cell
    res["holm_m"] = 9
    res["n_feasible"] = int(sum(1 for k in cell if cell[k]["mde"] is not None and cell[k]["mde"] <= 10.0))
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
