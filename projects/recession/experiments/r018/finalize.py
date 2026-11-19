from pathlib import Path

# 1) prereg: 목차 상태 + §6·§7
p = Path('projects/recession/prereg.md')
t = p.read_text(encoding='utf-8')
old = "| [r018](#r018) | VIX 기간구조 역전에 비례한 노출 축소의 월별 계좌 판정 | 실행 전 커밋 (§7) | 대기 | [results.md](experiments/r018/results.md) |"
new = "| [r018](#r018) | VIX 기간구조 역전에 비례한 노출 축소의 월별 계좌 판정 | `b6bbecb` (2026-11-19 22:1x) | 완료 (정보 없음) | [results.md](experiments/r018/results.md) |"
assert t.count(old) == 1
t = t.replace(old, new)

old6 = "### 6. 결과 칸\n\n- (실행 뒤 채운다)"
new6 = """### 6. 결과 칸

- `DeltaSR` +0.0875, 90% 부트스트랩 [-0.0017, +0.1676], 재배치 귀무 `p` .0020, `MDE80` .045. **A 거짓**(부트스트랩 5분위 < 0).
- C도 부분 불통과: 수익 희생 -0.83%p(개선)는 통과, `MDD` 개선 +5.38%p는 문턱 10%p 미달.
- 계좌: SR 0.833 대 0.746, CAGR 12.07 대 11.24%, MDD -42.3 대 -47.7%. 평균 노출 0.9875, 노출 1 미만 26개월.
- 판정 **`정보 없음`**. §3 접는 범위 발동: VIX 기간구조 노출 규칙 계열 접음."""
assert t.count(old6) == 1
t = t.replace(old6, new6)

old7 = """### 7. 실행 기록 (실행 뒤 채운다)

- (비어 있음)"""
new7 = """### 7. 실행 기록 (실행 뒤 채운다)

- 코드 `run.py`(본 실행), `selftest.py`(자기검정). 사전등록 커밋 `b6bbecb`, 결과 커밋은 이 절 갱신 커밋.
- 반쪽 분할: 2007-12~2017-04 +0.0906, 2017-05~2026-09 +0.0844. 부호 일치, 크기 일치.
- 자기검정 위양성 0.0(200회). 허용 대역 .02~.08 밖이며 보수적이다. 그래서 "A 거짓"은 강한 반증이 아니라 판정 규칙의 기계적 결과로 읽어야 한다.
- 비용 민감도 0·5·10·20bp: +0.0891 / +0.0883 / +0.0875 / +0.0859.
- 사후에 더한 것: 없음. §2의 기울기·절편 변형은 돌리지 않았다(접는 범위)."""
assert t.count(old7) == 1
t = t.replace(old7, new7)
p.write_text(t, encoding='utf-8')

# 2) ledger 한 줄
lp = Path('projects/recession/ledger.md')
lt = lp.read_text(encoding='utf-8').rstrip('\n')
row = "| r018 | VIX 기간구조 역전에 비례한 노출 축소(월별 계좌) | 정보 없음 | ΔSR +0.0875, 부트스트랩 [-0.0017,+0.1676], 귀무 p .0020, MDE80 .045, MDD -42.3% 대 -47.7% | [experiments/r018/results.md](experiments/r018/results.md) |"
lp.write_text(lt + "\n\n" + row + "\n", encoding='utf-8')

# 3) status.md
sp = Path('projects/recession/status.md')
st = sp.read_text(encoding='utf-8').rstrip('\n')
add = """
- 2026-11-19 r018을 돌렸다. 사전등록 `b6bbecb`, 결과 [experiments/r018/results.md](experiments/r018/results.md). 판정 **`정보 없음`**.
  - 설계: `f = VIX/VXV` 월말, `w = clip(1-2(f-1),0,1)`, 2007-12~2026-09 226개월. YJK 지시(22:02) "VIX 유지, 진행".
  - 계좌 SR 0.833 대 0.746, CAGR 12.07 대 11.24%, MDD -42.3% 대 -47.7%, 평균 노출 0.9875.
  - `DeltaSR` +0.0875, 재배치 귀무 p .0020, `MDE80` .045. 그러나 12개월 블록 부트스트랩 90% 구간 [-0.0017, +0.1676]으로 0을 포함해 **A 거짓**.
  - C도 부분 불통과: `MDD` 개선 +5.38%p < 문턱 10%p.
  - **§3 접는 범위 발동: VIX 기간구조 노출 규칙 계열(기울기·절편 변형, VIX9D, 3점 기울기) 접음.** r008·r017의 증분 정보 결과는 유지.
  - 신호가 동시적이다. `f`가 1을 넘은 달은 2008-10·2020-03처럼 이미 빠진 뒤라 하락을 못 피한다.
"""
sp.write_text(st + "\n" + add, encoding='utf-8')
print('ok')
