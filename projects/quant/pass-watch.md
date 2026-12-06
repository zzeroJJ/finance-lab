# PASS·WATCH 후보 — quant

> 요약: 후보 12건 = 생존 11(C0 1, WATCH 10절) + 철회 1(R0567). 전부 `이관(재검증 전)`.
> 등급 기준: [protocol/grading.md](../../protocol/grading.md). 기준선 B0·B1과 q006 재검증 상태는 `status.md`·`experiments/q006_candidate_reverification/results.md`에 적는다(이 파일의 절 구성은 고정).
> 원천: ai-memory `25fcbdf`(2026-11-11 스냅숏) 이관. 2026-11-12 원문 대조에서 실전 C0 1건, WATCH 10절, R0567 철회가 일치했다(D-0017). C0 수치(현실 CAGR 12.06% / MDD −27.9% / Sharpe ~0.72)도 원문 그대로다.
> 갱신: 2026-11-14

살아남은 PASS·WATCH 후보만 적는다. 철회·강등은 줄을 지우지 않고 이유를 남긴다.

## 목차

1. [현재 후보](#1-현재-후보)
2. [철회와 강등](#2-철회와-강등)
3. [기록용 후보](#3-기록용-후보)
4. [판단이 갈린 항목](#4-판단이-갈린-항목)
5. [범위 밖](#5-범위-밖)

## 1. 현재 후보

정본 목록은 원 저장소 `projects/quant/PASS_WATCH.md`(2026-11-05)다. 실전 코드는 `zzeroJJ/0001_quant`에 있다. 원문 `projects/quant/`에는 실험별 결과 파일이 없어서(PASS_WATCH.md·status.md·notes 세 개) 근거는 원문 절 줄 앵커(`#L`)와 코드 저장소를 함께 건다(D-0018).

| id | 등급 | 한 줄 요지 | 근거 |
|---|---|---|---|
| C0 = R0187 + R0320 | PASS(실전) · 이관(재검증 전) | 추세 우선 S&P/10Y + EY 레버리지(R0187)에 브레드스 바닥 재진입(R0320)을 붙인 운용 책. | [원문 §C0 = R0187](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/quant/PASS_WATCH.md#L11) · [코드](https://github.com/zzeroJJ/0001_quant) |
| R0572 | WATCH 상한 · 이관(재검증 전) | C0 절반 + 주식/미국채/금 역변동성(36개월)·12개월 추세 필터 슬리브 절반, TV 13%, 2× 상한. q012에서 C0 본체에 트레일링 변동성 배율을 얹는 형태를 시험했고 여섯 칸 전부 미입증으로 끝나(ΔCAGR −1.6~−2.9%p), 변동성 목표 요소는 이 후보의 근거에서 뺀다. | [원문 §R0572](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/quant/PASS_WATCH.md#L21) · [코드](https://github.com/zzeroJJ/0001_quant) |
| R0430 | WATCH · 이관(재검증 전) | C0에 금 추세 슬리브를 섞은 혼합. | [원문 §R0430](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/quant/PASS_WATCH.md#L27) · [코드](https://github.com/zzeroJJ/0001_quant) |
| R0496 EQ3T | WATCH(PASS 철회, 약함) · 이관(재검증 전) | 세 슬리브 균등, 변동성 목표 13%, 레버리지 상한 2×. | [원문 §R0496 EQ3T](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/quant/PASS_WATCH.md#L33) · [코드](https://github.com/zzeroJJ/0001_quant) |
| R0468 9D CUT50 | WATCH · 재검증 · 수익 우위 미입증 | 9국면 시계에서 나쁜 국면 노출 50% 축소. ΔCAGR +0.60%p는 이동 블록 부트스트랩 p 0.18~0.21로 표본 변동과 구분되지 않는다(q010). 남는 근거는 ΔMDD 4.4%p·Sharpe 서술(p 0.06~0.09)뿐이다. q011에서 상관 국면 조건화(창 12~120개월)를 시험했고 미입증으로 끝나 이 계열을 종료한다(기전 검정 t −0.44~−1.01, 조건화 대 CUT50 p 0.18~0.22). | [원문 §R0468 9D CUT50](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/quant/PASS_WATCH.md#L39) · [코드](https://github.com/zzeroJJ/0001_quant) |
| R0362 LB1 / TSMOM 슬리브 | WATCH · 이관(재검증 전) | 추세 모멘텀 슬리브(EQ3T 구성 요소). | [원문 §R0362 LB1](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/quant/PASS_WATCH.md#L45) · [코드](https://github.com/zzeroJJ/0001_quant) |
| R0376 TREND-ENS | WATCH · 이관(재검증 전) | 추세 앙상블 슬리브. | [원문 §R0376 TREND-ENS](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/quant/PASS_WATCH.md#L51) · [코드](https://github.com/zzeroJJ/0001_quant) |
| S1 R0387 | WATCH 상한 · 이관(재검증 전) | C0에 추세 앙상블을 위성으로 얹음. | [원문 §S1 R0387](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/quant/PASS_WATCH.md#L57) · [코드](https://github.com/zzeroJJ/0001_quant) |
| C4 R0329 / R0283-ETF | WATCH(위험조정만, 계열 닫힘) · 이관(재검증 전) | C0 + R0273 ETF 슬리브 조합. | [원문 §C4 R0329](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/quant/PASS_WATCH.md#L63) · [코드](https://github.com/zzeroJJ/0001_quant) |
| 바닥·보조 신호 (로그 유지) | 관찰(단독 교체 아님) · 이관(재검증 전) | 바닥·보조 신호 (로그 유지) | [원문 §바닥·보조 신호](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/quant/PASS_WATCH.md#L69) · [코드](https://github.com/zzeroJJ/0001_quant) |
| R0563 L12N5 업종 모멘텀 S 다리 (2026-11-05, D0484, 문서 201) | WATCH · 이관(재검증 전) | R0563 L12N5 업종 모멘텀 S 다리 (2026-11-05, D0484, 문서 201) | [원문 §R0563 L12N5](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/quant/PASS_WATCH.md#L74) · [코드](https://github.com/zzeroJJ/0001_quant) |

합계 11 = PASS(실전) C0 1건 + WATCH 계열 10절. 바닥·보조 신호 절에 나열된 ID: R0187, R0208, R0320, R0321, R0411, R0422, R0423, R0311, R0313, R0319, R0323.

## 2. 철회와 강등

후보로 세지 않는다. 기록만 남긴다.

| id | 등급 | 한 줄 요지 | 근거 |
|---|---|---|---|
| R0567 | WATCH 철회 · 이관(재검증 전) | 회사채 추세 혼합. YJK: 회사채 매수 불가 | [원문 §R0567](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/quant/PASS_WATCH.md#L82) · [코드](https://github.com/zzeroJJ/0001_quant) |

합계 1 = WATCH 철회 1(R0567).

## 3. 기록용 후보

없음.

## 4. 판단이 갈린 항목

- **C4/R0329** — 원 저장소는 계열 종결(D0331), `0001_quant` catalog(2026-10-19)는 WATCH 전진 관찰(D0434). 날짜가 새로운 원 저장소 쪽(종결)을 따랐다.
- **R0496** — catalog는 PASS 미감시 쪽 서술이 있으나 원 저장소 PASS_WATCH는 PASS 철회·약함이다. 철회를 따랐다.
- **R0563** — 원 저장소는 2026-11-05(D0484) WATCH. catalog(2026-10-19)에는 없다.

**판정 기준 변경 기록(YJK 지시, 2026-11-20 14:45 KST)** — 절을 따로 두지 않는다(`protocol/pass-watch-template.md`는 다섯 절 고정, `check_pass_watch.py`가 여섯 번째 절을 FAIL로 잡는다). 기록은 여기 남긴다.

- **우위의 시기 집중은 탈락 사유가 아니다(YJK 지시, 2026-11-20 14:45 KST).** 어느 시기에든 우위가 있으면 채택 근거로 인정한다. q040에서 프론티어 네 책의 낙폭 우위가 전부 2022년 한 해에 몰린 것으로 나왔지만(2022 제외 ΔMDD: LB1 −0.81, EQ3T −4.58, R0430 −6.56, C4 +3.73), 네 책을 강등하지 않는다. 집중 사실은 `experiments/q040_year_dependence/results.md`와 프론티어 표의 '한 해 의존' 열에 남긴다.
- 이 변경은 등급 기준([protocol/grading.md](../../protocol/grading.md))을 바꾸지 않는다. 판정 창과 문턱은 그대로 두고, 낙폭 우위의 지속성을 요구하던 해석만 내려놓는다.

## 5. 범위 밖

- `0001_quant` catalog 전체(실전·감시·WATCH 전진 관찰·PASS 미감시·참고)는 옮기지 않았다. 더 오래된 택소노미이고 상태 문구가 원 저장소와 다르다.
- 옛 실험 본문·원장은 복사하지 않았다.

- **C0 추세 코어 근거 정정(q013, 2026-11-16)** — 12개월 SMA 코어는 1926-07~1989-12에서도 B0보다 낙폭이 37.76%p 작았고(1989-12-31 끝), CAGR 차이는 +0.67%p로 유의하지 않다(p 0.4795). 등급은 바꾸지 않는다. C0를 유지하는 근거를 수익 우위가 아니라 낙폭 감소로 적는다.
- **가격 되돌림 축 종료(q014, 2026-11-16)** — 지수 수준 1·3·6·12개월 반전 코어는 1926-07~2026-08에서 C0L보다 6.12~6.85%p 낮고 낙폭이 −92.24%로 더 깊다(창 끝 2026-08-31, p(ΔCAGR≤0) 0.9935). 반전 신호는 모멘텀 방향을 가리킨다(f 기울기 네 칸 모두 양수, t 0.98~1.95). 등급 변화 없음, 새 후보 없음.
- **q013 수치 정정(q014, 2026-11-16)** — 워밍업 결함을 고치자 1926-07~1989-12의 ΔCAGR이 +0.67에서 +0.98%p로, p가 0.4795에서 0.4435로 바뀌었다. 판정 미입증은 그대로다. 위 q013 항목의 숫자는 이 줄이 대체한다.
