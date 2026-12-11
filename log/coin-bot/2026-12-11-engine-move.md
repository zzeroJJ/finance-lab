# 코인 엔진 실행 폴더 이동 (2026-12-11 22:56~23:02 KST)

## 왜

엔진이 `/home/rakazo/tmp/cf_v8/coin-frontier` 한 벌에만 있었다. 12-09에 코드 사본을 클론
`projects/coin/code/v8`에 두고 `engine_sync.py --check`로 매일 대조했지만, 실제로 도는 코드는
/tmp 쪽이었고 그 폴더는 저장소가 아니었다. 12-08에 컴퓨터가 한 번 내려간 뒤로 /tmp 의존을
끊는 것이 남은 일이었다.

## 무엇

- 코드: `/home/rakazo/tmp/cf_v8/coin-frontier` -> `/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/projects/coin/code/v8`.
  7개 모듈을 **한 줄도 고치지 않았다**. 경로가 전부 `Path(__file__).resolve().parent` 기준이라
  폴더만 옮기면 그대로 돈다.
- 자료: `cache/`(180M), `results/`, `charts/`, `results.bak-20261201-pre/`, `sleeve.py.bak-*` 두 개를
  `/home/rakazo/coin-frontier-data/`로 옮겼다(백업 갈래는 `archive/`).
- 엔진 폴더의 `cache`·`results`·`charts`는 위 세 곳을 가리키는 심링크다.
- 옛 경로 `/home/rakazo/tmp/cf_v8/coin-frontier`는 엔진 폴더를 가리키는 심링크로 남겼다
  (한 회차 안전망, 저장소에 안 넣는다).

## 검증

| 무엇 | 결과 |
|---|---|
| `run.py --no-fetch` 산출물 md5(코드 9 + computed 4 + results 8) | 이동 전과 diff 0. 22:58~23:00 실행 |
| `export_board.py` 보드 여섯 파일 md5 | 이동 전과 완전 일치 |
| `tools/check_board_contract.py coin` | FAIL 0, NOTE 1(C032 40일, 이동 전과 같음) |
| `engine_sync.py --check` | 같음 11파일, 자료 링크 3/3 |
| 심링크 쓰기 시험 | 엔진 폴더 `cache/raw`에 만든 파일이 `/home/rakazo/coin-frontier-data/cache/raw`에 생김 |

이동 전 보드 해시(2026-12-10 결정일, 커밋 2403e4f):

    97d0022f69ad144ee2b0c17e86d607b3  books.csv
    7b2b2c8a3bfd63dd155fe7aa43b72753  equity_daily.csv
    8387cb3ae528aad17e415cdfd51e060f  frontier.csv
    f63f9af7e6539212ef61d6569c7f70e7  sleeve_latest.csv
    6c0357f699a3f83db77254b6623b66c7  weights_latest.csv
    31bc772bad3264e268e3808e00f4fd03  weights_monthly.csv

이동 뒤 같은 값이다. 보드를 새로 쓰지 않았고 커밋도 안 생겼다.

## 함께 바꾼 것

- `.gitignore`: 심링크는 git이 디렉터리로 안 봐서 `cache/` 같은 슬래시 패턴에 안 걸린다.
  슬래시를 뺀 `cache`·`results`·`charts`로 바꿨다. 안 바꾸면 세 링크가 `??`로 계속 뜬다.
- `engine_sync.py`: 두 벌 대조는 이제 항상 "같음"이라 의미가 없다(한 벌뿐). `--check`가
  자료 링크 셋이 저장소 밖을 가리키는지 보는 도구로 바뀌었다. 링크가 끊기면 `fetch.py`가
  저장소 안에 새 `cache/raw`를 만들어 원자료가 갈라지므로, 이 점검이 그 사고를 막는다.
- 09:05 루틴 문구 여섯 곳(경로 머리말, 0단계, 2단계 cd, 5단계 `--results`·`--raw`, 9단계 제목과 3번 설명)을
  새 경로로 고쳤다. 루틴 본문에서 못 본 자리에 옛 경로가 남아 있어도 심링크가 받아 준다.

## 되돌리려면

`/home/rakazo/logs/migrate-20261211/engine-code-backup.tar.gz`(코드)와
`/home/rakazo/coin-frontier-data/cache`·`results`·`charts`(자료)가 그대로다.
옛 경로를 실제 폴더로 되돌리려면 심링크를 지우고 코드 tar를 풀고 자료 셋을 그 아래로 옮기면 된다.

## 남은 것

- 옛 `/tmp` 심링크는 한 회차(2026-12-12 09:05) 뒤에 지운다.
- `/home/rakazo/coin-frontier-data`는 git 저장소가 아니다. 백업 대상에 넣을지는 별도 결정.

## 정정 (2026-12-11 23:05 작성분)

- 종료 시각을 23:05로 적었는데 사실이 아니다. 커밋은 `907ea53` 23:00:39, `b2d111f` 23:02:08이고
  기록 파일 마지막 쓰기가 23:02:05다. 실제 구간은 22:56~23:02다.
- "`같음 11파일`은 이제 나오지 않는다"고 적은 것도 틀렸다. `engine_sync.py --check`는 지금도
  `같음 11파일 (engine=…)`을 인쇄하고 이어서 자료 링크 세 줄을 인쇄한다(exit 0). 코드가 한 벌이라
  그 첫 줄은 늘 같은 값이므로 판단 근거가 아니고, 근거는 자료 링크 세 줄이다.

## --check 출력 문구 정정 (23:15)

Manager 지적을 받아 인쇄 줄을 바꿨다. 같은 폴더를 자기가 자기와 비교하면 `같음 11파일`이 늘 참이라
그 줄만 보고 코드 대조가 살아 있다고 읽을 수 있었다. 이제 `engine.resolve() == HERE.resolve()`이면
`코드 한 벌(대조 없음) (engine=…)`을 인쇄한다. `--engine`이나 `COIN_ENGINE`으로 다른 폴더를 주면
예전처럼 `같음 N파일`/`드리프트 …`로 대조하고 어긋나면 exit 3이다(임시 폴더에 run.py 한 줄을 더해
`드리프트 run.py: 다름`, exit 3 확인). 자료 링크 세 줄과 exit 코드는 그대로다.
09:05 루틴 9단계 문구도 같이 고쳤다(0이면 정상, 근거는 자료 링크 셋).
