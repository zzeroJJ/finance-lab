"""e663 — 새 자료 VIX9D/VIX6M: 단기(9일) 변동성이 6개월 변동성보다 높은(역전) 날 다음 21거래일 S&P 500 총수익이 높은가.

자료: vix9d_cboe_1d(2011-01-04~2026-12-21), vix6m_cboe_1d(2008-01-02~2026-12-21), sp500_tr_yahoo_1d.
x_t = VIX9D_t / VIX6M_t. 문턱: 해마다 그 해 이전 ratio의 20·80 백분위(확장).
y_t = 1e4·ln(TR_{t+21}/TR_t) (21거래일 누적 bp).
f = [mean(y | ratio 상위 20%) − mean(y | ratio 하위 20%)] / 21 bp/일.
양수 = 역전(상위) 뒤 다음 21거래일 수익이 높다.
BLOCK=63, B=2000, seed=663001.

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
V9 = ROOT / "data/raw/vix9d_cboe_1d.csv"
V6 = ROOT / "data/raw/vix6m_cboe_1d.csv"
TR = ROOT / "data/raw/sp500_tr_yahoo_1d.csv"

DELTA = 8.00
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 663001
HALF = "2019-01-01"
H = 21


def load():
    v9 = pd.read_csv(V9)
    v9.columns = [c.strip().lower() for c in v9.columns]
    v9["date"] = pd.to_datetime(v9["date"], format="%m/%d/%Y", errors="coerce")
    v9 = v9.dropna(subset=["date", "close"])[["date", "close"]].rename(columns={"close": "v9"})
    v6 = pd.read_csv(V6)
    v6.columns = [c.strip().lower() for c in v6.columns]
    v6["date"] = pd.to_datetime(v6["date"], format="%m/%d/%Y", errors="coerce")
    v6 = v6.dropna(subset=["date", "close"])[["date", "close"]].rename(columns={"close": "v6"})
    tr = pd.read_csv(TR, parse_dates=["date"])[["date", "adjclose"]].dropna()
    tr = tr.drop_duplicates("date").sort_values("date")
    df = tr.merge(v9, on="date", how="inner").merge(v6, on="date", how="inner")
    df = df.drop_duplicates("date").sort_values("date").reset_index(drop=True)
    df = df[(df["v9"] > 0) & (df["v6"] > 0)].reset_index(drop=True)
    logc = np.log(df["adjclose"].to_numpy(float))
    n = len(df)
    y = np.full(n, np.nan)
    y[: n - H] = 1e4 * (logc[H:] - logc[: n - H])
    ratio = (df["v9"] / df["v6"]).to_numpy(float)
    return df, ratio, y


def classify(ratio, dates):
    top = np.zeros(len(ratio), dtype=bool)
    bot = np.zeros(len(ratio), dtype=bool)
    yr = dates.dt.year.to_numpy()
    for i, yy in enumerate(yr):
        prev = ratio[yr < yy]
        if len(prev) < 50:
            continue
        q20, q80 = np.percentile(prev, [20, 80])
        if ratio[i] >= q80:
            top[i] = True
        elif ratio[i] <= q20:
            bot[i] = True
    return top, bot


def f_stat(ratio, y, top, bot):
    ok = ~np.isnan(y)
    sel = ok & (top | bot)
    if sel.sum() == 0:
        return np.nan
    return float((y[ok & top].mean() - y[ok & bot].mean()) / H)


def boot(y, top, bot, n, nb, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    ok = ~np.isnan(y)
    good = np.where(ok)[0]
    m = len(good)
    out = np.empty(nb)
    for b in range(nb):
        st = rng.integers(0, m, int(np.ceil(m / block)))
        ii = good[((st[:, None] + np.arange(block)[None, :]) % m).ravel()[:m]]
        t = top[ii]; bt = bot[ii]
        out[b] = (y[ii][t].mean() - y[ii][bt].mean()) / H if t.any() and bt.any() else np.nan
    return out


def bh_total(start, end):
    tr = pd.read_csv(TR, parse_dates=["date"])[["date", "adjclose"]].dropna()
    tr = tr.sort_values("date").drop_duplicates("date")
    tr = tr[(tr["date"] >= start) & (tr["date"] <= end)]
    c = tr["adjclose"].to_numpy(float)
    m = c[-1] / c[0]
    yrs = len(c) / 252.0
    mdd = float((c / np.maximum.accumulate(c) - 1).min())
    return {"multiple": round(float(m), 4), "cagr_pct": round(float((m ** (1 / yrs) - 1) * 100), 4),
            "mdd_pct": round(float(mdd * 100), 4),
            "window": [str(tr["date"].iloc[0].date()), str(tr["date"].iloc[-1].date())]}


def main(mode="main"):
    df, ratio, y = load()
    dates = df["date"]
    top, bot = classify(ratio, dates)
    ok = ~np.isnan(y)
    n = int(ok.sum())
    if mode == "power":
        v = boot(y, top, bot, len(y), 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        out = {"experiment": "e663_vix9d_vix6m_ratio", "rows": n,
               "top": int((top & ok).sum()), "bot": int((bot & ok).sum()),
               "dates": [str(dates[ok].iloc[0].date()), str(dates[ok].iloc[-1].date())],
               "se_400": round(se, 4), "mde": round(K_MDE * se, 4), "delta": DELTA,
               "feasible": bool(K_MDE * se <= DELTA)}
        print(json.dumps(out, indent=1))
        (D / "power_out.txt").write_text(json.dumps(out, indent=1))
        return

    f = f_stat(ratio, y, top, bot)
    if mode == "selftest":
        okm = ~np.isnan(y)
        direct = float((y[okm & top].mean() - y[okm & bot].mean()) / H)
        out = {"direct_f": round(f, 4), "match": bool(abs(f - direct) < 1e-9),
               "rows": n, "top": int((top & okm).sum()), "bot": int((bot & okm).sum()),
               "first": str(dates[okm].iloc[0].date()), "last": str(dates[okm].iloc[-1].date()),
               "ratio_range": [round(float(ratio.min()), 4), round(float(ratio.max()), 4)]}
        print(json.dumps(out, indent=1))
        (D / "selftest_out.txt").write_text(json.dumps(out, indent=1))
        return

    if mode == "sens":
        out = {}
        for blk, sd in ((21, SEED_B + 1), (126, SEED_B + 2), (252, SEED_B + 3), (63, SEED_B + 4)):
            v = boot(y, top, bot, len(y), 1000, sd, block=blk)
            out[f"block{blk}"] = {"se": round(float(np.nanstd(v, ddof=1)), 4),
                                  "p": round(float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1)), 4)}
        dd = dates[ok]
        yr = dd.dt.year.to_numpy()
        for a, b in ((2011, 2015), (2016, 2020), (2021, 2026)):
            mm = (yr >= a) & (yr <= b)
            yy = y[ok][mm]; tt = top[ok][mm]; bb = bot[ok][mm]
            out[f"{a}_{b}"] = {"f": round(float((yy[tt].mean() - yy[bb].mean()) / H), 4), "n": int(mm.sum())}
        out["bh_tr"] = bh_total(dates[ok].iloc[0], dates[ok].iloc[-1])
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return

    v = boot(y, top, bot, len(y), B, SEED_B)
    se = float(np.nanstd(v, ddof=1))
    mde = K_MDE * se
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    qlo, qhi = np.percentile(v - f, [2.5, 97.5])
    dd = dates[ok]
    m1 = np.asarray(dd < pd.Timestamp(HALF))
    m2 = ~m1
    yy = y[ok]; tt = top[ok]; bb = bot[ok]
    f1 = float((yy[m1 & tt].mean() - yy[m1 & bb].mean()) / H)
    f2 = float((yy[m2 & tt].mean() - yy[m2 & bb].mean()) / H)
    if mde > DELTA:
        verdict = "검정력 폐기 — 판정 없음(MDE > δ*)"
    elif f >= DELTA and p < .05 and f1 > 0 and f2 > 0:
        verdict = "규칙 1 — 가설 방향(역전 뒤 다음 21거래일 수익 높음)"
    elif abs(f) < DELTA and mde <= DELTA:
        verdict = "규칙 2 — 차이 없음"
    elif f <= -DELTA and p < .05 and f1 < 0 and f2 < 0:
        verdict = "규칙 3 — 반대 방향"
    else:
        verdict = "규칙 4 — 그 밖"
    out = {"experiment": "e663_vix9d_vix6m_ratio",
           "window": [str(dd.iloc[0].date()), str(dd.iloc[-1].date())],
           "rows": n, "top": int(tt.sum()), "bot": int(bb.sum()),
           "f": round(f, 4), "se": round(se, 4), "mde": round(mde, 4),
           "delta": DELTA, "p_boot": round(p, 4),
           "ci95": [round(f + qlo, 4), round(f + qhi, 4)],
           "half": {"split": HALF, "f1": round(f1, 4), "f2": round(f2, 4)},
           "mean_y_top_bp": round(float(yy[tt].mean()), 4),
           "mean_y_bot_bp": round(float(yy[bb].mean()), 4),
           "mean_y_all_bp": round(float(yy.mean()), 4),
           "verdict": verdict, "feasible": bool(mde <= DELTA)}
    print(json.dumps(out, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
