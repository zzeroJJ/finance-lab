from pathlib import Path

# 1) 사전등록: 목차 행과 §7
p = Path('projects/recession/prereg.md')
t = p.read_text(encoding='utf-8')

old = "| [r026](#r026) | 이평선10 규칙 대 정적 노출 대조 (기계적 몫 검사) | 실행 전 커밋 (§7) | 대기 | [results.md](experiments/r026/results.md) |"
new = "| [r026](#r026) | 이평선10 규칙 대 정적 노출 대조 (기계적 몫 검사) | `b7c0f35` (2026-11-23 00:5x) | 완료 (정보 없음) | [results.md](experiments/r026/results.md) |"
assert t.count(old) == 1
t = t.replace(old, new)

old7 = """### 7. 실행 기록 (실행 뒤 채운다)

- (비어 있음)"""
new7 = """### 7. 실행 기록 (실행 뒤 채운다)

- **A 거짓**: `SR(규칙) - SR(c*)` +0.1626, 120개월 블록 5분위 **-0.0460**, p .0985. 36개월 -0.0080(p .0585), 60개월 -0.0217(p .0755).
- **B 참**: `CAGR(규칙) - CAGR(c**)` +3.6414, 5분위 +2.4998, p .0005.
- **C 거짓**: 규칙 0.8625 < `c**` 0.8982.
- → **`정보 없음`**. §4 발동: 이평선 계열을 규칙으로 쓰지 않고 r019 등급을 "정적 축소와 구분 불가"로 내린다([notes/d007](../notes/d007_r019_adoption.md)).
- 계좌: 규칙 샤프 0.8625 / CAGR 9.94% / 낙폭 -45.61% / 변동성 3.42%. `c*`(0.683) 0.6999 / 8.31% / -68.82% / 3.63%. `c**`(0.385) 0.8982 / 6.30% / -45.42% / 2.05%. 회전 1.48회/년.
- 서술(판정 밖): `DeltaCAGR` 대 `c*` +1.63%p(5분위 +0.075, p .0420)이고 낙폭은 23.2%p 얕다. 1988-10~2026-09만 재도 `DeltaSR` +0.0849 대 `c*`, -0.1292 대 `c**`로 같은 모양.
- 정정: r019 results.md 의 표본 라벨 1929-01 은 1927-12 의 오기다(1,186개월). 수치는 그대로.
"""
assert t.count(old7) == 1
t = t.replace(old7, new7)
p.write_text(t, encoding='utf-8')
print('prereg ok')

# 2) 원장 한 줄
led = Path('projects/recession/ledger.md')
lt = led.read_text(encoding='utf-8')
row = ("| r026 | 이평선10 규칙 대 정적 노출 대조 (기계적 몫 검사) | 정보 없음 | "
       "SR(규칙)-SR(0.683 상시) +0.1626이나 120개월 블록 5분위 -0.0460(p .0985), "
       "낙폭 맞춤 0.385 상시 샤프 0.8982 > 규칙 0.8625, CAGR은 규칙 +3.64%p(5분위 +2.50). "
       "창 1927-12~2026-09 | [experiments/r026/results.md](experiments/r026/results.md) |")
led.write_text(lt.rstrip('\n') + '\n' + row + '\n', encoding='utf-8')
print('ledger ok')

