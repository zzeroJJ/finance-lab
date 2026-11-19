from pathlib import Path

p = Path('projects/recession/prereg.md')
t = p.read_text(encoding='utf-8')

old = "| [r019](#r019) | 지표 위계 확정과 10년 블록 부트스트랩 재판정 (이평선 규칙) | 실행 전 커밋 (§7) | 대기 | [results.md](experiments/r019/results.md) |"
new = "| [r019](#r019) | 지표 위계 확정과 10년 블록 부트스트랩 재판정 (이평선 규칙) | `1af0369` (2026-11-19 22:2x) | 완료 (정보 있음, 낙폭을 사는 규칙) | [results.md](experiments/r019/results.md) |"
assert t.count(old) == 1
t = t.replace(old, new)

old6 = "### 6. 결과 칸\n\n- (실행 뒤 채운다)"
new6 = """### 6. 결과 칸

- **A 참**: `DeltaSR` +0.2445, 120개월 블록 5분위 +0.064, 95% 구간 [+0.029, +0.384], 단측 `p` .0110.
- **B 참**: 최대낙폭 -83.7% → -45.6%, 개선 +38.0%p.
- **C 참**: CAGR 10.12% → 9.94%, 희생 +0.18%p.
- → **`정보 있음`** (등급 서술: 낙폭을 사는 규칙). 낙폭 1%p당 CAGR 0.005%p.
- 대조: 60개월 블록 5분위 +0.056, 12개월 블록(r016) +0.054. 블록을 늘려도 하한이 0을 넘는다."""
assert t.count(old6) == 1
t = t.replace(old6, new6)

old7 = """### 7. 실행 기록 (실행 뒤 채운다)

- (비어 있음)"""
new7 = """### 7. 실행 기록 (실행 뒤 채운다)

- 판정 **`정보 있음`**. 접는 범위 발동 안 함(이평선 청산 계열 유지).
- 자기검정: 조건 A 전체 위양성 .025(80회 중 2회), 재배치 `DeltaSR` 평균 -0.006·SD 0.0747. 허용 .01~.08 통과.
- **정정**: 초판 코드가 `d_mdd` 를 부호 있는 값으로 계산해 -38.0을 냈다(`MDD` 가 -45.6처럼 부호를 달고 저장된다). 사전등록 문구의 뜻에 맞게 `|MDD(B0)| - |MDD(규칙)|` 로 고쳐 +38.0. 문턱 20%p 는 그대로다. 초판 실행에서도 A·C 는 통과였고 B 만 부호 때문에 거짓이었다.
- 이 실험으로 지표 위계가 확정됐다: 계좌 샤프 정본, 노출 대조 서술. 이후 recession 실험에 적용한다.
- 사후에 더한 것: 블록 길이 대조(60·12개월), 조건 A 전체 위양성. 판정 밖."""
assert t.count(old7) == 1
t = t.replace(old7, new7)

p.write_text(t, encoding='utf-8')

# ledger 한 줄 (append-only)
led = Path('projects/recession/ledger.md')
lt = led.read_text(encoding='utf-8').rstrip('\n')
row = "| r019 | 지표 위계 확정과 10년 블록 부트스트랩 재판정 (이평선 규칙) | 정보 있음 | DeltaSR +0.2445, 120개월 블록 5분위 +0.064(구간 [+0.029, +0.384], p .0110), MDD -83.7 -> -45.6(개선 +38.0%p), CAGR 희생 0.18%p, 위양성 .025. 창 끝 2026-09 | [experiments/r019/results.md](experiments/r019/results.md) |"
led.write_text(lt + "\n" + row + "\n", encoding='utf-8')
print('ok')
