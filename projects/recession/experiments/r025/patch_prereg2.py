import io

P = "/home/rakazo/bots/cmwc4anx8tzpr80diwjofm5nm/finance-lab/projects/recession/prereg.md"
s = io.open(P, encoding="utf-8").read()

toc_old = "| [r025](#r025) | HOPE 순서 가설의 O 칸 제외 판본 (H→P→E) | `HASHPH` (2026-11-22 23:3x) | 진행 | [results.md](experiments/r025/results.md) |"
toc_new = "| [r025](#r025) | HOPE 순서 가설의 O 칸 제외 판본 (H→P→E) | `c33fe7f` (2026-11-22 23:33) | 완료 (정보 없음) | [results.md](experiments/r025/results.md) |"
assert toc_old in s
s = s.replace(toc_old, toc_new, 1)

r6_old = "### 6. 결과 칸\n\n- 실행 뒤 채운다.\n\n### 7. 실행 기록 (실행 뒤 채운다)\n\n- 실행 뒤 채운다."
r6_new = """### 6. 결과 칸

- **`S` 0.58 < 0.75**: 불통과. 이동 귀무 `p` .0466 은 통과. 반쪽 0.55 / 0.60: 불통과.
- `1[H<P]` 0.56(14/25), `1[P<E]` 0.60(15/25). 짝지은 사건 25개, H 피크 27개, 뺀 사건 2개.
- → **`정보 없음`**. §3 접는 범위 발동.

### 7. 실행 기록 (실행 뒤 채운다)

- 판정 `정보 없음`. 창 1959-01~2026-04, 808개월. 이동 귀무 평균 0.4879, 95분위 0.5769, 99분위 0.6136.
- 지연(서술): H→P 중앙 +1개월(평균 +0.92), P→E 중앙 +4개월(평균 +0.56), H→E 중앙 +3개월. 두 고리 동시 충족 5/25.
- **§3 접는 범위 발동: HOPE 순서 계열 접음.** PERMIT 대체 판본, 피크 정의 대체 판본도 열지 않는다.
- 어긋남: numpy 판(`run.py`)은 컨테이너 I/O 지연으로 미실행. stdlib 판(`run_std.py`)이 실제 실행이고 계산은 같다.
- 약점 실현: 가장 가까운 피크 짝짓기 때문에 같은 P 피크에 H 피크가 몰린다(1992-04 에 넷). 사건 25개가 독립 25개가 아니다."""

assert r6_old in s
s = s.replace(r6_old, r6_new, 1)
io.open(P, "w", encoding="utf-8").write(s)
print("ok")
