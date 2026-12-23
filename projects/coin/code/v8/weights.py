"""목표 비중 장부 — 책별 지금 들고 있어야 할 비중과 신호 상태.

run.py 를 돌린 뒤 같은 폴더에서 `python weights.py` 로 실행한다. cache/raw 만 읽는다.

  python weights.py          표를 찍고 results/ 에 세 파일을 쓴다
  python weights.py --quiet  파일만 쓴다

책과 비중
  R0131  코어 80% + 알트 슬리브 20%. 코어 target = w29(변동성·SMA 비율, 0.2 밴드) x 난이도 게이트
         알트 슬리브는 상하위 4종목씩(C029 N=4). 보유는 cache/raw/sleeve_positions_1y.csv 에 얼려 있고,
         --fetch 로 원자료를 새로 받으면 cache/computed/sleeve_positions_1y.csv 를 먼저 본다
  C005   BTC 현물 롱 + 무기한 숏(델타중립 캐리). 상시 노출 1.0/1.0
  C006   같은 책, Coinbase 현물 기준
  C022   펀딩 문턱 캐리. f = 0~1 게이트. 현물 +f, 무기한 -f
  C032   BTC 코어 단독. 코어 100%(1포지션). 슬리브 없음, 펀딩 없음
  B0     BTC 매수보유
  B2     ETH 매수보유
  B1     현금(DTB3)

현금 = 1 - 총노출. 음수면 차입이다. 캐리 책은 두 다리를 다 세므로 총노출 2.0 이다.
알트 슬리브 20%는 얼린 표에서 읽는다. 수익 계열은 cache/raw/r0131_daily.csv 에 들어 있고,
보유 목록은 cache/raw/sleeve_weights_1y.csv 에 있다. 슬리브 규칙(모멘텀 28일, 유동성 상위 50,
역변동성, 변동성 타깃 40%, 주간)은 여기서 다시 계산하지 않는다.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE / 'cache' / 'raw'
OUT = HERE / 'results'
ANN = 365.0
SHOW = ('R0131', 'C032', 'C005', 'B0')  # B0 BTC 매수보유, B2 ETH 매수보유
SLV_W = 0.20  # R0131 안의 알트 슬리브 몫(C028 결과대로 유지)
SLV_N = 4     # 상하위 종목 수(C029 N=4)
QUIET = '--quiet' in sys.argv

FORBID = ['R0131', 'C032', 'C005', 'C006', 'C022', 'B0', 'B2', 'B1']
KOR = {'R0131': 'BTC 코어 추세', 'C005': 'BTC 캐리(Binance)', 'C006': 'BTC 캐리(Coinbase)',
       'C022': '펀딩 문턱 캐리', 'C032': 'BTC 코어 단독',
       'B0': 'BTC 매수보유', 'B2': 'ETH 매수보유',
       'B1': '현금'}


def load_close():
    d = pd.read_csv(DATA / 'spot_btcusdt_binance_1d.csv', parse_dates=['date'], index_col='date')
    return d.close.astype(float).sort_index()


def sma(s, n):
    return s.rolling(n).mean()


def band(w, th=0.2):
    o = w.copy()
    cur = np.nan
    for i, v in enumerate(w.values):
        if np.isnan(v):
            o.iloc[i] = np.nan
            continue
        if np.isnan(cur) or abs(v - cur) >= th or (v == 0 and cur != 0):
            cur = v
        o.iloc[i] = cur
    return o


def w29(c):
    """R0131 기준 비중. b6.w29 와 같은 식."""
    vol = {L: np.log(c).diff().rolling(L).std() * np.sqrt(ANN) for L in (20, 30, 60)}
    ens = sum((c > sma(c, n)).astype(float).where(sma(c, n).notna())
              for n in (130, 140, 150, 160, 170)) / 5.0
    raw = sum((tv / vol[L]).clip(upper=1.5) for L in (20, 30, 60) for tv in (.4, .5, .6)) / 9.0 * ens
    return band(raw)


def diff_gate(index):
    """난이도 7일 상승 게이트. 원자료를 하루 미루고 쓴다(chain L=1)."""
    d = pd.read_csv(DATA / 'btc_difficulty.csv', header=None, names=['date', 'value'])
    s = pd.Series(d['value'].astype(float).values, pd.to_datetime(d['date'])).sort_index()
    grid = pd.date_range(s.index.min(), index.max(), freq='D')
    s = s.reindex(grid).ffill().shift(1)
    return (s.pct_change(7) > 0).reindex(index).fillna(False).astype(bool)


def diff_end():
    """난이도 원자료의 마지막 날. 게이트는 이 날 이후 값을 이월해 쓴다."""
    d = pd.read_csv(DATA / 'btc_difficulty.csv', header=None, names=['date', 'value'])
    return pd.to_datetime(d['date']).max()


def funding_daily():
    d = pd.read_csv(DATA / 'um' / 'fr' / 'BTCUSDT.csv', header=None)
    t = pd.to_numeric(d[0], errors='coerce')
    d = d[t.notna()]
    idx = pd.to_datetime(t[t.notna()].astype('int64'), unit='ms').dt.floor('D')
    return pd.Series(d.iloc[:, -1].astype(float).values, idx).groupby(level=0).sum().sort_index()


def cash_rate(index):
    d = pd.read_csv(DATA / 'cash_DTB3.csv')
    d.columns = ['date', 'dtb3']
    d['date'] = pd.to_datetime(d['date'])
    s = d.set_index('date')['dtb3'].astype(float) / 100.0
    return s.reindex(pd.date_range(s.index.min(), index.max(), freq='D')).ffill()


def main():
    c_all = load_close()
    c22_all = pd.read_csv(DATA / 'books' / 'C022.csv', index_col=0, parse_dates=True)
    fr_all = funding_daily()
    # 현물과 펀딩이 겹치는 마지막 날을 결정일로 쓴다. C022 f 는 마지막 값이면 이월한다
    # 2026-12-24 CI 전환: GitHub Actions 러너(미국)에서 바이낸스 API 가 451 로 막혀
    # 펀딩 원자료가 월별 파일로만 늘어난다. 펀딩은 비중 계산에 쓰이지 않고 통계에만
    # 쓰이므로 결정일은 현물 종가 끝으로 잡는다. 정상 운영(수집 후)에서는 펀딩 끝이
    # 현물 끝과 같거나 뒤라 값이 달라지지 않는다.
    end = c_all.index[-1]
    if fr_all.index[-1] < end:
        print(f'  ! 펀딩 원자료는 {fr_all.index[-1].date()} 까지만 있다(가격은 {end.date()}). 결정일은 가격 끝으로 간다')
    c = c_all.loc[:end]
    gate = diff_gate(c.index)
    base = w29(c)
    mult = pd.Series(np.where(gate, 1.0, 0.5), c.index)
    target = base * mult
    held = target.shift(1)

    # C032 는 BTC 현물만 쓴다. 펀딩과 슬리브 표가 끝나는 날에 묶이지 않고 종가가 있는 날까지 간다
    spot_end = c_all.index[-1]
    gate32 = diff_gate(c_all.index)
    base32 = w29(c_all)
    mult32 = pd.Series(np.where(gate32, 1.0, 0.5), c_all.index)
    target32 = base32 * mult32
    held32 = target32.shift(1)
    w32 = float(target32.loc[spot_end])
    h32 = float(held32.loc[spot_end]) if pd.notna(held32.loc[spot_end]) else 0.0

    c22 = c22_all.loc[:end]
    f22 = c22['f'].astype(float)
    theta = float(c22['theta'].iloc[-1])
    f_now = float(f22.dropna().iloc[-1])

    fr = fr_all.loc[:end]
    fr7 = float(fr.tail(7).mean() * ANN)
    fr30 = float(fr.tail(30).mean() * ANN)
    tb = float(cash_rate(c.index).loc[end])
    vol30 = float(np.log(c).diff().rolling(30).std().iloc[-1] * np.sqrt(ANN))

    w = float(target.loc[end])
    h = float(held.loc[end]) if pd.notna(held.loc[end]) else 0.0

    # 슬리브 실제 총노출(배율 k 때문에 20%를 다 못 채운다). 표가 없으면 20%로 둔다
    pp = HERE / 'cache' / 'computed' / 'sleeve_positions_1y.csv'
    if not pp.is_file():
        pp = DATA / 'sleeve_positions_1y.csv'
    alt_now = SLV_W
    pos = None
    if pp.is_file() and pp.stat().st_size > 40:
        try:
            _p = pd.read_csv(pp, parse_dates=['date'])
        except Exception:  # noqa: BLE001
            _p = None
        if _p is not None and len(_p):
            _d = _p['date'].max()
            alt_now = SLV_W * float(_p[_p['date'] == _d]['w'].abs().sum())
            pos = _p
    books = {
        'R0131': dict(spot=0.8 * w, perp=0.0, eth=0.0, alt=round(alt_now, 6)),
        'C005': dict(spot=1.0, perp=-1.0, eth=0.0, alt=0.0),
        'C006': dict(spot=1.0, perp=-1.0, eth=0.0, alt=0.0),
        'C022': dict(spot=f_now, perp=-f_now, eth=0.0, alt=0.0),
        'C032': dict(spot=w32, perp=0.0, eth=0.0, alt=0.0),
        'B0': dict(spot=1.0, perp=0.0, eth=0.0, alt=0.0),
        'B2': dict(spot=0.0, perp=0.0, eth=1.0, alt=0.0),
        'B1': dict(spot=0.0, perp=0.0, eth=0.0, alt=0.0),
    }
    rows = []
    for k in FORBID:
        b = books[k]
        gross = abs(b['spot']) + abs(b['perp']) + abs(b['eth']) + abs(b['alt'])
        cash = 1.0 - gross
        rows.append(dict(book=k, name=KOR[k], BTC_spot=round(b['spot'], 6),
                         BTC_perp=round(b['perp'], 6), ETH_spot=round(b['eth'], 6),
                         alt_sleeve=round(b['alt'], 6),
                         cash=round(cash, 6), gross=round(gross, 6),
                         net=round(b['spot'] + b['perp'] + b['eth'] + b['alt'], 6),
                         asof=str(spot_end.date()) if k == 'C032' else str(end.date())))

    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT / 'weights_latest.csv', index=False)

    hist = pd.DataFrame({'close': c.round(2), 'R0131_base': base.round(6),
                         'R0131_gate': mult.round(3), 'R0131_target': target.round(6),
                         'R0131_held': held.round(6)})
    hist['C022_f'] = f22.reindex(hist.index).fillna(0.0).round(3)
    hist['funding_ann_7d'] = (fr.rolling(7).mean() * ANN).reindex(hist.index)
    hist['funding_ann_30d'] = (fr.rolling(30).mean() * ANN).reindex(hist.index)
    hist.index.name = 'date'
    hist.to_csv(OUT / 'weights_daily.csv', float_format='%.6f')

    L = []
    L.append(f'목표 비중 장부  결정일 {end.date()}  다음 날부터 적용')
    L.append(f'현금 = 1 - 총노출. 음수면 차입. 캐리 책은 다리 둘을 다 세므로 총노출 2.00. '
             f'R0131 알트 칸은 슬리브 실제 총노출({alt_now * 100:.1f}%)이다')
    L.append(f'R0131·캐리 기준일 {end.date()}. 현물은 {c_all.index[-1].date()} 까지 있지만 '
             f'펀딩과 슬리브 표가 {end.date()} 에서 끝나 여기서 멈춘다. 책별 끝은 맨 아래 자료 끝 절')
    L.append('')
    L.append(f"{'책':7} {'BTC현물':>8} {'BTC무기한':>9} {'ETH현물':>8} {'알트슬리브':>10} {'현금':>8}"
             f" {'총노출':>7} {'순노출':>7}")
    for r in rows:
        if r['book'] not in SHOW:
            continue
        L.append(f"{r['book']:7} {r['BTC_spot'] * 100:7.1f}% {r['BTC_perp'] * 100:8.1f}%"
                 f" {r['ETH_spot'] * 100:7.1f}% {r['alt_sleeve'] * 100:9.1f}%"
                 f" {r['cash'] * 100:7.1f}% {r['gross'] * 100:6.1f}% {r['net'] * 100:6.1f}%")
    L.append(f'  (화면은 {SHOW} 만. 전체 {len(rows)}책은 results/weights_latest.csv)')
    L.append(f'  기준일: R0131·캐리 책 {end.date()}, C032 {spot_end.date()} (현물만 쓰므로 더 간다)')
    L.append('')
    L.append('  '.join(f'{k} {KOR[k]}' for k in FORBID))
    L.append('')
    L.append('신호 상태')
    L.append(f"BTC 종가 {float(c.loc[end]):,.0f}  변동성30 {vol30 * 100:.1f}%  현금이자 {tb * 100:.2f}%")
    L.append(f"R0131 코어 기준 {float(base.loc[end]):.3f} x 게이트 {float(mult.loc[end]):.1f}"
             f" (난이도 7일 {'상승' if bool(gate.loc[end]) else '하락'}) = 목표 {w:.3f}, 전일 보유 {h:.3f}")
    L.append(f"  책 전체로는 코어 80% x {w:.3f} = BTC {0.8 * w * 100:.1f}%, 알트 슬리브 20%")
    L.append(f"펀딩 연율 7일 {fr7 * 100:+.2f}%  30일 {fr30 * 100:+.2f}%  문턱(C022 theta) {theta * 100:.2f}%")
    L.append(f"C022 게이트 f {f_now:.2f} -> 현물 {f_now * 100:.0f}% 롱 / 무기한 {f_now * 100:.0f}% 숏")
    L.append(f"C032 코어 기준 {float(base32.loc[spot_end]):.3f} x 게이트 "
             f"{float(mult32.loc[spot_end]):.1f} (난이도 7일 "
             f"{'상승' if bool(gate32.loc[spot_end]) else '하락'}) = 목표 {w32:.3f}, "
             f"전일 보유 {h32:.3f}")
    L.append('')
    # 슬리브 보유: 얼린(또는 방금 계산한) 표에서 날짜별 목표 비중을 읽는다
    pos_path = HERE / 'cache' / 'computed' / 'sleeve_positions_1y.csv'
    if not pos_path.is_file() or pos_path.stat().st_size <= 40:
        pos_path = DATA / 'sleeve_positions_1y.csv'
    if pos is None:
        pos = pd.read_csv(pos_path, parse_dates=['date'])
    pos['ticker'] = pos['ticker'].str.replace('USDT', '', regex=False)
    pos['book_w'] = pos['w'] * SLV_W

    # 오늘 포함 최근 30일 장부. 슬리브 보유표가 끝나는 날까지만 찍는다
    pos_end = pos['date'].max()
    ok_days = hist.index[hist['R0131_held'].notna()]
    days = ok_days[ok_days <= pos_end][-30:]
    lines, recs = [], []
    for d in days:
        bt = 0.8 * float(hist.loc[d, 'R0131_held'])
        sl = pos[pos['date'] == d].sort_values('book_w', ascending=False)
        alt = float(sl['w'].abs().sum()) * SLV_W
        longs = [f"{r.ticker} {r.book_w * 100:.1f}" for r in sl.itertuples() if r.w > 0]
        shorts = [f"{r.ticker} {abs(r.book_w) * 100:.1f}" for r in sl.itertuples() if r.w < 0]
        lines.append((str(d.date()), bt * 100, alt * 100, ' '.join(longs), ' '.join(shorts)))
        for r in sl.itertuples():
            recs.append(dict(date=d.date(), side='long' if r.w > 0 else 'short',
                             ticker=r.ticker, sleeve_w=round(float(r.w), 6),
                             book_w=round(float(r.book_w), 6)))

    pd.DataFrame(recs).to_csv(OUT / 'positions_30d.csv', index=False, float_format='%.6f')

    tail = '' if len(days) == 30 else f' (슬리브 표가 {pos_end.date()} 에서 끝나 {len(days)}일만)'
    L.append(f'R0131 최근 {len(days)}일 포지션 ({days[0].date()}~{days[-1].date()}) — '
             f'비중은 책 자본 대비 %{tail}')
    L.append('')
    L.append(f"{'날짜':11} {'BTC':>6} {'알트':>6}   {'롱':<46} {'숏'}")
    for d, bt, alt, lo_, sh in lines:
        L.append(f'{d:11} {bt:6.1f} {alt:6.1f}   {lo_:<46} {sh}')
    L.append('')
    L.append(f'  BTC = 코어 목표 x 80%, 알트 = 슬리브 20% x 슬리브 총노출.')
    L.append(f'  종목 옆 숫자는 그 종목의 책 대비 %. 슬리브 총노출은 20%를 다 못 채운다(배율 k).')
    L.append(f'  슬리브는 상하위 {SLV_N}종목씩, 일요일 리밸런스라 같은 줄이 여러 날 반복된다.')
    L.append(f'  일별 전체는 results/positions_30d.csv')

    last_day = days[-1]
    sl_last = pos[pos['date'] == last_day].sort_values('w')
    if len(sl_last):
        gross = float(sl_last['w'].abs().sum())
        # 리밸런스 날짜: 배율 k 가 매일 바뀌어 비중 크기는 매일 변한다.
        # 구성 비율(슬리브내 몫)로 찾아야 마지막 일요일 리밸런스가 나온다.
        reb = sl_last['date'].max()
        prev = None
        pv = pos.groupby('date')
        for d in sorted(pos['date'].unique()):
            g = pv.get_group(d)
            s = g['w'].abs().sum()
            snap = tuple(sorted((t, round(float(v) / s, 6)) for t, v in zip(g['ticker'], g['w']))) if s else ()
            if snap != prev:
                reb, prev = d, snap
        sl_last = sl_last.assign(date=reb.date())
        L.append('')
        L.append(f'알트 슬리브 보유 {reb.date()} 리밸런스 '
                 f'(자료 끝 {last_day.date()}) — R0131 책의 {SLV_W * 100:.0f}%, 상하위 {SLV_N}종목씩')
        L.append(f"{'티커':10} {'방향':4} {'슬리브내':>9} {'책대비':>8} {'비중몫':>7}")
        for r in sl_last.itertuples():
            share = abs(r.w) / gross * 100
            L.append(f"{r.ticker:10} {'롱' if r.w > 0 else '숏':4} {r.w * 100:+8.2f}%"
                     f" {r.book_w * 100:+7.2f}% {share:6.1f}%")
        L.append(f'  {len(sl_last)}종목, 슬리브 총노출 {gross:.3f}, 숏 {int((sl_last["w"] < 0).sum())}개')
        L.append(f'  (슬리브내 = 슬리브 자본 대비, 책대비 = 전체 책 대비)')
        sl_last.to_csv(OUT / 'sleeve_latest.csv', index=False, float_format='%.6f')

    # C032 최근 30일 포지션. 1포지션이라 BTC 비중과 현금만 나온다
    h32df = pd.DataFrame({'base': base32, 'gate': mult32, 'held': held32})
    d32 = h32df.index[-30:]
    L.append('')
    L.append(f'C032 최근 {len(d32)}일 포지션 ({d32[0].date()}~{d32[-1].date()}) — '
             f'BTC 코어 100%, 1포지션')
    L.append('')
    L.append(f"{'날짜':11} {'코어f':>6} {'게이트':>5} {'BTC':>6} {'현금':>6}")
    recs32 = []
    for d in d32:
        b = float(h32df.loc[d, 'base'])
        g = float(h32df.loc[d, 'gate'])
        hd = h32df.loc[d, 'held']
        bt = float(hd) if pd.notna(hd) else 0.0
        L.append(f'{str(d.date()):11} {b:6.3f} {g:5.1f} {bt * 100:6.1f} {100 - bt * 100:6.1f}')
        recs32.append(dict(date=d.date(), core_f=round(b, 6), gate=g,
                           BTC=round(bt, 6), cash=round(1 - bt, 6)))
    pd.DataFrame(recs32).to_csv(OUT / 'positions_c032_30d.csv', index=False,
                                float_format='%.6f')
    L.append('')
    L.append('  BTC = 코어 목표(보유 기준) x 100%. 현금 = 1 - BTC. 음수면 차입이다.')
    L.append('  알트도 펀딩도 안 쓰므로 슬리브 표가 끝난 뒤도 나온다.')
    L.append(f'  일별 전체는 results/positions_c032_30d.csv')

    L.append('')
    L.append('자료 끝 — 책마다 다르다')
    L.append(f'  BTC 현물 {spot_end.date()}   난이도 {diff_end().date()}   '
             f'펀딩 {fr_all.index[-1].date()}   슬리브 표 {pos_end.date()}')
    L.append(f'  R0131 은 펀딩·슬리브가 끝나는 {end.date()} 까지, '
             f'C032 는 현물만 쓰므로 {spot_end.date()} 까지 나온다')
    if diff_end() < spot_end:
        L.append(f'  난이도가 {diff_end().date()} 에서 끝나 {diff_end().date()} 이후 게이트는 '
                 '그 값을 이월해 쓴다(신호가 아니라 자료 한계)')
    L.append('  11월이 비는 것은 알트 선물 패널(um/kl, um/fr)이다. 현물·난이도·금리는 11월이 있다')

    # 1년 일별 장부도 남긴다
    lo = end - pd.Timedelta(days=365)
    y1 = hist[(hist.index > lo) & hist['R0131_target'].notna()]
    pos1 = y1[['close', 'R0131_base', 'R0131_gate', 'R0131_target', 'R0131_held',
               'C022_f', 'funding_ann_7d', 'funding_ann_30d']].copy()
    pos1['R0131_book_BTC'] = 0.8 * pos1['R0131_held']
    pos1 = pos1.join(pd.DataFrame({'C032_base': base32, 'C032_gate': mult32,
                                   'C032_held': held32}), how='left')
    pos1.index.name = 'date'
    pos1.to_csv(OUT / 'weights_1y.csv', float_format='%.6f')
    L.append('')
    L.append(f'  일별 지표 1년치는 results/weights_1y.csv, 어제까지 목표는 results/weights_daily.csv')

    res = OUT / 'results.json'
    if res.is_file():
        try:
            j = json.loads(res.read_text(encoding='utf-8'))
            row = next(r0 for r0 in j['rows'] if r0['book'] == 'R0131')
            L.append(f"run.py 대조: R0131 {row['start']}~{row['end']} CAGR {row['cagr'] * 100:.2f}%"
                     f" MDD {row['mdd'] * 100:.2f}% (이 장부는 비중만 낸다)")
        except Exception:  # noqa: BLE001
            pass
    L.append('R0131 은 측정 책이고 등급은 C024·C025 표를 따른다. 비중은 규칙 값이지 매매 지시가 아니다.')

    text = '\n'.join(L) + '\n'
    (OUT / 'weights_latest.txt').write_text(text, encoding='utf-8')
    if not QUIET:
        print(text, end='')
    print('')
    print(f'저장 {OUT / "weights_latest.csv"}  행 {len(rows)}')
    print(f'저장 {OUT / "weights_daily.csv"}  행 {len(hist)}')
    print(f'저장 {OUT / "weights_latest.txt"}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
