"""coin-frontier v8 패치: C032(BTC 코어 단독) 책을 장부에 넣고, 최근 30일 포지션을 두 책 다 찍는다.

- 기준일이 책마다 다르다(R0131 은 펀딩·슬리브가 끝나는 날, C032 는 현물 종가가 있는 날).
- 자료 끝을 파일별로 찍어서 '최신이 어디까지인지' 화면에서 바로 보이게 한다.
"""
from pathlib import Path

P = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/dist/v7/coin-frontier/weights.py')
s = P.read_text(encoding='utf-8')

# A. 머리말
old = "  C022   펀딩 문턱 캐리. f = 0~1 게이트. 현물 +f, 무기한 -f\n"
new = ("  C022   펀딩 문턱 캐리. f = 0~1 게이트. 현물 +f, 무기한 -f\n"
       "  C032   BTC 코어 단독. 코어 100%(1포지션). 슬리브 없음, 펀딩 없음\n")
assert old in s
s = s.replace(old, new, 1)

# B. 화면 책, 금지목록, 이름
old = "SHOW = ('R0131', 'C005', 'B0', 'B2')  # B0 BTC 매수보유, B2 ETH 매수보유"
new = "SHOW = ('R0131', 'C032', 'C005', 'B0')  # B0 BTC 매수보유, B2 ETH 매수보유"
assert old in s
s = s.replace(old, new, 1)

old = "FORBID = ['R0131', 'C005', 'C006', 'C022', 'B0', 'B2', 'B1']"
new = "FORBID = ['R0131', 'C032', 'C005', 'C006', 'C022', 'B0', 'B2', 'B1']"
assert old in s
s = s.replace(old, new, 1)

old = "       'C022': '펀딩 문턱 캐리', 'B0': 'BTC 매수보유', 'B2': 'ETH 매수보유',"
new = ("       'C022': '펀딩 문턱 캐리', 'C032': 'BTC 코어 단독',\n"
       "       'B0': 'BTC 매수보유', 'B2': 'ETH 매수보유',")
assert old in s
s = s.replace(old, new, 1)

# C. 난이도 파일 끝 날짜 도우미
old = "def funding_daily():"
new = '''def diff_end():
    """난이도 원자료의 마지막 날. 게이트는 이 날 이후 값을 이월해 쓴다."""
    d = pd.read_csv(DATA / 'btc_difficulty.csv', header=None, names=['date', 'value'])
    return pd.to_datetime(d['date']).max()


def funding_daily():'''
assert old in s
s = s.replace(old, new, 1)

# D. C032 계열(현물만 쓰므로 펀딩·슬리브에 묶이지 않는다)
old = """    target = base * mult
    held = target.shift(1)
"""
new = """    target = base * mult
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
"""
assert old in s
s = s.replace(old, new, 1)

# E. books 에 C032
old = "        'C022': dict(spot=f_now, perp=-f_now, eth=0.0, alt=0.0),"
new = ("        'C022': dict(spot=f_now, perp=-f_now, eth=0.0, alt=0.0),\n"
       "        'C032': dict(spot=w32, perp=0.0, eth=0.0, alt=0.0),")
assert old in s
s = s.replace(old, new, 1)

# F. 표 아래에 기준일 안내
old = "    L.append(f'  (화면은 {SHOW} 만. 전체 {len(rows)}책은 results/weights_latest.csv)')"
new = ("    L.append(f'  (화면은 {SHOW} 만. 전체 {len(rows)}책은 results/weights_latest.csv)')\n"
       "    L.append(f'  기준일: R0131·캐리 책 {end.date()}, C032 {spot_end.date()} "
       "(현물만 쓰므로 더 간다)')")
assert old in s
s = s.replace(old, new, 1)

# G. 신호 상태에 C032 줄
old = """    L.append(f"C022 게이트 f {f_now:.2f} -> 현물 {f_now * 100:.0f}% 롱 / 무기한 {f_now * 100:.0f}% 숏")"""
new = """    L.append(f"C022 게이트 f {f_now:.2f} -> 현물 {f_now * 100:.0f}% 롱 / 무기한 {f_now * 100:.0f}% 숏")
    L.append(f"C032 코어 기준 {float(base32.loc[spot_end]):.3f} x 게이트 "
             f"{float(mult32.loc[spot_end]):.1f} (난이도 7일 "
             f"{'상승' if bool(gate32.loc[spot_end]) else '하락'}) = 목표 {w32:.3f}, "
             f"전일 보유 {h32:.3f}")"""
assert old in s
s = s.replace(old, new, 1)

# H. R0131 30일 표 제목에 기준 명시 + C032 30일 표와 자료 끝 절을 뒤에 붙인다
old = """    last_day = days[-1]
    sl_last = pos[pos['date'] == last_day].sort_values('w')"""
new = """    last_day = days[-1]
    sl_last = pos[pos['date'] == last_day].sort_values('w')"""
assert old in s

# 자료 끝 절과 C032 표는 슬리브 표 절 뒤(1년 장부 앞)에 넣는다
old = """    # 1년 일별 장부도 남긴다
    lo = end - pd.Timedelta(days=365)"""
new = '''    # C032 최근 30일 포지션. 1포지션이라 BTC 비중과 현금만 나온다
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
    lo = end - pd.Timedelta(days=365)'''
assert old in s
s = s.replace(old, new, 1)

# I. 1년 장부에 C032 열 추가
old = """    pos1['R0131_book_BTC'] = 0.8 * pos1['R0131_held']"""
new = """    pos1['R0131_book_BTC'] = 0.8 * pos1['R0131_held']
    pos1 = pos1.join(pd.DataFrame({'C032_base': base32, 'C032_gate': mult32,
                                   'C032_held': held32}), how='left')"""
assert old in s
s = s.replace(old, new, 1)

P.write_text(s, encoding='utf-8')
print('weights.py 패치 완료')
