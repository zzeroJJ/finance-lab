import csv, sys
from pathlib import Path
B = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/projects/coin/knowledge/board')
HDR = {
 'weights_latest.csv': ['decision_date','asof','applies_from','book','name','leverage','gross','net','BTC_spot','BTC_perp','ETH_spot','alt_sleeve','cash'],
 'weights_monthly.csv': ['decision_date','asof','applies_from','book','name','leverage','gross','net','BTC_spot','BTC_perp','ETH_spot','alt_sleeve','cash'],
 'equity_daily.csv': ['date','B0','B1','B2','R0131','C032'],
 'sleeve_latest.csv': ['date','book','ticker','side','w_book'],
 'frontier.csv': ['book','name','kind','cagr','mdd','calmar','start','end','n_days'],
}
for f, h in HDR.items():
    p = B / f
    rows = list(csv.reader(open(p, encoding='utf-8')))
    head, body = rows[0], rows[1:]
    hdr_ok = head == h
    blanks = sum(1 for r in body for c in r if c.strip() == '')
    ragged = sum(1 for r in body if len(r) != len(head))
    first = body[0][0] if body else ''
    last = body[-1][0] if body else ''
    print(f'{f:22s} hdr={"OK" if hdr_ok else "BAD"} rows={len(body)} blank={blanks} ragged={ragged} first={first} last={last}')
    if not hdr_ok:
        print('   head:', head)
w = list(csv.DictReader(open(B/'weights_latest.csv', encoding='utf-8')))
print('decision_date', sorted({r['decision_date'] for r in w}), 'asof', sorted({r['asof'] for r in w}))
m = list(csv.DictReader(open(B/'weights_monthly.csv', encoding='utf-8')))
print('monthly dates', sorted({r['decision_date'] for r in m}))
