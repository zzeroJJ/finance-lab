from pathlib import Path
p = Path('projects/recession/experiments/r020/selftest.py')
s = p.read_text(encoding='utf-8')
old = """        boot = np.array([R.sr(R.account(w2[np.sort(R.blocks(len(w), BLOCK, rng))],
                                        x, cash)) - R.sr(cash + x) for _ in range(BOOT)])"""
new = """        boot = R.boot_dsr(w2, x, cash, reps=BOOT, block=BLOCK, seed=SEED + i)"""
assert old in s
s = s.replace(old, new)
old2 = "        rng = np.random.default_rng(SEED)"
p.write_text(s, encoding='utf-8')
print('patched')
