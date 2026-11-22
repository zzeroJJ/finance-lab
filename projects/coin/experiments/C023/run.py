"""C023 — bStocks 토큰 주식 펀딩 캐리(토큰 현물 롱 + TRADIFI 무기한 숏).

사전등록: projects/coin/prereg.md ## C023 (커밋 74efffb, 실행 전 push).

f_i = clip((F7_i - theta)/0.10, 0, 1). F7_i = 직전 7일 펀딩 합 x 365/7.
theta = DTB3/100 + 0.024 + 0.02. 주간 재산정, 1일 지연.
슬롯은 종목당 자본 1/109, 슬롯 안 노출이 f_i. 총 노출 = 평균 f(가용 종목만).
손익: r_i = f_{i,t-1} x (펀딩_t + 토큰 현물 수익_t - 무기한 수익_t) - 비용.
"""
import json
import platform
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = next(q for q in Path(__file__).resolve().parents
            if (q / 'projects' / 'coin').is_dir() and (q / 'data' / 'raw').exists())
RAW = ROOT / 'data' / 'raw' / 'binance_bstocks'
OUT = Path(__file__).resolve().parent

COST_MONTH, BUFFER, SLOPE = 0.024, 0.02, 0.10
FEE_RT = 0.0010          # 왕복 10bp, 두 다리 합계
ANN = 365.0
BLOCK, B = 3, 4000
SEEDS = [202611221, 202611222, 202611223]
DELTA_STAR = 1.5
NSLOT = 109


def cash_daily():
    d = pd.read_csv(ROOT / 'data' / 'raw' / 'DTB3.csv')
    d.columns = ['date', 'r']
    d['date'] = pd.to_datetime(d['date'])
    s = d.set_index('date')['r'].astype(float) / 100.0 / ANN
    return s.groupby(level=0).last().sort_index().ffill()


def load():
    u = pd.read_csv(RAW / '_universe.csv')
    names = {}
    for r in u.itertuples():
        sp = pd.read_csv(RAW / f'{r.und}_spot.csv', parse_dates=['date']).set_index('date')['c']
        pp = pd.read_csv(RAW / f'{r.und}_perp.csv', parse_dates=['date']).set_index('date')['c']
        fd = pd.read_csv(RAW / f'{r.und}_funding.csv', index_col=0, parse_dates=True)['rate']
        if len(sp) < 20 or len(pp) < 20 or len(fd) < 20:
            continue
        idx = sp.index.intersection(pp.index)
        if len(idx) < 20:
            continue
        names[r.und] = dict(spot=sp.reindex(idx), perp=pp.reindex(idx),
                            fund=fd.reindex(idx).fillna(0.0))
    return names


def build(names):
    """종목별 펀딩·수익률·노출을 날짜 x 종목 격자로."""
    rows = []
    for und, d in names.items():
        f7 = d['fund'].rolling(7, min_periods=5).sum() * ANN / 7.0
        rows.append(pd.DataFrame(dict(
            date=d['spot'].index, und=und, fund=d['fund'].values,
            sret=d['spot'].pct_change().values, pret=d['perp'].pct_change().values,
            F7=f7.values)))
    p = pd.concat(rows, ignore_index=True).dropna(subset=['sret', 'pret', 'F7'])
    return p


def exposure(p, theta):
    f = ((p['F7'] - theta) / SLOPE).clip(0.0, 1.0)
    p = p.assign(f=f, f_lag=0.0)
    # 주간(일요일) 재산정, 1일 지연
    p = p.sort_values(['und', 'date'])
    out = []
    for und, g in p.groupby('und'):
        w = g['f'].copy()
        keep = g['date'].dt.dayofweek == 6
        w = w.where(keep).ffill()
        g = g.assign(f_lag=w.shift(1))
        out.append(g)
    return pd.concat(out).sort_values(['date', 'und'])


def book(p, nslot=NSLOT):
    p = p.copy()
    p['r_i'] = p['f_lag'].fillna(0.0) * (p['fund'] + p['sret'] - p['pret'])
    prev = p.groupby('und')['f_lag'].shift(1).fillna(0.0)
    p['cost_i'] = FEE_RT * (p['f_lag'].fillna(0.0) - prev).abs()
    g = p.groupby('date')
    ret = g.apply(lambda x: (x['r_i'].sum() - x['cost_i'].sum()) / nslot, include_groups=False)
    gross = g.apply(lambda x: x['r_i'].sum() / nslot, include_groups=False)
    expo = g['f_lag'].apply(lambda x: x.fillna(0).sum() / nslot)
    cnt = g.size()
    return ret.rename('net'), gross.rename('gross'), expo.rename('expo'), cnt.rename('names')


