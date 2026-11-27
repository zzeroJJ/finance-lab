"""um 선물 패널 11월분만 받아 /tmp/um_new 에 쌓는다. 이미 받은 파일은 건너뛴다."""
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

SRC = Path('/home/rakazo/shared/finance-lab-data/raw/um/kl')
OUT = Path('/tmp/um_new')
KL = OUT / 'kl'
FR = OUT / 'fr'
KL.mkdir(parents=True, exist_ok=True)
FR.mkdir(parents=True, exist_ok=True)
UA = 'coin-frontier/8'
START_MS = 1785000000000  # 2026-07-25 근처. 겹쳐 받아 이어붙임
SLEEP = 0.25


def get(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code in (418, 429):
                time.sleep(30)
                continue
            if i == tries - 1:
                return None
            time.sleep(2)
        except Exception:  # noqa: BLE001
            if i == tries - 1:
                return None
            time.sleep(2)
    return None


syms = sorted(p.stem for p in SRC.glob('*.csv'))
print('종목', len(syms), flush=True)
t0 = time.time()
nk = nf = skip = bad = 0
for i, s in enumerate(syms, 1):
    pk, pf = KL / f'{s}.csv', FR / f'{s}.csv'
    if not pk.exists() or pk.stat().st_size == 0:
        got = get(f'https://fapi.binance.com/fapi/v1/klines?symbol={s}&interval=1d'
                  f'&limit=1000&startTime={START_MS}')
        time.sleep(SLEEP)
        if got:
            with open(pk, 'w', encoding='utf-8') as f:
                for r in got:
                    f.write(f'{r[0]},{r[1]},{r[2]},{r[3]},{r[4]},{r[5]},{r[7]}\n')
            nk += 1
        else:
            bad += 1
    else:
        skip += 1
    if not pf.exists() or pf.stat().st_size == 0:
        got = get(f'https://fapi.binance.com/fapi/v1/fundingRate?symbol={s}'
                  f'&limit=1000&startTime={START_MS}')
        time.sleep(SLEEP)
        if got:
            with open(pf, 'w', encoding='utf-8') as f:
                for r in got:
                    f.write(f'{r["fundingTime"]},{r["fundingRate"]}\n')
            nf += 1
        else:
            bad += 1
    else:
        skip += 1
    if i % 100 == 0:
        print(f'  {i}/{len(syms)} kl {nk} fr {nf} skip {skip} bad {bad} '
              f'{time.time() - t0:.0f}초', flush=True)
print(f'끝 kl {nk} fr {nf} skip {skip} bad {bad} {time.time() - t0:.0f}초', flush=True)
