from pathlib import Path
p = Path('projects/recession/experiments/r018/run.py')
s = p.read_text(encoding='utf-8')
old = "        idx = np.concatenate(blocks(n, block, rng))"
new = "        idx = blocks(n, block, rng)"
assert old in s
p.write_text(s.replace(old, new), encoding='utf-8')
print('patched')
