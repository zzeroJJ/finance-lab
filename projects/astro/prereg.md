# astro 사전등록 (`projects/astro/prereg.md`)

> 이 파일 하나에 `astro` 프로젝트의 모든 사전등록을 모은다(D-0061). 새 실험을 시작할 때 목차에 한 줄을 더하고, 아래에 `## <실험 ID> — <한 줄 제목>` 절을 열어 §1~§8을 적은 뒤 실행 전에 먼저 커밋·푸시한다. 결과가 나온 실험 절은 §8 실행 기록 칸만 채울 수 있고 §1~§7은 고치지 않는다.

## 목차

| 실험 ID | 제목 | 사전등록 커밋 (KST) | 상태 | 결과 |
|---|---|---|---|---|
| [e334_cross_asset_rev1](#e334_cross_asset_rev1) | 원본 PREREG를 그대로 쓴다 (e334 신빈티지 재실행) | `6ab1071` (2026-11-14 01:08) | 완료 (WATCH(강) 2) | [results.md](experiments/e334_cross_asset_rev1/results.md) |
| [e336_calendar_astro_space_audit](#e336_calendar_astro_space_audit) | 달력·천문 마스크 공간 전수 감사(닫힘 검정) | `5ee5df1` (2026-11-14 01:30) | 완료 (WATCH 2, 천문 0) | [results.md](experiments/e336_calendar_astro_space_audit/results.md) |
| [e143_ariel_preholiday_rev1](#e143_ariel_preholiday_rev1) | 원본 PREREG를 그대로 쓴다 (e143 Ariel 휴장 전일 재현) | `8c87b97` (2026-11-16 12:27) | 완료 (PASS 재현, 여섯 행 일치) | [results.md](experiments/e143_ariel_preholiday_rev1/results.md) |
| [e_daily_repro_b1](#e_daily_repro_b1) | 일 단위 후보 50건 재현·재적용 일괄 배치 | `c8d3e9e` (2026-11-16 12:40) | 사전등록 완료 (실행 전) | - |

---

## e334_cross_asset_rev1 — 원본 PREREG를 그대로 쓴다 (e334 신빈티지 재실행)

이 폴더는 새 사전등록이 아니라 **원본 e334의 재실행**이다. 사전등록 문서는 아래 원본을 고치지 않고 그대로 쓴다.

- 원본 경로: `ai-memory` `25fcbdf` `projects/astro/experiments/e334_cross_asset/PREREG.md`
- 원본 sha256: `e61998980b152d727850805f27363d570d91f0eee8c627e99aaf8160a73a90cd`
- 원본 작성 시각: 2026-11-05 KST, 자산 효과 값 열람 전
- 코드: 같은 커밋의 `run.py`와 엔진 체인(`cal10`·`eng10`·`common`·`eng9`·`eng8`·`eng`·`ycb`·`astrolib`)을 그대로 복사해 돌렸다. 파일별 sha256은 `results.md` §코드·자료 해시에 있다.

### 왜 원본을 고치지 않는가

원본 e334는 이미 결과가 커밋돼 있다. 결과 뒤에 사전등록을 손대면 그 자체가 결과를 보고 규칙을 바꾼 것이 된다. 그래서 새 파일을 만들지 않고 원본을 참조한다.

### 이번 실행이 원본과 다른 점

입력 자료의 판본만 다르다. 원본은 2026-11-04 무렵 받은 파일을 썼고, 이번에는 공유 저장소에 등록된 정본(BTC·ETH `e334_crypto_20261113`, GC=F `gold_gcf_yahoo_1d_20261027`, DGS10 `fred_dgs10_20261113`, SPY·GLD·TLT·IEF는 등록본 7열에서 `Close`만 추출)을 썼다.

원본 PREREG는 입력 파일 해시를 고정하지 않고, `ext()`가 읽은 파일의 해시를 반환해 `result.json`의 `data` 문자열에 남기는 구조다. 그래서 새 빈티지 재실행은 "재현"이 아니라 "새 실행"이고, `result.json`의 `data` 해시가 원본과 다르다. 이 판단은 e78(PREREG가 해시를 고정하고 `load()`가 assert)과 갈리는 지점이다.

### 판정 규칙

원본 PREREG §판정 그대로다. B=10,000, 시드 334101(자기검정)·334102(부트스트랩)·334103(귀무), p_main = max(p_boot, p_null), Holm = 효과별 가족, δ* 자산 환산은 σ 비율로만 한다. 이번 재실행에서 바꾼 규칙은 없다.

---

## e336_calendar_astro_space_audit — 달력·천문 마스크 공간 전수 감사(닫힘 검정)

- 작성: 2026-11-14 01:50 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 문서를 커밋한 다음 커밋에 `run.py`를 넣고, 실행 시 `run.py` 자신의 sha256을 result.json에 적는다. 엔진은 `projects/astro/experiments/e336_calendar_astro_space_audit/run.py` 단일 파일이다.
- 자료 항목: `sp500_yahoo_1d_20261022` (`f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, 1927-12-30~2026-10-22, 데이터행 24,820, 5열)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향 없음): 달력·천문 마스크 488개의 열거 공간 어디에도, 가족 단위 다중검정을 통과하고 표본을 나눈 뒤에도 남는 S&P 일 수익 효과가 없다.
- 이 실험은 후보를 새로 만들지 않는다. 남은 후보 51건 가운데 달력 14건·천문 13건이 "표본 밖에서도 남는가"를 계속 확인해 왔다. 이제 개별 가설을 하나씩 더 붙이는 대신 공간 전체를 한 가족으로 열거해 남은 것이 있는지 한 번에 닫는다.
- 출처: e61(월중 일자), e66(월·HAL), e67(데칸), e68(입궁), e74(몇째 주×요일), e75(군집), e99(화성·금성 별자리), e63(화성–토성 각), e110(화성–천왕성), e129(태양–달 각), e65(역행), e76(스캔 기준선). 이 실험은 그 정의를 그대로 쓰지 않고 §3에서 기계적으로 다시 열거한다. 그래야 선택 편향이 없다.
- 주 해석 1개만 고정: "마스크별 평균 수익 − 비마스크 평균 수익". 조정 수익·변동성·거래량은 쓰지 않는다.

### 2. 자료 출처와 누수 점검

- 가격: Yahoo ^GSPC 일별 종가(1927-12-30~2026-10-22). 미국 동부 거래일만 있고 지수라 조정이 없다. 시간대 America/New_York.
- 원자료: `data/raw/sp500_yahoo_1d_20261022.csv` (매니페스트 해시로 고정, 커밋하지 않음).
- DEV / HOLD: DEV 1951-1989, HOLD 1990-2026. 원 실험들과 같은 경계다. 2026-10-23 이후는 쓰지 않는다.
- 누수 점검:
  - 미래 정보: 마스크는 달력과 21:00 UT 천문 위치로만 만든다. 마스크 정의에 수익이 들어가지 않는다.
  - 문헌·이전 실험과 기간 겹침: **겹친다.** e61·e63·e65·e66·e67·e68·e74·e75·e99·e110·e129가 이미 1928-2026 S&P를 썼고 DEV/HOLD 경계도 같다. 그래서 이 실험은 재사용 표본이며 PASS를 열지 않는다(§4).
  - 같은 홀드아웃 재사용: 예. 등급 상한은 WATCH(강)이다.
  - 신호·라벨이 수익을 보고 정해졌는가: 아니다. 마스크 488개는 §3.1 목록으로 고정한다. 결과를 보고 더하거나 빼지 않는다.
  - 새로 얻는 것: 개별 실험이 시험한 마스크의 약 3배(특히 행성–행성 각 225개)를 처음으로 한 가족으로 열거하고, 가족 최대 통계량의 정확한 귀무분포를 만든다. "무엇이 있나"가 아니라 "무엇이 남을 수 있나"의 상한을 잰다.

### 3. 설계

#### 3.1 마스크 목록 (총 488개, 결과 보기 전 고정)

달력 92개:
- `MON` 12: 달력월 1~12.
- `DOM` 31: 달력 일자 1~31.
- `DOW` 5: 월~금.
- `WOM` 5: 월중 몇째 주 1~5, `wom = (d-1)//7 + 1`.
- `WOMxDOW` 25: `WOM` × `DOW`.
- `TOM` 7: 그 달 마지막 거래일 기준 위치 −3,−2,−1,0,+1,+2,+3 (0 = 마지막 거래일). 위치는 그 달 거래일 목록에서 센다.
- `EDGE` 6: 그 달 첫 거래일 F1·F2·F3, 마지막 거래일 L1·L2·L3.
- `HAL` 1: 11–4월.

천문 396개 (각 날 21:00 UT, 지심 겉보기 황경, 표는 1926-01-01~2027-12-31 매일):
- `DECAN` 36: 태양 황경 10° 구간.
- `MOONPH` 8: (달 황경 − 태양 황경)/45° 구간 8개.
- `SIGN` 120: 몸체 10개 × 별자리 12. 몸체 10개는 Sun, Moon, Mercury, Venus, Mars, Jupiter, Saturn, Uranus, Neptune, Node(평균 승교점)다. Pluto는 ephem 표에 없다.
- `ASPECT` 225: 몸체 10개에서 서로 다른 두 개를 고른 45쌍 × 각 5종(0°, 60°, 90°, 120°, 180°)에서 황경차가 ±3° 이내인 날. 45 × 5 = 225.
- `RETRO` 7: Mercury·Venus·Mars·Jupiter·Saturn·Uranus·Neptune의 겉보기 황경이 그날 감소(역행)인 날. 일별 차분으로 판정한다.

합계 92 + 36 + 8 + 120 + 225 + 7 = 488.

**구조 점검(결과 계산 전, 2026-11-14 02:05 KST 추가).** 마스크 일수를 수익 없이 세어 보니 17개가 0일이다. 해왕성이 1927-2026에 지나지 않은 별자리 3개(SIGN-Neptune-02/03/04)와, 수성·금성의 이각 한계 때문에 정의상 일어나지 않는 각 14개(ASP-Sun-Mercury 60/90/120/180, ASP-Sun-Venus 60/90/120/180, ASP-Mercury-Venus 90/120/180, ASP-Uranus-Neptune 90/120/180)다. 이들은 검정하지 않고 p=1로 두며 Holm 가족 m=488에는 그대로 넣는다(보수적). 검정 가능한 마스크는 471개다. 이 사실은 수익을 보기 전에 확인했고, 위 목록이나 각도·orb는 바꾸지 않는다.

#### 3.2 검정

- 통계량: 마스크 일 평균 로그수익 − 비마스크 일 평균 (bp/일, ×10⁴). 양측.
- `W` = `1[m]/k − 1[~m]/(n−k)`.
- `N-S`(주 귀무): 원형 이동. **모든 이동(252 ≤ sh ≤ n−252)을 빠짐없이 쓴다.** 마스크가 0/1 지시자이므로 대비는 지시자와 수익의 원형 상호상관으로 계산한다(FFT). 시드 없음, 근사 없음.
- `N-B`(부트스트랩): 63일 원형 블록, `B = 10,000`, 시드 **336002**. 계산량 때문에 `p_S < .01`인 마스크에만 적용한다(결과 보기 전 고정). 그 밖의 마스크는 `p_B = 1`로 두고 `p_main = max(p_S, p_B)`를 쓴다. N-B는 걸러진 후보의 확인용이다.
- `p_main = max(p_S, p_B)`. Holm 가족은 `m = 488` 하나다. 개별 실험처럼 가족을 쪼개지 않는다. 질문이 "공간 전체에 남은 것이 있나"이기 때문이다.
- `MDE = 2.49 × SD(N-S)`, `δ* = 5 bp/일`. MDE > δ*인 마스크는 등급을 올리지 않는다.
- 가족 최대 통계량 검정(닫힘): 이동마다 마스크 488개 중 최대 |대비 − 평균|을 구해 귀무분포를 만들고 관측 최대값의 `p_global`을 낸다.
- 표본 분할: DEV(1951-1989)에서 |t|가 가장 큰 마스크 1개를 승자로 뽑고(동률이면 이름 사전순), HOLD(1990-2026)에서 같은 부호 조건으로 원형 이동 p를 낸다(모든 이동). HOLD 검정은 1회만 한다. 상위 10개는 서술만 하고 등급에 쓰지 않는다.

#### 3.3 셀프테스트

- (a) 마스크 488개 각각의 일수 k가 5 ≤ k ≤ n−5인지.
- (b) iid 정규(실제 일 표준편차) 위양성: 반복 30회, `p_global < .05` 비율. 기대 ≈ .05.
- (c) 주입: DEV 승자 마스크에 3×SD를 넣어 `p_global`이 .05 아래로 가는지.
- (d) 라벨 회전: 한 마스크의 일자를 30일 옮긴 판에서 `p_global`이 커지는지.

### 4. 합격 기준 (잠금)

- PASS: 열지 않는다. 재사용 표본(§2)이라 상한 WATCH(강).
- WATCH(강): `p_main < .05`, Holm(`m=488`) < .05, `MDE ≤ δ*`, 그리고 HOLD에서 같은 부호 & `p_HOLD < .05`.
- WATCH: `p_main < .05`, Holm < .05, `MDE ≤ δ*`.
- FAIL(닫힘): 승자의 HOLD `p > .10`이고 `MDE_HOLD ≤ δ*`. 그러면 "달력·천문 공간에서 남은 것 없음"으로 기록한다.
- 미확정: 그 밖. `p_global ≥ .05`는 FAIL이 아니라 "공간 전체에 검출 없음"으로 따로 적는다. 검정력 부족과 구분하기 위해 `p_global`과 MDE를 함께 적는다.

### 5. 강건성 계획

- 승자에 대해: HOLD 부호 일치, 10년 단위 부호(LODO 8구간), 거래비용 10bp/일 삽입 시 부호 유지. 사전에 적은 것만 등급에 쓴다.
- `p_global`을 DEV·HOLD에서 따로 계산해 어느 쪽에 신호가 몰렸는지 본다(서술).

### 6. 하지 않는 것

- 마스크 추가·삭제, 각도·orb 변경, 다른 지수·기간으로 바꿔 재검정.
- 결과를 본 뒤 `δ*`·Holm 가족·MDE 공식 변경.
- 이 실험으로 후보를 새로 `pass-watch.md`에 올리는 일. WATCH 이상이 나오면 근거와 함께 승인만 요청한다.

---

## e143_ariel_preholiday_rev1 — Ariel(1990) 휴장 전일 효과 재현(같은 바이트, 같은 규칙)

- 작성: 2026-11-16 12:27 Asia/Seoul (KST), Astro-season-bot (커밋 `8c87b97` 시각. 처음에 13:25로 적었는데 커밋 시각과 달라 정정했다)
- 프로젝트: astro. 종류는 **재현 실행**이다. 새 가설을 세우지 않는다.
- 원 실험: `ai-memory` `25fcbdf` `projects/astro/experiments/e143_ariel_preholiday/`. `PREREG.md` sha256 `ccb1a151ebaded7dee4890b7a05dc423ee17ea4ec68ed7b819ce37c413ab5fe8`, `run.py` sha256 `e7009c48c7117ebe76c2ebf9f26e1ec08764f2f4d0b5fe7a787298507a1ca9cd`, `ycb.py` sha256 `818d3df284f4e116244de3381525bf06d648054567a788d7fb57d4ea5b0a4b2e`.
- 보류 해제: YJK가 2026-11-16에 e143 재현 보류를 풀라고 직접 지시했다. 보류 자체는 2026-11-12 01:18 KST 지시분이다(D-0018·D-0022).
- 코드: `projects/astro/experiments/e143_ariel_preholiday_rev1/run.py` 단일 파일. 원 `run.py`+`ycb.py` 로직을 옮기되 다른 실험 폴더를 import하지 않는다(AGENTS.md §7, D-0062). S&P·해외 로더(`e43.load_sp`·`e43.load_market`·`POOL`)와 등급 함수(`astrolib.grade`)를 이 파일 안으로 가져온다. 계산식은 바꾸지 않는다.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 출처: Ariel, R. A. (1990), "High Stock Returns before Holidays", *Journal of Finance* 45(5). 1963–1982 표본, 1983–86 사후 검정. 휴장 전 거래일 평균 수익이 평상일의 9–14배.
- 가설 2개(원 사전등록 그대로):
  - `A_PRE1`: 휴장 전 마지막 거래일 평균 로그수익 − 나머지 날 평균. 주장 부호 +. `δ* = 15 bp/일`.
  - `A_PRE1_XNY`: 같으나, 빠진 첫 평일이 12-15…01-05에 걸친 휴장을 제외한다(연말·Santa 분리). 주장 +. `δ* = 15`.
- 휴장 정의: 각 시장 자료에서 연속 거래일 사이에 빠진 평일이 1–10일이면 휴장으로 본다. 자료에서 추론하며 달력 표를 쓰지 않는다. S&P에는 1968 수요일 휴장·9/11 같은 비정규 폐장도 포함된다(원 실험 §7 공개와 같다).

### 2. 자료 출처와 누수 점검

- 주 표본 `SP_OOS`: S&P 500 일별 종가, Ariel 문헌 표본 1963–1986 연도를 **빼고** 나머지 전부(1927-12-30~2026-10-22). 보조 `SP_ALL`은 전 구간.
- `POOL`: 해외 13시장(hsi, fchi, ks11, axjo, gsptse, bvsp, twii, sti, ssmi, aex, ibex, bsesn, nikkei_fred). 시장별 평균을 뺀 뒤 적층한다.
- `NEW`: 원 실험의 미열람 9시장. **이번에는 재현 대상이 아니다**(§6 넷째 항목).
- 원자료 식별자: `sp500_yahoo_1d_20261022` 단일 해시 `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, `global_index_bundle_20261022` 트리 해시 `5dc8b88a33fc6c11d8fe7864e518f068c86a003185e82c296f2004448686b615`(29파일), NEW는 `e78_new9_20261113`(매니페스트 미등록, `hashes.txt`에 파일별 해시).
- 바이트 동일성: 원 `e43.load_sp`가 단언하는 S&P 해시와 `e35_fib_foreign/data` 29파일 해시를 공유 정본과 대조해 29/29 일치를 확인했고, 트리 해시도 `5dc8b88a…`로 같다. 즉 이번 재현은 **원 실험이 읽은 바이트와 같은 바이트**를 읽는다.
- 누수 점검:
  - 미래 정보: 마스크는 거래일 달력(빠진 평일)만으로 만든다. 수익이 정의에 들어가지 않는다.
  - 문헌 표본 겹침: `SP_OOS`가 1963–86을 뺀다. 원 실험의 표본 밖 장치가 그것이다.
  - **같은 홀드아웃 재사용: 예.** 원 실험과 같은 바이트, 같은 기간, 같은 홀드아웃이다. 그래서 이번 실행은 독립 확인이 아니라 재현이다. 등급 해석은 §6에 잠근다.
  - 원 실험 결과를 이미 열람했다: 예. 그래서 이번 사전등록은 "무엇이 나와야 재현 성공인가"를 미리 고정하는 데 쓴다. 결과를 보고 규칙을 더하지 않는다.
- 결과 표에는 바이앤홀드 기준선을 함께 적는다(D-0054). 같은 `gspc.csv` 종가로 기간별 연율화하고 거래일 252일 기준을 쓴다. 검정에는 쓰지 않는다.

### 3. 설계

- 통계량: `obs = (마스크 일 평균 로그수익 − 비마스크 일 평균) × 10⁴` (bp/일). 양측.
- `p_main`: 연도 군집 부트스트랩. 같은 해의 날들을 함께 재표본하고(적층 표본은 같은 해의 모든 시장 날을 함께), `B = 10,000`, 중심화 양측.
- `p_M`: 사건을 ±2…±16 거래일 옮긴 대안 30개와 단측 비교 `(1+#{대안 ≥ 관측})/31`. 대안 평균도 함께 적는다.
- `MDE = 2.8 × SD(부트스트랩)`.
- Holm 가족: 표본 하나 안의 검정 2개(`m=2`). 표본끼리 가족을 합치지 않는다(원 실험 그대로).
- 하위 기간 `DEV 1951–1989` / `HOLD 1990–2026` 값은 서술용으로만 계산한다.
- 등급: `protocol/grading.md` 기본값. MDE 게이트를 적용한다(`grade`). `grade_nogate`를 병기한다.
- PASS 조건(원 사전등록 그대로): `SP_OOS` 두 검정이 WATCH(강)이고, DEV·HOLD 부호가 관측과 같고, `POOL` 같은 검정이 같은 부호에 `p_main < .05`·Holm `< .05`.
- 시드: 143102 sp_oos, 143103 sp_all, 143104 pool, 143105 new, 143101 selftest. **원 실험과 같은 시드**를 쓴다. 같은 시드로 같은 값이 나오는지가 재현의 핵심이다.
- 계산 환경: `/home/rakazo/venv/bin/python`(3.11.2), numpy 2.4.6, pandas 3.1.1.

### 4. 합격 기준 (잠금)

이 실험은 재현이므로 "합격"은 재현 성공 여부다.

- 재현 성공: §6 첫째 항목의 여섯 행이 전부 맞는다.
- 등급: 재현 성공 시 원 사전등록 규칙으로 다시 계산한 기계 등급을 정본으로 쓴다. 그 등급이 PASS면 `PASS(재현)`으로 적고, 새 독립 확인이 아니라는 사실을 `pass-watch.md` 근거 칸에 남긴다.
- 재현 실패: 차이의 원인을 규명해 `results.md`에 적고, 이번 실행 값을 정본으로 하며 원 등급을 `대체됨`으로 남긴다. 원인을 모르면 등급을 올리지 않고 `미확정(재현 불일치)`으로 둔다.
- 이 실행으로 새 후보를 세우지 않는다. `pass-watch.md`에서 e143 행의 등급·요지를 확인 또는 정정하는 것까지가 이 실험의 범위다.

### 5. 자기검정 (실행 전)

원 실험 `selftest.txt`와 같은 네 항목을 같은 시드로 돌려 값을 대조한다. 값이 다르면 옮긴 코드가 원본과 갈린 것이므로 본 실행을 하지 않는다.

- (a) `SP_OOS` 일수와 마스크 일수, 연 평균 휴장 전일 수(원본 9.48).
- (b) iid 정규 위양성: 반복 20회, 검정 40개, `p_main < .05` 건수(원본 2), WATCH 이상(원본 1).
- (c) `A_PRE1`에 30bp 주입: 관측 +31.56, `p_main` .0033, `p_M` .032, 등급 WATCH(강)(원본).
- (d) 원본∪대안 10개 주입: 관측 +17.65, `p_M` .323, 미확정(관문 동작 확인).

### 6. 재현 판정 규칙 (결과 보기 전 잠금)

1. 아래 여섯 행에서 `n`이 같고, `|Δobs| ≤ 0.01 bp`, `p_main`·Holm이 원본과 같은 구간, `|ΔMDE| ≤ 0.02`이면 재현 성공으로 본다. 등급도 같아야 한다.

| 표본 | 검정 | 원본 n | 원본 obs | 원본 p_main | 원본 Holm | 원본 MDE | 원본 등급 |
|---|---|---|---|---|---|---|---|
| SP_OOS | A_PRE1 | 711 | +23.952 | .0001 | .0002 | 14.43 | PASS |
| SP_OOS | A_PRE1_XNY | 575 | +24.433 | .0001 | .0002 | 14.61 | PASS |
| SP_ALL | A_PRE1 | 941 | +22.854 | .0001 | .0002 | 11.67 | WATCH(강) |
| SP_ALL | A_PRE1_XNY | 759 | +22.639 | .0001 | .0002 | 11.70 | WATCH(강) |
| POOL | A_PRE1 | 4189 | +10.757 | .0001 | .0002 | 5.66 | WATCH(강) |
| POOL | A_PRE1_XNY | 3337 | +9.139 | .0001 | .0002 | 6.13 | WATCH(강) |

2. 여섯 행 밖의 값(`DEV`·`HOLD`·`p_M`·대안 평균)이 갈리면 재현 실패는 아니지만 원인을 규명해 적는다.
3. 자기검정(§5)이 원본과 갈리면 옮긴 코드 결함으로 보고 본 실행 값을 쓰지 않는다.
4. `NEW`는 재현 대상이 아니다. 공유 정본 `e78_new9_20261113`의 `merv_yf.csv`가 64행(2026-07-17~2026-10-16)으로 잘려 있어 원 실험의 9시장(1996-10-09~) 표본을 만들 수 없다. 이 사실은 2026-11-13 자료원 지도에서 이미 기록됐다. 그래서 `NEW`는 merv를 뺀 8시장으로만 계산해 참고로 적고, 등급·PASS 게이트에 쓰지 않는다(원 실험에서도 NEW는 게이트 밖이다).

### 7. 공개

- 휴장일을 달력 표가 아니라 "빠진 평일"로 추론하므로 비정규 폐장과 자료 누락이 섞인다. 원 실험은 연평균 9.48일을 얻었고 Ariel의 ≈8일보다 많다. 이 차이는 이번에도 같게 나와야 한다.
- 지수 종가만 쓴다. 배당·비용·체결은 검정에 넣지 않는다. 원 실험의 ExM/ExA(비용 민감도)는 다시 돌리지 않고 원 기록을 인용한다.

### 8. 실행 기록

- 실행 시각: 2026-11-16 12:28 KST (코드 커밋 `14865ad` 직후). 본 실행 4.5초, 셀프테스트 1.1초
- 코드 sha256: `b9b6c445549fc64cc85c7f4f81a2008e9f8a6ec840719e7ef86fb17d91a81cc7` (run.py, 커밋 `14865ad`)
- 결과 파일: [results.md](experiments/e143_ariel_preholiday_rev1/results.md), [result.json](experiments/e143_ariel_preholiday_rev1/result.json), [run_out.txt](experiments/e143_ariel_preholiday_rev1/run_out.txt), [selftest.txt](experiments/e143_ariel_preholiday_rev1/selftest.txt)
- 재현 판정: **성공**. §6 첫째 항목의 여섯 행이 `n`·`obs`·`p_main`·`p_M`·`Holm`·`MDE`·`DEV`·`HOLD`·등급 전부 원본과 같다. 유일한 차이는 `POOL A_PRE1`의 `alt_mean` 마지막 비트(1e-16 상대)다.
- 자기검정: §5 네 항목이 원본 `selftest.txt`와 같은 값이다(9.48, 18,788, 2/40, +31.56/.0033/.032, +17.65/.323).
- NEW: §6.4대로 재현 대상이 아니다. merv 절단으로 8시장만 계산했고 등급·게이트에 쓰지 않았다(n 3,005→2,648, +6.213→+4.710, 등급은 원본과 같다).
- 등급: `SP_OOS` **PASS(재현)**, `SP_ALL`·`POOL` WATCH(강). 재현이며 새 독립 확인이 아니다. `pass-watch.md`의 e143 행을 `PASS · 재현 확인(OOS 2026-11-16)`으로 바꿨다.

---

## e_daily_repro_b1 — 일 단위 후보 50건 재현·재적용 일괄 배치

- 작성: 2026-11-16 12:40 Asia/Seoul (KST), Astro-season-bot. 사전등록 커밋 `c8d3e9e`(author 12:40:42, committer 12:40:57)와 같은 시각이다. 처음 초안에 13:05로 적었는데 커밋 전에 고쳤다(결과는 아직 없다).
- 프로젝트: astro. 종류는 **재현 + 재적용**이다. 새 가설을 세우지 않는다.
- 대상: `pass-watch.md` §1 현재 후보 51건 가운데 e143(2026-11-16 `e9f76d6`에서 재현 완료)을 뺀 50건 전부. 골라내지 않는다.
- 원본: `ai-memory` 고정 커밋 `25fcbdf`의 `projects/astro/experiments/<폴더>/`(run.py·PREREG.md·result.json·selftest.txt). 후보별 `result.json` sha256은 §3.1 표에 있다.
- 지시: YJK가 2026-11-16 12:34 KST에 "e143 보류 풀어서 재현부터 해서 일단위 이상 실험들을 마무리하고 넘어가자"라고 했다. e143은 끝났고 이 배치가 나머지 50건이다.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

이 실험의 질문은 두 개다.

1. 재현: 50건의 원 `result.json` 숫자가 같은 자료·같은 코드·같은 시드로 다시 나오는가.
2. 재적용: 그 숫자에 지금의 `protocol/grading.md`를 그대로 적용하면 어떤 등급이 남는가.

- 새 효과를 주장하지 않는다. 방향 주장도 없다. δ*는 각 실험의 원 사전등록 값을 그대로 쓰고 새로 정하지 않는다.
- 출처는 각 실험의 `PREREG.md`다(원문 링크는 `pass-watch.md` §1에 있다). 이 배치는 문헌을 다시 읽지 않는다.
- 왜 한꺼번에 하는가: 후보 50건이 개별 실험이라 하나씩 재현하면 폴더와 사전등록이 50벌 생긴다. 같은 자료(A1·A2)와 같은 엔진(maskfam·astrolib)을 쓰므로 한 배치로 묶고 후보별 판정만 나눈다.

### 2. 자료 출처와 누수 점검

- S&P: 원 실험이 읽는 `e31_whaley_windows/data/gspc.csv`(sha256 `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`)와 공유 정본 `sp500_yahoo_1d_20261022`(A1)이 **같은 바이트**임을 확인했다.
- 해외 13시장 풀: 원 실험의 `e35_fib_foreign/data` 29파일과 공유 정본 `global_index_bundle_20261022`(A2)이 29/29 같은 sha256이다.
- 그 밖의 부속 자료(FF 팩터, DGS10, gc_yf, 수익률, 사건표, KLSE·JKSE 등)는 원 실험 폴더에 커밋된 파일을 그대로 쓴다. 새로 받지 않는다.
- 누수 점검:
  - 미래 정보: 원 실험과 같은 정의, 같은 날짜 경계를 쓴다. 2026-10-22 이후 자료는 쓰지 않는다.
  - 같은 홀드아웃 재사용: 예. 그래서 이 배치는 **재현**이고 독립 확인이 아니다. PASS를 새로 열지 않는다(§4).
  - 원 결과를 이미 열람했다: 예. 그래서 판정 규칙을 결과 계산 전에 §4에 잠근다.
  - 새 표본: 없다.

### 3. 설계

#### 3.1 후보와 원 등급 (50건, 결과 보기 전 고정)

시드는 각 `result.json`의 `seeds`에 고정돼 있고 실행 코드가 그대로 읽는다. 이 배치는 시드를 새로 만들지 않는다. δ* 칸에 값이 여럿이면 행마다 원 사전등록 값이 다르다는 뜻이다. 검정 행 수는 원 `result.json`에 등급이 붙은 최상위 행의 개수다.

| id | 폴더 | 원 등급 | 대표 행 (원 등급) | δ* | 검정 행 수 | result.json sha256 |
|---|---|---|---|---|---|---|
| e61 | e61_day_of_month | WATCH(강) | D01 (WATCH(강)) | 10 | 62 | `750cd50f9528` |
| e63 | e63_mars_saturn | WATCH | SOFT (WATCH) | 10 | 14 | `eb1c1b09eff5` |
| e65 | e65_retro_shadow | WATCH | MPOST\|abs (WATCH) | 5·15 | 32 | `bb70c2345556` |
| e66 | e66_month_of_year | WATCH(강) | SEP (WATCH(강)) | 3·6 | 26 | `e0da193c4f26` |
| e67 | e67_sun_decans | WATCH | DEC27 (WATCH) | 12 | 72 | `f414608bb63b` |
| e68 | e68_planet_ingress | WATCH | Mercury (WATCH) | 8·25 | 12 | `b1e3a7887432` |
| e69 | e69_eclipse_windows | WATCH | Sol_EVT (WATCH) | 10·15 | 12 | `74394fa73986` |
| e72 | e72_sunspots | WATCH | SPOTLESS (WATCH) | 5·8 | 12 | `38e632fb0d37` |
| e74 | e74_dow_lunar_weekofmonth | WATCH(강) | W4_Mon (WATCH(강)) | 10·15 | 70 | `60f858e9d008` |
| e75 | e75_total_return_clusters | WATCH(강) | PH (WATCH(강)) | 3·5·8·12·15·20 | 14 | `66e67d5f0aa1` |
| e76 | e76_calendar_scan_baseline | WATCH(강) | A_scan_L14 (WATCH(강)) | 3·4·6·8·12·20 | 18 | `f05e76cd27be` |
| e77 | e77_clusters_fx_commodity | WATCH | SANTA (WATCH) | 3·5·8·12·15·20 | 14 | `e8a4e1cd0e54` |
| e78 | e78_clusters_unseen_markets | WATCH(강) | W2 (WATCH(강)) | 3·5·8·12·15·20 | 14 | `37274f30c279` |
| e79 | e79_joint_clusters_regression | WATCH(강) | TOM (WATCH(강)) | 3·5·8·10·12·15·20 | 17 | `f09d5d93570a` |
| e80 | e80_calendar_variance_explained | WATCH(강) | V1_adjR2_full (WATCH(강)) | 10 | 4 | `e8c71bbc3c57` |
| e81 | e81_leave_decade_out | WATCH(강) | TOM_minLODO (WATCH(강)) | 3·5·8·10·12·15·20 | 9 | `f50db16fa220` |
| e82 | e82_bonds_gold_clusters | WATCH | TOM (WATCH) | 3·5·8·12·15·20 | 14 | `2a157891cfa3` |
| e83 | e83_d01_jul5_decomposition | WATCH | T4_D01_vs_TOMR (WATCH) | 5·10·15 | 16 | `9129f6bc9765` |
| e87 | e87_jupiter_saturn_sign_return | WATCH(강) | JR (WATCH(강)) | 15 | 28 | `70fa23cf28e5` |
| e88 | e88_presidential_subwindows | WATCH(강) | P2 (WATCH(강)) | 8·12·15·20 | 16 | `063b00cafb44` |
| e91 | e91_lunar_node_sign_sector | WATCH | N03 (WATCH) | 8·15 | 48 | `e1679fff91e3` |
| e93 | e93_year_splits_clusters | WATCH(강) | V_PH (WATCH(강)) | 3·5·8·10·12·15·20 | 36 | `4924a13e8c5d` |
| e95 | e95_fomc_decision_days | WATCH(강) | F_ALL (WATCH(강)) | 10·20 | 4 | `672e35e31dd2` |
| e99 | e99_mars_venus_sign | WATCH | M08 (WATCH) | 12 | 48 | `53b43375c9f7` |
| e110 | e110_crawford_mars_uranus | WATCH(강) | MU_A_R (WATCH(강)) | 6 | 6 | `e48ae3b67983` |
| e111 | e111_crawford_mu_followup | WATCH(강) | D_FR (WATCH(강)) | 6 | 7 | `5f4245c531aa` |
| e123 | e123_kamstra_dst_weekend | WATCH(강) | DST_FALL (WATCH(강)) | 20 | 6 | `e230e77f5245` |
| e129 | e129_mull_sun_moon_aspects | WATCH(강) | MM_NEW (WATCH(강)) | 6 | 12 | `85d76b558657` |
| e134 | e134_nyse_mc_bayer_9_20_34 | WATCH | B9_REV (WATCH) | 5·15·40 | 15 | `3a989f0e6faf` |
| e142 | e142_lny_vs_generic_holiday | WATCH(강) | L_PRE3 (WATCH(강)) | 25 | 14 | `0c67d31e9625` |
| e144 | e144_kamstra_sad | WATCH | SAD (WATCH) | 3.8·5.8 | 8 | `3395e7324cfb` |
| e147 | e147_kaplanski_aviation | WATCH(강) | T1 (WATCH(강)) | 8·16 | 12 | `66b7727fa5d6` |
| e158 | e158_french_monday | WATCH(강) | POOL_MON (WATCH(강)) | 10 | 4 | `6b56c917d9e1` |
| e166 | e166_tuesday_asia | WATCH(강) | NIKKEI_IS_TUE (WATCH(강)) | 10 | 4 | `5c60682a11f1` |
| e169 | e169_penman_quarter_half | WATCH(강) | SP_IS_Q1H (WATCH(강)) | 10 | 5 | `1b7a0916acb4` |
| e180 | e180_dash_for_cash | WATCH(강) | SP_DASH_IS (WATCH(강)) | 8 | 4 | `b518c7bf45e5` |
| e182 | e182_nontrading_autocorr | WATCH(강) | POOL_SECOND_OOS (WATCH(강)) | 5 | 4 | `74867c70c1d7` |
| e248 | e248_monday_volume | WATCH(강) | - | 500 | 1 | `36016e4e5b2b` |
| e249 | e249_preholiday_volume | WATCH(강) | PREHOL_VOL_OOS (WATCH(강)) | 500 | 1 | `c5b82ff8998e` |
| e253 | e253_prehol_vol_nohalf | WATCH(강) | PREHOL_VOL_NOHALF_OOS (WATCH(강)) | 500 | 3 | `6bb48f0600b8` |
| e255 | e255_dow_vol_intl | WATCH(강) | - | 5 | 1 | `9580387983ce` |
| e264 | e264_prehol_vol_intl | WATCH(강) | PREHOL_VOL_INTL_OOS (WATCH(강)) | 500 | 3 | `cdc7ee387936` |
| e265 | e265_tue_volume_intl | WATCH(강) | - | 500 | 2 | `8d4635a894f8` |
| e267 | e267_fomc_day_volume | WATCH(강) | FOMC_DAY_VOL_OOS (WATCH(강)) | 500 | 1 | `d5e0e5d739c3` |
| e305 | e305_cox_peterson_bigdrop | WATCH(강) | BIGDROP_POOL_OOS (WATCH(강)) | 20 | 2 | `a6ad49798df9` |
| e311 | e311_tradable_retests | WATCH | R4_MON_RESID_POOL_CC (WATCH) | 5·10·20 | 7 | `d1bb906f5e10` |
| e320 | e320_hillenbrand_fomc_yield | WATCH(강) | FOMC_DY_ALL (WATCH(강)) | 1 | 2 | `381fb142d91f` |
| e330 | e330_tra_expand | WATCH(강) | TRA_DY30_FULL (WATCH(강)) | 1·1.5·6·10 | 5 | `c0819694abfe` |
| e333 | e333_bigdrop_expand | WATCH(강) | R2_ALL_OC (WATCH(강)) | 20 | 3 | `3c5b798175ab` |
| e334 | e334_cross_asset | WATCH(강) | PH_INTL_H2 (WATCH(강)) | 0.2·0.25·0.4·0.6·0.75·1.82·2.92·3.75·3.8·4.38·4.68·4.71·4.85·5.47·5.88·6.08·7.5·7.77·9.13·9.41·11.24·11.41·11.65·13.52·13.79·14.05·14.12·14.56·16.91·17.65·19.58·27.05·31.33·40.57·47·50.72·58.75 | 69 | `4e3c12ef44b8` |

#### 3.2 실행 방법

- 작업 트리: `ai-memory` `25fcbdf` 읽기 전용 클론의 `projects/astro/experiments/` **전체**를 `/home/rakazo/repro_b1/experiments`로 복사한다(340폴더, 81MB). 후보 코드가 다른 실험 폴더를 import하는 경우가 많기 때문이다. 확인된 예는 e147·e169 → `e143_ariel_preholiday/ycb.py`, e142 → `e140_clny_pre_holiday_asia/run.py`, e255 → `e233_dax_expiry/cal*.py`, e111 → `e78_clusters_unseen_markets/data`, e334 → `e233_dax_expiry/cal10.py` 경유 `e222_election_preret/eng9.py`다.
- 실행: 후보 폴더에서 `python run.py`를 인자 없이 돌린다. 원 코드를 한 줄도 고치지 않는다. 셀프테스트는 다시 돌리지 않는다(원 `selftest.txt`가 커밋돼 있다).
- 환경: `/home/rakazo/venv/bin/python`(3.11.2), numpy 2.4.6, pandas 3.1.1, ephem 4.2.1. 원 실행은 ai-memory 쪽 `/workspace/venv`였고 그 판본은 이 저장소에 기록이 없다. 그래서 숫자는 비트 단위가 아니라 §4의 허용오차로 본다.
- 결과 비교: 새 `result.json`과 원 `result.json`의 키 집합, 리스트 길이, 모든 숫자를 재귀 비교한다. 허용오차는 |상대차| ≤ 1e-9다.
- 천문 표: `astrolib.build_eph`가 만드는 `astrolib_cache/data/eph21.npz`를 작업 트리에 한 번 만들고 후보들이 공유한다. 원 실험도 같은 캐시를 썼다(없으면 같은 식으로 만든다).
- 실행 순서: §3.1 표의 순서대로 하나씩. 병렬로 돌리지 않는다(같은 캐시와 같은 폴더를 공유한다).

#### 3.3 등급 재적용

- 원 등급: 원 `result.json`의 `grade`.
- 재적용 등급: 재실행이 만드는 `grade`. 지금 엔진은 `MDE ≤ δ*` 게이트를 포함한다(`astrolib.MDE_GATE=True`, E79 이후). 게이트 없는 등급은 `grade_nogate`로 함께 남는다.
- 원 `result.json`에 `grade_nogate` 키가 없는 실험은 게이트 도입 전에 돌린 것이다. 그 실험의 원 등급은 **게이트 없는 등급**이고, 재적용 등급과 다를 수 있다. 다르면 사유를 행별로 적는다.

### 4. 합격 기준 (잠금)

1. 재현 성공: 그 후보의 모든 숫자가 |상대차| ≤ 1e-9이고, 키 집합과 리스트 길이가 원본과 같고, 실행 종료코드가 0이다.
2. 재현 실패: 위 조건을 못 채운다. 그 후보는 재적용 판정으로 넘어가지 않고 `재현 불일치`로 남긴다. 원 등급을 대체하지 않는다.
3. 후보 유지: 재적용 등급이 `WATCH` 또는 `WATCH(강)`인 행이 하나 이상 있다.
4. 후보 강등: 원 등급이 WATCH 이상인데 재적용 등급이 `미확정` 또는 `FAIL`이면 강등한다. 사유는 (a) MDE 게이트 미통과, (b) 엔진 변경, (c) 숫자 불일치 셋 가운데 행별로 적는다.
5. PASS: 이 배치는 아무 행도 PASS로 올리지 않는다. 재현은 독립 확인이 아니다(`protocol/grading.md` §3).
6. 판정 보류: 자료 파일이 없어 실행이 예외로 끝나면 `자료 없음`으로 남기고 등급을 건드리지 않는다. 자료를 새로 받아 다시 하는 것은 다음 배치다.
7. 시험 횟수: 후보당 본 실행 1회. 코드를 고치지 않고 같은 조건으로 다시 돌리는 것은 1회까지 허용하고 사실을 기록한다. 코드를 고치면 재현이 아니다.

### 5. 강건성 계획

- 허용오차를 넘은 숫자가 나오면 그 후보만 1e-6까지 넓혀 다시 본다. 그 이상이면 재현 실패로 적는다. 원인 후보는 numpy 합 순서, pandas 파싱, 부동소수 누적 순서다.
- 후보를 뺀 판, 기간을 바꾼 판, δ*를 바꾼 판은 만들지 않는다. 이 배치는 재현이 목적이다.
- 재적용 등급이 원 등급과 갈린 후보는 `pass-watch.md` §2(철회와 강등)로 옮기고 사유를 남긴다.

### 6. 버릴 수 있는 변형

- 자료가 없어 실행되지 않는 후보는 버리지 않고 `자료 없음`으로 남긴다(§4.6). 재수집은 별도 배치다.
- 실행이 예외로 끝난 후보의 코드를 고쳐서 돌리지 않는다. 고치면 재현이 아니라 새 실행이다.
- 후보 목록에서 빼는 것은 없다. 50건 전부 시도한다.

### 7. 자기검정

- 하네스 점검: e61을 원 코드로 재실행해 원 `result.json`과 대조했다(2026-11-16 12:37 KST, 이 사전등록 커밋 전). 숫자는 최대 상대차 2.6e-14로 일치했고, 두 번째 실행도 같은 값이 나왔다(결정성 확인).
- 그 점검에서 e61 pool 행의 등급이 원 등급(WATCH)과 다르게 나오는 것을 보았다. 원 `result.json`에 `grade_nogate` 키가 없어 게이트 없는 세대임이 드러난다. **이 관측이 §3.3과 §4.4의 사유 구분을 적는 근거가 됐고, 사전등록 커밋 전에 있었다는 사실을 숨기지 않는다.** 다만 판정 규칙 자체는 `protocol/grading.md` §1의 MDE 게이트와 e334·e98 재적용 감사 선례로 정했고, 이번 관측에 맞춰 만든 규칙은 없다.
- 셀프테스트: 후보별로 다시 돌리지 않는다. 원 `selftest.txt`를 그대로 참조한다.

### 8. 실행 기록

- 코드: `projects/astro/experiments/e_daily_repro_b1/run_batch.py`(드라이버), `manifest.json`(후보 목록·run.py sha256·result.json sha256). 실행 시 드라이버 자신의 sha256을 `report.json`에 적는다.
- 원 코드: 후보별 `run.py`는 `ai-memory` `25fcbdf` 커밋본을 그대로 쓴다. 고치지 않는다. 그래서 이 저장소에 후보 코드를 복사하지 않고 드라이버와 매니페스트만 둔다.
- 실행 시각: (실행 직후 채움)
- 결과: (실행 직후 채움)
