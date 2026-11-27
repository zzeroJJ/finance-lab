import shutil
import zipfile
from pathlib import Path

SRC = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/dist/v7/coin-frontier')
OUT = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/dist/coin-frontier.zip')

skip = {'__pycache__', '_check'}
files = [p for p in sorted(SRC.rglob('*'))
         if p.is_file() and not (set(p.relative_to(SRC).parts) & skip)]
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    for p in files:
        z.write(p, Path('coin-frontier') / p.relative_to(SRC))
print('파일', len(files), '크기', OUT.stat().st_size)

# 깨끗한 폴더에 풀어 검증
T = Path('/tmp/v7test')
if T.exists():
    shutil.rmtree(T)
T.mkdir()
with zipfile.ZipFile(OUT) as z:
    z.extractall(T)
print('풀림', len(list((T / 'coin-frontier').rglob('*'))))
