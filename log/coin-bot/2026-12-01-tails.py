import glob, os, sys
root = sys.argv[1] if len(sys.argv) > 1 else '.'
pats = ['cache/raw/*.csv', 'cache/raw/*/*.csv']
rows = []
for p in pats:
    for f in sorted(glob.glob(os.path.join(root, p))):
        try:
            lines = [l for l in open(f, encoding='utf-8', errors='replace').read().splitlines() if l.strip()]
        except Exception as e:
            rows.append((f, 'ERR ' + str(e)))
            continue
        if not lines:
            rows.append((f, 'EMPTY'))
            continue
        rows.append((f, lines[-1][:70], len(lines)))
for r in rows:
    print(*r, sep=' | ')
