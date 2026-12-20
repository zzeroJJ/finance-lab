"""e585 — Dc1 변동성 매도·프리미엄: VIX가 이후 21거래일 실현변동성보다 높은가.

f = mean(VIX_t - RV21_t), vol pt(연율화 %p).
RV21_t = 100 * sqrt(252 * mean(r_{t+1..t+21}^2)), r = ln(C_s/C_{s-1}).
VIX: cboe_vix_history CLOSE(1990-01-02~2026-12-18), S&P: sp500_yahoo_1d_20261022 Close.
공통 거래일, t+21일까지 있는 날. BLOCK=63 메인, 21·126 강건성.
BLOCK 부트스트랩은 귀무중심 |mean(v*)-f| >= |f|.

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

H = 21
DELTA = 2.00
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 585001


def load(h=H):
    sp = pd.read_csv(SP, parse_dates=["Date"])[["Date", "Close"]].dropna()
    sp = sp.sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
    sp["r"] = np.log(sp["Close"]).diff()
    # 앞 h일 수익의 제곱합(그 시점 이후 실현분산)
    sq = sp["r"].to_numpy(float) ** 2
    n = len(sp)
    rv = np.full(n, np.nan)
    for i in range(n - h):
        rv[i] = np.sqrt(np.nanmean(sq[i + 1 : i + 1 + h]) * 252.0) * 100.0
    sp["rv"] = rv
    sp = sp[["Date", "rv"]].dropna()

    vx = pd.read_csv(VX)
    vx["Date"] = pd.to_datetime(vx["DATE"], format="%m/%d/%Y")
    vx = vx[["Date", "CLOSE"]].rename(columns={"CLOSE": "vix"}).drop_duplicates("Date")
    vx = vx.sort_values("Date").reset_index(drop=True)

    d = sp.merge(vx, on="Date", how="inner").dropna().reset_index(drop=True)
    d["x"] = d["vix"] - d["rv"]
    return d


def boot_mean(x, n, nb, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    out = []
    nblk = int(np.ceil(n / block))
    for _ in range(nb):
        st = rng.integers(0, n, nblk)
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out.append(float(np.mean(x[ii])))
    return np.array(out)


def main(mode="main"):
    d = load()
    n = len(d)
    x = d["x"].to_numpy(float)
    if mode == "power":
        v = boot_mean(x, n, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        print(json.dumps({
            "experiment": "e585_dc1_vrp", "rows": n,
            "dates": [str(d["Date"].iloc[0].date()), str(d["Date"].iloc[-1].date())],
            "sd_x": round(float(np.std(x, ddof=1)), 3),
            "mean_vix": round(float(d["vix"].mean()), 3),
            "mean_rv": round(float(d["rv"].mean()), 3),
            "se_boot400": round(se, 3), "mde": round(K_MDE * se, 3),
            "delta": DELTA, "feasible": bool(K_MDE * se <= DELTA),
        }, indent=1))
        return
    if mode == "selftest":
        toy = np.where(np.arange(100) % 20 == 0, 100.0, 0.0)
        print(json.dumps({"toy_mean": float(np.mean(toy))}))
        print(json.dumps({"direct_f": float(np.mean(x)), "rows": n,
                          "first": str(d["Date"].iloc[0].date()),
                          "last": str(d["Date"].iloc[-1].date()),
                          "vix_min": round(float(d["vix"].min()), 2),
                          "vix_max": round(float(d["vix"].max()), 2)}))
        return

    f = float(np.mean(x))
    v = boot_mean(x, n, B, SEED_B)
    se = float(v.std(ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    half_date = d["Date"].iloc[n // 2]
    h = (d["Date"] < half_date).to_numpy()
    h1, h2 = float(np.mean(x[h])), float(np.mean(x[~h]))
    res = {
        "experiment": "e585_dc1_vrp", "rows": n,
        "dates": [str(d["Date"].iloc[0].date()), str(d["Date"].iloc[-1].date())],
        "f": round(f, 4), "se": round(se, 4), "mde": round(K_MDE * se, 4),
        "delta": DELTA, "p": p,
        "ci": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)],
        "half_date": str(half_date.date()), "half1": round(h1, 4), "half2": round(h2, 4),
        "mean_vix": round(float(d["vix"].mean()), 4), "mean_rv": round(float(d["rv"].mean()), 4),
        "share_pos": round(float(np.mean(x > 0)), 4),
    }
    res["verdict"] = (
        "규칙 1 — VIX가 이후 실현변동성보다 높다" if f >= DELTA and p < .05 and h1 > 0 and h2 > 0
        else "규칙 2 — 차이 없음" if abs(f) < DELTA and K_MDE * se <= DELTA
        else "규칙 3 — 반대" if f <= -DELTA and p < .05 and h1 < 0 and h2 < 0
        else "규칙 4 — 그 밖"
    )
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "sens":
        sens = {}
        for bl in (21, 126):
            vv = boot_mean(x, n, B, SEED_B + bl, block=bl)
            sens[f"se_block{bl}"] = round(float(vv.std(ddof=1)), 4)
            sens[f"p_block{bl}"] = float((np.sum(np.abs(vv - f) >= abs(f)) + 1) / (len(vv) + 1))
        vv = boot_mean(x, n, B, SEED_B + 7)
        sens["p_seed2"] = float((np.sum(np.abs(vv - f) >= abs(f)) + 1) / (len(vv) + 1))
        sens["median_f"] = round(float(np.median(x)), 4)
        for nm, a, b in (("1990_2007", "1990-01-01", "2007-12-31"), ("2008_2026", "2008-01-01", "2026-12-31"),
                         ("2008_2009", "2008-01-01", "2009-12-31"), ("2020", "2020-01-01", "2020-12-31")):
            sub = d[(d["Date"] >= a) & (d["Date"] <= b)]
            sens[f"sub_{nm}_f"] = round(float(sub["x"].mean()), 4)
            sens[f"sub_{nm}_n"] = int(len(sub))
        # RV 42일 창 변형(판정 밖)
        d42 = None
        sp = pd.read_csv(SP, parse_dates=["Date"])[["Date", "Close"]].dropna().sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
        r42 = sp["Close"].pct_change().apply(lambda z: np.log(1 + z) if pd.notna(z) else np.nan)
        sq = r42.to_numpy(float) ** 2
        n2 = len(sp)
        rv42 = np.full(n2, np.nan)
        for i in range(n2 - 42):
            rv42[i] = np.sqrt(np.nanmean(sq[i + 1 : i + 1 + 42]) * 252.0) * 100.0
        sp["rv42"] = rv42
        sp = sp[["Date", "rv42"]].dropna()
        d42 = sp.merge(d[["Date", "vix"]], on="Date", how="inner").dropna()
        d42["x"] = d42["vix"] - d42["rv42"]
        sens["rv42_f"] = round(float(d42["x"].mean()), 4)
        sens["rv42_rows"] = int(len(d42))
        # 위기 제외
        noc = d[~d["Date"].dt.year.isin([2008, 2009, 2020])]
        sens["ex_crisis_f"] = round(float(noc["x"].mean()), 4)
        sens["ex_crisis_n"] = int(len(noc))
        print(json.dumps(sens, indent=1))
    return res


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
