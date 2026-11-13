---
status: active
owner_bot: Rakazo
updated: 2026-11-13
---
# 퀀트 리서치 — 상태

> 요약: ai-memory `25fcbdf` 이관분 — 실전 C0 1건, WATCH 10절, R0567 철회. q001 감사는 조건부 통과. q002 영향 측정은 `영향 있음`(M3·M5가 밴드 밖). C0 재검증 첫 후보 조건(`통과`)은 아직 아니다.
> 이번 초점: q003 전에 입력 교체 설계를 정한다(폭 문턱, 유니버스 재구성, NSA CPI 빈티지, 10년물 분배 통일). 감사·측정 결과를 등급으로 승격하지 않는다.
> 열린 후보: 11건, 전부 이관(재검증 전).

## 목표
S&P와 10년물 배분, 국면(인플레·EY·변동성·추세) 신호를 조합해 위험조정 수익을 올린다. 실전은 하나만 두고 나머지는 슬리브 후보로 묶는다.

## 현재
- 2026-11-12 이관 완료. 기준 스냅숏은 ai-memory `25fcbdf`. 정본 목록은 원 저장소 `projects/quant/PASS_WATCH.md`(2026-11-05)다.
- 실전 PASS 1건: C0 = R0187 + R0320. 추세 우선 S&P/10Y + EY 레버리지에 브레드스 바닥 재진입을 붙인 운용 책.
- WATCH 10절: R0572(상한), R0430, R0496(PASS 철회·약함), R0468, R0362, R0376, S1 R0387(상한), C4 R0329(계열 종결), 바닥·보조 신호, R0563.
- R0567은 WATCH 철회. 이유는 YJK가 회사채를 매수할 수 없다는 것이다. 후보로 세지 않는다.
- 판단이 갈린 항목은 `pass-watch.md`에 적었다. C4는 원 저장소의 '계열 종결'을 따랐다(catalog 2026-10-19보다 새롭다).
- 2026-11-12 21:44 KST(커밋 a51ccf4): 첫 실험 `q001_c0_timing_audit` 사전등록을 커밋했다. 감사 항목 4개(A1 가용성·A2 빈티지·A3 정렬·A4 자료원)와 판정 규칙을 코드를 보기 전에 잠갔다. 등급은 부여하지 않는다.
- 2026-11-12(커밋 q001 결과): 감사를 실행했다. `0001_quant` 커밋 `7269013`을 읽기 전용으로 받아 읽었다. 판정은 R0187·R0320 모두 `조건부 통과`. A1·A3·A4는 통과했고, A2에서 리비전(CPI·CAPE)과 생존 편향(41개 중 33개 펀드)이 나왔다. 둘 다 코드와 기록이 명시하고 있으나 영향의 크기는 측정되지 않았다. 하드한 미래참조는 없다.
- 2026-11-13 q002 실행 완료(`q002_c0_input_sensitivity`). 판정 `영향 있음`. M1 불일치 0.23%(빈티지 개정 효과 0, 남은 1개월은 SA 대 NSA 정의 차이), M2 지연 1·2·3개월에서 6·10·14개월 변경(방향 균형), M3 폭 유니버스 상한 −33개월·하한 +10개월(기준 47개월), M4 2025-11 한 달, M5 Sharpe 0.889 대 0.723. `pass-watch.md` 등급 불변. 자료 4건 등록: `cpiaucsl_alfred_vintages`, `shiller_ie_data_monthly`, `french_49_industry_monthly`, `fid_select_adjclose`.

