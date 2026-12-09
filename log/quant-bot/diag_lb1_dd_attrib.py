#!/usr/bin/env python3
"""점검: LB1 낙폭 구간의 다리별 기여 분해 (실험 아님, log/quant-bot/)."""
from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "projects/quant/code"))

HI = "2026-11-30"
os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = HI

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402

LEV, VOL_TGT, VOL_CAP = 1.64, 0.08, 3.0
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
HV = (1, 3, 12)

A.COST_BPS = 0.0
cal = pd.DatetimeIndex(A.CAL)
cal = cal[cal <= pd.Timestamp(HI)]
tb = pd.Series(np.asarray(A.R_TB, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
r_spx = pd.Series(np.asarray(A.R_SPX, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
r_b10 = pd.Series(np.asarray(A.R_B10, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
spx_px = pd.Series(np.asarray(A.spxt_d, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).ffill()
b10_px = (1.0 + r_b10).cumprod()
tb_px = (1.0 + tb).cumprod()
gold_px = pd.Series(np.asarray(A.gold_d, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).ffill()
com_px = S.price("spgsci_yahoo_1d.csv").reindex(cal).ffill()
usd_px = S.price("dxy_yahoo_1d.csv").reindex(cal).ffill()

px = {"SPX": spx_px, "BOND": b10_px, "GOLD": gold_px, "COM": com_px, "USD": usd_px}
rd = {"SPX": r_spx, "BOND": r_b10, "GOLD": gold_px.pct_change().fillna(0.0),
      "COM": com_px.pct_change().fillna(0.0), "USD": usd_px.pct_change().fillna(0.0)}
rmat = pd.DataFrame({a: rd[a].to_numpy(float) for a in ASSETS_T}, index=cal)


def at(p: pd.Series, dates) -> np.ndarray:
    idx = p.index.to_numpy()
    pos = np.searchsorted(idx, pd.DatetimeIndex(dates).to_numpy(), side="right") - 1
    out = np.full(len(pos), np.nan)
    ok = pos >= 0
    out[ok] = p.to_numpy(float)[pos[ok]]
    return out


def sim(assets, tgt, spread):
    idx = assets.index
    Tg = tgt.reindex(columns=assets.columns).fillna(0.0)
    pos = idx.get_indexer(pd.DatetimeIndex(Tg.index))
    exe = {int(p): r for p, r in zip(pos, Tg.to_numpy(float))}
    M = assets.to_numpy(float)
    n, m = M.shape
    h = np.zeros(m)
    out = np.zeros(n)
    tbr = tb.reindex(idx).fillna(0.0).to_numpy(float)
    for t in range(n):
        cash = 1.0 - h.sum()
        R = float(h @ M[t]) + cash * (tbr[t] + (spread / 252.0 if cash < 0 else 0.0))
        if 1.0 + R > 0:
            h = h * (1.0 + M[t]) / (1.0 + R)
        if t in exe:
            h = exe[t].copy()
        out[t] = R
    return pd.Series(out, index=idx)


me = pd.DatetimeIndex(A.ME)
Dm = me[me <= cal[-1]]
m, _ = A.monthly_view(0)
c0t = A.c0_targets(m).dropna(subset=["S", "B"])
wC = pd.DataFrame({"SPX": c0t["S"].to_numpy(float), "B10": c0t["B"].to_numpy(float)},
                  index=pd.DatetimeIndex(c0t["D"]))
wC = wC[~wC.index.duplicated(keep="last")]
rC = sim(rmat[["SPX", "BOND"]], wC.rename(columns={"B10": "BOND"}), A.TB)

tbx_m = at(tb_px, Dm)
p1 = pd.DataFrame(index=Dm)
for a in ASSETS_T:
    x = at(px[a], Dm) / at(px[a], Dm - pd.DateOffset(months=1)) - 1.0
    if a in EXC:
        x = x - (tbx_m / at(tb_px, Dm - pd.DateOffset(months=1)) - 1.0)
    p1[a] = x
inv_m = (1.0 / p1.rolling(12, min_periods=12).std()).replace([np.inf, -np.inf], np.nan)


def sign_score(D, hs):
    tbx = at(tb_px, D)
    f = pd.DataFrame(0.0, index=D, columns=list(ASSETS_T))
    cc = pd.DataFrame(0, index=D, columns=list(ASSETS_T))
    for hh in hs:
        base_d = D - pd.DateOffset(months=hh)
        for a in ASSETS_T:
            r_h = at(px[a], D) / at(px[a], base_d) - 1.0
            if a in EXC:
                r_h = r_h - (tbx / at(tb_px, base_d) - 1.0)
            fin = np.isfinite(r_h)
            f[a] += np.where(r_h > 0, 1.0, 0.0) * fin
            cc[a] += fin.astype(int)
    return (f / cc.replace(0, np.nan)).fillna(0.0)


def weights_T(D):
    f = sign_score(D, HV)
    inv = pd.DataFrame({a: at(inv_m[a].dropna(), D) for a in ASSETS_T}, index=D)
    return (f * inv.div(inv.sum(axis=1), axis=0)).fillna(0.0)


wT_m = weights_T(Dm)
rT_m = sim(rmat, wT_m, 0.0)
segn = np.searchsorted(Dm.to_numpy(), cal.to_numpy(), side="right") - 1
keepd = cal[(segn >= 0) & (cal <= Dm[-1])]
sg = pd.Series(segn, index=cal).reindex(keepd)
per_r = (1.0 + rT_m.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
per_tb = (1.0 + tb.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
idxs = Dm[[i for i in per_r.index if i < len(Dm)]]
tex = pd.Series(per_r.reindex(range(len(idxs))).to_numpy(float) - per_tb.reindex(range(len(idxs))).to_numpy(float),
                index=idxs)
sig = tex.rolling(36, min_periods=24).std() * np.sqrt(12.0)
Kv = (VOL_TGT / sig).clip(upper=VOL_CAP).shift(1).fillna(1.0)
k_d = pd.Series(at(Kv, cal), index=cal).ffill().fillna(1.0)
rT2 = tb + k_d * (rT_m.reindex(cal).fillna(0.0) - tb)
mix = 0.5 * rC + 0.5 * rT2
fund = tb + 0.02 / 252.0
r_lb1 = LEV * mix - (LEV - 1.0) * fund

# 다리별 기여 (일별, 배율 적용 후)
wT_d = pd.DataFrame({a: at(wT_m[a], cal) for a in ASSETS_T}, index=cal).fillna(0.0)
k = k_d
contrib = pd.DataFrame(index=cal)
contrib["C0_SPX"] = 0.5 * LEV * at((wC["SPX"] * 1.0), cal) * rmat["SPX"] * 0 + np.nan
wC_d = pd.DataFrame({"SPX": at(wC["SPX"], cal), "BOND": at(wC["B10"], cal)}, index=cal).fillna(0.0)
contrib = pd.DataFrame({
    "C0_SPX": 0.5 * LEV * wC_d["SPX"] * rmat["SPX"],
    "C0_BOND": 0.5 * LEV * wC_d["BOND"] * rmat["BOND"],
}, index=cal)
for a in ASSETS_T:
    contrib[f"T_{a}"] = 0.5 * LEV * k * wT_d[a] * (rmat[a] - tb)
contrib["CASH_FUND"] = 0.5 * LEV * (1.0 - wC_d["SPX"] - wC_d["BOND"] + k * (1.0 - wT_d.sum(axis=1))) * tb - (LEV - 1.0) * fund

eq = (1.0 + r_lb1).cumprod()
dd = eq / eq.cummax() - 1.0

# 낙폭 상위 5개 구간
peaks = []
i = 0
arr = dd.to_numpy()
n = len(arr)
while i < n:
    if arr[i] == 0:
        j = i + 1
        while j < n and arr[j] < 0:
            j += 1
        if j < n and j > i + 1:
            seg = dd.iloc[i:j]
            trough = seg.idxmin()
            peaks.append((eq.index[i], trough, float(seg.min()), float((eq.loc[trough] / eq.iloc[i] - 1) * 100)))
        i = j
    else:
        i += 1
peaks.sort(key=lambda x: x[2])
print("== LB1 상위 낙폭 5개 (peak | trough | 깊이% | 구간수익%) ==")
for p in peaks[:5]:
    print(p[0].date(), p[1].date(), f"{p[2]*100:.2f}", f"{p[3]:.2f}")

print("\n== 2015 구간 기여 (2015-04-30~2015-08-25, %) ==")
seg = contrib.loc["2015-04-30":"2015-08-25"]
print((seg.sum() * 100).round(2).to_string())
print("합계", round(float(seg.sum().sum()) * 100, 2))

print("\n== 2015-08 단일일 상위 (LB1 일수익 %) ==")
print((r_lb1.loc["2015-08-15":"2015-08-31"] * 100).round(2).to_string())

print("\n== 연도별 T다리 자산 기여 (%) ==")
yr = contrib.loc["1990":]
g = yr.groupby(yr.index.year).sum() * 100
print(g.round(2).tail(40).to_string())

print("\n== 전체 기간 자산 기여 및 T 다리 평균 비중 ==")
print((contrib.sum() * 100).round(2).to_string())
print(wT_d.loc["2004":].mean().round(3).to_string())

print("\n== k 분포 ==")
print(k.loc["2004":].describe().round(3).to_string())
print("연도별 k 평균")
print(k.groupby(k.index.year).mean().round(2).tail(25).to_string())
