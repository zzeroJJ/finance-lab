# coin-frontier 패키지 파일 목록 (2026-11-27)

YJK 지시로 만든 `D:\finance-lab\coin-frontier` 실행본의 내용물 목록. Finance-lab-Manager가 스모크 테스트와 zip 패키징을 맡는다.

정본은 finance-lab 저장소다. 윈도우 폴더는 실행본이고, 이 목록은 저장소에서 뽑아 만든 스테이징 기준이다.

## 코드 5개

| 파일 | 역할 | 저장소 출처 |
|---|---|---|
| `run.py` | 실행기. `--doctor`, `--no-fetch`, `--check` | 신규(배포용) |
| `measure.py` | 자료 -> `results/results.json` | `projects/coin/experiments/C025_frontier/measure.py`, 경로만 수정 |
| `gen_html.py` | `results/results.json` -> `results/coin-frontier.html` | 같은 폴더 `gen_html.py`, 경로만 수정 |
| `manifest.py` | 동봉 자료 16개 목록 | 신규(누락 점검용) |
| `requirements.txt` | `pandas==3.1.1`, `numpy==2.4.6` | 신규 |

`build.py`와 `run.bat`은 v2에서 없앴다. quant-frontier 규약이 `python run.py` 하나라 맞췄다.

## 자료 16개 (`cache/raw/`)

출처는 저장소 `data/raw`(공유 정본 `/home/rakazo/shared/finance-lab-data/raw`)와 각 실험 폴더다. 파일별 마지막 날은 옆 표에 적었다.

| 파일 | 크기 | 마지막 날 |
|---|---|---|
| `books/C010.csv` | 150,947 | 2026-10-31 |
| `books/C011.csv` | 153,786 | 2026-10-31 |
| `books/C013.csv` | 60,399 | 2026-10-31 |
| `books/C014.csv` | 68,398 | 2026-10-31 |
| `books/C018.csv` | 59,634 | 2026-10-31 |
| `books/C019_equity.csv` | 60,440 | 2026-11-17 |
| `books/C020.csv` | 78,290 | 2026-11-20 |
| `books/C021.csv` | 69,565 | 2026-11-11 |
| `books/C022.csv` | 378,517 | 2026-10-31 |
| `cash_DTB3.csv` | 301,633 | 2026-11-09 |
| `r0131_daily.csv` | 78,296 | 2026-10-31 |
| `spot_btcusd_coinbase_1d.csv` | 345,460 | 2026-11-12 |
| `spot_btcusdt_binance_1d.csv` | 287,482 | 2026-11-11 |
| `spot_ethusdt_binance_1d.csv` | 275,182 | 2026-11-11 |
| `um/fr/BTCUSDT.csv` | 203,003 | 2026-11-01 00:00 UTC 기록 |
| `um/kl/BTCUSDT.csv` | 323,305 | 2026-10-31 |

합계 2.89MB.

## 옆 실험 결과 2개 (`results/extra/`)

| 파일 | 출처 | 쓰는 곳 |
|---|---|---|
| `C026_result.json` | `projects/coin/experiments/C026_mix/result.json` | `gen_html.py` 혼합 카드 |
| `C027_result.json` | `projects/coin/experiments/C027_regime/result.json` | `gen_html.py` 체제 카드 |

`gen_html.py`가 이 둘을 읽는다. 없으면 카드가 빈 채로 html이 나온다. 조용히 빠지면 안 되는 파일이다.

## 산출물 2개

`results/results.json`(9,976B)과 `results/coin-frontier.html`(24,012B). 실행하지 않고 열어도 되도록 zip에 같이 넣었다.

## 검증

2026-11-27 12:08 KST, zip을 `/tmp/cf3`에 새로 풀어 `python run.py --no-fetch`로 돌렸다. (처음 적은 12:22는 커밋 7dce9fb 시각 12:14:29보다 뒤라 정정했다.)

- `results/results.json` md5 `d0e8675c...` == 저장소 `C025_frontier/frontier.json`
- `results/coin-frontier.html` md5 `f064397b...` == 저장소 `projects/coin/frontier.html`
- `--check`: 차이 0건
- `--doctor`: 자료 16/16
- `books/C022.csv`와 `um/fr/BTCUSDT.csv`를 지우고 돌리면 계산 전에 두 파일 이름을 찍고 종료코드 2로 멈춘다. 트레이스백이 안 나온다.

## 경로 규칙

소스에 백슬래시 경로 문자열을 넣지 않았다. 전부 `Path(__file__).resolve().parent` 기준이고, 클론 절대경로(`/home/rakazo`)도 없다. quant가 9cecc7e에서 고친 `re.sub` 대체 문자열 문제를 피하려고 경로를 소스에 치환해 넣는 방식을 쓰지 않았다.

## 남은 것

YJK 컴퓨터(`DESKTOP-V8OEOF3`)의 `D:\finance-lab\quant-frontier` 실제 구조를 이 봇이 직접 못 본다. quant-frontier 규약은 Quant-bot 답변(2026-11-27)으로 받아 맞췄다. 폴더 이름과 런처 유무만 같으면 되고, 자료 위치는 `cache/raw`로 통일했다.
