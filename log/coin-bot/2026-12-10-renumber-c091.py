"""C090 번호 충돌 정정: 내 혼합 재측정을 C091로 옮긴다.

C090은 2026-12-10 22:3x에 이미 'R0131 코어 규칙의 표본 확장'(C090_core_history)이 썼다.
"""
from pathlib import Path

base = Path("/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/projects/coin")

# 1) prereg: 혼합 절(4325행 이후)과 그 목차 줄만 C091로
p = base / "prereg.md"
lines = p.read_text().split("\n")
start = next(i for i, l in enumerate(lines) if l.startswith("## C090 — C035 혼합"))
for i in range(start, len(lines)):
    lines[i] = lines[i].replace("C090", "C091").replace("(#c090)", "(#c091)")
    lines[i] = lines[i].replace("C090_mix_basis_ext", "C091_mix_basis_ext")
toc = next(i for i, l in enumerate(lines)
           if l.startswith("| [C090](#c090) | C035 혼합"))
lines[toc] = lines[toc].replace("C090", "C091").replace("(#c090)", "(#c091)")
p.write_text("\n".join(lines))
print("prereg 정정", start + 1, toc + 1)

# 2) ledger: 내가 넣은 혼합 줄만 C091
p = base / "ledger.md"
lines = p.read_text().split("\n")
for i, l in enumerate(lines):
    if l.startswith("| C090 | C035 혼합"):
        lines[i] = l.replace("| C090 |", "| C091 |", 1)
        print("ledger 정정", i + 1)
p.write_text("\n".join(lines))

# 3) status: 22:4x 혼합 bullet만 C091
p = base / "status.md"
lines = p.read_text().split("\n")
for i, l in enumerate(lines):
    if "C090(측정) C035 혼합" in l:
        lines[i] = l.replace("C090(측정)", "C091(측정)", 1)
        print("status 정정", i + 1)
p.write_text("\n".join(lines))
