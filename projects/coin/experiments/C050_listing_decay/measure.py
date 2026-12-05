#!/usr/bin/env python3
"""C050 — 신규 상장 무기한의 첫 달 감쇠가 수익이 되는가 (측정).

사전등록: projects/coin/prereg.md §C050 (커밋 0524f6d).
- 사건: um/kl 첫 거래일 d0 (BTC/ETH/BCH 제외, 첫5일 중위 거래대금 $1M↑, 22거래일↑)
- f = clip(1 - a/H, 0, 1), a = d0 이후 거래일 수
- w_i = -f_i / max(20, sum f), 총그로스 <= 1, 현금 DTB3
- 판정: 사건 20일 초과수익 평균 < 0 & 월 클러스터 p < .05, 책 CAGR >= 8%, MDD >= -25%, 반쪽 둘 다 < 0
"""
import csv
import hashlib
import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path('/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw')
HERE = Path(__file__).resolve().parent
LO = '2020-01-01'
COST = 0.0010            # 회전 1단위당 10bp
QVMIN = 1e6              # 첫 5일 중위 거래대금
MINDAYS = 22
CAP = 20                 # 종목 수 상한(비중 분모)
HS = [20, 60]
PRIMARY = 20
NBOOT, SEED = 5000, 20261206
NPERM, SEEDP = 500, 20261207
TRUNC = {'BTCUSDT', 'ETHUSDT', 'BCHUSDT'}
EXCL_RE = (r'^(USDC|BUSD|TUSD|FDUSD|USDP|DAI|EUR|GBP|AEUR|BTCDOM|DEFI|FOOTBALL|'
           r'BLUEBIRD|USDE|RLUSD|PAXG|XAUT)USDT$')
EXCL = re.compile(EXCL_RE)


def load_panel():
    close, qv = {}, {}
    for f in sorted((RAW / 'um' / 'kl').glob('*.csv')):
        sym = f.stem
        if '_' in sym or EXCL.match(sym):
            continue
        d = pd.read_csv(f, header=None, usecols=[0, 4, 7])
        idx = pd.to_datetime(d[0].astype('int64'), unit='ms').dt.floor('D')
        s = pd.Series(d[4].values, index=idx, dtype='float64')
        q = pd.Series(d[7].values, index=idx, dtype='float64')
        s = s[~s.index.duplicated(keep='last')]
        q = q[~q.index.duplicated(keep='last')]
        close[sym] = s
        qv[sym] = q
    P = pd.DataFrame(close).sort_index()
    Q = pd.DataFrame(qv).sort_index()
    P = P.loc[P.index >= pd.Timestamp(LO)]
    Q = Q.reindex(P.index).ffill()
    return P, Q


def load_funding(index):
    out = {}
    for f in sorted((RAW / 'um' / 'fr').glob('*.csv')):
        sym = f.stem
        if sym not in index.columns:
            continue
        d = pd.read_csv(f, header=None, usecols=[0, 2])
        if len(d) == 0:
            continue
        ts = pd.to_datetime(d[0].astype('int64'), unit='ms').dt.floor('D')
        s = pd.Series(d[2].values, index=ts, dtype='float64').groupby(level=0).sum()
        out[sym] = s
    F = pd.DataFrame(out).reindex(index.index).reindex(columns=index.columns)
    return F


def load_cash(index):
    path = RAW / 'cash_DTB3.csv'
    d = pd.read_csv(path)
    col = [c for c in d.columns if c.lower() not in ('date', 'observation_date')][0]
    d['dd'] = pd.to_datetime(d[d.columns[0]])
    s = pd.Series(pd.to_numeric(d[col], errors='coerce').values, index=d['dd'])
    s = s[~s.index.duplicated(keep='last')].sort_index()
    s = s.reindex(index).ffill().bfill()
    return (s / 100.0 / 365.0).values


def events(P, Q):
    ev = []
    pos = {c: i for i, c in enumerate(P.columns)}
    for c in P.columns:
        if c in TRUNC:
            continue
        s = P[c].dropna()
        if len(s) < MINDAYS:
            continue
        d0 = s.index[0]
        p0 = P.index.get_loc(d0)
        q5 = Q[c].iloc[p0:p0 + 5].median()
        if not (q5 >= QVMIN):
            continue
        ev.append(dict(sym=c, col=pos[c], d0=p0, d0date=d0, n=len(s)))
    return ev


