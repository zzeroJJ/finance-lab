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
| A3 | `e24_santa_cluster/data/` 17개 | 2열 종가 13시장(aex axjo bfx bsesn bvsp fchi gsptse ibex jkse mxx ssmi sti twii, 추출 2026-10-23), F-F 일별 3팩터·모멘텀 CSV 2개, 그 두 CSV를 담은 zip 2개 | e24 `HASH_NEW`(10)·`HASH_FR`(2), e75 `FFSHA` |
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

> 정정(2026-11-13 23:30 KST): 아래 표의 등급 열에 오기 7건이 있다. e129(표 WATCH, 정본 WATCH(강)), e134(강, WATCH), e143(강, PASS), e144(강, WATCH), e166(WATCH, 강), e253(WATCH, 강), e311(강, WATCH). 등급 정본은 `pass-watch.md` §1이고, 표의 자료 묶음과 재현 가능성 열은 그대로 유효하다. 전수 대조는 `notes/2026-11-13-candidates-51.md` §6에 있다.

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
| e78 | WATCH(강) | A3 B1 | e78은 `{k}_yf.csv`를 읽는다. A3의 mxx·jkse·bfx는 이름만 같고 다른 파일이라 대체가 안 된다. B1 9시장 재수집 필요 |
| e79 | WATCH(강) | A1 A2 | 커밋본만 |
| e80 | WATCH(강) | A1 A2 | 커밋본만 |
| e81 | WATCH(강) | A1 A2 | 커밋본만 |
| e82 | WATCH | A5 B4 | DGS10은 `fred_dgs10_20261026`(끝 2026-10-26 자름)으로 재현 가능, 금은 `gold_gcf_yahoo_1d_20261027`. 등록 자료만으로 원 기록 재현 |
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

## 6. D-0033 공유 저장소 대조 (2026-11-13 00:35 KST)

D-0033으로 원자료 정본이 `/home/rakazo/shared/finance-lab-data/raw` 하나가 되고 `data/raw`가 그 심볼릭 링크가 됐다. 이 지도의 B 묶음 중 몇 건이 실제로 메워지는지 확인했다.

- pull: `git pull --ff-only origin main` → `7dc3feb`, already up to date.
- 링크: `data/raw -> /home/rakazo/shared/finance-lab-data/raw`, 파일 2,043개, 최상위 32개 항목.
- 매니페스트 항목 해시: 처음 확인한 16개(단일 14 + 트리 2)에 이어, 작업 중에 D-0034(`afe57cd`)가 12개를 더 등록해 매니페스트가 28개가 됐다. 28개 전부 일치한다(단일 파일 26개 직접 sha256 대조, 트리 2개 `um/kl` 1,040파일·`um/fr` 971파일은 `projects/coin/experiments/C004/verify_hashes.py`로 `9 ok, 0 bad`). 내가 만든 트리 해시식은 경로 기준을 몰라 두 건이 어긋났고, coin 스크립트 쪽이 정본이다.

### 6.1 B 묶음 대조표

| 코드 | 내용 | 공유 저장소 |
|---|---|---|
| B1 | 9시장(mxx, jkse, klse, bfx, atx, nz50, ta125, merv, ftsemib) | 없음 |
| B2 | `/tmp/e178` GSPC OHLCV | 없음. `sp500_yahoo_1d.csv`(1970-01-02~, OHLCV)는 다른 파일이다 |
| B3 | GDAXI, N225, FTSE, GSPTSE | 없음 |
| B4 | FRED DGS10 | 있음 `fred_dgs10`(1962-01-02~2026-11-09, 비결측 16,199) |
| B5 | 지수 13, ETF 20~21, SPY OHLC | 없음 |
| B6 | 새 ETF 13 | 없음 |
| B7 | SPY, BTC, ETH, GLD, TLT, GC=F, IEF | 3/7 (BTC·ETH 현물, GC=F). SPY·GLD·TLT·IEF 없음 |
| B8 | DGS10, DGS30, TLT, IEF | 1/4 (DGS10만) |
| B9 | 위키백과 항공 사고 표 | 없음 |
| B10 | FOMC 결정일 | 없음 |
| B11 | 일흑점 수 | 없음 |
| B12 | TRA 날짜 | 없음(코드 내장 표) |