def perf(r):
    r = r.dropna()
    eq = (1 + r).cumprod()
    yrs = len(r) / ANN
    cagr = float(eq.iloc[-1] ** (1 / yrs) - 1)
    mdd = float((eq / eq.cummax() - 1).min())
    m = (1 + r).resample('ME').prod() - 1
    sr = float(m.mean() / m.std(ddof=1) * np.sqrt(12)) if len(m) > 2 else float('nan')
    return dict(n=int(len(r)), years=round(yrs, 3), cagr=cagr, mdd=mdd,
                calmar=float(cagr / abs(mdd)) if mdd else float('nan'), sr=sr,
                total=float(eq.iloc[-1] - 1), start=str(r.index.min().date()),
                end=str(r.index.max().date()))


def boot_sr(x, seed, block=BLOCK, b=B):
    x = np.asarray(x, float)
    n = len(x)
    rng = np.random.default_rng(seed)
    k = int(np.ceil(n / block))
    st = rng.integers(0, n - block + 1, size=(b, k))
    pos = (st[:, :, None] + np.arange(block)[None, None, :]).reshape(b, -1)[:, :n]
    s = x[pos]
    return s.mean(axis=1) / s.std(axis=1, ddof=1) * np.sqrt(ANN)


def null_sr(x, seed, b=B):
    x = np.asarray(x, float)
    rng = np.random.default_rng(seed)
    mu = x.mean()
    out = np.empty(b)
    for i in range(b):
        s = rng.choice([-1.0, 1.0], size=len(x)) * x
        s = s - mu
        out[i] = s.mean() / s.std(ddof=1) * np.sqrt(ANN)
    return out


def mde(r):
    T = len(r) / ANN
    se = float(np.sqrt(1.0 / T))
    iid = 2.8 * se
    acf = float(pd.Series(r).autocorr(1)) if len(r) > 5 else 0.0
    hac = iid * np.sqrt(max(1.0, (1 + 2 * acf / max(1e-9, 1 - acf))))
    return dict(T=T, se_sr0=se, mde_iid=iid, hac_ratio=float(np.sqrt(max(1.0, (1 + 2 * acf / max(1e-9, 1 - acf))))),
                mde_hac=hac, acf1=acf)


def excess(cagr, cash_cagr):
    return float((1 + cagr) / (1 + cash_cagr) - 1)


