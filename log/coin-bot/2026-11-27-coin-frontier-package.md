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
