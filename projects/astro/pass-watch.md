# PASS·WATCH 후보 — astro

> 요약: 후보 74건 = 현재 후보 47건(PASS 1, PASS-cand 1, WATCH(강) 31, WATCH 12, WATCH(강) 상한 2) + 기록용 구엔진 27건(구엔진 PASS 1, WATCH(강) 3, WATCH 23). 2026-11-16 e337 배치가 50건을 원 코드로 다시 돌렸다. 16건이 재적용을 통과했고(등급 불변, 새 독립 확인 아님), 5건은 행이 전부 `MDE > δ*`로 강등됐으며, 28건은 자료가 없어 보류, e80 1건은 재현 불일치다. 목록 오기 3건(e248·e255·e265)을 정정해 §2로 옮겼다. 2026-11-12 재적용 감사로 e334는 PASS에서 WATCH(강)로 내리고 e98은 후보에서 뺐다. e339는 재구성 입력을 2026-10-22에서 잘라 같은 10건을 다시 봤고, 3건만 재현돼 일괄 절단 가설을 폐기했다. 2026-11-17 e343이 FOMC 일정표 파일 하나를 등록 정본에서 넣어 e95·e267을 재현(재적용 통과, 등급 불변)하고 e320·e334를 새 실행으로 닫았다. 같은 날 e344가 남은 15건의 입력을 메워 13건을 돌렸고, e82·e142·e166 세 건만 재현(등급 불변), 10건은 입력 판본이 달라 새 실행, e111·e123은 dja.csv가 없어 자료 없음으로 남겼다. 자료 없음 보류는 2건이 됐다.
> 등급 기준: [protocol/grading.md](../../protocol/grading.md)
> 원천: ai-memory `25fcbdf`(2026-11-11 스냅숏) 이관. 2026-11-12 원문 대조에서 52·27·무효 4·제외 8이 일치했다(D-0017). 대조에서 잡힌 지식 요약 쪽 오류 두 건은 `knowledge/astro/summary.md`에 반영했다.
> 갱신: 2026-12-10

살아남은 PASS·WATCH 후보만 적는다. 철회·강등은 줄을 지우지 않고 이유를 남긴다.

## 목차

