import hashlib
import json
from pathlib import Path

D = Path("projects/astro/experiments/e527_sunspot")
r = json.loads((D / "result.json").read_text())
r.update({"prereg_commit": "77f4989",
          "code_sha256": hashlib.sha256((D / "driver.py").read_bytes()).hexdigest(),
          "data_hashes": {"silso_sunspot_monthly_20261212": "89f7a2e6044d4b5f50d1d5fad1a0987d971b3bef5861b8244586319d5bfc1e79",
                          "sp500_yahoo_1d_20261022": "f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b"},
          "selftest": {"passed": 6, "total": 6},
          "grade_change": 0, "new_candidates": 0, "candidates_total": 47,
          "note": "사이클 7개로는 판별 불가라 사이클 안 대비로 쟀다. 국면(상승) +1.59bp는 t 1.7로 미확정."})
(D / "result.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))

p = Path("projects/astro/prereg.md")
t = p.read_text()
i = t.index("## e527_sunspot —")
head, tail = t[:i], t[i:]
tail = tail.replace("- 사전등록 커밋:\n", "- 사전등록 커밋: `77f4989` (2026-12-12 23:20 KST, 결과 계산 전 푸시)\n")
tail = tail.replace("- `code_commit`:\n", "- `code_commit`: `77f4989` 뒤 수정 1건(자기검정 (b) 비교식 반올림, 판정 전). 최종 sha256은 result.json의 code_sha256\n")
tail = tail.replace("- `data_hashes`:\n", "- `data_hashes`: `silso_sunspot_monthly_20261212` `89f7a2e6…`, `sp500_yahoo_1d_20261022` `f682bf06…`\n")
tail = tail.replace("- `env`:\n", "- `env`: Debian trixie, Python 3.11(`/home/rakazo/venv/bin/python`), numpy·pandas. LLM 미사용\n")
tail = tail.replace("- 판정:\n", "- 판정: **규칙 2 — 4.5bp/일 차이 없음.** f −0.0585bp/일, SE_부트 1.403, MDE 3.9284 ≤ 4.50, p_main .9620, 95% [−2.83, +2.62], 반쪽 −0.0697/−0.1616\n")
p.write_text(head + tail)

t = p.read_text()
t = t.replace("| `(커밋 전)` (2026-12-12 23:20) | 실행 전 | - |",
              "| `77f4989` (2026-12-12 23:20) | 완료 (규칙 2, 4.5bp/일 차이 없음: f −0.0585, MDE 3.9284, p .9620) | [results.md](experiments/e527_sunspot/results.md) |")
p.write_text(t)

led = Path("projects/astro/ledger.md")
line = ("- 2026-12-12 e527: 흑점 활동이 높은 달에 S&P500 일별 수익이 높은지 쟀고 **규칙 2(4.5bp/일 차이 없음)**다. "
        "SILSO 월별 총흑점수 1749~2026(3,335행)를 새로 등록했고, 고활동월을 ±11년 창 중앙값으로 갈라 사이클 수준 추세를 상쇄했다. "
        "1928-01-03~2026-10-22 24,818일·고활동 12,206일(49.18%)에서 f **−0.0585bp/일**, SE_부트 1.403, MDE **3.9284 <= δ* 4.50**, p_main .9620, 95% [-2.83, +2.62], 반쪽 -0.0697/-0.1616. "
        "국면(상승)은 +1.59bp(t 1.7)로 미확정, 극대 ±12개월 -1.152, 비미국 15지수 패널 -2.107(15개 중 12개 음수), 월별 MDE 86bp. "
        "사이클 단위로는 1928년 이후 극대가 7개뿐이라 검정력이 안 서고, 그래서 사이클 안 대비로 쟀다. 자료는 문제가 아니었다(한 번에 받았다). "
        "자기검정 6/6, 등급 변경 0, 새 후보 0, 후보 47건 그대로. [e527](experiments/e527_sunspot/results.md)\n")
led.write_text(line + led.read_text())

st = Path("projects/astro/status.md")
s3 = st.read_text()
i = s3.index("> 2026-12-12 00:30 KST e526")
blk = ("> 2026-12-12 23:40 KST e527: **흑점 활동과 S&P500 일별 수익은 무관하다(규칙 2).** SILSO 월별 총흑점수 1749~2026을 새로 등록하고, "
       "고활동월을 ±11년 창 중앙값으로 갈라 24,818일에서 쟀다. f **−0.0585bp/일**, MDE **3.9284 <= δ* 4.50**, p_main .9620, 반쪽 −0.0697/−0.1616. "
       "국면(상승) +1.59bp는 t 1.7로 미확정, 극대 ±12개월 −1.152, 비미국 15지수 −2.107(12/15 음수). "
       "사이클 7개로는 판별 불가라 사이클 안 대비로 설계했다. 자료 확보는 문제가 아니었고, 벽은 가격 쪽 길이다. 자기검정 6/6, 등급 변경 0, 후보 47건 그대로. "
       "[e527](experiments/e527_sunspot/results.md)\n")
st.write_text(s3[:i] + blk + s3[i:])
print("ok")