def perf(r):
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 365.25
    cagr = eq[-1] ** (1.0 / yrs) - 1.0 if eq[-1] > 0 else -1.0
    peak = np.maximum.accumulate(np.concatenate([[1.0], eq]))[1:]
    mdd = float((eq / peak - 1.0).min())
    return dict(cagr=float(cagr), mdd=mdd, calmar=float(cagr / abs(mdd)) if mdd < 0 else None,
                end_index=float(eq[-1]))


def book(P, F, cash, ev, H):
    idx = P.index
    rets = P.pct_change(fill_method=None).values
    fund = np.nan_to_num(F.values, nan=0.0) if F is not None else np.zeros_like(rets)
    prev = {}
    out_r, out_gross, wsum = [], [], []
    for t in range(1, len(idx)):
        cur = {}
        tot = 0.0
        for e in ev:
            a = t - e['d0']
            if a < 1 or a > H:
                continue
            f = 1.0 - a / H
            if f <= 0:
                continue
            if not np.isfinite(rets[t, e['col']]):
                continue
            cur[e['col']] = -f
            tot += f
        denom = max(CAP, tot)
        W = {k: v / denom for k, v in cur.items()}
        gross = sum(abs(v) for v in W.values())
        pnl = 0.0
        for k, w in W.items():
            r = rets[t, k]
            if np.isfinite(r):
                pnl += w * r
            fr = fund[t, k]
            if np.isfinite(fr):
                pnl -= w * fr          # 롱은 지불, 숏은 수취
        pnl += (1.0 - gross) * cash[t]
        turn = 0.0
        for k in set(W) | set(prev):
            turn += abs(W.get(k, 0.0) - prev.get(k, 0.0))
        out_r.append(pnl - COST * turn)
        out_gross.append(gross)
        wsum.append(turn)
        prev = W
    r = np.array(out_r)
    return r, np.array(out_gross), np.array(wsum), idx[1:]


def event_excess(P, ev, H, btc_col):
    """사건별 a=2..H+1 누적 초과수익 (상장 후 H일)."""
    px = P.values
    out = []
    base = P.index
    for e in ev:
        i0 = e['d0']
        if i0 + H + 1 >= len(base):
            continue
        a = px[i0 + 1, e['col']]
        b = px[i0 + H + 1, e['col']]
        c = px[i0 + 1, btc_col]
        d = px[i0 + H + 1, btc_col]
        if not all(np.isfinite(x) for x in (a, b, c, d)) or a <= 0 or c <= 0:
            continue
        out.append(dict(sym=e['sym'], d0=str(base[i0].date()),
                        month=str(base[i0].date())[:7],
                        ex=(b / a) / (d / c) - 1.0))
    return out


def cluster_boot(vals, months, seed, nb=NBOOT):
    """월 클러스터 재표본으로 평균의 단측 p(평균 >= 0)."""
    df = pd.DataFrame({'v': vals, 'm': months})
    g = df.groupby('m')['v']
    agg = pd.DataFrame({'s': g.sum(), 'n': g.size()})
    s = agg['s'].values
    n = agg['n'].values
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(s), size=(nb, len(s)))
    means = s[idx].sum(axis=1) / n[idx].sum(axis=1)
    obs = vals.mean()
    p = float((means >= 0).mean())
    return obs, p, means


