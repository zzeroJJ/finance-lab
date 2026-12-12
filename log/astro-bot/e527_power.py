"""e527 검정력 점검 — 흑점 사이클과 S&P500. 점값은 출력하지 않는다(SD·SE·MDE·사이클 수만).

세 단위로 잰다.
(a) 일별: f = mean(일수익 | 고활동월) − mean(일수익 | 저활동월), 5년 블록 부트
(b) 연별: f = mean(연수익 | 고활동년) − mean(연수익 | 저활동년), 11년 블록 부트
(c) 사이클별: 사이클 9개의 상승/하강 반기 평균 차, n=9 그대로
"""
import numpy as np
import pandas as pd

ROOT = "/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab"
SILSO = ROOT + "/data/raw/silso_sunspot_monthly_20261212/snmtot.csv"
SP = ROOT + "/data/raw/sp500_yahoo_1d_20261022.csv"

sn = pd.read_csv(SILSO, sep=";", header=None, names=["y", "m", "frac", "sn", "sd", "nobs", "prov"])
sn["date"] = pd.to_datetime(dict(year=sn.y, month=sn.m, day=1))
sn = sn.sort_values("date")
# 13개월 중심 이동평균(SILSO 관례), 끝은 줄어든 창으로
sn["sm"] = sn.sn.rolling(13, center=True, min_periods=7).mean()

sp = pd.read_csv(SP, parse_dates=["Date"]).dropna().sort_values("Date")
sp = sp[(sp.Date >= "1928-01-03")]
sp["m"] = sp.Date.values.astype("datetime64[M]").astype("datetime64[ns]")
sp["y"] = sp.Date.dt.year

# 고활동 = 13개월 평균이 그 시기(±11년) 중앙값보다 위
sn["hi"] = np.nan
for i in range(len(sn)):
    lo, hi_ = max(0, i - 66), min(len(sn), i + 67)
    sn.loc[sn.index[i], "hi"] = float(sn.sm.iloc[i] > np.nanmedian(sn.sm.iloc[lo:hi_]))
hi_by_month = dict(zip(sn.date, sn.hi))
sp["hi"] = sp["m"].map(hi_by_month)
sp = sp.dropna(subset=["hi"])
y = 1e4 * np.diff(np.log(sp.Close.values))
d = sp.Date.values[1:]
hi = sp["hi"].values[1:].astype(bool)


def f_stat(y, m):
    a, b = y[m], y[~m]
    return a.mean() - b.mean(), np.sqrt(np.var(a, ddof=1) / len(a) + np.var(b, ddof=1) / len(b))


def blk(y, m, block, B=400, seed=527001):
    n = len(y)
    nb = int(np.ceil(n / block))
    rng = np.random.default_rng(seed)
    v = []
    for _ in range(B):
        st = rng.integers(0, nb, size=nb)
        idx = np.concatenate([np.arange(s * block, min(s * block + block, n)) for s in st])
        a, _ = f_stat(y[idx], m[idx])
        if np.isfinite(a):
            v.append(a)
    return np.array(v)


f_d, se_iid = f_stat(y, hi)
se5 = float(np.std(blk(y, hi, 1260), ddof=1))
print("(a) 일별  n=%d  hi=%d  SE_iid=%.3f  SE_5년블록=%.3f  MDE(2.8)=%.2f bp/일"
      % (len(y), int(hi.sum()), se_iid, se5, 2.8 * se5))

# (b) 연별
ann = sp.groupby("y").agg(ret=("Close", lambda s: 1e4 * np.log(s.iloc[-1] / s.iloc[0])),
                          hi=("hi", "mean"))
ann = ann[ann.index < 2026]
yy = ann.ret.values
hh = (ann.hi.values > 0.5)
f_a, se_a = f_stat(yy, hh)
rng = np.random.default_rng(527002)
v = []
nb = int(np.ceil(len(yy) / 11))
for _ in range(2000):
    st = rng.integers(0, nb, size=nb)
    idx = np.concatenate([np.arange(s * 11, min(s * 11 + 11, len(yy))) for s in st])
    a, _ = f_stat(yy[idx], hh[idx])
    if np.isfinite(a):
        v.append(a)
se11 = float(np.std(v, ddof=1))
print("(b) 연별  n=%d  hi=%d  SE_iid=%.1f  SE_11년블록=%.1f  MDE(2.8)=%.1f bp/년 (=%.2f%%p/년)"
      % (len(yy), int(hh.sum()), se_a, se11, 2.8 * se11, 2.8 * se11 / 100))

# (c) 사이클 수
sm = sn.set_index("date").sm.dropna()
peaks = []
for i in range(2, len(sm) - 2):
    if sm.iloc[i] == max(sm.iloc[i - 2:i + 3]) and sm.iloc[i] > 40:
        peaks.append(sm.index[i])
peaks = [p for i, p in enumerate(peaks) if i == 0 or (p - peaks[i - 1]).days > 2000]
peaks_in = [p for p in peaks if p.year >= 1928]
print("(c) 극대 %d개(전체 %d개), 1928년 이후 %d개" % (len(peaks), len(peaks), len(peaks_in)))
print("    극대 연도:", [p.year for p in peaks_in])
