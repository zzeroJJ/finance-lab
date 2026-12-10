"""e517 보조 계산 — 지속성(rho1·HAC), S&P 참고선, 판정 밖 분해."""
import json
import numpy as np
import pandas as pd
from pathlib import Path
import driver as DV

ROOT = DV.ROOT
out = {}

panel, info = DV.build_panel()
keep = [s["sym"] for s in info if s["eve"] >= DV.MIN_EVE and s["rows"] >= DV.MIN_ROWS]
df = panel[panel["sym"].isin(keep)].reset_index(drop=True).copy()

# rho1 (시장 안에서), HAC/iid SE 비
rhos = []
for sym, g in df.groupby("sym", sort=False):
    y = g["y"].values
    rhos.append(np.corrcoef(y[:-1], y[1:])[0, 1])
out["rho1_per_market"] = {s: round(float(r), 4) for s, r in zip(sorted(df["sym"].unique()), rhos)}
out["rho1_mean"] = round(float(np.mean(rhos)), 4)

d = df.sort_values(["sym", "date"]).reset_index(drop=True)
y = d["y"].values
m = d["mask"].values.astype(float)
X = pd.get_dummies(d["sym"]).values.astype(float)
A = np.column_stack([m, X])
beta, *_ = np.linalg.lstsq(A, y, rcond=None)
res = y - A @ beta
XtXi = np.linalg.pinv(A.T @ A)
n, k = A.shape
se_homo = float(np.sqrt(XtXi[0, 0] * (res @ res) / (n - k)))
S = res[:, None] * A
G0 = S.T @ S
se_hc0 = float(np.sqrt(XtXi[0, 0] ** 2 * G0[0, 0]))
L = 21
G = G0.copy()
for l in range(1, L + 1):
    w = 1.0 - l / (L + 1.0)
    C = (S[l:].T @ S[:-l])
    G += w * (C + C.T)
se_hac = float(np.sqrt(max(XtXi[0, 0] ** 2 * G[0, 0], 0.0)))
out["HAC"] = dict(se_homo=round(se_homo, 4), se_hc0=round(se_hc0, 4), se_hac=round(se_hac, 4),
                  ratio_hac_over_hc0=round(se_hac / se_hc0, 4), L=L)

# S&P500 가격 사고보유 (같은 창)
sp = pd.read_csv(ROOT / "data" / "raw" / "global_index_bundle_20261022" / "gspc.csv", parse_dates=["Date"])
sp = sp[(sp["Date"] >= DV.START) & (sp["Date"] <= DV.END)].sort_values("Date")
c = sp["Close"].values.astype(float)
dd = sp["Date"].values
yrs = (dd[-1] - dd[0]) / np.timedelta64(1, "D") / 365.25
cagr = (c[-1] / c[0]) ** (1 / yrs) - 1
peak = np.maximum.accumulate(c)
mdd = float((c / peak - 1).min())
out["sp_ref"] = dict(start=str(dd[0])[:10], end=str(dd[-1])[:10], cagr=round(100 * cagr, 4),
                     multiple=round(float(c[-1] / c[0]), 4), mdd=round(100 * mdd, 4))

# 판정 밖: 연말연시(12/20~1/3) 마스크 제외, 단일 휴장만, 시장 수 가중치 없이
mon = pd.to_datetime(d["date"]).dt.month.values
day = pd.to_datetime(d["date"]).dt.day.values
yearend = ((mon == 12) & (day >= 20)) | ((mon == 1) & (day <= 3))
d2 = d[~yearend]
f2, _ = DV.main_f(d2)
out["no_yearend"] = dict(f=round(f2, 4), rows=len(d2), eve=int(d2["mask"].sum()))
d3 = d[~d["mask"] | (pd.to_datetime(d["date"]).dt.month.isin([1, 4, 5, 8, 11, 12]))]
out["mask_months"] = {int(k): int(v) for k, v in d[d["mask"]].pipe(lambda x: pd.to_datetime(x["date"]).dt.month.value_counts()).sort_index().items()}
# 크리스마스·연초 제외 뒤 유럽/아시아 분해
for tag, ss in [("europe_noYE", DV.EUROPE), ("asia_noYE", DV.ASIA)]:
    sub = d2[d2["sym"].isin(ss)]
    out[tag] = round(DV.main_f(sub)[0], 4)

print(json.dumps(out, ensure_ascii=False, indent=1))
json.dump(out, open("extra.json", "w"), ensure_ascii=False, indent=1)