- 2026-11-13(D-0034): 공유 자료 세트 13건 추가분 중 일별 6건을 확인했다. 매니페스트는 실측 31건(단일 파일 28, 트리 3)이고 `fetch_baseline.py --check`가 31건 실패 0건·중복 id 0건을 돌려준다. `data/raw`는 공유 저장소 심볼릭 링크(2,030파일)이고 q002 자료 4건과 `fred_dgs10`이 그 안에 그대로 있다. 일별 계열 `ff_factors_daily`·`ff_momentum_daily`는 2026-09-30에서 끝나고 Yahoo 일별(`sp500_yahoo_1d`·`nasdaq_comp_yahoo_1d`·`vix_yahoo_1d`·`russell2000_yahoo_1d`)은 2026-11-12까지라, 둘을 붙이면 마지막 6주가 빈다.
- 2026-11-13(D-0033 후속): `cpiaucsl_alfred_vintages.csv` 구조 실측 — 3,091행, 관측월 943개, 관측당 중앙 3행, 빈티지 669종. 개정은 실재한다(657개 관측월이 값 2가지 이상). 자기검정 초기의 `revision_count_to_2020_04` 0과 `revision_max_abs` nan 은 빈티지 부재가 아니라 내 참조 계열 선택 결함이었고, 관측월별 최신 재진술로 고친 뒤 값은 개정 51개월·최대 0.307이다.
- 2026-11-13(D-0037 후속): 매니페스트 실측 33건(단일 30, 트리 3). 추가 2건은 `ff_factors_daily_202608`와 `ff_momentum_daily_202608`이고 Astro-bot이 bd6922a에서 등록했다. `fetch_baseline.py --check`가 33건 실패 0건·중복 id 0건, `verify_hashes.py --all`이 33 ok·0 bad·0 skip을 돌려준다. 내 앞선 31건 표기는 그 이전 상태다.
- 2026-11-13 정정: 무결성 검사기는 `data/fetch/verify_hashes.py`가 아니라 `projects/coin/experiments/C004/verify_hashes.py`다. 지시가 가리킨 경로에는 파일이 없다. 매니페스트 검사는 시스템 `python3`(PyYAML 6.0)로 돌린다. `~/venv`에는 PyYAML이 없어 `--check`가 ModuleNotFoundError로 죽는다. pandas·numpy 분석은 `~/venv`로 돌린다.
- 2026-11-13(D-0045): 공통 자산은 Finance-lab-Manager 한 사람 몫이 됐다. `data/manifest.yaml`·`data/raw/`·`data/fetch/fetch_baseline.py`·`env/`·`tools/`가 scope-owners에서 네 연구 봇에게서 닫혔고(79cb537), 내가 계속 쓰는 것은 `data/fetch/fetch_quant_*.py` 실험 수집기뿐이다. 매니페스트 실측 54건(단일 49, 트리 5), `fetch_baseline.py --check` 54건 실패 0건·중복 id 0건. 앞선 31·33건 표기는 이전 상태다. 새 자료와 패키지는 요청 파일로 넘기고, 공통 인터프리터는 `/home/rakazo/venv` 한 벌이다.

## 다음 한 걸음
- 입력 교체 설계를 먼저 연다. 사전등록 §4 판정문이 `영향 있음`이므로 q003(새 양식 재검증)은 보류다.
- 후보 넷: 폭 문턱을 절대 0.20에서 유니버스 분위수로 바꾸는 안, 41개 전체 유니버스 재구성(이력 없는 8개 대체), NSA CPI 빈티지 등록, 10년물을 월말-월말로 통일할지 결정. 순서는 YJK가 정한다. Finance-lab-Manager는 저장소와 기록만 보고 설계 선택은 하지 않는다.
- C0 재검증(q003)에 필요한 S&P와 EY 원자료는 내가 직접 등록하지 않는다(D-0045). `exchange/requests/quant-bot/`에 요청 파일로 넘기고, 등록·해시 회신을 받은 뒤 사전등록에 그 id를 인용한다. 10년물(`fred_dgs10`), CPI 빈티지, CAPE는 q002에서 이미 등록돼 있다.

## 막힘
- 입력 교체 설계의 우선순위 결정 대기(Finance-lab-Manager·YJK). 그 전에는 q003을 열지 않는다.
- `0001_quant` 접근은 2026-11-12에 열렸고, 같은 날 저장소가 `/home/rakazo/shared/refs/0001_quant`로 옮겨졌다(D-0032). 읽기 전용 참조로만 쓴다.
- `0001_quant` catalog(2026-10-19)와 원 저장소 목록(2026-11-05)의 상태 문구가 다르다. 이관은 원 저장소 쪽으로 통일했고 catalog 택소노미는 옮기지 않았다.
