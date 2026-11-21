"""bStocks 점검 1 — Binance 토큰화 주식: 스팟(B 접미), 무기한, 분기물 존재 여부와 자본 구조.

사용자 지적: 현물·선물이 둘 다 USDT로 되니 같은 거래소에서 두 다리를 놓을 수 있지 않나.
그 전제(상품 존재, 계약 단위, 증거금 공유)를 원자료로 확인한다.
"""
import json
import urllib.request
from datetime import datetime, timezone

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'coin-bot/1.0'})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)

def d(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime('%Y-%m-%d')

spot = get('https://api.binance.com/api/v3/exchangeInfo')
bs = [s for s in spot['symbols'] if s['symbol'].endswith('BUSDT') and s['symbol'].endswith('BUSDT')]
# B 접미 = 토큰화 주식. 알파벳+ B + USDT 형태만 남긴다.
cand = [s for s in spot['symbols'] if s['symbol'].endswith('BUSDT')]
print('spot *BUSDT 심볼', len(cand))
for s in cand[:40]:
    print('  ', s['symbol'], s['baseAsset'], 'status', s['status'])

f = get('https://fapi.binance.com/fapi/v1/exchangeInfo')
tr = [s for s in f['symbols'] if s.get('contractType') == 'TRADIFI_PERPETUAL']
print()
print('TRADIFI 무기한', len(tr))
print('  B 접미 심볼이 선물에도 있나:',
      [s['symbol'] for s in f['symbols'] if s['symbol'].endswith('BUSDT')])
print('  계약 유형 분포', sorted({s['contractType'] for s in f['symbols']}))
q = [s for s in f['symbols'] if s.get('contractType') in ('CURRENT_QUARTER', 'NEXT_QUARTER')]
print('  분기물', [s['symbol'] for s in q])

print()
print('  TRADIFI 샘플 상세(마진자산, 최소 명목, 온보딩)')
for s in tr[:6]:
    filt = {x['filterType']: x for x in s['filters']}
    print(f"   {s['symbol']:14s} settle {s.get('marginAsset')} {d(s['onboardDate'])} "
          f"minNotional {filt.get('MIN_NOTIONAL', {}).get('notional')} "
          f"step {filt.get('LOT_SIZE', {}).get('stepSize')}")
