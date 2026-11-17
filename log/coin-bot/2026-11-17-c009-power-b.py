"""C009 사전 점검 2 — 지속 신호의 SE를 블록 부트스트랩으로 다시 잰다.

f의 1차 자기상관이 0.96이라 HAC(L=30)이 SE를 과소평가할 수 있다. 블록 길이를 키워 재 본다.
"""
import numpy as np
import pandas as pd
import importlib.util

spec = importlib.util.spec_from_file_location("pw", "/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/tmp/power_c009.py")

import re
RAW = "data/raw"
START = pd.Timestamp("2021-08-02")
MIN_NAMES, TOP, MIN_AGE = 120, 100, 60
EXCL_RE = re.compile(
    r"^(USDC|BUSD|TUSD|FDUSD|USDP|DAI|EUR|GBP|AEUR|BTCDOM|DEFI|FOOTBALL|BLUEBIRD"
    r"|USDE|RLUSD|PAXG|XAUT)USDT$"
)
P = pd.read_pickle(f"{RAW}/um/panels.pkl")
common = set(P["close"].columns) & set(P["qv"].columns) & set(P["fund"].columns)
cols = [c for c in P["close"].columns
        if c in common and not EXCL_RE.match(c) and "_" not in c and "SETTLED" not in c]
C, QV = P["close"][cols], P["qv"][cols]
age = C.notna().cumsum()
qv30 = QV.rolling(30, min_periods=20).mean()


def month_ends(idx):
    s = pd.Series(idx, index=idx)
    return [pd.Timestamp(x) for x in s.groupby([idx.year, idx.month]).max().values]


uni = {}
for me in month_ends(C.index):
    ok = (age.loc[me] >= MIN_AGE) & C.loc[me].notna() & qv30.loc[me].notna()
    cand = qv30.loc[me][ok].dropna()
    if len(cand) >= MIN_NAMES:
        uni[me] = list(cand.nlargest(TOP).index)

btc = pd.read_csv(f"{RAW}/btcusdt_binance_1d.csv", parse_dates=["date"]).set_index("date").sort_index()
r_btc = np.log(btc["close"]).diff()


def breadth(ma):
    above = (C > C.rolling(ma, min_periods=ma).mean()).astype(float).where(C.notna())
    out = pd.Series(index=C.index, dtype=float)
    for me in sorted(uni):
        names = [n for n in uni[me] if n in above.columns]
        out.loc[me:] = above[names].loc[me:].mean(axis=1)
    return out


def ols(y, x):
    X = np.column_stack([np.ones(len(x)), x])
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    return b[1]


for ma in (50, 100):
    f = (2 * breadth(ma).dropna() - 1).loc[START:].shift(1)
    df = pd.concat({"y": r_btc, "f": f}, axis=1).dropna()
    y, x = df["y"].to_numpy(), df["f"].to_numpy()
    n = len(y)
    obs = ols(y, x)
    rng = np.random.default_rng(20261117)
    for block in (30, 63, 126, 252):
        bs = []
        for _ in range(2000):
            idx = []
            while len(idx) < n:
                s = rng.integers(0, n - block + 1)
                idx.extend(range(s, s + block))
            idx = np.array(idx[:n])
            bs.append(ols(y[idx], x[idx]))
        bs = np.array(bs)
        se = bs.std(ddof=1)
        print(f"MA{ma} block={block:3d}: β={obs*1e4:+.2f}bp SE={se*1e4:6.2f}bp "
              f"MDE(80%)={(1.96+0.84)*se*1e4:6.2f}bp  t={obs/se:+.2f}")
