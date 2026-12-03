#!/usr/bin/env python3
"""C041 — 현금 다리를 USDT 대출 수익률로 바꾸면 얼마가 달라지나 (측정, 등급 없음).

사전등록: projects/coin/prereg.md §C041.
- 비교: DTB3(현행 B1) 대 Aave v3 이더리움 USDT 공급 APY
- 창: 두 계열이 겹치는 구간
- 전달: 책 CAGR 변화 ≈ 현금 비중 x Δ현금수익률 (산술 근사, 지수 재계산 아님)
"""
import csv
import json
from pathlib import Path

import numpy as np

RAW = Path('/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw')
OUT = Path(__file__).resolve().parent
LO, HI = '2023-02-13', '2026-11-30'
CASH_SHARES = [0.9477, 0.75, 0.50]


def read_cash():
    out = {}
    with open(RAW / 'cash_DTB3.csv') as fh:
        rd = csv.reader(fh)
        next(rd)
        for row in rd:
            if len(row) >= 2 and row[1].strip():
                out[row[0][:10]] = float(row[1])
    return out


def read_aave():
    out = {}
    with open(RAW / 'aave_usdt_apy.csv') as fh:
        rd = csv.reader(fh)
        next(rd)
        for row in rd:
            if len(row) >= 2 and row[1].strip():
                out[row[0][:10]] = float(row[1])
    return out


def ffill(dates, src):
    out, last = [], None
    for d in dates:
        if d in src:
            last = src[d]
        out.append(last)
    return out


def index_from_apy(apy_pct):
    eq = [1.0]
    for a in apy_pct:
        eq.append(eq[-1] * (1.0 + a / 100.0 / 365.0))
    return np.array(eq)


def main():
    dtb = read_cash()
    aav = read_aave()
    dates = sorted(d for d in aav if LO <= d <= HI)
    missed = [d for d in dates if d not in dtb]
    print('창', dates[0], '~', dates[-1], 'n =', len(dates), 'DTB3 빈 날', len(missed))
    dtb_s = ffill(dates, dtb)
    aav_s = [aav[d] for d in dates]

    eq_d = index_from_apy(dtb_s)
    eq_a = index_from_apy(aav_s)
    yrs = len(dates) / 365.25
    cagr_d = eq_d[-1] ** (1 / yrs) - 1
    cagr_a = eq_a[-1] ** (1 / yrs) - 1
    print(f'DTB3  CAGR {cagr_d*100:.2f}%  평균 {np.mean(dtb_s):.2f}%')
    print(f'Aave  CAGR {cagr_a*100:.2f}%  평균 {np.mean(aav_s):.2f}%')
    print(f'Δ {100*(cagr_a-cagr_d):+.2f}%p  연 변동 {np.std(np.diff(eq_a)/eq_a[:-1])*np.sqrt(365)*100:.2f}%')
    print('Aave 최저 APY', round(min(aav_s), 2), '최고', round(max(aav_s), 2),
          '0 아래 날', sum(1 for a in aav_s if a <= 0))

    rows = []
    for c in CASH_SHARES:
        rows.append(dict(cash_share=c, delta_book_cagr=round(c * (cagr_a - cagr_d), 6)))
        print(f'현금 비중 {c:.4f} -> 책 CAGR {c*(cagr_a-cagr_d)*100:+.2f}%p')

    res = dict(experiment='C041', kind='측정, 등급 없음(벤치마크 결정 사항)',
               window=dict(lo=dates[0], hi=dates[-1], n=len(dates), years=round(yrs, 3)),
               dtb3=dict(cagr=round(float(cagr_d), 6), mean_pct=round(float(np.mean(dtb_s)), 4)),
               aave=dict(cagr=round(float(cagr_a), 6), mean_pct=round(float(np.mean(aav_s)), 4),
                         min_pct=round(min(aav_s), 4), max_pct=round(max(aav_s), 4),
                         zero_days=int(sum(1 for a in aav_s if a <= 0))),
               pass_through=rows,
               note='Aave v3 USDT 이력이 2023-02-13부터다. 2022-05 USDT 디페그는 창 밖이다.',
               verdict='결정 사항')
    (OUT / 'result.json').write_text(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