1. [현재 후보](#1-현재-후보)
2. [철회와 강등](#2-철회와-강등)
3. [기록용 후보](#3-기록용-후보)
4. [판단이 갈린 항목](#4-판단이-갈린-항목)
5. [범위 밖](#5-범위-밖)

## 1. 현재 후보

44건 전부를 f·σ비·승률차 한 장에 그린 그림: [e359](experiments/e359_all44_figure/results.md) (`all44.png`, 수익 36·거래량 4·금리 3·메타 1, 고유 마스크 32개). 첫 표는 [e356](experiments/e356_candidates_two_axes/results.md)(21행 재계산·23행 사유), 나머지는 [e357](experiments/e357_candidates_rest23/results.md)·[e358](experiments/e358_runnable10/results.md)이 쟀다. 등급·숫자는 바뀌지 않았다.

원문 색인의 현재 게이트 52건에서 e334 PASS 철회·e98 후보 제외로 50건, 2026-11-16 e337 배치가 강등 5건과 목록 오기 3건을 §2로 옮겨 44건이다(e334·e98은 [감사 노트](notes/2026-11-12-e334-e98-reapply.md)). 등급은 모두 옛 등급이고 `이관(재검증 전)`이다. 새 양식으로 재검증하기 전에는 PASS로 쓰지 않는다.

두 축 표: [table44.md](experiments/e357_candidates_rest23/table44.md) — 44건 중 측정 34행(고유 마스크 31)·사유 10행, f·σ비·승률차와 원 등급을 한 표에 적었다. 표본 끝 2026-10-22. 등급은 바뀌지 않았다.

2026-11-16 [e337 배치](experiments/e337_daily_repro_b1/results.md)가 이 가운데 50건(e143 제외)을 원 코드·원 시드로 다시 돌렸다. 결과는 16건 통과, 5건 전부 강등(§2로 이동), 28건 자료 없음 보류, e80 1건 재현 불일치다. 등급 옆 표시가 그 상태다. 이어 [e344 배치](experiments/e344_open_gaps_restore/results.md)가 남은 15건의 입력을 메워 13건을 돌렸고, 재현 3건(e82 e142 e166), 새 실행 10건, 자료 없음 2건(e111 e123)이다.

| id | 등급 | 한 줄 요지 | 근거 |
|---|---|---|---|
| e473 | PASS-cand · 조건부: 비용 실측됨(e523: 공시 30일 중위 호가 IVV 1.00·VOO 0.70·SPLG 1.00bp, 2026-12-09, 손익분기 하한 8.00bp 통과). PASS 승격은 YJK 승인 대기(2026-12-10 YJK 위임으로 판단: 유지). 최근 구간은 e524에서 재측정: 2013~ 전 지구 16시장 패널 8bp/일 없음(f +0.2185, p .9310), S&P 단독 +8.1636bp(p .0115)이나 MDE 9.43으로 8bp 미확정(e471 2012~ 소멸 주장·e501 2013~ −1.74bp/일·e490 2010~ +0.43%p가 반대 근거). 단일 마스크가 아니라 포트폴리오 규칙 | A9 60/40 오버레이(마스크일 주식 비중 1.00) — e473 +2.634%p/년(MDE 1.726≤δ* 2.00, 반쪽 +2.686/+2.586, 낙폭 악화 0.37%p), e474 실물 SPY 1993~ +2.629(지수판과 0.097%p 차), e479 같은 평균 노출 상수 북 대비 +1.729(낙폭 4.84%p 얕음, p .002), e480 진입일 vs 지속일 차이 없음(손익분기가 진입일 몰림의 착시가 아님) | [e473](experiments/e473_overlay_6040/results.md) [e474](experiments/e474_spy_vehicle/results.md) [e479](experiments/e479_const_bench_overlay/results.md) [e480](experiments/e480_mask_episode_len/results.md) |
| e63 | WATCH · 이관(재검증 전) · 재적용 통과(2026-11-16) | 화성–토성 각(SOFT·섹스타일) | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e63_mars_saturn/) |
| e65 | WATCH · 이관(재검증 전) · 재적용 통과(2026-11-16) | 수성 역행 정지·그림자 기간 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e65_retro_shadow/) |
| e67 | WATCH · 이관(재검증 전) · 재적용 통과(2026-11-16) | 태양 데칸(10° 구간) | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e67_sun_decans/) |
| e72 | WATCH · 새 실행: e344 입력 판본 다름(2026-11-17), 원 등급 유지 | 무흑점일 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e72_sunspots/) |
| e74 | WATCH(강) · 이관(재검증 전) · 재적용 통과(2026-11-16) | 월중 몇째 주 × 요일 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e74_dow_lunar_weekofmonth/) |
| e75 | WATCH(강) · 이관(재검증 전) · 재적용 통과(2026-11-16) | 총수익 달력 군집(W1·W2·TOM·PH·SEP·HAL·SANTA) | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e75_total_return_clusters/) |
| e76 | WATCH(강) · 이관(재검증 전) · 재적용 통과(2026-11-16) | 달력 스캔 기준선(L7·L14) | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e76_calendar_scan_baseline/) |
| e77 | WATCH · 이관(재검증 전) · 재적용 통과(2026-11-16) | 달력 군집 – 외환·원자재 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e77_clusters_fx_commodity/) |
| e78 | WATCH(강) · 새 실행: e344 입력 판본 다름(2026-11-17), 원 등급 유지 | 달력 군집 – 미열람 9시장 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e78_clusters_unseen_markets/) |
| e79 | WATCH(강) · 이관(재검증 전) · 재적용 통과(2026-11-16) | TOM·PH 동시 회귀 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e79_joint_clusters_regression/) |
| e80 | WATCH(강) · 재현 불일치 · 판별 불가: e80 서술 스피어먼(2026-11-17, e340) | 달력 변수 조정 R²(메타) | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e80_calendar_variance_explained/) |
| e81 | WATCH(강) · 이관(재검증 전) · 재적용 통과(2026-11-16) | 10년 단위 제외(LODO) 최소값 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e81_leave_decade_out/) |
| e82 | WATCH · 재적용 통과: e344 재현(f 0.0, 2026-11-17), 등급 불변 | TOM – 10년 국채 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e82_bonds_gold_clusters/) |
| e83 | WATCH · 이관(재검증 전) · 재적용 통과(2026-11-16) | 1일 효과 분해 / 7월 5일 창 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e83_d01_jul5_decomposition/) |
| e87 | WATCH(강) · 이관(재검증 전) · 재적용 통과(2026-11-16) | 목성–토성 합 위상 / 목성 별자리 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e87_jupiter_saturn_sign_return/) |
| e88 | WATCH(강) · 이관(재검증 전) · 재적용 통과(2026-11-16) | 대통령 주기 하위 창(중간선거해 4–9월 등) | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e88_presidential_subwindows/) |
| e91 | WATCH · 이관(재검증 전) · 재적용 통과(2026-11-16) | 달 교점 별자리 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e91_lunar_node_sign_sector/) |
| e93 | WATCH(강) · 이관(재검증 전) · 재적용 통과(2026-11-16) | PH 연도 분할(구·신) | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e93_year_splits_clusters/) |
| e95 | WATCH(강) · 이관(재검증 전) · 재적용 통과: e343 재현(f 3.66e-16, 2026-11-17), 등급 불변 | FOMC 결정일 · e353 확장(34시장, 850 결정일, +14.893bp p .0016, DEV 4시장 +6.261 p .2864, WATCH) | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e95_fomc_decision_days/) |
| e99 | WATCH · 이관(재검증 전) · 재적용 통과(2026-11-16) | 화성·금성 별자리 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e99_mars_venus_sign/) |
| e110 | WATCH(강) · 이관(재검증 전) · 재적용 통과(2026-11-16) | Crawford 화성–천왕성 창 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e110_crawford_mars_uranus/) |
| e111 | WATCH(강) · 새 실행: e351 입력 판본 다름(merv 이력 소실, 2026-11-19). `D_DJ`·`D_FR`·`H_SP` 재현, 풀 3행 새 실행. 원 등급 유지 | Crawford 화성–천왕성 후속 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e111_crawford_mu_followup/) |
| e123 | WATCH(강) · 재적용 통과: e351 재현(f 0.0, 2026-11-19), 등급 불변 | 서머타임 가을 주말 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e123_kamstra_dst_weekend/) |
| e129 | WATCH(강) · 새 실행: e344 입력 판본 다름(2026-11-17), 원 등급 유지 | Mull 태양–달 각 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e129_mull_sun_moon_aspects/) |
| e134 | WATCH · 새 실행: e344 입력 판본 다름(2026-11-17), 원 등급 유지 | Bayer 9번 규칙 반전 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e134_nyse_mc_bayer_9_20_34/) |
| e142 | WATCH(강) · 재적용 통과: e344 재현(f 0.0, 2026-11-17), 등급 불변 | 연휴·음력설 직전 3일(아시아) | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e142_lny_vs_generic_holiday/) |
| e143 | PASS · 재현 확인(OOS 2026-11-16) | 휴장 전일(Ariel) — 같은 바이트 재현, 새 독립 확인 아님. 2026-12-10 e449 정규 연례 휴장만 f +22.63bp(t_HAC 4.41), 비정규 폐장 9일 몫 0.71bp. e450 10년 금리 f −0.399bp(MDE 0.894, 주식 고유)로 채권 동조 없음. e454 SPY(1993~) 장중 f +0.30bp, MDE 14.30으로 판별 불가(지수 같은 창 +3.37bp). 2026-12-10 e458 현금형 계절성 북 한계 기여 +0.588%p(p_holm .0018, 뺐을 때 MDD 2.65%p 깊어짐, 고유 314일). 1990~ 판별 불가(MDE 0.77) | [results.md](experiments/e143_ariel_preholiday_rev1/results.md) [e449](experiments/e449_phpre_composition/results.md) [e450](experiments/e450_phpre_yields/results.md) [e454](experiments/e454_phpre_spy_intraday_b2/results.md) [e458](experiments/e458_phpre_book_marginal/results.md) |

