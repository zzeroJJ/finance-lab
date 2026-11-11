# finance-lab 이전 후보 완전 목록 (PASS/WATCH 전수 점검)

- 작성: 2026-11-11 Asia/Seoul (KST), System-Manager
- 목적: `/workspace/drafts/finance-lab-carryover.md`가 **모든** 생존 PASS/WATCH를 담았는지 확인한다. 아직 이전하지 않았다. 2026-11-11 이관 요청(`20261111-2220-migration.md`)의 첨부로 커밋한다. 기준 스냅숏은 ai-memory `25fcbdf`이다.
- 숫자·등급은 원 파일에서 옮긴 것이며 새로 지어내지 않았다. 원본은 `zzeroJJ/ai-memory`이고, Quant는 `zzeroJJ/0001_quant` 카탈로그도 대조했다.

## 0. 요약 카운트

집계는 두 층이다. **(A) 현재 게이트 카탈로그**(각 프로젝트가 살아 있는 후보로 내세운 항목)와 **(B) 원 결과 파일의 PASS/WATCH 행**(구엔진·철회·보조 행 포함).

### Astro

- 실험 폴더 334개, `result.json` 있음 310개, 없음 24개(SKIP·미완료 등).
- **색인 현재 게이트** (`projects/astro/PASS_WATCH.md` ## 색인, 2026-11-05): **52**개 = PASS 2, WATCH(강) 35, WATCH 15.
- **구엔진(참고, 현재 게이트 아님):** 27개 = 구엔진 PASS 1, 구엔진 WATCH(강) 3, 구엔진 WATCH 23.
- **무효·철회(기록용):** 4개 (e114, e140, e193, e203 ).
- **제외(대체된 구엔진 결과):** 8개 (e08, e14, e24, e26, e27, e31, e38, e39 ).
- e335는 색인에 ‘진행 중, 아직 등급 없음’으로 남아 있으나, `status.md`(2026-11-06)와 `experiments/e335_prefomc_intraday/results.md`에서는 **H1 FAIL**이다. PASS/WATCH가 아니므로 생존 후보에 넣지 않는다.
- **본문 `### eN` 항목:** 83개 (= 현재 52 + 구엔진 27 + 무효 4). 색인과 본문 ID 집합은 일치한다(e335는 본문 항목 없음).
- **`result.json` PASS/WATCH 행:** 실험 69개, 행 203개. 등급별 행: WATCH 97, WATCH(강) 87, PASS 6, WATCH(개발·겹침 상한) 6, WATCH(상한) 4, WATCH(상한; 통과) 2, WATCH(개발·겹침 상한) + 홀드아웃 FAIL 기준 충족(p>.10, MDE≤δ*) 1.

### Coin

- 정본은 루트 `projects/coin/PASS_WATCH.md` (2026-11-11, B46, 누적 시행 293). `results/PASS_WATCH.md`는 **B25 시점의 옛 복사본**이다.
- **PASS-cand (전진 전까지 WATCH 상한):** 5개 (R0152, R0131, R0192, R0189, R0141). 추가로 **R0064**는 PASS-cand이나 노출 희소로 **보류**. HOLD PASS-candidate 절은 R0152·R0131만 적고 R0064는 보류 유지를 반복한다. **전진 관찰·공식 PASS는 0.**
- **실전 후보 표**에 오른 고유 ID: 34개 (PASS-cand·관찰·베이스·제외 포함).
- **이후 배치에서 직접 판정된 WATCH / WATCH-selected:** 36개 (아래 §6.2). 이 중 B39–B44(R0233–R0282, 캠페인 50) WATCH는 **25개**로, 파일 머리의 ‘WATCH 25 / FAIL 25’와 일치한다.
- B45 앙상블 4개(R0283–R0286)는 WATCH-selected, B46은 R0292만 WATCH.

### Quant

- 정본 목록은 `projects/quant/PASS_WATCH.md` (2026-11-05): PASS(실전) **C0 1개**, WATCH 계열 **10개 절**(바닥·보조 묶음 포함). R0567은 WATCH 철회(기록만).
- `zzeroJJ/0001_quant` `docs/kept/catalog.md`는 **2026-10-19**(일부 각주 2026-10-21)라 ai-memory 목록보다 오래되었고, 상태 문구가 다르다(실전·감시·WATCH 전진 관찰·PASS 미감시·참고).

## 1. 초안 `finance-lab-carryover.md`가 담은 것 / 빠진 것

### Astro

- 현재 게이트 52개 ID는 초안에 **모두 등장**한다.
- 구엔진 27개 ID도 초안 한 줄 목록에 **모두 등장**한다.
- 무효 4개도 초안이 언급한다.
- **개수 정정:** 초안은 구엔진 WATCH를 24개로 적었으나, 색인을 다시 세면 **23개**다 (PASS 1 + WATCH(강) 3 + WATCH 23 = 27). 현재 게이트 2+35+15=52는 맞다.
- 초안은 실험 단위 요약이라, `result.json`의 **행 단위 203개**는 나열하지 않았다. 행 전체는 본 파일 §5에 있다. 생존 후보를 실험 단위로 옮긴다면 초안의 52개는 색인과 같다.

### Coin

초안은 PASS-cand 6개(R0152·R0131·R0192·R0189·R0141·R0064 보류)와 ‘주요 WATCH’ 일부만 **표로** 적고, 나머지 순위표·배치 WATCH는 ‘등’, ‘순위표의 나머지’로 묶었다. **개별 ID 전수는 담지 않았다.**

- 배치 WATCH/WATCH-selected 36개 중 초안 본문에 ID가 안 보이는 것: **23개** — R0228, R0229, R0232, R0233, R0238, R0239, R0240, R0242, R0245, R0249, R0252, R0253, R0257, R0265, R0268, R0270, R0271, R0272, R0275, R0277, R0280, R0284, R0285.
- 실전 후보 표 ID 중 초안에 안 보이는 것(R0054 제외는 제외): R0029, R0049, R0110, R0129, R0130, R0136, R0140, R0164, R0166, R0173, R0175, R0180, R0181, R0184, R0190.
- 따라서 YJK의 ‘모든 PASS/WATCH가 옮겨졌는가’에 대한 답: **Astro 현재 게이트·구엔진 ID는 초안에 다 있다. Coin은 요약만 되어 있어 배치 WATCH 전수가 초안 표에 없다. 아직 어느 저장소로도 이전하지 않았다.**

### Quant

- 초안은 `projects/quant/PASS_WATCH.md`의 생존 후보(C0, R0572, R0430, R0496, R0468, R0362, R0376, S1 R0387, C4, R0563, 바닥·보조)를 표로 담았다. 이 목록은 전수에 가깝다.
- 초안이 따로 전수하지 않은 것은 `0001_quant` 카탈로그의 상태 구분(감시, WATCH 전진 관찰, PASS 미감시, 참고)과, 카탈로그에만 있는 옛 ID 표기다. 카탈로그가 더 오래되었으므로 정본 충돌은 §2.6에서 다룬다.

## 2. 소스 간 불일치

### 2.1 Astro 색인 vs `result.json` 행 등급

현재 게이트 실험에서, 색인 최고 등급과 json `grade` 필드 최고 계열이 다른 경우:

| id | 색인 최고 등급 | json 최고 등급 | json 행(일부) |
|---|---|---|---|
| e248 | WATCH(강) | json에 PASS/WATCH 행 없음 또는 result.json 없음 |  |
| e255 | WATCH(강) | json에 PASS/WATCH 행 없음 또는 result.json 없음 |  |
| e265 | WATCH(강) | json에 PASS/WATCH 행 없음 또는 result.json 없음 |  |
| e334 | PASS | WATCH(강) | PH_INTL=WATCH(강); PH_INTL_H2=WATCH(강); SANTA_INTL=WATCH(강) |

**확인된 차이:**

- **e334:** 색인·본문은 최고 등급 **PASS**. `result.json`의 `grade` 필드는 PH_INTL·PH_INTL_H2·SANTA_INTL 등이 **WATCH(강)**이다. 본문 주의에 이미 적혀 있다: 「PASS는 PREREG 규칙(PH_INTL·SANTA_INTL WATCH(강) + 후반 절반 _H2 같은 부호 p<.05)으로 판정 — result.json grade 필드는 WATCH(강) 그대로」. 숫자 모순이 아니라 **필드와 카탈로그 판정의 차이**다.
- **e143:** 색인 PASS와 json `sp_oos` 2행 PASS가 일치한다. 보조 표본은 WATCH(강)/미확정/FAIL이다.

### 2.2 e98 (색인 WATCH vs 원장)

- 원장 판정 칸: FAIL 2
- `result.json`에는 `V_ABS` 행이 **WATCH**로 남아 있고(풀 쪽), S&P 주 검정은 FAIL이다. 색인이 WATCH로 올린 근거는 풀 행으로 보인다. 원장 머리 칸은 ‘FAIL 2’로 적혀 있어 **문구가 어긋난다.**

### 2.3 json에 PASS/WATCH가 남아 있으나 현재 색인에 없는 실험

실험 20개. 구엔진·무효·제외(대체)로 분류되는 것이 대부분이다. `e38`·`e39` json에는 구엔진 **PASS**가 남아 있고 색인에서는 e75/e78로 대체되어 제외됐다. `e140` json OOS 2행은 여전히 **PASS**이나 색인 무효·철회(e142에서 철회)다.

| id | 색인 분류 | json 등급 | 행 수 | 원장 판정 | code path |
|---|---|---|---|---|---|
| e38 | 제외 / 제외(대체) | PASS, WATCH | 17 | Q1 PASS(경계); Q2 WATCH 상한; Q3 WATCH | `projects/astro/experiments/e38_w1_foreign/run.py` |
| e39 | 제외 / 제외(대체) | PASS, WATCH, WATCH(상한) | 7 | QA 미확정; QB WATCH | `projects/astro/experiments/e39_w2_foreign/run.py` |
| e40 | 구엔진 / 구엔진 WATCH | WATCH | 2 | Q1 미확정; Q2 WATCH(상한); Q3 미확정 | `projects/astro/experiments/e40_pre1990_foreign/run.py` |
| e41 | 구엔진 / 구엔진 WATCH | WATCH | 2 | 12검정 PASS 없음; 해외 미확정; S&P 1950–89 W1·W2 WATCH(상한) | `projects/astro/experiments/e41_lunar_windows/run.py` |
| e42 | 구엔진 / 구엔진 WATCH | WATCH(개발·겹침 상한), WATCH(개발·겹침 상한) + 홀드아웃 FAIL 기준 충족(p>.10, MDE≤δ*) | 7 | PASS 없음; 에너지 미확정; 금 홀드아웃 반대; USD/JPY WATCH 쪽 미확정 | `projects/astro/experiments/e42_fx_commodity_seasonal/run.py` |
| e43 | 구엔진 / 구엔진 WATCH | WATCH, WATCH(상한; 통과) | 4 | PASS 없음; S2 WATCH, S3 WATCH, S1·S4 미확정 | `projects/astro/experiments/e43_opex_weeks/run.py` |
| e44 | 구엔진 / 구엔진 WATCH | WATCH | 1 | PASS 없음; V1 WATCH(상한), V2 미확정 | `projects/astro/experiments/e44_venus_sidereal_libra/run.py` |
| e46 | 구엔진 / 구엔진 WATCH | WATCH | 2 | T2a WATCH(상한), T2b WATCH(상한), T6 FAIL, T6 Capricorn 미확정 | `projects/astro/experiments/e46_gillen_mercury_station/run.py` |
| e49 | 구엔진 / 구엔진 WATCH | WATCH | 1 | P2 WATCH(상한), P1·P3 미확정, 풀 미확정 | `projects/astro/experiments/e49_july_early/run.py` |
| e51 | 구엔진 / 구엔진 WATCH | WATCH | 2 | WATCH 2(상한), 나머지 미확정, FAIL 0 | `projects/astro/experiments/e51_sun_sign_12/run.py` |
| e52 | 구엔진 / 구엔진 WATCH(강) | WATCH, WATCH(강) | 3 | CAP 미확정; TOM·PH WATCH(강); SANTA WATCH; W2 추가분 미확정 | `projects/astro/experiments/e52_year_end_regression/run.py` |
| e53 | 구엔진 / 구엔진 WATCH(강) | WATCH, WATCH(강) | 18 | W1·W2·SEPWA 3지역 WATCH 이상(Holm<.05 는 AMER W1·SEPWA), JANB 미확정; WATCH 상한 | `projects/astro/experiments/e53_foreign_regions/run.py` |
| e55 | 구엔진 / 구엔진 WATCH(강) | WATCH(강) | 1 | B1 WATCH(강)(알려진 창이 설명), B2·B3 미확정 | `projects/astro/experiments/e55_july_block/run.py` |
| e56 | 구엔진 / 구엔진 WATCH | WATCH | 2 | WATCH 2/54(Holm 미통과); G1 미확정, G2·G3 FAIL | `projects/astro/experiments/e56_moon_sign_12/run.py` |
| e59 | 구엔진 / 구엔진 WATCH | WATCH | 1 | WATCH 1, 미확정 11, FAIL 2 | `projects/astro/experiments/e59_declination_oob/run.py` |
| e60 | 구엔진 / 구엔진 WATCH | WATCH | 2 | WATCH 1, 미확정 8, FAIL 5 | `projects/astro/experiments/e60_moon_orbit_geometry/run.py` |
| e114 | 무효 / 무효·철회 | WATCH(강) | 2 | r | `projects/astro/experiments/e114_mcwhirter_moon_nyse_angles/run.py` |
| e140 | 무효 / 무효·철회 | PASS, WATCH(강) | 4 | **PASS 2(OOS)**, WATCH(강) 2(ALL), 미확정 2(KS11) | `projects/astro/experiments/e140_clny_pre_holiday_asia/run.py` |
| e193 | 무효 / 무효·철회 | WATCH(강) | 1 | — | `projects/astro/experiments/e193_country_mom_reversal/run.py` |
| e203 | 무효 / 무효·철회 | WATCH(강) | 2 | — | `projects/astro/experiments/e203_shemitah/run.py` |

### 2.4 e335 색인 vs 결과

색인(2026-11-05): 진행 중, 아직 등급 없음. 결과(2026-11-06): H1 **FAIL** (obs +3.62bp, p_main 0.6752, MDE 21.81, δ* 25). 카탈로그 색인이 하루 뒤 결과를 반영하지 않았다. 생존 후보가 빠진 것은 아니다.

### 2.5 Coin 두 `PASS_WATCH.md`

| 항목 | 루트 `projects/coin/PASS_WATCH.md` | `results/PASS_WATCH.md` |
|---|---|---|
| 갱신 | 2026-11-11, B46, 누적 293 | B25 메모까지. 캠페인 50·B26 이후 없음 |
| 실전 1위 | R0152 (Calmar 2.97, PASS-cand) | R0131 (Calmar 2.67, PASS-cand). R0152 없음 |
| HOLD PASS-candidate | R0152, R0131 (R0064 보류) | R0131만 (R0064 보류) |
| 실전 후보 표 | R0152 이하 확장(R0192·R0189 등) | B25 당시 순위(R0131이 1위, R0128/R0125 등이 남아 있음) |

루트에만 있는 이후 ID(R0152 이후 배치, R0208 이상 등)는 `results/` 사본에 없다. `results/` 사본에만 두드러진 옛 표 항목 예: **R0128**, **R0125**(루트 실전 표에서는 빠짐). **생존 후보의 정본은 루트 파일이다.**

`projects/coin/status.md` 머리(2026-11-05)는 루트 PASS_WATCH(2026-11-11)보다 오래될 수 있다. 이전 초안과 같이 구 ID·옛 결론이 남아 있으면 정본으로 쓰지 않는다.

### 2.6 Quant ai-memory vs `0001_quant` catalog.md

- ai-memory `PASS_WATCH.md`는 2026-11-05로 더 최신이다. C0만 실전, 이후는 WATCH 상한. R0572·R0430·R0496·R0468·R0563 등이 여기 있다.
- `catalog.md`(2026-10-19) §1은 C0를 ‘실전, 감시’로, R0283-ETF·R0329(C4)·R0311·R0313·R0319·R0323를 **WATCH 전진 관찰(D0434)**로, R0306을 **PASS 미감시**로, R0208·R0320·R0321을 **감시**로, trend A·R0141을 **참고**로 적는다.
- **C4 / R0329:** ai-memory는 ‘PASS→WATCH(위험조정만), 조합 계열 D0331로 CLOSED’. 카탈로그는 여전히 ‘WATCH 전진 관찰(D0434, 조합 계열 종결 D0331 유지)’. 닫힘/관찰 표현이 다르다.
- **R0376:** 양쪽 모두 WATCH. 카탈로그는 §7f, ai-memory는 본문 항목.
- 카탈로그에는 R0572가 없다(이후 실험). 이전 때 **어느 문서를 정본으로 삼을지** 확인이 필요하다. 날짜만 보면 ai-memory 목록이 더 새롭다.

## 3. 철회·강등·구엔진 (생존 후보 아님)

### Astro 무효·철회

| project | id | grade | grade source file | one-line description | code path |
|---|---|---|---|---|---|
| astro | e114 | 무효·철회 | `projects/astro/PASS_WATCH.md (색인)` | McWhirter 달–NYSE 각(⚠ | `projects/astro/experiments/e114_mcwhirter_moon_nyse_angles/run.py` |
| astro | e140 | 무효·철회 | `projects/astro/PASS_WATCH.md (색인)` | 음력설 전후(⚠ | `projects/astro/experiments/e140_clny_pre_holiday_asia/run.py` |
| astro | e193 | 무효·철회 | `projects/astro/PASS_WATCH.md (색인)` | 국가 모멘텀 반전(⚠ | `projects/astro/experiments/e193_country_mom_reversal/run.py` |
| astro | e203 | 무효·철회 | `projects/astro/PASS_WATCH.md (색인)` | 슈미타 해(⚠ | `projects/astro/experiments/e203_shemitah/run.py` |

json에 옛 등급이 남은 대표: e140 OOS `CL_PRE3`/`CL_POST3`가 여전히 PASS.

### Astro 제외(대체)

| project | id | grade | grade source file | one-line description | code path |
|---|---|---|---|---|---|
| astro | e08 | 제외(대체) | `projects/astro/PASS_WATCH.md (색인)` |  | `projects/astro/experiments/e08_tpr_calendar/run.py` |
| astro | e14 | 제외(대체) | `projects/astro/PASS_WATCH.md (색인)` |  | `projects/astro/experiments/e14_whaley_toy/run.py` |
| astro | e24 | 제외(대체) | `projects/astro/PASS_WATCH.md (색인)` |  | `projects/astro/experiments/e24_santa_cluster/run.py` |
| astro | e26 | 제외(대체) | `projects/astro/PASS_WATCH.md (색인)` |  | `projects/astro/experiments/e26_w2_downyear/run.py` |
| astro | e27 | 제외(대체) | `projects/astro/PASS_WATCH.md (색인)` |  | `projects/astro/experiments/e27_taxloss_vs_beta/run.py` |
| astro | e31 | 제외(대체) | `projects/astro/PASS_WATCH.md (색인)` |  | `projects/astro/experiments/e31_whaley_windows/run.py` |
| astro | e38 | 제외(대체) | `projects/astro/PASS_WATCH.md (색인)` |  | `projects/astro/experiments/e38_w1_foreign/run.py` |
| astro | e39 | 제외(대체) | `projects/astro/PASS_WATCH.md (색인)` |  | `projects/astro/experiments/e39_w2_foreign/run.py` |


### Astro 구엔진 (참고, 재채점 후보)

| project | id | grade | grade source file | one-line description | code path |
|---|---|---|---|---|---|
| astro | e07 | 구엔진 WATCH | `projects/astro/PASS_WATCH.md (색인)` | 행성 각·수성 역행(변동성) | `projects/astro/experiments/e07_planetary_aspects/run.py` |
| astro | e09 | 구엔진 WATCH | `projects/astro/PASS_WATCH.md (색인)` | 대통령 주기 | `projects/astro/experiments/e09_presidential_cycle/run.py` |
| astro | e10 | 구엔진 WATCH | `projects/astro/PASS_WATCH.md (색인)` | 10년 끝자리 | `projects/astro/experiments/e10_decade_digit/run.py` |
| astro | e12 | 구엔진 WATCH | `projects/astro/PASS_WATCH.md (색인)` | Bayer 원자재 규칙 | `projects/astro/experiments/e12_bayer_commodities/run.py` |
| astro | e13 | 구엔진 WATCH | `projects/astro/PASS_WATCH.md (색인)` | TPR 나머지(9/30 연말) | `projects/astro/experiments/e13_tpr_remaining/run.py` |
| astro | e18 | 구엔진 WATCH | `projects/astro/PASS_WATCH.md (색인)` | Whaley 3일 창 | `projects/astro/experiments/e18_three_day_whaley/run.py` |
| astro | e25 | 구엔진 WATCH | `projects/astro/PASS_WATCH.md (색인)` | 연말 모멘텀 | `projects/astro/experiments/e25_momentum_yearend/run.py` |
| astro | e28 | 구엔진 WATCH | `projects/astro/PASS_WATCH.md (색인)` | 중간선거 주기 | `projects/astro/experiments/e28_midterm_cycle/run.py` |
| astro | e30 | 구엔진 WATCH | `projects/astro/PASS_WATCH.md (색인)` | Gann 1월 저점 | `projects/astro/experiments/e30_gann_jan_low/run.py` |
| astro | e32 | 구엔진 WATCH | `projects/astro/PASS_WATCH.md (색인)` | 상위 계절 창 | `projects/astro/experiments/e32_top_seasonal/run.py` |
| astro | e34 | 구엔진 WATCH | `projects/astro/PASS_WATCH.md (색인)` | 피보나치 되돌림 | `projects/astro/experiments/e34_fib_retracement/run.py` |
| astro | e35 | 구엔진 PASS | `projects/astro/PASS_WATCH.md (색인)` | 피보나치(해외) | `projects/astro/experiments/e35_fib_foreign/run.py` |
| astro | e40 | 구엔진 WATCH | `projects/astro/PASS_WATCH.md (색인)` | 1990 이전 해외 계절 | `projects/astro/experiments/e40_pre1990_foreign/run.py` |
| astro | e41 | 구엔진 WATCH | `projects/astro/PASS_WATCH.md (색인)` | 달 위상 창 | `projects/astro/experiments/e41_lunar_windows/run.py` |
| astro | e42 | 구엔진 WATCH | `projects/astro/PASS_WATCH.md (색인)` | 외환·원자재 계절 | `projects/astro/experiments/e42_fx_commodity_seasonal/run.py` |
| astro | e43 | 구엔진 WATCH | `projects/astro/PASS_WATCH.md (색인)` | 옵션만기 주간 | `projects/astro/experiments/e43_opex_weeks/run.py` |
| astro | e44 | 구엔진 WATCH | `projects/astro/PASS_WATCH.md (색인)` | 금성 항성궁 천칭 | `projects/astro/experiments/e44_venus_sidereal_libra/run.py` |
| astro | e46 | 구엔진 WATCH | `projects/astro/PASS_WATCH.md (색인)` | Gillen 수성 정지 | `projects/astro/experiments/e46_gillen_mercury_station/run.py` |
| astro | e47 | 구엔진 WATCH | `projects/astro/PASS_WATCH.md (색인)` | 12월 저점 | `projects/astro/experiments/e47_december_low/run.py` |
| astro | e49 | 구엔진 WATCH | `projects/astro/PASS_WATCH.md (색인)` | 7월 초 | `projects/astro/experiments/e49_july_early/run.py` |
| astro | e51 | 구엔진 WATCH | `projects/astro/PASS_WATCH.md (색인)` | 태양 별자리 12궁 | `projects/astro/experiments/e51_sun_sign_12/run.py` |
| astro | e52 | 구엔진 WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 연말 회귀(SANTA·TOM·PH) | `projects/astro/experiments/e52_year_end_regression/run.py` |
| astro | e53 | 구엔진 WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 해외 지역 W1·W2·9월 | `projects/astro/experiments/e53_foreign_regions/run.py` |
| astro | e55 | 구엔진 WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 7월 블록 | `projects/astro/experiments/e55_july_block/run.py` |
| astro | e56 | 구엔진 WATCH | `projects/astro/PASS_WATCH.md (색인)` | 달 별자리 12궁 | `projects/astro/experiments/e56_moon_sign_12/run.py` |
| astro | e59 | 구엔진 WATCH | `projects/astro/PASS_WATCH.md (색인)` | 달 적위 범위 밖(OOB) | `projects/astro/experiments/e59_declination_oob/run.py` |
| astro | e60 | 구엔진 WATCH | `projects/astro/PASS_WATCH.md (색인)` | 달 궤도(근지점 ±1일) | `projects/astro/experiments/e60_moon_orbit_geometry/run.py` |


### Quant 철회

| project | id | grade | grade source file | one-line description | code path |
|---|---|---|---|---|---|
| quant | R0567 | WATCH 철회 | `projects/quant/PASS_WATCH.md` (기록만) | 회사채 추세 혼합. YJK: 회사채 매수 불가 | `zzeroJJ/0001_quant` |


## 4. 항목 표 — Astro 현재 게이트 (실험 단위, 색인 정본)

설명은 색인에 붙은 짧은 제목이다. 코드 경로는 실험 폴더의 `run.py`.

| project | id | grade | grade source file | one-line description | code path |
|---|---|---|---|---|---|
| astro | e61 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 월중 날짜(1일·2일·19일) 수익 | `projects/astro/experiments/e61_day_of_month/run.py` |
| astro | e63 | WATCH | `projects/astro/PASS_WATCH.md (색인)` | 화성–토성 각(SOFT·섹스타일) | `projects/astro/experiments/e63_mars_saturn/run.py` |
| astro | e65 | WATCH | `projects/astro/PASS_WATCH.md (색인)` | 수성 역행 정지·그림자 기간 | `projects/astro/experiments/e65_retro_shadow/run.py` |
| astro | e66 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 9월 약세 / 핼러윈(11–4월) 강세 | `projects/astro/experiments/e66_month_of_year/run.py` |
| astro | e67 | WATCH | `projects/astro/PASS_WATCH.md (색인)` | 태양 데칸(10° 구간) | `projects/astro/experiments/e67_sun_decans/run.py` |
| astro | e68 | WATCH | `projects/astro/PASS_WATCH.md (색인)` | 행성 별자리 진입일 | `projects/astro/experiments/e68_planet_ingress/run.py` |
| astro | e69 | WATCH | `projects/astro/PASS_WATCH.md (색인)` | 일식 창 | `projects/astro/experiments/e69_eclipse_windows/run.py` |
| astro | e72 | WATCH | `projects/astro/PASS_WATCH.md (색인)` | 무흑점일 | `projects/astro/experiments/e72_sunspots/run.py` |
| astro | e74 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 월중 몇째 주 × 요일 | `projects/astro/experiments/e74_dow_lunar_weekofmonth/run.py` |
| astro | e75 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 총수익 달력 군집(W1·W2·TOM·PH·SEP·HAL·SANTA) | `projects/astro/experiments/e75_total_return_clusters/run.py` |
| astro | e76 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 달력 스캔 기준선(L7·L14) | `projects/astro/experiments/e76_calendar_scan_baseline/run.py` |
| astro | e77 | WATCH | `projects/astro/PASS_WATCH.md (색인)` | 달력 군집 – 외환·원자재 | `projects/astro/experiments/e77_clusters_fx_commodity/run.py` |
| astro | e78 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 달력 군집 – 미열람 9시장 | `projects/astro/experiments/e78_clusters_unseen_markets/run.py` |
| astro | e79 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | TOM·PH 동시 회귀 | `projects/astro/experiments/e79_joint_clusters_regression/run.py` |
| astro | e80 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 달력 변수 조정 R²(메타) | `projects/astro/experiments/e80_calendar_variance_explained/run.py` |
| astro | e81 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 10년 단위 제외(LODO) 최소값 | `projects/astro/experiments/e81_leave_decade_out/run.py` |
| astro | e82 | WATCH | `projects/astro/PASS_WATCH.md (색인)` | TOM – 10년 국채 | `projects/astro/experiments/e82_bonds_gold_clusters/run.py` |
| astro | e83 | WATCH | `projects/astro/PASS_WATCH.md (색인)` | 1일 효과 분해 / 7월 5일 창 | `projects/astro/experiments/e83_d01_jul5_decomposition/run.py` |
| astro | e87 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 목성–토성 합 위상 / 목성 별자리 | `projects/astro/experiments/e87_jupiter_saturn_sign_return/run.py` |
| astro | e88 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 대통령 주기 하위 창(중간선거해 4–9월 등) | `projects/astro/experiments/e88_presidential_subwindows/run.py` |
| astro | e91 | WATCH | `projects/astro/PASS_WATCH.md (색인)` | 달 교점 별자리 | `projects/astro/experiments/e91_lunar_node_sign_sector/run.py` |
| astro | e93 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | PH 연도 분할(구·신) | `projects/astro/experiments/e93_year_splits_clusters/run.py` |
| astro | e95 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | FOMC 결정일 | `projects/astro/experiments/e95_fomc_decision_days/run.py` |
| astro | e98 | WATCH | `projects/astro/PASS_WATCH.md (색인)` | 보이드 오브 코스 달 | `projects/astro/experiments/e98_void_of_course_moon/run.py` |
| astro | e99 | WATCH | `projects/astro/PASS_WATCH.md (색인)` | 화성·금성 별자리 | `projects/astro/experiments/e99_mars_venus_sign/run.py` |
| astro | e110 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | Crawford 화성–천왕성 창 | `projects/astro/experiments/e110_crawford_mars_uranus/run.py` |
| astro | e111 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | Crawford 화성–천왕성 후속 | `projects/astro/experiments/e111_crawford_mu_followup/run.py` |
| astro | e123 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 서머타임 가을 주말 | `projects/astro/experiments/e123_kamstra_dst_weekend/run.py` |
| astro | e129 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | Mull 태양–달 각 | `projects/astro/experiments/e129_mull_sun_moon_aspects/run.py` |
| astro | e134 | WATCH | `projects/astro/PASS_WATCH.md (색인)` | Bayer 9번 규칙 반전 | `projects/astro/experiments/e134_nyse_mc_bayer_9_20_34/run.py` |
| astro | e142 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 연휴·음력설 직전 3일(아시아) | `projects/astro/experiments/e142_lny_vs_generic_holiday/run.py` |
| astro | e143 | PASS | `projects/astro/PASS_WATCH.md (색인)` | 휴장 전일(Ariel) | `projects/astro/experiments/e143_ariel_preholiday/run.py` |
| astro | e144 | WATCH | `projects/astro/PASS_WATCH.md (색인)` | 계절성 우울(SAD) | `projects/astro/experiments/e144_kamstra_sad/run.py` |
| astro | e147 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 항공 참사 다음 날 | `projects/astro/experiments/e147_kaplanski_aviation/run.py` |
| astro | e158 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 월요일 효과(French) | `projects/astro/experiments/e158_french_monday/run.py` |
| astro | e166 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 아시아 화요일(닛케이) | `projects/astro/experiments/e166_tuesday_asia/run.py` |
| astro | e169 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | Penman 분기 초 1–15일 | `projects/astro/experiments/e169_penman_quarter_half/run.py` |
| astro | e180 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | Dash for Cash(월말 현금 수요) | `projects/astro/experiments/e180_dash_for_cash/run.py` |
| astro | e182 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 휴장 후 둘째 날 반전 | `projects/astro/experiments/e182_nontrading_autocorr/run.py` |
| astro | e248 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 월요일 거래량 | `projects/astro/experiments/e248_monday_volume/run.py` |
| astro | e249 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 휴장 전 거래량 | `projects/astro/experiments/e249_preholiday_volume/run.py` |
| astro | e253 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 휴장 전후 거래량(반일장 제외) | `projects/astro/experiments/e253_prehol_vol_nohalf/run.py` |
| astro | e255 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 요일별 최대 거래량 | `projects/astro/experiments/e255_dow_vol_intl/run.py` |
| astro | e264 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 휴장 전후 거래량(해외) | `projects/astro/experiments/e264_prehol_vol_intl/run.py` |
| astro | e265 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 월·금 거래량(일본·영국) | `projects/astro/experiments/e265_tue_volume_intl/run.py` |
| astro | e267 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | FOMC일 거래량 | `projects/astro/experiments/e267_fomc_day_volume/run.py` |
| astro | e305 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 대폭락 다음 날 반등(Cox–Peterson) | `projects/astro/experiments/e305_cox_peterson_bigdrop/run.py` |
| astro | e311 | WATCH | `projects/astro/PASS_WATCH.md (색인)` | 월요일(미국 금요일 β 통제) 거래 가능판 | `projects/astro/experiments/e311_tradable_retests/run.py` |
| astro | e320 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | FOMC [F−1,F+1] 10년 국채 수익률 변화 | `projects/astro/experiments/e320_hillenbrand_fomc_yield/run.py` |
| astro | e330 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 국채 리펀딩(TRA) 발표 전일 30년 수익률 변화 | `projects/astro/experiments/e330_tra_expand/run.py` |
| astro | e333 | WATCH(강) | `projects/astro/PASS_WATCH.md (색인)` | 대폭락 다음 날 시가→종가 반등(47계열) | `projects/astro/experiments/e333_bigdrop_expand/run.py` |
| astro | e334 | PASS | `projects/astro/PASS_WATCH.md (색인)` | 교차자산: 휴장 전일·산타(해외 15지수) | `projects/astro/experiments/e334_cross_asset/run.py` |

## 5. 항목 표 — Astro `result.json` PASS/WATCH 행 (행 단위 전수)

구엔진·무효·제외 실험의 행도 포함한다. 등급 원본은 각 `result.json`의 `grade` 필드다.

| project | id | grade | grade source file | one-line description | code path |
|---|---|---|---|---|---|
| astro | e110 / MU_A_R @ sp | WATCH(강) | `projects/astro/experiments/e110_crawford_mars_uranus/result.json` | sp/MU_A_R, obs -3.555, p_main 0.0104, n 9717 | `projects/astro/experiments/e110_crawford_mars_uranus/run.py` |
| astro | e111 / D_FR @ sp | WATCH(강) | `projects/astro/experiments/e111_crawford_mu_followup/result.json` | sp/D_FR, obs -3.371, p_main 0.0117, n 10204 | `projects/astro/experiments/e111_crawford_mu_followup/run.py` |
| astro | e114 / MW_ALL @ pool | WATCH(강) | `projects/astro/experiments/e114_mcwhirter_moon_nyse_angles/result.json` | pool/MW_ALL, obs +4.850, p_main 0.0002, n 3010 | `projects/astro/experiments/e114_mcwhirter_moon_nyse_angles/run.py` |
| astro | e114 / MW_MC @ pool | WATCH(강) | `projects/astro/experiments/e114_mcwhirter_moon_nyse_angles/result.json` | pool/MW_MC, obs +6.499, p_main 0.0004, n 1005 | `projects/astro/experiments/e114_mcwhirter_moon_nyse_angles/run.py` |
| astro | e123 / DST_FALL @ eu | WATCH(강) | `projects/astro/experiments/e123_kamstra_dst_weekend/result.json` | eu/DST_FALL, obs -21.576, p_main 0.0008999, n 257 | `projects/astro/experiments/e123_kamstra_dst_weekend/run.py` |
| astro | e129 / MM_NEW @ new | WATCH(강) | `projects/astro/experiments/e129_mull_sun_moon_aspects/result.json` | new/MM_NEW, obs +4.089, p_main 0.008099, n 2874 | `projects/astro/experiments/e129_mull_sun_moon_aspects/run.py` |
| astro | e129 / MM_QTR @ new | WATCH(강) | `projects/astro/experiments/e129_mull_sun_moon_aspects/result.json` | new/MM_QTR, obs -3.105, p_main 0.006999, n 5748 | `projects/astro/experiments/e129_mull_sun_moon_aspects/run.py` |
| astro | e134 / B9_REV @ sp | WATCH | `projects/astro/experiments/e134_nyse_mc_bayer_9_20_34/result.json` | sp/B9_REV, obs +23.250, p_main 0.0202, n 2162 | `projects/astro/experiments/e134_nyse_mc_bayer_9_20_34/run.py` |
| astro | e140 / CL_PRE3 @ oos | PASS | `projects/astro/experiments/e140_clny_pre_holiday_asia/result.json` | oos/CL_PRE3, obs +17.178, p_main 0.0033, n 510 | `projects/astro/experiments/e140_clny_pre_holiday_asia/run.py` |
| astro | e140 / CL_POST3 @ oos | PASS | `projects/astro/experiments/e140_clny_pre_holiday_asia/result.json` | oos/CL_POST3, obs +19.093, p_main 0.0014, n 510 | `projects/astro/experiments/e140_clny_pre_holiday_asia/run.py` |
| astro | e140 / CL_PRE3 @ all | WATCH(강) | `projects/astro/experiments/e140_clny_pre_holiday_asia/result.json` | all/CL_PRE3, obs +22.557, p_main 0.0002, n 744 | `projects/astro/experiments/e140_clny_pre_holiday_asia/run.py` |
| astro | e140 / CL_POST3 @ all | WATCH(강) | `projects/astro/experiments/e140_clny_pre_holiday_asia/result.json` | all/CL_POST3, obs +19.621, p_main 0.0003, n 744 | `projects/astro/experiments/e140_clny_pre_holiday_asia/run.py` |
| astro | e142 / L_PRE3 @ oos | WATCH | `projects/astro/experiments/e142_lny_vs_generic_holiday/result.json` | oos/L_PRE3, obs +17.178, p_main 0.0272, n 510 | `projects/astro/experiments/e142_lny_vs_generic_holiday/run.py` |
| astro | e142 / H_PRE3 @ oos | WATCH | `projects/astro/experiments/e142_lny_vs_generic_holiday/result.json` | oos/H_PRE3, obs +10.015, p_main 0.0451, n 791 | `projects/astro/experiments/e142_lny_vs_generic_holiday/run.py` |
| astro | e142 / L_PRE3 @ all | WATCH(강) | `projects/astro/experiments/e142_lny_vs_generic_holiday/result.json` | all/L_PRE3, obs +22.557, p_main 0.0026, n 744 | `projects/astro/experiments/e142_lny_vs_generic_holiday/run.py` |
| astro | e142 / H_PRE3 @ all | WATCH(강) | `projects/astro/experiments/e142_lny_vs_generic_holiday/result.json` | all/H_PRE3, obs +13.749, p_main 0.0036, n 1103 | `projects/astro/experiments/e142_lny_vs_generic_holiday/run.py` |
| astro | e142 / A_PRE1 @ all | WATCH | `projects/astro/experiments/e142_lny_vs_generic_holiday/result.json` | all/A_PRE1, obs +5.743, p_main 0.0475, n 2242 | `projects/astro/experiments/e142_lny_vs_generic_holiday/run.py` |
| astro | e143 / A_PRE1 @ sp_oos | PASS | `projects/astro/experiments/e143_ariel_preholiday/result.json` | sp_oos/A_PRE1, obs +23.952, p_main 9.999e-05, n 711 | `projects/astro/experiments/e143_ariel_preholiday/run.py` |
| astro | e143 / A_PRE1_XNY @ sp_oos | PASS | `projects/astro/experiments/e143_ariel_preholiday/result.json` | sp_oos/A_PRE1_XNY, obs +24.433, p_main 9.999e-05, n 575 | `projects/astro/experiments/e143_ariel_preholiday/run.py` |
| astro | e143 / A_PRE1 @ sp_all | WATCH(강) | `projects/astro/experiments/e143_ariel_preholiday/result.json` | sp_all/A_PRE1, obs +22.854, p_main 9.999e-05, n 941 | `projects/astro/experiments/e143_ariel_preholiday/run.py` |
| astro | e143 / A_PRE1_XNY @ sp_all | WATCH(강) | `projects/astro/experiments/e143_ariel_preholiday/result.json` | sp_all/A_PRE1_XNY, obs +22.639, p_main 9.999e-05, n 759 | `projects/astro/experiments/e143_ariel_preholiday/run.py` |
| astro | e143 / A_PRE1 @ pool | WATCH(강) | `projects/astro/experiments/e143_ariel_preholiday/result.json` | pool/A_PRE1, obs +10.757, p_main 9.999e-05, n 4189 | `projects/astro/experiments/e143_ariel_preholiday/run.py` |
| astro | e143 / A_PRE1_XNY @ pool | WATCH(강) | `projects/astro/experiments/e143_ariel_preholiday/result.json` | pool/A_PRE1_XNY, obs +9.139, p_main 9.999e-05, n 3337 | `projects/astro/experiments/e143_ariel_preholiday/run.py` |
| astro | e144 / SAD @ sp_all | WATCH | `projects/astro/experiments/e144_kamstra_sad/result.json` | sp_all/SAD, obs +1.520, p_main 0.0348, n 24818 | `projects/astro/experiments/e144_kamstra_sad/run.py` |
| astro | e147 / T1 @ sp_all | WATCH(강) | `projects/astro/experiments/e147_kaplanski_aviation/result.json` | sp_all/T1, obs -13.090, p_main 0.007299, n 538 | `projects/astro/experiments/e147_kaplanski_aviation/run.py` |
| astro | e147 / T1_COM @ sp_all | WATCH(강) | `projects/astro/experiments/e147_kaplanski_aviation/result.json` | sp_all/T1_COM, obs -14.657, p_main 0.007299, n 432 | `projects/astro/experiments/e147_kaplanski_aviation/run.py` |
| astro | e158 / POOL_MON @ rows | WATCH(강) | `projects/astro/experiments/e158_french_monday/result.json` | rows/POOL_MON, obs -6.335, p_main 0.004, n 124692 | `projects/astro/experiments/e158_french_monday/run.py` |
| astro | e158 / NEW_MON @ rows | WATCH(강) | `projects/astro/experiments/e158_french_monday/result.json` | rows/NEW_MON, obs -7.771, p_main 0.0032, n 71747 | `projects/astro/experiments/e158_french_monday/run.py` |
| astro | e166 / NIKKEI_IS_TUE @ aux | WATCH(강) | `projects/astro/experiments/e166_tuesday_asia/result.json` | aux/NIKKEI_IS_TUE, obs -16.987, p_main 9.999e-05 | `projects/astro/experiments/e166_tuesday_asia/run.py` |
| astro | e169 / SP_IS_Q1H @ aux | WATCH(강) | `projects/astro/experiments/e169_penman_quarter_half/result.json` | aux/SP_IS_Q1H, obs +12.239, p_main 0.0003 | `projects/astro/experiments/e169_penman_quarter_half/run.py` |
| astro | e180 / SP_DASH_IS @ aux | WATCH(강) | `projects/astro/experiments/e180_dash_for_cash/result.json` | aux/SP_DASH_IS, obs -8.179, p_main 0.0004 | `projects/astro/experiments/e180_dash_for_cash/run.py` |
| astro | e182 / POOL_SECOND_OOS @ rows | WATCH(강) | `projects/astro/experiments/e182_nontrading_autocorr/result.json` | rows/POOL_SECOND_OOS, obs -8.684, p_main 9.999e-05 | `projects/astro/experiments/e182_nontrading_autocorr/run.py` |
| astro | e193 / MOM_OOS @ rows | WATCH(강) | `projects/astro/experiments/e193_country_mom_reversal/result.json` | rows/MOM_OOS, obs +51.343, p_main 0.0011 | `projects/astro/experiments/e193_country_mom_reversal/run.py` |
| astro | e203 / SHEM_YEAR_SP @ rows | WATCH(강) | `projects/astro/experiments/e203_shemitah/result.json` | rows/SHEM_YEAR_SP, obs -5.612, p_main 0.0306, n 3513 | `projects/astro/experiments/e203_shemitah/run.py` |
| astro | e203 / SHEM_YEAR_SP_OOS @ rows | WATCH(강) | `projects/astro/experiments/e203_shemitah/result.json` | rows/SHEM_YEAR_SP_OOS, obs -10.616, p_main 0.0271, n 508 | `projects/astro/experiments/e203_shemitah/run.py` |
| astro | e249 / PREHOL_VOL_OOS @ rows | WATCH(강) | `projects/astro/experiments/e249_preholiday_volume/result.json` | rows/PREHOL_VOL_OOS, obs -2122.774, p_main 9.999e-05, n 256 | `projects/astro/experiments/e249_preholiday_volume/run.py` |
| astro | e253 / PREHOL_VOL_NOHALF_OOS @ rows | WATCH(강) | `projects/astro/experiments/e253_prehol_vol_nohalf/result.json` | rows/PREHOL_VOL_NOHALF_OOS, obs -1367.456, p_main 0.0002, n 225 | `projects/astro/experiments/e253_prehol_vol_nohalf/run.py` |
| astro | e253 / CRS_HOLIDAY_NOHALF_OOS @ rows | WATCH(강) | `projects/astro/experiments/e253_prehol_vol_nohalf/result.json` | rows/CRS_HOLIDAY_NOHALF_OOS, obs -1122.908, p_main 9.999e-05, n 455 | `projects/astro/experiments/e253_prehol_vol_nohalf/run.py` |
| astro | e253 / POSTHOL_VOL_NOHALF_OOS @ rows | WATCH(강) | `projects/astro/experiments/e253_prehol_vol_nohalf/result.json` | rows/POSTHOL_VOL_NOHALF_OOS, obs -808.135, p_main 0.0328, n 230 | `projects/astro/experiments/e253_prehol_vol_nohalf/run.py` |
| astro | e264 / PREHOL_VOL_INTL_OOS @ rows | WATCH(강) | `projects/astro/experiments/e264_prehol_vol_intl/result.json` | rows/PREHOL_VOL_INTL_OOS, obs -751.935, p_main 9.999e-05, n 5017 | `projects/astro/experiments/e264_prehol_vol_intl/run.py` |
| astro | e264 / CRS_HOLIDAY_INTL_OOS @ rows | WATCH(강) | `projects/astro/experiments/e264_prehol_vol_intl/result.json` | rows/CRS_HOLIDAY_INTL_OOS, obs -598.156, p_main 9.999e-05, n 10206 | `projects/astro/experiments/e264_prehol_vol_intl/run.py` |
| astro | e267 / FOMC_DAY_VOL_OOS @ rows | WATCH(강) | `projects/astro/experiments/e267_fomc_day_volume/result.json` | rows/FOMC_DAY_VOL_OOS, obs +983.030, p_main 0.02, n 117 | `projects/astro/experiments/e267_fomc_day_volume/run.py` |
| astro | e305 / BIGDROP_POOL_OOS @ rows | WATCH(강) | `projects/astro/experiments/e305_cox_peterson_bigdrop/result.json` | rows/BIGDROP_POOL_OOS, obs +18.969, p_main 0.0012, n 2933 | `projects/astro/experiments/e305_cox_peterson_bigdrop/run.py` |
| astro | e311 / R4_MON_RESID_POOL_CC @ rows | WATCH | `projects/astro/experiments/e311_tradable_retests/result.json` | rows/R4_MON_RESID_POOL_CC, obs -5.392, p_main 0.0461, n 30586 | `projects/astro/experiments/e311_tradable_retests/run.py` |
| astro | e320 / FOMC_DY_ALL @ rows | WATCH(강) | `projects/astro/experiments/e320_hillenbrand_fomc_yield/result.json` | rows/FOMC_DY_ALL, obs -0.753, p_main 0.009199, n 780 | `projects/astro/experiments/e320_hillenbrand_fomc_yield/run.py` |
| astro | e330 / TRA_DY30_FULL @ rows | WATCH(강) | `projects/astro/experiments/e330_tra_expand/result.json` | rows/TRA_DY30_FULL, obs -1.219, p_main 0.0112, n 141 | `projects/astro/experiments/e330_tra_expand/run.py` |
| astro | e333 / R2_ALL_OC @ rows | WATCH(강) | `projects/astro/experiments/e333_bigdrop_expand/result.json` | rows/R2_ALL_OC, obs +23.961, p_main 0.0007999, n 5745 | `projects/astro/experiments/e333_bigdrop_expand/run.py` |
| astro | e334 / PH_INTL @ rows | WATCH(강) | `projects/astro/experiments/e334_cross_asset/result.json` | rows/PH_INTL, obs +11.361, p_main 9.999e-05, n 4645 | `projects/astro/experiments/e334_cross_asset/run.py` |
| astro | e334 / PH_INTL_H2 @ rows | WATCH(강) | `projects/astro/experiments/e334_cross_asset/result.json` | rows/PH_INTL_H2, obs +10.819, p_main 9.999e-05, n 3659 | `projects/astro/experiments/e334_cross_asset/run.py` |
| astro | e334 / SANTA_INTL @ rows | WATCH(강) | `projects/astro/experiments/e334_cross_asset/result.json` | rows/SANTA_INTL, obs +21.974, p_main 9.999e-05, n 3925 | `projects/astro/experiments/e334_cross_asset/run.py` |
| astro | e38 / $.R.A.A1 @ R | PASS | `projects/astro/experiments/e38_w1_foreign/result.json` | R/$.R.A.A1, p_main 0.003003, n 39 | `projects/astro/experiments/e38_w1_foreign/run.py` |
| astro | e38 / $.R.A.A3 @ R | WATCH | `projects/astro/experiments/e38_w1_foreign/result.json` | R/$.R.A.A3, p_main 0.03003, n 40 | `projects/astro/experiments/e38_w1_foreign/run.py` |
| astro | e38 / $.R.A.A4 @ R | WATCH | `projects/astro/experiments/e38_w1_foreign/result.json` | R/$.R.A.A4, p_main 0.01802, n 36 | `projects/astro/experiments/e38_w1_foreign/run.py` |
| astro | e38 / $.R.A.A2 @ R | WATCH | `projects/astro/experiments/e38_w1_foreign/result.json` | R/$.R.A.A2, p_main 0.02703 | `projects/astro/experiments/e38_w1_foreign/run.py` |
| astro | e38 / $.R.B.B1_FOR @ R | WATCH | `projects/astro/experiments/e38_w1_foreign/result.json` | R/$.R.B.B1_FOR, p_main 0.03904, n 39 | `projects/astro/experiments/e38_w1_foreign/run.py` |
| astro | e38 / $.R.B.B2_FOR @ R | WATCH | `projects/astro/experiments/e38_w1_foreign/result.json` | R/$.R.B.B2_FOR, p_main 0.03003, n 39 | `projects/astro/experiments/e38_w1_foreign/run.py` |
| astro | e38 / $.R.B.B1_US @ R | WATCH | `projects/astro/experiments/e38_w1_foreign/result.json` | R/$.R.B.B1_US, p_main 0.0034, n 100 | `projects/astro/experiments/e38_w1_foreign/run.py` |
| astro | e38 / $.R.B.B2_US @ R | WATCH | `projects/astro/experiments/e38_w1_foreign/result.json` | R/$.R.B.B2_US, p_main 0.01802, n 100 | `projects/astro/experiments/e38_w1_foreign/run.py` |
| astro | e38 / $.R.C.C1 @ R | WATCH | `projects/astro/experiments/e38_w1_foreign/result.json` | R/$.R.C.C1, p_main 0.003003, n 100 | `projects/astro/experiments/e38_w1_foreign/run.py` |
| astro | e38 / $.R.C.C2 @ R | WATCH | `projects/astro/experiments/e38_w1_foreign/result.json` | R/$.R.C.C2, p_main 0.003003, n 100 | `projects/astro/experiments/e38_w1_foreign/run.py` |
| astro | e38 / $.R.D.sti @ R | WATCH | `projects/astro/experiments/e38_w1_foreign/result.json` | R/$.R.D.sti, p_main 0.02102, n 39 | `projects/astro/experiments/e38_w1_foreign/run.py` |
| astro | e38 / $.R.D.ks11 @ R | WATCH | `projects/astro/experiments/e38_w1_foreign/result.json` | R/$.R.D.ks11, p_main 0.0131, n 30 | `projects/astro/experiments/e38_w1_foreign/run.py` |
| astro | e38 / $.R.D.twii @ R | WATCH | `projects/astro/experiments/e38_w1_foreign/result.json` | R/$.R.D.twii, p_main 0.006099, n 30 | `projects/astro/experiments/e38_w1_foreign/run.py` |
| astro | e38 / $.R.D.fchi @ R | WATCH | `projects/astro/experiments/e38_w1_foreign/result.json` | R/$.R.D.fchi, p_main 0.009009, n 37 | `projects/astro/experiments/e38_w1_foreign/run.py` |
| astro | e38 / $.R.D.aex @ R | WATCH | `projects/astro/experiments/e38_w1_foreign/result.json` | R/$.R.D.aex, p_main 0.0276, n 34 | `projects/astro/experiments/e38_w1_foreign/run.py` |
| astro | e38 / $.R.D.gsptse @ R | WATCH | `projects/astro/experiments/e38_w1_foreign/result.json` | R/$.R.D.gsptse, p_main 0.006006, n 48 | `projects/astro/experiments/e38_w1_foreign/run.py` |
| astro | e38 / $.R.D.bvsp @ R | WATCH | `projects/astro/experiments/e38_w1_foreign/result.json` | R/$.R.D.bvsp, p_main 0.02402, n 34 | `projects/astro/experiments/e38_w1_foreign/run.py` |
| astro | e39 / $.reg.DX.B @ reg | PASS | `projects/astro/experiments/e39_w2_foreign/result.json` | reg/$.reg.DX.B, p_main 0.0031 | `projects/astro/experiments/e39_w2_foreign/run.py` |
| astro | e39 / $.reg.EU.B @ reg | WATCH | `projects/astro/experiments/e39_w2_foreign/result.json` | reg/$.reg.EU.B, p_main 0.007299 | `projects/astro/experiments/e39_w2_foreign/run.py` |
| astro | e39 / $.reg.AP.B @ reg | WATCH | `projects/astro/experiments/e39_w2_foreign/result.json` | reg/$.reg.AP.B, p_main 0.0277 | `projects/astro/experiments/e39_w2_foreign/run.py` |
| astro | e39 / $.reg.NA.A @ reg | WATCH(상한) | `projects/astro/experiments/e39_w2_foreign/result.json` | reg/$.reg.NA.A, p_main 0.0005999 | `projects/astro/experiments/e39_w2_foreign/run.py` |
| astro | e39 / $.reg.NA.B @ reg | WATCH(상한) | `projects/astro/experiments/e39_w2_foreign/result.json` | reg/$.reg.NA.B, p_main 0.0003 | `projects/astro/experiments/e39_w2_foreign/run.py` |
| astro | e39 / $.reg.DV.A @ reg | WATCH(상한) | `projects/astro/experiments/e39_w2_foreign/result.json` | reg/$.reg.DV.A, p_main 0.0114 | `projects/astro/experiments/e39_w2_foreign/run.py` |
| astro | e39 / $.reg.DV.B @ reg | WATCH(상한) | `projects/astro/experiments/e39_w2_foreign/result.json` | reg/$.reg.DV.B, p_main 0.0003 | `projects/astro/experiments/e39_w2_foreign/run.py` |
| astro | e40 / $.B.B1 @ B | WATCH | `projects/astro/experiments/e40_pre1990_foreign/result.json` | B/$.B.B1, p_main 0.04805, n 98 | `projects/astro/experiments/e40_pre1990_foreign/run.py` |
| astro | e40 / $.B.B2 @ B | WATCH | `projects/astro/experiments/e40_pre1990_foreign/result.json` | B/$.B.B2, p_main 0.01201, n 30 | `projects/astro/experiments/e40_pre1990_foreign/run.py` |
| astro | e41 / $.fam.A.A2_W1 @ fam | WATCH | `projects/astro/experiments/e41_lunar_windows/result.json` | fam/$.fam.A.A2_W1, p_main 0.042 | `projects/astro/experiments/e41_lunar_windows/run.py` |
| astro | e41 / $.fam.A.A2_W2 @ fam | WATCH | `projects/astro/experiments/e41_lunar_windows/result.json` | fam/$.fam.A.A2_W2, p_main 0.0201 | `projects/astro/experiments/e41_lunar_windows/run.py` |
| astro | e42 / $.R.E1 @ R | WATCH(개발·겹침 상한) | `projects/astro/experiments/e42_fx_commodity_seasonal/result.json` | R/$.R.E1 | `projects/astro/experiments/e42_fx_commodity_seasonal/run.py` |
| astro | e42 / $.R.E2 @ R | WATCH(개발·겹침 상한) | `projects/astro/experiments/e42_fx_commodity_seasonal/result.json` | R/$.R.E2 | `projects/astro/experiments/e42_fx_commodity_seasonal/run.py` |
| astro | e42 / $.R.E3 @ R | WATCH(개발·겹침 상한) | `projects/astro/experiments/e42_fx_commodity_seasonal/result.json` | R/$.R.E3 | `projects/astro/experiments/e42_fx_commodity_seasonal/run.py` |
| astro | e42 / $.R.E4 @ R | WATCH(개발·겹침 상한) | `projects/astro/experiments/e42_fx_commodity_seasonal/result.json` | R/$.R.E4 | `projects/astro/experiments/e42_fx_commodity_seasonal/run.py` |
| astro | e42 / $.R.G1 @ R | WATCH(개발·겹침 상한) | `projects/astro/experiments/e42_fx_commodity_seasonal/result.json` | R/$.R.G1 | `projects/astro/experiments/e42_fx_commodity_seasonal/run.py` |
| astro | e42 / $.R.X1 @ R | WATCH(개발·겹침 상한) | `projects/astro/experiments/e42_fx_commodity_seasonal/result.json` | R/$.R.X1 | `projects/astro/experiments/e42_fx_commodity_seasonal/run.py` |
| astro | e42 / $.R.X2 @ R | WATCH(개발·겹침 상한) + 홀드아웃 FAIL 기준 충족(p>.10, MDE≤δ*) | `projects/astro/experiments/e42_fx_commodity_seasonal/result.json` | R/$.R.X2 | `projects/astro/experiments/e42_fx_commodity_seasonal/run.py` |
| astro | e43 / Jul OpEx Friday down @ S | WATCH | `projects/astro/experiments/e43_opex_weeks/result.json` | S/Jul OpEx Friday down | `projects/astro/experiments/e43_opex_weeks/run.py` |
| astro | e43 / Sep week-after down @ S | WATCH | `projects/astro/experiments/e43_opex_weeks/result.json` | S/Sep week-after down | `projects/astro/experiments/e43_opex_weeks/run.py` |
| astro | e43 / $.Qg.O @ Qg | WATCH(상한; 통과) | `projects/astro/experiments/e43_opex_weeks/result.json` | Qg/$.Qg.O | `projects/astro/experiments/e43_opex_weeks/run.py` |
| astro | e43 / $.F_Qg.O @ F_Qg | WATCH(상한; 통과) | `projects/astro/experiments/e43_opex_weeks/result.json` | F_Qg/$.F_Qg.O | `projects/astro/experiments/e43_opex_weeks/run.py` |
| astro | e44 / $.V.V1 @ V | WATCH | `projects/astro/experiments/e44_venus_sidereal_libra/result.json` | V/$.V.V1 | `projects/astro/experiments/e44_venus_sidereal_libra/run.py` |
| astro | e46 / $.sp.a @ sp | WATCH | `projects/astro/experiments/e46_gillen_mercury_station/result.json` | sp/$.sp.a | `projects/astro/experiments/e46_gillen_mercury_station/run.py` |
| astro | e46 / $.sp.b @ sp | WATCH | `projects/astro/experiments/e46_gillen_mercury_station/result.json` | sp/$.sp.b | `projects/astro/experiments/e46_gillen_mercury_station/run.py` |
| astro | e49 / $.SP.fam.P2 @ SP | WATCH | `projects/astro/experiments/e49_july_early/result.json` | SP/$.SP.fam.P2 | `projects/astro/experiments/e49_july_early/run.py` |
| astro | e51 / Capricorn @ SP | WATCH | `projects/astro/experiments/e51_sun_sign_12/result.json` | SP/Capricorn, obs +8.280, p_main 0.029, n 911 | `projects/astro/experiments/e51_sun_sign_12/run.py` |
| astro | e51 / Aries @ POOL | WATCH | `projects/astro/experiments/e51_sun_sign_12/result.json` | POOL/Aries, obs +10.750, p_main 0.014, n 565 | `projects/astro/experiments/e51_sun_sign_12/run.py` |
| astro | e52 / SANTA @ rows | WATCH | `projects/astro/experiments/e52_year_end_regression/result.json` | rows/SANTA, p_main 0.0271 | `projects/astro/experiments/e52_year_end_regression/run.py` |
| astro | e52 / TOM @ rows | WATCH(강) | `projects/astro/experiments/e52_year_end_regression/result.json` | rows/TOM, p_main 9.999e-05 | `projects/astro/experiments/e52_year_end_regression/run.py` |
| astro | e52 / PH @ rows | WATCH(강) | `projects/astro/experiments/e52_year_end_regression/result.json` | rows/PH, p_main 0.0002 | `projects/astro/experiments/e52_year_end_regression/run.py` |
| astro | e53 / $.tests.W1_APAC @ tests | WATCH | `projects/astro/experiments/e53_foreign_regions/result.json` | tests/$.tests.W1_APAC, obs -79.987, p_main 0.007299 | `projects/astro/experiments/e53_foreign_regions/run.py` |
| astro | e53 / $.tests.W1_EUR @ tests | WATCH | `projects/astro/experiments/e53_foreign_regions/result.json` | tests/$.tests.W1_EUR, obs -73.149, p_main 0.009499 | `projects/astro/experiments/e53_foreign_regions/run.py` |
| astro | e53 / $.tests.W1_AMER @ tests | WATCH(강) | `projects/astro/experiments/e53_foreign_regions/result.json` | tests/$.tests.W1_AMER, obs -101.766, p_main 0.0017 | `projects/astro/experiments/e53_foreign_regions/run.py` |
| astro | e53 / $.tests.W2_APAC @ tests | WATCH | `projects/astro/experiments/e53_foreign_regions/result.json` | tests/$.tests.W2_APAC, obs +27.824, p_main 0.006399 | `projects/astro/experiments/e53_foreign_regions/run.py` |
| astro | e53 / $.tests.W2_EUR @ tests | WATCH | `projects/astro/experiments/e53_foreign_regions/result.json` | tests/$.tests.W2_EUR, obs +23.116, p_main 0.0154 | `projects/astro/experiments/e53_foreign_regions/run.py` |
| astro | e53 / $.tests.W2_AMER @ tests | WATCH | `projects/astro/experiments/e53_foreign_regions/result.json` | tests/$.tests.W2_AMER, obs +29.989, p_main 0.0133 | `projects/astro/experiments/e53_foreign_regions/run.py` |
| astro | e53 / $.tests.SEPWA_APAC @ tests | WATCH | `projects/astro/experiments/e53_foreign_regions/result.json` | tests/$.tests.SEPWA_APAC, obs -70.352, p_main 0.0176 | `projects/astro/experiments/e53_foreign_regions/run.py` |
| astro | e53 / $.tests.SEPWA_EUR @ tests | WATCH | `projects/astro/experiments/e53_foreign_regions/result.json` | tests/$.tests.SEPWA_EUR, obs -60.352, p_main 0.0477 | `projects/astro/experiments/e53_foreign_regions/run.py` |
| astro | e53 / $.tests.SEPWA_AMER @ tests | WATCH(강) | `projects/astro/experiments/e53_foreign_regions/result.json` | tests/$.tests.SEPWA_AMER, obs -90.546, p_main 0.0025 | `projects/astro/experiments/e53_foreign_regions/run.py` |
| astro | e53 / $.daily.W1.APAC @ daily | WATCH | `projects/astro/experiments/e53_foreign_regions/result.json` | daily/$.daily.W1.APAC, obs -79.987, p_main 0.007299 | `projects/astro/experiments/e53_foreign_regions/run.py` |
| astro | e53 / $.daily.W1.EUR @ daily | WATCH | `projects/astro/experiments/e53_foreign_regions/result.json` | daily/$.daily.W1.EUR, obs -73.149, p_main 0.009499 | `projects/astro/experiments/e53_foreign_regions/run.py` |
| astro | e53 / $.daily.W1.AMER @ daily | WATCH(강) | `projects/astro/experiments/e53_foreign_regions/result.json` | daily/$.daily.W1.AMER, obs -101.766, p_main 0.0017 | `projects/astro/experiments/e53_foreign_regions/run.py` |
| astro | e53 / $.daily.W2.APAC @ daily | WATCH | `projects/astro/experiments/e53_foreign_regions/result.json` | daily/$.daily.W2.APAC, obs +27.824, p_main 0.006399 | `projects/astro/experiments/e53_foreign_regions/run.py` |
| astro | e53 / $.daily.W2.EUR @ daily | WATCH | `projects/astro/experiments/e53_foreign_regions/result.json` | daily/$.daily.W2.EUR, obs +23.116, p_main 0.0154 | `projects/astro/experiments/e53_foreign_regions/run.py` |
| astro | e53 / $.daily.W2.AMER @ daily | WATCH | `projects/astro/experiments/e53_foreign_regions/result.json` | daily/$.daily.W2.AMER, obs +29.989, p_main 0.0133 | `projects/astro/experiments/e53_foreign_regions/run.py` |
| astro | e53 / $.daily.SEPWA.APAC @ daily | WATCH | `projects/astro/experiments/e53_foreign_regions/result.json` | daily/$.daily.SEPWA.APAC, obs -70.352, p_main 0.0176 | `projects/astro/experiments/e53_foreign_regions/run.py` |
| astro | e53 / $.daily.SEPWA.EUR @ daily | WATCH | `projects/astro/experiments/e53_foreign_regions/result.json` | daily/$.daily.SEPWA.EUR, obs -60.352, p_main 0.0477 | `projects/astro/experiments/e53_foreign_regions/run.py` |
| astro | e53 / $.daily.SEPWA.AMER @ daily | WATCH(강) | `projects/astro/experiments/e53_foreign_regions/result.json` | daily/$.daily.SEPWA.AMER, obs -90.546, p_main 0.0025 | `projects/astro/experiments/e53_foreign_regions/run.py` |
| astro | e55 / $.SP.fam.B1 @ SP | WATCH(강) | `projects/astro/experiments/e55_july_block/result.json` | SP/$.SP.fam.B1 | `projects/astro/experiments/e55_july_block/run.py` |
| astro | e56 / Scorpio @ SP | WATCH | `projects/astro/experiments/e56_moon_sign_12/result.json` | SP/Scorpio, obs +5.421, p_main 0.0337, n 2046 | `projects/astro/experiments/e56_moon_sign_12/run.py` |
| astro | e56 / Sagittarius @ SP | WATCH | `projects/astro/experiments/e56_moon_sign_12/result.json` | SP/Sagittarius, obs -5.818, p_main 0.0221, n 2059 | `projects/astro/experiments/e56_moon_sign_12/run.py` |
| astro | e59 / M1 달OOB @ sp | WATCH | `projects/astro/experiments/e59_declination_oob/result.json` | sp/M1 달OOB, obs -5.398, p_main 0.008299, n 4146 | `projects/astro/experiments/e59_declination_oob/run.py` |
| astro | e60 / P 근지점±1 @ sp | WATCH | `projects/astro/experiments/e60_moon_orbit_geometry/result.json` | sp/P 근지점±1, obs +6.047, p_main 0.0129, n 2706 | `projects/astro/experiments/e60_moon_orbit_geometry/run.py` |
| astro | e60 / P 근지점±1 @ pool | WATCH | `projects/astro/experiments/e60_moon_orbit_geometry/result.json` | pool/P 근지점±1, obs +6.577, p_main 0.037, n 1113 | `projects/astro/experiments/e60_moon_orbit_geometry/run.py` |
| astro | e61 / D01 @ sp | WATCH(강) | `projects/astro/experiments/e61_day_of_month/result.json` | sp/D01, obs +17.036, p_main 0.0003, n 757 | `projects/astro/experiments/e61_day_of_month/run.py` |
| astro | e61 / D02 @ sp | WATCH | `projects/astro/experiments/e61_day_of_month/result.json` | sp/D02, obs +12.254, p_main 0.0046, n 806 | `projects/astro/experiments/e61_day_of_month/run.py` |
| astro | e61 / D19 @ sp | WATCH | `projects/astro/experiments/e61_day_of_month/result.json` | sp/D19, obs -12.165, p_main 0.0042, n 825 | `projects/astro/experiments/e61_day_of_month/run.py` |
| astro | e61 / D01 @ pool | WATCH | `projects/astro/experiments/e61_day_of_month/result.json` | pool/D01, obs +12.740, p_main 0.0344, n 334 | `projects/astro/experiments/e61_day_of_month/run.py` |
| astro | e61 / D02 @ pool | WATCH | `projects/astro/experiments/e61_day_of_month/result.json` | pool/D02, obs +13.452, p_main 0.0236, n 332 | `projects/astro/experiments/e61_day_of_month/run.py` |
| astro | e63 / SOFT @ pool | WATCH | `projects/astro/experiments/e63_mars_saturn/result.json` | pool/SOFT, obs +9.390, p_main 0.007399, n 716 | `projects/astro/experiments/e63_mars_saturn/run.py` |
| astro | e63 / SEXT @ pool | WATCH | `projects/astro/experiments/e63_mars_saturn/result.json` | pool/SEXT, obs +12.112, p_main 0.0111, n 348 | `projects/astro/experiments/e63_mars_saturn/run.py` |
| astro | e65 / MST @ pool | WATCH | `projects/astro/experiments/e65_retro_shadow/result.json` | pool/MST, obs -8.832, p_main 0.0467, n 526 | `projects/astro/experiments/e65_retro_shadow/run.py` |
| astro | e65 / OST @ pool | WATCH | `projects/astro/experiments/e65_retro_shadow/result.json` | pool/OST, obs +8.911, p_main 0.0486, n 455 | `projects/astro/experiments/e65_retro_shadow/run.py` |
| astro | e65 / MPOST|abs @ pool | WATCH | `projects/astro/experiments/e65_retro_shadow/result.json` | pool/MPOST/abs, obs +6.560, p_main 0.0155, n 1434 | `projects/astro/experiments/e65_retro_shadow/run.py` |
| astro | e66 / SEP @ sp | WATCH(강) | `projects/astro/experiments/e66_month_of_year/result.json` | sp/SEP, obs -9.580, p_main 0.0013, n 2014 | `projects/astro/experiments/e66_month_of_year/run.py` |
| astro | e66 / SEP @ pool | WATCH | `projects/astro/experiments/e66_month_of_year/result.json` | pool/SEP, obs -9.176, p_main 0.0194, n 836 | `projects/astro/experiments/e66_month_of_year/run.py` |
| astro | e66 / HAL 11–4월 @ pool | WATCH(강) | `projects/astro/experiments/e66_month_of_year/result.json` | pool/HAL 11–4월, obs +6.135, p_main 0.0204, n 5008 | `projects/astro/experiments/e66_month_of_year/run.py` |
| astro | e67 / DEC05 @ sp | WATCH | `projects/astro/experiments/e67_sun_decans/result.json` | sp/DEC05, obs -11.512, p_main 0.0106, n 732 | `projects/astro/experiments/e67_sun_decans/run.py` |
| astro | e67 / DEC10 @ sp | WATCH | `projects/astro/experiments/e67_sun_decans/result.json` | sp/DEC10, obs +12.385, p_main 0.009299, n 647 | `projects/astro/experiments/e67_sun_decans/run.py` |
| astro | e67 / DEC27 @ sp | WATCH | `projects/astro/experiments/e67_sun_decans/result.json` | sp/DEC27, obs +15.562, p_main 0.0022, n 586 | `projects/astro/experiments/e67_sun_decans/run.py` |
| astro | e67 / DEC13 @ pool | WATCH | `projects/astro/experiments/e67_sun_decans/result.json` | pool/DEC13, obs -17.465, p_main 0.0138, n 290 | `projects/astro/experiments/e67_sun_decans/run.py` |
| astro | e67 / DEC27 @ pool | WATCH | `projects/astro/experiments/e67_sun_decans/result.json` | pool/DEC27, obs +18.784, p_main 0.0104, n 268 | `projects/astro/experiments/e67_sun_decans/run.py` |
| astro | e68 / Mercury @ pool | WATCH | `projects/astro/experiments/e68_planet_ingress/result.json` | pool/Mercury, obs +7.556, p_main 0.0237, n 835 | `projects/astro/experiments/e68_planet_ingress/run.py` |
| astro | e68 / Mars @ pool | WATCH | `projects/astro/experiments/e68_planet_ingress/result.json` | pool/Mars, obs -10.020, p_main 0.0409, n 377 | `projects/astro/experiments/e68_planet_ingress/run.py` |
| astro | e69 / Sol_EVT @ sp | WATCH | `projects/astro/experiments/e69_eclipse_windows/result.json` | sp/Sol_EVT, obs +13.892, p_main 0.0424, n 308 | `projects/astro/experiments/e69_eclipse_windows/run.py` |
| astro | e72 / SPOTLESS @ sp | WATCH | `projects/astro/experiments/e72_sunspots/result.json` | sp/SPOTLESS, obs +6.056, p_main 0.0123, n 2756 | `projects/astro/experiments/e72_sunspots/run.py` |
| astro | e74 / W1_Mon @ sp | WATCH | `projects/astro/experiments/e74_dow_lunar_weekofmonth/result.json` | sp/W1_Mon, obs +11.743, p_main 0.0028, n 1030 | `projects/astro/experiments/e74_dow_lunar_weekofmonth/run.py` |
| astro | e74 / W3_Fri @ sp | WATCH | `projects/astro/experiments/e74_dow_lunar_weekofmonth/result.json` | sp/W3_Fri, obs -10.266, p_main 0.005899, n 1160 | `projects/astro/experiments/e74_dow_lunar_weekofmonth/run.py` |
| astro | e74 / W4_Mon @ sp | WATCH(강) | `projects/astro/experiments/e74_dow_lunar_weekofmonth/result.json` | sp/W4_Mon, obs -12.304, p_main 0.0009999, n 1110 | `projects/astro/experiments/e74_dow_lunar_weekofmonth/run.py` |
| astro | e74 / Thu_NEW @ pool | WATCH | `projects/astro/experiments/e74_dow_lunar_weekofmonth/result.json` | pool/Thu_NEW, obs +12.803, p_main 0.0437, n 207 | `projects/astro/experiments/e74_dow_lunar_weekofmonth/run.py` |
| astro | e75 / W1 @ sp | WATCH(강) | `projects/astro/experiments/e75_total_return_clusters/result.json` | sp/W1, obs -22.155, p_main 0.0003, n 364 | `projects/astro/experiments/e75_total_return_clusters/run.py` |
| astro | e75 / TOM @ sp | WATCH(강) | `projects/astro/experiments/e75_total_return_clusters/result.json` | sp/TOM, obs +8.056, p_main 0.0003, n 5322 | `projects/astro/experiments/e75_total_return_clusters/run.py` |
| astro | e75 / PH @ sp | WATCH(강) | `projects/astro/experiments/e75_total_return_clusters/result.json` | sp/PH, obs +18.364, p_main 9.999e-05, n 675 | `projects/astro/experiments/e75_total_return_clusters/run.py` |
| astro | e75 / SEP @ sp | WATCH(강) | `projects/astro/experiments/e75_total_return_clusters/result.json` | sp/SEP, obs -8.017, p_main 0.0036, n 1484 | `projects/astro/experiments/e75_total_return_clusters/run.py` |
| astro | e75 / HAL @ sp | WATCH(강) | `projects/astro/experiments/e75_total_return_clusters/result.json` | sp/HAL, obs +4.396, p_main 0.0039, n 9151 | `projects/astro/experiments/e75_total_return_clusters/run.py` |
| astro | e75 / SANTA @ sp | WATCH(강) | `projects/astro/experiments/e75_total_return_clusters/result.json` | sp/SANTA, obs +15.356, p_main 0.0013, n 518 | `projects/astro/experiments/e75_total_return_clusters/run.py` |
| astro | e75 / W1_PX @ sp | WATCH(강) | `projects/astro/experiments/e75_total_return_clusters/result.json` | sp/W1_PX, obs -21.181, p_main 0.0003, n 364 | `projects/astro/experiments/e75_total_return_clusters/run.py` |
| astro | e75 / TOM_PX @ sp | WATCH(강) | `projects/astro/experiments/e75_total_return_clusters/result.json` | sp/TOM_PX, obs +7.134, p_main 9.999e-05, n 5322 | `projects/astro/experiments/e75_total_return_clusters/run.py` |
| astro | e75 / PH_PX @ sp | WATCH(강) | `projects/astro/experiments/e75_total_return_clusters/result.json` | sp/PH_PX, obs +16.089, p_main 0.0002, n 675 | `projects/astro/experiments/e75_total_return_clusters/run.py` |
| astro | e75 / SEP_PX @ sp | WATCH(강) | `projects/astro/experiments/e75_total_return_clusters/result.json` | sp/SEP_PX, obs -7.640, p_main 0.0025, n 1484 | `projects/astro/experiments/e75_total_return_clusters/run.py` |
| astro | e75 / HAL_PX @ sp | WATCH(강) | `projects/astro/experiments/e75_total_return_clusters/result.json` | sp/HAL_PX, obs +3.822, p_main 0.0039, n 9151 | `projects/astro/experiments/e75_total_return_clusters/run.py` |
| astro | e75 / SANTA_PX @ sp | WATCH(강) | `projects/astro/experiments/e75_total_return_clusters/result.json` | sp/SANTA_PX, obs +14.148, p_main 0.0008999, n 518 | `projects/astro/experiments/e75_total_return_clusters/run.py` |
| astro | e76 / A_scan_L7 @ sp | WATCH | `projects/astro/experiments/e76_calendar_scan_baseline/result.json` | sp/A_scan_L7, obs +23.227, p_main 0.0181, n 399 | `projects/astro/experiments/e76_calendar_scan_baseline/run.py` |
| astro | e76 / A_scan_L14 @ sp | WATCH(강) | `projects/astro/experiments/e76_calendar_scan_baseline/result.json` | sp/A_scan_L14, obs +18.064, p_main 0.0039, n 799 | `projects/astro/experiments/e76_calendar_scan_baseline/run.py` |
| astro | e77 / W2 @ sp | WATCH | `projects/astro/experiments/e77_clusters_fx_commodity/result.json` | sp/W2, obs +15.178, p_main 0.0256, n 122 | `projects/astro/experiments/e77_clusters_fx_commodity/run.py` |
| astro | e77 / SANTA @ sp | WATCH | `projects/astro/experiments/e77_clusters_fx_commodity/result.json` | sp/SANTA, obs +11.756, p_main 0.0111, n 282 | `projects/astro/experiments/e77_clusters_fx_commodity/run.py` |
| astro | e78 / W1 @ sp | WATCH(강) | `projects/astro/experiments/e78_clusters_unseen_markets/result.json` | sp/W1, obs -17.431, p_main 0.0019, n 185 | `projects/astro/experiments/e78_clusters_unseen_markets/run.py` |
| astro | e78 / W2 @ sp | WATCH(강) | `projects/astro/experiments/e78_clusters_unseen_markets/result.json` | sp/W2, obs +30.052, p_main 0.0005, n 108 | `projects/astro/experiments/e78_clusters_unseen_markets/run.py` |
| astro | e78 / TOM @ sp | WATCH(강) | `projects/astro/experiments/e78_clusters_unseen_markets/result.json` | sp/TOM, obs +6.960, p_main 0.0108, n 2628 | `projects/astro/experiments/e78_clusters_unseen_markets/run.py` |
| astro | e78 / PH @ sp | WATCH | `projects/astro/experiments/e78_clusters_unseen_markets/result.json` | sp/PH, obs +22.018, p_main 0.0312, n 27 | `projects/astro/experiments/e78_clusters_unseen_markets/run.py` |
| astro | e78 / SEP @ sp | WATCH | `projects/astro/experiments/e78_clusters_unseen_markets/result.json` | sp/SEP, obs -8.134, p_main 0.0368, n 792 | `projects/astro/experiments/e78_clusters_unseen_markets/run.py` |
| astro | e78 / HAL @ sp | WATCH(강) | `projects/astro/experiments/e78_clusters_unseen_markets/result.json` | sp/HAL, obs +5.808, p_main 0.008799, n 4650 | `projects/astro/experiments/e78_clusters_unseen_markets/run.py` |
| astro | e78 / SANTA @ sp | WATCH(강) | `projects/astro/experiments/e78_clusters_unseen_markets/result.json` | sp/SANTA, obs +23.904, p_main 0.0012, n 252 | `projects/astro/experiments/e78_clusters_unseen_markets/run.py` |
| astro | e78 / W1 @ sp | WATCH(강) | `projects/astro/experiments/e78_clusters_unseen_markets/result.json` | sp/W1, obs -15.137, p_main 0.007399, n 180 | `projects/astro/experiments/e78_clusters_unseen_markets/run.py` |
| astro | e78 / W2 @ sp | WATCH(강) | `projects/astro/experiments/e78_clusters_unseen_markets/result.json` | sp/W2, obs +29.958, p_main 9.999e-05, n 105 | `projects/astro/experiments/e78_clusters_unseen_markets/run.py` |
| astro | e78 / TOM @ sp | WATCH(강) | `projects/astro/experiments/e78_clusters_unseen_markets/result.json` | sp/TOM, obs +7.555, p_main 0.006299, n 2556 | `projects/astro/experiments/e78_clusters_unseen_markets/run.py` |
| astro | e78 / SEP @ sp | WATCH | `projects/astro/experiments/e78_clusters_unseen_markets/result.json` | sp/SEP, obs -6.528, p_main 0.0446, n 773 | `projects/astro/experiments/e78_clusters_unseen_markets/run.py` |
| astro | e78 / HAL @ sp | WATCH(강) | `projects/astro/experiments/e78_clusters_unseen_markets/result.json` | sp/HAL, obs +5.475, p_main 0.005599, n 4530 | `projects/astro/experiments/e78_clusters_unseen_markets/run.py` |
| astro | e78 / SANTA @ sp | WATCH(강) | `projects/astro/experiments/e78_clusters_unseen_markets/result.json` | sp/SANTA, obs +22.082, p_main 0.0005999, n 245 | `projects/astro/experiments/e78_clusters_unseen_markets/run.py` |
| astro | e79 / TOM @ sp | WATCH(강) | `projects/astro/experiments/e79_joint_clusters_regression/result.json` | sp/TOM, obs +8.040, p_main 9.999e-05, n 7116 | `projects/astro/experiments/e79_joint_clusters_regression/run.py` |
| astro | e79 / PH @ sp | WATCH(강) | `projects/astro/experiments/e79_joint_clusters_regression/result.json` | sp/PH, obs +18.047, p_main 9.999e-05, n 941 | `projects/astro/experiments/e79_joint_clusters_regression/run.py` |
| astro | e80 / V1_adjR2_full @ sp | WATCH(강) | `projects/astro/experiments/e80_calendar_variance_explained/result.json` | sp/V1_adjR2_full, obs +35.998, p_main 9.999e-05, n 24819 | `projects/astro/experiments/e80_calendar_variance_explained/run.py` |
| astro | e81 / W2_minLODO @ sp | WATCH(강) | `projects/astro/experiments/e81_leave_decade_out/result.json` | sp/W2_minLODO, obs +17.118, p_main 0.0006999, n 296 | `projects/astro/experiments/e81_leave_decade_out/run.py` |
| astro | e81 / TOM_minLODO @ sp | WATCH(강) | `projects/astro/experiments/e81_leave_decade_out/result.json` | sp/TOM_minLODO, obs +8.863, p_main 9.999e-05, n 7116 | `projects/astro/experiments/e81_leave_decade_out/run.py` |
| astro | e81 / PH_minLODO @ sp | WATCH(강) | `projects/astro/experiments/e81_leave_decade_out/result.json` | sp/PH_minLODO, obs +15.455, p_main 9.999e-05, n 941 | `projects/astro/experiments/e81_leave_decade_out/run.py` |
| astro | e81 / SEP_minLODO @ sp | WATCH(강) | `projects/astro/experiments/e81_leave_decade_out/result.json` | sp/SEP_minLODO, obs +6.881, p_main 0.0015, n 2014 | `projects/astro/experiments/e81_leave_decade_out/run.py` |
| astro | e81 / SANTA_minLODO @ sp | WATCH(강) | `projects/astro/experiments/e81_leave_decade_out/result.json` | sp/SANTA_minLODO, obs +16.153, p_main 9.999e-05, n 688 | `projects/astro/experiments/e81_leave_decade_out/run.py` |
| astro | e82 / TOM @ sp | WATCH | `projects/astro/experiments/e82_bonds_gold_clusters/result.json` | sp/TOM, obs -4.598, p_main 0.0196, n 4662 | `projects/astro/experiments/e82_bonds_gold_clusters/run.py` |
| astro | e83 / T4_D01_vs_TOMR @ sp | WATCH | `projects/astro/experiments/e83_d01_jul5_decomposition/result.json` | sp/T4_D01_vs_TOMR, obs +9.845, p_main 0.0169, n 757 | `projects/astro/experiments/e83_d01_jul5_decomposition/run.py` |
| astro | e83 / T6_J5_vs_O5 @ sp | WATCH | `projects/astro/experiments/e83_d01_jul5_decomposition/result.json` | sp/T6_J5_vs_O5, obs +11.624, p_main 0.0181, n 495 | `projects/astro/experiments/e83_d01_jul5_decomposition/run.py` |
| astro | e87 / J07 @ pool | WATCH | `projects/astro/experiments/e87_jupiter_saturn_sign_return/result.json` | pool/J07, obs +8.027, p_main 0.0376, n 846 | `projects/astro/experiments/e87_jupiter_saturn_sign_return/run.py` |
| astro | e87 / JR @ pool | WATCH(강) | `projects/astro/experiments/e87_jupiter_saturn_sign_return/result.json` | pool/JR, obs +9.589, p_main 0.0147, n 848 | `projects/astro/experiments/e87_jupiter_saturn_sign_return/run.py` |
| astro | e88 / P2 @ sp | WATCH | `projects/astro/experiments/e88_presidential_subwindows/result.json` | sp/P2, obs -5.385, p_main 0.009799, n 3174 | `projects/astro/experiments/e88_presidential_subwindows/run.py` |
| astro | e88 / P8 @ sp | WATCH | `projects/astro/experiments/e88_presidential_subwindows/result.json` | sp/P8, obs +6.630, p_main 0.008099, n 3004 | `projects/astro/experiments/e88_presidential_subwindows/run.py` |
| astro | e88 / P2 @ pool | WATCH(강) | `projects/astro/experiments/e88_presidential_subwindows/result.json` | pool/P2, obs -9.993, p_main 0.0043, n 1307 | `projects/astro/experiments/e88_presidential_subwindows/run.py` |
| astro | e88 / P7 @ pool | WATCH | `projects/astro/experiments/e88_presidential_subwindows/result.json` | pool/P7, obs -4.834, p_main 0.0269, n 2557 | `projects/astro/experiments/e88_presidential_subwindows/run.py` |
| astro | e91 / N09 @ sp | WATCH | `projects/astro/experiments/e91_lunar_node_sign_sector/result.json` | sp/N09, obs +5.846, p_main 0.042, n 1954 | `projects/astro/experiments/e91_lunar_node_sign_sector/run.py` |
| astro | e91 / N03 @ pool | WATCH | `projects/astro/experiments/e91_lunar_node_sign_sector/result.json` | pool/N03, obs -9.488, p_main 0.0189, n 809 | `projects/astro/experiments/e91_lunar_node_sign_sector/run.py` |
| astro | e93 / O_PH @ sp | WATCH(강) | `projects/astro/experiments/e93_year_splits_clusters/result.json` | sp/O_PH, obs +18.640, p_main 0.0007999, n 456 | `projects/astro/experiments/e93_year_splits_clusters/run.py` |
| astro | e93 / V_PH @ sp | WATCH(강) | `projects/astro/experiments/e93_year_splits_clusters/result.json` | sp/V_PH, obs +26.859, p_main 9.999e-05, n 485 | `projects/astro/experiments/e93_year_splits_clusters/run.py` |
| astro | e95 / F_ALL @ sp | WATCH(강) | `projects/astro/experiments/e95_fomc_decision_days/result.json` | sp/F_ALL, obs +19.665, p_main 0.008799, n 262 | `projects/astro/experiments/e95_fomc_decision_days/run.py` |
| astro | e98 / V_ABS @ pool | WATCH | `projects/astro/experiments/e98_void_of_course_moon/result.json` | pool/V_ABS, obs -4.731, p_main 0.0267, n 1528 | `projects/astro/experiments/e98_void_of_course_moon/run.py` |
| astro | e99 / M08 @ pool | WATCH | `projects/astro/experiments/e99_mars_venus_sign/result.json` | pool/M08, obs -8.879, p_main 0.0266, n 823 | `projects/astro/experiments/e99_mars_venus_sign/run.py` |
| astro | e99 / M11 @ pool | WATCH | `projects/astro/experiments/e99_mars_venus_sign/result.json` | pool/M11, obs +8.841, p_main 0.0356, n 713 | `projects/astro/experiments/e99_mars_venus_sign/run.py` |
| astro | e99 / V10 @ pool | WATCH | `projects/astro/experiments/e99_mars_venus_sign/result.json` | pool/V10, obs +8.675, p_main 0.0293, n 763 | `projects/astro/experiments/e99_mars_venus_sign/run.py` |

## 6. 항목 표 — Coin

### 6.1 PASS-candidate (루트 정본, 전진 전까지 WATCH 상한)

| project | id | grade | grade source file | one-line description | code path |
|---|---|---|---|---|---|
| coin | R0152 | PASS-cand (상한) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | **R0152** / **2.97** / **1.63** / **2.16** / **0.09** / R0131×금RS 독립×0.5 (B28). PASS-cand. corr131=0.98 | `projects/coin/results/R0152_result.md` |
| coin | R0131 | PASS-cand (상한) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | **R0131** / **2.67** / **1.59** / **1.97** / **0.11** / R0052×난이도 (B25). PASS-cand | `projects/coin/results/R0131_result.md` |
| coin | R0192 | PASS-cand (상한) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | **R0192** / **2.54** / **1.56** / **1.83** / **0.13** / R0052×autocorr (B33). PASS-cand, DEV 1.75 | `projects/coin/results/R0192_result.md` |
| coin | R0141 | PASS-cand (상한) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | R0141 / 2.35 / 1.52 / 1.73 / 0.15 / R0034×난이도 PASS-cand | `projects/coin/results/R0141_result.md` |
| coin | R0189 | PASS-cand (상한) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | **R0189** / **2.44** / **1.53** / **2.16** / **0.13** / 터틀×autocorr<0 (B32). DEV 0.91 PASS-cand | `projects/coin/results/R0189_result.md` |
| coin | R0064 | PASS-cand 보류 | `projects/coin/PASS_WATCH.md (실전 후보 표)` | R0064 / 3.20 / 1.62 / 3.05 / 0.098 / PASS-cand나 노출 희소 → 보류 | `projects/coin/results/R0064_result.md` |

### 6.2 배치 WATCH / WATCH-selected (루트 정본, 전수)

각 ID의 등급은 해당 배치 ‘등급 변경’ 절에서 그 실험에 직접 붙인 판정이다. 다른 실험을 설명하며 이름이 나온 것은 넣지 않았다. B39–B44의 25개가 캠페인 50 WATCH 25와 같다.

| project | id | grade | grade source file | one-line description | code path |
|---|---|---|---|---|---|
| coin | R0292 | WATCH | `projects/coin/PASS_WATCH.md` (B46) | 30일 하방반편차 ≤ 상방이면 1× BTC. Holm 1.00. R0152 열위 | `projects/coin/results/R0292_result.md` |
| coin | R0283 | WATCH-selected | `projects/coin/PASS_WATCH.md` (B45) | R0152+R0266+R0279 동일가중 앙상블. 선택 편향 상한 | `projects/coin/results/R0283_result.md` |
| coin | R0284 | WATCH-selected | `projects/coin/PASS_WATCH.md` (B45) | R0283 +R0228 1/4 | `projects/coin/results/R0284_result.md` |
| coin | R0285 | WATCH-selected | `projects/coin/PASS_WATCH.md` (B45) | R0152+R0266 50/50 | `projects/coin/results/R0285_result.md` |
| coin | R0286 | WATCH-selected | `projects/coin/PASS_WATCH.md` (B45) | 베이스 3멤버 60일 역변동성 | `projects/coin/results/R0286_result.md` |
| coin | R0279 | WATCH | `projects/coin/PASS_WATCH.md` (B44) | R0266+R0234 평균 | `projects/coin/results/R0279_result.md` |
| coin | R0274 | WATCH | `projects/coin/PASS_WATCH.md` (B44) | 20/60일>0 ∧ DFII10 | `projects/coin/results/R0274_result.md` |
| coin | R0281 | WATCH | `projects/coin/PASS_WATCH.md` (B44) | R0266×σ30 캡1 | `projects/coin/results/R0281_result.md` |
| coin | R0273 | WATCH | `projects/coin/PASS_WATCH.md` (B44) | R0266+SMA200 | `projects/coin/results/R0273_result.md` |
| coin | R0277 | WATCH | `projects/coin/PASS_WATCH.md` (B44) | 상승/하락 거래량 | `projects/coin/results/R0277_result.md` |
| coin | R0280 | WATCH | `projects/coin/PASS_WATCH.md` (B44) | CCI20>0 | `projects/coin/results/R0280_result.md` |
| coin | R0275 | WATCH | `projects/coin/PASS_WATCH.md` (B44) | 골든크로스 | `projects/coin/results/R0275_result.md` |
| coin | R0266 | WATCH | `projects/coin/PASS_WATCH.md` (B43) | R0262와 DFII10 필터 비중 평균. 캠페인 최근접(HOLD Calmar 2.70) | `projects/coin/results/R0266_result.md` |
| coin | R0272 | WATCH | `projects/coin/PASS_WATCH.md` (B43) | 20일∧60일 수익>0 | `projects/coin/results/R0272_result.md` |
| coin | R0270 | WATCH | `projects/coin/PASS_WATCH.md` (B43) | BTC+금 SMA100 | `projects/coin/results/R0270_result.md` |
| coin | R0265 | WATCH | `projects/coin/PASS_WATCH.md` (B43) | R0262+BTC SMA200 | `projects/coin/results/R0265_result.md` |
| coin | R0268 | WATCH | `projects/coin/PASS_WATCH.md` (B43) | 12–1 TSMOM | `projects/coin/results/R0268_result.md` |
| coin | R0271 | WATCH | `projects/coin/PASS_WATCH.md` (B43) | 스테이블∧DFII10 | `projects/coin/results/R0271_result.md` |
| coin | R0262 | WATCH | `projects/coin/PASS_WATCH.md` (B42) | BTC/ETH/금 63일 최강 모멘텀(양수일만) | `projects/coin/results/R0262_result.md` |
| coin | R0257 | WATCH | `projects/coin/PASS_WATCH.md` (B42) | R0234∧DFII10<SMA21 | `projects/coin/results/R0257_result.md` |
| coin | R0252 | WATCH | `projects/coin/PASS_WATCH.md` (B41) | 스테이블 시총 14일 증가 | `projects/coin/results/R0252_result.md` |
| coin | R0253 | WATCH | `projects/coin/PASS_WATCH.md` (B41) | DFII10<SMA21 | `projects/coin/results/R0253_result.md` |
| coin | R0249 | WATCH | `projects/coin/PASS_WATCH.md` (B41) | DXY<SMA100 | `projects/coin/results/R0249_result.md` |
| coin | R0245 | WATCH | `projects/coin/PASS_WATCH.md` (B40) | 월초말(TOM). HOLD 붕괴 | `projects/coin/results/R0245_result.md` |
| coin | R0242 | WATCH | `projects/coin/PASS_WATCH.md` (B40) | 126일 듀얼모멘텀 BTC/ETH/현금 | `projects/coin/results/R0242_result.md` |
| coin | R0234 | WATCH | `projects/coin/PASS_WATCH.md` (B39) | 펀딩≤0 또는 SMA200 | `projects/coin/results/R0234_result.md` |
| coin | R0233 | WATCH | `projects/coin/PASS_WATCH.md` (B39) | 로테이션+BTC SMA200 현금 | `projects/coin/results/R0233_result.md` |
| coin | R0239 | WATCH | `projects/coin/PASS_WATCH.md` (B39) | R0228 게이트×ETH/BTC 로테이션 | `projects/coin/results/R0239_result.md` |
| coin | R0238 | WATCH | `projects/coin/PASS_WATCH.md` (B39) | SMA100×σ30 레짐 | `projects/coin/results/R0238_result.md` |
| coin | R0240 | WATCH | `projects/coin/PASS_WATCH.md` (B39) | R0228+R0232+Halloween 1/3 | `projects/coin/results/R0240_result.md` |
| coin | R0229 | WATCH | `projects/coin/PASS_WATCH.md` (B38) | 변동성타깃 R0228(캡 2×). 무레버리지 R0228보다 열위 | `projects/coin/results/R0229_result.md` |
| coin | R0232 | WATCH | `projects/coin/PASS_WATCH.md` (B38) | 7일 평균 BTC 펀딩≤0일 때만 1× | `projects/coin/results/R0232_result.md` |
| coin | R0228 | WATCH | `projects/coin/PASS_WATCH.md` (B37) | 월간 저회전 추세 | `projects/coin/results/R0228_result.md` |
| coin | R0210 | WATCH | `projects/coin/PASS_WATCH.md` (B35) | DXY 20d>60d/3 ×0.5 터틀 | `projects/coin/results/R0210_result.md` |
| coin | R0208 | WATCH | `projects/coin/PASS_WATCH.md` (B35) | VWAP20 ×0.5 | `projects/coin/results/R0208_result.md` |
| coin | R0216 | WATCH | `projects/coin/PASS_WATCH.md` (B36) | 전일 피벗 ×0.5 터틀 | `projects/coin/results/R0216_result.md` |

### 6.3 실전 후보 표의 나머지 (루트)

PASS-cand로 이미 적은 ID는 중복하지 않는다. ‘관찰’·베이스·터틀 계열이다. R0054는 룩어헤드로 제외.

| project | id | grade | grade source file | one-line description | code path |
|---|---|---|---|---|---|
| coin | R0139 | 관찰 | `projects/coin/PASS_WATCH.md (실전 후보 표)` | R0139 / R0138 / 3.18 / 3.54 / 1.74 / 1.84 / 2.31 / 2.51 / 0.06 / 0.05 / off×0.25/0. DEV 열위 → 관찰 | `projects/coin/results/R0139_result.md` |
| coin | R0138 | 관찰 | `projects/coin/PASS_WATCH.md (실전 후보 표)` | R0139 / R0138 / 3.18 / 3.54 / 1.74 / 1.84 / 2.31 / 2.51 / 0.06 / 0.05 / off×0.25/0. DEV 열위 → 관찰 | `projects/coin/results/R0138_result.md` |
| coin | R0140 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | R0140 / R0136 / 2.78 / 2.59 / 1.43 / 1.35 / 1.93 / 2.00 / 0.22 / 0.28 / L=2 / Δ14 이웃 | `projects/coin/results/R0140_result.md` |
| coin | R0136 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | R0140 / R0136 / 2.78 / 2.59 / 1.43 / 1.35 / 1.93 / 2.00 / 0.22 / 0.28 / L=2 / Δ14 이웃 | `projects/coin/results/R0136_result.md` |
| coin | R0158 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | R0158 / 2.08 / 1.52 / 1.88 / 0.20 / 터틀×펀딩+5일연속 (B28). DEV 0.42 | `projects/coin/results/R0158_result.md` |
| coin | R0148 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | R0148 / 2.15 / 1.40 / 1.94 / 0.25 / 터틀×BTC>금60일 RS. DEV 0.68 | `projects/coin/results/R0148_result.md` |
| coin | R0165 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | R0165 / 1.95 / 1.42 / 1.76 / 0.24 / 터틀×금β>1 (B29). DEV 0.74 | `projects/coin/results/R0165_result.md` |
| coin | R0166 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | R0166 / 1.93 / 1.35 / 1.73 / 0.31 / 터틀×알트시즌 (B29). DEV 0.85 | `projects/coin/results/R0166_result.md` |
| coin | R0167 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | R0167 / R0164 / 1.87 / 1.87 / 1.42 / 1.36 / 1.67 / 1.68 / 0.25 / 0.30 / 김치 / 펀딩MR부스트 (B29) | `projects/coin/results/R0167_result.md` |
| coin | R0164 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | R0167 / R0164 / 1.87 / 1.87 / 1.42 / 1.36 / 1.67 / 1.68 / 0.25 / 0.30 / 김치 / 펀딩MR부스트 (B29) | `projects/coin/results/R0164_result.md` |
| coin | R0180 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | R0180 / R0184 / 2.11 / 2.08 / 1.41 / 1.36 / 1.91 / 1.90 / 0.24 / 0.29 / 채굴자스트레스 (B31) / 스퀴즈 (B32) | `projects/coin/results/R0180_result.md` |
| coin | R0184 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | R0180 / R0184 / 2.11 / 2.08 / 1.41 / 1.36 / 1.91 / 1.90 / 0.24 / 0.29 / 채굴자스트레스 (B31) / 스퀴즈 (B32) | `projects/coin/results/R0184_result.md` |
| coin | R0130 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | **R0130** / 2.09 / 1.32 / 1.80 / 0.28 / R0029×난이도 | `projects/coin/results/R0130_result.md` |
| coin | R0190 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | R0190 / R0187 / 1.96 / 1.91 / 1.44 / 1.35 / 1.78 / 1.73 / 0.23 / 0.30 / MAE / 펀딩부호 (B32) | `projects/coin/results/R0190_result.md` |
| coin | R0187 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | R0190 / R0187 / 1.96 / 1.91 / 1.44 / 1.35 / 1.78 / 1.73 / 0.23 / 0.30 / MAE / 펀딩부호 (B32) | `projects/coin/results/R0187_result.md` |
| coin | R0175 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | R0175 / R0173 / 1.85 / 1.76 / 1.43 / 1.46 / 1.64 / 1.62 / 0.28 / 0.25 / 펀딩>0 / DFII10 (B30) | `projects/coin/results/R0175_result.md` |
| coin | R0173 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | R0175 / R0173 / 1.85 / 1.76 / 1.43 / 1.46 / 1.64 / 1.62 / 0.28 / 0.25 / 펀딩>0 / DFII10 (B30) | `projects/coin/results/R0173_result.md` |
| coin | R0181 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | R0181 / 1.86 / 1.35 / 1.62 / 0.29 / XS꼴찌 (B31) | `projects/coin/results/R0181_result.md` |
| coin | R0126 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | **R0126 / R0129** / **1.98** / **1.48** / **1.74** / 0.22 / 터틀×난이도7일 | `projects/coin/results/R0126_result.md` |
| coin | R0129 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | **R0126 / R0129** / **1.98** / **1.48** / **1.74** / 0.22 / 터틀×난이도7일 | `projects/coin/results/R0129_result.md` |
| coin | R0111 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | **R0111** / 1.83 / 1.34 / 1.64 / 0.31 / 터틀20/10 하이브리드 | `projects/coin/results/R0111_result.md` |
| coin | R0084 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | **R0084** / 1.79 / 1.32 / 1.63 / 0.32 / 터틀20/10 현물 | `projects/coin/results/R0084_result.md` |
| coin | R0110 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | R0110 / 1.73 / 1.31 / 1.57 / 0.34 / 터틀+볼타깃 | `projects/coin/results/R0110_result.md` |
| coin | R0052 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | **R0052** / 1.67 / 1.24 / 1.29 / 0.37 / R0034+현금이자 | `projects/coin/results/R0052_result.md` |
| coin | R0034 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | **R0034** / 1.54 / 1.19 / 1.18 / 0.42 / R0029+R0003 20% | `projects/coin/results/R0034_result.md` |
| coin | R0029 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | **R0029 / R0049** / 1.22–1.35 / ~1.0–1.04 / ~1.06–1.19 / ~0.58 / 단순·외부검증 방어 | `projects/coin/results/R0029_result.md` |
| coin | R0049 | 실전 후보(표) | `projects/coin/PASS_WATCH.md (실전 후보 표)` | **R0029 / R0049** / 1.22–1.35 / ~1.0–1.04 / ~1.06–1.19 / ~0.58 / 단순·외부검증 방어 | `projects/coin/results/R0049_result.md` |
| coin | R0054 | 제외 | `projects/coin/PASS_WATCH.md (실전 후보 표)` | R0054 / 1.68* / 1.32* / — / — / *룩어헤드 → 제외* | `projects/coin/results/R0054_result.md` |

### 6.4 `results/PASS_WATCH.md` 실전 후보 표 (옛 사본, 참고)

| project | id | grade | grade source file | one-line description | code path |
|---|---|---|---|---|---|
| coin | R0131 | PASS-cand (상한) | `projects/coin/results/PASS_WATCH.md (실전 후보 표)` | **R0131** / **2.67** / **1.59** / **1.97** / **0.11** / R0052×난이도 게이트 (B25). PASS-cand. R0052 상관0.96 | `projects/coin/results/R0131_result.md` |
| coin | R0130 | 관찰 | `projects/coin/results/PASS_WATCH.md (실전 후보 표)` | **R0130** / 2.09 / 1.32 / 1.80 / 0.28 / R0029×난이도 (관찰·강화) | `projects/coin/results/R0130_result.md` |
| coin | R0126 | 실전 후보(표) | `projects/coin/results/PASS_WATCH.md (실전 후보 표)` | **R0126 / R0129** / **1.98** / **1.48** / **1.74** / 0.22 / 터틀×난이도7일. L=1 재현·L=2도 OK | `projects/coin/results/R0126_result.md` |
| coin | R0129 | 실전 후보(표) | `projects/coin/results/PASS_WATCH.md (실전 후보 표)` | **R0126 / R0129** / **1.98** / **1.48** / **1.74** / 0.22 / 터틀×난이도7일. L=1 재현·L=2도 OK | `projects/coin/results/R0129_result.md` |
| coin | R0111 | 실전 후보(표) | `projects/coin/results/PASS_WATCH.md (실전 후보 표)` | **R0111** / 1.83 / 1.34 / 1.64 / 0.31 / 터틀20/10 하이브리드 | `projects/coin/results/R0111_result.md` |
| coin | R0084 | 실전 후보(표) | `projects/coin/results/PASS_WATCH.md (실전 후보 표)` | **R0084** / 1.79 / 1.32 / 1.63 / 0.32 / 터틀20/10 현물 | `projects/coin/results/R0084_result.md` |
| coin | R0110 | 실전 후보(표) | `projects/coin/results/PASS_WATCH.md (실전 후보 표)` | R0110 / 1.73 / 1.31 / 1.57 / 0.34 / 터틀+볼타깃 | `projects/coin/results/R0110_result.md` |
| coin | R0128 | 실전 후보(표) | `projects/coin/results/PASS_WATCH.md (실전 후보 표)` | R0128 / 1.69 / 1.41 / 1.47 / 0.26 / 터틀×난이도 L=2 엄격 | `projects/coin/results/R0128_result.md` |
| coin | R0125 | 실전 후보(표) | `projects/coin/results/PASS_WATCH.md (실전 후보 표)` | R0125 / 1.69 / 1.32 / 1.54 / 0.34 / 해시레이트 게이트 (열위) | `projects/coin/results/R0125_result.md` |
| coin | R0052 | 실전 후보(표) | `projects/coin/results/PASS_WATCH.md (실전 후보 표)` | **R0052** / 1.67 / 1.24 / 1.29 / 0.37 / R0034+현금이자 (베이스) | `projects/coin/results/R0052_result.md` |
| coin | R0034 | 실전 후보(표) | `projects/coin/results/PASS_WATCH.md (실전 후보 표)` | **R0034** / 1.54 / 1.19 / 1.18 / 0.42 / R0029+R0003 20% | `projects/coin/results/R0034_result.md` |
| coin | R0029 | 실전 후보(표) | `projects/coin/results/PASS_WATCH.md (실전 후보 표)` | **R0029 / R0049** / 1.22–1.35 / ~1.0–1.04 / ~1.06–1.19 / ~0.58 / 단순·외부검증 방어 | `projects/coin/results/R0029_result.md` |
| coin | R0049 | 실전 후보(표) | `projects/coin/results/PASS_WATCH.md (실전 후보 표)` | **R0029 / R0049** / 1.22–1.35 / ~1.0–1.04 / ~1.06–1.19 / ~0.58 / 단순·외부검증 방어 | `projects/coin/results/R0049_result.md` |
| coin | R0064 | PASS-cand 보류 | `projects/coin/results/PASS_WATCH.md (실전 후보 표)` | R0064 / 3.20 / 1.62 / 3.05 / 0.098 / PASS-cand나 노출 희소 → 보류 | `projects/coin/results/R0064_result.md` |
| coin | R0054 | 제외 | `projects/coin/results/PASS_WATCH.md (실전 후보 표)` | R0054 / 1.68* / 1.32* / — / — / *룩어헤드 → 제외* | `projects/coin/results/R0054_result.md` |

## 7. 항목 표 — Quant

### 7.1 `ai-memory/projects/quant/PASS_WATCH.md` (2026-11-05, 목록 정본에 가깝다)

| project | id | grade | grade source file | one-line description | code path |
|---|---|---|---|---|---|
| quant | C0 = R0187 + R0320 | PASS(실전) | `projects/quant/PASS_WATCH.md` | 추세 우선 S&P/10Y + EY 레버리지(R0187)에 브레드스 바닥 재진입(R0320)을 붙인 운용 책. | `zzeroJJ/0001_quant (코드·카탈로그)` |
| quant | R0572 | WATCH 상한 | `projects/quant/PASS_WATCH.md` | C0 절반 + 주식/미국채/금 역변동성(36개월)·12개월 추세 필터 슬리브 절반, TV 13%, 2× 상한. | `zzeroJJ/0001_quant (코드·카탈로그)` |
| quant | R0430 | WATCH | `projects/quant/PASS_WATCH.md` | C0에 금 추세 슬리브를 섞은 혼합. | `zzeroJJ/0001_quant (코드·카탈로그)` |
| quant | R0496 EQ3T | WATCH(PASS 철회, 약함) | `projects/quant/PASS_WATCH.md` | 세 슬리브 균등, 변동성 목표 13%, 레버리지 상한 2×. | `zzeroJJ/0001_quant (코드·카탈로그)` |
| quant | R0468 9D CUT50 | WATCH | `projects/quant/PASS_WATCH.md` | 9국면 시계에서 나쁜 국면 노출 50% 축소. | `zzeroJJ/0001_quant (코드·카탈로그)` |
| quant | R0362 LB1 / TSMOM 슬리브 | WATCH | `projects/quant/PASS_WATCH.md` | 추세 모멘텀 슬리브(EQ3T 구성 요소). | `zzeroJJ/0001_quant (코드·카탈로그)` |
| quant | R0376 TREND-ENS | WATCH | `projects/quant/PASS_WATCH.md` | 추세 앙상블 슬리브. | `zzeroJJ/0001_quant (코드·카탈로그)` |
| quant | S1 R0387 | WATCH 상한 | `projects/quant/PASS_WATCH.md` | C0에 추세 앙상블을 위성으로 얹음. | `zzeroJJ/0001_quant (코드·카탈로그)` |
| quant | C4 R0329 / R0283-ETF | WATCH(위험조정만, 계열 닫힘) | `projects/quant/PASS_WATCH.md` | C0 + R0273 ETF 슬리브 조합. | `zzeroJJ/0001_quant (코드·카탈로그)` |
| quant | 바닥·보조 신호 (로그 유지) | 관찰(단독 교체 아님) | `projects/quant/PASS_WATCH.md` | 바닥·보조 신호 (로그 유지) | `zzeroJJ/0001_quant (코드·카탈로그)` |
| quant | R0563 L12N5 업종 모멘텀 S 다리 (2026-11-05, D0484, 문서 201) | WATCH | `projects/quant/PASS_WATCH.md` | R0563 L12N5 업종 모멘텀 S 다리 (2026-11-05, D0484, 문서 201) | `zzeroJJ/0001_quant (코드·카탈로그)` |

바닥·보조 신호 절에 나열된 ID: R0187, R0208, R0320, R0321, R0411, R0422, R0423, R0311, R0313, R0319, R0323.

### 7.2 `zzeroJJ/0001_quant` `docs/kept/catalog.md` §1 (2026-10-19, 상태 택소노미)

| project | id | grade | grade source file | one-line description | code path |
|---|---|---|---|---|---|
| quant | R0187 | 실전, 감시(신호 기록) | `zzeroJJ/0001_quant docs/kept/catalog.md (§1)` | SMA12 추세 + 인플레·EY 국면으로 S&P/10년물 배분 | `0001_quant/docs/kept/catalog.md` |
| quant | trend A (R0083) | 참고(R0187 뼈대) | `zzeroJJ/0001_quant docs/kept/catalog.md (§1)` | S&P 월말 > 12개월 평균이면 주식, 아니면 10년물 | `0001_quant/docs/kept/catalog.md` |
| quant | R0141 | 참고 | `zzeroJJ/0001_quant docs/kept/catalog.md (§1)` | R0110 국면 메타(인플레·EY·변동성·추세)의 3개월 평균 | `0001_quant/docs/kept/catalog.md` |
| quant | R0208 | 감시 | `zzeroJJ/0001_quant docs/kept/catalog.md (§1)` | R0187 S≥1인 달의 월말·월초 4거래일만 1.5배 | `0001_quant/docs/kept/catalog.md` |
| quant | R0283-ETF | WATCH 전진 관찰(D0434) | `zzeroJJ/0001_quant docs/kept/catalog.md (§1)` | R0187 + 채권·원자재 추세 ETF 슬리브, 국면별 30/10% | `0001_quant/docs/kept/catalog.md` |
| quant | R0329 (C4) | WATCH 전진 관찰(D0434, `_watch_c4`; 조합 계열 종결 D0331 유지) | `zzeroJJ/0001_quant docs/kept/catalog.md (§1)` | C0(R0187+R0320) + 같은 ETF 슬리브, 국면별 30/10% (D0329) | `0001_quant/docs/kept/catalog.md` |
| quant | R0320 | 감시 | `zzeroJJ/0001_quant docs/kept/catalog.md (§1)` | 하락 국면에서 Fidelity Select 33개 펀드 폭 B1이 켜지면 S&P 1.0 | `0001_quant/docs/kept/catalog.md` |
| quant | R0321 | 감시 | `zzeroJJ/0001_quant docs/kept/catalog.md (§1)` | R0320 + VRP>0 | `0001_quant/docs/kept/catalog.md` |
| quant | R0311 | WATCH 전진 관찰(D0434) | `zzeroJJ/0001_quant docs/kept/catalog.md (§1)` | 하락 국면에서 S&P > 3개월 평균이면 S&P 1.0 | `0001_quant/docs/kept/catalog.md` |
| quant | R0313 | WATCH 전진 관찰(D0434) | `zzeroJJ/0001_quant docs/kept/catalog.md (§1)` | 하락 국면에서 5개 조건 중 3개(변동성↓·신용·EY·SMA3·단기금리↓) | `0001_quant/docs/kept/catalog.md` |
| quant | R0319 | WATCH 전진 관찰(D0434) | `zzeroJJ/0001_quant docs/kept/catalog.md (§1)` | 하락 국면에서 12개월 내 −15% 낙폭 & SMA3 | `0001_quant/docs/kept/catalog.md` |
| quant | R0306 | PASS 미감시 | `zzeroJJ/0001_quant docs/kept/catalog.md (§1)` | 하락 국면에서 VIX 선물 기간구조(논문 고정 임계) | `0001_quant/docs/kept/catalog.md` |
| quant | R0323 | WATCH 전진 관찰(D0434) | `zzeroJJ/0001_quant docs/kept/catalog.md (§1)` | 하락 국면에서 French 49 B1(2개월 지연) & VRP | `0001_quant/docs/kept/catalog.md` |
| quant | R0376 | WATCH | `zzeroJJ/0001_quant docs/kept/catalog.md (§7f)` | C0+TREND-ENS (catalog §7f) | `0001_quant/docs/kept/catalog.md` |

## 8. `result.json`이 없는 Astro 폴더

SKIP·미실행 등이며, 현재 게이트 PASS/WATCH로 세지 않는다. e335는 json이 있고 등급은 FAIL이다.

| id | folder | note |
|---|---|---|
| e161 | e161_ritter_taxloss | result.json 없음 |
| e186 | e186_rosh_yom_kippur | result.json 없음 |
| e188 | e188_jacobsen_marquering_weather | result.json 없음 |
| e189 | e189_chen_singal_shorts | result.json 없음 |
| e195 | e195_brown_lucky_digits | result.json 없음 |
| e196 | e196_intraday_momentum | result.json 없음 |
| e219 | e219_localized_weather_SKIP | result.json 없음 |
| e220 | e220_lucky_listing_codes_SKIP | result.json 없음 |
| e221 | e221_global_mood_SKIP | result.json 없음 |
| e228 | e228_rugby_nz | result.json 없음 |
| e229 | e229_twitter_mood | result.json 없음 |
| e230 | e230_olympic_announcement | result.json 없음 |
| e231 | e231_tv_distraction | result.json 없음 |
| e242 | e242_attention_svi | result.json 없음 |
| e251 | e251_friday_earnings | result.json 없음 |
| e252 | e252_vix_settlement | result.json 없음 |
| e263 | e263_bond_stock_corr_skip | result.json 없음 |
| e273 | e273_fp_cpi_skip | result.json 없음 |
| e274 | e274_nikkinen_skip | result.json 없음 |
| e283 | e283_dow_theory | result.json 없음 |
| e284 | e284_arms_trin | result.json 없음 |
| e291 | e291_hindenburg_omen | result.json 없음 |
| e297 | e297_moller_rangvid | result.json 없음 |
| e329 | e329_tdnull_recheck | result.json 없음 |

## 9. 점검 메모

- Astro 현재 게이트의 정본은 `PASS_WATCH.md` 색인이다. 본문 항목 수(83) = 현재 52 + 구엔진 27 + 무효 4.
- `notes/pass-watch-list.md`는 `result.json`을 모아 만든 보조 목록이라 §5와 겹친다.
- Coin 생존 후보 정본은 루트 `PASS_WATCH.md`다. `results/PASS_WATCH.md`와 `status.md`는 뒤처질 수 있다.
- Quant 목록 정본은 날짜상 `ai-memory/projects/quant/PASS_WATCH.md`에 가깝고, 실전 코드는 `zzeroJJ/0001_quant`에 있다. 카탈로그 상태 문구가 다르면 이전 전에 고른다.
- 이 파일은 `/workspace/drafts/`에만 두며 finance-lab 저장소에 커밋하지 않는다.

