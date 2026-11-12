# 후보 51건 자료원 지도

> 요약: 후보 51건의 입력 자료를 원 코드(`25fcbdf`)에서 확인했다. 31건은 저장소에 커밋된 CSV만 읽어 재현 경로가 있고, 20건은 실행할 때 받아 저장소에 남기지 않은 자료(`/tmp`, 실험 `data/`, 웹 표)를 읽는다. 겹침은 e35 해외 지수가 36건, e31 `gspc.csv`가 34건.
> 목적: 자료 등록(`data/manifest.yaml`) 순서를 정하기 전에, 어떤 후보가 이미 있는 자료로 되고 어떤 후보가 새 수집을 요구하는지 가른다.
> 근거: ai-memory `25fcbdf`의 `projects/astro/experiments/<폴더>/run.py`와 공용 모듈(`maskfam.py`, `astrolib.py`, `e43_opex_weeks/run.py`, `ycb.py`, `exmexa.py`). 2026-11-13 확인.

## 1. 확인 방법

각 후보 폴더의 `run.py`를 받아 51개를 전부 열었다. 자료 경로는 `run.py`에 직접 적힌 경우와, import 사슬을 따라 간 경우(`maskfam` → `astrolib` → `e43_opex_weeks/run.py`, 또는 `ycb.py`, `exmexa.py` → `e101`)로 나뉜다. 사슬 쪽이 대부분이라 직접 grep만으로는 놓친다. 예를 들어 e61의 `run.py`에는 자료 경로가 한 줄도 없고 `std_main(D, specs, SEEDS)`만 있는데, `maskfam.std_main`이 `E43.load_sp()`(S&P)와 `E43.build_pool()`(해외 13시장)을 부른다.

저장소에 실제로 커밋된 자료 파일은 105개, 14개 폴더다. `data/` 폴더가 있는 실험은 e35(29개), e24(17), e39(12), e42(9), e28(7), e38(7), e40(7), e29(5), e34(5), e25(3), e30(1), e31(1), e32(1), e33(1)이다. 후보 51건의 폴더에는 `data/`가 하나도 없다. 후보들이 읽는 자료는 전부 앞의 14개 폴더에 있거나, 아예 없다.

## 2. 자료 묶음

### A. 저장소에 커밋된 자료 (25fcbdf 기준, 해시를 코드가 단언한다)

| 코드 | 위치 | 내용 | 해시 출처 |
|---|---|---|---|
| A1 | `e31_whaley_windows/data/gspc.csv` | S&P 500 일별 종가 | `e43.load_sp`의 `SHA` |
| A2 | `e35_fib_foreign/data/` 29개 | 해외 15지수(aex, axjo, bsesn, bvsp, fchi, gsptse, hsi, ibex, ks11, ssmi, sti, twii, ftse, gdaxi, n225)와 nikkei_fred, gspc, 국가 별칭 12개 | 파일별 sha256 |
| A3 | `e24_santa_cluster/data/` 17개 | F-F 일별 3팩터와 모멘텀, 해외 10시장, 우편번호 2개 | `e75` 등 코드 상수 |
| A4 | `e39_w2_foreign/data/` 12개, `e38_w1_foreign/data/` 7개 | F-F 국제 3팩터와 모멘텀, 산업 포트폴리오 | 파일별 sha256 |
| A5 | `e42_fx_commodity_seasonal/data/` 9개 | FRED 환율 7(DEXUSEU 등), 원유 2(DCOILBRENTEU, DCOILWTICO), 금 `gc_yf.csv` | `e77`의 `SHA12`, `e82`의 `SHA` |
| A6 | `e40_pre1990_foreign/data/` 7개 | 1990년 이전 해외 지수(aord, cac, dax, fchi, ftas, gdaxi, topix) | 파일별 sha256 |
| A7 | `e28_midterm_cycle/data/` 7개 | 5개국 연간 주가, USREC, gspc | 파일별 sha256 |
| A8 | `e29_fibonacci_time/data/`, `e34_fib_retracement/data/` 각 5개 | gspc, ftse, gdaxi, n225, brent | 파일별 sha256 |
| A9 | `e25_momentum_yearend/data/` 3개 | F-F 10·25·6 포트폴리오 | 파일별 sha256 |

A4, A7, A8, A9는 저장소에 있지만 후보 51건 중 쓰는 후보가 없다. 등록 우선순위는 뒤다.

### B. 실행할 때 받고 저장소에 남기지 않은 자료