[^m]: 2026-11-20 e355: e336의 Holm 분모에 중복 마스크 6쌍(TOM±n=EDGE)과 0일 마스크 16개가 들어 있었다. 병합하면 m=488→466, Holm 최소 달력 .0488→.0466, 천문 1.0000→.9617이다. 등급 변경 0건(WATCH 2 유지). [결과](experiments/e355_holm_dedup/results.md)
| e144 | WATCH · 새 실행: e344 입력 판본 다름(2026-11-17), 원 등급 유지 | 계절성 우울(SAD) | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e144_kamstra_sad/) |
| e147 | WATCH(강) · 새 실행: e344 입력 판본 다름(2026-11-17), 원 등급 유지 | 항공 참사 다음 날 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e147_kaplanski_aviation/) |
| e158 | WATCH(강) · 새 실행: e344 입력 판본 다름(2026-11-17), 원 등급 유지 | 월요일 효과(French) | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e158_french_monday/) |
| e166 | WATCH(강) · 재적용 통과: e344 재현(f 0.0, 2026-11-17), 등급 불변 | 아시아 화요일(닛케이) | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e166_tuesday_asia/) |
| e169 | WATCH(강) · 새 실행: e344 입력 판본 다름(2026-11-17), 원 등급 유지 | Penman 분기 초 1–15일 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e169_penman_quarter_half/) |
| e180 | WATCH(강) · 새 실행: e344 입력 판본 다름(2026-11-17), 원 등급 유지 | Dash for Cash(월말 현금 수요) | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e180_dash_for_cash/) |
| e182 | WATCH(강) · 새 실행: e344 입력 판본 다름(2026-11-17), 원 등급 유지 | 휴장 후 둘째 날 반전 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e182_nontrading_autocorr/) |
| e249 | WATCH(강) · 이관(재검증 전) · 재적용 통과: e339 절단 입력 재현(2026-11-16), 등급 불변 | 휴장 전 거래량 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e249_preholiday_volume/) [e339 결과](experiments/e339_window_cut_b1/results.md) |
| e253 | WATCH(강) · 이관(재검증 전) · 재적용 통과: e339 절단 입력 재현(2026-11-16), 등급 불변 | 휴장 전후 거래량(반일장 제외) | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e253_prehol_vol_nohalf/) [e339 결과](experiments/e339_window_cut_b1/results.md) |
| e264 | WATCH(강) · 이관(재검증 전) · 새 실행: e339 절단 입력에서도 어긋남(입력 판본 다름, 2026-11-16), 원 등급 유지 | 휴장 전후 거래량(해외) | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e264_prehol_vol_intl/) [e339 결과](experiments/e339_window_cut_b1/results.md) |
| e267 | WATCH(강) · 이관(재검증 전) · 재적용 통과: e343 재현(f 2.54e-15, 2026-11-17), 등급 불변 · e338에서 FOMC 날짜표가 추가로 필요함을 확인했고 e339에서도 자료 없음이던 것이 e343에서 풀렸다 | FOMC일 거래량 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e267_fomc_day_volume/) [e339 결과](experiments/e339_window_cut_b1/results.md) |
| e305 | WATCH(강) · 이관(재검증 전) · 새 실행: e339 절단 입력에서도 어긋남(입력 판본 다름, 2026-11-16), 원 등급 유지 | 대폭락 다음 날 반등(Cox–Peterson) | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e305_cox_peterson_bigdrop/) [e339 결과](experiments/e339_window_cut_b1/results.md) |
| e311 | WATCH · 이관(재검증 전) · 새 실행: e339 절단 입력에서도 어긋남(입력 판본 다름, 2026-11-16), 원 등급 유지 | 월요일(미국 금요일 β 통제) 거래 가능판 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e311_tradable_retests/) [e339 결과](experiments/e339_window_cut_b1/results.md) |
| e320 | WATCH(강) · 이관(재검증 전) · 새 실행: e343 DGS10 판본 다름(f 4.6e-1, n 780→781·N 8211→8220, 2026-11-17), 원 등급 유지 | FOMC [F−1,F+1] 10년 국채 수익률 변화 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e320_hillenbrand_fomc_yield/) |
| e330 | WATCH(강) · 이관(재검증 전) · 새 실행: e339 절단 입력에서도 어긋남(입력 판본 다름, 2026-11-16), 원 등급 유지 | 국채 리펀딩(TRA) 발표 전일 30년 수익률 변화 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e330_tra_expand/) [e339 결과](experiments/e339_window_cut_b1/results.md) |
| e333 | WATCH(강) · 이관(재검증 전) · 새 실행: e339 절단 입력에서도 어긋남(입력 판본 다름, 2026-11-16), 원 등급 유지 | 대폭락 다음 날 시가→종가 반등(47계열) | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e333_bigdrop_expand/) [e339 결과](experiments/e339_window_cut_b1/results.md) |
| e334 | WATCH(강) · 이관(재검증 전) † · 새 실행: e343 입력 판본 다름(f 7.5e-1, 69행 등급 변화 0, 2026-11-17), 원 등급 유지 | 교차자산: 휴장 전일·산타(해외 15지수) — PASS 철회 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e334_cross_asset/) |

