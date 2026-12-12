import hashlib, json
from pathlib import Path
D = Path("projects/astro/experiments/e531_dom_split")
r = {"experiment": "e531_dom_split", "status": "검정력 폐기", "f_computed": False,
     "prereg_commit": "6f6e57b",
     "code_sha256": hashlib.sha256((D / "driver.py").read_bytes()).hexdigest(),
     "delta_star": 8.00,
     "mde": {"DOM1": 10.3556, "DOM2": 9.2147, "DOM19": 10.6298},
     "rows": {"DOM1": 4684, "DOM2": 5335, "DOM19": 5572},
     "tom_overlap": {"DOM1": 1.0, "DOM2": 1.0, "DOM19": 0.0},
     "structural": "1일·2일은 TOM 안에 100% 들어가 U09는 TOM의 재측정이다. 독립 단위로 못 쓴다.",
     "selftest": {"passed": 5, "total": 5},
     "grade_change": 0, "new_candidates": 0, "candidates_total": 47}
(D / "result.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))

p = Path("projects/astro/prereg.md"); t = p.read_text()
i = t.index("## e531_dom_split —"); head, tail = t[:i], t[i:]
tail = tail.replace("- 사전등록 커밋:\n", "- 사전등록 커밋: `6f6e57b` (2026-12-13 00:25 KST)\n")
tail = tail.replace("- `code_commit`:\n", "- `code_commit`: `6f6e57b`. 최종 sha256은 result.json\n")
tail = tail.replace("- `data_hashes`:\n", "- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06…`, `global_index_bundle_20261022`\n")
tail = tail.replace("- `env`:\n", "- `env`: Debian trixie, Python 3.11, numpy·pandas. LLM 미사용\n")
p.write_text(head + tail)
t = p.read_text()
t = t.replace("| `(커밋 전)` (2026-12-13 00:25) | 검정력 폐기 | - |",
              "| `6f6e57b` (2026-12-13 00:25) | 검정력 폐기 (MDE 9.21~10.63, 점값 미계산) | [results.md](experiments/e531_dom_split/results.md) |")
p.write_text(t)

led = Path("projects/astro/ledger.md")
line = ("- 2026-12-13 e531: U09(1·2·19일)를 날별로 가르려 했으나 **검정력 폐기**다(DOM1 MDE 10.3556, DOM2 9.2147, DOM19 10.6298, δ* 8.00). 점값은 계산하지 않았다. "
        "구조에서 답이 하나 나왔다. TOM = 마지막 거래일 | dom ≤ 3이므로 1일·2일은 TOM 안에 100% 들어가고(겹침 1.0), TOM 밖은 19일뿐(겹침 0.0)이다. "
        "즉 e529의 U09 +8.0753은 TOM의 재측정이고 U09는 독립 단위로 쓸 수 없다(북에 넣으면 이중 계산). 19일을 재려면 1885~1927 다우를 붙여도 MDE 9.3이라 더 긴 비미국 일별 자료가 필요하다. "
        "자기검정 5/5, 등급 변경 0, 후보 47건 그대로. [e531](experiments/e531_dom_split/results.md)\n")
led.write_text(line + led.read_text())

st = Path("projects/astro/status.md"); s3 = st.read_text()
i = s3.index("> 2026-12-13 00:25 KST e530")
blk = ("> 2026-12-13 00:40 KST e531: U09 날별 분해는 **검정력 폐기**(MDE 9.21~10.63 > δ* 8.00, 점값 미계산). "
       "대신 구조에서 답이 나왔다. TOM = 마지막 거래일 | dom ≤ 3이라 1일·2일이 TOM 안에 100% 들어가고 TOM 밖은 19일뿐이다. "
       "e529의 U09 +8.0753은 TOM 재측정이고 U09는 독립 단위로 못 쓴다. 19일 재검은 더 긴 비미국 일별 자료가 필요하다. "
       "자기검정 5/5, 등급 변경 0, 후보 47건 그대로. [e531](experiments/e531_dom_split/results.md)\n")
st.write_text(s3[:i] + blk + s3[i:])
print("ok")
