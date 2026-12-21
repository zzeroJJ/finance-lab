"""e640 — TOM을 뺀 A9 8마스크 합집합 U8의 2013년 이후 S&P 500 프리미엄은 미국 장중에 더 실리는가.

f = [mean(i|U8)−mean(i|¬U8)] − [mean(o|U8)−mean(o|¬U8)] on 2013-01-02~2026-11-12, bp/일.
i = 1e4·ln(Close/Open) (미국 장중), o = 1e4·ln(Open/전일 Close) (야간).
U8 = e458 A9 9마스크 중 TOM을 뺀 8개 합집합.
두 다리는 1990-01-02~2026-11-12 전 기간 평균 제거, S&P 500 단일 시장(sp500_yahoo_1d OHLC),
간격 10일 초과·|y|>2500 결측(y는 종가-종가 수익).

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

START, POST_START, HALF_CUT, END = "1990-01-02", "2013-01-02", "2019-07-01", "2026-11-12"
K_MDE, BLOCK, B_BOOT = 2.8, 21, 2000
SEED_B = 640001
GAPMAX, RCLIP = 10, 2500.0
DELTA = 10.00
M9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]


def legs(path):
    df = pd.read_csv(path, parse_dates=["date"])
    df = df[["date", "open", "close"]].dropna().sort_values("date")
    d = df["date"].values.astype("datetime64[D]")
    O = df["open"].values.astype(float)
    C = df["close"].values.astype(float)
    gap = np.r_[99, np.diff(d.astype("int64"))]
    y = np.r_[np.nan, 1e4 * np.diff(np.log(C))]
    prevC = np.r_[np.nan, C[:-1]]
    o = 1e4 * np.log(O / prevC)
    i = 1e4 * np.log(C / O)
    ok = (gap <= GAPMAX) & np.isfinite(y) & (np.abs(np.nan_to_num(y)) <= RCLIP) & np.isfinite(o) & np.isfinite(i)
    return d[ok], o[ok], i[ok], y[ok]


def union8():
    spec = importlib.util.spec_from_file_location("e458", E458 / "driver.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    dates, r, mm, rfb, sha, miss = m.build()
    dates = np.asarray(dates)
    if dates.dtype.kind == "i":
        dates = dates.astype("datetime64[D]")
    U = np.zeros(len(dates), bool)
    U9 = np.zeros(len(dates), bool)
    for k in M9:
        U9 |= np.asarray(mm[k], bool)
        if k == "TOM":
            continue
        U |= np.asarray(mm[k], bool)
    return pd.Series(U, index=pd.DatetimeIndex(dates)), pd.Series(U9, index=pd.DatetimeIndex(dates)), sha


def build():
    U8, U9, sha = union8()
    d, o, i, y = legs(SPX)
    k = (d >= np.datetime64(START)) & (d <= np.datetime64(END))
    P = pd.DataFrame({"date": d[k], "o": o[k], "i": i[k], "y": y[k]})
    P["u8"] = U8.reindex(pd.DatetimeIndex(P["date"])).fillna(False).to_numpy(bool)
    for col in ("o", "i", "y"):
        P[col] = P[col] - P[col].mean()
    return P, sha, U9


def f_stat(P):
    a = P[P["u8"].to_numpy(bool)]
    b = P[~P["u8"].to_numpy(bool)]
    fi = float(a["i"].mean() - b["i"].mean())
    fo = float(a["o"].mean() - b["o"].mean())
    return fi - fo, fi, fo


def boot(P, B, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    dates = np.unique(P["date"].to_numpy())
    n = len(dates)
    nb = int(np.ceil(n / block))
    pos = {d: i for i, d in enumerate(dates)}
    di = P["date"].map(pos).to_numpy()
    out, outs_i, outs_o = [], [], []
    for _ in range(B):
        st = rng.integers(0, nb, nb)
        keep = np.zeros(n, bool)
        for s in st:
            keep[s * block:min(s * block + block, n)] = True
        Q = P[keep[di]]
        if Q.empty:
            continue
        f, fi, fo = f_stat(Q)
        if np.isfinite(f):
            out.append(f)
            outs_i.append(fi)
            outs_o.append(fo)
    return np.array(out), np.array(outs_i), np.array(outs_o)


def bench():
    out = {}
    for nm, path, col in [("spx_price", SPX, "close"), ("spx_tr", SPXTR, "adjclose")]:
        df = pd.read_csv(path, parse_dates=["date"])
        df = df[["date", col]].dropna().sort_values("date")
        df = df[(df["date"] >= POST_START) & (df["date"] <= END)]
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
    P0, sha, U9 = build()
    P = P0[P0["date"] >= np.datetime64(POST_START)].reset_index(drop=True)
    res = {"experiment": "e640_a9_union8_spx_session", "window": [POST_START, END],
           "rows": int(len(P)), "dates": int(P["date"].nunique()), "n_u8": int(P["u8"].sum()),
           "sha": sha[:16] if isinstance(sha, str) else sha}

    if mode == "power":
        v, _, _ = boot(P, 400, SEED_B)
        se = float(v.std(ddof=1)) if len(v) > 5 else float("nan")
        res.update({"se": round(se, 4), "mde": round(K_MDE * se, 4) if np.isfinite(se) else None,
                    "n_u8_post": int(P["u8"].sum()), "n_non_post": int((~P["u8"]).sum()), "f_hidden": True})
        print(json.dumps(res, indent=1, ensure_ascii=False))
        return res

    f, fi, fo = f_stat(P)
    v, vi, vo = boot(P, B_BOOT, SEED_B)
    se = float(v.std(ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    res.update({"f": round(f, 4), "se": round(se, 4), "mde": round(K_MDE * se, 4),
                "p_boot": round(p, 4), "n_u8_post": int(P["u8"].sum()),
                "n_non_post": int((~P["u8"]).sum()),
                "ci95": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)],
                "f_intraday": round(fi, 4), "se_intraday": round(float(vi.std(ddof=1)), 4),
                "f_overnight": round(fo, 4), "se_overnight": round(float(vo.std(ddof=1)), 4)})

    half = []
    for lo, hi in [(POST_START, HALF_CUT), (HALF_CUT, "2027-01-01")]:
        m = (P["date"] >= np.datetime64(lo)) & (P["date"] < np.datetime64(hi))
        half.append(round(f_stat(P[m])[0], 4))
    res["half"] = half

    if mode == "sens":
        blk = {}
        for bk, sd in [(63, 640002), (126, 640003)]:
            vv, _, _ = boot(P, 1000, sd, block=bk)
            blk[str(bk)] = {"se": round(float(vv.std(ddof=1)), 4),
                            "p": round(float((np.sum(np.abs(vv - f) >= abs(f)) + 1) / (len(vv) + 1)), 4)}
        res["blocks"] = blk
        a = P[P["u8"].to_numpy(bool)]
        b = P[~P["u8"].to_numpy(bool)]
        res["y_premium"] = round(float(a["y"].mean() - b["y"].mean()), 4)
        res["i_premium"] = round(fi, 4)
        res["o_premium"] = round(fo, 4)
        res["u8_dates"] = int(P.loc[P["u8"], "date"].nunique())
        res["share_u8_days_pct"] = round(100 * res["u8_dates"] / res["dates"], 4)
        yr = P["date"].map(lambda x: x.year)
        yrs = {}
        for y0, y1, lab in [(2013, 2019, "2013_2019"), (2020, 2026, "2020_2026")]:
            m = ((yr >= y0) & (yr <= y1)).to_numpy(bool)
            yrs[lab] = round(f_stat(P[m])[0], 4)
        res["period"] = yrs
        # 2020 제외
        m = (yr != 2020).to_numpy(bool)
        res["ex2020_f"] = round(f_stat(P[m])[0], 4)
        res["bench"] = bench()
        res["feasible"] = bool(res["mde"] <= DELTA)
        res["u9_superset"] = bool(len(U9) > 0)

    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def selftest():
    rng = np.random.default_rng(7)
    days = pd.date_range("2013-01-01", periods=4000).values
    n = 4000
    P = pd.DataFrame({"date": np.tile(days, 1),
                      "u8": rng.random(n) < 0.25,
                      "i": rng.normal(0, 50, n),
                      "o": rng.normal(0, 50, n)})
    P.loc[P["u8"], "i"] += 8.5
    f, _, _ = f_stat(P)
    P2, sha, U9 = build()
    U8, _, _ = union8()
    resid = float(max(abs(P2["i"].mean()), abs(P2["o"].mean())))
    sub = bool(((U9 & ~U8).sum() > 0))
    print(json.dumps({"selftest_f": round(f, 4), "ok": bool(f > 0),
                      "mean_resid": resid, "rows_full": int(len(P2)),
                      "dates_full": int(P2["date"].nunique()),
                      "u8_subset_of_u9": sub}, ensure_ascii=False))


if __name__ == "__main__":
    m = sys.argv[1] if len(sys.argv) > 1 else "main"
    selftest() if m == "selftest" else main(m)