합계 47 = PASS 1(e143) + PASS-cand 1(e473) + WATCH(강) 31 + WATCH 12 + WATCH(강) 상한 2(e375·e376). 2026-12-06 정정: 새 양식 채택 2건을 §1에 더해 44에서 46이 됐고, 전체는 73건이다. 이관 44건의 등급과 숫자는 그대로다. 재검증 상태는 재적용 통과 24건(e337 16 + e339 2 + e343 2 + e344 3 + e351 1), 새 실행 18건(e337 5·e338·e339·e343·e344·e351 누적), 판별 불가 1건(e80), PASS 1건(e143), 자료 없음 0건이다. 정정(2026-11-19): e351이 e111·e123을 닫아 자료 없음이 0이 됐다(e123 재현, e111은 merv 때문에 새 실행). 정정(2026-11-19): 앞선 판본의 "재적용 통과 19건(16 + e344의 3건)"은 e339 2건과 e343 2건을 빼먹어 합이 33이 됐다. 표에서 다시 센 값이 위 23·17·1·1·2다. 등급과 판정 숫자는 바뀌지 않았다.

### 새 양식 채택 (2건)

2026-12-05~06에 새 양식으로 판정해 채택한 마스크 둘이다. 세는 단위는 마스크로 하고, 레버리지·포트폴리오 편입 같은 규칙은 `engine-changes.md`로 보냈다. 이관 목록 44건과 이 표 2건을 더해 46건이었고, 2026-12-10에 e473(A9 60/40 오버레이 규칙)을 PASS-cand로 더해 47건이다. e473은 마스크가 아니라 규칙이라 세는 단위가 다르고, 비용 문턱(손익분기 8.3~11.6bp/단위)을 실측하기 전에는 PASS가 아니다. 등급은 실험의 판정이 "채택"이지만 표본 밖 확인이 없어 [grading.md](../../protocol/grading.md) §3에 따라 WATCH 상한이고, 둘 다 Holm < .05라 WATCH(강) 상한으로 적는다.

