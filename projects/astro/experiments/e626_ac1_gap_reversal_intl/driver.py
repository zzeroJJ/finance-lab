"""e626 — Ac1 두 번째: 개장 갭이 그날 장중에 되돌려지는가 (비미국 14지수 패널).

f = -100 * beta (bp per 100bp gap), beta from market fixed-effects OLS
    intra_{m,t} = a_m + beta * gap_{m,t} + e.
gap   = 1e4 * ln(Open_t / Close_{t-1})
intra = 1e4 * ln(Close_t / Open_t)
양수 f = 갭 되돌림(개장 갭의 반대 방향으로 장중이 움직임).
자료: data/raw/e307_idx15_20261113 15개 지수 중 감사 규칙으로 ftse 제외 14개.
채움 행(Open_t == Close_{t-1})은 주 표본에서 뺀다(e581과 같은 처리, 채움률 감사 2026-12-14).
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
RAW = ROOT / "data" / "raw" / "e307_idx15_20261113"
SP_TR = ROOT / "data" / "raw" / "sp500_tr_yahoo_1d.csv"
SP_PX = ROOT / "data" / "raw" / "sp500_yahoo_1d.csv"

SYMS = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse",
        "hsi", "ibex", "ks11", "n225", "ssmi", "sti", "twii"]
EUROPE = ["aex", "fchi", "gdaxi", "ibex", "ssmi"]
ASIA = ["axjo", "bsesn", "hsi", "ks11", "sti", "twii", "n225"]
AMER = ["bvsp", "gsptse"]
START, END = "1980-01-02", "2026-11-13"
HALF = "2010-01-01"
DELTA = 10.00
K_MDE, BLOCK, B = 2.8, 21, 2000
SEED_B = 626001
SEED_SENS = (626002, 626003)


def load_market(sym, drop_fill=True):
    df = pd.read_csv(RAW / f"{sym}.csv", parse_dates=["Date"])[["Date", "Open", "Close"]]
    df = df.dropna(subset=["Date"]).sort_values("Date").drop_duplicates("Date")
    df = df[(df["Date"] >= START) & (df["Date"] <= END)].reset_index(drop=True)
    d = df["Date"].values.astype("datetime64[D]")
    o = df["Open"].values.astype(float)
    c = df["Close"].values.astype(float)
    n = len(d)
    prev = np.r_[np.nan, c[:-1]]
    with np.errstate(divide="ignore", invalid="ignore"):
        gap = 1e4 * np.log(o / prev)
        intra = 1e4 * np.log(c / o)
    ok = (np.arange(n) >= 1) & (o > 0) & (c > 0) & np.isfinite(gap) & np.isfinite(intra)
    fill = np.zeros(n, bool)
    fill[1:] = (o[1:] == c[:-1])
    info = {"sym": sym, "rows_all": int(n), "rows_valid": int(ok.sum()),
            "fill": int((ok & fill).sum()), "first": str(d[0]), "last": str(d[-1])}
    keep = ok & (~fill if drop_fill else True)
    return d[keep], gap[keep], intra[keep], info


def build(syms=SYMS, drop_fill=True):
    frames, infos = [], []
    for i, s in enumerate(syms):
        d, gap, intra, info = load_market(s, drop_fill=drop_fill)
        info["rows_used"] = int(len(d))
        infos.append(info)
        frames.append(pd.DataFrame({"date": d, "m": i, "gap": gap, "intra": intra}))
    P = pd.concat(frames, ignore_index=True)
    return P, infos


def make_stats(P, n_markets):
    dates = np.unique(P["date"].to_numpy())
    di = np.searchsorted(dates, P["date"].to_numpy())
    code = di * n_markets + P["m"].to_numpy()
    Dn = len(dates)
    g = P["gap"].to_numpy(float)
    y = P["intra"].to_numpy(float)
    size = Dn * n_markets
    N = np.bincount(code, minlength=size).reshape(Dn, n_markets).astype(float)
    SX = np.bincount(code, weights=g, minlength=size).reshape(Dn, n_markets)
    SY = np.bincount(code, weights=y, minlength=size).reshape(Dn, n_markets)
    SXX = np.bincount(code, weights=g * g, minlength=size).reshape(Dn, n_markets)
    SXY = np.bincount(code, weights=g * y, minlength=size).reshape(Dn, n_markets)
    A = np.concatenate([N, SX, SY, SXX, SXY], axis=1)
    return dates, A, n_markets


def f_from_w(w, A, M, sel=None):
    r = w @ A
    n_m, sx, sy, sxx, sxy = (r[k * M:(k + 1) * M] for k in range(5))
    cnt = n_m > 0
    if sel is not None:
        cnt = cnt & sel
    if not cnt.any():
        return np.nan
    nc = np.where(cnt, n_m, 1.0)
    num = float(np.sum(sxy[cnt] - sx[cnt] * sy[cnt] / nc[cnt]))
    den = float(np.sum(sxx[cnt] - sx[cnt] ** 2 / nc[cnt]))
    if den <= 0:
        return np.nan
    return -100.0 * num / den


def direct_f(P):
    g = P["gap"].to_numpy(float)
    y = P["intra"].to_numpy(float)
    m = P["m"].to_numpy()
    gm = np.zeros_like(g); ym = np.zeros_like(y)
    for k in np.unique(m):
        sel = m == k
        gm[sel] = g[sel] - g[sel].mean()
        ym[sel] = y[sel] - y[sel].mean()
    return float(-100.0 * np.dot(gm, ym) / np.dot(gm, gm))


def draw_w(rng, n, block):
    nb = int(np.ceil(n / block))
    st = rng.integers(0, n, nb)
    idx = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
    return np.bincount(idx, minlength=n).astype(float)


def boot(dates, A, M, Bn, seed, block=BLOCK, sel=None):
    rng = np.random.default_rng(seed)
    n = len(dates)
    out = np.empty(Bn)
    out[:] = np.nan
    for b in range(Bn):
        out[b] = f_from_w(draw_w(rng, n, block), A, M, sel=sel)
    return out


def baseline(path, col, lo, hi):
    df = pd.read_csv(path, parse_dates=["date"])
    df = df[(df["date"] >= lo) & (df["date"] <= hi)].sort_values("date")
    if df.empty:
        return None
    s = df[col].astype(float).to_numpy()
    d = df["date"].to_numpy()
    mult = float(s[-1] / s[0])
    yrs = (d[-1] - d[0]) / np.timedelta64(365, "D")
    cagr = float(100.0 * (mult ** (1.0 / yrs) - 1.0))
    peak = np.maximum.accumulate(s)
    mdd = float(100.0 * np.min(s / peak - 1.0))
    return {"start": str(d[0].astype("datetime64[D]")), "end": str(d[-1].astype("datetime64[D]")),
            "multiple": round(mult, 4), "cagr_pct": round(cagr, 4), "mdd_pct": round(mdd, 4)}


def selftest():
    P, infos = build(SYMS, drop_fill=True)
    dates, A, M = make_stats(P, len(SYMS))
    f_stats = f_from_w(np.ones(len(dates)), A, M)
    f_direct = direct_f(P)
    maxerr = 0.0
    for s in SYMS:
        df = pd.read_csv(RAW / f"{s}.csv", parse_dates=["Date"])[["Date", "Open", "Close"]]
        df = df.dropna().sort_values("Date").drop_duplicates("Date")
        df = df[(df["Date"] >= START) & (df["Date"] <= END)].reset_index(drop=True)
        o = df["Open"].to_numpy(float); c = df["Close"].to_numpy(float)
        prev = np.r_[np.nan, c[:-1]]
        gap = 1e4 * np.log(o / prev)[1:]; intra = 1e4 * np.log(c / o)[1:]
        cc = 1e4 * np.log(c / prev)[1:]
        maxerr = max(maxerr, float(np.max(np.abs(gap + intra - cc))))
    # toy: beta = -0.05 -> f = +5
    rng = np.random.default_rng(626999)
    nt, Mt = 600, 4
    dts = np.arange(np.datetime64("2000-01-01"), np.datetime64("2000-01-01") + nt)
    rows = []
    for mm in range(Mt):
        g = rng.normal(0, 50, nt)
        y = -0.05 * g + rng.normal(0, 1.0, nt)
        rows.append(pd.DataFrame({"date": dts, "m": mm, "gap": g, "intra": y}))
    Pt = pd.concat(rows, ignore_index=True)
    dt2, A2, M2 = make_stats(Pt, Mt)
    f_toy = f_from_w(np.ones(len(dt2)), A2, M2)
    f_toy_direct = direct_f(Pt)
    res = {"f_stats": round(f_stats, 6), "f_direct": round(f_direct, 6),
           "direct_diff": abs(f_stats - f_direct),
           "gap_plus_intra_maxerr": maxerr,
           "toy_f": round(f_toy, 4), "toy_direct": round(f_toy_direct, 4),
           "toy_ok": bool(abs(f_toy - 5.0) < 0.30 and abs(f_toy - f_toy_direct) < 1e-9),
           "rows": int(len(P)), "dates": int(len(dates)),
           "markets": [i["sym"] for i in infos],
           "fills_total": int(sum(i["fill"] for i in infos)),
           "fill_rates": {i["sym"]: round(i["fill"] / i["rows_valid"], 4) for i in infos}}
    (D / "selftest.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def main(mode="main"):
    P, infos = build(SYMS, drop_fill=True)
    dates, A, M = make_stats(P, len(SYMS))
    base = {"experiment": "e626_ac1_gap_reversal_intl", "window": [START, END],
            "rows": int(len(P)), "dates": int(len(dates)), "markets": len(SYMS),
            "market_list": SYMS, "fills_dropped": int(sum(i["fill"] for i in infos)),
            "delta_star": DELTA, "block": BLOCK, "B": B, "seed": SEED_B}
    allw = np.ones(len(dates))
    if mode == "power":
        v = boot(dates, A, M, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        out = {**base, "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
               "feasible": bool(K_MDE * se <= DELTA), "f_hidden": True}
        (D / "power_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return out

    f = f_from_w(allw, A, M)
    v = boot(dates, A, M, B, SEED_B)
    se = float(np.nanstd(v, ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    res = {**base, "f": round(f, 4), "se": round(se, 4), "mde": round(K_MDE * se, 4),
           "p_boot": round(p, 4),
           "ci95": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]}
    pref = dates < np.datetime64(HALF)
    res["half"] = [round(f_from_w((~pref).astype(float), A, M), 4),
                   round(f_from_w(pref.astype(float), A, M), 4)]
    # order: half1(2010-01-01 이후), half2(그 이전)로 e581과 같은 순서로 둔다
    res["half"] = [res["half"][0], res["half"][1]]
    if mode == "main":
        res["sp500_tr_buy_hold"] = baseline(SP_TR, "adjclose", START, END)
        res["sp500_px_buy_hold"] = baseline(SP_PX, "close", START, END)
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))

    if mode == "sens":
        out = {}
        for bk, sd in zip((63, 126), SEED_SENS):
            vv = boot(dates, A, M, 1000, sd, block=bk)
            out[f"block{bk}"] = {"se": round(float(np.nanstd(vv, ddof=1)), 4),
                                 "p": round(float((np.sum(np.abs(vv - f) >= abs(f)) + 1) / (len(vv) + 1)), 4)}
        Pf, _ = build(SYMS, drop_fill=False)
        df_d, Af, Mf = make_stats(Pf, len(SYMS))
        out["with_fill_f"] = round(f_from_w(np.ones(len(df_d)), Af, Mf), 4)
        out["with_fill_rows"] = int(len(Pf))
        for label, names in [("europe5", EUROPE), ("asia7", ASIA), ("amer2", AMER)]:
            idx = [SYMS.index(x) for x in names]
            sel = np.zeros(M, bool); sel[idx] = True
            out[label] = round(f_from_w(allw, A, M, sel=sel), 4)
        per = {}
        for i, s in enumerate(SYMS):
            sel = np.zeros(M, bool); sel[i] = True
            per[s] = round(f_from_w(allw, A, M, sel=sel), 4)
        out["per_market"] = per
        out["mean_per_market"] = round(float(np.mean(list(per.values()))), 4)
        out["sd_gap"] = round(float(P["gap"].std()), 2)
        out["sd_intra"] = round(float(P["intra"].std()), 2)
        out["mean_gap"] = round(float(P["gap"].mean()), 3)
        out["mean_intra"] = round(float(P["intra"].mean()), 3)
        out["corr"] = round(float(np.corrcoef(P["gap"], P["intra"])[0, 1]), 4)
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return out
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return res


if __name__ == "__main__":
    m = sys.argv[1] if len(sys.argv) > 1 else "main"
    if m == "selftest":
        selftest()
    else:
        main(m)
