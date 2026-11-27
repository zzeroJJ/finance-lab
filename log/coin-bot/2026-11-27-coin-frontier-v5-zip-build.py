"""coin-frontier v5 zip을 만든다(2026-11-27 13:3x).

입력: dist/v5/coin-frontier (스테이징)
출력: dist/coin-frontier.zip

v4 대비 바뀐 것은 화면 표시뿐이다.
  1) 성과표·비중 장부·--check 화면은 R0131·C005·B0(BTC 매수보유)·B2(ETH 매수보유) 네 줄.
  2) 자산곡선 차트는 같은 네 개, 낙폭 차트는 R0131·C005 두 개.
  3) weights.py 가 최근 1년 포지션 이력(목표 변경일)을 찍고 results/positions_R0131_1y.csv 를 쓴다.
계산·판정·등급은 그대로다. results.json 과 coin-frontier.html 은 v4와 바이트 단위로 같아야 한다.

경로는 이 파일 기준으로만 잡는다(D-0062: 클론 절대경로 금지).
"""
import hashlib
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent          # log/coin-bot
HOME = HERE.parents[2]                          # 봇 홈(dist 가 있는 자리)
SRC = HOME / 'dist' / 'v5' / 'coin-frontier'
OUT = HOME / 'dist' / 'coin-frontier.zip'

SKIP_DIR = {'__pycache__', '.venv', '_check'}
SKIP_EXT = {'.pyc', '.pyo'}

if OUT.exists():
    OUT.unlink()

n = 0
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    for p in sorted(SRC.rglob('*')):
        rel = p.relative_to(SRC)
        if any(part in SKIP_DIR for part in rel.parts) or p.suffix in SKIP_EXT:
            continue
        if p.is_dir():
            z.writestr('coin-frontier/' + rel.as_posix() + '/', '')
        else:
            z.write(p, 'coin-frontier/' + rel.as_posix())
            n += 1

raw = len([p for p in (SRC / 'cache' / 'raw').rglob('*') if p.is_file()])
print(f'zip {OUT} {OUT.stat().st_size} bytes, 파일 {n}개, 자료 {raw}개')
print('md5', hashlib.md5(OUT.read_bytes()).hexdigest())