| id | 등급 | 한 줄 요지 | 근거 |
|---|---|---|---|
| e375 | WATCH(강) 상한 · 새 양식 채택(2026-12-05) · 포트폴리오 조건부 편입(2026-12-06) · 재검증(2026-12-08 e415~e433): 0 대비 t 3.10·부트 p<.0001, 다른 날 대비 t 1.61·순열 p .051, 요일 짝 f 7.94bp, 금요일 의존 아님(비금요일 +8.35bp), 2016 이후는 MDE 27bp로 판별 불가, 기존 마스크와 193일 겹치고 남은 634일은 f +4.08bp t 1.18, 11개 동시 회귀 계수 +7.01bp t 1.66(e434) | FOMC 결정일 이틀 전(PRE2): 827회 +9.03bp(t 3.10, p .0004, Holm .0016, 반쪽 +9.93/+8.10, MDE 7.25). 결정일(D0)은 e95·e364 FOMC와 같은 날이라 새 후보로 세지 않았다 | [results.md](experiments/e375_fomc_drift/results.md) |
| e376 | WATCH(강) 상한 · 새 양식 채택(2026-12-05) · 마스크만(오버레이는 e379에서 기각) · 재검증(2026-12-08 e418~e425): 2016 이후 −11.12bp(MDE 큼), 교차자산 양수 하나, 4분기 안 f 5.49bp(t 1.40) | 중간선거해 10~12월: 1,524일 +7.99bp(t 2.56, Holm .0111, 반쪽 +8.43/+7.57), 25개 해 중 21개 양수, e364 마스크와 겹치지 않는 날도 +3.85bp. MDE 7.76bp로 빠듯하다 | [results.md](experiments/e376_midterm_q4/results.md) |

## 2. 철회와 강등

