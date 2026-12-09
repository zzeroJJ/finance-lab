"""이 패키지가 쓰는 고정값 한 곳.

바꾸면 결과가 바뀌는 값만 모은다. 슬리브 규칙은 C029·C030 에서 잰 그대로다.
"""

# R0131 = 코어 80% + 알트 슬리브 20%
W_SLEEVE = 0.20          # C028 결과로 유지
W_CORE = 1.0 - W_SLEEVE

# 알트 슬리브 (C029/C030 과 같은 식)
N_SLEEVE = 4             # 상하위 종목 수. C029 에서 N=4 는 10 과 구별되지 않았다(p 0.4165)
LOOKBACK = 28            # 모멘텀 창(일)
TOPLIQ = 50              # 유동성 상위(30일 거래대금)
MIN_AGE = 60             # 상장 최소 일수
WEEKDAY = 6              # 일요일 리밸런스
VOL_TARGET = 0.40        # 연 변동성 타깃
K_CAP = 1.5              # 배율 상한
FEE = 0.0005             # 회전 1단위당 비용
ANN = 365.0

# 코어 (w29 + 난이도 게이트)
VOL_WINDOWS = (20, 30, 60)
TV = (0.4, 0.5, 0.6)
SMA_WINDOWS = (130, 140, 150, 160, 170)
BAND = 0.2
GATE_CHAIN = 1
DIFF_LOOKBACK = 7

# 프론티어
LO = '2021-11-01'
TOL = 0.05

# 빼는 심볼(스테이블·지수·금)
EXCL_RE = (r'^(USDC|BUSD|TUSD|FDUSD|USDP|DAI|EUR|GBP|AEUR|BTCDOM|DEFI|FOOTBALL|'
           r'BLUEBIRD|USDE|RLUSD|PAXG|XAUT)USDT$')
