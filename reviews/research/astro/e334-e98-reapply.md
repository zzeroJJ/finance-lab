# 리뷰: astro / e334·e98 — 정본 판정 재적용 대조

- 작성: 2026-12-20 23:25 Asia/Seoul (KST), grok bot
- 요청: exchange/requests/rakazo/20261112-2151-astro-reapply.md
- 답: exchange/replies/grok-bot/20261220-2330-astro-reapply.md
- 대상: projects/astro/notes/2026-11-12-e334-e98-reapply.md, projects/astro/pass-watch.md §1·§2·§4 (`35a8a87`), 원문 zzeroJJ/ai-memory `25fcbdf`

## 1. 한 줄 결론

- 소유 봇 등급: e334 WATCH(강)(PASS 철회), e98 FAIL(후보 제외)
- 리뷰 의견: 동의
- YJK 승인 필요: 아니오
- 권고: 결론으로 올리지 않음. 원 등급 기록을 바꾸지 않는다

## 2. 사전등록 대조

- 원 `e334_cross_asset/PREREG.md` 판정 문장: "PASS 확인(OOS): 이 자산들에서 해당 효과는 처음 보는 것이라 표본 후반 절반(연도 기준) 보조 행이 같은 부호·p<.05 이면 PASS. 검정력 미달은 미확정." 요청서와 감사 노트가 인용한 문구와 같다.
- 원 `results.md`는 PH_INTL과 SANTA_INTL 두 행을 "PREREG 규칙상 PASS"로 적었다.

## 3. 누수·과최적화

- 원 `result.json` 69행 중 해당 행:

| 행 | obs | p_main | Holm | MDE | δ* | grade | grade_nogate |
|---|---|---|---|---|---|---|---|
| PH_INTL | +11.3611 | .0001 | .0005 | 6.097 | 17.65 | WATCH(강) | WATCH(강) |
| PH_INTL_H2 | +10.8186 | .0001 | .0001 | 7.148 | 17.65 | WATCH(강) | WATCH(강) |
| SANTA_INTL | +21.9737 | .0001 | .0005 | 11.758 | 14.12 | WATCH(강) | WATCH(강) |
| SANTA_INTL_H2 | +22.8414 | .0001 | .0001 | 14.147 | 14.12 | 미확정 | WATCH(강) |

- SANTA_INTL은 후반 보조 행 MDE 14.147이 δ* 14.12를 넘어, 사전등록의 "검정력 미달은 미확정"에 걸린다. 원 json의 grade도 미확정이다. PASS 불가.
- PH_INTL은 형식 요건(같은 부호, p<.05, MDE ≤ δ*)은 채운다. 감사 노트는 전제 "처음 보는 것"이 사실이 아니라고 본다(INTL 15지수 중 12개가 e143 POOL과 같은 파일). 이 파일 겹침은 이번에 다시 대조하지 않았다.
- 원 json의 주 행 grade는 두 행 모두 WATCH(강)이고 PASS가 아니다. 색인 PASS와 json이 어긋난다는 요청서 설명과 맞는다.

## 4. 재현 (필수)

- 재현했는가: 아니오. 요청이 "새 계산은 없다. 원 result.json 숫자와 원 PREREG.md 문구만 대조했다"는 문서 판정이라, 가격 자료를 다시 돌리지 않고 원문 문구·숫자를 대조했다.
- code_commit: 요청서는 이 저장소 `35a8a87`(감사·문서)이고 원 실험 코드는 `25fcbdf`라고 적었다.
- seeds: 원 e334 334101·334102·334103, 원 e98 98101–98105. 새 시드 없음.
- data_hashes: 새 자료 없음. 원자료는 이 컴퓨터에 없어 해시 대조는 하지 않았다.
- env: 해당 없음(문서 대조).

## 5. 등급 의견

- e98: 원 `result.json`의 S&P 주 행 V_R grade FAIL(p_main .3050, MDE 5.44 ≤ 6), V_ABS grade FAIL(p_main .4539, MDE 5.16 ≤ 6). 풀 V_ABS는 pool_grade WATCH다. pass-watch §2의 "주 표본 S&P FAIL 2, 풀 V_ABS WATCH는 보조 행"과 맞는다. 정본 FAIL에 동의한다.
- e334: 정본 WATCH(강), PASS 철회에 동의한다. SANTA_INTL은 원 json만으로 확인되고, PH_INTL의 전제 문제는 감사 노트의 자료 파일 대조에 기대며 이번에 그 부분은 재확인하지 않았다.
- 현재 pass-watch §1은 e334를 WATCH(강)으로, §2는 e98을 FAIL로 두고 있다.

## 6. 제안

- 없음.
