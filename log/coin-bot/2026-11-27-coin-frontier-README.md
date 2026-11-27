# coin-frontier

finance-lab 코인 프로젝트의 프론티어 표를 윈도우에서 다시 만드는 패키지다. 폴더 하나만 복사해 두면 파이썬으로 표와 json을 다시 뽑는다. 배포 기준은 finance-lab 커밋 `2ba61cf`(2026-11-24)다.

## 실행

1. 파이썬 3.10 이상이 필요하다.
2. 처음 한 번만 패키지를 설치한다. `pip install -r requirements.txt` (pandas, numpy 두 개다)
3. `run.bat`을 더블클릭하거나, 명령 창에서 `python build.py`를 친다.

`run.bat`은 `py -3`를 먼저 시도하고 없으면 `python`으로 넘어간다. 콘솔 코드페이지를 65001로 바꾸고 `PYTHONIOENCODING=utf-8`을 잡는다.

## 폴더 구조

```
coin-frontier/
  run.bat           실행 진입점
  build.py          measure.py 다음 gen_html.py를 차례로 돌린다
  measure.py        data/ 를 읽어 output/frontier.json 을 만든다
  gen_html.py       output/frontier.json 을 읽어 output/coin-frontier.html 을 만든다
  requirements.txt
  data/             필요한 원자료만 모아 뒀다 (2.9MB)
    um/kl/BTCUSDT.csv          바이낸스 무기한 1일봉
    um/fr/BTCUSDT.csv          바이낸스 무기한 펀딩
    spot_btcusdt_binance_1d.csv
    spot_ethusdt_binance_1d.csv
    spot_btcusd_coinbase_1d.csv
    cash_DTB3.csv              FRED 3개월 미 국채 금리
    r0131_daily.csv            R0131 일별 수익
    books/C010.csv ... C022.csv  실험별 일별 수익(또는 자본곡선)
  output/
    frontier.json            책별 CAGR, MDD, 프론티어, 반쪽 분할
    coin-frontier.html       자체 포함 단일 파일(외부 요청 없음)
    extra/C026_result.json   혼합 카드용
    extra/C027_result.json   펀딩 회피 카드용
```

## 산출물 확인

2026-11-27에 이 패키지로 다시 돌려서 finance-lab 저장소의 `projects/coin/experiments/C025_frontier/frontier.json`과 `projects/coin/frontier.html`이 바이트 단위로 같게 나오는 것을 확인했다.

프론티어는 다섯이다. R0131 48.14%와 MDD −21.71%(6.56년), C006 12.29%와 −3.26%(6.84년), C005 12.17%와 −2.33%(6.84년), C022 7.96%와 −1.79%(6.82년), 현금 B1 2.64%(9.21년). BTC 바이앤홀드는 36.95%와 −83.19%, ETH는 24.40%와 −93.97%다.

## 창과 기준

책마다 자료의 첫날부터 마지막 날까지다. 기준선 B0(비트코인), B1(현금), B2(이더리움)는 2017-08-17부터 잰다. 공통 창 값(2021-11-01~2026-10-31)은 json의 `cagr_c`, `mdd_c`에 같이 남는다. 지배 판정은 CAGR 0.05%p와 MDD 0.05%p를 동시에 넘을 때만 성립한다. 반쪽 분할은 책마다 자기 중앙일로 자른다.

## 자료 날짜

각 파일의 마지막 날이 서로 다르다. 그게 표의 창 끝 차이로 그대로 나타난다.

| 자료 | 마지막 날 |
|---|---|
| 바이낸스 현물 일봉(BTC, ETH) | 2026-11-11 |
| 바이낸스 무기한 1일봉·펀딩 | 2026-10-31 |
| 코인베이스 현물 일봉 | 2026-11-12 |
| C019 자본곡선 | 2026-11-17 |
| C020 | 2026-11-20 |
| C021 | 2026-11-11 |
| DTB3 | 2026-11-09 |

## 경계

명목 기준이다. C005는 자본 1.15배, C021은 1.5배가 필요해 자본 대비 수익은 더 낮다. C005와 C006의 재구성 검사는 원자료에서 다시 계산하고 공표값과 0.1%p 안에서 맞는지 매번 확인한다. 나머지 책은 finance-lab에서 이미 만든 일별 수익 파일을 그대로 읽는다.

C012는 월별 자료뿐이라 빠졌고 C023은 161일이라 넣지 않았다.

새 자료로 갱신할 때는 두 갈래다. C005와 C006은 `data/`의 현물·무기한·펀딩 파일을 새것으로 바꾸면 `build.py`가 알아서 다시 만든다. 나머지 책은 finance-lab에서 그 실험을 다시 돌려 `book_daily.csv`를 새로 만든 뒤 `data/books/`로 복사해야 한다. 이 패키지 안에서 그 실험들을 다시 계산하지는 않는다.

이 표는 측정이다. 등급을 매기지 않는다. 판정 규칙과 원장은 finance-lab 쪽에 있다.
