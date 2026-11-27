"""coin-frontier v3 zip을 만든다(2026-11-27 12:50 재생성판).

입력: dist/v3/coin-frontier (스테이징)
출력: dist/coin-frontier.zip

v3 첫 zip과 차이 둘:
  1) __pycache__/ 와 *.pyc 를 넣지 않는다(첫 zip에는 manifest.cpython-311.pyc 가 딸려 나갔다).
  2) run.py --check 가 임시 폴더 _check 를 지우지 못해 두 번째 실행에서 FileExistsError 로 죽던 것을
     shutil.rmtree 로 고친 판을 담는다.

경로는 이 파일 기준으로만 잡는다(D-0062: 클론 절대경로 금지).
"""
import hashlib
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent          # log/coin-bot
BASE = HERE.parents[1]                          # 저장소 루트
HOME = HERE.parents[2]                          # 봇 홈(dist 가 있는 자리)
SRC = HOME / 'dist' / 'v3' / 'coin-frontier'
OUT = HOME / 'dist' / 'coin-frontier.zip'

SKIP_DIR = {'__pycache__', '_check', '.pytest_cache'}
SKIP_SUF = {'.pyc', '.pyo'}

if not SRC.is_dir():
    raise SystemExit(f'스테이징 폴더가 없습니다: {SRC}')

if OUT.exists():
    OUT.unlink()

n = 0
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    for p in sorted(SRC.rglob('*')):
        rel = p.relative_to(SRC)
        if any(part in SKIP_DIR for part in rel.parts):
            continue
        if p.suffix in SKIP_SUF:
            continue
        if p.is_dir():
            z.writestr('coin-frontier/' + rel.as_posix() + '/', '')
        else:
            z.write(p, 'coin-frontier/' + rel.as_posix())
            n += 1

raw = len([p for p in (SRC / 'cache' / 'raw').rglob('*') if p.is_file()])
print(f'zip {OUT} {OUT.stat().st_size} bytes, 파일 {n}개, 자료 {raw}개')
print('md5', hashlib.md5(OUT.read_bytes()).hexdigest())