def main():
    names = load()
    p0 = build(names)
    cash = cash_daily()
    theta0 = 0.0406 + COST_MONTH + BUFFER
    print('종목', len(names), '패널', p0.shape, p0['date'].min().date(), p0['date'].max().date())

    p = exposure(p0, theta0)
    net, gross, expo, cnt = book(p)
    net = net.loc[cnt.index]

    cash_r = cash.reindex(cash.index.union(net.index)).ffill().reindex(net.index).fillna(0.0)
    cash_cagr = float((1 + cash_r).prod() ** (ANN / len(cash_r)) - 1)

    main_s = perf(net)
    main_s['excess_cagr'] = excess(main_s['cagr'], cash_cagr)
    st = mde(net.dropna())
    main_s.update(st)
    sr_d = float(net.mean() / net.std(ddof=1) * np.sqrt(ANN))
    p_boot = float((boot_sr(net.values, SEEDS[0]) <= 0).mean())
    p_null = float((null_sr(net.values, SEEDS[1]) >= sr_d).mean())
    p_main = max(p_boot, p_null)

    mid = net.index[len(net) // 2]
    halves = {}
    for k, (a, b) in {'h1': (net.index[0], mid), 'h2': (mid, net.index[-1])}.items():
        s = perf(net.loc[a:b])
        s['excess_cagr'] = excess(s['cagr'], float((1 + cash_r.loc[a:b]).prod() ** (ANN / max(1, len(cash_r.loc[a:b]))) - 1))
        halves[k] = s
    halves['split'] = str(mid.date())

    bench = {}
    btc = pd.read_csv(ROOT / 'data' / 'raw' / 'btcusdt_binance_1d.csv', parse_dates=['date']).set_index('date')['close']
    btc = btc.loc[net.index.min():net.index.max()].pct_change().dropna()
    bench['btc'] = perf(btc)
    bench['cash'] = dict(cagr=cash_cagr, n=int(len(cash_r)))

    rob = {}
    for name, kw in {'theta-2': dict(th=theta0 - 0.02), 'theta+2': dict(th=theta0 + 0.02),
                     't085': dict(th=0.085, slope=0.085), 'always': dict(always=True, th=theta0),
                     'cap133': dict(cap=1.33, th=theta0)}.items():
        if kw.get('always'):
            pp = p.assign(f_lag=1.0)
        elif 'slope' in kw:
            pp = p0.copy()
            f = ((pp['F7'] - kw['th']) / kw['slope']).clip(0.0, 1.0)
            pp = pp.assign(f=f)
            pp = exposure(pp, kw['th'])
            # exposure()는 SLOPE 전역을 쓰므로 직접 지정한 f로 다시 만든다
            pp = pp.assign(f_lag=np.minimum(pp['f_lag'].fillna(0.0), 1.0))
        else:
            pp = exposure(p0, kw['th'])
        n2, _, _, c2 = book(pp)
        s = perf(n2.loc[c2.index])
        s['excess_cagr'] = excess(s['cagr'] / kw.get('cap', 1.0), cash_cagr)
        rob[name] = s

    # 상위 10종목 집중 (기간 전체 평균 펀딩 상위)
    tot = p0.groupby('und').agg(f7=('F7', 'mean'), n=('F7', 'size')).sort_values('f7', ascending=False)
    top = tot.head(10).index.tolist()
    n3, _, _, c3 = book(p[p['und'].isin(top)])
    s = perf(n3.loc[c3.index])
    s['excess_cagr'] = excess(s['cagr'], cash_cagr)
    rob['top10'] = s

    gate = dict(excess_ok=main_s['excess_cagr'] > 0,
                calmar_ok=bool(main_s['calmar'] > bench['btc']['calmar']),
                p_ok=bool(p_main < 0.05), mde_ok=bool(main_s['mde_hac'] <= DELTA_STAR),
                halves_ok=bool(halves['h1']['excess_cagr'] > 0 and halves['h2']['excess_cagr'] > 0))
    verdict = ('WATCH' if all(gate.values()) else
               ('FAIL' if (p_main > 0.10 and main_s['mde_hac'] <= DELTA_STAR) else '미확정'))

    # 종목별 성과
    per = []
    for und, g in p.groupby('und'):
        r = g['f_lag'].fillna(0.0) * (g['fund'] + g['sret'] - g['pret'])
        per.append(dict(und=und, n=len(g), f7=float(g['F7'].mean()),
                        fund_ann=float(g['fund'].sum() * ANN / len(g)),
                        sum_pct=float(r.sum() * 100), on=float((g['f_lag'] > 0).mean())))
    per = pd.DataFrame(per).sort_values('sum_pct', ascending=False)

    res = dict(experiment='C023', project='coin', prereg_commit='74efffb',
               seeds=SEEDS, params=dict(theta=theta0, cost_month=COST_MONTH, buffer=BUFFER,
                                        slope=SLOPE, fee_rt=FEE_RT, nslot=NSLOT, block=BLOCK, B=B,
                                        delta_star=DELTA_STAR),
               env=dict(built='2026-11-22T13:5x', python=platform.python_version(),
                        numpy=np.__version__, pandas=pd.__version__),
               universe=dict(names=len(names), panel_rows=int(p0.shape[0]),
                             panel_start=str(p0['date'].min().date()),
                             panel_end=str(p0['date'].max().date())),
               main=main_s, p_boot=p_boot, p_null=p_null, p_main=p_main, sr_daily=sr_d,
               halves=halves, bench=bench, rob=rob, gate=gate, verdict=verdict,
               exposure=dict(mean=float(expo.mean()), max=float(expo.max()),
                             on_share=float((expo > 0.01).mean()),
                             names_mean=float(cnt.mean())))
    (OUT / 'result.json').write_text(json.dumps(res, indent=1, default=float, ensure_ascii=False))
    pd.DataFrame(dict(net=net, gross=gross, expo=expo, names=cnt,
                      cash=cash_r)).to_csv(OUT / 'book_daily.csv')
    per.to_csv(OUT / 'by_name.csv', index=False)

    print('main', {k: (round(v, 4) if isinstance(v, float) else v) for k, v in main_s.items()})
    print('p_boot', round(p_boot, 4), 'p_null', round(p_null, 4), 'p_main', round(p_main, 4))
    print('cash cagr', round(cash_cagr, 4))
    print('bench btc', {k: (round(v, 4) if isinstance(v, float) else v) for k, v in bench['btc'].items()})
    print('halves', {k: round(v['excess_cagr'], 4) for k, v in halves.items() if k != 'split'})
    print('rob', {k: (round(v['cagr'], 4), round(v['mdd'], 4)) for k, v in rob.items()})
    print('expo', res['exposure'])
    print('verdict', verdict, gate)
    print(per.head(8).to_string(index=False))
    print(per.tail(5).to_string(index=False))


if __name__ == '__main__':
    main()
