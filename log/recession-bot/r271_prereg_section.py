import re
p = 'projects/recession/prereg.md'
s = open(p, encoding='utf-8').read()
if '## r271' in s:
    raise SystemExit('already')
title = "## r271 — Cb2 대체 지표 스물일곱 번째 시험: 기간스프레드+Sahm+청구 모형에 실질 10년 금리(DGS10 월평균 − CPI 전년동월비) 수준(R1)·12개월 변화(R2)를 더하면 12개월 내 침체 AUC가 오르는가"
row = "| [r271](#r271) | Cb2 대체 지표 스물일곱 번째 시험: 기간스프레드+Sahm+청구 모형에 실질 10년 금리(DGS10 월평균 − CPI 전년동월비) 수준(R1)·12개월 변화(R2)를 더하면 12개월 내 침체 AUC가 오르는가 | `(실행 전 커밋)` (2026-12-21 04:08) | 사전등록 | - |\n"
m = re.search(r'^\|---\|---\|---\|---\|---\|\n', s, re.M)
s = s[:m.end()] + row + s[m.end():]
sec = """
""" + title + """

- 작성: 2026-12-21 04:08 Asia/Seoul (KST), Recession-bot
- 프로젝트: recession
- 코드 커밋(실행에 쓸 해시): 실행 전 커밋 예정
- 자료 항목: data/manifest.yaml 기존 항목(fred_dgs10, tb3ms_fred, unrate_fred, usrec_fred, icsa_fred, cpiaucsl_alfred_vintages) 재사용
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처
- 주장: 실질 10년 금리(명목 10년 국채금리 − CPI 전년동월비)의 수준(R1)과 12개월 변화(R2)는 기간스프레드(10년−3개월)+Sahm+청구 모형이 담지 않는 침체 정보를 더한다(f>0).
- 출처: 카탈로그 Cb2 대체 지표의 금리·인플레이션 축. 명목 금리와 인플레이션을 따로 본 r253(CPI YoY)·r264(DFF)·r266(DGS2)과 달리, 둘의 차이인 실질금리는 명목 수준과 별개로 긴축 정도를 나타낸다. r239 모형에 대한 실질금리 증분 시험은 첫 시험이다.
- 반대: T=DGS10−TB3MS가 이미 DGS10을 포함하므로 실질금리는 T·단기금리·물가와 겹칠 수 있다. 실질금리는 완만하게 움직여 시간 추세와 구분이 어려울 수 있다.
- 범위: 경기침체 예측(Cb2)만 본다. 실질금리를 계좌 노출·청산 축에 쓰는 것은 열지 않는다.

### 2. 발동 정의
- 표본: 공통 가용 월(1968-03 예상)부터 2025-09. T·S·C·F1·F2·y가 모두 있는 달만 쓴다. y 계산에 m+12까지 USREC 필요.
- T = DGS10 월평균 − TB3MS, S = Sahm(실업률 3개월 평균 − 직전 12개월 최소), C = 100·ln(ICSA 3개월 평균 ÷ 1년 전 3개월 평균). r239와 같다.
- y_t = 1 if USREC in t+1..t+12(확정치 `usrec_fred`).
- 원천: `data/raw/fred_dgs10_20261113.csv`(DGS10 일별 월평균), `data/raw/cpiaucsl_alfred_vintages.csv`(현재 빈티지 realtime_end 9999-12-31 CPI-SA 월별, r253과 같은 판독).
- I_t = 100·ln(CPI_t ÷ CPI_{t−12}) (CPI 전년동월비, %). F_t = DGS10 월평균 − I_t (실질 10년 금리, %).
- R1: F1 = F_t (수준).
- R2: F2 = F_t − F_{t−12} (12개월 변화, %p).
- M1 = T + S + C(r239의 M2). R1: M2 = M1 + F1. R2: M2 = M1 + F2.
- 확장 창 로지스틱(최소 120개월), 평가 시작은 최소 훈련 120개월 뒤(1978-03 예상)부터 2025-09. f = AUC(M2) − AUC(M1).
- 판정: A f>0, B 블록(24개월) 부트스트랩 2,000회 Holm m=2 보정 후 p<.05(각 행 p<.025), C 반쪽 분할 둘 다 f>0. D(MDE80 = 2.8016·SE, δ* 0.02)는 보고만. N=2.
- 접는 범위: 두 행 모두 A 거짓이면 Cb2 실질금리 축을 접는다.

### 3. 특이사항
- 자료: 새 자료 0. `fred_dgs10_20261113.csv`(md5 bdb529df), `tb3ms_fred.csv`(159ea351), `unrate_fred.csv`(456052c3), `usrec_fred.csv`(b03e211a), `icsa_fred.csv`(422e102f), `cpiaucsl_alfred_vintages.csv`(33bd8b2d, 현재 빈티지만·과거 빈티지 판독은 안 함·발표 시차 미반영).
- Cb2 스물일곱 번째 시험. 1968-03~2025-09 691개월 예상, 평가 1978-03~2025-09 571개월 예상(양성 추정 124개월). r269·r244와 같은 표본 크기다.
- CPI·DGS10·단기금리는 각각 r253·r264·r266에서 증분 시험을 거쳤고 Holm 통과 없이 미확정이었다. 실질금리는 두 원천의 차이로 새 특징이지만 같은 파일 재사용이라 표본 밖 확인은 아니다.
- 판정 규칙은 2026-12-20 고시(A·B·C, D는 보고만)를 따른다. D(검정력)는 판정에 쓰지 않고 보고만 한다.

### 4. 자기검정
- 항등식: M1 대 자기 자신 f=0.
- 달력: 표본 월 간격 최대 1.
- 결정성: 두 번 실행 result.json md5 동일.
- 재현: 같은 표본에서 M1 AUC를 적는다.
- 민감도(판정 밖): 최소 훈련 60/180개월, 특징 단독 AUC, 평가 2010-01~ 구간.

### 5. 실행 기록 칸
- 사전등록 커밋: `(실행 전 커밋)`
- `data_hashes`: `fred_dgs10_20261113.csv` bdb529df, `tb3ms_fred.csv` 159ea351, `unrate_fred.csv` 456052c3, `usrec_fred.csv` b03e211a, `icsa_fred.csv` 422e102f, `cpiaucsl_alfred_vintages.csv` 33bd8b2d
- 시드: 271000
- 실행 기록: (실행 후 기입)
"""
open(p, 'w', encoding='utf-8').write(s.rstrip('\n') + '\n' + sec)
