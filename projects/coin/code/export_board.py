"""공개 보드용 비중·곡선·슬리브·프론티어 파일 내보내기. 새 백테스트 없음.

finance-lab-board 가 읽는 다섯 파일을 한 번에 만든다.
  projects/coin/knowledge/weights/weights_latest.csv   (지시 12 고정 경로)
  projects/coin/knowledge/weights/weights_monthly.csv  (지시 12 고정 경로)
  projects/coin/knowledge/weights/equity_daily.csv     (지시 13)
  projects/coin/knowledge/weights/sleeve_latest.csv    (지시 13)
  projects/coin/knowledge/weights/frontier.csv         (보드 프론티어 표)
같은 실행에서 위 다섯을 projects/coin/knowledge/board/ 에도 그대로 복사한다.
보드 폴더는 읽기용 사본이고, 정본은 지시 12·13 이 정한 weights/ 경로다.

쓰는 법:
  python projects/coin/code/export_board.py --results <coin-frontier/results 폴더>
  옵션 --decision-date YYYY-MM-DD (없으면 weights 의 asof 최댓값)
       --books R0131,C032 (기본값. 보드에 올릴 책만)
       --no-monthly (월별 장부는 건드리지 않는다)
       --no-board (knowledge/board 사본을 쓰지 않는다)

재계산은 하지 않는다. 패키지가 낸 결과를 옮겨 적되 gross·net 만 다시 센다.
  gross = |BTC_spot| + |BTC_perp| + |ETH_spot| + |alt_sleeve|   (현금은 빼고 센다)
  net   = BTC_spot + BTC_perp + ETH_spot                          (알트 칸은 달러중립)
알트 칸은 슬리브 총노출을 담고, 슬리브 안의 롱·숏은 같은 금액이라 순이 0 이다.
그래서 net 에 더하지 않는다. 방향이 있는 슬리브를 넣으려면 SLEEVE_NET 를 손본다.
현금은 1 - gross 여야 한다. 어긋나면 경고만 남긴다.
곡선은 열마다 첫날 하루 전에 1.0 을 둬서 (1+r).cumprod 와 맞춘다.
C032 곡선은 C032 실험과 같은 역산식으로 만든다: (r_R0131 - 0.2*r_sleeve)/0.8
frontier 의 cagr·mdd·calmar 는 그 곡선에서 다시 잰 값이라 보드 계산과 같다.
  start 는 각 열의 1.0 기준행 날짜, n_days 는 그 열의 값이 있는 행 수.
  calmar = cagr / |mdd|. 낙폭이 0 인 열(B1)은 빈칸으로 둔다.
"""
import argparse
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'projects' / 'coin' / 'knowledge' / 'weights'
BOARD = ROOT / 'projects' / 'coin' / 'knowledge' / 'board'
COLS = ['decision_date', 'asof', 'applies_from', 'book', 'name', 'leverage',
        'gross', 'net', 'BTC_spot', 'BTC_perp', 'ETH_spot', 'alt_sleeve', 'cash']
FCOLS = ['book', 'name', 'kind', 'cagr', 'mdd', 'calmar', 'start', 'end', 'n_days']
POS = ['BTC_spot', 'BTC_perp', 'ETH_spot', 'alt_sleeve']
DIRECTIONAL = ['BTC_spot', 'BTC_perp', 'ETH_spot']
NUM = COLS[5:]
W0 = 0.20
SLEEVE_NET = 0.0          # 알트 칸의 순노출. 달러중립 슬리브라 0
NAMES = {'B0': ('BTC 바이앤홀드', 'benchmark'),
         'B1': ('현금(DTB3)', 'benchmark'),
         'B2': ('ETH 바이앤홀드', 'benchmark'),
         'R0131': ('BTC 코어 추세', 'strategy'),
         'C032': ('BTC 코어 단독', 'strategy')}


def load_weights(src, books):
    w = pd.read_csv(src)
    miss = [c for c in ['book', 'name'] + POS + ['cash'] if c not in w.columns]
    if miss:
        raise SystemExit(f'weights_latest.csv 에 {miss} 가 없습니다')
    w = w[w['book'].isin(books)].copy()
    p = w[POS].astype(float)
    w['gross'] = p.abs().sum(axis=1).round(6)
    w['net'] = (w[DIRECTIONAL].astype(float).sum(axis=1) + SLEEVE_NET).round(6)
    w['leverage'] = 1.0 if 'leverage' not in w.columns else pd.to_numeric(w['leverage'])
    gap = (w['cash'].astype(float) + w['gross'] - 1.0).abs()
    if float(gap.max()) > 2e-6:
        print('  경고: 현금 + 총노출이 1 이 아님', dict(zip(w['book'], gap.round(6))))
    return w


def stamp(w, decision_date):
    w = w.copy()
    w['decision_date'] = decision_date
    w['applies_from'] = decision_date[:7]
    w['asof'] = w['asof'].astype(str).str[:10]
    w = w[COLS]
    for c in NUM:
        w[c] = pd.to_numeric(w[c], errors='coerce')
    return w.reset_index(drop=True)


def c032_returns():
    r_pub = pd.read_csv(ROOT / 'log' / 'coin-bot' / '2026-11-19-r0131-daily.csv',
                        index_col=0, parse_dates=True).iloc[:, 0].astype(float)
    frozen = pd.read_csv(ROOT / 'projects' / 'coin' / 'code' / 'sleeve' / 'r3_ret.csv',
                         parse_dates=['date']).set_index('date')['ret'].astype(float)
    idx = r_pub.index.intersection(frozen.index)
    return ((r_pub - W0 * frozen) / (1 - W0)).loc[idx]


