import json
from pathlib import Path

D = Path("projects/astro/experiments/e526_tom_dedup")
r = json.loads((D / "result.json").read_text())
s = json.loads((D / "sens_out.json").read_text())["sens"]
import hashlib
r.update({"prereg_commit": "c7f9c8f",
          "code_sha256": hashlib.sha256((D / "driver.py").read_bytes()).hexdigest(),
          "sens": s,
          "selftest": {"passed": 5, "total": 5,
                       "fixed_before_judgment": ["부트 재표집 연수 분모를 고정(첫 실행 SE 46,602 폐기)"]},
          "grade_change": 0, "new_candidates": 0, "candidates_total": 47})
(D / "result.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))

p = Path("projects/astro/prereg.md")
t = p.read_text()
i = t.index("## e526_tom_dedup —")
head, tail = t[:i], t[i:]
tail = tail.replace("- 사전등록 커밋:\n", "- 사전등록 커밋: `c7f9c8f` (2026-12-12 00:15 KST, 결과 계산 전 푸시)\n")
tail = tail.replace("- `code_commit`:\n", "- `code_commit`: `c7f9c8f` 뒤 수정 1건(부트 연수 분모 고정, 판정 전). 최종 sha256은 result.json의 code_sha256\n")
tail = tail.replace("- `data_hashes`:\n", "- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`\n")
tail = tail.replace("- `env`:\n", "- `env`: Debian trixie, Python 3.11(`/home/rakazo/venv/bin/python`), numpy. LLM 미사용\n")
tail = tail.replace("- 판정:\n", "- 판정: **규칙 2 — 단순화해도 차이 없음.** f +1.0722%p/년, SE 0.5187, MDE 1.4523 ≤ 1.50, p_boot .0395, 95% [+0.035, +2.069], 반쪽 +0.9557/+1.1864\n")
p.write_text(head + tail)

t = p.read_text()
t = t.replace("| `(커밋 전)` (2026-12-12 00:15) | 실행 전 | - |",
              "| `c7f9c8f` (2026-12-12 00:15) | 완료 (규칙 2, 단순화해도 차이 없음: A9 9.103%/−29.01% 대 A4 8.031%/−20.67%, f +1.0722, p .0395) | [results.md](experiments/e526_tom_dedup/results.md) |")
p.write_text(t)

led = Path("projects/astro/ledger.md")
line = ("- 2026-12-12 e526: TOM과 겹치는 마스크(TOM 안 비중 30% 이상) 다섯 개를 뺀 A4 북(TOM·SANTA·FOMC·REBOUND, 4,785일)을 A9과 비교했고 **규칙 2(단순화해도 차이 없음)**다. "
        "1928-01-03~2026-10-22에서 A9 9.103%/−29.01%(회전 62.42)·A4 8.031%/−20.67%(39.73), f **+1.0722%p/년**, SE 0.5187, MDE 1.4523 <= δ* 1.50, p_boot .0395, 95% [+0.035, +2.069], 반쪽 +0.9557/+1.1864. "
        "즉 A9이 1.07%p 낫지만 낙폭이 8.34%p 깊고 회전이 57% 많다. 비용 10bp에서는 A4가 이긴다(4.651 대 3.789). 1990~ f +1.397로 낙폭 차가 1.63%p까지 좁아진다. "
        "되돌려 더하면 PH_PRE +0.491(낙폭 −25.76)·WOM1xDOWW +0.355·T7 +0.117로 어느 것도 δ* 미만. A4의 평면 좌표는 f +12.10·σ비 0.997·승률차 +5.17pp로 A9과 같다. "
        "자기검정 5/5, 실행 중 부트 연수 분모 1건 수정(판정 전). 등급 변경 0, 새 후보 0, 후보 47건 그대로. "
        "[e526](experiments/e526_tom_dedup/results.md)\n")
led.write_text(line + led.read_text())

st = Path("projects/astro/status.md")
s3 = st.read_text()
i = s3.index("> 2026-12-11 23:58 KST e525")
blk = ("> 2026-12-12 00:30 KST e526: **TOM과 겹치는 다섯을 뺀 A4 북을 A9과 비교했다. 규칙 2(단순화해도 차이 없음).** "
       " 뺀 것 T7(TOM 안 78.4%)·WOM1xDOWW(42.7%)·WOM1xDOWF(42.1%)·PH_PRE(39.8%)·WOM5xDOWW(39.0%), 남긴 것 TOM·SANTA(29.8% 경계)·FOMC·REBOUND. "
       "A9 9.103%/−29.01%(회전 62.42) 대 A4 8.031%/−20.67%(39.73), f **+1.0722%p/년**, MDE 1.4523 <= δ* 1.50, p_boot .0395, 반쪽 +0.9557/+1.1864. "
       "A9이 1.07%p 낫지만 낙폭 8.34%p와 회전 57%를 더 쓴다. 10bp에서는 A4 우위. 자기검정 5/5. 등급 변경 0, 후보 47건 그대로. "
       "[e526](experiments/e526_tom_dedup/results.md)\n")
st.write_text(s3[:i] + blk + s3[i:])
print("ok")
