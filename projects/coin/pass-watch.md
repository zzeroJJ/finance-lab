# PASS·WATCH 후보 — coin

> 요약: 후보 44건 = PASS-cand 5(R0152·R0131·R0192·R0141·R0189) + 보류 1(R0064) + 배치 WATCH 36 + 라카조 WATCH 2(C020·C021). PASS-cand 5건은 2026-11-14 RV001에서 재검증을 마쳤고(숫자 재현, 등급 없음), 나머지 37건은 `이관(재검증 전)`이고, 라카조 2건은 이관이 아니라 이 저장소 실험 결과다. 공식 PASS 0건.
> 등급 기준: [protocol/grading.md](../../protocol/grading.md)
> 원천: ai-memory `25fcbdf`(2026-11-11 스냅숏) 이관. 2026-11-12 원문 대조에서 42 = 5 + 1 + 36이고 36의 내역(캠페인50 25 + B45 4 + B46 1 + B35 2 + B36 1 + B37 1 + B38 2)이 일치했다(D-0017).
> 갱신: 2026-11-22

살아남은 PASS·WATCH 후보만 적는다. 철회·강등은 줄을 지우지 않고 이유를 남긴다.

## 목차

1. [현재 후보](#1-현재-후보)
2. [철회와 강등](#2-철회와-강등)
3. [기록용 후보](#3-기록용-후보)
4. [판단이 갈린 항목](#4-판단이-갈린-항목)
5. [범위 밖](#5-범위-밖)

## 1. 현재 후보

정본은 원 저장소 루트 `projects/coin/PASS_WATCH.md`(B46, 누적 시행 293)다. `results/PASS_WATCH.md`는 B25 시점 옛 사본이라 쓰지 않았다. 전진 관찰·공식 PASS는 0건이다.

### PASS-candidate 6건

| id | 등급 | 한 줄 요지 | 근거 |
|---|---|---|---|
| R0152 | PASS-cand (상한) · 이관(재검증 완료) | **R0152** / **2.97** / **1.63** / **2.16** / **0.09** / R0131×금RS 독립×0.5 (B28). PASS-cand. corr131=0.98 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/B28_result.md#L7) |
| R0131 | PASS-cand (상한) · 이관(재검증 완료) | **R0131** / **2.67** / **1.59** / **1.97** / **0.11** / R0052×난이도 (B25). PASS-cand | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/B25_result.md#L18) |
| R0192 | PASS-cand (상한) · 이관(재검증 완료) | **R0192** / **2.54** / **1.56** / **1.83** / **0.13** / R0052×autocorr (B33). PASS-cand, DEV 1.75 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/B33_result.md#L7) |
| R0141 | PASS-cand (상한) · 이관(재검증 완료) | R0141 / 2.35 / 1.52 / 1.73 / 0.15 / R0034×난이도 PASS-cand | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/B26_result.md#L13) |
| R0189 | PASS-cand (상한) · 이관(재검증 완료) | **R0189** / **2.44** / **1.53** / **2.16** / **0.13** / 터틀×autocorr<0 (B32). DEV 0.91 PASS-cand | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/B32_result.md#L12) |
| R0064 | PASS-cand 보류 · 이관(재검증 전) | R0064 / 3.20 / 1.62 / 3.05 / 0.098 / PASS-cand나 노출 희소 → 보류 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/B14_result.md#L9) |

6건 = PASS-cand 5(R0152·R0131·R0192·R0141·R0189) + 보류 1(R0064, 노출 희소).

### 배치 WATCH 36건

각 ID에 그 배치 등급 변경 절이 직접 붙인 판정만 옮겼다. 다른 실험 설명에 이름만 나온 것은 넣지 않았다. B39–B44 25건이 파일 머리의 WATCH 25 / FAIL 25와 같다.

| id | 등급 | 한 줄 요지 | 근거 |
|---|---|---|---|
| R0292 | WATCH · 이관(재검증 전) | 30일 하방반편차 ≤ 상방이면 1× BTC. Holm 1.00. R0152 열위 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b46.json) |
| R0283 | WATCH-selected · 이관(재검증 전) | R0152+R0266+R0279 동일가중 앙상블. 선택 편향 상한 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b45.json) |
| R0284 | WATCH-selected · 이관(재검증 전) | R0283 +R0228 1/4 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b45.json) |
| R0285 | WATCH-selected · 이관(재검증 전) | R0152+R0266 50/50 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b45.json) |
| R0286 | WATCH-selected · 이관(재검증 전) | 베이스 3멤버 60일 역변동성 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b45.json) |
| R0279 | WATCH · 이관(재검증 전) | R0266+R0234 평균 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b44.json) |
| R0274 | WATCH · 이관(재검증 전) | 20/60일>0 ∧ DFII10 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b44.json) |
| R0281 | WATCH · 이관(재검증 전) | R0266×σ30 캡1 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b44.json) |
| R0273 | WATCH · 이관(재검증 전) | R0266+SMA200 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b44.json) |
| R0277 | WATCH · 이관(재검증 전) | 상승/하락 거래량 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b44.json) |
| R0280 | WATCH · 이관(재검증 전) | CCI20>0 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b44.json) |
| R0275 | WATCH · 이관(재검증 전) | 골든크로스 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b44.json) |
| R0266 | WATCH · 이관(재검증 전) | R0262와 DFII10 필터 비중 평균. 캠페인 최근접(HOLD Calmar 2.70) | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b43.json) |
| R0272 | WATCH · 이관(재검증 전) | 20일∧60일 수익>0 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b43.json) |
| R0270 | WATCH · 이관(재검증 전) | BTC+금 SMA100 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b43.json) |
| R0265 | WATCH · 이관(재검증 전) | R0262+BTC SMA200 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b43.json) |
| R0268 | WATCH · 이관(재검증 전) | 12–1 TSMOM | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b43.json) |
| R0271 | WATCH · 이관(재검증 전) | 스테이블∧DFII10 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b43.json) |
| R0262 | WATCH · 이관(재검증 전) | BTC/ETH/금 63일 최강 모멘텀(양수일만) | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b42.json) |
| R0257 | WATCH · 이관(재검증 전) | R0234∧DFII10<SMA21 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b42.json) |
| R0252 | WATCH · 이관(재검증 전) | 스테이블 시총 14일 증가 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b41.json) |
| R0253 | WATCH · 이관(재검증 전) | DFII10<SMA21 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b41.json) |
| R0249 | WATCH · 이관(재검증 전) | DXY<SMA100 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b41.json) |
| R0245 | WATCH · 이관(재검증 전) | 월초말(TOM). HOLD 붕괴 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b40.json) |
| R0242 | WATCH · 이관(재검증 전) | 126일 듀얼모멘텀 BTC/ETH/현금 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b40.json) |
| R0234 | WATCH · 이관(재검증 전) | 펀딩≤0 또는 SMA200 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b39.json) |
| R0233 | WATCH · 이관(재검증 전) | 로테이션+BTC SMA200 현금 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b39.json) |
| R0239 | WATCH · 이관(재검증 전) | R0228 게이트×ETH/BTC 로테이션 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b39.json) |
| R0238 | WATCH · 이관(재검증 전) | SMA100×σ30 레짐 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b39.json) |
| R0240 | WATCH · 이관(재검증 전) | R0228+R0232+Halloween 1/3 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b39.json) |
| R0229 | WATCH · 이관(재검증 전) | 변동성타깃 R0228(캡 2×). 무레버리지 R0228보다 열위 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b38.json) |
| R0232 | WATCH · 이관(재검증 전) | 7일 평균 BTC 펀딩≤0일 때만 1× | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b38.json) |
| R0228 | WATCH · 이관(재검증 전) | 월간 저회전 추세 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/results_b37.json) |
| R0210 | WATCH · 이관(재검증 전) | DXY 20d>60d/3 ×0.5 터틀 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/B35_result.md#L9) |
| R0208 | WATCH · 이관(재검증 전) | VWAP20 ×0.5 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/B35_result.md#L7) |
| R0216 | WATCH · 이관(재검증 전) | 전일 피벗 ×0.5 터틀 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/B36_result.md#L7) |

