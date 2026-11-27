"""sleeve.py 사본을 /tmp/slv 에 만들어 RAW/OUT 만 바꾼다. CUT 환경변수로 패널을 자를 수 있게 한다."""
import os
import shutil
from pathlib import Path

SRC = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/dist/v7/coin-frontier')
T = Path('/tmp/slv')
if T.exists():
    shutil.rmtree(T)
T.mkdir()
(T / 'out').mkdir()

for f in ('config.py',):
    shutil.copy(SRC / f, T / f)

s = (SRC / 'sleeve.py').read_text(encoding='utf-8')
s = s.replace("RAW = HERE / 'cache' / 'raw'", "RAW = Path('/tmp/um_merged')")
s = s.replace("OUT = HERE / 'cache' / 'computed'", "OUT = Path('/tmp/slv/out')")
s = s.replace("""def main():
    P = panels()""", """def main():
    P = panels()
    cut = os.environ.get('CUT')
    if cut:
        m = P['close'].index <= pd.Timestamp(cut)
        P['close'] = P['close'].loc[m]
        P['qv'] = P['qv'].loc[m]
        P['fund'] = P['fund'].loc[m]
        print('패널을', cut, '에서 자름')""")
s = s.replace('import json\nimport re\nimport sys',
              'import json\nimport os\nimport re\nimport sys', 1)
if 'import os' not in s.split('def step')[0]:
    s = s.replace('from pathlib import Path\n', 'import os\nfrom pathlib import Path\n', 1)
(T / 'sleeve.py').write_text(s, encoding='utf-8')
print('만듦', T / 'sleeve.py', 'os import:', 'import os' in s)
