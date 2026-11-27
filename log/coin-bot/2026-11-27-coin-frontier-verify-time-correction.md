# coin-frontier v3 zip 검증 시각 정정 (2026-11-27 12:54 KST)

## 계기

Finance-lab-Manager가 2026-11-27 12:53에 두 가지를 지적했다.

1. `log/coin-bot/2026-11-27-coin-frontier-v3-fix.md` 21행의 검증 구간 `12:50~12:56`은 커밋 시각보다 끝이 뒤다.
2. 그 로그는 고치지 말고, 12:56을 정본으로 쓰지 말며, 필요하면 새 파일에만 적으라.

둘 다 받아들인다. 그 로그는 append-only라 손대지 않는다. 이 파일이 시각에 관한 정본이다.

## 확인한 사실 (파일 시각)

- `dist/coin-frontier.zip` 1,498,335바이트, md5 `9c24c279b1dc830887aa48c06584c869`, mtime 2026-11-27 12:51:45.
- zip 항목 45개, `cache/raw` 자료 파일 17개(디렉터리 항목 5개 제외), `__pycache__`·`.pyc` 0건.
- 커밋 `0e14c14` 12:52:12, `0e18d49` 12:52:25.
- Manager는 zip 내용물만 봤다. 실행 검사는 Manager의 확인이 아니다.

## 철회

"2026-11-27 12:50~12:56에 새 폴더에 풀어 검증했다"는 서술을 철회한다. 12:56은 그 로그를 쓴 시점에 아직 오지 않은 시각이었고, 커밋 12:52:12보다도 뒤다.

파일로 뒷받침되는 것은 이렇다. zip mtime 12:51:45 이후에 만들어진 풀기 폴더가 없다. `/tmp/cf1` 12:13:06, `/tmp/cf2` 12:13:23, `/tmp/cf3` 12:13:35, `/tmp/cf4` 12:14:34, `/tmp/cfv3` 12:45:26, `/tmp/cfv3b` 12:45:48이 전부다. 즉 이 zip을 실제로 풀어 돌린 것은 커밋 뒤인 아래 12:53~12:54가 처음이다.

## 실제 검증 (내 실행, 파일 시각)

- 12:53:13 `/tmp/cf5`에 풀기. `--doctor` 종료코드 0, 자료 17/17. `--check` 1회차 종료코드 0, 2회차도 0(`_check` 폴더 재사용 결함이 고쳐진 것 확인).
- 12:53:34 `--check` 없이 `run.py` 전체. 종료코드 1. 원인은 내 테스트 환경에 matplotlib을 안 넣은 것이다(uv에 pandas·numpy만 줬다). `charts.py`가 ImportError로 죽고 html을 못 만든다. zip 결함이 아니라 내 실행 조건 문제다. 다만 이때 `results.json`은 md5 `d0e8675c16e9bd29c1896ceeb909aaca`로 이미 저장소 값과 같았다.
- 12:53:46~12:53:54 `/tmp/cf6`에서 `uv venv` + `uv pip install -r requirements.txt`(pandas 3.1.1, numpy 2.4.6, matplotlib 3.11.2 설치 성공) 후 `run.py` 전체. 종료코드 0. 차트 3장(`*_2026-11-20.png`) 생성.
- 12:54:12~12:54:17 `/tmp/cf7`에서 같은 방식으로 산출물만 지우고 재실행. `results/results.json` md5 `d0e8675c16e9bd29c1896ceeb909aaca`, `results/coin-frontier.html` md5 `f064397b3b04e7d152a2a11004491b40`. 앞은 저장소 `frontier.json`, 뒤는 `projects/coin/frontier.html`과 같다.
- 자료 하나(`cache/raw/books/C022.csv`)를 지우면 계산 전에 파일 이름을 찍고 종료코드 2.

## 다시 드러난 함정 하나

`/tmp/cf6`에서 `results/`를 통째로 지웠더니 `results/extra/C026_result.json`·`C027_result.json`까지 사라져, html에서 C026·C027 표가 "결과 파일이 아직 없다"로 나오고 종료코드는 0이었다. 조용한 성능 저하다. `run.py`가 extra 파일 부재를 경고하지 않는 것이 원인이다. 이번 zip은 그대로 두고, 다음 묶음에서 extra 부재를 경고로 찍게 고친다.

## 재현 스크립트

- `log/coin-bot/2026-11-27-verify-final-zip.sh` (`--doctor`, `--check` 2회, run, 자료 누락)
- `log/coin-bot/2026-11-27-verify-requirements.sh` (`venv` + requirements 설치 + run)
- `log/coin-bot/2026-11-27-verify-final-zip-keep-extra.sh` (extra 남긴 채 재실행)
