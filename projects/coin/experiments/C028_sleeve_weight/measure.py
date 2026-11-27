"""C028 — R0131 알트 슬리브 비중 민감도와 최적 w (측정, 등급 없음).

사전등록: projects/coin/prereg.md ## C028 (커밋 0354c04, 실행 전 push).

  r_t(w) = (1-w)*r_core,t + w*r_sleeve,t   (날짜별 고정 비중, 매일 복원)
  core    = (r_R0131 - 0.20*r_sleeve)/0.80  (공표 계열 역산, 검산 필수)

판정: w* = argmax Calmar. (a) Calmar(w*) >= Calmar(0.20)+0.05
      (b) 블록 부트스트랩 2,000회(블록 20일, 시드 20261127) p(dCalmar<=0) < .05
      (c) 반쪽 분할 두 창의 w* 가 각각 w* +-0.10
산출: result.json, results.md 의 표
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = next(q for q in Path(__file__).resolve().parents
            if (q / 'projects' / 'coin').is_dir() and (q / 'data' / 'raw').exists())
OUT = Path(__file__).resolve().parent
ANN = 365.0
GRID = [round(0.05 * i, 2) for i in range(13)]
W0 = 0.20
BLOCK = 20
NBOOT = 2000
SEED = 20261127


def perf(r):
    r = pd.Series(r).dropna().astype(float)
    eq = (1 + r).cumprod()
    years = len(r) / ANN
    cagr = float(eq.iloc[-1] ** (1 / years) - 1)
    mdd = float((eq / eq.cummax() - 1).min())
    return dict(cagr=cagr, mdd=mdd, calmar=float(cagr / abs(mdd)) if mdd else float('nan'),
                n=int(len(r)), years=round(years, 2))


def mix(core, sleeve, w):
    return (1 - w) * core + w * sleeve


def calmar_of(core, sleeve, w):
    r = mix(core, sleeve, w)
    p = perf(r)
    return p['calmar']


def boot_delta(core, sleeve, w_star, w0, rng):
    """짝지은 블록 부트스트랩. dCalmar = Calmar(w*) - Calmar(w0)."""
    x = core.values
    y = sleeve.values
    n = len(x)
    out = np.empty(NBOOT)
    nb = int(np.ceil(n / BLOCK))
    for b in range(NBOOT):
        starts = rng.integers(0, n - BLOCK + 1, nb)
        idx = np.concatenate([np.arange(s, s + BLOCK) for s in starts])[:n]
        cx = pd.Series(x[idx]).reset_index(drop=True)
        sy = pd.Series(y[idx]).reset_index(drop=True)
        out[b] = calmar_of(cx, sy, w_star) - calmar_of(cx, sy, w0)
    return out


def main():
    r_pub = pd.read_csv(ROOT / 'log' / 'coin-bot' / '2026-11-19-r0131-daily.csv',
                        index_col=0, parse_dates=True).iloc[:, 0].astype(float)
    sl = pd.read_csv(ROOT / 'projects' / 'coin' / 'code' / 'sleeve' / 'r3_ret.csv',
                     parse_dates=['date']).set_index('date')['ret'].astype(float)
    idx = r_pub.index.intersection(sl.index)
    r_pub, sl = r_pub.loc[idx], sl.loc[idx]

    core = (r_pub - W0 * sl) / (1 - W0)

    # 검산: 공표 계열이 0.8/0.2 선형 혼합인가
    back = mix(core, sl, W0)
    chk_pub, chk_back = perf(r_pub), perf(back)
    ok = bool(abs(chk_pub['cagr'] - chk_back['cagr']) < 1e-12
              and abs(chk_pub['mdd'] - chk_back['mdd']) < 1e-12)
    print('검산 공표 %.4f/%.4f  역산 %.4f/%.4f  ok %s'
          % (chk_pub['cagr'] * 100, chk_pub['mdd'] * 100,
             chk_back['cagr'] * 100, chk_back['mdd'] * 100, ok))
    print('창 %s ~ %s  n=%d  core 상관 %.3f'
          % (idx[0].date(), idx[-1].date(), len(idx), float(core.corr(sl))))

    rows = []
    for w in GRID:
        p = perf(mix(core, sl, w))
        rows.append(dict(w=w, cagr=round(p['cagr'], 6), mdd=round(p['mdd'], 6),
                         calmar=round(p['calmar'], 4), n=p['n'],
                         vol=round(float(mix(core, sl, w).std(ddof=1) * np.sqrt(ANN)), 4)))
    w_star = max(rows, key=lambda d: d['calmar'])['w']
    base = next(d for d in rows if abs(d['w'] - W0) < 1e-9)
    peak = next(d for d in rows if abs(d['w'] - w_star) < 1e-9)
    d_calmar = peak['calmar'] - base['calmar']

    rng = np.random.default_rng(SEED)
    bd = boot_delta(core, sl, w_star, W0, rng)
    p_boot = float((bd <= 0).mean())
    ci = [float(np.quantile(bd, 0.025)), float(np.quantile(bd, 0.975))]

    # 반쪽 분할
    mid = idx[len(idx) // 2]
    halves = {}
    for tag, sub in (('h1', idx[idx < mid]), ('h2', idx[idx >= mid])):
        c2, s2 = core.loc[sub], sl.loc[sub]
        rr = [dict(w=w, calmar=calmar_of(c2, s2, w)) for w in GRID]
        halves[tag] = dict(window=[str(sub[0].date()), str(sub[-1].date())],
                           n=int(len(sub)), w_star=max(rr, key=lambda d: d['calmar'])['w'],
                           curve={str(d['w']): round(d['calmar'], 4) for d in rr})

    cond_a = bool(d_calmar >= 0.05)
    cond_b = bool(p_boot < 0.05)
    cond_c = bool(all(abs(halves[t]['w_star'] - w_star) <= 0.10 for t in ('h1', 'h2')))
    verdict = '채택' if (cond_a and cond_b and cond_c) else '접음(0.20 유지)'

    print('w* %.2f  Calmar %.3f (0.20: %.3f)  dCalmar %+.3f'
          % (w_star, peak['calmar'], base['calmar'], d_calmar))
    print('p(dCalmar<=0) %.4f  CI [%.3f, %.3f]' % (p_boot, ci[0], ci[1]))
    print('반쪽 w* h1 %.2f h2 %.2f' % (halves['h1']['w_star'], halves['h2']['w_star']))
    print('조건 a %s b %s c %s -> %s' % (cond_a, cond_b, cond_c, verdict))

    res = dict(experiment='C028_sleeve_weight', grade=None, window=[str(idx[0].date()), str(idx[-1].date())],
               n=int(len(idx)), check=dict(pub=[round(chk_pub['cagr'], 6), round(chk_pub['mdd'], 6)],
                                           rebuilt=[round(chk_back['cagr'], 6), round(chk_back['mdd'], 6)],
                                           ok=ok),
               core=[round(perf(core)['cagr'], 6), round(perf(core)['mdd'], 6)],
               sleeve=[round(perf(sl)['cagr'], 6), round(perf(sl)['mdd'], 6)],
               grid=GRID, rows=rows, w_star=w_star, w_pub=W0,
               d_calmar=round(d_calmar, 4), p_boot=p_boot, boot_ci=ci, boot_reps=NBOOT,
               block=BLOCK, seed=SEED, halves=halves,
               conditions=dict(a=cond_a, b=cond_b, c=cond_c),
               verdict=verdict, purge='등급 없음, 누적 시행 311 유지, 원장 패밀리 기재 없음',
               note='R0003 원 저장소 FAIL, UM 패널 상폐 20종목 부재로 슬리브 편향 상방. w*는 상한으로 읽는다.')
    (OUT / 'result.json').write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding='utf-8')

    lines = ['| w | CAGR% | MDD% | Calmar |', '|---|---|---|---|']
    for d in rows:
        mark = ' ←' if d['w'] == w_star else (' (공표)' if abs(d['w'] - W0) < 1e-9 else '')
        lines.append('| %.2f | %.2f | %.2f | %.2f%s |' % (d['w'], d['cagr'] * 100,
                                                          d['mdd'] * 100, d['calmar'], mark))
    (OUT / 'table.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('저장 result.json, table.md')


if __name__ == '__main__':
    main()
