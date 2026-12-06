"""배치 2 자료 점검 (사전등록 전). 성과는 보지 않는다. 계열 존재·길이·발동일수만."""
import sys
import time
import numpy as np
import pandas as pd
from pathlib import Path

ENG = Path('/home/rakazo/tmp/cf_v8/coin-frontier')
RAW = ENG / 'cache' / 'raw'
COMP = ENG / 'cache' / 'computed'
SH = Path('/home/rakazo/shared/finance-lab-data/raw')
sys.path.insert(0, str(ENG))
import sleeve as SV  # noqa: E402
import config as C  # noqa: E402

ANN = 365.0
t0 = time.time()
c = pd.read_csv(RAW / 'spot_btcusdt_binance_1d.csv', parse_dates=['date'], index_col='date').close.astype(float).sort_index()
r13 = pd.read_csv(COMP / 'r0131_daily.csv', parse_dates=['date'], index_col='date').iloc[:, 0].astype(float)
idx = r13.loc['2020-01-01':].index
print('R0131', idx[0].date(), idx[-1].date(), len(idx))


def band(w, th=0.2):
    o = w.copy()
    cur = np.nan
    for i, v in enumerate(w.values):
        if np.isnan(v):
            o.iloc[i] = np.nan
            continue
        if np.isnan(cur) or abs(v - cur) >= th or (v == 0 and cur != 0):
            cur = v
        o.iloc[i] = cur
    return o


def w29(x):
    vol = {L: np.log(x).diff().rolling(L).std() * np.sqrt(ANN) for L in (20, 30, 60)}
    ens = sum((x > x.rolling(n).mean()).astype(float).where(x.rolling(n).mean().notna())
              for n in (130, 140, 150, 160, 170)) / 5.0
    raw = sum((tv / vol[L]).clip(upper=1.5) for L in (20, 30, 60) for tv in (.4, .5, .6)) / 9.0 * ens
    return band(raw)


print('\n[1] 엔진 슬리브 재계산 (sleeve.panels + sleeve.sleeve, 기본값)')
t1 = time.time()
P = SV.panels()
print('  panels', P['close'].shape, P['close'].index[0].date(), P['close'].index[-1].date(),
      f'{time.time() - t1:.0f}s')
sv, Wf, k = SV.sleeve(P, C.N_SLEEVE)
m = SV.diff_gate(c.index).astype(float)
held = (w29(c) * np.where(m > 0, 1.0, 0.5)).shift(1)
core = (held * c.pct_change()).rename('core')
reb = (0.8 * core.reindex(idx).fillna(0.0) + 0.2 * sv.reindex(idx).fillna(0.0))
eng = r13.reindex(idx)
d = (reb - eng).abs()
print('  재계산 대 공표 r0131: corr %.6f  최대차 %.2e  평균차 %.2e  일평균 %.4f%% 대 %.4f%%'
      % (np.corrcoef(reb.fillna(0), eng.fillna(0))[0, 1], d.max(), d.mean(),
         reb.mean() * 100, eng.mean() * 100))
implied = ((eng - 0.8 * core.reindex(idx).fillna(0.0)) / 0.2)
print('  슬리브 역산 대 재계산: corr %.6f  표준편차 %.4f%% 대 %.4f%%'
      % (np.corrcoef(implied.fillna(0), sv.reindex(idx).fillna(0))[0, 1],
         implied.std() * 100, sv.reindex(idx).std() * 100))
print('  Wf 열 %d, 주간 리밸런스 날 수 %d, k 평균 %.3f' % (Wf.shape[1], (Wf.diff().abs().sum(axis=1) > 1e-9).sum(), k.mean()))

print('\n[2] 자료 길이')
def gen(p, names=('observation_date', 'date', 'Date')):
    d = pd.read_csv(p)
    col = next((x for x in d.columns if x in names), d.columns[0])
    d[col] = pd.to_datetime(d[col])
    num = [x for x in d.columns if x != col and pd.api.types.is_numeric_dtype(d[x])]
    return d.set_index(col)[num[0]].astype(float).sort_index().dropna()
for nm, p in [('gold', SH / 'gold_gcf_yahoo_1d.csv'), ('dfii10', SH / 'dfii10_fred.csv'),
              ('dgs10', SH / 'DGS10.csv'), ('dtb3', RAW / 'cash_DTB3.csv')]:
    try:
        s = gen(p)
        print(f'  {nm}: {s.index[0].date()}~{s.index[-1].date()} n={len(s)}')
    except Exception as e:
        print(f'  {nm}: 실패 {type(e).__name__}: {e}')
ce = pd.read_csv(RAW / 'spot_ethusdt_binance_1d.csv', parse_dates=['date'], index_col='date').close.astype(float)
print(f'  eth: {ce.index[0].date()}~{ce.index[-1].date()} n={len(ce)}')

print('\n[3] 발동 후보 분포 (수익률 안 봄)')
lb = np.log(c).diff()
sk = lb.rolling(30).skew()
print('  실현왜도 30일: 분위 5/25/50/75/95 = ' + ' '.join(f'{q:.2f}' for q in sk.reindex(idx).quantile([.05, .25, .5, .75, .95])))
re_ = lb.rolling(30).std()
rv = re_.rolling(30).std() / re_          # vol-of-vol (단위 없음)
print('  vol-of-vol 30: 분위 5/50/95 = ' + ' '.join(f'{q:.2f}' for q in rv.reindex(idx).quantile([.05, .5, .95])))
lbe = np.log(ce).diff()
cr = lb.rolling(60).corr(lbe)
print('  BTC-ETH 상관 60일: 분위 5/50/95 = ' + ' '.join(f'{q:.2f}' for q in cr.reindex(idx).quantile([.05, .5, .95])))
gold = gen(SH / 'gold_gcf_yahoo_1d.csv')
g = gold.reindex(idx).ffill()
ratio = c.reindex(idx) / g
rg = ratio / ratio.shift(90) - 1
print('  BTC/금 90일 상대: 분위 5/50/95 = ' + ' '.join(f'{q:.2f}' for q in rg.quantile([.05, .5, .95])))
dy = gen(SH / 'dfii10_fred.csv').reindex(idx).ffill()
chg = dy.diff(20)
print('  실질금리 20일 변화: 분위 5/50/95 = ' + ' '.join(f'{q:.2f}' for q in chg.quantile([.05, .5, .95])))

print('\n[4] 알트 횡단면 분산 (top50 일별 수익 표준편차) 20일 평균 분위')
P2 = P['close']
ret = P2.pct_change(fill_method=None)
qv30 = P['qv'].rolling(30, min_periods=20).mean()
xs = []
for t in idx:
    if t not in P2.index:
        continue
    ok = P2.loc[t].notna()
    liq = qv30.loc[t][ok].dropna().nlargest(50).index
    v = ret.loc[t, liq].dropna()
    if len(v) >= 30:
        xs.append((t, v.std()))
X = pd.Series(dict(xs)).rolling(20).mean()
print('  분산 20일: 분위 5/50/95 = ' + ' '.join(f'{q*100:.2f}%' for q in X.quantile([.05, .5, .95])),
      'f>0 되는 비율(중앙값 문턱) %.3f' % (X > X.median()).mean())

print('\n[5] 북 낙폭 브레이크 발동일 (기준 계열, 문턱 10/15/20%)')
lvl = (1 + r13.loc['2020-01-01':]).cumprod()
dd = lvl / lvl.cummax() - 1
for th in (.10, .15, .20):
    print(f'  DD {th * 100:.0f}% 이하 일수 {int((dd <= -th).sum())}')
print(f'\n총 {time.time() - t0:.0f}s')
