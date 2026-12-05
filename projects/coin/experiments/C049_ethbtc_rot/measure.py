#!/usr/bin/env python3
"""C049 — ETH/BTC 비율 추세 회전이 50/50 고정을 이기는가 (측정).

사전등록: projects/coin/prereg.md §C049 (커밋 526b058, 문구 정정 7e348ca).
- R_t = ETH/BTC 종가비, g = ln(R_{t-1}/R_{t-1-L}), sigma = 같은 창 일별 로그수익 표준편차
- f = clip(g/(sigma*sqrt(L)), -2, 2), w_ETH = clip(0.5+0.25f, 0, 1), w_BTC = 1-w_ETH
- 1일 지연, 비용 |dw| 1단위당 8bp (두 다리 각 4bp)
- 대조군: w_ETH = 0.5 상수, 같은 비용 규칙(드리프트 반영)
- 판정: dCalmar >= 0.30, p<.10, 반쪽 부호 일치, MDD 악화 1.0%p 이내
"""
import csv
import hashlib
import json
import math
from pathlib import Path

import numpy as np

RAW = Path('/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw')
HERE = Path(__file__).resolve().parent
FILES = {'BTC': 'spot_btcusdt_binance_1d.csv',
         'ETH': 'spot_ethusdt_binance_1d.csv'}
CASH = 'cash_DTB3.csv'
LS = [20, 60, 120]
PRIMARY_L = 60
COST = 0.0008
BLOCK, BOOT, SEED = 20, 5000, 20261205
DELTA_MIN, P_MAX, MDD_GAP = 0.30, 0.10, 0.01


def read_close(path):
    out = {}
    with open(path) as fh:
        for x in csv.DictReader(fh):
            out[x['date'][:10]] = float(x['close'])
    return out


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def perf(rets):
    r = np.asarray(rets, dtype=float)
    eq = np.cumprod(1.0 + r)
    years = len(r) / 365.25
    cagr = eq[-1] ** (1.0 / years) - 1.0 if eq[-1] > 0 else -1.0
    peak = np.maximum.accumulate(np.concatenate([[1.0], eq]))[1:]
    mdd = float((eq / peak - 1.0).min())
    return dict(cagr=float(cagr), mdd=mdd, calmar=float(cagr / abs(mdd)) if mdd < 0 else float('inf'))


def build(p_b, p_e, L):
    """날짜별 목표 w_ETH. 워밍업 구간은 nan."""
    R = p_e / p_b
    dR = np.full(len(R), np.nan)
    dR[1:] = np.log(R[1:] / R[:-1])
    w = np.full(len(R), np.nan)
    for i in range(L + 1, len(R)):
        g = math.log(R[i - 1] / R[i - 1 - L])
        seg = dR[i - L:i]
        s = float(np.std(seg, ddof=1))
        if not np.isfinite(s) or s <= 0:
            continue
        f = max(-2.0, min(2.0, g / (s * math.sqrt(L))))
        w[i] = max(0.0, min(1.0, 0.5 + 0.25 * f))
    return w


def run_book(w_tgt, r_b, r_e, start, end):
    """드리프트 반영 일별 책 수익. w_tgt[i] 는 i일 수익에 쓰는 목표 비중(i일 종가 확정)."""
    nav = 1.0
    wa = w_tgt[start]
    rets = []
    for i in range(start, end):
        tgt = w_tgt[i]
        cost = COST * abs(tgt - wa)
        r = tgt * r_e[i] + (1.0 - tgt) * r_b[i] - cost
        nav *= (1.0 + r)
        rets.append(r)
        num = tgt * (1.0 + r_e[i])
        den = num + (1.0 - tgt) * (1.0 + r_b[i])
        wa = num / den if den > 0 else tgt
    return np.array(rets)


def block_boot_delta(rs, rc, block=BLOCK, n=BOOT, seed=SEED):
    """전략·대조군을 같은 블록으로 재표본해 dCalmar 분포를 만든다."""
    rng = np.random.default_rng(seed)
    m = len(rs)
    nb = int(np.ceil(m / block))
    out = np.empty(n)
    for k in range(n):
        starts = rng.integers(0, m, nb)
        idx = np.concatenate([(s + np.arange(block)) % m for s in starts])[:m]
        a = perf(rs[idx])
        b = perf(rc[idx])
        out[k] = a['calmar'] - b['calmar']
    return out


