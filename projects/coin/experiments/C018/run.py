"""C018 — 필터 조건부 알트 펀딩 캐리(상장 365일·qv $10M 이상, 델타중립).

사전등록: projects/coin/prereg.md ## C018 (커밋 29fd92d, 실행 전 push).
C011과 같은 북에서 유니버스 필터만 바꾼다. f는 연속값이다.
"""
import json
import platform
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
C011 = HERE.parent / 'C011'
sys.path.insert(0, str(C011))
import data as D  # noqa: E402
import run as R  # noqa: E402

OUT = HERE
ANN = 365.0
FEE = 0.0005
TOP = 100
MIN_NAMES = 40
AGE_MAIN = 365
QV_MAIN = 1e7
N_SIDE = 20
K_MAIN = 7
CLIP = 3.0
START = pd.Timestamp('2021-10-04')
DELTA_STAR = 1.5
SEEDS = [20261119, 20261120, 20261121, 20261122]
B = 10000
BLOCK = 21
HAC_L = 30


def build_universe(C, Q, F, age_min=AGE_MAIN, qv_min=QV_MAIN, top=TOP,
                   min_names=MIN_NAMES, start=START):
    age = C.notna().cumsum()
    qv30 = Q.rolling(30, min_periods=20).mean()
    ok_f = F.notna().rolling(7, min_periods=1).sum().ge(1)
    uni, skipped = {}, []
    for me in R.month_ends(C.index):
        if me < start:
            continue
        ok = (age.loc[me] >= age_min) & C.loc[me].notna() & qv30.loc[me].notna() & ok_f.loc[me]
        cand = qv30.loc[me][ok & (qv30.loc[me] >= qv_min)].dropna()
        if len(cand) < min_names:
            skipped.append(str(me.date()))
            continue
        uni[me] = list(cand.nlargest(top).index)
    return uni, skipped


def make_weights(C, F, uni, k=K_MAIN, n_side=N_SIDE, shuffle_rng=None):
    car = R.carry_signal(F, k)
    cols = C.columns
    W = pd.DataFrame(np.nan, index=C.index, columns=cols)
    keys = sorted(uni)
    sig_days = []
    for t in R.rebal_dates(C, START):
        past = [x for x in keys if x <= t]
        if not past:
            continue
        names = uni[past[-1]]
        s = car.loc[t, names].dropna()
        if len(s) < 2 * n_side:
            continue
        z = (s - s.mean()) / s.std(ddof=0)
        f = -z.clip(-CLIP, CLIP)
        if shuffle_rng is not None:
            f = pd.Series(shuffle_rng.permutation(f.values), index=f.index)
        f = f - f.mean()
        w = pd.Series(0.0, index=cols)
        w[f.index] = f.values / f.abs().sum()
        W.loc[t] = w.values
        sig_days.append(t)
    W = W.ffill().shift(1)
    W = W.loc[W.index >= START].fillna(0.0)
    return W, sig_days


def nw_se(x, lag=HAC_L):
    x = np.asarray(x, float)
    n = len(x)
    xc = x - x.mean()
    v = xc @ xc / n
    base = v
    for L in range(1, lag + 1):
        w = 1.0 - L / (lag + 1.0)
        v += 2.0 * w * (xc[L:] @ xc[:-L]) / n
    return float(np.sqrt(max(v, 0.0) / n)), float(v / max(base, 1e-30))


def boot_sr(x, block=BLOCK, B=B, seed=SEEDS[0], ann=ANN):
    x = np.asarray(x, float)
    n = len(x)
    rng = np.random.default_rng(seed)
    out = np.empty(B)
    for b in range(B):
        st = rng.integers(0, n, int(np.ceil(n / block)))
        idx = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        s = x[idx]
        out[b] = s.mean() / s.std(ddof=1) * np.sqrt(ann)
    return out


def null_sr(std, n, B=B, seed=SEEDS[1], ann=ANN):
    rng = np.random.default_rng(seed)
    x = rng.standard_normal((B, n)) * std
    return x.mean(1) / x.std(1, ddof=1) * np.sqrt(ann)


def summarize(r, name='main'):
    r = np.asarray(r, float)
    sr = float(r.mean() / r.std(ddof=1) * np.sqrt(ANN))
    se_hac, ratio = nw_se(r)
    return dict(name=name, n=int(len(r)), sr=round(sr, 4),
                mean_bp=round(float(r.mean() * 1e4), 3),
                sd_bp=round(float(r.std(ddof=1) * 1e4), 2),
                t_hac=round(float(r.mean() / se_hac), 3),
                hac_ratio=round(ratio, 3),
                rho1=round(float(pd.Series(r).autocorr(1)), 4),
                cagr=round(R.cagr(r), 4), mdd=round(R.mdd(r), 4))


def judge(r):
    s = summarize(r)
    br = boot_sr(r)
    p_boot = float((br >= s['sr']).mean())
    nl = null_sr(float(np.std(r, ddof=1)), len(r))
    p_null = float((nl >= s['sr']).mean())
    p_main = max(p_boot, p_null)
    T = len(r) / ANN
    se0 = float(np.sqrt(1.0 / T))
    mde = 2.8 * se0 * s['hac_ratio']
    h = len(r) // 2
    out = dict(s, p_boot=round(p_boot, 4), p_null=round(p_null, 4),
               p_main=round(p_main, 4), se_sr0=round(se0, 4),
               mde=round(mde, 3), mde_iid=round(2.8 * se0, 3), delta_star=DELTA_STAR)
    halves = dict(split=str(pd.Timestamp(r.index[h]).date()),
                  h1=summarize(r[:h], 'h1'), h2=summarize(r[h:], 'h2'))
    ok_mde = mde <= DELTA_STAR
    ok_p = p_main < 0.05 and s['sr'] > 0
    ok_h = halves['h1']['sr'] > 0 and halves['h2']['sr'] > 0
    if not ok_mde:
        verdict = '미확정'
    elif ok_p and ok_h:
        verdict = 'WATCH'
    else:
        verdict = 'FAIL'
    return out, halves, dict(verdict=verdict, mde_ok=ok_mde, p_ok=ok_p, halves_ok=ok_h)