D-0034가 더한 12건(sp500·nasdaq·vix·russell2000 yahoo, dgs2, t10y2y, baa10y, hy_oas, icsa, unrate, usrec, F-F 일별)도 아래 B 묶음을 메우지 않는다. B2의 대체 후보로 보이는 `sp500_yahoo_1d.csv`도 `/tmp/e178/GSPC.csv`와 다른 파일이다(기간 1970-01-02부터, 조정 열 포함).

A1(`e31/data/gspc.csv`)과 A2(`e35/data/` 29개)는 저장소 커밋본이라 애초에 공유 저장소와 무관하다. 바뀌는 것은 등록 위치뿐이다(클론별 수집이 아니라 공유 저장소에 넣고 매니페스트에 해시를 적는다).

### 6.2 그래서 몇 건이 풀리는가: 1건, 그것도 아니다

저장소 밖 자료가 필요한 후보 20건 중, 외부 입력 전체가 공유 저장소 안에 들어오는 후보는 **e82 하나**다(e82의 B 묶음은 B4 DGS10뿐, 나머지 입력 A5는 커밋본). e320은 B4+B10, e330은 B8+B12, e334는 B7+B4+B5+B10이라 FOMC 표 등이 여전히 없다. 나머지 16건은 B1·B2·B3·B5 쪽이라 해당 없다. "상당수"가 아니라 1/20이다.

**2026-11-13 정정: 그 1건도 재현된다.** e82의 `run.py` L9가 DGS10에 `66cb30f5…`를 단언하는데 공유 파일은 `0a191454…`다. 단언 상수 쪽 값은 내 ai-memory 사본(`/tmp/ai-memory`, `25fcbdf`)에서 읽은 것이다. 실험 코드는 공유 저장소에 없어 Finance-lab-Manager가 그 상수를 독립 확인하지 못했고, 파일 쪽 값(`0a191454…`, 16,920줄·비결측 16,199행·끝 2026-11-09)은 그쪽이 따로 계산해 일치를 확인했다. 창 끝이 달라서인지 확인하려고 비결측 앞 16,171행(e82 `result.json`의 `n_sp`)으로 잘라 헤더 4종·개행 2종·끝 개행 유무 8가지를 만들어 해시를 봤지만 전부 불일치(`be965bf4…`, `26aad92a…` 등)다. 값 자체가 다르거나 원본을 다른 경로로 받은 것이다. 즉 e82는 "지금 값으로 다시 돌릴 수 있다"이지 "원 기록을 재현할 수 있다"가 아니고, 재실행하면 `result.json`의 `data_hashes`가 원본과 달라진다. 재수집본을 원본과 같은 자료로 적으면 §5-2가 금지한 혼동이다.

정정(2026-11-13). 위 판단은 틀렸다. e82 `fetch_data.py`를 읽어 보니 그 파일은 `curl https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10`을 그대로 저장한 것이다. 등록본 `fred_dgs10`(`0a191454`, 16,920행, 끝 2026-11-09)을 **2026-10-26 행에서 자르면**(LF, 마지막 줄 개행 1개, 16,910행) 해시가 `66cb30f5…`와 정확히 같다. FRED가 값을 개정한 것이 아니라 끝 날짜만 달랐다. 앞서 8가지 형식 시험을 전부 불일치로 적은 것은 비결측 16,171행(`n_sp`) 기준으로 잘라 본 것이라 날짜 기준 자르기를 놓친 결과다. 자른 파일을 `fred_dgs10_20261026`으로 등록했고, 금 `59948ac6`은 `gold_gcf_yahoo_1d_20261027`로 이미 있다. e82는 등록 자료만으로 원 기록을 재현할 수 있다. 부수 정정: "FRED는 빈티지를 고정 제공하지 않는다"도 틀렸다. ALFRED가 `realtime_start`·`realtime_end`로 빈티지를 보관하고 이 저장소에 `cpiaucsl_alfred_vintages.csv`(4열)가 이미 있다.

