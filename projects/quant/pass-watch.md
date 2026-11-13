# PASS·WATCH 후보 — quant

> 요약: 후보 12건 = 생존 11(C0 1, WATCH 10절) + 철회 1(R0567). 전부 `이관(재검증 전)`.
> 등급 기준: [protocol/grading.md](../../protocol/grading.md)
> 원천: ai-memory `25fcbdf`(2026-11-11 스냅숏) 이관. 2026-11-12 원문 대조에서 실전 C0 1건, WATCH 10절, R0567 철회가 일치했다(D-0017). C0 수치(현실 CAGR 12.06% / MDD −27.9% / Sharpe ~0.72)도 원문 그대로다.
> 갱신: 2026-11-14 (q006 재검증)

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
| R0572 | WATCH 상한 · 이관(재검증 전) | C0 절반 + 주식/미국채/금 역변동성(36개월)·12개월 추세 필터 슬리브 절반, TV 13%, 2× 상한. | [원문 §R0572](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/quant/PASS_WATCH.md#L21) · [코드](https://github.com/zzeroJJ/0001_quant) |
| R0430 | WATCH · 이관(재검증 전) | C0에 금 추세 슬리브를 섞은 혼합. | [원문 §R0430](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/quant/PASS_WATCH.md#L27) · [코드](https://github.com/zzeroJJ/0001_quant) |
| R0496 EQ3T | WATCH(PASS 철회, 약함) · 이관(재검증 전) | 세 슬리브 균등, 변동성 목표 13%, 레버리지 상한 2×. | [원문 §R0496 EQ3T](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/quant/PASS_WATCH.md#L33) · [코드](https://github.com/zzeroJJ/0001_quant) |
| R0468 9D CUT50 | WATCH · 이관(재검증 전) | 9국면 시계에서 나쁜 국면 노출 50% 축소. | [원문 §R0468 9D CUT50](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/quant/PASS_WATCH.md#L39) · [코드](https://github.com/zzeroJJ/0001_quant) |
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

## 5. 범위 밖

- `0001_quant` catalog 전체(실전·감시·WATCH 전진 관찰·PASS 미감시·참고)는 옮기지 않았다. 더 오래된 택소노미이고 상태 문구가 원 저장소와 다르다.
- 옛 실험 본문·원장은 복사하지 않았다.

## 6. 기준선 (YJK 2026-11-14 지시)

이후 모든 퀀트 실험은 바이앤홀드를 기준선에 넣는다.

- **B0**: SPX 총수익(`sp500_tr_yahoo_1d`) 100% 매수 후 보유. 1990-01~2026-11 CAGR 10.87% / MDD -55.25% / Sharpe 0.592. 2004-01~는 10.83% / -55.25% / 0.661.
- **B1**: SPX 총수익 60% + 10년물 총수익 40%, 월간 리밸런스. 2004-01~ 7.93% / -32.72% / 0.701.

C0는 같은 구간에서 B0를 셋 다 이긴다(2004~ 11.62% / -27.89% / 0.795). 후보는 C0와 B0 둘 다에 대고 적는다.

## 7. 재검증 상태 (q006, 2026-11-14)

| id | 상태 | 내 계산(2004~, 11 오프셋) | 이관 수치 |
|---|---|---|---|
| C0 | 재현 성공 | 11.62 / -27.89 / 0.795 (1990~ 12.40 / -27.89 / 0.791) | 12.06 / -27.9 / 0.72 |
| R0430 | CAGR 재현, MDD 미재현 | 13.74 / -31.75 / 0.908 | 13.76 / -25.2 / 0.798 |
| R0572 | CAGR -1.0%p, MDD 미재현 | 13.47 / -31.78 / 0.898 | 14.46 / -26.8 / 0.861 |
| R0563 | 대체판(섹터 SPDR) | 11.62 / -32.16 / 0.762 | 13.62 / -23.5 / 0.798 |
| R0468·R0496·C4 R0329 | 보류 | - | 자료·정의 미확정 |
| R0362·R0376·S1 R0387 | 불가 | - | 선물·숏 필요 |

혼합 후보의 낙폭 개선은 내 하네스에서 나오지 않는다. 등급은 올리지 않았다. 근거는 `experiments/q006_candidate_reverification/results.md`.
