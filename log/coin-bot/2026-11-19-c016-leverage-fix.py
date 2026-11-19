"""진단 정정: 숏 다리 청산 위험을 '진입 후 최대 상승(run-up)'으로 다시 계산한다.
앞 계산은 전 구간 최저가 대비 최고가라 의미가 없었다(24.7배는 2020년 저점 대비).
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab')
C006 = REPO / 'projects/coin/experiments/C006'
RAW = REPO / 'data/raw'
OUT = Path(__file__).resolve().parent

sys.path.insert(0, str(C006))
import run_cross as RC  # noqa: E402


def main():
    spot = RC.coinbase()
    df = RC.build(spot)
    px = df['spot']
    r = df['ret']
    d = json.loads((OUT / '2026-11-19-c016-leverage.json').read_text())

    ret1 = px.pct_change()
    ret3 = px.pct_change(3)
    ret7 = px.pct_change(7)
    # 진입 후 3일 안에 오르는 최대폭(청산 압력의 근사)
    fwd3 = (px.shift(-3) / px - 1.0)

    liq = {}
    for m in [2, 3, 5, 10, 20]:
        thr = 1 - 1 / m          # 유지증거금 0 가정, 보수적
        liq[f'm{m}'] = dict(
            threshold=round(thr, 4),
            max_1d=round(float(ret1.max()), 4),
            max_3d=round(float(ret3.max()), 4),
            max_7d=round(float(ret7.max()), 4),
            days_1d_breach=int((ret1 > thr).sum()),
            days_3d_breach=int((ret3 > thr).sum()),
            days_7d_breach=int((ret7 > thr).sum()),
            fwd3_worst=round(float(fwd3.max()), 4),
        )
        print('isolated', m, liq[f'm{m}'])
    d['liq_fixed'] = liq

    # 연도별: 무레버 펀딩과, L배 했을 때 차입비용 차감 후
    tb = pd.read_csv(RAW / 'dtb3_fred.csv')
    tb.columns = [c.strip() for c in tb.columns]
    dc = tb.columns[0]
    tb[dc] = pd.to_datetime(tb[dc], errors='coerce')
    tb = tb.dropna(subset=[dc]).set_index(dc)
    vc = [c for c in tb.columns if c.lower() in ('dtb3', 'value', 'dtb3_value')][0]
    rate = pd.to_numeric(tb[vc], errors='coerce').reindex(r.index.union(tb.index))
    rate = rate.ffill().reindex(r.index).fillna(0.0) / 100.0 / 365.0

    yearly = {}
    for y, g in r.groupby(r.index.year):
        ry = rate.reindex(g.index)
        row = {'fund_gross_%': round(float(g.mean()) * 365 * 100, 2),
               'borrow_dtb3_%': round(float(ry.mean()) * 365 * 100, 2)}
        for L in [2, 3, 5]:
            net = L * g - (L - 1) * ry
            row[f'L{L}_net_%'] = round(float(net.mean()) * 365 * 100, 2)
            row[f'L{L}_mdd_%'] = round(float(((1 + net).cumprod() /
                                              (1 + net).cumprod().cummax() - 1).min()) * 100, 2)
        yearly[str(y)] = row
        print(y, row)
    d['yearly_leverage'] = yearly

    (OUT / '2026-11-19-c016-leverage.json').write_text(
        json.dumps(d, indent=1, ensure_ascii=False, default=float))
    print('saved')


if __name__ == '__main__':
    main()
