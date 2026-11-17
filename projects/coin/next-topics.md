---
status: active
owner_bot: Rakazo
updated: 2026-11-17
---
# 다음 연구 후보 (2026-11-17, C008 결과 뒤)

> 요약: C007(평균회귀)·C008(변동성 크로스섹션)을 닫은 뒤 문헌과 웹을 훑어 만든 후보 목록이다. 아직 사전등록이 아니고, YJK가 고른 것만 다섯 줄로 잠근다.

## 지금까지 덮은 축

| 축 | 시행 수 | 상태 |
|---|---|---|
| 방향 타이밍(롱온리 게이트) | 293 | 소진. C004에서 유효 신호 1.30 |
| 보유비용(펀딩 캐리) | 2 (C005·C006) | 미확정. MDE > δ* |
| 평균회귀(단일 자산) | 1 (C007) | FAIL. 부호가 반대 |
| 횡단면·변동성 | 1 (C008) | FAIL. 접음 |
| 횡단면·모멘텀 | 1 (R0003·R0004) | FAIL (원 저장소) |
| **브레드스·내부 확산** | 0 | 없음 |
| **리드랙·정보 확산** | 0 | 없음 |
| **횡단면·단기 되돌림** | 0 | 없음 |
| **왜도·점프** | 0 | 없음 |

## 후보 1 — 브레드스 타이밍 (추세 계열, 단일 자산) — 2026-11-17 C009로 닫힘 (미확정, 판정 불가)

- 가설: 상위 100종목 중 50일선 위에 있는 비율이 높을수록 다음 주 BTC 노출을 키우는 게 낫다. 지수가 아니라 **시장 내부 확산**을 신호로 쓴다.
- 왜 새 축인가: 지금까지 293 시행은 전부 BTC 자기 가격(과 금·금리·달러)에서 신호를 뽑았다. 다른 종목의 상태를 신호로 쓴 시험은 0건이다.
- 자료: `um_perp_klines_c004`(980심볼, 2020-01-01~). 브레드스는 생존편향에 덜 민감하다(그날 살아 있는 종목의 50일선 위 비율이라 사라진 종목이 과거 행을 오염시키지 않는다).
- 검정력: 2021-08 이후 1,855일이면 `SE(SR) ≈ 0.45`, `MDE ≈ 1.25`. C008과 같은 수준이다. 2020년까지 쓰면 조금 낫지만 종목 수가 25개라 브레드스가 거칠다.
- 사전 확률: 중간. 내부 확산은 주식에서 고전적 타이밍 신호지만 암호화폐 일별 자료로 유의하게 나온다는 근거를 찾지 못했다. 이 저장소에서는 처음이다.
- 결과: C009 β +7.42bp, t 0.77, MDE 26.97 > δ* 10. δ*를 80%로 잡으려면 13,500일 필요. 무작위 100종목 브레드스도 +5.92bp를 내 관측값이 70백분위. 사전등록 접는 범위 발동.
- 판정 틀: C007과 같은 기울기 회귀(`w_t = clip(0.5 + a·f_t, 0, 1)`)를 쓰면 δ* 10bp/일 논리를 그대로 재사용할 수 있다.

## 후보 2 — BTC → 알트 리드랙 (정보 확산)

- 가설: BTC가 크게 움직인 날 알트가 같은 방향으로 덜 움직였으면 다음 1~2일에 따라온다(제한된 주의).
- 문헌: "Cross-cryptocurrency return predictability"(Journal of Economic Dynamics and Control 163, 2024)가 코인 간 수익 예측성과 스필오버·제한된 주의 메커니즘을 보고한다.
- 자료: UM 패널. 시장중립으로 만들면 C008과 같은 달러중립 구조를 재사용한다.
- 검정력: C008과 같다(`MDE ≈ 1.25`).
- 사전 확률: 중간. 다만 C007에서 BTC 자체는 5일 지속(β −14bp)이 나왔고 C008에서 고변동 숏이 수익원이었다. 리드랙은 그 둘과 겹칠 수 있어 상관을 먼저 재야 한다.
- 위험: 알트의 BTC 베타가 0.56~0.63이라 "BTC에 뒤늦게 따라온다"와 "그냥 베타"를 구분해야 한다. 시장중립·베타조정이 사전등록에 들어가야 한다.

