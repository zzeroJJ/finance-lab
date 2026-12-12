from pathlib import Path

p = Path("projects/coin/prereg.md")
s = p.read_text(encoding="utf-8")

toc = ("| [C107](#c107) | ETH 내재변동성이 BTC 대비 쌀 때 ETH/BTC 비중을 키우는가 (상대 변동성) "
       "| (이 절 커밋) | 실행 전 (사전등록) | [results.md](experiments/C107_eth_btc_vol/results.md) |\n")
i = s.index("| [C106](#c106) |")
j = s.index("\n", i) + 1
s = s[:j] + toc + s[j:]

sec = """
## C107 — ETH 내재변동성이 BTC 대비 쌀 때 ETH/BTC 비중을 키우기 (상대 변동성)

- 작성: 2026-12-13 00:55 Asia/Seoul (KST), Coin-bot
- 실행 코드: `experiments/C107_eth_btc_vol/run.py`
- 자료: `cache/raw/btc_dvol_daily.csv`, `cache/raw/eth_dvol_daily.csv` (둘 다 Deribit, 2021-03-24~2026-12-12), 현물 `spot_ethusdt_binance_1d.csv`·`spot_btcusdt_binance_1d.csv`, `cash_DTB3.csv`

### 1. C107 다섯 줄

가설 : 절대 변동성 수준은 노출 배율을 못 정했지만(C104~C106 실패), 두 자산의 상대 변동성은 ETH/BTC 상대 성과를 가른다. ETH 내재변동성이 BTC 대비 쌀 때 ETH 비중을 키우면 CAGR 이 오르고 낙폭은 늘지 않는다.

발동 정의 : q_t = 각 DVOL 의 직전 252일 백분위(shift 1). s_t = q_eth − q_btc. ETH/BTC 비중 w_t = clip(0.5 − s_t, 0, 1). 수익 = w_{t−1}·r_ethbtc,t + (1 − w_{t−1})·r_cash,t, r_ethbtc = (1+r_eth)/(1+r_btc) − 1. 대조 = 같은 평균 w 를 상수로 쓴 책.

판정 : ΔCalmar ≥ 0.15, ΔMDD ≥ 0, ΔCAGR ≥ 0, 짝지은 블록 부트 p < .10, 반쪽 둘 다 ΔCalmar > 0.

N : 설정 1개. 시행 515 → 516.

특이사항 : 절대 IV 오버레이는 여섯 번 실패했다. 이 판은 수준이 아니라 두 자산의 차이를 쓴다. ETH DVOL 이 2021-03-24 부터라 252일 워밍업 뒤인 2022-03-01 부터 잰다.

### 2. 접는 범위

미달이면 126 창, 문턱 이분법, w 범위 확대(0~1 대신 0.2~0.8), ETH/BTC 대신 알트 지수로 재시험하지 않는다. 상대 변동성 가족을 접는다.

### 3. 자기검정

- w 를 상수 0.5 로 고정하면 50/50 ETH/BTC·현금 책과 같아야 한다(최대차 0).
- 두 백분위 모두 shift(1).
"""

s = s.rstrip("\n") + "\n" + sec
p.write_text(s, encoding="utf-8")
print("ok")
