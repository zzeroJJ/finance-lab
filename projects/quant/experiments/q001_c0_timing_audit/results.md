# q001 결과 — C0 국면 신호 시점 감사 (R0187·R0320 입력의 가용성·빈티지)

> 요약: 두 갈래 모두 `조건부 통과`. 하드한 미래참조는 없다(A1·A3 만족). 남은 것은 리비전·생존 편향이고, 코드와 기록이 그 사실을 명시한다. C0 재검증 첫 후보 조건(`통과`)은 충족하지 못했다.
> 사전등록 그대로인가 / 사후 변경이 있으면 무엇: 사전등록(a51ccf4) 그대로. 판정 규칙·감사 항목을 결과를 본 뒤 고치지 않았다. 사전등록 §8의 막힘은 실행 중 해제됐다(아래 §1).
> 검증 요청 여부: 아니오. 감사는 등급을 만들지 않는다. 재검증은 q002다.

## 1. 실행 기록

- 사전등록 커밋: a51ccf4 (2026-11-12 21:44:25 KST)
- `code_commit`: 해당 없음 — 이 저장소 코드를 실행하지 않았다. 감사 대상은 `zzeroJJ/0001_quant` 커밋 `7269013a59cc772eabfce5fd01a48208e4af82c0`(2026-11-11 02:32:14 KST, `D0490 progress note`)이고, 읽기 전용 `git clone --depth 50`으로 받았다.
- `data_hashes`: 해당 없음. `data/manifest.yaml`을 쓰지 않았고 원자료를 등록하지 않았다. 이 감사는 코드·기록만 읽는다.
- `seeds`: 해당 없음. 계산이 없어 시드가 없다.
- `env`: 계산 없음. 확인용 `git`(클론·로그), `zcat`(CSV 헤더), 텍스트 읽기만 썼다. pandas는 이 컨테이너에 없어 실행하지 않았다. 시각은 전부 git 커밋 시각(D-0023).
- 자기검정: 해당 없음(계산 없음). 대신 사전등록 §7의 확인 절차를 따랐다. 같은 입력을 두 곳(`lab_harness/c0lab.py` 연구 하네스, `lab_harness/live_r0187.py` 실전 계산기)에서 찾아 지연 규칙이 같은지 대조했다.
- **막힘 해제**: 사전등록 §8에 적은 403/404는 실행 시점에 사라졌다. `git ls-remote https://github.com/zzeroJJ/0001_quant.git` → 200, `HEAD 7269013`. `gh api`는 여전히 `Bad credentials`인데, 이는 토큰이 아니라 `~/.config/gh/hosts.yml`이 만료된 것이다. 원인은 내가 사전등록에 적은 "토큰 저장소 범위"가 아니라 저장소가 비공개에서 읽히는 상태로 바뀐 쪽이다. 요청 파일 `exchange/requests/quant-bot/20261112-2144-quant-code-access.md`의 완료 기준은 충족됐다(파일은 규칙 2에 따라 손대지 않는다).

## 2. 주 결과

검정이 아니라 감사다. `통과` / `조건부 통과` / `실패` / `판정 불가`만 쓴다.

| 감사 항목 | R0187 (추세 + 인플레 + EY) | R0320 (Fidelity 폭 B1) |
|---|---|---|
| A1 가용성 | 통과 | 통과 |
| A2 빈티지 | 조건부 | 조건부 |
| A3 정렬 | 통과 | 통과 |
| A4 자료원 | 통과 | 통과 |
| 갈래 판정 | 조건부 통과 | 조건부 통과 |

### R0187

