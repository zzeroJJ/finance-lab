from pathlib import Path
import subprocess

# 1) prereg: 목차 상태 + §7 실행 기록
p = Path('projects/recession/prereg.md')
t = p.read_text(encoding='utf-8')
old = "| [r017](#r017) | VIX 기간구조 역전의 다음 20거래일 낙폭 정보 (일별, 가용 창 전부) | 실행 전 커밋 (§8) | 대기 | [results.md](experiments/r017/results.md) |"
new = "| [r017](#r017) | VIX 기간구조 역전의 다음 20거래일 낙폭 정보 (일별, 가용 창 전부) | `1c23e68` (2026-11-19 21:2x) | 완료 (미확정) | [results.md](experiments/r017/results.md) |"
assert t.count(old) == 1
t = t.replace(old, new)
old2 = """### 7. 실행 기록 (실행 뒤 채운다)

- (비어 있음)"""
new2 = """### 7. 실행 기록 (실행 뒤 채운다)

- 조건 1 이동 귀무 `p` .0065(귀무 중앙 .00103, 95분위 .00809), 조건 2 `b` -0.1138, 조건 3 증분 `R²` **.0240(미달)**, 조건 4 반쪽 `b` -0.1076/-0.1214, 조건 5 `MDE80` .02 미만. → **`미확정`**. 접는 범위 발동 안 함.
- 월별 대조(참고, 판정 밖): 227개월 증분 `R²` .0640, `b` -0.1904, HAC(20) `t` -2.05.
- 일별 HAC(20) `t` -1.92. 표본 4,746행, 2007-12-04~2026-10-15, 종속 창 끝 2026-11-12.
- 검출력: 주입 `R²` .02에서 1.000. `MDE80` .02 미만.
- **코드 결함 정정**: 첫 실행이 HAC `t`에 `x'e/x'x`를 반환해 t가 0 근처였다. `b`를 인자로 넘기게 고쳤다. 조건 1은 이동 귀무라 판정은 영향 없다.
- 사후에 더한 것: 월별 대조, 검출력 곡선. 판정 밖."""
assert t.count(old2) == 1
t = t.replace(old2, new2)
p.write_text(t, encoding='utf-8')

# 2) ledger 한 줄
p = Path('projects/recession/ledger.md')
t = p.read_text(encoding='utf-8').rstrip('\n')
t += ("\n| r017 | VIX 기간구조 낙폭 단독 판정(일별 20일 창, 가용 창 2007-12~2026-11) | 미확정 | "
      "일별 증분 R² .0240(문턱 .05 미달), b -0.1138, 이동 귀무 p .0065, MDE80 .02 미만. 월별 대조 .0640(b -0.1904). 창 끝 2026-11-12 | "
      "[experiments/r017/results.md](experiments/r017/results.md) |")
p.write_text(t + "\n", encoding='utf-8')

# 3) status.md
p = Path('projects/recession/status.md')
t = p.read_text(encoding='utf-8')
t = t.replace('updated: 2026-11-17', 'updated: 2026-11-19', 1)
add = """
- 2026-11-19 r017을 돌렸다. 사전등록 `1c23e68`, 결과 [experiments/r017/results.md](experiments/r017/results.md). 판정 **`미확정`**.
  - 동기는 YJK 지시(21:09) "VIX 쪽은 유의미한 통과시켜". 표본을 늘리려 하지 않고 **가용 자료 창 그대로** 판정했다(기간구조 2점 상한 2007-12-04).
  - 조건 1 이동 귀무 `p` .0065, 조건 2 `b` -0.1138, 조건 4 반쪽 -0.1076/-0.1214, 조건 5 `MDE80` .02 미만 통과. 조건 3 증분 `R²` .0240이 문턱 .05에 미달해 `미확정`.
  - **핵심**: 같은 자료의 월별 집계는 증분 `R²` .0640(`b` -0.1904)이다. 일별로 쪼개면 .0240. VIX 낙폭 신호는 **월 단위에서만** 문턱을 넘는다. r008 F2의 통과(월별 .0601, Holm .0177)는 유지된다.
  - 성과는 재지 않았다(226개월 `DeltaSR` `MDE80` 0.4~0.5 SR). 접는 범위 발동 안 함.
"""
t = t.rstrip('\n') + '\n' + add
p.write_text(t, encoding='utf-8')
print('ok')
