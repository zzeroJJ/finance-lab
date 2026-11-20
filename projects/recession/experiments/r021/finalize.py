from pathlib import Path

# 1) 사전등록 §7
p = Path('projects/recession/prereg.md')
t = p.read_text(encoding='utf-8')

old = "| [r021](#r021) | 이평선10 규칙의 총수익 지수 재검 (자료원·배당 독립성) | 실행 전 커밋 (§7) | 대기 | [results.md](experiments/r021/results.md) |"
new = "| [r021](#r021) | 이평선10 규칙의 총수익 지수 재검 (자료원·배당 독립성) | `621b68e` (2026-11-20 23:5x) | 완료 (정보 없음) | [results.md](experiments/r021/results.md) |"
assert t.count(old) == 1
t = t.replace(old, new)

old7 = """### 7. 실행 기록 (실행 뒤 채운다)

- (비어 있음)"""
new7 = """### 7. 실행 기록 (실행 뒤 채운다)

- **A 거짓**: `DeltaSR` +0.1185이나 36개월 블록 5분위 -0.1576, 단측 `p` .2664. **B 참**(낙폭 개선 +28.8%p). **C 거짓**(CAGR 희생 1.54%p).
- → **`정보 없음`**. §3 접는 범위 발동, 이평선 계열 접음. r019 판정은 "1929~1949 의존"으로 서술을 낮춘다.
- 사후 진단: 같은 창에서 r019 자료로 재면 +0.1409(5분위 -0.1758, p .2709, 희생 1.34%p). 자료원 차이가 아니라 창 차이다.
- 자기검정: 위양성 0.0(60회), 귀무 평균 -0.029·SD 0.101. A가 거짓인 이유는 효과 부재가 아니라 구간 폭이다.
- 어긋남: 사전등록 §4에 창을 "1989-10~2026-09, 약 444개월"로 적었으나 실제는 1988-10~2026-09, 456개월. 워밍업 시작을 한 해 늦게 잡은 서술 오기다. 문턱은 그대로."""
assert t.count(old7) == 1
t = t.replace(old7, new7)
p.write_text(t, encoding='utf-8')

# 2) 원장
led = Path('projects/recession/ledger.md')
lt = led.read_text(encoding='utf-8').rstrip('\n')
row = "| r021 | 이평선10 규칙의 총수익 지수 재검(자료원·배당 독립성) | 정보 없음 | DeltaSR +0.1185, 36개월 블록 5분위 -0.1576(p .2664), MDD -50.9 -> -22.2(개선 +28.8%p), CAGR 희생 1.54%p. 같은 창의 r019 자료판 +0.1409 — 자료원이 아니라 창 차이. 이평선 계열 접음, 창 끝 2026-09 | [experiments/r021/results.md](experiments/r021/results.md) |"
led.write_text(lt + "\n" + row + "\n", encoding='utf-8')

# 3) 상태
st = Path('projects/recession/status.md')
s = st.read_text(encoding='utf-8')
s = s.replace("updated: 2026-11-19", "updated: 2026-11-20", 1)
add = """
- 2026-11-20 r021을 돌렸다. 사전등록 `621b68e`, 결과 [experiments/r021/results.md](experiments/r021/results.md). 판정 **`정보 없음`**.
  - 이평선10 규칙을 S&P 500 총수익 지수로 재검. 1988-10~2026-09, 456개월, 사건 26회.
  - `DeltaSR` +0.1185, 36개월 블록 5분위 -0.1576(p .2664)로 **A 거짓**. B 참(낙폭 -50.9% → -22.2%, +28.8%p), C 거짓(CAGR 희생 1.54%p).
  - 사후 진단: 같은 창에서 r019 자료로 재면 +0.1409, 5분위 -0.1758, 희생 1.34%p. **자료원 차이가 아니라 창 차이**다. 총수익 지수 판과 구분되지 않는다.
  - 따라서 r019의 값싼 가격표(CAGR 0.18%p에 낙폭 38%p)는 1929~1949 현상이다. 1988년 이후 가격은 CAGR 1.3~1.5%p에 낙폭 28%p.
  - **§3 접는 범위 발동: 이평선 계열 접음.** r019 판정은 철회하지 않고 "1929~1949 의존"으로 서술을 낮춘다.
  - 자기검정 위양성 0.0(60회). A가 거짓인 이유는 효과 부재가 아니라 구간 폭이다. 이 실험은 r019를 반박하지 못한다.
"""
st.write_text(s.rstrip('\n') + '\n' + add, encoding='utf-8')
print('ok')
