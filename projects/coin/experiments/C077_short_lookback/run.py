"""C077 — 알트 슬리브 모멘텀 창 7·14일 vs 28일. 사전등록 6599313.

엔진 sleeve.py 의 panels()·sleeve()·core_series() 를 그대로 쓰고 config.LOOKBACK 만 바꾼다.
판정: ΔCalmar(L−28) > 0, MDD 악화 0.5%p 이내, 20일 블록 부트스트랩 p < 0.10, 반쪽 둘 다 > 0.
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
RNG = np.random.default_rng(20261209)


def perf(r):
    r = pd.Series(r).dropna().astype(float)
    eq = (1 + r).cumprod()
    years = len(r) / ANN
    cagr = float(eq.iloc[-1] ** (1 / years) - 1)
    mdd = float((eq / eq.cummax() - 1).min())
    return dict(cagr=cagr, mdd=mdd, calmar=cagr / abs(mdd), n=len(r),
                start=str(r.index[0].date()), end=str(r.index[-1].date()),
                total=float(eq.iloc[-1]))


def _calmar_np(x):
    eq = np.cumprod(1.0 + x)
    mdd = float((eq / np.maximum.accumulate(eq) - 1).min())
    cagr = float(eq[-1] ** (ANN / len(x)) - 1)
    return cagr / abs(mdd) if mdd else np.nan


def blocks_p(a, b, n_boot=2000, blk=20, seed=20261209):
    """짝지은 블록 부트스트랩. p = P(ΔCalmar_boot <= 0)."""
    rng = np.random.default_rng(seed)
    av, bv = np.asarray(a, float), np.asarray(b, float)
    n = len(av)
    nb = int(np.ceil(n / blk))
    d = np.empty(n_boot)
    for i in range(n_boot):
        starts = rng.integers(0, n - blk, size=nb)
        idx = (starts[:, None] + np.arange(blk)[None, :]).ravel()[:n]
        d[i] = _calmar_np(av[idx]) - _calmar_np(bv[idx])
    return (float((d <= 0).mean()), float(d.mean()),
            float(np.percentile(d, 5)), float(np.percentile(d, 95)))


P = S.panels()
c, target, held, core = S.core_series()

books, sleeves = {}, {}
for L in (28, 7, 14):
    C.LOOKBACK = L
    sv, Wf, k = S.sleeve(P, C.N_SLEEVE, min_hist=60)
    idx = core.dropna().index.intersection(sv.dropna().index)
    r = (C.W_CORE * core.loc[idx] + C.W_SLEEVE * sv.loc[idx]).dropna()
    books[L] = r
    sleeves[L] = sv.loc[idx]
    print(f'L={L:3d}  책 {perf(r)["cagr"]*100:.2f}%/{perf(r)["mdd"]*100:.2f}%  '
          f'슬리브 {perf(sv.loc[idx])["cagr"]*100:.2f}%/{perf(sv.loc[idx])["mdd"]*100:.2f}%', flush=True)
C.LOOKBACK = 28

base = books[28]
common = base.index
mid = common[len(common) // 2]
cells = []
for L in (7, 14):
    r = books[L].reindex(common).dropna()
    m, b = perf(r), perf(base)
    p, dmean, lo, hi = blocks_p(r, base)
    h1 = perf(r.loc[:mid])['calmar'] - perf(base.loc[:mid])['calmar']
    h2 = perf(r.loc[mid:])['calmar'] - perf(base.loc[mid:])['calmar']
    cells.append(dict(L=L, M={k: round(v, 6) if isinstance(v, float) else v for k, v in m.items()},
                      dcalmar=round(m['calmar'] - b['calmar'], 6),
                      dcagr=round(m['cagr'] - b['cagr'], 6),
                      dmdd_pp=round((m['mdd'] - b['mdd']) * 100, 4),
                      p=round(p, 4), boot_dcalmar_mean=round(dmean, 4),
                      boot_ci=[round(lo, 4), round(hi, 4)],
                      half=[round(h1, 4), round(h2, 4)]))
    ok = (m['calmar'] - b['calmar'] > 0 and (m['mdd'] - b['mdd']) * 100 <= 0.5
          and p < 0.10 and h1 > 0 and h2 > 0)
    cells[-1]['pass_all'] = bool(ok)
    print(f'L={L} ΔCalmar {cells[-1]["dcalmar"]:+.4f} p {p:.3f} 반쪽 {h1:+.3f}/{h2:+.3f} → {ok}', flush=True)

rep = [c for c in cells if c['L'] == 7][0]
res = dict(experiment='C077', prereg='6599313', kind='measurement', grade=None,
           window=[str(common[0].date()), str(common[-1].date())], n_days=int(len(common)),
           half=str(mid.date()), representative='L=7',
           baseline={k: round(v, 6) if isinstance(v, float) else v for k, v in perf(base).items()},
           cells=cells, any_pass=bool(any(c['pass_all'] for c in cells)),
           verdict='pass' if rep['pass_all'] else 'fail',
           trials_from=456, trials_to=458)
(HERE / 'result.json').write_text(json.dumps(res, ensure_ascii=False, indent=2))

b = res['baseline']
lines = [
    '# C077 결과 — 알트 슬리브 모멘텀 창 7·14일',
    '',
    f"- 창: {common[0].date()} ~ {common[-1].date()} ({len(common)}일). **창 끝 {common[-1].date()}.** 반쪽 경계 {mid.date()}.",
    f"- 대조 L=28: {b['cagr']*100:.2f}% / {b['mdd']*100:.2f}% / Calmar {b['calmar']:.4f}.",
    '',
    '| L | CAGR | MDD | Calmar | ΔCalmar | p | 반쪽 | 판정 |',
    '|---|---|---|---|---|---|---|---|',
]
for c in cells:
    lines.append(f"| {c['L']} | {c['M']['cagr']*100:.2f}% | {c['M']['mdd']*100:.2f}% | {c['M']['calmar']:.4f} | "
                 f"{c['dcalmar']:+.4f} | {c['p']:.4f} | {c['half'][0]:+.3f}/{c['half'][1]:+.3f} | "
                 f"{'통과' if c['pass_all'] else '미달'} |")
lines += ['', f"대표칸 L=7: **{'통과' if rep['pass_all'] else '미달'}**. 시행 456 → 458."]
(HERE / 'results.md').write_text('\n'.join(lines) + '\n')
print('\n'.join(lines))
