"""C017 부속: BTC·ETH 캐리 상관과 알트 펀딩 위험 특성."""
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


def carry_series(spot, perp, fund, start='2020-01-01', end='2026-10-31'):
    df = pd.DataFrame({'spot': spot, 'perp': perp}).dropna().loc[start:end]
    rs, rp = df.spot.pct_change(), df.perp.pct_change()
    df['fund'] = fund.reindex(df.index).fillna(0.0)
    df['ret'] = rs - rp + df.fund
    df['basis'] = df.perp / df.spot - 1
    return df


def main():
    b = carry_series(RC.binance_spot('btcusdt'), RC.perp_klines('BTCUSDT'),
                     RC.perp_funding('BTCUSDT'))
    e = carry_series(RC.binance_spot('ethusdt'), RC.perp_klines('ETHUSDT'),
                     RC.perp_funding('ETHUSDT'))
    out = {}
    both = b[['ret', 'fund', 'basis']].join(e[['ret', 'fund', 'basis']], lsuffix='_btc',
                                            rsuffix='_eth', how='inner')
    out['corr'] = dict(ret_daily=round(float(both.ret_btc.corr(both.ret_eth)), 3),
                       ret_monthly=round(float(both.ret_btc.resample('ME').sum()
                                               .corr(both.ret_eth.resample('ME').sum())), 3),
                       fund_daily=round(float(both.fund_btc.corr(both.fund_eth)), 3),
                       basis_daily=round(float(both.basis_btc.corr(both.basis_eth)), 3))
    mo_b = b.ret.resample('ME').sum()
    mo_e = e.ret.resample('ME').sum()
    eq = (1 + (mo_b + mo_e) / 2).cumprod()
    out['pair_5050'] = dict(sr_m=round(float(((mo_b + mo_e) / 2).mean()
                                          / ((mo_b + mo_e) / 2).std(ddof=1) * 12 ** 0.5), 3),
                            cagr=round(float(eq.iloc[-1] ** (12 / len(mo_b)) - 1), 4),
                            mdd=round(float((eq / eq.cummax() - 1).min()), 4),
                            n=len(mo_b))
    print('corr', out['corr'])
    print('pair', out['pair_5050'])

    # 알트: 최고 펀딩 코인이 살아남았는가 (LUNA 사례)
    p = pd.read_pickle(RAW / 'um' / 'panels.pkl')
    C, F = p['close'], p['fund']
    chk = {}
    for sym in ['LUNAUSDT', 'FTMUSDT', 'MATICUSDT', 'EOSUSDT']:
        if sym not in C.columns:
            continue
        c = C[sym].dropna()
        peak = c.cummax()
        chk[sym] = dict(first=str(c.index.min().date()), last=str(c.index.max().date()),
                        days=int(len(c)),
                        max_dd=round(float((c / peak - 1).min()), 4),
                        fund_ann=round(float(F[sym].dropna().mean() * 365 * 100), 2),
                        last_vs_peak=round(float(c.iloc[-1] / peak.iloc[-1] - 1), 4))
    out['survivors'] = chk
    print('survivors', json.dumps(chk, ensure_ascii=False))
    (OUT / '2026-11-19-c017-altfunding-corr.json').write_text(
        json.dumps(out, indent=1, ensure_ascii=False, default=float))
    print('saved')


if __name__ == '__main__':
    main()
