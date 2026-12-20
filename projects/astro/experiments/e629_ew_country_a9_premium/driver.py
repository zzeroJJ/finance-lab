"""e629 — A9 9마스크 합집합 프리미엄을 미국 상장 국가 ETF 20종 패널에서 처음 잰다.

e569(e569_premium_1990)와 같은 통계량 f = mean(y | 마스크일) - mean(y | 비마스크일),
시장 평균 제거, bp/일. 마스크는 e458.build의 A9 9개 합집합. 자료는 새 등록본
ew_etf_bundle_1d_20261113(20개 국가 ETF, 1996-03-18~2026-11-12). SPY는 판정 밖 참고.

사용: python3 driver.py [power|main|sens]
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
EWDIR = ROOT / "data" / "raw" / "e307_ew_20261113"
E458 = D.parent / "e458_phpre_book_marginal"

START, END = "1996-03-18", "2026-11-12"
HALF = "2011-06-01"
DELTA = 8.00
K_MDE, BLOCK, B_BOOT, B_SHIFT = 2.8, 21, 2000, 2000
SEED_B, SEED_S, SEED_T = 629001, 629002, 629003
GAPMAX, RCLIP = 10, 2500.0
NAMES = ["EWA", "EWC", "EWD", "EWG", "EWH", "EWI", "EWJ", "EWK", "EWL", "EWM",
         "EWN", "EWO", "EWP", "EWQ", "EWS", "EWT", "EWU", "EWW", "EWY", "EWZ"]


def rets(path):
    df = pd.read_csv(path, parse_dates=["Date"])
    df = df[["Date", "Close"]].dropna().sort_values("Date")
    d = df["Date"].values.astype("datetime64[D]")
    c = df["Close"].values.astype(float)
    gap = np.r_[99, np.diff(d.astype("int64"))]
    y = np.r_[np.nan, 1e4 * np.diff(np.log(c))]
    ok = (gap <= GAPMAX) & np.isfinite(y)
    y = np.where(ok, y, np.nan)
    y[np.abs(y) > RCLIP] = np.nan
    return d, y


def a9_series():
    spec = importlib.util.spec_from_file_location("e458", E458 / "driver.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    dates, r, m9, rfb, sha, miss = m.build()
    dates = np.asarray(dates)
    if dates.dtype.kind == "i":
        dates = dates.astype("datetime64[D]")
    U = np.zeros(len(dates), bool)
    for k in m9:
        U |= np.asarray(m9[k], bool)
    return pd.Series(U, index=pd.DatetimeIndex(dates)), sha


def build(names):
    ser, sha = a9_series()
    frames = []
    for nm in names:
        d, y = rets(EWDIR / f"{nm}.csv")
        k = (d >= np.datetime64(START)) & (d <= np.datetime64(END)) & np.isfinite(y)
        d, y = d[k], y[k]
        mk = ser.reindex(pd.DatetimeIndex(d)).fillna(False).to_numpy(bool)
        frames.append(pd.DataFrame({"date": d, "market": nm, "y": y, "mask": mk}))
    P = pd.concat(frames, ignore_index=True)
    P["y"] = P["y"] - P.groupby("market")["y"].transform("mean")
    return P, sha


def f_stat(y, m):
    a, b = y[m], y[~m]
    if len(a) < 2 or len(b) < 2:
        return np.nan, np.nan
    return a.mean() - b.mean(), np.sqrt(np.var(a, ddof=1) / len(a) + np.var(b, ddof=1) / len(b))


def boot(y, m, di, nD, nb, B, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(B):
        st = rng.integers(0, nb, size=nb)
        idx = np.concatenate([np.arange(s * block, min(s * block + block, nD)) for s in st])
        take = np.isin(di, idx)
        v, _ = f_stat(y[take], m[take])
        if np.isfinite(v):
            vals.append(v)
    return np.array(vals)


def main(mode="main"):
    P, sha = build(NAMES)
    y = P["y"].to_numpy()
    m = P["mask"].to_numpy(bool)
    dates = P["date"].to_numpy()
    uniq, di = np.unique(dates, return_inverse=True)
    nD = len(uniq)
    nb = int(np.ceil(nD / BLOCK))
    f, se_iid = f_stat(y, m)

    base = {"rows": int(len(y)), "markets": len(NAMES), "dates": int(nD),
            "mask_rows": int(m.sum()), "mask_dates": int(np.unique(dates[m]).size),
            "mask_share": round(float(m.mean()), 4),
            "sd_y": round(float(np.std(y, ddof=1)), 4),
            "sp_sha256": sha}
    if mode == "power":
        vals = boot(y, m, di, nD, nb, 400, SEED_B)
        se_b = float(np.std(vals, ddof=1))
        base.update({"se_iid": round(float(se_iid), 4), "se_boot400": round(se_b, 4),
                     "se_ratio": round(se_b / float(se_iid), 3),
                     "mde_iid": round(K_MDE * float(se_iid), 4),
                     "mde_boot": round(K_MDE * se_b, 4), "delta_star": DELTA,
                     "feasible": bool(K_MDE * se_b <= DELTA), "f_hidden": True})
        print(json.dumps(base, indent=1, ensure_ascii=False))
        return base

    vals = boot(y, m, di, nD, nb, B_BOOT, SEED_B)
    se_b = float(np.std(vals, ddof=1))
    p_boot = float((np.sum(np.abs(vals - f) >= abs(f)) + 1) / (len(vals) + 1))
    ci = [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))]

    md = np.unique(dates[m])
    mi = np.searchsorted(uniq, md)
    rng2 = np.random.default_rng(SEED_S)
    sh = []
    for _ in range(B_SHIFT):
        k = int(rng2.integers(1, nD))
        mm = np.isin(di, (mi + k) % nD)
        v, _ = f_stat(y, mm)
        if np.isfinite(v):
            sh.append(v)
    sh = np.array(sh)
    p_shift = float((np.sum(np.abs(sh - sh.mean()) >= abs(f)) + 1) / (len(sh) + 1))
    p_main = max(p_boot, p_shift)

    h = dates < np.datetime64(HALF)
    f1, _ = f_stat(y[h], m[h])
    f2, _ = f_stat(y[~h], m[~h])
    mde = K_MDE * se_b
    if f >= DELTA and p_main < .05 and f1 > 0 and f2 > 0:
        verdict = "규칙 1 — 국가 ETF 패널에서 8bp/일 이상 양"
    elif abs(f) < DELTA and mde <= DELTA:
        verdict = "규칙 2 — 차이 없음"
    elif f <= -DELTA and p_main < .05 and f1 < 0 and f2 < 0:
        verdict = "규칙 3 — 역전"
    else:
        verdict = "규칙 4 — 판별 불가"

    res = {"experiment": "e629_ew_country_a9_premium", "window": [START, END], "delta_star": DELTA,
           **base, "f": round(float(f), 4), "se_iid": round(float(se_iid), 4),
           "se_boot": round(se_b, 4), "mde": round(mde, 4),
           "p_boot": p_boot, "p_shift": p_shift, "p_main": p_main,
           "ci95": [round(x, 4) for x in ci],
           "half1": round(float(f1), 4), "half2": round(float(f2), 4),
           "mean_mask": round(float(y[m].mean()), 4),
           "mean_other": round(float(y[~m].mean()), 4), "verdict": verdict}

    if mode == "sens":
        spP, _ = build(["SPY"])
        spy, spm = spP.y.to_numpy(), spP["mask"].to_numpy(bool)
        b63 = boot(y, m, di, nD, nb, 400, SEED_T, block=63)
        res["sens"] = {
            "spy_only_f": round(float(f_stat(spy, spm)[0]), 4),
            "spy_mask_rows": int(spm.sum()),
            "from_2020_f": round(float(f_stat(y[dates >= np.datetime64("2020-01-02")],
                                               m[dates >= np.datetime64("2020-01-02")])[0]), 4),
            "from_2013_f": round(float(f_stat(y[dates >= np.datetime64("2013-01-02")],
                                               m[dates >= np.datetime64("2013-01-02")])[0]), 4),
            "block63_se": round(float(np.std(b63, ddof=1)), 4),
            "block63_p": round(float((np.sum(np.abs(b63 - b63.mean()) >= abs(f)) + 1) / (len(b63) + 1)), 4),
            "per_market": {nm: round(float(f_stat(P[P.market == nm].y.to_numpy(),
                                                  P[P.market == nm]["mask"].to_numpy(bool))[0]), 2)
                           for nm in NAMES},
        }
    print(json.dumps(res, indent=1, ensure_ascii=False))
    (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
