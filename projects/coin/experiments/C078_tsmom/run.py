"""C078 — 유동성 상위 50 다자산 추세(TSMOM). 사전등록 6599313.

f_i = clip((P_i/SMA_i(h) − 1)/(σ_i·√h), −1, 1). 비중 w_i ∝ f_i/σ_i, k = clip(0.40/σ_book, 0, 1.5).
판정: ΔCalmar(다자산 − R0131) > 0, MDD 안 나쁠 것, 20일 블록 부트스트랩 p < 0.10, 반쪽 둘 다 > 0.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ENG = Path('/home/rakazo/tmp/cf_v8/coin-frontier')
sys.path.insert(0, str(ENG))
import config as C          # noqa: E402
import sleeve as S          # noqa: E402

HERE = Path(__file__).resolve().parent
ANN = 365.0
FEE = 0.0005
TOPLIQ, MIN_AGE, WEEKDAY = 50, 60, 6


def perf(r):
    r = pd.Series(r).dropna().astype(float)
    eq = (1 + r).cumprod()
    cagr = float(eq.iloc[-1] ** (ANN / len(r)) - 1)
    mdd = float((eq / eq.cummax() - 1).min())
    return dict(cagr=cagr, mdd=mdd, calmar=cagr / abs(mdd), n=len(r),
                start=str(r.index[0].date()), end=str(r.index[-1].date()), total=float(eq.iloc[-1]))


def _calmar_np(x):
    eq = np.cumprod(1.0 + x)
    mdd = float((eq / np.maximum.accumulate(eq) - 1).min())
    return (float(eq[-1] ** (ANN / len(x)) - 1)) / abs(mdd) if mdd else np.nan


def blocks_p(a, b, n_boot=2000, blk=20, seed=20261209):
    rng = np.random.default_rng(seed)
    av, bv = np.asarray(a, float), np.asarray(b, float)
    n = len(av)
    nb = int(np.ceil(n / blk))
    d = np.empty(n_boot)
    for i in range(n_boot):
        st = rng.integers(0, n - blk, size=nb)
        idx = (st[:, None] + np.arange(blk)[None, :]).ravel()[:n]
        d[i] = _calmar_np(av[idx]) - _calmar_np(bv[idx])
    return float((d <= 0).mean()), float(d.mean())


P = S.panels()
close, qv = P['close'], P['qv']
ret = close.pct_change(fill_method=None)
lret = np.log(close).diff()
age = close.notna().cumsum()
qv30 = qv.rolling(30, min_periods=20).mean()
sig = lret.rolling(30, min_periods=20).std() * np.sqrt(ANN)

days = close.index[(close.index >= pd.Timestamp('2020-01-01')) & (close.index.day_of_week == WEEKDAY)]

results = {}
for h in (30, 60, 120):
    sma = close.rolling(h, min_periods=int(h * 0.8)).mean()
    f = ((close / sma - 1) / (sig * np.sqrt(h))).clip(-1, 1)
    W = {}
    for t in days:
        ok = (age.loc[t] >= MIN_AGE) & close.loc[t].notna() & sig.loc[t].notna()
        liq = qv30.loc[t][ok].dropna().nlargest(TOPLIQ).index
        sc = f.loc[t].reindex(liq).dropna()
        if len(sc) < 5:
            continue
        w = sc / sig.loc[t].reindex(sc.index)
        g = w.abs().sum()
        if g > 0:
            W[t] = w / g
    Wd = pd.DataFrame(W).T.reindex(close.index).ffill().fillna(0.0)
    base = (Wd.shift() * ret.fillna(0)).sum(axis=1)
    k = pd.Series(np.nan, index=close.index)
    for t in W:
        hh = base.loc[:t].iloc[-60:]
        s = hh.std() * np.sqrt(ANN)
        k[t] = np.clip(0.40 / s, 0, 1.5) if len(hh) >= 60 and s > 0 else 1.0
    k = k.ffill().fillna(0.0)
    Wf = Wd.mul(k, axis=0)
    turn = Wf.diff().abs().sum(axis=1).fillna(0.0)
    r = (Wf.shift().fillna(0.0) * ret.fillna(0)).sum(axis=1) - turn.shift().fillna(0.0) * FEE
    r = r.dropna()
    results[h] = r
    m = perf(r)
    print(f'h={h:3d}  {m["cagr"]*100:6.2f}% / {m["mdd"]*100:7.2f}% / {m["calmar"]:.4f}  n={m["n"]}  '
          f'평균 gross {Wf.abs().sum(axis=1).mean():.3f}', flush=True)

R13 = pd.read_csv(ENG / 'cache' / 'computed' / 'r0131_daily.csv', parse_dates=['date'], index_col='date')['0'].dropna()
common = results[60].index.intersection(R13.index)
base = R13.reindex(common).dropna()
bp = perf(base)
c, tgt, held, core = S.core_series()
B0 = (held * c.pct_change(fill_method=None) - held.diff().abs().fillna(0) * 0).reindex(common).dropna()
b0 = perf(B0)

mid = common[len(common) // 2]
cells = []
for h in (30, 60, 120):
    r = results[h].reindex(common).dropna()
    m = perf(r)
    p, dmean = blocks_p(r, base)
    h1 = perf(r.loc[:mid])['calmar'] - perf(base.loc[:mid])['calmar']
    h2 = perf(r.loc[mid:])['calmar'] - perf(base.loc[mid:])['calmar']
    ok = (m['calmar'] - bp['calmar'] > 0 and m['mdd'] >= bp['mdd'] and p < 0.10 and h1 > 0 and h2 > 0)
    cells.append(dict(h=h, M={k: round(v, 6) if isinstance(v, float) else v for k, v in m.items()},
                      dcalmar=round(m['calmar'] - bp['calmar'], 6),
                      dcagr=round(m['cagr'] - bp['cagr'], 6),
                      dmdd_pp=round((m['mdd'] - bp['mdd']) * 100, 4),
                      p=round(p, 4), half=[round(h1, 4), round(h2, 4)], pass_all=bool(ok)))
    print(f'h={h} ΔCalmar {cells[-1]["dcalmar"]:+.4f} p {p:.3f} 반쪽 {h1:+.3f}/{h2:+.3f} → {ok}', flush=True)

rep = [x for x in cells if x['h'] == 60][0]
res = dict(experiment='C078', prereg='6599313', kind='measurement', grade=None,
           window=[str(common[0].date()), str(common[-1].date())], n_days=int(len(common)),
           half=str(mid.date()), representative='h=60',
           R0131={k: round(v, 6) if isinstance(v, float) else v for k, v in bp.items()},
           B0={k: round(v, 6) if isinstance(v, float) else v for k, v in b0.items()},
           cells=cells, any_pass=bool(any(x['pass_all'] for x in cells)),
           verdict='pass' if rep['pass_all'] else 'fail', trials_from=458, trials_to=461)
(HERE / 'result.json').write_text(json.dumps(res, ensure_ascii=False, indent=2))

lines = [
    '# C078 결과 — 유동성 상위 50 다자산 추세(TSMOM)',
    '',
    f"- 창: {common[0].date()} ~ {common[-1].date()} ({len(common)}일). **창 끝 {common[-1].date()}.** 반쪽 경계 {mid.date()}.",
    f"- R0131: {bp['cagr']*100:.2f}% / {bp['mdd']*100:.2f}% / Calmar {bp['calmar']:.4f}.",
    f"- B0(BTC 매수보유): {b0['cagr']*100:.2f}% / {b0['mdd']*100:.2f}% / Calmar {b0['calmar']:.4f}.",
    '',
    '| h | CAGR | MDD | Calmar | ΔCalmar | p | 반쪽 | 판정 |',
    '|---|---|---|---|---|---|---|---|',
]
for x in cells:
    lines.append(f"| {x['h']} | {x['M']['cagr']*100:.2f}% | {x['M']['mdd']*100:.2f}% | {x['M']['calmar']:.4f} | "
                 f"{x['dcalmar']:+.4f} | {x['p']:.4f} | {x['half'][0]:+.3f}/{x['half'][1]:+.3f} | "
                 f"{'통과' if x['pass_all'] else '미달'} |")
lines += ['', f"대표칸 h=60: **{'통과' if rep['pass_all'] else '미달'}**. 시행 458 → 461."]
(HERE / 'results.md').write_text('\n'.join(lines) + '\n')
print('\n'.join(lines))
