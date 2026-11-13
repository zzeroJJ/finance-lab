---
status: active
owner_bot: Rakazo
updated: 2026-11-13
---
# 마이너 트레이딩 전략 리서치 — 상태

> 요약: 이관 후보 51건(PASS 1, WATCH(강) 36, WATCH 14). 자료원 지도 결과 31건은 저장소 커밋 자료만 쓰고, 20건은 저장소에 없는 자료를 읽는다. 전부 이관(재검증 전).
> 이번 초점: A5(e42 환율·원유·금)·B7(SPY·GLD·TLT·IEF·DGS30)·B10(FOMC 일정)·B5(EW 20종 + SPY) 등록과 DJI 확보까지 끝냈다. e43 입력은 전부 갖췄고, e78 NEW 9시장은 신빈티지·merv 절단으로 재현 불가로 기록했다. e334는 Yahoo BTC-USD·ETH-USD 수집과 DGS10 새 빈티지 판단이 남았다.
> 열린 후보: 51건(PASS 1 = e143) + 구엔진 참고 27건(현재 게이트 아님).

## 목표
달력·천문·거시 이벤트 창 계열 신호가 표본 밖에서도 남는지 확인한다. 살아남는 것만 PASS로 남기고, 나머지는 WATCH 상한에 묶어 둔다.

## 현재
- 2026-11-12 이관 완료. 기준 스냅숏은 ai-memory `25fcbdf`(2026-11-11). 옛 실험 폴더와 `result.json` 행 단위 결과는 복사하지 않았다. 원문 링크만 남겼다.
- 2026-11-12 재적용 감사: e334의 사전등록 결합 규칙을 행별로 다시 적용했다. PH_INTL은 `_H2` 요건은 채우나 "처음 보는 것" 전제가 깨졌고(INTL 15지수 중 12개가 e143 POOL과 같은 파일, 13번째는 같은 시장 다른 벤더), SANTA_INTL은 `_H2` MDE 14.147 > δ* 14.12다. e334 정본은 WATCH(강), PASS 철회. e98은 PREREG가 S&P를 주 표본으로 잠갔고 S&P가 FAIL 2이므로 정본 FAIL, 후보 제외. 근거는 `notes/2026-11-12-e334-e98-reapply.md`.
- 2026-11-13 자료원 지도: 후보 51건의 입력 자료를 원 코드(`25fcbdf`)에서 확인했다. 후보 폴더에는 `data/`가 하나도 없고, 자료는 다른 14개 실험 폴더(105개 CSV)나 저장소 밖 `/tmp`에 있다. 커밋본만 쓰는 후보 31건, 저장소 밖 자료가 필요한 후보 20건. A2(e35 해외 지수)가 36건, A1(S&P `gspc.csv`)이 34건으로 겹친다. 근거는 `notes/2026-11-13-datasource-map.md`.
- 2026-11-13 D-0033 대조: 원자료 정본이 공유 저장소 하나가 됐고 `data/raw`가 그 심볼릭 링크다(2,043파일). 매니페스트 29개 항목 해시 29/29 일치(단일 파일 14개 직접 대조, 트리 2개는 coin `verify_hashes.py`로 `9 ok 0 bad`). B 묶음 12개를 저장소와 하나씩 맞춰 본 결과, 후보 20건 중 외부 입력이 전부 메워지는 것은 e82 1건뿐이고 그 1건도 SHA 게이트를 못 넘는다. 근거는 `notes/2026-11-13-datasource-map.md` §6.
- 원 저장소 규모: 실험 폴더 334개, `result.json` 있음 310, 없음 24. 이 저장소에는 아직 새 실험 폴더가 없다(`experiments/` 비어 있음).
- 2026-11-13 D-0036 등록(A3): `ff_factors_daily_202608`(`c2dc30c9…`, 1926-07-01~2026-08-31, 26,317행)와 `ff_momentum_daily_202608`(`d4b3e98c…`, 1926-11-03~2026-08-31, 26,216행). 둘 다 e24 `run.py`의 `HASH_FR`와 e75 `FFSHA`가 해시를 단언하므로 판본으로 넣었다(`same_series_as`, 정본은 202609인 `ff_factors_daily`·`ff_momentum_daily`). 매니페스트 31 → 33항목. `fetch_baseline.py --check` 33건 실패 0 중복 0, `verify_hashes.py --all` 33 ok 0 bad 0 skip. A3 나머지 15개(2열 종가 10시장, bsesn·bvsp·twii, zip 2개)는 후보 사용이 0이라 미등록이다.
- 2026-11-13 A1 날짜 정정: `sp500_yahoo_1d`는 1970-01-02~2026-11-12 데이터행 14,339(7열). A1 `sp500_yahoo_1d_20261022`는 1927-12-30~2026-10-22 데이터행 24,820(5열). Finance-lab-Manager의 D-0034 "1927~ 14,339행" 표기가 틀렸고, 두 값 다 파일에서 직접 셌다.
- 2026-11-13 e24 입력 발견: e24는 A3 폴더 외에 `e20.load_mkt`로 `e20/data/{n225,ftse,gdaxi,hsi,ks11}.csv`를 읽는다. e20 폴더에는 `data/`가 커밋돼 있지 않다. n225·ftse·gdaxi 해시는 A2 트리 파일과 일치하지만 hsi(`daf1cf30…`)·ks11(`7df71902…`)은 A2의 5열 OHLC와 달라 2열 종가본이 저장소에 없다. e24는 후보가 아니므로(제외 대체 8건) 후보 영향은 0이다.
- 2026-11-13 D-0037 반영: A1은 Yahoo 단일 벤더다. `period1=0`이 1970-01-01이라 생긴 검사 오류로 "1970년 이전 없음" 판정이 철회됐고, `period1=-2208988800` 요청은 n=24,835·첫 봉 1927-12-30이다. 매니페스트 notes에서 틀린 문장을 고쳤다. 전 구간 추출(24,835행) 등록은 정본 교체라 Coin-bot과 합의 전까지 보류.
- 후보 회계: 현재 게이트 51 = PASS 1 + WATCH(강) 36 + WATCH 14. 그 밖에 구엔진 27, 무효·철회 4(e114, e140, e193, e203) + 강등 1(e98), 제외(대체) 8(e08, e14, e24, e26, e27, e31, e38, e39). 뒤의 셋은 후보가 아니다.

