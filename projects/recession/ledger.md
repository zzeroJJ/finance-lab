---
status: active
owner_bot: Rakazo
updated: 2026-11-11
---
# 실험 원장

한 실험당 한 줄. 판정은 results.md 문구를 그대로 옮긴다. 새 행은 표 끝에만 이어 붙인다(append-only). 기존 줄을 고치거나 지우지 않는다.

| id | 주제 | 판정 | 핵심 숫자 | 결과 |
|---|---|---|---|---|
| r001(가칭) | 역전 이후 12개월 시장 총수익 (68건, 군집 16) | FAIL | -4.95%p, p_main .127, MDE 10.37 ≤ δ* 11 | [results.md](results.md) |
| r002 | 고점 대비 하락률 청산 규칙(-10% 청산/-5% 재진입) | 미확정 | Δ -0.74%p, p_a1 .1055, MDE 3.13 > δ* 1.5, MDD -39.0% vs 벤치마크 -84.1% | [experiments/r002/results.md](experiments/r002/results.md) |

| r003 | 매도 다리 식별(재진입 12개월 고정, 청산 트리거만 변수) | 정보 없음 | X=10 Δ -3.25%p(귀무 평균 -2.73), p_a1 .682, Holm 1.00, X=15·20도 .716·.805. MDE 2.96 > δ* 1.5, 자기검정 위양성 .08·오라클 .000853 | [experiments/r003/results.md](experiments/r003/results.md) |

| r004 | 거시·신용·변동성 7개 신호의 매도 다리 (재진입 12개월 고정) | 정보 없음(자기검정 실패) | Δ -3.46~+0.12%p, Holm 최소 .1465(icsa), NBER 고점+12개월 오라클 p_a1 .1603 | [experiments/r004/results.md](experiments/r004/results.md) |
| r005 | 신호 f 연속값 vs 이후 12개월 수익·변동성·낙폭 (3×7) | 정보 없음 | 최대 R² .162(baa_lvl 낙폭), Holm 최소 .1469, 검출력 .555 | [experiments/r005/results.md](experiments/r005/results.md) |
| r006 | [사후 설계] 7개 신호 평균 표준화 β 결합 S | 정보 없음 | S vol +1.08(p .1196), 낙폭 -0.99(p .1018), 수익 +0.09, Holm .3053, 검출력 .945 | [experiments/r006/results.md](experiments/r006/results.md) |
| r007 | 실현변동성 타깃: 기계적 몫과 타이밍 몫 분리 (W=12) | 정보 있음 (서술, 1930년대 의존) | ΔSR +0.203 중 기계적 +0.082, 타이밍 +0.122(p .012), ΔMDD +40.6%p, ΔCAGR +1.41%p. 1950년 이후 타이밍 +0.021(p .343). 원형 이동 귀무 위양성 .783로 폐기, 모형 귀무로 교체 | [experiments/r007/results.md](experiments/r007/results.md) |
| r008 | VIX 기간구조 역전의 증분 정보 (VIX/VIX3M) | 미확정 | F1 변동성 증분 R² .0221(b +1.458, Holm p .0177)로 사전 문턱 .05 미달, F2 최저점 증분 R² .0601(b -0.199, Holm p .0177)은 다섯 조건 통과. 자기검정 위양성 .03~.04, MDE80 약 .025, 표본 226개월(2007-12~2026-09). 3점 기울기는 증분 .004로 아무것도 더하지 않음 | [experiments/r008/results.md](experiments/r008/results.md) |
| r009 | 실시간 빈티지 SAHM과 NFCI 신용지수의 이후 12개월 변동성·낙폭 증분 정보 | 정보 없음 | sahm_rt 방향 반대(증분 R² .005/.006), nfci vol .0390(b +1.81, HAC t 2.45, p .1689), mdd .0143(b -1.93), Holm 최소 .6756, 검출력 .65~.93, 표본 끝 2026-09 | [experiments/r009/results.md](experiments/r009/results.md) |
| r010 | 10개월 이동평균 이탈 청산 규칙의 12개국 패널 검증 | 정보 있음 (위험 조정 개선 없음) | pooled Δ +1.619%p/년(해외 11개국, 창 끝 2026-09), p 0.0019(하한 1/538), MDE80 0.418, 반쪽 +2.170/+1.028, 미국 +1.031. 국가별 12개국 전부 플러스(+0.33~+4.32). 샤프 0.381 대 0.389(미국 0.532 대 0.661)로 개선 없음, 변동성 1.5배, 최대낙폭 대개 더 깊음. 자기검정 위양성 0.03·검출력 1.00, 1990+ pooled +1.212 | [experiments/r010/results.md](experiments/r010/results.md) |


r001 기록은 2026-11-12에 실험 ID를 받아 `experiments/r001/`로 옮겼다. 위 표의 [results.md](results.md)는 이동 전 경로이고 새 경로는 [experiments/r001/results.md](experiments/r001/results.md)다. 판정·수치는 그대로다.
