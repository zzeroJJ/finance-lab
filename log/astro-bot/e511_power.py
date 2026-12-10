"""e511 검정력 점검 — 휴장 뒤 둘째 거래일 대조의 SE·MDE만 출력한다.

점값(f)은 출력하지 않는다. 마스크 정의와 표본 크기·SD·SE·MDE만 본 뒤 δ*를 잠근다.
"""
import sys
import numpy as np
import pandas as pd
from pathlib import Path

ROOT = Path("/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab")
RAW = ROOT / "data/raw/global_index_bundle_20261022"
SYMS = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse", "hsi",
        "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]
START, END = "1980-01-02", "2026-10-22"
GAP_LO, GAP_HI = 4, 10
BLOCK, B = 21, 4000


def load_index(sym):
    df = pd.read_csv(RAW / f"{sym}.csv", parse_dates=["Date"])[["Date", "Close"]]
    df = df.dropna().sort_values("Date").drop_duplicates("Date")
    df = df[(df["Date"] >= START) & (df["Date"] <= END)]
    d = df["Date"].values.astype("datetime64[D]")
    c = df["Close"].values.astype(float)
    n = len(d)
    gap = np.full(n, 9999, dtype=int)
    gap[:-1] = np.diff(d).astype(int)
    r = np.full(n, np.nan)
    ok = np.zeros(n, bool)
    step = gap[:-1]
    ok[1:] = step <= GAP_HI
    r[1:] = 1e4 * np.log(c[1:] / c[:-1])
    r[1:][step > GAP_HI] = np.nan
    clos = np.zeros(n, bool)          # clos[t] = t 다음 폐장
    clos[:-1] = ((gap[:-1] >= GAP_LO) & (gap[:-1] <= GAP_HI)) | (gap[:-1] == 2)
    d1 = np.zeros(n, bool)            # 휴장 직후 첫 거래일
    d1[1:] = clos[:-1]
    d2 = np.zeros(n, bool)            # 휴장 직후 둘째 거래일
    d2[2:] = clos[:-2]
    d2 &= ~d1
    return d, r, ok, d1, d2, clos


rows = []
info = []
for sym in SYMS:
    d, r, ok, d1, d2, clos = load_index(sym)
    yrs = (d[-1] - d[0]).astype(int) / 365.25
    m = ok & ~np.isnan(r)
    rows.append(pd.DataFrame(dict(date=d[m], sym=sym, r=r[m], d1=d1[m], d2=d2[m])))
    info.append((sym, int(m.sum()), int((d2 & m).sum()), round(float(clos.sum() / yrs), 2)))
df = pd.concat(rows, ignore_index=True)

# 지수별 기준선(마스크 아님) 평균을 빼고 대조 계열 구성
parts = []
for sym, g in df.groupby("sym", sort=False):
    base = g.loc[~(g["d1"] | g["d2"]), "r"]
    parts.append(g.assign(dev=g["r"] - base.mean(), bsd=base.std(ddof=1), bn=len(base)))
z = pd.concat(parts, ignore_index=True)
sel = z["d2"]

print("sym  n  n_d2  closures/yr")
for t in info:
    print("%-6s %6d %6d %6.2f" % t)
print("total rows %d, d2 rows %d, d2 share %.4f" % (len(z), int(sel.sum()), sel.mean()))

S = z.loc[sel, "dev"].values
w = z.loc[sel, "sym"].values
nm = pd.Series(w).value_counts()
vn = z.loc[sel].groupby("sym")["dev"].var(ddof=1)
tot = nm.sum()
wgt = (nm / tot) ** 2
iid_var = float((wgt * (vn / nm + z.groupby("sym")["bsd"].first() ** 2
                       / z.groupby("sym")["bn"].first())).sum())
print("iid SE %.4f, iid MDE %.4f" % (np.sqrt(iid_var), 2.8 * np.sqrt(iid_var)))

# 날짜 블록 부트스트랩 SE (f 값은 출력하지 않음)
dates = np.sort(z["date"].unique())
pos = np.searchsorted(dates, z["date"].values)
D_ = len(dates)
Ssum = np.bincount(pos[sel.values], weights=z["dev"].values[sel.values], minlength=D_)
Ncnt = np.bincount(pos[sel.values], minlength=D_).astype(float)
S2 = np.concatenate([Ssum, Ssum])
N2 = np.concatenate([Ncnt, Ncnt])
CS = np.concatenate([[0.0], np.cumsum(S2)])
CN = np.concatenate([[0.0], np.cumsum(N2)])
rng = np.random.default_rng(511001)
nb = int(np.ceil(D_ / BLOCK))
st = np.arange(BLOCK)
fs = np.empty(B)
done = 0
chunk = 250
while done < B:
    c = min(chunk, B - done)
    starts = rng.integers(0, D_, size=(c, nb))
    idx = (starts[:, :, None] + st[None, None, :]).reshape(c, -1)
    fs[done:done + c] = (CS[idx + BLOCK] - CS[idx]).sum(1) / (CN[idx + BLOCK] - CN[idx]).sum(1)
    done += c
se_b = float(np.std(fs, ddof=1))
print("boot SE %.4f, boot MDE %.4f" % (se_b, 2.8 * se_b))
print("n_dates %d" % D_)