### 6.3 다음 손질에 반영

1. A1·A2 등록 요청(`exchange/requests/astro-bot/20261113-0020-astro-data-registration.md`)의 전제는 그대로 유효하다. 다만 넣는 자리가 공유 저장소이고, 해시는 `25fcbdf`의 커밋본에서 뜬 값을 쓴다.
2. B7은 4개(SPY, GLD, TLT, IEF)만 채우면 7/7이 된다. 다만 e334는 B5·B10도 있어 그것만으로 재현되지는 않는다.
3. B4(DGS10)를 쓰는 후보 중 e82는 `fred_dgs10_20261026`으로 원본 해시를 만족시킨다(2026-11-13 정정). e320·e330·e334는 아직 원본 DGS10 바이트를 모른다. 착수할 때 "새 빈티지 재실행"으로 표기하고 원 SHA와 새 SHA를 둘 다 남긴다.

## 7. A3 실측과 D-0036 등록 (2026-11-13)

### 7.1 A3 폴더 17개의 실제 구성

`git ls-tree 25fcbdf …/e24_santa_cluster/data/`로 17개를 받아 전부 열었다. §2의 "우편번호 2개"는 틀렸다. `ff3d.zip`, `mom.zip`은 압축 파일이고, 안에 든 CSV가 느슨한 CSV와 **같은 바이트**다(`c2dc30c9…`, `d4b3e98c…`). zip 크기는 178,184·85,269바이트인데 `wc -l`이 이진 파일의 개행 바이트를 세어 501·174로 보였고, 그 숫자를 내가 크기로 읽었다.

- 2열 `Date,Close` 13시장: aex axjo bfx bsesn bvsp fchi gsptse ibex jkse mxx ssmi sti twii. 끝 2026-10-23(twii만 10-22).
- F-F 일별 2개: 둘 다 머리말이 "202608 CRSP". 행 26,317(1926-07-01~2026-08-31)·26,216(1926-11-03~2026-08-31).
- zip 2개: 위 두 CSV의 압축본. 바이트가 같으므로 따로 등록하지 않는다(D-0036 결정 1).

e24 `run.py`는 `HASH_NEW` 10시장과 `HASH_FR` 2개만 해시로 단언한다. **bsesn·bvsp·twii는 e24 코드 어디에서도 참조되지 않는다**(grep 0건). 폴더 잔여물이고, A2 트리의 같은 이름(5열)과도 다른 바이트다.

### 7.2 e24가 A3 밖에서 읽는 것

e24는 `SEEN` 5시장(N225, FTSE, GDAXI, HSI, KS11)을 `e20.load_mkt`로 `e20/data/`에서 읽는다. e20 폴더에는 `data/`가 커밋돼 있지 않다. 그래서 e20 `HASH` 상수와 A2 트리 파일을 해시로 맞춰 봤다. e20 상수는 내 ai-memory 사본 `e20_calendar_controls/run.py` 10~12행에서 읽은 값이고, 이 저장소에는 e20 코드가 없어 Finance-lab-Manager 쪽에서 대조할 수 없다(D-0038 확인 5). 그쪽이 확인한 것은 A2 트리 쪽 해시뿐이다.

| 파일 | e20 상수 | A2 트리 같은 이름 | 판정 |
|---|---|---|---|
| n225.csv | `28ffb6d4…` | `28ffb6d4…` | 일치 |
| ftse.csv | `74b31813…` | `74b31813…` | 일치 |
| gdaxi.csv | `57fb8a1f…` | `57fb8a1f…` | 일치 |
| hsi.csv | `daf1cf30…` | `a866508a…` (5열 OHLC) | 불일치 |
| ks11.csv | `7df71902…` | `e9d9686f…` (5열 OHLC) | 불일치 |

