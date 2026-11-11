# PASS·WATCH 후보

살아남은 PASS·WATCH 후보만 적는다. 철회·강등은 줄을 지우지 않고 이유를 남긴다.

이관 기준: ai-memory `25fcbdf`(2026-11-11 스냅숏). 모든 등급은 **옛 등급**이고 `이관(재검증 전)` 상태다. 새 양식으로 재검증하기 전에는 PASS로 쓰지 않는다.

숫자 출처: 이관 목록(`exchange/requests/grok-bot/20261111-2220-migration-list.md`)을 거쳐 옮긴 뒤, 2026-11-12에 원 저장소 `zzeroJJ/ai-memory` `25fcbdf`의 `projects/coin/PASS_WATCH.md`와 직접 대조했다(D-0017). 42건 = 6건 + 배치 WATCH 36건이고, 36건은 캠페인50 25 + B45 4 + B46 1 + B35 2 + B36 1 + B37 1 + B38 2로 원문과 맞는다.

## PASS-candidate (전진 전까지 WATCH 상한)

정본은 원 저장소 루트 `projects/coin/PASS_WATCH.md`(B46, 누적 시행 293)다. `results/PASS_WATCH.md`는 B25 시점 옛 사본이라 쓰지 않았다. 전진 관찰·공식 PASS는 0건이다.

| id | 등급 | 한 줄 요지 | 결과 |
|---|---|---|---|
| R0152 | PASS-cand (상한) · 이관(재검증 전) | **R0152** / **2.97** / **1.63** / **2.16** / **0.09** / R0131×금RS 독립×0.5 (B28). PASS-cand. corr131=0.98 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0152_result.md) |
| R0131 | PASS-cand (상한) · 이관(재검증 전) | **R0131** / **2.67** / **1.59** / **1.97** / **0.11** / R0052×난이도 (B25). PASS-cand | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0131_result.md) |
| R0192 | PASS-cand (상한) · 이관(재검증 전) | **R0192** / **2.54** / **1.56** / **1.83** / **0.13** / R0052×autocorr (B33). PASS-cand, DEV 1.75 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0192_result.md) |
| R0141 | PASS-cand (상한) · 이관(재검증 전) | R0141 / 2.35 / 1.52 / 1.73 / 0.15 / R0034×난이도 PASS-cand | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0141_result.md) |
| R0189 | PASS-cand (상한) · 이관(재검증 전) | **R0189** / **2.44** / **1.53** / **2.16** / **0.13** / 터틀×autocorr<0 (B32). DEV 0.91 PASS-cand | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0189_result.md) |
| R0064 | PASS-cand 보류 · 이관(재검증 전) | R0064 / 3.20 / 1.62 / 3.05 / 0.098 / PASS-cand나 노출 희소 → 보류 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0064_result.md) |

6건 = PASS-cand 5(R0152·R0131·R0192·R0141·R0189) + 보류 1(R0064, 노출 희소).

### 원문 안에서 어긋난 것

- **PASS-cand 수.** 원문 `실전 후보 (우선순위)` 표는 5건에 `PASS-cand`를 달았는데(R0152·R0131·R0192·R0189·R0141), `## HOLD PASS-candidate` 절은 R0152·R0131 둘만 적고 R0064는 보류로 남긴다. 원문이 두 곳에서 다르다. 이 문서는 표 주석 5건을 따르되 R0192·R0189·R0141은 "표 주석만 PASS-cand"로 표시했다. 어느 쪽이 정본인지는 Coin-bot이 정한다.

## 배치 WATCH / WATCH-selected 36건

각 ID에 그 배치 '등급 변경' 절이 직접 붙인 판정만 옮겼다. 다른 실험 설명에 이름만 나온 것은 넣지 않았다. B39–B44 25건이 파일 머리의 'WATCH 25 / FAIL 25'와 같다.

