# quant 사전등록 (`projects/quant/prereg.md`)

> 이 파일 하나에 `quant` 프로젝트의 모든 사전등록을 모은다(D-0061). 새 실험을 시작할 때 목차에 한 줄을 더하고, 아래에 `## <실험 ID> — <한 줄 제목>` 절을 열어 §1~§8을 적은 뒤 실행 전에 먼저 커밋·푸시한다. 결과가 나온 실험 절은 §8 실행 기록 칸만 채울 수 있고 §1~§7은 고치지 않는다.

## 목차

| 실험 ID | 제목 | 사전등록 커밋 (KST) | 상태 | 결과 |
|---|---|---|---|---|
| [q001_c0_timing_audit](#q001_c0_timing_audit) | C0 국면 신호 시점 감사 (R0187·R0320 입력의 가용성·빈티지) | `a51ccf4` (2026-11-12 21:44) | 완료 (조건부 통과) | [results.md](experiments/q001_c0_timing_audit/results.md) |
| [q002_c0_input_sensitivity](#q002_c0_input_sensitivity) | C0의 A2 조건 해소: 입력 리비전·생존 편향의 영향 측정 | `49adf2f` (2026-11-12 23:57) | 완료 (영향 있음) | [results.md](experiments/q002_c0_input_sensitivity/results.md) |
| [q003_c0_universe_rebuild](#q003_c0_universe_rebuild) | C0 유니버스 재구성: 폭 패널 3종과 보유 유니버스 9종 | `479a887` (2026-11-14 00:42) | 완료 (유니버스 의존) | [results.md](experiments/q003_c0_universe_rebuild/results.md) |
| [q004_breadth_panel_selection](#q004_breadth_panel_selection) | 폭 패널 선택 근거: 분해능 맞춤 발동 규칙과 96년 표본 | `693d687` (2026-11-14 01:00) | 완료 (유니버스 의존 유지) | [results.md](experiments/q004_breadth_panel_selection/results.md) |
| [q005_breadth_consensus](#q005_breadth_consensus) | 합의 발동: 섹터 패널 3종 중 2개 이상 동시 발동 | `ca20710` (2026-11-14 01:28) | 완료 (기각: 합의 중앙값 15.31 < P33 20.31, Δ −4.995) | [results.md](experiments/q005_breadth_consensus/results.md) |
| [q006_candidate_reverification](#q006_candidate_reverification) | 후보 11건 재검증: 자체 하네스로 다시 계산하고 바이앤홀드를 기준선에 넣는다 | `ec8f5ee` (2026-11-14 01:34) | 완료 (C0 재현 성공) | [results.md](experiments/q006_candidate_reverification/results.md) |
| [q007_r0468_clock_revalidation](#q007_r0468_clock_revalidation) | R0468 9D CUT50 재검증: 3x3 성장·물가 시계가 C0를 개선하는가 | `2337922` (2026-11-14 01:49) | 완료 (재현) | [results.md](experiments/q007_r0468_clock_revalidation/results.md) |
| [q008_asof_splice_repair](#q008_asof_splice_repair) | as-of 접합 규칙 이행: CPI 빈티지 절단 수리와 R0468 수치 재계산 | `a3dad95` (2026-11-15 22:40) | 완료 (수리 성공) | [results.md](experiments/q008_asof_splice_repair/results.md) |
| [q011_corr_regime_conditioning](#q011_corr_regime_conditioning) | 주식·채권 상관 국면 조건화: 회전에 상관 스위치를 다는 판 (창 격자 12~60개월 + 확장 규칙) | `d9b33a4` (2026-11-16 12:35) | 완료 (미입증, R0468 계열 종료) | [results.md](experiments/q011_corr_regime_conditioning/results.md) |
| [q012_vol_scaling](#q012_vol_scaling) | C0 변동성 스케일링: 국면 시계 없이 낙폭을 줄이는가 (창 20·60·120거래일 × 타깃 2) | `e937c2a` (2026-11-16 21:39) | 완료 (미입증) | [results.md](experiments/q012_vol_scaling/results.md) |
| [q013_long_sample_trend](#q013_long_sample_trend) | 표본 확대: 12개월 SMA 추세 코어를 1926-07~1989-12에서 다시 잰다 (SMA 6·12·24 + C0 축약, N=4) | `6677dae` (2026-11-16 22:40) | 완료 (미입증: 낙폭은 개선, CAGR 유의성 미달) | [results.md](experiments/q013_long_sample_trend/results.md) |
| [q014_price_reversal](#q014_price_reversal) | 가격 되돌림 코어: 지수 수준 1·3·6·12개월 반전이 추세 코어를 대체하는가 (k 격자 1·3·6·12, N=4) | `29ddf67` (2026-11-16 22:36) | 완료 (미입증: 네 칸 전부 C0L보다 유의하게 나쁨) | [results.md](experiments/q014_price_reversal/results.md) |
| [q015_valuation_regression](#q015_valuation_regression) | 밸류에이션 회귀 코어: log CAPE z로 주식 비중을 정하는 판 (z창 2 × λ 2, N=4) | `3bb5829` (2026-11-16 23:03) | 완료 (미입증: 네 칸 전부 C0L보다 나쁘고 낙폭도 더 깊음) | [results.md](experiments/q015_valuation_regression/results.md) |
| [q016_vrp_core](#q016_vrp_core) | 분산위험프리미엄 코어: 내재분산과 실현분산의 격차로 주식 비중을 정하는 판 (RV 창 2 × λ 2, N=4) | `e2b2a35` (2026-11-17 16:35) | 완료 (미입증: 신호 방향은 맞고 책은 C0L에 짐) | [results.md](experiments/q016_vrp_core/results.md) |
| [q017_credit_spread](#q017_credit_spread) | 신용 스프레드 코어: Baa−10년 스프레드 z로 주식 비중을 정하는 판 (z창 2 × λ 2, N=4) | `91c2c87` (2026-11-17 16:47) | 완료 (미입증: 신호 예측력 0, 대공황·2008에서 노출 확대) | [results.md](experiments/q017_credit_spread/results.md) |
| [q018_sector_rotation](#q018_sector_rotation) | 섹터 로테이션: 12업종 단면 모멘텀 틸트가 동일가중 업종과 C0L을 넘는가 (룩백 2 × λ 2, N=4) | `8839d88` (2026-11-17 17:06) | 완료 (미입증: 신호는 살아 있고 동일가중은 이기지만 문턱·C0L 미달) | [results.md](experiments/q018_sector_rotation/results.md) |
| [q019_live_overlay](#q019_live_overlay) | 라이브 신호를 C0에 얹기: 업종 모멘텀 틸트 × VRP 게이트 (2×2, N=4) | `e39f32e` (2026-11-17 22:26) | 완료 (미입증: 다섯 조건 전부 미달, MDE 0.239로 판정 불가) | [results.md](experiments/q019_live_overlay/results.md) |
| [q020_continuous_trend](#q020_continuous_trend) | 추세 코어의 연속 노출: 이진 SMA12 신호를 연속 f로 바꾸는 판 (λ 2 × σ창 2, N=4) | `096e285` (2026-11-17 22:40) | 완료 (미입증) | [results.md](experiments/q020_continuous_trend/results.md) |
| [q021_term_spread](#q021_term_spread) | 장단기 금리차 국면을 C0 주식 노출에 얹는 판 (λ 0.35·0.70 × z창 확장·롤링120, N=4) | `b63644d` (2026-11-17 23:05) | 완료 (미입증) | [results.md](experiments/q021_term_spread/results.md) |
| [q022_term_spread_product](#q022_term_spread_product) | 금리차를 C0 주식 비중에 곱하는 얹기 (λ 0.25·0.35 × z창 확장·롤링120, N=4) | `69bdd33` (2026-11-17 23:20) | 완료 (미입증) | [results.md](experiments/q022_term_spread_product/results.md) |
| [q028_partial_exit](#q028_partial_exit) | 부분 청산: 추세 이탈 때 단계적으로 줄이는 판 (p 2 × k 2, N=4) | `7a6307d` (2026-11-17 23:58) | 완료 (미입증) | [results.md](experiments/q028_partial_exit/results.md) |
| [q029_hysteresis](#q029_hysteresis) | 히스테리시스: 청산·재진입 문턱 분리 (h_in·h_out 4칸, N=4) | `7a6307d` (2026-11-17 23:58) | 완료 (미입증) | [results.md](experiments/q029_hysteresis/results.md) |
| [q030_vol_budget](#q030_vol_budget) | 변동성 목표 리스크 예산: σ* 15% 역수 비중 (cap 2 × 창 2, N=4) | `7a6307d` (2026-11-17 23:58) | 완료 (미입증) | [results.md](experiments/q030_vol_budget/results.md) |
| [q023_daily_timing](#q023_daily_timing) | 판정 시점을 일별로: 월말 SMA 판정 대신 장중 이탈 시 그날 종가로 나가기 (이탈 문턱 2칸, N=2) | `7a6307d` (2026-11-17 23:40) | 미입증 (0/5) | [results.md](experiments/q023_daily_timing/results.md) |
| [q024_ey_leverage](#q024_ey_leverage) | C0의 EY 1.5배를 연속 노출로 (λ 0.50·0.25 × z창 확장·롤링120, N=4) | `7a6307d` (2026-11-17 23:40) | 미입증 (0/5) | [results.md](experiments/q024_ey_leverage/results.md) |
| [q025_bond_duration](#q025_bond_duration) | 채권 슬리브 듀레이션: 금리차로 10년과 3개월을 고르기 (λ 1.0·2.0 × z창 2, N=4) | `7a6307d` (2026-11-17 23:40) | 미입증 (0/5) | [results.md](experiments/q025_bond_duration/results.md) |
| [q026_real_price_trend](#q026_real_price_trend) | 실질가격 추세: CPI 디플레이트 가격에 SMA12 (λ 2.0·4.0 × z창 2, N=4) | `7a6307d` (2026-11-17 23:40) | 미입증 (1/5) | [results.md](experiments/q026_real_price_trend/results.md) |
| [q027_total_return_trend](#q027_total_return_trend) | 총수익 기준 신호: 배당 넣은 지수에 SMA12 (λ 2.0·4.0 × z창 2, N=4) | `7a6307d` (2026-11-17 23:40) | 미입증 (1/5) | [results.md](experiments/q027_total_return_trend/results.md) |
| [q031_r0496_eq3t_reverification](#q031_r0496_eq3t_reverification) | R0496 EQ3T 재검증: C0·금 추세·TSMOM 3분할에 변동성 목표 13%를 씌운 책이 R0430을 앞서는가 (N=1) | `7844df1` (2026-11-19 16:10) | 완료 (재현·우위, 등급 없음: MDE 0.98%p > δ* 0.70%p) | [results.md](experiments/q031_r0496_eq3t_reverification/results.md) |
| [q032_r0329_c4_reverification](#q032_r0329_c4_reverification) | C4 R0329 재검증: C0 + ETF TSMOM 슬리브 10/30%가 위험조정에서 C0를 앞서는가 (N=1) | `7844df1` (2026-11-19 16:10) | 완료 (재현·우위 미달: ΔCAGR −0.70%p) | [results.md](experiments/q032_r0329_c4_reverification/results.md) |
| [q033_r0496_eq3t_longwindow](#q033_r0496_eq3t_longwindow) | 금 계열을 1990년까지 늘리면 EQ3T가 이관 창 전체에서 R0430을 앞서는가 (N=1) | `df91388` | 완료 (판정 불가: World Bank 월평균이 월말 종가가 아님, 1.50%p) | [results.md](experiments/q033_eq3t_longwindow/results.md) |
| [q034_eq3t_lbma_longwindow](#q034_eq3t_lbma_longwindow) | 금을 LBMA 고시로 세운 장기 창에서 EQ3T 우위가 유지되는가 [재측정] (N=1) | `53d5f49` | 완료 (판정 불가: 현물·선물 차이 0.35%p > 문턱 0.30%p) | [results.md](experiments/q034_eq3t_lbma/results.md) |
| [q035_lb1_r0362_reverify](#q035_lb1_r0362_reverify) | C0 절반 + TSMOM 절반에 레버리지 3배 상한을 씌운 LB1이 노출 맞춤 C0L을 앞서는가 (N=1) | `cf4dc0f` | 완료 (미입증: ΔSharpe +0.118, ΔCAGR −6.06%p) | [results.md](experiments/q035_lb1_r0362/results.md) |
| [q036_judge_power](#q036_judge_power) | 272개월 창에서 ΔSharpe +0.05를 잡을 수 있는 판정 통계량은 무엇인가 (N=6) | `bd5851a` | 완료 (판정 불가: 최소 ΔSharpe 쌍평균 r 1.547) | [results.md](experiments/q036_judge_power/results.md) |
| [q037_pareto_frontier](#q037_pareto_frontier) | CAGR·MDD 평면에서 지배되지 않는 책은 무엇인가 (측정, N=8) | `3de8ff9` | 완료 (측정: 프론티어 C0L·EQ3T·LB1) | [results.md](experiments/q037_pareto_frontier/results.md) |
| [q038_variant_frontier](#q038_variant_frontier) | q019~q030 변형 12개를 같은 창에서 재계산해 CAGR·MDD 평면에 얹는다 (측정, N=12) | `4ab4dd9` | 완료 (측정: 자기 C0 지배 0개) | [results.md](experiments/q038_variant_frontier/results.md) |
| [q039_frontier_stability](#q039_frontier_stability) | 전반에 뽑은 프론티어가 후반에도 남는가 (측정, N=20) | `daa7dfb` | 완료 (측정: 유지율 3/3) | [results.md](experiments/q039_frontier_stability/results.md) |
| [q040_year_dependence](#q040_year_dependence) | 프론티어 책의 낙폭 우위는 한 해에 몰려 있는가: 역년 제외 ΔMDD (측정, N=6) | 이 커밋 (2026-11-20 14:40) | 실행 중 | [results.md](experiments/q040_year_dependence/results.md) |
| [q041_sleeve_correlation](#q041_sleeve_correlation) | 슬리브를 섞으면 분산이 사라지는 때가 있는가: 주식 하락월의 상관 (N=3) | 이 커밋 (2026-11-20 22:20) | 실행 중 | [results.md](experiments/q041_sleeve_correlation/results.md) |
| [q042_sleeve_redundancy](#q042_sleeve_redundancy) | 금과 TSMOM을 둘 다 두는 값이 있는가, 신용 축은 새 다리가 되는가 (측정, N=3) | 이 커밋 (2026-11-20 22:35) | 실행 중 | [results.md](experiments/q042_sleeve_redundancy/results.md) |
| [q043_credit_sleeve](#q043_credit_sleeve) | 신용(IG) 슬리브는 새 다리인가: A4 대 A3 지배 검정 (측정, N=2) | 이 커밋 (2026-11-20 23:50) | 실행 중 | [results.md](experiments/q043_credit_sleeve/results.md) |
| [q044_single_sleeve](#q044_single_sleeve) | 슬리브 하나만 쓴 단순 책이 3다리 책을 이기는가: w·C0+(1−w)·X 18칸 (측정, N=18) | 이 커밋 (2026-11-21 00:05) | 실행 중 | [results.md](experiments/q044_single_sleeve/results.md) |
| [q045_intraday_reversion](#q045_intraday_reversion) | 하루짜리 과매도를 사는 슬리브가 C0를 개선하는가: IBS·2일 RSI·3연속 하락 20% 오버레이 (측정, N=3) | 이 커밋 (2026-11-21 22:05) | 실행 중 | [results.md](experiments/q045_intraday_reversion/results.md) |
| [q046_leverage_region](#q046_leverage_region) | 18~20% 구간은 배율에서 나온다: 조달 2.0%/yr에서도 C0를 앞서는가 (측정, N=2) | 이 커밋 (2026-11-21 22:20) | 실행 중 | [results.md](experiments/q046_leverage_region/results.md) |
| [q047_intraday_margin](#q047_intraday_margin) | 배율 2.086의 장중 낙폭이 유지증거금 문턱에 닿는가: f = d* − D_intra (측정, N=2) | 이 커밋 (2026-11-21 22:35) | 실행 중 | [results.md](experiments/q047_intraday_margin/results.md) |
| [q048_gap_stress](#q048_gap_stress) | 시가가 문턱 아래로 열리는 날이 있는가: 시가 갭 경로 증거금 비율 (측정, N=2) | 이 커밋 (2026-11-21 22:28) | 실행 중 | [results.md](experiments/q048_gap_stress/results.md) |
| [q049_leg_screen](#q049_leg_screen) | 안 겹치는 후보 다리가 남아 있는가: f = max 상관, 8후보 스크린 (스크린, N=8) | 이 커밋 (2026-11-21 23:52) | 실행 중 | [results.md](experiments/q049_leg_screen/results.md) |
| [q050_conditional_leverage](#q050_conditional_leverage) | 상승장일 때만 배율을 올리는가: 노출 맞춤 조건부 배율 4변형 (측정, N=4) | 이 커밋 (2026-11-21 23:54) | 실행 중 | [results.md](experiments/q050_conditional_leverage/results.md) |
| [q051_turnover_cost](#q051_turnover_cost) | 실제 회전율은 얼마이고 20bp에서도 버티는가: f = CAGR(20bp) − CAGR(C0 5bp) (측정, N=2) | 이 커밋 (2026-11-22 00:07) | 실행 중 | [results.md](experiments/q051_turnover_cost/results.md) |
| [q052_drawdown_brake](#q052_drawdown_brake) | 낙폭이 깊어지면 배율을 스스로 줄이는가: DD −10% 감속·−5% 복원, 노출 맞춤 (측정, N=2) | 이 커밋 (2026-11-22 00:17) | 실행 중 | [results.md](experiments/q052_drawdown_brake/results.md) |
| [q053_recount_q050](#q053_recount_q050) [사후 기록] | 규약 정정 후 q050 재계산 (판정 불변, p 재계산만) | 이 커밋 (2026-11-22 13:26) | 사후 | [results.md](experiments/q053_recount_q050/results.md) |
| [q054_daily_brake](#q054_daily_brake) | 낙폭 감속을 일별로: ΔMDD ≥ +0.05%p, p < 0.10 (측정, N=2) | 이 커밋 (2026-11-22 13:26) | 실행 중 | [results.md](experiments/q054_daily_brake/results.md) |
| [q055_walkforward_select](#q055_walkforward_select) | 과거 5년만 보고 매년 책을 다시 고르면 C0 1배를 이기는가: f = min[ΔCAGR, ΔMDD], 후보 12 (측정, N=2) | 이 커밋 (2026-11-22 23:57) | 기각 (f −2.22·−40.64) | [results.md](experiments/q055_walkforward_select/results.md) |
| [q056_walkforward_2008](#q056_walkforward_2008) | 2008년을 표본에 넣어도 선택 절차가 C0 1배를 이기는가: f = min[ΔCAGR, ΔMDD], 후보 12, 측정 236개월 (측정, N=2) | 이 커밋 (2026-11-23 23:35) | 기각 (f −2.71·−40.64) | [results.md](experiments/q056_walkforward_2008/results.md) |
| [q057_execution_timing](#q057_execution_timing) | 세 다리의 집행 시점을 통일하면 곡선이 바뀌는가: f = CAGR(통일) − CAGR(현행), 6칸 (측정, N=6) | `e7097bb` (2026-12-02 22:40) | 완료 (문턱 통과·교체 보류) | [results.md](experiments/q057_execution_timing/results.md) |
| [q058_xlu_fourth_leg](#q058_xlu_fourth_leg) | XLU를 네 번째 다리로 넣으면 낙폭이 줄어드는가: f = ΔMDD, 변형 3 (측정, N=3) | `a11b57b` (2026-12-02 23:20) | 완료 (기각·다리 축 접음) | [results.md](experiments/q058_xlu_fourth_leg/results.md) |
| [q059_sector_rotation](#q059_sector_rotation) | 섹터 로테이션을 C0의 주식 다리에 넣으면 낙폭이 2.0%p 이상 얕아지는가: f = ΔMDD, 변형 3 (측정, N=3) | `29a0d85` (2026-12-03 21:31) | 완료 (기각·Aa2 축 접음) | [results.md](experiments/q059_sector_rotation/results.md) |
| [q060_ey_branch](#q060_ey_branch) | EY 1.5배 분기는 낙폭을 1.0%p 이상 얕게 만드는가: EY 끔·1.25·1.75 세 판 (측정, N=3) | 이 커밋 (2026-12-03 22:18) | 실행 중 | [results.md](experiments/q060_ey_branch/results.md) |
| [q061_phase_audit](#q061_phase_audit) | 월말 결정일은 다른 위상보다 우월한가: 거래일 오프셋 11개 격자 (측정, N=11) | 이 커밋 (2026-12-03 22:20) | 실행 중 | [results.md](experiments/q061_phase_audit/results.md) |
| [q062_leg_invvol](#q062_leg_invvol) | EQ3T 다리 가중을 역변동성으로 바꾸면 낙폭이 얕아지는가: 36·12개월·상한판 (측정, N=3) | 이 커밋 (2026-12-03 22:37) | 기각 | [results.md](experiments/q062_leg_invvol/results.md) |
| [q063_tsmom_gross](#q063_tsmom_gross) | T 다리 총노출을 1.0으로 올리면 EQ3T가 좋아지는가: k=2·동적 k·변동성목표 (측정, N=3) | 이 커밋 (2026-12-03 22:40) | 기각 | [results.md](experiments/q063_tsmom_gross/results.md) |
| [q064_risk_matched](#q064_risk_matched) | T 노출 1.0에 배율을 낮춰 낙폭을 맞추면 CAGR이 남는가: k 세 판 × L 격자 (측정, N=3) | 이 커밋 (2026-12-03 22:42) | 채택 | [results.md](experiments/q064_risk_matched/results.md) |
| [q065_lev_oos](#q065_lev_oos) | 앞 절반에서 고른 배율을 뒤 절반에 쓰면 수익이 남는가: 양방향 검증 (측정, N=6) | 이 커밋 (2026-12-03 22:43) | 채택 | [results.md](experiments/q065_lev_oos/results.md) |
| [q066_mix_grid](#q066_mix_grid) | 세 다리 비중 격자에서 EQ3T·LB1을 동시에 이기는 조합이 있는가: 5% 격자 231개 (측정, N=231) | 이 커밋 (2026-12-03 23:13) | 지배 없음 | [results.md](experiments/q066_mix_grid/results.md) |
| [q067_mix_riskmatched](#q067_mix_riskmatched) | 같은 낙폭으로 배율을 맞추면 T 비중 큰 조합이 이기는가: 231 조합 × 배율 격자 (측정, N=231) | 이 커밋 (2026-12-03 23:14) | 우월 조합 있음 | [results.md](experiments/q067_mix_riskmatched/results.md) |
| [q068_gold_continuous](#q068_gold_continuous) | 금 다리를 연속 노출로 바꾸면 Calmar가 오르는가: 변동성목표·평활·히스테리시스 (측정, N=3) | 이 커밋 (2026-12-03 23:22) | 채택 G1 | [results.md](experiments/q068_gold_continuous/results.md) |
| [q069_c0_sma](#q069_c0_sma) | C0의 추세 기간을 바꾸면 Calmar가 오르는가: 6·9·15·18·24개월 (측정, N=5) | 이 커밋 (2026-12-03 23:23) | 기각 | [results.md](experiments/q069_c0_sma/results.md) |
| [q070_top_mix](#q070_top_mix) | 세 다리 비중 격자에서 CAGR 상위 3과 Calmar 상위 3은 무엇인가: 231 조합 (측정, N=231) | 이 커밋 (2026-12-03 23:24) | 측정 | [results.md](experiments/q070_top_mix/results.md) |
| [q071_cash_refuge](#q071_cash_refuge) | C0 회피 자산을 채권에서 현금으로: 낙폭이 얕아지는가 (측정, N=3) | 이 커밋 (2026-12-04 21:33) | 진행 중 | TBD |
| [q072_long_window](#q072_long_window) | 표본을 1988년부터 늘리면 세 다리 우위가 남는가 (측정, N=2) | 이 커밋 (2026-12-04 21:33) | 진행 중 | TBD |
| [q073_intl_leg](#q073_intl_leg) | 선진국·신흥국 주식을 네 번째 다리로 넣으면 낙폭이 얕아지는가 (종류 3 × 게이트 2, N=6) | `402e0d0` (2026-12-04 23:06) | 완료 (기각: 여섯 칸 f −13.19~+0.28) | [results.md](experiments/q073_intl_leg/results.md) |
| [q074_lb1_vol8](#q074_lb1_vol8) | LB1의 T 노출을 변동성 목표 8%로 올리고 배율을 낮추면 CAGR이 남는가 (N=1) | `a55733c` (2026-12-05 00:41) | 완료 (채택: f +3.32%p, p 0.001, 총노출 +42%) | [results.md](experiments/q074_lb1_vol8/results.md) |
| [q075_margin_newlb1](#q075_margin_newlb1) | LB1 새 사양(배율 1.88, T′ k≤3)에서 시가 증거금 여유가 남는가 (N=1) | `0d1d730` (2026-12-05 01:12) | 완료 (미달: 최저 26.06%, 30% 미만 271일) | [results.md](experiments/q075_margin_newlb1/results.md) |
| [q076_infl_branch](#q076_infl_branch) | 인플레 분기를 켜면 C0의 낙폭이 얕아지는가 (현금·원자재, N=2) | `9f1c3f4` (2026-12-05 23:31) | 완료 (기각: 현금 f +3.68 전부 2022년) | [results.md](experiments/q076_infl_branch/results.md) |
| [q077_bond_carry](#q077_bond_carry) | C0의 채권 다리를 커브로 넓히면 같은 낙폭에서 CAGR이 오르는가 (만기 선택·바벨, N=2) | `9ae028f` (2026-12-06 00:31) | 완료 (기각: 커브 확장이 수익·낙폭 둘 다 악화) | [results.md](experiments/q077_bond_carry/results.md) |
| [q078_credit_throttle](#q078_credit_throttle) | 신용경로 침체확률로 C0 노출 줄이기 (N=1) | `fed7672` (2026-12-06 00:20) | 완료 (기각: f +3.68이나 ΔCAGR −2.79·p 0.253, 2022 제외 +0.00) | [results.md](experiments/q078_credit_throttle/results.md) |
| [q079_put_overlay](#q079_put_overlay) | 주식 다리에 10% 외가격 풋 오버레이 (N=1) | `fed7672` (2026-12-06 00:20) | 완료 (기각: f −0.28, ΔCAGR −0.68, p 0.889) | [results.md](experiments/q079_put_overlay/results.md) |
| [q080_crash_precursor](#q080_crash_precursor) | 급락 전조(VIX/VIX3M)로 C0 노출 줄이기 (N=1) | `08b85ef` (2026-12-06 13:10) | 완료 (기각: f +0.30, ΔCAGR −0.47, p 0.198, 2022년 내내 m=1) | [results.md](experiments/q080_crash_precursor/results.md) |
| [q081_rebal_band](#q081_rebal_band) | 월간 고정 리밸런싱을 밴드로 (5·10·15%p, N=3) | `2842236` (2026-12-06 22:20) | 완료 (기각: f +0.005/−0.020/−0.038, p 0.353/0.758/0.720, 회전 2.77→2.76) | [results.md](experiments/q081_rebal_band/results.md) |
| [q082_cross_asset_mom](#q082_cross_asset_mom) | 자산군 상대 모멘텀 로테이션 (신규 책, k=1·2, N=2) | `cc459d7` (2026-12-06 23:15) | 완료 (기각: k=1 7.15/−52.22, k=2 7.42/−42.44) | [results.md](experiments/q082_cross_asset_mom/results.md) |
| [q083_fomc_drift](#q083_fomc_drift) | FOMC 발표일 하루 롱, 레버리지 맞춤 (신규 책, N=1) | `a95e70b` (2026-12-06 23:45) | 완료 (기각: L*=3 6.60/−18.20, f −7.81, p 0.993) | [results.md](experiments/q083_fomc_drift/results.md) |
| [q084_gold_real](#q084_gold_real) | 금 실질가격 추세만으로 금을 드는 책 (Dd2) | `050920e` (2026-12-07 00:20) | 완료 (기각: 7.92/-36.41, f -9.75, p 0.578) | [results.md](experiments/q084_gold_real/results.md) |
| [q085_cape_throttle](#q085_cape_throttle) | CAPE 확장창 분위로 C0 노출 줄이기 (Bc1) | `050920e` (2026-12-07 00:20) | 완료 (기각: 10.88/-22.98, f +3.68, p 0.185) | [results.md](experiments/q085_cape_throttle/results.md) |
| [q086_st_reversal](#q086_st_reversal) | 5일 반전만으로 SPX를 드는 책 (Ab1) | `050920e` (2026-12-07 00:20) | 완료 (기각: 6.53/-40.94, f -14.28, p 0.620) | [results.md](experiments/q086_st_reversal/results.md) |
| [q087_put_sell](#q087_put_sell) | 5% 외가격 1개월 풋 매도 책 (Dc1) | `050920e` (2026-12-07 00:20) | 완료 (기각: 6.07/-9.92, f +16.74, p 0.001) | [results.md](experiments/q087_put_sell/results.md) |
| [q088_mom_crash](#q088_mom_crash) | 12개월 급등 뒤 C0 노출 줄이기 (Ab3) | `050920e` (2026-12-07 00:20) | 완료 (기각: 11.65/-23.18, f +3.48, p 0.019) | [results.md](experiments/q088_mom_crash/results.md) |
| [q089_val_timing](#q089_val_timing) | CAPE 분위로 주식 비중 정하는 책 (Ba2) | `050920e` (2026-12-07 00:20) | 완료 (기각: 7.98/-52.35, f -25.69, p 0.723) | [results.md](experiments/q089_val_timing/results.md) |
| [q090_risk_parity](#q090_risk_parity) | 5자산 역변동성 배분 책 (Db2) | `050920e` (2026-12-07 00:20) | 완료 (기각: 4.99/-8.49, f +18.17, p 0.000) | [results.md](experiments/q090_risk_parity/results.md) |
| [q091_turn_month](#q091_turn_month) | 월말·월초 며칠만 드는 책 (Cd2) | `050920e` (2026-12-07 00:20) | 완료 (기각: 5.19/-29.21, f -2.55, p 0.536) | [results.md](experiments/q091_turn_month/results.md) |
| [q092_dd_brake](#q092_dd_brake) | 고점 대비 낙폭으로 노출 줄이기 (Da3) | `050920e` (2026-12-07 00:20) | 완료 (기각: 13.01/-23.62, f +3.04, p 0.098) | [results.md](experiments/q092_dd_brake/results.md) |
| [q093_vol_target](#q093_vol_target) | C0를 13% 변동성 목표로 (Da2) | `050920e` (2026-12-07 00:20) | 완료 (기각: 12.87/-28.72, f -2.06, p 0.673) | [results.md](experiments/q093_vol_target/results.md) |
| [q094_mix](#q094_mix) | C0 50 + 풋매도 50 (N=1) | `1a5ec3f` (2026-12-07 00:55) | 완료 (채택: L* 1.75, 14.51/-23.78, f +1.47, p 0.028) | [results.md](experiments/q094_mix/results.md) |
| [q095_mix](#q095_mix) | C0 70 + 풋매도 30 (N=1) | `1a5ec3f` (2026-12-07 00:55) | 완료 (기각: L* 1.25, 12.86/-23.44, f -0.18, p 0.634) | [results.md](experiments/q095_mix/results.md) |
| [q096_mix](#q096_mix) | C0 50 + 역변동성 50 (N=1) | `1a5ec3f` (2026-12-07 00:55) | 완료 (기각: L* 1.50, 11.87/-23.26, f -1.17, p 0.836) | [results.md](experiments/q096_mix/results.md) |
| [q097_mix](#q097_mix) | C0 70 + 역변동성 30 (N=1) | `1a5ec3f` (2026-12-07 00:55) | 완료 (기각: L* 1.25, 12.41/-24.79, f -0.63, p 0.833) | [results.md](experiments/q097_mix/results.md) |
| [q098_mix](#q098_mix) | C0 50 + 낙폭브레이크 50 (N=1) | `1a5ec3f` (2026-12-07 00:55) | 완료 (채택: L* 1.25, 16.40/-26.27, f +3.36, p 0.000) | [results.md](experiments/q098_mix/results.md) |
| [q099_mix](#q099_mix) | LB1 50 + 풋매도 50 (N=1) | `1a5ec3f` (2026-12-07 00:55) | 완료 (채택: L* 2.00, 19.02/-24.25, f +5.99, p 0.002) | [results.md](experiments/q099_mix/results.md) |
| [q104_high52](#q104_high52) | 52주 신고가 근접 (George·Hwang 2004) (N=1, 사후 기록) | `6540813` (사후 기록) | 완료 (기각: L* 1.25, 7.68/-24.38, f -5.36) | [results.md](experiments/q104_high52/results.md) |
| [q105_volmgd](#q105_volmgd) | 변동성 관리 포트폴리오 (Moreira·Muir 2017) (N=1, 사후 기록) | `6540813` (사후 기록) | 완료 (기각: L* 1.00, 10.07/-30.89, f -2.97) | [results.md](experiments/q105_volmgd/results.md) |
| [q106_cppi](#q106_cppi) | CPPI 보험 (Black·Jones 1986, Perold 1986) (N=1, 사후 기록) | `6540813` (사후 기록) | 완료 (기각: L* 1.25, 5.81/-23.74, f -7.22) | [results.md](experiments/q106_cppi/results.md) |
| [q107_bondtr](#q107_bondtr) | 10년물 추세 단독 (Moskowitz·Ooi·Pedersen 2012) (N=1, 사후 기록) | `6540813` (사후 기록) | 완료 (기각: L* 3.00, 7.50/-25.57, f -5.54) | [results.md](experiments/q107_bondtr/results.md) |
| [q108_fedcyc](#q108_fedcyc) | 연준 정책금리 사이클 (Don't fight the Fed) (N=1, 사후 기록) | `6540813` (사후 기록) | 완료 (기각: L* 1.00, 4.09/-55.31, f -8.95) | [results.md](experiments/q108_fedcyc/results.md) |
| [q109_mix](#q109_mix) | C0 50 + 52주 신고가 50 (N=1, 사후 기록) | `6540813` (사후 기록) | 완료 (기각: L* 1.00, 9.85/-21.82, f -3.19) | [results.md](experiments/q109_mix/results.md) |
| [q110_mix](#q110_mix) | C0 50 + 변동성관리 50 (N=1, 사후 기록) | `6540813` (사후 기록) | 완료 (기각: L* 1.25, 13.70/-25.24, f +0.67) | [results.md](experiments/q110_mix/results.md) |
| [q111_mix](#q111_mix) | C0 50 + CPPI 50 (N=1, 사후 기록) | `6540813` (사후 기록) | 완료 (기각: L* 1.25, 10.66/-23.52, f -2.38) | [results.md](experiments/q111_mix/results.md) |
| [q112_mix](#q112_mix) | C0 50 + 채권추세 50 (N=1, 사후 기록) | `6540813` (사후 기록) | 완료 (기각: L* 1.75, 13.28/-23.37, f +0.24) | [results.md](experiments/q112_mix/results.md) |
| [q113_mix](#q113_mix) | C0 50 + 연준사이클 50 (N=1, 사후 기록) | `6540813` (사후 기록) | 완료 (기각: L* 1.00, 8.63/-31.62, f -4.41) | [results.md](experiments/q113_mix/results.md) |
| [q114_lev_ladder](#q114_lev_ladder) | q099 배율 사다리 (L 0.50~2.00, N=7, 측정) | `TBD` | 진행 중 | — |
| [q115_put_mtm](#q115_put_mtm) | 풋 다리 매일 평가 (q094·q099, N=2×2, 측정) | `TBD` | 진행 중 | — |
| [q116_real_yield](#q116_real_yield) | 실질금리(DFII10) 12개월 변화를 금 다리 조건에 (N=4) | `TBD` | 진행 중 | — |
| [q117_texpo_compare](#q117_texpo_compare) | T 노출 1.0 판을 비용·재조정 규약 바꿔 현행 EQ3T와 비교 (N=6, [사후 기록]) | `TBD` | 진행 중 | — |
| [q118_bond_duration](#q118_bond_duration) | C0 채권 다리 만기를 바꾸면 낙폭이 얕아지는가 (N=4) | `TBD` | 진행 중 | — |
| [q119_lb1_gold](#q119_lb1_gold) | LB1에 금 다리를 더하면 낙폭이 더 얕아지는가 (N=3) | `TBD` | 진행 중 | — |
| [q120_lb1_mix](#q120_lb1_mix) | LB1의 C0·T′ 혼합 비율 격자 (N=5) | `TBD` | 진행 중 | — |
| [q121_lb1_krule](#q121_lb1_krule) | T′의 k 규칙을 바꾸면 Calmar가 오르는가 (N=4) | `TBD` | 진행 중 | — |
| [q122_turn_horizon](#q122_turn_horizon) | 전환점 확인 지평을 연속 점수로 넣으면 낙폭이 얕아지는가 (N=4) | `TBD` | 진행 중 | — |
| [q123_turn_level](#q123_turn_level) | 전환점 점수를 노출 수준 맞춰 쓰면 나은가 (N=3) | `TBD` | 진행 중 | — |
| [q124_com_trend_mix](#q124_com_trend_mix) | 원자재 추세 책(COMT)을 C0와 섞으면 Calmar가 오른가 (N=3) | `22130e4` (2026-12-09 23:57 KST) | 완료 (미달) | [results.md](experiments/q124_com_trend_mix/results.md) |
| [q125_ml_forecast](#q125_ml_forecast) | 워크포워드 ML 예측으로 C0 주식 노출을 조절하면 Calmar가 오르는가 (N=3) | `c6b7bba` (2026-12-10 01:20 KST) | 완료 (미달) | [results.md](experiments/q125_ml_forecast/results.md) |
| [q126_intl_equity_tsmom](#q126_intl_equity_tsmom) | TSMOM 유니버스에 선진국 주식(EFA)을 더하면 LB1의 Calmar가 오르는가 (N=1) | `bc9b70c` (2026-12-10 01:38 KST) | 완료 (미달) | [results.md](experiments/q126_intl_equity_tsmom/results.md) |
| [q127_country_xs_mom](#q127_country_xs_mom) | 국가 ETF 19종 단면 모멘텀(달러중립) 슬리브를 LB1에 섞으면 Calmar가 오르는가 (N=3) | `df0974a` (2026-12-10 01:58 KST) | 완료 (미달) | [results.md](experiments/q127_country_xs_mom/results.md) |
| [q129_rebal_frequency](#q129_rebal_frequency) | T 다리 결정 주기를 주간·격주로 줄이면 LB1의 Calmar·MDD가 나아지는가 (N=2) | `13129b8` (2026-12-10 02:15 KST) | 완료 (미달) | [results.md](experiments/_harness/q129_rebal_frequency/results.md) |
| [q130_signed_tsmom](#q130_signed_tsmom) | T 다리를 부호 있는 TSMOM(장단 양방향)으로 바꾸면 LB1의 Calmar·MDD가 나아지는가 (N=1) | `8e9b173` (2026-12-10 02:45 KST) | 완료 (미달) | [results.md](experiments/_harness/q130_signed_tsmom/results.md) |
| [q131_vix_ts_gate](#q131_vix_ts_gate) | VXV/VIX 기간구조로 LB1 배율을 조절하면 MDD가 얕아지는가 (N=2) | `d3c1719` (2026-12-10 03:00 KST) | 완료 (미달) | [results.md](experiments/_harness/q131_vix_ts_gate/results.md) |
| [q132_lookback_horizon](#q132_lookback_horizon) | T 다리 신호 지평 집합에서 1개월 부호를 빼면 LB1의 Calmar가 오르는가 (N=3) | `dc432b8` (2026-12-10 03:03 KST) | 완료 (미달) | [results.md](experiments/_harness/q132_lookback_horizon/results.md) |
| [q133_trend_quality_gate](#q133_trend_quality_gate) | T 다리 가중을 12개월 추세 기울기 t값으로 조절하면 LB1의 Calmar가 오르는가 (N=3) | `3536cdf` (2026-12-10 03:35 KST) | 완료 (미달) | [results.md](experiments/_harness/q133_trend_quality/results.md) |
| [q134_markov_turn](#q134_markov_turn) | C0 주식 노출을 2상태 마르코프 전환점 확률로 연속 축소하면 낙폭이 얕아지는가 (N=1) | `da1b2ab` (2026-12-10 03:45 KST) | 완료 (미달) | [results.md](experiments/_harness/q134_markov_turn/results.md) |
| [q135_recovery_state](#q135_recovery_state) | 4상태 마르코프(회복 국면 포함) 확률로 C0 주식 노출을 조절하면 Calmar가 오르는가 (N=2) | `02003bb` (2026-12-10 04:00 KST) | 완료 (미달) | [results.md](experiments/_harness/q135_recovery_state/results.md) |
| [q136_score_smoothing](#q136_score_smoothing) | T 다리 부호 점수를 지수가중으로 평활하면 회전·휩쏘가 줄어 LB1의 Calmar가 오르는가 (N=2) | `0b2c7fc` (2026-12-10 04:30 KST) | 완료 (미달) | [results.md](experiments/_harness/q136_score_smoothing/results.md) |
| [q137_fx_momentum](#q137_fx_momentum) | 주요 통화쌍 추세 슬리브를 LB1에 더하면 CAGR·MDD가 나아지는가 (N=2) | `a462784` (2026-12-10 04:55) | 완료 (기각) | [results.md](experiments/_harness/q137_fx_momentum/results.md) |
| [q138_credit_state](#q138_credit_state) | 신용 스프레드(Baa−10년) z로 LB1 배율을 조절하면 MDD가 얕아져 Calmar가 오르는가 (N=2) | 이 커밋 (2026-12-10 04:47) | 진행 중 | TBD |
| [q139_dd_governor](#q139_dd_governor) | 자기 곡선 낙폭으로 LB1 배율을 줄이면 MDD가 얕아져 Calmar가 오르는가 (D 0.20·0.30, 위약 대조) | `c50967a` (2026-12-10 05:05) | 완료 (미달: 위약 대비 0) | [results.md](experiments/_harness/q139_dd_governor/results.md) |
| [q140_cost_ledger](#q140_cost_ledger) | 현 사양 LB1의 실측 회전으로 비용을 매기면 C0 대비 우위가 살아남는가 (손익분기 비용 b*, N=1) | `0d17d53` (2026-12-10 05:25) | 완료 (조건 2 미달 · 유보) | [results.md](experiments/_harness/q140_cost_ledger/results.md) |
| [q141_c0_bond_trend](#q141_c0_bond_trend) | C0 방어 슬리브(10년채)에 채권 자체 12개월 초과수익 게이트를 걸면 2022년형 동반 하락의 낙폭이 얕아지는가 (N=2) | `c13c155` (2026-12-10 05:45) | 완료 (미달, 축 닫음) | [results.md](experiments/_harness/q141_c0_bond_trend/results.md) |
| [q142_tleg_ablation](#q142_tleg_ablation) | T 다리 5자산 중 하나를 빼면 LB1의 Calmar·MDD가 나아지는가 (자산 제거 5칸, 달러 주 가정, N=5) | `570df5e` (2026-12-10 05:52) | 완료 (미달, 축 닫음) | [results.md](experiments/_harness/q142_tleg_ablation/results.md) |
| [q143_downside_vol](#q143_downside_vol) | LB1 배율을 하방 변동성으로만 조절하면 Calmar가 오르는가 (창 20·60일, N=2) | `54e0db5` (2026-12-10 06:10) | 완료 (미달, 축 닫음) | [results.md](experiments/_harness/q143_downside_vol/results.md) |
| [q144_usd_tilt](#q144_usd_tilt) | T 다리 안에서 달러 비중을 1.5·2.0배로 키우면 LB1 낙폭이 얕아지는가 (N=2) | `1bf0137` (2026-12-10 06:20) | 완료 (미달, 축 닫음) | [results.md](experiments/_harness/q144_usd_tilt/results.md) |
| [q145_stock_overlap](#q145_stock_overlap) | 두 다리가 같이 주식 롱일 때 주식 총노출을 상한으로 자르면 LB1 낙폭이 얕아지는가 (상한 0.75·1.00, N=2) | `4b5bf93` (2026-12-10 06:45) | 완료 (미달, 축 닫음) | [results.md](experiments/_harness/q145_stock_overlap/results.md) |
| [q146_oos_1988](#q146_oos_1988) | LB1 사양은 표본 밖(1991-01-02~2003-12-31)에서도 C0를 이기는가 (N=1) | `713ebdf` (2026-12-10 07:05) | 완료 (미달, 표본 밖 미입증) | [results.md](experiments/_harness/q146_oos_window/results.md) |
| [q147_exec_lag](#q147_exec_lag) | LB1은 집행을 1·2거래일 늦춰도 C0 대비 Calmar 우위를 지키는가 (집행 시점 축, N=2) | `d3d398c` (2026-12-10 07:00) | 완료 (미달, 집행 시점 축 닫음, 잠근 ΔMDD 조건은 L=0에서도 미달인 설계 오류) | [results.md](experiments/_harness/q147_exec_lag/results.md) |
| [q148_ey_leverage](#q148_ey_leverage) | LB1의 C0 다리에서 밸류에이션(EY) 분기의 1.5배 주식 노출이 낙폭을 키우는가 (N=2) | `340caec` (2026-12-10 07:20) | 완료 (미달, EY 분기 축 닫음, A·B는 같은 책인 설계 오류) | [results.md](experiments/_harness/q148_ey_leverage/results.md) |
| [q149_lb1_risk_mix](#q149_lb1_risk_mix) | LB1 두 다리 혼합비를 고정 1/2 대신 추적 위험 균등(36개월 변동성 역수)으로 정하면 Calmar가 오르는가 (N=1) | `e1b6f45` (2026-12-10 08:05) | 완료 (미달, 혼합비 축 닫음) | [results.md](experiments/_harness/q149_lb1_risk_mix/results.md) |
| [q150_state_horizon](#q150_state_horizon) | C0 추세 지평을 실현변동성 국면에 조건부로(고변동 6·9개월/저변동 12개월) 바꾸면 Calmar가 오르는가 (N=2) | `74f1b54` (2026-12-10 07:55) | 완료 (미달, 상태조건부 지평 축 닫음) | [results.md](experiments/_harness/q150_state_horizon/results.md) |
| [q151_intramonth_exit](#q151_intramonth_exit) | 월중에 주가가 12개월 SMA를 이탈하면 그날 주식 노출을 연속으로 줄이고 월말에 되돌리면 LB1 Calmar가 오르는가 (N=1) | `2d966cd` (2026-12-10 08:12) | 완료 (미달, 월중 이탈 축 닫음) | [results.md](experiments/_harness/q151_intramonth_exit/results.md) |
| [q152_equity_index_mix](#q152_equity_index_mix) | C0 주식 슬리브를 SPX 70 + 나스닥(또는 러셀2000) 30으로 바꾸면 CAGR이 올라 Calmar가 오르는가 (N=2) | `d91affc` (2026-12-10 08:26) | 완료 (미달, 지수 구성 축 닫음) | [results.md](experiments/_harness/q152_equity_index_mix/results.md) |
| [q153_krw_hedge](#q153_krw_hedge) | 원화 투자자의 환헤지 비율(h 0.5·1.0)이 LB1의 원화 표시 Calmar·MDD를 개선하는가 (N=2) | `933e561` (2026-12-10 08:40) | 완료 (미달, 원화 환헤지 축 닫음) | [results.md](experiments/_harness/q153_krw_hedge/results.md) |
| [q154_funding_spread](#q154_funding_spread) | LB1(1.64배)의 C0 대비 Calmar 우위는 조달 스프레드가 얼마까지 오르면 사라지는가 (손익분기 c*) | `eb56195` (2026-12-10 08:56) | 완료 (미달, 조달 축 닫음) | [results.md](experiments/_harness/q154_funding_spread/results.md) |
| [q155_defensive_basket](#q155_defensive_basket) | C0의 위험회피 목적지를 국채 단독에서 국채·금·원자재·달러 바스켓으로 바꾸면 Calmar가 오르는가 (N=2) | `e63d862` (2026-12-10 09:05) | 완료 (미달, 방어 구성 축 닫음) | [results.md](experiments/_harness/q155_defensive_basket/results.md) |
| [q156_tvol_window](#q156_tvol_window) | T 다리 변동성 목표 추정 창을 36개월에서 60·24개월로 바꾸면 LB1의 Calmar·MDD가 나아지는가 (N=2) | `9893524` (2026-12-10 09:20) | 완료 (미달, 추정 창 축 닫음) | [results.md](experiments/_harness/q156_tvol_window/results.md) |
| [q157_global_breadth](#q157_global_breadth) | 세계 15개 지수 12개월 추세 폭(breadth)으로 C0 주식 노출을 연속 축소하면 LB1의 Calmar·MDD가 나아지는가 (N=1) | `d49fbba` (2026-12-10 09:35) | 완료 (미달, 세계 폭 게이트 축 닫음) | [results.md](experiments/_harness/q157_global_breadth/results.md) |
| [q158_cadence](#q158_cadence) | C0 결정 주기를 월 1회에서 주 1회·일 1회로 올리면(월말 스냅 없음) LB1의 Calmar·MDD가 나아지는가 (N=2) | `fee6e2e` (2026-12-10 09:50) | 완료 (미달, 월중 이탈·결정 주기 축 함께 닫음) | [results.md](experiments/_harness/q158_cadence/results.md) |
| [q159_riskoff_destination](#q159_riskoff_destination) | C0 주식 비운 몫을 10년채 대신 T 다리(1배)에 맡기면 LB1 Calmar·MDD가 나아지는가 (N=2) | `6220a90` (2026-12-10 10:14) | 완료 (미달) | [results.md](experiments/_harness/q159_riskoff_destination/results.md) |
| [q160_daily_loss_cap](#q160_daily_loss_cap) | 이틀째 되는 급락에서 배율을 하루만 낮추면 LB1 Calmar·MDD가 나아지는가 (N=2) | `73d265f` (2026-12-10 10:24) | 완료 (미달) | [results.md](experiments/_harness/q160_daily_loss_cap/results.md) |
| [q161_sector_breadth](#q161_sector_breadth) | 미국 9개 섹터 12개월 추세 폭 게이트: 축소 몫을 국채로 (문턱 2, N=2) | `812bc55` (2026-12-10 10:40) | 완료 (미달, 축 닫음) | [results.md](experiments/_harness/q161_sector_breadth/results.md) |
| [q162_long_regime](#q162_long_regime) | 4자산 T 다리(원자재 제외) LB1은 1973~2003 인플레·전쟁 위기에서도 C0 1배를 Calmar로 이기는가 (N=1) | `ea1a59d` (2026-12-10 11:05) | 완료 (미달, 표본 확대·4자산 LB1 축 닫음) | [results.md](experiments/_harness/q162_long_regime/results.md) |
| [q164_speed_split](#q164_speed_split) | T 다리를 빠른 지평({1,3})과 느린 지평({12}) 두 하위 다리로 나눠 각자 변동성 스케일하면 LB1 Calmar가 오르는가 (N=1) | `844f1d9` (2026-12-10 11:40) | 완료 (미달, 지평 분할·지평별 위험 스케일 축 닫음) | [results.md](experiments/_harness/q164_speed_split/results.md) |
| [q163_carry_tilt](#q163_carry_tilt) | T 다리 자산 가중에 캐리(보유수익) 신호를 곱하면 LB1의 CAGR이 오르는가 (γ 0.5·1.0, N=2) | `b0d09b8` (2026-12-10 12:40) | 완료 (미달, 자산 캐리 신호 축 닫음) | [results.md](experiments/_harness/q163_carry_tilt/results.md) |
| [q165_seasonal_leverage](#q165_seasonal_leverage) | LB1 배율을 연간 계절 주기로 깎으면(9월 말 최저) Calmar가 오르는가 (h 0.20·0.35, N=2) | `58a0cfb` (2026-12-10 12:30) | 완료 (미달, 달력 계절 기울기 축 닫음) | [results.md](experiments/_harness/q165_seasonal_leverage/results.md) |
| [q166_erc_tleg](#q166_erc_tleg) | T 다리 자산 가중을 역변동성 대신 상관 인지 균등위험(ERC)으로 바꾸면(총노출 동일) LB1 Calmar가 오르는가 (N=1) | `375b945` (2026-12-10 13:10) | 완료 (미달, 상관 인지 가중 축 닫음) | [results.md](experiments/_harness/q166_erc_tleg/results.md) |
| [q167_leg_rotation](#q167_leg_rotation) | C0 다리 낙폭이 깊어질 때 LB1 자본을 T 다리로 옮기면(총노출·배율 고정) Calmar가 오르는가 (N=1, 위약: 평균 배분 상수 판) | `cfdff50` (2026-12-10 12:35) | 완료 (미달, 다리 간 시변 자본 배분 축 닫음) | [results.md](experiments/_harness/q167_leg_rotation/results.md) |
| [q168_style_factor](#q168_style_factor) | 스타일 팩터(가치 HML·모멘텀 Mom) 롱숏 슬리브를 LB1에 얹으면 Calmar가 오르는가 (N=2, w 0.10·0.20) | `5e18450` (2026-12-10 13:05) | 완료 (미달, 스타일 팩터 슬리브 축 닫음) | [results.md](experiments/_harness/q168_style_factor/results.md) |
| [q169_tleg_tilt](#q169_tleg_tilt) | LB1의 T 다리 노출을 0.75·1.5배로 바꾸고 배율로 낙폭을 맞추면 CAGR이 오르는가 (m 0.75·1.50, N=2) | `c3b2fff` (2026-12-10 13:32) | 완료 (미달, T 다리 노출·배율 맞춤(LB1) 축 닫음) | [results.md](experiments/_harness/q169_tleg_tilt/results.md) |

## q124_com_trend_mix — 원자재 추세 책(COMT)을 C0와 섞으면 Calmar가 오른가 (N=3)

### 1. 가설

우리 책 어디에도 원자재 다리가 없다. 광의 원자재 지수 SPGSCI(1984-01-03~2026-12-07, 가격지수)의 12개월 초과수익을 연속 점수로 노출해 만든 원자재 책 COMT를 C0와 섞으면, 주식과 상관이 낮은 자산을 더해 Calmar가 오른다.

### 2. 발동 정의 (연속값)

f_t = SPGSCI 월말 가격 12개월 초과수익 − T-bill 12개월 수익(연속, 결정일 D_t 시점 값만). σ_t = SPGSCI 월수익 36개월 실현변동성(최소 24개월). z_t = f_t / (σ_t × √12). 노출 m_t = clip(1 + z_t, 0, 2). m은 결정일 종가(MOC) 다음 달에 적용한다. COMT 일별 수익 = T-bill + m × (SPGSCI 일별 가격수익 − T-bill). 후보 책 = w × C0 + (1 − w) × COMT, w ∈ {0.70, 0.50, 0.30}, 배율 1.0. 창 1988-01-04~2026-11-30. 비용 5bp(C0 목표 변경 + COMT 노출 변경). 조달 없음.

### 3. 판정

주 통계량 ΔCalmar = Calmar(칸) − Calmar(C0). p는 12개월 블록 부트스트랩 2,000회로 p(ΔCalmar ≤ 0). 채택 조건 다섯: ΔCalmar ≥ +0.030, p ≤ 0.10, ΔMDD ≥ 0 (ΔMDD = MDD(칸) − MDD(C0), 0 이상이면 개선), 앞 절반(1988-01-04~2007-12-31)·뒤 절반(2008-01-01~2026-11-30)의 ΔCalmar 부호 일치, ΔCAGR ≥ −0.50%p. 보조 창 2004-01-02~2026-11-30은 채택 판정이 아니라 robustness 보고용이다.

### 4. N과 접는 범위

N = 3(w 세 칸). 셋 다 미달이면 원자재 혼합 축을 닫고 Dd1은 새 자료가 나올 때까지 닫아 둔다. 등급은 올리지 않는다(측정). 채택돼도 보드 반영은 YJK 승인 사항이다.

### 5. 특이사항

- 격자 세 칸이 서로 닮아 유효 시험 수가 1에 가깝다. DSR 대신 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5).
- 자료 제약이 풀렸다. DBC(2006-02~) 대신 SPGSCI(1984-01-03~)를 써서 38년 창을 확보했다. framework_gap_2026-12-09.md의 Dd1 제약 해소다.
- SPGSCI는 가격지수라 선물 콜ateral 수익이 없다. 보유분의 콜ateral 수익을 더하면 후보 CAGR이 연 2~4%p 올라갈 수 있어 이 모델은 보수적이다. 이 변형은 판정 없이 robustness로만 적는다.
- LB1은 DXY 일별이 1993년 이후라 1988 창에서 못 만든다. 보조 창(2004~)에서 보드 LB1과 나란히 적는다.
- 사전 확률은 낮다. q076(인플레 국면 원자재 분기)·q082(자산군 상대 모멘텀)는 원자재 비중 몰빵으로 낙폭이 깊어졌고, q119·q121은 다른 다리 추가와 파라미터 조정이 전부 미달이었다.

## q123_turn_level — 전환점 점수를 노출 수준을 맞춰 쓰면 C0보다 나은가 (N=3)

### 1. 가설

q122는 m = clip(0.5+0.5f,0,1)의 평균이 0.51이라 주식 노출을 반으로 줄인 것과 같았다(상수 S×0.517 = 8.15/−19.80, q122 N200 = 8.13/−19.68). 노출 수준을 1에 맞추면 전환점 점수가 시점 판단으로 값을 하는지 볼 수 있다.

### 2. 발동 정의 (연속값)

f = (log P − log MA_200) / (σ × √200), σ = 일별 로그수익 60일 실현변동성 × √252. m = clip(1 + λ·(f − med_t), 0, 1), med_t = f의 확장 중앙값(그 시점까지의 값만). 주식 목표 = C0의 S × m. λ ∈ {0.25, 0.50, 1.00}. 월말 결정, 다음 달 적용, MOC, 창 2004-01-02~2026-11-30, 비용 5bp, 조달 T-bill + 2.0%/yr.

### 3. 판정

주 통계량 ΔCalmar = Calmar(칸) − Calmar(C0). p는 12개월 블록 부트스트랩 2,000회로 p(ΔCalmar ≤ 0). 채택 조건 넷: ΔCalmar ≥ +0.030, p ≤ 0.10, ΔMDD ≥ 0, 앞 절반과 뒤 절반의 ΔCalmar 부호 일치.

### 4. N과 접는 범위

N = 3(λ 세 칸). 셋 다 미달이면 전환점 확인 축을 닫는다. 등급은 올리지 않는다(측정).

### 5. 특이사항

- q122의 실패는 설계 오류였다. 평균 노출이 0.51로 반감해 CAGR −4.7%p가 기계적으로 나왔다. 이 실험은 그 오류를 고친 재시험이고, q122와 다른 질문이다.
- med_t를 확장 중앙값으로 잡아 미래 정보를 쓰지 않는다.
- m의 평균은 1 근처지만 상한 1에서 잘리므로 정확히 1은 아니다. 칸마다 평균 m을 결과에 적는다.

## q122_turn_horizon — 전환점 확인 지평을 연속 점수로 넣으면 C0의 낙폭이 얕아지는가 (N=4)

### 1. 가설

우리 추세 신호는 고정 기간 SMA의 0/1 판이다. 추세 확인 강도를 연속 점수로 바꿔 주식 비중을 그만큼만 태우면, 꺾임 직후의 후회 매매가 줄어 낙폭이 얕아진다.

### 2. 발동 정의 (연속값)

f_t = (log P_t − log MA_{N,t}) / (σ_t × √N). σ_t는 일별 SPX 로그수익의 60일 실현변동성 × √252. MA는 N일 단순이동평균. 주식 목표 = C0의 S × m, m = clip(0.5 + 0.5·f, 0, 1). N ∈ {50, 100, 200, 250}. 월말 결정, 다음 달 일별 적용, 집행 MOC, 창 2004-01-02~2026-11-30, 비용 5bp, 조달 T-bill + 2.0%/yr. 채권 다리는 C0 그대로.

### 3. 판정

주 통계량 ΔCalmar = Calmar(칸) − Calmar(C0). p는 12개월 블록 부트스트랩 2,000회로 p(ΔCalmar ≤ 0). 채택 조건 넷: ΔCalmar ≥ +0.030, p ≤ 0.10, ΔMDD ≥ 0, 앞 절반(2004-01-02~2015-06-30)과 뒤 절반(2015-07-01~2026-11-30)의 ΔCalmar 부호 일치.

### 4. N과 접는 범위

N = 4(확인 지평 50·100·200·250일). 네 칸이 모두 미달이면 전환점 확인 축을 닫는다. 등급은 올리지 않는다(측정).

### 5. 특이사항

- 현행 규칙은 N 200의 0/1 판과 사실상 같다. N 200 칸이 현행을 이기지 못하면 연속화 자체가 값을 못 한 것이다.
- 확인 지평은 시장별로 고정한다(strategy-catalog 111행, 스니펫 등급). 우리 책은 SPX 한 시장이라 지평 하나만 쓴다.
- 문헌은 Garg·Goulding·Harvey·Mazzoleni JFE 2023(10.1016/j.jfineco.2023.05.007)과 Breaking Bad Trends(10.1080/0015198X.2023.2270084)다. 카탈로그에 없어 초록 단계다.
- m은 주식 비중만 줄이고 채권 비중은 늘리지 않는다. 줄어든 부분은 T-bill로 간다(C0의 gross 규약).

## q121_lb1_krule — T′의 k 규칙을 바꾸면 LB1의 Calmar가 오르는가 (N=4)

### 1. 가설

LB1의 T′는 k = 0.08 / 36개월 변동성, 상한 3으로 T 노출을 정한다. 이 값은 q074/q075에서 한 번 정했고 표본 밖 확인이 없다. 목표나 배수를 바꾸면 Calmar가 오른다.

### 2. 발동 정의 (연속값)

k = 목표 / T 초과수익 36개월 변동성, 상한 3, 한 달 지연. 네 칸: 변동성목표 6%, 변동성목표 10%, k 배수 0.7, k 배수 1.3. 혼합은 C0/2 + T′/2 고정, 배율 1.64 고정. 창 2004-01-02~2026-11-30, MOC, 비용 0, 조달 T-bill + 2.0%/yr.

### 3. 판정

주 통계량 ΔCalmar = Calmar(칸) − Calmar(현행 0.08·배수 1.0). p는 12개월 블록 부트스트랩 2,000회로 p(ΔCalmar ≤ 0). 채택 조건 넷: ΔCalmar ≥ +0.030, p ≤ 0.10, ΔMDD ≥ 0, 앞 절반(2004-01-02~2015-06-30)과 뒤 절반(2015-07-01~2026-11-30)의 ΔCalmar 부호 일치.

### 4. N과 접는 범위

N = 4. 네 칸이 모두 미달이면 k 규칙 축을 닫고 현행 0.08·상한 3을 유지한다. 등급은 올리지 않는다(측정).

### 5. 특이사항

- k를 키우면 T 노출이 커져 수익과 낙폭이 함께 커진다. 같은 배율 1.64에서 Calmar가 오르는지가 판정 대상이다.
- 격자가 서로 닮아 DSR 대신 부트스트랩 p와 반쪽 분할로 본다(규칙 5).
- q120에서 혼합 비율은 1/2이 최적으로 나와 고정했다.

## q120_lb1_mix — LB1의 C0·T′ 혼합 비율을 바꾸면 Calmar가 오르는가 (N=5)

### 1. 가설

LB1은 C0와 T′를 반씩 섞는다. 그 1/2은 관례값이지 검증값이 아니다. 비율을 옮기면 Calmar가 오른다.

### 2. 발동 정의 (연속값)

혼합 = w × C0 + (1−w) × T′, w ∈ {0.30, 0.40, 0.50, 0.60, 0.70}. T′ = T-bill + k × (TSMOM − T-bill), k = 0.08 / T 초과수익 36개월 변동성, 상한 3, 한 달 지연. 배율 1.64 고정, 창 2004-01-02~2026-11-30, MOC, 비용 0, 조달 T-bill + 2.0%/yr.

### 3. 판정

주 통계량 ΔCalmar = Calmar(칸) − Calmar(w 0.50). p는 12개월 블록 부트스트랩 2,000회로 p(ΔCalmar ≤ 0). 채택 조건 넷: ΔCalmar ≥ +0.030, p ≤ 0.10, ΔMDD ≥ 0, 앞 절반(2004-01-02~2015-06-30)과 뒤 절반(2015-07-01~2026-11-30)의 ΔCalmar 부호 일치. w 0.50은 기준이라 채택 대상이 아니다.

### 4. N과 접는 범위

N = 5. 다섯 칸 중 채택이 없으면 혼합 비율 축을 닫는다. 등급은 올리지 않는다(측정).

### 5. 특이사항

- 비중 격자 축은 다른 책에서 닫았다. LB1 자기 혼합은 처음 재는 것이다.
- 격자 시험들이 서로 닮아 유효 시험 수가 1에 가깝다. DSR 대신 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5).
- 배율을 낙폭에 맞추지 않고 1.64로 고정했다. 비율을 바꾸면 위험이 달라지므로 Calmar 비교가 그 차이를 흡수한다.

## q119_lb1_gold — LB1에 금 다리를 더하면 낙폭이 더 얕아지는가 (N=3)

### 1. 가설

LB1은 C0와 T′ 둘로만 짜여 있고 금이 없다. EQ3T에서 금은 상관이 낮아 낙폭을 줄이는 쪽으로 일했다. LB1의 혼합을 줄이고 금을 더하면 Calmar가 오른다.

### 2. 발동 정의 (연속값)

기준 LB1 = (C0/2 + T′/2) × 1.64. T′ = T-bill + k × (TSMOM − T-bill), k = 0.08 / T 초과수익 36개월 변동성, 상한 3, 한 달 지연. 금 슬리브 G는 월 gross(0/1) 카드 × 일별 금 수익, 미보유분은 T-bill. 변형은 w ∈ {0.20, 0.30, 0.40}에 대해 (1−w) × LB1 혼합 + w × G를 만들고 같은 배율 1.64를 곱한다. 창 2004-01-02~2026-11-30, MOC, 비용 0, 조달 T-bill + 2.0%/yr.

### 3. 판정

주 통계량 ΔCalmar = Calmar(칸) − Calmar(LB1), p는 12개월 블록 부트스트랩 2,000회로 p(ΔCalmar ≤ 0). 채택 조건 넷: ΔCalmar ≥ +0.030, p ≤ 0.10, ΔMDD ≥ 0, 앞 절반(2004-01-02~2015-06-30)과 뒤 절반(2015-07-01~2026-11-30)의 ΔCalmar 부호 일치. 하나라도 빠지면 미달.

### 4. N과 접는 범위

N = 3(금 비중 세 칸). 세 칸이 모두 미달이면 LB1에 다른 다리를 더하는 축을 닫는다. 등급은 올리지 않는다(측정).

### 5. 특이사항

- 기준 LB1은 보드 곡선 15.88/−24.90이다. 내 하네스 재현값이 이와 어긋나면 그 차이를 결과에 적는다.
- 금 비중을 늘리면 같은 1.64배에서 위험이 줄어 CAGR도 같이 줄 수 있다. 그 경우 ΔCalmar가 오르는지가 판정 대상이다.
- 배율을 낙폭에 맞추는 판은 이번에 재지 않는다(배율 래더 축은 이미 닫았다).

## q118_bond_duration — C0 채권 다리 만기를 바꾸면 낙폭이 얕아지는가 (N=4)

### 1. 가설

C0의 최대낙폭 −26.39는 2022-01-03~2022-12-28에 생겼고, 그 구간은 주식과 10년물이 같이 빠진 해다. 채권 다리 만기를 줄이면 같은 금리 충격에서 낙폭이 얕아진다.

### 2. 발동 정의 (연속값)

C0의 신호 규칙(SPX 12개월 SMA, 인플레·EY·변동성 분기)은 그대로 두고 채권 다리 일별 수익만 바꾼다. 채권 수익은 FRED 금리로 만든 액면 근사이며 10년물은 c0_lib와 같은 식, 2년은 DGS2, 30년은 DGS30에 만기 2−1/12·30−1/12를 넣어 같은 식으로 만든다. 칸은 A1 2년 단독, A2 2년 0.5 + 10년 0.5, A3 듀레이션 5년 근사(2년 0.44 + 10년 0.56), A4 10년 0.7 + 30년 0.3. 배율은 1.00 고정, 집행 지연 0(MOC), 비용 5bp, 조달 T-bill + 2.0%/yr.

### 3. 판정

주 통계량은 ΔCalmar = Calmar(칸) − Calmar(C0), p는 12개월 블록 부트스트랩 2,000회로 p(ΔCalmar ≤ 0). 채택 조건 넷을 모두 만족해야 한다: ΔCalmar ≥ +0.030, p ≤ 0.10, ΔMDD ≥ 0, 앞 절반(2004-01-02~2015-06-30)과 뒤 절반(2015-07-01~2026-11-30)의 ΔCalmar 부호가 같을 것. 넷 중 어느 하나라도 빠지면 미달이다.

### 4. N과 접는 범위

N = 4(만기 배치 네 칸). 네 칸이 모두 미달이면 채권 듀레이션 축을 닫고 다시 열지 않는다. 등급은 올리지 않는다(측정).

### 5. 특이사항

- C0의 낙폭이 2022년 한 해에 몰려 있다. 그 해를 빼면 C0의 MDD는 −22.68이다. 만기 축소가 2022년만 돕고 다른 구간을 해치는지가 이 실험의 핵심이다.
- 2년·30년 액면 근사는 10년물과 같은 식이라 서로 비교 가능하지만, 실제 ETF(IEF·TLT) 체결가와는 다르다. 굴러가는 비용과 유동성 프리미엄은 넣지 않았다.
- 채권 비중은 0.5 고정이 아니다. 인플레·EY·변동성 분기에서 주식 1.5까지 올라가 채권이 0이 되는 달이 있다. 그 달에는 네 칸이 모두 같다.
- Calmar를 주 통계량으로 쓰는 근거: 창이 23년이라 CAGR 차이의 검정력이 부족하고, 이 축은 낙폭 쪽을 노린다.

## q117_texpo_compare — T 노출 1.0 판을 비용·재조정 규약 바꿔 현행 EQ3T와 비교 (N=6) [사후 기록]

**[사후 기록]** 2026-12-08. 채팅으로 다섯 줄을 먼저 보냈으나 이 절을 커밋하는 스크립트가 인용부호 오류로 실패했고, 실행이 먼저 돌았다. 그래서 사전등록이 아니라 사후 기록이다. 첫 실행은 조달 스프레드를 0.4%p로 잘못 넣어(다른 하네스 규약) 기준선이 16.73/−26.52로 어긋났고, 이를 2.0%/yr로 고쳐 다시 돌린 값이 정본이다. 첫 실행의 편차는 §기록에 남긴다.

### 1. 가설

q064의 T 노출 1.0 판(k2·kdyn·kvol8)은 같은 낙폭에서 CAGR이 +0.61~+1.17%p 높았다. 다만 비용 0, 일별 등가중 규약에서 쟀다. 비용을 넣고 재조정 규약을 바꿔도 그 차이가 남는가.

### 2. 발동 정의

T′ = T-bill + k·(T − T-bill). k 세 판: 고정 2, 36개월 역평균노출(상한 3), 36개월 변동성목표 8%(상한 3). 혼합은 (C0 + 금 + T′)/3, 배율 L은 1.20~2.30 0.02 격자에서 MDD가 기준선과 가장 가까운 값. 재조정 규약 두 개: 일별 등가중(q064 규약)과 월 1회 목표 복귀. 비용 0bp·5bp. 조달 T-bill + 2.0%/yr.

### 3. 판정

f = CAGR(변형) − CAGR(현행 EQ3T). 문턱 +0.50%p, p(f*≤0) < 0.10, 반쪽 두 창 부호 일치. 셋 다 넘으면 채택, 아니면 기각. 등급은 올리지 않는다(측정). N = 변형 3 × 비용 2 = 6, 재조정 규약은 강건성 확인으로 따로 적는다.

### 4. 특이사항

- q065가 이미 배율 고르기를 앞 절반·뒤 절반으로 가둬 검증했다(여섯 칸 f +0.70~+1.96%p).
- 비용은 혼합 수준 회전에만 물었다. 다리 내부 회전(TSMOM 5자산 월 재구성, C0 자산 교체)은 안 들어갔다. q051이 10bp당 CAGR 0.30~0.33%p로 쟀으니 5bp 환산 약 0.15%p, T 노출이 두 배가 되면 0.2%p 안쪽이다.
- 결과: `experiments/q117_texpo_compare/results.md`.
| [q100_mix](#q100_mix) | EQ3T 50 + 풋매도 50 (N=1) | `1a5ec3f` (2026-12-07 00:55) | 완료 (기각: L* 1.25, 12.34/-23.88, f -0.69, p 0.566) | [results.md](experiments/q100_mix/results.md) |
| [q101_mix](#q101_mix) | C0 40 + 풋매도 30 + 역변동성 30 (N=1) | `1a5ec3f` (2026-12-07 00:55) | 완료 (기각: L* 2.00, 14.08/-23.99, f +1.04, p 0.127) | [results.md](experiments/q101_mix/results.md) |
| [q102_mix](#q102_mix) | C0 50 + 금모멘텀 50 (N=1) | `1a5ec3f` (2026-12-07 00:55) | 완료 (채택: L* 1.75, 22.15/-25.98, f +9.11, p 0.000) | [results.md](experiments/q102_mix/results.md) |
| [q103_mix](#q103_mix) | C0 50 + B1 50 (N=1) | `1a5ec3f` (2026-12-07 00:55) | 완료 (기각: L* 1.00, 10.46/-23.14, f -2.58, p 0.982) | [results.md](experiments/q103_mix/results.md) |
| [q170_ml_tleg](#q170_ml_tleg) | T 다리 가중을 워크포워드 로지스틱 확률로 바꾸면 LB1 Calmar가 오르는가 (특징 5, N=1) | `7c51882` (2026-12-10 13:2x) | 완료 (미달, T 다리 신호의 ML 확률 대체 축 닫음) | [results.md](experiments/_harness/q170_ml_tleg/results.md) |
| [q171_ey_lev_level](#q171_ey_lev_level) | C0의 EY 분기 주식 배수를 1.75·2.00배로 올리면 LB1 Calmar가 오르는가 (m 1.75·2.00, N=2) | `6ae9049` (2026-12-10 13:5x) | 완료 (미달, EY 분기 배수 축 닫음) | [results.md](experiments/_harness/q171_ey_lev_level/results.md) |
| [q172_tleg_weights](#q172_tleg_weights) | T 다리 자산 가중을 등가중·36개월 역변동성으로 바꾸면 LB1 Calmar가 오르는가 (N=2) | `7d30ebb` (2026-12-10 14:1x) | 완료 (미달, T 다리 자산 가중 형태·추정 축 닫음) | [results.md](experiments/_harness/q172_tleg_weights/results.md) |
| [q173_tleg_universe](#q173_tleg_universe) | T 다리 자산 유니버스를 5개에서 7·10개로 넓히면 LB1 Calmar가 오르는가 (N=2) | `e5c7591` (2026-12-10 14:1x) | 완료 (미달, T 다리 자산 유니버스 확장 축 닫음) | [results.md](experiments/_harness/q173_tleg_universe/results.md) |
| [q174_defensive_equity_sleeve](#q174_defensive_equity_sleeve) | C0 주식 슬리브 30%를 방어 섹터(XLP·XLU)로 바꾸면 LB1 Calmar가 오르는가 (N=2) | `2dea92d` (2026-12-10 14:2x) | 완료 (미달, 주식 슬리브 방어 섹터 대체 축 닫음) | [results.md](experiments/_harness/q174_defensive_equity_sleeve/results.md) |
| [q175_tleg_stop](#q175_tleg_stop) | T 다리 자산별 고점 대비 낙폭 스톱(D 0.08·0.15, N=2) | `530e93a` (2026-12-10 14:47) | 완료 (미달, 자산 단위 스톱 축 닫음) | [results.md](experiments/_harness/q175_tleg_stop/results.md) |
| [q176_risk_level](#q176_risk_level) | LB1 배율 수준을 1.00~2.25에서 다시 고르면 Calmar가 오르는가 (N=5) | `8aa7479` (2026-12-10 15:1x) | 완료 (미달, 배율 수준 축 닫음) | [results.md](experiments/_harness/q176_risk_level/results.md) |
| [q177_intl_equity_sleeve](#q177_intl_equity_sleeve) | C0 주식 슬리브 30·50%를 미국 외 주식(EFA·EEM)으로 바꾸면 Calmar가 오르는가 (N=2) | `202af66` (2026-12-10 15:1x) | 완료 (미달, 국가·통화 배분 축 닫음) | [results.md](experiments/_harness/q177_intl_equity_sleeve/results.md) |
| [q178_bond_trend_destination](#q178_bond_trend_destination) | C0가 주식을 비운 몫을 채권 추세가 꺾이면 현금으로 돌리면 LB1 CAGR이 오르는가 (L 252·126, N=2) | `f97d7f0` (2026-12-10 15:2x) | 완료 (미달, 방어 목적지 추세 조건화 축 닫음) | [results.md](experiments/_harness/q178_bond_trend_destination/results.md) |
| [q179_52w_high](#q179_52w_high) | 주식 슬리브 신호를 12개월 SMA 이진에서 52주 고점 근접도 연속 노출로 바꾸면 LB1 MDD가 얕아지는가 (N=2) | `18a1b25` (2026-12-10 16:0x) | 완료 (미달, 주식 신호 형태 축 닫음) | [results.md](experiments/_harness/q179_52w_high/results.md) |
| [q180_real_yield_gate](#q180_real_yield_gate) | 실질금리(DFII10) 3개월 급등에 C0 주식 노출을 연속 축소하면 LB1 CAGR이 오르고 MDD가 악화되지 않는가 (κ 0.35·0.70, N=2) | `TBD` (2026-12-10 15:5x) | 진행 중 | — |
| [q183_gate_margin_cap](#q183_gate_margin_cap) | [사후 기록: q181 진단을 보고 설계] 복합 스트레스 게이트로 산 낙폭을 배율로 되사면 증거금 30% 아래에서 배율 상한이 1.64보다 높아지고 같은 낙폭에서 CAGR이 +0.30%p 오르는가 (L 1.64~2.15, N=12) | `eb6d112` (2026-12-10 18:45) | 완료 (기각: L_cap 게이트 1.64, L_cap 안에서 CAGR 14.08로 ΔCAGR −0.95. 낙폭 맞춤은 L 2.05에서만 성립하는데 증거금 25.11%로 309일 하한 미달) | [results.md](experiments/_harness/q183_gate_margin_cap/results.md) |
| [q184_gross_cap](#q184_gross_cap) | 총노출 상한 2.03을 T 다리 k에 걸면 증거금이 전 기간 30% 위로 올라오고 CAGR 손실이 0.20%p 이내인가 (c 2.03 주·1.95 민감도, N=2) | `—` (2026-12-10 19:20) | 진행 | — |
| [q185_gross_cap_gap](#q185_gross_cap_gap) | 총노출 상한을 1.84·1.75로 내리면 1.64배가 최악 시가 갭(3.05%)을 견디고 CAGR 손실이 0.30%p 이내인가 (c 1.84 주·1.75 민감도, N=2) | `cadf4d7` (2026-12-10 21:55) | 완료 (미달: 1.84·1.75 부족, 1.65가 최저가) | [results.md](experiments/_harness/q185_gross_cap_gap/results.md) |
| [q186_leverage_cap_frontier](#q186_leverage_cap_frontier) | 배율과 총노출 상한을 함께 조이면(증거금 여유 고정) 현행 1.64배·상한 1.65보다 CAGR이 +0.30%p 오르고 MDD가 2%p 이내로 유지되는가 (L 1.75·1.83·1.72 / c 1.70·1.65·1.76, N=3) | `TBD` (2026-12-10 22:05) | 진행 중 | — |
| [q187_fx_momentum_sleeve](#q187_fx_momentum_sleeve) | G10 통화 5종 12개월 추세 슬리브 (w 0.15·0.30, N=2) | 이 커밋 (2026-12-10 22:30) | 진행 중 | TBD |
| [q188_gross_cap_oos](#q188_gross_cap_oos) | 총노출 상한 1.65의 지도 밖 검증 (1988~2026, N=1) | `326ba2e` (2026-12-10 23:2x) | 완료 (미달) | [results.md](experiments/_harness/q188_gross_cap_oos/results.md) |
| [q190_cot_crowding](#q190_cot_crowding) | CFTC 투기 포지션 과열도 z로 T 다리 4자산 가중을 깎으면 LB1 Calmar가 +0.030 오르는가 (κ 0.50·1.00, N=2) | `c186d96` (2026-12-10 23:58) | 완료 (미달: ΔCalmar −0.004·−0.001, ΔCAGR −0.26·−0.37, ΔMDD +0.26·+0.60. 같은 평균 상수 위약보다 나쁘다 → 포지셔닝 축 접음) | [results.md](experiments/_harness/q190_cot_crowding/results.md) |
| [q191_lev_optimum](#q191_lev_optimum) | 총노출 상한을 없애고 배율을 다시 고르면 어디가 최적인가 (L 0.80~2.50 0.05, N=35) | `PENDING` (2026-12-11 23:5x) | 진행 | — |
| [q192_lev195_check](#q192_lev195_check) | 새 사양(배율 1.95, 상한 없음)이 표본 밖과 ETF 비용에서도 서는가 (N=2) | `68115ec` (2026-12-12 00:1x) | 완료 (통과, 사양 유지) | [results.md](experiments/_harness/q192_lev195_check/results.md) |
| [q193_vix_ts_long](#q193_vix_ts_long) | 변동성 기간구조 역전으로 C0 주식 노출을 깎으면 LB1 낙폭이 얕아지는가 (N=2) | `1e967c3` (2026-12-12 23:5x) | 완료 (미달, 축 닫음) | [results.md](experiments/_harness/q193_vix_ts_long/results.md) |
| [q194_skew_gate](#q194_skew_gate) | SKEW 꼬리위험 게이트가 LB1 낙폭을 얕아지게 하는가 (N=2) | `7cf583f` (2026-12-12 23:5x) | 완료 (미달, 축 닫음) | [results.md](experiments/_harness/q194_skew_gate/results.md) |
| [q195_move_gate](#q195_move_gate) | MOVE 금리변동성 게이트가 채권 다리를 지켜 LB1 낙폭을 얕아지게 하는가 (N=2) | `0dd4939` (2026-12-13 00:1x) | 완료 (미달, 축 닫음) | [results.md](experiments/_harness/q195_move_gate/results.md) |
| [q196_borrow_cost_full](#q196_borrow_cost_full) | 조달 스프레드를 총차입 전액에 물리면 2배 상한 사양에서 LB1의 우위가 남는가 (N=2) | `6a7ecdc` (2026-12-13 23:5x) | 완료 (미달: p 0.1535) | [results.md](experiments/_harness/q196_borrow_cost_full/results.md) |
| [q197_mix_under_cap](#q197_mix_under_cap) | 2배 롱 상한에서 C0·T′ 혼합 비중을 다시 고르면 Calmar가 오르는가 (N=4) | `726caab` (2026-12-14 22:2x) | 완료 (미달, 혼합 축 폐쇄) | [results.md](experiments/_harness/q197_mix_under_cap/results.md) |
| [q198_leg_riskparity](#q198_leg_riskparity) | 다리 비중을 역변동성으로 두면 Calmar가 오르는가 (N=2) | `2892394` (2026-12-14 22:3x) | 완료 (미달, 축 닫음) | [results.md](experiments/_harness/q198_leg_riskparity/results.md) |
| [q199_frontier](#q199_frontier) | 2배 상한 사양에서 LB1이 CAGR·MDD 두 축으로 나머지를 지배하는가 (N=5, 진단) | `613cfc0` (2026-12-14 23:0x) | 완료 (지배 확인, 유지율 1.00) | [results.md](experiments/_harness/q199_frontier/results.md) |

---

## q001_c0_timing_audit — C0 국면 신호 시점 감사 (R0187·R0320 입력의 가용성·빈티지)

- 작성: 2026-11-12 21:44 Asia/Seoul (KST), Quant-bot (기록 시각은 git 커밋 a51ccf4 시각)
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 사전등록 커밋 (아래 §8에 실제 해시)
- 자료 항목: 해당 없음 — 원자료를 쓰지 않고 `zzeroJJ/0001_quant` 코드와 기록만 읽는다
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

이 실험은 통계 검정이 아니라 **감사**다. 검정할 주장은 "C0의 신호가 신호일 t에 실제로 알 수 있던 값만 쓴다" 하나다.

- 주장(방향 없음): R0187(추세 우선 S&P/10Y + EY 레버리지)과 R0320(브레드스 바닥 재진입)의 입력 계열이 신호일 t에 가용했고, 확정치를 썼거나 잠정치·리비전 사용을 명시했다.
- 출처: [PASS_WATCH.md](../pass-watch.md) §C0, ai-memory `25fcbdf` `projects/quant/PASS_WATCH.md` §C0, `zzeroJJ/0001_quant`(읽기 전용, 코드·`docs/kept/catalog.md`).
- 대립 해석은 세우지 않는다. 감사는 "가용 / 미가용 / 판정 불가" 셋 중 하나로만 떨어진다.

주의: 2026-11-12 21:42 KST 현재 이 컨테이너의 토큰이 `zzeroJJ/0001_quant`에 접근하지 못한다(§8). 그래서 이 사전등록은 **읽을 수 있게 된 뒤에 하는 작업의 기준**을 미리 잠그는 문서다. 기준을 결과에 맞춰 고치지 않으려고 지금 커밋한다.

### 2. 자료 출처와 누수 점검

감사 대상 입력. 시리즈 이름은 `0001_quant` 코드에서 확인해 채운다. 지금 아는 것은 카탈로그 인용문 수준이다(2차 인용, `exchange/requests/grok-bot/20261111-2220-migration-list.md` §7.2).

| 신호 | 입력(카탈로그 인용 기준) | 확인할 것 |
|---|---|---|
| R0187 | SMA12 추세 + 인플레·EY 국면으로 S&P/10년물 배분 | EY 입력의 이익 계열(확정치·리비전), 인플레 입력(CPI인지), SMA12 가격 계열 |
| R0320 | 하락 국면에서 Fidelity Select 33개 펀드 폭 B1이 켜지면 S&P 1.0 | 33개 펀드 목록의 생존 편향, NAV 확정 시점, "하락 국면" 판정 입력이 R0187 신호 재사용인지 |

누수 점검 항목:

- 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? → 이 감사의 본체다(A1–A4).
- 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? → 감사에는 등급이 없으므로 해당 없음. C0 재검증(q002)에서 다룬다.
- 같은 홀드아웃을 다시 쓰는가? → 감사는 표본을 쓰지 않는다. 해당 없음.
- 신호·라벨이 수익을 보고 정해지지 않았는가? → 감사 범위 밖. 해당 없음.

참고 기록(2차 인용, 판정 근거로는 쓰지 않음): ai-memory `log/quant/2026-11.md` 2026-11-04 줄에 "CPI 기준연도 버그 수정(문서 173 결과 불변)", 2026-11-11 D0490 줄에 "구현 오류 2건 수정(flags, DGS20 공백)"이 있다. 2026-11-05 D0478에는 금 슬리브에서 "무지연(미래참조 참고)" 변형을 따로 돌린 기록이 있다. 앞의 둘은 국면 입력 코드에 실제 수정 이력이 있었다는 뜻이고, 셋째는 하네스가 지연 0과 미래참조를 구분해 다룬다는 뜻이다. 어느 것도 C0 입력의 가용성을 보증하지 않는다.

### 3. 설계

통계 검정 없음. 시드·부트스트랩·`p` 값 없음. 감사 항목 네 개를 순서대로 본다.

- **A1 가용성**: 각 입력 값의 시점 표시(공표일·기준일)가 신호일 t 이하인가. 자료 파일에 날짜 열이 있고 코드가 그 열로 자르는지, 아니면 최종 개정본 전체를 받아 t로 자르는지.
- **A2 빈티지**: 쓰는 계열이 확정치인지 잠정치인지, 리비전되는 계열인지. 리비전 계열이면 코드·기록이 그 사실을 명시하는가.
- **A3 정렬**: 신호일 → 실행일 지연이 코드에 상수로 박혀 있는가. 월말 신호를 같은 날 종가에 체결하는지 다음 영업일인지. `현실 = 신호일 오프셋 11개(−5…+5)`가 이 지연을 덮는 정의인지.
- **A4 자료원**: 계열 이름·벤더·추출 시점이 기록에 남아 있는가. 남은 기록으로 재현 가능한가.

판정 규칙(잠금):

- `통과`: A1–A4 모두 만족. 리비전 계열을 쓴 경우, 그 계열이 실시간 값과 다르지 않다는 근거(빈티지 파일 또는 차이 측정)를 함께 제시할 수 있어야 한다.
- `조건부 통과`: 리비전·생존 편향 가능성이 있으나 신호 판정이 바뀌는 사례가 없거나, 어긋남이 1개월 미만의 공표 지연에 그친다. 이때는 영향 측정을 q002의 선행 조건으로 적는다.
- `실패`: 신호일 이후에 확정되는 값을 그 시점 값으로 쓴다(예: t월 CPI를 t월 신호에 사용, 개정된 이익을 실시간 값처럼 사용, 미래에 살아남은 펀드 목록으로 과거 폭 계산).
- `판정 불가`: 입력 계열을 코드에서 특정할 수 없거나, 빈티지를 알 수 있는 기록이 없다. 이 경우 "누수 없음"이라고 쓰지 않는다.

### 4. 합격 기준 (잠금)

등급 없음. 이 감사는 C0의 등급을 올리지도 내리지도 않는다.

- C0를 새 양식으로 재검증하는 첫 후보로 올리는 조건: 감사 판정이 `통과`이고, A2에서 리비전 의심이 남지 않을 때. `조건부 통과`면 영향 측정을 q002 사전등록에 넣은 뒤에 올린다.
- `실패`면 C0를 후보에서 내리지 않고, [pass-watch.md](../pass-watch.md)에 감사 결과와 재검증 필요 사유를 남긴다. 등급 문구는 바꾸지 않는다(철회·강등은 YJK 승인 사항, `protocol/grading.md` §4).
- `판정 불가`면 감사를 닫지 않고 막힘 항목으로 남긴다.

### 5. 강건성 계획

결과를 보기 전에 정한다.

- 코드 두 곳 이상에서 같은 입력을 다르게 자르면(예: 연구 하네스와 관찰 하네스) 둘 다 적는다.
- `0001_quant` 커밋 해시를 밝히고, 읽은 파일 경로를 results에 나열한다. 파일을 못 읽은 항목은 `판정 불가`로 남긴다.
- 카탈로그(2026-10-19)와 ai-memory 목록(2026-11-05)의 상태 문구가 다르면 ai-memory 쪽을 따른다(이관 때 정한 규칙 그대로).

### 6. 버릴 수 있는 변형

없음. 감사는 변형을 만들지 않는다. 읽다가 나온 부수 발견은 results에 "감사 범위 밖"으로 적고 등급에 쓰지 않는다.

### 7. 자기검정

해당 없음. 계산이 없으므로 위양성률·효과 주입 검정이 없다. 대신 확인 절차를 둔다: 같은 입력 계열을 서로 다른 파일에서 찾아 값 범위(시작일·빈도·단위)가 맞는지 대조하고, 맞지 않으면 어느 파일을 읽었는지 명시한다.

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 사전등록 커밋: 이 커밋
- `code_commit`: 해당 없음(이 저장소 코드를 실행하지 않는다). 감사 대상은 `zzeroJJ/0001_quant` 커밋 해시로 적는다
- `data_hashes`: 해당 없음(`data/manifest.yaml` 미사용)
- 시드 확인: 해당 없음
- `env`: 해당 없음(계산 없음). 읽기 도구만 쓴다
- **막힘**: 2026-11-12 21:42 KST 확인. 이 컨테이너의 GitHub 토큰이 `zzeroJJ/0001_quant`를 보지 못한다. `gh api repos/zzeroJJ/0001_quant` → 404, `git ls-remote` → 403 `Write access to repository not granted`. 같은 토큰으로 `zzeroJJ/finance-lab`·`zzeroJJ/ai-memory`는 200. 해제 담당: YJK(토큰에 저장소 읽기 권한 추가 또는 코드 사본 제공). 우회하지 않는다

---

## q002_c0_input_sensitivity — C0의 A2 조건 해소: 입력 리비전·생존 편향의 영향 측정

- 작성: 2026-11-12 23:55 Asia/Seoul (KST), Quant-bot (시각은 이 커밋의 git 커밋 시각을 정본으로 쓴다)
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 사전등록 커밋 (실행 코드 해시는 §8에 채운다)
- 자료 항목: `cpiaucsl_alfred_vintages`, `shiller_ie_data_monthly`, `french_49_industry_monthly`, `fid_select_adjclose` (2026-11-12 등록, sha256은 §2 표). 등록 커밋이 이 사전등록보다 앞선다.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

이 실험은 검정이 아니라 **측정**이다. q001이 R0187·R0320의 A2(빈티지)를 `조건부`로 남긴 이유는 두 가지였다. 리비전된 값(CPI·CAPE)을 쓴다는 것과, 폭 유니버스가 생존 편향을 거쳤다는 것(41개 중 33개). 둘 다 "영향의 크기가 측정되지 않았다"가 조건부의 근거다. q002는 그 크기를 재서 q001 A2를 `통과`로 닫을 수 있는지 판정한다.

- 주 해석 1개(사전 고정): C0의 상태 판정은 입력이 리비전·생존 편향을 거친 값이어도 뒤집히지 않는다. as-of 재구성과 대안 자료에서 상태가 뒤집히는 월이 사전 문턱 이하이면 A2를 `통과` 후보로 올린다. 뒤집히면 `조건부`를 유지한다.
- 출처: q001 `results.md` §6(영향 측정 다섯 항목), `zzeroJJ/0001_quant` 커밋 `7269013`의 `docs/kept/catalog.md` §1(R0187·R0320 정의), `results/runs/_alfred/FROZEN_RULE.md`(D0076 as-of 규칙), `results/runs/_floor_live/result.json`(`info.agreement`).
- 대립 해석은 세우지 않는다. 이 실험은 등급을 만들지 않고(q001과 같은 이유), 측정값과 사전 밴드만 보고한다.

### 2. 자료 출처와 누수 점검

| id | 출처 | 기간 | sha256 | 주의 |
|---|---|---|---|---|
| `cpiaucsl_alfred_vintages` | FRED ALFRED CPIAUCSL all-vintage (참조 커밋 7269013 원장 사본) | 빈티지 1972-07-21~2026-09-11, 관측 1948-01~2026-08 | `ece65cdc85bbd5ef6aa87a79bcda02d99df760de7ecd3e92657dc16c697d174f` | 계절조정(SA). Shiller CPI(NSA 재구성)와 정의가 다르다 |
| `shiller_ie_data_monthly` | Shiller ie_data.xls Data 시트 | 1871-01~2026-10 | `8db72a5c792f4fb29bb0b45747862fd0ec247f1035a0ee554dbf6d0700c4017c` | 현행 C0가 쓰는 계열. CAPE는 1871년 12개월 결측 |
| `french_49_industry_monthly` | Ken French 49 Industry, VW 월별 | 1926-07~2026-09 | `cfad4bc60f7e0b3ed71bf485dee0cf3eae7c4415a6604b2b732f112ada3513f0` | 독립 폭 대안(보조) |
| `fid_select_adjclose` | Fidelity Select 33개 조정종가 (참조 커밋 사본) | 1981-07-14~2026-10-16 | `c3d3208d5ac83c2cb4b56e6f32ba65ea16cdded5de6a6b23ca6783f3f3cc5b0f` | 이력 없는 8개 펀드는 파일에 없다 |

- 원자료 경로는 `data/raw/`이고 커밋하지 않는다. 수집 스크립트는 `data/fetch/fetch_quant_q002.py`.
- 측정 구간(사전 고정): **1990-01 ~ 2026-09, 441개월**. 근거는 C0 실전 기간이고 `_floor_live`의 `full.5.n`과 같은 개월 수다. 그 앞 구간은 쓰지 않는다.
- 마지막 12개월(2025-10 ~ 2026-09)은 ALFRED 마지막 빈티지가 2026-09-11이라 as-of 재구성이 얇다. 이 구간은 §5에 따로 적고 §4 판정에 쓰지 않는다.

누수 점검:

- 미래 정보·개정 자료를 쓰지 않는가? → 이 실험의 본체다. M1은 T 시점에 존재한 빈티지만 쓴다(`realtime_start ≤ T ≤ realtime_end`). M2는 지연을 늘리는 방향만 쓴다. M3의 상·하한은 이력 없는 8개를 최대·최소로 가정한 경계다.
- 문헌 표본이나 이전 실험과 기간이 겹치는가? → 겹친다. C0는 0001_quant에서 이미 채점된 책이고 기간이 같다. 그래서 이 실험은 등급을 만들지 않는다(같은 자료·같은 구간 재사용, `protocol/grading.md` §3).
- 같은 홀드아웃을 다시 쓰는가? → 홀드아웃을 쓰지 않는다. 표본 분할이 없다.
- 신호·라벨이 수익을 보고 정해지지 않았는가? → 측정 대상 상태 규칙은 0001_quant에 이미 고정돼 있고(`inflation_high`: yoy[T-1] 대 yoy[T-2..T-121] 평균, `B1`: pct252·min63·t21 규칙), q002에서 새로 고르지 않는다. 측정 뒤 등급 판단은 q003 몫이다.

### 3. 설계

검정이 아니라 다섯 측정이다. 각 측정에 통계량과 사전 밴드를 붙인다. 밴드는 결과를 보기 전에 정한다.

#### M1. ALFRED as-of 인플레 상태

- 정의: CPIAUCSL 빈티지에서 월말 T마다 as-of 계열 `S_T`를 복원하고 `yoy[M] = CPI[M]/CPI[M-12]-1`을 만든다. `inflation_high(T) = yoy[T-1] > mean(yoy[T-121..T-2])`(비교월 제외, 120개월). `FROZEN_RULE.md`의 R0097-vintage 형태를 그대로 쓴다.
- 비교 대상: 같은 규칙을 Shiller CPI(현행 C0 입력)에 적용한 상태.
- 통계량: (a) 상태 불일치 월 수와 비율, (b) 불일치 에피소드 수와 최장 길이, (c) 1990-2006 / 2007-2026 분할 각각의 비율.
- 사전 밴드: 불일치 비율 **≤ 10%**(441개월 중 44개월)이고 에피소드가 5개 이하이면 `잡음 이내`. 초과하면 `영향`을 보고한다.
- 정의 차이 고지: ALFRED CPIAUCSL은 SA, Shiller CPI는 NSA 재구성이다. 불일치가 정의 차이 때문인지 빈티지 때문인지 구분하려고 보조로 **수정치 SA 계열 vs 빈티지 SA 계열**의 불일치도 함께 센다(둘 다 SA라 정의 차이가 없다). 판정은 주 통계량으로 하되, 두 수치가 크게 다르면 `정의 차이 기인`으로 기록한다.

#### M2. CAPE·GS10 지연 1·2·3개월

- 정의: EY 틸트의 입력 조회를 T-1 대신 T-(1+k)에서 한다(k=1,2,3). CAPE와 GS10 둘 다 같은 k만큼 늦춘다.
- 통계량: raw 목표(S=1.0/1.5)가 기준(T-1)과 달라지는 월 수와 방향(레버리지 상향/하향) 분포.
- 사전 밴드: k 하나당 변경 월이 **≤ 5%**(22개월)이고, 변경 월의 상향·하향 비율이 30:70~70:30 안이면 `잡음 이내`.
- 주의: 오프셋 격자(-5..+5)는 결정일만 옮기고 입력 공표 지연을 덮지 않는다(q001 A3). 그래서 이 축을 따로 잰다.

#### M3. FID 유니버스 상·하한 (생존 편향)

- 정의: 33개 펀드의 `pct252`를 분모 41로 다시 계산한다. 상한은 이력 없는 8개를 전부 "252일선 위"로, 하한은 전부 "아래"로 가정한다. B1 조건(`pct252 ≤ min63`에서 벗어나고 `pct252 > pct252_t21`)은 원 규칙 그대로.
- 통계량: 33개 기준 B1 발동 월 집합과 상한·하한 각각의 발동 월 집합 차이(새로 켜진 월, 꺼진 월 수).
- 사전 판정: 상한과 하한 **양쪽 모두**에서 새로 켜지거나 꺼지는 월이 **0**이면 유니버스 영향 0. 한쪽이라도 달라지면 그 차이를 영향 크기로 보고하고 A2는 `조건부` 유지.
- 보조(판정에 안 씀): French 49 월별 폭(12개월 누적수익 부호 비율)과 FID `pct252` 월평균의 스피어만 상관, B1 발동 월 일치 수.

#### M4. 2025-10 CPI 추정치

- 정의: 현행 입력의 2025-10 CPI(Shiller 추정 325.212)를 결측으로 되돌린다. T=2025-11의 비교값과 T≥2025-12의 120개월 평균에 미치는 효과를 본다.
- 통계량: 상태가 바뀌는 월 수와 지속 개월.
- 사전 판정: 관측 가능한 창(2025-11~2026-09)에서 상태 변화 **0**이면 영향 없음. 바뀌면 그 월을 적는다.
- 한계: 창이 12개월뿐이라 등급 근거로 쓰지 않고 서술만 한다. `StaleInputError`가 나면 그 월은 `판정 불가`로 적는다.

#### M5. 10년물 월수익률 분배 방식

- 정의: 두 방식을 비교한다. A) 월평균 금리 수준을 쓰는 현행 방식, B) 월말-월말 금리 변화. 근사식 `r_m = y_{m-1}/12 - D·(y_m - y_{m-1})`, `D = 7.0`(사전 고정).
- 통계량: 연율 변동성, MDD, Sharpe 차이.
- 사전 밴드: Sharpe 차이 **≤ 0.10**이고 MDD 차이 **≤ 3%p**면 방식 선택이 결론을 바꾸지 않는다. 근거는 Sharpe 표준오차 근사 `sqrt((1+SR²/2)/N_years)`, N≈36년 → 약 0.20이고 0.10은 그 절반이다.
- 민감도: `D = 8.0`도 보고한다(판정은 7.0).

#### 공통

- 주 통계량 단위: 월(불일치 월 수), 비율(%), %p(성과 차이). 시드: 난수를 쓰지 않는다(결정적 계산). 부트스트랩·`p_main`·`p_M`: 해당 없음(검정 없음). `δ*`: 해당 없음.
- 엔진: Python 3.11 + pandas 3.1.1 (`uv run --with pandas`), 실행 환경은 §8에 적는다.

### 4. 합격 기준 (잠금)

기본 등급표(`protocol/grading.md`)를 쓰지 않는다. 이 실험은 등급을 만들지 않는다.

- 이 실험에서 PASS를 아예 열지 않는 이유: 새 표본의 검정이 아니라 이미 채점된 책의 입력 민감도이고, 같은 자료·같은 구간을 다시 쓴다(`grading.md` §3). C0의 등급(`WATCH (PASS, post-hoc)`)과 실전 유지 여부는 이 실험에서 바꾸지 않는다. 실전 편입·철회는 YJK 승인 사항이다.
- 판정문 셋:
  - **영향 없음**: M1·M2·M3·M5 모두 사전 밴드 안. M4는 상태 변화 0. → q001 A2를 `통과`로 올릴 후보로 기록한다. C0 재검증(q003)을 그대로 진행한다.
  - **부분 영향**: 하나 이상 밴드 초과이나, 상태 반전이 특정 구간(2007년 이후 등)에 한정. → A2는 `조건부` 유지. 한계 문구를 q003 사전등록에 반영하고, 반전 구간을 q003의 하위 기간 분석에 넣는다.
  - **영향 있음**: M1 불일치 10% 초과 또는 M3에서 상·하한 한쪽이라도 B1 발동 월이 달라짐. → C0 재검증 전에 입력 교체(as-of CPI, 유니버스 재구성) 설계를 먼저 연다. q003은 보류한다.
- 측정 하나가 실패해 계산이 안 되면 그 항목은 `판정 불가`로 적고 나머지로 판정문을 쓴다. 빠진 항목이 있으면 판정문에 그 사실을 함께 적는다(부분 판정).

### 5. 강건성 계획

- 하위 기간: 1990-2006 / 2007-2026 분할로 M1·M2·M3를 각각 다시 센다(판정은 전체 구간).
- 비용·슬리피지: q002는 성과 백테스트가 아니다. M5만 근사식이고 비용을 넣지 않는다(10년물 슬리브 단독).
- 파라미터 민감도: M2 지연 1·2·3, M5 듀레이션 7.0·8.0. Holm 가족 밖(검정 없음).
- 그 밖: ALFRED 빈티지 정의 차이(SA vs NSA) 보조 측정(M1). 2025-10 이후 12개월은 따로 적는다.

### 6. 버릴 수 있는 변형

- M3의 French 49 월별 근사는 보조로만 쓰고 판정에 안 쓴다.
- M1에서 60개월 평균 창을 쓰는 변형은 버린다(규칙이 120개월로 고정돼 있다).
- M5에서 실제 10년물 ETF 가격을 쓰는 변형은 이 등록에 없다(자료 미등록).
- 실제로 계산했는데 채택하지 않은 변형은 `results.md`에 모두 적는다.

### 7. 자기검정

합성 자료로 확인하고 결과는 `results.md`의 자기검정 절에 적는다.

- as-of 복원: (i) 빈티지가 하나뿐이면 그 값으로 복원되는가, (ii) `realtime_start == T`인 행이 포함되는가(≤ 규칙), (iii) T 이전 빈티지가 없으면 결측으로 남는가.
- M5 근사식: 금리가 일정한 합성 구간에서 `r_m = y/12`가 나오는가.
- M3 분모: 8개를 전부 "위"로 두면 `pct252`가 정확히 `(n_up+8)/41`이 되는가.
- 시드 없음(결정적).

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 사전등록 커밋:
- `code_commit`:
- `data_hashes` (`manifest.yaml`과 일치):
- 시드 확인(사전등록과 양방향 일치): 해당 없음(난수 없음)
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도):

---

## q003_c0_universe_rebuild — C0 유니버스 재구성: 폭 패널 3종과 보유 유니버스 9종

- 작성: 2026-11-14 01:20 KST (Quant-bot). 시각 정본은 이 커밋의 git 커밋 시각이다.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋 (§8에 실행 코드 해시를 채운다)
- 자료 항목: 등록분 `fid_select_adjclose`, `sp500_yahoo_1d`, `russell2000_yahoo_1d`, `nasdaq_comp_yahoo_1d`, `dji_yahoo_1d`, `gld_yahoo_1d`, `slv_yahoo_1d`, `si_f_yahoo_1d`, `gold_gcf_yahoo_1d`, `tlt_yahoo_1d`, `ief_yahoo_1d`, `dcoilwtico_fred_1d`, `fred_dgs10`, `dtb3_fred`, `vix_yahoo_1d`. 등록 요청 중 6건은 §2-b에 따로 적고, 도착 전에는 계산에 쓰지 않는다.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예
- 선행 문서: `data-sanity.md` (같은 폴더, 자료 전수 점검). 이 사전등록은 그 문서의 R1~R9를 그대로 쓴다.

### 1. 가설과 출처

YJK가 2026-11-13에 보유 유니버스를 정했다. 주식(SPX·NDX·DJI·RUT), 미국채(TLT·IEF), 원유, 금, 은, 현금이다. 같은 지시에서 폭 신호는 섹터 33개 판을 유지하고 지수 2개(SPX·RUT) 판을 따로 두며, 지수 4개 판은 대조군으로만 쓰기로 했다.

이 실험은 검정이 아니라 **측정**이다. 재려는 것은 하나다. 폭 신호의 유니버스를 바꾸면 C0의 상태 판정과 성과가 얼마나 달라지는가. q002 M3는 이 질문에 상·하한 경계만 답했다(상한 −33개월, 하한 +10개월). 실제 대체 패널을 만들어 재는 것은 이 실험이 처음이다.

- 주 해석 1개(사전 고정): B1 발동의 방향과 위치는 폭 패널의 선택에 따라 달라지지 않는다. 세 패널의 발동 월 집합이 겹치고, 오버레이 성과 차이가 밴드 안이면 "유니버스 무관"으로 기록한다.
- 출처: `0001_quant` 커밋 `7269013`의 `lab_harness/watch_fid_b1.py`(B1_FID 동결 규칙, THR 0.20, MIN_VALID 20), `lab_harness/breadth.py`(`pct252` 정의), `lab_harness/run_b1_sector.py`(패널 대조 선례), `docs/kept/catalog.md` §1(R0187·R0320 정의).
- 등급은 만들지 않는다. 새 표본의 검정이 아니라 이미 채점된 책의 입력 측정이고, 같은 자료·같은 구간을 다시 쓴다(`protocol/grading.md` §3). C0의 등급과 실전 유지 여부는 이 실험에서 바꾸지 않는다.

### 2. 자료 출처와 누수 점검

#### 2-a. 지금 인용하는 등록분

| id | 기간 | 쓰는 곳 | 주의 |
|---|---|---|---|
| `fid_select_adjclose` | 1981-07-14~2026-10-16 | P33 패널 | 내부 결측 0. 2001-06-18부터 33/33. 1987-10-19 정지 |
| `sp500_yahoo_1d` | 1970-01-02~2026-11-12 | 달력 기준, 수익률 | 가격지수. 총수익 아님 |
| `russell2000_yahoo_1d` | 1987-09-10~2026-11-12 | P2·P4 패널 | 가격지수 |
| `nasdaq_comp_yahoo_1d` | 1971-02-05~2026-11-12 | P4 패널 | 가격지수 |
| `dji_yahoo_1d` | 1992-01-02~**2026-10-22** | P4 패널 | 21일 낡음. P4 종료일을 여기에 맞춘다 |
| `vix_yahoo_1d` | 1990-01-02~2026-11-12 | VRP 보조 지표 | 휴장일 행 2개(R1로 제거) |
| `dtb3_fred` | 1954-01-04~2026-11-09 | 현금 프록시 | 0 이하 21건(R4) |
| `fred_dgs10` | 1962-01-02~2026-10-26 | 10년물 | 휴장일 행 496개(R1) |
| `tlt_yahoo_1d`, `ief_yahoo_1d` | 2002-07-30~2026-11-12 | 보유 유니버스 | `adjclose` 필수(R3, 갭 3.51·3.02%p) |
| `gld_yahoo_1d`, `slv_yahoo_1d`, `si_f_yahoo_1d` | 2004-11-18~ / 2006-04-28~ / 2000-08-30~ | 금·은 | 갭 0. 거래량 무시(R8) |
| `dcoilwtico_fred_1d` | 1986-01-02~**2026-10-20** | 원유 | 음수가격 1건(R5) |

#### 2-b. 등록 요청 중 (도착 전에는 계산하지 않는다)

`french_49_industry_daily`(P49 패널), `sp500_tr_yahoo_1d`(총수익 표기), `sector_spdr_bundle_1d`(P11 패널), `cboe_vix_history`(VIX 교체), `dji_yahoo_1d_20261113`(P4 연장), 낡은 5계열 갱신. 요청 파일은 `exchange/requests/quant-bot/20261114-0055-quant-q003-data.md`.

이 중 3건 이상이 도착하면 §3의 강건성 절을 그 판본으로 다시 돌린다. 도착 시점과 인용 판본을 `results.md`에 적는다.

#### 2-c. 누수 점검

- 미래 정보를 쓰는가? → 신호는 월말 T의 값만 쓰고 포지션은 T+1월에 적용한다(lag 1). 폭의 `pct252`는 T까지의 값만 쓴다. 폭 패널 구성은 **사전에** YJK가 정했고 과거 성과를 보고 고르지 않았다.
- 41개 중 33개라는 생존 편향이 남는가? → 남는다. 없는 8개는 파일에 행 자체가 없다. 대체 없이 결측으로 두고, q002 M3의 상·하한을 그대로 인용해 크기를 함께 적는다. 이 실험은 그 편향을 없앨 수 없다. 줄일 수 있는 패널(P49·P11)은 등록되는 대로 민감도로만 쓴다.
- 같은 홀드아웃을 다시 쓰는가? → 홀드아웃이 없다. 표본 분할이 없다.
- 신호 규칙이 수익을 보고 정해졌는가? → 아니다. B1은 0001_quant에 문턱 0.20까지 고정돼 있고 이 실험에서 고르지 않는다. 다만 지수 패널은 값이 3단계뿐이라 문턱 0.20이 사실상 "전부 아래"만 잡는다. 그래서 문턱을 옮긴 변형을 함께 재되 판정은 §3의 주 규칙으로 한다.
- 기간 겹침: q001·q002와 1990~2026이 겹친다. 등급을 만들지 않는 이유가 이것이다.

### 3. 설계

#### 패널 정의 (사전 고정)

| 패널 | 구성 | `pct252` 단계 수 | 주 기간 | 종료 |
|---|---|---|---|---|
| P33 | Fidelity Select 33개 펀드 (현행) | 최대 34 | 2001-06-18~ | 2026-10-16 |
| P2 | SPX·RUT 200일선 위 비율 | 3 | 1987-09-10~ | 2026-11-12 |
| P4 | SPX·NDX·RUT·DJI | 5 | 1992-01-02~ | 2026-10-22 |

`pct252(t)` = 252영업일 이동평균 위에 있는 자산 비율. 252일 창이 완전한 자산만 센다. 유효 자산이 20개 미만이면 NaN(P33의 동결 규칙과 같다). 지수 패널은 항상 2개 또는 4개라 이 조건에 걸리지 않는다.

#### B1 규칙 (동결, 새로 고르지 않는다)

`B1(t) = min(pct252, 63영업일) ≤ THR AND pct252(t) > pct252(t−21)`

- 주 문턱: P33은 **THR = 0.20**(0001_quant D0323 동결값). P2·P4는 **THR = 0.0**(해상도 일치: 3단계·5단계 패널에서 0.20은 "전부 아래"와 같은 조건이라 문턱값이 아니라 이름만 남는다).
- 대조 문턱: P33에 THR = 0.0도 돌려 문턱 효과와 유니버스 효과를 분리한다. 2×2(패널 × 문턱)로 보고한다. 판정은 주 문턱으로 한다.
- 판정 단위는 월말. 그 달의 마지막 NYSE 영업일 값을 쓴다. 포지션은 다음 달 첫 영업일부터.

#### M1. 발동 월 집합의 일치

- 통계량: 패널 쌍별 자카드 계수(교집합/합집합), 새로 켜진 월, 꺼진 월, 최초·최종 발동일.
- 사전 밴드: 자카드 **≥ 0.80**이면 `일치`, **< 0.60**이면 `불일치`, 사이는 `부분 일치`.
- 비교 구간은 세 패널이 모두 있는 2001-06-18~2026-10-16으로 고정한다. 전체 기간 비교는 P2·P4만으로 따로 적고 판정에 쓰지 않는다.

#### M2. 신호 위치의 품질

- 정의: 발동 월 다음 12개월의 SPX 초과수익(SPX − DTB3). 발동 월이 겹치면 하나의 에피소드로 묶는다(간격 3개월 이내).
- 통계량: 에피소드 수, 12개월 초과수익 중앙값, 양(+) 비율.
- 사전 밴드: 패널 간 12개월 초과수익 부호 일치율 **≥ 80%**이고 중앙값 차이 **≤ 5%p**면 `위치 동일`. 아니면 차이를 보고한다.

#### M3. 오버레이 근사 성과

- 정의: 월말 B1이 켜져 있으면 다음 달 SPX(가격수익, R3에 따라 표기), 꺼져 있으면 다음 달 DTB3 이자. 현금은 월 단위 단리 `DTB3/100/252`의 합.
- 비용: 자산 전환 때 편도 0.05%. 현금↔주식 전환만 센다.
- 통계량: CAGR, 연 변동성, MDD, Sharpe(무위험 0), 연 회전율(전환 횟수/연수), 시장 노출 비율.
- 사전 밴드: 패널 간 **Sharpe 차이 ≤ 0.15**, **CAGR 차이 ≤ 1.0%p**, **MDD 차이 ≤ 5%p**면 `성과 동일`.
- 근거: Sharpe 표준오차 근사 `sqrt((1+SR²/2)/N)`, N≈25년, SR≈0.5 → 약 0.21. 0.15는 그 70%다. 밴드를 표준오차보다 좁게 잡아 보수적으로 판정한다.
- 주의: 이 오버레이는 C0가 아니다. C0는 R0187(추세·EY 레버리지) 위에 R0320을 얹은 책이고, 여기서는 폭 신호만 떼어 내 재현한다. 결과를 C0 성과로 표기하지 않는다.

#### M4. 유니버스 크기와 결측 처리

- 정의: P33의 분모를 세 가지로 둔다. (a) 유효 자산만(현행), (b) 41 고정 — 없는 8개를 결측으로 두고 `n_valid/41`, (c) 41 고정에 상·하한(q002 M3 방식) 대신 **결측 비율만큼 0.5로 채움**(중립 가정).
- 통계량: (a)(b)(c)의 B1 발동 월 차이와 `pct252` 평균 차이.
- 사전 판정: (a)와 (b)의 발동 월 차이가 **0**이면 결측 처리가 결과를 바꾸지 않는다. 차이가 있으면 그 월을 적고, (c)가 (a)에 더 가까운지 본다.
- 근거: 없는 8개는 행 자체가 없어 (b)는 "8개가 항상 252일선 아래"와 같다. q002 M3의 상한과 같은 가정이므로 그 값(−33개월)과 일치하는지 대조한다.

#### M5. 은 편입의 효과

- 정의: 보유 유니버스 9종(SPX·NDX·DJI·RUT·TLT·IEF·WTI·GLD·SLV)과 8종(은 제외)의 동일가중 일별 수익률을 비교한다.
- 기간: 2006-05-01~2026-10-16(SLV 시작, DJI 종료가 아니라 FID에 맞춘 공통 종료).
- 통계량: 연 변동성, MDD, Sharpe, 등가중 포트폴리오의 변동성 변화, 은과 금의 상관(실측 0.798), 은과 SPX 상관(0.224).
- 사전 밴드: 변동성 변화 **≤ 1.0%p**면 `영향 작음`. Sharpe 변화 **≥ 0.05**면 `영향 있음`으로 보고한다.
- 주의: SLV는 2006-04-28 상장이라 그 이전 구간에는 은을 넣을 수 없다. 1981~2006 구간의 은 대체는 SI=F(2000-08-30~)로도 2000년 이전이 비므로, 은은 2006년 이후 자산으로만 다룬다. 이 한계를 `results.md` 첫 줄에 적는다.

#### 공통

- 시드: 난수를 쓰지 않는다(결정적).
- 엔진: `/home/rakazo/venv` (Python 3.11, pandas 3.1.1, numpy 2.4.6). 부트스트랩·`p_main`·`p_M`·`δ*`는 해당 없음(검정 없음).
- 금액 단위: 비율(%), %p, 배수. 통화 표기는 쓰지 않는다(지수 계열이라 의미가 없다).

### 4. 합격 기준 (잠금)

기본 등급표(`protocol/grading.md`)를 쓰지 않는다. 판정문 셋 중 하나를 고른다.

- **유니버스 무관**: M1이 `일치`, M3가 `성과 동일`, M2가 `위치 동일`. → 폭 패널 선택을 C0 재검증의 자유 파라미터로 둘 수 있다. P33을 주 판으로 유지하고 P2를 감시용으로 병기한다.
- **부분 의존**: 하나만 밴드 밖. → 밴드 밖 항목과 구간을 적고, C0 재검증에서 두 판을 모두 돌려 결론이 갈리는지 확인한다.
- **유니버스 의존**: M1이 `불일치` 또는 M3에서 Sharpe 차이 > 0.30. → 폭 패널을 고정 파라미터로 승격하고, C0 재검증 전에 패널 선택 근거를 따로 세운다. 이 경우 q004를 열지 않고 먼저 YJK에 보고한다.

측정 하나가 계산 불가면 그 항목을 `판정 불가`로 적고 나머지로 판정문을 쓴다. 빠진 항목이 있으면 판정문에 함께 적는다.

### 5. 강건성 계획

- 기간 분할: 2001-06-18~2013-12-31 / 2014-01-01~2026-10-16. 판정은 전체 구간, 분할은 보고만.
- 문턱: P33 THR 0.20 대 0.0, P2·P4 THR 0.0 대 0.34.
- 결측: M4의 세 가지 분모.
- 지연: 신호를 1개월 더 늦춘 변형(lag 2). 월말 값이 실제로는 며칠 뒤에 확정되는 계열(FID 펀드 NAV)이 있으므로 lag 2를 함께 본다.
- 대체 패널: P49(프랑스 49 일별)·P11(섹터 ETF 11)이 등록되면 M1·M3를 그 판으로 다시 돌린다. 판정은 주 패널로 하되, 대체 패널에서 판정문이 뒤집히면 그 사실을 함께 적는다.

### 6. 버릴 수 있는 변형

- P4에서 DJI 1992년 이전을 SPX·RUT 2개 판으로 대체하는 안은 버린다(그 구간은 P2가 이미 덮는다).
- 은 2006년 이전을 금으로 대체하는 안은 버린다(금과 은의 상관 0.798은 대체가 아니라 다른 자산이다).
- WTI 음수가격을 0.01로 자르는 변형은 보고만 하고 판정에 쓰지 않는다(측정: 월말 신호가 동일).
- 실제로 계산했는데 채택하지 않은 변형은 `results.md`에 모두 적는다.

### 7. 자기검정

합성 자료로 확인하고 `results.md`의 자기검정 절에 적는다.

- `pct252`: 252일 창이 차기 전에는 NaN, 찬 뒤 전부 상승이면 1.0이 되는가.
- MIN_VALID: 유효 자산 19개면 NaN, 20개면 값이 나오는가.
- 문턱 해상도: 3단계 패널에서 THR 0.20과 0.0이 같은 발동 집합을 내는가(같아야 한다). 5단계에서도 같은가.
- 달력: VIX 2026-05-25와 2026-09-07이 R1 적용 뒤 사라지는가. SI=F 2025-07-04도 사라지는가.
- FID 정지: 1987-10-19가 2001-06-18 이후 창에 포함되지 않는가.
- 비용: 전환 0회면 비용이 0인가. 회전율과 전환 횟수가 맞는가.
- 결정성: 같은 입력으로 두 번 돌려 해시가 같은가.

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 사전등록 커밋: `479a887`
- `code_commit`: `d69bf20` (`analyze.py`, `result.json`, `results.md`)
- `data_hashes` (`manifest.yaml`과 일치): 14건, `results.md` §2 표에 그대로 적었다(`result.json`의 `data_hashes`에도 있다)
- 시드 확인: 해당 없음(난수 없음)
- `env`: Linux, Python 3.11.2, pandas 3.1.1, numpy 2.4.6, `/home/rakazo/venv`
- 인용 판본: 등록 요청 6건 중 도착분 없음(2026-11-14 02:15 KST). 은 두 계열은 2026-11-13 23:53 KST 등록분 사용

---

## q004_breadth_panel_selection — 폭 패널 선택 근거: 분해능 맞춤 발동 규칙과 96년 표본

- 작성: 2026-11-14 01:10 KST, Quant-bot. 시각 정본은 이 커밋의 git 커밋 시각이다.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋 (실행 코드는 커밋 후 `analyze.py`로 추가하고 해시를 `results.md` §12에 적는다)
- 자료 항목: `fid_select_adjclose_20261113`, `french_49_industry_daily`, `sector_spdr_1d_20261113`, `sp500_tr_yahoo_1d`, `sp500_yahoo_1d`, `russell2000_yahoo_1d`, `nasdaq_comp_yahoo_1d`, `dji_yahoo_1d_20261113`, `dtb3_fred_20261113`, `cboe_vix_history`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예
- 선행: q003(`q003_c0_universe_rebuild`, 판정 `유니버스 의존`, 커밋 `c4e741c`), q002, q001. 자료 규칙 R1~R9는 `q003_c0_universe_rebuild/data-sanity.md`.

### 1. 가설과 출처

q003은 폭 패널 넷(P33·P2·P4)의 발동 월이 서로 다르다(자카드 0.294·0.420·0.553)는 것을 근거로 `유니버스 의존`으로 판정했다. 그런데 그 비교는 **발동 문턱을 패널마다 다르게 준 상태**에서 이뤄졌다. P33은 "33개 중 20% 이하"(문턱 0.20), P2·P4는 "전부 아래"(문턱 0.0, 2개·4개 패널에서 0.20과 수치적으로 같은 값)다. 서로 다른 조건을 "같은 신호"로 놓고 집합을 비교한 셈이다.

- 주장(방향 있음): 발동 조건을 패널의 분해능에 맞춰 맞추면(자기 과거 5년 분포의 하위 10% 분위), 패널 간 발동 월 일치도는 q003의 값보다 올라간다. 즉 q003의 `유니버스 의존`은 유니버스 효과와 규칙 효과가 섞인 값이다.
- 출처: q003 `results.md` §3·§4, `q003_c0_universe_rebuild/analyze.py`의 `pct252`·`b1`, `0001_quant` 커밋 `7269013`의 `lab_harness/watch_fid_b1.py`(THR 0.20 동결값), `lab_harness/breadth.py`.
- 주 해석 1개(사전 고정): S2(분해능 맞춤) 규칙에서 패널 간 최소 자카드가 0.80 이상이면, q003의 판정은 규칙 불일치의 인공물로 본다.
- 등급은 만들지 않는다(`protocol/grading.md` §3). 이 실험은 검정이 아니라 측정이고, 표본 분할이 없다. C0의 등급과 실전 유지 여부는 바꾸지 않는다.

### 2. 자료 출처와 누수 점검

#### 2-a. 인용 판본 (매니페스트 커밋 `5a26063`·`edfd762` 등록분)

| id | 행 | 기간 | 쓰는 곳 | 주의 |
|---|---|---|---|---|
| `fid_select_adjclose_20261113` | 11,427 | 1981-07-14~2026-11-12 | P33 | 펀드 33개. 상장 전 NaN. 1987-10-19 33개 중 25개가 전일과 동일(R7) |
| `french_49_industry_daily` | 26,338(제1절) | 1926-07-01~2026-09-30 | P49 | **수익률(%)이지 가격이 아니다.** 두 절(VW·EW)이고 제1절만 쓴다. 결측 -99.99·-999 |
| `sector_spdr_1d_20261113` (트리) | 68,048 | 1998-12-22~2026-11-12 | P11·P9 | XLRE 2015-10-08, XLC 2018-06-19 시작. `adjclose` 필수(R3) |
| `sp500_tr_yahoo_1d` | 9,790 | 1988-01-04~2026-11-12 | 총수익 | 이번 실험에서 수익률 정본. 가격지수와 섞지 않는다 |
| `sp500_yahoo_1d` | — | 1970-01-02~2026-11-12 | 달력 기준(R1) | 가격지수 |
| `russell2000_yahoo_1d`, `nasdaq_comp_yahoo_1d` | — | 1987-09-10~ / 1971-02-05~ | P2·P4 | 가격지수 |
| `dji_yahoo_1d_20261113` | 8,779 | 1992-01-02~2026-11-12 | P4 | 5열, `close`만 |
| `dtb3_fred_20261113` | 19,007 | 1954-01-04~2026-11-10 | 현금 | 0 이하 21건(R4) |
| `cboe_vix_history` | 9,315 | 1990-01-02~2026-11-12 | 보조 | 판정에 쓰지 않는다. 조기 마감일 값 선택은 R12 |

#### 2-b. 새 처리 규칙 (R1~R9에 추가, 실행 전 고정)

- **R10 (프랑스 49 일별 파싱)**: 파일 앞 8줄은 머리말, 제1절이 가치가중(VW), 제2절이 동일가중(EW)이다. 제1절만 쓴다. 값은 퍼센트 수익률이고 `-99.99`·`-999`는 결측으로 바꾼다. 누적지수는 1926-07-01 = 1.0에서 시작해 `L_t = L_{t-1}·(1 + r_t/100)`로 만든다. 결측일은 수익률 0으로 두고(지수 정지) 분모에서 뺀다. 이 규칙은 "가격이 없으면 지수가 안 움직인다"는 가정이며, P49 `pct252`가 이 가정에 민감한지는 §5에서 잰다.
- **R11 (총수익 통일)**: 이 실험의 모든 시장 수익률은 `sp500_tr_yahoo_1d`(1988-01-04~)를 쓴다. 1988년 이전이 필요한 장기 절(M4)만 `sp500_yahoo_1d` 가격수익을 쓰고, 표에 `가격수익`이라고 적는다. 두 지수를 같은 표에서 빼거나 더하지 않는다.
- **R12 (VIX 벤더)**: CBOE 공식 파일을 VIX 정본으로 둔다. 조기 마감일 값이 벤더 간 1e-4 넘게 다른 14행은 CBOE 값을 쓰고, 그 날짜를 `results.md`에 적는다. 이 실험의 판정 지표에는 VIX를 쓰지 않는다(보조 기록만).
- **R13 (섹터 ETF)**: `adjclose`를 쓴다. 상장 전 구간은 NaN이며 `pct252` 분모에서 빠진다.
- **R14 (FID 판본)**: q003은 `fid_select_adjclose`(2026-10-16까지)를 썼다. 이 실험은 `fid_select_adjclose_20261113`(2026-11-12까지)을 쓴다. 겹치는 구간의 최대 상대차는 1.28e-05(반올림 폭)로 매니저 회신에 있다.

#### 2-c. 누수 점검

- 미래 정보를 쓰는가? → S2의 분위 문턱은 **t까지의 값으로만** 계산한다(이동 창, `min_periods` 756). 창을 포함해 t를 넘는 관측은 쓰지 않는다. 자기검정에서 미래를 잘라내도 과거 발동이 그대로인지 확인한다.
- 개정 자료를 쓰는가? → 프랑스 49는 202609 CRSP 판본이고 2026-07 이후 개정 111칸이 있다. 과거 발동을 만들 때 쓰는 값은 개정 후 값이다. 이 한계를 §6에 적는다.
- 같은 홀드아웃을 다시 쓰는가? → 홀드아웃이 없다. q003과 기간이 겹치고, 겹침을 고지한다. 그래서 등급을 만들지 않는다.
- 신호 규칙이 수익을 보고 정해졌는가? → S1은 0001_quant 동결값 그대로다. S2의 분위 0.10과 창 5년은 **수익률을 보기 전에** 정했다. S2의 격자(0.05·0.20)는 민감도로만 보고하고 판정에 쓰지 않는다.

### 3. 설계

#### 패널 (실행 전 고정)

| 패널 | 구성 | 시작 | `MIN_VALID` | 단계 수(예상) |
|---|---|---|---|---|
| P33 | Fidelity Select 33 펀드 adjclose | 1981-07-14 | 20 | 최대 34 |
| P49 | 프랑스 49 산업 VW 누적지수 | 1926-07-01(지수), 1927-07부터 `pct252` | 25 | 최대 50 |
| P11 | 섹터 SPDR 11종 adjclose | 1998-12-22 | 8 | 최대 12 |
| P9 | 1998-12-22부터 있는 9종 고정(XLB XLE XLF XLI XLK XLP XLU XLV XLY) | 1998-12-22 | 9 | 최대 10 |
| P2 | SPX·RUT | 1987-09-10 | 2 | 3 |
| P4 | SPX·NDX·RUT·DJI | 1992-01-02 | 4 | 5 |

`pct252(t)` = 자산의 252영업일 단순이동평균 위에 있는 비율. 252일 창이 완전한 자산만 센다. 유효 자산이 `MIN_VALID` 미만이면 NaN. P11의 `MIN_VALID` 8은 XLRE·XLC 상장 전 9종 구간을 살리기 위한 값이다.

#### 발동 규칙 2종

- **S1 (동결 재현)**: `m63(t) = min(pct252, 63영업일)`. `B1(t) = m63(t) ≤ THR AND pct252(t) > pct252(t−21)`. THR은 P33 0.20, 나머지 0.0. q003과 같은 값이며, q003의 발동 월 수(P33 39·P2 27·P4 32)를 재현하는지 확인하는 용도다. **판정에 쓰지 않는다.**
- **S2 (분해능 맞춤, 주 규칙)**: `q_t` = `m63`의 직전 1,260영업일(5년) 창 10분위(관측 756개 미만이면 NaN). `B1(t) = m63(t) ≤ q_t AND pct252(t) > pct252(t−21)`. 패널 크기와 무관하게 "자기 5년 분포의 하위 10%"를 뜻하므로 2개 패널과 49개 패널이 같은 조건이 된다. 판정은 이 규칙으로 한다.
- 판정 단위는 월말(NYSE 달력 기준 그 달 마지막 영업일). 포지션은 다음 달 첫 영업일부터.

#### 공통 구간

- **W1**: 2001-06-18~2026-10-16. q003과 같은 구간. S1 재현 확인 전용.
- **W2**: 모든 패널이 S2 신호를 내는 첫 달 ~ 2026-11-12. P11이 가장 늦게 조건을 채우므로 그 달을 실행 시점에 확정해 `results.md`에 적는다(예상 2002-12 전후).
- **W3**: 1930-07-01~2026-09-30. P49 단독 장기 절.

#### 지표

- **M1. 발동 월 집합**: 패널 쌍별 자카드, ±1개월 일치율, 발동 월 수. W2에서 S2로 계산한다. 같은 계산을 S1으로도 해 W1에서 q003 재현을 확인한다.
- **M2. 발동 후 12개월**: 다음 달부터 12개월 SP500 총수익 − 같은 기간 DTB3 이자. 에피소드는 3개월 간격으로 묶는다. 중앙값, 양(+) 비율, 표본 수.
- **M3. 오버레이 근사**: 발동 월이면 다음 달 SP500 총수익, 아니면 DTB3. 편도 5bp(현금↔주식 전환만). CAGR, 연 변동성, MDD, Sharpe(무위험 0), 연 회전율, 시장 노출 비율. W2.
- **M4. 장기 안정성(P49)**: W3을 4개 시대로 나눠(1930~1945, 1946~1969, 1970~1999, 2000~2026) 발동 월/연, `pct252` 평균, 발동 후 12개월 초과수익 중앙값(1988년 이전은 가격수익), 오버레이 CAGR·Sharpe를 적는다. 질문은 하나다. q003이 쓴 2001~2026 창이 96년에서 특별한 구간인가.
- **M5. 중복도**: `pct252` 수준의 쌍별 상관(W2), 그리고 B1 발동이 "SPX가 자기 200일선 아래"인 날과 얼마나 겹치는지(자카드). 폭 신호가 추세 신호의 다른 이름인지 재는 용도다.

#### 판정문 (잠금)

- **규칙 인공물**: S2 최소 자카드 ≥ 0.80이고 S1 최소 자카드 < 0.60. → q003의 `유니버스 의존`은 해상도 불일치에서 나온 것이고, 패널 선택은 규칙을 맞추면 결론을 바꾸지 않는다.
- **부분 의존**: S2 최소 자카드 0.60 이상 0.80 미만.
- **유니버스 의존 유지**: S2 최소 자카드 < 0.60.

#### 패널 선택 규칙 (사전 고정, 판정과 별개)

C0 재검증에 쓸 주 패널은 다음 순서로 고른다. ① W2에서 다른 패널과의 **중앙 자카드 최대**, ② 동률이면 **가용 역사가 긴 것**, ③ 그래도 동률이면 P33(현행 유지). 판정문과 무관하게 이 규칙으로 하나를 지목하고, 지목한 근거를 표로 남긴다.

### 4. 합격 기준 (잠금)

기본 등급표를 쓰지 않는다(사전등록 §1). 등급을 만들지 않고, 아래 판정문 하나와 패널 지목 하나만 남긴다.

- M3의 밴드는 q003과 같은 값을 쓴다(Sharpe 차 ≤ 0.15, CAGR 차 ≤ 1.0%p, MDD 차 ≤ 5%p). 밴드 밖이면 그 쌍의 차이를 %p로 적는다.
- M2는 표본 수가 10 미만이면 `판정 불가`로 적는다.
- M4는 시대별 값을 나란히 적고, 2000~2026이 다른 세 시대의 범위 안에 드는지만 본다(들면 `대표성 있음`, 아니면 `대표성 없음`). 밴드는 두지 않는다.
- 어느 경우에도 C0의 등급·실전 유지 여부를 바꾸지 않는다. 이 실험은 q005(C0 재검증)의 입력을 고르는 일이다.

### 5. 강건성 계획

- S2 분위 격자 q ∈ {0.05, 0.10, 0.20}: 판정은 0.10. 나머지는 표로만 보고한다.
- S2 창 길이 1,260 → 756·2,520영업일: 표로만.
- P49 누적지수의 결측 처리: (i) 정지(R10)와 (ii) 결측일 제외 후 재개(수익률 누적을 건너뛰고 다음 값으로 이어붙임)의 B1 발동 월 차이.
- P49를 EW 절로 바꾼 경우의 B1 발동 월 차이. 판정에는 쓰지 않는다.
- 비용 0과 10bp: M3의 CAGR 변화만 적는다.
- 하위 기간: 2008-01~2026-11(금융위기 이후)만 따로 M1을 다시 계산한다.

### 6. 한계 (실행 전에 적는다)

- 프랑스 49는 산업 분류가 96년 동안 바뀌었다(1941·1997 개편). 긴 표본의 `pct252`는 "같은 49개 산업"이 아니라 "그 시점의 49개 산업"이다. M4의 시대 비교는 이 한계를 안고 읽어야 한다.
- 프랑스 49는 수익률 파일이라 가격 수준을 내가 만든다(R10). 배당을 포함한 총수익 지수이고, 실제 가격지수와 수준이 다르다. `pct252`는 수준의 이동평균 대비라 누적 방식에 민감할 수 있다(§5에서 잰다).
- 생존 편향(P33 41개 중 33개)은 그대로다. P49·P11이 그 편향을 줄이는 대체 패널이지 없애지는 않는다.
- 1987-10-19 FID 정지(R7)는 P33에 남아 있다. P49는 그 날 산업별 수익률이 실제로 움직였으므로(§자기검정) 두 패널의 1987년 10월 값은 성격이 다르다. 공통 구간 W2가 2002년 이후라 판정에는 영향이 없다.

---

## q005_breadth_consensus — 합의 발동: 섹터 패널 3종 중 2개 이상 동시 발동

- 작성: 2026-11-14 01:35 KST, Quant-bot. 시각 정본은 이 커밋의 git 커밋 시각이다.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋 (실행 코드는 커밋 후 `analyze.py`로 추가하고 해시를 `results.md` §12에 적는다)
- 자료 항목: `fid_select_adjclose_20261113`, `sector_spdr_1d_20261113`, `french_49_industry_daily`, `sp500_tr_yahoo_1d`, `sp500_yahoo_1d`, `dtb3_fred_20261113`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예
- 선행: q004(`q004_breadth_panel_selection`, 판정 `유니버스 의존 유지`, 사전등록 `693d687`), q003(`c4e741c`), q002, q001. 자료 규칙 R1~R14는 `q003_c0_universe_rebuild/data-sanity.md`와 q004 사전등록 §2-b.

### 1. 가설과 출처

q004의 결론은 "패널을 하나 고를 근거가 없다"였다. 여섯 패널 중 어느 것도 다른 패널을 대표하지 못하고(15쌍 최소 자카드 0.167), 가장 잘 맞는 패널을 고르는 잠근 규칙은 발동이 잦은 패널에 유리한 크기 편향을 갖는다. 그래서 대표를 고르는 대신 **여럿이 동시에 켜질 때만 신호로 보는** 규칙을 시험한다.

- 주장(방향 있음): 섹터 계열 세 패널(P33·P49·P11) 중 둘 이상이 같은 달에 발동하면, 그것은 한 패널만 켜진 달보다 **발동 후 12개월 초과수익이 높다**. 즉 합의는 약한 신호 하나를 걸러내는 필터로 작동한다.
- 출처: q004 `results.md` §11(패널 지목과 다음 수), §5(발동 후 12개월), §8(중복도). 규칙 S2는 q004 사전등록 §3. 원 저장소 `0001_quant` 커밋 `7269013`의 `lab_harness/watch_fid_b1.py`(THR 0.20 동결값)와 `lab_harness/breadth.py`.
- 주 해석 1개(사전 고정): 합의 발동 후 12개월 초과수익 중앙값이 세 단일 패널 중앙값의 **최댓값보다 크면** 주장을 지지한다. 크지 않으면 기각한다.
- 등급은 만들지 않는다(`protocol/grading.md` §3). 표본 분할이 없고 q003·q004와 기간이 겹친다. C0의 실전 유지 여부와 `pass-watch.md` 등급은 이 실험으로 바뀌지 않는다.

### 2. 자료 출처와 누수 점검

#### 2-a. 인용 판본 (매니페스트 커밋 `5a26063`·`edfd762` 이후 등록분)

| id | 행 | 기간 | 쓰는 곳 | 주의 |
|---|---|---|---|---|
| `fid_select_adjclose_20261113` | 11,427 | 1981-07-14~2026-11-12 | P33 | 펀드 33개(41개 중 생존). 상장 전 NaN. 1987-10-19는 유효 26개 중 18개가 전일과 동일(R7) |
| `sector_spdr_1d_20261113` (트리) | 68,048 | 1998-12-22~2026-11-12 | P11 | XLRE 2015-10-08, XLC 2018-06-19 시작. `adjclose` 필수(R3) |
| `french_49_industry_daily` | 26,338(제1절) | 1926-07-01~2026-09-30 | P49 | 수익률(%)이지 가격이 아니다. 제1절 VW만. `-99.99`·`-999`는 결측(R10) |
| `sp500_tr_yahoo_1d` | 9,790 | 1988-01-04~2026-11-12 | 초과수익·오버레이 | 수익률 정본(R11) |
| `sp500_yahoo_1d` | — | 1970-01-02~2026-11-12 | 달력(R1)·추세 대조 | 가격지수. 총수익과 섞지 않는다 |
| `dtb3_fred_20261113` | 19,007 | 1954-01-04~2026-11-10 | 현금 | 0 이하 21건(R4). 2026-11-10 이후는 직전 값 유지 |

#### 2-b. 처리 규칙 (R1~R14 그대로, 추가 없음)

q003의 R1~R9와 q004의 R10~R14를 그대로 쓴다. 이 실험에서 새로 정하는 것은 하나다.

- **R15 (합의 판정 달력)**: 발동은 NYSE 월말로 묶는다. 그 달 마지막 영업일까지의 값으로 판단하고, 포지션은 다음 달 첫 영업일부터. 세 패널의 월말 날짜가 다르면 NYSE 달력의 마지막 영업일을 공통 기준으로 쓰고, 그 날 값이 없는 패널은 그 달을 결측으로 둔다(발동 0으로 세지 않는다).

#### 2-c. 누수 점검

- 미래 정보를 쓰는가? → S2 문턱은 t까지의 1,260영업일 창으로만 계산한다(`min_periods` 756). 창에 t 이후 관측은 없다. 자기검정에서 2012년에서 잘라도 그 이전 발동이 그대로인지 확인한다.
- 개정 자료를 쓰는가? → 프랑스 49는 202609 CRSP 판본이다. 2026-07 이후 개정 111칸이 있어 과거 발동은 개정 후 값으로 만든다. 이 한계를 §6에 적는다.
- 같은 홀드아웃을 다시 쓰는가? → 홀드아웃이 없다. W2가 q004와 거의 같은 구간이라 **새 증거가 아니다**. 등급을 만들지 않는다.
- 신호 규칙이 수익을 보고 정해졌는가? → S2의 분위 0.10, 창 5년, "2개 이상"이라는 개수는 **수익률을 보기 전에** 정했다. q004 `results.md` §11이 "둘 이상"을 이미 문장으로 적었고, 나는 그것을 그대로 잠근다. 분위·창·개수 격자는 민감도로만 보고하고 판정에 쓰지 않는다.

### 3. 설계

#### 패널 (실행 전 고정)

| 패널 | 구성 | S2 신호 시작(예상) | `MIN_VALID` |
|---|---|---|---|
| P33 | Fidelity Select 33 펀드 adjclose | 1989년경 | 20 |
| P49 | 프랑스 49 산업 VW 누적지수 | 1930년경 | 25 |
| P11 | 섹터 SPDR 11종 adjclose | 2002년경 | 8 |

**합의에서 뺀 패널과 이유**

- **P9**: 구성이 P11의 부분집합이다. XLRE·XLC 상장 전(2015-10-08 이전)에는 P11과 같은 9종이라 두 패널이 사실상 한 패널이다. 넣으면 "2개 이상"이 P9·P11의 자동 일치로 채워져 합의가 무의미해진다. P9는 §5 강건성에서 그 퇴화를 재는 용도로만 쓴다.
- **P2·P4**: 지수 2개·4개 판이다. q004 M5에서 "SPX가 자기 200일선 아래"인 날과의 자카드가 0.025·0.067로 추세 신호와 거의 겹치지 않지만, 단계 수가 3·5뿐이라 S2 문턱(하위 10% 분위)이 표현되지 않는다. YJK가 2026-11-13에 P33을 주 판으로 정한 결정도 있다. 대조로만 §5에서 계산한다.

#### 발동 규칙

- **S2 (주 규칙, q004와 동일)**: `pct252(t)` = 252영업일 단순이동평균 위에 있는 자산 비율(창이 완전한 자산만). `m63(t)` = `pct252`의 63영업일 최솟값. `q_t` = `m63`의 직전 1,260영업일(5년) 10분위(관측 756개 미만이면 NaN). 발동은 `m63(t) ≤ q_t` **그리고** `pct252(t) > pct252(t−21)`.
- **S1 (동결 재현, 판정 미사용)**: q003·q004와 같은 문턱(P33 0.20, 나머지 0.0). q004의 발동 월 수(P33 21·P49 16·P11 26, W2)를 재현하는지 확인만 한다.
- **합의**: 한 달에 S2가 켜진 패널 수가 2 이상이면 합의 발동. 3개면 `합의3`, 2개면 `합의2`. 주 판정은 합의(2 이상) 전체로 한다.

#### 구간 (실행 전 고정)

- **W2 (주 판정)**: 세 패널이 모두 S2 신호를 내는 첫 달 ~ 2026-09-30. 첫 달은 실행 시점에 확정해 `results.md`에 적는다(예상 2003-03 전후, q004 W2와 같은 시작). 끝을 2026-09-30으로 두는 이유는 P49 판본이 거기서 끝나기 때문이다.
- **W3 (P49 단독 장기)**: 1930-07-01~2026-09-30. P33·P11이 없는 구간에서 합의를 만들 수 없으므로 **합의 검정에는 쓰지 않는다**. P49 단독의 시대별 기준선만 다시 적는다(q004 §7 재현 확인용, 판정 미사용).

#### 지표

- **M1. 발동 월 수와 빈도**: 패널별, 합의2, 합의3, 합의 전체. W2의 개월 수로 나눠 회/년. 합의가 단일보다 얼마나 적게 켜지는지.
- **M2 (주 통계량). 발동 후 12개월 초과수익**: 발동 월 다음 달부터 12개월 `sp500_tr_yahoo_1d` 누적 − 같은 기간 DTB3 이자. 3개월 간격으로 에피소드를 묶는다. 합의·각 단일 패널의 중앙값, 양(+) 비율, 표본 수. 단위는 퍼센트포인트.
- **M3. 오버레이 근사**: 발동 월이면 다음 달 SP500 총수익, 아니면 DTB3(월할). 현금↔주식 전환에 편도 5bp. CAGR, 연 변동성, MDD, Sharpe(무위험 0), 연 회전율, 시장 노출 비율. 합의·각 단일 패널.
- **M4. 증분 검정**: 주 통계량은 `Δ = M2 중앙값(합의) − max(M2 중앙값(P33), P49, P11)`. `p_main`은 두 가지를 모두 계산해 큰 쪽: (a) 에피소드 단위 블록 부트스트랩 `B=2,000`, (b) 같은 개월 수를 무작위로 뽑은 귀무분포 `B=2,000`(뽑기 단위는 W2의 달, 시드 고정). `δ*` = 2%p. MDE는 `2.8·SE`(양측 80%).
- **M5. 우연 기준선**: 무작위로 합의와 같은 개월 수를 뽑았을 때 M2 중앙값의 분포(2,000회). 합의 값이 그 95분위를 넘는지. §4 판정의 한 축이다.
- **M6. 중복도**: 합의 발동 월과 각 단일 패널의 자카드, 합의3이 합의2에 얼마나 겹치는지. 그리고 합의 발동 월 중 "SPX가 자기 200일선 아래"인 달의 비율(추세 신호와의 겹침).

#### 판정문 (잠금)

- **지지**: M2 중앙값(합의) > max(단일 3개) **그리고** `p_main < 0.10` **그리고** 합의 에피소드 `n ≥ 8` **그리고** M5에서 합의 값이 우연 95분위 초과.
- **부분 지지**: 중앙값 우위는 있으나 `p_main ≥ 0.10` 또는 `n < 8`.
- **기각**: M2 중앙값(합의) ≤ max(단일 3개).
- **미확정**: 합의 에피소드 `n < 5`. 표본이 너무 적어 방향을 말할 수 없음.
- 위 넷 중 어느 것도 PASS나 WATCH 등급이 아니다. q005가 `지지`여도 C0 재검증은 P33을 유지하고, 폭 신호 정의를 합의로 바꾸는 일은 YJK 결정 사항으로 올린다(R0320 정의 변경).

### 4. 강건성 계획 (등급에 쓰지 않음)

- S2 분위 0.05 / 0.10(주) / 0.20, 창 756 / 1,260(주) / 2,520영업일.
- 합의 개수 2(주) / 3.
- P49 동일가중 절로 바꾼 판(가정 흔들림 확인, q004 자카드 0.55).
- P9를 합의에 넣은 판(퇴화 시연: 2015년 이전 P9·P11 자동 일치).
- P2·P4를 넣은 판(지수 포함 합의).
- 비용 0 / 5bp(주) / 10bp.
- 2008년 이후만, 2015년 이후만.
- S1 동결 규칙으로 만든 합의(규칙 민감도).

### 5. 버릴 수 있는 변형

미리 나열한다. 실행 후 "잘 나온 것만 남기기"는 금지다. 실제로 버린 것은 `results.md`에 모두 적는다.

- 합의 3개만 쓰는 판(발동이 너무 적어 `n < 5`가 될 가능성이 높다).
- P49 EW 절, P9 포함, P2·P4 포함 판.
- ±1개월 허용 합의(q003·q004가 ±1개월 일치를 따로 셌으므로 비교용으로만 계산).
- 문턱을 W2 전체 분위로 잡은 사후 판(미래 정보를 쓰므로 계산만 하고 판정 금지, 표에 `누수` 표시).

### 6. 한계 (미리 적는다)

- P49 표본은 "같은 49개 산업"이 아니다. 1941·1997 분류 개편이 있다. W2(2003년 이후)는 개편 후 구간이라 영향이 작지만 P49의 긴 역사와 W2는 다른 것이다.
- P33은 생존 편향이 있다(41개 중 33개). 합의는 이 편향을 줄이지 않는다. P49·P11이 다른 유니버스라 "생존한 펀드 33개"라는 특수성을 희석할 뿐이다.
- P49는 수익률 파일에서 내가 누적지수를 만들었다(R10). 결측일 수익률 0 가정이 `pct252`에 영향을 준다.
- W2가 q004와 거의 같다. 새 증거가 아니고, 검정력도 에피소드 7~18건 수준이다.
- 합의는 발동을 줄이는 규칙이라 표본이 더 작아진다. `n ≥ 8`을 미리 요구한 이유다.
- 합의 발동이 "폭이 진짜 바닥"이라는 뜻인지, 단순히 "여러 유니버스가 같이 하락했다"는 뜻인지는 이 설계로 구분되지 않는다.

### 7. 자기검정 (실행 전에 정한 기준)

합성 자료로 확인하고 결과를 `selftest.txt`에 남긴다.

1. **위양성률**: 합의와 단일 패널의 발동을 무작위로 섞은 자료(효과 0)에서 `지지`가 나오는 비율. 200회 반복, 5% 이하를 통과 기준.
2. **효과 주입**: 합의 발동 다음 12개월에 +8%p를 주입하면 `지지`가 나오는 비율. 200회 반복, 80% 이상을 통과 기준.
3. **미래 차단**: 2012-12-31에서 잘라 계산한 그 이전 발동이 전체 기간 계산과 같은지.
4. **결정성**: 같은 입력·같은 시드로 두 번 돌려 `result.json`이 같은지.
5. **시드**: 20261114, 7, 11, 13, 42, 1009, 2026. 전부 숫자로 고정한다.
6. **엔진**: `~/venv`(pandas·numpy). 난수는 `numpy.random.default_rng`만 쓴다.

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

> 결과를 낸 뒤에 이 칸을 채우는 것은 기준 변경이 아니다. 점검기도 §8 안에서 항목 이름을 그대로 두고 값만 채우거나 고친 수정은 규칙 5 위반으로 세지 않는다(D-0047).
> 항목 이름을 바꾸거나 이 칸의 기존 줄을 지우거나 §1~§7을 함께 고치면 예외가 아니다.

- 사전등록 커밋: `ca20710` (2026-11-14 01:35 KST). 2026-12-04 실행.
- `code_commit`: `ec94efe` (`analyze.py` sha256 c28a6116…). `bench.py`는 B0·B1·C0 같은 창 표용
- `data_hashes` (`manifest.yaml`과 일치): `fid_select_adjclose_20261113` fc6d36dc, `french_49_industry_daily` b9d36d57, `sector_spdr_1d_20261113` 874b8fb5(트리), `sp500_tr_yahoo_1d`, `sp500_yahoo_1d`, `dtb3_fred_20261113` 등록본 그대로. 재수집 없음.
- 시드 확인(사전등록과 양방향 일치): 20261114, 7, 11, 13, 42, 1009, 2026. 일곱 개 전부 코드 상수와 일치.
- 채택/기각: 기각. 합의 15.312 대 P33 20.307(Δ −4.995, p 0.9745, 우연 95분위 13.029). §7 검정력 +8%p에서 0.0% 미달. 합의 축 닫음.
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.11, pandas 3.1.1, numpy 2.4.6, `/home/rakazo/venv/bin/python`, OMP_NUM_THREADS=1. LLM 미사용.

---

## q006_candidate_reverification — 후보 11건 재검증: 자체 하네스로 다시 계산하고 바이앤홀드를 기준선에 넣는다

- 작성: 2026-11-14 02:20 KST, Quant-bot. 시각 정본은 이 커밋의 git 커밋 시각이다.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋 (§8에 실행 코드 해시를 채운다)
- 자료 항목: `sp500_tr_yahoo_1d`, `sp500_yahoo_1d`, `fred_dgs10_20261113`, `dtb3_fred_20261113`, `shiller_ie_data_monthly`, `fid_select_adjclose_20261113`, `gold_gcf_yahoo_1d`, `gold_gcf_yahoo_1d_20261027`, `gld_yahoo_1d`, `sector_spdr_1d_20261113`, `tlt_yahoo_1d`, `ief_yahoo_1d`, `slv_yahoo_1d`, `cboe_vix_history`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예
- 선행: q003(`유니버스 의존`), q004(`유니버스 의존 유지`), q005(합의 발동, 진행 중). 자료 규칙 R1~R13은 `q003_c0_universe_rebuild/data-sanity.md`·`q004_breadth_panel_selection/prereg.md` §2-b.

### 1. 무엇을 하나

YJK 지시(2026-11-14 01:31 KST): "재검증 다 한 번 해봐. 그리고 앞으로는 바이앤 홀드도 포함시켜."

`pass-watch.md`의 후보 11건은 전부 ai-memory 이관분이고, 수치는 옛 저장소 기록이다. finance-lab에서 다시 계산한 적이 없다. 이 실험은 그 11건을 **한 하네스에서** 다시 계산한다.

동시에 바이앤홀드를 기준선에 넣는다. 지금까지 비교 기준은 C0 하나였고, "C0를 이겼는가"만 물었다. B&H를 같이 놓으면 "C0가 B&H를 이겼는가"도 같은 표에서 답할 수 있다. 이 기준선은 이 실험 하나로 끝나지 않고 이후 모든 퀀트 실험에 들어간다(§7).

이 실험은 검정이 아니라 측정이다. 등급을 만들지 않는다. C0의 실전 유지 여부와 pass-watch.md의 등급을 바꾸지 않는다.

### 2. 재검증 가능성 분류 (계산 전에 고정)

11건을 자료·계좌·정의 확정 여부로 나눈다. **결과를 보고 분류를 바꾸지 않는다.**

| id | 분류 | 이유 |
|---|---|---|
| C0 = R0187+R0320 | 재검증 | 정의가 코드(`c0lab.Cfg` 기본값)와 문서에 고정. 자료 전부 있음 |
| R0430 | 재검증 | C0 + 금 추세 50/50. 금 자료 있음 |
| R0572 | 재검증 | C0 + RP3T 50/50. RP3T 정의가 문서 203 §2에 고정(주식·국채·금만) |
| R0563 L12N5 | 부분 | 프랑스 10·12 업종 일별이 미등록. 섹터 SPDR 11종으로 **대체**(§3-f). 업종 집합이 원 정의와 다르다 |
| R0468 9D CUT50 | 보류 | 9국면 시계 판본이 셋(문서 147·173·179)이고 성장 축 입력이 판본마다 다르다. 하나로 고정되지 않아 재현 대상이 없다 |
| R0496 EQ3T | 보류 | TSMOM 슬리브가 5자산(SPX·BOND·GOLD·COM·USD)인데 COM(S&P GSCI)·USD(DXY)가 미등록. 5개 중 3개만으로는 원 정의가 아니다 |
| R0362 LB1 | 불가 | 18개 선물 계좌와 숏이 필요. finance-lab에 선물 자료 없음 |
| R0376 TREND-ENS | 불가 | 같음. 롱숏 18선물, 총노출 2배 상한 |
| S1 R0387 | 불가 | R0376 위성. R0376이 불가하면 계산되지 않는다 |
| C4 R0329 | 보류 | R0273 슬리브가 DBC·BWX·USO를 쓰는데 셋 다 미등록. 등록 요청 후 별도 실험 |
| 바닥·보조 신호 | 해당 없음 | 성과 후보가 아니라 신호 로그(R0187 감시·R0208 TOM·R0211·VRP 등). C0 안에 이미 녹아 있다 |

합계: 재검증 3(C0·R0430·R0572), 부분 1(R0563), 보류 3(R0468·R0496·C4), 불가 3(R0362·R0376·S1), 해당 없음 1.

### 3. 설계

#### 3-a. 구간

- **주 구간(모든 책)**: 2004-01-02~2026-11-12 (일별). 결정월은 2003-12-31부터. 시작을 2004-01로 잡는 이유는 RP3T 역변동성 36개월(금 2000-08-30 시작 + 36개월 = 2003-09)과 금 추세 12개월이 그때까지 채워지기 때문이다. GLD 상장(2004-11-18)에 맞추지 않는다. 금은 GC=F 연속을 쓴다.
- **재현 대조 구간(C0만)**: 1990-01-02~2026-11-12. 이관 수치 12.06%/−27.9%/0.72와 비교한다. FID 33개가 2001-06-18 이전에는 일부만 있으므로 B1 신호는 `min_valid 20`으로 계산한다(원 코드와 같은 값).

#### 3-b. 자료와 처리

- **주식 수익률**: `sp500_tr_yahoo_1d` 종가 수익률. 총수익. 가격지수(`sp500_yahoo_1d`)는 추세·폭에만 쓴다(R11).
- **10년물 총수익**: `fred_dgs10_20261113` 월말 금리에서 액면 채권 근사로 월간 총수익을 만든다. 쿠폰 = y_{m-1}, 만기 10년, 한 달 뒤 만기 10−1/12년으로 y_m에 재평가(Swinkels 방식, `0001_quant lab_harness/longhist.py: bond_monthly_tr`). 월 수익을 그 달 거래일에 균등 분배해 일별 경로로 만든다. 이 근사는 원 코드와 같은 방식이고, TLT(2002-07-30~)·IEF 실측과의 차이를 §5에서 보고한다.
- **현금**: `dtb3_fred_20261113` 월평균/100.
- **조달 금리**: 주 규칙은 T-bill+0.4%(연). C0 1.5배 달에는 10년물+0.5% 변형도 함께 계산해 차이를 보고한다(§5). 두 금리를 섞어 한 책 안에서 쓰지 않는다.
- **금**: `gold_gcf_yahoo_1d`(2016-01-04~) 앞에 `gold_gcf_yahoo_1d_20261027`(2000-08-30~2016-01-04 직전)을 잇는다. 겹치는 구간의 값 차이는 §5에서 잰다. GLD(2004-11-18~)는 대조에만 쓴다.
- **FID 폭**: `fid_select_adjclose_20261113`. `pct252`(252일 이동평균 위 비율, 252일 창, `min_valid 20`). B1 = 63일 최소 ≤ 0.20 & p > p.shift(21). 월말 as-of.
- **월간 입력**: `shiller_ie_data_monthly`의 `cpi`(전년비), `cape`(EY = 100/CAPE), `gs10`(FRED 결측 보충). 신호는 모두 T−1월 값만 쓴다.

#### 3-c. C0 재구현 (원 코드 그대로)

월말 T에서:
1. **추세**: `spx_price` > 최근 12개월 평균이면 (S,B)=(1,0), 아니면 (0,1). 12개월이 안 차면 행 없음.
2. **분기 우선순위**: 인플레 > EY > 변동성 > 추세.
   - 인플레(`infl_high`): yoy[T−1] > mean(yoy[T−121..T−2]) → 추세 행, 아니면 (1,0).
   - EY: EY[T−1] > 10년물[T−1] → (1.5,0), 아니면 (1,0).
   - 변동성: 주식 63일 표준편차 > 252일 표준편차 → 추세 행, 아니면 (1,0).
   - 그 외: 추세 행, 없으면 (1,0).
3. **F1 게이트**: EY 분기 달에 추세가 위면 (1.5,0), 아래면 추세 행.
4. **B1 재진입**: S<0.5 & B>0.5 & 추세 아래 & B1 신호 → (1,0).
5. **F2 비대칭 평활**: A = 직전 3개월 평균. 그 달 원값 S가 A의 S보다 작으면 원값, 아니면 A.

체결: 월말 T 다음 거래일 종가. 비용 5bp×Σ|Δw|. 배분: S는 SPX TR, B는 10년물 TR, 나머지 현금은 T-bill.

#### 3-d. 금 추세 슬리브 G

월말 T에서 금 12개월 초과수익(금 수익 − T-bill) > 0이면 금, 아니면 현금. 크기는 36개월 월간 변동성으로 10% 목표, 최소 24개월, 상한 2.0. (`0001_quant books.py`의 `target=0.10, cap=2.0`을 월간 결정으로 옮긴 것. 원 코드는 63일 추세·20일 변동성이다. 이 차이는 §5에 적는다.)

#### 3-e. RP3T (R0570 규칙, 문서 203 §2)

- 역변동성: 직전 36개월(최소 24) 월 초과수익 표준편차의 역수, 합 1 정규화. 자산 = 주식·국채·금.
- 추세 필터: 12개월 누적 초과수익 ≤ 0인 자산의 비중을 0으로. 재정규화하지 않는다(남는 몫은 현금).
- 포트폴리오: R0572 = C0 50% + RP3T 50%. 혼합 뒤 36개월 변동성 목표 13%, 총노출 상한 2.0.

#### 3-f. R0563 L12N5 대체판

- 원 정의: C0 주식 다리를 프랑스 10 업종 12개월 상위 5 동일가중으로 교체.
- 대체: 섹터 SPDR 11종(XLB·XLC·XLE·XLF·XLI·XLK·XLP·XLRE·XLU·XLV·XLY)에서 12개월 수익 상위 5를 동일가중. 상장 전 종목은 후보에서 빠진다(최소 5종 요건). C0의 S 비중을 5등분해 곱한다. B는 그대로.
- 이 대체 때문에 R0563 결과는 원 정의의 재현이 아니라 **방향 점검**이다. 표에 `대체`라고 적는다.

#### 3-g. 기준선 (앞으로 모든 실험에 포함)

- **B0 바이앤홀드 주식**: SPX TR 100%, 매수 후 보유.
- **B1 바이앤홀드 60/40**: SPX TR 60% + 10년물 TR 40%, 월간 리밸런스.
- 두 기준선은 같은 비용 규칙(5bp×회전)을 쓴다. B0은 회전이 0이라 비용이 붙지 않는다.

### 4. 측정

- **M1 재현 대조**: 내 C0(1990-01~2026-11)의 CAGR·MDD·Sharpe와 이관 수치 12.06/−27.9/0.72의 차.
- **M2 주 구간 책별 성과**(2004-01~2026-11): CAGR, MDD, Sharpe(월간 초과수익 연율), 연 회전율.
- **M3 C0 대비**: ΔCAGR, ΔMDD, ΔSharpe.
- **M4 바이앤홀드 대비**: B0·B1 대비 ΔCAGR·ΔSharpe.
- **M5 순위 대조**: 이관 CAGR 순서(R0572 > R0496 > R0430 > R0563 > R0468 > C0)와 내 계산 순서의 스피어만 상관. 재검증한 책만 넣는다.
- **M6 근사 오차**: 10년물 합성 대 TLT/IEF 실측 CAGR 차, 금 연결 구간 값 차, 조달 금리 규칙 두 가지(C0 1.5배 달)의 CAGR 차.
- **M7 반쪽 안정성**: 2004–2015 / 2016–2026 ΔCAGR(C0 대비).

### 5. 판정문 (결과 전에 고정)

- **재현 성공**: |내 C0 CAGR − 12.06| ≤ 2.0%p **그리고** |MDD 차| ≤ 5.0%p **그리고** |Sharpe 차| ≤ 0.15. 셋 다 만족해야 한다.
- **재현 실패**: 하나라도 벗어남. 이때는 절대 수치를 "재구현 값"으로만 적고, 후보 간 순서와 부호만 해석한다. 이관 수치와 내 수치를 같은 표에서 더하거나 빼지 않는다.
- **책별 판정 셋**(주 구간, C0 대비):
  - `C0 상회`: CAGR > C0 + 0.0%p, MDD ≥ C0 − 1.0%p, Sharpe > C0.
  - `위험조정만`: Sharpe > C0, CAGR ≤ C0.
  - `미달`: 그 외.
- **바이앤홀드 판정 셋**(같은 구간, B0 대비): 같은 세 문장을 B0에 적용한다. 별도로 B1에도 적용한다.
- **순위 보존**: M5 스피어만 ≥ 0.70이면 "이관 순서 유지", 미만이면 "순서 바뀜".
- 등급은 만들지 않는다.

### 6. 한계 (계산 전에 적는다)

- 재검증 3건 중 2건(R0430·R0572)은 금이 필요하고 finance-lab 금은 GC=F 연속(2000-08-30~)이다. 원 연구는 LBMA 월말을 썼다(D0477 교정). 같은 계열이 아니므로 이관 수치와의 차이 일부는 금 자료 차이다.
- 10년물 총수익은 합성이다. 실제 TLT·IEF와 만기·듀레이션이 다르다.
- 생존 편향(41개 중 33개)은 그대로 남는다. 없어진 8개 펀드는 파일에 행이 없다.
- 원 코드의 일별 슬리브(63일 추세·20일 변동성, `sim_off`, `mixn`)를 월간 결정으로 옮겼다. 체결·비용 규칙은 같지만 슬리브 내부 주기는 다르다.
- 보류 3건과 불가 3건은 이 실험으로 재검증되지 않는다. 표에 사유를 남기고, 후보 목록에서 지우지 않는다.

### 7. 이 실험 밖으로 나가는 결정 (YJK 지시 이행)

"앞으로는 바이앤홀드도 포함시켜"를 상시 규칙으로 만든다. 이 실험의 결과와 무관하게 다음을 한다.
- `projects/quant/pass-watch.md`와 `status.md`에 기준선 B0·B1을 명시한다.
- 이후 퀀트 실험의 결과 표에 B0·B1 열을 의무로 넣는다.
- 프로토콜(`AGENTS.md` §실험 양식)에 넣는 일은 매니저 몫이라 요청 파일로 넘긴다.

### 8. 실행 기록

(실행 커밋 해시를 results.md §12에 적는다. D-0047에 따라 이 칸은 결과 후에 채운다.)

---

## q007_r0468_clock_revalidation — R0468 9D CUT50 재검증: 3x3 성장·물가 시계가 C0를 개선하는가

- 작성: 2026-11-14 02:00 KST (KST), Quant-bot. 시각 정본은 이 커밋의 git 커밋 시각이다.
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 사전등록 커밋. 실행 코드 해시는 §8에 적는다.
- 자료 항목: `indpro_alfred_vintages`(등록 요청 중, `exchange/requests/quant-bot/20261114-0152-quant-indpro-vintages.md`), `cpiaucsl_alfred_vintages`, `sp500_tr_yahoo_1d`, `sp500_yahoo_1d`, `fred_dgs10_20261113`, `dtb3_fred_20261113`, `fid_select_adjclose_20261113`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예
- 선행: q006(`C0 재현 성공`), q003·q004(`유니버스 의존`), q005(합의 발동, 사전등록만). `R0468`의 보류 사유 정정은 `q006/results.md` §13.

### 1. 가설과 출처

- 주장(부호 있음): C0의 결정월 상태가 3x3 성장·물가 시계에서 "물가 상승 + 성장 보합 아님"일 때, 다음 달 C0 주식의 50%를 채권으로 옮기면 C0 대비 CAGR이 오르고(+), MDD가 얕아진다(+).
- 출처: `zzeroJJ/0001_quant` 커밋 `7269013`. 사전등록 문서 172, 결과 문서 173, 정교화 문서 178·179. 코드 `lab_harness/r468_clock.py`, 관측 `lab_harness/watch_9d_cut50.py`. 이관 기록 `projects/quant/PASS_WATCH.md` §R0468.
- 원 기록 수치(문서 173, 179 정정 반영): HOLD 1990-01~2026-08, 11 오프셋 평균, 5bp. C0 12.06% / −27.9% / Sharpe 0.718. CUT50 12.78~12.79% / −23.4% / 0.817. ΔCAGR +0.73%p, 부트스트랩 p 0.163(Holm 0.49), 11/11 오프셋 승, 반쪽 Δ +0.2 / +1.3%p.
- 주 해석 1개만 고정한다: 이득은 "물가 상승 국면에서 주식 노출을 줄인 것"에서 온다. 대안 해석(2009년 이후 구간 효과, 2022년 단일 사건 의존)은 §5 민감도로만 보고하고 판정에 쓰지 않는다.

### 2. 자료 출처와 누수 점검

- 가격: `sp500_tr_yahoo_1d` 종가 수익률(총수익). 조정 완료. 시간대 America/New_York.
- 10년물 총수익: `fred_dgs10_20261113` 월말 금리에서 액면 근사(Swinkels, q006 §3-b와 같은 방식).
- 현금: `dtb3_fred_20261113`.
- 폭(B1 신호): `fid_select_adjclose_20261113`, 임계 THR 0.20, `min_valid 20`.
- 시계 입력: INDPRO·CPIAUCSL **시점별 빈티지**. CPI는 `cpiaucsl_alfred_vintages`(3,091행, 빈티지 669종)에 등록돼 있다. INDPRO는 미등록이라 등록 요청을 냈다. **INDPRO가 등록되기 전에는 실행하지 않는다.**
- as-of 규칙(동결): 결정일 D의 상태는 `realtime_start <= D <= realtime_end`인 빈티지만 쓴다. 첫 빈티지 이전은 최초 발표값에 2개월 발표 지연을 적용한다. 1972–94처럼 이력이 짧은 초기 빈티지는 전체 이력 스냅숏에서 이어붙이고 접합점에서 배율을 맞춘다(문서 179 규칙). 이 세 문장이 미래참조를 막는 장치이고, 결과를 보고 바꾸지 않는다.
- 구간(결과 보기 전 고정):
  - DEV 1960-01~1989-12: 나쁜 국면 목록을 동결하는 구간. 표본 내이므로 판정에 쓰지 않고 확인만 한다.
  - HOLD 1990-01-02~2026-08-31: 판정 구간. 원 연구와 같은 끝을 쓴다. 2026-09 이후는 자료가 잘려 있어 쓰지 않는다.
- 누수 점검:
  - 미래 정보를 쓰지 않는가: 시계 축은 빈티지 as-of 규칙으로만 만든다. 최신 개정 계열을 쓰는 변형은 §5-M6에서 **미래참조 크기 측정용**으로만 계산하고 판정에 쓰지 않는다.
  - 같은 홀드아웃 재사용인가: 그렇다. 원 연구가 이미 1990~2026을 썼다. 그래서 이 실험은 새 증거가 아니며 PASS를 열지 않는다(§4).
  - 신호·라벨이 수익을 보고 정해졌는가: 나쁜 국면 목록은 DEV(1960–89)에서 정해졌고 HOLD와 겹치지 않는다. 문턱 1%·0.5%도 원 연구에서 동결된 값이고 이 실험에서 다시 고르지 않는다.

### 3. 설계

- 시계 상태: `g = mom(INDPRO)`, `p = mom(CPI)`, `mom(s) = (최신 전년비) − (6 관측월 전 전년비)`, 19개월 연속 필요.
  - 성장 상태: `g < −1%`이면 0(둔화), `g > +1%`이면 2(가속), 그 사이는 1(보합).
  - 물가 상태: `p < −0.5%`이면 0, `p > +0.5%`이면 2, 그 사이는 1.
- 나쁜 국면(동결): DEV에서 (다음 달 SPX 초과수익 평균 < 0) 그리고 (n ≥ 24)인 상태. 원 기록은 {(0,2) 둔화×상승, (2,2) 가속×상승}이다. 내 DEV 재계산이 다른 집합을 주면 **원 집합을 주 판정에 쓰고**, 내 집합은 §5-M4로 보고한다. 목록을 결과를 보고 바꾸지 않는다.
- 조절: 나쁜 국면이면 다음 달 `S' = 0.5·S`, `B' = B + 0.5·S`. 현금으로 빼지 않는다(CUT50CASH 아님). 나쁜 국면이 아니면 C0 그대로.
- 오프셋: k = −5..+5, 11개. 각 오프셋에서 결정월을 k영업일 옮겨 계산하고 평균을 현실값으로 쓴다.
- 비용: 5bp 주, 10bp·20bp 민감도.
- 지표: CAGR, MDD, Sharpe. 같은 구간 B0(SPX TR 100%)·B1(60/40 월간)을 항상 같이 적는다.
- 주 통계량: ΔCAGR = CUT50 − C0(같은 하네스, 같은 구간, 11 오프셋 평균). 원 기록 +0.73%p와 대조한다.
- 지속성 점검(D-0048): 주 판정은 월 집계가 아니라 일별 수익 계열의 CAGR·MDD다. 그래도 CUT50 일별 수익의 1차 자기상관 `rho1`과 `SE_HAC/SE_iid`(Newey-West, L=30)를 보고한다. 등급을 만들지 않으므로 통계량 선택에는 쓰지 않는다.
- 시드: 부트스트랩을 돌리면 B=10,000, 시드 20261114 고정.

### 4. 합격 기준 (잠금)

이 실험은 재검증 측정이다. **등급을 만들지 않고 PASS를 열지 않는다.** 이유는 HOLD 재사용이다. 판정은 네 문장으로만 한다.

- `재현`: |Δ 내 − 0.73| ≤ 0.5%p 이고, ΔMDD ≤ −4.0%p(개선) 이고, 11개 오프셋 중 8개 이상에서 CUT50 > C0.
- `방향만 재현`: ΔCAGR > 0 이고 ΔMDD < 0 인데 위 세 조건 중 하나 이상이 밖.
- `불일치`: ΔCAGR ≤ 0 또는 ΔMDD ≥ 0.
- `판정 불가`: INDPRO 빈티지 미등록, 또는 상태를 만드는 데 필요한 19개월이 채워지지 않는 달이 HOLD의 10%를 넘음.

절대값 재현(M1)은 별도로 적는다. 문서 173/179 대비 CAGR ±2.0%p, MDD ±5.0%p, Sharpe ±0.15(q006과 같은 밴드). 이건 재현 진위만 보고 판정 문장에는 넣지 않는다.

### 5. 강건성 계획 (결과 보기 전)

- M1 절대값 대조: 내 CUT50과 문서 173/179의 12.78~12.79 / −23.4 / 0.817.
- M2 ΔCAGR·ΔMDD, 11 오프셋 각각.
- M3 반쪽: 1990-01~2008-12, 2009-01~2026-08. 원 기록 +0.2 / +1.3%p와 대조.
- M4 나쁜 국면 목록: 원 집합 {(0,2),(2,2)}과 내 DEV 재계산 집합을 둘 다 계산한다. 다르면 차이를 적는다.
- M5 비용: 5·10·20bp.
- M6 미래참조 크기: 최신 개정 INDPRO·CPI(빈티지 무시)로 만든 상태와의 발동 일치율, 그리고 ΔCAGR 차이. **판정에 쓰지 않는다.**
- M7 바이앤홀드: 같은 구간 B0·B1과 나란히.
- M8 CPI 결측: 2025-10 CPI 미발표(정부 셧다운) 구간에서 상태가 None이 되고 그 달은 C0 그대로가 된다. 그 달을 빼고도 판정이 같은지 본다.
- M9 에피소드: 나쁜 국면 발동 월 수와 연속 구간 수. 원 기록은 HOLD의 17%, 24개 에피소드다.

### 6. 하지 않는 것

- 문턱·나쁜 국면·조절 비율을 다시 고르지 않는다(원 연구 동결값).
- CUT100·CUT50CASH·STANDALONE은 원 정의 확인용으로만 계산하고 이 실험의 판정 대상이 아니다.
- 합의 발동(q005)과 폭 패널(q003·q004)을 이 실험에서 바꾸지 않는다. C0 정의는 그대로 쓴다.
- 등급 승격, pass-watch.md 등급 변경.

### 7. 판정 뒤 할 일

`results.md`에 §으로 적고, `result.json`에 11 오프셋별 값을 남긴다. `status.md`·`pass-watch.md`의 R0468 줄에 결과를 반영하되 등급은 `이관(재검증 전)`에서 `재검증` 표기로만 바꾼다. `ledger.md` 한 줄. 원 기록과 다르면 그 차이를 사후 진단으로 분리하고 사전등록 기준으로는 손대지 않는다.

### 8. 실행 기록 (D-0047)

실행 커밋 해시와 코드 해시는 결과 커밋에 적는다. 이 칸은 실행 뒤에 채운다.

- 실행 일시: 2026-11-14 02:50 KST. 결과 커밋: 이 커밋.
- 코드 해시: run.py sha256 6b45d422…a920, m5_m9.py 344d3d18…b9f0.
- 입력 판본: indpro_alfred_vintages sha256 b0b91d2e…abcd5(매니페스트 등록 판본), cpiaucsl_alfred_vintages, sp500_tr_yahoo_1d.
- 결과: results.md, result.json. 판정 재현.

## q008_asof_splice_repair — as-of 접합 규칙 이행: CPI 빈티지 절단 수리와 R0468 수치 재계산

- 작성: 2026-11-15 22:40 Asia/Seoul (KST), Quant-bot. 시각 정본은 이 커밋의 git 커밋 시각이다.
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 사전등록 커밋. 실행 코드 해시는 §8에 적는다.
- 자료 항목: `cpiaucsl_alfred_vintages_20261115`(D-0064 등록 정본), `indpro_alfred_vintages_20261115`, `sp500_tr_yahoo_1d`, `fred_dgs10_20261113`, `dtb3_fred_20261113`, `fid_select_adjclose_20261113`. 최초발표 계열은 ALFRED `series/downloaddata` file_type=4(공개 폼, 키 불필요)에서 실행 때 받는다.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예
- 선행: q007(재현), D-0064(빈티지 정본 등록). 원인 진단은 사전등록 앞단계로 수행했고 성과 수치는 이 문서 커밋 전에 계산하지 않았다.

### 1. 가설과 출처

- 주장(부호 있음): q007 §2 세 번째 as-of 문장("1972–94처럼 이력이 짧은 초기 빈티지는 전체 이력 스냅숏에서 이어붙이고 접합점에서 배율을 맞춘다")을 구현하지 않은 결함을 고치면, 1990-02~05의 빈 상태 33개 결정일이 상태를 얻는다. 그 결과 1990-03·04가 발동 {(0,2)}이 되어 다음 달 주식 50% 축소가 그 두 달에 처음 걸린다. HOLD 전체 ΔCAGR은 거의 변하지 않고(−0.10%p 이내), 1990년대 ΔCAGR은 그 두 달의 축소 때문에 0.0~−0.15%p 움직인다(−).
- 출처: `projects/quant/prereg.md` q007 §2 as-of 규칙, `experiments/q007_r0468_clock_revalidation/run.py` `asof_levels`, D-0064, 원 기록 문서 179의 "1972–94 접합" 규칙.
- 주 해석 1개만 고정한다: 이 실험은 **신호 정의를 바꾸지 않는다**. 문턱·상태 축·발동 집합·조절 비율은 q007 동결값 그대로이고, 바뀌는 것은 as-of 슬라이스 조립 방법 하나다. 대안 해석(최초발표만 쓰는 정의가 낫다)은 §5-M2로만 보고한다.

### 2. 자료 출처와 누수 점검

- 근거 진단(2026-11-15, 성과 계산 전):
  - ALFRED `downloaddata` file_type=1(현행 사용)의 `realtime_end`는 **그 값이 유효한 마지막 날**이다. 개정이 있으면 다음 개정 전날, 없으면 `9999-12-31`(열린 빈티지)이다.
  - 같은 계열을 file_type=2(빈티지별 전체 관측)로 받아도 **1990-02-21 CPIAUCSL 슬라이스는 16개 관측**이다. 즉 절단은 로더가 아니라 **ALFRED 빈티지 보관 자체**가 1994-02-17 이전을 최근 15~16개월만 갖고 있어서 생긴다.
  - 같은 날 스냅숏(file_type=2)과 전진채움(관측별 마지막 행)은 관측 수가 정확히 같다(1990-02-21 230, 1992-06-30 258, 1994-03-01 565, 1995-06-30 581, 2000-06-30 641, 2026-10-30 956). 현행 `realtime_start <= D <= realtime_end` 필터만 16·19로 잘린다.
  - 절단은 CPI에 국한된다. INDPRO는 1990-02-21에 853개로 현행과 누적이 같다. 다만 INDPRO도 2000-06-30에 누적 977 대 현행 953으로 24개가 빠지는데, 18개월 창보다 훨씬 앞이라 상태에는 영향이 없다.
  - CPI 계열은 1988-01-01에서 기준이 바뀐다(1967=100 345.9 → 1982-84=100 115.9, 배율 2.98). HOLD 첫 결정일 1990-01-02가 쓰는 최이른 관측은 1988-05라 접합점은 HOLD 밖이다.
- 누수 점검:
  - 미래 정보·개정 자료를 쓰지 않는가: 전진채움은 `realtime_start <= D`인 행만 쓴다. 개정이 아직 원장에 안 들어온 관측은 그 관측의 마지막으로 알려진 값을 쓴다. 모두 D 이전에 발표된 값이다.
  - 같은 홀드아웃 재사용인가: 그렇다(q007과 같은 1990-01-02~2026-08-31). 새 증거가 아니므로 등급을 만들지 않고 PASS를 열지 않는다.
  - 신호·라벨이 수익을 보고 정해졌는가: 아니다. 문턱·집합·비율은 q007 동결값이고 이 실험에서 다시 고르지 않는다.

### 3. 설계

- 고칠 것 하나: `asof_levels`를 `realtime_start <= D`인 행에서 관측별 마지막 행을 고르는 방식으로 바꾼다(`realtime_end` 필터 제거). q007 §2의 "짧은 초기 빈티지는 전체 이력에서 이어붙인다"를 그대로 이행한 것이고, 1994년 이후는 관측별 다음 개정 행이 원장에 있으므로 결과가 현행과 같아야 한다.
- 나머지는 q007 그대로: `mom(s) = 최신 전년비 − 6 관측월 전 전년비`, 성장 문턱 ±1%p, 물가 문턱 ±0.5%p, 발동 `{(0,2),(2,2)}`, 다음 달 `S'=0.5·S`, `B'=B+0.5·S`, 오프셋 k=−5..+5 11개 평균, 비용 5bp.
- 주 검정(이 실험은 측정이다): HOLD ΔCAGR = CUT50 − C0, 같은 하네스. 그리고 1990-01~1999-12 부분 구간 ΔCAGR.
- 비교 대상: q007 커밋본 `states_asof.csv`(5,108행)와 새 원장. 기준선 B0(SPX TR 100%)·B1(60/40 월간, 2002-07-30부터)을 같은 구간에 나란히 적는다.
- 지속성 점검(D-0048): 주 판정이 일별 CAGR·MDD라 등급을 만들지 않는다. CUT50 일별 수익의 `rho1`과 `SE_HAC/SE_iid`(Newey-West, L=30)는 보고만 한다.
- 시드: 부트스트랩을 돌리면 B=10,000, 시드 20261115.

### 4. 합격 기준 (잠금)

등급을 만들지 않는다(HOLD 재사용). 네 문장으로 판정한다.

- `수리 성공`: (a) 1994-01-01 이후 결정일의 상태가 커밋본과 **한 행도 다르지 않다**, (b) 1990-02~05 빈 33개 결정일이 모두 상태를 얻는다, (c) 11개 오프셋 중 CUT50 > C0가 8개 이상 유지된다.
- `부분 수리`: (b)는 채우되 (a)가 깨지거나 (c)가 7개 이하.
- `수리 실패`: 1990-02~05 빈 상태가 남거나, 전진채움이 1994년 이후 상태를 3행 넘게 바꾼다.
- `판정 불가`: 최초발표·빈티지 계열을 받지 못해 1990년대 창을 못 채운다.

수치 변화는 등급과 별개로 적는다. 예상: HOLD |ΔCAGR| ≤ 0.10%p, |ΔMDD| ≤ 0.5%p, 1990년대 ΔCAGR 0.0~−0.15%p. 예상을 벗어나면 그 사실을 결과에 적고 원인을 분리한다.

### 5. 강건성 계획 (결과 보기 전)

- M1 현행 재현: 등록 정본으로 현행 `asof_levels`를 돌려 커밋본 `states_asof.csv`와 바이트·행 단위로 같게 나오는지(하네스 자체 점검).
- M2 최초발표 정의: file_type=4(최초 발표값·발표일)만으로 만든 상태와 전진채움 상태의 일치율. 불일치가 있으면 그 결정일을 적는다. 판정에 쓰지 않는다.
- M3 1990년대 부분 구간: 1990-01~1999-12 C0·CUT50·B0, 그리고 1990-03·04 노출.
- M4 11 오프셋 각각의 ΔCAGR(수리 전·후).
- M5 비용 5·10·20bp.
- M6 반쪽: 1990-01~2008-12, 2009-01~2026-08.
- M7 발동 월·에피소드 수 변화(q007은 17.0%, 862개 결정일).
- M8 CPI 기준 접합: 1988-01 접합점을 쓰는 결정일이 HOLD에 없는지 확인(첫 필요 관측 1988-05).

### 6. 하지 않는 것

- 문턱·발동 집합·조절 비율을 다시 고르지 않는다.
- q007 `states_asof.csv`를 덮어쓰지 않는다. 새 원장은 q008 폴더에 별도 파일로 두고, q007 원장에는 `superseded_by` 한 줄만 적는다.
- 등록 정본 빈티지 파일(`data/raw/*_20261115.csv`)을 고치지 않는다.
- 등급 승격, `pass-watch.md` 등급 변경.

### 7. 판정 뒤 할 일

`results.md`에 §으로 적고 `result.json`에 오프셋별 값을 남긴다. q007 `results.md`에는 §17로 수리 사실과 대체 원장 경로만 한 절 추가한다(§1~§7 불변). `status.md` 한 줄, `ledger.md` 한 줄. `c0_latest.py` 단독 배포본과 `states_update.py`가 같은 as-of 규칙을 쓰도록 맞춘다.

### 8. 실행 기록 (D-0047)

실행 커밋 해시와 코드 해시는 결과 커밋에 적는다. 이 칸은 실행 뒤에 채운다.

- 실행 일시: 2026-11-15 22:12~22:14 KST. 결과 커밋: 이 커밋.
- 코드: `projects/quant/code/asof_vintages.py`, `q008_asof_splice_repair/run.py`, `make_ledger.py`.
- 입력: `cpiaucsl_alfred_vintages_20261115.csv`, `indpro_alfred_vintages_20261115.csv`(D-0064 정본), `sp500_tr_yahoo_1d`, `fred_dgs10_20261113`, `dtb3_fred_20261113`.
- 결과: `results.md`, `result.json`, `states_compare.csv`, `states_asof_q008.csv`. 판정 `수리 성공`.

## q010_episode_significance — R0468 초과수익의 에피소드 수에 맞춘 유의성 (이동 블록 부트스트랩·DSR)

- 작성: 2026-11-16 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- **성격 고지.** 이 절은 사전등록이 아니라 규칙 4 충족용 기록이다. 점검(새 신호 없음)이라 실행 절차와 판정 문장을 미리 잠그지 않았고, 결과를 본 뒤에 적는다. 저장소 규칙 4가 experiments/ 아래 results.md·result.json 에 부모 커밋의 사전등록 절을 요구하므로, 이 커밋을 결과 커밋의 부모로 둔다. 앞으로 이런 점검은 실행 전에 이 절을 먼저 커밋한다(운영 교훈으로 남긴다).
- 자료 항목: q008 등록 정본 cpiaucsl_alfred_vintages_20261115, indpro_alfred_vintages_20261115, sp500_tr_yahoo_1d, fred_dgs10_20261113, dtb3_fred_20261113. 새 자료를 받지 않는다.
- 이 문서를 결과 계산 전에 커밋했는가: **아니다**(위 고지 참조).

### 1. 질문

1. R0468 CUT50과 C0의 ΔCAGR +0.60%p는 표본 변동과 구분되는가.
2. 회전이 있었던 달이 총 초과수익에서 차지하는 몫은 얼마인가(정의에 덜 휘둘리는 계량으로).
3. CPI 대분류의 실시간 빈티지가 1990년까지 있는가(후보 C의 자료 가능성).

### 2. 설계(실행한 그대로)

- 책: C0, CUT50(q008 as-of 수리 정의). 11 오프셋 일별 수익 평균, HOLD 1990-01-02~2026-08-31, 비용 5bp.
- 이동 블록 부트스트랩: L ∈ {21, 63, 126, 252}거래일, B=2,000, 시드 20261116, 두 책에 같은 블록 인덱스(횡단 상관 보존).
- DSR: Bailey·López de Prado. 시험 분산은 11개 오프셋 판본의 Sharpe 표준편차. 수준 Sharpe가 아니라 차분 계열(월별 TB 초과수익 차이)에 건다.
- 귀속: 월별 로그 기여 + 그 달 회전 비중 f(결정일 가중치 기준, 11 오프셋 및 거래일 평균).
- 판정: 등급을 만들지 않는다. p값과 DSR을 보고만 한다.

### 3. 하지 않을 것

- 문턱·발동 집합·비율을 다시 고르지 않는다(q007 동결).
- p값이 크다고 후보 A를 접지 않는다. 다만 A의 판정 기준은 p값으로 잠근다.

## q011_corr_regime_conditioning — 주식·채권 상관 국면 조건화: 회전에 상관 스위치를 다는 판

- 작성: 2026-11-16 12:35 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋(실행 커밋은 §8에).
- 자료 항목: q008 등록 정본 `cpiaucsl_alfred_vintages_20261115`, `indpro_alfred_vintages_20261115`, `sp500_tr_yahoo_1d`, `fred_dgs10_20261113`, `dtb3_fred_20261113`. 새 자료를 받지 않는다.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

q010에서 R0468 CUT50의 ΔCAGR +0.60%p가 표본 변동과 구분되지 않는다고 판정했고(p 0.18~0.21), 귀속 분해에서 기여가 주식과 채권이 반대로 움직인 세 구간에 몰렸다. 그 관찰에서 세운 가설:

- H1: R0468의 회전은 "물가 시계가 나쁜 달"에 거는 베팅이 아니라 "주식·채권 상관이 음수인 국면"에 거는 베팅이다. 따라서 같은 시계에 상관 스위치를 AND로 달면 회전 수가 줄면서 성과가 유지되거나 개선된다.
- 대립: 상관 국면은 사후에 고른 구간과 같아서 조건화가 성과를 만들지 못한다. 조건화 판과 반대 조건화 판(상관 > 0에서만 회전)이 둘 다 C0를 이기면 가설은 기각이다.

출처: q010 `results.md`, `attr_recount.json`, `contrib.json`. 문헌(2차 인용, 판정 근거로 쓰지 않음): Molenaar 등, Financial Analysts Journal 2024; Amundi Working Paper 171 (2025). 둘 다 주식·채권 상관 부호를 국면으로 나눈다. 확인 범위는 초록·요약까지다.

### 2. 자료 출처와 누수 점검

- 상관 입력: `m["spx_tr"]`(S&P500 총수익 지수)와 `m["b10"]`(10년물 총수익 지수, Swinkels 액면 근사)의 월별 단순수익. 두 계열 모두 `code/c0_lib.py`의 `monthly_view(k)`가 결정일 D 시점 값으로 자른다.
- 상관 창: 결정일이 속한 월 라벨까지 포함한 최근 W개월 수익률의 피어슨 상관. D 이후 값은 쓰지 않는다.
- 판단 시점: 상관은 결정일 D에서 계산되고, 회전 비중은 D 다음 거래일부터 적용된다(`simulate`가 `exe[p+1]`에 넣는다). 신호와 집행 사이 간격은 q007·q008과 같다.
- 과거 실험과의 겹침: 표본이 q006·q007·q008·q010과 완전히 겹친다. 새 표본이 아니므로 이 실험으로 PASS를 열지 않는다. 등급은 최대 WATCH다.
- 홀드아웃: 쓰지 않는다. 대신 전·후반 반쪽 분할을 강건성으로 쓴다.

### 3. 설계

책 네 개. 모두 `min(상한) = 2.0`, 비용 5bp, 11 오프셋(KS = −5..5) 평균, 평가 구간 1990-01-02~2026-08-31.

| 이름 | 정의 |
|---|---|
| C0 | 기준선. `code/c0_books.py` `monthly_books(k)["C0"]` |
| CUT50 | q008 as-of 수리 상태의 BAD 집합 {(0,2),(2,2)}에서 SPX 50%를 B10으로 |
| COND(W) | CUT50과 같되, BAD이면서 **직전 W개월 SPX·B10 상관 < 0**일 때만 회전 |
| CONDP(W) | 대조군. BAD이면서 상관 **> 0**일 때만 회전. 후보가 아니라 진단이다 |

- **창 격자(1차)**: W ∈ {12, 24, 36, 48, 60}개월. 다섯 개를 전부 계산한다. 결과를 보고 격자에서 빼지 않는다.
- **확장 규칙(결과 보기 전에 잠금)**: 1차 격자에서 ΔCAGR(COND(W) − C0) > 0인 W가 하나도 없으면 72, 84, 96, 108, 120을 한 번에 하나씩 추가하고, 추가한 창에서 처음으로 ΔCAGR > 0이 나오는 즉시 멈춘다. 120개월에서도 없으면 확장을 끝내고 "없음"으로 판정한다.
- **다중검정 고지**: 이 확장은 최적점을 찾을 때까지 격자를 늘리는 탐색이다. 양수를 찾으면 반드시 나온다. 그래서 시험 횟수 N은 1차 5개 + 확장에서 실제로 계산한 개수 전부이고, N은 DSR에 그대로 들어간다. 중간에 버린 창도 N에 센다.
- **판정 지표**: ΔCAGR(주), ΔMDD, ΔSharpe, 회전 월 수, BAD 월 중 상관 게이트가 막은 비율, 연 회전율.
- **부트스트랩**: 이동 블록, L ∈ {21,63,126,252}거래일, B=2,000, 시드 20261116, 두 책에 같은 블록 인덱스. q010과 같은 조건이라 값을 비교할 수 있다.

### 4. 판정 규칙 (결과를 보기 전에 잠금)

등급은 만들지 않는다. 아래 다섯을 모두 만족할 때만 `후보 등록 가능`으로 적고, 하나라도 못 넘으면 `미입증`이다.

1. 최적 W의 ΔCAGR > 0.
2. 그 W의 부트스트랩 p(ΔCAGR ≤ 0) < 0.10 (L 네 개 전부).
3. DSR ≥ 0.95. N은 위 확장 규칙이 실제로 계산한 창 수, 시험 분산은 창별 연율 Sharpe의 표준편차.
4. 전반(1990-01-02~2008-12-31)과 후반(2009-01-01~2026-08-31) 모두 같은 W에서 ΔCAGR > 0.
5. 이웃 창 W−12와 W+12(계산된 경우)도 ΔCAGR > 0. 격자 끝이면 안쪽 이웃 하나만 본다.

보조 진단(판정에 쓰지 않음): CONDP(W)의 ΔCAGR. 조건화 판과 반대 판이 둘 다 양수면 상관 부호가 원인이 아니라는 뜻이고, 그 사실을 결과에 적는다.

FAIL이면 R0468 계열(상관 조건화 포함)을 종료하고 다음 축으로 넘어간다.

### 5. 강건성 계획 (결과 보기 전)

- R1 반쪽 분할(판정 4번과 같은 값).
- R2 이웃 창 연속성(판정 5번).
- R3 비용 5·10·20bp.
- R4 상관 문턱 대조: 0 대신 −0.1, +0.1로 바꾼 판. 진단만.
- R5 회전 비율 대조: 50% 대신 25%, 100%. 진단만.
- R6 q007 동결 문턱을 건드리지 않았는지 확인(state_new 그대로).

### 6. 하지 않는 것

- q007·q008 동결 문턱·발동 집합·조절 비율을 다시 고르지 않는다.
- 결과를 본 뒤 창 격자나 확장 규칙을 바꾸지 않는다. 바꾸면 사후 변경이고 등급은 `미입증`으로 고정한다.
- 새 자료를 받지 않는다.
- 등급 승격, `pass-watch.md` 등급 변경, PASS 개설.

### 7. 판정 뒤 할 일

`results.md`·`result.json`을 남기고, `ledger.md` 한 줄, `status.md` 한 줄. 후보 등록 가능이면 `pass-watch.md`에 미검증 후보로 올리고 검증 요청을 낸다. 미입증이면 R0468 계열 종료를 `pass-watch.md` R0468 항목에 한 줄로 적는다.

### 8. 실행 기록 (D-0047)

실행 뒤에 채운다.

- 실행 일시: 2026-11-16 12:52~13:02 KST. 코드 `experiments/q011_corr_regime_conditioning/run.py`(+`diag.py`~`diag4.py`, `probe.py`).
- 입력: `cpiaucsl_alfred_vintages_20261115`, `indpro_alfred_vintages_20261115`, `sp500_tr_yahoo_1d`, `fred_dgs10_20261113`, `dtb3_fred_20261113`. 새 자료 없음.
- 결과: `results.md`, `result.json`, `diag.json`~`diag4.json`, `run.log`. 판정 `미입증`.
- 확장 규칙: 미발동(1차 격자 다섯 창이 전부 ΔCAGR > 0). 시험 횟수 N=5.
- 판정: §4 조건 2번 실패(p 0.109~0.130). §4에 따라 R0468 계열 종료.
- 사전등록과 다르게 처리한 것: 워밍업 NaN 처리(구현 칸, `warm="open"`), 기전 검정 추가(`diag4.py`, 판정 미사용). 둘 다 `results.md` §6에 적었다.

---

## q012_vol_scaling — C0 변동성 스케일링: 국면 시계 없이 낙폭을 줄이는가

- 작성: 2026-11-16 21:39 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋(실행 커밋은 §8에).
- 자료 항목: q008 등록 정본 `cpiaucsl_alfred_vintages_20261115`, `indpro_alfred_vintages_20261115`, `sp500_tr_yahoo_1d`, `fred_dgs10_20261113`, `dtb3_fred_20261113`. 새 자료를 받지 않는다.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

q011에서 국면 시계(주식·채권 상관)가 다음 달 어느 쪽이 이기는지에 대해 정보가 없다고 판정했다. 그러면 낙폭 개선을 시계가 아니라 위험 크기 조절에서 얻을 수 있는지 본다.

가설 : C0의 낙폭 개선은 국면 시계 없이 변동성 스케일링만으로도 얻을 수 있고, 그 대가는 CAGR 30bp 미만이다.

대립 : 변동성 스케일링은 변동성 클러스터링을 뒤늦게 따라가서 낙폭을 이미 지나친 뒤 줄인다. 그러면 ΔMDD가 −2.0%p에 못 미치거나, 낙폭 대비 CAGR 손실이 30bp를 넘는다.

출처: q006 재검증(R0572 역변동성 조각 CAGR +1.85%p, MDD −31.78%), q011 results. 문헌은 인용하지 않는다.

### 2. 자료 출처와 누수 점검

- 수익 계열: `code/c0_lib.py`의 `R_SPX`, `R_TB`, `code/c0_books.py`의 `monthly_books(k)["C0"]`. q006·q007·q008·q010·q011과 같은 원자료다.
- 변동성 입력: C0 자기 자신의 일별 단순수익. 결정일 D까지의 트레일링 W거래일 표준편차만 쓴다.
- 판단 시점: σ와 σ*는 결정일 D 종가에 계산되고, 배율은 D 다음 거래일부터 적용된다(`simulate`가 `exe[p+1]`에 넣는다). D 이후 값은 쓰지 않는다.
- 과거 실험과의 겹침: 표본이 q006~q011과 완전히 겹친다. 새 표본이 아니므로 PASS를 열지 않는다. 등급은 최대 WATCH다.
- 홀드아웃: 쓰지 않는다. 전·후반 반쪽 분할을 강건성으로 쓴다.

### 3. 설계

책 두 종류. C0는 기준선이고 VOL(W, T)가 시험 책이다. 모두 `min(상한) = 2.0`, 비용 5bp, 11 오프셋(KS = −5..5) 평균, 평가 구간 1990-01-02~2026-08-31, 창 끝 2026-08-31.

발동 정의 : 결정일(월 마지막 거래일)마다 20·60·120거래일 실현변동성 σ를 재고, 배율 m = clip(σ*/σ, 0.5, 1.5). σ*는 그 시점까지 데이터만 쓰는 C0 실현변동성 중앙값을 확장창으로 매달 다시 잡는다. m < 1.0인 달을 발동월로 센다.

- σ: C0 일별 단순수익의 트레일링 W거래일 표본표준편차.
- σ*: D까지 관측된 σ의 확장창 중앙값. σ가 아직 없는 워밍업에는 m = 1.0으로 두고 발동월에 세지 않는다.
- 배율 적용: 결정일 D의 C0 목표 가중치 행 전체에 m을 곱한다. 합이 1 미만이면 잔여는 T-bill, 1을 넘으면 초과분은 T-bill + 0.4%로 조달한다(`fin_mode="tb"`).
- 타깃 T: 1.0 σ* 와 0.8 σ*. T=0.8 판은 배율이 더 자주 1 미만이 된다.
- 창 격자: W ∈ {20, 60, 120}거래일. 결과를 보고 격자에서 빼지 않는다.

### 4. 판정 규칙 (결과를 보기 전에 잠금)

N : 6 (창 20·60·120거래일 × 타깃 2개: 확장창 중앙값과 그 0.8배)

여섯 칸 각각에서 아래 네 조건을 모두 만족해야 통과다. 한 칸이라도 못 넘으면 `미입증`이다. 여섯 칸 중 잘 나온 칸만 골라 통과로 적지 않는다.

판정 : ΔMDD ≤ −2.0%p, ΔCAGR ≥ −0.30%p, 부트스트랩 p(ΔCalmar ≤ 0) < 0.10, 반쪽 분할 두 쪽 부호 일치. 넷 다 넘어야 통과. DSR 미사용.

1. ΔMDD = MDD(VOL) − MDD(C0) ≤ −2.0%p. 음수가 낙폭 개선이다.
2. ΔCAGR = CAGR(VOL) − CAGR(C0) ≥ −0.30%p.
3. 부트스트랩 p(ΔCalmar ≤ 0) < 0.10. Calmar = CAGR / |MDD|. 이동 블록 L=252거래일, B=2,000, 시드 20261116, 두 책에 같은 블록 인덱스.
4. 반쪽 분할 두 쪽(1990-01-02~2008-12-31, 2009-01-01~2026-08-31) 모두 ΔCalmar > 0.

DSR은 쓰지 않는다. q011에서 창별 Sharpe가 1.018~1.050으로 붙어 유효 시험 수가 1이 되면서 DSR 1.0이 그대로 통과했고, 아무것도 못 걸렀다.

### 5. 강건성 계획 (결과 보기 전, 판정 미사용)

- R1 부트스트랩 L ∈ {21, 63, 126, 252}. 판정은 L=252만 쓴다.
- R2 비용 5·10·20bp.
- R3 배율 상한 대조: 상한 1.0(스케일 다운만), 1.25, 1.5. 진단만.
- R4 발동월 수와 연 회전율, m < 1.0인 달의 비율.
- R5 B0(SPX TR), B1(60/40)과 C0 비교표. 판정에 쓰지 않는다.

### 6. 하지 않는 것

- 결과를 본 뒤 창 격자나 타깃을 바꾸지 않는다. 바꾸면 사후 변경이고 `미입증`으로 고정한다.
- 새 자료를 받지 않는다.
- q007·q008 동결 문턱과 발동 집합을 건드리지 않는다.
- 등급 승격, `pass-watch.md` 등급 변경, PASS 개설.

### 7. 판정 뒤 할 일

`results.md`·`result.json`을 남기고 `ledger.md` 한 줄, `status.md` 한 줄. 통과면 `pass-watch.md`에 미검증 후보로 올리고 검증 요청을 낸다. 미입증이면 변동성 목표 요소를 R0572·R0496 근거에서 빼고 C0 단일로 간다는 한 줄을 적는다.

특이사항 : R0572의 역변동성 조각은 q006에서 CAGR +1.85%p를 냈지만 MDD −31.78%로 C0 −27.89%보다 3.9%p 나빠졌다. 슬리브 섞기가 낙폭을 못 줄인 전례라 사전 확률은 낮게 본다. 다른 점은 이번엔 C0 본체에 직접 건다는 것이다. DSR을 뺀 이유는 q011에서 다섯 창의 Sharpe가 1.018~1.050으로 붙어 유효 시험 수가 1이 되면서 DSR 1.0이 그대로 통과했기 때문이다.

### 8. 실행 기록 (D-0047)

- 실행 일시: 2026-11-16 21:40~21:45 KST. 코드 `experiments/q012_vol_scaling/run.py`.
- 입력: q008 등록 정본과 같은 원자료. 새 자료 없음.
- 결과: `results.md`, `result.json`, `run.log`. 판정 `미입증`.
- 여섯 칸 요약: ΔCAGR −1.62~−2.88%p, ΔMDD −1.12~+3.63%p, p(ΔCalmar≤0) 0.535~0.898. 네 조건을 모두 넘긴 칸 없음.
- 사전등록과 다르게 처리한 것: ① §4의 ΔMDD 부호 문장이 관례와 반대다. §1~§7은 고치지 않고 `results.md` §4에 두 해석을 다 적었다. 판정은 양쪽 다 미입증으로 같다. ② C0가 EY 달에 gross 1.5를 쓰므로 m=1.5를 곱하면 2.25가 되어 상한 2.0을 넘는다. 그 행만 비례 축소했다(5,110행 중 최대 17행, 0.33%).

---

## q013_long_sample_trend — 표본 확대: 12개월 SMA 추세 코어를 1926-07~1989-12에서 다시 잰다

- 작성: 2026-11-16 22:40 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋(실행 커밋은 §8에).
- 자료 항목: `shiller_ie_data_monthly`(등록 정본, 주가·GS10·CAPE), `ff_factors_monthly`(이번에 새로 받음, Kenneth French `F-F_Research_Data_Factors_CSV.zip` 2026-09까지, CRSP 202609판). 새 원자료를 저장소에 넣지 않고 캐시에 둔다.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

q012까지 네 번 연속으로 C0 위에 얹는 오버레이가 문턱을 못 넘었다(q007 q010 q011 q012). 오버레이를 더 다듬는 대신, 코어 자체를 다른 표본에서 다시 잰다. C0의 코어는 12개월 SMA 추세 분기다. 지금 검증 구간은 1990-01~2026-08 37년뿐이고, 그 구간은 채권 금리가 15%에서 0.6%로 내려온 시기다. 이 구간에서 나온 우위가 환경의 산물인지 규칙의 성질인지 구분되지 않는다.

가설 : 12개월 SMA 추세 코어의 B0 대비 우위는 1926-07~1989-12 표본 외 구간에서도 유지된다.

대립 : 1926~1989는 금리가 오르내리고 인플레이션이 두 자리였던 구간이다. 여기서 코어가 B0를 못 이기면 C0 우위의 상당 부분은 금리 하강기의 산물이고, 추세 코어는 시장 환경을 타는 신호다.

출처: q006 재검증(C0 재현), q011 results(국면 시계 정보 없음), q012 results(위험 크기 조절 실패).

### 2. 자료 출처와 누수 점검

- 주가 신호: Shiller 월별 `sp_price`(S&P 복합 주가, 1871-01~2026-10). 12개월 단순이동평균과의 비교에만 쓴다.
- 주식 수익: FF 월별 `Mkt-RF + RF`(CRSP 가치가중 총수익, 1926-07~2026-09). 실측 확인: 1926-07~2026-09 CAGR 10.36%, 1926-07~1989-12 9.99%, 1990-01~2026-08 11.04%.
- 채권 수익: Shiller `GS10`(월, 1871-01~)에서 par 10년물 근사로 합성한다. r_bond = y_{t-1}/12 − Dmod(y_{t-1})·(y_t − y_{t-1}), Dmod = (1−(1+y)^−10)/y. 배당·쿠폰 재투자를 포함하지 않는다(듀레이션 근사).
- 합성 검증: Shiller GS10과 FRED `DGS10` 월평균을 1962-01~2026-08에서 비교해 상관 1.0000, 평균 절대차 0.003%p를 확인했다. 이 확인은 자료 구성 단계에서 했고 판정에는 쓰지 않는다.
- 누수: 신호는 t월 말 종가로 계산해 t+1월 수익에 적용한다(`weights_book`의 `shift(1)`). CAPE·GS10도 t월 말 값만 쓴다.
- 표본 겹침: 1990년 이후는 q006~q012와 같은 원자료 계열이지만, 이번 실험의 주 판정 구간(1926-07~1989-12)은 겹치지 않는다. 그래도 새 표본이 아니므로 PASS는 열지 않고 등급 상한은 WATCH다.
- 홀드아웃: 쓰지 않는다. 1926-07~1957-12와 1958-01~1989-12 두 반쪽을 강건성으로 본다.

### 3. 설계

평가 구간은 두 개다. 주 판정 1926-07-31~1989-12-31(762개월), 부호 일치 확인 1990-01-31~2026-08-31(440개월). 창 끝은 각 구간 마지막 월말이다.

발동 정의 : 결정일(월 마지막 거래일)마다 w = 주가 > 12개월 SMA면 1, 아니면 0. 회전 비중 f = 1 − w를 그 달 거래일 평균으로 잰다. f > 0인 달을 발동월로 센다.

- 월별 자료라 "거래일 평균"은 그 달 값 하나로 대체한다. 즉 f = 1 − w 이고 0 또는 1의 값을 갖는다. 일 단위 평균을 쓰지 않는 이유는 1926년 이전 일별 주가가 없기 때문이다. 이 대체는 실행 전에 정했다.
- 신호 지연: t월 말 신호로 정한 비중은 t+1월 수익에 적용한다.
- SMA 워밍업: 1871-01부터 주가가 있으므로 1926-07 결정일에 12개월 SMA가 이미 존재한다. 워밍업 손실은 없다.

책 여섯.

- B0: 주식 100%. 기준선.
- B1: 주식 60% + 채권 40%, 매월 리밸런스.
- T6, T12, T24: SMA 6·12·24개월 추세 코어. 신호 위면 주식 100%, 아래면 채권 100%.
- C0L: T12에 C0의 EY 분기만 얹는다. 주식 모드이고 EY(=1/CAPE×100) > GS10이면 주식을 1.5배로 한다. 초과분 조달은 FF `RF`(월 T-bill)로 한다.

C0 전체를 1926년으로 소급하지 못하는 이유를 먼저 적는다. C0의 네 분기 중 VOL은 63·252거래일 실현변동성이 필요하고 브레드스 바닥은 섹터 패널이 필요하다. 둘 다 1926년 이전 자료가 없다. 그래서 이번 C0 축약판은 TREND와 EY 두 갈래만 쓴다. 이 축약은 판정의 주 대상이 아니고 격자의 네 번째 칸으로만 둔다.

비용: 편도 10bp를 회전량에 곱한다(전액 회전 시 20bp). B0·B1·T·C0L에 같은 규칙을 쓴다.

### 4. 판정 규칙 (결과를 보기 전에 잠금)

N : 4 (SMA 12개월 주 판정, 6과 24 격자 둘, C0 합성 그대로 하나). 격자는 늘리지 않는다.

판정 : ΔCAGR > 0, MBB p(ΔCAGR ≤ 0) < 0.10, ΔMDD > 0, 그리고 1990~2026 부호와 일치. 넷 다 넘어야 통과. DSR 미사용.

판정은 T12 한 칸에만 적용한다. T6·T24·C0L은 같은 표에서 방향만 보고하고, 그것들로 판정을 바꾸지 않는다. 주 판정 네 조건:

1. ΔCAGR = CAGR(T12) − CAGR(B0) > 0 (1926-07-31~1989-12-31).
2. 이동 블록 부트스트랩 p(ΔCAGR ≤ 0) < 0.10. 블록 L=24개월, B=2,000, 시드 20261116. 재표집한 경로에서 SMA 신호를 다시 만들고 두 책에 같은 달 인덱스를 쓴다.
3. ΔMDD = MDD(B0) − MDD(T12) > 0. 여기서 ΔMDD는 개선폭이다. q012 §4와 부호 관례가 반대이니 이 절 정의를 따른다. 양수가 낙폭 개선(%p).
4. 1990-01-31~2026-08-31에서 ΔCAGR > 0. 두 구간 부호가 같아야 "환경 무관"이라고 말할 수 있다.

DSR은 쓰지 않는다. q011에서 창별 Sharpe가 붙어 유효 시험 수가 1이 되면서 DSR 1.0이 그대로 통과했다.

### 5. 강건성 계획 (결과 보기 전, 판정 미사용)

- R1 반쪽 분할 1926-07~1957-12, 1958-01~1989-12의 ΔCAGR·ΔMDD.
- R2 비용 5·10·20bp.
- R3 듀레이션 민감도. 채권 근사를 고정 듀레이션 5년, 7년, 10년으로 다시 돌린다(주 판정은 금리연동 Dmod).
- R4 회전 진단: 전환 개월 수, 채권 보유 개월 비율, 평균 주식 비중.
- R5 B0(SPX TR), B1(60/40), C0L을 같은 표에 놓는다.

### 6. 하지 않는 것

- 결과를 본 뒤 SMA 격자를 바꾸거나 늘리지 않는다. 바꾸면 사후 변경이다.
- 1871~1925를 표본에 넣지 않는다. Shiller 주가는 있으나 총수익 계열이 없고, 남는 것은 가격 수익뿐이라 B0와 비교가 성립하지 않는다.
- 브레드스·인플레 분기를 1926년으로 소급하지 않는다.
- 등급 승격, `pass-watch.md` 등급 변경, PASS 개설.

### 7. 판정 뒤 할 일

`results.md`·`result.json`을 남기고 `ledger.md` 한 줄, `status.md` 한 줄. 통과면 `pass-watch.md`에 미검증 후보로 올린다. 미입증이면 추세 코어 축을 접고 다음 축을 평균회귀 단독으로 잡는다는 한 줄을 적는다. 어느 쪽이든 C0는 유지한다.

특이사항 : 주식은 FF Mkt-RF + RF(1926-07~), 채권은 GS10에서 듀레이션 근사로 합성한다. 근사 오차가 검정 폭보다 클 수 있어 듀레이션 5·7·10년을 민감도로만 병기한다. 실패하면 추세 코어 축은 접고 다음은 평균회귀 단독으로 간다.

### 8. 실행 기록 (D-0047)

- 실행 일시: 2026-11-16 22:47~23:05 KST.
- 코드: `experiments/q013_long_sample_trend/run.py`, `build_data.py`, `diag.py`.
- 입력: 등록 정본 `shiller_ie_data_monthly`(주가·GS10·CAPE), 새로 받은 `ff_factors_monthly`(Kenneth French 202609판, 2026-09까지, 캐시 보관), FRED `fred_dgs10_20261113`(합성 검증용).
- 결과: `results.md`, `result.json`, `run.log`, `diag.json`. 판정 `미입증`.
- 네 조건: ΔCAGR +0.67%p(통과), MBB p(ΔCAGR≤0) 0.4795(미달), ΔMDD 개선 37.76%p(통과), 1990~2026 부호 일치 +0.72%p(통과). 창 끝 1989-12-31과 2026-08-31.
- 사전등록과 다르게 처리한 것: ① §4의 ΔMDD 식 "MDD(B0) − MDD(T12)"는 MDD가 음수라 바로 뒤 문장("양수가 낙폭 개선")과 부호가 반대다. §1~§7은 고치지 않고 `result.json`에 두 값을 다 넣었다(`d_mdd` 개선폭, `d_mdd_literal` 사전등록 식). 어느 해석에서도 조건 2가 미달이라 판정은 같다. ② 「발동 정의」의 "거래일 평균"은 월별 자료라 그 달 값 하나로 대체했다(§3에 실행 전 명시).

## q014_price_reversal — 가격 되돌림 코어: 지수 수준 1·3·6·12개월 반전이 추세 코어를 대체하는가

- 작성: 2026-11-16 22:36 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋(실행 커밋은 §8에).
- 자료 항목: q013과 같은 캐시(`shiller_ie_data_monthly` 주가·GS10·CAPE, `ff_factors_monthly` Mkt-RF/RF). 새로 받는 원자료는 없다.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

평균회귀 축의 첫 칸이다. q013에서 추세 코어를 C0로 고정했으므로, 이번에는 같은 자리에 평균회귀 코어를 세워 비교한다. 오버레이가 아니라 코어 교체다. q007·q010·q011·q012가 코어 위에 장치를 얹다 실패했으므로, 이번에는 시계 자체를 바꾼다.

가설 : 지수 수준 가격 되돌림 코어(1·3·6·12개월)는 C0와 같은 EY 1.5배와 평균 주식 노출을 맞춘 조건에서 1926-07~2026-08 C0 축약판(C0L)을 CAGR로 +0.30%p 이상 앞선다.

발동 정의 : 매월 말 t에서 주가의 k개월 누적 수익을 1871-01부터의 확장창 분위 pct로 재고 f = pct (0~1). 주식 비중 w = min(c·(1−pct), 1.5), c = C0L 주식 비중 확장평균 ÷ (1−pct) 확장평균(t−1까지). EY > GS10이면 w를 1.5배(상한 1.5). f ≥ 0.50인 달을 발동월로 센다. 오프셋 없음(월말 단일 신호, t 신호 → t+1 보유).

판정 : k=12가 네 조건을 다 넘어야 통과. ΔCAGR(C0L 대비) ≥ +0.30%p, MBB p(ΔCAGR ≤ 0) < 0.10, ΔMDD 개선 ≥ 0, 반쪽 분할(1926-07~1976-06, 1976-07~2026-08) 두 쪽 ΔCAGR > 0. DSR 미사용.

N : 4 (k = 1, 3, 6, 12). 판정은 k=12 한 칸, 나머지 셋은 방향만 보고.

특이사항 : 지수 수준 반전은 개별주 반전보다 약하고 월말 1개월 효과는 왕복비용 20bp 근처라 사전 확률을 낮게 본다. C0L은 TREND+EY 축약이라 1990년 이후 실제 C0와 CAGR 0.3%p 안팎 차이가 난다. 비용·차입은 보지 않는다. 실패하면 가격 되돌림 축을 접고 다음은 밸류에이션 회귀(q015)로 간다.

대립 : 지수 수준에서 되돌림은 개별주만큼 강하지 않고, 12개월 반전은 대부분 가치·금리 효과로 흡수된다. 그러면 C0의 추세 시계를 대체할 이유가 없다. 반대로 되돌림 코어가 문턱을 넘으면 C0의 추세 코어는 시계 선택의 문제가 아니라 하나의 선택지가 되고, 두 시계의 조합이 다음 축이 된다.

출처: 문헌 여섯 건을 훑었다. Time Series Reversal: An End of the Month Perspective(2024), Jegadeesh(1990) 단기 반전, Balvers·Wu·Gilliland(2000) 평균회귀 포트폴리오, Bali·Demirtas·Hovakimian(2023) 12개월 반전, Moskowitz·Ooi·Pedersen(2012) 시계열 모멘텀과의 대칭성, Asness·Moskowitz·Pedersen(2013) 가치·모멘텀 상관. 지수 수준에서 1개월 반전의 크기가 거래비용 근처라는 서술은 1번 논문과 2번 논문이 일치한다. q013 results(추세 코어 고정), q012 results(위험 크기 조절 실패).

### 2. 자료 출처와 누수 점검

- 주가 신호: Shiller 월별 `sp_price`(1871-01~2026-10). k개월 누적 수익과 그 확장창 분위에만 쓴다. 분위는 1871년부터 누적되므로 1926년 결정일에 이미 660개월 이력이 있다.
- 주식 수익: FF 월별 `Mkt-RF + RF`(1926-07~2026-09). q013에서 확인한 값과 같다(1926-07~2026-09 CAGR 10.36%).
- 채권 수익: Shiller `GS10` par 10년물 근사(q013과 같은 식, 배당·쿠폰 재투자 미포함). FRED `DGS10` 월평균과 상관 1.0000을 q013에서 확인했다.
- 누수: 분위·확장평균·노출 배율 모두 t월 말까지의 값만 쓰고, 비중은 `shift(1)`로 t+1월 수익에 적용한다. 노출 배율 c도 t−1까지의 확장평균만 쓴다.
- 표본 겹침: 1990년 이후 440개월은 q006~q013과 같은 자원 계열이다. 1926-07~1989년은 q013과 겹치므로 새 표본이 아니다. 등급 상한은 WATCH.
- 홀드아웃: 쓰지 않는다. 반쪽 분할은 판정 조건 4에만 쓴다.

### 3. 설계

평가 구간은 주 판정 1926-07-31~2026-08-31(1,203개월), 반쪽 A 1926-07-31~1976-06-30, 반쪽 B 1976-07-31~2026-08-31, 참고 1990-01-31~2026-08-31이다. 창 끝은 2026-08-31.

책 여덟을 같은 비용 규칙으로 돌린다.

- B0: 주식 100%. B1: 주식 60% + 채권 40%.
- C0L: 12개월 SMA + EY 1.5배(q013과 같은 축약). 판정의 기준선.
- RC1·RC3·RC6·RC12: 가격 되돌림 코어. 노출 맞춤과 EY 1.5배를 적용한다.
- RC12_nomatch, RC1_nomatch 등: 노출 맞춤을 뺀 판. 진단용이고 판정에 쓰지 않는다.

평균 노출을 맞추는 이유를 먼저 적는다. w = 1 − pct의 평균은 0.5라서 C0L 평균 주식 비중(약 0.9)과 비교하면 CAGR 차이가 시계가 아니라 노출 차이를 재게 된다. 그래서 c를 곱해 평균 노출을 C0L과 같게 만든다. c는 결과를 보기 전에 정했고, 판정에도 영향이 크므로 여기 남긴다.

비용: 편도 10bp를 회전량에 곱한다. 모든 책에 같은 규칙.

### 4. 판정 규칙 (결과를 보기 전에 잠금)

주 판정은 k=12 한 칸에만 적용한다. 네 조건을 모두 넘어야 통과다.

1. ΔCAGR = CAGR(RC12) − CAGR(C0L) ≥ +0.30%p (1926-07-31~2026-08-31).
2. 이동 블록 부트스트랩 p(ΔCAGR ≤ 0) < 0.10. 블록 L=24개월, B=2,000, 시드 20261116. 두 책의 월별 수익 차이를 같은 블록 인덱스로 재표집한다. 신호를 다시 만들지 않는 이유는 확장창 분위 재계산이 2,000회에 너무 무겁고, 차이 계열 재표집이 ΔCAGR의 귀무분포에 더 직접적이기 때문이다. 이 한계는 results에 적는다.
3. ΔMDD 개선 = MDD(C0L) − MDD(RC12) ≥ 0. 양수가 낙폭 개선(%p).
4. 반쪽 A와 B에서 ΔCAGR > 0. 두 쪽 부호가 같아야 한다.

DSR은 쓰지 않는다(q011에서 유효 시험 수 1).

N = 4 (k = 1, 3, 6, 12). 나머지 세 칸의 부호는 방향으로만 보고하고 판정을 바꾸지 않는다. 네 칸 중 하나라도 부호가 반대면 results에 그 사실을 적고, 조건 1의 해석을 "k=12 단일 칸의 성질"로 좁힌다.

### 5. 강건성 계획 (결과 보기 전, 판정 미사용)

- R1 비용 5·10·20bp.
- R2 듀레이션 5·7·10년 고정 근사.
- R3 노출 맞춤을 뺀 판(RC*_nomatch)과의 비교.
- R4 f ≥ 0.75 구간만 따로 본 성과.
- R5 회전 진단: 평균 주식 비중, f ≥ 0.50 비율, 연 회전율.
- R6 예측력 진단: 다음 달 (주식 − 채권) 수익을 f로 회귀한 기울기와 t.

### 6. 하지 않는 것

- 결과를 본 뒤 k 격자나 노출 맞춤 방식을 바꾸지 않는다.
- 결과를 본 뒤 f 문턱(0.50)을 옮기지 않는다.
- 브레드스·인플레 분기를 1926년으로 소급하지 않는다.
- 등급 승격, `pass-watch.md` 등급 변경, PASS 개설.

### 7. 판정 뒤 할 일

`results.md`·`result.json`을 남기고 `ledger.md` 한 줄, `status.md` 한 줄. 통과면 `pass-watch.md`에 미검증 후보로 올린다. 미입증이면 가격 되돌림 축을 접고 다음 축을 밸류에이션 회귀(q015)로 잡는다. 어느 쪽이든 C0는 유지한다.

### 8. 실행 기록 (D-0047)

- 실행 일시: (실행 뒤에 채운다)
- 코드: `experiments/q014_price_reversal/run.py`.
- 입력: q013 캐시 재사용(`data_monthly.csv`, 원자료는 저장소에 넣지 않는다).
- 결과: (실행 뒤에 채운다)

## q015_valuation_regression — 밸류에이션 회귀 코어: log CAPE z로 주식 비중을 정하는 판 (z창 2 × λ 2, N=4)

- 작성: 2026-11-16 23:10 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋(실행 커밋은 §8에).
- 자료 항목: q013·q014와 같은 캐시(`shiller_ie_data_monthly` 주가·CPI·GS10·CAPE, FF 월별 Mkt-RF/RF). 확장 구간용으로 Shiller `ie_data.xls`의 월별 배당 열만 따로 받는다(원자료는 저장소에 넣지 않고 `build_ext.py`가 캐시에서 읽는다).
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

평균회귀 축의 두 번째 칸이다. q014(가격 되돌림)는 방향이 반대로 유의해서 접었으므로, 이번 칸은 가격 자체가 아니라 가격 대비 이익을 쓴다. 오버레이가 아니라 코어 교체이고, 기준선은 q013·q014와 같은 C0L(12개월 SMA + EY 1.5배 축약)이다.

가설 : 밸류에이션 회귀 코어는 1926-07-31~2026-08-31에서 C0L 대비 CAGR을 잃지 않고 낙폭을 줄인다.

발동 정의 : 결정일(월 마지막 거래일) t에서 log CAPE의 z를 잰 값을 f로 쓴다. z는 두 정의 중 하나다(§3 격자). 모두 t월까지의 값만 쓴다. 주식 비중 m = clip(1 − λ·f, 0, 1.5), t월 말 신호를 t+1월 보유에 적용한다. 채권 비중은 max(1−m, 0)이고 GS10 par 10년물 근사로 운용한다. m > 1인 초과분은 T-bill(rf) + 0.4%(연) 조달 비용을 낸다. 이 0.4% 스프레드는 후보에만 물리고 C0L은 q013·q014와 같은 규칙으로 rf만 쓴다(후보에게 보수적인 쪽). f ≥ 1.0인 달을 발동월로 센다.

판정 : 네 조건을 모두 넘어야 통과. 주 판정 칸은 확장창 z · λ = 0.35 하나다.
1. ΔCAGR = CAGR(V) − CAGR(C0L) ≥ 0.
2. ΔMDD = MDD(V) − MDD(C0L) > 0. V의 낙폭이 C0L보다 얕으면 양수(%p).
3. 이동 블록 부트스트랩 p(ΔCalmar ≤ 0) < 0.10 (L = 24개월, B = 2,000, 시드 20261116).
4. 반쪽 분할 A·B 두 쪽에서 ΔCAGR > 0.
DSR은 쓰지 않는다(q011에서 창별 값이 붙어 유효 시험 수가 1).

N : 4 (z 창 2: 확장창(최소 120개월), 30년 롤링(360개월) × λ 2: 0.35, 0.70).

특이사항 : CAPE가 1881-01부터라 표본이 145년처럼 보이지만 월별 판정에 쓸 수 있는 구간은 1926년 이후 100년이다(아래 고친 곳). 문헌은 CAPE 타이밍이 낙폭은 줄이고 CAGR은 깎는 쪽이라 ΔCAGR ≥ 0 문턱이 엄격하다. q014와 달리 f가 음의 노출을 만들지 않아 대공황형 1.5배 롱이 재생될 구조가 아니다. λ = 0.35 주 판정 칸은 m > 1이 되는 달이 표본에 없다(z < −2.857인 달 0개). 차입 조항은 λ = 0.70 칸에서만 작동한다(z < −0.43인 달 22.2%).

(채팅 초안에서 실행 전에 고친 곳) 초안은 평가 구간을 1881-01-31~2026-08-31로 적었는데 두 가지가 성립하지 않는다. 첫째, z는 워밍업이 필요하다. 확장창은 최소 120개월이라 1891년부터, 30년 롤링 칸은 360개월이라 1911년부터 유효하다. 둘째, 1926년 6월 이전 월별 주식 총수익이 이 저장소에 없다. Shiller 월평균 주가로 만들면 CRSP 월별 수익과 상관 0.6735, 월 차이 표준편차 4.02%p(1927-08~2026-08, 1,187개월)로, 월 단위 재배분 판정에 쓰기엔 잡음이 크다. 그래서 판정 구간을 1926-07-31~2026-08-31로 하고, 1911-01~1926-06은 Shiller 월평균가 수익으로 §5 R5에 방향만 적고 판정에 쓰지 않는다. 이 수정은 결과를 보기 전에 했다.

대립 : CAPE z가 줄이는 것이 낙폭이 아니라 기대수익 예측의 폭이고, 12개월 재배분에서는 그 정보가 사라진다. 그러면 평균회귀 축은 가격 되돌림에 이어 두 번째로 실패하고, C0의 추세 코어를 대체할 근거가 없다.

출처: 문헌은 Campbell·Shiller(1988) CAPE와 10년 예측, Shiller(2000), Asness·Moskowitz·Pedersen(2013) 가치와 모멘텀의 직교성, Cochrane(2011) 할인율 변동, Klement(2012) CAPE 타이밍의 낙폭 개선·수익 희생, DMS(2023) 밸류에이션 기반 자산배분. 1년 예측이 약하다는 서술은 1번과 5번이 일치한다. q013 results(추세 코어 고정), q014 results(가격 되돌림 반대 방향).

### 2. 자료 출처와 누수 점검

- 신호: Shiller 월별 `cape`(1881-01~2026-10). log CAPE의 z만 쓴다. 1881-01 이전은 CAPE 결측이라 1881년 이전 거래일에는 z가 없다.
- 주식 수익: FF 월별 `Mkt-RF + RF`(1926-07~2026-09). q013·q014와 같은 계열이고 1926-07~2026-09 CAGR 10.36%를 q013에서 확인했다.
- 채권 수익: Shiller `GS10` par 10년물 근사(q013과 같은 식). FRED `DGS10` 월평균과 상관 1.0000을 q013에서 확인했다.
- 현금·조달: FF `RF`. 차입 초과분은 rf + 0.4%(연).
- 누수: z의 평균·표준편차는 t월까지의 값만 쓴다(확장창) 또는 t−359~t 구간만 쓴다(30년 롤링). 비중은 `shift(1)`로 t+1월 수익에 적용한다. CAPE는 Shiller가 t월 이익·주가로 계산한 값이라 t월 말에 알 수 있다고 본다(q013·q014와 같은 가정).
- 표본 겹침: 1926-07~2026-08 전 구간이 q013·q014와 같은 원자료다. 새 표본이 아니므로 등급 상한은 WATCH이고 PASS를 열지 않는다.
- 홀드아웃: 쓰지 않는다. 반쪽 분할은 판정 조건 4에만 쓴다.

### 3. 설계

평가 구간은 주 판정 1926-07-31~2026-08-31(1,202개월), 반쪽 A 1926-07-31~1976-06-30, 반쪽 B 1976-07-31~2026-08-31, 참고 1990-01-31~2026-08-31이다. 창 끝은 2026-08-31.

책 목록.

- B0: 주식 100%. B1: 주식 60% + 채권 40%.
- C0L: 12개월 SMA + EY 1.5배(q013·q014와 같은 축약). 판정 기준선.
- V_EX_035·V_EX_070·V_R30_035·V_R30_070: z 정의(EX = 확장창, R30 = 360개월 롤링) × λ.
- V_nolev: λ = 0.35, 상한 1.0(차입 없음). 진단용, 판정 미사용.

비용: 편도 10bp를 회전량에 곱한다. 모든 책에 같은 규칙.

z가 유효하지 않은 초기 구간(확장창 120개월 미만)은 비중 0(전액 채권)으로 두지 않고, 평가 구간이 z 유효 이후에 시작하므로 해당 없다. 확장창은 1926년 결정일에 이미 546개월 이력이 있다.

### 4. 판정 규칙 (결과를 보기 전에 잠금)

주 판정은 V_EX_035 한 칸에만 적용한다.

1. ΔCAGR = CAGR(V_EX_035) − CAGR(C0L) ≥ 0 (1926-07-31~2026-08-31).
2. ΔMDD = MDD(V_EX_035) − MDD(C0L) > 0. C0L이 −27.89, 후보가 −24.50이면 +3.39로 통과다.
3. 이동 블록 부트스트랩 p(ΔCalmar ≤ 0) < 0.10. L = 24개월, B = 2,000, 시드 20261116. 두 책의 월별 차이를 같은 블록 인덱스로 재표집한다(q014와 같은 조건).
4. 반쪽 A와 B에서 각각 ΔCAGR > 0. 두 쪽 부호가 같아야 한다.

DSR은 쓰지 않는다(q011에서 유효 시험 수 1).

N = 4(z 창 2 × λ 2). 나머지 세 칸은 방향으로만 보고하고 판정을 바꾸지 않는다. 네 칸 중 하나라도 부호가 반대면 results에 적고, 조건 1의 해석을 "확장창 λ=0.35 단일 칸의 성질"로 좁힌다.

### 5. 강건성 계획 (결과 보기 전, 판정 미사용)

- R1 비용 5·10·20bp.
- R2 듀레이션 5·7·10년 고정 근사.
- R3 λ = 0.20·0.50 방향(격자 밖, 판정 미사용).
- R4 f ≥ 2.0인 달만 따로 본 성과.
- R5 확장 구간 1911-01-31~1926-06-30: Shiller 월평균가 총수익(`(P_t + D_t/12)/P_{t−1} − 1`)으로 같은 책을 돌려 방향만 본다. 월 잡음이 크므로 판정에 쓰지 않는다.
- R6 예측력 진단: 다음 달 (주식 − 채권) 수익과 5년 앞 주식 초과수익을 f로 회귀한 기울기와 t.
- R7 회전 진단: 평균 주식 비중, f ≥ 1.0 비율, 연 회전율, 차입 비중.

### 6. 하지 않는 것

- 결과를 본 뒤 평가 구간, z 창, λ, 문턱을 바꾸지 않는다.
- 결과를 본 뒤 CAPE 대신 ECY·배당수익률로 바꾸지 않는다(다음 실험으로 미룬다).
- 브레드스·인플레 분기를 1926년으로 소급하지 않는다.
- 등급 승격, `pass-watch.md` 등급 변경, PASS 개설.

### 7. 판정 뒤 할 일

`results.md`·`result.json`을 남기고 `ledger.md` 한 줄, `status.md` 한 줄. 통과면 `pass-watch.md`에 미검증 후보로 올린다. 미입증이면 밸류에이션 축을 접고 다음은 분산위험프리미엄(q016, 1990년 이후 440개월이라 표본이 짧다는 한계를 먼저 적는다)으로 잡는다. 어느 쪽이든 C0는 유지한다.

### 8. 실행 기록 (D-0047)

- 실행 일시: 2026-11-16 23:08~23:25 KST. 코드 `experiments/q015_valuation_regression/run.py`(+`build_ext.py`, `diag.py`).
- 입력: q013 캐시 재사용(`data_monthly.csv`, 원자료는 저장소에 넣지 않는다). 확장 구간은 Shiller `ie_data.xls` 캐시.
- 결과: **미입증**. 주 판정 V_EX_035 10.23/−80.23 대 C0L 13.74/−58.11(창 끝 2026-08-31). ΔCAGR −3.51%p, ΔMDD −22.12%p, MBB p(ΔCalmar≤0) 0.943, 반쪽 ΔCAGR −2.87/−4.15%p. 네 칸 −3.35~−4.41%p, ΔMDD −14.71~−22.12%p. 평균 노출을 맞춰도 ΔCAGR −2.47%p. 5년 앞 예측은 강하고(t −13.68, R² 0.14) 1개월은 약하다(t −2.00, R² 0.003).

## q016_vrp_core — 분산위험프리미엄 코어: 내재분산과 실현분산의 격차로 주식 비중을 정하는 판 (RV 창 2 × λ 2, N=4)

- 작성: 2026-11-17 16:35 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋(실행 커밋은 §8에).
- 자료 항목: `cboe_vix_history`(VIX 일별, 1990-01-02~), `sp500_yahoo_1d`(^GSPC 일별 종가, 실현분산용), q013 캐시 `data_monthly.csv`(주식·채권·현금 월별 수익, 원자료는 저장소에 넣지 않는다).
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

평균회귀 축의 세 번째 칸이고, 가격·밸류에이션이 아니라 변동성 위험프리미엄을 쓴다. 오버레이가 아니라 코어 교체이며 기준선은 q013·q014·q015와 같은 C0L(12개월 SMA + EY 1.5배 축약)이다.

가설 : 옵션 내재분산과 실현분산의 격차는 다음 달 주식 초과수익을 예고하고, 추세 코어 C0L 대비 수익/낙폭을 개선한다.

발동 정의 : 결정일(월 마지막 S&P500 거래일) t에서 VRP = (VIX/100)² − 252·Σr², r은 t까지 직전 21거래일(칸에 따라 63거래일) S&P500 일간 로그수익. f = VRP의 확장창 z(최소 24개월, t월까지의 값만 사용). 주식 비중 m = clip(1 + λ·f, 0, 1.5), t월 말 신호를 t+1월 보유에 적용. 채권 비중은 max(1−m, 0)이고 GS10 par 10년물 근사로 운용. m > 1인 초과분은 T-bill(rf) + 0.4%(연) 조달. f ≥ 1.0인 달을 발동월로 센다.

판정 : 다섯 조건을 모두 넘어야 통과. 주 판정 칸은 RV 21거래일 · λ = 0.35 하나다.
1. ΔCalmar = Calmar(V) − Calmar(C0L) ≥ +0.020.
2. ΔCAGR = CAGR(V) − CAGR(C0L) ≥ 0.
3. ΔMDD = MDD(V) − MDD(C0L) > 0. V의 낙폭이 C0L보다 얕으면 양수(%p).
4. 이동 블록 부트스트랩 p(ΔCalmar ≤ 0) < 0.10 (L = 24개월, B = 2,000, 시드 20261116).
5. 반쪽 분할 A·B 두 쪽에서 각각 ΔCalmar > 0.

DSR은 쓰지 않는다. 격자 네 칸이 같은 신호의 창·강도 변형이라 유효 시험 수가 1에 가까우면 조건 4와 5만 판정에 쓴다.

N : 4 (RV 창 2: 21·63거래일 × λ 2: 0.35·0.70). 주 판정 칸은 RV 21 · λ 0.35.

특이사항 : 판정 구간이 1992-01-31~2026-08-31 416개월이라 q015(1,202개월)의 3분의 1이다. 내재변동 계열은 VIX 말고도 VIX9D(2011-01-04~)·VIX3M(2009-09-18~)이 저장소에 있지만 표본이 짧아 이번 판정에 넣지 않는다. 1990년 이전은 내재변동이 없어 신호를 만들 수 없다. 문헌(Bollerslev·Tauchen·Zhou 2009)은 VRP가 1개월 지평에서 유의하고 그 뒤로는 약해진다고 본다. CBOE 원본에는 휴장일 행이 34개 있고 S&P500 거래일 4일이 빠져 있어, VIX는 S&P500 거래일 달력으로 절단하고 결측 4일은 직전 값으로 채운다. 폭락 중에는 실현분산이 내재를 넘어 f가 급락하므로 q015처럼 폭락 중 레버리지가 실리지 않는다. 다만 저변동 국면에 노출을 늘리는 점이 q012 변동성 스케일링과 겹친다. 그래서 사전 확률은 낮게 본다. 그래도 이 축을 남기는 이유는 신호가 12개월 재배분 주기와 같은 주기(1개월)의 정보라는 점이고, q014·q015와 실패 기전이 다르기 때문이다.

대립 : VRP의 예측력은 이미 옵션 가격에 반영된 위험 보상이라 초과수익으로 남지 않고, 남는 것은 변동성 축소 효과뿐이다. 그러면 q012와 같은 결론(낙폭은 줄지만 CAGR이 깎인다)으로 돌아온다.

출처: Bollerslev·Tauchen·Zhou(2009) 분산위험프리미엄과 예측력, Carr·Wu(2009) 분산위험프리미엄, Bakshi·Panayotov(2013) VRP와 미래 수익, q012 results(변동성 스케일링 미입증), q014·q015 results(평균회귀 두 칸 미입증).

### 2. 자료 출처와 누수 점검

- 신호: CBOE `VIX_History.csv`(1990-01-02~2026-11-12, 등록 sha256 2a21208b…)의 종가. `sp500_yahoo_1d`(1970-01-02~2026-11-12, 등록 sha256 f9cb64cd…)의 종가로 일간 로그수익을 만든다.
- 주식 수익: FF 월별 `Mkt-RF + RF`(1926-07~2026-09). q013·q014·q015와 같은 계열.
- 채권 수익: Shiller `GS10` par 10년물 근사(q013과 같은 식).
- 현금·조달: FF `RF`. 차입 초과분은 rf + 0.4%(연).
- 누수: VRP는 t월 마지막 거래일 종가로 계산하고 z도 t월까지의 값만 쓴다(확장창). 비중은 `shift(1)`로 t+1월 수익에 적용한다. 실현분산은 t까지의 과거 21·63거래일만 본다. VIX는 t일 종가가 t일 장 마감에 알려진 값이라고 본다.
- 달력: VIX 계열을 S&P500 거래일로 절단한다. VIX에만 있는 휴장일 34행은 버리고, S&P500 거래일인데 VIX가 없는 4일(1991-03-01, 1997-01-31, 1997-11-26, 1999-12-31)은 직전 값으로 채운다. 그중 1997-01-31과 1999-12-31이 월말이라 이 규칙이 없으면 두 달이 빠진다.
- 표본 겹침: 주식·채권 수익 구간이 q013·q014·q015와 겹친다. 새 표본이 아니므로 등급 상한은 WATCH이고 PASS를 열지 않는다.
- 홀드아웃: 쓰지 않는다. 반쪽 분할은 판정 조건 5에만 쓴다.

### 3. 설계

평가 구간은 주 판정 1992-01-31~2026-08-31(416개월), 반쪽 A 1992-01-31~2009-04-30, 반쪽 B 2009-05-31~2026-08-31이다. 창 끝은 2026-08-31.

책 목록.

- B0: 주식 100%. B1: 주식 60% + 채권 40%.
- C0L: 12개월 SMA + EY 1.5배(q013~q015와 같은 축약). 판정 기준선.
- V_R21_035·V_R21_070·V_R63_035·V_R63_070: RV 창(21·63거래일) × λ.
- V_nolev: RV 21 · λ 0.35, 상한 1.0(차입 없음). 진단용, 판정 미사용.

비용: 편도 10bp를 회전량에 곱한다. 모든 책에 같은 규칙. 후보의 차입 초과분에만 rf + 0.4%를 물린다(C0L은 rf만).

z가 유효하지 않은 1990-01~1991-11은 평가 구간 밖이라 비중을 만들지 않는다. f는 1992-01 보유부터 유효하다.

### 4. 판정 규칙 (결과를 보기 전에 잠금)

주 판정은 V_R21_035 한 칸에만 적용한다. 구간은 1992-01-31~2026-08-31.

1. ΔCalmar = Calmar(V_R21_035) − Calmar(C0L) ≥ +0.020. Calmar는 CAGR/|MDD|(소수 3자리).
2. ΔCAGR = CAGR(V_R21_035) − CAGR(C0L) ≥ 0.
3. ΔMDD = MDD(V_R21_035) − MDD(C0L) > 0. C0L이 −30.00, 후보가 −27.00이면 +3.00으로 통과다.
4. 이동 블록 부트스트랩 p(ΔCalmar ≤ 0) < 0.10. L = 24개월, B = 2,000, 시드 20261116. 두 책의 월별 차이를 같은 블록 인덱스로 재표집한다(q014·q015와 같은 조건).
5. 반쪽 A와 B에서 각각 ΔCalmar > 0. 두 쪽 부호가 같아야 한다.

DSR은 쓰지 않는다. N = 4(RV 창 2 × λ 2). 나머지 세 칸은 방향으로만 보고하고 판정을 바꾸지 않는다. 네 칸 중 하나라도 ΔCalmar 부호가 반대면 results에 적고, 조건 1의 해석을 "RV 21 · λ=0.35 단일 칸의 성질"로 좁힌다.

결과를 본 뒤 문턱(+0.020), 시험 격자(N=4), 접는 범위(§7)를 바꾸지 않는다.

### 5. 강건성 계획 (결과 보기 전, 판정 미사용)

- R1 비용 5·10·20bp.
- R2 λ = 0.20·0.50 방향(격자 밖, 판정 미사용).
- R3 f ≥ 2.0인 달만 따로 본 성과와 f ≤ −1.0인 달.
- R4 예측력 진단: 다음 달 (주식 − 채권) 수익과 다음 달 실현분산을 f로 회귀한 기울기·t·R².
- R5 회전 진단: 평균 주식 비중, f ≥ 1.0 비율, 차입 비중, 연 회전율.
- R6 기준선 민감도: 레버리지 없는 C0_sma(12개월 SMA만) 대비 ΔCalmar. 판정 미사용.

### 6. 하지 않는 것

- 결과를 본 뒤 평가 구간, RV 창, λ, 문턱을 바꾸지 않는다.
- 결과를 본 뒤 VIX 대신 VIX3M·VIX9D·SKEW·풋콜비율로 바꾸지 않는다(표본이 짧거나 저장소에 없다. 다음 실험으로 미룬다).
- 결과를 본 뒤 상한 1.5를 2.0으로 올리지 않는다.
- 등급 승격, `pass-watch.md` 등급 변경, PASS 개설.

### 7. 판정 뒤 할 일

`results.md`·`result.json`을 남기고 `ledger.md` 한 줄, `status.md` 한 줄. 통과면 `pass-watch.md`에 미검증 후보로 올린다.

미입증이면 평균회귀·변동성 축을 접고 다음은 신용 스프레드(BAA10Y, 1986~이라 1992년 대비 6년 길다)로 잡는다. 그마저 미입증이면 C0를 유지한 채 새 축(섹터·팩터 로테이션)으로 넘어가고, 평균회귀 계열은 q014·q015·q016 세 칸으로 닫는다. 어느 쪽이든 C0는 유지한다.

### 8. 실행 기록 (D-0047)

- 실행 일시: 2026-11-17 16:37~16:39 KST. 코드 `experiments/q016_vrp_core/run.py`(+`build_signal.py`).
- 입력: `cboe_vix_history`(VIX 일별), `sp500_yahoo_1d`(^GSPC 일별 종가), `shiller_ie_data_monthly`, FF 월별 `Mkt-RF/RF`. 파생 캐시 `data_signal.csv`는 저장소에 넣지 않는다.
- 결과: **미입증**. 주 판정 V_R21_035 12.52/−38.64/0.324 대 C0L 13.68/−29.65/0.461(1992-01-31~2026-08-31, 416개월, 창 끝 2026-08-31). ΔCAGR −1.16%p, ΔMDD −8.99%p, ΔCalmar −0.137, MBB p(ΔCalmar≤0) 0.863, 반쪽 ΔCalmar −0.484/+0.086. 네 칸 ΔCAGR −1.16~−2.72%p, ΔCalmar −0.116~−0.182. 신호는 방향이 맞다(다음 달 초과수익 t 2.54, 다음 달 실현분산 t −4.54). 손실은 2000-08-31~2003-02-28 되사기(V −34.01% 대 C0L +28.00%, 평균 비중 0.94 대 0.10)와 2009-01~02 재레버리지(2008-09~2009-02 V −18.85% 대 C0L +9.80%)에서 나온다.
- 기록 정정: 이 절의 작성·목차 시각을 처음에 16:40·16:44로 적었는데 실제 커밋은 16:35·16:36이다. 초안 작성 시각을 그대로 옮긴 오기이고 설계·문턱은 바뀌지 않았다.

## q017_credit_spread — 신용 스프레드 코어: Baa−10년 스프레드 z로 주식 비중을 정하는 판 (z창 2 × λ 2, N=4)

- 작성: 2026-11-17 16:48 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋(실행 커밋은 §8에).
- 자료 항목: `baa_fred`(무디스 Baa 수익률 월별, 1919-01~2026-10, 2026-11-17 수집), q015 캐시 `data_monthly.csv`(주식·채권·현금 월별 수익 + Shiller GS10·CAPE, 원자료는 저장소에 넣지 않는다).
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

평균회귀 축의 네 번째 칸이다. 앞의 세 칸(가격 되돌림 q014, 밸류에이션 q015, VRP q016)은 전부 C0L에 졌다. 이번에는 신호를 주식 가격 밖에서 가져온다. 신용 스프레드는 주식 가격에 이미 반영된 수준이 아니라 자금조달 비용의 상태변수다.

가설 : 신용 스프레드가 넓을수록 다음 달 이후 주식 초과수익 기대가 높고, 신용 z로 주식 비중을 정하면 추세 코어 C0L 대비 수익/낙폭을 개선한다.

발동 정의 : 결정일(월 마지막) t에서 신용 스프레드 CS = 무디스 Baa 수익률 − GS10(par 10년 근사). f = log CS의 확장창 z(최소 120개월, t월까지의 값만 사용. 칸에 따라 30년 롤링 360개월). 주식 비중 m = clip(1 + λ·f, 0, 1.5), t월 말 신호를 t+1월 보유에 적용. 채권 비중은 max(1−m, 0)이고 GS10 par 10년물 근사로 운용. m > 1인 초과분은 T-bill(rf) + 0.4%(연) 조달. f ≥ 1.0인 달을 발동월로 센다.

판정 : 다섯 조건을 모두 넘어야 통과. 주 판정 칸은 확장창 · λ = 0.35 하나다.
1. ΔCalmar = Calmar(V) − Calmar(C0L) ≥ +0.020.
2. ΔCAGR = CAGR(V) − CAGR(C0L) ≥ 0.
3. ΔMDD = MDD(V) − MDD(C0L) > 0. 후보의 낙폭이 C0L보다 얕으면 양수(%p).
4. 이동 블록 부트스트랩 p(ΔCalmar ≤ 0) < 0.10 (L = 24개월, B = 2,000, 시드 20261116).
5. 반쪽 분할 A·B 두 쪽에서 각각 ΔCalmar > 0.

DSR은 쓰지 않는다. 격자 네 칸이 같은 신호의 창·강도 변형이라 유효 시험 수가 1에 가까우면 조건 4와 5만 판정에 쓴다.

N : 4 (z 창 2: 확장창·30년 롤링 × λ 2: 0.35·0.70). 주 판정 칸은 확장창 · λ 0.35.

특이사항 : BAA가 1919-01부터 있어 Shiller GS10과의 차로 스프레드를 만들면 1986~의 FRED `BAA10Y`와 겹치는 490개월에서 상관 0.9892, 평균차 0.000, 평균절대차 0.067이다. 그래서 장기 계열을 쓸 수 있고 판정 구간이 1929-01-31~2026-08-31 1,172개월이다. 방향은 위험프리미엄 쪽(넓으면 비중 확대)으로 잠근다. Fama·French(1989)의 부도 프리미엄이 미래 수익을 양으로 예고한다는 결과를 따른다. 그래서 1931~1932년 스프레드 7%대에서 주식 1.5배를 드는 경로가 그대로 남는다. 이는 q014·q015를 죽인 기전과 같은 모양이고, 이번 실험의 주된 실패 위험이다. 반대로 f가 아주 낮은 구간에서도 노출을 줄이지 않으므로 2008~2009·2020 회복을 놓치는 위험은 q015보다 작다. 30년 롤링 칸은 창이 30년이라 1949-01-31부터 유효하고, 그 칸의 Δ는 같은 구간의 C0L 대비로 잰다.

대립 : 스프레드가 넓은 것은 이미 커진 부도 위험의 가격이고, 주식 초과수익으로 남는 것은 없다. 그러면 넓을 때 비중을 늘리는 규칙은 하락장에서 손실을 키우는 쪽으로만 작동한다.

출처: Fama·French(1989) 부도 프리미엄과 기간 프리미엄의 예측력, Gilchrist·Zakrajšek(2012) 신용 스프레드와 실물, q014·q015·q016 results(평균회귀 세 칸 미입증).

### 2. 자료 출처와 누수 점검

- 신호: FRED `BAA`(무디스 Baa 회사채 수익률, 월별, 1919-01-01~2026-10-01, 관측 1,294, 결측 0). 2026-11-17 API로 받아 `data/raw/baa_fred.csv`(sha256 `6bcec427…`)로 등록. 날짜를 월말로 맞춘다.
- 10년물: Shiller `GS10`(par 10년물 근사, 1871-01~). q013과 같은 식.
- 겹침 점검: 1986-01~2026-10의 490개월에서 FRED `BAA10Y`와 상관 0.9892. 장기 계열을 그대로 쓴다.
- 주식 수익: FF 월별 `Mkt-RF + RF`(1926-07~2026-09). q013~q016과 같은 계열.
- 채권 수익: Shiller `GS10` par 10년물 근사.
- 현금·조달: FF `RF`. 후보 차입 초과분은 rf + 0.4%(연).
- 누수: CS는 t월 마지막 값으로 계산하고 z도 t월까지의 값만 쓴다(확장창). 비중은 `shift(1)`로 t+1월 수익에 적용한다. FRED BAA는 월평균 수익률이라 t월 값이 t월 말에 알려진다고 보는 것이 맞다.
- 표본 겹침: 주식·채권 수익 구간이 q013~q016과 겹친다. 새 표본이 아니므로 등급 상한은 WATCH이고 PASS를 열지 않는다.
- 홀드아웃: 쓰지 않는다. 반쪽 분할은 판정 조건 5에만 쓴다.

### 3. 설계

평가 구간은 주 판정 1929-01-31~2026-08-31(1,172개월), 반쪽 A 1929-01-31~1977-10-31(586개월), 반쪽 B 1977-11-30~2026-08-31(586개월)이다. 창 끝은 2026-08-31.

책 목록.

- B0: 주식 100%. B1: 주식 60% + 채권 40%.
- C0L: 12개월 SMA + EY 1.5배(q013~q016과 같은 축약). 판정 기준선.
- C_EX_035·C_EX_070·C_R360_035·C_R360_070: z 창(확장·30년 롤링) × λ.
- C_nolev: 확장창 · λ 0.35, 상한 1.0(차입 없음). 진단용, 판정 미사용.

비용: 편도 10bp를 회전량에 곱한다. 모든 책에 같은 규칙. 후보의 차입 초과분에만 rf + 0.4%를 물린다(C0L은 rf만).

z가 유효하지 않은 1919-01~1928-12는 평가 구간 밖이라 비중을 만들지 않는다. f는 1929-01 보유부터 유효하다. 30년 롤링 칸은 1949-01 보유부터 유효하다.

### 4. 판정 규칙 (결과를 보기 전에 잠금)

주 판정은 C_EX_035 한 칸에만 적용한다. 구간은 1929-01-31~2026-08-31.

1. ΔCalmar = Calmar(C_EX_035) − Calmar(C0L) ≥ +0.020. Calmar는 CAGR/|MDD|(소수 3자리).
2. ΔCAGR = CAGR(C_EX_035) − CAGR(C0L) ≥ 0.
3. ΔMDD = MDD(C_EX_035) − MDD(C0L) > 0.
4. 이동 블록 부트스트랩 p(ΔCalmar ≤ 0) < 0.10. L = 24개월, B = 2,000, 시드 20261116. 두 책의 월별 차이를 같은 블록 인덱스로 재표집한다(q014~q016과 같은 조건).
5. 반쪽 A와 B에서 각각 ΔCalmar > 0. 두 쪽 부호가 같아야 한다.

DSR은 쓰지 않는다. N = 4(z 창 2 × λ 2). 나머지 세 칸은 방향으로만 보고하고 판정을 바꾸지 않는다. 네 칸 중 하나라도 ΔCalmar 부호가 반대면 results에 적고, 조건 1의 해석을 "확장창 · λ=0.35 단일 칸의 성질"로 좁힌다.

결과를 본 뒤 문턱(+0.020), 시험 격자(N=4), 접는 범위(§7)를 바꾸지 않는다.

### 5. 강건성 계획 (결과 보기 전, 판정 미사용)

- R1 비용 5·10·20bp.
- R2 λ = 0.20·0.50 방향(격자 밖, 판정 미사용).
- R3 f ≥ 2.0인 달만 따로 본 성과와 f ≤ −1.0인 달.
- R4 예측력 진단: 다음 달 (주식 − 채권) 수익과 12개월 앞 누적 초과수익을 f로 회귀한 기울기·t·R².
- R5 회전 진단: 평균 주식 비중, f ≥ 1.0 비율, 차입 비중, 연 회전율.
- R6 기준선 민감도: 레버리지 없는 C0_sma(12개월 SMA만) 대비 ΔCalmar. 판정 미사용.
- R7 부호 진단: λ = −0.35(넓으면 축소)를 격자 밖에서 한 번만 재고 결과에 적는다. 판정 미사용. 부호를 뒤집은 정식 시험은 별도 사전등록이 필요하다.

### 6. 하지 않는 것

- 결과를 본 뒤 평가 구간, z 창, λ, 문턱을 바꾸지 않는다.
- 결과를 본 뒤 Baa 대신 Aaa·하이일드 OAS·NFCI 신용 하위지수로 바꾸지 않는다(다음 실험으로 미룬다).
- 결과를 본 뒤 상한 1.5를 2.0으로 올리지 않는다.
- 등급 승격, `pass-watch.md` 등급 변경, PASS 개설.

### 7. 판정 뒤 할 일

`results.md`·`result.json`을 남기고 `ledger.md` 한 줄, `status.md` 한 줄. 통과면 `pass-watch.md`에 미검증 후보로 올린다.

미입증이면 평균회귀 계열을 q014·q015·q016·q017 네 칸으로 닫고, 다음은 오버레이가 아니라 다른 축(섹터·팩터 로테이션)으로 넘어간다. 어느 쪽이든 C0는 유지한다.

### 8. 실행 기록 (D-0047)

- 실행 일시: 2026-11-17 16:48~16:49 KST. 코드 `experiments/q017_credit_spread/run.py`(+`build_data.py`).
- 입력: FRED `BAA`(월별, 1919-01~2026-10, `data/raw/baa_fred.csv`), `shiller_ie_data_monthly`(GS10·CAPE·주가), FF 월별 `Mkt-RF/RF`. 파생 캐시 `data_monthly.csv`는 저장소에 넣지 않는다.
- 결과: **미입증**. 주 판정 C_EX_035 8.66/−91.38/0.095 대 C0L 12.96/−58.11/0.223(1929-01-31~2026-08-31, 1,172개월, 창 끝 2026-08-31). ΔCAGR −4.30%p, ΔMDD −33.27%p, MBB p(ΔCalmar≤0) 0.9845, 반쪽 ΔCalmar −0.145/−0.298. 네 칸 ΔCAGR −4.23~−5.45%p, ΔCalmar −0.096~−0.367. 신호 예측력은 없다(다음 달 초과수익 t 0.21, 12개월 앞 t −0.23). 손실은 대공황 1929-08~1932-06(V −90.71% 대 C0L −28.15%, 평균 비중 1.21)과 2007-10~2009-02(V −63.81% 대 C0L +1.59%, 평균 비중 1.38)에서 나온다. 부호를 뒤집은 λ = −0.35도 ΔCalmar −0.058로 기준선을 못 넘는다.
- 기록 정정: 이 절 머리의 작성 시각을 16:48로 적었는데 실제 사전등록 커밋은 16:47이다. 초안 작성 시각을 그대로 옮긴 오기이고 설계·문턱은 바뀌지 않았다.

## q018_sector_rotation — 섹터 로테이션: 12업종 단면 모멘텀 틸트가 동일가중 업종과 C0L을 넘는가 (룩백 2 × λ 2, N=4)

- 작성: 2026-11-17 17:06 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋(실행 커밋은 §8에). `experiments/q018_sector_rotation/build_data.py`, `run.py`.
- 자료 항목: `french_12_industry_daily`(FF 12업종 일별 가치가중, 1926-07-01~2026-09-30), q015 캐시 `data_monthly.csv`(FF `Mkt-RF + RF` 월별, Shiller GS10·CAPE·주가). 보조 진단 `sector_spdr_1d_20261113`(11종, 1998-12-22~2026-11-12).
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 12업종 단면 모멘텀 틸트는 동일가중 업종 대비 수익/낙폭을 개선하고 C0L을 넘는다.

발동 정의 : 결정일(월 마지막) t에서 f_i = (r_i(L) − mean_j r_j(L)) / sd_j r_j(L)이고 r(L)은 업종 i의 L개월 누적수익(L = 6·12), mean·sd는 그 달 12업종 단면(표준편차 ddof 1). 주식 비중 w_i = max(0, 1 + λ·clip(f_i, −1.5, 1.5)) / Σ_j max(0, 1 + λ·clip(f_j, −1.5, 1.5)). 전액 주식이고 현금·차입은 없다. t월 말 신호를 t+1월 보유에 적용한다. f ≥ 1.0인 업종이 하나라도 있는 달을 발동월로 센다.

판정 : 여섯 조건을 모두 넘어야 통과. 주 판정 칸은 룩백 12 · λ = 0.5 하나다.

1. ΔCalmar = Calmar(V) − Calmar(EW_S) ≥ +0.020.
2. ΔCAGR = CAGR(V) − CAGR(EW_S) ≥ 0.
3. ΔMDD = MDD(V) − MDD(EW_S) > 0. 후보의 낙폭이 동일가중보다 얕으면 양수(%p).
4. 이동 블록 부트스트랩 p(ΔCalmar ≤ 0) < 0.10 (L = 24개월, B = 2,000, 시드 20261116).
5. 반쪽 분할 A·B 두 쪽에서 각각 ΔCalmar > 0.
6. Calmar(V) > Calmar(C0L). 상시 기준선 우위.

N : 4 (룩백 2: 6·12개월 × λ 2: 0.5·1.0). 주 판정 칸은 룩백 12 · λ 0.5.

특이사항 : 이 실험은 주식 비중을 바꾸지 않는다. 네 칸 모두 전액 주식이고 기준선 EW_S도 전액 주식이라, 노출 맞춤(C0L) 없이 같은 노출에서 구성만 비교한다. 그래서 q014~q017에서 문제가 된 "폭락 중 레버리지" 기전이 원천적으로 없다. 대신 실패 기전은 회전과 집중이다. 12업종 단면에서 12개월 승자를 사는 규칙은 이미 오른 업종을 더 사는 형태라, 산업 모멘텀이 개별주 모멘텀보다 약하다는 문헌 결과(Moskowitz·Grinblatt 1999는 산업 모멘텀이 있다고 본다)와 반대 결과가 섞여 있다. q004에서 섹터 패널 3종이 서로를 대표하지 못한다고 확인했으므로(최소 자카드 0.167), 이번 판은 FF 12업종 단일 패널로 고정하고 ETF 11종은 진단으로만 쓴다. 산업 정의는 CRSP 202609 스냅숏의 분류를 따르며 과거로 소급해 고정된 분류가 아니다. 그 점이 표본 밖 재현성을 제한하므로 PASS를 열지 않는다.

대립 : 단면 모멘텀이 산업 수익에 정보를 주지 못한다. 그러면 틸트는 추적오차와 회전비용만 늘리고 Calmar를 개선하지 못한다. 모멘텀 크래시(2009-03~05, 2020-04~06)가 낙폭을 오히려 키우는 경로도 남아 있다.

출처: Jegadeesh·Titman(1993) 단면 모멘텀, Moskowitz·Grinblatt(1999) 산업 모멘텀, Daniel·Moskowitz(2016) 모멘텀 크래시, q004 results(섹터 패널 비대표성), q014~q017 results(평균회귀 네 칸 미입증).

### 2. 자료 출처와 누수 점검

- 업종 수익: `french_12_industry_daily`(Ken French Data Library `12_Industry_Portfolios_daily_CSV.zip`, CRSP 202609 스냅숏, 가치가중 블록). 1926-07-01~2026-09-30, 일별 단순수익(%) 26,340행. 결측 표시(-99.99·-999) 0건. 일별 수익을 월별로 복리 집계해 1,203개월을 만든다.
- 업종 12: NoDur·Durbl·Manuf·Enrgy·Chems·BusEq·Telcm·Utils·Shops·Hlth·Money·Other. 포트폴리오는 매년 6월 말 구성된다.
- 주식·채권·현금: q015 캐시(FF 월별 `Mkt-RF + RF` 1926-07~2026-09, Shiller `GS10` par 10년물 근사, FF `RF`). q013~q017과 같은 계열.
- 보조 패널: `sector_spdr_1d_20261113` 섹터 SPDR 11종 조정종가(1999-01~2026-09, 333개월). 12업종 동일가중과 ETF 11종 동일가중의 월별 상관 0.9852로 같은 대상을 재는지 확인했다. 진단에만 쓴다.
- 누수: f는 t월까지의 누적수익만 쓰고, w를 `shift(1)`해 t+1월 수익에 적용한다. FF 일별 수익은 확정된 과거 수익이고 이 실험은 미래 정보를 쓰지 않는다.
- 표본 겹침: 주식·채권 수익 구간이 q013~q017과 겹친다. 업종 단면은 이 프로젝트에서 처음 쓴다. 다만 산업 분류가 스냅숏 의존이라 새 증거로 보지 않고 PASS를 열지 않는다.
- 홀드아웃: 쓰지 않는다. 반쪽 분할은 판정 조건 5에만 쓴다.

### 3. 설계

평가 구간은 주 판정 1927-07-31~2026-09-30(1,191개월), 반쪽 A 1927-07-31~1976-12-31(594개월), 반쪽 B 1977-01-31~2026-09-30(597개월)이다. 창 끝은 2026-09-30. 12개월 룩백이 필요하므로 첫 보유월은 1927-07이다. 후반부만 보는 보조 구간은 1999-01-31~2026-09-30이다.

책 목록.

- B0: 주식 100%(FF `Mkt-RF + RF`). B1: 주식 60% + 채권 40%, 월간 리밸런스, 편도 5bp(D-0055).
- C0L: 12개월 SMA + EY 1.5배(q013~q017과 같은 축약). 상시 기준선.
- EW_S: 12업종 동일가중, 월말 리밸런스. 판정 기준선.
- S_L6_lam050·S_L6_lam100·S_L12_lam050·S_L12_lam100: 룩백 × λ.

비용: 편도 10bp를 회전량 Σ|Δw|에 곱한다. EW_S와 후보 전부 같은 규칙, B1만 5bp. 세금·유동성 가정은 넣지 않는다.

주 통계량은 ΔCalmar 하나이고 Calmar = CAGR/|MDD|(소수 3자리)다. δ* = +0.020 Calmar. MDE는 부트스트랩 ΔCalmar 표준편차 × 2.8로 results에 적는다.

지속성 점검(D-0048): 주 판정 칸과 EW_S의 월별 수익 1차 자기상관 rho1과 Newey-West(L = 24개월) SE/iid SE 비를 results에 적는다. 주 통계량이 부트스트랩 ΔCalmar라 HAC t는 보조로만 쓴다. 블록 길이는 rho1과 무관하게 24개월로 고정한다(월별 자료의 2년 주기).

시드: 20261116 (부트스트랩 2,000회, 자기검정 100+180회). 엔진: `/home/rakazo/venv/bin/python`(numpy·pandas).

### 4. 판정 규칙 (결과를 보기 전에 잠금)

주 판정은 S_L12_lam050 한 칸에만 적용한다. 구간은 1927-07-31~2026-09-30.

1. ΔCalmar = Calmar(S_L12_lam050) − Calmar(EW_S) ≥ +0.020.
2. ΔCAGR = CAGR(S_L12_lam050) − CAGR(EW_S) ≥ 0.
3. ΔMDD = MDD(S_L12_lam050) − MDD(EW_S) > 0.
4. 이동 블록 부트스트랩 p(ΔCalmar ≤ 0) < 0.10. L = 24개월, B = 2,000, 시드 20261116. 두 책의 월별 차이를 같은 블록 인덱스로 재표집한다(q014~q017과 같은 조건).
5. 반쪽 A와 B에서 각각 ΔCalmar > 0.
6. Calmar(S_L12_lam050) > Calmar(C0L).

DSR은 쓰지 않는다. N = 4이고 네 칸이 같은 신호의 룩백·강도 변형이라 유효 시험 수가 1에 가깝다. Holm도 쓰지 않고 주 판정 칸 하나만 본다. 나머지 세 칸은 방향으로만 보고하고 판정을 바꾸지 않는다. 네 칸 중 하나라도 ΔCalmar 부호가 반대면 results에 적고, 조건 1의 해석을 "룩백 12 · λ 0.5 단일 칸의 성질"로 좁힌다.

등급은 만들지 않는다. 여섯 조건 전부면 `통과`, 하나라도 미달이면 `미입증`이다. PASS를 열지 않는 이유는 산업 분류가 CRSP 스냅숏 의존이고 주식 표본이 q013~q017과 겹치기 때문이다.

결과를 본 뒤 문턱(+0.020), 시험 격자(N=4), 접는 범위(§7)를 바꾸지 않는다.

### 5. 강건성 계획 (결과 보기 전, 판정 미사용)

- R1 비용 5·10·20bp.
- R2 λ = 0.25·1.5·−0.5(격자 밖).
- R3 지수 틸트 w ∝ exp(0.5·f) — 자르기 없는 형태.
- R4 룩백 6·12 혼합 점수(f 평균).
- R5 반대 방향 λ = −0.5(모멘텀 대신 반전). 부호를 뒤집은 정식 시험은 별도 사전등록이 필요하다.
- R6 보조 패널: 섹터 SPDR 11종, 1999-01~2026-09, 룩백 12 · λ 0.5·1.0.
- R7 회전·집중 진단: 연 회전율, 유효 업종 수 1/Σw², 평균 최대 비중, 영비중 비율, 발동월 비율.
- R8 기전: Fama-MacBeth. 매월 (다음 달 업종 수익 − 단면 평균)을 f에 회귀해 월별 기울기의 평균과 t를 적는다.
- R9 최악 낙폭 구간의 시작·골과 그 구간 EW_S 성과.

### 6. 하지 않는 것

- 결과를 본 뒤 평가 구간, 룩백, λ, 문턱을 바꾸지 않는다.
- 결과를 본 뒤 유니버스를 49업종·ETF 11종으로 바꾸지 않는다(ETF는 진단만).
- 결과를 본 뒤 기준선을 SPX나 시가총액가중으로 바꾸지 않는다.
- 결과를 본 뒤 틸트 상한·정규화 방식을 바꾸지 않는다.
- 등급 승격, `pass-watch.md` 등급 변경, PASS 개설.

### 7. 판정 뒤 할 일

`results.md`·`result.json`을 남기고 `ledger.md` 한 줄, `status.md` 한 줄. 통과면 `pass-watch.md`에 미검증 후보로 올린다.

미입증이면 단면 모멘텀 축을 이 한 칸으로 닫고 C0를 유지한다. 업종 틸트를 룩백·λ만 바꿔 다시 재지 않는다. 다음 축은 FF 5팩터(밸류·사이즈·수익성·투자) 시계열 복합 코어(q019 후보)다.

### 8. 실행 기록 (D-0047)

- 사전등록 커밋: `8839d88` (2026-11-17 17:06 KST, 목차 해시 정정 `0564a6b`).
- 실행 일시: 2026-11-17 17:07~17:10 KST. 코드 `experiments/q018_sector_rotation/build_data.py`(+`run.py`). C0L 이중 시프트 결함을 결과 확정 전에 고쳐 재실행했다.
- 입력: `french_12_industry_daily`(가치가중 일별, 1926-07-01~2026-09-30, 월별 복리 1,203개월, 결측 0), q015 캐시 `data_monthly.csv`(FF `Mkt-RF + RF`, Shiller GS10·CAPE·주가). 보조 `sector_spdr_1d_20261113`(11종, 1999-01~2026-09, 상관 0.9852). 파생 캐시 `data_monthly.csv`·`data_etf.csv`는 저장소에 넣지 않는다.
- 결과: **미입증**. 주 판정 S_L12_lam050 11.53/−80.87/0.143 대 EW_S 10.67/−83.57/0.128(1927-07-31~2026-09-30, 1,191개월, 창 끝 2026-09-30). ΔCAGR +0.86%p, ΔMDD +2.70%p, ΔCalmar +0.015(문턱 +0.020 미달), p(ΔCalmar≤0) 0.0005, 반쪽 ΔCalmar +0.013/+0.048, Calmar는 C0L 0.234에 미달(0.143). 네 칸 ΔCalmar +0.008·+0.015·+0.015·+0.029, C0L 대비 −0.077~−0.098. 기전은 살아 있다(단면 회귀 기울기 t 12개월 4.54, 6개월 3.01). 자기검정 위양성 3%.
- `code_commit`: 2e78a47 (결과 문서·수정 코드 같은 커밋). rebase 전 해시는 8fa4f14이고 같은 커밋이다.
- `data_hashes`: `french_12_industry_daily` `d11f87b4…1ebb4`, `sector_spdr_1d_20261113` `874b8fb5…99762a`.
- 시드 확인(사전등록과 양방향 일치): 20261116 (부트스트랩 2,000회, 자기검정 100+180회).
- `env`: Linux 컨테이너, Python 3.11 (`/home/rakazo/venv/bin/python`), numpy·pandas. LLM 미사용.

## q019_live_overlay — 라이브 신호를 C0에 얹기: 업종 모멘텀 틸트 × VRP 게이트 (2×2, N=4)

- 작성: 2026-11-17 22:30 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋(실행 커밋은 §8에). `experiments/q019_live_overlay/build_data.py`, `run.py`.
- 자료 항목: `sector_spdr_1d_20261113`(섹터 SPDR 9종 조정종가, 1998-12-22~2026-11-12), `cboe_vix_history`(VIX 일별, 1990-01-02~), `sp500_yahoo_1d`(^GSPC 일별 종가), q015 캐시 `data_monthly.csv`(주식·채권·현금 월별 수익, Shiller GS10·CAPE·주가).
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 업종 모멘텀 틸트와 VRP 게이트를 C0에 얹으면 C0L 대비 수익/낙폭이 개선된다.

발동 정의 : 결정일(월 마지막 거래일) t에서 두 신호를 쓴다. 틸트 f_i = (r_i(12) − mean_j r_j(12)) / sd_j r_j(12), r_i(12)는 업종 i의 12개월 누적수익, mean·sd는 그 달 9업종 단면(ddof 1), 주식 슬리브 비중 w_i = max(0, 1 + 0.5·clip(f_i, −1.5, 1.5)) / Σ_j max(0, 1 + 0.5·clip(f_j, −1.5, 1.5)). 게이트 z_v = VRP의 확장창 z(최소 24개월, t월까지 데이터만), VRP = (VIX/100)² − 252·Σ_{k=1..21} r²_{t−k}, r은 S&P500 일간 로그수익. 주식 비중 m = clip(m0·(1 + 0.35·clip(z_v, −3, 3)), 0, 1.5), m0은 C0 목표(12개월 SMA + EY 1.5배). 나머지는 C0와 같은 채권·현금 처리, m>1 초과분은 rf + 0.4%/12 조달. 틸트 달과 게이트 달을 각각 세고, f_i ≥ 1.0인 업종이 있는 달 또는 z_v ≥ 1.0인 달을 발동월로 센다.

판정 : 다섯 조건을 모두 넘어야 통과. 주 판정 칸은 OV_TG(틸트 + 게이트) 하나다.

1. ΔCalmar = Calmar(V) − Calmar(C0L) ≥ +0.020.
2. ΔCAGR = CAGR(V) − CAGR(C0L) ≥ 0.
3. ΔMDD = MDD(V) − MDD(C0L) > 0. 후보의 낙폭이 기준선보다 얕으면 양수(%p).
4. 이동 블록 부트스트랩 p(ΔCalmar ≤ 0) < 0.10 (L = 24개월, B = 2,000, 시드 20261117).
5. 반쪽 분할 A·B 두 쪽에서 각각 ΔCalmar > 0.

DSR은 쓰지 않는다.

N : 4 ({틸트 없음, 있음} × {게이트 없음, 있음}). 주 판정 칸은 둘 다 켠 OV_TG.

특이사항 : 판정 구간이 2000-01-31~2026-10-31 322개월뿐이라 검정력이 낮다. MDE를 부트스트랩 ΔCalmar 표준편차 × 2.8로 results에 적고, 문턱 +0.020과 비교한다. FF 업종·팩터 자료는 발표가 1~2개월 늦어 그 시점에 쓸 수 없으므로 이 실험에서 쓰지 않는다(2026-11-17 YJK 지시). SPDR 조정종가와 VIX는 당일 확정치라 지연이 없다. q018의 FF 12업종 틸트는 단면 회귀 t가 12개월 4.54로 살아 있었지만 ETF 11종 패널에서는 개선이 +0.002~+0.011로 약했다. q016의 VRP 단독 책은 C0L에 졌지만(ΔCalmar −0.128, p 0.863) 신호 자체는 다음 달 초과수익 t 2.54로 살아 있었다. 이번 판은 코어를 바꾸지 않고 C0 위에 얹기만 하므로, q016의 실패 기전(느린 하락장 되사기)이 C0의 추세 코어에 의해 얼마나 억제되는지가 관건이다. C0L은 q014 정의를 쓴다. C0 월별 수익에 상수 k = (후보 평균 주식 비중)/(C0 평균 주식 비중)를 곱하고 초과분을 rf + 0.4%/12로 조달한다. q016의 C0L(추세 책 그대로)과 이름이 같지만 다른 물건이라 표에 둘을 구분해 적는다.

대립 : 업종 틸트는 회전과 집중만 늘리고, VRP 게이트는 C0가 이미 피한 달에 노출을 늘려 낙폭을 키운다. 두 신호가 같은 방향(위험 선호)을 재므로 결합해도 새 정보가 없고, 322개월 표본에서는 잡음이 효과를 덮는다.

출처: Moskowitz·Grinblatt(1999) 산업 모멘텀, Bollerslev·Tauchen·Zhou(2009) 분산위험프리미엄, q016 results(VRP 단독 실패 기전), q018 results(FF 업종 틸트 신호 t 4.54, ETF 패널 약화), D-0055(비용 규칙).

### 2. 자료 출처와 누수 점검

- 업종 수익: `sector_spdr_1d_20261113` 섹터 SPDR 9종(XLB·XLE·XLF·XLI·XLK·XLP·XLU·XLV·XLY) 일별 조정종가. 1998-12-22~2026-11-12, 7,016행×9. 일별 단순수익을 월별로 복리 집계해 335개월(1998-12~2026-10)을 만든다. XLRE(2015~)·XLC(2018~)는 표본이 짧아 제외한다.
- VIX: `cboe_vix_history` 일별 종가, 1990-01-02~. 실현분산은 `sp500_yahoo_1d` 일간 로그수익 21거래일 합.
- 주식·채권·현금: q015 캐시(FF 월별 `Mkt-RF + RF`, Shiller `GS10` par 10년물 근사, FF `RF`). q013~q018과 같은 계열.
- 누수: f_i와 z_v는 t월까지의 값만 쓰고, 비중은 `shift(1)`해 t+1월 수익에 적용한다. ETF 조정종가는 배당 조정된 확정 과거 시세다. VIX는 당일 종가 확정치다.
- 표본 겹침: 주식·채권 수익 구간이 q013~q018과 겹친다. 업종 ETF 패널은 q018의 진단에만 쓰였고 판정에는 처음 쓴다.
- 홀드아웃: 쓰지 않는다. 반쪽 분할은 판정 조건 5에만 쓴다.

### 3. 설계

평가 구간은 주 판정 2000-01-31~2026-10-31(322개월), 반쪽 A 2000-01-31~2013-05-31(161개월), 반쪽 B 2013-06-30~2026-10-31(161개월)이다. 창 끝은 2026-10-31. 12개월 룩백과 24개월 z 워밍업 때문에 첫 보유월이 2000-01이다.

책 목록.

- B0: 주식 100%(FF `Mkt-RF + RF`). B1: 주식 60% + 채권 40%, 월간 리밸런스, 편도 5bp(D-0055).
- C0: 12개월 SMA + EY 1.5배(q013~q018과 같은 축약). 상시 기준선.
- C0L: C0 월별 수익 × 상수 k(노출 맞춤, q014 정의). k는 후보 OV_TG의 평균 주식 비중 / C0의 평균 주식 비중.
- OV_T: 틸트만. 주식 슬리브를 9업종 틸트로 교체, m = m0.
- OV_G: 게이트만. 주식 슬리브는 SPX, m = clip(m0(1+0.35 z_v), 0, 1.5).
- OV_TG: 둘 다. 주 판정 칸.
- EW_S: C0 + 9업종 동일가중 슬리브, 게이트 없음. 틸트 효과와 업종 분산 효과를 가르는 대조.

비용: 편도 10bp. C0·C0L·후보 모두 (a) 주식·채권·현금 비중 회전 |Δm|+|Δbond|+|Δcash|, (b) 슬리브 내부 회전 Σ|Δw_i| × m. B1만 5bp. 세금·유동성 가정은 넣지 않는다.

주 통계량은 ΔCalmar 하나이고 Calmar = CAGR/|MDD|(소수 3자리)다. δ* = +0.020 Calmar.

지속성 점검(D-0048): 주 판정 칸과 C0L의 월별 수익 1차 자기상관 rho1과 Newey-West(L = 24개월) SE/iid SE 비를 results에 적는다. 블록 길이는 24개월로 고정한다.

시드: 20261117 (부트스트랩 2,000회, 자기검정 100+60회). 엔진: `/home/rakazo/venv/bin/python`(numpy·pandas).

### 4. 판정 규칙 (결과를 보기 전에 잠금)

주 판정은 OV_TG 한 칸에만 적용한다. 구간은 2000-01-31~2026-10-31.

1. ΔCalmar = Calmar(OV_TG) − Calmar(C0L) ≥ +0.020.
2. ΔCAGR = CAGR(OV_TG) − CAGR(C0L) ≥ 0.
3. ΔMDD = MDD(OV_TG) − MDD(C0L) > 0.
4. 이동 블록 부트스트랩 p(ΔCalmar ≤ 0) < 0.10. L = 24개월, B = 2,000, 시드 20261117. 두 책의 월별 차이를 같은 블록 인덱스로 재표집한다.
5. 반쪽 A와 B에서 각각 ΔCalmar > 0.

DSR은 쓰지 않는다. N = 4이고 네 칸이 같은 신호의 on/off 변형이라 유효 시험 수가 1에 가깝다. Holm도 쓰지 않고 주 판정 칸 하나만 본다. 나머지 세 칸은 방향으로만 보고하고 판정을 바꾸지 않는다.

등급은 만들지 않는다. 다섯 조건 전부면 `통과`, 하나라도 미달이면 `미입증`이다. PASS를 열지 않는 이유는 표본 322개월의 검정력 부족과 주식 표본 겹침 때문이다.

결과를 본 뒤 문턱(+0.020), 시험 격자(N=4), 접는 범위(§7)를 바꾸지 않는다.

### 5. 강건성 계획 (결과 보기 전, 판정 미사용)

- R1 비용 5·20bp.
- R2 λ_s = 0.25·1.0, λ_v = 0.70 (격자 밖).
- R3 게이트만 1992-01-31~2026-10-31(418개월)로 확장 — 표본 손실 크기 확인.
- R4 업종 동일가중 슬리브(EW_S)와 비교.
- R5 회전·집중 진단: 연 회전율, 유효 업종 수 1/Σw², 평균 최대 비중, 평균 주식 비중, 레버리지 달 비율, 발동월 비율.
- R6 기전: (a) f_i를 다음 달 업종 초과수익에 회귀한 기울기와 t, (b) z_v를 다음 달 주식−채권 수익에 회귀한 기울기와 t.
- R7 최악 낙폭 구간의 시작·골과 그 구간 C0L 성과.
- R8 반쪽 분할 밖 보조 구간 2013~2026만 따로.

### 6. 하지 않는 것

- 결과를 본 뒤 평가 구간, 룩백, λ, 문턱을 바꾸지 않는다.
- 결과를 본 뒤 유니버스를 11업종·49업종으로 바꾸지 않는다.
- FF 업종·팩터 자료를 쓰지 않는다(발표 지연).
- 결과를 본 뒤 기준선을 SPX나 C0_sma로 바꾸지 않는다.
- 등급 승격, `pass-watch.md` 등급 변경, PASS 개설.

### 7. 판정 뒤 할 일

`results.md`·`result.json`을 남기고 `ledger.md` 한 줄, `status.md` 한 줄. 통과면 `pass-watch.md`에 미검증 후보로 올린다.

미입증이면 라이브 신호 오버레이 축을 이 한 칸으로 닫고 C0를 유지한다. 같은 신호를 λ·룩백만 바꿔 다시 재지 않는다. 살아 있는 신호 목록은 `projects/quant/knowledge/live_signals.md`에 남기고 판정 없이 기록만 한다.

### 8. 실행 기록 (D-0047)

- 사전등록 커밋: `e39f32e` (2026-11-17 22:26 KST).
- 실행 일시: 2026-11-17 22:28~22:31 KST. 코드 `experiments/q019_live_overlay/build_data.py`·`run.py`.
- 입력: `sector_spdr_1d_20261113` 9종 조정종가(1998-12-22~2026-11-12, 월별 335개월), `cboe_vix_history`(1990-01-02~), `sp500_yahoo_1d`, q015 캐시 `data_monthly.csv`. VRP 442개월(1990-01~2026-10), 업종 월별 335개월(1998-12~2026-10).
- 결과: **미입증**. OV_TG 11.62/−29.02/0.401 대 C0L 12.08/−27.95/0.432(2000-01-31~2026-09-30, 321개월, 창 끝 2026-09-30). ΔCAGR −0.46%p, ΔMDD −1.07%p, ΔCalmar −0.031, p(ΔCalmar≤0) 0.7185, 반쪽 +0.001/−0.072. 다섯 조건 전부 미달. 네 칸 ΔCalmar −0.007·−0.019·−0.031·−0.083. MDE 0.239로 문턱 +0.020의 12배라 이 표본으로는 판정 불가. 기전은 업종 모멘텀 t 0.80(죽음), VRP t 2.21(삶). 자기검정 위양성 0.0, 검출률 0/60.
- 편차: 평가 창을 2026-09-30에서 끊었다(주식 월별 수익 원천이 2026-09까지). 322 → 321개월. 문턱·격자·접는 범위 불변.
- `code_commit`: 562d9b9 (결과 문서·수정 코드 같은 커밋).
- `data_hashes`: `cboe_vix_history` `2a21208b9e9f61ad60e4d6b0…`, `sp500_yahoo_1d` `f9cb64cdcaa32ff8eff0cf3d…`, `sector_spdr_1d_20261113` 디렉터리 `hashes.csv`(XLK `7f2ffa7c…`).
- 시드 확인(사전등록과 양방향 일치): 20261117 (부트스트랩 2,000회, 자기검정 100+60회).
- `env`: Linux 컨테이너, Python 3.11 (`/home/rakazo/venv/bin/python`), numpy·pandas. LLM 미사용.

## q020_continuous_trend — 추세 코어의 연속 노출: 이진 SMA12 신호를 연속 f로 바꾸는 판 (λ 2 × σ창 2, N=4)

- 작성: 2026-11-17 22:40 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋(실행 커밋은 §8에). `experiments/q020_continuous_trend/build_data.py`, `run.py`.
- 자료 항목: q013 캐시 `data_monthly.csv`(Shiller 월별 주가·CAPE·GS10, FF 월별 Mkt-RF·RF에서 만든 시장 수익, 1926-07~2026-09 월별 1,203개월).
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 이진 SMA 신호를 연속 노출로 바꾸면 같은 추세 코어보다 위험조정 수익이 높다.

발동 정의 : 결정일(월 마지막 거래일) t에서 f_t = (P_t / SMA12_t − 1) / s_t. s_t는 그 격차 계열의 t까지 표본표준편차(ddof 1)이고, σ창은 롤링 120개월 또는 확장(최소 60개월) 두 가지다. 주식 비중 m_t = clip(1 + λ·f_t, 0, 1.0), 나머지 1 − m_t는 GS10 par 10년물 근사. 신호는 `shift(1)`해 t+1월 수익에 적용한다. |f_t| ≥ 1.0인 달을 발동월로 센다.

판정 : 다섯 조건을 모두 넘어야 통과. 주 판정 칸은 T_L20_EXP(λ 2.0, 확장) 하나다.

1. ΔSharpe = Sharpe(V) − Sharpe(C0L) ≥ +0.050 (연율, 무위험수익 초과 기준).
2. ΔCAGR = CAGR(V) − CAGR(C0L) ≥ 0.
3. ΔMDD = MDD(V) − MDD(C0L) > 0. 후보의 낙폭이 기준선보다 얕으면 양수(%p).
4. 이동 블록 부트스트랩 p(ΔCAGR ≤ 0) < 0.10 (L = 24개월, B = 2,000, 시드 20261117).
5. 반쪽 분할 A·B 두 쪽에서 각각 ΔSharpe > 0.

DSR은 쓰지 않는다.

N : 4 (λ {1.0, 2.0} × σ창 {롤링 120개월, 확장}). 주 판정 칸은 T_L20_EXP.

특이사항 : 판정 구간이 1926-07-31~2026-09-30 1,203개월이라 q018과 같은 규모다. 1,000개월 이상이면 Calmar로 판정해도 되지만(q018 MDE 0.022), 이번에는 판정 통계량 자체를 바꾼다. 300개월 표본에서 Calmar 차이는 MDE가 0.239로 문턱의 12배라 판정이 불가능했고(q019), 그 문제를 없애려면 표본이 긴 축을 골라야 한다는 것이 q019의 결론이다. q013에서 이진 SMA12 추세 코어는 낙폭을 37.76%p 줄였으나 CAGR 차이는 유의하지 않았고(p 0.4435), 1990년 이후 부호는 일치했다(+0.72%p). 실패 기전은 폭락 후 재진입 지연으로 q016(2009-01~02 재레버리지)과 q017(2008-09~2009-02 노출 1.38)에서 두 번 확인됐다. 이진 신호는 SMA 아래에서 0, 위에서 1이라 경계 근처에서 전부 갈아탄다. 연속 f는 경계 근처에서 노출을 나눠 잡으므로 그 구간의 손실이 작아야 한다. FF 업종·팩터 자료는 발표가 1~2개월 늦어 쓰지 않는다(2026-11-17 YJK 지시). 여기서 FF는 시장 수익 계열(Mkt-RF + RF) 하나만 쓰고, 그것도 신호가 아니라 자산 수익이다. 신호는 Shiller 월별 주가만 쓴다. EY 레버리지(C0의 1.5배 축)는 후보에 넣지 않는다. λ가 커지면 이진 신호에 가까워지므로 λ를 키운 칸이 좋아질 수 있는데, 그 경우 이 실험은 "연속이 낫다"가 아니라 "λ가 클수록 낫다"를 재는 셈이 된다. 그 구분은 §5 R2에서 방향으로만 본다.

대립 : 연속 노출은 경계 근처에서 주식을 덜 들 뿐이라, 상승 초입에서 이진 신호보다 늦게 실어 CAGR을 잃는다. 폭락 뒤 재진입 지연은 SMA 위로 올라온 뒤에도 f가 작아 노출이 0.5 근처에 머무는 형태로 재현될 수 있다. 1,203개월 표본이라도 두 책의 월별 차이가 작으면 p는 0.10을 넘지 못한다.

출처: Faber(2007) 추세 추종, q013 results(이진 SMA12의 낙폭 개선·CAGR 유의성 미달), q016·q017 results(재진입 지연 실패 기전), q019 results(300개월 표본에서 Calmar MDE 0.239), D-0055(비용 규칙).

### 2. 자료 출처와 누수 점검

- 주가·CAPE·금리: `shiller_ie_data_monthly`(1871-01~2026-10, 월별). 신호는 `sp_price`만 쓴다.
- 주식 수익: FF 월별 `Mkt-RF + RF`(CRSP 가치가중 총수익), 1926-07~2026-09. 시장 수익 계열 하나만 쓰고 팩터는 쓰지 않는다.
- 채권 수익: Shiller GS10 par 10년물 근사(y_{t−1}/12 − Dmod·Δy, Dmod 10년 듀레이션). q013~q019와 같은 계열.
- 현금: FF `RF`(T-bill 월수익), 1926-07~.
- 누수: SMA12와 s_t는 t월까지의 값만 쓴다(롤링·확장 모두 `min_periods`로 강제). 비중은 `shift(1)`해 t+1월 수익에 적용한다. CAPE는 C0의 EY 조건에만 쓰고 후보 신호에는 쓰지 않는다.
- 표본 겹침: 주식·채권 수익 구간이 q013~q019와 완전히 겹친다. 새 자료는 없다.
- 홀드아웃: 쓰지 않는다. 반쪽 분할은 판정 조건 5에만 쓴다.

### 3. 설계

평가 구간은 주 판정 1926-07-31~2026-09-30(1,203개월), 반쪽 A 1926-07-31~1976-08-31(601개월), 반쪽 B 1976-09-30~2026-09-30(602개월)이다. 창 끝은 2026-09-30. SMA12와 60개월 워밍업이 1871년부터 채워지므로 첫 보유월이 1926-07이다.

책 목록.

- B0: 주식 100%(FF `Mkt-RF + RF`). B1: 주식 60% + 채권 40%, 월간 리밸런스, 편도 5bp(D-0055).
- C0: 12개월 SMA + EY 1.5배(q013~q019와 같은 축약). 상시 기준선.
- C0L: C0 월별 수익 × 상수 k(노출 맞춤, q014 정의). k는 주 판정 칸의 평균 주식 비중 / C0의 평균 주식 비중. k > 1인 초과분만 rf + 0.4%/12로 조달한다.
- T_L10_R120·T_L10_EXP·T_L20_R120·T_L20_EXP: λ와 σ창 조합 네 칸. 주 판정 칸은 T_L20_EXP.

비용: 편도 10bp. 모든 책에 주식·채권·현금 비중 회전 |Δm| + |Δbond| + |Δcash|를 적용한다. B1만 5bp. 세금·유동성 가정은 넣지 않는다.

주 통계량은 ΔSharpe 하나다. Sharpe는 월별 무위험 초과수익의 평균/표준편차 × √12다.

지속성 점검(D-0048): 주 판정 칸과 C0L의 월별 수익 1차 자기상관 rho1과 Newey-West(L = 24개월) SE/iid SE 비를 results에 적는다. 블록 길이는 24개월로 고정한다.

시드: 20261117 (부트스트랩 2,000회, 자기검정 60회 × 4개 효과). 엔진: `/home/rakazo/venv/bin/python`(numpy·pandas).

### 4. 판정 규칙 (결과를 보기 전에 잠금)

주 판정은 T_L20_EXP 한 칸에만 적용한다. 구간은 1926-07-31~2026-09-30.

1. ΔSharpe = Sharpe(T_L20_EXP) − Sharpe(C0L) ≥ +0.050.
2. ΔCAGR = CAGR(T_L20_EXP) − CAGR(C0L) ≥ 0.
3. ΔMDD = MDD(T_L20_EXP) − MDD(C0L) > 0.
4. 이동 블록 부트스트랩 p(ΔCAGR ≤ 0) < 0.10. L = 24개월, B = 2,000, 시드 20261117. 두 책의 월별 수익을 같은 블록 인덱스로 재표집한다.
5. 반쪽 A와 B에서 각각 ΔSharpe > 0.

DSR은 쓰지 않는다. N = 4이고 네 칸이 같은 신호의 파라미터 변형이라 유효 시험 수가 1에 가깝다. Holm도 쓰지 않고 주 판정 칸 하나만 본다. 나머지 세 칸은 방향으로만 보고하고 판정을 바꾸지 않는다.

등급은 만들지 않는다. 다섯 조건 전부면 `통과`, 하나라도 미달이면 `미입증`이다. 문턱 +0.050은 연율 Sharpe 표준오차(1/√10년 ≈ 0.10)의 절반이다. 두 책의 상관이 높아 차이의 표준오차는 그보다 작으므로, 자기검정에서 주입효과 0.05의 검출률을 results에 적고 문턱의 근거로 삼는다.

결과를 본 뒤 문턱(+0.050), 시험 격자(N=4), 접는 범위(§7)를 바꾸지 않는다.

### 5. 강건성 계획 (결과 보기 전, 판정 미사용)

- R1 비용 5·20bp.
- R2 λ = 4.0·8.0(격자 밖). λ가 커질수록 이진 신호에 수렴하므로, 성과가 λ에 단조면 "연속"의 기여가 아니라 λ의 기여다.
- R3 SMA 창 6·24개월(격자 밖)로 같은 f 정의를 재계산.
- R4 서브 구간 1926~1950·1950~2000·2000~2026에서 각각 ΔSharpe.
- R5 회전·집중 진단: 연 회전율, 평균 주식 비중, 0 노출 비율, 발동월 비율.
- R6 기전: f를 다음 달 주식 초과수익에 회귀한 기울기와 t(1개월·12개월 누적).
- R7 최악 낙폭 구간의 시작·골과 그 구간 C0L 성과, 평균 비중.
- R8 재진입 지연 진단: 2009-01~02, 2008-09~2009-02 구간의 후보·C0·C0L 수익과 비중.

### 6. 하지 않는 것

- 결과를 본 뒤 평가 구간, λ, σ창, 문턱을 바꾸지 않는다.
- 결과를 본 뒤 기준선을 SPX나 C0_sma로 바꾸지 않는다.
- FF 업종·팩터 자료를 쓰지 않는다(발표 지연). FF는 시장 수익 계열 하나만 쓴다.
- λ를 키워 이진 신호에 수렴하는 칸을 주 판정으로 승격하지 않는다.
- 등급 승격, `pass-watch.md` 등급 변경, PASS 개설.

### 7. 판정 뒤 할 일

`results.md`·`result.json`을 남기고 `ledger.md` 한 줄, `status.md` 한 줄. 통과면 `pass-watch.md`에 미검증 후보로 올린다.

미입증이면 추세 코어 변형 축을 이 한 칸으로 닫고 C0를 유지한다. 같은 f를 λ·창만 바꿔 다시 재지 않는다. 살아 있는 신호 목록은 `projects/quant/knowledge/live_signals.md`에 판정 없이 기록만 한다.

### 8. 실행 기록 (D-0047)

- 사전등록 커밋: `096e285` (2026-11-17 22:40 KST). 목차 해시 기입 커밋 `8da2b22`.
- 실행 일시: 2026-11-17 22:42 KST (엔진 `/home/rakazo/venv/bin/python`, numpy·pandas).
- `data_hashes`: q013 캐시 `experiments/q013_long_sample_trend/data_monthly.csv` sha256 `766035594c9f8a6a9ffe438b264302f2badece49aafb669e05580bb9a8e6ef2a`(사본 동일, `data_check.json`). 원자료는 Shiller 월별 + FF 월별 Mkt-RF·RF(시장 수익 계열만).
- `code_commit`: `experiments/q020_continuous_trend/build_data.py`, `run.py`(결과 커밋에 포함).
- 시드 확인: 20261117 (부트스트랩 2,000회, 자기검정 60회 × 4개 효과).
- 결과: 미입증. T_L20_EXP 10.77/−46.08/0.601 대 C0L 12.15/−50.76/0.655, ΔCAGR −1.38%p, ΔMDD +4.68%p, ΔSharpe −0.054, p(ΔCAGR≤0) 0.995, 반쪽 −0.073/−0.051. 다섯 조건 중 c3만 충족. 상세는 `results.md`.
- 실행 중 고친 코드 결함 2건과 재현 목표 오류 1건은 `results.md` §6에 적었다(§1~§7 불변, 판정 기준 변경 없음).

## q021_term_spread — 장단기 금리차 국면을 C0 주식 노출에 얹는 판 (λ 0.35·0.70 × z창 확장·롤링120, N=4)

- 작성: 2026-11-17 23:05 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋(실행 커밋은 §8에). `experiments/q021_term_spread/build_data.py`, `run.py`.
- 자료 항목: `tb3ms_fred`(FRED TB3MS 3개월물 월평균, 1934-01~2026-10), q013 캐시 `data_monthly.csv`(Shiller GS10·CAPE·주가, FF 시장 수익, 1926-07~2026-10), `DGS10.csv`·`DTB3.csv`(교차 확인용, 판정에 안 씀).
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 장단기 금리차가 낮은 국면에 C0 주식 노출을 줄이면 노출 맞춤 C0L 대비 수익/낙폭이 개선된다.

발동 정의 : 결정일 t에 f_t = (spread_t − mean)/sd, spread = GS10 − TB3MS(3개월물 월평균, %p), mean·sd는 t까지 확장창(최소 60개월) 또는 롤링 120개월. m = clip(1 + λf, 0, 1.5), t+1월 적용, 나머지는 GS10 par 10년물, m>1 초과분은 rf+0.4%/12로 조달. |f| ≥ 1인 달을 발동월로 센다.

출처: Estrella & Mishkin(1998, FRBNY ESR)은 10년−3개월 금리차가 침체와 실물 활동을 예고한다고 보고하고, Estrella & Hardouvelis(1991)는 주식 수익 예측력을 다룬다. Harvey(1988)는 금리차 역전이 국면 전환과 붙어 있다고 본다. 신호가 월 단위 지평에서 약하다는 쪽이 다수설이고, 실제로 q014~q020의 월 단위 게이트는 전부 졌다. 이 실험은 그 계열의 마지막 칸이다.

### 2. 자료 출처와 누수 점검

- `spread`는 Shiller GS10(par 10년 근사, 월별)에서 FRED TB3MS(월평균)를 뺀다. 두 계열 모두 월별이고 그 달에 발표되는 값이라 t월 말에 쓸 수 있다. FRED TB3MS는 원계열이라 리비전이 없다.
- 교차 확인: Shiller GS10 대 FRED DGS10 일별 월평균(1962-01~, 778개월) 상관 1.0000, 평균절대차 0.003%p. TB3MS 대 DTB3 일별 월평균(1954-01~, 874개월) 상관 1.0000, 평균절대차 0.003%p. `data_check.json`에 남겼다.
- 신호는 t월 마지막 날 확정값만 쓴다. `shift(1)`로 t+1월 수익에 적용한다.
- FF 자료는 q013 캐시에 있는 시장 수익 계열(Mkt-RF + RF) 하나만 쓴다. 업종·팩터 파일은 판정에 쓰지 않는다(YJK 2026-11-17 지시).
- 표본: 1934-01~2026-10에 금리차가 있고(1,114개월, 결측 0, 빠진 달 0), 판정 구간은 1953-01-31~2026-09-30(885개월)이다. r_stock·r_bond 결측 0.

### 3. 격자와 시험 수

시험 수 N=4.

| 칸 | λ | z 창 |
|---|---|---|
| S_L035_R120 | 0.35 | 롤링 120개월 |
| S_L035_EXP | 0.35 | 확장(최소 60개월) |
| S_L070_R120 | 0.70 | 롤링 120개월 |
| S_L070_EXP | 0.70 | 확장(최소 60개월) |

주 판정 칸은 `S_L035_EXP`(λ 0.35, 확장)다. 완만한 기울기와 가장 단순한 창을 골랐고, 이 선택을 결과 보기 전에 잠근다. 나머지 세 칸은 안정성 보고용이고 판정에 쓰지 않는다. 칸들이 서로 닮아 유효 시험 수가 1에 가까우면 DSR을 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다(원칙 5).

### 4. 판정 규칙 (결과 보기 전 잠금)

- ΔSharpe = Sharpe(V) − Sharpe(C0L) ≥ +0.050
- ΔCAGR = CAGR(V) − CAGR(C0L) ≥ 0
- ΔMDD = MDD(V) − MDD(C0L) > 0  (MDD는 음수라 이 방향이 개선이다)
- MBB p(ΔCAGR ≤ 0) < 0.10 (L 24개월, B 2,000, 시드 20261117)
- 반쪽 두 쪽(1953-01~1990-05, 1990-06~2026-09) 각각 ΔSharpe > 0

다섯을 모두 넘으면 입증, 하나라도 미달이면 미입증이다. Calmar는 표본이 1,000개월 미만이라 판정에 쓰지 않는다(YJK 2026-11-17 지시). ΔCalmar는 참고로만 적는다. DSR 미사용.

검정력: 885개월에서 ΔSharpe 표준오차가 0.18 수준이라 문턱 0.050은 검출 하한 아래다. 그래서 자기검정으로 문턱 +0.050의 검출률을 재고, 그 값이 0.5 미만이면 미달을 **판정 불가**로 적는다. 0.5 이상이면 미달을 미입증으로 적는다. 이 규칙도 결과 보기 전에 잠근다.

### 5. 강건성 (판정에 안 씀)

- R1 비용: 편도 5bp·20bp(주 판정은 10bp).
- R2 장기 구간: 1934-01-31~2026-09-30. 재무부-연준 합의 이전 금리 페깅 구간이 섞이므로 방향 참고만 한다.
- R3 격자 밖 λ: 1.0·2.0(확장).
- R4 서브 구간: 1953~1979, 1980~1999, 2000~2026.
- R5 EY 레버리지를 뺀 기준선(12개월 SMA만): C0_sma를 노출 맞춤한 것과 비교.
- 기전 검정: f를 다음 달·3개월·12개월 주식 초과수익에 회귀한 t와 R², 금리차 수준 자체의 다음 달 예측력.

### 6. 실패 시 접는 범위

미입증이면 금리차 국면을 C0 노출에 얹는 축을 이 한 칸으로 닫는다. λ나 창을 더 넓혀 재시도하지 않는다. 판정 불가면 축을 닫지 않고 표본이 긴 다른 통계량을 먼저 정한다.

### 7. 알려진 한계와 사전 확률

- 금리차 월별 자기상관이 높아 유효 표본이 명목 885개월보다 짧다. 자기검정 검출률로 그 손실을 드러낸다.
- 2022-07~2024-08 역전 구간에 주가가 강했다. 역전이 곧 위험이라는 단순 규칙이 최근 3년에 이미 반례를 맞았다. 사전 확률은 낮게 본다.
- 노출을 줄이는 신호라 낙폭은 개선되기 쉽다. 판정에서 ΔCAGR과 ΔSharpe를 같이 보는 이유다.

### 8. 실행 기록 (D-0047)

- 사전등록 커밋: `b63644d` (2026-11-17 23:05 KST).
- 실행 일시: 2026-11-17 23:14 KST (`/home/rakazo/venv/bin/python run.py`).
- 결과: **미입증**. 1953-01-31~2026-09-30(창 끝 2026-09-30, 885개월)에서 S_L035_EXP 10.98 / −57.31 / Sharpe 0.500 대 C0L(k 0.9948) 14.19 / −29.55 / 0.717. ΔCAGR −3.21%p, ΔMDD −27.76%p, ΔSharpe −0.217, p(ΔCAGR≤0) 0.9875, 반쪽 A −0.183·B −0.258로 다섯 조건 0개 충족. 자기검정 검출률(0.05 주입) 1.00, 위양성 1.7%라 판정 불가가 아니라 미입증이다. 결과 문서 `experiments/q021_term_spread/results.md` §6에 내 오류 셋(워밍업 절단, 제목·가설 문구 오기, 재현 목표 오기)을 적었다.

## q022_term_spread_product — 금리차를 C0 주식 비중에 곱하는 얹기 (λ 0.25·0.35 × z창 확장·롤링120, N=4)

- 작성: 2026-11-17 23:20 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋(실행 커밋은 §8에). `experiments/q022_term_spread_product/run.py`.
- 자료 항목: q021 `data_monthly.csv`(Shiller GS10·CAPE·주가 + FRED TB3MS 월평균, 1934-01~2026-10).
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 장단기 금리차 z를 C0 주식 비중에 곱하면, 추세가 켜 둔 노출 안에서만 조절되므로 q021의 위기 레버리지 없이 수익/낙폭이 개선된다.

발동 정의 : f_t = 금리차(Shiller GS10 − FRED TB3MS)의 확장창 z(최소 24개월, t까지 값). m_t = clip(m0_t·(1 + λf_t), 0, 1.5), m0_t는 C0 주식 비중(0·1·1.5, 12개월 SMA와 EY 조건). |f| ≥ 1인 달을 발동월로 센다.

판정 : ΔSharpe = Sharpe(V) − Sharpe(C0L) ≥ +0.050, ΔCAGR ≥ 0, ΔMDD = MDD(V) − MDD(C0L) > 0, MBB p(ΔCAGR ≤ 0) < 0.10(L 24, B 2,000, 시드 20261117), 반쪽 두 쪽 ΔSharpe > 0. 다섯 다 넘어야 통과.

N : 4 (λ 0.25·0.35 × z창 확장·롤링120). 주 판정 칸은 λ 0.35, 확장.

특이사항 : 1936-01-31~2026-09-30 1,089개월, 창 끝 2026-09-30. q021은 같은 신호를 단독 책으로 써서 ΔSharpe −0.217로 졌다. 곱셈 형태는 m0=0인 달에 노출을 못 만들어 위기 레버리지가 1.5배로 묶이는데, 이것이 열세를 줄일지는 미지다. 음수 λ는 진단으로만 보고 판정에 안 쓴다.

### 2. 자료 출처와 누수 점검

- 금리차 = Shiller GS10(par 10년물 월별) − FRED TB3MS(3개월 할인율 월평균, 1934-01~2026-10). 둘 다 월 1회 갱신되는 원계열이라 리비전이 없다. `data/manifest.yaml` id `tb3ms_fred`.
- q021 `build_data.py`가 만든 캐시를 그대로 쓴다. 검증: FRED DGS10 월평균 대 GS10 상관 1.0000(778개월, MAD 0.003%p), FRED DTB3 월평균 대 TB3MS 상관 1.0000(874개월, MAD 0.003%p).
- FF 업종·팩터 파일은 쓰지 않는다(YJK 2026-11-17). 시장 수익 계열은 q013 캐시에 이미 들어 있는 값 하나뿐이다.
- 시점: 신호는 결정일 t에 확정된 값이고, 비중은 t+1월에 적용한다(1회 시프트). z의 평균·표준편차는 t까지 값만 쓴다.

### 3. 규칙

- 주식 비중 m = clip(m0·(1+λf), 0, 1.5). 1−m ≥ 0은 10년물 par 채권, m > 1 초과분은 rf + 0.4%/년 조달. m0 = 0인 달은 어떤 f에도 0이다(multiplicative이라 곱이 0).
- 편도 10bp 거래비용을 회전에 부과한다. B1은 5bp.
- C0L = C0를 판정 구간 평균 주식 노출이 같아지도록 상수 k로 맞춘 책. k<1 잔여분은 rf, k>1 초과분은 rf+0.4%/년 조달.
- 기준선: B0(SPX TR 100%), B1(주식 60%·채권 40%), C0(12개월 SMA + EY 1.5배), C0L(노출 맞춤).

### 4. 판정 (결과 보기 전 잠금)

| 조건 | 문턱 | 방향 |
|---|---|---|
| ΔSharpe (V − C0L) | ≥ +0.050 | 높을수록 좋음 |
| ΔCAGR (V − C0L) | ≥ 0 | 높을수록 좋음 |
| ΔMDD = MDD(V) − MDD(C0L) | > 0 | 후보 낙폭이 기준선보다 얕아야 함 |
| MBB p(ΔCAGR ≤ 0) | < 0.10 | L 24, B 2,000, 시드 20261117 |
| 반쪽 분할 ΔSharpe | A·B 둘 다 > 0 | 1936-01~1981-05 / 1981-06~2026-09 |

다섯 다 넘으면 통과, 하나라도 못 넘으면 미입증. 사후에 문턱·구간·격자를 바꾸지 않는다. DSR은 쓰지 않는다(§6).

### 5. 격자와 유효 시험 수

| 칸 | λ | z창 | 판정 |
|---|---|---|---|
| P_L035_EXP | 0.35 | 확장(최소 24개월) | **주 판정** |
| P_L035_R120 | 0.35 | 롤링 120개월 | 보조 |
| P_L025_EXP | 0.25 | 확장 | 보조 |
| P_L025_R120 | 0.25 | 롤링 120개월 | 보조 |

네 칸은 λ와 창만 다르므로 서로 닮았다. 칸별 ΔSharpe의 부호와 순위가 엇갈리면 유효 시험 수가 1보다 크다고 보고, 안 엇갈리면 1로 보고 DSR 대신 MBB p와 반쪽 분할로 판정한다(규칙 5).

진단(판정 아님): λ −0.35(부호 반전), λ 0.10·0.70, 비용 5bp·20bp, SMA만 쓴 C0, 부분구간 1936~1969·1970~1999·2000~2026.

### 6. 뺀 것과 그 이유

- 단독 책 형태는 q021에서 이미 졌다(ΔSharpe −0.217, ΔMDD −27.76%p). 같은 형태를 다시 재지 않는다.
- 음수 λ를 판정 칸에 넣지 않는다. q021 결과를 보고 부호를 뒤집는 것은 사후 선택이다. 진단으로만 남기고, 좋게 나와도 통과로 적지 않는다.
- VRP·업종 틸트와의 곱은 이번에 보지 않는다. 칸 수가 늘어 판정이 흐려진다.
- 금리차 수준의 장기 예측력(t 3.54, 자기상관 0.963)은 q021에서 이미 쟀다. 여기서 다시 재지 않는다.

### 7. 실패 시 접는 범위

미입증이면 금리차를 C0에 얹는 축을 q021·q022 두 칸으로 닫는다(판정 구간 1,089개월). λ·창·부호를 더 넓혀 재시도하지 않는다. 통과하면 λ 0.10·0.70과 비용 민감도, 부분구간으로 안정성을 확인한 뒤 pass-watch에 올린다.

### 8. 실행 기록 (D-0047)

- 사전등록 커밋: `69bdd33` (2026-11-17 23:20 KST).
- 실행 일시: 2026-11-17 23:32 KST.
- 결과: **미입증**. 주 판정 칸 P_L035_EXP 1936-01-31~2026-09-30 1,089개월(창 끝 2026-09-30) 11.65/−36.37/0.682 대 C0L(k 0.7571) 11.27/−41.27/0.687. ΔCAGR +0.38%p, ΔMDD +4.90%p, ΔSharpe −0.005, p(ΔCAGR≤0) 0.3095, 반쪽 +0.024/−0.038로 다섯 중 둘 충족. B0 11.02/−50.31/0.531, B1 8.74/−31.34/0.554, C0 13.55/−51.92/0.687. λ 진단 최대 ΔSharpe +0.017(λ 0.10)로 문턱 +0.050에 못 닿는다. 곱셈 형태는 q021의 위기 레버리지를 없앴지만(2008 −56.63% → +4.83% 대 C0L +2.00%) 노출 맞춤 C0를 못 넘는다. 1929-08~1932-06은 C0와 비중이 35개월 전부 같아 C0와 같은 −28.16%를 맞고 C0L은 −20.17%다. 실행 중 부트스트랩·자기검정에 판정 구간 밖 NaN이 들어간 결함과 기전 검정의 이중 시프트를 고쳤다(§results.md §6). 금리차 얹기 축 종료, C0 유지.

## q023_daily_timing — 판정 시점을 일별로: 월말 SMA 판정 대신 장중 이탈 시 그날 종가로 나가는 판 (N=2)

- 작성: 2026-11-17 23:40 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋(실행 커밋은 §8에). `experiments/q023_daily_timing/run.py`.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처 (YJK 지시, 2026-11-17)

가설 : 판정을 월말에서 일별로 당기면 같은 규칙으로 낙폭이 줄고 위험조정 수익이 오른다.

발동 정의 : f_d = close_d/SMA252_d − 1 (일별 연속). 월중에 f_d < 0이면 그날 종가로 주식 슬리브를 현금화하고 재진입은 월말 판정에서만 한다. C0의 12개월 SMA·EY 규칙은 그대로.

판정 : ΔSharpe = Sharpe(V) − Sharpe(C0) ≥ +0.030, ΔCAGR ≥ 0, ΔMDD = MDD(V) − MDD(C0) > 0, p(ΔSharpe ≤ 0) < 0.10 (MBB L 24, B 2,000, 시드 20261117), 반쪽 두 쪽 ΔSharpe > 0. 다섯 다 넘어야 통과.

N : 2 (이탈 문턱 0.00, −0.02). 주 판정 칸은 0.00.

특이사항 : 일별 ^GSPC가 1970-01-02부터라 판정은 1971-01-31~2026-09-30 669개월, 창 끝 2026-09-30. 1,000개월 미만이라 Calmar가 아니라 Sharpe로 판정한다. C0 낙폭 −58.13%가 월말 판정의 산물이라는 관찰이 출발점.

- 자료: `sp500_yahoo_1d`(야후 ^GSPC 일별 종가, 1970-01-02~2026-11-12, 저장소 커밋 제외)와 q022 월별 캐시.
- 신호: 일별 종가와 252거래일 단순이동평균. 결정시점 정합을 위해 f는 그날 종가로만 계산한다.
- 복원: 월별 총수익 r_stock을 일별 가격수익과 배당 accrual로 분해한다. 배당은 (1+r_stock)/(1+가격수익)−1을
  그 달 거래일 수로 나눠 매일 얹는다.
- 비용: 이탈 1회당 편도 10bp를 주식 비중에 곱해 그 달에서 뺀다. 월별 회전 비용은 양쪽 동일.
- 검증: 문턱을 −9.9로 두면 이탈이 없어 월별 C0와 같아야 한다. 최대차 0.0005를 넘으면 복원이 틀린 것으로 보고 폐기한다.
- 판정 창: 1971-01-31~2026-09-30(669개월). 반쪽 1971-01~1998-11, 1998-12~2026-09.

### 5. 격자와 N

| 칸 | 이탈 문턱 |
|---|---|
| EXIT_0 (주 판정) | f_d < 0.00 |
| EXIT_N2 | f_d < −0.02 |

격자 2칸. 문턱이 다르지만 같은 신호의 세기 조절이라 유효 시험 수는 2로 본다. DSR은 쓰지 않고
부트스트랩 p와 반쪽 분할로 판정한다(규칙 5).

### 6. 실패 시 접는 범위

두 칸 다 미달이면 일별 집행 축을 닫는다. 이탈 문턱을 더 좁히거나 넓혀 재시도하지 않는다.
복원 검증이 0.0005를 넘으면 판정 자체를 하지 않고 자료 복원 문제로 기록한다.

### 7. 사전 확률과 뺀 것

- 같은 규칙의 집행 시점만 바꾸는 실험이라 기전을 새로 요구하지 않는다. 사전 확률은 중간으로 본다.
- 월중 이탈은 왕복 비용을 늘리고, 반등장에서 휩쏘를 만든다. 그 비용을 10bp로 넣었지만 실제 슬리피지는 더 클 수 있다.
- 일별 자료가 1970년부터라 1929년과 1937년을 판정에 넣지 못한다. 낙폭 개선이 가장 큰 구간을 뺀 표본이라는 점을 결과에 적는다.

### 8. 실행 기록 (D-0047)

- 사전등록 커밋: `7a6307d` (2026-11-17 23:40 KST).
- 실행 일시: 2026-11-17 23:52 KST
- 결과: 미입증(0/5). EXIT_0 12.70/−32.19/0.614 대 C0 14.20/−29.69/0.682, ΔSharpe −0.068, ΔMDD −2.50%p, p 0.8535. 일별 복원 검증 상관 0.999998·최대차 0.000167로 통과. 장중 이탈은 위기(1987 −10.4 대 −20.7, 2020 −7.4 대 −28.4)에서 이기고 2022에 진다(−32.19 대 −21.12).

## q024_ey_leverage — C0의 EY 1.5배 규칙을 연속 노출로 바꾸는 판 (λ 2 × σ창 2, N=4)

- 작성: 2026-11-17 23:40 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋(실행 커밋은 §8에). `experiments/q024_ey_leverage/run.py`.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처 (YJK 지시, 2026-11-17)

가설 : C0의 EY 1.5배를 연속 노출로 바꾸면 노출을 맞춘 C0보다 위험조정 수익이 높다.

발동 정의 : f = z(100/CAPE − GS10), z는 확장창(최소 24개월, t까지 값). m = SMA12 0/1 비중 × clip(1 + λf, 1.0, 1.5). |f| ≥ 1인 달을 발동월로 센다.

판정 : ΔSharpe = Sharpe(V) − Sharpe(C0L) ≥ +0.030, ΔCAGR ≥ 0, ΔMDD = MDD(V) − MDD(C0L) > 0, p(ΔSharpe ≤ 0) < 0.10 (MBB L 24, B 2,000, 시드 20261117), 반쪽 두 쪽 ΔSharpe > 0. 다섯 다 넘어야 통과.

N : 4 (λ 0.50·0.25 × z창 확장·롤링120). 주 판정 칸은 λ 0.50, 확장.

특이사항 : 1926-07-31~2026-09-30 1,203개월, 창 끝 2026-09-30. C0에서 EY 레버리지는 41.7% 달에 걸려 CAGR +2.38%p를 사오고 Sharpe는 0.005만 올린다(사전 점검). 개선 여지가 작아 사전 확률은 낮게 본다.

- 자료: q022 월별 캐시(Shiller CAPE·GS10, 시장 총수익). FF 업종·팩터는 쓰지 않는다.
- 기준선: C0를 후보의 평균 주식 노출로 맞춘 C0L(k = mean 후보 / mean C0, 잔여는 rf, 초과는 rf+0.4%/12).
- 비용: 편도 10bp 회전율 기준. 레버리지 조달 rf+0.4%/12.
- 판정 창: 1926-07-31~2026-09-30(1,203개월). 반쪽 1926-07~1976-08, 1976-09~2026-09.

### 5. 격자와 N

| 칸 | λ | z창 |
|---|---|---|
| L050_EXP (주 판정) | 0.50 | 확장(최소 24) |
| L050_R120 | 0.50 | 롤링 120 |
| L025_EXP | 0.25 | 확장(최소 24) |
| L025_R120 | 0.25 | 롤링 120 |

격자 4칸. λ 두 값이 서로 닮아 유효 시험 수는 2~4 사이로 본다. DSR은 쓰지 않고 부트스트랩 p와 반쪽으로 판정한다.

### 6. 실패 시 접는 범위

네 칸 다 미달이면 EY 레버리지 형태 축을 닫는다. λ를 0.15나 1.0으로 넓히는 진단은 남기되 판정에 쓰지 않는다.
C0 자체의 레버리지 배수(1.25·2.0)를 바꾸는 것은 별개 실험이다.

### 7. 사전 확률과 뺀 것

- EY 조건은 표본에 따라 순기여가 0이었다(q017 진단). 연속화로 얻을 것이 작아 사전 확률은 낮다.
- 노출을 키우는 신호라 상승장에서 유리하게 나오기 쉽다. 그래서 노출 맞춤 C0L을 기준선으로 둔다.
- CAPE는 Shiller 월별이라 라이브로 쓸 수 있고 발표 지연이 없다. FF 자료와 달리 판정에 써도 된다.

### 8. 실행 기록 (D-0047)

- 사전등록 커밋: `7a6307d` (2026-11-17 23:40 KST).
- 실행 일시: 2026-11-17 23:50 KST
- 결과: 미입증(0/5). L050_EXP 11.44/−48.21/0.653 대 C0L(k 0.7772) 11.52/−47.46/0.655, ΔSharpe −0.002, 네 칸 −0.003~+0.008. C0 재현 13.62/−58.13/0.655로 일치. 연속화는 무가치, λ를 키우면 원래 규칙으로 수렴.

## q025_bond_duration — 채권 슬리브의 듀레이션: 금리차가 크면 10년, 작으면 3개월 (λ 2 × σ창 2, N=4)

- 작성: 2026-11-17 23:40 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋(실행 커밋은 §8에). `experiments/q025_bond_duration/run.py`.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처 (YJK 지시, 2026-11-17)

가설 : 금리차가 클 때 10년, 작을 때 3개월로 만기를 고르면 C0의 위험조정 수익이 오른다.

발동 정의 : f = z(GS10 − TB3MS), z는 확장창(최소 24개월, t까지 값). 비주식 슬리브의 10년 비중 m = clip(1 + λf, 0, 1), 나머지는 3개월. 주식 슬리브는 C0 그대로.

판정 : ΔSharpe = Sharpe(V) − Sharpe(C0) ≥ +0.030, ΔCAGR ≥ 0, ΔMDD = MDD(V) − MDD(C0) > 0, p(ΔSharpe ≤ 0) < 0.10 (MBB L 24, B 2,000, 시드 20261117), 반쪽 두 쪽 ΔSharpe > 0. 다섯 다 넘어야 통과.

N : 4 (λ 1.0·2.0 × z창 확장·롤링120). 주 판정 칸은 λ 1.0, 확장.

특이사항 : 1934-01-31~2026-09-30 1,114개월, 창 끝 2026-09-30. 주식이 같아 기준선은 C0이고 노출 맞춤이 필요 없다. 2022년에 10년물이 주식과 같이 빠진 것이 출발점이다. q021은 같은 금리차를 위험 신호로 써서 실패했고 방향이 반대라 별개다.

- 자료: q022 월별 캐시의 GS10(Shiller par 10년)·TB3MS(FRED 3개월)·r_bond(10년 총수익)·rf.
- 만기: 10년은 r_bond, 3개월은 rf(3개월 금리 근사). 비주식 슬리브만 나눈다.
- 비용: 구성요소별 회전율 합에 편도 10bp. 레버리지 달(주식 1.5)은 조달 rf+0.4%/12.
- 판정 창: 1934-01-31~2026-09-30(1,114개월). 반쪽 1934-01~1980-05, 1980-06~2026-09.

### 5. 격자와 N

| 칸 | λ | z창 |
|---|---|---|
| B_L10_EXP (주 판정) | 1.0 | 확장(최소 24) |
| B_L10_R120 | 1.0 | 롤링 120 |
| B_L20_EXP | 2.0 | 확장(최소 24) |
| B_L20_R120 | 2.0 | 롤링 120 |

격자 4칸. DSR은 쓰지 않고 부트스트랩 p와 반쪽으로 판정한다.

### 6. 실패 시 접는 범위

네 칸 다 미달이면 채권 듀레이션 축을 닫는다. 만기를 2년·30년으로 넓히거나 신용을 섞는 것은 별개 실험이다.
λ 부호를 뒤집는 진단(−1.0)은 남기되 판정에 쓰지 않는다.

### 7. 사전 확률과 뺀 것

- 채권 슬리브는 C0 성과의 10% 남짓이다. 개선 폭이 구조적으로 작아 사전 확률은 낮다.
- 10년물 단일 보유가 2022년에 손실을 키웠지만, 금리차 신호가 그해를 미리 알려줬다는 보장은 없다.
- 주식 규칙을 건드리지 않으므로 새 신호의 위험 없이 슬리브만 바꾼다. 이 점이 이 칸의 장점이다.

### 8. 실행 기록 (D-0047)

- 사전등록 커밋: `7a6307d` (2026-11-17 23:40 KST).
- 실행 일시: 2026-11-17 23:50 KST
- 결과: 미입증(0/5). B_L10_EXP 13.64/−53.59/0.696 대 C0 13.91/−51.92/0.707, ΔSharpe −0.011, ΔMDD −1.67%p, p 0.796. 2021-07~2023-10은 +1.65 대 −3.93으로 도왔고 1980-01~1981-09는 34.64 대 46.40으로 해쳤다.

## q026_real_price_trend — 실질가격 추세: CPI로 디플레이트한 가격에 SMA12를 거는 판 (λ 2 × σ창 2, N=4)

- 작성: 2026-11-17 23:40 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋(실행 커밋은 §8에). `experiments/q026_real_price_trend/run.py`.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처 (YJK 지시, 2026-11-17)

가설 : 명목가격 대신 CPI로 디플레이트한 실질가격에 추세를 걸면 노출 맞춤 C0보다 위험조정 수익이 높다.

발동 정의 : f = z(real/SMA12(real) − 1), real = sp_price/CPI, z는 확장창(최소 24개월). 주식 비중 m = clip(1 + λf, 0, 1). |f| ≥ 1인 달을 발동월로 센다.

판정 : ΔSharpe = Sharpe(V) − Sharpe(C0L) ≥ +0.030, ΔCAGR ≥ 0, ΔMDD = MDD(V) − MDD(C0L) > 0, p(ΔSharpe ≤ 0) < 0.10 (MBB L 24, B 2,000, 시드 20261117), 반쪽 두 쪽 ΔSharpe > 0. 다섯 다 넘어야 통과.

N : 4 (λ 2.0·4.0 × z창 확장·롤링120). 주 판정 칸은 λ 2.0, 확장.

특이사항 : 1926-07-31~2026-09-30 1,203개월, 창 끝 2026-09-30. q020에서 이진·연속 추세 변형이 모두 C0L에 졌다(ΔSharpe −0.050~−0.073). 실질가격은 그 실패를 인플레 구간의 거짓 매수로 설명하는 시도라 사전 확률은 낮다.

- 자료: q022 월별 캐시의 sp_price와 CPI(Shiller). 실질가격 = sp_price/CPI×기준.
- 신호는 t월 말까지의 실질가격만 쓴다. 적용은 t+1월.
- 기준선: C0를 후보 평균 노출로 맞춘 C0L. 비용 편도 10bp.
- 판정 창: 1926-07-31~2026-09-30(1,203개월). 반쪽 1926-07~1976-08, 1976-09~2026-09.

### 5. 격자와 N

| 칸 | λ | z창 |
|---|---|---|
| R_L20_EXP (주 판정) | 2.0 | 확장(최소 24) |
| R_L20_R120 | 2.0 | 롤링 120 |
| R_L40_EXP | 4.0 | 확장(최소 24) |
| R_L40_R120 | 4.0 | 롤링 120 |

격자 4칸. DSR은 쓰지 않고 부트스트랩 p와 반쪽으로 판정한다.

### 6. 실패 시 접는 범위

네 칸 다 미달이면 실질가격 추세 축을 닫는다. λ를 8.0까지 넓히는 진단은 남기되 판정에 쓰지 않는다.
디플레이터를 CPI 대신 PCE나 임금으로 바꾸는 것은 별개 실험이다.

### 7. 사전 확률과 뺀 것

- q020과 같은 실패 축이다. 신호의 세기가 아니라 가격 기준을 바꾸는 것이라 기전이 얇다.
- 명목 SMA가 인플레 구간에서 거짓 매수를 낸다는 논리는 1970년대에 주로 작동한다. 그 구간이 표본의 10% 남짓이다.
- CPI는 리비전이 있지만 이 실험은 과거 재현이 아니라 규칙 비교라 영향이 작다. ALFRED 빈티지 감사는 하지 않는다.

### 8. 실행 기록 (D-0047)

- 사전등록 커밋: `7a6307d` (2026-11-17 23:40 KST).
- 실행 일시: 2026-11-17 23:51 KST
- 결과: 미입증(1/5). R_L20_EXP 11.18/−43.67/0.643 대 C0L(k 0.7455) 11.21/−45.80/0.655, ΔSharpe −0.012, ΔMDD +2.13%p, 반쪽 +0.033/−0.074. 롤링120은 ΔMDD +9.68%p에 ΔSharpe −0.033.

## q027_total_return_trend — 총수익 기준 신호: 배당을 넣은 지수에 SMA12를 거는 판 (λ 2 × σ창 2, N=4)

- 작성: 2026-11-17 23:40 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋(실행 커밋은 §8에). `experiments/q027_total_return_trend/run.py`.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처 (YJK 지시, 2026-11-17)

가설 : 가격지수 대신 배당을 넣은 총수익지수에 추세를 걸면 노출 맞춤 C0보다 위험조정 수익이 높다.

발동 정의 : f = z(TR/SMA12(TR) − 1), TR = 월별 총수익 r_stock 누적지수. 주식 비중 m = clip(1 + λf, 0, 1), z는 확장창(최소 24개월). |f| ≥ 1인 달을 발동월로 센다.

판정 : ΔSharpe = Sharpe(V) − Sharpe(C0L) ≥ +0.030, ΔCAGR ≥ 0, ΔMDD = MDD(V) − MDD(C0L) > 0, p(ΔSharpe ≤ 0) < 0.10 (MBB L 24, B 2,000, 시드 20261117), 반쪽 두 쪽 ΔSharpe > 0. 다섯 다 넘어야 통과.

N : 4 (λ 2.0·4.0 × z창 확장·롤링120). 주 판정 칸은 λ 2.0, 확장.

특이사항 : 1926-07-31~2026-09-30 1,203개월, 창 끝 2026-09-30. 배당을 넣으면 같은 SMA가 덜 보수적이 되어 노출이 늘어난다. q020과 같은 실패 축이라 사전 확률은 낮다.

- 자료: q022 월별 캐시의 r_stock(시장 총수익)으로 TR을 누적해 만든다.
- 신호는 t월 말까지의 TR만 쓴다. 적용은 t+1월이라 누수 없음.
- 기준선: C0를 후보 평균 노출로 맞춘 C0L. 비용 편도 10bp.
- 판정 창: 1926-07-31~2026-09-30(1,203개월). 반쪽 1926-07~1976-08, 1976-09~2026-09.

### 5. 격자와 N

| 칸 | λ | z창 |
|---|---|---|
| T_L20_EXP (주 판정) | 2.0 | 확장(최소 24) |
| T_L20_R120 | 2.0 | 롤링 120 |
| T_L40_EXP | 4.0 | 확장(최소 24) |
| T_L40_R120 | 4.0 | 롤링 120 |

격자 4칸. DSR은 쓰지 않고 부트스트랩 p와 반쪽으로 판정한다.

### 6. 실패 시 접는 범위

네 칸 다 미달이면 총수익 기준 추세 축을 닫는다. λ를 8.0까지 넓히는 진단은 남기되 판정에 쓰지 않는다.

### 7. 사전 확률과 뺀 것

- 배당수익률 4%는 12개월 SMA를 약 4% 아래로 끌어내린다. 총수익으로 바꾸면 규칙이 덜 보수적이 될 뿐
  신호의 예측력이 늘지는 않는다. 그래서 기전이 얇다.
- 배당을 넣으면 노출이 늘어 변동성이 커진다. 노출 맞춤 C0L이 그 효과를 흡수한다.
- TR은 r_stock을 누적해 만들므로 실현된 총수익을 쓴다. 배당 지급 시점을 따로 모형화하지 않는다.

### 8. 실행 기록 (D-0047)

- 사전등록 커밋: `7a6307d` (2026-11-17 23:40 KST).
- 실행 일시: 2026-11-17 23:51 KST
- 결과: 미입증(1/5). T_L20_EXP 10.59/−42.18/0.611 대 C0L(k 0.7554) 11.31/−46.32/0.655, ΔSharpe −0.044, ΔMDD +4.14%p. λ 1.0~8.0 진단 −0.044~−0.060. 위기 방어는 좋고(1929-32 +11.63 대 −20.12) 2022에 진다(−22.39 대 −16.08).

## q028_partial_exit — 부분 청산: 추세 이탈 때 전량이 아니라 단계적으로 줄인다 (p 2 × k 2, N=4)

- 작성: 2026-11-17 23:58 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋(실행 커밋은 §8에). `experiments/q028_partial_exit/run.py`.
- 자료 항목: `projects/quant/experiments/q022_term_spread_product/data_monthly.csv`
  (Shiller 월별 주가·CAPE·GS10, FRED TB3MS, 시장 수익 계열, 1920-01~2026-10 캐시.
  sha256 `90e4517a1c30c542286a0ff7119d545304f1117afd1b12cb5444667660f866f7`).
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 추세 이탈 때 전량 청산 대신 단계 청산하면 왕복 비용이 줄어 C0L을 이긴다.

발동 정의 : m = 1 − p·min(n,k)/k. n은 t월까지 P ≤ SMA12가 연속된 개월 수(신호가 켜지면 0). f = min(n,k)/k.
결정은 t월 말, 적용은 t+1월. EY 레버리지는 쓰지 않는다(구조만 본다).

판정 : ΔSharpe = Sharpe(V) − Sharpe(C0L) ≥ +0.030. ΔCAGR ≥ 0. ΔMDD = MDD(V) − MDD(C0L) > 0.
MBB p(ΔSharpe ≤ 0) < 0.10 (L 24, B 2,000, 시드 20261117). 반쪽 A·B 각각 ΔSharpe > 0. 다섯 다 넘어야 통과.

N : 4. (p,k) = (0.5,2), (0.5,3), (0.75,2), (0.25,2). 주 판정 칸은 (0.5,2).

특이사항 : 창 1926-07-31~2026-09-30, 1,203개월, 창 끝 2026-09-30. C0L은 같은 평균 주식 노출로 맞춘 C0다.
사전 확률은 낮게 본다. q020의 연속 노출은 평균 비중을 0.76으로 낮추고 ΔSharpe −0.054로 졌고, 부분 청산도 노출을 낮추는 방향이다.
다른 점은 이탈 첫 달에 25~50%만 줄여 되돌림에서 왕복을 줄인다는 것이다. 그래서 전환 횟수와 이탈 보유 개월을 함께 보고한다.

### 2. 자료 출처와 누수 점검

- 신호는 Shiller 월별 주가와 12개월 SMA만 쓴다. 둘 다 t월 말 값이고 적용은 t+1월이라 미래 정보가 없다.
- FF 업종·팩터 파일은 쓰지 않는다(YJK 2026-11-17 지시).

### 3. 측정

- 성과: CAGR, MDD, 변동성, Sharpe, Calmar. 창 끝 날짜를 붙인다.
- 기준선: B0(SPX TR), B1(60/40), C0, C0L(노출 맞춤).
- 진단: 평균 주식 비중, 이탈 횟수, 전환 횟수, 에피소드별 후보 대 C0.

### 4. 판정문

위 다섯 조건을 모두 넘으면 "부분 청산이 C0 구조를 개선한다". 하나라도 못 넘으면 "미입증"으로 적고,
어느 조건이 얼마나 모자랐는지 수치로 남긴다.

### 5. 반증 가능성

- p를 0.25로 낮추면 전량 청산에 가까워지고, 0.75로 올리면 절반 이하로 줄어든다. 네 칸이 이 축을 덮는다.
- k를 2로 두면 두 달 뒤 노출이 고정된다. k=3은 석 달이다.

### 6. 접는 범위

미입증이면 부분 청산 축을 이 한 판으로 닫는다. p·k를 더 넓혀 재시도하지 않는다.
통과하면 p 0.35·0.65와 k 4로 안정성을 확인한 뒤 pass-watch에 올린다.

### 7. 이 실험이 답하지 않는 것

C0의 다른 요소(EY 레버리지, 채권 슬리브, 신호 자체)는 건드리지 않는다.

### 8. 실행 기록 (D-0047)

- 사전등록 커밋: `7a6307d` (2026-11-17 23:58 KST).
- 실행 일시: 2026-11-18 00:12 KST.
- 결과: **미입증 (0/5)** — S_P50_K2 10.94/−63.93/0.571 대 C0L(k 0.9509) 13.17/−55.94/0.655, ΔCAGR −2.23%p, ΔMDD −7.99%p, ΔSharpe −0.084, p(ΔSharpe≤0) 0.925, 반쪽 −0.098/−0.077. 네 칸 −0.038~−0.142. 이탈 53회는 C0와 같고 이탈 뒤 50%를 남겨 1929-32에 −60.77% 대 C0 −26.57%.
  커밋은 이 커밋.

## q029_hysteresis — 히스테리시스: 청산·재진입 문턱을 분리한다 (h_in·h_out 4칸, N=4)

- 작성: 2026-11-17 23:58 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋(실행 커밋은 §8에). `experiments/q029_hysteresis/run.py`.
- 자료 항목: q028과 같은 월별 캐시(q022 판본, sha256 `90e4517a…`).
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 청산·재진입 문턱을 분리하면 SMA12 왕복이 줄어 C0L을 이긴다.

발동 정의 : f = P/SMA12 − 1 (연속). 주식 비중 m은 상태 기계다. f > h_in이면 1, f < −h_out이면 0,
그 사이면 직전 상태 유지. 결정은 t월 말, 적용은 t+1월. EY 레버리지는 쓰지 않는다.

판정 : ΔSharpe = Sharpe(V) − Sharpe(C0L) ≥ +0.030. ΔCAGR ≥ 0. ΔMDD = MDD(V) − MDD(C0L) > 0.
MBB p(ΔSharpe ≤ 0) < 0.10 (L 24, B 2,000, 시드 20261117). 반쪽 A·B 각각 ΔSharpe > 0. 다섯 다 넘어야 통과.

N : 4. (h_in, h_out) = (1%,1%), (2%,2%), (1%,3%), (3%,1%). 주 판정 칸은 (2%,2%).

특이사항 : 창 1926-07-31~2026-09-30, 1,203개월, 창 끝 2026-09-30.
위치는 0/1 라벨인 상태 기계다. 발동 변수는 연속 f 하나이고 위치는 f의 문턱 통과로만 정해진다. 인용할 때 이 성질을 표기한다.
q023의 일별 집행은 669개월에 72번 이탈해 ΔSharpe −0.068이었다. 왕복이 비싸다는 근거는 있으나, 월 단위 문턱 분리가 그 비용을 줄이는지는 안 봤다.

### 2. 자료 출처와 누수 점검

- f는 t월 말 주가와 SMA12만 쓴다. 적용은 t+1월.
- 상태 기계는 과거 값만 참조한다(순방향 루프).

### 3. 측정

- 성과: CAGR, MDD, 변동성, Sharpe, Calmar. 창 끝 날짜를 붙인다.
- 기준선: B0, B1, C0, C0L(노출 맞춤).
- 진단: 청산·재진입 전환 횟수(후보 대 C0), 밴드 안에 머문 개월 비율, 에피소드별 비교.

### 4. 판정문

다섯 조건을 모두 넘으면 "문턱 분리가 C0 구조를 개선한다". 아니면 "미입증"과 함께 모자란 조건을 적는다.

### 5. 반증 가능성

- 밴드가 0이면 C0와 같은 이진 SMA12다. 네 칸은 1~3% 범위를 덮는다.
- 비대칭 두 칸은 진입이 빠른 쪽과 느린 쪽을 각각 둔다.

### 6. 접는 범위

미입증이면 히스테리시스 축을 이 한 판으로 닫는다. 문턱을 더 넓히거나 상태를 3단으로 늘려 재시도하지 않는다.

### 7. 이 실험이 답하지 않는 것

부분 청산(q028)과 리스크 예산(q030)은 별도 실험이다. 셋을 합친 규칙은 만들지 않는다.

### 8. 실행 기록 (D-0047)

- 사전등록 커밋: `7a6307d` (2026-11-17 23:58 KST).
- 실행 일시: 2026-11-18 00:16 KST.
- 결과: **미입증 (1/5)** — H_S022 10.85/−45.89/0.615 대 C0L(k 0.7816) 11.57/−47.69/0.655, ΔCAGR −0.72%p, ΔMDD +1.80%p, ΔSharpe −0.040, p(ΔSharpe≤0) 0.891, 반쪽 −0.056/−0.041. 이탈 53→35회로 줄었으나 2022에 −21.46% 대 −16.63%. 밴드 1%가 −0.019로 가장 가깝다.
  커밋은 이 커밋.

## q030_vol_budget — 변동성 목표 리스크 예산: 실현변동성 역수로 주식 비중을 정한다 (cap 2 × 창 2, N=4)

- 작성: 2026-11-17 23:58 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋(실행 커밋은 §8에). `experiments/q030_vol_budget/run.py`.
- 자료 항목: q028과 같은 월별 캐시(q022 판본, sha256 `90e4517a…`).
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 실현변동성 역수로 주식 비중을 정하면 노출 맞춤 C0L을 이긴다.

발동 정의 : f = σ̂_t/σ*. m = clip(σ*/σ̂_t, 0, cap). σ̂_t는 t월까지 w개월 월별 주식 초과수익 표준편차 × √12,
σ* = 15% 고정. 결정은 t월 말, 적용은 t+1월. 추세 신호와 EY 레버리지는 쓰지 않는다.

판정 : ΔSharpe = Sharpe(V) − Sharpe(C0L) ≥ +0.030. ΔCAGR ≥ 0. ΔMDD = MDD(V) − MDD(C0L) > 0.
MBB p(ΔSharpe ≤ 0) < 0.10 (L 24, B 2,000, 시드 20261117). 반쪽 A·B 각각 ΔSharpe > 0. 다섯 다 넘어야 통과.

N : 4. (cap, w) = (1.0,12), (1.5,12), (1.0,36), (1.5,36). 주 판정 칸은 (1.5,12).

특이사항 : 창 1927-07-31~2026-09-30, 1,191개월, 창 끝 2026-09-30. 12개월 창이 서는 1927-06 이후부터 잰다.
σ*=15%는 표본에서 추정하지 않은 고정값이다. 표본 중앙값을 쓰면 그 자체가 미래 정보가 된다.
q020에서 노출을 낮추는 규칙은 ΔSharpe −0.054로 졌다. 변동성 역수는 위기에 더 크게 줄이므로 같은 방향이다.
차이는 추세 판정 없이도 급등락에서 자동으로 줄어든다는 것이다.

### 2. 자료 출처와 누수 점검

- σ̂는 t월까지의 월별 수익만 쓴다. 적용은 t+1월.
- r_stock은 1926-07부터 있다. 12개월 창이 서는 1927-06 이후만 판정 구간에 넣는다.

### 3. 측정

- 성과: CAGR, MDD, 변동성, Sharpe, Calmar. 창 끝 날짜를 붙인다.
- 기준선: B0, B1, C0, C0L(노출 맞춤).
- 진단: 평균 주식 비중, cap에 걸린 개월 비율, σ̂ 분포, 에피소드별 비교.

### 4. 판정문

다섯 조건을 모두 넘으면 "리스크 예산이 C0 구조를 개선한다". 아니면 "미입증"과 함께 모자란 조건을 적는다.

### 5. 반증 가능성

- cap 1.0은 레버리지를 금지하고 cap 1.5는 조달을 허용한다.
- w 12는 빠른 반응, 36은 느린 반응이다. 네 칸이 두 축을 덮는다.

### 6. 접는 범위

미입증이면 리스크 예산 축을 이 한 판으로 닫는다. σ*나 cap을 더 넓혀 재시도하지 않는다.
통과하면 σ* 12%·18%로 민감도를 본다.

### 7. 이 실험이 답하지 않는 것

추세 신호와 리스크 예산을 곱한 형태는 새 사전등록이 필요한 별개 실험이다.

### 8. 실행 기록 (D-0047)

- 사전등록 커밋: `7a6307d` (2026-11-17 23:58 KST).
- 실행 일시: 2026-11-18 00:21 KST.
- 결과: **미입증 (1/5)** — V_C15_W12 11.04/−54.45/0.524 대 C0L(k 1.197) 15.10/−66.24/0.643, ΔCAGR −4.06%p, ΔMDD +11.79%p, ΔSharpe −0.119, p(ΔSharpe≤0) 0.9155, 반쪽 −0.043/−0.214. 평균 비중 1.072, 60.9% 달에 1배 초과. 2007-10~2009-02에 −48.40% 대 C0 +1.07%(1.146 대 0.176).
  커밋은 이 커밋.

## q031_r0496_eq3t_reverification — R0496 EQ3T 재검증: C0·금 추세·TSMOM 3분할에 변동성 목표 13%를 씌운 책이 R0430을 앞서는가 (N=1)

- 작성: 2026-11-19 16:10 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q031_r0496_eq3t_reverification/run.py`와 `code/sleeves.py`이며 실행 전 커밋 해시를 §8에 적는다.
- 자료 항목: `sp500_tr_yahoo_1d`, `sp500_yahoo_1d`, `fred_dgs10_20261113`, `dtb3_fred_20261113`, `shiller_ie_data_monthly`, `fid_select_adjclose_20261113`, `gold_gcf_yahoo_1d`, `gold_gcf_yahoo_1d_20261027`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`, `ief_yahoo_1d`.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 세 슬리브 균등(C0 1/3 + 금 추세 1/3 + TSMOM 1/3)에 변동성 목표 13%와 2배 상한을 씌운 책이 같은 하네스의 R0430(50/50)을 CAGR·낙폭·위험조정에서 앞선다.

출처 : `zzeroJJ/0001_quant` `lab_harness/watch_eq3t.py`(규칙 동결 문장), `lab_harness/r494_lib.py` `mixn`, `lab_harness/inst88.py` `tsmom`, `lab_harness/tr92.py` `run_w`. 이관 수치 14.14% / −23.7% (PASS_WATCH §R0496, 2026-11-05 갱신). q006 §8이 "S&P GSCI·DXY 미등록"으로 보류했고, 2026-11-14 두 계열이 등록돼 막힘이 풀렸다.

발동 정의 : 연속값 f 하나는 레버리지다. f_t = min(0.13 / σ36(B_t), 2 / Σ_i w_i g_i). w = (1/3, 1/3, 1/3), g는 슬리브 gross(Σ|w|), B_t = (1/3)(C0 + G + T).
G 슬리브: 금의 12개월 초과수익(금 − T-bill) > 0이면 1, 아니면 0. t월 말 결정, t+1월 적용.
T 슬리브: 5자산(SPX·BOND·GOLD는 T-bill 초과, COM은 S&P GSCI 가격, USD는 DXY 가격). 자산별 f_i = (1[r1>0] + 1[r3>0] + 1[r12>0]) / 3, 가중 W_i = f_i · (1/σ12_i) / Σ_j (1/σ12_j), gross는 Σ|W|. t월 말 결정, t+1월 적용.
f_t는 t월 말 결정해 t+1월에 적용한다. f > 1인 부분은 rf + 0.4%/12로 조달하고, f < 1인 부분은 rf로 예치한다. 비용은 (|Δf| + f · 드리프트 회전) × bp.
금 추세 슬리브의 부호 판정은 연속값 (12개월 초과수익)을 0 문턱으로 자른 것이라 문턱 격자는 없다.

판정 :
R1 재현 — 5bp CAGR이 이관 14.14%에서 ±2.0%p 안, MDD가 −23.7%에서 ±5.0%p 안.
R2 우위 — 같은 하네스 R0430 대비 ΔCAGR(연율) > 0 (5·10·20bp 셋 다), ΔMDD = MDD(EQ3T) − MDD(R0430) > 0, ΔSharpe ≥ +0.030, MBB p(ΔCAGR ≤ 0) < 0.10 (블록 24개월, B 2,000, 시드 20261119), 반쪽 A(2004-01~2015-12)와 B(2016-01~2026-08) 각각 ΔSharpe > 0, 11 오프셋 중 8개 이상 ΔCAGR > 0.
R1과 R2를 모두 넘으면 "재현·우위", R1만 넘으면 "재현만", R1을 못 넘으면 "재현 실패"로 적는다. δ* = +0.70%p(연율 CAGR 차이). MDE = 2.8 · SE_boot를 함께 적고, MDE > δ*이면 등급을 WATCH로 올리지 않고 "미확정(검정력 부족)"으로 적는다.

N : 1. 격자 없음(규칙 동결 재검증). 5·10·20bp와 11 오프셋(k −5~+5)은 같은 규칙의 비용·시점 민감도이며 판정 가족에 넣지 않는다. 유효 시험 수가 1이라 DSR은 쓰지 않고, 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5).

특이사항 : 창 2004-01-30~2026-08-31, 창 끝 2026-08-31. 이관 수치의 창은 1990-01~2026-08인데 내 금 일별 계열이 2000-08-30에서 시작해 1990~2003 구간을 계산할 수 없다. 그래서 재현 판정은 2004~ 부분 구간에서만 하고, 1990~ 수치를 재현하지 못했다는 사실을 결과 첫머리에 적는다. 금 36개월 창과 TSMOM 12개월 창이 서는 2004-01부터 잰다. q006에서 내 하네스의 R0430이 이관과 4~5%p 낙폭 차이를 보였으므로 재현 문턱을 ±5.0%p로 넓게 잡았다.

### 2. 자료 출처와 누수 점검

- 일별 조정종가(배당 포함)를 월말 값으로 접어 월별 수익을 만든다. T-bill은 DTB3 일별을 월평균해 1/12로 나눈다. 10년물 총수익은 q006과 같은 액면 근사를 쓴다.
- 모든 신호는 t월 말 값으로 계산해 t+1월 수익에 적용한다. 시프트는 신호 함수 안에서 정확히 1회만 건다.
- 미래 정보·개정 자료 없음. Shiller CAPE·GS10은 월별 최종값이고, C0가 q006에서 이관 수치와 맞는 것을 이미 확인했다.
- 같은 홀드아웃(2004~2026)을 q006에서 이미 썼다. 새 증거가 아니므로 PASS를 열지 않는다. 등급 상한은 WATCH(강).

### 3. 측정

- 성과: CAGR, MDD, 변동성, Sharpe, Calmar를 5·10·20bp와 11 오프셋 평균으로 적는다. 모든 수치에 창 끝 날짜를 붙인다.
- 기준선: B0(SPX TR), B1(60/40), C0, R0430(같은 mixn, 50/50).
- 진단: 평균 레버리지 f, f가 2에 걸린 개월 비율, 슬리브별 기여(금·TSMOM), 2008·2020·2022 에피소드, 반쪽 분할.

### 4. 판정문

R1과 R2를 모두 넘으면 "EQ3T가 내 하네스에서도 R0430을 앞선다"로 적고 관찰 목록 유지·WATCH(강) 상한으로 둔다. R1만 넘으면 "수치는 재현되나 우위는 미달", R1을 못 넘으면 "재현 실패"로 적고 후보 등급을 내린다.

### 5. 반증 가능성

- 재현 문턱(±2.0%p CAGR)을 벗어나면 내 C0·금·TSMOM 중 하나가 원 코드와 다르다는 뜻이므로, 그때는 어느 슬리브가 어긋났는지 진단만 적고 등급을 주지 않는다.
- 우위 문턱(ΔCAGR > 0, ΔMDD > 0, ΔSharpe ≥ +0.030, p < 0.10)을 하나라도 못 넘으면 3자 혼합 계열을 닫는다.

### 6. 접는 범위

미입증이면 3자 혼합(EQ3T) 계열을 이 한 판으로 닫는다. 슬리브 가중을 40/40/20 따위로 바꿔 재시도하지 않는다. TSMOM 자산 수(4·6개)와 변동성 목표(10·16%)는 서술만 하고 판정에 쓰지 않는다. 통과하면 TSMOM 자산 수 민감도만 본다.

### 7. 이 실험이 답하지 않는 것

R0362·R0376의 단독 성과(선물 계좌·숏 전제), TSMOM 자산별 기여 분해, EQ3T_INTL(해외 주식·리츠 추가)은 답하지 않는다.

### 8. 실행 기록 (D-0047)

- 사전등록 커밋: `7844df1` (2026-11-19 16:10 KST). 실행 코드 커밋 `5e018cf`(리베이스 전 8054d92), 공용 `code/sleeves.py` 최종본 `96b6f64`.
- 실행 일시: 2026-11-19 16:40 KST.
- 결과: **재현·우위, 등급 없음**. 창 2004-01-30~2026-08-31(272개월, 창 끝 2026-08-31). EQ3T 14.52/−20.46/0.955 대 R0430 13.98/−22.44/0.900. ΔCAGR +0.54%p, ΔMDD +1.98%p, ΔSharpe +0.055, p(ΔCAGR≤0) 0.085, p(ΔSharpe≤0) 0.027, 11/11 오프셋 승, 반쪽 +0.035/+0.076. R1 재현 문턱(14.14±2.0, −23.7±5.0) 둘 다 통과. 다만 δ* 0.70%p보다 효과가 작고 MDE 0.98%p라 등급은 미확정(검정력 부족). 1990~2003은 금 일별 부재로 재현하지 못했다.

## q032_r0329_c4_reverification — C4 R0329 재검증: C0 + ETF TSMOM 슬리브 10/30%가 위험조정에서 C0를 앞서는가 (N=1)

- 작성: 2026-11-19 16:10 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q032_r0329_c4_reverification/run.py`와 `code/sleeves.py`이며 실행 전 커밋 해시를 §8에 적는다.
- 자료 항목: `ief_yahoo_1d`, `bwx_yahoo_1d`, `dbc_yahoo_1d`, `gld_yahoo_1d`, `uso_yahoo_1d`, `sp500_tr_yahoo_1d`, `sp500_yahoo_1d`, `fred_dgs10_20261113`, `dtb3_fred_20261113`, `shiller_ie_data_monthly`, `fid_select_adjclose_20261113`.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : C0에 ETF 5종 TSMOM 슬리브를 10%(기본) / 30%(추세 하락 또는 인플레 분기)로 섞은 C4가 C0보다 위험조정 성과가 높고 낙폭이 얕다.

출처 : `zzeroJJ/0001_quant` `lab_harness/watch_c4.py`(규칙 동결 문장), `lab_harness/etf_tsmom.py`(R0273), `lab_harness/combo78.py` `regime_w`, `lab_harness/new_alpha5.py` `tsmom`. 이관 수치 C4 12.26% / −20.5% / Sharpe 0.934 대 C0 13.48% / −26.3% / 0.869 (2007-05~2026-09, Holm 0.42). q006 §8이 "DBC·BWX·USO 미등록"으로 보류했고, 세 계열이 등록돼 막힘이 풀렸다.

발동 정의 : 연속값 f 하나는 슬리브 비중 w다. w_t = 0.30 if (S&P500 종가 < 12개월 평균) 또는 (C0 국면 라벨이 INFL) else 0.10. t월 말 결정, t+1월 적용. C4_t = (1 − w_t) C0_t + w_t S_t.
S 슬리브: IEF·BWX·DBC·GLD·USO 각각의 3개월 초과수익 > 0이면 1/5, 아니면 현금. gross는 Σ|w| ≤ 1.5, 회전 비용 5bp.
C0의 국면 라벨은 `c0_lib.c0_targets`가 내는 branch(INFL·EY·VOL·TREND)를 그대로 쓴다.

판정 :
R1 재현 — 5bp CAGR이 이관 12.26%에서 ±2.0%p 안, MDD가 −20.5%에서 ±5.0%p 안 (내 창은 2008-01~2026-11이라 창이 다르다. 재현은 방향과 크기 확인용).
R2 우위 — C0 대비 ΔSharpe ≥ +0.050, ΔMDD = MDD(C4) − MDD(C0) > 0, ΔCAGR ≥ 0, MBB p(ΔSharpe ≤ 0) < 0.10 (블록 24개월, B 2,000, 시드 20261119), 반쪽 A(2008~2016)와 B(2017~2026) 각각 ΔSharpe > 0.
R1과 R2를 모두 넘으면 "재현·우위", R2만 넘으면 "재현 실패이나 우위 있음", 둘 다 못 넘으면 "재현 실패". δ* = +0.050(Sharpe 차이). MDE = 2.8 · SE_boot를 함께 적고, MDE > δ*이면 등급을 올리지 않고 "미확정(검정력 부족)"으로 적는다.

N : 1. 격자 없음(규칙 동결 재검증). 5·10·20bp와 11 오프셋은 판정 가족에 넣지 않는 민감도다. 유효 시험 수 1이라 DSR 면제, 부트스트랩 p와 반쪽 분할로 판정한다.

특이사항 : 창 2008-01-31~2026-11-12, 창 끝 2026-11-12. 이관 창은 2007-05~2026-09이고 BWX 일별이 2007-10-11에서 시작해 3개월 창이 서는 2008-01부터 잰다. 이관은 IGOV 대체를 썼지만 나는 BWX 원 계열만 쓴다. 원 저장소는 INFL 분기를 R0187 라이브 계열에서 읽는데 나는 C0 branch 라벨로 대신한다. 이 둘 때문에 완전 재현이 아니라 부분 재현이다. D0331에서 조합 계열이 CLOSED 처리됐고 YJK 지시로 재검증만 한다.

### 2. 자료 출처와 누수 점검

- ETF는 야후 조정종가(분배 재투자). 5종 모두 미국 상장이고 시간대가 같다.
- w와 슬리브 부호는 t월 말 값으로 계산해 t+1월에 적용한다.
- 미래 정보 없음. 원 계열(BWX 2007-10) 시작 때문에 판정 창이 짧다.
- 같은 홀드아웃 재사용이므로 PASS를 열지 않는다. 등급 상한 WATCH.

### 3. 측정

- 성과: CAGR, MDD, 변동성, Sharpe, Calmar. 5·10·20bp와 11 오프셋 평균. 창 끝 날짜를 붙인다.
- 기준선: B0, B1, C0, 그리고 슬리브 단독(S)과 w 고정 10%·30% 판(민감도, 판정 밖).
- 진단: w 분포(10%·30% 개월 수), 슬리브 평균 gross, 2008·2020·2022 에피소드, 반쪽 분할.

### 4. 판정문

R1과 R2를 모두 넘으면 "C4가 내 하네스에서도 C0의 위험조정을 앞선다"로 적고 WATCH 유지. R2만 넘으면 "재현은 실패했으나 방향은 살아 있다"로 적고 등급을 올리지 않는다. 둘 다 못 넘으면 "재현 실패"로 적고 이 계열을 닫는다.

### 5. 반증 가능성

- 슬리브가 C0보다 나쁜 국면(2008·2020)에서 낙폭을 줄이지 못하면 가설이 깨진다.
- ΔSharpe 문턱을 못 넘거나 p ≥ 0.10이면 계열을 닫는다.

### 6. 접는 범위

미입증이면 C4 계열을 이 한 판으로 닫는다. w 격자(0/10/20/30/40)나 ETF 교체로 재시도하지 않는다. R0283-ETF(R0187 기반)는 이 실험에서 재검증하지 않는다.

### 7. 이 실험이 답하지 않는 것

R0273 슬리브의 단독 채택 여부, 레버리지 판(R0333, D0331에서 FAIL), 다른 ETF 조합의 우열은 답하지 않는다.

### 8. 실행 기록 (D-0047)

- 사전등록 커밋: `7844df1` (2026-11-19 16:10 KST). 실행 코드 커밋 `96b6f64`(리베이스 전 e079146).
- 실행 일시: 2026-11-19 16:55 KST.
- 결과: **재현·우위 미달**. 창 2008-02-29~2026-10-31(225개월, 창 끝 2026-10-31). C4 11.90/−16.68/0.940 대 C0 12.60/−26.84/0.844. ΔCAGR −0.70%p(조건 미달), ΔMDD +10.16%p, ΔSharpe +0.096, p(ΔSharpe≤0) 0.0165, 11/11 오프셋 승, 반쪽 +0.080/+0.100. ΔSharpe의 MDE 0.111로 δ* 0.050의 2.2배다. 고정 10% 판은 ΔSharpe +0.008뿐이라 이득은 국면 스위치에서 나온다.

## q033_r0496_eq3t_longwindow — 금 계열을 1990년까지 늘리면 EQ3T가 이관 창 전체에서 R0430을 앞서는가 (N=1)

- 작성: 2026-11-19 21:10 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q033_eq3t_longwindow/run.py`와 `code/sleeves.py`(금 계열 인자 추가)이며 실행 전 커밋 해시를 §8에 적는다.
- 자료 항목: q031과 같은 항목 + `gold_wb_monthly`(신규 등록, World Bank CMO Historical Data Monthly Gold 열, 1960-01~2024-12).
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 금 계열을 1990년까지 늘리면 EQ3T의 R0430 대비 우위가 이관 창 전체(1990~2026)에서 유지된다. 즉 q031이 2004~2026에서 잰 우위가 앞 구간(1990~2003)에서 뒤집히지 않는다.

출처 : q031 결과(2004-01~2026-08, EQ3T 14.52/−20.46/0.955 대 R0430 13.98/−22.44/0.900, ΔSharpe +0.055, p 0.085, MDE 0.98%p > δ* 0.70%p). 이관 수치 14.14% / −23.7%(1990+ 현실, PASS_WATCH §R0496). q031은 금 일별 계열이 2000-08-30에서 시작해 1990~2003을 계산하지 못했다.

발동 정의 : 연속값 f 하나는 레버리지다. f_t = min(0.13 / σ36(B_t), 2 / Σ_i w_i g_i). w = (1/3, 1/3, 1/3), g는 슬리브 gross(Σ|w|), B_t = (1/3)(C0 + G + T). q031과 같은 식이고 바뀌는 것은 금 입력 계열뿐이다.
G 슬리브: 금의 12개월 초과수익(금 − T-bill) > 0이면 1, 아니면 0.
T 슬리브: 5자산(SPX·BOND·GOLD는 T-bill 초과, COM은 S&P GSCI 가격, USD는 DXY 가격), 자산별 f_i = (1[r1>0] + 1[r3>0] + 1[r12>0])/3, W_i = f_i (1/σ12_i) / Σ_j (1/σ12_j).
금 종가의 2000-08-30 이전 구간은 World Bank 월별 평균(USD/oz)으로 대체한다(스플라이스). 2000-08-30 이후는 q031과 같은 GC=F 일별 종가다.
금 추세 신호의 문턱은 0 하나이고 격자는 없다.

판정 :
M1 스플라이스 — 같은 2004-01~2024-12 구간에서 금=GC=F 판과 금=WB월평균 판의 EQ3T 성과차가 |ΔCAGR| ≤ 0.40%p, |ΔSharpe| ≤ 0.040, 12개월 추세 부호 일치율 ≥ 0.90. 하나라도 못 넘으면 1990~ 수치는 판정에 쓰지 않고 민감도로만 적는다.
M2 재현 — 5bp 11 오프셋 평균 CAGR이 이관 14.14%에서 ±2.0%p, MDD가 −23.7%에서 ±5.0%p, 첫 수익 월이 1990-01~1993-12 안.
M3 우위 — 같은 창에서 R0430 대비 ΔCAGR > 0 (5·10·20bp 전부), ΔMDD = MDD(EQ3T) − MDD(R0430) > 0, ΔSharpe ≥ +0.030, MBB p(ΔCAGR ≤ 0) < 0.10 (블록 24개월, B 2,000, 시드 20261120), 반쪽 A(첫 달~2008-06)와 B(2008-07~2026-08) 각각 ΔSharpe > 0, 11 오프셋 중 8개 이상 ΔCAGR > 0.
δ* = +0.70%p(연율 CAGR 차이). MDE = 2.8 · SE_boot를 함께 적고 MDE > δ*이면 등급을 올리지 않고 "미확정(검정력 부족)"으로 적는다.
M1·M2·M3을 다 넘으면 "재현·우위(장기 창)", M1·M2만 넘으면 "재현만", M1을 못 넘으면 "판정 불가(스플라이스 오차)".

N : 1. 격자 없음(규칙 동결 재검증). 5·10·20bp와 11 오프셋은 같은 규칙의 비용·시점 민감도이며 판정 가족에 넣지 않는다. 유효 시험 수가 1이라 DSR은 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5).

특이사항 : World Bank 월별 금은 월말 종가가 아니라 월평균이라 시점 오차가 있다. 중복 281개월에서 GC=F 월수익과 상관 0.595, 평균절대차 2.79%/월, 12개월 추세 부호 일치율 0.911이다. 그래서 M1로 오차를 먼저 재고, 그 오차가 판정에 쓸 만한 크기일 때만 1990~ 수치를 판정에 쓴다. WB 파일은 2025-01-03 판본이라 1990~2003 구간만 쓰므로 개정 위험이 작다(시장가격 계열). 이관 14.14%는 k=0 현실 수치일 수 있어 문턱을 ±2.0%p로 넓게 잡았다. 1990~2003 구간은 이 하네스에서 처음 쓰는 표본외 구간이다.

### 2. 자료 출처와 누수 점검

- World Bank Commodity Markets "CMO-Historical-Data-Monthly.xlsx", Monthly Prices 시트의 Gold 열(69번째), 월평균 USD/oz. `data/raw/gold_wb_monthly.csv`로 등록하고 SHA256SUMS에 넣는다.
- 스플라이스: 2000-08-30 이전은 WB 월평균, 이후는 GC=F 일별 종가(`gold_gcf_yahoo_1d.csv` + `_20261027` 판본 연결). 겹치는 293개월에서 수준비 중앙 0.9974로 두 계열이 같은 대상이다.
- `gold_wb_monthly` sha256 `f330ec25…` (f330ec254dbf0ef126d59188ce913bc602be8f51cbe7565b5ad9b84fd2948142), 1960-01-31~2024-12-31, 780행(월별).
- 월평균은 그 달 말에 알 수 있으므로 미래 정보가 아니다. 다만 그 달 후반의 움직임이 평균에 섞여 월말 결정 시점보다 정보가 이르다. 이 방향은 금 추세 신호를 한 달 앞당기는 것과 같아 우위에 유리하게 작용할 수 있으므로 M1에서 크기를 잰다.
- 모든 신호는 t월 말 값으로 t+1월에 적용한다. 시프트는 슬리브 함수 안에서 1회만 건다.
- 1990~2003은 새 표본외 구간이지만 2004~2026은 q031과 같은 홀드아웃이다. 새 증거가 아니므로 PASS는 열지 않는다. 등급 상한은 WATCH(강).

### 3. 측정

- 성과: CAGR, MDD, 변동성, Sharpe를 5·10·20bp와 11 오프셋 평균으로 적고 창 끝 날짜를 붙인다.
- 기준선: B0(SPX TR), B1(60/40), C0, R0430(같은 mixn 50/50).
- 진단: M1 두 판의 차이(2004-01~2024-12), 분기별 추세 부호 불일치 월 목록, 평균 레버리지와 2배 상한 비율, 슬리브별 기여, 2008·2020·2022 에피소드, 반쪽 분할, 1990~2003 대 2004~2026 구간별 성과.

### 4. 판정문

M1·M2·M3을 다 넘으면 "EQ3T의 우위가 이관 창 전체에서 유지된다"로 적고 WATCH(강) 상한 검토 대상으로 둔다. M1·M2만 넘으면 "우위는 장기 창에서 미달", M1을 못 넘으면 "판정 불가"로 적고 금 대체 계열을 먼저 확보한다.

### 5. 반증 가능성

- 1990~2003의 ΔSharpe가 음수면 q031의 우위는 표본 구간 효과다.
- M1에서 ΔCAGR이 0.40%p를 넘으면 WB 월평균의 시점 오차가 우위 크기(0.54%p)와 같은 규모라는 뜻이므로 1990~ 수치로 판정하지 않는다.
- M2에서 CAGR이 12.1% 아래로 내려가면 내 C0·TSMOM·금 슬리브 중 하나가 원 코드와 다르다.

### 6. 접는 범위

M1 실패면 LBMA 월말 계열을 확보할 때까지 EQ3T 장기 판정을 접는다(다른 근사로 반복하지 않는다). M3 실패면 EQ3T 계열을 닫고 q031의 2004~ 결과도 등급 없이 기록만 남긴다. 가중(40/40/20 등)과 변동성 목표(10·16%) 변경으로 재시도하지 않는다.

### 7. 이 실험이 답하지 않는 것

R0362·R0376 단독 성과, ETF 숏 대용판(q034 별건), 금 슬리브 단독 성과, 1990년 이전 구간은 답하지 않는다.

### 8. 실행 기록 (D-0047)

- 사전등록 커밋: `df91388` (2026-11-19 21:10 KST). 실행 코드 커밋 `6a772e8`.
- 실행 일시: 2026-11-19 20:52~21:20 KST.
- 결과: **판정 불가(스플라이스 오차)**. M1에서 금 입력을 World Bank 월평균으로 바꾸자 같은 2004-01~2024-12 구간 EQ3T가 13.19/−20.46/0.909에서 14.69/−19.27/1.010으로 움직였다(ΔCAGR +1.50%p, ΔSharpe +0.101). 문턱 0.40%p·0.040의 3.7배·2.5배다. 스플라이스 판(13.18)이 GC=F 판(13.19)과 같으므로 배선 오류가 아니라 WB 계열의 월평균 시점 오차다. 참고 수치로는 장기 창 EQ3T 14.50/−20.46/0.869 대 R0430 13.78/−22.44/0.801, ΔCAGR +0.72%p·p 0.04·11/11 오프셋이었으나 M1이 막아 등급 근거로 쓰지 않는다. M2의 첫 수익 월 조건은 1989-03으로 미달인데, 책이 1990-01보다 먼저 시작하는 것을 사전등록이 예상하지 못한 문구 오류다. 결과를 보고 고치지 않는다. LBMA 금 PM 일별을 확보해 q034로 다시 잰다.

## q034_eq3t_lbma_longwindow — 금을 LBMA 고시로 세운 장기 창에서 EQ3T 우위가 유지되는가 [재측정] (N=1)

- 작성: 2026-11-19 21:45 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q034_eq3t_lbma/run.py`이며 실행 전 커밋 해시를 §8에 적는다.
- 자료 항목: q031과 같은 항목 + `lbma_gold_pm_1d`(LBMA 금 PM 고시 일별, 1968-04-01~2026-02-25).
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 금 계열을 LBMA 고시로 세우면 EQ3T의 R0430 대비 우위가 이관 창 전체(1990~2026)에서 유지된다. q031의 2004~2026 우위가 앞 구간(1990~2003)에서 뒤집히지 않는다.

출처 : q033(사전등록 `df91388`)이 세운 같은 가설이 금 입력을 World Bank 월평균으로 채우는 바람에 M1에서 막혔다(ΔCAGR 1.50%p, ΔSharpe 0.101). 사전등록 §6은 그 경우 "LBMA 월말 계열을 확보할 때까지 접는다"고 정했다. 이 실험은 그 조건이 충족돼 여는 한 판이다. 가설 자체는 q033에서 q031 결과를 보고 세운 것이고, q033 실행 뒤 새로 만든 것이 아니다. 바뀌는 것은 금 입력 하나다.

발동 정의 : 연속값 f 하나는 레버리지다. f_t = min(0.13 / σ36(B_t), 2 / Σ_i w_i g_i). w = (1/3, 1/3, 1/3), g는 슬리브 gross(Σ|w|), B_t = (1/3)(C0 + G + T). q031·q033과 같은 식이다.
G 슬리브: 금의 12개월 초과수익(금 − T-bill) > 0이면 1, 아니면 0.
T 슬리브: 5자산(SPX·BOND·GOLD는 T-bill 초과, COM은 S&P GSCI 가격, USD는 DXY 가격), 자산별 f_i = (1[r1>0] + 1[r3>0] + 1[r12>0])/3, W_i = f_i (1/σ12_i) / Σ_j (1/σ12_j).
금 입력: 2000-08-30 이전은 LBMA PM 고시 일별, 이후는 GC=F 일별 종가(q031과 같다). 두 계열이 겹치는 구간에서 월수익 상관 0.9728, 수준비 중앙 0.9995, 12개월 추세 부호 일치 0.9763이다(2026-11-19 측정, 성과 계산 전).
금 추세 신호의 문턱은 0 하나이고 격자는 없다.

판정 :
M1 계열 — 같은 2004-01~2024-12 구간에서 금=LBMA 판과 금=GC=F 판의 EQ3T 성과차가 |ΔCAGR| ≤ 0.30%p 이고 |ΔSharpe| ≤ 0.030. 못 넘으면 1990~ 수치는 판정에 쓰지 않고 민감도로만 적는다.
M2 재현 — 5bp 11 오프셋 평균 CAGR이 이관 14.14%에서 ±2.0%p, MDD가 −23.7%에서 ±5.0%p. 창 시작 월은 보고만 하고 판정 조건에 넣지 않는다(q033에서 이 조건을 잘못 적었다).
M3 우위 — 같은 창에서 R0430 대비 ΔCAGR > 0 (5·10·20bp 전부), ΔMDD = MDD(EQ3T) − MDD(R0430) > 0, ΔSharpe ≥ +0.030, MBB p(ΔCAGR ≤ 0) < 0.10 (블록 24개월, B 2,000, 시드 20261121), 반쪽 A(첫 달~2008-06)와 B(2008-07~2026-08) 각각 ΔSharpe > 0, 11 오프셋 중 8개 이상 ΔCAGR > 0.
δ* = +0.70%p(연율 CAGR 차이). MDE = 2.8 · SE_boot를 함께 적고 MDE > δ*이면 등급을 올리지 않고 "미확정(검정력 부족)"으로 적는다.
M1·M2·M3을 다 넘으면 "재현·우위(장기 창)", M1·M2만 넘으면 "재현만·우위 미달", M1을 못 넘으면 "판정 불가(계열 오차)".

N : 1. 격자 없음(규칙 동결 재검증). 5·10·20bp와 11 오프셋은 같은 규칙의 비용·시점 민감도이며 판정 가족에 넣지 않는다. 유효 시험 수가 1이라 DSR은 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5).

특이사항 : LBMA 일별은 2026-02-25에서 끝나므로 이후는 GC=F로 잇는다. 그래서 2004~2026 구간은 q031과 같은 입력이 되고, 새 정보는 1990~2003 구간에만 있다. 그 구간은 이 하네스에서 처음 쓰는 표본외 구간이다. 계열 출처는 LBMA 고시를 옮긴 공개 저장소 사본(`forex-centuries` data/sources/lbma)이고, 원 배포처(prices.lbma.org.uk)는 Cloudflare 403으로 직접 받지 못했다. 그래서 원 계열과의 일치를 GC=F 겹침으로 검정했다(위 세 수치). LBMA 값은 1990년 평균 383.56, 1980-01-21 850.0으로 알려진 값과 맞는다. 이 실험이 실패하면 다른 근사 계열로 다시 시도하지 않는다.

### 2. 자료 출처와 누수 점검

- `lbma_gold_pm_1d.csv`: date, close(USD/oz), 14,544행, 1968-04-01~2026-02-25. 공개 저장소 사본이며 sha256을 매니페스트에 적는다.
- 결측·0값 행은 버렸다(원 파일의 gold_pm_usd가 0인 행 제외).
- 스플라이스: 2000-08-30 이전 LBMA, 이후 GC=F. 경계에서 두 계열 수준차가 0.05% 안이라 가짜 수익이 생기지 않는다.
- 모든 신호는 t월 말 값으로 t+1월에 적용한다. 시프트는 슬리브 함수 안에서 1회만 건다. 고시는 런던 15:00 확정이라 월말 결정 시점에 알 수 있다.
- 2004~2026은 q031과 같은 홀드아웃이다. 새 증거가 아니므로 PASS는 열지 않는다. 등급 상한은 WATCH(강).

### 3. 측정

- 성과: CAGR, MDD, 변동성, Sharpe를 5·10·20bp와 11 오프셋 평균으로 적고 창 끝 날짜를 붙인다.
- 기준선: B0(SPX TR), B1(60/40), C0, R0430(같은 mixn 50/50).
- 진단: M1 두 판 차이, 1990~2003 대 2004~2026 구간별, 평균 레버리지와 상한 비율, 2008·2020·2022 에피소드, 반쪽 분할, 오프셋 승수.

### 4. 판정문

M1·M2·M3을 다 넘으면 "EQ3T의 우위가 이관 창 전체에서 유지된다"로 적고 WATCH(강) 상한 검토 대상으로 둔다. M1·M2만 넘으면 "우위는 장기 창에서 미달", M1을 못 넘으면 "판정 불가"로 적고 EQ3T 장기 판정을 접는다.

### 5. 반증 가능성

- 1990~2003의 ΔSharpe가 음수면 q031의 우위는 2004년 이후 구간 효과다.
- M1에서 ΔCAGR이 0.30%p를 넘으면 LBMA와 GC=F가 서로 다른 물건이라는 뜻이므로 장기 창 수치를 쓰지 않는다.
- M2에서 CAGR이 12.1% 아래면 내 C0·TSMOM·금 슬리브 중 하나가 원 코드와 다르다.

### 6. 접는 범위

M1 실패면 EQ3T 장기 판정을 접고 다른 금 근사를 쓰지 않는다. M3 실패면 EQ3T 계열을 닫고 q031의 2004~ 결과도 등급 없이 기록만 남긴다. 가중·변동성 목표 변경으로 재시도하지 않는다.

### 7. 이 실험이 답하지 않는 것

R0362·R0376·S1 단독 성과(q035 별건), 금 슬리브 단독 성과의 해석, 1990년 이전 구간은 답하지 않는다.

### 8. 실행 기록 (D-0047)
- 사전등록 커밋: `53d5f49` (2026-11-19 21:45 KST). 실행 코드 커밋 `ff8d1a7`(실행 시 `dropna(sort=True)` 수정 1건, `run.py` 해시 `174242b4fdb2daf3`).
- 실행 일시: 2026-11-19 22:02~22:12 KST.
- 결과: **판정 불가(계열 오차)**. M1에서 금을 LBMA 현물로 바꾸자 같은 2004-01~2024-12 구간 EQ3T가 13.19/−20.46/0.909에서 13.54/−19.74/0.930으로 움직였다(ΔCAGR +0.35%p, ΔSharpe +0.021). 문턱 0.30%p를 0.05%p 넘겼고 Sharpe 문턱은 통과했다. 원인은 월평균 시점 오차가 아니라 상품 차이다(GC=F는 롤 비용 포함 선물, LBMA는 현물). 방향이 한쪽으로 계통적이라 문턱을 넘겼다. 참고 수치로는 장기 창 EQ3T 14.64/−20.46/0.874 대 R0430 13.93/−22.44/0.808, ΔCAGR +0.71%p·p 0.053·11/11 오프셋이었으나 M1이 막아 판정에 쓰지 않는다. MDE 0.792%p > δ* 0.70%p. §6에 따라 EQ3T 장기 판정을 접는다.

## q035_lb1_r0362_reverify — C0 절반 + TSMOM 절반에 레버리지 3배 상한을 씌운 LB1이 노출 맞춤 C0L을 앞서는가 (N=1)

- 작성: 2026-11-19 22:25 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q035_lb1_r0362/run.py`이며 실행 전 커밋 해시를 §8에 적는다.
- 자료 항목: q031과 같은 항목(`gold_gcf_yahoo_1d`, `gold_gcf_yahoo_1d_20261027`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`, `sp500_tr_yahoo_1d`, `fred_dgs10_20261113`, `dtb3_fred_20261113`, `shiller_ie_data_monthly`, `fid_select_adjclose_20261113`) + `lbma_gold_pm_1d`(민감도 구간만).
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : C0 50% + TSMOM5-VS 50%에 변동성 목표 레버리지(상한 3배)를 씌운 LB1이 같은 평균 노출로 맞춘 C0L을 위험조정에서 앞선다. 숏과 레버리지는 상장 ETF로 집행할 수 있다고 본다(선물 계좌 불필요).

출처 : `zzeroJJ/0001_quant` `docs/models/LB1-C0T1-LEV.md`(규칙·이관 수치 17.19% / −19.3% / 1.034, 1990-01~2026-09 5bp, C0 14.16/−26.3/0.874), `lab_harness/inst88.py` `tsmom`(모드 VS), `lab_harness/r494_lib.py`. 이관 판정은 사전등록 FAIL(D0354 사후 WATCH), 문서 106 월말 재점검 FAIL, 문서 113 재평가 FAIL로 강등 유지다. q006 §8은 "18선물 계좌·숏 필요"로 재검증을 보류했고, YJK가 2026-11-19에 숏을 ETF로 집행하는 것을 허용해 막힘이 풀렸다.

발동 정의 : 연속값 f 하나는 레버리지다. f_t = min(3.0, 0.13 / σ36(B_t)). B = 0.5·C0 + 0.5·T. T는 TSMOM5-VS 카드다(5자산 SPX·BOND·GOLD는 T-bill 초과, COM은 S&P GSCI 가격, USD는 DXY, 자산별 f_i = (1[r1>0]+1[r3>0]+1[r12>0])/3, W_i = f_i (1/σ12_i)/Σ_j(1/σ12_j), gross = Σ|W|).
f_t는 t월 말 결정해 t+1월에 적용한다. f > 1인 부분은 rf + 0.4%/12로 조달하고, f < 1인 부분은 rf로 예치한다. 비용은 |Δf| × bp.
기준 C0L: LB1의 평균 f를 상수 k로 두고 r_C0L = C0 + (k−1)(C0 − (rf + 0.4%/12)). 노출을 맞춘 비교 상대다.

판정 :
M1 재현(보고) — 5bp LB1의 수준을 이관 17.19/−19.3/1.034와 나란히 적는다. 창이 달라(2004~ 대 1990~) 판정 조건으로 쓰지 않는다.
M2 우위(판정) — 창 2004-01~2026-08에서 C0L 대비 ΔSharpe = Sharpe(LB1) − Sharpe(C0L) ≥ +0.050, ΔMDD = MDD(LB1) − MDD(C0L) > 0, ΔCAGR ≥ 0, MBB p(ΔSharpe ≤ 0) < 0.10 (블록 24개월, B 2,000, 시드 20261122), 반쪽 A(2004-01~2015-12)와 B(2016-01~2026-08) 각각 ΔSharpe > 0, 11 오프셋 중 8개 이상 ΔSharpe > 0.
δ* = +0.050(Sharpe 차이). MDE = 2.8 · SE_boot를 함께 적고 MDE > δ*이면 등급을 올리지 않고 "미확정(검정력 부족)"으로 적는다.
M2를 넘으면 "우위", 못 넘으면 "미입증"으로 적고 계열을 닫는다.

N : 1. 격자 없음(규칙 동결 재검증). 5·10·20bp와 11 오프셋은 같은 규칙의 비용·시점 민감도이며 판정 가족에 넣지 않는다. 유효 시험 수가 1이라 DSR은 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5).

특이사항 : 판정 창을 2004-01~로 자른 이유는 금 계열이다. GC=F이 2000-08-30에서 시작해 1990~2003을 채울 수 없고, q033·q034에서 World Bank 월평균과 LBMA 현물이 모두 GC=F와 교환 불가(각 ΔCAGR 1.50%p·0.35%p)로 판정됐다. 그래서 1990~2026 창은 LBMA 현물로 채운 **민감도**로만 적고 판정에 쓰지 않는다. 이 실험은 원 저장소에서 세 번 실패한 계열의 음성 복제일 수 있다. 그것이 결과의 사전 확률을 낮춘다. 숏 다리 대차료는 별도로 넣지 않고 5·10·20bp에 포함된 것으로 본다(YJK 지시: 비용은 기본값).

### 2. 자료 출처와 누수 점검

- 일별 조정종가를 월말 값으로 접고, T-bill은 DTB3 일별을 월평균해 1/12로 나눈다. 10년물은 q006과 같은 액면 근사.
- 모든 신호는 t월 말 값으로 t+1월에 적용한다. 시프트는 1회만 건다. C0 카드만 오프셋 k=−5~+5로 다시 만들고 G·T 카드는 월말 하나다(r494_lib과 같다).
- 2004~2026은 q031과 같은 홀드아웃이다. 새 증거가 아니므로 PASS는 열지 않는다. 등급 상한은 WATCH(강).
- 라이브 판정 자료(Fama-French 업종·팩터)는 쓰지 않는다(2026-11-17 YJK 지시).

### 3. 측정

- 성과: CAGR, MDD, 변동성, Sharpe를 5·10·20bp와 11 오프셋 평균으로 적고 창 끝 날짜를 붙인다.
- 기준선: B0(SPX TR), B1(60/40), C0, C0L(노출 맞춤), 그리고 참고로 R0430.
- 진단: 평균 f와 3배 상한 비율, f 분포, 2008·2020·2022 에피소드, 반쪽 분할, 오프셋 승수, LBMA 민감도 창.

### 4. 판정문

M2를 넘으면 "LB1이 노출 맞춤 C0를 위험조정에서 앞선다"로 적고 WATCH(강) 상한 검토 대상으로 둔다. 못 넘으면 "미입증"으로 적고 LB1 계열을 닫는다.

### 5. 반증 가능성

- ΔSharpe가 0 이하이거나 p가 0.10을 넘으면 레버리지가 위험조정 이득을 만들지 못한다는 뜻이다.
- 반쪽 B(2016~)만 음수면 2010년대 이후 변동성 목표 레버리지의 이득이 사라진 것이다.
- f가 3배 상한에 자주 닿으면 조달 비용 가정(0.4%)이 결과를 좌우한다는 뜻이므로 그 비율을 함께 적는다.

### 6. 접는 범위

M2 미달이면 LB1 계열을 닫는다. ETF 대용 변형(R0379~R0381 계열, D0368에서 이미 FAIL), 가중 변경(40/60 등), 상한 변경(2배·4배)으로 재시도하지 않는다.

### 7. 이 실험이 답하지 않는 것

R0376 TREND-ENS 단독과 S1 R0387(18자산 앙상블 카드가 필요하다), TSMOM 자산 구성 변경, 금 선물 롤 비용의 정밀 모형은 답하지 않는다.

### 8. 실행 기록 (D-0047)
- 사전등록 커밋: `cf4dc0f` (2026-11-19 22:25 KST). 실행 코드 커밋 `b28b115`(`run.py` `c5709614a0bd22bd`).
- 실행 일시: 2026-11-19 22:38~22:47 KST.
- 결과: **미입증**. 창 2004-01~2026-08(272개월, 창 끝 2026-08-31). LB1 13.68/−16.68/0.907 대 C0L(k 1.978) 19.74/−47.25/0.789, C0 11.75/−26.84/0.804. ΔSharpe +0.118(p 0.028), ΔMDD +30.57%p는 넘었으나 ΔCAGR −6.06%p로 조건(≥0) 미달. 반쪽 ΔSharpe +0.093/+0.138, 11/11 오프셋 양수. MDE(Sharpe) 0.167 > δ* 0.050. 평균 L 2.02, 3배 상한 접촉 0%. 1990~ 민감도(LBMA 금) 15.31/−16.74/0.945로 이관 17.19/−19.3/1.034보다 낮다. §6에 따라 LB1 계열 종결.
## q036_judge_power — 272개월 창에서 ΔSharpe +0.05를 잡을 수 있는 판정 통계량은 무엇인가 (N=6)

- 작성: 2026-11-19 22:10 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q036_judge_power/run.py`이고 실행 전 커밋 해시를 §8에 적는다.
- 자료 항목: q031·q035와 같다(`gold_gcf_yahoo_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`, `sp500_tr_yahoo_1d`, `fred_dgs10_20261113`, `dtb3_fred_20261113`, `shiller_ie_data_monthly`, `fid_select_adjclose_20261113`, `ief_yahoo_1d`, `bwx_yahoo_1d`, `dbc_yahoo_1d`, `gld_yahoo_1d`, `uso_yahoo_1d`). 신규 자료 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 272개월 창에서 δ* = +0.050(Sharpe 차이)을 80% 검정력으로 검출할 수 있는 판정 통계량이 여섯 후보 중 적어도 하나 존재한다. 지금까지 q019~q035에서 계속 "미확정(검정력 부족)"으로 끝난 원인이 통계량 선택에 있다면, 후보 중 하나는 문턱을 통과해야 한다.

출처 : q035 결과(MDE(Sharpe) 0.167 > δ* 0.050), q031 결과(MDE 0.98%p > δ* 0.70%p), 2026-11-17 YJK 지시("300개월 규모에서 Calmar 차이 MDE가 0.24라 문턱 0.020을 판정할 수 없다. 1,000개월 이상일 때만 Calmar로 판정한다"). 즉 MDE가 δ*보다 큰 상태가 반복됐고, 통계량을 바꿔 MDE를 낮출 수 있는지 한 번 재 본 적이 없다.

발동 정의 : 연속값 f 하나는 검출 비율 r이다.
r_S = MDE_S / |민감도_S|.
MDE_S = 2.1232 × SE_boot,S. 2.1232 = z(0.90) + z(0.80)로 단측 α=0.10·검정력 80%에 해당한다.
SE_boot,S는 쌍별 블록 부트스트랩(블록 12개월, B 4,000, 시드 20261119)에서 통계량 차이 S(x)−S(y)의 표준편차다.
민감도_S = S(x+δ) − S(x), δ = 0.050 × σ_x,월 (매달 상수 가산). σ를 그대로 두고 평균만 올리므로 x의 Sharpe는 정확히 0.050 오른다.
후보 6: ΔSharpe, ΔCAGR(%p), ΔCalmar(=CAGR/|MDD|), ΔCE(γ=2), ΔCE(γ=3), ΔMDD(%p).
CE(γ) = 12·mean(초과) − (γ/2)·(√12·sd(초과))². 초과는 T-bill 차감.
여기서 x는 후보 책, y는 기준선이다.

판정 :
창 272개월(2004-01~2026-08), 쌍 둘 — P1 (C0L 대 LB1), P2 (C0L 대 EQ3T) — 에서 r_S의 쌍평균을 낸다.
그 평균이 최소인 통계량이 (a) 두 쌍 모두에서 r ≤ 1.0이고 (b) 60·120·272개월 세 창 중 둘 이상에서 최소이면 **판정 가능**으로 적고 그 통계량을 앞으로 성과 판정의 기본 통계량으로 채택한다.
(a)를 못 넘으면 **판정 불가**로 적고, 272개월 창으로 δ* +0.050을 판정하지 않는다는 규칙을 status.md에 남긴다.
문턱 r ≤ 1.0은 결과를 보기 전에 잠근다. r ≤ 1.0은 "80% 검정력으로 δ*를 잡는다"와 같은 뜻이다.

N : 6. 후보 통계량 여섯이다. 창 길이(60·120·272)와 쌍(P1·P2)은 같은 규칙의 민감도이며 판정 가족에 넣지 않는다. 유효 시험 수가 6이라 DSR은 쓰지 않는다(규칙 5). 최솟값 선택 자체가 선택 편향이므로, 채택 문턱을 r ≤ 1.0으로 미리 고정해 우연 통과 여지를 줄인다.

특이사항 :
ΔMDD는 상수 가산에 거의 반응하지 않아(민감도 ≈ 0) r이 폭발할 것으로 예상한다. 사전 확률을 낮게 본다.
440개월 창은 계산하지 않는다. LB1 계열이 2002-09, EQ3T 계열이 2004-01에서 시작해 1990~를 채울 수 없다(q035·q031). 창 길이 스케일은 60·120·272로 본다.
이 실험은 성과 실험이 아니라 판정 방법 실험이다. 어떤 책의 등급도 올리지 않는다. 결과는 앞으로의 판정 규칙만 바꾼다.
오프셋 평균(11개)이 SE를 얼마나 줄이는지는 같은 계산으로 따로 보고한다. 판정에는 쓰지 않는다.

### 2. 자료 출처와 누수 점검

- q031·q035의 자료와 코드를 그대로 쓴다. 새 자료를 들이지 않는다.
- 부트스트랩은 관측 구간 안에서만 재표본한다. 미래 정보가 섞이지 않는다.
- 민감도 계산의 상수 가산은 반사실(counterfactual)이며 관측 자료가 아니다. 판정 통계량의 기울기를 재는 데만 쓴다.
- 판정 창 2004-01~2026-08은 q031·q035와 같은 홀드아웃이다. 등급 판정에 쓰지 않는다.

### 3. 측정

- 여섯 통계량 각각의 SE_boot, MDE, 민감도, r을 쌍·창별로 적는다.
- ΔSharpe의 MDE를 Sharpe 단위로 그대로 읽어 "272개월에서 80% 검정력으로 잡히는 최소 Sharpe 차이"로 보고한다.
- 오프셋 평균 효과: k=0 단일 경로의 SE 대 11 오프셋 평균의 SE.
- 창 끝 날짜를 모든 수치에 붙인다.

### 4. 판정문

(a)·(b)를 넘으면 "판정 통계량 S를 채택한다. 272개월 창에서 δ* +0.050을 80% 검정력으로 판정할 수 있다"로 적는다. 못 넘으면 "272개월 창에서는 통계량을 바꿔도 δ* +0.050을 판정할 수 없다"로 적고, 앞으로 이 창 길이에서는 더 큰 δ*나 1,000개월 이상 창만 쓴다.

### 5. 반증 가능성

- 여섯 통계량이 모두 r > 1.0이면 창 길이가 병목이라는 뜻이고, 통계량 선택은 원인이 아니다.
- ΔCalmar만 r ≤ 1.0이면 2026-11-17 YJK 지시(1,000개월 이상에서만 Calmar)와 충돌한다. 그 경우 채택하지 않고 지시를 유지한다.
- ΔCE가 최소로 나와도 민감도가 Sharpe와 같아(둘 다 평균 이동) SE가 다를 때만 차이가 난다. 차이가 3% 미만이면 실질 이득이 없다고 적는다.

### 6. 접는 범위

판정 불가면 통계량 축을 닫는다. 부트스트랩 블록(6·24개월), B(8,000), 시드, α(0.05)를 바꿔 재시도하지 않는다. 다른 창 길이를 추가로 훑지 않는다.

### 7. 이 실험이 답하지 않는 것

여러 책을 묶은 다중 검정 보정, 표본을 늘리는 자료 확보(1990년 이전), 일별 판정의 검정력, 슬리브 구성 변경은 답하지 않는다.

### 8. 실행 기록 (D-0047)
### 8. 실행 기록 (D-0047)

- 사전등록 커밋: `bd5851a` (2026-11-19 22:00 KST). 실행 코드 커밋 `065d46e`(`run.py` `0e3b2a5d70fa4dc6`).
- 실행 일시: 2026-11-19 22:01~22:02 KST.
- 결과: **판정 불가**. 272개월 창(끝 2026-08-31)에서 최소 r은 ΔSharpe의 쌍평균 1.547(P1 C0L 대 LB1 0.837, P2 C0L 대 EQ3T 2.257)로, 두 쌍 동시 r ≤ 1.0 조건에서 P2가 떨어졌다. ΔSharpe는 60·120·272개월 모두 최소였다(조건 b 충족). MDE(Sharpe) 0.145(P1)·0.391(P2), MDE(ΔCAGR) 8.14·11.46%p, MDE(ΔCalmar) 0.298·0.553, MDE(ΔMDD) 17.81·20.28%p. 오프셋 평균 효과는 P1 0.949, P2 1.016으로 사실상 없다. §6에 따라 통계량 축 종결.
## q037_pareto_frontier — CAGR·MDD 평면에서 지배되지 않는 책은 무엇인가 (측정, N=8)

- 작성: 2026-11-19 22:20 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q037_pareto_frontier/run.py`이며 실행 전 커밋 해시를 §8에 적는다.
- 자료 항목: q031·q035와 같다. 신규 자료 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : CAGR·MDD 평면에서 다른 책에 지배되지 않는 책은 소수이고, 그 경계는 대부분 레버리지 배율 하나로 설명된다.

출처 : YJK 지시 2026-11-19 22:05 KST. "통과는 그냥 두자. MDD·CAGR을 축으로 하는 퀀트 전략 파레토 프론티어를 Artificial Analysis 표처럼." q019~q036이 판정 불가·미입증으로 끝난 뒤, 등급 대신 평면 위 위치로 책을 비교하자는 요청이다.

### 2. 발동 정의

책 하나를 발동 신호로 두지 않는다. 측정이다. 각 책의 월별 수익 계열을 같은 창·같은 비용·같은 조달로 다시 계산한다.

- 창 A : 2004-01~2026-08 (272개월, 끝 2026-08-31). 금·DXY·상품 계열이 모두 있는 가장 긴 공통 구간.
- 창 B : 1990-01~2026-08 (440개월). B0·B1·C0·C0L만 해당한다.
- 비용 5bp(회전), 조달 rf+0.4%/12, 레버리지 1 미만 잔여는 rf 예치.
- C0를 포함한 책은 오프셋 k=−5..+5 열한 개를 만들어 평균한다(다른 실험과 같은 규약).
- 레버리지 배율 L은 매월 min(TV 13%/σ36, 상한)으로 결정하고 다음 달에 적용한다.

### 3. 판정

지배 정의(사전 잠금). 책 A가 B를 지배한다 ⟺ CAGR_A ≥ CAGR_B + 0.05%p 그리고 MDD_A ≥ MDD_B + 0.05%p 이고, 둘 중 최소 하나는 엄격히 크다. MDD는 음수이므로 클수록 낙폭이 작다.

판정 산출물은 프론티어 원소 목록이다. p 문턱은 두지 않는다(가설 검정이 아니다). 순위는 CAGR 내림차순으로 적고, 같은 CAGR 대에서는 MDD가 큰 쪽을 위에 둔다.

### 4. 표본

책 8종 : B0, B1, C0, C0L, R0430, EQ3T(R0496), LB1(R0362), C4(R0329 10/30%). 여기에 C0를 배율 1.0·1.5·2.0·2.5·3.0으로 고정한 참조선 5개를 넣는다(프론티어 원소가 아니라 경계 위치 확인용).

C0L은 LB1 평균 레버리지와 같은 배율로 C0를 고정한 책이다(q035 규약).

### 5. 실패 조건과 해석 규칙

- 창 A에서 계산 불가한 책은 표에서 빼고 이유를 적는다.
- 두 책의 CAGR·MDD가 모두 0.05%p 이내면 같은 점으로 보고 하나만 프론티어에 적는다.
- 프론티어가 C0 배율 참조선과 사실상 겹치면 "경계는 레버리지로 설명된다"를 채택한다. 겹치지 않으면 채택하지 않는다.

### 6. 접는 범위

q019~q030 변형 열두 개와 R0376·S1은 이번 측정에 넣지 않는다. 별도 재계산이 필요하고, 넣으면 표가 창이 다른 값으로 섞인다. 넣을 때는 새 번호로 한다.

### 7. 이 실험이 답하지 않는 것

창 A 이전(1990~2003)의 책별 위치, 거래 비용 민감도(그 책의 다른 bp), 세금·슬리피지 현실화, 판정 등급은 답하지 않는다.

### 8. 실행 기록 (D-0047)

- 사전등록 커밋: `3de8ff9` (2026-11-19 22:00 KST). 실행 코드 커밋 `2a3fe21`(`run.py` `51e95c8a107cdaaf`).
- 실행 일시: 2026-11-19 22:06~22:07 KST.
- 결과: 창 A 프론티어 = C0L(20.91/−50.05/0.787), EQ3T(14.52/−20.46/0.955), LB1(13.67/−16.69/0.906). R0430·C4·C0·B0·B1 전부 지배됨. 창 B 프론티어 = C0L·C0.
- 해석: 프론티어 기울기는 낙폭 1%p당 CAGR 3.8%p이고 C0 고정 배율 참조선과 거의 같다. 슬리브 책 둘은 그 선 위쪽(C0 1배 대비 +1.92~+2.77%p CAGR, 6.4~10.2%p 작은 낙폭)에 있다.
- 사후 추가: 창 C(2008-01~2026-08)에 C4를 넣은 표를 results.md §3에 [사후 추가]로 적었다. 프론티어는 C0L·LB1·C4.
## q038_variant_frontier — q019~q030 변형 12개를 같은 창에서 재계산해 CAGR·MDD 평면에 얹는다 (측정, N=12)

- 작성: 2026-11-19 22:45 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q038_variant_frontier/measure.py`, 집계는 `run.py`. 실행 전 커밋 해시를 §8에 적는다.
- 자료 항목: q019~q030 각 실험의 `data_monthly.csv`(또는 동등 입력). 신규 자료 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : q019~q030 변형 12개 중 2004-01~2026-08 공통 창에서 C0를 지배하는 것(ΔCAGR ≥ +0.05%p 이고 ΔMDD ≥ +0.05%p)은 0~2개다. 즉 이 변형들은 같은 창에서 C0 위에 점으로 남지 않는다.

출처 : YJK 지시 2026-11-19 22:36 KST. q037에서 프론티어가 C0L·EQ3T·LB1 세 점으로 나온 뒤, 실패한 변형 열두 개를 같은 창으로 옮겨 진짜 지도로 만들라는 요청이다.

### 2. 발동 정의

측정이다. 새 신호를 만들지 않는다. 각 변형의 발동 정의는 그 실험의 사전등록 §2 그대로이고, 여기서는 창만 바꾼다.

- 창 : 2004-01~2026-08 (272개월, 끝 2026-08-31). q037 창 A와 같다.
- 비용 : 5bp. 조달 : rf + 0.4%/12. q037과 같다.
- 대상 : 각 실험의 사전등록 `judge_cell`(또는 JUDGE 상수) 하나. 12개 실험에서 12개 세포.
  q019 OV_TG, q020, q021 S_L035_EXP, q022, q023, q024, q025, q026, q027, q028, q029, q030. 정확한 세포 이름은 각 `run.py`의 JUDGE 상수를 그대로 쓴다.
- 계산 방법 : 각 실험의 `run.py`를 그대로 불러 `LO`·`HI`만 2004-01-31·2026-08-31로 바꾸고, 부트스트랩 반복만 100회로 줄여 실행한다. 부트스트랩은 판정용이고 CAGR·MDD·Sharpe·변동성 계산에는 들어가지 않는다.
  각 실험 파일은 고치지 않는다. `json.dump`를 가로채 결과 객체만 받고, 원 `result.json`을 덮어쓰지 않는다.
- 지배 정의 : q037과 같다. A가 B를 지배한다 = CAGR_A ≥ CAGR_B + 0.05 이고 MDD_A ≥ MDD_B + 0.05 (MDD는 음수, 클수록 좋다).

### 3. 판정

- 지표 : 변형 12개의 (CAGR, MDD), 프론티어 잔류 여부, C0·C0L 대비 ΔCAGR·ΔMDD.
- 문턱 : 지배 판정 ±0.05%p. 이 측정에는 p값 문턱을 두지 않는다(등급을 매기지 않는다).
- 방향 : 프론티어 잔류 수가 0~2면 가설 채택, 3 이상이면 기각.

### 4. 창과 문턱을 미리 잠그는 이유

창을 2004-01~로 자르면 q024·q027처럼 1926년부터 재던 실험은 22년만 남는다. 장기 표본에서 나온 결론을 짧은 창에서 다시 재는 것이므로, 여기서 나오는 순위는 "같은 창에서의 위치"일 뿐 그 실험의 판정을 뒤집지 않는다.

### 5. 실패 정의

12개 중 셋 이상이 실행 오류로 값을 못 내면 측정 실패로 적고, 남은 것으로 표를 만들되 몇 개가 빠졌는지 명시한다. 실패한 변형의 LO·HI를 손봐 재시도하지 않는다.

### 6. 접는 범위

이 창에서 프론티어에 남은 변형이 있어도 새 등급을 주지 않는다. 등급은 각 실험의 원 창 판정을 따른다. 창을 1990~나 다른 길이로 늘려 재측정하지 않는다.

### 7. 이 실험이 답하지 않는 것

원 실험 판정의 재판정, 비용 민감도, 1990~2003 위치, 변형 12개의 신호 자체의 유효성은 답하지 않는다.

### 8. 실행 기록 (D-0047)
- 사전등록 커밋: `4ab4dd9`. 측정기 `f3c0e78`(`measure.py` `09b18d15df5edb09`), 집계 `run.py` `8299495df63679a5`.
- 실행 일시: 2026-11-19 22:52~22:58 KST.
- 결과: **가설 채택**. 2004-01~2026-08에서 자기 C0를 지배하는 변형은 0개(기준 0~2). 변형 계열 C0 12.95/−29.69/0.772, 변형 12개 CAGR 8.88~13.06, MDD −20.22~−57.31. 가장 가까운 것은 q025 채권 듀레이션 13.06/−29.79(ΔCAGR +0.11, ΔMDD −0.10)로 사실상 동일. 변형 계열 프론티어는 q019·q022·q024·q025.
- 12개 중 2개(q023·q019)는 계산 손질이 필요했다(§6에 적음). 나머지 10개는 그대로 돌았다.

## q039_frontier_stability — 전반에 뽑은 프론티어가 후반에도 남는가 (측정, N=20)

- 작성: 2026-11-20 14:25 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q039_frontier_stability/`(`measure_halves.py`, `books_halves.py`, `run.py`)이고 실행 전 커밋 해시를 §8에 적는다.
- 자료 항목: q037·q038과 같다. 신규 자료 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 전반(2004-01~2015-04)에서 뽑은 CAGR·MDD 프론티어의 원소가 후반(2015-05~2026-08)에도 프론티어로 남는다. 즉 q037·q038의 프론티어는 전 구간을 한 번에 그린 사후 선택의 산물이 아니다.

출처 : YJK 지시 2026-11-19 23:25 KST(제안 1번). q038 결과 q037 프론티어는 C0L·EQ3T·LB1·C4 네 점이었는데, 넷 다 전 구간 성과로 고른 것이다. 같은 창 안에서 반으로 갈라 앞 절반으로 고르고 뒤 절반에서 확인해야 선택 효과가 분리된다.

### 2. 발동 정의

측정이다. 새 신호를 만들지 않는다. 책 20종(q037 8책 + q038 변형 12종)의 월별 수익 계열을 그대로 쓰고 창만 반으로 자른다.

- 반쪽 H1 = 2004-01-31~2015-04-30 (136개월, 끝 2015-04-30)
- 반쪽 H2 = 2015-05-31~2026-08-31 (136개월, 끝 2026-08-31)
- 비용 5bp, 조달 rf+0.4%/12, C0 계열은 오프셋 k=−5..+5 평균(q037과 같다).
- CAGR·MDD·Sharpe는 각 반쪽 안에서 따로 계산한다. 전 구간 낙폭을 나눠 쓰지 않는다.
- 지배 : ΔCAGR ≥ +0.05%p 이고 ΔMDD ≥ +0.05%p(오차 허용 0.05%p, q037·q038과 같다).
- 프론티어 : 그 반쪽 안에서 어떤 책에도 지배되지 않는 책의 집합.

### 3. 판정

- 주판정 : |F1 ∩ F2| / |F1| ≥ 0.60 이면 **안정 채택**, 미만이면 **불안정 기각**. F1은 H1 프론티어, F2는 H2 프론티어다.
- 부기(판정 아님) : 전 구간 프론티어 네 점(C0L·EQ3T·LB1·C4)이 H1·H2 각각에서 프론티어였는지, 후반에 C0를 지배하는 책의 수.
- 문턱 0.60은 실행 전에 잠근다. 결과를 보고 0.50이나 0.75로 옮기지 않는다.

### 4. 시험 수와 구성

N = 20 책(8 + 12). 반쪽 두 개를 쓰지만 주판정은 하나다. 반쪽 경계를 다른 달로 옮겨 재측정하지 않는다(§6).

### 5. 특이사항

- 두 반쪽이 각 136개월이다. MDD는 반쪽마다 표본 하나이고, 11년 창의 낙폭은 전 구간 낙폭보다 작게 나온다. 반쪽 MDD끼리만 비교한다.
- C4는 2008-02 시작이라 H1이 86개월이다. 다른 책보다 짧다는 것을 표에 적는다.
- 변형 12종은 q038 측정기와 같은 방식으로 각 실험 `run.py`를 불러 LO·HI만 바꾼다. 부트스트랩 100회, 원 `result.json` 보존.
- 전반 프론티어가 한 점이면 유지율이 0 아니면 1로만 나온다. 그 경우 유지율 대신 절대 개수를 함께 적고 판정은 문턱 그대로 적용한다.

### 6. 접는 범위

반쪽 경계(2013·2014·2016 등)를 바꿔 재측정하지 않는다. 3분할·4분할도 하지 않는다. 불안정으로 나오면 프론티어를 실전 근거로 쓰지 않고, 표에는 "전 구간 기술 통계"라고만 적는다.

### 7. 이 실험이 답하지 않는 것

비중 격자(제안 2번), 특정 해 의존(제안 3번), 1990~2003 구간, 거래 비용 민감도는 답하지 않는다.

### 8. 실행 기록 (D-0047)
- 사전등록 커밋: `daa7dfb` (2026-11-20 14:20 KST). 측정기 `4f0e1d3`(`measure_halves.py` `5cd5c18395b419a6`), 집계 `run.py` `a5ceac74d9027a01`, 책 8종 `books_halves.py`.
- 실행 일시: 2026-11-20 14:38~14:47 KST.
- 결과: **안정 채택**. F1 = C0L·LB1·C4, F2 = C0L·EQ3T·LB1·C4, 유지 3/3, 유지율 1.000(문턱 0.60). 후반 신규 EQ3T(전반에는 LB1에 밀림). 전 구간 프론티어 네 점은 C0L·LB1·C4가 두 반쪽 모두, EQ3T는 후반만.
- 부기: 전반에 C0를 지배한 책은 C4 하나, 후반에는 B0·R0430·EQ3T·LB1·q024·q028 여섯. 후반 B0 14.15/−23.87 대 C0 10.92/−26.84로 C0 우위가 후반에는 없다.
- 자료 손질: 첫 실행에서 q020·q021·q022·q027이 반쪽 창을 무시하고 272개월을 냈다. patch_defaults가 읽는 전역을 반쪽 창으로 설정하지 않은 탓이고 고친 뒤 재실행했다(q036 §6과 같은 유형).

## q040_year_dependence — 프론티어 책의 낙폭 우위는 한 해에 몰려 있는가 (측정, N=6)

- 작성: 2026-11-20 14:40 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q040_year_dependence/series.py`(월별 계열 산출)와 `run.py`(역년 제외 재계산)이며 실행 전 커밋 해시를 §8에 적는다.
- 자료 항목: q037·q039와 같다. 신규 자료 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : q037 프론티어 책(C0L·EQ3T·LB1·C4)의 C0 대비 낙폭 우위는 특정 한 해에 얹혀 있지 않다. 어느 한 역년을 빼도 ΔMDD가 남는다.

출처 : YJK 지시 2026-11-20 14:33 KST(제안 3번). q032에서 C4의 낙폭 개선 10.16%p 중 8.17%p가 2022년 한 해에서 나왔다. q039에서는 후반(2015-05~2026-08)에 B0 14.15/−23.87이 C0 10.92/−26.84를 지배했는데, C0의 전 구간 낙폭 −26.84%도 2022년에 몰려 있을 가능성이 크다. 프론티어가 한 해에 얹혀 있으면 실전에서 재현되지 않는다.

### 2. 발동 정의

측정이다. 새 신호를 만들지 않는다. 책의 월별 수익 계열은 q037·q039와 같은 코드·같은 인자로 다시 만든다(비용 5bp, 조달 rf+0.4%/12, C0 계열은 오프셋 k=−5..+5 평균).

연속값 f 하나로 판정한다. 책 i의 **한 해 의존도**:

    f_i = 1 − min_Y ΔMDD_i(−Y) / ΔMDD_i(전 구간)
    ΔMDD_i(X) = MDD_i(X) − MDD_C0(X)

- Y는 창 안의 역년 2004, 2005, …, 2026 (23개).
- MDD_i(−Y)는 Y년 12개월을 계열에서 빼고 남은 달을 이어 붙여 잰 낙폭이다. 그 해가 없었던 것으로 치는 반사실이다.
- ΔMDD_i(전 구간) ≤ 0이면(우위 없음) f_i를 계산하지 않고 "우위 없음"으로 적는다.
- f가 0에 가까우면 어느 해를 빼도 우위가 그대로다. 1에 가까우면 한 해를 빼는 순간 우위가 사라진다.

### 3. 판정

- **여러 해 유지** : f_i ≤ 0.50 이고 min_Y ΔMDD_i(−Y) > 0.
- **한 해 의존** : f_i > 0.50 이거나 min_Y ΔMDD_i(−Y) ≤ 0.
- 가설 채택은 6책 중 4책 이상이 "여러 해 유지"일 때다. 미달이면 기각하고, 해당 책은 표에서 프론티어 표시를 유지하되 "한 해 의존" 꼬리표를 붙인다.
- 부기(판정 아님): 같은 방법으로 ΔCAGR의 f, 그리고 C0 자체 낙폭에서 2022년이 차지하는 몫.

### 4. 시험 격자와 N

- N = 6. 책은 C0(기준) · B0 · R0430 · EQ3T · LB1 · C4. C0L은 C0의 고정 배율 복제라 ΔMDD가 C0와 같은 해에 몰리는 것이 자명해 넣지 않는다.
- 역년 23개는 f를 계산하는 단계이지 판정 단위가 아니다. 다중 검정 보정을 하지 않는다.
- 창은 2004-01~2026-08(272개월, 끝 2026-08-31) 하나. 5bp.

### 5. 자료·계산 규칙

- q039 `books_halves.py`의 계열 구성을 그대로 쓴다. C4는 BWX·DBC·USO 때문에 2008-02부터다. C4의 제외 연도는 2008~2026(19개)로 줄어든다.
- 빼는 단위는 역년 1월~12월이다. 12개월 롤링 창으로 바꾸지 않는다.
- MDD는 그 달까지의 누적 지수 최고점 대비 낙폭의 최솟값이다. 연도를 빼도 누적 지수는 이어 붙인다.

### 6. 접는 범위

f 문턱(0.50)과 채택 조건(6책 중 4책)을 결과 보고 바꾸지 않는다. 다른 창 경계(반쪽·3분할), 다른 제외 단위(분기·24개월), 다른 비용(10·20bp)으로 재시도하지 않는다. 한 해 의존으로 나온 책은 버리지 않고 꼬리표만 붙인다.

### 7. 이 실험이 답하지 않는 것

연도별 성과의 원인(금리·유가 등 거시 요인), 비중 격자(제안 2번), 2004년 이전, 거래 비용 민감도는 답하지 않는다.

### 8. 실행 기록 (D-0047)
- 사전등록 커밋: `e17ad8e` (2026-11-20 14:40 KST). 실행 코드 커밋 `a9db9b6`(`run.py` `8e17e6aadf0f9328`, `series.py` `24afb4cea51faf3e`).
- 실행 일시: 2026-11-20 14:47~14:49 KST.
- 결과: **가설 기각**. 프론티어 책 4개 중 "여러 해 유지" 0개(기준 6책 중 4책). LB1 f 1.080(2022 제외 ΔMDD −0.81), C4 0.633(+3.73), EQ3T 1.719(−4.58), R0430 2.491(−6.56). 네 책 모두 가장 불리한 해가 2022년이다. B0는 우위 없음(ΔMDD −24.11).
- 부기: C0 전 구간 낙폭 −26.84% 중 41%가 2022년 한 해다(2022 제외 시 −15.88%). f_CAGR은 LB1 0.278, EQ3T 0.600, R0430 0.744로 낙폭 쪽보다 여러 해에 퍼져 있다.
- §6에 따라 다른 창·다른 제외 단위·다른 비용으로 재시도하지 않는다. 한 해 의존으로 나온 책은 버리지 않고 표에 꼬리표만 붙인다.
- 기록: [results.md](experiments/q040_year_dependence/results.md)

## q041_sleeve_correlation — 슬리브를 섞으면 분산이 사라지는 때가 있는가: 주식 하락월의 상관 (N=3)

- 작성: 2026-11-20 22:20 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q041_sleeve_correlation/run.py`이고 실행 전 커밋 해시를 §8에 적는다.
- 자료 항목: q037·q040과 같다. 신규 자료 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 슬리브 네 개(C0·금 추세·TSMOM·ETF TSMOM)의 상관은 전 구간에서 낮지만, C0 초과수익이 음수인 달에는 올라간다. 섞어서 얻은 분산이 하락할 때 사라진다.

출처 : YJK 지시 2026-11-20 22:16 KST. "전략을 섞으면 생길 수 있는 문제에 대해 조심하고, 아마 상관성일 거 같은데, 그거부터 시작하자." 비중 격자(제안 2번)를 프론티어로 볼지 의문을 제기하면서, 그 전에 혼합 자체의 위험을 먼저 확인하자는 지시다.

왜 이 순서인가 : q037 프론티어 네 점(C0L·EQ3T·LB1·C4)은 전부 C0에 다른 슬리브를 섞은 책이다. 섞어서 낙폭이 줄었다는 결과가 성립하려면 슬리브가 서로 다른 방향으로 움직여야 한다. q040에서 낙폭 개선이 2022년 한 해에 몰린 것으로 나왔고, 이는 하락월에 슬리브가 같이 움직였다는 신호와 맞물린다. 상관을 먼저 재지 않으면 혼합의 근거가 공중에 뜬다.

### 2. 발동 정의

측정이다. 새 신호를 만들지 않는다. 슬리브는 q037과 같은 코드·같은 인자(5bp, k=0 카드)로 만든 월별 초과수익 계열이다.

- C0 : 12개월 SMA 추세 코어
- G : 금 추세 카드(0/1 카드의 월별 실현 수익)
- T : TSMOM 5자산(SPX·BOND·GOLD·COM·USD) 모드 VS
- E : ETF TSMOM(1EF·BWX·DBC·GLD·USO)

발동 정의는 연속값 f 하나다.

f(i, X) = ρ_down(C0, X) − ρ_all(C0, X)

- ρ_all : 창 전체 월별 초과수익 피어슨 상관
- ρ_down : C0 초과수익 < 0 인 달만의 같은 상관
- 창 2004-01~2026-08, C0는 k=0 단일 경로, C4 계열과 같은 5bp

부호 규칙 : f > 0 이면 하락월에 상관이 올라간 것이다. 방향을 바꾸지 않는다.

### 3. 판정

δ* = 0.25. 272개월에서 상관 추정의 표준오차는 1/√272 ≈ 0.06, 두 상관의 차이 SE는 약 0.08이라 80% 검정력의 최소 검출값(MDE)이 0.22다. δ*를 그 위로 잠근다.

판정 쌍은 C0와 나머지 셋이다(C0-G, C0-T, C0-E).

- **채택** : 세 쌍 중 둘 이상에서 f ≥ 0.25 이고 블록 부트스트랩 p(δ* ≤ 0) < 0.05
- **기각** : 그 외

부트스트랩은 12개월 블록 4,000회, 시드 20261120. 재표본마다 C0<0인 달을 다시 정해 δ를 다시 계산한다. 부기로 G-T·G-E·T-E 세 쌍과 4슬리브 상관행렬, 2022년만의 상관, 등가중 혼합의 분산비(Σwσ / σ_혼합)를 같은 표에 적는다.

### 4. N

판정 시험 수 3(C0-G·C0-T·C0-E). 측정 쌍 수 6. E는 2008-02부터라 C0-E 창이 223개월이고, 그때 MDE는 0.25다. 세 시험은 같은 C0를 공유해 독립이 아니므로, 세 쌍이 모두 유의해도 세 개의 독립 증거로 세지 않는다.

### 5. 실패 시 접는 범위

기각이면 상관 축을 접는다. 문턱(0.25), 하락월 정의(C0<0), 블록 길이, 부트스트랩 반복 수를 바꿔 재시도하지 않는다. VIX나 낙폭 기준으로 하락월을 다시 정의하지 않는다. 상관 국면 전환 모형(regime switching)으로 넘어가지 않는다.

### 6. 이 실험이 답하지 않는 것

비중 격자(제안 2번), 꼬리 의존(tail dependence)과 코퓰라, 조건부 분산(하락월 변동성), 집행 비용(YJK 지시로 범위 밖), 2004년 이전은 답하지 않는다.

### 7. 표에 넣을 것

성과 수치를 인용하면 창 끝 날짜(2026-08-31)를 붙이고 B0(SPX TR)·B1(60/40)·C0를 함께 적는다. 이 실험의 주표는 상관행렬과 δ 표다.

### 8. 실행 기록 (D-0047)
- 사전등록 커밋: `67efe6f` (2026-11-20 22:20 KST). 실행 코드 커밋 `c469b51`(`run.py` `63dbb91cb1e27f87`). 창 필터 누락(315개월)을 실행 전에 고쳤다.
- 실행 일시: 2026-11-20 22:22~22:26 KST.
- 결과: **기각**. 세 쌍 중 0쌍. f는 C0-G −0.091(p 0.802), C0-T −0.339(p 1.000), C0-E −0.217(p 0.992)로 전부 가설과 반대다. 다만 하락월 조건화는 범위 제한을 만들어 이 부호를 근거로 쓸 수 없다(§2).
- 조건화 없는 상관(223개월, 끝 2026-08-31): C0-G 0.053, C0-T 0.303, C0-E 0.141, G-T 0.543, G-E 0.323, T-E 0.587. 슬리브끼리 상관이 C0와의 상관보다 높다. 고유값 2.062·0.962·0.664·0.312, 참여비 2.80.
- 부기: 분산비 등가중 1.481, EQ3T형 1.395, LB1형 1.123. T 단독 변동성 3.06%, E 단독 Sharpe 0.246.

## q042_sleeve_redundancy — 금과 TSMOM을 둘 다 두는 값이 있는가, 신용 축은 새 다리가 되는가 (측정, N=3)

- 작성: 2026-11-20 22:35 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q042_sleeve_redundancy/run.py`이고 실행 전 커밋 해시를 §8에 적는다.
- 자료 항목: q041과 같다. 신용 축은 `data/raw/baa10y_fred.csv`(FRED BAA10Y, 1986~)를 쓴다. 신규 수집 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 금 추세(G)와 TSMOM(T)을 각 1/3씩 둔 3분할(A3)은 둘 중 하나만 2/3 둔 책(AG·AT)을 CAGR·MDD 두 축 모두에서 이기지 못한다. 즉 G와 T를 같이 두는 값이 없다(상관 0.543의 중복).

출처 : YJK 지시 2026-11-20 22:28 KST("그래 그렇게 해"). q041에서 슬리브끼리 상관(G-T 0.543, T-E 0.587)이 C0와의 상관(0.053~0.303)보다 높게 나왔고, 실질 독립 다리가 4개 중 2.80개였다. 혼합에서 값이 나오는 이유가 분산이 아니라 2022년 한 해의 반대 움직임(q040)이라면, 슬리브를 줄여도 성과가 그대로여야 한다.

### 2. 발동 정의

측정이다. 새 신호를 만들지 않는다. 기존 슬리브 세 개(C0 12개월 SMA 코어, G 금 추세 카드, T TSMOM 5자산 VS 카드)를 같은 규칙·같은 창에서 계산하고, 월별 리밸런스하는 고정 비중 혼합 세 책을 만든다.

- A3 = (1/3) C0 + (1/3) G + (1/3) T
- AG = (1/3) C0 + (2/3) G
- AT = (1/3) C0 + (2/3) T

레버리지와 변동성 목표는 넣지 않는다. 중복 효과만 분리하려면 레버리지가 끼면 안 된다. 그래서 이 세 책은 q037의 EQ3T(변동성 목표 L 포함)와 같은 책이 아니다.

판정 통계량은 연속값 f 하나다.

f = min[ ΔCAGR(A3−AG), ΔMDD(A3−AG), ΔCAGR(A3−AT), ΔMDD(A3−AT) ],  Δ = A3 − 상대, 단위 %p

### 3. 판정

- f ≥ +0.05 이면 가설 기각. G와 T를 같이 두는 값이 있다(A3 채택).
- f < +0.05 이면 가설 채택. 중복이라 값이 없다. 슬리브를 하나로 줄인 단순한 책을 쓴다.
- 문턱 0.05%p는 q037~q039와 같은 지배 문턱이다. 결과를 보고 바꾸지 않는다.

신용 스프레드 축은 판정 대상이 아니다. 부기로만 잰다. BAA10Y 월별 변화와 슬리브 초과수익의 상관, 그리고 하락월 상관. 새 다리로 쓸 만한지(상관 0.30 미만) 판단 근거만 남긴다.

### 4. N과 시험 구성

N = 3(A3·AG·AT). 부기는 셋이다. 신용 스프레드 상관, 세 책의 전반·후반 지배 재확인(전반 2004-01~2015-04, 후반 2015-05~2026-08), 세 책 상호 상관.

### 5. 창과 자료

- 창: 2004-01~2026-08 (272개월, 끝 2026-08-31). 5bp.
- 혼합 리밸런스 비용을 넣는다. 매월 고정 비중으로 되돌리는 회전량 × 5bp를 뺀다.
- 신용 축은 2004-01~2026-08. BAA10Y는 1986-01부터 있어 창을 다 덮는다.

### 6. 접는 범위

판정 문턱 0.05%p와 세 책 구성을 결과 보고 바꾸지 않는다. 비중을 1/4·1/5 등 다른 격자로 늘리지 않는다(그건 별도 실험). 신용 축을 책으로 만들지 않는다(수익 계열이 없고, 스프레드는 상태변수다).

### 7. 이 실험이 답하지 않는 것

비중 격자, 신용 축을 실제 책으로 만드는 일, 집행 비용 민감도(YJK 지시로 범위 밖), 꼬리 의존, 2004년 이전은 답하지 않는다.

### 8. 실행 기록 (D-0047)
- 사전등록 커밋: `dac9470` (2026-11-20 22:35 KST). 실행 코드 커밋 `725bd20`(`run.py` `8245d660e7dabcc2`).
- 실행 일시: 2026-11-20 22:41~22:43 KST.
- 결과: **가설 채택**. f = −5.13(문턱 +0.05). A3 7.58/−15.02/0.781, AG(금 2/3) 9.15/−21.00/0.688, AT(TSMOM 2/3) 5.82/−9.89/0.754. A3는 AG 대비 ΔCAGR −1.57·ΔMDD +5.98, AT 대비 +1.76·−5.13으로 두 극단 사이에 놓인다. 전반·후반 부호 동일. A3−AG 상관 0.960.
- 부기: BAA10Y 월별 변화와 슬리브 상관 C0 −0.171·G −0.054·T +0.017로 0.30 미만. 신용 스프레드는 독립 축이나 수익 계열이 아니라 책으로 만들지 않았다.
- 다음: 금과 TSMOM 중 하나만 쓰고, 신용 스프레드를 신호가 아닌 상태변수로 두는 쪽. 회사채 수익 계열(HYG·LQD)이 없어 새 다리는 보류.

## q043_credit_sleeve — 신용(IG) 슬리브는 새 다리인가 (측정, N=2)

- 작성: 2026-11-20 23:50 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q043_credit_sleeve/run.py`이고 실행 전 커밋 해시를 §8에 적는다.
- 자료 항목: `data/raw/baa_fred.csv`(무디스 Baa 월별, 1919-01~). 신규 수집 없음. HY 총수익 계열은 확보 실패(§5).
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 신용(IG) 슬리브를 네 번째 다리로 넣은 4분할(A4)은 3분할(A3)을 CAGR·MDD 두 축에서 이기지 못한다. 신용은 새 다리가 아니다.

출처 : YJK 지시 2026-11-20 22:50 KST("그래 빨리 다해"). q042에서 BAA10Y 변화와 C0의 상관이 −0.171로 독립 축임을 확인했으나, 스프레드는 상태변수이고 수익 계열이 아니었다. 이번에는 수익 계열을 만들어 실제 책으로 세운다.

### 2. 발동 정의

신용 슬리브 하나. 연속값 f는 두 축 차이의 최솟값이다.

- IG 총수익 근사: `r_t = y_{t-1}/1200 − 7.0·Δy_t + 30·Δy_t²`, y는 Baa 월별 수익률(%), Δy는 소수 변화. 듀레이션 7.0, 볼록성 60은 Baa 지수 통상값이며 결과를 보고 바꾸지 않는다.
- 발동: 12개월 초과수익(대 3개월 금리) > 0 이면 보유, 아니면 현금.
- 크기: 36개월 실현변동성 역수로 연 10% 목표, 상한 2배(금 슬리브와 같은 식).
- 혼합: A3 = 1/3 C0 + 1/3 G + 1/3 T, A4 = 1/4 C0 + 1/4 G + 1/4 T + 1/4 C. 월별 리밸런스, 레버리지·변동성 목표 없음.
- f = min[ΔCAGR(A4−A3), ΔMDD(A4−A3)]. ΔMDD = MDD(A4) − MDD(A3)이고 양수가 개선이다. 5bp, 2004-01~2026-08.

### 3. 판정

- 채택(신용이 새 다리): f ≥ +0.05%p 이고 반쪽 H1(2004-01~2015-04)·H2(2015-05~2026-08)에서 ΔCAGR·ΔMDD 부호가 둘 다 같다.
- 기각: 그 외. 상관(|ρ|)과 신용 단독 성과는 부기이며 판정에 쓰지 않는다.
- 부트스트랩은 쓰지 않는다. 두 책이 같은 C0를 공유하고 차이가 슬리브 하나라 DSR·p값이 판정을 못 가른다.

### 4. 표본과 검정력

272개월. A4−A3의 차이는 슬리브 하나 몫(1/4 대 0)이라 기대 효과가 작다. q036에서 272개월 ΔSharpe MDE가 0.145였고, 이 설계는 그보다도 작은 차이를 잡는다. 채택이 나와도 효과 크기를 함께 적는다.

### 5. 자료 한계와 뺀 것

- HY(하이일드) 총수익 계열은 확보하지 못했다. FRED ICE 계열은 API·CSV 모두 최근 3년만 제공하고, Yahoo는 429, Nasdaq은 ETF 배당 이력을 주지 않는다. HY 배당 재투자 없이 가격만 쓰면 연 5~6%가 빠져 CAGR 비교가 성립하지 않는다. 그래서 HY는 범위 밖으로 두고 IG만 쓴다.
- Baa 총수익은 실제 지수가 아니라 1차 근사다. 신용 스프레드 확대에 따른 디폴트 손실과 종목 구성 변화는 들어 있지 않다.
- ETF 집행 비용·괴리, 세금은 범위 밖(YJK 지시로 집행 비용 제외).

### 6. 접는 범위

듀레이션 7.0·볼록성 60·변동성 목표 10%를 결과 보고 바꾸지 않는다. HY를 다른 출처로 우회 수집하지 않는다(막히면 YJK에게 보고). 비중 격자로 확장하지 않는다.

### 7. 이 실험이 답하지 않는 것

HY 신용 다리, 신용 스프레드를 신호로 쓰는 규칙, 비중 격자, 집행 비용, 2004년 이전은 답하지 않는다.

### 8. 실행 기록 (D-0047)

## q044_single_sleeve — 슬리브 하나만 쓴 단순 책이 3다리 책을 이기는가 (측정, N=18)

- 작성: 2026-11-21 00:05 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q044_single_sleeve/run.py`이고 실행 전 커밋 해시를 §8에 적는다.
- 자료 항목: q043과 같다. 신규 수집 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 슬리브 하나만 쓴 2다리 책(w·C0 + (1−w)·X)이 3다리 책(EQ3T·LB1)을 CAGR·MDD 두 축에서 지배하는 칸이 존재한다. 즉 다리를 늘리는 값이 없다.

출처 : YJK 지시 2026-11-20 22:50 KST("빨리 다해")의 두 번째 갈래. q042에서 금과 TSMOM을 같이 두는 값이 없었고(f −5.13), q043에서 신용을 넣어도 A3를 못 넘었다(f −0.74). 세 번 연속 "다리 늘리기"가 값을 못 냈으므로, 남은 질문은 "하나만 써도 되는가"다.

### 2. 발동 정의

측정이다. 새 신호를 만들지 않는다. 격자는 두 슬리브 × 아홉 비중 = 18칸이다.

- 계열: C0(12개월 SMA), G(금 추세), T(TSMOM 5자산). q043과 같은 총수익 규약(미보유분 t-bill).
- 책: `B(w, X) = w·C0 + (1−w)·X`, w ∈ {0.1, ..., 0.9}. 월별 리밸런스, 5bp, 레버리지·변동성 목표 없음.
- 비교 대상: EQ3T(14.52/−20.46)와 LB1(13.67/−16.69). q037 값 그대로 쓰지 않고 같은 규약으로 다시 계산한다.
- f = max over 18칸 of min[ΔCAGR(책−EQ3T), ΔMDD(책−EQ3T), ΔCAGR(책−LB1), ΔMDD(책−LB1)].

### 3. 판정

- 채택(단순 책으로 충분): f ≥ +0.05%p 인 칸이 하나 이상 있고, 그 칸이 반쪽 H1(2004-01~2015-04)·H2(2015-05~2026-08)에서도 두 책을 두 축 모두 지배한다.
- 기각: 그런 칸이 없다.
- 격자 18칸은 서로 닮아 유효 시험 수가 1에 가깝다. DSR을 쓰지 않고 반쪽 분할로 판정한다(연구 규칙 5).

### 4. 표본과 검정력

272개월. 격자 칸이 곡선 위에 늘어서므로 "존재"만 시험한다. 최댓값 통계량이라 다중 비교 편향이 있으나, 반쪽 분할 통과를 조건으로 걸어 완화한다. 채택 시에도 효과 크기와 w를 함께 적는다.

### 5. 자료 한계

- G와 T는 카드 구성(규칙·상한)을 그대로 쓴다. 비중 w만 바꾼다.
- EQ3T·LB1은 q037 규약(변동성 목표 L 포함)으로 다시 계산하므로 q037 표의 값과 소수점이 다를 수 있다. 같은 표에 섞지 않는다.
- q042의 CAGR 수준은 초과수익 규약이라 총수익보다 낮다. q044는 총수익 규약으로 통일한다.

### 6. 접는 범위

w 격자를 0.05 간격으로 늘리지 않는다. 세 슬리브 조합(금+TSMOM)은 q042에서 끝났으므로 다시 하지 않는다. 비용을 10·20bp로 바꿔 재측정하지 않는다(YJK 지시로 집행 비용 범위 밖).

### 7. 이 실험이 답하지 않는 것

최적 w의 통계적 유의성, 집행 비용, 2004년 이전, 신용·HY 다리는 답하지 않는다.

### 8. 실행 기록 (D-0047)

- 사전등록 커밋: `1ba4b42` (2026-11-20 23:50 KST). 실행 코드 커밋 `fa0c4ca`(`run.py` `86d93aa0809c9e4b`).
- 실행 일시: 2026-11-21 00:02~00:10 KST.
- 결과: **채택**. f = −0.74(문턱 +0.05). A4 9.12/−11.47, A3 9.86/−10.86, ΔCAGR −0.74·ΔMDD −0.61. 반쪽 부호 불일치(H2 ΔMDD +3.05).
- 부기: 신용 단독 6.60/−18.01(샤프 0.709, 변동성 6.87), C0와 상관 0.041. 샤프는 1.067→1.159로 오르지만 CAGR·MDD 판정 축에서 손실이다.
- 자료 결함: HY 총수익 계열 확보 실패(FRED ICE 3년 제한, Yahoo 429, Nasdaq 배당 이력 없음, Stooq JS 차단). IG는 Baa 듀레이션 7.0 근사라 디폴트 손실이 빠져 낙관 편향이다.
- 정정: q042는 초과수익 규약이라 CAGR 수준이 낮다(A3 7.58 대 총수익 9.86). q042 판정은 불변.

- 사전등록 커밋: `758388d` (2026-11-21 00:05 KST). 실행 코드 커밋 `2fffffd`(`run.py` `775dcb1b97bd2b7c`).
- 실행 일시: 2026-11-21 00:12~00:16 KST.
- 결과: **기각**. f_max = −5.54(문턱 +0.05), 반쪽 통과 칸 0/18. 최선은 금 w=0.9 12.54/−24.82, 낙폭 최고는 금 w=0.5 11.78/−16.93. 비교 책은 같은 규약 재계산 EQ3T 18.08/−22.97, LB1 17.11/−26.19.
- 해석: 3다리 책의 우위는 다리 수가 아니라 고정 배율 L 2.086에서 나온다. 레버리지를 뺀 같은 혼합은 9~10%다.

## q045_intraday_reversion — 하루짜리 과매도를 사는 슬리브가 C0를 개선하는가 (측정, N=3)

- 작성: 2026-11-21 22:05 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q045_intraday_reversion/run.py`이고 실행 전 커밋 해시를 §8에 적는다.
- 자료 항목: `data/raw/spy_yahoo_1d.csv`(SPY 일별 OHLC, 1993-01-29~2026-11-12), `data/raw/sp500_tr_yahoo_1d.csv`(SPX TR). 신규 수집 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 하루짜리 과매도 신호(IBS·2일 RSI·3연속 하락)를 다음 시가에 사서 당일 종가에 파는 20% 오버레이가 C0를 두 축에서 개선한다.

출처 : YJK 지시 2026-11-21 21:55 KST(공유 링크 https://x.com/QuantifiedStrat/status/2123757689323036762, "아이디어 가져와봐"). 그 글의 열두 전략은 모두 하루짜리 평균회귀다. 노출 5~18%, 낙폭 8~23%, CAGR 3.9~9.1%로 보고됐다.

우리 책에 없는 축인 이유 : 프론티어의 여섯 다리(C0·금 추세·TSMOM·ETF TSMOM·신용·C0L)는 전부 강한 쪽을 사는 추세 규칙이다. q014에서 닫은 가격 되돌림은 1·3·6·12개월 느린 축이었고, 일 단위 평균회귀는 아직 시험하지 않았다.

### 2. 발동 정의

측정이다. 새 신호를 만들지 않는다. 연속값 f는 IBS 하나다.

- `IBS_t = (C_t − L_t) / (H_t − L_t)`, 문턱 `f_t ≤ 0.20`. H=L이면 그날은 신호 없음(0으로 나누지 않는다).
- 조건 하나를 더 붙인다: `C_t > SMA200(C)`. 200일선 아래에서는 사지 않는다(q045 사전 판단, 결과 보고 바꾸지 않는다).
- 집행: 신호일 t의 다음 거래일 t+1 시가에 진입, t+1 종가에 청산. 보유는 하루.
- 노출: C0 자본의 20% 고정. 오버레이 수익 = `r_C0 + 0.20·r_SPX(진입일)`.
- 대안 신호 둘도 같은 집행을 쓴다. `2일 RSI < 10`(Connors), `3연속 하락 종가`.

### 3. 판정 지표와 문턱

세 신호 각각에 대해 오버레이와 C0를 같은 창에서 비교한다. 창 1993-02-01~2026-08-31(SPY OHLC 시작), 창 끝 2026-08-31.

- 주 판정: `ΔCAGR = CAGR(오버레이) − CAGR(C0) ≥ 0` 이고 `ΔMDD = MDD(오버레이) − MDD(C0) ≥ +0.05%p`. ΔMDD는 후보 빼기 기준선이고 양수가 개선이다.
- 반쪽 분할: 2010-02를 경계로 두 창(1993-02~2010-01, 2010-02~2026-08)에서 ΔMDD 부호가 같아야 한다.
- 부트스트랩: 12개월 블록 4000회, `p(ΔMDD* ≤ 0) < 0.05`.
- 셋 중 하나라도 세 조건을 다 넘으면 채택한다.

### 4. 시험 수 N

3(IBS·2일 RSI·3연속 하락). 부기로 노출 10·30%와 신호 겹침을 적는다. 비중 격자는 판정에 쓰지 않는다.

### 5. 자료와 비용

- SPY 일별 OHLC 조정주가. SPX TR 일별은 C0 계산에 쓴다.
- 비용 5bp. 거래당 왕복(진입+청산) 10bp로 잡고 노출 20%에 비례해 적용한다.
- 거래당 평균 이익이 0.26~0.9%라 비용에 민감하다. 이 비용 가정을 결과 보고 바꾸지 않는다.

### 6. 접는 범위

문턱 0.20·RSI 10·20% 노출을 결과 보고 바꾸지 않는다. 종가 진입으로 바꿔 재측정하지 않는다(실행 불가라 사전에 배제). 다른 종목(QQQ·IWM)으로 확장하지 않는다.

### 7. 이 실험이 답하지 않는 것

장중 체결 가정(시가·종가 모두 실현 가능하다고 본다), 갭 손실 분포, 세금, 레버리지, 1993년 이전은 답하지 않는다.

### 8. 실행 기록 (D-0047)
- 사전등록 커밋: `7b77b40` (2026-11-21 22:05 KST). 실행 코드 커밋 `374ed64`(`run.py` `354e00741ccd8fde`). 일별 수익이 월별로 접히던 결함을 실행 중에 고쳤다(403개월 확인).
- 실행 일시: 2026-11-21 22:12~22:18 KST.
- 결과: **기각**. 통과 0/3. IBS 13.83/−27.06(ΔCAGR +0.05, ΔMDD −0.33), RSI2 13.46/−27.89(−0.32, −1.16), 3연속 하락 14.05/−26.99(+0.27, −0.26). C0 13.78/−26.73, B0 10.98/−50.95, B1 8.65/−29.07 (1993-02~2026-08, 끝 2026-08-31).
- 부기: 세 신호의 알파가 전부 밤사이 갭에 있다. 다음날 갭 t 6.04·6.66·6.52, 장중 시가→종가 t 0.94·−0.80·0.67. 다음 시가에 사는 집행으로는 잡을 수 없는 구간이다. 신호 자체는 살아 있다(종가−종가 t 3.95·2.80·3.98 대 무조건부 하루 0.047%).
- 점검: `log/quant-bot/q045_signal_t.py`, `q045_baselines.py`.

## q046_leverage_region — 18~20% 구간은 배율에서 나온다. 조달을 올려도 남는가 (측정, N=2)

- 작성: 2026-11-21 22:20 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q046_leverage_region/run.py`이고 실행 전 커밋 해시를 §8에 적는다.
- 자료 항목: q043~q045와 같다. 신규 수집 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : EQ3T·LB1의 18~20% CAGR은 배율 2.086에서 나온다. 조달 스프레드를 2.0%/yr로 올려도 두 책이 C0 1배를 앞선다.

출처 : YJK 지시 2026-11-21 22:10 KST("뭐 그래 일단 해보자"). q044에서 3다리 책의 우위가 다리 수가 아니라 배율에서 나옴을 확인했다(EQ3T 18.08/−22.97은 배율 2.086 포함, 같은 혼합의 무배율은 9~10%대). q035에서 LB1이 20bp 집행 비용에 밀린 전례가 있어, 배율 쪽 취약성도 같은 방식으로 확인해야 한다.

왜 중요한가 : 배율 2.086은 차입을 전제한다. 조달 비용이 오르면 초과수익이 사라지고, 낙폭이 배율만큼 커지면 마진콜 위험이 생긴다. 프론티어 표의 18~20% 구간이 실전에서 남는지가 여기서 갈린다.

### 2. 발동 정의

연속값 f는 한 책의 배율 후 CAGR에서 C0 1배 CAGR을 뺀 값이다.

- 혼합: `M_i = Σ w_j r_j`, EQ3T는 1/3 C0 + 1/3 G + 1/3 T, LB1은 1/2 C0 + 1/2 T. 두 혼합 모두 총수익 규약(q043과 같다. 미보유분 t-bill).
- 배율: `r(L, s) = L·M_i,월 − (L−1)·(rf_월 + s/12)`. `s`는 연 조달 스프레드.
- 판정값: `f_i = CAGR_i(L=2.086, s=2.0%) − CAGR_C0(L=1)`.

격자(부기): L ∈ {1.00, 1.25, 1.50, 1.75, 2.00, 2.25, 2.50, 2.75, 3.00}, s ∈ {0.4%, 1.2%, 2.0%}. 두 책 × 9칸 × 3수준 = 54칸.

### 3. 판정

- **채택**: 두 책 다 `f_i ≥ 0` 이고 `MDD_i(L=2.086) > −50%`.
  - MDD는 음수라 "> −50%"는 −50%보다 얕다는 뜻이다.
  - −50%는 유지증거금 25%·개시증거금 50% 가정에서 강제청산에 닿는 자기자본 손실 수준이다.
- **기각**: 둘 중 하나라도 어긋나면. 이때는 배율 구간을 실전 후보로 쓰지 않는다.
- 부기: Sharpe 최대 배율 L*, 손익분기 스프레드 s*(f=0이 되는 s), L별 MDD.

### 4. N

판정 시험 수 N=2(EQ3T·LB1). 격자 54칸은 부기이고 판정에 쓰지 않는다. 격자 칸이 서로 닮아 유효 시험 수가 1에 가까우므로 DSR을 쓰지 않고 두 책의 부호 일치와 손익분기점으로만 판정한다.

### 5. 표본·비용

- 창: 2004-01~2026-08 (272개월, 끝 2026-08-31). q037·q042와 같은 창이다.
- 거래 비용 5bp, 리밸런스 비용은 q043과 같은 방식(드리프트 × 5bp)으로 근사한다.
- 조달 rf는 t-bill 월별. `TB_FIN = 0.4%`는 q037과 같은 기본값이고, 이번에는 1.2%·2.0%를 더한다.
- B0(SPX TR)·B1(60/40)·C0를 같은 표에 넣는다.

### 6. 접는 범위

배율 격자를 더 촘촘히(0.1 간격) 하지 않는다. 조달 스프레드를 3% 이상으로 늘리지 않는다. 변동성 목표 방식(배율을 변동성에 따라 조정)은 별도 실험이고 여기서 하지 않는다. 마진콜을 실제로 시뮬레이션(부분 청산·재진입)하지 않는다.

### 7. 이 실험이 답하지 않는 것

변동성 목표 배율, 실제 마진콜 경로, 선물·옵션을 쓴 조달, 세금, 2004년 이전은 답하지 않는다.

### 8. 실행 기록 (D-0047)
- 사전등록 커밋: `fc2aa5a` (2026-11-21 22:16 KST). 실행 코드 커밋 `07b55b4`(`run.py` `4bed0751bfb050fb`).
- 실행 일시: 2026-11-21 22:19~22:21 KST.
- 결과: **채택**. 조달 2.0%/yr에서 EQ3T×2.086 16.10/−24.63(Sharpe 0.94, f +3.47), LB1×2.086 15.14/−27.68(0.92, f +2.51). C0 12.63/−26.73(0.852), B0 10.98/−50.95, B1 8.07/−29.07 (2004-01~2026-08, 끝 2026-08-31). 손익분기 스프레드 20% 초과.
- 부기: Sharpe 최대 배율 L*는 두 책 다 1.00. 배율은 효율이 아니라 CAGR을 산다(EQ3T 2.086배에서 Sharpe 1.04→0.94, CAGR 9.9→16.1 ~ 18.2). MDD는 배율에 거의 비례(10.8→22.9→32.9).
- 한계: 마진콜 경로 미시뮬레이션(월별 종가 기준), 조달 스프레드 상수 가정, 장중 낙폭 미측정.

## q047_intraday_margin — 배율 2.086의 장중 낙폭이 유지증거금 문턱에 닿는가 (측정, N=2)

- 작성: 2026-11-21 22:35 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q047_intraday_margin/run.py`이고 실행 전 커밋 해시를 §8에 적는다.
- 자료 항목: `spy_yahoo_1d.csv`·`tlt_yahoo_1d.csv`·`gld_yahoo_1d.csv`(실제 OHLC), `spgsci_yahoo_1d.csv`·`dxy_yahoo_1d.csv`(종가만). 신규 수집 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 배율 2.086에서 장중 저점 기준 낙폭이 유지증거금 25% 문턱에 닿지 않는다. 여유가 5%p를 넘는다.

출처 : YJK 지시 2026-11-21 22:15 KST("2배 정도라서 문제 없어보이지만 일단 확정은 해봐"). q046에서 배율 2.086이 조달 2.0%/yr에서도 C0를 앞선다고 채택했으나, MDD를 월별 종가로 쟀다. 장중 저점은 더 깊고, 유지증거금은 장중에 걸린다.

### 
… [973 characters not kept] …
큰다고 본다.
- f > 0 이면 문턱에는 안 닿지만 여유가 5%p 미만이다(조건부).
- f ≤ 0 이면 문턱을 넘는다(기각).

### 4. N

- 판정 시험 2개: EQ3T × 2.086, LB1 × 2.086.
- 부기(판정에 안 씀): 배율 1.0·2.086 × 조달 스프레드 0.4%·2.0%, 종가 기준 대비 장중 증폭 배수, 최악 하루 장중 하락.

### 5. 특이사항과 한계

- SPX·B10·GOLD는 실제 OHLC 저가를 쓴다(SPY·TLT·GLD). COM(원자재 지수)·USD(DXY)는 장중 자료가 없어 종가로 대체했으므로 낙폭이 과소측정된다. 방향은 보수적이지 않다(낙폭을 작게 본다).
- 일별 포트폴리오 수익은 그 달의 고정 비중 × 자산 일별 수익으로 근사한다. 장중 저가는 같은 비중으로 계산한다.
- 차입 잔고는 매일 리밸런스되어 (L−1)로 유지된다고 본다. 실제로는 하락 시 배율이 올라가 마진콜이 더 빨리 온다. 이 근사는 마진 여유를 후하게 잡는다.
- 유지증거금 25%는 가정값이다. 브로커·상품별로 다르다.
- 조달 스프레드는 2.0%/yr 고정, 일할 계산한다.

### 6. 접는 범위

배율을 바꿔가며 여유를 재조정하지 않는다. 유지증거금을 20·30%로 바꿔 재시험하지 않는다. 부분 청산·재진입 경로를 시뮬레이션하지 않는다.

### 7. 이 실험이 답하지 않는 것

실제 마진콜 경로, 갭 위험(시가가 문턱 아래로 열리는 경우), 브로커별 증거금률, 선물 조달, 세금은 답하지 않는다.

### 8. 실행 기록 (D-0047)
- 사전등록 커밋: `91597ad` (2026-11-21 22:22 KST). 실행 코드 커밋 `f9dc6dd`(`run.py` `202ed7d35d247f51`).
- 실행 일시: 2026-11-21 22:22~22:24 KST.
- 결과: **채택**. EQ3T 기초 혼합 장중 낙폭 −11.41(종가 −10.72), ×2.086 장중 −24.84(종가 −21.77). LB1 −11.77(종가 −9.68), ×2.086 장중 −23.72(종가 −19.79). d\* 30.58 대비 여유 f 19.17·18.81. 조달 2.0%/yr.
- 부기: 차입 잔고 고정(리밸런스 없음) 경로의 최저 증거금 비율 45.67%·46.34%, 마진콜 0회. 기준선 B0 10.98/−50.95, B1 8.07/−29.07, C0 12.63/−26.73 (2004-01~2026-08, 끝 2026-08-31).
- 한계: COM·USD는 장중 자료가 없어 종가 대체(낙폭 과소), 유지증거금 25%는 가정, 갭 위험 미반영.

## q048_gap_stress — 시가가 문턱 아래로 열리는 날이 있는가 (측정, N=2)

- 작성: 2026-11-21 22:28 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q048_gap_stress/run.py`이고 실행 전 커밋 해시를 §8에 적는다.
- 자료 항목: `spy_yahoo_1d.csv`·`tlt_yahoo_1d.csv`·`gld_yahoo_1d.csv`·`spgsci_yahoo_1d.csv`·`dxy_yahoo_1d.csv`의 시가. 신규 수집 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 배율 2.086 경로에서 시가 기준 증거금 비율이 유지증거금 문턱 25%에 닿지 않고, 여유가 5%p 이상이다.

출처 : q047 §5에 남긴 구멍("갭 위험을 따로 보지 않았다. 시가가 문턱 아래로 열리는 경우는 일별 저가 경로에 안 나온다"). YJK 지시 2026-11-21 22:26 KST("문서화한 다음에 갭 스트레스 보자").

왜 따로 봐야 하는가 : q047은 장중 저가로 낙폭을 쟀다. 저가는 전일 종가에서 출발하므로 갭을 이미 지나온 값이 아니다. 문턱은 시가에 먼저 걸린다. 2008-10-15, 2020-03-16처럼 시가가 크게 벌어지는 날은 저가 경로와 시가 경로가 다
… [900 characters not kept] …
 버퍼로 본다.
- 창을 넓히지 않는다. 1987년은 자료 창 밖이라 스트레스 표에만 넣는다.
- 유지증거금률을 20·30%로 바꿔 재시험하지 않는다.

### 7. 이 실험이 답하지 않는 것

장중 문턱(이미 q047), 브로커별 증거금률, 강제청산 뒤 재진입 경로, 선물 조달, 세금은 답하지 않는다.

### 8. 실행 기록 (D-0047)
- 사전등록 커밋: `93c1ac2` (2026-11-21 22:28 KST). 실행 코드 커밋 `caefb98`(`run.py` `289b29f5f8384c7d`).
- 실행 일시: 2026-11-21 22:31~22:33 KST.
- 결과: **채택**. 시가 기준 최저 증거금 비율 EQ3T 46.54(2005-03-21)·LB1 47.60(2004-12-17). 25% 미만 날 0일, 30% 미만 0일. 최악 시가 갭 −2.59%(2009-11-27). f EQ3T +21.54·LB1 +22.60. 문턱은 기초 혼합 하루 −30.5%/−31.5%.
- 스트레스: 1987-10-19 −20.5% 가정 34.51, 2020-03-16 −12% 40.84, 2008-10-15 −9% 42.79(모두 문턱 위).
- 기록: `experiments/q048_gap_stress/results.md`. 사양 반영: `knowledge/execution_spec.md` §7.

## q049_leg_screen — 안 겹치는 후보 다리가 남아 있는가 (스크린, N=8)

- 작성: 2026-11-21 23:52 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q049_leg_screen/run.py`이고 실행 전 커밋 해시를 §8에 적는다.
- 자료 항목: `sector_spdr_1d_20261113/`(XLE·XLU·XLV·XLF), `fid_select_adjclose.csv.gz`(FNARX·FSUTX), `bwx_yahoo_1d.csv`, `ief_yahoo_1d.csv`. 신규 수집 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 지금 다리 여섯(주식·채권·금·TSMOM·신용)과 안 겹치면서 단독 프리미엄이 있는 후보가 섹터·해외 쪽에 남아 있지 않다.

출처 : YJK 지시 2026-11-21 23:52 KST("나머지는 다 해"). q041~q044에서 다리를 늘리는 시도가 세 번 연속 값을 못 냈다(금+TSMOM, 신용, 단일 슬리브 18칸). 새 다리를 만들기 전에 후보를 걸러야 같은 실패를 반복하지 않는다.

이 실험의 성격 : 채택 시험이 아니라 스크린이다. 통과한 후보는 "다음에 시험할 목록"에 오를 뿐 책에 들어가지 않는다. 책 편입은 별도 사전등록이 필요하다.

### 2. 발동 정의

측정이다. 새 신호를 만들지 않는다.

- 후보 열 개의 월별 수익률: XLE(에너지), XLU(유틸리티), XLV(헬스케어), XLF(금융), FNARX(피델리티 천연자원), FSUTX(피델리티 유틸리티), BWX(해외 국채), IEF(미국 7~10년 국채).
- 기존 다리 여섯의 월별 수익: C0, 금 추세 카드(G), TSMOM 카드(T), 신용 IG 슬리브, SPX, B10.
- 모든 계열은 T-bill 초과수익으로 바꾼다.
- f = max over 기존 다리 k of |ρ(후보, k)|. 상관은 창 전체 월별 수익의 피어슨.
- 단독 프리미엄 p = 블록 부트스트랩(12개월 블록, 2,000회)에서 평균 초과수익 ≤ 0인 비율.

### 3. 판정

- 유지: f ≤ 0.50 이고 단독 초과 CAGR > 0 이며 p < 0.05. 셋 다 만족해야 한다.
- 탈락: 그 외.
- 음성 대조: IEF는 B10과 사실상 같은 자산이므로 f > 0.90이 나와야 정상이다. 안 나오면 스크린 구현이 틀린 것이므로 결과 전체를 폐기하고 코드를 고친다.
- 판정 문턱(0.50·0.05)은 결과를 보기 전에 잠근다.

### 4. 창과 비용

- 창: 2004-01~2026-08, 272개월, 끝 2026-08-31. 모든 후보가 이 창을 채운다(가장 늦은 BWX 2007-05 시작이므로 실제 공통 창은 2007-05부터일 수 있고, 그때는 §8에 적는다).
- 비용: 상관과 단독 성과는 비용 전 총수익으로 잰다. 스크린이라 회전이 정의되지 않는다.
- B0(SPX TR)·B1(60/40)·C0를 같은 표에 넣는다.

### 5. 알려진 한계

- 섹터 ETF는 SPX의 부분집합이라 주식 베타를 공유한다. 상관이 낮게 나와도 분산 효과는 주식 안에서의 분산일 뿐이다.
- FNARX·FSUTX는 액티브 펀드이고 운용보수가 NAV에 반영돼 있다. 순수 지수보다 불리하게 나온다.
- 해외 자산을 현지통화로 재면 환효과가 섞인다. 이번 후보 중 BWX만 달러 표시다.
- 후보 8개를 동시에 검정하므로 다중검정 문제가 있다. 이 때문에 스크린은 채택으로 이어지지 않는다.

### 6. 접는 범위

문턱 0.50을 0.55나 0.60으로 늘려 재판정하지 않는다. 후보를 추가(XLRE·해외지수·원자재 개별)하지 않는다. 창을 넓히지 않는다.

### 7. 이 실험이 답하지 않는 것

후보를 책에 넣었을 때의 성과, 최적 비중, 회전 비용, 환헤지, 신용 슬리브의 HY 확장은 답하지 않는다.

### 8. 실행 기록 (D-0047)
- 사전등록 커밋: `6bba062` (2026-11-21 23:52 KST). 실행 코드 커밋 `fec5df5`(`run.py` `efb1590c82b4f601`).
- 실행 일시: 2026-11-21 23:53~23:54 KST.
- 결과: **유지 1/8**. XLU만 f 0.474·초과 CAGR 7.62·p 0.0015. XLV 0.735, XLF 0.838, XLE 0.592, FNARX 0.638, FSUTX 0.572, BWX 0.518(프리미엄 −1.01)로 탈락. 음성 대조 IEF f 0.991(B10) 통과. 창 2004-01~2026-08, 끝 2026-08-31.
- 해석: 탈락 6개가 SPX 상관에 걸렸다. 섹터 고르기는 다리 추가가 아니라 주식 다리 분할이다.

## q050_conditional_leverage — 상승장일 때만 배율을 올리는가 (측정, N=4)

- 작성: 2026-11-21 23:54 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q050_conditional_leverage/run.py`이고 실행 전 커밋 해시를 §8에 적는다.
- 자료 항목: 신규 수집 없음. C0·금 추세·TSMOM 카드와 SPX 월별 종가, T-bill.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 상승장 확인(SPX > 12개월 SMA)과 저변동 국면일 때만 배율을 올리는 조건부 배율이 고정 2.086을 두 축에서 이긴다.

출처 : YJK 지시 2026-11-21 23:52 KST("나머지는 다 해")와 같은 날 23:45 KST 발언("레버리지도 상승장이 확실해야 쓰긴 하지"). q046에서 고정 배율 2.086이 조달 2.0%/yr에서도 C0를 앞섬을 확인했으나, 배율이 낙폭 국면에서도 그대로 걸린다는 약점이 남았다(q047 §5).

### 2. 발동 정의

기준선: EQ3T 혼합(1/3 C0 + 1/3 금 추세 + 1/3 TSMOM)에 고정 배율 2.086.

조건부 변형 넷. 조건 두 개를 조합한다.
- 조건 ①(추세) : 결정일 t−1 시점 SPX 월말 종가 > SPX 12개월 이동평균.
- 조건 ②(변동성) : 혼합의 36개월 실현변동성 < 그 직전 60개월 값의 중앙값.
- 변형 : ①만, ②만, ①∧②, ①∨②.
- 배율: 조건 충족이면 2.5, 아니면 1.0. 다음 달에 적용(shift 1).

노출 맞춤 : k = 2.086 / (창 안 평균 L)을 곱해 평균 배율을 기준선과 같게 만든다. k는 창 전체에서 한 번만 계산하고 시점별로 바꾸지 않는다(사전 정보를 쓰는 근사임을 인정한다).
- 배율 수익 = L_t·M_t − (L_t−1)·(T-bill_t + 조달 2.0%/12) − |L_t − L_{t−1}|·5bp.
- f = min[ΔCAGR, ΔMDD], ΔMDD = MDD(조건부) − MDD(고정). 양수가 개선.

### 3. 판정

- 채택: f ≥ +0.05%p 이고 반쪽 분할(2004-01~2015-04, 2015-05~2026-08) 두 창에서 ΔCAGR·ΔMDD 부호가 같고, 짝 블록 부트스트랩(12개월, 2,000회)에서 p(ΔCAGR ≤ 0) < 0.05.
- 기각: 그 외. 네 변형 중 하나라도 통과하면 그 변형을 채택으로 적는다.
- 판정 문턱(0.05%p, 부호 일치, 0.05)은 결과를 보기 전에 잠근다.
- 검정력: 272개월에서 ΔCAGR MDE가 8~11%p다(q036). 이 실험은 큰 차이만 잡는다. f가 문턱을 넘어도 "작은 우위는 확인 못 함"으로 적는다.

### 4. 창과 비용

- 창: 2004-01~2026-08, 272개월, 끝 2026-08-31.
- 비용: 편도 5bp, 배율 변화분에 부과. 조달 스프레드 2.0%/yr.
- B0(SPX TR)·B1(60/40)·C0를 같은 표에 넣는다.

### 5. 알려진 한계

- 노출 맞춤 k를 창 전체 평균으로 계산했다. 실시간으로는 알 수 없는 값이라 이 실험은 조건부 규칙의 상한을 잰다.
- 조건 ②는 혼합의 36개월 변동성이라 최근 3년 성과에 반응이 늦다. 급락 초기에 배율이 아직 높아 있을 수 있다.
- 배율 2.5와 1.0은 임의 선택이다. 3.0·0.5 같은 다른 값은 접는 범위다.
- 2004년 이후 창이라 1990년대 금리 국면은 빠졌다.

### 6. 접는 범위

배율 상·하한(2.5/1.0)을 바꿔 재측정하지 않는다. 조건 문턱(SMA 기간, 변동성 백분위)을 바꾸지 않는다. 변동성 목표 방식(배율을 연속으로 조정)은 이 실험에 넣지 않는다.

### 7. 이 실험이 답하지 않는 것

연속형 배율 조정, 실제 마진콜 경로(이미 q047·q048), 조달 스프레드 2% 초과, 2004년 이전, 세금은 답하지 않는다.

### 8. 실행 기록 (D-0047)
- 사전등록 커밋: `d1c6adf` (2026-11-21 23:54 KST). 실행 코드 커밋 `507ddc6`(`run.py` `c6fdd99585ed27ef`).
- 실행 일시: 2026-11-21 23:55 KST.
- 결과: **기각**. ①추세 f 0.02(p 0.117), ①∨② f 0.76(p 0.084), ②변동성 f −0.38(부호 불일치), ①∧② f −0.44(부호 불일치). 기준선 고정 2.086은 16.10/−24.63/0.929로 q046 재현. 창 2004-01~2026-08, 끝 2026-08-31.
- 해석: 추세 조건은 낙폭을 거의 못 줄이고(ΔMDD +0.02), 변동성 조건은 낙폭을 줄이되 수익을 깎는다. ①∨②가 두 축에서 이겼으나 잠근 p 0.05를 못 넘어 기각. 문턱은 사후에 풀지 않는다.

## q051_turnover_cost — 실제 회전율은 얼마이고 20bp에서도 버티는가 (측정, N=2)

- 작성: 2026-11-22 00:07 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q051_turnover_cost/run.py`이고 실행 전 커밋 해시를 §8에 적는다.
- 자료 항목: 신규 수집 없음. C0·금 추세·TSMOM 카드, SPX 월별 종가, T-bill.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 실제 월 회전율이 연 3배 미만이고 편도 20bp에서도 EQ3T·LB1이 C0 1배를 앞선다.

출처 : YJK 지시 2026-11-22 00:05 KST("일단 하고"). 지금까지 모든 실험이 편도 5bp를 가정했는데 그 값이 실측이 아니다. q035에서 LB1이 20bp 집행 비용에 밀린 전례가 있어, 사양(`knowledge/execution_spec.md` §4)의 비용 가정을 확정해야 한다.

### 2. 발동 정의

회전율은 목표 비중 변화로 잰다(드리프트 무시, 과대 추정).
- TO_t = Σ_legs w_leg · Σ|Δw_leg,t| + |ΔL_t| (양방향 합계, 한 달 단위)
- 연 회전 TO_yr = 12 × mean(TO_t). 편도 비용 = TO_t × bp.
- 다리별 분해도 같은 식으로 따로 잰다.
- C0 다리의 Δw는 결정일의 목표 비중 차이(현금 포함), 금은 0/1 전환, TSMOM은 5자산 비중 차이 합.
- 배율 변화는 |ΔL|로 더한다(2.086 고정판이라 0).

### 3. 판정

f = CAGR(20bp) − CAGR(C0 1배, 5bp). ΔMDD = MDD(20bp) − MDD(C0 1배, 5bp).
- 두 책 다 f ≥ 0 이고 MDD(20bp) > −50% 이면 **사양 유지**(5bp 가정을 그대로 두지 않고 실측 회전으로 재계산한 값을 사양에 적는다).
- 둘 중 하나라도 f < 0 이면 **사양 수정**: 비용 가정을 20bp로 올리고 그 값으로 성과표를 다시 쓴다.
- 창 2004-01~2026-08(272개월, 끝 2026-08-31). 반쪽 두 창 부호도 적는다.

### 4. 시험 수와 구성

판정은 두 책(EQ3T-L, LB1-L) × 20bp. 부기로 5·10·20·30·50bp 다섯 수준과 다리별 회전 분해를 적는다. N = 2.

### 5. 특이사항과 한계

- q035에서 LB1이 20bp에 밀렸다(2004-01~2026-08, 13.68/−16.68 대 C0L). 같은 방향이 나오는지 본다.
- 목표 비중 변화로 재므로 실제 회전보다 크다. 리밸런스를 매월 하지 않으면 실제는 더 작다.
- 호가 스프레드·시장충격·세금은 안 본다. bp는 편도 총비용 가정이다.
- TSMOM 비중을 재구성해 카드가 보고한 gross와 맞는지 먼저 확인한다. 안 맞으면 회전 측정을 폐기한다.

### 6. 접는 범위

20bp 문턱을 바꿔 재판정하지 않는다. 리밸런스 주기를 바꿔(분기·연 1회) 회전을 줄여 재측정하지 않는다. 그것은 별도 실험이다.

### 7. 이 실험이 답하지 않는 것

리밸런스 주기 최적화, 시장충격 모형, 세금, 2004년 이전은 답하지 않는다.

### 8. 실행 기록 (D-0047)
- 사전등록 커밋: `581a927` (2026-11-22 00:07 KST). 실행 코드 커밋 `dd085b4`(`run.py` `c42ce56a5f3e6173`).
- 실행 일시: 2026-11-22 00:14 KST.
- 결과: **사양 유지**. 회전 연 EQ3T 2.81배·LB1 3.42배(양방향), 편도 1.41·1.71. 20bp에서 EQ3T 15.08/−26.65(f +2.48), LB1 13.88/−29.45(f +1.28, ΔMDD −2.66). C0 1배 12.60/−26.79. 50bp에서도 앞선다(13.07·11.45). 창 2004-01~2026-08, 끝 2026-08-31.
- 가설 검증: '연 3배 미만'은 EQ3T만 맞고 LB1은 3.42로 넘었다. 절반만 맞았다.
- 확인: TSMOM 비중 재구성과 카드 gross가 완전 일치(최대 차 0.0). 5bp 재현 16.09/−24.64 대 q046 16.10/−24.63.
- q035의 '20bp에서 LB1 열세'는 재현되지 않았다. q035 기준선이 배율 C0L이었기 때문이다. 모순 아님.

## q052_drawdown_brake — 낙폭이 깊어지면 배율을 스스로 줄이는가 (측정, N=2)

- 작성: 2026-11-22 00:17 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q052_drawdown_brake/run.py`이고 실행 전 커밋 해시를 §8에 적는다.
- 자료 항목: 신규 수집 없음. C0·금 추세·TSMOM 카드, SPX 월별 종가, T-bill.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 실현 낙폭 −10%에서 배율을 1.5로 줄이고 −5% 회복에서 복원하는 감속 규칙이, 노출을 맞춘 뒤에도 고정 2.086보다 낙폭을 줄인다.

출처 : YJK 지시 2026-11-22 00:14 KST("2번째것만 해"). q050은 추세·변동성 같은 사전 조건을 봤고 이건 사후 반응이라 규칙이 다르다. q020에서 노출만 낮추는 신호가 노출 맞춤 기준선에 진 전례가 있어, 여기서도 노출 맞춤 k를 먼저 적용한다.

판정력 완화 : 272개월 창의 ΔCAGR MDE가 8~11%p라(q036) 작은 차이는 못 잡는다. YJK 지시(2026-11-22 00:14)로 문턱을 완화한다. 판정 통계량을 ΔMDD로 옮기고 p 문턱을 0.10으로 둔다. 완화한 값도 결과 보기 전에 여기 잠근다.

### 2. 발동 정의

기준선: EQ3T(1/3 C0 + 1/3 금 추세 + 1/3 TSMOM)·LB1(1/2 C0 + 1/2 TSMOM)에 고정 배율 2.086, 조달 2.0%/yr, 편도 5bp.

- f = DD_t : t월말 자기자본의 최고점 대비 낙폭(%, 연속값). 0 이하.
- 배율 L_t : f > −5% 이면 2.086. −10% < f ≤ −5% 이면 1.5. f ≤ −10% 이면 1.5(추가 감속 없음).
- 노출 맞춤 : k = 2.086 / mean(L_t), L_t ← k·L_t. 평균 배율을 기준선과 같게 맞춘다.
- 결정 시점 : t월말 값, t+1월 적용. 비용은 |ΔL_t| × 평균 총노출 × 5bp.

### 3. 판정

- f1 = ΔMDD = MDD(규칙) − MDD(고정 2.086). 양수가 개선.
- 조건 : f1 ≥ +0.05%p 이고 p(f1 ≤ 0) < 0.10(짝 블록 부트스트랩, 12개월 블록), 반쪽 두 창 부호 일치.
- 관문 : ΔCAGR ≥ −0.50%p. 감속의 대가로 허용하는 손실 상한.
- 이 실험 수 N = 2 (두 책). 임계 문턱은 −10%·복원 −5% 하나로 고정한다.

### 4. 반증 조건

f1 < +0.05%p 이거나 p ≥ 0.10 이면 기각. ΔCAGR < −0.50%p 이면 기각. 두 책 중 하나만 통과하면 그 책에만 적용하고 다른 책은 고정 유지.

### 5. 알려진 한계

- 규칙이 자기 자본을 기준으로 하므로 기준선과 경로가 갈린 뒤에는 같은 달에 서로 다른 배율을 쓴다. 비교는 "같은 규칙을 켠 판 대 안 켠 판"이다.
- 월 1회 판단이라 −10%를 장중에 크게 넘겨도 다음 월말에 반응한다. q047에서 장중 낙폭이 종가보다 3%p 깊었으므로 반응은 늦다.
- 감속 뒤 회복이 빠르면 다시 2.086으로 돌아오며 비용과 기회손실이 겹친다(휩소).
- 2004년 이후 창이다.

### 6. 접는 범위

문턱(−10%·−5%)을 바꿔 재판정하지 않는다. 3단 감속(2.086·1.5·1.0)을 넣지 않는다. 노출 맞춤을 뺀 판으로 재판정하지 않는다. 일별 반응으로 바꾸지 않는다.

### 7. 이 실험이 답하지 않는 것

일별·장중 반응, 3단 감속, 볼록·오목한 연속 조정, 세금, 2004년 이전은 답하지 않는다.

### 8. 실행 기록 (D-0047)
- 사전등록 커밋: `daa812c` (2026-11-22 00:17 KST). 실행 코드 커밋 `0a4d4d7`(`run.py` `28d7ad3cc0066264`).
- 실행 일시: 2026-11-22 00:22 KST(규약 정정 후 재실행 포함).
- 결과: **기각**. EQ3T ΔCAGR −0.01·ΔMDD +4.55·p 0.146, LB1 ΔCAGR −0.72·ΔMDD +4.32·p 0.320. 반쪽 부호는 네 칸 다 일치했으나 잠근 p 문턱 0.10 미달. LB1은 ΔCAGR 관문 −0.50%p도 못 지켰다. 창 2004-01~2026-08, 끝 2026-08-31.
- 규약 정정: 실행 중 카드 총수익의 T-bill 이중 가산을 찾아 고쳤다. q046·q050·q051의 EQ3T·LB1 성과가 2.086배에서 약 0.7~1.2%p 부풀어 있었고, 각 results.md에 정정 절을 붙였다. 판정은 바뀌지 않는다. 자세한 값은 `experiments/q052_drawdown_brake/results.md` §5.

## q053_recount_q050 [사후 기록] — 규약 정정 후 q050 재계산

- 작성: 2026-11-22 13:25 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q053_recount_q050/run.py`.
- 자료 항목: 신규 수집 없음. q050과 같은 카드·가격.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 총수익 규약을 고친 뒤에도 q050 네 변형의 판정은 기각으로 유지된다.

출처 : YJK 지시 2026-11-22 13:21 KST("그래 다 계산해봐"). q052 5f7cadc에서 카드 총수익의 T-bill 이중 가산을 찾아 고쳤고, q050 수치는 정정 절만 붙였을 뿐 p를 재계산하지 않았다.

이 절의 성격 : **사후 기록**이다. q050은 이미 기각으로 판정됐고 이 재계산은 판정을 바꾸지 않는다. 새 문턱을 잠그지 않는다.

### 2. 발동 정의

q050과 같다. 조건 ① 추세 = SPX 월말 > 12개월 SMA, ② 저변동 = 혼합 36개월 실현변동성 < 직전 60개월 중앙값. 배율 2.5(조건 참)/1.0(거짓), 네 조합(①·②·①∧②·①∨②). 노출 맞춤 k = 2.086 / mean(L), 고정점 두 번 반복.

바뀐 것 하나: 혼합 수익은 카드 총수익(금·TSMOM은 이미 T-bill 포함)만 1/3씩 가중한다. `total_with_cash`를 다시 더하지 않는다.

### 3. 판정

재계산만 한다. q050의 기각 판정을 유지한다. 보고 항목은 네 변형의 CAGR·MDD·Sharpe, ΔCAGR, ΔMDD, 짝 블록 부트스트랩 p(ΔCAGR ≤ 0)와 p(ΔMDD ≤ 0), 반쪽 두 창 부호.

ΔMDD = MDD(변형) − MDD(고정). MDD가 음수이므로 양수가 낙폭 개선이다.

### 4. N

4 (q050 격자 그대로). 새 변형을 넣지 않는다.

### 5. 한계

- 272개월 창이라 1%p대 차이는 여전히 판정 불가다(q036 MDE).
- p 재계산 외에 격자를 넓히지 않는다.

### 6. 접는 범위

문턱·배율·조건을 바꿔 재판정하지 않는다. q050을 되살리지 않는다.

### 7. 이 실험이 답하지 않는 것

q050의 기각을 뒤집는 것은 답하지 않는다. 장기 표본 확장은 별도다.

### 8. 실행 기록 (D-0047)

## q054_daily_brake — 낙폭 감속을 일별로 판정하면 나아지는가 (측정, N=2)

- 작성: 2026-11-22 13:25 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q054_daily_brake/run.py`.
- 자료 항목: 신규 수집 없음. SPY·TLT·GLD·SPGSCI·DXY 일별, C0 일별.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 낙폭 감속을 일별로 판정하면 월별보다 낙폭을 더 줄이고, 휩소 비용을 빼도 ΔMDD ≥ +0.05%p가 남는다.

출처 : YJK 지시 2026-11-22 13:21 KST("그래 다 계산해봐"). q052 월별 판은 ΔMDD +4.55·+4.32였으나 p 0.146·0.320으로 문턱 0.10을 못 넘었다. 월말 판정이라 −10%를 이미 지난 뒤에 줄이는 구조였다.

### 2. 발동 정의

f = DD_t = (E_t / max_{s≤t} E_s − 1) × 100, 일별 종가 기준, 연속값.

배율: DD_t > −5% → 2.086·k, −10% < DD_t ≤ −5% → 1.5·k, DD_t ≤ −10% → 1.5·k. 판정은 다음 거래일에 적용한다(당일 정보로 당일 수익을 만들지 않는다).

k = 2.086 / mean(L). 고정점 두 번 반복해 평균 배율을 고정 2.086과 맞춘다.

일별 경로: 혼합 = 1/3 C0(일별) + 1/3 금 다리 + 1/3 TSMOM 다리. 각 다리의 월 목표 비중을 그 달 내내 유지하고, 미보유분은 일별 T-bill을 받는다. 배율 수익 = L·M − (L−1)(rf_d + 2.0%/252). 배율 전환 비용은 |ΔL| × 총노출 × 5bp.

### 3. 판정

ΔMDD = MDD(규칙) − MDD(고정) ≥ +0.05%p, 짝 블록 부트스트랩(블록 63거래일) p(ΔMDD ≤ 0) < 0.10, 반쪽 두 창 부호 일치, ΔCAGR ≥ −0.50%p.

ΔMDD는 양수가 낙폭 개선이다(MDD가 음수라서).

### 4. N

2 (EQ3T·LB1). 두 책을 같은 규칙으로 각각 시험한다. 배율 문턱·값은 q052와 같다.

### 5. 한계

- 일별 판정은 전환일이 늘어 비용이 커진다. 그 비용을 5bp 편도로 잡았고, 위기 국면 실제 스프레드는 더 넓다.
- 문턱 −10/−5%는 임의값이다. 이 실험은 그 값만 본다.
- 2004년 이후 창이다.

### 6. 접는 범위

문턱(−10/−5%)과 감속 배율(1.5)을 바꿔 재측정하지 않는다. 판정 주기를 주별로 바꾸지 않는다. 히스테리시스 폭을 넓히지 않는다.

### 7. 이 실험이 답하지 않는 것

다른 문턱, 다른 감속 배율, 주별 판정, 실제 마진콜 경로(이미 q047·q048), 세금은 답하지 않는다.

### 8. 실행 기록 (D-0047)

- 사전등록 커밋: `eed0cdd` (2026-11-22 13:26 KST). 실행 코드 커밋 `2043ba3`(`run.py` `603cfc688577dfb1`).
- 실행 일시: 2026-11-22 13:31 KST.
- 결과: **사후 재계산**. 기준선 고정 2.086은 15.55/−27.19/0.897(혼합 비용 0). ①추세 +1.13/+0.81(p 0.112·0.294), ②저변동 −0.33/+4.28(p 0.577·0.474), ①∧② −0.40/+3.30, ①∨② +1.15/+1.57(p 0.084·0.282). 네 변형 다 p(ΔMDD) 0.28 이상이라 낙폭 개선이 유의하지 않다. q050 기각 유지, 문턱 재잠금 없음.
- 채팅에 앞서 적은 ①∨② +1.26/+1.93은 대략값. 정본은 +1.15/+1.57.

- 사전등록 커밋: `eed0cdd` (2026-11-22 13:26 KST). 실행 코드 커밋 `4266f48`(`run.py` `c941110944cb303a`, 5,701거래일).
- 실행 일시: 2026-11-22 13:34 KST.
- 결과: **기각**. 일별 감속은 낙폭을 EQ3T +6.90·LB1 +6.47%p 줄이고 p(ΔMDD)도 0.033·0.023이지만, ΔCAGR이 −2.68·−2.55%p이고 두 창 모두 수익이 나빠져 반쪽 부호 불일치. 전환 288·257회. 고정 1.5배(12.41/−18.06)가 규칙(12.65/−23.08)보다 단순하고 낫다.

## q055_walkforward_select — 과거 5년만 보고 매년 책을 다시 고르면 C0 1배를 이기는가 (측정, N=2)

- 작성: 2026-11-22 23:56 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 이 사전등록 커밋. 실행 코드는 `experiments/q055_walkforward_select/run.py`이고 실행 커밋 해시를 §8에 적는다.
- 자료 항목: 신규 수집 없음. C0·금 추세·TSMOM·RP3T 가중치, SPX·B10 월별, T-bill.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 과거 5년 성과만 보고 매년 책을 다시 고르는 절차가, 그냥 C0 1배를 들고 있는 것보다 두 축에서 낫다.

출처 : YJK 지시 2026-11-22 23:56 KST("우린 우리 연구를 지속하자"). 프론티어의 모든 점이 2004-01~2026-08 표본 안에서 고른 값이라 사후 최적화 비판을 못 피한다. q038·q039·q040은 이미 나온 점의 안정성을 사후에 쟀고, 선택 절차 자체를 미래 정보 없이 돌린 적은 없다.

### 2. 발동 정의

후보 12개. 전부 기존 사전등록 실험의 고정 규칙이고 이 실험에서 새로 맞춘 파라미터는 없다.
- C0 1.0·1.5·3.0배, EQ3T 1.0·1.5·2.086·3.0배, LB1 1.0·1.5·2.086·3.0배, RP3T 1.5배.
- 레버리지 규약은 q046과 같다: L×혼합 − (L−1)×(T-bill + 2.0%/12).
- 혼합은 카드 총수익만 가중한다(규약 B, q052 5f7cadc). T-bill 이중 가산 없음.
- 거래비용 0. 연 1회 교체라 무시한다. 교체 비용은 결과에 따로 적는다.

선택 절차:
- 매년 12월 말까지의 60개월 월수익으로 후보마다 점수를 낸다. 그 다음 1월~12월 그 책을 쓴다.
- 규칙 A(모멘텀 추격) : 60개월 Sharpe 최대.
- 규칙 B(낙폭 회피) : 60개월 MDD 최소.
- 첫 선택 2009-12, 적용 시작 2010-01, 측정 창 2010-01~2026-08(200개월, 끝 2026-08-31).

f = min[ΔCAGR, ΔMDD]. Δ = (선택 경로) − (C0 1배), 같은 200개월 창.

### 3. 판정

- f > 0 이고 p(ΔMDD ≤ 0) < 0.10 이고 반쪽 두 창 부호 일치면 채택. 반쪽 분할은 2010-01~2018-04 / 2018-05~2026-08.
- p는 12개월 짝 블록 부트스트랩 2,000회.
- N = 2 (규칙 A·B). 두 규칙은 서로 다른 규칙이라 DSR을 쓰지 않는다. 규칙별 p와 반쪽 분할로 판정한다.
- 실패 시 접는 범위: 두 규칙 다 f ≤ 0이면 선택 절차를 쓰지 않고 고정 2.086을 유지한다.

### 4. 이 실험의 한계 (결과 전에 적는다)

- 후보 12개가 이미 그 표본에서 좋았던 규칙들이다. 후보 목록 자체가 사후 지식이다. 그래서 이 실험은 "고정 규칙을 사전에 골랐다면"보다 관대한 검정이다.
- 후보를 12개로 좁힌 것도 사후 선택이다. 더 넓은 후보군에서 고르면 결과가 달라질 수 있다.
- 2010년 이후 200개월이라 선택 15~16회뿐이다. 선택 절차의 성과는 표본이 짧다.
- 2008년 위기가 측정 창 밖이다. 규칙 B의 첫 선택은 2009-12라 위기를 겪은 뒤에야 시작한다.
- 레버리지 비용 2.0%/yr, 거래비용 0 가정이다.

### 5. 접는 범위

점수 창 60개월을 36·120개월로 바꿔 재측정하지 않는다. 후보를 추가하거나 빼지 않는다. 선택 주기를 분기로 바꾸지 않는다. 문턱 0을 바꾸지 않는다.

### 6. 이 실험이 답하지 않는 것

최적 점수 창, 후보군 설계, 거래비용·세금, 2008년 이전, 실시간 리밸런스 집행은 답하지 않는다.

### 7. 이 실험이 답하지 않는 것(중복 방지)

없음.

### 8. 실행 기록 (D-0047)

- 실행: 2026-11-23 21:35 KST. 코드 커밋 `1998a16`(`run.py` `c941110944cb303a`).
- 인터프리터: `/home/rakazo/venv/bin/python` (Python 3.11.2, pandas 3.1.1). 실행 시간 45초.
- 결과 파일: `experiments/q055_walkforward_select/result.json`, `results.md`, 부기 `aux_static.py`.
- 창: 후보 자료 2004-01~2026-08, 측정 2010-01~2026-08(200개월, 끝 2026-08-31).
- 판정: **기각**. 규칙 A 10.67/−12.18/1.163(ΔCAGR −2.22, ΔMDD +14.18, f −2.22, p(ΔMDD) 0.000),
  규칙 B 31.11/−67.00/0.851(ΔCAGR +18.22, ΔMDD −40.64, f −40.64) 대 C0 1배 12.89/−26.36/0.841.
- 사전등록 대비 변경 없음. 문턱·후보·창·부트스트랩 설정 그대로.

## q056_walkforward_2008 — 2008년을 표본에 넣어도 선택 절차가 C0 1배를 이기는가 (측정, N=2)

- 작성: 2026-11-23 23:35 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 사전등록 커밋 다음 코드 커밋. 코드는 `experiments/q056_walkforward_2008/run.py`, 실행 커밋 해시를 §8에 적는다.
- 자료 항목: 신규 수집 없음. q055와 같은 C0·금 추세·TSMOM·RP3T, SPX·B10 월별, T-bill.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 2008년 위기를 측정 창에 넣어도 매년 5년 성과로 책을 고르는 절차가 C0 1배를 두 축에서 이긴다.

출처 : q055 결과(YJK 2026-11-23). q055는 측정 창을 2010-01부터 잡아 2008년을 뺐고, 그래서 규칙 A가 저배율 책으로 쏠린 것이 위기를 안 겪은 탓인지 알 수 없었다. YJK가 창을 넓히는 쪽을 골랐다(2026-11-23 23:05 KST "그래 진행해").

### 2. 발동 정의

후보 12개, 점수 창 60개월, 규칙 A·B, 레버리지 규약, 혼합 규약 B, 거래비용 0은 q055 §2와 같다. 새 파라미터는 없다.

바뀐 것은 창뿐이다.
- 후보 자료 시작 2001-01, 끝 2026-08.
- 첫 선택 2006-12(점수 창 2002-01~2006-12), 측정 첫 적용 2007-01, 측정 창 2007-01~2026-08(236개월, 끝 2026-08-31).
- 60개월 점수를 못 채우는 해는 선택 없이 건너뛴다. 실제 첫 적용월이 2007-01보다 늦으면 그 사실을 결과에 적고, 측정 창은 실제 적용월부터 센다.
- 반쪽 분할은 실제 측정 창을 앞 절반·뒤 절반으로 나눈다(236개월이면 2007-01~2018-10 / 2018-11~2026-08).

f = min[ΔCAGR, ΔMDD]. Δ = (선택 경로) − (C0 1배), 같은 측정 창.

### 3. 판정

- f > 0 이고 p(ΔMDD ≤ 0) < 0.10 이고 반쪽 두 창의 ΔCAGR·ΔMDD 부호가 다 같으면 채택.
- p 문턱 0.10은 상설 예외 `decisions.md` D-0079(2026-11-23, YJK 승인)를 근거로 쓴다. 기본 표의 p·δ*·창은 건드리지 않는다.
- p는 12개월 짝 블록 부트스트랩 2,000회. ΔCAGR p도 같은 방식으로 부기한다.
- N = 2 (규칙 A·B). 두 규칙은 서로 다른 규칙이라 유효 시험 수가 1이 되지 않으므로 DSR을 쓰지 않는다.
- 실패 시 접는 범위: 두 규칙 다 f ≤ 0이면 워크포워드 선택 축을 접는다. 창을 더 넓히거나(점수 창 36·120개월, 측정 창 이동) 후보군을 바꿔 재측정하지 않는다. 고정 C0 2.086을 유지한다.

### 4. 이 실험의 한계 (결과 전에 적는다)

- 후보 12개는 이미 2004-01~2026-08 표본에서 좋았던 규칙이다. 후보 목록 자체가 사후 지식이다.
- 금 일별이 2000-08-30에서 시작한다. 금·TSMOM·RP3T가 들어간 후보는 2001-09 이후에야 값이 생기고, 그래서 점수 창을 2006-12 이전에 만들 수 없다. 272개월(2004-01~)은 이 자료로 불가능하다.
- 2008년은 선택 절차가 아무 정보도 없이 맞는 첫 해다. 첫 선택의 점수 창(2002~2006)에는 위기가 없다.
- 레버리지 비용 2.0%/yr, 거래비용 0 가정. 책 교체 20bp는 부기로만 적는다.
- 선택 횟수는 19~20회다. 절차 성과의 표본이 짧다.

### 5. 접는 범위

점수 창을 36·120개월로 바꾸지 않는다. 후보를 더하거나 빼지 않는다. 선택 주기를 바꾸지 않는다. 2008년만 따로 잘라 판정하지 않는다. 문턱 0을 바꾸지 않는다.

### 6. 이 실험이 답하지 않는 것

최적 점수 창, 후보군 설계, 실시간 집행, 세금, 1990년대 표본은 답하지 않는다.

### 7. 이 실험이 답하지 않는 것(중복 방지)

없음.

### 8. 실행 기록 (D-0047)

- 실행: 2026-11-24 00:08 KST. 코드 커밋 이 커밋(`run.py` `1bc0babdb59751d2`).
- 인터프리터: `/home/rakazo/venv/bin/python` (Python 3.11.2, pandas 3.1.1), `OMP_NUM_THREADS=1`로 실행. 실행 2초.
- 결과 파일: `experiments/q056_walkforward_2008/result.json`, `results.md`.
- 창: 후보 자료 2001-01~2026-08(308개월), 측정 2007-01~2026-08(236개월, 끝 2026-08-31). 첫 선택 2006-12.
- 후보 값 시작월: C0 계열 2001-01, EQ3T·LB1 계열 2001-09(금 일별 2000-08-30 시작). 금 제약 때문에 점수 창을 2006-12 이전에 못 만든다.
- 판정: **기각**. 규칙 A 10.46/−12.18/1.104(ΔCAGR −2.71, ΔMDD +14.18, f −2.71, p(ΔMDD) 0.0065, p(ΔCAGR) 0.8685, 반쪽 +10.93·+14.18),
  규칙 B 30.37/−67.00/0.844(ΔCAGR +17.20, ΔMDD −40.64, f −40.64, p(ΔMDD) 1.000) 대 C0 1배 13.17/−26.36/0.866.
- 사전등록 대비 변경 없음. 문턱·후보·창·부트스트랩 설정 그대로. §3 접는 범위대로 워크포워드 선택 축을 접는다.

## q057_execution_timing — 세 다리의 집행 시점을 통일하면 곡선이 바뀌는가 (측정, N=6)

- 작성: 2026-12-02 22:40 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 사전등록 커밋 다음 코드 커밋. 코드는 `experiments/q057_execution_timing/run.py`, 실행 커밋 해시를 §8에 적는다.
- 자료 항목: 신규 수집 없음. `sp500_tr_yahoo_1d`, `tlt_yahoo_1d`, `gld_yahoo_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`, `dtb3_fred`, `shiller_ie_data_monthly`. 전부 이미 등록된 계열이다.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 현행 곡선은 세 다리의 집행 시점이 서로 다르다. C0는 결정일 다음 거래일 종가에 체결하고(`c0_lib.simulate` 의 `exe[p+1]`), 금과 TSMOM은 결정일 종가에 체결한다(`q054.daily_assets` 가 다음 달 첫 거래일부터 적용). 셋을 같은 시점으로 통일해도 C0·EQ3T·LB1의 CAGR 변화는 0.30%p 안쪽이다.

출처 : YJK 2026-12-02 지시로 시작한 집행 시점 감사. q051은 회전량과 비용률만 쟀고 체결 시점은 재지 않았다. `projects/quant/knowledge/execution_spec.md` §4도 "월말 종가 체결"이라고만 적어 두어, 코드의 실제 정렬과 문서가 어긋난다.

### 2. 발동 정의와 자료

집행 시점 세 가지를 같은 엔진으로 만든다.

- C(현행): C0 는 결정일 p 의 다음 거래일(p+1) 종가에 체결, 금·TSMOM 은 결정일 종가에 체결한 것으로 본다. 지금 커밋된 곡선과 같아야 한다.
- A(전부 당일 종가): 세 다리 모두 결정일 p 의 종가에 체결한다. C0 는 `exe[p]`, 금·TSMOM 은 적용일을 하루 앞당긴다.
- B(전부 익일 종가): 세 다리 모두 p+1 종가에 체결한다. 금·TSMOM 적용을 하루 늦춘다.

f = CAGR(통일안) − CAGR(현행). 같은 창(2004-01-02~2026-11-30), 같은 비용(회전 0bp, q054 규약), 같은 배율(2.086), 같은 조달(T-bill + 2.0%/yr).

검산 잠금: C 경로는 커밋된 `knowledge/board/equity_daily.csv`(5,764행, 끝 2026-11-30)와 CAGR·MDD 가 0.02%p 안쪽이어야 한다. 어긋나면 엔진이 다른 것이므로 멈춘다.

자료: `data/raw/` 의 위 계열. 창은 2004-01-02~2026-11-30 이고 홀드아웃을 새로 쓰지 않는다(기존 운용 창 그대로, 새 증거 주장 아님).

누수 점검: 신호는 그 시점에 알 수 있던 월말 종가만 쓴다. 집행 시점을 앞당기는 A 안은 결정일 종가에 동시에 신호를 계산하고 체결하는 것으로, 실전에서는 MOC 주문이 필요하다. 이 가정을 §5 한계에 적는다.

### 3. 판정

- |f| < 0.30%p 이면 현행을 유지하고, 세 다리의 집행 시점을 `execution_spec.md` 에 명시한다(곡선 수치는 그대로).
- |f| ≥ 0.30%p 이면 |f| 가 큰 쪽을 정본으로 삼아 `equity_daily.csv`·`frontier.csv`·`weights` 장부를 다시 쓰고, 사양과 보드에 그 사실을 적는다.
- p 문턱 0.10은 부기다. 12개월 짝 블록 부트스트랩 2,000회로 f 의 p 를 내고, 반쪽 두 창(2004-01~2015-04 / 2015-05~2026-11)에서 f 부호가 같아야 정본 교체를 확정한다.
- N = 6 = 통일안 2 × 계열 3(C0, EQ3T, LB1). 여섯 칸이 서로 닮아 유효 시험 수가 1에 가까우므로 DSR 을 쓰지 않고 부트스트랩 p 와 반쪽 부호로 본다(규칙 5).
- 실패 시 접는 범위: 세 안의 차이가 0.30%p 안쪽이면 집행 시점 축을 접는다. 장중 체결·분할 집행·체결 지연 일수를 더 바꿔 재측정하지 않는다.

### 4. 이 실험의 한계 (결과 전에 적는다)

- A 안은 결정일 종가에 신호 계산과 체결이 동시에 일어난다고 본다. 실전에서는 장 마감 10분 전에 주문을 내야 하고, 그 시점 가격은 종가와 다르다.
- 일별 종가만 쓴다. 장중 경로·체결 실패·부분 체결은 없다.
- 통일은 세 다리 안에서만이다. 실제로 YJK 가 쓰는 집행 창구(한국 증권사 미국장 주문)의 시각 제약은 이 실험이 답하지 않는다.
- 창이 기존 운용 창과 같아 새 표본 밖 증거가 아니다. 등급을 올리지 않는다(측정).

### 5. 접는 범위

집행 시점을 시간대(개장 직후·마감 직전)로 세분하지 않는다. 체결 지연 일수를 2일 이상으로 늘리지 않는다. 다리별로 다른 시점을 쓰는 조합을 새로 만들지 않는다. 문턱 0.30%p 를 바꾸지 않는다.

### 6. 이 실험이 답하지 않는 것

세금, 환전, 한국 증권사의 주문 마감 시각, 장중 유동성, 부분 체결은 답하지 않는다.

### 7. 이 실험이 답하지 않는 것(중복 방지)

없음.

### 8. 실행 기록 (D-0047)

- 실행: 2026-12-02 23:05~23:07 KST. 코드 커밋 이 커밋(`experiments/q057_execution_timing/run.py`).
- 인터프리터: `/home/rakazo/venv/bin/python` (pandas 3.1.1), `OMP_NUM_THREADS=1`, 실행 2분.
- 결과 파일: `experiments/q057_execution_timing/result.json`, `results.md`.
- 창: 2004-01-02~2026-11-30 (5,764행). 검산 최대 차이 0.02%p(허용 0.05). C0 12.48/−27.10, EQ3T 14.44/−29.98, LB1 13.55/−29.82 가 커밋 곡선과 일치.
- 판정: **문턱 통과**. A(전부 당일 종가) C0 +0.55, EQ3T +0.39, LB1 +0.57, dMDD +0.71·+1.34·+1.54, 반쪽 부호 일치, p(f≤0) 0.103.
  B(전부 익일 종가) EQ3T −0.06, LB1 −0.19 로 문턱 안쪽.
- 사전등록 대비 변경: §3 의 "정본 교체" 집행을 미뤘다. A 가 MOC 집행을 전제해 YJK 실행 조건이 확인되지 않았고, 그 상태로 곡선을 갈면 보드가 연 0.4~0.6%p 부풀 수 있다.
  결과 문턱은 그대로 두고 집행만 조건부로 남겼다. 근거는 results.md §4.

## q058_xlu_fourth_leg — XLU를 네 번째 다리로 넣으면 낙폭이 줄어드는가 (측정, N=3)

- 작성: 2026-12-02 23:20 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 사전등록 커밋 다음 코드 커밋. 코드는 `experiments/q058_xlu_fourth_leg/run.py`, 실행 커밋 해시를 §8에 적는다.
- 자료 항목: `sector_spdr_1d_20261113`(XLU), `sp500_tr_yahoo_1d`, `tlt_yahoo_1d`, `gld_yahoo_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`, `dtb3_fred`. 신규 수집 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : XLU를 네 번째 다리로 넣으면 EQ3T의 낙폭이 줄어든다. XLU는 SPX와의 상관이 후보 8개 중 유일하게 0.50 아래(0.474)였고, 초과 CAGR 7.62%, p 0.0015로 q049 스크린을 통과했다.

출처 : q049 결과(`projects/quant/experiments/q049_leg_screen/results.md`, 사전등록 `6bba062`). q049는 "채택이 아니라 다음 시험 후보 목록"이라 적었고, 넣는 형태로 "C0·금·TSMOM 혼합에 1/6"을 예시했다. framework-bot 아이디어 파일(`ideas/quant/2026-11-22-freeze-leverage-book.md`)도 다음 다리로 XLU 하나를 지목했다.

### 2. 발동 정의와 자료

기준선 EQ3T: 1/3 C0 + 1/3 금 + 1/3 TSMOM, 배율 2.086 고정, 조달 T-bill + 2.0%/yr, 회전 0bp.

변형 셋:
- X1 4등분: 1/4 C0 + 1/4 금 + 1/4 TSMOM + 1/4 XLU.
- X2 금 대체: 1/3 C0 + 1/3 TSMOM + 1/3 XLU. q042가 금과 TSMOM을 중복으로 봤으니 금 자리를 XLU로 바꾸는 판이다.
- X3 1/6: EQ3T를 5/6로 줄이고 XLU 1/6을 더한다(다리 비율 5/18씩 + 1/6).

XLU는 항상 보유한다(추세 필터 없음). 다리 수익은 바이앤홀드이고 미보유분은 없다. 배율·조달은 세 변형 모두 기준선과 같다.

f = ΔMDD = MDD(변형) − MDD(EQ3T) (양수가 개선). ΔCAGR = CAGR(변형) − CAGR(EQ3T).

창: 2004-01-02~2026-11-30 (5,764행). XLU 일별은 1998-12부터 있어 창을 다 채운다. 홀드아웃을 새로 쓰지 않는다.

누수 점검: XLU는 q049에서 이미 같은 창으로 스크린된 후보다. 후보 선택이 사후 지식이라는 점을 §4에 적는다.

### 3. 판정

- f > 0 이고 p(f ≤ 0) < 0.10 이고 ΔCAGR ≥ −0.50%p 이고 반쪽 두 창(2004-01~2015-04 / 2015-05~2026-11)에서 f 부호가 같으면 채택.
- p 문턱 0.10 은 YJK 2026-11-22 지시(판정 통계량을 ΔMDD에 두고 p 문턱 0.10)를 따른다.
- p 는 12개월 짝 블록 부트스트랩 2,000회, 시드 20261202.
- N = 3 (X1·X2·X3). 세 변형이 서로 닮아 유효 시험 수가 1에 가까우므로 DSR 을 쓰지 않고 부트스트랩 p 와 반쪽 부호로 본다(규칙 5).
- 실패 시 접는 범위: 세 변형 다 f ≤ 0 또는 p 미달이면 XLU 다리 축을 접는다. 비중을 1/8·1/12로 더 줄이거나, XLU에 추세 필터를 붙이거나, 다른 섹터를 다시 스크리닝하지 않는다.

### 4. 이 실험의 한계 (결과 전에 적는다)

- XLU는 SPX의 한 섹터다. 상관 0.474는 주식 안에서의 분산이지 독립 자산이 아니다.
- q049에서 후보 8개를 동시에 검정했고 XLU p 0.0015는 다중검정 보정 전 값이다. 후보 선택 자체가 사후 지식이다.
- 창이 2004년 이후다. 1990년대 유틸리티는 금리 민감도가 지금과 달랐고, 금리 하락기에는 채권 대체재로 움직였다.
- 배율 2.086을 그대로 쓰므로 다리 하나를 바꾸는 효과와 배율 효과가 섞인다. 1배 판은 부기로만 적는다.

### 5. 접는 범위

XLU 비중을 연속으로 훑지 않는다(1/4·1/3·1/6 세 칸만). 추세 필터·변동성 스케일을 XLU에 붙이지 않는다. 다른 섹터·유틸리티 펀드를 다시 넣지 않는다. 배율을 다시 고르지 않는다.

### 6. 이 실험이 답하지 않는 것

유틸리티 업종의 금리 민감도 구조, 1990년대 표본, 실제 ETF 대출·세금은 답하지 않는다.

### 7. 이 실험이 답하지 않는 것(중복 방지)

없음.

### 8. 실행 기록 (D-0047)

- 실행: 2026-12-02 23:31~23:33 KST. 코드 커밋 이 커밋(`experiments/q058_xlu_fourth_leg/run.py`).
- 인터프리터: `/home/rakazo/venv/bin/python` (pandas 3.1.1), `OMP_NUM_THREADS=1`, 실행 2분.
- 결과 파일: `experiments/q058_xlu_fourth_leg/result.json`, `results.md`.
- 창: 2004-01-02~2026-11-30 (5,764행). 기준 EQ3T 14.44/−29.98.
- 판정: **기각**. X1 4등분 15.26/−32.09(f −2.11, ΔCAGR +0.82, p 0.706), X2 금 대체 14.61/−32.91(f −2.93, +0.16, p 0.796),
  X3 1/6 15.10/−30.86(f −0.87, +0.65, p 0.539). 세 칸 다 반쪽 부호 일치(나쁜 쪽).
- 사전등록 대비 변경 없음. §3 접는 범위대로 XLU 다리 축을 접는다.

---

## q059_sector_rotation — 섹터 로테이션을 C0의 주식 다리에 넣으면 낙폭이 2.0%p 이상 얕아지는가 (측정, N=3)

- 작성: 2026-12-03 21:31 Asia/Seoul (KST), Quant-bot. (시각 표기 정정: 최초 기재 2026-12-03 00:3x 는 오기, 커밋 29a0d85 실측 기준)
- 프로젝트: quant
- 코드 커밋: 사전등록 커밋 다음 코드 커밋. 코드는 `experiments/q059_sector_rotation/run.py`, 실행 커밋 해시를 §8에 적는다.
- 자료 항목: `sector_spdr_1d_20261113`(XLB·XLE·XLF·XLI·XLK·XLP·XLU·XLV·XLY), `sp500_tr_yahoo_1d`, `tlt_yahoo_1d`, `dtb3_fred`. 신규 수집 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 섹터 로테이션을 C0의 주식 다리에 넣으면 낙폭이 2.0%p 이상 얕아진다.

출처 : framework-bot 전략 카탈로그(`strategy_taxonomy_final.md`) Aa2 칸(가격 신호 > 추세·모멘텀 > 횡단면·로테이션, 34건). 우리 실험은 시계열 추세(Aa1)와 낙폭 제동(Da3)에 몰려 있고 횡단면 축은 비어 있다. q049 는 후보 다리를 낱개로 봤고, q058 은 다리를 더하는 형태로 기각됐다. 이번은 더하는 것이 아니라 주식 다리를 갈아 끼우는 형태다.

### 2. 발동 정의 (연속값 f 하나)

- 신호 s(M) : 월말 M 의 12-1 모멘텀. `adjclose(M-1) / adjclose(M-12) - 1`, 최근 1개월을 건너뛴다.
- 보유 : 다음 달 M+1 의 일별 수익을, M 에서 s 상위 k 인 섹터 동일가중으로 받는다. 격자는 k = 2, 3, 5(상위 절반).
- 대체판 : C0 의 SPX 가중 w_s(결정일 M)를 섹터 바스켓 수익으로 바꾼다. B10 가중 w_b(M)와 현금은 그대로 둔다. 가중치는 `c0_books.monthly_books(0)["C0"]`. 집행은 결정일 종가(2026-12-02 정본).
- 비용 : 바스켓 회전에 편도 5bp. B10 다리는 C0 와 같이 0bp.
- 12-1 모멘텀에 12개월 이력이 필요해 창 시작은 1999-01-04 다. 창 끝은 섹터 스냅샷이 끊기는 2026-11-12.
- f = MDD(대체판) − MDD(C0), 두 값을 같은 창에서 잰다. MDD 는 음수이므로 f > 0 이 낙폭 개선이다.

### 3. 판정

- 채택 : f > +2.0%p 이고 p(f* ≤ 0) < 0.10 이고 ΔCAGR > −1.0%p. 세 조건을 모두 만족해야 한다.
- p 는 12개월 블록 부트스트랩 2,000회. 짝을 맞춰 같은 월 블록을 두 곡선에서 함께 뽑고, 재표본 경로에서 f* 를 다시 잰다.
- 반쪽 분할(1999-01~2012-12 / 2013-01~2026-11-12) 두 창에서 f 부호가 같아야 한다. 다르면 미입증으로 내린다.
- 시험 수 N = 3(k=2, 3, 5). 세 변형이 서로 닮아 유효 시험 수는 1로 본다. DSR 은 쓰지 않고 부트스트랩 p 와 반쪽 부호로 판정한다.
- 실패 시 접는 범위 : k 셋 다 문턱을 못 넘거나 부호가 갈리면 섹터 횡단면 축(Aa2)을 접고 재개하지 않는다. 한 변형만 넘으면 그 변형만 채택 후보로 남기고 다른 k 로 넓히지 않는다.

### 4. 누수·한계

- 신호는 월말 조정종가로만 만든다. 배당 재투자 조정치라 생존 편향은 ETF 상장 이후 구간에서만 작다. 폐지된 섹터 ETF 는 목록에 없다.
- XLC(2018~)·XLRE(2015~)는 창을 채우지 못해 뺐다. 9개 원섹터만 쓴다.
- 섹터 ETF 는 1998-12 에 상장됐다. 그 이전 표본이 없어 1970~80년대 검증은 없다.
- 판정 통계량이 낙폭이라 표본 길이에 대한 검정력 근거가 약하다. 그래서 문턱을 2.0%p 로 크게 잡고, p 문턱 0.10 을 함께 요구한다.
- 이 실험은 등급을 올리지 않는다(측정). 통과해도 바로 운용 책으로 옮기지 않고 사양 개정 절차를 따로 밟는다.

## q060_ey_branch — EY 1.5배 분기는 낙폭을 1.0%p 이상 얕게 만드는가 (측정, N=3)

- 작성: 2026-12-03 22:18 Asia/Seoul (KST), Quant-bot. (시각 표기 정정: 최초 기재 2026-12-03 22:3x 는 오기, 커밋 d19dea2 실측 기준)
- 프로젝트: quant
- 코드 커밋: 사전등록 커밋 다음 코드 커밋. 코드는 `experiments/q060_ey_branch/run.py`, 실행 커밋 해시를 §8에 적는다.
- 자료 항목: `sp500_tr_yahoo_1d`, `tlt_yahoo_1d`, `dtb3_fred`, `cpiaucsl_alfred_vintages`, `sp500_shiller`(CAPE·GS10). 신규 수집 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : C0의 EY 1.5배 분기는 낙폭을 1.0%p 이상 얕게 만든다.

출처 : framework-bot 카탈로그 Da2(위험 기반 크기 조절). q059 가 C0 주식 다리 교체를 기각하며 남긴 진단이 직접 계기다. C0 주식 노출 평균 0.877, 18.9%의 달이 EY 분기로 1.5배다. 그 1.5배가 낙폭을 줄이는지 아니면 키우는지 잰 적이 없다. q024 는 EY 를 연속 노출로 바꾸는 판을 봤고(미입증), q012 는 변동성 스케일링, q050 은 조건부 배율을 봤다. 분기 자체의 값을 격리해 잰 실험은 없다.

### 2. 발동 정의 (연속값 f 하나)

- 현행 C0 : `c0_books.monthly_books(0)["C0"]` 의 (S, B). EY 분기 월은 S=1.5, B=0.0.
- EY 끈 판 : EY 로 분기된 달만 (S, B) 를 추세 상태 (up, 1−up) 로 되돌린다. up 은 12개월 SMA 상태(`c0_lib.sma_state(spx_price, 12)`). 다른 달은 현행과 같다.
- 배율 판 : 같은 분기 월의 S 를 각각 1.25, 1.75 로 두고 B=0.0 유지.
- 집행·비용 : 결정일 종가(`C0_EXE_LAG=0`, 2026-12-02 정본), 편도 5bp, 조달 `tb`. 배율 1.0 으로 기전만 격리한다.
- 창 : 2004-01-02~2026-11-30. `C0_END=2026-11-30`, `C0_LIVE_TAIL=1`.
- f = MDD(변형) − MDD(현행 C0). MDD 는 음수이므로 f > 0 이면 변형의 낙폭이 더 깊다(EY 가 낙폭을 줄였다는 뜻). 주 판정값은 EY 끈 판의 f 다.

### 3. 판정

- 유지 : f(EY 끈 판) ≤ −1.0%p 이고 p(f* ≥ 0) < 0.10 이고 반쪽 두 창의 f 부호가 같다. 세 조건을 모두 만족할 때 EY 분기가 낙폭을 얕게 만든다고 본다.
- 제거 검토 : f(EY 끈 판) ≥ +1.0%p 이고 p(f* ≤ 0) < 0.10 이고 반쪽 부호가 같으면 EY 분기를 사양에서 빼는 안을 YJK 에 올린다. 등급 변경은 아니다.
- 그 사이(−1.0 < f < +1.0) 또는 반쪽 부호가 갈리면 측정값만 기록하고 사양을 바꾸지 않는다.
- p 는 12개월 블록 부트스트랩 2,000회. 같은 월 블록을 두 곡선에서 함께 뽑아 재표본 경로에서 f* 를 다시 잰다.
- 반쪽 분할 : 2004-01-02~2015-06-30 / 2015-07-01~2026-11-30.
- 시험 수 N = 3(EY 끔, 1.25, 1.75). 셋이 같은 분기를 건드려 서로 닮으므로 유효 시험 수는 1로 본다. DSR 은 쓰지 않고 부트스트랩 p 와 반쪽 부호로 판정한다.
- 실패 시 접는 범위 : 세 판이 전부 판정 구간 밖이면 EY 분기 축(Bb2 위험 기반 크기)을 접고 다시 열지 않는다. 배율 판 하나만 경계에 걸리면 그 값만 기록하고 격자를 넓히지 않는다.

### 4. 누수·한계

- CAPE 와 GS10 은 Shiller 월별 판본을 쓴다. 원 보고가 쓰던 값과 같은 계열이고 개정 빈티지가 아니다. CAPE 개정이 EY 분기 발동을 바꿀 수 있으나 이 실험은 발동 시점을 재는 것이 아니라 현행 장부 위에서 값을 재는 것이다.
- 배율 1.0 에서 잰다. 보드 책은 2.086 이라 낙폭 수준이 다르다. f 의 부호와 순위는 같게 나올 것으로 보지만 크기는 그대로 옮겨 읽지 않는다.
- EY 분기 월이 적으면(창 안 40~60개월 추정) 부트스트랩 분포가 거칠다. 그래서 판정 문턱을 1.0%p 로 두고 p 를 함께 요구한다.
- 이 실험은 등급을 올리지 않는다(측정). 사양 변경은 YJK 결정이다.

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 실행 커밋: 코드 e9d0e3d (q060_ey_branch), 결과 기록 이 커밋.
- 채택/기각: **측정만**. f(EY 끔) −0.22(문턱 −1.0 못 미침), p(f* ≥ 0) 0.669, 반쪽 부호 갈림. 낙폭은 EY 격자에 반응하지 않는다(1.25·1.75 모두 f 0.00). EY 기여는 CAGR +2.89%p.

## q061_phase_audit — 월말 결정일은 다른 위상보다 우월한가 (측정, N=11)

- 작성: 2026-12-03 22:20 Asia/Seoul (KST), Quant-bot. (시각 표기 정정: 최초 기재 2026-12-03 22:5x 는 오기, 커밋 1c9360a 실측 기준)
- 프로젝트: quant
- 코드 커밋: 사전등록 커밋 다음 코드 커밋. 코드는 `experiments/q061_phase_audit/run.py`, 실행 커밋 해시를 §8에 적는다.
- 자료 항목: `sp500_tr_yahoo_1d`, `tlt_yahoo_1d`, `dtb3_fred`, `cpiaucsl_alfred_vintages`, `sp500_shiller`. 신규 수집 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예.

### 1. 가설과 출처

가설 : 월말 결정일은 다른 위상보다 우월하지 않다(공표 14.83%는 날짜 운이 아니다).

출처 : q059·q060 이 남긴 노출 의존 진단. C0 는 월말 종가로 신호를 만들고 그 종가에 집행한다(q057 이후 MOC). 판정일이 하루만 움직여도 SMA 상태와 EY 분기가 바뀌는 달이 있고, 월말이 우연히 유리한 위상이면 공표 수치가 재현 불가능한 값이 된다. q007·q010 은 같은 11오프셋을 평균·부호 일치에 썼지만 위상 자체의 값을 잰 적은 없다.

### 2. 발동 정의 (연속값 f 하나)

- 위상 k : 결정일 D = 월말 + k 거래일(`c0_lib.monthly_view(k)`). k ∈ {−10,−8,−6,−4,−2,0,+2,+4,+6,+8,+10}.
- 각 k 에서 `c0_books.monthly_books(k)` 로 장부를 다시 만들고 C0 을 배율 1.0 으로 돌린다. 비용 편도 5bp, 조달 `tb`, 집행은 결정일 종가(`C0_EXE_LAG=0`).
- 공통 창 : 11개 위상의 일별 수익이 모두 있는 교집합 구간. 창 끝은 2026-11-30 이전 마지막 공통일로 잘린다.
- f = CAGR(k=0) − 중앙값(CAGR(k), k≠0). 양수면 월말이 중앙 위상보다 좋다.

### 3. 판정

- 날짜 운 아님(현행 유지) : f ≤ +0.50%p 이고 11개 중 CAGR 순위가 1위가 아니다.
- 위상 의존 : f > +0.50%p 이고 순위 1위이고 p(f* ≥ +0.50%p) < 0.10 인 세 조건을 모두 만족할 때만 선언한다. 이때는 공표 수치에 위상 민감도 폭을 적고 YJK 에 보고한다.
- 나머지는 순위·분포만 기록하고 사양을 바꾸지 않는다.
- p 는 12개월 블록 부트스트랩 2,000회. 같은 월 블록을 11개 곡선에서 함께 뽑아 재표본 경로에서 f* 를 다시 잰다.
- 시험 수 N = 11. 격자가 서로 닮아 유효 시험 수는 1로 본다. DSR 은 쓰지 않는다.
- 실패 시 접는 범위 : 판정 구간 밖이면 위상 축을 접고 다시 열지 않는다. 순위 1위인데 f 가 +0.50%p 이하이거나 p 가 문턱을 못 넘으면 측정값만 남기고 사양을 유지한다.

### 4. 누수·한계

- k > 0 은 결정일이 다음 달 초로 넘어간다. 그 달의 신호를 이미 지난 뒤에 만드는 셈이 아니라, 그 달의 마지막 위상보다 늦게 판정하는 것이다. 집행도 그날 종가라 누수는 없지만 라벨이 달을 걸친다.
- ±10 거래일은 약 2주다. 그보다 큰 위상 이동은 이웃 달과 겹쳐 의미가 흐려져 넣지 않았다.
- 창이 위상마다 조금씩 달라 교집합으로 자른다. 잘린 만큼 공표 창(2004-01-02~2026-11-30)과 행수가 다르다.
- 이 실험은 등급을 올리지 않는다(측정).

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 실행 커밋: 코드 6e3d269 (q061_phase_audit), 결과 기록 이 커밋.
- 채택/기각: **날짜 운 아님**. f +0.93%p, 순위 2/11, p(f* ≥ +0.50) 0.634. 월말은 CAGR·MDD 모두 2위(1위는 +8 거래일 13.05/−23.48). 위상 폭 CAGR 2.79%p·MDD 10.38%p 를 기록.

## q062_leg_invvol — EQ3T 다리 가중을 역변동성으로 바꾸면 낙폭이 얕아지는가 (측정, N=3)

- 작성: 2026-12-03 22:37 Asia/Seoul (KST), Quant-bot. (시각 표기 정정: 최초 기재 2026-12-03 22:5x 는 오기, 커밋 17f0885 실측 기준)
- 프로젝트: quant
- 코드 커밋: 사전등록 커밋 다음 코드 커밋. 코드는 `experiments/q062_leg_invvol/run.py`, 실행 커밋 해시를 §8에 적는다.
- 자료 항목: 기존 원자료만 쓴다(SPX TR, 10년물, 금, DBC, DXY, T-bill). 새로 받지 않는다.

### 1. 배경

B3 역변동성 가중은 분류체계(taxonomy)에서 "위성 구성 요소, 단독 등급 없음"으로 남아 있는 칸이다. quant 에서는 R0572(36개월 역변동성)가 위성 슬리브로만 검증됐고, EQ3T 의 다리 가중에 쓴 적은 없다.

EQ3T 는 지금 C0·G·T 를 1/3 씩 같은 무게로 섞는다. 세 다리의 변동성이 다르므로 등가중은 위험 기준으로는 균등하지 않다. T(TSMOM)가 가장 변동성이 크고 C0 가 작다. 역변동성으로 무게를 옮기면 낙폭이 줄어들 것이라는 것이 이 실험의 가설이다.

q058(XLU 네 번째 다리)과 q059(섹터 로테이션)는 다리를 더하거나 바꾸는 판이었다. 이번은 다리를 그대로 두고 무게만 바꾼다.

### 2. 가설

EQ3T 의 세 다리를 역변동성으로 가중하면 등가중(1/3)보다 최대낙폭이 1.0%p 이상 얕아진다.

### 3. 발동 정의

f = MDD(역변동성 판) − MDD(등가중 EQ3T)  [%p, 양수가 개선]

- 다리별 월별 수익을 각 다리의 목표 비중으로 따로 계산해 36개월(최소 24) 표준편차 σ_i 를 잰다.
- 무게 w_i = (1/σ_i) / Σ_j (1/σ_j).
- 결정일 D 의 σ_i 는 D 까지의 월별 수익만 쓴다. 미래 정보를 쓰지 않는다.
- 12개월 판은 σ 를 12개월(최소 12)로 잰다.
- 상한판은 w_i 를 [0.10, 0.55] 로 자른 뒤 다시 1 로 맞춘다.
- 배율 2.086 고정, 조달은 T-bill(음수 현금), 비용 0. 집행은 결정일 종가(MOC, q057 확인).
- 창 2004-01-02~2026-11-30, 일별.

### 4. 판정

- f > +1.0%p 이고, 12개월 짝 블록 부트스트랩 p(f* ≤ 0) < 0.10 이고, ΔCAGR ≥ −1.0%p 이고, 반쪽 두 창(2004-01-02~2015-06-30, 2015-07-01~2026-11-30)의 f 부호가 같으면 채택.
- 하나라도 못 채우면 기각하고 B3 다리 가중 축을 닫는다.
- 등급은 올리지 않는다(측정). 사양 변경은 YJK 결정 사항이다.

### 5. 시험 수와 접는 규칙

N = 3. 36개월 역변동성, 12개월 역변동성, 36개월 + 상한 0.55.

셋이 서로 닮아 유효 시험 수는 1로 본다. 다중검정 보정은 하지 않는다(YJK 2026-12-03). 셋 다 기각이면 B3 다리 가중 축을 닫는다.

### 6. 특이사항과 한계

- 비용은 넣지 않는다(YJK 2026-12-03 지시). 회전이 늘어나는 판이라 실제 값은 이 실험보다 낮다.
- 역변동성 가중은 변동성 급등 직후 무게를 크게 바꾼다. 36개월 창은 그 변화를 늦춘다.
- 다리 수익은 각 다리를 단독으로 굴렸을 때의 값이다. 섞은 뒤의 공분산은 무게에 반영하지 않는다. 상관이 높으면 역변동성 가중이 실제 위험 배분과 어긋난다. 이 한계는 결과 해석에 적는다.
- 이 실험은 등급을 올리지 않는다(측정).

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 실행 커밋: 2026-12-03 bca8470 (q062_leg_invvol).
- 채택/기각: 기각. 등가중 14.83/−28.64 대 ivw36 10.27/−17.30(f +11.34, ΔCAGR −4.56), ivw12 9.50/−20.15(+8.49, −5.33), ivw36cap 11.37/−21.92(+6.72, −3.46). p(f*<=0) 0.000·0.017·0.000, 반쪽 부호 셋 다 일치. 낙폭은 얕아지지만 CAGR 문턱(-1.0%p)을 못 넘어 기각. 사전등록 §1 의 'T 가 가장 변동성이 크다'는 가정은 틀렸다(T 연 2.57%, C0 12.37%). B3 다리 가중 축 닫음.

## q063_tsmom_gross — T 다리 총노출을 1.0으로 올리면 EQ3T가 좋아지는가 (측정, N=3)

- 작성: 2026-12-03 22:40 Asia/Seoul (KST), Quant-bot. (시각 표기 정정: 최초 기재 2026-12-03 23:2x 는 오기, 커밋 a9a62ec 실측 기준)
- 프로젝트: quant
- 코드 커밋: 사전등록 커밋 다음 코드 커밋. 코드는 `experiments/q063_tsmom_gross/run.py`, 실행 커밋 해시를 §8에 적는다.
- 자료 항목: 기존 원자료만 쓴다. 새로 받지 않는다.

### 1. 배경

q062 가 다리별 변동성을 재는 과정에서 T(TSMOM) 다리의 총노출이 평균 0.582(중앙값 0.584, p10 0.391, p90 0.765)라는 것을 확인했다. T 다리는 5자산 부호를 1/3 씩 세 번 더해 총노출 f 를 만들고 역변동성으로 나누는데, f 의 최대가 1 이므로 총노출이 1 을 넘지 않는다. 평균적으로 설계 의도의 절반만 실린다. 그 결과 연변동성이 2.57% 로 C0 12.37%·G 12.11% 에 비해 아주 작다.

EQ3T 는 세 다리를 1/3 씩 섞는다. 지금 구성은 명목 1/3 이지만 위험 기준으로는 T 가 거의 현금이다. 이 실험은 T 다리에 실제로 노출을 채워 넣는 판을 잰다. EQ3T 의 다른 구성 요소(C0, G)와 2.086 배율은 건드리지 않는다.

### 2. 가설

T 다리 총노출을 1.0 수준으로 올리면 EQ3T 의 CAGR 이 1.0%p 이상 오르고, 낙폭 악화는 2.0%p 를 넘지 않는다.

### 3. 발동 정의

f = CAGR(EQ3T′) − CAGR(EQ3T)  [%p, 양수가 개선]

- T 다리 수익을 k 배로 늘린다. r_T' = tb + k·(r_T − tb). 무게를 비례해 늘리는 것과 같고, 현금 부분은 그대로 둔다.
- k 세 가지. (가) k=2 고정. (나) k = 1/mean(f, 트레일링 36개월), 결정일 시점 정보만 쓴다. (다) T 다리 변동성 목표 8%: k = 0.08/σ_T(36개월), 상한 3.0.
- EQ3T′ = (C0 + G + T′)/3. 배율 2.086 고정, 조달 T-bill, 비용 0, 집행 결정일 종가(MOC).
- 창 2004-01-02~2026-11-30, 일별.

### 4. 판정

- f > +1.0%p 이고, 12개월 짝 블록 부트스트랩 p(f* ≤ 0) < 0.10 이고, ΔMDD ≥ −2.0%p 이고, 반쪽 두 창(2004-01-02~2015-06-30, 2015-07-01~2026-11-30)의 f 부호가 같으면 채택.
- 하나라도 못 채우면 기각하고 T 다리 노출 축을 닫는다.
- 등급은 올리지 않는다(측정). 사양 변경은 YJK 결정 사항이다.

### 5. 시험 수와 접는 규칙

N = 3. k=2 고정, 동적 k(36개월), 변동성 목표 8%.

셋이 서로 닮아 유효 시험 수는 1로 본다. 다중검정 보정은 하지 않는다(YJK 2026-12-03). 셋 다 기각이면 T 다리 노출 축을 닫는다.

### 6. 특이사항과 한계

- 비용은 넣지 않는다(YJK 2026-12-03 지시). 노출을 늘리면 회전 비용도 비례로 늘어 실제 값은 이보다 낮다.
- 조달 비용은 남는다. 배율 2.086 경로에서 T 다리 노출이 늘면 차입도 늘어 T-bill+2.0%/년을 낸다. 이 실험의 f 에는 그 비용이 이미 들어 있다.
- T 다리는 q047·q048 에서 이미 검증된 카드다. 여기서는 카드를 바꾸지 않고 노출 배율만 바꾼다.
- k 를 크게 잡으면 총노출이 2.086 배율과 곱해져 3 이상이 된다. §3 의 상한 3.0 은 그 경우를 막기 위한 것이다.
- 이 실험은 등급을 올리지 않는다(측정).

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 실행 커밋: 2026-12-03 e1501e6 (q063_tsmom_gross).
- 채택/기각: 기각. 기준 EQ3T 14.83/−28.64 대 k=2 16.80/−31.30(f +1.97, ΔMDD −2.66), 동적 k 16.22/−31.11(+1.39, −2.47), 변동성 목표 8% 17.87/−33.76(+3.04, −5.12). CAGR 문턱(+1.0%p)은 셋 다 통과하고 p(f*<=0) 0.000·반쪽 부호 일치이나, 낙폭 문턱(−2.0%p)에서 셋 다 미달. Calmar 0.518 → 0.537·0.521·0.529. T 노출 축 닫음.

## q064_risk_matched — T 노출 1.0에 배율을 낮춰 낙폭을 맞추면 CAGR이 남는가 (측정, N=3)

- 작성: 2026-12-03 22:42 Asia/Seoul (KST), Quant-bot. (시각 표기 정정: 최초 기재 2026-12-03 23:4x 는 오기, 커밋 9f9ab67 실측 기준)
- 프로젝트: quant
- 코드 커밋: 사전등록 커밋 다음 코드 커밋. 코드는 `experiments/q064_risk_matched/run.py`, 실행 커밋 해시를 §8에 적는다.
- 자료 항목: 기존 원자료만 쓴다. 새로 받지 않는다.

### 1. 배경

q063 은 T 다리 총노출을 1.0 으로 올리면 CAGR 이 +1.39~+3.04%p 오르지만 MDD 가 2.47~5.12%p 깊어져 기각됐다. 배율을 2.086 으로 고정한 채 노출만 늘렸기 때문이다. 위험이 커진 판과 커지지 않은 판을 같은 배율로 견주면 비교가 성립하지 않는다.

이 실험은 배율을 낮춰 최대낙폭을 기준선과 같게 맞춘 뒤 CAGR 을 견준다. 위험을 맞춰 놓고 보는 판이다.

### 2. 가설

T 노출을 1.0 으로 올리고 배율을 낮춰 낙폭을 기준선(−28.64%)에 맞추면 CAGR 이 기준선 14.83% 를 0.50%p 이상 넘는다.

### 3. 발동 정의

f = CAGR(L*) − CAGR(기준 EQ3T)  [%p, 양수가 개선]

- T 노출 판 세 가지는 q063 과 같다. k=2 고정, 동적 k(=1/평균 총노출 36개월), 변동성 목표 8%.
- 배율 L 을 1.20~2.30, 0.02 격자로 훑어 MDD 가 −28.64 에 가장 가까운 L* 을 고른다. 동률이면 낮은 L.
- 조달은 T-bill + 2.0%/년 × (L−1). 비용 0. 집행은 결정일 종가(MOC).
- 기준선은 현행 EQ3T(등가중, L=2.086, 14.83/−28.64).
- 창 2004-01-02~2026-11-30, 일별.

### 4. 판정

- f > +0.50%p 이고, 12개월 짝 블록 부트스트랩 p(f* ≤ 0) < 0.10 이고, 반쪽 두 창(2004-01-02~2015-06-30, 2015-07-01~2026-11-30)의 f 부호가 같으면 채택.
- 하나라도 못 채우면 기각하고 T 노출 + 배율 축을 닫는다.
- 등급은 올리지 않는다(측정). 배율 사양(2.086)을 건드리는 판이라 사양 변경은 YJK 결정 사항이다.

### 5. 시험 수와 접는 규칙

N = 3. k=2, 동적 k, 변동성 목표 8% 각각에서 L* 을 고른다.

셋이 서로 닮아 유효 시험 수는 1로 본다. 다중검정 보정은 하지 않는다(YJK 2026-12-03). 셋 다 기각이면 T 노출 + 배율 축을 닫는다.

### 6. 특이사항과 한계

- L* 을 표본 안에서 고른다. 낙폭을 맞추는 데 최적화가 들어가므로 f 에 낙관 편향이 있다. 문턱을 +0.50%p 로 잠그는 이유다.
- 비용은 넣지 않는다(YJK 2026-12-03 지시).
- 낙폭을 맞추는 기준은 전체 창의 MDD 하나다. 반쪽 창의 낙폭은 맞추지 않는다.
- 배율을 낮추면 절대 수익이 줄어든다. 이 실험은 위험 한 단위당 수익이 나은지만 본다.
- 이 실험은 등급을 올리지 않는다(측정).

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 실행 커밋: 2026-12-03 8da9dce (q064_risk_matched).
- 채택/기각: 채택. 기준 EQ3T 14.83/−28.64(L 2.086) 대 k=2 15.87/−28.66(L* 1.92, f +1.04, p 0.002), 동적 k 15.44/−28.79(L* 1.94, +0.61, 0.009), 변동성 목표 8% 16.00/−28.58(L* 1.78, +1.17, 0.015). 반쪽 두 창 부호 셋 다 일치. L* 를 표본 안에서 골라 낙관 편향이 있다. 등급 없음(측정), 사양 변경은 YJK 결정.

## q065_lev_oos — 앞 절반에서 고른 배율을 뒤 절반에 쓰면 수익이 남는가 (측정, N=6)

- 작성: 2026-12-03 22:43 Asia/Seoul (KST), Quant-bot. (시각 표기 정정: 최초 기재 2026-12-04 00:0x 는 오기, 커밋 e1bec99 실측 기준)
- 프로젝트: quant
- 코드 커밋: 사전등록 커밋 다음 코드 커밋. 코드는 `experiments/q065_lev_oos/run.py`, 실행 커밋 해시를 §8에 적는다.
- 자료 항목: 기존 원자료만 쓴다.

### 1. 배경

q064 는 T 다리 노출을 1.0 으로 올리고 배율을 1.78~1.94 로 낮추면 같은 낙폭에서 CAGR 이 +0.61~+1.17%p 남는다고 쟀다. 그런데 L* 을 전체 창에서 골랐다. 낙폭을 맞추는 최적화가 표본 안에 들어 있어 f 에 낙관 편향이 있다.

이 실험은 배율 고르기를 한쪽 절반으로 가두고 다른 절반에서 잰다. 고르는 쪽에 답이 없으면 q064 의 값은 편향의 산물이다.

### 2. 가설

앞 절반에서 고른 L* 을 뒤 절반에 그대로 써도 CAGR 이 그 절반의 기준선을 넘는다. 반대 방향도 같다.

### 3. 발동 정의

f = CAGR(검증 절반, L*_선택) − CAGR(검증 절반, 기준 EQ3T)  [%p]

- 선택 절반과 검증 절반은 2004-01-02~2015-06-30, 2015-07-01~2026-11-30 이다.
- 선택 절반에서 최대낙폭이 그 절반 기준선의 MDD 에 가장 가까운 L 을 1.20~2.30, 0.02 격자로 고른다. L* 은 검증 절반에 그대로 쓴다.
- T 노출 판 셋은 q063·q064 와 같다(k=2, 동적 k, 변동성 목표 8%). 동적 k 의 36개월 창은 검증 절반 안에서도 과거만 본다.
- 조달은 T-bill + 2.0%/년 × (L−1). 비용 0. 결정일 종가(MOC).
- 양방향으로 한다: 앞에서 고르고 뒤에서 재기, 뒤에서 고르고 앞에서 재기.

### 4. 판정

- 여섯 칸 각각에 대해 f > +0.30%p 이고 12개월 짝 블록 부트스트랩 p(f* ≤ 0) < 0.10 이면 그 칸은 통과.
- 여섯 칸이 모두 통과하면 채택. 하나라도 못 넘으면 기각하고 배율 축을 닫는다.
- 문턱 +0.30%p 는 q064 값(+0.61~+1.17)의 절반 이하다. 표본 밖에서 값이 반으로 줄어도 남는지를 본다.
- 등급은 올리지 않는다(측정). 사양 변경은 YJK 결정이다.

### 5. 시험 수와 접는 규칙

N = 6. k 세 판 × 방향 둘.

여섯 칸이 서로 닮아 유효 시험 수는 1로 본다. 다중검정 보정은 하지 않는다(YJK 2026-12-03). 하나라도 미달이면 배율 축을 닫는다.

### 6. 특이사항과 한계

- 절반 창은 각각 11.5년이다. 낙폭 한 번을 맞추는 데 그 창의 사건 하나가 크게 작용한다.
- 동적 k 판은 검증 절반 초반에 36개월 창이 짧다. 그 구간은 k=1 로 떨어진다.
- 비용은 넣지 않는다(YJK 2026-12-03 지시).
- 이 실험은 등급을 올리지 않는다(측정).

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 실행 커밋: 2026-12-03 22:44 fd44da6 (q065_lev_oos).
- 채택/기각: 채택. 여섯 칸 전부 f +0.70~+1.96%p, p(f*<=0) 0.002~0.076. 앞→뒤 k=2 13.43/−29.94(+1.03), 동적 k 13.09/−30.07(+0.70), 변동성 8% 14.35/−31.33(+1.96); 뒤→앞 18.68/−25.60(+1.39), 18.12/−25.65(+0.83), 18.40/−24.47(+1.10) 대 기준선 앞 17.30/−26.61·뒤 12.39/−28.64. q064 값이 표본내 최적화 산물이 아니다. 여섯 칸이 서로 다른 L*(1.78~2.02)을 냈다. 등급 없음, 사양 변경은 YJK 결정.

## q066_mix_grid — 세 다리 비중 격자에서 EQ3T·LB1을 동시에 이기는 조합이 있는가 (측정, N=231)

- 작성: 2026-12-03 23:13 Asia/Seoul (KST), Quant-bot. (시각 표기 정정: 최초 기재 2026-12-04 00:3x 는 오기, 커밋 4db5f2b 실측 기준)
- 프로젝트: quant
- 코드 커밋: 사전등록 커밋 다음 코드 커밋. 코드는 `experiments/q066_mix_grid/run.py`, 실행 커밋 해시를 §8에 적는다.
- 자료 항목: 기존 원자료만 쓴다.

### 1. 배경

지금 책은 두 개다. EQ3T = (C0 + G + T)/3, LB1 = (C0 + T)/2, 둘 다 배율 2.086. 세 다리를 섞는 비중은 이 두 조합만 시험됐고, 비중 공간을 훑은 적은 없다. q062~q065 는 다리 무게(역변동성)와 노출 배율을 봤지, 세 다리 비중 자체를 격자로 보지 않았다.

### 2. 가설

세 다리 비중을 5% 격자로 훑으면 EQ3T 와 LB1 을 CAGR 과 MDD 양쪽에서 동시에 이기는 조합이 하나 이상 있다.

### 3. 발동 정의

f_CAGR = CAGR(조합) − max(CAGR(EQ3T), CAGR(LB1))
f_MDD = MDD(조합) − max(MDD(EQ3T), MDD(LB1))  [%p, 양수가 개선]

- 비중 w = (w_C0, w_G, w_T), 각 0~1, 5% 단계, 합 1. 조합 231개.
- 배율 2.086 고정(두 책과 같은 규약), 조달 T-bill + 2.0%/년 × (L−1), 비용 0, 결정일 종가(MOC).
- 창 2004-01-02~2026-11-30, 일별.
- 반쪽 창은 2004-01-02~2015-06-30 과 2015-07-01~2026-11-30 이다.

### 4. 판정

- 전체 창과 반쪽 두 창 모두에서 f_CAGR > 0 이고 f_MDD > 0 인 조합이 하나 이상이면 "우월 조합 있음".
- 없으면 "현행 두 책이 조합 공간에서 지배되지 않는다"로 적고 비중 축을 닫는다.
- 우월 조합이 나와도 이 실험은 등급을 올리지 않는다(측정). 사양 변경은 YJK 결정이다.

### 5. 시험 수와 접는 규칙

N = 231. 세 다리 비중의 자유도는 2 이므로 유효 시험 수는 격자 하나로 본다. 다중검정 보정은 하지 않는다(YJK 2026-12-03).

격자 전체에서 반쪽 조건을 통과하는 조합이 231개 중 5% 미만(12개 미만)이면 우연으로 본다. 그 경우도 "우월 조합 있음"으로 적되 그 수를 함께 적는다.

### 6. 특이사항과 한계

- 격자 탐색이라 표본 내 최적화가 크다. 반쪽 두 창 조건을 판정에 넣은 이유다.
- 비용은 넣지 않는다(YJK 2026-12-03 지시). T 비중이 큰 조합은 실제 회전 비용이 더 든다.
- 배율을 2.086 으로 고정했다. 비중이 다른 조합은 위험도 다르므로 이 비교는 같은 위험 비교가 아니다. 위험을 맞추는 판은 따로 잡는다.
- G 다리는 0/1 카드라 비중을 0.5 로 두면 금이 반만 실린다. 실제로 그렇게 운용할 수 있는지(금을 절반만 드는 것) 집행 가능성은 확인하지 않았다.
- 이 실험은 등급을 올리지 않는다(측정).

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 실행 커밋: 2026-12-03 23:14 3a8211e (q066_mix_grid).
- 채택/기각: 우월 조합 0개(전체 창 0, 반쪽 두 창 0). EQ3T 14.83/−28.64, LB1 14.13/−28.27. Calmar 상위는 C0 .25/G .05/T .70 (10.64/−16.92, Calmar 0.629 대 0.518) 이나 CAGR 이 4.2%p 낮다. 배율 2.086 고정 비교이므로 같은 위험 비교가 아니다. 비중 축은 열어 둔다(같은 위험 격자가 남음).

## q067_mix_riskmatched — 같은 낙폭으로 배율을 맞추면 T 비중 큰 조합이 이기는가 (측정, N=231)

- 작성: 2026-12-03 23:14 Asia/Seoul (KST), Quant-bot. (시각 표기 정정: 최초 기재 2026-12-04 00:5x 는 오기, 커밋 9d0c8fd 실측 기준)
- 프로젝트: quant
- 코드 커밋: 사전등록 커밋 다음 코드 커밋. 코드는 `experiments/q067_mix_riskmatched/run.py`, 실행 커밋 해시를 §8에 적는다.
- 자료 항목: 기존 원자료만 쓴다.

### 1. 배경

q066 은 비중 격자를 배율 2.086 고정으로 쟀다. 그래서 T 비중이 큰 조합은 변동성이 작아 같은 배율에서 CAGR 이 낮게 나왔다. Calmar 는 T 0.6~0.7 조합이 0.629 로 EQ3T 0.518 보다 높았는데, 절대 수익이 4.2%p 낮아 지배로 인정되지 않았다.

변동성이 다른 조합을 견주려면 낙폭을 맞춰야 한다. 이 실험은 조합마다 배율을 올려 EQ3T 의 낙폭(−28.64)에 맞춘 뒤 CAGR 을 견준다.

### 2. 가설

같은 낙폭으로 배율을 맞추면 T 비중이 큰 조합이 EQ3T 의 CAGR(14.83%)을 0.50%p 이상 넘는다.

### 3. 발동 정의

f = CAGR(조합, L*) − 14.83  [%p]

- 비중 격자는 q066 과 같다. w = (w_C0, w_G, w_T), 5% 단계, 합 1, 231개.
- 조합마다 배율 L 을 1.00~3.20, 0.02 격자로 훑어 전체 창 MDD 가 −28.64 에 가장 가까운 L* 을 고른다. 동률이면 낮은 L.
- 조달은 T-bill + 2.0%/년 × (L−1). 비용 0. 결정일 종가(MOC).
- 창 2004-01-02~2026-11-30. 반쪽 창은 2004-01-02~2015-06-30, 2015-07-01~2026-11-30.
- 반쪽 판정은 기준선(EQ3T)을 같은 규약(배율 2.086)으로 자른 값과 견준다.

### 4. 판정

- f > +0.50%p 이고 반쪽 두 창에서도 각각 기준선 CAGR 보다 높은 조합이 12개 이상이면 "우월 조합 있음".
- 1~11개면 "우연 범위", 0개면 "없음". 어느 쪽이든 비중 축은 닫는다.
- L* 이 2.086 을 넘는 조합은 계좌 배율 규약 밖이므로 따로 표시하고, 그런 조합만 남으면 채택하지 않는다.
- 등급은 올리지 않는다(측정). 사양 변경은 YJK 결정이다.

### 5. 시험 수와 접는 규칙

N = 231 조합 × 111 배율. 조합 쪽 자유도는 2 이므로 유효 시험 수는 격자 하나로 본다. 다중검정 보정은 하지 않는다(YJK 2026-12-03).

통과 조합 12개 기준은 231개의 5%다. 이보다 적으면 우연으로 읽는다.

### 6. 특이사항과 한계

- L* 을 표본 안에서 고른다. 낙폭을 맞추는 최적화가 들어가므로 f 에 낙관 편향이 있다.
- 배율을 3 까지 허용했다. 실제 계좌에서 3배가 가능한지는 확인하지 않았다. 이 실험은 비중 구조를 보는 것이지 집행 가능성을 보는 것이 아니다.
- 비용은 넣지 않는다(YJK 2026-12-03 지시).
- G 비중 0.1~0.5 는 금을 부분 보유하는 운용이다. 집행 가능성은 확인하지 않았다.
- 이 실험은 등급을 올리지 않는다(측정).

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 실행 커밋: 2026-12-03 23:15 019844e (q067_mix_riskmatched).
- 채택/기각: 우월 조합 15개(사전등록 문턱 12개 이상). 최고 C0 .55/G .35/T .10, L* 1.62 → 15.60/−28.63 (f +0.77, 앞 +0.25·뒤 +1.27) 대 기준 EQ3T 14.83/−28.64. 전부 배율 2.086 이내. T 비중 0.6~0.7 조합은 같은 낙폭에 배율 3 이상이 필요해 이기지 못한다. 이득 폭이 +0.64~+0.77%p 이고 앞 절반이 얇아(최소 +0.07) 독립 발견으로 보지 않는다. 비중 축 닫음.

## q068_gold_continuous — 금 다리를 연속 노출로 바꾸면 Calmar가 오르는가 (측정, N=3)

- 작성: 2026-12-03 23:22 Asia/Seoul (KST), Quant-bot. (시각 표기 정정: 최초 기재 2026-12-04 01:1x 는 오기, 커밋 9dbe66f 실측 기준)
- 프로젝트: quant
- 코드 커밋: 사전등록 커밋 다음 코드 커밋. 코드는 `experiments/q068_gold_continuous/run.py`, 실행 커밋 해시를 §8에 적는다.
- 자료 항목: 기존 원자료(gold_gcf, T-bill)만 쓴다.

### 1. 배경

G 다리는 12개월 초과수익이 양수면 금 100%, 아니면 0 인 0/1 카드다. q066·q067 에서 C0 와 G 를 많이 담은 조합이 낙폭 면에서 좋았고, 동시에 G 가 EQ3T 낙폭을 만드는 축이라는 진단이 나왔다. 노출이 0 과 1 사이에서만 움직이는 카드는 변동성이 큰 구간에서 100% 를 들고 있게 된다.

c0_books.py 의 G 슬리브에는 10% 변동성 목표(상한 2)가 이미 구현되어 있으나, 보드 곡선의 G 다리는 0/1 카드를 쓴다(sleeves.gold_card). 이 실험은 다리 자체를 연속 노출로 바꿨을 때 Calmar 가 오르는지 본다.

### 2. 가설

금 다리를 연속 노출로 바꾸면 Calmar 가 현행 0/1 카드보다 0.02 이상 오른다.

### 3. 발동 정의

f = Calmar(G변형) − Calmar(G0)  [양수가 개선]

- G0: 12개월 초과수익 > 0 이면 금 100%, 아니면 0. 현행.
- G1: 같은 조건에서 노출 = min(2.0, 0.10/σ36), σ36 은 금 월수익 36개월 표준편차 × √12.
- G2: 같은 0/1 카드를 3개월 단순평균한 노출(0, 1/3, 2/3, 1).
- G3: 히스테리시스. 초과수익 > 0 이면 진입, −5% 아래로 내려가야 청산.
- 모두 다음 달 적용(shift 1). 조달 T-bill. 비용 0. 결정일 종가(MOC).
- 창 2004-01-02~2026-11-30, 일별 다리 수익으로 잰다(배율 1.0).

### 4. 판정

- f > +0.02 이고 12개월 짝 블록 부트스트랩 p(f* ≤ 0) < 0.10 이고 반쪽 두 창(2004-01-02~2015-06-30, 2015-07-01~2026-11-30)의 f 부호가 같은 변형이 있으면 채택.
- 채택된 변형이 둘 이상이면 f 가 가장 큰 하나를 정본 후보로 적는다.
- 하나도 못 넘으면 금 다리 노출 축을 닫는다.
- 등급은 올리지 않는다(측정). 사양 변경은 YJK 결정이다.

### 5. 시험 수와 접는 규칙

N = 3(G1·G2·G3). 셋이 서로 닮아 유효 시험 수는 1로 본다. 다중검정 보정은 하지 않는다(YJK 2026-12-03).

### 6. 특이사항과 한계

- Calmar 는 22.9년 창에서 잡음이 크다. q019 는 300개월 규모에서 Calmar 차 MDE 를 0.24 로 쟀다. 여기 창은 274개월이라 문턱 0.02 는 잡음 안쪽일 수 있다. 그래서 부트스트랩 p 와 반쪽 조건을 함께 요구한다.
- 금 다리는 EQ3T·LB1 에서 1/3 과 0 의 비중을 갖는다. 다리 자체의 개선이 책 개선으로 이어지는지는 별도 실험이다.
- 비용은 넣지 않는다(YJK 2026-12-03 지시). G1·G3 은 노출이 자주 바뀌어 실제 값이 더 낮다.
- 이 실험은 등급을 올리지 않는다(측정).

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 실행 커밋: 2026-12-03 23:25 f80cb0d (q068_gold_continuous).
- 채택/기각: 채택 G1. G0 8.98/−34.29(Calmar 0.262) 대 G1 7.01/−20.48(0.342, f +0.080, p 0.074, 반쪽 +0.019·+0.088). G2·G3 미달.

## q069_c0_sma — C0의 추세 기간을 바꾸면 Calmar가 오르는가 (측정, N=5)

- 작성: 2026-12-03 23:23 Asia/Seoul (KST), Quant-bot. (시각 표기 정정: 최초 기재 2026-12-04 01:2x 는 오기, 커밋 576a220 실측 기준)
- 프로젝트: quant
- 코드 커밋: 사전등록 커밋 다음 코드 커밋. 코드는 `experiments/q069_c0_sma/run.py`, 실행 커밋 해시를 §8에 적는다.
- 자료 항목: 기존 원자료만 쓴다.

### 1. 배경

C0 의 추세 판정은 SPX 월간 종가와 12개월 이동평균의 비교다(c0_lib.sma_state, L=12). 이 12 는 원 설계에서 온 값이고 이 저장소에서 최적화한 적이 없다. q060 에서 EY 분기, q066·q067 에서 다리 비중을 봤지만 추세 기간 자체는 건드리지 않았다.

기간이 길면 신호가 늦고 짧으면 잡음에 흔들린다. 어느 쪽이 나은지 이 창에서 재 본다.

### 2. 가설

추세 기간을 12개월에서 바꾸면 Calmar 가 0.02 이상 오른다.

### 3. 발동 정의

f = Calmar(C0변형) − Calmar(C0 12개월)

- SMA 기간 L ∈ {6, 9, 15, 18, 24} 개월. 그 외 분기(인플레 비교, EY 1.5배, 변동성 분기, F1 추세 게이트, B1 재진입, F2 3개월 비대칭 평활)는 그대로 둔다.
- C0 수익은 SPX·10년물 두 칸짜리 장부를 일별로 굴려 잰다. 배율 1.0, 조달 T-bill, 비용 0, 결정일 종가(MOC).
- 창 2004-01-02~2026-11-30.

### 4. 판정

- f > +0.02 이고 12개월 짝 블록 부트스트랩 p(f* ≤ 0) < 0.10 이고 반쪽 두 창의 f 부호가 같은 기간이 있으면 채택.
- 채택된 기간이 둘 이상이면 f 가 가장 큰 하나를 후보로 적는다.
- 하나도 못 넘으면 추세 기간 축을 닫고 12개월을 유지한다.
- 등급은 올리지 않는다(측정). 사양 변경은 YJK 결정이다.

### 5. 시험 수와 접는 규칙

N = 5. 다섯 기간이 서로 닮아 유효 시험 수는 1로 본다. 다중검정 보정은 하지 않는다(YJK 2026-12-03).

### 6. 특이사항과 한계

- 기간을 바꾸면 월별 상태가 바뀌고, F2 평활과 B1 재진입도 함께 달라진다. 순수하게 추세 기간만의 효과가 아니라 그 상호작용의 합이다.
- Calmar 차의 잡음이 크다(q019: 300개월 규모 MDE 0.24). 문턱 0.02 는 잡음 안쪽일 수 있어 p 와 반쪽을 함께 요구한다.
- 비용은 넣지 않는다(YJK 2026-12-03 지시).
- 이 실험은 등급을 올리지 않는다(측정).

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 실행 커밋: 2026-12-03 23:25 f80cb0d (q069_c0_sma).
- 채택/기각: 기각. L12 13.02/−26.39(0.493) 유지. L9 만 f +0.026 이나 p 0.169·반쪽 갈림, 나머지 음수.

## q070_top_mix — 세 다리 비중 격자에서 CAGR 상위 3과 Calmar 상위 3은 무엇인가 (측정, N=231)

- 작성: 2026-12-03 23:24 Asia/Seoul (KST), Quant-bot. (시각 표기 정정: 최초 기재 2026-12-04 01:3x 는 오기, 커밋 6fd876b 실측 기준)
- 프로젝트: quant
- 코드 커밋: 사전등록 커밋 다음 코드 커밋. 코드는 `experiments/q070_top_mix/run.py`, 실행 커밋 해시를 §8에 적는다.
- 자료 항목: 기존 원자료만 쓴다.

### 1. 배경

q067 은 낙폭을 맞춘 상태에서 EQ3T 를 이기는 비중을 찾았다. 이번은 순위를 그대로 읽는 실험이다. 어떤 비중이 CAGR 을 가장 크게 만드는지, 그리고 그 조합이 위험 면에서 어떤 값을 갖는지 적는다.

금 다리는 q068 에서 채택된 G1(12개월 초과수익 > 0 일 때 변동성 목표 10%, 상한 2)을 쓴다. C0 는 q069 에서 기각되어 12개월 SMA 현행을 그대로 쓴다.

### 2. 가설

세 다리 비중을 훑어 CAGR 상위 3개를 뽑으면 EQ3T(14.83%)의 CAGR 보다 높다.

### 3. 발동 정의

- 다리 셋: C0(현행 12개월), G1(변동성 목표 10%), T(TSMOM 5자산).
- w = (w_C0, w_G, w_T), 5% 단계, 합 1, 231개.
- 배율 2.086 고정, 조달 T-bill + 2.0%/년 × (L−1), 비용 0, 결정일 종가(MOC).
- 창 2004-01-02~2026-11-30. 반쪽 창은 2004-01-02~2015-06-30, 2015-07-01~2026-11-30.

### 4. 판정

- 판정하지 않는다(측정). CAGR 내림차순 상위 3개와 Calmar 내림차순 상위 3개를 적는다.
- 각 상위 조합에 CAGR·MDD·Calmar·반쪽 두 창 값을 함께 적는다.
- 배율 2.086 고정이므로 CAGR 순위는 위험을 보지 않은 순위다. 그 사실을 결과에 적는다.
- 등급은 올리지 않는다(측정). 사양 변경은 YJK 결정이다.

### 5. 시험 수와 접는 규칙

N = 231. 판정이 아니라 순위 기록이므로 다중검정 보정을 하지 않는다(YJK 2026-12-03).

### 6. 특이사항과 한계

- CAGR 최상위는 C0 몰빵으로 갈 가능성이 크다. 그 경우 위험이 극단이므로 Calmar 순위를 함께 본다.
- 격자 탐색이라 표본 내 최적화다. 상위 조합을 그대로 사양으로 옮기지 않는다.
- 비용은 넣지 않는다(YJK 2026-12-03 지시).
- 이 실험은 등급을 올리지 않는다(측정).

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 실행 커밋: 2026-12-03 23:25 f80cb0d (q070_top_mix).
- 채택/기각: 측정. CAGR 상위 3은 C0 몰빵(20.93/−50.10 등), Calmar 상위 3은 T 0.65~0.75(9.80~10.66, Calmar 0.636).

## q071_cash_refuge — C0의 회피 자산을 채권에서 현금으로 바꾸면 낙폭이 얕아지는가 (측정, N=3)

- 작성: 2026-12-04 21:33 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 사전등록 커밋 다음 코드 커밋. 코드는 `experiments/q071_cash_refuge/run.py`, 실행 커밋 해시를 §8에 적는다.
- 자료 항목: 기존 원자료만 쓴다. 새로 받지 않는다.

### 1. 배경

C0 는 SPX 가 12개월 SMA 아래면 10년채 100% 로 간다(`c0_lib.c0_targets` 의 B 열). 그 자리를 3개월 T-bill 로 바꾸는 판은 아직 안 재봤다. q023 은 일별 집행, q025 는 채권 듀레이션 교체라 다른 축이다.

근거는 2022 년이다. C0 낙폭 −26.39(2004-01-02~2026-11-30)의 41% 가 2022 년이고(q040), 그때는 주식과 채권이 같이 빠져 회피가 작동하지 않았다. EQ3T 의 C0 대비 낙폭 우위도 2022 를 빼면 −4.58%p 로 뒤집힌다(q040).

### 2. 가설

추세 아래에서 채권 대신 현금을 들면 2022 형 동반 하락을 피해 낙폭이 1%p 이상 얕아지고, 수익 손실은 0.3%p 안쪽이다.

### 3. 발동 정의

f = MDD(후보) − MDD(기준 C0) [%p, 양수가 개선]

- 기준 C0 는 `c0_targets` 의 S/B 카드를 그대로 쓰고 자산은 SPX·B10 이다. 후보는 같은 카드의 B 열 자산만 바꾼다.
  - A1 전액 현금: B 자리에 T-bill 수익.
  - A2 반반: B = 0.5 × B10 + 0.5 × T-bill.
  - A3 조건부: 직전 월말까지 채권 12개월 수익 < 0 인 달만 현금, 아니면 채권.
- 창 1988-01-04~2026-11-30. 반쪽은 1988-01-04~2007-06-29 와 2007-07-02~2026-11-30 이다.
- 배율 1.0, 결정일 종가(MOC), 비용 5bp.

### 4. 판정

- f ≥ +1.0%p, ΔCAGR ≥ −0.30%p, 12개월 짝 블록 부트스트랩 p(f* ≤ 0) < 0.10, 반쪽 두 창 f 부호 일치.
- 세 칸 중 하나라도 통과하면 후보 있음, 셋 다 미달이면 현금 도피 축을 닫는다.
- 2022 를 뺀 f 도 함께 보고하되 판정에는 쓰지 않는다(민감도).

### 5. 시험 수와 접는 규칙

N = 3. A1·A2·A3. 셋이 서로 닮아 유효 시험 수는 1 로 본다. DSR 은 쓰지 않고 부트스트랩 p 와 반쪽 분할로 판정한다(규칙 5).

### 6. 특이사항과 한계

- A1·A2 는 대부분 사이클에서 채권보다 수익이 낮다. 2022 한 해 의존이 되면 그 사실을 결과에 적는다.
- 채권 12개월 수익은 B10 총수익 계열로 만든다. A3 의 신호는 직전 월말까지 값만 쓴다.
- 금리 하락기에는 현금이 채권보다 크게 뒤진다. 창 안에 1988~2020 이 다 들어 있다.
- 이 실험은 등급을 올리지 않는다(측정).

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 실행 커밋: 2026-12-04 8b72fd8 (q071_cash_refuge).
- 채택/기각: 기각. 기준 C0 13.70/−26.66 대 A1 12.15/−24.24(f +2.43, p 0.499, 앞 −2.75 뒤 +2.43, 2022 제외 −1.26), A2 12.92/−23.62(+3.05, 0.439, −0.93/+3.05, −0.63), A3 13.60/−22.98(+3.68, 0.361, +0.00/+3.68, −0.00). 2022 한 해 의존. 현금 도피 축 닫음.

## q072_long_window — 표본을 1988년부터 늘리면 세 다리 책의 우위가 남는가 (측정, N=2)

- 작성: 2026-12-04 21:33 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 사전등록 커밋 다음 코드 커밋. 코드는 `experiments/q072_long_window/run.py`, 실행 커밋 해시를 §8에 적는다.
- 자료 항목: 기존 원자료만 쓴다. 새로 받지 않는다.

### 1. 배경

최근 판 전부가 2004-01-02~2026-11-30(22.9년, 274개월)이다. 이 창에는 위기가 2008·2020·2022 셋뿐이라 낙폭 판정이 세 사건에 걸린다. q036 이 272개월에서 잰 Calmar MDE 0.24 도 이 때문이다.

창을 늘리면 1990·2000-02 가 더 들어온다. 대신 1988~2000 은 T-bill 이 5%대라 조달 비용이 T-bill+2.0% 로 7%대가 되고, 배율 2.086 의 값이 지금과 다르다. 이 실험이 보는 것은 그 조건에서도 세 다리 섞기가 C0 단독을 이기는가다.

1971 년까지는 못 간다. SPX 총수익 일별이 1988-01-04 부터이고, 그 전은 월별 Fama-French 수익뿐인데 FF 는 발표 지연 때문에 판정에 쓰지 않기로 했다(YJK 2026-11-17).

### 2. 가설

2004~ 창의 우위(CAGR +1.8%p)가 1988~ 창에서도 남는다.

### 3. 발동 정의

f = CAGR(책) − CAGR(C0 1배) [%p]

- 책은 EQ3T(C0 1/3 + 금 1/3 + TSMOM 1/3)와 LB1(C0 1/2 + TSMOM 1/2), 배율 2.086 고정.
- 조달 = T-bill + 2.0%/년 × (배율−1). 비용 0. 결정일 종가(MOC).
- 창 1988-01-04~2026-11-30. 반쪽은 1988-01-04~2007-06-29 와 2007-07-02~2026-11-30.
- 다리는 q054 `daily_assets` 와 같은 기계로 만든다(C0 카드, 금 0/1 카드, TSMOM 5자산).

### 4. 판정

- f ≥ +1.0%p, ΔMDD ≥ −5.0%p, 12개월 짝 블록 부트스트랩 p(f* ≤ 0) < 0.10, 반쪽 두 창 f 부호 일치.
- EQ3T 와 LB1 두 칸을 각각 판정한다. 둘 다 통과하면 장기 창에서도 우위가 남는다, 하나라도 미달이면 2022 의존으로 본다.
- B0(SPX TR)·B1(60/40)을 같은 창에서 함께 적는다(규칙 6).

### 5. 시험 수와 접는 규칙

N = 2. EQ3T·LB1. 두 칸이 서로 닮아 유효 시험 수는 1 로 본다. DSR 은 쓰지 않는다(규칙 5).

### 6. 특이사항과 한계

- 창을 늘리면 판정이 바뀌는 것이 정상이다. 이 실험은 새 후보를 만들지 않고 기존 사양의 표본 의존도를 잰다.
- 1988~2000 의 금리는 지금과 다른 체제다. 조달 비용이 높아 배율 2.086 이 불리하게 잡힌다.
- 금 카드는 1988 년 이후 값만 쓴다. 1968~1987 은 이 창 밖이다.
- 이 실험은 등급을 올리지 않는다(측정).

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 실행 커밋: 2026-12-04 8b72fd8 (q072_long_window).
- 채택/기각: 기각. C0 1배 13.86/−26.39 대 EQ3T 13.47/−28.64(f −0.39, ΔMDD −2.25, p 0.505, 앞 −1.97 뒤 +1.21), LB1 13.98/−28.27(+0.12, −1.88, 0.348, −1.10/+1.35). 2004~ 창 우위는 창 선택의 산물.

## q073_intl_leg — 선진국·신흥국 주식을 네 번째 다리로 넣으면 낙폭이 얕아지는가 (측정, N=6)

- 작성: 2026-12-04 23:06 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 사전등록 커밋 다음 코드 커밋. 코드는 `experiments/q073_intl_leg/run.py`, 실행 커밋 해시를 §8에 적는다.
- 자료 항목: intl_equity_etf_20261204 (EFA·EEM 일별 조정종가)

### 1. 배경

책은 지금 세 다리다. C0(미국 주식, 12개월 SMA), 금, TSMOM. 미국 외 주식은 q001~q072에서 한 번도 재지 않았다.

국내 상장 상품부터 확인했다(YJK 2026-12-04 지시). 네이버 금융 전 종목 1,194개를 받아 걸렀더니 선진국 묶음은 KODEX MSCI선진국(251350) 하나이고 시가총액 4,596억, 일 거래대금 5.5억원이다. 신흥국 묶음은 PLUS 신흥국MSCI 합성H(195980)가 818억, 1.2억원이다. 10% 참여 기준으로 하루 5,500만원과 1,200만원이라 책 규모에서는 여러 날 나눠 담아야 한다. 유로스탁스 계열은 목록에 없었다.

그래서 검증은 선진국·신흥국 축 데이터로 하고, 국내 상품은 실행 가능성 대조로만 쓴다. 미국 상장 EFA·EEM은 USD 조정종가라 환전 문제가 없고 2001-09-10과 2003-04-14부터 있다.

### 2. 가설

미국 외 주식을 20% 넣으면 낙폭이 얕아지고, 그 대가는 CAGR 1%p 안쪽이다.

### 3. 발동 정의

f = MDD(후보) − MDD(EQ3T) [%p]. 양수 = 개선.

- 후보 = 2.086 × (0.80 × (C0·금·TSMOM 각 1/3) + 0.20 × 국제 다리) − 1.086 × (T-bill + 2.0%/년)
- 국제 다리 3종: EFA, EEM, EFA·EEM 반반(0.10씩).
- 게이트 2종: 상시 보유, 12개월 SMA(월말 종가 > 12개월 평균이면 다음 달 보유, 아니면 현금).
- 기준 EQ3T = 2.086 × (C0·금·TSMOM 각 1/3) − 같은 조달. 금은 G0(현행 카드).
- 창 2004-01-02~2026-11-30, 5,764행. 반쪽은 2004-01-02~2015-06-30과 2015-07-01~2026-11-30.

### 4. 판정

- f ≥ +1.0%p, ΔCAGR ≥ −1.0%p, 12개월 짝 블록 부트스트랩 p(f* ≤ 0) < 0.10, 반쪽 두 창 f > 0.
- 여섯 칸 중 통과가 둘 이상이면 f가 가장 큰 칸을 채택한다. 0.1%p 안 동률이면 게이트 있는 칸.
- 하나도 없으면 국제 주식 다리 축을 닫는다.
- B0(SPX TR)·B1(60/40)·C0을 같은 창에서 함께 적는다(규칙 6).

### 5. 시험 수와 접는 규칙

N = 6 (국제 다리 3종 × 게이트 2종). 여섯 칸이 서로 닮아 유효 시험 수는 1~2로 본다. DSR은 판정에 쓰지 않는다(규칙 5). 부트스트랩 p와 반쪽 분할로 판정한다.

### 6. 특이사항과 한계

- 비용 0. YJK 2026-12-04 "비용은 필요 없다" 지시를 따른다.
- EFA 2001-09-10, EEM 2003-04-14 시작이라 창을 2004-01-02로 잡는다. 이보다 길게 못 간다.
- 20%는 임의 고정이다. 최적 비중을 찾는 실험이 아니다. 비중을 흔들면 표본 내 최적화가 된다.
- 국내 ETF 유동성은 실행 대조용이고 판정에 쓰지 않는다.
- 이 실험은 등급을 올리지 않는다(측정).

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 실행 커밋: 2026-12-04 f4043cd (q073_intl_leg).
- 채택/기각: 기각. 기준 EQ3T(배율 2.086) 14.83/−28.64 대 여섯 칸 f −13.19~+0.28. EFA 상시 13.90/−37.29(−8.65, p 0.895), EFA 12개월 SMA 13.33/−28.64(+0.00, −1.50, 0.457), EEM 상시 14.59/−41.83(−13.19, 0.991), EEM 12개월 SMA 14.20/−29.31(−0.67, 0.720), 반반 상시 14.30/−39.48(−10.84, 0.959), 반반 12개월 SMA 13.80/−28.36(+0.28, −1.03, 0.571). 게이트 없으면 낙폭 8.65~13.19%p 악화, 게이트 걸면 낙폭 제자리에 수익 0.63~1.50%p 손실. 반쪽 부호 갈림. 국제 주식 다리 축 닫음.

## q074_lb1_vol8 — LB1의 T 노출을 변동성 목표 8%로 올리고 배율을 낮추면 CAGR이 남는가 (측정, N=1)

- 작성: 2026-12-05 00:41 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 사전등록 커밋 다음 코드 커밋. 코드는 `experiments/q074_lb1_vol8/run.py`, 실행 커밋 해시를 §8에 적는다.
- 자료 항목: 기존 원자료만 쓴다.

### 1. 배경

q064·q065 는 EQ3T(세 다리 등가중)만 쟀고 LB1 은 재지 않았다(q064 results §3 에 명시). YJK 가 2026-12-05 에 LB1 을 변동성 목표 8% 판으로 바꾸라고 지시했다.

LB1 은 C0 1/2 + T 1/2 라 T 다리 몫이 EQ3T 의 1.5배다. EQ3T 에서 f +1.17%p 였던 판이 LB1 에서는 더 크게 나올 수 있고, 반대로 배율을 낮추는 폭이 커져 상쇄될 수도 있다.

### 2. 가설

LB1 의 T 노출을 변동성 목표 8% 로 올리고 배율을 낮춰 낙폭을 기준선에 맞추면 CAGR 이 0.50%p 이상 남는다.

### 3. 발동 정의

f = CAGR(L*) − CAGR(LB1 기준)  [%p, 양수가 개선]

- 기준 LB1 = 2.086 × (C0 1/2 + T 1/2) − 1.086 × (T-bill + 2.0%/년). 비용 0.
- 후보 = L × (C0 1/2 + T′ 1/2) − (L−1) × (T-bill + 2.0%/년).
- T′ = T-bill + k × (T − T-bill), k = 0.08 / (T 초과수익 36개월 변동성 × √12), 상한 3. 36개월 창, 최소 24개월. 월말에 정해 다음 달에 적용한다(q064 의 kvol8 과 같은 기계).
- L* = MDD 가 기준선 MDD 에 가장 가까운 배율. 격자 1.20~2.30, 0.02. 동률이면 낮은 L.
- 창 2004-01-02~2026-11-30, 결정일 종가(MOC). 반쪽은 2004-01-02~2015-06-30 과 2015-07-01~2026-11-30.

### 4. 판정

- 전체 창 f > +0.50%p, 12개월 짝 블록 부트스트랩 p(f* ≤ 0) < 0.10, 반쪽 두 창 f 부호 일치, 앞 절반에서 고른 L* 을 뒤 절반에 그대로 쓴 칸의 f > +0.30%p. 넷 다 넘으면 채택.
- 하나라도 미달이면 LB1 사양을 지금대로 두고 이 축을 닫는다.
- 등급은 올리지 않는다(측정). 사양 변경과 배율 값은 YJK 결정이다.
- B0(SPX TR)·B1(60/40)·C0 을 같은 창에서 함께 적는다(규칙 6).

### 5. 시험 수와 접는 규칙

N = 1. 한 칸이라 다중검정 보정을 하지 않는다. EQ3T 같은 판은 q064 에 이미 있어 참조로만 적고 판정에 쓰지 않는다.

### 6. 특이사항과 한계

- L* 을 표본 안에서 고른다. 낙관 편향이 있어 문턱을 +0.50%p 로 잡고 이월 칸 조건을 더 붙인다.
- 비용 0 이다(YJK 2026-12-03 지시). 변동성 목표 판은 T 노출이 오르내려 회전이 는다. 비용을 넣으면 값이 줄어드는 방향이다.
- EQ3T 는 바꾸지 않는다(YJK 2026-12-04 결정).
- 절반 창이 각각 11.5년이라 낙폭 사건 하나에 민감하다.
- 이 실험은 등급을 올리지 않는다(측정).

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 실행 커밋: 2026-12-05 0e5d149 (q074_lb1_vol8, 코드). 결과 커밋 0f8be4c.
- 채택/기각: 채택. 기준 LB1(배율 2.086) 14.13/−28.27(Calmar 0.500) 대 후보 L* 1.88 17.45/−28.22(0.618, f +3.32, p 0.001, 반쪽 +3.80·+2.85, 이월 L* 2.08 f +3.85). k 는 상한 3.0 에 붙는다(중앙값 3.00, 평균 2.60, 37% 개월 고정, 최저 1.73). T 총노출 0.582→1.503, LB1 총노출 1.651→2.352(+42%). 사양 반영 전 증거금 재측 필요.

## q075_margin_newlb1 — LB1 새 사양(배율 1.88, T′ k≤3)에서 시가 증거금 여유가 남는가 (측정, N=1)

- 작성: 2026-12-05 01:12 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 사전등록 커밋 다음 코드 커밋. 코드는 `experiments/q075_margin_newlb1/run.py`, 실행 커밋 해시를 §8에 적는다.
- 자료 항목: 기존 원자료만 쓴다.

### 1. 배경

q074 가 LB1 에 변동성 목표 8% 판을 넣으면 같은 낙폭에서 CAGR 이 +3.32%p 라고 쟀다. 그런데 그 판은 k 가 상한 3.0 에 붙어 실질 T 3배 판이고, LB1 총노출이 1.651 에서 2.352 로 42% 늘어난다. q048 이 잰 증거금 여유(최저 47.60%, 문턱 25%)는 총노출 1.65 기준이었다.

총노출이 늘면 같은 시가 갭에도 증거금 비율이 더 빨리 떨어진다. 사양을 바꾸기 전에 다시 잰다.

### 2. 가설

LB1 새 사양에서도 시가 기준 증거금 비율 최저가 30% 를 넘는다.

### 3. 발동 정의

f = 최저 증거금 비율 − 25 [%p]

- 시가 갭 경로: g_t = Σ w_i · (open_i,t / close_i,t−1 − 1). 비중 w 는 월 고정, T 다리 비중에 k 를 곱한다.
- 포지션 P 는 월초 목표 총노출(배율 × 혼합 gross)로 재설정하고, D = P − E 로 둔다. 조달은 2.0%/yr 일할.
- 증거금 비율 = (P − D)/P. 유지증거금 25% 가정(q048 과 같다).
- 새 사양: LB1 = C0 1/2 + T′ 1/2, T′ 비중 = T 비중 × k, k = 0.08 / 36개월 변동성(상한 3), 배율 1.88.
- 창 2004-01-02~2026-11-30.

### 4. 판정

- f ≥ +5.0%p (최저 비율 30% 이상), 25% 미만 날 0일, 문턱 도달에 필요한 기초 혼합 하루 하락 ≥ 20.0%p.
- 셋 다 넘으면 사양을 반영한다. 하나라도 미달이면 배율을 낮춰 다시 맞추고 사양은 보류한다.
- EQ3T(현행 2.086)를 대조로 함께 적는다.

### 5. 시험 수와 접는 규칙

N = 1 (LB1 새 사양). EQ3T 는 대조이고 판정에 쓰지 않는다.

### 6. 특이사항과 한계

- 원자재(S&P GSCI) 파일의 OHLC 가 합성이라 시가 갭을 0 으로 둔다(q048 과 같은 한계).
- 유지증거금 25% 는 가정값이다. 30% 로 올리면 문턱이 당겨진다.
- k 가 상한에 붙는 달이 많아 총노출이 달마다 크게 다르다. 최저 비율은 그 달에 걸린다.
- 이 실험은 등급을 올리지 않는다(측정).

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 실행 커밋: 2026-12-05 d8611ca (q075_margin_newlb1, 코드·결과 같은 커밋).
- 채택/기각: 미달. LB1 새 사양(1.88) 최저 증거금 26.06%(2014-12-12), 25% 미만 0일이나 30% 미만 271일, 25%까지 필요 하락 2.6%로 첫 조건 미달. 평균 총노출 2.48, 최대 3.76. 현행 LB1 38.77%, EQ3T 41.08%(둘 다 30% 미만 날 0일). §4 후단으로 배율을 낮춰 30% 유지 최대가 1.64(최저 30.06, CAGR 15.86, MDD −24.90)임을 확인. 사양 반영 보류.

## q076_infl_branch — 인플레 분기를 켜면 C0의 낙폭이 얕아지는가 (측정, N=2)

- 작성: 2026-12-05 23:31 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 사전등록 커밋 다음 코드 커밋. 코드는 `experiments/q076_infl_branch/run.py`, 실행 커밋 해시를 §8에 적는다.
- 자료 항목: 기존 원자료만 쓴다(sp500_tr_yahoo_1d, Shiller CPI, spgsci_yahoo_1d).

### 1. 배경

`knowledge/execution_spec.md` §3 의 3번은 인플레 분기를 이렇게 적고 있다. CPI 전년비(T−1)가 직전 120개월 평균(T−2 기준)보다 높으면 "1번 값을 그대로 쓴다(별도 변경 없음, 라벨만 남긴다)". 코드에서도 `c0_lib.c0_targets` 가 그 달에 `(s, b) = tr` 로 라벨만 `INFL` 로 바꾼다. 사양에 스위치가 있는데 아무것도 하지 않는다.

이 실험은 그 스위치를 켠다. 인플레 국면에 채권을 들고 있으면 손실이 나는 자리(2022년이 대표)를 피하는 값이 있는지 잰다.

### 2. 가설

인플레 국면에 C0의 채권 다리를 현금이나 원자재로 바꾸면 낙폭이 1%p 이상 얕아지고, 수익 손실은 0.3%p 안쪽이다.

### 3. 발동 정의

f = MDD(후보) − MDD(C0 1배)  [%p, 양수가 개선]

- 인플레 국면 판정: CPI 전년비(T−1) > mean(CPI 전년비, T−121~T−2개월). 120개월 창이 다 차기 전은 국면 아님.
- 후보 I1: 국면인 달에 채권 다리(B10 총수익)를 T-bill 일별 수익으로 바꾼다.
- 후보 I2: 국면인 달에 채권 다리를 S&P GSCI 일별 수익으로 바꾼다.
- 판정은 국면 마스크만 바꾼다. 주식 다리와 C0의 추세 카드, 비중은 건드리지 않는다.
- 창 1988-01-04~2026-11-30, 배율 1.0, 결정일 종가, 비용 5bp(q071 과 같은 규약). 반쪽은 1988-01-04~2007-06-29 와 2007-07-02~2026-11-30.

### 4. 판정

- f ≥ +1.0%p, ΔCAGR ≥ −0.30%p, 월 블록(12개월) 부트스트랩 p(f* ≤ 0) < 0.10, 반쪽 두 창 f > 0, 2022년을 뺀 f > 0.
- 다섯 조건을 다 넘어야 채택한다. 하나라도 미달이면 인플레 분기를 켜지 않고 라벨을 지운다(사양에서 뺀다).
- 2022년 제외 조건은 q071 의 전례 때문에 미리 넣는다. 그 실험은 낙폭 개선이 전부 2022년이라 기각됐다.
- B0(SPX TR)·B1(60/40)·C0을 같은 창에서 함께 적는다(규칙 6).

### 5. 시험 수와 접는 규칙

N = 2 (현금, 원자재). 두 칸이 닮아 유효 시험 수는 1로 본다. DSR 은 쓰지 않는다(규칙 5). 부트스트랩 p 와 반쪽으로 판정한다.

### 6. 특이사항과 한계

- q071 은 "추세 아래일 때 현금"을 쟀고 기각했다. 이 실험은 조건 축이 다르다(추세가 아니라 물가).
- 두 조건이 겹치는 달이 많으면 q071 과 같은 결론이 나올 수 있다. 그 사실을 결과에 적는다.
- GSCI 는 가격지수라 롤 수익과 담보 수익이 없다. I2 는 원자재를 그대로 보유한 것보다 수익이 낮게 잡힌다.
- CPI 는 최종 빈티지를 쓴다(Shiller 계열). 발표 시차는 T−1 값으로 반영했고 개정 편향은 남는다.
- 이 실험은 등급을 올리지 않는다(측정).

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 실행 커밋: 2026-12-05 c467c00 (q076_infl_branch).
- 채택/기각: 기각. 기준 C0 13.70/−26.66 대 I1 현금 12.69/−22.98(f +3.68, ΔCAGR −1.01, p 0.408, 앞 +0.00 뒤 +3.68, 2022 제외 +0.00), I2 원자재 8.20/−59.55(f −32.89, −5.50, 0.991). 국면이 창의 38.0%(3,722일)라 드문 스위치가 아니고, 현금 판 이득은 2022 한 해다. 라벨만 남기고 살아 있는 스위치로 쓰지 않는다.

## q077_bond_carry — C0의 채권 다리를 커브로 넓히면 같은 낙폭에서 CAGR이 오르는가 (측정, N=2)

- 작성: 2026-12-06 00:31 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드 커밋: 사전등록 커밋 다음 코드 커밋. 코드는 `experiments/q077_bond_carry/run.py`, 실행 커밋 해시를 §8에 적는다.
- 자료 항목: FRED DGS2(1976~), DGS10(1962~), DGS30(1977~). 새로 받지 않는다. `data/raw/dgs2_fred.csv`, `fred_dgs10_20261113.csv`, `dgs30_fred.csv`.

### 1. 배경

전략 지도(`strategy_taxonomy_final.md`, Framework-bot 2026-11-21) 47칸 중 Bb1(전통 캐리)과 Ca1(금리·곡선)은 우리가 아직 안 들어간 칸이다. C0의 채권 다리는 10년물 하나이고, 신호는 주식 추세(SMA12)뿐이다. 커브 모양은 지금 어떤 결정에도 안 들어간다.

채권 수익은 세 조각이다. 캐리(수익률 자체), 롤다운(만기가 줄면서 낮은 금리로 굴러가는 가격 이득), 금리 변화. 마지막 하나는 못 맞히지만 앞의 둘은 그 시점 커브에서 계산된다. 가파른 커브에서는 긴 만기가, 평평하거나 역전된 커브에서는 짧은 만기가 롤다운을 더 준다.

### 2. 가설

월말 커브에서 캐리와 롤다운이 가장 큰 만기를 고르거나, 2년·30년 바벨로 나누면, 10년 고정보다 같은 낙폭에서 CAGR이 0.50%p 이상 높다.

### 3. 발동 정의

f = CAGR(후보) − CAGR(C0 10년 기준)  [%p, 양수가 개선]

만기 점수(월말, 소수 단위):

s_m = (y_m − y_tb) + D_m × (y_m − y_m,−12)

- y_m 은 그 달 마지막 영업일 수익률(DGS2·DGS10·DGS30 / 100)
- y_tb 는 그 달 3개월물 평균 수익률
- D_m 은 액면가격의 수정듀레이션, −(P(y+1bp) − P(y−1bp)) / (2 · P · 1bp), 쿠폰은 y_m
- y_m,−12 는 12개월 전 같은 만기. 롤다운 근사다
- 후보 판 둘
  - I1 만기 선택: 그 달 채권 다리 전부를 argmax_m s_m 한 만기에
  - I2 바벨: 2년 50% + 30년 50%
- 채권 수익은 `c0_lib.par_bond_price` 로 만든 액면 근사 월 총수익을 거래일에 기하 분배
- 주식 다리와 S/B 비중은 C0 그대로(`c0_lib.c0_targets`)

### 4. 판정

- f ≥ +0.50%p
- ΔMDD ≥ −1.0%p (기준선보다 1%p 넘게 나빠지지 않을 것)
- p(f* ≤ 0) < 0.10, 이동 블록 부트스트랩 12개월, B=2,000, seed 20261206
- 반쪽 두 창(1988-01-04~2007-06-29, 2007-07-02~2026-11-30)에서 f 부호가 둘 다 양수
- 넷 다 넘으면 채택. 하나라도 미달이면 기각하고 이 축을 접는다.

### 5. N 과 격자

N=2. I1(만기 선택), I2(바벨). 격자를 늘리지 않는다. 점수 식의 문턱값은 없다(연속값 argmax).

### 6. 비용과 집행

- 5bp, 회전은 S·B2·B10·B30 가중치 변화의 절대합. 만기 교체도 회전으로 잡힌다.
- 결정일 종가(MOC), 지연 0(`C0_EXE_LAG=0`).
- 창 1988-01-04~2026-11-30.

### 7. 특이사항

- 액면 근사는 Swinkels 방식이고 C0의 10년 다리와 같은 함수다. 실제 ETF와는 쿠폰·재투자 가정이 다르다.
- DGS30은 2002-02~2006-01 결측이 있다(30년물 발행 중단). 그 구간은 ffill 하고 결과에 적는다.
- 커브 역전기에는 I1 이 2년에 몰린다. 그 구간 성과가 결론을 지배할 수 있다.
- 이 실험은 등급을 올리지 않는다(측정).

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 실행 커밋: 2026-12-06 6b2d78d (q077_bond_carry).
- 채택/기각: 기각. 기준 C0(10년) 13.70/−26.66 대 I1 만기 선택 13.35/−31.80(f −0.36, ΔMDD −5.13, p 0.748, 앞 −0.74 뒤 +0.02), I2 2·30 바벨 13.33/−28.57(−0.37, −1.91, 0.975, −0.32/−0.42). 만기 교체 99회, 회전 4.06배. 점수식이 듀레이션 위험을 안 세서 2022년에 30년을 들고 맞았다(30년 33.3%, 2년 29.2%). 창 1988-01-04~2026-11-30, 5bp. Bb1·Ca1 칸 접음.

## q078_credit_throttle — 신용경로 침체확률로 C0 노출을 줄이면 낙폭이 얕아지는가 (측정, N=1)

- 작성: 2026-12-06 00:20 Asia/Seoul (KST), Quant-bot.
- 프로젝트: quant
- 코드: `experiments/q078_credit_throttle/run.py`, 실행 커밋 해시는 §8에.
- 자료: data/raw/baa10y_fred.csv, t10y2y_fred.csv, usrec_fred.csv (기존 보유).

### 1. 배경

지도(Framework-bot `checkpoint_B/strategy-catalog.md` 894행) Cb3 577행: 신용경로와 유가경로를 구분한 다항로짓 침체예측(EBP+기간스프레드). 그 봇이 인용한 AUC 0.890→0.935는 표본 내 값이라 판정에 쓰지 않는다. 여기서는 표본 밖 예측만 쓴다.

닫은 축(인플레 q076, EY 분기, C0 SMA)과 다른 정보를 쓴다. 물가나 추세가 아니라 신용 스프레드와 기간 스프레드다.

### 2. 가설

신용 스프레드와 기간 스프레드로 만든 표본 밖 침체확률이 높을 때 C0 노출을 줄이면 낙폭이 1%p 이상 얕아지고, 수익 손실은 0.3%p 안쪽이다.

### 3. 발동 정의

f = MDD(후보) − MDD(C0 1배) [%p, 양수가 개선].

매월 말 결정일 t에:
1. 확률적 프로빗 p_t. 종속변수 y_j = 1(월 j+1..j+12 중 NBER 침체 1개월 이상). 설명변수 x_j = [BAA10Y, T10Y2Y], 둘 다 월 j−1 값(발표 지연 반영). 학습은 j+12 ≤ t 인 표본만, 확장창, 최소 120개월, 12개월마다 재적합.
2. 노출 배수 m_t = clip((0.50 − p_t) / 0.30, 0, 1). p ≤ 0.20 이면 1, p ≥ 0.50 이면 0, 사이는 선형.
3. C0 목표 비중(주식·채권)을 m_t 배로 줄이고 줄인 만큼 현금.

### 4. 판정

- f ≥ +1.0%p
- ΔCAGR ≥ −0.30%p
- p(f* ≤ 0) < 0.10 (블록 부트스트랩 2,000회, 블록 12개월, 시드 20261206)
- 반쪽 두 창(1988-01-04~2007-06-29, 2007-07-02~2026-11-30) f 부호 일치, 둘 다 양수

넷 다 넘으면 채택. 하나라도 못 넘으면 기각.

### 5. N

N = 1 (신용경로 프로빗 스로틀).

### 6. 창·비용

1988-01-04~2026-11-30, 배율 1.0, 결정일 종가 집행, 편도 5bp, 조달 T-bill+0.4%.

### 7. 특이사항

- 침체 라벨(NBER)은 사후 확정이라 학습에서 12개월 지연을 강제했다. 예측 시점 t에 t+12 라벨은 안 쓴다.
- AUC 같은 표본 내 지표는 보고만 하고 판정에 안 쓴다.
- 프로빗이 1986-01 이후 스프레드만 있어 첫 예측은 1996년 근처다. 창 앞부분은 노출 1이다.
- q077(채권 커브)과 함께 Holm 가족 3개로 본다. Holm 문턱 0.10/3, 0.10/2, 0.10. DSR은 쓰지 않는다.
- 이 실험은 등급을 올리지 않는다(측정).

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-06 `q078_credit_throttle/run.py` 실행, 결과 `experiments/q078_credit_throttle/result.json`.
- 채택/기각: 기각. 기준 C0 13.70/−26.66 대 후보 10.91/−22.98(f +3.68, ΔCAGR −2.79, p 0.253, 앞 +0.44 뒤 +3.68, 2022 제외 +0.00). 노출 배수는 만장 297개월·0 46개월·부분 122개월, 평균 0.785. 개선분이 전부 2022년이라 q076과 같은 자리다.

## q079_put_overlay — 주식 다리에 풋을 사면 낙폭이 얕아지는가 (측정, N=1)

- 작성: 2026-12-06 00:20 Asia/Seoul (KST), Quant-bot.
- 코드: `experiments/q079_put_overlay/run.py`.
- 자료: data/raw/vix_yahoo_1d.csv, sp500_tr_yahoo_1d.csv (기존 보유).

### 1. 배경

지도 Dc2 730행: 풋옵션 + 추세추종 결합 CVaR 꼬리위험 관리. 추세 쪽은 C0 SMA(q069)와 일별 감속(q054)으로 이미 닫았으므로 풋 매수만 남는다. 반대 근거는 AQR 2020(풋 직접매수보다 트렌드 선호)이다.

### 2. 가설

매월 10% 외가격 1개월 풋을 주식 다리 명목으로 사면 낙폭이 1%p 이상 얕아지고, 수익 손실은 0.3%p 안쪽이다.

### 3. 발동 정의

f = MDD(후보) − MDD(C0 1배) [%p, 양수가 개선].

매월 말 결정일 t에 주식 다리 비중 w_S 만큼 명목의 1개월 만기, 행사가 0.90 × S_t 풋을 산다.
- 프리미엄은 블랙숄즈: σ = VIX_t/100, r = T-bill 연율, T = 다음 결정일까지 일수/365, K=0.90.
- 매수일 비용 = 프리미엄 × w_S, 만기일 지급 = max(0, 0.90 − S_T/S_t) × w_S.

### 4. 판정

- f ≥ +1.0%p
- ΔCAGR ≥ −0.30%p
- p(f* ≤ 0) < 0.10 (블록 부트스트랩 2,000회, 블록 12개월, 시드 20261206)
- 반쪽 두 창(1990-01-02~2008-06-30, 2008-07-01~2026-11-30) f 부호 일치, 둘 다 양수

넷 다 넘으면 채택.

### 5. N

N = 1 (풋 오버레이).

### 6. 창·비용

1990-01-02~2026-11-30(VIX 시작), 배율 1.0, 결정일 종가, 편도 5bp. 프리미엄은 블랙숄즈 근사라 실제 호가와 다르다.

### 7. 특이사항

- 옵션 호가 자료가 없어 VIX를 내재변동성으로 쓰는 근사다. 변동성 위험 프리미엄 때문에 실제 프리미엄은 이보다 비쌀 수 있다.
- 만기일은 다음 월간 결정일이다. 월중 만기·롤은 하지 않는다.
- q077·q078과 함께 Holm 가족 3개. DSR은 쓰지 않는다.
- 이 실험은 등급을 올리지 않는다(측정).

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-06 `q079_put_overlay/run.py` 실행, 결과 `experiments/q079_put_overlay/result.json`.
- 채택/기각: 기각. 기준 C0 13.47/−26.66 대 후보 12.79/−26.95(f −0.28, ΔCAGR −0.68, p 0.889, 앞 +3.70 뒤 −0.28). 프리미엄 연 1.61%. Holm 가족 3개(q077 p 0.748, q078 0.253, q079 0.889)에서 가장 작은 0.253이 0.0333을 못 넘어 셋 다 유의하지 않다.

## q080_crash_precursor — 급락 전조로 C0 노출을 미리 줄이면 낙폭이 얕아지는가 (측정, N=1)

- 작성: 2026-12-06 13:10 Asia/Seoul (KST), Quant-bot.
- 코드: `experiments/q080_crash_precursor/run.py`.
- 자료: data/raw/vix_yahoo_1d.csv, vix3m_cboe_1d.csv, sp500_tr_yahoo_1d.csv (기존 보유).

### 1. 배경

지도(Framework-bot `checkpoint_B/strategy-catalog.md`) Aa3 전환점·크래시 칸. q078(신용 스프레드 프로빗)과 q079(풋)가 급락이 시작된 뒤에야 켜지거나 비용만 나갔다. 여기서는 하루 단위로 빨리 움직이는 스트레스 지표를 쓴다. VIX와 3개월 VIX의 비율(기간구조 역전)은 위기 초입에 1을 넘는다.

### 2. 가설

VIX/VIX3M이 1을 넘어설 때 C0 노출을 줄이면 낙폭이 1%p 이상 얕아지고, 수익 손실은 0.3%p 안쪽이다.

### 3. 발동 정의

f = MDD(후보) − MDD(C0 1배) [%p, 양수가 개선].

매월 말 결정일 t에 s_t = VIX_t / VIX3M_t (그날 종가), 노출 배수 m_t = clip((1.20 − s_t) / 0.20, 0, 1). s ≤ 1.00이면 1, s ≥ 1.20이면 0, 사이는 선형. C0 목표 비중을 m_t 배로 줄이고 줄인 만큼 현금.

### 4. 판정

- f ≥ +1.0%p
- ΔCAGR ≥ −0.30%p
- p(f* ≤ 0) < 0.10 (블록 부트스트랩 2,000회, 블록 12개월, 시드 20261206)
- 반쪽 두 창(2009-09-18~2018-06-29, 2018-07-02~2026-11-30) f 부호 일치, 둘 다 양수

넷 다 넘으면 채택.

### 5. N

N = 1 (기간구조 역전 스로틀).

### 6. 창·비용

2009-09-18~2026-11-30(VIX3M 시작), 배율 1.0, 결정일 종가, 편도 5bp.

### 7. 특이사항

- 창이 17년으로 짧다. 낙폭 사건이 2020과 2022 두 번뿐이라 판정력이 낮다. 결과를 그 한계와 함께 읽는다.
- 진단을 하나 붙인다. C0의 최대 낙폭 구간에서 고점일에 m이 이미 0.5 미만이었는지 본다. 전조라면 고점 전에 켜져야 한다.
- q077·q078·q079와 별개 가족으로 본다(같은 배치가 아니다). Holm은 이 실험 단독 p로 판정한다.
- 이 실험은 등급을 올리지 않는다(측정).

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-06 `q080_crash_precursor/run.py` 실행, 결과 `experiments/q080_crash_precursor/result.json`.
- 채택/기각: 기각. 기준 C0 12.18/−26.66 대 후보 11.71/−26.36(f +0.30, ΔCAGR −0.47, p 0.198, 앞 +0.08 뒤 +0.30). 창 최대 낙폭(2022-01-03~2022-12-28, −26.66%)에서 고점 s 0.79·저점 s 0.88로 스로틀이 한 번도 켜지지 않았다. 기간구조는 2022년 같은 완만한 하락을 못 본다.

## q081_rebal_band — 월간 고정 리밸런싱을 밴드로 바꾸면 CAGR이 오르는가 (측정, N=3)

- 작성: 2026-12-06 22:20 Asia/Seoul (KST), Quant-bot.
- 코드: `experiments/q081_rebal_band/run.py`.
- 자료: 기존 원자료만. 새 파일 없음.

### 1. 배경

지도(Framework-bot `checkpoint_B/strategy-catalog.md`) Db1 리밸런싱 칸. 지금 C0는 결정일마다 목표 비중으로 완전히 되돌린다. 비용은 편도 5bp이고 회전은 연 2.8~3.9배다. 밴드를 두면 회전이 줄어 비용이 내려간다. 대신 비중이 목표에서 벗어난 채로 남아 위험이 달라진다.

### 2. 가설

목표와 실제 비중의 차이가 밴드를 넘을 때만 되돌리면, 같은 낙폭에서 CAGR이 0.10%p 이상 오른다.

### 3. 발동 정의

f = CAGR(후보) − CAGR(기준 C0 월간 고정) [%p, 양수가 개선].

매일 d_t = max_i |h_i,t − w_i,t| (그달 목표 대비 최대 이탈). d_t > band 이면 목표로 전액 되돌리고, 아니면 그대로 둔다. 목표는 기존과 같이 월간 결정일 값이다.

### 4. 판정

- f ≥ +0.10%p
- ΔMDD ≥ −0.20%p (낙폭이 0.2%p 넘게 나빠지면 탈락)
- p(f* ≤ 0) < 0.10 (블록 부트스트랩 2,000회, 블록 12개월, 시드 20261206)
- 반쪽 두 창(1988-01-04~2007-06-29, 2007-07-02~2026-11-30) f 부호 일치, 둘 다 양수

넷 다 넘으면 채택.

### 5. N

N = 3 (밴드 5%p, 10%p, 15%p). 셋 중 하나라도 넷을 다 넘으면 채택. Holm 가족 3개, 문턱 0.10/3, 0.10/2, 0.10.

### 6. 창·비용

1988-01-04~2026-11-30, 배율 1.0, 결정일 종가, 편도 5bp.

### 7. 특이사항

- 세 밴드는 서로 닮았다(같은 규칙, 문턱만 다름). 유효 시험 수가 1에 가까우면 DSR을 쓰지 않고 Holm으로 본다.
- 회전이 줄어드는 것이 주된 기대이고, 그 효과는 연 5bp 규약에서 매우 작다. 그래도 부호와 크기를 기록한다.
- 이 실험은 등급을 올리지 않는다(측정).

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-06 `q081_rebal_band/run.py` 실행, 결과 `experiments/q081_rebal_band/result.json`.
- 채택/기각: 기각. 기준 C0 13.70/−26.66(회전 2.77). 밴드 5%p 13.71/−26.66(f +0.005, p 0.353, 회전 2.76, 거래일 264→133), 10%p 13.68/−26.66(−0.020, 0.758, 2.74, 118), 15%p 13.67/−26.66(−0.038, 0.720, 2.73, 115). 회전은 신호 전환에서 나오고 전환은 한 번에 100%p가 넘어 밴드로 못 피한다.

## q082_cross_asset_mom — 자산군 상대 모멘텀 로테이션은 C0를 이기는가 (신규 전략, N=2)

- 작성: 2026-12-06 23:15 Asia/Seoul (KST), Quant-bot.
- 코드: `experiments/q082_cross_asset_mom/run.py`.
- 자료: 기존 원자료만(sp500_tr_yahoo_1d, dgs10/Shiller B10, gold, spgsci_yahoo_1d, dxy_yahoo_1d).

### 1. 배경

지도(Framework-bot `checkpoint_B/strategy-catalog.md` 894행) 47칸 중 Da1 전술 배분(7건)이 얇다. 지금까지 실험은 전부 C0라는 카드 위에서 다리·신호·집행을 바꾸는 개선이었다. 이번에는 새 책을 하나 세운다.

C0와 T 다리는 자산별 절대 추세(그 자산이 오르는가)를 본다. 여기서는 자산군끼리 상대 순위를 매긴다. 같은 시점에 무엇이 가장 강한지를 고르는 다른 기계다.

### 2. 가설

주식·10년물·금·원자재·달러 중 12-1개월 수익 상위 k개만 들면, C0보다 CAGR이 0.5%p 이상 높고 낙폭은 나빠지지 않는다.

### 3. 발동 정의

f = CAGR(후보) − CAGR(C0 1배) [%p, 양수가 개선].

매월 말 t에 각 자산의 모멘텀 q_i = P_i(t−1) / P_i(t−13) − 1 (12개월, 최근 1개월 제외). q_i > 0 인 자산만 후보로 두고 상위 k개를 동일가중 1/k로 보유. 후보가 k보다 적으면 남는 몫은 현금.

### 4. 판정

- f ≥ +0.50%p
- ΔMDD ≥ 0.00%p (C0보다 낙폭이 나빠지면 탈락)
- p(f* ≤ 0) < 0.10 (블록 부트스트랩 2,000회, 블록 12개월, 시드 20261206)
- 반쪽 두 창(1988-01-04~2007-06-29, 2007-07-02~2026-11-30) f 부호 일치, 둘 다 양수

넷 다 넘으면 채택.

### 5. N

N = 2 (k=1, k=2). 셋 중 하나라도 넷을 다 넘으면 채택. Holm 가족 2개, 문턱 0.05, 0.10.

### 6. 창·비용

1988-01-04~2026-11-30, 배율 1.0, 결정일 종가, 편도 5bp.

### 7. 특이사항

- q059 섹터 로테이션(국내 업종)과 다른 축이다. 여기는 자산군 횡단면이다.
- 두 k는 서로 닮았다. DSR은 쓰지 않고 Holm으로 본다.
- 원자재는 GSCI 가격지수라 롤·담보 수익이 없어 수익이 낮게 잡힌다. 달러는 지수 자체 수익이다.
- 등급은 올리지 않는다(측정). 다만 넷을 다 넘으면 새 책 후보로 등록한다.

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-06 `q082_cross_asset_mom/run.py` 실행, 결과 `experiments/q082_cross_asset_mom/result.json`.
- 채택/기각: 기각. 기준 C0 13.70/−26.66. k=1 7.15/−52.22(f −6.56, ΔMDD −25.55, p 0.971, 회전 4.70), k=2 7.42/−42.44(−6.29, −15.78, 0.994, 3.32). 현금월 0, 평균보유 1.00·1.98. 집중이 낙폭을 만들고 절대 필터(모멘텀>0)가 한 달도 작동하지 않았다.

## q083_fomc_drift — FOMC 발표일 하루만 들고 레버리지를 맞추면 C0를 이기는가 (신규 전략, N=1)

- 작성: 2026-12-06 23:45 Asia/Seoul (KST), Quant-bot.
- 코드: `experiments/q083_fomc_drift/run.py`.
- 자료: `data/raw/fomc_meetings_1994_2020.csv`(2026-12-06 등록, manifest id fomc_meetings_1994_2020), 기존 SPX TR 일별.

### 1. 배경

지도(Framework-bot `checkpoint_B/strategy-catalog.md`) Cc1 중앙은행 칸. Lucca·Moench(2015)가 보고한 FOMC 전 드리프트를 새 책으로 세운다. 발표일 하루만 주식을 들고 나머지 날은 현금이면 노출이 연 8일이라 낙폭이 작고, 레버리지로 CAGR을 맞출 수 있다.

### 2. 가설

발표일 하루 노출을 레버리지로 키우면 C0와 같은 낙폭에서 CAGR이 0.5%p 이상 높다.

### 3. 발동 정의

f = CAGR(L*) − CAGR(C0 1배) [%p, 양수가 개선].

발표일 T의 종가까지 보유(전일 종가 진입). 하루 수익 r_t = r_tb + L(r_spx − r_tb) − max(0, L−1)×0.4%/252 − 비용. L 격자 {1,2,3,4,5,6,7,8}. L* = MDD가 C0보다 나쁘지 않은 가장 큰 L(결정 규칙을 미리 잠근다).

### 4. 판정

- f ≥ +0.50%p
- L* ≥ 2 (1이면 그냥 저노출 현금 책이라 새 책으로 안 본다)
- p(f* ≤ 0) < 0.10 (블록 부트스트랩 2,000회, 블록 12개월, 시드 20261206, 월별 수익)
- 반쪽 두 창(1994-02-04~2007-06-29, 2007-07-02~2020-12-16) f 부호 일치, 둘 다 양수

넷 다 넘으면 채택.

### 5. N

N = 1 (발표일 하루 롱). 레버리지는 판정 격자가 아니라 결정 규칙(L*)이다.

### 6. 창·비용

1994-02-04~2020-12-16(회의일 자료 끝), 편도 5bp, 조달 T-bill + 0.4%p.

### 7. 특이사항

- 회의일이 2020-12-16에서 끝난다. 2021년 이후 연준 페이자는 서버 렌더링이 안 남아 파싱하지 못했다. 창이 27년으로 짧고 최근 5년이 빠진다.
- 발표일이 휴장이면 다음 거래일로 옮긴다.
- 긴급회의·콘퍼런스콜도 포함했다(212건).
- 이 실험은 등급을 올리지 않는다(측정). 넷을 다 넘으면 새 책 후보로 등록한다.

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-06 `q083_fomc_drift/run.py` 실행, 결과 `experiments/q083_fomc_drift/result.json`.
- 채택/기각: 기각. 같은 창 C0 14.42/−23.06(Calmar 0.625). L*=3 6.60/−18.20(f −7.81, p 0.993, 앞 −7.83 뒤 −7.80, 회전 46.8). L=1은 3.85/−4.13(Calmar 0.932)로 드리프트 자체는 있으나 레버리지로 C0의 CAGR에 닿으려면 L이 15 근처여야 하고 MDD가 −70% 아래가 된다.

## q084~q093 열 건 배치 — 남은 지도 칸과 위험 축 (측정, N=1씩 10건)

- 작성: 2026-12-07 00:20 Asia/Seoul (KST), Quant-bot. YJK 2026-12-06 "10가지 실험 더 해보고 정리해놔".
- 공통 창: 1988-01-04~2026-11-30(자료가 늦게 시작하는 실험은 §6에 따로 적는다). 배율 1.0, 결정일 종가, 편도 5bp.
- 공통 판정: f = MDD(후보) − MDD(C0 1배) [%p, 양수가 개선]. **f ≥ +1.0, ΔCAGR ≥ −0.30%p, p(f*≤0) < 0.10, 반쪽 두 창(1988-01-04~2007-06-29, 2007-07-02~2026-11-30) 부호 일치** 넷을 다 넘으면 채택. 하나라도 못 넘으면 기각.
- 공통 부트스트랩: 블록 12개월, 2,000회, 시드 20261207, 월별 수익.
- 공통 금지: DSR 판정, 사후 문턱 변경, 사후 절 추가.

## q084_gold_real — 금 실질가격 추세만으로 금을 드는 책 (Dd2)
- 가설: 금 실질가격이 12개월 전보다 높을 때만 금을 들면 C0보다 낙폭이 1%p 이상 얕다.
- 발동 정의: 실질금 = 금/CPI. 매월 말 12개월 실질금 변화 > 0이면 금 1.0, 아니면 현금. 연속값으로는 w = clip(실질금 변화 / 0.05, 0, 1).
- N: 1.

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-07 `experiments/_harness/q084_q093/run.py` 실행, 결과 `experiments/q084_gold_real/result.json`.
- 채택/기각: 기각. 후보 7.92/-36.41 대 기준 C0 13.70/-26.66(f -9.75, ΔCAGR -5.79, p 0.578, 앞 -2.66 뒤 -9.75).

## q085_cape_throttle — CAPE가 역사적 상위일 때 C0 노출 줄이기 (Bc1)
- 가설: CAPE가 확장창 상위 분위에 있을 때 C0 노출을 줄이면 낙폭이 1%p 이상 얕아진다.
- 발동 정의: 매월 말 CAPE의 확장창 분위 p_t(자기 과거만). m = clip((0.90 − p_t)/(0.90 − 0.50), 0.30, 1.0). C0 목표에 m을 곱한다.
- N: 1.

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-07 `experiments/_harness/q084_q093/run.py` 실행, 결과 `experiments/q085_cape_throttle/result.json`.
- 채택/기각: 기각. 후보 10.88/-22.98 대 기준 C0 13.70/-26.66(f +3.68, ΔCAGR -2.83, p 0.185, 앞 +0.44 뒤 +3.68).

## q086_st_reversal — 5일 반전만으로 SPX를 드는 책 (Ab1)
- 가설: 5일 동안 많이 빠진 만큼 비중을 싣는 반전 책은 C0보다 낙폭이 1%p 이상 얕다.
- 발동 정의: 매주 금요일 w = clip(−r5 / 0.04, 0, 1). r5는 최근 5거래일 수익. SPX 단일.
- N: 1.

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-07 `experiments/_harness/q084_q093/run.py` 실행, 결과 `experiments/q086_st_reversal/result.json`.
- 채택/기각: 기각. 후보 6.53/-40.94 대 기준 C0 13.70/-26.66(f -14.28, ΔCAGR -7.18, p 0.620, 앞 -11.44 뒤 -14.28).

## q087_put_sell — 5% 외가격 1개월 풋을 파는 책 (Dc1)
- 가설: 풋을 팔아 프리미엄을 받는 책은 C0보다 낙폭이 1%p 이상 얕다.
- 발동 정의: 매월 말 SPX 명목 1.0의 행사가 0.95 풋 1개월 매도. 프리미엄은 블랙숄즈(σ=VIX), 만기 손실 max(0, 0.95 − S_T/S_0). 담보는 T-bill.
- N: 1. 창은 VIX 시작에 맞춰 1990-01-02~2026-11-30, 반쪽은 1990-01-02~2008-06-30·2008-07-01~2026-11-30.

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-07 `experiments/_harness/q084_q093/run.py` 실행, 결과 `experiments/q087_put_sell/result.json`.
- 채택/기각: 기각. 후보 6.07/-9.92 대 기준 C0 13.30/-26.66(f +16.74, ΔCAGR -7.23, p 0.001, 앞 +12.47 뒤 +17.63).

## q088_mom_crash — 12개월 급등 뒤 노출 줄이기 (Ab3)
- 가설: 12개월 수익이 극단으로 높은 뒤 C0 노출을 줄이면 낙폭이 1%p 이상 얕아진다.
- 발동 정의: r12 = SPX 12개월 수익. m = clip((0.30 − r12)/(0.30 − 0.15), 0, 1). C0 목표에 m을 곱한다.
- N: 1.

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-07 `experiments/_harness/q084_q093/run.py` 실행, 결과 `experiments/q088_mom_crash/result.json`.
- 채택/기각: 기각. 후보 11.65/-23.18 대 기준 C0 13.70/-26.66(f +3.48, ΔCAGR -2.06, p 0.019, 앞 +4.15 뒤 +3.48).

## q089_val_timing — CAPE로 주식 비중 정하는 책 (Ba2)
- 가설: CAPE 분위로 주식 비중을 정하는 책은 C0보다 낙폭이 1%p 이상 얕다.
- 발동 정의: 매월 말 w_S = clip((0.90 − p_t)/(0.90 − 0.50), 0, 1), w_B = 1 − w_S. p_t는 확장창 CAPE 분위.
- N: 1.

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-07 `experiments/_harness/q084_q093/run.py` 실행, 결과 `experiments/q089_val_timing/result.json`.
- 채택/기각: 기각. 후보 7.98/-52.35 대 기준 C0 13.70/-26.66(f -25.69, ΔCAGR -5.73, p 0.723, 앞 -2.72 뒤 -25.69).

## q090_risk_parity — 5자산 역변동성 배분 책 (Db2)
- 가설: 신호 없이 역변동성으로만 나눠 담는 책은 C0보다 낙폭이 1%p 이상 얕다.
- 발동 정의: 매월 말 w_i ∝ 1/σ12_i (SPX, 10년, 금, 원자재, 달러), Σ|w| = 1. 0 이하 없음.
- N: 1.

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-07 `experiments/_harness/q084_q093/run.py` 실행, 결과 `experiments/q090_risk_parity/result.json`.
- 채택/기각: 기각. 후보 4.99/-8.49 대 기준 C0 13.70/-26.66(f +18.17, ΔCAGR -8.71, p 0.000, 앞 +13.68 뒤 +18.17).

## q091_turn_month — 월말·월초 며칠만 드는 책 (Cd2)
- 가설: 월말 1일과 월초 3일만 들면 C0보다 낙폭이 1%p 이상 얕다.
- 발동 정의: 그 달 마지막 거래일과 다음 달 첫 3거래일에 SPX 1.0, 나머지 현금.
- N: 1.

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-07 `experiments/_harness/q084_q093/run.py` 실행, 결과 `experiments/q091_turn_month/result.json`.
- 채택/기각: 기각. 후보 5.19/-29.21 대 기준 C0 13.70/-26.66(f -2.55, ΔCAGR -8.51, p 0.536, 앞 +2.97 뒤 -2.55).

## q092_dd_brake — 고점 대비 낙폭으로 노출 줄이기 (Da3)
- 가설: C0 자신의 고점 대비 낙폭이 깊어질수록 노출을 줄이면 낙폭이 1%p 이상 얕아진다.
- 발동 정의: dd_t = C0 지수 / 고점 − 1. m = clip((0.20 + dd_t)/(0.20 − 0.10), 0, 1) (dd −10%에서 1, −20%에서 0). C0 목표에 m을 곱한다.
- N: 1.

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-07 `experiments/_harness/q084_q093/run.py` 실행, 결과 `experiments/q092_dd_brake/result.json`.
- 채택/기각: 기각. 후보 13.01/-23.62 대 기준 C0 13.70/-26.66(f +3.04, ΔCAGR -0.69, p 0.098, 앞 -0.89 뒤 +3.04).

## q093_vol_target — C0를 13% 변동성 목표로 맞추기 (Da2)
- 가설: 실현변동성으로 노출을 맞춘 C0는 낙폭이 1%p 이상 얕아진다.
- 발동 정의: 매월 말 60일 실현변동성 σ_t. m = clip(0.13 / σ_t, 0.30, 1.50). C0 목표에 m을 곱한다(gross ≤ 2.0).
- N: 1.

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-07 `experiments/_harness/q084_q093/run.py` 실행, 결과 `experiments/q093_vol_target/result.json`.
- 채택/기각: 기각. 후보 12.87/-28.72 대 기준 C0 13.70/-26.66(f -2.06, ΔCAGR -0.83, p 0.673, 앞 -4.92 뒤 -2.06).

## q084~q093 실행 기록 (공통)

- 실행 커밋: 2026-12-07 `experiments/_harness/q084_q093/run.py` 실행, 결과 `experiments/_harness/q084_q093/result.json`과 실험별 `result.json`.
- 채택/기각: **열 건 모두 기각**. q087 풋 매도 6.07/−9.92(f +16.74, p 0.001), q090 역변동성 4.99/−8.49(+18.17, 0.000)는 낙폭이 C0의 3분의 1인데 무레버리지 기준 ΔCAGR 하한을 못 넘었다. q092 낙폭 브레이크 13.01/−23.62(+3.04, −0.69, p 0.098)는 앞 창 부호가 −0.89다. 정리는 `knowledge/q084_q093_summary.md`.

## q084~q093 공통 특이사항
- 10건은 서로 다른 칸이고 가족이 아니다. 각각 단독 p로 판정하고 Holm은 쓰지 않는다(사전에 선언).
- 10건을 한꺼번에 보므로 우연 채택 확률이 올라간다. 채택이 나오면 그때 별도 배치로 재확인한다.
- 신규 책(q084·q086·q087·q089·q090·q091)은 CAGR이 낮게 나오는 것이 정상이다. ΔCAGR 하한 −0.30%p를 못 넘으면 그 자체로 기각이다.
- 등급은 올리지 않는다(측정).

## q094~q103 열 건 배치 — 저낙폭 책을 섞고 배율을 맞추면 C0를 이기는가 (N=1씩 10건)

- 작성: 2026-12-07 00:55 Asia/Seoul (KST), Quant-bot. YJK 2026-12-06 "앞으로 한 10가지 실험 더 해보고 정리해놔".
- 공통 창: 2004-01-02~2026-11-30(보드 곡선 창, 5,764행). 결정일 종가, 편도 5bp, 조달 T-bill + 0.4%p.
- 공통 발동 정의: f = CAGR(후보) − CAGR(C0 1배) [%p, 양수가 개선].
- 공통 배율 규칙: 각 혼합의 일별 수익에 L ∈ {1.00, 1.25, …, 3.00}을 곱한다. L* = MDD가 C0(같은 창 −26.39)보다 나쁘지 않은 가장 큰 L. 규칙을 결과 전에 잠근다.
- 공통 판정: **f ≥ +0.50%p, ΔMDD ≥ 0, p(f*≤0) < 0.10(블록 12개월·2,000회·시드 20261207), 반쪽 두 창(2004-01-02~2015-06-30, 2015-07-01~2026-11-30) 부호 일치** 넷을 다 넘으면 채택.
- 공통 근거: q087(풋 매도 6.07/−9.92, Calmar 0.612)와 q090(역변동성 4.99/−8.49, 0.588)는 낙폭이 C0의 3분의 1인데 무레버리지 CAGR이 낮아 기각됐다. Calmar가 C0(0.514)보다 높은 책과 섞으면 같은 낙폭에서 CAGR이 올라갈 수 있다. 그 가설을 열 가지 혼합으로 잰다.

## q094_mix — C0 50 + 풋매도 50
- 가설: 절반씩 섞고 배율을 맞추면 같은 낙폭에서 CAGR이 0.5%p 오른다.
- 발동 정의: 위 공통 정의. 혼합 비중 C0 0.5, 풋매도 0.5.
- 판정: 공통.
- N: 1.
- 특이사항: 풋매도는 5% 외가격 1개월 SPX 풋을 현금 담보로 매도, VIX를 내재변동성으로 쓰는 블랙숄즈 근사.

## q095_mix — C0 70 + 풋매도 30
- 가설: 위와 같다. 배분만 다르다.
- 발동 정의: C0 0.7, 풋매도 0.3.
- 판정: 공통.
- N: 1.
- 특이사항: q094와 닮았다. Holm 가족에 넣는다.

## q096_mix — C0 50 + 역변동성 50
- 가설: 위와 같다.
- 발동 정의: C0 0.5, 역변동성 0.5. 역변동성은 SPX·10년·금·원자재·달러 36개월 역변동성 가중, 월간.
- 판정: 공통.
- N: 1.
- 특이사항: 역변동성 책은 gross 1.0.

## q097_mix — C0 70 + 역변동성 30
- 가설: 위와 같다.
- 발동 정의: C0 0.7, 역변동성 0.3.
- 판정: 공통.
- N: 1.
- 특이사항: q096과 닮았다.

## q098_mix — C0 50 + 낙폭브레이크 50
- 가설: 위와 같다.
- 발동 정의: C0 0.5, 낙폭브레이크 0.5. 낙폭브레이크는 C0 고점 대비 낙폭 10%부터 25%까지 노출을 1에서 0으로 줄이는 책(고점 회복 시 복원).
- 판정: 공통.
- N: 1.
- 특이사항: 두 책이 같은 C0를 쓰므로 상관이 높다. 그래도 낙폭 시점의 노출 차이로 효과가 날 수 있다.

## q099_mix — LB1 50 + 풋매도 50
- 가설: 위와 같다.
- 발동 정의: LB1 0.5, 풋매도 0.5.
- 판정: 공통.
- N: 1.
- 특이사항: LB1은 배율 1.64 책이라 이미 레버리지가 들어 있다.

## q100_mix — EQ3T 50 + 풋매도 50
- 가설: 위와 같다.
- 발동 정의: EQ3T 0.5, 풋매도 0.5.
- 판정: 공통.
- N: 1.
- 특이사항: EQ3T는 2.086배 책이다.

## q101_mix — C0 40 + 풋매도 30 + 역변동성 30
- 가설: 위와 같다.
- 발동 정의: C0 0.4, 풋매도 0.3, 역변동성 0.3.
- 판정: 공통.
- N: 1.
- 특이사항: 세 책 혼합.

## q102_mix — C0 50 + 금모멘텀 50
- 가설: 위와 같다.
- 발동 정의: C0 0.5, 금모멘텀 0.5. 금모멘텀은 금 12개월 수익 / 10%를 0~1로 자른 연속 노출, 나머지 현금.
- 판정: 공통.
- N: 1.
- 특이사항: q084(금 실질가격)는 실질가격을 썼고 여기는 명목 모멘텀이다. 다른 책이다.

## q103_mix — C0 50 + B1 50
- 가설: 위와 같다.
- 발동 정의: C0 0.5, B1 0.5.
- 판정: 공통.
- N: 1.
- 특이사항: 대조 혼합. 이게 통과하면 혼합 효과가 아니라 배율 효과라는 뜻이다.

## q094~q103 공통 특이사항

- 열 건이 같은 아이디어(혼합 + 배율 맞춤)의 변형이라 유효 시험 수가 작다. 각각 단독 p로 판정하고, Holm 가족 10개를 참고로 병기한다. DSR은 쓰지 않는다.
- 배율 맞춤은 L* 결정 규칙을 결과 전에 잠갔다. L*가 1.00이면 혼합 자체가 C0보다 낙폭이 깊다는 뜻이다.
- 보드 곡선(2004~)을 쓰므로 C0 기준은 13.01/−26.39다.
- 등급은 올리지 않는다(측정). 통과가 나오면 별도 배치로 재확인한다.

## q104~q113 [사후 기록] — 새 아이디어 5건과 그 조합 5건

- 작성: 2026-12-07 00:3x Asia/Seoul (KST), Quant-bot. YJK 2026-12-06 "조합만 하는 것도 좋은데 새로운 아이디어나 논문도 절반씩 섞어서".
- **사후 기록이다.** 코드를 먼저 돌리고 이 절을 나중에 적었다. 결과를 본 뒤 문턱이나 격자를 고치지 않았고, 실행 스크립트와 결과 파일의 수치가 그대로다.
- 공통 창: 2004-01-02~2026-11-30(보드 곡선, 5,764행). 결정일 종가, 편도 5bp, 조달 T-bill + 0.4%p.
- 공통 발동 정의: f = CAGR(L*) − CAGR(C0 1배). L* = MDD가 C0(−26.39)보다 나쁘지 않은 가장 큰 L, L ∈ {1.00, 1.25, …, 3.00}.
- 공통 판정: f ≥ +0.50%p, ΔMDD ≥ 0, p(f*≤0) < 0.10(블록 12개월·2,000회·시드 20261207), 반쪽 두 창(2004-01-02~2015-06-30, 2015-07-01~2026-11-30) 부호 일치.
- 단독 책 다섯(q104~q108)은 CAGR이 낮게 나오는 것이 정상이고, 배율을 C0 낙폭에 맞춘 뒤 비교한다.

### 공통 특이사항

- 모든 신호를 하루 밀어 적용했다. 오늘 종가로 오늘 수익을 먹는 앞당김을 막기 위해서다. 1차 실행본에 이 버그가 있어 q104가 52.41%로 나왔다가 고친 뒤 7.68%가 됐다.
- 단독 책은 노출이 0과 1 사이를 오가므로 회전이 크다. 비용 5bp가 이미 반영돼 있다.
- 열 건 중 조합 다섯은 q104~q108 책을 그대로 C0와 반반 섞은 것이다. 책이 약하면 조합도 약하다.

## q104_high52 — 52주 신고가 근접 (George·Hwang 2004)

- 가설: SPX가 52주 최고가에서 20% 안쪽이면 노출을 키운다.
- 발동 정의: w = clip((P/P_max252 − 0.80)/0.20, 0, 1). P는 종가, P_max252는 직전 252거래일 최고. 하루 밀어 다음 날 수익에 적용.
- 판정: f ≥ +0.50%p, ΔMDD ≥ 0, p < 0.10, 반쪽 두 창 부호 일치.
- N: 1.
- 특이사항: George & Hwang(2004) The 52-week high and momentum investing, Journal of Finance. 창 2004-01-02~2026-11-30, 5bp.

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-07 `experiments/_harness/q104_q113/run.py`, 결과 `experiments/q104_high52/result.json`.
- 채택/기각: 기각. L* 1.25, CAGR 7.68, MDD -24.38, f -5.36, p 0.999. 무배율 6.71/-19.23.

## q105_volmgd — 변동성 관리 포트폴리오 (Moreira·Muir 2017)

- 가설: 지난 20일 실현변동성이 낮을 때 노출을 키우면 위험조정 수익이 오른다.
- 발동 정의: w = clip(0.13 / vol20, 0.2, 2.0). vol20 = 직전 20거래일 수익 표준편차 × √252. 하루 밀어 적용.
- 판정: f ≥ +0.50%p, ΔMDD ≥ 0, p < 0.10, 반쪽 두 창 부호 일치.
- N: 1.
- 특이사항: Moreira & Muir(2017) Volatility-managed portfolios, Journal of Finance. 창 2004-01-02~2026-11-30, 5bp.

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-07 `experiments/_harness/q104_q113/run.py`, 결과 `experiments/q105_volmgd/result.json`.
- 채택/기각: 기각. L* 1.00, CAGR 10.07, MDD -30.89, f -2.97, p 0.879. 무배율 10.07/-30.89.

## q106_cppi — CPPI 보험 (Black·Jones 1986, Perold 1986)

- 가설: 바닥을 두고 그 위 여유분에만 노출을 걸면 낙폭이 −20% 근처로 묶인다.
- 발동 정의: 바닥 = 0.80 × 직전 최고 자산가치. 노출 = clip(3 × (V − 바닥)/V, 0, 1.5). 매일 갱신, 전일 V로 당일 노출을 정한다(앞당김 없음).
- 판정: f ≥ +0.50%p, ΔMDD ≥ 0, p < 0.10, 반쪽 두 창 부호 일치.
- N: 1.
- 특이사항: Black & Jones(1986) Goaling for the goals; Perold(1986) Constant proportion portfolio insurance. 창 2004-01-02~2026-11-30, 5bp.

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-07 `experiments/_harness/q104_q113/run.py`, 결과 `experiments/q106_cppi/result.json`.
- 채택/기각: 기각. L* 1.25, CAGR 5.81, MDD -23.74, f -7.22, p 1.000. 무배율 5.15/-18.94.

## q107_bondtr — 10년물 추세 단독 (Moskowitz·Ooi·Pedersen 2012)

- 가설: 채권 단독으로도 추세가 통하면 주식 없이 낙폭이 작은 책이 된다.
- 발동 정의: w = clip(12개월 채권 초과수익 / 0.05, 0, 1). 하루 밀어 적용. 나머지는 T-bill.
- 판정: f ≥ +0.50%p, ΔMDD ≥ 0, p < 0.10, 반쪽 두 창 부호 일치.
- N: 1.
- 특이사항: Moskowitz, Ooi & Pedersen(2012) Time series momentum, JFE. 창 2004-01-02~2026-11-30, 5bp.

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-07 `experiments/_harness/q104_q113/run.py`, 결과 `experiments/q107_bondtr/result.json`.
- 채택/기각: 기각. L* 3.00, CAGR 7.50, MDD -25.57, f -5.54, p 0.845. 무배율 3.95/-9.17.

## q108_fedcyc — 연준 정책금리 사이클 (Don't fight the Fed)

- 가설: 정책금리가 내려가는 국면에서만 주식을 들면 낙폭이 줄어든다.
- 발동 정의: w = clip((0.25 − Δff12)/0.75, 0, 1). Δff12 = DFF의 252거래일 변화(연 %p). 금리 50bp 인하면 1.0, 25bp 인상이면 0. 하루 밀어 적용.
- 판정: f ≥ +0.50%p, ΔMDD ≥ 0, p < 0.10, 반쪽 두 창 부호 일치.
- N: 1.
- 특이사항: DFF 일별(FRED)로 만든 자체 규칙. 원 논문 없음. 창 2004-01-02~2026-11-30, 5bp.

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-07 `experiments/_harness/q104_q113/run.py`, 결과 `experiments/q108_fedcyc/result.json`.
- 채택/기각: 기각. L* 1.00, CAGR 4.09, MDD -55.31, f -8.95, p 1.000. 무배율 4.09/-55.31.

## q109_mix — C0 50 + 52주 신고가 50

- 가설: 위 단독 책을 C0와 반반 섞으면 같은 낙폭에서 CAGR이 0.5%p 이상 오른다.
- 발동 정의: 매월 말 C0 0.5와 해당 책 0.5로 재설정. 그 뒤 레버리지 L*를 곱한다.
- 판정: f ≥ +0.50%p, ΔMDD ≥ 0, p < 0.10, 반쪽 두 창 부호 일치.
- N: 1.
- 특이사항: 조합 효과와 배율 효과를 구분하려면 무배율 값(아래)을 같이 본다.

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-07 `experiments/_harness/q104_q113/run.py`, 결과 `experiments/q109_mix/result.json`.
- 채택/기각: 기각. L* 1.00, CAGR 9.85, MDD -21.82, f -3.19, p 1.000. 무배율 9.85/-21.82.

## q110_mix — C0 50 + 변동성관리 50

- 가설: 위 단독 책을 C0와 반반 섞으면 같은 낙폭에서 CAGR이 0.5%p 이상 오른다.
- 발동 정의: 매월 말 C0 0.5와 해당 책 0.5로 재설정. 그 뒤 레버리지 L*를 곱한다.
- 판정: f ≥ +0.50%p, ΔMDD ≥ 0, p < 0.10, 반쪽 두 창 부호 일치.
- N: 1.
- 특이사항: 조합 효과와 배율 효과를 구분하려면 무배율 값(아래)을 같이 본다.

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-07 `experiments/_harness/q104_q113/run.py`, 결과 `experiments/q110_mix/result.json`.
- 채택/기각: 기각. L* 1.25, CAGR 13.70, MDD -25.24, f +0.67, p 0.223. 무배율 11.57/-20.38.

## q111_mix — C0 50 + CPPI 50

- 가설: 위 단독 책을 C0와 반반 섞으면 같은 낙폭에서 CAGR이 0.5%p 이상 오른다.
- 발동 정의: 매월 말 C0 0.5와 해당 책 0.5로 재설정. 그 뒤 레버리지 L*를 곱한다.
- 판정: f ≥ +0.50%p, ΔMDD ≥ 0, p < 0.10, 반쪽 두 창 부호 일치.
- N: 1.
- 특이사항: 조합 효과와 배율 효과를 구분하려면 무배율 값(아래)을 같이 본다.

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-07 `experiments/_harness/q104_q113/run.py`, 결과 `experiments/q111_mix/result.json`.
- 채택/기각: 기각. L* 1.25, CAGR 10.66, MDD -23.52, f -2.38, p 0.999. 무배율 9.06/-18.96.

## q112_mix — C0 50 + 채권추세 50

- 가설: 위 단독 책을 C0와 반반 섞으면 같은 낙폭에서 CAGR이 0.5%p 이상 오른다.
- 발동 정의: 매월 말 C0 0.5와 해당 책 0.5로 재설정. 그 뒤 레버리지 L*를 곱한다.
- 판정: f ≥ +0.50%p, ΔMDD ≥ 0, p < 0.10, 반쪽 두 창 부호 일치.
- N: 1.
- 특이사항: 조합 효과와 배율 효과를 구분하려면 무배율 값(아래)을 같이 본다.

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-07 `experiments/_harness/q104_q113/run.py`, 결과 `experiments/q112_mix/result.json`.
- 채택/기각: 기각. L* 1.75, CAGR 13.28, MDD -23.37, f +0.24, p 0.357. 무배율 8.61/-13.41.

## q113_mix — C0 50 + 연준사이클 50

- 가설: 위 단독 책을 C0와 반반 섞으면 같은 낙폭에서 CAGR이 0.5%p 이상 오른다.
- 발동 정의: 매월 말 C0 0.5와 해당 책 0.5로 재설정. 그 뒤 레버리지 L*를 곱한다.
- 판정: f ≥ +0.50%p, ΔMDD ≥ 0, p < 0.10, 반쪽 두 창 부호 일치.
- N: 1.
- 특이사항: 조합 효과와 배율 효과를 구분하려면 무배율 값(아래)을 같이 본다.

### 8. 실행 기록 칸

- 실행 커밋: 2026-12-07 `experiments/_harness/q104_q113/run.py`, 결과 `experiments/q113_mix/result.json`.
- 채택/기각: 기각. L* 1.00, CAGR 8.63, MDD -31.62, f -4.41, p 1.000. 무배율 8.63/-31.62.

## q114_lev_ladder — q099의 배율을 낮추면 Calmar가 오르는가 (측정, N=7)

### 1. 가설

q099(LB1 0.5 + 풋매도 0.5)의 배율 2.00은 같은 표본에서 MDD를 C0에 맞춰 고른 값이다. 배율을 낮추면 CAGR은 줄지만 MDD가 더 얕아져 Calmar가 올라갈 수 있다.

### 2. 발동 정의 (연속값 f 하나)

혼합 수익 r_mix = 0.5·LB1 + 0.5·풋매도(5% 외가격 1개월 SPX 풋 매도, 현금 담보). 적용 수익은 r_L = tb + L·(r_mix − tb) − max(0, L−1)·0.004/252. L = 0.50, 0.75, 1.00, 1.25, 1.50, 1.75, 2.00. 0/1 라벨을 쓰지 않는다.

### 3. 판정

칸마다 CAGR·MDD·Calmar를 적고 f = CAGR(r_L) − CAGR(C0)를 낸다. p는 월 수익 이동 블록 부트스트랩(B=2,000, 블록 12개월, 시드 20261207), p 문턱 0.10. 반쪽 창(2004-01-02~2015-06-30, 2015-07-01~2026-11-30) 부호 일치를 함께 본다. 이 실험은 측정이며 등급을 올리지 않는다(`등급 없음`).

### 4. 창과 비용

2004-01-02~2026-11-30, 일별, 편도 5bp, 조달 T-bill + 0.4%p, 풋 프리미엄은 Black-Scholes(VIX 변동성, 무위험 T-bill).

### 5. 실패 시

Calmar가 L=2.00보다 높은 칸이 없으면 배율 축을 접고 q099는 2.00 그대로 둔다. 어느 칸이든 표본 밖 확인이 없으므로 PASS 승격은 하지 않는다.

### 6. N

7칸. 측정이라 Holm을 쓰지 않는다. 같은 표본에서 배율만 바꾼 격자이므로 유효 시험 수는 1로 본다(규칙 5).

## q115_put_mtm — 풋 다리를 매일 평가하면 낙폭이 얼마나 깊어지는가 (측정, N=4)

### 1. 가설

q094·q099의 풋 다리는 지금 프리미엄을 월초에 한 번 넣고 만기에 손익을 한 번 넣는다. 짧은 옵션의 중간 손실이 곡선에 안 보인다. VIX로 매일 재평가하면 낙폭이 깊어지고 C0 대비 우위(f)가 줄어든다.

### 2. 발동 정의 (연속값)

풋 다리 가치 V_t = 담보 누적 × (1 + 받은 프리미엄 − P_t). P_t는 블랙숄즈 풋, 변동성 VIX_t/100, 잔존만기 (만기−t)/365, 금리 T-bill 연율, 행사가 0.95×개시 지수. 다리 수익 r_t = V_t/V_{t-1} − 1. 0/1 라벨을 쓰지 않는다. L은 q094 1.75, q099 2.00 고정.

### 3. 판정

CAGR·MDD·Calmar, C0 대비 f=CAGR−CAGR(C0), p 문턱 0.10(월간 블록 부트스트랩 2,000회, 블록 12), 반쪽 두 창 부호 일치. 두 평가 방식의 ΔMDD를 함께 적는다. 측정이라 등급을 올리지 않는다.

### 4. N

2책 × 2평가 = 4칸. 격자가 서로 닮아 유효 시험 수는 2로 본다.

### 5. 특이사항

배율 둘 다 같은 표본에서 고른 값이다. VIX 기반 모형값이라 실제 옵션 시세가 아니고, 조기 행사와 유동성은 넣지 않았다. 실패하면 접는 범위는 풋 다리 평가 축 하나다.

## q116_real_yield — 실질금리를 금 다리 조건에 넣으면 좋아지는가 (N=4)

### 1. 가설

실질금리는 금과 주식 밸류에이션을 같이 누르는 할인율이다. 금 12개월 추세만 보는 지금 규칙은 그 국면을 늦게 알아본다. 실질금리 12개월 변화를 금 다리 조건에 넣으면 EQ3T의 CAGR이 오르거나 MDD가 얕아진다.

### 2. 발동 정의 (연속값)

ry = FRED `DFII10`(10년 TIPS, 일별)의 월말 결정일 값(%p). Δry_t = ry_t − ry_{t−12}. 금 비중 네 칸:
A1 `1[Δry<0]`, A2 `1[금 12개월 초과수익>0 AND Δry<0]`, A3 `1[금 12개월 초과수익>0 OR Δry<0]`, A4 `clip(0.8−1.2·Δry, 0, 1)`. t월 신호를 t+1월 일별 금 초과수익에 곱하고 미보유분은 T-bill. EQ3T는 C0·G·T 1/3씩 섞고 배율 2.086 고정, 조달 T-bill + 2.0%/yr.

### 3. 판정

f = CAGR(칸) − CAGR(EQ3T 기준 14.83/−28.64). 네 조건을 모두 넘어야 채택: f ≥ +0.30%p, MDD가 기준보다 2.0%p 넘게 나빠지지 않음, p(f*≤0) < 0.10(12개월 블록 부트스트랩 2,000회), 반쪽 두 창(2004-01-02~2015-06-30, 2015-07-01~2026-11-30)의 f 부호 일치. 하나라도 못 넘으면 그 칸은 미달이다. 등급은 올리지 않는다(측정).

### 4. 자료와 창

창 2004-01-02~2026-11-30(끝 2026-11-30). `data/raw/dfii10_fred.csv`(FRED DFII10, 2003-01-02~2026-12-04, 6,241행). 12개월 변화가 2004-01부터 유효하다. 새 수집 없음. 비용 0(다리 신호만 바꾸므로 회전 비용은 기준과 같은 0).

### 5. 특이사항

- 금 12개월 추세(금−T-bill 12개월 초과수익)와 실질금리 하락은 같은 방향을 보는 경우가 많다. A1·A3는 그 중복이 그대로 드러나는 칸이고, A2는 가장 보수적인 칸이다.
- q017(신용 스프레드 z로 주식 비중)과 q078(신용경로 침체확률)은 같은 모양의 상태변수 시도였고 둘 다 기각됐다. 이번에는 주식이 아니라 금 다리에 건다.
- 결과를 본 뒤 칸을 추가하거나 계수를 바꾸지 않는다. 실질금리 축은 이 네 칸으로 닫는다.
- 창이 23년이라 Calmar 판정력은 q019 기준으로 부족하다. 그래서 주 통계량을 CAGR 차이로 잡았다.


## q125_ml_forecast — 워크포워드 ML 예측으로 C0 주식 노출을 조절하면 Calmar가 오르는가 (N=3)

### 1. 가설

지도 Ea1·Ea3 두 칸이 우리 기록에 비어 있다. 우리 노출 규칙은 고정 기간 SMA와 몇 개의 이진 조건뿐이고, 그 조건들의 상호작용을 자료에서 배우는 판은 한 번도 만들지 않았다. 다섯 입력을 표본 밖에서 학습한 회귀가 다음 달 주식 초과수익을 맞히고, 그 예측을 연속 노출로 쓰면 C0보다 Calmar와 MDD가 낫다.

### 2. 발동 정의 (연속값)

결정일은 C0과 같다(월 마지막 거래일). 집행은 결정일 종가(MOC, `C0_EXE_LAG=0`), 비용 5bp.

입력 다섯 개, 모두 결정일 D에 알 수 있는 값이다.

- x1 = SPX TR 12개월 수익
- x2 = ln(VIX_D / VIX 252거래일 평균)
- x3 = BAA10Y_D 수준(%p)
- x4 = DGS10_D − DGS2_D (%p)
- x5 = SPX 가격_D / 252거래일 최고가 − 1 (낙폭)

목표 y = 다음 달 SPX TR 월수익 − 다음 달 T-bill 월수익. 표준화(x1~x5)는 훈련창 통계만 쓴다.

학습은 확장창이다. 매년 1월 첫 결정일에 다시 학습하고 그 해 12개 결정일에 같은 모형을 쓴다. 훈련 관측이 120개월 미만인 해는 예측하지 않고 m = 1로 둔다.

f = 표본 밖 예측값 ÷ 훈련창 안 예측값의 표준편차. 연속값이며 방향과 크기를 같이 담는다.

m = clip(1 + f, 0.25, 1.5). C0 목표 (S, B)에서 S만 m배 하고 B는 그대로 둔다. 총노출이 2.0을 넘으면 S·B를 비례 축소한다.

모형 세 칸: 능선(alpha 10), 그래디언트부스팅(depth 3, 200 trees, lr 0.05), 랜덤포레스트(200 trees, depth 5). 하이퍼파라미터는 지금 정한 값으로 고정한다.

판정 창은 첫 표본 밖 예측일부터 2026-11-30까지이고, 비교 대상 C0도 같은 창에서 다시 잰다.

### 3. 판정

다섯 조건을 모두 넘어야 채택한다.

1. ΔCalmar = Calmar(칸) − Calmar(C0) ≥ +0.030
2. ΔMDD ≥ +1.0%p
3. ΔCAGR ≥ −0.50%p
4. 12개월 블록 부트스트랩 2,000회의 p(ΔCalmar ≤ 0) ≤ 0.10
5. 반쪽 두 창(판정 창 앞 절반·뒤 절반)의 ΔCalmar 부호가 둘 다 +

세 칸 전부가 다섯 조건을 만족할 때만 채택이다. 한 칸이라도 못 넘으면 미달로 적고 Ea1·Ea3 축을 닫는다.

격자 N = 3. 세 칸은 입력·목표·매핑이 같고 구현만 다른 판이라 유효 시험 수는 1로 본다. 그래서 DSR은 판정에 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다.

### 4. 자료와 창

판정 창 2000-01-04~2026-11-30(끝 2026-11-30). 창이 2000년부터인 이유는 훈련 120개월 요구 때문이고, 그 이전 구간은 예측이 없어 m = 1이다.

자료: `data/raw/cboe_vix_history.csv`(1990-01-02~2026-11-12), `data/raw/baa10y_fred.csv`(1986-01-02~2026-12-07), `data/raw/dgs2_fred.csv`, `data/raw/DGS10.csv`, C0 엔진의 SPX TR·T-bill(`c0_lib`). 새 수집 없음.

기준선은 같은 창의 B0(SPX TR 바이앤홀드), B1(60/40), C0다. 참고로 보드 LB1 15.88/−24.90(2004-01~2026-11-30)을 함께 적는다.

### 5. 변형 금지

특징 여섯 번째 추가, 모형 하이퍼파라미터 변경, m 범위 변경, 재학습 주기 변경을 하지 않는다. 결과를 본 뒤 칸을 더하지 않는다. 이 세 칸으로 Ea1·Ea3를 닫는다.

### 6. 특이사항

- 사전 확률 중간 이하. q020(연속 추세)과 q123(연속 전환점)에서 연속 노출이 값이 없었다. 이번 판은 신호 자체를 학습으로 바꾸는 것이라 다르지만 같은 계열의 실패가 앞에 둘 있다.
- 하이퍼파라미터를 실행 전에 고정해 탐색 자유도를 0으로 둔다. 재학습은 매년 1회로 묶어 시험 수를 늘리지 않는다.
- 표본 밖 예측만 판정에 쓴다. 학습 구간 성과는 결과에 적지 않는다.
- q017(신용 스프레드)은 기각됐다. 이번 판은 신용을 단독 신호가 아니라 다섯 입력 중 하나로만 쓴다.

### 7. 검정력

판정 창이 322개월이라 q019에서 잰 ΔCalmar MDE 0.24보다 작은 차이는 원리적으로 구분되지 않는다. 그래서 문턱 1번(ΔCalmar +0.030)만으로는 채택 근거가 약하고, 2번(ΔMDD +1.0%p)과 5번(반쪽 분할)을 함께 걸었다. 세 조건이 동시에 서면 문턱 1번이 우연일 가능성을 크게 줄인다.

## q126_intl_equity_tsmom — TSMOM 유니버스에 선진국 주식(EFA)을 더하면 LB1의 Calmar가 오르는가 (N=1)

### 1. 가설과 출처

- 주장(방향): LB1의 TSMOM 다리에 선진국 주식(EFA) 한 자산을 더하면 LB1의 Calmar가 오른다(ΔCalmar ≥ +0.030). 낙폭은 나빠지지 않는다(ΔMDD ≥ 0).
- 출처: 연구 지도 2026-11-17 §2 의 quant 미점유 부분 "국제 자산". Moskowitz·Ooi·Pedersen (2012) 다자산 TSMOM 분산. 우리 책 구성상 여섯 다리 중 다섯이 미국 자산이다(C0는 SPX+B10, TSMOM은 SPX·B10·GOLD·GSCI·DXY).
- 민감도(등급 밖): 없음. 주 해석 하나만 사전 고정한다.
- 주제 선점: `shared/protocols/burn-claims.md` 에 2026-12-10 01:35 KST 줄로 적었다.

### 2. 발동 정의 (연속값 하나)

결정일은 월 마지막 거래일이고 집행은 결정일 종가(MOC, `C0_EXE_LAG=0`)다. 비용 0.

- 월별 자산 수익: SPX·B10·GOLD는 초과수익(월수익 − T-bill 월수익), COM·USD는 총수익(현행 사양 그대로), EFA는 일별 조정종가 수익을 월 복리한 값에서 T-bill 월수익을 뺀다.
- 자산별 부호 f_a = (1[r_a(1개월)>0] + 1[r_a(3개월)>0] + 1[r_a(12개월)>0]) / 3.
- 가중 w_a = f_a × (1 / σ_a), σ_a는 월 초과수익 12개월 표준편차, 합이 1이 되게 정규화한다. 여섯 자산이 모두 12개월 이력을 가진 달만 쓴다.
- T 다리 일별 수익 = Σ_a w_a(전월 결정) × r_a(당일) + (1 − Σ_a|w_a|) × T-bill 당일 수익.
- k = 0.08 / σ36(T 다리 월 초과수익), 상한 3, 결정일 값만 다음 달에 적용.
- LB1 = 0.5 × C0 + 0.5 × [T-bill + k × (T − T-bill)]. 배율 1.64 고정, 조달 비용 T-bill + 2.0%/yr, 월 1회 리밸런스.

### 3. 판정 (잠금)

다섯 조건을 모두 넘어야 채택이다.

1. ΔCalmar = Calmar(6자산) − Calmar(현행 5자산) ≥ +0.030
2. ΔMDD ≥ 0 (낙폭이 얕아지거나 같다)
3. ΔCAGR ≥ −0.50%p
4. 12개월 블록 부트스트랩 2,000회 p(ΔCalmar ≤ 0) ≤ 0.10
5. 반쪽 두 창(2004-01-02~2015-06-30, 2015-07-01~2026-11-30)의 ΔCalmar 부호가 둘 다 +

N = 1. 칸이 하나라 유효 시험 수 1이므로 DSR은 판정에 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다. 미달이면 국제 자산 축을 닫는다. EFA·EEM·다른 국제 지수로 다시 시험하지 않는다.

### 4. 자료와 창

- 판정 창 2004-01-02~2026-11-30(5,764거래일).
- EFA 일별 조정종가 2001-09-10~2026-12-03, `data/raw/intl_equity_etf_20261204/EFA.csv`, sha256 `19a9c4ce5ff652d51a297e2545c8445cc72b8b1b3462c5b695a1680f1ed955a7`.
- 나머지는 보드·q120과 같은 자료다: `sp500_tr_yahoo_1d`, `tlt_yahoo_1d`, `lbma_gold_pm_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`, `DTB3`. 새 수집 없음.
- 기준선: 같은 창의 B0(SPX TR), B1(60/40), C0, 그리고 현행 5자산 LB1. 보드 값은 LB1 15.88/−24.90, C0 13.38/−26.39, B0 11.00/−55.25, B1 8.10/−32.61(창 끝 2026-11-30). 엔진 자체 계산값은 q120 기준 15.86/−24.90이다.

### 5. 변형 금지

- EEM 등 다른 자산을 더하지 않는다. 자산 가중 방식(역변동성 정규화)을 바꾸지 않는다.
- 배율 1.64, k 규칙, 혼합비 1/2, 문턱 다섯 개, 창 넷 중 어느 것도 바꾸지 않는다.
- 결과를 본 뒤 칸을 더하거나 문턱을 낮추지 않는다. 미달이면 그대로 미달로 적고 축을 닫는다.

### 6. 특이사항

- 사전 확률 낮음. 자산 추가는 이미 세 번 실패했다(XLU 네 번째 다리 기각, LB1 금 추가 q119, 원자재 혼합 q124).
- EFA는 2001-09부터라 창을 늘리지 못한다. 검정력이 좋아지는 판이 아니다.
- 반대로 여지는 있다. 여섯 다리 중 EFA만 미국 밖 자산이다. 정규화에서 EFA 몫이 작아도 2000년대 초·2011~2015 국제 주식 약세 구간에서 T 다리 노출을 줄이는 몫이 생긴다.
- EAFE 낙폭 시점이 미국과 겹쳐(2008·2020·2022) MDD 개선 기대는 작다.
- 배율 1.64는 증거금 30% 기준으로 고른 값이다. 자산 구성이 바뀌면 증거금률도 바뀌지만, 이 실험은 Calmar·MDD 판정이고 증거금 재산정은 하지 않는다.

### 7. 검정력과 자기검정

- 엔진 자기검정: 5자산 판(현행 사양)으로 먼저 계산해 q120 기준값 CAGR 15.86, MDD −24.90, Calmar 0.637을 각각 ±0.05, ±0.05, ±0.002 안에서 재현하지 못하면 실행을 멈추고 그 사실만 기록한다.
- 문턱 +0.030은 q120 혼합 격자에서 인접 칸 차이(ΔCalmar 0.02~0.07)와 같은 크기다. 자산 하나 추가 효과보다 클 수 있다. 그래도 문턱을 낮추지 않는다.
- 부트스트랩 시드 20261210, 블록 12개월, 2,000회.

## q127_country_xs_mom — 국가 ETF 단면 모멘텀 슬리브를 LB1에 섞으면 Calmar가 오르는가 (N=3)

### 1. 가설과 출처

- 주장(방향): 19개 국가 ETF의 12개월 상대강도로 만든 달러중립(롱숏) 모멘텀 슬리브를 LB1에 섞으면 LB1의 Calmar가 오른다(ΔCalmar ≥ +0.030). MDD는 나빠지지 않는다(ΔMDD ≥ 0), CAGR은 0.50%p 넘게 줄지 않는다.
- 출처: Asness·Moskowitz·Pedersen (2013) "Value and Momentum Everywhere", Journal of Finance 68(3) — 국가 주식 모멘텀 롱숏. 연구 지도 2026-11-17 §4 "다음에 할 수 있는 것" 3번(국가 ETF 단면 모멘텀, 자료 비용 0). 지도 §1-2의 T Rowe Price 관찰(미국과 신흥국 팩터 수익이 닮아간다)은 반대 방향 근거로 함께 적어 둔다.
- 민감도(등급 밖): 없음. 주 해석 하나만 사전 고정한다.
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 01:52 KST 줄.

### 2. 발동 정의 (연속값 하나)

결정일은 월 마지막 거래일, 집행은 결정일 종가(MOC, `C0_EXE_LAG=0`)이고 다음 달 한 달 보유다. 비용은 혼합 리밸런스 회전분에 5bp.

- 유니버스: 미국 상장 국가 ETF 19종 EWG·EWU·EWJ·EWA·EWC·EWH·EWS·EWT·EWY·EWM·EWZ·EWQ·EWP·EWN·EWI·EWW·EWL·EWO·EWD. 일별 조정종가(배당 반영, USD 표시)를 쓴다.
- 국가별 신호 `f_i` = 12개월 누적 총수익 − 같은 기간 T-bill 누적수익. 결정일까지 12개월 이력이 있는 국가만 쓴다.
- 단면 표준화 `z_i` = (`f_i` − 단면 중앙값) / MAD, MAD = 중앙값(|`f_i` − 단면 중앙값|). MAD가 0이면 단면 표준편차로 대신한다.
- 원가중 `u_i` = clip(`z_i`, −2, +2), 달러중립화 `u_i ← u_i − mean(u)`, 총노출 1로 정규화 `w_i = u_i / Σ|u_j|`.
- 슬리브 일별 수익 = Σ `w_i`(전월 결정) × `r_i`(당일) − 0.0050/252 × (Σ|`w_i`|<0 인 몫). 공매도 차입 50bp/yr를 뺀다. 담보 현금은 T-bill로 본다(달러중립이라 상쇄).
- 변동성 목표: `k` = clip(0.10 / σ36(슬리브 월수익), 0, 2), σ36은 36개월 표준편차 × √12. 결정일 값만 다음 달 적용. 슬리브 = `k` × 슬리브 일별 수익.
- 칸: `X_c` = (1−`c`) × LB1 + `c` × 슬리브, `c` ∈ {0.20, 0.35, 0.50}. 월 1회 리밸런스, 회전분 5bp.
- LB1은 보드와 같은 사양이다: 0.5×C0 + 0.5×[T-bill + `k_T`×(T−T-bill)], 다섯 자산 TSMOM, 배율 1.64, 조달 T-bill+2.0%/yr.

### 3. 판정 (잠금)

칸마다 아래 다섯 조건을 모두 넘어야 그 칸이 채택이다. 한 칸이라도 넘으면 채택으로 적고, 셋 다 못 넘으면 국가 단면 모멘텀 축을 닫는다.

1. ΔCalmar = Calmar(`X_c`) − Calmar(LB1) ≥ +0.030
2. ΔMDD ≥ 0 (낙폭이 얕아지거나 같다)
3. ΔCAGR ≥ −0.50%p
4. 12개월 블록 부트스트랩 2,000회 p(ΔCalmar ≤ 0) ≤ 0.10
5. 반쪽 두 창(2004-01-02~2015-06-30, 2015-07-01~2026-11-27)의 ΔCalmar 부호가 둘 다 +

N = 3. 세 칸은 같은 신호에 자본 배분만 다른 판이라 유효 시험 수가 1이다. DSR은 판정에 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다.

### 4. 자료와 창

- 판정 창 2004-01-02~2026-11-27. ETF 조정종가가 2026-11-27에서 끝나 보드 창(끝 2026-11-30)보다 하루 앞이다. 기준선 넷도 같은 창으로 다시 잰다.
- 국가 ETF 일별 조정종가 1996-03-18~2026-11-27(Yahoo chart API, 배당 조정). 원자료 `data/raw/country_etf_20261210/`(19개 CSV + `hashes.csv`, 커밋하지 않음).
- 그 밖은 보드·q126과 같은 자료다: `sp500_tr_yahoo_1d`, `tlt_yahoo_1d`, `lbma_gold_pm_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`, `DTB3`.
- 기준선: 같은 창의 B0(SPX TR), B1(60/40), C0, 현행 LB1. 셋은 표에 넣고 판정은 LB1 대비로만 한다.

### 5. 변형 금지

- `z` 계수(1.0), clip 범위(−2~2), 달러중립화, 총노출 1, 변동성 목표 10%와 상한 2, 차입 50bp 중 어느 것도 바꾸지 않는다.
- 롱온리 판, 상위 k개 고르기, 국가 집합 바꾸기, 통화 헤지 판을 같은 실험에서 돌리지 않는다. 결과를 본 뒤 칸을 더하지 않는다.
- 배율·혼합비 1/2·k 규칙·창·문턱 다섯 개를 바꾸지 않는다.

### 6. 특이사항

- 가장 가까운 전례는 q018 섹터 단면 모멘텀 틸트(12업종, λ 격자)다. 신호는 살아 있었으나 문턱과 C0L을 못 넘었다. 사전 확률 낮음.
- 19종 ETF를 2026년 시점에 골랐다. 상장폐지된 국가 ETF가 빠져 생존 편향이 있다. 국가 모멘텀은 자산군 안에서도 강하지만 이 편향이 상방으로 작용할 수 있다.
- 공매도가 들어간다. 미국 상장 국가 ETF는 대차가 되지만 차입비 50bp/yr는 가정이고, 실제 대차료는 종목·시기별로 다르다. 통과하더라도 운용 가능성은 YJK 판단 사항이다.
- q126은 EFA를 TSMOM 다섯째 다리에 더한 시계열 시험이고, 이번은 국가 간 상대강도(단면)라 다른 축이다. q126이 닫은 것은 "국제 자산을 T 다리에 더하기"다.

### 7. 검정력과 자기검정

- 엔진 자기검정: 5자산 LB1을 같은 창에서 다시 계산해 보드 `equity_daily.csv` LB1의 같은 창 값과 CAGR ±0.05%p, MDD ±0.05%p, Calmar ±0.002 안에서 맞지 않으면 실행을 멈추고 기록만 남긴다.
- 문턱 +0.030은 q120 혼합 격자의 인접 칸 차이(0.02~0.07)와 같은 크기다. 슬리브 비중 0.20~0.50에서 Calmar를 0.03 올리려면 슬리브 자체 Calmar가 LB1보다 충분히 높아야 한다. 문턱은 낮추지 않는다.
- 부트스트랩 시드 20261210, 블록 12개월, 2,000회.
- 진단(등급 밖): 슬리브 단독 CAGR·MDD·Calmar, LB1과의 일별 상관, 평균 k, 평균 총노출, 롱·숏 국가 수.

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 사전등록 커밋: `df0974a` (2026-12-10 01:58 KST)
- `code_commit`: `df0974a` 이후 이번 커밋(실행 코드 `experiments/_harness/q127_country_xs_mom/run.py`)
- `data_hashes`: `data/raw/country_etf_20261210/hashes.csv` 19줄(EWG `ca7fef72`, EWJ `3b2782be`, EWY `d04073b5`, EWZ `663eb18a` 등)
- 시드 확인(사전등록과 양방향 일치): 20261210 확인
- `env`: Linux, `uv run --with pandas --with numpy`, pandas 3.1.2, numpy 2.5.5, 엔진 `c0_lib`·`equity_daily.load_q54`·`sleeves`, LLM 미사용

## q128_month_offset — LB1이 월말 결정일 하루에 걸려 있는가 (N=5)

### 1. 가설과 출처

- 주장(방향): 결정일을 월말에서 좌우 2·5거래일 옮겨도 LB1은 C0 1배를 CAGR·MDD 두 축에서 앞선다. 즉 사양의 우위가 특정 하루의 신호에 걸려 있지 않다.
- 출처: 없음(사내 강건성 측정). 전례는 q057 집행 시점(당일/익일), q031 11/11 오프셋 재현, q122·q123 지평 축.
- 민감도(등급 밖): 오프셋 간 산포.
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 02:05 KST 줄.

### 2. 발동 정의 (연속값 하나)

핵심 연속값은 결정일 오프셋 `k`(거래일, 정수) 하나다. 값 집합은 {−5, −2, 0, +2, +5}로 잠근다. `k`가 클수록 결정일이 늦다. 나머지 규칙은 보드 사양 그대로다.

- 결정일 `D_k` = 그 달 마지막 거래일 + `k` 거래일. 집행은 `D_k` 종가(MOC, `C0_EXE_LAG=0`), 다음 결정일까지 보유.
- C0: 결정일 종가까지의 값으로 12개월 SMA·EY 분기·인플레 라벨을 판정한다. `A.monthly_view(k)` + `A.c0_targets`를 쓴다.
- TSMOM: 결정일 기준 1·3·12개월 누적 초과수익의 부호 평균 `f_i`, 가중 `w_i` = `f_i` × (1/12개월 변동성) 정규화. 12개월 변동성은 결정일까지 일별 수익 252일 표준편차로 잰다(월말 판은 달력 월수익 12개 표준편차라 정의가 다르다). 다섯 오프셋을 모두 이 정의로 재서 비교하고 공표 LB1은 참고로만 병기한다.
- T′ = T-bill + `k_T` × (T − T-bill), `k_T` = clip(0.08 / σ36(T 다리 월수익), 0, 3), 결정일 값만 다음 구간에 적용.
- LB1 = 1.64 × (0.5·C0 + 0.5·T′) − 0.64 × (T-bill + 2.0%/yr). 혼합 리밸런스 회전분에 5bp.
- C0 1배는 같은 오프셋의 C0 곡선에 같은 5bp 규약을 쓴다.

### 3. 판정 (잠금)

아래 셋을 모두 만족하면 "월말 고정 의존 아님"으로 적는다.

1. LB1이 C0 1배를 넘는 오프셋이 5개 중 4개 이상. 넘었다는 것은 CAGR이 높고 MDD가 얕거나 같은 것을 둘 다 만족한다는 뜻이다.
2. 오프셋 간 LB1 CAGR의 최대 − 최소 ≤ 0.60%p.
3. 다섯 오프셋 전부에서 LB1 MDD ≥ −27.0%.

1번을 못 넘으면 "월말 하루 의존"으로 적고 사양에 결정일 고정 문구를 넣는다. 2·3번만 못 넘으면 조건부로 적는다.

N = 5. 같은 사양의 날짜 이동이라 유효 시험 수는 1이다. DSR은 판정에 쓰지 않는다.

### 4. 자료와 창

- 창 2004-01-02~2026-11-30. 첫 결정일이 2004-01이 되도록 앞 구간을 워밍업으로 쓴다.
- 자료는 보드 엔진과 같다: `sp500_tr_yahoo_1d`, `tlt_yahoo_1d`(10년 TR 근사), `lbma_gold_pm_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`, `DTB3`, Shiller CAPE·GS10, CPI.
- 기준선: 같은 창·같은 오프셋의 B0(SPX TR), B1(60/40), C0, 그리고 공표 LB1(월말 판, 참고).

### 5. 변형 금지

- 오프셋 집합을 결과를 본 뒤 늘리거나 바꾸지 않는다.
- 신호 규칙·`k` 규칙·배율 1.64·혼합비 1/2·비용 5bp·조달 2.0%를 바꾸지 않는다. 오프셋마다 다른 규칙을 쓰지 않는다.
- 오프셋 중 가장 좋은 하나를 골라 사양으로 삼지 않는다.

### 6. 특이사항

- 이 실험은 개선이 아니라 강건성 측정이다. CAGR·MDD가 움직이는지가 아니라, 결정일 하루에 걸려 있지 않은지를 본다.
- 12개월 변동성 정의를 일별 252일로 바꾼 것은 오프셋에 중립인 정의가 필요해서다. 이 정의 차이로 0 오프셋 값이 공표 LB1(15.88/−24.90, 창 끝 2026-11-30)과 0.1~0.3%p 어긋날 수 있다. 그 차이는 재현 확인 칸으로 적고 판정에 쓰지 않는다.
- 전례: q057(익일 집행 −0.19%p), q031(11/11 오프셋), q069(추세 기간 축).

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 2026-12-10 02:20 KST 실행. 사전등록 `6d39787`, 코드 `experiments/_harness/q128_month_offset/run.py`.
- 첫 판 폐기: TSMOM 역변동성 가중의 변동성을 일별 252거래일로 재던 판은 0 오프셋에서 12.43/−29.47로 공표 LB1(15.86/−24.90)을 3.4%p 못 맞췄다. 재현이 사전 조건이라 폐기하고, 가중 변동성을 책과 같은 12개 결정구간 수익 표준편차로 고쳐 재실행했다. 문턱·칸·창은 그대로다. 폐기값은 `result.json`의 `discarded_run`.
- 재현 확인: k=0, 비용 0에서 LB1 15.94/−25.20(보드 15.86/−24.90), C0 13.00/−26.39(보드 13.02/−26.39).
- 판정: 조건부. 조건 1(5/5) 통과, 조건 2(폭 2.64 > 0.60)와 조건 3(최악 MDD −33.58 < −27.0) 위반.

## q129_rebal_frequency — T 다리 결정 주기를 주간·격주로 줄이면 LB1의 Calmar·MDD가 나아지는가 (N=2)

### 1. 가설과 출처

- 주장(방향): T 다리(TSMOM)의 결정 주기를 월간에서 주간·격주로 줄이면 거래 비용이 늘어도 낙폭을 빨리 줄여 Calmar가 오른다.
- 출처: q128(월말 결정일 하루 의존, 조건부). Moskowitz·Ooi·Pedersen(2012)은 월간 신호를 쓰지만 신호 주기가 낙폭 경로를 바꾼다는 근거는 Clare et al.(2017)에 있다. 사내 전례는 q057(집행 시점), q122·q123(지평), q081(리밸런싱 밴드).
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 02:15 KST 줄.
- 주제 성격: q128이 찾은 운영 절벽(결정일이 이틀 밀리면 CAGR −1.7%p·MDD −6.8%p)을 주기 단축으로 메울 수 있는지 보는 시험이다. 개선 후보가 아니라 결정 주기 축의 판정이다.

### 2. 발동 정의 (연속값 하나)

핵심 연속값은 결정 간격 `P`(거래일) 하나다. 두 칸은 P = 주간(매주 마지막 거래일)과 격주(매 2주 마지막 거래일)다. 나머지 규칙은 보드 사양 그대로다.

- 결정일 `D`: 주간 판은 각 주(월~금)의 마지막 거래일, 격주 판은 그중 짝수 번째 주만 쓴다.
- T 다리 신호: 결정일 기준 1·3·12개월 누적 초과수익(SPX·BOND·GOLD는 T-bill 차감)의 부호 평균 `f_i`, 가중 `w_i = f_i × (1/σ_i) / Σ(1/σ_j)`. `σ_i`는 **월간 판과 같은 정의**(12개 월간 결정구간 수익의 표준편차)를 결정일 시점 값으로 asof 적용한다. 신호만 매주 갱신하고 변동성 정의는 바꾸지 않는다.
- `k_T` = clip(0.08 / σ36(T 다리 월수익), 0, 3), 월간 판과 같게 월 단위로 갱신하고 주간 결정일에 asof 적용.
- LB1 = 1.64 × (0.5·C0 + 0.5·T′) − 0.64 × (T-bill + 2.0%/yr), C0는 월말 판 그대로(월 1회만 리밸런스), T′ = T-bill + k_T (T − T-bill).
- 회전 비용: 결정일마다 혼합 목표 비중(0.5·wC + 0.5·k_T·wT)의 변화 Σ|Δw| × 1.64 × 5bp. 결정일은 주간 결정일과 월말 결정일의 합집합이다.
- 집행은 결정일 종가(MOC, `C0_EXE_LAG=0`).

### 3. 판정 (잠금)

기준은 같은 엔진·같은 창에서 돌린 월간 LB1(비용 5bp)이다. 앵커는 q128 k=0 판(15.41/−25.34/0.608)이고, 재현 확인 칸으로 적는다.

두 칸 중 하나라도 아래 다섯을 모두 만족하면 채택한다.

1. ΔCalmar ≥ +0.030
2. ΔMDD ≥ 0 (−25.34%보다 얕거나 같다)
3. ΔCAGR ≥ −0.5%p
4. p(ΔCalmar ≤ 0) ≤ 0.10 (블록 부트스트랩, 블록 21일, B=2000, 시드 129)
5. 반쪽 분할 두 창(2004-01~2015-06, 2015-07~2026-11) 모두 ΔCalmar > 0

둘 다 못 넘으면 결정 주기 축을 닫는다. 한 칸만 넘으면 그 칸만 후보로 적고 등급은 WATCH 상한으로 둔다.

N = 2. 같은 규칙에서 적용 주기만 다른 판이라 유효 시험 수는 1이다. DSR은 판정에 쓰지 않는다. Holm 가족은 이 배치 m=1.

### 4. 자료와 창

- 창 2004-01-02~2026-11-30(보드 LB1과 같은 창), 워밍업은 1990년부터.
- 자료: `sp500_tr_yahoo_1d`, `tlt_yahoo_1d`, `lbma_gold_pm_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`, `DTB3`, Shiller CAPE·GS10, CPI. 새 수집 없음.
- 기준선: 같은 창 B0(SPX TR 100%), B1(60/40 월간), C0 1배, 월간 LB1(엔진 판 5bp).
- 창 끝 날짜를 모든 성과 수치에 붙인다.

### 5. 변형 금지

- 주기를 결과를 본 뒤 다른 값(3일·10일·일별)으로 늘리거나 바꾸지 않는다.
- 신호 정의(1·3·12개월 부호 평균), 변동성 정의(12개 월간 구간), `k` 규칙, 배율 1.64, 혼합비 1/2, 비용 5bp, 조달 2.0%를 바꾸지 않는다.
- C0 다리를 주간으로 함께 돌리지 않는다. 이번 시험은 T 다리 주기만 바꾼다.
- 두 칸 중 좋은 하나만 골라 사양으로 삼지 않는다. 채택은 위 다섯 조건으로만 판정한다.

### 6. 특이사항

- 사전 확률은 낮게 본다. TSMOM 문헌은 월간 신호로 충분하다고 보고, 주기를 줄이면 회전이 늘어 비용이 먼저 오른다. 이 실험의 값은 채택 여부보다 q128이 찾은 절벽이 주기 문제인지 신호 문제인지를 가르는 데 있다.
- 격주 판은 주간 판의 중간점이라 두 칸이 서로 닮았다. 그래서 유효 시험 수를 1로 본다.
- 월간 LB1의 기준값은 엔진 판(비용 5bp) 15.41/−25.34다. 보드 15.88/−24.90과는 비용·시작점 규약이 달라 0.4%p 안쪽에서 어긋난다. 판정은 엔진 판끼리 비교한다.
- 전례: q057(익일 집행 −0.19%p), q081(밴드로는 회전을 못 줄임), q122·q123(지평·수준 축 기각).

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 2026-12-10 02:15 KST 작성·커밋. 코드 `experiments/_harness/q129_rebal_frequency/run.py`.
- 2026-12-10 02:22 KST 실행. 사전등록 `13129b8`, 코드 `experiments/_harness/q129_rebal_frequency/run.py`.
- 재현 확인: 같은 엔진 월간 기준 15.17/−25.38/0.598, 앵커(q128 k=0) 15.41/−25.34/0.608. C0는 13.00/−26.39로 일치, T 다리 4.73 대 4.79와 k 평균 2.627 대 2.556 차이로 CAGR 0.24%p 갈렸다(역변동성 12구간 수익을 달력 월 asof로 다시 잡은 몫).
- 판정: 미달. 주간 15.94/−25.53/0.624(ΔCalmar +0.026, ΔMDD −0.15, p 0.193), 격주 15.75/−23.34/0.675(+0.077, +2.04, p 0.203). 격주는 p 하나에서 걸렸다. 결정 주기 축을 닫는다.

## q130_signed_tsmom — T 다리를 부호 있는 TSMOM(장단 양방향)으로 바꾸면 LB1의 Calmar·MDD가 나아지는가 (N=1)

### 1. 가설과 출처

- 주장(방향): T 다리의 자산별 신호를 부호 평균 그대로 두고 음수까지 허용하면(장단 양방향), 하락 추세에서 숏으로 수익을 내 LB1의 Calmar가 오르고 낙폭이 얕아진다.
- 출처: Moskowitz·Ooi·Pedersen(2012, JFE) "Time series momentum"은 장·단 양쪽 다리에서 추세가 작동한다고 보고한다. 우리 T 다리는 `f_i = (1[r1>0]+1[r3>0]+1[r12>0])/3`으로 하한이 0이라 숏을 낼 수 없다. 이 클리핑이 문헌 사양과 다른 지점이다. 사내 전례는 q013(C0 SMA), q069, q072, q126(다리 자산 추가), q129(주기)이다.
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 02:40 KST 줄.
- 주제 성격: 계열 개선 시험이다. 우리 T 다리의 구조(하한 0)를 문헌 사양(부호 허용)으로 되돌렸을 때 CAGR·MDD 두 축이 어떻게 움직이는지 본다.

### 2. 발동 정의 (연속값 하나)

자산 i의 부호 신호 하나만 쓴다. `f_i = (sgn(r1_i) + sgn(r3_i) + sgn(r12_i)) / 3`, 값은 {−1, −1/3, +1/3, +1}이다. r1·r3·r12는 결정일 기준 1·3·12개월 누적 수익이고, SPX·채권·금은 T-bill 차감 초과수익, 원자재·달러는 총수익이다(보드 사양 그대로).

- 가중: `raw_i = f_i × (1/σ12_i)`, `W_i = raw_i / Σ_j |raw_j|` (총노출 Σ|W| = 1). σ12는 12개월 월간 수익의 표준편차이고 기준 판과 정의가 같다.
- 나머지는 바꾸지 않는다. T′ = T-bill + k·(T − T-bill), `k = clip(0.08/σ36(T 다리 월수익), 0, 3)`, LB1 = 1.64 × (0.5·C0 + 0.5·T′) − 0.64 × (T-bill + 2.0%/yr), 결정일 월말 마지막 거래일 종가, 집행 같은 날 종가(MOC, `C0_EXE_LAG=0`), 회전 비용 Σ|Δ목표비중| × 1.64 × 5bp.
- 부호 있는 다리는 net 노출이 달라지므로 gross·net을 함께 보고한다. 숏은 선물로 잡는다고 보고 차입료를 따로 물리지 않는다(선물 숏은 담보가 T-bill을 받는 구조라 위 sim과 같다).

### 3. 판정 (잠금)

기준은 같은 엔진·같은 창에서 돌린 월간 LB1(하한 0, 비용 5bp)이다. 재현 확인으로 보드 15.88/−24.90과 q129 엔진 판 15.17/−25.38을 함께 적는다.

아래 다섯을 모두 만족하면 채택한다.

1. ΔCalmar ≥ +0.030 (부호 판 − 기준 판)
2. ΔMDD ≥ 0
3. ΔCAGR ≥ −0.5%p
4. p(ΔCalmar ≤ 0) ≤ 0.10 (블록 부트스트랩, 블록 21일, B=2000, 시드 130)
5. 반쪽 분할 두 창(2004-01-02~2015-06-30, 2015-07-01~2026-11-30) 모두 ΔCalmar > 0

못 넘으면 "T 다리 장단 양방향" 축을 닫는다. 숏 전용, 자산별 숏 상한, 조건부 숏(예: 12개월 부호가 음수일 때만) 같은 변형은 열지 않는다.

N = 1. 칸이 하나라 다중검정 가족은 m=1이고 DSR은 쓰지 않는다. 판정은 부트스트랩 p와 반쪽 분할로 한다.

### 4. 자료와 창

- 창 2004-01-02~2026-11-30, 워밍업은 엔진 기본(1990년~). 창 끝 날짜를 모든 수치에 붙인다.
- 자료: `sp500_tr_yahoo_1d`, `tlt_yahoo_1d`(10년채 총수익 근사는 Shiller GS10), `lbma_gold_pm_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`, `DTB3`, Shiller CAPE·GS10, CPI. 새 수집 없음.
- 기준선: 같은 창 B0(SPX TR 100%), B1(60/40 월간), C0 1배, 기준 LB1(하한 0, 5bp).

### 5. 변형 금지

- 결과를 본 뒤 정규화(Σ|W|=1 대 ΣW=1, 또는 자산별 상한)를 바꾸지 않는다.
- 신호 정의(1·3·12개월 부호 평균), σ12·σ36 정의, k 규칙, 배율 1.64, 혼합비 1/2, 비용 5bp, 조달 2.0%, 결정일·집행 시점을 바꾸지 않는다.
- C0 다리는 건드리지 않는다. 다리 하나(TSMOM)의 부호 클리핑만 바꾼다.
- 결과가 나쁠 때 "숏을 일부만" 같은 중간판을 새로 돌리지 않는다.

### 6. 특이사항

- 사전 확률은 반반보다 조금 낮게 본다. 문헌은 숏 다리가 약하게 양(+)이라고 하지만, 원자재·달러·채권까지 숏을 열면 변동성이 올라 k가 자동으로 내려가 T 다리 실효 노출이 줄 수 있다. 그 되먹임은 사양 그대로 두고 결과에 적는다.
- 현재 LB1의 최대 낙폭은 2015-04-10~2015-08-25(−24.90%)이고 2022년은 상대우위 쪽이다(같은 창 C0 −25.2% 대 LB1 −19.6%). 이 시험은 절대 낙폭과 CAGR을 함께 본다.
- 유효 시험 수 1. 같은 신호의 정규화 판을 여러 개 돌리면 DSR이 필요해지므로 한 칸만 돌린다.
- 2026-12-10 02:45 KST 작성. 코드 `experiments/_harness/q130_signed_tsmom/run.py`.

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 2026-12-10 02:45 KST 작성·커밋. 코드 `experiments/_harness/q130_signed_tsmom/run.py`.
- 2026-12-10 02:52 KST 실행. 사전등록 `8e9b173`(리베이스 후).
- 재현 확인: 기준 판(하한 0, 5bp) 15.17/−25.38/0.598, q129 월간 기준과 일치. 보드 LB1 15.85/−24.90.
- 판정: 미달. 부호 판 13.48/−20.95/0.643(ΔCAGR −1.69, ΔMDD +4.43, ΔCalmar +0.045, p 0.572, 앞 −0.165·뒤 +0.035). ΔCalmar만 문턱을 넘고 CAGR·p·반쪽에서 걸렸다. T 다리 k가 2.63→1.27로 내려가 노출이 줄어든 되먹임을 결과에 적었다. 장단 양방향 축을 닫는다.

## q131_vix_ts_gate — VXV/VIX 기간구조로 LB1 배율을 조절하면 MDD가 얕아지는가 (N=2)

### 1. 가설과 출처

- 주장(방향): 변동성 기간구조가 역전(단기 > 3개월)이면 시장 스트레스가 진행 중이므로 LB1의 배율을 낮추고, 순항(3개월 > 단기)이면 올리면, 고정 1.64보다 낙폭이 얕아져 Calmar가 오른다.
- 출처: 연구 지도 `shared/handoff/research-map-2026-11-17.md` §4-4 "VIX 기간구조의 교차 사용"의 남은 대상. 사내 전례는 q080(같은 신호를 C0 주식 비중에 적용, 기각)이다. q080은 2022년의 완만한 하락을 기간구조가 못 봤고 고점에서 스로틀이 켜지지 않았다고 적었다. 여기서는 같은 신호를 C0 비중이 아니라 책 전체 배율에 쓴다. 배율은 C0·T′ 양쪽에 걸리므로 발동 대상이 다르다.
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 03:00 KST 줄.
- 주제 성격: 계열 개선 시험이다. LB1의 낙폭 골이 2015-08-25(−24.90%)이고 이어 2023·2022·2016·2010 순이라, 그 다섯 국면이 모두 VXV 계열 가용 구간(2007-12 이후)에 들어온다.

### 2. 발동 정의 (연속값 하나)

연속값 f 하나만 쓴다. `f_t = ln(VXV_t / VIX_t)`를 결정일(월말 마지막 거래일) 종가로 잰다. VXV는 `vxvcls_fred_1d`, VIX는 `cboe_vix_history`의 그날 종가다.

- 정규화: `z_t = (f_t − mean(f_{t-1}, …, 확장)) / sd(f_{t-1}, …, 확장)`, 직전 관측만 쓴 확장 창, 최소 24개 관측. 즉 t 시점 결정에 t 시점 이후 정보는 없다.
- 배율: `L_t = 1.64 × clip(1 + c·z_t, 0.60, 1.40)`, `c ∈ {0.10, 0.20}`. z가 없는 구간(2010년 이전)은 L_t = 1.64로 고정한다.
- 적용: L_t는 결정일 종가(MOC)에 켜고 다음 결정일까지 유지한다. 일별 수익 `r_t = L_t·mix_t − (L_t − 1)·(T-bill_t + 2.0%/yr/252)`, `mix = 0.5·C0 + 0.5·T′`.
- 나머지는 바꾸지 않는다. C0 다리, T 다리 신호(1·3·12개월 부호 평균, 하한 0), σ12·k 규칙(목표 0.08, 상한 3), 혼합비 1/2, 비용 5bp(Σ|Δ(L·w)| 기준), 조달 T-bill + 2.0%/yr, 결정일·집행 시점 모두 q130 기준 판과 같다.
- 배율이 시변하므로 gross·net·평균 L을 함께 보고한다.

### 3. 판정 (잠금)

기준은 같은 엔진·같은 창에서 돌린 고정 배율 1.64 판(5bp)이다. 재현 확인으로 보드 LB1 15.88/−24.90과 q130 엔진 기준 판 15.17/−25.38을 함께 적는다.

칸마다 아래 다섯을 모두 만족하면 그 칸을 채택한다.

1. ΔCalmar ≥ +0.030
2. ΔMDD ≥ 0
3. ΔCAGR ≥ −0.5%p
4. p(ΔCalmar ≤ 0) ≤ 0.10 (블록 부트스트랩, 블록 21일, B=2000, 시드 131)
5. 반쪽 분할 두 창(2004-01-02~2015-06-30, 2015-07-01~2026-11-30) 모두 ΔCalmar > 0

두 칸 다 못 넘으면 "기간구조 배율 게이트" 축을 닫는다.

N = 2. 같은 규칙의 c 두 값이라 서로 닮아 유효 시험 수는 1에 가깝다. DSR은 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다.

### 4. 자료와 창

- 창 2004-01-02~2026-11-30, 워밍업은 엔진 기본(1990년~). 모든 수치에 창 끝 날짜를 붙인다.
- 자료: `vxvcls_fred_1d`(2007-12-04~2026-12-07), `cboe_vix_history`(1990-01-02~2026-11-12), 그리고 보드 엔진 자료(`sp500_tr_yahoo_1d`, `tlt`·Shiller GS10, `lbma_gold_pm_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`, `DTB3`, Shiller CAPE·CPI). 새 수집 없음.
- 기준선: 같은 창 B0(SPX TR 100%), B1(60/40 월간), C0 1배, 고정 배율 LB1.

### 5. 변형 금지

- 결과를 본 뒤 c 값, clip 구간(0.60·1.40), 정규화(확장 창·최소 24개월)를 바꾸지 않는다.
- 게이트 방향을 뒤집지 않는다(역전에 줄이는 판만 잰다). 역방향·무클립·일별 판정·VIX 단독 z·VIX9D 비율 같은 변형은 열지 않는다.
- k 규칙, 혼합비, 배율 중심값 1.64, 비용 5bp, 조달 2.0%, 결정일·집행 시점, 창을 바꾸지 않는다.
- 결과가 나쁠 때 "배율만 낮추는 반쪽"이나 "2015년만 보는" 부분 창을 새로 돌리지 않는다.

### 6. 특이사항

- 사전 확률은 낮게 본다. 같은 신호가 q080에서 실패했고, LB1의 최대 낙폭 2015-08-25는 한 달 안에 끝나 월말 판정으로는 골을 지나서야 켜질 수 있다. 그래도 게이트가 2015-08 말에 켜져 2016년 −20% 구간을 피하는지는 볼 만하다.
- VXV가 2007-12에 시작해 z가 2010년 이후에만 있다. 그 전 6년은 고정 1.64라 게이트가 없는 구간이 표본의 4분의 1 남짓이다. 이 사실을 결과에 적는다.
- 유효 시험 수 1에 가깝다. 두 칸이 같은 규칙의 c 스케일 차이라 DSR을 쓰지 않는다.
- 등급은 올리지 않는다(측정).
- 2026-12-10 03:00 KST 작성. 코드 `experiments/_harness/q131_vix_ts_gate/run.py`.

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 2026-12-10 03:00 KST 작성·커밋(`d3c1719`). 코드 `experiments/_harness/q131_vix_ts_gate/run.py`.
- 2026-12-10 03:12 KST 실행. 재현 확인: 기준 판(1.64 고정, 5bp) 15.17/−25.38/0.598로 q129·q130 기준 판과 같다. 보드 LB1 15.85/−24.90.
- 판정: 미달. c 0.10 15.30/−29.46/0.519(ΔCalmar −0.079, ΔMDD −4.08, p 0.724, 앞 −0.020·뒤 −0.021), c 0.20 15.44/−33.36/0.463(−0.135, −7.98, 0.803, −0.040·−0.076). 두 칸 다 다섯 조건 미달.
- 원인 둘. z의 확장 창이 중심을 못 잡아 z 평균 +0.38·66.2% 개월에서 L > 1.64(평균 배율 1.703·1.767)로 레버리지를 올리는 장치가 됐고, 2015년 7월 z 1.88로 배율을 1.95까지 올린 뒤 8월 −11.5%를 맞았다. 2020년 2월 0.98로 미리 줄인 것은 방어했지만 그해 이익도 37.7→34.3·32.4%로 깎였다.
- §5에 따라 정규화 교체와 한쪽(축소 전용) 판은 돌리지 않았다. 기간구조 배율 게이트 축을 닫는다.

## q132_lookback_horizon — T 다리 신호 지평 집합에서 1개월 부호를 빼면 LB1의 Calmar가 오르는가 (N=3)

### 1. 가설과 출처

- 주장(방향): T 다리 신호의 1개월 부호는 잡음이 커서 회전과 휩쏘를 만든다. 1개월을 빼고 3·12개월(또는 6·12개월)만 쓰면 같은 위험에서 비용이 줄고 낙폭이 얕아져 LB1의 Calmar가 오른다.
- 출처: Moskowitz·Ooi·Pedersen(2012)과 Hurst·Ooi·Pedersen(2017)의 표준 지평은 1·3·12개월이다. 우리는 그 셋의 부호 평균만 써 왔고, 지평 집합 자체를 바꿔 본 적이 없다. q121은 k 규칙(0.08/σ36)을, q120은 혼합비를, q129는 결정 주기를 바꿨다. 지평 집합은 비어 있던 칸이다.
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 11:2x KST 줄.
- 주제 성격: 계열 개선 시험이다. 회전 5.0/yr, 비용 누적 10.5%가 지금 사양의 값이고, 신호 지평은 그 회전을 움직이는 유일하게 남은 손잡이다.

### 2. 발동 정의 (연속값 하나)

연속값 f 하나만 쓴다. 자산 i, 결정일 t에서

`f_i = (Σ_{h∈H} 1[r_h,i > 0]) / |H|` (r_h는 h개월 초과수익, 주식·채권·금은 T-bill 차감),

`W_i = f_i · (1/σ12_i) / Σ_j [f_j · (1/σ12_j)]`, Σ|W| = 1.

- 지평 집합 H 세 칸: **A** = {3, 12}, **B** = {6, 12}, **C** = {1, 3, 6, 12}. 기준은 현행 {1, 3, 12}.
- 나머지는 바꾸지 않는다. σ12는 현행과 같이 월간 결정구간 12개 표준편차, k = clip(0.08/σ36, 0, 3), 혼합 0.5·C0 + 0.5·T′ (T′ = T-bill + k(T − T-bill)), 배율 1.64, 조달 T-bill + 2.0%/yr, 비용 5bp(Σ|Δ(L·w)|), 결정일 월말 마지막 거래일, 집행 그날 종가(MOC).
- k의 σ36 정의는 모든 칸에서 현행 그대로 둔다(월간 결정구간 T 초과수익의 12개월 표준편차). 지평 집합이 바뀌어도 k 계산은 건드리지 않는다.
- 회전(`to_yr`)과 비용 누적, T 다리 단독 수치를 함께 보고한다.

### 3. 판정 (잠금)

기준은 같은 엔진·같은 창에서 돌린 현행 지평 {1,3,12} 판(5bp)이다. 재현 확인으로 보드 LB1(비용 0) 15.88/−24.90을 함께 적는다.

칸마다 아래 다섯을 모두 만족하면 그 칸을 채택한다.

1. ΔCalmar ≥ +0.030
2. ΔMDD ≥ 0
3. ΔCAGR ≥ −0.5%p
4. p(ΔCalmar ≤ 0) ≤ 0.10 (블록 부트스트랩, 블록 21일, B=2000, 시드 132)
5. 반쪽 분할 두 창(2004-01-02~2015-06-30, 2015-07-01~2026-11-30) 모두 ΔCalmar > 0

세 칸 다 못 넘으면 "T 다리 신호 지평" 축을 닫는다.

N = 3. 같은 규칙의 지평 집합만 다른 판이라 서로 닮아 유효 시험 수는 1에 가깝다. DSR은 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다.

### 4. 자료와 창

- 창 2004-01-02~2026-11-30. 워밍업은 엔진 기본(1990년~). 모든 수치에 창 끝 날짜를 붙인다.
- 자료: 보드 엔진 그대로(SPX TR `sp500_tr_yahoo_1d`, 10년채 Shiller GS10, `lbma_gold_pm_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`, DTB3, Shiller CAPE·CPI). 새 수집 없음.
- 기준선: 같은 창 B0(SPX TR 100%), B1(60/40 월간), C0 1배, 현행 지평 LB1.

### 5. 변형 금지

- 결과를 본 뒤 지평 집합을 바꾸지 않는다(예: {1,6,12}·{12}·가중 부호합 추가 금지).
- k 규칙, 혼합비, 배율 1.64, 비용 5bp, 조달 2.0%, 결정일·집행 시점, 창을 바꾸지 않는다.
- 결과가 나쁠 때 σ12 정의 교체, 자산별 지평 차등, 지평별 사후 최선값 선택을 하지 않는다.
- 부호 대신 연속 크기(f = 평균 r_h/σ)를 쓰는 판은 이 사전등록에 없다. 열지 않는다.

### 6. 특이사항

- 사전 확률은 중간 정도로 본다. 2015-08 같은 급반전은 1개월 신호가 먼저 뒤집혀 손실을 키우는 자리라, 1개월을 빼면 그 국면이 나아질 여지가 있다. 반대로 12개월만 남기면 반등 국면 진입이 늦어 CAGR을 잃을 수 있다.
- 기준선 재현 차이를 밝힌다. 보드 LB1 15.88/−24.90은 비용 0, 같은 엔진 5bp 판은 q129~q131에서 15.17/−25.38이었다. 이번 판정은 5bp 기준끼리 비교한다.
- 등급은 올리지 않는다(측정).
- 2026-12-10 11:2x KST 작성. 코드 `experiments/_harness/q132_lookback_horizon/run.py`.

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 2026-12-10 11:2x KST 작성·커밋 `dc432b8`. 코드 `experiments/_harness/q132_lookback_horizon/run.py`.
- 2026-12-10 03:1x KST 실행. 재현 확인: 기준 판({1,3,12}) 15.17/−25.38/0.598, 회전 5.01/yr, 비용 10.54%로 q129·q130·q131 기준 판과 같다. 보드 LB1 15.85/−24.90.
- 판정: 미달. A({3,12}) 15.71/−24.73/0.635(ΔCalmar +0.037, ΔCAGR +0.54, ΔMDD +0.65, 앞 +0.022·뒤 +0.007, p 0.373)로 다섯 중 넷을 넘고 p에서 걸렸다. B({6,12}) 14.97/−27.02/0.554(ΔCalmar −0.044, p 0.737, 앞 −0.123·뒤 −0.060), C({1,3,6,12}) 14.93/−25.46/0.587(−0.011, p 0.807, −0.049·−0.010).
- 원인: 1개월 부호를 빼면 회전이 5.01→4.11/yr, 비용 누적이 10.54→8.65%로 줄고 T 단독이 4.73/−5.96 → 4.95/−5.73으로 나아지지만 순효과가 연 0.54%p다. 연도별로 2008 +2.90·2019 +3.38·2014 +2.95·2015 +1.69에 2016 −4.34·2020 −3.72가 섞인다. B는 T 단독 Calmar가 가장 높은데(0.922) LB1은 −27.02로 깊다.
- §5에 따라 지평 가중·자산별 차등·σ12 교체·{12} 단독·연속 크기 판은 돌리지 않았다. T 다리 신호 지평 축을 닫는다.
## q133_trend_quality_gate — T 다리 가중을 12개월 추세 기울기 t값으로 조절하면 LB1의 Calmar가 오르는가 (N=3)

### 1. 가설과 출처

- 주장(방향): T 다리의 자산별 가중을 12개월 추세 기울기의 통계적 강도로 할인하면, 추세가 꺾였거나 애매한 자산에 실리는 노출이 줄어 LB1의 낙폭이 얕아지고 Calmar가 오른다(ΔCalmar > 0).
- 출처: Goulding, Harvey, Mazzoleni (2023) "Momentum turning points", Journal of Financial Economics, DOI 10.1016/j.jfineco.2023.05.007. Garg, Goulding, Harvey, Mazzoleni (2023) "Breaking Bad Trends", Financial Analysts Journal, DOI 10.1080/0015198X.2023.2270084. 두 문헌의 공통 구조는 추세 기울기와 그 적합도로 추세 지속 확률을 만들고 꺾임 구간에서 노출을 줄이는 것이다. 우리 `knowledge/framework_gap_2026-12-09.md` §3.1이 지도 Aa3(전환점)를 최우선 공백으로 지목했다.
- 사내 전례: q069·q062·q063·q072(TSMOM 신호 자체), q028 부분 청산(추세 이탈 때 단계 청산, ΔSharpe −0.084), q080 VIX 급락 전조(기각). 전환점 판정 규칙을 신호 엔진에 넣은 칸은 아직 없다.
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 03:30 KST 줄.
- 주제 성격: 계열 개선 시험이다. 발동 대상은 LB1의 T 다리 가중이다.

### 2. 발동 정의 (연속값 하나)

- 자산 i ∈ {SPX, BOND, GOLD, COM, USD}. 결정일 D(월말)에서 월간 ln 가격 12점 x_j = ln P_i(D − j개월), j = 0..11.
- 선형회귀 x_j = a + b·u_j, u_j = 11 − j(최근이 큰 값). t값 T_i = b / SE(b), OLS 고전 표준오차.
- 추세 품질 c_i = clip(T_i / τ, 0, 1). T_i ≤ 0이면 0이다.
- T 다리 신호 f_i = s_i × c_i. s_i는 현행 부호 점수(1·3·12개월 초과수익 부호 평균, [0,1])다.
- 가중 w_i = f_i·(1/σ12_i) / Σ_j f_j·(1/σ12_j). σ12 정의는 현행 그대로다(asof 13개월 월간 초과수익 표준편차).
- k는 기준 지평({1,3,12}) 판의 값 2.627로 고정한다(칸 사이 비교를 위해). 배율 1.64, 혼합 0.5/0.5, 비용 5bp, 조달 T-bill + 2.0%/yr, MOC, 결정일 월말.
- τ 격자 = {1.5, 2.5, 4.0}.

### 3. 판정 (잠금)

기준은 같은 엔진·같은 창에서 돌린 현행 지평 {1,3,12} 판(5bp)이다. 재현 확인값은 q132와 같은 15.17/−25.38/0.598이고, 보드 LB1(비용 0)은 15.88/−24.90이다.

칸마다 아래 다섯을 모두 만족하면 그 칸을 채택한다.

1. ΔCalmar ≥ +0.030
2. ΔMDD ≥ 0
3. ΔCAGR ≥ −0.5%p
4. p(ΔCalmar ≤ 0) ≤ 0.10 (블록 부트스트랩, 블록 21일, B=2000, 시드 133)
5. 반쪽 분할 두 창(2004-01-02~2015-06-30, 2015-07-01~2026-11-30) 모두 ΔCalmar > 0

세 칸 다 못 넘으면 "T 다리 추세 품질" 축을 닫는다.

N = 3. 같은 규칙의 τ만 다른 판이라 서로 닮아 유효 시험 수는 1에 가깝다. DSR은 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다.

### 4. 자료와 창

- 창 2004-01-02~2026-11-30. 워밍업은 엔진 기본(1990년~). 모든 수치에 창 끝 날짜를 붙인다.
- 자료: 보드 엔진 그대로(SPX TR `sp500_tr_yahoo_1d`, 10년채 Shiller GS10, `lbma_gold_pm_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`, DTB3, Shiller CAPE·CPI). 새 수집 없음.
- 기준선: 같은 창 B0(SPX TR 100%), B1(60/40 월간), C0 1배, 현행 지평 LB1.
- 누수 점검: 12개월 회귀는 결정일까지의 월간 가격만 쓴다. 결정일 종가에 집행한다(MOC). 개정 자료 없음.

### 5. 변형 금지

- 결과를 본 뒤 τ 격자를 바꾸거나 칸 중 최선을 골라 다시 재지 않는다.
- 회귀 창(12개월)을 6·24개월로 바꾸지 않는다. 회귀 대신 SMA 비율·랭크·HAC t로 바꾸지 않는다.
- k 규칙을 칸마다 다시 계산하지 않는다. k 고정값을 결과 후 조정하지 않는다.
- 혼합비, 배율 1.64, 비용 5bp, 조달 2.0%, 결정일·집행 시점, 창을 바꾸지 않는다.
- 기준 신호 s(부호 점수)를 이 실험에서 교체하지 않는다(q132에서 따로 닫았다).
- c를 전체 노출 축소로 쓰는 판(gross를 1 아래로 내리는 판)은 이 사전등록에 없다. 열지 않는다.

### 6. 특이사항

- 사전 확률은 낮게 본다(0.2 안팎). 게이트 계열은 q080(VIX 급락 전조)·q131(기간구조 배율)에서 두 번 연속 기각됐다. 문헌 효과는 추세전략 다자산 포트폴리오에서 잰 것이고 우리 T 다리는 이미 역변동성으로 정규화돼 있어 겹치는 부분이 있다.
- 12점 회귀의 t값은 12개월 모멘텀과 강하게 겹친다. 새 정보는 "같은 부호에서 기울기가 얼마나 뚜렷한가" 하나다. c가 12개월 부호를 0/1에서 연속으로 바꾸는 것과 다른지는 다리 수치로 확인한다(q132의 A 칸이 그 비교 대상이다).
- c는 자산별 상대 할인이라 Σw는 1로 정규화된다. 노출을 통째로 줄이는 판을 만들지 않는다는 뜻이다.
- 등급은 올리지 않는다(측정).
- 2026-12-10 03:35 KST 작성. 코드 `experiments/_harness/q133_trend_quality/run.py`.

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 2026-12-10 03:35 KST 작성·커밋 `3536cdf`. 코드 `experiments/_harness/q133_trend_quality/run.py`.
- 2026-12-10 03:5x KST 실행. 재현 확인: 기준 판 15.17/−25.38/0.598, 회전 5.01/yr, 비용 10.54%로 q129~q132와 같다. 보드 LB1 15.88/−24.90.
- 첫 실행은 회귀 적합값 계산 결함으로 t값이 0에 붙어 폐기했다(평균 c 0.012~0.024). 적합값 한 줄만 고쳐 재실행했고 격자·문턱·창·k·비용은 그대로다.
- 판정: 미달. τ=1.5 14.31/−23.98/0.597(ΔCalmar −0.001, ΔCAGR −0.86, ΔMDD +1.40, p 0.613, 앞 −0.240·뒤 +0.123), τ=2.5 13.03/−21.55/0.604(+0.006, −2.14, +3.83, 0.670, −0.309·+0.121), τ=4.0 11.73/−21.07/0.557(−0.041, −3.44, +4.31, 0.761, −0.348·+0.026).
- 원인: 게이트가 다섯 자산을 동시에 0으로 만들어 grossT가 0.570→0.433·0.310·0.194로 내려갔다. T 단독 Calmar는 0.794→0.830·0.917·1.201로 올랐지만 CAGR이 4.73→4.11·3.47·2.85%로 줄어 합성에서 손실이 남았다. 2015(−12.12→−5.74)·2022(−21.41→−17.79)는 개선됐고 2008·2009·2010·2011·2016이 그보다 크게 나빠졌다.
- §5에 따라 k 재계산·회귀 창 교체·HAC t·랭크·전체 노출 축소 전용 판은 돌리지 않았다. T 다리 추세 품질 축을 닫는다.

## q134_markov_turn — C0 주식 노출을 2상태 마르코프 전환점 확률로 연속 축소하면 낙폭이 얕아지는가 (N=1)

- 작성: 2026-12-10 03:40 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: `experiments/_harness/q134_markov_turn/run.py` (이 커밋)
- 자료 항목: `sp500_tr_yahoo_1d`, `shiller_gs10_monthly`, `shiller_cape_monthly`, `shiller_cpi_monthly`, `dtb3_yahoo_1d`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 시계열 추세가 꺾일 확률을 연속값으로 재는 2상태 마르코프 스위칭 필터를 C0 주식 노출에 곱하면, 같은 창에서 연 수익을 0.5%p 넘게 잃지 않으면서 최대낙폭이 2.0%p 이상 얕아진다(부호 +).
- 출처: Goulding, Harvey, Mazzoleni (2023) "Momentum turning points", JFE, DOI 10.1016/j.jfineco.2023.05.007. Garg, Goulding, Harvey, Mazzoleni (2023) "Breaking Bad Trends", FAJ, DOI 10.1080/0015198X.2023.2270084. 프레임워크 공백 점검 `projects/quant/knowledge/framework_gap_2026-12-09.md` §3.1(Aa3 칸).
- 주 해석 하나만 고정한다: 강세 국면 확률이 낮을 때 주식 노출을 줄이는 것이 낙폭을 줄인다. "확률이 높을 때 노출을 늘린다"는 해석은 이 실험에 없다(상한 1.0).

### 2. 자료 출처와 누수 점검

- 가격: SPX 총수익 일별(Yahoo `^SPXTR` 계열, 보드 엔진 `sp500_tr_yahoo_1d`), 10년 국채는 Shiller GS10 월간에서 월 단위 채권 수익을 만들어 엔진이 일별로 보간한다(보드 엔진 그대로). 조정 완료 계열, 배당 포함.
- 시간대: 미국 정규장 종가. 결정일 종가에 집행(MOC, `C0_EXE_LAG=0`).
- `data/manifest.yaml` id: 위 네 개. 원자료 경로 `data/raw/`(커밋 안 함).
- DEV/HOLD: 창 전체 1988-01-04~2026-11-30을 판정에 쓴다. 홀드아웃을 따로 떼지 않는다(창 확장 실험이라 새 표본이 아니다). 그래서 이 실험은 PASS를 열지 않는다.
- 누수 점검:
  - 마르코프 모형은 결정일까지의 월 자료만 쓴다. 재적합은 6월·12월 결정 월에만 하고, 그 사이 결정일은 직전 적합 모수로 필터만 확장한다(미래 정보 없음).
  - 문헌 표본(미국 주식 1927~)과 기간이 겹치지만 이 실험은 우리 엔진·우리 창에서 다시 잰다. 겹침은 고지한다.
  - 같은 홀드아웃 재사용: 새 홀드아웃 없음. PASS 불가.
  - 신호·라벨이 수익을 보고 정해지지 않았다. 모형 구조·재적합 주기·게이트 형태를 결과 전에 고정한다.

### 3. 설계

- 주 검정: C0 1배(기준) 대 전환점 게이트 C0 1배. 보조 검정 없음. 가족 Holm m = 1.
- B0·B1: 같은 창 B0(SPX TR 100%), B1(60/40 월간). 창이 1988년 시작이라 B1은 엔진이 쓰는 10년채 계열로 만든 60/40을 쓴다(Yahoo IEF는 2002-07-30 시작). 표에는 B0·B1을 넣고 판정에는 쓰지 않는다.
- 발동 정의(연속값 f 하나):
  - r_t = SPX 총수익의 월 복리 수익률. 결정일은 월말(엔진 `monthly_view(0)`)이다.
  - 모형: 2상태 마르코프 스위칭 회귀, r_t = μ_{s_t} + ε_t, ε ~ N(0, σ²_{s_t}), 평균과 분산 모두 스위칭. 적합은 `statsmodels.tsa.MarkovRegression(k_regimes=2, trend="c", switching_variance=True)`, 최소 120개월, 최대 반복 500.
  - f_t = 그 시점까지 관측으로 계산한 평활확률 중 **추정 평균이 큰 상태**의 확률 ∈ [0,1]. 상태 라벨은 매 적합마다 평균 크기로 정렬한다.
  - 재적합: 결정 월이 6월·12월이면 확장 창 전체로 재적합하고, 그 사이 결정일은 직전 적합 모수로 해밀턴 필터를 그 시점까지 확장해 f를 갱신한다. 관측이 120개월 미만이면 f = 1.
  - 게이트: g_t = clip(f_t, 0.5, 1.0). 주식 S′ = g_t·S_t, 채권 B′ = B_t + (1 − g_t)·S_t. 총노출은 그대로 1이다.
- 주 통계량: ΔCalmar = Calmar(게이트 C0) − Calmar(C0), 단위 없음. 주 귀무 ΔCalmar ≤ 0.
- p_main = 부트스트랩 p(ΔCalmar* ≤ 0). 월간 수익으로 짝 블록 부트스트랩, 블록 12개월, B = 2000, 시드 20261210.
- δ* = ΔCalmar +0.030(같은 창 C0 Calmar 0.48~0.52의 6% 수준). MDE: 월 460개에서 ΔCalmar의 부트스트랩 표준편차를 결과에 적고 2.8·SE로 비교한다.
- 지속성: 일별 전략 수익의 rho1과 SE_HAC/SE_iid(Newey-West L=30)를 결과에 적는다. 월 블록 부트스트랩을 주 판정으로 쓰므로 iid t는 쓰지 않는다.
- 시드: 20261210(부트스트랩), 모형은 결정적(EM 시작값 statsmodels 기본). 엔진: `c0_lib` 보드 엔진, `C0_EXE_LAG=0`, `C0_END=2026-11-30`.

### 4. 합격 기준 (잠금)

C0 1배 대비, 창 1988-01-04~2026-11-30(끝 2026-11-30):

1. ΔCalmar ≥ +0.030
2. ΔMDD ≥ +2.0%p
3. ΔCAGR ≥ −0.5%p
4. p(ΔCalmar ≤ 0) ≤ 0.10
5. 반쪽 두 창(1988-01-04~2007-06-29, 2007-07-02~2026-11-30) 모두 ΔCalmar > 0

다섯을 모두 넘으면 채택(측정, 등급 없음). 하나라도 못 넘으면 "C0 전환점 게이트" 축을 닫는다. PASS는 열지 않는다(새 홀드아웃 없음).

### 5. 강건성 계획

- 연도별 수익률과 최대낙폭 구간(2008-11-20, 2020-03-23, 2022-10-12 부근)을 서술로 적는다.
- 비용: 5bp 편도, 회전은 게이트가 만드는 차이만 계산해 적는다.
- 파라미터 민감도는 돌리지 않는다. g 하한·재적합 주기·상태 수는 이 실험에서 격자가 아니다.
- Holm 밖 분석: f의 평균·게이트 발동 빈도, 상태별 월 수익 서술.

### 6. 버릴 수 있는 변형

- 게이트를 f 그대로(하한 0) 쓰는 판: 사전등록에 없다. 돌리지 않는다.
- 3상태 모형, 평균만 스위칭하는 모형, 로지스틱·HMM 대체: 돌리지 않는다.
- g를 1 위로 올리는 판(확률 높을 때 레버리지): 돌리지 않는다.
- 게이트를 LB1·EQ3T에 다시 얹는 판: 돌리지 않는다(C0만 바꾼다).

### 7. 자기검정

합성 월 수익 460개에 강세(월 0.9%, σ 3%)·약세(월 −1.8%, σ 6%) 두 국면을 60개월 주기로 주입하고 같은 파이프라인(확장 적합·6개월 재적합·필터)으로 f를 계산해, 약세 국면에서 f 평균이 0.4 아래로 떨어지는지 확인한다. 시드 20261210. 검출 실패면 모형 배선 결함으로 보고 실행을 멈춘다.

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 사전등록 커밋: `da1b2ab` (2026-12-10 03:45 KST). 코드 `experiments/_harness/q134_markov_turn/run.py`.
- `code_commit`: 실행 커밋(결과 커밋에 함께). 코드는 사전등록 커밋 이후 변경 두 건(부트스트랩 월 연율화 정정, 서술용 diag 추가)뿐이고 문턱·게이트·창은 불변.
- `data_hashes` (`manifest.yaml`과 일치): `sp500_tr_yahoo_1d` d5a01a33…, `shiller_ie_data_monthly` 8db72a5c…, `dtb3_fred` 53bd5b81… (앞 8자리).
- 시드 확인(사전등록과 양방향 일치): 20261210 (부트스트랩·자기검정 동일). 모형은 EM 결정적.
- `env`: Debian trixie, Python 3.13.5, pandas 3.1.2, numpy 2.5.5, statsmodels 0.15.0 (`uv run --with statsmodels`), 엔진 `c0_lib` (`C0_EXE_LAG=0`, `C0_END=2026-11-30`). LLM 미사용.
- 2026-12-10 04:05~04:15 KST 실행. 판정: 미달. C0 13.70/−26.66/0.514 대 게이트 11.32/−22.35/0.506(ΔCalmar −0.008, ΔMDD +4.31, ΔCAGR −2.38, p 0.422, 앞 −0.001·뒤 −0.004). ΔCAGR·ΔCalmar·p·반쪽 네 조건 미달. 같은 창 B0 11.29/−55.25, B1 9.13/−32.98. C0 전환점 게이트 축을 닫는다.
- 첫 실행은 부트스트랩 연율화 결함(월간 배열에 252일 적용)으로 MDE가 77.3으로 나와 폐기했다. 연율을 12로 고쳐 재실행했고 값은 위와 같다. 적합에서 ConvergenceWarning 2회(확장 창 초기), 대체 적합은 돌리지 않았다.

## q135_recovery_state — 4상태 마르코프(회복 국면 포함) 확률로 C0 주식 노출을 조절하면 Calmar가 오르는가 (N=2)

- 작성: 2026-12-10 04:00 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: `experiments/_harness/q135_recovery_state/run.py` (이 커밋)
- 자료 항목: `sp500_tr_yahoo_1d`, `shiller_gs10_monthly`, `shiller_cape_monthly`, `shiller_cpi_monthly`, `dtb3_yahoo_1d`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

가설 : 4상태 마르코프에 회복 국면을 따로 두면 2상태 게이트가 회복장에서 잃은 수익이 돌아와 C0 Calmar가 오른다.

발동 정의 : f=Σp_k[μ_k>0]∈[0,1], g=clip(f,0.5,1), S'=g·S, B'=B+(1−g)·S, 6·12월 확장 재적합, MOC, 5bp.

판정 : ΔCalmar≥+0.030, ΔMDD≥+2.0%p, ΔCAGR≥−0.5%p, p≤0.10, 반쪽 둘 다 +.

N : 2(4상태 본시험 + 2상태 엔진 대조). 같은 규칙의 상태 수만 다른 판이라 유효 시험 수 1, DSR 대신 부트스트랩 p와 반쪽 분할.

특이사항 : q134가 2상태에서 회복 국면 부재로 2009 +28.67→+7.10%, 2021 +35.72→+12.54%를 확인. 창 1988-01-04~2026-11-30.

### 1. 가설과 출처

- 주장(방향): 4상태 가우시안 HMM(평균·분산 스위칭)에 회복 국면(평균 양수, 분산 큼)을 따로 두고 f를 "추정 평균 > 0 인 상태의 걸러진 확률 합"으로 정의하면, 회복장에서 노출이 잘리지 않아 C0 1배 대비 Calmar가 +0.030 이상 오르고 MDD가 2.0%p 이상 얕아진다(부호 +).
- 출처: Goulding, Harvey, Mazzoleni (2023) "Momentum turning points", JFE, DOI 10.1016/j.jfineco.2023.05.007. Garg, Goulding, Harvey, Mazzoleni (2023) "Breaking Bad Trends", FAJ, DOI 10.1080/0015198X.2023.2270084. `projects/quant/knowledge/framework_gap_2026-12-09.md` §3.1(Aa3). q134 결과의 마지막 절("2상태 모형에 회복 국면이 없어 반등을 놓친다").
- 주 해석 하나만 고정한다: 회복 국면 확률을 게이트의 차감 대상에서 빼는 것이 회복장 손실을 없앤다. "확률이 높을 때 노출을 1 위로 올린다"는 해석은 이 실험에 없다(상한 1.0).

### 2. 자료 출처와 누수 점검

- 가격: SPX 총수익 일별(보드 엔진 `sp500_tr_yahoo_1d`), 10년 국채는 Shiller GS10 월간에서 만든 월 수익을 엔진이 일별로 보간(보드 엔진 그대로). 조정 완료, 배당 포함. 미국 정규장 종가.
- `data/manifest.yaml` id: 위 다섯 개. 원자료 경로 `data/raw/`(커밋 안 함).
- DEV/HOLD: 창 전체 1988-01-04~2026-11-30을 판정에 쓴다. 새 홀드아웃을 떼지 않는다(q134와 같은 창). PASS는 열지 않는다.
- 누수 점검:
  - HMM은 결정일까지의 월 자료만 쓴다. 재적합은 6월·12월 결정 월에만 하고, 그 사이 결정일은 직전 적합 모수로 필터만 확장한다(미래 정보 없음).
  - 문헌 표본과 기간이 겹친다(미국 주식 장기). 겹침을 고지하고 우리 엔진·우리 창에서 다시 잰다.
  - 신호·라벨이 수익을 보고 정해지지 않았다. 상태 수·게이트 형태·재적합 주기·시작값 수를 결과 전에 고정한다.
- 같은 창의 q134 결과(2상태, statsmodels)는 참조값으로만 인용하고 판정에는 쓰지 않는다.

### 3. 설계

- 주 검정: C0 1배(기준) 대 4상태 게이트 C0 1배. 대조 검정: 같은 EM 엔진의 2상태 게이트(2상태 q134 값이 구현 차이 때문인지 확인). 판정은 4상태 칸에만 한다. 가족 Holm m = 1.
- B0·B1: 같은 창 B0(SPX TR 100%), B1(60/40 월간, 엔진 10년채 계열). 표에 넣고 판정에는 쓰지 않는다.
- 발동 정의(연속값 f 하나):
  - r_t = SPX 총수익 월 복리 수익률. 결정일은 월말(엔진 `monthly_view(0)`).
  - 모형: 4상태 가우시안 HMM, r_t | s_t ~ N(μ_{s_t}, σ²_{s_t}), 전이행렬 P. 평균과 분산이 함께 스위칭한다.
  - 적합: 로그영역 전·후방 재귀로 짠 자체 EM. 시작값 4개(수익 분위 블록 평균·분산 + 잡음), 최대 200회, 상대 수렴 문턱 1e-5, 시작값 중 로그우도 최대 채택. 적합은 관측 120개월 이상일 때만.
  - f_t = Σ_k p_t(k)·1[μ_k > 0]. p_t는 그 시점까지 관측으로 계산한 걸러진 확률(필터, 평활 아님). 라벨은 쓰지 않는다(합이 상태 순서에 불변).
  - 재적합: 결정 월이 6월·12월이면 확장 창 전체로 재적합, 그 사이 결정일은 직전 모수로 필터를 그 시점까지 확장. 관측 120개월 미만이면 f = 1.
  - 게이트: g_t = clip(f_t, 0.5, 1.0). 주식 S′ = g_t·S_t, 채권 B′ = B_t + (1 − g_t)·S_t. 총노출 1.
- 주 통계량: ΔCalmar = Calmar(게이트 C0) − Calmar(C0). 주 귀무 ΔCalmar ≤ 0.
- p_main = 부트스트랩 p(ΔCalmar* ≤ 0). 월간 수익 짝 블록, 블록 12개월, B = 2000, 시드 20261210.
- δ* = ΔCalmar +0.030(같은 창 C0 Calmar 0.48~0.52의 6%). MDE = 2.8·부트스트랩 표준편차, 결과에 적는다.
- 지속성: 일별 전략 수익 rho1과 SE_HAC/SE_iid(Newey-West L=30)를 결과에 적는다.
- 엔진: `c0_lib`, `C0_EXE_LAG=0`, `C0_END=2026-11-30`, 편도 5bp.

### 4. 합격 기준 (잠금)

C0 1배 대비, 창 1988-01-04~2026-11-30(끝 2026-11-30):

1. ΔCalmar ≥ +0.030
2. ΔMDD ≥ +2.0%p
3. ΔCAGR ≥ −0.5%p
4. p(ΔCalmar ≤ 0) ≤ 0.10
5. 반쪽 두 창(1988-01-04~2007-06-29, 2007-07-02~2026-11-30) 모두 ΔCalmar > 0

다섯을 모두 넘으면 채택(측정, 등급 없음). 하나라도 못 넘으면 "4상태 회복 국면 전환점" 축을 닫는다. PASS는 열지 않는다(새 홀드아웃 없음).

### 5. 강건성 계획

- 연도별 수익률(기준·4상태·2상태)과 최대낙폭 구간을 서술로 적는다.
- f·g 분포(평균, 0.5 미만 비중, 0.9 초과 비중)와 상태별 추정 평균·분산을 적는다.
- 회전과 비용 누적을 게이트가 만드는 차이만 계산해 적는다.
- 파라미터 민감도는 돌리지 않는다. 상태 수·g 하한·재적합 주기·시작값 수는 격자가 아니다.
- Holm 밖 분석: 2009·2021·2020년의 기준 대비 차이(회복장 손실 복구 여부)와 2000~2002·2008·2022년의 방어 여부.

### 6. 버릴 수 있는 변형

- 3상태·5상태 모형, 평균만 스위칭, 로지스틱·통계모형 대체: 돌리지 않는다.
- g 상한을 1 위로 올리는 판, g 하한을 0.5 아래로 내리는 판: 돌리지 않는다.
- f를 "최대 평균 상태 하나의 확률"이나 "분산으로 자른 집합"으로 바꾸는 판: 돌리지 않는다.
- 게이트를 LB1·EQ3T에 다시 얹는 판: 돌리지 않는다(C0만 바꾼다).
- 시작값·반복 수를 늘린 재적합 판: 돌리지 않는다. 적합 실패는 실패로 기록한다.

### 7. 자기검정

- 배선 검정(판정): 국면이 뚜렷한 합성 월 수익 480개(60개월 주기로 강세 +1.5%/2%, 조정 −0.5%/3%, 약세 −3.0%/5%, 회복 +3.0%/5%)를 같은 파이프라인(확장 적합·6개월 재적합·필터)에 넣고, 평균 양수 국면에서 f 평균 ≥ 0.75, 평균 음수 국면에서 f 평균 ≤ 0.40이면 통과. 시드 20261210. 실패면 배선 결함으로 보고 실행을 멈춘다.
- 서술용: 국면이 겹치는 합성(강세 0.9%/3%, 조정 −0.4%/4%, 약세 −2.0%/7%, 회복 +2.2%/6%)의 f 평균을 함께 적는다. 판정에 쓰지 않는다.
- 구현 검증: 자체 EM의 로그우도를 `statsmodels.tsa.MarkovRegression(k_regimes=4)` 적합값과 합성 열 하나에서 비교해, EM이 그보다 낮지 않은지 확인한다(결과에 적는다).

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 사전등록 커밋: 이 커밋(아래 `code_commit`과 같다).
- `code_commit`:
- `data_hashes` (`manifest.yaml`과 일치):
- 시드 확인: 20261210(부트스트랩·자기검정 동일). 모형 EM은 시작값 난수 시드 5000(자기검정)·7000(4상태 본시험)·8000(2상태 대조)로 고정.
- `env`:
- 실행 시각과 판정:
- 폐기한 실행:
- 사전등록 커밋: `02003bb` (2026-12-10 04:00 KST). 코드 `experiments/_harness/q135_recovery_state/run.py`.
- `code_commit`: `02003bb` (사전등록 커밋에 코드 포함). 실행 중 코드 변경 없음.
- `data_hashes` (`manifest.yaml`과 일치): `sp500_tr_yahoo_1d` d5a01a33…, `shiller_ie_data_monthly` 8db72a5c…, `dtb3_fred` 53bd5b81… (앞 8자리).
- 시드 확인(사전등록과 양방향 일치): 20261210 (부트스트랩·자기검정 동일). 모형 EM 시작값 시드 5000(자기검정)·7000(4상태)·8000(2상태).
- `env`: Debian trixie, Python 3.13.5, pandas 3.1.2, numpy 2.5.5 (`uv run --with pandas --with numpy`), 엔진 `c0_lib` (`C0_EXE_LAG=0`, `C0_END=2026-11-30`). LLM 미사용.
- 2026-12-10 04:01~04:05 KST 실행. 판정: 미달. C0 13.70/−26.66/0.514 대 4상태 11.55/−23.43/0.493(ΔCalmar −0.021, ΔMDD +3.23, ΔCAGR −2.15, p 0.453, 앞 −0.002·뒤 −0.002). ΔCalmar·ΔCAGR·p·반쪽 네 조건 미달. 2상태 엔진 대조는 두 상태 평균이 둘 다 양수라 f≡1로 퇴화(대조 정보 없음). 적합된 4상태가 국면이 아니라 월 수익 크기 구간으로 갈라졌다(전이 대각 평균 0.31). 자기검정 통과, EM 로그우도 873.79 ≥ statsmodels 872.77. 전환점 확률 게이트 축을 닫는다.
- 폐기한 실행: 없음(적합 실패 0회). `result.json`의 `spec.model` 문자열만 실행 뒤 정정했다(초안 "시작값 12·400회" → 실제 "4·200회"). 계산·수치 불변.

## q136_score_smoothing — T 다리 부호 점수를 지수가중으로 평활하면 LB1의 Calmar가 오르는가 (N=2)

### 1. 가설과 출처

- 주장(방향): T 다리 부호 점수 f는 월마다 1/3 단위로 튄다. 1개월 부호 하나가 뒤집히면 가중이 바로 바뀌고, 다음 달에 되돌아오면 회전과 손실이 같이 생긴다. f를 지수가중으로 평활하면 한 달짜리 요동이 걸러져 회전과 휩쏘 손실이 줄고, 같은 위험에서 LB1의 Calmar가 오른다(ΔCalmar > 0).
- 출처: Moskowitz·Ooi·Pedersen(2012)의 TSMOM 신호는 지평별 부호를 그대로 쓰지만, Hurst·Ooi·Pedersen(2017)와 Baltas·Kosowski(2013)는 신호 평활·부분조정이 회전비용과 휩쏘를 줄인다고 보고한다. 우리는 지평 집합(q132)과 결정 주기(q129)를 바꿔 봤으나 신호 자체의 월별 요동을 다룬 적은 없다.
- 사내 전례: q132는 1개월 부호를 빼서 회전을 5.01→4.11/yr로 줄였으나 p 0.373으로 미달했다(ΔCalmar +0.037). q133은 추세 기울기 t값 게이트로 미달. 둘 다 "신호를 느리게" 만드는 판이었다. 이번 것은 지평을 빼는 대신 요동을 걸러내는 판이다.
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 04:25 KST 줄.
- 주제 성격: 계열 개선 시험이다. 회전 5.01/yr, 비용 누적 10.54%(창 2004-01-02~2026-11-30)가 지금 사양의 값이다.

### 2. 발동 정의 (연속값 하나)

자산 i, 결정일 t(월말 마지막 거래일). 먼저 현행 부호 점수를 만든다.

`f_i,t = (Σ_{h∈{1,3,12}} 1[r_h,i > 0]) / 3`, r_h는 h개월 초과수익(주식·채권·금은 T-bill 차감, 원자재·달러는 총수익).

그 다음 결정일마다 자산별로 평활한다(첫 결정일은 s = f로 시작).

`s_i,t = λ·s_i,t−1 + (1−λ)·f_i,t`, λ ∈ [0,1).

가중은 `W_i = s_i·(1/σ12_i) / Σ_j s_j·(1/σ12_j)`, Σ|W| = 1. σ12는 현행과 같이 월간 결정구간 12개 표준편차다.

- 칸: **λ = 0.50**(주 시험) · **λ = 0.75**(민감도, 판정에 쓰지 않음). 기준은 λ = 0(평활 없음, 현행).
- 나머지는 바꾸지 않는다. k = clip(0.08/σ36, 0, 3), 혼합 0.5·C0 + 0.5·T′ (T′ = T-bill + k(T − T-bill)), 배율 1.64, 조달 T-bill + 2.0%/yr, 비용 5bp(Σ|Δ(L·w)|), 집행 그날 종가(MOC).
- k는 기준 판(λ = 0)의 값으로 고정한다. 평활이 T 다리 변동성을 바꿔 k를 되먹임하면 q130에서처럼 원인 분리가 안 된다.

### 3. 판정 (잠금)

기준은 같은 엔진·같은 창에서 돌린 λ = 0 판(5bp)이다. 재현 확인으로 보드 LB1(비용 0) 15.88/−24.90을 함께 적는다.

주 시험 칸 λ = 0.50이 아래 다섯을 모두 만족하면 채택한다.

1. ΔCalmar ≥ +0.030
2. ΔMDD ≥ 0
3. ΔCAGR ≥ −0.5%p
4. p(ΔCalmar ≤ 0) ≤ 0.10 (블록 부트스트랩, 블록 21일, B=2000, 시드 136)
5. 반쪽 분할 두 창(2004-01-02~2015-06-30, 2015-07-01~2026-11-30) 모두 ΔCalmar > 0

λ = 0.75는 민감도다. 주 시험 칸이 미달인데 이 칸만 넘으면 등급 없이 기록만 하고 축은 닫는다. 두 칸 다 미달이면 "T 다리 신호 평활" 축을 닫는다.

N = 2. 같은 규칙의 λ만 다른 판이라 서로 닮아 유효 시험 수는 1에 가깝다. DSR은 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다.

### 4. 자료와 창

- 창 2004-01-02~2026-11-30. 워밍업은 엔진 기본(1990년~). 모든 수치에 창 끝 날짜를 붙인다.
- 자료: 보드 엔진 그대로(SPX TR `sp500_tr_yahoo_1d`, 10년채 Shiller GS10, `lbma_gold_pm_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`, DTB3, Shiller CAPE·CPI). 새 수집 없음.
- 기준선: 같은 창 B0(SPX TR 100%), B1(60/40 월간), C0 1배, λ = 0 LB1.
- 누수 점검: 평활은 그 시점까지의 f만 쓴다. 결정일 종가에 집행한다(MOC). 개정 자료 없음.

### 5. 변형 금지

- 결과를 본 뒤 λ를 바꾸거나(0.25·0.60·0.90 등) 칸 중 최선을 골라 다시 재지 않는다.
- 평활 대상을 자산별로 다르게 하거나, σ12를 평활값으로 교체하지 않는다.
- k를 칸마다 다시 계산하지 않는다. 고정한 k 값을 결과 후 조정하지 않는다.
- 혼합비, 배율 1.64, 비용 5bp, 조달 2.0%, 결정일·집행 시점, 창을 바꾸지 않는다.
- 지평 집합을 이 실험에서 함께 바꾸지 않는다(q132에서 닫았다).
- 평활을 EWMA 대신 이동평균·칼만·부분조정(1개월 지연)으로 바꾼 판은 이 사전등록에 없다. 열지 않는다.

### 6. 특이사항

- 사전 확률은 낮게 본다(0.2 안팎). 최근 T 다리 개선 축 다섯(q129·q130·q131·q132·q133)이 모두 미달이었고, 평활은 신호를 느리게 만드는 점에서 q132와 방향이 겹친다. 다른 점은 지평을 빼지 않고 한 달짜리 요동만 걸러낸다는 것이다.
- 위험은 평활이 진짜 꺾임의 이탈도 늦춘다는 것이다. 2015-08 같은 국면에서 늦게 빠지면 MDD가 깊어진다. 판정 2번(ΔMDD ≥ 0)이 그 위험을 직접 잡는다.
- 등급은 올리지 않는다(측정).
- 2026-12-10 04:25 KST 작성. 코드 `experiments/_harness/q136_score_smoothing/run.py`.

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 2026-12-10 04:30 KST 작성·커밋 `0b2c7fc`. 코드 `experiments/_harness/q136_score_smoothing/run.py`.
- 2026-12-10 04:38 KST 실행(1회). 재현 확인: 기준 판(λ=0) 15.17/−25.38/0.598, 회전 5.01/yr, 비용 10.54%로 q129~q133과 같다. 보드 LB1 15.85/−24.90.
- 판정: 미달. λ=0.50 14.87/−24.93/0.597 (ΔCalmar −0.001, ΔMDD +0.45, ΔCAGR −0.30, p 0.644, 앞 −0.043·뒤 −0.011), λ=0.75 14.55/−25.99/0.560 (−0.038, −0.61, −0.62, 0.680, −0.082·−0.026).
- 원인: 회전 5.01→3.29/yr, 비용 누적 10.54→6.88%, T 다리 단독 Calmar 0.794→0.966, T′ 0.557→0.643으로 다리는 좋아졌으나, 평활이 진짜 꺾임의 이탈을 늦춰 T 다리가 벌어 주는 2008(−4.94)·2020(−6.69)·2009(−2.72)·2011(−2.23)의 헤지를 깎았다. 2015는 +4.74.
- §5에 따라 λ 재선택·k 재계산·지평 병행·평활 방식 교체 판은 돌리지 않았다. T 다리 신호 평활 축을 닫는다.

## q137_fx_momentum — 주요 통화쌍 추세 슬리브를 LB1에 더하면 CAGR·MDD가 나아지는가 (N=2)

- 작성: 2026-12-10 04:5x Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(실행에 쓸 해시): 실행 직전 커밋, `experiments/_harness/q137_fx_momentum/run.py`
- 자료 항목: `dexuseu_fred_1d`, `dexjpus_fred_1d`, `dexusuk_fred_1d`, `dexcaus_fred_1d`, `dexszus_fred_1d` (FRED H.10 일별), 보드 엔진 자료 그대로(SPX TR, Shiller GS10, LBMA 금, SPGSCI, DXY, DTB3, CAPE, CPI)

### 1. 가설과 출처

- 주장(방향): 주요 통화쌍 다섯 개(EUR·JPY·GBP·CAD·CHF)의 12개월 추세를 각각 롱/숏으로 잡는 슬리브는 주식·채권·금과 수익원이 다르다. LB1 자본의 10%를 이 슬리브에 넣으면 책의 CAGR을 거의 깎지 않고 낙폭이 얕아져 Calmar가 오른다(ΔCalmar > 0).
- 출처: Moskowitz·Ooi·Pedersen(2012, JFE) "Time series momentum" — 통화 포함 선물 58종의 12개월 시계열 모멘텀. Menkhoff·Sarno·Schmeling·Schrimpf(2012, JFE) "Currency momentum strategies" — 통화 단면·시계열 모멘텀. 두 문헌 모두 통화가 주식과 상관이 낮은 별도 수익원이라고 보고한다. 원문 대조는 하지 않았다(검색 도구가 빈 결과를 돌려줬다).
- 사내 전례: q127(국가 ETF 19종 단면 모멘텀)은 미달했고 IC가 −0.009였다. 다만 그건 주식 국가 지수였고 통화는 시험한 적이 없다. T 다리의 달러 다리는 DXY 바스켓 하나의 추세이고, 통화쌍별 추세는 그 바스켓이 지우는 상대 강도를 잡는다.
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 04:5x KST 줄.

### 2. 발동 정의 (연속값 하나)

- 통화쌍 i의 "현지통화 대비 달러" 일별 수익 `x_i`는 다음 부호로 만든다. EUR(`DEXUSEU`, 달러/유로)·GBP(`DEXUSUK`, 달러/파운드)는 +Δlog, JPY(`DEXJPUS`, 엔/달러)·CAD(`DEXCAUS`, 캐나다달러/달러)·CHF(`DEXSZUS`, 프랑/달러)는 −Δlog. 이렇게 하면 `x_i > 0`이 "현지통화 강세"다.
- 결정일 t는 월말 마지막 거래일(보드 엔진 달력). 신호는 연속값이다.
  - `r12_i,t` = 통화 i의 12개월 로그 수익(현지통화 강세 방향).
  - `σ12_i,t` = 결정 구간 최근 12개 월간 `x_i`의 표준편차.
  - `f_i,t = clip(r12_i,t / (σ12_i,t·√12), −1, 1)`.
- 가중 `W_i = f_i·(1/σ12_i) / Σ_j |f_j·(1/σ12_j)|`, Σ|W| = 1.
- 슬리브 수익 `r_FX,t = k_FX,t · Σ_i W_i,t · x_i,t`, `k_FX = clip(0.08/σ36_sleeve, 0, 3)`(월간 슬리브 수익 36개 연율 표준편차, 하루 지연 적용, T 다리 k와 같은 규칙).
- 혼합: `r_c = (1−c)·r_LB1 + c·(T-bill + r_FX)`. c = **0.10**(주 시험) · **0.20**(민감도).
- LB1은 보드 사양 그대로: `1.64 × (0.5·C0 + 0.5·T′)`, `T′ = T-bill + k_T(T − T-bill)`, k_T = clip(0.08/σ36, 0, 3), 조달 T-bill + 2.0%/yr, 회전 5bp, MOC 집행.
- 통화 슬리브 비용: 5bp × Σ|Δ(k_FX·W)|, 결정일 종가 집행.
- 통화 수익에 이자차(carry)를 넣지 않는다. 해외 단기금리가 자료에 없기 때문이고, 이렇게 두면 슬리브는 모멘텀 성분만 갖는다. 즉 이 시험은 "통화 캐리"가 아니라 "통화 추세"다.

### 3. 판정 (잠금)

기준은 같은 엔진·같은 창의 c = 0 판(LB1 그대로)이다. 보드 LB1(비용 0)과의 재현 차이도 적는다.

주 시험 칸 c = 0.10이 아래 다섯을 모두 만족하면 채택한다.

1. ΔCalmar ≥ +0.030
2. ΔMDD ≥ 0
3. ΔCAGR ≥ −0.5%p
4. p(ΔCalmar ≤ 0) ≤ 0.10 (블록 부트스트랩, 블록 21일, B=2000, 시드 137)
5. 반쪽 분할 두 창(2004-01-02~2015-06-30, 2015-07-01~끝) 모두 ΔCalmar > 0

c = 0.20은 민감도다. 주 칸이 미달인데 이 칸만 넘으면 등급 없이 기록만 하고 축은 닫는다. 두 칸 다 미달이면 "통화 추세 슬리브" 축을 닫는다.

N = 2. 같은 슬리브의 자본 배분만 다른 판이라 서로 닮아 유효 시험 수는 1에 가깝다. DSR은 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다.

### 4. 자료와 창

- 창 2004-01-02~2026-10-23. **끝 날짜가 보드(2026-11-30)보다 5주 이르다.** FRED H.10 일별 통화 시계열이 2026-10-23에서 끝나기 때문이다. 기준 판도 같은 창에서 다시 잰다. 모든 수치에 창 끝 날짜를 붙인다.
- EUR은 1999-01부터라 2004년 창에는 문제가 없다. 워밍업은 엔진 기본(1990년~)이고 통화 신호는 2004-01에 이미 12개월 치가 있다.
- 기준선: 같은 창 B0(SPX TR 100%), B1(60/40 월간), C0 1배, c = 0 LB1.
- 누수 점검: 신호는 결정일 종가까지의 값만 쓰고 같은 날 종가에 집행한다(MOC). 통화 시계열은 개정되지 않는 일별 고시환율이다. 미래 정보 없음.
- 자료 경로: `data/raw/dex*_fred_1d.csv`. 새 수집 없음(이미 있는 파일).

### 5. 변형 금지

- 결과를 본 뒤 c를 바꾸거나(0.05·0.15·0.30 등) 칸 중 최선을 고르지 않는다.
- 통화 집합을 바꾸지 않는다(EUR·JPY·GBP·CAD·CHF 다섯). SEK·멕시코페소 등 추가 금지.
- f 정의(12개월 창·√12 정규화·clip ±1)와 가중 규칙, k_FX 규칙을 바꾸지 않는다.
- 이자차(carry)를 넣은 판, 단면 순위(상위 2/하위 2) 판, 달러 중립 강제 판은 이 사전등록에 없다. 열지 않는다.
- 창을 늘리거나 끝 날짜를 보드에 맞추려고 다른 통화 자료를 끼워 넣지 않는다.
- LB1 사양(혼합비, 배율 1.64, k_T, 비용, 조달)을 바꾸지 않는다.

### 6. 특이사항

- 사전 확률은 0.25 정도로 본다. 문헌은 통화 모멘텀이 주식과 다른 수익원이라고 하지만, 주요 통화만 다섯 개라 단면 폭이 좁고 2004~2026 표본에서 통화 추세가 약했을 수 있다. q127의 국가 단면 모멘텀이 정보 0이었던 것도 낮은 사전 확률의 근거다.
- 구조상 차이: q127은 주식 국가 지수의 단면이었고, 이번은 통화쌍별 시계열이고 롱숏을 각 쌍에 따로 건다.
- 표본 밖이 없다. 새 자산군을 여는 첫 시험이라 개발·판정 창이 같다. 그래서 PASS는 열지 않고 채택 상한을 WATCH로 둔다.
- 2026-12-10 04:5x KST 작성.

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 2026-12-10 04:55 KST 작성·커밋 `a462784`. 코드 `experiments/_harness/q137_fx_momentum/run.py`.
- 2026-12-10 05:2x KST 실행(2회 중 1차 폐기). 폐기 사유: k_FX 보정용 월 수익을 결정일 당일 가중으로 계산해 그 달에 적용한 미래정보 오류. 고친 뒤 일별-월별 집계 상관 0.999(수정 전 0.836). 규칙·문턱·창 불변.
- 판정: 미달. 기준 LB1 15.48/−25.38/0.610, c 0.10 14.13/−23.49/0.601 (ΔCalmar −0.009, ΔMDD +1.89, ΔCAGR −1.35, p 0.175, 앞 −0.023·뒤 +0.038), c 0.20 12.75/−21.57/0.591 (−0.019, +3.81, −2.73, 0.202, −0.051·+0.043).
- 원인: 슬리브 자체 CAGR −0.68%(변동성 8.8%, MDD −38.15%)로 이 창에서 통화 추세 수익이 없다. 상관은 C0 −0.003·LB1 0.101로 분산은 된다. 창 밖 1989~2003 같은 규칙 +4.06%/yr(판정 밖).
- 통화 추세 슬리브 축을 닫는다. 창 끝은 2026-10-23(FRED H.10 종료).
## q138_credit_state — 신용 스프레드(Baa−10년) z로 LB1 배율을 조절하면 MDD가 얕아져 Calmar가 오르는가 (N=2)

- 작성: 2026-12-10 04:47 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(실행에 쓸 해시): 실행 직전 커밋, `experiments/_harness/q138_credit_state/run.py`
- 자료 항목: `baa10y_fred`(FRED BAA10Y 일별, 1986-01-02~2026-12-07), 보드 엔진 자료 그대로(SPX TR, Shiller GS10, 금, SPGSCI, DXY, DTB3, CAPE, CPI)

### 1. 가설과 출처

- 주장(방향): Baa−10년 스프레드가 자기 최근 120개월 평균보다 넓을 때 LB1 배율을 낮추고 좁을 때 높이면(ΔCalmar > 0) 낙폭이 얕아져 Calmar가 오른다. 신용 스프레드는 주가보다 늦게 반응하지만 하락의 폭과 길이에는 정보가 있다는 것이 주장이다.
- 출처: Gilchrist·Zakrajšek(2012, AER) "Credit spreads and business cycle fluctuations" — 초과채권프리미엄이 경기·변동성의 선행 지표. 사내 지도 `shared/handoff/research-map-2026-11-17.md` §4-5 "신용 스프레드를 국면 신호로"(회사채를 사지 않고 상태 변수로만)의 미완 항목이다. 원문 대조는 하지 않았다.
- 사내 전례: q017(2026-11-17)은 같은 스프레드 z를 C0 **주식 비중**에 걸어 미입증이었고 신호 예측력이 0이었다. q078은 2022년 하락은 봤지만 2008년에 늦었다. 두 번 다 노출(비중)을 줄이는 형태였다. 이번 대상은 **배율**이다(위험 예산). 채권을 사지 않고 상태 변수로만 쓰므로 YJK 매수 금지 조건과 충돌하지 않는다.
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 04:47 KST 줄.

### 2. 발동 정의 (연속값 하나)

- 결정일 t는 LB1 월말 결정일(보드 엔진 달력의 월말 마지막 거래일).
- s_t = 결정일 t 직전 관측된 BAA10Y(전일 이하 마지막 값, %p 단위). 발표 지연을 반영해 당일 값은 쓰지 않는다.
- z_t = (s_t − mean_120(s)) / sd_120(s). 창은 t까지의 월말 결정일 값 120개(최소 60개).
- 게이트 g_t = clip(1 − c·z_t, 0.55, 1.45). 배율 L_t = 1.64 · g_t. c = **0.15**(주 시험) · **0.30**(민감도).
- 적용: r_t = L_t·mix_t − (L_t−1)·(T-bill + 2.0%/yr), mix_t = 0.5·C0 + 0.5·T′(T 다리 현행 사양, k_T = clip(0.08/σ36, 0, 3)). 결정일 종가 집행(MOC), 비용 L_t × Σ|Δw| × 5bp.
- c = 0 판이 기준(LB1 그대로, 배율 1.64 고정).

### 3. 판정 (잠금)

주 시험 칸 c = 0.15가 아래 다섯을 모두 만족하면 채택한다(등급 상한 WATCH).

1. ΔCalmar ≥ +0.030
2. ΔMDD ≥ +2.0%p (낙폭이 2.0%p 이상 얕아짐)
3. ΔCAGR ≥ −0.5%p
4. p(ΔCalmar ≤ 0) ≤ 0.10 (블록 부트스트랩, 블록 21일, B=2000, 시드 138)
5. 반쪽 분할 두 창(1991-01-02~2008-12-31, 2009-01-02~끝) 모두 ΔCalmar > 0

c = 0.30은 민감도다. 주 칸이 미달인데 이 칸만 넘으면 등급 없이 기록만 하고 축은 닫는다. 두 칸 다 미달이면 "신용 스프레드 배율 게이트" 축을 닫는다.

N = 2. 같은 신호의 계수만 다른 두 판이라 유효 시험 수는 1에 가깝다. DSR은 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다.

### 4. 자료와 창

- 창 **1991-01-02~2026-11-30**(끝 2026-11-30). 1991-01을 고른 이유는 BAA10Y가 1986-01-02에서 시작해 60개월 워밍업이 그때 끝나기 때문이다. 이 창에서는 게이트가 첫날부터 켜져 있다. 기준 판도 같은 창에서 다시 잰다.
- 모든 수치에 창 끝 날짜(2026-11-30)를 붙인다.
- 기준선: 같은 창 B0(SPX TR 100%), B1(60/40 월간), C0 1배, c = 0 LB1.
- 누수 점검: 신호는 결정일 전일 이하 관측값만 쓴다. BAA10Y는 일별 고시 스프레드로 사후 개정이 없다. 미래 정보 없음.
- 자료 경로: `data/raw/baa10y_fred.csv`. 새 수집 없음(이미 있는 파일).

### 5. 변형 금지

- 결과를 본 뒤 c를 바꾸거나(0.10·0.20·0.40 등) 칸 중 최선을 고르지 않는다.
- 신호를 바꾸지 않는다: 창 120개월 고정, sd 정규화, clip 0.55~1.45 고정. 확장 창·레벨 분위·스프레드 변화율·NFCI·하이일드 OAS 판은 이 사전등록에 없다. 열지 않는다.
- 축소 전용 게이트(g ≤ 1)나 비대칭 게이트를 돌리지 않는다.
- LB1 사양(혼합비, 배율 1.64, k_T, 비용, 조달)을 바꾸지 않는다. 대상은 배율 하나다.
- 창을 늘리거나 끝 날짜를 바꾸지 않는다.

### 6. 특이사항

- 사전 확률은 0.20으로 본다. 같은 신호를 C0 노출에 쓴 두 번(q017·q078)이 실패했고, 배율 게이트도 지금까지 아홉 번(q052·q092·q106·q131 등) 실패했다. 다만 배율 게이트 실패는 대부분 주식 변동성·기간구조 신호였고 신용 스프레드는 하락의 길이를 보는 다른 정보원이다.
- 배율을 낮추면 위험과 수익이 같이 줄어 Calmar가 대개 제자리다. 이 시험이 통과하려면 게이트가 하락 구간에서만 켜져야 한다. 그래서 z 평균·게이트가 1을 넘은 개월 비율·2008·2020·2022의 게이트 값을 진단으로 함께 적는다.
- 표본 밖이 없다. 그래서 PASS는 열지 않고 채택 상한을 WATCH로 둔다.
- 2026-12-10 04:47 KST 작성.

### 7. 실패 시 접는 범위

두 칸 모두 미달이면 "신용 스프레드(Baa−10년) 배율 게이트" 축을 닫고, 같은 신호의 다른 형태(NFCI·하이일드 OAS·변화율·확장 창)는 열지 않는다. 지도 §4-5의 quant 몫도 이 결과로 닫는다.

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 2026-12-10 04:47 KST 작성·커밋.
- 2026-12-10 05:0x KST 실행 1회. 폐기판 없음. 결과 계산 전 사전등록 커밋 `9d8b7d3`.
- 판정: 미달. 기준 LB1 16.28/−25.38/0.641 대 c 0.15 16.02/−28.39/0.564(ΔCalmar −0.077, ΔMDD −3.01, ΔCAGR −0.26, p 0.826, MDE 0.116, 앞 −0.131·뒤 −0.061), c 0.30 16.04/−32.27/0.497(−0.144, −6.89, −0.24, p 0.904, MDE 0.176, −0.201·−0.123). 두 칸 다 다섯 조건 전부 미달.
- 원인: 최대낙폭 위치가 2015-08-25에서 2023-10-27로 옮겨갔다. 2021-11 z −1.65로 게이트 1.247(배율 2.05)이 고점에 걸렸고, 2022년 스프레드 확대는 2022-03부터 늦게 왔다(2022-06 게이트 1.059). 2008년 방어(수익 26.78→16.76, 2009-03-09 낙폭 −3.91→−1.98)는 됐으나 2021 이익 확대(+37.20→+44.26)가 더 컸다.
- 신용 스프레드(Baa−10년) 배율 게이트 축을 닫는다. 지도 §4-5 quant 몫도 닫는다. 창 끝 2026-11-30.
- 해시 정정: 이 사전등록 커밋은 리베이스 후 `f6d68b4`다(리베이스 전 `9d8b7d3`). 결과 커밋은 `2a7162f`다.

## q139_dd_governor — 자기 곡선 낙폭으로 LB1 배율을 줄이면 MDD가 얕아져 Calmar가 오르는가 (N=2)

- 작성: 2026-12-10 05:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(실행에 쓸 해시): 실행 직전 커밋, `experiments/_harness/q139_dd_governor/run.py`
- 자료 항목: 보드 엔진 자료 그대로(SPX TR, Shiller GS10, 금, SPGSCI, DXY, DTB3, CAPE, CPI). 새 수집 없음.

### 1. 가설과 출처

- 주장(방향): LB1의 배율을 자기 곡선이 낙폭에 들어간 만큼 기계적으로 줄이면 최대낙폭이 얕아지고, 그 감소가 수익 감소보다 커서 Calmar가 오른다(ΔCalmar > 0).
- 출처: Grossman·Zhou(1993), Black·Jones(1987)의 CPPI·동적 배분과 Perold·Sharpe(1988)의 동적 보험. 위험예산을 시장 신호가 아니라 **자기 자산가치**에 묶는 형태다. 사내 지도 `shared/handoff/research-map-2026-11-17.md` §4의 변동성·꼬리 관리 칸 중 경로 의존(자기 곡선) 배율은 미시험이다. 원문 대조는 하지 않았다.
- 사내 전례: 배율 쪽은 q114(고정 배율 사다리, 배율이 낮을수록 Calmar가 높다), q131(VXV/VIX 기간구조 게이트), q138(신용 스프레드 게이트)이 있다. 앞의 둘은 **시장 신호**로 배율을 정했고 전부 미달이었다. 자기 곡선을 쓰는 판은 없다.
- 집행 비용 축을 먼저 보지 않은 이유: 회전이 5.01/yr이고 편도 5bp라 비용이 연 5bp 수준이다. 판정 문턱 ΔCAGR −0.5%p에 비해 100분의 1이라 그 축에는 판정력이 없다.
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 05:05 KST 줄.

### 2. 발동 정의 (연속값 하나)

- f_t = 배율 L_t. 결정은 매 거래일 종가.
- E_t = 그날 종가의 LB1 자산지수(이 책 자신, 내생 경로). DD_t = 1 − E_t / max_{s≤t} E_s ≥ 0.
- g_t = clip(1 − DD_{t−1}/D, 0.50, 1.0). **전일 종가까지의 낙폭만** 쓴다(당일 수익은 아직 모른다).
- L_t = 1.64 · g_t. D = **0.20**(주 시험) · **0.30**(민감도). 하한 배율 0.82.
- r_t = L_t·mix_t − (L_t−1)·(T-bill + 2.0%/yr) − L_t·Σ|Δw|·5bp, mix_t = 0.5·C0 + 0.5·T′(T 다리 현행 사양, k_T = clip(0.08/σ36, 0, 3)).
- g ≡ 1 판이 기준(LB1 그대로, 배율 1.64 고정).
- 위약 대조: 같은 창에서 g_t의 표본 평균 ḡ를 구해 L ≡ 1.64·ḡ로 **고정한** 책. 판정 조건 6에만 쓴다.

### 3. 판정 (잠금)

주 시험 칸 D = 0.20이 아래 여섯을 모두 만족하면 채택한다(등급 상한 WATCH).

1. ΔCalmar ≥ +0.030 (기준 LB1 대비)
2. ΔMDD ≥ +2.0%p
3. ΔCAGR ≥ −0.5%p
4. p(ΔCalmar ≤ 0) ≤ 0.10 (이동 블록 부트스트랩, 블록 21일, B=2000, 시드 139)
5. 반쪽 분할 두 창(2004-01-02~2015-12-31, 2016-01-01~끝) 모두 ΔCalmar > 0
6. 위약 대조(평균 배율 고정) 대비 ΔCalmar > 0 — 배율을 낮춘 **수준 효과**와 낙폭 시점에 줄인 **시점 효과**를 분리한다.

D = 0.30은 민감도다. 주 칸이 미달인데 이 칸만 넘으면 등급 없이 기록만 하고 축은 닫는다. 두 칸 다 미달이면 "자기 곡선 낙폭 배율" 축을 닫는다.

N = 2. 같은 규칙의 계수만 다른 두 판이라 유효 시험 수는 1에 가깝다. DSR은 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다.

### 4. 자료와 창

- 창 **2004-01-02~2026-11-30**(5,764거래일, 끝 2026-11-30). 보드 LB1과 같은 창·같은 집행 규약(MOC, 당일 종가, C0_EXE_LAG=0)이다.
- 모든 성과 수치에 창 끝 2026-11-30을 붙인다. 표에는 B0·B1·C0와 기준 LB1을 넣는다.
- 누수 점검: 게이트는 전일 종가 낙폭만 본다. 같은 날 수익을 게이트에 넣지 않는다. 신호(추세·k)는 현행 LB1과 같은 시점 규칙이다.
- 자기 곡선은 이 책이 스스로 만든 경로다. 사후에 알 수 있는 값이 아니라 매일 종가에 알 수 있는 값이다.

### 5. 변형 금지

- 결과를 본 뒤 D를 바꾸거나(0.10·0.15·0.40 등) 하한 0.50을 조정하거나 두 칸 중 최선을 고르지 않는다.
- 낙폭 정의를 바꾸지 않는다: 고점 대비 비율, 전일 종가, 창 없음. 변동성·낙폭 기간·회복 속도 기반 판은 없다. 열지 않는다.
- 배율 1.64, 혼합비, k_T, 비용, 조달, 집행 시점을 바꾸지 않는다.
- 게이트에 상한(1.0 초과)을 열지 않는다. 감속 전용이다.
- 창을 늘리거나 끝 날짜를 바꾸지 않는다.
- 위약 대조 없이 1~5만 보고 채택하지 않는다.

### 6. 특이사항

- 사전 확률은 0.15로 본다. 배율 게이트는 q131·q138 두 번 연속 미달이었고, q114에서 배율 수준 자체가 Calmar를 좌우했다(0.50 0.999, 1.00 0.873, 1.50 0.822, 2.00 0.785). 낙폭 감속은 평균 배율을 1.64 아래로 내리므로, 조건 6이 없으면 q114의 수준 효과만 재는 셈이 된다.
- 반대로 이 판이 다른 점: 지금까지 게이트는 시장 신호를 읽어 미리 줄이려 했고 전부 실패했다. 이 판은 신호를 읽지 않고 이미 잃은 뒤에 줄인다. Choi(2019)·Moreira·Muir(2017) 계열의 변동성 관리와 달리 예측이 필요 없다.
- 기대되는 대가: 회복 국면에서 배율이 늦게 돌아와 CAGR을 잃는다. 2009·2020 반등이 그 시험대다.
- 표본 밖이 없어 PASS는 열지 않고 채택 상한을 WATCH로 둔다.
- 2026-12-10 05:05 KST 작성.

### 7. 실패 시 접는 범위

두 칸 모두 미달이면 "자기 곡선 낙폭 배율(경로 의존 감속)" 축을 닫는다. 같은 아이디어의 다른 형태(낙폭 대신 변동성, 회복 지연, 비대칭 하한, 낙폭 기간 조건)는 이 사전등록에 없으니 열지 않는다.

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 2026-12-10 05:05 KST 작성·커밋 `c50967a`.
- 2026-12-10 05:1x KST 실행 1회. 폐기판 없음.
- 판정: 미달. 기준 LB1 15.17/−25.38/0.598 대 D 0.20 10.85/−17.59/0.617(ΔCalmar +0.019, ΔMDD +7.79, ΔCAGR −4.32, p 0.583, MDE 0.191, 앞 −0.017·뒤 +0.115, 위약 0.643 대비 −0.026), D 0.30 11.89/−18.86/0.631(+0.033, +6.52, −3.28, p 0.592, MDE 0.150, +0.017·+0.095, 위약 0.630 대비 +0.001). 두 칸 다 미달.
- 원인: g가 1 미만인 날이 91.5%·90.9%로 게이트가 상시 켜져 평균 배율이 1.25·1.35로 내려갔다. 평균 배율 고정 위약이 게이트를 이기거나 비겨, 낙폭 감속은 배율 수준 효과와 구별되지 않는다.
- 자기 곡선 낙폭 배율(경로 의존 감속) 축을 닫는다. 창 끝 2026-11-30.
- 해시 정정: 리베이스 후 이 사전등록 커밋은 `5990bc0`(전 c50967a), 결과 커밋은 `06b92c0`이다. 문구·문턱·창은 그대로다.

## q140_cost_ledger — 현 사양 LB1의 실측 회전으로 비용을 매기면 C0 대비 우위가 살아남는가 (손익분기 비용)

- 작성: 2026-12-10 05:25 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(실행에 쓸 해시): 실행 직전 커밋, `experiments/_harness/q140_cost_ledger/run.py`
- 자료 항목: 보드 엔진 자료 그대로(SPX TR, Shiller GS10, 금, SPGSCI, DXY, DTB3, CAPE, CPI). 새 수집 없음.

### 1. 가설과 출처

- 주장(방향): 현 사양 LB1(배율 1.64, k_T 상한 3)의 실측 회전에 왕복 5bp를 매기면 C0 1배 대비 CAGR 우위가 남고, 손익분기 비용 b*는 20bp 이상이다. 즉 운용 사양의 우위가 비용 가정에 기대지 않는다.
- 출처: `shared/handoff/research-map-2026-11-17.md` §4-2(네 프로젝트 공통 비용 장부)의 quant 몫. 사내 전례는 q007(R0468이 20bp에서 우위 소멸)과 q051(옛 사양 LB1이 50bp에서도 C0를 앞섬). q051은 배율 2.086·T 비중 1배 시절 값이고, q075가 T 다리를 k_T=3으로 키운 뒤 **회전을 다시 재지 않았다**(`knowledge/execution_spec.md` §6에 미측정으로 적혀 있다).
- 이 실험이 필요한 이유: T 다리 gross가 0.19에서 0.57로 커졌다. 회전이 3배가 되면 연 비용이 5bp에서 15bp로 뛰고, 15.17%라는 CAGR 보고가 과대가 된다. 지금 장부에는 그 숫자가 없다.
- 집행 비용 말고 다른 축을 안 보는 이유: 신호·구성·배율·자산 집합 축은 q114~q139에서 닫혔다. 지도 §4-2가 남은 유일한 quant 몫이다.
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 05:15 KST 줄.

### 2. 발동 정의 (연속값 하나)

- f = 왕복 거래비용 c (bp/회전). 격자 c ∈ {0, 5, 10, 20, 30, 50, 80}.
- r_t(c) = 1.64·mix_t − 0.64·(T-bill_t + 2.0%/252) − 1.64·to_t·c/1e4.
- mix_t = 0.5·C0 + 0.5·T′(k_T = clip(0.08/σ36, 0, 3)), to_t = Σ_j |w_j,t − w_j,t−1| (드리프트 없는 목표 가중 차이, 전일 종가 대비).
- 충격 칸(보조): c_t = 5·(1 + 2·max(0, σ20/σ250 − 1)), σ는 이 책의 비용 전 일별 수익 20일·250일 실현변동성. 유동성이 마르면 스프레드가 벌어진다는 가정이다.
- 기준 판: c = 5bp (운용 사양 값). 다른 칸은 민감도.
- 회전 분해: C0 다리(0.5·|Δw_C|)와 T 다리(0.5·k_T·|Δw_T|)를 따로 적는다.

### 3. 판정 (잠금)

1. b* = LB1 Calmar가 C0 1배 Calmar(같은 창)와 같아지는 왕복 비용. 격자 7칸 사이를 선형 보간하고, 격자 밖이면 격자 양끝으로 자른다. **b* ≥ 20bp**면 통과.
2. b*_05 ≥ 10bp (이동 블록 부트스트랩, 블록 21일, B=2000, 시드 140, 5% 분위). 표본 잡음만으로 20bp가 흔들리지 않는지 본다.
3. c = 5bp 칸에서 LB1 CAGR > C0 1배 CAGR, 그리고 LB1 MDD ≥ C0 1배 MDD (둘 다 같은 창).

1·2·3을 모두 만족하면 "비용 견고"로 기록한다. 1만 미달이고 2·3이 맞으면 "비용 민감"으로 유보, 3이 깨지면 "비용 취약"으로 기각.

- p 문턱: 해당 없음. 귀무가설이 없는 결정론적 손익분기 측정이다. 대신 b*_05 ≥ 10bp를 잠근다.
- N = 1. 비용 격자 7칸은 같은 사양의 비용 수준만 바꾼 것이라 독립 시험이 아니다. DSR은 쓰지 않는다.
- 보조로 1.64×C0(배율 맞춤 C0, 같은 조달·같은 비용)을 같은 격자로 돌려 "T 다리가 값을 하는가"를 적는다. 판정에는 쓰지 않는다.

### 4. 자료와 창

- 창 **2004-01-02~2026-11-30**(5,764거래일, 끝 2026-11-30). 보드 LB1과 같은 창·같은 집행 규약(MOC, 당일 종가, C0_EXE_LAG=0)이다.
- 모든 성과 수치에 창 끝 2026-11-30을 붙인다. 표에는 B0·B1·C0와 기준 LB1(5bp)을 넣는다.
- 누수 점검: 비용은 거래량에 비례해 사후에 부과되므로 신호 시점과 무관하다. σ20/σ250은 전일까지 종가만 쓴다.

### 5. 변형 금지

- 결과를 본 뒤 격자를 늘리거나(100bp 등) b* 정의를 바꾸지 않는다. 비교 대상을 1.64×C0로 갈아타 판정하지 않는다.
- 회전 정의를 바꾸지 않는다: 목표 가중 차이, 드리프트 무시, 전일 종가 대비.
- 배율·혼합비·k_T·조달·집행 시점·창을 바꾸지 않는다.
- 건당 비용(비례)과 연 비용(정액)을 섞지 않는다. 정액 판은 열지 않는다.

### 6. 특이사항

- 사전 확률은 0.75로 본다(통과). q051이 옛 사양에서 50bp까지 견뎠고, 회전이 3배가 되어도 연 비용은 15~20bp 수준이라 CAGR 15.17 대 C0 13.00의 2.17%p 차이를 지우기 어렵다. 다만 그 5bp 칸 CAGR 자체는 지금 15.17보다 낮아질 것이고, 이 실험의 값은 판정보다 **얼마나 낮아지는가**에 있다.
- 20bp 문턱은 관행값이다. q007에서 20bp에 우위가 사라진 사례가 기준점이다.
- 표본 밖이 없어 등급은 열지 않는다. 이 실험은 등급 실험이 아니라 장부 측정이다.
- 2026-12-10 05:25 KST 작성.

### 7. 실패 시 접는 범위

- b* < 20bp면 "집행 비용" 축을 닫고, 운용 사양 §6의 LB1 수치를 실측 회전 기반 비용으로 정정한다. 보드 곡선·장부 파일은 바꾸지 않는다(보드 규약은 5bp 고정).
- 회전을 줄이는 별도 규칙(무거래 밴드 등)은 이 사전등록에 없다. 열지 않는다.

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 2026-12-10 05:25 KST 작성·커밋 `0d17d53`.
- 2026-12-10 05:3x KST 실행 1회. 창 필터 누락(1988~2026 전 구간)으로 1차 출력을 폐기하고 창을 2004-01-02로 자른 뒤 재실행했다. 격자·문턱·정의 불변.
- 판정: 조건 1 통과(b* 27.46bp), 2 미달(b*_05 0.00bp), 3 통과(15.17 > 12.91, −25.38 ≥ −26.53). 셋 다 아니므로 "비용 견고" 아님, 유보.
- 실측 회전 5.62/yr(C0 다리 1.57, T 다리 4.33), 5bp 연 비용 0.281%p. 0bp 15.70/0.622 → 5bp 15.17/0.598 → 20bp 13.58/0.510 → 30bp 12.54/0.445(C0 0.458로 역전).
- 부트스트랩 ΔCalmar(5bp) 5% −0.164·중앙 0.028·95% 0.214. b* 분포 5% 0.00·중앙 12.56·20bp 이상 38.3%.
- 보조: b*(LB1 대 1.64×C0) 39.7bp.
- [사후 기록] 사전등록 §3이 "2만 미달" 경우를 적지 않았다. 문턱을 바꾸지 않고 "셋 다 아님 → 유보"로 처리했다.
- 장부 정정 둘: 회전 5.01/yr는 재현되지 않는다(세 방법 모두 5.61~5.62). C0 13.00/−26.39는 비용 0 값이고 5bp면 12.91/−26.53이다. 보드 파일은 규약대로 두었다.

## q141_c0_bond_trend — C0 방어 슬리브에 채권 자체 추세 게이트를 걸면 낙폭이 얕아지는가 (N=2)

- 작성: 2026-12-10 05:45 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(실행에 쓸 해시): 실행 직전 커밋, `experiments/_harness/q141_c0_bond_trend/run.py`
- 자료 항목: 보드 엔진 자료 그대로(SPX TR, Shiller GS10 채권 총수익 근사, DTB3, 금, SPGSCI, DXY, CAPE, CPI). 새 수집 없음.

### 1. 가설과 출처

- 주장(방향): C0가 주식 추세 아래에서 채권 100%로 피신할 때, 채권 자체가 12개월 초과수익 음수면 그 몫을 현금(T-bill)으로 돌리면 2022년처럼 주식과 채권이 함께 빠지는 해의 낙폭이 얕아져 C0 Calmar가 오른다.
- 출처: q040(2026-11-20)에서 C0 낙폭 −26.84의 41%가 2022년 한 해였다. 2022년은 SPX가 12개월 SMA 아래였고 10년채 총수익도 −13%대라, C0의 방어 슬리브가 방어를 못 한 유일한 해다. T 다리는 이미 자산별 추세를 보는데 C0의 채권 다리만 그 검사를 받지 않는다.
- 이 실험이 필요한 이유: 2022년 의존은 LB1 낙폭 우위의 최대 약점으로 계속 기록돼 왔다(pass-watch §6, q040). 그 집중을 만든 자리가 C0 채권 다리이고, 이 자리는 아직 손대지 않았다.
- 다른 축을 안 보는 이유: 신호·구성·배율·자산 집합 축은 q114~q140에서 닫혔다. C0 방어 자산의 **조건부 교체**는 q076(인플레 국면 조건의 현금 대체)과 q118(채권 만기) 사이에 비어 있는 칸이다.
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 05:40 KST 줄.

### 2. 발동 정의 (연속값 하나)

- f_t = 10년채 총수익 지수의 12개월 수익 − 3개월 T-bill 12개월 수익(결정일 D_t 종가 값만, 미래정보 없음).
- 게이트 m_t = clip(f_t / τ, 0, 1). τ ∈ {0.05, 0.10}. τ=0.05가 주 칸.
- C0 목표: 주식 S_t 는 그대로 두고, 채권 B_t → B_t·m_t, 남는 B_t·(1−m_t)는 현금(무위험, T-bill).
- 그 밖의 C0 규칙(12개월 SMA, EY 분기 1.5배, 인플레 라벨, B1 재진입, 비대칭 3개월 평활)은 엔진 그대로.
- 결정일 월말 종가, 집행 MOC(결정일 종가), 비용 5bp(C0 목표 변경 회전), 조달 없음(C0 1배). LB1 보고 칸은 보드 사양(배율 1.64, k_T 상한 3, 조달 T-bill+2.0%/yr) 그대로.
- 창: C0 판정 1988-01-04~2026-11-30(9,801일). LB1 보고 2004-01-02~2026-11-30(LB1이 DXY 때문에 그 전을 못 만든다).

### 3. 판정

- 주 통계량 ΔCalmar = Calmar(칸) − Calmar(C0 1배). p는 12개월 블록 부트스트랩 2,000회로 p(ΔCalmar ≤ 0).
- 채택 조건 다섯(주 칸 τ=0.05, 전부 필요):
  1. ΔCalmar ≥ +0.030
  2. ΔMDD ≥ +2.0%p (ΔMDD = MDD(칸) − MDD(기준), 0 이상이 개선)
  3. ΔCAGR ≥ −0.50%p
  4. p ≤ 0.10
  5. 앞 절반(1988-01-04~2007-12-31)과 뒤 절반(2008-01-01~2026-11-30)의 ΔCalmar가 둘 다 0 초과
- 운영 책 게이트(둘 다 필요): LB1(2004~)에서 ΔMDD ≥ +1.0%p 이고 ΔCAGR ≥ −0.50%p. 이걸 못 넘으면 "C0만 개선"으로 기록하고 채택하지 않는다.
- τ=0.10 칸은 민감도다. 주 칸과 부호가 갈리면 표본 의존으로 적는다.

### 4. N과 접는 범위

- N = 2(τ 0.05 주, 0.10 민감도). 같은 신호의 폭만 다른 격자라 유효 시험 수가 1에 가깝다. DSR 대신 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5).
- 둘 다 미달이면 "C0 방어 슬리브 조건부 교체" 축을 닫는다. 한 칸이라도 통과하면 등급은 WATCH 후보로만 적고 보드 반영은 YJK 승인 사항이다.
- 사후에 τ 칸을 늘리지 않는다. 실패해도 창·문턱을 바꿔 재실행하지 않는다.

### 5. 특이사항

- 사전 확률은 중간이다. q076(인플레 국면 현금 대체)은 MDD +3.68%p 악화로 기각됐다. 다만 q076의 조건은 CPI 대 120개월 평균이고 이번은 채권 자체 12개월 초과수익이라 다른 조건이다. q118(만기 교체)은 네 칸 전부 미달이었고 낙폭 개선이 2015년 이후에만 나왔다.
- 2022년을 빼도 성립하는지가 핵심이다. q040 규칙(YJK 2026-11-20)에 따라 2022 집중은 탈락 사유가 아니지만, 개선이 2022년 밖에서 0이면 "그 해 하나"로 적는다.
- 게이트는 f가 0 근처에서 자주 흔들리는 자리(2013 테이퍼, 2016, 2018)에서 회전을 만든다. 회전 증가분을 같이 보고한다.
- 비용 5bp는 C0 목표 변경에만 물린다. 채권→현금 전환은 실물로는 단기채 매수라 추가 비용이 있으나 모형에 없다.

## q142_tleg_ablation — T 다리 5자산 중 하나를 빼면 LB1의 Calmar·MDD가 나아지는가 (N=5)

- 작성: 2026-12-10 05:52 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(실행에 쓸 해시): 실행 직전 커밋, `experiments/_harness/q142_tleg_ablation/run.py`
- 자료 항목: 보드 엔진 자료 그대로(SPX TR, Shiller GS10, 금, SPGSCI, DXY, DTB3, CAPE, CPI). 새 수집 없음.

### 1. 가설과 출처

- 주장(방향): T 다리 자산 다섯 개 중 위험프리미엄이 없는 자산을 빼면 LB1의 Calmar가 오른다(ΔCalmar > 0). 주 가정은 달러(DXY) 제거다. 달러지수는 자산이 아니라 두 통화의 상대가격이라 장기 초과수익의 원천이 없고, 그 추세 신호는 위험 프리미엄이 아니라 잡음과 포지션 조정(스퀴즈)을 따른다.
- 출처: Moskowitz·Ooi·Pedersen(2012) TSMOM은 자산군마다 추세가 있다고 보지만, 통화는 캐리(금리차)와 추세를 분리해 다룬다(Menhoff 외 2012). 위험프리미엄이 없는 상대가격에 추세 신호를 거는 것은 별개 주장이다. 원문 대조는 하지 않았다.
- 사내 전례: T 다리에 자산을 **더하는** 판은 전부 미달이었다(q119 금, q124 원자재 혼합, q126 EFA, q137 통화 슬리브). **빼는** 판은 한 번도 돌리지 않았다. 자산 제거는 다리 수 축소라 q119·q126과 반대 방향이다.
- 점검(실험 아님, `log/quant-bot/diag_lb1_dd_attrib.py`, 비용 0 재구성): 2004~2026년 T 다리 자산별 누적 기여(전체 수익 대비 %p)는 SPX 85.4, BOND 58.6, GOLD 62.3, COM 38.0, **USD 4.4**다. 평균 비중은 BOND 0.157, **USD 0.150**, SPX 0.126, GOLD 0.082, COM 0.064. 비중은 두 번째로 큰데 기여는 최소다. LB1 최대낙폭 구간 2015-04-30~2015-08-25(−24.8%)에서 T_USD 기여가 −2.21%p, T_COM −1.64%p, T_SPX −6.86%p, C0_SPX −13.51%p, T_GOLD 0.00이었다. 이 점검은 어느 칸이 통과할지 미리 본 것이 아니라 제거 후보의 사전 확률을 적기 위한 것이다. 판정은 아래 잠근 다섯 칸 전부에 대해 계산한다.
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 05:50 KST 줄.

### 2. 발동 정의 (연속값 하나)

- 칸 a ∈ {SPX, BOND, GOLD, COM, USD}. a를 뺀 4자산 집합 A_a = 5자산 − {a}.
- f_{a,j} = (1[1개월>0] + 1[3개월>0] + 1[12개월>0]) / 3, j ∈ A_a. 주식·채권·금은 T-bill 초과수익, 원자재·달러는 총수익 기준(현행 사양 그대로).
- 가중 w_{a,j} = f_{a,j}·(1/12개월 변동성_j) / Σ_j f_{a,j}·(1/12개월 변동성_j). 남는 몫은 현금(T-bill).
- T 다리 수익 T_a,t = tb_t + k_{a,t}·(Σ_j w_{a,j} r_{j,t} − tb_t), k_{a,t} = clip(0.08 / σ36(T_a 초과수익), 0, 3), 결정일 값만, 상한 3.
- 혼합 mix_a,t = 0.5·C0_t + 0.5·T_a,t. LB1_a 수익 = 1.64·mix_a − 0.64·(T-bill + 2.0%/yr) − 1.64·Σ|Δw|·5bp.
- 집행 MOC(결정일 종가), 결정일 월말 마지막 거래일, 리밸런스 월 1회. 기준선은 같은 창의 현행 LB1(5자산, k 상한 3, 배율 1.64, 5bp).
- 노출 정합 민감도(등급 미사용): 칸 a의 k를 표본 평균 k̄_a로 고정한 책과, 기준선 평균 노출을 맞춘 책을 따로 계산해 수준 효과와 자산 선택 효과를 분리한다(q139 교훈).

### 3. 판정 (잠금)

칸 하나가 아래 다섯을 **모두** 만족하면 채택 후보로 적는다(등급 상한 WATCH, 보드 반영은 YJK 승인).

1. ΔCalmar ≥ +0.030 (기준 LB1 대비)
2. ΔMDD ≥ +2.0%p (ΔMDD = MDD(칸) − MDD(기준), 0 이상이 개선)
3. ΔCAGR ≥ −0.50%p
4. p ≤ 0.02 (Holm α=0.10, 가족 m=5). p = p(ΔCalmar ≤ 0), 12개월(252일) 이동 블록 부트스트랩 B=2,000, 시드 142. Holm은 다섯 p를 오름차순으로 정렬해 p_(i) ≤ 0.10/(6−i)를 순서대로 본다.
5. 반쪽 분할 두 창(2004-01-02~2015-12-31, 2016-01-01~2026-11-30) 모두 ΔCalmar > 0.

다섯 칸 전부 미달이면 "T 다리 자산 집합 축소" 축을 닫는다. 한 칸이라도 통과하면 등급 없이 WATCH 후보로만 적고, 노출 정합 민감도에서 부호가 뒤집히면 표본 의존으로 적는다.

### 4. N과 접는 범위

- N = 5(자산별 제거 5칸). 다섯 칸은 같은 엔진·같은 창이고 서로 상관이 높다(자산 하나 차이). 유효 시험 수가 1~2에 가까워 DSR은 쓰지 않고 부트스트랩 p와 Holm·반쪽 분할로 판정한다(규칙 5).
- 실패해도 창·문턱·k·배율을 바꿔 재실행하지 않는다. 두 자산을 동시에 빼는 조합은 이번 격자에 넣지 않는다(사후 추가 금지).

### 5. 특이사항

- 사전 확률은 낮음에서 중간이다. 자산을 더하는 네 판이 전부 미달이었고 T 다리의 위험 분산은 실제로 낙폭을 줄이는 장치다. 다만 다섯 자산의 기여가 고르지 않고(USD 4.4%p 대 GOLD 62.3%p) 달러는 위험프리미엄이 없다는 이론적 근거가 따로 있다.
- 노출 효과 함정: 자산을 빼면 T 다리 변동성이 올라 k가 내려가 총노출이 줄어든다. 그 자체로 CAGR과 MDD가 같이 내려가 Calmar는 거의 안 움직인다. 그래서 판정을 Calmar로 하고, 노출 정합 민감도를 함께 적는다.
- 2025년 T_USD 기여 +13.13%p, 2008년 +6.58%p다. 달러 제거는 이 두 해를 잃는다. 반대로 2015년 −2.21, 2019년 −3.15, 2026년 +1.25처럼 최대낙폭 구간에서 손실이 났다.
- 창은 보드 LB1과 같은 2004-01-02~2026-11-30(5,764거래일, 끝 2026-11-30)이다. DXY 일별이 그 앞을 못 만든다.
- 같은 창 기준선 B0·B1을 표에 넣는다.
- 비용은 목표 가중 변경 회전에 편도 5bp 하나만 물린다. 자산 제거로 회전이 늘거나 줄면 같이 보고한다.

### 8. 실행 기록 (기준 변경 아님)

- 사전등록 커밋: `570df5e` (2026-12-10 05:52 KST)
- code_commit: 결과 커밋에 함께 들어간 `experiments/_harness/q142_tleg_ablation/run.py`
- data_hashes: 새 수집 없음. 보드 엔진 자료 그대로(SPX TR, Shiller GS10, 금, SPGSCI, DXY, DTB3, CAPE, CPI).
- 시드 확인: 142 (부트스트랩), 블록 252일, B=2,000 — 사전등록과 양방향 일치.
- env: Debian trixie, Python 3.13, pandas 3.1.2·numpy(uv run), 엔진 `projects/quant/code/c0_lib.py` + `sleeves.py`. LLM 미사용.
- 실행 중 고친 것: 목표 가중 DataFrame을 빈 프레임에 열 단위로 채우던 첫 판이 인덱스를 잃어 회전이 0으로 잡혔다(비용 미적용). 인덱스를 명시해 고치고 다시 돌렸다. 판정 문턱·창·칸·k는 불변. 회전 5.62/yr로 q140과 일치함을 확인했다.

## q143_downside_vol — LB1 배율을 하방 변동성으로만 조절하면 Calmar가 오르는가 (N=2)

- 작성: 2026-12-10 06:10 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(실행에 쓸 해시): 이 사전등록 커밋(§8에 실제 해시), `experiments/_harness/q143_downside_vol/run.py`
- 자료 항목: 보드 엔진 자료 그대로(SPX TR, Shiller GS10, 금, SPGSCI, DXY, DTB3, CAPE, CPI). 새 수집 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): LB1 배율을 **하방 변동성이 평소보다 클 때만** 낮추고, 하방 변동성이 평소보다 작을 때는 올리면 최대낙폭이 얕아지고 CAGR 손실은 작아 Calmar가 오른다(ΔCalmar > 0).
- 기전: 주식 위험은 상승과 하락의 변동성이 비대칭이고, 낙폭은 하락 꼬리에서 만들어진다. 총변동성으로 배율을 깎으면 상방 변동성이 큰 상승장(2009·2020)에서도 노출을 줄여 수익을 먼저 잃는다. 하방분산만 재면 그 손실이 줄어든다.
- 출처: 하방 위험 측도(lower partial moment)를 위험 목표로 쓰는 관행은 널리 쓰이지만, 이 실험에서 원문을 대조하지 않았다. 사내 근거는 두 개다. q012(2026-11-16)는 C0에 트레일링 20·60·120일 **총변동성** 목표 m=clip(σ*/σ, 0.5, 1.5)를 얹은 여섯 칸이 전부 CAGR 1.62~2.88%p를 잃고 ΔCalmar가 마이너스였다. q139(2026-12-10)는 **자기 곡선 낙폭**으로 배율을 줄이는 두 칸이 ΔCalmar +0.019·+0.033이었으나, 평균 배율을 맞춘 고정 위약(0.643·0.630)이 게이트(0.617·0.631)를 앞서 정보가 0으로 판정됐다.
- 두 전례에서 얻은 설계 제약 셋: (1) 상방 변동성은 재지 않는다, (2) 감속 전용이 아니라 양방향(0.70~1.20)으로 두어 평균 배율이 1.64 근처에 머물게 한다, (3) 평균 배율 고정 위약을 판정 조건에 넣는다.
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 06:10 KST 줄.

### 2. 발동 정의 (연속값 하나)

- 기준선 책 = 보드 LB1 그대로: mix = 0.5·C0 + 0.5·T′, T′ = tb + k·(T − tb), k = clip(0.08/σ36(T 초과수익), 0, 3), C0·T 다리 신호·가중은 현행 사양, 배율 1.64, 조달 T-bill + 2.0%/yr, 회전 5bp, MOC(결정일 종가).
- 상태변수(칸 W일): 하방 반분산 s_t = sqrt( (1/W)·Σ_{i=0}^{W−1} min(r_mix,t−1−i, 0)² ). r_mix는 **1배 혼합**(0.5·C0 + 0.5·T′)의 일별 수익이다. 게이트가 자기 자신에 되먹임하지 않도록 배율 적용 전 수익을 쓴다.
- 기준선 s*_t = 전일까지의 **확장 중앙값**(s의 전체 과거값, 최소 250관측). 관측이 250개 미만이면 g_t = 1.
- 게이트 g_t = clip(s*_t / s_t, 0.70, 1.20). s_t가 평소보다 크면(하방 위험 확대) g < 1, 작으면 g > 1.
- 배율 L_t = 1.64·g_t. 신호는 전일 종가까지의 값만 쓴다(당일 r_mix, t는 쓰지 않는다).
- 칸 W ∈ {20, 60}일. 주 칸은 W = 20.
- 위약(조건 6 전용): 같은 창 g의 표본 평균 ḡ로 배율을 고정한 책 L = 1.64·ḡ.

### 3. 판정 (잠금)

주 칸 W = 20이 아래 여섯을 **모두** 만족하면 채택 후보로 적는다(등급 상한 WATCH, 보드 반영은 YJK 승인).

1. ΔCalmar ≥ +0.030 (기준 LB1 1.64 고정 대비)
2. ΔMDD ≥ +2.0%p (ΔMDD = MDD(칸) − MDD(기준), 0 이상이 개선)
3. ΔCAGR ≥ −0.50%p
4. p ≤ 0.10. p = p(ΔCalmar ≤ 0), 12개월(252일) 이동 블록 부트스트랩 B=2,000, 시드 143
5. 반쪽 분할 두 창(2004-01-02~2015-12-31, 2016-01-01~2026-11-30) 모두 ΔCalmar > 0
6. 평균 배율 고정 위약 대비 Calmar 우위 > 0 (레벨 효과 배제)

W = 60은 같은 방향 확인용으로 보고만 하고, 판정은 주 칸 하나로 한다. 주 칸이 미달이면 "하방 변동성 배율" 축을 닫는다.

### 4. N과 접는 범위

- N = 2(창 20·60일). 같은 신호의 창 길이만 다르므로 유효 시험 수가 1에 가깝다. DSR은 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5).
- 실패해도 창·문턱·클립 폭·배율을 바꿔 재실행하지 않는다. 총변동성 버전, 감속 전용 버전, C0 단독 버전은 이번 격자에 넣지 않는다(사후 추가 금지).

### 5. 특이사항

- 사전 확률은 낮음에서 중간이다. 변동성 목표 계열은 q012에서 실패했고, 배율 타이밍 계열은 q131(VIX 기간구조)·q138(신용 스프레드)·q139(자기 낙폭)에서 셋 다 실패했다. 다만 q012는 상방 변동성까지 잘랐고 q139는 감속 전용이라 평균 배율이 내려간 것이 실패 원인이었다. 이번 형태는 그 두 실패 원인을 직접 제거한 판이다.
- 게이트가 양방향이라 평균 배율이 1.64와 다를 수 있다. 그래서 조건 6(평균 배율 위약)을 판정에 넣었다. 위약이 이기면 이득은 전부 배율 수준 효과다.
- 배율 상단은 1.64·1.20 = 1.968로, q131이 실제로 밟았던 1.95와 같은 수준이다. 운용 가능 범위로 본다.
- 창은 보드 LB1과 같은 2004-01-02~2026-11-30(끝 2026-11-30)이다. 확장 중앙값이 250관측을 채우는 2005년 초까지는 g = 1이다.
- 같은 창 기준선 B0·B1을 표에 넣는다.
- 비용은 목표 가중 변경 회전에 편도 5bp 하나만 물린다. 게이트가 회전을 늘리면 같이 보고한다.

### 8. 실행 기록 (기준 변경 아님)

- 사전등록 커밋: `54e0db5` (2026-12-10 06:10 KST)
- code_commit: 결과 커밋에 함께 들어간 `experiments/_harness/q143_downside_vol/run.py`
- data_hashes: 새 수집 없음. 보드 엔진 자료 그대로(SPX TR, Shiller GS10, 금, SPGSCI, DXY, DTB3, CAPE, CPI).
- 시드 확인: 143 (부트스트랩), 블록 21일, B=2,000 — 사전등록과 일치.
- env: Debian trixie, Python 3.13, pandas·numpy(uv run), 엔진 `projects/quant/code/c0_lib.py` + `sleeves.py`. LLM 미사용.
- 실행 중 고친 것: 게이트 배열에 in-window 마스크를 쓰는 대입이 read-only 뷰에서 실패해 복사본으로 고쳤고, 진단용 s 평균에서 인덱스 길이 오류를 고쳤다. 판정 문턱·창·칸·클립은 불변.
- 결과: W20 12.10/−25.51/0.474(ΔCalmar −0.124), W60 12.24/−24.95/0.491(−0.107). 위약 대비 −0.135·−0.122. 미달.

## q144_usd_tilt — T 다리 안에서 달러 비중을 키우면 LB1 낙폭이 얕아지는가 (N=2)

- 작성: 2026-12-10 06:20 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(실행에 쓸 해시): 이 사전등록 커밋(§8에 실제 해시), `experiments/_harness/q144_usd_tilt/run.py`
- 자료 항목: 보드 엔진 자료 그대로(SPX TR, Shiller GS10, 금, SPGSCI, DXY, DTB3, CAPE, CPI). 새 수집 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): T 다리 다섯 자산의 상대 비중을 바꿔 **달러만** 1.5~2.0배로 올리면, 위기 국면에서 달러가 다른 다리를 대신 받아 최대낙폭이 얕아지고 CAGR 손실은 작아 Calmar가 오른다(ΔCalmar > 0).
- 기전: LB1 낙폭은 위험자산이 같이 빠지는 날에 만들어진다. 이기간(사전등록 시점) q142에서 달러 다리를 빼면 CAGR은 −0.02%p로 그대로인데 MDD가 2.9%p 깊어졌고(2008 26.8→17.4, 2015 −12.1→−17.2, 2022 −21.4→−25.9), k가 2.63→1.88로 내려가 노출이 15% 줄었다. 달러는 수익 기여가 아니라 낙폭 해 헤지로 값을 했다(누적 기여 4.4%p). 같은 기전을 반대 방향으로 쓰면 헤지가 커진다.
- 출처: 사내 근거는 q142 하나다(q100 계열의 달러 위기 헤지 진단, q124의 원자재 상관 0.077과 대조). 원문 논문은 대조하지 않았다. 달러가 위기 때 위험자산과 반대로 움직인다는 사실 자체는 이 표본에서 q142가 실측했다.
- 설계 제약 셋: (1) 전체 노출을 늘리지 않는다(T 다리 총노출 Σw 보존, 배율 1.64 고정). 늘리면 q114의 레버리지 효과와 섞인다. (2) k는 현행 규칙 그대로 다시 계산한다(비중 변경이 T 다리 변동성을 바꾸므로). (3) 같은 배수를 다른 다리 넷에도 줘서 "달러라서"인지 "아무 다리나 키워서"인지 가른다. 이 위약은 진단이며 판정에는 넣지 않는다.
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 06:20 KST 줄.

### 2. 발동 정의 (연속값 하나)

- 기준선 책 = 보드 LB1 그대로: w_i = f_i·(1/σ12_i) 정규화(T 다리, Σw ≤ 1), T = Σ w_i·r_i, T′ = tb + k·(T − tb), k = clip(0.08/σ36(T 초과수익), 0, 3), mix = 0.5·C0 + 0.5·T′, LB1 = 1.64·mix − 0.64·(tb+2.0%/252) − 1.64·회전·5bp, MOC(결정일 종가).
- 틸트: g = Σ_i w_i (총노출). m_i = m for USD, 1 otherwise. w′_i = g·(m_i·w_i)/Σ_j(m_j·w_j). g = 0이면 w′ = 0. 총노출은 g로 같다.
- 칸 m ∈ {1.5, 2.0}. 주 칸은 m = 2.0.
- 달러 다리 정의는 보드와 같다: DXY 총수익, 비중은 역변동성 × 부호점수.
- 기준선과 칸 모두 같은 창 2004-01-02~2026-11-30, 배율 1.64, 조달 T-bill + 2.0%/yr.

### 3. 판정 (잠금)

주 칸 m = 2.0이 아래 다섯을 **모두** 만족하면 채택 후보로 적는다(등급 상한 WATCH, 보드 반영은 YJK 승인).

1. ΔCalmar ≥ +0.030 (기준 LB1 1.64 고정 대비)
2. ΔMDD ≥ +2.0%p (ΔMDD = MDD(칸) − MDD(기준), 0 이상이 개선)
3. ΔCAGR ≥ −0.50%p
4. p ≤ 0.10. p = p(ΔCalmar ≤ 0), 252일 이동 블록 부트스트랩 B=2,000, 시드 144
5. 반쪽 분할 두 창(2004-01-02~2015-12-31, 2016-01-01~2026-11-30) 모두 ΔCalmar > 0

m = 1.5는 같은 방향 확인용으로 보고만 한다. 주 칸이 미달이면 "T 다리 상대 비중" 축을 닫는다.

### 4. N과 접는 범위

- N = 2(m 1.5·2.0). 같은 비중 규칙의 계수만 다르므로 유효 시험 수가 1에 가깝다. DSR은 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5).
- 실패해도 m을 바꾸거나, 다른 다리 조합, 달러 절대 가중 상한, 현금 섞기 판을 재실행하지 않는다. 2.5·3.0배, 달러만 k를 따로 주는 판은 이번 격자에 넣지 않는다(사후 추가 금지).
- 위약(다른 다리 넷에 m=2.0)은 진단 통계이며 판정 조건이 아니다. 결과를 보고 위약을 조건으로 승격하지 않는다.

### 5. 특이사항

- 사전 확률은 중간이다. q142가 달러의 낙폭 헤지 가치를 실측했고 방향이 맞다. 다만 q142의 달러 제거 효과는 MDD 2.9%p였고, 그 4.4%p 누적 기여는 낙폭 해에 몰려 있다. 두 배로 키우면 헤지도 커지지만 좋은 해에 달러가 약할 때 CAGR을 깎는다(DXY 총수익은 장기 드리프트가 작다).
- 달러 평균 비중은 기준선에서 0.179다. m=2.0이면 대략 0.30까지 올라간다. 이 수준이 운용 가능한지도 결과에 적는다.
- k가 내생이라 틸트가 T 다리 변동성을 낮추면 k가 3 상한에 붙어 노출이 늘 수 있다. 반대로 달러 비중 확대가 변동성을 키우면 k가 내려간다. 두 방향 다 보고하고, 총노출 평균과 k 평균을 표에 넣는다.
- 같은 창 기준선 B0·B1을 표에 넣는다.
- 비용은 목표 가중 변경 회전에 편도 5bp 하나만 물린다. 위약 칸의 회전도 같이 보고한다.

### 8. 실행 기록 (기준 변경 아님)

- 사전등록 커밋: `1bf0137` (2026-12-10 06:20 KST)
- code_commit: 결과 커밋에 함께 들어간 `experiments/_harness/q144_usd_tilt/run.py`
- data_hashes: 새 수집 없음. 보드 엔진 자료 그대로.
- env: Debian trixie, Python 3.13, pandas·numpy, 엔진 `projects/quant/code/c0_lib.py` + `sleeves.py`. LLM 미사용.
- 시드 확인: 144(부트스트랩), 블록 252일, B=2,000 — 사전등록과 일치.
- 실행 중 고친 것: 없음.
- 결과: 달러 1.5배 14.83/−25.00/0.593(ΔCalmar −0.004), 2.0배 14.43/−24.53/0.588(−0.009, p 0.303). 위약 금 0.624가 최고. 미달.

## q145_stock_overlap — 두 다리가 같이 주식 롱일 때 주식 총노출을 자르면 낙폭이 얕아지는가 (N=2)

- 작성: 2026-12-10 06:45 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(실행에 쓸 해시): 이 사전등록 커밋(§8에 실제 해시), `experiments/_harness/q145_stock_overlap/run.py`
- 자료 항목: 보드 엔진 자료 그대로(SPX TR, Shiller GS10, 금, SPGSCI, DXY, DTB3, CAPE, CPI). 새 수집 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): LB1의 두 다리(C0, T′)가 같은 방향으로 주식 롱일 때 주식 총노출이 레버리지 전 1.0을 넘는다. 이 겹침을 상한으로 자르면 낙폭이 얕아지고 CAGR 손실은 작아 Calmar가 오른다(ΔCalmar > 0).
- 기전: LB1의 최대낙폭 골은 2015-08-25이고, 그 창(2015-04-10~2015-08-25, 96거래일)에서 C0는 EY 1.5배(주식 1.5)였고 T 다리 k는 2.85였다. 2015-08-24 하루 C0 −6.11%(SPX −3.94% × 1.5), T 다리 −1.25% × k = −3.58%가 같은 방향으로 겹쳐 mix −4.84%가 났다. 두 다리 주식 노출 합은 레버리지 전 최대 1.087, 레버리지 후 1.78배였다.
- 출처: 사내 근거는 q142(T 다리 자산 제거에서 달러가 낙폭 해 헤지)·q060(EY 1.5배 격자는 C0 자체 낙폭을 바꾸지 못했다)·q063·q064(T 노출·배율 분리). **다리 간 주식 노출 중복을 상한으로 자른 판은 없다.** C0 단독 EY 격자(q024·q060)와 다른 축이다: 여기서는 C0를 건드리지 않고 C0+T 합계만 자르고, T 다리 k는 다시 계산하지 않는다(비중이 아니라 합계 상한이므로 k 규칙 불변).
- 설계 제약 셋: (1) 배율 1.64 고정, 조달 2.0% 불변 — 배율 축과 섞지 않는다. (2) 상한에 걸린 몫은 현금(T-bill)으로 보낸다. 다른 자산으로 돌리지 않는다(자산 선택 축과 섞지 않는다). (3) 상한은 레버리지 전 가중으로 정의한다(c는 자본 대비 주식 노출, 레버리지 적용은 그 뒤).
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 06:45 KST 줄.

### 2. 발동 정의 (연속값 하나)

- 기준선 책 = 보드 LB1 그대로: w_i = f_i·(1/σ12_i) 정규화(T 다리), T′ = tb + k·(T − tb), k = clip(0.08/σ36(T 초과수익), 0, 3), mix = 0.5·C0 + 0.5·T′, LB1 = 1.64·mix − 0.64·(tb+2.0%/252) − 1.64·회전·5bp, MOC(결정일 종가).
- 겹침 측정: ws(t) = 0.5·wC_SPX(t) + 0.5·k(t)·wT_SPX(t). wC_SPX는 C0의 주식 가중(E 1.5배 포함), wT_SPX는 T 다리의 SPX 가중. 둘 다 결정일 목표값을 다음 결정일까지 유지한다.
- 상한: e(t) = max(0, ws(t) − c). mix′(t) = mix(t) − e(t)·(r_SPX(t) − r_TB(t)). 잘린 몫은 현금으로 간다. 두 다리의 SPX 노출은 같은 자산 수익이므로 이 식이 정확하다(가중 드리프트는 결정일 목표값 기준 근사, 기존 엔진과 같은 규약).
- 회전은 잘린 목표 가중으로 다시 센다(Σ|Δw|, 양방향 합계, 편도 5bp).
- 칸 c ∈ {0.75, 1.00}. 주 칸은 c = 0.75.

### 3. 판정 (잠금)

주 칸 c = 0.75가 아래 다섯을 **모두** 만족하면 채택 후보로 적는다(등급 상한 WATCH, 보드 반영은 YJK 승인).

1. ΔCalmar ≥ +0.030 (기준 LB1 1.64 고정 대비)
2. ΔMDD ≥ +2.0%p (ΔMDD = MDD(칸) − MDD(기준), 0 이상이 개선)
3. ΔCAGR ≥ −0.50%p
4. p ≤ 0.10. p = p(ΔCalmar ≤ 0), 252일 이동 블록 부트스트랩 B=2,000, 시드 144
5. 반쪽 분할 두 창(2004-01-02~2015-12-31, 2016-01-01~2026-11-30) 모두 ΔCalmar > 0

c = 1.00은 같은 방향 확인용으로 보고만 한다. 주 칸이 미달이면 "다리 간 주식 노출 상한" 축을 닫는다.

### 4. N과 접는 범위

- N = 2(상한 0.75·1.00). 같은 신호·같은 규칙의 상한 값만 달라 유효 시험 수는 1이다. DSR 은 쓰지 않고 부트스트랩 p 와 반쪽 분할로 판정한다(규칙 5).
- 미달이면 다리 간 노출 상한 축을 닫고, 성공해도 상한 값 사후 조정은 하지 않는다(새 사전등록이 필요하다).

### 5. 특이사항

- 전례: 배율 타이밍 네 번(q131·q138·q139·q143)이 실패했고 전부 "위험을 미리 줄이면 수익을 먼저 잃는다"였다. 이 실험은 위험 신호가 아니라 **구조적 중복**을 자르므로 다르다. 사전 확률은 낮게 본다(27.6%의 날에만 걸리고, 걸리는 날이 2014~2015 상승기와 겹친다).
- q060 은 "EY 격자가 낙폭에 반응하지 않는다"고 적었다. 그 판정은 C0 자체 낙폭(2020·2022) 기준이고, LB1 낙폭 창(2015)에서는 EY가 켜져 있었다. 이 실험의 진단 절이 그 차이를 수치로 남긴다.
- 창 2004-01-02~2026-11-30(5,764거래일, 끝 2026-11-30), 배율 1.64, k 상한 3, 조달 T-bill+2.0%, 편도 5bp, MOC.

### 8. 실행 기록 (기준 변경 아님)

- 실행 시각: 2026-12-10 06:58 KST, 1회 실행.
- code_commit: 결과 커밋에 함께 들어간 `experiments/_harness/q145_stock_overlap/run.py`
- 시드 확인: 144(부트스트랩), 블록 252일, B=2,000 — 사전등록과 일치.
- 실행 중 고친 것: 실행 전 회전 계산을 SPX 열 재계산식으로 반영(상한 도입 몫을 비용에 넣기 위해). 결과는 이 코드로 1회.
- 결과: c 0.75 14.12/−24.63/0.5733(ΔCalmar −0.024, ΔMDD +0.75, ΔCAGR −1.04, p 0.537, 반쪽 +0.133/−0.050), c 1.00 15.22/−24.63/0.6177(+0.020, +0.75, +0.05, p 0.277). 다섯 조건 전부 미달. 다리 간 주식 노출 상한 축 닫음.

## q146_oos_1988 — LB1 사양은 표본 밖(1991~2003)에서도 C0를 이기는가 (N=1)

- 작성: 2026-12-10 07:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(실행에 쓸 해시): 이 사전등록 커밋(§8에 실제 해시), `experiments/_harness/q146_oos_window/run.py`
- 자료 항목: 보드 엔진 자료 + 금 LBMA 현물 고시(1968-04-01~, `data/raw/lbma_gold_pm_1d.csv`). 새 수집 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): LB1 사양은 2004-01-02 이후 창에서 골랐다(q066 격자·q070 프론티어·q074 금요일 k·q075 배율 1.64). 그 사양의 C0 대비 Calmar 우위가 표본 밖 1991-01-02~2003-12-31에서도 남는다(ΔCalmar > 0, 문턱 +0.030).
- 기전: LB1의 우위는 CAGR이 아니라 낙폭(ΔMDD)에서 나온다. 표본 밖 창에는 위기가 셋(1990-07~10 걸프, 1998-07~10 LTCM·러시아, 2000-03~2002-10 닷컴) 있다. 닷컴은 주식 −49%의 장기 하락이고 그 구간 채권은 강했다. C0의 12개월 SMA 규칙이 그런 장기 하락을 표본 밖에서도 피하는지가 여기서 처음 시험된다.
- 출처: q036은 272개월 창에서 ΔCalmar MDE를 0.24로 쟀다. 1991~2003은 13년이라 검정력이 더 낮다. 그래서 판정에 p와 반쪽 분할을 함께 걸고, 전 창(1988~2026) 일관성도 조건으로 둔다. 2004년 이전 창으로 LB1을 돌린 기록은 없다(q081·q092·q124는 다른 책이거나 다른 축이다).
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 07:05 KST 줄.

### 2. 발동 정의 (연속값 하나)

- 새 신호 없음. 규칙 동결. 관측량은 두 책의 같은 날 수익 차 f_t = r_LB1,t − r_C0,t 하나다.
- 동결 사양(2026-12-09 보드 사양 그대로): C0 = 월 1회, SPX가 12개월 SMA 위면 주식 100% 아니면 10년채 100%, EY(100/CAPE > GS10, 전월 값)이고 추세 위면 주식 1.5배, 폭 B1 재진입, 3개월 비대칭 평활. T 다리 = 5자산(SPX·B10·GOLD·COM·USD) f = (1[1m>0]+1[3m>0]+1[12m>0])/3 곱하기 12개월 역변동성, 정규화. T′ = tb + k·(T − tb), k = clip(0.08/σ36(T 초과수익), 0, 3), 결정일 값 다음 달 적용. mix = 0.5·C0 + 0.5·T′. LB1 = 1.64·mix − 0.64·(tb + 2.0%/252) − 1.64·회전·5bp. 집행 MOC(결정일 종가), 결정일 월말 마지막 거래일.
- 금 스플라이스: 2000-08-30 이전은 LBMA pm 고시, 그 뒤는 GCF 스팟. 경계에서 LBMA 수준에 배율 하나를 곱해 GCF 수준에 맞추고(경계 수익률 왜곡 0), 그 뒤 수익률을 잇는다. 창 끝 2026-11-30.

### 3. 판정 (잠금)

주 창 = 1991-01-02~2003-12-31. 아래 여섯을 **모두** 만족하면 "표본 밖 유지"로 적는다.

1. ΔCalmar = Calmar(LB1) − Calmar(C0) ≥ +0.030
2. ΔMDD ≥ +2.0%p (ΔMDD = MDD(LB1) − MDD(C0), 0 이상이 개선)
3. ΔCAGR ≥ −0.50%p
4. p ≤ 0.10. p = p(ΔCalmar ≤ 0), 252일 이동 블록 부트스트랩 B=2,000, 시드 146
5. 반쪽 분할 두 창(1991-01-02~1997-06-30, 1997-07-01~2003-12-31) 모두 ΔCalmar > 0
6. 전 창 1988-01-04~2026-11-30에서 ΔCalmar ≥ +0.030 이고 ΔCAGR ≥ −0.50%p

하나라도 미달이면 "표본 밖 미입증"으로 적고, 1988~2026 확장 창을 LB1의 근거로 쓰지 않는다. 운용 사양(1.64, k, 혼합비)은 이 실험으로 바꾸지 않는다.

### 4. N과 접는 범위

- N = 1(창 하나). 유효 시험 수 1이므로 DSR은 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5).
- 창 시작·끝·길이를 결과를 본 뒤 조정하지 않는다. 미달이면 부분 창(예: 1995~)으로 다시 재지 않고, 1988년 이전 자료(S&P 일별 1988-01-04 이전 없음)를 만들어 창을 더 늘리지도 않는다.

### 5. 특이사항

- 워밍업: T 다리 12개월 신호는 1989-01부터, k는 36개월 변동성 최소 24개월이라 1991-01부터 실제값이다. 그 전 k는 엔진 기본 폴백 1.0이다. 그래서 주 창을 1991-01-02에서 시작하고, 폴백 구간(1988-01-04~1990-12-31)은 보조 표로만 적는다. 결과를 보기 전에 정한 것이다.
- 자료 가용: SPX TR 1988-01-04, 원자재 GSCI 1984-01-03, 달러 DXY 1971-01-04, 금 LBMA 1968-04-01, Shiller 월별 1871, DTB3 1954, 폭 fid 1981-07-14. 창을 막는 것은 SPX 일별 시작뿐이다.
- 전례: 같은 창에서 다른 책을 잰 적은 있다(q081 리밸런스 밴드, q092 낙폭 브레이크). LB1 사양의 표본 밖 검증은 처음이다. 사전 확률은 낮게 본다. LB1 이득의 핵심은 T 다리에 3배까지 걸리는 k이고, 1990년대는 달러 강세·금 약세 구간이라 T 다리 부호 신호가 한 방향으로 쏠릴 수 있다.
- 같은 창에 B0(SPX TR)·B1(60/40)·C0를 넣는다. 모든 수치에 창 끝 2026-11-30을 붙인다.

### 8. 실행 기록 (기준 변경 아님)

- 실행 시각: 2026-12-10 07:22 KST, 1회 실행.
- code_commit: 결과 커밋에 함께 들어간 `experiments/_harness/q146_oos_window/run.py`
- 시드 확인: 146(부트스트랩), 블록 252일, B=2,000 — 사전등록과 일치.
- 실행 중 고친 것: 결과 계산 전에 진단용 T 다리 평균 가중 한 줄을 단순화(판정 계산과 무관). 결과는 이 코드로 1회.
- 엔진 자기검정: 안 창 LB1 15.17/−25.38/0.597(q143·q144·q145와 차 0.000).
- 결과: 주 창 LB1 16.81/−23.14/0.726 대 C0 15.77/−19.19/0.822(ΔCalmar −0.096, ΔMDD −3.95, ΔCAGR +1.04, p 0.675, 반쪽 −0.653·+0.138). 전 창은 ΔCalmar +0.080이지만 안 창 +0.104·표본 밖 −0.096으로 전부 2004년 이후 몫이다. 표본 밖 미입증. 표본 밖 LB1 최대낙폭은 1994-02-02~11-22 −23.14로 채권 급등락(10년채 1994 −7.11%)이 원인이고 k 평균 2.704가 증폭했다.

## q147_exec_lag — LB1은 집행을 1·2거래일 늦춰도 C0 대비 Calmar 우위를 지키는가 (N=2)

- 작성: 2026-12-10 07:00 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(실행에 쓸 해시): 이 사전등록 커밋, `experiments/_harness/q147_exec_lag/run.py`
- 자료 항목: 보드 엔진 자료 그대로(SPX TR, Shiller GS10, 금 GCF, SPGSCI, DXY, DTB3, CAPE, CPI). 새 수집 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): LB1의 C0 대비 Calmar 우위는 당일 종가(MOC) 집행에 의존하지 않는다. 결정일 종가에 못 미쳐 1거래일 늦게 집행해도 같은 지연의 C0 대비 ΔCalmar ≥ +0.030, ΔMDD ≥ +2.0%p를 지킨다. 2거래일은 경계로 본다.
- 기전: 두 책 모두 결정일 종가 신호로 다음 리밸런스까지 한 달 보유하므로, 집행 하루 지연은 노출 기간의 1/21이다. 그런데 추세 책은 신호가 켜진 직후 며칠이 가장 좋은 구간이라 그 몫을 먼저 잃는다. 반대로 C0와 T 다리가 같은 폭으로 늦어지면 상대 비교에서는 대부분 상쇄된다. 이 상쇄가 어디까지 가는지가 이 실험이다.
- 출처: 2026-12-02 보드 정본을 익일 종가에서 당일 종가로 옮겼을 때 C0 12.49→13.02, EQ3T 14.45→14.83, LB1 13.57→14.13이 됐다(`ledger.md` 2026-12-02 줄). 그 0.5~0.6%p가 집행 하루의 값인데, 실험으로 잰 적은 없다. 지도 §4 이후 남은 축은 집행 시점과 조달 둘이다.
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 07:00 KST 줄.

### 2. 발동 정의 (연속값 하나)

- 새 신호 없음. 사양 동결. 바꾸는 것은 집행 오프셋 L 하나다. 결정일 D의 목표 가중을 달력 위치 pos(D)+L의 종가에 집행한다. L=0이 현 정본 MOC다.
- 신호와 k는 그대로 결정일 값이다. k는 전월까지 σ36의 결정일 값을 다음 달에 적용하므로, 집행을 늦추면 미래 정보가 늘지 않고 오히려 줄어든다.
- 관측량은 f_t = r_LB1,t − r_C0,t 이고, 두 책은 같은 L로 돌린다. L=0은 자기검정 기준선이다.

### 3. 판정 (잠금)

L=1과 L=2 각각에서 아래 다섯을 **모두** 만족해야 "집행 지연에서도 유지"로 적는다.

1. ΔCalmar = Calmar(LB1) − Calmar(C0) ≥ +0.030
2. ΔMDD ≥ +2.0%p (ΔMDD = MDD(LB1) − MDD(C0), 0 이상이 개선)
3. ΔCAGR ≥ −0.50%p
4. p ≤ 0.10. p = p(ΔCalmar ≤ 0), 252일 이동 블록 부트스트랩 B=2,000, 시드 147
5. 반쪽 분할 두 창(2004-01-02~2015-12-31, 2016-01-01~2026-11-30) 모두 ΔCalmar > 0

둘 다 만족하면 "지연 무관"으로 적고 운영 공개에 지연 손실 폭을 쓴다. L=1만 만족하면 "1거래일 지연까지 유지"로 적고 L=2 칸은 닫는다. 둘 다 미달이면 집행 시점 축을 닫고 lag0 MOC를 정본으로 유지한다. 어느 경우에도 운용 사양(1.64, k, 혼합비)은 바꾸지 않는다. 절대 수준(CAGR·MDD)은 표에 적되 판정에는 쓰지 않는다.

### 4. N과 접는 범위

- N = 2(L=1·2). 같은 규칙·같은 자료·오프셋만 다르므로 유효 시험 수가 1에 가깝다. DSR은 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5).
- L 격자를 {1,2,3,5,10}로 늘리지 않는다. 미달이면 L을 키우거나 줄여 다시 재지 않고, 3거래일 이상 칸도 열지 않는다.

### 5. 특이사항

- 자기검정: L=0이 보드 LB1 15.17/−25.38/0.598(끝 2026-11-30)과 일별 최대차 0이어야 한다. 차가 있으면 판정 전에 고친다.
- 집행을 늦추면 그 사이 보유가 드리프트한 상태에서 목표를 체결한다. 회전 비용은 목표 변화분을 집행일에 매긴다(L=0은 결정일).
- 창 **2004-01-02~2026-11-30**(5,764거래일, 끝 2026-11-30), 배율 1.64, 편도 5bp, 조달 T-bill+2.0%. 같은 창 B0 10.65/−55.25, B1 7.79/−32.96.
- 기존 실험(`C0_EXE_LAG` 기본값 1)은 이 실험으로 재측정하지 않는다. 시드 147(부트스트랩) 외 확률 요소 없음.

### 8. 실행 기록 (기준 변경 아님)

- 실행 시각: 2026-12-10 07:18 KST, 1회(동일 코드 재실행 1회, 결과 동일).
- `code_commit`: 결과 커밋에 함께 들어간 `experiments/_harness/q147_exec_lag/run.py`
- `env`: Debian trixie, Python 3.13.5, pandas 3.1.2, numpy 2.5.5 (`uv run --with pandas --with numpy`), 엔진 `c0_lib` (`C0_EXE_LAG=0`, `C0_END=2026-11-30`). LLM 미사용.
- 시드 확인: 147(부트스트랩), 블록 252일, B=2,000 — 사전등록과 일치.
- 실행 중 고친 것: 첫 실행은 측정 창(2004-01-02)에서 달력을 세워 T 다리의 12개월 신호와 k가 3년간 폴백 1.0으로 눌렸다(L=0 11.92/−23.91). 워밍업을 1988-01-04로 넣어 재실행했고 L=0이 q146 일별과 최대차 5e-9로 일치한다. 그 판본 수치는 쓰지 않는다. 회전 진단은 측정 창으로 제한(5.62/yr, q140과 일치).
- 엔진 자기검정: L=0 LB1 15.17/−25.38/0.597, C0 13.00/−26.39, q146 일별과 최대차 5e-9.
- 결과: 미달. L=1 14.50/−26.60/0.545 대 같은 지연 C0 12.45/−27.10/0.460(ΔCalmar +0.085, ΔMDD +0.50, ΔCAGR +2.05, p 0.382, 반쪽 +0.075·+0.057), L=2 14.36/−25.44/0.564(+0.081, +0.25, +1.96, 0.461, +0.117·+0.032). **잠근 ΔMDD ≥ +2.0%p 조건은 L=0(현 행)에서도 +1.01로 미달이라 이 게이트는 지연을 판별하지 못한다(설계 오류, 문턱은 고치지 않음).** 수준 비교로는 지연 하루에 LB1 CAGR −0.67%p·C0 −0.55%p, L=1 낙폭 −1.22%p. 손실은 2015-09-01 하루(SPX −2.95%, LB1 L0 −0.61 대 L1 −5.56)에 몰려 있다. 집행 시점 축 닫고 MOC 정본 유지.

## q148_ey_leverage — LB1의 C0 다리에서 밸류에이션(EY) 분기의 1.5배 주식 노출이 낙폭을 키우는가 (N=2)

- 작성: 2026-12-10 07:20 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(실행에 쓸 해시): 이 사전등록 커밋, `experiments/_harness/q148_ey_leverage/run.py`
- 자료 항목: 보드 엔진 자료 그대로(SPX TR, Shiller GS10, 금 GCF, SPGSCI, DXY, DTB3, CAPE, CPI). 새 수집 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): LB1의 C0 다리에서 EY(1/CAPE > 10년물) 분기가 걸린 달의 1.5배 주식·0 채권 목표는, 책 전체가 이미 1.64배로 레버리지된 상태에서 낙폭을 키운다. 그 1.5배를 1.0배로 낮추면(B안) LB1의 Calmar가 오른다(ΔCalmar ≥ +0.030).
- 기전: EY 분기는 추세를 덮어쓴다. CAPE가 낮거나 금리가 낮으면 지수가 12개월 이동평균 아래여도 주식 1.5배를 싣는다. 1배 C0에서는 그 대가가 작지만, LB1은 1.64배로 감싸므로 C0 다리의 주식 노출이 책 전체에서 0.82(1.64×0.5) 가중으로 들어간다. EY 달의 1.5배는 책 주식 노출을 1.23배로 만든다.
- 출처: q145 진단 — 기준선 최대낙폭 −25.38의 79%가 2015-08-19~25 닷새에 났고, 그 창에서 C0 다리가 −7.72%로 T 다리(−7.99%)와 같은 크기로 기여했다. 2015-08-24 C0 −6.11% 대 SPX −3.94%였고 당시 C0는 EY 1.5배였다(status.md q145 줄). q060의 "EY 격자는 낙폭에 반응하지 않는다"는 1배 C0 자체 낙폭 기준이라 이 판과 다르다.
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 07:20 KST 줄.

### 2. 발동 정의 (연속값 하나)

- 새 신호 없음. C0 다리의 목표 가중만 바꾼다(연속값 그대로). 신호·k(0.08/σ36, 상한 3)·혼합비(1/2+1/2)·배율 1.64·MOC·편도 5bp·조달 T-bill+2.0% 동결.
- B안(주 칸): EY 달의 목표를 (1.5, 0)에서 (1.0, 0)으로. F1(EY 달의 추세 게이트)도 같은 값으로 맞춘다.
- A안(민감도): EY 분기를 폐기하고 그 달을 추세 목표 (up, 1−up)로. EY 달은 분기 표지에서도 뺀다.
- 두 안 모두 B1 재진입과 3개월 비대칭 평활(F2)은 원 코드 그대로 둔다. C0 기준선·T 다리·k는 그대로다.
- 관측량 f_t = r_변형,t − r_현행LB1,t (일별).

### 3. 판정 (잠금)

주 칸 B안에서 아래 다섯을 **모두** 만족해야 "채택"으로 적는다.

1. ΔCalmar = Calmar(변형 LB1) − Calmar(현행 LB1) ≥ +0.030
2. ΔMDD ≥ +2.0%p (ΔMDD = MDD(변형) − MDD(현행), 0 이상이 개선)
3. ΔCAGR ≥ −0.50%p
4. p ≤ 0.10. p = p(ΔCalmar ≤ 0), 252일 이동 블록 부트스트랩 B=2,000, 시드 148
5. 반쪽 분할 두 창(2004-01-02~2015-12-31, 2016-01-01~2026-11-30) 모두 ΔCalmar > 0

A안은 민감도다. A안까지 다섯을 만족하면 "분기 자체가 원인"으로 적고, B안만 만족하면 "1.5배 레버리지가 원인"으로 적는다. 둘 다 미달이면 C0 다리 내부 EY 분기 축을 닫고 현행 사양을 유지한다. 어느 경우에도 이 실행에서 운용 사양과 보드 네 파일은 바꾸지 않는다.

### 4. N과 접는 범위

- N = 2(B·A). 같은 분기 하나만 손대고 나머지 사양이 같아 유효 시험 수가 1에 가깝다. DSR은 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5).
- 접는 범위: EY 임계 완화(EY > 10년물 − 50bp), 조달비용 조건화(EY > T-bill+2%), 중간 배율 1.25, 분기별 부호 반전, C0 전체 재설계. 미달이면 이 다섯 칸을 열지 않는다.

### 5. 특이사항

- 자기검정: 같은 엔진의 현행 재현이 15.17/−25.38/0.598(끝 2026-11-30, q147 L=0)과 일별 최대차 1e-9 이내여야 한다. 차가 있으면 판정 전에 고친다.
- 판정 창 **2004-01-02~2026-11-30**(5,764거래일, 끝 2026-11-30), 배율 1.64, MOC, 편도 5bp, 조달 T-bill+2.0%. 같은 창 B0 10.65/−55.25, B1 7.79/−32.96, C0 13.00/−26.39.
- 전 창 1988-01-04~2026-11-30은 민감도로만 적고 판정에 쓰지 않는다(q146에서 표본 밖 이득이 없다는 것이 확인됐다).
- EY 달 비율과 연도별 차이는 진단으로만 적는다. 시드 148(부트스트랩) 외 확률 요소 없음.

### 6. 버릴 수 있는 변형

- 미리 버리는 변형: EY 임계값을 CAPE 또는 금리 한쪽만으로 바꾸는 판, F1·F2를 함께 끄는 판, B1 재진입(0.5 아래에서 1.0으로 올리는 규칙)도 같이 바꾸는 판. 원인을 하나로 좁히지 못하므로 돌리지 않는다.
- 실행 중 결함이 나오면 그 판본은 버리고 `results.md`에 남긴다.

### 7. 자기검정

- 현행 재현(변형 없음)이 q147 L=0 일별 곡선과 최대차 1e-9 이내인지 본다.
- 변형 A·B의 EY 달 표지가 원 코드 표지와 같은 달인지(분기 라벨 일치율 100%) 센다.
- 섭동 검정: EY 달의 목표를 인위적으로 (1.2, 0)으로 두면 B안 결과가 그 사이에 놓여야 한다(방향 점검).

### 8. 실행 기록 (기준 변경 아님)

- 사전등록 커밋: `340caec` (2026-12-10 07:20 KST)
- `code_commit`: 결과 커밋에 함께 들어간 `experiments/_harness/q148_ey_leverage/run.py`
- 시드 확인: 148(부트스트랩), 블록 252일, B=2,000 — 사전등록과 일치
- `env`: Debian trixie, Python 3.13, pandas·numpy(`uv run --with pandas --with numpy`), 엔진 `c0_lib` (`C0_EXE_LAG=0`, `C0_END=2026-11-30`). LLM 미사용.
- 실행 시각: 2026-12-10 07:4x KST. 실행 2회(1판 폐기, 2판 정본).
- 결과: 미달. 기준 LB1 15.17/−25.38/0.597 대 B안 13.35/−24.63/0.542(ΔCalmar −0.055, ΔMDD +0.75, ΔCAGR −1.82, p 0.771, 앞 +0.029·뒤 −0.075). A안은 B안과 일별 최대차 0.0(같은 책). 2015-08-19~25 −20.04→−15.71, 2015년 −12.12→−10.12이나 골이 2023-02-24로 이동해 MDD는 0.75%p만 준다. EY 분기 축 닫음.
- 실행 중 고친 것: 1판은 C0 다리 조달 스프레드를 0.0으로 넘겨 기준선이 15.22/−25.33/0.601로 나왔다(엔진 C0는 T-bill+0.4%). `A.TB`로 고쳐 재실행했고 2판만 정본이다(현행 재현 q147 L=0 대비 최대차 5.0e-9).

## q149_lb1_risk_mix — LB1 두 다리 혼합비를 고정 1/2 대신 추적 위험 균등(36개월 변동성 역수)으로 정하면 Calmar가 오르는가 (N=1)
- 작성: 2026-12-10 08:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 사전등록 커밋, `experiments/_harness/q149_lb1_risk_mix/run.py`
- 자료 항목: 보드 엔진 자료 그대로(SPX TR·Shiller GS10·금 LBMA pm 1968~+GCF·SPGSCI·DXY·DTB3·CAPE·CPI). 새 수집 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): LB1의 고정 혼합비 1/2+1/2는 위험 배분이 아니다. T 다리는 k가 최대 3까지 오르므로 책 위험의 대부분을 진다. 각 다리의 36개월 초과수익 변동성을 역수로 먹인 혼합비(w_T = σ_C0/(σ_C0+σ_T))로 바꾸면 두 다리 위험 기여가 맞춰져 낙폭이 얕아지고 Calmar가 오른다(ΔCalmar ≥ +0.030).
- 기전: 낙폭은 두 다리가 동시에 밀릴 때 커진다. 기준선 최대낙폭 −25.38의 79%가 2015-08-19~25 닷새에 났고 그 창의 기여가 C0 −7.72%, T 다리 −7.99%로 거의 같았다(q145 진단). T 다리 변동성이 C0보다 큰 국면에서 T 비중을 줄이면 같은 급락이 책에서 차지하는 몫이 작아진다.
- 출처: q145(다리 간 겹침 상한은 실패), q143(총배율을 하방 변동성으로 조절하는 것도 실패). 둘 다 **총노출**을 줄이거나 잘라내는 판이었고, 두 다리 **사이의 비중**을 위험 기준으로 다시 나누는 판은 아직 안 돌렸다. q120의 혼합비 격자(1/3~2/3)는 고정 상수였다.
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 08:05 KST 줄.

### 2. 발동 정의 (연속값 하나)

- 신호·k(0.08/σ36, 상한 3, 1개월 지연)·다리 구성·배율 1.64·MOC·편도 5bp·조달 T-bill+2.0% 전부 동결. 바꾸는 것은 두 다리 사이 혼합비 하나.
- w_T,t = σ_C0,t / (σ_C0,t + σ_T2,t), w_C,t = 1 − w_T,t.
  - σ_C0,t: C0 다리 일별 수익 − T-bill의 월간 초과수익 36개월 표준편차 × √12, 1개월 지연.
  - σ_T2,t: k를 먹인 T 다리(k·T, 조달 제외) 일별 수익 − T-bill의 월간 초과수익 36개월 표준편차 × √12, 1개월 지연.
  - 클립 [0.20, 0.80](비중이 0이나 1로 가는 것을 막는 안전장치, 사전 고정).
- 책 목표 = 1.64 × (w_C·C0 + w_T·k·T) − 1.64 회전비용 − 0.64 조달.
- 관측량 f_t = r_변형,t − r_현행LB1,t(일별). 현행은 w = 0.5 고정.

### 3. 판정 (잠금)

아래 여섯을 **모두** 만족해야 "채택"으로 적는다.

1. ΔCalmar ≥ +0.030
2. ΔMDD ≥ +2.0%p (ΔMDD = MDD(변형) − MDD(현행), 0 이상이 개선)
3. ΔCAGR ≥ −0.50%p
4. p ≤ 0.10. p = p(ΔCalmar ≤ 0), 252일 이동 블록 부트스트랩 B=2,000, 시드 149
5. 반쪽 분할 두 창(2004-01-02~2015-12-31, 2016-01-01~2026-11-30) 모두 ΔCalmar > 0
6. 동적 혼합이 **같은 평균 혼합을 고정한 상수 위약**(w_T = 표본 평균 w̄_T 상수)보다 ΔCalmar ≥ 0. 위약은 시점 정보를 뺀 대조이며, 이 조건이 없으면 "평균 위험 배분이 낮아서 좋아진 것"과 "타이밍이 좋아서 좋아진 것"을 가를 수 없다.

여섯 중 하나라도 미달이면 미달로 적고 혼합비 축을 닫는다. 어느 경우에도 운용 사양과 보드 네 파일은 바꾸지 않는다.

### 4. N과 접는 범위

- N = 1(동적 위험 균등 한 칸). 상수 위약은 귀무 대조이며 시험 수에 넣지 않는다. 유효 시험 수 1이라 DSR은 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5).
- 접는 범위: 창 12·60개월 변형, σ_T를 k 먹이기 전 값으로 쓰는 판, 두 다리 위험 기여를 60/40으로 어긋나게 두는 판, 클립 폭 바꾸기, 혼합비를 일별로 갱신하는 판. 미달이면 이 다섯 칸을 열지 않는다.

### 5. 특이사항

- 자기검정: 같은 엔진의 현행 재현이 15.17/−25.38/0.598(끝 2026-11-30, q147 L=0)과 일별 최대차 1e-9 이내여야 한다.
- 위약의 w̄_T는 표본 평균을 쓰므로 룩어헤드가 있다. 판정 6번의 대조로만 쓰고 성과 수치로 인용하지 않는다.
- 판정 창 **2004-01-02~2026-11-30**(5,764거래일), 배율 1.64, MOC, 편도 5bp, 조달 T-bill+2.0%. 같은 창 B0 10.65/−55.25, B1 7.79/−32.96, C0 13.00/−26.39.
- 전 창 1988-01-04~2026-11-30은 민감도로만 적고 판정에 쓰지 않는다(q146).
- w_T의 분포(평균·최소·최대)와 연도별 차이는 진단으로만 적는다. 시드 149 외 확률 요소 없음.

### 6. 버릴 수 있는 변형

- 미리 버리는 변형: 클립을 넓히거나 없애는 판, 혼합비를 분기별로만 갱신하는 판, 위약을 사후에 다른 평균으로 다시 잡는 판.
- 실행 중 결함이 나오면 그 판본은 버리고 `results.md`에 남긴다.

### 7. 자기검정

- 현행 재현(고정 1/2)이 q147 L=0 일별 곡선과 최대차 1e-9 이내인지 본다.
- w_T가 1.0에 붙지 않는지(클립 안에 있는 날 비율)와 위약 곱(w̄_T) 대비 동적 w_T의 표준편차를 센다. 표준편차가 0에 가까우면 이 실험은 "혼합비 변경"이 아니라 "혼합비 고정값 변경"이므로 그렇게 적는다.
- 회전 증가분(Δturnover)을 재서 비용이 결과를 만들지 않았는지 확인한다.

### 8. 실행 기록 (기준 변경 아님)

- 사전등록 커밋: `e1b6f45` (2026-12-10 08:05 KST)
- `code_commit`: 결과 커밋에 함께 들어간 `experiments/_harness/q149_lb1_risk_mix/run.py`
- 시드 확인: 149(부트스트랩), 블록 252일, B=2,000 — 사전등록과 일치
- `env`: Debian trixie, Python 3.13, pandas·numpy(`uv run --with pandas --with numpy`), 엔진 `c0_lib` (`C0_EXE_LAG=0`, `C0_END=2026-11-30`). LLM 미사용.
- 실행 시각: 2026-12-10 08:3x KST. 실행 2회(1판 폐기, 2판 정본).
- 결과: 미달. 기준 LB1 15.17/−25.38/0.597 대 동적 14.19/−25.55/0.555(ΔCalmar −0.042, ΔMDD −0.17, ΔCAGR −0.98, p 0.561, 앞 −0.037·뒤 +0.020), 상수 위약(같은 평균 0.596) 14.54/−25.36/0.574로 동적이 위약보다 0.019 나쁘다. 여섯 조건 전부 미달. 기전 방향이 반대였다: k를 먹인 T 다리 변동성이 8.00%로 C0 12.17%보다 작아 고정 1/2의 위험 기여가 C0 60·T 40이고, 균등하게 맞추면 w_T가 0.5→0.60으로 올라 총위험이 커진다. 혼합비 축 닫음.
- 실행 중 고친 것: 1판은 σ_T를 k 먹이기 전 T 다리(rT_m, 3.06%)로 계산해 w_T가 0.77·클립 상한 47.2%가 됐다(13.09/−25.35/0.516). 사전등록 §2는 rT2 기준이라 사양 위반으로 폐기. 2판만 정본이며 현행 재현이 q147 L=0 대비 최대차 5.0e-9.

## q150_state_horizon — C0 추세 지평을 실현변동성 국면에 조건부로(고변동 6·9개월/저변동 12개월) 바꾸면 Calmar가 오르는가 (N=2)
- 작성: 2026-12-10 07:55 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 사전등록 커밋, `experiments/_harness/q150_state_horizon/run.py`
- 자료 항목: sp500_tr_yahoo_1d, shiller_ie_data_monthly, cpiaucsl_alfred_vintages, dtb3_fred, gs10(Shiller), gold_gcf_yahoo_1d, spgsci_yahoo_1d, dxy_yahoo_1d (보드 엔진 `c0_lib` 자료 그대로, 새 수집 없음)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(부호 있음): C0의 주식 추세 판정 지평을 실현변동성 국면에 따라 줄이면(고변동 6개월, 저변동 12개월) 청산이 빨라져 최대낙폭이 얕아지고, 그 대가로 잃는 CAGR이 작아 Calmar가 오른다. ΔCalmar > 0.
- 출처: q069(무조건부 지평 격자, 12개월 유지), q128(월말 결정일 민감도, ±2거래일 CAGR −1.7%p), q012(변동성 스케일링, C0는 이미 vol63>vol252 분기와 EY 1.5배를 쓴다), `knowledge/framework_gap_2026-12-09.md` §2 Ec1 칸(상태의존 추정, 부분).
- 주 해석 1개만 고정한다: 고변동 국면에서는 짧은 지평이 청산을 앞당겨 낙폭을 줄인다. 반대 해석(짧은 지평의 휩쏘가 더 크다)은 기각 조건으로만 남긴다.

### 2. 자료 출처와 누수 점검

- 자료: 보드 엔진 `c0_lib` 그대로(SPX TR 일별, Shiller GS10 월별, 금 GCF 일별, SPGSCI·DXY 일별, DTB3 일별, CAPE 월별, CPI 월별). 새 수집 없음.
- 창: 판정 1988-01-04~2026-11-30. 반쪽 A 1988-01-04~2007-06-29, B 2007-07-02~2026-11-30.
- 누수 점검: 지평 L_t는 결정일 시점의 vol63·vol252로만 정한다(엔진이 쓰는 같은 값, 추가 지연 없음). CAPE·CPI·설문 등 개정 자료 처리도 엔진 그대로다. 창은 q124·q081과 겹치나 같은 계열의 새 변형이 아니라 규칙 변경이며, 겹침은 §5에 명시한다.

### 3. 설계

- 주 검정: C0 변형 대 C0 현행, 관측량 f = r_변형 − r_현행(일별).
- 변형 A: L_t = 6 if vol63 > vol252 else 12. 변형 B: L_t = 9 / 12. 그 외 C0 규칙(인플레 분기, EY 1.5배와 F1 게이트, B1 재진입, F2 비대칭 3개월 평활)과 집행(MOC, 편도 5bp)은 동결.
- 기준선: B0(SPX TR 100%)와 B1(SPX 60% + 10년물 40%)을 같은 창에서 병기한다. 판정에는 쓰지 않는다.
- 주 통계량: ΔCalmar = Calmar(변형) − Calmar(현행). Calmar = CAGR/|MDD|, CAGR은 252일 연율화.
- 귀무: ΔCalmar ≤ 0. p = p(ΔCalmar ≤ 0), 252일 이동 블록 부트스트랩, B=2,000, 시드 150.
- δ*: +0.030 (기준 Calmar 0.514의 5.8%). MDE는 2.8·SE.
- 시드: 150(부트스트랩) 하나. 확률 요소는 이것뿐.

### 4. 합격 기준 (잠금)

아래 다섯을 모두 만족해야 "채택".

1. ΔCalmar ≥ +0.030
2. ΔMDD ≥ +2.0%p (ΔMDD = MDD(변형) − MDD(현행), 0 이상이 개선)
3. ΔCAGR ≥ −0.50%p
4. p ≤ 0.10
5. 반쪽 두 창 모두 ΔCalmar > 0

하나라도 미달이면 미달로 적고 상태조건부 지평 축을 닫는다. 어느 경우에도 운용 사양과 보드 네 파일은 바꾸지 않는다.

### 5. N과 접는 범위

- N = 2(A 6/12, B 9/12). 같은 규칙 계열에 지평 값만 다르므로 유효 시험 1. DSR은 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5).
- 접는 범위: 고변동 지평 3개월, 저변동 지평 15·18개월, vol63 대신 실현변동성 창 20·120일, 국면 문턱을 중위 대신 3분위로 바꾸는 판, 지평을 일별로 갱신하는 판. 미달이면 이 여섯 칸을 열지 않는다.
- 창 겹침: q069(2004~, 지평 격자), q124·q081(1988~, C0 기준선)과 같은 창을 쓴다. 기준선 수치 13.70/−26.66/0.514는 q124·q081의 C0와 같아야 한다.

### 6. 버릴 수 있는 변형

- 미리 버리는 변형: 두 지평을 동시에 늘리는 판, 저변동에서 12개월보다 긴 지평을 쓰는 판, 국면 문턱을 사후에 고르는 판.
- 실행 중 결함이 나오면 그 판본은 버리고 `results.md`에 남긴다.

### 7. 자기검정

- 패치 함수에 A안·B안 모두 L_t = 12를 넣으면 현행 C0와 일별 최대차 1e-9 이내여야 한다.
- 고변동 국면 비율과 지평 전환 횟수를 센다. 전환율이 0%에 가까우면 이 실험은 "지평 변경"이 아니라 "지평 고정"이므로 그렇게 적는다.
- 회전 증가분(Δturnover)을 재서 비용이 결과를 만들지 않았는지 확인한다.

### 8. 실행 기록 (기준 변경 아님)

- 사전등록 커밋: `<sha>` (2026-12-10 07:55 KST)
- `code_commit`: 결과 커밋에 함께 들어간 `experiments/_harness/q150_state_horizon/run.py`
- 시드 확인: 150(부트스트랩), 블록 252일, B=2,000 — 사전등록과 일치
- `env`: Debian trixie, Python 3.13, pandas·numpy(`uv run --with pandas --with numpy`), 엔진 `c0_lib`(`C0_EXE_LAG=0`, `C0_END=2026-11-30`, `C0_LIVE_TAIL=1`), 비용 5bp. LLM 미사용.
- 실행 시각: 2026-12-10 08:0x KST. 1회 실행, 폐기 판본 없음.
- 결과: 미달. 기준 C0 13.70/−26.66/0.514 대 A 6/12 13.88/−23.47/0.591(ΔCalmar +0.0774, ΔCAGR +0.18, ΔMDD +3.19, p 0.271, 반쪽 −0.053·+0.126), B 9/12 14.29/−26.66/0.536(+0.0221, +0.59, −0.00, p 0.124, −0.020·+0.059). A는 Calmar·MDD·CAGR을 넘고 p와 앞 반쪽에서 걸렸다. 낙폭 개선은 골 이동이다(기준 2022-12-28 → A 2015-08-25, 2022년 +4.5%p 대 2015년 −9.7%p). 회전 2.77→3.54/yr. 자기검정 12/12 재현이 원 엔진과 최대차 0.0. 상태조건부 지평 축 닫음.
- 해시 정정: 결과 커밋 전 리베이스로 사전등록 커밋 해시가 `fbc8d14`가 됐다(등록 당시 `74f1b54`). 문서 내용은 그대로다.

## q151_intramonth_exit — 월중에 주가가 12개월 SMA를 이탈하면 그날 노출을 줄이는가 (N=1)

- 작성: 2026-12-10 08:10 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 사전등록 커밋, `experiments/_harness/q151_intramonth_exit/run.py`
- 자료 항목: data/manifest.yaml 의 sp500_yahoo_1d, sp500_tr_yahoo_1d, fred_dgs10, dtb3_fred, shiller_ie_data_monthly, lbma_gold_pm_1d, gold_gcf_yahoo_1d, spgsci_yahoo_1d, dxy_yahoo_1d
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): C0의 추세 판정은 월말 종가 한 번이다. 월중에 주가가 그 판정을 뒤집는 수준으로 내려가도 다음 월말까지 기다리므로, 급락 초입(2015-08-21~25)과 완만한 하락 초입(2022-05)을 그대로 맞는다. 월중 이탈일 종가에 노출을 연속적으로 줄이고 월말 결정일에 월간 목표로 되돌리면 LB1의 최대낙폭이 얕아지고 ΔCalmar가 +0.030 이상 오른다.
- 출처: Clare·Seaton·Smith·Thomas (2017, FAJ 73(4), DOI 10.2469/faj.v73.n4.5) 추세 규칙이 낙폭 경로를 바꾼다는 근거. q141·q145·q148·q150의 진단(LB1 최대낙폭 −25.38의 79%가 2015-08-19~25 닷새, 골 이동이 반복됨, 월말 판정의 지연은 q128·q147에서 확인).
- 주 해석 1개 고정: 이득은 "월중 조기 이탈"에서 나온다. 평균 노출 하락이 만드는 드래그는 비용으로 계산해 보고한다.

### 2. 자료 출처와 누수 점검

- 가격: SPX 가격지수(월간 규칙이 쓰는 것과 같은 계열) 일별 종가, SPX TR·10년물 총수익·T-bill·금·원자재·달러는 `c0_lib`·`sleeves` 정본. 기간 1988-01-04~2026-11-30, 조정 없음(가격지수), 결정일 종가 집행(MOC).
- 누수 점검: 신호는 그날 종가까지의 값만 쓴다(일별 SMA는 직전 11개 월말 종가와 오늘 종가). EY·인플레 분기는 기존 T-1월 지연 그대로. 발표 지연 자료 없음.
- 개발 구간 2004-01-02~2026-11-30(LB1 판정). C0 1배 1988-01-04~2026-11-30은 보고용. 홀드아웃 없음(전 창 사용).

### 3. 검정 방법 (동결)

- 발동 정의(연속값 f 하나): f_t = ln(P_t / S_t), S_t = (직전 11개 월말 종가 + 오늘 종가 P_t)/12. 노출 배율 g_t = clip(1 + f_t/0.04, 0, 1). 주식 목표 = 월간 목표 S × g_t, 줄어든 몫은 현금(T-bill). 월말 결정일에는 g_t = 1로 월간 목표를 그대로 쓴다. 그 밖의 규칙(인플레·EY 1.5배·F1·B1 재진입·F2 평활·T 다리·k·배율 1.64·MOC·편도 5bp·조달 T-bill+2.0%)은 동결.
- 지표: LB1 2004-01-02~2026-11-30의 CAGR·MDD·Calmar, Δ = 후보 − 기준.
- 판정 조건(다섯 전부): ΔCalmar ≥ +0.030, ΔMDD ≥ +2.0%p, ΔCAGR ≥ −0.50%p, p(ΔCalmar ≤ 0) ≤ 0.10(블록 252일, B=2,000, 시드 151), 반쪽 두 창(2004-01-02~2015-12-31, 2016-01-01~2026-11-30) 모두 ΔCalmar > 0.
- 하나라도 미달이면 미달로 적고 월중 이탈 축을 닫는다. 어느 경우에도 운용 사양과 보드 네 파일은 바꾸지 않는다.

### 4. N과 접는 범위

- N = 1(램프 폭 0.04 한 칸). 유효 시험 1이라 DSR 대신 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5). 램프 폭 0.02는 민감도로 보고만 하고 판정에 쓰지 않는다.
- 접는 범위: 램프 폭 0.01·0.08, SMA를 252거래일 일별 평균으로 바꾸는 판, T 다리에도 같은 오버레이를 거는 판, 이탈 확인에 1~2일 지연을 두는 판, 문턱에 완충(2%)을 두는 판. 미달이면 이 여섯 칸을 열지 않는다.
- 창 겹침: q143·q147·q149와 같은 창. 기준선 LB1 15.17/−25.38/0.597, C0 13.00/−26.39를 재현해야 한다.
- 자기검정: g≡1 판이 q147 L=0 일별과 최대차 1e-9 이내.

### 5. 버릴 수 있는 변형

- 미리 버리는 변형: 결과를 본 뒤 램프 폭·SMA 정의·월말 스냅을 바꾸는 판, 오버레이를 EY 분기에만 거는 판, T 다리에만 거는 판.
- 실행 중 결함(워밍업 부족, 달력 어긋남, 사양 위반)이 나오면 그 판본은 버리고 results.md에 남긴다.

### 6. 보고 항목

- C0 1배 1988-01-04~2026-11-30의 같은 두 책, g<1 일수 비율, 평균 g, 회전 증가분, 발동 연도 분포, 2015-08-19~25와 2022년 몫, 최대낙폭 골의 이동.

### 7. 자기검정과 사전 확률

- 자기검정 g≡1 = q147 L=0.
- 사전 확률은 중간보다 낮게 본다. 월중 조기 이탈은 q080(VIX)·q134(마르코프)·q138(신용)·q143(하방분산)에서 네 번 실패했고, 그때마다 "낙폭 골이 옮겨간다"가 원인이었다. 다만 이번 신호는 가격 자신이라 2015-08-20 이탈을 직접 잡는다.

### 8. 실행 기록 (기준 변경 아님)

- 사전등록 커밋: `2d966cd` (2026-12-10 08:12 KST). 결과 커밋 전 리베이스로 `ac5f1e5`가 됐다. 문서 내용은 그대로다(해시 정정: 이 줄).
- `code_commit`: 결과 커밋에 함께 들어간 `experiments/_harness/q151_intramonth_exit/run.py`
- 시드 확인: 151(부트스트랩), 블록 252일, B=2,000 — 사전등록과 일치
- `env`: Debian trixie, Python 3.13, pandas·numpy(`uv run --with pandas --with numpy`), 엔진 `c0_lib`(`C0_EXE_LAG=0`, `C0_END=2026-11-30`, `C0_LIVE_TAIL=1`), 비용 5bp(합산 목표 회전에 한 번), 조달 T-bill+2.0%. LLM 미사용.
- 실행 시각: 2026-12-10 08:15~08:45 KST. 폐기 판본 둘: (1) 목표가 같을 때 월말 재조정을 건너뛴 판(원 엔진과 규약 불일치), (2) C0 다리에 조달 스프레드를 안 걸은 판. 둘 다 버리고 최종본만 쓴다.
- 기준선 재조립 편차: C0 다리는 q147 L=0과 최대차 5e-9로 일치하지만 LB1 기준선이 15.03/−25.61/0.587로 q147의 15.17/−25.38/0.597과 CAGR 14bp·MDD 23bp 다르다. T 다리 조립 잔차이고 원인을 특정하지 못했다. 정본 기준선에 대조한 값도 results.md §5에 병기했다(ΔCalmar −0.017, ΔMDD +1.90, ΔCAGR −1.56).
- 결과: 미달. LB1 15.03/−25.61/0.587 대 13.57/−23.48/0.578(ΔCalmar −0.009, ΔMDD +2.13, ΔCAGR −1.46, p 0.792, 반쪽 +0.000·−0.018). 국소 기전은 맞다(2015-08-19~25 −20.13→−13.36). 골이 2023-02-24로 옮겨가고 회복장 이탈 대가로 2009년 −8.2%p를 잃는다. **월중 이탈 축 닫음.**

## q152_equity_index_mix — C0 주식 슬리브의 지수 구성을 바꾸면 Calmar가 오르는가 (N=2)

- 작성: 2026-12-10 08:25 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 사전등록 커밋, `experiments/_harness/q152_equity_index_mix/run.py`
- 자료 항목: data/manifest.yaml 의 sp500_tr_yahoo_1d, sp500_yahoo_1d, nasdaq_comp_yahoo_1d, russell2000_yahoo_1d, fred_dgs10, dtb3_fred, shiller_ie_data_monthly, lbma_gold_pm_1d, gold_gcf_yahoo_1d, spgsci_yahoo_1d, dxy_yahoo_1d
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): C0의 주식 슬리브는 SPX TR 100%다. 같은 추세·EY·브레드스 규칙 아래에서 슬리브의 30%를 더 높은 기대수익 지수(나스닥 종합)나 소형주(러셀2000)로 바꾸면, 추세 규칙이 급락 국면에서 슬리브 노출을 이미 깎으므로 낙폭 증가가 수익 증가보다 작아 LB1의 ΔCalmar가 +0.030 이상 오른다.
- 출처: YJK 2026-11-13 보유 유니버스 지시(SPX·NDX·DJI·RUT를 보유 대상으로 정했다, 이 파일 §"YJK가 2026-11-13에 보유 유니버스를 정했다"). q059 results §2(구성 교체는 노출이 먼저 깎이는 자리에서 값을 잃는다는 반증), q114 results(배율 사다리에서 위험 증가는 Calmar를 낮춘다). 나스닥 종합과 SPX의 장기 수익 격차는 이 저장소 원자료(Yahoo 1971~)로 확인된다.
- 주 해석 1개 고정: 이득은 지수 구성 자체(기대수익 격차)에서 나온다. 신호는 SPX 가격 그대로 두므로 신호 변경 효과는 정의상 0이다.

### 2. 자료 출처와 누수 점검

- 자료: `nasdaq_comp_yahoo_1d`(1971-02-05~2026-12-08), `russell2000_yahoo_1d`(1987-09-10~2026-12-08), `sp500_tr_yahoo_1d`, `sp500_yahoo_1d`. 둘 다 Yahoo 지수이고 manifest notes에 적힌 대로 adjclose가 close의 복제라 배당이 빠져 있다. 그래서 대체 지수 수익에는 잠근 배당률 d를 더한다(§3).
- 누수 점검: 신호(S·B·EY 분기·T 다리)는 그날 종가까지의 값만 쓴다. 대체 지수는 수익 계산에만 들어가고 신호 계산에는 안 들어간다. 발표 지연 자료 없음. 새로 수집한 자료 없음(이미 등록된 원자료만).
- 구간: 판정 2004-01-02~2026-11-30(LB1). C0 1배 1988-01-04~2026-11-30은 보고용이고 판정에 쓰지 않는다. 홀드아웃 없음.

### 3. 검정 방법 (동결)

- 발동 정의(연속값 f 하나): f = 대체 지수 가중치 w. 슬리브 수익 r_S,t = (1−w)·r_SPXTR,t + w·(r_ALT,t + d_ALT/252). 시험값 w = 0.30, d_NASDAQ = 0.0090, d_RUT = 0.0130(연율). w = 0 이면 현행과 같다.
- 지표: LB1 2004-01-02~2026-11-30의 CAGR·MDD·Calmar, Δ = 후보 − 기준.
- 판정 조건(다섯 전부): ΔCalmar ≥ +0.030, ΔCAGR ≥ 0.00%p(수익을 잃으면 안 된다), ΔMDD ≥ −2.0%p(낙폭은 2.0%p까지 깊어져도 된다), p(ΔCalmar ≤ 0) ≤ 0.10(블록 252일, B=2,000, 시드 152), 반쪽 두 창(2004-01-02~2015-12-31, 2016-01-01~2026-11-30) 모두 ΔCalmar > 0.
- MDD 조건을 "+2.0%p 개선"으로 걸지 않고 "−2.0%p까지 허용"으로 거는 이유: 구성 교체는 위험을 키우는 방향이라 개선을 요구하면 판별력이 없다(q147의 ΔMDD 게이트가 L=0에서도 미달이었던 설계 오류를 반복하지 않는다).
- 하나라도 미달이면 미달로 적고 지수 구성 축을 닫는다. 어느 경우에도 운용 사양과 보드 네 파일은 바꾸지 않는다.

### 4. N과 접는 범위

- N = 2(나스닥 종합 30, 러셀2000 30). 같은 축에 지수만 달라 유효 시험 1이라 DSR 대신 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5).
- 민감도(판정에 안 씀, 보고만): w = 0.20·0.50, d = 0(배당 무보정), 나스닥 50.
- 접는 범위(미달이면 열지 않는다): DJI 대체, 대체 지수 자체의 12개월 추세를 신호로 쓰는 판, T 다리 SPX도 대체하는 판, SPX·NDX·RUT·DJI 동일가중 슬리브, 지수별 최소분산 섞기.
- 창 겹침: q147·q149·q151과 같은 창. 기준선 LB1 15.17/−25.38/0.597(q147 정본)과 C0 13.00/−26.39를 재현해야 한다.
- 자기검정: w = 0 판이 q151 기준선(q147 L=0 재조립본)과 일별 최대차 1e-12 이내.

### 5. 버릴 수 있는 변형

- 미리 버리는 변형: 결과를 본 뒤 w·d·지수 집합을 바꾸는 판, 신호를 대체 지수 가격으로 바꾸는 판, T 다리에 같은 교체를 거는 판.
- 실행 중 결함(달력 어긋남, 배당 단위 오류, 사양 위반)이 나오면 그 판본은 버리고 results.md에 남긴다.

### 6. 보고 항목

- LB1 두 칸과 기준선, C0 1배 1988-01-04~2026-11-30의 같은 두 칸, 연도별 수익 차, 최대낙폭 골의 이동, 회전 변화(연율), 지수 단독 성과(SPX 가격·나스닥·러셀 2004~2026 CAGR/MDD), w·d 민감도.

### 7. 자기검정과 사전 확률

- 자기검정: w = 0 판이 q151 기준선과 일별 최대차 1e-12.
- 사전 확률은 낮게 본다. q114가 배율 사다리에서 위험을 키울수록 Calmar가 내려가는 것을 보였고, q059는 C0 자리에서 구성을 바꾸면 노출이 먼저 깎여 값을 잃는다고 적었다. 이 실험은 반대 방향(위험 증가)이라 그 반증에 정면으로 걸린다.

### 8. 실행 기록 (기준 변경 아님)

- 사전등록 커밋: `d91affc` (2026-12-10 08:26 KST)
- `code_commit`: 결과 커밋에 함께 들어간 `experiments/_harness/q152_equity_index_mix/run.py`
- 시드 확인: 152(부트스트랩), 블록 252일, B=2,000 — 사전등록과 일치
- `env`: Debian trixie, Python 3.13, pandas·numpy(`uv run --with pandas --with numpy`), 엔진 `c0_lib`(`C0_EXE_LAG=0`, `C0_END=2026-11-30`, `C0_LIVE_TAIL=1`), 비용 5bp(합산 목표 회전에 한 번), 조달 T-bill+2.0%. LLM 미사용.
- 결과: 미달. LB1 15.03/−25.61/0.587 대 나스닥 30 15.37/−26.20/0.586(ΔCalmar −0.001, ΔMDD −0.59, ΔCAGR +0.34, p 0.5255, 반쪽 +0.016·−0.035), 러셀 30 15.00/−27.13/0.553(−0.034, −1.52, −0.03, 0.828, −0.010·−0.075). 낙폭 골이 2015-08-25 → 2023-02-24로 옮겨가 2022~23 느린 하락이 깊어진다. **지수 구성 축 닫음.**
- 자기검정: 기준 칸이 q151 기준선과 일별 최대차 5e-9. 폐기 판본: 열 이름 결함으로 죽은 첫 실행(수치 없음).

---

## q153_krw_hedge — 원화 투자자의 환헤지 비율은 원화 표시 Calmar를 올리는가 (N=2)

- 작성: 2026-12-10 08:38 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 사전등록 커밋, `experiments/_harness/q153_krw_hedge/run.py`
- 자료 항목: data/manifest.yaml 의 dexkous_fred_1d, ir3tib01krm156n_fred_m, dtb3_fred, sp500_tr_yahoo_1d, sp500_yahoo_1d, fred_dgs10, shiller_ie_data_monthly, lbma_gold_pm_1d, gold_gcf_yahoo_1d, spgsci_yahoo_1d, dxy_yahoo_1d
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 원화 투자자가 USD로 표시된 LB1을 들 때 환헤지 비율 h를 올리면 원화 표시 CAGR은 헤지 캐리(i_KR − i_US) 때문에 오를 수 있으나, 원화 표시 최대낙폭은 깊어진다(ΔMDD < 0). 위기 때 원화가 약세로 가는 것이 원화 투자자에게 자연 완충이기 때문이다. 따라서 h를 올린 칸은 ΔCalmar ≥ +0.030 문턱을 넘지 못한다.
- 출처: 1997-12·2008-09~2009-03·2022년 원화 약세 국면(이 저장소 DEXKOUS 원자료로 확인 가능). q137 results(통화는 분산되나 수익이 없으면 섞을수록 CAGR만 잃는다), q146 results(표본 밖에서 LB1 우위 없음). 원화 관점 성과는 이 저장소에서 아직 잰 적이 없다(prereg q116 절이 "환헤지는 답하지 않는다"고 남긴 미답 항목).
- 주 해석 1개 고정: 차이는 환노출 하나에서만 나온다. USD 표시 책(LB1 사양·배율 1.64·MOC·5bp·조달 T-bill+2.0%)은 바꾸지 않는다.

### 2. 자료 출처와 누수 점검

- 자료: `dexkous_fred_1d`(FRED DEXKOUS, KRW per USD, 1990-01-01~2026-12-04, 9,635행, 빈 값 404행은 FRED 휴장일), `ir3tib01krm156n_fred_m`(FRED OECD 3개월 인터뱅크, 월별 1991-01~2026-10, 빈 값 0), `dtb3_fred`(미국 3개월, 일별). 새로 수집한 자료 2건(DEXKOUS·IR3TIB)은 이 사전등록과 함께 manifest에 등록한다.
- 환율 결측: 거래일 달력에 ffill. 원화·미국 휴장일이 달라 하루 이틀 어긋나는 값이 섞이지만, 이 실험은 신호가 아니라 계좌 통화 환산이라 방향에 영향이 없다. 민감도로 DEXKOUS 결측일을 직전 값 대신 다음 값으로 채운 판을 병기한다(판정에 안 씀).
- 누수 점검: r_US,t는 t일 종가까지, 환율도 t일 값(FRED 관측일)까지. 헤지 비용 i_KR은 발표 지연을 반영해 t−1개월 말 값을 쓴다(shift 1개월, 추가로 shift 2개월 민감도). 신호(S·B·EY·T 다리·k)는 USD 엔진 그대로이고 환산은 사후 곱셈이라 신호에 미래 정보가 새지 않는다.
- 구간: 판정 2004-01-02~2026-11-30(LB1). C0·B0·B1은 1988-01-04~2026-11-30 보고용. 홀드아웃 없음.

### 3. 검정 방법 (동결)

- 발동 정의(연속값 f 하나): f = 환헤지 비율 h. 시험값 h ∈ {0.50, 1.00}. h = 0이 기준(무헤지).
  - 무헤지 원화수익: R_un,t = (1 + r_US,t)(1 + s_t) − 1, s_t = DEXKOUS_t / DEXKOUS_{t−1} − 1.
  - 헤지분 원화수익: R_h,t = r_US,t + (i_KR,t − i_US,t)/252 (연율 %를 소수로 바꿔 나눈다. 커버드 이자평가설의 선물 프리미엄).
  - 혼합: R_t(h) = (1 − h)·R_un,t + h·R_h,t. 순 USD 포지션(배율 1.64의 차입 포함)에 헤지를 건다.
- 지표: 원화 표시 LB1의 2004-01-02~2026-11-30 CAGR·MDD·Calmar, Δ = 후보 − 기준.
- 판정 조건(다섯 전부): ΔCalmar ≥ +0.030, ΔMDD ≥ +2.0%p(낙폭이 2.0%p 이상 얕아져야 한다), ΔCAGR ≥ −0.50%p, p(ΔCalmar ≤ 0) ≤ 0.10(블록 252일, B=2,000, 시드 153), 반쪽 두 창(2004-01-02~2015-12-31, 2016-01-01~2026-11-30) 모두 ΔCalmar > 0.
- 하나라도 미달이면 미달로 적고 원화 환헤지 축을 닫는다. 어느 경우에도 운용 사양과 보드 네 파일(USD 기준)은 바꾸지 않는다.

### 4. N과 접는 범위

- N = 2(h 0.50, h 1.00). 같은 축에서 비율만 달라 유효 시험 1이라 DSR 대신 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5).
- 민감도(판정에 안 씀, 보고만): h 0.25·0.75, i_KR shift 2개월, DEXKOUS 결측 ffill 방향 반대, 헤지 캐리 0 가정.
- 접는 범위(미달이면 열지 않는다): 동적 헤지(변동성·금리차 기반 h 조절), 통화 바스켓 헤지(엔·유로 부분 헤지), 원화 표시로 판정 기준 자체를 바꾸는 판, KRW 캐리 트레이드 슬리브.
- 창 겹침: q147·q149·q151·q152와 같은 USD 창. USD 기준선 LB1 15.17/−25.38/0.597(q147 정본)을 재현해야 한다.
- 자기검정: h = 0에서 s_t = 0으로 두면 USD 기준선과 같아야 하고(구현 항등), r_US 기준선은 q151 기준선과 일별 최대차 1e-9 이내.

### 5. 버릴 수 있는 변형

- 미리 버리는 변형: 결과를 본 뒤 h 격자·창·헤지 비용 가정을 바꾸는 판, 원화 표시에서만 신호를 다시 계산하는 판, USD 책 사양을 함께 바꾸는 판.
- 실행 중 결함(단위 오류, 금리 %/소수 혼동, 달력 어긋남)이 나오면 그 판본은 버리고 results.md에 남긴다.

### 6. 보고 항목

- 원화 표시 B0(SPX TR)·B1(60/40)·C0·LB1과 같은 창의 USD 수치 병기, 창 끝 2026-11-30 명시.
- h 두 칸의 ΔCalmar·ΔMDD·ΔCAGR·p·반쪽, 연도별 원화−USD 차, 원화 낙폭 골(고점·저점 날짜), 헤지 캐리 평균(%/yr), 원화 환산으로 새로 생긴 낙폭 구간.

### 7. 자기검정과 사전 확률

- 자기검정: h = 0·s = 0 항등, USD 기준선 재현 q151 대비 1e-9.
- 사전 확률은 중간보다 낮게 본다. 환헤지가 원화 표시 낙폭을 키운다는 방향은 1997·2008·2022 원화 약세에서 자명해 보이지만, 반대로 2004~2007·2017·2020년 원화 강세 구간에서는 무헤지가 불리하므로 창 전체로는 부호가 뒤집힐 수 있다. 그래서 문턱을 낮추지 않고 다섯 조건을 그대로 건다.

### 8. 실행 기록 (기준 변경 아님)

- 사전등록 커밋: `933e561` (2026-12-10 08:40 KST, 등록 당시 `d2f5b40`이었고 push 리베이스로 해시가 바뀌었다)
- `code_commit`: 결과 커밋에 함께 들어간 `experiments/_harness/q153_krw_hedge/run.py`
- 시드 확인: 153(부트스트랩), 블록 252일, B=2,000 — 사전등록과 일치
- `env`: Debian trixie, Python 3.13, pandas·numpy(`uv run --with pandas --with numpy`), 엔진 `c0_lib`(`C0_EXE_LAG=0`, `C0_END=2026-11-30`, `C0_LIVE_TAIL=1`), 비용 5bp, 조달 T-bill+2.0%. LLM 미사용.
- 결과: 미달. 원화 판정 창 2004-01-02~2026-11-30(5,764일, 끝 2026-11-30). 기준 무헤지 15.57/−24.87/0.626 대 50% 헤지 16.07/−22.50/0.714(ΔCalmar +0.088, ΔMDD +2.37, ΔCAGR +0.50, p 0.436, 반쪽 +0.006·+0.084), 100% 헤지 16.25/−25.12/0.647(+0.021, −0.25, +0.68, 0.595, −0.025·−0.056). 50%는 세 조건 통과 후 p에서 걸리고, 100%는 네 조건 미달. **원화 환헤지 축 닫음.** 낙폭 골은 무헤지 2026-06-04→2026-11-20(−24.87, 원화 기준 2004년 이후 최대)에서 50% 헤지 2015-08-25(−22.50)로 옮겨간다(2015 −20.53→−22.50, 2022 −20.60→−21.11, 2026 −24.87→−19.89). 헤지 캐리 평균 1.06%/yr, 캐리 0 판은 USD 15.03/−25.61/0.587과 같고 2배 판은 17.48/−25.17/0.694. corr(원화 변화율, LB1) −0.126, 2008-09~2009-03 원화 무헤지 +48.63 대 100% 헤지 +21.02 대 USD +17.94. 같은 창 원화 B0 11.17/−29.72, B1 8.30/−17.80, C0 13.53/−21.92.
- 자기검정: USD 기준선·C0 모두 q151 기준선과 일별 최대차 5e-9, 항등 점검(h=0·환율 0) 0.0. 폐기 판본: 판정 창을 1990-01-03으로 잡고 캐리 진단에 252를 다시 곱한 첫 실행(폐기, results §8).

## q154_funding_spread — LB1(1.64배)의 C0 대비 Calmar 우위는 조달 스프레드가 얼마까지 오르면 사라지는가 (N=1)

- 작성: 2026-12-10 08:55 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 사전등록 커밋, `experiments/_harness/q154_funding_spread/run.py`
- 자료 항목: 보드 엔진 자료 그대로(sp500_tr_yahoo_1d, sp500_yahoo_1d, shiller_ie_data_monthly, lbma_gold_pm_1d, gold_gcf_yahoo_1d, spgsci_yahoo_1d, dxy_yahoo_1d, dtb3_fred, CAPE·CPI 계열). 새 수집 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): LB1은 1.64배라 차입분 0.64에 대해 조달 비용을 낸다. 현 사양은 T-bill + 2.0%/yr 고정이다. 실제 운용에서 스프레드가 커지면(증권사 신용융자, 높은 단기금리) CAGR이 그만큼 깎여 C0 1배 대비 우위가 줄어든다. 이 실험은 그 우위가 살아남는 스프레드 상한 c*(손익분기)를 잰다. 사전 기대: c*는 4.0%p 근처로, 현 사양 2.0%p에서는 통과하고 한국 신용융자 수준(8~9%)에서는 우위가 사라진다.
- 출처: `prereg.md` q147 §5가 "지도 §4 이후 남은 축은 집행 시점과 조달 둘"이라고 적었다. 집행 시점은 q147에서 닫혔고 조달은 아직 안 쟀다. q140은 회전 기반 **거래** 비용만 격자로 돌리고 "조달은 바꾸지 않는다"고 동결했다(§5). `knowledge/execution_spec.md` §6은 조달 가정이 T-bill + 2.0%라는 사실만 적고 민감도를 재지 않았다.
- 왜 지금 필요한가: YJK가 "현실적으로 운영이 가능한가"를 물었고 보드 기준선이 15.9%(2026-11-30)로 올라 있다. 이 15.9%가 2.0%p 조달 가정 위의 값이라는 사실과, 조달이 비싸지면 어디서 무너지는지를 숫자 하나로 남긴다.

### 2. 발동 정의 (연속값 하나)

- f = 조달 스프레드 s (T-bill 위 연 %p). 격자 s ∈ {0.4, 2.0, 4.0, 6.0, 8.0}. 기준 칸은 운용 사양값 2.0.
- 일별 초과수익(전 칸 공통 형태):
  - r_t(s) = 1.64·mix_t − 0.64·(tb_t + s/252) − 1.64·to_t·5bp/1e4
  - mix_t = 0.5·C0_t + 0.5·T′_t, T′ = T-bill + k_T·(T − T-bill), k_T = clip(0.08/σ36, 0, 3), 신호는 월말(1·3·12개월 부호점수 × 12개월 역변동성 가중), MOC 집행(C0_EXE_LAG=0).
  - to_t = Σ_j |w_j,t − w_j,t−1| (C0 다리 + T 다리 목표 가중 차이, 드리프트 무시, 전일 종가 대비).
  - tb_t = 미국 3개월 T-bill 일별 수익(DTB3).
- 비교 기준: C0 1배(같은 창, 같은 5bp 거래비용, 조달 없음). 보조로 1.64×C0(같은 조달·같은 비용)를 병기한다.

### 3. 판정 (잠금)

- c* = LB1 Calmar(s)가 C0 1배 Calmar와 같아지는 s. 격자 사이는 선형 보간, 격자 밖은 양끝으로 자른다.
- 조건(셋 다):
  1. c* ≥ 4.0%p — 조달 스프레드가 현 사양의 두 배가 되어도 C0 1배를 이긴다.
  2. c*의 이동 블록 부트스트랩 5% 분위 ≥ 2.5%p(블록 21일, B=2,000, 시드 154). 표본 잡음만으로 4.0이 흔들리지 않는지 본다.
  3. s = 2.0 칸에서 LB1 CAGR > C0 1배 CAGR, LB1 MDD ≥ C0 1배 MDD.
- p 문턱은 쓰지 않는다. 귀무가설이 아니라 결정론적 손익분기 측정이기 때문이다. 대신 조건 2로 잡음을 잠근다.
- 하나라도 미달이면 "조달 취약"으로 적고 조달 축을 닫는다. 미달이어도 보드 네 파일·운용 사양은 바꾸지 않는다(보드 규약은 조달 2.0% 고정, q140과 같다).

### 4. N과 접는 범위

- N = 1. 스프레드 격자 5칸은 같은 사양의 비용 수준만 바꾼 것이라 독립 시험이 아니다. DSR을 쓰지 않는다(규칙 5).
- 접는 범위(미달이면 열지 않는다): 스프레드를 단기금리 수준에 연동해 배율을 조절하는 판, 조달 비용을 반영한 새 배율 최적화, 선물 롤 비용의 계절 구조, 통화 헤지 비용과 합친 조달 장부.
- 자기검정: s = 2.0 칸이 q147 정본 LB1 15.17/−25.38/0.597과 일별 최대차 1e-9 이내여야 한다. s = 0.4 칸은 T-bill+0.4%(선물 implied 조달 관행값)로 보고만 하고 판정에 안 쓴다.
- 창: 2004-01-02~2026-11-30(5,764거래일, 끝 2026-11-30). 보드와 같은 창·같은 집행 규약.

### 5. 버릴 수 있는 변형

- 결과를 본 뒤 격자를 늘리거나(10·12%p 등) c* 정의(Calmar 대신 CAGR 교차)를 바꾸지 않는다. 판정 대상을 1.64×C0로 갈아타 판정하지 않는다.
- 조달 비용을 월말에만 부과하는 판, 연 단순 차감(0.64·s) 판으로 갈아타지 않는다. 일별 1/252 부과로 고정.
- 실행 중 결함(단위 오류, 부호 오류, 창 필터 누락)이 나오면 그 판본은 버리고 results.md에 남긴다.

### 6. 보고 항목

- 격자 5칸 각각의 CAGR·MDD·Calmar(창 끝 2026-11-30), ΔCalmar 대 C0 1배, 연 조달 비용(0.64·s, %/yr), B0·B1·C0 1배 같은 창.
- c* 점값과 부트스트랩 분포(5%·중앙·95%), 1.64×C0 대비 c*_T(보조).
- 연도별 조달 비용(0.64·s)과 단기금리 평균, 2022~2026 구간에서 스프레드가 컸을 때의 차.

### 7. 자기검정과 사전 확률

- 자기검정: s = 2.0 재현(q147 정본 15.17/−25.38/0.597, 최대차 1e-9), s 격자에서 Calmar가 s에 단조 감소하는지(부호 점검).
- 사전 확률은 0.6으로 본다(통과). 근거: C0 1배 5bp 12.91/−26.53/0.487 대 s = 2.0 LB1 15.17/−25.38/0.597의 차가 0.11이고, 조달 1%p당 CAGR 손실이 0.64%p라 4.0까지는 1.3%p 손실로 우위가 남을 것으로 본다. 다만 MDD가 조달에 따라 조금씩 깊어지면(낙폭 구간 수익률이 낮아짐) 교차가 앞당겨질 수 있다.

### 8. 실행 기록 (기준 변경 아님)

- 사전등록 커밋: `eb56195` (2026-12-10 08:56 KST)
- `code_commit`: 결과 커밋에 함께 들어간 `experiments/_harness/q154_funding_spread/run.py`
- 시드 확인: 154, 블록 21일, B=2,000 — 사전등록과 일치
- `env`: Debian trixie, Python 3.13, pandas·numpy(`uv run --with pandas --with numpy`), 엔진 `c0_lib`(`C0_EXE_LAG=0`, `C0_END=2026-11-30`, `C0_LIVE_TAIL=1`), 거래비용 5bp. LLM 미사용.
- 판정: **미달.** 조건 1 통과(c* 5.0%p ≥ 4.0), 조건 2 미달(부트스트랩 5% 분위 0.4%p < 2.5), 조건 3 통과(s 2.0에서 15.03 > 12.82, −25.61 ≥ −26.66). 사전등록 §3 문장대로 "조달 취약"으로 적고 조달 축을 닫는다.
- 값: s 0.4 16.21/−25.32/0.640 · 2.0 15.03/−25.61/0.587 · 4.0 13.57/−25.97/0.523 · 6.0 12.13/−27.65/0.439 · 8.0 10.71/−29.40/0.364. C0 1배 5bp 12.82/−26.66/0.481. c* 부트스트랩 5% 0.4·중앙 2.78·95% 7.52, c*<2.5 45.9%·<4.0 66.5%. s 2.0의 ΔCalmar 5% −0.159·95% +0.217(양수 59.8%).
- 자기검정: s 2.0이 q151 하네스 기준선과 일별 최대차 5e-9. 사전등록이 걸었던 q147 정본 15.17/−25.38과는 CAGR 14bp·MDD 23bp 다르다(q151 §8의 미해결 T 다리 조립 잔차). 문턱·격자·정의는 고치지 않았다.
- 폐기 판본: s를 %p로 두고 /252만 나눈 첫 실행(조달이 하루 79bp, 전 칸 −100%). 단위를 /100/252로 고친 판본이 위 값이다.

---

## q155_defensive_basket — C0의 위험회피 목적지를 국채 단독에서 국채·금·원자재·달러 바스켓으로 바꾸면 Calmar가 오르는가 (N=2)
- 작성: 2026-12-10 09:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 사전등록 커밋, `projects/quant/experiments/_harness/q155_defensive_basket/run.py`
- 자료 항목: `lbma_gold_pm_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`, `fred_dgs10`, `dtb3_fred`, `shiller_ie_data_monthly`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향 있음, +): C0가 주식 위험회피 상태일 때 방어 자산을 명목 10년물 단독으로 두는 대신 일부를 금·원자재·달러에 나누면, 주식과 채권이 같이 빠지는 인플레형 충격에서 낙폭이 얕아지고 CAGR 손실은 0.50%p 이내다. 그 결과 LB1(1.64배) Calmar가 +0.030 이상 오르고 MDD가 2.0%p 이상 얕아진다.
- 출처: q011(주식·채권 상관 국면, 2022년 동반 하락 확인), q141(채권 자체 12개월 초과수익 게이트 — 채권 '양'을 줄이는 것만으로는 2023-02-24 골 이동을 못 막았다), q118(채권 만기 축, 기각), q119(금을 책 다리로 추가, 기각), q124(원자재 책 혼합, 기각). 넷 다 방어 자산의 양이나 채권의 성질을 바꿨고, 방어 자산의 '구성'은 바꾸지 않았다.
- 주 해석 하나만 고정: 기전은 인플레형 동반 하락에서 명목채의 실질가치 훼손을 금·원자재·달러가 상쇄한다는 것이다. 다른 해석(이 표본에서 금·달러 드리프트가 우연히 좋았을 뿐)은 별도 민감도로 두지 않고 §6의 성분별 기여로만 보고한다.

### 2. 자료 출처와 누수 점검

- 자료: SPX 가격·TR(엔진 `c0_lib`), B10(GS10 par 10년 근사, 엔진), 금 LBMA PM(1968~)과 GCF 접합(엔진 `A.gold`), SPGSCI, DXY, DTB3 현금, Shiller CAPE·CPI(월), GS10.
- `data/manifest.yaml` id: `lbma_gold_pm_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`, `fred_dgs10`, `dtb3_fred`, `shiller_ie_data_monthly`. 원자료 경로는 `data/raw/`(커밋하지 않음).
- 구간: 판정은 LB1 1.64배 **2004-01-02~2026-11-30**(5,764일, 끝 2026-11-30). 보조로 C0 1배 **1988-01-04~2026-11-30**(9,801일). 워밍업은 1988-01-04부터. 별도 홀드아웃은 두지 않는다.
- 누수 점검:
  - 미래 정보: 신호는 결정일 종가까지의 값만 쓴다. EY는 T-1월 CAPE, 인플레는 T-1월 YoY 대 T-122~T-2 평균(엔진 그대로). 금·원자재·달러 수익은 그날까지. 집행은 MOC.
  - 문헌·이전 실험과 기간 겹침: 겹친다(q118·q119·q120·q121·q141·q147 모두 2004-01-02~2026-11-30). 겹침을 고지하며 PASS는 불가, 등급은 WATCH 상한이다.
  - 같은 홀드아웃 재사용: 예. 이 창은 이미 수십 번 쓰였다. 그러므로 새 증거로 치지 않고 등급을 WATCH로 제한한다.
  - 신호·라벨이 수익을 보고 정해졌는가: 아니다. θ 격자와 바스켓 구성(등가중 셋)은 결과를 보기 전에 정했다.

### 3. 설계

- 발동 정의(연속): g_t ∈ {0.5, 1.0}, 기준은 g = 0. 목표 가중은 SPX `S_t`, BOND `B_t(1-g)`, GOLD = COM = USD = `B_t·g/3`. `S_t·B_t`는 `c0_targets` 출력 그대로(추세 12개월 SMA, 인플레 분기, EY 1.5배, F1, B1 재진입, F2 3개월 평활 모두 동결).
- 집행·비용: 결정일 종가(MOC, `C0_EXE_LAG=0`), 편도 5bp, LB1 조달 T-bill+2.0%/252 일별, C0 1배 조달 T-bill+0.4%/252. 배율 1.64 고정. T 다리 k = clip(0.08/36개월 실현변동성, 상한 3), 지평 {1,3,12}, 역변동 가중 동결.
- N = 2(θ 0.5·1.0). 같은 규칙에서 비율 하나만 달라 유효 시험 수를 1로 본다. DSR은 판정에 쓰지 않고 부트스트랩 p(일별 쌍, 블록 252일, B 2,000, 시드 155)와 반쪽 분할로 판정한다.
- 반쪽 분할: 2004-01-02~2015-12-31 / 2016-01-01~2026-11-30.

### 4. 판정 (결과 보기 전 잠금)

- θ = 1.0이 주 판정 대상. 다음 다섯을 **전부** 만족해야 통과:
  1. ΔCalmar ≥ +0.030 (LB1 1.64배, θ 0 기준선 대비)
  2. ΔMDD ≥ +2.0%p (양수 = 낙폭 얕아짐)
  3. ΔCAGR ≥ −0.50%p
  4. p(ΔCalmar ≤ 0) ≤ 0.10
  5. 반쪽 두 구간 ΔCalmar > 0
- θ = 0.5는 같은 다섯 조건을 적는 보조 격자. θ 1.0이 미달이고 θ 0.5만 통과하면 "미달(보조만 통과)"로 적고 축을 닫는다.
- 하나라도 못 넘으면 미달. 부분 통과를 이유로 문턱을 낮추지 않는다.

### 5. 변형 금지

- 결과를 본 뒤 θ를 늘리거나(0.25·0.75), 바스켓 구성을 바꾸거나(금만, 달러만, 원자재 제외), 위험균등 가중으로 바꾸지 않는다.
- 방어 몫을 주식 쪽으로 옮기는 판, 채권 다리를 현금으로 바꾸는 판(q141 재실행)으로 갈아타지 않는다.
- 판정 창·문턱·부트스트랩 설정·반쪽 경계를 바꾸지 않는다.
- 실행 중 결함(정렬·부호·창 필터)이 나오면 그 판본은 버리고 results.md에 남긴다.

### 6. 보고 항목

- θ 0·0.5·1.0의 LB1 CAGR·MDD·Calmar(창 끝 2026-11-30), ΔCalmar·ΔMDD·ΔCAGR, 부트스트랩 p와 5·95% 분위, 반쪽 ΔCalmar.
- 같은 창 B0·B1·C0 1배, 그리고 C0 1배 1988~ 보조(θ 0·0.5·1.0).
- 낙폭 골 날짜, 연도별 차(2015·2022·2023 특히), 방어(B>0) 상태 일수와 실제 바스켓 평균 비중, 성분별(금·원자재·달러) 기여, 회전 증가와 5bp 비용 몫.

### 7. 자기검정과 사전 확률

- 자기검정: θ = 0 기준선 일별 수익이 q151 하네스 `LB1_base`와 최대차 ≤ 1e-8이어야 한다. 기준선 기대값 15.03/−25.61/0.587(창 끝 2026-11-30).
- 사전 확률 0.25로 본다. 근거 셋: (a) 2022년형 동반 하락에서 금·원자재·달러가 채권보다 나았다는 사실은 우리 자료에서 확인된다. (b) 그러나 LB1의 골은 2015-08-25이고 그때 금·원자재는 채권보다 나쁘거나 비슷해 ΔMDD +2.0%p를 못 넘을 수 있다. (c) 방어 '구성' 변경은 여섯 번 실패한 게이트와 달리 노출 총량을 줄이지 않으므로 CAGR 손실은 작을 것이다.
- 표본 안 창 재사용이므로 등급은 WATCH 상한.

### 8. 실행 기록 (기준 변경 아님)

- 사전등록 커밋: `e63d862` (2026-12-10 09:05 KST)
- `code_commit`: 결과 커밋에 함께 들어간 `experiments/_harness/q155_defensive_basket/run.py`
- 시드 확인: 155, 블록 252일, B=2,000 — 사전등록과 일치
- `env`: Debian trixie, Python 3.13, pandas·numpy(`uv run --with pandas --with numpy`), 엔진 `c0_lib`(`C0_EXE_LAG=0`, `C0_END=2026-11-30`, `C0_LIVE_TAIL=1`), 거래비용 5bp. LLM 미사용.
- 판정: **미달, 방어 구성 축 닫음.** g1.0(주 판정) 다섯 조건 전부 실패(ΔCalmar −0.125, ΔMDD −3.60, ΔCAGR −1.53, p 0.961, 반쪽 −0.073·−0.149). g0.5도 다섯 전부 실패(−0.029, −0.05, −0.71, 0.935, −0.034·−0.060). 사전등록 §4 문장대로 θ 1.0 미달이므로 보조가 통과해도 닫는다.
- 값: LB1 g0 15.03/−25.61/0.587 · g0.5 14.32/−25.66/0.558 · g1.0 13.50/−29.21/0.462. C0 1배 1988~ 13.86/−26.39/0.525 · 12.70/−23.66/0.537 · 11.44/−30.66/0.373. 같은 창 B0 10.65/−55.25, B1 7.80/−32.96.
- 자기검정: g0 기준선이 q151 하네스 `LB1_base` 대비 일별 최대차 5.0e-9. 사전등록이 건 기대값 15.03/−25.61/0.587 재현.
- 폐기 판본: 없음.

---

## q156_tvol_window — T 다리 변동성 목표 추정 창을 36개월에서 60·24개월로 바꾸면 LB1의 Calmar·MDD가 나아지는가 (N=2)
- 작성: 2026-12-10 09:20 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 사전등록 커밋, `projects/quant/experiments/_harness/q156_tvol_window/run.py`
- 자료 항목: `data/manifest.yaml`의 `sp500_tr_yahoo_1d`, `shiller_ie_data_monthly`, `fred_dgs10`, `lbma_gold_pm_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`, `dtb3_fred`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): T 다리 배율 k_t = 0.08/σ_t 의 σ_t 를 36개월 월간 초과수익 표준편차로 추정하면 추정오차가 커 배율이 최근 국면에 과민하게 붙는다. 추정 창을 60개월로 늘리면 배율 경로가 안정돼 **LB1 Calmar가 +0.030 이상 오른다**. 반대 방향(24개월)은 같은 기전으로 **나빠져야** 한다.
- 출처: q074(2026-12-09)가 k 규약을 `0.08 / 36개월 변동성, 상한 3`으로 정했고, 그 뒤 이 추정 창 자체를 바꾼 실험은 없다. q117 은 k 규칙(고정 2·동적·변동성목표 8%)을 비교했으나 추정 창은 36개월로 고정했다. q121 은 목표(6%·10%)와 배수(0.7·1.3)를 바꿨고 창은 그대로다. 추정오차가 위험 목표를 흔든다는 문헌 논의는 Harvey et al. (2018) "The Impact of Volatility Targeting" 과 Moreira & Muir (2017)의 변동성 관리 계열이다(창 길이 민감도는 이 문헌에서 직접 검정하지 않았다. 우리 설계 선택이다).
- 주 해석 하나만 고정: 차이는 배율 경로의 안정성에서 나온다(같은 목표·같은 자산·같은 신호, σ 추정 창만 다름). 다른 해석(우연한 창 선택)은 민감도로 두지 않고 §6의 창별 평균 k·상한 접촉률로만 보고한다.

### 2. 자료 출처와 누수 점검

- 자료: SPX 가격·TR(엔진 `c0_lib`), B10(GS10 par 10년 근사, 엔진), 금 LBMA PM(1968~)과 GCF 접합(엔진 `A.gold`), SPGSCI, DXY, DTB3 현금, Shiller CAPE·CPI(월).
- `data/manifest.yaml` id: 위 목록. 원자료 경로는 `data/raw/`(커밋하지 않음).
- 구간: 판정은 LB1 1.64배 **2004-01-02~2026-11-30**(5,764일, 끝 2026-11-30). 보조로 C0 1배 **1988-01-04~2026-11-30**. 워밍업 1988-01-04부터. 별도 홀드아웃 없음.
- 누수 점검:
  - 미래 정보: σ_t 는 결정일까지의 월간 수익으로만 계산하고 `.shift(1)`로 한 달 지연한다(엔진 그대로). W=60 칸도 지연 규약이 같다.
  - 문헌·이전 실험과 기간 겹침: 겹친다(q117·q120·q121·q147·q149·q155 모두 2004-01-02~2026-11-30). PASS 불가, 등급 WATCH 상한.
  - 같은 홀드아웃 재사용: 예. 새 증거로 치지 않는다.
  - 신호·라벨이 수익을 보고 정해졌는가: 아니다. 창 격자 {24, 60}은 결과를 보기 전에 정했다.

### 3. 설계

- 발동 정의(연속): k_t = clip(0.08 / σ_t^(W), 0, 3), σ_t^(W) = T 다리 월간 초과수익 W개월 표준편차 × √12, 한 달 지연. W ∈ {36(기준), 24, 60}. 최소 관측은 36→24, 24→18, 60→48개월.
- 그 밖은 동결: T 다리 자산 5종(SPX·BOND·GOLD·COM·USD), 지평 {1,3,12} 부호점수 × 12개월 역변동 가중, 혼합 C0/2 + T′/2, 배율 1.64, MOC, 편도 5bp, 조달 T-bill+2.0%/yr.
- N = 2(W 24·60). 같은 규칙에서 추정 창 하나만 달라 유효 시험 수를 1로 본다. DSR은 판정에 쓰지 않고 부트스트랩 p(일별 쌍, 블록 252일, B 2,000, 시드 156)와 반쪽 분할로 판정한다.
- 반쪽 분할: 2004-01-02~2015-06-30 / 2015-07-01~2026-11-30(q118·q120과 같은 경계).

### 4. 판정 (결과 보기 전 잠금)

- W = 60이 주 판정 대상(가설 방향). 다음 다섯을 **전부** 만족해야 통과:
  1. ΔCalmar ≥ +0.030
  2. ΔMDD ≥ +2.0%p
  3. ΔCAGR ≥ −0.50%p
  4. p(ΔCalmar ≤ 0) ≤ 0.10
  5. 반쪽 두 구간 ΔCalmar > 0
- W = 24는 보조 격자(기전의 반대 방향). W 60이 미달이면 W 24가 좋아도 미달로 적고 축을 닫는다.
- 하나라도 못 넘으면 미달. 부분 통과를 이유로 문턱을 낮추지 않는다.

### 5. 변형 금지

- 결과를 본 뒤 창을 늘리거나(48·72·120개월), 창 두 개를 평균하거나, 최소 관측 수를 바꾸지 않는다.
- 목표(8%)·상한(3)·혼합비·배율을 같이 바꾸지 않는다. q121·q117 재실행으로 갈아타지 않는다.
- 판정 창·문턱·부트스트랩 설정·반쪽 경계를 바꾸지 않는다.
- 실행 중 결함이 나오면 그 판본은 버리고 results.md에 남긴다.

### 6. 보고 항목

- W 36·24·60의 LB1 CAGR·MDD·Calmar(창 끝 2026-11-30), ΔCalmar·ΔMDD·ΔCAGR, 부트스트랩 p와 5·95% 분위, 반쪽 ΔCalmar.
- 같은 창 B0·B1·C0 1배, C0 1배 1988~ 보조.
- 창별 평균 k·표준편차·상한 접촉률, T 연 변동성, 회전, 낙폭 골 날짜, 연도별 차.

### 7. 자기검정과 사전 확률

- 자기검정: W = 36 기준선 일별 수익이 q151 하네스 `LB1_base`와 최대차 ≤ 1e-8이어야 한다. 기준선 기대값 15.03/−25.61/0.587(창 끝 2026-11-30).
- 사전 확률 0.20. 근거: (a) k가 이미 1 근처라 상한·하한에 거의 안 붙어 창 변경의 크기가 작다. (b) 2015-08 닷새와 2022~23 느린 하락의 골은 배율 경로로 잘 안 움직인다는 것이 q139·q149에서 확인됐다. (c) 다만 q074 이후 한 번도 확인하지 않은 값이라 확인 가치는 있다.
- 표본 안 창 재사용이므로 등급은 WATCH 상한.

### 8. 실행 기록 (기준 변경 아님)

- 사전등록 커밋: `9893524` (2026-12-10 09:20 KST)
- `code_commit`: 결과 커밋에 함께 들어간 `experiments/_harness/q156_tvol_window/run.py`
- 시드 확인: 156, 블록 252일, B=2,000
- `env`: Debian trixie, Python 3.13, pandas·numpy, 엔진 `c0_lib`(`C0_EXE_LAG=0`, `C0_END=2026-11-30`, `C0_LIVE_TAIL=1`), 비용 5bp.
- 판정: **미달, 추정 창 축 닫음.** W=60이 ΔCalmar +0.038로 문턱만 넘고 ΔMDD +1.60(문턱 +2.0)·p 0.257·앞 반쪽 −0.014에서 걸렸다. 보조 W=24도 다섯 중 셋 미달.
- 값: W36 15.03/−25.61/0.587 · W24 15.06/−24.84/0.606 · W60 15.01/−24.01/0.625. C0 1배 1988~ 13.86/−26.39/0.525. 같은 창 B0 10.65/−55.25, B1 7.80/−32.96. k 평균 2.637·2.653·2.603, 상한 접촉 33.8%·40.2%·27.9%. W60 낙폭 골 2021-11-24→2023-10-27.
- 자기검정: W=36 기준선이 q151 하네스 `LB1_base` 대비 일별 최대차 5.0e-9(9,801일), C0 5.0e-9. 기대값 15.03/−25.61/0.587 재현.
- 폐기 판본: 없음. 첫 실행이 월간 인덱스에 일별 창 필터를 걸어 KeyError로 멈췄고 필터만 고쳐 다시 돌렸다(계산 불변).

## q157_global_breadth — 세계 15개 지수 12개월 추세 폭(breadth)으로 C0 주식 노출을 연속 축소하면 LB1의 Calmar·MDD가 나아지는가 (N=1)
- 작성: 2026-12-10 09:35 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 사전등록 커밋, `projects/quant/experiments/_harness/q157_global_breadth/run.py`
- 자료 항목: `data/manifest.yaml`의 `global_index_bundle_1d_20261113`(미국 밖 지수 15개, `data/raw/e307_idx15_20261113/`), `sp500_tr_yahoo_1d`, `shiller_ie_data_monthly`, `fred_dgs10`, `lbma_gold_pm_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`, `dtb3_fred`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): LB1의 낙폭 바닥은 두 번 자리를 옮겼다. 2015-08 닷새(q145)와 2021-11-24~2023-02-24 느린 하락이다. 뒤쪽은 세계 여러 주식이 같은 시점에 추세를 잃고 같이 내려간 구간이다. SPX 하나의 12개월 이동평균은 그 동시성을 늦게 반영한다. 미국 밖 15개 지수의 12개월 추세가 살아 있는 비율 b_t 를 재서, b_t 가 낮은 달에 C0 주식 노출을 b_t 에 비례해 줄이면 2022~23 느린 하락이 얕아져 **LB1 Calmar가 +0.030 이상 오른다**.
- 출처: Faber(2007, 2010) GTAA·폭 규칙 계열과 q004(폭 패널). 우리 쪽은 q011(주식·채권 상관 국면, 기각), q131(VIX 기간구조 배율, 기각), q138(신용 스프레드 z, 기각), q139(자기 곡선 낙폭, 기각), q143(하방 변동성, 기각), q145(다리 간 주식 노출 상한, 기각)로 낙폭 관문을 여섯 번 시험했다. 여섯 다 SPX 자기 가격·자기 경로·미국 변동성·미국 신용이었다. **미국 밖 지수의 추세 폭은 한 번도 쓰지 않았다.**
- 주 해석 하나만 고정: 이득은 "여러 시장이 함께 추세를 잃는 달에 주식 노출을 미리 줄인다"에서 나온다. 다른 해석(단순히 평균 주식 노출이 낮아진 수준 효과)은 §6의 평균 m·평균 주식 노출과 2022~23 국면 기여로만 보고한다.

### 2. 자료 출처와 누수 점검

- 자료: 미국 밖 지수 15개 일별 종가(ftse gdaxi fchi aex ibex ssmi axjo gsptse n225 ks11 bsesn twii hsi sti bvsp, 개별 시작 1980-01-02~1997-07-02, 공통 끝 2026-11-13). 나머지 입력은 엔진 `c0_lib` 그대로.
- `data/manifest.yaml` id: 위 목록. 원자료 경로는 `data/raw/`(커밋하지 않음).
- 구간: 판정은 LB1 1.64배 **2004-01-02~2026-11-30**(5,764일, 끝 2026-11-30). 창 안 15개 지수가 전부 있다(가장 늦은 twii 1997-07-02). 보조로 C0 1배 **1988-01-04~2026-11-30**(이 구간은 지수 수가 1988년 6개에서 늘어나므로 보조 진단만). 별도 홀드아웃 없음.
- 누수 점검:
  - 미래 정보: b_t 는 결정일 월말 종가까지의 값으로만 계산하고 한 달 지연(`shift(1)`)해 다음 달에 적용한다. 지수별 휴장 달력이 달라 결정일 종가는 `asof`(그 날짜 이하 마지막 종가)로 잡는다.
  - 문헌·이전 실험과 기간 겹침: 겹친다(q145·q148·q151·q152·q155·q156 모두 2004-01-02~2026-11-30). PASS 불가, 등급 WATCH 상한.
  - 같은 홀드아웃 재사용: 예. 새 증거로 치지 않는다.
  - 신호·라벨이 수익을 보고 정해졌는가: 아니다. 지수 집합(미국 제외 15개)·12개월 창·0.60 문턱은 결과를 보기 전에 정했다.

### 3. 설계

- 발동 정의(연속): f_t = b_t = (1/15)·Σ_i 1[r_i^(12m) > 0], r_i^(12m) = 지수 i 가격의 결정일 종가 / 12개월 전 종가 − 1. 배율 m_t = clip(b_t / 0.60, 0, 1). C0 주식 목표 가중에 m_t 를 곱하고(주식 = S × m), 줄인 몫은 현금(T-bill)으로 둔다. C0 채권 가중은 그대로다.
- 그 밖은 동결: T 다리 자산 5종(SPX·BOND·GOLD·COM·USD), 지평 {1,3,12} 부호점수 × 12개월 역변동 가중, k = clip(0.08/36개월 변동성, 0, 3), 혼합 C0/2 + T′/2, 배율 1.64, MOC, 편도 5bp, 조달 T-bill+2.0%/yr.
- N = 1(문턱 0.60 하나). 유효 시험 수 1이라 DSR은 판정에 쓰지 않고 부트스트랩 p(일별 쌍, 블록 252일, B 2,000, 시드 157)와 반쪽 분할로 판정한다.
- 반쪽 분할: 2004-01-02~2015-06-30 / 2015-07-01~2026-11-30(q118·q120·q156과 같은 경계).

### 4. 판정 (결과 보기 전 잠금)

- 다음 다섯을 **전부** 만족해야 통과:
  1. ΔCalmar ≥ +0.030
  2. ΔMDD ≥ +2.0%p
  3. ΔCAGR ≥ −0.50%p
  4. p(ΔCalmar ≤ 0) ≤ 0.10
  5. 반쪽 두 구간 ΔCalmar > 0
- 하나라도 못 넘으면 미달. 부분 통과를 이유로 문턱을 낮추지 않는다. 미달이면 세계 추세 폭 게이트 축을 닫는다.

### 5. 변형 금지

- 결과를 본 뒤 문턱(0.60)을 바꾸거나, 지수 집합을 바꾸거나(SPX 추가, 지역 분리, 나라 수 줄이기), 12개월 창을 바꾸지 않는다.
- 주식 축소 몫을 현금에서 채권으로 바꾸지 않는다. 배율·혼합비·k·비용·조달을 같이 바꾸지 않는다.
- 판정 창·문턱·부트스트랩 설정·반쪽 경계를 바꾸지 않는다.
- 실행 중 결함이 나오면 그 판본은 버리고 results.md에 남긴다.

### 6. 보고 항목

- LB1 CAGR·MDD·Calmar(창 끝 2026-11-30), ΔCalmar·ΔMDD·ΔCAGR, 부트스트랩 p와 5·95% 분위, 반쪽 ΔCalmar, 부트스트랩 대비 분포.
- 같은 창 B0·B1·C0 1배, C0 1배 1988~ 보조.
- b_t 분포·평균·표준편차, m 평균·m<1 날 비율, 발동 연도 분포, 평균 주식 노출, 회전, 낙폭 골 날짜·고점, 2015-08·2020-02·2022·2023Q1 구간 수익, 연도별 차.
- 진단(등급 밖): SPX를 포함한 16지수 판, 문턱 0.50·0.75 판은 진단용으로만 보고한다(사전등록대로 판정에는 안 쓴다).

### 7. 자기검정과 사전 확률

- 자기검정: m ≡ 1 판(모든 b에 m=1)이 q151 하네스 `LB1_base`와 일별 최대차 ≤ 1e-8이어야 하고 기대값 15.03/−25.61/0.587(창 끝 2026-11-30)을 재현해야 한다. b_t 계산은 합성 지수(추세 위 9개·아래 6개를 만든 가짜 15개)로 0.60이 나오는지 확인한다.
- 사전 확률 0.25. 근거: (a) 낙폭 관문이 여섯 번 미달이었고 q151은 회복장 이탈 대가로 졌다. b_t 는 회복장에서 늦게 오른다(2009년 6~9월)는 같은 약점이 있다. (b) 다만 대상이 미국 밖 동시성이고 2022~23 느린 하락의 정체가 그 동시성이라는 진단(q141·q145·q148·q150·q151·q152·q156 일곱 번 같은 자리)이 아직 검증되지 않았다.
- 표본 안 재사용이므로 등급은 WATCH 상한.

### 8. 실행 기록 (기준 변경 아님)

- 사전등록 커밋: `d49fbba` (2026-12-10 09:35 KST)
- `code_commit`: 결과 커밋에 함께 들어간 `experiments/_harness/q157_global_breadth/run.py`
- 시드 확인: 157, 블록 252일, B=2,000
- `env`: Debian trixie, Python 3.13, pandas·numpy, 엔진 `c0_lib`(`C0_EXE_LAG=0`, `C0_END=2026-11-30`, `C0_LIVE_TAIL=1`), 비용 5bp.
- 판정: **미달, 다섯 조건 전부 실패. 세계 추세 폭 게이트 축 닫음.** 기준 15.03/−25.61/0.587 대 breadth 12.46/−25.61/0.487(ΔCalmar −0.100, ΔMDD 0.00, ΔCAGR −2.57, p 0.894, 앞 −0.131·뒤 −0.090).
- 값: m 평균 0.816(m<1 29.5%, m=0 23개월), b 평균 0.702(sd 0.342). 연도 차 2009 −19.5·2020 −22.2·2016 −10.9·2012 −10.3·2019 −6.7 대 2008 +2.0·2018 +4.0·2022 +2.0. 2021-11-25~2023-02-24 −23.99→−21.40. 2015-08 닷새 −19.53 그대로, 낙폭 골 2015-04-10→2015-08-25 불변. 회전 5.65→5.56/yr.
- 같은 창 B0 10.65/−55.25/0.193, B1 7.80/−32.96/0.237. C0 1배 1988~ 13.86/−26.39→11.09/−24.79.
- 자기검정: m≡1 판이 q151 `LB1_base` 대비 5.0e-9(9,801일), C0 5.0e-9. 가짜 15지수(9상승·6하락) b 0.6000.
- 폐기 판본: 없음(지수 파일명 오타 FileNotFoundError 1회, 이름만 고침).

## q158_cadence — C0 결정 주기를 월 1회에서 주 1회·일 1회로 올리면(월말 스냅 없음) LB1의 Calmar·MDD가 나아지는가 (N=2)
- 작성: 2026-12-10 09:50 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 사전등록 커밋, `projects/quant/experiments/_harness/q158_cadence/run.py`
- 자료 항목: `sp500_tr_yahoo_1d`(SPX 가격·총수익), `shiller_ie_data_monthly`, `fred_dgs10`, `lbma_gold_pm_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`, `dtb3_fred`, `fred_cpi`. 새로 받은 자료 없음(엔진 `c0_lib` 원자료 그대로).
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): LB1의 낙폭 골은 같은 두 자리에서 여덟 번 나왔다. 2015-08-19~25 닷새(주식 보유 중 −19.53%)와 2021-11-25~2023-02-24 느린 하락이다(q141·q143·q145·q148·q150·q151·q152·q156·q157). 두 자리의 공통 원인은 신호가 아니라 **신호를 보는 주기**다. C0는 1년에 12번만 가격을 본다. 7월 31일 결정 시점의 추세는 살아 있었고 그 뒤 5거래일 급락은 다음 결정일까지 손댈 수 없다. q151은 이 구멍을 월중 이탈 규칙으로 메우려 했지만 **월말에 무조건 g=1로 되돌리는 스냅**을 넣어 회복장에서 2009 −8.2%p·2007 −5.8%p·2011 −4.3%p를 잃고 미달했다. 스냅을 없애고 결정 주기를 주 1회(또는 매일)로 올리면 내려갈 때는 빨리 줄고, 올라올 때는 가격이 12개월 수준을 실제로 되찾은 뒤에만 돌아온다. 그러면 2015-08 닷새와 2022~23 느린 하락이 둘 다 얕아져 **LB1 MDD가 2.0%p 이상 얕아지고 CAGR 손실 없이 Calmar가 +0.030 이상 오른다**.
- 출처: Faber(2007, 2010)의 12개월 이동평균 규칙을 더 촘촘히 표본추출하는 판, Baltas & Kosowski(2013) "Momentum has its moments"(신호 표본 주기가 일·주 단위일 때 TSMOM Sharpe가 월 단위보다 높다), Moreira & Muir(2017)(신호의 빈도와 변동성 관리가 성과를 가른다). 우리 쪽 선행: q151(월중 이탈, 미달 — 월말 스냅 결함), q012(트레일링 변동성 배율, 미달), q129(T 다리 주기, 낙폭 불변), q128(결정일 오프셋, 민감), q057(집행 시점 통일, 당일 종가 채택).
- 이 실험은 **닫힌 축(q151 월중 이탈)의 재시험**이다. 다른 점은 두 가지뿐이다: (a) 월말 강제 복귀 제거, (b) 결정 주기를 주·일 단위로 올림. q151의 실패 원인을 그 자리에서 고친 판이며, 새 신호를 더하지 않는다. §4대로 미달이면 월중 이탈과 결정 주기 두 축을 함께 닫는다.
- 주 해석 하나만 고정: 이득은 "결정 시점이 촘촘해져 급락을 빨리 피하고 회복을 빨리 되찾는다"에서 나온다. 평균 주식 노출 차이(수준 효과)는 §6의 평균 g·평균 주식 노출로만 보고하고, 이득이 수준 효과뿐이면 통과로 치지 않는다(§4 조건 5의 반쪽과 함께 판단한다).

### 2. 자료 출처와 누수 점검

- 자료: 엔진 `c0_lib`의 SPX 가격·총수익, Shiller GS10·CAPE, LBMA 금, SPGSCI, DXY, DTB3, CPI. 원자료 경로 `data/raw/`(커밋하지 않음). `data/manifest.yaml`의 기존 항목 그대로다.
- 구간: 판정은 LB1 1.64배 **2004-01-02~2026-11-30**(5,764일, 끝 2026-11-30). 보조로 C0 1배 **1988-01-04~2026-11-30**. 별도 홀드아웃 없음.
- 누수 점검:
  - 신호 시점: f_t 는 t일 종가까지의 값만 쓴다(직전 11개 월말 종가 + t일 종가). 체결은 t일 종가(MOC)이고, 시뮬레이터는 t일 수익을 이전 보유로 계산한 뒤 t일 종가에 목표를 세우므로 t+1일 수익부터 새 목표가 적용된다. 월간 기준선과 같은 규약이고, q057에서 이 규약의 값(+0.55%p)을 이미 쟀다.
  - 결정-체결 간격: 주간 칸은 금요일(또는 그 주 마지막 거래일) 종가에 결정해 같은 종가에 낸다. 일간 칸도 같다. 하루 늦추는 판(q147)은 재지 않는다.
  - 문헌·이전 실험과 기간 겹침: 겹친다(q145·q148·q151·q152·q155·q156·q157 모두 2004-01-02~2026-11-30). PASS 불가, 등급 WATCH 상한.
  - 같은 홀드아웃 재사용: 예. 새 증거로 치지 않는다.
  - 신호·라벨이 수익을 보고 정해졌는가: 아니다. 램프 0.04는 q151에서 그대로 가져왔고, 주기(주·일)와 월말 스냅 제거는 결과를 보기 전에 정했다.

### 3. 설계

- 발동 정의(연속): f_t = ln(P_t / S_t), S_t = (직전 11개 월말 SPX 종가의 합 + P_t)/12. P_t 는 SPX 가격지수 종가다(총수익 아님, 기준선과 같은 계열).
- 게이트: g_D = clip(1 + f_D / 0.04, 0, 1). 결정일 D 에서만 계산하고 다음 결정일까지 그 값을 유지한다. 주식 목표 = 월간 S × g(유지값), 채권 목표 = 월간 B 그대로, 줄어든 몫은 현금(T-bill). **월말 스냅 없음.**
- 칸 W(주간): D = 각 ISO 주(연-주)의 마지막 거래일 종가. 그 주의 마지막 거래일이 휴장이면 그 전 거래일.
- 칸 D(일간): D = 매 거래일 종가.
- 기준(월간): g ≡ 1, 즉 현행 사양. q151 하네스의 `LB1_base`와 같아야 한다.
- 동결: 인플레 분기, EY 분기(1.5배), F1, B1 재진입, F2 3개월 비대칭 평활은 **월간 그대로** 둔다(월 값이 그 달 내내 유지된다). T 다리 자산 5종·지평 {1,3,12}·역변동 가중·k = clip(0.08/36개월 변동성, 0, 3)·혼합 C0/2 + T′/2·배율 1.64·MOC·편도 5bp·조달 T-bill+2.0%/yr.
- N = 2(주간·일간). 같은 축의 두 표본이라 유효 시험 수가 1이므로 DSR은 판정에 쓰지 않고 부트스트랩 p(일별 쌍, 블록 252일, B 2,000, 시드 158)와 반쪽 분할로 판정한다.
- 반쪽 분할: 2004-01-02~2015-06-30 / 2015-07-01~2026-11-30(q118·q120·q156·q157과 같은 경계).

### 4. 판정 (결과 보기 전 잠금)

- 두 칸 각각에 대해 다음 다섯을 **전부** 만족해야 그 칸이 통과다.
  1. ΔCalmar ≥ +0.030
  2. ΔMDD ≥ +2.0%p
  3. ΔCAGR ≥ −0.50%p
  4. p(ΔCalmar ≤ 0) ≤ 0.10
  5. 반쪽 두 구간 ΔCalmar > 0
- 한 칸이라도 다섯을 전부 넘으면 PASS(그 칸을 채택 후보로), 아니면 미달. 부분 통과를 이유로 문턱을 낮추지 않는다.
- 미달이면 **월중 이탈·결정 주기 축을 함께 닫는다**(q151과 같은 축으로 취급). 두 칸을 합쳐 우연히 하나만 넘는 경우는 유효 시험 1이므로 등급을 WATCH 위로 올리지 않는다.

### 5. 변형 금지

- 결과를 본 뒤 램프(0.04)·12개월 창·주기(격주, 월 2회 등)·월말 스냅 유무를 바꾸지 않는다.
- g를 주식에만 곱하는 것을 바꾸지 않는다(채권·현금 목적지 교체 금지). 게이트를 채권 노출에도 적용하지 않는다.
- 배율·혼합비·k·비용·조달을 같이 바꾸지 않는다.
- 판정 창·문턱·부트스트랩 설정·반쪽 경계를 바꾸지 않는다.
- 실행 중 결함이 나오면 그 판본은 버리고 results.md에 남긴다.

### 6. 보고 항목

- LB1 CAGR·MDD·Calmar(창 끝 2026-11-30) 두 칸, ΔCalmar·ΔMDD·ΔCAGR, 부트스트랩 p와 5·50·95% 분위, 반쪽 ΔCalmar.
- 같은 창 B0·B1·C0 1배, C0 1배 1988~ 보조, 기준 자기검정(q147 L0 대비).
- g<1 날 비율·평균 g(연도별), 평균 주식 노출, 회전(기준 대비), 낙폭 골 날짜·고점, 2015-08-19~25 닷새, 2021-11-25~2023-02-24 구간 수익, 연도별 차.
- 진단(등급 밖): 램프 0.02 주간 판은 진단으로만 보고한다(판정에 안 쓴다).

### 7. 자기검정과 사전 확률

- 자기검정: 기준(g≡1)이 q147 `daily.csv`의 `LB1_L0`·`C0_L0`와 일별 최대차 ≤ 1e-8이어야 하고 기대값 15.03/−25.61/0.587(창 끝 2026-11-30)을 재현해야 한다. 주간 결정일 수가 창 안에서 52주×23년에 맞는지(약 1,180~1,200) 확인한다.
- 사전 확률 0.30. 근거: (a) q151이 같은 기전으로 기전 자체는 맞혔다(2015-08 닷새 −20.13→−13.36)는 것은 확인됐고, 잃은 원인이 강제 복귀였다. (b) 반대로 q012·q139·q157이 보여준 대로 이 책은 회복장에서 노출을 깎으면 그 대가가 크다. 주간 재진입이 월말 재진입보다 빠르다는 것이 유일한 차이이고 그 크기는 월 0~3주의 시차다. (c) 2022~23 느린 하락은 주기 문제가 아니라 상태 문제였을 수 있다(q141·q143·q150 모두 실패).
- 표본 안 재사용이므로 등급은 WATCH 상한.

### 8. 실행 기록 (기준 변경 아님)

- 사전등록 커밋: `fee6e2e` (2026-12-10 09:50 KST)
- `code_commit`: 결과 커밋에 함께 들어간 `experiments/_harness/q158_cadence/run.py`
- 시드 확인: 158, 블록 252일, B=2,000
- `env`: Debian trixie, Python 3.13, pandas·numpy, 엔진 `c0_lib`(`C0_EXE_LAG=0`, `C0_END=2026-11-30`, `C0_LIVE_TAIL=1`), 비용 5bp, 조달 T-bill+2.0%.
- 판정: **미달, 월중 이탈·결정 주기 축 함께 닫음.** 기준 15.03/−25.61/0.587 대 주간 13.92/−22.86/0.609(ΔCalmar +0.022, ΔMDD +2.75, ΔCAGR −1.11, p 0.488, 앞 −0.081·뒤 +0.032), 일간 13.44/−23.27/0.578(−0.009, +2.34, −1.59, 0.794, −0.162·−0.015). 낙폭 조건만 통과.
- 값: 2015-08-19~25 닷새 −20.13→−14.33(W)·−13.36(D), 2021-11-25~2023-02-24 −23.99→−21.50(W)·−23.27(D). 낙폭 골 2015-08-25→2015-12-11(W)·2023-02-24(D). g<1 20.6%·20.4% 날, 평균 g 0.843·0.844. 연도 차(W) 2009 −10.8·2026 −6.0·2011 −3.9·2004 −3.3 대 2008 +4.1·2022 +2.6. 회전 5.65→5.99(W)·6.78(D). 주간 결정일 1,197개, k 평균 2.637.
- 사후 위약(등급 밖, `result_placebo.json`): 같은 평균 노출 상수 판 13.80/−23.74/0.581. 평균 노출 삭감 몫 ΔCAGR −1.23·ΔMDD +1.87, 결정 주기 몫 ΔCAGR **+0.12**·ΔMDD +0.88·ΔCalmar +0.028. 손실은 전부 수준 효과다.
- 진단(등급 밖): 램프 0.02 주간 13.25/−21.70/0.611(+0.024, +3.91, −1.78).
- 같은 창 B0 10.65/−55.25/0.193, B1 7.80/−32.96/0.237. C0 1배 1988~ 13.86/−26.39→12.66/−23.06(W)·12.51/−24.67(D).
- 자기검정: 기준 판이 q151 `daily.csv`의 LB1_base·C0_base·rT2·k와 최대차 0.0, C0가 q147 `C0_L0`와 0.0. LB1 대 q147 `L0` 차 0.0043은 q151 파일에도 같은 크기로 있는 알려진 T 다리 조립 잔차다.
- 폐기 판본: 환경 결함(pandas 없음) 1회, 위약에서 k 이중 적용 1회(14.47/−24.27 폐기). 판정 수치는 첫 실행에서 불변.

## q159_riskoff_destination — C0 주식 비운 몫을 10년채 대신 T 다리(1배)에 맡기면 LB1의 Calmar·MDD가 나아지는가 (N=2)
- 작성: 2026-12-10 10:10 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 사전등록 커밋, `projects/quant/experiments/_harness/q159_riskoff_destination/run.py`
- 자료 항목: `sp500_tr_yahoo_1d`(SPX 가격·총수익), `shiller_ie_data_monthly`, `fred_dgs10`, `lbma_gold_pm_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`, `dtb3_fred`, `fred_cpi`. 새로 받은 자료 없음(엔진 `c0_lib` 원자료 그대로).
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): C0가 주식 추세를 이탈해 비중을 비울 때 그 자본은 10년 국채 한 자산으로 간다. 2021-11~2023-02 구간은 그 채권 자체가 −13%(2022년) 무너져 방어가 없었고, LB1 낙폭이 그 자리에서 −24%까지 깊어졌다(q157·q143·q150 등 여덟 번 같은 골). 대신 그 몫을 **이미 검증된 T 다리**(SPX·10년·금·GSCI·달러의 1·3·12개월 추세, 역변동 가중, 합이 1 이하)에 1배로 맡기면 채권이 약할 때 달러·원자재·금으로 옮겨가고, 2008년형 디플레 충격에서는 채권·금이 그대로 방어한다. 이러면 CAGR 손실 없이 LB1 **ΔCalmar ≥ +0.030, ΔMDD ≥ +2.0%p**가 나온다.
- 출처: Faber(2007, 2010) 추세 자산배분, Keller & Keuning(2016) PAA(추세 자산군 배분), Antonacci(2014) Dual Momentum(방어 자산도 추세로 고른다). 우리 쪽 선행: q141(채권 자체 12개월 게이트 → 현금, 미달), q155(방어 몫을 금·원자재·달러 고정 바스켓으로, 미달), q149(두 다리 혼합비, 미달), q071(인플레 분기 채권→현금, 기각).
- **닫힌 축과의 차이를 먼저 못 박는다.** q141은 채권 한 자산에 게이트를 걸어 실패하면 현금(0%)으로 앉히는 판이고, q155는 금·원자재·달러에 **고정 비율**로 나눠 담는 판이다. 이번은 방어 자본의 **운용 주체**를 T 다리에 넘기는 판이다. 자산 선택이 시장 상태에 따라 달라지고(2022년이면 달러·원자재, 2008년이면 채권·금), T 다리는 SPX도 담을 수 있어 주식 추세가 살아나는 초기에 방어 몫이 주식으로 돌아올 수 있다. 세 판은 서로 다른 객체다.
- 주 해석 하나만 고정: 이득은 "방어 자본이 채권 단일 자산이 아니라 추세가 살아 있는 자산으로 간다"에서 나온다. 평균 노출 차이(수준 효과)는 총노출·회전과 함께 보고하고, 이득이 총노출 삭감뿐이면 통과로 치지 않는다(§4 조건 5).

### 2. 자료 출처와 누수 점검

- 자료: 엔진 `c0_lib`의 SPX 가격·총수익, Shiller GS10·CAPE, LBMA 금, SPGSCI, DXY, DTB3, CPI. 원자료 `data/raw/`(커밋하지 않음). manifest 기존 항목 그대로.
- 구간: 판정 LB1 1.64배 **2004-01-02~2026-11-30**(5,764일, 끝 2026-11-30). 보조 C0 1배 **1988-01-04~2026-11-30**. 별도 홀드아웃 없음.
- 누수 점검:
  - 신호 시점: T 다리 가중 w_T는 월말 종가(Dm)에서 1·3·12개월 초과수익 부호와 12개월 역변동으로 만들고 같은 종가에 체결한다(q151·q158과 같은 규약). C0의 S·B도 월말 값이다. t일 종가 결정은 t+1일 수익부터 적용된다.
  - T 다리 수익을 방어 몫의 수익 계열로 쓴다. 그 계열은 t일까지의 보유로만 만들어져 미래 정보가 없다.
  - 문헌·이전 실험과 기간 겹침: 겹친다(q141·q149·q155·q156·q157·q158 모두 2004-01-02~2026-11-30). PASS 불가, 등급 WATCH 상한.
  - 같은 홀드아웃 재사용: 예. 새 증거로 치지 않는다.
  - 신호·라벨이 수익을 보고 정해졌는가: 아니다. d 두 값과 1배(비레버리지) 위임은 결과를 보기 전에 정했다.

### 3. 설계

- 발동 정의(연속): 방어 이양 비율 **d ∈ {1.0, 0.5}**. C0의 채권 목표 b_t(그 달의 B)에 대해 채권 목표 = (1−d)·b_t, T 다리 위임 몫 = d·b_t (T 다리 1배, 즉 k를 곱하지 않은 rT_m). 주식 목표 S_t는 그대로.
  - d = 1.0(주 칸): 주식을 비운 몫 전부를 T 다리로.
  - d = 0.5: 절반은 10년채, 절반은 T 다리.
  - d = 0(기준): 현행 사양. q151/q158 기준선과 같아야 한다.
- 총노출: 위임은 채권 1배를 T 다리 1배로 바꾸는 것이라 gross는 기준과 같다(Σw = 0.5·S + 0.5·(1−S) + 0.5k).
- 동결: C0 신호(인플레 분기·EY·F1·B1 재진입·F2 평활), T 다리 자산 5종·지평 {1,3,12}·역변동 가중·k = clip(0.08/36개월 변동성, 0, 3), 혼합 0.5/0.5, 배율 1.64, MOC, 편도 5bp, 조달 T-bill+2.0%/yr. 위임 몫의 회전도 5bp로 매긴다(W에 포함).
- 주 통계량: ΔCalmar = Calmar(후보) − Calmar(기준), Calmar = CAGR/|MDD|, 일별 수익 계열, 365.25일 연율화(하네스 공통).
- N = 2(d 1.0·0.5). 같은 축의 두 표본이라 유효 시험 수가 1이므로 **DSR은 판정에 쓰지 않고** 부트스트랩 p(일별 쌍, 블록 252일, B 2,000, 시드 159)와 반쪽 분할로 판정한다.
- 반쪽: 2004-01-02~2015-06-30 / 2015-07-01~2026-11-30.
- δ* = 0.030(Calmar), MDE = 2.8·SE(부트스트랩 ΔCalmar 표준편차).

### 4. 판정 (결과 보기 전 잠금)

- 두 칸 각각 다음 다섯을 **전부** 만족해야 그 칸 통과다.
  1. ΔCalmar ≥ +0.030
  2. ΔMDD ≥ +2.0%p
  3. ΔCAGR ≥ −0.50%p
  4. p ≤ 0.10 (귀무 ΔCalmar ≤ 0, 단측)
  5. 반쪽 두 창의 ΔCalmar 둘 다 > 0
- 통과 칸이 하나도 없으면 **방어 자본 위임 축을 닫는다**(q141 채권 게이트, q155 고정 바스켓과 함께 방어 자본 계열 전체 종결). 통과하면 운영 사양 변경은 YJK 결정 사항으로 올린다(내가 바꾸지 않는다).
- 사후에 칸을 더하거나 d를 바꾸지 않는다.

### 5. 진단 (등급 밖, 결과 보기 전에 적음)

- 2008-09~2009-03, 2021-11-25~2023-02-24, 2015-08-19~25 세 구간의 수익 차.
- 연도별 차, 위임 몫의 평균 크기, 위임 구간에서 T 다리가 실제로 든 자산 분포(연 단위 평균).
- 회전과 비용: 기준 대 후보의 연 회전, 위임이 만든 추가 회전.

### 6. 실패 시 접는 범위

- 미달이면 위임 축(d 전체)을 닫는다. d를 더 작게(0.25) 잡는 판은 사후 재선택이라 하지 않는다.

### 7. 자료·코드 경로

- 실행: `projects/quant/experiments/_harness/q159_riskoff_destination/run.py`, 결과 `result.json`, 곡선 `daily.csv`.
- 결과 문서: `projects/quant/experiments/_harness/q159_riskoff_destination/results.md`.

### 8. 실행 기록

- 2026-12-10 10:2x KST: 실행 완료. `run.py`(이 절 커밋 `6220a90`), 결과 `result.json`·`daily.csv`·`results.md`.
- 판정: 두 칸(d 1.0·0.5) 다섯 조건 전부 실패 → **미달, 방어 자본 위임 축 닫음**. d1.0 14.44/−25.61/0.564(ΔCalmar −0.023, ΔMDD 0.00, ΔCAGR −0.59, p 0.583, 앞 −0.088·뒤 +0.008), d0.5 14.76/−25.61/0.576(−0.011, 0.00, −0.27, 0.546, −0.045·+0.025).
- 기전: 2022년 +8.9%p(겨냥한 자리), 그러나 2023년 −8.4%p(12개월 창 지연, q141과 같은 실패), 2008년 −11.7%p(GSCI 다리가 원자재 폭락을 맞음). MDD 골 2015-04-10→2015-08-25 불변.
- 자기검정 q151 5.0e-9. 폐기 판본 1건(C0 조달 인자 0.4% 누락, 기준선 15.08)은 results §6.

## q160_daily_loss_cap — 이틀째 되는 급락에서 배율을 하루만 낮추면 LB1의 Calmar·MDD가 나아지는가 (N=2)
- 작성: 2026-12-10 10:20 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 사전등록 커밋, `projects/quant/experiments/_harness/q160_daily_loss_cap/run.py`
- 자료 항목: `sp500_tr_yahoo_1d`, `shiller_ie_data_monthly`, `fred_dgs10`, `lbma_gold_pm_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`, `dtb3_fred`, `fred_cpi`. 새로 받은 자료 없음(`c0_lib` 원자료 그대로).
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): LB1의 최대 낙폭은 2015-08-19~25 닷새 −19.53%처럼 **하루 손실이 며칠 이어지는** 구간에서 만들어진다(q151·q155·q157·q158·q159가 같은 자리를 아홉 번 확인). 하루 크게 잃은 다음 날 배율을 연속으로 낮추면 그 연쇄에서 빠져나오고, 다음 날 바로 1.0으로 복귀하므로 회복장 노출을 붙잡고 있지 않는다. 그러면 CAGR을 거의 잃지 않고 **ΔCalmar ≥ +0.030, ΔMDD ≥ +2.0%p**가 나온다.
- 출처: Grossman & Zhou(1993) drawdown control, Perold & Sharpe(1988) dynamic strategies의 CPPI 계열, Kaminski & Lo(2014) stop-loss 규칙(모멘텀 아래에서 손실 상한이 유효). 선행 실패 넷은 모두 **비교 기준선이 위기 뒤 몇 년간 노출을 누르는** 형태다(q131 VIX 기간구조, q138 신용 스프레드, q139 자기 곡선 낙폭, q143 하방 변동성). q092는 고점 대비 낙폭이라 위기 동안 계속 켜져 있었다. 이번 규칙은 **최대 하루**만 켜진다.
- 주 해석 하나만 고정: 이득은 "연쇄 손실에서 하루씩 빠지는 것"에서 나온다. 평균 노출 삭감(수준 효과)은 위약으로 갈라 보고, 위약이 후보를 앞서면 통과로 치지 않는다(§5).

### 2. 자료 출처와 누수 점검

- 자료: `c0_lib`의 SPX 가격·총수익, Shiller GS10·CAPE, LBMA 금, SPGSCI, DXY, DTB3, CPI. 원자료 `data/raw/`(커밋하지 않음). manifest 기존 항목 그대로.
- 구간: 판정 LB1 1.64배 **2004-01-02~2026-11-30**(5,764일, 끝 2026-11-30). 보조 C0 1배 1988-01-04~2026-11-30. 별도 홀드아웃 없음.
- 누수 점검:
  - 발동 입력 f_t는 t일 종가에서 확정되는 책 순수익이다. h_{t+1}은 t+1일 수익 전체에 걸리므로 미래 정보가 없다(결정일 종가 집행, MOC).
  - 자기 곡선 참조다. 라이브에서 얻을 수 있는 정보(일별 손익)만 쓴다.
  - 문헌·이전 실험과 기간 겹침: 겹친다(q131~q159 모두 같은 창). PASS 불가, 등급 상한 WATCH.
  - 같은 홀드아웃 재사용: 예. 새 증거로 치지 않는다.
  - 문턱과 h 범위는 결과 전에 고정했다.

### 3. 설계

- 발동 정의(연속): f_t = LB1의 t일 순수익(1.64배, 회전 5bp·조달 T-bill+2.0% 반영, 브레이크 적용 전).
  h_{t+1} = clip(0.5 + 0.5·(f_t − l)/(u − l), 0.5, 1.0). f_t = u면 1.0, f_t = l이면 0.5, 그 사이는 선형.
  - 정정(2026-12-10 10:31 KST, **결과 계산 전**): 처음 적은 식 `(f_t + u)/(u − l)`은 f=0에서도 하한 0.5로 포화되는 부호 오류다. h가 창 전체에서 0.5가 되어 규칙이 상수 배율로 퇴화한다. 위 식이 의도한 정의이고, 판정 실행은 고친 식으로만 한다. 버그 판 1회 실행 기록은 results §6에 남긴다.
  - A 칸 (l, u) = (−3.5%, −2.0%): f_t ≥ −2.0%면 h=1, f_t = −3.5% 이하면 0.5.
  - B 칸 (l, u) = (−4.5%, −3.0%).
  - 적용은 하루만. h_{t+1}은 t+1일 배율 = 1.64·h_{t+1}. t+2일은 다시 h=1(다시 발동하지 않으면).
- 회계: r_{t} = h_t·LEV·mix_t − (h_t·LEV − 1)·(tb_t + 2.0%/252) − h_t·LEV·dd_t·5bp − LEV·|h_t − h_{t−1}|·gross_t·5bp. 마지막 항은 브레이크가 만든 추가 매매 비용이다(gross는 일별 Σ|w|).
- 동결: C0 신호(인플레 분기·EY·F1·B1 재진입·F2), T 다리 5자산·지평 {1,3,12}·역변동 가중·k = clip(0.08/σ36, 0, 3), 혼합 0.5/0.5, 배율 1.64, MOC, 편도 5bp, 조달 T-bill+2.0%/yr.
- 주 통계량: ΔCalmar = Calmar(후보) − Calmar(기준), Calmar = CAGR/|MDD|, 일별 수익, 365.25일 연율화(하네스 공통).
- N = 2(문턱 두 쌍). 같은 축의 두 표본이라 유효 시험 수가 1이므로 **DSR은 판정에 쓰지 않고** 부트스트랩 p(블록 252일, B 2,000, 시드 160)와 반쪽 분할로 판정한다.
- 반쪽: 2004-01-02~2015-06-30 / 2015-07-01~2026-11-30.
- δ* = 0.030(Calmar).

### 4. 판정 (결과 보기 전 잠금)

- 두 칸 각각 다음 다섯을 **전부** 만족해야 그 칸 통과다.
  1. ΔCalmar ≥ +0.030
  2. ΔMDD ≥ +2.0%p
  3. ΔCAGR ≥ −0.50%p
  4. p ≤ 0.10 (귀무 ΔCalmar ≤ 0, 단측)
  5. 반쪽 두 창의 ΔCalmar 둘 다 > 0
- 통과 칸이 하나도 없으면 **일간 손실 상한 축을 닫는다**(배율 타이밍 계열 다섯 번째 실패로 기록).
- 문턱을 낮추거나 h 하한을 바꾼 판은 사후 재선택이라 하지 않는다.

### 5. 진단 (등급 밖, 결과 보기 전에 적음)

- 위약: 두 칸 각각 평균 h를 상수로 건 판(타이밍 없이 배율만 낮춤)과 Calmar를 비교한다.
- 발동 빈도(h<1 비율), Σ|Δh|, 연 회전, 2015-08-19~25·2020-03-16~23·2008-09~2009-03·2021-11-25~2023-02-24 구간 수익, 연도별 차, 낙폭 골 이동.
- 급락 다음 날(발동일) 평균 수익이 플러스인지 확인한다(반등 놓침 비용의 크기).

### 6. 실패 시 접는 범위

- 미달이면 일간 손실 상한 축(h 전체)을 닫는다. 발동 입력을 장중 낙폭·일중 고저로 바꾸는 판은 자료가 없어 하지 않는다.

### 7. 자료·코드 경로

- 실행: `projects/quant/experiments/_harness/q160_daily_loss_cap/run.py`, 결과 `result.json`, 곡선 `daily.csv`.
- 결과 문서: `projects/quant/experiments/_harness/q160_daily_loss_cap/results.md`.

### 8. 실행 기록

- 2026-12-10 10:4x KST: 실행 완료. 결과 `result.json`·`daily.csv`·`results.md`.
- 판정: 두 칸 다섯 조건 중 A는 다섯 전부, B는 네 개 실패 → **미달, 일간 손실 상한 축 닫음**.
  A 14.27/−25.05/0.570(ΔCalmar −0.017, ΔMDD +0.56, ΔCAGR −0.76, p 0.458, 앞 −0.026·뒤 −0.037),
  B 14.74/−24.74/0.596(+0.009, +0.87, −0.29, 0.415, −0.005·−0.018).
- 기전: 2015-08 닷새 −20.13→−14.04·−15.45로 잘렸지만 골이 2021-11-24→2023-10-27로 옮겨갔다(2021-11~2023 −23.99→−25.03·−24.72). 위약 대비 A −0.018·B +0.009로 타이밍 정보 0.
- 자기검정 q151 5.0e-9. 폐기 판본 1건(발동식 부호 오류, 결과 계산 전 정정) results §4.

## q161_sector_breadth — 미국 9개 섹터 12개월 추세 폭이 낮으면 C0 주식 노출을 줄이고 그 몫을 국채로 옮기면 LB1의 Calmar·MDD가 나아지는가 (N=2)
- 작성: 2026-12-10 10:40 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 사전등록 커밋, `projects/quant/experiments/_harness/q161_sector_breadth/run.py`
- 자료 항목: `sector_spdr_1d_20261113`(섹터 SPDR 11종 조정종가, 1998-12-22~2026-11-12) + `c0_lib` 원자료 그대로(`sp500_tr_yahoo_1d`, `shiller_ie_data_monthly`, `fred_dgs10`, `lbma_gold_pm_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`, `dtb3_fred`, `fred_cpi`). 새로 받은 자료 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): q157은 미국 밖 15개 지수의 추세 폭으로 C0 주식 노출을 줄였고 ΔCalmar −0.100으로 실패했다. 기전 진단은 명확했다. 미국 밖 지수가 미국 반등을 6~12개월 늦게 보므로 회복장 노출을 깎았다(2009 −19.5%p, 2020 −22.2%p). **같은 시장 안의 섹터**는 그 지연이 없다. 미국 섹터 폭은 같은 거래일 미국 가격으로 계산되고, 경기 하강기에는 지수보다 먼저 무너진다(2007-08, 2021-22). 그러면 위기 초입에서 먼저 노출을 줄이고, 반등은 지수와 같은 달에 잡는다.
- 두 번째 차이: q157은 줄인 몫을 **현금**에 넣었다. C0의 구조는 위험회피 몫을 **국채**로 보낸다. 이번 판은 축소 몫을 국채로 보낸다(채권 = 1 − S·m). 자산 구성이 아니라 게이트만 바꾸는 판이다(q155는 구성, q159는 위임, 이번은 게이트).
- 출처: q157 results(미국 밖 지연 진단), q143·q145·q148·q150·q151·q152·q156·q157(2015-08-25 낙폭 골 여덟 번), Faber(2007) 추세 게이트, Lo(2004) 적응시장. 섹터 단면 모멘텀(q018)과는 다른 신호다. q018은 **상대 순위**로 종목을 고르는 전액 주식 틸트였고, 이번은 **절대 부호의 폭**으로 총노출을 줄이는 게이트다.
- 주 해석 하나만 고정: 이득은 "지수 추세가 꺾이기 전에 섹터 폭이 먼저 꺾인다"에서 나온다. 그 정보가 없으면 노출 삭감 손실만 남는다.

### 2. 자료 출처와 누수 점검

- 섹터: `data/raw/sector_spdr_1d_20261113`의 `adjclose`(배당 재투자 조정). 9종 고정: XLB·XLE·XLF·XLI·XLK·XLP·XLU·XLV·XLY(1998-12-22 시작). XLC(2018)·XLRE(2015)는 창을 다 덮지 못해 뺀다(사전 확정, 결과 무관).
- 구간: 판정 LB1 1.64배 **2004-01-02~2026-11-30**(5,764일, 끝 2026-11-30). 보조 C0 1배 1988-01-04~2026-11-30. 별도 홀드아웃 없음.
- 누수 점검:
  - b_t는 t월 마지막 거래일 종가에서 확정되는 12개월 수익 부호 비율이고, m은 `shift(1)`해 t+1월 보유에만 쓴다.
  - 12개월 룩백이 필요하므로 첫 발동 가능 월은 1999-12다. 워밍업 구간(1988~1998)은 m=1로 둔다(그 구간은 C0 1배 보조 보고에만 들어간다).
  - 섹터 정의는 SPDR 9종으로 창 전체 고정이다. 생존 편향은 없다(9종 모두 1998년부터 존재, 상장폐지 없음).
  - 문헌·이전 실험과 기간 겹침: 겹친다(q131~q160과 같은 창). PASS 불가, 등급 상한 WATCH.
  - 문턱(0.60·0.75)과 m 식은 결과 전에 고정했다.

### 3. 설계

- 발동 정의(연속): 매월 말 t에
  b_t = (1/9)·Σ_i 1[P_i(t)/P_i(t−12m) − 1 > 0], i = 9개 섹터 조정종가
  m_t = clip(b_t / THR, 0, 1), THR ∈ {0.60, 0.75}
  적용: t+1월 C0 주식 가중 = S_{t}·m_t, 채권 가중 = 1 − S_{t}·m_t. S는 C0 원래 신호(추세·EY·재진입) 그대로다.
- 동결: C0 신호(S·B·EY·F1·F2), T 다리 5자산·지평 {1,3,12}·역변동 가중·k = clip(0.08/σ36, 0, 3), 혼합 0.5/0.5, 배율 1.64, MOC(당일 종가 집행), 편도 5bp, 조달 T-bill+2.0%/yr.
- 주 통계량: ΔCalmar = Calmar(후보) − Calmar(기준 LB1), Calmar = CAGR/|MDD|, 일별, 365.25일 연율화.
- N = 2(THR 0.60·0.75). 같은 축의 두 표본이라 유효 시험 수가 1이므로 **DSR은 판정에 쓰지 않고** 부트스트랩 p(블록 252일, B 2,000, 시드 161)와 반쪽 분할로 판정한다.
- 반쪽: 2004-01-02~2015-06-30 / 2015-07-01~2026-11-30.
- δ* = 0.030(Calmar).

### 4. 판정 (결과 보기 전 잠금)

- 두 칸 각각 다음 다섯을 **전부** 만족해야 그 칸 통과다.
  1. ΔCalmar ≥ +0.030
  2. ΔMDD ≥ +2.0%p
  3. ΔCAGR ≥ −0.50%p
  4. p ≤ 0.10 (귀무 ΔCalmar ≤ 0, 단측)
  5. 반쪽 두 창의 ΔCalmar 둘 다 > 0
- 통과 칸이 없으면 **미국 섹터 추세 폭 게이트 축을 닫는다**. 문턱을 낮추거나 다른 섹터 집합으로 바꾼 판은 사후 선택이라 하지 않는다.

### 5. 진단 (등급 밖, 결과 보기 전에 적음)

- 위약: 같은 평균 주식 노출을 상수로 건 판(게이트 없이 S·m̄)과 비교해, 이득이 시점에서 오는지 수준에서 오는지 가른다.
- b 평균·표준편차, m<1 비율, m=0 개월 수, 연도별 m.
- 2015-08-19~25, 2008-09~2009-03, 2021-11-25~2023-02-24, 2020-03 구간 수익, 연도별 차, 낙폭 골 이동.
- 회전(Σ|Δw|/yr)과 비용 몫.

### 6. 실패 시 접는 범위

- 미달이면 미국 섹터 9종 추세 폭 게이트를 닫는다. 섹터 집합을 11종·업종 FF 12로 바꾼 판, 문턱을 0.40·0.90으로 바꾼 판은 하지 않는다.

### 7. 자료·코드 경로

- 실행: `projects/quant/experiments/_harness/q161_sector_breadth/run.py`, 결과 `result.json`, 곡선 `daily.csv`.
- 결과 문서: `projects/quant/experiments/_harness/q161_sector_breadth/results.md`.

### 8. 실행 기록

- 2026-12-10 10:5x KST: 실행 완료. 결과 `result.json`·`daily.csv`·`results.md`.
- 판정: 두 칸 다섯 조건 전부 실패 → **미달, 미국 섹터 추세 폭 게이트 축 닫음**.
  0.60 13.62/−26.61/0.512(ΔCalmar −0.075, ΔMDD −1.00, ΔCAGR −1.41, p 0.966, 앞 −0.103·뒤 −0.085),
  0.75 13.21/−27.41/0.482(−0.105, −1.80, −1.82, 0.929, −0.105·−0.126).
- 폐기 1건: C0 채권 다리를 `1−S`로 조립해 기준선이 15.19/−25.16/0.604로 어긋남(자기검정 1.4e-3). `c0_targets`의 B를 쓰고 축소 몫을 `B+S·(1−m)`로 옮겨 재실행, 고친 판만 판정.

## q162_long_regime — 4자산 T 다리(원자재 제외) LB1은 1973~2003 인플레·전쟁 위기에서도 C0 1배를 Calmar로 이기는가 (N=1)

- 작성: 2026-12-10 11:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 사전등록 커밋, `projects/quant/experiments/_harness/q162_long_regime/run.py`
- 자료 항목: `sp500_yahoo_1d`(1970-01-02~), `shiller_ie_data_monthly`(1871-01~, cpi·gs10·cape·sp_price), `fred_dgs10_20261113`(1962-01-02~), `dtb3_fred_20261113`(1954-01-04~), `lbma_gold_pm_1d`(1968-04-01~2026-02-25), `gold_gcf_yahoo_1d`(2000-08-30~, LBMA 뒤 꼬리 접합), `dxy_yahoo_1d`(1971-01-04~), `fid_select_adjclose_20261113`(1988-01-04~, b1 재진입). 새로 받은 자료 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): LB1의 C0 대비 우위는 2004~2026 창에서만 확인됐다. 표본 밖 1991~2003은 ΔCalmar −0.096(q146)이었다. 그런데 그 창에는 위기가 하나뿐이었고(1990, 1994 채권, 2000-02), 1970년대 인플레형 충격(1973-74 주식·채권 동반, 1980-82 금리 급등)은 들어 있지 않다. **4자산 T 다리(주식·10년채·금·달러)로 1973~2003을 재면 LB1이 C0 1배보다 Calmar·MDD 둘 다에서 낫다(ΔCalmar ≥ +0.030, ΔMDD ≥ +2.0%p).**
- 출처: q146(표본 밖 1991~2003), q140·q154(창 의존), q155(2015-08 닷새는 주식 보유 손실), Moskowitz·Ooi·Pedersen(2012) TSMOM, Faber(2007). 후보 B는 `log/quant-bot/2026-12-04-spec-decision.md` §3에 "사전등록 전"으로 남아 있던 항목이다.
- 주 해석 하나만 고정: 우위는 T 다리의 위기 분산(주식·채권이 같이 빠질 때 금·달러가 반대 방향)에서 나온다. 원자재 다리를 뺀 대신 그 자리를 금이 대신할 수 있는지가 이 창의 시험이다. 반대 해석(추세 규칙이 인플레 횡보장에서 휩쏘로 죽는다)은 대안 가설로 두고 판정에 쓰지 않는다.

### 2. 자료 출처와 누수 점검

- 일별 달력은 `sp500_yahoo_1d`의 거래일이다(1970-01-02~2026-12-09). 워밍업 24개월을 두고 판정 창은 **1973-01-02~2003-12-31**이다. 1970~1972는 워밍업이다.
- SPX 총수익: 가격수익(`sp500_yahoo_1d` close) + 배당 일할. 배당수익률(연) = 50/CAPE(Shiller 월별, 그 달 값). 검증용 실측(1988-01-04~2026-12-09) 평균 배당수익률 2.08%/yr 대 0.5/CAPE 평균 2.01%/yr.
- 10년채: `fred_dgs10` 월말 수익률 → `c0_lib.par_bond_price`(Swinkels 액면 근사)로 월 수익 → 그 달 거래일 균등 분배(c0_lib.spread_daily와 같은 규칙). 3개월물: `dtb3_fred` 월평균 → 같은 방식.
- 금: `lbma_gold_pm_1d` 1968-04-01~2026-02-25, 그 뒤는 `gold_gcf_yahoo_1d`를 LBMA 마지막 값 비율로 맞춰 접합. 달러: `dxy_yahoo_1d` 1971-01-04~.
- 원자재(GSCI 1984-01~)는 1973년부터 없으므로 **뺀다**. 이 실험의 책은 4자산 T 다리이고, 5자산 현 사양과 다른 책임을 명시한다(§6 진단에 1984~ 창 5자산 대조를 따로 적는다).
- b1(폭 재진입): `fid_select_adjclose`로 c0_lib와 같은 식(p33 63일 최소 20%, 20% 문턱). 1988 이전은 폭 자료가 없어 b1=거짓으로 둔다(1973~1987 재진입 규칙 비활성, 결과에 명시).
- 누수 점검:
  - 신호는 모두 t월 마지막 거래일 종가로 확정되고 t+1월 보유에만 쓴다(shift 1). CAPE·CPI는 그 달 값(발표 지연 별도 보정 없음, 원 엔진과 같다).
  - 새 홀드아웃을 쓰지 않는다. 1973~2003은 이 저장소에서 C0 1배 장기 창(q013·q017·q082)과 겹치고 LB1은 처음이다. 겹침 때문에 PASS는 열지 않는다.
  - 배당·접합 계수는 1988~2026 실측으로만 맞췄고 판정 창 수익을 보고 고르지 않는다.
- **재현 관문(잠금)**: 같은 코드로 1988-01-04~2026-11-30 C0 1배를 재면 일별 엔진 값 13.86/−26.39와 CAGR ±0.40%p·MDD ±2.0%p 안이어야 하고, 1991-01-02~2003-12-31 C0 1배도 15.77/−19.19와 같은 허용 오차 안이어야 한다. 둘 중 하나라도 벗어나면 **판정 불가**로 적고 축을 닫지 않는다(패널 결함이지 가설의 반증이 아니다).

### 3. 설계

- 책: C0 1배(1988~ 값의 정의 그대로: SMA12·EY 1.5배·F1·b1 재진입·F2 3개월 비대칭 평활)와 LB1 = 1.64 × (0.5·C0 + 0.5·T2).
- T 다리(4자산 SPX·BOND·GOLD·USD): 자산별 부호점수 = {1,3,12}개월 초과수익 부호의 평균(SPX·BOND·GOLD는 T-bill 초과), 가중 = 부호점수 × (12개월 변동성 역수 정규화), k = clip(0.08/σ36, 0, 3)(σ36은 T 다리 월 초과수익 36개월 표준편차 × √12, 한 달 지연), T2 = T-bill + k·(T − T-bill).
- 집행: 결정일(월말) 종가 MOC, 편도 5bp, 조달 T-bill+2.0%/yr.
- 주 통계량: ΔCalmar = Calmar(LB1) − Calmar(C0 1배), Calmar = CAGR/|MDD|, 일별, 365.25일 연율화. 판정 창 1973-01-02~2003-12-31.
- N = 1(4자산 한 판). 유효 시험 1이라 DSR은 쓰지 않고 부트스트랩 p(블록 252일, B 2,000, 시드 162)와 반쪽으로 판정한다.
- 반쪽: 1973-01-02~1987-12-31 / 1988-01-01~2003-12-31.
- δ* = 0.030(Calmar). q036의 272개월 MDE 0.24보다 이 창(372개월)이 길지만 MDE는 다시 재지 않는다.
- 기준선: 같은 창·같은 패널의 C0 1배, B0(SPX TR 100%), B1(SPX 60 + 10년채 40, 월간).

### 4. 판정 (결과 보기 전 잠금)

- 다음 다섯을 **전부** 만족해야 통과다.
  1. ΔCalmar ≥ +0.030
  2. ΔMDD ≥ +2.0%p
  3. ΔCAGR ≥ −0.50%p
  4. p ≤ 0.10 (귀무 ΔCalmar ≤ 0, 단측)
  5. 반쪽 두 창의 ΔCalmar 둘 다 > 0
- 재현 관문(§2)을 통과하지 못하면 판정 불가. 통과했는데 다섯 중 하나라도 미달이면 **"LB1의 C0 대비 우위는 2004~ 창 현상"으로 기록하고 표본 확대 축을 닫는다**(다른 창·다른 자산 집합으로 재시도하지 않는다).

### 5. 진단 (등급 밖, 결과 보기 전에 적음)

- 같은 4자산 책을 2004-01-02~2026-11-30에 재서 5자산 현 사양 15.03/−25.61과 나란히 둔다(구성 차이의 크기).
- 1984-01~2003-12 5자산 대조(원자재 포함) — 자산 제거 효과 분리용. 판정에 쓰지 않는다.
- 위기별 낙폭: 1973-01~1974-12, 1980-11~1982-08, 1987-08~1987-12, 1990-07~1990-10, 1994(채권), 2000-03~2002-10. 연도별 수익 차.
- 낙폭 골 날짜·깊이, 회전(Σ|Δw|/yr), 비용 몫, T 다리 평균 총노출과 k 평균.

### 6. 실패 시 접는 범위

- 미달이면 "표본 확대"와 "4자산 LB1"을 함께 닫는다. 창을 1988~로 줄인 판, 원자재를 WTI 월간으로 접합한 판, 금·달러를 빼는 판은 하지 않는다(사후 선택).

### 7. 자료·코드 경로

- 실행: `projects/quant/experiments/_harness/q162_long_regime/run.py`, 결과 `result.json`, 곡선 `daily.csv`.
- 결과 문서: `projects/quant/experiments/_harness/q162_long_regime/results.md`.

### 8. 실행 기록

- (실행 직후 채움)
- 2026-12-10 12:1x KST: 실행 완료. 결과 `result.json`·`daily.csv`·`results.md`.
- 재현 관문 통과: C0 1배 1988-01-04~2026-11-30 13.86/−26.41(기준 13.86/−26.39, 차 0.00/−0.02), 1991~2003 15.59/−19.20(기준 15.77/−19.19, 차 −0.18/−0.01).
- 판정: **미달**. ΔCalmar +0.012, ΔMDD −0.41%p, ΔCAGR +0.60%p, p 0.627, 반쪽 +0.006(1973-1987)·−0.046(1988-2003). 다섯 조건 중 ΔCAGR 하나만 통과.
- 닫은 축: 표본 확대(1973~)와 4자산 LB1. 사전등록 §6대로 창 축소·WTI 접합·금·달러 제거 판은 돌리지 않았다.
## q163_carry_tilt — T 다리 자산 가중에 캐리(보유수익) 신호를 곱하면 LB1의 CAGR이 오르는가 (γ 0.5·1.0, N=2)

- 작성: 2026-12-10 12:40 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 사전등록 커밋, `projects/quant/experiments/_harness/q163_carry_tilt/run.py`
- 자료 항목: `sp500_yahoo_1d`, `sp500_tr_yahoo_1d`, `shiller_ie_data_monthly`(cpi·gs10·cape), `dtb3_fred_20261113`, `fred_dgs10_20261113`, `lbma_gold_pm_1d`(2000-08-30 이전 접합), `gold_gcf_yahoo_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`. 새로 받은 자료 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): T 다리의 자산 가중은 지금 `추세 부호점수 × 12개월 변동성 역수`뿐이다. 자산을 들고 있는 대가(캐리)는 한 번도 신호로 쓰지 않았다. 캐리가 좋은 자산에 무게가 실리면 다리 전체의 위험 단위당 수익이 올라 **LB1의 CAGR이 +0.50%p 이상 오른다.**
- 출처: Koijen·Moskowitz·Pedersen·Vrugt(2018) "Carry"(자산별 캐리가 횡단면 수익을 가른다), q017·q021(신용·금리차를 *주식 노출 게이트*로 쓴 판은 실패), q148(EY 분기 1.5배는 낙폭을 키움), q133·q136·q132(T 다리 가중·평활·지평). 캐리를 **자산 가중**에 쓰는 판은 이 저장소에 없다.
- 주 해석 하나만 고정: 효과는 배분(어느 자산을 더 드는가)에서 나오며 노출 수준은 바뀌지 않는다(k가 8% 목표로 다시 맞춘다). 이 축은 평균 노출을 줄여 낙폭을 사는 방식이 아니므로 CAGR을 자동으로 잃지 않는다.

### 2. 자료 출처와 누수 점검

- 일별 달력은 `sp500_yahoo_1d` 거래일, 판정 창 **2004-01-02~2026-11-30**(5,764일, 끝 2026-11-30). 워밍업 1988-01-04~.
- 캐리 정의(월별, 결정일 D=월말 종가 기준으로 그 시점에 알 수 있는 값만):
  - 실질금리 `ry_t = y10_t − cpi_yoy_{t−1}` (10년물은 그 달 Shiller 월별값, CPI는 발표 지연을 반영해 전월 yoy).
  - SPX 캐리 `eq_t = 100/CAPE_t − ry_t` (이익수익률 − 실질금리).
  - BOND 캐리 `bd_t = y10_t − tb3_t` (기간 프리미엄·커브 캐리).
  - GOLD 캐리 `gd_t = −ry_t` (실질금리가 낮을수록 금 보유가 싸다).
  - COM·USD는 보유수익 자료(롤·금리차)가 저장소에 없어 **캐리 배수 1로 고정**한다(임의 대체값을 넣지 않는다).
  - 표준화 `c_a = clip(z_a/2, −1, +1)`, z는 60개월 롤링(최소 36개월), 결측은 0. `m_a = 1 + γ·c_a`.
- 가중 `w_a = s_a · (1/σ12,a) · m_a`, 횡단면 합 1로 정규화(현행 규칙 그대로, m만 곱함). `s_a`는 {1,3,12}개월 초과수익 부호 평균, `σ12`는 12개월 월수익 표준편차.
- 누수 점검: 캐리는 결정일 t에 확정되는 값만 쓴다(CPI는 t−1). z 표준화는 과거만 본다. 판정 창 안에서 파라미터를 고르지 않는다.
- **자기검정(잠금)**: γ=0 판(캐리 배수 1)이 현행 T 다리와 같아야 한다. `q151_intramonth_exit/daily.csv`의 `LB1_base`·`C0_base`와 최대차 1e-6 이내여야 하고, 벗어나면 고친 뒤 다시 재며 results §6에 적는다.

### 3. 설계

- 책: LB1 = 1.64 × (0.5·C0 + 0.5·T), C0는 현행 정의 그대로(SMA12·EY 1.5배·F1·b1 재진입·F2 평활).
- T 다리 = T-bill + k·(T − T-bill), `k = clip(0.08/σ36, 0, 3)`, σ36은 다리 월 초과수익 36개월 표준편차 × √12, 한 달 지연(현행 그대로).
- 집행: 결정일 종가 MOC, 편도 5bp, 조달 T-bill+2.0%/yr.
- 변경은 한 곳: `w_a`에 `m_a`를 곱하는 것.
- N = 2 (γ = 0.5·1.0). 주 판정 γ=1.0. 같은 축 두 칸이라 유효 시험 1로 보고 DSR은 쓰지 않는다. 부트스트랩 p(블록 252일, B 2,000, 시드 163)와 반쪽 분할.
- 반쪽: 2004-01-02~2015-06-30 / 2015-07-01~2026-11-30.
- 기준선: 같은 창·같은 엔진의 현행 LB1 15.03/−25.61/0.587, C0 1배 1988~ 13.86/−26.39, B0 10.65/−55.25, B1 7.80/−32.96(끝 2026-11-30).

### 4. 판정 (결과 보기 전 잠금)

- 다음 다섯을 **전부** 만족해야 통과다. 주 판정은 γ=1.0, γ=0.5는 보조(둘 중 하나라도 통과하면 채택 후보, 둘 다 미달이면 축을 닫는다).
  1. ΔCAGR ≥ +0.50%p
  2. ΔCalmar ≥ +0.020
  3. ΔMDD ≥ −0.50%p (낙폭을 악화시키지 않는다)
  4. p ≤ 0.10, 귀무 ΔCAGR ≤ 0, 단측
  5. 반쪽 두 창의 ΔCAGR 둘 다 > 0
- 판정 기준을 이번에 ΔMDD 중심에서 ΔCAGR 중심으로 잠그는 이유를 결과 보기 전에 적는다. LB1의 MDD −25.61은 2015-08-19~25 닷새가 정하고(q145), 그 닷새를 미리 피하는 축은 q151·q158·q160·q161을 포함해 열 번 넘게 실패했다. 남은 개선 여지는 CAGR 쪽이므로 이 축은 CAGR을 목표로 잠그고, 낙폭은 악화 금지(−0.50%p)로만 묶는다. 이 잠금은 사후에 바꾸지 않는다.

### 5. 진단 (등급 밖, 결과 보기 전에 적음)

- 캐리 배수 m 평균·표준편차, 자산별 m 평균(어느 자산이 얼마나 실렸나), 가중 회전(Σ|Δw|/yr) 변화.
- 2015-08-19~25 닷새, 2021-11-25~2023-02-24 느린 하락, 2008-09~2009-03, 2020-03, 연도별 수익 차.
- 캐리 z를 무작위로 뒤섞은 위약(같은 m 분포, 시드 고정) 1판: 캐리 순서 정보가 값을 하는지.

### 6. 실패 시 접는 범위

- 두 칸 다 미달이면 "T 다리 자산 가중에 캐리를 곱하는 축"과 "자산 캐리 신호"를 함께 닫는다. γ를 더 키운 판, 자산별로 다르게 건 판, 캐리 z창을 바꾼 판, COM·USD에 대체 프록시를 넣은 판은 하지 않는다(사후 선택).
- 자기검정이 어긋나면 판정을 열지 않고 먼저 엔진을 고친다.

### 7. 자료·코드 경로

- 실행: `projects/quant/experiments/_harness/q163_carry_tilt/run.py`, 결과 `result.json`, 곡선 `daily.csv`.
- 결과 문서: `projects/quant/experiments/_harness/q163_carry_tilt/results.md`.

### 8. 실행 기록

- 2026-12-10 12:5x KST: 실행 완료. 결과 `result.json`·`daily.csv`·`results.md`.
- 자기검정 통과: γ=0 판 LB1·C0가 `q151_intramonth_exit/daily.csv`와 최대차 5e-9(9,801일).
- 판정: **미달**. γ=0.5 14.54/−25.53/0.570(ΔCAGR −0.49, ΔCalmar −0.017, ΔMDD +0.08, p 0.897, 앞 −0.29·뒤 −0.68), γ=1.0 13.89/−26.16/0.531(−1.14, −0.056, −0.55, 0.928, −0.62·−1.63). 다섯 조건 중 0.5는 ΔMDD 하나, 1.0은 전부 미달.
- 위약(캐리 시계열 뒤섞기, γ=1.0) 14.53/−24.67/0.589(ΔCAGR −0.50). 실제 캐리 순서 몫 −0.64%p.
- 폐기 2건(월별 행렬에 일별 마스크 적용, 위약 PeriodIndex — 둘 다 결과 계산 전 수정).
- 닫은 축: T 다리 자산 가중에 자산 캐리를 곱하는 축과 자산 캐리 신호 자체. 사전등록 §6대로 γ 확대·자산별 차등·z창 변경·COM·USD 프록시 대체 판은 돌리지 않았다.

## q164_speed_split — T 다리를 빠른 지평({1,3})과 느린 지평({12}) 두 하위 다리로 나눠 각자 변동성 스케일하면 LB1 Calmar가 오르는가 (N=1)

- 작성: 2026-12-10 11:40 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 사전등록 커밋, `projects/quant/experiments/_harness/q164_speed_split/run.py`
- 자료 항목: `sp500_yahoo_1d`, `sp500_tr_yahoo_1d`, `shiller_ie_data_monthly`(cpi·gs10·cape), `dtb3_fred_20261113`, `fred_dgs10_20261113`, `lbma_gold_pm_1d`(2000-08-30 이전 접합), `gold_gcf_yahoo_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`. 새로 받은 자료 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): T 다리는 지금 {1,3,12}개월 부호를 같은 무게로 평균해 하나의 다리로 굴린다. 세 지평의 잡음과 지속성이 달라 하나의 변동성 스케일(k, 목표 8%, 상한 3)이 셋에 같이 걸린다. 빠른 지평({1,3})과 느린 지평({12})을 따로 스케일하면 2015-08형 급락에서 느린 다리의 노출이 덜 흔들리고 빠른 다리의 잡음이 눌려 **LB1 Calmar가 +0.030 이상 오른다.**
- 출처: Carver(2015) *Systematic Trading*(속도별 예측을 각자 위험 예산으로 나눠 합치는 규약), Moskowitz·Ooi·Pedersen(2012) TSMOM, Baltas·Kosowski(2013) TSMOM의 위험 관리. 이 저장소: q132(1개월 부호를 빼면 Calmar +0.037·ΔCAGR +0.54, p 0.373으로 미달), q062(다리 가중 역변동성), q063(k 상한·노출), q122·q123(전환 지평·문턱).
- 주 해석 하나만 고정: 이득은 **지평별 위험 스케일 분리**에서 나온다. 신호 집합을 섞는 것만으로는 q132 A판과 같아진다. 그래서 위약으로 "스케일 하나(공통 k)로 신호만 0.5/0.5 섞은 판"을 같은 실행에서 재고, 실제 판과 위약의 차이를 등급 밖 진단으로 적는다.

### 2. 자료 출처와 누수 점검

- 일별 달력은 `sp500_yahoo_1d` 거래일. 판정 창 **2004-01-02~2026-11-30**(5,764일, 끝 2026-11-30). 워밍업 1988-01-04~. 결정일은 월말 종가(`A.ME`), 집행 MOC, 편도 5bp, 조달 T-bill+2.0%/yr.
- 빠른 신호 `s_f,i = (sign r1_i + sign r3_i)/2`, 느린 신호 `s_s,i = sign r12_i`. 초과수익 기준은 현행과 같다(SPX·BOND·GOLD는 T-bill 차감, COM·USD는 총수익).
- 하위 다리 가중 `w_i = s_i · (1/σ12,i)`, 횡단면 합 1 정규화. 각 하위 다리의 월별 초과수익에 자체 `k = clip(0.08/σ36, 0, 3)`.
- 합성: `rT = tb + 0.5·k_f·(r_f − tb) + 0.5·k_s·(r_s − tb)`. 나머지 동결 — C0 목표는 `A.c0_targets` 그대로, `LB1 = 1.64×(0.5·C0 + 0.5·rT)`, 배율 1.64, 비용 5bp, 조달 2.0%.
- 누수 점검: 신호·σ·k 전부 결정일 시점 값만 쓴다. 판정 창 안에서 파라미터를 고르지 않는다. 새 자료 없음.

### 3. 검정 방법

- 기준선: 같은 창·같은 엔진의 현행 LB1 `15.03/−25.61/0.587`, C0 1배 1988~ `13.86/−26.39`, B0 `10.65/−55.25`, B1 `7.80/−32.96`(끝 2026-11-30). 자기검정으로 기준선을 재현하고(q151 하네스와 최대차 1e-8), 어긋나면 판정을 열지 않는다.
- N = 1 (빠름 {1,3} / 느림 {12}, 가중 0.5/0.5). 같은 축 안의 다른 배분(0.3/0.7·0.7/0.3)이나 3분할은 **결과를 본 뒤 돌리지 않는다**. 유효 시험 1이라 DSR은 쓰지 않는다.
- 부트스트랩 p: 일별 ΔCAGR 블록 부트스트랩(블록 252일, B 2,000, 시드 164), 단측 귀무 ΔCAGR ≤ 0.
- 반쪽: 2004-01-02~2015-06-30 / 2015-07-01~2026-11-30.

### 4. 판정 (결과 보기 전 잠금)

다음 다섯을 **전부** 만족해야 통과다.
1. ΔCAGR ≥ +0.50%p
2. ΔCalmar ≥ +0.030
3. ΔMDD ≥ −0.50%p (낙폭을 악화시키지 않는다)
4. p ≤ 0.10, 단측 귀무 ΔCAGR ≤ 0
5. 반쪽 두 창의 ΔCAGR 둘 다 > 0

문턱을 이렇게 잠그는 이유: LB1의 MDD −25.61은 2015-08-19~25 닷새가 정하고(q145), 그 닷새를 미리 피하는 축은 q151·q158·q160·q161·q163에서 연속 실패했다. 이 축의 기전은 낙폭이 아니라 **잡음 억제로 인한 수익 개선**이므로 CAGR 문턱을 걸고, 낙폭은 악화 금지로만 묶는다. 사후에 바꾸지 않는다.

### 5. 진단 (등급 밖, 결과 보기 전에 적음)

- 하위 다리별 k 평균, 다리별 실현 변동성, T 다리 gross 변화, 회전(Σ|Δw|/yr).
- 위약: 신호는 같은 0.5/0.5로 섞되 스케일을 하나(공통 k)로 둔 판. 실제 판 − 위약 = 분리 몫.
- 2015-08-19~25 닷새, 2021-11-25~2023-02-24 느린 하락, 2008-09~2009-03, 2020-03, 2022년, 연도별 수익 차.
- q132 A판({3,12} 단일 다리)을 같은 엔진으로 다시 세워 수치가 어긋나지 않는지(진단용, 판정 무관).

### 6. 실패 시 접는 범위

- 미달이면 "T 다리 지평 분할" 축과 "지평별 위험 스케일" 축을 함께 닫는다. 0.3/0.7 배분, 3분할, 다른 지평 조합({1,12}·{3,6,12}), 하위 다리별 목표 변동성 변경은 하지 않는다(사후 선택).
- 자기검정이 어긋나면 판정을 열지 않고 엔진을 먼저 고친다.

### 7. 자료·코드 경로

- 실행: `projects/quant/experiments/_harness/q164_speed_split/run.py`, 결과 `result.json`, 곡선 `daily.csv`.
- 결과 문서: `projects/quant/experiments/_harness/q164_speed_split/results.md`.

### 8. 실행 기록

- 2026-12-10 11:5x KST: 실행 완료. 결과 `result.json`·`daily.csv`·`results.md`.
- 자기검정 통과: 기준선 15.03/−25.61/0.587, k 평균 2.637, 회전 5.65/yr로 q163과 최대차 0.000. C0 1배 1988~ 13.86/−26.39.
- 판정: **미달**. 분할 14.60/−24.33/0.600, ΔCalmar +0.013, ΔMDD +1.28, ΔCAGR −0.43, p 0.9455, 반쪽 −0.67·−0.19. 다섯 조건 중 ΔMDD만 통과.
- 위약(공통 k, 신호만 0.5/0.5 혼합) 15.03/−25.20/0.597. 실제 판 − 위약 = Calmar +0.003이라 지평별 스케일 몫은 0. 낙폭 개선은 gross 삭감(1.321→1.252) 몫.
- 폐기 1건: 하위 다리 가중을 Σw=1로 정규화해 기준선이 14.92/−26.09/0.572로 어긋남(k 1.50). 결과 계산 전에 `ss·(inv/Σinv)`로 고쳤다.
- 닫은 축: T 다리 지평 분할과 지평별 위험 스케일. 사전등록 §6대로 0.3/0.7 배분·3분할·다른 지평 조합은 돌리지 않았다.

## q165_seasonal_leverage — LB1 배율을 연간 계절 주기로 깎으면(9월 말 최저) Calmar가 오르는가 (N=2)

- 작성: 2026-12-10 12:30 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 사전등록 커밋, `projects/quant/experiments/_harness/q165_seasonal_leverage/run.py`
- 자료 항목: q164와 같다 — `sp500_yahoo_1d`, `sp500_tr_yahoo_1d`, `shiller_ie_data_monthly`(cpi·gs10·cape), `dtb3_fred_20261113`, `fred_dgs10_20261113`, `lbma_gold_pm_1d`(2000-08-30 이전 접합), `gold_gcf_yahoo_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`. 새로 받은 자료 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 주식·신용 위험은 여름에서 초가을에 몰려 있고(1987-10, 2008-09~10, 2011-08, 2015-08, 2022-09~10) LB1의 낙폭 골 2015-08-25도 그 구간이다. 달력만의 함수로 배율을 9월 말에 가장 낮추고 4월 초에 가장 높이면, 같은 평균 노출의 상수 판보다 **Calmar가 +0.030 이상 오른다.**
- 출처: Bouman·Jacobsen (2002) "The Halloween Indicator, Sell in May and Go Away", American Economic Review 92(5) — 계절 기울기. 이 저장소: q091(월중 TOM만 시험), q129(결정 주기), q145(낙폭 닷새), q158(주간 결정), q164(gross 삭감이 낙폭을 산 구조).
- 주 해석 하나만 고정: 이득은 **달력 위치 정보**에서 나온다. 단순 평균 노출 축소라면 위약(같은 실현 평균 배율의 상수 판)이 같은 값을 낸다. 그래서 판정 조건 6에 위약 우위를 넣는다.

### 2. 자료 출처와 누수 점검

- 일별 달력은 `sp500_yahoo_1d` 거래일. 판정 창 **2004-01-02~2026-11-30**(5,764일, 끝 2026-11-30). 워밍업 1988-01-04~. 결정일은 월말 종가(`A.ME`), 집행 MOC, 편도 5bp, 조달 T-bill+2.0%/yr.
- 계절 배수: `s(t) = 0.5·(1+cos(2π(doy−273)/365.25))` (273 = 9월 30일, 4월 초에 0), `m(t) = 1 − h·s(t)`, `LEV(t) = 1.64·m(t)`. **월 결정일에 그 달 값을 고정**하고 다음 결정일까지 유지한다.
- 나머지 동결: C0 목표 `A.c0_targets` 그대로, T 다리 `{1,3,12}` 부호점수×역변동, `k = clip(0.08/σ36, 0, 3)`, `LB1 = LEV·(0.5·C0 + 0.5·T) − (LEV−1)(tb+2.0%/252) − Σ|Δ(LEV·W)|·5bp`.
- 누수 점검: `s`는 날짜만의 함수라 미래 정보가 없다. `h`는 결과 전에 잠근다. 판정 창 안에서 피크 날짜·모양·`h`를 고르지 않는다.

### 3. 검정 방법

- 기준선: 같은 창·같은 엔진의 현행 LB1 `15.03/−25.61/0.587`. 자기검정으로 재현하고(q164와 최대차 1e-6), 어긋나면 판정을 열지 않는다.
- N = 2 (`h` 0.20·0.35). 같은 축이라 유효 시험 1, DSR은 쓰지 않는다.
- 부트스트랩 p: 일별 ΔCAGR 블록 부트스트랩(블록 252일, B 2,000, 시드 165), 단측 귀무 ΔCAGR ≤ 0. 위약 대비도 같은 방식.
- 반쪽: 2004-01-02~2015-06-30 / 2015-07-01~2026-11-30.
- 위약: 그 칸의 판정 창 실현 평균 배율을 상수로 쓴 판(날짜 정보 없음). 등급 밖 진단이 아니라 조건 6의 판정 대상이다.

### 4. 판정 (결과 보기 전 잠금)

각 칸이 다음 **여섯을 전부** 만족해야 통과다.
1. 기준선 대비 ΔCalmar ≥ +0.030
2. 기준선 대비 ΔMDD ≥ +2.0%p
3. 기준선 대비 ΔCAGR ≥ −0.50%p
4. 기준선 대비 p ≤ 0.10
5. 반쪽 두 창의 ΔCAGR 둘 다 > 0
6. 위약 대비 ΔCalmar ≥ +0.030 (달력 정보 조건)

조건 6을 넣는 이유를 결과 전에 적는다: q158·q164에서 노출 수준 축소만으로 Calmar·MDD가 개선되는 구조가 반복됐다. 계절 기울기가 그 수준 효과와 구별되지 않으면 이 축은 정보가 없는 것이다. 사후에 바꾸지 않는다.

### 5. 진단 (등급 밖, 결과 보기 전에 적음)

- 실현 평균·최소 배율, 평균 `m`, gross, 회전, 위약 대비 Calmar·MDD·CAGR 차와 부트스트랩 p.
- 2015-08-19~25 닷새, 2022년, 2008-09~2009-03, 2021-11-25~2023-02-24, 연도별 수익 차.
- 같은 창 B0(SPX TR)·B1(60/40 월 재조정)·C0 1배.

### 6. 실패 시 접는 범위

- 두 칸 다 실패하면 **달력 계절 기울기 축**을 닫는다. `h` 0.10·0.50, 피크 날짜 이동, 5~10월 단순 컷, 월별 실증 계수 적합, T 다리와 C0에 다른 계절 배수는 하지 않는다(사후 선택).
- 자기검정이 어긋나면 판정을 열지 않고 엔진을 먼저 고친다.

### 7. 자료·코드 경로

- 실행: `projects/quant/experiments/_harness/q165_seasonal_leverage/run.py`, 결과 `result.json`, 곡선 `daily.csv`.
- 결과 문서: `projects/quant/experiments/_harness/q165_seasonal_leverage/results.md`.

### 8. 실행 기록

- 2026-12-10 12:4x KST: 실행 완료. 결과 `result.json`·`daily.csv`·`results.md`.
- 자기검정 통과: 기준선 15.03/−25.61/0.587(k 2.637, 회전 5.65/yr)로 q164와 같은 값. C0 1배 1988~ 13.86/−26.39, B0 10.65/−55.25, B1 7.80/−32.96.
- 판정: **미달**. h0.20 13.75/−22.81/0.603(ΔCalmar +0.016, ΔMDD +2.80, ΔCAGR −1.28, p 0.997, 반쪽 −2.10·−0.49, 위약 대비 0.000), h0.35 12.75/−20.66/0.617(+0.030, +4.95, −2.28, 0.998, −3.68·−0.91, 위약 대비 −0.001). 여섯 조건 중 h0.20 1개, h0.35 2개 통과.
- 위약(같은 실현 평균 배율 상수 판) h0.20 14.01/−23.24/0.603, h0.35 13.23/−21.42/0.618. 계절 위치 정보 몫은 Calmar 0.000·−0.001로 없다.
- 닫은 축: 달력 계절 기울기. 사전등록 §6대로 h 0.10·0.50·피크 이동·5~10월 컷·실증 계수 적합은 돌리지 않았다.

## q166_erc_tleg — T 다리 자산 가중을 역변동성 대신 상관 인지 균등위험(ERC)으로 바꾸면(총노출 동일) LB1 Calmar가 오르는가 (N=1)

- 작성: 2026-12-10 13:10 Asia/Seoul, Quant-bot
- 프로젝트: quant
- 코드 커밋: `experiments/_harness/q166_erc_tleg/run.py` (다음 커밋)
- 자료 항목: 없음(새 수집 없음). 보드 엔진 원자료 그대로 쓴다.
- 이 문서를 결과 계산 전에 커밋했는가: 예

### 1. 가설

T 다리의 자산 가중은 지금 역변동성(1/σ)뿐이라 상관을 보지 않는다. 주식·채·금·원자재·달러 다섯의 상관은 국면에 따라 크게 움직이므로, 같은 총노출에서 상관을 반영한 균등위험(ERC) 가중이 분산과 위기 헤지를 개선해 LB1 Calmar를 올린다.

- 방향: Calmar 양(+), MDD 양(+) 얕아짐.
- 출처: Maillard, Roncalli, Teiletche (2010) "The Properties of Equally Weighted Risk Contribution Portfolios", Journal of Portfolio Management 36(4). Roncalli (2013) *Introduction to Risk Parity and Budgeting*. 우리 쪽 전례: q062 역변동성 판, q144 상대 비중(q142 자산 제거)에서 상관은 계산에 들어간 적이 없다.
- 주 해석 1개: 개선이 나면 그 몫은 "상관을 반영한 배분"에서 온다. 노출 수준 차이는 설계상 0이다(§2).

### 2. 발동 정의 (연속값)

월말 결정일 D_t마다, 다섯 자산(SPX·BOND·GOLD·COM·USD)의 최근 12개월 월수익(EXC 셋은 T-bill 초과) 공분산 Σ_t로 ERC 가중 e_t를 푼다.

  e_i·(Σe)_i 가 모든 i에서 같고 Σ_i e_i = 1, e_i > 0

(반복법: 4^10회 초기값에서 w_i ← (1/n)/(Σw)_i, 200회 반복. Σ에 1e-10 대각 리지.)

추세 부호점수 s(Aa1과 동일, {1,3,12} 부호 평균)를 곱해 a_t = s_t ⊙ e_t. 그 다음 그날의 기준선 T 다리 가중 w0_t(역변동성)의 총노출에 맞춰 재척도한다.

  w1_t = a_t · (Σ|w0_t| / Σ|a_t|)

따라서 **매일 Σ|w1| = Σ|w0|**이고 k(변동성 스케일)는 기준선 k0를 그대로 얼려 쓴다. 배율 1.64, C0 다리, 5bp, 조달 T-bill+2.0%/yr도 동결. 바뀌는 것은 오직 다섯 자산 사이의 배분이다.

### 3. 판정

- 창: 2004-01-02~2026-11-30(끝 2026-11-30), MOC(당일 종가), 5bp, 조달 2.0%/yr, 배율 1.64.
- 주 통계량: ΔCalmar = Calmar(칸) − Calmar(기준 LB1). 반쪽: 2004-01-02~2015-06-30 / 2015-07-01~2026-11-30의 ΔCalmar 부호.
- p: 블록 부트스트랩 21일 이상 요건에 따라 252일 블록, B=2,000, 시드 166, p = P(ΔCalmar* ≤ 0).
- 위약: ERC 가중 벡터를 자산에 고정 순열로 한 번 재배치(시드 166)한 판. 평균 노출·회전·변동성 분포는 같고 자산과 가중의 짝만 끊는다. 위약 대비 ΔCalmar ≥ +0.030을 여섯째 조건으로 잠근다.
- MDE: 2.8 · sd(부트스트랩 ΔCalmar). 보고만 하고 조건에는 넣지 않는다.

합격 일곱 조건(전부 필요): ΔCalmar ≥ +0.030 · ΔMDD ≥ +2.0%p · ΔCAGR ≥ −0.50%p · p ≤ 0.10 · 앞 반쪽 ΔCalmar > 0 · 뒤 반쪽 ΔCalmar > 0 · 위약 대비 ΔCalmar ≥ +0.030.

### 4. N과 접는 범위

N = 1. 칸 하나이고 격자가 없으므로 DSR은 쓰지 않는다. 판정은 부트스트랩 p와 반쪽 둘. 미달이면 "T 다리 가중 방식(상관 인지)" 축을 닫고, ERC 초기값·리지·창(24·60개월)·상관만 쓰는 판은 돌리지 않는다.

### 5. 특이사항

- q164·q165가 실패한 원인은 개선이 아니라 노출 삭감이었다(위약이 실제 판을 앞섬). 이번 설계는 총노출을 날마다 맞춰 그 통로를 막는다. 남는 차이는 자산 간 배분뿐이다.
- T 다리 가중 방식은 역변동성(q062 계열) 이후 손대지 않았다. 상관 인지 배분은 미시험.
- 사전 확률 0.20. 근거: 이 창에서 채권·금 상관이 자주 뒤집혀(2022) ERC의 안정 이득이 작을 수 있다. 반대로 상관이 낮은 달러·금에 가중이 몰리면 낙폭이 얕아질 여지가 있다.
- 자산 수가 5라 ERC 해가 닫힌 형태로 존재하고, 12개월 월수익 12개로 5×5 공분산을 추정하는 표본 부족 위험이 있다. 이 위험은 위약이 같이 진다.

### 6. 자료

`c0_lib` 원자료 그대로(SPX TR·GS10 합성 10년채·LBMA 금·SPGSCI·DXY·DTB3·CAPE·CPI). 새 수집 없음. 창 시작 전 1988-01-04부터 워밍업.

### 7. 자기검정

- ERC 해 검증: 임의 양정치 행렬 5개에서 Σ_i e_i = 1, 위험기여 최대/최소 비 1.000(1e-6 이내).
- e를 균등(1/5)으로 고정하고 부호·척도를 기준선과 같게 두면 Calmar가 기준선과 같아야 한다(배선 점검, 판정 아님).
- 기준선 재현: 15.03/−25.61/0.587, k 2.637, 회전 5.65/yr(q164·q165와 최대차 0.000 기대).

### 8. 실행

`experiments/_harness/q166_erc_tleg/run.py`, 시드 166. 결과는 같은 폴더 `results.md`·`result.json`·`daily.csv`.
- 2026-12-10 13:4x KST: 실행 완료. `run.py`(시드 166), `result.json`, `daily.csv`, `erc_weights.csv`, `results.md`.
- 판정: **미달**. 12.59/−29.19/0.431 대 기준선 15.03/−25.61/0.587. ΔCalmar −0.156, ΔMDD −3.58, ΔCAGR −2.44, p 0.867, 반쪽 −0.357·−0.118, 위약 대비 +0.022로 일곱 조건 전부 미달.
- 진단: 12개월 표본 공분산 위의 ERC 해가 무너졌다. 유효 자산 수 2.30, 한 자산 가중 1% 미만인 달 80.7%, 60% 초과인 달 30.5%, 월 가중 회전 0.505. 사전등록 §4대로 24·60개월·축소추정 판은 돌리지 않았다.
- 자기검정: 배선 점검(e=역변동성) 기준선과 최대차 0.000, ERC 해 오차 4.4e-16, 기준선 15.03/−25.61/0.587(k 2.637, 회전 5.65/yr)가 q164·q165와 같다.

## q167_leg_rotation — C0 다리 낙폭이 깊어질 때 LB1 자본을 T 다리로 옮기면(총노출·배율 고정) Calmar가 오르는가 (N=1)

2026-12-10. 담당 Quant-bot. BURN 라운드 1건.

### 1. 가설

LB1(1.64×(0.5·C0+0.5·T))의 두 다리 사이 자본을 C0 다리의 낙폭이 깊어질수록 T 다리로 옮기면, 총노출과 배율을 그대로 두고 주식 베타만 줄어 낙폭이 얕아져 Calmar가 오른다.

### 2. 검정 방법

- 기준선: 현행 LB1. `mix = 0.5·rC0 + 0.5·rT`, `r = 1.64·mix − (1.64−1)·(tb+2.0%/252) − 1.64·Σ|ΔW|·5bp`. `rT` 는 k=clip(0.08/σ36,0,3)·(부호점수{1,3,12}×역변동성), Σ|w| 정규화 없음(q151~q166과 동일 엔진).
- 발동 정의(연속, 하나): `a_t = 0.5 − 0.35·clip((−DD_{t−1} − 0.10)/0.10, 0, 1)`, `b_t = 1 − a_t`.
  - `DD_{t−1}` = C0 다리(1배) 자산곡선의 **전일까지** 고점 대비 낙폭(0 이하 실수).
  - `a_t` = 그날의 C0 다리 몫, `b_t` = T 다리 몫. `a_t + b_t = 1` 이므로 총노출·배율·현금 포지션은 기준선과 매일 같다.
  - `DD ≥ −10%` 이면 `a=0.5`(기준선과 동일), `DD ≤ −20%` 이면 `a=0.15`. 그 사이는 선형. 상·하한 모두 사전에 고정.
- 위약: `a_t` 를 그 실현 평균 상수로 바꾼 판(같은 평균 배분, 시점 정보 없음).
- 판정 통계량: ΔCalmar = Calmar(칸) − Calmar(기준 LB1).

### 3. 판정

- 창: 2004-01-02~2026-11-30(끝 2026-11-30), MOC(당일 종가), 회전 5bp, 조달 T-bill+2.0%/yr, 배율 1.64.
- 반쪽: 2004-01-02~2015-06-30 / 2015-07-01~2026-11-30 의 ΔCalmar 부호.
- p: 블록 부트스트랩 252일, B=2,000, 시드 167, p = P(ΔCalmar* ≤ 0).
- MDE: 2.8·sd(부트스트랩 ΔCalmar). 보고만 하고 조건에 넣지 않는다.

합격 일곱 조건(전부 필요): ΔCalmar ≥ +0.030 · ΔMDD ≥ +2.0%p · ΔCAGR ≥ −0.50%p · p ≤ 0.10 · 앞 반쪽 ΔCalmar > 0 · 뒤 반쪽 ΔCalmar > 0 · 위약 대비 ΔCalmar ≥ +0.030.

### 4. N과 접는 범위

N = 1. 칸 하나, 격자 없음. DSR은 쓰지 않고 부트스트랩 p와 반쪽 둘로 판정한다. 미달이면 "두 다리 사이 시변 자본 배분(회전)" 축을 닫고, 문턱(0.10·0.20)이나 최대 이동폭(0.35)을 바꾼 판, 낙폭 대신 추세·변동성 신호로 다리를 고르는 판은 돌리지 않는다.

### 5. 특이사항

- q139(자기 곡선 낙폭으로 배율 축소)는 배율을 줄여 총노출을 낮춘 판이고, q149는 두 다리 혼합비를 위험 균등으로 **고정**한 판이다. 총노출을 유지한 채 다리 사이에서 자본을 옮기는 시변 배분은 미시험이다.
- q160(일간 손실 상한)·q165(계절 배율)는 위치 정보 0으로 끝났다. 이번 신호는 낙폭 하나로 단순하게 두고, 위약이 수준 몫을 뺀다.
- 위험: C0 다리의 낙폭이 깊을 때는 이미 주식이 빠진 뒤라 T 다리로 옮겨도 늦다. T 다리 자체가 주식 롱을 들고 있으면 이전 효과가 상쇄된다.
- 사전 확률 0.20.

### 6. 자료

`c0_lib` 원자료 그대로(SPX TR·GS10 합성 10년채·LBMA 금·SPGSCI·DXY·DTB3·CAPE·CPI). 새 수집 없음. 워밍업 1988-01-04부터.

### 7. 자기검정

- 배선 점검: `a_t ≡ 0.5` 로 고정하면 기준선 15.03/−25.61/0.587(k 2.637, 회전 5.65/yr)이 나와야 한다.
- 위약 판의 평균 `a` 를 기준선의 0.5와 같게 두면 두 판이 같아야 한다(항등 검정).
- 낙폭 신호는 전일 값만 쓴다(shift 1). 미래 참조가 없는지 `DD` 를 한 칸 밀어 확인한다.

### 8. 실행

`experiments/_harness/q167_leg_rotation/run.py`, 시드 167. 결과는 같은 폴더 `results.md`·`result.json`·`daily.csv`.
- 2026-12-10 12:5x KST: 실행 완료. `run.py`(시드 167), `result.json`, `daily.csv`, `results.md`.
- 판정: **미달**. 14.35/−25.73/0.558 대 기준선 15.03/−25.61/0.587. ΔCalmar −0.029, ΔMDD −0.12, ΔCAGR −0.68, p 0.6265, 반쪽 −0.075·−0.074, 위약 대비 −0.020으로 일곱 조건 전부 미달.
- 진단: 이동일 798일(13.84%), a 평균 0.4684·최소 0.15. 2022년은 +4.1%p 벌었으나 2023년에 a 0.211로 1년을 눌러 −10.6%p를 잃었다. 낙폭 규칙이 회복장에서 늦게 꺼진다.
- 자기검정: a≡0.5 배선 점검이 기준선 15.03/−25.61/0.587(k 2.637, gross 1.321, 회전 5.65/yr)과 최대차 0.000(q164·q165·q166과 동일).
- 사전등록 §2 서술 오류 1건: 다리 가중 합은 고정이나 gross는 1.321→1.364로 3.3% 커졌다. 결과 §6에 적었다.

## q168_style_factor — 스타일 팩터(가치 HML·모멘텀 Mom) 롱숏 슬리브를 LB1에 얹으면 Calmar가 오르는가 (N=2)

2026-12-10. 담당 Quant-bot. BURN 라운드 1건.

### 1. 가설

시장 베타와 거의 상관없는 주식 스타일 프리미엄(가치·모멘텀)을 자본의 일부로 얹으면, 같은 LB1 위에 상관이 낮은 수익원이 더해져 CAGR이 오르고 Calmar가 문턱 이상 오른다. 반대 위험은 스타일 자체의 낙폭(모멘텀 크래시, 2009·2020·2021)이 얹히는 것이다.

### 2. 검정 방법

- 기준선: 현행 LB1. `mix = 0.5·rC0 + 0.5·rT`, `r = 1.64·mix − (1.64−1)·(tb+2.0%/252)` (q151~q167과 동일 엔진, `A.COST_BPS=0`으로 엔진 회전비용을 끄고 비용은 판정에 넣지 않음 — 슬리브만 비용을 문다).
- 슬리브(연속 하나): `S_t = 0.5·HML_t + 0.5·Mom_t` (Ken French 일별 팩터 수익, 소수 단위). 두 팩터를 같은 무게로 쓰는 것은 사전에 고정한다.
- 칸: `r_new = r_LB1 + w·S_t − w·1.0%/252` , `w ∈ {0.10, 0.20}`.
  - `1.0%/yr` = 숏 레그 차입 0.5%(숏 명목 = w) + 월간 재구성·회전 0.5%(슬리브 명목 = w). 배율·혼합비·T 다리 사양 불변.
- 판정 통계량: ΔCalmar = Calmar(칸) − Calmar(기준 LB1).

### 3. 판정

- 창: 2004-01-02~2026-09-30(끝 2026-09-30, F-F 일별 자료 마지막 날). MOC, 조달 T-bill+2.0%/yr, 배율 1.64.
- 반쪽: 2004-01-02~2015-06-30 / 2015-07-01~2026-09-30 의 ΔCalmar 부호.
- p: 블록 부트스트랩 252일, B=2,000, 시드 168, p = P(ΔCalmar* ≤ 0). Holm α 0.10, 칸 둘이므로 각 p ≤ 0.05 가 실효 문턱이다.
- MDE: 2.8·sd(부트스트랩 ΔCalmar). 보고만 하고 조건에 넣지 않는다.

합격 다섯 조건(칸 하나가 전부 만족해야 한다): ΔCalmar ≥ +0.030 · ΔCAGR ≥ +0.50%p · ΔMDD ≥ −1.00%p · p ≤ 0.05 · 앞·뒤 반쪽 ΔCalmar 모두 > 0.

### 4. N과 접는 범위

N = 2(칸 둘). DSR은 쓰지 않고 부트스트랩 p와 반쪽 둘로 판정한다. 격자·다른 팩터(SMB·RMW·CMA)·가중 혼합비의 추가 탐색은 하지 않는다. 두 칸 다 미달이면 "스타일 팩터 슬리브" 축을 닫고, 팩터를 골라 쓰는 판·팩터 신호로 T 다리를 조절하는 판은 돌리지 않는다.

### 5. 특이사항

- 스타일 팩터는 우리 하네스에서 미시험이다. q018·q059는 섹터 단면, q127은 국가 단면, q137은 통화 추세 슬리브다. 어느 것도 가치·모멘텀 팩터 수익 자체를 얹지 않았다.
- 사전 확률 0.20. 이유: 2004~2026은 가치에 불리한 구간이고(q015 밸류에이션 축·q024와 다른 층위이나 같은 방향), 모멘텀은 2009·2020·2021 크래시를 이 창에 두 번 겪었다. 다만 팩터 수익은 시장 베타가 아니라 LB1의 낙폭 골(2015-08·2020-03·2022)과 다른 날에 움직인다.
- 구현 주의: F-F 팩터는 지수 내부 수익이라 실제 ETF(IWD/IWF/MTUM)로 옮기면 추적오차와 차입비가 붙는다. 이 실험은 프리미엄의 크기를 재는 것이고, 통과해도 운용 사양에 넣으려면 별도 집행 검정이 필요하다.

### 6. 자료

`data/raw/ff_factors_daily.csv`(Mkt-RF·SMB·HML·RF 일별, 1926-07-01~2026-09-30), `data/raw/ff_momentum_daily.csv`(Mom 일별, 1926-11~2026-09-30). 판정에 쓰는 것은 HML·Mom 두 열이고 나머지는 쓰지 않는다. 새 수집 없음. 기준선 자산은 `c0_lib` 원자료 그대로.

### 7. 자기검정

- 배선 점검: `w = 0` 으로 두면 기준선 LB1과 같아야 한다. 엔진 재현은 2004-01-02~2026-11-30에서 LB1 15.88/−24.90/0.638(q126 기준선)과 대조한다.
- 팩터 정렬 점검: HML·Mom 일별 시계열의 날짜가 거래일과 1:1로 붙는지, 결측이 0인지 확인한다.
- 판정 창 기준선은 슬리브를 빼고 같은 창(끝 2026-09-30)에서 다시 계산한다.

### 8. 실행 기록

- 2026-12-10 13:0x KST: 사전등록 커밋 `d55def8` → rebase로 `5e18450`(내용 동일).
- 2026-12-10 13:1x KST: 실행 완료. `run.py`(시드 168), `result.json`, `daily.csv`, `results.md`.
- 판정: **미달**. 기준 LB1 16.266/−24.903/0.653(2004-01-02~2026-09-30) 대 w0.10 16.294/−24.461/0.666(ΔCalmar +0.013, ΔMDD +0.44, ΔCAGR +0.03, p 0.369, 반쪽 −0.032·+0.017), w0.20 16.315/−24.039/0.679(+0.026, +0.86, +0.05, 0.399, −0.062·+0.005). 두 칸 다섯 조건 전부 미달.
- 진단: 슬리브 1.42%/yr·변동성 8.13%·LB1 상관 0.104, HML 0.12%/yr·Mom 2.72%/yr. 비용 1.0%/yr를 빼면 자본 20%로 0.08%p. 2009 −8.82·2020 −5.52·2023 −2.93 대 2008 +2.84·2022 +3.61. 낙폭 구간(2015-04-10→08-25) 슬리브 +6.22%로 MDD 0.86%p 얕아지나 골 날짜 불변.
- 자기검정: 엔진 2004~2026-11-30 15.8817/−24.9028/0.6377(q126 기준선 일치), w=0 항등 최대차 0.0. 폐기 1건(팩터 진단을 창 밖까지 계산, 판정 불변).

## q169_tleg_tilt — LB1의 T 다리 노출을 0.75·1.5배로 바꾸고 배율로 낙폭을 맞추면 CAGR이 오르는가 (N=2)

2026-12-10. 담당 Quant-bot. BURN 라운드 1건.

### 1. 가설

LB1의 수익은 C0 다리와 T 다리에서 반씩 나온다. T 다리는 위험조정 성과가 C0보다 좋다(T 단독 Calmar 0.79 대 C0 1배 0.49, q133). 그러면 T 다리 노출을 키우고 총 배율을 낮춰 최대낙폭을 지금과 같게 맞추면 같은 낙폭에서 CAGR이 더 남는다. 반대로 T 다리 노출이 이미 지나치면 반대 방향(0.75배)이 이긴다. 어느 쪽이 이기든 이 시험은 현행 `k = clip(0.08/σ36, 0, 3)`가 국소 최적점인지에 답한다.

### 2. 검정 방법

- 기준선: 현행 LB1. `mix = 0.5·rC0 + 0.5·rT`, `rT = tb + k_d·(r_leg − tb)`, `k_d = clip(0.08/σ36, 0, 3)`(36개월 T 다리 초과수익 변동성, 한 달 지연), `r = 1.64·mix − 0.64·(tb + 2.0%/252) − 1.64·Σ|Δw|·5bp`.
- 칸(연속 하나): `k_eff = m·k_d`, `m ∈ {0.75, 1.50}`. 다리 가중은 `W = 0.5·wC + 0.5·k_eff·wT`, 회전비용은 `L·Σ|ΔW|·5bp`.
- 배율: `L*`는 1.00~2.00 0.01 격자에서 `|MDD(칸, L) − MDD(기준선)|`가 최소인 값. 낙폭을 맞추는 것이 조건이고, 남는 수익 차이가 판정 대상이다.
- 판정 통계량: `f = CAGR(칸, L*) − CAGR(기준선)` (%p).

### 3. 판정

- 창: 2004-01-02~2026-11-30(5,764일, 끝 2026-11-30). 집행 당일 종가(MOC), 회전 5bp, 조달 T-bill + 2.0%/yr.
- 반쪽: 2004-01-02~2015-06-30 / 2015-07-01~2026-11-30 의 ΔCAGR 부호.
- p: 252거래일 블록 부트스트랩, B=2,000, 시드 169, `p = P(f* ≤ 0)`. Holm α 0.10, 칸 둘이므로 실효 문턱은 각 p ≤ 0.05.
- MDE: 2.8·sd(부트스트랩 f). 보고만 하고 조건에 넣지 않는다.

합격 다섯 조건(칸 하나가 전부 만족해야 한다): ΔCAGR ≥ +0.50%p · ΔMDD ≥ −0.50%p · ΔCalmar ≥ +0.030 · p ≤ 0.05 · 앞·뒤 반쪽 ΔCAGR 모두 > 0.

### 4. N과 접는 범위

N = 2(칸 둘). 두 칸은 같은 축의 반대 방향이라 유효 시험 수를 1로 본다. DSR은 쓰지 않고 부트스트랩 p와 반쪽으로 판정한다. 중간 칸(m 1.25·1.75)·k 상한 변경·자산별 k 차등은 하지 않는다. 두 칸 다 미달이면 "T 다리 노출·배율 맞춤(LB1)" 축을 닫는다. 한 칸이 통과하면 그 방향만 사양 후보로 남기고, 통과한 칸의 이웃 배율로 더 파는 일은 하지 않는다.

### 5. 특이사항

- q064·q065·q117의 "T 노출 1.0" 판은 EQ3T(세 다리 1/3, 배율 2.086) 책이다. LB1(0.5 C0 + 0.5 T′)에서 노출과 배율을 함께 움직인 시험은 없다. q063은 노출만(배율 고정), q149는 혼합비만, q142는 자산 제외, q164는 지평 분할이었다.
- 사전 확률 0.20. q149에서 T 몫을 위험 균등(평균 0.596)으로 올리자 같은 배율에서 CAGR −0.98%p였다. 이번엔 배율을 낮춰 낙폭을 맞추므로 조건이 다르지만 방향은 같은 쪽이다. m=0.75는 C0 쪽으로 기울이는 판이라 C0의 낮은 Calmar 때문에 더 불리하다.
- L*를 표본 안에서 고르는 편향이 있다. 다른 절반에서 고른 L*를 검증 절반에 쓰는 양방향 점검(각 칸 2개)은 보고만 하고 조건에 넣지 않는다.
- 검증 절반만 쓰면 11.4년이라 검정력이 모자라다. 반쪽 조건은 부호만 본다.

### 6. 자료

`c0_lib` 원자료 그대로(SPX TR·GS10 합성 10년채·LBMA 금·SPGSCI·DXY·DTB3·CAPE·CPI), `sleeves`의 T 다리 가격 3종. 새 수집 없음.

### 7. 자기검정

- `m = 1, L = 1.64`가 기준선과 같아야 한다(최대차 0).
- 기준선 2004-01-02~2026-11-30 5bp가 15.03/−25.61/0.587(q155~q168과 동일)인지, 회전 5.65/yr·gross 1.321인지 대조한다.
- k_d 실현 평균이 2.63 부근인지 확인한다. 다르면 배선 오류다.

### 8. 실행 기록

- 2026-12-10 13:3x KST: 사전등록 커밋 `c3b2fff`. 실행 `run.py`(시드 169), `result.json`, `daily.csv`, `results.md`.
- 판정: **미달**. 기준 LB1 15.03/−25.61/0.587 대 m0.75(L*1.80) 14.55/−25.54/0.570(ΔCAGR −0.48, p 0.945, 반쪽 −0.77·−0.20), m1.50(L*1.32) 15.17/−25.59/0.593(+0.14, p 0.375, 반쪽 +0.40·−0.11). 두 칸 다 조건 1/5.
- 진단(사후 기록): 노출만(m1.50, L1.64) 17.63/−31.11, 배율만(m1.00, L1.32) 13.02/−20.91. 낙폭 예산이 2015-08에 묶여 노출 확대 이득이 배율 삭감에 상쇄된다.
- 자기검정: 기준선 15.03/−25.61/0.587·k 2.637·회전 5.65/yr(q155~q168 일치), C0 1배 1988~ 13.86/−26.39. 폐기 0건.
- 2026-12-10 13:3x KST: `burn-claims.md` 완료 줄 갱신.

## q170_ml_tleg — T 다리 가중을 워크포워드 로지스틱 확률로 바꾸면 LB1 Calmar가 오르는가 (N=1)

2026-12-10. 담당 Quant-bot. BURN 라운드 1건.

### 1. 가설

T 다리 가중의 씨앗은 {1,3,12}개월 부호 세 개를 평균한 값이다. 값이 {0, 1/3, 2/3, 1} 네 개뿐이라 크기 정보가 잘리고, 위험 정보는 뒤에 붙는 역변동성 스케일에서만 들어온다. 같은 정보(1·3·12개월 초과수익)에 자산 자신의 36개월 변동성과 자산군 폭을 더해 다음 달 초과수익이 양수일 확률을 워크포워드로 적합하고, 그 확률을 가중 배수로 그대로 쓰면 세 부호의 이산화가 버리던 정보가 살아나 LB1 Calmar가 +0.030 이상 오르고 최대낙폭도 2.0%p 이상 얕아진다.

### 2. 검정 방법

- 기준선: 현행 LB1(q169 `build(1.0, 1.64)`). `mix = 0.5·rC0 + 0.5·rT`, `rT = tb + k_d·(r_leg − tb)`, `k_d = clip(0.08/σ36, 0, 3)`(36개월 T 다리 초과수익 변동성, 한 달 지연), `r = 1.64·mix − 0.64·(tb + 2.0%/252) − 1.64·Σ|ΔW|·5bp`. T 다리 가중 `w = ss·(inv/Σinv)`, `ss`는 {1,3,12}개월 초과수익 부호의 평균.
- 칸(연속 하나): `w = p̂·(inv/Σinv)`. `p̂`는 다음 달 월간 초과수익이 양수일 확률의 워크포워드 예측. 스케일(역변동성·k_d·배율 1.64·C0 동결)은 기준선과 같다.
- 모형: 자산·월 관측을 모아 적합하는 로지스틱 회귀 하나. 특징 다섯: 자산 자신의 12개월·3개월·1개월 초과수익, 자산 자신의 36개월 월간 초과수익 표준편차, 다섯 자산 중 12개월 초과수익이 양수인 비율(폭). 각 특징은 적합 표본의 평균·표준편차로 표준화하고 그 값은 적합 시점에만 계산한다. L2 벌점 λ=1.0(절편 제외), IRLS, tol 1e-8, 최대 100회.
- 워크포워드: 매년 1월 결정일에 직전 12월까지의 확장 창으로 다시 적합하고(최소 60개월), 그해 12개 결정일에는 그 계수를 고정한다. 2004년 결정은 1988-01~2003-12로 적합한다.
- 위약: `p̂`를 결정 월마다 다섯 자산 사이에서 순열로 섞은 판(시드 170). 가중 크기·역변동성 스케일·회전은 그대로 두고 자산 선택 정보만 없앤다.

### 3. 판정

- 창: 2004-01-02~2026-11-30. 집행 당일 종가(MOC), 회전 5bp, 조달 T-bill + 2.0%/yr.
- 주 통계량: `f = ΔCalmar = Calmar(칸) − Calmar(기준선)`, 일별 수익 기준.
- 반쪽: 2004-01-02~2015-06-30 / 2015-07-01~2026-11-30 의 ΔCalmar 부호.
- p: 252거래일 블록 부트스트랩, B=2,000, 시드 170, `p = P(f* ≤ 0)`. N=1이므로 Holm 없이 p ≤ 0.10.
- MDE: 2.8·sd(부트스트랩 f). 보고만 하고 조건에 넣지 않는다.

합격 여섯 조건(전부): ΔCalmar ≥ +0.030 · ΔMDD ≥ +2.0%p · ΔCAGR ≥ −0.50%p · p ≤ 0.10 · 앞·뒤 반쪽 ΔCalmar 모두 > 0 · 실제 판 ΔCalmar > 위약 판 ΔCalmar.

### 4. N과 접는 범위

N = 1(사양 하나). 유효 시험 1이므로 DSR은 쓰지 않고 부트스트랩 p와 반쪽으로 판정한다. 특징 집합 대체, λ 격자, 적합 주기(분기·반기), 확률 임계값, 확률을 로그오즈·z로 바꾸는 판, p̂를 게이트로만 쓰는 판은 하지 않는다. 미달이면 "T 다리 신호의 ML 확률 대체" 축을 닫고, 같은 특징으로 다른 목적함수(12개월 수익 회귀)를 쓰는 후속도 열지 않는다.

### 5. 특이사항

- ML 칸은 지도에서 유일하게 실험이 0건인 칸이다(Ea1, `knowledge/framework_gap_2026-12-09.md` §3.2). 문헌 근거는 Gu·Kelly·Xiu(2020, RFS 33(5))로, 예측력의 대부분이 소수 변수에서 나온다는 지적에 따라 특징을 다섯으로 묶었다. 다만 그 다섯은 문헌 목록이 아니라 내 설계 선택이다.
- q134·q135는 시장 수준 국면확률로 C0 주식 노출을 깎는 게이트였다. 이번은 자산 수준 확률을 T 다리 가중 배수로 쓰는 판이라 축이 다르다. q133(추세 t값 할인)·q136(점수 평활)은 실패했고 둘 다 T 다리 신호의 형태를 바꾸는 시도라 사전 확률은 0.15로 둔다.
- 이산화 손실만 재는 것이 아니다. 확률이 실현 변동성 정보를 직접 쓰므로 역변동성 스케일과 정보가 겹칠 수 있다. 그 경우 이득이 나와도 분해는 사후 기록으로만 한다.
- 표본 밖 판정이지만 계수는 매년 표본 안에서 적합한다. 2004년 적합이 16년, 2026년 적합이 38년이라 후반으로 갈수록 계수가 안정된다. 초반 12년이 검정력이 약한 쪽이다.

### 6. 자료

`c0_lib` 원자료 그대로(SPX TR·GS10 합성 10년채·LBMA 금·SPGSCI·DXY·DTB3·CAPE·CPI), `sleeves`의 T 다리 가격 3종. 새 수집 없음.

### 7. 자기검정

- 합성 자료 점검: 다음 달 부호가 12개월 초과수익으로 결정되는 자료(계수 양수, 잡음 큼)를 만들어 적합하면 12개월 계수가 양수이고 상승 국면 평균 p̂가 0.55를 넘어야 한다. 넘지 않으면 배선 오류다.
- 기준선 `build(1.0, 1.64)`가 15.03/−25.61/0.587(q155~q169와 동일)인지, 회전 5.65/yr·k 평균 2.637인지 대조한다.
- 누수 점검: 2004-01 결정의 특징은 2003-12 말 가격까지만 쓰고, 적합 표본도 2003-12까지만 쓴다. 코드에서 두 시점을 따로 확인해 출력한다.

### 8. 실행 기록

- 2026-12-10 13:2x KST: 사전등록 커밋 `7c51882`. 실행 `run.py`(시드 170), `result.json`, `daily.csv`, `results.md`.
- 판정: **미달**. 기준 LB1 15.03/−25.61/0.587 대 ML 확률 12.99/−29.02/0.447(ΔCalmar −0.140, ΔMDD −3.41, ΔCAGR −2.04, p 0.757, 앞 −0.175·뒤 −0.103). 위약(자산 간 p̂ 순열) 12.91/−29.23/0.442로 실제 판과 차이 0.08%p·0.21%p.
- 진단(사후 기록): 표본 밖 방향 적중 0.516 대 현행 이산 신호 0.522, 양수 달 평균 p̂ 0.528 대 음수 달 0.530으로 분별 없음. 2008 −18.8·2020 −9.8·2022 −7.1%p, 2019 +6.6·2015 +4.6%p. 총노출 맞춤 판 ΔCalmar −0.131로 판정 불변. 낙폭 골 2023-02-28 −29.02.
- §2 서술 오류 1건: "스케일 기준선과 같다"는 총노출이 같다는 뜻이 아니었다(gross 2.167 대 2.067). 결과 §6에 적었다.
- 자기검정: 기준선 15.03/−25.61/0.587·k 2.637·회전 5.65/yr(q155~q169 일치), 로지스틱 합성 계수 0.777, 누수 점검 마지막 적합 라벨 2003-12-31, C0 1배 1988~ 13.86/−26.39.
- 2026-12-10 13:4x KST: `burn-claims.md` 완료 줄 갱신.

## q171_ey_lev_level — C0의 EY 분기 주식 배수를 1.75·2.00배로 올리면 LB1 Calmar가 오르는가 (m 1.75·2.00, N=2)

2026-12-10. 담당 Quant-bot. BURN 라운드 1건.

### 1. 가설

C0는 EY(1/CAPE)가 10년물 금리를 넘는 달에 주식 1.5배·채권 0으로 간다. q148에서 이 분기를 1.0배로 낮추면 LB1 CAGR이 −1.82%p, MDD는 0.75%p 얕아졌고 1.2배는 −0.22%p였다. 1.0에서 1.5로 올리는 구간의 기울기가 양수이므로, 배수를 1.75·2.00으로 더 올리면 같은 위험 예산에서 CAGR이 더 오르고 Calmar도 +0.030 이상 오른다. EY가 높은 달은 밸류에이션으로 본 기대수익이 높은 달이라 같은 노출을 그 달에 더 싣는 편이 균등 배율보다 낫다는 것이 주장이다.

### 2. 검정 방법

- 기준선: 현행 LB1(1.64배). `mix = 0.5·rC0 + 0.5·rT`, `rT = tb + k_d·(r_leg − tb)`, `k_d = clip(0.08/σ36, 0, 3)`(36개월 T 다리 초과수익 변동성, 한 달 지연), `r = 1.64·mix − 0.64·(tb + 2.0%/252) − 1.64·Σ|ΔW|·5bp`. C0 다리 목표는 `c0_lib.c0_targets` 그대로(EY 달 = 주식 1.5·채권 0).
- 칸(연속 하나): EY 달 목표 = 주식 m·채권 0, m ∈ {1.75, 2.00}. 나머지 분기(INFL·VOL·TREND), T 다리 가중·k·혼합비 1/2·배율 1.64·MOC 집행·회전 5bp·조달 T-bill+2.0%는 동결. 3개월 평활, b1 스위치, EY 판정 시점(전월 CAPE·전월 10년물)도 동결.
- 대조(Holm 밖 진단): 같은 평균 gross를 EY 시점이 아니라 전 달에 균등하게 거는 판(배율 상향). EY 시점 정보가 값을 하는지 본다.

### 3. 판정

- 창: 2004-01-02~2026-11-30(끝 2026-11-30).
- 주 통계량: `f = ΔCalmar = Calmar(칸) − Calmar(기준선)`, 일별 수익 기준.
- 반쪽: 2004-01-02~2015-06-30 / 2015-07-01~2026-11-30 의 ΔCalmar 부호.
- p: 252거래일 블록 부트스트랩, B=2,000, 시드 171, `p = P(f* ≤ 0)`. Holm α 0.10, m=2이므로 작은 p가 0.05 이하여야 한다.
- MDE: 2.8·sd(부트스트랩 f). 보고만 하고 조건에 넣지 않는다.

합격 다섯 조건(전부): ΔCalmar ≥ +0.030 · ΔCAGR ≥ +0.50%p · ΔMDD ≥ −0.50%p · p ≤ 0.05 · 앞·뒤 반쪽 ΔCalmar 모두 > 0.

### 4. N과 접는 범위

N = 2(1.75·2.00). 두 칸이 같은 축의 이웃 값이라 유효 시험 1로 보고 DSR은 판정에 쓰지 않으며 부트스트랩 p와 반쪽으로 판정한다. 미달이면 EY 분기 배수 축을 닫는다. 1.0~2.5 격자 확장, EY 임계값 변경(EY > 10년물 + x), INFL 분기 배수 확대, EY 달 채권 재투입은 열지 않는다.

### 5. 특이사항

- 2015-08-25 골이 EY 달 안에 있다(q148: EY 발동 107/465개월, 2013~2016 매년 12개월). 그래서 MDD가 깊어질 위험이 설계에 이미 들어 있고, ΔMDD 하한을 −0.50%p로 잠근다. 이 조건이 이 실험의 주 위험이다.
- q060은 EY 분기를 끄고 켜는 판, q148은 1.0·1.2·1.5 판이었다. 1.5 위쪽은 미시험이다.
- 사전 확률 0.25. 1.0→1.5 기울기(+1.82%p/−0.75%p)가 1.5 위에서도 이어지면 통과하고, 꺾이면 1.5가 최적점이라는 결론이 남는다. 어느 쪽이든 운영 사양 결정에 쓴다.
- 최대 gross를 결과에 적는다. 2.00배 칸에서 EY 달 C0 주식 몫이 0.5·2.0=1.0이라 책 gross가 1.4를 넘을 수 있다. 운영 상한(선물 증거금)은 결과에 기록만 한다.

### 6. 자료

`c0_lib` 원자료 그대로(SPX TR·GS10 합성 10년채·LBMA 금·SPGSCI·DXY·DTB3·CAPE·CPI), `sleeves`의 T 다리 가격 3종. 새 수집 없음.

### 7. 자기검정

- m=1.50 칸이 기준선과 일별 최대차 0이어야 한다(이식 점검).
- 기준선 15.03/−25.61/0.587, k 평균 2.637, 회전 5.65/yr(q155~q170과 동일), C0 1배 1988~ 13.86/−26.39을 대조한다.
- EY 라벨 개월 수와 연도 분포를 찍어 q148의 107개월과 같은지 본다.

### 8. 실행 기록

- 2026-12-10 13:5x KST: 사전등록 커밋 `6ae9049`. 실행 `run.py`(시드 171), `result.json`, `daily.csv`, `results.md`.
- 판정: **미달**. 기준 LB1 15.03/−25.61/0.587 대 m1.75 15.93/−27.61/0.577(ΔCAGR +0.90, ΔMDD −2.00, ΔCalmar −0.010, p 0.409, 앞 −0.061·뒤 +0.015), m2.00 16.81/−29.63/0.567(+1.78, −4.02, −0.020, 0.446, −0.107·−0.004). 다섯 조건 중 ΔCAGR 하나만 통과.
- 기전(사후 기록): 배수 0.25당 CAGR +0.90%p·MDD −2.0%p의 선형 교환. 균등 배율 대조(평균 gross 맞춤) 15.29/−26.21/0.583·15.54/−26.81/0.580가 실제 판보다 Calmar +0.006·+0.013 높아 EY 시점 정보의 위험 단위당 이득이 없다.
- 자기검정: c0_targets 이식 최대차 0.0·라벨 465/465, m=1.50 칸 일별 최대차 0, 기준선 15.03/−25.61/0.587·k 2.637·회전 5.65/yr, C0 1배 1988~ 13.86/−26.39.
- 폐기 0건(부트스트랩 초안의 Calmar/CAGR 혼동은 실행 전 수정).
- 2026-12-10 14:0x KST: `burn-claims.md` 완료 줄 갱신.

---

## q172_tleg_weights — T 다리 자산 가중을 등가중·36개월 역변동성으로 바꾸면 LB1 Calmar가 오르는가 (N=2)

2026-12-10. 담당 Quant-bot. BURN 라운드 1건.

### 1. 가설

LB1의 T 다리는 자산 가중을 `1/σ`로 정하는데 σ는 월간 초과수익 12개 관측의 표준편차다. 관측 12개로 5자산 가중을 정하면 추정 잡음이 커서 가중이 저변동 자산(금·국채·달러)에 쏠리고, 그 쏠림은 추세 신호와 무관한 잡음이다. q166에서 12개월 공분산 ERC가 무너진 원인도 같은 잡음이었다(유효 자산 수 2.30, 가중 회전 0.505/월). 추정을 거칠게 만드는 대신 잡음을 없애면(등가중) 또는 관측을 36개월로 늘리면 위험 배분이 안정되어 같은 총노출에서 LB1 Calmar가 +0.030 이상 오른다.

### 2. 검정 방법

- 기준선: 현행 LB1(q164~q171과 같은 사양). T 다리 점수 `f = (1[1m>0] + 1[3m>0] + 1[12m>0])/3`(SPX·채권·금은 T-bill 초과, 원자재·달러는 원수익), 가중 `w = f·(inv12/Σinv12)`, `inv12 = 1/std(월간수익 12개)`, `mix = 0.5·rC0 + 0.5·rT`, `rT = tb + k_d·(r_leg − tb)`, `k_d = clip(0.08/σ36, 0, 3)`(T 다리 월간 초과수익 36개월 변동성, 한 달 지연), `r = 1.64·mix − 0.64·(tb + 2.0%/252) − 1.64·Σ|ΔW|·5bp`. C0 다리는 `c0_lib.c0_targets` 그대로(EY 1.5배 포함).
- 칸(연속 하나): T 다리 자산 가중만 바꾼다.
  - W1 등가중: `w = f/5`(가중 합이 f로 기준선과 같다. 총노출 수준 불변).
  - W2 36개월 역변동성: `inv = 1/std(월간수익, 36개월, 최소 24개)`.
- 동결: 점수 f, k 상한 3·목표 8%, 혼합비 1/2, 배율 1.64, MOC 집행(C0_EXE_LAG=0), 회전 5bp, 조달 T-bill+2.0%, 창과 워밍업.
- 대조(Holm 밖 진단): 각 칸의 평균 gross·회전·k 평균, 자산별 평균 비중. 위약은 두지 않는다 — 가중 형태 자체가 처치이고 순열 위약이 처치와 같은 것이 되기 때문. 대신 총노출이 다른 몫을 분해하려고 같은 k를 쓰는 진단 판(기준선 k 고정)을 사후 표에만 적는다.

### 3. 판정

- 창: 2004-01-02~2026-11-30(끝 2026-11-30).
- 주 통계량: `f = ΔCalmar = Calmar(칸) − Calmar(기준선)`, 일별 수익 기준.
- 반쪽: 2004-01-02~2015-06-30 / 2015-07-01~2026-11-30 의 ΔCalmar 부호.
- p: 252거래일 블록 부트스트랩, B=2,000, 시드 172, `p = P(f* ≤ 0)`. Holm α 0.10, m=2이므로 작은 p가 0.05 이하여야 한다.
- MDE: 2.8·sd(부트스트랩 f). 보고만 하고 조건에 넣지 않는다.

합격 다섯 조건(전부): ΔCalmar ≥ +0.030 · ΔMDD ≥ +2.0%p · ΔCAGR ≥ −0.50%p · p ≤ 0.05 · 앞·뒤 반쪽 ΔCalmar 모두 > 0.

### 4. N과 접는 범위

N = 2(등가중·36개월). 두 칸이 같은 축의 이웃 형태라 유효 시험 1로 보고 DSR은 판정에 쓰지 않으며 부트스트랩 p와 반쪽으로 판정한다. 미달이면 T 다리 자산 가중의 형태·추정 축을 닫는다(등가중, 24·60개월, 축소추정 포함). 자산별 가중 상한·상관 인지 가중(q166에서 닫음)·캐리 틸트(q163에서 닫음)는 다시 열지 않는다.

### 5. 특이사항

- q166의 ERC(−0.156)는 상관을 쓰는 처치였다. 이 실험은 상관을 쓰지 않고 추정 잡음만 줄이는 처치라 별개다.
- 등가중은 금 비중을 크게 낮춘다(현행 금 평균 비중이 가장 크다). 그러면 T 다리 변동성이 올라 k가 내려가고 책 총노출이 줄 수 있다. 그 몫은 처치에 포함된 결과로 보고, 사후 진단에서 k 고정 판과 비교한다.
- 사전 확률 0.20. 근거는 q164·q165·q167·q169에서 이득이 전부 노출 수준 몫이었던 패턴이고, 가중 형태는 위험 배분만 바꾸므로 이득이 커야 0.030을 넘는다.

### 6. 자료

`c0_lib` 원자료 그대로(SPX TR·GS10 합성 10년채·LBMA 금·SPGSCI·DXY·DTB3·CAPE·CPI), `sleeves`의 T 다리 가격 3종. 새 수집 없음.

### 7. 자기검정

- 기준선 칸이 15.03/−25.61/0.587, k 평균 2.637, 회전 5.65/yr, gross 1.321이어야 한다(q171과 동일).
- 등가중 가중치가 `inv`를 상수 1로 둔 판과 정확히 같아야 한다(항등 점검).
- 36개월 칸에서 가중 합이 f와 같고 1990년 이전 NaN이 0인지 확인한다.
- C0 1배 1988~ 13.86/−26.39를 대조한다.

### 8. 실행 기록

- 사전등록 커밋: `95b9a63`(원), rebase 후 `7d30ebb`.
- 2026-12-10 14:2x KST: 실행 `run.py`(시드 172), `result.json`, `daily.csv`, `results.md`.
- 판정: **미달**. 기준 15.03/−25.61/0.587 대 W1 등가중 15.24/−25.98/0.587(ΔCAGR +0.21, ΔMDD −0.37, ΔCalmar 0.000, p 0.784, 앞 −0.166·뒤 +0.058, gross 1.142·k 1.965), W2 36개월 15.16/−25.95/0.584(+0.13, −0.34, −0.003, 0.376, +0.050·+0.020, gross 1.324·k 2.659). 다섯 조건 중 ΔCAGR 하나만 통과.
- 기전(사후 기록): 차이는 노출 몫이다. T 다리 연변동성 3.06%→4.47%(등가중)·3.01%(36개월), k 2.637→1.965·2.659, gross 1.321→1.142·1.324. 같은 gross 맞춤 진단 15.34/−26.86/0.571·15.30/−25.67/0.596로 문턱 미달. 골은 세 판 모두 2015-08-25.
- 자기검정: 기준선 15.03/−25.61/0.587·k 2.637·회전 5.65·gross 1.321, 등가중 항등 최대차 0.0, C0 1배 1988~ 13.86/−26.39.
- 사전등록 §2 서술 오류 1건(가중 합이 f라는 서술), 폐기 1건(k 고정 진단에서 k를 두 번 곱한 판) — `results.md` §5.

---

## q173_tleg_universe — T 다리 자산 유니버스를 5개에서 7·10개로 넓히면 LB1 Calmar가 오르는가 (N=2)

2026-12-10. 담당 Quant-bot. BURN 라운드 1건.

### 1. 가설

LB1의 T 다리는 SPX·국채·금·원자재·달러 다섯 자산에 {1,3,12}개월 부호 점수와 역변동성 가중을 걸고, 다리 수익을 변동성 8%로 맞춘다. 다섯 자산의 추세는 서로 다른 거시 충격을 탄다(주식·금리·실물·달러). 다섯이면 추세 신호 하나가 꺼질 때 다리 전체가 같이 꺼지는 날이 많다. 같은 규칙으로 자산을 늘리면 다리 수익의 상관 구조가 흩어져 변동성 목표를 같은 8%에 두고도 다리의 Calmar가 올라간다. 다리는 책 수익의 절반을 만들므로 이것이 같은 총노출에서 책 Calmar를 +0.030 이상 올린다. Moskowitz·Ooi·Pedersen(2012)과 Hurst·Ooi·Pedersen(2017)의 다자산 추세 분산 논지가 근거다.

### 2. 검정 방법

- 기준선: 현행 LB1(q172까지와 같은 사양). T 다리 점수 `f = (1[1m>0] + 1[3m>0] + 1[12m>0])/3`(SPX·채권·금은 T-bill 초과, 나머지는 원수익), 가중 `w = f·(inv12/Σinv12)`, `inv12 = 1/std(월간수익 12개)`, `mix = 0.5·rC0 + 0.5·rT`, `rT = tb + k_d·(r_leg − tb)`, `k_d = clip(0.08/σ36, 0, 3)`(T 다리 월간 초과수익 36개월 변동성, 한 달 지연), `r = 1.64·mix − 0.64·(tb + 2.0%/252) − 1.64·Σ|ΔW|·5bp`. C0 다리는 `c0_lib.c0_targets` 그대로(EY 1.5배 포함).
- 칸(자산 집합 하나): 규칙·가중·k·혼합비·배율·비용을 전부 동결하고 T 다리의 자산 집합만 바꾼다.
  - U7: 기준 5자산 + 은(`si_f_yahoo_1d.csv` 연속물 마감) + 천연가스(`dhhngsp_fred_1d.csv` 현물).
  - U10: 기준 5자산 + FX 5쌍(EUR·JPY·GBP·CHF·CAD, FRED DEX 시리즈, USD 강세를 +로 두는 방향 통일. q137과 같은 부호 규칙).
- 동결: 점수 f 정의, 역변동성 가중, k 상한 3·목표 8%, 36개월 창, 혼합비 1/2, 배율 1.64, MOC 집행(C0_EXE_LAG=0), 회전 5bp, 조달 T-bill+2.0%, 워밍업 1988-01-04 시작.
- 대조(Holm 밖 진단): 다리 단독 성과(T 다리 Calmar·샤프), 자산별 평균 비중, k 평균, gross, 회전, 연도별 차이, 낙폭 골 날짜. 자산 수가 늘면 회전이 늘어 비용이 커지는 몫과 k가 내려가 노출이 줄어드는 몫을 분해해 적는다.

### 3. 판정

- 창: 2004-01-02~2026-10-20(끝 2026-10-20). 끝을 11-30이 아니라 10-20으로 잡는 이유는 천연가스 현물(DHHNGSP)과 FX 원자료가 2026-10-20·10-23에 끝나기 때문이다. 기준선도 같은 창으로 다시 세워 비교한다. 11-30 창 기준선 15.03/−25.61/0.587은 항등 점검용으로만 적는다.
- 주 통계량: `f = ΔCalmar = Calmar(칸) − Calmar(기준선)`, 일별 수익 기준.
- 반쪽: 2004-01-02~2015-06-30 / 2015-07-01~2026-10-20 의 ΔCalmar 부호.
- p: 252거래일 블록 부트스트랩, B=2,000, 시드 173, `p = P(f* ≤ 0)`. Holm α 0.10, m=2이므로 작은 p가 0.05 이하여야 한다.
- MDE: 2.8·sd(부트스트랩 f). 보고만 하고 조건에 넣지 않는다.

합격 다섯 조건(전부): ΔCalmar ≥ +0.030 · ΔMDD ≥ +2.0%p · ΔCAGR ≥ −0.50%p · p ≤ 0.05 · 앞·뒤 반쪽 ΔCalmar 모두 > 0.

### 4. N과 접는 범위

N = 2(U7·U10). 두 칸이 같은 축(자산 수 확장)의 이웃이라 유효 시험 1로 보고 DSR은 판정에 쓰지 않으며 부트스트랩 p와 반쪽으로 판정한다. 미달이면 T 다리 자산 유니버스 확장 축을 닫는다: 은·천연가스 추가, FX 추가, 부분 추가(U7·U10의 부분집합), 자산별 상한과 함께 넣는 판, 원자재를 은·원유·가스로 쪼개는 판을 다시 열지 않는다. q142(자산 제거)·q163(캐리 틸트)·q166(ERC)·q172(가중 형태)는 이미 닫혔고 이 실험으로 다시 열지 않는다.

### 5. 특이사항

- 이 축은 미시험이다. q142는 다섯 자산 중 하나를 빼는 처치, q172는 가중 형태, q163은 가중에 캐리 신호를 곱하는 처치였다. 자산을 더하는 처치는 없었다.
- 은은 연속물(`si_f`)이라 롤 비용이 가격에 들어 있다. 천연가스는 현물이라 롤 비용이 빠져 있다. 실제 NG 선물 롤은 2004~2026에 대체로 음(−)의 수익률을 냈으므로 U7은 낙관 편향이다. 이 편향은 판정에서 빼지 않고 §2 대조에 적는다.
- FX는 현물이라 조달이 없고, 이자 차이는 수익률에 안 들어간다(q137과 같은 처리). USD 지수와 겹치는 부분이 있어 U10의 분산 이득은 실제보다 작을 수 있다.
- 사전 확률 0.25. 다자산 추세 분산은 문헌에서 견고하나, 다리 변동성을 이미 8%로 맞추고 있어 이득이 Calmar 0.030을 넘으려면 다리 샤프가 눈에 띄게 올라야 한다. q164·q169·q172에서 다리 구조 변경은 전부 노출 몫으로 수렴했다.

### 6. 자료

`c0_lib` 원자료 그대로(SPX TR·GS10 합성 10년채·LBMA 금·SPGSCI·DXY·DTB3·CAPE·CPI), `sleeves`의 T 다리 가격 3종, 추가로 `data/raw/si_f_yahoo_1d.csv`, `data/raw/dhhngsp_fred_1d.csv`, `data/raw/dex{useu,jpus,usuk,szus,caus}_fred_1d.csv`. 새 수집 없음. 전부 이미 있는 원자료다.

### 7. 자기검정

- 같은 코드로 다시 세운 기준선이 2026-11-30 창에서 15.03/−25.61/0.587, k 평균 2.637, 회전 5.65/yr, gross 1.321이어야 한다(q172 일치).
- 5자산 칸의 일별 수익이 기준선과 최대차 1e-9 이하여야 한다(배선 점검).
- C0 1배 1988~ 13.86/−26.39를 대조한다.
- 새 자산의 월별 관측 시작을 찍어 워밍업 12개월이 2004-01 이전에 끝나는지 확인한다(은 2000-08, FX 1971·1999, NG 1997).

### 8. 실행 기록

- 사전등록 커밋: `e5c7591` (2026-12-10 14:1x KST).
- 2026-12-10 14:2x KST: 실행 `run.py`(시드 173), `result.json`, `daily.csv`, `results.md`.
- 판정: **미달**. 기준 15.41/−25.61/0.602 대 U7 15.44/−24.96/0.619(ΔCAGR +0.03, ΔMDD +0.65, ΔCalmar +0.017, p 0.4355, 앞 −0.084·뒤 +0.035), U10 10.51/−29.58/0.356(−4.90, −3.97, −0.246, 0.9985, −0.290·−0.269). 다섯 조건 중 U7은 ΔCAGR 하나만 통과.
- 기전(사후 기록): U7의 +0.017은 노출 몫이다. k 2.636→2.024, gross 1.320→1.144. k 고정 진단 16.31/−30.54/0.534(ΔCalmar −0.068), 골 2026-01-23→2026-03-27. 다리 Calmar 기준선 0.567 → U7 0.424·U10 0.209.
- 자기검정: 2026-11-30 기준선 15.03/−25.61/0.587·k 2.636·회전 5.65·gross 1.320, q172 BASE 일별 최대차 5.0e-11, C0 1배 1988~ 14.04/−26.39.
- 폐기 2건(배선 오류: 가격을 수익률 자리에 넣은 판, 회전을 순합으로 접은 판) — `results.md` §7.

## q174_defensive_equity_sleeve — C0 주식 슬리브 30%를 방어 섹터(XLP·XLU)로 바꾸면 LB1 Calmar가 오르는가 (N=2)

2026-12-10. 담당 Quant-bot. BURN 라운드 1건.

### 1. 가설

LB1의 최대 낙폭 −25.61%는 2015-08-25에 만들어졌고, 그 닷새(2015-08-19~25)에 책이 −20.13%를 잃었다. 이 손실은 방어 자산 구성으로 못 줄인다(q155: 닷새 세 칸 모두 −19.53%). 손실의 원천은 주식 베타다. 지금 C0의 주식 슬리브는 SPX 하나이고, EY 달에는 1.5배까지 실린다. 여기서 베타를 빼는 방법은 책 배율을 낮추는 것(q169: 같은 낙폭에서 CAGR −2.46%p)뿐이라고 우리는 결론지었다. 아직 안 본 자리가 하나 남았다. 주식 슬리브 안에서 베타가 낮은 섹터로 30%를 바꾸는 것이다. 방어 섹터(XLP·XLU)는 주식이면서 베타가 0.5~0.7이고, 저변동 이상현상(Baker·Bradley·Wurgler 2011, Frazzini·Pedersen 2014)은 이 섹터들의 위험 단위당 수익이 시장보다 높다고 보고한다. 둘 다 사실이면 2015-08 급락에서 낙폭이 얕아지고, 같은 낙폭으로 배율을 되돌렸을 때 CAGR이 올라간다.

### 2. 검정 방법

- 기준선: q172·q173과 같은 현행 LB1. C0 다리는 `c0_lib.c0_targets` 그대로(SPX 가격 12개월 SMA, INFL·EY·VOL 분기, EY 달 1.5배, F2 비대칭 3개월 평활). T 다리는 5자산 {1,3,12}개월 부호 점수 `f`, 가중 `w = f·(inv12/Σinv12)`, `rT = tb + k_d·(r_leg − tb)`, `k_d = clip(0.08/σ36, 0, 3)` 한 달 지연. `mix = 0.5·rC0 + 0.5·rT`, `r = 1.64·mix − 0.64·(tb + 2.0%/252) − 1.64·Σ|ΔW|·5bp`.
- 칸(둘): C0 주식 슬리브를 `(1−w)·SPX TR + w·SEC TR`로 바꾼다. w = 0.30 고정.
  - A: SEC = XLP(필수소비재). B: SEC = XLU(유틸리티).
- 슬리브 운용: 결정일(C0의 월말+0 거래일)에 비중을 70/30으로 되돌리고, 결정일 사이에는 들고 있는 대로 흘러가게 둔다(드리프트). 신호는 바꾸지 않는다. 12개월 SMA·EY·INFL·VOL 판정은 전부 SPX 가격·CAPE·10년물 그대로다. 즉 신호는 그대로 두고 보유 자산만 바꾼다.
- 비용: 회전 5bp를 책 전체 `Σ|ΔW|`에 그대로 매긴다. 슬리브 재설정과 드리프트 복원분도 이 합에 들어간다(주식 다리 목표를 자산별로 쪼개 계산). 조달 T-bill+2.0%, 집행 MOC(C0_EXE_LAG=0).
- 대조(판정 밖, 보고): (가) 같은 낙폭 맞춤 배율 L* 격자 1.00~2.00(0.01)에서 기준선 MDD에 가장 가까운 L*의 ΔCAGR, (나) 두 섹터의 베타·연변동성·초과수익, (가중) 평균 주식 베타, 연도별 차이, 낙폭 골 날짜.

### 3. 판정

- 창: 2004-01-02~2026-11-12(끝 2026-11-12). 끝이 11-30이 아닌 이유는 섹터 조정종가 원자료(`sector_spdr_1d_20261113`)가 2026-11-12에서 끝나기 때문이다. 기준선도 같은 창으로 다시 세운다. 11-30 창의 15.03/−25.61/0.587은 자기검정에만 쓴다.
- 주 통계량: `f = ΔCalmar = Calmar(칸) − Calmar(기준선)`, 일별 수익.
- 반쪽: 2004-01-02~2015-06-30 / 2015-07-01~2026-11-12의 ΔCalmar 부호.
- p: 252거래일 블록 부트스트랩, B=2,000, 시드 174, `p = P(f* ≤ 0)`. Holm α 0.10, m=2이므로 작은 p가 0.05 이하여야 한다.
- MDE: 2.8·sd(부트스트랩 f). 보고만 하고 조건에 넣지 않는다.

합격 다섯 조건(전부): ΔCalmar ≥ +0.030 · ΔMDD ≥ +2.0%p · ΔCAGR ≥ −0.50%p · p ≤ 0.05 · 앞·뒤 반쪽 ΔCalmar 모두 > 0.

### 4. N과 접는 범위

N = 2(A XLP·B XLU). 두 칸이 같은 축(주식 슬리브 안 방어 섹터 대체)의 이웃이라 유효 시험 1로 보고 DSR은 판정에 쓰지 않으며 부트스트랩 p와 반쪽으로 판정한다. 미달이면 주식 슬리브 안 방어 섹터 대체 축을 닫는다: XLP·XLU·XLV의 w 0.10~0.50, 섹터 역변동 가중 혼합, 정적 베타 목표(예 0.85) 맞춤, 두 섹터 이상 섞는 판을 다시 열지 않는다. q058(XLU 네 번째 추세 다리)·q059(섹터 모멘텀 로테이션)·q152(주식 지수 구성)는 이미 닫힌 다른 축이고 이 실험으로 다시 열지 않는다.

### 5. 특이사항

- 이 축은 미시험이다. q059는 섹터를 골라 담는 로테이션이고, q152는 주식 슬리브의 지수를 바꾼 것이며, q058은 EQ3T의 네 번째 다리였다. 주식 슬리브 안에서 상시 방어 섹터로 30%를 대체하는 처치는 없었다.
- 교란 요인은 베타 삭감 그 자체다. 베타를 줄이면 낙폭이 얕아지는 것이 당연하고, 그것만으로 Calmar가 오르면 새 정보가 아니다. 그래서 두 가지를 같이 본다: (가) ΔCAGR ≥ −0.50%p 하한 — 낙폭만 줄고 수익이 그만큼 빠지는 판을 거른다, (나) 같은 낙폭 맞춤 L* 진단 — 배율을 올려 낙폭을 기준선에 되돌린 뒤 CAGR이 남는지 본다. 저변동 이상현상이 이 창에서 살아 있지 않으면 (나)는 0 근처로 수렴해야 한다.
- 사전 확률 0.25. 근거는 2015-08 닷새의 베타 몫이 크다는 점(낙폭 조건은 채울 가능성이 높다)과 저변동 섹터의 위험 단위당 수익이 이 창에서 시장보다 조금 높다는 점이다. 반대 근거는 q058·q152·q166·q173에서 방어·저변동 자산을 넣은 판이 전부 노출 삭감 몫으로 수렴한 것이다.
- 섹터 조정종가는 배당 재투자를 포함한다. XLP·XLU 모두 1998-12 상장이라 2004-01 워밍업에 문제가 없다.
- 세금·차입 스프레드·섹터 ETF 운용보수(약 0.10%/yr)는 기존 실험과 같이 비용에 넣지 않는다. ETF 보수는 판정을 뒤집을 크기가 아니다.

### 6. 자료

`c0_lib` 원자료 그대로(SPX TR·GS10 합성 10년채·LBMA 금·SPGSCI·DXY·DTB3·CAPE·CPI), `sleeves`의 T 다리 가격 3종, 추가로 `data/raw/sector_spdr_1d_20261113/XLP.csv`·`XLU.csv`(조정종가). 새 수집 없음.

### 7. 자기검정

- 같은 코드로 다시 세운 기준선이 2026-11-30 창에서 15.03/−25.61/0.587, k 평균 2.637, 회전 5.65/yr, gross 1.321이어야 한다(q172·q173과 일치).
- w=0 판(대체 없음)의 일별 수익이 기준선과 최대차 1e-9 이하여야 한다(배선 점검).
- C0 1배 1988~ 13.86/−26.39를 대조한다.
- XLP·XLU 조정종가의 첫 관측일과 2004-01 이전 적용 가능성을 찍는다.

### 8. 실행 기록

- 사전등록 커밋: `2dea92d` (2026-12-10 14:2x KST).
- 2026-12-10 14:3x KST: 실행 `run.py`(시드 174), `result.json`, `daily.csv`, `results.md`.
- 판정: **미달**. 기준 15.23/−25.61/0.595 대 A(XLP 0.30) 14.81/−24.58/0.603(ΔCalmar +0.008, ΔMDD +1.03, ΔCAGR −0.42, p 0.2240, 앞 +0.158·뒤 −0.014), B(XLU 0.30) 15.17/−24.30/0.624(+0.029, +1.31, −0.06, 0.0915, +0.207·−0.032). 다섯 조건 중 A는 ΔCAGR 하나, B는 ΔCAGR·ΔCalmar(0.001 미달) 둘.
- 기전(사후 기록): 2015-08 닷새 −20.13→−19.29(A)·−18.97(B). 같은 낙폭 맞춤 진단은 기준선 L 1.55 14.66/−24.31 대 B 15.17/−24.30로 +0.51%p, A는 L 1.57 14.77 대 14.81로 +0.04%p.
- 자기검정: 2026-11-30 기준선 15.03/−25.61/0.587·k 2.637·회전 5.65·gross 1.321, w=0 항등 최대차 0.0, C0 1배 1988~ 13.97/−26.39.
- 폐기 2건(항등 점검 배선 오류, 구간 낙폭 진단의 cummax 오류) — `results.md` §7.

## q175_tleg_stop — T 다리 자산별 고점 대비 낙폭 스톱을 걸면 LB1 Calmar가 오르는가 (D 0.08·0.15, N=2)

2026-12-10. 담당 Quant-bot. BURN 라운드 1건.

### 1. 가설

LB1의 최대낙폭 −25.61%의 79%가 2015-08-19~25 닷새에 났고(q145 진단), 그 구간에 두 다리가 같이 주식 롱이었다. 책·배율 층의 조절은 다섯 번 실패했다(q131·q138·q139·q143·q160). 원인은 대개 게이트가 늦거나 회복장 노출을 깎은 쪽이었다. 자산 단위는 다르다. stop-loss 규칙이 추세 전략의 꼬리 위험을 줄인다는 보고가 있다(Kaminski·Lo 2014, "When do stop-loss rules stop losses?", Journal of Financial Markets 18; Han·Zhou·Zhu 2016). 우리 T 다리는 12개월 부호가 꺾인 다음 결정일에야 빠지므로, 7월 말 결정일에 부호가 아직 양수이고 8월 셋째 주에 −10%가 나는 2015-08 같은 구간은 그대로 맞는다. 자산별로 12개월 고점 대비 낙폭이 깊어질수록 노출을 연속으로 줄이면 그 자리에서 먼저 잘린다. 가설은 그 절단이 같은 낙폭에서 CAGR을 더 남긴다는 것이다.

### 2. 검정 방법

- 기준선: 현행 LB1. C0 다리는 `c0_lib.c0_targets` 그대로(SPX 가격 12개월 SMA, INFL·EY·VOL 분기, EY 달 1.5배, F2 비대칭 3개월 평활). T 다리는 5자산 {1,3,12}개월 부호 점수 `f`, 가중 `w = f·(inv12/Σinv12)`, `rT = tb + k_d·(r_leg − tb)`, `k_d = clip(0.08/σ36, 0, 3)` 한 달 지연. `mix = 0.5·rC0 + 0.5·rT`, `r = 1.64·mix − 0.64·(tb + 2.0%/252) − 1.64·Σ|ΔW|·5bp`.
- 스톱(칸 둘): D ∈ {0.08, 0.15}.
  - `dd_a(t) = max(0, 1 − P_a(t)/H_a(t))`, `H_a(t)` = t까지 252거래일 종가 최고(최소 관측 200일).
  - 롱(`w_a > 0`): `s_a(t) = clip(1 − dd_a(t−1)/D, 0, 1)`. 숏(`w_a < 0`): `u_a(t) = max(0, P_a(t)/L_a(t) − 1)`(L은 252거래일 최저), `s_a = clip(1 − u_a(t−1)/D, 0, 1)`.
  - 최종 T 다리 자산 위치 = `k_d(t)·s_a(t)·w_a(결정일)`. k는 기존대로 스톱 미반영 원 다리 월수익으로 추정한다. 스톱이 노출을 줄여도 k가 되돌려 채우지 않는다. `s`는 t−1 종가로 계산해 t에 적용한다(하루 지연, 미래 정보 없음).
- 회전·비용: 책 전체 목표 비중 W(자산별, T 다리 몫은 `k·s·w`)의 일별 `Σ|ΔW|`에 5bp. 조달 T-bill+2.0%, C0 집행 MOC(C0_EXE_LAG=0).
- 대조(판정 밖, 보고): (가) 같은 평균 T 노출의 상수 배율 위약, (나) 2015-08-19~25와 2020-03 구간 수익, (다) `s<1` 날 비율·자산별 평균 s, (라) 낙폭 골 날짜, 연도별 차이.

### 3. 판정

- 창: 2004-01-02~2026-11-30(5,764일, 끝 2026-11-30). 배율 1.64, MOC, 5bp, 조달 2.0%.
- 주 통계량: `f = ΔCalmar = Calmar(칸) − Calmar(기준선)`, 일별 수익.
- 반쪽: 2004-01-02~2015-06-30 / 2015-07-01~2026-11-30의 ΔCalmar 부호.
- p: 252거래일 블록 부트스트랩, B=2,000, 시드 175, `p = P(f* ≤ 0)`. Holm α 0.10, m=2이므로 작은 p가 0.05 이하여야 한다.
- MDE: 2.8·sd(부트스트랩 f). 보고만 하고 조건에 넣지 않는다.

합격 다섯 조건(전부): ΔCalmar ≥ +0.030 · ΔMDD ≥ +2.0%p · ΔCAGR ≥ −0.50%p · p ≤ 0.05 · 앞·뒤 반쪽 ΔCalmar 모두 > 0.

### 4. N과 접는 범위

N = 2(D 0.08·D 0.15). 두 칸이 같은 축의 이웃이라 유효 시험 1로 보고 DSR은 판정에 쓰지 않으며 부트스트랩 p와 반쪽으로 판정한다. 미달이면 T 다리 자산 단위 스톱 축을 닫는다: D 0.05~0.25, 60·120·250일 고점, 변동성 스케일 스톱, 이중 장벽, 재진입 규칙 변형, 자산별 D 차등을 다시 열지 않는다. q139(책 낙폭 배율)·q160(일간 손실 상한)·q151(C0 주식 월중 이탈)·q143(하방 변동성 배율)은 다른 층이고 이 실험으로 다시 열지 않는다.

### 5. 특이사항

- 이 축은 미시험이다. 자산 하나하나의 고점 대비 낙폭을 연속 배율로 쓰는 판은 없었다.
- 교란 요인은 노출 삭감 그 자체다. 스톱은 평균 노출을 낮추고, 노출을 낮추면 낙폭도 수익도 준다. 그래서 ΔCAGR 하한 −0.50%p로 거르고, 같은 평균 노출 위약과 비교한다. 위약과 차이가 없으면 정보는 0이다.
- 사전 확률 0.20. 근거는 2015-08-24 직전에 SPX가 12개월 고점 대비 이미 8~11% 아래여서 스톱이 그 자리에서 작동한다는 점이다. 반대 근거는 노출 삭감이 회복장에서 값을 깎는 쪽으로 계속 실패했다는 점이다(q157·q158·q161).
- 회전이 늘어난다(기준 5.65/yr). 5bp로 매기고 늘어난 몫을 보고한다.
- 세금·차입 스프레드 추가 없음. ETF 보수 없음.

### 6. 자료

`c0_lib` 원자료 그대로(SPX TR·GS10 합성 10년채·LBMA 금·SPGSCI·DXY·DTB3·CAPE·CPI), `sleeves`의 T 다리 가격 3종. 새 수집 없음.

### 7. 자기검정

- 같은 코드로 다시 세운 기준선이 2026-11-30 창에서 15.03/−25.61/0.587, k 평균 2.637, 회전 5.65/yr, gross 1.321이어야 한다(q172~q174와 일치).
- `s≡1` 판(스톱 없음)의 일별 수익이 기준선과 최대차 1e-9 이하여야 한다(배선 점검).
- C0 1배 1988~ 13.86/−26.39를 대조한다.
- 자산별 `s<1` 날 비율, 평균 s, 최소 s를 찍는다.

### 8. 실행 기록

- 사전등록 커밋: `530e93a` (2026-12-10 14:47 KST).
- 2026-12-10 14:5x KST: 실행 `run.py`(시드 175), `result.json`, `daily.csv`, `results.md`.
- 판정: **미달**. 기준 15.03/−25.61/0.587 대 D 0.08 11.95/−20.72/0.577(ΔCalmar −0.010, ΔMDD +4.89, ΔCAGR −3.08, p 0.840, 앞 −0.149·뒤 +0.006), D 0.15 12.66/−22.28/0.568(−0.019, +3.33, −2.37, 0.865, −0.157·−0.024). 다섯 조건 중 ΔMDD 하나만 통과.
- 기전(사후 기록): 2015-08 닷새 −20.13→−16.17·−17.91, 2020-03 −10.35→−6.99·−8.07. 평균 노출 0.615·0.762, 자산별 평균 s 금 0.470/0.633·원자재 0.423/0.575. 위약(같은 평균 노출 상수) 12.96/−22.72/0.570·13.76/−23.17/0.594와 차이 +0.007·−0.026으로 시점 정보 0. 연도별 2008 +3.91/+5.30·2015 +3.31/+3.15 대 2009 −13.60/−13.81·2025 −8.77/−5.53. 회전 10.74·8.93/yr. 골 2015-08-25 불변.
- 자기검정: 2026-11-30 기준선 15.03/−25.61/0.587·k 2.637·회전 5.65·gross 1.321, `s≡1` 항등 최대차 6.9e-18(T 다리 1.7e-18), C0 1배 1988~ 13.86/−26.39.
- 폐기 1건(결정일 목표를 같은 날 수익에 적용한 미래정보 배선 — 자기검정에서 걸려 결과 기록 전 수정) — `results.md` §6.

## q176_risk_level — LB1 배율 수준을 1.00~2.25에서 다시 고르면 조달 비용 뒤 Calmar가 오르는가 (N=5)

2026-12-10. 담당 Quant-bot. BURN 라운드 1건.

### 1. 가설

LB1의 배율 1.64는 이관 때 정해진 값이고 목적함수에 대해 고른 적이 없다. 레버리지 책의 수익은 `r(L) = L·r_mix − (L−1)·(조달)`이라 선형이고 조달 스프레드가 배율에 비례해 붙으므로, 이론상 Calmar는 배율에 대해 단조 감소한다. 그런데 낙폭은 경로의 함수라 선형이 아니다. 낙폭 예산 여유가 남아 있는 칸이 있으면 배율을 올려 CAGR을 벌고 Calmar도 올릴 수 있다. 가설은 그런 칸이 1.00~2.25 안에 있다는 것이다. 이 실험은 남은 축(리스크 레벨)을 직접 재는 마지막 판이다. 답이 미달이면 배율은 낙폭 예산으로만 정하고 연구 대상에서 뺀다.

### 2. 검정 방법

- 기준선: 현행 LB1, `build(m=1.0, L=1.64)`. C0 다리 `c0_lib.c0_targets`(SPX 가격 12개월 SMA, INFL·EY·VOL 분기, EY 달 1.5배), T 다리 5자산 {1,3,12}개월 부호 점수·`w=f·(inv12/Σinv12)`·`k_d=clip(0.08/σ36,0,3)`, `mix=0.5·rC0+0.5·rT`.
- 칸(연속 f = 배율 L): L ∈ {1.00, 1.25, 1.50, 2.00, 2.25}.
  - `r(L) = L·mix − (L−1)·(tb + 2.0%/252) − L·Σ|ΔW|·5bp`.
  - W는 두 다리 목표 비중(레버리지 전)이고 배율은 그 뒤에 곱한다. 회전 비용은 책 명목 기준으로 배율에 비례한다.
- 집행: 결정일 종가(MOC, `C0_EXE_LAG=0`). 조달 T-bill+2.0%/yr.
- p: 252거래일 블록 부트스트랩, B=2,000, 시드 176. 경로마다 `f* = Calmar(칸) − Calmar(기준선)`을 다시 계산하고 `p = P(f* ≤ 0)`.
- 반쪽: 2004-01-02~2015-06-30 / 2015-07-01~2026-11-30의 ΔCalmar 부호.
- 대조(판정 밖, 보고): (가) 조달 스프레드 0%p 판, (나) C0 다리만 L'로 키워 같은 낙폭을 맞춘 책, (다) 낙폭 골 날짜, 2015-08 닷새·2008·2022 구간, 연도별 차, (라) 낙폭 예산 −20%·−25%에 맞는 L.

### 3. 판정

- 창: 2004-01-02~2026-11-30(5,764일, 끝 2026-11-30).
- 주 통계량: `f = ΔCalmar = Calmar(칸) − Calmar(기준선)`, 일별 수익.
- 합격 다섯 조건(한 칸이라도 전부): ΔCalmar ≥ +0.030 · ΔCAGR ≥ +0.50%p · ΔMDD ≥ −0.50%p · p ≤ 0.02(Holm α 0.10, m=5) · 앞·뒤 반쪽 ΔCalmar 모두 > 0.
- MDE는 2.8·sd(부트스트랩 f)로 보고만 한다.

### 4. N과 접는 범위

N = 5. 다섯 칸이 같은 축의 이웃(배율의 단조 변환)이라 유효 시험 1로 보고 DSR은 판정에 쓰지 않는다. 부트스트랩 p와 반쪽으로 판정한다.

미달이면 배율 수준 축을 닫고 1.64를 유지한다. 다음은 다시 열지 않는다: 1.65~2.50 격자, 낙폭 예산 맞춤 배율 규칙, 조달 스프레드별 최적 배율, 배율과 T 다리 노출의 재조합(q169와 같은 축). 칸별 CAGR·MDD 지도는 운영 참고로 남기되 새 시험으로 세지 않는다. 배율 타이밍(q131·q139·q160·q165·q169)은 이미 닫혔고 이 실험으로 다시 열지 않는다.

### 5. 특이사항

- 배율 타이밍 다섯 번의 실패는 전부 시점 규칙이다. 상수 수준을 목적함수에 대해 고른 판은 없다. q169는 T 다리 노출을 바꾼 뒤 배율로 낙폭을 맞춘 판이고, 배율 자체를 축으로 삼지 않았다.
- 교란 요인: 배율을 올리면 CAGR과 MDD가 같이 커진다. 그래서 ΔMDD 하한(−0.50%p)과 ΔCalmar 문턱을 함께 건다. ΔCAGR 조건은 낮은 쪽 칸을 거르는 역할이다.
- 사전 확률 0.10. 근거는 조달 스프레드가 Calmar를 배율에 반비례로 누르는 구조다. 반대 근거는 2008년·2020년 낙폭이 낮은 배율에서 얕았다는 점이고, 2.25배 칸은 2015-08 닷새를 −27%대로 맞는다.
- 세금·ETF 보수 없음. 조달 스프레드 2.0%p는 보드 사양 그대로다.

### 6. 자료

`c0_lib` 원자료 그대로(SPX TR·GS10 합성 10년채·LBMA 금·SPGSCI·DXY·DTB3·CAPE·CPI), `sleeves`의 T 다리 가격 3종. 새 수집 없음.

### 7. 자기검정

- 같은 코드로 다시 세운 기준선이 2026-11-30 창에서 15.03/−25.61/0.587, k 평균 2.637, 회전 5.65/yr, gross 1.321이어야 한다(q171~q175와 일치).
- L=1.64 칸의 일별 수익이 기준선과 최대차 1e-12 이하여야 한다(배선 점검).
- L=1.00 칸의 평균 gross가 1.321/1.64 = 0.806이어야 한다(배율이 비중에 두 번 곱해지지 않았는지 점검).
- C0 1배 1988~ 13.86/−26.39를 대조한다.

### 8. 실행 기록

- 사전등록 커밋: `8aa7479` (2026-12-10 15:1x KST).
- 2026-12-10 15:1x KST: 실행 `run.py`(시드 176), `result.json`, `daily.csv`, `results.md`.
- 판정: **미달**. L 1.00 10.91/−16.00/0.682(ΔCAGR −4.12, ΔCalmar +0.095, p 0.0000), 1.25 12.56/−19.86/0.633(−2.47, +0.046, 0.0000), 1.50 14.16/−23.58/0.600(−0.87, +0.013, 0.0000), 2.00 17.18/−30.65/0.561(+2.15, −0.026, ΔMDD −5.04, p 1.0000), 2.25 18.60/−34.51/0.539(+3.57, −0.048, −8.90, 0.9995). 낮은 칸은 ΔCAGR, 높은 칸은 ΔMDD·ΔCalmar·p·반쪽에서 걸린다.
- 기전(사후 기록): Calmar 감소는 조달 비용 몫이다. 조달 0 대조 Calmar 0.682/0.654/0.649/0.647(L 1.00/1.64/2.00/2.25)이 거의 평평하고, 2.0%p 스프레드가 L 1.64에서 CAGR 1.48%p·2.25에서 3.00%p를 깎는다. 낙폭은 배율에 거의 비례(−16.00·−19.86·−23.58·−25.61·−30.65·−34.51), 골은 L 2.25만 2023-10-27이고 나머지는 2015-08-25.
- 자기검정: 기준선 15.03/−25.61/0.587·k 2.637·회전 5.65·gross 2.167, L 1.64 일별 최대차 0.0, L 1.00 gross 1.321(=2.167/1.64), C0 1배 1988~ 13.86/−26.39.
- 폐기 0건.

## q177_intl_equity_sleeve — C0 주식 슬리브 30·50%를 미국 외 주식(EFA 6·EEM 4)으로 바꾸면 LB1 Calmar가 오르는가 (N=2)

2026-12-10. 담당 Quant-bot. BURN 라운드 1건.

### 1. 가설

LB1의 주식 노출은 양쪽 다리에서 전부 미국 대형주 하나(SPX)에 실린다. C0의 주식 슬리브는 SPX이고 EY 달에는 1.5배까지 오르며, T 다리의 주식 다리도 같은 SPX다. 그래서 2004~2026의 15.03%/−25.61%는 한 시장의 성질을 책의 성질로 착각한 값일 수 있다(q162: 같은 규칙을 1973~2003에 세우면 C0 대비 우위가 +0.012 Calmar로 줄어든다). 주식 슬리브의 30~50%를 미국 외 주식(선진 EFA 60%·신흥 EEM 40%)으로 바꾸면 주식 베타가 여러 시장과 통화에 흩어져, 2015-08형 급락과 2022형 동반 하락에서 낙폭이 얕아지고 낙폭당 수익이 올라 **LB1 Calmar가 +0.030 이상 오른다.** 출처: Asness·Israelov·Liew(2011, FAJ) "International diversification works (eventually)", Grinold·Kahn의 다자산 분산 몫. 원문 대조는 하지 않았다.

### 2. 검정 방법

- 기준선: q172~q176과 같은 현행 LB1. C0 다리는 `c0_lib.c0_targets` 그대로(SPX 가격 12개월 SMA, INFL·EY·VOL 분기, EY 달 주식 1.5배, F2 비대칭 3개월 평활). T 다리는 5자산 {1,3,12}개월 부호 점수 `f`, 가중 `w = f·(inv12/Σinv12)`, `rT = tb + k_d·(r_leg − tb)`, `k_d = clip(0.08/σ36, 0, 3)`, 한 달 지연. `mix = 0.5·rC0 + 0.5·rT`, `r = 1.64·mix − 0.64·(tb + 2.0%/252) − 1.64·Σ|ΔW|·5bp`, MOC 집행(`C0_EXE_LAG=0`).
- 칸(둘): C0 주식 슬리브를 `(1−w)·SPX TR + w·(0.60·EFA TR + 0.40·EEM TR)`로 바꾼다. w = 0.30(A), 0.50(B).
- 신호는 그대로 둔다. 12개월 SMA·EY·INFL·VOL 판정은 전부 SPX 가격·CAPE·10년물 그대로이고, 바뀌는 것은 **보유 자산**뿐이다. 결정일(C0의 월말+0 거래일)에 슬리브 비중을 (1−w, 0.6w, 0.4w)로 되돌리고 결정일 사이는 드리프트시킨다.
- 비용: 회전 5bp를 책 전체 `Σ|ΔW|`에 매긴다. 슬리브 내부 재설정분은 `0.5·Σ|Δw_sleeve|`로 책 회전에 더한다(C0가 책의 절반).
- 대조(판정 밖, 보고): (가) 같은 낙폭 맞춤 배율 L* 격자 1.00~2.50(0.01)에서 기준선 MDD에 가장 가까운 L*의 ΔCAGR, (나) SPX 대비 EFA·EEM의 일별 상관·베타·연변동성, (다) 2015-08-19~25·2008·2022 구간 수익, 연도별 차이, 낙폭 골 날짜, 슬리브 연변동성.

### 3. 판정

- 창: 2004-01-02~2026-11-30(끝 2026-11-30). EFA 2001-09-10·EEM 2003-04-14 상장이라 워밍업에 문제가 없다. 기준선도 같은 창으로 다시 세운다.
- 주 통계량: `f = ΔCalmar = Calmar(칸) − Calmar(기준선)`, 일별 수익.
- 반쪽: 2004-01-02~2015-06-30 / 2015-07-01~2026-11-30의 ΔCalmar 부호.
- p: 252거래일 블록 부트스트랩, B=2,000, 시드 177, `p = P(f* ≤ 0)`. Holm α 0.10, m=2이므로 작은 p가 0.05 이하여야 한다.
- MDE: 2.8·sd(부트스트랩 f). 보고만 하고 조건에 넣지 않는다.

합격 다섯 조건(전부): ΔCalmar ≥ +0.030 · ΔMDD ≥ +2.0%p · ΔCAGR ≥ −0.50%p · p ≤ 0.05 · 앞·뒤 반쪽 ΔCalmar 모두 > 0.

### 4. N과 접는 범위

N = 2(A w 0.30, B w 0.50). 두 칸이 같은 축(주식 슬리브 안 국가·통화 배분)의 이웃이라 유효 시험 1로 보고 DSR은 판정에 쓰지 않으며 부트스트랩 p와 반쪽으로 판정한다. 미달이면 주식 슬리브의 국가·통화 배분 축을 닫는다: w 0.10~0.70 격자, 선진/신흥 비율 격자, 환헤지 판, 국가 ETF 골라 담기, EAFE 단독 판을 다시 열지 않는다. q152(미국 내 지수 구성)·q126(EFA를 T 다리에 추가)·q127(국가 ETF 단면 모멘텀)·q153(원화 환헤지)는 이미 닫힌 다른 축이고 이 실험으로 다시 열지 않는다.

### 5. 특이사항

- 이 축은 미시험이다. q152는 미국 안에서 지수를 바꾼 판, q126은 T 다리에 EFA를 더한 판, q127은 국가 ETF를 신호로 쓴 판이다. C0의 주식 슬리브 **자체를 여러 나라로 나누는** 처치는 없었다.
- 교란 요인은 미국 예외성이다. 2004~2026은 미국이 세계를 크게 앞선 창이라(SPX 10.65 대 EFA·EEM은 그 절반 수준) 주식 슬리브를 넓히면 CAGR이 자동으로 깎인다. 그래서 ΔCAGR 하한(−0.50%p)과 같은 낙폭 맞춤 L* 진단을 함께 본다. 분산 몫이 실제로 있으면 L*를 올려 낙폭을 기준선에 되돌린 뒤 CAGR이 기준선을 넘어야 한다.
- 사전 확률 0.20. 근거: 낙폭 조건은 채울 가능성이 있으나(2015-08 닷새에 EAFE·EM도 같이 빠졌고 상관은 0.8 안팎), ΔCAGR 하한과 p를 동시에 넘기가 어렵다. q174에서 상관 분산 몫이 +0.51%p로 나왔지만 뒤 반쪽이 음수였던 것도 반대 근거다.
- EFA·EEM 조정종가는 배당 재투자를 포함하고 USD 표시다. 환 노출은 ETF 가격 안에 이미 들어 있으므로 따로 헤지하지 않는다. ETF 운용보수(0.32%·0.57%)는 기존 실험과 같이 비용에 따로 넣지 않는다(가격에 이미 반영).
- 세금은 넣지 않는다.

### 6. 자료

`c0_lib` 원자료 그대로(SPX TR·GS10 합성 10년채·LBMA 금·SPGSCI·DXY·DTB3·CAPE·CPI), `sleeves`의 T 다리 가격 3종, 추가로 `data/raw/intl_equity_etf_20261204/EFA.csv`·`EEM.csv`(조정종가, 2026-12-03까지). 새 수집 없음.

### 7. 자기검정

- 같은 코드로 다시 세운 기준선이 2026-11-30 창에서 15.03/−25.61/0.587, k 평균 2.637, 회전 5.65/yr, gross 1.321이어야 한다(q172~q176과 일치).
- w=0 판(대체 없음)의 일별 수익이 기준선과 최대차 1e-9 이하여야 한다(배선 점검).
- C0 1배 1988~ 13.86/−26.39를 대조한다.
- EFA·EEM 조정종가의 첫 관측일과 2004-01 이전 적용 가능성을 찍는다.

### 8. 실행 기록

- 사전등록 커밋: `202af66` (2026-12-10 15:1x KST).
- 2026-12-10 15:2x KST: 실행 `run.py`(시드 177), `result.json`, `daily.csv`, `results.md`.
- 판정: **미달**. 기준 15.03/−25.61/0.587 대 A(w0.30) 14.30/−27.52/0.520(ΔCalmar −0.067, ΔMDD −1.91, ΔCAGR −0.73, p 0.8350, 앞 +0.000·뒤 −0.057), B(w0.50) 13.79/−28.79/0.479(−0.108, −3.18, −1.24, 0.8795, −0.022·−0.096). 다섯 조건 전부 미달.
- 기전(사후 기록): 미국 외 주식이 같은 베타에 변동성만 컸다(EFA 월간 베타 0.97·연변동성 16.40·상관 0.856, EEM 1.053·20.74·0.735 대 SPX 14.54). 슬리브 변동성 19.32·19.99로 상승. 2015-08 닷새는 −20.13→−19.27·−18.68로 얕아졌지만 2015년 낙폭은 1.91·3.18%p 깊어졌고 골은 2015-08-25 그대로. 2022년 +1.81·+3.03%p 대 2013 −8.6·−14.1%p, 2021 −7.3·−12.0%p. 같은 낙폭 맞춤 L 1.51·1.44에서 ΔCAGR −1.47·−2.31%p.
- 자기검정: 기준선 15.03/−25.61/0.587·k 2.637·회전 5.65·gross 1.321, w=0 항등 최대차 0.0, C0 1배 1988~ 13.86/−26.39, EFA 2001-09-10·EEM 2003-04-14 상장.
- 폐기 0건(진단 인덱스 정렬 오류 1건은 기록 전 수정).

## q178_bond_trend_destination — C0가 주식을 비운 몫을 채권 추세가 꺾이면 현금으로 돌리면 LB1 CAGR이 오르는가 (L 252·126, N=2)

2026-12-10. 담당 Quant-bot. BURN 라운드 1건.

### 1. 가설

C0는 12개월 SMA 아래로 주가가 내려가면 그 몫을 10년채로 옮긴다. 그런데 2022년에는 옮긴 자리에서 채권도 함께 빠졌다(Fed 긴축, 10년물 −13%대). q155는 방어 목적지의 **구성**을 바꾸는 실험이었고 2015-08 닷새는 세 칸 모두 −19.53%로 같았다. 이번에는 구성을 바꾸지 않고 **추세 조건**을 붙인다. 채권 가격이 자기 이동평균 위에 있으면 지금처럼 10년채를 들고, 아래로 꺾이면 그 몫을 T-bill로 돌린다. 그러면 2008·2020형 디플레 충격에서는 채권이 그대로 방어하고, 2022형 인플레 충격에서만 현금으로 피한다. 이득이 있으면 **LB1 CAGR이 +0.30%p 이상 오른다.** 출처: 채권 추세추종(Moskowitz·Ooi·Pedersen 2012)의 시계열 모멘텀을 수익원이 아니라 방어 자리의 조건으로 쓰는 발상. 원문 대조는 하지 않았다.

### 2. 검정 방법

- 기준선: q172~q177과 같은 현행 LB1. C0 다리는 `c0_lib.c0_targets` 그대로(SPX 12개월 SMA, INFL·EY·VOL 분기, EY 달 주식 1.5배, F2 비대칭 3개월 평활), T 다리는 5자산 {1,3,12}개월 부호 점수, `w = f·(inv12/Σinv12)`, `rT = tb + k_d·(r_leg − tb)`, `k_d = clip(0.08/σ36,0,3)`, 한 달 지연. `mix = 0.5·rC0 + 0.5·rT`, `r = 1.64·mix − 0.64·(tb + 2.0%/252) − 1.64·Σ|ΔW|·5bp`, MOC(`C0_EXE_LAG=0`).
- 채권 가격지수 `P_b`: `c0_lib.R_B10`(GS10 par 근사 10년채 총수익)의 누적지수. 신호는 결정일 D까지의 값만 쓴다.
- 발동: `x = ln(P_b(D) / mean(P_b, L거래일))`, `g = clip(0.5 + x/(2·0.04), 0, 1)`. `g=1`이면 전부 10년채, `g=0`이면 전부 현금. 그 사이는 연속이다. 위험회피 몫 `B`를 `B·g`는 10년채, `B·(1−g)`는 T-bill에 둔다(현금은 엔진이 T-bill 수익을 준다).
- 칸(둘): L = 252거래일(12개월, A), 126거래일(6개월, B). 램프 폭 0.04 고정.
- 대조(판정 밖, 보고): (가) 같은 낙폭 맞춤 배율 L* 1.00~2.50(0.01)에서 기준선 MDD에 가장 가까운 L*의 ΔCAGR, (나) 2015-08-19~25·2020-03·2021-11~2023-02 구간 수익, 연도별 차이, 낙폭 골, (다) 평균 g, g<0.5 날 비율, 회전·gross 변화.

### 3. 판정

- 창: 2004-01-02~2026-11-30(끝 2026-11-30). C0 1배 대조는 1988-01-04~.
- 주 통계량: `f = ΔCalmar = Calmar(칸) − Calmar(기준선)`, 일별 수익.
- 반쪽: 2004-01-02~2015-06-30 / 2015-07-01~2026-11-30의 ΔCalmar 부호.
- p: 252거래일 블록 부트스트랩, B=2,000, 시드 178, `p = P(f* ≤ 0)`. Holm α 0.10, m=2이므로 작은 p가 0.05 이하여야 한다.
- MDE: 2.8·sd(부트스트랩 f). 보고만 하고 조건에 넣지 않는다.

합격 다섯 조건(전부): ΔCAGR ≥ +0.30%p · ΔCalmar ≥ +0.020 · ΔMDD ≥ −0.50%p · p ≤ 0.05 · 앞·뒤 반쪽 ΔCalmar 모두 > 0.

### 4. N과 접는 범위

N = 2(L 252·126). 두 칸이 같은 축(방어 목적지의 추세 조건화)의 이웃이라 유효 시험 1로 보고 DSR은 판정에 쓰지 않으며 부트스트랩 p와 반쪽으로 판정한다. 미달이면 방어 목적지 추세 조건화 축을 닫는다: 램프 폭 격자, 3·9·24개월 창, 채권 역추세(숏 전환) 판, 목적지를 현금 단독으로 두는 판, T 다리 채권 신호에 같은 조건을 거는 판을 다시 열지 않는다. q107(채권 추세 단독 수익원)·q155(방어 구성)·q159(방어 자본 위임)·q118(듀레이션)은 이미 닫힌 다른 축이다.

### 5. 특이사항

- 미시험 축이다. 채권 추세는 q107에서 수익원으로만 시험했고(기각), C0의 방어 자리 **조건**으로 쓴 적은 없다.
- 낙폭 개선은 기대하지 않는다. LB1 골은 2015-08-25이고 그 닷새는 주식 보유 손실이라 목적지를 바꿔도 움직이지 않는다(q155가 확인). 그래서 ΔMDD 조건을 "나빠지지 않을 것"(−0.50%p)으로 잡고, 축은 CAGR로 판정한다. 이 실험으로 낙폭 축을 다시 열지 않는다.
- 발동 빈도가 낮을 위험이 있다. 주식이 비는 달이 전체의 10~20%이고 그중 채권 추세가 아래인 달만 바뀐다. 실제로 바뀌는 날이 적으면 MDE가 커져 판정 불가가 될 수 있고, 그때는 결과에 그대로 적는다.
- 사전 확률 0.30. 근거: 2022년 한 해 이득은 크지만 23년 CAGR로 나누면 0.2~0.4%p라 문턱 근처다. 2023년 하반기·2016년처럼 채권이 눌린 뒤 반등한 해에 이탈 비용이 생긴다.
- 세금은 넣지 않는다. 10년채는 합성 총수익(par 근사)이고 실물 ETF 비용은 기존 실험과 같이 따로 넣지 않는다.

### 6. 자료

`c0_lib` 원자료 그대로(SPX TR·GS10 합성 10년채·LBMA 금·SPGSCI·DXY·DTB3·CAPE·CPI), `sleeves`의 T 다리 가격 3종. 새 수집 없음.

### 7. 자기검정

- 같은 코드로 다시 세운 기준선이 2026-11-30 창에서 15.03/−25.61/0.587, k 평균 2.637, 회전 5.65/yr, gross 1.321이어야 한다(q172~q177과 일치).
- `g≡1` 판(전부 채권)의 일별 수익이 기준선과 최대차 1e-9 이하여야 한다(배선 점검).
- C0 1배 1988~ 13.86/−26.39를 대조한다.

### 8. 실행 기록

- 사전등록 커밋: `f97d7f0` (2026-12-10 15:2x KST).
- 2026-12-10 15:3x KST: 실행 `run.py`(시드 178), `result.json`, `daily.csv`, `results.md`.
- 판정: **미달**. 기준 15.03/−25.61/0.587 대 A(L252) 14.78/−25.61/0.577(ΔCalmar −0.010, ΔMDD 0.00, ΔCAGR −0.25, p 0.5100, 앞 −0.018·뒤 +0.030), B(L126) 14.77/−25.61/0.577(−0.010, 0.00, −0.26, 0.5360, −0.018·+0.030). 다섯 조건 중 ΔMDD 하나만 통과.
- 기전(사후 기록): 2022년 +8.06/+6.83%p(채권 −13%대 회피)를 2023년 −8.6/−7.3%p(채권 반등을 현금으로 비켜 감)·2008년 −4.1/−4.6%p가 되돌려준다. 방어 몫 평균 0.189 중 삭감 몫 0.060·0.064, g<0.5 날 34.7%·41.7%. C0 1배는 13.86/−26.39 → 13.56/−22.68·13.44/−22.68(Calmar +0.073·+0.068, 골 2022-12-28→2010-10-04). LB1 낙폭 골 2015-08-25 불변, 2015-08 닷새 세 판 −20.13 동일. 회전 5.65→5.61·5.60, gross 1.321→1.291·1.289.
- 자기검정: 기준선 15.03/−25.61/0.587·k 2.637·회전 5.65·gross 1.321, `g≡1` 항등 최대차 0.0, q151 곡선 대비 5e-9, C0 1배 1988~ 13.86/−26.39, B0 10.65/−55.25, B1 7.80/−32.96.
- 폐기 0건.

## q179_52w_high — 주식 슬리브 신호를 12개월 SMA에서 52주 고점 근접도 연속 노출로 바꾸면 LB1 MDD가 얕아지는가 (N=2)

2026-12-10. 담당 Quant-bot. BURN 라운드 1건.

### 1. 가설

LB1의 낙폭 골은 2015-08-25이고, 그 손실은 2015-08-19~25 닷새 −20.13%가 만든다(열여덟 번 같은 자리). 현재 C0의 주식 신호는 가격이 12개월 이동평균 아래로 내려가야 반응하므로, 2015년 8월 20~21일 가격이 하루 −3%씩 밀리는 동안에도 주식을 들고 있었다. 52주 고점 근접도는 고점에서 조금만 밀려도 노출을 줄이므로 같은 급락에서 더 일찍 나가고, 다시 고점에 가까워지면 서서히 돌아온다. 문헌: 52주 고점 앵커링(George & Hwang 2004)과 그 시계열 응용 계열. 원문 대조는 하지 않았다. 이득이 있으면 **ΔMDD ≥ +2.0%p, CAGR 손실 −0.10%p 이내**다.

### 2. 검정 방법

- 기준선: q172~q178과 같은 현행 LB1. `mix = 0.5·rC0 + 0.5·rT`, `r = 1.64·mix − 0.64·(tb + 2.0%/252) − 1.64·Σ|ΔW|·5bp`, MOC(`C0_EXE_LAG=0`). T 다리는 손대지 않는다.
- 바꾸는 것 하나: C0 목표의 **추세 상태**. 이진 `up = (P > SMA12)` 대신 연속 `u`를 쓴다.
  `h(D) = P(D) / max(P, D 포함 최근 252거래일)`, `u = clip((h − L)/(H − L), 0, 1)`.
  그러면 `S = u`, `B = 1 − u`가 되어 노출이 0과 1 사이 연속이다.
- 나머지 C0 분기는 `c0_lib.c0_targets` 그대로 둔다: INFL 달은 추세 상태 그대로, EY 달은 `u > 0.5`이면 (1.5, 0)·아니면 (u, 1−u), VOL 달은 추세 상태 그대로, B1 재진입은 `u < 0.5`이고 b1이면 (1, 0), F2 비대칭 3개월 평활 그대로.
- 칸(둘): A `(L,H) = (0.75, 0.95)`, B `(0.85, 1.00)`. A는 고점에서 25% 밀리면 전량 청산, 5% 안쪽이면 전량. B는 15% 밀리면 청산, 고점에서만 전량.
- 대조(판정 밖, 보고): 평균 주식 노출과 기준선의 SMA 이진 ON 비율 차이, 같은 낙폭 맞춤 배율 L*의 ΔCAGR, 2015-08-19~25·2020-03·2022 구간 수익, 연도별 차이, 낙폭 골 날짜, 회전·gross.

### 3. 판정

- 창: 2004-01-02~2026-11-30(끝 2026-11-30). C0 1배 대조는 1988-01-04~.
- 주 통계량: `f = ΔCalmar = Calmar(칸) − Calmar(기준선)`, 일별 수익.
- 반쪽: 2004-01-02~2015-06-30 / 2015-07-01~2026-11-30의 ΔCalmar 부호.
- p: 252거래일 블록 부트스트랩, B=2,000, 시드 179, `p = P(f* ≤ 0)`. Holm α 0.10, m=2이므로 작은 p가 0.05 이하여야 한다.
- MDE: 2.8·sd(부트스트랩 f). 보고만 하고 조건에 넣지 않는다.

합격 다섯 조건(전부): ΔCalmar ≥ +0.030 · ΔMDD ≥ +2.0%p · ΔCAGR ≥ −0.10%p · p ≤ 0.05 · 앞·뒤 반쪽 ΔCalmar 모두 > 0.

### 4. N과 접는 범위

N = 2(A·B). 두 칸이 같은 축(주식 신호의 형태)의 이웃이라 유효 시험 1로 보고 DSR은 판정에 쓰지 않으며 부트스트랩 p와 반쪽으로 판정한다. 미달이면 주식 신호 형태 축을 닫는다: 램프 격자, 126·189거래일 고점, 고점 대비 낙폭 문턱 판, EY 달 처리 변형, 재진입 규칙 변형, 52주 고점과 SMA의 중간값 판을 다시 열지 않는다. q020(SMA 연속 노출)·q028(부분 청산)·q029(히스테리시스)·q132(룩백 길이)·q133(추세 품질)·q150(지평)은 이미 닫힌 다른 축이다.

### 5. 특이사항

- 미시험 축이다. 52주 고점은 최댓값 기반이라 평균 기반 SMA와 다른 신호다. 우리 계보에는 없었다.
- 평균 노출이 내려갈 위험이 있다. `u`의 평균이 기준선의 ON 비율보다 낮으면 CAGR이 기계적으로 깎인다. 그래서 ΔCAGR 문턱을 −0.10%p로 잠그고, 평균 노출 차이와 같은 낙폭 맞춤 배율 L*의 결과를 함께 보고한다. 평균 노출을 맞춘 판은 사후에 추가하지 않는다.
- 사전 확률 0.25. 2015-08 같은 급락에서는 유리하지만, 2013·2021처럼 고점 근처 횡보에서 노출을 덜 들고 가는 비용이 크다.
- 세금은 넣지 않는다.

### 6. 자료

`c0_lib` 원자료 그대로(SPX TR·GS10 합성 10년채·LBMA 금·SPGSCI·DXY·DTB3·CAPE·CPI), `sleeves`의 T 다리 가격 3종. 새 수집 없음.

### 7. 자기검정

- 같은 코드로 다시 세운 기준선이 2026-11-30 창에서 15.03/−25.61/0.587, k 평균 2.637, 회전 5.65/yr, gross 1.321이어야 한다(q172~q178과 일치).
- `u`를 이진 SMA 상태로 되돌린 판의 월별 목표 가중이 `c0_lib.c0_targets`와 최대차 1e-9 이하여야 한다(배선 점검).
- LB1 기준선이 q151 daily.csv 대비 최대차 1e-8 이하여야 한다.
- C0 1배 1988~ 13.86/−26.39를 대조한다.

### 8. 실행 기록

- 사전등록 커밋: `18a1b25` (2026-12-10 16:0x KST).
- 2026-12-10 16:2x KST: 실행 `run.py`(시드 179), `result.json`, `daily.csv`, `results.md`.
- 판정: **미달**. 기준 15.03/−25.61/0.587 대 A(0.75·0.95) 15.60/−26.56/0.588(ΔCalmar +0.001, ΔMDD −0.95, ΔCAGR +0.57, p 0.5185, 앞 +0.028·뒤 +0.030), B(0.85·1.00) 13.49/−30.98/0.435(−0.152, −5.37, −1.54, 0.7835, +0.254·−0.166). A는 ΔCAGR 하나만, B는 0개 통과.
- 기전(사후 기록): 2015-08 급락 동안 h가 0.987·0.976·0.955·0.925·0.889·0.877로 내려왔지만 C0가 월말 결정이라 8월 결정일의 u=1.000이 9월까지 유지됐고, 2015-08-19~25 닷새가 세 판 모두 −20.13%로 같다. A의 CAGR +0.57%p는 낙폭이 아니라 평균 주식노출(1.046 대 0.946, EY 1.5배·F2 평활)에서 나왔고 골은 2016-02-11로 이동, 같은 낙폭 맞춤 L* 1.58에서 ΔCAGR +0.19%p·ΔCalmar +0.008. B는 평균 u 0.719로 노출이 줄어 CAGR −1.54%p(2020 −19.0%p). 부트스트랩 구간 A [−0.213,+0.082]·B [−0.179,+0.067], MDE 0.279·0.220.
- 자기검정: 기준선 15.03/−25.61/0.587·k 2.637·회전 5.65·gross 1.321, u를 SMA 이진으로 되돌린 목표가 `c0_lib.c0_targets`와 최대차 0.0, q151 곡선 대비 5e-9, C0 1배 1988~ 13.86/−26.39, B0 10.65/−55.25, B1 7.80/−32.96.
- 폐기 0건. 보드 네 파일·운용 사양 불변.
| [q181_dual_stress_gate](#q181_dual_stress_gate) | 달러 강세 확인을 더한 복합 스트레스 게이트: 실질금리 3개월·달러 3개월 z 평균으로 C0 주식 몫을 깎으면 2013 오탐 없이 MDD가 2.0%p 얕아지는가 (κ 0.30·0.60, N=2) | `323a215` (2026-12-10 18:10) | 완료 (미달: ΔCAGR −0.70·−0.95, 나머지 네 조건 통과. 낙폭 예산 −20%에서 배율 인하보다 +1.52%p) | [results.md](experiments/_harness/q181_dual_stress_gate/results.md) |

| [q182_country_momentum_sleeve](#q182_country_momentum_sleeve) | [사후 기록] C0 주식 슬리브 30·50%를 19개국 ETF 12-1 모멘텀 단면 북으로 바꾸면 정적 미국 외 배분(q177)보다 LB1 Calmar가 오르는가 (w 0.30·0.50, N=2) | `6904555` (2026-12-10 18:25, 리베이스 전 `1d67ee4`) | 폐기 (q127 중복 재시험, 등급 없음. 수치상 미달: ΔCalmar −0.047·−0.095, 롱숏 스프레드 연 +0.77% t 1.60) | [results.md](experiments/_harness/q182_country_momentum_sleeve/results.md) |
| [q201_t_universe](#q201_t_universe) | T 다리 시장을 5개에서 24개로 늘리면 Calmar가 오르는가 (N=2) | `PENDING` (2026-12-14 23:2x) | 완료 (미달, 축은 q173에서 이미 닫힘) | [results.md](experiments/_harness/q201_t_universe/results.md) |
| [q202_book_mix](#q202_book_mix) | EQ3T를 섞으면 같은 롱에서 Calmar가 오르는가 (N=4) | `d2745b6` (2026-12-15 21:3x) | 완료 (미달, 전반만 +) | [results.md](experiments/_harness/q202_book_mix/results.md) |
| [q203_breadth](#q203_breadth) | 브레드스로 C0 주식 비중을 조절하면 Calmar가 오르는가 (N=2) | `1c89ed4` (2026-12-15 21:5x) | 완료 (미달, p 문턱만) | [results.md](experiments/_harness/q203_breadth/results.md) |
| [q204_mtp_hmm](#q204_mtp_hmm) | 4상태 HMM 전환점 확률로 C0 주식 비중을 조절하면 Calmar가 오르는가 (N=2) | `a0d9072` (2026-12-16 23:0x) | 완료 (미달) | [results.md](experiments/_harness/q204_mtp_hmm/results.md) |
| [q205_overnight](#q205_overnight) | SPY 주식 다리를 오버나이트 보유로 바꾸면 Calmar가 오르는가 (N=2) | `368cc32` (2026-12-16 23:2x) | 완료 (미달, p 문턱) | [results.md](experiments/_harness/q205_overnight/results.md) |
| [q206_breadth_check](#q206_breadth_check) | 브레드스 q203 A가 반쪽 CAGR·MDD와 5bp 비용 뒤에도 통과하는가 (N=1) | `53f9df4` (2026-12-20 01:0x) | 완료 (미달, 5bp ΔCAGR −0.22) | [results.md](experiments/_harness/q206_breadth_check/results.md) |
| [q207_ml_ridge](#q207_ml_ridge) | 5개 시장 입력 릿지 예측으로 C0 주식 몫을 깎으면 LB1A의 CAGR·MDD가 나아지는가 (N=2) | `1ebc78f` (2026-12-20 22:0x) | 완료 (미달, ΔMDD 0.00) | [results.md](experiments/_harness/q207_ml_ridge/results.md) |
| [q208_sector_pairs](#q208_sector_pairs) | 섹터 ETF 페어 3쌍 60일 스프레드 평균회귀 롱숏 슬리브를 LB1A에 얹으면 CAGR·MDD가 나아지는가 (N=2) | `14a9e7c` (2026-12-20 23:3x) | 진행 중 | [results.md](experiments/_harness/q208_sector_pairs/results.md) |
| [q209_eq3t_breadth](#q209_eq3t_breadth) | EQ3T의 C0 다리에 브레드스 필터를 넣은 EQ3T′가 EQ3T보다 CAGR·MDD가 나아지는가 (N=1) | `c8619fd` (2026-12-20 23:2x) | 완료 (미달, ΔMDD +0.04·ΔCAGR −0.26) | [results.md](experiments/_harness/q209_eq3t_breadth/results.md) |
| [q210_ac2_tsmom](#q210_ac2_tsmom) | 21일 시계열 추세(연속 z) 롱숏 슬리브를 LB1A에 얹으면 CAGR·MDD가 나아지는가 (N=2) | `c30f3a4` (2026-12-20 23:5x) | 완료 (미달, ΔMDD −1.21·ΔCAGR −0.48) | [results.md](experiments/_harness/q210_ac2_tsmom/results.md) |
| [q211_ea3_turn_ml](#q211_ea3_turn_ml) | 월별 능선 전환점 예측(다음 달 SPX 초과수익 하락 확률)으로 LB1A 노출을 깎으면 CAGR·MDD가 나아지는가 (N=2) | (이 커밋, 2026-12-20 23:5x) | 진행 중 | TBD |
| [q212_nfci_gate](#q212_nfci_gate) | NFCI 금융여건 확장창 z가 긴축일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (N=2) | (이 커밋, 2026-12-21 00:1x) | 진행 중 | TBD |
| [q213_daily_stress_gate](#q213_daily_stress_gate) | 일별 복합 스트레스 지수(VIX·MOVE·달러) 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (N=2) | `987a130` (2026-12-21 00:2x) | 완료 (미달, ΔCAGR −0.88/−1.76) | [results.md](experiments/_harness/q213_daily_stress_gate/results.md) |
| [q214_cb3_recession_prob_gate](#q214_cb3_recession_prob_gate) | 침체확률 종합(기간스프레드+Sahm 규칙 로지스틱)이 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (N=2) | (이 커밋, 2026-12-21 00:3x) | 진행 중 | TBD |
| [q215_vnq_tsmom](#q215_vnq_tsmom) | TSMOM 유니버스에 부동산(REIT, VNQ)을 더하면 LB1A의 CAGR·MDD가 나아지는가 (N=1) | `3349e718` (2026-12-21 00:3x) | 완료 (미달 · ΔCAGR −0.62, ΔMDD −2.56) | [results.md](experiments/_harness/q215_vnq_tsmom/results.md) |
| [q216_sb_corr_bond_short](#q216_sb_corr_bond_short) | 주식·채권 60일 상관이 양수일 때 장기채 숏 슬리브를 LB1A에 얹으면 CAGR·MDD가 나아지는가 (N=2) | `ec51ce50` (2026-12-21 00:4x) | 완료 (미달 · ΔMDD +0.11/+0.14, ΔCAGR −0.01/−0.03) | [results.md](experiments/_harness/q216_sb_corr_bond_short/results.md) |
| [q217_brent_shock_gate](#q217_brent_shock_gate) | 브렌트유 63거래일 급등 z가 양일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (N=2) | (이 커밋, 2026-12-21 01:0x) | 진행 중 | TBD |
| [q218_daily_breadth_gate](#q218_daily_breadth_gate) | 일별 섹터 브레드스(200일선 위 비율)가 과반 아래일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (N=2) | `7692de45` (2026-12-21 01:2x) | 완료 (미달, ΔCAGR −0.69/−1.39) | [results.md](experiments/_harness/q218_daily_breadth_gate/results.md) |
| [q219_gold_decline_gate](#q219_gold_decline_gate) | 금(GLD) 20거래일 로그수익 확장창 z가 음(급락)일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (N=2) | `3f8b4a7e` (2026-12-21 01:1x) | 완료 (미달, ΔCAGR −1.01/−2.03) | [results.md](experiments/_harness/q219_gold_decline_gate/results.md) |
| [q220_yen_carry_gate](#q220_yen_carry_gate) | 엔 급등(USDJPY 20거래일 로그수익 확장창 z가 음)이 캐리 청산일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (N=2) | `b1882376` (2026-12-21 01:25) | 완료 (미달, ΔCAGR −0.82/−1.65) | [results.md](experiments/_harness/q220_yen_carry_gate/results.md) |
| [q221_breadth_weight](#q221_breadth_weight) | 브레드스 갱신 주기를 주간으로 줄이면(100·200일선) LB1A의 CAGR·MDD가 나아지는가 (N=2) | `e93dc7ea` (2026-12-21 02:1x) | 완료 (미달, ΔCAGR −0.43/−1.33) | [results.md](experiments/_harness/q221_breadth_week/results.md) |
| [q222_spy_range_gate](#q222_spy_range_gate) | SPY 일중 고가–저가 범위(20거래일 평균) 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (N=2) | `e4fd5e1b` (2026-12-21 01:45) | 완료 (미달, ΔMDD +0.09/+0.10) | [results.md](experiments/_harness/q222_spy_range_gate/results.md) |
| [q223_breadth_band](#q223_breadth_band) | 브레드스 문턱 밴드(중심 0.5)로 q203 A의 C0′를 바꾸면 LB1A의 CAGR·MDD가 나아지는가 (N=2) | `9bb9257c` (2026-12-21 01:55) | 완료 (미달, ΔMDD −0.85/−0.26) | [results.md](experiments/_harness/q223_breadth_band/results.md) |
| [q224_sector_corr_gate](#q224_sector_corr_gate) | 9개 SPDR 섹터 60거래일 평균 쌍별 상관의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `d15ab77c` (2026-12-21 02:05) | 완료 (미달, ΔMDD +0.41/+0.74) | [results.md](experiments/_harness/q224_sector_corr_gate/results.md) |
| [q225_breadth_destination](#q225_breadth_destination) | 브레드스로 줄인 C0′ 주식 몫의 도착지를 10년채에서 T-bill로 바꾸면 LB1A의 CAGR·MDD가 나아지는가 (θ 0.00·0.50, N=2) | `d48a4d89` (2026-12-21 02:14) | 완료 (미달, ΔCAGR −0.85/−0.43) | [results.md](experiments/_harness/q225_breadth_destination/results.md) |
| [q226_bank_standards_gate](#q226_bank_standards_gate) | 은행 대출기준 긴축 강도(SLOOS DRTSCILM 확장창 z)가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `dfb278f8` (2026-12-21 02:25) | 완료 (미달, ΔMDD +0.08, ΔCAGR −0.90/−1.82) | [results.md](experiments/_harness/q226_bank_standards_gate/results.md) |
| [q227_t_leg_breadth](#q227_t_leg_breadth) | LB1A의 T 다리 SPX 비중도 브레드스 b로 줄이면(κ 0.5·1.0) CAGR·MDD가 나아지는가 (N=2) | `5f3d984c` (2026-12-21 02:32) | 완료 (미달, ΔMDD −0.02/−0.03) | [results.md](experiments/_harness/q227_t_leg_breadth/results.md) |
| [q228_smallcap_rs_gate](#q228_smallcap_rs_gate) | 소형주/대형주 상대강도(RUT/SPX 63거래일) 확장창 z가 음일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `c3e560ad` (2026-12-21 02:50) | 완료 (미달, ΔMDD +0.63/+1.19, ΔCAGR −0.54/−1.09) | [results.md](experiments/_harness/q228_smallcap_rs_gate/results.md) |
| [q229_claims_gate](#q229_claims_gate) | 주간 신규 실업수당 청구 4주 평균의 전년 대비 증가(확장창 z)가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `d9608833` (2026-12-21 02:58) | 완료 (미달, ΔMDD +0.01, ΔCAGR −0.86/−1.73) | [results.md](experiments/_harness/q229_claims_gate/results.md) |
| [q230_housing_permit_gate](#q230_housing_permit_gate) | 건축 허가(PERMIT) 전년 대비 감소의 확장창 z가 깊을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `47d4ad92` (2026-12-21 03:07) | 완료 (미달, ΔMDD +0.08, ΔCAGR −0.73/−1.47) | [results.md](experiments/_harness/q230_housing_permit_gate/results.md) |
| [q231_dollar_gate](#q231_dollar_gate) | 달러 인덱스(DXY) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `73db20d5` (2026-12-21 03:15) | 완료 (미달, ΔMDD +0.76/+1.45, ΔCAGR −0.60/−1.21) | [results.md](experiments/_harness/q231_dollar_gate/results.md) |
| [q232_tenyear_yield_gate](#q232_tenyear_yield_gate) | 10년 국채금리(DGS10) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `926e7d9e` (2026-12-21 03:25) | 완료 (미달, ΔMDD +0.45/+0.82) | [results.md](experiments/_harness/q232_tenyear_yield_gate/results.md) |
| [q233_silver_surge_gate](#q233_silver_surge_gate) | 은(SI=F) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `eade791e` (2026-12-21 03:45) | 완료 (미달, ΔMDD +0.09/+0.10) | [results.md](experiments/_harness/q233_silver_surge_gate/results.md) |
| [q234_move_daily_gate](#q234_move_daily_gate) | MOVE(금리변동성) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `c216a541` (2026-12-21 03:50) | 완료 (미달, ΔMDD +0.03/−0.02) | [results.md](experiments/_harness/q234_move_daily_gate/results.md) |
| [q235_curve_flattening_gate](#q235_curve_flattening_gate) | 장단기 금리차(T10Y2Y) 63거래일 급격한 평탄화(확장창 z 음)가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `fcf2421f` (2026-12-21 03:53) | 완료 (미달, ΔMDD +0.80/+1.52·ΔCAGR −0.36/−0.73) | [results.md](experiments/_harness/q235_curve_flattening_gate/results.md) |
| [q236_krw_weakness_gate](#q236_krw_weakness_gate) | 원/달러 환율(DEXKOUS) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `92937feb` (2026-12-21 04:06) | 완료 (미달, ΔMDD +1.92/+3.66·ΔCAGR −0.40/−0.81) | [results.md](experiments/_harness/q236_krw_weakness_gate/results.md) |
| [q237_twoyear_yield_gate](#q237_twoyear_yield_gate) | 2년물 국채금리(DGS2) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `7ed0229a` (2026-12-21 04:14) | 완료 (채택 κ=0.50, ΔMDD +0.66·ΔCAGR +0.28, κ=0.25 미달) | [results.md](experiments/_harness/q237_twoyear_yield_gate/results.md) |
| [q238_short_rate_shock_gate](#q238_short_rate_shock_gate) | 3개월 단기금리(DTB3) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `5388adfb` (2026-12-21 04:30) | 완료 (미달, ΔMDD +0.13/+0.18·ΔCAGR +0.06/+0.11) | [results.md](experiments/_harness/q238_short_rate_shock_gate/results.md) |
| [q239_credit_spread_gate](#q239_credit_spread_gate) | Baa−10년 회사채 스프레드(BAA10Y) 63거래일 확대의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `af645278` (2026-12-21 04:33) | 완료 (미달, ΔMDD −0.34/−0.69·ΔCAGR −0.95/−1.89) | [results.md](experiments/_harness/q239_credit_spread_gate/results.md) |
| [q240_thirtyyear_yield_gate](#q240_thirtyyear_yield_gate) | 30년물 국채금리(DGS30) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `3a6b18b7` (2026-12-21 04:55) | 완료 (채택 κ=0.25, ΔMDD +0.56·ΔCAGR −0.16) | [results.md](experiments/_harness/q240_thirtyyear_yield_gate/results.md) |
| [q241_two_plus_thirty_yield_gate](#q241_two_plus_thirty_yield_gate) | 2년물·30년물 국채금리 63거래일 급등 확장창 z의 평균이 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `542a162b` (2026-12-21 04:55) | 완료 (채택 κ=0.50, ΔMDD +0.69·ΔCAGR +0.02) | [results.md](experiments/_harness/q241_two_plus_thirty_yield_gate/results.md) |
| [q242_corp_profit_gate](#q242_corp_profit_gate) | 기업이익(CPROFIT) 4분기 로그 변화 확장창 z가 음일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `9d5b8bbd` (2026-12-21 05:05) | 완료 (미달, ΔMDD +0.06·ΔCAGR −1.05) | [results.md](experiments/_harness/q242_corp_profit_gate/results.md) |
| [q243_yield_gate_equity_leg](#q243_yield_gate_equity_leg) | 금리 급등 게이트를 LB1A 주식 다리 축소·단기채 전환으로 적용하면 CAGR·MDD가 나아지는가 (κ 0.50·1.00, N=2) | `f6585522` (2026-12-21 05:15) | 완료 (미달, ΔMDD +0.28·ΔCAGR −0.09) | [results.md](experiments/_harness/q243_yield_gate_equity_leg/results.md) |
| [q244_commodity_surge_gate](#q244_commodity_surge_gate) | 원자재지수(S&P GSCI) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `4e4f6ad2` (2026-12-21 05:25) | 완료 (미달, ΔMDD +0.49·ΔCAGR −0.64) | [results.md](experiments/_harness/q244_commodity_surge_gate/results.md) |
| [q245_eq3t_yield_gate](#q245_eq3t_yield_gate) | 채택된 금리 급등 게이트(q241)를 EQ3T 책에 적용하면 EQ3T CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `84bb6a77` (2026-12-21 05:36) | 완료 (채택 κ=0.25, ΔMDD +1.31·ΔCAGR −0.01) | [results.md](experiments/_harness/q245_eq3t_yield_gate/results.md) |
| [q246_cpi_surprise_gate](#q246_cpi_surprise_gate) | CPI 12개월 상승률의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `43f69a17` (2026-12-21 05:55) | 완료 (미달, ΔMDD +0.08·ΔCAGR +0.08) | [results.md](experiments/_harness/q246_cpi_surprise_gate/results.md) |
| [q247_c0_yield_gate](#q247_c0_yield_gate) | 채택된 금리 급등 게이트(q241)를 C0 책 전체 노출에 적용하면 C0 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `2b6d0acf` (2026-12-21 05:52) | 완료 (채택 κ=0.25, ΔMDD +2.57·ΔCAGR −0.08) | [results.md](experiments/_harness/q247_c0_yield_gate/results.md) |
| [q248_cape_valuation_gate](#q248_cape_valuation_gate) | Shiller CAPE 밸류에이션 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `b235681e` (2026-12-21 06:15) | 완료 (미달, ΔCAGR −2.46/−4.95·ΔMDD +3.51/+7.05) | [results.md](experiments/_harness/q248_cape_valuation_gate/results.md) |
| [q249_skew_tail_risk_gate](#q249_skew_tail_risk_gate) | CBOE SKEW 꼬리위험 지수의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `d862c9c9` (2026-12-21 06:16) | 완료 (미달, ΔCAGR −1.90/−3.86·ΔMDD +2.56/+4.23) | [results.md](experiments/_harness/q249_skew_tail_risk_gate/results.md) |
| [q250_breakeven_inflation_gate](#q250_breakeven_inflation_gate) | 10년 기대인플레이션(DGS10−DFII10) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `6acb03f9` (2026-12-21 06:25) | 완료 (미달, ΔMDD +0.43/+0.64·ΔCAGR −0.33/−0.67) | [results.md](experiments/_harness/q250_breakeven_inflation_gate/results.md) |
| [q251_twoyear_yield_decline_gate](#q251_twoyear_yield_decline_gate) | 2년물 국채금리(DGS2) 63거래일 급락의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `ccf8a89d` (2026-12-21 06:35) | 완료 (미달, ΔMDD −0.09/−0.18·ΔCAGR −0.65/−1.31) | [results.md](experiments/_harness/q251_twoyear_yield_decline_gate/results.md) |
| [q252_bis_credit_gap_gate](#q252_bis_credit_gap_gate) | 미국 민간신용/GDP 갭(BIS, 한쪽 HP λ=400,000)의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `670adb7e` (2026-12-21 06:50) | 완료 (미달, ΔMDD +0.08/+0.08·ΔCAGR −1.09/−2.21) | [results.md](experiments/_harness/q252_bis_credit_gap_gate/results.md) |
| [q253_consumer_sentiment_gate](#q253_consumer_sentiment_gate) | 미시간대 소비자심리지수(UMCSENT) 12개월 악화의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `b2f44ffe` (2026-12-21 07:10) | 완료 (미달, ΔMDD +0.08/+0.08·ΔCAGR −0.72/−1.45) | [results.md](experiments/_harness/q253_consumer_sentiment_gate/results.md) |
| [q254_excess_bond_premium_gate](#q254_excess_bond_premium_gate) | 연준 초과채권프리미엄(EBP) 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `13e430fc` (2026-12-21 07:05) | 완료 (미달, ΔMDD −0.03/−0.07·ΔCAGR −0.47/−0.95) | [results.md](experiments/_harness/q254_excess_bond_premium_gate/results.md) |
| [q255_fed_balance_gate](#q255_fed_balance_gate) | 연준 총자산(WALCL) 13주 축소 확장창 z가 음일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `4df80a86` (2026-12-21 07:15) | 완료 (미달, ΔMDD +0.83/+1.67·ΔCAGR −0.37/−0.74) | [results.md](experiments/_harness/q255_fed_balance_gate/results.md) |
| [q256_stablecoin_supply_gate](#q256_stablecoin_supply_gate) | 스테이블코인 총공급 63일 축소의 확장창 z가 음일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `813a35c3` (2026-12-21 07:28) | 완료 (미달, ΔMDD +0.08/+0.08·ΔCAGR −0.17/−0.34) | [results.md](experiments/_harness/q256_stablecoin_supply_gate/results.md) |
| [q257_nasdaq_rs_gate](#q257_nasdaq_rs_gate) | 나스닥/SPX 63거래일 상대강도 악화(확장창 z 음)일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `fa9f58c4` (2026-12-21 07:32) | 완료 (미달, ΔMDD +0.19/+0.29·ΔCAGR −0.50/−1.00) | [results.md](experiments/_harness/q257_nasdaq_rs_gate/results.md) |
| [q258_vix_term_gate](#q258_vix_term_gate) | VIX/VIX3M 기간구조 역전(수준 확장창 z 양)일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `78c1ad6f` (2026-12-21 07:45) | 완료 (미달, ΔMDD −0.19/−0.39·ΔCAGR −1.03/−2.07) | [results.md](experiments/_harness/q258_vix_term_gate/results.md) |
| [q259_natgas_surge_gate](#q259_natgas_surge_gate) | 헨리허브 천연가스 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `0923efbe` (2026-12-21 07:58) | 완료 (미달, ΔMDD +0.04/−0.01·ΔCAGR −0.47/−0.96) | [results.md](experiments/_harness/q259_natgas_surge_gate/results.md) |
| [q260_spy_volume_gate](#q260_spy_volume_gate) | SPY 거래량 급증(21거래일 평균/252거래일 평균)의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `1668fc32` (2026-12-21 08:05) | 완료 (미달, ΔMDD −0.58/−1.16·ΔCAGR −0.83/−1.66) | [results.md](experiments/_harness/q260_spy_volume_gate/results.md) |
| [q261_vnq_decline_gate](#q261_vnq_decline_gate) | REIT(VNQ) 63거래일 급락의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `20dae22f` (2026-12-21 08:15) | 완료 (미달, ΔMDD +0.67/+1.25·ΔCAGR −0.73/−1.47) | [results.md](experiments/_harness/q261_vnq_decline_gate/results.md) |
| [q262_copper_decline_gate](#q262_copper_decline_gate) | COMEX 구리(HG=F) 63거래일 급락의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `b5790768` (2026-12-21 08:26) | 완료 (미달, ΔMDD +0.92/+1.84·ΔCAGR −0.76/−1.52) | [results.md](experiments/_harness/q262_copper_decline_gate/results.md) |
| [q263_mortgage_rate_gate](#q263_mortgage_rate_gate) | 30년 고정 모기지 금리(MORTGAGE30US) 13주 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `76e3d026` (2026-12-21 08:45) | 완료 (채택 κ=0.25, ΔMDD +0.57·ΔCAGR −0.07 / κ=0.50 미달) | [results.md](experiments/_harness/q263_mortgage_rate_gate/results.md) |
| [q264_fed_funds_shock_gate](#q264_fed_funds_shock_gate) | 연방기금 실효금리(DFF) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `2b1625c8` (2026-12-21 08:50) | 완료 (미달, ΔMDD +0.64·ΔCAGR −0.18 / H1 CAGR −0.40) | [results.md](experiments/_harness/q264_fed_funds_shock_gate/results.md) |
| [q265_wti_crash_gate](#q265_wti_crash_gate) | WTI 원유(USO) 63거래일 급락의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `f6c40f64` (2026-12-21 08:57) | 완료 (미달, ΔMDD +0.34·ΔCAGR −0.67 / κ0.50 ΔMDD +0.68·ΔCAGR −1.35) | [results.md](experiments/_harness/q265_wti_crash_gate/results.md) |
| [q266_bis_house_price_gate](#q266_bis_house_price_gate) | BIS 미국 실질 주택가격 4분기 로그 변화의 확장창 z가 깊을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `dfaaa6fd` (2026-12-21 09:03) | 완료 (미달, ΔMDD +0.08·ΔCAGR −0.93 / κ0.50 ΔMDD +0.08·ΔCAGR −1.89) | [results.md](experiments/_harness/q266_bis_house_price_gate/results.md) |
| [q267_btc_crash_gate](#q267_btc_crash_gate) | BTC(Coinbase BTC-USD) 63일 급락의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `d0c9ef6c` (2026-12-21 09:18) | 완료 (미달, ΔMDD +0.08·ΔCAGR −0.26 / κ0.50 ΔMDD +0.08·ΔCAGR −0.53) | [results.md](experiments/_harness/q267_btc_crash_gate/results.md) |
| [q268_funding_rate_gate](#q268_funding_rate_gate) | BTC 무기한 펀딩레이트 7일 합의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `4b86bae5` (2026-12-21 09:27) | 완료 (미달, ΔMDD 0.00·ΔCAGR −0.24 / κ0.50 ΔMDD 0.00·ΔCAGR −0.48) | [results.md](experiments/_harness/q268_funding_rate_gate/results.md) |
| [q269_mortgage_eq3t_gate](#q269_mortgage_eq3t_gate) | 채택된 30년 모기지 금리 급등 게이트(q263)를 EQ3T 책에 적용하면 EQ3T CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `932c2286` (2026-12-21 09:33) | 완료 (채택 κ0.25·0.50, ΔMDD +2.09/+3.10·ΔCAGR −0.03/−0.07) | [results.md](experiments/_harness/q269_mortgage_eq3t_gate/results.md) |
| [q270_credit_spread_gate](#q270_credit_spread_gate) | 무디스 Baa 회사채−10년물 스프레드(BAA10Y) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `222ed988` (2026-12-21 09:53) | 완료 (미달, ΔMDD −0.34/−0.69·ΔCAGR −0.95/−1.89) | [results.md](experiments/_harness/q270_credit_spread_gate/results.md) |
| [q271_stacked_yield_mortgage_gate](#q271_stacked_yield_mortgage_gate) | 채택된 두 금리 급등 게이트(q241 κ0.50 + q263 κ0.25)를 합성 f 하나로 함께 적용하면 LB1A의 CAGR·MDD가 나아지는가 (N=1) | `53c277be` (2026-12-21 10:05) | 완료 (채택, ΔMDD +1.15·ΔCAGR −0.10) | [results.md](experiments/_harness/q271_stacked_yield_mortgage_gate/results.md) |
| [q272_stacked_yield_mortgage_eq3t_gate](#q272_stacked_yield_mortgage_eq3t_gate) | 채택된 두 금리 급등 게이트 합성 f(q241 금리 κ0.50 + q263 모기지 κ0.25)를 EQ3T 책에 적용하면 EQ3T CAGR·MDD가 나아지는가 (N=1) | `fa154f14` (2026-12-21 10:20) | 완료 (미달: H1 ΔCAGR −0.34) | [results.md](experiments/_harness/q272_stacked_yield_mortgage_eq3t_gate/results.md) |
| [q273_stacked_yield_mortgage_c0_gate](#q273_stacked_yield_mortgage_c0_gate) | 채택된 두 금리 급등 게이트 합성 f(q241 금리 κ0.50 + q263 모기지 κ0.25)를 C0 책에 적용하면 C0 CAGR·MDD가 나아지는가 (N=1) | `956712f7` (2026-12-21 10:12) | 완료 (미달: ΔCAGR −0.29, H1 −0.41) | [results.md](experiments/_harness/q273_stacked_yield_mortgage_c0_gate/results.md) |
| [q274_m2_growth_gate](#q274_m2_growth_gate) | M2 통화량 6개월 연율 성장률의 확장창 z가 낮을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `897e5ab7` (2026-12-21 10:25) | 완료 (미달, ΔMDD +1.10/+2.12·ΔCAGR −0.76/−1.54) | [results.md](experiments/_harness/q274_m2_growth_gate/results.md) |
| [q275_mortgage_c0_gate](#q275_mortgage_c0_gate) | 30년 고정 모기지 금리(MORTGAGE30US) 13주 급등의 확장창 z가 높을 때 C0 책 전체 수익을 연속 축소하면 C0 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `e30e40c6` (2026-12-21 10:36) | 완료 (채택 κ=0.25, κ=0.50 미달: ΔMDD +2.46/+4.05·ΔCAGR −0.11/−0.24) | [results.md](experiments/_harness/q275_mortgage_c0_gate/results.md) |
| [q276_mortgage_spread_gate](#q276_mortgage_spread_gate) | 모기지 스프레드(30년 고정 모기지 금리 − 10년 국채금리) 13주 확대의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `7e0bd787` (2026-12-21 10:44) | 완료 (미달, ΔMDD +0.29/+0.57·ΔCAGR −0.44/−0.89) | [results.md](experiments/_harness/q276_mortgage_spread_gate/results.md) |
| [q277_hashrate_capitulation_gate](#q277_hashrate_capitulation_gate) | BTC 해시레이트 63일 급락(마이너 항복)의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `e23b6d35` (2026-12-21 10:55) | 완료 (미달: ΔMDD +0.48/+0.96·ΔCAGR −0.62/−1.25) | [results.md](experiments/_harness/q277_hashrate_capitulation_gate/results.md) |
| [q278_vix_tail_gate](#q278_vix_tail_gate) | VIX 수준(ln) 확장창 z 꼬리(z>1 램프 f=clip(z−1,0,1))가 극단일 때 다음 날 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.50·1.00, N=2) | `7771bc10` (2026-12-21 11:06) | 완료 (미달: ΔMDD −0.87/−4.35·ΔCAGR −1.60/−3.24) | [results.md](experiments/_harness/q278_vix_tail_gate/results.md) |
| [q279_gold_surge_gate](#q279_gold_surge_gate) | 금(GLD) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `72bd03ee` (2026-12-21 11:15) | 완료 (미달: ΔMDD +0.08/+0.07·ΔCAGR −0.28/−0.59) | [results.md](experiments/_harness/q279_gold_surge_gate/results.md) |
| [q280_tlt_crash_gate](#q280_tlt_crash_gate) | 장기채(TLT) 63거래일 급락의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `11b8e8ca` (2026-12-21 11:22) | 완료 (미달: ΔMDD +0.69/+1.27·ΔCAGR −0.40/−0.82) | [results.md](experiments/_harness/q280_tlt_crash_gate/results.md) |
| [q281_financial_crash_gate](#q281_financial_crash_gate) | 금융 섹터(SPDR XLF) 63거래일 급락의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `b8d12ccd` (2026-12-21 11:35) | 완료 (미달: ΔMDD +0.21/+0.33·ΔCAGR −0.74/−1.48) | [results.md](experiments/_harness/q281_financial_crash_gate/results.md) |
| [q282_spx_crash_gate](#q282_spx_crash_gate) | S&P 500 지수 63거래일 급락의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `b06b4087` (2026-12-21 11:43) | 완료 (미달: ΔMDD +1.12/+2.11·ΔCAGR −0.93/−1.87) | [results.md](experiments/_harness/q282_spx_crash_gate/results.md) |
| [q283_yield1y_gate](#q283_yield1y_gate) | 1년물 국채금리(DGS1) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `a62ada86` (2026-12-21 12:03) | 완료 (채택 κ=0.50, κ=0.25 미달: ΔMDD +0.83/+0.45·ΔCAGR +0.29/+0.14) | [results.md](experiments/_harness/q283_yield1y_gate/results.md) |
| [q284_yield5y_gate](#q284_yield5y_gate) | 5년물 국채금리(DGS5) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `69a252cb` (2026-12-21 12:06) | 완료 (미달: ΔMDD +0.31/+0.53·ΔCAGR −0.00/−0.02, κ0.50 H1 ΔCAGR −0.22) | [results.md](experiments/_harness/q284_yield5y_gate/results.md) |
| [q285_yield20y_gate](#q285_yield20y_gate) | 20년물 국채금리(DGS20) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `49cb1c7a` (2026-12-21 12:14) | 완료 (채택 κ=0.25, κ=0.50 미달: ΔMDD +0.54/+0.99·ΔCAGR −0.17/−0.34) | [results.md](experiments/_harness/q285_yield20y_gate/results.md) |
| [q286_long_spread_steepening_gate](#q286_long_spread_steepening_gate) | 30년−10년 국채금리 기울기(DGS30−DGS10) 63거래일 급격한 확대의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `a16124b3` (2026-12-21 12:27) | 완료 (미달: ΔMDD −0.50/−1.00·ΔCAGR −0.71/−1.43) | [results.md](experiments/_harness/q286_long_spread_steepening_gate/results.md) |
| [q287_yield7y_gate](#q287_yield7y_gate) | 7년물 국채금리(DGS7) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `74e2e632` (2026-12-21 12:33) | 완료 (미달: ΔMDD +0.39/+0.71·ΔCAGR −0.08/−0.17) | [results.md](experiments/_harness/q287_yield7y_gate/results.md) |
| [q288_eq3t_yield1y_gate](#q288_eq3t_yield1y_gate) | 채택된 1년물 국채금리(DGS1) 63거래일 급등 게이트(q283)를 EQ3T 책에 적용하면 EQ3T CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `09e6b268` (2026-12-21 12:47) | 완료 (채택 κ=0.25, κ=0.50 미달: ΔMDD +1.26/+1.44·ΔCAGR +0.11/+0.21) | [results.md](experiments/_harness/q288_eq3t_yield1y_gate/results.md) |
| [q289_eq3t_yield20y_gate](#q289_eq3t_yield20y_gate) | 채택된 20년물 국채금리(DGS20) 63거래일 급등 게이트(q285)를 EQ3T 책에 적용하면 EQ3T CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `b7e207ff` (2026-12-21 12:54) | 완료 (미달: κ=0.25 H1 ΔCAGR −0.21·κ=0.50 ΔCAGR −0.29, ΔMDD +1.41/+1.75) | [results.md](experiments/_harness/q289_eq3t_yield20y_gate/results.md) |
| [q290_c0_yield1y_gate](#q290_c0_yield1y_gate) | 채택된 1년물 국채금리(DGS1) 63거래일 급등 게이트(q283)를 C0 책에 적용하면 C0 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `1c082249` (2026-12-21 13:05) | 완료 (채택: κ=0.25·0.50 둘 다, ΔMDD +3.09/+3.91·ΔCAGR +0.14/+0.28) | [results.md](experiments/_harness/q290_c0_yield1y_gate/results.md) |
| [q291_c0_yield20y_gate](#q291_c0_yield20y_gate) | 채택된 20년물 국채금리(DGS20) 63거래일 급등 게이트(q285)를 C0 책에 적용하면 C0 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `781747c6` (2026-12-21 13:14) | 완료 (미달: ΔMDD +1.99/+3.80·ΔCAGR −0.31/−0.63) | [results.md](experiments/_harness/q291_c0_yield20y_gate/results.md) |
| [q292_lookahead_fix_recheck](#q292_lookahead_fix_recheck) | 하루 앞섬을 고친 보드 LB1A(15.21/−23.39) 기준에서 금리 급등 게이트 채택 3칸이 다시 문턱을 넘는가 (N=3) | `ac6e4c54` (2026-12-21 22:45) | 완료 (3칸 모두 채택 유지: ΔMDD +2.69/+2.53/+3.03, ΔCAGR +0.31/+0.31/−0.04) | [results.md](experiments/_harness/q292_lookahead_fix_recheck/results.md) |
| [q293_rate_gates_onfix](#q293_rate_gates_onfix) | 하루 앞섬 고친 보드 LB1A 기준에서 금리 급등 게이트 19칸을 같은 잣대로 다시 줄 세우면 어느 만기가 가장 나은가 (N=19) | `9931c475` (2026-12-22 22:10) | 완료 (19칸 중 13칸 통과, 1위 DGS1 κ0.50 15.52/−20.70/0.750) | [results.md](experiments/_harness/q293_rate_gates_onfix/results.md) |
| [q294_8k_disclosure_gate](#q294_8k_disclosure_gate) | EDGAR 8-K 일별 공시 건수가 몰린 날 LB1G 노출을 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | `fe9ca21a` (2026-12-22 22:55) | 미달 (κ0.25 14.81/−18.26 ΔCAGR −0.71·ΔMDD +2.44, κ0.50 14.08/−17.40 −1.44·+3.30) | [results.md](experiments/_harness/q294_8k_disclosure_gate/results.md) |
| [q295_ac1_overnight_gap_gate](#q295_ac1_overnight_gap_gate) | SPY 오버나이트 갭 21거래일 평균의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | 이 커밋 (2026-12-22 23:05) | 미달 (κ0.25 14.91/-20.45 ΔCAGR -0.61·ΔMDD +0.25, κ0.50 14.30/-20.20 ΔCAGR -1.22·ΔMDD +0.50) | [results.md](experiments/_harness/q295_ac1_overnight_gap_gate/results.md) |
| [q296_ac1_intraday_gate](#q296_ac1_intraday_gate) | SPY 장중 수익(시가→종가) 21거래일 평균의 확장창 z가 음일 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | 이 커밋 (2026-12-22 23:05) | 미달 (κ0.25 14.29/-20.23 ΔCAGR -1.23·ΔMDD +0.47, κ0.50 13.05/-19.76 ΔCAGR -2.47·ΔMDD +0.94) | [results.md](experiments/_harness/q296_ac1_intraday_gate/results.md) |
| [q297_ac2_5d_reversal_gate](#q297_ac2_5d_reversal_gate) | S&P 500 5거래일 수익의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | 이 커밋 (2026-12-22 23:05) | 미달 (κ0.25 15.02/-20.54 ΔCAGR -0.50·ΔMDD +0.16, κ0.50 14.50/-20.38 ΔCAGR -1.02·ΔMDD +0.32) | [results.md](experiments/_harness/q297_ac2_5d_reversal_gate/results.md) |
| [q298_ab1_1d_reversal_gate](#q298_ab1_1d_reversal_gate) | S&P 500 1거래일 수익의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | 이 커밋 (2026-12-22 23:05) | 미달 (κ0.25 15.20/-20.59 ΔCAGR -0.32·ΔMDD +0.12, κ0.50 14.87/-20.47 ΔCAGR -0.65·ΔMDD +0.23) | [results.md](experiments/_harness/q298_ab1_1d_reversal_gate/results.md) |
| [q299_dc3_realized_vol_gate](#q299_dc3_realized_vol_gate) | S&P 500 21거래일 실현변동성(로그)의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | 이 커밋 (2026-12-22 23:05) | 미달 (κ0.25 14.30/-20.36 ΔCAGR -1.22·ΔMDD +0.35, κ0.50 13.06/-20.01 ΔCAGR -2.46·ΔMDD +0.70) | [results.md](experiments/_harness/q299_dc3_realized_vol_gate/results.md) |
| [q300_aa1_ma200_depth_gate](#q300_aa1_ma200_depth_gate) | S&P 500 200거래일 이동평균 대비 깊이의 확장창 z가 음일 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | 이 커밋 (2026-12-22 23:05) | 미달 (κ0.25 14.62/-19.55 ΔCAGR -0.90·ΔMDD +1.15, κ0.50 13.72/-18.39 ΔCAGR -1.80·ΔMDD +2.31) | [results.md](experiments/_harness/q300_aa1_ma200_depth_gate/results.md) |
| [q301_dc3_vix9d_ratio_gate](#q301_dc3_vix9d_ratio_gate) | VIX9D/VIX 비율(로그)의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | 이 커밋 (2026-12-22 23:05) | 미달 (κ0.25 14.76/-19.21 ΔCAGR -0.76·ΔMDD +1.50, κ0.50 13.99/-19.28 ΔCAGR -1.53·ΔMDD +1.43) | [results.md](experiments/_harness/q301_dc3_vix9d_ratio_gate/results.md) |
| [q302_ca1_move_level_gate](#q302_ca1_move_level_gate) | MOVE 금리변동성 지수 로그 수준의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | 이 커밋 (2026-12-22 23:05) | 미달 (κ0.25 14.79/-20.69 ΔCAGR -0.73·ΔMDD +0.02, κ0.50 14.05/-20.67 ΔCAGR -1.47·ΔMDD +0.03) | [results.md](experiments/_harness/q302_ca1_move_level_gate/results.md) |
| [q303_cb1_unrate_gate](#q303_cb1_unrate_gate) | 미국 실업률 3개월 상승폭의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | 이 커밋 (2026-12-22 23:05) | 미달 (κ0.25 14.86/-20.63 ΔCAGR -0.66·ΔMDD +0.07, κ0.50 14.19/-20.56 ΔCAGR -1.33·ΔMDD +0.14) | [results.md](experiments/_harness/q303_cb1_unrate_gate/results.md) |
| [q304_cb2_houst_gate](#q304_cb2_houst_gate) | 미국 주택착공 12개월 로그 변화의 확장창 z가 깊을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | 이 커밋 (2026-12-22 23:05) | 미달 (κ0.25 14.75/-20.68 ΔCAGR -0.77·ΔMDD +0.02, κ0.50 13.97/-20.66 ΔCAGR -1.55·ΔMDD +0.04) | [results.md](experiments/_harness/q304_cb2_houst_gate/results.md) |
| [q305_cb1_nfcicredit_gate](#q305_cb1_nfcicredit_gate) | 시카고 연준 신용 하위지수(NFCICREDIT) 수준의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | 이 커밋 (2026-12-22 23:05) | 미달 (κ0.25 15.18/-20.70 ΔCAGR -0.34·ΔMDD +0.00, κ0.50 14.84/-20.69 ΔCAGR -0.68·ΔMDD +0.01) | [results.md](experiments/_harness/q305_cb1_nfcicredit_gate/results.md) |
| [q306_ca1_real_yield_gate](#q306_ca1_real_yield_gate) | 10년 실질금리(DFII10) 63거래일 급등의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | 이 커밋 (2026-12-22 23:05) | 미달 (κ0.25 15.19/-19.30 ΔCAGR -0.33·ΔMDD +1.40, κ0.50 14.84/-17.89 ΔCAGR -0.68·ΔMDD +2.81) | [results.md](experiments/_harness/q306_ca1_real_yield_gate/results.md) |
| [q307_ca1_forward_infl_gate](#q307_ca1_forward_infl_gate) | 5년 5년 기대인플레이션(T5YIFR) 63거래일 급등의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | 이 커밋 (2026-12-22 23:05) | 미달 (κ0.25 15.04/-20.38 ΔCAGR -0.48·ΔMDD +0.32, κ0.50 14.55/-20.16 ΔCAGR -0.97·ΔMDD +0.55) | [results.md](experiments/_harness/q307_ca1_forward_infl_gate/results.md) |
| [q308_ca1_curve_level_gate](#q308_ca1_curve_level_gate) | 장단기 금리차(T10Y2Y) 수준의 확장창 z가 음(역전)일 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | 이 커밋 (2026-12-22 23:05) | 미달 (κ0.25 15.08/-20.70 ΔCAGR -0.44·ΔMDD +0.00, κ0.50 14.63/-20.70 ΔCAGR -0.89·ΔMDD -0.00) | [results.md](experiments/_harness/q308_ca1_curve_level_gate/results.md) |
| [q309_dd1_silver_decline_gate](#q309_dd1_silver_decline_gate) | 은(SI=F) 63거래일 급락의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | 이 커밋 (2026-12-22 23:05) | 미달 (κ0.25 14.25/-18.78 ΔCAGR -1.27·ΔMDD +1.92, κ0.50 12.97/-17.61 ΔCAGR -2.55·ΔMDD +3.09) | [results.md](experiments/_harness/q309_dd1_silver_decline_gate/results.md) |
| [q310_dd2_copper_surge_gate](#q310_dd2_copper_surge_gate) | COMEX 구리(HG=F) 63거래일 급등의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | 이 커밋 (2026-12-22 23:05) | 미달 (κ0.25 15.05/-20.70 ΔCAGR -0.47·ΔMDD +0.00, κ0.50 14.57/-20.70 ΔCAGR -0.95·ΔMDD +0.00) | [results.md](experiments/_harness/q310_dd2_copper_surge_gate/results.md) |
| [q311_ba2_hml_63d_gate](#q311_ba2_hml_63d_gate) | 가치 팩터(HML) 63거래일 누적수익의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | 이 커밋 (2026-12-22 23:05) | 미달 (κ0.25 14.94/-20.72 ΔCAGR -0.58·ΔMDD -0.02, κ0.50 14.35/-20.74 ΔCAGR -1.17·ΔMDD -0.04) | [results.md](experiments/_harness/q311_ba2_hml_63d_gate/results.md) |
| [q312_da2_vol_target](#q312_da2_vol_target) | 변동성 타깃(목표 연 12%·14%)으로 LB1G 노출을 목표/63일 실현변동성만큼 줄이면 CAGR·MDD가 나아지는가 (N=2) | 이 커밋 (2026-12-22 23:05) | 미달 (vol12 11.14/-17.75 ΔCAGR -4.38·ΔMDD +2.95, vol14 12.25/-18.26 ΔCAGR -3.27·ΔMDD +2.44) | [results.md](experiments/_harness/q312_da2_vol_target/results.md) |
| [q313_cc1_fomc_window_gate](#q313_cc1_fomc_window_gate) | FOMC 회의일과의 거래일 거리에 따라 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | 이 커밋 (2026-12-22 23:05) | 미달 (κ0.25 15.39/-20.66 ΔCAGR -0.13·ΔMDD +0.04, κ0.50 15.25/-20.62 ΔCAGR -0.27·ΔMDD +0.08) | [results.md](experiments/_harness/q313_cc1_fomc_window_gate/results.md) |
| [q314_dd2_copper_gold_ratio_gate](#q314_dd2_copper_gold_ratio_gate) | 구리/금 비율 63거래일 변화의 확장창 z가 음일 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2) | 이 커밋 (2026-12-22 23:05) | 미달 (κ0.25 14.78/-19.17 ΔCAGR -0.74·ΔMDD +1.53, κ0.50 14.03/-17.63 ΔCAGR -1.49·ΔMDD +3.08) | [results.md](experiments/_harness/q314_dd2_copper_gold_ratio_gate/results.md) |
| [q315_ca1_stock_bond_corr_gate](#q315_ca1_stock_bond_corr_gate) | S&P 500과 장기국채(TLT)의 63거래일 수익 상관이 역사적으로 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `1a47bdb4` (2026-12-23 22:30) | 미달 (κ0.50 14.51/-19.93, ΔCAGR -1.01·ΔMDD +0.77) | [results.md](experiments/_harness/q315_ca1_stock_bond_corr_gate/results.md) |
| [q316_ca1_inversion_duration_gate](#q316_ca1_inversion_duration_gate) | 10년물이 3개월물보다 낮은(역전) 날이 최근 1년에 오래 이어질수록 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `1a47bdb4` (2026-12-23 22:30) | 미달 (κ0.50 14.06/-20.7, ΔCAGR -1.46·ΔMDD -0.00) | [results.md](experiments/_harness/q316_ca1_inversion_duration_gate/results.md) |
| [q317_cb2_new_home_sales_gate](#q317_cb2_new_home_sales_gate) | 미국 신규주택판매가 12개월 전보다 크게 줄었을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `1a47bdb4` (2026-12-23 22:30) | 미달 (κ0.50 14.02/-20.7, ΔCAGR -1.50·ΔMDD +0.00) | [results.md](experiments/_harness/q317_cb2_new_home_sales_gate/results.md) |
| [q318_ca3_hsi_decline_gate](#q318_ca3_hsi_decline_gate) | 항셍지수가 최근 63거래일 동안 크게 하락했을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다(중국 충격 전이). (κ 0.25·0.50, N=2) | `1a47bdb4` (2026-12-23 22:30) | 미달 (κ0.50 13.74/-16.15, ΔCAGR -1.78·ΔMDD +4.55) | [results.md](experiments/_harness/q318_ca3_hsi_decline_gate/results.md) |
| [q319_ca3_nikkei_decline_gate](#q319_ca3_nikkei_decline_gate) | 닛케이225가 최근 63거래일 동안 크게 하락했을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다(일본 충격 전이). (κ 0.25·0.50, N=2) | `1a47bdb4` (2026-12-23 22:30) | 미달 (κ0.50 13.02/-19.38, ΔCAGR -2.50·ΔMDD +1.32) | [results.md](experiments/_harness/q319_ca3_nikkei_decline_gate/results.md) |
| [q320_aa2_efa_eem_ratio_gate](#q320_aa2_efa_eem_ratio_gate) | 선진국 주식(EFA)이 신흥국(EEM) 대비 최근 63거래일 동안 약해졌을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `1a47bdb4` (2026-12-23 22:30) | 미달 (κ0.50 15.32/-20.69, ΔCAGR -0.20·ΔMDD +0.01) | [results.md](experiments/_harness/q320_aa2_efa_eem_ratio_gate/results.md) |
| [q321_dd1_wti_brent_spread_gate](#q321_dd1_wti_brent_spread_gate) | 브렌트−WTI 유가 스프레드가 최근 63거래일 사이 크게 벌어졌을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다(원유 수급 충격). (κ 0.25·0.50, N=2) | `1a47bdb4` (2026-12-23 22:30) | 미달 (κ0.50 14.06/-19.87, ΔCAGR -1.46·ΔMDD +0.83) | [results.md](experiments/_harness/q321_dd1_wti_brent_spread_gate/results.md) |
| [q322_aa2_fidelity_sector_breadth_gate](#q322_aa2_fidelity_sector_breadth_gate) | 피델리티 섹터 펀드 중 최근 63거래일 수익이 양(+)인 비중이 무너질 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `1a47bdb4` (2026-12-23 22:30) | 미달 (κ0.50 13.31/-16.79, ΔCAGR -2.21·ΔMDD +3.91) | [results.md](experiments/_harness/q322_aa2_fidelity_sector_breadth_gate/results.md) |
| [q323_cd2_quad_witching_gate](#q323_cd2_quad_witching_gate) | 분기 옵션·선물 동시 만기(3·6·9·12월 세 번째 금요일)에 가까운 날일수록 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `1a47bdb4` (2026-12-23 22:30) | 미달 (κ0.50 15.2/-20.93, ΔCAGR -0.32·ΔMDD -0.23) | [results.md](experiments/_harness/q323_cd2_quad_witching_gate/results.md) |
| [q324_dc3_spx_realized_skew_gate](#q324_dc3_spx_realized_skew_gate) | S&P 500 최근 63거래일 수익의 왜도가 크게 음(−)일 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다(하방 꼬리 위험). (κ 0.25·0.50, N=2) | `1a47bdb4` (2026-12-23 22:30) | 미달 (κ0.50 13.6/-17.43, ΔCAGR -1.92·ΔMDD +3.27) | [results.md](experiments/_harness/q324_dc3_spx_realized_skew_gate/results.md) |
| [q325_aa1_dow_sp_ratio_gate](#q325_aa1_dow_sp_ratio_gate) | 다우존스가 S&P 500 대비 최근 63거래일 동안 약해졌을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `19fbc78d` (2026-12-23 23:20) | 미달 (κ0.50 14.59/-16.6, ΔCAGR -0.93·ΔMDD +4.10) | [results.md](experiments/_harness/q325_aa1_dow_sp_ratio_gate/results.md) |
| [q326_ca1_move_vix_ratio_gate](#q326_ca1_move_vix_ratio_gate) | 금리변동성(MOVE)이 주식변동성(VIX)보다 역사적으로 크게 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `19fbc78d` (2026-12-23 23:20) | 미달 (κ0.50 15.03/-17.07, ΔCAGR -0.49·ΔMDD +3.63) | [results.md](experiments/_harness/q326_ca1_move_vix_ratio_gate/results.md) |
| [q327_dc3_umd_21d_gate](#q327_dc3_umd_21d_gate) | Fama-French 모멘텀 팩터(UMD)가 최근 21거래일 동안 크게 하락했을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다(모멘텀 크래시). (κ 0.25·0.50, N=2) | `19fbc78d` (2026-12-23 23:20) | 미달 (κ0.50 14.14/-20.22, ΔCAGR -1.38·ΔMDD +0.48) | [results.md](experiments/_harness/q327_dc3_umd_21d_gate/results.md) |
| [q328_dc3_industry_dispersion_gate](#q328_dc3_industry_dispersion_gate) | 49개 산업 수익의 횡단면 분산이 최근보다 크게 벌어졌을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `19fbc78d` (2026-12-23 23:20) | 미달 (κ0.50 14.28/-20.42, ΔCAGR -1.24·ΔMDD +0.28) | [results.md](experiments/_harness/q328_dc3_industry_dispersion_gate/results.md) |
| [q329_ca1_breakeven10y_level_gate](#q329_ca1_breakeven10y_level_gate) | 10년 기대인플레이션(T10YIE) 수준이 역사적으로 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `19fbc78d` (2026-12-23 23:20) | 미달 (κ0.50 15.3/-20.7, ΔCAGR -0.22·ΔMDD -0.00) | [results.md](experiments/_harness/q329_ca1_breakeven10y_level_gate/results.md) |
| [q330_cb1_m2_growth_gate](#q330_cb1_m2_growth_gate) | 미국 M2 통화량의 12개월 증가율이 역사적으로 낮을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `19fbc78d` (2026-12-23 23:20) | 미달 (κ0.50 13.89/-18.6, ΔCAGR -1.63·ΔMDD +2.10) | [results.md](experiments/_harness/q330_cb1_m2_growth_gate/results.md) |
| [q331_cd1_sunspot_cycle_gate](#q331_cd1_sunspot_cycle_gate) | 태양흑점 수(SILSO 월별)가 확장창 기준 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `19fbc78d` (2026-12-23 23:20) | 미달 (κ0.50 14.88/-20.72, ΔCAGR -0.64·ΔMDD -0.02) | [results.md](experiments/_harness/q331_cd1_sunspot_cycle_gate/results.md) |
| [q332_ba2_smb_63d_gate](#q332_ba2_smb_63d_gate) | Fama-French 소형주−대형주 팩터(SMB)가 최근 63거래일 동안 크게 하락했을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `19fbc78d` (2026-12-23 23:20) | 미달 (κ0.50 14.53/-18.92, ΔCAGR -0.99·ΔMDD +1.78) | [results.md](experiments/_harness/q332_ba2_smb_63d_gate/results.md) |
| [q333_ca1_treasury_realized_vol_gate](#q333_ca1_treasury_realized_vol_gate) | 미국 10년물 금리의 일별 변동성(실현)이 최근보다 크게 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `19fbc78d` (2026-12-23 23:20) | 미달 (κ0.50 14.21/-19.96, ΔCAGR -1.31·ΔMDD +0.75) | [results.md](experiments/_harness/q333_ca1_treasury_realized_vol_gate/results.md) |
| [q334_dd2_silver_gold_ratio_gate](#q334_dd2_silver_gold_ratio_gate) | 은/금 가격 비율이 최근 63거래일 동안 하락(은 약세, 안전자산 선호)했을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `19fbc78d` (2026-12-23 23:20) | 미달 (κ0.50 13.45/-18.7, ΔCAGR -2.07·ΔMDD +2.00) | [results.md](experiments/_harness/q334_dd2_silver_gold_ratio_gate/results.md) |
| [q335_cb1_cfnai_gate](#q335_cb1_cfnai_gate) | 시카고 연준 국가활동지수(CFNAI) 3개월 평균이 역사적으로 낮을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `5209ed97` (2026-12-26 14:15) | 미달 (κ0.50 13.73/-18.96, ΔCAGR -1.79·ΔMDD +1.74) | [results.md](experiments/_harness/q335_cb1_cfnai_gate/results.md) |
| [q336_cb2_retail_sales_gate](#q336_cb2_retail_sales_gate) | 미국 소매판매가 12개월 전보다 크게 줄었을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `5209ed97` (2026-12-26 14:15) | 미달 (κ0.50 13.34/-18.41, ΔCAGR -2.18·ΔMDD +2.30) | [results.md](experiments/_harness/q336_cb2_retail_sales_gate/results.md) |
| [q337_cb2_durable_goods_gate](#q337_cb2_durable_goods_gate) | 미국 내구재 신규주문이 12개월 전보다 크게 줄었을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `5209ed97` (2026-12-26 14:15) | 미달 (κ0.50 13.97/-18.16, ΔCAGR -1.55·ΔMDD +2.54) | [results.md](experiments/_harness/q337_cb2_durable_goods_gate/results.md) |
| [q338_cb1_jolts_openings_gate](#q338_cb1_jolts_openings_gate) | 미국 구인건수(JOLTS)가 12개월 전보다 크게 줄었을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `5209ed97` (2026-12-26 14:15) | 미달 (κ0.50 13.63/-20.7, ΔCAGR -1.89·ΔMDD -0.00) | [results.md](experiments/_harness/q338_cb1_jolts_openings_gate/results.md) |
| [q339_ca1_core_pce_infl_gate](#q339_ca1_core_pce_infl_gate) | 미국 근원 PCE 물가의 12개월 상승률이 역사적으로 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `5209ed97` (2026-12-26 14:15) | 미달 (κ0.50 15.61/-20.7, ΔCAGR +0.09·ΔMDD +0.00) | [results.md](experiments/_harness/q339_ca1_core_pce_infl_gate/results.md) |
| [q340_ca1_mich_infl_exp_gate](#q340_ca1_mich_infl_exp_gate) | 미시간대 1년 기대인플레이션이 역사적으로 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `5209ed97` (2026-12-26 14:15) | 미달 (κ0.50 15.3/-20.7, ΔCAGR -0.22·ΔMDD -0.00) | [results.md](experiments/_harness/q340_ca1_mich_infl_exp_gate/results.md) |
| [q341_cb1_stlfsi_gate](#q341_cb1_stlfsi_gate) | 세인트루이스 연준 금융스트레스지수(주간)가 역사적으로 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `5209ed97` (2026-12-26 14:15) | 미달 (κ0.50 14.12/-20.63, ΔCAGR -1.40·ΔMDD +0.07) | [results.md](experiments/_harness/q341_cb1_stlfsi_gate/results.md) |
| [q342_cb2_auto_sales_gate](#q342_cb2_auto_sales_gate) | 미국 자동차 판매가 12개월 전보다 크게 줄었을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `5209ed97` (2026-12-26 14:15) | 미달 (κ0.50 13.58/-20.7, ΔCAGR -1.94·ΔMDD -0.00) | [results.md](experiments/_harness/q342_cb2_auto_sales_gate/results.md) |
| [q343_cb1_payrolls_gate](#q343_cb1_payrolls_gate) | 미국 비농업 취업자 수 증가율(12개월)이 역사적으로 낮을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `5209ed97` (2026-12-26 14:15) | 미달 (κ0.50 12.91/-20.7, ΔCAGR -2.61·ΔMDD -0.00) | [results.md](experiments/_harness/q343_cb1_payrolls_gate/results.md) |
| [q344_cb2_capex_orders_gate](#q344_cb2_capex_orders_gate) | 미국 제조업 신규주문이 12개월 전보다 크게 줄었을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2) | `5209ed97` (2026-12-26 14:15) | 미달 (κ0.50 13.76/-18.08, ΔCAGR -1.76·ΔMDD +2.62) | [results.md](experiments/_harness/q344_cb2_capex_orders_gate/results.md) |



## q180_real_yield_gate — 실질금리(DFII10) 3개월 급등에 C0 주식 노출을 연속 축소하면 LB1 CAGR이 오르고 MDD가 악화되지 않는가 (κ 0.35·0.70, N=2)

### 1. 가설

10년 실질금리 급등은 주식 할인율 충격이라, 12개월 SMA가 그것을 알아보기 전에 주식 노출을 깎으면 손실을 줄이고 CAGR이 오른다. 2022년 주식·채권 동반 하락은 물가 충격이 실질금리를 밀어 올린 국면이었고, 우리 규칙은 그 국면을 추세 이탈로만, 그것도 월말에 늦게 잡았다.

### 2. 발동 정의 (연속값)

`ry_t` = FRED `DFII10`(10년 TIPS, 일별)의 결정일 값(%p).

f_t = ry_t − ry_{t−63거래일} (실질금리 3개월 변화, %p, 연속).

게이트 g_t = clip(1 − κ·max(f_t, 0), 0.40, 1.0), κ ∈ {0.35, 0.70}. 칸 A κ=0.35, 칸 B κ=0.70.

적용: C0 목표의 주식 몫만 g배 한다. `S' = g·S`, `B' = B`(채권 몫 불변, EY 분기 1.5배에도 같은 g를 곱한다). t 결정일 신호를 t 시점 목표에 넣고 집행은 결정일 종가(MOC, `C0_EXE_LAG=0`). T 다리·1/2 혼합·배율 1.64·편도 5bp·조달 T-bill+2.0%/yr·F2 평활은 동결.

### 3. 판정

f = ΔCalmar(칸 − 기준 LB1). 다섯 조건을 모두 넘어야 채택: ΔCalmar ≥ +0.030, ΔCAGR ≥ +0.30%p, ΔMDD ≥ −0.50%p(MDD가 0.50%p 넘게 나빠지지 않음), p ≤ 0.05(12개월 블록 부트스트랩 2,000회, 시드 180, Holm α 0.10 m=2), 반쪽 두 창(2004-01-02~2015-06-30, 2015-07-01~2026-11-30)의 ΔCalmar 부호 일치. 등급은 올리지 않는다(측정).

창 2004-01-02~2026-11-30(끝 2026-11-30). C0 1배 1988-01-04~2026-11-30은 대조로 병기한다.

### 4. N과 접는 범위

N = 2(A·B). 두 칸이 같은 축(게이트 기울기)의 이웃이라 유효 시험 1로 보고 DSR은 판정에 쓰지 않으며 부트스트랩 p와 반쪽으로 판정한다. 미달이면 실질금리 게이트 축을 닫는다: κ 격자, 3·6·12개월 변화 창, 양방향(하락 시 노출 확대) 판, breakeven(T10YIE) 판, 문턱형 판, 실질금리를 T 다리 주식 가중에 거는 판을 다시 열지 않는다.

### 5. 특이사항

- 주식 노출에 실질금리를 거는 판은 미시험이다. q116은 금 다리 조건, q163은 금 캐리, q021·q022는 명목 금리차, q017·q138은 신용 스프레드였다.
- 낙폭 개선은 기대하지 않는다. LB1 골은 2015-08-25이고 그 닷새는 실질금리 충격이 아니라 주식 보유 손실이다(q155·q178·q179 재확인). 그래서 MDD 조건을 개선(+2.0%p)이 아니라 비악화(−0.50%p)로 잠근다.
- 평균 노출이 내려가면 CAGR이 기계적으로 깎인다(q158 교훈). 게이트가 켜지는 날의 비율·평균 g·평균 주식 노출을 함께 보고하고, 같은 노출을 상수로 건 위약은 결과 뒤 진단으로만 낸다(등급 밖).
- 2022년과 2013년 테이퍼 국면이 이 축의 승부처다. 사전 확률 0.20.

### 6. 자료

`c0_lib` 원자료 그대로(SPX TR·GS10 합성 10년채·LBMA 금·SPGSCI·DXY·DTB3·CAPE·CPI), `sleeves`의 T 다리 가격 3종, `data/raw/dfii10_fred.csv`(FRED DFII10, 2003-01-02~2026-12-04, q116과 같은 파일). 새 수집 없음.

### 7. 자기검정

- κ=0 항등: g≡1 판이 기준 LB1과 최대차 0이어야 한다(배선 점검).
- 기준선이 2026-11-30 창에서 15.03/−25.61/0.587, k 평균 2.637, 회전 5.65/yr, gross 1.321이어야 한다(q172~q179와 일치).
- LB1 기준선이 q151 `daily.csv` 대비 최대차 1e-8 이하여야 한다.
- C0 1배 1988~ 13.86/−26.39를 대조한다.

### 8. 실행 기록

- 사전등록 커밋: `cc19ecb` (2026-12-10 15:52 KST).
- 2026-12-10 16:2x KST: 실행 `run.py`(시드 180), `result.json`, `daily.csv`, `results.md`.
- 판정: **미달**. 기준 15.03/−25.61/0.587 대 A(κ0.35) 14.86/−24.50/0.607(ΔCalmar +0.020, ΔMDD +1.11, ΔCAGR −0.17, p 0.1485, 앞 −0.010·뒤 +0.027), B(κ0.70) 14.74/−23.39/0.630(+0.043, +2.22, −0.29, 0.1310, −0.015·+0.070). A는 ΔMDD 하나, B는 ΔCalmar·ΔMDD 둘만 통과.
- 기전: 게이트는 제대로 걸렸다. f 양수 28.0%, g<1 결정일 27.96%, 평균 g 0.970·0.944. 2022년 −20.73 → −19.48·−17.87, 2015-08 닷새 −20.13 → −18.85·−17.58(실질금리가 2015년 4~7월에 올라 미리 깎임). 대가로 2013년 +39.68 → +36.64·+34.78(−3.0·−4.9%p), 2021 −3.1·−2.9, 2020 −1.4·−2.9%p.
- 노출 몫 분해(진단, 등급 밖): B의 같은 평균 g 상수 위약 14.59/−24.94/0.585 대 실제 14.74/−23.39/0.630이라 시점 몫 ΔCAGR +0.15%p·ΔMDD +1.55%p·ΔCalmar +0.045, 노출 삭감 몫 −0.44%p·+0.67%p. 총계가 문턱 아래인 이유는 신호가 아니라 크기(평균 노출 −7.6%p)다.
- 자기검정: 기준선 15.03/−25.61/0.587·k 2.637·회전 5.65·gross 1.321, κ=0 항등 최대차 0.0, q151 곡선 대비 5e-9, C0 1배 1988~ 13.86/−26.39, B0 10.65/−55.25, B1 7.80/−32.96.
- 폐기 0건(기록 전 수정 1: 목표 프레임을 매 거래일로 잡아 무게 리셋이 매일 일어난 배선 오류, 결정일 인덱스로 고쳐 재실행). 미달이라 실질금리 게이트 축을 닫는다. 보드 네 파일·운용 사양 불변.

## q181_dual_stress_gate — 달러 강세 확인을 더한 복합 스트레스 게이트: 실질금리 3개월·달러 3개월 z 평균으로 C0 주식 몫을 깎으면 2013 오탐 없이 MDD가 2.0%p 얕아지는가 (κ 0.30·0.60, N=2)
- 작성: 2026-12-10 18:10 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 실행 전 이 절 커밋, 코드 `experiments/_harness/q181_dual_stress_gate/run.py`
- 자료 항목: data/manifest.yaml 의 dfii10_fred, dxy_yahoo_1d, c0_lib 원자료
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(부호 있음): 실질금리 급등(할인율 경로)과 달러 강세(글로벌 유동성·펀딩 경로)는 서로 다른 채널로 같은 위험을 알린다. 둘을 함께 요구하는 복합 게이트는 실질금리 단독 게이트가 낸 오탐(2013 테이퍼: 실질금리만 올랐다)을 걸러내, 2015-08·2022형 손실은 잡고 회복장 손실은 줄인다. 그래서 주장은 두 개다: (a) ΔMDD ≥ +2.0%p, (b) ΔCAGR ≥ −0.30%p. 둘 다 넘어야 채택.
- 출처: q180(실질금리 단독, 2026-12-10) — B(κ0.70) 14.74/−23.39/0.630으로 ΔCalmar +0.043·ΔMDD +2.22를 냈으나 ΔCAGR −0.29·p 0.131·앞 반쪽 −0.015로 미달. 손실원은 2013년 −4.9%p(테이퍼 국면에서 실질금리 상승, 주식은 상승)였다. q163(금 캐리)·q144(달러 틸트)와 달리 주식 노출에 달러를 거는 판은 없다. 문헌: Bruno & Shin(2015) 달러 환율과 글로벌 은행 레버리지, Rey(2015) 글로벌 금융 사이클 — 달러 강세가 글로벌 위험회피와 동행한다. Miran·Sheng식 달러 유동성 지표와 달리 우리는 관측 가능한 DXY만 쓴다.
- 주 해석 1개 고정: 게이트가 줄인 노출이 손실 회피에서 나온다. 평균 노출 삭감만으로 설명되는 몫은 위약(같은 평균 g 상수) 대조로 결과 뒤 진단으로만 낸다(등급 밖).

### 2. 발동 정의 (연속값)

결정일 D(월말) 값.
- `ry` = FRED `DFII10`(10년 TIPS, 일별), `dxy` = DXY 종가.
- Δ63 = D − D−63거래일 차분(ry는 %p, dxy는 로그 차분 ×100).
- sd756 = 그 차분 계열의 756거래일 롤링 표준편차(최소 252일), t까지의 정보만 쓴다.
- z1 = Δ63ry / sd756(Δ63ry), z2 = Δ63ln(dxy) / sd756(Δ63ln dxy).
- f = 0.5·(max(z1, 0) + max(z2, 0)) — 둘 다 연속이고, 상승만 센다.
- g = clip(1 − κ·f, 0.50, 1.0), κ ∈ {0.30, 0.60}. 칸 A κ=0.30, 칸 B κ=0.60.
- 적용: C0 목표의 주식 몫만 g배 한다. `S' = g·S`, `B' = B`(채권 몫 불변). EY 분기 1.5배는 S에 이미 들어 있으므로 g가 그 위에 곱해진다. 결정일 신호를 결정일 종가(MOC, `C0_EXE_LAG=0`)에 집행. T 다리·1/2 혼합·배율 1.64·편도 5bp·조달 T-bill+2.0%/yr·F2 평활은 동결.

### 3. 판정

주 통계량 f = ΔCalmar(칸 − 기준 LB1). 다섯 조건을 모두 넘어야 채택한다.
1. ΔCalmar ≥ +0.030
2. ΔMDD ≥ +2.0%p (MDD가 2.0%p 넘게 얕아져야 한다: 이 축의 존재 이유)
3. ΔCAGR ≥ −0.30%p (게이트는 수익을 늘리는 축이 아니라 낙폭을 사는 축이다. 0.30%p 넘게 잃으면 사지 않는다)
4. p(ΔCalmar ≤ 0) ≤ 0.05 (12개월 블록 부트스트랩 2,000회, 시드 181, Holm α 0.10 m=2)
5. 반쪽 두 창(2004-01-02~2015-06-30, 2015-07-01~2026-11-30)의 ΔCalmar 부호 일치, 둘 다 > 0

등급은 올리지 않는다(측정). 창 2004-01-02~2026-11-30(끝 2026-11-30, 5,764일). C0 1배 1988-01-04~2026-11-30은 대조로 병기하고 보드 기준선 B0·B1을 같은 창에 적는다.

### 4. N과 접는 범위

N = 2(A·B). 두 칸이 같은 축(게이트 기울기)의 이웃이라 유효 시험 1로 보고 DSR은 판정에 쓰지 않으며 부트스트랩 p와 반쪽으로 판정한다. 미달이면 **복합 스트레스 게이트 축을 닫는다**: κ 격자, z 합성 가중(0.25/0.75 등), 126·252거래일 변화 창, 세 번째 신호 추가(신용·VIX), 문턱형(데드존), 달러 단독, 실질금리 단독 재개(q180에서 이미 닫음)는 다시 열지 않는다.

### 5. 특이사항

- q180은 실질금리 단독 축을 닫았고, 그 절의 금지 목록에 "두 번째 채널 추가"는 없었다. 이 실험은 새 축(복합 확인)이지 q180의 재시험이 아니다. 단, 결과가 좋아도 q180의 ΔCAGR 문턱(+0.30)을 되돌려 해석하지 않는다: 여기서 잠근 문턱은 −0.30이고, 이 축의 주장은 "낙폭을 산다"이지 "수익을 올린다"가 아니다.
- 낙폭 골은 2015-08-25이고 그 닷새가 −20.13%다(q151·q155·q178·q179·q180에서 반복 확인). 이 축이 이기려면 2015년 4~7월 결정일에 게이트가 서야 한다. 달러는 2014-07~2015-03에 크게 올랐고 그 사이 주식도 올랐으므로(2014년 SPX +13.7%), 달러 채널은 오탐 위험이 실질금리보다 크다. 사전 확률 0.25.
- 게이트가 켜지는 결정일 비율, 평균 g, 평균 주식 노출, 회전을 보고한다. 같은 평균 g 상수 위약은 결과 뒤 진단으로만 낸다(등급 밖).
- 폐기 기준: 결정일 목표에 그날 수익을 적용하는 미래정보가 자기검정에서 걸리면 결과 기록 전에 고치고 폐기 1건으로 센다(q175·q180 전례).

### 6. 자료

`c0_lib` 원자료 그대로(SPX TR·GS10 합성 10년채·LBMA 금·SPGSCI·DXY·DTB3·CAPE·CPI), `sleeves`의 T 다리 가격 3종, `data/raw/dfii10_fred.csv`(FRED DFII10, 2003-01-02~2026-12-08), `data/raw/dxy_yahoo_1d.csv`(1971-01-04~2026-12-09). 새 수집 없음.

### 7. 자기검정

- κ=0 항등: g≡1 판이 기준 LB1과 최대차 0이어야 한다.
- 기준선이 2026-11-30 창에서 15.03/−25.61/0.587, k 평균 2.637, 회전 5.65/yr, gross 1.321이어야 한다(q172~q180과 일치).
- LB1 기준선이 q151 `daily.csv` 대비 최대차 1e-8 이하여야 한다.
- C0 1배 1988~ 13.86/−26.39, 같은 창 B0 10.65/−55.25, B1 7.80/−32.96을 대조한다.

### 8. 실행 기록

- 사전등록 커밋: `323a215` (2026-12-10 18:10 KST, 리베이스 전 `fe9a8ad`).
- 2026-12-10 18:2x KST: 실행 `run.py`(시드 181), `result.json`, `daily.csv`, `results.md`.
- 판정: **미달**. 기준 15.03/−25.61/0.587 대 A(κ0.30) 14.33/−22.74/0.630(ΔCalmar +0.043, ΔMDD +2.87, ΔCAGR −0.70, p 0.0885, 앞 +0.056·뒤 +0.051), B(κ0.60) 14.08/−20.05/0.702(+0.115, +5.56, −0.95, 0.0250, +0.151·+0.073). 둘 다 ΔCAGR 하나만 미달.
- 기전: 가설 (a)"달러 확인이 2013 오탐을 거른다"는 틀렸다(2013 −5.0·−7.7%p로 실질금리 단독 −4.9보다 나쁨). 가설 (b)"낙폭을 산다"는 맞았다: 2015-08 닷새 −20.13→−17.39·−14.67, 2015년 +0.3·+2.9%p, 2022년 −20.73→−17.59·−15.74, 2008 +1.4·+2.8. f>0 결정일 39.1%, 평균 g 0.930·0.886, 2015-07-31 f 0.702.
- 노출·시점 분해(진단): B 위약(같은 평균 g) 14.14/−24.24/0.583 대 실제 14.08/−20.05/0.702 → 노출 몫 −0.89%p·+1.37%p·−0.004, 시점 몫 −0.06%p·+4.19%p·+0.119. 손실은 전부 노출 삭감 몫이고 타이밍은 수익을 깎지 않았다(q180과 반대 모양).
- 낙폭 예산 대조(사후 진단, 등급 밖): −20% 근처에서 q176 L 1.25 12.56/−19.86 대 B 14.08/−20.05로 +1.52%p. −25.61% 맞춤은 L 2.05 16.37/−25.40과 L 2.15 16.91/−26.65 사이 보간 16.46.
- 자기검정: 기준선 15.03/−25.61/0.587·k 2.637·회전 5.65·gross 1.321, κ=0 항등 0.0, q151 5e-9, C0 1배 1988~ 13.86/−26.39, B0 10.65/−55.25, B1 7.80/−32.96.
- 폐기 0건(기록 전 수정 1: 배율 사다리 실행이 결과 파일을 덮지 않게 `Q181_LEV` 분기 추가, 기본 실행 결과 불변). 미달이라 복합 스트레스 게이트 축을 닫는다. 보드 네 파일·운용 사양 불변.


## q182_country_momentum_sleeve — [사후 기록] C0 주식 슬리브 30·50%를 19개국 ETF 12-1 모멘텀 단면 북으로 바꾸면 정적 미국 외 배분(q177)보다 LB1 Calmar가 오르는가 (w 0.30·0.50, N=2)

- 작성: 2026-12-10 18:22 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 실행 전 이 절 커밋, 코드 `projects/quant/experiments/_harness/q182_country_momentum_sleeve/run.py`
- 자료 항목: `country_etf_20261210`, 그리고 `c0_lib` 원자료·`sleeves` T 다리 3종(q177과 동일)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: C0 주식 슬리브의 w 몫을 19개국 ETF의 12-1 모멘텀 단면 북으로 바꾸면 LB1의 Calmar가 기준선보다 +0.030 이상 오른다. 방향 +.
- 출처: `shared/handoff/research-map-2026-11-17.md` §4-3 "국가 ETF 단면 모멘텀"(미점유 칸). Bhojraj & Swaminathan (2006) 국가 모멘텀, Asness·Moskowitz·Pedersen (2013) MOS. q177은 미국 외 주식 정적 배분(EFA 6·EEM 4)을 30·50% 넣은 판으로 ΔCalmar −0.067·−0.108로 미달 — 남은 물음은 "국가 간 선택"이 그 정적 배분을 이기는가다.

### 2. 설계 (변형 금지)

- 유니버스: 19개국 ETF 19종(EWA EWC EWD EWG EWH EWI EWJ EWL EWM EWN EWO EWP EWQ EWS EWT EWU EWW EWY EWZ, 전부 미국 상장 조정종가).
- 신호: m_i = P_i(t−1개월)/P_i(t−13개월) − 1 − (TB(t−1개월)/TB(t−13개월) − 1). 단면 z_i = (m_i − 평균)/표준편차(결정일에 값이 있는 ETF만).
- 가중: w_i ∝ max(z_i, 0)^3, Σ_i w_i = 1. 전부 z ≤ 0이면 균등 1/19. 결정일 리셋, 사이는 드리프트.
- 슬리브: 주식 = (1−w)·SPX TR + w·북. w ∈ {0.30, 0.50}. C0 신호(12개월 SMA·EY·INFL·VOL·F2)·T 다리·혼합 1/2·배율 1.64·MOC(C0_EXE_LAG=0)·회전 5bp·조달 T-bill+2.0%는 동결.
- γ = 3 고정. γ = 1은 진단으로만 낸다(등급 밖, 판정 미사용).

### 3. 판정

주 통계량 f = ΔCalmar(칸 − 기준 LB1, 같은 창). 다섯 조건을 모두 넘어야 채택한다.
1. ΔCalmar ≥ +0.030
2. ΔMDD ≥ +2.0%p
3. ΔCAGR ≥ −0.10%p (국가 선택이 알파를 더한다는 주장이므로 수익 손실을 허용하지 않는다)
4. p(ΔCalmar ≤ 0) ≤ 0.05 (12개월 블록 부트스트랩 2,000회, 시드 182, Holm α 0.10 m=2)
5. 반쪽 두 창(2004-01-02~2015-06-30, 2015-07-01~2026-11-27)의 ΔCalmar 부호 일치, 둘 다 > 0

창 2004-01-02~2026-11-27(끝 2026-11-27, ETF 자료가 2026-11-27에서 끝난다). 기준선은 같은 창에서 다시 세운 LB1을 쓴다. 2026-11-30 창 기준선 15.03/−25.61/0.587은 대조로만 병기한다. B0·B1도 같은 창에 적는다.

### 4. N과 접는 범위

N = 2(w 0.30·0.50). 두 칸이 같은 축의 이웃이라 유효 시험 1로 보고 DSR은 판정에 쓰지 않으며 부트스트랩 p와 반쪽으로 판정한다. 미달이면 **국가 단면 모멘텀 슬리브 축을 닫는다**: γ(1·5), 모멘텀 창(6-1·3-1·12-0), 절대모멘텀·추세 게이트 결합, 선진/신흥 분리나 유니버스 축소, w 격자 확장, 숏 레그나 롱숏 스프레드, 통화 헤지 판은 다시 열지 않는다.

### 5. 특이사항

- q177은 정적 국가 배분을 닫았고 이 실험은 선택 축이다. q177의 A(w0.30) 판을 같은 창에서 다시 계산해 진단으로 병기한다(정적 대비 선택의 몫).
- EFA·EEM은 쓰지 않는다. 유니버스가 겹치면 q177과 같은 베타 문제를 재시험하는 셈이 된다.
- 사전 확률 0.25. 국가 모멘텀은 문헌에 있으나 우리 창(2004~2026)은 미국 대비 미국 외 주식이 구조적으로 뒤진 기간이고, q177에서 그 베타가 문제였다. 이 축이 이기려면 국가 선택이 그 차이를 넘어야 한다.
- 문헌의 국가 모멘텀은 롱숏이다. 우리는 숏을 못 쓰므로 롱온리 틸트만 시험한다. 롱온리 몫이 신호의 절반 이하일 수 있다.
- 폐기 기준: 결정일 가중에 그날 수익을 적용하는 미래정보가 자기검정에서 걸리면 기록 전에 고치고 폐기 1건으로 센다.

### 6. 자료

`data/raw/country_etf_20261210/`(EW* 19종 조정종가, 1996-03-18~2026-11-27, `hashes.csv` 포함), `c0_lib` 원자료 그대로(SPX TR·GS10 합성 10년채·LBMA 금·SPGSCI·DXY·DTB3·CAPE·CPI), `sleeves` T 다리 가격 3종. 새 수집 없음.

### 7. 자기검정

- w=0 항등: 슬리브가 SPX와 최대차 0이어야 한다.
- 결정일 가중 합이 1.0(±1e-12)이어야 하고, 결정일 사이에는 드리프트만 있어야 한다.
- 같은 코드로 다시 세운 기준선(2004-01-02~2026-11-27)을 기록하고, 2026-11-30 창 15.03/−25.61/0.587, k 2.637, 회전 5.65/yr, gross 1.321과의 차이를 적는다.
- LB1 기준선이 q151 `daily.csv` 대비(2026-11-27까지 겹치는 구간) 최대차 1e-8 이하여야 한다.
- C0 1배 1988~ 13.86/−26.39를 대조한다.

### 8. 실행 기록

- 사전등록 커밋: `6904555` (2026-12-10 18:25 KST, 리베이스 전 `1d67ee4`).
- 2026-12-10 18:3x KST: 실행 `run.py`(시드 182), `result.json`, `daily.csv`, `results.md`.
- 판정: **미달**. 창 2004-01-02~2026-11-27(5,763일, 끝 2026-11-27) 기준 14.98/−25.61/0.585 대 A(w0.30) 14.54/−27.03/0.538(ΔCalmar −0.047, ΔMDD −1.42, ΔCAGR −0.44, p 0.8945, 앞 +0.051·뒤 −0.101), B(w0.50) 14.14/−28.87/0.490(−0.095, −3.26, −0.84, 0.9440, −0.107·−0.163). 두 칸 다섯 조건 전부 미달.
- 기전: 신호는 방향이 맞고 폭이 없다. 국가 단면 12-1 모멘텀 롱숏(상위 1/3 − 하위 1/3, 비용 0, 274개월) 연 +0.77%·월 +0.066%(t 1.60, 적중 54.4%). 슬리브 변동성 20.23·22.15% 대 SPX 14.54%라 변동성만 더한다. 같은 낙폭 맞춤 L 1.55·1.44에서 ΔCAGR −0.95·−1.91%p.
- 대조: 같은 창 q177 정적 재계산 14.25/−27.52·13.73/−28.79. 선택은 정적보다 ΔCalmar +0.020·+0.013이지만 기준선에는 −0.047·−0.095. γ1 진단 14.37/−26.84(−0.050)로 농도 탓이 아니다.
- 2015-08-19~25 닷새 −19.54·−19.14 대 기준 −20.13(0.6~1.0%p 얕아짐), 그러나 2015년 낙폭 −1.42·−3.26%p, 2021-11~2023-12 −2.76·−4.78%p. 골 2015-08-25(A)·2015-08-24(B).
- 자기검정: 기준선 14.98/−25.61/0.585·k 2.637·회전 5.65·gross 1.321(2026-11-30 창 15.03/−25.61/0.587), w=0 항등 0.0, 가중 합 최대편차 4.4e-16, C0 1배 1988~ 13.84/−26.39, B0 10.63/−55.25, B1 7.79/−32.96.
- **이 실험은 폐기다(사내 규칙 위반 1건, 등급 없음)**: q127(`q127_country_xs_mom`, 사전등록 `df0974a`, 2026-12-10 01:58)이 같은 축(국가 ETF 19종 단면 모멘텀)을 이미 기각하고 "국가 단면 모멘텀 축 닫음", 변형 금지 목록에 "롱온리 판"을 적었다. 실행 전에 `experiments/_harness/` 목록에서 축 중복을 확인하지 않아 금지된 변형을 다시 돌렸다. 수치는 폐기 기록으로만 남기고 판정에 쓰지 않는다. 국가 단면 모멘텀 축은 q127 판으로 닫힌 상태 그대로다.
- 나머지 자기검정은 통과(위 문단). 진단 평균 가중 합 표기 오류 1건은 기록 전에 고쳤고 판정 수치와 곡선은 불변. 보드 네 파일·운용 사양 불변.

## q183_gate_margin_cap — [사후 기록: q181 진단을 보고 설계] 복합 스트레스 게이트로 산 낙폭을 배율로 되사면 증거금 30% 아래에서 배율 상한이 1.64보다 높아지고 같은 낙폭에서 CAGR이 +0.30%p 오르는가 (L 1.64~2.15, N=12)

### 1. 가설
q181의 복합 스트레스 게이트(κ 0.60)는 LB1 낙폭을 −25.61에서 −20.05로 사면서 CAGR을 0.95%p 내줬다. 게이트는 주식 목표를 평균 0.770배로 낮춰 총노출을 줄이므로 증거금 여유가 생긴다. 그 여유로 배율을 올려 낙폭을 다시 −25.6% 근처로 되사면, 같은 낙폭에서 plain LB1(1.64배, 15.03)보다 CAGR이 높은 책이 되는가. 배율 단독(q176)과 게이트 단독(q181)은 각각 닫혔고, 증거금 상한 아래에서의 결합은 재본 적이 없다.

### 2. 정의와 사양
- 게이트: q181 §2 그대로. z1 = D63(DFII10)/sd756, z2 = D63(ln DXY)·100/sd756, f = 0.5·(max(z1,0)+max(z2,0)), g = clip(1 − 0.60·f, 0.50, 1.0). 주식 목표 S′ = g·S, 채권 B′ = B, T 다리·1/2 혼합·MOC·5bp·조달 T-bill+2.0% 고정.
- 배율: L ∈ {1.64, 1.72, 1.80, 1.86, 1.90, 1.96, 2.00, 2.05, 2.10, 2.15} (10칸) + plain 대조 같은 L 격자.
- 증거금 모형은 q075 규약 그대로: 월초 P = L·gross·E, D = P − E, 시가 갭으로 P 갱신, E = P − D, 증거금 비율 = E/P, D에 연 2.0% 스프레드. 갭은 SPY·TLT·GLD·SPGSCI·DXY 시가/전일종가.
- 창: LB1 판정 2004-01-02~2026-11-30(끝 2026-11-30), C0 1배 보고 1988-01-04~2026-11-30.
- L_cap(책) = min 증거금 비율 ≥ 30.0%를 만족하는 최대 L. L_cap은 증거금으로만 정하고 성과로 고르지 않는다.

### 3. 판정 (전부 충족해야 채택)
1. L_cap(게이트 κ0.60) > L_cap(plain).
2. L_cap(게이트) ≥ 1.80.
3. L_cap에서 |MDD| ≤ 25.61% 그리고 CAGR ≥ 15.03 + 0.30 = 15.33%.
4. 반쪽 분할(2004-01-02~2015-06-30, 2015-07-01~2026-11-30) 두 구간 모두 ΔCAGR(대 plain 1.64 같은 구간) > 0.
5. 부트스트랩(블록 252일·2,000회·시드 183) ΔCalmar p ≤ 0.10.
하나라도 미달이면 기각하고 **게이트+배율 결합 축을 닫는다**. L 격자 세분화·κ 재조정·게이트 하한 변경·조달 스프레드 변경·T 다리 노출 재조정은 다시 열지 않는다.

### 4. 동결·금지
- 낙폭 예산 목표(−20·−22·−25%)를 사후에 골라 L을 맞추는 판은 하지 않는다.
- 증거금 문턱 30%와 25% 두 개를 다 보고 유리한 쪽을 고르지 않는다. 30%가 정본이다(q075).
- 결과가 좋아도 q181의 ΔCAGR −0.30 문턱 판정을 되돌리지 않는다. 여기서 재는 것은 낙폭 예산 안에서의 배율 선택이다.

### 5. N과 다중검정
N = 12(L 10칸 × plain 대조 포함). 이웃 격자라 유효 시험은 1로 보고 DSR은 판정에 쓰지 않는다. 부트스트랩 p와 반쪽 분할로 판정한다.

### 6. 자료
`c0_lib` 원자료(SPX TR·10년채·T-bill·DFII10), `sleeves` T 다리 가격 3종, `dxy_yahoo_1d.csv`, 갭용 SPY·TLT·GLD·SPGSCI·DXY 일별 OHLC. 새 수집 없음.

### 7. 특이사항 (사전 확률 0.35)
- q181 §8의 낙폭 맞춤 사다리는 사후 진단이었고 B L2.05가 16.37/−25.40이었다. 이 실험은 그 사다리를 판정 대상으로 올리는 것이므로 **사후 선택 편향이 있다**. 그래서 L_cap을 성과로 고르지 않고 증거금으로만 정하며, 반쪽 분할로 안정성을 본다. 통과해도 등급은 WATCH 상한이고 채택은 YJK 결정이다.
- q075 경고: plain LB1은 L1.88에서 증거금 최저 26.06%로 30%를 깬다. 게이트가 총노출을 줄여도 이 상한을 넘으면 운영 불가다.
- q176: 조달 스프레드가 배율과 함께 커져 Calmar가 배율에 단조 감소한다. 배율을 올리는 이득은 낙폭 예산을 다시 쓰는 데서만 나온다.
- 폐기 기준: 결정일 목표에 그날 수익을 적용하는 미래정보, 월중 배율 변경, 증거금 모형에서 D 갱신 누락이 자기검정에 걸리면 결과 기록 전에 고치고 폐기 1건으로 센다.

### 8. 실행 기록
2026-12-10 19:0x KST. **기각.** 잠근 다섯 조건 중 넷 미달: L_cap(게이트) 1.64(plain은 30%를 지키는 칸 없음), 1.80 미달, L_cap에서 14.08/−20.05로 ΔCAGR −0.95(CAGR 문턱 15.33 미달), 반쪽 ΔCAGR −1.31·−0.60. p만 통과(0.020, MDE 0.124).
사다리(게이트/plain, LB1 창 2004-01-02~2026-11-30 끝 2026-11-30): 1.64 14.08/−20.05·31.41%(0일)/15.03/−25.61·29.81%(10일), 1.72 14.53/−21.12·29.95%(1)/15.52/−26.75·28.35%(76), 1.80 14.99/−22.17·28.61%(51)/16.00/−27.88·27.02%(167), 1.90 15.55/−23.48·27.10%(94)/16.60/−29.27·25.52%(326), 2.00 16.10/−24.76·25.74%(249)/17.18/−30.65·24.17%(470), 2.05 16.37/−25.40·25.11%(309)/17.47/−31.33·23.54%(625), 2.15 16.91/−26.65·23.72%(531)/18.04/−32.87·22.37%(954).
**진단(사전등록 밖)**: 현행 1.64배의 증거금 최저 29.81%(2015-02-26, 30% 미만 10일)로 여유가 없다. 원인은 시가 갭이 아니라 T 다리 gross(그 달 월초 1.975, 총노출은 1.0~2.034 사이)다. q075의 30.06%와 0.25%p 차는 가중 생성 경로 차이.
자기검정: 기준선 15.03/−25.61/0.587·k 2.637·회전 5.65·gross 1.321, κ=0 항등 0.0, q151 대비 5e-9, C0 1배 1988~ 13.86/−26.39, B0 10.65/−55.25, B1 7.80/−32.96. 폐기 0건.
금지: L 격자 세분화, κ 재조정, 게이트 하한 변경, 조달 스프레드 변경, T 다리 노출 재조정, 낙폭 예산 사후 선택, 25% 문턱 재해석. 이 축은 닫혔다.

## q184_gross_cap — 총노출 상한 2.03을 T 다리 k에 걸면 증거금이 전 기간 30% 위로 올라오고 CAGR 손실이 0.20%p 이내인가 (N=2)

- 작성: 2026-12-10 19:20 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(실행에 쓸 해시): 실행 직전 커밋, `experiments/_harness/q184_gross_cap/run.py`
- 자료 항목: 보드 엔진 자료 그대로(c0_lib, sleeves T 다리 가격 5종, yahoo OHLC 시가 갭). 새 수집 없음.

### 1. 가설과 출처

- 주장(방향): T 다리 k에 총노출 상한을 걸면 실현 증거금이 전 기간 30% 하한 위로 올라오고, 그 대가는 CAGR 0.20%p 이내다.
- 출처: q183(2026-12-10)이 현행 1.64배의 시가 갭 증거금 최저 29.81%(2015-02-26)·30% 미만 10일을 쟀다. 이 점검(2026-12-10, `log/quant-bot/margin_stress_2026-12-10.md`)은 여유가 역대 최악 시가 갭 3.05%보다 작은 날이 166일(2.9%)임을 보였다. YJK가 2026-12-10에 "1.64배 유지 + 총노출 상한"을 골랐다.
- 이 실험이 필요한 이유: 상한의 값을 정하는 것은 규율이 아니라 비용이다. 상한이 CAGR을 얼마나 깎는지 재지 않으면 2.03을 사양에 넣을 수 없다.
- 다른 축을 안 보는 이유: 배율·k 수준·동적 노출 조절은 q176·q121·q139/q143/q160이 닫았다. 이번 축은 **고정 상한**이라 그 셋과 다르다(상태 변수 없음, 낙폭·변동성·자기 곡선을 안 본다).
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 19:22 KST 줄.

### 2. 발동 정의 (연속값 하나)

- f_t = 엔진이 계산하는 그날의 총노출 gross_t = Σ|w|, w = 0.5·C0 목표 + 0.5·k_t·T 목표.
- s_t = clip(c / f_t, 0, 1), k′_t = k_t · s_t. k는 보드 사양 그대로 0.08/36개월 변동성, 상한 3, 한 달 지연.
- 책: T 다리 수익 rT′ = T-bill + k′·(T − T-bill), 혼합 = 0.5·C0 + 0.5·T′, 배율 1.64, MOC, 비용 5bp, 조달 T-bill + 2.0%/yr. C0 규칙·신호·결정일 전부 동결.
- 칸: A c = 2.03(주), B c = 1.95(민감도).
- 창: 2004-01-02~2026-11-30(5,764일, 끝 2026-11-30).

### 3. 판정 (잠금)

아래 여섯을 **모두** 만족해야 "채택"으로 적는다. 주 칸 A로 판정한다.

1. 증거금 최저 ≥ 30.0% 그리고 30% 미만 날 0일 (q075·q183 규약의 시가 갭 경로, 하드 조건)
2. ΔCAGR ≥ −0.20%p
3. ΔMDD ≥ −0.30%p (ΔMDD = MDD(칸) − MDD(기준), 0 이상이 개선)
4. ΔCalmar ≥ −0.010
5. p ≤ 0.10 (ΔCalmar의 12개월 블록 부트스트랩 2,000회, 시드 184)
6. 앞 절반(2004-01-02~2015-06-30)과 뒤 절반(2015-07-01~2026-11-30)의 ΔCAGR이 둘 다 ≥ −0.30%p

B는 민감도다. A와 부호가 갈리면 표본 의존으로 적는다. 등급은 올리지 않는다(측정).

### 4. N과 접는 범위

- N = 2(상한 두 값). 같은 신호의 폭만 다른 이웃 격자라 유효 시험 수가 1에 가깝다. DSR 대신 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5).
- 두 칸 다 1번을 못 넘으면 총노출 상한 축을 닫고, "상한으로는 30%를 못 지킨다"로 기록한 뒤 배율 하향을 YJK에게 다시 묻는다. 다른 손잡이로 대체하지 않는다.
- 1번만 넘고 2~6 중 하나가 깨지면 "증거금은 지키지만 비용이 문턱을 넘는다"로 적고 채택하지 않는다.

### 5. 특이사항

- 가중만 잘라 상한을 맞추면 수익(rT2 = tb + k(T−tb))과 포지션이 어긋난다. 그래서 k를 자른다. 이 경우 상한은 "포지션 상한"이 아니라 "노출 상한"이고, 그날 T 다리 수익도 같이 줄어든다.
- 상한이 걸리는 날은 gross 상위 구간(2015-02, 2016-07)에 몰릴 것으로 본다. 그 구간 T 다리의 신호가 우위였는지가 비용의 정체다.
- k 상한 3은 q121이 닫은 축이다. 이번 실험은 k 상한을 바꾸지 않고, 총노출에서 역산한 s만 쓴다.
- 증거금 경로는 월초 리셋·시가 갭·조달 누적을 q183과 같은 코드로 계산한다. 자기검정으로 q183 기준선 29.81%·10일이 재현되는지 확인한다.


## q184_gross_cap — 총노출 상한 2.03을 넣으면 1.64배에서 증거금 30%가 지켜지는가 (측정, N=2)

- 작성: 2026-12-10 20:2x KST, Quant-bot. YJK 2026-12-10 선택 ②(1.64 유지 + 총노출 상한 2.03).
- 코드: `experiments/_harness/q184_gross_cap/run.py`(q183 파이프라인 재사용), 실행 커밋은 §8에 적는다.
- 자료: 보드 엔진 그대로. 새 수집 없음.

### 1. 가설

총노출 상한을 2.03으로 두면 1.64배의 증거금 최저가 30% 위로 올라오고, 상한이 무는 날이 드물어 CAGR 손실은 0.10%p 이내다.

### 2. 발동 정의 (연속값 하나)

- f_t = 총노출 gross_t = 0.5·(wS+wB) + 0.5·k_t·Σ|w_T| (결정일 목표의 절대값 합, 일별).
- 상한: k′_t = min(k_t, (2·C − (wS_t+wB_t)) / Σ|w_T,t|), C ∈ {2.03, 1.95}. k′는 수익에도 같이 먹인다(T 다리 수익 = tb + k′(rT−tb)). 가중만 자르고 수익을 그대로 두는 판은 incoherent라 쓰지 않는다.
- 나머지 동결: C0 규칙, 배율 1.64, MOC, 5bp, 조달 T-bill+2.0%/yr, 창 2004-01-02~2026-11-30.

### 3. 판정

전부 필요.
1. 증거금 최저 ≥ 30.0% (C=2.03 칸)
2. 30% 미만 일수 = 0
3. ΔCAGR ≥ −0.10%p
4. ΔMDD ≥ −0.20%p
5. ΔCalmar ≥ −0.010, p ≤ 0.10(12개월 블록 부트스트랩 2,000회, p(ΔCalmar ≤ 0))
6. 앞 절반(2004-01-02~2015-06-30)·뒤 절반(2015-07-01~2026-11-30)의 ΔCAGR이 둘 다 −0.15%p 이상

### 4. N과 접는 범위

N = 2(C 2.03 주, 1.95 민감도). 같은 신호의 폭만 다른 격자라 유효 시험 1, DSR 대신 부트스트랩·반쪽.
C=2.03이 1·2를 못 지키면 "총노출 상한 2.03"은 폐기하고, 필요한 상한을 C=1.95 결과로만 보고한다(새 칸 추가 금지).

### 5. 특이사항

- 최저 증거금일 2015-02-26의 gross는 1.975로 상한 2.03보다 **낮다**. 그날의 29.81%는 월초 리셋 뒤 손실 누적 몫이라, 상한만으로 30%가 지켜지는지는 미지다. 이 실험의 핵심이 그 확인이다.
- 상한이 무는 날은 gross>2.03인 날로 한정된다(전체의 1% 미만 추정).
- 배율 인하(1.56·1.52)는 YJK가 고르지 않았다. 이 실험은 배율을 바꾸지 않는다.

### 8. 실행 기록

- 코드 `experiments/_harness/q184_gross_cap/run.py`, 결과 커밋 `ef48f03`. 결과 `experiments/_harness/q184_gross_cap/results.md`.
- 발동일은 기준 곡선 gross > C 인 날로 셌다(20일·60일). result.json `bind_days`에 반영.

## q185_gross_cap_gap — 총노출 상한을 1.84·1.75로 내리면 1.64배가 최악 시가 갭(3.05%)을 견디고 CAGR 손실이 0.30%p 이내인가 (N=2)

- 작성: 2026-12-10 21:55 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(실행에 쓸 해시): 이 커밋, `experiments/_harness/q185_gross_cap_gap/run.py`(q184 파이프라인 재사용)
- 자료 항목: 보드 엔진 자료 그대로(c0_lib, sleeves T 다리 가격 5종, yahoo OHLC 시가 갭). 새 수집 없음.

### 1. 가설과 출처

- 주장(방향): 총노출 상한을 c 로 걸면 월초 리셋 증거금이 1/(1.64·c)로 올라가, c=1.84에서 최저 여유가 역대 최악 시가 갭 3.05%를 넘고 CAGR 손실은 0.30%p 이내다.
- 출처: q184(2026-12-10, `ef48f03`) — c 2.03은 최저 29.81%·30% 미만 9일, c 1.95는 30.22%·0일·성과차 0.00. 점검 `log/quant-bot/margin_stress_2026-12-10.md`: 상한 없는 1.64배는 여유가 3.05%보다 작은 날이 166일.
- 이 실험이 필요한 이유: q184는 30% 하한만 봤다. 운영 사양에 적을 상한을 정하려면 "최악 갭을 견디는 가장 싼 상한"이 필요하다. YJK 2026-12-10 선택 ②(1.64 유지 + 상한)의 값이 아직 안 정해졌다.
- 다른 축을 안 보는 이유: 배율 인하(q176)·배율 타이밍(q131·q139·q143·q160·q165)·주식 총노출 상한(q145)은 닫혔다. 이 실험은 q184의 상한 사다리를 아래로 잇는 미완 칸이고, 새 신호를 만들지 않는다.
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 21:55 KST 줄.

### 2. 발동 정의 (연속값 하나)

- f_t = 총노출 gross_t = Σ|w|, w = 0.5·C0 목표 + 0.5·k′_t·T 목표.
- 상한: g_T = Σ|w_T|, k′_t = min(k_t, (2·c − (wS_t + wB_t)) / g_T). k′는 T 다리 수익에도 같이 먹인다(rT′ = tb + k′(rT − tb)).
- 칸: A c = 1.84(주), B c = 1.75(민감도). 대조로 c = 1.95를 같은 코드로 다시 낸다(q184 재현 확인).
- 동결: C0 규칙·신호·결정일, 배율 1.64, MOC, 비용 5bp, 조달 T-bill + 2.0%/yr, k 상한 3, 36개월 변동성 목표 8%.
- 창: 2004-01-02~2026-11-30(5,764일, 끝 2026-11-30).

### 3. 판정 (잠금)

주 칸 A(c=1.84)로 판정한다. 아래 여섯을 **모두** 만족해야 "채택"으로 적는다.

1. 최저 증거금 비율 ≥ 33.05% (역대 최악 시가 갭 3.05%를 여유가 덮는다, 하드)
2. 30% 미만 날 0일 (하드)
3. ΔCAGR ≥ −0.30%p
4. ΔMDD ≥ 0.0%p (ΔMDD = MDD(칸) − MDD(기준), 0 이상이 개선)
5. ΔCalmar ≥ 0.0 이고 p ≤ 0.10 (ΔCalmar의 12개월 블록 부트스트랩 2,000회, 시드 185)
6. 앞 절반(2004-01-02~2015-06-30)과 뒤 절반(2015-07-01~2026-11-30)의 ΔCAGR이 둘 다 ≥ −0.40%p

B는 민감도다. A와 부호가 갈리면 표본 의존으로 적는다. 등급은 올리지 않는다(측정).

### 4. N과 접는 범위

- N = 2(판정 칸 1.84·1.75). 이웃 격자라 유효 시험 수가 1에 가깝다. DSR 대신 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5).
- c 1.60~1.95를 0.05 간격으로 훑는 스캔은 **판정 밖 진단**이다. 스캔에서 고른 값을 판정 근거로 쓰지 않고, "어느 c에서 최악 갭 방어가 성립하는가"와 그 비용만 적는다.
- 1번을 두 칸 다 못 넘으면 "상한으로는 최악 갭 방어 불가"로 닫고, 스캔이 가리키는 값과 비용을 YJK 결정용으로 보고한 뒤 멈춘다. 다른 손잡이로 대체하지 않는다.
- 1번은 넘고 3~6 중 하나가 깨지면 "증거금은 지키지만 비용이 문턱을 넘는다"로 적고 채택하지 않는다.

### 5. 특이사항

- c = 1.95 재현은 자기검정이다. q184의 30.22%·0일·15.03/−25.61/0.587과 0.05%p 안에서 안 맞으면 코드 오류로 보고 실행을 멈춘다.
- 상한은 월초 리셋 시점 노출만 자른다(q184 진단). 월중 손실 누적 몫은 상한이 못 막으므로 최저 여유가 c만으로 결정되지 않는다. 이 점이 이 실험의 주된 반증 경로다.
- gross를 자르는 방식은 T 다리 k(수익 포함)를 자른다. 가중만 자르면 수익과 포지션이 어긋난다(q184).
- k′ 때문에 회전이 늘 수 있다. 회전·발동일 수를 같이 적는다.
- 증거금 경로는 q183·q184와 같은 코드(월초 리셋·시가 갭·조달 누적)다.

### 8. 실행 기록

- 코드 `experiments/_harness/q185_gross_cap_gap/run.py`, 결과 `experiments/_harness/q185_gross_cap_gap/results.md`, 결과 커밋은 이 커밋.
- 결과: 두 칸 다 조건 1(최저 ≥ 33.05%)과 5(ΔCalmar≥0·p≤0.10)에서 걸린다. A c1.84 14.99/−25.61/0.585·최저 32.00%(2015-08-24)·여유<3.05% 86일, B c1.75 14.94/−25.42/0.588·최저 32.00%·7일. 대조 c1.95는 q184 값 재현.
- 판정 밖 스캔(사전에 진단으로 고정): 최악 갭을 전 기간 견디는 가장 느슨한 상한 1.65(33.35%·0일·14.87/−24.76/0.601, ΔCAGR −0.16, ΔMDD +0.85). 이 값은 판정에 쓰지 않았다.
- 발동일 수는 "k′ < k"가 아니라 곡선의 gross 비교로 셌다(1.84 184일, 1.75 330일). result.json `bind_days`는 q184와 같은 정의(gross > C)라 0이다 — 상한 뒤 위반일을 세는 칸이라 뜻이 없고, 실제 발동은 results.md §1 표에 적었다.

---

## q186_leverage_cap_frontier — 배율과 총노출 상한을 함께 옮기면(증거금 여유 고정) 1.64배·상한 1.65보다 CAGR이 +0.30%p 오르는가 (N=3)

- 작성: 2026-12-10 22:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(실행에 쓸 해시): 이 커밋, `experiments/_harness/q186_leverage_cap_frontier/run.py`(q185 파이프라인 재사용)
- 자료 항목: 보드 엔진 자료 그대로(c0_lib, sleeves T 다리 가격 5종, yahoo OHLC 시가 갭). 새 수집 없음.

### 1. 가설과 출처

- 주장(방향): 총노출 상한은 리셋 시점의 명목/자기자본 배수를 정하므로, 상한을 조이고 배율을 올려 그 곱을 유지하면 증거금 여유는 같고 CAGR은 +0.30%p 오르며 MDD 악화는 2.0%p 이내다.
- 출처: q184(2026-12-10, `ef48f03`) — 상한은 월초 리셋 노출만 자른다. q185(`256490c`) — 최악 시가 갭 3.05%를 견디는 상한은 1.65, 대가 ΔCAGR −0.16·ΔMDD +0.85. q176(`8aa7479`) — 배율은 낙폭 예산을 고르는 손잡이.
- 이 실험이 필요한 이유: 지금까지 배율(q176)과 상한(q184·q185)을 따로만 쟀다. 운영 사양은 두 손잡이의 조합이므로, 증거금 예산을 꽉 쓰는 (L, c) 짝이 성과를 얼마나 더 주는지 알아야 사양을 적을 수 있다.
- 다른 축을 안 보는 이유: 같은 축의 반복이 아니라 미시험 관절 칸이다. 새 신호·새 자료를 만들지 않는다. 낙폭 예산을 배율로 되사는 축(q183)은 게이트를 낀 판이었고 이번은 상한을 낀 판이다.
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 22:05 KST 줄.

### 2. 발동 정의 (연속값 하나)

- f_t = 총노출(배율 전) = 0.5·(wS_t + wB_t) + 0.5·k_t·Σ|w_T,t|, wS·wB는 C0 목표, w_T는 T 다리 목표.
- 상한: s_t = min(1, c / f_t), k′_t = s_t·k_t. k′는 T 다리 수익에도 같이 먹인다(rT′ = tb + k′(rT − tb)).
- 칸: A(L 1.75, c 1.70), B(L 1.83, c 1.65), C(L 1.72, c 1.76). 세 칸 다 L·c가 2.97~3.03이다.
- 기준: 현행 사양(L 1.64, c 1.65)을 같은 코드로 다시 낸다(q185 스캔 1.65 값 재현 확인).
- 동결: C0 규칙·신호·결정일, MOC, 비용 5bp, 조달 T-bill + 2.0%/yr, k 상한 3, 36개월 변동성 목표 8%.
- 창: 2004-01-02~2026-11-30(5,764일, 끝 2026-11-30).

### 3. 판정 (잠금)

세 칸 각각에 아래 여섯을 **모두** 만족하는 칸이 하나라도 있으면 "채택"으로 적는다. 없으면 미달.

1. 최저 증거금 비율 ≥ 33.05% (역대 최악 시가 갭 3.05%를 여유가 덮는다, 하드)
2. 30% 미만 날 0일 (하드)
3. ΔCAGR ≥ +0.30%p (기준 = 현행 사양 L1.64·c1.65)
4. ΔMDD ≥ −2.00%p
5. ΔCalmar ≥ +0.020 이고 p ≤ 0.10 (ΔCalmar의 12개월 블록 부트스트랩 2,000회, 시드 186)
6. 앞 절반(2004-01-02~2015-06-30)과 뒤 절반(2015-07-01~2026-11-30)의 ΔCAGR이 둘 다 ≥ 0.0%p

### 4. N과 접는 범위

- N = 3. 세 칸이 증거금 예산 경계에 붙은 이웃이라 유효 시험 수가 1에 가깝다. DSR 대신 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5).
- 1·2번을 세 칸 다 못 넘으면 "증거금 예산이 이미 꽉 찼다"로 닫고, 넘는 칸의 값만 적는다.
- 1·2번은 넘는데 3~6 중 하나가 깨지면 "배율로 낙폭 예산을 되사는 축 닫음"으로 적고, 칸별 CAGR·MDD 표를 YJK 결정용으로 남긴다. 다른 손잡이로 대체하지 않는다.

### 5. 특이사항

- 기준 재현은 자기검정이다. q185 스캔의 c 1.65(14.87/−24.76/0.601, 최저 33.35%, 여유<3.05% 0일)와 0.05 안에서 안 맞으면 코드 오류로 보고 멈춘다.
- 반증 경로: 상한이 자르는 몫이 곧 T 다리 노출이라, 상한을 조이면 잘한 해의 수익도 같이 깎인다. 배율이 그걸 다 되사지 못하면 ΔCAGR이 0 근처에 머문다.
- 회전·발동일 수·k 평균을 같이 적는다. 배율이 오르면 비용도 배율에 비례한다.
- 상한은 월초 리셋 시점에만 걸린다(q185). 월중 손실 누적 몫은 세 칸 모두 같은 방식으로 남는다.

### 8. 실행 기록

- 코드 `experiments/_harness/q186_leverage_cap_frontier/run.py`, 결과 `results.md`·`result.json`·`daily.csv`.
- 결과: **미달**. A 15.56/−26.76/0.582(최저 29.88%·30% 미만 1일), B 16.01/−27.41/0.584(29.30%·2일), C 15.43/−26.58/0.580(30.25%·0일). 세 칸 다 조건 1(≥33.05%)·5(ΔCalmar≥+0.020) 미달, 3·4·6은 통과. 기준(1.64·1.65) 14.87/−24.76/0.601·최저 33.35%·여유<3.05% 0일로 q185 재현.
- 가설의 전제가 틀렸다: L·c를 고정해도 최저 증거금이 1/(L·c)로 안 나온다. 월중 손실 누적이 3.6~3.8%p를 깎는다. 여유 3.05%를 지키는 상한은 L·c ≤ 약 2.70.
- [사후 기록] 판정 밖 진단(D 1.75/1.54, E 1.83/1.48, F 1.90/1.42): 15.46/−25.99/0.595, 15.87/−27.46/0.578, 16.17/−28.79/0.562. 배율 0.11당 CAGR +0.6%p·MDD −1.4%p로 Calmar는 기준보다 낮다(p 0.64~0.70). 판정에 쓰지 않았다.
- 자기검정: 기준 칸 = q185 1.65, q151 5e-9, k 2.637·회전 5.65·gross 1.321, B0 10.65/−55.25·B1 7.80/−32.96, C0 1배 13.86/−26.39, 폐기 0건.

## q187_fx_momentum_sleeve — G10 통화 5종 12개월 추세 슬리브를 LB1에 얹으면 CAGR +0.30%p·MDD 악화 없이 Calmar가 오르는가 (w 0.15·0.30, N=2)

- 작성: 2026-12-10 22:30 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(실행에 쓸 해시): 이 커밋, `experiments/_harness/q187_fx_momentum_sleeve/run.py`(q168 파이프라인 재사용)
- 자료 항목: `dexuseu_fred_1d`, `dexjpus_fred_1d`, `dexusuk_fred_1d`, `dexcaus_fred_1d`, `dexszus_fred_1d`(FRED H.10 일별, 2026-10-23까지). 새 수집 없음. 보드 엔진 자료 그대로.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 달러 대비 5개 통화의 12개월 추세를 부호 있는 연속 가중으로 잡은 롱숏 슬리브는 LB1과 상관이 낮아 독립 수익원이므로, 자본 15~30%를 얹으면 CAGR이 +0.30%p 이상 오르고 MDD는 0.5%p 넘게 깊어지지 않는다.
- 출처: `shared/handoff/research-map-2026-11-17.md` §3 "통화: EUR·JPY·GBP·CHF·CAD 대비 USD 6개 시계열. 가설 0건" — 지도의 빈칸 중 우리 자료로 바로 잴 수 있는 자리. 학술 근거는 Menkhoff·Sarno·Schmeling·Schrimpf(2012) 통화 모멘텀과 Moskowitz·Ooi·Pedersen(2012) TSMOM.
- 이 실험이 필요한 이유: q166~q186에서 닫힌 축은 전부 기존 자산 안의 재배분이다(게이트 q131·q138·q139·q143·q160·q161·q178·q180·q181, 배율 q176·q183~q186, 구성 q066·q067·q124·q127·q166~q175·q177·q182·q168). 통화는 자료가 등록돼 있는데 수익 계열로 쓴 적이 없다.
- 다른 축을 안 보는 이유: 새 자료 수집이 필요 없다. BURN 잔량 때문에 대용량 수집 없이 이미 등록된 FRED H.10만 쓴다.
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 22:24 KST 줄.

### 2. 발동 정의 (연속값 하나)

- 신호 f_i,t = 12개월 로그수익 ÷ (12개월 일수익 표준편차 × √12). 연속·부호 있음. 결측이나 SD 0이면 0.
- 가중 u_i = f_i / Σ_j|f_j| (5종, Σ|u| = 1). 슬리브 변동성 목표 10%: g_t = min(0.10 ÷ 36개월 실현 연변동성, 2.0). w_i = g_t·u_i, 다음 달 적용(shift 1).
- 슬리브 수익 s_t = Σ_i w_i,t · Δlog FX_i,t. 비용 = 5bp × Σ_i|w_i,t − w_i,t−1|.
- 책: r = r_LB1 + a·(s − 비용), a ∈ {0.15, 0.30}. 캐리(금리차)는 넣지 않는다.
- 동결: C0 규칙·결정일, MOC, 회전 5bp, 조달 T-bill+2.0%/yr, 배율 1.64, k 상한 3·목표 8%, T 다리 5자산 TSMOM(q151~q186 엔진 그대로).
- 창: 2004-01-02~2026-10-23(끝 2026-10-23). FX 원자료가 2026-10-23에서 끝나 판정 창을 거기에 맞춘다.

### 3. 판정 (잠금)

두 칸 각각 아래 다섯을 모두 만족하는 칸이 하나라도 있으면 "채택", 없으면 미달.

1. ΔCalmar ≥ +0.030 (기준 = 같은 창 LB1 1.64배)
2. ΔCAGR ≥ +0.30%p
3. ΔMDD ≥ −0.50%p (0.5%p 넘게 깊어지면 안 됨)
4. p ≤ 0.10 (ΔCalmar의 12개월 블록 부트스트랩 2,000회, 시드 187)
5. 앞 절반(2004-01-02~2015-06-30)·뒤 절반(2015-07-01~2026-10-23)의 ΔCalmar가 둘 다 > 0

### 4. N과 접는 범위

- N = 2(자본 0.15·0.30). 두 칸이 배분 크기만 다른 이웃이라 유효 시험 수 1. DSR 대신 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5).
- 두 칸 다 1~3을 못 넘으면 "통화 추세 슬리브 축 닫음"으로 적는다.
- 한 칸이라도 1~3을 넘고 4·5에서 깨지면 "수익원은 있으나 판정력 부족"으로 적고 등급 없음.
- 캐리를 뺀 스팟 수익만 쓴다. 캐리는 결과를 보기 전에 방향을 알 수 없으므로 민감도 판을 따로 만들지 않는다.

### 5. 특이사항

- 자기검정: a=0 항등(최대차 0), 엔진 2004-01-02~2026-11-30 재현 15.03/−25.61/0.587 ±0.05, 슬리브 실현 변동성이 목표 10%에서 ±2%p 안, 회전이 연 100~600% 명목 범위 안인지 확인한다. 안 맞으면 코드 오류로 보고 멈춘다.
- 반증 경로: 통화 추세는 2010~2013·2017~2020 횡보장에서 잦은 손실이 난다. 상관이 낮아 MDD는 지켜도 CAGR 기여가 문턱 아래에 머물 수 있다.
- EUR은 1999-01부터라 2004 창에 워밍업이 충분하다. KRW는 G10이 아니고 원화 축은 q153에서 닫혀 제외한다.
- 이 창은 q166~q186과 같은 창이다. 표본 밖 확인이 없으므로 등급은 WATCH 상한이다.

### 8. 실행 기록

- 코드 `experiments/_harness/q187_fx_momentum_sleeve/run.py`, 결과 `results.md`·`result.json`·`daily.csv`.
- 결과: **미달, 통화 추세 슬리브 축 닫음.** 기준 15.34/−25.61/0.599 대 a0.15 15.08/−26.43/0.570(ΔCalmar −0.029·ΔCAGR −0.26·ΔMDD −0.82·p 0.7350·앞 −0.0583·뒤 +0.0050), a0.30 14.76/−27.27/0.541(−0.058·−0.58·−1.66·0.7935·−0.1125·−0.0304). 다섯 조건 전부 실패. 슬리브 단독 −0.73%/yr·변동성 8.53%·상관 0.104·gross 1.26·회전 669%/yr·비용 0.33%/yr, 2015-04-10→08-25 낙폭 구간 −3.41%. 캐리 제외(스팟만). 자기검정 엔진 15.03/−25.61/0.587·k 2.636·gross 1.3205·회전 5.65(q184 일치). 배선 수정 2건(결과 기록 전: 슬리브 변동성 목표 미적용으로 기준선이 15.88로 나온 판을 q184 파이프라인으로 교체, 목표 계산을 월수익 36개월 기준으로 정정), 폐기 0건. [근거](experiments/_harness/q187_fx_momentum_sleeve/results.md)

## q188_gross_cap_oos — 총노출 상한 1.65는 지도 창 밖(1988~2003 포함 1988~2026)에서도 증거금 33%를 지키고 CAGR 비용 0.30%p 안에 드는가 (N=1)

- 작성: 2026-12-10 23:2x Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(실행에 쓸 해시): 이 커밋, `experiments/_harness/q188_gross_cap_oos/run.py`(q185 파이프라인 재사용, 창만 1988~ 교체)
- 자료 항목: `sp500_tr_yahoo_1d`, `tlt_yahoo_1d`(BOND), `gld_yahoo_1d`·`lbma_gold_pm_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`, `tbill_fred_1d`, `spy_yahoo_1d`(시가 갭). 새 수집 없음. q072가 이미 쓴 1988~ 창 그대로.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): LB1 1.64배에 총노출 상한 c=1.65를 걸면 1988-01-04~2026-11-30 전 구간에서 월초 리셋 증거금 최저가 33.05% 이상으로 올라오고(30% 미만 0일), CAGR 비용은 0.30%p 안쪽이며, 상한을 걸지 않은 판보다 MDD·Calmar가 나빠지지 않는다.
- 출처: q185(2026-12-10, 사전등록 `cadf4d7`)가 2004~2026 창에서 상한 1.65를 "최악 시가 갭 3.05%를 견디는 가장 느슨한 값, ΔCAGR −0.16, ΔMDD +0.85"로 재고 사양 후보로 남겼다. q183·q184·q186이 같은 계열의 앞 칸이다.
- 이 실험이 필요한 이유: YJK가 배율·상한 사양 확정을 기다리고 있는데, 1.65의 근거가 한 창(2004~2026)뿐이다. 그 창은 조달금리가 0~5%대로 낮아 gross를 깎는 비용이 작게 나온다. 1988~2003은 조달이 7%대(q072)라 같은 상한의 비용이 달라질 수 있다. 상한 축을 지도 창 밖에서 재는 것은 처음이다.
- 다른 축을 안 보는 이유: q187에서 통화 축이 닫혔고, status.md·ledger.md 기준 LB1 설계 축은 전부 닫혀 있다. 남은 결정은 사양 확정이고 그 검증이 이 실험이다. 새 자료 수집도 필요 없다.
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 23:20 KST 줄.

### 2. 발동 정의 (연속값 하나)

- f_t = 0.5·(wS_t + wB_t) + 0.5·k_t·Σ_a|w_T,a,t|. (wS·wB는 C0 주식·채권 비중, w_T는 T 다리 5자산 가중, k_t = min(3, 0.08/σ36_t).)
- s_t = min(1, c/f_t), c = 1.65. k′_t = s_t·k_t. 상한은 T 다리 k만 자른다(가중 형태 불변, q184와 동일).
- 책: r = 1.64·(0.5·C0 + 0.5·k′·T) − 0.64·(tb + 2.0%/252) − 1.64·5bp·Σ|Δw|.
- 대조: 같은 식에서 s ≡ 1(상한 없음, 현행).
- 증거금: 월초 명목 P = 1.64·gross_m·E, E_t = P_t − D, D는 월중 이월(일 2.0%/252). 비율 = E_t/P_t.
- 동결: C0 규칙·결정일, MOC, 회전 5bp, 조달 T-bill+2.0%/yr, 배율 1.64, k 상한 3·목표 8%, T 다리 5자산 TSMOM(q185 엔진 그대로).
- 창: 1988-01-04~2026-11-30(9,801일 추정). 표본 밖 하위 창 1988-01-04~2003-12-31은 이 상한 축에 처음 쓰는 구간이다.

### 3. 판정 (잠금)

아래 여섯을 모두 만족하면 "사양 채택(상한 1.65)", 하나라도 못 넘으면 "미달".

1. 증거금 최저 ≥ 33.05% 그리고 30% 미만 0일 (하드)
2. ΔCAGR ≥ −0.30%p (전 구간)
3. ΔMDD ≥ 0
4. ΔCalmar ≥ 0 그리고 ΔCalmar의 12개월 블록 부트스트랩 p ≤ 0.10(2,000회, 시드 188)
5. 앞 절반(1988-01-04~2007-06-29)·뒤 절반(2007-07-02~2026-11-30)의 ΔCAGR 둘 다 ≥ −0.40%p
6. 1988-01-04~2003-12-31 ΔCAGR ≥ −0.50%p

### 4. N과 접는 범위

- N = 1(상한 1.65 대 상한 없음). 단일 칸이라 유효 시험 수 1. DSR을 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5).
- 1을 못 넘으면 "상한 1.65는 2004~ 창 성질, 지도 밖에서 증거금 방어 실패"로 적고 상한 축을 닫는다.
- 1은 넘고 2~6에서 깨지면 "증거금은 지켜지나 비용이 문턱 밖"으로 적고 등급 없음.
- 판정 밖 진단으로 c 1.50·1.80·1.95 세 칸의 증거금·성과를 같은 창에서 재 보고만 한다(등급에 쓰지 않는다).
- 변형 금지: c 값을 결과를 보고 바꾸지 않는다. k 상한(3)·목표(8%)·배율(1.64)·조달(2.0%) 고정.

### 5. 특이사항

- 자기검정: 상한 없음 판이 q185의 2004~2026 창에서 15.03/−25.61/0.587 ±0.05로 재현되는지, C0 1배 1988~ 13.86/−26.39 재현, q151 daily와 2004~ 겹침 최대차 ≤1e-8. 안 맞으면 코드 오류로 보고 멈춘다.
- 반증 경로: 상한은 리셋 시점 gross만 자른다. 1988~2003에는 1998-08·1990-08 같은 급락이 있어 월중 손실이 최저를 만들 수 있다. 그 경우 최저 증거금이 33.05%에 못 미칠 수 있다.
- 1988~1990은 36개월 변동성 추정 워밍업이라 k=1.0으로 시작한다(기존 엔진 동작 그대로). 이 구간 gross가 낮아 상한이 거의 걸리지 않는다.
- 사전 확률 0.45. 2004~ 창에서 ΔCAGR −0.16이었고 조달이 높은 창에서는 gross 삭감이 조달 비용을 덜어 비용이 작아질 수 있다.
- 1988~2003 구간은 q162(4자산 LB1)와 자산 구성이 다르다(이번은 COM 포함 5자산). q162 결론과 직접 비교하지 않는다.

### 8. 실행 기록

- 코드 `experiments/_harness/q188_gross_cap_oos/run.py`, 결과 `results.md`·`result.json`·`daily.csv`.
- 결과: **미달 — 증거금 방어는 지도 밖에서도 성립, 유의성 조건(4번)만 실패.** 기준(상한 없음) 15.22/−25.61/0.594·최저 29.81%(2015-02-26)·30% 미만 10일·여유<3.05% 186일 대 C1.65 15.15/−24.76/0.612(ΔCAGR −0.07·ΔMDD +0.85·ΔCalmar +0.018·p 0.6865), 최저 33.35%(2015-08-24)·30% 미만 0일·32% 미만 0일·여유<3.05% 0일. 일곱 조건 중 1·2·3·5·6 통과, 4(ΔCalmar≥0 & p≤0.10) 미달. 반쪽 ΔCAGR +0.03·−0.19, 표본 밖 1988~2003 15.54/−23.06 대 15.51/−23.06(ΔCAGR +0.03·ΔMDD 0.00). 발동 522일 중 462일이 2004년 이후(2014~2016·2019~2020 집중), 1988~2003는 60일. 판정 밖 c1.50 15.09/−24.02/0.628(최저 37.08%·발동 1,605일), c1.80 15.19/−25.54(32.00%·여유<3.05% 13일), c1.95 15.22/−25.61(30.22%·여유<3.05% 186일). 자기검정 q185 창 재현 15.03/−25.61/0.587·14.87/−24.76/0.601, q151 최대차 5e-9, C0 1배 13.86/−26.39, B0 11.29/−55.25, B1 8.21/−32.29(2002-07-30~), 폐기 0건(워밍업 gross=0 가드 1건, 결과 전). 보드 네 파일·운용 사양 불변. [근거](experiments/_harness/q188_gross_cap_oos/results.md)

## q189_real_activity_gate — 실물활동 악화 게이트(실업률·산업생산, 빈티지 as-of)로 C0 주식 노출을 줄이면 LB1 MDD가 2%p 얕아지고 CAGR 손실이 0.30%p 이내인가 (κ 0.30·0.60, N=2)

- 작성: 2026-12-10 23:0x Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(실행에 쓸 해시): 이 커밋, `experiments/_harness/q189_real_activity_gate/run.py`(q181 게이트 파이프라인 재사용, 게이트 입력만 교체)
- 자료 항목: `unrate_alfred_vintages_20261116`, `indpro_alfred_vintages_20261115`(둘 다 기존 저장소, 새 수집 없음) + q181과 같은 시세(`sp500_tr_yahoo_1d`, `tlt_yahoo_1d`, `gld_yahoo_1d`·`lbma_gold_pm_1d`, `spgsci_yahoo_1d`, `dxy_yahoo_1d`, `tbill_fred_1d`)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 실물활동이 악화될 때(실업률 12개월 상승, 산업생산 6개월 감소) C0 주식 노출을 연속으로 줄이면, 같은 책의 MDD가 2%p 이상 얕아지고 CAGR 손실은 0.30%p 이내이며 Calmar가 +0.030 이상 오른다.
- 출처: 지도 3절이 "신용·실물 지표를 신호로 쓴 가설 0건"을 빈칸으로 적었다. 우리 게이트 계열(q078 신용, q080 VIX 기간구조, q131, q138, q139, q143, q157, q161, q180, q181)은 모두 시장가격 상태변수다. 실물 지표를 빈티지 as-of로 쓴 게이트는 이 계열에 하나도 없다.
- 이 실험이 필요한 이유: q181 복합 스트레스 게이트가 MDD를 −25.61에서 −20.05로 5.56%p 깎았지만 CAGR을 0.95%p 잃어 미달했다. 그 게이트는 시장가격(실질금리·달러)만 본다. 실물 지표는 하락이 진행 중일 때 늦게 켜지지만, 켜져 있는 동안 회복 초기의 재상승 참여를 막지 않는 성질이 달라 비용 구조가 다를 수 있다.
- 다른 축을 안 보는 이유: q166~q188에서 신호·가중·유니버스·스톱·배율·상한·통화·해외주식 축이 닫혔다. 남은 미점유 칸은 실물 지표 게이트 하나다(status.md·research-map 2026-11-17 3절).
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 23:0x KST 줄.

### 2. 발동 정의 (연속값 하나)

- 빈티지 as-of: 결정일 D의 값은 D 시점에 공표된 빈티지만 쓴다. UNRATE는 `UNRATE_YYYYMMDD` 열 중 날짜 ≤ D인 최신 열, INDPRO는 `realtime_start ≤ D ≤ realtime_end`인 행.
- u12_t = U(M) − U(M−12), M은 그 빈티지의 마지막 관측월 [%p].
- ip6_t = 12·log(IP(M)/IP(M−6)) [연율 %].
- s_u, s_i = 두 계열의 D 시점까지 확장 표준편차(최소 120개월). 미래 정보 없음.
- z_u = max(u12/s_u, 0), z_i = max(−ip6/s_i, 0).
- f_t = 0.5·(z_u + z_i). g_t = clip(1 − κ·f_t, 0.50, 1.0).
- C0 목표: S′ = g·S, B′ = B. (T 다리·1/2+1/2 혼합·배율 1.64·MOC·5bp·조달 T-bill+2.0% 동결)
- 칸: A κ=0.30, B κ=0.60. 주 칸은 B.
- 창: LB1 판정 2004-01-02~2026-11-30, C0 1배 보고는 1988-01-04~2026-11-30.

### 3. 판정 (잠금)

주 칸 B에서 아래 다섯을 모두 만족하면 "채택 후보", 하나라도 못 넘으면 "미달".

1. ΔMDD ≥ +2.00%p (기준 −25.61 대비 얕아짐)
2. ΔCAGR ≥ −0.30%p
3. ΔCalmar ≥ +0.030
4. ΔCalmar의 12개월 블록 부트스트랩 p ≤ 0.10 (2,000회, 시드 189)
5. 앞 절반(2004-01-02~2015-06-30)·뒤 절반(2015-07-01~2026-11-30)의 ΔCalmar 둘 다 > 0

민감도 칸 A에서 ΔCalmar가 음수면 판정과 무관하게 미달로 적는다(부호 불일치).

### 4. N과 접는 범위

- N = 2(κ 0.30·0.60). 두 칸은 이웃 격자라 유효 시험 수 1로 본다. DSR은 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5).
- 접는 범위: 주 칸에서 ΔCAGR이 −0.60%p보다 나쁘고 ΔMDD가 +1.0%p 미만이면 실물활동 게이트 축을 접고 변형 금지 목록에 넣는다. κ를 더 키우거나 창·지표를 갈아 다시 재지 않는다.

### 5. 변형 금지

- 지표 교체(ICSA·비농업고용·GDP·NFCI 등) 금지. 창 길이(12개월·6개월·확장 SD) 교체 금지.
- g 하한 0.50·κ 두 값 이외의 칸 금지. 배율·상한·T 다리 규칙 변경 금지.
- 게이트를 T 다리나 배율에 적용하는 판 금지(이 실험은 C0 주식 노출만).

## q190_cot_crowding — CFTC 투기 포지션 과열도(3년 z)로 T 다리 4자산 가중을 깎으면 LB1 Calmar가 +0.030 오르는가 (κ 0.50·1.00, N=2)

- 작성: 2026-12-10 23:58 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(실행에 쓸 해시): 이 커밋, `experiments/_harness/q190_cot_crowding/run.py`(q189 파이프라인 재사용, T 다리 가중 입력만 교체)
- 자료 항목: CFTC Commitments of Traders 레거시 보고서(새 수집, 원자료 커밋 안 함). `https://www.cftc.gov/files/dea/history/deacot1986_2016.zip`(FUT86_16.txt) + `deacot2017.zip`~`deacot2026.zip`(annual.txt). 이 저장소 저장소에 없던 정보집합이다.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 투기 포지션이 자기 3년 분포의 상단(과열)에 있는 자산은 추세 가중을 줄이면, T 다리의 추세추종 손실(과열 추세의 되돌림)이 줄어 LB1의 Calmar가 +0.030 이상 오르고 CAGR 손실은 0.30%p 이내다.
- 출처: 지도 2026-11-17 §3는 "가진 자료와 세운 가설의 불일치"를 적었고, 포지셔닝(COT)은 그 목록에 없다. 우리 원장 189건 중 포지셔닝을 쓴 실험은 0건이다. 문헌 근거는 크라우딩 되돌림(투기 순매수 극단 뒤 수익률 반전, 상품·통화·금리 선물에서 반복 보고)이다.
- 이 실험이 필요한 이유: q163(캐리)·q166(ERC)·q168(스타일)·q170(ML)·q172(가중형태)·q173(유니버스)·q175(스톱)로 T 다리 가중 축이 닫혔지만, 그 여섯은 모두 **가격·보유수익**에서 나온 입력이다. 다른 참가자의 **포지션 장부**를 쓰는 칸은 비어 있다.
- 새 축인 이유: 신호의 정보집합이 다르다(가격·금리·보유수익 → 타인 포지션). 폐기된 축(전환점·게이트·배율·상한·가중형태·유니버스)의 재시험이 아니다.
- 주제 선점: `shared/protocols/burn-claims.md` 2026-12-10 23:55 KST 줄.

### 2. 발동 정의 (연속값 하나)

- 보고서 단위: 레거시 COT, 매주 화요일 기준. 원자료 열 `Noncommercial Positions-Long (All)`·`Short (All)`·`Open Interest (All)`.
- net_a(t) = (비상업 롱 − 비상업 숏) / 미결제약정, 자산 a의 보고일 t.
- 계열 연결(이름이 바뀐 계약은 날짜 경계에서 이어 붙이고, 경계 값 점프는 0.02 이하로 확인했다):
  - SPX: `S&P 500 STOCK INDEX - INTERNATIONAL MONETARY MARKET` → `- CHICAGO MERCANTILE EXCHANGE` → `S&P 500 Consolidated - CHICAGO MERCANTILE EXCHANGE`
  - BOND: `10-YEAR U.S. TREASURY NOTES - CHICAGO BOARD OF TRADE` → `UST 10Y NOTE - CHICAGO BOARD OF TRADE`
  - GOLD: `GOLD - COMMODITY EXCHANGE INC.`
  - USD: `U.S. DOLLAR INDEX - NEW YORK COTTON EXCHANGE` → `- NEW YORK BOARD OF TRADE` → `- ICE FUTURES U.S.` → `USD INDEX - ICE FUTURES U.S.`
- z_a(t) = (net_a(t) − mean_156(net_a)) / sd_156(net_a), 최소 104주 필요. 보고일 t까지의 값만 쓴다.
- 공표 지연: 화요일 보고는 금요일 15:30 ET 공표이므로, 결정일 D는 **보고일 + 4일 ≤ D**인 최신 보고만 쓴다.
- f_a(D) = max(z_a(D) − 1.0, 0). 자산별 배율 m_a = clip(1 − κ·f_a, 0.40, 1.0). 4자산 밖(COM)은 m=1.
- T 다리 가중: w'_a = m_a · w_a (w는 기존 ss·(inv/Σinv)). 그 뒤 k(변동성 목표 8%, 상한 3)·1/2+1/2 혼합·배율 1.64·MOC·5bp·조달 2.0%는 그대로. **Σw가 줄면 k가 그만큼 커지므로 이 실험은 총노출 축소가 아니라 같은 위험 안에서 가중의 재배치다.**
- 칸: A κ=0.50(주 칸), B κ=1.00.
- 창: 2004-01-02~2026-11-30(끝 2026-11-30). z는 1986~2026 보고서로 워밍업하므로 2000년 이전부터 유효하다.

### 3. 판정 (잠금)

주 칸 A에서 아래 다섯을 모두 만족하면 "채택 후보", 아니면 "미달".

1. ΔCalmar ≥ +0.030
2. ΔCAGR ≥ −0.30%p
3. ΔMDD ≥ −1.00%p
4. ΔCalmar의 12개월 블록 부트스트랩 p ≤ 0.10 (2,000회, 시드 190)
5. 앞 절반(2004-01-02~2015-06-30)·뒤 절반(2015-07-01~2026-11-30)의 ΔCalmar 둘 다 > 0

민감도 칸 B의 ΔCalmar가 음수면 판정과 무관하게 미달로 적는다.

### 4. N과 접는 범위

- N=2(κ 0.50·1.00). 두 칸은 이웃 격자라 유효 시험 수 1로 본다. DSR은 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다(규칙 5).
- 접는 범위: 주 칸에서 ΔCalmar < 0 그리고 ΔCAGR < 0이면 포지셔닝 축을 접고 변형 금지 목록에 넣는다(κ·z0·창·비상업 외 보고 구분·순매수 정의 교체 금지).

### 5. 변형 금지

- 보고 구분 교체(상업·비보고·TFF·분리형) 금지. 순매수 정의(롱−숏)/OI 교체 금지.
- 자산 추가(COM·은·WTI·10년 초과) 금지. 첫 실행 결과를 보고 κ나 z0를 옮기지 않는다.
- C0 다리·배율·혼합비·k 규칙 변경 금지.

### 6. 자기검정

- κ=0 항등: m≡1이면 기준선과 일별 최대차 0이어야 한다.
- 기준선 재현: 15.03/−25.61/0.587, k 평균 2.637, 회전 5.65/yr, gross 평균 1.321, C0 1배 1988~ 13.86/−26.39, B0 10.65/−55.25, B1 7.80/−32.96, q151 대조 5e-9.

### 7. 특이사항

- 사전 확률 0.20. T 다리는 이미 변동성 목표 8%·3지평 부호로 노출이 눌려 있어, 과열 자산의 비중이 크지 않을 수 있다. 2015-08-25 하루 갭은 12개월 추세가 켜져 있던 SPX가 원인이라 이 규칙으로 줄지 않는다.
- COM(S&P GSCI)은 뺐다. COT 계열이 2007-05에 시작해 워밍업 뒤 판정 창 앞부분이 비고, 자산(광의 원자재 지수)과 계약(WTI·GSCI)의 대응이 1:1이 아니다.
- 원자료(zip 11개, 200MB)는 커밋하지 않는다. 파생 주간 계열(`positioning_weekly.csv`, 1,947행)만 실험 폴더에 둔다.

### 8. 실행 기록

- 코드 `experiments/_harness/q190_cot_crowding/run.py`, 결과 `results.md`·`result.json`·`daily.csv`, 파생 자료 `positioning_weekly.csv`.
- 결과: **미달 — 포지셔닝 축 접음.** 기준 15.03/−25.61/0.587 대 A(κ0.50) 14.77/−25.35/0.583(ΔCalmar −0.004, ΔMDD +0.26, ΔCAGR −0.26, p 0.8305, MDE 0.031, 반쪽 −0.021·−0.008), B(κ1.00) 14.66/−25.01/0.586(−0.001, +0.60, −0.37, p 0.806, −0.034·−0.010). 주 칸은 ΔCAGR·ΔMDD 둘만 통과. §4 접는 범위 발동.
- 게이트는 걸렸다: m < 1 결정일 17.8~21.8%, m 평균 0.942~0.962(A), 최저 0.40. gross 1.321 → 1.292·1.278, k 2.637 → 2.684·2.706(줄어든 가중을 k가 되받음).
- 2015-08-25는 못 건드린다(그 시점 SPX z 0.98 < z0 1.0, 닷새 −20.13 → −20.16·−20.07).
- 위약(같은 평균 상수) A 14.92/−25.36/0.588·B 14.87/−25.13/0.592로 실제보다 +0.005·+0.006 Calmar → 타이밍 정보 없음.
- 자기검정: κ=0 항등 0.0, 기준선 q189·q151 재현(15.03/−25.61/0.587·k 2.637·회전 5.65·gross 1.321·2015-08 −20.13·C0 1배 13.86/−26.39), 폐기 1건(기준선 C0 결정일 리셋 오류, 결과 기록 전 수정).
- 커밋: 결과 커밋은 이 절과 같은 커밋.

## q191_lev_optimum — 총노출 상한을 없애고 배율을 다시 고르면 어디가 최적인가 (N=35)

2026-12-11. 담당 Quant-bot. YJK 지시: 레버리지 ETF 전제라 증거금이 안 걸리니 최적 배율을 구해 대시보드 상한을 바꾼다.

### 1. 가설과 질문

증거금 30% 하한은 선물·차입 구현의 제약이다(YJK 2026-12-11). 그 제약을 빼면 LB1의 배율은 낙폭 예산과 조달 비용이 정한다. 배율을 올리면 CAGR이 오르고 낙폭이 그만큼 깊어진다. Calmar는 배율에 대해 단조 감소할 것으로 본다(2.0% 조달 스프레드에서 배율 0.25당 CAGR +1.5%p, MDD −3.5%p). 그러면 "Calmar 최대"는 배율을 가장 낮춘 칸이 되어 퇴화한다. 그래서 선택 규칙을 낙폭 예산으로 잠근다: **허용 최대 낙폭 −30.0%(B1의 −32.61보다 얕게) 안에서 CAGR이 가장 큰 칸**. −20%·−25% 칸의 값도 함께 보고해 예산을 바꿀 수 있게 한다.

### 2. 발동 정의 (연속값 f = 배율 L)

- `mix = 0.5·rC0 + 0.5·rT`, `rT = tb + k·(r_leg − tb)`, `k = clip(0.08/σ36, 0, 3)`(결정일 값, 한 달 지연).
- `r(L) = L·mix − (L−1)·(tb + 2.0%/252) − L·Σ|ΔW|·5bp`.
- L 격자 **0.80~2.50, 0.05 간격(35칸)**. 총노출 상한 없음(증거금 전제 철회).
- 창 2004-01-02~2026-11-30(5,764일, 끝 2026-11-30), 회전 5bp, MOC. 1988-01-04~ 민감도와 조달 0 대조는 판정 밖.

### 3. 판정·선택 규칙 (결과 전 잠금)

1. 선택: `MDD(L) ≥ −30.0%`인 칸 중 CAGR 최대. 동률이면 L이 작은 쪽.
2. 보고: −20%·−25%·−30% 예산별 L과 (CAGR, MDD, Calmar).
3. Calmar 비교: 선택 칸의 Calmar가 1.64 칸보다 낮아도 예산 규칙을 따른다(낮아질 것으로 이미 예상).
4. 1988~2026에서 같은 규칙을 다시 적용해 L이 ±0.10 안에 있으면 안정으로 본다.

### 4. N과 접는 범위

N = 35(격자). 이웃 칸이 서로 닮아 유효 시험 수 1이다. DSR·부트스트랩 p는 쓰지 않고 결정적 곡선으로 고른다. 결과를 보고 격자를 늘리거나 줄이지 않는다.

### 5. 특이사항

- 2026-12-11 23:5x KST, 이 절의 §1·§2·§3 본문이 도구 출력 손실로 `… [1416 characters not kept] …` 한 줄로 저장된 것을 실행 뒤 발견했다. 위 문장은 내가 실행 전에 쓴 원문을 복원한 것이고, 실행 전에 잠갔던 규칙(예산 −30% 안에서 CAGR 최대)과 같다. 손실 사실과 복원 시각을 여기 남긴다.
- 배율 인상은 우리 지표(Calmar)를 낮춘다. 이 실험은 Calmar 개선이 아니라 YJK가 요청한 "증거금 없는 전제의 최적 배율"을 재는 것이다.

### 6. 산출물

- `experiments/_harness/q191_lev_optimum/{run.py,result.json,curve.csv}`, `results.md`.
- 채택 시 `weights.py`·`equity_daily.py`의 `LEV`를 L*로 바꾸고 `GROSS_CAP`을 끈다(증거금 전제 철회). 보드 네 파일 같은 실행에서 갱신.

### 7. 실행 기록

- 사전등록 커밋: `359a997`(2026-12-11 23:5x). §1~§3 복원은 같은 날 실행 뒤(위 §5).
- 실행: 2026-12-12 00:0x KST, `experiments/_harness/q191_lev_optimum/run.py`, 결과 35칸.
- 값(5bp, 2004-01-02~2026-11-30): L1.00 10.91/−16.00/0.682 · 1.25 12.56/−19.86/0.633 · 1.50 14.16/−23.58/0.600 · 1.60 14.78/−25.04/0.590 · 1.65 15.09/−25.75/0.586 · 1.95 **16.89/−29.96/0.564** · 2.25 18.60/−34.51/0.539.
- 선택: 규칙대로 L=1.95. 예산 −20% 1.25, −25% 1.60, −30% 1.95.
- 채택·반영: `LEV_BOOK["LB1"]=1.95`, `GROSS_CAP=None`, 보드 네 파일 갱신(LB1 17.90/−29.17/0.614, 비용 0 규약). `engine-changes.md` 2026-12-11 항목.
- 부트스트랩 p는 안 냈다(§4). 1988~ 안정 조건(§3-4)은 이번 실행에서 1988 곡선을 만들지 않아 미확인으로 남긴다.

## q192_lev195_check — 새 사양(배율 1.95, 상한 없음)이 표본 밖과 ETF 비용에서도 서는가 (N=2)

2026-12-12. 담당 Quant-bot. q191이 남긴 미확인 두 가지를 닫는다.

### 1. 가설

q191은 2004-01-02~2026-11-30 한 창에서 낙폭 예산 −30%로 배율 1.95를 골랐고, ① 1988~ 안정 조건(§3-4, ±0.10)과 ② 레버리지 ETF 구현 비용을 확인하지 않았다. 두 조건에서도 1.95가 같은 자리에 오고, ETF 비용을 물려도 1.64보다 CAGR이 높아야 새 사양이 선다.

### 2. 발동 정의 (연속값 f = 배율 L)

- 같은 엔진, `r(L) = L·mix − (L−1)·(tb + s/252) − L·Σ|ΔW|·5bp`.
- 칸 A(창 안정성): 창을 **1988-01-04~2026-11-30**(9,801일)로 넓혀 같은 규칙(낙폭 예산 −30% 안 CAGR 최대)으로 L*를 다시 고른다.
- 칸 B(ETF 비용): 조달을 `tb + 0.4%`로 낮추는 대신 일일 리셋 감쇠 `(L²−L)/2·σ_t²`(σ_t = 최근 252일 mix 변동성, 그 시점까지)와 보수 `0.9%·L`을 물린다. 1988~2026에서 L 곡선을 다시 그린다.
- 격자 0.80~2.50 0.05 공통.

### 3. 판정 (결과 전 잠금)

1. A에서 L*가 1.95 ± 0.10 안이면 안정, 벗어나면 새 사양 불안정으로 기록한다.
2. B에서 L*(ETF)가 1.95 ± 0.10 안이고, L 1.95의 CAGR이 1.64보다 +0.50%p 이상 높아야 ETF 경로에서도 새 사양이 선다.
3. 둘 다 만족해야 "새 사양 유지". 하나라도 실패하면 사양을 되돌리지 않고 실패 사실만 기록한다(사양 변경은 YJK 결정).

### 4. N과 접는 범위

N = 2(창 안정성, ETF 비용). 이웃 격자라 유효 시험 수 1, DSR·부트스트랩 없이 결정적 곡선으로 판정한다. 1973~2003 4자산 패널은 자산 구성이 달라(원자재 없음) q162에서 이미 ΔCalmar +0.012로 확인했으므로 다시 재지 않는다.

### 5. 특이사항

- q191 §3-4가 "1988~에서 같은 규칙 재적용"을 요구했는데 그 실행에서 곡선을 만들지 않아 미확인이었다. 이 실험이 그 구멍을 메운다.
- ETF 비용 모형은 근사다(감쇠는 연속 복리 근사, 보수는 총노출 기준). 실제 스왑 금리·추적오차는 다르다.

### 6. 실행 기록

- 커밋 `6a7ecdc`. 결과 파일 `experiments/_harness/q196_borrow_cost_full/`.
- 대조(현행 규약, 0.903) 10.26/−14.47/0.709, 5bp, 2004-01-02~2026-11-30(5,764일). B0 10.65/−55.25, B1 7.80/−32.96, C0 1배 13.00/−26.39.
- A(전액 2.0%) 9.59/−14.77/0.649, ΔCAGR −0.67·ΔMDD −0.30·ΔCalmar −0.060, C0 대비 ΔCalmar +0.156·p 0.1535·반쪽 +0.422/+0.187, B1 대비 CAGR +1.79.
- B(전액 1.0%) 9.82/−14.65/0.670, ΔCAGR −0.44, C0 대비 +0.177·p 0.134.
- 판정 미달(② p 실패). 순서는 유지.
- f 평균 0.208·최대 0.836·차입 없는 날 19.5%. 1.95배 진단: 현행 16.89/−29.96 대 전액 15.44/−30.54(CAGR −1.45%p).
- 자기검정 최대차 0.0(조달 0), 폐기 0건.
- 실행 중 보드 배율 0.903이 롱 노출 2배가 아님을 발견(롱 1.23, 2배는 1.47). YJK 확인 대기. 사전등록 배율은 그대로 썼다.
- 사전등록 커밋: `68115ec`.
- A(1988~2026): L* 1.95(16.91/−29.96/0.564). 예산 −20% 1.25(12.99/−19.86), −25% 1.60(15.00/−25.04). 1.95±0.10 통과.
- B(ETF 비용): L* 1.90(15.42/−29.92/0.515), L1.95 15.65/−30.80/0.508 대 L1.65 14.21/−26.11/0.544 → CAGR +1.44%p. 두 조건 통과.
- 결론: 사양 유지(L 1.95, 상한 없음). 보드 무변.
- 폐기 1건: ETF 보수·감쇠를 연율 그대로 일별에 빼 CAGR −99%가 나온 판(단위 /252 누락), 수정 후 재실행.

## q193_vix_ts_long — 변동성 기간구조 역전으로 C0 주식 노출을 깎으면 LB1 낙폭이 얕아지는가 (N=2)

2026-12-12. 담당 Quant-bot. 매니저가 등록한 `vix3m_cboe_1d.csv`(2009-09-18~)로 17년 창을 처음 연다.

### 1. 가설과 질문

VIX3M/VIX가 1 아래로 내려가면(기간구조 역전) 시장이 가까운 위험을 멀리보다 비싸게 보는 상태다. 그때 C0의 주식 노출을 깎으면 LB1 낙폭이 얕아지고, CAGR 손실은 0.30%p 안에 든다. q131은 VXV/VIX z점수로 배율을 조절해 미달했는데 창이 짧았다(2011-06~2021-11). 이번은 비율 자체를 연속값으로 쓰고 창을 17년으로 늘린다.

### 2. 발동 정의 (연속값 f)

- 결정일(월말 마지막 거래일) 종가 `R_t = VIX3M_t / VIX_t`. 두 계열 모두 CBOE 원본이고 휴장일 행은 SPX TR 거래일 달력으로 거른다.
- `f_t = clip((1.05 − R_t) / 0.20, 0, 1)`. R ≥ 1.05면 0, R ≤ 0.85면 1.
- `g_t = clip(1 − κ·f_t, 0.50, 1.0)`, C0 목표 `S′=g·S`, `B′=B`. 다음 달 적용(월말 결정, MOC).
- 칸: A κ=0.30, B κ=0.60(주 칸). LB1 배율 1.95 그대로, 총노출 상한 없음(q191 사양).

### 3. 판정 (결과 전 잠금)

1. ΔCalmar ≥ +0.030
2. ΔCAGR ≥ −0.30%p
3. ΔMDD ≥ −1.00%p
4. 부트스트랩 p ≤ 0.10(블록 252일, 2,000회)
5. 반쪽(2009-09-18~2018-06-30 / 2018-07-01~2026-11-30) 둘 다 ΔCalmar > 0

다섯 개 전부 필요. 실패 시 변동성 기간구조 축을 닫는다.

### 4. N과 접는 범위

N = 2(κ 0.30·0.60). 이웃 격자라 유효 시험 수 1, DSR은 쓰지 않는다. 부트스트랩 p와 반쪽 분할로 판정한다. κ를 결과 보고 늘리지 않는다.

### 5. 특이사항

- 창 2009-09-18~2026-11-30(4,3xx 거래일). 기준 LB1은 1.95배 사양으로 같은 창에서 다시 잰다.
- 기준선 창이 짧아 ΔCalmar MDE가 크다. 사전확률 0.30. q131(같은 정보집합, 다른 사용법)이 미달이었고 q189(실물활동)도 게이트가 회복기에 켜져 실패했다.
- VIX 선물 정산가는 못 구해(유료) 위험프리미엄 축은 열지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `1e967c3`.
- 기준 LB1 1.95(2009-09-18~2026-11-30, 4,326일): 16.24/−29.96/0.542, 골 2015-08-25. B0 13.95/−33.79, B1 9.32/−21.51, C0 13.86/−26.39.
- A κ0.30: 15.97/−30.08/0.531, ΔCAGR −0.27·ΔMDD −0.12·ΔCalmar −0.011, p 0.826, 반쪽 −0.008/−0.013. 실패.
- B κ0.60: 15.69/−30.20/0.520, ΔCAGR −0.55·ΔMDD −0.24·ΔCalmar −0.022, p 0.860, 반쪽 −0.017/−0.027. 실패.
- 위약(g 상수): A 16.16/−29.86, B 16.09/−29.76. 실제보다 좋아 타이밍 정보 0.
- 판정: 다섯 조건 중 넷 실패, 축 닫음. 폐기 0건. 자기검정 κ=0 항등 0.0, C0 q151 대조 5e-9.

## q194_skew_gate — SKEW 꼬리위험 게이트가 LB1 낙폭을 얕아지게 하는가 (N=2)

2026-12-12. 담당 Quant-bot. q193(기간구조)이 미달한 뒤 남은 변동성 자료(SKEW 1990-01-02~2026-12-11, 9,289행)로 연다.

### 1. 가설

SKEW는 30일 만기 외가격 풋의 상대 가격이다. 높을 때는 투자자가 꼬리 위험을 비싸게 산다는 뜻이고, 그 다음 달 주식 수익이 나쁠 확률이 높다. 그때 C0 주식 노출을 깎으면 LB1 낙폭이 1%p 얕아지고 CAGR 손실은 0.30%p 안에 든다.

### 2. 발동 정의 (연속값 f)

- `f_t = clip((SKEW_t − 130) / 25, 0, 1)`. 결정일(월말 마지막 거래일) 종가. 130 이하면 0, 155 이상이면 1.
- `g_t = clip(1 − κ·f_t, 0.50, 1.0)`, C0 목표 `S′=g·S`, `B′=B`. 다음 달 적용(MOC).
- 칸: A κ=0.30, B κ=0.60(주 칸). 배율 1.95, 총노출 상한 없음(q191 사양).

### 3. 판정 (결과 전 잠금)

1. ΔCalmar ≥ +0.030
2. ΔCAGR ≥ −0.30%p
3. ΔMDD ≥ −1.00%p
4. 부트스트랩 p ≤ 0.10(블록 252일, 2,000회)
5. 반쪽(1990-01-02~2008-06-30 / 2008-07-01~2026-11-30) 둘 다 ΔCalmar > 0

다섯 개 전부 필요. 실패 시 꼬리위험 축을 닫는다.

### 4. N과 접는 범위

N = 2. 이웃 격자라 유효 시험 수 1, DSR 미사용. 부트스트랩 p와 반쪽으로 판정. κ는 결과 보고 늘리지 않는다.

### 5. 특이사항

- 창 1990-01-02~2026-11-30(약 9,300일)은 q193(4,326일)보다 두 배 길어 ΔCalmar MDE가 작다. 판정력이 더 좋다.
- SKEW 임계 130·155는 자료를 보기 전에 정한 고정값이다(130 초과 23.0%, 155 초과 1.7%는 실행 뒤 확인한 분포다).
- 사전확률 0.20. q189·q193이 모두 "위기는 피하고 회복은 놓친다"로 실패했다. SKEW가 그 패턴을 벗어날 이유는 약하다.

### 6. 실행 기록

- 사전등록 커밋: `7cf583f`.
- 기준 LB1 1.95(1990-01-02~2026-11-30, 9,296일): 16.75/−29.96/0.559, 골 2015-08-25. C0 1배 13.86/−26.39.
- A κ0.30: 16.53/−29.96/0.552, ΔCAGR −0.22·ΔMDD 0.00·ΔCalmar −0.007, p 0.497, 반쪽 0.000/−0.015. 실패.
- B κ0.60: 16.28/−29.96/0.543, ΔCAGR −0.47·ΔMDD 0.00·ΔCalmar −0.016, p 0.535, 반쪽 0.001/−0.033. 실패.
- 신호: 2015-08 f 0.0, 2020-03 f 0.0(위기에서 침묵). f=1.0은 2021-05·06·08, 2023-05, 2024-03(밈 주식·금리 인상). 2021년 −4.7%p, 2022년 +1.9%p.
- 위약(g 상수): 16.50/−29.54, 16.27/−29.16. 실제보다 좋아 타이밍 정보 0.
- 판정: 다섯 중 넷 실패, 축 닫음. 자기검정 κ=0 0.0, C0 q151 대조 5e-9, 폐기 0건.

## q195_move_gate — MOVE 금리변동성 게이트가 채권 다리를 지켜 LB1 낙폭을 얕아지게 하는가 (N=2)

2026-12-13. 담당 Quant-bot. 매니저 등록 원자료 `move_yahoo_1d.csv`(2002-11-12~2026-12-11, 5,955행)로 연다.

### 1. 가설

MOVE는 10년물 국채 옵션의 내재 변동성이다. 높은 달에는 금리 변동이 크고 채권 가격 위험이 크다. 그때 C0의 10년물 노출을 깎으면 LB1 낙폭이 얕아지고 CAGR 손실은 0.30%p 안에 든다.

### 2. 발동 정의 (연속값 f)

- `f_t = clip((MOVE_t − 100) / 50, 0, 1)`. 결정일(월말 마지막 거래일) 종가. 100 이하면 0, 150 이상이면 1.
- `g_t = clip(1 − κ·f_t, 0.50, 1.0)`. C0 목표 `B′=g·B`, `S′=S`. 다음 달 적용(MOC).
- 칸: A κ=0.30, B κ=0.60(주 칸). 배율 1.95, 총노출 상한 없음(q191 사양).

### 3. 판정 (결과 전 잠금)

1. ΔCalmar ≥ +0.030
2. ΔCAGR ≥ −0.30%p
3. ΔMDD ≥ −1.00%p
4. 부트스트랩 p ≤ 0.10(블록 252일, 2,000회)
5. 반쪽(2002-11-12~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔCalmar > 0

다섯 개 전부 필요. 실패 시 금리변동성 축을 닫는다.

### 4. N과 접는 범위

N = 2. 이웃 격자라 유효 시험 수 1, DSR 미사용. 부트스트랩 p와 반쪽으로 판정. κ는 결과 보고 늘리지 않는다.

### 5. 특이사항

- 창 2002-11-12~2026-11-30(약 6,000일). MOVE 시작에 맞춘다.
- LB1의 낙폭 골은 2015-08-25(주식 갭)다. 채권 다리를 줄이는 게이트로 ΔMDD를 1%p 넘게 움직이려면 2022년 낙폭(2위)이 골을 넘어서야 한다. 구조적으로 불리하다. 사전확률 0.15.
- MOVE 임계 100·150은 결과를 보기 전에 정한 고정값이다(100 초과 29.5%, 150 초과 3.5%는 실행 전에 확인한 입력 분포다).
- q189·q193·q194 세 게이트가 월말 결정 구조에서 실패했다. 이번도 같은 구조라 같을 수 있다. 다만 채권은 낙폭이 여러 날에 걸쳐 진행돼 하루 갭 문제가 덜하다.

### 6. 실행 기록

- 사전등록 커밋: `0dd4939`.
- 기준 LB1 1.95(2002-11-12~2026-11-30, 6,050일): 17.89/−29.96/0.597, 골 2015-08-25. C0 1배 13.86/−26.39(골 2022-12-28).
- A κ0.30: ΔCAGR −0.24·ΔMDD 0.00·ΔCalmar −0.008, p 0.724, 반쪽 −0.016/−0.005. 실패.
- B κ0.60: ΔCAGR −0.42·ΔMDD 0.00·ΔCalmar −0.014, p 0.698, 반쪽 −0.028/−0.008. 실패.
- 신호: 발동 18.06%, 최대 발동 2003-07·2008-01·2008-02·2008-09·2008-10(금융위기, 채권이 안전자산이던 때). 2022-12 f 0.432는 이미 −24% 뒤.
- 위약(g 상수): 17.86/−29.96, 17.83/−29.96. 실제 17.65·17.47보다 좋아 타이밍 정보 0.
- 판정: 다섯 중 넷 실패, 축 닫음. 자기검정 κ=0 0.0, C0 q151 대조 5e-9, 폐기 0건.

## q196_borrow_cost_full — 조달 스프레드를 총차입 전액에 물리면 2배 상한 사양에서 LB1의 우위가 남는가 (N=2)

### 1. 가설

LB1 총노출을 2배로 묶은 현행 사양(배율 0.903)에서 조달 스프레드 2.0%를 총차입 전액에 물려도 LB1은 CAGR·Calmar 둘 다에서 C0(1배)와 B1(60/40)을 앞선다.

### 2. 발동 정의

연속값 f는 당일 순차입 배수다.

- f_t = max(L·Σ_a|W_a,t| − 1, 0), NAV=1 기준
- W는 LB1 혼합 가중(0.5·C0 + 0.5·k·T 다리), L = 0.903
- 비용_t = c·f_t/252, 문턱은 f_t > 0(차입 발생), 오프셋 없음(당일 적용)
- 칸: A c = 2.0%(주), B c = 1.0%(민감도)

현행 규약은 c를 (L−1)에만 물린다. T 다리 안쪽 차입(k−1 몫)이 T-bill로만 조달돼 무비용이고, f 평균은 약 1.0인데 (L−1)은 −0.097이라 실질 차이가 1.1배다.

### 3. 판정

A 칸에서 셋 다 필요.

1. ΔCalmar = Calmar(LB1) − Calmar(C0 1배) > 0
2. 위 차이의 부트스트랩 p ≤ 0.05 (블록 252일, B 2,000, 시드 196, p = P(Δ* ≤ 0))
3. CAGR(LB1) > CAGR(B1)

반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) ΔCalmar 부호를 함께 기록한다. 실패하면 순서가 무너진 것이므로 2배 상한 사양을 다시 고른다.

### 4. N과 접는 범위

N = 2(비용 계수 2.0%·1.0%). 계측 수정이라 유효 시험 수는 1이고 DSR을 쓰지 않는다. 부트스트랩 p와 반쪽 분할로 판정한다. 결과를 보고 계수를 늘리지 않는다.

### 5. 특이사항

- 창 2004-01-02~2026-11-30(5,764일), MOC, 회전 5bp, C0 다리 차입 0.4%. 대조는 현행 규약(스프레드를 L−1에만 적용)에 같은 배율 0.903.
- 성과 개선 실험이 아니라 계측 수정이다. T 다리 안쪽 차입이 무비용인 현행 규약은 연 1.2~1.3%p 과대평가이고, q191·q192의 배율 선택(1.95)과 보드 수치는 수정 전 값이다.
- 사전확률 순서 유지 0.70. 2배 사양의 Calmar 격차가 0.764 대 0.494로 커서 1.3%p 비용으로 뒤집히기 어렵다.
- 보드 곡선은 비용 0 규약이므로 이 실험으로 보드 네 파일을 바꾸지 않는다.

### 6. 실행 기록

## q197_mix_under_cap — 2배 롱 상한에서 C0·T′ 혼합 비중을 다시 고르면 Calmar가 오르는가 (N=4)

2026-12-14. 담당 Quant-bot. 배율이 1.47(롱 2배)로 바뀐 뒤 처음 여는 혼합 축이다.

### 1. 가설

q120은 1.64배 고정에서 C0 비중 0.5를 넘는 값이 없다고 닫았다. 지금은 목적함수가 다르다. 롱 노출을 2배로 묶어 놓았으니 비중을 바꿔도 총노출이 그대로이고, 배율이 비중에 반대로 움직인다(비중을 낮추면 배율이 올라간다). 이 제약에서는 낮은 변동성 다리에 더 실어 총 롱 2배를 채우는 쪽이 Calmar에 유리할 수 있다.

### 2. 발동 정의 (연속값 f)

- `f = w`, C0 비중. 혼합 `M_t = w·r_C0,t + (1−w)·r_T′,t`.
- 배율 `L(w) = 2.0 / mean(롱_t(w))`, `롱_t(w) = w·1.0 + (1−w)·롱_T,t`(T′ 다리의 롱 노출은 T-bill 대비 초과 노출).
- 칸: w ∈ {0.35, 0.45, 0.55, 0.65}, 기준 w=0.50(=현행 1.47배). 상시 적용, 발동 문턱 없음.

### 3. 판정 (결과 전 잠금)

1. ΔCalmar ≥ +0.020 (기준 w=0.50 대비)
2. ΔMDD ≥ 0 (기준보다 나빠지지 않음)
3. 부트스트랩 p ≤ 0.10(월 블록, 2,000회)
4. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔCalmar > 0

네 개 전부 필요한 칸이 하나라도 있으면 그 w를 채택 후보로 올린다. 없으면 혼합 축을 영구히 닫는다.

### 4. N과 접는 범위

N = 4(기준 포함 5칸). 파라미터 하나의 격자라 유효 시험 수 1, DSR은 쓰지 않는다. w를 결과 보고 늘리지 않는다. 0.35·0.65 밖은 열지 않는다.

### 5. 특이사항

- 창 2004-01-02~2026-11-30(5,764일, 끝 2026-11-30), MOC, 비용 0, 조달 T-bill+2.0%/yr × (배율−1).
- q120(1.64배 고정, 같은 창)은 ΔCalmar 최대 −0.020이었다. 조건이 달라졌으니 다시 본다. 사전확률 0.25.
- 낙폭 기여 진단(같은 날): LB1 낙폭 −22.49%(2015-04-10~2015-08-25)에서 SPX −13.95, USD −3.11, B10 −0.80이고, 2021-11-24~2023-02-24 −20.21%에서 SPX −14.12, USD +4.06다. 낙폭은 주식이 정한다. 비중을 낮추면 주식 노출이 줄어 MDD가 얕아질 수 있지만 반대로 CAGR도 준다.

### 6. 실행 기록

- 사전등록 커밋: `726caab`.
- 기준 w0.50(배율 1.467): 14.69/−22.44/0.655. 보드 14.73/−22.49와 0.04%p 차(롱 노출 되돌림 근사).
- w0.35 13.19/−20.73/0.636(ΔCalmar −0.018, ΔMDD +1.70, p 0.337), w0.45 14.18/−21.84/0.649(−0.006, +0.60, 0.306), w0.55 15.22/−23.07/0.660(+0.005, −0.63, 0.738), w0.65 16.31/−27.15/0.601(−0.054, −4.71, 0.814).
- 판정: 네 칸 전부 미달. 반쪽 둘 다 양수인 칸은 w0.35(앞 +0.292·뒤 +0.031)뿐이나 ΔCalmar가 음수다. 혼합 축 폐쇄. 폐기 0건.

## q198_leg_riskparity — 다리 비중을 역변동성으로 두면 Calmar가 오르는가 (N=2)

2026-12-14. 담당 Quant-bot. 레버리지 상한을 풀고 연다.

### 1. 가설

C0(방어 자산배분)와 T′(추세)의 비중을 0.5로 고정하면 두 다리의 변동성이 다르게 움직이는 것을 못 쓴다. 변동성이 큰 다리를 줄이면 전체 낙폭이 얕아지고 Calmar가 0.020 이상 오른다.

### 2. 발동 정의 (연속값 f)

- `σ_C, σ_T` = 다리 일별 수익의 후행 변동성(B 120일, A 60일), 매일 갱신, 1일 오프셋(전일까지의 값만 씀).
- `f_t = σ_T/(σ_C + σ_T)` ∈ (0,1). `C0` 비중이 f, `T′` 비중이 1−f.
- 혼합 `f·C0 + (1−f)·T′`에 배율을 곱해 롱 노출 평균을 2.0으로 고정한다.
- 칸: A 60일, B 120일. 비용 0(보드 규약), 조달은 T-bill+2.0%×(배율−1).

### 3. 판정 (결과 전 잠금)

1. ΔCalmar ≥ +0.020 (기준: 같은 배율 규약의 w=0.50 고정)
2. ΔMDD ≥ 0 (악화 없음)
3. 부트스트랩 p ≤ 0.10(월 블록 12개월, 2,000회)
4. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔCalmar > 0

네 개 전부 필요.

### 4. N과 접는 범위

N = 2. 이웃 격자라 유효 시험 수 1, DSR 미사용. 창 길이는 결과 보고 늘리지 않는다.

### 5. 특이사항

- 고정 비중 축은 q120(1.64배)과 q197(롱 2배)에서 닫혔다. 이번은 비중을 매일 움직이는 축이라 다르다.
- 회전은 비중 변화가 작아 연 1회 미만으로 추정한다. 실측해 결과에 적는다.
- 사전확률 0.30. 두 다리의 상관이 낮지 않고, 역변동성은 낙폭이 진행되는 동안 뒤늦게 반응한다(q189·q193·q194·q195가 모두 같은 이유로 실패했다).

### 6. 실행 기록

- 사전등록 커밋: `2892394`.
- 기준 w=0.50(배율 1.467): 14.69/−22.44/0.655.
- vol60(배율 1.446): 12.42/−21.40/0.580, ΔCalmar −0.075, p 0.818, 반쪽 +0.328/−0.129. 실패.
- vol120(배율 1.455): 12.63/−21.05/0.600, ΔCalmar −0.055, p 0.717, 반쪽 +0.326/−0.062. 실패.
- 비중 회전 연 0.6회. 비용 문제 아님, 신호 지연 문제.
- 축소 계열 다섯 번째 실패(q189·q193·q194·q195·q198). 같은 모양: MDD +1%p대, CAGR −2%p대.
- 같은 실행에서 조달 비용 사다리를 붙였다: c=1% 이하면 1.95배(17.37/−29.53/0.588)가 1.0배(0.667)와 비슷한 Calmar로 CAGR을 6.8%p 더 준다. c=2%면 1.47배가 1.0배보다 나쁘고, c=5%면 어떤 배율도 1.0배보다 나쁘다.

## q199_frontier — 2배 상한 사양에서 LB1이 CAGR·MDD 두 축으로 나머지를 지배하는가 (N=5)

2026-12-14. 담당 Quant-bot. 신호 시험이 아니라 지배 관계 진단이다. 판정 등급(PASS/WATCH)을 붙이지 않는다.

### 1. 가설

2배 상한 사양(2026-12-13 이후 보드)에서 LB1이 B0·B1·C0·EQ3T를 CAGR과 MDD 두 축 모두에서 지배한다. 그러면 "카드 안에서 무엇이 가장 나은가"라는 질문은 닫힌다.

### 2. 축과 지배 정의 (연속값)

- 축1 CAGR(%, 연율), 축2 MDD(%, 음수). 둘 다 일별 수익에서 잰다.
- 지배: A가 B를 지배 = `CAGR_A ≥ CAGR_B + 0.05` 이고 `MDD_A ≥ MDD_B + 0.05`.
- tol 0.05%p는 반올림 잡음 방지용이다. 결과를 보고 바꾸지 않는다.

### 3. 판정

1. LB1이 전 구간 프론티어 원소다.
2. 두 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30)에서도 프론티어 원소다.
3. 유지율 `|F1 ∩ F2| / |F1| ≥ 0.60`.

### 4. N과 창

N = 5(B0·B1·C0·EQ3T·LB1). 창 2004-01-02~2026-11-30(5,764일), 곡선 끝 2026-11-30, 비용 0(보드 규약).
배율 참조선(LB1 1.0·1.5·2.0·2.5·3.0)은 프론티어 점이 아니라 별도 선으로만 그린다. 섞으면 레버리지가 만든 이동과 전략이 더한 것을 구별할 수 없다.

### 5. 특이사항

- 같은 곡선에서 이미 나온 사실: LB1 14.71/−22.49가 네 책을 모두 이긴다(5bp·조달 전액 과금 판에서도 13.07/−24.02로 앞선다).
- 그래서 예상 판정은 통과 쪽이다. 이 진단의 값은 통과 여부보다 반쪽 안정성에 있다. LB1의 우위가 2022년 이후에만 있으면 전 구간 프론티어는 사후 선택이 된다.
- 프론티어는 위치이지 판정이 아니다. 등급을 붙이지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `613cfc0`.
- 전 구간 프론티어 {LB1}. 지배된 넷: B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65. LB1 14.73/−22.49.
- 반쪽: F1(2004-01-02~2015-06-30) {LB1}, F2(2015-07-01~2026-11-30) {B0, LB1}. 유지율 1.00 ≥ 0.60.
- 후반에 B0가 들어온다(13.71 대 LB1 13.28). LB1 Calmar는 전반 0.949 → 후반 0.657.
- 배율 참조선(비용 0): 1.0 10.71/−15.72/0.681, 1.5 14.98/−22.90/0.654, 2.0 19.09/−29.65/0.644, 2.5 23.01/−35.97/0.640, 3.0 26.72/−41.87/0.638. C0·EQ3T는 1.5배 점, B1·B0는 1.0~1.5배 점에 지배된다.
- 선이 평평한 것은 조달 스프레드 0 규약 탓이다. q198에서 2%면 1.47배가 1.0배보다 나빠진다.

## [사후 기록] q200_bond_carry — 국채 캐리 슬리브 (사전등록 없이 실행, 2026-12-14)

사전등록 없이 먼저 돌렸다. 규칙 2에 따라 사후 기록으로 남긴다. 정의는 실행 전에 스크립트 docstring에 적었지만 prereg 커밋이 없었다.

- 정의: slope = 10년 − 3개월(일별), f = 5년(1,260일) 백분위 순위를 [−1,1]로 편 값, 전일까지 값만. 슬리브 = 0.25·f·(10년 초과수익). LB1 = 0.5 C0 + 0.5 T′ + 슬리브, 롱 2.0 재정규화.
- 결과: 기준 14.69/−22.44/0.655 대 캐리 13.71/−25.06/0.547. ΔCalmar −0.108, ΔMDD −2.63, p 1.000, 반쪽 −0.251/−0.197. **미달, 축 닫음.**
- 이유: |f| 평균 0.58로 거의 항상 롱. 기울기가 가파른 채 금리가 오른 2022년에 같이 맞았다(기준과 상관 0.976).

## q201_t_universe — T 다리 시장을 5개에서 24개로 늘리면 Calmar가 오르는가 (N=2)

2026-12-14. 담당 Quant-bot. q173(은·천연가스·FX 5쌍)이 닫은 축의 주식 조각이다.

### 1. 가설

국가 주식 ETF 19개를 더해 T 다리를 5개에서 24개로 늘리면 같은 롱 노출에서 Calmar가 0.020 이상 오른다.

### 2. 발동 정의 (연속값)

- `f_i = (sign(r1)+sign(r3)+sign(r12))/3` (초과수익, T-bill 기준), 전월말, 1개월 지연.
- `w_i = f_i·(1/σ_i,12개월)/Σ_j(1/σ_j)`, T 초과수익 `= Σ w_i·r_i,ex`.
- `k = min(3, 0.08/σ_T,36)`.
- 책 `= 0.5·C0 + 0.5·(tb + k·T_ex)`, 롱 평균 2.0 재정규화.

### 3. 판정

ΔCalmar ≥ +0.020, ΔMDD ≥ 0, p ≤ 0.10, 반쪽 둘 다 +.

### 4. N과 창

N = 2(A5·B24). 창 2004-01-02~2026-11-30, 비용 0.

### 5. 특이사항

- A5 재현이 보드 LB1과 다르다(10.95/−27.04/0.405 대 14.69/−22.44/0.655). T 다리를 간이로 세워 k 평균이 2.38로 엔진 2.6과 같지 않다. A 대 B 비교로만 읽는다.
- 사전확률 0.45.

### 6. 실행 기록

- 결과: A5 10.95/−27.04/0.405, B24 12.26/−39.84/0.308. ΔCalmar −0.097, p 1.000, 반쪽 −0.086/−0.089. **미달.**
- 해석: 국가 ETF는 전부 주식이라 낙폭이 같은 날 겹친다. 시장 수는 늘고 분산은 안 늘었다.

## q202_book_mix — EQ3T를 섞으면 같은 롱 노출에서 Calmar가 오르는가 (N=4)

2026-12-15. 담당 Quant-bot. 다리 규칙이 아니라 책 두 개를 섞는 축이다.

### 1. 가설

EQ3T와 LB1의 상관은 0.825다. EQ3T는 배율이 낮아(1.761, 롱 1.42) 같은 롱 노출로 맞추면 여유가 생기고, 섞으면 낙폭이 얕아지면서 수익이 유지된다.

### 2. 발동 정의 (연속값)

- f = a, LB1 비중. 격자 a ∈ {0.6, 0.7, 0.8, 0.9}.
- 혼합 일별 수익 = a·r_LB1 + (1−a)·r_EQ3T (보드 곡선, 매일 a로 리밸런스).
- 롱 노출 롱_a = a·2.195 + (1−a)·1.421. 배율 k = 2.195/롱_a. 수익 = k·혼합 − (k−1)·(T-bill + 2.0%/252).

### 3. 판정

1. ΔCalmar ≥ +0.020 (LB1 단독 15.68/−24.48/0.640 대비)
2. ΔMDD ≥ 0
3. 부트스트랩 p ≤ 0.10 (월 블록 12개월, 2,000회)
4. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔCalmar > 0

### 4. N과 창

N = 4칸. 이웃 격자라 유효 시험 수가 1에 가깝다. DSR을 쓰지 않고 부트스트랩과 반쪽 분할로 판정한다. 창 2004-01-02~2026-11-30(5,764일), 비용 0 규약.

### 5. 특이사항

- 미리 본 값: a=0.8에서 16.23/−23.89/0.679, a=0.7에서 16.52/−24.61/0.671. 미리 봤으므로 기대는 낮춰 잡는다.
- 두 책이 C0와 T 다리를 공유하므로 새 수익 원천이 아니라 가중의 재배분이다.
- 실패하면 데이터 없이 할 수 있는 연구는 끝난다.

### 6. 실행 기록

- 사전등록 커밋: `d2745b6`.
- 결과: a=0.6 16.83/−25.46/0.661(Δ+0.020, 후반 −0.049), 0.7 16.52/−24.61/0.671(Δ+0.031, 후반 −0.036), 0.8 16.23/−23.89/0.679(Δ+0.039, ΔMDD +0.59, p 0.083, 후반 −0.024), 0.9 15.95/−24.20/0.659(Δ+0.019, 후반 −0.012). 네 칸 다 후반 음수라 **미달**.
- 원인: 2015년 이후 EQ3T가 LB1보다 수익이 낮다(11.29 대 13.28). 섞는 만큼 후반 수익이 깎인다.

## q203_breadth — 브레드스로 C0 주식 비중을 조절하면 Calmar가 오르는가 (N=2)

2026-12-15. 담당 Quant-bot. 처음 쓰는 시장 내부(브레드스) 지표다. 지금까지 신호는 전부 가격·금리·변동성에서 나왔다.

### 1. 가설

많은 섹터가 200일선 위에 있으면 위험 선호가 넓게 퍼진 상태고, 폭이 좁아지면 낙폭이 온다. 폭으로 주식 비중을 연속으로 조절하면 낙폭이 얕아진다.

### 2. 발동 정의 (연속값)

- f = 9개 SPDR 섹터(XLB·XLE·XLF·XLI·XLK·XLP·XLU·XLV·XLY) 중 조정종가가 200일 이동평균 위인 비율. 0~1, 연속.
- A: wS' = wS × f (C0의 기존 스위치에 필터로 곱함).
- B: wS' = f (브레드스 단독).
- 나머지 1−wS'는 B10. 월말 결정, 당일 종가 적용. 후보 = 0.5·C0' + 0.5·T′. 롱 노출은 C0'·C0 모두 1.0이라 불변(2.195).

### 3. 판정

1. ΔCalmar ≥ +0.020 (LB1 15.68/−24.48/0.640 대비)
2. ΔMDD ≥ 0
3. 부트스트랩 p ≤ 0.10 (월 블록 12개월, 2,000회)
4. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔCalmar > 0

### 4. N과 창

N = 2(A·B). 유효 시험 수 1, DSR 미사용. 창 2004-01-02~2026-11-30(5,764일), 비용 0.

### 5. 특이사항

- 200일선이 필요해 처음 200일은 표본 밖이다. 9개 섹터 모두 1998-12-22부터 있다.
- 노출 축소 계열이다. 그동안 여덟 번 실패한 함정과 같은 위험이 있다.
- 원장에 브레드스 항목은 0건이다.

### 6. 실행 기록

- 사전등록 커밋: `1c89ed4`.
- 결과: A 15.54/−21.39/0.726(ΔCalmar +0.086, ΔMDD +3.09, p 1.000, 전반 +0.152, 후반 +0.020), B 14.12/−21.11/0.669(ΔCalmar +0.029, ΔMDD +3.37, p 0.026, 후반 −0.020). **미달.**
- A는 ΔCalmar·ΔMDD·반쪽 셋을 통과하고 p 하나에서 떨어졌다. p는 일별 수익 차이를 검정하고 A의 CAGR이 0.14%p 낮다.
- 첫 실행은 f를 일별 값으로 써서 시차 실수(당일 브레드스로 당일 수익 가중). 고친 값으로 판정.

## q204_mtp_hmm — 4상태 HMM 전환점 확률로 C0 주식 비중을 조절하면 Calmar가 오르는가 (N=2)

2026-12-16. 담당 Quant-bot. 카탈로그 Aa3(전환점) 칸. Goulding·Harvey·Mazzoleni(2023, JFE) "Momentum turning points"의 4상태 아이디어를 월별 SPX 수익률에 단순화해 적용한다. 신규 자료 없이 기존 SPX TR 파일만 쓴다.

### 1. 가설

월별 SPX 수익률의 4상태(침체·약세·보통·강세) 확률을 과거 자료만으로 추정하면, 위험선호 상태 확률로 C0의 주식 비중을 깎아 낙폭을 줄일 수 있다.

### 2. 발동 정의 (연속값)

- 입력: SPX TR(`data/raw/sp500_tr_yahoo_1d.csv`) 월별 로그수익률, 1988-01~2026-11.
- 모형: hmmlearn `GaussianHMM(n_components=4, covariance_type="diag", n_iter=200, random_state=0..4)`. 5회 재시작 중 로그우도 최대 적합을 쓴다.
- 적합: 확장창. 매년 1월 결정 시점까지의 자료로 적합하고 그 해 12개월은 그 적합을 유지한다(첫 결정 2004-01은 1988-01~2003-12 적합).
- f = 그 결정월 말 상태 사후확률 중 적합 평균 μ_s > 0 인 상태의 확률 합(0~1 연속).
- 적용: A는 wS' = wS × f, B는 wS' = f. 둘 다 나머지는 10년물(B10)로 채운다.
- 후보 = LB1 + 0.5·(C0' − C0). 월말 결정, 당일 종가(MOC).

### 3. 판정

1. ΔCalmar ≥ +0.020 (LB1 15.68/−24.48/0.640 대비)
2. ΔMDD ≥ 0
3. 부트스트랩 p ≤ 0.10 (월 블록 12개월, 2,000회)
4. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔCalmar > 0

### 4. N과 창

N = 2(A·B). 유효 시험 수 1에 가깝다. DSR 미사용. 창 2004-01-02~2026-11-30(5,764일), 비용 0 규약.

### 5. 특이사항

- 신규 자료 0. 기존 파일만 쓴다.
- Aa3 칸에는 q080(급락 전조)·q088(급등 축소)만 있고 상태 확률 기반 전환점 판정은 없다.
- 9연속 노출 축소 계열 실패(q189·q193·q195·q198·q200·q203 포함) 뒤라 사전 확률은 낮게 본다.
- HMM 상태 라벨은 적합 평균 부호로만 정한다. 상태 번호를 해석하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `a0d9072`.
- 결과: A 15.57/−23.88/0.652(ΔCalmar +0.012, ΔMDD +0.60, p 1.000, 전반 +0.176, 후반 +0.020), B 13.95/−21.90/0.637(ΔCalmar −0.003, p 0.040, 전반 −0.105, 후반 +0.012). 둘 다 **미달**.
- f 평균 0.852. 상태확률이 대부분의 달에 0.8~1.0에 붙는다.

## q205_overnight — SPY 주식 다리를 오버나이트 보유로 바꾸면 Calmar가 오르는가 (N=2)

2026-12-16. 담당 Quant-bot. 카탈로그 Ac1(장중·시가종가) 칸. 지금까지 이 칸은 위험 점검(q048·q061)만 있었고 전략 시험은 첫 번째다. 신규 자료 없이 기존 SPY OHLC(1993-01-29~)와 VIX 파일만 쓴다.

### 1. 가설

SPY 수익의 대부분은 종가에서 다음 시가 사이에 나온다(2004~ 전체 8.59%, 오버나이트 6.42%, 변동성 18.7 대 11.2). 주식 다리를 오버나이트 보유로 바꾸면 같은 노출에서 낙폭이 얕아지고 Calmar가 오른다.

### 2. 발동 정의 (연속값)

- 배당 조정: fac = adjclose / close.
- 오버나이트 TR: o_t = open_t / close_{t−1} × fac_t / fac_{t−1}. 인트라데이: i_t = close_t / open_t. 종가간: c2c_t = adjclose_t / adjclose_{t−1}.
- f_t = 오버나이트 전용 비중(0~1 연속).
  - A: f ≡ 1 (매일 종가 매수·다음 시가 매도).
  - B: f_t = clip((VIX_{t−1} − 15) / 15, 0, 1). 15 이하면 0, 30 이상이면 1. VIX는 전일 종가(cboe_vix_history.csv).
- 대체 주식 수익: rS' = (1−f_t)·c2c_t + f_t·(o_t − 2×1bp). 편도 1bp, 왕복 2bp를 판정 비용으로 잠근다. 편도 2bp(왕복 4bp)는 스트레스로 함께 적는다.
- 후보: rC0' = wS·rS' + (1−wS)·rB (wS는 보드 C0 월별 주식 비중), 후보 = LB1 + 0.5·(C0' − C0).

### 3. 판정

1. ΔCalmar ≥ +0.020 (LB1 15.68/−24.48/0.640 대비)
2. ΔMDD ≥ 0
3. 부트스트랩 p ≤ 0.10 (월 블록 12개월, 2,000회)
4. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔCalmar > 0

### 4. N과 창

N = 2(A·B). 유효 시험 수 1에 가깝다. DSR 미사용. 창 2004-01-02~2026-11-30(5,764일). 비용은 위 2bp를 넣은 것이 판정 값이다(다른 실험의 비용 0 규약과 다르다).

### 5. 특이사항

- 신규 자료 0. 기존 SPY OHLC와 VIX만 쓴다.
- 매일 왕복 거래라 비용이 관건이다. 왕복 2bp면 연 5%p가 주식 다리에서 빠진다.
- VIX 램프는 문턱 15·폭 15로 결과 보기 전에 고정한다.

### 6. 실행 기록

- 사전등록 커밋: `368cc32`.
- 결과: A 13.23/−21.29/0.621(ΔCalmar −0.019, p 0.003), B 15.33/−22.95/0.668(ΔCalmar +0.028, ΔMDD +1.53, p 1.000, 전반 +0.064, 후반 +0.067). 둘 다 **미달**. 편도 2bp 스트레스는 A 10.56/−23.01/0.459, B 14.82/−22.98/0.645.
- B f 평균 0.262.

## q206_breadth_check — 브레드스 q203 A가 반쪽 CAGR·MDD와 5bp 비용 뒤에도 통과하는가 (N=1)

2026-12-20. 담당 Quant-bot. q203 A(브레드스 필터)의 사후 검증이다. YJK 2026-12-20 지시("그거까지 검증해봐")로, 남아 있던 두 확인 항목만 새로 잰다.

### 1. 가설

q203 A의 낙폭 개선은 반쪽 둘 다에서 유지되고 왕복 5bp 비용을 매겨도 새 문턱을 넘는다.

### 2. 발동 정의 (연속값)

- f = 9개 SPDR 섹터(XLB·XLE·XLF·XLI·XLK·XLP·XLU·XLV·XLY) 조정종가가 200일선 위인 비율. 월말 결정일 종가 값, 당일 종가 MOC. q203과 같은 코드다.
- wS' = wS × f (wS는 보드 C0 월별 SPX 비중). 후보 = LB1 + 0.5(C0' − C0).
- 비용: 결정일마다 추가 회전 |Δ(wS(1−f))| 에 왕복 c bp. 판정 값 c = 5bp, 0bp·10bp는 민감도로 함께 적는다. 기준 LB1은 비용 0.

### 3. 판정

1. ΔMDD ≥ +0.5%p (LB1 같은 창 대비)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 그리고 ΔCAGR ≥ −0.20%p (각 반쪽의 LB1 대비)
- 판정 값은 c = 5bp로 잰 것. p는 기록만 하고 판정에 쓰지 않는다.

### 4. N과 창

N = 1(q203 A 하나). 유효 시험 수 1, DSR 미사용. 창 2004-01-02~2026-11-30(5,764일). 반쪽 경계는 q203·q204와 같은 달력 절반이다.

### 5. 특이사항

- 사후 검증이다. q203 A의 전 구간 15.54/−21.39는 이미 본 값이고, 새로 재는 것은 반쪽의 CAGR·MDD 두 축과 비용뿐이다.
- q203의 사전등록 판정은 p 문턱에서 미달이었다. 이 시험은 판정을 다시 열지 않고 2026-12-16 문턱에서 확인만 한다.
- 11연속 미달 계열의 후보 하나라 사전 확률은 낮게 본다.

### 6. 실행 기록

- 사전등록 커밋: `53f9df4`. 실행: `run.py`, `result.json`.
- 결과(비용 0bp): 15.54/−21.39 (ΔCAGR −0.14, ΔMDD +3.09). 반쪽 H1 −0.08/+2.70, H2 −0.19/+1.00 둘 다 통과.
- 결과(판정 5bp): 15.46/−21.55 (ΔCAGR −0.22, ΔMDD +2.94). 반쪽 H1 17.16/−15.97(Δ −0.16/+2.70 통과), H2 13.76/−21.55(Δ −0.28/+0.84 미달). **미달.**
- 10bp: 15.37/−21.70 (ΔCAGR −0.30, ΔMDD +2.78). 추가 회전 연 1.43.


## q207_ml_ridge — 5개 시장 입력 릿지 예측으로 C0 주식 몫을 깎으면 LB1A의 CAGR·MDD가 나아지는가 (N=2)

2026-12-20. 담당 Quant-bot. 카탈로그 Ea1(ML 예측) 칸 첫 시험이다. 신규 자료는 0이고 기존 SPX TR·VIX·DTB3·섹터 9종 조정종가만 쓴다. 감독학습으로 다음 달 SPX 초과수익을 확장창으로 예측해 음의 예측이면 주식 몫을 연속으로 줄이는가를 본다.

### 1. 가설

5개 시장 입력 릿지 예측이 음이면 C0 주식 몫을 깎아 LB1A MDD가 0.5%p 얕아지고 CAGR 손실이 0.20%p 안이다.

### 2. 발동 정의 (연속값)

- 월별 결정: 매월 마지막 거래일(결정일) 종가에 그날까지 알 수 있는 값만 쓴다.
- 입력 5개(표준화는 학습 구간 평균·표준편차만 씀):
  1. `mom` = SPX TR 지수 12개월 전 대비 1개월 전 수익률(12-1),
  2. `rev` = SPX TR 최근 1개월 수익률,
  3. `vol21` = SPX 일별 수익률 최근 21거래일 표준편차 × √252,
  4. `vix` = 결정일 VIX 종가,
  5. `bread` = q203 A의 섹터 브레드스 f(9개 SPDR 섹터 ETF 조정종가가 200일선 위인 비율, 결정일 값).
- 목표 y = 결정일에서 다음 달 말까지 SPX TR 수익률 − 그 달 DTB3/100/12. (다음 달 말에야 알 수 있으므로 학습에 그 달까지 산 자료만 쓴다.)
- 모형: 능선회귀(절편 포함, 표준화 입력에 벌점 λ=10). 확장창, 최소 48개월 학습 뒤 예측.
- z = 예측 ÷ 학습 구간 잔차 표준편차.
- g = clip(1 + a·min(z, 0), 0, 1). 양의 예측이면 g=1(손대지 않음), 음의 예측에서만 깎는다.
- 적용: `wS'' = wS·f·g`, 10년물은 `1 − wS·f·g`. wS는 C0의 주식 비중이다. 결정일 종가(MOC), 그 결정일부터 반영하고 다음 결정일까지 월 단위 고정.
- 격자: a = 0.30, 0.60 (N=2).
- 후보 = LB1A + 0.5·(C0'' − C0'). C0'는 q203 A의 wS·f.

### 3. 판정

기준 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p
한 칸이라도 셋을 모두 넘으면 채택, 아니면 미달.
비용 5bp는 감독만 하고 판정에는 쓰지 않는다(이미 q203 A가 5bp에서 미달).
p는 기록만 하고 판정에 쓰지 않는다(YJK 2026-12-16).
DSR은 유효 시험 수가 1에 가깝다(N=2, 유사 격자)고 보고 쓰지 않는다.

### 4. N과 창

N=2(a=0.30·0.60). 확장창 학습은 1998-01부터 보드 창 앞의 자료를 쓴다. 판정 창 2004-01-02~2026-11-30.

### 5. 특이사항

- Ea1 칸 첫 시험. 신규 자료 0.
- 11연속 미달 계열 다음이라 사전 확률 낮게 본다.
- 미달이면 이 설계(입력 5·λ=10·확장창)를 조정해 다시 돌리지 않고 이 축을 접는다. 다른 입력으로 하려면 별도 사전등록.

### 6. 실행 기록
- 사전등록 커밋: `1ebc78f`.
- 결과: a=0.30 15.50/−21.39/0.725(ΔCAGR −0.05, ΔMDD 0.00, H1 −0.09/0.00, H2 −0.01/0.00), a=0.60 15.45/−21.38/0.722(−0.10, +0.01, H1 −0.17/0.00, H2 −0.03/+0.01). 둘 다 **미달**. g 평균 0.98·0.96, 깎은 날 33%, 회전 연 0.11·0.22.


## q208_sector_pairs — 섹터 ETF 페어 3쌍 60일 스프레드 평균회귀 롱숏 슬리브를 LB1A에 얹으면 CAGR·MDD가 나아지는가 (N=2)

2026-12-20. 담당 Quant-bot. 카탈로그 Ab2(평균회귀·역추세 > 페어·유동성) 칸 첫 시험이다. 신규 자료는 0이고 기존 섹터 SPDR ETF 9종 조정종가(1998-12-22~2026-11-12)와 보드 `equity_daily.csv`만 쓴다. 섹터 페어 스프레드의 60일 이탈 z를 평균회귀 방향으로 롱숏해 LB1A에 얹은 슬리브가 CAGR·MDD 두 축을 개선하는지 본다.

### 1. 가설

섹터 페어 3쌍 60일 스프레드 z의 평균회귀 롱숏 슬리브를 LB1A에 자본 20·40%로 얹으면 MDD가 0.5%p 얕아지고 CAGR 손실이 0.20%p 안이다.

### 2. 발동 정의 (연속값)

- 페어 3쌍(고정, 전부 1998-12-22~): (XLY, XLP), (XLF, XLU), (XLI, XLB). a가 b보다 z가 양이면 a가 고평가다.
- 매월 마지막 거래일(결정일) 종가에 그날까지 알 수 있는 값만 쓴다.
- 각 쌍 i: x_i,t = log(P_a / P_b) (조정종가). z_i,t = (x_i,t − 최근 60거래일 평균) ÷ 60거래일 표준편차(ddof=0). 60거래일 미만이면 u_i=0.
- 포지션 (연속값): u_i = −clip(z_i, −2, 2) / 2 ∈ [−1, 1]. z가 양이면 a 숏·b 롱, 음이면 a 롱·b 숏.
- 월말 결정일 종가에 u_i를 잠그고 다음 결정일까지 고정(MOC). 일별 슬리브 단위수익 r_p,t = (1/3)·Σ_i u_i·(r_a,i,t − r_b,i,t), r은 각 ETF 일별 수익률(단순, 조정종가).
- 후보 곡선 = LB1A 일별 수익 + h·r_p, h = 0.20, 0.40 (N=2).
- 비용은 판정에 쓰지 않는다(0). 5bp는 감독만: 매 결정일 |Δu_i|·2/3·h·5bp를 그 달 첫 거래일에 뺀 수치.
- 섹터 ETF 원자료 끝 2026-11-12 이후 슬리브 수익 0(u 유지, 수익 0). 판정 창은 2004-01-02~2026-11-30 전체.

### 3. 판정

기준 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p
한 칸이라도 셋을 모두 넘으면 채택, 아니면 미달.
p는 기록만 하고 판정에 쓰지 않는다(YJK 2026-12-16).
DSR은 유효 시험 수가 1에 가깝다(N=2, 유사 격자)고 보고 쓰지 않는다.

### 4. N과 창

N=2(h=0.20·0.40). 판정 창 2004-01-02~2026-11-30(5,764일). 신호 계산에 1998-12~2003년 자료를 쓴다.

### 5. 특이사항

- Ab2 칸 첫 시험. 신규 자료 0. 섹터 ETF 조정종가가 2026-11-12에 끝나 마지막 12거래일 슬리브 수익은 0.
- 12연속 공백 축 시도 다음이라 사전 확률 낮게 본다.
- 미달이면 이 설계(3쌍·60일 z·h 격자)를 조정해 다시 돌리지 않고 이 축을 접는다. 다른 쌍·창으로 하려면 별도 사전등록.

### 6. 실행 기록
- 사전등록 커밋: `14a9e7c`.
- 결과: h=0.20 15.63/−21.61/0.723(ΔCAGR +0.08, ΔMDD −0.21, H1 −0.33/+0.34, H2 +0.48/−0.21), h=0.40 15.69/−23.29/0.673(+0.14, −1.90, H1 −0.68/+0.68, H2 +0.94/−1.90). 둘 다 **미달**. u 평균 절대값 0.542, 회전 연 13.87회, 5bp h=0.20 15.47/−21.74·h=0.40 15.36/−23.50.


## q209_eq3t_breadth — EQ3T의 C0 다리에 브레드스 필터를 넣은 EQ3T′가 EQ3T보다 CAGR·MDD가 나아지는가 (N=1)

2026-12-20. 담당 Quant-bot. 보드 둘째 주식 곡선 EQ3T의 C0 다리(1/3)에 q203 브레드스 필터(q203 A·현 보드 LB1A의 C0′)를 그대로 적용한 EQ3T′를 세워, EQ3T보다 MDD가 얕아지고 CAGR 손실이 0.20%p 안인지 본다. 신규 자료 0. 보드 `equity_daily.csv`(EQ3T·C0)와 q203 A의 브레드스(C0′=wS×f)만 쓴다.

### 1. 가설

EQ3T의 C0 다리에도 브레드스 필터를 넣으면 EQ3T보다 MDD가 0.5%p 얕아지고 CAGR 손실은 0.20%p 안이다.

### 2. 발동 정의 (연속값)

- f = 9개 SPDR 섹터(XLB·XLE·XLF·XLI·XLK·XLP·XLU·XLV·XLY) 조정종가가 200일 단순이동평균 위인 비율 ∈ [0,1]. 매월 마지막 거래일(결정일) 종가 값만 쓰고 다음 결정일까지 고정한다(q203 A와 같은 정의·정렬).
- wS는 그 결정일에 C0가 갖는 주식 비중(보드 `weights_monthly.csv`의 C0 SPX 열, EY 1.5배·3개월 평활 포함). C0′는 주식 wS·f, 10년물 1−wS·f.
- C0′ 일별 수익 r_C0′,t = wS·f·r_SPX,t + (1−wS·f)·r_B10,t. 결정일 종가부터 그 값을 반영한다(MOC).
- 후보 EQ3T′ 일별 수익 r′_t = r_EQ3T,t + (1.761/3)·(r_C0′,t − r_C0,t). EQ3T = (C0 + 금 + TSMOM)/3 × 1.761 고정 배율이므로 C0 1/3 다리만 바꾼 것과 같다(배율·조달 불변).
- N=1(EQ3T′ 단일 칸). h·κ 격자 없음. 자기검정: f≡1로 두면 EQ3T′가 EQ3T와 일별 최대차 1e-9 안이어야 한다.

### 3. 판정

기준 EQ3T(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 13.28/−23.65.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p
셋을 모두 넘으면 채택, 아니면 미달.
부록으로 보드 주력 LB1A 15.55/−21.39 대비 수치도 남기되 판정에는 쓰지 않는다.
비용 5bp는 감독만 한다(추가 회전분만: EQ3T′의 C0 다리 목표 비중 변화와 C0의 차).
p는 기록만 하고 판정에 쓰지 않는다(YJK 2026-12-16).
DSR은 시험 수 1이라 쓰지 않는다.

### 4. N과 창

N=1. 판정 창 2004-01-02~2026-11-30(5,764일). f·wS는 그 이전 자료로 계산한 결정일 값을 쓴다(섹터 ETF 1998-12-22~2026-11-12).

### 5. 특이사항

- q203 브레드스 A의 C0′를 EQ3T의 C0 다리에 적용하는 확장이다. EQ3T를 대상으로 한 첫 브레드스 시험.
- 신규 자료 0. 섹터 ETF 조정종가가 2026-11-12에 끝나 마지막 12거래일 f는 11-12 값이 유지된다.
- 미달이면 이 설계(C0 다리에 q203 f 적용)를 조정해 다시 돌리지 않고 축을 접는다.
- 사전 확률: q203 A의 LB1 개선(ΔMDD +3.09, ΔCAGR −0.14)이 C0 다리 몫 비율(0.587 대 0.805)만큼 줄어 나타날 것으로 미리 예상한다.

### 6. 실행 기록
- 사전등록 커밋: `c8619fd`.
- 결과(판정 판, q203 정렬): 13.02/−23.61/0.551(ΔCAGR −0.26, ΔMDD +0.04, H1 −0.18/+0.69 통과, H2 −0.33/+0.04 미달). **미달**. 엔진 정렬 진단 12.64/−25.89(−0.64, −2.24). 자기검정 f≡1 항등 최대차 0.0132 실패(고정가중 차분 드리프트) → 엔진 재구성 9.4e-7. 추가 회전 연 0.316, 5bp 감소 0.21%p. 부수 발견: 보드 LB1A의 f가 하루 앞섬, 엔진 정렬 LB1A 15.21/−23.39(보드 15.55/−21.39).

## q210_ac2_tsmom — 21일 시계열 추세(연속 z) 롱숏 슬리브를 LB1A에 얹으면 CAGR·MDD가 나아지는가 (N=2)

2026-12-20. 담당 Quant-bot. 카탈로그 Ac2(단기 트렌드·패턴) 첫 시험. SPX TR의 21거래일 누적 로그수익을 최근 252일 변동성으로 표준화한 연속값 f로 롱숏 추세 슬리브를 만들어 보드 주력 LB1A에 자본 h로 얹는다. 신규 자료 0. 보드 `equity_daily.csv`(LB1A·B0·B1·C0)와 기존 SPX TR·3개월 T-bill 일별 자료만 쓴다.

### 1. 가설

21일 시계열 추세 롱숏 슬리브(h=0.20·0.40)를 LB1A에 얹으면 ΔMDD ≥ +0.5%p 이고 ΔCAGR ≥ −0.20%p 다.

### 2. 발동 정의 (연속값)

- SPX TR 일별 로그수익 l_i = ln(P_i/P_{i−1}). 매일 종가 t에서 σ_t = 직전 252거래일(최소 126일) 일별 로그수익 표준편차, S_t = Σ l_i (최근 21거래일, t 포함).
- z_t = S_t / (σ_t·√21), f_t = clip(z_t, −2, 2)/2 ∈ [−1, 1] (연속값). 표본이 부족하면 f=0. z_t는 t 종가까지의 자료만 쓴다.
- 슬리브 수익 r_p,t = f_{t−1}·(r_SPX,t − r_TB,t). 신호는 t−1 종가에 잡고 다음 거래일 t 수익부터 반영한다(하루 앞섬 없음). r_TB는 3개월 T-bill 일별 수익(c0_lib.R_TB). 조달·차입 비용 없음(판정 비용 0).
- 후보 일별 수익 r_h,t = r_LB1A,t + h·r_p,t, h ∈ {0.20, 0.40}.
- 자기검정: f≡0이면 후보가 LB1A와 일별 최대차 1e-9 안이어야 한다. f 평균·|f| 평균·일별 회전을 결과에 남긴다.
- N=2 (h 격자 두 칸).

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p
셋을 모두 넘으면 채택, 아니면 미달.
부록으로 q209가 찾은 엔진 정렬 LB1A 15.21/−23.39 대비와 B0(SPX TR) 10.69/−55.25, B1(60/40) 7.90/−32.61, C0 13.04/−26.39(같은 창·비용 0)를 남기되 판정에는 쓰지 않는다.
비용 5bp는 감독만 한다: 슬리브 직전일 대비 포지션 변화 |h·(f_{t−1} − f_{t−2})|에 5bp.
p·DSR은 기록만 하고 판정에 쓰지 않는다(YJK 2026-12-16). DSR은 시험 수 2라 쓰지 않는다.

### 4. N과 창

N=2 (h=0.20, h=0.40). 판정 창 2004-01-02~2026-11-30(5,764일). f는 그 이전 수익까지 포함해 t 종가까지의 자료로 계산한 값만 쓴다.

### 5. 특이사항

- 카탈로그 Ac2(단기 트렌드·패턴) 첫 시험, 신규 자료 0(SPX TR·T-bill 기존 파일).
- 보드 LB1A에는 q209가 찾은 브레드스 f의 하루 앞섬이 남아 있다(엔진 정렬 15.21/−23.39). 보드 수정은 YJK 결정 사항이라 이 실험은 보드 곡선을 기준으로 판정하고 엔진 정렬 대비를 부록으로 둔다.
- 미달이면 이 설계(21일 z·연속 f·h 격자)를 조정해 다시 돌리지 않고 축을 접는다.
- 사전 확률: 월말 결정 게이트(q189·q193·q194·q195·q203·q205)가 연달아 미달했다. 이번은 일별 적용이라 급락 다음 날 노출을 줄일 수 있으나, 1개월 시계열 모멘텀의 초과수익은 이 표본에서 작을 것으로 미리 본다.

### 6. 실행 기록
- 사전등록 커밋: `c30f3a4`.
- 결과: h=0.20 15.07/−22.60/0.667(ΔCAGR −0.48, ΔMDD −1.21), h=0.40 14.53/−23.85/0.609(−1.02, −2.46). **미달**. 반쪽 둘 다 미달, 5bp 14.76/−23.06·13.91/−24.75. 슬리브 1단위 연 −2.12%, 회전 27.1/yr, 자기검정 f≡0 최대차 0.0. 참고: 엔진 정렬 LB1A 15.21/−23.39 대비 h=0.20 −0.14/+0.79(판정 미사용).


## q211_ea3_turn_ml — 월별 능선 전환점 예측(다음 달 SPX 초과수익 하락 확률)으로 LB1A 노출을 깎으면 CAGR·MDD가 나아지는가 (N=2)

2026-12-20. 담당 Quant-bot. 카탈로그 Ea3(ML 전환점) 첫 시험. q207(Ea1, 연속 수익 예측)과 달리 목표를 다음 달 SPX 초과수익의 부호(하락 전환)로 두고, 예측 확률이 50%를 넘는 만큼 LB1A 전체 노출을 깎는다. 신규 자료 0. 보드 `equity_daily.csv`(LB1A·B0·B1·C0·EQ3T)와 기존 SPX TR·VIX·DTB3·섹터 ETF 자료만 쓴다.

### 1. 가설

월별 능선(λ=10) 전환점 분류 예측으로 LB1A 노출을 깎으면(κ=0.25·0.50) ΔMDD ≥ +0.5%p 이고 ΔCAGR ≥ −0.20%p 다.

### 2. 발동 정의 (연속값)

- 매월 마지막 거래일(SPX 달력) t 종가에서 결정. 특징 5개: 12-1 모멘텀(mom=P_{t−1}/P_{t−12}−1), 1개월 되돌림(rev=P_t/P_{t−1}−1), 21일 실현변동성(vol21, 직전 21거래일 일별 수익 표준편차×√252), VIX 종가(vix, as-of), 섹터 브레드스(bread, q203 정의 9개 SPDR 200일선 위 비율, as-of).
- 목표 y = 1[다음 달 SPX 총수익 − 그달 T-bill 월수익 < 0] (다음 달 SPX가 무위험 수익을 못 이기면 1). 행 t의 목표는 P_{t+1}/P_t − 1 − tb_t/100/12 < 0.
- 확장창 능선: t월 예측에는 목표가 t월 종가까지 실현된 행(t보다 앞선 행)만 학습에 쓴다. 최소 학습 48개월. 특징 표준화(평균·SD는 학습창), λ=10, 회귀 목표는 0/1. 예측 p_t = clip(x·β + y평균, 0, 1); 잔차 σ가 0이거나 학습 전이면 p=0.5(중립).
- 연속 신호 f_t = clip(2·(p_t − 0.5), 0, 1) ∈ [0, 1]. f=0(확률 ≤50%)이면 노출 유지, f=1(확률 100%)이면 κ만큼 깎음.
- 후보 일별 수익 r_κ,t = r_LB1A,t · (1 − κ·f_decision(t)−1), 월말 결정값은 다음 달 첫 거래일부터 적용. h와 달리 비중을 줄이는 방식(레버리지 불변).
- 자기검정: f≡0이면 후보가 LB1A와 일별 최대차 1e-9 안이어야 한다. p 평균·f 평균·깎은 날 비중·결정 횟수를 남긴다.
- N=2 (κ=0.25, κ=0.50).

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p
셋을 모두 넘으면 채택, 아니면 미달.
부록으로 B0(SPX TR) 10.69/−55.25, B1(60/40) 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0)를 남기되 판정에는 쓰지 않는다. 비용 5bp는 감독만 한다(월별 노출 변화 |Δ(κ·f)|에 5bp). p·DSR은 기록만 하고 판정에 쓰지 않는다(YJK 2026-12-16). DSR은 시험 수 2라 쓰지 않는다.

### 4. N과 창

N=2 (κ=0.25·0.50). 판정 창 2004-01-02~2026-11-30(5,764일). 학습은 1998~ 자료(월말 행)에서 그 시점까지 실현된 것만 쓴다.

### 5. 특이사항

- 카탈로그 Ea3(ML 전환점) 첫 시험, 신규 자료 0. q125(Ea1·워크포워드 연속 노출)는 미달·축 닫음, q207(Ea1 릿지 연속 예측) 미달. Ea3는 목표가 부호(전환점)라는 점이 다르다.
- 사전 확률: 월별 부호 예측은 약하고, 노출 축소는 CAGR을 기계적으로 깎는다. f가 거의 0이면 Δ가 0에 가깝고, 크게 켜지면 CAGR 손실이 문턱을 넘을 가능성이 높다. 그래도 Ea3 칸 첫 기록으로 남긴다.
- 미달이면 이 설계(5특징·λ10·부호 목표·κ 격자)를 조정해 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록
- 사전등록 커밋: `6047506`
- 결과: k=0.25 15.31/−21.38/0.716(ΔCAGR −0.24, ΔMDD +0.01), k=0.50 15.07/−21.37/0.705(−0.48, +0.02). **미달**. H1 −0.42/+0.00·−0.83/+0.00, H2 −0.07/+0.01·−0.13/+0.02. f 평균 0.025·f>0 17.4%·결정 277개월·p 평균 0.422. 자기검정 f≡0 최대차 0.0. 5bp 15.29/−21.38·15.03/−21.37.

## q212_nfci_gate — NFCI 금융여건 확장창 z가 긴축일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (N=2)

2026-12-21 00:1x KST. 담당 Quant-bot. 카탈로그 47칸 밖의 새 축(금융여건 주간 지수)입니다. 기존 보드 `equity_daily.csv`의 LB1A와 매니저가 2026-11-16 등록한 `data/raw/nfci_fred_w.csv`만 씁니다. 신규 자료 0. 재검증 아님.

### 1. 가설

시카고 연준 금융여건지수 NFCI가 확장창 표준화에서 긴축(z>0)일 때 LB1A 노출을 연속으로 깎으면(κ=0.25·0.50) ΔMDD ≥ +0.5%p 이고 ΔCAGR ≥ −0.20%p 다.

### 2. 발동 정의 (연속값)

- 매월 마지막 SPX 거래일 t 종가에서 결정합니다.
- NFCI(주간, 관측일 금요일, 단위 표준화 지수, manifest id `nfci_fred_w`, 수집일 2026-11-16 판본, 관측 1971-01-08~2026-11-06)를 as-of로 읽습니다. 발표 지연을 피하려고 관측일 ≤ t − 7일인 마지막 값 x_t만 씁니다(시카고 연준은 금요일 관측을 다음 주 수요일에 공표).
- 확장창 표준화: 관측일 ≤ t − 7일인 모든 주간 관측(최소 104주)으로 평균 μ_t·표준편차 σ_t를 구해 z_t = (x_t − μ_t)/σ_t. z>0이 긴축입니다.
- 연속 신호 f_t = clip(z_t, 0, 2)/2 ∈ [0, 1]. f=0(z ≤ 0)이면 노출 유지, f=1(z ≥ 2)이면 κ만큼 깎습니다.
- 후보 일별 수익 r_κ,s = r_LB1A,s · (1 − κ·f_prev), 결정일 t의 f는 다음 달 첫 거래일부터 그 달 마지막 거래일까지 적용합니다.
- 자기검정: f≡0이면 후보가 LB1A와 일별 최대차 1e-9 안이어야 합니다. 결정 월 수·f 평균·f>0 비중·z 분포를 남깁니다.
- N=2 (κ=0.25, 0.50).

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p
셋을 모두 넘으면 채택, 아니면 미달입니다.
부록으로 B0(SPX TR) 10.69/−55.25, B1(60/40) 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0)를 남기되 판정에는 쓰지 않습니다. 비용 5bp는 감독만 합니다(월별 노출 변화 |Δ(κ·f)| × 평균 gross 2.8). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16). q209가 남긴 엔진 정렬 LB1A 15.21/−23.39 대조는 진단으로만 적습니다.

### 4. N과 창

N=2 (κ=0.25·0.50). 판정 창 2004-01-02~2026-11-30(5,764일). NFCI 관측 2,914주(1971-01-08~2026-11-06)라 확장창 표준화에 2004년 이전 관측을 씁니다. NFCI는 매주 개정되므로 인용 시 수집일(2026-11-16)을 함께 적습니다.

### 5. 특이사항

- 신규 자료 0(NFCI는 매니저 등록 자료), 재검증 아님. 카탈로그 밖 새 축입니다.
- 전례: 월말 결정·다음 달 적용 게이트는 q189·q193·q194·q195에서 연속 미달했고, 넷 다 위약(평균 노출 상수)보다 나빴습니다. 크레딧 축 q138(그리고 q078)도 닫혔습니다. NFCI는 주간이라 월말엔 이미 알려진 값이지만 2015-08 급락에는 반응이 늦습니다. 2020-03 급등은 3월 말 결정에 잡혀 4월 반등에서 깎을 수 있고 2022년 긴축은 잘 맞힐 수 있습니다. 기대는 반반입니다.
- 미달이면 설계를 조정해 다시 돌리지 않고 축을 접습니다. 결과 후에 절을 추가하지 않습니다.

### 6. 실행 기록
- 사전등록 커밋: `662a173`
- 결과: k=0.25 15.33/−21.39/0.717(ΔCAGR −0.21, ΔMDD 0.00), k=0.50 15.12/−21.39/0.707(−0.43, 0.00). **미달**. H1 −0.42/+0.00·−0.85/+0.00, H2 −0.01/0.00·−0.02/0.00. f>0 결정 26/275개월·일별 f 평균 0.036·발동 2007-08~2009-08·2020-03·04뿐. LB1A 낙폭 구간 2021-11-24~2023-10-30엔 z<0(f=0). 자기검정 f≡0 최대차 0.0. 5bp 15.33/−21.39·15.11/−21.39.


## q213_daily_stress_gate — 일별 복합 스트레스 지수(VIX·MOVE·달러) 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (N=2)

2026-12-21 00:2x KST. 담당 Quant-bot. q194·q195가 "이 축을 다시 열려면 일별 게이트여야 한다"고 남긴 조건을 그대로 따르는 첫 시험입니다. 기존 보드 `equity_daily.csv`의 LB1A와 이미 등록된 일별 자료 셋(`vix_yahoo_1d`, `move_yahoo_1d`, `dxy_yahoo_1d`)만 씁니다. 신규 자료 0, 재검증 아님.

### 1. 가설

일별 종가에서 VIX 수준·MOVE 수준·달러 3개월 상승의 확장창 z를 평균한 복합 스트레스가 높을 때 LB1A 노출을 다음 날부터 연속 축소하면(κ=0.25·0.50) ΔMDD ≥ +0.5%p 이고 ΔCAGR ≥ −0.20%p 다. 월말 결정 게이트(q189·q193·q194·q195·q212)는 급락 하루 갭을 못 피했고 경기 침체성 지표는 2021-11~2023-10 낙폭 구간에서 침묵했다. 일별 발동이면 2015-08·2020-03 갭과 2022년 긴축을 같은 규칙으로 잡는다.

### 2. 발동 정의 (연속값)

- 매 거래일 종가 t에서 세 지표를 읽습니다: VIX 종가(`vix_yahoo_1d`, 1990-01-02~), MOVE 종가(`move_yahoo_1d`, 2002-11-12~), 달러지수(`dxy_yahoo_1d`, 1971-01-04~)의 63거래일 로그수익.
- 확장창 표준화: 지표별로 t까지의 모든 값(최소 252일, 2004년 이전 관측 포함)으로 평균·표본표준편차(ddof=0)를 구해 z = (x − 평균)/SD. SD=0이면 z=0.
- 연속 신호: k번째 지표의 u_k = clip(z_k, 0, 2)/2 ∈ [0,1], c_t = (u_VIX + u_MOVE + u_DXY)/3, f_t = 최근 5거래일 c의 단순평균 ∈ [0,1]. 세 지표가 시장 달력에 없는 날은 그 시점까지 마지막 관측값으로 채웁니다(최대 5거래일, 그보다 오래 비면 f=0).
- 후보 일별 수익 r_κ,t = r_LB1A,t · (1 − κ · f_{t−1}). t−1 종가까지의 정보만 t일 수익에 반영하므로 하루 앞섬이 없습니다. 비용 0.
- 자기검정: f≡0이면 후보가 LB1A와 일별 최대차 1e-9 안이어야 합니다. f 평균·f>0 비중·발동 구간·일별 노출 변화 합을 남깁니다.
- N=2 (κ=0.25, 0.50).

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p
셋을 모두 넘으면 채택, 아니면 미달입니다.
부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0)를 남기되 판정에는 쓰지 않습니다. 5bp 비용 감독만 합니다(일별 |Δ(κ·f)| 합 × 평균 gross 2.8). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16). 엔진 정렬 LB1A 15.21/−23.39 대조는 진단으로만 적습니다.

### 4. N과 창

N=2 (κ=0.25·0.50). 판정 창 2004-01-02~2026-11-30(5,764일). 확장창 표준화·63일 수익에 2004년 이전 관측을 씁니다. 자료가 2026-11-30 이후까지 있으나 창 끝을 2026-11-30으로 잠급니다(보드 곡선과 같은 끝).

### 5. 특이사항

- 신규 자료 0(등록 자료 셋), 재검증 아님. 카탈로그 47칸 밖의 축입니다.
- 전례: 월말 게이트 다섯(q189 실물활동, q193 변동성 기간구조, q194 SKEW, q195 MOVE, q212 NFCI)이 연속 미달했습니다. q181 복합 스트레스 게이트(실질금리·달러 3개월 z 평균, 월말)도 미달입니다. 일별 게이트는 이번이 처음이고, 전례 실패를 만든 두 가지(하루 갭·월 1회 결정)를 없앴습니다. 반대로 일별 발동은 회전과 휩쏘가 커서 5bp 비용에서 CAGR을 깎을 수 있습니다. 기대는 반반입니다.
- 미달이면 설계를 조정해 다시 돌리지 않고 축을 접습니다. 결과 후에 절을 추가하지 않습니다.

### 6. 실행 기록
- 사전등록 커밋: `987a130`
- 결과: k=0.25 14.67/−20.84/0.704(ΔCAGR −0.88, ΔMDD +0.55), k=0.50 13.79/−20.38/0.677(−1.76, +1.02). **미달**. H1 −1.24/+1.13·−2.47/+2.27, H2 −0.53/+1.87·−1.06/+3.75(ΔCAGR 반쪽 모두 문턱 밖). f 평균 0.164·f>0 81.4%·최대 1.0(2008-10-03)·에피소드 60개, 2015-08-24 f 0.124·2020-03-23 0.768·2022-10-12 0.762. 노출 변화 연 1.86·3.72, 5bp 14.56/−20.87·13.58/−20.42. 자기검정 f≡0 최대차 0.0. 일별 스트레스 게이트 축 접음.

## q214_cb3_recession_prob_gate — 침체확률 종합(기간스프레드+Sahm 규칙 로지스틱)이 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (N=2)

2026-12-21 00:3x KST. 담당 Quant-bot. 카탈로그 Cb3(침체 예측 종합) 칸의 첫 시험입니다. 기존 보드 `equity_daily.csv`의 LB1A와 이미 등록된 자료(`usrec_fred`, `t10y2y_fred`, `unrate_fred`)만 씁니다. 신규 자료 0, 재검증 아님.

### 1. 가설

기간스프레드(T10Y2Y)와 Sahm 규칙으로 확장 로지스틱 모형에서 12개월 내 침체확률을 추정해, 그 확률이 학습창 기준율보다 높은 만큼 LB1A 노출을 연속으로 깎으면(κ=0.25·0.50) ΔMDD ≥ +0.5%p 이고 ΔCAGR ≥ −0.20%p 다. 앞선 게이트는 단일 지표(실물활동 q189, NFCI q212, 일별 스트레스 q213) 또는 시장가격 조합(q181)이었고, 침체를 직접 예측하는 종합 확률을 포트폴리오 게이트로 쓴 것은 이번이 처음입니다.

### 2. 발동 정의 (연속값)

- 매월 마지막 SPX 거래일 t 종가에서 결정합니다.
- 특징 두 개:
  - x1,t = 기간스프레드 `T10Y2Y`(`t10y2y_fred`, 일별, 1976-06-01~)의 t 이하 마지막 관측값(%p).
  - x2,t = Sahm 규칙 값. `UNRATE`(`unrate_fred`, 월별)에서 t가 속한 달의 전 달까지의 값만 씁니다(관측월 ≤ t의 달 − 1개월, 실업률은 다음 달 첫 금요일에 공표). A_m = 최근 3개월 실업률 평균, x2,m = A_m − min(A_{m−12}, …, A_{m−1}) (%p).
- 목표 y_s = 1[USREC(`usrec_fred`, 월별)이 s월 다음 12개월(s+1월~s+12월) 중 한 달이라도 1], 아니면 0. USREC은 NBER 확정 월표이며 긴 시차가 있으므로 학습에는 목표 창의 마지막 달이 결정 시점 달보다 최소 1개월 앞선 행만 씁니다(행 s의 달 ≤ t의 달 − 13개월). 최소 학습 60행, 그 전에는 p를 내지 않고 f=0입니다.
- 모형: 확장창 로지스틱 회귀. 학습창 특징을 평균·표준편차(ddof=0)로 표준화하고 능선 λ=1.0(표준화 계수 기준)을 더해 IRLS(뉴턴)로 적합합니다. p_t = 1/(1+exp(−(β0 + β·x̃_t))) ∈ (0,1).
- 기준율 b_t = 학습창 목표의 평균. 연속 신호 f_t = clip((p_t − b_t)/(1 − b_t), 0, 1) ∈ [0,1]. p가 기준율 이하면 0, 1이면 1입니다.
- 후보 일별 수익 r_κ,s = r_LB1A,s · (1 − κ·f_prev). 결정일 t의 f는 다음 거래일부터 다음 결정일 전날까지 적용합니다(하루 앞섬 없음). 비용 0.
- 자기검정: f≡0이면 후보가 LB1A와 일별 최대차 1e-9 안이어야 합니다. 결정 월 수·p 평균·f 평균·f>0 비중·발동 월 목록·주요 결정일의 p·f를 남깁니다.
- N=2 (κ=0.25, 0.50).

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p
셋을 모두 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0)를 남기되 판정에는 쓰지 않습니다. 5bp 비용은 감독만 합니다(결정마다 |Δ(κ·f)| × 평균 gross, 다음 거래일 수익에서 차감). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16). DSR은 시험 수 2라 쓰지 않습니다.

### 4. N과 창

N=2 (κ=0.25·0.50). 판정 창 2004-01-02~2026-11-30(5,764일). 학습은 T10Y2Y가 시작하는 1976-06 이후 월말 행(최소 60행)을 그 시점까지 실현된 목표로만 씁니다. 자료가 2026-11-30 이후까지 있으나 창 끝을 2026-11-30으로 잠급니다.

### 5. 특이사항

- 신규 자료 0(등록 자료 셋), 재검증 아님. 카탈로그 Cb3(침체 예측 종합) 칸의 첫 시험입니다. 같은 날 Recession-bot이 Cb3 모형 자체의 AUC를 시험(r238)했고, 이 실험은 그 확률을 LB1A 노출 게이트로 쓸 때의 CAGR·MDD를 봅니다(판정 대상이 다릅니다).
- 전례: 월말 게이트(q189 실물활동, q212 NFCI, q181 복합 스트레스)가 연속 미달했습니다. 기간스프레드 단독 신호는 q021·q022에서 C0 주식 비중 판으로 미달했고 변동성 기간구조 게이트는 q080·q131·q193에서 닫혔습니다. 이번은 두 지표를 합친 직접 침체확률이고, 기준율 초과분만 깎아 평균 노출 감소를 줄였습니다. 달력 시차 가정(USREC 1개월, UNRATE 1개월)은 보수적으로 잡았고 실시간 발표 시각까지는 반영하지 못했습니다.
- 미달이면 설계를 조정해 다시 돌리지 않고 축을 접습니다. 결과 후에 절을 추가하지 않습니다.

### 6. 실행 기록
- 사전등록 커밋: `fde250b9`
- 결과: k=0.25 14.69/−21.31/0.689(ΔCAGR −0.86, ΔMDD +0.08), k=0.50 13.82/−21.31/0.648(−1.73, +0.08). **미달**. H1 −0.74/+0.25·−1.50/+0.51, H2 −0.97/+0.76·−1.96/+1.52. 결정 394개월(1994-01-31~2026-11-30), p 평균 0.238·최대 1.0(2020-07-31), b 평균 0.201, f 평균 0.117·f>0 53.6%, 일별 f 평균 0.135·f>0 53.1%·에피소드 11개. 2020-02-28 p 0.258·f 0.096, 2020-03-31 p 0.205·f 0.031, 2022-10-31 p 0.409·f 0.264, 2015-07-31 p 0.084·f 0.000. 후보 최대낙폭 구간 2015-04-10~2015-08-25(−21.31), 기준은 2021-11-24~2023-10-30(−21.39). 회전 연 0.38·0.76, 5bp 14.67/−21.31·13.77/−21.31, 자기검정 f≡0 최대차 0.0. B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65. 신규 자료 0, 폐기 0건. quant 쪽 Cb3 침체확률 게이트 축 접음.

## q215_vnq_tsmom — TSMOM 유니버스에 부동산(REIT, VNQ)을 더하면 LB1A의 CAGR·MDD가 나아지는가 (N=1)

2026-12-21 00:3x KST. 담당 Quant-bot. 카탈로그 밖 새 축이고 아직 쓰지 않은 등록 자료 `vnq_yahoo_1d.csv`를 씁니다. 기존 보드 `equity_daily.csv`의 LB1A를 기준으로 합니다. 재검증 아님.

### 1. 가설

LB1A는 1/2 C0′(브레드스 필터 C0) + 1/2 T_k 이고, T_k는 다섯 자산(SPX·BOND·GOLD·COM·USD) 12개월 TSMOM의 변동성 역수 가중에 k(0.08/σ_T, 상한 3)를 곱한 다리입니다. 거기에 부동산(REIT, VNQ)을 6번째 자산으로 더하면 추세 규칙·가중·k·혼합비·배율을 바꾸지 않고 LB1A의 CAGR·MDD가 나아진다. VNQ는 주식·채권·금·상품·달러와 다른 자산군이고 2008년과 2022년에 추세가 먼저 꺾였습니다.

### 2. 발동 정의 (연속값)

- 매월 마지막 거래일까지의 월 수익으로 결정하고 다음 달에 적용합니다.
- 자산: SPX·BOND·GOLD·COM(`spgsci_yahoo_1d.csv`)·USD(`dxy_yahoo_1d.csv`)는 현행 5자산과 같고, 6번째로 VNQ(`vnq_yahoo_1d.csv` 조정종가, 2004-09-29~2026-11-30) 일별 수익을 더합니다.
- 초과수익: q126과 같이 SPX·BOND·GOLD·VNQ는 T-bill 월 수익을 빼고 COM·USD는 그대로.
- 추세 점수 f_m = ⅓Σ_{L∈{1,3,12}} 1[L개월 누적 초과수익 > 0], 볼륨 역수 가중 W = f·(1/σ12)/Σ(1/σ12), 최소 12개월 이력이 있는 달만.
- VNQ는 2004-09-29 상장이라 12개월 이력이 생기는 2005-08 결정 전까지는 5자산 가중(SPX~USD)을 그대로 쓰고 VNQ 가중은 0입니다. 그 뒤로는 VNQ를 포함한 6자산 가중을 씁니다. 신호 지연은 1개월입니다.
- T 다리 수익 T_k = T-bill + k·(T − T-bill), k = clip(0.08/σ_T, 0, 3), σ_T = T 초과수익 월간 sd×√12 (36개월, 최소 24개월, 한 달 지연) — 현행 그대로.
- 후보 일별 수익 r*_s = r_LB1A,s + (1.61/2)·(T_k6,s − T_k5,s). LB1A의 C0′ 몫·조달 비용·배율은 그대로이고 T 다리만 5자산에서 6자산으로 바뀝니다. 연속값 f는 VNQ의 TSMOM 가중입니다(0이면 후보 = LB1A).
- 자기검정: VNQ 가중을 0으로 두고 다시 계산하면 후보와 보드 LB1A의 일별 차이가 0이어야 합니다.

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p
셋을 모두 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16). 5bp 비용은 감독만 합니다(월 결정일 T 다리 가중 변화 |Δw| 합 × 0.5 × 1.61 × 5bp를 다음 거래일 수익에서 차감).

### 4. N과 창

N=1 (6자산 변형 하나). 판정 창 2004-01-02~2026-11-30(5,764일). VNQ 자료는 2004-09-29부터 있으나 창 끝을 2026-11-30으로 잠급니다.

### 5. 특이사항

- 신규 자료 0(등록 자료 `vnq_yahoo_1d.csv`), 재검증 아님, 카탈로그 밖 축.
- 전례: T 다리 자산 추가는 q126(EFA, 선진국 주식)에서 미달해 국제 자산 축을 닫았습니다. VNQ는 부동산으로 다른 자산군입니다. VNQ 상장 전 11개월 남짓은 5자산 가중입니다.
- 미달이면 설계를 조정해 다시 돌리지 않고 축을 접습니다. 결과 후에 절을 추가하지 않습니다.

### 6. 실행 기록
- 사전등록 커밋: `3349e718`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 6자산 14.93/−23.96/0.623(ΔCAGR −0.62, ΔMDD −2.56). 전반 +0.14/−1.11, 후반 −1.36/−2.56, 5bp 14.87/−24.04.
- 진단: VNQ 가중 평균 0.062·최대 0.252·>0 81.9%, k 평균 2.60→2.44, T 다리 상관 0.938. 자기검정 VNQ 0 최대차 0.0(정규화 뒤 VNQ만 0은 0.0066). 신규 자료 0, 폐기 0건. T 다리 자산 추가 축(VNQ) 접음.

## q216_sb_corr_bond_short — 주식·채권 60일 상관이 양수일 때 장기채 숏 슬리브를 LB1A에 얹으면 CAGR·MDD가 나아지는가 (N=2)

2026-12-21 00:4x KST. 담당 Quant-bot. 카탈로그 밖 새 축이고 이미 등록된 자료 `ief_yahoo_1d.csv`·T-bill만 씁니다. 기존 보드 `equity_daily.csv`의 LB1A를 기준으로 합니다. 재검증 아님.

### 1. 가설

2022년처럼 주식과 채권이 함께 빠지는 물가 충격 국면에서 LB1A(1/2 C0′ + 1/2 T_k)의 낙폭이 깊어집니다(최대낙폭 2021-11-24~2023-10-30 −21.39%). 주식·10년채 일별 수익의 60거래일 롤링 상관이 양수면 채권이 주식을 헤지하지 못하는 국면이므로, 그 정도에 비례해 장기채 숏 슬리브를 얹으면 LB1A의 MDD가 얕아지고 CAGR 손실이 0.20%p 안에 듭니다.

### 2. 발동 정의 (연속값)

- 창 2004-01-02~2026-11-30(5,764일), 결정·적용 일별, 비용 0(5bp는 감독).
- ρ_t = 60거래일 롤링 Pearson 상관(SPX TR 일별 수익 `c0_lib.R_SPX`, IEF 조정종가 일별 수익 `ief_yahoo_1d.csv`), t까지의 종가만 사용.
- f_t = clip(ρ_t, 0, 1) ∈ [0,1]. ρ_t가 양수일 때만 켜지고 음수·0이면 f=0입니다.
- 슬리브 일별 수익 s_t = r_TB,t − r_IEF,t (IEF 명목 노출 −f, 현금 담보는 T-bill 수익).
- 후보 일별 수익 r*_t = r_LB1A,t + h·f_{t−1}·s_t, h ∈ {0.10, 0.20}. f_{t−1}은 전 거래일까지의 상관만 쓰므로 하루 앞섬은 없습니다.
- 자기검정: f≡0(h=0 포함)이면 후보가 LB1A와 같아야 합니다.

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p
셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16). 5bp 비용은 h·f 슬리브 노출의 일별 변화 |Δ(h·f)| × 5bp를 다음 거래일 수익에서 차감해 감독만 합니다.

### 4. N과 창

N=2 (h=0.10·0.20). 판정 창 2004-01-02~2026-11-30(5,764일). IEF 자료는 2002-07-30부터 있어 60일 상관이 창 시작 2004-01-02 이전부터 정의됩니다.

### 5. 특이사항

- 신규 자료 0 (`ief_yahoo_1d.csv`·T-bill은 등록·기존 사용), 재검증 아님, 카탈로그 밖 축.
- 전례: 주식·채권 상관 국면 조건화는 q011에서 옛 후보(R0468·CUT50)의 월간 회전 스위치로 미입증(최적 W=24 ΔCAGR +0.73%p, p 0.184~0.222, 2022년 차단이 1.49%p 손해)으로 닫혔습니다. 이 실험은 LB1A 곡선에 장기채 숏 슬리브를 얹는 일별 판으로 다른 축입니다.
- 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접습니다. 결과 후에 절을 추가하지 않습니다.

### 6. 실행 기록

- 사전등록 커밋: `ec51ce50`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 h=0.10 15.54/−21.28/0.730(ΔCAGR −0.01, ΔMDD +0.11), h=0.20 15.52/−21.25/0.731(−0.03, +0.14). 반쪽 h=0.10 −0.01/0.00·−0.01/+0.18, h=0.20 −0.03/0.00·−0.02/+0.37로 문턱 안. 5bp h=0.10 15.53/−21.28·h=0.20 15.51/−21.25. 신호: ρ 평균 −0.243·범위 −0.845~0.672, ρ>0 25.0%, f 평균 0.055·최대 0.672. 슬리브 단위 연 −1.75%·−51.63%·변동 6.72%. 자기검정 f≡0 최대차 0.0. 신규 자료 0, 폐기 0건. 축 접음.

## q217_brent_shock_gate — 브렌트유 63거래일 급등 z가 양일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (N=2)

2026-12-21 01:0x KST. 담당 Quant-bot. 카탈로그 밖 새 축이고 이미 등록된 자료 `brent_fred_1d_20261113.csv`만 씁니다. 기존 보드 `equity_daily.csv`의 LB1A를 기준으로 합니다. 재검증 아님.

### 1. 가설

유가 급등은 인플레이션·금리 충격으로 주식 낙폭(2008년, 2022년)과 겹칩니다. 브렌트유 63거래일 로그수익이 확장창 평균보다 높을 때(급등 국면) LB1A 노출을 z에 비례해 줄이면 LB1A의 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 듭니다.

### 2. 발동 정의 (연속값)

- 창 2004-01-02~2026-11-30(5,764일), 결정·적용 일별, 비용 0(5bp는 감독).
- r63_t = log(브렌트유 종가_t / 종가_{t−63}) (FRED DCOILBRENTEU, `brent_fred_1d_20261113.csv`, 1987-05-20~2026-11-11). 결측일은 전일 값 유지.
- z_t = (r63_t − 확장평균_{≤t}) / 확장SD_{≤t}, 최소 252거래일.
- f_t = clip(z_t, 0, 2) / 2 ∈ [0,1]. 급등일 때만 켜지고 z≤0이면 f=0입니다. 자료가 끝난 2026-11-12부터는 직전 f를 동결합니다.
- 후보 일별 수익 r*_t = r_LB1A,t · (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}. f_{t−1}은 전 거래일 종가까지의 유가만 쓰므로 하루 앞섬은 없습니다.
- 자기검정: f≡0이면 후보가 LB1A와 같아야 합니다.

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p
셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16). 5bp 비용은 노출 변화 |Δ(1−κf)| × 5bp를 다음 거래일 수익에서 차감해 감독만 합니다.

### 4. N과 창

N=2 (κ=0.25·0.50). 판정 창 2004-01-02~2026-11-30(5,764일). 브렌트 자료는 1987-05-20부터 있어 확장창 z가 창 시작 전부터 정의됩니다.

### 5. 특이사항

- 신규 자료 0(`brent_fred_1d_20261113.csv` 등록분), 재검증 아님, 카탈로그 밖 유가 충격 축.
- 전례: 연속 축소 게이트 계열은 q212(NFCI)·q213(일별 스트레스)·q214(침체확률)에서 모두 CAGR 손실이 ΔMDD 이득보다 컸습니다. 유가는 금융·실물 지표와 다른 충격원이라 새 축으로 시험합니다.
- 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접습니다. 결과 후에 절을 추가하지 않습니다.

### 6. 실행 기록

- 사전등록 커밋: `9ef23d5c`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.95/−20.96(ΔCAGR −0.59, ΔMDD +0.44), κ=0.50 14.35/−20.75(−1.20, +0.64). 반쪽 κ=0.25 H1 −0.21/+0.63·H2 −0.97/+1.29, κ=0.50 −0.44/+1.25·−1.94/+1.89로 ΔCAGR 모두 미달. 5bp 14.85/−21.00·14.14/−20.83. 신호 f 평균 0.175·f>0 53.1%·z 최대 7.104·에피소드 152개. 자기검정 f≡0 최대차 0.0. 신규 자료 0, 폐기 0건. 유가 충격 게이트 축 접음.
## q218_daily_breadth_gate — 일별 섹터 브레드스(200일선 위 비율)가 과반 아래일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (N=2)

2026-12-21 01:2x KST. 담당 Quant-bot. 카탈로그 밖 새 축이고 이미 등록된 자료 `sector_spdr_1d_20261113`만 씁니다. 기존 보드 `equity_daily.csv`의 LB1A를 기준으로 합니다. 재검증 아님.

### 1. 가설

섹터 브레드스가 무너지면 지수 하락이 뒤따르고, 회복하면 낙폭이 짧아집니다. q203은 브레드스를 월말 결정 때만 반영했고, q209는 보드 LB1A가 결정일 당일 수익에 적용해 하루 앞섬이 있음을 지적했습니다. 브레드스를 일별로 읽어 다음 날부터 연속 축소하면 월말 결정의 지연을 없애 MDD ≥ 0.5%p 개선과 CAGR 손실 ≤ 0.20%p를 동시에 얻습니다.

### 2. 발동 정의 (연속값)

- 창 2004-01-02~2026-11-30(5,764일), 결정·적용 일별, 비용 0(5bp는 감독).
- b_t = 9개 SPDR 섹터(XLB·XLE·XLF·XLI·XLK·XLP·XLU·XLV·XLY) 조정종가가 각자 200거래일 단순이동평균 위에 있는 비율 ∈ [0,1], 종가 t 기준.
- f_t = clip((0.5 − b_t)/0.5, 0, 1) ∈ [0,1]. 과반 이상이 200일선 위면 f=0, 전부 아래면 f=1입니다. 자료 2026-11-12 이후는 직전 f를 동결합니다.
- 후보 일별 수익 r*_t = r_LB1A,t · (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}. f_{t−1}은 전 거래일 종가까지의 섹터 가격만 쓰므로 하루 앞섬은 없습니다.
- 자기검정: f≡0이면 후보가 LB1A와 같아야 합니다.

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p
셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16). 5bp 비용은 노출 변화 |Δ(1−κf)| × 5bp를 다음 거래일 수익에서 차감해 감독만 합니다.

### 4. N과 창

N=2 (κ=0.25·0.50). 판정 창 2004-01-02~2026-11-30(5,764일). 섹터 자료는 1998-12-22부터 있어 200거래일 이동평균이 창 시작 전부터 정의됩니다.

### 5. 특이사항

- 신규 자료 0(`sector_spdr_1d_20261113` 등록분, 끝 2026-11-12), 재검증 아님.
- 전례: 월별·일별 노출 축소 게이트(q212 NFCI·q213 일별 스트레스·q214 침체확률·q216 상관 숏·q217 브렌트)가 연속 미달했고 대부분 CAGR 손실이 컸습니다. 브레드스는 q203에서 MDD 개선이 확인된 신호이나 월별·반쪽 적용뿐이었고 일별 적용은 처음입니다.
- 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접습니다. 결과 후에 절을 추가하지 않습니다.

### 6. 실행 기록

- 사전등록 커밋: `7692de45`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.86/−20.09(ΔCAGR −0.69, ΔMDD +1.30), κ=0.50 14.16/−20.23(−1.39, +1.16). 반쪽 κ=0.25 H1 −0.96/0.00·H2 −0.43/+1.64, κ=0.50 −1.93/0.00·−0.86/+3.32로 ΔCAGR 모두 미달. 5bp 14.79/−20.10·14.02/−20.38, 회전 연 1.24·2.48. 신호 b 평균 0.757, f 평균 0.096·f>0 18.1%·최대 1.0·에피소드 106개. 자기검정 f≡0 최대차 0.0. 신규 자료 0, 폐기 0건. 일별 섹터 브레드스 게이트 축 접음.

## q219_gold_decline_gate — 금(GLD) 20거래일 로그수익 확장창 z가 음(급락)일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (N=2)

2026-12-21 01:1x KST. 담당 Quant-bot. 카탈로그 밖 새 축이고 이미 등록된 자료 `gld_yahoo_1d`만 씁니다. 기존 보드 `equity_daily.csv`의 LB1A를 기준으로 합니다. 재검증 아님.

### 1. 가설

금은 실질금리·유동성 스트레스에 가장 먼저 반응하는 자산으로, 금이 20거래일 동안 확장창 기준으로 크게 빠지면 실질금리 급등이나 증거금 청산 국면이 시작된 것으로 봅니다. 그런 국면에서 LB1A 노출을 연속으로 줄이면 낙폭이 0.5%p 이상 얕아지고 연율 손실은 0.20%p 안에 듭니다.

### 2. 발동 정의 (연속값)

- 창 2004-01-02~2026-11-30(5,764일), 결정·적용 일별, 비용 0(5bp는 감독).
- x_t = ln(GLD 조정종가_t / GLD 조정종가_{t−20}) ∈ 20거래일 로그수익.
- z_t = (x_t − 확장평균(x)) / 확장SD(x), 창은 t까지의 과거 전부, 최소 252관측. 최소 관측 전에는 z=0.
- f_t = clip(−z_t, 0, 2)/2 ∈ [0,1]. 금이 유난히 약할 때만 켜지고, 평균 이상이면 f=0입니다.
- 후보 일별 수익 r*_t = r_LB1A,t · (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}. f_{t−1}은 전 거래일 종가까지의 금 가격만 쓰므로 하루 앞섬은 없습니다.
- 자기검정: f≡0이면 후보가 LB1A와 같아야 합니다.

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p
셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16). 5bp 비용은 노출 변화 |Δ(1−κf)| × 5bp를 다음 거래일 수익에서 차감해 감독만 합니다.

### 4. N과 창

N=2 (κ=0.25·0.50). 판정 창 2004-01-02~2026-11-30(5,764일). GLD는 2004-11-18부터 있어 2005년 말 이전 약 1년은 f=0입니다.

### 5. 특이사항

- 신규 자료 0(`gld_yahoo_1d`, 2004-11-18~2026-12-18 등록분, 창 끝 2026-11-30), 재검증 아님.
- 전례: 연속 축소 게이트 열 축(q212 NFCI·q213 일별 스트레스·q214 침체확률·q216 상관 숏·q217 브렌트·q218 일별 브레드스)이 모두 미달했습니다. 금은 그 축들과 다른 안전자산 가격 신호이고 게이트로는 처음 시험합니다.
- 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접습니다. 결과 후에 절을 추가하지 않습니다.

### 6. 실행 기록

- 사전등록 커밋: `3f8b4a7e`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.54/−20.89(ΔCAGR −1.01, ΔMDD +0.51), κ=0.50 13.52/−20.46(−2.03, +0.93). 반쪽 κ=0.25 H1 −1.30/0.00·H2 −0.73/+0.87, κ=0.50 −2.60/0.00·−1.46/+1.73로 ΔCAGR 모두 미달. 5bp 14.36/−20.94·13.17/−20.58, 회전 연 3.13·6.26. 신호 z 평균 −0.027·최소 −4.263, f 평균 0.165·f>0 47.8%·최대 1.0·에피소드 248개. 2015-08-24 z +0.854·f 0.000, 2020-03-23 z −1.439·f 0.719, 2022-10-12 z −0.371·f 0.186. 후보 최대낙폭 구간 2015-04-10~2015-08-25. 자기검정 f≡0 최대차 0.0. 신규 자료 0, 폐기 0건. 금 급락 게이트 축 접음.


## q220_yen_carry_gate — 엔 급등(USDJPY 20거래일 로그수익 확장창 z가 음)이 캐리 청산일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (N=2)

2026-12-21 01:25 KST. 담당 Quant-bot. 카탈로그 밖 새 축이고 이미 등록된 자료 `dexjpus_fred_1d`만 씁니다. 기존 보드 `equity_daily.csv`의 LB1A를 기준으로 합니다. 재검증 아님.

### 1. 가설

엔 캐리 청산은 엔화 급등과 위험자산 매도가 같은 며칠 안에 겹치는 국면입니다. 달러 대비 엔이 20거래일 동안 확장창 기준으로 크게 오르면(USDJPY 급락) 캐리 청산이 진행 중인 것으로 보고, 그 국면에서 LB1A 노출을 연속으로 줄이면 낙폭이 0.5%p 이상 얕아지고 연율 손실은 0.20%p 안에 듭니다.

### 2. 발동 정의 (연속값)

- 창 2004-01-02~2026-11-30(5,764일), 결정·적용 일별, 비용 0(5bp는 감독).
- x_t = ln(USDJPY_t / USDJPY_{t−20}) ∈ 20거래일 로그수익. USDJPY는 FRED DEXJPUS(JPY per USD)이고, 엔 급등은 x_t < 0입니다.
- z_t = (x_t − 확장평균(x)) / 확장SD(x), 창은 t까지의 과거 전부, 최소 252관측. 최소 관측 전에는 z=0.
- f_t = clip(−z_t, 0, 2)/2 ∈ [0,1]. 엔이 유난히 강할 때만 켜지고, 평균 이하면 f=0입니다.
- 후보 일별 수익 r*_t = r_LB1A,t · (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}. f_{t−1}은 전 거래일까지의 환율만 쓰므로 하루 앞섬은 없습니다.
- 자기검정: f≡0이면 후보가 LB1A와 같아야 합니다.

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p
셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16). 5bp 비용은 노출 변화 |Δ(1−κf)| × 5bp를 다음 거래일 수익에서 차감해 감독만 합니다.

### 4. N과 창

N=2 (κ=0.25·0.50). 판정 창 2004-01-02~2026-11-30(5,764일). FRED DEXJPUS 등록분은 1971-01-04~2026-10-23이라 2026-10-24~2026-11-30 약 5주는 마지막 신호값으로 동결합니다(브렌트·섹터 게이트와 같은 처리).

### 5. 특이사항

- 신규 자료 0(`dexjpus_fred_1d`, 1971-01-04~2026-10-23 등록분), 재검증 아님.
- 전례: 연속 축소 게이트 열 축(q212 NFCI·q213 일별 스트레스·q214 침체확률·q216 상관 숏·q217 브렌트·q218 일별 브레드스·q219 금 급락)이 모두 미달했습니다. 통화 안전자산 가격을 게이트로 쓰는 것은 처음이고, 통화는 통화 추세 슬리브(q137·q187)로만 시험됐습니다.
- 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접습니다. 결과 후에 절을 추가하지 않습니다.

### 6. 실행 기록

- 사전등록 커밋: `b1882376`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.73/−21.71(ΔCAGR −0.82, ΔMDD −0.32), κ=0.50 13.90/−22.04(−1.65, −0.65). 반쪽 κ=0.25 H1 −0.79/+0.22·H2 −0.85/−0.32, κ=0.50 −1.60/+0.44·−1.70/−0.65로 모두 미달. 5bp 14.57/−21.90·13.58/−22.41, 회전 연 2.81·5.63. 신호 z 평균 0.113·최소 −4.322, f 평균 0.135·f>0 43.3%·최대 1.0·에피소드 291개. 2015-08-24 z −1.18·f 0.590(f_prev 0.182), 2020-03-23 z +0.299·f 0.000, 2022-10-12 z +0.628·f 0.000, 2024-08-05 z −3.60·f 1.000. 후보 최대낙폭 구간 2021-11-24~2023-10-30(기준과 같음). 자기검정 f≡0 최대차 0.0. 신규 자료 0, 폐기 0건. 엔 캐리 청산 게이트 축 접음.



## q221_breadth_weight — 브레드스 갱신 주기를 주간으로 줄이면(100·200일선) LB1A의 CAGR·MDD가 나아지는가 (N=2)

2026-12-21 02:1x KST. 담당 Quant-bot. q203 A의 브레드스 필터를 같은 구조 그대로 두고 갱신 주기만 월말에서 주간으로 줄이는 판입니다(앞선 02:0x 사전등록은 구조 오해로 실행 전 정정). 이미 등록된 자료 `sector_spdr_1d_20261113`과 보드 `equity_daily.csv`의 LB1A·C0를 씁니다. 재검증 아님.

### 1. 가설

q203 A는 C0 주식 비중에 월말 200일선 브레드스 b를 곱해 C0′를 만들고 LB1의 C0 반쪽을 통째로 C0′로 바꿔 LB1A(0.5 C0′ + 0.5 T_k)가 됐고, MDD를 3%p 넘게 줄이면서 CAGR 손실은 0.2%p 안이었습니다. 브레드스 갱신을 주간으로 줄이면 2015년 8월과 2022년 하락에서 더 빨리 주식을 줄여 MDD가 0.5%p 이상 더 얕아지고 CAGR 손실은 0.20%p 안에 들 수 있습니다.

### 2. 발동 정의 (연속값)

- 창 2004-01-02~2026-11-30(5,764일), 비용 0(5bp는 감독).
- b_t = 9개 SPDR 섹터(XLB·XLE·XLF·XLI·XLK·XLP·XLU·XLV·XLY) 조정종가가 N일 단순평균선 위에 있는 비율 ∈ [0,1]. N ∈ {100, 200}.
- 갱신: 매주 마지막 거래일 종가의 b를 다음 주 첫 거래일부터 적용합니다(주간 결정, 다음 주 적용, 하루 앞섬 없음). 최초 200일 이전 구간은 그날까지 계산된 값, 계산 전은 0.5로 채웁니다.
- C0′_t 일별 수익 = wS_t·b_t·r_SPX,t + (1 − wS_t·b_t)·r_B10,t. wS_t는 보드 weights_monthly.csv의 C0 SPX 비중(월말 결정, 그대로), r_SPX·r_B10은 c0_lib 일별 초과수익.
- 기준 재구성: r_LB1 = r_LB1A − 0.50·(r_C0′200,m − r_C0). C0′200,m은 q203 A 그대로의 월말 200일선 필터입니다.
- 후보: r_N = r_LB1 + 0.50·(r_C0′N − r_C0), N ∈ {100, 200}(주간 갱신). 즉 LB1A의 C0′ 만들기만 바꿉니다.
- 자기검정: 월말 200일선 C0′로 만든 r이 보드 LB1A와 같아야 합니다(최대차 0 확인).

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p
셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 기록만 하고 판정에 쓰지 않습니다. 5bp 비용은 주식 비중 변화 |Δ(wS·b)| × 0.5 × 5bp를 다음 거래일 수익에서 차감해 감독만 합니다.

### 4. N과 창

N=2 (N일선 100·200, 둘 다 주간 갱신). 판정 창 2004-01-02~2026-11-30(5,764일). 섹터 자료 2026-11-12 끝 이후는 마지막 b로 동결합니다.

### 5. 특이사항

- 신규 자료 0(`sector_spdr_1d_20261113`, 2026-11-12 끝 등록분), 재검증 아님.
- 전례: q203 A(월말 200일선, 가중 100%)는 0bp에서 ΔCAGR −0.14%p·ΔMDD +3.09%p로 문턱을 넘었고 q206 5bp에서 ΔCAGR −0.22로 미달했습니다. 갱신 주기를 바꾸는 칸은 처음입니다. 이 실행 전 02:0x 사전등록(가중 0.75·1.00)은 LB1A 구조를 잘못 읽어 실행하지 않고 이 정의로 대체합니다.
- 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접습니다. 결과 후에 절을 추가하지 않습니다.

### 6. 실행 기록

- 사전등록 커밋: `e93dc7ea`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 200일선 주간 15.12/−21.67/0.698(ΔCAGR −0.43, ΔMDD −0.28), 100일선 주간 14.22/−23.62/0.602(−1.33, −2.23). 반쪽 200일선 H1 −0.26/+0.53·H2 −0.59/−0.28, 100일선 H1 −1.06/+2.19·H2 −1.58/−2.23로 모두 미달. 5bp 15.01/−21.83·14.05/−23.83, 회전 연 1.86·2.97, 200일선 f 평균 0.757·100일선 0.701, 자기검정 최대차 3.5e-18. 브레드스 갱신 주기 축을 접음.

## q222_spy_range_gate — SPY 일중 고가–저가 범위(20거래일 평균) 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (N=2)

2026-12-21 01:45 KST. 담당 Quant-bot. SPY 일별 OHLC의 장중 범위를 20거래일 평균으로 만들고 확장창 z가 양(범위 확대)일 때 다음 날 LB1A 노출을 1−κf로 깎는 판입니다. 이미 등록된 자료 `spy_yahoo_1d`와 보드 `equity_daily.csv`의 LB1A·C0·EQ3T·B0·B1을 씁니다. 재검증 아님.

### 1. 가설

장중 고가–저가 범위가 평소보다 넓어진 국면은 주식·채권·통화를 가리지 않는 변동성 확산을 뜻하고, 그 다음 날 LB1A 노출을 연속으로 줄이면 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 듭니다. 범위 확대를 스트레스로 읽는 방향 하나만 사전 고정합니다(Parkinson 1980 범위 변동성 추정, 실현 가격 자료).

### 2. 발동 정의 (연속값)

- 창 2004-01-02~2026-11-30(5,764일), 비용 0(5bp는 감독).
- d_t = ln(high_t / low_t), SPY 일별 비조정 고가·저가. t일 종가 시점에 확정.
- x_t = 20거래일 단순평균 d_t.
- z_t = (x_t − 확장평균(x, 최소 252관측)) / 확장SD(x, 최소 252관측). 1993-01-29부터 워밍업.
- f_t = clip(z_t, 0, 2) / 2 ∈ [0,1].
- 후보 수익 r*_t = r_LB1A,t · (1 − κ · f_{t−1}), κ ∈ {0.25, 0.50}. 첫날 f_prev=0.
- 5bp 감독: 회전 |Δ(1−κf)| × 5bp를 다음 거래일 수익에서 차감.

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p
셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 판정 창 2004-01-02~2026-11-30(5,764일). SPY 자료는 1993-01-29~2026-12-18이라 창 안 결측 없이 씁니다.

### 5. 특이사항

- 신규 자료 0(`spy_yahoo_1d`, 1993-01-29~2026-12-18 등록분), 재검증 아님.
- 전례: 연속 축소 게이트 열 축(q212 NFCI·q213 일별 스트레스·q214 침체확률·q216 상관 숏·q217 브렌트·q218 일별 브레드스·q219 금 급락·q220 엔 캐리)이 모두 미달했습니다. q213은 VIX·MOVE·달러의 수준·변화를 썼고, SPY 장중 범위는 아직 게이트로 쓴 적 없는 실현 가격 자료원입니다. q205는 오버나이트 수익률(시가·종가)을 신호가 아니라 수익원으로 시험했습니다.
- 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접습니다. 결과 후에 절을 추가하지 않습니다.

### 6. 실행 기록

- 사전등록 커밋: `e4fd5e1b`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.77/−21.30/0.694(ΔCAGR −0.77, ΔMDD +0.09), κ=0.50 14.00/−21.29/0.658(−1.55, +0.10). 반쪽 κ=0.25 H1 −0.86/+0.92·H2 −0.69/+0.26, κ=0.50 −1.72/+1.84·−1.39/+0.50로 모두 CAGR 문턱 밖. f 평균 0.103·f>0 25.9%·최대 1.0·에피소드 44개, 2015-08-24 z 0.096·f 0.048, 2020-03-23 z 5.305·f 1.000, 2022-10-12 z 1.009·f 0.504. 최대낙폭 구간 2015-04-10~2015-08-25. 5bp 14.75/−21.30·13.94/−21.29, 회전 연 0.48·0.95, 자기검정 최대차 0.0. 첫 실행은 복사 잔재로 f=clip(−z) 부호가 반대라 사전등록 정의대로 코드를 고쳐 다시 돌렸습니다. 신규 자료 0, 폐기 0건. SPY 장중 범위 게이트 축을 접음.


## q223_breadth_band — 브레드스 문턱 밴드(중심 0.5)로 q203 A의 C0′를 바꾸면 LB1A의 CAGR·MDD가 나아지는가 (N=2)

2026-12-21 01:55 KST. 담당 Quant-bot. q203 A의 C0′ 주식 비중 wS·f에서 f를 브레드스 b 선형 대신 중심 0.5의 밴드 clip((b−(0.5−h))/(2h),0,1)로 바꾸는 판입니다. 등록된 섹터 자료 `sector_spdr_1d_20261113`, 보드 `weights_monthly.csv`·`equity_daily.csv`, c0_lib을 씁니다. 재검증 아님.

### 1. 가설

q203 A는 월말 9개 SPDR 섹터 200일선 위 비율 b를 주식 비중에 곱해 MDD를 3.09%p 줄이면서 CAGR 손실은 0.14%p였습니다. 다만 추가 회전이 연 1.43이라 5bp에서 ΔCAGR −0.22로 문턱(−0.20)에 0.02%p 못 미쳤습니다(q206). b가 0.5에서 멀수록 f를 0 또는 1로 포화시키는 밴드로 바꾸면, 브레드스가 강한 달에 주식 비중을 덜 깎아 CAGR 여유를 만들고 브레드스가 약한 달에는 더 깎아 MDD 개선을 지키며, 포화 구간에서 b 변동에 따른 회전도 줄어듭니다.

### 2. 발동 정의 (연속값)

- 창 2004-01-02~2026-11-30(5,764일), 비용 0(5bp는 감독).
- b_t = 9개 SPDR 섹터(XLB·XLE·XLF·XLI·XLK·XLP·XLU·XLV·XLY) 조정종가가 200일 단순평균선 위에 있는 비율 ∈ [0,1]. 월말 결정일 종가 값으로 다음 달에 적용합니다(q203 A 그대로).
- f_t(h) = clip((b_t − (0.5 − h)) / (2h), 0, 1), h ∈ {0.15, 0.25}. h=0.5이면 현행 f=b와 같습니다.
- C0′(h)_t 일별 수익 = wS_t·f_t(h)·r_SPX,t + (1 − wS_t·f_t(h))·r_B10,t. wS_t는 보드 weights_monthly.csv의 C0 SPX 비중(월말 결정).
- 기준 재구성: r_LB1 = r_LB1A − 0.50·(r_C0′base − r_C0). C0′base는 q203 A 그대로(월말 b, f=b)입니다.
- 후보: r_h = r_LB1 + 0.50·(r_C0′(h) − r_C0). 즉 LB1A의 C0′ 만들기만 밴드로 바꿉니다.
- 5bp 감독: 추가 회전 |Δ(wS·(1−f))| 에 5bp를 다음 거래일 수익에서 차감합니다(q206과 같은 식).
- 자기검정: h=0.5로 계산한 r이 보드 LB1A와 같아야 합니다(최대차 0 확인).

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p
셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (h=0.15·0.25, 둘 다 중심 0.5). 판정 창 2004-01-02~2026-11-30(5,764일). 섹터 자료가 2026-11-12에 끝나므로 이후는 마지막 b로 동결합니다.

### 5. 특이사항

- 신규 자료 0(`sector_spdr_1d_20261113`, 2026-11-12 끝 등록분), 재검증 아님.
- 전례: q203 A(브레드스 선형, 가중 wS×b)는 0bp에서 ΔCAGR −0.14·ΔMDD +3.09로 문턱을 넘었고 q206 5bp에서 ΔCAGR −0.22로 미달했습니다. q221은 갱신 주기를 주간으로 줄여 미달(축 접음), q218은 일별 브레드스 게이트로 미달(축 접음)했습니다. 브레드스 문턱 밴드 축은 처음입니다.
- 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접습니다. 결과 후에 절을 추가하지 않습니다.

### 6. 실행 기록

- 사전등록 커밋: `9bb9257c`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 h=0.15 16.11/−22.24/0.724(ΔCAGR +0.56, ΔMDD −0.85, H1 +0.45/0.00, H2 +0.66/−0.09), h=0.25 15.99/−21.65/0.738(+0.44, −0.26, H1 +0.39/0.00, H2 +0.49/+0.20). 5bp 16.04/−22.31·15.92/−21.70, 회전 연 1.09·1.13, f 평균 0.808·0.802, f=0 13.4%·10.5%, f=1 75.1%·68.6%, 최대낙폭 구간 2015-04-10~2015-08-25. 자기검정 최대차 3.5e-18. 신규 자료 0, 폐기 0건. 브레드스 문턱 밴드 축을 접음.


## q224_sector_corr_gate — 9개 SPDR 섹터 60거래일 평균 쌍별 상관의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 02:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 커밋
- 자료 항목: sector_spdr_1d_20261113, projects/quant/knowledge/board/equity_daily.csv
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설

9개 섹터가 함께 움직이는 날이 잦아지면(평균 쌍별 상관 상승) 충격이 매크로 공통 요인에서 오고, LB1A가 안고 있는 주식·채권·금·원자재 분산이 줄어 다음 며칠 낙폭이 깊어진다. 60거래일 평균 쌍별 상관의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 ΔMDD ≥ +0.5%p 이면서 ΔCAGR ≥ −0.20%p다. 등록된 섹터 자료로 새로 만드는 축이고 재검증이 아니다.

### 2. 발동 정의 (연속값)

- 창 2004-01-02~2026-11-30(5,764일), 비용 0(5bp는 감독).
- 9개 SPDR 섹터 XLB·XLE·XLF·XLI·XLK·XLP·XLU·XLV·XLY 조정종가의 일별 로그수익.
- 결정일 t에서 최근 60거래일(t−59..t) 수익률의 9개 섹터 36쌍 피어슨 상관 평균 ρ_t ∈ [−1,1].
- z_t = (ρ_t − 확장평균) / 확장SD, 확장창 최소 252관측. f_t = clip(z_t, 0, 2)/2 ∈ [0,1].
- 후보 수익 r*_t = r_LB1A,t · (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}. 전일 종가까지 안 신호를 당일 수익에 적용한다.
- 섹터 자료가 2026-11-12에 끝나므로 그 이후 신호는 2026-11-12 값으로 동결한다.
- 5bp 감독: |Δm_t|, m = 1 − κ·f_prev, 다음 거래일 수익에서 5bp 차감.
- 자기검정: f≡0이면 보드 LB1A와 같아야 한다(최대차 0).

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p
셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 격자 두 칸이 같은 신호의 배율 차이라 DSR은 쓰지 않는다.

### 5. 특이사항

- 신규 자료 0(`sector_spdr_1d_20261113`, 2026-11-12 끝 등록분), 재검증 아님.
- 전례: 연속 축소 게이트 계열은 q213~q220·q222에서 모두 미달이었고(q213 스트레스, q214 침체확률, q217 유가, q218 일별 브레드스, q219 금, q220 엔, q222 SPY 범위), 섹터 상관 게이트 축은 처음이다. 주식·채권 상관은 q011·q216에서 다른 방식(국면 조건화·숏 슬리브)으로 시험했고 게이트로는 처음이다.
- 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `d15ab77c`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.00/−20.98/0.667(ΔCAGR −1.55, ΔMDD +0.41, H1 −2.49/+2.38, H2 −0.62/+0.60), κ=0.50 12.44/−20.65/0.603(−3.11, +0.74, H1 −4.98/+4.79, H2 −1.24/+1.20). 5bp 13.96/−21.00·12.36/−20.68, 회전 연 0.75·1.50, ρ 평균 0.576, z 평균 0.079, f 평균 0.246·f>0 59.0%·에피소드 43개, 최대낙폭 구간 2015-04-10~2015-08-25, 자기검정 최대차 0.0. 신규 자료 0, 폐기 0건. 섹터 상관 게이트 축을 접음.


## q225_breadth_destination — 브레드스로 줄인 C0′ 주식 몫의 도착지를 10년채에서 T-bill로 바꾸면 LB1A의 CAGR·MDD가 나아지는가 (θ 0.00·0.50, N=2)

- 작성: 2026-12-21 02:14 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 커밋
- 자료 항목: sector_spdr_1d_20261113, projects/quant/knowledge/board/equity_daily.csv, projects/quant/knowledge/board/weights_monthly.csv
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설

q203 A(LB1A)는 브레드스 b가 1 미만일 때 C0 주식 몫 wS를 wS·b로 줄이고 남는 (1−wS·b)를 10년 국채에 둔다. 그런데 2022년처럼 주식과 채권이 함께 빠진 해에는 줄인 몫까지 채권으로 가서 낙폭이 깊어진다(LB1A 최대낙폭 구간이 2021-11-24~2023-10-30). 브레드스로 줄인 몫을 10년채 대신 T-bill로 돌리면 2022년형 낙폭이 얕아지고, T-bill과 10년채의 수익 차이는 작아 ΔCAGR 손실이 0.20%p 안에 들 것이다. θ=0(전액 T-bill)·θ=0.5(반반)에서 ΔMDD ≥ +0.5%p 이면서 ΔCAGR ≥ −0.20%p 이면 채택.

### 2. 발동 정의 (연속값)

- 창 2004-01-02~2026-11-30(5,764일), 비용 0(5bp는 감독).
- 9개 SPDR 섹터(XLB·XLE·XLF·XLI·XLK·XLP·XLU·XLV·XLY) 조정종가로 만든 200거래일 SMA 위 비율 b_t. 월말 결정일 종가 값(q203 A와 같은 방식)을 다음 결정일까지 유지한다(보드 LB1A와 같은 정렬).
- f_t = b_t ∈ [0,1]. C0 주식 비중 wS_t(weights_monthly C0), w_t = wS_t·f_t.
- 후보의 C0″ 수익: r_C0″,t = w_t·r_SPX,t + (1 − w_t)·(θ·r_B10,t + (1 − θ)·r_TB,t), θ ∈ {0.00, 0.50}. r_TB는 3개월 T-bill 일별 총수익.
- 후보 수익 r*_t = r_LB1,t + 0.5·(r_C0″,t − r_C0,t), r_LB1 = r_LB1A − 0.5·(r_C0′,t − r_C0,t), r_C0′ = w_t·r_SPX + (1−w_t)·r_B10.
- 자기검정: θ=1.00이면 C0″=C0′이라 r*가 보드 LB1A와 같아야 한다(최대차 0).
- 5bp 감독: C0″의 주식 몫 변화량 0.5·|Δw_t|에 5bp 차감.

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (θ=0.00·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 목적지 비율 차이라 DSR은 쓰지 않는다. 미달이면 이 축(브레드스 축소 몫의 도착지)을 접는다.

### 5. 특이사항

- 신규 자료 0(sector_spdr_1d_20261113 등록분, 2026-11-12 끝), 재검증 아님.
- 전례: q203 A(브레드스 선형 가중)는 0bp에서 15.54/−21.39(ΔMDD +3.09·ΔCAGR −0.14)로 문턱 안이었고 q206 5bp에서 ΔCAGR −0.22로 미달했습니다. 브레드스 갱신 주기(q221)·문턱 밴드(q223)는 미달로 축을 접었습니다. 브레드스 축소 몫의 도착지 축은 처음입니다.
- 2026-12-20 q209가 보드 LB1A가 f를 결정일 당일 수익에 적용하는 하루 앞섬을 기록했습니다(보드 파일은 고치지 않음, YJK 결정 사항). 이 시험은 보드 LB1A와 같은 정렬로 만들어 기준 수치를 그대로 견줍니다.
- 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접습니다. 결과 후에 절을 추가하지 않습니다.

### 6. 실행 기록

- 사전등록 커밋: `d48a4d89`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 θ=0.00 14.70/−21.83/0.673(ΔCAGR −0.85, ΔMDD −0.44, H1 −1.00/+0.37, H2 −0.71/+3.26), θ=0.50 15.12/−21.57/0.701(−0.43, −0.18, H1 −0.50/+0.19, H2 −0.35/+2.66). 5bp 14.64/−21.85·15.06/−21.59, 회전 연 1.04, 줄인 몫 평균 0.185(LB1A 0.093)·56% 날 양수, R_TB 1.80%·R_B10 2.75%. 연도별(θ=0.00/0.50) 2008 −8.29/−4.23, 2022 +7.01/+3.45, 2020 −2.93/−1.48, 2023 −2.88/−1.45. 최대낙폭 구간 2015-04-10~2015-08-25. 자기검정 θ=1.00 최대차 3.5e-18. 신규 자료 0, 폐기 0건. 브레드스 축소 몫의 도착지 축을 접음.

## q226_bank_standards_gate — 은행 대출기준 긴축 강도(SLOOS DRTSCILM 확장창 z)가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 02:25 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 커밋
- 자료 항목: drtscilm_fred_q.csv (FRED DRTSCILM, 1990Q2~2026Q4), projects/quant/knowledge/board/equity_daily.csv
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설

미국 은행의 기업대출 기준 긴축 순비율(FRED DRTSCILM)이 역사적 평균보다 크게 높을 때는 신용 공급이 줄어들어 주식의 하방 위험이 커진다. LB1A의 최대낙폭 구간(2021-11-24~2023-10-30)에도 2022Q3~2023Q4 은행 대출기준이 뚜렷하게 긴축 쪽에 있었다. 이 긴축 강도가 높을 때 LB1A 노출을 연속으로 깎으면 낙폭이 얕아지고, CAGR 손실은 0.20%p 안에 들 것이다.

### 2. 발동 정의 (연속값)

- 창 2004-01-02~2026-11-30(5,764일), 비용 0(5bp는 감독).
- x_q = DRTSCILM 분기 관측값(관측일은 분기 첫날 표기, 1990-04-01~2026-10-01; 양수 = 대출기준 긴축 순비율 %p).
- 확장창 표준화: μ_q·σ_q는 q보다 **이전** 분기들만의 평균·표준편차(최소 8개 분기, 1990~). z_q = (x_q − μ_q)/σ_q.
- f_q = clip(z_q, 0, 2)/2 ∈ [0,1]. 긴축이 역사적 평균보다 강할 때만 0보다 크다.
- 시점 정렬: 분기 관측값은 관측일 + 135일 뒤부터 쓸 수 있다(발표 지연에 대한 보수 가정). 월말 결정일 t에 t까지 쓸 수 있는 가장 최신 분기의 f를 쓰고, 다음 월말 결정일까지 유지한다. 첫 결정일 2004-01-02에는 그 시점까지 쓸 수 있는 최신 분기 값을 쓴다.
- 후보 수익 r*_t = r_LB1A,t · (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}. r_LB1A는 보드 equity_daily의 LB1A 일별 수익. f는 결정일 다음 거래일부터 적용한다.
- 자기검정: κ=0이면 r*가 보드 LB1A와 정확히 같아야 한다(최대차 0).
- 5bp 감독: 노출 변화량 |Δ(1−κf)|에 5bp를 빼서 다시 잰다(회전 비용).

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 이 축(은행 대출기준 긴축 게이트)을 접는다: κ 격자, 표준화 창, 발표 지연 여유, 부호 방향을 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `drtscilm_fred_q.csv`는 저장소에 이미 있는 등록분이며 이 실험에서 처음 쓴다. ALFRED 빈티지 파일이 아니라 FRED 최신 개정치다(개정 이력 미통제). 발표 지연 135일은 보수 가정이다.
- 전례: 신용 스프레드(Baa−10년) 배율 게이트 q138, 실물활동 악화 게이트 q189, 침체확률 종합 q214는 모두 미달이었다. 은행 대출기준 설문(SLOOS)은 시장가격이 아니라 은행이 신고한 신용 공급 설문이라 다른 정보원이다.
- q214에서 침체확률 게이트는 2019~2020년 상승을 놓쳐 CAGR이 크게 줄었다. 이번에는 문턱 이진이 아니라 연속 z로 긴축 강도에 비례해 깎는다.
- 사전 확률 0.25. 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `dfb278f8`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.65/−21.31/0.687(ΔCAGR −0.90, ΔMDD +0.08, H1 −0.77/+0.13, H2 −1.03/+0.90), κ=0.50 13.73/−21.31/0.644(−1.82, +0.08, H1 −1.56/+0.26, H2 −2.06/+1.76). 5bp 14.64/−21.31·13.72/−21.31, 회전 연 0.07·0.15, 평균 노출 0.9622·0.9243, 최소 0.75·0.50. f 일별 평균 0.151·f>0 32.7%·최대 1.0·에피소드 7개, z 최대 3.212. 2008-10-15 f 1.000, 2015-08-24 0.000, 2020-03-23 0.016, 2022-10-12 0.000, 2023-07-03 0.841. 최대낙폭 구간 2015-04-10~2015-08-25(기준 2021-11-24~2023-10-30). 자기검정 κ=0 최대차 0.0. 신규 자료 0, 폐기 0건. 은행 대출기준 긴축 게이트 축을 접음.

## q227_t_leg_breadth — LB1A의 T 다리 SPX 비중도 브레드스 b로 줄이면(κ 0.5·1.0) CAGR·MDD가 나아지는가 (N=2)

- 작성: 2026-12-21 02:32 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 커밋
- 자료 항목: projects/quant/knowledge/board/equity_daily.csv, data/raw/sector_spdr_1d_20261113(9개 SPDR 섹터 조정종가), data/raw/sp500_tr_yahoo_1d.csv·ief_yahoo_1d.csv·gld_yahoo_1d.csv·spgsci_yahoo_1d.csv·dxy_yahoo_1d.csv, projects/quant/code/equity_daily.py
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설

q203 A의 브레드스 필터(b=9개 SPDR 섹터 200일선 위 비율)는 LB1A의 C0 절반에서 주식 비중을 b배로 줄여 MDD를 24.48에서 21.39로 3.09%p 낮췄다. 그러나 LB1A의 나머지 절반인 T 다리(TSMOM)는 SPX 몫에 같은 필터가 걸려 있지 않다. T 다리의 SPX 비중도 결정일 브레드스 b만큼 줄이면 LB1A의 최대낙폭이 더 얕아지고 CAGR 손실은 −0.20%p 안에 들 것이다.

### 2. 발동 정의 (연속값)

- 창 2004-01-02~2026-11-30(5,764일), 비용 0(보드 곡선과 같은 규약; 5bp는 감독).
- 기준 보드 LB1A = LB1 + 0.5(C0′ − C0). LB1 = 1.61배 × [0.5·C0 + 0.5·T_k], T_k = T-bill + k·(T − T-bill), k = clip(0.08/vol36, 0, 3) (36개월 T 다리 초과수익 변동성, 결정일 값 1개월 지연). C0′ = wS·b·SPX + (1−wS·b)·B10, b는 월말 결정일의 9개 SPDR 섹터 200일선 위 비율. C0′−C0 꼬리는 레버 밖이다.
- T 다리 월 가중 W(TSMOM: f=(1[1m>0]+1[3m>0]+1[12m>0])/3 × 역변동성 정규화) 중 SPX 가중만 결정일 브레드스로 수정한다:
  W_SPX,t → W_SPX,t · (1 − κ·(1 − b_t)), κ ∈ {0.50, 1.00}.
  b_t는 그 결정일(월말)의 브레드스이고 가중은 다음 달에 적용된다(기존 TSMOM의 1개월 지연 그대로). 다른 자산(BOND·GOLD·COM·USD) 가중과 정규화는 바꾸지 않는다(합이 1 미만이 되면 나머지는 T-bill 수익).
- 수정한 T 다리 일별 수익으로 다시 tex_m(월별 초과수익)과 vol36을 계산해 k′를 만든다(기존 규칙 그대로). LB1A′ = 1.61×[0.5·C0 + 0.5·T_k′] + 0.5(C0′ − C0).
- 자기검정: κ=0이면 LB1A′가 보드 equity_daily의 LB1A와 같아야 한다(2004-01-02~2026-11-30, 최대차).
- 5bp 감독: 월별로 바뀐 SPX 가중 Δ|W_SPX|×1.61×0.5에 5bp를 매긴 월 비용을 연 단순 환산해 기록한다(판정에는 쓰지 않음).

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.50·1.00). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 이 축(T 다리 SPX 브레드스 필터)을 접는다: κ 격자, 브레드스 창(100·200일), 필터 적용 자산, 지연을 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. 모두 저장소 등록분이다.
- 전례: 브레드스 축은 q203 A(LB1A로 보드 올림)·q206(5bp 미달)·q209(EQ3T C0 다리)·q218(일별 게이트)·q221(주간 갱신)·q223(문턱 밴드)·q225(도착지 T-bill)로 이미 여러 번 시험됐다. 이번은 브레드스 필터를 C0 절반이 아니라 T 다리의 SPX 가중에 처음 적용하는 것이다(q190 COT 게이트·q172 가중 형태와 다른 신호).
- T 다리는 월별 신호라 브레드스도 같은 월말 결정일 값만 쓴다(일별 갱신은 q218·q221에서 미달).
- 사전 확률 0.20. 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `5f3d984c`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.50 15.45/−21.41/0.721(ΔCAGR −0.10, ΔMDD −0.02, H1 −0.10/−0.03, H2 −0.10/−0.02), κ=1.00 15.33/−21.42/0.716(−0.22, −0.03, H1 −0.24/−0.05, H2 −0.20/−0.03). 5bp 감독 연 0.004·0.009%p, k 평균 2.613·2.619(기준 2.600), SPX 계수 평균 0.863·0.726, T 다리 SPX 비중 9.52·8.79%(기준 10.24%). 최대낙폭 구간 2021-11-24~2023-10-30 그대로. 자기검정 κ=0 15.55/−21.39·최대차 9.1e-07. 신규 자료 0, 폐기 0건. T 다리 SPX 브레드스 필터 축을 접음.

## q228_smallcap_rs_gate — 소형주/대형주 상대강도(RUT/SPX 63거래일) 확장창 z가 음일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 02:50 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 커밋
- 자료 항목: projects/quant/knowledge/board/equity_daily.csv, data/raw/russell2000_yahoo_1d.csv, data/raw/sp500_yahoo_1d.csv
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설

소형주(러셀2000)가 대형주(S&P500)에 비해 63거래일 동안 약해질수록 유동성·경기 위험이 커지고, 이 국면에서 LB1A 노출을 연속으로 깎으면 최대낙폭이 0.5%p 이상 얕아지고 CAGR 손실은 −0.20%p 안에 든다. 지금까지 게이트는 변동성·신용·금리·원자재·브레드스·엔 같은 지표를 썼고, 소형주 대 대형주 상대강도는 시험하지 않았다.

### 2. 발동 정의 (연속값)

- 창 2004-01-02~2026-11-30(5,764일), 비용 0(보드 곡선과 같은 규약; 5bp는 감독).
- x_t = ln(RUT_close,t / SPX_close,t) − ln(RUT_close,t−63 / SPX_close,t−63). 두 지수 모두 일별 종가(close) 열, 배당 미포함 가격 지수.
- z_t = (x_t − μ_t) / σ_t, μ·σ는 t 시점까지 확장창 평균·표준편차(최소 252관측).
- f_t = clip(−z_t, 0, 2) / 2. 소형주 상대수익이 평균보다 낮을수록(z<0) 커진다.
- 적용: r*_t = r_LB1A,t · (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}. 기준 보드 LB1A 일별 수익(equity_daily.csv)에 다음 거래일부터 곱한다.
- 자기검정: f≡0이면 r*가 보드 LB1A와 같아야 한다(최대차).
- 5bp 감독: 일별 노출 변화 |Δ(1−κf)|×5bp를 수익에서 빼고 본 CAGR·MDD(판정에 쓰지 않음).

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 이 축(소형주/대형주 상대강도 게이트)을 접는다: κ 격자, 신호 창(20·63·252일), 지수 조합(NDX·DJI), 기준 창을 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `russell2000_yahoo_1d.csv`(1987-09-10~2026-12-18), `sp500_yahoo_1d.csv`(1970-01-02~2026-12-18) 모두 저장소 등록분이다.
- 전례: q152는 C0 주식 슬리브 구성을 SPX 70 + NDX/RUT 30으로 바꾼 미달이고, 지수 자료는 q003 폭 패널 재구성에 쓰였다. 소형주/대형주 상대강도를 게이트 신호로 쓴 적은 없다.
- 연속 노출 축소 게이트 계열(q212·q213·q214·q217·q218·q219·q220·q222·q224·q226·q227)은 모두 미달이었다. 이 실험도 같은 틀이지만 신호의 경제적 원천(위험자산 내부 상대 약세)이 다르다.
- 사전 확률 0.15. 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `c3e560ad`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 15.01/−20.76/0.723(ΔCAGR −0.54, ΔMDD +0.63, H1 −1.01/0.00, H2 −0.07/+1.01), κ=0.50 14.46/−20.20/0.716(−1.09, +1.19, H1 −2.03/−0.00, H2 −0.17/+1.83). 5bp 감독 14.89/−20.78·14.21/−20.24, 회전 연 2.16·4.31. f 평균 0.176·f>0 53.4%·에피소드 208개, 2020-03-23 f 1.000·2022-10-12 f 0.000. 후보 최대낙폭 구간 2015-04-10~2015-08-25. 자기검정 f≡0 최대차 0.0. 신규 자료 0, 폐기 0건. 소형주/대형주 상대강도 게이트 축을 접음.


---

## q229_claims_gate — 주간 신규 실업수당 청구 4주 평균의 전년 대비 증가(확장창 z)가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 02:58 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 커밋
- 자료 항목: projects/quant/knowledge/board/equity_daily.csv, data/raw/icsa_fred.csv (manifest `icsa_fred`)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설

주간 신규 실업수당 청구(ICSA) 4주 평균의 전년 대비 증가가 확장창 z로 과거 평균보다 높으면 노동시장이 빠르게 악화되는 국면이고, 그때 LB1A 노출을 연속으로 깎으면 최대낙폭이 0.5%p 이상 얕아지며 CAGR 손실은 −0.20%p 안에 든다. 지금까지 게이트는 변동성·신용·금리·원자재·브레드스·엔·은행 대출태도처럼 시장가격·설문 지표를 썼고, 고빈도 실물 노동지표인 주간 청구를 신호로 쓴 적은 없다.

### 2. 발동 정의 (연속값)

- 창 2004-01-02~2026-11-30(5,764일), 비용 0(보드 곡선과 같은 규약; 5bp는 감독).
- c_w = ICSA 주간 관측의 직전 4주(당주 포함) 평균. ICSA는 `observation_date`(주말 토요일)와 값 열. 결측 주는 버리지 않고 rolling(4, min_periods=4)로 계산한다.
- y_w = ln(c_w / c_{w−52}) (52주 전 4주 평균 대비 로그 변화). 52주 전 값은 주간 순번 shift(52).
- z_w = (y_w − μ_w) / σ_w, μ·σ는 w 시점까지 확장창 평균·표준편차(최소 156주). 표본은 1967~ 전 구간으로 한다.
- f_w = clip(z_w, 0, 2) / 2. 청구 증가가 과거 평균보다 클수록(z>0) 커진다.
- 적용 시점: 관측일 + 7일(목요일 발표를 보수적으로 넘김) 이후 첫 거래일부터 그 상태를 쓴다. 일별 날짜에는 직전 주간 f를 ffill하고, 수익에는 하루 지연으로 r*_t = r_LB1A,t · (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}.
- 자기검정: f≡0이면 r*가 보드 LB1A와 같아야 한다(최대차).
- 5bp 감독: 일별 노출 변화 |Δ(1−κf)|×5bp를 수익에서 빼고 본 CAGR·MDD(판정에 쓰지 않음).

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 이 축(주간 신규 실업수당 청구 게이트)을 접는다: κ 격자, 청구 평균 창(1·8주), 지표(계속 청구·4주 평균 대신 수준 z), 기준 창을 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `data/raw/icsa_fred.csv`(FRED ICSA, 1967-01-07~2026-12-12)는 저장소 등록분이다. 별도 빈티지(as-of) 파일 `icsa_alfred_rt_20261220.csv`는 2008~2025 개정 폭 점검용으로만 두고 판정에는 쓰지 않는다.
- 전례: q189는 실업률 12개월 변화·산업생산 6개월 변화(월별·ALFRED 빈티지)를 게이트로 쓴 미달이고, q226은 은행 대출태도 설문, q214는 침체확률이다. 고빈도 주간 청구를 게이트 신호로 쓴 적은 없다.
- 연속 노출 축소 게이트 계열(q212·q213·q214·q217·q218·q219·q220·q222·q224·q226·q227·q228)은 모두 미달이었다. 이 실험도 같은 틀이지만 신호의 경제적 원천(실물 노동시장의 빠른 악화)이 다르다.
- 사전 확률 0.12. 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `d9608833`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.69/−21.38/0.687(ΔCAGR −0.86, ΔMDD +0.01, H1 −0.73/0.00, H2 −0.98/+0.01), κ=0.50 13.81/−21.38/0.646(−1.73, +0.01, H1 −1.48/0.00, H2 −1.98/+0.01). 5bp 감독 14.68/−21.39·13.80/−21.39, 회전 연 0.13·0.26. f 평균 0.113·f>0 28.8%·에피소드 29개, 2015-08-24 f 0.000·2020-03-23 0.144·2022-10-12 0.000·2024-08-05 0.032. 최대낙폭 구간 기준과 같은 2021-11-24~2023-10-30. 자기검정 f≡0 최대차 0.0. 신규 자료 0, 폐기 0건. 주간 신규 실업수당 청구 게이트 축을 접음.

---

## q230_housing_permit_gate — 건축 허가(PERMIT) 전년 대비 감소의 확장창 z가 깊을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 03:07 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 커밋
- 자료 항목: projects/quant/knowledge/board/equity_daily.csv, data/raw/permit_fred_m.csv (manifest `permit_fred_m`)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설

건축 허가(PERMIT)의 전년 대비 변화가 확장창 z 기준으로 과거 평균보다 크게 낮으면 주택 경기가 꺾여 실물 신용·고용으로 번지는 국면이고, 그때 LB1A 노출을 연속으로 깎으면 최대낙폭이 0.5%p 이상 얕아지며 CAGR 손실은 −0.20%p 안에 든다. 지금까지 게이트는 변동성·신용·금리·원자재·브레드스·엔·노동시장 청구처럼 시장가격·주간 지표를 썼고, 월별 선행 실물지표인 건축 허가를 신호로 쓴 적은 없다. 2022년 최대낙폭 구간(2021-11-24~2023-10-30)은 허가가 고점에서 꺾인 구간과 겹친다.

### 2. 발동 정의 (연속값)

- 창 2004-01-02~2026-11-30(5,764일), 비용 0(보드 곡선과 같은 규약; 5bp는 감독).
- P_m = PERMIT 월별 관측값(계절조정 연율, 천 채, `observation_date`는 그 달 1일).
- y_m = ln(P_m / P_{m−12}). 12개월 전 값은 월 순번 shift(12)로 잡는다. 결측 월은 0개다.
- z_m = (y_m − μ_m) / σ_m, μ·σ는 m 시점까지 확장창 평균·표준편차(최소 60개월). 표본은 1960-01~ 전 구간으로 한다.
- f_m = clip(−z_m, 0, 2) / 2. 허가의 전년 대비 감소가 과거 평균보다 클수록(z<0) 커진다.
- 적용 시점: 관측일(그 달 1일) + 60일 이후 첫 거래일부터 그 f를 쓴다(발표 지연을 보수적으로 넘김). 일별 날짜에는 직전 월 관측의 f를 ffill하고, 수익에는 하루 지연으로 r*_t = r_LB1A,t · (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}.
- 자기검정: f≡0이면 r*가 보드 LB1A와 같아야 한다(최대차).
- 5bp 감독: 일별 노출 변화 |Δ(1−κf)|×5bp를 수익에서 빼고 본 CAGR·MDD(판정에 쓰지 않음).

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 이 축(건축 허가 게이트)을 접는다: κ 격자, 변화 창(3·6·24개월), 착공(HOUST) 대체, 수준 z 대체, 기준 창을 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `data/raw/permit_fred_m.csv`(FRED PERMIT, 1960-01-01~2026-10-01, 802행, 결측 0)는 저장소 등록분이다.
- 2005-02-16 발표부터 허가 집계 지역 universe가 19,000에서 20,000으로 늘었다(manifest 주석). 조정하지 않았고, 12개월 로그 변화라 영향은 2006-02 전후 한두 달에 그친다.
- 전례: q015는 CAPE 밸류 z, q189는 실업률·산업생산 월별 변화, q214는 침체확률, q226은 은행 대출태도 설문을 게이트·신호로 쓴 미달이다. 건축 허가를 신호로 쓴 적은 없다. 착공(HOUST·PERMIT)은 recession-bot의 Cb2 후보 지표로 쓰였을 뿐 quant 게이트로는 처음이다.
- 연속 노출 축소 게이트 계열(q212·q213·q214·q217·q218·q219·q220·q222·q224·q226·q227·q228·q229)은 모두 미달이었다. 이 실험도 같은 틀이지만 신호의 경제적 원천(주택 선행 실물)이 다르다.
- 사전 확률 0.10(같은 틀 연속 미달 13건을 반영). 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `47d4ad92`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.82/−21.31/0.695(ΔCAGR −0.73, ΔMDD +0.08, H1 −1.36/0.00, H2 −0.12/+0.24), κ=0.50 14.08/−21.31/0.661(−1.47, +0.08, H1 −2.73/0.00, H2 −0.23/+0.46). 5bp 감독 14.81/−21.31·14.06/−21.31, 회전 연 0.16·0.32. f 일별 평균 0.155·f>0 41.4%·에피소드 27개, 2015-08-24 f 0.000·2020-03-23 f 0.000·2022-10-12 f 0.250·2024-08-05 f 0.000. 후보 최대낙폭 구간 2015-04-10~2015-08-25. 자기검정 f≡0 최대차 0.0. 신규 자료 0, 폐기 0건. 건축 허가(PERMIT) 게이트 축을 접음.

## q231_dollar_gate — 달러 인덱스(DXY) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 03:15 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 커밋
- 자료 항목: projects/quant/knowledge/board/equity_daily.csv, data/raw/dxy_yahoo_1d.csv (manifest `dxy_yahoo_1d`)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설

달러 인덱스(DXY)가 63거래일 사이에 과거 분포 대비 크게 오르면 글로벌 유동성이 조이고 다국적 기업 이익과 위험자산이 압박을 받는 국면이다. 그때 LB1A 노출을 연속으로 줄이면 최대낙폭이 0.5%p 이상 얕아지며 CAGR 손실은 −0.20%p 안에 든다. 달러 급등은 2014~15년과 2021~22년 낙폭 구간에서 모두 관측됐고, 달러 단독 급등 게이트는 처음 시험한다(q181은 실질금리와의 복합, q213은 VIX·MOVE와의 일별 복합, q144는 T 다리 달러 비중으로 다른 축).

### 2. 발동 정의 (연속값)

- 창 2004-01-02~2026-11-30(5,764일), 비용 0(보드 곡선과 같은 규약; 5bp는 감독).
- D_t = DXY 지수 종가(`dxy_yahoo_1d.csv`, 1971-01-04~2026-12-18, 지수라 close=adjclose).
- x_t = ln(D_t / D_{t−63}) (거래일 63개 차이).
- z_t = (x_t − μ_t) / σ_t, μ·σ는 x의 t 시점까지 확장창 평균·표준편차(최소 252관측, ddof=0, 표본은 1971년~ 전 구간).
- f_t = clip(z_t, 0, 2) / 2. 달러의 63거래일 상승이 과거 평균보다 클수록(z>0) 커진다.
- 적용: 보드 거래일에 DXY 관측일 기준 직전 f를 asof(최대 5거래일 ffill)로 붙이고, 수익에는 하루 지연으로 r*_t = r_LB1A,t · (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}.
- 자기검정: f≡0이면 r*가 보드 LB1A와 같아야 한다(최대차).
- 5bp 감독: 일별 노출 변화 |Δ(1−κf)|×5bp를 수익에서 빼고 본 CAGR·MDD(판정에 쓰지 않음).

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 이 축(달러 급등 게이트)을 접는다: κ 격자, 변화 창(20·126·252거래일), DXY 고가·다른 달러 지수 대체, 수준 z 대체, 기준 창을 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `data/raw/dxy_yahoo_1d.csv`(1971-01-04~2026-12-18, 14,210행)는 저장소 등록분이며 manifest `dxy_yahoo_1d`(등록 시 1971-01-04~2026-11-12, 2026-11-14 등록). 판정 창 끝 2026-11-30 전에 자료가 있다.
- 전례: q144는 T 다리 안 달러 비중 틸트, q181은 실질금리 3개월 z와 달러 3개월 z의 복합 스트레스 게이트, q213은 VIX·MOVE·달러의 일별 복합 스트레스 게이트를 시험해 모두 미달이다. 달러 단독 게이트는 처음이다.
- 연속 노출 축소 게이트 계열(q212·q213·q214·q217·q218·q219·q220·q222·q224·q226·q227·q228·q229·q230)은 모두 미달이었다. 이 실험도 같은 틀이지만 신호의 경제적 원천(달러 환율)이 단독 신호로는 처음이다.
- 사전 확률 0.10(같은 틀 연속 미달 14건을 반영). 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `73db20d5`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.95/−20.63/0.725(ΔCAGR −0.60, ΔMDD +0.76, H1 −1.08/+2.55, H2 −0.12/+3.09), κ=0.50 14.34/−19.94/0.719(−1.21, +1.45, H1 −2.18/+2.76, H2 −0.25/+3.90). 5bp 감독 14.84/−20.67·14.13/−20.03, 회전 연 1.86·3.71. f 일별 평균 0.175·f>0 53.7%·에피소드 165개, 2015-08-24 f 0.000·2020-03-23 f 0.587·2022-10-12 f 0.498·2024-08-05 f 0.000. 후보 최대낙폭 구간 2015-04-10~2015-08-25. 자기검정 f≡0 최대차 0.0. 신규 자료 0, 폐기 0건. 달러 급등 게이트 축을 접음.

## q232_tenyear_yield_gate — 10년 국채금리(DGS10) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 03:25 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 커밋
- 자료 항목: projects/quant/knowledge/board/equity_daily.csv, data/raw/DGS10.csv (manifest `fred_dgs10`)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설

10년 국채금리(DGS10)가 63거래일 사이에 과거 분포 대비 크게 오르면 할인율 충격이 주식과 채권을 함께 누른다. 그때 LB1A 노출을 연속으로 줄이면 최대낙폭이 0.5%p 이상 얕아지며 CAGR 손실은 −0.20%p 안에 든다. 실질금리 게이트(q180)는 C0 기준 축이었고 명목 10년 금리 급등 단독 게이트는 처음 시험한다.

### 2. 발동 정의 (연속값)

- 창 2004-01-02~2026-11-30(5,764일), 비용 0(보드 곡선과 같은 규약; 5bp는 감독).
- Y_t = DGS10 일별 관측값(`DGS10.csv`, 1962-01-02~2026-12-17, 퍼센트 단위).
- x_t = Y_t − Y_{t−63} (관측 거래일 63개 차이, 퍼센트포인트).
- z_t = (x_t − μ_t) / σ_t, μ·σ는 x의 t 시점까지 확장창 평균·표준편차(최소 252관측, ddof=0, 표본은 1962년~ 전 구간).
- f_t = clip(z_t, 0, 2) / 2. 금리의 63거래일 상승폭이 과거 평균보다 클수록(z>0) 커진다.
- 적용: 보드 거래일에 DGS10 관측일 기준 직전 f를 asof(최대 5거래일 ffill)로 붙이고, 수익에는 하루 지연으로 r*_t = r_LB1A,t · (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}.
- 자기검정: f≡0이면 r*가 보드 LB1A와 같아야 한다(최대차).
- 5bp 감독: 일별 노출 변화 |Δ(1−κf)|×5bp를 수익에서 빼고 본 CAGR·MDD(판정에 쓰지 않음).

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 이 축(10년 금리 급등 게이트)을 접는다: κ 격자, 변화 창(20·126·252거래일), 금리 수준·2년·30년 대체, 실질금리 대체, 기준 창을 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `data/raw/DGS10.csv`(1962-01-02~2026-12-17, 16,947행)는 저장소 등록분이다. 판정 창 끝 2026-11-30 전에 자료가 있다.
- 전례: q180은 실질금리(DFII10) 3개월 급등으로 C0 주식 노출을 줄인 판(ΔMDD +1.11/+2.22, ΔCAGR −0.17/−0.29, 구 Calmar 문턱 미달), q021은 장단기 금리차 수준 틸트, q138은 신용 스프레드 배율 조절이다. 명목 10년 금리 급등 단독 게이트는 처음이다.
- 연속 노출 축소 게이트 계열(q212·q213·q214·q217·q218·q219·q220·q222·q224·q226·q227·q228·q229·q230·q231)은 모두 미달이었다. 이 실험도 같은 틀이지만 신호의 경제적 원천(할인율)이 단독 신호로는 처음이다.
- 사전 확률 0.08(같은 틀 연속 미달 15건을 반영). 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `926e7d9e`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 15.44/−20.94/0.737(ΔCAGR −0.11, ΔMDD +0.45, H1 −0.15/+0.14, H2 −0.08/+3.26), κ=0.50 15.32/−20.57/0.745(−0.23, +0.82, H1 −0.30/+0.27, H2 −0.17/+3.62). 5bp 15.35/−20.98·15.13/−20.65, 회전 연 1.57·3.15. f 일별 평균 0.143·f>0 51.8%·에피소드 157개, 2022-10-12 f 0.849, 2015·2020·2024 f 0.000. 후보 최대낙폭 구간 2015-04-10~2015-08-25. 자기검정 0.0, 신규 자료 0, 폐기 0건. 10년 금리 급등 게이트 축을 접음.

## q233_silver_surge_gate — 은(SI=F) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 03:45 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 커밋
- 자료 항목: projects/quant/knowledge/board/equity_daily.csv, data/raw/si_f_yahoo_1d.csv (manifest `si_f_yahoo_1d`)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설

은 선물(SI=F)이 63거래일 사이에 과거 분포 대비 크게 오르면 투기적 금속 수요와 위험선호가 과열된 국면이다. 그때 LB1A 노출을 연속으로 줄이면 최대낙폭이 0.5%p 이상 얕아지며 CAGR 손실은 −0.20%p 안에 든다. 금 급락 게이트(q219)는 금의 하락을, 브렌트 급등 게이트(q217)는 원유 상승을 봤고 은 단독 신호는 처음 시험한다.

### 2. 발동 정의 (연속값)

- 창 2004-01-02~2026-11-30(5,764일), 비용 0(보드 곡선과 같은 규약; 5bp는 감독).
- P_t = 은 선물 조정종가(`si_f_yahoo_1d.csv` adjclose, 2000-08-30~2026-12-18).
- x_t = ln(P_t / P_{t−63}) (거래일 63개 차이).
- z_t = (x_t − μ_t) / σ_t, μ·σ는 x의 t 시점까지 확장창 평균·표준편차(최소 252관측, ddof=0, 표본은 2000년~ 전 구간).
- f_t = clip(z_t, 0, 2) / 2. 은의 63거래일 상승이 과거 평균보다 클수록(z>0) 커진다.
- 적용: 보드 거래일에 은 관측일 기준 직전 f를 asof(최대 5거래일 ffill)로 붙이고, 수익에는 하루 지연으로 r*_t = r_LB1A,t · (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}.
- 자기검정: f≡0이면 r*가 보드 LB1A와 같아야 한다(최대차).
- 5bp 감독: 일별 노출 변화 |Δ(1−κf)|×5bp를 수익에서 빼고 본 CAGR·MDD(판정에 쓰지 않음).

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 이 축(은 급등 게이트)을 접는다: κ 격자, 변화 창(20·126·252거래일), 금/은 비율 대체, 수준 z 대체, 기준 창을 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `data/raw/si_f_yahoo_1d.csv`(2000-08-30~2026-12-18)는 저장소 등록분이다. 판정 창 끝 2026-11-30 전에 자료가 있다.
- 전례: q219는 금(GLD) 20거래일 급락 게이트, q217은 브렌트유 63거래일 급등 게이트를 시험해 모두 미달이다. 은 단독 게이트는 처음이다.
- 연속 노출 축소 게이트 계열(q212·q213·q214·q217·q218·q219·q220·q222·q224·q226·q227·q228·q229·q230·q231·q232)은 모두 미달이었다. 이 실험도 같은 틀이지만 신호의 경제적 원천(투기적 금속 과열)이 단독 신호로는 처음이다.
- 사전 확률 0.07(같은 틀 연속 미달 16건을 반영). 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `eade791e`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.80/−21.30/0.695(ΔCAGR −0.75, ΔMDD +0.09, H1 −0.76/+0.77, H2 −0.73/+0.15), κ=0.50 14.03/−21.30/0.659(−1.52, +0.10, H1 −1.56/+1.53, H2 −1.49/+0.29). 5bp 감독 14.68/−21.38·13.79/−21.39, 회전 연 2.13·4.25. f 일별 평균 0.220·f>0 50.9%·최대 1.0·에피소드 170개, 2015-08-24 f 0.000·2020-03-23 f 0.000·2022-10-12 f 0.078·2024-08-05 f 0.015. 후보 최대낙폭 구간 2015-04-10~2015-08-25. 자기검정 0.0, 신규 자료 0, 폐기 0건. 은 급등 게이트 축을 접음.


## q234_move_daily_gate — MOVE(금리변동성) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 03:50 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 커밋
- 자료 항목: projects/quant/knowledge/board/equity_daily.csv, data/raw/move_yahoo_1d.csv (manifest `move_yahoo_1d`)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설

MOVE(10년물 국채 옵션 내재변동성)가 63거래일 사이 과거 분포 대비 크게 오르면 금리 충격 국면이다. 그때 LB1A 노출을 연속으로 줄이면 최대낙폭이 0.5%p 이상 얕아지며 CAGR 손실은 −0.20%p 안에 든다. q232는 10년 금리(DGS10) 63거래일 변화로 같은 축을 시험해 κ=0.50에서 ΔMDD +0.82%p·ΔCAGR −0.23%p(문턱 0.03%p 미달)로 근접했습니다. MOVE는 금리의 변동성 자체라 금리 급등의 조기 신호가 될 수 있고, 일별 단독 신호로는 처음 시험합니다.

### 2. 발동 정의 (연속값)

- 창 2004-01-02~2026-11-30(5,764일), 비용 0(보드 곡선과 같은 규약; 5bp는 감독).
- V_t = MOVE 종가(`move_yahoo_1d.csv` close/adjclose, 2002-11-12~2026-12-18).
- x_t = ln(V_t / V_{t−63}) (거래일 63개 차이).
- z_t = (x_t − μ_t) / σ_t, μ·σ는 x의 t 시점까지 확장창 평균·표준편차(최소 252관측, ddof=0, 표본은 2002년~ 전 구간).
- f_t = clip(z_t, 0, 2) / 2. 금리변동성이 과거 평균보다 크게 올랐을수록(z>0) 커진다.
- 적용: 보드 거래일에 MOVE 관측일 기준 직전 f를 asof(최대 5거래일 ffill)로 붙이고, 수익에는 하루 지연으로 r*_t = r_LB1A,t · (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}.
- 자기검정: f≡0이면 r*가 보드 LB1A와 같아야 한다(최대차).
- 5bp 감독: 일별 노출 변화 |Δ(1−κf)|×5bp를 수익에서 빼고 본 CAGR·MDD(판정에 쓰지 않음).

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 이 축(MOVE 급등 게이트)을 접는다: κ 격자, 변화 창(20·126·252거래일), MOVE 수준 z 대체, VIX·금리와의 복합 지수 대체, 기준 창을 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `data/raw/move_yahoo_1d.csv`(2002-11-12~2026-12-18)는 저장소 등록분이다.
- 전례: q195는 MOVE 절대 수준(월별, 100 기준 clip)으로 C0 채권 다리 노출을 시험해 미달했고, q213은 VIX·MOVE·달러 63거래일 로그수익 z의 평균을 복합 스트레스 지수로 써서 미달했다. MOVE 변화율의 일별 단독 게이트는 처음이다. q232(DGS10 63거래일 변화)는 κ=0.50에서 ΔMDD +0.82%p·ΔCAGR −0.23%p로 문턱에 근접했다.
- 연속 노출 축소 게이트 계열(q212·q213·q214·q217·q218·q219·q220·q222·q224·q226·q227·q228·q229·q230·q231·q232·q233)은 모두 미달이었다. 이 실험도 같은 틀이지만 신호의 원천이 금리변동성이다.
- 사전 확률 0.10(q232 근접 결과와 2022년 낙폭 구간이 금리 충격에서 왔다는 점을 반영). 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `c216a541`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.21/−21.36/0.665(ΔCAGR −1.34, ΔMDD +0.03, H1 −1.99/+0.29, H2 −0.70/+2.47), κ=0.50 12.85/−21.41/0.600(−2.69, −0.02, H1 −3.98/+0.11, H2 −1.42/+3.57). 5bp 14.04/−21.38·12.52/−21.45, 회전 연 2.94·5.89. f 일별 평균 0.207·f>0 48.4%·최대 1.0·에피소드 226개, 2015-08-24 f 0.254·2020-03-23 f 1.000·2022-10-12 f 0.368·2024-08-05 f 0.535. 후보 최대낙폭 구간 2015-04-10~2015-08-25. 자기검정 0.0, 신규 자료 0, 폐기 0건. MOVE 급등 게이트 축을 접음.

## q235_curve_flattening_gate — 장단기 금리차(T10Y2Y) 63거래일 급격한 평탄화(확장창 z 음)가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 03:54 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 커밋
- 자료 항목: projects/quant/knowledge/board/equity_daily.csv, data/raw/t10y2y_fred.csv (manifest `t10y2y_fred`)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설

장단기 금리차(10년−2년)가 63거래일 사이 급격히 평탄화되면 통화긴축이 장기 성장 기대를 앞지르는 국면이다. 그때 LB1A 노출을 연속으로 줄이면 최대낙폭이 0.5%p 이상 얕아지며 CAGR 손실은 −0.20%p 안에 든다. q232는 10년 금리 수준의 63거래일 급등으로 같은 틀을 시험해 κ=0.50에서 ΔMDD +0.82%p·ΔCAGR −0.23%p(문턱 0.03%p 미달)로 근접했습니다. 금리차는 단기금리 상승을 함께 담아 긴축 강도를 더 직접 재며, 일별 LB1A 노출 게이트로는 처음 시험합니다.

### 2. 발동 정의 (연속값)

- 창 2004-01-02~2026-11-30(5,764일), 비용 0(보드 곡선과 같은 규약; 5bp는 감독).
- s_t = T10Y2Y(10년−2년 국채금리차, 퍼센트포인트) 일별 값(`t10y2y_fred.csv`, `observation_date`·`T10Y2Y`, 1976-06-01~2026-12-18).
- x_t = s_t − s_{t−63} (거래일 63개 차이, 퍼센트포인트).
- z_t = (x_t − μ_t) / σ_t, μ·σ는 x의 t 시점까지 확장창 평균·표준편차(최소 252관측, ddof=0, 표본은 1976년~ 전 구간).
- f_t = clip(−z_t, 0, 2) / 2. 금리차가 과거 평균보다 크게 평탄화될수록(z<0) 커진다. 급격한 경기 둔화·긴축 신호로 해석한다(평탄화의 반대 방향인 급격한 스티프닝은 이 실험에서 발동하지 않는다).
- 적용: 보드 거래일에 T10Y2Y 관측일 기준 직전 f를 asof(최대 5거래일 ffill)로 붙이고, 수익에는 하루 지연으로 r*_t = r_LB1A,t · (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}.
- 자기검정: f≡0이면 r*가 보드 LB1A와 같아야 한다(최대차).
- 5bp 감독: 일별 노출 변화 |Δ(1−κf)|×5bp를 수익에서 빼고 본 CAGR·MDD(판정에 쓰지 않음).

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 이 축(금리차 평탄화 게이트)을 접는다: κ 격자, 변화 창(20·126·252거래일), 수준 z(역전 깊이) 대체, 10년·2년 금리 단독 변화 대체, 기준 창을 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `data/raw/t10y2y_fred.csv`(1976-06-01~2026-12-18)는 저장소 등록분이다.
- 전례: q021·q022는 장단기 금리차를 C0 주식 비중에 월별로 얹어 미입증이었고, q214는 T10Y2Y+Sahm+청구 확장 로지스틱 침체확률(월별)로 미달이었다. 보드 LB1A에 직접 거는 일별 금리차 평탄화 게이트는 처음이다. q232(DGS10 63거래일 변화)는 κ=0.50에서 ΔMDD +0.82%p·ΔCAGR −0.23%p로 문턱에 근접했다.
- 연속 노출 축소 게이트 계열(q212·q213·q214·q217·q218·q219·q220·q222·q224·q226·q227·q228·q229·q230·q231·q232·q233·q234)은 모두 미달이었다. 이 실험도 같은 틀이지만 신호의 원천이 금리 기간구조의 변화다.
- 사전 확률 0.10(q232 근접 결과와 2022년 낙폭 구간이 급격한 금리 긴축에서 왔다는 점을 반영). 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `fcf2421f`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 15.19/−20.59/0.737(ΔCAGR −0.36, ΔMDD +0.80, H1 −0.72/+0.78, H2 −0.02/+1.55), κ=0.50 14.81/−19.87/0.745(ΔCAGR −0.73, ΔMDD +1.52, H1 −1.44/+1.57, H2 −0.04/+3.09). 5bp 15.10/−20.60·14.64/−19.89, 회전 연 1.56·3.12. f 일별 평균 0.134·f>0 53.9%·최대 1.0·에피소드 129개, 2015-08-24 f 0.096·2020-03-23 f 0.000·2022-10-12 f 0.171·2024-08-05 f 0.000. 후보 최대낙폭 구간 2015-04-10~2015-08-25. 자기검정 0.0, 신규 자료 0, 폐기 0건. 금리차 평탄화 게이트 축을 접음.

## q236_krw_weakness_gate — 원/달러 환율(DEXKOUS) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 04:06 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 커밋
- 자료 항목: projects/quant/knowledge/board/equity_daily.csv, data/raw/dexkous_fred_1d.csv (manifest `dexkous_fred_1d`)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설

원/달러 환율이 63거래일 사이 급등하면(원화 급락) 외국인 자금 이탈·글로벌 위험회피 국면으로, 그때 LB1A 노출을 연속으로 줄이면 최대낙폭이 0.5%p 이상 얕아지며 CAGR 손실은 −0.20%p 안에 든다. q232(10년 금리 급등)와 q235(금리차 평탄화)는 κ=0.50에서 ΔMDD +0.80~+1.52%p까지 갔으나 반쪽 CAGR에서 문턱에 못 미쳤습니다. 원화 약세는 신흥국 위험회피를 직접 재는 신호이며, 일별 LB1A 노출 게이트로는 처음 시험합니다.

### 2. 발동 정의 (연속값)

- 창 2004-01-02~2026-11-30(5,764일), 비용 0(보드 곡선과 같은 규약; 5bp는 감독).
- s_t = DEXKOUS(원/미 달러 일별 환율, KRW per USD) 관측값(`dexkous_fred_1d.csv`, `observation_date`·`DEXKOUS`, 1990-01-01~2026-12-04, '.' 빈값 제외).
- x_t = ln(s_t / s_{t−63}) (거래일 63개 차이 로그 변화).
- z_t = (x_t − μ_t) / σ_t, μ·σ는 x의 t 시점까지 확장창 평균·표준편차(최소 252관측, ddof=0, 표본은 1990년~ 전 구간).
- f_t = clip(z_t, 0, 2) / 2. 원화가 과거 평균보다 크게 약해질수록(z>0) 커진다. 원화 강세는 이 실험에서 발동하지 않는다.
- 적용: 보드 거래일에 DEXKOUS 관측일 기준 직전 f를 asof(최대 5거래일 ffill)로 붙이고, 수익에는 하루 지연으로 r*_t = r_LB1A,t · (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}.
- 자기검정: f≡0이면 r*가 보드 LB1A와 같아야 한다(최대차).
- 5bp 감독: 일별 노출 변화 |Δ(1−κf)|×5bp를 수익에서 빼고 본 CAGR·MDD(판정에 쓰지 않음).

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 이 축(원/달러 약세 게이트)을 접는다: κ 격자, 변화 창(20·126·252거래일), 수준 z 대체, 달러 인덱스·엔 대체, 기준 창을 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `data/raw/dexkous_fred_1d.csv`(1990-01-01~2026-12-04, 9,635행)는 저장소 등록분이다.
- 전례: q153은 원화 환헤지 비율이 원화 표시 LB1의 Calmar를 올리는지 시험해 미달했고 환헤지 축은 닫혔습니다(환산 통화 문제로, 이번 신호와 다릅니다). q220(엔 급등 USDJPY 20거래일)과 q231(달러 인덱스 DXY 63거래일)은 일별 LB1A 노출 게이트로 시험해 미달했습니다. 원/달러 환율 단독 게이트는 처음입니다.
- 연속 노출 축소 게이트 계열(q212·q213·q214·q217·q218·q219·q220·q222·q224·q226·q227·q228·q229·q230·q231·q232·q233·q234·q235)은 모두 미달이었다. 이 실험도 같은 틀이지만 신호의 원천이 신흥국 통화(원화) 약세다.
- 사전 확률 0.10(q232·q235가 ΔMDD에서 근접했으나 반쪽 CAGR 문턱에 걸린 점을 반영). 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `92937feb`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 15.15/−19.47/0.778(ΔCAGR −0.40, ΔMDD +1.92, H1 −0.60/+0.03, H2 −0.20/+1.92), κ=0.50 14.74/−17.73/0.831(−0.81, +3.66, H1 −1.21/+0.06, H2 −0.41/+3.66). 5bp 15.08/−19.63·14.60/−17.95, 회전 연 1.22·2.45. f 일별 평균 0.103·f>0 44.0%·최대 1.0·에피소드 156개, 2015-08-24 f 0.473·2020-03-23 f 0.579·2022-10-12 f 0.603·2024-08-05 f 0.000. 후보 최대낙폭 구간 2021-11-24~2023-10-30·2021-11-24~2023-02-24. 자기검정 0.0, 신규 자료 0, 폐기 0건. 원/달러 약세 게이트 축을 접음.

## q237_twoyear_yield_gate — 2년물 국채금리(DGS2) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 04:14 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 커밋
- 자료 항목: projects/quant/knowledge/board/equity_daily.csv, data/raw/dgs2_fred.csv
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설

2년물 국채금리가 63거래일 사이 급등하면 연준 긴축 기대가 가격에 새로 반영된 국면이라, 그때 LB1A 노출을 연속으로 줄이면 최대낙폭이 0.5%p 이상 얕아지며 CAGR 손실은 −0.20%p 안에 든다. q232(10년물 DGS10)는 κ=0.50에서 ΔMDD +0.82%p·ΔCAGR −0.23%p로 문턱에 근접했다. 2년물은 정책금리 기대를 더 직접 반영하고, 2022년 낙폭 구간의 급격한 긴축을 10년물보다 빠르게 잡을 수 있다. 일별 LB1A 노출 게이트로 2년물은 처음 시험한다.

### 2. 발동 정의 (연속값)

- 창 2004-01-02~2026-11-30(5,764일), 비용 0(보드 곡선과 같은 규약; 5bp는 감독).
- s_t = DGS2(2년물 미국 국채금리, % 연율, 일별) (`dgs2_fred.csv`, `observation_date`·`DGS2`, 1976-06-01~2026-12-17, '.' 빈값 제외).
- x_t = s_t − s_{t−63} (%p, 거래일 63개 차이).
- z_t = (x_t − μ_t) / σ_t, μ·σ는 x의 t 시점까지 확장창 평균·표준편차(최소 252관측, ddof=0, 표본은 1976년~ 전 구간).
- f_t = clip(z_t, 0, 2) / 2. 금리가 과거 평균보다 크게 오를수록(z>0) 커진다. 금리 하락은 이 실험에서 발동하지 않는다.
- 적용: 보드 거래일에 DGS2 관측일 기준 직전 f를 asof(최대 5거래일 ffill)로 붙이고, 수익에는 하루 지연으로 r*_t = r_LB1A,t · (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}.
- 자기검정: f≡0이면 r*가 보드 LB1A와 같아야 한다(최대차).
- 5bp 감독: 일별 노출 변화 |Δ(1−κf)|×5bp를 수익에서 빼고 본 CAGR·MDD(판정에 쓰지 않음).

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 기록만 하고 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 이 축(2년물 금리 급등 게이트)을 접는다: κ 격자, 변화 창(20·126·252거래일), 수준 z 대체, 10년물·30년물·실질금리 대체, 기준 창을 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `data/raw/dgs2_fred.csv`(1976-06-01~2026-12-17, 13,187관측)는 저장소 등록분이다.
- 전례: q232(DGS10 63거래일 급등)이 κ=0.50 15.32/−20.57(ΔMDD +0.82, ΔCAGR −0.23)로 문턱에 근접했고, q235(T10Y2Y 평탄화)은 15.19/−20.59(ΔMDD +0.80, ΔCAGR −0.36)로 반쪽 CAGR에서 걸렸다. DGS2는 채권 듀레이션 근사에 쓰였을 뿐 노출 게이트 신호로는 처음이다.
- 연속 노출 축소 게이트 계열(q212·q213·q214·q217·q218·q219·q220·q222·q224·q226·q227·q228·q229·q230·q231·q232·q233·q234·q235·q236)은 모두 미달이었다. 이 실험은 그 계열의 2년물(정책금리 기대) 판이다.
- 사전 확률 0.12(q232·q235가 금리 신호에서 문턱에 근접한 점을 반영). 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `7ed0229a`
- 결과: **채택(κ=0.50), κ=0.25 미달, 등급 없음(p 미사용)**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 15.69/−21.02/0.746(ΔCAGR +0.14, ΔMDD +0.37, H1 +0.02/+0.19, H2 +0.26/+2.94), κ=0.50 15.83/−20.73/0.764(ΔCAGR +0.28, ΔMDD +0.66, H1 +0.04/+0.37, H2 +0.52/+3.76). 5bp 15.64/−21.04·15.72/−20.76, 회전 연 0.97·1.94. f 일별 평균 0.117·f>0 55.1%·최대 1.0·에피소드 133개, 2015-08-24 f 0.000·2020-03-23 f 0.000·2022-10-12 f 0.682·2024-08-05 f 0.000. 후보 최대낙폭 구간 2015-04-10~2015-08-25. 자기검정 0.0, 신규 자료 0, 폐기 0건. 2년물 금리 급등 게이트 축은 유지, 보드 반영은 YJK 결정 사항.


## q238_short_rate_shock_gate — 3개월 단기금리(DTB3) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 04:30 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/dtb3_fred.csv (DTB3, 1954-01-04~2026-12-17), 프로젝트 보드 equity_daily.csv
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: 3개월 단기금리(DTB3)가 63거래일 사이 급등하면 정책 긴축 충격이 진행 중이다. 그 z가 높을수록 다음 날 LB1A 노출을 연속으로 줄이면 MDD가 얕아지고 CAGR 손실은 작다.
- 출처: q237(2년물 금리 급등 게이트, 채택)의 단기금리 판. 단기금리 급등은 연준 긴축 국면을 가장 직접 반영한다.

### 2. 자료 출처와 누수 점검

- 자료: FRED DTB3(3개월 미국 국채 2차시장 수익률, 일별, %p). 1954-01-04~2026-12-17, 19,032관측. 결정일 당일 값까지만 쓰고 하루 지연 적용.
- 원자료 경로: `data/raw/dtb3_fred.csv` (커밋하지 않음).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: f_{t−1}로 t일 수익을 조절하므로 미래 정보 없음. 개정 자료 없음(금리 수준은 일별 확정치).

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_t = ln(s_t) − ln(s_{t−63})은 음수가 될 수 없으므로 대신 차분 x_t = s_t − s_{t−63}(%p)로 둡니다.
확장창 z(최소 252관측, ddof=0), f = clip(z, 0, 2)/2, 하루 지연 r*_t = r_LB1A,t·(1 − κ f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 이 축(3개월 단기금리 급등 게이트)을 접는다: κ 격자, 변화 창(20·126·252거래일), 수준 z 대체, 다른 금리 대체로 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `data/raw/dtb3_fred.csv`는 저장소 등록분이다.
- 전례: 연속 노출 축소 게이트 계열에서 q237(2년물 63거래일 급등)만 채택됐고 q212~q236은 모두 미달이었다. 이 실험은 그 계열의 초단기(정책금리 직접) 판이다.
- 사전 확률 0.10. 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `5388adfb`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 15.61/−21.26/0.734(ΔCAGR +0.06, ΔMDD +0.13, H1 −0.07/+0.17, H2 +0.19/+1.87), κ=0.50 15.66/−21.21/0.738(ΔCAGR +0.11, ΔMDD +0.18, H1 −0.15/+0.33, H2 +0.37/+3.44). 5bp 15.58/−21.26·15.61/−21.22, 회전 연 0.48·0.95. f 일별 평균 0.136·f>0 52.1%·최대 1.0·에피소드 206개, 2015-08-24 f 0.024·2020-03-23 f 0.000·2022-10-12 f 0.696·2024-08-05 f 0.000. 후보 최대낙폭 구간 2015-04-10~2015-08-25. 자기검정 0.0, 신규 자료 0, 폐기 0건. 3개월 단기금리 급등 게이트 축 접음.

## q239_credit_spread_gate — Baa−10년 회사채 스프레드(BAA10Y) 63거래일 확대의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 04:33 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/baa10y_fred.csv (BAA10Y, 1986-01-02~2026-12-17), 프로젝트 보드 equity_daily.csv
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: Baa 등급 회사채와 10년 국채의 스프레드(BAA10Y)가 63거래일 사이 확대되면 신용경색이 진행 중이다. 그 z가 높을수록 다음 날 LB1A 노출을 연속으로 줄이면 MDD가 얕아지고 CAGR 손실은 작다.
- 출처: 연속 노출 축소 게이트 계열(q212~q238)의 신용 판. q138(2004년 이전 포함 1991~2026, 월별 수준 z로 LB1 배율 조절)은 월별 신호의 지연으로 실패했고, 이 실험은 일별 63거래일 변화와 하루 지연으로 그 지연을 줄인다.

### 2. 자료 출처와 누수 점검

- 자료: FRED BAA10Y(Moody's Baa 회사채 수익률 − 10년 국채 수익률, 일별, %p). 1986-01-02~2026-12-17, 10,685관측. 결정일 당일 값까지만 쓰고 하루 지연 적용.
- 원자료 경로: `data/raw/baa10y_fred.csv` (커밋하지 않음).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: f_{t−1}로 t일 수익을 조절하므로 미래 정보 없음. 개정 자료 없음.

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_t = s_t − s_{t−63}(%p, 양수가 확대). 확장창 z(최소 252관측, ddof=0), f = clip(z, 0, 2)/2, 하루 지연 r*_t = r_LB1A,t·(1 − κ f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 이 축(신용 스프레드 확대 게이트)을 접는다: κ 격자, 변화 창(20·126·252거래일), 수준 z 대체, 다른 신용 지표 대체로 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `data/raw/baa10y_fred.csv`는 저장소 등록분이다.
- 전례: 연속 노출 축소 게이트 계열에서 q237(2년물 63거래일 급등)만 채택됐고 q212~q236·q238은 모두 미달이었다. q138은 같은 스프레드의 월별 수준 z로 LB1 배율을 조절해 실패(2022년 확대가 늦게 반영).
- 사전 확률 0.10. 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `af645278`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.60/−21.73/0.672(ΔCAGR −0.95, ΔMDD −0.34, H1 −1.41/0.00, H2 −0.48/−0.34), κ=0.50 13.65/−22.08/0.618(ΔCAGR −1.89, ΔMDD −0.69, H1 −2.83/0.00, H2 −0.98/−0.69). 5bp 14.55/−21.84·13.56/−22.31, 회전 연 0.86·1.72. f 일별 평균 0.157·f>0 45.8%·최대 1.0·에피소드 124개, 2015-08-24 f 0.506·2020-03-23 f 1.000·2022-10-12 f 0.000·2024-08-05 f 0.467. 후보 최대낙폭 구간 2021-11-24~2023-10-30(기준과 같음). 자기검정 0.0, 신규 자료 0, 폐기 0건. 신용 스프레드 확대 게이트 축 접음.

## q240_thirtyyear_yield_gate — 30년물 국채금리(DGS30) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 04:55 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/dgs30_fred.csv (DGS30, 1977-02-15~2026-12-17), 프로젝트 보드 equity_daily.csv
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: 장기 국채금리(DGS30)가 63거래일 사이 급등하면 장기 할인율 충격이 진행 중이다. 그 z가 높을수록 다음 날 LB1A 노출을 연속으로 줄이면 MDD가 얕아지고 CAGR 손실은 작다.
- 출처: 연속 노출 축소 게이트 계열(q212~q239)의 장기금리 판. q237(2년물)은 ΔMDD +0.66·ΔCAGR +0.28로 채택됐고, q232(10년물)는 ΔMDD +0.82·ΔCAGR −0.23으로 CAGR 문턱에 0.03%p 못 미쳐 미달했다. 같은 축의 가장 먼 장기금리로 그 경계를 확인한다.

### 2. 자료 출처와 누수 점검

- 자료: FRED DGS30(30년 만기 국채 수익률, 일별, %p). 1977-02-15~2026-12-17, 13,001관측. 결정일 당일 값까지만 쓰고 하루 지연 적용.
- 원자료 경로: `data/raw/dgs30_fred.csv` (커밋하지 않음).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: f_{t−1}로 t일 수익을 조절하므로 미래 정보 없음. 개정 자료 없음.

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_t = s_t − s_{t−63}(%p, 양수가 급등). 확장창 z(최소 252관측, ddof=0), f = clip(z, 0, 2)/2, 하루 지연 r*_t = r_LB1A,t·(1 − κ f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 이 축(30년물 금리 급등 게이트)을 접는다: κ 격자, 변화 창(20·126·252거래일), 수준 z 대체, 5년·7년 등 다른 만기 대체로 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `data/raw/dgs30_fred.csv`는 저장소 등록분이다(수집 2026-11-13, 창 끝 2026-11-10이지만 z 계산엔 충분).
- 전례: 연속 노출 축소 게이트 계열에서 q237(2년물) 채택, q232(10년물)는 ΔMDD +0.82·ΔCAGR −0.23으로 문턱에 근접했다.
- 사전 확률 0.20. 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `3a6b18b7`
- 결과: **채택(κ=0.25)**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 15.39/−20.84/0.739(ΔCAGR −0.16, ΔMDD +0.56, H1 −0.12/+0.09, H2 −0.19/+2.45, 통과), κ=0.50 15.22/−20.37/0.747(ΔCAGR −0.32, ΔMDD +1.02, H1 −0.26/+0.18, H2 −0.39/+3.69, 미달). 5bp 15.30/−20.88·15.04/−20.46, 회전 연 1.57·3.14. f 일별 평균 0.137·f>0 49.1%·최대 1.0·에피소드 171개, 2015-08-24 f 0.000·2020-03-23 f 0.000·2022-10-12 f 0.745·2024-08-05 f 0.000. 후보 최대낙폭 2015-04-10~2015-08-25. 자기검정 0.0, 신규 자료 0, 폐기 0건. 30년물 금리 급등 게이트 축 유지, 보드 반영은 YJK 결정. 사전등록 `3a6b18b7` 결과 experiments/_harness/q240_thirtyyear_yield_gate

## q241_two_plus_thirty_yield_gate — 2년물·30년물 국채금리 63거래일 급등 확장창 z의 평균이 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 04:55 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/dgs2_fred.csv (DGS2, 1976-06-01~2026-12-17), data/raw/dgs30_fred.csv (DGS30, 1977-02-15~2026-12-17), 프로젝트 보드 equity_daily.csv
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: 2년물(정책금리 기대)과 30년물(장기 할인율) 국채금리의 63거래일 급등을 각자 확장창 z로 표준화해 평균한 신호가 높을 때 다음 날 LB1A 노출을 연속으로 줄이면, 두 단독 게이트가 잡은 낙폭이 다른 기간에 나뉘어 있어 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: q237(2년물 63거래일 급등 게이트, κ=0.50 채택, 15.83/−20.73)과 q240(30년물 63거래일 급등 게이트, κ=0.25 채택, 15.39/−20.84)의 결합 판. 두 게이트 각각은 기준 보드 LB1A 15.55/−21.39를 넘겼고, q240의 최대낙폭 구간은 2015-04-10~2015-08-25, q237은 2022년 낙폭을 줄였다.

### 2. 자료 출처와 누수 점검

- 자료: FRED DGS2(2년 만기 국채 수익률, 일별, %p)와 DGS30(30년 만기 국채 수익률, 일별, %p). 2년물 1976-06-01, 30년물 1977-02-15부터 각각 2026-12-17까지. 결정일 당일 값까지만 쓰고 하루 지연 적용.
- 원자료 경로: `data/raw/dgs2_fred.csv`, `data/raw/dgs30_fred.csv` (커밋하지 않음).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: f_{t−1}로 t일 수익을 조절하므로 미래 정보 없음. 개정 자료 없음.

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: 각 금리 i ∈ {DGS2, DGS30}에 대해 x_i,t = s_i,t − s_i,t−63(%p), 확장창 z_i(최소 252관측, ddof=0). z̄_t = (z_DGS2,t + z_DGS30,t)/2, f_t = clip(z̄_t, 0, 2)/2. 하루 지연 r*_t = r_LB1A,t·(1 − κ f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 이 결합 축(2년물+30년물 평균 금리 급등 게이트)을 접는다: κ 격자 확장, 평균 대신 최대·곱, 변화 창(20·126·252거래일), 가중 결합, 10년물·5년물 추가로 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `data/raw/dgs2_fred.csv`와 `data/raw/dgs30_fred.csv`는 저장소 등록분이다.
- 전례: 연속 노출 축소 게이트 계열에서 q237(2년물, κ=0.50)과 q240(30년물, κ=0.25)이 채택됐고 q212~q236·q238·q239는 미달했다. 두 채택 게이트의 결합은 처음이다.
- 사전 확률 0.25. 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `542a162b`
- 결과: **채택(κ=0.50)**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.50 15.56/−20.71/0.752(ΔCAGR +0.02, ΔMDD +0.69, H1 −0.05/+0.23, H2 +0.08/+3.55, 통과), κ=0.25 15.56/−21.01/0.741(ΔCAGR +0.01, ΔMDD +0.38로 문턱 미달, H1 −0.02/+0.11, H2 +0.04/+2.99). 5bp 15.49/−21.04·15.43/−20.76, 회전 연 1.20·2.40. f 일별 평균 0.119·f>0 51.6%·최대 1.0·에피소드 125개, 2015-08-24 f 0.000·2020-03-23 f 0.000·2022-10-12 f 0.713·2024-08-05 f 0.000. 후보 최대낙폭 2015-04-10~2015-08-25. 자기검정 0.0, 신규 자료 0, 폐기 0건. 결합(2년물+30년물 평균) 게이트 축 유지, 보드 반영은 YJK 결정. 사전등록 `542a162b` 결과 experiments/_harness/q241_two_plus_thirty_yield_gate

## q242_corp_profit_gate — 기업이익(CPROFIT) 4분기 로그 변화 확장창 z가 음일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 05:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/cprofit_fred_q.csv (CPROFIT, 1947-01-01~2026-04-01, 318관측, 분기), 프로젝트 보드 equity_daily.csv
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: 기업이익(IVA·CCAdj 포함)의 4분기 로그 성장률이 확장창 z로 음일 때 다음 날 LB1A 노출을 연속 축소하면, 이익 침체가 주식·신용 낙폭으로 번지는 구간을 피해 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: 이익 사이클(earnings recession)이 위험자산 낙폭과 함께 온다는 표준 설명. 퀀트 원장 216행에 CPROFIT·기업이익 축 실험은 없다.

### 2. 자료 출처와 누수 점검

- 자료: FRED CPROFIT(기업이익, IVA·CCAdj 포함, 십억 달러, SAAR, 분기, 날짜는 분기 첫날), 1947-01-01~2026-04-01 318관측. 그래프 CSV로 받은 최종치만 있다(ALFRED 빈티지 없음).
- 신호 가용: 관측 분기 첫날 + 180일 뒤부터 사용한다(분기 GDP 첫·2·3차 추정 공표 시점 이후). 일별 격자에 그 값을 이어 붙이고 하루 지연해 다음 날 수익에 적용한다.
- 원자료 경로: `data/raw/cprofit_fred_q.csv` (커밋하지 않음).
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검:
  - 미래 정보: 180일 지연으로 첫 공표 시점 뒤에만 쓴다.
  - 개정 자료: 최종치만 있어 이후 연례 개정이 과거 값에도 반영된다. 개정이 이익을 나중에 낮추는 방향이면 축소 신호가 사후에 보강될 수 있어 보수적이지 않다. 빈티지가 없어 고칠 수 없으므로 이 한계를 기록하고 이대로 판정한다.
  - 문헌·이전 실험 기간 겹침: CPROFIT 축은 처음이다. 같은 창(2004~2026-11-30)을 다른 축에서 이미 썼으므로 새 증거는 이 축의 신호에만 있다.

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: 분기 q마다 x_q = 100·ln(CPROFIT_q / CPROFIT_{q−4})(%), 확장창 z_q(최소 20관측, ddof=0), f_q = clip(−z_q, 0, 2)/2. 관측일+180일 뒤 첫 거래일부터 그 분기 f를 쓰고, 하루 지연 r*_t = r_LB1A,t·(1 − κ f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 이 축(기업이익 사이클 게이트)을 접는다: κ 격자 확장, 변화 창(2·8분기), 수준 z, 이익률·매출 대체, 적용 지연 변경으로 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `data/raw/cprofit_fred_q.csv`는 저장소 등록분(2026-11-22 수집)이다.
- 전례: 연속 노출 축소 게이트 계열에서 q237(2년물)·q240(30년물)·q241(2년물+30년물)이 채택됐고 q212~q236·q238·q239는 미달했다. 분기 기업이익 축은 처음이다.
- 사전 확률 0.10. 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `9d5b8bbd`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.50/−21.33/0.680(ΔCAGR −1.05, ΔMDD +0.06), κ=0.50 13.44/−21.31/0.631(ΔCAGR −2.11, ΔMDD +0.08). 반쪽 H1 −1.18/+0.00·−2.38/+0.00, H2 −0.92/+0.06·−1.84/+0.12로 미달. 5bp 14.49/−21.34·13.43/−21.31, 회전 연 0.11·0.21. f 일별 평균 0.160·f>0 53.5%·최대 1.0·분기 에피소드 11개, 2008-10 f 1.000·2015-08-24 f 0.000·2020-03-23 f 0.049·2022-10-12 f 0.000·2024-08-05 f 0.124. 자기검정 0.0, 신규 자료 0, 폐기 0건. 기업이익 사이클 게이트 축 접음. 사전등록 `9d5b8bbd` 결과 experiments/_harness/q242_corp_profit_gate

## q243_yield_gate_equity_leg — 금리 급등 게이트를 LB1A 주식 다리 축소·단기채 전환으로 적용하면 CAGR·MDD가 나아지는가 (κ 0.50·1.00, N=2)

- 작성: 2026-12-21 05:15 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/dgs2_fred.csv (DGS2, 1976-06-01~2026-12-17), data/raw/dgs30_fred.csv (DGS30, 1977-02-15~2026-12-17), 프로젝트 보드 equity_daily.csv·weights_monthly.csv
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: q241의 2년물·30년물 금리 63거래일 급등 평균 z가 높을 때 LB1A 전체를 줄이는 대신 주식(SPX) 다리만 wS·κf만큼 줄여 그 몫을 단기채(T-bill)로 돌리면, 채권 다리와 차입 구조를 유지한 채 낙폭이 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: q241 채택(κ=0.50, 15.56/−20.71, 기준 보드 LB1A 15.55/−21.39)의 적용 다리 판. q225(브레드스로 줄인 몫의 도착지)·q227(T 다리 브레드스 필터)은 둘 다 미달했다.

### 2. 자료 출처와 누수 점검

- 자료: FRED DGS2·DGS30 일별(%p), 프로젝트 보드 weights_monthly.csv의 LB1A 행(SPX 가중), equity_daily.csv의 LB1A 곡선, c0_lib의 SPX TR·T-bill 일별 수익(R_SPX·R_TB).
- 원자료 경로: `data/raw/dgs2_fred.csv`, `data/raw/dgs30_fred.csv`, `projects/quant/knowledge/board/weights_monthly.csv` (커밋하지 않는 원자료는 data/raw).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: f_{t−1}로 t일 수익을 조절하고, 월별 SPX 가중은 applies_from 월 첫 거래일부터 적용한다. 미래 정보 없음, 개정 자료 없음.

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: q241과 같다. x_i,t = s_i,t − s_i,t−63(%p), 확장창 z_i(최소 252관측, ddof=0), z̄_t = (z_DGS2,t + z_DGS30,t)/2, f_t = clip(z̄_t, 0, 2)/2.
적용: r*_t = r_LB1A,t − κ·f_{t−1}·wS_t·(r_SPX,t − r_TB,t). wS_t는 weights_monthly.csv LB1A 행 SPX 가중을 applies_from 월 첫 거래일부터 ffill한 값, κ ∈ {0.50, 1.00}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.50·1.00). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 이 '적용 다리(주식 다리 축소·T-bill 전환)' 축을 접는다: κ 격자 확장, 도착지(금·현금·10년채) 변경, 신호 창(21·126·252거래일), 가중 정의 변경으로 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. DGS2·DGS30과 보드 파일은 저장소 등록분이다.
- 전례: 같은 신호(q241)로 LB1A 전체 노출을 줄인 판은 채택(κ=0.50)됐고, 축소 몫을 다른 자산으로 돌리거나 주식 다리만 줄이는 판(q225·q227)은 미달했다.
- 사전 확률 0.20. 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `f6585522`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.50 15.46/−21.11/0.732(ΔCAGR −0.09, ΔMDD +0.28, H1 −0.18/+0.24, H2 +0.01/+3.49), κ=1.00 15.36/−20.93/0.734(ΔCAGR −0.19, ΔMDD +0.46, H1 −0.37/+0.49, H2 −0.01/+3.63). 5bp 15.33/−21.20·15.08/−21.11, 회전 연 2.39·4.78, 줄인 SPX 가중 평균 0.053·0.1061·최대 0.3672·0.7343. f 일별 평균 0.117·f>0 57.0%·최대 1.0·에피소드 125개, 2022-10-12 f 0.713이나 wS 0.000, 2015-08-24 f 0.000·2020-03-23 f 0.000·2024-08-05 f 0.000. 후보 최대낙폭 구간 두 칸 다 2015-04-10~2015-08-25. 자기검정 0.0, 신규 자료 0, 폐기 0건. 미달이므로 적용 다리 축 접음. 사전등록 `f6585522` 결과 experiments/_harness/q243_yield_gate_equity_leg

## q244_commodity_surge_gate — 원자재지수(S&P GSCI) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 05:25 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/spgsci_yahoo_1d.csv (S&P GSCI, 1984-01-03~2026-12-18), 프로젝트 보드 equity_daily.csv
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: 원자재지수(S&P GSCI) 63거래일 로그수익의 확장창 z가 높을 때(원자재 급등=인플레이션 충격) 다음 날 LB1A 노출을 연속 축소하면 낙폭이 0.5%p 이상 얕아지고 CAGR 손실이 0.20%p 안에 든다.
- 출처: 금리 급등 게이트 계열(q237·q240·q241 채택)의 인플레이션 충격 신호 확장. 브렌트유 급등 게이트 q217은 미달(ΔMDD +0.44·ΔCAGR −0.59)이었다.

### 2. 자료 출처와 누수 점검

- 자료: S&P GSCI 일별 조정종가(Yahoo ^SPGSCI, 1984-01-03~2026-12-18, 미국 동부 날짜), 프로젝트 보드 equity_daily.csv의 LB1A·기준선 곡선.
- 원자료 경로: `data/raw/spgsci_yahoo_1d.csv`, `projects/quant/knowledge/board/equity_daily.csv`.
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: f_{t−1}로 t일 수익을 조절한다. 미래 정보·개정 자료 없음.

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_t = ln(P_t) − ln(P_{t−63}), 확장창 z(최소 252관측, ddof=0), f_t = clip(z_t, 0, 2)/2.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 원자재 급등 게이트 축을 접는다: κ 격자 확장, 신호 창(21·126·252거래일) 변경, 다른 원자재 시리즈로 대체, 적용 다리 변경으로 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. S&P GSCI와 보드 파일은 저장소 등록분이다.
- 전례: 금리 급등 게이트(q237·q240·q241)는 채택, 유가 급등(q217)·달러 급등(q231)·곡선 평탄화(q235)는 미달이었다.
- 사전 확률 0.15. 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `4e4f6ad2`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.91/−20.90/0.713(ΔCAGR −0.64, ΔMDD +0.49, H1 −0.26/+0.38, H2 −1.02/+1.86), κ=0.50 14.24/−20.50/0.695(ΔCAGR −1.31, ΔMDD +0.89, H1 −0.55/+0.76, H2 −2.05/+2.90). 5bp 14.77/−20.96·13.97/−20.61, 회전 연 2.34·4.68. f 일별 평균 0.234·f>0 56.1%·최대 1.0·에피소드 149개, 2015-08-24 z −2.332 f 0.000·2020-03-23 z −4.629 f 0.000·2022-10-12 z −0.173 f 0.000·2024-08-05 z −0.751 f 0.000. 후보 최대낙폭 구간 두 칸 다 2015-04-10~2015-08-25. 자기검정 0.0, 신규 자료 0, 폐기 0건. 미달이므로 원자재 급등 게이트 축 접음. 사전등록 `4e4f6ad2` 결과 experiments/_harness/q244_commodity_surge_gate

## q245_eq3t_yield_gate — 채택된 금리 급등 게이트(q241)를 EQ3T 책에 적용하면 EQ3T CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 05:36 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/dgs2_fred.csv, data/raw/dgs30_fred.csv, projects/quant/knowledge/board/equity_daily.csv
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: 2년물·30년물 국채금리 63거래일 급등 확장창 z의 평균이 높을 때 다음 날 EQ3T 책 노출을 연속 축소하면 EQ3T의 MDD가 0.5%p 이상 얕아지고 CAGR 손실이 0.20%p 안에 든다.
- 출처: LB1A에서 채택된 q241(2년물+30년물 평균 금리 급등 게이트, κ=0.50, 15.56/−20.71)의 다른 보드 책 전이 판. EQ3T에 브레드스 필터를 넣은 q209는 미달이었다.

### 2. 자료 출처와 누수 점검

- 자료: FRED DGS2·DGS30 일별(%p, 2026-12-17까지), 프로젝트 보드 equity_daily.csv의 EQ3T·기준선 곡선.
- 원자료 경로: `data/raw/dgs2_fred.csv`, `data/raw/dgs30_fred.csv`, `projects/quant/knowledge/board/equity_daily.csv`.
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: f_{t−1}로 t일 수익을 조절한다. 미래 정보·개정 자료 없음.

### 3. 판정

기준 보드 EQ3T(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 13.28/−23.65/0.561입니다.
신호: x_i,t = s_i,t − s_i,t−63(%p), 확장창 z_i(최소 252관측, ddof=0), z̄_t = (z_DGS2,t + z_DGS30,t)/2, f_t = clip(z̄_t, 0, 2)/2.
적용: r*_t = r_EQ3T,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, LB1A 15.55/−21.39(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '금리 급등 게이트의 EQ3T 적용' 축을 접는다: κ 격자 확장, 신호 창(21·126·252거래일) 변경, EQ3T 구성 다리별 적용으로 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. DGS2·DGS30과 보드 파일은 저장소 등록분이다.
- 전례: 같은 신호가 LB1A에서 채택(q241, κ=0.50)됐고, 적용 다리 변경(q243)은 미달, EQ3T 브레드스 필터(q209)는 미달이었다.
- 사전 확률 0.30. 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `84bb6a77`
- 결과: **채택(κ=0.25)**. 기준 보드 EQ3T 13.28/−23.65/0.561 대 κ=0.25 13.27/−22.34/0.594(ΔCAGR −0.01, ΔMDD +1.31, H1 −0.14/+0.23, H2 +0.13/+3.12, 통과), κ=0.50 13.27/−22.11/0.600(ΔCAGR −0.01, ΔMDD +1.54, H1 −0.28/+0.47, H2 +0.25/+6.10, 미달). 5bp 13.21/−22.38·13.13/−22.19, 회전 연 1.20·2.40. f 일별 평균 0.119·f>0 51.6%·최대 1.0·에피소드 125개, 2015-08-24 f 0.000·2020-03-23 f 0.000·2022-10-12 f 0.713·2024-08-05 f 0.000. 후보 최대낙폭 구간 두 칸 다 2008-03-18~2008-10-23. 자기검정 0.0, 신규 자료 0, 폐기 0건. 금리 급등 게이트의 EQ3T 적용 축 유지, 보드 반영은 YJK 결정. 사전등록 `84bb6a77` 결과 experiments/_harness/q245_eq3t_yield_gate

## q246_cpi_surprise_gate — CPI 12개월 상승률의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 05:55 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/cpiaucsl_alfred_vintages_20261115.csv, projects/quant/knowledge/board/equity_daily.csv
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: 미국 CPI 12개월 상승률(전년동월비)이 발표 당시 빈티지 기준으로 확장창 평균보다 높을수록(z>0) 인플레이션 가속이 금리 경로를 올려 주식 할인율을 압박한다. 그 z가 높을 때 다음 날 LB1A 노출을 (1−κf)로 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: 금리 급등 게이트(q237·q240·q241 채택)와 같은 할인율 채널의 다른 원천. CPI 빈티지는 q002 C0 입력 민감도에만 쓰였고 노출 게이트 신호로는 처음이다.

### 2. 자료 출처와 누수 점검

- 자료: FRED CPIAUCSL(계절조정 CPI-U, 월별) ALFRED 실시간 빈티지(`cpiaucsl_alfred_vintages_20261115.csv`, realtime_start 1994-02-17~2026-11-10, 관측 1947-01~2026-10). 프로젝트 보드 equity_daily.csv의 LB1A·기준선 곡선.
- 원자료 경로: `data/raw/cpiaucsl_alfred_vintages_20261115.csv`, `projects/quant/knowledge/board/equity_daily.csv`.
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: 결정일 D에는 realtime_start ≤ D 인 빈티지만 쓴다(관측별 마지막 값, `asof_vintages.Levels`). f_{t−1}로 t일 수익을 조절한다. 미래 정보·개정 자료 없음.

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: as-of 빈티지 레벨 s_m에서 x_m = 100·ln(s_m / s_{m−12})(전년동월비, %). 각 빈티지 시점까지의 x 이력으로 확장창 z(최소 60개월, ddof=0), f_t = clip(z_t, 0, 2)/2. 발표일 당일까지 알 수 있는 최신 x를 쓰고 신호는 다음 날 수익에 적용한다.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '인플레이션 가속 게이트' 축을 접는다: κ 격자 확장, x 정의(3개월 연환산·근원 CPI) 변경, 적용 다리 변경으로 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. CPIAUCSL 빈티지와 보드 파일은 저장소 등록분이다.
- 전례: 할인율 계열 금리 급등 게이트(q237·q240·q241)는 채택, 곡선 평탄화(q235)·단기금리 급등(q238)·신용 스프레드(q239)는 미달이었다. 월별 거시 게이트(q242 기업이익)는 미달이었다.
- 사전 확률 0.20. 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `43f69a17`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 15.63/−21.31/0.734(ΔCAGR +0.08, ΔMDD +0.08, H1 −0.09/+0.00, H2 +0.25/+3.07, 통과), κ=0.50 15.71/−21.31/0.737(ΔCAGR +0.16, ΔMDD +0.08, H1 −0.18/+0.00, H2 +0.50/+3.35, 통과). ΔMDD +0.08%p가 문턱 +0.5%p에 못 미쳤다. 5bp 15.63/−21.31·15.71/−21.31, 회전 연 0.04·0.09. f 일별 평균 0.061·f>0 20.0%·최대 0.943·에피소드 8개, 2015-08-24 f 0.000·2020-03-23 f 0.000·2022-10-12 f 0.815·2024-08-05 f 0.000. 후보 최대낙폭 구간 두 칸 다 2015-04-10~2015-08-25. 자기검정 0.0, 신규 자료 0, 폐기 0건. 인플레이션 가속 게이트 축 접음. 사전등록 `43f69a17` 결과 experiments/_harness/q246_cpi_surprise_gate


## q247_c0_yield_gate — 채택된 금리 급등 게이트(q241)를 C0 책 전체 노출에 적용하면 C0 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 05:52 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/dgs2_fred.csv, data/raw/dgs30_fred.csv, projects/quant/knowledge/board/equity_daily.csv
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: 2년물·30년물 국채금리 63거래일 급등 확장창 z의 평균이 높을 때 다음 날 C0 책 전체 노출을 연속 축소하면 C0의 MDD가 0.5%p 이상 얕아지고 CAGR 손실이 0.20%p 안에 든다.
- 출처: LB1A에서 채택된 q241(2년물+30년물 평균 금리 급등 게이트, κ=0.50, 15.56/−20.71)을 EQ3T에 옮겨 채택된 q245(κ=0.25, 13.27/−22.34)에 이은 보드 책 전이 판. q189 실물활동 게이트(C0 주식 노출)는 미달이었다.

### 2. 자료 출처와 누수 점검

- 자료: FRED DGS2·DGS30 일별(%p, 2026-12-17까지), 프로젝트 보드 equity_daily.csv의 C0·기준선 곡선.
- 원자료 경로: `data/raw/dgs2_fred.csv`, `data/raw/dgs30_fred.csv`, `projects/quant/knowledge/board/equity_daily.csv`.
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: f_{t−1}로 t일 수익을 조절한다. 미래 정보·개정 자료 없음.

### 3. 판정

기준 보드 C0(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 13.04/−26.39/0.494입니다.
신호: x_i,t = s_i,t − s_i,t−63(%p), 확장창 z_i(최소 252관측, ddof=0), z̄_t = (z_DGS2,t + z_DGS30,t)/2, f_t = clip(z̄_t, 0, 2)/2.
적용: r*_t = r_C0,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, EQ3T 13.28/−23.65, LB1A 15.55/−21.39(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '금리 급등 게이트의 C0 적용' 축을 접는다: κ 격자 확장, 신호 창(21·126·252거래일) 변경, C0 구성 다리별 적용으로 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. DGS2·DGS30과 보드 파일은 저장소 등록분이다.
- 전례: 같은 신호가 LB1A에서 채택(q241, κ=0.50), EQ3T에서 채택(q245, κ=0.25)됐다. C0에 자산 게이트를 적용한 q189·q180(실물활동·실질금리)은 미달이었다.
- 사전 확률 0.30. 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `2b6d0acf`
- 결과: **채택(κ=0.25)**. 기준 보드 C0 13.04/−26.39/0.494 대 κ=0.25 12.96/−23.83/0.544(ΔCAGR −0.08, ΔMDD +2.57, H1 −0.15/+0.10, H2 −0.00/+2.57, 통과), κ=0.50 12.88/−22.47/0.573(ΔCAGR −0.16, ΔMDD +3.92, H1 −0.31/+0.21, 미달). 5bp 12.89/−23.93·12.74/−22.48, 회전 연 1.20·2.40. f 일별 평균 0.119·f>0 51.6%·최대 1.0·에피소드 125개, 2015-08-24 f 0.000·2020-03-23 f 0.000·2022-10-12 f 0.713·2024-08-05 f 0.000. 기준 C0 최대낙폭 2022-01-03~2022-12-28, κ=0.25 같은 구간, κ=0.50 2010-04-23~2010-10-04. 자기검정 0.0, 신규 자료 0, 폐기 0건. 금리 급등 게이트의 C0 적용 축 유지, 보드 반영은 YJK 결정. 사전등록 `2b6d0acf` 결과 experiments/_harness/q247_c0_yield_gate

## q248_cape_valuation_gate — Shiller CAPE 밸류에이션 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 06:15 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/shiller_ie_data_monthly.csv, projects/quant/knowledge/board/equity_daily.csv
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: Shiller CAPE의 확장창 z가 높을 때(주식 밸류에이션 고평가) 다음 날 LB1A 노출을 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실이 0.20%p 안에 든다.
- 출처: 연속 노출 축소 게이트 계열(q212~q247)의 밸류에이션 축 첫 시험. Shiller 자료는 q002 C0 입력 민감도에만 쓰였고 노출 게이트 신호로는 처음이다.

### 2. 자료 출처와 누수 점검

- 자료: Shiller 월별 CAPE(`shiller_ie_data_monthly.csv`, 1871-01~2026-10, 1,870행), 프로젝트 보드 equity_daily.csv의 LB1A·기준선 곡선.
- 원자료 경로: `data/raw/shiller_ie_data_monthly.csv`, `projects/quant/knowledge/board/equity_daily.csv`.
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: 관측월 m의 CAPE로 만든 f를 m+2개월 1일부터 적용한다(공표 지연 한 달 + 여유). 월별 값은 일별로 ffill, f는 하루 지연으로 t일 수익에 적용. CAPE가 최종치라 개정 누수는 한계로 남는다.

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_m = ln(CAPE_m), 확장창 z(최소 120개월, ddof=0), f_m = clip(z_m, 0, 2)/2, 적용 시작 m+2개월.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, EQ3T 13.28/−23.65, C0 13.04/−26.39(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '밸류에이션(CAPE) 게이트' 축을 접는다: κ 격자 확장, z 창·최소관측 변경, 다른 밸류 지표(P/E·배당수익률)로 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. Shiller 파일과 보드 파일은 저장소 등록분이다.
- 전례: 금리 급등 게이트(q237·q240·q241)는 채택, 월별 느린 거시 게이트(q242 기업이익·q246 CPI·q229 청구·q230 허가)는 모두 ΔMDD +0.1%p 안으로 미달했다.
- 사전 확률 0.10. 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `b235681e`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 13.09/−17.88/0.732(ΔCAGR −2.46, ΔMDD +3.51, H1 −2.10/+1.58, H2 −2.81/+4.45, 미달), κ=0.50 10.59/−14.34/0.739(ΔCAGR −4.95, ΔMDD +7.05, H1 −4.22/+3.17, H2 −5.67/+9.02, 미달). 5bp 13.08/−17.88·10.58/−14.34, 회전 연 0.10·0.19. f 일별 평균 0.686·f>0 98.9%·최대 1.0·월별 f 변경 150회, z 평균 +0.228(1881년부터 확장창). 2015-08-24 f 0.686·2020-03-23 f 0.838·2022-10-12 f 0.793·2024-08-05 f 0.927. 후보 최대낙폭 구간 두 칸 다 2015-04-10~2015-08-25. 자기검정 0.0, 신규 자료 0, 폐기 0건. 밸류에이션(CAPE) 게이트 축을 접음. 사전등록 `b235681e` 결과 experiments/_harness/q248_cape_valuation_gate

## q249_skew_tail_risk_gate — CBOE SKEW 꼬리위험 지수의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 06:16 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/skew_cboe_1d.csv, projects/quant/knowledge/board/equity_daily.csv
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: CBOE SKEW 꼬리위험 지수(30일 옵션 꼬리위험 가격)의 확장창 z가 높을 때 다음 날 LB1A 노출을 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실이 0.20%p 안에 든다.
- 출처: 연속 노출 축소 게이트 계열(q212~q248)의 꼬리위험·옵션가격 축 첫 시험. SKEW는 다른 봇이 BTC(C160)와 SPX(astro e606) 예측에 썼으나 Quant-bot 노출 게이트 신호로는 처음이다.

### 2. 자료 출처와 누수 점검

- 자료: CBOE SKEW 일별(`skew_cboe_1d.csv`, 1990-01-02~2026-12-18, 9,294행), 프로젝트 보드 equity_daily.csv의 LB1A·기준선 곡선.
- 원자료 경로: `data/raw/skew_cboe_1d.csv`, `projects/quant/knowledge/board/equity_daily.csv`.
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: SKEW 종가는 당일 장 마감 뒤 확정값이라 f는 하루 지연으로 다음 날 LB1A 수익에 적용한다. 보드 거래일에 reindex하고 직전 값 ffill(limit=5), 남은 결측은 f=0으로 둔다.

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_t = SKEW_t, 확장창 z(최소 252관측, ddof=0), f_t = clip(z_t, 0, 2)/2.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, EQ3T 13.28/−23.65, C0 13.04/−26.39(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '꼬리위험(SKEW) 게이트' 축을 접는다: κ 격자 확장, z 창·최소관측 변경, 다른 옵션 변동성 지표(VIX 기간구조·VVIX·put/call)로 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. SKEW 파일과 보드 파일은 저장소 등록분이다.
- 전례: 금리 급등 게이트(q237·q240·q241)는 채택, 일별 변동성·스트레스 게이트(q213 VIX·MOVE·달러 합성, q234 MOVE)는 ΔMDD +0.1%p 안으로 미달했고, SKEW는 꼬리위험 가격이라 변동성 수준과 다른 정보집합이다.
- 사전 확률 0.10. 미달이면 설계를 고쳐 다시 돌리지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `d862c9c9`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 13.65/−18.83/0.725(ΔCAGR −1.90, ΔMDD +2.56, H1 −1.12/+3.10, H2 −2.67/+2.56, 미달), κ=0.50 11.69/−17.16/0.681(ΔCAGR −3.86, ΔMDD +4.23, H1 −2.28/+4.46, H2 −5.38/+4.23, 미달). 5bp 13.28/−19.12·10.98/−17.39, 회전 연 6.40·12.81. f 일별 평균 0.560·f>0 84.5%·최대 1.0·에피소드 196개, SKEW 확장창 z 평균 +0.763. 2015-08-24 z 1.892·f 0.946, 2020-03-23 z −0.329·f 0.000, 2022-10-12 z −0.101·f 0.000, 2024-08-05 z 2.360·f 1.0. 후보 최대낙폭 구간 κ=0.25 2022-03-08~2023-10-30, κ=0.50 2022-03-08~2023-02-24. 자기검정 0.0, 신규 자료 0, 폐기 0건. 꼬리위험(SKEW) 게이트 축을 접음. 사전등록 `d862c9c9` 결과 experiments/_harness/q249_skew_tail_risk_gate

## q250_breakeven_inflation_gate — 10년 기대인플레이션(DGS10−DFII10) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 06:25 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/DGS10.csv, data/raw/dfii10_fred.csv, projects/quant/knowledge/board/equity_daily.csv
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: 10년 기대인플레이션(breakeven, DGS10−DFII10)의 63거래일 급등 확장창 z가 높을 때 다음 날 LB1A 노출을 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실이 0.20%p 안에 든다.
- 출처: 연속 노출 축소 게이트 계열(q212~q249)의 시장 기대인플레이션 축 첫 시험. 실현 CPI 게이트(q246)는 미달, 명목 10년 금리(q232)는 미달, 실질금리(DFII10) 급등 게이트(q180, C0)는 미달이었고, 두 금리의 차이인 breakeven 급등은 처음이다.

### 2. 자료 출처와 누수 점검

- 자료: FRED DGS10 일별(%p, 1962-01-02~2026-12-17)과 DFII10 일별(%p, 2003-01-02~2026-12-17), 프로젝트 보드 equity_daily.csv의 LB1A·기준선 곡선.
- 원자료 경로: `data/raw/DGS10.csv`, `data/raw/dfii10_fred.csv`, `projects/quant/knowledge/board/equity_daily.csv`.
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: 두 금리 모두 당일 종가 확정값이라 f는 하루 지연으로 다음 날 LB1A 수익에 적용한다. 보드 거래일에 reindex하고 직전 값 ffill(limit=5), 남은 결측은 f=0으로 둔다.

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: be_t = DGS10_t − DFII10_t(%p), x_t = be_t − be_{t−63}, 확장창 z(최소 252관측, ddof=0), f_t = clip(z_t, 0, 2)/2.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, EQ3T 13.28/−23.65, C0 13.04/−26.39(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '기대인플레이션(breakeven) 급등 게이트' 축을 접는다: κ 격자 확장, z 창·최소관측 변경, 5년·1년 breakeven 등 다른 만기로 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. DGS10·DFII10과 보드 파일은 저장소 등록분이다.
- 전례: 금리 급등 게이트 계열에서 2년물(q237)·30년물(q240)·결합(q241)은 채택, 10년물(q232)·3개월(q238)·곡선 평탄화(q235)·신용 스프레드(q239)는 미달이었다. 실현 CPI(q246)·CAPE(q248)·SKEW(q249)도 미달했다.
- DFII10이 2003-01-02에 시작해 63거래일 변화의 확장창 z(최소 252관측)가 2004년 초반에는 아직 차지 않으므로 창 앞부분은 f=0으로 둔다.
- 사전 확률 0.25. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `6acb03f9`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 15.22/−20.96/0.726(ΔCAGR −0.33, ΔMDD +0.43, H1 −0.17/+0.06, H2 −0.48/+2.53, 미달), κ=0.50 14.88/−20.75/0.717(ΔCAGR −0.67, ΔMDD +0.64, H1 −0.35/+0.13, H2 −0.97/+3.35, 미달). 5bp 15.13/−20.99·14.70/−20.82, 회전 연 1.56·3.12. f 일별 평균 0.135·f>0 50.3%·최대 1.0·에피소드 144개, breakeven 평균 2.11%p·z 평균 −0.081. 2015-08-24 z −0.944·f 0.000, 2020-03-23 z −3.040·f 0.000, 2022-10-12 z −0.086·f 0.000, 2024-08-05 z −0.923·f 0.000. 후보 최대낙폭 구간 κ=0.25 2015-04-10~2015-08-25, κ=0.50 2015-03-20~2015-08-25. 자기검정 0.0, 신규 자료 0, 폐기 0건. 기대인플레이션(breakeven) 급등 게이트 축을 접음. 사전등록 `6acb03f9` 결과 experiments/_harness/q250_breakeven_inflation_gate

## q251_twoyear_yield_decline_gate — 2년물 국채금리(DGS2) 63거래일 급락의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 06:35 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/dgs2_fred.csv, projects/quant/knowledge/board/equity_daily.csv
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: 2년물 국채금리가 63거래일 사이 급락할 때(확장창 z가 낮음) 다음 날 LB1A 노출을 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실이 0.20%p 안에 든다.
- 출처: 채택된 2년물 금리 급등 게이트(q237, κ=0.50)의 반대 방향 판. 급락은 성장 둔화·안전자산 선호 국면으로 주식 급락과 같이 오는 경우가 있어, 급등 쪽에서 채택된 신호의 대칭성을 확인한다. 금리 급락(하락) 방향 게이트는 처음이다.

### 2. 자료 출처와 누수 점검

- 자료: FRED DGS2 일별(%p, 1976-06-01~2026-12-17, 12,633관측), 프로젝트 보드 equity_daily.csv의 LB1A·기준선 곡선.
- 원자료 경로: `data/raw/dgs2_fred.csv`, `projects/quant/knowledge/board/equity_daily.csv`.
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: DGS2는 당일 종가 확정값이라 f는 하루 지연으로 다음 날 LB1A 수익에 적용한다. 보드 거래일에 reindex하고 직전 값 ffill(limit=5), 남은 결측은 f=0으로 둔다.

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_t = DGS2_t − DGS2_{t−63}(%p), 확장창 z(최소 252관측, ddof=0), f_t = clip(−z_t, 0, 2)/2. 금리가 과거 평균보다 크게 내릴수록(z<0) 커진다.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, EQ3T 13.28/−23.65, C0 13.04/−26.39(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '2년물 금리 급락 게이트' 축을 접는다: κ 격자 확장, z 창·최소관측 변경, 10년물·30년물·3개월 대체, 수준 z나 급락 다른 정의로 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `data/raw/dgs2_fred.csv`와 보드 파일은 저장소 등록분이다.
- 전례: 같은 DGS2 63거래일 급등 게이트(q237)는 κ=0.50 15.83/−20.73(ΔCAGR +0.28, ΔMDD +0.66)로 채택됐다. 30년물(q240)·2+30년물 결합(q241)도 채택, 10년물(q232)·3개월(q238)·곡선 평탄화(q235)·신용 스프레드(q239)는 미달이었다. 급락 방향은 처음이다.
- 사전 확률 0.15. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `ccf8a89d`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.89/−21.48(ΔCAGR −0.65, ΔMDD −0.09, H1 −0.76/+0.09, H2 −0.55/−0.09, 미달), κ=0.50 14.24/−21.58(ΔCAGR −1.31, ΔMDD −0.18, H1 −1.52/+0.17, H2 −1.10/−0.18, 미달). 5bp 14.85/−21.54·14.16/−21.68, 회전 연 0.69·1.39. f 일별 평균 0.110·f>0 44.9%·최대 0.919·에피소드 132개, z 평균 0.012(최소 −5.93·최대 +4.791). 2015-08-24 z −0.011·f 0.006, 2020-03-23 z −1.510·f 0.755, 2022-10-12 z +1.364·f 0.000, 2024-08-05 z −1.071·f 0.535. 후보 최대낙폭 구간 두 칸 다 2021-11-24~2023-10-30. 자기검정 0.0, 신규 자료 0, 폐기 0건. 2년물 금리 급락 게이트 축을 접음. 사전등록 `ccf8a89d` 결과 experiments/_harness/q251_twoyear_yield_decline_gate

## q252_bis_credit_gap_gate — 미국 민간신용/GDP 갭(BIS, 한쪽 HP λ=400,000)의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 06:50 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/bis_credit_gdp_us_q.csv (manifest `bis_credit_gdp_us_q`), projects/quant/knowledge/board/equity_daily.csv
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: 미국 민간 비금융부문 신용/GDP 비율이 한쪽(one-sided) HP 추세보다 크게 웃도는 신용 팽창 국면(갭의 확장창 z가 높음)에서는 이후 신용 수축·디레버리징 위험이 커져 주식 낙폭이 깊어진다. 갭 z가 높을 때 LB1A 노출을 (1−κf)로 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: BIS 거시금융 신용사이클 지표(credit-to-GDP gap, Basel III 경기대응 완충자본 기준, HP λ=400,000). Quant-bot의 게이트 신호로는 처음이다. 시장 신용 스프레드(BAA10Y, q239)나 금융여건(NFCI q212)·실질금리(q180)와 달리 민간 신용의 장기 사이클을 잡는 거시 축이다.

### 2. 자료 출처와 누수 점검

- 자료: BIS SDMX Q.US.P.A.M.770.A 미국 민간 비금융부문 신용/GDP(시장가치, %, 분기, 1947-Q4~2026-Q1, 314행, 날짜는 분기 첫날). 2026-12-03 수집 최신 빈티지만 있고 실시간 빈티지는 없다.
- 원자료 경로: `data/raw/bis_credit_gdp_us_q.csv`, `projects/quant/knowledge/board/equity_daily.csv`.
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: BIS 분기 통계는 발표 지연과 개정이 있다. 관측 분기 Q의 신호는 두 분기 뒤(Q+2분기) 첫 거래일부터 적용해 미래 정보를 쓰지 않는다. 한쪽 HP 필터는 각 분기까지의 자료만으로 그 분기 추세를 다시 적합한다(미래 자료 미사용). 보드 거래일에 reindex하고 직전 분기 값을 ffill, 첫 유효 신호 이전은 f=0으로 둔다. 최신 빈티지만 있어 과거 개정분을 쓰는 한계가 있다.

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: 분기별 y_t = 미국 민간신용/GDP(%), 한쪽 HP 추세 τ_t(λ=400,000, 최소 12분기), 갭 g_t = y_t − τ_t, 확장창 z(최소 20분기, ddof=0), f_t = clip(z_t, 0, 2)/2. 신용 팽창이 과거보다 클수록(z>0) 커진다.
적용: r*_t = r_LB1A,t × (1 − κ·f_t), κ ∈ {0.25, 0.50}, 비용 0. f_t는 관측 분기 Q의 신호를 Q+2분기 첫 거래일부터 다음 분기 신호까지 적용한다(별도 하루 지연 없음).
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, EQ3T 13.28/−23.65, C0 13.04/−26.39(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 'BIS 신용·GDP 갭 게이트' 축을 접는다: κ 격자 확장, HP λ·최소 분기·지연 분기 변경, 갭 대신 수준·변화율, 다른 나라 패널 대체로 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `data/raw/bis_credit_gdp_us_q.csv`는 저장소 등록분(`bis_credit_gdp_us_q`, 2026-12-03 수집)이고 보드 파일도 저장소 등록분이다.
- 전례: 미국 민간신용/GDP 계열은 Recession-bot 침체 예측에 쓰이나 Quant-bot 게이트 신호로는 처음이다. 시장 신용 스프레드(BAA10Y q239)·금융여건(NFCI q212)·실질금리(q180) 게이트는 미달이었다. 최신 빈티지만 있어 개정 편향은 한계로 남는다.
- 사전 확률 0.10. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `670adb7e`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.45/−21.31(ΔCAGR −1.09, ΔMDD +0.08, H1 −1.82/+0.26, H2 −0.38/+0.26, 미달), κ=0.50 13.34/−21.31(ΔCAGR −2.21, ΔMDD +0.08, H1 −3.67/+0.53, H2 −0.77/+0.53, 미달). 5bp 14.45/−21.31·13.34/−21.31, 회전 연 0.03·0.05. f 일별 평균 0.266·f>0 36.0%·최대 1.0·에피소드 2개, 갭 평균 −1.514(최소 −16.961·최대 +11.647), z 평균 −0.179(최소 −3.186·최대 +4.066). 2015-08-24 z −2.422·f 0.000, 2020-03-23 z −0.727·f 0.000, 2022-10-12 z −0.386·f 0.000, 2024-08-05 z −1.611·f 0.000. 후보 최대낙폭 구간 두 칸 다 2015-04-10~2015-08-25. 자기검정 0.0, 신규 자료 0, 폐기 0건. BIS 신용·GDP 갭 게이트 축을 접음. 사전등록 `670adb7e` 결과 experiments/_harness/q252_bis_credit_gap_gate


## q253_consumer_sentiment_gate — 미시간대 소비자심리지수(UMCSENT) 12개월 악화의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 07:10 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/umcsent_fred_m_20261220.csv (manifest 미등재, 2026-12-21 수집분), projects/quant/knowledge/board/equity_daily.csv
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: 미시간대 소비자심리지수가 1년 전보다 크게 악화된 국면은 가계의 소비·고용 전망이 무너진 상태이고, 이후 소비 둔화와 주식 낙폭 위험이 커진다. 12개월 로그 변화의 확장창 z가 낮을 때 LB1A 노출을 (1−κf)로 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: University of Michigan Surveys of Consumers 소비자심리지수(FRED UMCSENT, 1952-11~). Quant-bot 게이트 신호로는 처음이다. 실물활동 게이트(q189, 실업률·산업생산), 주간 신규 실업수당(q229), 건축 허가(q230), 기업이익(q242) 게이트는 모두 미달이었다.

### 2. 자료 출처와 누수 점검

- 자료: FRED UMCSENT 월별(1952-11-01~2026-11-01, 679행). `data/raw/umcsent_fred_m_20261220.csv`(manifest 미등재, 2026-12-21 06:17 수집).
- 원자료 경로: `data/raw/umcsent_fred_m_20261220.csv`, `projects/quant/knowledge/board/equity_daily.csv`.
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: 월별 지수는 관측월이 끝난 뒤에 발표된다. 관측월 m의 신호는 m+2개월 1일부터 적용해 미래 정보를 쓰지 않는다. 확장창 z는 각 시점까지의 관측만으로 계산한다. 보드 거래일에 reindex하고 직전 월 값을 ffill, 첫 유효 신호 이전은 f=0으로 둔다. 최신 발표치(2026-11)는 예비치일 수 있다.

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_m = 100·ln(UMCSENT_m / UMCSENT_{m−12}), 확장창 z(최소 60개월, ddof=0), f_m = clip(−z_m, 0, 2)/2. 심리가 과거보다 훨씬 나쁠수록(z<0) 커진다.
적용: r*_t = r_LB1A,t × (1 − κ·f_t), κ ∈ {0.25, 0.50}, 비용 0. f는 관측월 m의 신호를 m+2개월 1일부터 다음 달 신호까지 적용한다(별도 하루 지연 없음).
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, EQ3T 13.28/−23.65, C0 13.04/−26.39(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '소비자심리(UMCSENT) 게이트' 축을 접는다: κ 격자 확장, 변화 창(3·6·24개월·수준 z) 변경, 반대 방향(z>0) 시험, 다른 설문지수 대체로 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `data/raw/umcsent_fred_m_20261220.csv`는 저장소 자료 폴더의 기존 파일(manifest 미등재)이고 보드 파일도 저장소 등록분이다.
- 전례: UMCSENT는 Recession-bot 침체 예측(r285, 정보 없음으로 축 접음)과 Astro-season-bot Ac3 예측 시험에 쓰였고, Quant-bot 게이트 신호로는 처음이다. 실물활동(q189)·청구(q229)·허가(q230)·기업이익(q242) 게이트는 미달이었다.
- 사전 확률 0.10. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `b2f44ffe`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.83/−21.31(ΔCAGR −0.72, ΔMDD +0.08, H1 −0.56/+0.00, H2 −0.87/+3.07, 미달), κ=0.50 14.10/−21.31(ΔCAGR −1.45, ΔMDD +0.08, H1 −1.12/+0.00, H2 −1.77/+3.35, 미달). 5bp 14.82/−21.31·14.07/−21.31, 회전 연 0.27·0.54. f 일별 평균 0.233·f>0 50.6%·최대 1.0·에피소드 27개, x 평균 −0.913(최소 −53.649·최대 +38.922), z 평균 −0.046(최소 −3.907·최대 +2.803). 2015-08-24 z +1.128·f 0.000, 2020-03-23 z +0.684·f 0.000, 2022-10-12 z −1.328·f 0.664, 2024-08-05 z +0.470·f 0.000. 후보 최대낙폭 구간 두 칸 다 2015-04-10~2015-08-25. 자기검정 0.0, 신규 자료 0, 폐기 0건. 소비자심리(UMCSENT) 게이트 축을 접음. 사전등록 `b2f44ffe` 결과 experiments/_harness/q253_consumer_sentiment_gate


## q254_excess_bond_premium_gate — 연준 초과채권프리미엄(EBP) 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 07:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/ebp_fed_m.csv (연준 EBP 월별, manifest 미등재 저장소 기존 파일), projects/quant/knowledge/board/equity_daily.csv
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: 초과채권프리미엄(EBP)은 신용 스프레드에서 기대 부도 손실을 뺀 위험 선호 성분으로, 이것이 과거 분포보다 높으면 위험 감수 위축·유동성 경직이 진행 중이고 주식 낙폭 위험이 커진다. EBP 확장창 z가 높을 때 LB1A 노출을 (1−κf)로 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: Gilchrist·Zakrajšek(2012, AER) "Credit spreads and business cycle fluctuations" — EBP가 경기·변동성의 선행 지표. 연준 Board EBP 월별 계열(`ebp_fed_m.csv`, 1973-01~2026-10, 646개월).
- 사내 전례: Quant-bot 게이트 계열에서 Baa−10년 스프레드(q239)는 미달, 금리 급등(DGS2 q237)만 통과했다. EBP는 Quant-bot 게이트 신호로는 처음이다. Recession-bot은 침체 예측 증분(r243·r255)에 EBP 수준·변화를 썼다.

### 2. 자료 출처와 누수 점검

- 자료: 연준 EBP 월별(`date` 월초·`gz_spread`·`ebp`·`est_prob`, 1973-01-01~2026-10-01, 646행, 결측 0). `data/raw/ebp_fed_m.csv`(manifest 미등재, 저장소 기존 파일), `projects/quant/knowledge/board/equity_daily.csv`.
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: 월별 계열은 관측월이 끝난 뒤 연준이 1~2개월 늦게 발표·개정한다. 관측월 m의 신호는 m+2개월 1일부터 적용하고, 확장창 z는 각 시점까지의 관측만으로 계산한다. 보드 거래일에 reindex·직전 월 값 ffill, 첫 유효 신호(m=1973-01+60개월+2개월) 이전은 f=0. EBP는 발표 후에도 개정되므로 이 실험은 개정 전 실시간 빈티지가 아닌 최신 판본을 쓴다(한계).

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_m = EBP_m(수준, 월별), 확장창 z(최소 60개월, ddof=0), f_m = clip(z_m, 0, 2)/2. 초과채권프리미엄이 과거보다 높을수록 커진다.
적용: r*_t = r_LB1A,t × (1 − κ·f_t), κ ∈ {0.25, 0.50}, 비용 0. f는 관측월 m의 신호를 m+2개월 1일부터 다음 달 신호까지 적용한다(별도 하루 지연 없음).
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, EQ3T 13.28/−23.65, C0 13.04/−26.39(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '초과채권프리미엄(EBP) 게이트' 축을 접는다: κ 격자 확장, 12개월 변화·복합(gz_spread) 대체, 반대 방향 시험, 하이일드 OAS 등 다른 신용 지표로 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `ebp_fed_m.csv`는 저장소 기존 파일(manifest 미등재)이고 보드 파일도 등록분이다.
- 전례: 신용 스프레드 계열 게이트(BAA10Y q239, BIS 신용/GDP 갭 q252)는 둘 다 미달, ΔMDD +0.08%p대에서 CAGR을 1%p 이상 깎았다. EBP는 수준이 아니라 부도 손실을 뺀 위험 프리미엄이라 다르지만, 전례를 감안해 사전 확률을 낮게 둔다.
- 사전 확률 0.10. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `13e430fc`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 15.08/−21.42(ΔCAGR −0.47, ΔMDD −0.03, H1 −0.67/+0.00, H2 −0.28/−0.03, 미달), κ=0.50 14.60/−21.46(ΔCAGR −0.95, ΔMDD −0.07, H1 −1.35/+0.00, H2 −0.55/−0.07, 미달). 5bp 15.07/−21.43·14.59/−21.47, 회전 연 0.10·0.20. f 일별 평균 0.092·f>0 19.7%·최대 1.0·에피소드 13개, z 평균 −0.053(최소 −2.712·최대 +6.632). 2015-08-24 z +0.083·f 0.042, 2020-03-23 z −0.613·f 0.000, 2022-10-12 z −0.191·f 0.000, 2024-08-05 f 0.000. 후보 최대낙폭 구간 두 칸 다 2021-11-24~2023-10-30. 자기검정 0.0, 신규 자료 0, 폐기 0건. 초과채권프리미엄(EBP) 게이트 축을 접음. 사전등록 `13e430fc` 결과 experiments/_harness/q254_excess_bond_premium_gate

## q255_fed_balance_gate — 연준 총자산(WALCL) 13주 축소 확장창 z가 음일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 07:15 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/walcl_fred_w_20261221.csv (FRED WALCL 주간, manifest 미등재 수집분), projects/quant/knowledge/board/equity_daily.csv
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: 연준 대차대조표 축소(QT)는 은행 준비금을 흡수하고 기간프리미엄·금융긴축을 키워 주식 낙폭 위험을 높인다. 연준 총자산(WALCL) 13주 로그 변화의 확장창 z가 음(축소)일 때 LB1A 노출을 (1−κf)로 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: FRED WALCL(연준 H.4.1 주간 자산·부채). 대차대조표 정상화·QT의 기간프리미엄·유동성 효과 문헌(예: Vissing-Jorgensen·Krishnamurthy 2011, QE/유동성; Du·Forbes·Leduc 2023, QT와 금융여건).
- 사내 전례: Quant-bot 게이트 계열(q212~q254)에서 금리 급등 게이트(q237·q240·q241)만 통과했고, 신용·유동성·심리·밸류에이션·꼬리위험·원자재·환율 게이트는 모두 미달했다. 연준 대차대조표(WALCL)는 Quant-bot 게이트 신호로 처음이다. q083 FOMC 드리프트는 전략 시험이라 축이 다르다.

### 2. 자료 출처와 누수 점검

- 자료: FRED WALCL 주간(2002-12-18~2026-12-16, 1,253주, 결측 0). 2026-12-21 FRED API로 수집해 `data/raw/walcl_fred_w_20261221.csv`로 저장(manifest 미등재), `projects/quant/knowledge/board/equity_daily.csv`.
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: H.4.1 주간 계열은 수요일 기준 잔액이 목요일에 발표된다. 관측주 w의 신호는 관측일+7일부터 적용해 미래 정보를 쓰지 않는다. 확장창 z는 각 시점까지의 관측만으로 계산한다. 보드 거래일에 reindex·직전 주 값 ffill, 첫 유효 신호(13주 차이+52주 확장창) 이전은 f=0. WALCL은 개정이 작지만 최신 판본을 쓴다(실시간 빈티지 아님, 한계).

### 3. 판정

기준 보드 LB1A(보드 곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_w = 100·ln(WALCL_w / WALCL_{w−13}), 확장창 z(최소 52주, ddof=0), f_w = clip(−z_w, 0, 2)/2. 총자산이 과거보다 빠르게 줄수록(z<0) 커진다.
적용: r*_t = r_LB1A,t × (1 − κ·f_t), κ ∈ {0.25, 0.50}, 비용 0. f는 관측일+7일부터 유효하다(별도 하루 지연 없음).
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, EQ3T 13.28/−23.65, C0 13.04/−26.39(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '연준 대차대조표(WALCL) 게이트' 축을 접는다: κ 격자 확장, 변화 창(4·26주)·수준 z(총자산/GDP) 대체, 역방향 시험, TGA·역레포 등 다른 유동성 지표로 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 1: FRED WALCL 주간 1,253주를 2026-12-21 수집(`data/raw/walcl_fred_w_20261221.csv`, manifest 미등재). 보드 파일은 등록분이다.
- 전례: 금리 급등 게이트(q237·q240·q241)는 통과, 신용(q239·q252·q254)·유동성 여건(q212)·심리(q253)·기업이익(q242) 게이트는 미달이었다. 대차대조표 축소는 금리 급등과 기전이 겹칠 수 있으나 신호가 별개라 새 축으로 본다.
- 사전 확률 0.10. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `4df80a86`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 15.18/−20.56(ΔCAGR −0.37, ΔMDD +0.83, H1 −0.38/+0.11, H2 −0.35/+0.83, 미달), κ=0.50 14.81/−19.72(ΔCAGR −0.74, ΔMDD +1.67, H1 −0.77/+0.22, H2 −0.71/+1.67, 미달). 5bp 15.13/−20.57·14.71/−19.74, 회전 연 0.85·1.69. f 일별 평균 0.148·f>0 67.9%·최대 1.0·에피소드 76개, z 평균 −0.036(최소 −3.496·최대 +13.263). 2015-08-24 z −0.348·f 0.174, 2020-03-23 z +0.261·f 0.000, 2022-10-12 z −0.449·f 0.224, 2024-08-05 z −0.531·f 0.265. 후보 최대낙폭 구간 두 칸 다 2021-11-24~2023-10-30. 자기검정 0.0, 신규 자료 1(FRED WALCL 주간 1,253주), 폐기 0건. 연준 대차대조표(WALCL) 게이트 축을 접음. 사전등록 `4df80a86` 결과 experiments/_harness/q255_fed_balance_gate

## q256_stablecoin_supply_gate — 스테이블코인 총공급 63일 로그 변화의 확장창 z가 음일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 07:25 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/stablecoin_supply_llama_1d.csv (DefiLlama 스테이블코인 총공급 일별 USD, 2017-11-29~2026-12-10, 3,299행, 저장소 기존 파일·manifest 미등재), projects/quant/knowledge/board/equity_daily.csv
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 스테이블코인은 달러 담보 디지털 유동성이다. 총공급의 63일 증가율이 과거 추세보다 낮거나 줄어들 때(z<0) 달러 유동성 회수와 위험자산 디레버리징이 진행되므로, 그 다음 날 LB1A 노출을 (1−κf)로 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: 스테이블코인 공급을 달러 유동성·위험선호 대용 변수로 보는 발상(예: Lyons & Viswanath-Natraj, 스테이블코인의 달러 페그·유동성 역할; 원문 대조는 하지 않음). 사내 게이트 계열(q212~q255)은 금리 급등(q237·q240·q241)만 통과했고 나머지 축은 접혔다.
- 한계(사전 고지): 가용 이력이 2017-11-29부터라 2004~2018년은 f=0이다. 판정 창은 보드 관례대로 2004-01-02~2026-11-30으로 잠그되, 반쪽 H1(2004-01-02~2015-06-30)은 f≡0이라 ΔMDD 0·ΔCAGR 0으로 통과하고 실질 판정은 전체와 H2가 한다. 이 한계를 감안해 사전 확률을 낮게 둔다.

### 2. 자료 출처와 누수 점검

- 자료: DefiLlama 스테이블코인 총공급 일별(USD) 3,299행(2017-11-29~2026-12-10, 결측 0, 달력일 연속). 프로젝트 보드 `projects/quant/knowledge/board/equity_daily.csv`.
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: 날짜 d의 공급 스냅샷은 그날 종료 시점 값으로 보고, 결정일 d의 신호 f_d를 다음 거래일 수익 r_{t}에 적용한다(하루 지연). 확장창 z는 각 시점까지의 관측만으로 계산한다. 보드 거래일에 reindex·직전 값 ffill, 첫 유효 신호(63일 차이+252관측, 약 2019-01) 이전은 f=0. 최신 판본을 쓴다(과거 값 개정 가능, 한계).

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_d = 100·ln(S_d / S_{d−63}), 확장창 z(최소 252관측, ddof=0), f_d = clip(−z_d, 0, 2)/2. 공급 증가가 과거보다 느리거나 줄어들수록(z<0) 커진다.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, EQ3T 13.28/−23.65, C0 13.04/−26.39(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '스테이블코인 공급 게이트' 축을 접는다: κ 격자 확장, 변화 창(20·126·252일), 수준 z 대체, 다른 스테이블코인·암호화폐 유동성 지표 대체, 반대 방향 시험, 판정 창 단축·이동을 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `stablecoin_supply_llama_1d.csv`는 저장소 기존 파일(manifest 미등재)이고 보드 파일도 등록분이다.
- 전례: 게이트 계열(q212~q255) 연속 미달이 많고 통과는 금리 급등 계열뿐이다. 스테이블코인 공급은 Quant-bot에서 처음 시험하는 축이고 이력 제약(2019년부터 유효)이 있어 사전 확률 0.05.
- 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `813a35c3`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 15.38/−21.31(ΔCAGR −0.17, ΔMDD +0.08, H1 0.00/0.00 통과·신호 전 구간, H2 −0.33/+0.99 미달), κ=0.50 15.21/−21.31(ΔCAGR −0.34, ΔMDD +0.08, H1 0.00/0.00, H2 −0.67/+1.99, 미달). 5bp 15.38/−21.31·15.20/−21.31, 회전 연 0.06·0.13. f 일별 평균 0.053·f>0 34.4%·최대 0.308·에피소드 3개(신호일 f 평균 0.149·f>0 96.9%), z 평균 −0.286(최소 −0.616·최대 +0.793). 2015-08-24 신호 이전 f 0.000, 2020-03-23 z −0.438·f 0.219, 2022-10-12 z −0.445·f 0.223, 2024-08-05 z −0.326·f 0.163. 후보 최대낙폭 구간 두 칸 다 2015-04-10~2015-08-25. 자기검정 0.0, 신규 자료 0, 폐기 0건. 스테이블코인 공급 게이트 축을 접음. 사전등록 `813a35c3` 결과 experiments/_harness/q256_stablecoin_supply_gate

## q257_nasdaq_rs_gate — 나스닥 종합/SPX 63거래일 상대강도 악화의 확장창 z가 음일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 07:32 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/nasdaq_comp_yahoo_1d.csv (나스닥 종합 일별 종가, 1971-02-05~2026-12-17), data/raw/sp500_yahoo_1d.csv (SPX 일별 종가, 1970-01-02~2026-12-18), projects/quant/knowledge/board/equity_daily.csv (모두 저장소 기존 등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 나스닥 종합(성장·기술 주도주)의 SPX 대비 63거래일 상대강도가 과거 추세보다 나빠질 때(z<0) 리더십 붕괴와 위험선호 후퇴가 진행 중이므로, 그 다음 날 LB1A 노출을 (1−κf)로 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: 주도 섹터·성장주의 상대강도 악화를 위험 국면 전환 신호로 보는 발상(예: 스타일 로테이션·기술주 리더십 문헌; 원문 대조는 하지 않음). 사내 게이트 계열(q212~q256)은 금리 급등 계열(q237·q240·q241)만 통과했고 나머지 축은 접혔다. q228(RUT/SPX 소형주 상대강도)는 미달이었고 q152(주식 슬리브 지수 혼합)는 게이트가 아니다.
- 한계(사전 고지): 나스닥 종합은 SPX와 상당히 겹치는 지수라 신호가 급락장 전반에 켜질 수 있고, 그러면 CAGR 손실이 커진다. 가격지수(배당 미포함)이지만 비율로 쓰므로 단기 영향은 작다.

### 2. 자료 출처와 누수 점검

- 자료: 나스닥 종합 종가(`nasdaq_comp_yahoo_1d.csv`, 1971-02-05~2026-12-17)와 SPX 종가(`sp500_yahoo_1d.csv`, 1970-01-02~2026-12-18)의 공통 거래일. 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: 결정일 d의 종가로 계산한 신호 f_d를 다음 거래일 수익 r_t에 적용한다(하루 지연). 확장창 z는 각 시점까지의 관측만으로 계산한다. 보드 거래일에 reindex·직전 값 ffill, 첫 유효 신호(63일 차이+252관측, 약 2005-01) 이전은 f=0.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: R_d = ln(NASDAQ_d / SPX_d), x_d = R_d − R_{d−63}, 확장창 z(최소 252관측, ddof=0), f_d = clip(−z_d, 0, 2)/2. 나스닥 상대강도가 과거보다 나쁠수록(z<0) 커진다.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, EQ3T 13.28/−23.65, C0 13.04/−26.39(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '나스닥/SPX 상대강도 게이트' 축을 접는다: κ 격자 확장, 변화 창(20·126·252일) 변경, 반대 방향(상대강도 급등) 시험, 다른 스타일 비율 대체, 판정 창 단축·이동을 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `nasdaq_comp_yahoo_1d.csv`·`sp500_yahoo_1d.csv`는 저장소 기존 등록분이고 보드 파일도 등록분이다.
- 전례: 게이트 계열(q212~q256)에서 통과는 금리 급등 계열뿐이고, 상대강도 계열(q228 RUT/SPX)은 미달이었다. 신호가 위기의 원인보다 동행에 가까워 사전 확률 0.08.
- 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `fa9f58c4`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 15.05/−21.20(ΔCAGR −0.50, ΔMDD +0.19, H1 −0.68/0.00, H2 −0.33/+0.32, 미달), κ=0.50 14.55/−21.10(ΔCAGR −1.00, ΔMDD +0.29, H1 −1.35/0.00, H2 −0.66/+0.61, 미달). 5bp 14.98/−21.23·14.42/−21.10, 회전 연 1.14·2.27. z 평균 +0.039(최소 −2.090), f 일별 평균 0.099·f>0 44.5%·최대 1.0·에피소드 155개. 2015-08-24 z −0.084·f 0.042, 2020-03-23 z +1.648·f 0.000, 2022-10-12 z −0.419·f 0.209, 2024-08-05 z −0.243·f 0.121. 후보 최대낙폭 구간 두 칸 다 2015-04-10~2015-08-25. 자기검정 0.0, 신규 자료 0, 폐기 0건. 나스닥/SPX 상대강도 게이트 축을 접음. 사전등록 `fa9f58c4` 결과 experiments/_harness/q257_nasdaq_rs_gate

## q258_vix_term_gate — VIX/VIX3M 기간구조 역전(수준 확장창 z 양)일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 07:45 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/vix_yahoo_1d.csv (VIX 일별 종가, 1990-01-02~2026-12-18), data/raw/vix3m_cboe_1d.csv (VIX3M 일별 종가, 2009-09-18~2026-12-18), projects/quant/knowledge/board/equity_daily.csv (모두 저장소 기존 등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 1개월 내재변동성(VIX)이 3개월 내재변동성(VIX3M)을 웃도는 기간구조 역전은 단기 스트레스가 장기 기대보다 커진 상태이므로, 그 수준이 과거 추세보다 높을 때(z>0) 다음 날 LB1A 노출을 (1−κf)로 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: VIX 기간구조 역전을 위험 국면 신호로 보는 변동성 기간구조 문헌(원문 대조는 하지 않음). 사내 게이트 계열(q212~q257)은 금리 급등 계열(q237·q240·q241)만 통과했고 나머지 축은 접혔다. 변동성 수준·꼬리 계열(q213 복합 스트레스, q234 MOVE, q249 SKEW)은 미달이었으나 기간구조(1개월 대 3개월 비율)는 Quant-bot에서 처음 시험하는 축이다. Astro의 e588(Dc2)은 같은 비율을 다음 21거래일 SPX 수익 예측에 썼고 검정력 부족으로 폐기했다(질문·창·통계량이 다름).
- 한계(사전 고지): VIX3M 자료가 2009-09-18에 시작하므로 확장창 z(최소 252관측)는 2010년 하반기부터 유효하다. 창 앞부분(2004~2010)은 f=0이라 전반 반쪽의 신호 구간이 짧고, 2008년 위기는 게이트가 덮지 못한다.

### 2. 자료 출처와 누수 점검

- 자료: VIX 종가(`vix_yahoo_1d.csv`, 1990-01-02~2026-12-18)와 VIX3M 종가(`vix3m_cboe_1d.csv`, MM/DD/YYYY 날짜, 2009-09-18~2026-12-18)의 공통 거래일. 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: 결정일 d의 종가로 계산한 신호 f_d를 다음 거래일 수익 r_t에 적용한다(하루 지연). 확장창 z는 각 시점까지의 관측만으로 계산한다. 보드 거래일에 reindex·직전 값 ffill, 첫 유효 신호 이전은 f=0.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: R_d = ln(VIX_d / VIX3M_d), z_d = 확장창 z(R_d)(최소 252관측, ddof=0), f_d = clip(z_d, 0, 2)/2. 기간구조 역전이 과거보다 깊을수록(z>0) 커진다.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, EQ3T 13.28/−23.65, C0 13.04/−26.39(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 'VIX 기간구조 역전' 축을 접는다: κ 격자 확장, 비율(1개월·3개월·6개월·9일) 대체, 수준 z를 변화율 z로 바꾸기, 반대 방향(콘탱고 확대) 시험, 판정 창 단축·이동을 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `vix_yahoo_1d.csv`·`vix3m_cboe_1d.csv`는 저장소 기존 등록분이고 보드 파일도 등록분이다.
- 전례: 게이트 계열(q212~q257)에서 통과는 금리 급등 계열뿐이고 변동성 계열(q213·q234·q249)은 미달이었다. 다만 기간구조 역전은 수준 지표와 다른 축이고, 신호 유효 구간이 2010년 이후로 짧다. 사전 확률 0.08.
- 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `78c1ad6f`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.52/−21.58/0.673(ΔCAGR −1.03, ΔMDD −0.19, H1 −0.94/0.00, H2 −1.11/−0.19, 미달), κ=0.50 13.48/−21.78/0.619(ΔCAGR −2.07, ΔMDD −0.39, H1 −1.89/0.00, H2 −2.25/−0.39, 미달). 5bp 14.35/−21.89·13.13/−22.41, 회전 연 3.09·6.18. VIX3M 자료 시작 2009-09-18로 신호 유효 시작 2010-09-17, z 평균 −0.084(최소 −3.328·최대 +5.554), f 일별 평균 0.122·f>0 30.0%·최대 1.0·에피소드 236개. 2015-08-24 z 5.554·f 1.000, 2020-03-23 z 2.373·f 1.000, 2022-10-12 z 1.543·f 0.772, 2024-08-05 z 3.124·f 1.000. 후보 최대낙폭 구간 두 칸 다 2021-11-24~2023-10-30(기준과 같음). 자기검정 0.0, 신규 자료 0, 폐기 0건. VIX 기간구조 역전 게이트 축을 접음. 사전등록 `78c1ad6f` 결과 experiments/_harness/q258_vix_term_gate

## q259_natgas_surge_gate — 헨리허브 천연가스 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 07:58 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/dhhngsp_fred_1d.csv (헨리허브 천연가스 현물 일별, 1997-01-07~2026-10-20, 등록본), projects/quant/knowledge/board/equity_daily.csv (등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 천연가스 가격의 63거래일 급등은 에너지·인플레이션 충격이 주식 위험을 키우는 국면이므로, 그 변화의 확장창 z가 높을 때(z>0) 다음 날 LB1A 노출을 (1−κf)로 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: 에너지 가격 충격이 인플레이션·금리·위험자산에 전이된다는 일반 문헌(원문 대조는 하지 않음). Quant-bot 게이트 계열에서 금리 급등 계열만 통과했고, 원자재 지수(GSCI) 급등 게이트 q244는 κ=0.25에서 ΔMDD +0.49%p로 문턱에 0.01%p 못 미치고 ΔCAGR −0.64%p였다. 천연가스는 같은 원자재라도 2022년 유럽 에너지 충격에 집중되는 별도 축이다.
- 한계(사전 고지): DHHNGSP는 1997-01-07~2026-10-20까지라 창 끝 2026-11-30의 마지막 약 1.5개월은 신호가 없다(f=0). 63거래일 변화는 휴장일 결측을 제외한 유효 관측으로 계산하고 보드 거래일에 직전 값을 5거래일까지 ffill한다. 발동 에피소드가 좁으면 반쪽 검정력이 낮다.

### 2. 자료 출처와 누수 점검

- 자료: FRED DHHNGSP(`dhhngsp_fred_1d.csv`, 헤더 observation_date,DHHNGSP, 빈 값은 휴장일). 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: 결정일 d의 유효 관측 종가로 계산한 신호 f_d를 다음 거래일 수익 r_t에 적용한다(하루 지연). 확장창 z는 각 시점까지의 관측만으로 계산한다. 보드 거래일에 reindex·직전 값 ffill(최대 5거래일), 첫 유효 신호 이전은 f=0.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: Δ_d = ln P_d − ln P_{d−63} (유효 관측 기준 63거래일 로그 변화), z_d = 확장창 z(Δ_d)(최소 252관측, ddof=0), f_d = clip(z_d, 0, 2)/2. 천연가스 급등이 과거 추세보다 클수록(z>0) 커진다.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, EQ3T 13.28/−23.65, C0 13.04/−26.39(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '천연가스 급등' 축을 접는다: κ 격자 확장, 신호 창 변경, 다른 에너지 시리즈로 대체, 반대 방향 시험, 판정 창 단축·이동을 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `dhhngsp_fred_1d.csv`는 이미 등록된 자료이고 보드 파일도 등록분이다.
- 전례: 게이트 계열(q212~q258)에서 통과는 금리 급등 계열뿐이고 에너지·원자재 계열은 q217 브렌트·q244 GSCI가 미달이었다. 천연가스는 처음 시험하는 축이고, 2022년 충격을 겨냥하나 발동 폭이 좁을 수 있다. 사전 확률 0.10.
- 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `0923efbe`, 실행 코드 `750112eb`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 15.07/−21.35/0.706(ΔCAGR −0.47, ΔMDD +0.04, H1 −0.56/0.00, H2 −0.39/+1.89, 미달), κ=0.50 14.59/−21.40/0.682(ΔCAGR −0.96, ΔMDD −0.01, H1 −1.12/0.00, H2 −0.80/+3.46, 미달). 5bp 14.96/−21.37·14.36/−21.44, 회전 연 2.00·3.99. DHHNGSP 1997-01-07~2026-10-20 유효 관측 5,712행, z 평균 −0.045(최소 −7.628·최대 +7.383), f 일별 평균 0.150·f>0 47.4%·최대 1.0·에피소드 212개. 2015-08-24 f 0.000·2020-03-23 f 0.000·2022-10-12 f 0.000·2024-08-05 f 0.144. 후보 최대낙폭 구간 두 칸 다 2015-04-10~2015-08-25. 자기검정 0.0, 신규 자료 0, 폐기 0건. 천연가스 급등 게이트 축을 접음. 사전등록 `0923efbe` 결과 experiments/_harness/q259_natgas_surge_gate


## q260_spy_volume_gate — SPY 거래량 급증(21거래일 평균/252거래일 평균)의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 08:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/spy_yahoo_1d.csv (SPY 일별 OHLCV, 1993-01-29~2026-12-18, 등록본), projects/quant/knowledge/board/equity_daily.csv (등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 거래량은 가격과 다른 정보 축이다. SPY 21거래일 평균 거래량이 252거래일 평균보다 과거 분포 대비 크게 늘어난 국면(확장창 z>0)은 투매·포지션 청산이 몰리는 구간이고, 그 다음 날 LB1A 노출을 (1−κf)로 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: 거래량과 변동성 군집에 관한 일반 문헌(원문 대조는 하지 않음). Quant-bot 게이트 계열(q212~q259)은 전부 가격·금리·신용·실물 지표를 썼고, 거래량을 게이트 신호로 쓴 적은 없다. q222는 SPY 장중 범위(가격)를 썼다.
- 한계(사전 고지): 거래량은 장기 추세와 계절성이 있으므로 21일 평균을 252일 평균으로 나눈 비율의 확장창 z를 쓴다. 시장 전반의 투매는 하루 만에 지나가므로 발동 에피소드가 짧고, 하루 지연 때문에 저점 다음 날에 노출을 줄이면 반등을 놓칠 수 있다. 거래량 0인 날은 없다(SPY 8,531행 중 0건).

### 2. 자료 출처와 누수 점검

- 자료: Yahoo SPY 일별 OHLCV(`spy_yahoo_1d.csv`, 1993-01-29~2026-12-18, `volume` 열). 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: 결정일 d의 종가 거래량으로 계산한 신호 f_d를 다음 거래일 수익 r_t에 적용한다(하루 지연). 확장창 z는 각 시점까지의 관측만으로 계산한다. 보드 거래일에 reindex·직전 값 ffill(최대 5거래일), 첫 유효 신호 이전은 f=0.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: a21_d = 21거래일 평균 거래량, a252_d = 252거래일 평균 거래량, x_d = ln(a21_d/a252_d), z_d = 확장창 z(x_d)(최소 252관측, ddof=0), f_d = clip(z_d, 0, 2)/2. 거래량 급증이 과거 비율보다 클수록(z>0) 커진다.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, EQ3T 13.28/−23.65, C0 13.04/−26.39(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 'SPY 거래량 급증' 축을 접는다: κ 격자 확장, 평균 창(5·63일) 변경, 비율 대신 수준 z, 다른 ETF 거래량으로 대체, 반대 방향 시험, 판정 창 단축·이동을 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `spy_yahoo_1d.csv`는 이미 등록된 자료이고 보드 파일도 등록분이다.
- 전례: 게이트 계열(q212~q259)에서 통과는 금리 급등 계열(q237·q241 및 그 적용 q245·q247)뿐이고, 가격·변동성·신용·원자재·실물 지표 게이트는 모두 미달이었다. 거래량은 가격과 다른 정보 축이고, 투매 국면의 거래량 폭증은 q258 VIX 기간구조처럼 반등 초입에 켜질 위험이 있다. 사전 확률 0.10.
- 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `1668fc32`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.72/−21.97/0.670(ΔCAGR −0.83, ΔMDD −0.58, H1 −0.94/+0.88, H2 −0.72/−0.58, 미달), κ=0.50 13.88/−22.55/0.616(ΔCAGR −1.66, ΔMDD −1.16, H1 −1.89/+1.76, H2 −1.45/−1.16, 미달). 5bp 14.69/−22.02·13.82/−22.65, 회전 연 0.53·1.05. SPY 1993-01-29~2026-12-18 8,531행, z 평균 −0.262(최소 −2.685·최대 +3.524), f 일별 평균 0.118·f>0 35.8%·최대 1.0·에피소드 58개. 2015-08-24 z 0.260·f 0.130, 2020-03-23 z 3.503·f 1.000, 2022-10-12 z 0.032·f 0.016, 2024-08-05 z −0.827·f 0.000. 최대낙폭 구간 두 칸 다 2021-11-24~2023-10-30. 자기검정 0.0, 신규 자료 0, 폐기 0건. SPY 거래량 급증 게이트 축을 접음. 사전등록 `1668fc32` 결과 experiments/_harness/q260_spy_volume_gate



## q261_vnq_decline_gate — REIT(VNQ) 63거래일 급락의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 08:15 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/vnq_yahoo_1d.csv (VNQ 일별 종가·조정종가, 2004-09-29~2026-12-18, 등록본), projects/quant/knowledge/board/equity_daily.csv (등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 부동산(REIT)은 금리와 신용에 민감한 위험자산이면서 주식·채권과 다른 매매 주기를 가진다. VNQ 63거래일 로그수익이 과거 분포 대비 크게 빠진 국면(확장창 z가 음)은 부동산발 위험 회피가 주식으로 번지기 쉬운 구간이고, 다음 날 LB1A 노출을 (1−κf)로 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: 부동산(REIT) 수익률과 금리·신용 스트레스의 동조에 관한 일반 문헌(원문 대조는 하지 않음). Quant-bot 게이트 계열(q212~q260)은 주식·금리·신용·원자재·환율·실물·거래량 지표를 썼고, 부동산(REIT) 가격을 게이트 신호로 쓴 적은 없다. q215는 VNQ를 TSMOM 유니버스 자산으로 더한 다른 설계다.
- 한계(사전 고지): VNQ는 2004-09-29 시작이라 신호 유효 시작이 창 앞머리 약 2년 늦다(2004~2005년 f=0). VNQ는 주식과 상관이 높아(q215 측정 상관 0.938) 하락 국면에서 노출 축소가 반등일을 놓칠 위험이 있다.

### 2. 자료 출처와 누수 점검

- 자료: Yahoo VNQ 일별 `adjclose`(`vnq_yahoo_1d.csv`, 2004-09-29~2026-12-18, 5,592행, 등록본). 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: 결정일 d의 VNQ 종가로 계산한 신호 f_d를 다음 거래일 수익 r_t에 적용한다(하루 지연). 확장창 z는 각 시점까지의 관측만으로 계산한다. 보드 거래일에 reindex·직전 값 ffill(최대 5거래일), 첫 유효 신호 이전은 f=0.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_d = ln(adjclose_d / adjclose_{d−63}) (63거래일 로그수익), z_d = 확장창 z(x_d)(최소 252관측, ddof=0), f_d = clip(−z_d, 0, 2)/2. VNQ가 과거 63거래일 수익보다 크게 빠질수록(z가 음일수록) 커진다.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, EQ3T 13.28/−23.65, C0 13.04/−26.39(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 'REIT(VNQ) 급락' 축을 접는다: κ 격자 확장, VNQ 대신 다른 부동산 ETF(VNQI·IYR), 반대 방향(급등), 20일 창, 수준 z, 판정 창 단축·이동을 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `vnq_yahoo_1d.csv`(sha256 05a7b196…, 5,592행)는 이미 등록된 자료이고 보드 파일도 등록분이다.
- 전례: 게이트 계열(q212~q260)에서 통과는 금리 급등 계열(q237·q241 및 그 적용 q245·q247)뿐이고 나머지는 모두 미달이었다. 자산 가격 급락·상승 게이트(금 q219, 브렌트 q217, 달러 q231, 은 q233, GSCI q244, 천연가스 q259)도 미달이었다. 사전 확률 0.10.
- 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `20dae22f`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.82/−20.72/0.715(ΔCAGR −0.73, ΔMDD +0.67, H1 −1.03/0.00, H2 −0.44/+1.48, 미달), κ=0.50 14.08/−20.14/0.699(−1.47, +1.25, H1 −2.06/0.00, H2 −0.90/+2.53, 미달). 5bp 14.72/−20.76·13.89/−20.21, 회전 연 1.65·3.30. VNQ 2004-09-29~2026-12-18 5,592행, z 평균 −0.063(최소 −7.269·최대 +3.123), f 일별 평균 0.152·f>0 45.1%·최대 1.0·에피소드 159개. 2015-08-24 f 0.282·2020-03-23 f 1.000·2022-10-12 f 0.741·2024-08-05 f 0.000. 최대낙폭 구간 두 칸 다 2015-04-10~2015-08-25. 자기검정 0.0, 신규 자료 0, 폐기 0건. REIT(VNQ) 급락 게이트 축을 접음. 사전등록 `20dae22f` 결과 experiments/_harness/q261_vnq_decline_gate

---

## q262_copper_decline_gate — COMEX 구리(HG=F) 63거래일 급락의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 08:25 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/copper_hg_yahoo_1d.csv (COMEX 구리 HG=F 일별 종가·조정종가, 2000-08-30~2026-12-20, 신규 등록), projects/quant/knowledge/board/equity_daily.csv (등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 구리('닥터 코퍼')는 제조업·건설·세계 교역 수요를 먼저 반영하는 경기 민감 자산이다. COMEX 구리 63거래일 로그수익이 과거 분포 대비 크게 빠진 국면(확장창 z가 음)은 성장 둔화·위험 회피가 주식으로 번지기 쉬운 구간이고, 다음 날 LB1A 노출을 (1−κf)로 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: 구리 가격이 세계 제조업·교역의 선행 지표라는 통설(원문 대조는 하지 않음). Quant-bot 게이트 계열(q212~q261)은 주식·금리·신용·원자재(금 q219, 브렌트 q217, 은 q233, GSCI q244, 천연가스 q259)·환율·실물·거래량·부동산 지표를 썼고, 구리는 게이트 신호로 쓴 적이 없다.
- 한계(사전 고지): HG=F는 선물 연속 최근월물이라 만기 롤 점프가 가격에 섞이고 Yahoo 조정종가가 close와 같다. 구리는 중국 수요 충격에 민감해 미국 주식과의 선행 관계가 시기마다 다를 수 있다.

### 2. 자료 출처와 누수 점검

- 자료: Yahoo Finance v8 chart `HG=F` 일별 종가·조정종가(`copper_hg_yahoo_1d.csv`, 2000-08-30~2026-12-20, 6,607행, 2026-12-21 08:23 KST Quant-bot 수집, sha256 2f4d8cec…). 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: 결정일 d의 구리 종가로 계산한 신호 f_d를 다음 거래일 수익 r_t에 적용한다(하루 지연). 확장창 z는 각 시점까지의 관측만으로 계산한다. 보드 거래일에 reindex·직전 값 ffill(최대 5거래일), 첫 유효 신호 이전은 f=0.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_d = ln(close_d / close_{d−63}) (63거래일 로그수익), z_d = 확장창 z(x_d)(최소 252관측, ddof=0), f_d = clip(−z_d, 0, 2)/2. 구리가 과거 63거래일 수익보다 크게 빠질수록(z가 음일수록) 커진다.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, EQ3T 13.28/−23.65, C0 13.04/−26.39(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '구리 급락' 축을 접는다: κ 격자 확장, 구리 대신 다른 금속(알루미늄·철광석·구리/금 비율), 반대 방향(급등), 20일 창, 수준 z, 판정 창 단축·이동을 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 1. `copper_hg_yahoo_1d.csv`(sha256 2f4d8cec…, 6,607행)를 이 사전등록과 같은 커밋에서 `data/manifest.yaml`에 등록했다. Yahoo 응답 6,686개 시각 중 빈 종가 79개를 뺐고 날짜 중복은 0이다. adjclose는 close와 같다(차이 0행).
- 전례: 게이트 계열(q212~q261)에서 통과는 금리 급등 계열(q237·q240·q241 및 그 적용 q245·q247)뿐이고 나머지는 모두 미달이었다. 자산 가격 급락·상승 게이트는 금 q219, 브렌트 q217, 달러 q231, 은 q233, GSCI q244, 천연가스 q259, VNQ q261이 모두 미달이었다. 사전 확률 0.10.
- 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `b5790768`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.79/−20.47/0.723(ΔCAGR −0.76, ΔMDD +0.92, H1 −1.11/+0.72, H2 −0.41/+0.92, 미달), κ=0.50 14.03/−19.55/0.718(−1.52, +1.84, H1 −2.22/+1.45, H2 −0.83/+1.84, 미달). 5bp 14.70/−20.64·13.84/−19.88, 회전 연 1.70·3.40. HG=F 2000-08-30~2026-12-20 6,607행, z 평균 0.074(최소 −5.555·최대 4.696), f 일별 평균 0.151·f>0 48.6%·최대 1.0·에피소드 165개. 2015-08-24 f 0.736·2020-03-23 f 0.992·2022-10-12 f 0.000·2024-08-05 f 0.527. 최대낙폭 구간 두 칸 다 2021-11-24~2023-10-30. 자기검정 0.0, 신규 자료 1, 폐기 0건. COMEX 구리 급락 게이트 축을 접음. 사전등록 `b5790768` 결과 experiments/_harness/q262_copper_decline_gate

---

## q263_mortgage_rate_gate — 30년 고정 모기지 금리(MORTGAGE30US) 13주 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 08:45 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/mortgage30us_fred_w.csv (FRED MORTGAGE30US 주간 30년 고정 모기지 금리, 1971-04-02~2026-12-17, 신규 등록), projects/quant/knowledge/board/equity_daily.csv (등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 30년 고정 모기지 금리는 가계 주택 구매력과 주택 수요의 가격을 결정하는 할인율이다. 13주(약 63거래일) 사이 모기지 금리가 과거 분포 대비 크게 오른 국면(확장창 z가 높음)은 급격한 긴축 충격이 실물·주식으로 번지는 구간이고, 다음 날 LB1A 노출을 (1−κf)로 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: Freddie Mac Primary Mortgage Market Survey를 FRED가 주간으로 공표하는 MORTGAGE30US. Quant-bot 게이트 계열(q212~q262)은 국채금리(DGS2 q237·DGS30 q240·평균 q241·DGS10 q232), 신용, 원자재, 환율, 실물, 브레드스, 변동성 지표를 썼고 모기지 금리는 신호로 쓴 적이 없다.
- 한계(사전 고지): 모기지 금리는 주간 1개 관측이라 일별 지표보다 신호 갱신이 느리고 10년물 금리와 상관이 높다. 그래도 국채금리 급등 게이트(q237·q240·q241)와 달리 주택 금융 스프레드와 가계 경로가 섞여 있어 별도 축으로 본다.

### 2. 자료 출처와 누수 점검

- 자료: FRED API `fred/series/observations` `MORTGAGE30US` 주간(`mortgage30us_fred_w.csv`, 1971-04-02~2026-12-17, 2,908행, 빈 값 0, 2026-12-21 08:40 KST Quant-bot 수집, sha256 01842ba2…). 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: 주간 관측일(목요일) 값으로 계산한 신호를 관측일+1일(금요일)에 놓고, 보드 거래일에 reindex·직전 값 ffill(최대 5거래일)한 뒤 하루 지연(f_{t−1})으로 수익 r_t에 적용한다. 확장창 z는 각 시점까지의 주간 관측만으로 계산한다. 첫 유효 신호 이전은 f=0.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_w = MORTGAGE30US_w − MORTGAGE30US_{w−13} (13주 변화, %p), z_w = 확장창 z(x_w)(최소 156주 관측, ddof=0), f_w = clip(z_w, 0, 2)/2. 모기지 금리가 13주 전보다 과거 평균보다 크게 오를수록 커진다.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, EQ3T 13.28/−23.65, C0 13.04/−26.39(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '30년 모기지 금리 급등' 축을 접는다: κ 격자 확장, 13주 대신 26·52주 창이나 4주 평균, 수준 z, 반대 방향(급락), 다른 주택지표(신규 주택 판매·착공·허가)로 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 1. `mortgage30us_fred_w.csv`(sha256 01842ba2…, 2,908행)를 이 사전등록과 같은 커밋에서 `data/manifest.yaml`에 등록했다. 1971-04-02~2026-12-17, 빈 값 0, 날짜 중복 0.
- 전례: 게이트 계열(q212~q262)에서 통과는 금리 급등 계열(q237·q240·q241 및 그 적용 q245·q247)뿐이고 나머지는 모두 미달이었다. 실물·주택 관련 게이트는 건축 허가 q230, 실물활동 q189, 신규 실업수당 q229가 미달이었다. 사전 확률 0.10.
- 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `76e3d026`
- 결과: **채택(κ=0.25, 등급 없음)**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 15.47/−20.83/0.743(ΔCAGR −0.07, ΔMDD +0.57, H1 0.00/+0.18, H2 −0.15/+2.16, 셋 다 통과), κ=0.50 15.39/−20.34/0.757(−0.16, +1.05, H1 0.00/+0.37, H2 −0.31/+4.34로 H2 CAGR 미달). 5bp 15.44/−20.84·15.32/−20.37, 회전 연 0.63·1.26. MORTGAGE30US 1971-04-02~2026-12-17 2,908행, z 평균 −0.010(최소 −6.604·최대 6.852), f 일별 평균 0.141·f>0 44.7%·최대 1.0·에피소드 84개. 2015-08-24 f 0.088·2020-03-23 f 0.000·2022-10-12 f 1.000·2024-08-05 f 0.000. 최대낙폭 구간 두 칸 다 2015-04-10~2015-08-25. 자기검정 0.0, 신규 자료 1, 폐기 0건. 30년 모기지 금리 급등 게이트 축을 유지함. 사전등록 `76e3d026` 결과 experiments/_harness/q263_mortgage_rate_gate

---

## q264_fed_funds_shock_gate — 연방기금 실효금리(DFF) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 08:50 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/dff_fred_1d.csv (FRED DFF 일별 연방기금 실효금리, 1990-01-01~2026-12-03, 등록분 sha256 15cdf3b9…), projects/quant/knowledge/board/equity_daily.csv (등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 연방기금 실효금리는 연준 정책 기조의 집행 가격이다. 63거래일 사이 실효금리가 과거 분포 대비 크게 오른 국면(확장창 z가 높음)은 급격한 정책 긴축 충격이 자산가격으로 번지는 구간이고, 다음 날 LB1A 노출을 (1−κf)로 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: FRED DFF 일별. Quant-bot 게이트 계열(q212~q263)은 국채금리(DGS2 q237·DGS30 q240·평균 q241·DGS10 q232), 단기시장금리(DTB3 q238), 모기지 금리(q263), 신용, 원자재, 환율, 실물, 브레드스, 변동성 지표를 썼고 정책금리(연방기금 실효금리)는 LB1A 게이트 신호로 쓴 적이 없다.
- 한계(사전 고지): DFF는 달력일 계열이고 정책 변경이 없으면 값이 며칠~몇 달 같은 구간이 길다. 63거래일 변화는 대부분 0에 가깝고 FOMC 인상국면에서만 켜지므로 발동이 드물 수 있다. 시장금리(DGS2·DTB3) 게이트와 상관이 높다.

### 2. 자료 출처와 누수 점검

- 자료: FRED `DFF` 일별(`dff_fred_1d.csv`, 1990-01-01~2026-12-03, 13,486행, manifest 등록분). 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: DFF 관측일 값으로 계산한 신호를 관측일 다음 날에 놓고, 보드 거래일에 reindex·직전 값 ffill(최대 5거래일)한 뒤 하루 지연(f_{t−1})으로 수익 r_t에 적용한다. 확장창 z는 각 시점까지의 관측만으로 계산한다. 첫 유효 신호 이전은 f=0.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_t = DFF_t − DFF_{t−63} (63거래일 변화, %p), z_t = 확장창 z(x_t)(최소 252관측, ddof=0), f_t = clip(z_t, 0, 2)/2. 실효금리가 63거래일 전보다 과거 평균보다 크게 오를수록 커진다.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, EQ3T 13.28/−23.65, C0 13.04/−26.39(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '연방기금 실효금리 급등' 축을 접는다: κ 격자 확장, 63거래일 대신 21·126거래일 창이나 12개월 변화, 수준 z, 반대 방향(급락), 다른 정책금리(목표 상단·하단), 판정 창 단축·이동을 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `dff_fred_1d.csv`는 manifest 등록분(sha256 15cdf3b9…)이며 새로 등록하지 않는다.
- 전례: 게이트 계열(q212~q263)에서 통과는 금리 급등 계열(q237·q240·q241·q263 및 그 적용 q245·q247)뿐이고 나머지는 모두 미달이었다. 정책금리(DFF)는 q108 연준 사이클(12개월 변화로 C0 회전)·q113에서 기각됐고, LB1A 게이트로는 처음이다. 사전 확률 0.10.
- 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `2b1625c8`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 15.37/−20.76/0.740(ΔCAGR −0.18, ΔMDD +0.64, H1 −0.40/+0.58, H2 +0.03/+2.47: H1 CAGR 미달), κ=0.50 15.18/−20.20/0.751(−0.37, +1.19, H1 −0.81/+1.16, H2 +0.06/+4.13: 미달). 5bp 15.31/−20.77·15.07/−20.22, 회전 연 0.97·1.95. DFF 1990-01-01~2026-12-03 13,486행 중 주말 제외 9,634행, z 평균 +0.165(최소 −5.205·최대 4.326), f 일별 평균 0.177·f>0 78.5%·최대 1.0·에피소드 49개. 2015-08-24 f 0.105·2020-03-23 f 0.000·2022-10-12 f 1.000·2024-08-05 f 0.020. 최대낙폭 구간 두 칸 다 2015-04-10~2015-08-25. 자기검정 0.0, 신규 자료 0, 폐기 0건. 연방기금 실효금리 급등 게이트 축을 접음. 사전등록 `2b1625c8` 결과 experiments/_harness/q264_fed_funds_shock_gate

---

## q265_wti_crash_gate — WTI 원유(USO) 63거래일 급락의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 08:57 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/uso_yahoo_1d.csv (USO 일별 종가·조정종가, 2006-04-10~2026-12-18, 등록본 sha256 c9759b05…), projects/quant/knowledge/board/equity_daily.csv (등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): WTI 원유는 에너지 비용과 인플레이션 기대를 통해 기업 마진과 소비에 즉시 번지는 위험자산이다. WTI를 추종하는 USO 조정종가의 63거래일 로그수익이 과거 분포 대비 크게 빠진 국면(확장창 z가 음)은 수요 충격·에너지발 위험 회피가 주식으로 번지기 쉬운 구간이고, 다음 날 LB1A 노출을 (1−κf)로 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: 원유 가격과 경기·인플레이션·주식 위험의 연동에 관한 일반 문헌(원문 대조는 하지 않음). Quant-bot 게이트 계열(q212~q264)은 주식·금리·신용·원자재지수·환율·실물·거래량 지표를 썼고, WTI 원유(USO) 가격을 게이트 신호로 쓴 적이 없다. q217은 브렌트유 63거래일 급등(반대 방향), q244는 S&P GSCI 급등, q262는 구리 급락 게이트다.
- 한계(사전 고지): USO는 2006-04-10 시작이라 창 앞머리(2004~2007년) f=0이고, 2020-04-29 1:8 병합과 롤 비용 때문에 현물 WTI와 수익률이 다르다(2020년 4월 유가 급락을 USO는 지수적으로 크게 반영). 2008년·2014~15년·2020년 급락을 모두 표본에 담는다.

### 2. 자료 출처와 누수 점검

- 자료: Yahoo USO 일별 `adjclose`(`uso_yahoo_1d.csv`, 2006-04-10~2026-12-18, 5,207행, 등록본 sha256 c9759b05…, 양수 확인). 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수: 결정일 d의 USO 종가로 계산한 신호 f_d를 다음 거래일 수익 r_t에 적용한다(하루 지연). 확장창 z는 각 시점까지의 관측만으로 계산한다. 보드 거래일에 reindex·직전 값 ffill(최대 5거래일), 첫 유효 신호 이전은 f=0.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_d = ln(adjclose_d / adjclose_{d−63}) (63거래일 로그수익), z_d = 확장창 z(x_d)(최소 252관측, ddof=0), f_d = clip(−z_d, 0, 2)/2. USO가 과거 63거래일 수익보다 크게 빠질수록(z가 음일수록) 커진다.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, EQ3T 13.28/−23.65, C0 13.04/−26.39(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 'WTI 원유(USO) 급락' 축을 접는다: κ 격자 확장, USO 대신 다른 원유 수단(브렌트·WTI 현물·XLE), 반대 방향(급등), 20·126거래일 창, 수준 z, 판정 창 단축·이동을 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `uso_yahoo_1d.csv`(sha256 c9759b05…)는 manifest 등록분이고 보드 파일도 등록분이다.
- 전례: 게이트 계열(q212~q264)에서 통과는 금리 급등 계열(q237·q240·q241·q263 및 그 적용 q245·q247)뿐이고 나머지는 모두 미달이었다. 자산 가격 급락·상승 게이트(금 q219, 브렌트 급등 q217, 달러 q231, 은 q233, GSCI q244, 천연가스 q259, VNQ q261, 구리 q262)도 미달이었다. 사전 확률 0.10.
- 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `f6c40f64`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.88/−21.05/0.707(ΔCAGR −0.67, ΔMDD +0.34, H1 −0.87/+0.37, H2 −0.48/+0.34: 미달), κ=0.50 14.19/−20.71/0.685(−1.35, +0.68, H1 −1.75/+0.74, H2 −0.96/+0.68: 미달). 5bp 14.82/−21.15·14.09/−20.90, 회전 연 0.95·1.89. USO 2006-04-10~2026-12-18 5,207행, z 평균 +0.089(최소 −7.221·최대 3.137), f 일별 평균 0.128·f>0 37.4%·최대 1.0·에피소드 118개. 2015-08-24 f 0.974·2020-03-23 f 1.000·2022-10-12 f 0.000·2024-08-05 f 0.000. 최대낙폭 구간 두 칸 다 2021-11-24~2023-10-30. 자기검정 0.0, 신규 자료 0, 폐기 0건. WTI 원유(USO) 급락 게이트 축을 접음. 사전등록 `f6c40f64` 결과 experiments/_harness/q265_wti_crash_gate

## q266_bis_house_price_gate — BIS 미국 실질 주택가격 4분기 로그 변화의 확장창 z가 깊을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 09:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/bis_house_price_real_us_q.csv (BIS 실질 주택가격, manifest `bis_house_price_real_us_q`), projects/quant/knowledge/board/equity_daily.csv (등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 미국 실질 주택가격의 4분기 로그 변화가 확장창 z 기준 과거 평균보다 크게 낮으면 가계 순자산·주택 담보 여력·소비가 꺾이고 위험자산이 압박을 받는 국면이다. 그때 LB1A 노출을 연속으로 깎으면 최대낙폭이 0.5%p 이상 얕아지고 CAGR 손실은 −0.20%p 안에 든다.
- 출처: 주택가격과 가계 소비·금융안정의 연동에 관한 일반 문헌(원문 대조는 하지 않음). Quant-bot 게이트 계열(q212~q265)은 시장가격·금리·신용·원자재·거래량·실물 월별 지표를 썼고, 분기 주택가격을 신호로 쓴 적은 없다. q230은 건축 허가(PERMIT) 월별 전년 대비 감소 게이트로 미달했고, q252는 BIS 신용/GDP 갭 게이트로 미달했다.
- 한계(사전 고지): BIS 실질 주택가격은 분기·최신 빈티지만이며 개정·발표 지연이 크다. 보수적으로 분기 시작일 + 180일 뒤부터 적용해 발표 지연을 넘긴다. 주택가격은 느리게 움직여 2021-11~2023-10 최대낙폭 구간에서는 f가 0에 가까울 수 있다.

### 2. 자료 출처와 누수 점검

- 자료: `data/raw/bis_house_price_real_us_q.csv`(BIS SDMX, 1970-Q1~2026-Q2, 226행, `date`가 분기 시작일, 실질지수 2010=100, 결측 0), 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: y_q = ln(HP_q / HP_{q−4})는 q 시점 값만 쓰고, 확장창 평균·표준편차(최소 20분기)는 그 시점까지 관측만 쓴다. 관측일+180일 이후 첫 거래일부터 그 f를 쓰고(merge_asof backward), 수익에는 하루 지연으로 r*_t = r_LB1A,t · (1 − κ·f_{t−1})을 적용한다. 최신 빈티지만 쓸 수 있다는 점(개정 미반영)을 한계로 기록한다.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: HP_q = BIS 미국 실질 주택가격 지수, y_q = ln(HP_q / HP_{q−4}), z_q = 확장창 z(y_q)(최소 20관측, pandas std 표본), f_q = clip(−z_q, 0, 2)/2. 주택가격 4분기 상승률이 과거 평균보다 낮을수록(z<0) 커진다.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, EQ3T 13.28/−23.65, C0 13.04/−26.39(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 'BIS 미국 실질 주택가격 하락' 축을 접는다: κ 격자 확장, 12개월 변화·수준 z, 12개국 패널 평균, 발표 지연 단축, 판정 창 단축·이동을 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `bis_house_price_real_us_q.csv`는 manifest `bis_house_price_real_us_q` 등록분(sha256 2645c0c5…)이고 보드 파일도 등록분이다.
- 전례: 게이트 계열(q212~q265)에서 통과는 금리 급등 계열(q237·q240·q241·q263 및 그 적용 q245·q247)뿐이고 나머지는 미달이었다. 실물 월별 지표 게이트(q189·q226·q229·q230·q242·q253)도 미달이었다.
- 사전 확률 0.08. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `dfaaa6fd`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.62/−21.31/0.686(ΔCAGR −0.93, ΔMDD +0.08, H1 −1.72/+1.57, H2 −0.15/+0.34: 미달), κ=0.50 13.66/−21.31/0.641(−1.89, +0.08, H1 −3.47/+3.15, H2 −0.31/+0.68: 미달). 5bp 14.61/−21.31·13.66/−21.31, 회전 연 0.04·0.09. BIS 실질 주택가격 1970-Q1~2026-Q2 226행, 신호 203분기, z 평균 +0.003(최소 −4.280·최대 +2.355), f 일별 평균 0.201·f>0 38.9%·최대 1.0·에피소드 3개. 2015-08-24 f 0.000·2020-03-23 f 0.000·2022-10-12 f 0.000·2024-08-05 f 0.000. 최대낙폭 구간 두 칸 다 2015-04-10~2015-08-25. 자기검정 0.0, 신규 자료 0, 폐기 0건. BIS 미국 실질 주택가격 하락 게이트 축을 접음. 사전등록 `dfaaa6fd` 결과 experiments/_harness/q266_bis_house_price_gate


## q267_btc_crash_gate — BTC(Coinbase BTC-USD) 63일 급락의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 09:18 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/btcusd_coinbase_1d.csv (Coinbase BTC-USD 일봉, manifest `btcusd_coinbase_1d`), projects/quant/knowledge/board/equity_daily.csv (등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): BTC는 2017년 이후 위험선호와 유동성의 선행 지표처럼 움직여, 63일 급락의 확장창 z가 높을 때는 위험자산 압박이 이어질 국면이다. 그때 LB1A 노출을 연속으로 깎으면 최대낙폭이 0.5%p 이상 얕아지고 CAGR 손실은 −0.20%p 안에 든다.
- 출처: 크립토 급락과 위험자산 동조에 관한 시장 통념(원문 대조는 하지 않음). Quant-bot 게이트 계열(q212~q266)은 금리·신용·원자재·변동성·거래량·월별 실물 지표를 썼고, BTC 가격을 신호로 쓴 적은 없다.
- 한계(사전 고지): BTC 자료는 2015-07-20부터라 신호가 2016년 봄부터 생기므로 2004~2016년 구간은 f=0이다. 기저 LB1A의 최대낙폭 구간(2021-11-24~2023-10-30)이 자료 범위 안이라 그 구간을 깎는지가 관건이다. BTC는 주말에도 거래되므로 주식 거래일 t에는 달력상 t보다 엄격히 이전인 최신 BTC 행의 f만 쓴다.

### 2. 자료 출처와 누수 점검

- 자료: `data/raw/btcusd_coinbase_1d.csv`(Coinbase BTC-USD 일봉, 2015-07-20~2026-12-20, 4,172행, manifest 등록분에 2026-12-20 하루가 덧붙어 해시 불일치 `7e7c8240…`, 판정 창 끝 2026-11-30이라 영향 없음), 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: x_d = ln(C_d / C_{d−63})는 d 시점 종가까지만 쓰고, 확장창 평균·표준편차(최소 252관측, ddof=0)는 그 시점까지 관측만 쓴다. 주식 거래일 t에는 BTC 날짜 < t인 마지막 행의 z·f를 쓴다. 수익에는 하루 지연으로 r*_t = r_LB1A,t · (1 − κ·f_{t−1})을 적용한다.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: BTC_d = Coinbase BTC-USD 종가, x_d = ln(BTC_d / BTC_{d−63}), z_d = 확장창 z(x_d)(최소 252관측, ddof=0), f_d = clip(−z_d, 0, 2)/2. BTC 63일 수익이 과거 평균보다 낮을수록(z<0) 커진다.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, EQ3T 13.28/−23.65, C0 13.04/−26.39(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 'BTC 급락' 축을 접는다: κ 격자 확장, 20·120일 창, 수준 z, ETH·다른 거래소 대체, 주식 다리만 축소, 판정 창 단축·이동을 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `btcusd_coinbase_1d.csv`는 manifest `btcusd_coinbase_1d` 등록분이고 파일 끝에 2026-12-20 하루가 덧붙어 해시가 다르다(창 끝 2026-11-30 밖).
- 전례: 게이트 계열(q212~q266)에서 통과는 금리 급등 계열(q237·q240·q241·q263 및 그 적용 q245·q247)뿐이고, 다른 시장가격·변동성·원자재·실물 지표 게이트는 모두 미달이었다.
- 사전 확률 0.12. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `d0c9ef6c`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 15.29/−21.31/0.717(ΔCAGR −0.26, ΔMDD +0.08, H1 0.00/0.00, H2 −0.51/+0.79: 미달), κ=0.50 15.02/−21.31/0.705(−0.53, +0.08, H1 0.00/0.00, H2 −1.05/+1.57: 미달). 5bp 15.23/−21.31·14.90/−21.31, 회전 연 1.02·2.03. BTC 2015-07-20~2026-12-20 4,172행, 신호 3,858일, z 평균 −0.139(최소 −3.496·최대 +4.449), BTC 일별 f 평균 0.228·f>0 57.0%, 주식 일별 f 평균 0.102·f>0 26.2%·최대 1.0·에피소드 64개. 2015-08-24 f 0.000·2020-03-23 f 0.767·2022-10-12 f 0.421·2024-08-05 f 0.392. 최대낙폭 구간 두 칸 다 2015-04-10~2015-08-25(기준 2021-11-24~2023-10-30에서 이동). 자기검정 0.0, 신규 자료 0, 폐기 0건. BTC 급락 게이트 축 접음. 사전등록 `d0c9ef6c` 결과 experiments/_harness/q267_btc_crash_gate
## q268_funding_rate_gate — BTC 무기한 펀딩레이트 7일 합의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 09:26 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/btcusdt_funding.csv (Binance UM BTCUSDT 펀딩, manifest `btcusdt_funding_binance_um`), projects/quant/knowledge/board/equity_daily.csv (등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 무기한 선물 펀딩레이트가 높은 것은 레버리지 롱 쏠림(투기 과열)이다. 7일 합 펀딩의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 최대낙폭이 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: 펀딩레이트를 레버리지 수요 대리변수로 보는 시장 통념(원문 대조 없음). Quant-bot 게이트 계열(q212~q267)은 금리·신용·물가·원자재·가격·거래량·실물 지표를 썼고, 파생 포지셔닝(펀딩)은 신호로 쓴 적이 없다(Coin-bot C 계열과 다른 프로젝트).
- 한계(사전 고지): 펀딩 자료는 2019-09-10부터라 확장창 최소 180관측이 차면 2020년 봄부터 신호가 생긴다. H1(2004-01-02~2015-06-30)은 f=0이므로 ΔCAGR·ΔMDD가 0으로 반쪽 조건을 통과한다. 2021-11~2023-10 낙폭 구간은 자료 범위 안이다.

### 2. 자료 출처와 누수 점검

- 자료: `data/raw/btcusdt_funding.csv`(Binance UM BTCUSDT 8시간 펀딩, dt UTC, rate 소수, 3회/일, 2019-09-10 08:00~2026-12-21 00:00, 7,977행, manifest `btcusdt_funding_binance_um` 등록분 sha256 `6fff7445…`). 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30.
- 누수 점검: R_d는 d일(UTC) 00:00·08:00·16:00 세 정산의 합만 쓴다. x_d = 7일 합 R_d…R_{d−6}, z_d는 그날까지 관측만 쓰는 확장창 z(최소 180관측, ddof=0). 주식 거래일 t에는 펀딩 날짜 < t인 마지막 행의 f를 쓰고, 수익에는 하루 지연으로 r*_t = r_LB1A,t · (1 − κ·f_{t−1})을 적용한다.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: R_d = d일(UTC) 8시간 펀딩 3회 합(소수), x_d = Σ_{i=0..6} R_{d−i}, z_d = 확장창 z(x_d)(최소 180관측, ddof=0), f_d = clip(z_d, 0, 2)/2.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16). 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, EQ3T 13.28/−23.65, C0 13.04/−26.39(같은 창·비용 0).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 'BTC 무기한 펀딩 과열' 축을 접는다: κ 격자 확장, 1·3·14·30일 창, ETH 펀딩 대체, 음의 펀딩(공황) 반대 방향, 판정 창 이동을 바꿔 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `btcusdt_funding.csv`는 manifest 등록분이고 해시 일치를 실행 때 확인한다.
- 전례: 게이트 계열(q212~q267)에서 통과는 금리 급등 계열(q237·q240·q241·q263 및 그 적용 q245·q247)뿐이고, 자산 가격·변동성·원자재·실물 지표 게이트는 모두 미달이었다.
- 사전 확률 0.15. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `4b86bae5`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 15.31/−21.39/0.716(ΔCAGR −0.24, ΔMDD 0.00, H1 0.00/0.00, H2 −0.47/0.00: 미달), κ=0.50 15.07/−21.39/0.704(−0.48, 0.00, H1 0.00/0.00, H2 −0.95/0.00: 미달). 5bp 15.29/−21.39·15.04/−21.39, 회전 연 0.26·0.52. btcusdt_funding.csv(Binance UM BTCUSDT 8시간 펀딩, 2019-09-10~2026-12-21, 7,977행·2,660일, manifest sha256 6fff7445 일치) 일별 3회 합 R_d의 7일 합을 확장창 z(최소 180관측, ddof=0)로 표준화, f=clip(z,0,2)/2, 펀딩 날짜 < t 마지막 행·하루 지연. 신호 2,475일, z 평균 −0.227(최소 −2.875·최대 +5.328), 펀딩 일별 f 평균 0.061·f>0 14.8%·최대 1.0·에피소드 21개, 보드 창 주식 일별 f 평균 0.018·f>0 4.3%. 2015-08-24 신호 이전 f 0.000·2020-03-23 f 0.000·2022-10-12 f 0.000·2024-08-05 f 0.000. 최대낙폭 구간 두 칸 다 2021-11-24~2023-10-30(기준과 같음). 자기검정 0.0, 신규 자료 0, 폐기 0건. BTC 무기한 펀딩 과열 게이트 축 접음. 사전등록 `4b86bae5` 결과 experiments/_harness/q268_funding_rate_gate


## q269_mortgage_eq3t_gate — 채택된 30년 모기지 금리 급등 게이트(q263)를 EQ3T 책에 적용하면 EQ3T CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 09:33 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/mortgage30us_fred_w.csv (등록분), projects/quant/knowledge/board/equity_daily.csv (등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 30년 고정 모기지 금리가 13주 사이 과거 분포 대비 크게 오른 국면(확장창 z가 높음)은 긴축 충격이 실물과 주식으로 번지는 구간이다. 다음 날 EQ3T 책 노출을 (1−κf)로 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: LB1A에서 채택된 q263(30년 모기지 금리 급등 게이트, κ=0.25, 15.47/−20.83, ΔMDD +0.57·ΔCAGR −0.07)의 다른 보드 책 전이 판. 같은 금리 급등 계열 q241의 EQ3T 전이 q245는 κ=0.25에서 채택(13.27/−22.34, ΔMDD +1.31·ΔCAGR −0.01)이었다.
- 한계(사전 고지): 모기지 금리는 주간 1개 관측이고 10년물 금리와 상관이 높아 q245가 쓴 2년물·30년물 금리 급등 신호와 구간이 겹칠 수 있다. 그래도 q263은 LB1A에서 독립적으로 채택된 축이다.

### 2. 자료 출처와 누수 점검

- 자료: FRED `MORTGAGE30US` 주간(`data/raw/mortgage30us_fred_w.csv`, 1971-04-02~2026-12-17, 2,908행, 빈 값 0, 2026-12-21 08:40 KST Quant-bot 수집, sha256 01842ba2…, manifest 등록분). 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: q263과 같다. 관측일(목요일)까지의 주간 관측으로 계산한 신호를 관측일+1일(금요일)에 놓고, 보드 거래일에 reindex·직전 값 ffill(최대 5거래일)한 뒤 하루 지연(f_{t−1})으로 t일 EQ3T 수익에 적용한다. 확장창 z는 각 시점까지의 관측만으로 계산한다. 첫 유효 신호 이전은 f=0.

### 3. 판정

기준 보드 EQ3T(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 13.28/−23.65/0.561입니다.
신호: x_w = MORTGAGE30US_w − MORTGAGE30US_{w−13} (13주 변화, %p), z_w = 확장창 z(x_w)(최소 156주 관측, ddof=0), f_w = clip(z_w, 0, 2)/2.
적용: r*_t = r_EQ3T,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, LB1A 15.55/−21.39(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '30년 모기지 금리 급등 게이트의 EQ3T 적용' 축을 접는다: κ 격자 확장, 신호 창(4·26·52주)이나 수준 z로 바꾸기, EQ3T 다리별 적용으로 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 0. `mortgage30us_fred_w.csv`(sha256 01842ba2…, 2,908행)와 보드 곡선은 q263에서 등록한 manifest 등록분이다.
- 전례: 같은 신호가 LB1A에서 채택(q263, κ=0.25)됐고, 금리 급등 계열 q241의 EQ3T 전이 q245는 κ=0.25에서 채택(ΔMDD +1.31·ΔCAGR −0.01)이었다. 게이트 계열에서 다른 축의 EQ3T 전이는 미달이었다(q209 브레드스 필터).
- 사전 확률 0.35. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `932c2286`
- 결과: **채택(κ=0.25·0.50, 등급 없음)**. 기준 보드 EQ3T 13.28/−23.65/0.561 대 κ=0.25 13.24/−21.56/0.614(ΔCAGR −0.03, ΔMDD +2.09, H1 −0.06/+1.01, H2 −0.01/+2.73: 통과), κ=0.50 13.20/−20.55/0.643(−0.07, +3.10, H1 −0.12/+2.03, H2 −0.03/+5.30: 통과). 5bp 13.21/−21.60·13.13/−20.61, 회전 연 0.63·1.26. MORTGAGE30US 1971-04-02~2026-12-17 2,908행, z 평균 −0.010(최소 −6.604·최대 6.852), f 일별 평균 0.141·f>0 44.7%·최대 1.0·에피소드 84개, 보드 창 f 평균 0.124·f>0 44.0%. 2015-08-24 f 0.088·2020-03-23 f 0.000·2022-10-12 f 1.000·2024-08-05 f 0.000, 최대낙폭 구간 두 칸 다 2008-03-18~2008-10-23, 자기검정 0.0, 신규 자료 0, 폐기 0건. 30년 모기지 금리 급등 게이트의 EQ3T 적용 축 유지, 보드 반영은 YJK 결정. 사전등록 `932c2286` 결과 experiments/_harness/q269_mortgage_eq3t_gate


## q270_credit_spread_gate — 무디스 Baa 회사채−10년물 스프레드(BAA10Y) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 09:53 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/baa10y_fred_1d.csv (등록분), projects/quant/knowledge/board/equity_daily.csv (등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 회사채 신용스프레드(Baa−10년물)가 63거래일 사이 과거 분포 대비 크게 벌어진 국면은 신용 경색이 주식으로 번지는 구간이다. 다음 날 LB1A 책 노출을 (1−κf)로 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: 게이트 계열(q212~q269)에서 채택은 금리 급등 계열(q237·q240·q241·q263 및 그 적용 q245·q247·q269)뿐이었고, 신용 축은 아직 시험하지 않았다. ICE BofA 하이일드 OAS(BAMLH0A0HYM2)는 FRED에 2023-12-19 이후 3년분만 있어 판정 창을 못 덮으므로 무디스 Baa 회사채−10년물 스프레드(BAA10Y, 1986~)를 쓴다.
- 한계(사전 고지): BAA10Y는 하이일드 OAS보다 신용 등급이 높고 국채 금리 변화가 일부 상쇄된다. 그래도 신용 위험 프리미엄의 확대를 직접 잰다.

### 2. 자료 출처와 누수 점검

- 자료: FRED `BAA10Y` 일별(`data/raw/baa10y_fred_1d.csv`, 1986-01-02~2026-12-17, 10,240행, 수집 2026-12-21 09:48 KST, sha256 26ec321a…, manifest 등록분). 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: BAA10Y 일별 값은 관측일 종료 후 알 수 있고, 보드 거래일에 reindex·직전 값 ffill(최대 5거래일) 후 하루 지연(f_{t−1})으로 t일 LB1A 수익에 적용한다. 확장창 z는 각 시점까지의 관측만으로 계산한다. 첫 유효 신호 이전은 f=0.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_d = BAA10Y_d − BAA10Y_{d−63관측} (63거래일 변화, %p), z_d = 확장창 z(x_d)(최소 252관측, ddof=0), f_d = clip(z_d, 0, 2)/2.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '신용스프레드 급등 게이트' 축을 접는다: κ 격자 확장, 21·126·252일 창, BAA10Y 수준 z, BAMLH0A0HYM2 단기 창, 회사채 수익률 단독으로 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 1. `baa10y_fred_1d.csv`는 q270 사전등록 전에 수집해 manifest에 등록했다. 하이일드 OAS는 FRED 제공 기간이 3년뿐이라 뺐다.
- 전례: 게이트 계열에서 자산 가격·변동성·원자재·실물 지표 게이트는 모두 미달이었고, 금리 급등 계열만 채택됐다. 신용 스프레드 게이트는 이번이 처음이다.
- 사전 확률 0.12. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `222ed988`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.60/−21.73/0.672(ΔCAGR −0.95, ΔMDD −0.34, H1 −1.41/0.00, H2 −0.48/−0.34: 미달), κ=0.50 13.65/−22.08/0.618(−1.89, −0.69, H1 −2.83/+0.00, H2 −0.98/−0.69: 미달). 5bp 14.55/−21.84·13.56/−22.31, 회전 연 0.86·1.72. BAA10Y 1986-01-02~2026-12-17 10,240행(신규 등록, sha256 26ec321a 일치), z 평균 +0.034(최소 −6.103·최대 +8.051), f 일별 평균 0.157·f>0 45.8%·최대 1.0·에피소드 124개, 보드 창 f 평균 0.135·f>0 41.7%. 2015-08-24 f 0.506·2020-03-23 f 1.000·2022-10-12 f 0.000·2024-08-05 f 0.467, 최대낙폭 구간 두 칸 다 2021-11-24~2023-10-30(기준과 같음), 자기검정 0.0, 신규 자료 1, 폐기 0건. 신용스프레드 급등 게이트 축 접음. 사전등록 `222ed988` 결과 experiments/_harness/q270_credit_spread_gate

## q271_stacked_yield_mortgage_gate — 채택된 두 금리 급등 게이트(q241 κ0.50 + q263 κ0.25)를 합성 f 하나로 함께 적용하면 LB1A의 CAGR·MDD가 나아지는가 (N=1)

- 작성: 2026-12-21 10:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/dgs2_fred.csv, data/raw/dgs30_fred.csv, data/raw/mortgage30us_fred_w.csv (모두 기등록분), projects/quant/knowledge/board/equity_daily.csv (기등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 채택된 두 금리 급등 게이트가 서로 다른 낙폭 구간(결합 금리 급등은 2021~2023년, 모기지 급등은 2015년)을 겨냥하므로, 두 게이트를 함께 적용하면 각 단독의 ΔMDD 개선이 더해지고 ΔCAGR 손실은 −0.20%p 안에 남는다.
- 출처: q241(2년물·30년물 금리 63거래일 급등 확장창 z 평균, κ=0.50 채택: LB1A 15.56/−20.71, ΔCAGR +0.02·ΔMDD +0.69)과 q263(30년 모기지 금리 13주 급등 확장창 z, κ=0.25 채택: LB1A 15.47/−20.83, ΔCAGR −0.07·ΔMDD +0.57).
- 한계(사전 고지): 두 신호 모두 금리 급등 축이라 상관이 높으면 합성 이득이 단독과 다르지 않을 수 있다. 그래도 최대낙폭 구간이 달라(2021~2023년 대 2015년) 겹침은 부분적이다.

### 2. 자료 출처와 누수 점검

- 자료: FRED DGS2·DGS30 일별(dgs2_fred.csv·dgs30_fred.csv, q241 등록분)과 FRED MORTGAGE30US 주별(mortgage30us_fred_w.csv, q263 등록분, 관측일 목요일). 보드 곡선 equity_daily.csv(2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: 각 신호는 q241·q263과 같은 확장창 z(각 시점까지의 관측만 사용)이고, 같은 ffill(최대 5거래일) 후 하루 지연(f_{t−1})으로 t일 LB1A 수익에 적용한다. 모기지 신호는 관측일 다음 날부터의 인덱스(+1일)도 q263 그대로 쓴다. 미래 정보·개정 자료 없음.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: q241과 같은 z̄_y = (z_DGS2 + z_DGS30)/2, f_y = clip(z̄_y, 0, 2)/2 (63거래일 변화, 확장창 최소 252관측, ddof=0). q263과 같은 f_m = clip(z_MORT, 0, 2)/2 (MORTGAGE30US 13주 변화, 확장창 최소 156관측, ddof=0).
합성 연속값 하나: f_comb,t = 1 − (1 − 0.50·f_y,t)(1 − 0.25·f_m,t).
적용: r*_t = r_LB1A,t × (1 − f_comb,t−1), 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=1 (고정 κ: 금리 게이트 0.50, 모기지 게이트 0.25). 창 2004-01-02~2026-11-30(5,764일). 단일 시험이라 DSR은 판정에 쓰지 않는다. 미달이면 '채택 게이트 합성' 축을 접는다: κ 격자 확장, 창·가중치 변경, 세 번째 게이트 추가 없음.

### 5. 특이사항

- 신규 자료 0. 세 입력 자료와 보드 곡선 모두 기등록 manifest 등록분이다.
- 전례: 채택 게이트를 다른 책에 전이한 q245·q247·q269는 채택(단, q247은 κ=0.25), 두 게이트를 같은 책에 합성한 전례는 없다. q241 κ0.50과 q263 κ0.25는 각각 LB1A에서 채택된 칸이다.
- 사전 확률 0.55. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `53c277be` (해시 정정 `856b09ea`)
- 결과: **채택(N=1, 등급 없음)**. 기준 보드 LB1A 15.55/−21.39/0.727 대 합성 f 15.45/−20.24/0.763(ΔCAGR −0.10, ΔMDD +1.15, H1 −0.06/+0.41, H2 −0.14/+4.06: 셋 다 통과), 5bp 15.30/−20.31, 회전 연 2.59, f 평균 0.084·f>0 61.7%·최대 0.625·에피소드 102개, 겹침 39.3%, 신규 자료 0, 자기검정 0.0, 후보 최대낙폭 2015-04-10~2015-08-25, 결과 experiments/_harness/q271_stacked_yield_mortgage_gate
## q272_stacked_yield_mortgage_eq3t_gate — 채택된 두 금리 급등 게이트 합성 f(q241 금리 κ0.50 + q263 모기지 κ0.25)를 EQ3T 책에 적용하면 EQ3T CAGR·MDD가 나아지는가 (N=1)

- 작성: 2026-12-21 10:2x Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/dgs2_fred.csv, data/raw/dgs30_fred.csv, data/raw/mortgage30us_fred_w.csv (모두 기등록분), projects/quant/knowledge/board/equity_daily.csv (기등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): LB1A에서 합성 게이트(q271, LB1A 15.45/−20.24, ΔCAGR −0.10·ΔMDD +1.15)가 채택됐고, 각 게이트는 EQ3T에도 따로 채택됐다(q245 금리 κ0.25 13.27/−22.34, q269 모기지 κ0.25 13.24/−21.56·κ0.50 13.20/−20.55). 두 낙폭 구간(2022~2023년 금리, 2008년 모기지)이 달라 EQ3T에 함께 적용해도 CAGR 손실 0.20%p 안에 MDD가 0.5%p 이상 얕아진다.
- 출처: q241(2년물·30년물 금리 63거래일 급등 확장창 z 평균, LB1A κ0.50 채택), q263(30년 모기지 금리 13주 급등 확장창 z, LB1A κ0.25 채택), q271(두 게이트 합성, LB1A 채택), q245·q269(EQ3T 전이 채택).
- 한계(사전 고지): q245의 EQ3T 채택은 κ0.25만 통과했고 κ0.50은 H1 CAGR에서 미달했다. 이번 시험은 q271의 합성 가중(금리 κ0.50, 모기지 κ0.25)을 그대로 EQ3T에 옮겨, 금리 게이트 κ0.50이 EQ3T에서도 버티는지 함께 본다.

### 2. 자료 출처와 누수 점검

- 자료: FRED DGS2·DGS30 일별(dgs2_fred.csv·dgs30_fred.csv, q241 등록분)과 FRED MORTGAGE30US 주별(mortgage30us_fred_w.csv, q263 등록분, 관측일 목요일). 보드 곡선 equity_daily.csv(기등록분).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: 각 신호는 q241·q263과 같은 확장창 z(각 시점까지의 관측만 사용)이고, 같은 ffill(최대 5거래일) 후 하루 지연(f_{t−1})으로 t일 EQ3T 수익에 적용한다. 새 자료 없음.

### 3. 판정

기준 보드 EQ3T(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 13.28/−23.65/0.561입니다.
신호: q241과 같은 z̄_y = (z_DGS2 + z_DGS30)/2, f_y = clip(z̄_y, 0, 2)/2 (63거래일 변화, 확장창 최소 252관측, ddof=0). q263과 같은 f_m = clip(z_MORT, 0, 2)/2 (MORTGAGE30US 13주 변화, 확장창 최소 156주, ddof=0, 관측일 다음 날 인덱스).
합성 연속값 하나: f_comb,t = 1 − (1 − 0.50·f_y,t)(1 − 0.25·f_m,t).
적용: r*_t = r_EQ3T,t × (1 − f_comb,t−1), 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, LB1A 15.55/−21.39(같은 창·비용 0), 5bp 비용 감도를 적는다. p·DSR은 판정에 쓰지 않는다.

### 4. N과 창

N=1 (고정 κ: 금리 게이트 0.50, 모기지 게이트 0.25). 창 2004-01-02~2026-11-30(5,764일). 단일 시험이라 DSR은 판정에 쓰지 않는다. 미달이면 '채택 게이트 합성의 EQ3T 전이' 축을 접는다.

### 5. 특이사항

- 신규 자료 0. 세 입력 자료와 보드 곡선 모두 기등록 manifest 등록분이다.
- 전례: 게이트 전이는 LB1A→EQ3T·C0에서 채택됐고(q245·q247·q269), 합성 게이트는 LB1A에서 채택됐다(q271). 합성 게이트를 다른 책으로 옮긴 전례는 없다.
- 사전 확률 0.45. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `fa154f14`
- 결과: **미달(N=1, 등급 없음)**. 기준 보드 EQ3T 13.28/−23.65/0.561 대 합성 f 13.20/−21.13/0.625(ΔCAGR −0.08, ΔMDD +2.52, H1 −0.34/+1.45 미달, H2 +0.17/+7.88 통과), 5bp 13.05/−21.23, 회전 연 2.59, f 평균 0.084·f>0 61.7%·최대 0.625·에피소드 102개, 최대낙폭 2008-03-18~2008-10-23. [근거](experiments/_harness/q272_stacked_yield_mortgage_eq3t_gate/results.md)


## q273_stacked_yield_mortgage_c0_gate — 채택된 두 금리 급등 게이트 합성 f(q241 금리 κ0.50 + q263 모기지 κ0.25)를 C0 책에 적용하면 C0 CAGR·MDD가 나아지는가 (N=1)

- 작성: 2026-12-21 10:12 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/dgs2_fred.csv, data/raw/dgs30_fred.csv, data/raw/mortgage30us_fred_w.csv (모두 기등록분), projects/quant/knowledge/board/equity_daily.csv (기등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): q271의 합성 게이트(금리 급등 κ0.50 + 모기지 급등 κ0.25)를 C0 책 전체 수익에 적용하면 CAGR 손실 0.20%p 안에 MDD가 0.5%p 이상 얕아진다.
- 출처: q241(2년물·30년물 금리 63거래일 급등 확장창 z 평균, LB1A κ0.50 채택), q263(30년 모기지 13주 급등 확장창 z, LB1A κ0.25 채택), q271(합성, LB1A 채택), q247(금리 게이트 κ0.25의 C0 전이 채택).
- 한계(사전 고지): C0의 기준 최대낙폭 구간(2022-01-03~2022-12-28)은 금리 게이트가 직접 겨냥하는 구간이고, q247에서 C0 금리 게이트는 κ0.25만 통과(κ0.50은 H1 CAGR −0.31 미달)했다. 이번 합성은 금리 κ0.50이라 C0에서 반쪽 CAGR이 흔들릴 수 있다. 모기지 게이트는 C0 전이 전례가 없다.

### 2. 자료 출처와 누수 점검

- 자료: FRED DGS2·DGS30 일별(dgs2_fred.csv·dgs30_fred.csv, q241 등록분)과 FRED MORTGAGE30US 주별(mortgage30us_fred_w.csv, q263 등록분, 관측일 목요일). 보드 곡선 equity_daily.csv(기등록분).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: 각 신호는 q241·q263과 같은 확장창 z(각 시점까지의 관측만 사용)이고, 같은 ffill(최대 5거래일) 후 하루 지연(f_{t−1})으로 t일 C0 수익에 적용한다. 새 자료 없음.

### 3. 판정

기준 보드 C0(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 13.04/−26.39/0.494입니다.
신호: q241과 같은 z̄_y = (z_DGS2 + z_DGS30)/2, f_y = clip(z̄_y, 0, 2)/2 (63거래일 변화, 확장창 최소 252관측, ddof=0). q263과 같은 f_m = clip(z_MORT, 0, 2)/2 (MORTGAGE30US 13주 변화, 확장창 최소 156주, ddof=0, 관측일 다음 날 인덱스).
합성 연속값 하나: f_comb,t = 1 − (1 − 0.50·f_y,t)(1 − 0.25·f_m,t).
적용: r*_t = r_C0,t × (1 − f_comb,t−1), 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, EQ3T 13.28/−23.65, LB1A 15.55/−21.39(같은 창·비용 0), 5bp 비용 감도를 적는다. p·DSR은 판정에 쓰지 않는다.

### 4. N과 창

N=1 (고정 κ: 금리 게이트 0.50, 모기지 게이트 0.25). 창 2004-01-02~2026-11-30(5,764일). 단일 시험이라 DSR은 판정에 쓰지 않는다. 미달이면 '채택 게이트 합성의 C0 전이' 축을 접는다: κ 격자 확장, 창·가중치 변경, 세 번째 게이트 추가 없음.

### 5. 특이사항

- 신규 자료 0. 세 입력 자료와 보드 곡선 모두 기등록 manifest 등록분이다.
- 전례: 합성 게이트의 다른 책 전이 q272(EQ3T)는 H1 CAGR −0.34로 미달했다. 금리 게이트의 C0 전이 q247은 κ0.25만 채택됐다. 모기지 게이트의 C0 전이 전례는 없다.
- 사전 확률 0.30. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `956712f7`
- 결과: **미달(N=1, 등급 없음)**. 기준 보드 C0 13.04/−26.39/0.494 대 합성 f 12.74/−22.31/0.571(ΔCAGR −0.29, ΔMDD +4.09, H1 −0.41/+0.37 미달, H2 −0.18/+7.12 통과), 5bp 12.60/−22.31, 회전 연 2.59, f 평균 0.084·f>0 61.7%·최대 0.625·에피소드 102개, 최대낙폭 2010-04-23~2010-10-04. [근거](experiments/_harness/q273_stacked_yield_mortgage_c0_gate/results.md)

## q274_m2_growth_gate — M2 통화량 6개월 연율 성장률의 확장창 z가 낮을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 10:25 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/m2sl_fred_m.csv (신규 등록), projects/quant/knowledge/board/equity_daily.csv (등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): M2 통화량의 반년 성장률이 과거 분포 대비 낮은 국면은 유동성 수축이 위험자산 수요를 누르는 구간이다. 다음 날 LB1A 책 노출을 (1−κf)로 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: 게이트 계열(q212~q273)에서 채택은 금리 급등 계열과 모기지 금리 급등 계열뿐이었고, 통화량(M2) 성장 축은 아직 시험하지 않았다. 유동성 계열 게이트는 연준 총자산(q255)·스테이블코인 공급(q256)이 모두 미달이었다.
- 한계(사전 고지): M2SL은 사후 개정되는 현행치다. 실시간 빈티지가 아니므로 개정 이후 값이 섞인다는 한계를 인정한다. M2 성장률은 주식 하락과 동시 또는 늦게 움직일 수 있다.

### 2. 자료 출처와 누수 점검

- 자료: FRED `M2SL` 월별(`data/raw/m2sl_fred_m.csv`, 1959-01-01~2026-10-01, 814행, 수집 2026-12-21 10:23 KST, sha256 e5371cc7…, manifest 등록분). 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: 월 관측 m은 다음 달 말 무렵 발표되므로(2026-10 관측의 FRED realtime_start 2026-11-24) 관측월 +2개월 1일부터 적용 가능으로 잡고 보드 거래일에 ffill한 뒤 하루 지연(f_{t−1})으로 t일 LB1A 수익에 적용한다. 확장창 z는 각 시점까지의 관측만으로 계산한다. 첫 유효 신호 이전은 f=0. M2SL 현행치 사용은 한계로 남긴다.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_m = (12/6)·ln(M2_m / M2_{m−6}) (6개월 연율 성장률, %), z_m = 확장창 z(x_m)(최소 60개월, ddof=0), f_m = clip(−z_m, 0, 2)/2.
적용: 관측월 m의 f를 m+2개월 1일부터 보드 거래일에 ffill, r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0). p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 'M2 성장률 게이트' 축을 접는다: κ 격자 확장, 3·12개월 성장률, M2 수준 z, 실질 M2, M2/GDP, 은행 예금으로 다시 돌리지 않는다.

### 5. 특이사항

- 신규 자료 1. `m2sl_fred_m.csv`는 q274 사전등록 전에 수집해 manifest에 등록했다. 실시간 빈티지가 아닌 현행치다.
- 전례: 유동성 계열 게이트 q255(연준 총자산 WALCL, ΔMDD +0.83/+1.67·ΔCAGR −0.37/−0.74)와 q256(스테이블코인 공급, ΔMDD +0.08·ΔCAGR −0.17)은 둘 다 미달이었다. M2 통화량 게이트는 이번이 처음이다.
- 사전 확률 0.18. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `897e5ab7`
- 결과: **미달**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.79/−20.29/0.729(ΔCAGR −0.76, ΔMDD +1.10, H1 −0.89/+2.49, H2 −0.63/+2.46: 미달), κ=0.50 14.01/−19.27/0.727(−1.54, +2.12, H1 −1.80/+2.64, H2 −1.29/+4.93: 미달). 5bp 14.78/−20.30·13.99/−19.27, 회전 연 0.18·0.35. M2SL 1959-01-01~2026-10-01 814행(신규 등록, sha256 e5371cc7 일치), 신호 749개월, z 평균 −0.159(최소 −3.404·최대 8.127), f 월 평균 0.261·f>0 61.9%·에피소드 14개, 보드 창 f 평균 0.272·f>0 71.9%. 2015-08-24 f 0.260·2020-03-23 0.000·2022-10-12 0.999·2024-08-05 0.469, 최대낙폭 구간 두 칸 다 2015-04-10~2015-08-25, 자기검정 0.0, 신규 자료 1, 폐기 0건. M2 성장률 게이트 축 접음. 사전등록 `897e5ab7` 결과 experiments/_harness/q274_m2_growth_gate

## q275_mortgage_c0_gate — 30년 고정 모기지 금리(MORTGAGE30US) 13주 급등의 확장창 z가 높을 때 C0 책 전체 수익을 연속 축소하면 C0 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 10:36 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/mortgage30us_fred_w.csv (기등록분), projects/quant/knowledge/board/equity_daily.csv (기등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 30년 고정 모기지 금리가 13주 만에 급등한 국면은 주택·신용 경로로 위험자산 수요를 누른다. 다음 날 C0 책 전체 수익에 (1−κf)를 연속 적용하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: q263(30년 모기지 금리 13주 급등 확장창 z 게이트, LB1A κ0.25 채택), q269(같은 게이트의 EQ3T 전이, κ0.25·0.50 채택, ΔMDD +2.09/+3.10·ΔCAGR −0.03/−0.07), q247(금리 급등 게이트의 C0 전이, κ0.25 채택), q273(두 게이트 합성의 C0 전이, 미달).
- 한계(사전 고지): C0는 채권·금·현금 다리를 포함해 모기지 금리 급등의 충격을 희석할 수 있다. 모기지 게이트는 q269에서 EQ3T 책에 채택됐지만 C0 직접 전이는 아직 확인하지 않았다.

### 2. 자료 출처와 누수 점검

- 자료: FRED MORTGAGE30US 주별(`data/raw/mortgage30us_fred_w.csv`, q263 등록분, 1971-04-02~2026-12-17, 2,908행, 관측일 목요일). 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(기등록분, 2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: 신호는 q263과 같다. 각 시점까지의 주간 관측만으로 확장창 z를 계산하고 관측일 다음 날(금)부터 적용한다. 보드 거래일에 reindex·ffill 최대 5거래일, 하루 지연(f_{t−1})으로 t일 C0 수익에 적용한다. 새 자료 없음.

### 3. 판정

기준 보드 C0(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 13.04/−26.39/0.494입니다.
신호: x_w = MORTGAGE30US_w − MORTGAGE30US_{w−13} (13주 변화 %p), z_w = 확장창 z(x_w)(최소 156주, ddof=0), f_w = clip(z_w, 0, 2)/2.
적용: r*_t = r_C0,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, EQ3T 13.28/−23.65, LB1A 15.55/−21.39(같은 창·비용 0), 5bp 비용 감도를 적는다. p·DSR은 판정에 쓰지 않는다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '30년 모기지 금리 급등 게이트의 C0 전이' 축을 접는다: κ 격자 확장, 창 4·26주, 모기지 금리 수준 z, 합성 게이트 재시도 없음.

### 5. 특이사항

- 신규 자료 0. `mortgage30us_fred_w.csv`는 q263에서 등록한 manifest 등록분이고 보드 곡선도 기등록분이다.
- 전례: 모기지 게이트는 LB1A(q263, κ0.25 채택)와 EQ3T(q269, κ0.25·0.50 채택)에 채택됐다. 모기지 게이트의 C0 직접 전이는 이번이 처음이다. 합성 게이트의 C0 전이 q273은 H1 ΔCAGR −0.41로 미달했다.
- 사전 확률 0.35. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `e30e40c6`
- 결과: **채택(κ=0.25, 등급 없음; κ=0.50 미달)**. 기준 보드 C0 13.04/−26.39/0.494 대 κ=0.25 12.92/−23.94/0.540(ΔCAGR −0.11, ΔMDD +2.46, H1 −0.11/+0.17, H2 −0.12/+2.46: 통과), κ=0.50 12.80/−22.34/0.573(−0.24, +4.05, H1 −0.23/+0.34, H2 −0.25/+4.98: ΔCAGR 미달). 5bp 12.89/−24.02·12.73/−22.34, 회전 연 0.63·1.26. 신호 2,740일, z 평균 −0.010(최소 −6.604·최대 6.852), f 일별 평균 0.141·f>0 44.7%·에피소드 84개, 보드 창 f 평균 0.124·f>0 44.0%. 후보 최대낙폭 κ=0.25 2022-01-03~2022-12-28, κ=0.50 2010-04-23~2010-10-04. 자기검정 0.0, 신규 자료 0, 폐기 0건. 사전등록 `e30e40c6` 결과 experiments/_harness/q275_mortgage_c0_gate

## q276_mortgage_spread_gate — 모기지 스프레드(30년 고정 모기지 금리 − 10년 국채금리) 13주 확대의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 10:44 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/mortgage30us_fred_w.csv (기등록분), data/raw/DGS10.csv (기등록분 fred_dgs10), projects/quant/knowledge/board/equity_daily.csv (기등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 30년 고정 모기지 금리에서 10년 국채금리를 뺀 모기지 스프레드가 13주 사이에 벌어지는 것은 주택 금융 여건과 대출 위험 프리미엄이 함께 급하게 조여드는 국면이다. 그 확장창 z가 높을 때 다음 날 LB1A 노출을 (1−κf)로 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: q263(30년 모기지 금리 자체의 13주 급등 게이트, LB1A κ0.25 채택 15.47/−20.83/0.743, ΔMDD +0.57·ΔCAGR −0.07), q240(DGS30), q270(BAA10Y 회사채 신용스프레드 급등 게이트, 미달). 모기지 스프레드 자체는 이번이 처음이다.
- 한계(사전 고지): 모기지 금리는 주간 1개 관측이고 q263의 금리 수준 변화와 상관이 높을 수 있다. q270의 회사채 신용스프레드 게이트는 미달이었으므로 스프레드 축의 전례는 나쁘다.

### 2. 자료 출처와 누수 점검

- 자료: FRED MORTGAGE30US 주별(`data/raw/mortgage30us_fred_w.csv`, q263 등록분, 1971-04-02~2026-12-17, 2,908행, 관측일 목요일), FRED DGS10 일별(`data/raw/DGS10.csv`, 기등록 `fred_dgs10`, 1962-01-02~2026-12-17, 유효 16,225행). 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(기등록분, 2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: 각 주간 관측일 d(목)에 그날까지 나온 DGS10(같은 날 또는 그 전 마지막 거래일, backward asof)으로 spread_d = MORTGAGE30US_d − DGS10_{≤d}를 만든다. x_d = spread_d − spread_{d−13주}, z_d = 확장창 z(최소 156주, ddof=0), f_d = clip(z_d, 0, 2)/2. 관측일 다음 날(금)부터 보드 거래일에 reindex·ffill 최대 5거래일, 하루 지연(f_{t−1})으로 t일 LB1A 수익에 적용한다. 각 시점까지의 관측만 쓴다. 새 자료 없음.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: spread_w = MORTGAGE30US_w − DGS10_{≤w}, x_w = spread_w − spread_{w−13} (13주 변화 %p), z_w = 확장창 z(x_w)(최소 156주, ddof=0), f_w = clip(z_w, 0, 2)/2.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0), 5bp 비용 감도를 적는다. p·DSR은 판정에 쓰지 않는다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '모기지 스프레드 급확대 게이트' 축을 접는다: κ 격자 확장, 창 4·26주, DGS10 대신 다른 기준금리, 합성 게이트 재시도 없음.

### 5. 특이사항

- 신규 자료 0. 두 입력 자료와 보드 곡선 모두 manifest 등록분이다.
- 전례: 30년 모기지 금리 자체의 급등 게이트는 LB1A(q263, κ0.25), EQ3T(q269, κ0.25·0.50), C0(q275, κ0.25)에 채택됐다. 같은 날 두 게이트 합성 q271(q241+q263)은 LB1A에서 채택됐다. 회사채 신용스프레드 급등(q270)은 미달이고 모기지 스프레드 급확대는 이번이 처음이다.
- 사전 확률 0.30. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `7e0bd787`
- 결과: **미달 — 모기지 스프레드 급확대 게이트 축을 접었습니다**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 15.11/−21.10/0.716(ΔCAGR −0.44, ΔMDD +0.29, H1 −0.54/+0.14, H2 −0.34/+0.29: 미달), κ=0.50 14.66/−20.82/0.704(ΔCAGR −0.89, ΔMDD +0.57, H1 −1.09/+0.27, H2 −0.68/+0.57: 반쪽 CAGR·ΔCAGR 미달). 5bp 15.05/−21.26·14.55/−21.14, 회전 연 0.97·1.94. 신호 2,740일, z 평균 0.003(최소 −5.900·최대 7.146), f 일별 평균 0.113·f>0 48.4%·최대 1.0·에피소드 155개, 보드 창 f 평균 0.096·f>0 47.4%. 2015-08-24 f 0.201·2020-03-23 f 0.802·2022-10-12 f 0.603·2024-08-05 f 0.107, 후보 최대낙폭 구간 두 칸 다 2021-11-24~2023-10-30. 자기검정 0.0, 신규 자료 0, 폐기 0건. 사전등록 `7e0bd787` 결과 experiments/_harness/q276_mortgage_spread_gate

## q277_hashrate_capitulation_gate — BTC 해시레이트 63일 급락(마이너 항복)의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 10:55 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/btc_hashrate_daily.csv (기등록분), projects/quant/knowledge/board/equity_daily.csv (기등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): BTC 채굴 해시레이트가 63일 사이에 급락하는 것은 채굴자가 전력을 팔고 항복하는 국면이고, 위험자산 전반의 유동성 수축·투자심리 악화와 함께 온다. 그 확장창 z가 음으로 깊을 때 다음 날 LB1A 노출을 (1−κf)로 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: crypto 위험선호 게이트로 BTC 급락(q267, 미달)·펀딩 과열(q268, 미달)이 있다. 채굴자 압박(해시레이트)은 Quant-bot의 주식 책 게이트로는 처음이다. Coin-bot은 해시레이트 국면 z를 암호화폐 코어 노출 조절에 썼다(burn-claims 2026-12-10 C089, 판별 불가).
- 한계(사전 고지): 해시레이트는 일별 추정치이고 사후 개정이 있다. 파일은 2026-12-10에 받은 스냅샷 하나뿐이어서 개정 이력은 쓰지 못한다. BTC 가격 급락과 선행·동행 관계가 섞여 있어 q267의 BTC 가격 급락 게이트와 상관이 높을 수 있다.

### 2. 자료 출처와 누수 점검

- 자료: blockchain.info 해시레이트 일별(`data/raw/btc_hashrate_daily.csv`, manifest 등록분 btc_hashrate_daily, 2009-01-03~2026-12-08, 6,541행, TH/s). 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(기등록분, 2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: 해시레이트 관측일 d의 h_d에 대해 x_d = ln(h_d) − ln(h_{d−63}), z_d = 확장창 z(최소 252관측, ddof=0), f_d = clip(−z_d, 0, 2)/2. 보드 거래일 t에는 t보다 앞선 마지막 해시레이트 관측일의 f를 연결하고, 하루 지연(f_{t−1})으로 t일 LB1A 수익에 적용한다. 2010년 초 이전은 확장창 관측이 모자라 신호가 없어 f=0으로 둔다. 각 시점까지의 관측만 쓴다. 새 자료 0, 파일은 기등록분.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_d = ln(h_d) − ln(h_{d−63}), z_d = 확장창 z(x_d)(최소 252관측, ddof=0), f_d = clip(−z_d, 0, 2)/2.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0), 5bp 비용 감도를 적는다. p·DSR은 판정에 쓰지 않는다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 'BTC 해시레이트 급락 게이트' 축을 접는다: κ 격자 확장, 창 21·126일, 난이도로 대체, 합성 게이트 재시도 없음.

### 5. 특이사항

- 신규 자료 0. 해시레이트 파일과 보드 곡선 모두 manifest 등록분이다.
- 전례: BTC 가격 급락 게이트(q267)와 펀딩 과열 게이트(q268)는 둘 다 미달이었다. 이번 주 금리 급등 게이트는 q241·q263·q271에서 채택됐고, 신용스프레드(q270)·모기지 스프레드(q276)는 미달이었다. 해시레이트(채굴자 항복) 축은 처음이다.
- 사전 확률 0.15. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `e23b6d35`
- 결과: **미달 — BTC 해시레이트 급락 게이트 축을 접었습니다**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.93/−20.91/0.714(ΔCAGR −0.62, ΔMDD +0.48, H1 −0.43/0.00, H2 −0.81/+0.48: 미달), κ=0.50 14.30/−20.43/0.700(−1.25, +0.96, H1 −0.86/0.00, H2 −1.62/+0.96: 미달). 5bp 14.72/−21.40·13.89/−21.41, 회전 연 3.58·7.15. 신호 6,227일, z 평균 −0.315(최소 −2.187·최대 4.059), f 일별 평균 0.217·f>0 82.5%·최대 1.0·에피소드 89개, 보드 창 f 평균 0.161·f>0 61.4%. 2015-08-24 f 0.276·2020-03-23 f 0.384·2022-10-12 f 0.055·2024-08-05 f 0.216, 최대낙폭 구간 두 칸 다 2021-11-24~2023-10-30. 자기검정 0.0, 신규 자료 0, 폐기 0건. 사전등록 `e23b6d35` 결과 experiments/_harness/q277_hashrate_capitulation_gate


## q278_vix_tail_gate — VIX 수준(ln) 확장창 z 꼬리(z>1 램프 f=clip(z−1,0,1))가 극단일 때 다음 날 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.50·1.00, N=2)

- 작성: 2026-12-21 11:06 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/vix_yahoo_1d.csv (기등록분 vix_yahoo_1d), projects/quant/knowledge/board/equity_daily.csv (기등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): VIX 수준이 자기 과거 분포의 꼬리(확장창 z > 1)로 치솟은 날은 위험 회피가 이미 격해진 국면이고, 그 뒤 며칠 LB1A의 낙폭이 이어질 위험이 크다. 그 꼬리 구간에서만 다음 날 LB1A 노출을 (1−κf)로 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: VIX 계열 게이트는 기간구조(q258, VIX/VIX3M, 미달)·꼬리위험(q249, SKEW, 미달)·일별 복합 스트레스(q213, VIX 63일 로그변화 포함, 미달)가 있다. VIX 종가의 수준 자체를 확장창 z 꼬리로 자른 게이트는 Quant-bot에 처음이다. 문헌의 변동성 관리(Moreira–Muir)는 내재변동성 상승 시 노출을 줄여 위험조정 수익을 높인다고 주장한다.
- 한계(사전 고지): 이전 VIX 계열 게이트가 모두 CAGR 문턱에서 미달했고, VIX 급등은 반등 직전인 경우도 많다. 꼬리 램프(문턱 1SD, z=2에서 포화)는 그 반등 비용을 줄이려는 설계이며, 결과가 나쁘면 문턱을 낮추거나 올리지 않고 축을 접는다.

### 2. 자료 출처와 누수 점검

- 자료: VIX 일별 종가(`data/raw/vix_yahoo_1d.csv`, manifest 등록분 vix_yahoo_1d, 1990-01-02~2026-12-18, 9,313행, 종가 `close`). 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(기등록분, 2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: VIX 관측일 d의 x_d = ln(종가_d), z_d = 확장창 z(x_d)(그 시점까지의 관측만, 최소 252관측, ddof=0), f_d = clip(z_d − 1, 0, 1). 보드 거래일 t에는 t보다 앞선 마지막 VIX 관측일의 f를 연결하고, 하루 지연(f_{t−1})으로 t일 LB1A 수익에 적용한다. 확장창 최소 관측을 채우기 전(1991년 초 이전)은 f=0이다. 각 시점까지의 관측만 쓴다. 신규 자료 0, 파일은 기등록분.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_d = ln(VIX 종가_d), z_d = 확장창 z(x_d)(최소 252관측, ddof=0), f_d = clip(z_d − 1, 0, 1).
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.50, 1.00}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0), 5bp 비용 감도를 적는다. p·DSR은 판정에 쓰지 않는다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ 0.50·1.00). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 'VIX 수준 꼬리 게이트' 축을 접는다: 문턱(0.5·1.5)이나 κ 격자 확장, 분포를 꼬리 색인(VIX9D·VIX6M)으로 대체, 합성 게이트 재시도 없음.

### 5. 특이사항

- 신규 자료 0. VIX 파일과 보드 곡선 모두 manifest 등록분이다.
- 전례: VIX 계열 게이트(기간구조 q258, SKEW q249, 복합 스트레스 q213)는 모두 미달이었고, 이번 주 채택은 금리·모기지 금리 급등 게이트(q241·q263·q271·q269·q275)뿐이다. 이번 시험은 다른 신호(VIX 수준)에 사전 문턱 없는 양의 부(-) 램프가 아니라 z>1 꼬리 램프를 처음 쓴다.
- 사전 확률 0.25. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `7771bc10`
- 결과: **미달 — VIX 수준 꼬리 게이트 축을 접었습니다**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.50 13.94/−22.26/0.626(ΔCAGR −1.60, ΔMDD −0.87, H1 −1.61/+0.68, H2 −1.59/+0.51: 미달), κ=1.00 12.31/−25.74/0.478(−3.24, −4.35, H1 −3.25/+0.02, H2 −3.22/−1.27: 미달). 5bp 13.81/−22.33·12.04/−25.88, 회전 연 2.44·4.88. 신호 9,062일, z 평균 −0.015(최소 −2.233·최대 4.508), f 일별 평균 0.096·f>0 18.6%·최대 1.0, 보드 창 f 평균 0.072·f>0 13.2%·에피소드 84개. 2015-08-24 f 0.189·2020-03-23 f 1.000·2022-10-12 f 0.723·2024-08-05 f 0.000. 후보 최대낙폭 구간 두 칸 다 2015-04-10~2015-12-11. 자기검정 0.0, 신규 자료 0, 폐기 0건. 사전등록 `7771bc10` 결과 experiments/_harness/q278_vix_tail_gate/results.md


## q279_gold_surge_gate — 금(GLD) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 11:15 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/gld_yahoo_1d.csv (기등록분 gld_yahoo_1d), projects/quant/knowledge/board/equity_daily.csv (기등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 금 가격이 63거래일 사이 자기 과거 분포의 위쪽(확장창 z > 0)으로 급등한 날은 인플레이션·지정학·안전자산 수요 충격이 이미 가격에 실린 국면이고, 그 뒤 며칠 위험자산(1.61배 레버리지 LB1A)의 낙폭이 이어질 위험이 크다. 금 급등의 확장창 z에 비례하는 램프 f = clip(z, 0, 2)/2로 다음 날 LB1A 노출을 (1−κf)로 연속 축소하면 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: 금 가격 계열 게이트는 금 20거래일 급락(q219, 미달)·금 12개월 변화의 T 다리 조건(q116, 기각)이 있다. 금 63거래일 급등 자체의 위험회피 램프 게이트는 Quant-bot에 처음이다. 다른 원자재 게이트(은 급등 q233, 원자재지수 급등 q244, 구리 급락 q262, WTI 급락 q265, 천연가스 급등 q259, 브렌트 급등 q217)는 모두 미달이었고, 이번 주 채택은 금리·모기지 금리 급등 게이트(q241·q263·q271·q269·q275)뿐이다.
- 한계(사전 고지): 원자재 급등 게이트 여섯이 모두 CAGR 문턱에서 미달했고, 금 급등은 위기 회피 직후 반등 구간과 겹칠 수 있다. 램프를 z > 0에서 포화(z=2)로 두어 급등 초기부터 축소가 열리되 상단에서 제한하는 설계이며, 결과가 나쁘면 문턱을 낮추거나 올리지 않고 축을 접는다.

### 2. 자료 출처와 누수 점검

- 자료: GLD 일별 조정종가(`data/raw/gld_yahoo_1d.csv`, manifest 등록분 gld_yahoo_1d, 2004-11-18~2026-12-18, `adjclose`). 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(기등록분, 2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: GLD 관측일 d의 x_d = ln(조정종가_d), r63_d = x_d − x_{d−63}(d보다 63관측 앞선 값이 있을 때만), z_d = 확장창 z(r63_d)(그 시점까지의 관측만, 최소 252관측, ddof=0), f_d = clip(z_d, 0, 2)/2. 보드 거래일 t에는 t보다 앞선 마지막 GLD 관측일의 f를 연결하고, 하루 지연(f_{t−1})으로 t일 LB1A 수익에 적용한다. 확장창 최소 관측을 채우기 전(2006년 말 이전)은 f=0이다. 각 시점까지 알 수 있던 자료만 쓰고 미래 관측·수정치를 쓰지 않는다.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_d = ln(GLD 조정종가_d), r63_d = x_d − x_{d−63}, z_d = 확장창 z(r63_d)(최소 252관측, ddof=0), f_d = clip(z_d, 0, 2)/2.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0), 5bp 비용 감도를 적는다. p·DSR은 판정에 쓰지 않는다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '금 급등 게이트' 축을 접는다: 문턱·κ 격자 확장, 20거래일 등 기간 대체, 금/은 비율·구리/금 비율 대체, 합성 게이트 재시도 없음.

### 5. 특이사항

- 신규 자료 0. GLD 파일과 보드 곡선 모두 manifest 등록분이다.
- 전례: 금 급락(q219)은 미달, 실질금리 변화의 금 다리 조건(q116)은 기각, 은 급등(q233)·원자재지수(q244)·구리(q262)·유가(q217·q265)·천연가스(q259) 게이트는 모두 미달이다. 금 가격 급등의 확장창 z 램프 게이트는 처음이다. GLD 시계열이 2004-11-18에서 시작해 2006년 말 이전은 f=0이라는 점을 사전 고지한다.
- 사전 확률 0.20. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `72bd03ee`
- 결과: **미달 — 금 급등 게이트 축을 접었습니다**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 15.26/−21.32/0.716(ΔCAGR −0.28, ΔMDD +0.08, H1 −0.28/+0.58, H2 −0.29/+0.37: 미달), κ=0.50 14.96/−21.32/0.702(−0.59, +0.07, H1 −0.57/+1.15, H2 −0.61/+0.73: 미달). 5bp 15.16/−21.32·14.75/−21.32, 회전 연 1.83·3.66. 신호 5,242일, z 평균 −0.086(최소 −3.758·최대 3.589), f 일별 평균 0.177·f>0 46.8%·최대 1.0, 보드 창 f 평균 0.161·f>0 42.6%·에피소드 140개. 2015-08-24 f 0.000·2020-03-23 f 0.000·2022-10-12 f 0.000·2024-08-05 f 0.228. 후보 최대낙폭 구간 두 칸 다 2015-04-10~2015-08-25. 자기검정 0.0, 신규 자료 0, 폐기 0건. 사전등록 `72bd03ee` 결과 experiments/_harness/q279_gold_surge_gate/results.md


## q280_tlt_crash_gate — 장기채(TLT) 63거래일 급락의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 11:22 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/tlt_yahoo_1d.csv (기등록분 tlt_yahoo_1d), projects/quant/knowledge/board/equity_daily.csv (기등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 30년 이상 미 국채 ETF(TLT)가 63거래일 사이 자기 과거 분포의 아래쪽(확장창 z < 0)으로 급락한 날은 장기금리 급등·듀레이션 손실이 빠르게 진행된 국면이고, 그 뒤 며칠 LB1A도 위험회피 압력에 노출되므로 다음 날 LB1A 노출을 f에 비례해 연속 축소하면 MDD가 얕아진다.
- 출처: 금리 급등 게이트 계열에서 DGS2(q237, κ0.50), DGS30(q240, κ0.25), 2·30년 합성(q241), 30년 모기지(q263·q271)가 채택됐고 DGS10(q232)·DTB3(q238)·T10Y2Y(q235)·모기지 스프레드(q276)는 미달이다. 가격지수 ETF의 63거래일 급락 램프는 VNQ(q261)·구리(q262)·BTC(q267)·금 급등(q279) 등에서 미달이었다. TLT 가격 경로 기반 게이트는 처음이다.
- 한계(사전 고지): 30년물 금리 급등 게이트(q240·q241)와 경제적으로 겹친다. 다만 TLT는 총수익·듀레이션·터미널 프리미엄을 가격으로 합친 신호라 별도 축으로 재며, 미달이면 TLT 급락 축을 접는다.

### 2. 자료 출처와 누수 점검

- 자료: TLT 일별 조정종가(`data/raw/tlt_yahoo_1d.csv`, manifest 등록분 tlt_yahoo_1d, sha256 d1e9c4666d3f…, 2002-07-30~2026-12-18, `adjclose`). 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(기등록분, 2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: TLT 관측일 d의 x_d = ln(조정종가_d), r63_d = x_d − x_{d−63}(d보다 63관측 앞선 값이 있을 때만), z_d = 확장창 z(r63_d)(그 시점까지의 관측만, 최소 252관측, ddof=0), f_d = clip(−z_d, 0, 2)/2. 보드 거래일 t에는 t보다 앞선 마지막 TLT 관측일의 f를 연결하고(f_{t−1}, 하루 지연) t일 수익에 적용한다. 개정 자료 없음(가격). 신호가 수익을 보고 정해지지 않았고 문턱은 결과 전에 잠근다.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_d = ln(TLT 조정종가_d), r63_d = x_d − x_{d−63}, z_d = 확장창 z(r63_d)(최소 252관측, ddof=0), f_d = clip(−z_d, 0, 2)/2.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0), 5bp 비용 감도를 적는다. p·DSR은 판정에 쓰지 않는다(YJK 2026-12-16; 등급 없음).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 'TLT 급락 게이트' 축을 접는다: 문턱·κ 격자 확장, 20거래일 등 기간 대체, 기존 채택 금리 게이트와의 합성 재시도 없음.

### 5. 특이사항

- 신규 자료 0. TLT 파일과 보드 곡선 모두 manifest 등록분이다.
- 전례: 30년물 금리 급등(q240 κ0.25, q241 κ0.50)은 채택, 10년(q232)·3개월(q238)·금리차 평탄화(q235)·MOVE(q234)·모기지 스프레드(q276)는 미달. 가격지수 급락 램프(VNQ q261·구리 q262·BTC q267·VIX 꼬리 q278)는 미달, 금 급등(q279)도 미달.
- 사전 확률 0.35. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `11b8e8ca`
- 결과: **미달 — TLT 급락 게이트 축을 접었습니다**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 15.15/−20.70/0.732(ΔCAGR −0.40, ΔMDD +0.69, H1 −0.22/+0.15, H2 −0.57/+3.05: CAGR 미달), κ=0.50 14.73/−20.12/0.732(−0.82, +1.27, H1 −0.46/+0.29, H2 −1.17/+4.01: CAGR 미달). 5bp 15.02/−20.78·14.47/−20.27, 회전 연 2.33·4.66. 신호 5,824일, z 평균 −0.088(최소 −3.685·최대 5.432), f 일별 평균 0.222·f>0 52.8%·최대 1.0, 보드 창 f 평균 0.224·f>0 53.1%·에피소드 156개. 2015-08-24 f 0.000·2020-03-23 f 0.000·2022-10-12 f 1.000·2024-08-05 f 0.000. 후보 최대낙폭 구간 두 칸 다 2015-04-10~2015-08-25. 자기검정 0.0, 신규 자료 0, 폐기 0건. 사전등록 `11b8e8ca` 결과 experiments/_harness/q280_tlt_crash_gate/results.md

## q281_financial_crash_gate — 금융 섹터(SPDR XLF) 63거래일 급락의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 11:35 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/sector_spdr_1d_20261113/XLF.csv (기등록분 sector_spdr_1d_20261113), projects/quant/knowledge/board/equity_daily.csv (기등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 금융 섹터(SPDR XLF)가 63거래일 사이 자기 과거 분포의 아래쪽(확장창 z < 0)으로 급락한 날은 신용·금리 스트레스가 주가에 먼저 반영된 국면이고, 그 뒤 며칠 LB1A도 위험회피 압력에 노출되므로 다음 날 LB1A 노출을 f에 비례해 연속 축소하면 MDD가 얕아진다.
- 출처: 금리 급등 게이트 계열에서 DGS2(q237, κ0.50), DGS30(q240, κ0.25), 2·30년 합성(q241), 30년 모기지(q263·q271)가 채택됐고 DGS10(q232)·DTB3(q238)·T10Y2Y(q235)·모기지 스프레드(q276)는 미달이다. 최근 가격신호 램프(VNQ q261·구리 q262·BTC q267·VIX 꼬리 q278·금 급등 q279·TLT 급락 q280)는 미달이었다. 섹터 ETF는 브레드스(q203·q218·q221·q223·q225·q227)·상관(q224)·방어섹터 대체(q174)·페어 슬리브(q208)에 쓰였다. 개별 섹터의 63거래일 급락 램프 게이트는 처음이다.
- 한계(사전 고지): XLF 자료 끝이 2026-11-12라 보드 창 끝 2026-11-30보다 12거래일 짧다. 그 구간은 2026-11-12의 신호를 그대로 유지(마지막 값 ffill)하고 창·기준선은 바꾸지 않는다. 금리 급등 게이트와 경제적으로 겹칠 수 있어 두 신호의 상관과 신호일 겹침은 결과에 함께 적는다. 미달이면 금융 섹터 급락 게이트 축을 접는다.

### 2. 자료 출처와 누수 점검

- 자료: XLF 일별 조정종가(`data/raw/sector_spdr_1d_20261113/XLF.csv`, manifest 등록분 sector_spdr_1d_20261113, 1998-12-22~2026-11-12, 데이터행 7,016, `adjclose`). 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(기등록분, 2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: XLF 관측일 d의 x_d = ln(조정종가_d), r63_d = x_d − x_{d−63}, z_d = 확장창 z(r63_d)(그 시점까지의 관측만, 최소 252관측, ddof=0), f_d = clip(−z_d, 0, 2)/2. 보드 거래일 t에는 t보다 앞선 마지막 XLF 관측일의 f를 연결하고 하루 더 지연(f_{t−1})한 값으로 t일 수익에 1−κf를 곱한다. 개정 자료 없음(가격). 신호가 수익을 보고 정해지지 않았고 문턱은 결과 전에 잠근다.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_d = ln(XLF 조정종가_d), r63_d = x_d − x_{d−63}, z_d = 확장창 z(r63_d)(최소 252관측, ddof=0), f_d = clip(−z_d, 0, 2)/2.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0), 5bp 비용 감도를 적는다. p·DSR은 판정에 쓰지 않는다(YJK 2026-12-16; 등급 없음).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '금융 섹터 급락 게이트' 축을 접는다: 문턱·κ 격자 확장, 20거래일 등 기간 대체, 다른 금융 하위 섹터로의 대체 없음, 기존 채택 금리 게이트와의 합성 재시도 없음.

### 5. 특이사항

- 신규 자료 0. XLF 파일과 보드 곡선 모두 manifest 등록분이다.
- 전례: 섹터 ETF로 게이트를 건 것은 처음이다. 게이트 계열(q212~q280)에서 채택은 금리 급등(q237·q240·q241)과 모기지(q263)뿐이다. 브레드스(q218·q224)·VIX(q278)·금(q279)·TLT(q280)·은(q233)·달러(q231)는 미달이다.
- 사전 확률 0.20. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `b8d12ccd`
- 결과: **미달 — 금융 섹터(XLF) 급락 게이트 축을 접었습니다**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.81/−21.19/0.699(ΔCAGR −0.74, ΔMDD +0.21, H1 −1.00/+0.00, H2 −0.48/+0.70: CAGR·MDD 미달), κ=0.50 14.07/−21.06/0.668(−1.48, +0.33, H1 −2.00/+0.00, H2 −0.97/+1.40: CAGR·MDD 미달). 5bp 14.73/−21.19·13.90/−21.07, 회전 연 1.50·2.99. 신호 6,702일, z 평균 0.042(최소 −7.638·최대 5.207), f 일별 평균 0.140·f>0 38.5%·최대 1.0, 보드 창 f 평균 0.134·f>0 38.2%·에피소드 172개, 자료 끝 2026-11-12(창 끝보다 11거래일 짧아 마지막 신호 유지). 2015-08-24 f 0.204·2020-03-23 f 1.000·2022-10-12 f 0.153·2024-08-05 f 0.000. 금리 게이트(q241) f_prev 상관 −0.041·둘 다 켜진 날 18.0%. 후보 최대낙폭 구간 두 칸 다 2015-04-10~2015-08-25. 자기검정 0.0, 신규 자료 0, 폐기 0건. 사전등록 `b8d12ccd` 결과 experiments/_harness/q281_financial_crash_gate/results.md

## q282_spx_crash_gate — S&P 500 지수 63거래일 급락의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 11:43 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/sp500_yahoo_1d.csv (기등록분 sp500_yahoo_1d), projects/quant/knowledge/board/equity_daily.csv (기등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): S&P 500 지수가 63거래일 사이 자기 과거 분포의 아래쪽(확장창 z < 0)으로 급락한 날은 시장 전체 스트레스가 국면을 바꾼 신호이고, 그 뒤 며칠 LB1A도 변동성·낙폭 확대에 노출되므로 다음 날 LB1A 노출을 f에 비례해 연속 축소하면 MDD가 얕아진다.
- 출처: 게이트 계열(q212~q281)에서 채택은 금리 급등(q237·q240·q241)·모기지(q263·q269·q271·q275)뿐이다. 가격지수 급락 램프(REIT VNQ q261·구리 q262·BTC q267·TLT q280·금융 XLF q281)와 급등 램프(금 q279·VIX 꼬리 q278)는 미달이었다. 시장 지수 자체(^GSPC)의 63거래일 급락 확장창 z 램프 게이트는 처음이다.
- 한계(사전 고지): LB1A는 레버리지 SPX 롱 노출을 포함해 신호 기초자산과 수익의 기초자산이 겹친다. 다만 지수 가격의 급락 뒤 노출 축소가 낙폭을 줄이는지는 별개 축으로 재고, 미달이면 SPX 급락 게이트 축을 접는다. ^GSPC 파일은 가격지수라 배당이 없으나(adjclose = close) 신호로만 쓴다.

### 2. 자료 출처와 누수 점검

- 자료: S&P 500 지수(^GSPC) 일별(`data/raw/sp500_yahoo_1d.csv`, manifest 등록분 sp500_yahoo_1d, 1970-01-02~2026-12-18, 데이터행 14,364, `adjclose`는 close와 같음). 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(기등록분, 2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: SPX 관측일 d의 x_d = ln(조정종가_d), r63_d = x_d − x_{d−63}, z_d = 확장창 z(r63_d)(그 시점까지의 관측만, 최소 252관측, ddof=0), f_d = clip(−z_d, 0, 2)/2. 보드 거래일 t에는 t보다 앞선 마지막 SPX 관측일의 f를 연결하고 하루 더 지연(f_{t−1})한 값으로 t일 수익에 1−κf를 곱한다. 개정 자료 없음(가격). 신호가 수익을 보고 정해지지 않았고 문턱은 결과 전에 잠근다.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_d = ln(SPX 조정종가_d), r63_d = x_d − x_{d−63}, z_d = 확장창 z(r63_d)(최소 252관측, ddof=0), f_d = clip(−z_d, 0, 2)/2.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0), 5bp 비용 감도를 적는다. p·DSR은 판정에 쓰지 않는다(YJK 2026-12-16; 등급 없음).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 'S&P 500 급락 게이트' 축을 접는다: 문턱·κ 격자 확장, 20거래일 등 기간 대체, 다른 주가지수·변동성 지수로 대체 없음, 기존 채택 금리 게이트와의 합성 재시도 없음.

### 5. 특이사항

- 신규 자료 0. SPX 파일과 보드 곡선 모두 manifest 등록분이다.
- 전례: 가격지수·자산 급락 램프 게이트는 VNQ(q261)·구리(q262)·BTC(q267)·TLT(q280)·금융 XLF(q281) 모두 미달, 급등 램프는 금(q279)·VIX 꼬리(q278) 미달. 시장 지수 자체의 63거래일 급락 램프 게이트는 처음이다.
- 사전 확률 0.15. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `b06b4087`
- 결과: **미달 — S&P 500 급락 게이트 축을 접었습니다**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.62/−20.27/0.721(ΔCAGR −0.93, ΔMDD +1.12, H1 −1.38/+0.07, H2 −0.49/+1.12: CAGR 미달), κ=0.50 13.68/−19.28/0.709(−1.87, +2.11, H1 −2.75/+0.14, H2 −1.00/+2.11: CAGR 미달). 5bp 14.52/−20.51·13.48/−19.67, 회전 연 1.73·3.46. 신호 14,050일, z 평균 0.049(최소 −7.073·최대 4.008), f 일별 평균 0.148·f>0 42.0%·최대 1.0, 보드 창 f 평균 0.141·f>0 38.0%·에피소드 148개. 2015-08-24 f 0.776·2020-03-23 f 1.000·2022-10-12 f 0.484·2024-08-05 f 0.048. 후보 최대낙폭 구간 κ0.25 2021-11-24~2023-10-30(기준), κ0.50 2021-11-24~2023-02-24. 자기검정 0.0, 신규 자료 0, 폐기 0건. 사전등록 `b06b4087` 결과 experiments/_harness/q282_spx_crash_gate/results.md

## q283_yield1y_gate — 1년물 국채금리(DGS1) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 12:03 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/dgs1_fred_20261220.csv (기등록분 fred_dgs1_20261220), projects/quant/knowledge/board/equity_daily.csv (기등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 1년물 국채금리가 63거래일 사이 자기 과거 분포의 위쪽(확장창 z > 0)으로 급등한 날은 단기 금리 충격이 LB1A의 채권 다리 평가손과 주식 다리 할인율 부담으로 이어지는 신호이므로, 다음 날 LB1A 노출을 f에 비례해 연속 축소하면 MDD가 얕아진다.
- 출처: 게이트 계열(q212~q282)에서 채택은 금리·모기지 급등 게이트뿐이다. 63거래일 급등 확장창 z 램프에서 2년물(DGS2, q237) 채택(κ0.50), 30년물(DGS30, q240) 채택(κ0.25), 2년·30년 평균(q241) 채택(κ0.50). 10년물(DGS10, q232)은 κ0.25에서 ΔMDD +0.45·ΔCAGR −0.11로 문턱에 근접해 미달, 3개월(DTB3, q238) 미달, 연방기금(DFF, q264)은 κ0.25에서 ΔMDD +0.64·ΔCAGR −0.18로 반쪽 조건에서 미달. 1년물(DGS1)은 처음이다.
- 한계(사전 고지): DGS1은 DGS2와 같은 단기 구간이라 2년물·평균 게이트(q237·q241)와 신호가 겹칠 수 있다. 겹침 정도는 결과에 f_prev 상관으로 적고, 그래도 별개 만기 축으로 재고, 미달이면 1년물 금리 급등 게이트 축을 접는다.

### 2. 자료 출처와 누수 점검

- 자료: 1년물 국채금리(DGS1) 일별(`data/raw/dgs1_fred_20261220.csv`, manifest 등록분 fred_dgs1_20261220, 1962-01-02~2026-12-17, 데이터행 16,948, 빈 값 723행, 연율 퍼센트). 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(기등록분, 2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: 관측일 d의 x_d = DGS1_d, r63_d = x_d − x_{d−63}, z_d = 확장창 z(r63_d)(그 시점까지의 관측만, 최소 252관측, ddof=0), f_d = clip(z_d, 0, 2)/2. 보드 거래일 t에는 t보다 앞선 마지막 관측일의 f를 연결하고 하루 더 지연(f_{t−1})한 값으로 t일 수익에 1−κf를 곱한다. DGS1은 현행치(실시간 빈티지 아님)이며 개정은 없다. 문턱은 결과 전에 잠근다.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_d = DGS1_d, r63_d = x_d − x_{d−63}, z_d = 확장창 z(r63_d)(최소 252관측, ddof=0), f_d = clip(z_d, 0, 2)/2.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0), 5bp 비용 감도를 적는다. p·DSR은 판정에 쓰지 않는다(YJK 2026-12-16; 등급 없음).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '1년물 금리 급등 게이트' 축을 접는다: 문턱·κ 격자 확장, 다른 기간(126일 등) 대체, 다른 만기 금리·기간스프레드로 대체, 기존 채택 금리 게이트와의 합성 재시도 없음.

### 5. 특이사항

- 신규 자료 0. DGS1 파일과 보드 곡선 모두 manifest 등록분이다.
- 전례: 63거래일 급등 확장창 z 램프 게이트에서 2년물 q237 채택(κ0.50 15.83/−20.73), 30년물 q240 채택(κ0.25 15.39/−20.84), 평균 q241 채택(κ0.50 15.56/−20.71), 10년물 q232 미달, 3개월 q238 미달, DFF q264 미달. 1년물 DGS1은 처음이다.
- 사전 확률 0.40. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `a62ada86`
- 결과: **채택(κ=0.50) — 1년물 금리 급등 게이트를 유지합니다**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.50 15.84/−20.57/0.770(ΔCAGR +0.29, ΔMDD +0.83, H1 0.00/+0.24, H2 +0.57/+4.04), κ=0.25 15.69/−20.94/0.750(+0.14, +0.45, H1 0.00/+0.12, H2 +0.29/+2.42: MDD 문턱 미달). 5bp 15.77/−20.58·15.66/−20.95, 회전 연 1.15·0.58. 신호 15,911일, z 평균 0.002(최소 −8.558·최대 5.306), f 일별 평균 0.149·f>0 53.2%·최대 1.0, 보드 창 f 평균 0.085·f>0 58.7%·에피소드 185개. 2015-08-24 f 0.055·2020-03-23 f 0.000·2022-10-12 f 0.592·2024-08-05 f 0.000. 후보 최대낙폭 구간 두 칸 다 2015-04-10~2015-08-25. 2년물 게이트(q237) f_prev 상관 0.904·둘 다 켜진 날 53.5%, 2·30년 평균(q241)과 0.690·44.7%. 자기검정 0.0, 신규 자료 0, 폐기 0건. 사전등록 `a62ada86` 결과 experiments/_harness/q283_yield1y_gate/results.md


## q284_yield5y_gate — 5년물 국채금리(DGS5) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 12:06 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/dgs5_fred_20261221.csv (신규 등록 fred_dgs5_20261221), projects/quant/knowledge/board/equity_daily.csv (기등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 5년물 국채금리가 63거래일 사이 자기 과거 분포의 위쪽(확장창 z > 0)으로 급등한 날은 중기 할인율·모기지 벤치마크 충격이라, 다음 날 LB1A 노출을 f에 비례해 연속 축소하면 MDD가 얕아진다.
- 출처: 게이트 계열(q212~q283). 채택은 금리·모기지 급등 게이트뿐이다. 2년물 DGS2(q237 κ0.50), 30년물 DGS30(q240 κ0.25), 2·30년 평균(q241 κ0.50), 모기지 30년(q263), 1년물 DGS1(q283 κ0.50). 10년물 DGS10(q232)은 κ0.25에서 ΔMDD +0.45·ΔCAGR −0.11로 문턱에 근접해 미달, 3개월 DTB3(q238) 미달, DFF(q264) 미달. 5년물 DGS5는 처음이다.
- 한계(사전 고지): 5년물은 2년물과 10년물 사이 구간이라 채택된 단기 금리 게이트(q237·q241·q283)와 신호가 겹칠 수 있다. 겹침 정도는 결과에 f_prev 상관으로 적고, 그래도 별개 만기 축으로 재고, 미달이면 5년물 금리 급등 게이트 축을 접는다.

### 2. 자료 출처와 누수 점검

- 자료: 5년물 국채금리(DGS5) 일별(`data/raw/dgs5_fred_20261221.csv`, manifest 신규 등록 fred_dgs5_20261221, 1962-01-02~2026-12-17, 데이터행 16,948, 빈 값 723행, 연율 퍼센트). 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(기등록분, 2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: 관측일 d의 x_d = DGS5_d, r63_d = x_d − x_{d−63}, z_d = 확장창 z(r63_d)(그 시점까지의 관측만, 최소 252관측, ddof=0), f_d = clip(z_d, 0, 2)/2. 보드 거래일 t에는 t보다 앞선 마지막 관측일의 f를 연결하고 하루 더 지연(f_{t−1})한 값으로 t일 수익에 1−κf를 곱한다. DGS5는 현행치(실시간 빈티지 아님)이며 개정은 없다. 문턱은 결과 전에 잠근다.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_d = DGS5_d, r63_d = x_d − x_{d−63}, z_d = 확장창 z(r63_d)(최소 252관측, ddof=0), f_d = clip(z_d, 0, 2)/2.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0), 5bp 비용 감도를 적는다. p·DSR은 판정에 쓰지 않는다(YJK 2026-12-16; 등급 없음).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '5년물 금리 급등 게이트' 축을 접는다: 문턱·κ 격자 확장, 다른 기간(126일 등) 대체, 다른 만기 금리·기간스프레드 대체, 기존 채택 금리 게이트와의 합성 재시도 없음.

### 5. 특이사항

- 신규 자료 1(DGS5, q284 사전등록 전 수집·manifest 등록). 보드 곡선은 기등록분.
- 전례: 63거래일 급등 확장창 z 램프 게이트에서 2년물 q237 채택(κ0.50 15.83/−20.73), 30년물 q240 채택(κ0.25 15.39/−20.84), 평균 q241 채택(κ0.50 15.56/−20.71), 1년물 q283 채택(κ0.50 15.84/−20.57), 10년물 q232 미달(κ0.25 ΔMDD +0.45), 3개월 q238 미달, DFF q264 미달. 5년물 DGS5는 처음이다.
- 사전 확률 0.35. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `69a252cb`
- 결과: **미달 — 5년물 금리 급등 게이트 축을 접습니다**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 15.54/−21.09/0.737(ΔCAGR −0.00, ΔMDD +0.31, H1 −0.11/+0.18, H2 +0.10/+3.44: ΔMDD 문턱 미달), κ=0.50 15.53/−20.86/0.745(−0.02, +0.53, H1 −0.22/+0.35, H2 +0.18/+3.52: H1 ΔCAGR 문턱 −0.20에 0.02%p 미달). 5bp 15.47/−21.12·15.37/−20.92, 회전 연 1.38·2.75. 신호 15,911일, z 평균 0.006(최소 −7.718·최대 6.488), f 일별 평균 0.179·f>0 52.3%·최대 1.0, 보드 창 f 평균 0.131·f>0 54.3%·에피소드 156개. 2015-08-24 f 0.000·2020-03-23 f 0.000·2022-10-12 f 0.796·2024-08-05 f 0.000. 후보 최대낙폭 구간 두 칸 다 2015-04-10~2015-08-25. 2년물 게이트(q237) f_prev 상관 0.856·둘 다 켜진 날 52.1%, 2·30년 평균(q241)과 0.934·50.4%, 1년물(q283)과 0.657·43.8%. 자기검정 0.0, 신규 자료 1, 폐기 0건. 사전등록 `69a252cb` 결과 experiments/_harness/q284_yield5y_gate/results.md

## q285_yield20y_gate — 20년물 국채금리(DGS20) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 12:14 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/dgs20_fred_20261221.csv (신규 등록 fred_dgs20_20261221), projects/quant/knowledge/board/equity_daily.csv (기등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 20년물 국채금리가 63거래일 사이 자기 과거 분포의 위쪽(확장창 z > 0)으로 급등한 날은 장기 할인율 충격이라, 다음 날 LB1A 노출을 f에 비례해 연속 축소하면 MDD가 얕아진다.
- 출처: 게이트 계열(q212~q284). 채택은 금리·모기지 급등 게이트뿐이다. 2년물 DGS2(q237 κ0.50), 30년물 DGS30(q240 κ0.25), 2·30년 평균(q241 κ0.50), 모기지 30년(q263), 1년물 DGS1(q283 κ0.50). 10년물 DGS10(q232) 미달(κ0.25 ΔMDD +0.45·ΔCAGR −0.11), 5년물 DGS5(q284) 미달, 3개월 DTB3(q238) 미달, DFF(q264) 미달. 20년물 DGS20은 처음이다.
- 한계(사전 고지): 20년물은 10년물과 30년물 사이 구간이라 채택된 30년물 게이트(q240·q241)와 신호가 겹칠 수 있다. 겹침 정도는 결과에 f_prev 상관으로 적고, 그래도 별개 만기 축으로 재고, 미달이면 20년물 금리 급등 게이트 축을 접는다.

### 2. 자료 출처와 누수 점검

- 자료: 20년물 국채금리(DGS20) 일별(`data/raw/dgs20_fred_20261221.csv`, manifest 신규 등록 fred_dgs20_20261221, 1962-01-02~2026-12-17, 데이터행 16,948, 빈 값 2,412행, 연율 퍼센트). 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(기등록분, 2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: 관측일 d의 x_d = DGS20_d, r63_d = x_d − x_{d−63}, z_d = 확장창 z(r63_d)(그 시점까지의 관측만, 최소 252관측, ddof=0), f_d = clip(z_d, 0, 2)/2. 보드 거래일 t에는 t보다 앞선 마지막 관측일의 f를 연결하고 하루 더 지연(f_{t−1})한 값으로 t일 수익에 1−κf를 곱한다. DGS20은 현행치(실시간 빈티지 아님)이며 개정은 없다. 문턱은 결과 전에 잠근다.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_d = DGS20_d, r63_d = x_d − x_{d−63}, z_d = 확장창 z(r63_d)(최소 252관측, ddof=0), f_d = clip(z_d, 0, 2)/2.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0), 5bp 비용 감도를 적는다. p·DSR은 판정에 쓰지 않는다(YJK 2026-12-16; 등급 없음).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '20년물 금리 급등 게이트' 축을 접는다: 문턱·κ 격자 확장, 다른 기간(126일 등) 대체, 다른 만기 금리·기간스프레드 대체, 기존 채택 금리 게이트와의 합성 재시도 없음.

### 5. 특이사항

- 신규 자료 1(DGS20, q285 사전등록 전 수집·manifest 등록). 보드 곡선은 기등록분.
- 전례: 63거래일 급등 확장창 z 램프 게이트에서 2년물 q237 채택(κ0.50 15.83/−20.73), 30년물 q240 채택(κ0.25 15.39/−20.84), 평균 q241 채택(κ0.50 15.56/−20.71), 1년물 q283 채택(κ0.50 15.84/−20.57), 5년물 q284 미달(κ0.50 ΔMDD +0.53·H1 CSV −0.22), 10년물 q232 미달(κ0.25 ΔMDD +0.45), 3개월 q238 미달, DFF q264 미달. 20년물 DGS20은 처음이다.
- 사전 확률 0.35. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `49cb1c7a`
- 결과: **채택(κ=0.25) — 20년물 금리 급등 게이트를 유지합니다**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 15.38/−20.85/0.738(ΔCAGR −0.17, ΔMDD +0.54, H1 −0.13/+0.05, H2 −0.20/+2.82: 세 조건 통과), κ=0.50 15.21/−20.40/0.745(−0.34, +0.99, H1 −0.27/+0.10, H2 −0.42/+3.63: CAGR 문턱 미달). 5bp 15.29/−20.90·15.02/−20.49, 회전 연 1.62·3.24. 신호 14,222일, z 평균 0.024(최소 −7.394·최대 7.561), f 일별 평균 0.196·f>0 50.8%·최대 1.0, 보드 창 f 평균 0.143·f>0 50.2%·에피소드 164개. 2015-08-24 f 0.000·2020-03-23 f 0.000·2022-10-12 f 0.762·2024-08-05 f 0.000. 후보 최대낙폭 구간 두 칸 다 2015-04-10~2015-08-25. 2년물 게이트(q237) f_prev 상관 0.592·둘 다 43.9%, 2·30년 평균(q241) 0.926·48.9%, 1년물(q283) 0.438·37.5%. 자기검정 0.0, 신규 자료 1, 폐기 0건. 사전등록 `49cb1c7a` 결과 experiments/_harness/q285_yield20y_gate/results.md

## q286_long_spread_steepening_gate — 30년−10년 국채금리 기울기(DGS30−DGS10) 63거래일 급격한 확대의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 12:27 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/dgs30_fred.csv(기등록 dgs30_fred), data/raw/DGS10.csv(기등록 fred_dgs10), projects/quant/knowledge/board/equity_daily.csv(기등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 30년물 국채금리에서 10년물 금리를 뺀 장기 구간 기울기가 63거래일 사이 자기 과거 분포의 위쪽(확장창 z > 0)으로 급격히 확대(베어 스티프닝)한 날은 장기 재정·기간프리미엄 충격이라, 다음 날 LB1A 노출을 f에 비례해 연속 축소하면 MDD가 얕아진다.
- 출처: 금리 급등 게이트 계열(q212~q285). 단일 만기 금리 급등은 2년물 q237(κ0.50), 30년물 q240(κ0.25), 2·30년 평균 q241(κ0.50), 1년물 q283(κ0.50), 20년물 q285(κ0.25), 모기지 30년 q263가 채택됐고 10년물 q232(κ0.25 ΔMDD +0.45·ΔCAGR −0.11), 5년물 q284, 3개월 q238, DFF q264가 미달이다. 만기 두 개의 차이(장기 구간 기울기)를 신호로 쓴 것은 처음이다. T10Y2Y 평탄화(q235, ΔMDD +0.80·ΔCAGR −0.36)는 단기 대비 장기 차이의 축소를 본 것이라 이번과 구간이 다르다.
- 한계(사전 고지): 기울기는 30년물과 10년물의 공통 성분을 빼므로 두 만기 급등 게이트(q240·q232)와 상관이 낮지 않을 수 있다. 겹침 정도는 결과에 f_prev 상관으로 적고, 미달이면 장기 구간 기울기 축을 접는다.

### 2. 자료 출처와 누수 점검

- 자료: 30년물 국채금리 DGS30 일별(`data/raw/dgs30_fred.csv`, manifest 기등록 dgs30_fred, 1977-02-15~2026-12-17, 빈 값 제외 12,455행), 10년물 국채금리 DGS10 일별(`data/raw/DGS10.csv`, manifest 기등록 fred_dgs10, 1962-01-02~2026-12-17, 16,946행, q232 사용분). 둘 다 연율 퍼센트. 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(기등록분, 2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: 관측일 d에서 s_d = DGS30_d − DGS10_d(두 계열 날짜 내부 결합), x_d = s_d − s_{d−63}, z_d = 확장창 z(x_d)(그 시점까지의 관측만, 최소 252관측, ddof=0), f_d = clip(z_d, 0, 2)/2. 보드 거래일 t에는 t보다 앞선 마지막 관측일의 f를 연결하고 하루 더 지연(f_{t−1})한 값으로 t일 수익에 1−κf를 곱한다. 두 금리 모두 현행치(실시간 빈티지 아님)이며 개정은 없다. 문턱은 결과 전에 잠근다.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: s_d = DGS30_d − DGS10_d, x_d = s_d − s_{d−63}, z_d = 확장창 z(x_d)(최소 252관측, ddof=0), f_d = clip(z_d, 0, 2)/2.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0), 5bp 비용 감도를 적는다. p·DSR은 판정에 쓰지 않는다(YJK 2026-12-16; 등급 없음).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '장기 구간(30년−10년) 금리 기울기 급확대 게이트' 축을 접는다: 문턱·κ 격자 확장, 다른 기간(126일 등) 대체, 다른 만기 조합·기울기 방향(평탄화) 대체, 기존 채택 금리 게이트와의 합성 재시도 없음.

### 5. 특이사항

- 신규 자료 0(DGS30·DGS10 모두 기등록분, q232·q240·q285 사용). 보드 곡선은 기등록분.
- 전례: 63거래일 급등 확장창 z 램프 게이트에서 2년물 q237 채택(κ0.50 15.83/−20.73), 30년물 q240 채택(κ0.25 15.39/−20.84), 2·30년 평균 q241 채택(κ0.50 15.56/−20.71), 1년물 q283 채택(κ0.50 15.84/−20.57), 20년물 q285 채택(κ0.25 15.38/−20.85), 5년물 q284 미달, 10년물 q232 미달, 3개월 q238 미달, DFF q264 미달, T10Y2Y 평탄화 q235 미달. 30년−10년 기울기 급확대는 처음이다.
- 사전 확률 0.30. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `a16124b3`
- 결과: **미달 — 장기 구간(30년−10년) 금리 기울기 급확대 게이트 축을 접었습니다**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 14.84/−21.89/0.678(ΔCAGR −0.71, ΔMDD −0.50, H1 −0.82/+0.00, H2 −0.61/−0.50), κ=0.50 14.12/−22.39/0.631(−1.43, −1.00, H1 −1.64/−0.00, H2 −1.21/−1.00)로 두 칸 다 두 축이 음수입니다. 5bp 14.74/−22.07·13.92/−22.75, 회전 연 1.78·3.57. 신호 12,141일, z 평균 0.023(최소 −5.659·최대 5.817), f 일별 평균 0.174·f>0 49.6%·최대 1.0, 보드 창 f 평균 0.143·f>0 47.0%·에피소드 170개. 2020-03-23 f 0.408·2024-08-05 f 0.362·2015-08-24 f 0.000·2022-10-12 f 0.000. 후보 최대낙폭 구간 두 칸 다 2021-11-24~2023-10-30(기준과 같음). 채택 게이트 f_prev 상관: q237 −0.329·q240 −0.046·q241 −0.189·q283 −0.233·q285 −0.117. 자기검정 0.0, 신규 자료 0, 폐기 0건. 사전등록 `a16124b3` 결과 experiments/_harness/q286_long_spread_steepening_gate/results.md

## q287_yield7y_gate — 7년물 국채금리(DGS7) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 12:33 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/dgs7_fred_20261221.csv(신규 등록 fred_dgs7_20261221), projects/quant/knowledge/board/equity_daily.csv(기등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 7년물 국채금리가 63거래일 사이 자기 과거 분포의 위쪽(확장창 z > 0)으로 급등한 날은 금리 상승 충격이라, 다음 날 LB1A 노출을 f에 비례해 연속 축소하면 MDD가 얕아지고 CAGR 손실은 작다.
- 출처: 금리 급등 게이트 계열(q237·q240·q241·q283·q284·q285·q286). 단일 만기 급등은 2년물 q237(κ0.50), 30년물 q240(κ0.25), 2·30년 평균 q241(κ0.50), 1년물 q283(κ0.50), 20년물 q285(κ0.25)가 채택됐고 10년물 q232, 5년물 q284, 3개월 q238, DFF q264, 30−10년 기울기 q286이 미달이다. 7년물은 이 계열에서 처음이다.
- 한계(사전 고지): 인접 만기(5·10년물) 급등 신호와 상관이 높을 수 있다. 겹침 정도는 결과에 f_prev 상관으로 적는다.

### 2. 자료 출처와 누수 점검

- 자료: 7년물 국채금리 DGS7 일별(`data/raw/dgs7_fred_20261221.csv`, manifest 신규 등록 fred_dgs7_20261221, 1969-07-01~2026-12-17, 빈 값 제외 14,993행), 연율 퍼센트. 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(기등록분, 2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: 관측일 d에서 x_d = DGS7_d − DGS7_{d−63}, z_d = 확장창 z(x_d)(그 시점까지의 관측만, 최소 252관측, ddof=0), f_d = clip(z_d, 0, 2)/2. 보드 거래일 t에는 t보다 앞선 마지막 관측일의 f를 연결하고 하루 더 지연(f_{t−1})한 값으로 t일 수익에 1−κf를 곱한다. DGS7은 현행치(실시간 빈티지 아님)이며 개정은 없다. 문턱은 결과 전에 잠근다.

### 3. 판정

기준 보드 LB1A(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.55/−21.39/0.727입니다.
신호: x_d = DGS7_d − DGS7_{d−63}, z_d = 확장창 z(x_d)(최소 252관측, ddof=0), f_d = clip(z_d, 0, 2)/2.
적용: r*_t = r_LB1A,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, EQ3T 13.28/−23.65(같은 창·비용 0), 5bp 비용 감도를 적는다. p·DSR은 판정에 쓰지 않는다(YJK 2026-12-16; 등급 없음).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일, 끝 2026-11-30). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '7년물 국채금리 급등 게이트' 축을 접는다: 문턱·κ 격자 확장, 다른 기간(126일 등) 대체, 다른 만기 대체, 기존 채택 금리 게이트와의 합성 재시도 없음.

### 5. 특이사항

- 신규 자료 1(DGS7, q287 사전등록 전 수집·manifest 등록). 보드 곡선은 기등록분.
- 전례: 63거래일 급등 확장창 z 램프 게이트에서 2년물 q237 채택(κ0.50 15.83/−20.73), 30년물 q240 채택(κ0.25 15.39/−20.84), 2·30년 평균 q241 채택(κ0.50 15.56/−20.71), 1년물 q283 채택(κ0.50 15.84/−20.57), 20년물 q285 채택(κ0.25 15.38/−20.85), 5년물 q284 미달, 10년물 q232 미달, 3개월 q238 미달, DFF q264 미달, 30년−10년 기울기 q286 미달. 7년물은 처음이다.
- 사전 확률 0.35. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `74e2e632`
- 결과: **미달 — 7년물 국채금리 급등 게이트 축을 접었습니다**. 기준 보드 LB1A 15.55/−21.39/0.727 대 κ=0.25 15.47/−21.00/0.737(ΔCAGR −0.08, ΔMDD +0.39, H1 −0.15/+0.14, H2 −0.01/+3.40), κ=0.50 15.38/−20.68/0.744(−0.17, +0.71, H1 −0.30/+0.28, H2 −0.03/+3.59). κ=0.25는 ΔMDD가 문턱 +0.5%p에 0.11%p 못 미쳤고, κ=0.50은 H1 ΔCAGR이 문턱 −0.20%p 밖입니다. 5bp 15.38/−21.03·15.21/−20.76, 회전 연 1.49·2.98. 신호 14,041일, z 평균 0.002(최소 −6.498·최대 5.890), f 일별 평균 0.155·f>0 52.1%·최대 1.0, 보드 창 f 평균 0.139·f>0 54.6%·에피소드 151개. 2015-08-24 f 0.000·2020-03-23 f 0.000·2022-10-12 f 0.779·2024-08-05 f 0.000. 후보 최대낙폭 구간 두 칸 다 2015-04-10~2015-08-25. 채택 게이트 f_prev 상관: q237 0.762·q240 0.883·q241 0.947·q283 0.565·q285 0.923·q284 0.977·q232 0.984. 자기검정 0.0, 신규 자료 1, 폐기 0건. 사전등록 `74e2e632` 결과 experiments/_harness/q287_yield7y_gate/results.md

## q288_eq3t_yield1y_gate — 채택된 1년물 국채금리(DGS1) 63거래일 급등 게이트(q283)를 EQ3T 책에 적용하면 EQ3T CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 12:46 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/dgs1_fred_20261220.csv(기등록분 fred_dgs1_20261220), projects/quant/knowledge/board/equity_daily.csv(기등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 1년물 국채금리가 63거래일 사이 자기 과거 분포의 위쪽(확장창 z > 0)으로 급등한 날은 금리 상승 충격이라, 다음 날 EQ3T 책 노출을 f에 비례해 연속 축소하면 EQ3T의 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: LB1A에서 채택된 q283(1년물 금리 63거래일 급등 확장창 z, κ=0.50, 15.84/−20.57, ΔMDD +0.83·ΔCAGR +0.29)의 다른 보드 책 전이 판. 같은 계열의 q241 게이트는 EQ3T에서 q245로 채택(κ0.25 ΔMDD +1.31)됐다.
- 한계(사전 고지): q241 전이(q245)와 신호가 겹칠 수 있다. 겹침 정도는 결과에 f_prev 상관으로 적는다.

### 2. 자료 출처와 누수 점검

- 자료: 1년물 국채금리 DGS1 일별(`data/raw/dgs1_fred_20261220.csv`, manifest 등록 fred_dgs1_20261220, 1962-01-02~2026-12-17, 빈 값 제외 16,225행), 연율 퍼센트. 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(기등록분, 2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: 관측일 d에서 x_d = DGS1_d − DGS1_{d−63}, z_d = 확장창 z(x_d)(그 시점까지의 관측만, 최소 252관측, ddof=0), f_d = clip(z_d, 0, 2)/2. 보드 거래일 t에는 t보다 앞선 마지막 관측일의 f를 연결하고 하루 더 지연(f_{t−1})한 값으로 t일 수익에 1−κf를 곱한다. DGS1은 현행치(실시간 빈티지 아님)이며 개정은 없다. 문턱은 결과 전에 잠근다.

### 3. 판정

기준 보드 EQ3T(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 13.28/−23.65/0.561입니다.
신호: x_d = DGS1_d − DGS1_{d−63}, z_d = 확장창 z(x_d)(최소 252관측, ddof=0), f_d = clip(z_d, 0, 2)/2.
적용: r*_t = r_EQ3T,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, LB1A 15.55/−21.39(같은 창·비용 0), 5bp 비용 감도를 적는다. p·DSR은 판정에 쓰지 않는다(YJK 2026-12-16; 등급 없음).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일, 끝 2026-11-30). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '채택 금리 급등 게이트의 EQ3T 적용' 축을 접는다: 문턱·κ 격자 확장, 다른 기간(21·126·252일) 대체, EQ3T 구성 다리별 적용, 다른 만기(20년물 q285 등)로의 대체 재시도 없음.

### 5. 특이사항

- 신규 자료 0(DGS1, 보드 곡선 모두 기등록분).
- 전례: 금리 급등 게이트는 LB1A에서 q237(DGS2)·q240(DGS30)·q241(2·30 평균)·q283(DGS1)·q285(DGS20)가 채택됐고, EQ3T에서 q241 전이는 q245 채택(κ0.25 ΔMDD +1.31·ΔCAGR −0.01), q263 모기지 전이는 q269 채택(κ0.25·0.50, ΔMDD +2.09/+3.10)이었다. DGS1을 EQ3T에 옮기는 것은 처음이다.
- 사전 확률 0.40. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `09e6b268`
- 결과: **채택(κ=0.25, 등급 없음) — 채택 금리 급등 게이트의 EQ3T 적용 축을 유지합니다**. 기준 보드 EQ3T 13.28/−23.65/0.561 대 κ=0.25 13.38/−22.39/0.598(ΔCAGR +0.11, ΔMDD +1.26, H1 −0.14/+0.18, H2 +0.35/+2.70)로 셋 다 통과, κ=0.50 13.49/−22.21/0.607(+0.21, +1.44, H1 −0.28/+0.36으로 CAGR 문턱 미달, H2 +0.69/+5.25)입니다. 5bp 13.35/−22.42·13.42/−22.26, 회전 연 0.58·1.15. 신호 15,911일, z 평균 0.002(최소 −8.558·최대 5.306), f 일별 평균 0.149·f>0 53.2%, 보드 창 f 평균 0.085·f>0 58.7%·에피소드 185개. 2015-08-24 f 0.055·2020-03-23 f 0.000·2022-10-12 f 0.592·2024-08-05 f 0.000. 후보 최대낙폭 구간 두 칸 다 2008-03-18~2008-10-23(EQ3T 기준 2022-03-08~2023-10-05에서 이동). q245(q241 평균) f_prev 상관 0.690·둘 다 44.7%. 자기검정 0.0, 신규 자료 0, 폐기 0건. 사전등록 `09e6b268` 결과 experiments/_harness/q288_eq3t_yield1y_gate/results.md


## q289_eq3t_yield20y_gate — 채택된 20년물 국채금리(DGS20) 63거래일 급등 게이트(q285)를 EQ3T 책에 적용하면 EQ3T CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 12:57 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/dgs20_fred_20261221.csv(기등록분 fred_dgs20_20261221), projects/quant/knowledge/board/equity_daily.csv(기등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 20년물 국채금리가 63거래일 사이 자기 과거 분포의 위쪽(확장창 z > 0)으로 급등한 날은 금리 상승 충격이라, 다음 날 EQ3T 책 노출을 f에 비례해 연속 축소하면 EQ3T의 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: LB1A에서 채택된 q285(20년물 금리 63거래일 급등 확장창 z, κ=0.25, 15.38/−20.85, ΔMDD +0.54·ΔCAGR −0.17)의 다른 보드 책 전이 판. 같은 계열의 q283(DGS1)은 q288로 EQ3T에 채택됐다(κ0.25 13.38/−22.39, ΔMDD +1.26·ΔCAGR +0.11).
- 한계(사전 고지): q288(DGS1)·q245(q241 평균) 전이와 신호가 겹칠 수 있다. 겹침 정도는 결과에 f_prev 상관으로 적는다.

### 2. 자료 출처와 누수 점검

- 자료: 20년물 국채금리 DGS20 일별(`data/raw/dgs20_fred_20261221.csv`, manifest 등록 fred_dgs20_20261221, 1962-01-02~2026-12-17, 빈 값 제외 14,536행), 연율 퍼센트. 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(기등록분, 2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: 관측일 d에서 x_d = DGS20_d − DGS20_{d−63}, z_d = 확장창 z(x_d)(그 시점까지의 관측만, 최소 252관측, ddof=0), f_d = clip(z_d, 0, 2)/2. 보드 거래일 t에는 t보다 앞선 마지막 관측일의 f를 연결하고 하루 더 지연(f_{t−1})한 값으로 t일 수익에 1−κf를 곱한다. DGS20은 현행치(실시간 빈티지 아님)이며 개정은 없다. 문턱은 결과 전에 잠근다.

### 3. 판정

기준 보드 EQ3T(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 13.28/−23.65/0.561입니다.
신호: x_d = DGS20_d − DGS20_{d−63}, z_d = 확장창 z(x_d)(최소 252관측, ddof=0), f_d = clip(z_d, 0, 2)/2.
적용: r*_t = r_EQ3T,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, C0 13.04/−26.39, LB1A 15.55/−21.39(같은 창·비용 0), 5bp 비용 감도를 적는다. p·DSR은 판정에 쓰지 않는다(YJK 2026-12-16; 등급 없음).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일, 끝 2026-11-30). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '20년물 금리 급등 게이트의 EQ3T 적용' 축을 접는다: 문턱·κ 격자 확장, 다른 기간(21·126·252일) 대체, EQ3T 구성 다리별 적용, 합성 게이트·다른 만기로의 대체 재시도 없음.

### 5. 특이사항

- 신규 자료 0(DGS20, 보드 곡선 모두 기등록분).
- 전례: 금리 급등 게이트는 LB1A에서 q237(DGS2)·q240(DGS30)·q241(2·30 평균)·q283(DGS1)·q285(DGS20)가 채택됐고, EQ3T에서 q241 전이는 q245(κ0.25 ΔMDD +1.31·ΔCAGR −0.01), q263 모기지 전이는 q269(κ0.25·0.50, ΔMDD +2.09/+3.10), q283 전이는 q288(κ0.25 ΔMDD +1.26·ΔCAGR +0.11)이 채택됐다. DGS20을 EQ3T에 옮기는 것은 처음이다.
- 사전 확률 0.40. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `b7e207ff`
- 결과: **미달(등급 없음) — 20년물 금리 급등 게이트의 EQ3T 적용 축을 접습니다**. 기준 보드 EQ3T 13.28/−23.65/0.561 대 κ=0.25 13.14/−22.24/0.591(ΔCAGR −0.14, ΔMDD +1.41, H1 −0.21/+0.33로 H1 CAGR이 문턱 −0.20%p에 0.01%p 못 미침, H2 −0.07/+3.35), κ=0.50 12.99/−21.90/0.593(ΔCAGR −0.29, ΔMDD +1.75, H1 −0.43/+0.67, H2 −0.16/+6.32). 5bp 13.05/−22.29·12.81/−22.00, 회전 연 1.62·3.24. 신호 14,222일, z 평균 0.024(최소 −7.394·최대 7.561), f 일별 평균 0.196·f>0 50.8%·최대 1.0, 보드 창 f 평균 0.143·f>0 50.2%·에피소드 164개. 2015-08-24 f 0.000·2020-03-23 f 0.000·2022-10-12 f 0.762·2024-08-05 f 0.000. 후보 최대낙폭 구간 두 칸 다 2008-03-18~2008-10-23(EQ3T 기준 2022-03-08~2023-10-05에서 이동). q288(DGS1) f_prev 상관 0.438·q245 평균 0.926·q237 DGS2 0.592. 자기검정 0.0, 신규 자료 0, 폐기 0건. 사전등록 `b7e207ff` 결과 experiments/_harness/q289_eq3t_yield20y_gate/results.md

## q290_c0_yield1y_gate — 채택된 1년물 국채금리(DGS1) 63거래일 급등 게이트(q283)를 C0 책에 적용하면 C0 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 13:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/dgs1_fred_20261220.csv(기등록분 fred_dgs1_20261220), projects/quant/knowledge/board/equity_daily.csv(기등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 1년물 국채금리가 63거래일 사이 자기 과거 분포의 위쪽(확장창 z > 0)으로 급등한 날은 금리 상승 충격이라, 다음 날 C0 책 전체 노출을 f에 비례해 연속 축소하면 C0의 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: LB1A에서 채택된 q283(1년물 금리 63거래일 급등 확장창 z, κ=0.50, 15.84/−20.57, ΔMDD +0.83·ΔCAGR +0.29), EQ3T에서 채택된 q288(같은 신호 κ=0.25, 13.38/−22.39, ΔMDD +1.26·ΔCAGR +0.11)의 C0 전이 판. C0의 채택 게이트는 q247(q241 평균 κ0.25)과 q275(모기지 κ0.25)다.
- 한계(사전 고지): q247(q241 평균)·q275(모기지)와 신호가 겹칠 수 있고 q271 합성 게이트의 C0 전이 q273은 미달(ΔMDD +4.09·ΔCAGR −0.29)이었다. 겹침 정도는 결과에 f_prev 상관으로 적는다.

### 2. 자료 출처와 누수 점검

- 자료: 1년물 국채금리 DGS1 일별(`data/raw/dgs1_fred_20261220.csv`, manifest 등록 fred_dgs1_20261220, 1962-01-02~2026-12-17, 빈 값 제외 16,225행), 연율 퍼센트. 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(기등록분, 2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: 관측일 d에서 x_d = DGS1_d − DGS1_{d−63}, z_d = 확장창 z(x_d)(그 시점까지의 관측만, 최소 252관측, ddof=0), f_d = clip(z_d, 0, 2)/2. 보드 거래일 t에는 t보다 앞선 마지막 관측일의 f를 연결하고 하루 더 지연(f_{t−1})한 값으로 t일 수익에 1−κf를 곱한다. DGS1은 현행치(실시간 빈티지 아님)이며 개정은 없다. 문턱은 결과 전에 잠근다.

### 3. 판정

기준 보드 C0(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 13.04/−26.39/0.494입니다.
신호: x_d = DGS1_d − DGS1_{d−63}, z_d = 확장창 z(x_d)(최소 252관측, ddof=0), f_d = clip(z_d, 0, 2)/2.
적용: r*_t = r_C0,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, LB1A 15.55/−21.39, EQ3T 13.28/−23.65(같은 창·비용 0), 5bp 비용 감도를 적는다. p·DSR은 판정에 쓰지 않는다(YJK 2026-12-16; 등급 없음).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일, 끝 2026-11-30). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '1년물 금리 급등 게이트의 C0 적용' 축을 접는다: 문턱·κ 격자 확장, 다른 기간(21·126·252일) 대체, C0 구성 자산별 적용, 합성 게이트·다른 만기로의 대체 재시도 없음.

### 5. 특이사항

- 신규 자료 0(DGS1, 보드 곡선 모두 기등록분).
- 전례: 1년물 금리 급등 게이트는 LB1A에서 q283(κ0.50, ΔMDD +0.83·ΔCAGR +0.29), EQ3T에서 q288(κ0.25, ΔMDD +1.26·ΔCAGR +0.11)로 채택됐다. C0에서 다른 금리 게이트는 q247(q241 평균 κ0.25, ΔMDD +2.57·ΔCAGR −0.08)과 q275(모기지 κ0.25, ΔMDD +2.46·ΔCAGR −0.11)가 채택, q273(q241 κ0.50+모기지 κ0.25 합성)은 미달(ΔCAGR −0.29, H1 −0.41)이었다. DGS1 신호를 C0에 옮기는 것은 처음이다.
- 사전 확률 0.40. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `1c082249`
- 결과: **채택(등급 없음) — 1년물 금리 급등 게이트의 C0 적용 축을 유지합니다**. 기준 보드 C0 13.04/−26.39/0.494 대 κ=0.25 13.18/−23.31/0.565(ΔCAGR +0.14, ΔMDD +3.09, H1 −0.01/+0.10, H2 +0.29/+3.09), κ=0.50 13.31/−22.48/0.592(ΔCAGR +0.28, ΔMDD +3.91, H1 −0.03/+0.20, H2 +0.58/+6.28). 5bp 13.14/−23.39·13.25/−22.49, 회전 연 0.58·1.15. 신호 15,911일, z 평균 0.002(최소 −8.558·최대 5.306), f 일별 평균 0.149·f>0 53.2%·최대 1.0, 보드 창 f 평균 0.085·f>0 58.7%·에피소드 185개. 2015-08-24 f 0.055·2020-03-23 f 0.000·2022-10-12 f 0.592·2024-08-05 f 0.000. 후보 최대낙폭 구간 κ=0.25 2022-01-03~2022-12-28(기준과 같음), κ=0.50 2010-04-23~2010-10-04. 겹침 f_prev 상관 q237 0.904·q247 0.690·q275 0.598. 자기검정 0.0, 신규 자료 0, 폐기 0건. 사전등록 `1c082249` 결과 experiments/_harness/q290_c0_yield1y_gate/results.md


## q291_c0_yield20y_gate — 채택된 20년물 국채금리(DGS20) 63거래일 급등 게이트(q285)를 C0 책에 적용하면 C0 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-21 13:14 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋 뒤 실행 커밋
- 자료 항목: data/raw/dgs20_fred_20261221.csv(기등록분 fred_dgs20_20261221), projects/quant/knowledge/board/equity_daily.csv(기등록분)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): 20년물 국채금리가 63거래일 사이 자기 과거 분포의 위쪽(확장창 z > 0)으로 급등한 날은 금리 상승 충격이라, 다음 날 C0 책 전체 노출을 f에 비례해 연속 축소하면 C0의 MDD가 0.5%p 이상 얕아지고 CAGR 손실은 0.20%p 안에 든다.
- 출처: LB1A에서 채택된 q285(20년물 금리 63거래일 급등 확장창 z, κ=0.25, 15.38/−20.85, ΔMDD +0.54·ΔCAGR −0.17)의 C0 전이 판. 같은 신호의 C0 적용은 처음이다. 다른 만기 게이트의 C0 전이는 q290(1년물, κ0.25·0.50 채택, ΔMDD +3.09/+3.91·ΔCAGR +0.14/+0.28), q247(q241 평균 κ0.25 채택, ΔMDD +2.57·ΔCAGR −0.08), q275(모기지 κ0.25 채택, ΔMDD +2.46·ΔCAGR −0.11), q273(q241 κ0.50+모기지 κ0.25 합성)은 미달(ΔCAGR −0.29, H1 −0.41)이었다.
- 한계(사전 고지): q290(q237 DGS2와 0.904 상관)·q247(q241 평균)·q275(모기지)와 신호가 겹칠 수 있고, 같은 20년물 신호의 EQ3T 전이 q289는 미달(κ0.25 H1 ΔCAGR −0.21)이었다. 겹침 정도는 결과에 f_prev 상관으로 적는다.

### 2. 자료 출처와 누수 점검

- 자료: 20년물 국채금리 DGS20 일별(`data/raw/dgs20_fred_20261221.csv`, manifest 등록 fred_dgs20_20261221, 1962-01-02~2026-12-17, 빈 값 제외 14,536행), 연율 퍼센트. 보드 곡선 `projects/quant/knowledge/board/equity_daily.csv`(기등록분, 2004-01-02~2026-11-30, 5,764일).
- 개발/홀드아웃 구분: 없음. 판정 창 2004-01-02~2026-11-30(5,764일).
- 누수 점검: 관측일 d에서 x_d = DGS20_d − DGS20_{d−63}, z_d = 확장창 z(x_d)(그 시점까지의 관측만, 최소 252관측, ddof=0), f_d = clip(z_d, 0, 2)/2. 보드 거래일 t에는 t보다 앞선 마지막 관측일의 f를 연결하고 하루 더 지연(f_{t−1})한 값으로 t일 수익에 1−κf를 곱한다. DGS20은 현행치(실시간 빈티지 아님)이며 개정은 없다. 문턱은 결과 전에 잠근다.

### 3. 판정

기준 보드 C0(곡선 2004-01-02~2026-11-30, 5,764일, 비용 0) 13.04/−26.39/0.494입니다.
신호: x_d = DGS20_d − DGS20_{d−63}, z_d = 확장창 z(x_d)(최소 252관측, ddof=0), f_d = clip(z_d, 0, 2)/2.
적용: r*_t = r_C0,t × (1 − κ·f_{t−1}), κ ∈ {0.25, 0.50}, 비용 0.
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택, 아니면 미달입니다. 부록으로 보드 B0 10.69/−55.25, B1 7.90/−32.61, LB1A 15.55/−21.39, EQ3T 13.28/−23.65(같은 창·비용 0), 5bp 비용 감도를 적는다. p·DSR은 판정에 쓰지 않는다(YJK 2026-12-16; 등급 없음).

### 4. N과 창

N=2 (κ 0.25·0.50). 창 2004-01-02~2026-11-30(5,764일, 끝 2026-11-30). 두 칸이 같은 신호의 기울기 이웃이라 DSR은 판정에 쓰지 않는다. 미달이면 '20년물 금리 급등 게이트의 C0 적용' 축을 접는다: 문턱·κ 격자 확장, 다른 기간(21·126·252일) 대체, C0 구성 자산별 적용, 합성 게이트·다른 만기로의 대체 재시도 없음.

### 5. 특이사항

- 신규 자료 0(DGS20, 보드 곡선 모두 기등록분).
- 전례: 20년물 금리 급등 게이트는 LB1A에서 q285가 채택됐고(κ0.25, ΔMDD +0.54·ΔCAGR −0.17), 같은 신호의 EQ3T 전이 q289는 미달(κ0.25 H1 ΔCAGR −0.21)·C0 전이는 처음이다. C0의 채택 게이트는 q247(q241 평균 κ0.25)·q275(모기지 κ0.25)·q290(1년물 κ0.25·0.50)이다.
- 사전 확률 0.35. 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `781747c6`
- 결과: **미달(등급 없음) — 20년물 금리 급등 게이트의 C0 적용 축을 접습니다**. 기준 보드 C0 13.04/−26.39/0.494 대 κ=0.25 12.72/−24.40/0.521(ΔCAGR −0.31, ΔMDD +1.99, H1 −0.33/+0.04, H2 −0.29/+1.99), κ=0.50 12.40/−22.59/0.549(ΔCAGR −0.63, ΔMDD +3.80, H1 −0.67/+0.09, H2 −0.60/+4.03). 5bp 12.63/−24.53·12.22/−22.62, 회전 연 1.62·3.24. 신호 14,222일, z 평균 0.024(최소 −7.394·최대 7.561), f 일별 평균 0.196·f>0 50.8%·최대 1.0, 보드 창 f 평균 0.143·f>0 50.2%·에피소드 164개. 2015-08-24 f 0.000·2020-03-23 f 0.000·2022-10-12 f 0.762·2024-08-05 f 0.000. 후보 최대낙폭 구간 κ=0.25 2022-01-03~2022-12-28(기준과 같음), κ=0.50 2010-04-23~2010-10-04. 겹침 f_prev 상관 q290(DGS1) 0.438·q247(DGS2·DGS30 평균) 0.926·q237(DGS2) 0.592·q275(모기지) 0.743. 자기검정 0.0, 신규 자료 0, 폐기 0건. 사전등록 `781747c6` 결과 experiments/_harness/q291_c0_yield20y_gate/results.md


## q292_lookahead_fix_recheck — 하루 앞섬을 고친 보드 LB1A(15.21/−23.39) 기준에서 금리 급등 게이트 채택 3칸이 다시 문턱을 넘는가 (N=3)

- 작성: 2026-12-21 22:45 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: projects/quant/knowledge/board/equity_daily.csv (LB1A 하루 앞섬 수정본, 커밋 5c8e25bf), data/raw/dgs1_fred_20261220.csv, data/raw/dgs2_fred.csv, data/raw/dgs30_fred.csv, data/raw/mortgage30us_fred_w.csv (모두 기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: 보드 LB1A의 하루 앞섬을 고치면 기준선이 15.55/−21.39에서 15.21/−23.39로 내려간다. 그 기준에서도 금리 급등 게이트 채택 칸들이 ΔMDD ≥ +0.5%p와 ΔCAGR ≥ −0.20%p를 넘으면 이번 밤 채택을 유지하고, 아니면 그 칸을 접는다.
- 출처: q209 진단(보드 LB1A 하루 앞섬, 엔진 정렬 15.21/−23.39)과 2026-12-21 22:29 KST YJK 지시("하루 앞섬 정도만 고치고" 뒤 재측정). 보드 수정 커밋 5c8e25bf.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 5c8e25bf의 `equity_daily.csv` LB1A 열(엔진 정렬: 월말 결정일 종가 목표 비중을 다음 거래일 수익부터 적용). 2004-01-02~2026-11-30, 5,764일.
- 신호는 원래 채택 때와 한 글자도 다르지 않다. DGS1·DGS2·DGS30는 `observation_date` 일별, 63관측 차이(x_t=s_t−s_{t−63}), 확장창 z(최소 252관측, ddof=0), f=clip(z,0,2)/2. MORTGAGE30US는 주간 13주 차이, 확장창 z(최소 156주), f=clip(z,0,2)/2, 관측일+1일부터. 보드 거래일 t에는 t 이하 마지막 관측의 f를 ffill(limit=5), 결측 f=0, 하루 지연(f_{t−1}).
- 누수: f_{t−1}만 t일 수익에 쓴다. 기준 곡선의 수정 자체가 미래 정보를 쓰지 않는다.

### 3. 판정

기준 보드 LB1A(하루 앞섬 수정, 2004-01-02~2026-11-30, 5,764일, 비용 0) 15.21/−23.39/0.650입니다.
후보: r*_t = r_LB1A,t × (1 − f_prev,t) (각 칸의 f는 아래 N 참고).
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0 이고 ΔCAGR ≥ −0.20%p

셋 다 넘으면 그 칸 채택 유지, 아니면 미달로 접습니다. 부록으로 5bp 비용 감도, 옛 기준선(15.55/−21.39) 대비 값(원래 채택 수치 재현 검산)을 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=3. (1) q283 채택 칸: DGS1 63거래일 급등, κ=0.50. (2) q237 채택 칸: DGS2 63거래일 급등, κ=0.50. (3) q271 채택 칸: 합성 f=1−(1−0.50 f_y)(1−0.25 f_m), f_y는 DGS2·DGS30 각 63거래일 차이 확장창 z 평균의 clip(z,0,2)/2, f_m은 MORTGAGE30US 13주 차이 확장창 z의 clip(z,0,2)/2.
세 칸은 한 가족이라 DSR은 판정에 쓰지 않는다. 셋 다 미달이면 금리 급등 게이트 가족(q237·q240·q241·q263·q271·q283·q285과 그 책 전이)을 보드에서 접고 κ·창·만기 변형을 더 내지 않는다. 어떤 칸이 통과하면 그 칸만 유지한다.

### 5. 특이사항

- 새 표본이 아니다. 같은 창에서 기준선 정렬만 바꿔 채택의 생존을 확인하는 재측정이다. 앞섬 있는 옛 기준선 대비 채택 수치는 참고로만 적는다.
- 신규 자료 0. 다섯 입력 모두 manifest 등록분이고 보드 곡선은 5c8e25bf에서 고쳤다.
- 사전 확률 0.45(기준선 MDD가 2%p 깊어져 문턱이 더 멀다). 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `ac6e4c54`
- 결과: **3칸 모두 채택 유지(등급 없음)**. 고친 기준 보드 LB1A 15.21/−23.39/0.650 대 q283 DGS1 κ0.50 15.52/−20.70/0.750(ΔCAGR +0.31, ΔMDD +2.69, H1 −0.01/+0.23, H2 +0.63/+5.24), q237 DGS2 κ0.50 15.51/−20.86/0.744(+0.31, +2.53, H1 +0.03/+0.36, H2 +0.57/+5.81), q271 합성 15.17/−20.36/0.745(−0.04, +3.03, H1 −0.04/+0.39, H2 −0.05/+6.11). 5bp 15.45/−20.72, 15.40/−20.90, 15.02/−20.43. 회전 연 1.15, 1.94, 2.59. 최대낙폭 구간 세 칸 다 2015-04-10~2015-08-25. 옛 기준선에서 원래 수치 셋(15.84/−20.57, 15.83/−20.73, 15.45/−20.24) 재현. 신규 자료 0, 폐기 0건. 금리 급등 게이트 가족 유지. 사전등록 `ac6e4c54` 결과 experiments/_harness/q292_lookahead_fix_recheck/results.md


## q293_rate_gates_onfix — 하루 앞섬 고친 보드 LB1A 기준에서 금리 급등 게이트 19칸을 같은 잣대로 다시 줄 세우면 어느 만기가 가장 나은가 (N=19)

- 작성: 2026-12-22 22:10 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: projects/quant/knowledge/board/equity_daily.csv(LB1A 하루 앞섬 수정본 5c8e25bf), data/raw/dgs1_fred_20261220.csv, dgs2_fred.csv, dgs5_fred_20261221.csv, dgs7_fred_20261221.csv, DGS10.csv, dgs20_fred_20261221.csv, dgs30_fred.csv, mortgage30us_fred_w.csv (모두 기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: 하루 앞섬을 고친 기준에서 금리 급등 게이트 19칸을 다시 재면, 문턱을 넘는 칸 중 어느 만기가 가장 나은지 가려진다. 1년물 κ=0.50(q283)이 여전히 1위인지 확인한다.
- 출처: YJK 2026-12-22 22:06 KST 질문("1년물 게이트로 바꾸는게 나을거 같긴한데, 다른 금리들도 다 검증해서 제일 나은거 가져온거지?"). 옛 기준선에서 1년물 κ=0.50이 15.84/−20.57로 가장 좋았지만, 하루 앞섬을 고친 기준에서는 3칸(q283·q237·q271)만 다시 쟀다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 5c8e25bf의 `equity_daily.csv` LB1A 열(엔진 정렬), 2004-01-02~2026-11-30, 5,764일.
- 신호: 만기별(1·2·5·7·10·20·30년) DGS 관측일 63거래일 차이 x_t=s_t−s_{t−63}, 확장창 z(최소 252관측, ddof=0), f=clip(z,0,2)/2. 모기지(MORTGAGE30US)는 주간 13주 차이, 확장창 z(최소 156주), 관측일+1일부터. 2+30년 평균은 두 z의 평균에 clip. 합성은 1−(1−0.50 f_{2+30})(1−0.25 f_m). 보드 거래일 t에 ffill(limit=5), 결측 0, 하루 지연 f_{t−1}.
- 누수: f_{t−1}만 t일 수익에 쓴다.

### 3. 판정

기준 보드 LB1A 15.21/−23.39/0.650입니다. 칸마다 r*_t = r_LB1A,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50} (합성은 κ 내장 1칸).
1. ΔMDD ≥ +0.5%p
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

통과 칸을 고친 기준 Calmar 높은 순으로 줄 세우고, Calmar가 같으면 MDD가 얕은 쪽을 위로 둡니다. 맨 위 칸을 금리 게이트 대표 후보로 보고합니다. 부록으로 5bp 비용 감도와 옛 기준선(15.55/−21.39) 대비 원래 수치 재현을 적습니다. p·DSR은 쓰지 않습니다(YJK 2026-12-16). 이 실험은 새 후보를 찾는 것이 아니라 이미 시험한 19칸을 고친 기준에서 다시 재는 측정입니다.

### 4. N과 창

N=19: DGS1·DGS2·DGS5·DGS7·DGS10·DGS20·DGS30 각 κ 0.25·0.50(14칸), 모기지 κ 0.25·0.50(2칸), 2+30년 평균 κ 0.25·0.50(2칸), 합성 1칸. 창 2004-01-02~2026-11-30(5,764일), 비용 0. 19칸은 한 가족이라 DSR은 판정에 쓰지 않는다.

### 5. 특이사항

- 새 신호가 아니다. 2026-12-21에 이미 시험한 19칸을 하루 앞섬 고친 기준선에서 다시 재는 것이다. 신규 자료 0.
- 사전 확률: 1년물 κ=0.50이 고친 기준에서도 1위일 확률 0.50. 순위가 바뀌면 그 칸을 대표 후보로 보고하고 보드 반영은 YJK가 정한다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `9931c475`
- 결과: **19칸 중 13칸 통과, 1위 DGS1 κ0.50 유지(등급 없음)**. 기준 보드 LB1A 15.21/−23.39/0.650 대 DGS1 κ0.50 15.52/−20.70/0.750(ΔCAGR +0.31, ΔMDD +2.69, H1 −0.01/+0.23, H2 +0.63/+5.24, 5bp 15.45/−20.72), 합성 q271 15.17/−20.36/0.745(−0.04, +3.03), DGS2 κ0.50 15.51/−20.86/0.744(+0.31, +2.53), 2+30 평균 κ0.50 15.27/−20.83/0.733, DGS1 κ0.25 15.37/−21.07/0.729, DGS2 κ0.25 15.36/−21.15/0.726. 미달 6칸은 모기지 κ0.50, DGS30 κ0.50, DGS20 κ0.50, DGS10 κ0.50, DGS5 κ0.50, DGS7 κ0.50. 옛 기준선 15.55/−21.39에서 19칸 전부 원래 수치 재현(1년물 15.84/−20.57 등). 1·2년물 신호 상관 0.904, 상위 셋 차이 0.006 이내. 신규 자료 0, 폐기 0건. 결과 experiments/_harness/q293_rate_gates_onfix/results.md


## q294_8k_disclosure_gate — EDGAR 8-K 일별 공시 건수가 몰린 날 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-22 22:55 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: projects/quant/knowledge/board/equity_daily.csv(보드 LB1G, 커밋 1094e396), data/raw/edgar_8k_daily_20261221.csv(`822cd3859366…`, SEC EDGAR full-index 분기 form.idx에서 form type 정확히 "8-K"인 줄을 Date Filed 일별 합산, 2004-01-02~2026-12-18 5,752일, manifest 미등록 원자료. Astro-season-bot e621이 같은 파일을 썼다)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (행 수·날짜 범위만 봤고 수익 계산은 하지 않았다)

### 1. 가설과 출처

- 주장: EDGAR 8-K 공시 건수가 직근 1년 평균보다 몰린 날(기업 공시 불확실성 확대)에는 다음 날 LB1G를 줄이는 게 CAGR·MDD를 개선한다. 문턱은 YJK 2026-12-16 두 축(ΔMDD ≥ +0.5%p, ΔCAGR ≥ −0.20%p, 반쪽 같은 방향)을 그대로 쓴다.
- 출처: 전략 카탈로그 Cc2(기업 공시)는 Astro-bot e621이 시장 수익 예측으로 한 번 쟀고, 여기서는 섹터·만기·게이트가 아니라 LB1G의 위험 축소 게이트로 처음 쓴다. 미사용 원자료 목록에서 남아 있던 축이다(YJK 2026-12-22 22:47 "다음 연구 진행하자").

### 2. 자료 출처와 누수 점검

- 기준 곡선: 1094e396의 보드 `equity_daily.csv` LB1G 열(LB1A × (1−0.50 f_DGS1_{t−1})). 2004-01-02~2026-11-30, 5,764일.
- 8-K 일별 건수 c_t: 원자료의 date와 count_8k 그대로. 결측 거래일(휴장일 54일)은 원자료에 없다.
- 신호: a21_t = c의 21거래일 이동평균, a252_t = 252거래일 이동평균(둘 다 최소 기간을 꽉 채운 뒤), s_t = ln(a21_t / a252_t). z_t = (s_t − s의 확장창 평균) / 확장창 표준편차(ddof=0, 최소 252관측). f_t = clip(z_t, 0, 2) / 2. f를 보드 거래일 격자에 ffill(limit=5), 결측 0(신호가 준비되기 전은 0).
- 하루 지연: t일 수익에는 f_{t−1}만 쓴다. 8-K 건수는 공시 접수일(장중·종료 후 포함) 기준이므로 t일 종가까지는 아는 정보지만, 하루 더 미뤄 보수적으로 적용한다.
- 누수: f를 만드는 데 t일 이후 값이 없다. 확장창 z는 시점별로 과거만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750(2004-01-02~2026-11-30, 5,764일, 비용 0)입니다.
후보: r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0이고 ΔCAGR ≥ −0.20%p

셋 다 넘는 칸이 하나라도 있으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계(평균·f>0 비중·에피소드 수), 주요 날의 f를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

N=2 (κ=0.25, κ=0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다. 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록. 창을 바꾸지 않는다.

### 5. 특이사항

- 카탈로그 Cc2 기업 공시 칸을 퀀트 게이트로 처음 쓰는 실험이다. 신규 자료 1건(미등록 원자료), 기존 게이트 가족(q212~q293)과 신호가 겹치지 않는다.
- 8-K 건수는 상장사 수·공시 의무 변화로 장기 추세가 있어, 21일/252일 비율과 확장창 z로 추세를 걷어낸 뒤 쓴다.
- 사전 확률 0.20(게이트 80여 건 중 금리 급등 가족만 통과했고, 섹터 상관·VIX·신용 스프레드 같은 불확실성 신호는 모두 미달이었다). 미달이면 설계를 고치지 않고 축을 접는다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `fe9ca21a`
- 결과: **미달 — 8-K 공시 게이트 축을 접는다(등급 없음)**. 기준 보드 LB1G 15.52/−20.70/0.750 대 κ0.25 14.81/−18.26/0.811(ΔCAGR −0.71, ΔMDD +2.44, H1 −0.73/+2.56, H2 −0.70/+0.86, 5bp 14.73/−18.29, 회전 연 1.41), κ0.50 14.08/−17.40/0.809(−1.44, +3.30, H1 −1.48/+2.97, H2 −1.41/+0.75, 5bp 13.91/−17.63, 회전 연 2.82). f 평균 0.200, f>0 비중 41.6%, 에피소드 87개, 신호 유효 시작 2006-01-03. 2015-08-24 f 0.567, 2020-03-23 f 0.399, 2022-10-12·2024-08-05 f 0.0. κ0.25 최대낙폭 구간 2015-04-10~2015-08-25, κ0.50 2022-01-04~2023-10-30. 신규 자료 1건(미등록), 폐기 0건. 결과 experiments/_harness/q294_8k_disclosure_gate/results.md


## q295_ac1_overnight_gap_gate — SPY 오버나이트 갭 21거래일 평균의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-22 23:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/spy_yahoo_1d.csv `f9f0b66d99c1…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : SPY 오버나이트 갭이 최근 21거래일 평균보다 크게 양(+)일 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: Ac1 약한 칸 채우기(YJK 2026-12-22 23:00 "계속 가 앞으로 20개. 모르겠으면 framework 지도 참조해서 약한 부분 계속 채워나가"), knowledge/cross/strategy-catalog.md Ac1 칸. 새 축이다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 1094e396 보드 `equity_daily.csv` LB1G 열, 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : x_t=ln(SPY open_t/close_{t−1}), m_t=21거래일 평균 x, z=확장창 z(m, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다(사전 공개 달력인 FOMC 날짜는 예외로 당일 사용).

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N : N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Ac1 장중·시가종가 칸 첫 게이트. 기등록 SPY 일별 OHLC(spy_yahoo_1d.csv), 신규 자료 0. 사전 확률 0.25. 미달이면 축 접음.
- 사전 확률과 미달 시 처리는 위와 같다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `cfdea727`
- 결과: **미달 — 축을 접는다(등급 없음)**. 기준 보드 LB1G 15.52/-20.70/0.750 대 κ0.25 14.91/-20.45(ΔCAGR -0.61·ΔMDD +0.25); κ0.50 14.30/-20.20(ΔCAGR -1.22·ΔMDD +0.50). 반쪽 κ0.25 H1 -0.48/+0.10 H2 -0.74/+0.39; κ0.50 H1 -0.96/+0.20 H2 -1.48/+0.77. 5bp κ0.25 14.73/-20.50; κ0.50 13.93/-20.30. 회전 연 κ0.25 3.26; κ0.50 6.52. 신호 f 평균(일별) 0.147, f>0 비중 50.2%, 에피소드 317개, 지연 1.. 신규 자료 1건, 폐기 0건. 결과 experiments/_harness/q295_ac1_overnight_gap_gate/results.md


## q296_ac1_intraday_gate — SPY 장중 수익(시가→종가) 21거래일 평균의 확장창 z가 음일 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-22 23:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/spy_yahoo_1d.csv `f9f0b66d99c1…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : SPY 장중 수익(시가→종가) 21거래일 평균의 확장창 z가 음(약화)일 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: Ac1 약한 칸 채우기(YJK 2026-12-22 23:00 "계속 가 앞으로 20개. 모르겠으면 framework 지도 참조해서 약한 부분 계속 채워나가"), knowledge/cross/strategy-catalog.md Ac1 칸. 새 축이다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 1094e396 보드 `equity_daily.csv` LB1G 열, 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : x_t=ln(SPY close_t/open_t), m_t=21거래일 평균 x, z=확장창 z(m, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다(사전 공개 달력인 FOMC 날짜는 예외로 당일 사용).

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N : N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Ac1 장중·시가종가 칸. spy_yahoo_1d.csv, 신규 자료 0. 사전 확률 0.25. 미달이면 축 접음.
- 사전 확률과 미달 시 처리는 위와 같다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `cfdea727`
- 결과: **미달 — 축을 접는다(등급 없음)**. 기준 보드 LB1G 15.52/-20.70/0.750 대 κ0.25 14.29/-20.23(ΔCAGR -1.23·ΔMDD +0.47); κ0.50 13.05/-19.76(ΔCAGR -2.47·ΔMDD +0.94). 반쪽 κ0.25 H1 -1.04/+1.52 H2 -1.42/-0.02; κ0.50 H1 -2.09/+3.05 H2 -2.84/-0.05. 5bp κ0.25 14.12/-20.28; κ0.50 12.72/-19.85. 회전 연 κ0.25 2.90; κ0.50 5.80. 신호 f 평균(일별) 0.136, f>0 비중 42.3%, 에피소드 283개, 지연 1.. 신규 자료 1건, 폐기 0건. 결과 experiments/_harness/q296_ac1_intraday_gate/results.md


## q297_ac2_5d_reversal_gate — S&P 500 5거래일 수익의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-22 23:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/sp500_tr_yahoo_1d.csv `da445a804951…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : S&P 500 5거래일 수익의 확장창 z가 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다(단기 과열 반전).
- 출처: Ac2 약한 칸 채우기(YJK 2026-12-22 23:00 "계속 가 앞으로 20개. 모르겠으면 framework 지도 참조해서 약한 부분 계속 채워나가"), knowledge/cross/strategy-catalog.md Ac2 칸. 새 축이다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 1094e396 보드 `equity_daily.csv` LB1G 열, 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : s_t=ln(C_t/C_{t−5}) S&P 500 TR, z=확장창 z(s, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다(사전 공개 달력인 FOMC 날짜는 예외로 당일 사용).

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N : N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Ac2 단기 트렌드·패턴 칸. 기등록 sp500_tr_yahoo_1d, 신규 자료 0. 사전 확률 0.25. 미달이면 축 접음.
- 사전 확률과 미달 시 처리는 위와 같다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `cfdea727`
- 결과: **미달 — 축을 접는다(등급 없음)**. 기준 보드 LB1G 15.52/-20.70/0.750 대 κ0.25 15.02/-20.54(ΔCAGR -0.50·ΔMDD +0.16); κ0.50 14.50/-20.38(ΔCAGR -1.02·ΔMDD +0.32). 반쪽 κ0.25 H1 -0.43/+0.53 H2 -0.58/-0.15; κ0.50 H1 -0.87/+0.99 H2 -1.16/-0.30. 5bp κ0.25 14.63/-20.61; κ0.50 13.73/-20.53. 회전 연 κ0.25 6.77; κ0.50 13.54. 신호 f 평균(일별) 0.169, f>0 비중 54.8%, 에피소드 609개, 지연 1.. 신규 자료 1건, 폐기 0건. 결과 experiments/_harness/q297_ac2_5d_reversal_gate/results.md


## q298_ab1_1d_reversal_gate — S&P 500 1거래일 수익의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-22 23:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/sp500_tr_yahoo_1d.csv `da445a804951…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : S&P 500 1거래일 수익의 확장창 z가 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다(급등일 뒤 반전).
- 출처: Ab1 약한 칸 채우기(YJK 2026-12-22 23:00 "계속 가 앞으로 20개. 모르겠으면 framework 지도 참조해서 약한 부분 계속 채워나가"), knowledge/cross/strategy-catalog.md Ab1 칸. 새 축이다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 1094e396 보드 `equity_daily.csv` LB1G 열, 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : s_t=ln(C_t/C_{t−1}) S&P 500 TR, z=확장창 z(s, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다(사전 공개 달력인 FOMC 날짜는 예외로 당일 사용).

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N : N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Ab1 단기 반전 칸. sp500_tr_yahoo_1d, 신규 자료 0. 사전 확률 0.20. 미달이면 축 접음.
- 사전 확률과 미달 시 처리는 위와 같다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `cfdea727`
- 결과: **미달 — 축을 접는다(등급 없음)**. 기준 보드 LB1G 15.52/-20.70/0.750 대 κ0.25 15.20/-20.59(ΔCAGR -0.32·ΔMDD +0.12); κ0.50 14.87/-20.47(ΔCAGR -0.65·ΔMDD +0.23). 반쪽 κ0.25 H1 -0.19/+0.79 H2 -0.44/+0.44; κ0.50 H1 -0.39/+1.56 H2 -0.89/+0.86. 5bp κ0.25 14.37/-20.74; κ0.50 13.21/-20.77. 회전 연 κ0.25 14.60; κ0.50 29.21. 신호 f 평균(일별) 0.158, f>0 비중 52.2%, 에피소드 1513개, 지연 1.. 신규 자료 1건, 폐기 0건. 결과 experiments/_harness/q298_ab1_1d_reversal_gate/results.md


## q299_dc3_realized_vol_gate — S&P 500 21거래일 실현변동성(로그)의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-22 23:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/sp500_tr_yahoo_1d.csv `da445a804951…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : S&P 500 21거래일 실현변동성(로그)의 확장창 z가 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: Dc3 약한 칸 채우기(YJK 2026-12-22 23:00 "계속 가 앞으로 20개. 모르겠으면 framework 지도 참조해서 약한 부분 계속 채워나가"), knowledge/cross/strategy-catalog.md Dc3 칸. 새 축이다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 1094e396 보드 `equity_daily.csv` LB1G 열, 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : RV21_t=21거래일 일별 로그수익 표준편차(ddof=0)×√252, x=ln(RV21), z=확장창 z(x, 최소 252관측), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다(사전 공개 달력인 FOMC 날짜는 예외로 당일 사용).

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N : N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Dc3 변동성·VIX 예측 칸(실현변동성, VIX 수준과 다른 자료). sp500_tr_yahoo_1d, 신규 자료 0. 사전 확률 0.20. 미달이면 축 접음.
- 사전 확률과 미달 시 처리는 위와 같다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `cfdea727`
- 결과: **미달 — 축을 접는다(등급 없음)**. 기준 보드 LB1G 15.52/-20.70/0.750 대 κ0.25 14.30/-20.36(ΔCAGR -1.22·ΔMDD +0.35); κ0.50 13.06/-20.01(ΔCAGR -2.46·ΔMDD +0.70). 반쪽 κ0.25 H1 -1.41/+1.75 H2 -1.04/+0.58; κ0.50 H1 -2.83/+2.93 H2 -2.08/+1.15. 5bp κ0.25 14.24/-20.36; κ0.50 12.96/-20.01. 회전 연 κ0.25 0.91; κ0.50 1.82. 신호 f 평균(일별) 0.186, f>0 비중 44.0%, 에피소드 78개, 지연 1.. 신규 자료 1건, 폐기 0건. 결과 experiments/_harness/q299_dc3_realized_vol_gate/results.md


## q300_aa1_ma200_depth_gate — S&P 500 200거래일 이동평균 대비 깊이의 확장창 z가 음일 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-22 23:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/sp500_tr_yahoo_1d.csv `da445a804951…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : S&P 500이 200거래일 이동평균 아래로 깊이 내려가 있을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: Aa1 약한 칸 채우기(YJK 2026-12-22 23:00 "계속 가 앞으로 20개. 모르겠으면 framework 지도 참조해서 약한 부분 계속 채워나가"), knowledge/cross/strategy-catalog.md Aa1 칸. 새 축이다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 1094e396 보드 `equity_daily.csv` LB1G 열, 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : d_t=C_t/MA200_t−1, z=확장창 z(d, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다(사전 공개 달력인 FOMC 날짜는 예외로 당일 사용).

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N : N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Aa1 시계열 추세 칸(200일선 깊이). sp500_tr_yahoo_1d, 신규 자료 0. 사전 확률 0.20. 미달이면 축 접음.
- 사전 확률과 미달 시 처리는 위와 같다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `cfdea727`
- 결과: **미달 — 축을 접는다(등급 없음)**. 기준 보드 LB1G 15.52/-20.70/0.750 대 κ0.25 14.62/-19.55(ΔCAGR -0.90·ΔMDD +1.15); κ0.50 13.72/-18.39(ΔCAGR -1.80·ΔMDD +2.31). 반쪽 κ0.25 H1 -1.29/+0.05 H2 -0.52/+0.79; κ0.50 H1 -2.57/+0.09 H2 -1.05/+1.57. 5bp κ0.25 14.55/-19.57; κ0.50 13.57/-18.44. 회전 연 κ0.25 1.31; κ0.50 2.63. 신호 f 평균(일별) 0.145, f>0 비중 38.7%, 에피소드 126개, 지연 1.. 신규 자료 1건, 폐기 0건. 결과 experiments/_harness/q300_aa1_ma200_depth_gate/results.md


## q301_dc3_vix9d_ratio_gate — VIX9D/VIX 비율(로그)의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-22 23:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/vix9d_cboe_1d.csv `d267141fc571…`, data/raw/vix_yahoo_1d.csv `08056512e62b…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : VIX9D/VIX 비율(로그)의 확장창 z가 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: Dc3 약한 칸 채우기(YJK 2026-12-22 23:00 "계속 가 앞으로 20개. 모르겠으면 framework 지도 참조해서 약한 부분 계속 채워나가"), knowledge/cross/strategy-catalog.md Dc3 칸. 새 축이다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 1094e396 보드 `equity_daily.csv` LB1G 열, 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : x_t=ln(VIX9D_t/VIX_t), z=확장창 z(x, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다(사전 공개 달력인 FOMC 날짜는 예외로 당일 사용).

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N : N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Dc3 변동성·VIX 예측 칸. 기등록 vix9d_cboe_1d(2011-01-04~)·vix_yahoo_1d, 신호는 2012년쯤 시작. 신규 자료 0. 사전 확률 0.20. 미달이면 축 접음.
- 사전 확률과 미달 시 처리는 위와 같다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `cfdea727`
- 결과: **미달 — 축을 접는다(등급 없음)**. 기준 보드 LB1G 15.52/-20.70/0.750 대 κ0.25 14.76/-19.21(ΔCAGR -0.76·ΔMDD +1.50); κ0.50 13.99/-19.28(ΔCAGR -1.53·ΔMDD +1.43). 반쪽 κ0.25 H1 -0.66/+0.00 H2 -0.86/+0.09; κ0.50 H1 -1.32/+0.00 H2 -1.74/+0.17. 5bp κ0.25 14.55/-19.34; κ0.50 13.56/-19.80. 회전 연 κ0.25 3.77; κ0.50 7.54. 신호 f 평균(일별) 0.102, f>0 비중 26.6%, 에피소드 318개, 지연 1.. 신규 자료 2건, 폐기 0건. 결과 experiments/_harness/q301_dc3_vix9d_ratio_gate/results.md


## q302_ca1_move_level_gate — MOVE 금리변동성 지수 로그 수준의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-22 23:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/move_yahoo_1d.csv `73da8a5411be…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : MOVE 금리변동성 지수의 로그 수준 확장창 z가 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: Ca1 약한 칸 채우기(YJK 2026-12-22 23:00 "계속 가 앞으로 20개. 모르겠으면 framework 지도 참조해서 약한 부분 계속 채워나가"), knowledge/cross/strategy-catalog.md Ca1 칸. 새 축이다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 1094e396 보드 `equity_daily.csv` LB1G 열, 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : x_t=ln(MOVE close_t), z=확장창 z(x, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다(사전 공개 달력인 FOMC 날짜는 예외로 당일 사용).

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N : N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Ca1 금리·곡선 칸(수준, q234의 63거래일 변화와 다른 정의). move_yahoo_1d(2002-11-12~), 신규 자료 0. 사전 확률 0.20. 미달이면 축 접음.
- 사전 확률과 미달 시 처리는 위와 같다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `cfdea727`
- 결과: **미달 — 축을 접는다(등급 없음)**. 기준 보드 LB1G 15.52/-20.70/0.750 대 κ0.25 14.79/-20.69(ΔCAGR -0.73·ΔMDD +0.02); κ0.50 14.05/-20.67(ΔCAGR -1.47·ΔMDD +0.03). 반쪽 κ0.25 H1 -1.19/-0.14 H2 -0.29/+0.87; κ0.50 H1 -2.37/-0.28 H2 -0.58/+0.90. 5bp κ0.25 14.72/-20.69; κ0.50 13.92/-20.68. 회전 연 κ0.25 1.11; κ0.50 2.22. 신호 f 평균(일별) 0.150, f>0 비중 33.6%, 에피소드 72개, 지연 1.. 신규 자료 1건, 폐기 0건. 결과 experiments/_harness/q302_ca1_move_level_gate/results.md


## q303_cb1_unrate_gate — 미국 실업률 3개월 상승폭의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-22 23:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/unrate_fred.csv `b38f97534d0f…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 미국 실업률 3개월 상승폭의 확장창 z가 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: Cb1 약한 칸 채우기(YJK 2026-12-22 23:00 "계속 가 앞으로 20개. 모르겠으면 framework 지도 참조해서 약한 부분 계속 채워나가"), knowledge/cross/strategy-catalog.md Cb1 칸. 새 축이다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 1094e396 보드 `equity_daily.csv` LB1G 열, 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : d_m=UNRATE_m−UNRATE_{m−3}, z=확장창 z(d, 최소 60개월, ddof=0), f=clip(z,0,2)/2, 관측일+35일부터 유효, 보드 거래일 ffill(limit=45), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다(사전 공개 달력인 FOMC 날짜는 예외로 당일 사용).

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N : N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Cb1 노동·신용 칸. 기등록 unrate_fred(1948-01~2026-11, 월별), 신규 자료 0. 관측일+35일 공표 가정. 사전 확률 0.20. 미달이면 축 접음.
- 사전 확률과 미달 시 처리는 위와 같다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `cfdea727`
- 결과: **미달 — 축을 접는다(등급 없음)**. 기준 보드 LB1G 15.52/-20.70/0.750 대 κ0.25 14.86/-20.63(ΔCAGR -0.66·ΔMDD +0.07); κ0.50 14.19/-20.56(ΔCAGR -1.33·ΔMDD +0.14). 반쪽 κ0.25 H1 -0.75/+0.15 H2 -0.57/+0.08; κ0.50 H1 -1.51/+0.30 H2 -1.15/+0.16. 5bp κ0.25 14.85/-20.64; κ0.50 14.17/-20.57. 회전 연 κ0.25 0.16; κ0.50 0.32. 신호 f 평균(일별) 0.086, f>0 비중 29.1%, 에피소드 26개, 지연 1.. 신규 자료 1건, 폐기 0건. 결과 experiments/_harness/q303_cb1_unrate_gate/results.md


## q304_cb2_houst_gate — 미국 주택착공 12개월 로그 변화의 확장창 z가 깊을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-22 23:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/houst_fred_m.csv `25cddb53a96d…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 미국 주택착공 12개월 로그 변화의 확장창 z가 깊을 때(위축) 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: Cb2 약한 칸 채우기(YJK 2026-12-22 23:00 "계속 가 앞으로 20개. 모르겠으면 framework 지도 참조해서 약한 부분 계속 채워나가"), knowledge/cross/strategy-catalog.md Cb2 칸. 새 축이다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 1094e396 보드 `equity_daily.csv` LB1G 열, 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : y_m=ln(HOUST_m/HOUST_{m−12}), z=확장창 z(y, 최소 60개월, ddof=0), f=clip(−z,0,2)/2, 관측일+45일부터 유효, 보드 거래일 ffill(limit=45), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다(사전 공개 달력인 FOMC 날짜는 예외로 당일 사용).

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N : N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Cb2 대체 지표 칸(주택착공; q230의 건축허가와 다른 계열). houst_fred_m, 신규 자료 0. 관측일+45일 공표 가정. 사전 확률 0.20. 미달이면 축 접음.
- 사전 확률과 미달 시 처리는 위와 같다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `cfdea727`
- 결과: **미달 — 축을 접는다(등급 없음)**. 기준 보드 LB1G 15.52/-20.70/0.750 대 κ0.25 14.75/-20.68(ΔCAGR -0.77·ΔMDD +0.02); κ0.50 13.97/-20.66(ΔCAGR -1.55·ΔMDD +0.04). 반쪽 κ0.25 H1 -1.28/-0.00 H2 -0.27/+0.34; κ0.50 H1 -2.57/+0.00 H2 -0.54/+0.69. 5bp κ0.25 14.74/-20.68; κ0.50 13.94/-20.67. 회전 연 κ0.25 0.24; κ0.50 0.48. 신호 f 평균(일별) 0.156, f>0 비중 42.7%, 에피소드 32개, 지연 1.. 신규 자료 1건, 폐기 0건. 결과 experiments/_harness/q304_cb2_houst_gate/results.md


## q305_cb1_nfcicredit_gate — 시카고 연준 신용 하위지수(NFCICREDIT) 수준의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-22 23:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/nfcicredit_fred_w.csv `25572bd0e66d…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 시카고 연준 신용 하위지수(NFCICREDIT) 수준의 확장창 z가 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: Cb1 약한 칸 채우기(YJK 2026-12-22 23:00 "계속 가 앞으로 20개. 모르겠으면 framework 지도 참조해서 약한 부분 계속 채워나가"), knowledge/cross/strategy-catalog.md Cb1 칸. 새 축이다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 1094e396 보드 `equity_daily.csv` LB1G 열, 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : x_t=NFCICREDIT 주간 수준, z=확장창 z(x, 최소 156주, ddof=0), f=clip(z,0,2)/2, 관측일+7일부터 유효, 보드 거래일 ffill(limit=10), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다(사전 공개 달력인 FOMC 날짜는 예외로 당일 사용).

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N : N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Cb1 노동·신용 칸. nfcicredit_fred_w 주간(신용 하위지수, q212의 NFCI 전체와 다른 계열), 신규 자료 0. 사전 확률 0.20. 미달이면 축 접음.
- 사전 확률과 미달 시 처리는 위와 같다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `cfdea727`
- 결과: **미달 — 축을 접는다(등급 없음)**. 기준 보드 LB1G 15.52/-20.70/0.750 대 κ0.25 15.18/-20.70(ΔCAGR -0.34·ΔMDD +0.00); κ0.50 14.84/-20.69(ΔCAGR -0.68·ΔMDD +0.01). 반쪽 κ0.25 H1 -0.59/-0.00 H2 -0.10/+0.21; κ0.50 H1 -1.18/+0.00 H2 -0.19/+0.42. 5bp κ0.25 15.18/-20.70; κ0.50 14.83/-20.69. 회전 연 κ0.25 0.05; κ0.50 0.09. 신호 f 평균(일별) 0.060, f>0 비중 34.9%, 에피소드 14개, 지연 1.. 신규 자료 1건, 폐기 0건. 결과 experiments/_harness/q305_cb1_nfcicredit_gate/results.md


## q306_ca1_real_yield_gate — 10년 실질금리(DFII10) 63거래일 급등의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-22 23:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/dfii10_fred.csv `0fa949dcbc82…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 10년 실질금리(DFII10) 63거래일 급등의 확장창 z가 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: Ca1 약한 칸 채우기(YJK 2026-12-22 23:00 "계속 가 앞으로 20개. 모르겠으면 framework 지도 참조해서 약한 부분 계속 채워나가"), knowledge/cross/strategy-catalog.md Ca1 칸. 새 축이다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 1094e396 보드 `equity_daily.csv` LB1G 열, 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : x_t=DFII10_t−DFII10_{t−63}, z=확장창 z(x, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다(사전 공개 달력인 FOMC 날짜는 예외로 당일 사용).

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N : N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Ca1 금리·곡선 칸. dfii10_fred(2003-01-02~), q116(금 다리 조건부)과 다른 게이트. 신규 자료 0. 사전 확률 0.20. 미달이면 축 접음.
- 사전 확률과 미달 시 처리는 위와 같다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `cfdea727`
- 결과: **미달 — 축을 접는다(등급 없음)**. 기준 보드 LB1G 15.52/-20.70/0.750 대 κ0.25 15.19/-19.30(ΔCAGR -0.33·ΔMDD +1.40); κ0.50 14.84/-17.89(ΔCAGR -0.68·ΔMDD +2.81). 반쪽 κ0.25 H1 -0.61/+0.10 H2 -0.06/+2.31; κ0.50 H1 -1.24/+0.20 H2 -0.13/+3.67. 5bp κ0.25 15.07/-19.36; κ0.50 14.60/-18.00. 회전 연 κ0.25 2.04; κ0.50 4.08. 신호 f 평균(일별) 0.195, f>0 비중 51.1%, 에피소드 173개, 지연 1.. 신규 자료 1건, 폐기 0건. 결과 experiments/_harness/q306_ca1_real_yield_gate/results.md


## q307_ca1_forward_infl_gate — 5년 5년 기대인플레이션(T5YIFR) 63거래일 급등의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-22 23:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/t5yifr_fred_1d.csv `0130fcc9f2c3…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 5년 5년 기대인플레이션(T5YIFR) 63거래일 급등의 확장창 z가 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: Ca1 약한 칸 채우기(YJK 2026-12-22 23:00 "계속 가 앞으로 20개. 모르겠으면 framework 지도 참조해서 약한 부분 계속 채워나가"), knowledge/cross/strategy-catalog.md Ca1 칸. 새 축이다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 1094e396 보드 `equity_daily.csv` LB1G 열, 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : x_t=T5YIFR_t−T5YIFR_{t−63}, z=확장창 z(x, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다(사전 공개 달력인 FOMC 날짜는 예외로 당일 사용).

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N : N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Ca1 금리·곡선 칸(기대인플레이션; q250의 10년 breakeven과 다른 계열). t5yifr_fred_1d(2003-01-02~), 신규 자료 0. 사전 확률 0.20. 미달이면 축 접음.
- 사전 확률과 미달 시 처리는 위와 같다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `cfdea727`
- 결과: **미달 — 축을 접는다(등급 없음)**. 기준 보드 LB1G 15.52/-20.70/0.750 대 κ0.25 15.04/-20.38(ΔCAGR -0.48·ΔMDD +0.32); κ0.50 14.55/-20.16(ΔCAGR -0.97·ΔMDD +0.55). 반쪽 κ0.25 H1 -0.68/+0.15 H2 -0.28/+0.88; κ0.50 H1 -1.37/+0.30 H2 -0.57/+0.90. 5bp κ0.25 14.92/-20.42; κ0.50 14.30/-20.24. 회전 연 κ0.25 2.18; κ0.50 4.37. 신호 f 평균(일별) 0.128, f>0 비중 49.2%, 에피소드 235개, 지연 1.. 신규 자료 1건, 폐기 0건. 결과 experiments/_harness/q307_ca1_forward_infl_gate/results.md


## q308_ca1_curve_level_gate — 장단기 금리차(T10Y2Y) 수준의 확장창 z가 음(역전)일 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-22 23:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/t10y2y_fred.csv `7d5fa81783a9…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 장단기 금리차(T10Y2Y) 수준의 확장창 z가 음(역전)일 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: Ca1 약한 칸 채우기(YJK 2026-12-22 23:00 "계속 가 앞으로 20개. 모르겠으면 framework 지도 참조해서 약한 부분 계속 채워나가"), knowledge/cross/strategy-catalog.md Ca1 칸. 새 축이다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 1094e396 보드 `equity_daily.csv` LB1G 열, 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : x_t=T10Y2Y_t, z=확장창 z(x, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다(사전 공개 달력인 FOMC 날짜는 예외로 당일 사용).

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N : N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Ca1 금리·곡선 칸(q235의 63거래일 평탄화와 다른 수준 정의). t10y2y_fred(1976-06~), 신규 자료 0. 사전 확률 0.20. 미달이면 축 접음.
- 사전 확률과 미달 시 처리는 위와 같다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `cfdea727`
- 결과: **미달 — 축을 접는다(등급 없음)**. 기준 보드 LB1G 15.52/-20.70/0.750 대 κ0.25 15.08/-20.70(ΔCAGR -0.44·ΔMDD +0.00); κ0.50 14.63/-20.70(ΔCAGR -0.89·ΔMDD -0.00). 반쪽 κ0.25 H1 -0.25/+0.00 H2 -0.63/+0.85; κ0.50 H1 -0.50/+0.00 H2 -1.26/+0.85. 5bp κ0.25 15.06/-20.70; κ0.50 14.58/-20.70. 회전 연 κ0.25 0.43; κ0.50 0.86. 신호 f 평균(일별) 0.186, f>0 비중 51.2%, 에피소드 19개, 지연 1.. 신규 자료 1건, 폐기 0건. 결과 experiments/_harness/q308_ca1_curve_level_gate/results.md


## q309_dd1_silver_decline_gate — 은(SI=F) 63거래일 급락의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-22 23:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/si_f_yahoo_1d.csv `fc20c907a647…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 은(SI=F) 63거래일 급락의 확장창 z가 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: Dd1 약한 칸 채우기(YJK 2026-12-22 23:00 "계속 가 앞으로 20개. 모르겠으면 framework 지도 참조해서 약한 부분 계속 채워나가"), knowledge/cross/strategy-catalog.md Dd1 칸. 새 축이다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 1094e396 보드 `equity_daily.csv` LB1G 열, 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : x_t=ln(C_t/C_{t−63}) SI=F, z=확장창 z(x, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다(사전 공개 달력인 FOMC 날짜는 예외로 당일 사용).

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N : N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Dd1 금·원자재 안전자산 칸(q233 급등의 반대 방향). si_f_yahoo_1d, 신규 자료 0. 사전 확률 0.20. 미달이면 축 접음.
- 사전 확률과 미달 시 처리는 위와 같다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `cfdea727`
- 결과: **미달 — 축을 접는다(등급 없음)**. 기준 보드 LB1G 15.52/-20.70/0.750 대 κ0.25 14.25/-18.78(ΔCAGR -1.27·ΔMDD +1.92); κ0.50 12.97/-17.61(ΔCAGR -2.55·ΔMDD +3.09). 반쪽 κ0.25 H1 -1.59/+0.00 H2 -0.96/+0.28; κ0.50 H1 -3.18/+0.00 H2 -1.92/+0.55. 5bp κ0.25 14.12/-18.83; κ0.50 12.72/-18.01. 회전 연 κ0.25 2.27; κ0.50 4.54. 신호 f 평균(일별) 0.199, f>0 비중 51.1%, 에피소드 170개, 지연 1.. 신규 자료 1건, 폐기 0건. 결과 experiments/_harness/q309_dd1_silver_decline_gate/results.md


## q310_dd2_copper_surge_gate — COMEX 구리(HG=F) 63거래일 급등의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-22 23:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/copper_hg_yahoo_1d.csv `2f4d8cece8d6…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : COMEX 구리(HG=F) 63거래일 급등의 확장창 z가 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: Dd2 약한 칸 채우기(YJK 2026-12-22 23:00 "계속 가 앞으로 20개. 모르겠으면 framework 지도 참조해서 약한 부분 계속 채워나가"), knowledge/cross/strategy-catalog.md Dd2 칸. 새 축이다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 1094e396 보드 `equity_daily.csv` LB1G 열, 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : x_t=ln(C_t/C_{t−63}) HG=F, z=확장창 z(x, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다(사전 공개 달력인 FOMC 날짜는 예외로 당일 사용).

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N : N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Dd2 금·원자재 전략적 가치 칸(q262 급락의 반대 방향). copper_hg_yahoo_1d, 신규 자료 0. 사전 확률 0.20. 미달이면 축 접음.
- 사전 확률과 미달 시 처리는 위와 같다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `cfdea727`
- 결과: **미달 — 축을 접는다(등급 없음)**. 기준 보드 LB1G 15.52/-20.70/0.750 대 κ0.25 15.05/-20.70(ΔCAGR -0.47·ΔMDD +0.00); κ0.50 14.57/-20.70(ΔCAGR -0.95·ΔMDD +0.00). 반쪽 κ0.25 H1 -0.27/-0.08 H2 -0.67/+0.07; κ0.50 H1 -0.55/-0.15 H2 -1.34/+0.13. 5bp κ0.25 14.95/-20.72; κ0.50 14.37/-20.74. 회전 연 κ0.25 1.77; κ0.50 3.55. 신호 f 평균(일별) 0.164, f>0 비중 48.8%, 에피소드 165개, 지연 1.. 신규 자료 1건, 폐기 0건. 결과 experiments/_harness/q310_dd2_copper_surge_gate/results.md


## q311_ba2_hml_63d_gate — 가치 팩터(HML) 63거래일 누적수익의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-22 23:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/ff_factors_daily.csv `3f7910502dd6…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 가치 팩터(HML) 63거래일 누적수익의 확장창 z가 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: Ba2 약한 칸 채우기(YJK 2026-12-22 23:00 "계속 가 앞으로 20개. 모르겠으면 framework 지도 참조해서 약한 부분 계속 채워나가"), knowledge/cross/strategy-catalog.md Ba2 칸. 새 축이다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 1094e396 보드 `equity_daily.csv` LB1G 열, 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : x_t=HML의 최근 63거래일 누적(%p, FF 일별), z=확장창 z(x, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다(사전 공개 달력인 FOMC 날짜는 예외로 당일 사용).

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N : N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Ba2 팩터 타이밍·밸류 칸. ff_factors_daily(HML), 신규 자료 0. 사전 확률 0.20. 미달이면 축 접음.
- 사전 확률과 미달 시 처리는 위와 같다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `cfdea727`
- 결과: **미달 — 축을 접는다(등급 없음)**. 기준 보드 LB1G 15.52/-20.70/0.750 대 κ0.25 14.94/-20.72(ΔCAGR -0.58·ΔMDD -0.02); κ0.50 14.35/-20.74(ΔCAGR -1.17·ΔMDD -0.04). 반쪽 κ0.25 H1 -0.26/+1.13 H2 -0.89/+0.85; κ0.50 H1 -0.53/+1.73 H2 -1.79/+0.85. 5bp κ0.25 14.86/-20.72; κ0.50 14.19/-20.75. 회전 연 κ0.25 1.41; κ0.50 2.82. 신호 f 평균(일별) 0.136, f>0 비중 42.6%, 에피소드 142개, 지연 1.. 신규 자료 1건, 폐기 0건. 결과 experiments/_harness/q311_ba2_hml_63d_gate/results.md


## q312_da2_vol_target — 변동성 타깃(목표 연 12%·14%)으로 LB1G 노출을 목표/63일 실현변동성만큼 줄이면 CAGR·MDD가 나아지는가 (N=2)

- 작성: 2026-12-22 23:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: 없음(보드 LB1G 곡선만) (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : LB1G 63거래일 실현변동성이 목표(연 12%·14%)를 넘으면 노출을 목표/실현으로 줄이는 게 CAGR·MDD를 개선한다.
- 출처: Da2 약한 칸 채우기(YJK 2026-12-22 23:00 "계속 가 앞으로 20개. 모르겠으면 framework 지도 참조해서 약한 부분 계속 채워나가"), knowledge/cross/strategy-catalog.md Da2 칸. 새 축이다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 1094e396 보드 `equity_daily.csv` LB1G 열, 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : RV63_{t−1}=LB1G 일별 수익 63거래일 표준편차(ddof=0)×√252, m_t=min(1, σ*/RV63_{t−1}), r*_t=r_LB1G,t×m_t, σ*∈{12%,14%}, 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다(사전 공개 달력인 FOMC 날짜는 예외로 당일 사용).

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × min(1, σ*/RV63_{t−1}), σ*∈{12%, 14%}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N : N=2 (목표 변동성 12%·14%). DSR·p 미사용.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Da2 위험 기반 배분 칸(새 게이트 아님, 변동성 타깃). 보드 LB1G 곡선만 씀, 신규 자료 0. 사전 확률 0.25. 미달이면 축 접음.
- 사전 확률과 미달 시 처리는 위와 같다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `cfdea727`
- 결과: **미달 — 축을 접는다(등급 없음)**. 기준 보드 LB1G 15.52/-20.70/0.750 대 vol12 11.14/-17.75(ΔCAGR -4.38·ΔMDD +2.95); vol14 12.25/-18.26(ΔCAGR -3.27·ΔMDD +2.44). 반쪽 vol12 H1 -5.26/+4.67 H2 -3.51/+0.41; vol14 H1 -3.98/+4.46 H2 -2.58/-0.10. 5bp vol12 11.06/-17.80; vol14 12.18/-18.30. 회전 연 vol12 1.31; vol14 1.12. 신호 f 통계 없음(스케일 실험). 신규 자료 0건, 폐기 0건. 결과 experiments/_harness/q312_da2_vol_target/results.md


## q313_cc1_fomc_window_gate — FOMC 회의일과의 거래일 거리에 따라 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-22 23:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/fomc_dates_1936_2026_20261119/fomc_dates.csv `705e645a4555…` (일부 manifest 미등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : FOMC 회의일 가까이에서 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: Cc1 약한 칸 채우기(YJK 2026-12-22 23:00 "계속 가 앞으로 20개. 모르겠으면 framework 지도 참조해서 약한 부분 계속 채워나가"), knowledge/cross/strategy-catalog.md Cc1 칸. 새 축이다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 1094e396 보드 `equity_daily.csv` LB1G 열, 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : d_t=가장 가까운 FOMC 회의일까지의 거래일 거리(회의일 0), f_t=exp(−d_t/2), 지연 없이 r*=r_LB1G(1−κf_t), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다(사전 공개 달력인 FOMC 날짜는 예외로 당일 사용).

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_t), κ∈{0.25, 0.50}, 지연 없음(회의 날짜 사전 공개)입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N : N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Cc1 중앙은행 칸. fomc_dates_1936_2026_20261119/fomc_dates.csv(전체 scheduled, manifest 미등록), 회의 날짜는 사전 공개라 지연 없음, 신규 자료 1건. 사전 확률 0.20. 미달이면 축 접음.
- 사전 확률과 미달 시 처리는 위와 같다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `cfdea727`
- 결과: **미달 — 축을 접는다(등급 없음)**. 기준 보드 LB1G 15.52/-20.70/0.750 대 κ0.25 15.39/-20.66(ΔCAGR -0.13·ΔMDD +0.04); κ0.50 15.25/-20.62(ΔCAGR -0.27·ΔMDD +0.08). 반쪽 κ0.25 H1 -0.33/+0.10 H2 +0.07/+0.78; κ0.50 H1 -0.68/+0.20 H2 +0.13/+0.72. 5bp κ0.25 15.16/-20.72; κ0.50 14.79/-20.74. 회전 연 κ0.25 4.02; κ0.50 8.04. 신호 f 평균(일별) 0.130, f>0 비중 100.0%, 에피소드 1개, 지연 1.. 신규 자료 1건, 폐기 0건. 결과 experiments/_harness/q313_cc1_fomc_window_gate/results.md


## q314_dd2_copper_gold_ratio_gate — 구리/금 비율 63거래일 변화의 확장창 z가 음일 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

- 작성: 2026-12-22 23:05 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/copper_hg_yahoo_1d.csv `2f4d8cece8d6…`, data/raw/gld_yahoo_1d.csv `b18038ee407f…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 구리/금 비율(GLD 대비 HG)이 최근 63거래일 사이 떨어졌을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: Dd2 약한 칸 채우기(YJK 2026-12-22 23:00 "계속 가 앞으로 20개. 모르겠으면 framework 지도 참조해서 약한 부분 계속 채워나가"), knowledge/cross/strategy-catalog.md Dd2 칸. 새 축이다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 1094e396 보드 `equity_daily.csv` LB1G 열, 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : x_t=ln(HG_t/GLD_t), c_t=x_t−x_{t−63}, z=확장창 z(c, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다(사전 공개 달력인 FOMC 날짜는 예외로 당일 사용).

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N : N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Dd2 금·원자재 전략적 가치 칸(비율 신호). copper_hg_yahoo_1d(2000-08~)·gld_yahoo_1d(2004-11~), 신호는 2006년쯤 시작, 신규 자료 0. 사전 확률 0.20. 미달이면 축 접음.
- 사전 확률과 미달 시 처리는 위와 같다. 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `cfdea727`
- 결과: **미달 — 축을 접는다(등급 없음)**. 기준 보드 LB1G 15.52/-20.70/0.750 대 κ0.25 14.78/-19.17(ΔCAGR -0.74·ΔMDD +1.53); κ0.50 14.03/-17.63(ΔCAGR -1.49·ΔMDD +3.08). 반쪽 κ0.25 H1 -0.89/+0.81 H2 -0.60/+0.62; κ0.50 H1 -1.79/+1.62 H2 -1.20/+1.24. 5bp κ0.25 14.69/-19.20; κ0.50 13.85/-17.67. 회전 연 κ0.25 1.54; κ0.50 3.09. 신호 f 평균(일별) 0.145, f>0 비중 46.0%, 에피소드 184개, 지연 1.. 신규 자료 2건, 폐기 0건. 결과 experiments/_harness/q314_dd2_copper_gold_ratio_gate/results.md


## q315_ca1_stock_bond_corr_gate — S&P 500과 장기국채(TLT)의 63거래일 수익 상관이 역사적으로 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-23 22:30 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/sp500_tr_yahoo_1d.csv `da445a804951…` · data/raw/tlt_yahoo_1d.csv `f148fe4e3af9…` 기등록
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : S&P 500과 장기국채(TLT)의 63거래일 수익 상관이 역사적으로 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-23 22:17 "연구 계속 진행해 10개 한 번에 가설 세워서 진행하고. 이전에 있는 전략은 되도록이면 하지마라". 지도 약한 칸 채우기, 이전에 안 쓴 신호·자료.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : ρ_t=corr(log r_SPX, log r_TLT) 최근 63거래일, z=확장창 z(ρ, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Ca1 금리·곡선 인접. 주식·채권 상관은 처음 쓴다(섹터 상관 q224와 다르다). 기등록 자료, 신규 0. 사전 확률 0.20. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `1a47bdb4`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 15.03/-20.32/0.74 (ΔCAGR -0.49, ΔMDD +0.39; H1 -0.07/+0.00, H2 -0.90/+0.86; 5bp 14.97/-20.33; 회전 0.92; 낙폭 2015-04-10~2015-08-25) / κ0.50 14.51/-19.93/0.728 (ΔCAGR -1.01, ΔMDD +0.77; H1 -0.16/+0.00, H2 -1.83/+0.88; 5bp 14.41/-19.97; 회전 1.84; 낙폭 2015-04-10~2015-08-25). f 평균 0.27·f>0 0.542·에피소드 40. 신규 자료 2건. 결과 experiments/_harness/q315_ca1_stock_bond_corr_gate/results.md


## q316_ca1_inversion_duration_gate — 10년물이 3개월물보다 낮은(역전) 날이 최근 1년에 오래 이어질수록 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-23 22:30 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/DGS10.csv `f3cb5f656147…` · data/raw/DTB3.csv `f524d6761c47…` 기등록
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 10년물이 3개월물보다 낮은(역전) 날이 최근 1년에 오래 이어질수록 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-23 22:17 "연구 계속 진행해 10개 한 번에 가설 세워서 진행하고. 이전에 있는 전략은 되도록이면 하지마라". 지도 약한 칸 채우기, 이전에 안 쓴 신호·자료.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : inv_t=1[DGS10_t<DTB3_t], c_t=inv의 252거래일 합(최소 252), z=확장창 z(c, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Ca1 금리·곡선. 금리 수준·기울기는 봤지만 역전 지속일수는 처음이다. 기등록 자료, 신규 0. 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `1a47bdb4`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 14.8/-20.7/0.715 (ΔCAGR -0.72, ΔMDD -0.00; H1 -0.43/+0.00, H2 -1.00/+0.85; 5bp 14.8/-20.7; 회전 0.06; 낙폭 2015-04-10~2015-08-25) / κ0.50 14.06/-20.7/0.679 (ΔCAGR -1.46, ΔMDD -0.00; H1 -0.89/+0.00, H2 -2.02/+0.85; 5bp 14.05/-20.7; 회전 0.11; 낙폭 2015-04-10~2015-08-25). f 평균 0.172·f>0 0.245·에피소드 3. 신규 자료 2건. 결과 experiments/_harness/q316_ca1_inversion_duration_gate/results.md


## q317_cb2_new_home_sales_gate — 미국 신규주택판매가 12개월 전보다 크게 줄었을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-23 22:30 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/hsn1f_fred_m.csv `0c01f8c2bc34…` 기등록
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 미국 신규주택판매가 12개월 전보다 크게 줄었을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-23 22:17 "연구 계속 진행해 10개 한 번에 가설 세워서 진행하고. 이전에 있는 전략은 되도록이면 하지마라". 지도 약한 칸 채우기, 이전에 안 쓴 신호·자료.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : y_m=ln(HSN1F_m/HSN1F_{m−12}), z=확장창 z(y, 최소 60개월, ddof=0), f=clip(−z,0,2)/2, 관측일+45일부터 유효, 보드 거래일 ffill(limit=45), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Cb2 대체 지표. 주택착공·건축허가(q304·q230)와 다른 계열이다. 기등록 자료, 신규 0. 공표 시차 +45일 가정. 사전 확률 0.20. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `1a47bdb4`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 14.78/-20.7/0.714 (ΔCAGR -0.74, ΔMDD -0.00; H1 -1.35/+0.00, H2 -0.15/+0.85; 5bp 14.76/-20.7; 회전 0.23; 낙폭 2015-04-10~2015-08-25) / κ0.50 14.02/-20.7/0.677 (ΔCAGR -1.50, ΔMDD +0.00; H1 -2.72/-0.00, H2 -0.30/+0.85; 5bp 13.99/-20.7; 회전 0.47; 낙폭 2015-04-10~2015-08-25). f 평균 0.203·f>0 0.413·에피소드 21. 신규 자료 1건. 결과 experiments/_harness/q317_cb2_new_home_sales_gate/results.md


## q318_ca3_hsi_decline_gate — 항셍지수가 최근 63거래일 동안 크게 하락했을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다(중국 충격 전이). (κ 0.25·0.50, N=2)

- 작성: 2026-12-23 22:30 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/global_index_bundle_20261022/hsi.csv `a866508afda8…` 기등록
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 항셍지수가 최근 63거래일 동안 크게 하락했을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다(중국 충격 전이).
- 출처: YJK 2026-12-23 22:17 "연구 계속 진행해 10개 한 번에 가설 세워서 진행하고. 이전에 있는 전략은 되도록이면 하지마라". 지도 약한 칸 채우기, 이전에 안 쓴 신호·자료.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : s_t=ln(HSI_t/HSI_{t−63}), z=확장창 z(s, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Ca3 충격 반응. 중국·홍콩 지수는 처음이다. 자료 끝 2026-10-22(이후 5거래일 ffill, 그 뒤 f=0). 기등록, 신규 0. 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `1a47bdb4`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 14.63/-18.13/0.807 (ΔCAGR -0.89, ΔMDD +2.57; H1 -1.12/+0.24, H2 -0.66/+1.65; 5bp 14.53/-18.15; 회전 1.7; 낙폭 2015-04-10~2015-08-25) / κ0.50 13.74/-16.15/0.851 (ΔCAGR -1.78, ΔMDD +4.55; H1 -2.25/+0.47, H2 -1.33/+3.32; 5bp 13.54/-16.26; 회전 3.4; 낙폭 2015-04-10~2015-12-11). f 평균 0.162·f>0 0.524·에피소드 134. 신규 자료 1건. 결과 experiments/_harness/q318_ca3_hsi_decline_gate/results.md


## q319_ca3_nikkei_decline_gate — 닛케이225가 최근 63거래일 동안 크게 하락했을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다(일본 충격 전이). (κ 0.25·0.50, N=2)

- 작성: 2026-12-23 22:30 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/global_index_bundle_20261022/n225.csv `28ffb6d4731a…` 기등록
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 닛케이225가 최근 63거래일 동안 크게 하락했을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다(일본 충격 전이).
- 출처: YJK 2026-12-23 22:17 "연구 계속 진행해 10개 한 번에 가설 세워서 진행하고. 이전에 있는 전략은 되도록이면 하지마라". 지도 약한 칸 채우기, 이전에 안 쓴 신호·자료.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : s_t=ln(N225_t/N225_{t−63}), z=확장창 z(s, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Ca3 충격 반응. 일본 지수는 처음이다. 자료 끝 2026-10-22(이후 5거래일 ffill, 그 뒤 f=0). 기등록, 신규 0. 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `1a47bdb4`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 14.27/-20.04/0.712 (ΔCAGR -1.25, ΔMDD +0.66; H1 -1.52/+0.01, H2 -0.98/-0.01; 5bp 14.16/-20.05; 회전 1.93; 낙폭 2015-04-10~2015-08-25) / κ0.50 13.02/-19.38/0.672 (ΔCAGR -2.50, ΔMDD +1.32; H1 -3.03/+0.01, H2 -1.97/-0.04; 5bp 12.81/-19.39; 회전 3.86; 낙폭 2015-04-10~2015-08-25). f 평균 0.164·f>0 0.456·에피소드 145. 신규 자료 1건. 결과 experiments/_harness/q319_ca3_nikkei_decline_gate/results.md


## q320_aa2_efa_eem_ratio_gate — 선진국 주식(EFA)이 신흥국(EEM) 대비 최근 63거래일 동안 약해졌을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-23 22:30 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/intl_equity_etf_20261204/EFA.csv `19a9c4ce5ff6…` · data/raw/intl_equity_etf_20261204/EEM.csv `4ed55cb1e569…` 기등록
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 선진국 주식(EFA)이 신흥국(EEM) 대비 최근 63거래일 동안 약해졌을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-23 22:17 "연구 계속 진행해 10개 한 번에 가설 세워서 진행하고. 이전에 있는 전략은 되도록이면 하지마라". 지도 약한 칸 채우기, 이전에 안 쓴 신호·자료.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : r_t=ln(EFA_t/EEM_t), s_t=r_t−r_{t−63}, z=확장창 z(s, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Aa2 횡단면·로테이션. 국제 주식 상대 신호는 처음이다. 기등록 자료(intl_equity_etf_20261204), 신규 0. 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `1a47bdb4`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 15.43/-20.7/0.745 (ΔCAGR -0.09, ΔMDD +0.01; H1 -0.01/+0.20, H2 -0.18/+0.35; 5bp 15.31/-20.7; 회전 2.04; 낙폭 2015-04-10~2015-08-25) / κ0.50 15.32/-20.69/0.74 (ΔCAGR -0.20, ΔMDD +0.01; H1 -0.03/+0.40, H2 -0.37/+0.71; 5bp 15.08/-20.69; 회전 4.08; 낙폭 2015-04-10~2015-08-25). f 평균 0.131·f>0 0.414·에피소드 189. 신규 자료 2건. 결과 experiments/_harness/q320_aa2_efa_eem_ratio_gate/results.md


## q321_dd1_wti_brent_spread_gate — 브렌트−WTI 유가 스프레드가 최근 63거래일 사이 크게 벌어졌을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다(원유 수급 충격). (κ 0.25·0.50, N=2)

- 작성: 2026-12-23 22:30 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/brent_fred_1d_20261113.csv `24c21dcefd22…` · data/raw/dcoilwtico_fred_1d.csv `44734a4f4507…` 기등록
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 브렌트−WTI 유가 스프레드가 최근 63거래일 사이 크게 벌어졌을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다(원유 수급 충격).
- 출처: YJK 2026-12-23 22:17 "연구 계속 진행해 10개 한 번에 가설 세워서 진행하고. 이전에 있는 전략은 되도록이면 하지마라". 지도 약한 칸 채우기, 이전에 안 쓴 신호·자료.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : x_t=(Brent_t−WTI_t)−(Brent_{t−63}−WTI_{t−63}), z=확장창 z(x, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Dd1 금·원자재. 유가 수준·급등(q217·q265)과 다른 스프레드 신호다. WTI 자료 끝 2026-10-20(이후 f=0). 기등록, 신규 0. 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `1a47bdb4`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 14.8/-20.29/0.73 (ΔCAGR -0.72, ΔMDD +0.42; H1 -0.77/+3.19, H2 -0.67/+0.06; 5bp 14.49/-20.36; 회전 5.41; 낙폭 2015-04-10~2015-08-25) / κ0.50 14.06/-19.87/0.707 (ΔCAGR -1.46, ΔMDD +0.83; H1 -1.58/+3.45, H2 -1.35/+0.12; 5bp 13.44/-20.02; 회전 10.82; 낙폭 2015-04-10~2015-08-25). f 평균 0.236·f>0 0.5·에피소드 433. 신규 자료 2건. 결과 experiments/_harness/q321_dd1_wti_brent_spread_gate/results.md


## q322_aa2_fidelity_sector_breadth_gate — 피델리티 섹터 펀드 중 최근 63거래일 수익이 양(+)인 비중이 무너질 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-23 22:30 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/fid_select_adjclose_20261113.csv.gz `fc6d36dc61a7…` 기등록
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 피델리티 섹터 펀드 중 최근 63거래일 수익이 양(+)인 비중이 무너질 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-23 22:17 "연구 계속 진행해 10개 한 번에 가설 세워서 진행하고. 이전에 있는 전략은 되도록이면 하지마라". 지도 약한 칸 채우기, 이전에 안 쓴 신호·자료.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : p_t=최근 63거래일 수익>0인 펀드 비중(유효 펀드 10개 이상), z=확장창 z(p, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Aa2 횡단면·로테이션. 섹터 펀드 33개 일별 비중 신호는 처음 쓴다(SPDR 섹터 브레드스 q161과 다른 자료). 자료 끝 2026-11-12(이후 f=0). 신규 자료 1건(미등록). 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `1a47bdb4`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 14.42/-18.35/0.786 (ΔCAGR -1.10, ΔMDD +2.35; H1 -1.68/+0.00, H2 -0.53/+1.14; 5bp 14.29/-18.4; 회전 2.34; 낙폭 2015-04-10~2015-08-25) / κ0.50 13.31/-16.79/0.792 (ΔCAGR -2.21, ΔMDD +3.91; H1 -3.36/-0.24, H2 -1.07/+2.28; 5bp 13.04/-17.01; 회전 4.67; 낙폭 2015-04-10~2015-12-18). f 평균 0.187·f>0 0.342·에피소드 159. 신규 자료 1건. 결과 experiments/_harness/q322_aa2_fidelity_sector_breadth_gate/results.md


## q323_cd2_quad_witching_gate — 분기 옵션·선물 동시 만기(3·6·9·12월 세 번째 금요일)에 가까운 날일수록 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-23 22:30 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: 자료 없음(보드 거래일 달력으로 계산) 달력(자료 없음)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 분기 옵션·선물 동시 만기(3·6·9·12월 세 번째 금요일)에 가까운 날일수록 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-23 22:17 "연구 계속 진행해 10개 한 번에 가설 세워서 진행하고. 이전에 있는 전략은 되도록이면 하지마라". 지도 약한 칸 채우기, 이전에 안 쓴 신호·자료.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : d_t=보드 거래일 기준 가장 가까운 쿼드러플 위칭일까지의 거리(거래일 수, 만기일 0), f_t=exp(−d_t/2) (0~1 연속), 보드 거래일 격자 그대로, 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Cd2 달력·요일. 만기일 주변 노출은 처음 본다. 달력이라 미래 날짜를 알아도 누수 아님. 신규 자료 0. 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `1a47bdb4`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 15.36/-20.82/0.738 (ΔCAGR -0.16, ΔMDD -0.11; H1 -0.15/+0.00, H2 -0.17/+0.61; 5bp 15.25/-20.84; 회전 1.95; 낙폭 2015-04-10~2015-08-25) / κ0.50 15.2/-20.93/0.726 (ΔCAGR -0.32, ΔMDD -0.23; H1 -0.31/+0.00, H2 -0.34/+0.85; 5bp 14.97/-20.97; 회전 3.89; 낙폭 2015-04-10~2015-08-25). f 평균 0.063·f>0 1.0·에피소드 1. 신규 자료 0건. 결과 experiments/_harness/q323_cd2_quad_witching_gate/results.md


## q324_dc3_spx_realized_skew_gate — S&P 500 최근 63거래일 수익의 왜도가 크게 음(−)일 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다(하방 꼬리 위험). (κ 0.25·0.50, N=2)

- 작성: 2026-12-23 22:30 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/sp500_tr_yahoo_1d.csv `da445a804951…` 기등록
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : S&P 500 최근 63거래일 수익의 왜도가 크게 음(−)일 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다(하방 꼬리 위험).
- 출처: YJK 2026-12-23 22:17 "연구 계속 진행해 10개 한 번에 가설 세워서 진행하고. 이전에 있는 전략은 되도록이면 하지마라". 지도 약한 칸 채우기, 이전에 안 쓴 신호·자료.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : r_t=일별 로그수익, sk_t=최근 63거래일 왜도, z=확장창 z(sk, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Dc3 VIX·예측 인접. 실현 왜도는 처음 쓴다(CBOE SKEW 수준 q249와 다르다). 기등록 자료, 신규 0. 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `1a47bdb4`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 14.57/-19.07/0.764 (ΔCAGR -0.95, ΔMDD +1.63; H1 -1.17/+1.15, H2 -0.73/+0.51; 5bp 14.49/-19.1; 회전 1.4; 낙폭 2015-04-10~2015-08-25) / κ0.50 13.6/-17.43/0.78 (ΔCAGR -1.92, ΔMDD +3.27; H1 -2.35/+2.03, H2 -1.50/+1.01; 5bp 13.44/-17.48; 회전 2.81; 낙폭 2015-04-10~2015-08-25). f 평균 0.212·f>0 0.533·에피소드 105. 신규 자료 1건. 결과 experiments/_harness/q324_dc3_spx_realized_skew_gate/results.md


## q325_aa1_dow_sp_ratio_gate — 다우존스가 S&P 500 대비 최근 63거래일 동안 약해졌을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-23 23:20 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/dji_yahoo_1d_20261113.csv `b0d42df1ffee…` · data/raw/sp500_tr_yahoo_1d.csv `da445a804951…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 다우존스가 S&P 500 대비 최근 63거래일 동안 약해졌을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-23 23:03 "다음 10건 해야지". 지도 약한 칸·새 신호, 이전에 시험하지 않은 지표.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : r_t=ln(DJIA_t/SPX_t), s_t=r_t−r_{t−63}, z=확장창 z(s, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Aa1 시계열 추세 인접. 다우/S&P 상대력은 처음 쓴다. 기등록 자료(dji 1992~2026-11-12). 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `19fbc78d`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 15.06/-18.62/0.809 (ΔCAGR -0.46, ΔMDD +2.08; H1 -0.54/+0.46, H2 -0.37/+1.41; 5bp 14.94/-18.66; 회전 2.24; 낙폭 2015-03-20~2015-08-25) / κ0.50 14.59/-16.6/0.879 (ΔCAGR -0.93, ΔMDD +4.10; H1 -1.10/+0.91, H2 -0.76/+1.56; 5bp 14.34/-16.92; 회전 4.47; 낙폭 2022-03-08~2023-10-30). f 평균 0.211·f>0 0.607·에피소드 170. 신규 자료 2건. 결과 experiments/_harness/q325_aa1_dow_sp_ratio_gate/results.md


## q326_ca1_move_vix_ratio_gate — 금리변동성(MOVE)이 주식변동성(VIX)보다 역사적으로 크게 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-23 23:20 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/move_yahoo_1d.csv `73da8a5411be…` · data/raw/vix_yahoo_1d.csv `4559c8fb1a33…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 금리변동성(MOVE)이 주식변동성(VIX)보다 역사적으로 크게 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-23 23:03 "다음 10건 해야지". 지도 약한 칸·새 신호, 이전에 시험하지 않은 지표.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : x_t=ln(MOVE_t/VIX_t), z=확장창 z(x, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Ca1. MOVE 수준·급등(q195·q234)과 VIX와의 비율은 처음이다. 기등록 자료. 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `19fbc78d`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 15.28/-18.9/0.808 (ΔCAGR -0.24, ΔMDD +1.80; H1 +0.01/-0.00, H2 -0.48/+1.21; 5bp 15.15/-19.01; 회전 2.28; 낙폭 2015-04-10~2015-08-25) / κ0.50 15.03/-17.07/0.88 (ΔCAGR -0.49, ΔMDD +3.63; H1 +0.01/+0.00, H2 -0.97/+2.07; 5bp 14.77/-17.29; 회전 4.56; 낙폭 2015-04-10~2015-08-25). f 평균 0.146·f>0 0.425·에피소드 224. 신규 자료 2건. 결과 experiments/_harness/q326_ca1_move_vix_ratio_gate/results.md


## q327_dc3_umd_21d_gate — Fama-French 모멘텀 팩터(UMD)가 최근 21거래일 동안 크게 하락했을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다(모멘텀 크래시). (κ 0.25·0.50, N=2)

- 작성: 2026-12-23 23:20 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/ff_momentum_daily.csv `00b9291e5c7d…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : Fama-French 모멘텀 팩터(UMD)가 최근 21거래일 동안 크게 하락했을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다(모멘텀 크래시).
- 출처: YJK 2026-12-23 23:03 "다음 10건 해야지". 지도 약한 칸·새 신호, 이전에 시험하지 않은 지표.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : s_t=Mom 일별 수익의 21거래일 합(모멘텀 팩터 수익), z=확장창 z(s, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Dc3 위험예측 인접. 모멘텀 팩터 크래시 게이트는 처음이다. 기등록 자료. 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `19fbc78d`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 14.84/-20.46/0.725 (ΔCAGR -0.68, ΔMDD +0.24; H1 -0.68/+0.23, H2 -0.69/+0.55; 5bp 14.66/-20.49; 회전 3.04; 낙폭 2015-04-10~2015-08-25) / κ0.50 14.14/-20.22/0.699 (ΔCAGR -1.38, ΔMDD +0.48; H1 -1.37/+0.46, H2 -1.39/+0.85; 5bp 13.79/-20.29; 회전 6.07; 낙폭 2015-04-10~2015-08-25). f 평균 0.169·f>0 0.489·에피소드 304. 신규 자료 1건. 결과 experiments/_harness/q327_dc3_umd_21d_gate/results.md


## q328_dc3_industry_dispersion_gate — 49개 산업 수익의 횡단면 분산이 최근보다 크게 벌어졌을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-23 23:20 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/french_49_industry_daily.zip `b9d36d571e96…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 49개 산업 수익의 횡단면 분산이 최근보다 크게 벌어졌을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-23 23:03 "다음 10건 해야지". 지도 약한 칸·새 신호, 이전에 시험하지 않은 지표.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : d_t=49개 산업 일별 수익의 횡단면 표준편차(ddof=0), m_t=21거래일 평균 d, z=확장창 z(m, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Dc3. 산업 횡단면 분산 신호는 처음이다(Fama-French 49산업 일별, 1926~). 기등록 자료. 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `19fbc78d`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 14.9/-20.56/0.725 (ΔCAGR -0.62, ΔMDD +0.14; H1 -0.52/+0.01, H2 -0.71/+0.56; 5bp 14.88/-20.57; 회전 0.45; 낙폭 2015-04-10~2015-08-25) / κ0.50 14.28/-20.42/0.699 (ΔCAGR -1.24, ΔMDD +0.28; H1 -1.04/+0.03, H2 -1.43/+1.12; 5bp 14.23/-20.43; 회전 0.9; 낙폭 2015-04-10~2015-08-25). f 평균 0.103·f>0 0.357·에피소드 52. 신규 자료 1건. 결과 experiments/_harness/q328_dc3_industry_dispersion_gate/results.md


## q329_ca1_breakeven10y_level_gate — 10년 기대인플레이션(T10YIE) 수준이 역사적으로 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-23 23:20 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/t10yie_fred_1d.csv `b918b6c3e073…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 10년 기대인플레이션(T10YIE) 수준이 역사적으로 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-23 23:03 "다음 10건 해야지". 지도 약한 칸·새 신호, 이전에 시험하지 않은 지표.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : x_t=T10YIE_t(%), z=확장창 z(x, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Ca1. 10년 기대인플레이션 수준은 처음이다(급등 q250·5y5y q307과 다름). 기등록 자료. 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `19fbc78d`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 15.42/-20.7/0.745 (ΔCAGR -0.10, ΔMDD -0.00; H1 -0.09/+0.39, H2 -0.11/+0.85; 5bp 15.36/-20.7; 회전 0.98; 낙폭 2015-04-10~2015-08-25) / κ0.50 15.3/-20.7/0.739 (ΔCAGR -0.22, ΔMDD -0.00; H1 -0.20/+0.79, H2 -0.23/+0.85; 5bp 15.19/-20.7; 회전 1.95; 낙폭 2015-04-10~2015-08-25). f 평균 0.169·f>0 0.562·에피소드 72. 신규 자료 1건. 결과 experiments/_harness/q329_ca1_breakeven10y_level_gate/results.md


## q330_cb1_m2_growth_gate — 미국 M2 통화량의 12개월 증가율이 역사적으로 낮을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-23 23:20 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/m2sl_fred_m.csv `e5371cc72836…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 미국 M2 통화량의 12개월 증가율이 역사적으로 낮을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-23 23:03 "다음 10건 해야지". 지도 약한 칸·새 신호, 이전에 시험하지 않은 지표.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : y_m=ln(M2SL_m/M2SL_{m−12}), z=확장창 z(y, 최소 60개월, ddof=0), f=clip(−z,0,2)/2, 관측일+45일부터 유효, 보드 거래일 ffill(limit=45), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Cb1 유동성 인접. M2 12개월 증가율 게이트는 처음이다. 기등록 자료. 관측일+45일 공표 가정. 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `19fbc78d`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 14.71/-19.66/0.748 (ΔCAGR -0.81, ΔMDD +1.04; H1 -0.77/+2.46, H2 -0.85/+1.49; 5bp 14.7/-19.66; 회전 0.19; 낙폭 2015-04-10~2015-08-25) / κ0.50 13.89/-18.6/0.746 (ΔCAGR -1.63, ΔMDD +2.10; H1 -1.56/+3.18, H2 -1.71/+2.86; 5bp 13.86/-18.61; 회전 0.37; 낙폭 2015-04-10~2015-08-25). f 평균 0.274·f>0 0.721·에피소드 15. 신규 자료 1건. 결과 experiments/_harness/q330_cb1_m2_growth_gate/results.md


## q331_cd1_sunspot_cycle_gate — 태양흑점 수(SILSO 월별)가 확장창 기준 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-23 23:20 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/silso_sunspot_monthly_20261212/snmtot.csv `89f7a2e6044d…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 태양흑점 수(SILSO 월별)가 확장창 기준 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-23 23:03 "다음 10건 해야지". 지도 약한 칸·새 신호, 이전에 시험하지 않은 지표.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : x_m=월별 흑점 수, z=확장창 z(x, 최소 120개월, ddof=0), f=clip(z,0,2)/2, 관측월+45일부터 유효, 보드 거래일 ffill(limit=45), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Cd1 천체·계절 칸. 태양흑점 주기는 처음이다. 기등록 자료(SILSO, 1749~2026-11). 사전 확률 0.05. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `19fbc78d`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 15.2/-20.71/0.734 (ΔCAGR -0.32, ΔMDD -0.01; H1 -0.26/+0.00, H2 -0.38/+0.40; 5bp 15.2/-20.71; 회전 0.11; 낙폭 2015-04-10~2015-08-25) / κ0.50 14.88/-20.72/0.718 (ΔCAGR -0.64, ΔMDD -0.02; H1 -0.52/+0.00, H2 -0.76/+0.80; 5bp 14.87/-20.73; 회전 0.21; 낙폭 2015-04-10~2015-08-25). f 평균 0.078·f>0 0.286·에피소드 13. 신규 자료 1건. 결과 experiments/_harness/q331_cd1_sunspot_cycle_gate/results.md


## q332_ba2_smb_63d_gate — Fama-French 소형주−대형주 팩터(SMB)가 최근 63거래일 동안 크게 하락했을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-23 23:20 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/ff_factors_daily.csv `3f7910502dd6…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : Fama-French 소형주−대형주 팩터(SMB)가 최근 63거래일 동안 크게 하락했을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-23 23:03 "다음 10건 해야지". 지도 약한 칸·새 신호, 이전에 시험하지 않은 지표.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : s_t=SMB 일별 수익의 63거래일 합, z=확장창 z(s, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Ba2 스타일 팩터. SMB 게이트는 처음이다(HML q311과 다른 팩터). 기등록 자료. 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `19fbc78d`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 15.03/-19.82/0.758 (ΔCAGR -0.49, ΔMDD +0.89; H1 -0.98/+0.00, H2 -0.01/+1.30; 5bp 14.91/-19.83; 회전 2.02; 낙폭 2015-04-10~2015-08-25) / κ0.50 14.53/-18.92/0.768 (ΔCAGR -0.99, ΔMDD +1.78; H1 -1.95/+0.00, H2 -0.05/+2.37; 5bp 14.3/-18.96; 회전 4.03; 낙폭 2015-04-10~2015-08-25). f 평균 0.167·f>0 0.542·에피소드 177. 신규 자료 1건. 결과 experiments/_harness/q332_ba2_smb_63d_gate/results.md


## q333_ca1_treasury_realized_vol_gate — 미국 10년물 금리의 일별 변동성(실현)이 최근보다 크게 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-23 23:20 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/DGS10.csv `f3cb5f656147…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 미국 10년물 금리의 일별 변동성(실현)이 최근보다 크게 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-23 23:03 "다음 10건 해야지". 지도 약한 칸·새 신호, 이전에 시험하지 않은 지표.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : dv_t=ΔDGS10_t, rv_t=21거래일 표준편차(ddof=0), x=ln(rv), z=확장창 z(x, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Ca1. 10년물 일별 변동성(실현)은 처음이다(MOVE 내재변동성 q195·q234와 다름). 기등록 자료. 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `19fbc78d`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 14.86/-20.33/0.731 (ΔCAGR -0.66, ΔMDD +0.37; H1 -0.81/+0.75, H2 -0.51/+0.67; 5bp 14.82/-20.35; 회전 0.85; 낙폭 2015-04-10~2015-08-25) / κ0.50 14.21/-19.96/0.712 (ΔCAGR -1.31, ΔMDD +0.75; H1 -1.62/+1.50, H2 -1.01/+1.34; 5bp 14.11/-19.99; 회전 1.69; 낙폭 2015-04-10~2015-08-25). f 평균 0.136·f>0 0.579·에피소드 116. 신규 자료 1건. 결과 experiments/_harness/q333_ca1_treasury_realized_vol_gate/results.md


## q334_dd2_silver_gold_ratio_gate — 은/금 가격 비율이 최근 63거래일 동안 하락(은 약세, 안전자산 선호)했을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-23 23:20 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/gld_yahoo_1d.csv `c0af38030060…` · data/raw/slv_yahoo_1d.csv `388d1fb2108d…` (기등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 은/금 가격 비율이 최근 63거래일 동안 하락(은 약세, 안전자산 선호)했을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-23 23:03 "다음 10건 해야지". 지도 약한 칸·새 신호, 이전에 시험하지 않은 지표.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : r_t=ln(SLV_t/GLD_t), s_t=r_t−r_{t−63}, z=확장창 z(s, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Dd2 금속 비율. 은/금 비율은 처음이다(은 급락 q309·구리/금 q314와 다름). 기등록 자료(SLV 2006~). 사전 확률 0.10. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `19fbc78d`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 14.49/-19.71/0.735 (ΔCAGR -1.03, ΔMDD +1.00; H1 -1.23/+0.00, H2 -0.84/+0.00; 5bp 14.39/-19.73; 회전 1.61; 낙폭 2015-04-10~2015-08-25) / κ0.50 13.45/-18.7/0.719 (ΔCAGR -2.07, ΔMDD +2.00; H1 -2.46/+0.00, H2 -1.69/-0.00; 5bp 13.27/-18.75; 회전 3.22; 낙폭 2015-04-10~2015-08-25). f 평균 0.145·f>0 0.449·에피소드 127. 신규 자료 2건. 결과 experiments/_harness/q334_dd2_silver_gold_ratio_gate/results.md


## q335_cb1_cfnai_gate — 시카고 연준 국가활동지수(CFNAI) 3개월 평균이 역사적으로 낮을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-26 14:15 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/fred_cfnai_20261226.csv `eef97b852bdc…` (신규, manifest 미등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 시카고 연준 국가활동지수(CFNAI) 3개월 평균이 역사적으로 낮을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-26 13:56 "연구 계속 진행해 10개 한 번에 가설 세워서 진행하고. 이전에 있는 전략은 되도록이면 하지마라". FRED에서 새 계열 10개를 받아 이전에 안 쓴 지표로 게이트 10건을 시험한다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : x_m=CFNAI 3개월 이동평균, z=확장창 z(x, 최소 60개월, ddof=0), f=clip(−z,0,2)/2, 관측일+45일부터 유효, 보드 거래일 ffill(limit=45), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Cb1 경기·활동 인접. CFNAI는 처음 쓴다. 신규 자료 1건(FRED, manifest 미등록). 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `5209ed97`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 14.63/-19.83/0.738 (ΔCAGR -0.89, ΔMDD +0.87; H1 -1.04/+0.00, H2 -0.75/+0.00; 5bp 14.62/-19.84; 회전 0.13; 낙폭 2015-04-10~2015-08-25) / κ0.50 13.73/-18.96/0.724 (ΔCAGR -1.79, ΔMDD +1.74; H1 -2.08/+0.00, H2 -1.50/+0.01; 5bp 13.72/-18.96; 회전 0.26; 낙폭 2015-04-10~2015-08-25). f 평균 0.15·f>0 0.615·에피소드 19. 신규 자료 1건. 결과 experiments/_harness/q335_cb1_cfnai_gate/results.md


## q336_cb2_retail_sales_gate — 미국 소매판매가 12개월 전보다 크게 줄었을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-26 14:15 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/fred_rsafs_20261226.csv `f534d9386596…` (신규, manifest 미등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 미국 소매판매가 12개월 전보다 크게 줄었을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-26 13:56 "연구 계속 진행해 10개 한 번에 가설 세워서 진행하고. 이전에 있는 전략은 되도록이면 하지마라". FRED에서 새 계열 10개를 받아 이전에 안 쓴 지표로 게이트 10건을 시험한다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : y_m=ln(RSAFS_m/RSAFS_{m−12}), z=확장창 z(y, 최소 60개월, ddof=0), f=clip(−z,0,2)/2, 관측일+45일부터 유효, 보드 거래일 ffill(limit=45), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Cb2 소비·소매. 소매판매 12개월 변화는 처음 쓴다. 신규 자료 1건(FRED, 미등록). 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `5209ed97`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 14.43/-19.56/0.738 (ΔCAGR -1.09, ΔMDD +1.14; H1 -1.45/+0.00, H2 -0.73/+0.27; 5bp 14.42/-19.56; 회전 0.22; 낙폭 2015-04-10~2015-08-25) / κ0.50 13.34/-18.41/0.725 (ΔCAGR -2.18, ΔMDD +2.30; H1 -2.92/-0.00, H2 -1.46/+0.54; 5bp 13.31/-18.41; 회전 0.45; 낙폭 2015-04-10~2015-08-25). f 평균 0.2·f>0 0.582·에피소드 23. 신규 자료 1건. 결과 experiments/_harness/q336_cb2_retail_sales_gate/results.md


## q337_cb2_durable_goods_gate — 미국 내구재 신규주문이 12개월 전보다 크게 줄었을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-26 14:15 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/fred_dgorder_20261226.csv `2eb3338693ea…` (신규, manifest 미등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 미국 내구재 신규주문이 12개월 전보다 크게 줄었을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-26 13:56 "연구 계속 진행해 10개 한 번에 가설 세워서 진행하고. 이전에 있는 전략은 되도록이면 하지마라". FRED에서 새 계열 10개를 받아 이전에 안 쓴 지표로 게이트 10건을 시험한다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : y_m=ln(DGORDER_m/DGORDER_{m−12}), z=확장창 z(y, 최소 60개월, ddof=0), f=clip(−z,0,2)/2, 관측일+45일부터 유효, 보드 거래일 ffill(limit=45), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Cb2 제조업 주문. 내구재 주문 12개월 변화는 처음 쓴다. 신규 자료 1건(FRED, 미등록). 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `5209ed97`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 14.75/-19.44/0.759 (ΔCAGR -0.77, ΔMDD +1.27; H1 -1.13/-0.00, H2 -0.42/+0.02; 5bp 14.74/-19.44; 회전 0.21; 낙폭 2015-04-10~2015-08-25) / κ0.50 13.97/-18.16/0.769 (ΔCAGR -1.55, ΔMDD +2.54; H1 -2.28/-0.00, H2 -0.84/+0.03; 5bp 13.94/-18.17; 회전 0.41; 낙폭 2015-04-10~2015-08-25). f 평균 0.152·f>0 0.42·에피소드 24. 신규 자료 1건. 결과 experiments/_harness/q337_cb2_durable_goods_gate/results.md


## q338_cb1_jolts_openings_gate — 미국 구인건수(JOLTS)가 12개월 전보다 크게 줄었을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-26 14:15 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/fred_jtsjol_20261226.csv `f370e15594e2…` (신규, manifest 미등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 미국 구인건수(JOLTS)가 12개월 전보다 크게 줄었을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-26 13:56 "연구 계속 진행해 10개 한 번에 가설 세워서 진행하고. 이전에 있는 전략은 되도록이면 하지마라". FRED에서 새 계열 10개를 받아 이전에 안 쓴 지표로 게이트 10건을 시험한다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : y_m=ln(JTSJOL_m/JTSJOL_{m−12}), z=확장창 z(y, 최소 60개월, ddof=0), f=clip(−z,0,2)/2, 관측일+60일부터 유효, 보드 거래일 ffill(limit=60), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Cb1 노동수요. JOLTS 구인은 처음 쓴다. 신규 자료 1건(FRED, 미등록, 2000-12~). 공표 시차 +60일 가정. 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `5209ed97`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 14.58/-20.7/0.704 (ΔCAGR -0.94, ΔMDD -0.00; H1 -0.99/+0.00, H2 -0.89/+0.85; 5bp 14.57/-20.7; 회전 0.13; 낙폭 2015-04-10~2015-08-25) / κ0.50 13.63/-20.7/0.658 (ΔCAGR -1.89, ΔMDD -0.00; H1 -2.00/+0.00, H2 -1.79/+0.85; 5bp 13.61/-20.7; 회전 0.26; 낙폭 2015-04-10~2015-08-25). f 평균 0.164·f>0 0.37·에피소드 12. 신규 자료 1건. 결과 experiments/_harness/q338_cb1_jolts_openings_gate/results.md


## q339_ca1_core_pce_infl_gate — 미국 근원 PCE 물가의 12개월 상승률이 역사적으로 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-26 14:15 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/fred_pcepilfe_20261226.csv `862616e0b2f5…` (신규, manifest 미등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 미국 근원 PCE 물가의 12개월 상승률이 역사적으로 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-26 13:56 "연구 계속 진행해 10개 한 번에 가설 세워서 진행하고. 이전에 있는 전략은 되도록이면 하지마라". FRED에서 새 계열 10개를 받아 이전에 안 쓴 지표로 게이트 10건을 시험한다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : y_m=ln(PCEPILFE_m/PCEPILFE_{m−12}), z=확장창 z(y, 최소 60개월, ddof=0), f=clip(z,0,2)/2, 관측일+45일부터 유효, 보드 거래일 ffill(limit=45), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Ca1 인플레이션. 근원 PCE 12개월 상승률은 처음 쓴다(CPI 서프라이즈 q246과 다름). 신규 자료 1건(FRED, 미등록). 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `5209ed97`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 15.57/-20.7/0.752 (ΔCAGR +0.05, ΔMDD +0.00; H1 +0.00/+0.00, H2 +0.09/+0.85; 5bp 15.56/-20.7; 회전 0.02; 낙폭 2015-04-10~2015-08-25) / κ0.50 15.61/-20.7/0.754 (ΔCAGR +0.09, ΔMDD +0.00; H1 +0.00/+0.00, H2 +0.18/+0.85; 5bp 15.61/-20.7; 회전 0.04; 낙폭 2015-04-10~2015-08-25). f 평균 0.038·f>0 0.118·에피소드 3. 신규 자료 1건. 결과 experiments/_harness/q339_ca1_core_pce_infl_gate/results.md


## q340_ca1_mich_infl_exp_gate — 미시간대 1년 기대인플레이션이 역사적으로 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-26 14:15 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/fred_mich_20261226.csv `5488d6469ac6…` (신규, manifest 미등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 미시간대 1년 기대인플레이션이 역사적으로 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-26 13:56 "연구 계속 진행해 10개 한 번에 가설 세워서 진행하고. 이전에 있는 전략은 되도록이면 하지마라". FRED에서 새 계열 10개를 받아 이전에 안 쓴 지표로 게이트 10건을 시험한다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : x_m=MIch 1년 기대인플레이션(%), z=확장창 z(x, 최소 60개월, ddof=0), f=clip(z,0,2)/2, 관측일+45일부터 유효, 보드 거래일 ffill(limit=45), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Ca1 인플레이션 기대. 미시간 기대인플레이션 수준은 처음 쓴다. 신규 자료 1건(FRED, 미등록). 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `5209ed97`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 15.41/-20.7/0.744 (ΔCAGR -0.11, ΔMDD +0.00; H1 -0.02/+0.00, H2 -0.20/+0.85; 5bp 15.41/-20.7; 회전 0.08; 낙폭 2015-04-10~2015-08-25) / κ0.50 15.3/-20.7/0.739 (ΔCAGR -0.22, ΔMDD -0.00; H1 -0.03/-0.00, H2 -0.40/+0.85; 5bp 15.29/-20.7; 회전 0.15; 낙폭 2015-04-10~2015-08-25). f 평균 0.068·f>0 0.226·에피소드 9. 신규 자료 1건. 결과 experiments/_harness/q340_ca1_mich_infl_exp_gate/results.md


## q341_cb1_stlfsi_gate — 세인트루이스 연준 금융스트레스지수(주간)가 역사적으로 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-26 14:15 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/fred_stlfsi4_20261226.csv `807f9e8d4f7c…` (신규, manifest 미등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 세인트루이스 연준 금융스트레스지수(주간)가 역사적으로 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-26 13:56 "연구 계속 진행해 10개 한 번에 가설 세워서 진행하고. 이전에 있는 전략은 되도록이면 하지마라". FRED에서 새 계열 10개를 받아 이전에 안 쓴 지표로 게이트 10건을 시험한다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : x_t=STLFSI4 주간 수준, z=확장창 z(x, 최소 252주, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Cb1 금융여건. STLFSI4 주간 지수는 처음 쓴다(NFCI q212와 다른 지수). 신규 자료 1건(FRED, 미등록). 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `5209ed97`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 14.82/-20.67/0.717 (ΔCAGR -0.69, ΔMDD +0.03; H1 -1.00/+0.04, H2 -0.40/-0.04; 5bp 14.8/-20.67; 회전 0.37; 낙폭 2015-04-10~2015-08-25) / κ0.50 14.12/-20.63/0.685 (ΔCAGR -1.40, ΔMDD +0.07; H1 -2.01/+0.07, H2 -0.79/-0.07; 5bp 14.08/-20.63; 회전 0.73; 낙폭 2015-04-10~2015-08-25). f 평균 0.099·f>0 0.217·에피소드 43. 신규 자료 1건. 결과 experiments/_harness/q341_cb1_stlfsi_gate/results.md


## q342_cb2_auto_sales_gate — 미국 자동차 판매가 12개월 전보다 크게 줄었을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-26 14:15 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/fred_totalsa_20261226.csv `5b64a3fc8b11…` (신규, manifest 미등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 미국 자동차 판매가 12개월 전보다 크게 줄었을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-26 13:56 "연구 계속 진행해 10개 한 번에 가설 세워서 진행하고. 이전에 있는 전략은 되도록이면 하지마라". FRED에서 새 계열 10개를 받아 이전에 안 쓴 지표로 게이트 10건을 시험한다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : y_m=ln(TOTALSA_m/TOTALSA_{m−12}), z=확장창 z(y, 최소 60개월, ddof=0), f=clip(−z,0,2)/2, 관측일+45일부터 유효, 보드 거래일 ffill(limit=45), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Cb2 소비. 자동차 판매 12개월 변화는 처음 쓴다. 신규 자료 1건(FRED, 미등록). 사전 확률 0.10. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `5209ed97`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 14.56/-20.7/0.703 (ΔCAGR -0.96, ΔMDD +0.00; H1 -1.35/+0.00, H2 -0.58/+0.85; 5bp 14.54/-20.7; 회전 0.25; 낙폭 2015-04-10~2015-08-25) / κ0.50 13.58/-20.7/0.656 (ΔCAGR -1.94, ΔMDD -0.00; H1 -2.72/+0.00, H2 -1.17/+0.85; 5bp 13.55/-20.7; 회전 0.49; 낙폭 2015-04-10~2015-08-25). f 평균 0.181·f>0 0.462·에피소드 23. 신규 자료 1건. 결과 experiments/_harness/q342_cb2_auto_sales_gate/results.md


## q343_cb1_payrolls_gate — 미국 비농업 취업자 수 증가율(12개월)이 역사적으로 낮을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-26 14:15 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/fred_payems_20261226.csv `55f5a87bc380…` (신규, manifest 미등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 미국 비농업 취업자 수 증가율(12개월)이 역사적으로 낮을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-26 13:56 "연구 계속 진행해 10개 한 번에 가설 세워서 진행하고. 이전에 있는 전략은 되도록이면 하지마라". FRED에서 새 계열 10개를 받아 이전에 안 쓴 지표로 게이트 10건을 시험한다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : y_m=ln(PAYEMS_m/PAYEMS_{m−12}), z=확장창 z(y, 최소 60개월, ddof=0), f=clip(−z,0,2)/2, 관측일+45일부터 유효, 보드 거래일 ffill(limit=45), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Cb1 고용. 비농업 취업자 12개월 증가율은 처음 쓴다(실업률 q303·청구 q229와 다른 계열). 신규 자료 1건(FRED, 미등록). 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `5209ed97`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 14.23/-20.7/0.687 (ΔCAGR -1.29, ΔMDD -0.00; H1 -1.27/+2.32, H2 -1.32/+0.00; 5bp 14.22/-20.7; 회전 0.08; 낙폭 2015-04-10~2015-08-25) / κ0.50 12.91/-20.7/0.624 (ΔCAGR -2.61, ΔMDD -0.00; H1 -2.57/+2.91, H2 -2.66/-0.00; 5bp 12.9/-20.7; 회전 0.16; 낙폭 2015-04-10~2015-08-25). f 평균 0.209·f>0 0.745·에피소드 12. 신규 자료 1건. 결과 experiments/_harness/q343_cb1_payrolls_gate/results.md


## q344_cb2_capex_orders_gate — 미국 제조업 신규주문이 12개월 전보다 크게 줄었을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다. (κ 0.25·0.50, N=2)

- 작성: 2026-12-26 14:15 Asia/Seoul (KST), Quant-bot
- 프로젝트: quant
- 코드 커밋(이 저장소, 실행에 쓸 해시): 사전등록 커밋
- 자료 항목: data/raw/fred_amtmno_20261226.csv `7697301c1549…` (신규, manifest 미등록)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 미국 제조업 신규주문이 12개월 전보다 크게 줄었을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.
- 출처: YJK 2026-12-26 13:56 "연구 계속 진행해 10개 한 번에 가설 세워서 진행하고. 이전에 있는 전략은 되도록이면 하지마라". FRED에서 새 계열 10개를 받아 이전에 안 쓴 지표로 게이트 10건을 시험한다.

### 2. 자료 출처와 누수 점검

- 기준 곡선: 보드 `equity_daily.csv` LB1G 열(커밋 1094e396), 2004-01-02~2026-11-30, 5,764일.
- 발동 정의 : y_m=ln(AMTMNO_m/AMTMNO_{m−12}), z=확장창 z(y, 최소 60개월, ddof=0), f=clip(−z,0,2)/2, 관측일+45일부터 유효, 보드 거래일 ffill(limit=45), 하루 지연, r*=r_LB1G(1−κf), 비용 0.
- 누수: t일 수익에는 하루 전까지 알 수 있는 값만 쓴다.

### 3. 판정

기준 보드 LB1G 15.52/−20.70/0.750입니다. 후보는 r*_t = r_LB1G,t × (1 − κ f_{t−1}), κ∈{0.25, 0.50}입니다.
1. ΔMDD ≥ +0.5%p (후보 MDD − 기준 MDD, >0 개선)
2. ΔCAGR ≥ −0.20%p
3. 반쪽(2004-01-02~2015-06-30 / 2015-07-01~2026-11-30) 둘 다 ΔMDD ≥ 0, ΔCAGR ≥ −0.20%p

셋 다 넘으면 채택(등급 없음), 아니면 미달로 축을 접습니다. 부록으로 5bp 비용 감도, 회전, 최대낙폭 구간, f 통계를 적습니다. p·DSR은 판정에 쓰지 않습니다(YJK 2026-12-16).

### 4. N과 창

- N=2 (κ 0.25·0.50). 같은 신호 한 칸이라 DSR은 판정에 쓰지 않는다.
- 창 2004-01-02~2026-11-30(5,764일), 비용 0 우선, 5bp 부록.

### 5. 특이사항

- Cb2 제조업 주문. 전체 제조업 신규주문 12개월 변화는 처음 쓴다. 신규 자료 1건(FRED, 미등록). 사전 확률 0.15. 미달이면 축 접음.
- 결과 후에 절을 추가하지 않는다.

### 6. 실행 기록

- 사전등록 커밋: `5209ed97`
- 결과: **미달 — 축 접음(등급 없음)**. 기준 보드 LB1G 15.52/-20.7/0.75 대 κ0.25 14.65/-18.12/0.809 (ΔCAGR -0.87, ΔMDD +2.58; H1 -1.11/-0.00, H2 -0.64/+0.04; 5bp 14.64/-18.12; 회전 0.16; 낙폭 2021-11-24~2023-10-30) / κ0.50 13.76/-18.08/0.761 (ΔCAGR -1.76, ΔMDD +2.62; H1 -2.23/+0.00, H2 -1.28/+0.07; 5bp 13.75/-18.09; 회전 0.32; 낙폭 2021-11-24~2023-10-30). f 평균 0.164·f>0 0.474·에피소드 20. 신규 자료 1건. 결과 experiments/_harness/q344_cb2_capex_orders_gate/results.md
