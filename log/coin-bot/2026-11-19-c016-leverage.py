"""진단: C006 델타중립 캐리에 레버리지를 걸면 어떻게 되는가. 등급 없음(새 신호 시험이 아니다).

계산:
  1) 무레버 일별 순수익 r (run_cross.build, Coinbase 현물 + Binance UM 숏, 왕복 1.5bp)
  2) L배: 자본 대비 수익 = L*r - (L-1)*차입비용. 차입비용은 DTB3(3개월 T-bill) + 스프레드 가정.
  3) MDD, 최악일, 차입비용 0/DTB3/DTB3+3% 세 가지
  4) 숏 다리 청산 위험: 격리 5배·10배 가정에서 가격 상승이 유지증거금을 뚫는 날 수
  5) 펀딩 부호: 음수 날 비율, 최장 연속, 음수 누적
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


def perf(r):
    eq = (1 + r).cumprod()
    mdd = float((eq / eq.cummax() - 1).min())
    n_days = len(r)
    yrs = n_days / 365.0
    cagr = float(eq.iloc[-1] ** (1 / yrs) - 1)
    sr = float(r.mean() / r.std(ddof=1) * np.sqrt(365))
    return dict(sr=sr, cagr=cagr, mdd=mdd, worst=float(r.min()), n=int(n_days))


def main():
    spot = RC.coinbase()
    df = RC.build(spot)
    r = df['ret'] if 'ret' in df.columns else df.iloc[:, -1]
    r = r.dropna()
    print('window', r.index.min().date(), r.index.max().date(), len(r))

    tb = pd.read_csv(RAW / 'dtb3_fred.csv')
    tb.columns = [c.strip() for c in tb.columns]
    datecol = tb.columns[0]
    tb[datecol] = pd.to_datetime(tb[datecol], errors='coerce')
    tb = tb.dropna(subset=[datecol]).set_index(datecol)
    valcol = [c for c in tb.columns if c.lower() in ('dtb3', 'value', 'dtb3_value')][0]
    rate = pd.to_numeric(tb[valcol], errors='coerce').reindex(r.index.union(tb.index))
    rate = rate.ffill().reindex(r.index) / 100.0 / 365.0
    rate = rate.fillna(0.0)
    print('borrow rate mean', round(float(rate.mean()) * 365 * 100, 2), '%/yr')

    out = {'window': [str(r.index.min().date()), str(r.index.max().date())], 'n': int(len(r))}
    for spread, tag in [(0.0, 'dtb3'), (0.03, 'dtb3+3'), (0.06, 'dtb3+6')]:
        for L in [1.0, 2.0, 3.0, 5.0, 10.0]:
            rl = L * r - (L - 1) * (rate + spread / 365.0)
            out[f'L{L}_{tag}'] = perf(rl)
            print(f'L={L:>4} {tag:8s}', {k: (round(v, 4) if isinstance(v, float) else v)
                                          for k, v in out[f'L{L}_{tag}'].items()})

    # 숏 다리 청산: 격리 m배, 유지증거금 1/m 가정. 가격이 (1 - 1/m) 이상 오르면 청산.
    px = df['spot'] if 'spot' in df.columns else spot.reindex(r.index)
    run_max = px / px.cummin() - 1.0
    liq = {}
    for m in [3, 5, 10, 20]:
        thr = 1 - 1 / m
        liq[f'm{m}'] = dict(threshold=round(float(thr), 3),
                            days_above=int((run_max > thr).sum()),
                            worst_runup=round(float(run_max.max()), 3))
        print('isolated', m, liq[f'm{m}'])
    out['liq'] = liq

    # 펀딩 부호
    fr = None
    for c in df.columns:
        if 'fund' in c.lower():
            fr = df[c]
    if fr is not None:
        fr = fr.dropna()
        neg = fr < 0
        streak = max((len(list(g)) for k, g in __import__('itertools').groupby(neg) if k), default=0)
        fund = {'neg_share': float(neg.mean()), 'neg_days': int(neg.sum()), 'days': int(len(fr)),
                'neg_cum': float(fr[neg].sum()), 'longest_neg_streak': int(streak),
                'mean_daily': float(fr.mean()), 'worst_day': float(fr.min())}
        out['funding'] = fund
        print('funding', fund)

    (OUT / '2026-11-19-c016-leverage.json').write_text(
        json.dumps(out, indent=1, ensure_ascii=False, default=float))
    print('saved')


if __name__ == '__main__':
    main()
