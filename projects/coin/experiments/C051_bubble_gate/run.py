"""C051 버블 탐지 게이트 — 사전등록 구현 (projects/coin/prereg.md §C051).

BSADF 근사: t 에서 끝나는 L일 창의 ADF(0) t통계를 L 집합에 대해 최대화한 S_t.
f_t = clip(S_t/c95 - 1, 0, 1), c95 는 무표류 랜덤워크 1,000경로의 전역 최댓값 95백분위.
코어 배율 m_{t+1} = 1 - λ f_t. 판정은 ΔCalmar 등 다섯 조건.

  /home/rakazo/venv/bin/python run.py
"""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

ENG = Path('/home/rakazo/tmp/cf_v8/coin-frontier')
RAW = ENG / 'cache' / 'raw'
COMP = ENG / 'cache' / 'computed'
OUT = Path(__file__).resolve().parent
ANN = 365.0
START = pd.Timestamp('2020-04-12')
END = pd.Timestamp('2026-12-05')
HALF = pd.Timestamp('2023-08-15')
SEED = 20261207
LSETS = {'A30_45_60_90_120': (30, 45, 60, 90, 120), 'B60_90_120': (60, 90, 120), 'C30_60_90': (30, 60, 90)}
LAMS = (0.25, 0.5, 0.75)
MC = 1000


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load_close():
    d = pd.read_csv(RAW / 'spot_btcusdt_binance_1d.csv', parse_dates=['date'], index_col='date')
    return d['close'].astype(float).sort_index()


def sma(s, n):
    return s.rolling(n).mean()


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


def w29(c):
    vol = {L: np.log(c).diff().rolling(L).std() * np.sqrt(ANN) for L in (20, 30, 60)}
    ens = sum((c > sma(c, n)).astype(float).where(sma(c, n).notna())
              for n in (130, 140, 150, 160, 170)) / 5.0
    raw = sum((tv / vol[L]).clip(upper=1.5) for L in (20, 30, 60) for tv in (.4, .5, .6)) / 9.0 * ens
    return band(raw)


def diff_gate(index):
    d = pd.read_csv(RAW / 'btc_difficulty.csv', header=None, names=['date', 'value'])
    s = pd.Series(d['value'].astype(float).values, pd.to_datetime(d['date'])).sort_index()
    grid = pd.date_range(s.index.min(), index.max(), freq='D')
    s = s.reindex(grid).ffill().shift(1)
    return (s.pct_change(7) > 0).reindex(index).fillna(False).astype(bool)


def adf0(p, L):
    """t 에서 끝나는 L일 창 Δp = a + s p_{t-1} + e, 통계량 s/se(s)."""
    u = p.shift(1)
    v = p.diff()
    n = L - 1
    Su = u.rolling(n).sum()
    Sv = v.rolling(n).sum()
    Suv = (u * v).rolling(n).sum()
    Suu = (u * u).rolling(n).sum()
    Svv = (v * v).rolling(n).sum()
    mu, mv = Su / n, Sv / n
    var_u = Suu / n - mu ** 2
    cov = Suv / n - mu * mv
    s = cov / var_u
    ss = Svv - 2 * s * Suv + s ** 2 * Suu
    s2 = ss / (n - 2)
    se = np.sqrt(s2 / (n * var_u))
    return s / se


def sup_stat(p, Ls):
    return pd.concat([adf0(p, L).rename(L) for L in Ls], axis=1).max(axis=1)


def crit95(Ls, T):
    rng = np.random.default_rng(SEED)
    mx = []
    for _ in range(MC):
        x = pd.Series(np.cumsum(rng.standard_normal(T)))
        mx.append(float(np.nanmax(sup_stat(x, Ls).values)))
    return float(np.percentile(mx, 95)), mx


def stats(r):
    lvl = (1 + r.fillna(0)).cumprod()
    days = (lvl.index[-1] - lvl.index[0]).days
    cagr = (lvl.iloc[-1] / lvl.iloc[0]) ** (365.25 / days) - 1
    mdd = float((lvl / lvl.cummax() - 1).min())
    return dict(cagr=float(cagr), mdd=mdd, calmar=float(cagr / abs(mdd)), n_days=int(len(r)),
                days=int(days), end=str(lvl.index[-1].date()))


def sb_idx(n, reps, mean_block=20, seed=SEED):
    rng = np.random.default_rng(seed)
    p = 1.0 / mean_block
    for _ in range(reps):
        idx = np.empty(n, dtype=np.int64)
        i = int(rng.integers(n))
        for k in range(n):
            idx[k] = i
            if rng.random() < p:
                i = int(rng.integers(n))
            else:
                i = (i + 1) % n
        yield idx