원문 색인이 무효로 표시한 4건과, 재적용 감사에서 후보 자격을 잃은 1건. 후보로 세지 않고 기록만 남긴다. 무효 4건의 사유는 원문 색인(L26)과 각 실험 절 `6) 주의`에서 그대로 옮겼다. 사유를 비워 두지 않는다([양식](../../protocol/pass-watch-template.md) §3). e98은 사유를 §4에 적었다.

| id | 등급 | 한 줄 요지 | 근거 |
|---|---|---|---|
| e114 | 무효 · 이관(재검증 전) | McWhirter 달과 NYSE 각(MC, Asc, Desc) 통과일 변동성. e115에서 무효, 각도 계산 오류 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e114_mcwhirter_moon_nyse_angles/) |
| e140 | 무효(색인은 e142로 철회) · 이관(재검증 전) | 음력설 전후 3거래일(아시아 6시장). e142에서 철회, 일반 휴장 효과로 설명됨 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e140_clny_pre_holiday_asia/) |
| e193 | 무효 · 이관(재검증 전) | 국가 지수 단면 모멘텀과 반전(24시장). e197에서 기각 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e193_country_mom_reversal/) |
| e203 | 무효 · 이관(재검증 전) | 슈미타(안식년) 해와 엘룰 29 창. e204 강건성 실패 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e203_shemitah/) |
| e98 | FAIL · 이관(재검증 전) | 보이드 오브 코스 달 — 주 표본 S&P FAIL 2, 풀 V_ABS WATCH는 보조 행 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e98_void_of_course_moon/) |
| e61 | 미확정 · 강등(2026-11-16, MDE>δ*) | 월중 날짜(1일·2일·19일) 수익 | 재적용 강등(2026-11-16) — e337 재현에서 행 5개가 전부 `MDE > δ*`. D01 WATCH(강) 11.08 > 10, D02 10.90 > 10, D19 10.65 > 10, POOL D01 15.19 > 10, POOL D02 15.29 > 10, [재현 결과](experiments/e337_daily_repro_b1/results.md), [원 실험](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e61_day_of_month/) |
| e66 | 미확정 · 강등(2026-11-16, MDE>δ*) | 9월 약세 / 핼러윈(11–4월) 강세 | 재적용 강등(2026-11-16) — e337 재현에서 SEP·HAL 세 행이 모두 `MDE > δ*`. SEP 6.88 > 6.0(obs −9.58), POOL SEP 11.28 > 6.0, HAL 8.91 > 3.0, [재현 결과](experiments/e337_daily_repro_b1/results.md), [원 실험](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e66_month_of_year/) |
| e68 | 미확정 · 강등(2026-11-16, MDE>δ*) | 행성 별자리 진입일 | 재적용 강등(2026-11-16) — e337 재현에서 POOL Mercury 8.30 > 8.0, POOL Mars 12.17 > 8.0, [재현 결과](experiments/e337_daily_repro_b1/results.md), [원 실험](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e68_planet_ingress/) |
| e69 | 미확정 · 강등(2026-11-16, MDE>δ*) | 일식 창 | 재적용 강등(2026-11-16) — e337 재현에서 Sol_EVT MDE 16.91 > 15.0, [재현 결과](experiments/e337_daily_repro_b1/results.md), [원 실험](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e69_eclipse_windows/) |
| e255 | FAIL · 목록 정정(2026-11-16) | 요일별 최대 거래량 | 목록 오기 정정(2026-11-16) — 원 result.json·results.md 가 이미 FAIL(DOW_MAXVOL_OOS p_main .8821, MDE 4.15 ≤ δ* 5)인데 목록이 WATCH(강)으로 옮겨 적었다. e337 재현에서 숫자 완전 일치로 FAIL 확인, [재현 결과](experiments/e337_daily_repro_b1/results.md), [원 실험](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e255_dow_vol_intl/) |
| e248 | FAIL · 목록 정정(2026-11-16) · e338 복원 실행 재현 안 됨(입력 판본 다름, 등급 유지) · e339 절단 입력 재현(2026-11-16) | 월요일 거래량 | 목록 오기 정정(2026-11-16) — 원 result.json·results.md 가 FAIL(MON_VOL_OOS p_main .1490, MDE 179.98 ≤ δ* 500). 자료가 없어 재실행은 못 했고 원 기록으로 정정, [재현 결과](experiments/e337_daily_repro_b1/results.md), [원 실험](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e248_monday_volume/) [e339 결과](experiments/e339_window_cut_b1/results.md) |
| e265 | FAIL · 목록 정정(2026-11-16) · e338 복원 실행 재현 안 됨(입력 판본 다름, 등급 유지) · e339 절단 입력에서도 어긋남(2026-11-16) | 월·금 거래량(일본·영국) | 목록 오기 정정(2026-11-16) — 원 result.json·results.md 가 FAIL(TUE_VOL_OOS p_main .8329, MONFRY p_main .9267). 자료가 없어 재실행은 못 했고 원 기록으로 정정, [재현 결과](experiments/e337_daily_repro_b1/results.md), [원 실험](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e265_tue_volume_intl/) [e339 결과](experiments/e339_window_cut_b1/results.md) |
합계 12 = 무효 4 + FAIL 4(e98 목록 FAIL 확인, e248·e255·e265 목록 오기 정정) + 미확정 4(e61·e66·e68·e69, MDE>δ* 강등).