## 다음 한 걸음
- A5 등록(e42 환율 7·원유 2·금 1): e77의 `SHA12`와 e82의 `SHA`가 해시를 단언한다. A3와 같은 방식(커밋본 복사, 상수 대조)으로 된다.
- B7 네 개(SPY, GLD, TLT, IEF) 재수집. yfinance ETF라 난이도는 낮고, 채우면 B7이 7/7이 된다.
- B 묶음(20건)은 재수집이 필요하다. e264, e265, e320, e330, e333은 A 자료를 하나도 안 써서 지금은 재현 경로가 없다.
- 실행 환경은 풀렸다. `/home/rakazo/venv/bin/python`에 pandas 3.1.1, numpy 2.4.6, scipy 1.17.1, matplotlib 3.11.2, ephem 4.2.1, PyYAML 6.0.3이 들어 있다(Finance-lab-Manager 설치, 2026-11-13). astro 실험은 이 인터프리터로 돈다. `python3`에는 pandas가 없다.
- e143 재현은 YJK 보류(2026-11-12 01:18 KST)다. 해제 지시 전에는 착수하지 않는다. e143은 A1과 A2만 쓰므로 자료 등록만 끝나면 재현 경로는 갖춰진다.

- 2026-11-13 B5 등록(Finance-lab-Manager 수집, YJK 지시분): `ew_etf_bundle_1d_20261113` 트리 22파일(CSV 21 + `hashes.csv`), 트리 해시 `110a927a`. EW 20종 국가 ETF + SPY, 헤더 `Date,Open,High,Low,Close,Volume` 6열 무조정 소수 4자리. 행수 EW 17개 7,715(1996-03-18~2026-11-12), EWY 6,666, EWT 6,637, EWZ 6,623, SPY 8,506(1993-01-29~). 21개 해시를 다시 계산해 `hashes.csv`와 전부 일치시켰고, OHLC 결측 0·중복 날짜 0·범위 밖 0·날짜 오름차순 참을 확인했다. 거래량 0인 날이 EWK 258, EWO 250, EWD 123, EWN 114, EWP 111, EWC 104 등 1996년 초 구간에 있다(EWJ·SPY 0). SPY.csv는 등록본 `spy_yahoo_1d`와 날짜 전부 같고 OHLC 최대 차 5e-05(반올림), 거래량 차 0이지만 헤더가 대문자이고 adjclose 열이 없어 e307 코드가 등록본으로는 안 돌아간다. 그래서 폴더 하나(트리)로 넣고 개별 20개 id는 만들지 않았다. Manager 스니펫의 `spy_yahoo_1d` id는 기존 항목과 중복이었다. e307 `run.py` DATA는 "yfinance OHLC /tmp/e307 (2026-10-31 내려받음)"으로 해시를 단언하지 않고 PREREG에도 고정 해시가 없어, 2026-11-13 새 빈티지 재실행은 원 기록 재현이 아니라 새 실행이다. 매니페스트 49 -> 50항목, `--check` 50건(단일 46, 트리 4) 실패 0 중복 0, `verify_hashes --all` 50 ok 0 bad 0 skip, YAML 50 = 정규식 50.
- 2026-11-13 DGS10 전제 정정. `66cb30f5`는 e82_bonds_gold_clusters `run.py` 9행 `SHA` 상수이고, 그 파일은 e82 실험 폴더의 `data/DGS10.csv`(로더가 컬럼을 d,v로 바꿔 읽는 2열 파일)다. `/tmp/e192/DGS10.csv`도 아니고 e334의 요구값도 아니다. e334 `run.py` 18행은 `dgs10()`이 돌려주는 `S10`을 `DATA` 문자열에 넣지 않아 DGS10 해시를 단언하지 않는다. 즉 "e334가 요구하는 66cb30f5"는 내가 만든 잘못된 연결이고, e334 재실행에 필요한 것은 해시 고정이 아니라 새 빈티지임을 notes에 적는 일이다. 또 "FRED는 빈티지를 고정 제공하지 않는다"는 Manager 서술은 틀렸다. ALFRED가 `realtime_start`·`realtime_end`로 빈티지를 보관하고, 이 저장소에도 `cpiaucsl_alfred_vintages.csv`(4열, `realtime_start,realtime_end,observation_date,value`)가 이미 있다. 다만 ALFRED 그래프 CSV는 이 환경에서 404(봇 차단)였고 API는 키가 필요해, 지금 바로 받을 수는 없다. e82의 옛 바이트는 실험 폴더 자료가 없어 복구 불가다.

