"""repo um + /tmp/um_new 를 /tmp/um_merged/um 아래로 합친다.

새 파일은 7칸(openTime,o,h,l,c,v,quoteVol)이라 repo 12칸 서식에 맞춰 6번째를 비우고 7번째에 quoteVol 을 둔다.
sleeve.py 가 usecols=[0,4,7] 로 읽기 때문이다.
"""
from pathlib import Path

SRC = Path('/home/rakazo/shared/finance-lab-data/raw/um')
NEW = Path('/tmp/um_new')
OUT = Path('/tmp/um_merged/um')
CUT_MS = 1793404800000  # 2026-10-31 00:00 UTC


def merge_kl():
    o = OUT / 'kl'
    o.mkdir(parents=True, exist_ok=True)
    n = 0
    for f in sorted((SRC / 'kl').glob('*.csv')):
        keep = []
        last_t = 0
        with open(f, encoding='utf-8') as fh:
            for line in fh:
                line = line.rstrip('\n')
                if not line:
                    continue
                try:
                    t = int(line.split(',')[0])
                except ValueError:
                    continue
                if t <= CUT_MS:
                    keep.append(line)
                    last_t = max(last_t, t)
        nf = NEW / 'kl' / f.name
        if nf.is_file() and nf.stat().st_size:
            for line in nf.read_text(encoding='utf-8').splitlines():
                if not line.strip():
                    continue
                p = line.split(',')
                try:
                    t = int(p[0])
                except ValueError:
                    continue
                if t <= last_t:
                    continue
                keep.append(f'{p[0]},{p[1]},{p[2]},{p[3]},{p[4]},{p[5]},,{p[6]}')
        if keep:
            (o / f.name).write_text('\n'.join(keep) + '\n', encoding='utf-8')
            n += 1
    return n


def merge_fr():
    o = OUT / 'fr'
    o.mkdir(parents=True, exist_ok=True)
    n = 0
    for f in sorted((SRC / 'fr').glob('*.csv')):
        keep = []
        last_t = 0
        for line in f.read_text(encoding='utf-8').splitlines():
            if not line.strip():
                continue
            try:
                t = int(line.split(',')[0])
            except ValueError:
                continue
            keep.append(line)
            last_t = max(last_t, t)
        nf = NEW / 'fr' / f.name
        if nf.is_file() and nf.stat().st_size:
            for line in nf.read_text(encoding='utf-8').splitlines():
                if not line.strip():
                    continue
                try:
                    t = int(line.split(',')[0])
                except ValueError:
                    continue
                if t <= last_t:
                    continue
                keep.append(line)
        if keep:
            (o / f.name).write_text('\n'.join(keep) + '\n', encoding='utf-8')
            n += 1
    return n


print('kl', merge_kl(), 'fr', merge_fr())
k = OUT / 'kl' / 'BTCUSDT.csv'
print('BTCUSDT', k.read_text(encoding='utf-8').strip().splitlines()[-1])
