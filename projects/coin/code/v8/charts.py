"""차트 3장 -> charts/. run.py 가 measure·weights 뒤에 부른다.

  charts/equity_<끝날짜>.png    프론티어 책 자산곡선(로그)
  charts/drawdown_<끝날짜>.png  같은 책 낙폭
  charts/weights_<끝날짜>.png   R0131 목표·보유 비중과 C022 게이트 f

파일 이름에 끝 날짜를 붙인다. 입력은 results/ 의 csv·json 만 쓴다.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / 'results'
CH = HERE / 'charts'
plt.rcParams['font.family'] = ['DejaVu Sans']
EQ = ('R0131', 'C005', 'B0', 'B2')  # B0 BTC 매수보유, B2 ETH 매수보유
DD = ('R0131', 'C005')


def read_equity():
    p = OUT / 'equity_daily.csv'
    d = pd.read_csv(p, index_col=0, parse_dates=True)
    return d.dropna(how='all')


def main():
    res = json.loads((OUT / 'results.json').read_text(encoding='utf-8'))
    eq = read_equity()
    fr = [b for b in res['frontier']]  # noqa: F841
    keep = [b for b in EQ if b in eq.columns]
    base = []
    dd_keep = [b for b in DD if b in eq.columns]
    end = eq.index[-1].date()
    CH.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(9, 4.6))
    for b in keep + base:
        s = eq[b].dropna()
        ls = '--' if b.startswith('B') else '-'
        ax.plot(s.index, s.values, ls, lw=1.3, label=b)
    ax.set_yscale('log')
    ax.set_title(f'coin books, equity (log), to {end}')
    ax.grid(alpha=.3)
    ax.legend(fontsize=8, ncol=2)
    fig.tight_layout()
    fig.savefig(CH / f'equity_{end}.png', dpi=130)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 3.6))
    for b in dd_keep:
        s = eq[b].dropna()
        dd = s / s.cummax() - 1.0
        ax.plot(dd.index, dd.values * 100, lw=1.1, label=b)
    ax.set_ylabel('%')
    ax.set_title(f'drawdown, to {end}')
    ax.grid(alpha=.3)
    ax.legend(fontsize=8, ncol=2)
    fig.tight_layout()
    fig.savefig(CH / f'drawdown_{end}.png', dpi=130)
    plt.close(fig)

    wp = OUT / 'weights_daily.csv'
    if wp.is_file():
        w = pd.read_csv(wp, index_col=0, parse_dates=True)
        fig, ax = plt.subplots(figsize=(9, 3.4))
        ax.plot(w.index, w['R0131_target'], lw=1.2, label='R0131 target')
        ax.plot(w.index, w['R0131_held'], lw=.9, alpha=.6, label='R0131 held')
        ax.axhline(1.0, color='0.6', lw=.8, ls=':')
        ax.set_ylim(-0.02, max(1.6, float(w['R0131_target'].max()) + .1))
        ax.set_title(f'R0131 target weight, to {end}')
        ax.grid(alpha=.3)
        ax.legend(fontsize=8, ncol=2)
        fig.tight_layout()
        fig.savefig(CH / f'weights_{end}.png', dpi=130)
        plt.close(fig)

    print('차트 ' + ', '.join(sorted(p.name for p in CH.glob(f'*_{end}.png'))))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
