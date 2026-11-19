"""진단: 펀딩은 어느 코인 것인가, 다른 코인으로 넓히면 같은가. 등급 없음(새 신호 시험이 아니다).

1) 연도별 펀딩 연율화: BTC·ETH·유동성 상위 알트(상위 10·50 중위값)
2) ETH 델타중립 캐리(ETHUSDT 현물 롱 + ETHUSDT 무기한 숏)를 C005와 같은 규칙으로 계산
3) 알트 펀딩의 분포·변동성: 펀딩 평균 대 표준편차, 극단값 빈도
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab')
RAW = REPO / 'data' / 'raw'
C006 = REPO / 'projects/coin/experiments/C006'
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(C006))
import run_cross as RC  # noqa: E402

FEE_RT = 0.0015


def panel():
    return pd.read_pickle(RAW / 'um' / 'panels.pkl')


def yearly_funding(F, Q, cols, label):
    rows = {}
    for y in range(2020, 2027):
        seg = F.loc[str(y)]
        q = Q.loc[str(y)]
        out = {}
        for name, c in cols.items():
            s = seg[c].dropna()
            if len(s) == 0:
                continue
            out[name] = round(float(s.mean() * 365 * 100), 2)
        if out:
            rows[str(y)] = out
    return rows


def carry_stats(spot, perp, fund, start='2020-01-01', end='2026-10-31'):
    df = pd.DataFrame({'spot': spot, 'perp': perp}).dropna().loc[start:end]
    rs, rp = df.spot.pct_change(), df.perp.pct_change()
    df['fund'] = fund.reindex(df.index).fillna(0.0)
    df['basis'] = df.perp / df.spot - 1
    df['carry'] = rs - rp + df.fund
    df['fee'] = 0.0
    df.iloc[0, df.columns.get_loc('fee')] = FEE_RT
    df.iloc[-1, df.columns.get_loc('fee')] = FEE_RT
    df['ret'] = df.carry - df.fee
    r = df['ret'].dropna()
    eq = (1 + r).cumprod()
    mo = (1 + r).resample('ME').prod() - 1
    return dict(n=int(len(r)), cagr=float(eq.iloc[-1] ** (365 / len(r)) - 1),
                mdd=float((eq / eq.cummax() - 1).min()),
                sr_d=float(r.mean() / r.std(ddof=1) * np.sqrt(365)),
                sr_m=float(mo.mean() / mo.std(ddof=1) * np.sqrt(12)),
                fund_mean_bp=float(df['fund'].mean() * 1e4),
                basis_sd_bp=float(df['basis'].diff().std() * 1e4),
                worst=float(r.min()), start=str(r.index.min().date()),
                end=str(r.index.max().date()))


def main():
    p = panel()
    F, Q, C = p['fund'], p['qv'], p['close']
    # 유동성 상위: 기간 평균 qv 기준
    liq = Q.mean().sort_values(ascending=False)
    top10 = [c for c in liq.index[:10] if c in F.columns]
    top50 = [c for c in liq.index[:50] if c in F.columns]
    print('panel', F.shape, F.index.min().date(), F.index.max().date())

    out = {}
    out['yearly'] = yearly_funding(F, Q, {'BTC': 'BTCUSDT', 'ETH': 'ETHUSDT'}, 'majors')
    for y in sorted(out['yearly']):
        seg = F.loc[y]
        t10 = seg[[c for c in top10 if c in seg.columns]].mean(axis=1).dropna()
        t50 = seg[[c for c in top50 if c in seg.columns]].mean(axis=1).dropna()
        out['yearly'][y]['top10'] = round(float(t10.mean() * 365 * 100), 2)
        out['yearly'][y]['top50'] = round(float(t50.mean() * 365 * 100), 2)
    print('yearly funding %/yr', json.dumps(out['yearly'], ensure_ascii=False))

    # ETH 델타중립
    spot = RC.binance_spot('ethusdt')
    perp = RC.perp_klines('ETHUSDT')
    fund = RC.perp_funding('ETHUSDT')
    out['eth_carry'] = carry_stats(spot, perp, fund)
    print('ETH carry', {k: (round(v, 4) if isinstance(v, float) else v)
                        for k, v in out['eth_carry'].items()})

    # BTC 참고(같은 규칙, 바이낸스 현물 = C005)
    out['btc_carry'] = carry_stats(RC.binance_spot('btcusdt'), RC.perp_klines('BTCUSDT'),
                                   RC.perp_funding('BTCUSDT'))
    print('BTC carry', {k: (round(v, 4) if isinstance(v, float) else v)
                        for k, v in out['btc_carry'].items()})

    # 알트 펀딩 변동성: 코인별 연율화 평균 대 표준편차(일별 펀딩)
    seg = F.loc['2021-01-01':'2026-10-31']
    rows = []
    for c in top50:
        s = seg[c].dropna()
        if len(s) < 400:
            continue
        rows.append((c, float(s.mean() * 365 * 100), float(s.std() * 365 ** 0.5 * 100),
                     float((s > 0).mean()), float(s.max() * 100)))
    alts = pd.DataFrame(rows, columns=['sym', 'fund_ann', 'fund_ann_sd', 'pos_share', 'max_day'])
    out['alts'] = dict(n=int(len(alts)),
                       median_fund=round(float(alts.fund_ann.median()), 2),
                       median_sd=round(float(alts.fund_ann_sd.median()), 2),
                       median_pos=round(float(alts.pos_share.median()), 3),
                       max_day_median=round(float(alts.max_day.median()), 3),
                       top5=alts.sort_values('fund_ann', ascending=False).head(5).round(2)
                       .to_dict('records'))
    print('alts', out['alts'])

    (OUT / '2026-11-19-c017-altfunding.json').write_text(
        json.dumps(out, indent=1, ensure_ascii=False, default=float))
    print('saved')


if __name__ == '__main__':
    main()