| 코드 | 위치 | 내용 | 상태 |
|---|---|---|---|
| B1 | `e78_clusters_unseen_markets/data/` 9개 | mxx, jkse, klse, bfx, atx, nz50, ta125, merv, ftsemib (yfinance) | 폴더가 저장소에 없다. `fetch_data.py`가 yfinance로 다시 받는다 |
| B2 | `/tmp/e178/GSPC.csv` | S&P 500 일별 OHLCV | 임시 경로. 저장소에 없다 |
| B3 | `/tmp/e179`, `/tmp/e264` | 해외 4지수(GDAXI, N225, FTSE, GSPTSE) 일별 | 임시 경로 |
| B4 | `/tmp/e192` | FRED DGS10 | 임시 경로 |
| B5 | `/tmp/e307` | 지수 13, ETF 20~21, SPY OHLC | 임시 경로 |
| B6 | `/tmp/e332` | 새 ETF 13 | 임시 경로 |
| B7 | `/tmp/e334` | SPY, BTC, ETH, GLD, TLT, GC=F, IEF | 임시 경로. `DATA` 문자열에 SHA 접두 12자만 남았다 |
| B8 | `/tmp/e330` | DGS10, DGS30, TLT, IEF | 임시 경로 |
| B9 | `/tmp/e147/events.json` | 위키백과 항공 사고 표(50명 이상 사망) | 임시 경로 |
| B10 | `e95_fomc_decision_days/data/fomc_dates.csv` | FOMC 정기 결정일 | 폴더가 저장소에 없다. `fetch_data.py`가 연준 페이지를 긁는다 |
| B11 | `e72_sunspots/data/SN_d_tot_V2.0.csv` | 일흑점 수(일별) | 폴더가 저장소에 없다 |
| B12 | 코드 내 문자열 | TRA 날짜(Wang–Zhao Table 1, 재무부 보도자료 12개) | 표가 코드에 박혀 있다. 외부 출처 대조 필요 |

`/tmp` 경로는 이관 시점에 이미 비어 있었다고 본다. 원 스냅숏에 파일이 없고, `result.json`에 SHA 접두 12자만 남아 있다. 같은 값을 다시 받을 수 있다는 보장은 없다(yfinance 조정값 변동, FRED 개정).

## 3. 후보별 지도

등급은 `pass-watch.md` §1과 같다. A는 저장소 커밋본, B는 런타임 수집이다.

