import hashlib
import json
from pathlib import Path

# --- e528 result.json 마무리
D8 = Path("projects/astro/experiments/e528_moon")
r8 = json.loads((D8 / "result.json").read_text())
r8.update({"prereg_commit": "4fabe91",
           "code_sha256": hashlib.sha256((D8 / "driver.py").read_bytes()).hexdigest(),
           "selftest": {"passed": 6, "total": 6},
           "grade_change": 0, "new_candidates": 0, "candidates_total": 47})
(D8 / "result.json").write_text(json.dumps(r8, indent=1, ensure_ascii=False))

# --- e529 result.json 마무리
D9 = Path("projects/astro/experiments/e529_units_panel")
r9 = json.loads((D9 / "result.json").read_text())
r9.update({"prereg_commit": "e758dde",
           "code_sha256": hashlib.sha256((D9 / "driver.py").read_bytes()).hexdigest(),
           "sens": {"sp_only": {"U01": 23.41, "U09": 5.79, "U11": 2.11, "U22": -5.31},
                    "post1946": {"U01": 14.53, "U09": 7.92, "U11": 5.43, "U22": -8.98},
                    "median_diff": {"U01": 12.04, "U09": 7.12, "U11": 3.98, "U22": -6.37}},
           "grade_change": 0, "new_candidates": 0, "candidates_total": 47})
(D9 / "result.json").write_text(json.dumps(r9, indent=1, ensure_ascii=False))

p = Path("projects/astro/prereg.md")
t = p.read_text()

i = t.index("## e528_moon —")
j = t.index("## e529_units_panel —")
k = len(t)
h8, s8, s9 = t[:i], t[i:j], t[j:]

s8 = s8.replace("- 사전등록 커밋:\n", "- 사전등록 커밋: `4fabe91` (2026-12-12 23:35 KST, 결과 계산 전 푸시)\n")
s8 = s8.replace("- `code_commit`:\n", "- `code_commit`: `4fabe91` 뒤 수정 2건(위상 창 비중첩 처리, sens 날짜 dtype), 판정 전. 최종 sha256은 result.json\n")
s8 = s8.replace("- `data_hashes`:\n", "- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06…`, 천문 표 `/home/rakazo/tmp/eph21_e336.npz`(e336 생성)\n")
s8 = s8.replace("- `env`:\n", "- `env`: Debian trixie, Python 3.11, numpy·pandas·ephem 4.2.1. LLM 미사용\n")
s8 = s8.replace("- 판정:\n", "- 판정: **규칙 2(8bp/일 차이 없음) 두 셀.** 삭 f +4.5946(SE 1.3097, MDE 3.6673, p_holm .0333, 반쪽 +0.0572/+5.0543), 보름 f −0.1479(SE 1.3416, MDE 3.7563, p_holm .9401)\n")

s9 = s9.replace("- 사전등록 커밋:\n", "- 사전등록 커밋: `e758dde` (2026-12-12 23:45 KST, 결과 계산 전 푸시)\n")
s9 = s9.replace("- `code_commit`:\n", "- `code_commit`: `e758dde` 뒤 수정 1건(반쪽 비교 날짜 dtype), 판정 전. 최종 sha256은 result.json\n")
s9 = s9.replace("- `data_hashes`:\n", "- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06…`, `global_index_bundle_20261022`\n")
s9 = s9.replace("- `env`:\n", "- `env`: Debian trixie, Python 3.11, numpy·pandas. LLM 미사용\n")
s9 = s9.replace("- 판정:\n", "- 판정: **U01 +15.7309·U09 +8.0753 규칙 1, U22 −8.8432 규칙 3, U11 +5.1467 규칙 2.** Holm m=4 p_holm 전부 .0020. U04는 검정력 폐기\n")

t = h8 + s8 + s9
p.write_text(t)

t = p.read_text()
t = t.replace("| `(커밋 전)` (2026-12-12 23:35) | 실행 전 | - |",
              "| `4fabe91` (2026-12-12 23:35) | 완료 (규칙 2 두 셀: 삭 +4.5946 p_holm .0333, 보름 −0.1479) | [results.md](experiments/e528_moon/results.md) |")
t = t.replace("| `(커밋 전)` (2026-12-12 23:45) | 실행 전 | - |",
              "| `e758dde` (2026-12-12 23:45) | 완료 (U01 +15.73·U09 +8.08 규칙 1, U22 −8.84 규칙 3, U11 +5.15 규칙 2, U04 폐기) | [results.md](experiments/e529_units_panel/results.md) |")
p.write_text(t)

led = Path("projects/astro/ledger.md")
line = ("- 2026-12-12 e528·e529: 달 위상과 남은 달력 단위를 16시장 패널에서 다시 쟀다. "
        "**e528 달 위상(규칙 2)**: 삭 ±3거래일 창 f **+4.5946bp/일**(SE 1.3097, MDE 3.6673, p_holm .0333, 반쪽 +0.0572/+5.0543)로 8bp 문턱 아래지만 0과는 구분되고, "
        "보름 −0.1479(p .9401)로 없다. 창 폭 ±1 +1.11·±2 +0.85·±3 +2.63·±5 +0.21(S&P 단독)로 폭 민감도가 크다. "
        "**e529 남은 단위(16시장 패널, Holm m=4, p_holm 전부 .0020)**: U01 휴장 전일 **+15.7309**(반쪽 +31.18/+14.11), U09 1·2·19일 **+8.0753**(+8.36/+8.05)는 규칙 1, "
        "U22 중간선거 4~9월 **−8.8432**(−7.58/−8.97)는 규칙 3으로 사전 기대와 반대, U11 핼러윈 +5.1467은 규칙 2. U04 SANTA는 MDE 9.3811 > 8.00으로 실행 전 폐기. "
        "U22는 중앙값 차 −6.37로 큰 하락 몇 날 탓이 아니고 1946~ −8.98로 안정적이나 비미국에서도 같은 방향인 점은 설명이 필요해 재검 후보로만 적었다. "
        "등급 변경 0, 새 후보 0, 후보 47건 그대로. [e528](experiments/e528_moon/results.md) [e529](experiments/e529_units_panel/results.md)\n")
led.write_text(line + led.read_text())

st = Path("projects/astro/status.md")
s3 = st.read_text()
i = s3.index("> 2026-12-12 23:40 KST e527")
blk = ("> 2026-12-13 00:05 KST e528·e529: 두 축을 마저 돌렸다. **e528 달 위상**: 삭 ±3거래일 창 f +4.5946bp/일(p_holm .0333, 반쪽 +0.0572/+5.0543)로 "
       "8bp 문턱 아래지만 0과는 구분되고, 보름은 −0.1479로 없다(규칙 2). 창 폭에 값이 흔들린다(±1 +1.11 ~ ±3 +2.63). "
       "**e529 남은 단위 16시장 패널**: U01 휴장 전일 **+15.7309**, U09 1·2·19일 **+8.0753**가 규칙 1, U22 중간선거 4~9월 **−8.8432**가 규칙 3(사전 기대와 반대), "
       "U11 핼러윈 +5.1467은 규칙 2. Holm m=4 전부 p_holm .0020. U04 SANTA는 MDE 9.38로 실행 전 폐기. "
       "U22는 재검 후보로만 적었다(비미국에서도 같은 방향인 점이 설명 안 됨). 등급 변경 0, 후보 47건 그대로. "
       "[e528](experiments/e528_moon/results.md) [e529](experiments/e529_units_panel/results.md)\n")
st.write_text(s3[:i] + blk + s3[i:])
print("ok")
