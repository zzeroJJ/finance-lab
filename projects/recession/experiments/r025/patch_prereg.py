import io
import os

ROOT = "/home/rakazo/bots/cmwc4anx8tzpr80diwjofm5nm/finance-lab"
P = os.path.join(ROOT, "projects/recession/prereg.md")

TOC_OLD = "| [r024](#r024) | CAPE 조건화 비례 노출 (1931~2026) | `78aa2b5` (2026-11-22 00:1x) | 완료 (정보 없음) | [results.md](experiments/r024/results.md) |\n"
TOC_NEW = TOC_OLD + "| [r025](#r025) | HOPE 순서 가설의 O 칸 제외 판본 (H→P→E) | `HASHPH` (2026-11-22 23:3x) | 진행 | [results.md](experiments/r025/results.md) |\n"

SEC = """
## r025 — HOPE 순서 가설의 O 칸 제외 판본 (H→P→E, 1959~2026)

- 작성: 2026-11-22 (Asia/Seoul). 실험 ID `r025`. YJK 지시(2026-11-17 16:4x) "HOPE 사이클"과 D-0078 자료 등록 뒤 첫 실행.
- 코드: `experiments/r025/run.py`. 실행 전 커밋.
- 자료 항목: `houst_fred_m`, `cprofit_fred_q`, `unrate_fred`. O 칸(ISM `NAPM`)은 404로 불가 확정(D-0078).

### 1. 가설과 출처

- 주장(방향 있음): 주택활동 피크가 기업이익 피크보다, 기업이익 피크가 고용 피크보다 앞선다.
- 출처: Michael Kantrowitz 의 HOPE 사이클. 정리는 `notes/d006_hope_cycle.md`.
- 시장 수익을 쓰지 않으므로 r006·r009 에서 닫은 A계열(단일 신호로 시장 예측)의 재개가 아니다.

### 2. 발동 정의 (연속값 f 하나)

- H: `y = 100*(HOUST/MA12(HOUST) - 1)` 월.
- P: `y = 100*(CPROFIT/MA4(CPROFIT) - 1)` 분기. 피크 분기를 그 분기의 첫 달로 옮긴다.
- E: `y = -100*(UNRATE/MA12(UNRATE) - 1)` 월. 실업률 상승을 악화로 보아 부호를 뒤집는다.
- 피크: 6개월(분기는 2분기) 이상 연속 양수였다가 처음 0 이하로 내려간 관측의 직전 관측.
- 짝짓기: H 피크마다 P·E 피크 중 +-36개월 안에서 가장 가까운 것을 고른다. 없으면 그 사건을 뺀다.

### 3. 판정 (결과 보기 전에 잠근다)

- `S = (평균 1[H<P] + 평균 1[P<E]) / 2`. 귀무에서 0.5.
- **통과**: `S >= 0.75` 이고 이동 귀무 `p < .05`(5,000회, P·E 피크를 -36..+36개월 균등 독립 이동).
- **미확정**: 통과도 반증도 아니고 두 반쪽(1992-12 이전/이후) 중 하나가 `S < 0.6` 일 때.
- **정보 없음**: `S < 0.6` 이거나 이동 귀무 `p >= .20`.
- 접는 범위: **`정보 없음`이면 HOPE 순서 가설 계열(3칸 판본, PERMIT 대체 판본)을 접는다.**

### 4. 표본과 N

- 판정 표본: 1959-01 ~ 2026-04, 808개월. **창 끝 2026-04**(CPROFIT 최종치). N = 1, 격자 없음.
- H 피크 사건 수와 짝지어진 사건 수를 결과에 병기한다.

### 5. 알고 있는 약점

- **O 칸이 없다.** 원 가설의 중심 고리(H→O→P)를 검정할 수 없다. 검정 대상은 H→P→E 뿐이다.
- CPROFIT 는 분기 최종치이고 빈티지가 없다. 피크가 3개월 단위로 양자화되고 개정 시점 정보를 못 쓴다.
- 이익 → 고용 선행은 교과서적 사실이다. 통과해도 새 발견이 아니라 순서 가설의 나머지 고리 확인이다.
- 사건이 10여 개뿐이라 `p` 가 거칠다. 이 판정은 "강한 순서"만 잡아낸다.

### 6. 결과 칸

- 실행 뒤 채운다.

### 7. 실행 기록 (실행 뒤 채운다)

- 실행 뒤 채운다.
"""

s = io.open(P, encoding="utf-8").read()
assert TOC_OLD in s, "TOC anchor missing"
assert "## r025" not in s, "already patched"
s = s.replace(TOC_OLD, TOC_NEW, 1)
s = s.rstrip("\n") + "\n" + SEC
io.open(P, "w", encoding="utf-8").write(s)
print("patched", len(s))
