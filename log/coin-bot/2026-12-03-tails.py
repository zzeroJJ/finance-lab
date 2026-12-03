import csv, glob, os
raw = '/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw'
for p in sorted(glob.glob(os.path.join(raw, '*.csv'))):
    last = None
    n = 0
    with open(p, newline='') as f:
        r = csv.reader(f)
        hdr = next(r, None)
        for row in r:
            if row:
                last = row[0]
                n += 1
    print(f"{os.path.basename(p):28s} rows={n:6d} last={last}  hdr={hdr[:4] if hdr else None}")
