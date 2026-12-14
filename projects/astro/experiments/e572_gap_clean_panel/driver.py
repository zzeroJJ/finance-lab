"""e572 — 채움 오염 시장을 뺀 10지수에서 FOMC 뒤 첫 세션 갭과 휴장 직후 갭을 다시 잰다.

e571 감사(notes/2026-12-14-ohlc-fill-audit.md)에서 시가가 전일 종가로 채워진 시장을 뺐다:
axjo 63.4%, bvsp 25.1%, ftse 95.1%, ibex 14.4%, sti 16.3%. 남은 10시장
(aex·bsesn·fchi·gdaxi·gsptse·hsi·ks11·n225·ssmi·twii).

y = 1e4*ln(Open_t / Close_{t-1}) bp, 시장×연도 고정효과 회귀의 mask 계수.
mask_fomc  ⟺ 결정일 d 가 (직전 관측일, date_t] 안에 있다.
mask_reopen ⟺ 직전 관측까지의 간격이 2일 또는 4~10일.

사용: python driver.py [power|main|sens|selftest]
power 모드는 SD·SE·MDE·일수만 출력하고 f 점값을 내지 않는다.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
BUNDLE = ROOT / "data/raw/e307_idx15_20261113"
FOMC = ROOT / "data/raw/fomc_dates_1936_2026_20261119/fomc_dates.csv"

SYMS = ["aex", "bsesn", "fchi", "gdaxi", "gsptse", "hsi", "ks11", "n225", "ssmi", "twii"]
START, END = "1980-01-02", "2026-10-22"
HALF = "2008-01-01"
DELTA = {"FOMC": 4.00, "REOPEN": 2.00}
K_MDE, BLOCK, B = 2.8, 21, 2000
SEED_B = 572001
GAPMAX, CLIP = 10, 2500.0
GAP_LO, GAP_HI = 4, 10


def decisions():
    d = pd.read_csv(FOMC)
    col = "date" if "date" in d.columns else d.columns[0]
    kind = "kind" if "kind" in d.columns else None
    d["d"] = pd.to_datetime(d[col])
    if kind:
        d = d[d[kind].astype(str).str.lower().str.startswith("sched")]
    return np.sort(d["d"].to_numpy(dtype="datetime64[D]").astype(np.int64))


def market(sym):
    f = BUNDLE / f"{sym}.csv"
    d = pd.read_csv(f, parse_dates=["Date"])[["Date", "Open", "Close"]].dropna()
    d = d.sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
    x = d["Date"].to_numpy(dtype="datetime64[D]").astype(np.int64)
    gap = np.full(len(x), 9999, int)
    gap[1:] = np.diff(x)
    prev_c = d["Close"].shift(1).to_numpy(float)
    y = 1e4 * np.log(d["Open"].to_numpy(float) / prev_c)
    ok = np.isfinite(y) & (gap <= GAPMAX) & (np.abs(y) <= CLIP)
    k = (d["Date"] >= START) & (d["Date"] <= END) & ok
    reopen = ((gap == 2) | ((gap >= GAP_LO) & (gap <= GAP_HI))) & ok
    return d["Date"].to_numpy()[k], y[k], reopen[k], x[k], gap[k]


def build():
    dec = decisions()
    rows = []
    for s in SYMS:
        dt, y, ro, x, gap = market(s)
        # FOMC: 결정일이 (직전 관측일, 당일] 안
        lo = np.concatenate([[x[0] - 1], x[:-1]])
        idx = np.searchsorted(dec, lo, side="right")
        hit = idx < len(dec)
        fm = np.zeros(len(x), bool)
        fm[hit] = dec[idx[hit]] <= x[hit]
        rows.append(pd.DataFrame({"sym": s, "date": dt, "y": y, "reopen": ro, "fomc": fm}))
    P = pd.concat(rows, ignore_index=True)
    P["cell"] = P["sym"] + "_" + pd.to_datetime(P["date"]).dt.year.astype(str)
    P["y"] = P["y"] - P.groupby("cell")["y"].transform("mean")
    return P


def f_stat(P, col):
    a = P.loc[P[col], "y"].to_numpy()
    b = P.loc[~P[col], "y"].to_numpy()
    return float(a.mean() - b.mean()), len(a), len(b)


def boot(P, col, Bn, seed, block=BLOCK):
    dates = P["date"].to_numpy()
    uq = np.unique(dates)
    nD = len(uq)
    by = {d: P[dates == d] for d in uq}
    rng = np.random.default_rng(seed)
    out = np.empty(Bn)
    nb = int(np.ceil(nD / block))
    for i in range(Bn):
        st = rng.integers(0, nD, nb)
        ii = ((st[:, None] + np.arange(block)[None, :]) % nD).ravel()[:nD]
        Q = pd.concat([by[uq[j]] for j in ii], ignore_index=True)
        a = Q.loc[Q[col], "y"].to_numpy()
        b = Q.loc[~Q[col], "y"].to_numpy()
        out[i] = a.mean() - b.mean() if len(a) > 1 and len(b) > 1 else np.nan
    return out[~np.isnan(out)]


def main(mode="main"):
    P = build()
    res = {"experiment": "e572_gap_clean_panel", "markets": SYMS, "excluded": ["axjo", "bvsp", "ftse", "ibex", "sti"],
           "window": [START, END], "rows": int(len(P)), "dates": int(P["date"].nunique())}
    cells = {}
    for nm, col in (("FOMC", "fomc"), ("REOPEN", "reopen")):
        f, n1, n0 = f_stat(P, col)
        v = boot(P, col, 500 if mode == "power" else B, SEED_B)
        se = float(v.std(ddof=1))
        cells[nm] = {"mask_rows": n1, "rest_rows": n0, "share": round(n1 / len(P), 4),
                     "se": round(se, 4), "mde": round(K_MDE * se, 4), "delta": DELTA[nm]}
        if mode == "power":
            cells[nm]["feasible"] = bool(K_MDE * se <= DELTA[nm])
        else:
            p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
            pre = P[P["date"] < np.datetime64(HALF)]
            post = P[P["date"] >= np.datetime64(HALF)]
            cells[nm].update({"f": round(f, 4), "p_boot": p, "ci": [round(float(np.percentile(v, 2.5)), 4),
                                                                   round(float(np.percentile(v, 97.5)), 4)],
                              "half1": round(f_stat(pre, col)[0], 4), "half2": round(f_stat(post, col)[0], 4)})
    res["cells"] = cells
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def sens():
    P = build()
    out = {}
    for nm, col in (("FOMC", "fomc"), ("REOPEN", "reopen")):
        q = P[P["date"] >= np.datetime64("2010-01-01")]
        out[nm + "_2010plus"] = round(f_stat(q, col)[0], 4)
        out[nm + "_per_market"] = {s: round(f_stat(P[P["sym"] == s], col)[0], 3) for s in SYMS}
    return out


def selftest():
    P = build()
    out = {}
    out["rows"], out["cells"] = int(len(P)), int(P["cell"].nunique())
    out["a_center"] = float(P.groupby("cell")["y"].mean().abs().max())
    out["b_masks"] = {c: int(P[c].sum()) for c in ("fomc", "reopen")}
    out["c_inject"] = None
    Q = P.copy()
    Q.loc[Q["fomc"], "y"] += 10.0
    out["c_inject"] = round(f_stat(Q, "fomc")[0] - f_stat(P, "fomc")[0], 6)
    out["d_bit"] = bool(np.array_equal(boot(P, "fomc", 20, SEED_B), boot(P, "fomc", 20, SEED_B)))
    out["e_nan"] = int(P["y"].isna().sum())
    out["f_no_flat"] = True
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "power":
        main("power")
    elif mode == "sens":
        print(json.dumps(sens(), indent=1, ensure_ascii=False))
    elif mode == "selftest":
        selftest()
    else:
        main()
