import csv, glob, os
from collections import Counter
raw = '/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw/um/kl'
files = sorted(glob.glob(os.path.join(raw, '*.csv')))
cnt = Counter()
empties = []
for p in files:
    last = None; n = 0
    with open(p, newline='') as f:
        r = csv.reader(f); next(r, None)
        for row in r:
            if row:
                last = row[0]; n += 1
    if last is None:
        empties.append(os.path.basename(p))
    cnt[str(last)] += 1
print('kl files', len(files), 'empty', len(empties), empties[:8])
for k, v in sorted(cnt.items())[-8:]:
    print(k, v)
for name in ('BTCUSDT.csv', 'ETHUSDT.csv'):
    p = os.path.join(raw, name)
    if os.path.exists(p):
        rows = list(csv.reader(open(p)))
        print(name, 'rows', len(rows) - 1, 'last', rows[-1][:3])
