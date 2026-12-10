"""e518 후보 단위 검정력 점검(SE·MDE만). 점값 f는 출력하지 않는다.

남은 단위 가운데 반환값 마스크를 쓰는 것들 중 어느 것이 잠글 문턱을 가를 수 있는지
먼저 잰다. 15지수 패널, 1980-01-02~2026-10-22, 시장 고정효과.
블록 길이 21일(단기 자기상관)과 252일(연 단위 국면) 두 가지로 SE를 낸다.
"""
import json
import numpy as np
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUNDLE = ROOT / "data" / "raw" / "global_index_bundle_20261022"
START, END = "1980-01-02", "2026-10-22"
GAPMAX, RCLIP = 10, 2500.0
SYMS = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse", "hsi",
        "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]
K_MDE = 2.8


def load(sym):
    df = pd.read_csv(BUNDLE / f"{sym}.csv", parse_dates=["Date"])[["Date", "Close"]]
    df = df.dropna().sort_values("Date").drop_duplicates("Date")
    d = df["Date"].values.astype("datetime64[D]")
    c = df["Close"].values.astype(float)
    r = np.full(len(d), np.nan)
    step = np.r_[9999, np.diff(d).astype(int)]
    r[1:] = 1e4 * np.log(c[1:] / c[:-1])
    r[step > GAPMAX] = np.nan
    r[np.abs(r) > RCLIP] = np.nan
    return d, r


def panel():
    T, Y, G = [], [], []
    for k, s in enumerate(SYMS):
        d, r = load(s)
        ok = (d >= np.datetime64(START)) & (d <= np.datetime64(END)) & np.isfinite(r)
        T.append(d[ok].astype("int64")); Y.append(r[ok]); G.append(np.full(ok.sum(), k))
    t = np.concatenate(T); y = np.concatenate(Y); g = np.concatenate(G)
    o = np.argsort(t, kind="stable")
    return t[o], y[o], g[o]


def masks(t):
    dt = t.astype("datetime64[D]")
    didx = pd.DatetimeIndex(dt)
    mo, dy, yr = didx.month.values, didx.day.values, didx.year.values
    out = {}
    out["halloween_11_4"] = np.isin(mo, (11, 12, 1, 2, 3, 4))
    out["santa_1224_0106"] = ((mo == 12) & (dy >= 24)) | ((mo == 1) & (dy <= 6))
    # 대통령 주기 3~4년차(취임 다음 해부터 센다): 1981 취임 -> 1983·1984가 3·4년차
    ph = (yr - 1981) % 4
    out["pres_y34"] = ph >= 2
    out["pres_midterm_apr_sep"] = (ph == 1) & np.isin(mo, (4, 5, 6, 7, 8, 9))
    return out


def f_stat(y, m, g, nm):
    ok = np.isfinite(y)
    yy, mm, gg = y[ok], m[ok], g[ok]
    n = np.bincount(gg, minlength=nm).astype(float)
    sm = np.bincount(gg[mm], minlength=nm).astype(float)
    sym = np.bincount(gg[mm], weights=yy[mm], minlength=nm)
    tot = np.bincount(gg, weights=yy, minlength=nm)
    sn = n - sm
    a = sym / sm; b = (tot - sym) / sn
    p = sm / n
    w = n * p * (1 - p)
    return float(np.sum(w * (a - b)) / np.sum(w))


def boot_se(t, y, g, m, nm, blockd, B=1000, seed=518001):
    t0 = t.min()
    blk = (t - t0) // blockd
    _, blk = np.unique(blk, return_inverse=True)
    nb = int(blk.max()) + 1
    parts = [np.where(blk == b)[0] for b in range(nb)]
    rng = np.random.default_rng(seed)
    out = np.empty(B)
    for i in range(B):
        pick = rng.integers(0, nb, nb)
        idx = np.concatenate([parts[p] for p in pick])
        out[i] = f_stat(y[idx], m[idx], g[idx], nm)
    return float(np.nanstd(out, ddof=1)), nb


def main():
    t, y, g = panel()
    nm = len(SYMS)
    res = {}
    for name, m in masks(t).items():
        row = {"w_mask": round(100 * float(m.mean()), 3), "n_mask": int(m.sum())}
        for bd in (21, 252):
            se, nb = boot_se(t, y, g, m, nm, bd)
            row[f"se_b{bd}"] = round(se, 4)
            row[f"mde_b{bd}"] = round(K_MDE * se, 4)
            row[f"nblk_b{bd}"] = nb
        res[name] = row
    res["_meta"] = {"n_rows": int(len(t)), "n_dates": int(np.unique(t).size),
                    "n_markets": nm, "sd_y": round(float(np.std(y, ddof=1)), 4)}
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
