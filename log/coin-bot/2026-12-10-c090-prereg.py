from pathlib import Path

p = Path("projects/coin/prereg.md")
t = p.read_text()

toc = ("| [C090](#c090) | C035 혼합(R0131+C020)을 2026-12-09 창 끝으로 연장 재측정 — 배분 결정용, 측정 | `TBD` (2026-12-10 22:4x) | 진행 중 | TBD |\n")
lines = t.split("\n")
idx = max(i for i, l in enumerate(lines) if l.startswith("| [C08"))
lines.insert(idx + 1, toc.rstrip("\n"))
t = "\n".join(lines)

sec = """
## C090 — C035 혼합(R0131+C020)을 2026-12-09 창 끝으로 연장 재측정 (측정, 등급 없음)

- 작성: 2026-12-10 22:4x KST, coin-bot. YJK 2026-12-10 22:1x "C035를 지금 창으로 재계산 먼저".
- 성격: 새 신호가 아니라 C035 배분 측정의 창 연장 재측정. 등급 없음.
- 사전등록 커밋: 이 절을 넣은 커밋. 실행 코드 `experiments/C090_mix_basis_ext/measure.py`.

가설 : R0131에 분기물 베이시스(C020)를 고정 비중으로 섞으면 연장 창에서도 Calmar가 R0131 단독보다 높다.

발동 정의 : r_t = w·r_C020,t + (1−w)·r_R0131,t, w ∈ {0.1, 0.2, 0.3, 0.5}, 월말 목표 복원. 두 책의 일별 순수익을 그대로 쓰고 혼합 단계에서 비용을 더하지 않는다. w=0 이 대조군.

판정 : C035와 같은 네 문턱을 그대로 쓴다.
(a) ΔCalmar ≥ 0.30 인 w가 있다.
(b) 블록 부트스트랩 5,000회(블록 20일, 시드 20261202, 같은 블록 인덱스로 두 계열 함께 재표본)에서 p(ΔCalmar ≤ 0) < .10.
(c) 창 중앙 분할 두 창의 ΔCalmar 부호가 같다.
(d) 그 w의 MDD ≥ −15%.
넷을 다 넘으면 배분 후보로 적고, 못 넘으면 이 축을 닫는다.

N : 4 (w 0.1·0.2·0.3·0.5). 넷이 같은 두 계열의 다른 비중이라 유효 시험 수가 1에 가까우므로 DSR은 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5). 시행 수 불변(현재 489).

특이사항 : C035는 같은 정의로 2020-04-24~2026-11-20 에서 w=0.3 이 ΔCalmar +0.322·p .082·MDD −13.51%, w=0.5 가 +0.759·p .035·MDD −9.03% 로 네 문턱을 넘었다. 이번 창은 3주 길다. 자료 연장은 `log/coin-bot/2026-12-10-extend-deribit-spot.py` 로 Deribit BTC-25DEC26 을 2026-12-10 까지, Binance 현물 1시간봉을 2026-12-10 13:00 UTC 까지 늘렸다. 뺀 것: C021(Binance 판본), 레버리지, 위험균형·최소분산, 동적 비중, 새 w. 결과를 보고 w를 고르지 않는다.

### 1. 재료와 계산

- 계열 1: 엔진 `cache/computed/r0131_daily.csv`(공표 R0131 일별 수익).
- 계열 2: `experiments/C090_mix_basis_ext/book_daily.csv`(C020 규칙 그대로, 연장 창).
- C020 책은 C020 `run.py` 의 panel·weights·book 을 그대로 import 해 다시 계산하고, 창 끝이 2026-11-20 인 기존 `C020/book_daily.csv` 와 겹치는 구간의 일별 차이가 0 인지 먼저 확인한다.
- CAGR은 달력일/365.25, MDD는 일별 수익 기준. 창은 두 계열 교집합, 창 끝 날짜를 표에 적는다.

### 2. 산출물

- `experiments/C090_mix_basis_ext/measure.py`, `result.json`, `results.md`
- `ledger.md` 한 줄, `status.md` 한 줄

### 3. 하지 않는 것

- 레버리지 없음. w 격자 넷 그대로. 표본 밖 w 선택 없음. 등급 없음.
"""

t = t.rstrip("\n") + "\n" + sec
p.write_text(t)
print("prereg C090 ok", len(t))
