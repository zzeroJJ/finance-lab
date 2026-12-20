"""e635 — A9 8마스크 합집합(TOM 제외)의 2013년 이후 프리미엄은 미국 상장 국가 ETF 20종의 장중에 실리는가.

f = [mean(i|U8)−mean(i|¬U8)] − [mean(o|U8)−mean(o|¬U8)] on 2013-01-02~2026-11-12, bp/일.
i = 1e4·ln(Close/Open) (미국 장중), o = 1e4·ln(Open/PrevClose) (야간).
U8 = e458 A9 9마스크 중 TOM을 뺀 8개 합집합.
각 다리는 1996~2026 전 기간 시장별 평균 제거, 20종 패널(e629~e634와 같은 표본),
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
BUNDLE = ROOT / "data/raw/e307_ew_20261113"
E458 = D.parent / "e458_phpre_book_marginal"

START, POST_START, HALF_CUT, END = "1996-03-18", "2013-01-02", "2019-07-01", "2026-11-12"
K_MDE, BLOCK, B_BOOT = 2.8, 21, 2000
SEED_B = 635001
GAPMAX, RCLIP = 10, 2500.0
DELTA = 15.00
NAMES = ["EWA", "EWC", "EWD", "EWG", "EWH", "EWI", "EWJ", "EWK", "EWL", "EWM",
         "EWN", "EWO", "EWP", "EWQ", "EWS", "EWT", "EWU", "EWW", "EWY", "EWZ"]
M9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]


def legs(path):
    df = pd.read_csv(path, parse_dates=["Date"])
    df = df[["Date", "Open", "Close"]].dropna().sort_values("Date")
    d = df["Date"].values.astype("datetime64[D]")
    O = df["Open"].values.astype(float)
    C = df["Close"].values.astype(float)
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


def build(names=NAMES):
    U8, _, sha = union8()
    frames = []
    for nm in names:
        d, o, i, y = legs(BUNDLE / f"{nm}.csv")
        k = (d >= np.datetime64(START)) & (d <= np.datetime64(END))
        d, o, i, y = d[k], o[k], i[k], y[k]
        f = pd.DataFrame({"date": d, "market": nm, "o": o, "i": i, "y": y})
        f["u8"] = U8.reindex(pd.DatetimeIndex(d)).fillna(False).to_numpy(bool)
        frames.append(f)
    P = pd.concat(frames, ignore_index=True)
    for col in ("o", "i"):
        P[col] = P[col] - P.groupby("market")[col].transform("mean")
    return P, sha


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


def main(mode="main"):
    P, sha = build()
    P = P[P["date"] >= np.datetime64(POST_START)].reset_index(drop=True)
    res = {"experiment": "e635_a9_union8_session_etf", "window": [POST_START, END],
           "rows": int(len(P)), "dates": int(P["date"].nunique()),
           "markets": len(NAMES), "n_u8": int(P["u8"].sum()), "sha": sha[:16] if isinstance(sha, str) else sha}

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
        for bk, sd in [(63, 635002), (126, 635003)]:
            vv, _, _ = boot(P, 1000, sd, block=bk)
            blk[str(bk)] = {"se": round(float(vv.std(ddof=1)), 4),
                            "p": round(float((np.sum(np.abs(vv - f) >= abs(f)) + 1) / (len(vv) + 1)), 4)}
        res["blocks"] = blk
        pm, pmi, pmo = {}, {}, {}
        for nm in NAMES:
            Q = P[P.market == nm]
            fa, fia, foa = f_stat(Q)
            pm[nm] = round(fa, 3)
            pmi[nm] = round(fia, 3)
            pmo[nm] = round(foa, 3)
        res["per_market"] = pm
        res["per_market_intraday"] = pmi
        res["per_market_overnight"] = pmo
        res["n_positive"] = int(sum(1 for x in pm.values() if x > 0))
        res["n_positive_intraday"] = int(sum(1 for x in pmi.values() if x > 0))
        res["n_positive_overnight"] = int(sum(1 for x in pmo.values() if x > 0))
        res["feasible"] = bool(res["mde"] <= DELTA)

    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def selftest():
    # synthetic check: inject +8.5bp into intraday on u8 rows only
    rng = np.random.default_rng(7)
    days = pd.date_range("2013-01-01", periods=4000).values
    n = 4000 * 4
    P = pd.DataFrame({"date": np.repeat(days, 4),
                      "market": np.tile(["a", "b", "c", "d"], 4000),
                      "u8": rng.random(n) < 0.25,
                      "i": rng.normal(0, 50, n),
                      "o": rng.normal(0, 50, n)})
    P.loc[P["u8"], "i"] += 8.5
    f, _, _ = f_stat(P)

    P2, sha = build()
    resid = float(P2.groupby("market")[["i", "o"]].mean().abs().to_numpy().max())
    U8, U9, _ = union8()
    sub = bool((U9 & ~U8).sum() > 0)
    print(json.dumps({"selftest_f": round(f, 4), "ok": bool(f > 0),
                      "mean_resid": resid, "rows_full": int(len(P2)),
                      "dates_full": int(P2["date"].nunique()),
                      "u8_subset_of_u9": sub}, ensure_ascii=False))


if __name__ == "__main__":
    m = sys.argv[1] if len(sys.argv) > 1 else "main"
    selftest() if m == "selftest" else main(m)
