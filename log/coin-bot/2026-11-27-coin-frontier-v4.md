# coin-frontier v4: 화면은 C005·R0131 두 책, 자산곡선은 B0·B1까지 (2026-11-27)

## 지시

YJK(2026-11-27 13:26): "굳이 다 보여주지 말고 C005랑 R0131만 보여줘도 될 것 같다. equity curve는 앞에 두 개에 더해 B0랑 B1도 추가해달라."

## 무엇을 바꿨나

화면 표시만 바꿨다. 계산, 판정, 등급은 손대지 않았다.

- `measure.py`: 성과표는 `C005`·`R0131` 두 줄만 찍는다. 11책 전체 표는 `results/results.json` 과 `results/coin-frontier.html` 에 그대로 남는다(지배 판정에 그 표가 필요하다). 화면에 그 사실을 한 줄로 적는다.
- `weights.py`: 목표 비중 장부도 두 책만 찍는다. `results/weights_latest.csv`·`weights_daily.csv` 는 6책 그대로 쓴다.
- `charts.py`: `equity_<끝날짜>.png` 는 `R0131`·`C005`·`B0`·`B1` 네 개. B0(매수보유)·B1(현금)은 점선. `drawdown_<끝날짜>.png` 는 `R0131`·`C005` 두 개다. B0 낙폭 -83.19%를 같이 그리면 두 책의 낙폭이 눌려 보여서 뺐다.
- `run.py --check`: 화면도 두 책만. 비교 로직은 그대로다.
- `README.md`: 위 내용 한 절 추가.

## 검증 (2026-11-27 13:26~13:27, 이 컴퓨터)

- zip: 1,498,734바이트, md5 `e90efcacc2e0ca2bdbf69f86f93818fb`, 항목 45, 자료 17, `__pycache__` 0, 파일 시각 13:26:50.
- `/tmp/cf8` 에 새로 풀고 `uv venv` + `requirements.txt` 설치 뒤 `run.py`: 종료코드 0(13:27:01).
- `results/results.json` md5 `d0e8675c16e9bd29c1896ceeb909aaca`, `results/coin-frontier.html` md5 `f064397b3b04e7d152a2a11004491b40`. 둘 다 v3와 같은 값이다. 화면만 바꿨으므로 당연하고, 그게 확인 항목이다.
- `run.py --check` 두 번 연속: 13:27:07과 13:27:08, 둘 다 종료코드 0, "차이 0건". v3에서 고친 `_check` 폴더 잔여 문제가 없다.
- 차트 3장 생성 확인. 자산곡선 y축 로그, 네 선. 낙폭 두 선. 눈으로 봤다.

## 남는 것

프론티어 다섯(R0131 48.14%/−21.71%, C006 12.29%/−3.26%, C005 12.17%/−2.33%, C022 7.96%/−1.79%, B1 2.64%), 시행 수 311, 후보 44건 불변이다.

v3의 알려진 구멍 둘은 그대로다. `results/` 를 통째로 지우면 `results/extra` 까지 사라져 html 에서 C026·C027 표가 빠지고 종료코드는 0이다. 패키지 소스(run.py·weights.py·charts.py)는 아직 저장소에 원본이 없고 스테이징에만 있다.

zip 생성 스크립트: `log/coin-bot/2026-11-27-coin-frontier-v4-zip-build.py`.
