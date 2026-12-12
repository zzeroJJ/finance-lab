# v8 엔진 사본 (2026-12-09)

09:05 일일 회차가 실제로 돌리는 엔진의 저장소 사본이다. 그 전까지 이 코드는
`/home/rakazo/tmp/cf_v8/coin-frontier/` 한 벌에만 있었고, 그 폴더는 git 저장소가 아니라
`rg "def sync_kl"`로 저장소 어디에서도 잡히지 않았다. 2026-12-08에 이 컴퓨터가 한 번
내려간 일이 있어 디스크 한 벌 의존을 끊으려고 옮겼다.

## 원본

- 원본 경로: `/home/rakazo/tmp/cf_v8/coin-frontier/`
- 옮긴 시각: 2026-12-09 09:18 KST
- 옮긴 방법: `cp -p` 후 `sha256sum` 11개 전수 대조, 전부 일치
- 옮기지 않은 것: `cache/`(180M, 원자료), `results/`, `results.bak-20261201-pre/`, `charts/`,
  `__pycache__/`, `sleeve.py.bak-*` 세 개. 자료와 산출물은 저장소에 넣지 않는다.

## 해시 (이 커밋 시점)

| 파일 | sha256 | 줄 |
|---|---|---|
| charts.py | 15600768676e991cd0f7d981bcefd8776c6d2b2af74738747dda3badd971a12b | 87 |
| config.py | 2f4b4f4f26e74b4bff5f5b2ceeaebbedd4cdd00f4b56f9164a16bc74c757c6e7 | 35 |
| fetch.py | 6c38ce4ad248174983aa545349846d2f513971dde05f22fb6eec5740c7c00931 | 392 |
| gen_html.py | 7bdd7f6d9356114066f6d0390c51bd949d537b3178c33ec5871f3156844d94b0 | 460 |
| manifest.py | ca5e45dde0e689c42298adfe7394bc12fb61cf9c00d80942ebe8e3eafdb73fb1 | 29 |
| measure.py | a73c3e8975ff481d4468681bf0d9a971ba14d9ab49b6206026ff49336e4e2713 | 270 |
| run.py | 7665797cf569e4052eb879af97f6874001cf224497fd5b91e12e62739db348c1 | 179 |
| sleeve.py | fe36c3328c39b9508342967573711d8edcec967c8fa5519a822902bdb191b12d | 248 |
| weights.py | 98bc8db6a699673266b1042420e4ec8b38def6d0ae1ac6d6fd48fd45dffb717c | 368 |
| README.md | 22cda813a69501e3a589bd6d08ec5986415a5f5a211627054f1f0b911a93d3c6 | 107 |
| requirements.txt | f3b0aaa7ff292f56a17d85045bad35ab43f1fec21aa528fceba2430364e3016a | 3 |

`fetch.py`는 2026-12-09 09:15에 고친 판이다(sync_kl 오늘 봉 제거, append_rows 날짜 키 오늘 이상 행 제거).
`sleeve.py`는 2026-12-08 23:00 판이다(인쇄를 `패널 N행 ... (달력 M일)`, summary에 `panel_rows`).

## 규약

- 경로는 전부 `Path(__file__)` 기준이다. 어느 폴더에서 불러도 되고 공용 폴더를 보지 않는다.
- 자료는 원본 폴더의 `cache/raw/`에 있다. 이 사본만으로는 돌지 않는다(`run.py --no-fetch`도 자료가 필요하다).
- 고칠 때는 이 폴더에서 고치고 `python3 engine_sync.py --push`로 실행 폴더에 내린다.
  실행 폴더에서 급히 고친 날은 `--check`로 드리프트를 보고 `--pull`로 이 폴더에 가져와 커밋한다.
- `projects/coin/code/fetch.py`(22줄)는 업비트·빗썸 원화 시세를 받던 옛 v1이다. 이 엔진과 무관하니 헷갈리지 말 것.

## 2026-12-11 이동 (실행 폴더 -> 저장소)

- 옮긴 시각: 2026-12-11 22:58 KST
- 무엇: 코드는 `/home/rakazo/tmp/cf_v8/coin-frontier` 에서 이 폴더로 왔다(이미 12-09 사본이 있던 자리). 자료 `cache/`(180M)·`results/`·`charts/` 는 `/home/rakazo/coin-frontier-data/` 로 나가고, 이 폴더에 그 셋을 가리키는 심링크를 두었다.
- 코드 수정 없음: 모든 경로가 `Path(__file__).resolve().parent` 기준이라 심링크만으로 그대로 돈다. 7개 모듈 손대지 않았다.
- 옛 경로: 이 폴더를 가리키는 심링크로 남겼다(로컬 전용, 커밋 안 함).
- 검증: `run.py --no-fetch` 산출물 md5 20개가 이동 전과 완전 일치(코드 9 + computed 4 + results 8 중 중복 제외 20행 diff 0). `export_board.py` 가 낸 보드 여섯 파일 md5도 일치. `tools/check_board_contract.py coin` FAIL 0 NOTE 1(C032 40일, 이동 전과 같음).
- `.gitignore`: 심링크는 git 이 디렉터리로 안 봐서 `cache/` 같은 슬래시 패턴에 안 걸린다. 슬래시를 뺀 `cache`·`results`·`charts` 로 바꿨다.
- `engine_sync.py`: 두 벌 대조 도구에서 자료 링크 점검 도구로 바꿨다. `--check` 가 `cache`·`results`·`charts` 심링크가 저장소 밖을 가리키는지 보고, 어긋나면 exit 3.

## 옵션 자료 (2026-12-13 신설)

- `fetch_opt.py`: Deribit 공개 API(키 없음)에서 DVOL 일별 OHLC 와 옵션 체인 스냅숏을 받는다.
- `cache/raw/btc_dvol_daily.csv`: 2021-03-24 ~ 2026-12-12, 2,090행. 한 호출에 1000행까지만 주므로 해마다 끊어 부른다.
- `cache/raw/opt_chain/YYYY-MM-DD.csv`: 하루 한 장. mark_iv·mark_price·미결제약정·거래량.
- 스큐와 기간구조는 과거 공개 이력이 없다. 체인 스냅숏을 오늘부터 쌓아야 나중에 잴 수 있다.
