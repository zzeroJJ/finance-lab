# projects/quant/code

여러 실험이 함께 쓰는 코드. 한 실험만 쓰는 코드는 `experiments/<id>/`에 둔다(D-0062).

| 파일 | 내용 | 쓰는 곳 |
|---|---|---|
| `c0_lib.py` | 자료 로딩, 11 오프셋 월별 뷰, C0 목표, `simulate`, `metrics`, `leverage_overlay` | q006, q007 |
| `c0_books.py` | 자산 패널(`ASSETS`)과 책 조립(`monthly_books`, `combine`) | q006, q007 |

둘 다 원래 `experiments/q006_candidate_reverification/`의 `analyze.py`·`run.py` 앞부분이었다. 2026-11-14 폴더 구조 통일로 옮겼고 계산식은 그대로다. q006 결과 `result.json`, q007 `result.json`·`m4_dev.json`·`overlay.json`을 옮긴 코드로 다시 돌려 바이트까지 같음을 확인했다.

`c0_lib.py`는 `REPO = Path(__file__).resolve().parents[3]`로 저장소 루트를 잡고 `data/raw`를 읽는다. 클론 경로를 코드에 적지 않는다.