- **A1 통과.** 세 입력 모두 신호월 T의 전월 값만 쓴다. 인플레는 `yoy[T-1]`과 `yoy[T-2]…yoy[T-121]` 평균을 비교하고(`lab_harness/infl_trend.py:71`, 주석에 "CPI from calendar month T is not used"), EY는 `known = PeriodIndex(m.index) - 1`로 CAPE와 GS10을 T-1에서 찾는다(`lab_harness/ey_tilt.py:72`). 추세는 T월 말 종가까지의 SMA12다(`lab_harness/longhist.py:201`). 이 지연은 실행 시 강제된다. `check_meta_inputs`가 T-1 값이 없으면 `StaleInputError`로 멈춘다(`lab_harness/monthly_inputs.py:92`). 연구 하네스(`c0lab.py:82`)와 실전 계산기(`live_r0187.py:57`) 두 곳이 같은 함수를 쓴다.
- **A2 조건부.** 두 계열이 확정치가 아니다. CPI는 Shiller 재구성 계열(2024 파일 + FRED CPIAUCNS 연장), CAPE는 Shiller CAPE(2024 파일 + 2026-10-05 갱신본)다. 코드가 그 사실을 문서에 적었다(`lab_harness/infl_trend.py:3` "Shiller CPI is reconstructed and partly estimated. It is not an ALFRED real-time vintage", `lab_harness/monthly_inputs.py:1-8`). 저장소에 ALFRED 빈티지 원장(`results/runs/_alfred/`)이 있고, 같은 인플레 기계를 쓰는 상위 책 R0097은 as-of 빈티지 재등급에서 살아남았다(report `results/runs/_diag_alfred/report.md`: HOLD EQ 9.903 vs 9.903). 다만 C0 자체의 인플레 상태 전환을 빈티지로 다시 센 기록은 없다. 그래서 `통과`가 아니라 `조건부`다. 실시간에 **존재하지 않던 값이 한 달** 있다. 2025-10 CPI는 BLS가 발표하지 않았고(연방 셧다운), Shiller 추정치 325.212로 채웠다(`lab_harness/monthly_inputs.py:4-5,58`). 그 달은 비교값(T=2025-11)과 120개월 평균(T≥2025-12)에 들어간다.
- **A3 통과.** 신호는 T월 마지막 거래일 종가, 체결은 다음 거래일 종가다(`lab_harness/longhist.py:239,254` `exe[p + 1]`). 오프셋 격자 −5…+5는 `shifted_frame`이 결정일만 옮기고 입력 지연은 옮기지 않는다(`lab_harness/r111.py:36-44`). 즉 격자는 체결 시점 민감도이고 입력 공표 지연을 덮지 않는다. 이 구분을 사전등록에 적지 않았으므로 등급 근거로 쓰지 않고 §4 한계에 남긴다.
- **A4 통과.** `results/runs/R0083/data/SOURCES.md`가 벤더·파일·빌드 시각(2026-09-29 KST)·교차검증·주의를 적었다. 원천 파일이 저장소에 있다(`gspc.csv`, `tnx.csv`, `irx.csv`, `spy.csv`, `shiller_ie_data_2024.xls`, `fred_GS10.csv`, `fred_TB3MS.csv`, `longhist_daily.csv`). 10년물 월평균 사용, 1950-53 Shiller 보간, 2024-07 이후 배당 추정이라는 한계도 같은 문서에 있다.

### R0320

- **A1 통과.** 폭은 일별 조정종가에서 252일 이동평균 대비 비율로 만들고, T월 말 신호는 T 이하 마지막 관측(7일 이내)만 쓴다(`lab_harness/b1_sector.py` `asof_month_end`, 없으면 꺼짐). B1 조건은 최근 63거래일 최소값과 21일 전 대비 상승이라 전부 후방이다. 체결은 같은 `simulate` 규칙(다음 거래일 종가)을 쓴다.
- **A2 조건부.** 생존 편향이 있고, 코드가 그것을 명시한다. 유니버스는 2003·2014·2025 프로스펙터스/SAI 목록의 합집합 중 Yahoo 이력이 있는 33개이고, 이력이 없는 8개는 이름까지 적혀 있다(`lab_harness/floor_live.py:8-9,46` `FID_NODATA`). 세 시점 목록의 합집합이라 "오늘 살아남은 펀드"만은 아니지만, 2026년 데이터 가용성으로 거른 부분은 청산과 상관된다. 카탈로그도 같은 한계를 적었다("생존 편향", `docs/kept/catalog.md:76`). 편향의 크기는 측정되지 않았다. 다만 독립 계열인 French 49 산업 폭과의 일치가 측정돼 있다. `pct252` 상관 0.959, 평균 절대차 0.063, B1 에피소드 19개 중 16개가 21거래일 안에 대응(`results/runs/_floor_live/result.json` `info.agreement`). 신호 판정이 갈래 수준에서 뒤집히는 사례는 이 대조에서 나오지 않았다.
- **A3 통과.** 위와 같다. NAV가 아니라 Yahoo 조정종가이며 배당·분배 재투자 조정치라 과거 레벨은 당시 화면과 다르다. 폭은 252일 이동평균 대비 상대 위치라 스케일 조정에 거의 불변이다. 이 점은 §4에 적었다.
- **A4 통과.** 펀드 CSV가 저장소에 있고(`results/runs/_floor_live/data/fid_select_adjclose.csv.gz`, 33열, 1987-01-01 이후), 조정 방식·제외 목록·1987년 이전 절단 이유(1981-86 NAV 정체)가 `floor_live.py` 머리에 있다.

## 3. 강건성

사전등록 §5 항목만 적는다.

