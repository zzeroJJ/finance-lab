"""C026 — R0131·C005 고정 비중 혼합 (측정, 등급 없음).

사전등록: projects/coin/prereg.md ## C026 (커밋 408186c, 실행 전 push).
창: 2020-04-13 ~ 2026-10-31. 월말 목표 복원, 레버리지 없음.
판정: w>0 중 MDD >= -10% 이고 CAGR >= C005 + 5%p 인 조합이 있는가. 반쪽 유지율 0.60.
산출: result.json, results.md

pandas·numpy는 이 시점 메모리 상한 때문에 import가 멈춰서 표준 라이브러리로 계산한다
(experiments/common/pure_lib.py). C005 재구성이 공표값과 맞는지 먼저 확인한다.
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
import pure_lib as pl

OUT = Path(__file__).resolve().parent
LO = '2020-04-13'
HI = '2026-10-31'
WEIGHTS = [0.0, 0.1, 0.2, 0.3, 0.5, 1.0]


def read_r0131():
    out = {}
    with open(pl.ROOT / 'log' / 'coin-bot' / '2026-11-19-r0131-daily.csv') as fh:
        rd = csv.reader(fh)
        next(rd)
        for row in rd:
            if len(row) < 2:
                continue
            out[row[0][:10]] = float(row[1])
    return out


def mix(ra, rb, w, dates, w_start=None):
    """월말 목표 복원. 두 슬리브를 따로 굴려 정확히 계산.

    첫날부터 목표 비중이다(초기값을 0.2로 두면 첫 달이 오염된다).
    """
    w_start = w if w_start is None else w_start
    va, vb = w_start, 1.0 - w_start
    out, prev_month = {}, dates[0][:7]
    for i, d in enumerate(dates):
        before = va + vb
        va *= (1.0 + ra[d])
        vb *= (1.0 + rb[d])
        after = va + vb
        out[d] = after / before - 1.0
        nxt = dates[i + 1][:7] if i + 1 < len(dates) else None
        if nxt is not None and nxt != prev_month:
            va, vb = w * after, (1 - w) * after
            prev_month = nxt
    return out


def main():
    r131_all = read_r0131()
    c005_all = pl.carry_series('btcusdt')

    # 자기 점검: C005 전체 창이 공표값 12.17%/−2.33%와 맞는가
    chk = pl.perf(c005_all)
    ok = abs(chk['cagr'] - 0.121656) <= 0.0005 and abs(chk['mdd'] + 0.023325) <= 0.0005
    print('C005 재구성', round(chk['cagr'] * 100, 3), round(chk['mdd'] * 100, 3), 'ok', ok)

    dates = sorted(set(r131_all) & set(c005_all) & {d for d in r131_all if LO <= d <= HI})
    ra = {d: r131_all[d] for d in dates}
    rb = {d: c005_all[d] for d in dates}
    print('창', dates[0], '~', dates[-1], 'n =', len(dates))

    # 상관 (일별·월별)
    xs, ys = [ra[d] for d in dates], [rb[d] for d in dates]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (len(xs) - 1)
    corr_d = cov / (pl.std_ddof1(xs) * pl.std_ddof1(ys))
    months = {}
    for d in dates:
        months.setdefault(d[:7], []).append(d)
    mxa, mxb = [], []
    for m, ds in sorted(months.items()):
        ea = eb = 1.0
        for d in ds:
            ea *= 1 + ra[d]
            eb *= 1 + rb[d]
        mxa.append(ea - 1)
        mxb.append(eb - 1)
    ma, mb = sum(mxa) / len(mxa), sum(mxb) / len(mxb)
    cv = sum((x - ma) * (y - mb) for x, y in zip(mxa, mxb)) / (len(mxa) - 1)
    corr_m = cv / (pl.std_ddof1(mxa) * pl.std_ddof1(mxb))

    base_c = pl.perf(rb)
    base_r = pl.perf(ra)
    gate_cagr = base_c['cagr'] + 0.05

    series, rows = {}, []
    for w in WEIGHTS:
        r = mix(ra, rb, w, dates)
        p = pl.perf(r)
        series[w] = r
        rows.append(dict(w=w, cagr=round(p['cagr'], 6), mdd=round(p['mdd'], 6),
                         n=p['n'], years=p['years'],
                         cagr_gap_vs_c005=round(p['cagr'] - base_c['cagr'], 6),
                         pass_mdd=bool(p['mdd'] >= -0.10),
                         pass_cagr=bool(p['cagr'] >= gate_cagr),
                         vol=round(pl.std_ddof1(list(r.values())) * (pl.ANN ** 0.5), 6)))

    hit = [r['w'] for r in rows if r['w'] > 0 and r['pass_mdd'] and r['pass_cagr']]

    # 반쪽 분할 (창 중앙일)
    mid = dates[len(dates) // 2]
    ha = {d: ra[d] for d in dates if d < mid}
    hb = {d: rb[d] for d in dates if d < mid}
    la = {d: ra[d] for d in dates if d >= mid}
    lb = {d: rb[d] for d in dates if d >= mid}
    gh1 = pl.perf(hb)['cagr'] + 0.05
    gh2 = pl.perf(lb)['cagr'] + 0.05
    halves, pass1, pass2 = {}, [], []
    for w in WEIGHTS:
        p1 = pl.perf(mix(ha, hb, w, sorted(ha)))
        p2 = pl.perf(mix(la, lb, w, sorted(la)))
        halves[str(w)] = dict(split=mid, h1=dict(cagr=round(p1['cagr'], 6), mdd=round(p1['mdd'], 6)),
                              h2=dict(cagr=round(p2['cagr'], 6), mdd=round(p2['mdd'], 6)))
        if w > 0 and p1['mdd'] >= -0.10 and p1['cagr'] >= gh1:
            pass1.append(str(w))
        if w > 0 and p2['mdd'] >= -0.10 and p2['cagr'] >= gh2:
            pass2.append(str(w))
    inter = [w for w in pass1 if w in pass2]
    keep_rate = len(inter) / len(pass1) if pass1 else 0.0

    spot = pl.read_spot('btcusdt')
    sdates = [d for d in dates]
    b0ret = {}
    prev = None
    for d in sdates:
        if d in spot:
            if prev is not None:
                b0ret[d] = spot[d] / prev - 1
            prev = spot[d]
    b0 = pl.perf(b0ret)
    cash = pl.cash_on(sdates)
    b1 = pl.perf({d: cash[d] for d in sdates})

    res = dict(experiment='C026', kind='측정, 등급 없음', prereg='408186c',
               engine='표준 라이브러리(pandas·numpy 미사용, 메모리 상한 때문)',
               window=dict(lo=dates[0], hi=dates[-1], n=len(dates)),
               rebal='월말 목표 복원, 월중 표류(정확 계산)',
               corr=dict(daily=round(corr_d, 4), monthly=round(corr_m, 4)),
               base=dict(c005=dict(cagr=round(base_c['cagr'], 6), mdd=round(base_c['mdd'], 6),
                                   n=base_c['n'], years=base_c['years']),
                         r0131=dict(cagr=round(base_r['cagr'], 6), mdd=round(base_r['mdd'], 6),
                                    n=base_r['n'], years=base_r['years']),
                         b0_btc=dict(cagr=round(b0['cagr'], 6), mdd=round(b0['mdd'], 6)),
                         b1_cash=dict(cagr=round(b1['cagr'], 6), mdd=round(b1['mdd'], 6))),
               gate=dict(mdd_min=-0.10, cagr_min=round(gate_cagr, 6),
                         cagr_min_pct=round(gate_cagr * 100, 2), keep_min=0.60),
               rebuild_check=dict(c005_cagr=round(chk['cagr'], 6), c005_mdd=round(chk['mdd'], 6),
                                  ok=bool(ok)),
               rows=rows, halves=halves,
               verdict=dict(hit=hit, judged=bool(hit), pass_half1=pass1, pass_half2=pass2,
                            keep_rate=round(keep_rate, 3), keep_ok=bool(keep_rate >= 0.60)))

    pl.write_json(OUT / 'result.json', res)

    print(f"{'w':>4} {'CAGR':>7} {'MDD':>7} {'갭':>7}  조건")
    for r in rows:
        print(f"{r['w']:>4.1f} {r['cagr']*100:7.2f} {r['mdd']*100:7.2f} "
              f"{r['cagr_gap_vs_c005']*100:+7.2f}  "
              f"{'MDD ' if r['pass_mdd'] else '    '}{'CAGR' if r['pass_cagr'] else ''}")
    print('C005', round(base_c['cagr'] * 100, 2), round(base_c['mdd'] * 100, 2))
    print('R0131', round(base_r['cagr'] * 100, 2), round(base_r['mdd'] * 100, 2))
    print('B0', round(b0['cagr'] * 100, 2), round(b0['mdd'] * 100, 2),
          '| B1', round(b1['cagr'] * 100, 2), round(b1['mdd'] * 100, 2))
    print('상관 일별', round(corr_d, 3), '월별', round(corr_m, 3))
    print('판정 통과', hit, '| 반쪽', pass1, pass2, '유지', round(keep_rate, 3))


if __name__ == '__main__':
    main()
