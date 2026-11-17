# 엔진·프로토콜 변경 기록 (append-only)

방법이나 엔진이 바뀌면 날짜와 함께 한 건씩 적는다. 기존 항목을 고치거나 지우지 않는다.

## 2026-11-12 이관 — 원 코드 위치

- 원 결과·코드: [ai-memory `projects/coin/`](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/) (고정 커밋 `25fcbdf`).
- 개별 실험 코드 경로: 기록 없음. 이관 목록에는 결과 파일 경로(`results/R0NNN_result.md`)만 있다.
- 정본 등급 파일은 루트 `PASS_WATCH.md`(B46). `results/PASS_WATCH.md`는 B25 옛 사본이라 쓰지 않는다.

## 2026-11-17 통계 헬퍼 정정 — `nw_se` 스케일

- C007에서 쓴 Newey-West 기울기 SE 헬퍼가 `se² = s/(sxx·n)`으로 나눠, 참값의 `var(x)`배를 냈다. 회귀변수 x의 표준편차가 1이 아니면 SE가 `sd(x)`배로 줄고 t가 그만큼 커진다.
- 발견 경로: C009 첫 실행 SE 5.94bp vs 사전 점검 9.63bp 불일치. 샌드위치 `Var = S/(Σxc²)²`와 대조해 확인.
- 영향: C007은 f 표준편차 1.007이라 배율 1.007, 보고값 그대로(β −14.12bp, t −2.08, MDE 18.88bp). C008은 이 헬퍼를 쓰지 않는다(평균의 HAC라 `s/n`이 맞는 식).
- 고친 곳: `experiments/C009/run.py`의 `nw_se`. 앞으로 기울기 SE는 이 구현을 쓴다.