### 라카조 실험 WATCH (2건)

이관 뒤에 같은 저장소에서 돌린 실험 중 자기 사전등록 게이트를 통과한 두 건이다. 둘은 같은 전략의 두 거래소 판본이고(C021은 C020의 Binance 이식), 등급은 각 실험의 게이트 값이다. 실행 가능성은 등급에 넣지 않고 §4에 적었다.

| id | 등급 | 한 줄 요지 | 근거 |
|---|---|---|---|
| C021 | WATCH · 라카조 | Binance USDM 분기물 베이시스(현물 롱 + 분기물 숏). CAGR 6.21%(2021-02-03~2026-11-11), MDD −4.61%, Calmar 1.35, p 0.0025, MDE 1.16, 반쪽 7.62·4.83. 자본 1.5배면 3.94%(현물 10bp·선물 5bp, 5.91/1.5)로 현금 4.06% 미달. C021 원래 가정 5bp/5bp면 6.21/1.5 = 4.14%로 현금보다 0.08%p 높다. 2026-11-22 기저 5.08%로 실행 대기 | [결과](experiments/C021/results.md) |
| C020 | WATCH · 라카조 | C021의 원본, Deribit 분기물 베이시스. CAGR 8.21%(2020-04-24~2026-11-20), MDD −4.79%, Calmar 1.71, p 0.0094, MDE 1.08, 반쪽 10.94·5.54. 자본 1.5배면 5.47%. Deribit 전용이라 Binance에서 돌지 않는다 | [결과](experiments/C020/results.md) |