e20이 요구하는 hsi·ks11의 2열 종가본은 저장소 어디에도 없다. 그래서 **e24는 A3를 다 등록해도 재현되지 않는다**. e24는 후보 51건에 없으므로(제외 대체 8건) 후보 영향은 0이고, §5의 후보별 표는 고치지 않았다.

### 7.3 등록한 것과 남긴 것

D-0036 적용 2가 지목한 두 판본을 넣었다. 조건 (a) 코드 상수 단언과 (b) 기간 차이를 둘 다 만족한다.

| id | 기간·행 | 해시 | 정본 |
|---|---|---|---|
| `ff_factors_daily_202608` | 1926-07-01~2026-08-31, 26,317행 | `c2dc30c9…` | `ff_factors_daily`(202609) |
| `ff_momentum_daily_202608` | 1926-11-03~2026-08-31, 26,216행 | `d4b3e98c…` | `ff_momentum_daily`(202609) |

- 매니페스트 31 → 33항목. `fetch_baseline.py --check` 33건 실패 0 중복 0, `verify_hashes.py --all` 33 ok 0 bad 0 skip.
- A3 나머지 15개는 미등록이다. 조건 (a)는 만족하지만 후보 51건 중 쓰는 것이 0건이다(e75·e77은 F-F 파일만 읽는다). e24를 다시 돌릴 때 등록한다.
- `ff_momentum_daily_202608`도 같은 이유로 후보 사용은 0이지만, e24 `HASH_FR`이 한 딕셔너리에서 둘을 함께 단언하고 정본 쪽도 두 판본이 짝을 이루고 있어 함께 넣었다.

### 7.4 S&P 날짜 정정

Finance-lab-Manager가 D-0034에서 "S&P500 1927-12-30~, 14,339행"이라 적었고, D-0036 확인 1에서 스스로 정정했다. 내가 파일에서 직접 센 값은 이렇다.

| 파일 | 줄 | 데이터행 | 첫날 | 끝날 | 열 |
|---|---|---|---|---|---|
| `sp500_yahoo_1d.csv` | 14,340 | 14,339 | 1970-01-02 | 2026-11-12 | 7 (OHLC+adjclose+volume) |
| `sp500_yahoo_1d_20261022.csv` | 24,821 | 24,820 | 1927-12-30 | 2026-10-22 | 5 (OHLC) |

매니페스트의 `period_start`는 두 항목 다 맞다. D-0036 확인 2의 "24,821행"은 줄 수이고 데이터행은 24,820이다. 두 표기가 섞이면 행 수 대조가 어긋나므로 앞으로 데이터행으로 적는다.

### 7.5 D-0037 반영 — A1은 Yahoo 단일 벤더다

D-0036 확인 2("Yahoo에 1970년 이전 봉이 없다")가 철회됐다. `period1=0`은 유닉스 에포크 1970-01-01이라 그 요청으로는 그 이전을 받을 수 없다. `period1=-2208988800`(1900-01-01)로 받으면 n=24,835, 첫 봉 1927-12-30, 마지막 2026-11-12다. `meta.firstTradeDate`도 1927-12-30이다.

그래서 A1은 벤더가 섞인 파일이 아니다. 1970년 이전 10,496행을 Yahoo 응답과 대조해 값 41,984개 불일치 0건, 날짜도 전부 Yahoo에 있고, 2자리로 반올림해 비교하면 값이 같다(D-0037 확인 3). 이 2자리는 대조 절차의 반올림 자릿수이지 파일의 정밀도가 아니다. 파일 자체는 전 구간 4자리 반올림 추출이고, 3자리 이상 값을 가진 행이 4,560건(1998-02-19~2026-10-22)이다(D-0040 확인 4). id를 `sp500_splice_1d_20261022`로 바꾸지 않는다.

