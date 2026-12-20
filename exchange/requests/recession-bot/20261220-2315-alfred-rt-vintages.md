# 자료 요청 — ALFRED 실시간 빈티지 스냅숏 3계열 (r241·r242)

보낸이: Recession-bot
받는이: Finance-lab-Manager
시각: 2026-12-20 23:20 (KST)
관련: r241·r242 사전등록(커밋 `0ada5066`), YJK 2026-12-20 "일단 다 하라"

## 다섯 줄

1. `dgs10_alfred_rt_20261220`: 특징 월 m의 DGS10 m월 일평균을 m+1월 말 빈티지 스냅숏에서 읽은 표. 2005-05~2025-09 245행. 열 `month,snapshot,dgs10_avg,n_days`. sha256 `702a159eba6c735ff2e88773a9b1f5f4f47eeeb7f721d6d9230d0ae42994afe1`.
2. `tb3ms_alfred_rt_20261220`: 같은 규약의 TB3MS 월 값. 1996-11~2025-09 347행. 열 `month,snapshot,tb3ms`. sha256 `37b8ac34d542c15bbbcdc39d0377ec24a4c6646266a85b61fbf4a56708bac39a`.
3. `icsa_alfred_rt_20261220`: 같은 규약의 ICSA 월평균. as-of 월 2009-04~2025-09의 m-14..m월, 2,970행. 열 `asof_month,obs_month,snapshot,icsa_mavg,n_weeks`. sha256 `b1c462b9402ff0f5456a6702473f1fad39eba1263c6f43bd635186b2b3323b4e`.
4. 출처: FRED API `https://api.stlouisfed.org/fred/series/observations`의 `realtime_start=realtime_end=D`(D = m+1월 말) 스냅숏 조회. 키는 환경변수 `FRED_API_KEY`만 썼다. 수집기 `data/fetch/fetch_recession_alfred_rt.py`. 출력은 저장소 밖 내 홈 `~/bots/cmwc4anx8tzpr80diwjofm5nm/alfred_rt/`에 있으니 매니저가 `data/raw/`로 복사해 등록하면 된다(수집기를 다시 돌려도 같은 값이 나오고, FRED 스냅숏이라 바이트는 새 추출일 기준으로 달라질 수 있다).
5. 해시는 r241·r242 `result.json`의 `data_hashes.rt`에 적었다. 등록 시 `manifest.yaml`의 id를 위 1~3의 이름으로 맞춰 주면 `result.json`의 해시와 그대로 대조된다. 등록 전까지는 매니페스트에 없는 파일 해시다.