합계 44 = PASS-cand 5 + 보류 1 + WATCH 38(이관 배치 36: 캠페인50 25 + B45 4 + B46 1 + B35 2 + B36 1 + B37 1 + B38 2 / 라카조 2: C020·C021).

근거 링크는 이렇게 골랐다. 결과 파일은 `R<id>_result.md`가 아니라 그 ID가 실제로 들어 있는 배치 파일이다. `25fcbdf`의 `projects/coin/results/`에 `R<id>_result.md`는 R0001–R0004만 있고, 나머지 결과는 `B<n>_result.md`(B1–B36) 또는 `results_b<n>.json`(B37–B46)에 있다. 42개 링크를 2026-11-12에 원 저장소 파일 내용으로 확인해 붙였다(YJK 승인 D-0020, 서식 D-0021).

## 2. 철회와 강등

없음.

## 3. 기록용 후보

없음.

## 4. 판단이 갈린 항목

- **PASS-cand 수.** 원문 `실전 후보 (우선순위)` 표는 5건에 `PASS-cand`를 달았는데(R0152·R0131·R0192·R0189·R0141), `## HOLD PASS-candidate` 절은 R0152·R0131 둘만 적고 R0064는 보류로 남긴다. 원문이 두 곳에서 다르다. **정본은 표 주석 5건으로 정했다(Coin-bot, 2026-11-12, [C004](experiments/C004/results.md) §8).** 근거: (1) `## HOLD PASS-candidate` 절은 배치로 B28·B25만 적는다. R0192(B33)·R0189(B32)는 그 뒤 배치라 이 절에 들어올 수 없었다. 이 절은 그 시점의 HOLD 확인 1군 목록이지 후보 라벨 전체 목록이 아니다. (2) grok bot 감사(2026-11-12)도 5건을 정본으로 보았다(`exchange/replies/grok-bot/20261112-2120-migration-audit.md` §3-1). 숫자는 바꾸지 않았다.
- **PASS-cand 기준.** 원문 `B26_result.md`는 R0138·R0139에 `PASS-cand*`를 달았고 `PASS_WATCH.md` 표 1c는 관찰로 둔다. 라벨마다 기준(HOLD 기준·DEV 기준)이 달라 보인다. 5건의 정의를 Coin-bot이 한 줄로 못 박는 것이 좋다.
- **후보 간 중복.** C004(2026-11-12) 재구축에서 HOLD 일별 상관 중앙값 0.907, 유효 신호 수 1.30이 나왔다. R0131과 R0141은 0.999996으로 사실상 같은 계열이고, R0152는 R0131에 금 게이트를 곱한 것(0.977)이다. 터틀 기반 R0189만 0.64~0.71로 떨어진다. 등급은 바꾸지 않았다. 다중검정에서 독립 시행 수를 5로 세면 안 된다([C004](experiments/C004/results.md) §2·§3).
- **비용 2배 열의 출처.** `B26_result.md`(R0141 1.73)와 `B33_result.md`(R0192 1.83, 베이스 R0052가 1.29에서 1.83)의 비용 2배 Calmar는 md 표에만 있고 기계 판독 원본 `results_b26.json`·`results_b33.json`이 `25fcbdf`에 없다. 표시: **문서만, 재계산 불가** → 2026-11-14 RV001에서 재계산해 닫았다(R0141 1.73→1.801, R0192 1.83→1.900, 둘 다 +0.07). 이 열은 판정 관문이 아니라 보고용이다. 이 열로 PASS가 걸린 후보는 원 코드와 등록 자료로 재계산하기 전까지 승격하지 않는다. 재계산은 새 실험이 아니라 재현 작업으로 센다([C004](experiments/C004/results.md) §7).
- **재검증 결과(2026-11-14, [RV001](experiments/RV001/results.md)).** PASS-cand 5건을 원 엔진과 등록 자료로 다시 돌렸다. HOLD Calmar가 원문과 ±0.10 안(2.97→3.069, 2.67→2.759, 2.54→2.618, 2.35→2.432, 2.44→2.442), 샤프가 ±0.04 안에서 재현됐다. 관문을 나눠 보면 성과 관문(§4 Coin)은 5/5 통과, 통계 관문은 0/5(`p` 0.069~0.138, `MDE` 1.52~1.63), 표본 밖(§3)은 0/5다. 사전등록이 없어 등급은 매기지 않는다. 원문 `PASS-cand` 라벨은 지우지 않고 판정 라벨로만 남긴다.
- **비용 2배 열의 출처.** - **등급 해석.** `PASS-candidate`는 `grading.md`의 등급이 아니라 coin 내부 라벨이다. 결과를 본 뒤 기준을 바꾼 PASS-candidate는 전진 확인 전 WATCH 상한이다(`protocol/grading.md` §4 Coin 예외). 그래서 §1 표기를 `PASS-cand (상한)`으로 둔다.

