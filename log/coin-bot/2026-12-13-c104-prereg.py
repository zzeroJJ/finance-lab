from pathlib import Path

p = Path("projects/coin/prereg.md")
s = p.read_text(encoding="utf-8")

toc = ("| [C104](#c104) | 옵션 내재변동성이 실현변동성보다 비쌀 때 코어 노출을 줄이는가 (VRP 게이트, DVOL 첫 시험) "
       "| (이 절 커밋) | 실행 전 (사전등록) | [results.md](experiments/C104_vrp_gate/results.md) |\n")
i = s.index("| [C103](#c103) |")
j = s.index("\n", i) + 1
s = s[:j] + toc + s[j:]

sec = """
## C104 — 옵션 내재변동성이 실현변동성보다 비쌀 때 노출을 줄이는가 (VRP 게이트, DVOL 첫 시험)

- 작성: 2026-12-13 00:20 Asia/Seoul (KST), Coin-bot
- 실행 코드: `experiments/C104_vrp_gate/run.py`
- 자료: `cache/raw/btc_dvol_daily.csv` (Deribit DVOL, 2021-03-24~2026-12-12, 2,090행), `cache/raw/spot_btcusdt_binance_1d.csv`, `cache/computed/r0131_daily.csv`, `cache/raw/cash_DTB3.csv`

### 1. C104 다섯 줄

가설 : 옵션 내재변동성(DVOL)이 최근 실현변동성보다 비싼 국면에서는 앞으로의 위험이 이미 가격에 들어가 있으므로, 그 정도에 비례해 노출을 줄이면 R0131 의 낙폭이 줄고 Calmar 가 오른다.

발동 정의 : VRP_t = DVOL_t − RV30_t (둘 다 연율 변동성 퍼센트). f_t = clip(z_t/2, −1, 1), z_t = (VRP_t − 직전 252관측 평균)/표준편차(min_periods=126). 배율 m = clip(1 − λ·f, 0.5, 1.5), λ = 0.50, t+1일 적용. 대조는 같은 평균 배율 상수 책(확장평균, 최소 20관측, shift 1), 같은 조달비용(1 초과분에 DTB3+0.5%p).

판정 : ΔCalmar ≥ 0.15, ΔMDD ≥ −0.5pp, 짝짓지 않은 블록 부트 p < .10, 반쪽 둘 다 > 0. MDE > 0.30 이면 판별 불가. C101 에서 배운 대로 짝지은 원형 이동 귀무(200회)의 순열 p 도 함께 적지만, 판정 줄은 위 규칙으로 낸다(규칙 교체는 YJK 결정 전이라 쓰지 않는다).

N : 설정 1개(λ=0.50). 시행 512 → 513.

특이사항 : C084(주식 VIX 기간구조 게이트)가 미달이었고 C087·C089(다른 신호로 노출 조절)도 효과가 없었다. 같은 계열이라 사전 확률을 낮게 본다. 창이 2021-09-01 부터라 5.3년이고, C095 에 따르면 이 길이에서 ΔCalmar MDE 는 0.8~1.5 다. 효과가 크지 않으면 판별 불가로 끝날 것이 미리 예상된다.

### 2. 접는 범위

미달이면 λ 격자, z 창 교체, DVOL 대신 RV 단독, VRP 문턱 이분법으로 재시험하지 않는다. VRP 게이트 가족을 접는다.

### 3. 자기검정

- f=0(배율 1 고정)이면 R0131 원본과 같아야 한다(최대차 0).
- 대조 책의 평균 배율이 주 책의 평균 배율과 1% 안에서 같아야 한다.
- DVOL 결측일은 이월하지 않고 그날을 창에서 뺀다.
"""

s = s.rstrip("\n") + "\n" + sec
p.write_text(s, encoding="utf-8")
print("ok")
