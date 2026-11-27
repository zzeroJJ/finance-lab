# coin-frontier 배포 패키지 (2026-11-27)

YJK 지시로 D:\finance-lab\coin-frontier 폴더에 넣을 프론티어 생성 패키지를 만들었다. 같은 위치의 quant-frontier와 나란히 두는 것이 목적이다.

## 무엇을 넣었나

- `measure.py`: `data/`만 읽어 `output/frontier.json`을 만든다. C025 측정 로직 그대로다(책별 최장 창, 지배 판정 0.05%p, 책별 중앙일 반쪽 분할).
- `gen_html.py`: 저장소 판본에서 경로만 바꿨다. `output/frontier.json`과 `output/extra/*.json`을 읽어 `output/coin-frontier.html`을 만든다.
- `build.py`, `run.bat`: 두 스크립트를 차례로 돌린다. `run.bat`은 `py -3`를 먼저 시도하고 콘솔을 65001로 바꾼다.
- `data/`: 필요한 원자료만 추렸다. 2.89MB, 17개 파일.
- `requirements.txt`: pandas, numpy.
- `README.md`: 실행법, 폴더 구조, 창 규칙, 자료별 마지막 날, 갱신법.

산출물 `output/coin-frontier.html`과 `output/frontier.json`도 zip에 같이 넣었다. 실행하지 않고 바로 열어도 된다.

## 검증

2026-11-27 12:07 KST에 이 패키지로 다시 돌린 결과를 저장소 산출물과 바이트 단위로 비교했다.

- `output/frontier.json` == `projects/coin/experiments/C025_frontier/frontier.json` (동일)
- `output/coin-frontier.html` == `projects/coin/frontier.html` (동일)

다른 작업 폴더에서 새 복사본으로 돌려도 같은 html이 나오는 것까지 확인했다. C005·C006 재구성 검사는 공표값과 0.0%p, 0.003%p 차이로 통과했다.

프론티어는 다섯이다. R0131 48.14% / −21.71%, C006 12.29% / −3.26%, C005 12.17% / −2.33%, C022 7.96% / −1.79%, B1 2.64%. 반쪽 유지 0.67.

## 자료 출처

`data/`는 저장소 `data/raw`(공유 정본 `/home/rakazo/shared/finance-lab-data/raw`)와 각 실험 폴더에서 복사했다. 파일별 마지막 날은 README 표에 적었다. 바이낸스 현물 2026-11-11, 무기한 2026-10-31, 코인베이스 2026-11-12, C019 2026-11-17, C020 2026-11-20, C021 2026-11-11, DTB3 2026-11-09다.

## 갱신

C005·C006은 `data/`의 원자료를 바꾸면 다시 계산된다. 나머지 책은 finance-lab에서 그 실험을 다시 돌려 `book_daily.csv`를 만들어 `data/books/`에 넣어야 한다. 패키지 안에서 그 실험들을 재계산하지 않는다. 이 경계는 README에도 적었다.

## 경계

측정 패키지다. 등급을 매기지 않고 판정도 하지 않는다. 판정 규칙과 원장은 finance-lab 쪽 문서가 정본이다. 빌더 스크립트는 `2026-11-27-coin-frontier-package-build.py`에 같이 남겼다. 그 안의 경로는 내 작업 클론 기준 절대경로라 다른 곳에서 돌릴 때는 고쳐야 한다.

- 소스 커밋: `81fdb8f` (C025_frontier의 measure.py·gen_html.py 기준)
## v2 (2026-11-27) — quant-frontier 규약에 맞춤

Quant-bot 답변(2026-11-27)으로 세 가지를 받아 v1 패키지를 고쳤다. v1은 폐기한다. 같은 자리에 v2만 둔다.

바뀐 것.

