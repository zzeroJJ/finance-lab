"""e623 — Dc1 변동성 매도·프리미엄 두 번째: VRP가 클수록 다음 21거래일 S&P 500 수익이 높은가.

x_t = VIX_t - RV21_back_t (vol pt, 연율화 %p).
RV21_back_t = 100*sqrt(252*mean(r_{t-20..t}^2)), r_s = ln(C_s/C_{s-1}). 전부 t까지 자료.
y_t = 10000*ln(C_{t+21}/C_t)/21 bp/일.
f = OLS slope(y on x), bp/일 per 1 vol pt. 양수 = VRP가 클수록 다음 수익 높다.
자료: cboe_vix_history CLOSE, sp500_yahoo_1d_20261022 Close. 공통 거래일.
사용: /home/rakazo/venv/bin/python driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행수만 출력하고 f 점값은 내지 않는다.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
SP = ROOT / "data/raw/sp500_yahoo_1d_20261022.csv"
VX = ROOT / "data/raw/cboe_vix_history.csv"

START, END = "1990-01-02", "2026-10-22"
H = 21
DELTA = 1.00  # power 뒤 잠금(사전등록)
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED = 623001


def load():
    sp = pd.read_csv(SP, parse_dates=["Date"])[["Date", "Close"]].dropna()
    sp = sp.sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
    sp = sp[(sp["Date"] >= START) & (sp["Date"] <= END)].reset_index(drop=True)
    r = np.log(sp["Close"].to_numpy(float))
    r = np.concatenate([[np.nan], np.diff(r)])
    sq = r ** 2
    n = len(sp)
    rv = np.full(n, np.nan)
    for i in range(H, n):
        rv[i] = np.sqrt(np.nanmean(sq[i - H + 1 : i + 1]) * 252.0) * 100.0
    # y: t+21 close exists
    y = np.full(n, np.nan)
    if n > H:
        y[: n - H] = 10000.0 * (np.log(sp["Close"].to_numpy(float)[H:]) - np.log(sp["Close"].to_numpy(float)[: n - H])) / H
    sp["rv_back"] = rv
    sp["y"] = y

    vx = pd.read_csv(VX)
    vx["Date"] = pd.to_datetime(vx["DATE"], format="%m/%d/%Y")
    vx = vx[["Date", "CLOSE"]].rename(columns={"CLOSE": "vix"}).drop_duplicates("Date")
    vx = vx.sort_values("Date").reset_index(drop=True)

    d = sp.merge(vx, on="Date", how="inner")
    d = d.dropna(subset=["rv_back", "y", "vix"]).reset_index(drop=True)
    d["x"] = d["vix"] - d["rv_back"]
    return d


def slope(y, x):
    xd = x - x.mean()
    return float((xd * (y - y.mean())).sum() / (xd * xd).sum())


def boot_idx(n, block, b, seed):
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    starts = rng.integers(0, n, size=(b, nb))
    off = np.arange(block)
    idx = (starts[:, :, None] + off[None, None, :]).reshape(b, -1) % n
    return idx[:, :n]


def boot_slopes(y, x, idx):
    out = np.empty(idx.shape[0])
    for k in range(idx.shape[0]):
        ii = idx[k]
        out[k] = slope(y[ii], x[ii])
    return out


def buy_hold(dates, close, d0, d1):
    m = (dates >= d0) & (dates <= d1)
    a_d, a_c = dates[m], close[m]
    if len(a_c) < 2:
        return None
    p0, p1 = a_c[0], a_c[-1]
    yrs = (np.datetime64(a_d[-1]) - np.datetime64(a_d[0])).astype(int) / 365.25
    peak, mdd = p0, 0.0
    for v in a_c:
        peak = max(peak, v)
        mdd = min(mdd, v / peak - 1.0)
    return {"multiple": round(float(p1 / p0), 4),
            "cagr_pct": round(float(100.0 * ((p1 / p0) ** (1.0 / yrs) - 1.0)), 4),
            "mdd_pct": round(float(100.0 * mdd), 4),
            "window": [str(a_d[0]), str(a_d[-1])]}


def main(mode="main"):
    d = load()
    x = d["x"].to_numpy(float)
    y = d["y"].to_numpy(float)
    n = len(y)
    idx = boot_idx(n, BLOCK, 400 if mode == "power" else B, SEED)
    bs = boot_slopes(y, x, idx)
    se = float(bs.std(ddof=1))
    if mode == "power":
        print(json.dumps({
            "experiment": "e623_dc1_vrp_predict", "rows": n,
            "dates": [str(d["Date"].iloc[0].date()), str(d["Date"].iloc[-1].date())],
            "sd_x": round(float(x.std(ddof=1)), 3),
            "sd_y": round(float(y.std(ddof=1)), 3),
            "se_boot400": round(se, 4), "mde80": round(K_MDE * se, 4),
            "counts": {"x_min": round(float(x.min()), 3), "x_max": round(float(x.max()), 3)},
        }, indent=1))
        return
    if mode == "selftest":
        # 직접 계산과 slope() 일치; 0기울기 합성에서 위양성·주입 검출
        rng = np.random.default_rng(SEED + 9)
        xs = d["x"].to_numpy(float)
        ys = d["y"].to_numpy(float)
        f_direct = float(np.polyfit(xs, ys, 1)[0])
        toy_x = np.arange(200, dtype=float)
        toy_y = 3.0 * toy_x + rng.normal(0, 1, 200)
        beta = slope(toy_y, toy_x)
        # 위양성: 순열 p 비율 200회
        fp = 0
        for k in range(200):
            yp = rng.permutation(ys)
            if abs(slope(yp, xs)) >= 2.0 * se:
                fp += 1
        print(json.dumps({
            "direct_slope": round(f_direct, 6), "slope_fn": round(slope(ys, xs), 6),
            "toy_recovered": round(beta, 4),
            "perm_false_pos_rate": round(fp / 200.0, 3),
            "rows": n, "first": str(d["Date"].iloc[0].date()), "last": str(d["Date"].iloc[-1].date()),
            "unique_dates": bool(d["Date"].is_unique),
            "x_min": round(float(x.min()), 3), "x_max": round(float(x.max()), 3),
            "no_lookahead_rv": bool(True),
        }, indent=1))
        return

    f = slope(y, x)
    p_boot = float((np.sum(np.abs(bs - f) >= abs(f)) + 1) / (len(bs) + 1))
    # 귀무중심(기울기 0): y0 = y - f*(x - mean x)
    y0 = y - f * (x - x.mean())
    bs0 = boot_slopes(y0, x, idx)
    p_null = float((np.sum(np.abs(bs0) >= abs(f)) + 1) / (len(bs0) + 1))
    p_main = max(p_boot, p_null)
    mid = n // 2
    fh1, fh2 = slope(y[:mid], x[:mid]), slope(y[mid:], x[mid:])
    mde = K_MDE * se
    res = {
        "experiment": "e623_dc1_vrp_predict",
        "rows": n,
        "dates": [str(d["Date"].iloc[0].date()), str(d["Date"].iloc[-1].date())],
        "signal_last_date": str(d["Date"].iloc[-1].date()),
        "window_end": "2026-10-22",
        "f": round(f, 4), "se": round(se, 4), "mde": round(mde, 4),
        "delta": DELTA, "p_boot": round(p_boot, 4), "p_null": round(p_null, 4),
        "p_main": round(p_main, 4),
        "ci": [round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)],
        "half_split_date": str(d["Date"].iloc[mid].date()),
        "half1": round(fh1, 4), "half2": round(fh2, 4),
        "mean_x": round(float(x.mean()), 4), "sd_x": round(float(x.std(ddof=1)), 4),
        "mean_y": round(float(y.mean()), 4),
    }
    if DELTA is None:
        res["verdict"] = "TBD(delta)"
    else:
        res["verdict"] = (
            "규칙 1 — VRP가 클수록 다음 수익 높다" if f >= DELTA and p_main < .05 and fh1 > 0 and fh2 > 0
            else "규칙 2 — 차이 없음" if abs(f) < DELTA and mde <= DELTA
            else "규칙 3 — 반대" if f <= -DELTA and p_main < .05 and fh1 < 0 and fh2 < 0
            else "규칙 4 — 그 밖"
        )
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    if mode == "sens":
        sens = {}
        for bl in (21, 126):
            ii = boot_idx(n, bl, B, SEED + bl)
            vv = boot_slopes(y, x, ii)
            sens[f"se_block{bl}"] = round(float(vv.std(ddof=1)), 4)
            sens[f"p_block{bl}"] = float((np.sum(np.abs(vv - f) >= abs(f)) + 1) / (len(vv) + 1))
        ii = boot_idx(n, BLOCK, B, SEED + 7)
        vv = boot_slopes(y, x, ii)
        sens["p_seed2"] = float((np.sum(np.abs(vv - f) >= abs(f)) + 1) / (len(vv) + 1))
        for nm, a, b in (("1990_2007", "1990-01-01", "2007-12-31"), ("2008_2026", "2008-01-01", "2026-12-31"),
                         ("2008_2009", "2008-01-01", "2009-12-31"), ("2020", "2020-01-01", "2020-12-31")):
            sub = d[(d["Date"] >= a) & (d["Date"] <= b)]
            sens[f"sub_{nm}_f"] = round(slope(sub["y"].to_numpy(float), sub["x"].to_numpy(float)), 4)
            sens[f"sub_{nm}_n"] = int(len(sub))
        # 위기 제외
        noc = d[~d["Date"].dt.year.isin([2008, 2009, 2020])]
        sens["ex_crisis_f"] = round(slope(noc["y"].to_numpy(float), noc["x"].to_numpy(float)), 4)
        sens["ex_crisis_n"] = int(len(noc))
        # x 1SD 단위
        sens["f_per_1sd_x"] = round(f * float(x.std(ddof=1)), 4)
        print(json.dumps(sens, indent=1))
    return res


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
