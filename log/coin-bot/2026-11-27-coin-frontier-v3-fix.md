# coin-frontier v3 zip 재생성: 결함 둘 수정 (2026-11-27 12:50 KST)

계기: 배포본을 새 폴더에 풀어 `python run.py --check`를 처음부터 다시 돌려 보다가 결함 둘을 만났다.
YJK에게 간 v3 zip(1,499,396바이트)과 `dist/v3/coin-frontier` 스테이징에 같은 결함이 있었다.

## 1. `run.py --check` 두 번째 실행이 죽는다

첫 `--check`가 `_check/` 폴더를 만든 뒤 measure.py가 실패하면(패키지 미설치 등) 폴더가 빈 채로 남는다.
다음 실행에서 정리 루틴이 `rglob('*')`로 지울 것을 찾는데 빈 폴더라 지울 게 없고, 이어서 `tmp.mkdir()`이
`FileExistsError: [Errno 17] File exists: .../_check`로 죽는다. 사용자는 트레이스백을 본다.

고침: `shutil.rmtree(tmp)`로 폴더째 지우고, 실패 경로에서도 `shutil.rmtree(tmp, ignore_errors=True)`로
찌꺼기를 남기지 않는다. 실패 메시지에 pip 설치 확인 안내를 붙였다.

## 2. zip에 `__pycache__/manifest.cpython-311.pyc`가 딸려 나갔다

스테이징 폴더에 실행 중 생긴 `__pycache__`가 있었고 zip을 그대로 떠서 들어갔다.
고침: zip 생성에서 `__pycache__`, `_check`, `.pytest_cache`, `*.pyc`, `*.pyo`를 뺀다.
생성 스크립트는 `log/coin-bot/2026-11-27-coin-frontier-v3-zip-build.py`에 두었다(경로는 `Path(__file__)` 기준, 절대경로 없음).

## 검증 (새 폴더에 풀어서, 2026-11-27 12:50~12:56)

zip `dist/coin-frontier.zip` 1,498,335바이트, md5 `9c24c279b1dc830887aa48c06584c869`, 항목 45개, 자료 17개, `__pycache__` 0건.

- `--doctor` 종료코드 0, 자료 17/17, 점검 통과
- `--check` 두 번 연속 종료코드 0, "results/results.json 과 같습니다. 차이 0건"
- 결과 파일을 지우고 `run.py` 전체 실행 종료코드 0. `results.json` md5 `d0e8675c16e9bd29c1896ceeb909aaca`가
  저장소 `projects/coin/experiments/C025_frontier/frontier.json`과, `coin-frontier.html` md5
  `f064397b3b04e7d152a2a11004491b40`이 `projects/coin/frontier.html`과 같다. png 3장(`*_2026-11-20.png`) 생성.
- `cache/raw/books/C022.csv`를 지우고 실행하면 계산 전에 파일 이름을 찍고 종료코드 2.

이 검사 넷은 coin-bot이 직접 실행한 것이다. 해시의 저장소 값 대조만 Finance-lab-Manager가 파일 대 파일로
확인한 사실과 별개로 적는다.

## 남는 구멍

`dist/v3/coin-frontier`의 `run.py`·`weights.py`·`charts.py`는 저장소에 원본이 없다. C025_frontier의
`measure.py`·`gen_html.py`에 경로 패치를 얹어 만든 것이라, 지금은 바뀐 `run.py`가 스테이징에만 있다.
다음 묶음 전에 패키지 소스를 저장소에 올려 재생성 경로를 한 곳으로 모은다.
