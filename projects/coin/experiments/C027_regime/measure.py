"""C027 — 펀딩 얇은 구간 회피 (BTC 델타중립 북 타이밍).

사전등록: projects/coin/prereg.md ## C027 (커밋 408186c, 실행 전 push).
발동 정의: f_t = 최근 7일 일별 펀딩 합의 연율, e_t = clip(f_t/0.05, 0, 1).
          수익 = e_{t-1}·캐리 + (1−e_{t-1})·현금.
판정: C005 대비 ΔCAGR > 0 그리고 ΔMDD > 0, 블록 부트스트랩 p < 0.10, 반쪽 두 쪽 같은 부호.
창: 2020-01-02 ~ 2026-10-31. 문턱 5%, 스무딩 7일 고정.

pandas·numpy는 메모리 상한 때문에 쓰지 않는다(experiments/common/pure_lib.py).
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
import pure_lib as pl

OUT = Path(__file__).resolve().parent
THETA = 0.05
SMOOTH = 7
BLOCK = 60
B = 10000
SEEDS = [20261123, 20261124, 20261125, 20261126, 20261127]


def build():
    carry = pl.carry_series('btcusdt')
    fr = pl.read_fr('BTCUSDT')
    dates = sorted(carry)
    cash = pl.cash_on(dates)
    fsum = []
    # 7일 합(당일 포함) -> 연율
    for i, d in enumerate(dates):
        window = dates[max(0, i - SMOOTH + 1):i + 1]
        if len(window) < SMOOTH:
            fsum.append(0.0)
        else:
            fsum.append(sum(fr.get(x, 0.0) for x in window) * pl.ANN)
    e = [min(1.0, max(0.0, f / THETA)) for f in fsum]
    expo = {}
    over = {}
    for i, d in enumerate(dates):
        e_prev = e[i - 1] if i > 0 else e[i]
        expo[d] = e_prev
        over[d] = e_prev * carry[d] + (1.0 - e_prev) * cash[d]
    return dates, carry, over, expo, fsum, cash


def cagr_mdd(rets, idx):
    eq, peak, mdd = 1.0, 1.0, 0.0
    for i in idx:
        eq *= (1.0 + rets[i])
        if eq > peak:
            peak = eq
        dd = eq / peak - 1.0
        if dd < mdd:
            mdd = dd
    return eq ** (pl.ANN / len(idx)) - 1.0, mdd


def circular_blocks(n, block, rng):
    out = []
    nb = (n + block - 1) // block
    for _ in range(nb):
        s = rng.randrange(n)
        for k in range(block):
            out.append((s + k) % n)
    return out[:n]


def main():
    dates, carry, over, expo, fsum, cash = build()
    n = len(dates)
    base = [carry[d] for d in dates]
    ovr = [over[d] for d in dates]
    exp = [expo[d] for d in dates]

    cb, mb = cagr_mdd(base, range(n))
    co, mo = cagr_mdd(ovr, range(n))
    d_cagr, d_mdd = co - cb, mo - mb

    print('창', dates[0], '~', dates[-1], 'n =', n)
    print(f'C005     CAGR {cb*100:7.2f}  MDD {mb*100:7.2f}')
    print(f'회피     CAGR {co*100:7.2f}  MDD {mo*100:7.2f}')
    print(f'차이    dCAGR {d_cagr*100:+7.2f}  dMDD {d_mdd*100:+7.2f}')
    print('노출 평균', round(sum(exp) / n, 3), '| e=0 일수', sum(1 for x in exp if x == 0),
          '| e=1 일수', sum(1 for x in exp if x >= 1))

    # 블록 부트스트랩 (짝지은 수익)
    ps, pm = [], []
    for seed in SEEDS:
        rng = random.Random(seed)
        pc = pmdd = 0
        for _ in range(B):
            idx = circular_blocks(n, BLOCK, rng)
            bc, bm = cagr_mdd(base, idx)
            oc, om = cagr_mdd(ovr, idx)
            if oc - bc <= 0:
                pc += 1
            if om - bm <= 0:
                pmdd += 1
        ps.append(pc / B)
        pm.append(pmdd / B)
        print('seed', seed, 'p(dCAGR<=0)', round(pc / B, 4), 'p(dMDD<=0)', round(pmdd / B, 4))
    p_cagr = sum(ps) / len(ps)
    p_mdd = sum(pm) / len(pm)

    # 반쪽 분할
    mid = n // 2
    c1, m1 = cagr_mdd(base, range(0, mid))
    o1, n1 = cagr_mdd(ovr, range(0, mid))
    c2, m2 = cagr_mdd(base, range(mid, n))
    o2, n2 = cagr_mdd(ovr, range(mid, n))
    h1 = dict(cagr_base=c1, mdd_base=m1, cagr_over=o1, mdd_over=n1,
              d_cagr=o1 - c1, d_mdd=n1 - m1)
    h2 = dict(cagr_base=c2, mdd_base=m2, cagr_over=o2, mdd_over=n2,
              d_cagr=o2 - c2, d_mdd=n2 - m2)
    same_sign = ((h1['d_cagr'] > 0 and h2['d_cagr'] > 0) or
                 (h1['d_cagr'] < 0 and h2['d_cagr'] < 0)) and \
                ((h1['d_mdd'] > 0 and h2['d_mdd'] > 0) or
                 (h1['d_mdd'] < 0 and h2['d_mdd'] < 0))

    verdict = dict(d_cagr=round(d_cagr, 6), d_mdd=round(d_mdd, 6),
                   p_cagr=round(p_cagr, 4), p_mdd=round(p_mdd, 4),
                   pass_cagr=bool(d_cagr > 0 and p_cagr < 0.10),
                   pass_mdd=bool(d_mdd > 0),
                   halves_same_sign=bool(same_sign),
                   judged=bool(d_cagr > 0 and d_mdd > 0 and p_cagr < 0.10 and same_sign))

    res = dict(experiment='C027', prereg='408186c',
               engine='표준 라이브러리(pandas·numpy 미사용, 메모리 상한 때문)',
               window=dict(lo=dates[0], hi=dates[-1], n=n),
               rule=dict(theta=THETA, smooth_days=SMOOTH, clip='[0,1]', lag_days=1,
                         exposure_mean=round(sum(exp) / n, 4),
                         zero_days=int(sum(1 for x in exp if x == 0)),
                         full_days=int(sum(1 for x in exp if x >= 1))),
               base=dict(cagr=round(cb, 6), mdd=round(mb, 6), n=n),
               overlay=dict(cagr=round(co, 6), mdd=round(mo, 6), n=n),
               bootstrap=dict(block=BLOCK, reps=B, seeds=SEEDS, p_list_cagr=ps, p_list_mdd=pm),
               halves=dict(split=dates[mid], h1=h1, h2=h2),
               verdict=verdict)
    pl.write_json(OUT / 'result.json', res)

    print('p(dCAGR<=0) 평균', round(p_cagr, 4), '| p(dMDD<=0) 평균', round(p_mdd, 4))
    print('전반 dCAGR', round(h1['d_cagr'] * 100, 2), 'dMDD', round(h1['d_mdd'] * 100, 2))
    print('후반 dCAGR', round(h2['d_cagr'] * 100, 2), 'dMDD', round(h2['d_mdd'] * 100, 2))
    print('부호 일치', same_sign, '| 판정', verdict['judged'])


if __name__ == '__main__':
    main()
