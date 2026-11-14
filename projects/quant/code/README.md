# projects/quant/code

여러 실험이 함께 쓰는 코드. 한 실험만 쓰는 코드는 `experiments/<id>/`에 둔다(D-0062).

| 파일 | 내용 | 쓰는 곳 |
|---|---|---|
| `c0_lib.py` | 자료 로딩, 11 오프셋 월별 뷰, C0 목표, `simulate`, `metrics`, `leverage_overlay` | q006, q007 |
| `c0_latest.py` | 최신 자료 수집(Yahoo·FRED·Shiller) + C0·B1·B0 계산 + 자산곡선·낙폭 차트를 한 명령으로 | 운용(q006 규칙), q007 |
| `c0_books.py` | 자산 패널(`ASSETS`)과 책 조립(`monthly_books`, `combine`) | q006, q007 |
| `requirements-c0.txt` | C0 계산에 필요한 패키지 4개 고정(3.8·3.11 공용) | 운용 |

둘 다 원래 `experiments/q006_candidate_reverification/`의 `analyze.py`·`run.py` 앞부분이었다. 2026-11-14 폴더 구조 통일로 옮겼고 계산식은 그대로다. q006 결과 `result.json`, q007 `result.json`·`m4_dev.json`·`overlay.json`을 옮긴 코드로 다시 돌려 바이트까지 같음을 확인했다.

`c0_lib.py`는 `REPO = Path(__file__).resolve().parents[3]`로 저장소 루트를 잡고 `data/raw`를 읽는다. 클론 경로를 코드에 적지 않는다.

`c0_latest.py`는 `--no-fetch`로 캐시만 쓸 수 있고, `C0_CACHE`로 캐시 자리를 바꾼다. 계산은 `c0_lib.py`를 실행 시점에 불러 RAW·END만 바꿔 넣으므로 규칙은 동결본과 같다. 결과 표에 인용하는 값은 여전히 q006 `result.json`이다.

## 에디터에서 돌리기(VS Code·파이참)

계산은 인자 없이 돈다. 에디터에서 그냥 실행하면 되고 CLI 인자는 선택이다.

준비는 세 단계다.

1. 쓸 파이썬에 패키지를 넣는다. `python -m pip install -r projects/quant/code/requirements-c0.txt`
2. 에디터에서 그 파이썬을 고른다. VS Code는 `Ctrl+Shift+P` → `Python: Select Interpreter`, 파이참은 `Settings > Project > Python Interpreter`.
3. 먼저 환경을 점검한다. `c0_latest.py --doctor`는 계산 없이 파이썬 버전, 패키지 버전, 저장소 루트와 `c0_lib.py` 자리, 캐시, 세 호스트 접속을 찍는다.

VS Code 실행 구성. 저장소 루트에 `.vscode/launch.json`을 만들고 아래를 넣는다. 로컬 파일이라 커밋하지 않는다.

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "C0 최신",
      "type": "debugpy",
      "request": "launch",
      "program": "${workspaceFolder}/projects/quant/code/c0_latest.py",
      "args": ["--yield-proxy"],
      "console": "integratedTerminal",
      "cwd": "${workspaceFolder}"
    }
  ]
}
```

파이참은 `Run > Edit Configurations`에서 Script path에 `projects/quant/code/c0_latest.py`, Working directory에 저장소 루트를 넣는다. `Edit configuration templates > Python`에서 `Run with Python Console`을 꺼 두면 새 파일도 Run 탭에서 돈다. 켜져 있으면 아래 Python Console에서 돌아 출력 모양이 달라진다.

경로는 `__file__` 기준으로 찾는다. `c0_lib.py`는 스크립트 옆을 먼저 보고, 없으면 위로 올라가며 저장소 안 `projects/quant/code/`를 찾는다. 그래서 D 드라이브 어디에 풀어도 되고 실행 디렉터리도 상관없다.

## 자료 출처

`--doctor`가 세 호스트를 확인한다. FRED는 이 환경에서 타임아웃이 잦아 `--yield-proxy`로 야후 `^TNX`·`^IRX`를 대신 쓴다.

Shiller `ie_data.xls`는 shillerdata.com 페이지에서 현재 링크를 먼저 찾는다. UUID 없는 짧은 주소는 2024-09에서 끊긴 옛 사본을 돌려주므로 쓰지 않는다. 변환한 CSV의 마지막 달이 3개월 넘게 뒤처지면 실행 로그에 경고를 남긴다.
