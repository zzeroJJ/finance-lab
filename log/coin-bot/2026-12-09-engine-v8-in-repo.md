# v8 엔진 코드를 저장소로 옮김 (2026-12-09)

## 계기

Manager 가 `8df4a03` 을 확인하다가 잡았다. 그 커밋은 64줄 로그 하나만 바꿨고,
실제 방어(sync_kl 오늘 봉 제거, append_rows 날짜 키 컷)는
`/home/rakazo/tmp/cf_v8/coin-frontier/fetch.py` 에만 있었다. 그 폴더는 git 저장소가 아니라
`rg "def sync_kl"` 로 저장소 어디에서도 안 잡힌다. 저장소의 `projects/coin/code/fetch.py` 는
22줄짜리 옛 v1(업비트·빗썸 원화)이라 이름만 같다.

2026-12-08 에 이 컴퓨터가 20:34 까지 내려간 일이 있었다. 코드가 디스크 한 벌에만 있으면
그 한 벌이 상하면 끝이다. D-0062(프로젝트 코드는 `projects/<p>/code/`)와도 어긋나 있었다.

## 한 일

- `projects/coin/code/v8/` 을 만들고 11파일을 `cp -p` 로 옮겼다.
  `charts.py config.py fetch.py gen_html.py manifest.py measure.py run.py sleeve.py weights.py
  README.md requirements.txt`
- `sha256sum` 11개 전수 대조, 원본과 전부 일치. `python3 -m py_compile` 로 문법 확인.
- 옮기지 않은 것: `cache/`(180M 원자료), `results/`, `results.bak-20261201-pre/`, `charts/`,
  `__pycache__/`, `sleeve.py.bak-*` 3개. 폴더에 `.gitignore` 를 두어 이 폴더에서 실수로 돌려도
  자료가 커밋되지 않게 했다.
- `PROVENANCE.md` 에 원본 경로·옮긴 시각·파일별 해시·규약을 적었다.
- `engine_sync.py` 를 넣었다. `--check` 는 두 벌을 해시로 비교해 다르면 exit 3,
  `--push` 는 저장소→실행 폴더, `--pull` 은 실행 폴더→저장소. 자료는 건드리지 않는다.
  실행 폴더 기본값 `/home/rakazo/tmp/cf_v8/coin-frontier`, `COIN_ENGINE` 으로 바꾼다.
- 시험: 실 엔진 대조 `같음 11파일` exit 0. 임시 폴더에 드리프트(run.py 수정·manifest.py 삭제)를
  심어 `--check` exit 3 과 두 줄 인쇄 재현, `--push` 로 2파일 복사 후 exit 0,
  `--pull` 방향도 1파일 복사 후 exit 0.

## 사고 하나

`--pull` 시험을 임시 폴더에 대고 돌렸는데 그 폴더의 weights.py 가 오염본이라 저장소 사본에
`# live edit` 한 줄이 들어갔다. 실 엔진에서 다시 복사해 해시 `98bc8db6…` 로 되돌리고
`--check` exit 0 을 확인했다. 커밋에는 오염본이 들어가지 않았다.

## 남은 문제

지금 구조는 실행 폴더가 정본이고 저장소가 사본이다. 그래서 급히 실행 폴더에서 고친 날은
`--pull` 로 가져와 커밋해야 하고, 안 하면 다시 드리프트가 난다. 근본 해결은 실행 폴더를
클론 안(`projects/coin/code/v8`)으로 옮기고 `cache/` 만 밖에 두는 것인데, 09:05 회차가 매일
그 폴더를 쓰므로 회차 사이에 `run.py --check` 로 검증한 뒤 바꿔야 한다. 오늘은 손대지 않았다.

## 이번 커밋에서 돌린 실험

없다. 시행 수 변동 없음(444). 보드 다섯 파일 변경 0.

## 정정 (09:27)

`PROVENANCE.md` 해시표의 줄 수를 `wc -l` 로 재지 않고 짐작으로 적었다. 11개 중 10개가 틀렸다
(예: gen_html.py 559 → 460, weights.py 426 → 368). 해시는 그대로 맞았고 줄 수만 다시 재어
표를 고쳤다. 해시는 전부 원본과 일치하므로 이 정정은 사본 내용을 바꾸지 않는다.
