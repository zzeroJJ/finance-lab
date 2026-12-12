"""e531 — U09(1·2·19일)를 날별로 가른다. TOM 겹침을 빼고 19일이 진짜인지 본다.

U09 = dom ∈ {1,2,19}. TOM = 마지막 거래일 | dom ≤ 3 이므로 1일·2일은 TOM 안에 100% 들어간다.
따라서 TOM과 겹치지 않는 셀은 19일 하나다.

f = mean(y | 그 날) − mean(y | 나머지), 시장 평균 제거, bp/일. 16시장 패널.
사용: python driver.py [power|main|selftest]
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
SP = ROOT / "data/raw/sp500_yahoo_1d_20261022.csv"
BUNDLE = ROOT / "data/raw/global_index_bundle_20261022"

DELTA = 8.00
K_MDE, BLOCK, B_BOOT = 2.8, 21, 2000
SEED_B = 531001
START, END = "1928-01-03", "2026-10-22"
HALF = "1977-01-01"
CELLS = [("DOM1", 1), ("DOM2", 2), ("DOM19", 19)]
NAMES = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse",
         "hsi", "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]


def rets(path):
    df = pd.read_csv(path, parse_dates=["Date"]).dropna().sort_values("Date")
    df = df[df.Close > 0]
    d = df.Date.values.astype("datetime64[D]")
    c = df.Close.values.astype(float)
    y = np.r_[np.nan, 1e4 * np.diff(np.log(c))]
    gap = np.r_[99, np.diff(d.astype("int64"))]
    ok = (gap <= 10) & np.isfinite(y) & (np.abs(np.nan_to_num(y)) < 2500)
    return d[ok], y[ok]


def build():
    frames = []
    for nm in ["gspc"] + NAMES:
        p = SP if nm == "gspc" else (BUNDLE / f"{nm}.csv")
        d, y = rets(p)
        k = (d >= np.datetime64(START, "D")) & (d <= np.datetime64(END, "D"))
        d, y = d[k], y[k]
        x = d.astype("datetime64[D]")
        dom = (x - x.astype("datetime64[M]")).astype(int) + 1
        mo = x.astype("datetime64[M]").astype(int) % 12 + 1
        lastday = np.zeros(len(d), bool)
        for i in range(len(d)):
            if i == len(d) - 1 or mo[i] != mo[i + 1]:
                lastday[i] = True
        tom = lastday | (dom <= 3)
        row = {"date": d, "market": nm, "y": y, "tom": tom}
        for nm2, day in CELLS:
            row[nm2] = dom == day
        frames.append(pd.DataFrame(row))
    P = pd.concat(frames, ignore_index=True)
    P["y"] = P["y"] - P.groupby("market")["y"].transform("mean")
    return P


def f_stat(y, m):
    a, b = y[m], y[~m]
    if len(a) < 2 or len(b) < 2:
        return np.nan, np.nan
    return a.mean() - b.mean(), np.sqrt(np.var(a, ddof=1) / len(a) + np.var(b, ddof=1) / len(b))


def boot(y, m, di, nD, B, seed):
    nb = int(np.ceil(nD / BLOCK))
    rng = np.random.default_rng(seed)
    v = []
    for _ in range(B):
        st = rng.integers(0, nb, size=nb)
        idx = np.concatenate([np.arange(s * BLOCK, min(s * BLOCK + BLOCK, nD)) for s in st])
        take = np.isin(di, idx)
        a, _ = f_stat(y[take], m[take])
        if np.isfinite(a):
            v.append(a)
    return np.array(v)


def main(mode="main"):
    P = build()
    y = P.y.to_numpy()
    dates = P.date.to_numpy()
    uniq, di = np.unique(dates, return_inverse=True)
    nD = len(uniq)
    res = {"experiment": "e531_dom_split", "window": [START, END], "delta_star": DELTA,
           "rows": int(len(y)), "markets": len(NAMES) + 1, "dates": int(nD), "N": len(CELLS)}

    if mode == "power":
        for nm, _day in CELLS:
            m = P[nm].to_numpy(bool)
            v = boot(y, m, di, nD, 400, SEED_B)
            se = float(np.std(v, ddof=1))
            res[nm] = {"rows": int(m.sum()), "share": round(float(m.mean()), 4),
                       "tom_overlap": round(float((m & P.tom.to_numpy(bool)).sum() / max(m.sum(), 1)), 4),
                       "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
                       "feasible": bool(K_MDE * se <= DELTA)}
        print(json.dumps(res, indent=1, ensure_ascii=False))
        return res

    out = {}
    for nm, _day in CELLS:
        m = P[nm].to_numpy(bool)
        f, se_iid = f_stat(y, m)
        v = boot(y, m, di, nD, B_BOOT, SEED_B)
        se = float(np.std(v, ddof=1))
        p_boot = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
        h = dates < np.datetime64(HALF, "D")
        f1, _ = f_stat(y[h], m[h])
        f2, _ = f_stat(y[~h], m[~h])
        out[nm] = {"rows": int(m.sum()), "share": round(float(m.mean()), 4),
                   "tom_overlap": round(float((m & P.tom.to_numpy(bool)).sum() / max(m.sum(), 1)), 4),
                   "f": round(float(f), 4), "se": round(se, 4), "mde": round(K_MDE * se, 4),
                   "p_boot": p_boot, "half1": round(float(f1), 4), "half2": round(float(f2), 4)}
    ps = sorted([(out[nm]["p_boot"], nm) for nm, _ in CELLS])
    adj, run = {}, 0.0
    for i, (p, nm) in enumerate(ps):
        run = max(run, min(1.0, p * (len(CELLS) - i)))
        adj[nm] = run
    for nm, _ in CELLS:
        o = out[nm]
        o["p_holm"] = round(adj[nm], 4)
        if o["f"] >= DELTA and adj[nm] < .05 and o["half1"] > 0 and o["half2"] > 0:
            o["verdict"] = "규칙 1 — 8bp/일 이상"
        elif abs(o["f"]) < DELTA and o["mde"] <= DELTA:
            o["verdict"] = "규칙 2 — 8bp/일 차이 없음"
        elif o["f"] <= -DELTA and adj[nm] < .05 and o["half1"] < 0 and o["half2"] < 0:
            o["verdict"] = "규칙 3 — 반대 8bp/일"
        else:
            o["verdict"] = "규칙 4 — 판별 불가"
    res["tests"] = out
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def selftest():
    P = build()
    out = {"rows": int(len(P))}
    for nm, day in CELLS:
        m = P[nm].to_numpy(bool)
        out[nm] = {"rows": int(m.sum()), "share": round(float(m.mean()), 4),
                   "tom_overlap": round(float((m & P.tom.to_numpy(bool)).sum() / max(m.sum(), 1)), 4)}
    yy = np.array([10., 20., -5., 3., 7.]); mm = np.array([1, 1, 0, 0, 0], bool)
    out["hand_pass"] = bool(abs(f_stat(yy, mm)[0] - (15.0 - 5.0 / 3)) < 1e-12)
    y = P.y.to_numpy(); m = P["DOM19"].to_numpy(bool)
    y2 = y.copy(); y2[m] += 12.0
    out["inject"] = round(float(f_stat(y2, m)[0] - f_stat(y, m)[0]), 6)
    out["inject_pass"] = bool(abs(out["inject"] - 12.0) < 1e-6)
    out["center_pass"] = bool(abs(P.groupby("market").y.mean()).max() < 1e-9)
    out["sum_cells_equals_u09"] = bool(
        (P["DOM1"] | P["DOM2"] | P["DOM19"]).sum() == (P["DOM1"].sum() + P["DOM2"].sum() + P["DOM19"].sum()))
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "selftest":
        selftest()
    else:
        main(mode)
