"""coin-frontier 실행기.

  python run.py             자료 받기 -> R0131 재계산 -> measure -> weights -> charts -> gen_html
  python run.py --doctor    환경과 자료만 점검
  python run.py --no-fetch  내려받지 않고 지금 있는 자료만 쓴다(인터넷 없이 돌릴 때)
  python run.py --check     다시 계산해 results/results.json 과 비교만 한다(덮어쓰지 않음)

자료는 cache/raw/ 에서 읽고, 없으면 새로 받아 그 파일 뒤에 덧붙인다. 과거 값은 덮어쓰지 않는다.
내려받기가 실패하면 동봉 자료로 계속한다(끝 날짜가 그만큼 이르다).
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / 'cache' / 'raw'
RESULTS = HERE / 'results'
NEED_PY = (3, 11)
PKGS = [('pandas', 'pandas'), ('numpy', 'numpy')]


def _rel(p):
    try:
        return p.relative_to(HERE)
    except ValueError:
        return p


def step(msg):
    print(msg, flush=True)


def doctor():
    ok = True
    v = sys.version_info
    step(f'python {v.major}.{v.minor}.{v.micro} (필요 {NEED_PY[0]}.{NEED_PY[1]} 이상)')
    if (v.major, v.minor) < NEED_PY:
        step('  ! 파이썬이 낮습니다. 3.11 이상으로 돌려 주십시오.')
        ok = False
    for name, mod in PKGS:
        try:
            m = __import__(mod)
            step(f'{name} {getattr(m, "__version__", "?")}')
        except Exception as e:
            step(f'  ! {name} 없음 ({e.__class__.__name__}). pip install -r requirements.txt')
            ok = False
    import manifest
    miss = manifest.missing(DATA)
    step(f'자료 {len(manifest.FILES) - len(miss)}/{len(manifest.FILES)}개  위치 {_rel(DATA)}')
    for rel in miss:
        step(f'  ! 없음 {rel}')
    ok = ok and not miss
    step(f'결과 폴더 {_rel(RESULTS)} ' + ('있음' if RESULTS.is_dir() else '없음(실행하면 만든다)'))
    if (RESULTS / 'results.json').is_file():
        step('  results.json 있음')
    step('점검 통과' if ok else '점검 실패')
    return 0 if ok else 2


def guard_data():
    import manifest
    miss = manifest.missing(DATA)
    if miss:
        step('자료가 빠졌습니다. cache/raw 아래에 있어야 할 파일:')
        for rel in miss:
            step(f'    {rel}')
        step('zip을 풀 때 조용히 빠진 경우가 가장 흔합니다. 파일 개수를 세어 보십시오.')
        return False
    return True


def run_script(name, extra=()):
    step(f'== {name}')
    cmd = [sys.executable, str(HERE / name), *extra]
    r = subprocess.run(cmd, cwd=str(HERE))
    return r.returncode == 0


def check():
    if not guard_data():
        return 2
    ref = RESULTS / 'results.json'
    if not ref.is_file():
        step('results/results.json 이 없어 비교할 기준이 없습니다. 먼저 python run.py 를 돌리십시오.')
        return 2
    tmp = HERE / '_check'
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir()
    step('== measure.py (임시 폴더)')
    r = subprocess.run([sys.executable, str(HERE / 'measure.py'), '--out', str(tmp)],
                       cwd=str(HERE))
    if r.returncode != 0:
        step('재계산 실패. 위 트레이스백을 확인하십시오. 패키지 설치(python -m pip install -r requirements.txt)를 먼저 했는지 본다.')
        shutil.rmtree(tmp, ignore_errors=True)
        return 2
    a = json.loads(ref.read_text(encoding='utf-8'))
    b = json.loads((tmp / 'results.json').read_text(encoding='utf-8'))

    def walk(x, y, path=''):
        out = []
        if isinstance(x, dict) and isinstance(y, dict):
            for k in sorted(set(x) | set(y)):
                out += walk(x.get(k), y.get(k), f'{path}.{k}' if path else str(k))
        elif isinstance(x, list) and isinstance(y, list):
            if len(x) != len(y):
                out.append((path, f'길이 {len(x)} != {len(y)}'))
            else:
                for i, (p, q) in enumerate(zip(x, y)):
                    out += walk(p, q, f'{path}[{i}]')
        else:
            if x != y:
                out.append((path, f'{x} != {y}'))
        return out

    diffs = walk(a, b)
    rows = {r0['book']: r0 for r0 in b.get('rows', [])}
    step('')
    for r0 in b.get('rows', []):
        if r0['book'] not in ('R0131', 'C005', 'B0', 'B2'):
            continue
        step(f"{r0['book']:6s} {r0['years']:5.2f}y CAGR {r0['cagr'] * 100:7.2f}% "
             f"MDD {r0['mdd'] * 100:7.2f}%")
    step(f"프론티어 {b.get('frontier')}")
    step('')
    if diffs:
        step(f'차이 {len(diffs)}건 (앞 20건):')
        for p, m in diffs[:20]:
            step(f'  {p}: {m}')
        return 1
    step('results/results.json 과 같습니다. 차이 0건')
    return 0


def main(argv):
    flags = [a for a in argv[1:] if a.startswith('--')]
    unknown = [f for f in flags if f not in ('--doctor', '--no-fetch', '--fetch', '--check')]
    if unknown:
        step(f'모르는 옵션 {unknown}. 쓸 수 있는 것: --doctor --no-fetch --fetch --check')
        return 2
    if '--doctor' in flags:
        return doctor()
    if not guard_data():
        return 2
    if '--check' in flags:
        return check()
    if '--no-fetch' in flags:
        step('내려받지 않습니다. 지금 있는 자료로만 계산합니다.')
    else:
        step('== fetch.py (자료 새로 받기)')
        if not run_script('fetch.py'):
            step('  ! 내려받기가 끝까지 못 갔습니다. 있는 자료로 계속합니다.')
        if not run_script('sleeve.py'):
            step('  ! R0131 재계산 실패. 동봉 계열(cache/raw/r0131_daily.csv)로 계속합니다.')
    if not run_script('measure.py'):
        step('measure.py 실패. 위 메시지를 확인하십시오.')
        return 1
    if not run_script('weights.py'):
        step('weights.py 실패. results/results.json 은 만들어졌습니다.')
        return 1
    if not run_script('charts.py'):
        step('charts.py 실패. results/ 결과는 만들어졌습니다.')
        return 1
    if not run_script('gen_html.py'):
        step('gen_html.py 실패. results/results.json 은 만들어졌습니다.')
        return 1
    step('')
    step(f'완료. {_rel(RESULTS / "coin-frontier.html")} 을 브라우저로 연다.')
    step(f'      {_rel(HERE / "charts")} 의 png 3장, {_rel(RESULTS / "weights_latest.txt")} 도 같이 본다.')
    step(f'      최근 30일 포지션은 R0131 {_rel(RESULTS / "positions_30d.csv")}, '
         f'C032 {_rel(RESULTS / "positions_c032_30d.csv")}. 화면 표는 위 txt 에 있다.')
    step('      자료가 어디서 끝나는지는 위 txt 의 자료 끝 절에 있다(책마다 다르다).')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
