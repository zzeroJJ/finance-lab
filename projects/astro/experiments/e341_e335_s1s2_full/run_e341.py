"""e341 — e335 S1·S2를 장중 hour 파일 1,320개로 다시 판정.

원 e335 PREREG(2026-11-05)의 창 정의·통계·판정을 그대로 쓴다. 입력만 채운다.
사용: python run_e341.py <bi5_root> [coverage]
"""
import csv, datetime as dt, json, lzma, struct, sys
from pathlib import Path

import numpy as np
import pandas as pd
from dateutil.easter import easter
from pandas.tseries.holiday import USFederalHolidayCalendar

NY = 'America/New_York'
B = 10000
SEEDS = {'boot': 335001, 'null': 335002, 'year': 335003, 'h2boot': 341001, 'h2null': 341002}
FOMC_CSV = Path('/home/rakazo/shared/finance-lab-data/raw/e95_fomc_20261113/fomc_dates.csv')
POINT = 1000


# ---------------------------------------------------------------- windows (e335 windows.py)
def fomc():
    rows = [r for r in csv.DictReader(open(FOMC_CSV))
            if r['kind'] == 'scheduled' and '2013-01-01' <= r['date'] <= '2026-10-28']
    return [dt.date.fromisoformat(r['date']) for r in rows]


def prevwd(d):
    d -= dt.timedelta(days=1)
    while d.weekday() >= 5:
        d -= dt.timedelta(days=1)
    return d


HOL = set(x.date() for x in USFederalHolidayCalendar().holidays('2012-01-01', '2027-01-01')) | {
    easter(y) - dt.timedelta(days=2) for y in range(2012, 2027)}


def windows():
    ev = fomc()
    S = set(ev)
    out = [('F', t, prevwd(t)) for t in ev]
    for t in ev:
        for k in (1, 2):
            c = t - dt.timedelta(days=7 * k)
            p = prevwd(c)
            if not ({c, p} & (S | HOL)):
                out.append(('C', c, p))
    return out


# ---------------------------------------------------------------- bi5 → M1 bars
def hour_path(root, u):
    return Path(root) / 'USA500IDXUSD' / f'{u.year:04d}' / f'{u.month - 1:02d}' / f'{u.day:02d}' / f'{u.hour:02d}h.bi5'


