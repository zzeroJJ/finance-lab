"""coin-frontier v7 zip (2026-11-27).

v6 대비
  1) R0131 알트 슬리브를 상하위 4종목으로 (YJK 지시, C029 측정값 50.01%/−20.52%)
  2) 최근 30일 포지션 표: 날짜 BTC 알트 롱 숏 (종목 옆 책대비 %)
  3) fetch.py: run.py 가 기본으로 자료를 새로 받는다. 실패하면 동봉 자료로 계속
  4) sleeve.py: 원자료에서 R0131 을 다시 계산(패널이 짧으면 보유 목록만)
"""
import hashlib
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[2]
SRC = HOME / 'dist' / 'v7' / 'coin-frontier'
OUT = HOME / 'dist' / 'coin-frontier.zip'

SKIP_DIRS = {'__pycache__', '_check', '.venv'}
SKIP_SUFFIX = {'.pyc'}

if OUT.exists():
    OUT.unlink()
n = 0
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    for p in sorted(SRC.rglob('*')):
        if p.is_dir():
            continue
        rel = p.relative_to(SRC)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if p.suffix in SKIP_SUFFIX:
            continue
        if rel.as_posix().startswith('cache/computed/'):
            continue
        z.write(p, 'coin-frontier/' + rel.as_posix())
        n += 1

raw = len([p for p in (SRC / 'cache' / 'raw').rglob('*') if p.is_file()])
print(f'zip {OUT.name} {OUT.stat().st_size:,} bytes, 파일 {n}개, 자료 {raw}개')
print('md5', hashlib.md5(OUT.read_bytes()).hexdigest())