def build_equity(src):
    eq = pd.read_csv(src, index_col='date', parse_dates=True)
    need = ['B0', 'B1', 'B2', 'R0131']
    miss = [c for c in need if c not in eq.columns]
    if miss:
        raise SystemExit(f'equity_daily.csv 에 {miss} 가 없습니다')
    cols = {c: eq[c].dropna() for c in need}
    cols['C032'] = (1 + c032_returns()).cumprod()
    out = {}
    for name, s in cols.items():
        if s.empty:
            raise SystemExit(f'{name} 곡선이 비었습니다')
        base = pd.Series([1.0], index=[s.index[0] - pd.Timedelta(days=1)])
        out[name] = pd.concat([base, s])
    df = pd.DataFrame(out)[['B0', 'B1', 'B2', 'R0131', 'C032']]
    df.index.name = 'date'
    return df


def build_sleeve(src):
    sl = pd.read_csv(src)
    for c in ('date', 'ticker', 'w', 'book_w'):
        if c not in sl.columns:
            raise SystemExit(f'sleeve_latest.csv 에 {c} 가 없습니다')
    s = pd.DataFrame({'date': sl['date'].astype(str).str[:10], 'book': 'R0131',
                      'ticker': sl['ticker'],
                      'side': np.where(sl['w'] > 0, 'long', 'short'),
                      'w_book': sl['book_w'].astype(float).round(6)})
    return s.sort_values(['side', 'w_book'], ascending=[True, False]).reset_index(drop=True)


def build_frontier(eq):
    rows = []
    for col in ['B0', 'B1', 'B2', 'R0131', 'C032']:
        s = eq[col].dropna()
        if s.empty:
            continue
        base, last = float(s.iloc[0]), float(s.iloc[-1])
        start, end = s.index[0], s.index[-1]
        years = ((end - start).days + 1) / 365.25
        cagr = (last / base) ** (1.0 / years) - 1.0 if years > 0 else float('nan')
        dd = s / s.cummax() - 1.0
        mdd = float(dd.min())
        if abs(mdd) < 1e-5:          # 곡선 반올림으로 생긴 잔여 낙폭은 0 으로 본다
            mdd = 0.0
        name, kind = NAMES.get(col, (col, 'strategy'))
        rows.append({'book': col, 'name': name, 'kind': kind,
                     'cagr': round(cagr, 4), 'mdd': round(mdd, 4),
                     'calmar': round(cagr / abs(mdd), 4) if mdd < -1e-5 else np.nan,
                     'start': start.strftime('%Y-%m-%d'),
                     'end': end.strftime('%Y-%m-%d'),
                     'n_days': int(len(s))})
    return pd.DataFrame(rows)[FCOLS]


def mirror_to_board(files):
    BOARD.mkdir(parents=True, exist_ok=True)
    for f in files:
        shutil.copyfile(OUT / f, BOARD / f)
    print('knowledge/board 사본', len(files), '개')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--results', required=True)
    ap.add_argument('--decision-date', default=None)
    ap.add_argument('--books', default='R0131,C032')
    ap.add_argument('--no-monthly', action='store_true')
    ap.add_argument('--no-board', action='store_true')
    a = ap.parse_args()
    res = Path(a.results).resolve()
    books = [b.strip() for b in a.books.split(',') if b.strip()]

    w0 = load_weights(res / 'weights_latest.csv', books)
    if w0.empty:
        raise SystemExit('고른 책이 weights_latest.csv 에 없습니다')
    dd = a.decision_date or str(w0['asof'].astype(str).max())[:10]
    w = stamp(w0, dd)

    OUT.mkdir(parents=True, exist_ok=True)
    w.to_csv(OUT / 'weights_latest.csv', index=False, float_format='%.6f')
    print('weights_latest.csv', len(w), '행  decision_date', dd)

    files = ['weights_latest.csv']

    if not a.no_monthly:
        mp = OUT / 'weights_monthly.csv'
        m = pd.read_csv(mp) if mp.is_file() else w.copy()
        for c in COLS:
            if c not in m.columns:
                m[c] = np.nan
        m = m[COLS].copy()
        m['decision_date'] = m['decision_date'].astype(str)
        keys = set(w['decision_date'].astype(str) + '|' + w['book'].astype(str))
        keep = ~(m['decision_date'].astype(str) + '|' + m['book'].astype(str)).isin(keys)
        m = pd.concat([m[keep], w], ignore_index=True)
        m = m.sort_values('decision_date', kind='stable').reset_index(drop=True)
        m.to_csv(mp, index=False, float_format='%.6f')
        print('weights_monthly.csv', len(m), '행')
        files.append('weights_monthly.csv')

    eq = build_equity(res / 'equity_daily.csv')
    eq.to_csv(OUT / 'equity_daily.csv', float_format='%.6f')
    print('equity_daily.csv', eq.index.min().date(), '~', eq.index.max().date(), len(eq), '행')
    files.append('equity_daily.csv')

    sl = build_sleeve(res / 'sleeve_latest.csv')
    sl.to_csv(OUT / 'sleeve_latest.csv', index=False, float_format='%.6f')
    print('sleeve_latest.csv', len(sl), '행  Σ|w_book|',
          round(float(sl['w_book'].abs().sum()), 6))
    files.append('sleeve_latest.csv')

    fr = build_frontier(eq)
    fr.to_csv(OUT / 'frontier.csv', index=False, float_format='%.6f', na_rep='')
    print('frontier.csv', len(fr), '행')
    for r in fr.itertuples():
        print(f'  {r.book:6s} {r.cagr*100:6.2f}% {r.mdd*100:7.2f}% '
              f'{r.start}~{r.end} {r.n_days}일')
    files.append('frontier.csv')

    if not a.no_board:
        mirror_to_board(files)
    return 0


if __name__ == '__main__':
    sys.exit(main())