def hour_bars(root, u, cache):
    key = (u.date(), u.hour)
    if key in cache:
        return cache[key]
    f = hour_path(root, u)
    bars = {}
    if f.exists() and f.stat().st_size > 0:
        raw = lzma.decompress(f.read_bytes())
        n = len(raw) // 20
        rec = np.frombuffer(raw[:n * 20], dtype=np.dtype([('ms', '>i4'), ('ask', '>i4'), ('bid', '>i4'),
                                                          ('av', '>f4'), ('bv', '>f4')]))
        mins = (rec['ms'].astype('i8') // 60000).astype('i8')
        ask = rec['ask'] / POINT
        bid = rec['bid'] / POINT
        for m in np.unique(mins):
            sel = mins == m
            bars[int(m)] = (float(bid[sel][0]), float(ask[sel][0]), float(bid[sel][-1]), float(ask[sel][-1]))
    cache[key] = bars
    return bars


def utc_ts(d, hh, mm):
    return pd.Timestamp(dt.datetime(d.year, d.month, d.day, hh, mm), tz=NY).tz_convert('UTC')


def price(root, d, hh, mm, field, cache):
    u = utc_ts(d, hh, mm)
    bars = hour_bars(root, u, cache)
    m = u.minute
    if field == 'open':
        for k in range(0, 10):
            if m + k < 60 and (m + k) in bars:
                return (bars[m + k][0] + bars[m + k][1]) / 2
        return None
    for k in range(0, 10):
        if m - k >= 0 and (m - k) in bars:
            return (bars[m - k][2] + bars[m - k][3]) / 2
    return None


def lr(a, b):
    return None if a is None or b is None else 1e4 * np.log(b / a)


# ---------------------------------------------------------------- stats (e335 run.py 그대로)
def stats(f, c, yf, yc, rng):
    f, c = np.asarray(f), np.asarray(c)
    d = f.mean() - c.mean()
    bs = np.array([rng.choice(f, len(f)).mean() - rng.choice(c, len(c)).mean() for _ in range(B)])
    se = bs.std()
    pb = (np.sum(np.abs(bs - d) >= abs(d)) + 1) / (B + 1)
    al = np.r_[f, c]
    n = len(f)
    nl = np.empty(B)
    for i in range(B):
        p = rng.permutation(al)
        nl[i] = p[:n].mean() - p[n:].mean()
    pn = (np.sum(np.abs(nl) >= abs(d)) + 1) / (B + 1)
    ys = sorted(set(yf) | set(yc))
    yf, yc = np.asarray(yf), np.asarray(yc)
    ym = np.empty(B)
    for i in range(B):
        s = rng.choice(ys, len(ys))
        fi = np.concatenate([f[yf == y] for y in s])
        ci = np.concatenate([c[yc == y] for y in s])
        ym[i] = fi.mean() - ci.mean()
    pm = (np.sum(np.abs(ym - d) >= abs(d)) + 1) / (B + 1)
    return dict(effect=d, fomc_mean=f.mean(), ctrl_mean=c.mean(), n_fomc=n, n_ctrl=len(c), se=se,
                mde=2.8 * se, p_boot=pb, p_null=pn, p_M=pm, p_main=max(pb, pn))


def holm(ps):
    o = np.argsort(ps)
    m = len(ps)
    h = np.empty(m)
    run = 0
    for k, i in enumerate(o):
        run = max(run, (m - k) * ps[i])
        h[i] = min(1, run)
    return h


def grade(r, h, dstar=25):
    if r['mde'] > dstar:
        return '미확정'
    if r['p_main'] < .05 and r['p_M'] < .10 and r['effect'] > 0:
        return 'WATCH(강)' if h < .05 else 'WATCH'
    return 'FAIL' if r['p_main'] >= .05 else '미확정'


# ---------------------------------------------------------------- main
def build(root):
    W = windows()
    cache = {}
    rows = []
    for kind, t, p in W:
        e1 = price(root, t, 13, 54, 'close', cache)
        rows.append(dict(kind=kind, t=str(t), p=str(p),
                         H1=lr(price(root, p, 13, 59, 'close', cache), e1),
                         S1=lr(price(root, p, 15, 59, 'close', cache), e1),
                         S2=lr(price(root, t, 9, 30, 'open', cache), e1)))
    return pd.DataFrame(rows), cache


if __name__ == '__main__':
    root = sys.argv[1]
    mode = sys.argv[2] if len(sys.argv) > 2 else 'run'
    df, cache = build(root)
    miss = {k: float(df[k].isna().mean()) for k in ('H1', 'S1', 'S2')}
    if mode == 'coverage':
        print(json.dumps(dict(n_windows=len(df), missing=miss,
                              miss_rows=df[df[['H1', 'S1', 'S2']].isna().any(axis=1)][
                                  ['kind', 't', 'H1', 'S1', 'S2']].to_dict('records'),
                              hours_loaded=len(cache)), ensure_ascii=False, indent=1, default=str))
        sys.exit()
    df['y'] = df.t.str[:4].astype(int)
    rng = np.random.default_rng(SEEDS['boot'])
    data = {}
    for k in ('H1', 'S1', 'S2'):
        g = df.dropna(subset=[k])
        F, C = g[g.kind == 'F'], g[g.kind == 'C']
        if len(F) >= 20 and len(C) >= 40:
            data[k] = (F[k].values, C[k].values, F.y.values, C.y.values)
    R = {k: stats(*v, rng) for k, v in data.items()}
    H = holm(np.array([R[k]['p_main'] for k in R]))
    for (k, r), h in zip(R.items(), H):
        r['holm'] = h
        r['grade'] = grade(r, h)
        r['missing_frac'] = miss[k]
        g = df.dropna(subset=[k])
        h2 = g[g.y >= 2020]
        r['H2_2020plus'] = dict(fomc_mean=float(h2[h2.kind == 'F'][k].mean()),
                                ctrl_mean=float(h2[h2.kind == 'C'][k].mean()),
                                n_fomc=int((h2.kind == 'F').sum()))
    res = dict(exp='e341_e335_s1s2_full', seeds=SEEDS, B=B, n_windows=len(df), missing=miss,
               rows=[dict(name=k, obs=float(v['effect']), **{a: (float(b) if not isinstance(b, (str, dict)) else b)
                                                             for a, b in v.items()}) for k, v in R.items()])
    print(json.dumps(res, ensure_ascii=False, indent=1))