사전등록 기록(후보 아님): e499 월중반(거래일 6~15위) 화·수요일이 같은 요일 다른 날보다 높은가 — 사전등록 §4 규칙 2(증폭 없음)가 발동했고 점값은 **−5.99bp/일**(p .012)로 유의한 음수다. 규칙 3(반대 방향)은 −6.60 문턱에 0.61bp 미달. 후보로 세지 않는다. [results.md](experiments/e499_midmonth_midweek/results.md)

## 3. 기록용 후보

구엔진 27건 = 구엔진 PASS 1(e35) + 구엔진 WATCH(강) 3 + 구엔진 WATCH 23. 현재 게이트가 아니므로 후보로 세지 않는다. 재채점 후보로만 둔다.

| id | 등급 | 한 줄 요지 | 근거 |
|---|---|---|---|
| e07 | 구엔진 WATCH · 이관(재검증 전) | 행성 각·수성 역행(변동성) | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e07_planetary_aspects/) |
| e09 | 구엔진 WATCH · 이관(재검증 전) | 대통령 주기 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e09_presidential_cycle/) |
| e10 | 구엔진 WATCH · 이관(재검증 전) | 10년 끝자리 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e10_decade_digit/) |
| e12 | 구엔진 WATCH · 이관(재검증 전) | Bayer 원자재 규칙 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e12_bayer_commodities/) |
| e13 | 구엔진 WATCH · 이관(재검증 전) | TPR 나머지(9/30 연말) | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e13_tpr_remaining/) |
| e18 | 구엔진 WATCH · 이관(재검증 전) | Whaley 3일 창 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e18_three_day_whaley/) |
| e25 | 구엔진 WATCH · 이관(재검증 전) | 연말 모멘텀 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e25_momentum_yearend/) |
| e28 | 구엔진 WATCH · 이관(재검증 전) | 중간선거 주기 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e28_midterm_cycle/) |
| e30 | 구엔진 WATCH · 이관(재검증 전) | Gann 1월 저점 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e30_gann_jan_low/) |
| e32 | 구엔진 WATCH · 이관(재검증 전) | 상위 계절 창 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e32_top_seasonal/) |
| e34 | 구엔진 WATCH · 이관(재검증 전) | 피보나치 되돌림 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e34_fib_retracement/) |
| e35 | 구엔진 PASS · 이관(재검증 전) | 피보나치(해외) | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e35_fib_foreign/) |
| e40 | 구엔진 WATCH · 이관(재검증 전) | 1990 이전 해외 계절 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e40_pre1990_foreign/) |
| e41 | 구엔진 WATCH · 이관(재검증 전) | 달 위상 창 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e41_lunar_windows/) |
| e42 | 구엔진 WATCH · 이관(재검증 전) | 외환·원자재 계절 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e42_fx_commodity_seasonal/) |
| e43 | 구엔진 WATCH · 이관(재검증 전) | 옵션만기 주간 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e43_opex_weeks/) |
| e44 | 구엔진 WATCH · 이관(재검증 전) | 금성 항성궁 천칭 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e44_venus_sidereal_libra/) |
| e46 | 구엔진 WATCH · 이관(재검증 전) | Gillen 수성 정지 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e46_gillen_mercury_station/) |
| e47 | 구엔진 WATCH · 이관(재검증 전) | 12월 저점 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e47_december_low/) |
| e49 | 구엔진 WATCH · 이관(재검증 전) | 7월 초 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e49_july_early/) |
| e51 | 구엔진 WATCH · 이관(재검증 전) | 태양 별자리 12궁 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e51_sun_sign_12/) |
| e52 | 구엔진 WATCH(강) · 이관(재검증 전) | 연말 회귀(SANTA·TOM·PH) | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e52_year_end_regression/) |
| e53 | 구엔진 WATCH(강) · 이관(재검증 전) | 해외 지역 W1·W2·9월 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e53_foreign_regions/) |
| e55 | 구엔진 WATCH(강) · 이관(재검증 전) | 7월 블록 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e55_july_block/) |
| e56 | 구엔진 WATCH · 이관(재검증 전) | 달 별자리 12궁 | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e56_moon_sign_12/) |
| e59 | 구엔진 WATCH · 이관(재검증 전) | 달 적위 범위 밖(OOB) | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e59_declination_oob/) |
| e60 | 구엔진 WATCH · 이관(재검증 전) | 달 궤도(근지점 ±1일) | [실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e60_moon_orbit_geometry/) |

