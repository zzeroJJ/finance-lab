"""coin-frontier v2 패키지를 만든다 (quant-frontier 규약에 맞춤).

v1과 차이:
  data/ -> cache/raw, output/ -> results, frontier.json -> results.json
  build.py + run.bat -> run.py (--doctor/--no-fetch/--check)
  요구 패키지 핀 고정, 자료 누락 사전 점검, Path(__file__)만 사용

입력: dist/coin-frontier (v1 스테이징)
출력: dist/v2/coin-frontier
"""
import shutil
from pathlib import Path

BASE = Path(__file__).resolve().parents[3]
SRC = BASE / 'dist' / 'coin-frontier'
DST = BASE / 'dist' / 'v2' / 'coin-frontier'

if DST.exists():
    shutil.rmtree(DST)
DST.mkdir(parents=True)

# 자료: data/ -> cache/raw/
shutil.copytree(SRC / 'data', DST / 'cache' / 'raw')
(SRC / 'data' / 'books').is_dir()

# 산출물: output/ -> results/
(DST / 'results' / 'extra').mkdir(parents=True)
shutil.copy2(SRC / 'output' / 'frontier.json', DST / 'results' / 'results.json')
shutil.copy2(SRC / 'output' / 'coin-frontier.html', DST / 'results' / 'coin-frontier.html')
for p in (SRC / 'output' / 'extra').glob('*.json'):
    shutil.copy2(p, DST / 'results' / 'extra' / p.name)

# measure.py 경로 패치
m = (SRC / 'measure.py').read_text(encoding='utf-8')
m = m.replace('"""C025 프론티어 측정 -> output/frontier.json.',
              '"""C025 프론티어 측정 -> results/results.json.')
m = m.replace('자료는 이 폴더의 data/ 만 읽는다. 실행: python measure.py',
              '자료는 이 폴더의 cache/raw/ 만 읽는다. 실행: python run.py')
old = "HERE = Path(__file__).resolve().parent\nDATA = HERE / 'data'\nOUT = HERE / 'output'\nOUT.mkdir(exist_ok=True)"
new = ("HERE = Path(__file__).resolve().parent\n"
       "DATA = HERE / 'cache' / 'raw'\n"
       "OUT = HERE / 'results'\n"
       "OUT.mkdir(parents=True, exist_ok=True)\n"
       "\n"
       "import manifest\n"
       "\n"
       "missing = manifest.missing(DATA)\n"
       "if missing:\n"
       "    print('자료가 빠졌습니다. cache/raw 아래에 있어야 할 파일:')\n"
       "    for rel in missing:\n"
       "        print('  ', rel)\n"
       "    raise SystemExit(2)")
assert old in m
m = m.replace(old, new)
m = m.replace("(OUT / 'frontier.json')", "(OUT / 'results.json')")
assert 'results.json' in m and "HERE / 'cache' / 'raw'" in m
(DST / 'measure.py').write_text(m, encoding='utf-8')

# gen_html.py 경로 패치
g = (SRC / 'gen_html.py').read_text(encoding='utf-8')
g = g.replace('"""frontier.json -> output/coin-frontier.html',
              '"""results.json -> results/coin-frontier.html')
g = g.replace("OUT = HERE / 'output'", "OUT = HERE / 'results'")
assert "(OUT / 'frontier.json')" in g or "(OUT / 'results.json')" in g
g = g.replace("(OUT / 'frontier.json')", "(OUT / 'results.json')")
assert "OUT = HERE / 'results'" in g
(DST / 'gen_html.py').write_text(g, encoding='utf-8')

print('골격 완료', DST)
for p in sorted(DST.rglob('*')):
    if p.is_file():
        print(' ', p.relative_to(DST), p.stat().st_size)
