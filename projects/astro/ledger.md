---
status: active
owner_bot: Rakazo
updated: 2026-11-11
---
# 실험 원장

한 실험당 한 줄. 판정은 results.md 문구를 그대로 옮긴다. 새 행은 표 끝에만 이어 붙인다(append-only). 기존 줄을 고치거나 지우지 않는다.

| id | 주제 | 판정 | 핵심 숫자 | 결과 |
|---|---|---|---|---|
| 이관 20261112 | ai-memory 이관 — astro 후보 | 이관(재검증 전) | 후보 52건 = PASS 2 + WATCH(강) 35 + WATCH 15, 기준 25fcbdf | [목록](pass-watch.md) |
| 20261112 재적용 | e334·e98 정본 판정 | e334 WATCH(강)(PASS 철회), e98 FAIL(후보 제외) | PH_INTL +11.361 p .0001이나 INTL 15지수 중 12개가 e143 POOL과 같은 파일, SANTA_INTL_H2 MDE 14.147 > δ* 14.12, e98 주 표본 S&P FAIL 2 | [감사 노트](notes/2026-11-12-e334-e98-reapply.md) |
| 20261114 재실행 | e334 교차자산(신빈티지) | WATCH(강) 2 · 보조 WATCH(강) 1 · FAIL 1 · 미확정 65, PASS 0 | 69행 등급 변화 0, 수치 이동 11행(BTC +5일·ETF +480일·DGS10 +4일), PH_INTL +11.36bp p .0001 Holm .0005, SANTA_INTL +21.97bp p .0001 Holm .0005, PH_GOLD p .1028, SANTA_GOLD Holm .0548 | [결과](../experiments/e334_cross_asset_rev1/results.md) |
| 20261114 감사 | e336 달력·천문 마스크 공간 전수 감사 | WATCH 2(요일) · 천문 0건 · PASS 0 | 마스크 488(검정 가능 471, 구조적 0일 17), p_global .0020·최대 |t| 6.00, Holm 통과 DOW-M −11.86bp(.049)·WOM-1 +8.19(.049), 천문 Holm 최소 1.000(DECAN-27 +15.56 p .0021), 승자 DOW-M DEV −20.38 → HOLD +1.03 p .727 부호 역전, LODO 1990s +7.1 | [결과](../experiments/e336_calendar_astro_space_audit/results.md) |
| 20261116 재현 | e143 Ariel 휴장 전일(같은 바이트 재현) | PASS(재현) · SP_ALL·POOL WATCH(강) · NEW8 참고 미확정/FAIL | 여섯 행이 원본과 비트 동일(SP_OOS A_PRE1 +23.952bp p .0001 Holm .0002 MDE 14.43, POOL +10.757 MDE 5.66), 자기검정 4항목 일치(9.48일, 위양성 2/40), NEW8 +4.710은 merv 절단으로 참고만, HOLD 비용 후 −44bp/년 | [결과](experiments/e143_ariel_preholiday_rev1/results.md) |
| 20261116 재현 | e337 일 단위 후보 50건 재현·재적용 | 재현 21 · 불일치 1(e80) · 자료 없음 28 · 후보 유지 16 · 전부 강등 5 · 목록 오기 3 | 검정 행 571개 중 유지 41·강등 23(전부 MDE 게이트, 엔진 변경 0), 최대 상대차 0.0, e80은 스피어먼 서술값만 0.1477→0.1570(scipy 판본), e61·e66·e68·e69·e255 전부 강등, e248·e255·e265 목록 WATCH(강)→원 기록 FAIL, 자료 없음 28 = 폴더 자료 13 + /tmp 11 + /workspace 4 | [결과](experiments/e337_daily_repro_b1/results.md) |
| 20261116 정정 | e337 행의 e80 원인 문구 | 등급 변화 없음 | 앞 e337 행의 'e80은 스피어먼 서술값만 0.1477→0.1570(scipy 판본)'이 틀렸다. 피어슨은 1e-17까지 같고, `pf` 363키 중 고유값이 123개·동점 33묶음 273키이며 4개 인접 부동소수점에 77키가 걸쳐 있다. 순위 규칙 6종(평균 .15701~6Σd² .16405) 어느 것도 원 값 0.14768을 내지 못하고, 1e-13 잡음 200회에서 0.1316~0.1763으로 퍼진다. 원인은 lstsq·행렬곱 마지막 비트가 만든 순위 뒤집힘이며 scipy 판본 고정으로는 안 닫힌다. e338에서 pf 12자리 반올림 순위 규칙을 사전등록에 먼저 적는다 | [진단](notes/2026-11-16-e80-profile-tie-diagnosis.md) |
