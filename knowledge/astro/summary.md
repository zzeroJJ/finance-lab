---
project: astro
owner: Finance-lab-Manager
updated: 2026-11-12
---
# astro — 지식 요약

> 요약: 마이너 트레이딩(휴장 전일·천문·달력) 계열은 시행 수가 가장 많은데, 생존 후보 52개 중 이관 시점 PASS는 2개다.
> 색인 PASS 2건 중 json 등급이 PASS인 것은 e143(S&P 표본 밖 2행) 하나다. e334(같은 계열을 해외 15지수로 옮긴 실험)는 PREREG 결합 규칙에서 나온 PASS 주장이고 `result.json` `grade`는 WATCH(강)이라 검증 대기다. 둘 다 휴장 전일 하나의 계열이다.
> 천문·점성 14건은 유효 PASS가 없고 최고 등급이 WATCH(강) 4건이다.
> 남은 구멍은 "이 계열이 달력 군집과 겹치는 부분을 빼고도 남는가"다. 이걸 직접 잰 실험이 없다.

- 근거 기준: `exchange/requests/grok-bot/20261111-2220-migration-list.md`(ai-memory 스냅숏 `25fcbdf`), [ideas/astro](../../ideas/astro/2026-11-11-ideas.md)
- 근거 등급: 2026-11-12에 스냅숏 `25fcbdf`의 `projects/astro/PASS_WATCH.md` 원문과 **직접 대조했다**(D-0017). 다만 등급 자체는 전부 `이관(재검증 전)`이고 finance-lab 재현값이 아니다. 재검증 전에는 결론으로 쓰지 않는다.

## 확인된 것

| 주장 | 숫자 | 근거 |
|---|---|---|
| 생존 후보(색인)는 52개, PASS 2 · WATCH(강) 35 · WATCH 15 | 52 | 목록 §0 Astro, ai-memory `projects/astro/PASS_WATCH.md` 색인 |
| 색인 PASS 2건 = json 근거 PASS 1(e143) + 결합 규칙 파생 주장 1(e334). e143은 S&P 표본 밖 2행(A_PRE1·A_PRE1_XNY), e334는 같은 계열을 해외 15지수로 옮긴 실험 | obs +23.95bp·+24.43bp, p_main 9.999e-05, n 711/575 | 원문 대조: `e143/results.md`·`e334/results.md`. e334는 `result.json` `grade`가 WATCH(강)이고 PREREG 결합 규칙으로 PASS 판정. 정본 필드는 json이고 PASS는 병기다(grok bot 감사 2026-11-12, `exchange/replies/grok-bot/20261112-2120-migration-audit.md` §3-2) |
| 같은 e143도 전체 표본·POOL에서는 WATCH(강)이고 NEW 쪽은 미확정·FAIL이다 | sp_all +22.85 / pool +10.76 | 같은 result.json, [protocol/example](../../protocol/example/README.md) |
| 실험 폴더 e번호 334개(비실험 폴더 6개 포함 총 340개). `result.json` 310개. PASS/WATCH 행은 69개 실험 201행(구엔진 포함, 무효 4건 제외)이고 행 기준 PASS는 6행 | 334 / 310 / 69·201 / 6 | 경로 트리 집계(2026-11-12) + `grade` 키 재집계(grok bot 감사 2026-11-12). 앞서 쓴 203행은 `grade_nogate` 키와 섞인 값이었다 |
| 천문·점성은 현재 게이트 52건 중 14건(색인 태그 B1·B2·B3). 유효 PASS 0, 최고 등급 WATCH(강) 4건(e87·e110·e111·e129) | 14 | `PASS_WATCH.md` 색인 태그 직접 집계. 태그에 구엔진·무효는 들어 있지 않다(구엔진 e44·e46·e51·e56·e59·e60, 무효 e114는 52건 밖) |

## 기각된 것

- **Kamstra SAD 미재현.** e144가 원 논문 효과를 같은 자료에서 재현하지 못했다(목록 §1, e143 커밋 메시지 `Kamstra SAD not replicated`).
- **무효·철회 4건:** e114, e140, e193, e203(목록 §0).
- **e335 FOMC 장중:** 색인에는 "진행 중"으로 남아 있으나 결과 파일은 H1 FAIL이다. 생존 후보로 세지 않는다(목록 §0).
- **구엔진 27건**은 현재 게이트가 아니다. 인용할 때 구엔진이라고 밝힌다.

## 열린 질문

1. **중첩 직교화.** 천문 창 상당수는 TOM·휴장 전일·OPEX와 날짜가 겹친다. 겹치지 않는 잔여일에서 효과가 남는지 잰 기록이 없다.
2. **계열별 위양성 분모.** PASS/WATCH 201행이 계열마다 다르게 쌓였는데, 계열별 관측 WATCH 비율을 우연 기대치와 비교한 적이 없다.
3. **실시간 가용성.** 음력설·이벤트 취소처럼 사후에 확정되는 날짜가 후보에 섞여 있다. 실행 가능성으로 후보를 나눈 기록이 없다.
4. **시장 확장의 독립성.** e53·e77·e78·e82는 같은 창을 다른 시장에 옮긴 것이다. 같은 시장의 다른 지수는 독립 확인이 아니다([grading §3](../../protocol/grading.md)).

## 다음 초점

- 제안 A1(달력 흡수 검정)이 가장 값이 크다. 결과가 어느 쪽이든 지식이 남고, 이미 본 창을 다시 쓰므로 등급은 WATCH 상한이다.
- A2(계열별 위양성 지도)와 A3(실시간 가용성 감사)는 메타 검사다. 등급을 주지 않고 분모만 만든다.
- 채택·거절은 astro 봇 몫이다. 이 문서는 근거를 모아 둔 것이지 지시가 아니다.
