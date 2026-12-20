"""e611 — Bb2 롤·크러시: 원유(USO)의 실현 롤수익(USO 수익률 − WTI 현물 수익률)이
다음 21거래일 USO 수익을 예측하는가.

x_t = 100 * [ln(USO_t / USO_{t-63}) - ln(WTI_t / WTI_{t-63})]  (63거래일 실현 롤수익, %p / 63일, 10%p 단위로 나눔)
      = 10 * [ln(USO_t / USO_{t-63}) - ln(WTI_t / WTI_{t-63})]  (10%p 단위)
양수 = USO가 현물보다 더 올랐다 = 백워데이션(양의 롤수익), 음수 = 콘탱고.
y_t = 10000 * ln(USO_{t+21} / USO_t) / 21   (다음 21거래일 USO 수익의 일평균 bp/일).
f = slope(y on x) bp/일 per 10%p 롤수익. 양수 = 롤수익 높을수록 다음 수익 높음.
사용: python driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수·날짜만 출력하고 f 점값은 내지 않는다.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

D = Path(__file__).parent
ROOT = D.resolve().parents[3]
USO = ROOT / "data/raw/uso_yahoo_1d.csv"
WTI = ROOT / "data/raw/dcoilwtico_fred_1d_20261113.csv"
SPTR = ROOT / "data/raw/sp500_tr_yahoo_1d.csv"

LOOKBACK = 63
HORIZON = 21
K_MDE = 2.8
BLOCK = 63
B = 2000
SEED = 611001
DELTA = 10.50  # bp/day per 10%p roll yield (locked in prereg after power run)


def read_uso():
    d, c = [], []
    with open(USO) as f:
        for r in csv.DictReader(f):
            try:
                d.append(r["date"])
                c.append(float(r["adjclose"]))
            except (KeyError, TypeError, ValueError):
                continue
    return d, np.array(c, float)


def read_wti():
    d, v = [], []
    with open(WTI) as f:
        for r in csv.DictReader(f):
            raw = r["DCOILWTICO"].strip()
            if raw in ("", "."):
                continue
            try:
                v.append(float(raw))
            except ValueError:
                continue
            d.append(r["observation_date"])
    return d, np.array(v, float)


def load_pair():
    du, cu = read_uso()
    dw, vw = read_wti()
    # WTI asof onto USO trading dates
    w_asof = np.full(len(du), np.nan)
    wgap = np.zeros(len(du), int)
    j = -1
    for i, d in enumerate(du):
        while j + 1 < len(dw) and dw[j + 1] <= d:
            j += 1
        if j >= 0:
            w_asof[i] = vw[j]
            wgap[i] = (np.datetime64(d) - np.datetime64(dw[j])).astype(int)
    x, y, sig, end = [], [], [], []
    maxgap = 0
    last_wti_date = dw[-1]
    for t in range(LOOKBACK, len(du) - HORIZON):
        if du[t] > last_wti_date:
            continue
        if not (np.isfinite(w_asof[t]) and np.isfinite(w_asof[t - LOOKBACK])):
            continue
        if w_asof[t] <= 0 or w_asof[t - LOOKBACK] <= 0 or cu[t] <= 0 or cu[t - LOOKBACK] <= 0 or cu[t + HORIZON] <= 0:
            continue
        roll = np.log(cu[t] / cu[t - LOOKBACK]) - np.log(w_asof[t] / w_asof[t - LOOKBACK])
        x.append(10.0 * roll)
        y.append(10000.0 * np.log(cu[t + HORIZON] / cu[t]) / HORIZON)
        maxgap = max(maxgap, int(wgap[t]), int(wgap[t - LOOKBACK]))
        sig.append(du[t])
        end.append(du[t + HORIZON])
    return np.array(x), np.array(y), sig, end, maxgap, du, cu


def slope(x, y):
    xc = x - x.mean()
    den = (xc * xc).sum()
    if den <= 0:
        return float("nan")
    return float((xc * (y - y.mean())).sum() / den)


def boot_slopes(x, y, block, b, seed):
    rng = np.random.default_rng(seed)
    n = len(x)
    nb = int(np.ceil(n / block))
    out = np.empty(b)
    for k in range(b):
        starts = rng.integers(0, n - block + 1, size=nb)
        sel = (starts[:, None] + np.arange(block)[None, :]).ravel()[:n]
        out[k] = slope(x[sel], y[sel])
    return out


def boot_stat(x, y, block, b, seed, f):
    bs = boot_slopes(x, y, block, b, seed)
    se = float(bs.std(ddof=1))
    p = float(np.mean(np.abs(bs - f) >= abs(f)))
    ci = [float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))]
    return se, p, ci


def buy_hold_series(d, c, d0, d1):
    a = [(di, ci) for di, ci in zip(d, c) if d0 <= di <= d1]
    if len(a) < 2:
        return None
    p0, p1 = a[0][1], a[-1][1]
    yrs = (np.datetime64(a[-1][0]) - np.datetime64(a[0][0])).astype(int) / 365.25
    peak = p0
    mdd = 0.0
    for _, v in a:
        peak = max(peak, v)
        mdd = min(mdd, v / peak - 1.0)
    return {
        "multiple": round(p1 / p0, 4),
        "cagr_pct": round(100.0 * ((p1 / p0) ** (1.0 / yrs) - 1.0), 4),
        "mdd_pct": round(100.0 * mdd, 4),
        "window": [a[0][0], a[-1][0]],
    }


def main(mode):
    x, y, sig_dates, end_dates, maxgap, du, cu = load_pair()
    n = len(x)
    if mode == "power":
        bs = boot_slopes(x, y, BLOCK, 400, SEED)
        se = float(bs.std(ddof=1))
        print(json.dumps({
            "rows": n, "se_400": round(se, 4), "mde": round(K_MDE * se, 4),
            "first_signal": sig_dates[0], "last_signal": sig_dates[-1],
            "window_end": end_dates[-1],
            "x_sd": round(float(x.std()), 4), "y_sd": round(float(y.std()), 4),
            "max_wti_asof_gap_days": int(maxgap),
        }, indent=1))
        return
    f = slope(x, y)
    if mode == "main":
        se, p, ci = boot_stat(x, y, BLOCK, B, SEED, f)
        mde = K_MDE * se
        mid_date = sig_dates[n // 2]
        i1 = np.array([d < mid_date for d in sig_dates])
        h1, h2 = slope(x[i1], y[i1]), slope(x[~i1], y[~i1])
        q20, q80 = np.quantile(x, [0.2, 0.8])
        top = y[x >= q80]
        bot = y[x <= q20]
        dw, vw = read_wti()
        ds, cs = [], []
        with open(SPTR) as fh:
            for r in csv.DictReader(fh):
                try:
                    ds.append(r["date"]); cs.append(float(r["adjclose"]))
                except (KeyError, TypeError, ValueError):
                    continue
        out = {
            "experiment": "e611_bb2_oil_roll_yield",
            "rows": n, "f": round(f, 4), "se": round(se, 4), "mde": round(mde, 4),
            "delta": DELTA, "p": p, "ci": [round(c, 4) for c in ci],
            "half_split": mid_date, "half1": round(h1, 4), "half2": round(h2, 4),
            "mean_x": round(float(x.mean()), 4), "mean_y": round(float(y.mean()), 4),
            "x_min": round(float(x.min()), 4), "x_max": round(float(x.max()), 4),
            "y_min": round(float(y.min()), 4), "y_max": round(float(y.max()), 4),
            "n_top20": int(len(top)), "mean_top20": round(float(top.mean()), 4),
            "n_bottom20": int(len(bot)), "mean_bottom20": round(float(bot.mean()), 4),
            "first_signal": sig_dates[0], "last_signal": sig_dates[-1],
            "window_end": end_dates[-1],
            "max_wti_asof_gap_days": int(maxgap),
            "bh_uso": buy_hold_series(du, cu, sig_dates[0], end_dates[-1]),
            "bh_sp500_tr": buy_hold_series(ds, cs, sig_dates[0], end_dates[-1]),
        }
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if mode == "sens":
        out = {}
        for blk in (21, 63, 126, 252):
            se, p, _ = boot_stat(x, y, blk, 1000, SEED, f)
            out[f"block{blk}"] = {"se": round(se, 4), "p": round(p, 4)}
        rx = np.argsort(np.argsort(x)).astype(float)
        out["rank_f"] = round(slope(rx, y), 4)
        zx = (x - x.mean()) / x.std()
        out["z_f_per_sd"] = round(slope(zx, y), 4)
        subs = [("2006_2012", "2006-01-01", "2012-12-31"), ("2013_2019", "2013-01-01", "2019-12-31"),
                ("2020_2026", "2020-01-01", "2026-12-31")]
        for name, a, b in subs:
            m = np.array([a <= d <= b for d in sig_dates])
            out[name] = {"n": int(m.sum()), "f": round(slope(x[m], y[m]), 4) if m.sum() > 2 else None}
        cr = np.array([("2008-09-01" <= d <= "2009-06-30") or ("2020-02-01" <= d <= "2020-06-30") for d in sig_dates])
        out["ex_crisis_f"] = round(slope(x[~cr], y[~cr]), 4)
        out["ex_crisis_n"] = int((~cr).sum())
        # alternative lookback 21 and 126
        for lb in (21, 126):
            x2, y2 = [], []
            # rebuild quickly
            dw, vw = read_wti()
            w_asof = np.full(len(du), np.nan)
            j = -1
            for i, d in enumerate(du):
                while j + 1 < len(dw) and dw[j + 1] <= d:
                    j += 1
                if j >= 0:
                    w_asof[i] = vw[j]
            for t in range(lb, len(du) - HORIZON):
                if du[t] > dw[-1]:
                    continue
                if not (np.isfinite(w_asof[t]) and np.isfinite(w_asof[t - lb])):
                    continue
                if w_asof[t] <= 0 or w_asof[t - lb] <= 0 or cu[t] <= 0 or cu[t - lb] <= 0 or cu[t + HORIZON] <= 0:
                    continue
                roll = np.log(cu[t] / cu[t - lb]) - np.log(w_asof[t] / w_asof[t - lb])
                x2.append(10.0 * roll)
                y2.append(10000.0 * np.log(cu[t + HORIZON] / cu[t]) / HORIZON)
            out[f"lookback{lb}_f"] = round(slope(np.array(x2), np.array(y2)), 4)
            out[f"lookback{lb}_n"] = len(x2)
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if mode == "selftest":
        xc = x - x.mean(); yc = y - y.mean()
        f2 = float((xc * yc).sum() / (xc * xc).sum())
        toy = slope(x, y + 0.5 * x)
        print(json.dumps({
            "rows": n, "first": sig_dates[0], "last": sig_dates[-1], "window_end": end_dates[-1],
            "f_direct": round(f2, 4), "f_slope": round(f, 4), "match": abs(f2 - f) < 1e-12,
            "x_min": round(float(x.min()), 4), "x_max": round(float(x.max()), 4),
            "y_min": round(float(y.min()), 4), "y_max": round(float(y.max()), 4),
            "toy_inject_df": round(toy - f, 4),
        }, indent=1))
        return


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
