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
| q003 | C0 유니버스 재구성 — 폭 패널 3종(P33·P2·P4)과 B1 오버레이 근사 | 유니버스 의존 | M1 자카드 0.294/0.420/0.553, ±1개월 일치 69.2/82.1%, 일별 상관 0.9115, M3 CAGR 3.58/2.10/2.50%·Sharpe 0.784/0.644/0.722, M4 결측 7개월, M5 은 Sharpe -0.030 | [결과](experiments/q003_c0_universe_rebuild/results.md) |
| q004 | 폭 패널 선택 근거 — 분해능 맞춤 발동 규칙(S2)과 96년 표본, 패널 6종 | 유니버스 의존 유지 | S2 15쌍 최소 자카드 0.167(중앙 0.323), S1 재현 0.294/0.420/0.553, 발동률 P4 10.5% vs P49 5.6%, 에피소드 일치 P33|P2 0.04, P49 96년 4시대 초과수익 중앙 +16~+20%, M3 P33 Sharpe 0.976 vs P11 0.470 | [결과](experiments/q004_breadth_panel_selection/results.md) |
| q007 | R0468 9D CUT50 재검증 — 3x3 성장·물가 시계(빈티지 as-of)가 C0를 개선하는가 | 재현 | C0 12.51/−27.89/0.799 대 CUT50 13.10/−23.48/0.891, ΔCAGR +0.59%p(원 +0.73), ΔMDD 개선 4.41%p, 11/11 오프셋 승, 반쪽 +0.11/+1.13%p, 20bp에서 ΔCAGR −0.03%p, 발동 17.2%·26에피소드 | [결과](experiments/q007_r0468_clock_revalidation/results.md) |
