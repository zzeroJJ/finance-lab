from pathlib import Path

H = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/dist/v7/coin-frontier')

p = H / 'weights.py'
s = p.read_text(encoding='utf-8')
old = """    L.append(f'자료 끝: 현물 {c_all.index[-1].date()}, 펀딩·C022 {end.date()}. 셋이 겹치는 {end.date()} 기준')"""
new = """    L.append(f'R0131·캐리 기준일 {end.date()}. 현물은 {c_all.index[-1].date()} 까지 있지만 '
             f'펀딩과 슬리브 표가 {end.date()} 에서 끝나 여기서 멈춘다. 책별 끝은 맨 아래 자료 끝 절')"""
assert old in s
s = s.replace(old, new, 1)
p.write_text(s, encoding='utf-8')

p = H / 'README.md'
s = p.read_text(encoding='utf-8')
old = "## 화면에 무엇이 나오나 (v7)"
new = "## 화면에 무엇이 나오나 (v8)"
assert old in s
s = s.replace(old, new, 1)
p.write_text(s, encoding='utf-8')
print('기준일 문구, README 제목 갱신')
