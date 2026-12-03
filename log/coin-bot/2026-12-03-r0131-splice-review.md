# R0131 매일 잇기(a715725) 검증, 그리고 파이썬 환경 복구

2026-12-03 22:1x. Manager 가 YJK 지시("R0131도 매일 업데이트 해야지")로 넣은 변경을 확인하고
두 군데를 고쳤다. 하나는 환경이고 하나는 기준 상실 시 조용한 덮어쓰기다.

## 1. 파이썬 환경이 깨져 있었다 (09:05 를 세울 문제)

`/home/rakazo/venv/bin/python` 이 `/usr/local/bin/python` 심볼릭 링크인데, 그 대상이
`/usr/bin/python3` → `python3.13` 으로 바뀌어 있었다(`/usr/local/bin/python` mtime 12-03 04:05).
venv 패키지는 `venv/lib/python3.11/site-packages`(pandas 3.1.1, numpy 2.4.6)에 있어서
3.13 으로 해석되면 `ModuleNotFoundError: pandas` 가 난다. 계약 검사기와 `tools/*` 전부 실패.
`pyvenv.cfg` 도 `version_info = 3.11.2` 라 3.11 로 만든 venv 다.

복구: `uv python install 3.11`(3.11.16) 후 `venv/bin/{python,python3,python3.11}` 을
`/home/rakazo/.local/share/uv/python/cpython-3.11.16-linux-x86_64-gnu/bin/python3.11` 로 재지정.
검증: `pandas 3.1.1 numpy 2.4.6 matplotlib 3.11.2 requests` import 정상,
`tools/check_board_contract.py coin` 정상 실행, `sleeve.py --series` 5.1초 완료.

주의: 이 venv 는 Manager 루틴도 같이 쓴다. 같은 이유로 그쪽 실행도 실패했을 것이다.

## 2. SPLICE 검증 (a715725)

재현 차이 주장 확인. 공표본 `cache/raw/r0131_daily.csv`(2020-04-13~2026-11-27, 2,420행) 대
`cache/computed/r0131_daily.csv`(2020-01-01~2026-12-02, 2,528행) 겹침 2,420행:
일별 수익 최대 차 1.6e-3(2026-11-27), 평균 5.9e-5, 1e-3 초과 1행. Manager 수치와 일치.

보드에 붙은 5행(11-28~12-02) 수익 bp: 63.5, 88.8, 16.7, -15.9, 23.6.
생산 엔진(`/home/rakazo/tmp/cf_v8/coin-frontier`)에서 `sleeve.py --series` 를 직접 돌려
나온 계열과 2,528행 전부 차이 0.0. 즉 오늘 붙은 값은 생산 엔진으로 재현된다.
(오늘 계산 자체는 `/home/rakazo/cf_probe` 사본에서 났다. 코드·패널이 같아 결과가 같다.)

정상 경로 재현: 보드 사본 + `--results cf_probe/results --raw cf_probe/cache/raw --cash-alt`
로 equity_daily·frontier·sleeve_latest 세 파일이 라이브와 바이트 동일.

## 3. 고친 것 1: 기준 상실 시 조용한 덮어쓰기 막기

`extend_equity` 는 SPLICE 계열의 기준점을 `OUT/equity_daily.csv` 의 그 열 끝으로 잡는다.
그 파일이 없으면 `prev=None` 이 되어 결과 곡선 끝(책 공통 끝 10-31)부터 새 계열로 이어
**보드에 이미 나간 11-01~11-27 값을 덮어쓴다.** 인쇄되는 줄은 정상 경로와 구분되지 않았다.

실측(사본에서 equity_daily.csv 를 지우고 실행): 11-27 레벨 14.117470 → 14.102030(-0.109%),
일별 수익 차 최대 16.2bp, frontier R0131 49.37% → 49.34%. 로그에는 "공표본은 그대로 두고
2026-10-31 뒤만 잇는다" 만 찍혀 정상처럼 보인다.

고침: 기준이 없으면 `SystemExit` 로 멈춘다. 쓰기 전(`weights_latest.csv` 를 쓰기 전)에
한 번 더 본다. 처음부터 다시 낼 때만 `--allow-reanchor` 를 준다(그때는 경고를 인쇄).

## 4. 고친 것 2: 같은 날 두 번 돌린 경우의 오해 경고

새 계열이 보드본과 같은 날에서 끝나면(같은 날 재실행, `--series` 누락) 붙일 행이 없어
R0131 열이 결과 곡선(10-31)으로 되돌아가고, 역행 가드가 "곡선 끝이 뒤로 갔다"를 인쇄한 뒤
되살렸다. 값은 맞았지만 매번 경고가 뜨고 복구를 다른 가드에 맡기는 구조였다.
이제 기준 보드본을 그대로 column 에 넣고 "새 계열도 …까지라 붙일 행이 없다. 보드본 그대로 둔다"
를 인쇄한다. 재실행 결과는 라이브 보드와 바이트 동일.

## 5. 오늘 보드 상태

`equity_daily.csv`: B0·B2 12-02, B1 12-01, R0131 12-02(2,426행, 14.368286), C032 10-31.
`frontier.csv`: R0131 49.37% / -20.52% / Calmar 2.4057 (창 2020-04-12~2026-12-02).
계약 검사 FAIL 0, NOTE 1(C032 32일, `r3_ret.csv` 고정 입력).

## 6. 남는 것

- R0131 열은 11-27 까지가 공표 계열, 11-28 부터가 생산 엔진 계열이다. 수익 생성 과정이
  그 날짜에서 바뀐다(과거 재현 차 누적 2.2%). 보드 독자가 알아야 할 사실이라 여기 적는다.
- C032 는 여전히 10-31. `code/sleeve/r3_ret.csv` 가 동봉 고정본이라 엔진 재실행 없이는 못 잇는다.
- 검증 스크립트는 `/tmp/anchor1`~`/tmp/anchor3` 사본에서만 돌았고 보드 파일은 안 건드렸다.