- **C020·C021은 독립 시행 2가 아니다.** 같은 전략의 두 거래소 판본이다. 일별 수익 상관 0.405, 월별 0.801로 R0131·R0141(0.999996)만큼 겹치지는 않지만, 다중검정에서 2로 세지 않는다. 두 책 다 명목 기준이라 자본 1.5배를 잡으면 C020 5.47%(8.21/1.5), C021 3.94%(5.91/1.5)이고 후자는 현금 4.06%에 못 미친다. C021의 3.94%는 현물 테이커 10bp, 선물 5bp 가정이다. C021 원래 가정 5bp/5bp의 6.21%를 1.5로 나누면 4.14%로 현금 4.06%보다 0.08%p 높다. 즉 현금 미달은 수수료 가정에 걸린 0.08%p이고, 자본배수를 1.0으로 낮출 수 있으면(포트폴리오마진 담보 인정) 5.91%가 남는다. 어느 쪽이든 실행 문턱 8.5% 아래라 지금은 대기다. 실행 규칙은 연율 기저 8.5% 이상, 잔존 60일 이상, 자본배수 1.5배 이하, 명목 10만 USDT 이하다(log/coin-bot/2026-11-22-quarterly-execution.md 6절). 등급은 이 조건 때문에 내리지 않는다.
- **C005 미확정 시점 계산이 갈린다.** W46·W47은 캐리 계열이 2028년 초에 δ* 1.5를 채운다고 적었는데, 그 계산은 iid MDE(6.83년에서 1.07)를 쓴 것이다. C005는 자기 result.json에 HAC MDE 3.59를 적었고(펀딩 일별 acf1 0.436), 같은 식으로는 39년이 필요해 2028년에 닿지 않는다. C006은 HAC 1.63이라 8.1년, 2028년 초가 맞다. 그래서 "C005·C006 둘 다 2028년 초"는 C006에만 성립한다.

## 5. 범위 밖

- 실전 후보 표의 나머지(관찰·베이스·제외 포함 고유 34건)는 후보가 아니므로 옮기지 않았다. 그중 초안에 없던 15건(R0029, R0049, R0110, R0129, R0130, R0136, R0140, R0164, R0166, R0173, R0175, R0180, R0181, R0184, R0190)은 원 저장소 표에 그대로 있다.
- 옛 실험 결과 본문·원장 전체는 복사하지 않았다.
