from pathlib import Path
p = Path('projects/recession/experiments/r018/run.py')
s = p.read_text(encoding='utf-8')

old = '''        head = next(rdr)
        idx = head.index(col) if isinstance(col, str) else col'''
new = '''        head = [h.strip().upper() for h in next(rdr)]
        idx = head.index(col.upper()) if isinstance(col, str) else col'''
assert old in s
s = s.replace(old, new)
p.write_text(s, encoding='utf-8')
print('patched')
