"""C009 사전 검정력 점검 — 브레드스(상위 100 중 MA 위 비율) 타이밍.

실행 전에만 쓰는 계산. 시행(trial)이 아니다. 여기서 나온 SE·MDE로 δ*와 N을 잠근다.
"""
import re
import numpy as np
import pandas as pd

RAW = "data/raw"
ANN = 365.0
START = pd.Timestamp("2021-08-02")
MIN_NAMES = 120
TOP = 100
MIN_AGE = 60

EXCL_RE = re.compile(
    r"^(USDC|BUSD|TUSD|FDUSD|USDP|DAI|EUR|GBP|AEUR|BTCDOM|DEFI|FOOTBALL|BLUEBIRD"
    r"|USDE|RLUSD|PAXG|XAUT)USDT$"
)

P = pd.read_pickle(f"{RAW}/um/panels.pkl")
common = set(P["close"].columns) & set(P["qv"].columns) & set(P["fund"].columns)
cols = [c for c in P["close"].columns
        if c in common and not EXCL_RE.match(c) and "_" not in c and "SETTLED" not in c]
C = P["close"][cols]
QV = P["qv"][cols]
print("패널", C.shape, C.index.min().date(), C.index.max().date())


def month_ends(idx):
    s = pd.Series(idx, index=idx)
    return [pd.Timestamp(x) for x in s.groupby([idx.year, idx.month]).max().values]


age = C.notna().cumsum()
qv30 = QV.rolling(30, min_periods=20).mean()
uni = {}
for me in month_ends(C.index):
    ok = (age.loc[me] >= MIN_AGE) & C.loc[me].notna() & qv30.loc[me].notna()
    cand = qv30.loc[me][ok].dropna()
    if len(cand) < MIN_NAMES:
        continue
    uni[me] = list(cand.nlargest(TOP).index)
print("유니버스 월", len(uni), min(uni).date(), max(uni).date(),
      "평균 종목", np.mean([len(v) for v in uni.values()]))

# BTC
btc = pd.read_csv(f"{RAW}/btcusdt_binance_1d.csv", parse_dates=["date"]).set_index("date").sort_index()
r_btc = np.log(btc["close"]).diff()


def breadth(ma):
    above = (C > C.rolling(ma, min_periods=ma).mean()).astype(float)
    above = above.where(C.notna())
    out = pd.Series(index=C.index, dtype=float)
    for me in sorted(uni):
        names = [n for n in uni[me] if n in above.columns]
        blk = above[names]
        out.loc[me:] = blk.loc[me:].mean(axis=1, skipna=True)
    return out


def hac_se(y, x, L):
    X = np.column_stack([np.ones(len(x)), x])
    XtX_inv = np.linalg.inv(X.T @ X)
    b = XtX_inv @ (X.T @ y)
    e = y - X @ b
    u = X * e[:, None]
    S = u.T @ u
    for l in range(1, L + 1):
        w = 1 - l / (L + 1)
        G = u[l:].T @ u[:-l]
        S += w * (G + G.T)
    V = XtX_inv @ S @ XtX_inv * len(y) / (len(y) - 2)
    return b, np.sqrt(np.diag(V))


rows = []
for ma in (50, 100, 200):
    b = breadth(ma).dropna()
    f = (2 * b - 1).loc[START:]
    f_lag = f.shift(1)
    df = pd.concat({"y": r_btc, "f": f_lag}, axis=1).dropna()
    n = len(df)
    yb, se = hac_se(df["y"].to_numpy(), df["f"].to_numpy(), 30)
    beta = yb[1]
    se_b = se[1]
    mde = (1.96 + 0.84) * se_b
    rows.append(dict(ma=ma, n=n, days_bp=beta * 1e4, se_bp=se_b * 1e4, mde_bp=mde * 1e4,
                     sr=(beta / se_b) * 0 + 0, f_sd=float(df["f"].std()),
                     f_ac1=float(f.autocorr(1))))
    print(f"MA{ma}: n={n} β={beta*1e4:+.2f}bp SE={se_b*1e4:.2f}bp MDE={mde*1e4:.2f}bp "
          f"f_sd={df['f'].std():.3f} ac1={f.autocorr(1):.3f}")

# 브레드스가 기존 가격추세 신호와 얼마나 다른가 (신호원 중복 점검, 시행 아님)
b50 = (2 * breadth(50) - 1).dropna()
d = pd.read_pickle(f"{RAW}/um/panels.pkl")["close"].get("BTCUSDT")
if d is None:
    d = btc["close"]
sma = [d.rolling(k).mean() for k in (130, 150, 170)]
trend = sum((d > s).astype(float) for s in sma) / 3
r5 = (np.log(d) - np.log(d.shift(5))) / (np.log(d).diff().rolling(60).std() * np.sqrt(5))
both = pd.concat({"breadth": b50, "trend": trend, "mom5": -r5}, axis=1).dropna()
both = both.loc[START:]
print("\n신호 상관 (2021-08-02 이후 %d일)" % len(both))
print(both.corr().round(3).to_string())

# 연도별 브레드스 분포 (자료 성질)
print("\n연도별 평균 f(=2b-1)")
print(b50.loc[START:].groupby(b50.loc[START:].index.year).mean().round(3).to_string())