# 3) status 맨 위 요약 4줄 교체
st = Path('projects/recession/status.md')
s = st.read_text(encoding='utf-8')
lines = s.split('\n')
out = []
replaced = 0
for ln in lines:
    if ln.startswith('> 요약: 마지막 판정은'):
        out.append("> 요약: 마지막 판정은 r026 `정보 없음`이다(2026-11-23, 창 끝 2026-09). 이평선10 규칙의 샤프 우위는 평균 노출 0.683 상시와 구분되지 않았다(120개월 블록 5분위 -0.0460, p .0985). 낙폭 맞춤 0.385 상시가 샤프 0.8982로 규칙 0.8625보다 높다.")
        replaced += 1
    elif ln.startswith('> 살아 있는 것:'):
        out.append("> 살아 있는 것: 통계로 살아남은 신호는 없다. r019는 YJK가 2026-11-23에 채택했고, 주장을 샤프에서 \"낙폭 한도 안의 복리\"로 바꿔 유지한다(규칙 CAGR 9.94% 대 낙폭 맞춤 상시 6.30%, 낙폭 -45.6% 대 -45.4%). [notes/d007](notes/d007_r019_adoption.md)")
        replaced += 1
    elif ln.startswith('> 접힌 계열:'):
        out.append("> 접힌 계열: 신용(r023), CAPE(r024), 섹터 breadth(r020), VIX 노출(r018), HOPE 순서(r025), 재진입(r013·r014), 현금 이자(r012), 신호 7개(r006·r009), 이평선 규칙(r019·r026).")
        replaced += 1
    elif ln.startswith('> 열린 후보:'):
        out.append("> 열린 후보: 없음. 새 신호 축은 소진됐고 d003 상한이 연 1.3~2.26%p다. 남은 선택은 r019를 어떤 문구로 제품화할지다.")
        replaced += 1
    else:
        out.append(ln)
assert replaced == 4, replaced
s = '\n'.join(out)

add = """
- 2026-11-23 r026 실행(기계적 몫 검사). 판정 `정보 없음`. 규칙 샤프 0.8625, CAGR 9.94%, 낙폭 -45.61%, 변동성 3.42%, 회전 1.48회/년. `c*` 0.683 상시는 0.6999/8.31%/-68.82%. `c**` 0.385 상시는 0.8982/6.30%/-45.42%. `SR(규칙)-SR(c*)` +0.1626에 120개월 블록 5분위 -0.0460(p .0985)로 A 거짓, C 거짓. B는 참(`DeltaCAGR` +3.64%p, 5분위 +2.50). 사전등록 §4 발동으로 이평선 계열을 규칙으로 쓰지 않는다. [experiments/r026/results.md](experiments/r026/results.md)
- 2026-11-23 YJK 채택 결정 기록([notes/d007_r019_adoption.md](notes/d007_r019_adoption.md)). 주장을 샤프 개선에서 낙폭 한도 안의 복리로 바꾼다.
"""
st.write_text(s.rstrip('\n') + '\n' + add, encoding='utf-8')
print('status ok')

# 4) r019 results.md 정정 줄
r19 = Path('projects/recession/experiments/r019/results.md')
c = r19.read_text(encoding='utf-8')
mark = "- 사후에 더한 것: 60개월·12개월 블록 대조, 조건 A 전체 위양성. 판정 밖."
assert mark in c
c = c.replace(mark, mark + "\n- **표본 라벨 정정(r026에서 발견)**: 위 \"1929-01 ~ 2026-09, 1,186개월\"은 오기다. 1,186개월은 1927-12부터이고, 이 실험의 `full` 구간은 1927-12~2026-09다. 수치와 판정은 그대로다(1929-01이면 1,164개월).")
r19.write_text(c, encoding='utf-8')
print('r019 ok')

# 5) pass-watch 첫 후보
pw = Path('projects/recession/pass-watch.md')
w = pw.read_text(encoding='utf-8')
oldp = "## 1. 현재 후보\n\n없음."
newp = ("## 1. 현재 후보\n\n"
        "| 후보 | 판정 | 근거 | 상태 |\n|---|---|---|---|\n"
        "| r019 이평선10 청산 | 정보 있음 (r026에서 강등) | 1927-12~2026-09, 낙폭 -45.6%, CAGR 9.94%. 낙폭 맞춤 상시 0.385는 6.30% | YJK 2026-11-23 채택. 샤프 우위는 철회, 문구는 \"낙폭 한도 안의 복리\" |")
assert oldp in w
w = w.replace(oldp, newp)
w = w.replace("> 요약: 후보 없음. 첫 실험 r001(역전 이후 12개월 시장 총수익)은 FAIL이다.",
              "> 요약: 후보 하나. r019 이평선10 청산은 YJK가 2026-11-23 채택했으나 r026에서 샤프 우위를 철회했다.")
pw.write_text(w, encoding='utf-8')
print('pass-watch ok')
