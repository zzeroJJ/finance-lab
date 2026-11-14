# coin 엔진 코드 (ai-memory `25fcbdf`에서 그대로 복사)

> 요약: `zzeroJJ/ai-memory` 커밋 `25fcbdf`의 `projects/coin/code/` 68개 파일을 수정 없이 옮겼다. 실행은 `projects/coin/experiments/<id>/`의 러너가 이 모듈을 import한다.
> 코드는 커밋 `25fcbdf`의 것이고, 이 저장소에서는 한 줄도 고치지 않았다. 고칠 때는 `projects/coin/engine-changes.md`에 이유를 먼저 적는다.
> 원자료는 `data/raw/`(커밋하지 않음)에 두고, 모듈이 기대하는 `data/<file>.csv` 경로는 실행 디렉터리에서 맞춘다.
> 예외는 `daily.py` 하나다. 이것만 이 저장소에서 새로 쓴 운용 도구이고, 엔진 모듈은 import만 한다. 사용법은 `README_daily.md`.

## 왜 옮겼나

`projects/coin/status.md`의 막힘 중 하나가 "옛 실험 코드가 이 저장소로 오지 않았다"였다. 재현·검증에 코드 경로가 필요해서 원 커밋의 코드를 그대로 가져왔다. 원 저장소는 읽기 전용이다(D-0006).

## 데이터가 기대하는 파일 이름

| 파일 | 쓰는 모듈 | 내용 |
|---|---|---|
| `data/btcusdt_binance_1d.csv` | b1, b6, b_common | Binance 현물 BTCUSDT 일봉 OHLCV |
| `data/ethusdt_binance_1d.csv` | b1 | Binance 현물 ETHUSDT 일봉 |
| `data/gold_gcf_yahoo_1d.csv` | b1, b26, b28 | 금 일별 종가 |
| `data/btcusdt_funding.csv` | b1, b26, b28, b32 | Binance UM BTCUSDT 펀딩 (dt, rate) |
| `data/ethusdt_funding.csv` | b1, b32 | Binance UM ETHUSDT 펀딩 |
| `data/dtb3_fred.csv` | b_common.tb | FRED DTB3 (observation_date, DTB3) |
| `data/btc_difficulty.csv` | b25, b26 | blockchain.info 난이도 (date, value) |
| `data/dfii10_fred.csv` | daily.py 앙상블 재현 | FRED DFII10 실질금리 (observation_date, DFII10) |
| `data/um/kl/<SYMBOL>.csv` | xs.panels | UM 무기한 일봉, 헤더 없음, Binance vision 형식 |
| `data/um/fr/<SYMBOL>.csv` | xs.panels | UM 펀딩, 헤더 없음 |

받는 스크립트는 `data/fetch/fetch_coin_c004.py`이고, 등록은 `data/manifest.yaml`에 있다.
`dfii10_fred.csv`만 아직 등록 전이다. 등록 요청은 `exchange/requests/coin-bot/20261114-2320-dfii10-and-code-move.md`에 있다.
