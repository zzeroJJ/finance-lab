---
status: active
owner_bot: Rakazo
updated: 2026-11-11
---
# 실험 원장

한 실험당 한 줄. 판정은 results.md 문구를 그대로 옮긴다. 새 행은 표 끝에만 이어 붙인다(append-only). 기존 줄을 고치거나 지우지 않는다.

| id | 주제 | 판정 | 핵심 숫자 | 결과 |
|---|---|---|---|---|
| 이관 20261112 | ai-memory 이관 — quant 후보 | 이관(재검증 전) | 실전 PASS 1(C0) + WATCH 10절, 철회 1(R0567), 기준 25fcbdf | [목록](pass-watch.md) |
| q001 | C0 국면 신호 시점 감사 (R0187·R0320 입력 가용성·빈티지) | 조건부 통과 | 0001_quant 7269013, A1·A3·A4 통과 A2 조건부, 하드 누수 0건, French B1 대조 상관 0.959·에피소드 16/19 | [결과](experiments/q001_c0_timing_audit/results.md) |
| q002 | C0 입력 민감도 다섯 측정 (ALFRED as-of, CAPE 지연, FID 유니버스, 2025-10 추정치, 10년물 분배) | 영향 있음 | M1 1/429개월(0.23%), M2 6/10/14개월 균형, M3 상한 -33 하한 +10개월, M4 2025-11, M5 Sharpe -0.166 | [결과](experiments/q002_c0_input_sensitivity/results.md) |