def main():
    c_all = load_close()
    c = c_all.loc[:END]
    basis = w29(c)
    gate = diff_gate(c.index).astype(float)
    mult = pd.Series(np.where(gate > 0, 1.0, 0.5), c.index)
    base_w = basis * mult
    held = base_w.shift(1)
    r_btc = c.pct_change()

    r13 = pd.read_csv(COMP / 'r0131_daily.csv', parse_dates=['date'], index_col='date').iloc[:, 0].astype(float)
    r13 = r13.loc[START:END]
    idx = r13.index
    core = (0.8 * held * r_btc).reindex(idx)
    sleeve = ((r13 - core) / 0.2).reindex(idx)
    b0 = r_btc.reindex(idx)

    base_s = stats(r13)
    b0_s = stats(b0)

    L = [f'C051 버블 탐지 게이트  창 {START.date()}~{END.date()}']
    L.append(f'기준 R0131 재현: CAGR {base_s["cagr"] * 100:.2f}%  MDD {base_s["mdd"] * 100:.2f}%  '
             f'Calmar {base_s["calmar"]:.4f}  n {base_s["n_days"]}')
    L.append(f'B0 매수보유 같은 창: CAGR {b0_s["cagr"] * 100:.2f}%  MDD {b0_s["mdd"] * 100:.2f}%')

    rows = []
    fis = {}
    diag = {}
    for name, Ls in LSETS.items():
        p = np.log(c)
        S = sup_stat(p.reindex(pd.date_range(c.index[0], c.index[-1], freq='D')).ffill(), Ls)
        T = int((idx[-1] - idx[0]).days) + 1
        c95, mx = crit95(Ls, T)
        f = ((S / c95) - 1).clip(0, 1).reindex(idx).fillna(0.0)
        f = f.where(f.index >= START)
        fis[name] = dict(f=f, c95=c95, mc_max=[float(np.percentile(mx, q)) for q in (50, 90, 95, 99)])
        diag[name] = dict(s_max=float(np.nanmax(S.values)), s_p99=float(np.nanpercentile(S.values, 99)),
                          days_s_pos=int((S > 0).sum()), c95=c95)
        L.append(f'창집합 {name}: c95 {c95:.3f}  (MC 중위 {np.percentile(mx, 50):.3f}, '
                 f'99 {np.percentile(mx, 99):.3f})  f>0 일수 {int((f > 0).sum())}')
        for lam in LAMS:
            m = (1 - lam * f).shift(1).fillna(1.0).reindex(idx)
            ret = core * m + 0.2 * sleeve
            st = stats(ret)
            dcal = st['calmar'] - base_s['calmar']
            rows.append(dict(lset=name, lam=lam, c95=c95, **st, d_calmar=dcal,
                             d_cagr=st['cagr'] - base_s['cagr'], d_mdd=st['mdd'] - base_s['mdd'],
                             avg_expo=float(m.mean()), n_gate=int((m < 1).sum())))
    tab = pd.DataFrame(rows)
    tab.to_csv(OUT / 'grid.csv', index=False, float_format='%.6f')

    # 부트스트랩: 최선 격자 하나만
    best = tab.sort_values('d_calmar', ascending=False).iloc[0]
    bset = best['lset']
    bf = fis[bset]['f']
    m_best = (1 - float(best['lam']) * bf).shift(1).fillna(1.0).reindex(idx)
    gated = core * m_best + 0.2 * sleeve
    n = len(idx)
    d = np.empty(2000)
    a, b = r13.values, gated.values
    for k, ii in enumerate(sb_idx(n, 2000)):
        d[k] = stats(pd.Series(a[ii], idx))['calmar'] - stats(pd.Series(b[ii], idx))['calmar']
    p_val = float((d <= 0).mean())
    L.append(f'부트스트랩(최선 {bset}, λ {best["lam"]}): ΔCalmar {float(best["d_calmar"]):+.4f}  '
             f'p {p_val:.4f}  분포 5·50·95백분위 '
             f'{np.percentile(d, 5):+.4f}/{np.percentile(d, 50):+.4f}/{np.percentile(d, 95):+.4f}')

    # 반쪽
    halves = {}
    for tag, sl in (('pre', slice(None, HALF)), ('post', slice(HALF, None))):
        hs = {}
        for nm, s in (('base', r13), ('gated', gated)):
            x = s.loc[sl]
            hs[nm] = stats(x)
        halves[tag] = dict(base_calmar=hs['base']['calmar'], gated_calmar=hs['gated']['calmar'],
                           d=hs['gated']['calmar'] - hs['base']['calmar'],
                           end=str(x.index[-1].date()))
    L.append(f'반쪽: 이전 ΔCalmar {halves["pre"]["d"]:+.4f}  이후 {halves["post"]["d"]:+.4f}')

    # 진단
    fw = bf > 0
    warm = basis.reindex(idx)
    overlap = float((warm[fw] == 0).mean()) if fw.any() else float('nan')
    ep = []
    above = (bf >= 0.5).astype(int)
    grp = (above.diff() == 1).cumsum()
    for g, blk in bf[above == 1].groupby(grp[above == 1]):
        ep.append(dict(start=str(blk.index[0].date()), end=str(blk.index[-1].date()),
                       days=int(len(blk)), peak=float(blk.max())))
    f5 = r_btc.rolling(5).apply(lambda x: (1 + x).prod() - 1, raw=True).shift(-5)
    f20 = r_btc.rolling(20).apply(lambda x: (1 + x).prod() - 1, raw=True).shift(-20)
    fwd = dict(gated5=float(f5.reindex(idx)[fw].mean()), off5=float(f5.reindex(idx)[~fw].mean()),
               gated20=float(f20.reindex(idx)[fw].mean()), off20=float(f20.reindex(idx)[~fw].mean()))
    L.append(f'진단: f>0 일수 {int(fw.sum())}, 그중 w29=0 인 날 {overlap * 100:.1f}%, '
             f'버블국면 {len(ep)}개')
    L.append(f'  다음 5일 BTC 수익: 게이트 {fwd["gated5"] * 100:+.2f}% 대 비게이트 {fwd["off5"] * 100:+.2f}%  '
             f'| 20일 {fwd["gated20"] * 100:+.2f}% 대 {fwd["off20"] * 100:+.2f}%')

    # 사후 진단(판정에 안 씀): PSY 최소창 기준에 가까운 긴 창에서 같은 절차를 다시 본다
    post = {}
    for nm, Ls in (('180_240_365', (180, 240, 365)), ('240', (240,))):
        p_ = np.log(c)
        S2 = sup_stat(p_.reindex(pd.date_range(c.index[0], c.index[-1], freq='D')).ffill(), Ls)
        T = int((idx[-1] - idx[0]).days) + 1
        c2, mx2 = crit95(Ls, T)
        f2 = ((S2 / c2) - 1).clip(0, 1).reindex(idx).fillna(0.0)
        post[nm] = dict(s_max=float(np.nanmax(S2.values)), c95=c2, days_f_pos=int((f2 > 0).sum()),
                        f_max=float(f2.max()))
        L += [f'사후 진단(판정에 안 씀) 창집합 {nm}: S 최댓값 {post[nm]["s_max"]:.3f} 대 c95 {c2:.3f}, '
              f'f>0 일수 {post[nm]["days_f_pos"]}, f 최댓값 {post[nm]["f_max"]:.3f}']

    # 판정
    conds = dict(calmar=bool(best['d_calmar'] >= 0.20), mdd=bool(best['d_mdd'] >= 0.03),
                 cagr=bool(best['d_cagr'] >= -0.03), p=bool(p_val < 0.05),
                 halves=bool(halves['pre']['d'] > 0 and halves['post']['d'] > 0))
    passed = all(conds.values())
    close = bool((tab['d_calmar'].max() <= 0) or ((tab['d_calmar'].max() < 0.20) and
                                                  (tab['d_mdd'].max() < 0.03)))
    L.append(f'판정: {passed}  ({", ".join(f"{k}={v}" for k, v in conds.items())})  접는범위 발동 {close}')

    (OUT / 'run.log').write_text('\n'.join(L) + '\n')
    print('\n'.join(L))
    print()
    print(tab.sort_values('d_calmar', ascending=False).to_string(index=False))
    res = dict(prereg='projects/coin/prereg.md#c051', window=[str(START.date()), str(END.date())],
               base=base_s, b0=b0_s, grid=rows, best=dict(best), p_boot=p_val,
               halves=halves, overlap=overlap, episodes=ep, fwd=fwd, conds=conds,
               passed=passed, close=close,
               c95={k: v['c95'] for k, v in fis.items()},
               mc={k: v['mc_max'] for k, v in fis.items()},
               diag=diag, post_hoc=post,
               sha=dict(spot=sha(RAW / 'spot_btcusdt_binance_1d.csv'), r0131=sha(COMP / 'r0131_daily.csv')))
    (OUT / 'result.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=_num))


def _num(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    return str(o)


if __name__ == '__main__':
    main()