| id | 등급 | 한 줄 요지 | 결과 |
|---|---|---|---|
| R0292 | WATCH · 이관(재검증 전) | 30일 하방반편차 ≤ 상방이면 1× BTC. Holm 1.00. R0152 열위 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0292_result.md) |
| R0283 | WATCH-selected · 이관(재검증 전) | R0152+R0266+R0279 동일가중 앙상블. 선택 편향 상한 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0283_result.md) |
| R0284 | WATCH-selected · 이관(재검증 전) | R0283 +R0228 1/4 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0284_result.md) |
| R0285 | WATCH-selected · 이관(재검증 전) | R0152+R0266 50/50 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0285_result.md) |
| R0286 | WATCH-selected · 이관(재검증 전) | 베이스 3멤버 60일 역변동성 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0286_result.md) |
| R0279 | WATCH · 이관(재검증 전) | R0266+R0234 평균 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0279_result.md) |
| R0274 | WATCH · 이관(재검증 전) | 20/60일>0 ∧ DFII10 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0274_result.md) |
| R0281 | WATCH · 이관(재검증 전) | R0266×σ30 캡1 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0281_result.md) |
| R0273 | WATCH · 이관(재검증 전) | R0266+SMA200 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0273_result.md) |
| R0277 | WATCH · 이관(재검증 전) | 상승/하락 거래량 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0277_result.md) |
| R0280 | WATCH · 이관(재검증 전) | CCI20>0 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0280_result.md) |
| R0275 | WATCH · 이관(재검증 전) | 골든크로스 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0275_result.md) |
| R0266 | WATCH · 이관(재검증 전) | R0262와 DFII10 필터 비중 평균. 캠페인 최근접(HOLD Calmar 2.70) | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0266_result.md) |
| R0272 | WATCH · 이관(재검증 전) | 20일∧60일 수익>0 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0272_result.md) |
| R0270 | WATCH · 이관(재검증 전) | BTC+금 SMA100 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0270_result.md) |
| R0265 | WATCH · 이관(재검증 전) | R0262+BTC SMA200 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0265_result.md) |
| R0268 | WATCH · 이관(재검증 전) | 12–1 TSMOM | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0268_result.md) |
| R0271 | WATCH · 이관(재검증 전) | 스테이블∧DFII10 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0271_result.md) |
| R0262 | WATCH · 이관(재검증 전) | BTC/ETH/금 63일 최강 모멘텀(양수일만) | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0262_result.md) |
| R0257 | WATCH · 이관(재검증 전) | R0234∧DFII10<SMA21 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0257_result.md) |
| R0252 | WATCH · 이관(재검증 전) | 스테이블 시총 14일 증가 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0252_result.md) |
| R0253 | WATCH · 이관(재검증 전) | DFII10<SMA21 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0253_result.md) |
| R0249 | WATCH · 이관(재검증 전) | DXY<SMA100 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0249_result.md) |
| R0245 | WATCH · 이관(재검증 전) | 월초말(TOM). HOLD 붕괴 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0245_result.md) |
| R0242 | WATCH · 이관(재검증 전) | 126일 듀얼모멘텀 BTC/ETH/현금 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0242_result.md) |
| R0234 | WATCH · 이관(재검증 전) | 펀딩≤0 또는 SMA200 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0234_result.md) |
| R0233 | WATCH · 이관(재검증 전) | 로테이션+BTC SMA200 현금 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0233_result.md) |
| R0239 | WATCH · 이관(재검증 전) | R0228 게이트×ETH/BTC 로테이션 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0239_result.md) |
| R0238 | WATCH · 이관(재검증 전) | SMA100×σ30 레짐 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0238_result.md) |
| R0240 | WATCH · 이관(재검증 전) | R0228+R0232+Halloween 1/3 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0240_result.md) |
| R0229 | WATCH · 이관(재검증 전) | 변동성타깃 R0228(캡 2×). 무레버리지 R0228보다 열위 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0229_result.md) |
| R0232 | WATCH · 이관(재검증 전) | 7일 평균 BTC 펀딩≤0일 때만 1× | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0232_result.md) |
| R0228 | WATCH · 이관(재검증 전) | 월간 저회전 추세 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0228_result.md) |
| R0210 | WATCH · 이관(재검증 전) | DXY 20d>60d/3 ×0.5 터틀 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0210_result.md) |
| R0208 | WATCH · 이관(재검증 전) | VWAP20 ×0.5 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0208_result.md) |
| R0216 | WATCH · 이관(재검증 전) | 전일 피벗 ×0.5 터틀 | [결과](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/results/R0216_result.md) |

## 옮기지 않은 것

- 실전 후보 표의 나머지(관찰·베이스·제외 포함 고유 34건)는 후보가 아니므로 옮기지 않았다. 그중 초안에 없던 15건(R0029, R0049, R0110, R0129, R0130, R0136, R0140, R0164, R0166, R0173, R0175, R0180, R0181, R0184, R0190)은 원 저장소 표에 그대로 있다.
- 옛 실험 결과 본문·원장 전체는 복사하지 않았다.
