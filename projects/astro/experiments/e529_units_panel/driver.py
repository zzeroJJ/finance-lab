"""e529 — 남은 달력 단위 다섯을 16시장 패널에서 다시 잰다(Holm m=5).

단위: U01 PH_PRE, U04 SANTA, U09 DOM(1·2·19일), U11 핼러윈(11~4월), U22 중등선거(4~9월).
각 시장 자기 달력으로 마스크를 만든다(e354의 masks() 그대로). f = 마스크일−나머지, 시장 평균 제거, bp/일.
U19(항공 참사)·U29(음력설)는 이 컴퓨터에 사건표가 없어 뺀다.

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
E354 = D.parent / "e354_new_markets_units/run.py"

DELTA = 8.00
K_MDE, BLOCK, B_BOOT = 2.8, 21, 2000
SEED_B = 529001
START, END = "1928-01-03", "2026-10-22"
HALF = "1977-01-01"
UNITS = [("U01", "PH_PRE", 1), ("U09", "DOM", 0), ("U11", "HALLOWEEN", 1), ("U22", "MIDTERM", 1)]
FOLDED = [("U04", "SANTA", "검정력 점검 MDE 9.3811 > δ* 8.00이라 실행하지 않는다")]
NAMES = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse",
         "hsi", "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]


def masks354():
    spec = importlib.util.spec_from_file_location("e354", E354)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.masks


def rets(path):
    df = pd.read_csv(path, parse_dates=["Date"]).dropna().sort_values("Date")
    df = df[df.Close > 0]
    d = df.Date.values.astype("datetime64[D]").astype("int64")
    c = df.Close.values.astype(float)
    y = np.r_[np.nan, 1e4 * np.diff(np.log(c))]
    gap = np.r_[99, np.diff(d)]
    ok = (gap <= 10) & np.isfinite(y) & (np.abs(np.nan_to_num(y)) < 2500)
    return d[ok], y[ok]


def build():
    mk = masks354()
    frames = []
    for nm in ["gspc"] + NAMES:
        p = SP if nm == "gspc" else (BUNDLE / f"{nm}.csv")
        d, y = rets(p)
        k = (d >= np.datetime64(START, "D").astype(int)) & (d <= np.datetime64(END, "D").astype(int))
        d, y = d[k], y[k]
        M = mk(d, y / 1e4)
        x = d.astype("datetime64[D]")
        yr = x.astype("datetime64[Y]").astype(int) + 1970
        mo = x.astype("datetime64[M]").astype(int) % 12 + 1
        M["HALLOWEEN"] = (mo >= 11) | (mo <= 4)
        M["MIDTERM"] = ((yr % 4) == 2) & (mo >= 4) & (mo <= 9)
        row = {"date": d, "market": nm, "y": y}
        for _, key, _s in UNITS + [("U04", "SANTA", 0)]:
            row[key] = M[key]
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
    y = P["y"].to_numpy()
    dates = P["date"].to_numpy()
    uniq, di = np.unique(dates, return_inverse=True)
    nD = len(uniq)
    res = {"experiment": "e529_units_panel", "window": [START, END], "delta_star": DELTA,
           "rows": int(len(y)), "markets": len(NAMES) + 1, "dates": int(nD), "N": len(UNITS),
           "folded": [{"id": u, "key": k, "reason": r} for u, k, r in FOLDED]}

    if mode == "power":
        for uid, key, _s in UNITS:
            m = P[key].to_numpy(bool)
            v = boot(y, m, di, nD, 400, SEED_B)
            se = float(np.std(v, ddof=1))
            res[uid] = {"key": key, "mask_rows": int(m.sum()), "share": round(float(m.mean()), 4),
                        "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
                        "feasible": bool(K_MDE * se <= DELTA)}
        print(json.dumps(res, indent=1, ensure_ascii=False))
        return res

    out = {}
    for uid, key, _s in UNITS:
        m = P[key].to_numpy(bool)
        f, se_iid = f_stat(y, m)
        v = boot(y, m, di, nD, B_BOOT, SEED_B)
        se = float(np.std(v, ddof=1))
        p_boot = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
        h = dates < np.datetime64(HALF, "D").astype(int)
        f1, _ = f_stat(y[h], m[h])
        f2, _ = f_stat(y[~h], m[~h])
        out[uid] = {"key": key, "mask_rows": int(m.sum()), "share": round(float(m.mean()), 4),
                    "f": round(float(f), 4), "se": round(se, 4), "mde": round(K_MDE * se, 4),
                    "p_boot": p_boot, "half1": round(float(f1), 4), "half2": round(float(f2), 4)}
    ps = sorted([(out[u]["p_boot"], u) for u, _, _ in UNITS])
    adj, run = {}, 0.0
    for i, (p, u) in enumerate(ps):
        run = max(run, min(1.0, p * (len(UNITS) - i)))
        adj[u] = run
    for u, _, _ in UNITS:
        o = out[u]
        o["p_holm"] = round(adj[u], 4)
        if o["f"] >= DELTA and adj[u] < .05 and o["half1"] > 0 and o["half2"] > 0:
            o["verdict"] = "규칙 1 — 8bp/일 이상"
        elif abs(o["f"]) < DELTA and o["mde"] <= DELTA:
            o["verdict"] = "규칙 2 — 8bp/일 차이 없음"
        elif o["f"] <= -DELTA and adj[u] < .05 and o["half1"] < 0 and o["half2"] < 0:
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
    out = {"rows": int(len(P)), "markets": int(P.market.nunique())}
    sp = P[P.market == "gspc"]
    y = sp.y.to_numpy()
    for uid, key, _s in UNITS:
        m = sp[key].to_numpy(bool)
        out[uid] = {"n": int(m.sum()), "share": round(float(m.mean()), 4),
                    "f": round(float(f_stat(y, m)[0]), 2)}
    yy = np.array([10., 20., -5., 3., 7.]); mm = np.array([1, 1, 0, 0, 0], bool)
    out["hand"] = bool(abs(f_stat(yy, mm)[0] - (15.0 - 5.0 / 3)) < 1e-12)
    out["center"] = float(abs(P.groupby("market").y.mean()).max())
    out["center_ok"] = bool(out["center"] < 1e-9)
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "selftest":
        selftest()
    else:
        main(mode)
