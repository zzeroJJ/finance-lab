import importlib.util, shutil, sys
from pathlib import Path

REPO = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab')
CODE = REPO / 'projects/coin/code/export_board.py'
BOARD = REPO / 'projects/coin/knowledge/board'
ENG = Path('/home/rakazo/tmp/cf_v8/coin-frontier')
TMP = Path('/home/rakazo/cashtest')
if TMP.exists():
    shutil.rmtree(TMP)
(TMP / 'out').mkdir(parents=True)
(TMP / 'raw').mkdir()

for f in ('spot_btcusdt_binance_1d.csv', 'spot_ethusdt_binance_1d.csv',
          'cash_DTB3.csv', 'r0131_daily.csv', 'btc_difficulty.csv'):
    shutil.copy2(ENG / 'cache/raw' / f, TMP / 'raw' / f)
for f in sorted(BOARD.glob('*.csv')):
    shutil.copy2(f, TMP / 'out' / f.name)

cash = TMP / 'raw' / 'cash_DTB3.csv'
lines = cash.read_text().rstrip('\n').split('\n')
print('cash 마지막 3줄:', lines[-3:])
lines.append('2026-12-01,4.30')
cash.write_text('\n'.join(lines) + '\n')

spec = importlib.util.spec_from_file_location('eb', CODE)
eb = importlib.util.module_from_spec(spec)
sys.modules['eb'] = eb
spec.loader.exec_module(eb)
eb.OUT = TMP / 'out'

sys.argv = ['export_board.py', '--results', str(ENG / 'results'),
            '--raw', str(TMP / 'raw'),
            '--cash-alt', '/home/rakazo/shared/finance-lab-data/raw/dtb3_fred.csv']
eb.main()

eq = (TMP / 'out' / 'equity_daily.csv').read_text().strip().split('\n')
print('--- 생성 equity 마지막 3행 ---')
for t in eq[-3:]:
    print(t)
print('머리글:', eq[0])
fr = (TMP / 'out' / 'frontier.csv').read_text().strip().split('\n')
print('frontier B1:', fr[2])
