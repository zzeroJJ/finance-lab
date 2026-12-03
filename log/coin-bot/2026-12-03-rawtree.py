import csv, glob, os
raw = '/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw'
print('--- subdirs ---')
for d in sorted(glob.glob(os.path.join(raw, '*'))):
    if os.path.isdir(d):
        fs = glob.glob(os.path.join(d, '*.csv'))
        print(os.path.basename(d), 'files', len(fs))
        # sample tails
        for p in fs[:3] + fs[-3:]:
            last = None; n = 0
            with open(p, newline='') as f:
                r = csv.reader(f); next(r, None)
                for row in r:
                    if row:
                        last = row[0]; n += 1
            print('   ', os.path.basename(p), n, last)