def run_variant(C, Q, F, age_min, qv_min, n_side, tag):
    uni, skipped = build_universe(C, Q, F, age_min=age_min, qv_min=qv_min)
    W, _ = make_weights(C, F, uni, n_side=n_side)
    bk = R.book(C, F, W)
    r = bk['net']
    return dict(tag=tag, age_min=age_min, qv_min=qv_min, n_side=n_side,
                names_per_month=sorted({len(v) for v in uni.values()}),
                months=len(uni), skipped=skipped,
                sample=dict(start=str(r.index[0].date()), end=str(r.index[-1].date()),
                            days=int(len(r))),
                perf=summarize(r), book=dict(gross=bk['gross'], netexp=bk['netexp'],
                                             rebals=bk['rebals'], miss=bk['miss']),
                legs=dict(price_bp=round(float(bk['price'].mean() * 1e4), 2),
                          fund_bp=round(float(bk['fund'].mean() * 1e4), 2),
                          cost_bp=round(float(bk['cost'].mean() * 1e4), 2)),
                yearly={str(y): round(float(g.mean() * ANN * 1e2), 2)
                        for y, g in r.groupby(r.index.year)},
                _r=r)


def selftest(C, Q, F):
    uni, _ = build_universe(C, Q, F)
    W, days = make_weights(C, F, uni)
    r = C.pct_change(fill_method=None)
    out = []
    for b in [0.0, 2.0, 5.0, 10.0]:
        inj = W.shift(-1) * (b * 1e-4)  # 주입: 가중치 방향으로 b bp/일
        rr = (W * r.fillna(0.0)).sum(1) + inj.sum(1)
        rr = rr.reindex(W.index[W.abs().sum(1) > 0]).dropna()
        out.append(dict(inject_bp=b, sr=round(float(rr.mean() / rr.std(ddof=1) * np.sqrt(ANN)), 3),
                        mean_bp=round(float(rr.mean() * 1e4), 3)))
    rng = np.random.default_rng(SEEDS[3])
    acc = []
    for i in range(200):
        Wu, _ = make_weights(C, F, uni, shuffle_rng=rng)
        bk = R.book(C, F, Wu)
        rr = bk['net']
        if len(rr) < 100:
            continue
        sr = float(rr.mean() / rr.std(ddof=1) * np.sqrt(ANN))
        nl = null_sr(float(np.std(rr, ddof=1)), len(rr), B=2000, seed=SEEDS[1] + i)
        acc.append(float((nl >= sr).mean()) < 0.05)
    return out, float(np.mean(acc)), len(acc)


def main():
    P = D.build()
    C, Q, F = P['close'], P['qv'], P['fund']
    main_v = run_variant(C, Q, F, AGE_MAIN, QV_MAIN, N_SIDE, 'main')
    r = main_v.pop('_r')
    stat, halves, gate = judge(r)
    rob = {}
    for tag, a, q, ns in [('age180_qv5m', 180, 5e6, 20), ('age365_qv20m', 365, 2e7, 20),
                          ('nside10', 365, 1e7, 10)]:
        v = run_variant(C, Q, F, a, q, ns, tag)
        v.pop('_r')
        rob[tag] = v
    print('main', stat, gate)
    for k, v in rob.items():
        print(k, v['perf']['sr'], v['perf']['cagr'], v['perf']['mdd'], v['legs'])
    st, placebo_rate, placebo_n = selftest(C, Q, F)
    print('selftest', st, 'placebo p<.05 rate', placebo_rate, placebo_n)

    res = dict(experiment='C018', project='coin',
               title='필터 조건부 알트 펀딩 캐리(상장 365일·qv $10M, 델타중립)',
               prereg_commit='29fd92d', code_path='projects/coin/experiments/C018/run.py',
               data=P['meta'], env=dict(python=platform.python_version(),
                                        pandas=pd.__version__, numpy=np.__version__),
               seeds=SEEDS, params=dict(start=str(START.date()), fee=FEE, top=TOP,
                                        age_min=AGE_MAIN, qv_min=QV_MAIN, n_side=N_SIDE,
                                        k=K_MAIN, clip=CLIP, delta_star=DELTA_STAR,
                                        block=BLOCK, hac_lag=HAC_L, B=B),
               main=stat, halves=halves, gate=gate, verdict=gate['verdict'],
               robustness=rob, universe=dict(months=main_v['months'],
                                             skipped=main_v['skipped'],
                                             names_per_month=main_v['names_per_month']),
               book=main_v['book'], legs=main_v['legs'], yearly=main_v['yearly'],
               selftest=dict(injection=st, placebo_rate=placebo_rate, placebo_n=placebo_n))
    (OUT / 'result.json').write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str))
    (OUT / 'selftest.txt').write_text(
        'injection\n' + json.dumps(st, indent=1) +
        f'\nplacebo p_main<.05 rate {placebo_rate:.3f} over {placebo_n}\n')
    r.to_csv(OUT / 'book_daily.csv')
    print('saved')


if __name__ == '__main__':
    main()
