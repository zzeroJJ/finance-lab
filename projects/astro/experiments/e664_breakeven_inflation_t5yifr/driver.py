"""e664 — 새 자료 기대인플레이션(T5YIFR): 5년 선도 기대인플레이션이 하루 사이 많이 오른 날 다음 21거래일 S&P 500 총수익이 많이 내린 날보다 낮은가.

자료: t5yifr_fred_1d(2003-01-02~2026-12-21, FRED), sp500_tr_yahoo_1d(총수익 adjclose), sp500_yahoo_1d(가격지수 기준선).
x_t = 100*(T5YIFR_t - T5YIFR_prev) bp (직전 관측 대비, 거래일 간격 7일 초과 행 제외).
y_t = 1e4*ln(TR_{t+22}/TR_{t+1})/21 bp/일 (t 종가 뒤 발표 자료이므로 t+1 종가 진입, t+22 종가 청산).
문턱: 해마다 그 해 이전 x의 20·80 백분위(확장), 이전 관측 50개 미만인 해는 제외.
f = mean(y | x 상위 20%) - mean(y | x 하위 20%) bp/일. 음수 = 기대인플레이션 상승일 뒤 수익 낮음.
BLOCK=63, B=2000, seed=664001.

사용: /home/rakazo/venv/bin/python driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수만 출력하고 f 점값은 안 본다.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
BE = ROOT / "data/raw/t5yifr_fred_1d.csv"
TR = ROOT / "data/raw/sp500_tr_yahoo_1d.csv"
PX = ROOT / "data/raw/sp500_yahoo_1d.csv"

DELTA = 4.00
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 664001
HALF = "2015-01-02"
H = 21
ENTRY = 1  # 진입 오프셋(거래일)


def load():
    be = pd.read_csv(BE, parse_dates=["date"]).dropna()
    be = be.rename(columns={"value": "be"}).sort_values("date").drop_duplicates("date")
    tr = pd.read_csv(TR, parse_dates=["date"])[["date", "adjclose"]].dropna()
    tr = tr.sort_values("date").drop_duplicates("date").reset_index(drop=True)
    df = tr.merge(be, on="date", how="inner").sort_values("date").reset_index(drop=True)
    gap = df["date"].diff().dt.days
    df = df[(gap <= 7) | gap.isna()].reset_index(drop=True)
    df["x"] = 100.0 * df["be"].diff()
    df = df.dropna(subset=["x"]).reset_index(drop=True)
    logc = np.log(df["adjclose"].to_numpy(float))
    n = len(df)
    y = np.full(n, np.nan)
    if n > ENTRY + H:
        y[: n - ENTRY - H] = 1e4 * (logc[ENTRY + H:] - logc[ENTRY: n - H]) / H
    return df, df["x"].to_numpy(float), y


def classify(x, dates):
    top = np.zeros(len(x), dtype=bool)
    bot = np.zeros(len(x), dtype=bool)
    yr = dates.dt.year.to_numpy()
    for yy in np.unique(yr):
        prev = x[yr < yy]
        if len(prev) < 50:
            continue
        q20, q80 = np.percentile(prev, [20, 80])
        m = yr == yy
        top[m & (x >= q80)] = True
        bot[m & (x <= q20)] = True
    return top, bot


def f_stat(y, top, bot):
    ok = ~np.isnan(y)
    if (ok & top).sum() == 0 or (ok & bot).sum() == 0:
        return np.nan
    return float(y[ok & top].mean() - y[ok & bot].mean())


def boot(y, top, bot, nb, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    ok = ~np.isnan(y)
    good = np.where(ok)[0]
    m = len(good)
    out = np.empty(nb)
    for b in range(nb):
        st = rng.integers(0, m, int(np.ceil(m / block)))
        ii = good[((st[:, None] + np.arange(block)[None, :]) % m).ravel()[:m]]
        t = top[ii]
        bt = bot[ii]
        out[b] = y[ii][t].mean() - y[ii][bt].mean() if t.any() and bt.any() else np.nan
    return out


def bh(mode, start, end):
    f = TR if mode == "tr" else PX
    d = pd.read_csv(f, parse_dates=["date"]).sort_values("date").drop_duplicates("date")
    col = "adjclose" if "adjclose" in d.columns else "close"
    d = d[(d["date"] >= start) & (d["date"] <= end)]
    c = d[col].to_numpy(float)
    m = c[-1] / c[0]
    yrs = len(c) / 252.0
    mdd = float((c / np.maximum.accumulate(c) - 1).min())
    return {"multiple": round(float(m), 4),
            "cagr_pct": round(float((m ** (1 / yrs) - 1) * 100), 4),
            "mdd_pct": round(float(mdd * 100), 4),
            "window": [str(d["date"].iloc[0].date()), str(d["date"].iloc[-1].date())]}


def main(mode="main"):
    df, x, y = load()
    dates = df["date"]
    top, bot = classify(x, dates)
    ok = ~np.isnan(y)
    n = int(ok.sum())
    if mode == "power":
        v = boot(y, top, bot, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        out = {"experiment": "e664_breakeven_inflation_t5yifr",
               "rows": n, "top": int((top & ok).sum()), "bot": int((bot & ok).sum()),
               "dates": [str(dates[ok].iloc[0].date()), str(dates[ok].iloc[-1].date())],
               "x_sd_bp": round(float(np.nanstd(x[ok], ddof=1)), 4),
               "se_400": round(se, 4), "mde": round(K_MDE * se, 4), "delta": DELTA,
               "feasible": bool(K_MDE * se <= DELTA)}
        print(json.dumps(out, indent=1))
        (D / "power_out.txt").write_text(json.dumps(out, indent=1))
        return

    f = f_stat(y, top, bot)
    if mode == "selftest":
        okm = ~np.isnan(y)
        direct = float(y[okm & top].mean() - y[okm & bot].mean())
        toy = np.where(top, 12.0, np.where(bot, 0.0, 5.0))
        toyf = f_stat(toy, top, bot)
        out = {"direct_f": round(f, 4), "match": bool(abs(f - direct) < 1e-12),
               "toy_f": round(toyf, 4), "toy_ok": bool(abs(toyf - 12.0) < 1e-12),
               "rows": n, "top": int((top & okm).sum()), "bot": int((bot & okm).sum()),
               "first": str(dates[okm].iloc[0].date()), "last": str(dates[okm].iloc[-1].date()),
               "x_range": [round(float(np.nanmin(x)), 2), round(float(np.nanmax(x)), 2)]}
        print(json.dumps(out, indent=1))
        (D / "selftest_out.txt").write_text(json.dumps(out, indent=1))
        return

    if mode == "sens":
        out = {}
        for blk, sd in ((21, SEED_B + 1), (126, SEED_B + 2), (252, SEED_B + 3), (63, SEED_B + 4)):
            v = boot(y, top, bot, 1000, sd, block=blk)
            out[f"block{blk}"] = {"se": round(float(np.nanstd(v, ddof=1)), 4),
                                  "p": round(float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1)), 4)}
        yr = dates[ok].dt.year.to_numpy()
        yy = y[ok]
        tt = top[ok]
        bb = bot[ok]
        for a, b in ((2003, 2009), (2010, 2014), (2015, 2019), (2020, 2026)):
            mm = (yr >= a) & (yr <= b)
            if (mm & tt).sum() and (mm & bb).sum():
                out[f"{a}_{b}"] = {"f": round(float(yy[mm & tt].mean() - yy[mm & bb].mean()), 4),
                                   "n": int(mm.sum())}
        out["bh_tr"] = bh("tr", dates[ok].iloc[0], dates[ok].iloc[-1])
        out["bh_px"] = bh("px", dates[ok].iloc[0], dates[ok].iloc[-1])
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return

    v = boot(y, top, bot, B, SEED_B)
    se = float(np.nanstd(v, ddof=1))
    mde = K_MDE * se
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    qlo, qhi = np.percentile(v - f, [2.5, 97.5])
    dd = dates[ok]
    m1 = np.asarray(dd < pd.Timestamp(HALF))
    m2 = ~m1
    yy = y[ok]
    tt = top[ok]
    bb = bot[ok]
    f1 = float(yy[m1 & tt].mean() - yy[m1 & bb].mean())
    f2 = float(yy[m2 & tt].mean() - yy[m2 & bb].mean())
    if mde > DELTA:
        verdict = "검정력 폐기 — 판정 없음(MDE > δ*)"
    elif f <= -DELTA and p < .05 and f1 < 0 and f2 < 0:
        verdict = "규칙 1 — 가설 방향(기대인플레이션 상승일 뒤 다음 21거래일 수익 낮음)"
    elif abs(f) < DELTA and mde <= DELTA:
        verdict = "규칙 2 — 차이 없음"
    elif f >= DELTA and p < .05 and f1 > 0 and f2 > 0:
        verdict = "규칙 3 — 반대 방향"
    else:
        verdict = "규칙 4 — 그 밖"
    out = {"experiment": "e664_breakeven_inflation_t5yifr",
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
