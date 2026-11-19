from pathlib import Path
p = Path('projects/recession/experiments/r018/run.py')
s = p.read_text(encoding='utf-8')
old = "        perm = np.concatenate(blocks(len(w), block, rng))"
new = "        perm = blocks(len(w), block, rng)"
assert old in s
s = s.replace(old, new)
p.write_text(s, encoding='utf-8')
print('patched')
