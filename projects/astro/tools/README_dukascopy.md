# Dukascopy 장중 데이터 저장소 (WSL: ~/market-data/dukascopy)

- **원천:** Dukascopy 공개 datafeed의 시간별 틱 파일(`{INST}/{YYYY}/{MM0}/{DD}/{HH}h_ticks.bi5`, LZMA 압축)입니다. 이를 M1 bid/ask OHLCV로 집계하며, 시간대는 UTC입니다.
- **저장 위치:** `data/<INST>/<YYYY>/<YYYY-MM-DD>.parquet`. 하루에 파일 하나를 만들고, 틱이 없는 날은 빈 파일로 남깁니다.
- **컬럼:** `bid_open/high/low/close`, `ask_open/high/low/close`, `bid_vol`, `ask_vol`, `ticks`. 인덱스 `time`은 각 분의 시작 시각(UTC)입니다.
- **가격 단위:** 원천 정수를 POINT로 나눕니다(지수·XAU는 1000, BTC는 10). USA500은 일봉 종가와 대조해 검증했습니다. 다른 종목은 처음 받을 때 반드시 스팟 체크하세요.
- **수집 예절:** 한 번에 요청 하나만 보내고, 요청 사이에 `--delay`초(기본 1초)를 둡니다. 429/5xx 응답이면 30초부터 최대 900초까지 간격을 늘려 재시도합니다. 차단을 우회하지 마세요.

## 업데이트(증분)
```bash
cd ~/market-data/dukascopy && source .venv/bin/activate
python dukascopy_dl.py update --inst USA500IDXUSD             # 이미 받은 날은 건너뜀
python dukascopy_dl.py update --inst USATECHIDXUSD USA30IDXUSD DEUIDXEUR JPNIDXJPY XAUUSD BTCUSD
nohup python dukascopy_dl.py update --inst USA500IDXUSD > logs/usa500.log 2>&1 &
```
오늘(UTC) 데이터는 쓰지 않습니다. 하루 중 한 시간이라도 끝내 실패하면 그날은 파일을 만들지 않으므로, 다음 실행 때 다시 받습니다.

## pandas로 읽기
```python
import pandas as pd, glob
fs = sorted(glob.glob("/home/<user>/market-data/dukascopy/data/USA500IDXUSD/2024/*.parquet"))
df = pd.concat(map(pd.read_parquet, fs)).sort_index()
# 또는: from dukascopy_dl import load; df = load(root, "USA500IDXUSD", "2024-01-01", "2024-12-31")
et = df.tz_convert("America/New_York")
rth = et.between_time("09:30", "15:59")   # 정규장
```
**참고:** CFD 지수 가격이므로 현물 지수와 레벨 차이가 있을 수 있습니다(배당, 시간 외 거래). 수익률을 연구할 때는 같은 소스 안에서만 비교하세요.
