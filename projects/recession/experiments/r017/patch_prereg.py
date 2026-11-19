from pathlib import Path
p = Path('projects/recession/experiments/r017/write_prereg.py')
s = p.read_text(encoding='utf-8')
bad = '규칙의 값이 1930년대에 몰려 있는가 | `1f9cf54`'
good = '규칙의 값이 1930년대에 몰렸는가 | `1f9cf54`'
assert bad in s
p.write_text(s.replace(bad, good), encoding='utf-8')
print('patched')
