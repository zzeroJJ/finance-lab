---
project: astro
owner: Finance-lab-Manager
updated: 2026-11-12
---
# astro — 지식 요약

> 요약: 마이너 트레이딩(휴장 전일·천문·달력) 계열은 시행 수가 가장 많은데, 생존 후보 52개 중 이관 시점 PASS는 2개다.
> PASS 2개는 모두 같은 실험 e143(휴장 전일, Ariel)의 표본 밖 행이다. 천문 계열 15종은 WATCH(상한)에 머문다.
> 남은 구멍은 "이 계열이 달력 군집과 겹치는 부분을 빼고도 남는가"다. 이걸 직접 잰 실험이 없다.

- 근거 기준: `exchange/requests/grok-bot/20261111-2220-migration-list.md`(ai-memory 스냅숏 `25fcbdf`), [ideas/astro](../../ideas/astro/2026-11-11-ideas.md)
- 주의: 아래 숫자는 **이관 전 스냅숏 인용**이다. 2026-11-12에 후보 52건이 `projects/astro/pass-watch.md`로 이관됐지만 전부 `이관(재검증 전)`이라 finance-lab 재현값이 아니다. 재검증 전에는 결론으로 쓰지 않는다.

## 확인된 것

| 주장 | 숫자 | 근거 |
|---|---|---|
| 생존 후보(색인)는 52개, PASS 2 · WATCH(강) 35 · WATCH 15 | 52 | 목록 §0 Astro, ai-memory `projects/astro/PASS_WATCH.md` 색인 |
| PASS 2행은 모두 e143의 표본 밖(sp_oos) 행이다 | obs +23.95bp, +24.43bp, p_main 9.999e-05, n 711/575 | 목록 §5, `projects/astro/experiments/e143_ariel_preholiday/result.json` |
| 같은 e143도 전체 표본·POOL에서는 WATCH(강)이고 NEW 쪽은 미확정·FAIL이다 | sp_all +22.85 / pool +10.76 | 같은 result.json, [protocol/example](../../protocol/example/README.md) |
| 실험 폴더 334개, `result.json` 있는 것 310개. PASS/WATCH 행은 69개 실험 203행 | 334 / 310 / 203 | 목록 §0 |
| 천문·점성 계열은 종류가 15개(e44~e134)인데 PASS가 없다 | — | 목록 §5, [ideas/astro](../../ideas/astro/2026-11-11-ideas.md) §1 |

## 기각된 것

- **Kamstra SAD 미재현.** e144가 원 논문 효과를 같은 자료에서 재현하지 못했다(목록 §1, e143 커밋 메시지 `Kamstra SAD not replicated`).
- **무효·철회 4건:** e114, e140, e193, e203(목록 §0).
- **e335 FOMC 장중:** 색인에는 "진행 중"으로 남아 있으나 결과 파일은 H1 FAIL이다. 생존 후보로 세지 않는다(목록 §0).
- **구엔진 27건**은 현재 게이트가 아니다. 인용할 때 구엔진이라고 밝힌다.

## 열린 질문

1. **중첩 직교화.** 천문 창 상당수는 TOM·휴장 전일·OPEX와 날짜가 겹친다. 겹치지 않는 잔여일에서 효과가 남는지 잰 기록이 없다.
2. **계열별 위양성 분모.** 203행이 계열마다 다르게 쌓였는데, 계열별 관측 WATCH 비율을 우연 기대치와 비교한 적이 없다.
3. **실시간 가용성.** 음력설·이벤트 취소처럼 사후에 확정되는 날짜가 후보에 섞여 있다. 실행 가능성으로 후보를 나눈 기록이 없다.
4. **시장 확장의 독립성.** e53·e77·e78·e82는 같은 창을 다른 시장에 옮긴 것이다. 같은 시장의 다른 지수는 독립 확인이 아니다([grading §3](../../protocol/grading.md)).

## 다음 초점

- 제안 A1(달력 흡수 검정)이 가장 값이 크다. 결과가 어느 쪽이든 지식이 남고, 이미 본 창을 다시 쓰므로 등급은 WATCH 상한이다.
- A2(계열별 위양성 지도)와 A3(실시간 가용성 감사)는 메타 검사다. 등급을 주지 않고 분모만 만든다.
- 채택·거절은 astro 봇 몫이다. 이 문서는 근거를 모아 둔 것이지 지시가 아니다.
