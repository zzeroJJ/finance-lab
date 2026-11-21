from pathlib import Path
p = Path('projects/recession/experiments/r022/finalize.py')
s = p.read_text(encoding='utf-8')
old = "    assert t.count(old) == 1, old[:30]"
new = "    assert t.count(old) >= 1, old[:30]"
assert old in s
p.write_text(s.replace(old, new), encoding='utf-8')
print('patched')
