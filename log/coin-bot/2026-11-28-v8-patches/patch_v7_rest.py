"""coin-frontier v8 패치 2(수정판): README·run.py 문구."""
from pathlib import Path

H = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/dist/v7/coin-frontier')

p = H / 'README.md'
s = p.read_text(encoding='utf-8')

old = "터미널에 책별 성과 표, 프론티어 목록, 반쪽 유지율, 비중 표, 신호 상태, 최근 30일 포지션이 찍힌다."
new = ("터미널에 책별 성과 표, 프론티어 목록, 반쪽 유지율, 비중 표, 신호 상태, 최근 30일 포지션 두 벌"
       "(R0131, C032), 자료가 어디서 끝나는지가 찍힌다.")
assert old in s
s = s.replace(old, new, 1)

old = "| `results/positions_30d.csv` | 최근 30일 종목별 포지션(날짜·방향·티커·슬리브내 비중·책대비 비중) |"
new = ("| `results/positions_30d.csv` | R0131 최근 30일 종목별 포지션(날짜·방향·티커·슬리브내 비중·책대비 비중) |\n"
       "| `results/positions_c032_30d.csv` | C032 최근 30일 포지션(날짜·코어f·게이트·BTC·현금) |")
assert old in s
s = s.replace(old, new, 1)

old = "| `results/weights_latest.csv` | 마지막 결정일 비중 표(책 6행) |"
new = "| `results/weights_latest.csv` | 마지막 결정일 비중 표(책 8행, 행마다 asof 기준일) |"
assert old in s
s = s.replace(old, new, 1)

old = "## 판정은 여기 없다"
new = """## 최신이 어디까지 나오나

책마다 필요한 자료가 달라서 끝나는 날이 다르다. 실행할 때마다 화면 맨 아래 `자료 끝` 절이 그 날짜를 찍는다.

| 책 | 쓰는 자료 | 끝나는 날 (동봉분) |
|---|---|---|
| R0131 | BTC 현물 + 난이도 + 알트 선물 패널(일봉·펀딩) | 펀딩과 슬리브 표가 끝나는 날. 2026-10-31 |
| C032 | BTC 현물 + 난이도 | BTC 종가가 있는 날. 2026-11-11 |
| C005·C006·C022·B0·B2·B1 | 성과는 `books/` 산출물, 비중은 펀딩·현물 | 2026-10-31 |

11월이 비는 것은 알트 선물 패널(`cache/raw/um/`)이다. 현물, 난이도, 금리는 11월분이 들어 있다. 선물 패널을 11월까지 채우려면 `fetch.py` 로 650여 종목을 다시 받아야 하고, 그러면 R0131 도 그날까지 간다.

## 판정은 여기 없다"""
assert old in s
s = s.replace(old, new, 1)

old = ("- 성과표와 비중 장부는 `R0131`·`C005`·`B0`(BTC 매수보유)·`B2`(ETH 매수보유) 네 줄만 찍는다.")
new = ("- 성과표와 비중 장부는 `R0131`·`C032`(BTC 코어 단독)·`C005`·`B0`(BTC 매수보유) 네 줄만 찍는다.")
assert old in s
s = s.replace(old, new, 1)

old = "- `weights.py` 는 최근 30일 포지션 표를 찍고 `results/positions_30d.csv` 에 종목 단위로 쓴다."
new = ("- `weights.py` 는 최근 30일 포지션 표를 두 벌 찍는다. R0131 은 종목 단위로 `results/positions_30d.csv`, "
       "C032 는 BTC·현금 두 칸으로 `results/positions_c032_30d.csv` 에 쓴다.")
assert old in s
s = s.replace(old, new, 1)
p.write_text(s, encoding='utf-8')
print('README 갱신')

p = H / 'run.py'
s = p.read_text(encoding='utf-8')
old = """    step(f'      최근 30일 포지션은 {_rel(RESULTS / "positions_30d.csv")}, 화면 표는 위 txt 에 있다.')"""
new = """    step(f'      최근 30일 포지션은 R0131 {_rel(RESULTS / "positions_30d.csv")}, '
         f'C032 {_rel(RESULTS / "positions_c032_30d.csv")}. 화면 표는 위 txt 에 있다.')
    step('      자료가 어디서 끝나는지는 위 txt 의 자료 끝 절에 있다(책마다 다르다).')"""
assert old in s
s = s.replace(old, new, 1)
p.write_text(s, encoding='utf-8')
print('run.py 갱신')