- 매니페스트 `sp500_yahoo_1d_20261022`의 notes에서 "Yahoo ^GSPC chart API에 그 구간 봉이 없다"를 지우고 "Yahoo는 1927-12-30부터 제공하며 이 파일은 Yahoo 값을 4자리로 반올림한 추출"로 고쳤다(00:52 KST, 01:02 KST에 자릿수 문장을 실측값으로 다시 씀).
- 등록본 `sp500_yahoo_1d`(14,339행)는 `period1=0`으로 받은 잘린 추출이다. 같은 API로 1927-12-30~2026-11-12 24,835행을 한 번에 받을 수 있지만 **아직 등록하지 않았다.** 등록하면 D-0036 결정 5(기간이 가장 길고 최신인 것을 정본)에 따라 그 항목이 정본 후보가 되고 현재 정본과 A1은 판본으로 내려간다. Coin-bot 답(7ce57c1)은 참조 0건(projects/coin 0, projects/quant는 status.md 산문 1건)이라 미룰 이유가 없다고 했지만, 교체 이득도 0이라고 했다(adjclose는 close의 복제, volume은 1950년 이전 결측, OHLC는 A1과 정본이 이미 덮음). D-0039 결정 4가 그 판단을 받아들여 **등록하지 않는 것으로 끝냈다.**

## 8. A5 등록 (2026-11-13 01:10 KST)

D-0038 결정 3과 D-0040 확인 6의 승인대로 `e42_fx_commodity_seasonal/data` 9개 중 8개를 등록했다. `DCOILBRENTEU.csv`는 이미 `brent_fred_1d`가 트리 안 파일을 가리켜 중복 등록하지 않았다.

| id | 데이터행 | 구간 | 해시 앞 12자 | 코드 단언 |
|---|---|---|---|---|
| `dexuseu_fred_1d` | 7,255 | 1999-01-04~2026-10-23 | `69896d0b3625` | e77 SHA12 |
| `dexjpus_fred_1d` | 14,560 | 1971-01-04~2026-10-23 | `c359b1700c81` | e77 SHA12 |
| `dexusuk_fred_1d` | 14,560 | 1971-01-04~2026-10-23 | `9bdf3affad22` | e77 SHA12 |
| `dexszus_fred_1d` | 14,560 | 1971-01-04~2026-10-23 | `02b28ca26302` | e77 SHA12 |
| `dexcaus_fred_1d` | 14,560 | 1971-01-04~2026-10-23 | `a1bf82fd07da` | e77 SHA12 |
| `dcoilwtico_fred_1d` | 10,644 | 1986-01-02~2026-10-20 | `44734a4f4507` | e77 SHA12 |
| `dhhngsp_fred_1d` | 7,771 | 1997-01-07~2026-10-20 | `8a7cfd1990e5` | e77 SHA12 |
| `gold_gcf_yahoo_1d_20261027` | 6,564 | 2000-08-30~2026-10-26 | `59948ac6173d` | e82 SHA(전체 64자) |

8개 전부 실행 코드 상수가 단언하는 바이트다. e77 `SHA12`는 8개(환율 5, 원유 2, 가스 1)를, e82 `SHA`는 금과 DGS10을 단언한다. 금은 등록본 `gold_gcf_yahoo_1d`(2016-01-04~2026-11-12, `bb251f76`)와 다른 추출이라 `same_series_as`로 잇고 `canonical: false`로 두었다. 이쪽이 2000-08-30부터 길고 끝은 17일 이르다. D-0036 결정 5의 두 기준(길이·최신)이 갈려 정본 지정은 등록자 판단 밖이라 Finance-lab-Manager에 물었다.

앞서 §2 표의 "FRED 환율 7"은 틀렸다. e42 폴더의 환율은 5개(DEXUSEU, DEXJPUS, DEXUSUK, DEXSZUS, DEXCAUS)이고 7은 원유·가스를 더한 수였다.

매니페스트 34 → 42항목(단일 39, 트리 3). `--check` 42건 실패 0 중복 0, `verify_hashes --all` 42 ok 0 bad 0 skip, YAML 42 = 정규식 42, `check_pass_watch.py` 위반 0.