def main():
    P, Q = load_panel()
    F = load_funding(P)
    cash = load_cash(P.index)
    ev = events(P, Q)
    btc_col = list(P.columns).index('BTCUSDT')
    print(f'패널 {P.shape[0]}일 x {P.shape[1]}종목 {P.index[0].date()}~{P.index[-1].date()}')
    print(f'사건 {len(ev)}건, 유동성 문턱 ${QVMIN/1e6:.1f}M')

    rows, books = [], {}
    for H in HS:
        r, gross, turn, dates = book(P, F, cash, ev, H)
        ex = event_excess(P, ev, H, btc_col)
        vals = np.array([x['ex'] for x in ex])
        months = [x['month'] for x in ex]
        obs, p, boot = cluster_boot(vals, months, SEED)
        mid = '2023-07-01'
        h1 = np.array([x['ex'] for x in ex if x['d0'] < mid])
        h2 = np.array([x['ex'] for x in ex if x['d0'] >= mid])
        pf = perf(r)
        books[H] = dict(r=r, dates=dates, ex=ex, boot=boot, obs=obs, p=p,
                        h1=float(h1.mean()), h2=float(h2.mean()),
                        n1=len(h1), n2=len(h2),
                        mean_gross=float(gross.mean()), max_gross=float(gross.max()),
                        turnover_y=float(turn.sum() / (len(r) / 365.25)))
        rows.append(dict(H=H, n_events=len(ex), obs=float(obs), p=p,
                         n1=len(h1), n2=len(h2), half1=float(h1.mean()), half2=float(h2.mean()),
                         **pf, mean_gross=float(gross.mean()),
                         turnover_y=float(turn.sum() / (len(r) / 365.25)),
                         cost_y=float(COST * turn.sum() / (len(r) / 365.25)),
                         start=str(dates[0].date()), end=str(dates[-1].date()), n_days=len(r)))
        print(f'  H={H}: 사건 {len(ex)} | 초과 20일 평균 {obs*100:+.2f}% p {p:.4f} '
              f'반쪽 {h1.mean()*100:+.2f}/{h2.mean()*100:+.2f} | 책 CAGR {pf["cagr"]*100:.2f}% '
              f'MDD {pf["mdd"]*100:.2f}% Calmar {pf["calmar"]:.3f} | 평균그로스 {gross.mean():.3f}')

    b = books[PRIMARY]
    r, dates = b['r'], b['dates']
    bh = P['BTCUSDT'].reindex(dates).pct_change(fill_method=None).fillna(0).values
    dtb = cash[-len(r):]
    b0 = perf(bh)
    b1 = perf(dtb)
    print(f'  같은 창 B0 {b0["cagr"]*100:.2f}%/{b0["mdd"]*100:.2f}%  B1 {b1["cagr"]*100:.2f}%/{b1["mdd"]*100:.2f}%')

    # 순열 검정: 각 종목 안에서 진입 시점을 무작위로 옮긴다(상장 창이 특별한지 본다)
    rng = np.random.default_rng(SEEDP)
    idx = P.index
    null = []
    for _ in range(NPERM):
        perm_ev = []
        for e in ev:
            s_col = P.iloc[:, e['col']].dropna()
            lo = P.index.get_loc(s_col.index[0])
            hi = len(idx) - PRIMARY - 2
            if hi <= lo + PRIMARY + 1:
                continue
            perm_ev.append(dict(e, d0=int(rng.integers(lo, hi))))
        ex = event_excess(P, perm_ev, PRIMARY, btc_col)
        if ex:
            null.append(float(np.mean([x['ex'] for x in ex])))
    null = np.array(null)
    pct = float((null <= b['obs']).mean() * 100)

    verdict = '미달'
    passed = dict(a=bool(b['obs'] < 0 and b['p'] < 0.05),
                  b=bool(rows[0]['cagr'] >= 0.08),
                  c=bool(rows[0]['mdd'] >= -0.25),
                  d=bool(b['h1'] < 0 and b['h2'] < 0))
    if all(passed.values()):
        verdict = '통과'

    for row in rows:
        row['pass_'] = passed if row['H'] == PRIMARY else None

    out = dict(experiment='C050', prereg_commit='0524f6d',
               window=dict(start=str(dates[0].date()), end=str(dates[-1].date()), n_days=len(r)),
               params=dict(cost_bp=10, qv_min=QVMIN, min_days=MINDAYS, cap=CAP, HS=HS, primary=PRIMARY),
               rows=rows, verdict=verdict,
               benchmarks={k: dict(v) for k, v in {'B0': b0, 'B1': b1}.items()},
               placebo=dict(mean_null=float(null.mean()), sd_null=float(null.std()),
                            obs=float(b['obs']), percentile=pct, reps=len(null), seed=SEEDP),
               data_hashes=dict(
                   kl=hashlib.sha256(''.join(sorted(p.name for p in (RAW/'um'/'kl').glob('*.csv'))).encode()).hexdigest(),
                   fr=hashlib.sha256(''.join(sorted(p.name for p in (RAW/'um'/'fr').glob('*.csv'))).encode()).hexdigest(),
                   cash=hashlib.sha256((RAW/'cash_DTB3.csv').read_bytes()).hexdigest()))
    (HERE / 'result.json').write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
    print('판정', verdict, passed, '| 순열 백분위', round(pct, 1))
    return out


if __name__ == '__main__':
    main()
