"""e540 검정력 점검 — SD·SE·MDE·행 수·사건 수만 출력한다(주 통계량 점값 없음).

대폭락 다음 날 반등(U18)을 비미국 15지수 패널 1980-01-02~2026-10-22 에서 잰다.
사건: 그 시장의 전 거래일 수익률 r <= -5.00 (%), 결과: 다음 관측일 수익률(bp).
"""
import numpy as np
import pandas as pd
from pathlib import Path

RAW = Path("/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab/data/raw/e307_idx15_20261113")
SYMS = ["aex", "axjo", "bsesn", "bvsp", "fchi", "ftse", "gdaxi", "gsptse",
        "hsi", "ibex", "ks11", "n225", "ssmi", "sti", "twii"]
START, END = "1980-01-02", "2026-10-22"
GAP = 10
THR = -5.00
MIN_ROWS = 2000


def series(sym):
    df = pd.read_csv(RAW / f"{sym}.csv", parse_dates=["Date"])[["Date", "Close"]]
    df = df.dropna(subset=["Date"]).sort_values("Date").drop_duplicates("Date")
    df = df[(df["Date"] >= START) & (df["Date"] <= END)]
    d = df["Date"].values.astype("datetime64[D]")
    c = df["Close"].values.astype(float)
    n = len(d)
    gap = np.full(n, 9999, int)
    gap[:-1] = np.diff(d).astype(int)
    r = np.full(n, np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        r[1:] = 100.0 * np.log(c[1:] / c[:-1])
    r[gap > GAP] = np.nan
    return d, r


rows = []
for s in SYMS:
    d, r = series(s)
    prev = np.r_[np.nan, r[:-1]]
    ok = ~np.isnan(r) & ~np.isnan(prev)
    mask = ok & (prev <= THR)
    y = 100.0 * r          # % -> bp
    y = np.where(ok, y, np.nan)
    n_ok = int(ok.sum())
    rows.append(dict(sym=s, rows=n_ok, eve=int(mask.sum()),
                     sh=float(np.mean(mask[ok])), sd=float(np.nanstd(y[ok], ddof=1))))
    if n_ok >= MIN_ROWS:
        pass
info = pd.DataFrame(rows)
print(info.to_string(index=False))
tot = int(info["rows"].sum())
tot_e = int(info["eve"].sum())
print("총 행", tot, "사건", tot_e, "비율 %.4f%%" % (100.0 * tot_e / tot))
# 시장 고정효과 공분산 근사: 각 시장 평균의 분산 합을 가중치로 축약
w = []
for _, r in info.iterrows():
    p = r["eve"] / r["rows"]
    w.append(r["rows"] * p * (1 - p))
w = np.array(w)
vv = np.array([(r["sd"] ** 2) * (1 / (r["eve"] * (1 - r["sh"]) ** 2) + r["sh"] / (r["rows"] * (1 - r["sh"]) ** 2)) for _, r in info.iterrows()])
se = float(np.sqrt(np.sum(w ** 2 * vv)) / np.sum(w))
print("SE_iid 근사 %.4f bp  MDE80 %.4f bp (2.8x)" % (se, 2.8 * se))
print("시장별 SD 최소 %.2f 최대 %.2f" % (info["sd"].min(), info["sd"].max()))
