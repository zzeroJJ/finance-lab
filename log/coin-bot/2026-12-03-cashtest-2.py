import importlib.util, shutil, sys
from pathlib import Path

REPO = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab')
CODE = REPO / 'projects/coin/code/export_board.py'
BOARD = REPO / 'projects/coin/knowledge/board'
ENG = Path('/home/rakazo/tmp/cf_v8/coin-frontier')
TMP = Path('/home/rakazo/cashtest2')
if TMP.exists():
    shutil.rmtree(TMP)
(TMP / 'out').mkdir(parents=True)
(TMP / 'raw').mkdir()
for f in ('spot_btcusdt_binance_1d.csv', 'spot_ethusdt_binance_1d.csv',
          'cash_DTB3.csv', 'r0131_daily.csv', 'btc_difficulty.csv'):
    shutil.copy2(ENG / 'cache/raw' / f, TMP / 'raw' / f)
for f in sorted(BOARD.glob('*.csv')):
    shutil.copy2(f, TMP / 'out' / f.name)

# 시나리오 B: 보드는 B1 12-01 까지 나가 있는데, 이번 실행은 FRED 도 없고
# 재무부 파일도 11-30 에서 멈춤 => B1 이 11-30 으로 역행하려는 상황
spec = importlib.util.spec_from_file_location('eb', CODE)
eb = importlib.util.module_from_spec(spec)
sys.modules['eb'] = eb
spec.loader.exec_module(eb)
eb.OUT = TMP / 'out'

sys.argv = ['export_board.py', '--results', str(ENG / 'results'),
            '--raw', str(TMP / 'raw')]
eb.main()

lines = (TMP / 'out' / 'equity_daily.csv').read_text().strip().split('\n')
print('--- 기록된 equity 마지막 3행 ---')
for t in lines[-3:]:
    print(t)
