from pathlib import Path

p = Path('projects/recession/experiments/r026/write_prereg.py')
s = p.read_text(encoding='utf-8')
old = 'anchor = "| [r025](#r025) | HOPE 순서 가설 (H→P→E, O 칸 제외) | `1376914` (2026-11-22 23:0x) | 완료 (정보 없음) | [results.md](experiments/r025/results.md) |"'
new = 'anchor = "| [r025](#r025) | HOPE 순서 가설의 O 칸 제외 판본 (H→P→E) | `c33fe7f` (2026-11-22 23:33) | 완료 (정보 없음) | [results.md](experiments/r025/results.md) |"'
assert old in s
p.write_text(s.replace(old, new), encoding='utf-8')
print('patched')