합계 27 = 구엔진 PASS 1 + WATCH(강) 3 + WATCH 23.

## 4. 판단이 갈린 항목

§1·§2의 등급 옆 표시(‡, †)와 원문 안에서 어긋나는 곳을 적는다. 2026-11-12에 두 건(e334·e98)은 재적용 감사로 정본을 정했다. 사유와 근거는 [감사 노트](notes/2026-11-12-e334-e98-reapply.md)에 있다.

- **e98** (정리됨) — 원장 `FAIL 2`는 주 표본 S&P 두 행(V_R p .3050, V_ABS p .4539, MDE ≤ δ* 6), json WATCH는 해외 풀 `V_ABS` 행이다. PREREG §4가 S&P를 주로 잠갔고 풀은 확인용이므로 정본은 **FAIL**이다. 풀 WATCH는 주 표본이 실패한 뒤 남은 보조 행이라 후보로 세우지 않았다. §2로 옮겼다.
- **e334** † (정리됨) — 색인 최고 등급은 PASS, `result.json` `grade`는 WATCH(강)이다. 결합 규칙을 행별로 다시 적용하니 PASS가 서지 않았다. PH_INTL은 `_H2` 요건을 채우지만 전제("이 자산들에서 해당 효과는 처음 보는 것")가 사실이 아니다. INTL 15지수 중 12개가 e143 POOL과 같은 파일(`e35_fib_foreign/data/`)이고, 13번째 Nikkei는 벤더만 다르다. SANTA_INTL은 `_H2` MDE 14.147 > δ* 14.12로 사전등록의 "검정력 미달은 미확정"에 걸린다. 그래서 정본은 WATCH(강)이고 PASS는 철회한다. 2026-11-14 신빈티지 재실행(e334_cross_asset_rev1)에서도 등급이 하나도 안 바뀌었다(69행 중 등급 변화 0, PASS 0).
- **e140** — `result.json` OOS `CL_PRE3`·`CL_POST3`가 여전히 PASS로 남아 있으나 색인에서 e142로 철회됐다. 그래서 §2에 두었다.

## 5. 범위 밖

- 제외(대체) 8건: e08, e14, e24, e26, e27, e31, e38, e39. `e38`·`e39`는 json에 구엔진 PASS가 남아 있으나 e75/e78로 대체됐다. 후보가 아니므로 표로 옮기지 않았다.
- e335: 색인에는 등급 없이 진행 중으로 남아 있으나 `results.md`는 H1 FAIL이다. 후보가 아니다. 2026-11-17 e342에서 S1·S2도 FAIL로 닫혔다(S1 Δ+0.90bp p_main .9137, S2 Δ−3.03bp p_main .5765, MDE 21.28·12.89 ≤ 25). e335 계열은 닫혔고 표본·창·δ*를 바꿔 다시 재지 않는다([results](experiments/e342_e335_s1s2_judge/results.md)).
- 옛 실험 폴더·`result.json`의 PASS/WATCH 201행(69실험, 구엔진 포함)·원장 전체: 복사하지 않았다. 원문 링크로 충분하다.
- 무효·철회 4건은 §2에 있다.
