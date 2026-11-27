"""coin-frontier v6 zip을 만든다(2026-11-27).

입력: dist/v6/coin-frontier (스테이징)
출력: dist/coin-frontier.zip
"""
import hashlib
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent          # log/coin-bot
HOME = HERE.parents[2]                          # 봇 홈
SRC = HOME / 'dist' / 'v6' / 'coin-frontier'
OUT = HOME / 'dist' / 'coin-frontier.zip'

SKIP_DIR = {'__pycache__', '_check', '.venv'}
SKIP_SUF = {'.pyc', '.pyo'}

if OUT.exists():
    OUT.unlink()
n = 0
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in sorted(SRC.rglob('*')):
        rel = p.relative_to(SRC)
        if any(part in SKIP_DIR for part in rel.parts):
            continue
        if p.suffix in SKIP_SUF:
            continue
        if p.is_dir():
            z.writestr('coin-frontier/' + rel.as_posix() + '/', '')
            continue
        z.write(p, 'coin-frontier/' + rel.as_posix())
        n += 1

raw = len([p for p in (SRC / 'cache' / 'raw').rglob('*') if p.is_file()])
print(f'zip {OUT} {OUT.stat().st_size} bytes, 파일 {n}개, 자료 {raw}개')
print('md5', hashlib.md5(OUT.read_bytes()).hexdigest())
