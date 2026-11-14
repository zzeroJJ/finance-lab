# projects/quant/code

여러 실험이 함께 쓰는 코드. 한 실험만 쓰는 코드는 `experiments/<id>/`에 둔다(D-0062).

| 파일 | 내용 | 쓰는 곳 |
|---|---|---|
| `c0_lib.py` | 자료 로딩, 11 오프셋 월별 뷰, C0 목표, `simulate`, `metrics`, `leverage_overlay` | q006, q007 |
| `c0_latest.py` | 최신 자료 수집(Yahoo·FRED·Shiller) + C0·B1·B0 계산 + 자산곡선·낙폭 차트를 한 명령으로 | 운용(q006 규칙), q007 |
| `c0_books.py` | 자산 패널(`ASSETS`)과 책 조립(`monthly_books`, `combine`) | q006, q007 |

둘 다 원래 `experiments/q006_candidate_reverification/`의 `analyze.py`·`run.py` 앞부분이었다. 2026-11-14 폴더 구조 통일로 옮겼고 계산식은 그대로다. q006 결과 `result.json`, q007 `result.json`·`m4_dev.json`·`overlay.json`을 옮긴 코드로 다시 돌려 바이트까지 같음을 확인했다.

`c0_lib.py`는 `REPO = Path(__file__).resolve().parents[3]`로 저장소 루트를 잡고 `data/raw`를 읽는다. 클론 경로를 코드에 적지 않는다.

`c0_latest.py`는 `--no-fetch`로 캐시만 쓸 수 있고, `C0_CACHE`로 캐시 자리를 바꾼다. 계산은 `c0_lib.py`를 실행 시점에 불러 RAW·END만 바꿔 넣으므로 규칙은 동결본과 같다. 결과 표에 인용하는 값은 여전히 q006 `result.json`이다.