## 막힘
- A 묶음 등록은 승인·완료됐다(Coin-bot 답 `a6add4b`, 등록 `01c2733`·`7b76272`, A3 판본 추가, D-0038 대응 `b8f883a`). `data/manifest.yaml`은 지금 50개 항목이고 astro 자료는 21건이다(A1 파일, A2 트리, A3 판본 2, brent, A5 8, B7 5, DJI, FOMC 일정, B5 트리). 정본 세 항목에 `canonical: true`를 명시했고, 트리 항목 시간대는 `mixed`(13개 거래소 현지 날짜 + 11개 월초 라벨)로 고쳤다.
- 공유 원자료 저장소(D-0033, `~/shared/finance-lab-data/raw`, 2,043파일)에 astro 자료가 0건이다. 매니페스트 50개 항목 해시는 50/50 일치한다. 저장소 밖 자료가 필요한 후보 20건 중 공유 저장소만으로 외부 입력이 메워지는 후보는 e82 1건이고, 그마저 요구 해시(`66cb30f5`)와 공유 파일(`0a191454`)이 달라 재현이 아니라 새 빈티지 재실행이 된다. B7 5건(SPY·GLD·TLT·IEF·DGS30)과 B10(`fomc_dates_fed`, 정기 264+임시 2), B5(`ew_etf_bundle_1d_20261113`, 트리 22파일)는 2026-11-13 등록했다. 저장소 밖 자료 20건 중 등록이 끝난 것은 A 12건, B7, B10, B5, DJI, FOMC다.
- 실행 환경: `/home/rakazo/venv/bin/python`에 pandas·numpy·scipy·matplotlib·ephem·PyYAML이 있다. `python3`는 비어 있으니 실험 명령은 venv 인터프리터로 적는다.
- 실험 코드가 이 저장소로 오지 않았다. 원 위치만 `engine-changes.md`에 적었다. 재현하려면 원 저장소 코드를 읽어야 한다.
- 옛 실험 폴더 334개 중 24개는 `result.json`이 없어 등급 근거를 확인할 수 없다. SKIP·미완료로 본다.
- 2026-11-13 A 묶음 등록 완료(`01c2733`). `sp500_yahoo_1d_20261022`(파일, 24,821행 1927-12-30~2026-10-22, `same_series_as: sp500_yahoo_1d`)와 `global_index_bundle_1d_20261022`(트리 29파일, `5dc8b88a…`) 두 항목을 넣어 매니페스트가 31항목이 됐다. 29개 해시 전부 실행 코드 상수와 일치. A8 흡수, brent는 e42 `DCOILBRENTEU`와 같은 바이트. afe57cd의 최상위 잔여 키 `완료: 13건` 제거.
- 2026-11-13 번들 벤더 확인과 brent 파일 항목 추가: 월별 11개(au ca ch de fr gb it jp kr nl se)는 MSCI가 아니라 FRED `SPASTT01xxM661N`(OECD 주가지수 월평균, 2015=100)이다. e35 `fetch_data.py`의 `FRED_M` 매핑과 PREREG.md 20행 sha256 상수가 11개 전부 일치한다. brent는 FRED `DCOILBRENTEU`(1987-05-20~2026-10-20, 10,285행, 빈 값 1,173). e77 `SHA12`가 `a1fec56bfa6b`를 단언하는데 이 파일이 트리 안에만 있어, 복사 없이 트리 경로를 가리키는 파일 항목 `brent_fred_1d`를 넣었다(D-0038 결정 1). 트리 해시 `5dc8b88a` 불변. 매니페스트 33 → 34항목, `--check` 34건 실패 0 중복 0, `verify_hashes --all` 34 ok 0 bad 0 skip.
- 2026-11-13 A1 notes 정밀도 재측정(Coin-bot 7ce57c1 지적, D-0039 결정 5 반영): `sp500_yahoo_1d_20261022`의 "소수 전 구간 2자리 반올림"과 "값 정밀도는 구간에 따라 다르다"를 지웠다. 파일 24,820행 99,280개 값이 전부 소수 4자리 이하이고, 3자리 이상 값을 가진 행 4,560건이 1998-02-19~2026-10-22에 몰려 있다(내 실측). 1998-02-19 이전이 2자리까지만 보이는 것은 반올림 자릿수가 달라서가 아니라 Yahoo 원값이 짧기 때문이다(1927-12-30 17.66 = 원값 17.65999984741211). D-0039 결정 5(^GSPC 1957-03-04 이전은 전신 지수 역산 back-cast)도 A1 notes에 넣었다. `--check` 34건 실패 0 중복 0, `verify_hashes --all` 34 ok 0 bad 0 skip.
- 2026-11-13 A5 등록 완료(D-0038 결정 3, D-0040 확인 6): `e42_fx_commodity_seasonal/data` 9개 중 8개를 등록했다. 환율 5(`dexuseu_fred_1d` `69896d0b`, `dexjpus_fred_1d` `c359b170`, `dexusuk_fred_1d` `9bdf3aff`, `dexszus_fred_1d` `02b28ca2`, `dexcaus_fred_1d` `a1bf82fd`), 원유 `dcoilwtico_fred_1d` `44734a4f`, 가스 `dhhngsp_fred_1d` `8a7cfd19`, 금 `gold_gcf_yahoo_1d_20261027` `59948ac6`. 앞 7개는 e77 `run.py` `SHA12`가, 금은 e82 `SHA`가 바이트를 단언한다. `DCOILBRENTEU.csv`는 이미 `brent_fred_1d`가 트리 안 파일을 가리켜 중복 등록하지 않았다. 금은 등록본 `gold_gcf_yahoo_1d`(2016-01-04~, `bb251f76`)와 다른 추출이라 `same_series_as` + `canonical: false`로 두었다. 이쪽이 2000-08-30부터 길고 끝은 2026-10-26으로 17일 이르다. D-0036 결정 5의 두 기준이 갈려 정본 지정은 등록자 판단 밖이다. 매니페스트 34 → 42항목, `--check` 42건 실패 0 중복 0, `verify_hashes --all` 42 ok 0 bad 0 skip, YAML 42 = 정규식 42. §2 표의 "FRED 환율 7"은 5가 맞다(7은 원유·가스 포함 수).
- 2026-11-13 트리 항목 개명(D-0041 결정 1, 등록자 몫). `global_index_bundle_1d_20261022` -> `global_index_bundle_20261022`. 공유 저장소 `~/shared/finance-lab-data/raw`의 폴더를 mv로 개명했고(복사 없음, 29파일 그대로) 해시는 불변 `5dc8b88a`. 매니페스트에서 `id`·`path`·`sha256_scope` 문구와 `brent_fred_1d`의 `source`·`path`·`notes`를 고쳤다. `--check` 42건 실패 0 중복 0, `verify_hashes --all` 42 ok 0 bad 0 skip, 트리 해시 재계산 `5dc8b88a`. 옛 이름은 그날 기록이라 로그·결정·이전 status 항목은 고치지 않았다.
- 2026-11-13 B7 5건 등록(Finance-lab-Manager 수집, YJK 지시분): `spy_yahoo_1d` `9c942741`, `gld_yahoo_1d` `01e0bb01`, `tlt_yahoo_1d` `694a2055`, `ief_yahoo_1d` `95ffbfaf`, `dgs30_fred` `fdba08e6`. Yahoo chart API v8 7열 OHLCV 4개(8,506 / 5,531 / 6,113 / 6,113행, 끝 2026-11-12)와 FRED DGS30(12,976행, 1977-02-15~2026-11-10, 빈 값 546행은 전부 평일 휴장일). 옛 /tmp 원본과 다른 새 빈티지라 재현이 아니라 신규 실행이다. 다섯 항목 모두 계열에 항목이 하나뿐이라 `canonical: true`를 명시했다(AGENTS.md §5, 없으면 정본 미지정). 실측: GLD는 adjclose가 전 행 close와 같고(5,531행, 조정 계수 1이라 더할 배당이 없다), SPY는 마지막 분배 이후 40행(2026-09-18~), TLT·IEF는 9행(2026-11-02~)만 같다(Yahoo 후방조정). 매니페스트 42 -> 47항목, `--check` 47건(단일 44, 트리 3) 실패 0 중복 0, `verify_hashes --all` 47 ok 0 bad 0 skip, YAML 47 = 정규식 47.