- 코드 두 곳 대조: 연구 하네스와 실전 계산기의 지연 규칙이 같다(위 A1).
- 커밋 해시와 읽은 파일: `7269013`. 읽은 파일은 `lab_harness/{c0lab,ey_tilt,infl_trend,cape_cmr,longhist,b1_sector,floor_live,monthly_inputs,live_r0187,r111}.py`, `results/runs/R0083/data/SOURCES.md`, `results/runs/_alfred/{SOURCES.md,FROZEN_RULE.md}`, `results/runs/_diag_alfred/report.md`, `results/runs/_diag_publag/report.md`, `results/runs/_floor_live/result.json`, `docs/kept/catalog.md`.
- 카탈로그 대 원 저장소: catalog(2026-10-19)의 R0320 문구 "Fidelity Select 33개 NAV(Yahoo, 당일)"는 코드와 맞는다. 다만 코드가 쓰는 것은 NAV가 아니라 **조정종가**다. 문구 차이는 등급에 쓰지 않고 §4에 적는다.

## 4. 해석

- 지지하는 것: C0의 국면 신호는 신호일 T에 알 수 있던 값만 쓴다. 미래 정보를 당겨 쓰는 하드한 누수는 찾지 못했다. 세 입력 모두 T-1 이하이고, 체결은 T+1이다. 그 지연은 문서가 아니라 실행 시 점검(`StaleInputError`)으로 강제된다.
- 지지하지 않는 것: "C0는 실시간 데이터로 재현된다"는 주장. CPI·CAPE는 재구성·개정 계열이고, 폭의 펀드 유니버스는 2026년 가용성으로 걸러졌다. 이 감사는 그 영향의 **크기**를 재지 않았다.
- 사전등록 가설과 다른 점: 없음. 다만 사전등록 §3의 `실패` 예시("미래에 살아남은 펀드 목록으로 과거 폭 계산")를 R0320에 그대로 적용하지 않았다. 목록이 세 시점 합집합이고 제외 8개가 이름으로 남아 있어 "오늘 생존자 목록"과 다르며, French 49 대조로 에피소드 뒤집힘이 관측되지 않았다. 이 판단은 사후 해석이므로 근거를 여기 남긴다.
- 한계: (1) 감사는 코드와 기록을 읽은 것이고 데이터 재실행이 아니다. (2) 오프셋 격자는 입력 공표 지연을 덮지 않는다(A3). (3) 8개 제외 펀드와 2025-10 CPI 추정치의 영향은 미측정. (4) 10년물 일별 수익률은 월평균 금리를 그 달에 균등 분배해 만든다(`SOURCES.md` 주의). 월 단위 신호에는 영향이 없지만 일별 변동성·MDD는 과소평가된다. 결과 수치를 인용할 때 이 점을 같이 읽어야 한다.
- 부수 발견(감사 범위 밖, 등급에 쓰지 않음): `results/runs/_diag_publag/report.md:3`이 "ALFRED not downloaded"라고 적었는데 `results/runs/_alfred/`에 all-vintage 원장이 있다. 문서가 낡았다.

## 5. 버린 변형

없음. 감사는 변형을 만들지 않았다.

## 6. 종합

- 종합 등급: **조건부 통과** (R0187·R0320 각각 조건부 통과).
- `ledger.md`에 넣을 한 줄: q001 — C0 신호 시점 감사 — 조건부 통과 — A1·A3·A4 통과, A2는 리비전(CPI·CAPE)과 생존 편향(33/41 펀드)이 명시돼 있으나 영향 미측정.
- `pass-watch.md` 갱신 여부: 아니오. 등급을 올리지도 내리지도 않는다(사전등록 §4).
- 검증 요청이 필요한가: 아니오. 대신 q002 사전등록에 아래 영향 측정을 먼저 넣는다(사전등록 §4).
  1. ALFRED CPIAUCSL 빈티지로 `inflation_high`를 as-of 재구성해 1990-2026 상태 전환 횟수를 센다. 상위 책 R0097이 이미 살아남았으므로 선행 근거가 있다.
  2. CAPE 지연 1·2·3개월 민감도. raw 목표(S=1/1.5)가 바뀌는 개월 수를 센다. 오프셋 격자는 이 축을 덮지 않는다.
  3. FID 33개 유니버스의 영향. 제외 8개 이력이 없으므로 직접 측정 대신 French 49와 SEC9/SEC11 ETF 재현(D0272) 두 대안으로 상·하한을 잡는다.
  4. 2025-10 CPI 추정치(325.212)가 T=2025-11 비교값과 120개월 평균에 주는 영향.
  5. 10년물 일별 수익률의 월평균 분배를 월말-월말로 바꿨을 때 일별 변동성·MDD 차이(결과 수치 인용 기준).
