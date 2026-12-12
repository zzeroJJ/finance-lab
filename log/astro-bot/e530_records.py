import hashlib
import json
from pathlib import Path

D = Path("projects/astro/experiments/e530_midterm_did")
r = json.loads((D / "result.json").read_text())
r.update({"prereg_commit": "4e9e362",
          "code_sha256": hashlib.sha256((D / "driver.py").read_bytes()).hexdigest(),
          "status": "검정력 폐기(사후 기록)",
          "post_hoc": True,
          "leak": "첫 검정력 점검에서 코드 버그로 f −9.0508이 출력됐다. 값을 본 뒤라 사후 기록으로만 남긴다.",
          "verdict_field_invalid": True,
          "sens": {"us": -12.839, "nonus": -8.392, "era_1928_1969": -8.952, "era_1970_2026": -9.019,
                   "raw_u22_all_years": -3.162, "raw_u22_mid_only": -11.012},
          "grade_change": 0, "new_candidates": 0, "candidates_total": 47})
(D / "result.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))

p = Path("projects/astro/prereg.md")
t = p.read_text()
i = t.index("## e530_midterm_did —")
head, tail = t[:i], t[i:]
tail = tail.replace("- 사전등록 커밋:\n", "- 사전등록 커밋: `4e9e362` (2026-12-13 00:05 KST)\n")
tail = tail.replace("- `code_commit`:\n", "- `code_commit`: `4e9e362`(검정력 점검 출력 버그 수정 포함). 최종 sha256은 result.json\n")
tail = tail.replace("- `data_hashes`:\n", "- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06…`, `global_index_bundle_20261022`\n")
tail = tail.replace("- `env`:\n", "- `env`: Debian trixie, Python 3.11, numpy·pandas. LLM 미사용\n")
p.write_text(head + tail)

t = p.read_text()
t = t.replace("| `(커밋 전)` (2026-12-13 00:05) | 검정력 폐기 | - |",
              "| `4e9e362` (2026-12-13 00:05) | 검정력 폐기 (MDE 11.7464 > 4.00, f 유출로 사후 기록) | [results.md](experiments/e530_midterm_did/results.md) |")
p.write_text(t)

led = Path("projects/astro/ledger.md")
line = ("- 2026-12-13 e530 [사후 기록]: 중간선거 해 4~9월 약세(e529 −8.8432)를 차분의 차분으로 갈랐고 **검정력 폐기**다(MDE 11.7464 > δ* 4.00). "
        "게다가 첫 검정력 점검이 코드 버그로 f를 출력해 값을 먼저 봤고, 그래서 판정 없이 사후 기록으로만 남긴다. "
        "사후 값은 f **−9.0508bp/일**(SE 4.1951, p_boot .0335, 반쪽 −13.3705/−8.6041, 연도 라벨 위약 +4.367/+3.438로 부호 반대)이다. "
        "지역 미국 −12.839·비미국 −8.392, 시대 1928~1969 −8.952·1970~2026 −9.019로 넓게 퍼져 있고, 모든 해의 4~9월 계절 자체는 −3.162인데 중간선거 해만 −11.012다. "
        "연도 분산이 커서(1990 −54.6, 2022 −33.1, 2026 +60.2, 1938 +37.6) 몇 해를 빼면 흔들린다. 결론: e529의 U22는 연도 수준 효과가 아니지만 등급은 올리지 않는다. "
        "등급 변경 0, 후보 47건 그대로. [e530](experiments/e530_midterm_did/results.md)\n")
led.write_text(line + led.read_text())

st = Path("projects/astro/status.md")
s3 = st.read_text()
i = s3.index("> 2026-12-13 00:05 KST e528·e529")
blk = ("> 2026-12-13 00:25 KST e530 [사후 기록]: 중간선거 약세를 DiD로 갈랐으나 **검정력 폐기**(MDE 11.7464 > δ* 4.00). "
       "검정력 점검이 코드 버그로 f를 출력한 유출 사고도 있어 판정 없이 사후 기록으로만 남겼다. "
       "사후 값 f −9.0508bp/일(p .0335, 반쪽 −13.37/−8.60, 연도 위약 부호 반대), 미국 −12.84·비미국 −8.39, 두 시대 모두 −9.0. "
       "계절 자체는 −3.16이고 중간선거 해가 −11.01이라 e529의 U22는 연도 수준 효과가 아니다. 등급 변경 0, 후보 47건 그대로. "
       "[e530](experiments/e530_midterm_did/results.md)\n")
st.write_text(s3[:i] + blk + s3[i:])
print("ok")