## 후보 3 — 횡단면 단기 되돌림 (평균회귀의 횡단면판)

- 가설: 1~3일 수익률 하위 분위를 롱, 상위를 숏.
- 문헌: Nakagawa & Sakemoto, "New behaviorally-based cross-sectional reversal portfolios in the cryptocurrency market and market uncertainty"(Finance Research Letters 85, 2025)가 형성기 최저가를 앵커로 쓰는 분해를 제안하고, 암호화폐 횡단면 단기 되돌림이 널리 나타난다고 보고한다.
- 검정력: `MDE ≈ 1.25`.
- 사전 확률: 낮음~중간. C007에서 단일 자산 5일은 지속이었고, C008에서 횡단면 축이 한 번 FAIL 났다. 다만 되돌림은 C008(변동성)과 다른 신호다.
- 주의: C008의 접는 범위는 "변동성 크로스섹션"에 걸린 것이지 횡단면 전체가 아니다. 그래도 횡단면 축에서 두 번째 FAIL이 나면 그 축도 접는 게 맞다.

## 후보 4 — 실현 왜도·점프 타이밍 (단일 자산)

- 가설: 30일 실현 왜도가 높으면(복권형) 다음 달 BTC 수익이 낮다. 노출을 왜도에 반비례로 건다.
- 자료: BTC 일봉만. 2017-08~2026-11, 3,374일이라 **MDE ≈ 0.93**로 이 목록에서 검정력이 가장 좋다.
- 사전 확률: 낮음. 왜도 프리미엄은 주로 횡단면에서 보고됐고 시계열 타이밍 근거는 약하다.

## 순위와 이유

1. ~~브레드스~~: C009로 닫힘(2026-11-17). 검정력 부족으로 판정 불가.
2. **리드랙**: 문헌 근거가 가장 직접적이지만 베타와 분리하는 설계가 필요하다.
3. **횡단면 되돌림**: 문헌은 있으나 횡단면 축에서 두 번째 시험이고 C008이 이미 FAIL이다.
4. **왜도**: 검정력은 제일 좋지만 사전 확률이 가장 낮다.

## 문헌 목록 (확인한 것만)

- Pyo & Jang, "Revisiting the low-volatility anomaly in cryptocurrency markets", Finance Research Letters 97 (2026), doi 10.1016/j.frl.2026.109851. 2017년 이후 저변동 프리미엄이 유의하다고 보고. C008과 유니버스가 다르다(전 종목 대 상위 100).
- Crypto factor zoo (.Zip), Finance Analysis(Journal of Finance and Data Science 계열 아님, International Review of Financial Analysis 113, 2026). 36개 팩터 중 2~3개로 설명된다는 결과. **팩터를 더 만드는 것 자체가 중복 위험**이라는 근거로 쓴다.
- Cross-sectional interactions in cryptocurrency returns, International Review of Financial Analysis 97 (2025). 40개 특성 이중정렬 9,360개 중 154개 유의. 유동성·위험·과거수익 상호작용이 가장 강하다.
- Cross-cryptocurrency return predictability, Journal of Economic Dynamics and Control 163 (2024). 스필오버·제한된 주의.
- Nakagawa & Sakemoto, Finance Research Letters 85 (2025). 횡단면 단기 되돌림 분해.
- Fieberg 등, "A Trend Factor for the Cross Section of Cryptocurrency Returns", Journal of Financial and Quantitative Analysis (2024). 다특성 추세 팩터.
- Machine learning and the cross-section of cryptocurrency returns, Journal of Behavioral and Experimental Finance (2024). 팩터 주의 노이즈를 ML로 압축.

## 접근 실패 기록

- X(트위터)는 로그인 없이 검색이 막혔다. `x.com/search`가 로그인 온보딩으로 리다이렉트되고, 공개 미러(`xcancel.com`)는 HTTP 451이다. X 게시물을 근거로 인용하지 않았다.
- 웹 검색과 논문 초록으로만 후보를 만들었다.
