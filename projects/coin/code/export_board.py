"""공개 보드용 비중·곡선·슬리브·프론티어 파일 내보내기. 새 백테스트 없음.

finance-lab-board 가 읽는 다섯 파일과 책 목록을 한 번에 만든다. 쓰는 곳은 한 폴더뿐이다.
  projects/coin/knowledge/board/books.csv             책 목록(보드도 이 파일을 읽는다)
  projects/coin/knowledge/board/weights_latest.csv   (지시 12)
  projects/coin/knowledge/board/weights_monthly.csv  (지시 12)
  projects/coin/knowledge/board/equity_daily.csv     (지시 13)
  projects/coin/knowledge/board/sleeve_latest.csv    (지시 13)
  projects/coin/knowledge/board/frontier.csv         (지시 14)
knowledge/weights/ 사본은 2026-11-29 에 없앴다. 두 벌이면 한쪽만 갱신돼 어긋난다.

책을 늘리거나 이름·색을 바꿀 때는 books.csv 만 고친다 (2026-12-01 정리).
  order   보드에 그리는 차례
  book    계열 이름. 곡선 파일의 열 이름과 같아야 한다
  name    보드에 보이는 이름
  kind    strategy · c0 · benchmark
  color   보드 선 색
  weights 1 이면 비중 표에 올린다
  chart   1 이면 곡선·낙폭 그림에 그린다
  source  curve(엔진 곡선 열) · derived(이 스크립트가 계산)
  spec    curve 는 열 이름, derived 는 계산 이름(c032)
이 파일 하나로 곡선 열 순서, 프론티어 행 순서, 보드 그림과 비중 표가 같이 정해진다.

쓰는 법:
  python projects/coin/code/export_board.py --results <coin-frontier/results 폴더>
  옵션 --raw <coin-frontier/cache/raw>  (주면 곡선을 원자료 끝까지 잇는다)
       --decision-date YYYY-MM-DD (없으면 weights 의 asof 최댓값)
       --allow-stale (결정일이 기대값보다 일러도 쓴다. 과거 재처리 전용)
       --no-monthly (월별 장부는 건드리지 않는다)

재계산은 하지 않는다. 패키지가 낸 결과를 옮겨 적되 gross·net 만 다시 센다.
  gross = |BTC_spot| + |BTC_perp| + |ETH_spot| + |alt_sleeve|   (현금은 빼고 센다)
  net   = BTC_spot + BTC_perp + ETH_spot                          (알트 칸은 달러중립)
알트 칸은 슬리브 총노출을 담고, 슬리브 안의 롱·숏은 같은 금액이라 순이 0 이다.
그래서 net 에 더하지 않는다. 방향이 있는 슬리브를 넣으려면 SLEEVE_NET 를 손본다.
현금은 1 - gross 여야 한다. 어긋나면 경고만 남긴다.
곡선은 열마다 첫날 하루 전에 1.0 을 둬서 (1+r).cumprod 와 맞춘다.
results/equity_daily.csv 는 책 공통 끝(HI)에서 잘린다. --raw 를 주면 곡선을 원자료 끝까지
잇는다. 붙이기 전에 겹치는 구간에서 출판 곡선을 소수 여섯 자리까지 재현하는지 보고,
어긋나면 아무것도 쓰지 않고 멈춘다. 잇는 계산은 B0·B1·B2·R0131 넷만 있고, books.csv 에
그 밖의 책을 넣으면 그 열은 자르지 않고 그대로 두되 연장하지는 않는다(연장식을 추가할 것).
R0131 은 예외다(2026-12-03). 패널이 커지면 과거 슬리브 구성이 달라져 공표 계열을 다시
재현하지 못한다(실측 일별 최대 1.6e-3, 누적 2.2%). 그래서 R0131 은 재현이 안 되면 멈추지
않고, 공표본은 그대로 두고 공표 끝 뒤만 새 계열 수익으로 잇는다. 차이는 경고로 인쇄한다.
R0131 의 기준점은 OUT/equity_daily.csv 에 이미 나간 그 열의 끝이다. 그 파일이 없으면
결과 곡선 끝(책 공통 끝)부터 이어 보드에 나간 값을 덮어쓰므로 멈춘다(--allow-reanchor 로만 허용).
C032 곡선은 C032 실험과 같은 역산식으로 만든다: (r_R0131 - 0.2*r_sleeve)/0.8
frontier 의 cagr·mdd·calmar 는 그 곡선에서 다시 잰 값이라 보드 계산과 같다.
  연수는 달력일 기준 (end-start).days 나누기 365.25 다. 252 거래일 기준을 쓰지 않는다.
  +1 하지 않는다: 첫 행은 1.0 기준행이라 그날 수익이 없으므로 연수는 (n_days-1)/365.25 다.
  (2026-12-07 확정. 그 전에는 +1 이라 CAGR 이 0.02~0.03%p 낮게 나갔다. 실험 하니스
   batch_20261207*/run.py 의 stats() 는 처음부터 (end-start).days 를 써 왔다.)
  곡선이 주 7일 연속(코인)이라 252 로 나누면 연수가 1.4배 부풀어 CAGR 이 낮게 나온다.
  start 는 각 열의 1.0 기준행 날짜, n_days 는 그 열의 값이 있는 행 수.
  calmar = cagr / |mdd|. 낙폭이 0 인 열(B1)은 빈칸으로 둔다.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'projects' / 'coin' / 'knowledge' / 'board'
BOOKS = OUT / 'books.csv'
BCOLS = ["order", "book", "name", "kind", "color", "weights", "chart",
         "frontier", "source", "spec"]
COLS = ['decision_date', 'asof', 'applies_from', 'book', 'name', 'leverage',
        'gross', 'net', 'BTC_spot', 'BTC_perp', 'ETH_spot', 'alt_sleeve', 'cash']
FCOLS = ['book', 'name', 'kind', 'cagr', 'mdd', 'calmar', 'start', 'end', 'n_days']
POS = ['BTC_spot', 'BTC_perp', 'ETH_spot', 'alt_sleeve']
DIRECTIONAL = ['BTC_spot', 'BTC_perp', 'ETH_spot']
NUM = COLS[5:]
W0 = 0.20
SLEEVE_NET = 0.0          # 알트 칸의 순노출. 달러중립 슬리브라 0

_CACHE = None


def books():
    """books.csv 를 읽어 order 순으로 돌려준다. 보드와 같은 파일을 쓴다."""
    global _CACHE
    if _CACHE is not None:
        return _CACHE
    if not BOOKS.is_file():
        raise SystemExit('책 목록이 없습니다: ' + str(BOOKS))
    b = pd.read_csv(BOOKS, dtype=str).fillna('')
    miss = [c for c in BCOLS if c not in b.columns]
    if miss:
        raise SystemExit('books.csv 에 %s 가 없습니다' % miss)
    b = b[BCOLS].copy()
    b['order'] = pd.to_numeric(b['order'])
    b = b.sort_values('order').reset_index(drop=True)
    for c in ('source', 'spec', 'name', 'kind', 'color', 'book'):
        b[c] = b[c].astype(str).str.strip()
    _CACHE = b
    return b


def board_books():
    """비중 표에 올릴 책. 예전 --books 기본값 R0131,C032 자리."""
    b = books()
    return list(b.loc[b['weights'].astype(str).str.strip() == '1', 'book'])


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
        w[c] = pd.to_numeric(w[c]).round(6)
    return w


def c032_returns(r0131=None):
    """C032 = (r_R0131 - 0.2*r_sleeve)/0.8.

    공표 구간은 동결본 두 개(2026-11-19-r0131-daily.csv, r3_ret.csv)로만 만든다.
    r3_ret.csv 가 2026-11-01 뒤로 늘어나 있어(2026-12-14 C032 연장), 그 뒤는 보드에
    이미 나간 R0131 곡선의 일별 수익을 R0131 다리로 쓴다. 공표 계열과 같은 빈티지를
    쓰기 위해서다(엔진 재계산 계열은 공표본과 일별 최대 0.035 다르다).
    동결본 구간 값은 한 자리도 바뀌지 않는다.
    """
    r_pub = pd.read_csv(ROOT / 'log' / 'coin-bot' / '2026-11-19-r0131-daily.csv',
                        index_col=0, parse_dates=True).iloc[:, 0].astype(float)
    frozen = pd.read_csv(ROOT / 'projects' / 'coin' / 'code' / 'sleeve' / 'r3_ret.csv',
                         parse_dates=['date']).set_index('date')['ret'].astype(float)
    idx = r_pub.index.intersection(frozen.index)
    base = ((r_pub - W0 * frozen) / (1 - W0)).loc[idx]

    ext_dates = frozen.index.difference(base.index)
    ext_dates = ext_dates[ext_dates > base.index.max()]
    if len(ext_dates) == 0:
        return base
    if r0131 is not None:
        r_ext = r0131.pct_change(fill_method=None).reindex(ext_dates)
    else:
        eq_path = OUT / 'equity_daily.csv'
        if not eq_path.exists():
            return base
        eq = pd.read_csv(eq_path, index_col='date', parse_dates=True)['R0131'].dropna()
        r_ext = eq.pct_change(fill_method=None).reindex(ext_dates)
    r3_ext = frozen.reindex(ext_dates)
    ok = r_ext.notna() & r3_ext.notna()
    if not ok.any():
        return base
    ext = (r_ext[ok] - W0 * r3_ext[ok]) / (1 - W0)
    print(f"  C032 연장 {int(ok.sum())}행 {ext.index[0].date()}..{ext.index[-1].date()} (R0131 공표 곡선 다리)")
    return pd.concat([base, ext])


def build_equity(src):
    """books.csv 차례대로 곡선을 모은다. source 가 curve 면 엔진 열, derived 면 여기서 계산."""
    eq = pd.read_csv(src, index_col='date', parse_dates=True)
    out, order = {}, []
    for r in books().itertuples():
        if r.source == 'curve':
            col = r.spec or r.book
            if col not in eq.columns:
                raise SystemExit(f'equity_daily.csv 에 {col} 가 없습니다')
            s = eq[col].dropna()
        elif r.source == 'derived' and r.spec == 'c032':
            s = (1 + c032_returns()).cumprod()
        else:
            raise SystemExit(f'{r.book}: source/spec 를 모르겠습니다 {r.source}/{r.spec}')
        if s.empty:
            raise SystemExit(f'{r.book} 곡선이 비었습니다')
        base = pd.Series([1.0], index=[s.index[0] - pd.Timedelta(days=1)])
        out[r.book] = pd.concat([base, s])
        order.append(r.book)
    df = pd.DataFrame(out)[order]
    df.index.name = 'date'
    return df


def _spot_returns(raw, fname):
    d = pd.read_csv(raw / fname, parse_dates=['date'], index_col='date')
    return d['close'].astype(float).sort_index().pct_change()


def _cash_returns(raw, alt=None, asof=None, cap=7):
    """measure.py cash_series 와 같은 식. DTB3 는 연율이라 365 로 나눈다.

    재무부 CSV(cash_DTB3.csv)는 fetch.py 의 sync_dtb3 하나로만 늘어나서, 재무부가
    응답하지 않은 날은 현금 이자가 하루 이틀 낡는다. alt(FRED DTB3 추출)가 있으면
    뒤에 빈 날만 그 계열로 채운다. 같은 계열인지 겹치는 날 값을 그대로 비교해
    확인하고(1e-9), 하나라도 다르면 채우지 않는다. asof 를 주면 마지막 관측을 그날까지
    carry 하되 cap(기본 7일)을 넘으면 끊는다. ffill 은 이미 채운 날을 다시 쓰지 않으므로
    과거 행은 그대로다.
    """
    d = pd.read_csv(raw / 'cash_DTB3.csv')
    d.columns = ['date', 'dtb3']
    d['date'] = pd.to_datetime(d['date'])
    t = d.set_index('date')['dtb3'].astype(float) / 100.0
    if alt is not None and Path(alt).is_file():
        a = pd.read_csv(alt)
        a.columns = ['date', 'dtb3']
        a['date'] = pd.to_datetime(a['date'])
        a = a.set_index('date')['dtb3'].astype(float) / 100.0
        both = t.index.intersection(a.index)
        gap = float((t.loc[both] - a.loc[both]).abs().max()) if len(both) else None
        if gap is None or gap > 1e-9:
            print(f'  B1 보충 안 함: {Path(alt).name} 값이 겹침에서 다르다(최대 {gap})')
        else:
            add = a.loc[a.index > t.index.max()]
            if len(add):
                print(f'  B1 현금 계열 {t.index.max().date()} -> {add.index.max().date()}'
                      f'  {Path(alt).name} {len(add)}행 보충(겹침 {len(both)}행 값 차이 {gap:.0e})')
                t = pd.concat([t, add])
            else:
                print(f'  B1 현금 계열 {t.index.max().date()} (보충할 날 없음)')
    # 끝을 보드 asof 까지 늘려 마지막 관측을 carry 한다(2026-12-13). 재무부 고시가
    # 토·일에는 없으므로 잘라 두면 곡선이 금요일에서 끊긴다. 실제로 12-11(금) 관측 뒤
    # 12-12(토)가 빈칸으로 나갔다. 이미 채워진 날의 값은 ffill 이 다시 쓰지 않으므로
    # 과거 3,406행은 그대로다(대조 최대차 0.0). 무응답이 길어질 때 낡은 금리를 영원히
    # 굴리지 않도록 cap(기본 7일)까지만 늘리고, 넘으면 끊고 인쇄한다.
    last = t.index.max()
    end = last
    if asof is not None:
        want = min(pd.Timestamp(asof), last + pd.Timedelta(days=cap))
        if pd.Timestamp(asof) > last + pd.Timedelta(days=cap):
            print(f'  B1 현금 계열 {last.date()} 에서 끊는다: 보드 asof {pd.Timestamp(asof).date()} 가 '
                  f'carry 상한 {cap}일을 넘는다')
        end = max(last, want)
    t = t.reindex(pd.date_range(t.index.min(), end, freq='D')).ffill()
    return t / 365.0


def _r0131_returns(raw):
    comp = raw.parent / 'computed' / 'r0131_daily.csv'
    src = comp if comp.is_file() else raw / 'r0131_daily.csv'
    d = pd.read_csv(src, index_col=0, parse_dates=True)
    return d.iloc[:, 0].astype(float).sort_index()


def _check_regression(eq, path):
    """이전에 내보낸 곡선과 비교해 역행을 되돌리고 값 변경을 알린다.

    보드에 한 번 나간 점은 줄이지 않는다. 곡선 끝이 뒤로 가면(자료 수신 실패,
    --cash-alt 누락 등) 그 열은 이전 파일의 값을 그대로 살려 두고 경고만 남긴다.
    값이 바뀌는 것(재무부가 늦게 행을 채워 FRED 보충이 거부되는 경우 등)은
    막지 않고 경고한다. 되돌리면 보정 자체가 사라지기 때문이다.
    """
    if not Path(path).is_file():
        return eq
    old = pd.read_csv(path, index_col=0, parse_dates=True)
    fixed = []
    for c in eq.columns:
        if c not in old.columns:
            continue
        a_, b_ = old[c].dropna(), eq[c].dropna()
        if not len(a_) or not len(b_):
            continue
        if b_.index[-1] < a_.index[-1]:
            keep = a_.loc[a_.index > b_.index[-1]]
            print(f'  경고 {c}: 곡선 끝이 뒤로 갔다 {a_.index[-1].date()} -> {b_.index[-1].date()}. '
                  f'이전 값 {len(keep)}행을 살린다(줄이지 않는다)')
            eq[c] = eq[c].reindex(eq.index.union(keep.index))
            eq.loc[keep.index, c] = keep.values
            fixed.append(c)
            b_ = eq[c].dropna()
        both = a_.index.intersection(b_.index)
        if len(both):
            gap = float((a_.loc[both] - b_.loc[both]).abs().max())
            if gap > 1e-6:
                print(f'  경고 {c}: 겹치는 {len(both)}행 값이 바뀐다(최대 {gap:.3g})')
    if fixed:
        eq = eq.sort_index()
        eq.index.name = 'date'
    return eq


# 재현이 안 되면 멈추지 않고 공표본 뒤만 잇는 계열. 나머지는 재현 실패 시 멈춘다.
SPLICE = ('R0131',)


def extend_equity(eq, raw, tol=1e-5, cash_alt=None, allow_reanchor=False):
    """공통 끝에서 잘린 곡선을 원자료 끝까지 잇는다. C032 는 여기서 붙이지 않는다.

    (2026-12-14) C032 는 c032_returns() 가 r3_ret.csv 끝까지 직접 만든다. r3_ret.csv 를
    2026-11-01~12-13 로 늘려 C032 곡선도 결정일까지 온다. 공표 구간(10-31 까지) 값은
    동결본 두 개로만 계산해 한 자리도 바뀌지 않는다.

    HI(measure.py)는 '모든 책이 겹치는 마지막 날'이라 여섯 책이 10-31 에서 끝나면
    곡선 전체가 거기서 잘린다. 보드가 그리는 B0·B1·B2·R0131 은 원자료가 그 뒤까지
    있으므로, 잘린 지점 앞 구간에서 같은 식으로 다시 만들어 출판 곡선을 재현하는지
    먼저 확인하고 맞을 때만 뒤를 붙인다. 재현이 안 되면 정의가 바뀐 것이므로 멈춘다.
    C032 는 슬리브 계열(r3_ret.csv)이 10-31 에서 끝나 그대로 둔다.
    tol 은 같은 날 일별 수익의 허용 차이다. 곡선이 소수 여섯 자리라 1e-6 규모다.
    """
    # 이미 보드에 나간 곡선. SPLICE 계열은 이 끝을 기준으로 삼아 과거 공표값을 건드리지 않는다.
    prev = None
    pp = OUT / 'equity_daily.csv'
    if pp.is_file():
        prev = pd.read_csv(pp, index_col=0, parse_dates=True)

    r_b0 = _spot_returns(raw, 'spot_btcusdt_binance_1d.csv')
    r_b2 = _spot_returns(raw, 'spot_ethusdt_binance_1d.csv')
    r_r0 = _r0131_returns(raw)
    # 현금 계열은 관측일에만 값이 있으므로 보드 asof(다른 계열의 원자료 끝)까지 carry 한다.
    asof = max(s.index[-1] for s in (r_b0, r_b2, r_r0) if len(s))
    rets = {'B0': r_b0, 'B2': r_b2, 'B1': _cash_returns(raw, cash_alt, asof=asof),
            'R0131': r_r0}
    out = eq.copy()
    ext_cols = {}
    for name in ('B0', 'B1', 'B2', 'R0131'):
        pub = out[name].dropna()
        if pub.empty:
            continue
        if name in SPLICE:
            base = (prev[name].dropna()
                    if (prev is not None and name in prev.columns) else None)
            if base is None or base.empty:
                # 기준을 잃으면 결과 곡선 끝(책 공통 끝)부터 새 계열로 이어, 보드에 이미
                # 나간 값을 조용히 덮어쓴다(실측 11-27 레벨 -0.109%, 일별 최대 16bp).
                # 로그만 봐서는 정상 경로와 구분되지 않으므로 멈춘다.
                if not allow_reanchor:
                    raise SystemExit(
                        f'{name} 기준이 될 보드 equity_daily.csv 가 없습니다({OUT}). '
                        f'이대로 잇으면 결과 곡선 끝 {pub.index[-1].date()} 부터 새 계열로 '
                        f'이어 보드에 이미 나간 값을 덮어쓴다. 보드 파일을 되살리거나, '
                        f'처음부터 다시 낼 때만 --allow-reanchor 를 준다')
                print(f'  경고 {name}: 기준 보드본이 없다. 결과 곡선 끝 '
                      f'{pub.index[-1].date()} 부터 새 계열로 잇는다(공표 이력 덮어씀)')
            elif base.index[-1] > pub.index[-1]:
                print(f'  {name} 공표 보드본 {base.index[-1].date()} 기준으로 잇는다'
                      f'(결과 곡선 끝 {pub.index[-1].date()})')
                pub = base
        r = rets[name].dropna()
        # 기준행(1.0)에 걸린 날짜 차이를 피하려고 수익률끼리 맞춘다. 같은 날의
        # 일별 수익이 같아야 하고, 그게 아니면 정의가 바뀐 것이다.
        pr = pub.pct_change()
        both = pd.concat([pr.rename('pub'), r.rename('raw')], axis=1,
                         sort=True).dropna()
        if len(both) < 30:
            print(f'  {name} 연장 건너뜀: 겹치는 구간 {len(both)}행')
            continue
        gap = float((both['pub'] - both['raw']).abs().max())
        if gap > tol:
            if name in SPLICE:
                # 패널이 커져 과거 구성이 달라진 계열. 공표본을 갈아치우지 않고 뒤만 잇는다.
                print(f'  {name} 재현 차이 {gap:.1e} (허용 {tol:.0e}): 공표본은 그대로 두고 '
                      f'{pub.index[-1].date()} 뒤만 새 계열로 잇는다')
            else:
                raise SystemExit(f'{name} 재현 실패(일별 수익 최대 차이 {gap:.2e}, 허용 {tol:.0e}). '
                                 f'원자료 정의가 바뀐 것이라 곡선을 쓰지 않는다')
        tail = r.loc[r.index > pub.index[-1]]
        if tail.empty:
            if name in SPLICE and base is not None and not base.empty:
                # 새 계열이 보드본보다 앞서지 못한 날(같은 날 두 번 돌림, --series 누락).
                # 보드에 나간 값을 그대로 두고 역행 경고에 기대지 않는다.
                print(f'  {name} 새 계열도 {pub.index[-1].date()} 까지라 붙일 행이 없다. '
                      f'보드본 그대로 둔다')
                ext_cols[name] = pub
            else:
                print(f'  {name} 곡선 끝 {pub.index[-1].date()} (원자료도 여기까지)')
            continue
        ext = pub.iloc[-1] * (1 + tail).cumprod()
        ext_cols[name] = pd.concat([pub, ext])
        print(f'  {name} 곡선 {pub.index[-1].date()} -> {ext.index[-1].date()}'
              f'  수익 차이 {gap:.1e}  붙인 행 {len(ext)}')
    if ext_cols:
        # 열에 Series 를 그냥 대입하면 기존 index 에 맞춰 잘리므로 join 으로 붙인다
        out = out.drop(columns=list(ext_cols)).join(pd.DataFrame(ext_cols), how='outer')
    out = out.sort_index()
    out.index.name = 'date'
    # 열 순서는 build_equity 가 books.csv 차례로 정한 것을 그대로 둔다.
    # 고정 목록으로 자르면 books.csv 에 늘린 책이 --raw 경로에서 조용히 사라진다.
    return out[[c for c in eq.columns if c in out.columns]]


def refresh_c032(eq):
    """extend_equity 뒤 같은 실행의 R0131 곡선으로 C032 를 결정일까지 잇는다.

    build_equity 안의 c032_returns() 는 보드에 이미 나간 R0131 곡선(전날 끝)을 다리로
    쓰므로 새 날 하루만큼 C032 가 늘 뒤처진다(2026-12-17 Finance-lab-Manager 지적:
    결정일 12-16 보드에서 C032 가 12-15 에서 멈춤). 여기서는 extend_equity 가 결정일까지
    늘린 R0131 열의 일별 수익을 다리로 써 남은 날만 붙인다. 이미 나간 C032 값은
    손대지 않고 새 날짜 행만 더한다.
    """
    if 'C032' not in eq.columns or 'R0131' not in eq.columns:
        return eq
    cur = eq['C032'].dropna()
    if cur.empty:
        return eq
    frozen = pd.read_csv(ROOT / 'projects' / 'coin' / 'code' / 'sleeve' / 'r3_ret.csv',
                         parse_dates=['date']).set_index('date')['ret'].astype(float)
    # R0131 을 파일에 쓰는 정밀도(소수 6자리)로 맞춘 뒤 수익을 낸다(2026-12-20).
    # extend_equity 가 붙인 새 날 R0131 은 원자료 정밀도라, 그대로 쓰면 그날 C032 가
    # 다음 실행의 c032_returns(보드 파일의 6자리 R0131 을 읽는다)와 1e-7 어긋난다.
    # 반올림 경계에 걸린 날은 6자리 칸이 한 자리 움직인다(12-18 C032 11.330433 ->
    # 12-19 실행에서 11.330434). 여기서 미리 6자리로 맞춰 두 경로를 같게 만든다.
    r131 = eq['R0131'].dropna().round(6).pct_change(fill_method=None)
    cand = r131.index[r131.index > cur.index[-1]]
    cand = cand[cand.isin(frozen.index)]
    r_ext = r131.reindex(cand).dropna()
    r3_ext = frozen.reindex(r_ext.index)
    if r_ext.empty:
        return eq
    ret = (r_ext - W0 * r3_ext) / (1 - W0)
    ext = cur.iloc[-1] * (1 + ret).cumprod()
    full = pd.concat([cur, ext])
    out = eq.copy()
    out['C032'] = full.reindex(out.index)
    print(f'  C032 연장 {len(ext)}행 {ext.index[0].date()}..{ext.index[-1].date()} '
          f'(같은 실행 R0131 곡선 다리)')
    return out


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
    for r in books().itertuples():
        col = r.book
        s = eq[col].dropna()
        if s.empty:
            continue
        base, last = float(s.iloc[0]), float(s.iloc[-1])
        start, end = s.index[0], s.index[-1]
        # 연수는 달력일 기준. 코인 곡선은 주 7일이라 252 거래일 기준은 쓰지 않는다
        years = (end - start).days / 365.25   # 첫 행은 1.0 기준행이라 +1 하지 않는다
        cagr = (last / base) ** (1.0 / years) - 1.0 if years > 0 else float('nan')
        dd = s / s.cummax() - 1.0
        mdd = float(dd.min())
        if abs(mdd) < 1e-5:          # 곡선 반올림으로 생긴 잔여 낙폭은 0 으로 본다
            mdd = 0.0
        rows.append({'book': col, 'name': r.name, 'kind': r.kind,
                     'cagr': round(cagr, 4), 'mdd': round(mdd, 4),
                     'calmar': round(cagr / abs(mdd), 4) if mdd < -1e-5 else np.nan,
                     'start': start.strftime('%Y-%m-%d'),
                     'end': end.strftime('%Y-%m-%d'),
                     'n_days': int(len(s))})
    return pd.DataFrame(rows)[FCOLS]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--results', required=True)
    ap.add_argument('--decision-date', default=None)
    ap.add_argument('--books', default=None,
                    help='비중 장부에 올릴 책. 기본은 books.csv 의 weights=1')
    ap.add_argument('--no-monthly', action='store_true',
                    help='weights_monthly.csv 는 건드리지 않는다')
    ap.add_argument('--raw', default=None,
                    help='엔진 cache/raw 폴더. 주면 보드 계열을 원자료 끝까지 잇는다')
    ap.add_argument('--cash-alt', default=None,
                    help='재무부가 빈 날 B1 현금 계열 뒤를 채울 FRED DTB3 추출(겹침 값이 같을 때만)')
    ap.add_argument('--allow-reanchor', action='store_true',
                    help='R0131 기준 보드본이 없어도 결과 곡선 끝부터 잇는다(공표 이력 덮어씀)')
    ap.add_argument('--allow-stale', action='store_true',
                    help='결정일이 기대(UTC 어제)보다 일러도 보드를 쓴다(과거 재처리용)')
    a = ap.parse_args()
    res = Path(a.results).resolve()
    books_list = [b.strip() for b in a.books.split(',')] if a.books else board_books()

    # 쓰기 전에 본다. SPLICE 계열은 보드에 나간 곡선을 기준점으로 쓰므로, 그 파일이
    # 없으면 절반만 갱신된 보드를 남기지 않고 여기서 멈춘다.
    if a.raw and not a.allow_reanchor and not (OUT / 'equity_daily.csv').is_file():
        raise SystemExit(f'{OUT / "equity_daily.csv"} 가 없습니다. R0131 은 이 파일의 끝을 '
                         f'기준으로만 잇는다. 보드 파일을 되살리거나 --allow-reanchor.')

    w0 = load_weights(res / 'weights_latest.csv', books_list)
    if w0.empty:
        raise SystemExit('고른 책이 weights_latest.csv 에 없습니다')
    dd = a.decision_date or str(w0['asof'].astype(str).max())[:10]
    # 결정일 stale 가드. 일봉은 00:00 UTC 에 닫히므로 기대 결정일은 UTC 기준 어제다.
    # 결정일이 그보다 이르면 보드를 쓰지 않는다. 계약 검사(check_board_contract.py)는
    # 지연을 보드 자신의 결정일 기준으로 재므로, 보드가 통째로 하루 뒤처진 경우는 못 잡는다.
    expected = (pd.Timestamp.now(tz='UTC').normalize()
                - pd.Timedelta(days=1)).strftime('%Y-%m-%d')
    if str(dd)[:10] < expected and not a.allow_stale:
        print(f'결정일 {dd} < 기대 {expected}, 보드를 쓰지 않는다')
        return 1
    w = stamp(w0, dd)

    OUT.mkdir(parents=True, exist_ok=True)
    w.to_csv(OUT / 'weights_latest.csv', index=False, float_format='%.6f')
    print('weights_latest.csv', len(w), '행  decision_date', dd, ' 책', books_list)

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
    if a.raw:
        print('곡선 연장, 원자료', Path(a.raw).resolve())
        eq = extend_equity(eq, Path(a.raw).resolve(), cash_alt=a.cash_alt,
                          allow_reanchor=a.allow_reanchor)
    else:
        print('  --raw 없음: results 곡선 끝에서 그대로 쓴다')
    eq = refresh_c032(eq)
    eq = _check_regression(eq, OUT / 'equity_daily.csv')
    eq.to_csv(OUT / 'equity_daily.csv', float_format='%.6f')
    print('equity_daily.csv', eq.index.min().date(), '~', eq.index.max().date(),
          len(eq), '행  열', list(eq.columns))
    for c in eq.columns:
        s_ = eq[c].dropna()
        print(f'   {c:6s} {s_.index[0].date()} ~ {s_.index[-1].date()}  {len(s_)}행')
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

    print('CAGR 연수 기준: (end-start).days / 365.25  (252 거래일 아님, +1 없음)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