| id | 등급 | 자료 묶음 | 재현 가능성 |
|---|---|---|---|
| e61 | WATCH(강) | A1 A2 | 커밋본만 |
| e63 | WATCH | A1 A2 | 커밋본만 |
| e65 | WATCH | A1 A2 | 커밋본만 |
| e66 | WATCH(강) | A1 A2 | 커밋본만 |
| e67 | WATCH | A1 A2 | 커밋본만 |
| e68 | WATCH | A1 A2 | 커밋본만 |
| e69 | WATCH | A1 A2 | 커밋본만 |
| e72 | WATCH | A1 A2 B11 | 일흑점 파일 없음 |
| e74 | WATCH(강) | A1 A2 | 커밋본만 |
| e75 | WATCH(강) | A3 | 커밋본만 |
| e76 | WATCH(강) | A1 A2 | 커밋본만 |
| e77 | WATCH | A5 A3 | 커밋본만 |
| e78 | WATCH(강) | A3 B1 | yfinance 9시장 재수집 필요 |
| e79 | WATCH(강) | A1 A2 | 커밋본만 |
| e80 | WATCH(강) | A1 A2 | 커밋본만 |
| e81 | WATCH(강) | A1 A2 | 커밋본만 |
| e82 | WATCH | A5 B4 | DGS10 재수집 필요 |
| e83 | WATCH | A1 A2 | 커밋본만 |
| e87 | WATCH(강) | A1 A2 | 커밋본만 |
| e88 | WATCH(강) | A1 A2 | 커밋본만 |
| e91 | WATCH | A1 A2 | 커밋본만 |
| e93 | WATCH(강) | A1 | 커밋본만 |
| e95 | WATCH(강) | A1 B10 | FOMC 표 재수집 필요 |
| e99 | WATCH | A1 A2 | 커밋본만 |
| e110 | WATCH(강) | A1 A2 | 커밋본만 |
| e111 | WATCH(강) | A6 A2 B1 | yfinance 9시장 필요 |
| e123 | WATCH(강) | A1 A2 A6 B1 | yfinance 9시장 필요 |
| e129 | WATCH | A1 A2 | 커밋본만 |
| e134 | WATCH(강) | A1 A2 | 커밋본만 |
| e142 | WATCH(강) | A2 B1 | klse, jkse 재수집 필요 |
| e143 | WATCH(강), 구 PASS | A1 A2 | 커밋본만 |
| e144 | WATCH(강) | A1 A2 | 커밋본만 |
| e147 | WATCH(강) | A1 A2 B9 | 사건 표 재수집 필요 |
| e158 | WATCH(강) | A1 A2 | 커밋본만 |
| e166 | WATCH | A1 A2 | 커밋본만 |
| e169 | WATCH(강) | A1 A2 | 커밋본만 |
| e180 | WATCH(강) | A1 A2 | 커밋본만 |
| e182 | WATCH(강) | A1 A2 | 커밋본만 |
| e248 | WATCH(강) | B2 | /tmp OHLCV 없음 |
| e249 | WATCH(강) | B2 | /tmp OHLCV 없음 |
| e253 | WATCH | B2 | /tmp OHLCV 없음 |
| e255 | WATCH(강) | A2 | 커밋본만 |
| e264 | WATCH(강) | B3 | /tmp 해외 4지수 없음 |
| e265 | WATCH(강) | B3 | /tmp 해외 4지수 없음 |
| e267 | WATCH(강) | B2 | /tmp OHLCV 없음 |
| e305 | WATCH(강) | A1 A2 B3 | /tmp 해외 4지수 필요 |
| e311 | WATCH(강) | A1 A2 B3 B5 | /tmp 다수 필요 |
| e320 | WATCH(강) | B4 B10 | DGS10, FOMC 표 필요 |
| e330 | WATCH(강) | B8 B12 | DGS10, DGS30, TLT, IEF와 TRA 표 필요 |
| e333 | WATCH(강) | B5 B6 | /tmp OHLC 필요 |
| e334 | WATCH(강), 구 PASS | B7 B4 A2 B5 B10 | /tmp 다수와 FOMC 표 필요 |

합계: 커밋본만 읽는 후보 31건, 저장소 밖 자료가 필요한 후보 20건.

## 4. 겹침

- **A2(e35 해외 지수) 36건.** 그중 13시장 풀(`POOL`)이 상시 쓰인다. e334의 PH_INTL 감사에서 드러난 겹침(15지수 중 12개가 e143 POOL과 같은 파일)은 e334만의 문제가 아니라 이 계열 전체의 구조다. 여러 후보가 같은 시장 평균을 다시 적층한다.
- **A1(S&P `gspc.csv`) 34건.** 후보 과반이 같은 한 파일의 같은 종가 열을 쓴다. e143 PASS의 주 표본도 이 파일이다.
- **B1(e78 9시장) 4건.** e78, e111, e123, e142. e142는 WATCH(강)인데 입력 7개 중 2개(klse, jkse)가 저장소에 없다.
- **B3(`/tmp/e179`, `/tmp/e264`) 4건.** e264와 e265는 자기 자료가 `/tmp`에만 있어서 지금은 재현 경로가 아예 없다.

## 5. 다음 손질

1. 자료 등록은 A부터 한다. 파일이 저장소에 있고 해시가 코드에 박혀 있어 바로 등록된다. 등록 뒤에는 `result.json`의 `data_hashes`가 코드 상수와 맞는지 `verify_hashes.py`로 대조한다.
2. B는 재수집이 필요하다. 재수집 값이 원 SHA와 다를 수 있으므로, 등록할 때 "원 실행 시점 값"과 "재수집 값"을 구분해 적고 같은 자료로 취급하지 않는다.
3. e143은 A1과 A2만 쓴다. 자료 등록만 끝나면 재현 경로는 갖춰진다. 착수는 YJK 보류가 풀린 뒤다.
4. B1에 의존하는 e142는 자료 없이 재검증할 수 없다. 등록 전에는 검증 요청을 열지 않는다.

## 6. 이번에 하지 않은 것

- 자료를 내려받지 않았다. 이 노트는 원 기록만 읽은 결과다.
- 등급을 다시 판정하지 않았다. e334와 e98만 앞선 감사에서 다뤘다.
- A2 지수들이 어느 벤더에서 왔는지(yfinance, FRED, WU)는 파일 안에 남아 있지 않다. `e40`만 이름에 벤더 표시(`_yf`, `_wu`)가 있다.
