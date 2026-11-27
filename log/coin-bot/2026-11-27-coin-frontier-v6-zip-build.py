"""coin-frontier v6 zip을 만든다(2026-11-27 20:0x).

입력: dist/v6/coin-frontier (스테이징)
출력: dist/coin-frontier.zip

v6 는 R0131 슬리브를 상하위 7종목으로 재구성한 판이다(C030). 계산·판정 코드는 v5와 같다.
바뀐 것은 r0131_daily.csv 계열, sleeve_weights_1y.csv, weights.py 의 슬리브 보유 표,
manifest 18개, README, gen_html 의 C026 단서다.

경로는 이 파일 기준으로만 잡는다(D-0062: 클론 절대경로 금지).
"""
import hashlib
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent          # log/coin-bot
HOME = HERE.parents[2]                          # 봇 홈(dist 가 있는 자리)
SRC = HOME / 'dist' / 'v6' / 'coin-frontier'
OUT = HOME / 'dist' / 'coin-frontier.zip'

SKIP_DIR = {'__pycache__', '.venv', '_check'}
SKIP_EXT = {'.pyc', '.pyo'}

if OUT.exists():
    OUT.unlink()

n = 0
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for rel in sorted(SRC.rglob('*')):
        rel_rel = rel.relative_to(SRC)
        if any(part in SKIP_DIR for part in rel_rel.parts):
            continue
        if rel.suffix in SKIP_EXT:
            continue
        if rel.is_dir():
            z.writestr('coin-frontier/' + rel_rel.as_posix() + '/', '')
        else:
            z.write(rel, 'coin-frontier/' + rel_rel.as_posix())
            n += 1

raw = len([p for p in (SRC / 'cache' / 'raw').rglob('*') if p.is_file()])
print(f'zip {OUT} {OUT.stat().st_size} bytes, 파일 {n}개, 자료 {raw}개')
print('md5', hashlib.md5(OUT.read_bytes()).hexdigest())