def main():
    btc = read_close(RAW / FILES['BTC'])
    eth = read_close(RAW / FILES['ETH'])
    dates = sorted(set(btc) & set(eth))
    n = len(dates)
    pb = np.array([btc[d] for d in dates])
    pe = np.array([eth[d] for d in dates])
    r_b = np.full(n, np.nan)
    r_e = np.full(n, np.nan)
    r_b[1:] = pb[1:] / pb[:-1] - 1.0
    r_e[1:] = pe[1:] / pe[:-1] - 1.0
    print(f'자료 {dates[0]} ~ {dates[-1]}, {n}일')

    # 공통 평가 창: 가장 긴 워밍업(L=120)이 끝난 뒤부터
    start = max(LS) + 1
    end = n
    print(f'공통 평가 창 {dates[start]} ~ {dates[end-1]}, {end-start}일')

    # 대조군 50/50
    w_ctl = np.full(n, 0.5)
    rc = run_book(w_ctl, r_b, r_e, start, end)

    # 벤치마크
    bh_btc = perf(r_b[start:end])
    bh_eth = perf(r_e[start:end])
    ctl = perf(rc)

    rows = []
    for L in LS:
        w = build(pb, pe, L)
        w_use = np.where(np.isfinite(w), w, 0.5)
        rs = run_book(w_use, r_b, r_e, start, end)
        st = perf(rs)
        d = st['calmar'] - ctl['calmar']

        boot = block_boot_delta(rs, rc)
        p = float((boot <= 0).mean())

        mid = (end - start) // 2
        d1 = perf(rs[:mid])['calmar'] - perf(rc[:mid])['calmar']
        d2 = perf(rs[mid:])['calmar'] - perf(rc[mid:])['calmar']

        dw = np.abs(np.diff(w_use[start:end]))
        row = dict(
            L=L, start=dates[start], end=dates[end - 1], n_days=int(end - start),
            cagr=st['cagr'], mdd=st['mdd'], calmar=st['calmar'],
            control=dict(cagr=ctl['cagr'], mdd=ctl['mdd'], calmar=ctl['calmar']),
            delta_calmar=float(d), p_delta_le_0=p,
            half=dict(d1=float(d1), d2=float(d2)),
            mean_w=float(w_use[start:end].mean()),
            min_w=float(w_use[start:end].min()),
            max_w=float(w_use[start:end].max()),
            turnover_y=float(dw.sum() / ((end - start) / 365.25)),
            pass_=dict(a=bool(d >= DELTA_MIN), b=bool(p < P_MAX),
                       c=bool((d1 > 0) == (d2 > 0) and d1 != 0),
                       d=bool(st['mdd'] >= ctl['mdd'] - MDD_GAP)),
        )
        row['all_pass'] = all(row['pass_'].values())
        rows.append(row)
        print(f'L={L:3d} CAGR {st["cagr"]*100:6.2f}% MDD {st["mdd"]*100:7.2f}% '
              f'Calmar {st["calmar"]:.3f} | d {d:+.3f} p {p:.4f} | 반쪽 {d1:+.3f}/{d2:+.3f} '
              f'| 평균w {row["mean_w"]:.3f} 회전 {row["turnover_y"]:.1f}')

    prim = next(r for r in rows if r['L'] == PRIMARY_L)
    verdict = '통과' if prim['all_pass'] else '미달'

    out = dict(
        experiment='C049', kind='측정, 등급 없음', prereg='526b058',
        window=dict(lo=dates[start], hi=dates[end - 1], n=int(end - start),
                    data_lo=dates[0], data_hi=dates[-1], data_n=n),
        cost_bp=8, cost_rule='|dw| 1단위당 8bp, 두 다리 각 4bp',
        control='w_ETH=0.5 상수, 매일 리밸런스, 같은 비용 규칙',
        grid=LS, primary_L=PRIMARY_L,
        gate=dict(delta_min=DELTA_MIN, p_max=P_MAX, mdd_gap=MDD_GAP,
                  boot=BOOT, block=BLOCK, seed=SEED),
        benchmarks=dict(B0_BTC=bh_btc, B2_ETH=bh_eth),
        rows=rows, verdict=verdict,
        data_hashes={f: sha256(RAW / f) for f in list(FILES.values()) + [CASH]},
    )
    (HERE / 'result.json').write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
    print('verdict', verdict)
    return out


if __name__ == '__main__':
    main()