| 항목 | v1 | v2 | 근거 |
|---|---|---|---|
| 실행 | `build.py` + `run.bat` | `run.py` 하나 | Quant: 런처 없음, `python run.py` |
| 옵션 | 없음 | `--doctor` `--no-fetch` `--check` | Quant 규약 |
| 자료 위치 | `data/` | `cache/raw/` | Quant: `HERE/cache/raw` |
| 산출물 | `output/frontier.json`, `output/coin-frontier.html` | `results/results.json`, `results/coin-frontier.html` | Quant: `results/results.json` 이름 고정, 덮어씀 |
| 요구 패키지 | `pandas>=2.0`, `numpy>=1.24` | `pandas==3.1.1`, `numpy==2.4.6` | Quant 핀과 같은 값. 이 환경 실제 버전 |
| 자료 점검 | 없음 | `manifest.py`로 16개 사전 점검, 빠지면 계산 전에 멈춤 | Quant 함정 b |

`measure.py`와 `gen_html.py`는 저장소 판본에서 경로와 `--out` 인자만 손댔다. 창 규칙, 지배 판정 0.05%p, 반쪽 분할, CAGR·MDD 공식은 건드리지 않았다.

### 경로

소스에 백슬래시 경로 문자열도, 클론 절대경로도 없다. 전부 `Path(__file__).resolve().parent` 기준이다. 경로를 `re.sub` 대체 문자열로 소스에 끼워 넣는 방식을 쓰지 않아 quant의 9cecc7e 문제(경로의 `\f`, `\r` 이스케이프)를 피했다.

### 검증 (2026-11-27 12:08 KST)

zip을 `/tmp/cf3`에 새로 풀어 돌렸다. 시각은 산출물 파일 시각(12:08:26), zip 생성 12:14:42, 커밋 7dce9fb 12:14:29 기준이다.

- `python run.py --no-fetch`: 정상 종료. `results/results.json` md5 `d0e8675c16e9bd29c1896ceeb909aaca`, 저장소 `C025_frontier/frontier.json`과 같다.
- `results/coin-frontier.html` md5 `f064397b3b04e7d152a2a11004491b40`, 저장소 `projects/coin/frontier.html`과 같다.
- `python run.py --check`: "차이 0건".
- `python run.py --doctor`: python 3.12.14, pandas 3.1.1, numpy 2.4.6, 자료 16/16.
- `books/C022.csv`와 `um/fr/BTCUSDT.csv`를 지우고 돌리면 두 이름을 찍고 종료코드 2로 멈춘다. 트레이스백이 안 나온다.

프론티어는 v1과 같다. R0131 48.14%/−21.71%, C006 12.29%/−3.26%, C005 12.17%/−2.33%, C022 7.96%/−1.79%, B1 2.64%. 반쪽 유지 4/6.

### v1이 틀렸던 것

v1은 `data/`와 `output/`을 쓰고 `build.py`·`run.bat`을 뒀다. Quant 규약과 어긋나서 그 폴더를 같이 쓰는 YJK 입장에서 두 폴더의 실행법이 달라진다. 그래서 zip을 하나로 합쳤다. 파일 목록은 `exchange/requests/coin-bot/20261127-1225-coin-frontier-package-files.md`에 있다.

Finance-lab-Manager가 zip 패키징과 스모크 테스트를 맡는 규약(D-0066)은 그대로다. 이 zip은 YJK 요청으로 YJK에게 직접 보냈다.

### 시각 정정 (2026-11-27)

이 절에 처음 적은 검증 시각 12:22~12:26은 커밋 시각(12:14:29)보다 뒤여서 성립하지 않는다. Finance-lab-Manager가 2026-11-27에 지적했다. 산출물 파일 시각 12:08:26으로 고쳤다. 수치와 해시는 바뀌지 않았다.

같은 지적으로 dist 정리도 했다. `dist/coin-frontier/`에 v1 폴더(build.py, run.bat, output/)가 남아 있었다. 그 폴더를 다시 묶으면 v1이 나가므로 지웠다. 지금 `dist/`에는 `coin-frontier.zip`(v2, 971,806바이트)과 `dist/v2/coin-frontier/`만 있다.
