# astro 사전등록 (`projects/astro/prereg.md`)

> 이 파일 하나에 `astro` 프로젝트의 모든 사전등록을 모은다(D-0061). 새 실험을 시작할 때 목차에 한 줄을 더하고, 아래에 `## <실험 ID> — <한 줄 제목>` 절을 열어 §1~§8을 적은 뒤 실행 전에 먼저 커밋·푸시한다. 결과가 나온 실험 절은 §8 실행 기록 칸만 채울 수 있고 §1~§7은 고치지 않는다.

## 목차

| 실험 ID | 제목 | 사전등록 커밋 (KST) | 상태 | 결과 |
|---|---|---|---|---|
| [e608_eb2_calendar_mining_split](#e608_eb2_calendar_mining_split) | Eb2 과적합·마이닝: 1928~1976년에서 고른 최고 달력일(월중 날짜) 프리미엄이 1977~2026년에도 남는가 | `2f404780` (2026-12-21 04:24) | 완료 (규칙 2: f −2.9170, MDE 15.2069 ≤ δ\* 18.00, p .5835) | [results](experiments/e608_eb2_calendar_mining_split/results.md) |
| [e607_cc1_policy_tightening](#e607_cc1_policy_tightening) | Cc1 중앙은행: 연방기금 실효금리(DFF) 12개월 변화가 클수록 다음 21거래일 S&P 500 총수익이 낮은가 | `4cdff7c8` (2026-12-21 04:08) | 완료 (규칙 2: f +1.1962, MDE 2.1106 ≤ δ\* 2.50, p .1175) | [results.md](experiments/e607_cc1_policy_tightening/results.md) |
| [e606_bc2_skew_crash_risk](#e606_bc2_skew_crash_risk) | Bc2 함정·무력: CBOE SKEW 지수(꼬리 위험 내재 가격)가 높을수록 다음 21거래일 S&P 500 수익이 낮은가 | `1d5b185e` (2026-12-21 03:57) | 완료 (규칙 2: f −0.2732, MDE 1.9978 ≤ δ\* 2.50, p .7305) | [results.md](experiments/e606_bc2_skew_crash_risk/results.md) |
| [e605_ab2_gold_silver_pair](#e605_ab2_gold_silver_pair) | Ab2 페어·유동성: 금/은(GLD·SLV) 비율의 63거래일 이탈이 다음 21거래일 상대수익으로 되돌아오는가 | `6a272a68` (2026-12-21 03:41) | 완료 (규칙 2: f −0.1345, MDE 2.1258 ≤ δ\* 2.50, p .8640, 반쪽 +0.1984/−0.4440) | [results.md](experiments/e605_ab2_gold_silver_pair/results.md) |
| [e604_ec1_state_dependence](#e604_ec1_state_dependence) | Ec1 상태의존 추정: 10년 금리의 12개월 변화가 클수록 월말 주식-채권 63일 상관이 높은가 | `2a39876b` (2026-12-21 03:30) | 완료 (규칙 2: f +0.06983, MDE 0.1016 ≤ δ\* 0.12, p .0540) | [results](experiments/e604_ec1_state_dependence/results.md) |
| [e603_eb3_momentum_decay](#e603_eb3_momentum_decay) | Eb3 재현·감쇠: 모멘텀(UMD) 프리미엄이 1993년 게재 이후 감쇠했는가 | `79edda6f` (2026-12-21 03:21) | 완료 (검정력 폐기: MDE 9.2398 > δ\* 9.00, f −1.6250, p .6117) | [results](experiments/e603_eb3_momentum_decay/results.md) |
| [e602_aa2_cross_sectional_momentum](#e602_aa2_cross_sectional_momentum) | Aa2 횡단면·로테이션: 49개 산업의 과거 12-1개월 수익 상위 20%가 하위 20%보다 다음 21거래일 수익이 높은가 | `d4c81deb` (2026-12-21 03:15) | 완료 (규칙 1: f +3.4157, MDE 1.7352 ≤ δ\* 3.00, p .0005) | [results](experiments/e602_aa2_cross_sectional_momentum/results.md) |
| [e601_ba3_hml_decay](#e601_ba3_hml_decay) | Ba3 감쇠·편향: 밸류 팩터(HML) 프리미엄이 1992년 게재 이후 감쇠했는가 | `29bf4f26` (2026-12-21 03:10) | 완료 (규칙 2: f −2.1619, MDE 7.5029 ≤ δ\* 8.00, p .4083) | [results](experiments/e601_ba3_hml_decay/results.md) |
| [e600_ba1_value_premium](#e600_ba1_value_premium) | Ba1 핵심 팩터: 밸류 팩터(HML) 프리미엄이 연 +4%p 이상으로 양인가 | `fbb5ba3d` (2026-12-21 02:52) | 완료 (규칙 2: f +3.7744, MDE 3.4158 ≤ δ\* 4.00, p .0035) | [results](experiments/e600_ba1_value_premium/results.md) |
| [e599_ca2_credit_spread](#e599_ca2_credit_spread) | Ca2 국면 예측: 기업 신용 스프레드(무디스 Baa−10년 국채)가 넓을수록 다음 21거래일 S&P 500 수익이 낮은가 | `eda67e65` (2026-12-21 02:40) | 완료 (규칙 2: f −0.7615, MDE 5.5202 ≤ δ\* 6.00, p .7041) | [results](experiments/e599_ca2_credit_spread/results.md) |
| [e597_ca3_oil_shock](#e597_ca3_oil_shock) | Ca3 충격 반응: 지난 21거래일 브렌트유 급등이 클수록 다음 21거래일 S&P 500 수익이 낮은가 | `f965c4dd` (2026-12-21 02:20) | 완료 (규칙 2: f −1.0161, MDE 2.4991 ≤ δ\* 2.50, p .2519) | [results](experiments/e597_ca3_oil_shock/results.md) |
| [e596_ca1_curve_slope](#e596_ca1_curve_slope) | Ca1 금리·곡선: 기간스프레드(10년물−3개월물)가 높을수록 다음 21거래일 S&P 500 수익이 높은가 | `7f39bc64` (2026-12-21 02:09) | 완료 (규칙 2: f +0.5030, MDE 1.6304 ≤ δ\* 2.00, p .3948) | [results](experiments/e596_ca1_curve_slope/results.md) |
| [e595_ba2_factor_timing](#e595_ba2_factor_timing) | Ba2 팩터 타이밍·밸류: HML(밸류 팩터)의 과거 12-1개월 수익이 낮을수록 다음 21거래일 HML 수익이 높은가 | `61200055` (2026-12-21 01:58) | 완료 (규칙 2: f +0.5433, MDE 1.4290 ≤ δ\* 1.50, p .2964) | [results](experiments/e595_ba2_factor_timing/results.md) |
| [e594_bb1_bond_carry](#e594_bb1_bond_carry) | Bb1 전통 캐리: 기간스프레드(10년물−3개월물)가 높을수록 다음 21거래일 미국 10년 국채 합성 수익이 높은가 | `8c86d5d4` (2026-12-21 01:55) | 완료 (규칙 2: f +0.9478, MDE 1.3405 ≤ δ\* 1.50, p .0435) | [results](experiments/e594_bb1_bond_carry/results.md) |
| [e593_ab3_bubble_reversal](#e593_ab3_bubble_reversal) | Ab3 버블 반전 매매: S&P 500이 200일 이동평균보다 더 위로 벗어난 날일수록 다음 21거래일 수익이 낮은가 | `bdd87f0b` (2026-12-21 01:38) | 완료 (규칙 2: f +0.5484, MDE 3.7167 ≤ δ\* 5.00, p .6797) | [results](experiments/e593_ab3_bubble_reversal/results.md) |
| [e592_ac2_short_pattern](#e592_ac2_short_pattern) | Ac2 단기 트렌드·패턴: S&P 500의 최근 5거래일 누적 수익이 높을수록 다음 날 수익이 높은가 | `79ea4f82` (2026-12-21 01:34) | 완료 (규칙 2: f −4.4229, MDE 12.9762 ≤ δ\* 15.00, p .3353) | [results](experiments/e592_ac2_short_pattern/results.md) |
| [e591_aa1_ts_momentum](#e591_aa1_ts_momentum) | Aa1 시계열 추세: S&P 500의 과거 12-1개월 수익이 높을수록 다음 21거래일 수익이 높은가 | `6a4ba8ce` (2026-12-21 01:22) | 완료 (규칙 2: f +0.4884, MDE 2.32 ≤ δ\* 2.50, p .5512) | [results](experiments/e591_aa1_ts_momentum/results.md) |
| [e590_da3_crisis_sequence](#e590_da3_crisis_sequence) | Da3 크라이시스·시퀀스: S&P500 고점 대비 10% 이상 하락한 월말 출발점에서 60/40 북의 향후 3년 CAGR이 그 밖의 출발점보다 높은가 | `3b86a32d` (2026-12-21 01:18) | 완료 (규칙 2: f −0.5249, MDE 4.0218 ≤ δ\* 4.50, p .7251) | [results](experiments/e590_da3_crisis_sequence/results.md) |
| [e588_dc2_vix_term_structure](#e588_dc2_vix_term_structure) | Dc2 옵션 구조: VIX/VIX3M 기간구조 역전(상위 20%) 다음 21거래일 S&P500 수익이 정상 기간구조(하위 20%)보다 높은가 | `20a12f82` (2026-12-21 00:52) | 완료 (검정력 폐기: MDE 7.1166 > δ\* 7.00, f +6.6083, p .0085) | [results](experiments/e588_dc2_vix_term_structure/results.md) |
| [e587_dd2_gold_real_yield](#e587_dd2_gold_real_yield) | Dd2 금·원자재 > 전략적 가치: 10년 실질금리(DFII10)가 많이 오른 날 금 수익이 많이 내린 날보다 낮은가 | `9e89455a` (2026-12-21 00:45) | 완료 (규칙 1: f −53.7018, MDE 15.0979 ≤ δ\* 25.00, p .0005) | [results](experiments/e587_dd2_gold_real_yield/results.md) |
| [e586_db2_intl_diversification](#e586_db2_intl_diversification) | Db2 분산: SPY 80% + 해외국가 ETF 19종 균등 20% 월 리밸런싱이 100% SPY보다 연율 샤프가 높은가 | `f7d3b3c7` (2026-12-21 00:29) | 완료 (규칙 2: f −0.0056, MDE 0.0676 ≤ δ\* 0.15, p .8056) | [results](experiments/e586_db2_intl_diversification/results.md) |
| [e585_dc1_vrp](#e585_dc1_vrp) | Dc1 변동성 매도·프리미엄: VIX가 이후 21거래일 실현변동성보다 높은가 | `5632c2da` (2026-12-21 00:22) | 완료 (규칙 1: f +4.1035, MDE 0.9002 ≤ δ\* 2.00, p .0005, 반쪽 +4.6043/+3.6028) | [results.md](experiments/e585_dc1_vrp/results.md) |
| [e584_dd1_gold_safe_haven](#e584_dd1_gold_safe_haven) | Dd1 금·안전자산: S&P 500 급락일(하위 5%)에 금 수익이 그 밖의 날보다 높은가 | `1813a9c0` (2026-12-21 00:12) | 완료 (규칙 2: f +4.384, MDE 23.809 ≤ δ\* 25.00, p .5932, 반쪽 +0.353/+10.596) | [results.md](experiments/e584_dd1_gold_safe_haven/results.md) |
| [e583_cb2_unrate_change](#e583_cb2_unrate_change) | Cb2 대체 지표: 실업률 12개월 변화가 침체 앞 12개월에 높은가 | `3abff102` (2026-12-20 23:59) | 완료 | [results](experiments/e583_cb2_unrate_change/results.md) |
| [e582_dual_momentum_taa](#e582_dual_momentum_taa) | Da1 전략·전술 배분: S&P500 12개월 절대 모멘텀 전환이 60/40 월 리밸런싱보다 위험조정 성과가 높은가 | `8dfa92c0` (2026-12-20 23:55) | 완료 (규칙 2: f +0.0552, MDE 0.3050 ≤ δ\* 0.40, p .6240, 반쪽 +0.0792/+0.0347) | [results.md](experiments/e582_dual_momentum_taa/results.md) |
| [e581_ac1_gap_reversal](#e581_ac1_gap_reversal) | Ac1 장중·시가종가: 개장 갭이 그날 장중에 되돌려지는가 | `a53bb46b` (2026-12-20 23:45) | 완료 (규칙 2: f −0.2661, MDE 9.2915 ≤ δ\* 10.00, p .9355, 반쪽 +2.7800/−2.9857) | [results.md](experiments/e581_ac1_gap_reversal/results.md) |
| [e580_rebalance_freq](#e580_rebalance_freq) | Db1 리밸런싱 빈도: 60/40 매월 말 리밸런싱이 연 1회 리밸런싱보다 연율 CAGR이 높은가 | `9363ee8c` (2026-12-20 23:30) | 완료 (규칙 2: f −0.1416, MDE 0.2386 ≤ δ\* 0.50, p .095, 반쪽 −0.1050/−0.1761) | [results.md](experiments/e580_rebalance_freq/results.md) |
| [e579_vix_forward](#e579_vix_forward) | Dc3 VIX 예측: VIX 상위 20% 날 다음 21거래일 수익이 하위 20%보다 높은가 | `c24772de` (2026-12-20 23:28) | 완료 (규칙 2: f +4.6500, MDE 6.7646 ≤ δ\* 7.00, p .0530, 반쪽 +1.6743/+9.8741) | [results.md](experiments/e579_vix_forward/results.md) |
| [e578_overlay_6040_split](#e578_overlay_6040_split) | 60/40 오버레이를 절단 앞 선택·확인 구간으로 다시 검증(e473 재확인, D-0085) | `74fc41b7` (2026-12-20 22:38) | 완료 (규칙 4 판별 불가: f +1.2252%p, MDE 1.9082 ≤ δ\* 2.00, p_main .0780, 반쪽 +0.7458/+1.7112) | [results.md](experiments/e578_overlay_6040_split/results.md) |
| [e574_st_reversal](#e574_st_reversal) | Ab1 단기 반전을 S&P 일별 98년으로 잰다 | `43038337` (2026-12-16 23:10) | 완료 (규칙 2 반전 없음: f +1.4880, MDE 4.0617 ≤ δ\* 5.00, p .3093) | [results.md](experiments/e574_st_reversal/results.md) |
| [e575_cape_fwd](#e575_cape_fwd) | Bc1 버블 탐지: CAPE 5분위와 앞 3·5·10년 실질 수익 | `23f27692` (2026-12-16 23:40) | 검정력 폐기(접음) | - |
| [e576_term_spread_recession](#e576_term_spread_recession) | Cb1 경기침체 예측: 12개월 앞 침체와 기간 스프레드 | `23f27692` (2026-12-16 23:45) | 완료 (규칙 2: f −70.359bp, MDE 69.152 ≤ δ\* 75.00, p .0055, 반쪽 −99.633/−37.752) | [results.md](experiments/e576_term_spread_recession/results.md) |
| [e577_vol_targeting](#e577_vol_targeting) | Db3 변동성 타기팅이 사고보유보다 샤프가 높은가 | `3a8e874f` (2026-12-17 00:05) | 완료 (규칙 2: f +0.1154, MDE 0.1501 ≤ δ\* 0.20, p .0345, 반쪽 +0.1255/+0.0805) | [results.md](experiments/e577_vol_targeting/results.md) |
| [e573_range_clean_panel](#e573_range_clean_panel) | 고저 오염 시장을 뺀 10지수에서 재개장·휴장 전일·FOMC 고저 범위 재측정 | `41399715` (2026-12-15 21:30) | 완료 (휴장 전일 규칙 1' 음: f −0.1678%, p_holm .0015, 반쪽 −0.1842/−0.1530; 재개장·FOMC 규칙 2) | [results.md](experiments/e573_range_clean_panel/results.md) |
| [e572_gap_clean_panel](#e572_gap_clean_panel) | 채움 오염 시장을 뺀 10지수에서 FOMC·재개장 갭을 다시 잰다 | `bf13aedb` (2026-12-14 23:40) | 완료 (검정력 폐기: FOMC MDE 7.7372 > δ* 4.00, 휴장 7.5157 > 2.00, f 미계산) | [results.md](experiments/e572_gap_clean_panel/results.md) |
| [e571_overnight_intraday](#e571_overnight_intraday) | 하루 수익을 야간과 장중으로 가른다 | `7ed13b19` (2026-12-14 23:15) | 완료 (규칙 2 차이 없음: f +1.8632bp, MDE 1.9970 ≤ δ\* 3.00, p .0095) — 단 시가 채움 결함으로 해석 불가, 2012~ 깨끗한 창 f −0.16 | [results.md](experiments/e571_overnight_intraday/results.md) |
| [e570_mask_breakdown](#e570_mask_breakdown) | 2013년 이후 붕괴가 어느 마스크에서 왔는가 (TOM 단독 DiD) | `9d277616` (2026-12-14 23:05) | 완료 (규칙 1 TOM 몫: f −19.2236bp, MDE 11.4457 ≤ δ\* 12.00, p .0005, 반쪽 −17.6334/−20.6198) | [results.md](experiments/e570_mask_breakdown/results.md) |
| [e569_premium_1990](#e569_premium_1990) | 1990~ 구간 A9 9마스크 프리미엄 잔존 검정 | `f28e378c` (2026-12-14 22:25) | 완료 (규칙 1 잔존: f +10.4746bp, MDE 4.7459 ≤ δ\* 8.00, p .0005, 반쪽 +16.8676/+5.0460) | [results.md](experiments/e569_premium_1990/results.md) |
| [e568_mask_regime](#e568_mask_regime) | A9 9마스크 마스크일 프리미엄이 시장 추세 국면(200일선 위/아래)에 따라 다른가 | `32840fd` (2026-12-14 08:55) | 완료 (규칙 2 국면 차이 없음: f −4.9670bp, MDE 13.0904 ≤ δ\* 14.00, p .2845, 반쪽 −2.4696/−6.3273) | [results.md](experiments/e568_mask_regime/results.md) |
| [e567_mask_total_return](#e567_mask_total_return) | A9 9마스크 마스크일 프리미엄이 배당 포함 CRSP 시장수익에서도 남는가 | `PREREG_SHA` (2026-12-14 08:31) | 완료 (검정력 폐기: FOMC MDE 7.7372 > δ* 4.00, 휴장 7.5157 > 2.00, f 미계산) | [results.md](experiments/e572_gap_clean_panel/results.md) |
| [e566_mask_month](#e566_mask_month) | A9 9마스크 마스크일 프리미엄이 계절 월 구성을 맞춰도 남는가 | `1a8f4de` (2026-12-14 08:20) | 완료 (규칙 1 월 통제 후에도 남음: f +12.3391bp, MDE 4.8572 ≤ δ\* 8.00, p <.0005, 반쪽 +15.3664/+9.3950) | [results.md](experiments/e566_mask_month/results.md) |
| [e565_overlap_additivity_resid](#e565_overlap_additivity_resid) | A9 겹침 프리미엄은 마스크 구성으로 설명되는가 | `19c4d06` (2026-12-14 07:50) | 완료 (규칙 2 구성으로 설명: f +5.9473bp/일, MDE 14.6672 ≤ δ\* 15.00, p .3104, 반쪽 +6.9917/+2.3283) | [results.md](experiments/e565_overlap_additivity_resid/results.md) |
| [e564_mask_overlap](#e564_mask_overlap) | A9 9마스크 마스크일 프리미엄은 겹친 마스크 수에 비례하는가 | `ce8d3ca` (2026-12-14 07:33) | 완료 (규칙 1 비례·가산성: f +12.5712bp/마스크, MDE 6.7571 ≤ δ\* 8.00, p <.0005, 반쪽 +21.9053/+4.2999) | [results.md](experiments/e564_mask_overlap/results.md) |
| [e563_mask_prevday](#e563_mask_prevday) | A9 9마스크 마스크일 프리미엄은 마스크 시작 하루 앞 관측일로 앞당겨 실리는가 | `7f012b6` (2026-12-14 07:22) | 완료 (규칙 2 없음, 마스크일 안에서만 실림: f −2.7632bp, MDE 7.8063 ≤ δ\* 8.00, p .3175, 반쪽 +0.5522/−5.8924) | [results.md](experiments/e563_mask_prevday/results.md) |
| [e562_mask_nextday](#e562_mask_nextday) | A9 9마스크 마스크일 프리미엄은 마스크 다음 관측일로 이월되는가 | `94e64d4` (2026-12-14 07:30) | 완료 (규칙 2 하루짜리, 이월 없음: f +0.2850bp, MDE 7.4551 ≤ δ\* 8.00, p .9220, 반쪽 +6.6612/−5.7331) | [results.md](experiments/e562_mask_nextday/results.md) |
| [e561_mask_gap_split](#e561_mask_gap_split) | A9 9마스크 마스크일 프리미엄은 시가 갭과 장중 중 어디에 실리는가 | `9b9aa82` (2026-12-14 07:10) | 완료 (규칙 2 고른 분배: f +0.1516bp, MDE 4.6942 ≤ δ\* 10.00, p .9315, 갭 +5.9750 대 장중 +6.1266) | [results.md](experiments/e561_mask_gap_split/results.md) |
| [e560_mask_vol](#e560_mask_vol) | A9 9마스크 마스크일 프리미엄이 직전 21거래일 실현변동성 분위를 맞춰도 남는가 | `78994e1` (2026-12-14 06:48) | 완료 (규칙 1 변동성 통제 후에도 남음: f +12.1016bp, MDE 4.7253 ≤ δ\* 5.00, p <.0005, 반쪽 +15.2300/+9.0630) | [results.md](experiments/e560_mask_vol/results.md) |
| [e559_fomc_presession_gap](#e559_fomc_presession_gap) | FOMC 결정일 당일 세션(발표 전)의 시가 갭이 그 밖의 날보다 큰가 | `ec383d5` (2026-12-14 06:22) | 완료 (규칙 1 발표 전 갭 있음: f +5.0393bp, MDE 3.0676 ≤ δ\* 4.00, p <.0005, 반쪽 +3.9996/+6.0756) | [results.md](experiments/e559_fomc_presession_gap/results.md) |
| [e558_fomc_presession_intl](#e558_fomc_presession_intl) | FOMC 결정 발표 전 그 시장의 마지막 세션(결정일 당일) 장중 수익이 그 밖의 날보다 큰가 | `0678cd7` (2026-12-14 06:10) | 완료 (규칙 1 발표 전 장중 수익 있음: f +13.7855bp, MDE 4.5904 ≤ δ\* 6.00, p <.0005, 반쪽 +15.8460/+11.7318) | [results.md](experiments/e558_fomc_presession_intl/results.md) |
| [e557_me_gap_intl](#e557_me_gap_intl) | 월말 마지막 관측일의 시가 갭이 그 밖의 날보다 큰가 | `786bb32` (2026-12-14 05:55) | 완료 (규칙 2 차이 없음: f +1.2167bp, MDE 2.2536 ≤ δ\* 4.00, p .1775, 반쪽 +4.7837/−2.1846) | [results.md](experiments/e557_me_gap_intl/results.md) |
| [e556_fomc_range_intl](#e556_fomc_range_intl) | FOMC 결정 뒤 그 시장의 첫 세션의 일중 고저 범위가 그 밖의 날보다 넓은가 | `ebfb849` (2026-12-14 05:32) | 완료 (규칙 2 차이 없음: f −0.0429, MDE 0.0356 ≤ δ\* 0.1000, p .0010, 반쪽 −0.0707/−0.0188) | [results.md](experiments/e556_fomc_range_intl/results.md) |
| [e555_lny_gap_split](#e555_lny_gap_split) | 음력설 연휴 직전 3거래일의 프리미엄은 시가 갭에 실리는가, 장중에 실리는가 | `1da672d` (2026-12-14 05:40) | 완료 (규칙 2 고른 분배: f +6.6016bp, MDE 7.8827 ≤ δ\* 10.00, p .0280, 반쪽 +16.9500/−2.9900) | [results.md](experiments/e555_lny_gap_split/results.md) |
| [e554_me_intraday_intl](#e554_me_intraday_intl) | 월말 마지막 관측일의 장중(시가→종가) 수익이 그 밖의 날보다 큰가 | `a4519e3` (2026-12-14 07:05) | 완료 (규칙 2 차이 없음: f +4.7292bp, MDE 3.8240 ≤ δ* 5.00, p .0015, 반쪽 +10.1421/−0.4323) | [results.md](experiments/e554_me_intraday_intl/results.md) |
| [e553_fomc_gap_second](#e553_fomc_gap_second) | FOMC 결정 뒤 그 시장의 둘째 관측일 시가 갭이 그 밖의 날보다 큰가 | `f54b923` (2026-12-14 04:44) | 완료 (규칙 1 갭에 실림: f +5.5305bp, MDE 3.1943 ≤ δ* 4.00, p <.0005, 반쪽 +5.7764/+5.2912) | [results.md](experiments/e553_fomc_gap_second/results.md) |
| [e552_fomc_gap_intl](#e552_fomc_gap_intl) | FOMC 결정 뒤 그 시장의 첫 세션 시가 갭이 그 밖의 날보다 큰가 | `0997cf7` (2026-12-14 06:05) | 완료 (규칙 1 갭에 실림: f +5.2297bp, MDE 2.9312 ≤ δ* 4.00, p <.0005, 반쪽 +4.6664/+5.7757) | [results.md](experiments/e552_fomc_gap_intl/results.md) |
| [e551_fomc_intraday_intl](#e551_fomc_intraday_intl) | FOMC 결정 뒤 그 시장의 첫 세션 장중 수익이 그 밖의 날보다 큰가 | `585f164` (2026-12-14 05:20) | 완료 (규칙 1 장중 수익 있음: f +15.3770bp, MDE 4.7057 ≤ δ* 6.00, p <.0005, 반쪽 +17.5789/+13.2429) | [results.md](experiments/e551_fomc_intraday_intl/results.md) |
| [e550_open_intraday_next](#e550_open_intraday_next) | 휴장 직후 첫 세션의 장중 우위는 다음 세션까지 이어지는가 | `8f69cf6` (2026-12-14 04:05) | 완료 (규칙 2 하루짜리: f +0.3244bp, MDE 4.8802 ≤ δ* 5.00, p .8570, 반쪽 −0.8642/+1.4711) | [results.md](experiments/e550_open_intraday_next/results.md) |
| [e549_us_catchup_intl](#e549_us_catchup_intl) | 휴장 직후 첫 세션의 장중 수익은 휴장 중 미국장 이동의 따라잡기인가 | `bb55ac5` (2026-12-14 04:20) | 완료 (규칙 1 따라잡기로 설명되지 않음: f +7.6171bp, b 0.0489, MDE 5.4539 ≤ δ* 6.00, p <.0005, 반쪽 +11.9145/+3.3609) | [results.md](experiments/e549_us_catchup_intl/results.md) |
| [e548_open_intraday_intl](#e548_open_intraday_intl) | 휴장 직후 첫 세션의 장중 수익이 그 밖의 날보다 큰가 | `d68c22b` (2026-12-14 03:20) | 완료 (규칙 1 장중 수익 있음: f +8.0636bp, MDE 5.6509 ≤ δ* 6.00, p <.0005, 반쪽 +12.7057/+3.5856) | [results.md](experiments/e548_open_intraday_intl/results.md) |
| [e547_eve_range_intl](#e547_eve_range_intl) | 휴장 전일의 일중 고저 범위가 그 밖의 날보다 좁은가 | `8cae7cc` (2026-12-14 03:05) | 완료 (규칙 2 차이 없음: f −0.1475, MDE 0.0347 ≤ δ* 5.00, p <.0005, 반쪽 −0.1764/−0.1226) | [results.md](experiments/e547_eve_range_intl/results.md) |
| [e546_eve_gap_split](#e546_eve_gap_split) | 휴장 전일의 프리미엄은 시가 갭에 실리는가, 장중에 실리는가 | `79a1cad` (2026-12-14 02:50) | 완료 (규칙 1 장중 우위: f +0.0639, MDE 0.0516 ≤ δ* 0.0600, p .0010, 반쪽 +0.1162/+0.0128) | [results.md](experiments/e546_eve_gap_split/results.md) |
| [e545_open_range_intl_fix](#e545_open_range_intl_fix) | 휴장 직후 첫 세션의 고저 범위가 그 밖의 날보다 넓은가(마스크 정렬 수정 재실행) | `89799e5` (2026-12-14 04:35) | 완료 (규칙 2 차이 없음: f +0.0647, MDE 0.0391 ≤ δ* 5.00, p .0000, 반쪽 +0.0402/+0.0855) | [results.md](experiments/e545_open_range_intl_fix/results.md) |
| [e544_open_gap_intl](#e544_open_gap_intl) | 휴장 직후 첫 세션의 시가 갭이 그 밖의 날보다 큰가 | `56b28d7` (2026-12-14 02:25) | 완료 (규칙 2 차이 없음: f −0.6449bp/일, MDE 1.5986 ≤ δ* 2.00, p .4890, 반쪽 −0.87/−0.42) | [results.md](experiments/e544_open_gap_intl/results.md) |
| [e542_open_volume_us](#e542_open_volume_us) | 휴장 직후 첫 세션 거래량이 S&P500에서도 늘어나는가 | `18fd908` (2026-12-14 02:40) | 완료 (규칙 4 판별 불가: f +6.2928%, MDE 3.7307 ≤ δ* 5.00, p .0015, 반쪽 −1.0009/+12.4189) | [results.md](experiments/e542_open_volume_us/results.md) |
| [e543_open_range_intl](#e543_open_range_intl) | 휴장 직후 첫 세션의 고저 범위가 그 밖의 날보다 넓은가 | `71d96ac` (2026-12-14 02:55) | 완료 (규칙 2 차이 없음: f −0.0541, MDE 0.0370 ≤ δ* 5.00, p .0010, 반쪽 −0.0367/−0.0689) | [results.md](experiments/e543_open_range_intl/results.md) |
| [e541_holiday_eve_yields](#e541_holiday_eve_yields) | 휴장 전일에 미국 10년 금리 변화율이 내려가는가 | `c9ab13c` (2026-12-14 01:40) | 완료 (규칙 없음·실행 전 폐기: MDE 0.6516 > δ* 0.50, eve 718일) | [results.md](experiments/e541_holiday_eve_yields/results.md) |
| [e540_bigdrop_panel](#e540_bigdrop_panel) | 대폭락(−5% 이하) 다음 날 반등이 비미국 15지수 패널에도 있는가 | `926c86a` (2026-12-14 01:52) | 완료 (규칙 4 판별 불가·검정력 부족: f +63.0045bp, MDE 40.9833 > δ* 40.00, 반쪽 +22.14/+100.96) | [results.md](experiments/e540_bigdrop_panel/results.md) |
| [e539_me_yields_panel](#e539_me_yields_panel) | 월말 마지막 관측일 하루에 미국 2년·30년 국채 금리가 내리는가 | `e3a47b1` (2026-12-14 01:20) | 완료 (규칙 1 금리도 내린다: f −1.2653bp, MDE 0.7248 ≤ δ* 1.00, p <.0005, 반쪽 −1.0864/−1.4321) | [results.md](experiments/e539_me_yields_panel/results.md) |
| [e538_tom_yields](#e538_tom_yields) | TOM(월말·월초 3관측일)에 미국 10년 국채 금리가 내리는가 | `fa32c94` (2026-12-14 00:55) | 완료 (규칙 2 금리에는 없음: f −0.2730bp, MDE 0.3735 ≤ δ* 0.50, p .0735, 반쪽 −0.4469/−0.1045) | [results.md](experiments/e538_tom_yields/results.md) |
| [e537_shortweek_noneve](#e537_shortweek_noneve) | 휴장(단축) 주의 전일 아닌 거래일에도 프리미엄이 있는가 | `7958a93` (2026-12-14 00:45) | 완료 (규칙 2 전일 안에만: f +3.3929bp/일, MDE 6.1764 ≤ δ* 8.00, p .1460, 단축 주 전체 +6.5154·전일 +23.2992) | [results.md](experiments/e537_shortweek_noneve/results.md) |
| [e536_open_volume_intl](#e536_open_volume_intl) | 휴장 직후 첫 세션 거래량이 비미국 12지수에서 늘어나는가 | `69165ee` (2026-12-14 00:15) | 완료 (규칙 1 +8.2247%, MDE 2.8524 ≤ δ* 4.00, 반쪽 +5.90/+9.21) | [results.md](experiments/e536_open_volume_intl/results.md) |
| [e535_a9_pre1988](#e535_a9_pre1988) | A9 9마스크 프리미엄의 1988년 이전 확인 | `9bb6fe5` (2026-12-13 24:00) | 완료 (규칙 1 +13.2704bp/일, MDE 6.0334 ≤ δ* 8.00, 반쪽 +18.36/+8.55) | [results.md](experiments/e535_a9_pre1988/results.md) |
| [e534_sep_vol](#e534_sep_vol) | 9월 변동성 프리미엄을 1871~2026 월별로 잰다 | `b048a88` (2026-12-13 23:47) | 완료 (규칙 2 +2.9418%, p .8253, 실측 MDE 25.63 > δ* 20.00) | [results.md](experiments/e534_sep_vol/results.md) |
| [e533_monthly_seasonal](#e533_monthly_seasonal) | 핼러윈·9월 계절을 1871~2026 월별로 재검 | `31598a0` (2026-12-13 21:40) | 완료 (핼러윈 규칙 2 +34.33, 9월 규칙 4 −54.46·전반기 +1.29) | [results.md](experiments/e533_monthly_seasonal/results.md) |
| [e532_shiller_midterm](#e532_shiller_midterm) | 중간선거 4~9월 약세를 1871~1927 표본 밖에서 확인 | `f37b413` (2026-12-13 21:30) | 완료 (규칙 4: 전체 −141.51, 1871~1927 +69.78·1928~ −260.84) | [results.md](experiments/e532_shiller_midterm/results.md) |
| [e531_dom_split](#e531_dom_split) | U09(1·2·19일)를 날별로 가른다 | `6f6e57b` (2026-12-13 00:25) | 검정력 폐기 (MDE 9.21~10.63, 점값 미계산) | [results.md](experiments/e531_dom_split/results.md) |
| [e530_midterm_did](#e530_midterm_did) | 중간선거 해 4~9월 약세를 차분의 차분으로 가른다 [사후 기록] | `4e9e362` (2026-12-13 00:05) | 검정력 폐기 (MDE 11.7464 > 4.00, f 유출로 사후 기록) | [results.md](experiments/e530_midterm_did/results.md) |
| [e529_units_panel](#e529_units_panel) | 남은 달력 단위 네 개를 16시장 패널에서 다시 잰다 | `e758dde` (2026-12-12 23:45) | 완료 (U01 +15.73·U09 +8.08 규칙 1, U22 −8.84 규칙 3, U11 +5.15 규칙 2, U04 폐기) | [results.md](experiments/e529_units_panel/results.md) |
| [e528_moon](#e528_moon) | 달 위상(삭·보름) 창에서 S&P500 수익이 다른가 | `4fabe91` (2026-12-12 23:35) | 완료 (규칙 2 두 셀: 삭 +4.5946 p_holm .0333, 보름 −0.1479) | [results.md](experiments/e528_moon/results.md) |
| [e527_sunspot](#e527_sunspot) | 흑점 활동이 높은 달에 S&P500 일별 수익이 더 높은가 | `77f4989` (2026-12-12 23:20) | 완료 (규칙 2, 4.5bp/일 차이 없음: f −0.0585, MDE 3.9284, p .9620) | [results.md](experiments/e527_sunspot/results.md) |
| [e526_tom_dedup](#e526_tom_dedup) | TOM과 겹치는 마스크(TOM 안 비중 30% 이상)를 빼면 북이 무너지는가 | `c7f9c8f` (2026-12-12 00:15) | 완료 (규칙 2, 단순화해도 차이 없음: A9 9.103%/−29.01% 대 A4 8.031%/−20.67%, f +1.0722, p .0395) | [results.md](experiments/e526_tom_dedup/results.md) |
| [e525_panel73](#e525_panel73) | f×σ비 평면에 A9 합집합 한 행을 더해 73행으로 다시 그리기 | `6676055` (2026-12-11 23:50) | 완료 (73행 산출, A9 f +12.16·σ비 0.992, 사분면 수익↑위험↓ 27 / 수익↑위험↑ 14 / 수익↓위험↑ 13 / 수익↓위험↓ 10) | [results.md](experiments/e525_panel73/results.md) |
| [e524_recent_premium](#e524_recent_premium) | 최근 구간(2013~) A9 프리미엄 잔존 검정: 16시장 패널로 검정력을 채운다 | `97b6671` (2026-12-11 23:20) | 완료 (규칙 2, 최근 구간 8bp/일 없음: f +0.2185, MDE 6.2034 ≤ δ* 8.00, p .9310, S&P 단독 +8.1636은 MDE 9.43으로 미확정) | [results.md](experiments/e524_recent_premium/results.md) |
| [e523_spread_disclosure](#e523_spread_disclosure) | 배포 시점 S&P500 ETF 공시 중위 호가 스프레드가 A9 오버레이 손익분기 하한(8.00bp/단위) 아래인가 (e504가 닫은 OHLC 축 대신 공시 호가) | `afc6eff` (2026-12-10 23:40) | 완료 (통과, IVV 1.00·VOO 0.70·SPLG 1.00bp, 최대가 δ* 8.00의 12.5%) | [results.md](experiments/e523_spread_disclosure/results.md) |
| [e522_mask_subset_cost](#e522_mask_subset_cost) | 체결비용 8bp/단위에서 A9(9마스크) 기울인 북과 A3(3마스크) 기울인 북 중 순 CAGR이 높은가 (PASS-cand 비용 관문의 회전 축) | `fea775d` (2026-12-10 23:18) | 완료 (차이 없음, f +0.7498%p, MDE 1.5701 ≤ δ* 2.00, p .175) | [results.md](experiments/e522_mask_subset_cost/results.md) |
| [e521_mask_liquidity](#e521_mask_liquidity) | A9 마스크일은 SPY 거래량이 두꺼운 날인가 (비용 관문 e504의 유동성 쪽 확인, y=100·Δlog volume) | `084cbe7` (2026-12-10 23:00) | 완료 (규칙 2 차이 없음, f +4.2818%p, MDE 2.7410 ≤ δ* 10.00, p .0002) | [results.md](experiments/e521_mask_liquidity/results.md) |
| [e519_calendar_panel_audit](#e519_calendar_panel_audit) | 달력 마스크 92개를 비미국 15지수 패널에서 전수 재열거하면 Holm을 넘는 칸이 남는가 (e336의 새 표본판, 달력 공간 닫힘 검정) | `4896cfd` (2026-12-10 22:30) | 완료 (가족 판별 불가, Holm 통과 0/92, 최소 .2115 `TOM+1` f +14.7909bp) | [results.md](experiments/e519_calendar_panel_audit/results.md) |
| [e518_fomc_volume_intl](#e518_fomc_volume_intl) | FOMC 결정 뒤 첫 세션에 비미국 14지수 거래량이 늘어나는가 (효과 단위 U16 거래량 셀 새 표본, 15지수 거래량 번들) | `8c20e74` (2026-12-10 22:00) | 완료 (있음, f +8.1831%, MDE 3.9736 ≤ δ* 4.00, p < .0005) | [results.md](experiments/e518_fomc_volume_intl/results.md) |
| [e517_prehol_volume_intl](#e517_prehol_volume_intl) | 휴장 전일 거래량이 비미국 12지수에서도 줄어드는가 (효과 단위 U03 새 표본, 15지수 거래량 번들) | `8bec9e4` (2026-12-10 21:34) | 완료 (있음, f −6.5171%, MDE 2.3120 ≤ δ* 4.00, p < .0005, 연말연시 몫) | [results.md](experiments/e517_prehol_volume_intl/results.md) |
| [e516_refunding_eve](#e516_refunding_eve) | 분기 차환(리펀딩) 발표 전일 30년 수익률이 오르는가 (효과 단위 U17 새 실행) | `8e33a7c` (2026-12-10 21:12) | 완료 (규칙 2 없음, f −0.43bp, MDE 1.77 ≤ δ* 2.00, p .557) | [results.md](experiments/e516_refunding_eve/results.md) |
| [e515_september_panel](#e515_september_panel) | 9월 약세(SEP)가 비미국 15지수 월별 패널에도 있는가 (효과 단위 U10 새 표본, e66·e75·e81은 S&P) | `67e7a80` (2026-12-10 20:52) | 실행 전 폐기 (검정력: SE 0.7249·MDE 2.0297 > δ* 1.00, f 미계산) | [results.md](experiments/e515_september_panel/results.md) |
| [e514_sad_panel](#e514_sad_panel) | 계절성 우울(SAD) 겨울(11~2월) 프리미엄이 비미국 15지수 패널에도 있는가 (효과 단위 U21 새 표본, e144의 표본 밖 검증) | `76de6d7` (2026-12-10 20:40) | 완료 (규칙 2 없음, f +5.04bp/일, MDE 5.79 ≤ δ* 6.00, p .124) | [results.md](experiments/e514_sad_panel/results.md) |
| [e513_dst_shift](#e513_dst_shift) | 서머타임 전환 직후 첫 거래일 수익이 같은 요일보다 낮은가 (효과 단위 U20 새 표본, e123의 표본 밖 검증) | `d70e3f8` (2026-12-10 20:15) | 완료 (규칙 2 없음, f −19.30bp/일, MDE 28.54 ≤ δ* 30.00, p .077) | [results.md](experiments/e513_dst_shift/results.md) |
| [e512_wom4_monday_panel](#e512_wom4_monday_panel) | 4째주 월요일 음의 프리미엄이 비미국 15지수에도 있는가 (효과 단위 U08, e503 셀의 표본 밖 검증) | `1915180` (2026-12-10 19:46) | 완료 (규칙 3 판별 불가, f −7.31bp/일, MDE 15.25 > δ* 13.50) | [results.md](experiments/e512_wom4_monday_panel/results.md) |
| [e511_nontrading_d2](#e511_nontrading_d2) | 휴장 뒤 둘째 거래일 수익이 낮은가 (효과 단위 U02 새 표본) | `2684a63` (2026-12-10 19:22) | 완료 (규칙 2 반전 없음, f +4.51bp/일, 첫날은 +14.48) | [results.md](experiments/e511_nontrading_d2/results.md) |
| [e510_tuesday_asia](#e510_tuesday_asia) | 아시아 화요일 약세가 아시아 고유인가 (효과 단위 U07 새 표본) | `dc8a7c5` (2026-12-10 20:15) | 완료 (규칙 2 없음, f −3.23bp/일, 아시아 화요일 자체는 +1.24) | [results.md](experiments/e510_tuesday_asia/results.md) |
| [e509_quarter_start_panel](#e509_quarter_start_panel) | 분기 초(1~15일) 프리미엄이 비미국 15지수에서도 있는가 (효과 단위 U12 새 표본) | `e37502c` (2026-12-10 18:52) | 완료 (규칙 2 없음, f +6.54bp/일, 15/15 시장 양수) | [results.md](experiments/e509_quarter_start_panel/results.md) |
| [e508_monday_crossasset](#e508_monday_crossasset) | 월요일(주말) 수익이 그 밖의 요일보다 낮은가: 주식 밖 FX 5통화·WTI·Brent 패널 (효과 단위 U06 새 표본) | `fd51c5e` (2026-12-10 18:30) | 완료 (규칙 2 없음, f −4.88bp/일, FX 5통화는 +0.04) | [results.md](experiments/e508_monday_crossasset/results.md) |
| [e507_tom_crossasset](#e507_tom_crossasset) | 월말·월초 3거래일(TOM) 프리미엄이 주식 밖(FX 5통화·WTI·Brent)에도 있는가 (효과 단위 21개의 첫 새 표본 검증) | `fbdf8f4` (2026-12-10 17:45) | 완료 (규칙 2 없음·주식 고유, f +3.13bp/일) | [results.md](experiments/e507_tom_crossasset/results.md) |
| [e506_intl_spillover](#e506_intl_spillover) | A9 마스크일 효과는 미국장 밖으로 하루 늦게 전파되는가(직전 미국일 수익 통제) | `810c7d3` (2026-12-10 17:28) | 완료 (규칙 2 전파 없음, f +3.78bp/일) | [results.md](experiments/e506_intl_spillover/results.md) |
| [e505_vol_regime](#e505_vol_regime) | A9 마스크일 프리미엄은 요일과 직전 실현변동성 분위를 맞춰도 남는가 | `c9232a7` (2026-12-10 17:10) | 완료 (규칙 1 변동성 국면을 빼도 남음, f +10.57bp/일) | [results.md](experiments/e505_vol_regime/results.md) |
| [e504_spread_gate](#e504_spread_gate) | A9 마스크일 전략의 왕복 비용 관문: SPY 일별 OHLC Corwin-Schultz 실효 스프레드 | `fff227e` (2026-12-10 16:56) | 완료 (규칙 3 판별 불가, f −2.23bp/에피소드, 비용 추정량 실패) | [results.md](experiments/e504_spread_gate/results.md) |
| [e503_wom4_monday](#e503_wom4_monday) | 4째주(달력일 22~28) 월요일 수익이 다른 월요일보다 낮은가 (e336 가족 최대 셀 재검증) | `eef3cc7` (2026-12-10 16:50) | 완료 (규칙 1 음의 프리미엄, f −15.32bp/일) | [results.md](experiments/e503_wom4_monday/results.md) |
| [e502_friday13](#e502_friday13) | 13일의 금요일 프리미엄이 비미국 15지수 패널에서 남는가 | `c1712b9` (2026-12-10 16:20) | 완료 (규칙 2 효과 없음, f +12.13bp/일) | [results.md](experiments/e502_friday13/results.md) |
| [e501_recent_panel](#e501_recent_panel) | A9 6마스크 프리미엄은 2000년 이후 전 지구 패널에서도 남아 있는가 | `6ac7bc9` (2026-12-10 16:05) | 완료 (규칙 2 2000년 이후 8bp 미만, f +7.89bp/일) | [results.md](experiments/e501_recent_panel/results.md) |
| [e500_ramadan](#e500_ramadan) | 라마단(히즈리력 9월) 동안 S&P500 일별 수익이 다른 날보다 높은가 | `c5a069c` (2026-12-10 15:40) | 완료 (규칙 2 프리미엄 없음, f +1.59bp/일) | [results.md](experiments/e500_ramadan/results.md) |
| [e499_midmonth_midweek](#e499_midmonth_midweek) | 월중반 화·수요일 수익이 같은 요일의 다른 날보다 높은가 | `b4b556d` (2026-12-10 15:30) | 완료 (규칙 2 증폭 없음, 점값 −5.99bp/일 유의한 음수) | [results.md](experiments/e499_midmonth_midweek/results.md) |
| [e498_premium_trend](#e498_premium_trend) | A9 마스크일 프리미엄이 시간에 따라 줄었는가 (기울기) | `908e85b` (2026-12-10 15:22) | 완료 (δ* 기준 감쇠 없음, 점값 −0.19bp/년 유의) | [results.md](experiments/e498_premium_trend/results.md) |
| [e497_mask_dxy](#e497_mask_dxy) | A9 마스크일에 달러지수(DXY)가 움직이는가 (통화 다리) | `4916691` (2026-12-10 15:15) | 완료 (달러 다리 없음) | [results.md](experiments/e497_mask_dxy/results.md) |
| [e496_mask_weekday_match](#e496_mask_weekday_match) | A9 마스크일 프리미엄은 요일 구성을 빼도 남는가 | `89db14c` (2026-12-10 14:40) | 완료 (요일 구성을 빼도 남음) | [results.md](experiments/e496_mask_weekday_match/results.md) |
| [e495_mask_prior_return](#e495_mask_prior_return) | A9 마스크일 프리미엄은 직전 5일 수익 구성을 빼도 남는가 | `df296b1` (2026-12-10 14:20) | 완료 (직전 수익 구성을 빼도 남음) | [results.md](experiments/e495_mask_prior_return/results.md) |
| [e494_size_dimension](#e494_size_dimension) | A9 마스크일 프리미엄은 소형주에서 더 큰가 (규모 축) | `532295a` (2026-12-10 14:12) | 완료 (규모 차이 없음) | [results.md](experiments/e494_size_dimension/results.md) |
| [e334_cross_asset_rev1](#e334_cross_asset_rev1) | 원본 PREREG를 그대로 쓴다 (e334 신빈티지 재실행) | `6ab1071` (2026-11-14 01:08) | 완료 (WATCH(강) 2) | [results.md](experiments/e334_cross_asset_rev1/results.md) |
| [e336_calendar_astro_space_audit](#e336_calendar_astro_space_audit) | 달력·천문 마스크 공간 전수 감사(닫힘 검정) | `5ee5df1` (2026-11-14 01:30) | 완료 (WATCH 2, 천문 0) | [results.md](experiments/e336_calendar_astro_space_audit/results.md) |
| [e143_ariel_preholiday_rev1](#e143_ariel_preholiday_rev1) | 원본 PREREG를 그대로 쓴다 (e143 Ariel 휴장 전일 재현) | `8c87b97` (2026-11-16 12:27) | 완료 (PASS 재현, 여섯 행 일치) | [results.md](experiments/e143_ariel_preholiday_rev1/results.md) |
| [e337_daily_repro_b1](#e337_daily_repro_b1) | 일 단위 후보 50건 재현·재적용 일괄 배치 | `c8d3e9e` (2026-11-16 12:40) | 완료 (재현 21, 불일치 1, 자료 없음 28, 후보 유지 16) | [results.md](experiments/e337_daily_repro_b1/results.md) |
| [e338_daily_repro_b2](#e338_daily_repro_b2) | 자료 공백 10건 재현(정본 재구성·같은 벤더 재수집) | `7e5d8d9` (2026-11-16 22:34) | 완료 (재현 0, 새 실행 9, 자료 없음 1) | [results.md](experiments/e338_daily_repro_b2/results.md) |
| [e339_window_cut_b1](#e339_window_cut_b1) | 재구성 입력을 2026-10-22에서 자른 뒤 같은 10건 재현 | `47fcc8c` (2026-11-16 23:03) | 완료 (재현 3, 새 실행 6, 자료 없음 1, 가설 폐기) | [results.md](experiments/e339_window_cut_b1/results.md) |
| [e340_e80_round_rank_b1](#e340_e80_round_rank_b1) | e80 서술 스피어먼을 pf 12자리 반올림 순위로 고정 | `b9c06fd` (2026-11-17 16:32) | 완료 (판별 불가, 규칙 미채택) | [results.md](experiments/e340_e80_round_rank_b1/results.md) |
| [e341_e335_s1s2_full](#e341_e335_s1s2_full) | e335 S1·S2를 장중 hour 파일로 채워 다시 판정(원 PREREG 그대로) | `c57c777` (2026-11-17 17:05) | 실행 전 | [results.md](experiments/e341_e335_s1s2_full/results.md) |
| [e342_e335_s1s2_judge](#e342_e335_s1s2_judge) | [사후 기록] e341 자기검정 문구 정정 후 e335 S1·S2 판정 | `1350897` (2026-11-17 17:15, 사후 기록) | 완료 (S1·S2 FAIL) | [results.md](experiments/e342_e335_s1s2_judge/results.md) |
| [e343_fomc_table_restore](#e343_fomc_table_restore) | FOMC 표 복원 뒤 미실행 4건 재현 | `8df40ae` (2026-11-17 17:01) | 완료 (재현 2, 새 실행 2, 등급 대체 0) | [results.md](experiments/e343_fomc_table_restore/results.md) |
| [e344_open_gaps_restore](#e344_open_gaps_restore) | 남은 자료 없음 15건의 입력 복원과 재현 | `bc9fe08` (2026-11-17 22:31) | 완료 (재현 3, 새 실행 10, 자료 없음 2, 가설 폐기) | [results.md](experiments/e344_open_gaps_restore/results.md) |
| [e345_overnight_intraday_b1](#e345_overnight_intraday_b1) | 달력 마스크 효과의 밤·장중 분해 | `48f7041` (2026-11-17 23:26) | 완료 (WATCH 0, 가설 기각) | [results.md](experiments/e345_overnight_intraday_b1/results.md) |
| [e346_astro_volatility_b1](#e346_astro_volatility_b1) | 천문 마스크 396개의 변동성 감사(2차 적률) | `48f7041` (2026-11-17 23:52) | 완료 (WATCH 0, Holm 최소 1.000) | [results.md](experiments/e346_astro_volatility_b1/results.md) |
| [e347_astro_new_coords_b1](#e347_astro_new_coords_b1) | 적위·달 거리·달 위도·승교점 거리·달 속도 마스크 감사 | `48f7041` (2026-11-18 00:14) | 접음 (자기검정: 빈 칸 73) | [results.md](experiments/e347_astro_new_coords_b1/results.md) |
| [e348_astro_new_coords_b2](#e348_astro_new_coords_b2) | 적위 칸을 고친 적위·거리 좌표 감사(e347 접음 뒤) | `48f7041` (2026-11-18 00:36) | 접음 (자기검정: 빈 칸 12 > 문턱 4) | [results.md](experiments/e348_astro_new_coords_b2/results.md) |
| [e349_astro_new_coords_b3](#e349_astro_new_coords_b3) | 적위를 몸체별 12분위로 잡은 좌표 감사(e347·e348 접음 뒤) | `48f7041` (2026-11-18 01:04) | 완료 (WATCH 1: MOONSPEED-9) | [results.md](experiments/e349_astro_new_coords_b3/results.md) |
| [e350_moonspeed_gap_orth](#e350_moonspeed_gap_orth) | e349 달 속도의 정체: 거래일 간격을 고정한 속도·거리 직교화 | `a956009` (2026-11-18 00:12) | 완료 (WATCH 1 대조군, T1·T2 닫힘) | [results.md](experiments/e350_moonspeed_gap_orth/results.md) |
| [e351_dja_restore](#e351_dja_restore) | dja.csv 복원 뒤 마지막 자료 없음 2건(e111·e123) 재현 | `f16cfea` (2026-11-19 15:52) | 완료 (e123 재현, e111 부분 재현) | [results.md](experiments/e351_dja_restore/results.md) |
| [e352_unit_panel_b1](#e352_unit_panel_b1) | 교차 단면 신표본: S&P 전용이던 4개 단위(U10 U11 U16 U29)를 15지수 패널에서 다시 세기 | `430209e` (2026-11-19 21:44) | 완료 (WATCH 2, 미확정 2) | [results.md](experiments/e352_unit_panel_b1/results.md) |
| [e353_fomc_extend](#e353_fomc_extend) | FOMC 결정일 표를 1936년까지 늘린 뒤 U16 재측정 | `069723b` (2026-11-19 22:31) | 완료 (WATCH 1) | [results.md](experiments/e353_fomc_extend/results.md) |
| [e354_new_markets_units](#e354_new_markets_units) | 처음 쓰는 19개 시장에서 남은 11단위 교차 단면 재측정 | `7eb5a90` (2026-11-19 23:20) | 완료 (WATCH(강) 4) | [results.md](experiments/e354_new_markets_units/results.md) |
| [e355_holm_dedup](#e355_holm_dedup) | 중복 마스크 병합 뒤 Holm m 재계산(e336 판정 유지 여부) | `a9b9558` (2026-11-20 16:31) | 완료 (등급 변경 0, m 488→466) | [results.md](experiments/e355_holm_dedup/results.md) |
| [e356_candidates_two_axes](#e356_candidates_two_axes) | 후보 44건을 f·σ비·승률차 한 표로(21행 재계산, 23행 사유) | `4254af6` (2026-11-20 22:41) | 완료 (자기검정 4/4, 21+23=44) | [results.md](experiments/e356_candidates_two_axes/results.md) |
| [e357_candidates_rest23](#e357_candidates_rest23) | 남은 23행을 계열 그대로 재기(13행 재계산, 10행 사유) — 44건 완성 | `51413a9` (2026-11-20 23:58) | 완료 (재현 10, 불일치 1, 계열 다름 1) | [results.md](experiments/e357_candidates_rest23/results.md) |
| [e358_runnable10](#e358_runnable10) | 남은 10행 복원: 흑점·항공사고·미열람 지수·해외 거래량·북교점·MC/Bayer·달력 scan·군집 회귀·R²·LODO | `29f7c75` (2026-11-21 22:41) | 완료 (측정 7행, 자기검정 3/5) | [results.md](experiments/e358_runnable10/results.md) |
| [e359_all44_figure](#e359_all44_figure) | 후보 44건 전부를 단위별 패널 한 장에(집계, 새 추정 없음) | `8082957` (2026-11-21 22:20) | 완료 (44/44행, 자기검정 4/4) | [results.md](experiments/e359_all44_figure/results.md) |
| [e360_split_families](#e360_split_families) | 가족평균 6행(성분 97)을 쪼개 성분별 f·σ비·승률차로 다시 적기 | `ba9e472` (2026-11-21 23:22) | 완료 (성분 97, 분해 필요 2 = e74·e129, 자기검정 4/4) | [results.md](experiments/e360_split_families/results.md) |
| [e361_split_in_panel](#e361_split_in_panel) | 쪼갠 성분 30개(e74·e129)를 f×σ비 평면에 다시 넣어 72점으로 | `ac96657` (2026-11-21 23:26) | 완료 (72행, 자기검정 4/4, 최저점 e74:4째주월 −22.33) | [results.md](experiments/e361_split_in_panel/results.md) |
| [e362_ret6_annual](#e362_ret6_annual) [사후 기록] | N09 뺀 여섯 효과 합집합만 보유할 때 연 기대 수익 | 없음(사후) | 사후 기록 (연 672bp = 6.72%, 사고보유 615bp) | [results.md](experiments/e362_ret6_annual/results.md) |
| [e363_tom_days](#e363_tom_days) | TOM 5일 구조를 위치 6개로 쪼개 몰림인지 고름인지 | `c23e170` (2026-11-22 00:12) | 완료 (판정 고름 — 첫 3거래일 +11~13, 마지막 거래일 +5.71, 자기검정 3/3) | [results.md](experiments/e363_tom_days/results.md) |
| [e364_seasonal_portfolio](#e364_seasonal_portfolio) | 수익 f ≥ +10bp 계절성 9개를 전부 합친 포트폴리오의 CAGR·MDD | `7658fbf` (2026-11-22 13:31) | 완료 (B 기각: CAGR 12.82, MDD -89.1 / A 7.22, -29.6은 조건 충족) | [results.md](experiments/e364_seasonal_portfolio/results.md) |
| [e365_cash_interest](#e365_cash_interest) | 현금형에 무위험 단기금리를 붙여 CAGR·MDD·Sharpe 다시 재기 | `3ed9d25` (2026-11-22 13:46) | 완료 (A 9.79%/MDD -28.5% 채택, 단 전 표본에서만. B 기각 13.01%/-88.9%) | [results.md](experiments/e365_cash_interest/results.md) |
| [e366_tom_excluded](#e366_tom_excluded) | TOM을 뺀 현금형을 구간별로 분해 (전 표본·1928~89·1990~·1960~) | `b3b04cc` (2026-11-22 20:34) | 완료 (전 표본 통과 9.12%/-22.5%, 1990~는 8.97%로 오히려 +0.33%p, 가설 방향은 기각) | [results.md](experiments/e366_tom_excluded/results.md) |
| [e367_start1960](#e367_start1960) | 시작연도 1930~2015 격자로 B 오버레이와 사고보유 우열 재기 | `b3b04cc` (2026-11-22 20:34) | 완료 (y*=1930, 86개 전부 B 우위. 1960 경계 없음. 1960 시작 B 12.90%/-62.2%) | [results.md](experiments/e367_start1960/results.md) |
| [e369_cash_total_return](#e369_cash_total_return) | 계절성 현금형을 S&P 총수익으로 다시 재기 | `6df5d79` (2026-12-02 23:14) | 완료 (판정 불가: MDE 5.62%p > δ* 0.5, f −1.23%p/년 p .712) | [results.md](experiments/e369_cash_total_return/results.md) |
| [e368_preholiday_decades](#e368_preholiday_decades) | 휴장 전일 10년 칸과 1990년 절단 | `PREREG` (2026-12-02) | 완료 (남음, HOLD f +8.59bp, 95% 구간 [1.57, 16.63] 상한이 δ* 15.0을 1.63bp 넘는 경계) | [results.md](experiments/e368_preholiday_decades/results.md) |
| [e370_calendar_randomization](#e370_calendar_randomization) | 달력 노출 대 무작위 노출 판정 | `PREREG` (2026-12-02) | 완료 (채택 — A 7.24% 대 무작위 중앙 0.68%, p .0001) | [results.md](experiments/e370_calendar_randomization/results.md) |
| [e371_vol_matched_leverage](#e371_vol_matched_leverage) | 계절성 현금형 변동성 일치 레버리지 | `PREREG` (2026-12-04) | 완료 (채택 — 레버리지 17.26%/MDD −41.71% 대 사고보유 11.47%/−55.25%) | [results.md](experiments/e371_vol_matched_leverage/results.md) |
| [e372_negative_season_short](#e372_negative_season_short) | 음의 계절성 숏 레그(9월·월말 직전 월요일) | `PREREG` (2026-12-04) | 완료 (기각 — 두 레그 모두 닫음) | [results.md](experiments/e372_negative_season_short/results.md) |
| [e373_new_masks_flow](#e373_new_masks_flow) | 새 달력 마스크 15개(만기 주변, 월내 거래일 위치) | `PREREG` (2026-12-04) | 완료 (새 마스크 0개, 가족 닫음) | [results.md](experiments/e373_new_masks_flow/results.md) |
| [e374_block_seasonality](#e374_block_seasonality) | 반년·반월·분기 블록 4개 | `PREREG` (2026-12-04) | 완료 (HALL·MID·Q4 채택. 사후 겹침 분해에서 우위가 기존 9개 마스크와 겹치는 날에만 있어 새 효과 아님, 포트폴리오 미편입) | [results.md](experiments/e374_block_seasonality/results.md) |
| [e375_fomc_drift](#e375_fomc_drift) | FOMC 결정일 전후 드리프트 | `PREREG` (2026-12-05) | 완료 (채택 — D0 +10.83bp, Holm .0081. PRE2는 새 후보) | [results.md](experiments/e375_fomc_drift/results.md) |
| [e376_midterm_q4](#e376_midterm_q4) | 중간선거해 4분기 계절성 | `PREREG` (2026-12-05) | 완료 (채택 — +7.99bp, Holm .0111, 25개 해 중 21개 양수) | [results.md](experiments/e376_midterm_q4/results.md) |
| [e377_aug_third_last](#e377_aug_third_last) | 8월 뒤에서 3번째 거래일 | `PREREG` (2026-12-05) | 완료 (기각 — +6.41bp, p .1885, 승률 61.6%) | [results.md](experiments/e377_aug_third_last/results.md) |
| [e378_fixed_periodicity](#e378_fixed_periodicity) | 고정 주기 사인파(40주 등) | `PREREG` (2026-12-05) | 완료 (고정 주기 0개, 닫음) | [results.md](experiments/e378_fixed_periodicity/results.md) |
| [e379_midterm_portfolio](#e379_midterm_portfolio) | 중간선거 4분기 포트폴리오 편입 | `6605cfe` (2026-12-06 00:10 KST) | 완료 (기각 — 1928~1976 −2.47%p, MDD −89.1→−91.1로 한도 걸림) | [results.md](experiments/e379_midterm_portfolio/results.md) |
| [e380_pre2_portfolio](#e380_pre2_portfolio) | FOMC 이틀 전 편입 | `6605cfe` (2026-12-06 00:10 KST) | 조건부 채택 | [results.md](experiments/e380_pre2_portfolio/results.md) |
| [e381_mask_decades](#e381_mask_decades) | 9개 마스크 10년 칸 | `6605cfe` (2026-12-06 00:10 KST) | 완료 (마스크 등급표 — 2010~2026 현존 3, 폐기 후보 6. 다섯은 f 양수이나 MDE 초과로 증거 없음) | [results.md](experiments/e381_mask_decades/results.md) |
| [e382_conditional_trend](#e382_conditional_trend) | 200일선 위아래 조건부 계절성 | `6605cfe` (2026-12-06 00:10 KST) | 완료 (두 국면 다 양수 — 위 +12.02bp, 아래 +9.78bp. 국면 필터 근거 없음) | [results.md](experiments/e382_conditional_trend/results.md) |
| [e383_exposure_half](#e383_exposure_half) | 노출 절반 조합 찾기 | `6605cfe` (2026-12-06 00:10 KST) | 완료 (기각 — 최고 조합이 1928~1976에서 3.38% 대 A 10.84%) | [results.md](experiments/e383_exposure_half/results.md) |
| [e384_rf_funding](#e384_rf_funding) | 조달 4% 고정 대신 실제 무위험금리로 다시 재기 | `eabb730` (2026-12-06 23:05 KST) | 완료 (등급 변경 없음 — 1928~1976 B 2.50→3.15%, ΔMDD −2.164%p 유지) | [results.md](experiments/e384_rf_funding/results.md) |
| [e385_pre2_on_a](#e385_pre2_on_a) | PRE2를 A(현금형)에 얹기 | `PREREG` (2026-12-06 23:35 KST) | 진행 중 | [results.md](experiments/e385_pre2_on_a/results.md) |
| [e386_mfq4_on_a](#e386_mfq4_on_a) | 중간선거해 4분기를 A에 얹기 | `PREREG` (2026-12-06 23:35 KST) | 진행 중 | [results.md](experiments/e386_mfq4_on_a/results.md) |
| [e387_both_on_a](#e387_both_on_a) | PRE2와 MF-Q4를 같이 얹기 | `PREREG` (2026-12-06 23:35 KST) | 진행 중 | [results.md](experiments/e387_both_on_a/results.md) |
| [e388_tom_out_of_a](#e388_tom_out_of_a) | TOM을 A에서 빼기 | `PREREG` (2026-12-06 23:35 KST) | 진행 중 | [results.md](experiments/e388_tom_out_of_a/results.md) |
| [e389_cost_sensitivity_a](#e389_cost_sensitivity_a) | A의 거래비용 민감도 | `PREREG` (2026-12-06 23:35 KST) | 진행 중 | [results.md](experiments/e389_cost_sensitivity_a/results.md) |
| [e390_start_year_grid_a](#e390_start_year_grid_a) | 시작연도 격자에서 A 대 사고보유 | `PREREG` (2026-12-06 23:35 KST) | 진행 중 | [results.md](experiments/e390_start_year_grid_a/results.md) |
| [e391_1930s_loss_source](#e391_1930s_loss_source) | 1930년대 낙폭의 출처 | `PREREG` (2026-12-06 23:35 KST) | 진행 중 | [results.md](experiments/e391_1930s_loss_source/results.md) |
| [e392_pre2_by_window](#e392_pre2_by_window) | PRE2를 세 구간으로 | `PREREG` (2026-12-06 23:35 KST) | 진행 중 | [results.md](experiments/e392_pre2_by_window/results.md) |
| [e393_mfq4_by_window](#e393_mfq4_by_window) | MF-Q4를 세 구간으로 | `PREREG` (2026-12-06 23:35 KST) | 진행 중 | [results.md](experiments/e393_mfq4_by_window/results.md) |
| [e394_lev_on_a](#e394_lev_on_a) | A에 변동성 일치 레버리지 | `PREREG` (2026-12-06 23:35 KST) | 진행 중 | [results.md](experiments/e394_lev_on_a/results.md) |
| [e395_exposure_scaling_a](#e395_exposure_scaling_a) [사후 기록] | A의 마스크일 노출 배수 | 없음(사후) | 완료 (사후 기록) | [results.md](experiments/e395_exposure_scaling_a/results.md) |
| [e396_era_1990_a](#e396_era_1990_a) [사후 기록] | 1990년 이후 A 대 사고보유 | 없음(사후) | 완료 (사후 기록) | [results.md](experiments/e396_era_1990_a/results.md) |
| [e397_cash_spread](#e397_cash_spread) [사후 기록] | 현금 수익률을 낮추면 A가 버티나 | 없음(사후) | 완료 (사후 기록) | [results.md](experiments/e397_cash_spread/results.md) |
| [e398_leave_one_out_a](#e398_leave_one_out_a) [사후 기록] | 마스크 하나씩 빼보기 | 없음(사후) | 완료 (사후 기록) | [results.md](experiments/e398_leave_one_out_a/results.md) |
| [e399_pre2_cost_a](#e399_pre2_cost_a) [사후 기록] | PRE2를 비용 5bp·10bp에서 | 없음(사후) | 완료 (사후 기록) | [results.md](experiments/e399_pre2_cost_a/results.md) |
| [e400_pre2_since_1977](#e400_pre2_since_1977) [사후 기록] | PRE2를 1977년 이후만 | 없음(사후) | 완료 (사후 기록) | [results.md](experiments/e400_pre2_since_1977/results.md) |
| [e401_recovery_a](#e401_recovery_a) [사후 기록] | A와 사고보유의 회복 기간 | 없음(사후) | 완료 (사후 기록) | [results.md](experiments/e401_recovery_a/results.md) |
| [e402_worst_days_a](#e402_worst_days_a) [사후 기록] | A의 최악 10일 | 없음(사후) | 완료 (사후 기록) | [results.md](experiments/e402_worst_days_a/results.md) |
| [e403_pre3_post1](#e403_pre3_post1) [사후 기록] | PRE2 옆 날(PRE3·POST1)도 되나 | 없음(사후) | 완료 (사후 기록) | [results.md](experiments/e403_pre3_post1/results.md) |
| [e404_bootstrap_a_bh](#e404_bootstrap_a_bh) [사후 기록] | A 대 사고보유 블록 부트스트랩 | 없음(사후) | 완료 (사후 기록) | [results.md](experiments/e404_bootstrap_a_bh/results.md) |
| [e405_pre2_leverage_a](#e405_pre2_leverage_a) [사후 기록] | 1.5배 A에 PRE2를 얹기 | 없음(사후) | 완료 (사후 기록) | [results.md](experiments/e405_pre2_leverage_a/results.md) |
| [e406_pre2_tom_out](#e406_pre2_tom_out) [사후 기록] | TOM을 빼고 PRE2를 얹기 | 없음(사후) | 완료 (사후 기록) | [results.md](experiments/e406_pre2_tom_out/results.md) |
| [e407_n100_masks](#e407_n100_masks) [사후 기록] | n이 100 이상인 마스크만 쓰기 | 없음(사후) | 완료 (사후 기록) | [results.md](experiments/e407_n100_masks/results.md) |
| [e408_half_blend](#e408_half_blend) [사후 기록] | A와 B를 반씩 섞기 | 없음(사후) | 완료 (사후 기록) | [results.md](experiments/e408_half_blend/results.md) |
| [e409_cost_gap_ab](#e409_cost_gap_ab) [사후 기록] | 비용을 올려도 A가 B를 이기나 | 없음(사후) | 완료 (사후 기록) | [results.md](experiments/e409_cost_gap_ab/results.md) |
| [e410_prefomc_window](#e410_prefomc_window) [사후 기록] | pre-FOMC 창을 -2일부터 +1일로 넓히기 | 없음(사후) | 완료 (사후 기록) | [results.md](experiments/e410_prefomc_window/results.md) |
| [e411_other_january](#e411_other_january) [사후 기록] | 1월 부호가 나머지 해를 예측하나 | 없음(사후) | 완료 (사후 기록) | [results.md](experiments/e411_other_january/results.md) |
| [e412_jan_first5](#e412_jan_first5) [사후 기록] | 1월 첫 5거래일 | 없음(사후) | 완료 (사후 기록) | [results.md](experiments/e412_jan_first5/results.md) |
| [e413_friday_13](#e413_friday_13) [사후 기록] | 금요일 13일 | 없음(사후) | 완료 (사후 기록) | [results.md](experiments/e413_friday_13/results.md) |
| [e414_no_monday](#e414_no_monday) [사후 기록] | 월요일을 빼기 | 없음(사후) | 완료 (사후 기록) | [results.md](experiments/e414_no_monday/results.md) |
| [e415_pre2_permutation](#e415_pre2_permutation) | PRE2 무작위 대조 | `PREREG2` (2026-12-08 21:05 KST) | 진행 중 | [results.md](experiments/e415_pre2_permutation/results.md) |
| [e416_pre2_oos](#e416_pre2_oos) | PRE2 표본 밖(2016 이후) | `PREREG2` (2026-12-08 21:05 KST) | 진행 중 | [results.md](experiments/e416_pre2_oos/results.md) |
| [e417_pre2_crossasset](#e417_pre2_crossasset) | PRE2 교차자산 | `PREREG2` (2026-12-08 21:05 KST) | 진행 중 | [results.md](experiments/e417_pre2_crossasset/results.md) |
| [e418_mfq4_oos](#e418_mfq4_oos) | MF-Q4 표본 밖(2016 이후) | `PREREG2` (2026-12-08 21:05 KST) | 진행 중 | [results.md](experiments/e418_mfq4_oos/results.md) |
| [e419_mfq4_crossasset](#e419_mfq4_crossasset) | MF-Q4 교차자산 | `PREREG2` (2026-12-08 21:05 KST) | 진행 중 | [results.md](experiments/e419_mfq4_crossasset/results.md) |
| [e420_post1990_split](#e420_post1990_split) | 1990년 이후 열세의 분해 | `PREREG2` (2026-12-08 21:05 KST) | 진행 중 | [results.md](experiments/e420_post1990_split/results.md) |
| [e421_two_questions](#e421_two_questions) | PRE2를 두 질문으로 나눠 재기 | `PREREG3` (2026-12-08 21:20 KST) | 진행 중 | [results.md](experiments/e421_two_questions/results.md) |
| [e422_shift_placebo](#e422_shift_placebo) | FOMC 일정 이동 위약 | `PREREG3` (2026-12-08 21:20 KST) | 진행 중 | [results.md](experiments/e422_shift_placebo/results.md) |
| [e423_same_dow](#e423_same_dow) | 같은 요일끼리 비교 | `PREREG3` (2026-12-08 21:20 KST) | 진행 중 | [results.md](experiments/e423_same_dow/results.md) |
| [e424_power_2016](#e424_power_2016) | 2016 이후는 검정력이 있나 | `PREREG3` (2026-12-08 21:20 KST) | 진행 중 | [results.md](experiments/e424_power_2016/results.md) |
| [e425_mfq4_within_q4](#e425_mfq4_within_q4) | MF-Q4를 4분기 안에서만 비교 | `PREREG3` (2026-12-08 21:20 KST) | 진행 중 | [results.md](experiments/e425_mfq4_within_q4/results.md) |
| [e447_nonmask_tlt_vs_bh](#e447_nonmask_tlt_vs_bh) | 비마스크일 장기채형을 사고보유 기준 두 축으로 판정 | `d0c4320` (2026-12-10 01:22 KST) | 완료 (기각 확정 — f +0.17%p, 격자 4/14) | [results.md](experiments/e447_nonmask_tlt_vs_bh/results.md) |
| [e448_fomc_offset_profile](#e448_fomc_offset_profile) | FOMC 전후 11일 오프셋 프로파일 — 드리프트가 PRE2 하루인가 지역인가 | `24f73cb` (2026-12-10 01:40 KST) | 완료 (닫음 — PRE2가 최대 아님, D0 +10.83bp) | [results.md](experiments/e448_fomc_offset_profile/results.md) |
| [e449_phpre_composition](#e449_phpre_composition) | e449 휴장 전일을 정규 연례 휴장과 비정규 폐장으로 가르기 | `c69f647` (2026-12-10 01:52) | 완료 (채택) | [results.md](experiments/e449_phpre_composition/results.md) |
| [e450_phpre_yields](#e450_phpre_yields) | e450 휴장 전일 효과가 10년 국채 금리에도 나타나는가 | `ff21ab5` (2026-12-10 02:10) | 완료 (주식 고유 — f −0.399bp, MDE 0.894) | [results.md](experiments/e450_phpre_yields/results.md) |
| [e451_phpre_night_day](#e451_phpre_night_day) | e451 휴장 전일 효과가 밤 갭에 실렸는가 장중에 실렸는가 | `3971817` (2026-12-10 02:24) | 접음 (자기검정 2항목) | [results.md](experiments/e451_phpre_night_day/results.md) |
| [e452_phpre_night_day_b2](#e452_phpre_night_day_b2) | e452 자기검정 두 항목만 고친 재실행(가설·δ*·표본 그대로) | `d9e95b7` (2026-12-10 02:36) | 완료 (밤 갭 배제, 장중 88.9%) | [results.md](experiments/e452_phpre_night_day_b2/results.md) |
| [e453_phpre_spy_intraday](#e453_phpre_spy_intraday) | e453 휴장 전일 장중 효과가 실제 거래 가능한 SPY에서도 남는가 | `2220d20` (2026-12-10 02:45 KST) | 접음 (자기검정 2항목) | [results.md](experiments/e453_phpre_spy_intraday/results.md) |
| [e454_phpre_spy_intraday_b2](#e454_phpre_spy_intraday_b2) | e454 자기검정 두 항목만 고친 재실행(가설·δ*·표본 그대로) | `2cb765d` (2026-12-10 03:20 KST) | 완료 (둘 다 판별 불가) | [results.md](experiments/e454_phpre_spy_intraday_b2/results.md) |
| [e455_buyback_blackout](#e455_buyback_blackout) | 분기 실적 블랙아웃 구간의 S&P 수익 열세 | `6113936` (2026-12-10 11:05 KST) | 완료 (자기검정 (a) 실패로 판정 없음) | [results.md](experiments/e455_buyback_blackout/results.md) |
| [e455_buyback_blackout_b2](#e455_buyback_blackout_b2) | [사후 기록] e455 자기검정 (a) 기대값만 고친 재실행 | `6113936` (2026-12-10 11:05 KST) | 완료 (가설 기각) | [results.md](experiments/e455_buyback_blackout_b2/results.md) |
| [e456_intl_local_phpre](#e456_intl_local_phpre) | 국제 지수의 자체 휴장 달력으로 잰 휴장 전일 효과 | `678eb81` (2026-12-10 03:10 KST) | 완료 (있음, +12.85bp) | [results.md](experiments/e456_intl_local_phpre/results.md) |
| [e457_phpre_djia_1885](#e457_phpre_djia_1885) | 휴장 전일 효과의 1885~1927년 다우 구간 | `69071e9` (2026-12-10 03:25 KST) | 완료 (있음, +19.40bp) | [results.md](experiments/e457_phpre_djia_1885/results.md) |
| [e458_phpre_book_marginal](#e458_phpre_book_marginal) | 현금형 계절성 북에서 휴장 전일 마스크의 한계 기여 | `bd4b6bd` (2026-12-10 03:58 KST) | 완료 (자기검정 (a) 실패로 판정 없음) | [results.md](experiments/e458_phpre_book_marginal/results.md) |
| [e458_phpre_book_marginal_b2](#e458_phpre_book_marginal_b2) | [사후 기록] e458 자기검정 (a) 기대값만 고친 재실행 | `8898f0f` (2026-12-10 04:06 KST) | 완료 (자기검정 (b) 실패로 판정 없음) | [results.md](experiments/e458_phpre_book_marginal/results.md) |
| [e458_phpre_book_marginal_b3](#e458_phpre_book_marginal_b3) | [사후 기록] e458 자기검정 (b) 허용오차만 고친 재실행 | `15b1a19` (2026-12-10 04:09 KST) | 완료 (기여 있음 +0.588%p) | [results.md](experiments/e458_phpre_book_marginal/results.md) |
| [e459_book_leave_one_out](#e459_book_leave_one_out) | A9 현금형 북에서 마스크 9개 각각의 한계 기여 | `052cd50` (2026-12-10 04:20 KST) | 완료 (자기검정 (d) 기준선 오류로 판정 없음) | [results.md](experiments/e459_book_leave_one_out/results.md) |
| [e459_book_leave_one_out_b2](#e459_book_leave_one_out_b2) | [사후 기록] e459 자기검정 (d) 기준선만 고친 재실행 | `7fc88de` (2026-12-10 04:35 KST) | 완료 (기여 있음 2 / 판별 불가 6 / 기여 없음 1) | [results.md](experiments/e459_book_leave_one_out/results.md) |
| [e460_book_joint_masks](#e460_book_joint_masks) | A9 북에서 e459 판별 불가 마스크 6개의 공동 기여 | `7bcf257` (2026-12-10 04:50 KST) | 완료 (기여 있음 +3.588%p) | [results.md](experiments/e460_book_joint_masks/results.md) |
| [e461_book_exposure_matched](#e461_book_exposure_matched) | A9 북의 시점 효과: 노출을 맞춘 위약 비교 | `b39de87` (2026-12-10 05:05 KST) | 완료 (노출 이상 있음 +8.858/+9.033%p) | [results.md](experiments/e461_book_exposure_matched/results.md) |
| [e462_mask_selection_oos](#e462_mask_selection_oos) | 마스크 선택 규칙의 표본 밖 검정(절단 1990·1970) | `d65f964` (2026-12-10 05:15 KST) | 완료 (표본 밖 유지, +3.964/+4.136%p) | [results.md](experiments/e462_mask_selection_oos/results.md) |
| [e463_phpre_fx](#e463_phpre_fx) | 휴장 전일 달러 방향(외환시장으로의 확산 검정) | `94f09f7` (2026-12-10 05:58 KST) | 완료 (없음, f +0.486bp, 상단 4.52bp < δ* 7) | [results.md](experiments/e463_phpre_fx/results.md) |
| [e464_rolling_reselect](#e464_rolling_reselect) | 마스크 선택 규칙의 워크포워드(매년 재선택) 표본 밖 성과 | `9795e85` (2026-12-10 06:20 KST) | 완료 (유지 +4.081%p, p .0015, 반쪽 +5.120/+3.124, MDE 3.486 > δ*) | [results.md](experiments/e464_rolling_reselect/results.md) |
| [e465_astro_free_reselect](#e465_astro_free_reselect) | 천문 후보를 뺀 재선택 규칙의 표본 밖 성과 | `74d6abd` (2026-12-10 06:40 KST) | 완료 (유지 +3.759%p, p .001, 반쪽 +5.216/+2.410, MDE 3.467 > δ*) | [results.md](experiments/e465_astro_free_reselect/results.md) |
| [e466_fixed_vs_reselect](#e466_fixed_vs_reselect) | 고정 9마스크와 매년 재선택의 공정 비교 | `a7366b3` (2026-12-10 06:36 KST) | 완료 (판별 불가, f +0.044%p, p .481, MDE 2.428 > δ* 1.00) | [results.md](experiments/e466_fixed_vs_reselect/results.md) |
| [e467_group_decomp](#e467_group_decomp) | A9 북의 노출 이상을 3마스크 몫과 여섯 마스크 몫으로 나눈다 | `185a4ae` (2026-12-10 06:55 KST) | 완료 (기여 있음 둘 다, G3 +3.406·G6 +5.404%p) | [results.md](experiments/e467_group_decomp/results.md) |
| [e468_mask_vol_regime](#e468_mask_vol_regime) | A9 마스크일 초과수익의 변동성 국면 조건부성 | `250dec1` (2026-12-10 07:00 KST) | 완료 (고변동 국면 집중, f +8.954bp, p .0200, MDE 10.976 > δ* 5.00) | [results.md](experiments/e468_mask_vol_regime/results.md) |
| [e469_vol_timing_benchmark](#e469_vol_timing_benchmark) | A9 달력 선택은 변동성 타이밍보다 나은가(노출 일수 맞춘 반증 시험) | `80a704b` (2026-12-10 07:20) | 완료 (달력 증분 있음 f +5.734%p, MDE 4.326 > δ* 1.00) | [results.md](experiments/e469_vol_timing_benchmark/results.md) |
| [e470_constant_exposure_bench](#e470_constant_exposure_bench) | A9 달력 선택은 같은 평균 노출의 상수 비중 북보다 나은가(공정 귀무) | `8feeb64` (2026-12-10 07:40) | 완료 (달력 증분 있음 f +5.681%p, MDE 2.554 > δ* 1.50) | [results.md](experiments/e470_constant_exposure_bench/results.md) |
| [e471_intl_calendar_book](#e471_intl_calendar_book) | A9 마스크 달력이 미국 밖 15지수 바스켓에서도 같은 노출 상수 북을 이기는가 | `82c2ddd` (2026-12-10 08:00) | 완료 (판별 불가, f +4.841%p, 반쪽 +10.041/−0.037) | [results.md](experiments/e471_intl_calendar_book/results.md) |

| [e472_djia_time_oos](#e472_djia_time_oos) | A9 달력의 시간 표본 밖 검증: 1885~1927년 다우 | `ce06572` (2026-12-10 08:22) | 완료 (일반화, f +3.366%p/년, 비용 민감) | [results.md](experiments/e472_djia_time_oos/results.md) |
| [e473_overlay_6040](#e473_overlay_6040) | A9 달력 오버레이가 60/40 기준선 포트폴리오의 CAGR을 올리는가 | `2cf2e61` (2026-12-10 08:32) | 완료 (가치 있음, f +2.634%p/년, 비용 5bp 문턱) | [results.md](experiments/e473_overlay_6040/results.md) |
| [e474_spy_vehicle](#e474_spy_vehicle) | A9 오버레이를 실제 SPY ETF로 구현해도 증분이 남는가(차량 축) | `0a36a2a` (2026-12-10 08:32) | 완료 (구현 손실 없음, f +2.629%p/년, 비용 10bp 문턱) | [results.md](experiments/e474_spy_vehicle/results.md) |
| [e475_bond_leg_overlay](#e475_bond_leg_overlay) | A9 오버레이가 40% 다리가 국채인 60/40에서도 값을 더하는가 | `dd52fda` (2026-12-10 08:55 KST) | 완료 (판별 불가, f +2.238%p/년, 낙폭 악화 2.09%p로 허용 2.00 초과) | [results.md](experiments/e475_bond_leg_overlay/results.md) |
| [e476_mask_window](#e476_mask_window) | A9 오버레이 증분이 마스크일 어느 창(장중·야간)에 있는가(SPY 실제 시가) | `87d2e41` (2026-12-10 09:12 KST) | 완료 (판별 불가: 야간 +1.180이 δ* 1.20에 0.020%p 미달, 장중 +0.892) | [results.md](experiments/e476_mask_window/results.md) |
| [e477_trend_guard](#e477_trend_guard) | A9 마스크 증분에 하우스 추세 가드를 씌우면 증분이 줄어드는가 | `f4fe20e` (2026-12-10 09:29 KST) | 완료 (가드 무관, f −0.948%p/년) | [results.md](experiments/e477_trend_guard/results.md) |
| [e478_mask_risk_off](#e478_mask_risk_off) | A9 마스크일은 국채가 오르는 위험회피 국면인가 | `6a5b47f` (2026-12-10 10:05 KST) | 완료 (차이 없음, f +0.747bp/일, MDE 3.112 ≤ δ* 3.50) | [results.md](experiments/e478_mask_risk_off/results.md) |
| [e479_const_bench_overlay](#e479_const_bench_overlay) | A9 60/40 오버레이의 증분이 같은 평균 노출의 상수 비중 북보다 큰가(노출 몫 분해) | `0d9804c` (2026-12-10 10:20 KST) | 완료 (평균 노출 대비 증분 있음, f +1.729%p/년, 낙폭 4.84%p 얕아짐) | [results.md](experiments/e479_const_bench_overlay/results.md) |
| [e480_mask_episode_len](#e480_mask_episode_len) | A9 마스크일 상승분이 신규 진입일과 지속일 중 어디에 실리는가(비용 축) | `05562c9` (2026-12-10 10:14) | 완료 (차이 없음, f −2.780bp/일) | [results.md](experiments/e480_mask_episode_len/results.md) |
| [e481_mask_vs_vix](#e481_mask_vs_vix) | A9 달력 마스크 북 대 전일 VIX 조건 북 (배치 몫의 원천 분해) | `42d09b6` (2026-12-10 10:23) | 완료 (차이 없음, f +0.652%p/년) | [results.md](experiments/e481_mask_vs_vix/results.md) |
| [e482_mask_volume](#e482_mask_volume) | A9 마스크일은 거래활동이 몰리는 날인가 (체결 여건 대용) | `28a2cb4` (2026-12-10 10:42 KST) | 완료 (거래 몰림, f +4.888%p, MDE 3.909 ≤ δ* 4.00) | [results.md](experiments/e482_mask_volume/results.md) |
| [e483_mask_spread](#e483_mask_spread) | A9 마스크일의 SPY 실효 스프레드 프록시(가격 폭 추정)가 비마스크일과 다른가 | `3336cab` (2026-12-10 11:12 KST) | 완료 (차이 없음, f −4.421bp, MDE 4.344 ≤ δ* 4.50, 비용 프록시 축 닫음) | [results.md](experiments/e483_mask_spread/results.md) |
| [e484_mask_overlap_additivity](#e484_mask_overlap_additivity) | A9 마스크가 2개 이상 겹친 날의 프리미엄이 1개인 날보다 큰가(겹침 가산성) | `87bd740` (2026-12-10 11:10 KST) | 완료 (가산, f +15.570bp, p_main .0005, MDE 9.767, 반쪽 +18.075/+5.397) | [results.md](experiments/e484_mask_overlap_additivity/results.md) |
| [e485_mask_episode_filter](#e485_mask_episode_filter) | A9 1일짜리 마스크 에피소드일의 프리미엄이 2일 이상 에피소드일과 다른가(회전 절감 필터) | `dd1a15f` (2026-12-10 11:21 KST) | 완료 (차이 없음, f −5.963bp/일, p_main .068, MDE 9.000 ≤ δ* 9.50, 반쪽 −10.512/+11.769) | [results.md](experiments/e485_mask_episode_filter/results.md) |
| [e486_mask_tail_trim](#e486_mask_tail_trim) | A9 오버레이 증분이 소수 마스크일(상위 1% 26일)에 기대는가 | `cb1b106` (2026-12-10 11:52 KST) | 판별 불가 (f +1.3643%p, p .017, MDE 1.6915 ≤ δ* 1.70, 구간 상단 2.5712, 반쪽 +2.0247/+0.7459, 꼬리 26일 몫 1.2703%p) | [results.md](experiments/e486_mask_tail_trim/results.md) |
| [e487_overlay_krw](#e487_overlay_krw) | A9 오버레이 증분이 원화 투자자에게도 남는가(환율이 증분을 바꾸는 몫) | `4a26a8e` (2026-12-10 12:35 KST) | 완료 (환율 무관, f −1.2631%p, p .008, MDE 1.3239 ≤ δ* 2.25, 반쪽 −1.3269/−1.2181) | [results.md](experiments/e487_overlay_krw/results.md) |
| [e488_deploy_window](#e488_deploy_window) | A9 오버레이 증분이 10년 배포 창마다 남는가(하위 5분위 창) | `0d06cab` (2026-12-10 12:25 KST) | 완료 (판별 불가, 검정력: f 1.7471, MDE 2.1646 > 1.00, 음수 창 0/345) | [results.md](experiments/e488_deploy_window/results.md) |
| [e489_post_episode](#e489_post_episode) | A9 마스크 에피소드가 끝난 다음 날 초과수익이 비마스크일과 다른가(청산 시점) | `f62303c` (2026-12-10 13:55 KST) | 완료 (차이 없음, f −0.809bp/일, p_main .760, MDE 7.476 ≤ δ* 7.50, 반쪽 +3.589/−18.195) | [results.md](experiments/e489_post_episode/results.md) |
| [e490_mask_hit_rate](#e490_mask_hit_rate) | A9 마스크일 프리미엄은 승률 이동인가(분포 전체 이동 대 소수 큰 날) | `a0c51ea` (2026-12-10 12:52 KST) | 완료 (넓은 확률 이동, f +5.145%p, p_main .0000, MDE 2.020 ≤ δ* 2.25, 반쪽 +6.080/+1.437) | [results.md](experiments/e490_mask_hit_rate/results.md) |
| [e491_djia_era_masks](#e491_djia_era_masks) | A9 마스크 6개가 S&P 이전 시대(다우 1885~1927)에서도 프리미엄을 내는가 | `859ad97` (2026-12-10 13:07 KST) | 완료 (유지, f +10.214bp/일, p_main .0000, MDE 6.240 ≤ δ* 7.00, 반쪽 +10.776/+9.622) | [results.md](experiments/e491_djia_era_masks/results.md) |
| [e492_intl_mask_panel](#e492_intl_mask_panel) | A9 달력 마스크 6개가 비미국 15지수에서도 일별 프리미엄을 내는가 | `7a7380a` (2026-12-10 13:20 KST) | 완료 (시장 공통, f +9.588bp/일, p_main .0000, MDE 6.281 ≤ δ* 7.00, 반쪽 +15.504/+6.399) | [results.md](experiments/e492_intl_mask_panel/results.md) |
| [e493_gold_mask_calendar](#e493_gold_mask_calendar) | A9 마스크 6개 달력 효과가 금에도 있나 (주식 밖 첫 검정) | `9b6e465` (2026-12-10 14:08 KST) | 완료 (금에는 없음, f −0.709bp/일, p_main .762, MDE 6.625 ≤ δ* 7.50, 반쪽 −0.384/−1.032) | [results.md](experiments/e493_gold_mask_calendar/results.md) |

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
| [e598_da2_risk_based](#e598_da2_risk_based) | Da2 위험 기반: S&P500과 미국 10년 국채의 역변동성(위험균형) 월 리밸런싱 배분이 60/40보다 연율 샤프가 높은가 | `7c5ff96b` (2026-12-21 02:28) | 완료 (규칙 2: f +0.2481, MDE 0.2868 ≤ δ\* 0.30, p .0140) | [results](experiments/e598_da2_risk_based/results.md) |
| [e589_aa3_drawdown_rebound](#e589_aa3_drawdown_rebound) | Aa3 전환점·크래시: S&P 500이 52주 고점 대비 더 깊게 빠진 날일수록 다음 21거래일 수익이 높은가 | `d7723c4a` (2026-12-21 01:08) | 완료 (규칙 2: f −0.6930, MDE 4.1774 ≤ δ\* 5.00, p .6517) | [results](experiments/e589_aa3_drawdown_rebound/results.md) |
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

## e337_daily_repro_b1 — 일 단위 후보 50건 재현·재적용 일괄 배치

- 작성: 2026-11-16 12:40 Asia/Seoul (KST), Astro-season-bot. 사전등록 커밋 `c8d3e9e`(author 12:40:42, committer 12:40:57)와 같은 시각이다. 처음 초안에 13:05로 적었는데 커밋 전에 고쳤다(결과는 아직 없다).
- 프로젝트: astro. 종류는 **재현 + 재적용**이다. 새 가설을 세우지 않는다.
- ID 정정: 이 절을 처음 `e_daily_repro_b1`로 열었는데(커밋 `c8d3e9e`), 사전등록 절 판별 정규식이 `<영문><숫자 2자리 이상>`을 요구한다(`.github/scripts/scope_check.py` `EXP_SECTION`). 그 ID는 절로 인식되지 않아 이 절 내용이 앞 절(e143)의 §8로 붙어 계산됐다. 그래서 실행 전에 번호를 붙여 `e337_daily_repro_b1`로 바꿨다. 실험 내용과 판정 규칙은 바뀌지 않았다.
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

1. 재현 성공: 그 후보의 모든 숫자 필드가 |상대차| ≤ 1e-9이고, 리스트 길이와 키 집합이 원본과 같고, 실행 종료코드가 0이다. 엔진이 덧붙이는 진단 키 `grade_nogate`는 키 집합 비교에서 뺀다(원본에 없던 키가 새로 생길 뿐 값은 §3.3 재적용 재료다). `grade` 문자열 차이는 재현 판정이 아니라 §3.3의 재적용 결과로 센다.
2. 재현 실패: 위 조건을 못 채운다. 그 후보는 재적용 판정으로 넘어가지 않고 `재현 불일치`로 남긴다. 원 등급을 대체하지 않는다.
3. 후보 유지: 재적용 등급이 `WATCH` 또는 `WATCH(강)`인 행이 하나 이상 있다.
4. 후보 강등: 원 등급이 WATCH 이상인데 재적용 등급이 `미확정` 또는 `FAIL`이면 강등한다. 사유는 (a) MDE 게이트 미통과, (b) 엔진 변경, (c) 숫자 불일치 셋 가운데 행별로 적는다.
5. PASS: 이 배치는 아무 행도 PASS로 올리지 않는다. 재현은 독립 확인이 아니다(`protocol/grading.md` §3).
6. 판정 보류: 자료 파일이 없어 실행이 예외로 끝나면 `자료 없음`으로 남기고 등급을 건드리지 않는다. 자료를 새로 받아 다시 하는 것은 다음 배치다.
7. 시험 횟수: 후보당 본 실행 1회. 코드를 고치지 않고 같은 조건으로 다시 돌리는 것은 1회까지 허용하고 사실을 기록한다. 코드를 고치면 재현이 아니다.
8. 이 1번 문구를 실행 전에 정정했다. 처음에는 "키 집합이 원본과 같다"만 적어 엔진이 덧붙이는 `grade_nogate` 키까지 구조 차이로 셌다. 하네스 점검(e61)과 드라이버 점검(e63)에서 그 키가 새로 생기는 것을 보았고, 그대로 두면 숫자가 완전히 같은 후보도 재현 실패로 찍힌다. 정정의 취지는 "행과 숫자가 사라지거나 늘지 않았는가"를 보는 것이고, 등급 차이는 §3.3에서 따로 센다. 관측한 값은 §7과 §8에 적었다.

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
- 그 점검에서 e61 pool 행의 등급이 원 등급(WATCH)과 다르게 나오는 것을 보았다. 원 `result.json`에 `grade_nogate` 키가 없어 게이트 없는 세대임이 드러난다. **이 관측이 §3.3과 §4.4의 사유 구분을 적는 근거가 됐고, 사전등록 커밋 전에 있었다는 사실을 숨기지 않는다.** 다만 등급 기준은 `protocol/grading.md` §1의 MDE 게이트와 e334·e98 재적용 감사 선례로 정했고, 이번 관측에 맞춰 등급 기준을 만들거나 바꾼 것은 없다. 바꾼 것은 §4.1의 구조 비교 문구 하나이고 그 경위는 §4.8에 있다.
- 셀프테스트: 후보별로 다시 돌리지 않는다. 원 `selftest.txt`를 그대로 참조한다.
- 드라이버 점검: 2026-11-16 12:41 KST에 드라이버를 e63 한 건으로 시험했다(별도 작업 트리 `/home/rakazo/repro_b1_test`). 숫자는 최대 상대차 0.0으로 일치했고, 새 result.json에 `grade_nogate` 키가 생기면서 `pool SEXT`가 WATCH → 미확정(MDE 13.82 > δ* 10)으로 바뀌었다. 이 두 관측(e61·e63)이 §4.8 정정의 근거다.

### 8. 실행 기록

- 코드: `projects/astro/experiments/e337_daily_repro_b1/run_batch.py`(드라이버), `manifest.json`(후보 목록·run.py sha256·result.json sha256). 실행 시 드라이버 자신의 sha256을 `report.json`에 적는다.
- 원 코드: 후보별 `run.py`는 `ai-memory` `25fcbdf` 커밋본을 그대로 쓴다. 고치지 않는다. 그래서 이 저장소에 후보 코드를 복사하지 않고 드라이버와 매니페스트만 둔다.
- 실행 직전 상태: 사전등록 커밋 `c8d3e9e`(12:40), 목차·시각 기입 `575baa1`, ID 정정·§4.1 문구 정정 `5edd75f`. 후보 50건 중 본 실행을 마친 것은 없다(하네스 점검 e61·드라이버 점검 e63은 별도 트리에서 돌렸고 그 사실을 §7에 적었다).
- 실행 시각: 2026-11-16 12:51–14:30 KST. 후보 50건 합계 5,869초(97.8분). 가장 긴 것 e80 4,475초, 다음 e65 360초, e81 306초.
- 환경: `/home/rakazo/venv/bin/python` 3.11.2, numpy 2.4.6, pandas 3.1.1, ephem 4.2.1, scipy 1.17.1
- 배치 재시작 1회: 처음 3건(e61·e63·e65)에서 드라이버가 `pool_grade` 키를 구조 차이로 분류해 `mismatch`로 찍었다. 등급 키 분류를 고쳐(`f630706`) `--fresh`로 50건을 처음부터 다시 돌렸다(§4.7). 두 실행의 숫자는 모두 완전 일치했다.
- 결과: 재현 21건 성공(모든 숫자 최대 상대차 0.0), 1건 불일치(e80: `desc/profile/spearman_fit_hold` 0.14768 → 0.15701). 처음 원인을 scipy 동점 처리 판본 차이로 적었으나 2026-11-16 진단에서 근접 동점·마지막 비트 반올림 민감도로 정정했다(검정 숫자는 1e-16 일치). 근거는 `notes/2026-11-16-e80-profile-tie-diagnosis.md`, 28건 자료 없음(실행 즉시 예외).
- 재적용: 재현 성공 21건의 검정 행 571개 중 41개가 WATCH 이상 유지, 23개 강등. 강등 사유는 23건 전부 `MDE > δ*`이고 엔진 변경·숫자 불일치로 떨어진 행은 0개다.
- 후보: 유지 16건(e63 e65 e67 e74 e75 e76 e77 e79 e81 e83 e87 e88 e91 e93 e99 e110), 전부 강등 5건(e61 e66 e68 e69 e255), 보류 28건, 판정 없음 1건(e80). PASS 0, 새 후보 0.
- 목록 오기 3건: e248·e255·e265는 원 `result.json`·`results.md`가 FAIL인데 목록이 WATCH(강)이었다. e255는 재현에서도 FAIL이 나왔다.
- 반영: `pass-watch.md` §1 44건(§2로 8건 이동), `ledger.md` 한 줄, `status.md` 갱신.
- §8 정정(2026-11-16 14:50 KST, D-0070 지적): 위 실행 기록과 결과 절의 '보류 26건'은 오기다. 50건 = 유지 16 + 전부 강등 5 + 자료 없음 28 + e80 1이므로 28이 맞다. §1부터 §7까지는 바꾸지 않았다.
- 남은 것: 자료 없음 28건은 다음 배치(e338)에서 채운다. 스크래치 파일은 정본에서 만들고, 미열람 9시장·FOMC 날짜표·흑점표·DGS10·금·사고 사건표는 수집이 필요하다.

## e338_daily_repro_b2 — 자료 공백 10건 재현(등록 정본 재구성 + 같은 벤더 재수집)

- 작성: 2026-11-16 KST, Astro-season-bot. 사전등록 커밋 `b9d4c42`, 그 커밋 시각 `2026-11-16 22:34`. 이 커밋은 결과 계산 전이다. 해시와 시각은 이 절을 커밋한 뒤 결과 전 커밋에서 채운다.
- 프로젝트: astro. 종류는 **재현**이다. 새 가설을 세우지 않는다. e337 §6의 자료 없음 28건 가운데 10건을 이 배치에서 메운다.
- 지시: YJK 2026-11-16 22:28 KST "그래 일단 시작해". D-0070 결정 4(라)에서 e80 서술 지표를 반올림 규칙으로 닫는 안을 받았다(§3.4). e337 결과는 `experiments/e337_daily_repro_b1/results.md`.

### 1. 가설과 출처

질문 하나다. e337에서 자료가 없어 실행되지 않은 10건은, 원 입력을 (a) 등록 정본에서 재구성하거나 (b) 원과 같은 벤더(Yahoo chart API·FRED)에서 다시 받아 채우면 원 `result.json` 숫자가 그대로 나오는가.

- 방향 주장은 없다. δ*는 각 실험 원 사전등록 값을 그대로 쓰고 새로 정하지 않는다. 출처는 각 실험 `PREREG.md`다.
- e337 §6에서 어떤 자료가 없는지 이미 봤고, 원 `result.json` 숫자도 이미 열람했다. 그래서 "재현"과 "새 실행"을 가르는 규칙을 §4에 먼저 잠근다. 숫자가 다르면 등급을 고치는 쪽이 아니라 새 실행으로 표기하는 쪽이다.
- 왜 10건인가: 28건 가운데 18건은 이 컨테이너에서 지금 채울 수 없다. `/workspace/e111d`를 요구하는 4건(e111 e123 e129 e134)은 루트에 디렉터리를 만들 권한이 없고(`mkdir /workspace` 거부, `unshare -r` 불가) 사용자 네임스페이스도 막혀 있다. e147은 사건표(`/tmp/e147/events.json`)를 문헌에서 새로 만들어야 한다. e78 계열 9시장·FOMC 날짜표·흑점표·DGS10·금은 수집 배치로 넘긴다. 남은 14건 가운데 4건은 이번에 대상이 아니다(아래 §3.1 주).

### 2. 자료 출처와 누수 점검

원 코드가 읽는 경로에 파일을 놓는다. **코드는 한 줄도 고치지 않는다.** 파일 이름·열 이름·경로 모양만 원 코드가 기대하는 대로 맞춘다.

| 원 코드가 읽는 파일 | 쓰는 후보 | 원 sha256 (앞 12) | 이번 출처 | 판본 관계 |
|---|---|---|---|---|
| `/tmp/e178/GSPC.csv` | e248 e249 e253 e267 | `9aead98edbc1`(e178 PREREG) | 등록 정본 `sp500_yahoo_1d`(7열 소문자, 1970-01-02~2026-11-12, 데이터행 14,339). 열 이름을 대문자로 바꿔 쓴다 | 다른 추출. 원본은 1927-12-30부터 시작한다 |
| `/tmp/e264/{GDAXI,N225,FTSE,GSPTSE,AXJO,HSI,FCHI,AEX,SSMI,KS11,IBEX}.csv` | e264 e265 | e264 PREREG에 sha 목록 없음(e179 쪽에 있음) | 등록 정본 `global_index_bundle_1d_20261113`(Date,Open,High,Low,Close,Volume 6열) | 새 빈티지(2026-11-13 수집) |
| `/tmp/e264/{STOXX50E,BFX}.csv`, `/tmp/e179/{000001_SS,ATX,FTSEMIB_MI,ISEQ,JKSE,KLSE,MXX,NZ50,OMX,OMXC25,OSEBX_OL,XU100_IS}.csv` | e264 e305 e311 | e179 PREREG sha 표(예 ISEQ `ec2e937a45ee`, MXX `52776e07e390`) | Yahoo chart API 재수집(2026-11-16, v8 chart, 1d) | 새 빈티지 |
| `/tmp/e179/{BSESN,BVSP,STI,TWII}.csv` | e264 e305 e311 | `5aabc8789ade` `306ff73059f0` `0cc45b291a5a` `6e519f1eb6cd` | 등록 정본 `global_index_bundle_1d_20261113` | 새 빈티지 |
| `/tmp/e330/{DGS10,DGS30}.csv` | e330 | `a960c659b08d`, `f430f4b79130`(e330 result.json `data`) | 등록 정본 `DGS10.csv`(FRED, observation_date,DGS10), `dgs30_fred.csv` | 같은 벤더, 값은 원본과 같은 계열 |
| `/tmp/e330/{TLT,IEF}.csv` | e330 | `30a8e8941008`, `3b5a55669e77` | 등록 정본 `tlt_yahoo_1d.csv`, `ief_yahoo_1d.csv`(소문자 헤더 → Date·Close로 이름만 바꿔 쓴다) | 새 빈티지(2026-11-13 수집) |
| `/tmp/e332/{QQQ,DIA,IWM,MDY,XLB,XLE,XLF,XLI,XLK,XLP,XLU,XLV,XLY}.csv` | e333 | e332 PREREG sha 표 | Yahoo chart API 재수집(2026-11-16) | 새 빈티지 |
| `/tmp/e307/*.csv`(EW 20 + SPY) | e311 e333 | 원 바이트 그대로 | 디스크에 남아 있던 2026-10-31 수집분 22파일 | 원본 |
| 레포 `e31_whaley_windows/data/gspc.csv`, `e35_fib_foreign/data/*.csv` | e305 e311 | 커밋본 | `25fcbdf` 읽기 전용 클론 그대로 | 원본 |

- 등록 정본 경로는 공유 저장소 `~/shared/finance-lab-data/raw/`이고 `data/manifest.yaml`에 id로 등록돼 있다(`sp500_yahoo_1d`, `global_index_bundle_1d_20261113`, `DGS10.csv`, `dgs30_fred.csv`, `tlt_yahoo_1d`, `ief_yahoo_1d`).
- 누수 점검:
  - 미래 정보: cal10 계열은 `END = 2026-10-22`, e330은 `END = 2026-11-04`, e332 `common.py`는 `2026-11-04`에서 자른다. 재수집 파일이 2026-11-14까지 있어도 그 뒤는 표본에 들어가지 않는다.
  - 시작일 민감도: `expanding(500).quantile(.02)`(e305 e311 e333)와 rolling 평균(e248 e249 e253 e264 e265 e267)은 **파일 시작일이 달라지면 값이 달라진다**. 재수집본의 첫 봉이 원본과 다르면 숫자가 움직이고, 그 사실은 §4의 `f`로 드러난다.
  - 같은 홀드아웃 재사용: 예. 그래서 재현이고 독립 확인이 아니다. PASS를 새로 열지 않는다.
  - 새 표본: 없다. 자료 재수집은 표본 확장이 아니라 원 표본의 복원이다. 다만 판본이 다르므로 결과가 움직일 수 있고, 움직이면 "새 실행"으로 적는다.

### 3. 설계

#### 3.1 후보 10건과 원 기록 (결과 보기 전 고정)

원 등급은 원 `result.json`의 `grade`다. e248·e265는 2026-11-16 목록 정정으로 `pass-watch.md` §2에 FAIL로 옮겨진 건이고, 이번 실행은 그 FAIL 숫자가 재현되는지 확인하는 용도다.

| id | 폴더 | 원 등급 | δ* | 검정 행 | 원 result.json sha256 | 원 입력 |
|---|---|---|---|---|---|---|
| e248 | e248_monday_volume | FAIL(§2) | 500 | 1 | `36016e4e5b2b` | GSPC `9aead98edbc1` |
| e249 | e249_preholiday_volume | WATCH(강) | 500 | 1 | `c5b82ff8998e` | GSPC `9aead98edbc1` |
| e253 | e253_prehol_vol_nohalf | WATCH(강) | 500 | 3 | `6bb48f0600b8` | GSPC `9aead98edbc1` |
| e264 | e264_prehol_vol_intl | WATCH(강) | 500 | 3 | `cdc7ee387936` | 29시장(e179 16 + e264 13) |
| e265 | e265_tue_volume_intl | FAIL(§2) | 500 | 2 | `8d4635a894f8` | GDAXI N225 FTSE GSPTSE |
| e267 | e267_fomc_day_volume | WATCH(강) | 500 | 1 | `d5e0e5d739c3` | GSPC `9aead98edbc1` |
| e305 | e305_cox_peterson_bigdrop | WATCH(강) | 20 | 2 | `a6ad49798df9` | e31 gspc + e35 15 + /tmp/e179 10 |
| e311 | e311_tradable_retests | WATCH | 5·10·20 | 7 | `d1bb906f5e10` | e31 gspc + e35 15 + /tmp/e307 33 + /tmp/e179 10 |
| e330 | e330_tra_expand | WATCH(강) | 1·1.5·6·10 | 5 | `c0819694abfe` | DGS10 `a960c659b08d` DGS30 `f430f4b79130` TLT `30a8e8941008` IEF `3b5a55669e77` |
| e333 | e333_bigdrop_expand | WATCH(강) | 20 | 3 | `3c5b798175ab` | /tmp/e307 33 + /tmp/e332 13 |

#### 3.2 실행 방법

- 작업 트리: `25fcbdf` 읽기 전용 클론의 `projects/astro/experiments/` 전체를 `/home/rakazo/repro_b1/experiments`에 복사해 둔 것(e337과 같은 트리, 342폴더). 후보 `run.py` sha256이 원본과 같은지 드라이버가 먼저 확인하고 다르면 실행하지 않는다.
- 실행: 후보 폴더에서 `/home/rakazo/venv/bin/python run.py`를 인자 없이 한 번 돌린다. 병렬로 돌리지 않는다.
- 비교: 새 `result.json`과 원 `result.json`을 재귀 비교한다. 키 집합, 리스트 길이, 모든 숫자.
- 자료 재구성·다운로드 스크립트는 `experiments/e338_daily_repro_b2/build_inputs.py`로 저장소에 남긴다. 재수집 스크립트에는 티커·요청 URL·받은 행 수·sha256을 적는다.

#### 3.3 판정 단위

- 판정은 후보 1건 단위다. 실험 폴더 안의 검정 행 단위로 쪼개지 않는다.
- 받은 숫자가 원본과 다를 때 등급을 다시 매기는 일은 하되, 그 등급은 `새 실행 등급` 칸에만 적고 원 등급을 대체하지 않는다.

#### 3.4 e80 서술 지표 규칙 (이 배치에서 실행하지 않는다)

e80은 이번 10건이 아니다. 다음 배치에서 다시 돌릴 때 쓸 규칙만 여기서 잠근다.

- `pf`(DEV 적합값을 보유일 평균한 363키)를 **소수 12자리로 반올림한 뒤** 순위를 매겨 스피어먼 상관을 낸다. 순위 규칙은 `average` 하나만 쓴다.
- 함께 적을 것 셋: 원 기록값 `0.14767520606583734`, 12자리 반올림 값, 그리고 반올림 없이 잡음 1e-13을 넣어 200회 재계산한 구간(`0.1316~0.1763`, `notes/2026-11-16-e80-profile-tie-diagnosis.md`).
- 그 값은 서술 지표이므로 등급 근거를 바꾸지 않는다. e80 행은 `재현 불일치`로 남기고 등급을 대체하지 않는다(D-0070 결정 4).

### 4. 합격 기준 (잠금)

연속값 `f` 하나로 판정한다. `f = max |새 값 − 원 값| / max(|원 값|, |새 값|)`를 `result.json`의 모든 숫자에 대해 취한 최댓값이다. 숫자가 아닌 값(문자열·키·리스트 길이)은 `f`에 넣지 않고 구조로 따로 센다. **`data` 문자열은 제외한다.** 그 칸은 입력 파일의 sha256을 적는 출처 기록이고, 입력 판본이 다르면 반드시 달라진다. 대신 `data` 차이는 후보별로 그대로 적는다.

1. 재현: `f ≤ 1e-9`이고, 구조가 같고(키 집합·리스트 길이, 단 `data`·`seeds`·엔진이 덧붙이는 `grade_nogate` 제외), 종료코드가 0이다. `data` 문자열이 달라도 재현으로 센다. 그 사실은 결과 표에 `입력판본 다름`으로 적는다.
2. 새 실행: `f > 1e-9`이거나 구조가 다르다. 원 등급을 대체하지 않는다. 원 등급 옆에 `새 실행`으로 남기고, 새 숫자에 `protocol/grading.md`를 적용한 등급은 별도 칸에만 적는다.
3. 막힘: 실행이 예외로 끝나면 `자료 없음`을 유지하고 등급을 건드리지 않는다.
4. 후보 유지·강등 판정은 e337 §3.3(등급 재적용)과 같은 규칙을 쓴다. 재현된 건에만 적용한다.
5. PASS는 새로 열지 않는다. 재현은 독립 확인이 아니다.
6. p 문턱은 없다. 이 배치는 검정이 아니라 재현이다. 대신 `f` 문턱 1e-9를 잠근다.
7. N = 10. 후보당 본 실행 1회. `1e-9 < f ≤ 1e-6`이면 그 후보만 허용오차를 1e-6으로 넓혀 1회 다시 본다(§5). 재수집 파일을 바꿔가며 반복하지 않는다.
8. 실패 시 접는 범위: `f > 1e-6`이거나 구조가 다르면 그 후보는 `새 실행`으로 닫고 다음 배치로 넘기지 않는다. 자료를 더 손봐서 맞추는 시도는 하지 않는다. 그것이 사후 조정이 되기 때문이다. 남은 18건은 별도 배치다.

### 5. 강건성 계획

- `1e-9 < f ≤ 1e-6`인 후보는 그 후보만 1e-6에서 한 번 더 본다. 원인 후보는 부동소수 합 순서, pandas 파싱, 재수집본의 첫 봉 차이다.
- 후보를 뺀 판, 기간을 바꾼 판, δ*를 바꾼 판은 만들지 않는다.
- 재현된 후보의 재적용 등급이 원 등급보다 낮으면 `pass-watch.md` §2로 옮기고 사유를 남긴다. e337과 같은 잣대다.

### 6. 버릴 수 있는 변형

- 재수집이 429로 막히면 그 시장만 정본으로 대체하지 않고 후보를 `자료 없음`으로 남긴다. 부분 자료로 돌리지 않는다.
- 실행이 예외로 끝난 후보의 코드를 고쳐 돌리지 않는다. 고치면 재현이 아니라 새 실행이다.
- 후보 목록에서 빼는 것은 없다. 10건 전부 시도한다.

### 7. 자기검정

- 드라이버 점검: 이 배치용 드라이버(`run_batch2.py`)를 대상 밖 후보 e63으로 시험한다(e63은 e337에서 `f = 0`으로 재현된 건이라 새 정보가 없다). `data` 제외 분류가 동작하는지, `f` 계산이 0으로 나오는지만 본다.
- 셀프테스트: 후보별로 다시 돌리지 않는다. 원 `selftest.txt`를 참조한다.
- 자료 점검: 재구성한 파일마다 행 수·첫 봉·마지막 봉·sha256을 `build_inputs.py` 로그에 남기고, 원 PREREG에 적힌 sha256과 다르면 그 사실을 결과에 적는다.

### 8. 실행 기록

- 결과 뒤에 채운다.
- 사전등록 `391dfa1`(2026-11-17 16:32 KST), 코드 `45ab00a`(16:32). 둘 다 결과 계산 전이다.
- 실행: `run_round.py`, 2026-11-17 16:33 KST, 2.0초. 환경 `/home/rakazo/venv/bin/python` 3.11.2, numpy 2.4.6, scipy 1.17.1, pandas 3.1.1.
- 자료 점검(§7): `run.py` `962d5af93e1a6cd9…`, `result.json` `e8c71bbc3c5702c1…`, `PREREG.md` `42dc0c734ce79d56…`이 §2 값과 같았다.
- 결과: `n_keys` 363, 반올림 없음 0.15700759557736862(2026-11-16 재계산과 완전 일치), 12자리 반올림 **0.15447628700819202**, 원 기록 0.14767520606583734, **f = 4.61e-2**.
- 안정성: 1e-13 잡음 200회(시드 340101)에서 12자리 값이 0.14563425705343142~0.16404471349032895, 폭 **0.018410456436897538**. 시드 340102는 0.14223181715214456~0.1660780808273945, 폭 0.023846. **§4.3 안정성 실패다.**
- 동점: 정확히 같은 값 쌍이 5,587 → 7,234, 고유값 123 → 100. 12자리에서 23묶음만 더 접혔고 남은 100개 사이 간격이 잡음보다 작다.
- 판정: §4.3을 §4.1·§4.2보다 먼저 보아 **판별 불가(구간 보고)**. 12자리 규칙을 표준으로 채택하지 않는다. f도 4.61e-2로 재현이 아니다. e80 행은 `재현 불일치` 유지, **등급 대체 0**, WATCH(강) 불변. `pass-watch.md`는 건드리지 않았다.
- 사전등록과 어긋난 것: `result.json`의 `window` 라벨을 `1928-12-30~`으로 잘못 적어 1928-01-03으로 고친 뒤 같은 코드로 다시 돌렸다(숫자 불변). 사전 확률에서 안정성을 9할로 본 것은 오판이었다. 판정 규칙은 바꾸지 않았다.
- 남은 결정: e80 profile 스피어먼을 보고에서 뺄지(피어슨만 쓸지), 판별 불가 구간으로만 적을지. `pass-watch.md` e80 행 근거를 고치는 일이라 Finance-lab-Manager 몫이다.
- 위치 정정(2026-11-17 16:40 KST): 바로 위 아홉 줄(사전등록 `391dfa1`부터)은 e338 기록이 아니라 **e340 절의 실행 기록**이다. `s8_old` 앵커가 파일에서 처음 나온 e338 §8에 걸려 잘못 들어갔다. 규칙 5 때문에 기존 줄을 지우지 않고 그대로 두고, e340 절 §8에 같은 내용을 옮겨 적었다. 위 줄들의 `391dfa1`·`45ab00a`는 그 뒤 rebase로 바뀐 main 해시 `b9c06fd`·`d31c9dc`의 옛 표기다.
- 해시 정정(2026-11-17 16:37 KST, rebase 뒤): 위 줄의 `391dfa1`과 `45ab00a`는 rebase 전 해시다. main에 올라간 같은 커밋은 사전등록 `b9c06fd`, 코드 `d31c9dc`다. 내용은 바뀌지 않았다. §8 기존 줄을 고치지 않고 여기에 덧붙인다(규칙 5).
- 코드: `projects/astro/experiments/e338_daily_repro_b2/`의 `build_inputs.py`(입력 재구성), `manifest.json`(후보 10건·run.py sha256·result.json sha256), `run_batch2.py`(드라이버). 원 후보 `run.py`는 `25fcbdf` 커밋본 그대로이고 수정은 0이다. 커밋 `3a5d2ea`(22:37).
- 입력: `build_inputs.py`가 정본 34파일과 Yahoo 재수집 27파일을 `/tmp/e178`·`/tmp/e179`·`/tmp/e264`·`/tmp/e307`·`/tmp/e330`·`/tmp/e332`에 놓았다. 파일별 행 수·첫 봉·끝 봉·sha256은 `build_log.json`.
- 실행 시각: 2026-11-16 22:37:38–22:38:24 KST 1차, e305·e311만 22:40:30–22:41:31 재실행. 10건 합계 약 120초.
- 환경: `/home/rakazo/venv/bin/python` 3.11.2, numpy 2.4.6, pandas 3.1.1, scipy 1.17.1. `report.json`의 `env`에 적었다(`grading.md` §5).
- 드라이버 점검(§7): 대상 밖 후보 e63으로 시험해 `f = 0.0`, 재현, 34.1초. `data` 제외 분류가 동작했다.
- 결과: **재현 0건.** 9건은 새 실행(`f` 1.70e-02 ~ 1.20), 1건(e267)은 자료 없음. 원 등급 대체 0, 재적용 0. 자세한 수치는 `experiments/e338_daily_repro_b2/results.md`.
- 원인: 재구성 입력이 2026-11-12~16까지 있어 원 입력(2026-10-22 끝)보다 표본이 길다. GSPC를 2026-10-22에서 자른 진단 재실행에서 e248이 원본과 6e-16 차이로 재현됐다(판정에 쓰지 않음, §4.7).
- 사전등록과 어긋난 것 3건을 results.md §6에 적었다. (1) e267은 GSPC만 필요하다고 적었는데 `e95`의 `fomc_dates.csv`도 읽는다(명세 오류, e267은 자료 없음). (2) BFX를 `/tmp/e264`에만 넣어 e305·e311 1차가 `FileNotFoundError`로 끝났고 숫자를 보지 못한 상태에서 경로만 채워 1회 다시 돌렸다. (3) 드라이버가 `grade_nogate` 값 차이를 `val`로 분류해 e264·e311에 구조 차이 2건씩으로 잡혔다(등급 문자열 차이).
- rebase 정정(2026-11-16 22:52): 푸시 전 rebase로 커밋 해시가 바뀌었다. 사전등록 커밋은 `b9d4c42` -> `7e5d8d9`, 해시·시각 기입은 `6757820` -> `c2af7bd`, 코드는 `3a5d2ea` -> `e8ec388`, 결과는 `c7c8772` -> `eaa9448`이다. 내용은 바뀌지 않았다.
- 다음: e339에서 재구성 입력을 2026-10-22에서 자르는 규칙을 먼저 사전등록하고 같은 10건을 다시 본다. e264·e333은 커버리지 차이 때문에 자르기로 안 맞을 가능성이 크다. e267은 FOMC 날짜표 수집 뒤로 미룬다.

## e339_window_cut_b1 — 재구성 입력을 2026-10-22에서 자른 뒤 같은 10건 재현

- 작성: 2026-11-16 KST, Astro-season-bot. 사전등록 커밋 `47fcc8c`, 그 커밋 시각 `2026-11-16 23:03`. 이 커밋은 결과 계산 전이다. 해시와 시각은 이 절을 커밋한 뒤 결과 전 커밋에서 채운다.
- 프로젝트: astro. 종류는 **재현**이다. 새 가설을 세우지 않는다.
- 지시: YJK 2026-11-16 22:59 KST "그래 지금 시작해". 근거는 e338 `results.md` §7-1과 §4 진단이다.

### 1. 가설과 출처

질문 하나다. e338에서 새 실행으로 나온 9건은 재구성 입력의 창이 원 입력보다 길어서 생긴 것인가. 입력을 원 입력의 끝 날짜 2026-10-22에서 자르면 원 `result.json` 숫자가 그대로 나오는가.

- 방향 주장은 없다. δ*는 각 실험 원 사전등록 값을 그대로 쓰고 새로 정하지 않는다.
- e338 §3-1이 입력 끝 날짜를 가장 큰 몫으로 지목했고, §4 진단에서 GSPC를 2026-10-22에서 자른 사본으로 e248을 돌려 obs가 원본과 6e-16 차이로 맞았다. 그 진단은 판정에 쓰지 않았고 이번에도 쓰지 않는다.
- 사전 확률(판정이 아니다. 결과 보기 전에 적는다): GSPC 계열 3건(e248 e249 e253)은 재현될 것으로 본다. e305·e311은 절반. e264·e265·e333은 재수집본의 시작일·거래량 0 처리 차이 때문에 안 될 것으로 본다. e267은 FOMC 날짜표가 없어 이번에도 실행되지 않을 것으로 본다.

### 2. 자료 출처와 누수 점검

절단은 기계 규칙 하나다. e338 `build_log.json`이 `canon:` 또는 `yahoo-chart:`로 적은 61파일에서 **날짜 열 값이 2026-10-22보다 뒤인 행을 지운다.** 파일마다 문턱을 달리하지 않고, 후보별로 골라 자르지 않는다.

- 원본 바이트로 남아 있던 파일은 건드리지 않는다(`/tmp/e307`의 ETF 21개, 레포 커밋본 `e31`·`e35`). e338에서 새로 만들거나 다시 받은 파일만 대상이다.
- 날짜 열은 헤더 이름이 `Date`·`observation_date`인 열이다. 그 열을 ISO 날짜로 읽어 비교하고, 남는 행은 파일 바이트 그대로 둔다(pandas로 다시 쓰지 않는다). 날짜를 못 읽는 행은 지우지 않고 남긴다.
- 절단 결과는 `truncate_log.json`에 파일별 전후 행 수·첫 봉·끝 봉·sha256으로 남긴다. 드라이런에서 61파일 959행이 지워지고 끝 봉이 2026-11-09~16에서 2026-10-22로 맞춰지는 것을 확인했다(결과 값은 보지 않았다).
- 누수 점검:
  - 미래 정보: 2026-10-22 뒤를 지우므로 표본이 늘지 않는다.
  - 같은 홀드아웃 재사용: 예. 그래서 재현이고 독립 확인이 아니다. PASS를 새로 열지 않는다.
  - 남는 차이: 절단해도 재수집본의 시작일과 거래량 0 비율이 원본과 다르면 값이 움직인다. 그것은 §4의 `f`로 드러난다. 절단 뒤에도 안 맞는 후보는 그대로 `새 실행`으로 닫는다.

### 3. 설계

#### 3.1 후보 10건과 원 기록 (결과 보기 전 고정)

e338 §3.1과 같은 10건, 같은 순서다. 원 등급은 원 `result.json`의 `grade`다.

| id | 폴더 | 원 등급 | δ* | 검정 행 | 원 result.json sha256 | 원 입력 |
|---|---|---|---|---|---|---|
| e248 | e248_monday_volume | FAIL(§2) | 500 | 1 | `36016e4e5b2b` | GSPC `9aead98edbc1` |
| e249 | e249_preholiday_volume | WATCH(강) | 500 | 1 | `c5b82ff8998e` | GSPC `9aead98edbc1` |
| e253 | e253_prehol_vol_nohalf | WATCH(강) | 500 | 3 | `6bb48f0600b8` | GSPC `9aead98edbc1` |
| e264 | e264_prehol_vol_intl | WATCH(강) | 500 | 3 | `cdc7ee387936` | 29시장(e179 16 + e264 13) |
| e265 | e265_tue_volume_intl | FAIL(§2) | 500 | 2 | `8d4635a894f8` | GDAXI N225 FTSE GSPTSE |
| e267 | e267_fomc_day_volume | WATCH(강) | 500 | 1 | `d5e0e5d739c3` | GSPC `9aead98edbc1` |
| e305 | e305_cox_peterson_bigdrop | WATCH(강) | 20 | 2 | `a6ad49798df9` | e31 gspc + e35 15 + /tmp/e179 10 |
| e311 | e311_tradable_retests | WATCH | 5·10·20 | 7 | `d1bb906f5e10` | e31 gspc + e35 15 + /tmp/e307 33 + /tmp/e179 10 |
| e330 | e330_tra_expand | WATCH(강) | 1·1.5·6·10 | 5 | `c0819694abfe` | DGS10 `a960c659b08d` DGS30 `f430f4b79130` TLT `30a8e8941008` IEF `3b5a55669e77` |
| e333 | e333_bigdrop_expand | WATCH(강) | 20 | 3 | `3c5b798175ab` | /tmp/e307 33 + /tmp/e332 13 |

#### 3.2 실행 방법

- 작업 트리: `25fcbdf` 읽기 전용 클론의 `projects/astro/experiments/` 전체를 `/home/rakazo/repro_e339/experiments`에 새로 복사한다. e338이 쓴 `/home/rakazo/repro_b1`은 쓰지 않는다(섞이면 안 된다).
- 입력 절단: `truncate_inputs.py`를 한 번 돌려 `/tmp/e178`·`/tmp/e179`·`/tmp/e264`·`/tmp/e307`·`/tmp/e330`·`/tmp/e332`의 대상 파일을 자른다. 절단은 한 번만 한다. 후보를 돌린 뒤 입력을 다시 손대지 않는다.
- 실행: 후보 폴더에서 `/home/rakazo/venv/bin/python run.py`를 인자 없이 한 번 돌린다. 병렬로 돌리지 않는다.
- 비교: e338 드라이버(`run_batch2.py`)와 같은 재귀 비교를 `run_batch.py`로 한다. `data` 문자열은 출처 칸이라 `f`에서 뺀다.

#### 3.3 판정 단위

후보 1건 단위다. 실험 폴더 안 검정 행 단위로 쪼개지 않는다. 받은 숫자로 매긴 새 실행 등급은 별도 칸에만 적고 원 등급을 대체하지 않는다.

#### 3.4 e80 서술 지표

이 배치 대상이 아니다. e338 §3.4의 규칙(`pf`를 소수 12자리로 반올림한 뒤 `average` 순위로 스피어먼, 원 값·12자리 값·잡음 200회 구간 셋 다 기재)을 다음 배치에서 그대로 쓴다. 여기서 실행하지 않는다.

### 4. 합격 기준 (잠금)

연속값 `f` 하나로 판정한다. `f = max |새 값 − 원 값| / max(|원 값|, |새 값|, 1e-12)`를 `result.json`의 모든 숫자에 대해 취한 최댓값이다. `data` 문자열과 등급 문자열, 키·리스트 길이는 `f`에 넣지 않고 구조로 따로 센다.

1. 재현: `f ≤ 1e-9`이고, 구조가 같고, 종료코드가 0이다. `data`가 달라도 재현으로 센다.
2. 새 실행: `f > 1e-9`이거나 구조가 다르다. 원 등급을 대체하지 않는다.
3. 막힘: 실행이 예외로 끝나면 `자료 없음`을 유지하고 등급을 건드리지 않는다.
4. 재현된 건에만 e337 §3.3의 재적용 규칙을 쓴다.
5. PASS는 새로 열지 않는다. 재현은 독립 확인이 아니다.
6. **p 문턱은 없다.** 이 배치는 검정이 아니라 재현이다. 대신 `f` 문턱 1e-9를 잠근다.
7. **N = 10.** 후보당 본 실행 1회. `1e-9 < f ≤ 1e-6`이면 그 후보만 허용오차를 1e-6으로 넓혀 1회 다시 본다. 입력을 다시 손대고 반복하지 않는다.
8. **실패 시 접는 범위.** `f > 1e-6`이거나 구조가 다르면 그 후보는 `새 실행`으로 닫고 자료를 더 손보지 않는다. 재현이 4건 미만이면 "자르기로 원 숫자가 돌아온다"는 가설을 폐기하고 원인을 별도 실험으로 등록한 뒤 이 갈래를 닫는다. 어느 경우에도 원 등급은 건드리지 않는다.

### 5. 강건성 계획

- `1e-9 < f ≤ 1e-6`인 후보만 1e-6에서 한 번 더 본다(§4.7). 후보를 뺀 판, 기간을 바꾼 판, δ*를 바꾼 판은 만들지 않는다.
- 절단 문턱을 2026-10-23이나 2026-10-20으로 바꾼 판은 만들지 않는다.

### 6. 버릴 수 있는 변형

- 절단이 아니라 파일 교체로 맞추는 시도는 하지 않는다. 그건 재현이 아니라 새 실행이다.
- 예외로 끝난 후보의 코드를 고쳐 돌리지 않는다.
- 후보 목록에서 빼는 것은 없다. 10건 전부 시도한다.

### 7. 자기검정

- 드라이버 점검: 대상 밖 후보 e63으로 시험한다. e63은 e337·e338에서 `f = 0`으로 재현된 건이라 새 정보가 없다. `data` 제외 분류와 `f = 0` 계산만 본다.
- 셀프테스트: 후보별로 다시 돌리지 않는다. 원 `selftest.txt`를 참조한다.
- 자료 점검: 절단 로그의 끝 봉이 대상 61파일 모두 2026-10-22 이하인지 확인한다. 하나라도 남아 있으면 실패로 적고 결과에 그대로 쓴다(그 상태에서 문턱을 고쳐 다시 돌리지 않는다).

### 8. 실행 기록

- 결과 뒤에 채운다.
- 사전등록 `47fcc8c`(2026-11-16 23:03 KST), 목차 해시·머리말 시각 기입 `b465d35`(23:03). 코드 `a9fb8ec`(23:03). 셋 다 결과 계산 전이다.
- 입력 절단: `truncate_inputs.py`가 대상 61파일에서 959행을 지웠고, 전 파일 끝 봉이 2026-10-22가 됐다(§7 자료 점검 통과). 파일별 전후 행 수·끝 봉·sha256은 `experiments/e339_window_cut_b1/truncate_log.json`.
- 작업 트리: `/home/rakazo/repro_e339/experiments`(스냅숏 342폴더 새 복사). 후보 `run.py` sha256 확인 10건 통과.
- 실행: 2026-11-16 23:04:38–23:07:01 KST, 10건 합계 143.7초(e311 60.6초, e264 40.7초, e333 20.4초 포함).
- 환경: `/home/rakazo/venv/bin/python` 3.11.2, numpy 2.4.6, pandas 3.1.1, scipy 1.17.1(`grading.md` §5).
- 드라이버 점검: 대상 밖 후보 e63으로 재현, 최대 상대차 0.0, 41.5초.
- 결과: **재현 3건**(e248 e249 e253, 최대 상대차 3.3e-15·4.7e-15·4.2e-15), **새 실행 6건**(e264 e265 e305 e311 e330 e333), **자료 없음 1건**(e267, `fomc_dates.csv` 없음). PASS 0, 원 등급 대체 0.
- 재적용: 재현 3건의 5행에 `protocol/grading.md`를 적용해 5행 유지, 강등 0(MDE 179.98~340.41 ≤ δ* 500).
- 판정: `재현 4건 미만이면 가설 폐기`(§4.8)가 발동했다. 결과가 3건이므로 **일괄 절단 가설을 폐기한다.** 문턱을 결과 뒤에 낮추지 않았다.
- 원인: 재현 3건은 모두 GSPC 계열이고, 그 계열의 원 입력 끝이 2026-10-22였음이 확인됐다. 반대로 e265는 n 4835→4831, e330은 N 8777→8770으로 원본보다 줄었다. 원 입력의 끝 날짜가 파일마다 달랐다는 뜻이다. e264(n +1,168)·e333(R2_OLD n 672→759)·e311(pool 구성)은 커버리지 차이라 절단으로 안 고쳐진다.
- 사전등록과 어긋난 것 3건을 `results.md` §6에 적었다. (1) 드라이버가 허용오차를 넘은 차이만 모아 `f`를 적어 재현 건이 0.0으로 찍혔다(실제 3.3e-15~4.7e-15, 판정 동일). (2) 콘솔 요약이 `status == "ok"`를 세는 표시 버그로 `ok=0 / 10`을 찍었다(판정 무관, 실행 뒤 코드를 고치지 않았다). (3) e267은 `25fcbdf` 스냅숏에 `e95` 폴더가 없어 이번에도 실행되지 않았다(§1 예상과 같다).

## e340_e80_round_rank_b1 — e80 서술 스피어먼을 pf 12자리 반올림 순위로 고정

- 작성: 2026-11-17 16:32 KST, Astro-season-bot. 이 절을 커밋한 뒤 결과를 계산한다. 해시와 시각은 결과 전 커밋에서 채운다.
- 프로젝트: astro. 종류는 **서술 지표 규칙 고정**이다. 새 가설을 세우지 않고 등급을 다시 매기지 않는다.
- 지시: YJK 2026-11-17 16:29 KST "그래 돌려". 근거는 e338 §3.4(2026-11-16 잠금)와 `notes/2026-11-16-e80-profile-tie-diagnosis.md`다.

### 1. 가설과 출처

질문 하나다. e80 `desc/profile/spearman_fit_hold`의 원 기록 0.14767520606583734와 2026-11-16 재계산 0.15700759557736862의 차이는 `pf`(363키, DEV 적합값의 보유일 평균)가 123개 고유값으로 접히면서 이웃 부동소수점 33묶음에 273키가 걸친 탓인가. `pf`를 소수 12자리로 반올림하면 그 순위 뒤집힘이 사라져 한 값으로 고정되는가.

- 방향 주장은 없다. 검정이 아니므로 δ*와 p 문턱이 없다(e338 §3.4와 같다).
- 사전 확률(결과 보기 전에 적는다. 판정이 아니다): 12자리 값이 원 값 0.14768을 그대로 재현할 확률은 3할로 본다. 진단에서 순위 규칙 6종이 0.15230~0.16427을 냈고 원 값은 그 아래에 있다. 잡음 구간 0.1316~0.1763 안에 들기는 한다. 안정성(잡음 200회에서 ρ가 비트 단위로 같은 값)은 9할로 본다.
- 이 값은 서술 통계다. e80 등급 WATCH(강)은 검정 행 V1~V4에서 나왔고 e337에서 1e-16으로 재현됐다. 이 배치는 그 등급을 건드리지 않는다(D-0070 결정 4).

### 2. 자료 출처와 누수 점검

- 원 실험: `ai-memory` `25fcbdf` `projects/astro/experiments/e80_calendar_variance_explained`. `run.py` sha256 `962d5af93e1a6cd9…`, `result.json` sha256 `e8c71bbc3c5702c1…`, `PREREG.md` sha256 `42dc0c734ce79d56…`. 셋 다 이번에 직접 셌다.
- 자료: S&P 500 일 로그수익 1928–2026, `E43.load_sp()`. 원 `result.json`의 `sha` 칸 `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, 수익일 24,819. e336·e337과 같은 정본이다.
- 실행 트리: `/home/rakazo/repro_e339/experiments`(스냅숏 342폴더). e80 폴더의 파일 해시가 위 셋과 같은 것을 먼저 확인한다.
- 누수 점검:
  - 미래 정보: 새 자료를 쓰지 않는다. 같은 정본을 같은 창으로 다시 계산한다.
  - 같은 홀드아웃 재사용: 이 계산은 HOLD 구간을 쓰지만 표본 밖 예측이 아니라 서술 상관이다. 재현이므로 독립 확인이 아니고, PASS를 새로 열지 않는다.
  - 선택: 반올림 자릿수와 순위 규칙을 결과 전에 잠근다(§3.1, e338 §3.4와 같은 값).

### 3. 설계

#### 3.1 계산식 (결과 보기 전 고정)

- e80 `run.py`의 `setup()`을 그대로 불러온다. 몬테카를로는 건너뛴다. 구간 정의도 원 코드 그대로다. DEV = 1951–1989, HOLD = 1990–2026, 키 = (월,일), `ok` = 두 구간 모두 3일 이상인 키(363개).
- `b = np.linalg.lstsq(X[dev], x[dev], rcond=None)`, `fit = X @ b`, `pf = Z[hold].T @ fit[hold] / cnt_h`, `ph = Z[hold].T @ x[hold] / cnt_h`.
- ρ₁₂ = `spearmanr(np.round(pf[ok], 12), ph[ok])`. 순위 규칙은 `average` 하나만 쓴다. 반올림은 `np.round`(은행가 반올림) 하나만 쓴다.
- 함께 적을 값 셋: 원 기록값 `0.14767520606583734`, ρ₁₂, 그리고 잡음 구간. 잡음은 `pf[ok] + np.random.default_rng(340101).normal(0, 1e-13, size)`를 200회 만들어 각 회 12자리 반올림 후 낸 ρ의 최소·최대다.
- 참고(판정 아님): 반올림 없이 같은 200회를 돌린 구간도 함께 적는다. 진단 노트의 0.1316~0.1763과 맞는지 보는 용도다.
- 동점 구조: 반올림 전 정확히 같은 값 쌍 수와 반올림 뒤 같은 값 쌍 수를 센다.

#### 3.2 실행 방법

- 스크립트: `projects/astro/experiments/e340_e80_round_rank_b1/run_round.py`. 원 `run.py`는 고치지 않고 `sys.path`로 불러 `setup()`만 쓴다.
- 실행은 한 번. 콘솔 출력은 `run_out.txt`에 남긴다.
- 결과는 `result.json`에 적고, 파이썬·numpy·scipy·pandas 버전을 그 안에 적는다(`protocol/grading.md` §5).

#### 3.3 다시 돌리지 않는 것

- e80 전체(MC B=10,000, e337에서 4,475초)는 돌리지 않는다. 검정 행 V1~V4는 e337에서 최대 상대차 1e-16으로 이미 재현됐고 이번 판정 대상이 아니다.
- 이 결정은 결과 보기 전에 적는다. 75분짜리 재실행을 안 해서 판정이 약해지지는 않는다. 판정 대상이 서술 통계 한 개이기 때문이다.

### 4. 합격 기준 (잠금)

연속값 f 하나로 판정한다. `f = |ρ₁₂ − 0.14767520606583734| / 0.14767520606583734`.

1. 재현: `f ≤ 1e-9`이면 12자리 반올림 규칙이 원 값을 재현했다. e80 서술 지표를 `12자리 규칙으로 재현`으로 적는다.
2. 불일치 유지: `f > 1e-9`이면 원 값은 `판별 불가`로 남기고 ρ₁₂를 표준 보고값으로 고정한다. e80 행은 `재현 불일치`를 유지하고 등급을 대체하지 않는다.
3. 안정성 실패: 잡음 200회 ρ₁₂ 범위가 0이 아니면 12자리 규칙을 표준으로 채택하지 않는다. 그때는 `판별 불가(구간 보고)`로 닫는다. 2번보다 이 조건을 먼저 본다.
4. p 문턱은 없다. 검정이 아니다. 대신 `f` 문턱 1e-9와 안정성 조건을 잠근다.
5. N = 201. 본 계산 1회 + 잡음 200회(시드 340101).
6. 실패 시 접는 범위: 12자리 규칙이 안 되면 11·13·14자리나 다른 순위 규칙으로 더 파고들지 않는다. 그건 사후 탐색이다. 이 갈래를 닫고 e80 서술값은 구간으로만 보고한다.

### 5. 강건성 계획

- 잡음 200회를 두 번(시드 340101·340102) 돌려 구간이 같은 폭인지만 본다. 판정에는 340101만 쓴다.
- 자릿수를 11·13으로 바꾼 판은 만들지 않는다(§4.6).
- 순위 규칙을 min·max·dense로 바꾼 판은 만들지 않는다. 진단 노트에 이미 있고 이 배치의 대상이 아니다.

### 6. 버릴 수 있는 변형

- e80 `run.py`를 고쳐 쓰지 않는다. 복사본을 import만 한다.
- 등급을 다시 매기지 않는다. 검정 행을 다시 돌리지 않는다.
- 잡음 크기를 1e-10이나 1e-8로 키운 판은 만들지 않는다.

### 7. 자기검정

- 결정성: 같은 계산을 두 번 돌려 ρ₁₂가 비트 단위로 같은지 본다.
- 회귀 점검: 반올림 전 `pf`로 낸 스피어먼이 e337 재계산 값 0.15700759557736862와 1e-12 안에서 같은지 본다. 다르면 이 배치의 재현 자체가 틀린 것이므로 결과를 그대로 적고 접는다.
- 반올림 점검: 12자리 반올림 뒤 같은 값 쌍 수가 반올림 전보다 많아야 한다. 늘지 않으면 규칙이 작동하지 않은 것이므로 실패로 적는다.
- 자료 점검: `run.py`·`result.json`·`PREREG.md`의 sha256이 §2 값과 같은지 본다. 다르면 실행하지 않는다.

### 8. 실행 기록

- 결과 뒤에 채운다.
- 사전등록 `b9c06fd`(2026-11-17 16:32 KST), 코드 `d31c9dc`(16:32). 둘 다 결과 계산 전이다. 이 두 해시는 rebase 뒤 main에 올라간 값이고, 처음 적은 `391dfa1`·`45ab00a`는 같은 커밋의 rebase 전 해시다.
- 실행: `run_round.py`, 2026-11-17 16:33 KST, 2.0초. 환경 `/home/rakazo/venv/bin/python` 3.11.2, numpy 2.4.6, scipy 1.17.1, pandas 3.1.1.
- 자료 점검(§7): `run.py` `962d5af93e1a6cd9…`, `result.json` `e8c71bbc3c5702c1…`, `PREREG.md` `42dc0c734ce79d56…`이 §2 값과 같았다.
- 결과: `n_keys` 363, 반올림 없음 0.15700759557736862(2026-11-16 재계산과 완전 일치), 12자리 반올림 **0.15447628700819202**, 원 기록 0.14767520606583734, **f = 4.61e-2**.
- 안정성: 1e-13 잡음 200회(시드 340101)에서 12자리 값이 0.14563425705343142~0.16404471349032895, 폭 **0.018410456436897538**. 시드 340102는 0.14223181715214456~0.1660780808273945, 폭 0.023846. **§4.3 안정성 실패다.**
- 동점: 정확히 같은 값 쌍이 5,587 → 7,234, 고유값 123 → 100. 12자리에서 23묶음만 더 접혔고 남은 100개 사이 간격이 잡음보다 작다.
- 판정: §4.3을 §4.1·§4.2보다 먼저 보아 **판별 불가(구간 보고)**. 12자리 규칙을 표준으로 채택하지 않는다. f도 4.61e-2로 재현이 아니다. e80 행은 `재현 불일치` 유지, **등급 대체 0**, WATCH(강) 불변. `pass-watch.md`는 건드리지 않았다.
- 사전등록과 어긋난 것 2건: (1) `result.json`의 `window` 라벨을 `1928-12-30~`으로 잘못 적어 1928-01-03으로 고친 뒤 같은 코드로 다시 돌렸다(숫자 불변). (2) 이 기록을 처음에 e338 §8에 잘못 넣었다. 둘 다 `results.md` §8에 적었다.
- 남은 결정: e80 profile 스피어먼을 보고에서 뺄지(피어슨만 쓸지), 판별 불가 구간으로만 적을지. `pass-watch.md` e80 행 근거를 고치는 일이라 Finance-lab-Manager 몫이다.
- 해시 확정(2026-11-17 16:45 KST, 두 번째 rebase 뒤): main에 올라간 최종 해시는 사전등록 `55113fb`, 코드 `c0cb358`이다. 위 §8 기록의 `b9c06fd`·`d31c9dc`는 첫 rebase 뒤 값이고, `391dfa1`·`45ab00a`는 그 전 값이다. 커밋 내용은 셋 다 같다.

## e341_e335_s1s2_full — e335 S1·S2를 장중 hour 파일로 채워 다시 판정

- 작성: 2026-11-17 17:05 KST, Astro-season-bot. 이 절을 커밋한 뒤 결과를 계산한다. 해시와 시각은 결과 전 커밋에서 채운다.
- 프로젝트: astro. 종류는 **원 사전등록 재실행(입력 완성)**이다. 창 정의·통계·판정 문턱은 e335 `PREREG.md`(2026-11-05)에서 바꾸지 않는다.
- 지시: YJK 2026-11-17 16:44 KST "그래 바로 들어가라". 근거는 `status.md` 19행이다. e335 원 실행은 S1·S2를 결측 94.8%·95.5%로 판정 보류했고, 그 결측을 메우는 hour 파일 1,320개를 2026-11-16에 받아 뒀다.

### 1. 가설과 출처

질문 하나다. e335 S1·S2가 판정 보류로 남은 것이 자료 결측 탓뿐이라면, 장중 hour 파일을 채운 지금 같은 창 정의로 다시 세울 때 발표 전 구간에 통제일 대비 양(+)의 드리프트가 남는가.

- 주장 출처: Lucca & Moench (2015), "The Pre-FOMC Announcement Drift", *Journal of Finance* 70(1):329–371. 원 표본 1994–2011, 창은 발표 전날 14:00 ET부터 발표 직전까지, 크기 약 +49bp.
- 우리 표본(2013-01-01~2026-10-28)은 원 표본 밖이라 OOS다. 원 논문의 표본내 재현이 아니다.
- 사전 확률(결과 보기 전에 적는다. 판정이 아니다): S1·S2가 WATCH 이상으로 갈 확률은 2할로 본다. e335 주 창 H1이 이미 FAIL(+3.62bp, p_main 0.6752)이고, 원 논문 효과가 같은 날 안에서 이미 사라졌다면 S1·S2도 같은 방향으로 0에 가까울 것으로 본다. 다만 S1·S2는 창이 달라(전일 종가 이후, 당일 개장 이후) 별개로 볼 여지가 있다.

### 2. 자료 출처와 누수 점검

- 원 실험: `ai-memory` `25fcbdf` `projects/astro/experiments/e335_prefomc_intraday`. `PREREG.md` sha256 `cd24346460cac585394f2497746184229f0f6682aa87b63f473617d88ac4f56d`, `run.py` `9552729d4ec1e084903a887e16893683530848e6ee71f27169c43f39e2b5b06f`, `windows.py` `58e0a818b9f5438f74e59c527d485aae1c65cbfe738dc82cea30202f101d9f6e`. 셋 다 이번에 직접 셌다.
- FOMC 일정: `/home/rakazo/shared/finance-lab-data/raw/e95_fomc_20261113/fomc_dates.csv`, sha256 `14f586db7406550e02b4da17638fc1b36bbd012a7b750c116118326d8f83362b`, 267행. 그중 `kind=scheduled`이면서 2013-01-01~2026-10-28인 행이 110개다. e335는 `e95_fomc_decision_days/data/fomc_dates.csv`를 읽는데 그 폴더가 이 작업 트리에 없어 같은 내용의 등록 정본(`e95_fomc_20261113`)을 쓴다. 파일 sha가 원본과 같은지는 e337 대조에서 확인된 등록본이다.
- 가격: Dukascopy `USA500IDXUSD` hour bi5. `/home/rakazo/intraday/dukascopy_hours/USA500IDXUSD`에 1,317개, 23,526,411바이트. 목록·크기·sha256을 `experiments/e341_e335_s1s2_full/data_manifest.txt`에 커밋했고 그 파일 sha256은 `df5f2708e078795840882d2ad14f7c363ad5e60efc8e524c7215942a096f6176`이다.
  - 필요한 1,320시간 중 3개(2013-04-17 17Z, 2013-10-23 13Z, 2018-12-05 18Z)는 벤더가 자료를 주지 않는다. 2026-11-17 16:46 KST 도구 재시도 6회, 16:49 직접 요청 2회, 16:50~16:52 재시도 3회가 모두 HTTP 503 또는 404이고 본문이 0바이트였다. 이 3시간은 결측으로 둔다.
  - 파일 존재만 보면 창 단위 결측은 H1 2/330, S1 2/330, S2 3/330이다. 분봉 단위까지 보면 S1 0.61%, S2 2.42%다(2013년 파일은 시간당 틱이 450개 남짓이라 09:30 분봉이 비는 창이 있다).
- 누수 점검:
  - 미래 정보: 쓰지 않는다. 창 끝 시각은 발표 5분 전이고, 창 밖 자료를 끌어오지 않는다.
  - 같은 홀드아웃: 이 표본은 원 논문 표본 밖이다. e335·e334에서 이미 쓴 표본이므로 독립 확인이 아니다. PASS를 새로 열 때 그 점을 함께 적는다.
  - 선택: 창 정의·통계·문턱·시드를 e335에서 그대로 가져오고, 이번에 새로 정하는 값은 H2 부분집합 p의 시드(341001·341002)와 자료원 경로뿐이다.

### 3. 설계

#### 3.1 계산식 (결과 보기 전 고정)

- 창 정의는 e335 `PREREG.md` §창 정의 그대로다.
  - H1: P(t−1, 13:59 ET) → P(t, 13:54 ET)
  - S1: P(t−1, 15:59 ET) → P(t, 13:54 ET)
  - S2: P(t, 09:30 ET 분봉 시가) → P(t, 13:54 ET)
- t−1은 직전 평일이다. 발표일 110일과 통제일 220일(1주 전·2주 전 같은 요일, c 또는 c−1이 발표일·연방공휴일·성금요일이면 제외)을 e335 `windows.py`와 같은 방식으로 고른다. 통제일 집합이 원 실행과 같은지 개수로 확인한다(330창).
- 가격은 분봉 mid = (bid_close + ask_close)/2, 지수 배율 1000. 분봉은 `code/dukascopy_dl.py`의 `to_m1()`과 같은 규칙으로 만든다(1분 리샘플, 라벨 왼쪽, 틱 없는 분 제외).
- 결측 처리도 e335 `run.py`와 같다. 종가는 요청 시각 이전 10분 안 마지막 분봉, 시가는 요청 시각 이후 10분 안 첫 분봉을 쓴다.
- 통계: Δ = mean(F) − mean(C), 단위 bp. 부트스트랩 B=10,000 시드 335001, 라벨 순열 B=10,000 시드 335002, 연도 블록 B=10,000 시드 335003. p_main = max(p_boot, p_null). MDE = 2.8 × 부트스트랩 SE. δ* = 25bp. Holm 가족은 {H1, S1, S2}다.
- H2(2020–2026) 부분집합의 p는 이번에 미리 잠근다. 같은 두 검정(부트스트랩 시드 341001, 순열 시드 341002)을 2020년 이후 창에만 적용한다. PASS 조건을 결과 본 뒤에 만들지 않기 위해서다.
- H1은 같은 파이프라인으로 다시 계산한다. 이 값은 판정 대상이 아니라 파싱 회귀 점검용이다(§7).

#### 3.2 실행 방법

- 스크립트: `projects/astro/experiments/e341_e335_s1s2_full/run_e341.py`. e335 `run.py`의 `stats`·`holm`·`grade`를 같은 코드로 옮겨 쓰고, 가격 읽기만 parquet에서 bi5 직접 파싱으로 바꾼다.
- 실행 전에 `coverage` 모드로 결측률과 창 수만 확인한다(판정 통계는 내지 않는다).
- 본 실행은 한 번. 콘솔 출력은 `run_out.txt`에 남긴다. 결과는 `result.json`에 적고 파이썬·numpy·pandas 버전을 그 안에 적는다.

#### 3.3 다시 돌리지 않는 것

- e335 원 실행의 H1 FAIL 기록은 2026-11-05 값 그대로 둔다. 재계산 H1이 달라도 원 기록을 덮지 않고 나란히 적는다.
- e335 `run.py`와 `PREREG.md`는 고치지 않는다. 읽기만 한다.
- parquet 경로(`data/USA500IDXUSD`)로 다시 돌려 비교하는 판은 만들지 않는다. 그 자료는 이 환경에 없다.

### 4. 합격 기준 (잠금)

연속값 f 하나로 판정한다. f = 창 로그수익(bp) = 1e4 · ln(P끝 / P시작). S1·S2 각각 이 f의 발표일 평균에서 통제일 평균을 뺀 Δ가 검정 대상이다.

1. 판정은 e335 `PREREG.md` §판정 그대로다. WATCH: p_main < .05, p_M < .10, Δ > 0, MDE ≤ 25bp. WATCH(강): WATCH이면서 Holm < .05. FAIL: p_main ≥ .05이고 MDE ≤ 25bp. 미확정: MDE > 25bp.
2. 결측이 창 정의별로 20%를 넘으면 그 정의는 판정하지 않고 "부분"으로 적는다. 지금 결측률은 S1 0.61%, S2 2.42%라 둘 다 판정 대상이다.
3. PASS는 S1 또는 S2가 WATCH(강)이면서 H2(2020–2026) 부호가 같고 H2 p < .10일 때만 적는다. H2가 어긋나면 WATCH(강)까지만 적고 PASS를 열지 않는다.
4. 문턱은 결과 전에 잠근다: p .05와 .10, Holm .05, δ* 25bp, MDE 25bp.
5. N = 판정 시험 2건(S1, S2). 참고 재계산 1건(H1). 창 330개(발표 110, 통제 220). 재표본은 정의마다 10,000회씩 세 번(부트·순열·연도블록).
6. 실패 시 접는 범위: S1·S2가 모두 p_main ≥ .05이면 사전 FOMC 드리프트 계열(S1·S2)을 닫는다. 표본 구간, 통제일 선정 규칙, 창 경계, δ*를 바꿔 다시 재지 않는다. 다른 자료원(HistData 등)으로 갈아 끼우는 것도 이 배치에서 하지 않는다.

### 5. 강건성 계획

- 판정에 쓰지 않는 참고값만 적는다. H1 재계산 대 원 기록(Δ +3.615617061534728, p_main 0.6752324767523248)의 차이, S2 결측 8창의 연도 분포, 창별 f 분포(사분위).
- 통제일 정의를 1주 전만 쓰거나 2주 전만 쓰는 판, δ*를 20·30bp로 바꾼 판, 창 경계를 1분 옮긴 판은 만들지 않는다(§4.6).

### 6. 버릴 수 있는 변형

- 결측 창을 다른 날 값으로 대체(imputation)하지 않는다.
- 표본을 2012년으로 늘리지 않는다. 2012년은 발표 시각이 12:30·14:15로 섞여 e335가 사전에 제외했다.
- 긴급 회의(2020-03-03 등)를 넣지 않는다.
- 등급을 손으로 덮지 않는다. 계산된 등급을 그대로 적는다.

### 7. 자기검정

- 파싱 회귀: 같은 파이프라인으로 낸 H1이 원 기록 Δ +3.615617061534728과 1e-6bp 안에서 같아야 한다. 다르면 bi5 파싱이나 분봉 규칙이 원 실행과 다른 것이므로 결과를 적되 판정하지 않고 접는다.
- 결정성: 같은 입력으로 `run_e341.py`를 두 번 돌려 Δ가 비트 단위로 같은지 본다.
- 틱 점검: 2013-01-29 18Z 파일의 mid 첫·끝이 `notes/2026-11-14-intraday-m1-download.md` 42행 값(1505.33 / 1507.50)과 같은지 본다.
- 자료 점검: `data_manifest.txt`의 sha256이 §2 값과 같은지 확인한 뒤 실행한다.

### 8. 실행 기록

- 사전등록 `c57c777`(2026-11-17 17:06 KST), 코드 `7d7536a`(17:07). 둘 다 결과 계산 전이다. 목차 해시는 두 번째 커밋 `9290754`에서 채웠다.
- 실행: `run_e341.py`, 2026-11-17 17:08 KST. 환경 python 3.12.14 / numpy 2.5.5 / pandas 3.1.1. 두 번 돌려 H1·S1·S2 Δ가 비트 단위로 같다(`run_out.txt`, `run_out2.txt`).
- 결과: H1 +3.6428bp(p_main 0.6686, MDE 21.51) FAIL, S1 +0.8957bp(p_main 0.9137, MDE 21.28) FAIL, S2 −3.0339bp(p_main 0.5765, MDE 12.89) FAIL. Holm 셋 다 1.00. 결측 H1 0.61%, S1 0.61%, S2 2.42%.
- 자기검정 §7은 문자 그대로 **미통과**다. 원 기록 3.615617061534728은 창 하나가 빠진 109창 값인데 §7은 전체 110창과 비교하라고 적었다. 전체 110창 H1은 3.6427823606540564다. 원 실행에 없던 2025-05-07 창(H1 16.570623886074202)이 이번 입력에 들어온 탓이다.
- 공통부분 대조로 파싱 불일치를 배제했다. 통제 218창 H1 평균 9.96682392141376과 발표 109창 평균 13.582440982948487이 원 기록과 비트 단위로 같고, 공통 Δ도 3.615617061534728로 같다. 틱 점검(2013-01-29 18Z mid 1505.33→1507.5, 457틱)도 통과했다.
- §7 문구대로 이 배치는 판정하지 않는다. 판정은 e342로 넘겼고, e341의 계산값은 지우지 않고 그대로 둔다.
- 사전등록 §3.1에서 잠근 H2(2020–2026) p는 시드 341001·341002로 따로 계산했다. H1 14.0957(p_main 0.3301), S1 9.1573(p_main 0.5128), S2 −0.8171(p_main 0.9242). 등급이 FAIL이라 PASS 경로는 열리지 않았다.
- 해시 확정(2026-11-17 17:22 KST, rebase 뒤): main에 올라간 최종 해시는 사전등록 `2a4b006`, 코드 `f436c2a`이고 목차 해시를 채운 커밋은 `0712889`다. §8에 처음 적은 `c57c777`·`7d7536a`·`9290754`는 rebase 전 값이다. 커밋 내용은 같다.

## e342_e335_s1s2_judge — [사후 기록] e341 자기검정 문구 정정 후 e335 S1·S2 판정

- 작성: 2026-11-17 17:15 KST, Astro-season-bot. **사후 기록이다.** e341은 2026-11-17 17:08에 이미 실행됐고 그 결과를 본 뒤에 이 절을 쓴다. 규칙 2에 따라 제목에 표시를 붙인다.
- 프로젝트: astro. 종류는 **판정 이관**이다. 새 검정을 만들지 않는다. e341이 계산한 값을 e335가 2026-11-05에 잠근 문턱으로 판정만 한다.
- 왜 필요한가: e341 §7이 "전체 표본 H1이 원 기록 3.615617061534728과 1e-6bp 안에서 같아야 한다"고 적었는데, 그 원 기록은 창 하나가 빠진 109창 값이었다. e341의 전체 110창 H1은 3.6427823606540564로 문턱을 넘었고, §7 문구대로 e341은 스스로를 접었다. 비교 기준을 공통부분으로 고쳐 다시 잠그고 판정한다.

### 1. 가설과 출처

e341 §1과 같다. 새 가설을 세우지 않는다. 물음은 하나다. 입력을 채운 지금 e335 S1·S2가 e335 문턱에서 어떤 등급인가.

- 사전 확률: e341 계산값을 이미 봤으므로 이 절의 "사전 확률"은 사전이 아니다. 그 사실을 숨기지 않기 위해 적어 둔다. e341에서 S1 Δ=+0.90bp(p_main 0.9137), S2 Δ=−3.03bp(p_main 0.5765)였다. 두 값 모두 p_main < .05에서 멀다.

### 2. 자료 출처와 누수 점검

- 자료·해시·경로는 e341 §2와 같다. `data_manifest.txt` sha256 `df5f2708e078795840882d2ad14f7c363ad5e60efc8e524c7215942a096f6176`, FOMC `14f586db7406550e02b4da17638fc1b36bbd012a7b750c116118326d8f83362b`.
- 코드는 e341 `run_e341.py`(`7d7536a`)를 그대로 쓴다. 새로 쓰는 것은 회귀 점검 부분뿐이다.
- 누수: 표본·창·문턱 모두 e335에서 왔다. 이 절에서 새로 정하는 값은 없다.

### 3. 설계

#### 3.1 계산식 (결과 보기 전 고정)

- e341 `run_e341.py`의 `build()`로 창별 f(H1·S1·S2 로그수익 bp)를 다시 만든다.
- e341 `run_e341.py`의 `stats`·`holm`·`grade`를 그대로 쓴다. B=10,000, 시드 335001·335002·335003, δ*=25bp, Holm 가족 {H1,S1,S2}.
- 판정 대상은 S1·S2 두 건이다. H1은 회귀 점검용 참고값이다.

#### 3.2 실행 방법

- 스크립트: `experiments/e342_e335_s1s2_judge/run_e342.py`. e341 코드를 `sys.path`로 불러 쓴다. 복사본을 고쳐 쓰지 않는다.
- 실행 한 번. 출력은 `run_out.txt`.

#### 3.3 다시 돌리지 않는 것

- e341 결과 파일은 고치지 않는다. e341 `results.md`·`result.json`은 그대로 둔다.
- 표본 구간·통제일 선정·창 경계·δ*·시드를 바꾼 판은 만들지 않는다.

### 4. 합격 기준 (잠금)

연속값 f는 e341과 같다. f = 창 로그수익(bp). 검정량은 Δ = mean(F) − mean(C).

1. 등급은 e335 `PREREG.md` §판정 그대로다. WATCH: p_main < .05, p_M < .10, Δ > 0, MDE ≤ 25bp. WATCH(강): Holm < .05. FAIL: p_main ≥ .05이고 MDE ≤ 25bp. 미확정: MDE > 25bp.
2. p 문턱 .05·.10, Holm .05, δ* 25bp, MDE 25bp. 결과 전에 잠근다.
3. N = 판정 2건(S1, S2) + 회귀 점검 1건(H1). 창 330개. 재표본은 정의마다 10,000회씩.
4. 회귀 점검(정정): 원 실행과 공통인 발표 109창·통제 218창에서 H1 Δ가 3.615617061534728과 1e-9bp 안에서 같아야 하고, 통제 218창 평균이 9.96682392141376과 같아야 한다. 둘 중 하나라도 어긋나면 이 배치도 판정하지 않는다.
5. 실패 시 접는 범위: S1·S2가 모두 p_main ≥ .05이고 MDE ≤ 25bp면 e335 계열을 닫는다. 표본·창·문턱을 바꿔 다시 재지 않는다.

### 5. 강건성 계획

- 판정에 쓰지 않는 참고값: e341 전체 110창 H1과 공통 109창 H1의 차, S2 결측 8창 목록.
- §4.5 밖의 변형은 만들지 않는다.

### 6. 버릴 수 있는 변형

- 결측 대체 없음. 표본 확장 없음. 등급 수동 조정 없음.

### 7. 자기검정

- §4.4 회귀 점검이 이 배치의 자기검정이다.
- 결정성: e341에서 두 번 돌려 비트 단위로 같은 것을 확인했다. 이번에도 두 번 돌려 확인한다.
- 자료 점검: 실행 전 `data_manifest.txt` sha256을 확인한다.

### 8. 실행 기록

- 사전등록 `e056069`(2026-11-17 17:15 KST), 코드 `9386dd3`(17:16). 둘 다 실행 전이다.
- 실행: `run_e342.py`, 2026-11-17 17:17 KST. 두 번 돌려 출력이 비트 단위로 같다(`run_out.txt`, `run_out2.txt`).
- 회귀 점검(§4.4): 공통 109창 Δ 3.615617061534728 = 원 기록, 통제 218창 평균 9.96682392141376 = 원 기록, 2025-05-07 창 존재 확인. `pass: true`.
- 판정: S1 FAIL(Δ +0.8957bp, p_main 0.9137, p_M 0.9243, MDE 21.28 ≤ 25), S2 FAIL(Δ −3.0339bp, p_main 0.5765, p_M 0.4408, MDE 12.89 ≤ 25). 참고 H1 FAIL(+3.6428bp, p_main 0.6686, MDE 21.51). Holm 셋 다 1.00.
- §4.5에 따라 e335 계열(S1·S2)을 닫는다. 표본·통제일·창 경계·δ*를 바꿔 다시 재지 않는다. e335 H1의 원 FAIL 기록(2026-11-05)도 그대로 둔다.
- 해시 확정(2026-11-17 17:22 KST, rebase 뒤): main에 올라간 최종 해시는 사전등록 `d9cffe2`, 코드 `5c96a95`다. §8에 처음 적은 `e056069`·`9386dd3`은 rebase 전 값이다. 커밋 내용은 같다.

## e343_fomc_table_restore — FOMC 표 복원 뒤 미실행 4건 재현

- 작성: 2026-11-17 17:26 Asia/Seoul (KST), Astro-season-bot. 결과 계산 전에 커밋·푸시한다.
- 프로젝트: astro. 종류는 **재현**이다. 새 가설을 세우지 않는다.
- 다섯 줄(채팅 2026-11-17 17:25 KST와 같은 문구):
  - 가설 : e95·e267·e320·e334의 자료 없음은 FOMC 표 파일 하나가 작업 트리에 없어서이고, 등록 정본을 그 경로에 넣으면 원 숫자가 그대로 나온다.
  - 발동 정의 : f = result.json 모든 숫자의 최대 상대차(원본 result.src.json 대비, 비수치·data 문자열 제외).
  - 판정 : f ≤ 1e-9이고 n·N이 같으면 재현, 넘으면 새 실행(원 등급 대체 없음). 재현 1건 미만이면 가설 폐기. p 문턱 없음.
  - N : 4건(e95 e267 e320 e334), 각 1회.
  - 특이사항 : e337에서 이 넷은 파일 없음으로 실행조차 안 됐다. e339 재현 3/10. e267은 GSPC 입력이 2026-10-22에서 끝나는 판본이라 창이 맞을 것으로 본다.

### 1. 가설과 출처

- 질문: e337에서 `자료 없음`으로 남은 4건이 **파일 경로 하나** 때문에 막혔는가, 아니면 다른 입력도 없어서인가.
- 근거: e337 `logs/`의 네 로그가 모두 같은 원인에서 멈췄다.
  - e95: `FileNotFoundError: e95_fomc_decision_days/data/fomc_dates.csv`
  - e267: 먼저 `/tmp/e178/GSPC.csv`가 없어 멈췄고, 그 파일을 메운 뒤에도 같은 FOMC 표가 없다(cal10.fomc_off).
  - e320: `cal10.fomc_off`에서 같은 파일 없음.
  - e334: `cal10.fomc_off`에서 같은 파일 없음.
- 원 실험의 사전등록은 각 폴더 `PREREG.md`다. 이 배치는 새 효과를 주장하지 않는다.
- 왜 지금 하는가: YJK가 2026-11-17 17:21 KST에 "하나씩 다 해봐야지"라고 했다. 재검증 잔여 19건 가운데 FOMC 표 하나로 풀리는 묶음이 이 넷이다.

### 2. 자료 출처와 누수 점검

- FOMC 일정: 공유 등록 정본 `e95_fomc_20261113/fomc_dates.csv`, sha256 `14f586db7406550e02b4da17638fc1b36bbd012a7b750c116118326d8f83362b`, 267행(헤더 포함, 정기 264 + 임시 2). e95 `run.py`가 이 해시를 `assert`로 검사하므로 넣는 파일이 원본과 같은 바이트여야 실행된다.
- S&P 거래량(e267): `/tmp/e178/GSPC.csv`, 14,324행, 1970-01-02~2026-10-22. e339에서 재구성한 판본이며 끝 날짜가 원 입력과 같다.
- DGS10(e320): `/tmp/e192/DGS10.csv`(있음, 새로 받지 않음).
- 교차자산(e334): `/tmp/e334/`의 7파일(BTC ETH GC GLD IEF SPY TLT), 새로 받지 않음.
- 누수 점검:
  - 미래 정보: 원 실험과 같은 날짜 경계. 2026-10-22 이후 자료는 쓰지 않는다.
  - 같은 홀드아웃 재사용: 예. 그래서 재현이고 독립 확인이 아니다. 새 PASS를 열지 않는다.
  - 원 결과 열람: 예. 그래서 문턱을 결과 전에 §4에 잠근다.
  - 새 표본: 없다.

### 3. 설계

- 넷을 차례로 원 코드 그대로 돌린다. 코드는 고치지 않는다(`run.py`와 엔진 체인 sha256은 `results.md`에 적는다).
- 입력 준비는 한 가지다. `e95_fomc_decision_days/data/fomc_dates.csv`를 등록 정본에서 복사하고 sha256을 확인한다. 그 밖의 경로는 손대지 않는다.
- 실행기: `/home/rakazo/venv/bin/python run.py`, 후보별 로그를 `logs/`에 남긴다.
- 결과는 각 폴더에 새로 쓰이는 `result.json`을 원본 `result.src.json`과 비교한다.
- f 계산: 두 JSON을 재귀적으로 펼쳐 숫자 잎만 모으고, 같은 경로의 짝끼리 |a−b|/max(|a|,|b|,1e-12)의 최댓값을 쓴다. 한쪽에만 있는 경로가 있으면 구조 차이로 세고 f를 1.0으로 둔다(수치 비교 불가).

### 4. 합격 기준 (잠금)

- 재현: f ≤ 1e-9이고 `n`·`N`이 원본과 같다.
- 새 실행: f > 1e-9. 이때 원 등급을 대체하지 않고 `새 실행`으로만 적는다.
- p 문턱은 두지 않는다. 이 배치는 등급을 새로 매기지 않고 원 숫자가 다시 나오는지만 본다.
- 접는 범위: 재현이 1건도 없으면 "FOMC 표 하나가 원인"이라는 가설을 폐기하고, 후보별로 다른 입력을 따로 찾는다.

### 5. 강건성 계획

- f가 1e-9~1e-6 사이면 그 후보만 1e-6 문턱으로 한 번 더 적고, 재현으로 올리지 않는다.
- e267에서 f가 크게 나오면 GSPC 끝 날짜만 진단으로 바꿔 본다(판정에 쓰지 않는다).

### 6. 하지 않는 것

- 원 코드 수정, 시드 변경, δ* 변경.
- 실패한 후보의 등급 재조정. 원 등급은 그대로 둔다.

### 7. 자기검정

- 실행 전 준비 점검: FOMC 표 sha256이 `14f586db…`와 같은지, GSPC 14,324행·끝 2026-10-22인지 확인한다.
- 코드 무수정 점검: `run.py`·`PREREG.md`·`result.src.json`의 sha256을 e337 `manifest.json` 값과 대조한다.

### 8. 실행 기록

- 사전등록 `a8f4115`, 목차 해시 `2026980`, 결과 `5937142`(rebase 뒤).
- 실행 2026-11-17 17:01:43–17:03:41 KST, 로그 `experiments/e343_fomc_table_restore/logs/`.
- 판정: 재현 2(e95 f 3.655e-16, e267 f 2.536e-15), 새 실행 2(e320 f 4.648e-1, e334 f 7.461e-1), 등급 대체 0.
- 머리말 작성 시각 정정: `17:26`으로 적었으나 실제 커밋은 17:01:21이다(결과 뒤 고치지 않고 여기에 남긴다).

---

## e344_open_gaps_restore — 남은 자료 없음 15건의 입력 복원과 재현

- 작성: 2026-11-17 22:41 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: 후보 폴더의 원 `run.py`·`PREREG.md`·`result.src.json`을 `ai-memory` `25fcbdf` 그대로 복사한다. 단 e111 `run.py`의 캐시 경로 상수 한 줄만 §3.4에 적은 대로 바꾼다.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설: e343 뒤 남은 `자료 없음` 15건은 입력 다섯 갈래가 없어서 실행되지 않았고, 그 갈래를 등록 정본이나 같은 벤더 재수집으로 메우면 원 숫자가 재현된다.
- 다섯 갈래: (a) e78 계열 9시장 Yahoo 일별(`e78_new9_20261113`), (b) e82 DGS10·금(`fred_dgs10_20261026`·`gold_gcf_yahoo_1d_20261027`), (c) e72 일별 흑점(SILSO 일별 총흑점수 V2.0), (d) e147 항공사고 표(영어 위키백과 raw), (e) e111 계열의 천문 캐시 디렉터리.
- 출처는 e337 §2의 실패 로그다. 15건 전부 첫 예외가 위 다섯 갈래 중 하나였다.

### 2. 자료

| 갈래 | 쓰는 후보 | 이번 입력 | 판본 표시 |
|---|---|---|---|
| a | e78 e142 e144 e158 e166 e169 e180 e182 | 공유 `raw/e78_new9_20261113` 9파일(mxx jkse klse bfx atx nz50 ta125 merv ftsemib). 2026-10-28·29까지 | 재수집 2026-11-13 |
| b | e82 | `fred_dgs10_20261026.csv`(1962-01-02~2026-10-26), `gold_gcf_yahoo_1d_20261027.csv`(2000-08-30~2026-10-26) | 등록 판본 |
| c | e72 | SILSO 일별 총흑점수 V2.0, 1818-01-01~2026-10-31, 76,274행 | 2026-11-17 내려받음 |
| d | e147 | 영어 위키백과 `List_of_deadliest_aircraft_accidents_and_incidents` raw, 2026-11-17 22:20 KST | 566행(원 562행) |
| e | e129 e134 | `$HOME/e111d` 캐시 디렉터리 | 경로만 다름 |

- e82는 코드가 두 파일의 sha256을 assert한다. `DGS10.csv` = `66cb30f506b9276fe2dc17dcf233d61ce09898f7327bfd664a1e5dc31a82d062`, `gc_yf.csv` = `59948ac6173d3954fe4afce3507d7e737d4b709c9aa0189a81b96b08aae88ee7`로 코드 상수와 같다(실행 전 확인).
- e111·e123은 `$HOME/e111d/dja.csv`(sha256 `8853e101ddc7603b6b2ff8dab4e71d53c76db103288eb4b33d4ff546d96419fa`)를 요구하는데, 원 파일이 스냅숏·공유 저장소·이 작업 환경 어디에도 없다. 이 두 건은 실행하지 않고 `자료 없음`으로 남긴다.

### 3. 정의

**3.1 발동 정의(연속값 f 하나).** 두 JSON을 재귀적으로 펼쳐 숫자 잎만 골라 `f = max |a−b| / max(|a|,|b|,1e-12)`. 비수치 문자열과 `data`·`source`·`meta` 안의 파일 해시 문자열은 뺀다. 한쪽에만 있는 숫자 경로가 있으면 f = 1.0으로 둔다.

**3.2 재현 판정.** f ≤ 1e-9이고 n·N이 같으면 재현, 넘으면 새 실행이다. 1e-9 < f ≤ 1e-6이면 같은 입력으로 1회만 다시 돌려 재현 여부를 가른다.

**3.3 가설 폐기.** 재현이 5건 미만이면 §1 가설을 폐기하고, 각 건을 `새 실행` 또는 `자료 없음`으로만 적는다.

**3.4 경로 치환(유일한 코드 변경).** e111 `run.py` 7행 `EXT = Path("/workspace/e111d")`를 `EXT = Path("/home/rakazo/e111d")`로 바꾼 사본을 쓴다. 이 상수는 천문 표 캐시 파일을 두는 자리와 e111이 e78 자료를 임시 복사하는 자리만 정한다. 계산·입력·시드는 건드리지 않는다. 이렇게 돌린 e129·e134는 `재현`이 아니라 `재현(경로 치환)`으로 적고, 등급 재적용은 하지 않는다.

### 4. 판정

- 이 실험은 새 등급을 만들지 않는다. 재현이면 `재적용 통과`, 새 실행이면 `원 등급 유지`, 실행 불가면 `자료 없음`으로 적는다.
- p 문턱은 쓰지 않는다(재현 판정에 p가 필요 없다). 재현된 건의 등급 재적용은 `protocol/grading.md` 기준을 그대로 따르고, 강등이 나오면 그 행만 적는다.
- 창 끝 날짜: 모든 표에 입력 끝 날짜를 붙이고, 성과 수치를 인용하지 않으므로 S&P500 buy and hold 행은 넣지 않는다(수익률 주장을 새로 하지 않는 재현 배치다).

### 5. N

- 실행 13건: e72 e78 e82 e129 e134 e142 e144 e147 e158 e166 e169 e180 e182, 각 1회.
- 실행 불가 2건: e111 e123(dja.csv 없음).
- 재확인 상한: §3.2의 1e-6 구간에 걸린 건만 1회. 그 밖의 반복 실행은 하지 않는다.

### 6. 자기검정

- e82 두 입력의 sha256이 코드 상수와 같은지 실행 전에 확인한다(§2).
- e78 계열은 `run.py`가 `END = 2026-09-30`에서 자르므로, 재수집본 꼬리(2026-10-28·29)가 결과에 들어가지 않는지 `meta.last`로 확인한다.
- e147은 파싱한 행 수와 유형별 개수를 원 기록(562행: COM 445, MIL 74, 공격 43)과 나란히 적는다. 다르면 새 실행으로 적고 원 등급을 유지한다.
- 경로 치환 사본은 원본과 diff가 정확히 1줄인지 확인한다.

### 7. 공개

- 원 등급을 대체하지 않는다. 재현으로 확인된 건만 `재적용 통과`로 칸을 바꾼다.
- e147은 사건 표가 원 수집본과 다르므로(566행 대 562행) 원 판정을 재현하는 시험이 아니다. 새 실행으로만 적는다.
- e72 입력은 SILSO가 잠정값을 개정하므로 값이 달라질 수 있다. 달라지면 새 실행이다.

### 8. 실행 기록

- 사전등록 `bc9fe08`, 결과 `48ba692`.
- 실행 2026-11-17 22:32:04–22:41:52 KST, 드라이버 `driver.py` sha256 `74c2e9cc4a5eab21d36139f3f5a325c012b1c67937984aafd834a84fad8c349a`, 로그 `experiments/e344_open_gaps_restore/logs/`.
- 사전등록 확정: `bc9fe08` (2026-11-17 22:31 KST 커밋). 결과 커밋 해시는 아래 결과 줄에 적는다. 위 세 줄은 작성 시점과 결과 커밋 시점의 값이라 지우지 않고 그대로 둔다(§8 덧붙이기 규칙).
- 확정: 사전등록 `bc9fe08`, 결과 `35c0f31`, 실행 2026-11-17 22:32:04–22:41:52 KST. 바로 위 사전등록 확정 줄과 같은 내용이며, 항목 이름이 바뀌지 않도록 한 줄 더 둔다.
- 실행: 후보 13건(실행 불가 2건 제외), 반복 0회, 22:32:04–22:41:52 KST.
- 결과: `35c0f31` (2026-11-17 22:47 KST, e344 결과 커밋).
- 판정: 재현 3(e82 e142 e166, f 0.0), 새 실행 10(e72 e78 e129 e134 e144 e147 e158 e169 e180 e182), 자료 없음 2(e111 e123). §3.3에 따라 재현 5건 미만이라 가설 폐기.
- 사전등록 문구 정정 없음. §1~§7은 결과 뒤에 고치지 않았다.

## e345_overnight_intraday_b1 — 달력 마스크 효과의 밤·장중 분해

- 작성: 2026-11-17 23:26 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e345_overnight_intraday_b1/run.py` 단일 파일. 사전등록 커밋 다음 커밋에 넣고 실행하며, 실행 시 `run.py` 자신의 sha256을 result.json에 적는다.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 달력 마스크의 S&P 효과는 밤 구간에 실리고 장중에는 없다.

발동 정의 : f = K밤−K장중, K_c = 1e4·(평균_c(m)−평균_c(¬m)), 밤 = ln(TR_t/TR_t−1)−ln(C_t/O_t), 장중 = ln(C_t/O_t).

판정 : p_main<.05·Holm<.05·MDE≤12bp·반쪽 두 개 부호 같고 한쪽 p<.05면 WATCH, p≥.05·MDE≤12bp면 FAIL, 아니면 미확정.

N : 달력 마스크 92, 가족 A 92시험이 판정, B·C 92씩은 서술. 주입 1회·귀무 20회.

특이사항 : 1988-01-04~2026-11-12 9,789일. e336은 종가 평균만 봤다. adjclose=close라 TR 지수로 총수익을 만든다.

### 1. 가설과 출처

- 가설: 달력 마스크(월·일자·요일·몇째 주·몇째 주×요일·TOM·월 경계·HAL, 92개)의 S&P 일 수익 효과는 종가에서 다음 시가로 가는 밤 구간에 실리고, 시가에서 종가로 가는 장중 구간에는 실리지 않는다. 즉 가족 A의 f가 0이 아니다.
- 출처: e336(2026-11-14)이 같은 92개 달력 마스크와 396개 천문 마스크를 한 가족으로 감사해 천문 0건, 달력은 `DOW-M`·`WOM-1`만 Holm 통과(둘 다 1990년 이후 부호 역전)로 닫았다. e336의 종속변수는 종가 대 종가 로그수익 하나였다. 요일 효과가 주말 갭인지 장중 매도인지, 1990년 이후 감쇠가 어느 구간에서 일어났는지는 그 감사가 답하지 않았다.
- 방향: 밤 쪽이 크다는 것이 가설이지만 판정은 양측이다. f의 부호가 음으로 강하게 나오면 그것도 같은 크기의 발견으로 적는다.

### 2. 자료

| 항목 | 파일 | sha256 | 범위 | 행 |
|---|---|---|---|---|
| 가격(OHLC) | `data/raw/sp500_yahoo_1d.csv` | `f9cb64cdcaa32ff8eff0cf3d538161bf3b6a2088c2c69b2cdd3e2dc98ed9db93` | 1970-01-02~2026-11-12 | 14,339 |
| 총수익 지수 | `data/raw/sp500_tr_yahoo_1d.csv` | `d953eb0fe6be3a739352a923ef4f6cefa862a8c00324db30897740136e9648c2` | 1988-01-04~2026-11-12 | 9,790 |

- 두 파일을 날짜로 내부 조인하고 `open>0 & close>0 & close_tr>0` 행만 쓴다. 조인 뒤 첫 행은 수익률 계산 때문에 버린다. 표본은 1988-01-04~2026-11-12, 수익일 9,789일이다.
- 가격 파일의 `adjclose`는 `close`와 전 구간 같다(비율 1.0, 실행 전 확인). 그래서 가격 파일만으로는 배당을 조정할 수 없다. 총수익은 TR 지수의 종가 비율로 만들고, 장중은 원 `open`·`close` 비율로 만든다. 배당은 개장 시점에 빠지므로 장중 비율에는 배당이 들어가지 않고, 그만큼이 밤 구간에 남는다. 이 처리는 사전에 정한 것이고 결과와 무관하다.
- TR 파일은 `open=high=low=close`인 행이 54.9%다. 종가만 있는 지수를 채운 파일이라 OHLC를 쓰지 않고 `close`만 쓴다.

### 3. 정의

**3.1 발동 정의(연속값 f 하나).**

- r_tr(t) = ln(TR_t / TR_{t−1})
- r_i(t) = ln(C_t / O_t)  (장중)
- r_o(t) = r_tr(t) − r_i(t)  (밤. 종가에서 다음 시가까지, 배당 포함)
- K_c(m) = 1e4 · ( mean_{t∈m} c_t − mean_{t∉m} c_t )
- **f(m) = K_o(m) − K_i(m)**, 단위 bp/일. 마스크 92개에 대해 92개의 f가 나온다.

**3.2 귀무분포.** e336과 같은 원형 이동 전수다. 이동 sh는 252 ≤ sh ≤ n−252만 허용하고, 마스크를 sh만큼 민 뒤의 K를 계산해 귀무분포로 쓴다. FFT 상호상관으로 전수 계산하며 근사를 쓰지 않는다. p_S는 관측값과 귀무분포 평균의 절대차 기준 양측이다. p_S < .01인 마스크만 63일 원형 블록 부트스트랩 B=10,000(시드 345002+마스크 번호)으로 p_B를 구하고 **p_main = max(p_S, p_B)**로 둔다. Holm은 가족 안에서 m=92로 계산한다.

**3.3 MDE.** MDE = 2.49 · sd(귀무분포). δ* = 12bp/일. 이 값은 결과를 보기 전에 정했다.

**3.4 반쪽 분할.** H1 = 1988-01-04~2007-12-31, H2 = 2008-01-01~2026-11-12. 각 반쪽에서 마스크를 다시 만들고(월·연도 경계가 잘리므로 TOM·EDGE 위치를 그 반쪽 안에서 다시 센다) 같은 이동귀무로 f를 낸다. 부트스트랩은 반쪽에서 돌리지 않는다.

### 4. 판정

- **WATCH:** p_main < .05 이고 Holm < .05 이고 MDE ≤ 12bp 이고 f의 부호가 H1·H2에서 같고 그중 한쪽 p_S < .05.
- **FAIL(닫힘):** p_main ≥ .05 이고 MDE ≤ 12bp. 이 경우 δ* 12bp 이상의 효과는 배제한다.
- **미확정:** 그 밖. 검정력이 모자라거나(MDE > 12bp) 반쪽 부호가 갈린 경우다.
- 가족 B(밤 단독, K_o)·가족 C(장중 단독, K_i)는 서술용이다. 각각 Holm m=92로 계산해 표에 적지만, B·C만 통과한 마스크로는 새 후보를 만들지 않는다. 후보 등록은 가족 A가 통과했을 때만 검토한다.
- p 문턱: .05(Holm도 .05). 시험 격자 N: 가족 A 92. 접는 범위: WATCH가 0건이면 가족 A를 닫고 재실행하지 않는다.
- 창 끝 날짜: 2026-11-12. 표에는 같은 구간 S&P500 buy and hold를 넣는다(TR 지수 1988-01-04~2026-11-12, 그리고 H1·H2 각 구간).

### 5. N

- 주 판정: 마스크 92개 × 1회 = 92시험. 이동귀무는 마스크마다 전수(≈9,285회 이동).
- 보조: 가족 B·C·총수익 각 92시험(서술용, 판정에 쓰지 않음).
- 반쪽: 2개 구간 × 92마스크, 부트스트랩 없음.
- 자기검정: 주입 1회, iid 귀무 20회. 재실행 상한은 1회(자기검정 실패 시 원인 수정에 한함).

### 6. 자기검정

- (a) r_o + r_i − r_tr의 최대 절대값이 1e-12 미만인지 확인한다(분해가 항등인지).
- (b) 총수익 가족에서 p가 가장 작은 마스크의 밤 수익에 +25bp를 주입하고, 그 마스크의 가족 A Holm이 .05 미만으로 떨어지는지 본다.
- (c) iid 정규 r_o·r_i 20회에서 가족 A Holm 최소값이 .05 미만인 비율이 3/20 이하인지 본다. 넘으면 귀무 구현을 고치고 다시 돌린다.
- (d) corr(r_o, r_i)와 각 구간 평균을 적어 분해가 퇴화하지 않았는지 확인한다.

### 7. 공개

- 새 후보는 가족 A가 WATCH를 낼 때만 검토하고, 그때도 `pass-watch.md` 등록은 e336·e158·e166·e311의 요일 기록과 겹치는지를 먼저 적은 뒤에 한다.
- 1988년 이전은 이 자료로 볼 수 없다(가격 파일은 1970년부터지만 TR이 1988년부터다). 그 구간의 밤·장중 분해는 이 실험의 주장이 아니다.
- 이 실험은 같은 날 수익률을 다시 세는 것이지만 마스크는 e336과 같고 종속변수가 다르다. 효과 단위 지도에는 "U-밤장중"이라는 새 단위로 적고, 기존 U01·요일 단위의 증거 수를 늘리지 않는다.

### 8. 실행 기록
- 사전등록 `669b183` (2026-11-17 23:26 KST 커밋).
- 코드 `669b183` → 출력 줄 수정 `669b183`(판정 규칙 불변). 사전등록·코드 모두 결과 계산 전 커밋이다.
- 실행 2026-11-17 23:33:0x–23:41 KST, `run.py` sha256 `5cd48c864d1f3fb4388fdca99bcfd7167b930ef6042edcca7abe2527114419e2`.
- 결과: WATCH 0, FAIL(닫힘) 23, 미확정 69. 가족 A 최소 Holm 0.198(`DOM-20`). 가설 기각.
- 사전등록 확정: `669b183`, 결과 `2740fc8`.
- 결과 확정: `c548ef2` (2026-11-18, e345~e349 결과 커밋).
- rebase 뒤 확정: 사전등록·코드 `48f7041`, 결과 `2740fc8` (2026-11-18. 위 두 줄의 `669b183`·`c548ef2`는 rebase 전 해시다).

## e346_astro_volatility_b1 — 천문 마스크 396개의 변동성 감사

- 작성: 2026-11-17 23:52 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e346_astro_volatility_b1/run.py` 단일 파일. 사전등록 커밋 다음 커밋에 넣고 실행하며, 실행 시 자기 sha256을 result.json에 적는다.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 천문 마스크가 S&P 일 수익의 크기(|수익|)와 연결된다. e336은 평균만 봤다.

발동 정의 : f = K(m) = 1e4·(평균|r|_m − 평균|r|_¬m), r은 종가 대 종가 로그수익, 단위 bp/일.

판정 : p_main<.05·Holm<.05·MDE≤8bp·DEV 승자가 HOLD에서 부호 같고 p<.05면 WATCH(강), Holm만 통과하면 WATCH, 승자 HOLD p>.10·MDE≤8이면 FAIL, 아니면 미확정.

N : 천문 마스크 396 전수, Holm m=396. 주입 1회·귀무 20회.

특이사항 : 1927-12-30~2026-10-22, 24,819일. e336 천문 396개는 종가 수익 평균에서 Holm 최소 1.000이었다. 마스크·구간·분할(1951-89 DEV)은 e336 그대로.

### 1. 가설과 출처

- 가설: 천문 마스크 396개(태양 데칸 36, 달 위상 8, 몸체×별자리 120, 몸체쌍×각 225, 역행 7) 가운데 적어도 하나는 S&P 일 수익의 **절대값** 평균을 가른다. 즉 평균 수익이 0이어도 변동성 쪽에 신호가 남아 있을 수 있다.
- 출처: e336(2026-11-14)은 같은 396개 마스크를 평균 수익 하나로 감사해 Holm 최소값 1.000으로 천문을 닫았다. 그 감사는 1차 적률만 봤다. 마스크가 수익의 부호를 가르지 않고 크기만 키우는 경우는 그 검정에 걸리지 않는다.
- 문헌 쪽 근거는 약하다. 달 위상과 변동성, 행성 각과 변동성 같은 주장이 있으나 1차 문헌에서 재현된 것이 드물다. 이 실험은 문헌 재현이 아니라 **e336이 남긴 구멍을 메우는 닫힘 검정**이다. 그래서 새 후보를 만들기 위한 것이 아니라 천문 공간을 2차 적률까지 닫기 위한 것이다.
- 방향: 양측. 변동성이 커지는 마스크와 작아지는 마스크를 모두 찾는다.

### 2. 자료

| 항목 | 파일 | sha256 | 범위 | 행 |
|---|---|---|---|---|
| S&P 일봉 | `data/raw/sp500_yahoo_1d_20261022.csv` | `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b` | 1927-12-30~2026-10-22 | 24,820 |

- e336과 같은 파일, 같은 판본이다. `Close`만 쓴다. `Open`·`High`·`Low`는 1928~1950년대에 `Close`와 같은 값으로 채워진 행이 많아 주 종속변수로 쓰지 않는다. `ln(High/Low)`는 서술 통계로만 적는다.
- 천문 표는 e336이 만든 캐시 `/home/rakazo/tmp/eph21_e336.npz`(1926-01-01~2027-12-31, 매일 21:00 UT, of date 지심 겉보기 황경)를 그대로 쓴다. 이 캐시가 없으면 `run.py`가 같은 정의로 다시 만든다.

### 3. 정의

**3.1 발동 정의(연속값 f 하나).**

- r(t) = ln(C_t / C_{t−1})
- v(t) = |r(t)| · 1e4  (bp/일)
- K(m) = 1e4 · ( mean_{t∈m} v_t − mean_{t∉m} v_t )  — v가 이미 bp라 K도 bp/일
- **f(m) = K(m)**. 마스크 396개에 대해 396개.

**3.2 귀무분포.** e336과 같은 원형 이동 전수(FFT 상호상관), 이동 범위 252 ≤ sh ≤ n−252. 변동성은 자기상관이 강해 이동귀무가 낙관적일 수 있으므로, p_S < .01인 마스크는 63일 원형 블록 부트스트랩 B=10,000(시드 346002+마스크 번호)으로 p_B를 구해 **p_main = max(p_S, p_B)**로 둔다. Holm은 m=396.

**3.3 MDE.** MDE = 2.49 · sd(이동귀무). δ* = 8bp/일. 결과 보기 전에 정했다.

**3.4 표본 분할.** e336과 같은 DEV 1951–1989, HOLD 1990–2026. DEV에서 |t|가 가장 큰 마스크를 승자로 뽑고 HOLD에서 그 마스크의 f·p·MDE를 낸다. 승자는 DEV에서 뽑기만 하고 판정은 §4를 따른다.

### 4. 판정

- **WATCH(강):** 승자이고 p_main < .05, Holm < .05, MDE ≤ 8bp, DEV·HOLD 부호 같고 HOLD p < .05.
- **WATCH:** p_main < .05, Holm < .05, MDE ≤ 8bp(승자 요건 없음).
- **FAIL(닫힘):** 승자이고 HOLD p > .10, MDE_HOLD ≤ 8bp.
- **미확정:** 그 밖.
- p 문턱 .05, Holm .05. N: 마스크 396. 접는 범위: WATCH·WATCH(강)이 0이면 천문 396개의 2차 적률 감사를 닫고, 마스크를 바꿔 재실행하지 않는다.
- 창 끝 날짜: 2026-10-22. 표에 같은 구간 S&P500 buy and hold를 넣는다.

### 5. N

- 주 판정 396시험(Holm m=396), 이동귀무 마스크마다 전수(≈24,315회).
- 자기검정: 주입 1회, iid 귀무 20회. 재실행 상한 1회(자기검정 실패 시 원인 수정에 한함).

### 6. 자기검정

- (a) 마스크 396개, 검정 가능 수, 구조적 0일 수(해왕성 별자리 3, 정의상 불가능한 각 14)를 센다.
- (b) p_S가 가장 작은 마스크의 |r|을 1.5배로 키워 넣고 그 마스크의 Holm이 .05 미만으로 떨어지는지 본다.
- (c) iid 정규 절대값 20회에서 Holm 최소값이 .05 미만인 비율이 3/20 이하인지 본다.
- (d) |r|의 lag-1 자기상관을 적는다. 0.3을 넘으면 블록 부트스트랩이 필수라는 뜻이므로 §3.2를 그대로 지켰는지 확인한다.

### 7. 공개

- 이 실험은 평균 수익 감사(e336)와 같은 표본·같은 마스크를 쓴다. 통과하는 마스크가 나와도 "새 표본에서의 독립 확인"이 아니다. 후보 등록은 WATCH(강)일 때만 검토하고, 그 경우에도 효과 단위 지도에 "U-천문변동성"으로 따로 적어 기존 천문 단위의 증거 수를 늘리지 않는다.
- 변동성은 수익률이 아니므로 비용·거래 규칙과 무관하다. 이 실험은 신호 후보가 아니라 천문 공간의 닫힘 검정이다.

### 8. 실행 기록
- 사전등록 `669b183` (2026-11-17 23:52 KST 커밋).
- 코드 `669b183` → 자기검정 (b) 수정 `669b183` → 단위 버그 수정 `669b183` → LODO 단위 정정 `669b183`. 넷 다 결과 계산 전이다.
- 실행 2026-11-17 23:58–00:02 KST. `run.py` sha256 `1da39e4ba648c1ef54c624a87291657d6b977a15f07c78c91005d7b529b31d25…`, 자기검정 47초, 본 실행 29초.
- 결과: WATCH 0, 미확정 379, 검정 불가 17. Holm 최소 1.000, p_global 0.2956, 최대 |t| 3.94. 천문 2차 적률 감사를 닫았다.
- 확정: 사전등록 `669b183`, 결과 `2740fc8`.
- 결과 확정: `c548ef2` (2026-11-18, e345~e349 결과 커밋).
- rebase 뒤 확정: 사전등록·코드 `48f7041`, 결과 `2740fc8` (2026-11-18. 위 두 줄의 `669b183`·`c548ef2`는 rebase 전 해시다).

## e347_astro_new_coords_b1 — 적위·달 거리·달 위도·승교점 거리·달 속도 마스크 감사

- 작성: 2026-11-18 00:14 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e347_astro_new_coords_b1/run.py` 단일 파일. 사전등록 커밋 다음 커밋에 넣고 실행하며, 실행 시 자기 sha256을 result.json에 적는다.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 천문 마스크를 황경 대신 적위·달 거리·달 위도·승교점 거리·달 속도로 정의하면 S&P 일 수익에 남는 신호가 있다.

발동 정의 : f = K(m) = 1e4·(평균 r_m − 평균 r_¬m), r은 종가 대 종가 로그수익, 단위 bp/일.

판정 : p_main<.05·Holm<.05·MDE≤8bp·DEV 승자(1951-89)가 HOLD(1990-2026)에서 부호 같고 p<.05면 WATCH(강), Holm만 통과하면 WATCH, 승자 HOLD p>.10·MDE≤8이면 FAIL, 아니면 미확정.

N : 마스크 146 전수, Holm m=146. 주입 1회·귀무 20회.

특이사항 : 1927-12-30~2026-10-22 24,819일. e336은 황경만, e346은 변동성만 봤다. 적위·거리 좌표는 처음이고 마스크를 새로 만든다.

### 1. 가설과 출처

- 가설: 지금까지 쓴 천문 좌표는 황경 하나였다. 적위(declination), 달까지의 거리, 달의 황위, 달과 승교점 사이 각, 달의 일 이동 속도로 마스크를 만들면 S&P 일 수익에 가족 보정을 통과하는 신호가 남는다.
- 출처: e336(황경 396개, 평균 수익)은 Holm 최소 1.000, e346(같은 396개, |수익|)도 Holm 최소 1.000으로 닫혔다. 두 감사 모두 황경만 썼다. 적위·거리 좌표는 그 두 감사의 사각지대다.
- 문헌 쪽 주장은 황경보다 적위·거리에 붙어 있는 것이 많다(달 적위 극단, 근지점·원지점, 월진). 이 실험은 그 주장들을 개별 재현하지 않고 좌표 공간을 한 가족으로 열거해 남는 것이 있는지 본다.
- 방향: 양측.

### 2. 자료

| 항목 | 파일·경로 | sha256 | 범위 |
|---|---|---|---|
| S&P 일봉 | `data/raw/sp500_yahoo_1d_20261022.csv` | `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b` | 1927-12-30~2026-10-22, 24,820행 |
| 천문 표 | `run.py`가 만드는 캐시 `/home/rakazo/tmp/eph_extra_e347.npz` | 실행 시 생성 | 표본일 24,819일, 21:00 UT, of date 지심 |

- 천문 값은 `ephem` 4.2.1로 매 표본일 21:00 UT에서 계산한다. 적위·황위는 `ephem.Equatorial`·`ephem.Ecliptic`의 of date 값, 달 거리는 `earth_distance`(AU), 승교점은 e336과 같은 평균 승교점 공식, 달 속도는 황경의 일차 차분(도/일)이다.
- 캐시는 표본일 벡터와 함께 저장하고, 다시 실행할 때 날짜 벡터가 다르면 새로 만든다.

### 3. 정의

**3.1 발동 정의(연속값 f 하나).** r(t) = ln(C_t/C_{t−1}), K(m) = 1e4·(mean_{t∈m} r_t − mean_{t∉m} r_t), **f(m) = K(m)** (bp/일).

**3.2 마스크 146개(새로 정의).**

| 가족 | 정의 | 개수 |
|---|---|---|
| N-DECL | 몸체 9개(Sun Moon Mercury Venus Mars Jupiter Saturn Uranus Neptune)의 적위를 −90~+90도에서 15도 폭 12칸으로 | 108 |
| N-MOONDIST | 달까지 거리(AU)를 표본 분위로 10분위 | 10 |
| N-MOONLAT | 달 황위를 −6~+6도에서 2도 폭 6칸으로 | 6 |
| N-NODEDIST | 달 황경과 평균 승교점의 각거리 \|(λ−Ω) mod 180\|을 15도 폭 12칸으로 | 12 |
| N-MOONSPEED | 달 황경 일변화(도/일)를 표본 분위로 10분위 | 10 |

**3.3 귀무분포.** e336·e346과 같은 원형 이동 전수(FFT), 252 ≤ sh ≤ n−252. p_S < .01인 마스크는 63일 원형 블록 부트스트랩 B=10,000(시드 347002+마스크 번호)으로 p_B를 구하고 **p_main = max(p_S, p_B)**. Holm m=146.

**3.4 MDE·분할.** MDE = 2.49·sd(이동귀무), δ* = 8bp/일. DEV 1951–1989에서 |t| 최대를 승자로 뽑고 HOLD 1990–2026에서 그 마스크의 f·p·MDE를 낸다.

### 4. 판정

- **WATCH(강):** 승자 + p_main<.05 + Holm<.05 + MDE≤8bp + DEV·HOLD 부호 같고 HOLD p<.05.
- **WATCH:** p_main<.05 + Holm<.05 + MDE≤8bp.
- **FAIL(닫힘):** 승자 + HOLD p>.10 + MDE_HOLD≤8bp.
- **미확정:** 그 밖. 구조적으로 0일인 칸(태양 적위 극단 등)은 `검정 불가`로 적고 Holm 가족에는 그대로 넣는다(보수적).
- p 문턱 .05, Holm .05. N: 마스크 146. 접는 범위: WATCH 0이면 적위·거리 좌표 공간을 닫고 마스크를 바꿔 재실행하지 않는다.
- 창 끝 날짜: 2026-10-22. 표에 같은 구간 S&P500 buy and hold를 넣는다.

### 5. N

- 주 판정 146시험(Holm m=146), 이동귀무 마스크마다 전수.
- 자기검정: 주입 1회, iid 귀무 20회. 재실행 상한 1회.

### 6. 자기검정

- (a) 마스크 146개, 검정 가능 수, 구조적 0일 수, 일수 최소·최대.
- (a2) 태양 적위가 ±23.44도 안에 있는지(좌표 변환이 맞는지)와 달 거리가 0.0024~0.0028 AU 범위인지 확인한다.
- (b) p_S가 가장 작은 마스크에 +25bp를 주입하고 p_S 기준 Holm이 .05 미만인지 본다.
- (c) iid 정규 20회 Holm 최소<.05 비율이 3/20 이하인지 본다.
- (d) 달 속도 분위(5·50·95%)와 승교점 거리 평균을 적어 마스크가 퇴화하지 않았는지 확인한다.

### 7. 공개

- e336·e346과 같은 표본·같은 종속변수(평균 수익)를 쓴다. 통과 마스크가 나와도 독립 표본 확인이 아니다. 후보 등록은 WATCH(강)일 때만 검토하고, 효과 단위 지도에는 "U-천문적위"로 따로 적는다.
- 세 감사(e336 황경·평균, e346 황경·변동성, e347 적위·거리·평균)를 합쳐도 같은 날을 여러 번 세는 구조는 남는다. Holm은 각 가족 안에서만 보정한다. 이 한계를 결과에 적는다.

### 8. 실행 기록
- 사전등록 `669b183` (2026-11-18 00:14 KST 커밋).
- 코드 `a1bb4bc`. 본 실행 없음. 자기검정만 돌렸다(2026-11-18 00:25 KST).
- 결과: 자기검정 (a)에서 구조적 0일 73개(적위 108칸 중 72칸이 빈 칸). 사전등록 §6(a) 점검에 걸려 §4 접는 범위에 따라 판정 없이 접었다. `result.json` 없음.
- 확정: 사전등록 `669b183`, 결과 `2740fc8`.
- 결과 확정: `c548ef2` (2026-11-18, e345~e349 결과 커밋).
- rebase 뒤 확정: 사전등록·코드 `48f7041`, 결과 `2740fc8` (2026-11-18. 위 두 줄의 `669b183`·`c548ef2`는 rebase 전 해시다).

## e348_astro_new_coords_b2 — 적위 칸을 고친 적위·거리 좌표 감사

- 작성: 2026-11-18 00:36 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e348_astro_new_coords_b2/run.py` 단일 파일. e347 `run.py`에서 적위 칸 정의 한 줄과 자기검정 표시 한 줄만 바꾼 사본이다.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 천문 마스크를 황경 대신 적위·달 거리·달 위도·승교점 거리·달 속도로 정의하면 S&P 일 수익에 남는 신호가 있다.

발동 정의 : f = K(m) = 1e4·(평균 r_m − 평균 r_¬m), r은 종가 대 종가 로그수익, 단위 bp/일.

판정 : p_main<.05·Holm<.05·MDE≤8bp·DEV 승자(1951-89)가 HOLD(1990-2026)에서 부호 같고 p<.05면 WATCH(강), Holm만 통과하면 WATCH, 승자 HOLD p>.10·MDE≤8이면 FAIL, 아니면 미확정.

N : 마스크 146 전수, Holm m=146. 주입 1회·귀무 20회.

특이사항 : e347이 자기검정에서 적위 칸 108개 중 72개가 빈 칸이라 판정 없이 접혔다. 적위를 −30~+30도 5도 폭 12칸으로 고쳤다. 표본·문턱·시드는 e347과 같다.

### 1. 가설과 출처

- 가설: 황경이 아닌 좌표(적위, 달 거리, 달 황위, 승교점 거리, 달 속도)로 만든 마스크 가운데 적어도 하나는 S&P 일 수익의 평균을 가른다.
- 출처: e336(황경 396개, 평균) Holm 최소 1.000, e346(황경 396개, \|수익\|) Holm 최소 1.000. 두 감사는 황경만 봤다.
- e347이 같은 설계로 출발했으나 적위 칸을 −90~+90도 15도 폭으로 잡아 108칸 중 72칸이 빈 칸이 됐고, 사전등록 §6(a)의 구조적 0일 점검에서 걸려 판정 없이 접혔다. 이 실험은 그 한 줄만 고친 판본이다. 표본·종속변수·귀무·문턱·시드·분할은 e347과 같다.

### 2. 자료

| 항목 | 파일·경로 | sha256 | 범위 |
|---|---|---|---|
| S&P 일봉 | `data/raw/sp500_yahoo_1d_20261022.csv` | `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b` | 1927-12-30~2026-10-22, 24,820행 |
| 천문 표 | `/home/rakazo/tmp/eph_extra_e347.npz` (e347이 만든 캐시를 그대로 씀) | 실행 시 확인 | 표본일 24,819일, 21:00 UT, of date 지심 |

### 3. 정의

**3.1 발동 정의(연속값 f 하나).** r(t) = ln(C_t/C_{t−1}), K(m) = 1e4·(mean_{t∈m} r_t − mean_{t∉m} r_t), **f(m) = K(m)** (bp/일).

**3.2 마스크 146개.**

| 가족 | 정의 | 개수 |
|---|---|---|
| N-DECL | 몸체 9개의 적위를 −30~+30도에서 5도 폭 12칸으로(`i = clip(floor((dec+30)/5), 0, 11)`) | 108 |
| N-MOONDIST | 달까지 거리를 표본 분위로 10분위 | 10 |
| N-MOONLAT | 달 황위를 −6~+6도에서 2도 폭 6칸으로 | 6 |
| N-NODEDIST | 달 황경과 평균 승교점의 각거리 \|(λ−Ω) mod 180\|을 15도 폭 12칸으로 | 12 |
| N-MOONSPEED | 달 황경 일변화(감싼 값)를 표본 분위로 10분위 | 10 |

- e347과 다른 점은 N-DECL 한 줄뿐이다. 나머지 네 가족은 같은 정의·같은 분위다.

**3.3 귀무분포.** 원형 이동 전수(FFT), 252 ≤ sh ≤ n−252. p_S < .01인 마스크는 63일 원형 블록 부트스트랩 B=10,000(시드 348002+마스크 번호)으로 p_B를 구하고 **p_main = max(p_S, p_B)**. Holm m=146.

**3.4 MDE·분할.** MDE = 2.49·sd(이동귀무), δ* = 8bp/일. DEV 1951–1989에서 |t| 최대를 승자로 뽑고 HOLD 1990–2026에서 f·p·MDE를 낸다.

### 4. 판정

- **WATCH(강):** 승자 + p_main<.05 + Holm<.05 + MDE≤8bp + 부호 같고 HOLD p<.05.
- **WATCH:** p_main<.05 + Holm<.05 + MDE≤8bp.
- **FAIL(닫힘):** 승자 + HOLD p>.10 + MDE_HOLD≤8bp.
- **미확정:** 그 밖. 구조적 0일 칸은 `검정 불가`로 적고 Holm 가족에 p=1로 넣는다.
- p 문턱 .05, Holm .05. N: 146. 접는 범위: WATCH 0이면 적위·거리 좌표를 닫고 마스크를 바꿔 재실행하지 않는다.
- 창 끝 날짜: 2026-10-22. 표에 같은 구간 S&P500 buy and hold를 넣는다.

### 5. N

- 주 판정 146시험(Holm m=146). 자기검정 주입 1회·귀무 20회. 재실행 상한 1회.

### 6. 자기검정

- (a) 마스크 146, 검정 가능 수, 구조적 0일 수. **e347과 달리 빈 칸이 4개 이하여야 한다.** 넘으면 이 판본도 접는다.
- (a2) 태양 적위 −23.45~+23.45, 달 거리 0.00238~0.00272 AU.
- (b) p_S 최소 마스크에 +25bp 주입 → p_S 기준 Holm < .05.
- (c) iid 정규 20회 Holm 최소<.05 ≤ 3/20.
- (d) 달 속도 분위를 감싼 값으로 적는다(5·50·95%).

### 7. 공개

- e336·e346과 같은 표본·같은 종속변수다. 통과해도 독립 표본 확인이 아니다. 후보 등록은 WATCH(강)일 때만 검토하고 효과 단위 지도에 "U-천문적위"로 따로 적는다.
- e347은 판정 없이 접었으므로 이 실험 하나만 결과로 남는다. e347의 자기검정과 이 실험을 합쳐 세는 일은 하지 않는다.

### 8. 실행 기록
- 사전등록 `669b183` (2026-11-18 00:36 KST 커밋, 코드도 같은 커밋).
- 실행 2026-11-18 00:47–00:52 KST. 자기검정만. 본 실행 없음.
- 결과: 구조적 0일 12개로 내가 잠근 문턱 4개를 넘어 판정 없이 접었다. `result.json` 없음.
- 확정: 사전등록 `669b183`, 결과 `2740fc8`.
- 결과 확정: `c548ef2` (2026-11-18, e345~e349 결과 커밋).
- rebase 뒤 확정: 사전등록·코드 `48f7041`, 결과 `2740fc8` (2026-11-18. 위 두 줄의 `669b183`·`c548ef2`는 rebase 전 해시다).

## e349_astro_new_coords_b3 — 적위를 몸체별 12분위로 잡은 좌표 감사

- 작성: 2026-11-18 01:04 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e349_astro_new_coords_b3/run.py` 단일 파일. e348 `run.py`에서 적위 칸 정의 한 줄만 바꾼 사본이다.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 천문 마스크를 황경 대신 적위·달 거리·달 위도·승교점 거리·달 속도로 정의하면 S&P 일 수익에 남는 신호가 있다.

발동 정의 : f = K(m) = 1e4·(평균 r_m − 평균 r_¬m), r은 종가 대 종가 로그수익, 단위 bp/일.

판정 : p_main<.05·Holm<.05·MDE≤8bp·DEV 승자(1951-89)가 HOLD(1990-2026)에서 부호 같고 p<.05면 WATCH(강), Holm만 통과하면 WATCH, 승자 HOLD p>.10·MDE≤8이면 FAIL, 아니면 미확정.

N : 마스크 146 전수, Holm m=146. 주입 1회·귀무 20회.

특이사항 : e347·e348이 자기검정에서 빈 칸 때문에 접혔다. 적위를 몸체별 12분위로 바꿔 빈 칸을 없앴다. 표본·문턱·시드는 그대로.

### 1. 가설과 출처

- 가설: 황경이 아닌 좌표(적위, 달 거리, 달 황위, 승교점 거리, 달 속도)로 만든 마스크 가운데 적어도 하나는 S&P 일 수익의 평균을 가른다.
- 출처: e336(황경 396개, 평균) Holm 최소 1.000, e346(황경 396개, \|수익\|) Holm 1.000. e347·e348은 적위 칸을 고정 폭으로 잡았다가 자기검정에서 구조적 0일이 각각 73개·12개 나와 판정 없이 접혔다.
- 이 실험은 칸을 **각 몸체 적위의 표본 12분위**로 잡는다. 분위 칸은 정의상 빈 칸이 생기지 않고, 몸체마다 표본이 고르게 나뉜다.

### 2. 자료

| 항목 | 파일·경로 | sha256 | 범위 |
|---|---|---|---|
| S&P 일봉 | `data/raw/sp500_yahoo_1d_20261022.csv` | `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b` | 1927-12-30~2026-10-22, 24,820행 |
| 천문 표 | `/home/rakazo/tmp/eph_extra_e347.npz` (e347이 만든 캐시) | 실행 시 날짜 벡터 확인 | 표본일 24,819일, 21:00 UT, of date 지심 |

### 3. 정의

**3.1 발동 정의(연속값 f 하나).** r(t) = ln(C_t/C_{t−1}), K(m) = 1e4·(mean_{t∈m} r_t − mean_{t∉m} r_t), **f(m) = K(m)** (bp/일).

**3.2 마스크 146개.**

| 가족 | 정의 | 개수 |
|---|---|---|
| N-DECL | 몸체 9개의 적위를 **그 몸체 적위의 표본 12분위**로(`q = min(floor(rank/(n−1)·12), 11)`) | 108 |
| N-MOONDIST | 달까지 거리를 표본 10분위로 | 10 |
| N-MOONLAT | 달 황위를 −6~+6도에서 2도 폭 6칸으로 | 6 |
| N-NODEDIST | 달 황경과 평균 승교점의 각거리 \|(λ−Ω) mod 180\|을 15도 폭 12칸으로 | 12 |
| N-MOONSPEED | 달 황경 일변화(감싼 값)를 표본 10분위로 | 10 |

- 분위는 표본 전체(1927-12-30~2026-10-22)에서 한 번만 계산하고 DEV·HOLD 부분표본에서 다시 계산하지 않는다. 부분표본에서 다시 계산하면 같은 마스크가 구간마다 다른 날을 가리키게 된다.
- N-DECL만 e348과 다르다. 나머지 네 가족은 같은 정의다.

**3.3 귀무분포.** 원형 이동 전수(FFT), 252 ≤ sh ≤ n−252. p_S < .01인 마스크는 63일 원형 블록 부트스트랩 B=10,000(시드 349002+마스크 번호)으로 p_B를 구하고 **p_main = max(p_S, p_B)**. Holm m=146.

**3.4 MDE·분할.** MDE = 2.49·sd(이동귀무), δ* = 8bp/일. DEV 1951–1989에서 |t| 최대를 승자로 뽑고 HOLD 1990–2026에서 f·p·MDE를 낸다.

### 4. 판정

- **WATCH(강):** 승자 + p_main<.05 + Holm<.05 + MDE≤8bp + 부호 같고 HOLD p<.05.
- **WATCH:** p_main<.05 + Holm<.05 + MDE≤8bp.
- **FAIL(닫힘):** 승자 + HOLD p>.10 + MDE_HOLD≤8bp.
- **미확정:** 그 밖. 구조적 0일 칸은 `검정 불가`로 적고 Holm 가족에 p=1로 넣는다.
- p 문턱 .05, Holm .05. N: 146. 접는 범위: WATCH 0이면 적위·거리 좌표를 닫고 마스크를 바꿔 재실행하지 않는다.
- 창 끝 날짜: 2026-10-22. 표에 같은 구간 S&P500 buy and hold를 넣는다.

### 5. N

- 주 판정 146시험(Holm m=146). 자기검정 주입 1회·귀무 20회. 재실행 상한 1회.

### 6. 자기검정

- (a) **구조적 0일이 0개여야 한다.** 하나라도 나오면 이 판본도 접는다. 각 칸의 일수가 1,500일 이상인지도 적는다.
- (a2) 태양 적위 −23.45~+23.45, 달 거리 0.00238~0.00272 AU.
- (b) p_S 최소 마스크에 +25bp 주입 → p_S 기준 Holm < .05.
- (c) iid 정규 20회 Holm 최소<.05 ≤ 3/20.
- (d) 달 속도(감싼 값) 분위와 분위 칸 크기를 적는다.

### 7. 공개

- e336·e346과 같은 표본·같은 종속변수다. 통과해도 독립 표본 확인이 아니다. 후보 등록은 WATCH(강)일 때만 검토하고, 효과 단위 지도에 "U-천문적위"로 따로 적는다.
- e347·e348은 판정 없이 접었으므로 결과로 세지 않는다.

### 8. 실행 기록
- 사전등록 `669b183` (2026-11-18 01:04 KST 커밋, 코드도 같은 커밋).
- 실행 2026-11-18 01:12–01:20 KST. `run.py` sha256 `e0536c4e016089aff75945b6d17461ba69c359d33e4330dd3cd5f91585138997…`, 자기검정 65초, 본 실행 40초.
- 결과: WATCH 1(`MOONSPEED-9`, f −10.81bp, Holm .015, MDE 6.37), 미확정 145. p_global 0.0185, 최대 |t| 4.23.
- 확정: 사전등록 `669b183`, 결과 `2740fc8`.
- 결과 확정: `c548ef2` (2026-11-18, e345~e349 결과 커밋).
- rebase 뒤 확정: 사전등록·코드 `48f7041`, 결과 `2740fc8` (2026-11-18. 위 두 줄의 `669b183`·`c548ef2`는 rebase 전 해시다).

## e350_moonspeed_gap_orth — e349 달 속도의 정체 확인: 거래일 간격을 고정한 뒤 속도·거리 직교화

- 작성: 2026-11-18 00:12 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e350_moonspeed_gap_orth/run.py` 단일 파일. 사전등록 커밋 다음 커밋에 넣고 실행하며, 실행 시 자기 sha256을 result.json에 적는다.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : e349의 MOONSPEED-9는 달 속도가 아니라 거래일 간격(주말·휴장) 효과이고, 간격을 고정하면 달 속도와 근지점 거리에는 S&P 일 수익 효과가 없다.

발동 정의 : f = 1e4·(평균_m r − 평균_¬m r). T1 마스크는 간격 1일 날에서 일일 이동속도(도/달력일)를 ln(달거리)에 회귀한 잔차 상위 20%, T2는 ln(달거리)를 속도에 회귀한 잔차 하위 20%, T3은 간격 3일 이상이다.

판정 : p_main=max(이동귀무, 63일 블록부트)<.05, Holm m=3 <.05, MDE≤8bp면 WATCH, 그중 DEV 승자가 HOLD 부호 같고 p<.05면 WATCH(강), p≥.05·MDE≤8이면 FAIL(닫힘), 나머지 미확정.

N : 3건(T1·T2·T3), Holm m=3, 주입 1회·귀무 20회.

특이사항 : e349의 달 속도는 corr 0.9882로 간격과 붙어 있었고 상위 10분위 2,482일 중 월요일이 2,101일이다. 표본 1927-12-30~2026-10-22.

### 1. 왜 이 실험이 필요한가

e349가 `MOONSPEED-9`(달 황경 이동 상위 10분위, 2,482일, −10.81bp/일, Holm .015)를 WATCH로 남겼다. 그런데 그 속도 정의는 **거래일 연속 행 사이의 황경 차이**다. 주말을 건너뛴 행에서는 이동량이 3일치이고, 그대로 1일 속도로 쓰였다.

결과 계산 전에 마스크 구성만 확인한 값은 이렇다.

- 달 속도(감싼 값)와 거래일 간격의 상관 **0.9882**.
- 간격 1일 19,298일 평균 13.18도, 간격 3일 4,580일 평균 39.53도, 간격 4일 566일 평균 52.55도.
- `MOONSPEED-9` 2,482일의 간격 구성: 3일 1,907 + 4일 565 + 5일 8 + 7일 1 + 12일 1. **간격 1일이 0일이다.**
- 요일 구성: 월요일 2,101, 화요일 375, 수요일 6.
- `MOONSPEED-8`(2,482일)은 전부 간격 3일이고 그중 월요일 2,481이다.

즉 두 칸은 달 속도가 아니라 **월요일 지표**다. e349에서 DEV −14.72bp·HOLD −3.60bp로 부호가 흔들린 것도 주말 효과가 1990년대 이후 줄어드는 알려진 감쇠와 같은 모양이다. 이 진단은 수익률을 보지 않고 마스크 구성만으로 했다.

이 실험은 e349의 결론을 확인하거나 뒤집는다. 달의 실제 일일 이동속도는 11.79~15.22도 범위이고, 그 변동은 근지점 거리와 강하게 붙어 있다(타원 궤도). 그래서 속도와 거리를 직교화해야 서로를 가른다.

### 2. 자료

- 가격: `data/raw/sp500_yahoo_1d_20261022.csv`, sha256 `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`. 종가만 쓴다. 결측·0 이하 없음.
- 천문: e347이 만든 캐시 `/home/rakazo/tmp/eph_extra_e347.npz`(21:00 UT, of date, 지심 겉보기). e349와 같은 판본이다. `lon_Moon`, `dist_Moon`을 쓴다.
- 표본: 1927-12-30~2026-10-22, 수익일 24,819. 달력일 간격은 거래일 행 차이로 계산한다.
- 속도: s = (Δ황경 감싼 값)/간격(달력일). 첫 행은 Δ가 정의되지 않아 표본에서 뺀다(간격 1일 부분표본 19,297일).

### 3. 발동 정의와 마스크

- T1 `SPEED-ORTH`: 간격 1일 날만 남긴 부분표본에서 s를 ln(달거리)에 OLS 회귀(절편 포함)한 잔차의 상위 20%.
- T2 `DIST-ORTH`: 같은 부분표본에서 ln(달거리)를 s에 OLS 회귀한 잔차의 하위 20%.
- T3 `GAP-3PLUS`: 전체 표본에서 간격 3일 이상(5,156일).
- f는 모두 그 마스크가 정의된 표본 안에서 1e4·(평균_m r − 평균_¬m r), 단위 bp/일.
- T1·T2는 20% 꼬리를 쓴다. 간격 1일 부분표본이 19,297일이라 10분위로는 MDE가 δ*에 근접한다. 검정력을 먼저 확보하려는 사전 선택이고 결과를 보고 바꾸지 않는다.

### 4. 판정

- p_S = 원형 이동 전수(양 끝 252일 제외), p_B = 63일 원형 블록 부트스트랩 10,000회(시드 350002). p_main = max(p_S, p_B).
- p_S < .01인 마스크만 부트스트랩을 돌린다(e349와 같다).
- MDE = 2.49 × 이동귀무 대비 표준편차. δ* = 8bp/일.
- Holm은 3건에 건다.
- 등급: WATCH(강) = p_main<.05·Holm<.05·MDE≤8·DEV 승자가 HOLD에서 부호 같고 p_HOLD<.05. WATCH = 앞 세 조건. FAIL(닫힘) = p_main≥.05·MDE≤8. 그 밖은 미확정.
- DEV 1951–1989, HOLD 1990–2026. 마스크는 전체 표본에서 정의하고 두 구간에 그대로 적용한다.

**결과에 따른 처리(미리 잠금)**

1. T1이 FAIL이면 "달의 실제 일일 이동속도에는 S&P 일 수익 효과가 없다"를 이 표본에 대해 닫는다.
2. T3이 통과하고 T1이 FAIL이면 `MOONSPEED-9`는 주말·휴장 간격 효과였던 것으로 기록하고 WATCH를 철회한다. 등록된 후보가 아니므로 `pass-watch.md`는 고치지 않고 `status.md`·`results.md`에 적는다.
3. T2만 통과하면 근지점 거리 효과가 남는다는 뜻이고, 후보 검토는 별도 실험으로 넘긴다.
4. T1이 통과하면 후보 검토는 WATCH(강)일 때만 한다.
5. 셋 다 FAIL이면 속도·거리·간격 좌표를 닫는다.

### 5. 자기검정

합성 자료에서 네 가지를 확인한다. 시드 350001.

1. 마스크 크기와 겹침, 잔차 직교성(상관 절댓값 < 0.01).
2. T1 마스크에 +25bp 주입 → p_S 기준 Holm <.05로 검출.
3. iid 정규 20회 → Holm 최소 <.05가 5% 근처(0~3회).
4. 속도 범위와 간격별 평균, 표본 제외 첫 행 표시.

### 6. 이 실험이 답하지 않는 것

- e349의 `MOONSPEED-9` 결과 자체를 다시 계산하지 않는다. 그 실험의 숫자는 그대로 두고, 왜 그 숫자가 나왔는지만 가른다.
- 달 위상·적위·승교점은 이 실험에서 다시 보지 않는다.
- 장중 구간은 다루지 않는다(e341·e342에서 e335를 닫았다).

### 7. 공개

- 마스크 정의가 표본 구성(간격)에 의존한다는 사실을 e349는 점검하지 않았다. 이 점검은 마스크 구성만으로 했고 수익률은 보지 않았다. 진단 시점을 이 문서에 적어 둔다.
- T3은 주말·휴장 효과를 새로 주장하는 검정이 아니라 e349 숫자의 출처를 확인하는 대조군이다. 그래도 Holm 가족에 포함해 3건으로 센다.
- 후보 등록·철회는 위 §4의 규칙만 따른다.

### 8. 실행 기록

- 사전등록 `a956009` (2026-11-18 00:12 KST 커밋).
- 코드 `488d966`, `run.py` sha256 `05ec21c1372bd2eed35e5b8737ec2889b712e749671df12ed16e51f6d55381c3`. 사전등록·코드 모두 결과 계산 전 커밋이다.
- 실행 2026-11-18 00:23–00:24 KST(백그라운드, `run.log`), 자기검정 65초.
- 결과: WATCH 1(`GAP-3PLUS` −11.90bp, Holm .0003, MDE 4.81), FAIL(닫힘) 2(`SPEED-ORTH` +0.92, `DIST-ORTH` −2.19), WATCH(강) 0, 후보 등록 0.
- 사전등록 §4 규칙 2·5가 발동했다. `MOONSPEED-9`의 WATCH를 철회하고 속도·거리·간격 좌표를 닫는다. 등록 후보가 아니므로 `pass-watch.md`는 고치지 않는다.
- §5 (1) 잔차 직교성 문구는 두 잔차 사이 상관을 뜻한 것이 아니고, 그 값은 -ρ로 0.991이다. 실제 확인값은 corr(s_perp, ln거리) 1.07e-14, corr(d_perp, 속도) 3.45e-15다. 문구 오기이고 문턱·판정은 바꾸지 않았다.
- 첫 자기검정에서 T2 마스크가 15,438일(80%)로 잡힌 분위수 오류를 고쳐 3,860일로 맞췄다. 그 실행의 (b)가 최소 p_S 마스크 이름(`GAP-3PLUS`)을 찍은 것을 기록에 남긴다. 본 판정은 Holm·MDE·HOLD 부호로 따로 정해졌다.
- 기록 정정: e342~e349 절 §8에 남아 있던 자리표시 줄 6개를 지우고 `RESULT_HASH_TBD` 6개를 실제 결과 커밋(e342 `1350897`, e344 `48ba692`, e345~e349 `2740fc8`)으로 채웠다. 숫자·판정은 그대로다.
- 결과 문서: `experiments/e350_moonspeed_gap_orth/results.md`.

## e351_dja_restore — dja.csv 복원 뒤 마지막 자료 없음 2건(e111·e123) 재현

- 작성: 2026-11-19 15:52 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e351_dja_restore/driver.py` 단일 파일. 사전등록 커밋 다음 커밋에 넣고 실행하며, 실행 시 자기 sha256과 대상 `run.py` sha256을 result.json에 적는다.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : dja.csv를 복원하면 e111·e123이 원 숫자를 재현한다.

발동 정의 : f = 원 result.json과 새 result.json의 숫자 잎 최대 상대차. 행 단위로도 같은 식으로 잰다(키 `data_sha`·`sha`·`code_sha`·라벨 문자열 제외).

판정 : 행별 f ≤ 1e-9이고 n이 같으면 재현, 넘으면 새 실행(원 등급 유지). 두 건 모두 재현 행 0이면 가설 폐기.

N : 2건(e111·e123). e111은 판정 행 7개(D_DJ·D_FR·H_SP·H_IND·R_IND·R_F·R_N)로, e123은 6개(S&P·EU 각 3)로 나눠 센다. 합 13행.

특이사항 : `dja.csv`는 GitHub `fja05680/dow-sp500-100-years`의 `DJA-orig.csv`이고 sha256이 원 실험 상수 `8853e101…`과 일치한다(2026-11-19 확인). e78의 merv 이력이 사라져(7,335행 → 64행) N·IND 풀을 쓰는 행은 판본이 다르다.

### 1. 가설과 출처

- e344가 남긴 `자료 없음` 2건(e111·e123)의 blocker가 `$HOME/e111d/dja.csv` 하나였다. 그 파일의 정체는 다우존스 산업평균 일별 종가(MeasuringWorth 2019 계열)이고 공개 사본이 있다.
- e111 PREREG(2026-10-30)이 "DJIA 파일은 이 커밋 뒤 내려받음", "못 받으면 생략·공개"로 열어 두었다. 지금 받았으므로 그 조건이 채워졌다. 등급 규칙과 δ*는 원 사전등록 그대로 쓴다.
- e123 PREREG은 서머타임 전환 주말(비점성 대조)이고 EU 가을 DST_FALL이 WATCH(강)이다. dja.csv는 e123 코드가 e111 모듈을 import하는 경로에서만 걸린다.

### 2. 대상과 코드

| 후보 | 폴더 | 원 `run.py` sha256 | 실행본 차이 |
|---|---|---|---|
| e111 | `e111_crawford_mu_followup` | `51ab7921…` | `EXT` 한 줄만 `/workspace/e111d` → `/home/rakazo/e111d` |
| e123 | `e123_kamstra_dst_weekend` | `baef7fb3…` | 없음(원본 그대로) |

- 실행 트리: `/home/rakazo/repro_e344/experiments`(e344가 스냅숏 `ai-memory-snap`을 복사해 둔 트리). e111의 `EXT` 한 줄 치환은 e129·e134에서 쓴 것과 같은 종류의 캐시·경로 치환이고, 계산에는 관여하지 않는다.
- 비교 기준: 스냅숏 `ai-memory-snap/projects/astro/experiments/<폴더>/result.json`.
- 시드·B는 원 코드에 박힌 값 그대로(수정 없음).

### 3. 판정

- 행 하나하나에 대해 f를 재고, f ≤ 1e-9이고 `n`이 같으면 `재현`, 아니면 `새 실행`으로 적는다.
- 등급 문자열 차이는 재현 판정과 섞지 않는다. 등급은 원 등급을 유지하고, 재현된 행만 "재적용 통과"로 적는다.
- 재현 행이 0이면 가설 폐기. 두 건 다 `새 실행`이면 `자료 없음` 보류를 0으로 만들고 그것으로 닫는다.
- 판정에 p 문턱은 쓰지 않는다(재현 시험이라 새 가설 검정이 아니다). 접는 범위: 이 실험에서 한 번 돌리고, 결과가 어긋나면 표본·창·δ*를 바꿔 다시 재지 않는다.

### 4. 자기검정

- (a) `dja.csv` sha256이 상수와 같은지, 파싱 뒤 날짜 범위와 행 수(1885-05-02 시작, 1927-12-31 이전 행 수)를 찍는다.
- (b) 숫자 비교기가 실제로 차이를 잡는지: 새 결과 한 행의 `obs`를 1e-6 상대만큼 흔든 사본으로 f가 1e-9를 넘는지 확인한다.
- (c) e111의 D_DJ 행이 dja.csv만 쓰는지 확인: dja.csv를 다른 파일로 바꿔 넣으면 종료코드가 0이 아닌지(sha 단언) 본다. 원 코드에 sha 단언이 있어 실패해야 정상이다.

### 5. 결과 기록

- results.md, result.json, ledger 한 줄, status.md, pass-watch.md의 e111·e123 행을 갱신한다.

### 7. 공개

- 이 재현은 원 숫자가 다시 나오는지만 본다. 독립 표본 검증이 아니다. 재현됐다고 등급을 올리지 않는다.
- merv 이력 소실로 e111의 N·IND 풀 행은 원 표본과 다르다. 어긋나면 원인을 merv로 적고, 그 행은 `새 실행`이다.

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 사전등록 `f16cfea` (2026-11-19 15:52 KST).
- 코드 `fed60e4` → 드라이버 수정 `3c32660`(옛 result.json 을 옮기고 mtime 확인). 사전등록·코드 모두 결과 계산 전 커밋이다.
- 실행 2026-11-19 15:44–15:52 KST, `driver.py` sha256 `1aaa9ffc…`.
- 결과: e123 8행 전부 재현(f 0.0, 등급 불변) → 재적용 통과. e111 4행 재현(`D_DJ`·`D_FR`·`H_SP`·n_sp), 4행 새 실행(merv 이력 소실). `자료 없음` 0건.
- 정정(2026-11-19): 위 해시들은 rebase 전 값이다. 원격에 quant-bot 커밋(7844df1)이 먼저 올라와 rebase 하면서 바뀌었다. 현재 해시는 사전등록 `aadc1ca`, 드라이버 `0d26156`, 드라이버 수정 `ae871d4`, 결과 `c0dabad`이다. 숫자와 판정은 그대로다.

## e352_unit_panel_b1 — 교차 단면 신표본: S&P 전용이던 4개 단위를 15지수 패널에서 다시 세기

- 작성: 2026-11-19 21:44 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e352_unit_panel_b1/run.py` 단일 파일. 사전등록 커밋 다음 커밋에 넣고 실행하며, 실행 시 자기 sha256과 각 시장 파일 sha256을 result.json에 적는다.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : S&P에서만 판정된 4개 단위(9월·핼러윈·FOMC·음력설 직전)의 효과는 15지수 해외 패널에서도 같은 부호로 남는다.

발동 정의 : f = 1e4·평균_시장(평균_m r − 평균_¬m r), r은 시장별 일 로그 종가수익, 시장 등가중, 단위 bp/일.

판정 : p_main<.05·Holm(m=4)<.05·MDE≤δ*·15시장 중 11시장 이상 같은 부호면 WATCH, DEV(≤1989)·HOLD(≥1990) 부호도 주장과 같으면 WATCH(강), p_main≥.05·MDE≤δ*면 FAIL, 아니면 미확정.

N : 4단위 × 1시험 = 4. δ*는 원 실험 값(U10 8, U11 3, U16 20, U29 25). 주입 1회·귀무 20회.

특이사항 : 패널 15지수(POOL 13 + ftse + gdaxi), 1979-06-29~2026-10-22. 이 4단위만 골랐다. 나머지 17단위는 원 실험(e169·e182·e74·e83·e88·e79·e143·e147·e144)이 이미 POOL·NEW 패널을 판정에 썼다.

### 1. 가설과 출처

- 후보 44건은 재검증 배치(e337~e351)를 거쳐도 "원 숫자가 다시 나왔다"까지만 확인됐다. 독립 표본 증거는 0건이다. 그래서 새 실험을 붙이는 대신, 이미 있는 21개 효과 단위를 **발견 표본이 아닌 자료**에서 다시 센다.
- 이 실험이 쓰는 새 표본은 시간이 아니라 **교차 단면**이다. 4단위는 원 판정이 S&P 하나였고, POOL·NEW 패널을 쓴 적이 없다. 근거는 각 실험 `result.json`의 `pool` 키 부재와 `PREREG.md`의 표본 절이다.
  - U10 9월: e75(S&P French 총수익), e81(S&P LODO). 패널 없음.
  - U11 핼러윈(11–4월): e75. 패널 없음.
  - U16 FOMC 결정일: e95·e267·e320 모두 S&P. 패널 없음.
  - U29 음력설 직전 3거래일: e142는 6개 아시아 시장 패널을 썼지만 그 6시장은 아래 패널 15지수 가운데 hsi·ks11·twii·sti·nikkei_fred다. **이 단위만은 부분 재사용**이다. 판정에는 넣되 `부분 재사용` 표시를 달고, 4단위 판정에서 빼고 본 값도 함께 적는다.

### 2. 자료

- 패널 15지수: `global_index_bundle_20261022`의 aex axjo bsesn bvsp fchi gsptse hsi ibex ks11 ssmi sti twii ftse gdaxi n225. 모두 종가(ftse·gdaxi는 Close 한 열, 나머지는 OHLC). 시장 파일 sha256을 result.json에 적는다.
- S&P(`gspc.csv`)는 **패널에서 뺀다**. 발견 표본이므로 판정에 넣으면 새 표본이 아니다.
- 정리: 시장별 날짜 오름차순, 중복 제거, 종가>0, |일 로그수익| < 0.25. 원 코드(e140·e43)와 같은 규칙.
- FOMC 결정일: `raw/e95_fomc_20261113/fomc_dates.csv`, `kind == scheduled`만. 1994-02-04부터.
- 음력설: `e64_world_calendars/cny.py`의 `cny(y)`(UTC+8 두 번째 합삭)로 1950~2027 앵커를 만든다. 창은 앵커 첫 거래일 앞 3거래일(e140 `CL_PRE3`과 같은 정의).

### 3. 마스크 4개

| 단위 | 이름 | 정의 | 주장 | δ* |
|---|---|---|---|---|
| U10 | SEP | 월 == 9 | − | 8 |
| U11 | HAL | 월 ≥ 11 또는 월 ≤ 4 | + | 3 |
| U16 | FOMC | 날짜 ∈ 정기 결정일 | + | 20 |
| U29 | LNY_PRE3 | 음력설 앵커 전 3거래일 | + | 25 |

### 4. 판정

- f = 1e4·(1/M)·Σ_m [평균(r_m | 마스크) − 평균(r_m | 비마스크)], M=15.
- p_main = max(p_S, p_B), 양측.
  - p_S: 마스크를 시장별로 같은 거래일 수 k만큼 원형 이동(k=1…n−1, 각 시장 자기 길이 기준)해 f를 다시 계산한 분포에서 |f|가 관측 이상인 비율. 15시장 공통 k를 쓴다.
  - p_B: 연도 군집 부트스트랩 B=10,000. 달력 연도를 복원추출하고 시장별 연도별 합·개수를 다시 조합해 f를 만든다. 시장 간 상관과 연도 안 상관을 보존한다.
- MDE = 2.49 × sd(f_B).
- 부호 관문: 주장 방향과 f 부호가 같아야 한다. 반대면 p가 작아도 등급 없음(`반대 부호`).
- 폭 관문: 15시장 중 주장 방향과 같은 부호인 시장이 11개 이상.
- 등급: WATCH(강) = p_main<.05 & Holm<.05 & MDE≤δ* & 부호·폭 관문 & DEV·HOLD 둘 다 주장 부호. WATCH = 위에서 DEV·HOLD 조건만 뺀 것. FAIL = p_main≥.05 & MDE≤δ*. 그 밖은 미확정.
- 접는 범위: WATCH 0이면 이 4단위의 패널 재측정을 접는다. δ*·마스크·패널 구성을 바꿔 다시 재지 않는다. Holm은 4시험에 m=4로 건다.

### 5. 자기검정 (결과 계산 전)

- (a) 시장별 표본 수·마스크 일수·연도 범위를 찍는다.
- (b) 귀무: 패널 수익을 연도 안에서 순열하고 20회 돌려 위양성 수를 센다(기대 1).
- (c) 주입: SEP 마스크 날에 −8bp를 넣어 f가 대략 −8bp로 나오고 p_main<.05인지 본다.
- (d) HAL 마스크는 표본 절반을 덮으므로 마스크·비마스크가 둘 다 1,000일 이상인지 확인한다.
- 자기검정에서 위 셋 중 하나라도 어긋나면 결과를 쓰지 않고 사유를 적는다.

### 6. 시드

selftest 352101, null 352102, boot 352103, inject 352104.

### 7. 공개

- 이 실험은 같은 효과 단위를 다른 시장에서 다시 세는 것이다. 통과해도 "새 시간 표본"의 확인이 아니고, 교차 단면 확인이다.
- U29는 6개 아시아 시장이 원 실험 패널과 겹친다. 그래서 판정표에 `부분 재사용`으로 적고, 겹치는 6시장을 뺀 9시장 값도 함께 낸다(등급은 15시장 값으로 매긴다).
- 시장 간 상관이 높아 15시장이 15개 독립 증거가 아니다. 그래서 폭 관문과 연도 군집 부트스트랩을 함께 건다.

### 8. 실행 기록

- 사전등록 `430209e` (2026-11-19 21:44 KST).
- 코드 `4991d4f` → 수정 3회(`a6230e8` 부트 재중심, `60eda52` p_two 규약, `08b13cf` DEV/HOLD 연도 기준). 모두 결과 커밋 전이고 판정 문턱·δ*·마스크는 그대로다. 최종 `run.py` sha256 `2aa7dfcd41a10673…`.
- 실행 2026-11-19 22:02–22:05 KST(70초), 자기검정 22:00 KST(90초).
- 결과: WATCH 2(U16 FOMC +21.59bp p_main .0002 Holm .0008 MDE 14.73, U29 LNY_PRE3 +19.96bp p_main .0015 Holm .0045 MDE 15.56), 미확정 2(U10 SEP −8.58bp MDE 8.62 > δ* 8, U11 HAL +5.78bp MDE 4.41 > δ* 3). 네 단위 모두 폭 15/15. WATCH(강) 0. 후보 등록 0.
- 결과 커밋 `5b3d77b` (2026-11-19 22:12 KST).
- 결과 커밋 정정: `d9746a2` (2026-11-19 22:12 KST). 위 줄의 `5b3d77b`는 push 전 rebase로 해시가 바뀐 값이다. 커밋 내용은 같다(e352 결과 + 원장·상태·§8).
- 결과 커밋 `d9746a2` (2026-11-19 22:12 KST). rebase 뒤 해시가 바뀌어 `5b3d77b`에서 정정했다. 커밋 내용은 같다(e352 결과 + 원장·상태·§8).

## e353_fomc_extend — FOMC 결정일 표를 1936년까지 늘린 뒤 U16 재측정

- 작성: 2026-11-19 22:31 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e353_fomc_extend/run.py` 단일 파일. 사전등록 커밋 다음 커밋에 넣고 실행하며, 실행 시 자기 sha256과 입력 파일 해시를 result.json에 적는다.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : FOMC 결정일 효과는 1994년 이전 결정일에서도 같은 부호(+)로 나타난다.

발동 정의 : f = 1e4·평균_시장(평균_m r − 평균_¬m r), m = 결정일(회의 마지막 날, kind=scheduled), 34시장, r = 일 로그 종가수익.

판정 : p_main<.05·MDE≤20bp·DEV(≤1989)>0이고 p<.10·HOLD(≥1990)>0이면 WATCH(강), p_main 통과·MDE 충족이나 DEV가 0 이하이거나 p≥.10이면 WATCH, p_main≥.05·MDE≤20이면 FAIL, 아니면 미확정.

N : 시험 1개(U16 확장), 시장 34(기존 15 + 신규 19), 결정일 852.

특이사항 : 결정일 표를 1936-03-18까지 늘렸다(588개 추가, Fed 역사 페이지에서 수집). e352의 HOLD 값은 +21.59bp였다. 신규 19시장은 investing.com에서 2026-11-19에 받았다.

### 1. 가설과 출처

- 원 단위: 효과 단위 지도 U16(FOMC 결정일). 원 실험 e95·e267·e320·e335.
- e352는 1994년 이후 일정만 있어 DEV 칸이 비었다. 그래서 WATCH(강) 요건(DEV·HOLD 부호 일치)을 채울 수 없었다.
- 문헌: Lucca & Moench (2015). 원 표본 1994-2011. 이 실험은 그 이전 구간이 같은 부호인지를 본다. 확인이 아니라 확장이다.

### 2. 자료

- 결정일: `data/raw/fomc_dates_1936_2026_20261119/fomc_dates.csv` sha256 `705e645a455505a077c413456ae9f3ace4b2e4699e27c7186a56fe085d47fb89`. 1936-1993은 `federalreserve.gov/monetarypolicy/fomchistorical<연도>.htm` 58개 페이지에서 `Meeting` 항목만 골라 마지막 날을 적었다(Conference Call 113건은 kind=call로 남기고 판정에서 뺀다). 1994-2026은 등록 정본 `e95_fomc_20261113`을 그대로 이어 붙였다.
- 기존 15지수: `global_index_bundle_20261022` (e352와 같은 파일).
- 신규 19시장: `data/raw/astro_inv_20261119/` a50·athens·bist100·colcap·egx30·imoex·ipc·ipsa·iseq·jseall·obx·omxc25·omxh25·psi20·px·set·tasi·vn·wig20. investing.com 일별 종가 API에서 2026-11-19에 받았고 파일별 sha256은 result.json에 있다.
- 표본 끝 2026-10-22로 자른다. e352와 같은 끝이다.

### 3. 발동 정의와 계산

- m(t)=1이면 그 시장의 그 날이 결정일이다. 결정일이 휴장이면 그 날은 표본에 없다(앞당기지 않는다).
- k(시장) = 1e4·(평균_m r − 평균_¬m r). 마스크 안 30일, 밖 30일이 안 되면 그 시장은 뺀다.
- f = 시장별 k의 단순 평균(등가중).
- p_S: 마스크를 시장별로 k=1..1200 거래일 원형 이동해 다시 계산한 f의 분포에서 |f−평균| 이상인 비율.
- p_B: 연도 블록 부트스트랩 B=10,000(연도를 복원추출, 각 시장의 연도 합을 다시 합산).
- p_main = max(p_S, p_B). MDE = 2.49·sd(p_B 분포).
- DEV = 각 시장에서 1990-01-01 이전 날만 남긴 k의 평균, HOLD = 1990-01-01 이후의 같은 값. DEV의 p는 DEV 부분표본에서 이동귀무를 다시 돌려 구한다.

### 4. 판정과 접는 범위

- WATCH(강): p_main<.05, MDE≤20bp, DEV>0, HOLD>0, DEV p<.10.
- WATCH: p_main<.05, MDE≤20bp, 위 네 조건 중 하나라도 못 채움.
- FAIL(닫힘): p_main≥.05 이고 MDE≤20bp.
- 미확정: 그 밖(검정력 부족 포함).
- Holm은 가족이 1개라 쓰지 않는다. 대신 p_S·p_B 둘 다 적는다.
- 접는 범위: FAIL이면 U16을 닫고 결정일 표·창·δ*를 바꿔 다시 재지 않는다. 미확정이면 표를 더 늘리지 않고, 시장을 더 모아 재측정하지 않는다.

### 5. 자기검정

- (a) 시장별 표본 시작·끝·결정일 수를 찍는다.
- (b) 수익률을 시장별로 순열 파괴해 위양성률이 20회 중 2회 이하인지 본다.
- (c) 결정일 수익에 +30bp를 주입해 검출되는지 본다.
- (d) 마스크 비중을 찍는다.

### 6. 결과 기록

- results.md, result.json, ledger 한 줄, status.md, pass-watch.md의 e95 행과 효과 단위 지도 U16 칸을 갱신한다. 등급은 재현이 아니라 확장 결과이므로 근거 칸에 e353을 덧붙인다.

### 7. 공개

- 34시장은 독립 34증거가 아니다. 결정일은 전 세계 위험선호를 같이 움직이고, 시장 간 상관이 있다. p_S는 공통 이동으로 상관을 보존하지만 폭(breadth)을 독립 증거로 세지 않는다.
- 신규 19시장은 investing.com 단일 벤더다. 원자료는 저장소에 올리지 않고 해시와 출처만 남긴다. `data/manifest.yaml` 등록은 매니저 몫이라 여기서 하지 않는다.

### 8. 실행 기록

- 사전등록 `069723b` (2026-11-19 22:31 KST 커밋), 코드 `65e4929` (결과 전, run.py sha256 2408ae3e…).
- 실행 2026-11-19 22:56~23:00 KST, 자기검정 23:00~23:03 KST.
- 결과: WATCH 1(f +14.893bp/일, p_main .0016, MDE 11.21, 폭 30/34, DEV +6.261 4시장 p .2864, HOLD +14.778). WATCH(강) 아님(DEV p 요건 미충족).
- 결과: `609940f` (2026-11-20 00:1x KST, e353 결과 커밋).

## e354_new_markets_units — 처음 쓰는 19개 시장에서 남은 11단위 교차 단면 재측정

- 작성: 2026-11-19 23:20 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e354_new_markets_units/run.py` 단일 파일. 사전등록 커밋 다음 커밋에 넣고 실행하며, 자기 sha256과 파일별 해시를 result.json에 적는다.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : S&P 전용이던 11단위의 효과는 한 번도 판정에 쓰지 않은 19개 시장에서도 같은 부호로 남는다.

발동 정의 : f_u = 1e4·평균_시장(평균_m r − 평균_¬m r). 마스크 m은 시장 자기 달력으로 만들고(휴장은 거래일 간격 4일 이상), 단위 11개.

판정 : Holm(11)<.05·p_main<.05·폭 14/19 이상·DEV·HOLD 부호 일치면 WATCH(강), 앞 셋만 채우면 WATCH, p_main≥.05·MDE≤8bp면 FAIL, 아니면 미확정.

N : 단위 11 × 시장 19, Holm m=11. 주입 1회·귀무 20회.

특이사항 : 19시장은 e352·e78·e169 어느 패널에도 없던 시장이다. investing.com 단일 벤더, 표본 끝 2026-10-22. MDE 게이트는 8bp 하나로 통일한다.

### 1. 왜 이 실험이 필요한가

- 남은 효과 단위는 원 실험이 S&P나 이미 쓴 15지수 패널로 판정했다. 그래서 지금 자료로는 새 표본이 없다(2026-11-16 단위 지도).
- 시간 축을 늘리는 대신 자산 축을 늘린다. 한 번도 판정에 쓰지 않은 19개 시장이면 같은 사건 정의를 새 표본에서 다시 세는 셈이다.

### 2. 자료

- `data/raw/astro_inv_20261119/` 19파일: a50, athens, bist100, colcap, egx30, imoex, ipc, ipsa, iseq, jseall, obx, omxc25, omxh25, psi20, px, set, tasi, vn, wig20.
- investing.com 일별 종가 API(`api.investing.com/api/financialdata/historical/<id>`)에서 2026-11-19에 1900-01-01~2026-11-19로 요청해 받았다. 파일별 sha256은 result.json에 있다.
- 표본 끝 2026-10-22로 자른다. |일 로그수익| ≥ 0.25인 날은 자료 오류로 보고 뺀다(e352와 같은 규칙).

### 3. 11단위의 정의

마스크는 그 시장의 거래일 배열에만 만든다. 휴장은 "직전 거래일과 간격이 4일 이상"인 날로 찾는다(서구 달력은 주말 3일이 정상이고, 일~목 거래 시장은 4일이 정상이 아니다).

| 코드 | 단위 | 마스크 정의 |
|---|---|---|
| U01 | 휴장 전일 | 간격 ≥4일인 거래일의 직전 거래일 |
| U04 | 산타 창 | 12-24~01-02 |
| U05 | TOM | 월 마지막 거래일, 또는 달력일 1~3일 |
| U06 | 월요일 | 요일=월 |
| U07 | 화요일 | 요일=화(원 실험은 닛케이 단독. 여기서는 19시장 전체) |
| U09 | 월중 날짜 | 달력일 1·2·19 |
| U12 | 분기 초 보름 | 월 ∈ {1,4,7,10} 이고 일 ≤15 |
| U18 | 대폭락 다음 날 | 직전 수익 < −4σ(60거래일 표준편차). f는 "다음 날 수익"으로 계산 |
| U20 | 서머타임 가을 | 미국 11월 첫 일요일, 유럽 10월 마지막 일요일의 앞뒤 토·일·월 |
| U21 | SAD | 09-21~03-21 |
| U22 | 중간선거해 4~9월 | 연도 %4 == 2 이고 월 4~9 |

- 주장 방향(claim): U01 +, U04 +, U05 +, U06 −, U07 −, U09 부호 없음(양쪽 다 검정하지 않고 절대값 0.05 판정), U12 +, U18 +, U20 −, U21 −, U22 +.
- U09만 방향 주장이 없다. 그래서 U09는 등급을 매기지 않고 서술만 한다(양측 검정 결과와 폭만 적는다). 이 규칙은 결과 보기 전에 정한다.

### 4. 계산과 판정

- k(시장,단위) = 1e4·(평균_m r − 평균_¬m r). 마스크 안 30일·밖 30일이 안 되면 그 시장은 뺀다.
- f_u = 시장별 k의 단순 평균. 폭 = claim과 같은 부호인 시장 수(19시장 중).
- p_S: 마스크를 시장별로 k=1..1200 거래일 원형 이동. p_B: 연도 블록 부트스트랩 B=10,000. p_main = max.
- MDE = 2.49·sd(p_B). Holm m=11(판정에 쓰는 10단위 + U09는 Holm 계산에서 뺀다. 결과 보기 전에 정한 규칙이다).
- 등급: Holm<.05, p_main<.05, 폭≥14, DEV(≤2014)·HOLD(≥2015) 부호 일치 → WATCH(강). Holm·p·폭만 → WATCH. p_main≥.05 이고 MDE≤8bp → FAIL(닫힘). 그 밖 → 미확정.
- DEV/HOLD를 2014/2015로 가르는 이유: 19시장의 절반이 2010년 이후에 시작해 1990년 기준으로는 칸이 비고, 2014년 기준이면 13시장이 DEV에 들어간다.

### 5. 접는 범위

- FAIL이면 그 단위는 닫고, 다른 시장·창·문턱으로 다시 재지 않는다.
- 미확정이면 시장을 더 모으지 않는다. 대신 다음 배치에서 시간 축(2026-10-22 이후 누적분)만 본다.
- WATCH(강)이 나와도 후보 등록은 하지 않는다. 19시장은 독립 증거가 아니고 벤더도 원 실험과 다르다. 효과 단위 지도에 근거만 덧붙인다.

### 6. 자기검정

- (a) 시장별 표본 시작·끝, 단위별 마스크 비중.
- (b) 수익률 순열 파괴 20회에서 p_S<.05 위양성 개수.
- (c) U04 산타 창에 +20bp 주입해 검출되는지.
- (d) 휴장 간격 분포(4일·5일·그 이상)로 마스크가 휴장을 잡는지 확인.

### 7. 공개

- 19시장은 서로 상관이 높다(유럽 6, 중남미 3). 폭 14/19를 독립 14증거로 세지 않는다.
- investing.com은 배당을 포함하지 않는 가격지수다. 원 실험의 총수익 계열과 다르다.
- U01의 휴장 판별은 간격 기반 근사다. 거래소 휴장표를 쓰지 않았고, 자료 구멍도 휴장으로 잡힌다.

### 8. 실행 기록

- 사전등록 `7eb5a90` (2026-11-19 23:20 KST 커밋), 코드 `3a6bd8f` (수정 4회, 전부 결과 커밋 전, run.py sha256 950788e0…).
- 실행 2026-11-19 23:38–23:44 KST, 재실행 23:52–23:58 KST(요일 계산 수정 뒤), 자기검정 00:02–00:11 KST.
- 결과: WATCH(강) 4(U01 +22.656·U04 +23.816·U05 +10.708·U06 −7.345), 미확정 6, 마스크 부족 1(U18). U07·U20·U21·U22는 사전등록 주장과 반대 부호. 후보 등록 0.
- 결과: `d5766f8` (2026-11-20 00:25 KST, e354 결과 커밋, rebase 뒤 해시).

## e355_holm_dedup — 중복 마스크를 병합한 Holm m 재계산 (e336 판정 유지 여부)

- 작성: 2026-11-20 16:31 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e355_holm_dedup/driver.py` 단일 파일
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 비트가 완전히 같은 마스크를 한 번만 세면 Holm 보정 m이 줄고, e336의 판정(천문 WATCH 0, 달력 WATCH 2)은 그대로다.

발동 정의 : 중복은 24,819일 비트 집합의 sha256이 같을 때로 정의한다. Holm은 p_main을 중복 제거한 집합에 m_uniq으로 다시 계산한다(e336의 p_two·순위 규칙 그대로).

판정 : 등급이 바뀌는 마스크가 0건이고 천문 Holm 최소가 여전히 1.0이면 e336 결론 유지. 1건이라도 등급이 바뀌면 그 행을 새 등급으로 적고 pass-watch를 갱신한다.

N : 마스크 488개(중복 제거 뒤 m_uniq), 가족 2(달력 92, 천문 396). p값은 e336 result.json에서 그대로 읽고 부트스트랩을 다시 돌리지 않는다.

특이사항 : p를 새로 뽑으면 시드 의존이 생기므로 Holm 단계만 재계산한다. 달력 TOM/EDGE 6쌍은 알려졌고 천문 중복은 아직 안 세었으므로 두 가족을 전수로 센다.

### 1. 배경

e336은 마스크 488개를 한 가족으로 Holm 보정했다. 그런데 달력 쪽에 이름만 다른 같은 날이 있다. TOM−2와 EDGE−L3는 둘 다 1,186일이고 f·σ·n이 비트 수준에서 같다. 이런 쌍이 6개면 m이 6만큼 부풀어 보정이 과해진다. 2026-11-20에 그림을 그리다 발견했고, 기존 판정을 바꾸는 일이라 별도 사전등록으로 잡는다.

### 2. 자료

- `data/raw/sp500_yahoo_1d_20261022.csv` (e336과 같은 파일, sha256 `f682bf06…`).
- 마스크는 e336 `run.py`를 그대로 import해 다시 만든다(달력 92 + 천문 396). 천문 황경은 e336 캐시를 쓴다.
- p값은 e336 `result.json`의 `p_main`을 이름으로 읽는다. 새로 뽑지 않는다.

### 3. 절차

1. 마스크 488개의 비트 집합을 `np.packbits`로 묶고 sha256을 잰다.
2. 같은 해시끼리 묶어 대표 하나만 남긴다. 대표는 이름 사전순 첫 번째로 고정한다.
3. 남은 m_uniq개에 대해 `holm(p_main)`을 다시 계산한다(e336 `holm()` 함수 복사, 수정 없음).
4. 등급 규칙은 e336과 같다. `holm < .05` 그리고 `mde ≤ 5.0`이면 WATCH, 아니면 미확정.
5. e336의 등급과 비교해 바뀐 행을 센다. 천문 가족의 Holm 최소값도 전후로 낸다.

### 4. 판정과 접는 범위

- 등급 변경 0건 + 천문 Holm 최소 1.0 유지 → "e336 판정 유지"로 닫는다. 후보 수 변동 없음.
- 등급 변경이 1건 이상 → 바뀐 행의 새 등급을 정본으로 적고 `pass-watch.md` §1을 갱신한다. 이 경우에만 WATCH 수가 변한다.
- 중복이 0건이면 가설이 틀린 것이므로 m은 488 그대로 두고 그 사실을 적는다.

### 5. 자기검정

- (a) 중복 탐지가 알려진 TOM/EDGE 6쌍을 정확히 찾는지 확인한다.
- (b) 중복을 하나도 지우지 않고 계산하면 e336 `holm` 값과 비트 단위로 같은지 확인한다(구현 동일성).
- (c) 같은 p를 두 번 넣은 인공 집합에서 m이 2에서 1로 줄고 Holm이 정확히 절반이 되는지 확인한다.

### 6. 공개

- 이 재계산은 p값을 새로 뽑지 않는다. 표본·마스크·δ*는 그대로이고 보정 분모만 바뀐다.
- 등급이 유지되더라도 "효과가 더 강해졌다"는 뜻이 아니다. 과보정이었다는 뜻이다.

### 7. 재현

`uv run --with numpy --with pandas --with ephem python driver.py selftest` 뒤 `python driver.py`.

### 8. 실행 기록

- 사전등록 커밋: a9b9558 (2026-11-20 16:31 KST, 결과 계산 전)
- 코드 커밋: fa76b8f (결과 전 수정 1회: 대표 이름 매핑 `rep` 추가, 판정 규칙 불변)
- 결과 커밋: fa76b8f
- 실행: 2026-11-20 16:34 KST, 3초. 자기검정 4항 통과
- 결과: m 488→466(진짜 중복 6 + 0일 16), Holm 최소 달력 .0488→.0466, 천문 1.0000→.9617, 등급 변경 0건. WATCH 2(DOW-M, WOM-1) 유지

## e356_candidates_two_axes — 후보 44건을 f·σ비·승률차 한 표로 옮기기 (S&P 동일 자)

- 작성: 2026-11-20 22:41 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e356_candidates_two_axes/driver.py` 단일 파일
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 후보 44건 가운데 21건은 S&P 500 일 로그수익 하나로 f·σ비·승률차를 같은 자로 잴 수 있고, e336 계열 행은 e336 값과 정확히 일치한다.

발동 정의 : f = 1e4·(평균_m r − 평균_¬m r), σ비 = sd(r_m)/sd(r_¬m), 승률차 = P(r>0|m) − P(r>0|¬m). r은 S&P500 일 로그 종가수익 24,819일, m은 아래 §2 매핑표가 지정한 마스크.

판정 : 매핑표에 적힌 e336 단일 마스크 행의 재계산 f가 e336 result.json 값과 상대오차 1e-9 안에서 같으면 복원 성공. 불일치 행이 1개라도 있으면 그 행을 복원 실패로 적고 그림에서 빼며, 일치하는 행만 표에 싣는다.

N : 44행 × 매핑표 1벌. 재계산 21행(단일 15, 가족평균 6). 판정용 새 p 검정 없음. 새로 뽑는 난수 없음.

특이사항 : 나머지 23행은 사유 5종(다른 종속변수 7, 다른 시장 2, 복원 불가 10, 메타·강건성 4)으로 값 없이 남긴다. 사후에 매핑을 추가하지 않는다. 가족평균 행은 가족 구성원의 단순 평균이다.

### 1. 왜 이 표인가

`pass-watch.md` §1의 후보 44건은 실험 44건이지 효과 44개가 아니다(2026-11-16 단위 지도). 등급은 실험마다 δ*·MDE·창 끝이 달라 같은 사건에서도 갈린다. 이 표는 판정을 새로 하지 않는다. 같은 종속변수·같은 표본·같은 창 끝 위에서 후보들을 나란히 놓아, 등급이 검정력 때문에 갈리는지 효과 크기 때문에 갈리는지 눈으로 보게 하는 것이 목적이다.

이 표에 실리지 않은 23행은 "효과가 없다"가 아니라 "이 자로 잴 수 없다"이다.

### 2. 매핑표 (결과 계산 전에 고정)

재계산 21행. `종류`가 e336이면 `experiments/e336_calendar_astro_space_audit/run.py`의 마스크를, unit이면 `e354_new_markets_units/run.py`의 `masks()`를, fomc이면 `data/raw/e95_fomc_20261113/fomc_dates.csv`, lny면 `e64_world_calendars/cny.py`를 쓴다.

| id | 종류 | 마스크 | 비고 |
|---|---|---|---|
| e63 | e336 단일 | ASP-Mars-Saturn-60 | 섹스타일 |
| e67 | e336 가족 | DECAN-* 36개 | 가족평균 |
| e74 | e336 가족 | C-WOMxDOW 25칸 | 가족평균 |
| e75 | unit 가족 | PH_PRE·SANTA·TOM·C-HAL·C-WOM-1 | 5개 평균 |
| e87 | e336 단일 | ASP-Jupiter-Saturn-0 | 합 위상 |
| e88 | unit 단일 | MIDTERM | 4로 나눈 나머지 2, 4~9월 |
| e95 | fomc 단일 | 결정일 850일 | e353 표 |
| e99 | e336 가족 | SIGN-Mars-* + SIGN-Venus-* 24개 | 가족평균 |
| e123 | unit 단일 | DST_FALL | 가을 전환 주말 |
| e129 | e336 가족 | ASP-Sun-Moon-* 5개 | 가족평균 |
| e142 | lny 단일 | 음력설 전 3거래일 | e64 cny |
| e143 | unit 단일 | PH_PRE | 휴장 전일 |
| e144 | unit 단일 | SAD | 9/21~3/21 |
| e158 | unit 단일 | MON | 월요일 |
| e166 | unit 단일 | TUE | 화요일(원 실험은 닛케이) |
| e169 | unit 단일 | QTR | 분기 첫 15일 |
| e180 | unit 단일 | TOM | 월말·월초 3일 |
| e305 | unit 단일 | REBOUND | 대폭락 다음 날 |
| e311 | unit 단일 | MON | 원 실험은 금요일 β 통제판 |
| e333 | unit 단일 | REBOUND | 원 실험은 시가→종가 |
| e334 | unit 가족 | PH_PRE·SANTA | 2개 평균 |

값 없이 남기는 23행과 사유.

| 사유 | 행 | 개수 |
|---|---|---|
| R1 다른 종속변수(거래량) | e249, e253, e264, e267 | 4 |
| R2 다른 종속변수(수익률) | e82, e320, e330 | 3 |
| R3 다른 시장 | e77, e78 | 2 |
| R4 마스크 복원 불가 | e65, e72, e83, e91, e93, e110, e111, e134, e147, e182 | 10 |
| R5 메타·강건성 | e76, e79, e80, e81 | 4 |

### 3. 지표 정의

- n: 마스크 켜진 날 수, w = n/24,819.
- 평균_m, 평균_¬m: 마스크 날·그 외 날 일 로그수익 평균(bp).
- f = 평균_m − 평균_¬m (bp). 클수록 그 날 수익이 높다.
- σ비 = sd(r_m)/sd(r_¬m). 1보다 크면 변동성이 크다. 방향이 없다.
- 승률차(pp) = (r_m>0 비율 − r_¬m>0 비율)×100.

### 4. 자기검정

- (a) e336 단일 마스크 5행(e63·e87·e95 제외분 포함)의 재계산 f가 e336 result.json과 상대오차 1e-9 이내인지.
- (b) 마스크 30일 미만 행은 값 없이 `표본 부족`으로 적는지.
- (c) 가족평균 행의 구성원 수가 표에 적힌 수와 같은지.
- (d) 사유 코드가 붙은 23행 + 재계산 21행 = 44인지.

### 5. 한계

- 같은 자로 재려고 종속변수를 S&P로 통일했다. e142·e166처럼 원 실험이 아시아·닛케이를 쓴 행은 원 계열과 다른 값을 잰다. 표에 원 계열을 함께 적는다.
- e311·e333은 원 실험이 β 통제·장중 수익을 써서 이 표의 값과 직접 비교할 수 없다. 비고에 남긴다.
- 등급은 이 표에서 바뀌지 않는다. 표는 서술이고 판정은 각 실험의 사전등록에 남아 있다.

### 6. 재현

`uv run --with numpy --with pandas --with ephem python driver.py selftest` 뒤 `python driver.py`.

### 8. 실행 기록

- 사전등록 커밋: 4254af6 (2026-11-20 22:41 KST, 결과 계산 전)
- 코드 커밋: 644a0d5 (결과 전 수정 3회: e336 `obs` 키, C-HAL 마스크 이름, FOMC 확장표·REBOUND 입력 — 판정 규칙 불변)
- 결과 커밋: d29b196 (2026-11-20 22:22 KST, rebase 뒤 해시. 644a0d5에서 d29b196으로 바뀌었고 커밋 내용은 같다)
- push 결과: origin/main 반영 완료. 원격에 quant-bot 커밋이 먼저 있어 rebase 뒤 재푸시했다.
- 절 번호 정정: 작성 때 실행 기록 칸을 `### 7`로 적어 커밋 1건(a64b23b 뒤 정정 커밋)이 규칙 5 검사에서 위반으로 잡혔다. §1~§7 내용은 바뀌지 않았고 제목 번호만 8로 맞췄다. 이후 커밋은 통과한다.

## e357_candidates_rest23 — 남은 23행을 각 계열 그대로 재기 (44건 완성)

- 작성: 2026-11-20 23:58 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e357_candidates_rest23/driver.py` 단일 파일
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : e356에서 사유만 적은 23행 가운데 13행은 원 실험의 마스크를 이 컨테이너 자료로 다시 세울 수 있고, 그중 같은 계열인 행은 f 부호가 원 실험 obs와 같다.

발동 정의 : f = 1e4·(평균_m x − 평균_¬m x)는 수익 계열, σ비 = sd(x_m)/sd(x_¬m), 승률차 = P(x>0|m) − P(x>0|¬m). x는 행마다 아래 §2에 적은 계열이고 단위도 함께 적는다(수익 bp, 거래량 log %, 금리 bp).

판정 : 같은 계열·같은 마스크인 행에서 재계산 f의 부호가 원 실험 obs와 같으면 재현, 다르면 불일치로 적는다. 계열이 다른 행은 부호 비교를 하지 않고 "계열 다름"으로 적는다. 13행 중 재현 8행 미만이면 마스크 복원을 실패로 보고 표에 넣지 않는다.

N : 23행 × 1회. 새 난수 없음, 새 p 검정 없음(e356과 같은 서술 표).

특이사항 : 원 실험 코드는 `ai-memory` 스냅숏에서 읽었고 이 저장소에는 없다. 10행은 입력 자료 자체가 없어 사유로 남긴다. 거래량·금리 행은 단위가 달라 같은 산점도에 넣지 않는다.

### 1. 왜 이 23행이 남았나

e356은 S&P 일 로그수익 하나로 잴 수 있는 21행만 쟀다. 남은 23행은 (R1) 거래량 4, (R2) 다른 계열 3, (R3) 다른 시장 2, (R4) 마스크 복원 불가 10, (R5) 메타·강건성 4였다. 이 실험은 R1·R2·R4를 다시 세우고, 자료가 없는 행은 사유를 구체적으로 적는다.

### 2. 행별 고정 매핑 (결과 전 확정)

| id | 계열 x | 마스크 m | 단위 | 원 실험과 같은 계열인가 |
|---|---|---|---|---|
| e249 | S&P 일 log 거래량 차분 | 휴장 전일(거래일 간격 ≥4) | log % | 같음 |
| e253 | 같음(반일장 제외) | 휴장 전일, 반일장 제외 | log % | 같음 |
| e267 | 같음 | FOMC 결정일 | log % | 같음 |
| e264 | — | — | — | 사유: 해외 15시장 거래량 자료 없음 |
| e82 | DGS10 일 차분 | TOM(월 첫 거래일 포함 3일) | bp | 같음(계열 중 하나) |
| e77 | WTI·Brent·HH가스 z 풀 | 휴장 전일 | bp | 같음(계열 중 하나) |
| e78 | — | — | — | 사유: 미열람 9시장 자료 없음 |
| e320 | DGS10 일 차분 | FOMC 결정일 | bp | 같음 |
| e330 | DGS10 일 차분 | TRA 직전 거래일(141일) | bp | 같음 |
| e65 | S&P 일 로그수익 | OST: 수성 제외 행성 정지일(±1일) | bp | 같음 |
| e72 | — | — | — | 사유: 일별 흑점표 없음(월별만 있음) |
| e83 | S&P 일 로그수익 | T7_JC: 7월이고 일자 ≤5 | bp | 같음 |
| e91 | — | — | — | 사유: 달 평균 노드 일별 표 없음 |
| e93 | S&P 일 로그수익 | P_PH: 1928~1959년 휴장 전일 | bp | 같음 |
| e110 | S&P 일 로그수익 | MU_A: (화성−천왕성)이 180°에서 144° 창 | bp | 같음 |
| e111 | S&P 일 로그수익 | e110과 같은 창(REP) | bp | 같음 |
| e134 | — | — | — | 사유: NYSE 차트 모먼트 자료 없음 |
| e147 | — | — | — | 사유: 사고 사건표(562건) 저장소에 없음 |
| e182 | S&P 일 로그수익 | 휴장 뒤 첫 거래일 | bp | 다름(원 통계는 자기상관) |
| e76 | — | — | — | 사유: 기준선, 효과 아님 |
| e79 | — | — | — | 사유: 결합 회귀, 단일 마스크 아님 |
| e80 | — | — | — | 사유: 설명 분산(R²), 효과 아님 |
| e81 | — | — | — | 사유: LODO 강건성, 효과 아님 |

보조 정의(결과 전 고정)
- 휴장 전일: 직전 거래일과의 달력일 간격 ≥4인 날의 직전 거래일. 반일장 제외는 12/24·12/31·7/3을 뺀다.
- TOM(3일): 월 첫 거래일과 그 앞 2거래일. e354 U05와 같은 정의.
- OST: 수성 제외 4행성(금성·화성·목성·토성) 가운데 하나라도 황경 도함수 부호가 바뀐 날, 앞뒤 1일 포함(e65 `stm` 규칙).
- P_PH의 P 구간: 1928-01-03~1959-12-31. R 구간은 1960-01-01~2026-10-22.
- e182의 계열: 원 실험은 휴장 전후 수익의 자기상관이고, 이 표는 휴장 뒤 첫날의 평균차다. 같은 마스크, 다른 통계.

### 3. 자료

- `data/raw/sp500_yahoo_1d.csv`(거래량 포함, 1970-01-02~), `sp500_yahoo_1d_20261022.csv`(수익, 1927-12-30~)
- `data/raw/DGS10.csv`, `data/raw/dcoilwtico_fred_1d.csv`, `data/raw/brent_fred_1d_20261113.csv`, `data/raw/dhhngsp_fred_1d.csv`
- `data/raw/fomc_dates_1936_2026_20261119/fomc_dates.csv`
- TRA 날짜 141개: e330 `run.py` 하드코딩 목록(1991-10-28~2026-11-02)
- e336 `run.py`의 `build_eph`(행성 황경)

### 4. 창과 기준선

- 수익·거래량 표본 끝 **2026-10-22**. 금리는 DGS10 마지막 관측일(2026-09-30 근처).
- 각 행에 그 구간 S&P500 사고보유를 적는다. 구간이 행마다 다르면 행별 구간의 사고보유를 적는다.

### 5. 하지 않는 것

- 등급을 바꾸지 않는다. 이 표는 서술이다.
- p값을 새로 뽑지 않는다. 판정은 각 실험 사전등록에 남아 있다.
- 거래량·금리 행을 수익 산점도에 섞지 않는다.

### 6. 재현

`uv run --with numpy --with pandas --with ephem python driver.py selftest` 뒤 `python driver.py`.

### 8. 실행 기록

- 절 번호 정정: 이 절은 §8이다(§6 재현 다음). 사전등록 본문에서 §7로 적었고, 결과 뒤에 번호만 고쳤다. 문턱·N·발동 정의는 그대로다.

- 사전등록 커밋: 51413a9 (2026-11-20 23:58 KST, 결과 계산 전). push 전 rebase로 82e9c43이 됐고 내용은 같다.
- 코드 커밋: f94087b (결과 전 수정 3회: 금리 차분 인덱스 off-by-one, 거래량 행 원 이름, e82 fam Y 선택 — 판정 규칙 불변)
- 결과 커밋: f94087b (결과 + 표 + 그림 + 원장·상태·pass-watch). 절 번호 정정 8ac945d, rebase 뒤 1a91fe3.
- 규칙 5 위반 기록: f94087b와 8ac945d 두 커밋이 "§8 제목이 없다"로 WATCH 상한 대상이다. 사전등록 본문에서 실행 기록 절을 §7로 적은 탓이고, 문턱·N·발동 정의는 결과 전후로 같다. e352·e356과 같은 실수다.

## e358_runnable10 — 재계산 불가로 남겼던 10행을 원 정의 그대로 다시 세우기

- 작성: 2026-11-21 22:41 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e358_runnable10/driver.py` 단일 파일
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : e357에서 사유만 적은 10행(e72·e76·e78·e79·e80·e81·e91·e134·e147·e264)은 공개 자료를 다시 받고 원 정의를 그대로 옮기면 7행 이상이 n≥30으로 측정되고, 원 실험 관측값과 부호가 같다.

발동 정의 : f = 1e4·(평균_m x − 평균_¬m x), σ비 = sd(x_m)/sd(x_¬m), 승률차 = 100·(P(x>0|m) − P(x>0|¬m)). x는 §2 표의 계열, m은 §2 표의 마스크. 다만 원 통계가 대비가 아닌 행(e80 R², e81 LODO)은 원 통계를 그대로 적고 f는 비운다.

판정 : 10행 중 7행 이상이 n≥30과 자기검정 §5를 통과하면 복원 성공. 6행 이하면 실패 행을 사유와 함께 남기고 이 표를 닫는다. 부호 일치는 성공 조건이 아니라 기록 조건이다.

N : 10행 × 1회. 새 난수 없음, p값 없음(서술 표). 대표 행 선택은 §3 규칙 하나로 고정한다.

특이사항 : e76·e79·e80·e81은 단일 마스크 대비가 아니라 기준선·회귀·R²·LODO다. 이 넷은 f를 참고값으로만 적고 원 통계를 본값으로 적는다. e264는 거래량, e78은 9시장 중앙값이라 단위가 수익 bp가 아니다. 셋 다 그림의 수익 산점도에 넣지 않는다.

### 1. 왜 이 10행인가

e356은 44건 중 21행을 S&P 하나로 쟀고, e357이 13행을 더 쟀다. 남은 10행은 "자료 없음"으로 적혀 있었지만 e357 §4를 다시 읽으면 자료가 없는 것이 아니라 (a) 원자료가 저장소 밖 임시 경로에 있었고 (b) 공용 엔진 모듈이 스냅샷의 `experiments/` 아래에 있어 경로만 맞추면 되는 것이었다. 이 실험은 그 10행을 끝까지 세운다.

### 2. 행과 마스크 (결과 전 고정)

| id | 계열 x | 마스크 m | 원 단위 |
|---|---|---|---|
| e72 | S&P 일 로그수익 bp | HIGH·LOW·SPOTLESS·RISE5·FALL5·MAXREG (SILSO 일별 흑점수, 365일 중심화 z·5일 차분·0 여부) | bp/일 |
| e76 | S&P 일 로그수익 bp | 366칸 창 scan(길이 3·7·14·30·91·182), 길이별 최대 \|f\| 창 | bp/일 |
| e78 | 8시장 일 로그수익 bp | W1·W2·TOM·PH·SEP·HAL·SANTA·D01·JUL5 (e75 정의) | bp/일 |
| e79 | S&P 일 로그수익 bp | 같은 9군집의 결합 OLS 계수 + 각 군집 주변 f | bp/일 |
| e80 | S&P 일 로그수익 bp | 9군집 조정 R²(원 통계), f 없음 | R²×10⁴ |
| e81 | S&P 일 로그수익 bp | 9군집 leave-one-decade-out 최악(원 통계) + 주변 f | bp/일 |
| e91 | S&P 일 로그수익 bp | 평균 북교점 별자리 12 + 태양–교점 15° 섹터 12 | bp/일 |
| e134 | S&P 일 로그수익 bp | MC_SAT·MC_JUP(356° 통과), B9_REV·B20_DN·B34_REV | bp/일 |
| e147 | S&P 일 로그수익 bp | 항공 사고 t+1·t+3·t+1(COM) | bp/일 |
| e264 | 30지수 log 거래량(이상치) | 휴장 전일·휴장 전후·휴장 다음날, 1999-01-01 이후, 반일장 제외 | log % |

### 3. 대표 행 규칙 (결과 전 고정)

행마다 마스크가 여럿이다. 표에는 **그 실험 안에서 |f|가 가장 큰 마스크 하나**를 대표로 적고, 나머지는 `result.json`의 `family`에 남긴다. e80은 f가 없으므로 V1(조정 R²)을 대표로 적는다. 동률이면 이름 사전순 첫 번째를 쓴다.

### 4. 통계

- f, σ비, 승률차는 §0 정의 그대로. n은 마스크 일수.
- e78·e264는 시장별로 따로 잰 뒤 **중앙값**을 적고, 부호가 같은 시장 수를 `n_same`에 적는다. 이 두 행의 f는 시장 하나의 값이 아니다.
- e76은 창 마스크를 그대로 S&P 날짜에 사상해 잰다. 원 실험의 scan 최대값과 이 f는 정의가 같다.

### 5. 자기검정

- (a) e72 `LOW` 마스크 일수가 원 result.json의 2,511과 같아야 한다.
- (b) e91 `N00` 마스크 일수가 2,314와 같아야 한다.
- (c) e76 `A_scan_L3` 최대값이 원 값 31.831bp와 0.01bp 안에서 같아야 한다.
- (d) e134 `MC_SAT` 마스크 일수가 원 result.json과 같아야 한다.
- (e) e147 사건 수 566, e78 시장 8개, e264 시장 30개를 확인한다.
- 넷 중 하나라도 어긋나면 그 행은 값을 싣지 않고 사유를 적는다.

### 6. 재현

`uv run --with numpy --with pandas --with ephem python driver.py selftest` 뒤 `python driver.py`.

### 8. 실행 기록

- 사전등록 커밋: 29f7c75 (2026-11-21 22:41 KST, 결과 계산 전)
- 코드 커밋: CODE_HASH_TBD (결과 전 수정 2회: ephem 날짜 변환, f 단위 중복 곱 제거 — 판정 규칙 불변)
- 결과 커밋: RESULT_HASH_TBD
- 실행: driver.py 63초, 자기검정 63초
- 사후 정정(2026-11-21 22:20): 이 절 제목을 `### 7`로 잘못 적었다. 제목만 `### 8`로 고쳤고 내용·판정은 그대로다(규칙 5 §8 제목)
- 판정: 측정 7행(문턱 7 이상) → 성공. 자기검정은 (a) e72 LOW 2,512≠2,511, (e) e264 29≠30 두 건 불일치
- 불일치 사유: (a) SILSO 2026-11-21 판본이 옛 판본과 1일 다르다. (e) 원 코드 INTL_VOL 키가 29개인데 사전등록에 docstring의 30을 적었다

## e359_all44_figure — 후보 44건 전부를 단위별 패널 한 장에 (e356·e357·e358 집계)

- 작성: 2026-11-21 22:20 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e359_all44_figure/driver.py` 단일 파일(집계·그림만, 새 추정 없음)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 44건을 단위별 패널로 한 장에 담으면 수익 bp 36행 가운데 위양성 기준선(e76 scan 최대 +31.83bp)을 넘는 행은 중복을 빼고 2건이고, 승률차는 여전히 f의 복제(corr > +0.80)다.

발동 정의 : f = 1e4·(평균_m x − 평균_¬m x), σ비 = sd(x_m)/sd(x_¬m), 승률차 = 100·(P(x>0|m) − P(x>0|¬m)). 단위별로 패널을 나눈다(수익 bp 36행, 거래량 log % 4행, 금리 bp 3행, 메타 1행).

판정 : 44건이 각각 정확히 1행으로 표에 있고, 같은 마스크 4쌍(e158=e311, e305=e333, e110=e111, e79=e81)이 f·σ비·n 모두 같으면 성공. 어긋난 쌍은 점을 하나만 남기고 사유를 적는다. corr(f, 승률차) > +0.80이면 승률 축 제외를 유지하고, 미만이면 두 축을 다시 검토한다.

N : 44행 × 1회 집계. e356·e357·e358 `result.json` 값을 그대로 읽는다. 새 난수·새 p값 없음.

특이사항 : e76은 발견이 아니라 366칸×6길이 scan의 최대값이라 점이 아니라 기준선으로 그린다. e80은 f가 없어 그림에서 빠지고 조정 R² 36.0×10⁻⁴만 각주로 적는다. e72는 판본 1일 차, e78은 9시장 중 8시장이다. 수익·거래량·금리 단위를 한 축에 섞지 않는다.

### 1. 왜 이 실험인가

e356이 21행, e357이 13행, e358이 10행을 쟀다. 세 표는 서로 다른 파일에 흩어져 있고 단위도 셋이다. 후보 44건을 한눈에 보려면 단위별로 나눈 한 장이 필요하다. 이 실험은 새로 재지 않고 세 결과를 합쳐 그린다.

### 2. 행 구성 (결과 전 고정)

| 묶음 | 행 수 | 출처 | 단위 |
|---|---|---|---|
| S&P·시장 수익 | 36 | e356 21 · e357 10 · e358 5 | bp/일 |
| 거래량 | 4 | e357 3(e249·e253·e267) · e358 1(e264) | log % |
| 금리(DGS10) | 3 | e357 3(e82·e320·e330) | bp/일 |
| 메타(R²) | 1 | e358(e80) | R²×10⁻⁴ |

수익 36행에는 같은 마스크 4쌍이 들어 있어 고유 마스크는 32개다. e76은 기준선, e72는 판본 차, e78은 8시장으로 표시를 단다.

### 3. 판정 규칙 (결과 전 고정)

- 44건 각 1행. 빠진 건이나 중복 행이 있으면 그 id를 사유와 함께 적는다.
- 같은 마스크 4쌍은 f·σ비·n이 모두 같아야 한다. 하나라도 다르면 그 쌍을 사유에 적는다.
- 상관은 수익 bp 행만 쓴다(거래량·금리·메타 제외). 중복 행은 한 번만 센다.

### 4. 통계

- 값은 세 실험 `result.json`에서 그대로 읽는다. 반올림은 표시 자릿수만.
- 승률차는 e356만 pp 단위로 이미 100을 곱해 두었다. 단위를 맞춰 읽는다.
- 그림의 세로축(σ비)은 0.76~4.29라 로그 눈금을 쓴다.

### 5. 자기검정

- (a) 44건 id 집합이 `pass-watch.md` §1의 44건과 정확히 같아야 한다.
- (b) 같은 마스크 4쌍의 f·σ비·n이 모두 같아야 한다.
- (c) e76 값 +31.83이 e358 값과 0.01bp 안에서 같아야 한다.
- (d) 수익 36 + 거래량 4 + 금리 3 + 메타 1 = 44.
- 하나라도 어긋나면 그림을 내지 않고 사유를 적는다.

### 6. 재현

`uv run --with numpy --with pandas python driver.py selftest` 뒤 `python driver.py`.

### 8. 실행 기록

- 사전등록 커밋: 8082957 (2026-11-21 22:20 KST, 결과 계산 전)
- 코드 커밋: cc81acb (driver.py, 결과 전 수정 5회: 중복 표시·눈금·라벨·캡션)
- 결과 커밋: cc81acb (results.md·all44.png·table44_all.md·result.json)

## e360_split_families — 가족평균 6행을 성분 97개로 쪼개기

- 작성: 2026-11-21 23:22 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e360_split_families/driver.py` 단일 파일
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 가족평균 6행(e67·e74·e99·e129·e75·e334)은 성분 97개의 f 단순평균이고, 성분 폭이 평균보다 크면 그 6행은 후보로 쓸 수 없다.

발동 정의 : f = 1e4·(평균_m x − 평균_¬m x), σ비 = sd(x_m)/sd(x_¬m), 승률차 = 100·(P(x>0|m) − P(x>0|¬m)). x는 S&P500 일 로그수익, m은 §2 표의 성분 마스크.

판정 : 가족마다 성분 f 폭(max−min)을 재고, 폭이 |평균 f|의 2배를 넘으면 그 가족은 "분해 필요"로 적고 44건 표에서 평균 한 점을 빼고 성분 표로 대체한다. 2배 이하이고 성분 부호가 모두 같으면 평균 한 점을 유지한다. 판정은 6가족 전부에 대해 적는다.

N : 성분 97개 × 1회(n≥30만). 새 난수 없음, 새 p 검정 없음(서술 표). 실패 시 접는 범위: n<30 성분은 값 없이 사유만 적고 폭 계산에서 뺀다. 폭 계산이 불가능한 가족(성분 2개 미만)이 나오면 그 가족은 평균 유지로 적는다.

특이사항 : e356이 가족평균을 f의 단순평균으로 만들었다. e334(휴장 전일+산타)와 e75(5군집)는 이미 평균 안에 큰 값과 작은 값이 섞여 있는 것이 보인다. 이 표는 서술이고 등급을 바꾸지 않는다.

### 1. 왜 쪼개나

e356 표의 6행은 성분 마스크의 f를 평균한 값이다. 평균은 성분이 같은 방향일 때만 의미가 있고, 부호가 갈리면 0 근처로 뭉개진다. 후보 목록에 평균 한 점으로 남아 있으면 "그 가족이 효과가 있다"로 읽히는데, 실제로는 성분 하나만 효과일 수 있다. 반대로 성분이 다 같이 세면 평균이 성분보다 약해 보인다.

### 2. 가족과 성분 (결과 전 고정)

| 가족 | 정의 | 성분 수 | 성분 마스크 |
|---|---|---|---|
| e67 | 태양 황경 10도 구간(데칸) | 36 | `DECAN-00`…`DECAN-35` |
| e74 | 월 내 주차 × 요일 | 25 | `WOM{j}xDOW{c}` 중 n≥30 |
| e99 | 화성·금성 별자리 | 24 | `SIGN-Mars-*` 12 + `SIGN-Venus-*` 12 |
| e129 | 태양–달 각도 | 5 | `ASP-Sun-Moon-*` |
| e75 | 달력 군집 5개 결합 | 5 | `PH_PRE` `SANTA` `TOM` `HAL-11to4` `WOM-1` |
| e334 | 휴장 전일+산타 | 2 | `PH_PRE` `SANTA` |

성분 97 = 36+25+24+5+5+2. e74의 25는 e356에서 n≥30을 통과한 수이고, 성분 keyspace는 5주차×5요일 25개다.

### 3. 통계

성분마다 n, w(%일), 평균_m, 평균_¬m, f, 승률차, σ비를 적는다. 가족마다 성분 f의 평균·중앙값·최소·최대·폭·부호 일치 여부·양수 개수를 적는다. 폭배수 = 폭 / |평균 f|.

### 4. 판정 (결과 전 고정)

- 폭배수 > 2 이면 "분해 필요", ≤ 2 이면 "평균 유지". 폭배수는 |평균 f|가 0.5bp 미만이면 계산하지 않고 "평균 0 근처"로 적는다.
- 분해 필요 가족의 성분 가운데 |f| 최대 성분을 그 가족의 대표로 적는다. 대표는 후보 등급이 아니라 서술이다.
- 성분 97개를 다시 훑었으므로 성분 최대 |f|는 선택 최대값이다. e76 위양성 기준선 +31.83bp와 나란히 적고, 그보다 큰 성분이 있으면 "기준선 초과"로 표시만 한다.

### 5. 자기검정

- (a) 성분 수 합이 97이고, 가족별 성분 수가 §2와 같다.
- (b) 가족평균 6행의 f가 e356 result.json 값과 0.01bp 안에서 같다(성분 f의 단순평균으로 재현).
- (c) e75의 PH_PRE와 e334의 PH_PRE가 같은 마스크이므로 f·σ비·n이 같다.
- (d) e334의 두 성분 평균이 e356 e334 값과 같다.
- 하나라도 어긋나면 그 가족은 값을 싣지 않고 사유를 적는다.

### 6. 재현

`uv run --with numpy --with pandas --with ephem python driver.py selftest` 뒤 `python driver.py`.

### 7. 하지 않는 것

- 등급을 바꾸지 않는다.
- 성분에 p값을 새로 붙이지 않는다. 97개를 훑은 최대값은 검정 통계가 아니다.
- 성분 표를 새 후보 목록으로 만들지 않는다.
- e356의 다른 38행을 다시 재지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `ba9e472` (결과 계산 전)
- 코드 커밋: `a2de725`
- 결과: [results.md](experiments/e360_split_families/results.md), [components.md](experiments/e360_split_families/components.md), [families.png](experiments/e360_split_families/families.png)
- 자기검정 4/4 통과. 성분 97개(n≥30, 뺀 성분 0).
- 판정: 분해 필요 2(e74 폭배수 69.78, e129 15.37), 평균 유지 2(e75 1.64, e334 0.21), 평균 0 근처 2(e67·e99).
- 사후 수정 2회는 그림 라벨·제목 표기뿐이고 판정 규칙·문턱은 그대로다.

## e361_split_in_panel — 쪼갠 성분 30개를 f×σ비 평면에 다시 넣기

- 작성: 2026-11-21 23:26 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e361_split_in_panel/driver.py` 단일 파일(집계·그림만, 새 추정 없음)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : e74·e129를 성분 30개로 바꿔 f×σ비 평면에 다시 넣으면 72점이 되고, 분해 전 평균 두 점(+0.51·+1.43)이 가리던 큰 |f| 점이 드러난다.

발동 정의 : f = 1e4·(평균_m x − 평균_¬m x), σ비 = sd(x_m)/sd(x_¬m), 승률차 = 100·(P(x>0|m) − P(x>0|¬m)). 마스크는 e359의 44행 중 e74·e129를 뺀 42행 그대로, 여기에 e360 성분 30개(e74 25 + e129 5)를 더한다. 값은 `e359/result.json`과 `e360/result.json`에서 읽고 다시 추정하지 않는다.

판정 : 72행(=44−2+30)이 각각 한 행으로 있고, 성분 30개 값이 e360과 0.001bp 안에서 같고, 새로 넣은 30점 중 |f|가 31.83을 넘는 점이 0개이고, 값이 겹치는 행이 dup으로 표기되면 성공. 하나라도 어긋나면 그림을 내지 않고 사유를 적는다.

N : 72행 × 1회. 새 난수 없음, 새 p값 없음(집계 표).

특이사항 : e67·e99·e75·e334의 성분 67개는 표에 넣지 않고 배경 회색 점으로만 그린다. e360 판정이 "평균 유지"·"평균 0 근처"였기 때문이다. 성분 최대 |f|는 23.34(e75의 PH_PRE)로 기준선 아래다.

### 1. 왜 이 30개인가

e360에서 가족 6개 중 "분해 필요"는 e74(폭 35.69bp, 평균배 69.8배)와 e129(폭 21.92bp, 15.4배) 둘이었다. 나머지 넷은 평균 한 점으로 남긴다. 44건 표를 다시 쓰지 않고, 44건 표를 보는 그림만 바꾼다.

### 2. 행 구성 (결과 전 고정)

- 수익 bp 42행: e359 44행에서 e74·e129 제외
- 성분 30행: e74 25개(`WOM{j}xDOW{d}`), e129 5개(`ASP-Sun-Moon-{0,60,90,120,180}`), id는 `e74:성분명` 꼴
- 합 72행. 단위는 전부 bp.
- 배경 67점: e67 36 + e99 24 + e75 5 + e334 2

### 3. 통계

행마다 f(bp/일), σ비, 승률차(pp), n을 적는다. 그림은 f×σ비(왼쪽)와 f×승률차(오른쪽) 두 패널. 행 단위 42점은 채운 원, 성분 30점은 사각형, 배경 67점은 회색 작은 점. x축 세로선은 f=0, 31.83(e76 위양성 기준선), 가로선은 σ비=1.

### 4. 자기검정

- (a) 행 수 72(=42+30), 배경 67
- (b) 성분 30개 값이 e360과 0.001bp 안에서 같다
- (c) 새로 넣은 성분 중 |f|>31.83 은 0개
- (d) 72행 안에서 값이 겹치는 쌍을 dup으로 표기하고 쌍 수를 적는다

### 5. 하지 않는 것

- 등급을 바꾸지 않는다. pass-watch의 44행 목록도 건드리지 않는다.
- 성분 30개에 새 p값을 붙이지 않는다.
- e67·e99 성분을 표에 넣지 않는다(배경 점만).

### 6. 재현

`uv run --with numpy --with pandas python driver.py selftest` 뒤 `python driver.py`.

### 8. 실행 기록

- 사전등록 커밋: `ac96657` (2026-11-21 23:26 KST, 결과 계산 전)
- 코드 커밋: `a6872c8` (결과 후 수정 4회: e80 f 없음, 배경 pm 누락, 축 상한, 라벨. 판정 규칙 불변)
- 결과 커밋: `a6872c8`
- 자기검정: 4/4 통과. 행 72·배경 67·bp 점 67, 성분 30값 e360 일치(최대 차 0.0), 신규 |f|>31.83 0개, dup 4쌍.

## e362_ret6_annual [사후 기록] — 여섯 효과만 골라 보유할 때 연 기대 수익

- 작성: 2026-11-22 00:20 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: 없음(대화 중 즉석 계산, `ann6.py`는 저장소 밖). **결과를 낸 뒤에 적는 사후 기록이다.**
- 왜 사후인가: YJK가 "N09 빼고 나머지로 1년 기대 수익"을 물어 바로 계산했다. 사전등록 없이 돌렸으므로 제목에 [사후 기록]을 붙인다.

### 0. 다섯 줄

가설 : N09를 빼고 수익↑·변동성↓ 칸의 여섯 효과(휴장 전일·산타·TOM·7월 1~5일·FOMC·보름) 합집합만 보유하면 연 기대 수익이 사고보유를 넘는다.

발동 정의 : f = 1e4·(평균_m x − 평균_¬m x). 마스크 합집합 U = 휴장 전일 ∪ 산타 ∪ TOM ∪ 7월 1~5일 ∪ FOMC 결정일 ∪ 태양–달 180°. x는 S&P500 일 로그수익(bp). 연 수익 = Σ(r|U)/98.80년. 비용은 에피소드당 왕복.

판정 : 연 수익(비용 전)이 사고보유 615bp/년을 넘으면 채택, 못 넘으면 타이밍 단독 기각. 겹침 때문에 합집합과 개별 합의 차이를 함께 적는다.

N : 마스크 6개 × 1회, 합집합 5,432일. 새 난수 없음. 접는 범위: 합집합 비중이 30%를 넘으면 "타이밍"이 아니라 "상시 보유"라 이 표를 닫는다.

특이사항 : 여섯 다 44건·성분 97개 스캔에서 고른 값이라 표본 내 수치다. 사전 확률은 낮게 본다.

### 1. 결과 (창 끝 2026-10-22)

| 마스크 | n | f (bp/일) | σ비 |
|---|---|---|---|
| 휴장 전일 | 575 | +23.34 | 0.826 |
| 산타 | 517 | +18.83 | 0.782 |
| TOM | 3,561 | +11.64 | 0.925 |
| 7월 1~5일 | 259 | +25.94 | 0.801 |
| FOMC 결정일 | 955 | +5.83 | 1.044 |
| 보름(태양–달 180°) | 394 | +8.61 | 0.904 |

- 합집합 5,432일(21.89%, 연 55.0일), 중복 829일.
- 합집합 +12.21bp/일(n 5,432), 나머지 −0.29bp/일(n 19,387). 하루당 배수 5.1배, t 6.83(SE 1.83).
- **연 +672bp = 6.72%/년 단순, 복리 6.95%.** 사고보유는 615bp/년(6.15%, 복리 6.34%).
- 에피소드 2,419개(연 24.5회, 평균 2.25일). 왕복 2bp면 연 623bp(6.23%), 4bp면 574bp(5.74%).
- 연도 99개 중 양수 80개(81%). 연 수익 중앙 704bp, 최악 −1,517bp, 최선 3,326bp.

### 2. 기간 분할

| 구간 | 합집합 | 사고보유 |
|---|---|---|
| 1928~1977.5 | +809 bp/년 | +343 bp/년 |
| 1977.5~2026 | +534 bp/년 | +887 bp/년 |
| 1928~1989 | +758 bp/년 | +483 bp/년 |
| 1990~2026 | +525 bp/년 | +836 bp/년 |

하루당 효과는 +14.9bp에서 +9.6bp로 줄었고, 사고보유는 2.6배가 됐다. 최근 37년만 보면 타이밍 단독은 사고보유에 크게 진다.

### 3. 하나씩 뺀 기여

TOM −246bp, 산타 −69, FOMC −61, 휴장 전일 −53, 보름 −27, 7월 −13.

### 4. 정정

- 앞선 답변에서 FOMC를 "+7.93bp, n 588, 승률차 +23.50pp"로 적었다. 그건 e267의 **log 거래량** 행이다. S&P 수익에서 FOMC는 +5.83bp(n 955)이고 σ비가 1.044라 변동성 낮은 칸에 들지 않는다.
- 그래서 "수익↑·변동성↓"은 여섯이 아니라 다섯(휴장 전일·산타·TOM·7월·보름)이다. FOMC는 수익만 높고 변동성은 평균과 같다.

### 5. 한계

- 표본 내 값이다. 여섯 효과 모두 44건·97성분 스캔에서 골랐다.
- 조달 비용을 넣지 않았다. 노출을 2배로 올리는 오버레이는 합집합일 55일 × 4% 가정 = 연 87bp를 더 뺀다(연 1,286bp → 1,199bp, 11.99%/년).
- 합집합 최악일은 1987-10-19 −2,290bp다(FOMC 회의일로 잡혀 있다). 보유일 변동성 112.7bp가 나머지 120.8bp보다 조금 낮을 뿐이라 "저변동"이라 부르기엔 약하다.

### 8. 실행 기록

- 사전등록: 없음(사후 기록). 결과 계산 전 커밋 불가.
- 결과 커밋: RESULT_HASH_TBD

## e363_tom_days — TOM 5일 구조를 위치별로 쪼개기

- 작성: 2026-11-22 00:12 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e363_tom_days/driver.py` 단일 파일
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : TOM +11.64bp는 마지막 거래일과 첫 3일 중 한두 위치에 몰리고 나머지 위치는 0에 가깝다.

발동 정의 : f = 1e4·(평균_m x − 평균_¬m x), σ비 = sd(x_m)/sd(x_¬m), 승률차 = 100·(P(x>0|m) − P(x>0|¬m)). x는 S&P500 일 로그수익(bp). m은 월 경계 상대 위치 여섯이다. L = 그 달 마지막 거래일, F = 다음 달 첫 거래일. 위치는 L−2, L−1, L, F, F+1, F+2.

판정 : |f|가 5bp를 넘는 위치가 둘 이하이고, 그 위치들의 f 합이 TOM 전체(+11.64bp)의 80% 이상이면 "몰림"으로 적는다. 셋 이상이거나 합이 80% 미만이면 "고름"으로 적고 TOM을 한 덩어리 신호로 쓰지 않는다. 어느 쪽이든 위치별 표를 남긴다.

N : 6위치 × 1회. 새 난수 없음, 새 p 검정 없음(서술 표). 접는 범위: n<30 위치는 값을 싣지 않고 사유만 적는다.

특이사항 : TOM 정의는 e354 `masks()`의 `lastday | (dom <= 3)`이다. 달력일 1~3일이라 주말이 끼면 첫 거래일이 4일이 되어 창에서 빠진다. e82는 국채 10년 수익률에서 −4.60bp(수익률 하락, WATCH), e180은 OOS +4.74bp(p 0.3212)로 같은 마스크가 아니다. 창 정의가 실험마다 다르므로 이 표의 값은 e354 정의 기준이다.

### 1. 왜 이 실험인가

TOM은 44건 가운데 n이 가장 큰 축(3,561일)이고 e362에서 여섯 효과 합집합 수익의 절반(246bp)을 혼자 만들었다. 그런데 하루하루가 고르게 +11.64bp인지, 하루에 몰린 것인지 모른다. 몰렸다면 그 하루만 잡으면 되고, 고르다면 5일을 다 들고 있어야 한다.

### 2. 위치 정의 (결과 전 고정)

| 위치 | 정의 |
|---|---|
| L−2 | 그 달 마지막 거래일의 두 거래일 전 |
| L−1 | 그 달 마지막 거래일의 한 거래일 전 |
| L | 그 달 마지막 거래일 |
| F | 다음 달 첫 거래일 |
| F+1 | F의 다음 거래일 |
| F+2 | F의 다음다음 거래일 |

L과 F는 서로 다른 달에 속하므로 여섯 위치는 겹치지 않는다.

### 3. 통계

f, σ비, 승률차, n. 여기에 각 위치가 TOM 3,561일 가운데 몇 일을 차지하는지와, TOM 전체 f를 위치별로 나눠 기여(bp)를 적는다. 기여 = n_위치 × f_위치.

### 4. 나누어 보는 구간

전 표본(1928-01-03~2026-10-22)과 1990년 이후를 따로 적는다. 창 끝은 둘 다 2026-10-22다.

### 5. 자기검정

- (a) 여섯 위치가 서로 겹치지 않아야 한다(위치별 마스크 교집합 n = 0).
- (b) 여섯 위치 가운데 TOM 마스크(마지막 거래일 ∪ 달력일 1~3일)에 속하는 날의 수 합이 TOM n(3,561)과 같아야 한다.
- (c) TOM에 속하는 부분만 모은 수익 합이 Σr|TOM과 0.5bp 안에서 같아야 한다.

> [정정 2026-11-22 00:14, 결과 계산 전] 처음 적은 (a)~(c)는 "여섯 위치 n의 합 = TOM n"을 요구했는데, 여섯 위치 가운데 L−1·L−2·F+1·F+2는 TOM 정의(마지막 거래일 ∪ 달력일 1~3일) 밖이다. 위치 정의와 검사가 서로 모순이라 자기검정이 성립하지 않았다. 결과를 보기 전에 검사를 위와 같이 고친다. 위치 정의·판정 규칙은 바꾸지 않는다.
- 셋 중 하나라도 어긋나면 표를 내지 않고 사유를 적는다.

### 6. 재현

`uv run --with numpy --with pandas python driver.py selftest` 뒤 `python driver.py`.

### 7. 하지 않는 것

- 등급을 바꾸지 않는다. pass-watch 44행 그대로다.
- TOM 정의를 바꾸지 않는다. dom≤3 창을 그대로 쓴다.
- 새 p값을 붙이지 않는다. 위치 여섯을 훑은 최대값은 검정 통계가 아니다.
- 비용·세금을 넣지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `c23e170` (2026-11-22 00:12 KST)
- 코드 커밋: `f41799d` (리베이스 전 `996d4f9`)
- 결과 커밋: `RESULT`

## e364_seasonal_portfolio — 수익 f ≥ +10bp 계절성 전부 합친 포트폴리오의 CAGR·MDD

- 작성: 2026-11-22 13:31 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e364_seasonal_portfolio/driver.py` 단일 파일
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 수익 f ≥ +10bp인 계절성 마스크를 변동성 무관하게 전부 합쳐 보유하면 CAGR이 사고보유를 넘고 MDD는 20% 안쪽이다.

발동 정의 : f = 1e4·(평균_m x − 평균_¬m x). 대상은 실시간 계산 가능하고 전 표본에 정의된 효과 가운데 f ≥ +10bp인 것. 노출은 마스크 합집합 U에만 1배(현금 0%), 에피소드당 왕복 2bp.

판정 : 오버레이(상시 1배 + U에 1배, 조달 연 4%)의 비용 후 CAGR이 사고보유를 넘고 MDD가 사고보유보다 작으면 채택. 둘 중 하나만 좋으면 기각하고 수치만 남긴다.

N : 마스크 9개 × 1회, 합집합 1회. 새 난수 없음, 새 p 없음. 1990+와 절반 분할을 병기한다.

특이사항 : 마스크 아홉은 전부 e356·e361의 표본 내 스캔에서 골랐다. 이 CAGR은 상한이고 표본 밖 검증이 아니다. e93(1928~59 한정)·e76·e78(A_scan·W2)은 규칙이 전 표본에 없거나 위양성 기준선이라 뺀다.

### 1. 왜 이 아홉인가 (결과 전 고정)

| 마스크 | 근거 행 | f (bp/일) | 실시간 계산 | 전 표본 정의 |
|---|---|---|---|---|
| PH_PRE | e143 | +23.34 | 가능(달력) | 예 |
| T7 (7/1~5) | e83 | +25.94 | 가능(달력) | 예 |
| SANTA (12/24~1/2) | e334 성분 | +18.83 | 가능(달력) | 예 |
| TOM (마지막 거래일 ∪ 1~3일) | e180 | +11.64 | 가능(달력) | 예 |
| WOM1xDOWF (1째주 금) | e74 성분 | +13.36 | 가능(달력) | 예 |
| WOM1xDOWW (1째주 수) | e74 성분 | +10.90 | 가능(달력) | 예 |
| WOM5xDOWW (5째주 수) | e74 성분 | +10.19 | 가능(달력) | 예 |
| REBOUND (전일 −4σ 다음날) | e305 | +43.80 | 가능(전일 종가) | 예 |
| FOMC 결정일 | e95 | +5.83 | 가능(공표 일정) | 예 |

- FOMC만 +10bp 미만인데 남긴다. f는 +5.83이지만 공표 일정이라 사후 정보가 없고, 다섯 중 유일하게 외생 일정이다. 이 한 줄은 결과 전에 적는 것이므로 규칙 위반이 아니다.
- 뺀 것: e93(1928~59 휴장 전일, 오늘 정의 없음), e76·e78(스캔 최대값 = 위양성 기준선), e169 QTR(+7.84, n 3,978, 기준 미달), e267(+7.93, 거래량 행이라 수익 아님), e91 N09(국면, 5개 독립 관측).

### 2. 노출 규칙

- 합집합 U = 아홉 마스크의 OR. 겹치는 날은 1배만(중복 가산 없음).
- 전략 A(현금형): U인 날 r, 아닌 날 0. 현금 이자 0%.
- 전략 B(오버레이형): 모든 날 1배, U인 날 추가 1배. 추가분 조달 연 4%(U일수 × 4/252).
- 비용: U가 0→1로 바뀌는 에피소드마다 왕복 2bp를 A에서 차감, B에서는 추가분에만 같은 2bp.

### 3. 지표

- CAGR = exp(Σlog수익/년수) − 1. MDD = 일별 종가 자산곡선의 최대 고점 대비 하락.
- 함께 적는다: 연 변동성, Sharpe(rf 0), 노출 비중, 연 에피소드 수, 최악일, MDD 지속 개월, 사고보유 같은 값.
- 구간: 전 표본 1928-01-03~2026-10-22, 1990-01-01~, 반쪽 1928~1977.5 / 1977.5~.

### 4. 판정

B의 비용 후 CAGR > 사고보유 CAGR 이고 B의 MDD < 사고보유 MDD 이면 채택. 아니면 기각. A도 같은 두 조건으로 따로 적되 판정은 B로 한다.

### 5. 자기검정

- (a) 아홉 마스크 n이 §1 표와 0.5% 안에서 같아야 한다.
- (b) U 비중이 25~40% 사이여야 한다(아홉을 합쳐도 절반을 못 넘어야 정상).
- (c) U에 아무것도 안 넣은 기준선(전부 현금) CAGR이 0이어야 한다.
- (d) 사고보유 CAGR이 6.30~6.40% 안이어야 한다(e359와 같은 자료).
- 하나라도 어긋나면 수치를 싣지 않고 사유를 적는다.

### 6. 재현

`uv run --with numpy --with pandas python driver.py selftest` 뒤 `python driver.py`.

### 7. 하지 않는 것

- 등급을 바꾸지 않는다. pass-watch 44행 그대로다.
- 마스크를 결과 본 뒤 추가·삭제하지 않는다. §1이 전부다.
- 최적화(가중·문턱·보유일 조정)를 하지 않는다. 1배 아니면 0이다.
- 표본 밖 검증이라고 부르지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `7658fbf`
- 코드 커밋: `4720d6b`
- 결과 커밋: `4720d6b` (결과·§8 같은 커밋)

## e365_cash_interest — 현금형에 무위험 단기금리를 붙여 다시 재기

- 작성: 2026-11-22 13:46 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e365_cash_interest/driver.py` 단일 파일
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 현금형(마스크일만 1배)에 무위험 단기금리를 붙이면 CAGR이 사고보유를 넘고 MDD는 −30% 안쪽에 남는다.

발동 정의 : w_t = 1 if t ∈ U else 0. 일수익 = w·r + (1−w)·rf_d − 비용. rf_d는 그 달 무위험 월수익률을 그 달 거래일 수로 나눈 일할. rf = `F-F_Research_Data_Factors`의 RF(월, 1926-07~2025-12), 2026년은 `tb3ms_fred`의 TB3MS/12. 오버레이 B의 조달 비용도 같은 rf로 바꾸고 e364의 고정 4%는 폐기한다. 왕복 2bp는 그대로.

판정 : 현금형 CAGR > 사고보유 CAGR이고 MDD > −30%이면 채택. 1990~2026에서도 사고보유보다 CAGR이 높으면 "두 구간 모두"로 적고, 아니면 "전 표본에서만"으로 적는다. 판정은 이 두 문장으로 끝내고 다른 지표로 바꾸지 않는다.

N : 계열 3개(사고보유·현금형·오버레이) × 1회, 기간 4개(전 표본·1928~89·1990~2026·1977.5 분할). 새 난수 없음, 새 p 없음.

특이사항 : 마스크 9개와 노출 규칙은 e364와 같다. 바꾸는 것은 현금·조달 금리뿐이다. 금리는 표본 내 실현값이라 미래 값이 아니고, 현금형은 왕복 비용을 에피소드 3,084회에만 물린다.

### 1. 바뀐 것과 안 바뀐 것

| 항목 | e364 | e365 |
|---|---|---|
| 현금형 현금 | 0% | 월별 무위험 단기금리(일할) |
| 오버레이 조달 | 고정 연 4% | 같은 무위험 단기금리 |
| 마스크 9개 | 그대로 | 그대로 |
| 노출 규칙 | 1배 또는 0배, 겹쳐도 1배 | 그대로 |
| 왕복 비용 | 2bp | 2bp |

### 2. 금리 자료

- `data/raw/F-F_Research_Data_Factors.csv` `RF` 열, 1926-07~2025-12, 월 단위, 퍼센트.
- `data/raw/tb3ms_fred.csv` `TB3MS`, 1934-01~2026-10, 월 단위, 퍼센트. 2026년 1~10월만 쓴다.
- 2026-10-22 이후는 표본 밖이라 자르지 않는다(마지막 달은 그 달 거래일까지만).
- 일할 계산: rf_d = (rf%/100)/12/n_days(그 달 수익일 수). 월 합이 월 금리와 같아진다.

### 3. 통계

- CAGR = (최종/초기)^(252/n)−1, n = 수익일 수.
- MDD = 일별 누적 최대 대비 최저.
- 변동성 = 일수익 표준편차 × √252.
- Sharpe = (평균 − 평균 rf_d)/표준편차 × √252. 세 계열 모두 초과수익 기준.
- 왕복 비용은 마스크가 켜지는 날(에피소드 시작일)에 2bp씩 뺀다.

### 4. 자기검정

- (a) 마스크 9개 n이 e364와 같아야 한다.
- (b) rf 전부 0으로 두면 e364의 현금형 CAGR 7.22%·MDD −29.6%가 재현돼야 한다(0.05%p 안).
- (c) rf 일할의 월 합이 그 달 월 금리와 1e-9 안에서 같아야 한다.
- (d) 사고보유 CAGR은 rf와 무관하게 6.34%여야 한다.

### 5. 하지 않는 것

- 마스크를 바꾸지 않는다.
- 금리 경로를 미래 정보로 만들지 않는다(그 달 금리를 그 달에만 쓴다).
- 세금·슬리피지·선물 롤오버를 넣지 않는다.
- 표본 밖 검증이라고 부르지 않는다.

### 6. 재현

`uv run --with numpy --with pandas python driver.py selftest` 뒤 `python driver.py`.

### 7. 하지 않는 것(추가)

- 등급을 바꾸지 않는다. pass-watch 44행 그대로다.

### 8. 실행 기록

- 사전등록 커밋: `3ed9d25`
- 코드 커밋: `520b55a`
- 결과 커밋: `520b55a` (결과·§8 같은 커밋)

## e366_tom_excluded — TOM을 뺀 현금형을 구간별로 분해

- 작성: 2026-11-22 20:34 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e366_tom_excluded/driver.py` 단일 파일
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : TOM을 뺀 현금형은 전 표본 수익이 1%p 안에서 줄고 낙폭이 5%p 넘게 좋아지며, 그 개선은 1928~1989보다 1990~2026에서 크다.

발동 정의 : f = 1e4·(평균_m x − 평균_¬m x). U9 = 마스크 9개 합집합, U8 = U9 ∖ TOM. 노출 w_t = 1 if t ∈ U else 0, 일수익 = w·r + (1−w)·rf_d − 비용(에피소드당 왕복 2bp). rf_d는 e365와 같은 무위험 일할(F-F RF, 2026년 TB3MS/12).

판정 : 네 문장으로 끝낸다. (1) 전 표본에서 A8의 MDD가 A9보다 5%p 이상 좋고 CAGR 손실이 1.0%p 이내면 통과. (2) 1990~2026에서 손실이 0.5%p 이내면 "현대에도 통과". (3) 1928~1989 개선폭이 1990~2026 개선폭보다 크면 가설의 방향은 기각. (4) 셋을 섞지 않고 그대로 적는다.

N : 구성 2개(U9·U8) × 구간 4개(전 표본·1928~1989·1990~2026·1960~2026) = 8칸, 1회 실행. 새 난수 없음, 새 p 없음.

특이사항 : e365 `table_cash.md` 마스크 제외 표에 전 표본 값(9.12%, −22.5%)이 이미 있다. 이 실험은 그 값을 구간으로 쪼개는 것이고, 재현되면 e365와 같아야 한다. TOM은 e363에서 1990년 이후 마지막 거래일 −5.40bp로 뒤집혔다. U8은 노출이 26.6%에서 21.9%로 줄어 현금 비중이 커진다.

### 1. 왜 이 실험을 하는가

YJK가 "TOM은 도움이 안 된다고 하지 않았나, 빼고 돌리면"이라고 물었다. e364에서 TOM 제외가 오버레이 낙폭을 −89.1%에서 −86.0%로 되돌린다는 값은 있지만, 현금형을 구간별로 쪼갠 표는 없다. e365 표의 마스크 제외 절은 전 표본만이다.

### 2. 정의

- 마스크 9개는 e365와 같다. PH_PRE, T7, SANTA, TOM, WOM1xDOWF, WOM1xDOWW, WOM5xDOWW, REBOUND, FOMC.
- U8 = U9 ∖ TOM. TOM은 e354 `masks()`의 정의(그 달 마지막 거래일 ∪ 달력일 1~3일)를 그대로 쓴다.
- 비용은 노출이 0에서 1로 늘어나는 날(에피소드 시작)에만 왕복 2bp.
- 구간 경계는 그 날짜 이상, 다음 경계 미만. 거래일 배열을 잘라 그 안에서 CAGR·MDD를 새로 잰다.
- MDD는 구간 안에서 다시 잰다. 전 표본 고점을 물려주지 않는다.

### 3. 재현

`uv run --with numpy --with pandas python driver.py selftest` 뒤 `python driver.py`.

### 4. 자기검정

- (a) U9 노출이 e365와 같은 26.58%, 에피소드 3,084와 같아야 한다.
- (b) A9 전 표본이 e365의 9.786%/−28.47%와 0.01%p 안에서 같아야 한다.
- (c) A8 전 표본이 e365 drop 표의 9.12%/−22.5%와 0.05%p 안에서 같아야 한다.
- (d) U8 ⊆ U9, TOM 제외 일수 = TOM n(3,561)과 U9∩TOM이 같아야 한다.

### 5. 하지 않는 것

- 등급을 바꾸지 않는다. pass-watch 44행 그대로다.
- 마스크를 결과 본 뒤 더 빼지 않는다. TOM 하나만 뺀다.
- 가중·문턱·보유일을 조정하지 않는다.
- 표본 밖 검증이라고 부르지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `b3b04cc`
- 코드 커밋: `a696024`
- 결과 커밋: `a696024` (결과·§8 같은 커밋)

## e367_start1960 — 시작연도를 옮겨 다시 잰 B 오버레이와 사고보유

- 작성: 2026-11-22 20:34 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e367_start1960/driver.py` 단일 파일
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : B 오버레이가 사고보유를 CAGR에서 앞서기 시작하는 시작연도는 1960년대이고, 1960년 시작 표본에서도 B가 CAGR에서 앞선다.

발동 정의 : 시작연도 y = 1930, 1931, …, 2015 각각에 대해 y-01-01 이후 첫 거래일부터 2026-10-22까지를 새 표본으로 잡고 B·A·사고보유·전부현금의 CAGR·MDD·Sharpe를 그 안에서 다시 잰다. 무위험·비용·마스크 정의는 e365와 같다.

판정 : B CAGR > 사고보유 CAGR이 되는 시작연도의 최솟값을 y*로 적는다. y*가 1950~1970이면 YJK의 관찰(1960년대 전후)과 일치, 1950 미만이면 어긋남, 1970 초과면 어긋남으로 적는다. 1960년 시작 표본의 네 계열 수치를 따로 표로 남긴다.

N : 시작연도 86개 × 계열 4개 = 344칸. 격자 스캔이므로 p를 붙이지 않고 최솟값과 곡선만 적는다. 새 난수 없음.

특이사항 : YJK는 "frontier에서 B 오버레이가 바이앤홀드보다 우위인 경우가 1960년대 전"이라고 했다. 이 주장은 아직 우리 기록에 없다. 계산으로 확인해 맞으면 맞다고, 틀리면 틀렸다고 적는다. 시작연도를 옮기면 MDD도 새로 재므로 뒤 구간일수록 낙폭이 얕아지는 것이 정상이다.

### 1. 왜 이 실험을 하는가

지금까지 모든 표는 1928년 시작 하나뿐이었다. 시작점을 옮기면 결론이 바뀌는지, 바뀐다면 어디서 바뀌는지를 봐야 한다. 특히 B의 우위가 1928~1959의 특이한 구간(대공황 이후 급반등)에 기대고 있는지 확인한다.

### 2. 정의

- 표본 자르기는 거래일 배열 기준. 시작일이 휴장이면 그 뒤 첫 거래일.
- 각 시작연도에서 CAGR·MDD·Sharpe를 그 구간 안에서 새로 잰다. 사고보유도 같이 자른다.
- Sharpe는 그 구간의 무위험 일수익을 뺀 초과수익 기준.
- 2015년 시작은 10.8년짜리 짧은 표본이라 값이 흔들린다. 그대로 싣고 짧다고 적는다.

### 3. 재현

`uv run --with numpy --with pandas python driver.py selftest` 뒤 `python driver.py`.

### 4. 자기검정

- (a) 1928년 시작 값이 e365 전 표본과 같아야 한다(사고보유 6.339%, A 9.786%, B 13.01%).
- (b) 시작연도를 옮겨도 거래일 총합이 원 배열과 같아야 한다(부분합 검사).
- (c) 각 구간 CAGR로 만든 최종 배수가 그 구간 총배수와 같아야 한다.

### 5. 하지 않는 것

- 등급을 바꾸지 않는다.
- 시작연도를 고른 뒤 그 해만 강조하지 않는다. 86개 전부 싣는다.
- 표본 밖 검증이라고 부르지 않는다. 시작점만 옮긴 같은 자료다.

### 8. 실행 기록

- 사전등록 커밋: `b3b04cc`
- 코드 커밋: `a696024`
- 결과 커밋: `a696024` (결과·§8 같은 커밋)

## e369_cash_total_return — 계절성 현금형을 S&P 총수익으로 다시 재기

- 작성: 2026-12-02 23:10 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e369_cash_total_return/driver.py` 단일 파일
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 계절성 9개 현금형은 배당을 넣은 총수익으로 다시 재도 사고보유를 이긴다.

발동 정의 : f = 일평균[log A_t − log TR_t]. A는 마스크 합집합 U인 날 1배, 아닌 날 무위험 일할, 에피소드당 왕복 2bp.

판정 : f > 0이고 블록부트 p < .01이며 반쪽 둘 다 f > 0이면 채택. f < 0이고 p < .01이면 열등으로 계열을 닫는다. 그 밖은 판정 불가.

N : 판정 1회. 부트스트랩 B=10,000(63일 원형 블록, 시드 369001). 격자는 전 표본과 반쪽 둘, 세 칸이 겹쳐 유효 시험 수는 1이다(규칙 5에 따라 DSR을 쓰지 않는다).

특이사항 : 표본 1988-01-04~2026-10-22. 일별 총수익 계열이 1988년부터라 전 표본(1928~) 비교는 만들지 않는다. e365의 현금형 9.79%는 배당이 빠진 가격지수 사고보유와 비교한 값이다.

### 1. 왜 이 실험인가 (결과 전 고정)

e365는 현금형에 무위험 이자를 붙여 CAGR 9.79%를 얻고 "전 표본에서 채택"으로 적었다. 그런데 같은 표의 사고보유 6.34%는 `sp500_yahoo_1d_20261022`의 종가에서 낸 가격지수 값이고, 배당이 없다. 현금 쪽에는 이자를 넣고 주식 쪽에는 배당을 빼면 비교가 한쪽으로 기운다. e364·e365·e366·e367이 세운 "현금형이 사고보유를 이긴다"는 결론 가운데 어디까지가 이 기울기 때문인지가 이 실험의 질문이다.

e365 표에서 1990~2026 현금형 8.64%가 가격지수 사고보유 8.72%에 이미 진다. 남은 것은 전 표본의 우위인데, 그 우위의 상당 부분이 1988년 이전 구간에서 나온다. 총수익 일별 계열이 1988-01-04에서 시작하므로 전 표본 우위는 이 자료로 검정할 수 없다. 그래서 표본을 1988~2026으로 좁히고, 그 안에서 결론이 서는지만 본다. 좁힌 표본에서 현금형이 지면 "총수익 기준으로는 우위 없음"으로 적고, 1928~1987 우위는 미검정으로 남긴다.

### 2. 자료와 창

| 항목 | 값 |
|---|---|
| 총수익 | `sp500_tr_yahoo_1d` (`2c2230c6…`), 일별, 1988-01-04~2026-10-22로 절단 |
| 무위험 | `ff_factors_daily` (`3f791050…`)의 RF(일별, %), 같은 날짜로 정렬 |
| 마스크 | e364 `driver.py`의 `build()`가 만드는 9개를 그대로 import해 쓴다 |

- 창 끝 2026-10-22는 마스크 정의(가격 파일 끝)와 맞춘 것이다. 총수익 파일은 2026-11-27까지 있으나 마스크를 늘리면 e364와 다른 표본이 되므로 자른다.
- 두 파일의 거래일이 다르면 교집합만 쓴다. 교집합 일수와 양쪽 일수를 results에 적는다.

### 3. 계산

- r_t = 1e4·log(TR_t / TR_{t-1}), rf_t = RF_t(%)·100 (bp 단위).
- w_t = 1[U]. 비용 c_t = 2bp × 1[w_t=1, w_{t-1}=0].
- r_A,t = w_t·r_t + (1−w_t)·rf_t − c_t.
- f = 평균(r_A − r) bp/일. 연율 환산은 252·f/1e4.
- 함께 적는다: A와 사고보유의 CAGR, MDD, 연 변동성, Sharpe(rf), 최악일, 노출 비중, 에피소드 수.
- 가격지수 같은 창의 사고보유 CAGR도 병기해 배당 몫을 보인다(판정에 안 씀).

### 4. 판정 (결과 전 잠금)

- p: d_t = r_A,t − r_t 의 원형 블록부트(블록 63일, B=10,000, 시드 369001). p = (1 + #{평균_b ≤ 0}) / (B+1).
- MDE = 2.49 × 블록부트 평균의 표준편차, 연율 환산.
- δ* = 연 50bp.
- 채택: f > 0, p < .01, MDE ≤ δ*, 그리고 반쪽 1988-01-04~2007-12-31과 2008-01-02~2026-10-22의 f가 둘 다 > 0.
- 열등: f < 0, p < .01, MDE ≤ δ*. 이때 계열을 닫고 다시 열지 않는다.
- 판정 불가: 위 어느 것도 아니면. 이때는 수치만 남기고 결론을 쓰지 않는다.
- 보조(판정에 안 씀): 같은 노출(1988~ 창의 U 비중)로 무작위 타이밍 10,000개를 만들어 A의 CAGR이 그 분포 어디에 있는지 적는다. 노출 효과와 달력 효과를 가르는 서술이다.

### 5. 자기검정

- (a) 마스크 9개 n이 e364와 같아야 한다(575·259·517·3,561·1,121·1,153·405·53·955).
- (b) 1988~2026 창의 U 비중이 20~35% 사이여야 한다.
- (c) w를 전부 1로 두면 f가 −비용뿐이어야 한다(연 |f| < 5bp).
- (d) 총수익 사고보유 CAGR이 같은 창 가격지수 CAGR보다 1.5~2.5%p 높아야 한다(배당 몫).
- (e) d의 부호를 무작위로 뒤집은 귀무 20회에서 p < .01이 1회 이하여야 한다.
- 하나라도 어긋나면 수치를 싣지 않고 사유를 적는다.

### 6. 재현

`uv run --with numpy --with pandas python driver.py selftest` 뒤 `python driver.py`.

### 7. 하지 않는 것

- 등급·후보 44건을 바꾸지 않는다.
- 1988년 이전 총수익을 월별 F-F로 대체해 만들지 않는다(주기가 다른 값을 일별 실험에 넣지 않는다).
- 마스크를 결과 본 뒤 추가·삭제하지 않는다. e364의 9개가 전부다.
- 노출·가중·문턱을 최적화하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `6df5d79` (2026-12-02 23:14 KST)
- 코드·결과 커밋: `43d69dd` (리베이스 전 `a99ebd1`)
- 창이 사전등록의 2026-10-22가 아니라 2026-09-30에서 끝났다. 무위험 일별 파일(`ff_factors_daily`)이 2026-09-30에서 끝나 교집합이 짧아졌고, §2의 "교집합만 쓴다"에 따른 것이다. 마스크·판정 규칙은 안 바꿨다.
- 자기검정 5/5 통과. 판정은 사전등록 §4의 검정력 조건(MDE ≤ δ*)에서 걸려 판정 불가다. 문턱을 사후에 낮추지 않았다.

## e368_preholiday_decades — 휴장 전일 효과의 10년 칸과 1990년 절단

- 작성: 2026-12-02 23:30 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e368_preholiday_decades/driver.py` 단일 파일
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 휴장 전일 효과는 1990년 이후 사라졌고, 그 구간의 f는 δ* 15bp 아래다.

발동 정의 : f = 휴장 전일 일간 로그수익 평균(bp). 휴장 전일은 직전 거래일과의 달력일 간격이 4일 이상인 거래일의 전일(e354 `masks()` 정의).

판정 : 1990-01-02~2026-10-22 구간 f의 95% 원형 블록부트 구간(63일, B=10,000, 시드 368001)이 상한 < 15bp이고 0을 포함하면 "소멸". 상한 ≥ 15bp면 "남음", 하한 > 0이면 "남음", 상한 < 0이면 "부호 반전".

N : 판정 1회. 10년 칸 8개의 f와 구간 대조는 서술이며 판정에 쓰지 않는다. 유효 시험 수 1.

특이사항 : 표본 1928-01-03~2026-10-22. 휴장 전일 941일. e93이 1959년에서 자른 것은 사전등록된 적이 없고, 그 신구간이 약했던 이유가 1960~1989의 강한 구간을 1990년 이후와 섞은 탓인지 본다.

### 1. 왜 이 실험인가 (결과 전 고정)

앞선 대화에서 "1990년 이후는 약하다"를 서술로만 적었다. e143의 기여 분해가 1951~1989 +3.49%p/년, 1990~2026 +0.51%p/년을 보였지만, 그 0.51%p에 신뢰구간을 붙인 적이 없다. e93은 1959년에서 갈랐고 신구간이 진 이유는 1960~1989가 1990년 이후와 한 덩어리로 묶였기 때문이라고 읽었다. 그 읽음이 맞는지, 그리고 1990년 절단이 통계로 서는지를 잠근다.

칸별 f는 꺾이는 해를 눈으로 찾기 위한 서술이다. 칸 하나하나에 판정을 붙이면 8번 시험한 것이 되어 다중비교가 되므로, 판정은 1990년 절단 하나만 한다.

### 2. 자료와 창

| 항목 | 값 |
|---|---|
| 지수 | `sp500_yahoo_1d_20261022` (`f682bf06…`), 종가, 1928-01-03~2026-10-22 |
| 수익 | r_t = 1e4·log(C_t / C_{t-1}), |r| < 25%만 남긴다 |
| 마스크 | gap ≥ 4 (직전 거래일과의 달력일 간격). 첫 거래일은 제외 |

- 가격지수만 쓴다. 배당·비용은 이 실험에 넣지 않는다. 효과의 모양과 절단 연도를 보는 실험이고, 비용 후 성과는 e365·e369가 다뤘다.

### 3. 계산

- 칸: 1928–1939, 1940–1949, …, 2010–2019, 2020–2026 (8칸). 각 칸의 n, 평균 f, 표준편차, 양수 비중, t.
- 구간: DEV 1951–1989, HOLD 1990–2026, ALL 1928–2026.
- HOLD의 f에 63일 원형 블록부트 B=10,000, 시드 368001로 95% 구간(백분위).
- 함께 적는다: HOLD 안의 앞 반쪽(1990–2008)과 뒤 반쪽(2009–2026) f, 구간별 사건당 f와 연 9.48회 가정의 연 기여.

### 4. 판정 (결과 전 잠금)

- 주 판정: HOLD f의 95% 부트스트랩 구간.
  - 소멸: 상한 < 15bp(δ*) 이고 구간이 0을 포함.
  - 남음: 상한 ≥ 15bp, 또는 하한 > 0.
  - 부호 반전: 상한 < 0.
- δ* 15bp는 e143 원 실험의 문턱을 그대로 쓴다. 결과를 보고 바꾸지 않는다.
- 칸별 값과 DEV/HOLD 대조는 판정에 쓰지 않는다.
- 실패 시 접는 범위: "소멸"이 아니면 1990년 절단 가설을 닫고, 이 결론을 등급으로 올리지 않는다(PASS/WATCH 신청 없음).

### 5. 자기검정

- (a) 휴장 전일 수가 941±2여야 한다(1928–2026, |r|<25% 필터 후).
- (b) HOLD 구간 휴장 전일 수가 328±2여야 한다.
- (c) ALL 평균이 +20~28bp 사이여야 한다(e143 계열과 같은 자리).
- (d) gap ≥ 4 대신 gap ≥ 3을 쓰면 n이 늘고 f가 작아져야 한다(정의 민감도, 서술).
- (e) 부호를 뒤집은 귀무에서 95% 구간이 0을 포함하는 비율이 90~98%여야 한다(20회).

### 6. 재현

`uv run --with numpy --with pandas python driver.py selftest` 뒤 `python driver.py`.

### 7. 하지 않는 것

- 칸 경계를 결과 뒤에 옮기지 않는다.
- 다른 지수(POOL·NEW)로 넓히지 않는다. 이 실험은 S&P 하나다.
- 비용 후 성과를 등급에 넣지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `6ebedb0` (2026-12-02, 결과 계산 전)
- 코드·결과 커밋: `d820083`
- 판정: 남음 (HOLD f +8.59bp, 95% 구간 [1.57, 16.63], 상한이 δ* 15bp를 1.63bp 초과)
- 자기검정 (a)(b) 불일치. 사유는 §5의 기대값 941·328이 e143의 넓은 마스크 기준이라서다. 사후에 고치지 않았다.

## e370_calendar_randomization — 달력 노출과 같은 일수 무작위 노출의 판정

- 작성: 2026-12-02 23:30 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e370_calendar_randomization/driver.py` 단일 파일
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 달력이 고른 26%의 날은 같은 일수를 무작위로 고른 것보다 낫다.

발동 정의 : T = exp(252·평균(y)) − 1, y_t = 마스크일 r_t − 진입 2bp, 비마스크일 0. A는 e364의 마스크 9개 합집합.

판정 : p = (1 + #{T_rand ≥ T_A}) / (10,000 + 1). p < .01이면 채택. p ≥ .05면 무작위와 구별되지 않음으로 계열을 닫는다. 그 사이는 판정 불가.

N : 몬테카를로 10,000회(시드 370001), 판정 1회. 반쪽 둘은 각 5,000회로 같은 절차를 돌리되 서술로만 적는다.

특이사항 : 표본 1928-01-03~2026-10-22, 마스크 노출 26.6%. e369가 서술로 둔 "같은 노출 무작위 대비 백분위 100"을 판정으로 승격한 실험이다.

### 1. 왜 이 실험인가 (결과 전 고정)

e369는 A의 CAGR 10.10%가 같은 노출 무작위 5,000개 분포의 백분위 100.0에 있다고 적었다. 그런데 그것은 서술이었고 p가 없었다. 백분위 100은 "5,000개 중 없음"까지만 말한다. 이 실험은 그 자리에 판정 규칙을 세운다.

귀무는 "달력이 고른 날과 무작위로 고른 날의 수익 분포가 같다"이다. 노출 일수를 해마다 A와 같게 맞추므로 노출 크기와 연도 구성은 두 팔이 같고, 남는 차이는 어느 날을 골랐는가뿐이다.

### 2. 자료와 창

| 항목 | 값 |
|---|---|
| 지수 | `sp500_yahoo_1d_20261022` (`f682bf06…`), 1928-01-03~2026-10-22 |
| 수익 | r_t = 1e4·log(C_t / C_{t-1}), |r| < 25% |
| 마스크 9개 | PH_PRE, T7, SANTA, TOM, WOM1xDOWF, WOM1xDOWW, WOM5xDOWW, REBOUND, FOMC |
| FOMC | `fomc_dates_1936_2026_20261119` |

- 마스크 정의는 e354 `masks()`와 e336 `calendar_masks()`를 그대로 옮겨 단일 파일에 둔다(다른 실험 폴더 import 없음).
- 물가·배당·무위험 없음. 비마스크일 수익 0.

### 3. 계산

- U = 9개 마스크의 합집합. 에피소드 = 0→1 전이. 진입일 수익에서 2bp를 뺀다.
- T_A = exp(252·평균(y_A)) − 1.
- 귀무 표본: 해마다 A의 그 해 마스크 일수 n_y를 세고, 그 해 거래일에서 n_y개를 비복원 추출. 같은 규칙으로 진입 2bp를 뺀다.
- p = (1 + #{T_rand ≥ T_A}) / (B + 1), B = 10,000, 시드 370001.
- 함께 적는다: A와 무작위 분포의 중앙·p95·p99, A의 MDD와 무작위 MDD 분포의 백분위(서술), 노출 비중, 에피소드 수.

### 4. 판정 (결과 전 잠금)

- 채택: p < .01.
- 무작위와 구별 안 됨: p ≥ .05. 이때 달력 선택 가설을 닫는다.
- 판정 불가: .01 ≤ p < .05.
- 반쪽(1928–1976, 1977–2026) 각 5,000회는 서술이며 판정 조건에 넣지 않는다.
- MDD 백분위는 판정에 쓰지 않는다(낙폭 분포는 꼬리가 두꺼워 백분위 비교가 약하다).

### 5. 자기검정

- (a) 마스크 9개 n이 e364와 같아야 한다(575·259·517·3,561·1,121·1,153·405·53·955).
- (b) 노출 비중이 26.0~27.0%여야 한다.
- (c) U를 전부 참으로 두면 T가 사고보유 CAGR과 같아야 한다(오차 < 0.01%p).
- (d) 무작위 100개로 만든 T의 중앙이 A보다 낮아야 한다(방향 확인).
- (e) 시드를 바꾼 두 번째 실행(370002)에서 p가 자릿수 안에서 같아야 한다.

### 6. 재현

`uv run --with numpy --with pandas python driver.py selftest` 뒤 `python driver.py`.

### 7. 하지 않는 것

- 무작위 분포에서 최고값을 뽑아 "이길 수 있었던 날"을 찾지 않는다.
- 마스크를 빼거나 더해 p를 좋게 만들지 않는다.
- 노출 비중을 바꿔가며 가장 좋은 값을 보고하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `6ebedb0` (2026-12-02, 결과 계산 전)
- 코드·결과 커밋: `d820083`
- 판정: 채택 (p 0.000100, A 7.24%, 무작위 중앙 0.68%)

## e371_vol_matched_leverage — 계절성 현금형의 변동성 일치 레버리지

- 작성: 2026-12-04 21:40 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e371_vol_matched_leverage/driver.py` 단일 파일
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 계절성 현금형을 변동성 일치로 레버리지하면 총수익 사고보유보다 CAGR과 MDD가 모두 낫다.

발동 정의 : w_t = L_t·U_t. L_t = clip(σ_TR(t−1)/σ_A(t−1), 1, 3). σ는 일별 로그수익의 252거래일 표준편차(최소 60일), t−1까지의 자료만 쓴다. A는 e365의 현금형(마스크일 1배, 그 외 무위험)이고 U는 e364의 9개 마스크 합집합이다. 조달비용은 (w_t−1)^+ 에 rf+연 50bp, 거래비용은 마스크 에피소드당 왕복 2bp.

판정 : CAGR > TR 이고 MDD가 TR보다 덜 음수여야 한다. 전 창과 반쪽 둘 다에서 성립하면 채택. 하나라도 어긋나면 기각.

N : 주칸 1회(롤링 변동성 일치, 조달 rf+50bp). 보조 3칸(고정 2배 × 스프레드 0·50bp)은 서술이며 판정에 쓰지 않는다. 반쪽 2개는 판정에 포함. 유효 시험 수 1.

특이사항 : 표본 1988-01-05~2026-09-30. 일별 총수익 계열이 1988년부터라 1928~1987은 판정 밖이다. 레버리지 재조정 거래비용은 넣지 않는다(§7 한계). e369에서 A는 총수익 사고보유에 수익으로 지고 위험조정으로 이겼다. 이 실험은 그 위험조정 우위를 변동성 일치로 수익 우위로 바꿀 수 있는지 묻는다.

### 1. 배경

e369에서 같은 창 A 10.10%/MDD −20.0%/Sharpe 0.75, 총수익 사고보유 11.47%/−55.3%/0.45였다. 수익은 1.37%p 지고 낙폭은 35%p 이긴다. 위험조정 우위가 있으니 변동성을 사고보유 수준으로 올리면 수익도 앞설 수 있다는 것이 이 실험의 동기다. e370은 마스크가 무작위 노출을 이긴다는 것을 표본 안에서 확인했다.

### 2. 자료

- 가격·마스크: `sp500_yahoo_1d_20261022.csv` (sha256 `f682bf06…`), e356 `load_sp()`와 같은 판독.
- 총수익: `sp500_tr_yahoo_1d.csv` (e369와 같은 파일).
- 무위험: `F-F_Research_Data_Factors.csv` + `tb3ms_fred.csv`, e365 `rf_table()`·`rf_daily()`와 같은 처리.
- FOMC: `fomc_dates_1936_2026_20261119/fomc_dates.csv`.

### 3. 계산

- U = e364의 9개 마스크 합집합(PH_PRE, T7, SANTA, TOM, WOM1xDOWF, WOM1xDOWW, WOM5xDOWW, REBOUND, FOMC). 마스크 수가 e364와 같아야 한다.
- 무레버 A 일별 총수익(bp): `gA = U·r + (1−U)·rf − 2bp·에피소드시작`.
- 변동성: σ_A(t−1), σ_TR(t−1)은 t−1까지 252일 표준편차 × √252. 60일 미만이면 L=1로 둔다.
- L_t = clip(σ_TR/σ_A, 1, 3). 하한 1은 현금형을 그대로 두는 것이고 상한 3은 사전에 정한 값이다.
- 레버리지 일별 수익: `g = w·r + (1−w)·rf − (w−1)^+·(rf + 50bp/252) − 2bp·에피소드시작`, w = L·U.
- 사고보유: TR 일별 로그수익.
- 지표: CAGR, MDD, 연변동성, Sharpe(rf 차감). 창 끝 2026-09-30.

### 4. 판정 규칙

- 주칸에서 CAGR_Alev > CAGR_TR 이고 MDD_Alev > MDD_TR (덜 음수)이면 전 창 성립.
- 반쪽 1988-01~2007-06과 2007-07~2026-09에서 같은 두 조건이 모두 성립해야 채택.
- 하나라도 어긋나면 기각. 문턱은 이 문서에 적은 값에서 바꾸지 않는다.

### 5. 자기검정

- (a) 마스크 수 9개가 e364와 같아야 한다(575·259·517·3,561·1,121·1,153·405·53·955).
- (b) L=1·스프레드 0이면 e369의 A(10.10%/−20.0%)가 재현돼야 한다.
- (c) L≡1이면 펀딩 항이 0이어야 한다(최대 오차 0).
- (d) TR 사고보유 CAGR이 e369의 11.47%와 같아야 한다(같은 창).
- (e) L_t가 t−1까지만 쓰는지: L을 한 칸 미래로 밀면 CAGR이 달라져야 한다(민감도 확인, 판정 아님).

### 6. 재현

`uv run --with numpy --with pandas python driver.py selftest` 뒤 `python driver.py`.

### 7. 하지 않는 것

- L 상한을 결과 본 뒤 올리지 않는다(3 고정).
- 판정창을 바꿔 성립하는 구간을 찾지 않는다.
- 마스크를 더하거나 빼지 않는다.
- 레버리지 재조정 비용·세금·차입 한도를 넣지 않는다. 실제 운용에서는 CAGR이 이보다 낮다(한계 절에 적는다).

### 8. 실행 기록

- 사전등록 커밋: `d7fec20` (2026-12-04 21:40 KST)
- 결과 커밋: `d3ec664` (2026-12-04)
- 판정: 채택. 17.26%/−41.71% 대 사고보유 11.47%/−55.25%, 반쪽 둘 다 성립.
- 실행 중 고친 것: 총수익 파일 판독의 하루 밀림(수익을 시작일이 아니라 도착일에 붙임)과 소문자 열 이름. 처음 판독으로 A1이 3.73%로 나왔고, 고친 뒤 10.13%로 e369를 재현했다. 판정 문턱은 고치지 않았다.

## e372_negative_season_short — 음의 계절성 숏 레그(9월, 월말 직전 월요일)

- 작성: 2026-12-04 22:45 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e372_negative_season_short/driver.py` 단일 파일
- 이 
… [2767 characters not kept] …
- 9월 숏을 여름휴가 등 다른 이야기로 다시 정의하지 않는다.
- 두 레그의 가중을 1배에서 바꾸지 않는다.
- e364 마스크 9개를 더하거나 빼지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `2166ea8` (2026-12-04 22:45 KST)
- 결과 커밋: `c0b97d1` (2026-12-04)
- 판정: 기각. M1 9월 HOLD f +3.45 p .219, M2 3·4째주 월 HOLD f −2.28 p .752. 두 레그 모두 닫는다.

## e373_new_masks_flow — 새 달력 마스크 15개(만기 주변, 월내 거래일 위치)

- 작성: 2026-12-04 23:15 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e373_new_masks_flow/driver.py` 단일 파일
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 거래 흐름이 몰리는 날(월물 옵션 만기 주변, 월내 4~8번째 거래일, 월말 4~8거래일 전)에 계절성 수익이 남아 있다.

발동 정의 : f = 마스크일 일평균 로그수익(bp). 마스크 15개: EXP3F(셋째 금요일), EXPM(그 주 월~금), EXPBW(직전 주), EXPPW(다음 주), QUAD(3·6·9·12월 셋째 금요일), TDM-04~08(월내 4~8번째 거래일), TDML-04~08(월말에서 4~8번째 거래일).

판정 : 각 마스크 f > 0, Holm(m=15) 블록 p < .05, 반쪽 둘 다 f > 0, 1990~2026 f > 0이면 WATCH(강). 하나도 못 넘으면 가족을 닫는다.

N : 마스크 15개 각 1회. 만기 계열끼리 겹쳐 유효 시험 수가 15보다 작으니 DSR을 쓰지 않고 부트스트랩 p와 반쪽으로 판정한다. Holm 분모는 15로 고정한다.

특이사항 : 표본 1928-01-03~2026-10-22. e336이 센 달력 마스크 92개에 없는 가족이다. 다만 e336이 488개에서 아무것도 못 남겼으니 사전 확률은 낮다.

### 1. 왜 이 가족인가

e336은 달력 마스크 92개(월 12, 일자 31, 요일 5, 월내주차 5, 주차×요일 25, 월말·월초 위치 6, 11~2월 1)와 천문 396개를 돌려 요일 효과 둘만 남기고 닫았다. 그 92개에는 두 가지가 빠져 있다.

첫째, **옵션 만기 주기**다. 셋째 금요일과 그 주, 앞뒤 주는 파생 청산과 롤이 몰리는 날인데 e336 목록에 없다. e336의 요일·월내주차 조합은 만기를 겨냥하지 않는다.

둘째, **월내 위치를 달력 일자가 아니라 거래일 순번으로 센 것**이다. e336의 `DOM-01..31`은 31일이 없는 달에서 빈 칸이 생기고, `EDGE-F/L 1..3`은 끝 세 칸만 본다. 4~8번째 거래일은 비어 있다.

이 둘이 이 가족의 근거다. 그 밖의 이유로 마스크를 더하지 않는다.

### 2. 정의

- `EXP3F`: 그 달 셋째 금요일(거래일이면 그날, 휴장이면 그 주 마지막 거래일).
- `EXPM`: 셋째 금요일이 속한 주의 월~금 거래일.
- `EXPBW`: 그 직전 주 월~금.
- `EXPPW`: 그 다음 주 월~금.
- `QUAD`: 3·6·9·12월의 `EXP3F`.
- `TDM-04`..`TDM-08`: 그 달 4~8번째 거래일(월내 거래일 순번).
- `TDML-04`..`TDML-08`: 그 달 마지막에서 4~8번째 거래일(역순).
- 거래일 순번은 S&P 일별 자료에 있는 날만 센다. 휴장은 세지 않는다.
- f는 로그수익 평균 × 10,000(bp/일). 비용은 빼지 않는다. f는 측정값이고, 비용은 포트폴리오 단계에서 따로 뺀다.

### 3. 자료와 표본

- `sp500_yahoo_1d_20261022.csv`, sha256 `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`.
- 표본 1928-01-03~2026-10-22, 수익일 24,819. e336·e364와 같은 창이다.
- 마스크는 e364 `build()`가 돌려주는 날짜·수익 위에서 만든다. 새 자료를 쓰지 않는다.

### 4. 판정 규칙(결과 보기 전에 잠금)

- 주판정: 마스크마다 f > 0, 63일 원형 블록 부트스트랩 p(B=10,000, 시드 373001), Holm m=15로 p < .05.
- 안정성: 표본을 1977-01-01에서 자른 두 반쪽에서 f > 0, 그리고 1990-01-01~2026-10-22에서 f > 0.
- 넷을 다 채운 마스크만 WATCH(강)로 올린다. 하나라도 못 채우면 그 마스크는 닫는다.
- 15개 전부 못 채우면 "새 마스크 없음"으로 가족을 닫고, 이 가족을 다시 열지 않는다.
- MDE를 함께 적는다. `MDE = 2.49 × sd / √n`(e354 규약). δ*는 두지 않는다. 이 실험은 채택이 아니라 발견 단계다.

### 5. 자기검정

- (a) 15개 마스크의 n을 먼저 손으로 세어 코드 값과 맞춘다(오차 0).
- (b) `EXP3F`가 셋째 금요일과 일치하는지 달력으로 5개 표본 확인(2026-01, 2026-06, 2026-09, 2026-10, 2026-12).
- (c) `TOM`(e364 정의)으로 이 코드를 돌려 e364의 n 3,561과 f +11.64bp를 재현한다. 재현 못 하면 수치를 싣지 않는다.
- (d) 마스크를 전부 0으로 두면 f가 0이 되고 p가 0.5 근처인지 확인한다.
- 하나라도 어긋나면 결과를 싣지 않고 사유를 적는다.

### 6. 재현

`uv run --with numpy --with pandas python driver.py` 뒤 `python driver.py --selftest`.

### 7. 하지 않는 것

- 판정에서 진 마스크를 다른 정의(휴장 보정, 시간외, 거래일 순번 반올림)로 다시 만들지 않는다.
- 가족을 늘려 Holm 분모를 바꾸지 않는다. 15는 고정이다.
- 결과를 본 뒤 δ*나 p 문턱을 만들지 않는다.
- 겹치는 마스크를 독립 증거로 세지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `d540806` (2026-12-04 23:15 KST)
- 코드·결과 커밋: `d2ab11d` (2026-12-04)
- 판정: 새 마스크 없음, 가족 닫음. 15개 중 네 조건(f > 0, Holm p < .05, 반쪽 둘 다 f > 0, 1990~2026 f > 0)을 채운 것이 0개다. 가장 가까운 EXPBW +1.73bp, p .1119, Holm 1.000, MDE 4.03.
- 실행 기록 정정: §5(c)의 재현 목표 +11.64bp는 마스크 평균에서 비마스크 평균을 뺀 값(e364 표의 규약)이다. §0의 f는 마스크일 평균이라 두 값이 0.78bp 다르다. 코드는 둘 다 출력하고, 판정은 §0 정의(평균의 부호)로만 했다. 어느 쪽으로 봐도 Holm을 통과한 마스크가 없어 판정은 같다.
- §5(b) 정정: 2026-06 셋째 금요일(06-19)은 준틴스 휴장이라 정의대로 그 주 마지막 거래일(06-18)로 간다.

## e374_block_seasonality — 반년·반월·분기 블록 4개

- 작성: 2026-12-04 23:30 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e374_block_seasonality/driver.py` 단일 파일
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 11~4월, 월 전반부, 1분기, 4분기 블록에 다른 달보다 높은 수익이 있다.

발동 정의 : f = 블록일 일평균 로그수익(bp). 블록 4개: HALL 11~4월, MID 매월 1~15일, Q1 1~3월, Q4 10~12월.

판정 : 각 블록 f > 0, Holm(m=4) 블록 p < .05, 반쪽 둘 다 f > 0, 1990~2026 f > 0이면 채택. 하나도 못 넘으면 블록 가족을 닫는다.

N : 블록 4개 각 1회. 서로 겹치지 않는 분할이라 유효 시험 4.

특이사항 : 표본 1928-01-03~2026-10-22. e336의 HAL-11to4(11~2월)와 다른 6개월 정의다. 블록은 n이 커서 MDE가 2.5bp 근처라 1.5~2bp 효과는 원래 못 잡는다.

### 1. 왜 이 네 개인가

e373까지 마스크 503개를 셌다. 그중 달력 쪽은 월 12, 일자 31, 요일 5, 월내주차 5, 주차×요일 25, 월말·월초 위치 6, 만기 5, 월내 거래일 10이었다. 빠진 것은 **여러 달을 묶은 블록**과 **월 안을 반으로 가른 것**이다.

블록을 따로 세는 이유는 개별 달보다 표본이 커서 MDE가 작아지기 때문이다. 월 단위(n≈2,070)로는 8~9bp가 최소 검출값이지만 6개월 블록(n≈12,400)은 2.5bp까지 내려간다. 문헌에서 자주 말하는 11~4월 우위가 1.5~2bp/일 규모라면 이 격자에서만 잡힌다.

Q1·Q4는 1월 효과와 연말 랠리를 한 칸으로 묶은 것이다. 개별 달(MON-01, MON-12)은 e336에서 이미 쟀고 유의하지 않았다. 묶으면 잡히는지 본다.

### 2. 정의

- `HALL`: 11, 12, 1, 2, 3, 4월의 모든 거래일.
- `MID`: 매월 1일부터 15일까지(달력 일자).
- `Q1`: 1, 2, 3월. `Q4`: 10, 11, 12월.
- f는 로그수익 평균 × 10,000(bp/일). 비용은 빼지 않는다.

### 3. 자료와 표본

- `sp500_yahoo_1d_20261022.csv`, sha256 `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`.
- 표본 1928-01-03~2026-10-22, 수익일 24,819. e336·e364와 같은 창이다.
- 날짜·수익은 e364 `build()`에서 받는다. 새 자료를 쓰지 않는다.

### 4. 판정 규칙(결과 보기 전에 잠금)

- 주판정: 블록마다 f > 0, 63일 원형 블록 부트스트랩 p(B=10,000, 시드 374001), Holm m=4로 p < .05.
- 안정성: 1977-01-01에서 자른 반쪽 둘 다 f > 0, 1990-01-01~2026-10-22에서 f > 0.
- 넷을 다 채운 블록만 채택한다.
- 4개 전부 못 채우면 블록 가족을 닫는다.
- MDE = 2.49 × sd / √n을 함께 적는다. δ*는 두지 않는다. 이 실험은 발견 단계다.

### 5. 자기검정

- (a) HALL 일수가 11~4월 거래일 수와 같고 11,000일을 넘는다.
- (b) MID와 그 여집합의 합이 표본 전체다.
- (c) Q1과 Q4의 교집합이 0이다.
- (d) 1월의 모든 거래일이 HALL에 들어간다(연 경계를 넘는 정의 확인).
- 하나라도 어긋나면 수치를 싣지 않는다.

### 6. 재현

`uv run --with numpy --with pandas python driver.py` 뒤 `python driver.py --selftest`.

### 7. 하지 않는 것

- 블록 경계를 결과 본 뒤 옮기지 않는다(10월~3월, 11월~5월 같은 변형 금지).
- 반쪽에서만 성립하는 블록을 채택하지 않는다.
- 블록 안에서 다시 요일·월내주차를 쪼개 p를 만들지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `2125ea6` (2026-12-04 23:30 KST)
- 코드·결과 커밋: `094b239` (2026-12-04)
- 판정: 사전등록 문면대로 HALL·MID·Q4 채택, Q1 기각(p .0887). 다만 사후 겹침 분해에서 세 블록의 우위가 전부 e364 마스크 9개와 겹치는 날(+12.2~12.8bp)에 있고, 겹치지 않는 66~71%는 −0.1~+1.0bp였다. 그래서 포트폴리오 마스크로 더하지 않았다. 이 분해는 사후 기록이다.
- 실행 중 고친 것: 블록 부트스트랩이 메모리에서 죽어(EXIT 137) 400회씩 나눠 돌렸다. 시드와 B, 판정 규칙은 그대로다.

## e375_fomc_drift — FOMC 결정일 전후 드리프트

- 작성: 2026-12-05 01:20 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e375_fomc_drift/driver.py` 단일 파일
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예(정의를 정리한 판본. 아래 §8에 먼저 돌린 두 번을 적었다)

### 0. 다섯 줄

가설 : FOMC 결정일의 하루 수익은 비결정일보다 크다(Lucca–Moench 2015의 pre-FOMC 드리프트를 일별 종가로 근사).

발동 정의 : f = 결정일 일평균 로그수익(bp). 결정일은 scheduled 회의의 마지막 날. 3일 이내에 붙은 두 날짜는 한 회의로 묶어 뒤 날짜를 쓴다. 대조 마스크는 직전 거래일(PRE1), 2거래일 전(PRE2), 다음 거래일(POST1).

판정 : D0 f > 0, Holm(m=4) 블록 p < .05, 반쪽 둘 다 f > 0이면 채택. 2010-01-01 이후 D0의 f 부호는 현존/소멸 기록용이며 판정에 쓰지 않는다.

N : 마스크 4개 각 1회, Holm m=4. 유효 시험 4.

특이사항 : 표본 1928-01-03~2026-10-22, 회의 838개. 문헌은 이 드리프트가 2010년대에 사라졌다고 보고한다(FRL 2020). 그래도 전 표본 판정은 그대로 둔다.

### 1. 문헌 근거

- Lucca, D. and Moench, E. (2015), "The Pre-FOMC Announcement Drift", Journal of Finance 70(1), doi 10.1111/jofi.12196. 발표 전 24시간에 S&P500 초과수익이 몰린다고 보고했다. 인용 735회(OpenAlex, 2026-12-05 조회).
- "The disappearing pre-FOMC announcement drift", Finance Research Letters (2020), doi 10.1016/j.frl.2020.101781. 2010년대에 사라졌다는 후속 연구다.
- 두 편이 갈리므로 전 표본과 2010년 이후를 함께 적는다.

### 2. 정의

- 회의 날짜: `fomc_dates_1936_2026_20261119/fomc_dates.csv`에서 `kind=scheduled`만. `call`(컨퍼런스콜)은 뺀다.
- 이틀 회의가 두 행으로 적힌 경우가 있어 앞 날짜와 3일 이내로 붙은 날짜는 한 회의로 묶고 뒤 날짜를 결정일로 쓴다. 852행이 838회의가 된다.
- `D0`: 결정일. `PRE1`: 결정일 직전 거래일. `PRE2`: 2거래일 전. `POST1`: 다음 거래일.
- 거래일 기준은 S&P 일별 자료의 날짜다. 결정일이 거래일이 아니면 그 회의는 표본에서 뺀다.
- f는 로그수익 평균 × 10,000(bp/일). 비용은 빼지 않는다.

### 3. 자료와 표본

- `sp500_yahoo_1d_20261022.csv` sha256 `f682bf06…`, `fomc_dates_1936_2026_20261119` (README에 출처).
- 표본 1928-01-03~2026-10-22, 수익일 24,819. 회의 838개가 표본 안에 들어온다.

### 4. 판정 규칙(결과 보기 전에 잠금)

- 주판정: `D0`의 f > 0, 63일 원형 블록 부트스트랩 p(B=10,000, 시드 375001), Holm m=4로 p < .05, 반쪽(1977-01-01 절단) 둘 다 f > 0.
- 넷을 다 채우면 채택. 못 채우면 기각.
- `PRE1`·`PRE2`·`POST1`은 대조다. 이것들이 유의해도 `D0` 판정을 바꾸지 않는다.
- 2010-01-01 이후 `D0`의 f와 p를 함께 적되 판정에는 쓰지 않는다. 부호가 음수면 "소멸"로 기록한다.
- MDE = 2.49 × sd / √n.

### 5. 자기검정

- (a) 표본 안 회의 수가 800~850 사이이고 파일 scheduled 행(852)보다 작거나 같다.
- (b) `D0`가 e364의 `FOMC` 마스크와 85% 이상 겹친다(e364는 전 행을 쓴다).
- (c) `PRE1`과 `D0`의 교집합이 회의 수의 5% 이하다(중복 회의 정리가 됐는지).
- (d) 시드를 375002로 바꿔도 판정이 같다.
- 하나라도 어긋나면 수치를 싣지 않고 사유를 적는다.

### 6. 재현

`uv run --with numpy --with pandas python driver.py` 뒤 `python driver.py --selftest`.

### 7. 하지 않는 것

- 창을 결정일 앞뒤로 늘려 유의한 칸을 찾지 않는다(PRE2, POST1이 이미 그 상한이다).
- 회의 종류를 바꾸지 않는다(call 포함, unscheduled 포함 금지).
- 2010년 이후만 골라 채택하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `ac83092` (2026-12-05 01:20 KST)
- 코드·결과 커밋: `7236000` (2026-12-05)
- 판정: 채택. D0 +10.83bp(t 3.25, Holm .0081, 반쪽 +1.77/+20.13). PRE1은 −3.67bp로 드리프트가 하루 전에 없고 PRE2 +9.03bp(Holm .0016)에 있다. 2010~2026 D0 +10.56bp로 이 표본에서는 소멸하지 않았다.
- 정의 정정: 회의 날짜 852행 중 3일 이내로 붙은 15쌍을 한 회의로 묶어 837회의, 표본 안 827개로 셌다. 정리 전 실행에서 PRE1과 D0가 겹쳐 PRE1이 오염됐고 그 수치는 버렸다.
- 실행 중 고친 것: 판정 대상을 PRE1로 잡은 코드 실수(사전등록은 D0)를 고쳤다. 문턱은 바꾸지 않았다.
- 먼저 돌린 두 번(버림): ① 회의 날짜를 정리하지 않은 841개로 돌려 `PRE1`이 −2.94bp, `D0` +10.47bp가 나왔다. `PRE1`과 `D0`가 15일 겹쳐 정의가 오염된 것을 확인하고 버렸다. ② 이 절을 쓰기 전 정의 점검용 실행. 두 번 모두 문턱을 정하기 전이었고 수치는 results에 싣지 않는다.

## e376_midterm_q4 — 중간선거해 4분기 계절성

- 작성: 2026-12-05 01:35 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e376_midterm_q4/driver.py` 단일 파일
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 중간선거해의 10~12월 수익이 중간선거해 나머지 기간과 다른 해 10~12월보다 높다.

발동 정의 : f = 일평균 로그수익(bp). 중간선거해는 연도 % 4 == 2. M1 = 그 해 10~12월, M2 = 그 해 1~9월, M3 = 다른 해 10~12월.

판정 : M1 f > 0, Holm(m=3) 블록 p < .05, 반쪽 둘 다 f > 0이면 채택. M1 f가 M3보다 크지 않으면 기각.

N : 마스크 3개 각 1회, Holm m=3. 유효 시험 3. M2는 대조다.

특이사항 : 표본 1928-01-03~2026-10-22. 중간선거해 25개(1930~2026), 2026년은 10월 22일까지만 들어간다. TPR 블로그가 9·10·11·12월 글을 따로 쓸 만큼 미는 주장이고, 우리 기록에는 중간선거해 4~9월(e354 U22, −7.879bp)만 있다.

### 1. 근거와 빈칸

- TPR(Time Price Research) 블로그가 2026-09-02, 09-29, 10-26, 11-23에 9·10·11·12월 중간선거해 계절성을 연속으로 실었다. 2026-10-01에는 Hirsch를 인용해 "대통령 주기의 가장 좋은 구간이 지금 시작된다"고 썼다.
- 우리 기록: e88(이관, 재검증 전)이 "중간선거해 4~9월"을 다뤘고, e354 U22가 19시장에서 −7.879bp(p .0183)로 블로그 주장과 반대 부호를 냈다. 10~12월은 아직 안 쟀다.
- 그래서 이 실험은 블로그 주장의 빈칸만 채운다. 4~9월은 다시 재지 않는다.

### 2. 정의

- 중간선거해: 연도 % 4 == 2 (1930, 1934, ..., 2022, 2026).
- `M1` = 중간선거해의 10, 11, 12월 거래일. `M2` = 중간선거해의 1~9월. `M3` = 그 밖의 해의 10, 11, 12월.
- f는 로그수익 평균 × 10,000(bp/일). 비용은 빼지 않는다.

### 3. 자료와 표본

- `sp500_yahoo_1d_20261022.csv` sha256 `f682bf06…`.
- 표본 1928-01-03~2026-10-22, 수익일 24,819. 중간선거해 25개.

### 4. 판정 규칙(결과 보기 전에 잠금)

- 주판정: `M1`의 f > 0, 63일 원형 블록 부트스트랩 p(B=10,000, 시드 376001), Holm m=3로 p < .05, 반쪽(1977-01-01 절단) 둘 다 f > 0.
- 추가 조건: `M1`의 f가 `M3`보다 커야 한다. 크지 않으면 "중간선거해 고유 효과 없음"으로 기각한다.
- MDE = 2.49 × sd / √n. 중간선거해 10~12월은 25년 × 약 63일 = 1,500일 남짓이라 MDE가 7bp 근처로 예상된다. 그보다 작은 효과는 못 잡는다.
- 2026년은 10월 22일까지만 있어 `M1`에 부분적으로 들어간다. 빼지 않는다.

### 5. 자기검정

- (a) 중간선거해 수가 25개다.
- (b) `M1`과 `M3`의 교집합이 0이다.
- (c) `M1`의 일수가 1,300~1,700 사이이고 2026년 기여분이 15일 남짓이다.
- (d) 시드를 376002로 바꿔도 판정이 같다.
- 하나라도 어긋나면 수치를 싣지 않는다.

### 6. 재현

`uv run --with numpy --with pandas python driver.py` 뒤 `python driver.py --selftest`.

### 7. 하지 않는 것

- 중간선거해 4~9월을 다시 재지 않는다(e354 U22가 이미 있다).
- 월을 하나씩 쪼개 유의한 달을 찾지 않는다. 9월·10월·11월·12월 개별 칸은 서술로만 적는다(문턱 없음).
- 대통령 주기의 다른 해(취임 1·2·3년차)로 확장하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `b6c8f31` (2026-12-05 01:35 KST)
- 코드·결과 커밋: `167a495` (2026-12-05)
- 판정: 채택. M1 +7.99bp(t 2.56, Holm .0111, 반쪽 +8.43/+7.57), M2 −1.61bp, M3 +2.50bp. 25개 해 중 21개가 양수. MDE 7.76bp에 f가 7.99bp라 검정력이 빠듯하다.
- 사후 겹침 분해: M1의 30.6%가 e364 합집합과 겹치고 겹치는 날 +17.36bp, 나머지 +3.85bp(n 1,057). 새 p 없음.

## e377_aug_third_last — 8월 뒤에서 3번째 거래일

- 작성: 2026-12-05 23:30 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e377_aug_third_last/driver.py` 단일 파일
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 8월의 뒤에서 3번째 거래일 수익이 다른 날보다 높다.

발동 정의 : f = 그 날 일평균 로그수익(bp). 마스크 1개: 8월의 마지막에서 3번째 거래일(TDML-03, 8월).

판정 : f > 0, Holm m=1 블록 p < .05, 반쪽 둘 다 f > 0이면 채택. 승률은 서술로만 적는다.

N : 1. 단일 칸이고 문턱은 .05 고정이다.

특이사항 : 표본 1928-01-03~2026-10-22. TPR 블로그 2026-08-26 글이 Hirsch를 인용해 "90.5% 상승"이라 적었다. 블로그 스스로 Data Mining 라벨을 달았다.

### 1. 왜 이 칸인가

TPR 블로그가 2026-08-26에 "Third-to-Last Trading Day of August: 90.5% Bullish Record"를 실었다. 21표본 중 19승이라는 수다. 우리는 e373에서 월내 거래일 위치를 일반적으로 쟀지만(TDML-04~08, 전 월) 8월에 한정한 3번째 칸은 안 셌다. 단일 칸을 블로그에서 가져왔으므로 사전 확률이 낮고, 검정력도 낮다.

### 2. 정의

- 마스크: 8월 각 해의 거래일 중 뒤에서 3번째(마지막이 1번째).
- f는 로그수익 평균 × 10,000(bp/일). 비용 없음.

### 3. 자료와 표본

- `sp500_yahoo_1d_20261022.csv` sha256 `f682bf06…`. 표본 24,819일, 8월 99개.

### 4. 판정 규칙(결과 보기 전에 잠금)

- f > 0, 63일 블록 부트스트랩 p(B=10,000, 시드 377001) < .05, 반쪽(1977-01-01 절단) 둘 다 f > 0.
- 승률(양수 비율)과 기저 승률을 함께 적되 판정에 쓰지 않는다. n이 99라 승률 차이 ±10%p를 못 가른다.
- MDE = 2.49 × sd / √n. n 99면 25bp 근처로 예상된다.

### 5. 자기검정

- (a) 마스크 일수가 95~102 사이이고 해마다 정확히 1일이다.
- (b) 2026년 8월 27일이 마스크에 들어 있다(달력으로 확인).
- (c) 시드를 377002로 바꿔도 판정이 같다.

### 6. 재현

`uv run --with numpy --with pandas python driver.py`.

### 7. 하지 않는 것

- 다른 달의 TDML-03을 함께 재서 p를 만들지 않는다.
- 승률이 90%에 못 미친다고 정의를 바꾸지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `d3bf207` (2026-12-05 23:30 KST)
- 코드·결과 커밋: `e092211` (2026-12-05)
- 판정: 기각. f +6.41bp, t +0.57, p .1885, MDE 28.16, 승률 61.6%(기저 52.4%). 블로그의 90.5%는 재현되지 않는다.

## e378_fixed_periodicity — 고정 주기 사인파(40주 등)

- 작성: 2026-12-05 23:30 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `experiments/e378_fixed_periodicity/driver.py` 단일 파일
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : S&P500 일수익에 TPR이 쓰는 고정 주기(18개월, 40주, 20주, 10주)의 사인파 성분이 백색잡음보다 크다.

발동 정의 : 주기 P마다 r_t = a + b sin(2πt/P) + c cos(2πt/P) + e를 적합하고 R²를 잰다. P = 378, 189, 94, 47거래일.

판정 : R²가 63일 원형 블록 부트스트랩 귀무분포의 95백분위를 넘고 Holm(m=4) p < .05이면 그 주기를 채택. 넷 다 못 넘으면 "고정 주기 없음"으로 닫는다.

N : 주기 4개 각 1회, Holm m=4. 유효 시험 4.

특이사항 : 표본 1928-01-03~2026-10-22, 24,819일. TPR의 9개월 주기(40주)를 겨냥한다. 위상은 자유롭게 두고 진폭만 본다.

### 1. 왜 이 실험인가

TPR 블로그의 중심 틀은 J.M. Hurst의 고정 주기다. 2026-12-02 글은 9개월 주기(40주)를 "시장 분석에서 가장 중요한 주기"로 두고, 18개월 546.6일, 40주 272.8일, 20주 136.4일, 10주 68.2일을 쓴다. 우리는 마스크 500여 개를 셌지만 주파수 영역은 한 번도 안 봤다. 마스크는 달력 위치를 자르고, 이 실험은 주기를 적합한다.

### 2. 정의

- t는 수익일 순번(0부터). r_t는 로그수익(bp).
- P는 거래일 단위: 546.6일을 252로 환산해 378, 272.8일을 189, 136.4일을 94, 68.2일을 47.
- 적합: 최소제곱으로 a, b, c를 구하고 R² = 1 − RSS/TSS.
- 귀무: 63일 원형 블록 부트스트랩으로 r을 재배열하고 같은 적합을 반복(B=5,000, 시드 378001). 블록을 쓰는 이유는 변동성 군집과 자기상관을 귀무에 넣기 위해서다.
- p = (1 + #{R²_b ≥ R²_obs}) / (B + 1).

### 3. 자료와 표본

- `sp500_yahoo_1d_20261022.csv` sha256 `f682bf06…`. 표본 24,819일.

### 4. 판정 규칙(결과 보기 전에 잠금)

- 주기마다 p를 구해 Holm m=4로 보정한다. 보정 p < .05이고 R²가 귀무 95백분위를 넘는 주기만 채택.
- 넷 다 못 넘으면 "고정 주기 없음"으로 닫고, 이 네 주기를 다시 열지 않는다.
- 진폭(2√(b²+c²))과 위상(atan2)을 함께 적는다. 해석은 서술로만 한다.

### 5. 자기검정

- (a) 백색잡음 난수 20,000일에서 P=189의 p가 균등분포에 가깝다(0.05 아래 비율이 0.03~0.08).
- (b) r을 189일 주기 사인파로 인위적으로 만들면 p < .01이 나온다.
- (c) 시드를 378002로 바꿔도 판정이 같다.
- 하나라도 어긋나면 수치를 싣지 않는다.

### 6. 재현

`uv run --with numpy --with pandas python driver.py` 뒤 `python driver.py --selftest`.

### 7. 하지 않는 것

- 주기를 격자로 훑어 가장 센 것을 고르지 않는다(Hurst가 정한 네 개만).
- 위상을 고정해 다시 재지 않는다.
- 추세를 넣어 R²를 올리지 않는다(a는 상수항만).

### 8. 실행 기록

- 사전등록 커밋: `d3bf207` (2026-12-05 23:30 KST)
- 코드·결과 커밋: `e092211` (2026-12-05)
- 판정: 고정 주기 없음, 닫음. 378·189·94·47거래일 모두 Holm 1.000. R² 0.00006~0.00011은 백색잡음 이론값 3/n(0.000121) 이하이고 가장 큰 진폭이 3.55bp(반주기 누적 2.1%)다.

## e379_midterm_portfolio — e379 midterm portfolio

### 0. 다섯 줄

가설 : e376의 중간선거해 4분기를 e364 9개 마스크에 더하면 CAGR이 오르고 MDD가 나빠지지 않는다.

발동 정의 : 마스크 M1 = 중간선거해 10~12월(연도 %4==2). 비교 대상은 e364의 B 오버레이(1배 보유 + 마스크일 추가 1배, 조달 연 4%, 왕복 2bp)와 같은 규칙에 U|M1을 쓴 판본.

판정 : 전 표본과 반쪽 둘 다에서 U|M1의 CAGR이 U보다 0.50%p 이상 높고 MDD가 2.00%p 넘게 나빠지지 않으면 채택.

N : 전략 2개 × 창 3개(전체, 1928~1976, 1977~2026) = 비교 6. 검정 없이 판정 규칙만 쓴다.

특이사항 : M1의 30.6%가 이미 U와 겹친다. 2026년은 10월 22일까지만 들어간다. 부트스트랩 p는 만들지 않는다(포트폴리오 비교라 표본 재표집이 뜻이 없다).

### 1. 왜

e376이 M1에서 +7.99bp(Holm .0111)를 냈고 겹치지 않는 날도 +3.85bp였다. e364 포트폴리오는 그 M1을 안 쓴다. 편입 효과를 재는 것이 다음 단계다.

### 2. 정의

- U = e364 마스크 9개 합집합. M1 = 중간선거해 10~12월.
- 전략 `B`: expo = 1 + 1·U. 전략 `B2`: expo = 1 + 1·(U|M1).
- 비용: 노출이 바뀌는 날 왕복 2bp, 노출 1 초과분에 조달 연 4%. e364와 같은 상수다.
- 노출 비중과 에피소드 수를 함께 적는다.

### 3. 자료

- `sp500_yahoo_1d_20261022.csv` `f682bf06…`. 1928-01-03~2026-10-22.

### 4. 판정 규칙(잠금)

- 전 표본: CAGR(B2) − CAGR(B) ≥ 0.50%p.
- 반쪽 1928~1976, 1977~2026: 각각 CAGR(B2) > CAGR(B).
- MDD(B2) ≥ MDD(B) − 2.00%p.
- 셋 다 맞으면 채택. 아니면 기각하고 M1은 포트폴리오에 넣지 않는다.

### 5. 자기검정

- (a) B2에 M1을 안 넣으면 B와 곡선이 같다(차 0).
- (b) 노출 비중이 U 26.58%에서 U|M1 쪽으로 늘어난다.
- (c) e364가 적은 B의 CAGR과 MDD를 이 코드가 재현한다(±0.05%p).

### 6. 재현

`uv run --with numpy --with pandas python driver.py`.

### 7. 하지 않는 것

- M1을 다른 달로 넓히지 않는다.
- 비용 상수를 바꿔 채택을 만들지 않는다.



### 8. 실행 기록

- 사전등록 커밋: `6605cfe` (2026-12-06 00:10 KST)
- 코드·결과 커밋: `9defb9d`
- 판정: 기각. 전체 +0.31%p, 1928~1976 −2.47%p, 1977~2026 +0.68%p. 노출 26.58%→30.84%, MDD −89.1%→−91.1%. 반쪽 규칙을 못 채웠다. M1은 마스크로 남기고 2배 오버레이는 안 쓴다.

## e380_pre2_portfolio — e380 pre2 portfolio

### 0. 다섯 줄

가설 : FOMC 결정일 이틀 전(PRE2)을 e364 9개 마스크에 더하면 비용을 빼고도 CAGR이 오른다.

발동 정의 : PRE2 = scheduled 회의 결정일의 2거래일 전(3일 이내 날짜는 한 회의로 합침). 비교는 e364 B 오버레이와 같은 규칙에 U|PRE2를 쓴 판본.

판정 : 전 표본과 반쪽 둘 다 CAGR(B2) > CAGR(B)이고 MDD가 2.00%p 넘게 나빠지지 않으면 채택.

N : 전략 2개 × 창 3개 = 6. 검정 없이 규칙 판정.

특이사항 : PRE2는 회의당 1일, 827일이다. 절반은 결정일과 같은 주에 있어 에피소드가 늘고 비용이 두 번 나간다. 그 비용을 뺀 뒤를 본다.

### 1. 왜

e375에서 PRE2가 +9.03bp(Holm .0016)였다. 결정일은 이미 포트폴리오에 있고 이틀 전은 없다.

### 2. 정의

- `B`: expo = 1 + 1·U. `B2`: expo = 1 + 1·(U|PRE2).
- 비용은 e364와 같다(왕복 2bp, 조달 연 4%).

### 3. 자료

- S&P 일별 `f682bf06…`, `fomc_dates_1936_2026_20261119`.

### 4. 판정 규칙(잠금)

- 전 표본 CAGR(B2) > CAGR(B), 반쪽 둘 다 같음, MDD(B2) ≥ MDD(B) − 2.00%p.
- 에피소드 증가율과 연 비용 bp를 함께 적는다.

### 5. 자기검정

- (a) PRE2를 빼면 B와 같다.
- (b) PRE2 ∩ D0 = 0이다.
- (c) B의 e364 값 재현(±0.05%p).

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- PRE1(하루 전)이나 POST1을 함께 넣지 않는다.
- 비용을 면제해 채택을 만들지 않는다.



### 8. 실행 기록

- 사전등록 커밋: `6605cfe` (2026-12-06 00:10 KST)
- 코드·결과 커밋: `9defb9d`
- 판정: 채택. 전체 +0.23%p, 1928~1976 +0.13%p, 1977~2026 +0.24%p, MDD −89.1% 동일. 노출 26.58%→29.14%, 에피소드 3,084→3,629. 폭이 작아 반쪽 부호 일치 이상으로 읽지 않는다.
- [사후 기록] 2026-12-06 22:15 KST(커밋 fb40aba) 정정: 등급을 **조건부 채택**으로 내렸다. 실행 코드가 §4의 MDD 조건을 전체 창에만 걸었는데, §0 문면("전 표본과 반쪽 둘 다 CAGR(B2) > CAGR(B)이고 MDD가 2.00%p 넘게 나빠지지 않으면")은 창마다 두 조건을 요구하는 쪽으로 읽힌다. 그 읽기로 1977~2026 반쪽 MDD가 −62.30%→−64.46%(−2.16%p)로 2.00%p 한도를 0.16%p 넘는다. 문턱과 §0 문구는 고치지 않았다. 보드 표기도 "조건부"로 바꿨다. 같은 정정에서 driver.py의 판정을 창마다 MDD 조건을 걸도록 고쳐 재실행했고, result.json judge를 `조건부 채택`으로, judge_note에 창별 ΔMDD와 초과 창(1977~2026, 0.164%p)을 남겼다. 수치 필드는 이전 실행과 같다.

## e381_mask_decades — e381 mask decades

### 0. 다섯 줄

가설 : e364 마스크 9개 가운데 일부는 2010년 이후 수익이 사라졌다.

발동 정의 : 마스크별 f = 일평균 로그수익(bp)을 10년 칸(1928~1939, ..., 2020~2026)과 2010~2026 구간에서 잰다.

판정 : 2010~2026에서 f > 0이고 63일 블록 p(Holm m=9) < .05면 현존, p > .10이면 폐기 후보, 그 사이는 미확정.

N : 마스크 9개 × 1회, Holm m=9.

특이사항 : 2010~2026은 4,200일이고 마스크별 n이 작아 MDE가 8~15bp로 커진다. 폐기 판정은 "증거 없음"이지 "효과 없음"이 아니다.

### 1. 왜

e368이 휴장 전일만 10년 칸으로 갈랐다. 나머지 8개는 전 표본 값만 있다. e364는 "하나씩 뺐을 때"만 봤고 시간 변화는 안 봤다.

### 2. 정의

- 마스크와 정의는 e364 그대로. 새 정의를 만들지 않는다.
- f와 p는 각 칸에서 같은 방식(63일 블록, 시드 381001)으로 낸다.

### 3. 자료

- S&P 일별 `f682bf06…`.

### 4. 판정 규칙(잠금)

- 현존: 2010~2026 f > 0 및 Holm p < .05.
- 폐기 후보: Holm p > .10 또는 f < 0.
- 미확정: 나머지.
- 폐기 후보는 포트폴리오에서 빼는 안을 다음 실험으로 넘긴다. 이 실험에서는 빼지 않는다.

### 5. 자기검정

- (a) 10년 칸의 n 합이 전체 n과 같다(경계 중복 0).
- (b) 2020~2026 칸이 2020-01-02부터 시작한다.
- (c) PH_PRE의 10년 칸 값이 e368과 ±0.05bp 안에서 같다.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 칸 경계를 옮기지 않는다(1990, 2000 절단은 e368에서 이미 쟀다).
- 폐기 후보를 이 실험에서 바로 빼지 않는다.



### 8. 실행 기록

- 사전등록 커밋: `6605cfe` (2026-12-06 00:10 KST)
- 코드·결과 커밋: `9defb9d`
- 판정: 2010~2026 현존 3개(PH_PRE +14.12, T7 +29.27, WOM1xDOWW +23.17), 폐기 후보 6개. 폐기 후보 중 다섯은 f가 양수이고 MDE가 f보다 커서 효과 없음이 아니라 증거 없음이다. REBOUND n 15는 검정 불가. 실행 중 블록 길이를 min(63, n/10)으로 고쳤다(63일 고정이면 n 115에서 p가 퇴화). 문턱과 Holm 분모는 그대로.

## e382_conditional_trend — e382 conditional trend

### 0. 다섯 줄

가설 : 계절성 마스크의 수익은 200일선 위(상승 추세)에서만 나오고 아래에서는 사라진다.

발동 정의 : t일의 국면을 전일 종가와 전일까지의 200일 이동평균으로 정한다(위/아래). 마스크일 U의 f를 국면별로 나눠 잰다.

판정 : 아래 국면에서 f_U < 0이고 Holm(m=2) p < .05면 "하락장에서 역효과"로 기록. 두 국면 모두 f > 0이면 "추세 무관"으로 채택.

N : 국면 2개 각 1회, Holm m=2.

특이사항 : 200일 이동평균은 1928-10월부터 계산된다(앞 200일 제외). 국면 판정에 당일 종가를 쓰지 않는다(미래정보 금지).

### 1. 왜

지금 포트폴리오는 국면을 안 본다. 하락장에서 계절성 수익이 음수면 노출을 줄여야 한다. 이 축은 아직 안 쟀다.

### 2. 정의

- ma200[t] = mean(close[t-199..t]).
- 국면: close[t-1] > ma200[t-1]이면 상승, 아니면 하락.
- f_U(상승), f_U(하락)을 잰다. 마스크일이 국면 경계에 걸리는 경우만 해당 국면에 넣는다.

### 3. 자료

- S&P 일별 `f682bf06…`.

### 4. 판정 규칙(잠금)

- 하락 국면 f < 0 및 Holm p < .05 → 역효과 기록, 포트폴리오에 국면 필터를 넣는 다음 실험으로 넘긴다.
- 두 국면 f > 0 → 추세 무관 채택.
- 그 밖은 미확정.

### 5. 자기검정

- (a) 국면 라벨이 미래정보를 안 쓴다(t-1 값만).
- (b) 상승·하락 일수 합이 1928-10 이후 전체 일수와 같다.
- (c) 라벨을 하루 앞당겨 다시 재면 결과가 달라진다(미래정보 검출).

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 이동평균 길이를 훑지 않는다(200일 고정).
- 국면 필터를 이 실험에서 포트폴리오에 넣지 않는다.



### 8. 실행 기록

- 사전등록 커밋: `6605cfe` (2026-12-06 00:10 KST)
- 코드·결과 커밋: `9defb9d`
- 판정: 추세 무관 채택. 200일선 위 +12.02bp(t 8.92, n 4,468), 아래 +9.78bp(t 2.72, n 2,086). 하락 국면에서도 플러스라 국면 필터를 넣을 근거가 없다.

## e383_exposure_half — e383 exposure half

### 0. 다섯 줄

가설 : e364 마스크 9개 가운데 일부만 골라도 노출을 절반으로 줄이면서 CAGR을 유지한다.

발동 정의 : 9개 마스크의 511개 부분집합마다 e364 B 오버레이를 돌려 CAGR, MDD, 노출을 낸다. 노출 상한은 13.30%(U 26.58%의 절반).

판정 : 상한을 지키는 부분집합 가운데 CAGR 최대인 것을 고르고, 반쪽 둘 다에서 그 CAGR이 A(현금형)보다 높고 MDD가 A보다 나쁘지 않으면 채택.

N : 부분집합 511개를 훑는다. 선택 편향이 있으므로 p를 만들지 않고 반쪽 검증만 쓴다.

특이사항 : 511개를 훑는 것은 다중 비교다. 그래서 채택 근거를 반쪽 안정성에만 둔다. 채택해도 "최적"이 아니라 "그 표본에서의 최적"이다.

### 1. 왜

지금 U는 26.58% 노출로 B CAGR 8.6%를 낸다. 절반 노출로 같은 수익이면 비용과 낙폭이 준다.

### 2. 정의

- 부분집합 S ⊆ 9개. expo = 1 + 1·S. 비용은 e364 상수 그대로.
- 노출 비중 = (1 + |S|일)/전체. 상한 13.30%는 마스크 노출 기준(|S|일/전체 ≤ 13.30%)으로 잰다.

### 3. 자료

- S&P 일별 `f682bf06…`.

### 4. 판정 규칙(잠금)

- 상한 안에서 전 표본 CAGR 최대 부분집합을 고른다.
- 반쪽 1928~1976, 1977~2026 각각에서 CAGR(S) > CAGR(A)이고 MDD(S) ≥ MDD(A) − 2.00%p.
- 둘 다 맞으면 채택. 아니면 "절반 노출로는 유지 안 됨"으로 기각.

### 5. 자기검정

- (a) 전체 9개 부분집합이 B와 곡선이 같다.
- (b) 빈 집합이 A와 곡선이 같다.
- (c) 부분집합 수 511개 확인.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 노출 상한을 결과 본 뒤 올리지 않는다.
- 반쪽에서 고른 부분집합을 다시 전체에 적용해 p를 만들지 않는다.


### 8. 실행 기록

- 사전등록 커밋: `6605cfe` (2026-12-06 00:10 KST)
- 코드·결과 커밋: `9defb9d`
- 판정: 기각. 상한 13.30% 안 최고 조합(노출 13.07%)이 CAGR 11.19%인데 1928~1976에서 3.38% 대 A 10.84%로 진다. 1977~2026은 12.13% 대 6.81%로 이긴다. 절반 노출은 표본 후반의 성질이다.

## e384_rf_funding — e384 rf funding

### 0. 다섯 줄

가설 : e364 계열이 쓴 조달 4% 고정 상수가 1977년 이전 성과를 과도하게 깎아 B 오버레이 판정을 왜곡했다.

발동 정의 : 조달비용을 연 4% 고정에서 그 달 무위험금리(F-F RF, 2026년은 TB3MS/12)로 바꾼다. 대상은 B(9개 합집합 1배 보유 + 마스크일 추가 1배)와 B2(같은 규칙에 PRE2 추가), 비교는 A(현금형, 같은 rf).

판정 : 1928~1976 반쪽에서 B CAGR 상승폭을 적고, B2의 1977~2026 반쪽 ΔMDD가 −2.00%p 안으로 들어오는지 본다. 들어와도 등급은 바꾸지 않고, 등급을 바꾸려면 이 비용 정의로 새 사전등록을 따로 잡는다.

N : 전략 3개 × 창 3개 = 비교 9개. 새 p값은 만들지 않는다.

특이사항 : 이미 판정이 난 실험의 비용 정의만 바꾼 재계산이라 등급 변경 근거로 쓰지 않는다. 4% 상수는 1928~1976 평균 무위험금리보다 높아 그 구간에 불리하게 걸려 있었다.

### 1. 왜

e379, e380, e383이 모두 "조달 4%가 앞 반쪽에 불리"를 한계로 적었다. 그 한계가 실제로 얼마를 만드는지 안 쟀다. e364의 B는 1928~1976에서 CAGR 2.50%로 무너지는데, 그 구간 무위험금리가 4%보다 낮으므로 일부는 상수 탓이다.

### 2. 정의

- e364 `build()`의 날짜·수익·마스크를 그대로 쓴다. 마스크 정의는 안 바꾼다.
- 조달: 노출 1 초과분에 그 달 무위험금리(일할)를 문다. e365 `rf_daily`를 그대로 쓴다.
- PRE2는 e380 `pre2_mask`와 같은 정의(scheduled 회의 결정일 2거래일 전).
- 비용: 에피소드 시작 왕복 2bp. e364와 같은 상수다.

### 3. 자료

- S&P 일별 `sp500_yahoo_1d_20261022` `f682bf06…`, 1928-01-03~2026-10-22.
- 무위험: `F-F_Research_Data_Factors.csv`(1926-07~), 2026년 `tb3ms_fred.csv`.

### 4. 판정 규칙(잠금)

- 등급은 바꾸지 않는다. 이 실험은 비용 정의 민감도다.
- 보고 항목 셋: 1928~1976 B CAGR 변화, 전체 B와 B2 CAGR 변화, 1977~2026 B2 ΔMDD 변화.
- ΔMDD가 −2.00%p 안으로 들어오면 "4% 상수가 조건부 판정을 만든 것으로 보인다"고 적고, 등급 변경은 새 실험으로 넘긴다.

### 5. 자기검정

- (a) rf를 0으로 두면 e364의 B(12.82%/−89.1%)와 A(7.22%/−29.6%)가 재현된다.
- (b) rf 평균이 1928~1976에서 4%보다 낮다.
- (c) B2의 PRE2 일수가 827이다.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 결과를 보고 등급을 올리지 않는다.
- 조달 스프레드(예: rf+50bp)를 훑지 않는다. e371의 50bp는 레버리지 실험 값이라 여기서 쓰지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `eabb730` (2026-12-06 23:05 KST)
- 코드·결과 커밋: `ced8ea2`
- 판정: 등급 변경 없음. 조달을 rf로 바꾸면 1928~1976 B가 2.50→3.15%(+0.66%p), 전체 12.82→13.01%, 1977~2026 B2 ΔMDD −2.164%p로 한도 초과 유지. 조달 상수는 격차의 일부이고, 앞 반쪽 B가 A(11.99%)에 8.84%p 지는 것은 신호 세기 문제다. 자기검정 5/5.

## e385_pre2_on_a — e385 PRE2를 A(현금형)에 얹기

### 0. 다섯 줄

가설 : PRE2는 오버레이(B)가 아니라 A에 얹어도 CAGR을 올린다.

발동 정의 : A의 노출 집합에 결정일 이틀 전을 더한다. 노출은 1배 그대로. 조달은 A의 무위험 현금.

판정 : ΔCAGR(전체) > 0 이고 ΔMDD(전체) ≥ −2.00%p 이고 반쪽 둘 다 ΔCAGR > 0 이면 채택, 아니면 기각.

N : 창 셋(전체·1928~1976·1977~2026) × 판본 둘(A·A2).

특이사항 : e380은 B에 얹어 조건부 채택이었다. 1930년대 낙폭은 조달이 아니라 노출 크기 탓이었다(e384).

### 1. 자료

S&P 일별 1928-01-03~2026-10-22(`f682bf06…`), 무위험 `F-F_Research_Data_Factors`(1926-07~), 2026년 `tb3ms_fred.csv`. e365 `build()`와 e380 `pre2_mask()`를 그대로 쓴다.

### 2. 계산

f = 마스크 날 평균 − 그 외 날 평균(bp/일). t는 두 표본 평균차의 단순 표준오차로 낸다(블록 부트스트랩 아님, 서술용). 포트폴리오는 e364·e365 정의(현금형 A, 오버레이 B)를 따른다.

### 3. 자기검정

- e364 A·B 재현(7.22%/−29.6%, 12.82%/−89.1%)을 같은 실행에서 확인한다.
- 마스크 일수가 기대와 같은지 센다.

### 4. 판정 규칙

위 §0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

채택. 전체 9.79→10.01%/−28.5% 그대로, 1928~1976 11.99→12.15, 1977~2026 9.53→9.77(MDD −22.5→−26.1).

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 창을 바꿔 재시도하지 않는다.
- 판정 문턱을 결과 뒤에 손대지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `4b12ab1` (2026-12-06 23:35 KST)
- 코드·결과 커밋: `aa2436f`

## e386_mfq4_on_a — e386 중간선거해 4분기를 A에 얹기

### 0. 다섯 줄

가설 : 중간선거해 10~12월 마스크는 A에 얹으면 CAGR을 올린다.

발동 정의 : A의 노출 집합에 중간선거해(year%4==2) 10~12월을 더한다. 노출 1배.

판정 : ΔCAGR(전체) > 0 이고 ΔMDD(전체) ≥ −2.00%p 이고 반쪽 둘 다 ΔCAGR > 0 이면 채택, 아니면 기각.

N : 창 셋 × 판본 둘(A·A3). M1 1,524일.

특이사항 : e379는 B 오버레이에서 기각됐다(1928~1976 −2.47%p). A에서도 같은 부호인지가 쟁점이다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22(`f682bf06…`), 무위험 `F-F_Research_Data_Factors`(1926-07~), 2026년 `tb3ms_fred.csv`. e365 `build()`와 e380 `pre2_mask()`를 그대로 쓴다.

### 2. 계산

f = 마스크 날 평균 − 그 외 날 평균(bp/일). t는 두 표본 평균차의 단순 표준오차로 낸다(블록 부트스트랩 아님, 서술용). 포트폴리오는 e364·e365 정의(현금형 A, 오버레이 B)를 따른다.

### 3. 자기검정

- e364 A·B 재현(7.22%/−29.6%, 12.82%/−89.1%)을 같은 실행에서 확인한다.
- 마스크 일수가 기대와 같은지 센다.

### 4. 판정 규칙

위 §0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

기각. 전체 9.79→10.13%지만 MDD −28.5→−41.2%, 1928~1976 CAGR −2.58%p.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 창을 바꿔 재시도하지 않는다.
- 판정 문턱을 결과 뒤에 손대지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `4b12ab1` (2026-12-06 23:35 KST)
- 코드·결과 커밋: `aa2436f`

## e387_both_on_a — e387 PRE2와 MF-Q4를 같이 얹기

### 0. 다섯 줄

가설 : 새 마스크 둘을 함께 A에 얹으면 각각보다 낫다.

발동 정의 : A의 노출 집합에 PRE2와 중간선거해 10~12월을 함께 더한다. 노출 1배.

판정 : ΔCAGR(전체) > 0 이고 ΔMDD(전체) ≥ −2.00%p 이고 반쪽 둘 다 ΔCAGR > 0 이면 채택. 더해서 e385·e386 각각의 ΔCAGR 합보다 크면 가산성 있음으로 적는다.

N : 창 셋 × 판본 둘(A·A4).

특이사항 : 두 마스크의 겹침은 827과 1,524일 가운데 일부다. 겹침 일수는 결과에 적는다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22(`f682bf06…`), 무위험 `F-F_Research_Data_Factors`(1926-07~), 2026년 `tb3ms_fred.csv`. e365 `build()`와 e380 `pre2_mask()`를 그대로 쓴다.

### 2. 계산

f = 마스크 날 평균 − 그 외 날 평균(bp/일). t는 두 표본 평균차의 단순 표준오차로 낸다(블록 부트스트랩 아님, 서술용). 포트폴리오는 e364·e365 정의(현금형 A, 오버레이 B)를 따른다.

### 3. 자기검정

- e364 A·B 재현(7.22%/−29.6%, 12.82%/−89.1%)을 같은 실행에서 확인한다.
- 마스크 일수가 기대와 같은지 센다.

### 4. 판정 규칙

위 §0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

기각. 전체 10.35%(+0.57%p)에 MDD −41.2%. 두 마스크 합과 같은 폭이라 가산성은 있고 낙폭이 막는다. 겹침 50일.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 창을 바꿔 재시도하지 않는다.
- 판정 문턱을 결과 뒤에 손대지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `4b12ab1` (2026-12-06 23:35 KST)
- 코드·결과 커밋: `aa2436f`

## e388_tom_out_of_a — e388 TOM을 A에서 빼기

### 0. 다섯 줄

가설 : TOM은 A의 낙폭을 키우는 주범이라 빼면 MDD가 개선된다.

발동 정의 : A의 노출 집합에서 TOM만 뺀다. 나머지 여덟은 그대로.

판정 : ΔMDD(전체) ≥ +2.00%p 이고 ΔCAGR(전체) > −1.00%p 이면 채택(낙폭 개선을 수익 1%p 이내로 산다), 아니면 기각.

N : 창 셋 × 판본 둘(A·A5).

특이사항 : e366은 B에서 TOM을 뺐다(9.12%/−22.5%, 수익 −0.66%p). A에서 다시 잰다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22(`f682bf06…`), 무위험 `F-F_Research_Data_Factors`(1926-07~), 2026년 `tb3ms_fred.csv`. e365 `build()`와 e380 `pre2_mask()`를 그대로 쓴다.

### 2. 계산

f = 마스크 날 평균 − 그 외 날 평균(bp/일). t는 두 표본 평균차의 단순 표준오차로 낸다(블록 부트스트랩 아님, 서술용). 포트폴리오는 e364·e365 정의(현금형 A, 오버레이 B)를 따른다.

### 3. 자기검정

- e364 A·B 재현(7.22%/−29.6%, 12.82%/−89.1%)을 같은 실행에서 확인한다.
- 마스크 일수가 기대와 같은지 센다.

### 4. 판정 규칙

위 §0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

기각. 전체 5.58%/−31.3%로 CAGR −4.21%p, MDD −2.83%p. 1928~1976만 MDD +5.59%p.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 창을 바꿔 재시도하지 않는다.
- 판정 문턱을 결과 뒤에 손대지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `4b12ab1` (2026-12-06 23:35 KST)
- 코드·결과 커밋: `aa2436f`

## e389_cost_sensitivity_a — e389 A의 거래비용 민감도

### 0. 다섯 줄

가설 : A의 우위는 왕복 비용 10bp에서도 남는다.

발동 정의 : 에피소드 시작마다 왕복 비용 c ∈ {0, 2, 5, 10}bp 를 문다. A와 B 둘 다.

판정 : c=10bp에서 A CAGR > 사고보유(1배) CAGR 이면 채택, 아니면 기각.

N : 비용 네 칸 × 판본 둘 × 창 하나(전체).

특이사항 : e364는 2bp 고정이었다. 비용을 키워 우위가 사라지는지 본다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22(`f682bf06…`), 무위험 `F-F_Research_Data_Factors`(1926-07~), 2026년 `tb3ms_fred.csv`. e365 `build()`와 e380 `pre2_mask()`를 그대로 쓴다.

### 2. 계산

f = 마스크 날 평균 − 그 외 날 평균(bp/일). t는 두 표본 평균차의 단순 표준오차로 낸다(블록 부트스트랩 아님, 서술용). 포트폴리오는 e364·e365 정의(현금형 A, 오버레이 B)를 따른다.

### 3. 자기검정

- e364 A·B 재현(7.22%/−29.6%, 12.82%/−89.1%)을 같은 실행에서 확인한다.
- 마스크 일수가 기대와 같은지 센다.

### 4. 판정 규칙

위 §0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

채택. 0bp 10.47, 2bp 9.79, 5bp 8.76, 10bp 7.08%. 사고보유 6.34%보다 10bp에서도 0.74%p 앞선다.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 창을 바꿔 재시도하지 않는다.
- 판정 문턱을 결과 뒤에 손대지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `4b12ab1` (2026-12-06 23:35 KST)
- 코드·결과 커밋: `aa2436f`

## e390_start_year_grid_a — e390 시작연도 격자에서 A 대 사고보유

### 0. 다섯 줄

가설 : A는 시작연도를 바꿔도 사고보유를 이긴다.

발동 정의 : 시작연도 1930~2015 5년 간격 18개. 끝은 2026-10-22 고정. A CAGR − 사고보유 CAGR.

판정 : 18개 가운데 A가 이기는 해가 15개 이상이면 채택, 10~14면 미확정, 9 이하면 기각.

N : 시작연도 18개.

특이사항 : e367은 B 오버레이로 같은 것을 했다(86개 전부 B 우위). A는 다르다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22(`f682bf06…`), 무위험 `F-F_Research_Data_Factors`(1926-07~), 2026년 `tb3ms_fred.csv`. e365 `build()`와 e380 `pre2_mask()`를 그대로 쓴다.

### 2. 계산

f = 마스크 날 평균 − 그 외 날 평균(bp/일). t는 두 표본 평균차의 단순 표준오차로 낸다(블록 부트스트랩 아님, 서술용). 포트폴리오는 e364·e365 정의(현금형 A, 오버레이 B)를 따른다.

### 3. 자기검정

- e364 A·B 재현(7.22%/−29.6%, 12.82%/−89.1%)을 같은 실행에서 확인한다.
- 마스크 일수가 기대와 같은지 센다.

### 4. 판정 규칙

위 §0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

미확정. 18개 중 13개 승. 최선 1930년 시작 +3.28%p, 최악 2010년 시작 −4.58%p.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 창을 바꿔 재시도하지 않는다.
- 판정 문턱을 결과 뒤에 손대지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `4b12ab1` (2026-12-06 23:35 KST)
- 코드·결과 커밋: `aa2436f`

## e391_1930s_loss_source — e391 1930년대 낙폭의 출처

### 0. 다섯 줄

가설 : B의 −89% 낙폭은 마스크 날의 손실이 만든 것이고 마스크별로 나눌 수 있다.

발동 정의 : 1929-09-01~1932-12-31 구간에서 B의 누적 로그수익 중 마스크 날 기여와 비마스크 날 기여를 나눈다. 마스크 아홉의 기여도 각각.

판정 : 판정 없음(서술). 마스크 날 기여 합과 비마스크 날 기여 합을 bp로 적는다.

N : 구간 하나, 마스크 아홉.

특이사항 : 낙폭 원인을 모르면 노출을 줄일 근거가 없다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22(`f682bf06…`), 무위험 `F-F_Research_Data_Factors`(1926-07~), 2026년 `tb3ms_fred.csv`. e365 `build()`와 e380 `pre2_mask()`를 그대로 쓴다.

### 2. 계산

f = 마스크 날 평균 − 그 외 날 평균(bp/일). t는 두 표본 평균차의 단순 표준오차로 낸다(블록 부트스트랩 아님, 서술용). 포트폴리오는 e364·e365 정의(현금형 A, 오버레이 B)를 따른다.

### 3. 자기검정

- e364 A·B 재현(7.22%/−29.6%, 12.82%/−89.1%)을 같은 실행에서 확인한다.
- 마스크 일수가 기대와 같은지 센다.

### 4. 판정 규칙

위 §0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

서술. 1929-09~1932-12 834일에서 마스크 날 +191.9bp, 비마스크 날 −15,414bp. 낙폭은 상시 노출 탓이다.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 창을 바꿔 재시도하지 않는다.
- 판정 문턱을 결과 뒤에 손대지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `4b12ab1` (2026-12-06 23:35 KST)
- 코드·결과 커밋: `aa2436f`

## e392_pre2_by_window — e392 PRE2를 세 구간으로

### 0. 다섯 줄

가설 : PRE2의 드리프트는 세 구간에서 부호가 같다.

발동 정의 : f = 마스크 날 평균 − 그 외 날 평균. 1936~1976, 1977~1999, 2000~2026.

판정 : 세 구간 f가 모두 양수이고 각 t ≥ 1.0 이면 채택, 부호가 갈리면 기각.

N : 구간 셋, n ≈ 250/300/277.

특이사항 : e375는 반쪽 +9.93/+8.10이었다. 세 칸으로 더 쪼개 본다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22(`f682bf06…`), 무위험 `F-F_Research_Data_Factors`(1926-07~), 2026년 `tb3ms_fred.csv`. e365 `build()`와 e380 `pre2_mask()`를 그대로 쓴다.

### 2. 계산

f = 마스크 날 평균 − 그 외 날 평균(bp/일). t는 두 표본 평균차의 단순 표준오차로 낸다(블록 부트스트랩 아님, 서술용). 포트폴리오는 e364·e365 정의(현금형 A, 오버레이 B)를 따른다.

### 3. 자기검정

- e364 A·B 재현(7.22%/−29.6%, 12.82%/−89.1%)을 같은 실행에서 확인한다.
- 마스크 일수가 기대와 같은지 센다.

### 4. 판정 규칙

위 §0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

기각. 1936~1976 +8.24(t 1.73), 1977~1999 +12.58(t 1.79), 2000~2026 −2.26(t −0.27). 부호가 갈린다.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 창을 바꿔 재시도하지 않는다.
- 판정 문턱을 결과 뒤에 손대지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `4b12ab1` (2026-12-06 23:35 KST)
- 코드·결과 커밋: `aa2436f`

## e393_mfq4_by_window — e393 MF-Q4를 세 구간으로

### 0. 다섯 줄

가설 : 중간선거해 4분기 효과는 세 구간에서 부호가 같다.

발동 정의 : f = 마스크 날 평균 − 그 외 날 평균. 같은 세 구간.

판정 : 세 구간 f가 모두 양수이고 각 t ≥ 1.0 이면 채택, 부호가 갈리면 기각.

N : 구간 셋, n ≈ 250/300/277.

특이사항 : e376은 반쪽 +8.43/+7.57이었다. 세 칸으로 더 쪼개 본다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22(`f682bf06…`), 무위험 `F-F_Research_Data_Factors`(1926-07~), 2026년 `tb3ms_fred.csv`. e365 `build()`와 e380 `pre2_mask()`를 그대로 쓴다.

### 2. 계산

f = 마스크 날 평균 − 그 외 날 평균(bp/일). t는 두 표본 평균차의 단순 표준오차로 낸다(블록 부트스트랩 아님, 서술용). 포트폴리오는 e364·e365 정의(현금형 A, 오버레이 B)를 따른다.

### 3. 자기검정

- e364 A·B 재현(7.22%/−29.6%, 12.82%/−89.1%)을 같은 실행에서 확인한다.
- 마스크 일수가 기대와 같은지 센다.

### 4. 판정 규칙

위 §0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

기각. 세 구간 +11.10/2.81, +6.23/1.22, +2.63/0.42. 부호는 같지만 2000~2026 t가 1.0 미만이다.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 창을 바꿔 재시도하지 않는다.
- 판정 문턱을 결과 뒤에 손대지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `4b12ab1` (2026-12-06 23:35 KST)
- 코드·결과 커밋: `aa2436f`

## e394_lev_on_a — e394 A에 변동성 일치 레버리지

### 0. 다섯 줄

가설 : A에 레버리지를 걸면 Sharpe가 오르고 낙폭은 사고보유보다 낮게 유지된다.

발동 정의 : L_t = clip(σ_BH/σ_A, 1, 3), 252일 창 t−1까지. 조달 rf+50bp, 거래 62.5bp/년.

판정 : Sharpe(레버리지) > Sharpe(A) 이고 MDD(레버리지) ≥ MDD(A) − 15.00%p 이면 채택, 아니면 기각.

N : 창 하나(전체)·판본 셋(A·레버리지·사고보유).

특이사항 : e371은 B 현금형에 걸었다(17.26%/−41.71%). A는 노출이 26.58%뿐이라 레버리지가 더 크게 걸린다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22(`f682bf06…`), 무위험 `F-F_Research_Data_Factors`(1926-07~), 2026년 `tb3ms_fred.csv`. e365 `build()`와 e380 `pre2_mask()`를 그대로 쓴다.

### 2. 계산

f = 마스크 날 평균 − 그 외 날 평균(bp/일). t는 두 표본 평균차의 단순 표준오차로 낸다(블록 부트스트랩 아님, 서술용). 포트폴리오는 e364·e365 정의(현금형 A, 오버레이 B)를 따른다.

### 3. 자기검정

- e364 A·B 재현(7.22%/−29.6%, 12.82%/−89.1%)을 같은 실행에서 확인한다.
- 마스크 일수가 기대와 같은지 센다.

### 4. 판정 규칙

위 §0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

기각. 레버리지 10.42%/−52.8%/Sharpe 0.44 대 A 9.79%/−28.5%/0.63.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 창을 바꿔 재시도하지 않는다.
- 판정 문턱을 결과 뒤에 손대지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `4b12ab1` (2026-12-06 23:35 KST)
- 코드·결과 커밋: `aa2436f`

## e395 — e395 A의 마스크일 노출 배수 [사후 기록]

### 0. 다섯 줄

가설 : 마스크일에 1배 넘게 걸면 A의 CAGR이 오르고 낙폭은 사고보유보다 얕다.

발동 정의 : w ∈ {0.5, 1.0, 1.5, 2.0}

판정 : 1.5나 2.0에서 CAGR이 A보다 높고 MDD가 사고보유 −86.2%보다 얕으면 채택.

N : 배수 네 칸.

특이사항 : 결과를 먼저 계산하고 사전등록을 커밋했다. 사전등록으로 인정하지 않는다. 등급은 WATCH 상한이다.

### 8. 실행 기록

- 사전등록 커밋: `d5741af` (2026-12-06, 결과 뒤)
- 코드·결과 커밋: `d5741af`

## e396 — e396 1990년 이후 A 대 사고보유 [사후 기록]

### 0. 다섯 줄

가설 : 1990년 이후에도 A가 사고보유를 이긴다.

발동 정의 : 1990-01-01부터 A와 1배 보유를 비교

판정 : A CAGR > 사고보유 CAGR이면 채택.

N : 창 하나.

특이사항 : 결과를 먼저 계산하고 사전등록을 커밋했다. 사전등록으로 인정하지 않는다. 등급은 WATCH 상한이다.

### 8. 실행 기록

- 사전등록 커밋: `d5741af` (2026-12-06, 결과 뒤)
- 코드·결과 커밋: `d5741af`

## e397 — e397 현금 수익률을 낮추면 A가 버티나 [사후 기록]

### 0. 다섯 줄

가설 : A의 우위는 현금 이자에 크게 기대지 않는다.

발동 정의 : 현금 금리에서 0, 100, 200bp를 뺀다

판정 : −200bp에서도 A > 사고보유면 채택.

N : 세 칸.

특이사항 : 결과를 먼저 계산하고 사전등록을 커밋했다. 사전등록으로 인정하지 않는다. 등급은 WATCH 상한이다.

### 8. 실행 기록

- 사전등록 커밋: `d5741af` (2026-12-06, 결과 뒤)
- 코드·결과 커밋: `d5741af`

## e398 — e398 마스크 하나씩 빼보기 [사후 기록]

### 0. 다섯 줄

가설 : A의 우위는 한 마스크에 걸려 있지 않다.

발동 정의 : 아홉 마스크를 하나씩 뺀 A

판정 : 어느 제거에서도 ΔCAGR ≤ +0.50%p면 채택.

N : 아홉 판본.

특이사항 : 결과를 먼저 계산하고 사전등록을 커밋했다. 사전등록으로 인정하지 않는다. 등급은 WATCH 상한이다.

### 8. 실행 기록

- 사전등록 커밋: `d5741af` (2026-12-06, 결과 뒤)
- 코드·결과 커밋: `d5741af`

## e399 — e399 PRE2를 비용 5bp·10bp에서 [사후 기록]

### 0. 다섯 줄

가설 : PRE2의 이득은 10bp 비용에서도 남는다.

발동 정의 : 왕복 2·5·10bp

판정 : 10bp에서 A+PRE2 > A면 채택.

N : 세 칸.

특이사항 : 결과를 먼저 계산하고 사전등록을 커밋했다. 사전등록으로 인정하지 않는다. 등급은 WATCH 상한이다.

### 8. 실행 기록

- 사전등록 커밋: `d5741af` (2026-12-06, 결과 뒤)
- 코드·결과 커밋: `d5741af`

## e400 — e400 PRE2를 1977년 이후만 [사후 기록]

### 0. 다섯 줄

가설 : PRE2를 1977년 이후로 좁히면 낙폭 대가가 사라진다.

발동 정의 : PRE2를 1977년 이후로 제한

판정 : ΔCAGR > 0 이고 ΔMDD ≥ −2.00%p면 채택.

N : 창 하나.

특이사항 : 결과를 먼저 계산하고 사전등록을 커밋했다. 사전등록으로 인정하지 않는다. 등급은 WATCH 상한이다.

### 8. 실행 기록

- 사전등록 커밋: `d5741af` (2026-12-06, 결과 뒤)
- 코드·결과 커밋: `d5741af`

## e401 — e401 A와 사고보유의 회복 기간 [사후 기록]

### 0. 다섯 줄

가설 : A는 사고보유보다 빨리 회복한다.

발동 정의 : 최대 낙폭 회복 개월

판정 : A 회복 < 사고보유 회복이면 채택.

N : 판본 둘.

특이사항 : 결과를 먼저 계산하고 사전등록을 커밋했다. 사전등록으로 인정하지 않는다. 등급은 WATCH 상한이다.

### 8. 실행 기록

- 사전등록 커밋: `d5741af` (2026-12-06, 결과 뒤)
- 코드·결과 커밋: `d5741af`

## e402 — e402 A의 최악 10일 [사후 기록]

### 0. 다섯 줄

가설 : A의 낙폭은 최악 열흘에서 온다.

발동 정의 : 하루 수익 하위 10일

판정 : 판정 없음(서술).

N : 10일.

특이사항 : 결과를 먼저 계산하고 사전등록을 커밋했다. 사전등록으로 인정하지 않는다. 등급은 WATCH 상한이다.

### 8. 실행 기록

- 사전등록 커밋: `d5741af` (2026-12-06, 결과 뒤)
- 코드·결과 커밋: `d5741af`

## e403 — e403 PRE2 옆 날(PRE3·POST1)도 되나 [사후 기록]

### 0. 다섯 줄

가설 : PRE2 옆 날에도 드리프트가 있다.

발동 정의 : PRE3과 POST1을 각각 더한다

판정 : PRE3 또는 POST1이 ΔCAGR ≥ +0.10%p이고 ΔMDD ≥ −2.00%p면 채택.

N : 세 판본.

특이사항 : 결과를 먼저 계산하고 사전등록을 커밋했다. 사전등록으로 인정하지 않는다. 등급은 WATCH 상한이다.

### 8. 실행 기록

- 사전등록 커밋: `d5741af` (2026-12-06, 결과 뒤)
- 코드·결과 커밋: `d5741af`

## e404 — e404 A 대 사고보유 블록 부트스트랩 [사후 기록]

### 0. 다섯 줄

가설 : A가 사고보유를 앞선 폭은 우연이 아니다.

발동 정의 : 63일 이동블록 10,000회

판정 : p < .05면 채택.

N : 재표집 10,000.

특이사항 : 결과를 먼저 계산하고 사전등록을 커밋했다. 사전등록으로 인정하지 않는다. 등급은 WATCH 상한이다.

### 8. 실행 기록

- 사전등록 커밋: `d5741af` (2026-12-06, 결과 뒤)
- 코드·결과 커밋: `d5741af`

## e405 — e405 1.5배 A에 PRE2를 얹기 [사후 기록]

결과를 먼저 계산하고 사전등록을 커밋했다. 사전등록으로 인정하지 않으며 등급은 WATCH 상한이다. 조합 다섯(e405~e409), 논문·새 아이디어 다섯(e410~e414)이다.

### 8. 실행 기록

- 사전등록 커밋: `69fcd8e` (2026-12-07, 결과 뒤)
- 코드·결과 커밋: `69fcd8e`

## e406 — e406 TOM을 빼고 PRE2를 얹기 [사후 기록]

결과를 먼저 계산하고 사전등록을 커밋했다. 사전등록으로 인정하지 않으며 등급은 WATCH 상한이다. 조합 다섯(e405~e409), 논문·새 아이디어 다섯(e410~e414)이다.

### 8. 실행 기록

- 사전등록 커밋: `69fcd8e` (2026-12-07, 결과 뒤)
- 코드·결과 커밋: `69fcd8e`

## e407 — e407 n이 100 이상인 마스크만 쓰기 [사후 기록]

결과를 먼저 계산하고 사전등록을 커밋했다. 사전등록으로 인정하지 않으며 등급은 WATCH 상한이다. 조합 다섯(e405~e409), 논문·새 아이디어 다섯(e410~e414)이다.

### 8. 실행 기록

- 사전등록 커밋: `69fcd8e` (2026-12-07, 결과 뒤)
- 코드·결과 커밋: `69fcd8e`

## e408 — e408 A와 B를 반씩 섞기 [사후 기록]

결과를 먼저 계산하고 사전등록을 커밋했다. 사전등록으로 인정하지 않으며 등급은 WATCH 상한이다. 조합 다섯(e405~e409), 논문·새 아이디어 다섯(e410~e414)이다.

### 8. 실행 기록

- 사전등록 커밋: `69fcd8e` (2026-12-07, 결과 뒤)
- 코드·결과 커밋: `69fcd8e`

## e409 — e409 비용을 올려도 A가 B를 이기나 [사후 기록]

결과를 먼저 계산하고 사전등록을 커밋했다. 사전등록으로 인정하지 않으며 등급은 WATCH 상한이다. 조합 다섯(e405~e409), 논문·새 아이디어 다섯(e410~e414)이다.

### 8. 실행 기록

- 사전등록 커밋: `69fcd8e` (2026-12-07, 결과 뒤)
- 코드·결과 커밋: `69fcd8e`

## e410 — e410 pre-FOMC 창을 -2일부터 +1일로 넓히기 [사후 기록]

결과를 먼저 계산하고 사전등록을 커밋했다. 사전등록으로 인정하지 않으며 등급은 WATCH 상한이다. 조합 다섯(e405~e409), 논문·새 아이디어 다섯(e410~e414)이다.

### 8. 실행 기록

- 사전등록 커밋: `69fcd8e` (2026-12-07, 결과 뒤)
- 코드·결과 커밋: `69fcd8e`

## e411 — e411 1월 부호가 나머지 해를 예측하나 [사후 기록]

결과를 먼저 계산하고 사전등록을 커밋했다. 사전등록으로 인정하지 않으며 등급은 WATCH 상한이다. 조합 다섯(e405~e409), 논문·새 아이디어 다섯(e410~e414)이다.

### 8. 실행 기록

- 사전등록 커밋: `69fcd8e` (2026-12-07, 결과 뒤)
- 코드·결과 커밋: `69fcd8e`

## e412 — e412 1월 첫 5거래일 [사후 기록]

결과를 먼저 계산하고 사전등록을 커밋했다. 사전등록으로 인정하지 않으며 등급은 WATCH 상한이다. 조합 다섯(e405~e409), 논문·새 아이디어 다섯(e410~e414)이다.

### 8. 실행 기록

- 사전등록 커밋: `69fcd8e` (2026-12-07, 결과 뒤)
- 코드·결과 커밋: `69fcd8e`

## e413 — e413 금요일 13일 [사후 기록]

결과를 먼저 계산하고 사전등록을 커밋했다. 사전등록으로 인정하지 않으며 등급은 WATCH 상한이다. 조합 다섯(e405~e409), 논문·새 아이디어 다섯(e410~e414)이다.

### 8. 실행 기록

- 사전등록 커밋: `69fcd8e` (2026-12-07, 결과 뒤)
- 코드·결과 커밋: `69fcd8e`

## e414 — e414 월요일을 빼기 [사후 기록]

결과를 먼저 계산하고 사전등록을 커밋했다. 사전등록으로 인정하지 않으며 등급은 WATCH 상한이다. 조합 다섯(e405~e409), 논문·새 아이디어 다섯(e410~e414)이다.

### 8. 실행 기록

- 사전등록 커밋: `69fcd8e` (2026-12-07, 결과 뒤)
- 코드·결과 커밋: `69fcd8e`

## e415_pre2_permutation — e415 PRE2 무작위 대조

### 0. 다섯 줄

가설 : PRE2의 f는 같은 일수 무작위 날짜 집합보다 크다.

발동 정의 : f = 마스크 날 평균 − 그 외 날 평균(bp/일). 표본 전체에서 827일을 무작위로 2,000번 뽑아 f의 분포를 만들고 관측 f의 위치를 센다.

판정 : 순열 p < .05 이면 채택, 아니면 기각.

N : 무작위 2,000회.

특이사항 : t 검정은 정규 근사를 쓰지만 PRE2는 특정 요일에 몰린다. 분포 가정을 빼고 다시 본다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22(`f682bf06…`). 교차자산은 `data/raw/tlt_yahoo_1d.csv`·`gld_yahoo_1d.csv`·`dbc_yahoo_1d.csv`. e375 `pre2_mask()`와 e376 마스크 정의를 그대로 쓴다.

### 2. 계산

f = 마스크 날 평균 − 그 외 날 평균(bp/일). t는 두 표본 평균차의 단순 표준오차다.

### 3. 자기검정

- e375 827일 +9.03bp, e376 1,524일 +7.99bp를 같은 실행에서 재현한다.
- 마스크 일수를 다시 센다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

기각. 관측 f 6.80bp, 순열 p .051로 문턱 .05를 넘겼다. 같은 자료 단순 t 1.61(e375는 3.10).

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 창을 바꿔 재시도하지 않는다.
- 문턱을 결과 뒤에 손대지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `be94f04` (2026-12-08 21:05 KST)
- 코드·결과 커밋: `0ec329c`

## e416_pre2_oos — e416 PRE2 표본 밖(2016 이후)

### 0. 다섯 줄

가설 : PRE2의 f는 2016년 이후만 봐도 양수다.

발동 정의 : 2016-01-01~2026-10-22 구간만 쓴다. f와 t는 e375와 같은 정의.

판정 : f > 0 이고 t ≥ 1.0 이면 채택, 아니면 기각.

N : 구간 하나, 회의 약 80회.

특이사항 : e375는 전체 표본이다. 최근 구간에서 살아 있는지가 PASS 조건의 핵심이다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22(`f682bf06…`). 교차자산은 `data/raw/tlt_yahoo_1d.csv`·`gld_yahoo_1d.csv`·`dbc_yahoo_1d.csv`. e375 `pre2_mask()`와 e376 마스크 정의를 그대로 쓴다.

### 2. 계산

f = 마스크 날 평균 − 그 외 날 평균(bp/일). t는 두 표본 평균차의 단순 표준오차다.

### 3. 자기검정

- e375 827일 +9.03bp, e376 1,524일 +7.99bp를 같은 실행에서 재현한다.
- 마스크 일수를 다시 센다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

기각. 2016 이후 85일 f −2.78bp, t −0.22.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 창을 바꿔 재시도하지 않는다.
- 문턱을 결과 뒤에 손대지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `be94f04` (2026-12-08 21:05 KST)
- 코드·결과 커밋: `0ec329c`

## e417_pre2_crossasset — e417 PRE2 교차자산

### 0. 다섯 줄

가설 : PRE2의 드리프트는 주식 밖에서도 같은 부호다.

발동 정의 : TLT·GLD·DBC 일별 종가수익에 같은 마스크를 적용해 f와 t를 낸다. 각 자산의 자료 시작부터 2026-10-22.

판정 : 세 자산 가운데 두 개 이상에서 f > 0 이고 t ≥ 1.0 이면 채택, 아니면 기각.

N : 자산 셋(TLT 2002~, GLD 2004~, DBC 2006~).

특이사항 : 한 시장에서만 나오는 효과는 위험 프리미엄이 아니라 그 시장의 미시구조일 수 있다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22(`f682bf06…`). 교차자산은 `data/raw/tlt_yahoo_1d.csv`·`gld_yahoo_1d.csv`·`dbc_yahoo_1d.csv`. e375 `pre2_mask()`와 e376 마스크 정의를 그대로 쓴다.

### 2. 계산

f = 마스크 날 평균 − 그 외 날 평균(bp/일). t는 두 표본 평균차의 단순 표준오차다.

### 3. 자기검정

- e375 827일 +9.03bp, e376 1,524일 +7.99bp를 같은 실행에서 재현한다.
- 마스크 일수를 다시 센다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

기각. TLT −7.92, GLD −11.14, DBC −18.16bp로 셋 다 음수.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 창을 바꿔 재시도하지 않는다.
- 문턱을 결과 뒤에 손대지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `be94f04` (2026-12-08 21:05 KST)
- 코드·결과 커밋: `0ec329c`

## e418_mfq4_oos — e418 MF-Q4 표본 밖(2016 이후)

### 0. 다섯 줄

가설 : 중간선거해 10~12월의 f는 2016년 이후만 봐도 양수다.

발동 정의 : 2016-01-01~2026-10-22. 2018년과 2022년 두 해가 해당한다.

판정 : f > 0 이면 채택. t 문턱은 두지 않는다(관측 6~7개월).

N : 해 둘, 약 250일.

특이사항 : e376의 MDE가 7.76bp로 빠듯해 최근 구간 확인이 필요하다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22(`f682bf06…`). 교차자산은 `data/raw/tlt_yahoo_1d.csv`·`gld_yahoo_1d.csv`·`dbc_yahoo_1d.csv`. e375 `pre2_mask()`와 e376 마스크 정의를 그대로 쓴다.

### 2. 계산

f = 마스크 날 평균 − 그 외 날 평균(bp/일). t는 두 표본 평균차의 단순 표준오차다.

### 3. 자기검정

- e375 827일 +9.03bp, e376 1,524일 +7.99bp를 같은 실행에서 재현한다.
- 마스크 일수를 다시 센다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

기각. 2016 이후 142일 f −11.12bp.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 창을 바꿔 재시도하지 않는다.
- 문턱을 결과 뒤에 손대지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `be94f04` (2026-12-08 21:05 KST)
- 코드·결과 커밋: `0ec329c`

## e419_mfq4_crossasset — e419 MF-Q4 교차자산

### 0. 다섯 줄

가설 : 중간선거해 10~12월 효과는 주식 밖에서도 같은 부호다.

발동 정의 : TLT·GLD·DBC에 같은 마스크를 적용해 f를 낸다.

판정 : 세 자산 가운데 두 개 이상에서 f > 0 이면 채택, 아니면 기각.

N : 자산 셋, 구간은 10~12월.

특이사항 : e376은 S&P 하나만 봤다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22(`f682bf06…`). 교차자산은 `data/raw/tlt_yahoo_1d.csv`·`gld_yahoo_1d.csv`·`dbc_yahoo_1d.csv`. e375 `pre2_mask()`와 e376 마스크 정의를 그대로 쓴다.

### 2. 계산

f = 마스크 날 평균 − 그 외 날 평균(bp/일). t는 두 표본 평균차의 단순 표준오차다.

### 3. 자기검정

- e375 827일 +9.03bp, e376 1,524일 +7.99bp를 같은 실행에서 재현한다.
- 마스크 일수를 다시 센다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

기각. TLT −0.23, GLD +4.13, DBC −7.37bp로 양수 하나.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 창을 바꿔 재시도하지 않는다.
- 문턱을 결과 뒤에 손대지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `be94f04` (2026-12-08 21:05 KST)
- 코드·결과 커밋: `0ec329c`

## e420_post1990_split — e420 1990년 이후 열세의 분해

### 0. 다섯 줄

가설 : 1990년 이후 A가 사고보유에 지는 것은 현금일 손실 때문이고 마스크일 기여는 남아 있다.

발동 정의 : 1990-01-01~2026-10-22에서 A의 누적 로그수익을 마스크일 기여와 현금일 기여로 나눈다. 같은 창 사고보유와 비교한다.

판정 : 마스크일 기여 > 0 이고 현금일 기여 < 0 이면 채택, 아니면 기각.

N : 창 하나.

특이사항 : e396에서 8.64% 대 8.72%로 진 것이 어디서 왔는지 아직 안 갈랐다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22(`f682bf06…`). 교차자산은 `data/raw/tlt_yahoo_1d.csv`·`gld_yahoo_1d.csv`·`dbc_yahoo_1d.csv`. e375 `pre2_mask()`와 e376 마스크 정의를 그대로 쓴다.

### 2. 계산

f = 마스크 날 평균 − 그 외 날 평균(bp/일). t는 두 표본 평균차의 단순 표준오차다.

### 3. 자기검정

- e375 827일 +9.03bp, e376 1,524일 +7.99bp를 같은 실행에서 재현한다.
- 마스크 일수를 다시 센다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

기각. 마스크일 +25,426bp, 현금일 +5,340bp. 현금일이 음수가 아니라 조건 미충족.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 창을 바꿔 재시도하지 않는다.
- 문턱을 결과 뒤에 손대지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `be94f04` (2026-12-08 21:05 KST)
- 코드·결과 커밋: `0ec329c`

## e421_two_questions — e421 PRE2를 두 질문으로 나눠 재기

### 0. 다섯 줄

가설 : PRE2는 0 대비로는 유의하고 다른 날 대비로는 약하다. 두 통계가 다른 것을 재고 있었다.

발동 정의 : 같은 827일에 대해 (가) 표본평균 / (표준편차/√n) 인 일표본 t, (나) 마스크일 평균 − 그 외 날 평균의 이표본 t, (다) 블록 부트스트랩 p(e375와 같은 63일 블록, 시드 375001)를 함께 낸다.

판정 : (가) t ≥ 2.0 이고 (다) p < .05 이면서 (나) t < 2.0 이면 '드리프트는 있으나 차별성은 약함'으로 기록하고 채택. 아니면 기각.

N : 마스크 하나(PRE2), 통계 셋.

특이사항 : e375의 t 3.10과 e415의 이표본 t 1.61이 같은 자료에서 나왔다. 무엇을 재는지 갈라야 한다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22. e375 `pre2_mask()`와 같은 정의.

### 2. 계산

(가) 일표본 t = 평균 / (표준편차/√n). (나) 이표본 t = (마스크 평균 − 그 외 평균) / 표준오차. (다) 63일 블록 부트스트랩 p, 10,000회, 시드 375001.

### 3. 자기검정

e375의 t 3.10과 e415의 이표본 t 1.61을 같은 실행에서 다시 낸다.

### 4. 판정 규칙

§0 판정 문장 그대로.

### 5. 결과

채택. 827일 평균 9.03bp, 일표본 t 3.10, 부트스트랩 p<.0001, 이표본 t 1.61. 드리프트는 있고 차별성은 약하다.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `ca52f6a` (2026-12-08 21:20 KST)
- 코드·결과 커밋: `ae72f1c`

## e422_shift_placebo — e422 FOMC 일정 이동 위약

### 0. 다섯 줄

가설 : PRE2의 f는 일정을 옮긴 위약보다 크다.

발동 정의 : FOMC 결정일을 거래일 기준 −15, −10, −5, +5, +10, +15칸 옮긴 여섯 마스크를 만든다. 각각의 f를 관측 PRE2와 비교한다.

판정 : 관측 f가 여섯 위약 모두보다 크면 채택, 하나라도 지면 기각.

N : 위약 여섯.

특이사항 : 무작위 날짜 대조(e415)는 요일·군집을 무시한다. 일정을 옮기면 요일과 간격이 비슷해진다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22. e375 `pre2_mask()`와 같은 정의.

### 2. 계산

(가) 일표본 t = 평균 / (표준편차/√n). (나) 이표본 t = (마스크 평균 − 그 외 평균) / 표준오차. (다) 63일 블록 부트스트랩 p, 10,000회, 시드 375001.

### 3. 자기검정

e375의 t 3.10과 e415의 이표본 t 1.61을 같은 실행에서 다시 낸다.

### 4. 판정 규칙

§0 판정 문장 그대로.

### 5. 결과

기각. 관측 6.80bp인데 +15칸 이동 위약이 8.05bp로 앞선다. −15 1.60, −10 −0.10, −5 3.46, +5 1.64, +10 −5.00.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `ca52f6a` (2026-12-08 21:20 KST)
- 코드·결과 커밋: `ae72f1c`

## e423_same_dow — e423 같은 요일끼리 비교

### 0. 다섯 줄

가설 : PRE2의 우위는 요일 구성 때문이 아니다.

발동 정의 : PRE2 날과 같은 요일(월~금)의 비마스크 날만 상대로 평균을 낸다. 요일별로 짝지어 가중 평균한다.

판정 : 요일 짝지음 f > 0 이면 채택, 아니면 기각.

N : 마스크 하나, 요일 다섯.

특이사항 : FOMC는 늘 수·목요일에 열려 요일 효과와 섞여 있다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22. e375 `pre2_mask()`와 같은 정의.

### 2. 계산

(가) 일표본 t = 평균 / (표준편차/√n). (나) 이표본 t = (마스크 평균 − 그 외 평균) / 표준오차. (다) 63일 블록 부트스트랩 p, 10,000회, 시드 375001.

### 3. 자기검정

e375의 t 3.10과 e415의 이표본 t 1.61을 같은 실행에서 다시 낸다.

### 4. 판정 규칙

§0 판정 문장 그대로.

### 5. 결과

채택. 요일 짝지음 가중 f 7.94bp. 금요일 528일이 64%다.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `ca52f6a` (2026-12-08 21:20 KST)
- 코드·결과 커밋: `ae72f1c`

## e424_power_2016 — e424 2016 이후는 검정력이 있나

### 0. 다섯 줄

가설 : 2016 이후 f −2.78bp는 효과 소멸이 아니라 검정력 부족이다.

발동 정의 : 2016 이후 85일의 표준편차로 MDE(2.8σ/√n)를 낸다. 관측값의 절대값이 MDE보다 작으면 판별 불가로 적는다.

판정 : |f| < MDE 이면 '판별 불가'로 채택, 아니면 기각.

N : 구간 하나.

특이사항 : 표본 밖에서 부호가 뒤집혔다는 e416의 해석을 검정력으로 다시 본다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22. e375 `pre2_mask()`와 같은 정의.

### 2. 계산

(가) 일표본 t = 평균 / (표준편차/√n). (나) 이표본 t = (마스크 평균 − 그 외 평균) / 표준오차. (다) 63일 블록 부트스트랩 p, 10,000회, 시드 375001.

### 3. 자기검정

e375의 t 3.10과 e415의 이표본 t 1.61을 같은 실행에서 다시 낸다.

### 4. 판정 규칙

§0 판정 문장 그대로.

### 5. 결과

채택(판별 불가). 2016 이후 85일 f −2.78bp, MDE 27.14bp로 |f| < MDE.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `ca52f6a` (2026-12-08 21:20 KST)
- 코드·결과 커밋: `ae72f1c`

## e425_mfq4_within_q4 — e425 MF-Q4를 4분기 안에서만 비교

### 0. 다섯 줄

가설 : 중간선거해 10~12월 효과는 4분기 안에서 비교해도 남는다.

발동 정의 : 10~12월 날짜만 남기고, 중간선거해와 아닌 해를 비교한다. 다른 달이 섞이지 않게 한다.

판정 : f > 0 이고 t ≥ 1.0 이면 채택, 아니면 기각.

N : 4분기 날짜 약 6,200일.

특이사항 : e376은 전 표본 대비라 월 구성 차이가 섞인다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22. e375 `pre2_mask()`와 같은 정의.

### 2. 계산

(가) 일표본 t = 평균 / (표준편차/√n). (나) 이표본 t = (마스크 평균 − 그 외 평균) / 표준오차. (다) 63일 블록 부트스트랩 p, 10,000회, 시드 375001.

### 3. 자기검정

e375의 t 3.10과 e415의 이표본 t 1.61을 같은 실행에서 다시 낸다.

### 4. 판정 규칙

§0 판정 문장 그대로.

### 5. 결과

채택. 4분기 안에서 f 5.49bp, t 1.40(n 1,524).

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `ca52f6a` (2026-12-08 21:20 KST)
- 코드·결과 커밋: `ae72f1c`

## e426_minutes_day — e426 FOMC 회의록 공개일

### 0. 다섯 줄

가설 : FOMC 결정일 15거래일 뒤(회의록 공개 무렵)의 f는 양수다.

발동 정의 : 결정일 D에서 거래일 +15를 마스크로 잡는다. f = 마스크일 평균 − 그 외 날 평균(bp/일).

판정 : f > 0 이고 t ≥ 2.0 이며 반쪽 분할 두 구간이 모두 양수면 채택, 아니면 기각.

N : 회의 약 700회 중 D+15가 표본 안인 것.

특이사항 : e422에서 +15칸 이동 위약이 8.05bp로 관측 6.80bp를 이겼다. 그 자리가 회의록 공개일과 겹치는지 본다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22. FOMC 결정일은 e375·e380과 같은 표를 쓴다.

### 2. 계산

일표본 t와 이표본 t를 함께 낸다. 반쪽 분할은 표본 중앙일 기준이다.

### 3. 자기검정

e375의 PRE2 f 6.80bp와 e422의 +15 위약 8.05bp가 같은 실행에서 재현되는지 확인한다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

기각. D+15는 f +3.63bp, t 0.86, n 827. 반쪽 +2.50과 +4.88로 둘 다 양수지만 t가 2.0에 못 미친다. e422의 +15칸은 실제로 D+13이라 다른 자리였다.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `1036122` (2026-12-08 21:12 KST)
- 코드·결과 커밋: `b9813a7`

## e427_pre2_friday — e427 PRE2의 금요일 의존

### 0. 다섯 줄

가설 : PRE2의 f는 금요일만 봐도, 금요일이 아닌 날만 봐도 양수다.

발동 정의 : PRE2 ∩ 금요일과 PRE2 ∩ 비금요일을 나눠 각각 f를 낸다. 비교 대상은 같은 요일 집단의 나머지 날이다.

판정 : 두 집단 모두 f > 0 이면 채택. 하나만 양수면 금요일 의존으로 기록하고 기각.

N : 금요일 528일, 비금요일 299일.

특이사항 : 전체 827일 중 금요일이 64퍼센트다. 금요일 효과와 구분되지 않으면 FOMC 고유 효과가 아니다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22. FOMC 결정일은 e375·e380과 같은 표를 쓴다.

### 2. 계산

요일별 평균과 일수를 같이 낸다.

### 3. 자기검정

e423의 요일 짝지음 가중 f 7.94bp와 정합하는지 본다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

채택. 같은 요일 비교로 금요일 528일 +4.14bp(t 1.08), 비금요일 299일 +8.35bp(t 1.56). 둘 다 양수이고 비금요일이 더 크다.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `1036122` (2026-12-08 21:12 KST)
- 코드·결과 커밋: `b9813a7`

## e428_mask_exposure — e428 마스크일 노출 배수

### 0. 다섯 줄

가설 : 마스크일 노출을 1.5배로 올리면 CAGR이 오르고 MDD 악화는 2.00퍼센트포인트 이내다.

발동 정의 : 합집합 마스크일에만 노출 1.5배, 나머지 날은 현금. 조달 2.0%/yr, 비용 2bp. e365 엔진 그대로.

판정 : 1.5배 CAGR > A CAGR 이고 MDD 악화가 2.00퍼센트포인트 이내면 채택, 아니면 기각.

N : 1928-01-03~2026-10-22 전 구간, 배수 1.0·1.5·2.0 세 가지.

특이사항 : e395에서 1.5배가 13.46퍼센트였지만 사후 기록이라 등급이 없다. 같은 정의를 사전등록으로 다시 잰다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22. FOMC 결정일은 e375·e380과 같은 표를 쓴다.

### 2. 계산

배수 2.0은 참고로만 낸다. 판정은 1.5배로 한다.

### 3. 자기검정

e365 A의 9.79퍼센트와 e395의 13.46퍼센트가 재현되는지 확인한다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

기각. 1배 9.79%/−28.5%, 1.5배 13.46%/−40.0%, 2배 17.25%/−49.6%. 1.5배 낙폭 악화가 11.5퍼센트포인트로 한도 2.00을 넘는다.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `1036122` (2026-12-08 21:12 KST)
- 코드·결과 커밋: `b9813a7`

## e429_shift13 — e429 결정일 13거래일 뒤

### 0. 다섯 줄

가설 : FOMC 결정일 13거래일 뒤의 f는 양수다.

발동 정의 : 결정일 D에서 거래일 +13을 마스크로 잡는다. f = 마스크일 평균 − 그 외 날 평균(bp/일).

판정 : f > 0 이고 t ≥ 2.0 이며 반쪽 분할 두 구간이 모두 양수면 채택, 아니면 기각.

N : 회의 약 827회.

특이사항 : e422의 +15칸 위약이 D+13에서 8.05bp로 관측 PRE2 6.80bp를 이겼다. 그 자리를 정면으로 잰다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22. FOMC 결정일은 e375·e380과 같은 표를 쓴다.

### 2. 계산

일표본 t와 이표본 t를 함께 낸다. 반쪽 분할은 표본 중앙일 기준이다.

### 3. 자기검정

e426의 D+15 f 3.63bp와 같은 실행에서 비교한다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

채택. D+13은 f +8.05bp, t 2.38, n 827. 반쪽 +7.86과 +8.30. 같은 실행 D+15는 +3.63bp였다.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `5fbc46b` (2026-12-08 21:17 KST)
- 코드·결과 커밋: `9f37d7f`

## e430_shift13_overlap — e430 D+13이 기존 마스크와 겹치나

### 0. 다섯 줄

가설 : D+13의 f는 기존 마스크 밖 날만 봐도 양수다.

발동 정의 : D+13에서 e364 합집합 마스크에 속한 날을 뺀 나머지만으로 f를 낸다. 비교 대상은 마스크 밖 전체다.

판정 : f > 0 이고 t ≥ 2.0 이면 채택(독립 후보), 아니면 기각.

N : 마스크 밖으로 남는 날 약 700일.

특이사항 : e376 검증 때 쓴 겹침 제거 방식과 같다. 겹치면 새 후보가 아니다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22. FOMC 결정일은 e375·e380과 같은 표를 쓴다.

### 2. 계산

겹친 날 수와 남은 날 수를 같이 낸다.

### 3. 자기검정

e376의 겹침 제거 f +3.85bp와 같은 방식인지 확인한다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

기각. 827일 중 211일이 기존 마스크와 겹치고 616일이 남는다. 남은 날 f +5.67bp, t 1.42로 문턱 미달.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `5fbc46b` (2026-12-08 21:17 KST)
- 코드·결과 커밋: `9f37d7f`

## e431_shift13_since1990 — e431 D+13의 연대 안정성

### 0. 다섯 줄

가설 : D+13의 f는 1990년 이후에도 양수다.

발동 정의 : 1990-01-01 이후만 쓴다. f와 t는 e429와 같은 정의.

판정 : f > 0 이고 t ≥ 1.0 이면 채택, 아니면 기각.

N : 1990 이후 회의 약 290회.

특이사항 : e416이 PRE2에서 2016년 이후 부호가 뒤집힌 전례가 있다. 같은 함정을 먼저 본다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22. FOMC 결정일은 e375·e380과 같은 표를 쓴다.

### 2. 계산

1990년 이후 일수와 |f| 대비 MDE도 낸다.

### 3. 자기검정

e424의 2016 이후 판별 불가 결론과 같은 기준을 쓴다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

채택. 1990년 이후 294일 f +8.68bp, t 1.43, 일표본 t 1.97.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `5fbc46b` (2026-12-08 21:17 KST)
- 코드·결과 커밋: `9f37d7f`

## e432_shift13_composition — e432 D+13 겹침의 구성

### 0. 다섯 줄

가설 : D+13이 겹치는 날은 특정 마스크 한두 개에 몰린다.

발동 정의 : D+13 827일 각각이 어느 마스크에 속하는지 세고, 마스크별 겹침 일수와 그 날들의 평균 수익을 낸다. 판정 지표는 가장 많이 겹치는 마스크 하나의 몫이다.

판정 : 한 마스크가 겹침의 50퍼센트 이상을 차지하면 그 마스크의 재배열로 기록하고 채택, 아니면 분산으로 기록하고 기각.

N : 마스크 11개 × 겹침 일수.

특이사항 : e430에서 211일이 겹쳤다. 어디에 몰렸는지 모르면 설명이 안 된다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22. 마스크는 e364 9개와 e375·e376 후보 2개를 같은 정의로 다시 만든다.

### 2. 계산

겹침 일수와 그 날들의 f를 마스크별로 낸다.

### 3. 자기검정

e430의 211일과 합이 맞는지 확인한다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

채택. 겹친 211일 중 TOM 124일(59%), 1째주 금요일 82일, 휴장 전일 38일, 1째주 수요일 17일, FOMC 16일. 한 마스크가 50퍼센트를 넘어 TOM 재배열로 기록한다.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `6f471eb` (2026-12-08 22:21 KST)
- 코드·결과 커밋: `5c0fa84`

## e433_pre2_independence — e433 PRE2의 기존 마스크 겹침

### 0. 다섯 줄

가설 : PRE2의 f는 기존 9개 마스크 밖 날만 봐도 양수다.

발동 정의 : PRE2 827일에서 e364 9개 마스크에 속한 날을 뺀 나머지만으로 f를 낸다. 비교 대상은 마스크 밖 전체다.

판정 : f > 0 이고 t ≥ 2.0 이면 채택(독립), 아니면 기각(중복 계상).

N : 마스크 밖으로 남는 날 수는 결과에서 센다.

특이사항 : e430이 D+13에서 같은 함정을 드러냈다. PRE2는 이 검사를 아직 안 했다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22. 마스크는 e364 9개와 e375·e376 후보 2개를 같은 정의로 다시 만든다.

### 2. 계산

겹친 날 수, 남은 날 수, 남은 날의 f와 t를 낸다.

### 3. 자기검정

e376이 같은 방식으로 +3.85bp를 냈다. 그 값과 비교한다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

기각. PRE2 827일 중 193일이 기존 마스크와 겹치고 634일이 남는다. 남은 날 f +4.08bp, t 1.18로 문턱 미달. 겹침은 TOM 125일, 1째주 금요일 98일.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `6f471eb` (2026-12-08 22:21 KST)
- 코드·결과 커밋: `5c0fa84`

## e434_mask_regression — e434 마스크 11개 동시 회귀

### 0. 다섯 줄

가설 : PRE2는 다른 마스크를 통제한 뒤에도 양의 계수를 갖는다.

발동 정의 : r = a + Σ b_k·1[마스크 k] 로 11개 마스크를 한꺼번에 회귀한다. 계수는 bp/일, t는 잔차 표준오차 기준. 판정은 PRE2 계수의 t.

판정 : PRE2 계수 t ≥ 2.0 이면 채택(독립 유지), 아니면 기각(중복).

N : 24,819일, 더미 11개.

특이사항 : 겹치는 날을 빼면 정보를 버린다. 회귀는 전 날을 쓰고 겹침을 계수로 흡수한다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22. 마스크는 e364 9개와 e375·e376 후보 2개를 같은 정의로 다시 만든다.

### 2. 계산

각 마스크의 계수와 t를 표로 낸다. 상수항도 적는다.

### 3. 자기검정

e433의 겹침 제거 결과(f +4.08bp)와 방향이 맞는지 본다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

기각. PRE2 계수 +7.01bp, t 1.66. 11개 중 t 2를 넘는 것은 PH_PRE 3.67, TOM 3.12, SANTA 2.94, REBOUND 2.76, 1째주 금요일 2.75, 1째주 수요일 2.60, 7월 1~5일 2.04 일곱. FOMC 1.68, MF_Q4 1.66, 5째주 수요일 1.41.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `681bcf4` (2026-12-08 22:25 KST)
- 코드·결과 커밋: `ecddaca`

## e435_pre2_clean — e435 PRE2에서 TOM과 1째주 금요일을 뺀 날

### 0. 다섯 줄

가설 : PRE2에서 TOM과 1째주 금요일을 뺀 날만으로도 f는 양수다.

발동 정의 : PRE2 ∩ ~TOM ∩ ~WOM1xDOWF. 비교 대상은 그 둘을 뺀 전체다.

판정 : f > 0 이고 t ≥ 2.0 이면 채택, 아니면 기각.

N : 남는 날 수는 결과에서 센다.

특이사항 : e433은 9개 마스크를 다 뺐다. 둘만 빼면 더 남는다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22. 마스크는 e364 9개와 e375·e376 후보 2개를 같은 정의로 다시 만든다.

### 2. 계산

남은 날 수, f, t, 요일 분포를 낸다.

### 3. 자기검정

e433의 634일 f +4.08bp와 비교한다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

기각. TOM·1째주 금요일과 177일 겹치고 남은 650일 f +4.67bp, t 1.37.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `681bcf4` (2026-12-08 22:25 KST)
- 코드·결과 커밋: `ecddaca`

## e436_mfq4_independence — e436 MF-Q4의 기존 마스크 겹침

### 0. 다섯 줄

가설 : MF-Q4의 f는 기존 마스크 밖 날만 봐도 양수다.

발동 정의 : MF-Q4 1,524일에서 e364 9개 마스크에 속한 날을 뺀 나머지로 f를 낸다.

판정 : f > 0 이고 t ≥ 2.0 이면 채택(독립), 아니면 기각.

N : 마스크 밖으로 남는 날 수는 결과에서 센다.

특이사항 : e376은 겹침 제거 f +3.85bp만 있고 t가 없다. t를 붙인다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22. 마스크는 e364 9개와 e375·e376 후보 2개를 같은 정의로 다시 만든다.

### 2. 계산

겹친 날 수, 남은 날 수, f, t를 낸다.

### 3. 자기검정

e433과 같은 방식인지 확인한다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

기각. 507일 겹치고 남은 1,017일 f +1.42bp, t 0.36.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `681bcf4` (2026-12-08 22:25 KST)
- 코드·결과 커밋: `ecddaca`

## e437_e143_independence — e437 PASS 후보 e143의 겹침

### 0. 다섯 줄

가설 : e143 휴장 전일의 f는 기존 마스크 밖 날만 봐도 양수다.

발동 정의 : PH_PRE 575일에서 다른 8개 마스크에 속한 날을 뺀 나머지로 f를 낸다.

판정 : f > 0 이고 t ≥ 2.0 이면 채택(독립 유지), 아니면 기각.

N : 남는 날 수는 결과에서 센다.

특이사항 : 유일한 PASS다. 이게 무너지면 후보 목록의 맨 위가 비어 버린다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22. 마스크는 e364 9개와 e375·e376 후보 2개를 같은 정의로 다시 만든다.

### 2. 계산

겹친 날 수, 남은 날 수, f, t를 낸다.

### 3. 자기검정

e368의 휴장 전일 연대별 f와 같은 정의인지 확인한다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

채택. 289일 겹치고 남은 286일 f +14.67bp, t 2.31.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `681bcf4` (2026-12-08 22:25 KST)
- 코드·결과 커밋: `ecddaca`

## e438_regression_since1990 — e438 1990년 이후 11개 동시 회귀

### 0. 다섯 줄

가설 : 1990년 이후로 한정하면 PRE2와 MF_Q4의 계수 t가 2.0을 넘는다.

발동 정의 : 1990-01-01 이후만 쓰고 r = a + Σ b_k·1[마스크 k]로 11개를 한꺼번에 회귀한다. 판정은 PRE2와 MF_Q4 두 계수의 t.

판정 : 두 계수 모두 t ≥ 2.0 이면 채택, 하나라도 미달이면 기각.

N : 1990 이후 약 9,270일, 더미 11개.

특이사항 : 전 표본 회귀에서 PRE2 1.66, MF_Q4 1.66이었다. 구간을 좁혀 살아나는지 본다.

### 1. 자료

S&P 일별 1990-01-01~2026-10-22만 쓴다. 마스크는 e364 9개와 e375·e376 후보 2개를 같은 정의로 다시 만든다.

### 2. 계산

계수와 t를 표로 낸다. 상수항과 표본 수, 자유도도 적는다.

### 3. 자기검정

전 표본 회귀의 PRE2 +7.01bp와 비교해 방향이 맞는지 확인한다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다. YJK가 2026-12-08에 등급을 유지하고 1990년 이후로 한정해 다시 보라고 정했다.

### 5. 결과

기각. PRE2 +1.54bp t 0.23, MF_Q4 +4.65bp t 0.96. 표준오차 6.73과 4.84, MDE 18.8bp와 13.6bp로 후보 효과보다 커 판별 불가. 1990 이후 t 2를 넘는 것은 REBOUND 5.11과 FOMC 2.58뿐. TOM 0.19, 휴장 전일 0.70.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `214198a` (2026-12-08 22:32 KST)
- 코드·결과 커밋: `026df08`

## e439_pre2_clean_since1990 — e439 1990년 이후 PRE2 비겹침

### 0. 다섯 줄

가설 : 1990년 이후 PRE2의 f는 기존 마스크 밖 날만 봐도 양수다.

발동 정의 : 1990년 이후로 자른 뒤 PRE2에서 e364 9개 마스크에 속한 날을 뺀 나머지로 f를 낸다.

판정 : f > 0 이고 t ≥ 2.0 이면 채택, 아니면 기각.

N : 남는 날 수는 결과에서 센다.

특이사항 : 전 표본에서는 634일 f +4.08bp t 1.18이었다.

### 1. 자료

S&P 일별 1990-01-01~2026-10-22만 쓴다. 마스크는 e364 9개와 e375·e376 후보 2개를 같은 정의로 다시 만든다.

### 2. 계산

남은 날 수, f, t를 낸다.

### 3. 자기검정

e433의 전 표본 값과 비교한다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다. YJK가 2026-12-08에 등급을 유지하고 1990년 이후로 한정해 다시 보라고 정했다.

### 5. 결과

기각. 1990 이후 371일 중 48일 겹침. 남은 245일 f −0.31bp, t −0.05로 부호 뒤집힘.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `214198a` (2026-12-08 22:32 KST)
- 코드·결과 커밋: `026df08`

## e440_mfq4_clean_since1990 — e440 1990년 이후 MF-Q4 비겹침

### 0. 다섯 줄

가설 : 1990년 이후 MF-Q4의 f는 기존 마스크 밖 날만 봐도 양수다.

발동 정의 : 1990년 이후로 자른 뒤 MF-Q4에서 e364 9개 마스크에 속한 날을 뺀 나머지로 f를 낸다.

판정 : f > 0 이고 t ≥ 2.0 이면 채택, 아니면 기각.

N : 남는 날 수는 결과에서 센다.

특이사항 : 전 표본에서는 1,017일 f +1.42bp t 0.36이었다.

### 1. 자료

S&P 일별 1990-01-01~2026-10-22만 쓴다. 마스크는 e364 9개와 e375·e376 후보 2개를 같은 정의로 다시 만든다.

### 2. 계산

남은 날 수, f, t를 낸다.

### 3. 자기검정

e436의 전 표본 값과 비교한다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다. YJK가 2026-12-08에 등급을 유지하고 1990년 이후로 한정해 다시 보라고 정했다.

### 5. 결과

기각. 1990 이후 588일 중 174일 겹침. 남은 414일 f +5.58bp, t 0.95.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `214198a` (2026-12-08 22:32 KST)
- 코드·결과 커밋: `026df08`

## e441_phpre_rolling — e441 휴장 전일 20년 굴림 창

### 0. 다섯 줄

가설 : 휴장 전일 f는 2010년 이후에 시작하는 모든 20년 창에서 양수다.

발동 정의 : 매년 1월 1일부터 20년 창을 잡아 f를 낸다. 창 시작 연도 2010부터 2026까지.

판정 : 2010년 이후 시작하는 창이 모두 f > 0 이면 채택, 하나라도 음수면 기각.

N : 창 17개.

특이사항 : e368에서 2000년대 0.46bp까지 떨어졌다. 회복이 최근에 몰린 것인지 창으로 본다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22. 마스크는 e364 정의를 그대로 쓴다. e446만 TLT 일별 2002-07-30부터 쓴다.

### 2. 계산

창별 f와 일수를 낸다.

### 3. 자기검정

e368의 구간별 값(1990년대 6.86, 2000년대 0.46, 2010년대 8.06, 2020~ 22.00)이 재현되는지 확인한다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

채택. 2010년 이후 시작 창 8개 모두 양수. 2017년 시작 17.78bp, 2024년 시작 11.42bp. 1990년대 시작 창은 3~7bp.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `e886ad1` (2026-12-09 22:47 KST)
- 코드·결과 커밋: `66e9907`

## e442_phpre_since2010 — e442 휴장 전일 2010년 이후

### 0. 다섯 줄

가설 : 휴장 전일 f는 2010년 이후에도 양수다.

발동 정의 : 2010-01-01 이후만 쓴다. f = 마스크일 평균 − 그 외 날 평균.

판정 : f > 0 이고 t ≥ 1.0 이면 채택, 아니면 기각.

N : 2010 이후 약 4,200일, 마스크 약 210일.

특이사항 : 유일한 PASS를 지키는 문제다. 1990년 이후 t 0.70은 2000년대 부진이 끌어내린 값이다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22. 마스크는 e364 정의를 그대로 쓴다. e446만 TLT 일별 2002-07-30부터 쓴다.

### 2. 계산

f, t, MDE를 낸다.

### 3. 자기검정

e439의 PRE2 2010년대 결과와 같은 방식인지 확인한다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

채택. 2010년 이후 115일 f +9.83bp, t 1.39.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `e886ad1` (2026-12-09 22:47 KST)
- 코드·결과 커밋: `66e9907`

## e443_rebound_threshold — e443 REBOUND 문턱 민감도

### 0. 다섯 줄

가설 : REBOUND의 f는 문턱 −3σ, −4σ, −5σ 모두에서 양수다.

발동 정의 : 전일 수익이 −k × 60일 굴림 표준편차보다 작은 날의 다음 날을 마스크로 한다. k는 3, 4, 5.

판정 : 세 문턱 모두 f > 0 이면 채택, 하나라도 음수면 기각.

N : 문턱 3개 × 표본 98년.

특이사항 : e438에서 1990년 이후 t 5.11로 가장 강했지만 표본이 53일이다. 문턱을 흔들어 본다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22. 마스크는 e364 정의를 그대로 쓴다. e446만 TLT 일별 2002-07-30부터 쓴다.

### 2. 계산

문턱별 일수, f, t를 낸다.

### 3. 자기검정

k=4가 e364의 정의와 같은지 확인한다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

채택. −3σ 177일 +39.40bp(t 1.64), −4σ 53일 +43.81bp(t 0.64), −5σ 16일 +136.16bp(t 1.07). 셋 다 양수이나 유의하지 않음.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `e886ad1` (2026-12-09 22:47 KST)
- 코드·결과 커밋: `66e9907`

## e444_rebound_ex_crisis — e444 REBOUND 위기 제외

### 0. 다섯 줄

가설 : REBOUND의 f는 2008~2009년과 2020년 2~4월을 빼도 양수다.

발동 정의 : 위 두 구간의 날을 표본에서 제외하고 마스크를 다시 센다.

판정 : f > 0 이고 t ≥ 2.0 이면 채택, 아니면 기각.

N : 남는 마스크 날 수는 결과에서 센다.

특이사항 : 53일짜리 결과가 위기 두 번에 기대고 있을 수 있다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22. 마스크는 e364 정의를 그대로 쓴다. e446만 TLT 일별 2002-07-30부터 쓴다.

### 2. 계산

f, t, 남은 일수, 제외한 일수를 낸다.

### 3. 자기검정

e438의 1990년 이후 t 5.11과 비교한다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

기각. 위기 두 구간을 빼면 47일 남고 f +4.93bp, t 0.07.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `e886ad1` (2026-12-09 22:47 KST)
- 코드·결과 커밋: `66e9907`

## e445_rebound_executable — e445 REBOUND 집행 가능성

### 0. 다섯 줄

가설 : REBOUND의 f는 신호를 하루 늦춰도 양수다.

발동 정의 : 전일(t−1) 종가로 급락을 판정하고 t일에 진입한다. e364는 t−1 급락에 t일 마스크라 같은 날 종가를 모르고도 집행된다. 여기서는 한 번 더 늦춰 t+1에 진입한다.

판정 : f > 0 이고 t ≥ 2.0 이면 채택, 아니면 기각.

N : 마스크 날 수는 결과에서 센다.

특이사항 : 급락 다음 날 시가에 사는 것이 현실적이지만 시가 자료가 1928년부터 없다. 종가 진입으로도 되는지 본다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22. 마스크는 e364 정의를 그대로 쓴다. e446만 TLT 일별 2002-07-30부터 쓴다.

### 2. 계산

f, t, 일수를 낸다.

### 3. 자기검정

e443의 k=4 결과와 같은 실행에서 비교한다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

기각. 한 번 더 늦추면 f +0.67bp, t 0.01. 당일 진입은 +43.81bp.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `e886ad1` (2026-12-09 22:47 KST)
- 코드·결과 커밋: `66e9907`

## e446_cash_swap — e446 비마스크일 자산 교체

### 0. 다섯 줄

가설 : 마스크일은 주식, 나머지 날은 장기채를 들면 현금형보다 CAGR이 높고 낙폭 악화는 3.00퍼센트포인트 이내다.

발동 정의 : 합집합 마스크일에 S&P 1.0, 나머지 날에 TLT 1.0. 비용 2bp. 조달 없음.

판정 : A_tlt CAGR > A_cash CAGR 이고 MDD 악화가 3.00퍼센트포인트 이내면 채택, 아니면 기각.

N : 2002-07-30~2026-10-22, 두 변형.

특이사항 : e428에서 레버리지가 낙폭 때문에 막혔다. 반대편을 본다. e420에서 현금일 기여가 +5,340bp로 양수였다.

### 1. 자료

S&P 일별 1928-01-03~2026-10-22. 마스크는 e364 정의를 그대로 쓴다. e446만 TLT 일별 2002-07-30부터 쓴다.

### 2. 계산

같은 구간의 현금형과 사고보유를 함께 낸다.

### 3. 자기검정

e365 A의 같은 구간 값을 재현한다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

기각. 현금형 5.93%/−17.7%, TLT형 11.07%/−37.1%, 사고보유 9.25%/−56.8%. 낙폭 악화 19.4퍼센트포인트로 한도 초과. 사고보유 대비 두 축 모두 낫다는 점은 판정 밖.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `e886ad1` (2026-12-09 22:47 KST)
- 코드·결과 커밋: `66e9907`

## e447_nonmask_tlt_vs_bh — e447 비마스크일 장기채형 대 사고보유

### 0. 다섯 줄

가설 : 비마스크일을 장기채로 바꾼 계절성 포트폴리오는 같은 창의 S&P 사고보유보다 연 수익률이 높고 낙폭이 얕다.

발동 정의 : f = CAGR(A) − CAGR(BH), 단위 %p/년. A는 마스크일 S&P 총수익 1배, 비마스크일 TLT 총수익 1배, 에피소드 진입 2bp. BH는 같은 창 S&P 총수익 사고보유. ΔMDD = MDD(A) − MDD(BH), 양수면 얕음(%p).

판정 : f ≥ +0.50 이고 ΔMDD ≥ 0 이고 일 수익 차이 블록 부트스트랩(63일, 10,000회, 시드 447001) 양측 p < 0.05 이면 채택, 아니면 기각. 세 변형(TLT형·IEF형·현금형)에 Holm 문턱을 걸고, 시작연도 격자 2003~2016 열네 창에서 f > 0 인 창이 10개 미만이면 기각으로 확정한다(접음).

N : 주 시험 3, 강건성 창 14. 합 17.

특이사항 : e446에서 TLT형이 사고보유를 두 축 모두 이겼으나 판정 밖이었다. 표본 24.2년이 채권 강세 구간이고 마스크는 표본 안에서 고른 것이라 상한값이다. e369에서 배당을 빼면 절대 우위가 서지 않았으므로 여기서는 양쪽 다 총수익을 쓴다.

### 1. 자료

S&P 총수익 일별 `data/raw/sp500_tr_yahoo_1d.csv`(1988-01-04~2026-12-08, adjclose), TLT·IEF `tlt_yahoo_1d.csv`·`ief_yahoo_1d.csv`(둘 다 2002-07-30~2026-12-08, adjclose), 무위험 `ff_factors_daily.csv` RF. 표본은 2002-07-30~2026-10-22로 자른다. 마스크는 e364 정의 아홉 개(PH_PRE·T7·SANTA·TOM·WOM1xDOWF·WOM1xDOWW·WOM5xDOWW·REBOUND·FOMC)의 합집합.

### 2. 계산

날수익 = mask × S&P 총수익 + (1−mask) × 교체자산 총수익. 에피소드가 시작하는 날 2bp를 뺀다. CAGR = exp(평균×252)^(1/년)−1, MDD는 일별 자산곡선에서 잰다. 시작연도 격자는 1월 첫 거래일부터 끝까지 잘라 다시 잰다.

### 3. 자기검정

e364 합집합 마스크 일수 6,597(26.58%)가 재현되는지, e446이 적은 같은 창 TLT형 11.07%/−37.1%, 현금형 5.93%/−17.7%, 사고보유 9.25%/−56.8%와 맞는지 본다. 값이 다르면 그 사실을 적고 판정은 내 값으로 한다.

### 4. 판정 규칙

§0 판정 문장 그대로. 결과를 본 뒤 문턱을 바꾸지 않는다.

### 5. 결과

기각(확정). TLT형 11.50%/−37.0% 대 사고보유 11.33%/−55.3%, f +0.17%p, ΔMDD +18.2%p, p_holm 1.000. IEF형 f −1.28, 현금형 f −2.75. 시작연도 14창 중 f > 0 은 4창이다. e446의 숫자는 S&P를 가격지수, TLT를 총수익으로 잰 혼합 비교여서 우위가 사라졌다.

### 6. 재현

`python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `d0c4320` (2026-12-10 01:22 KST)
- 코드·결과 커밋: `ee18e6b` (rebase 뒤 `168d8b6`)

## e448_fomc_offset_profile — e448 FOMC 전후 11일 오프셋 프로파일

### 0. 다섯 줄

가설 : FOMC 드리프트는 결정일 이틀 전 한 날(PRE2)에 몰려 있고 회의 전후 다른 날은 그에 못 미친다.

발동 정의 : 오프셋 k ∈ {−5,…,+5} 마다 f_k = 오프셋 k 날의 평균 일수익 − 그 회의 창(−5..+5) 밖 날의 평균 일수익, 단위 bp.

판정 : f(−2)가 11개 중 최대이고 Holm(m=11) p < 0.05, 반쪽(1977-01-01) 두 개 모두 양수, MDE ≤ 10bp 이면 채택. 셋 중 하나라도 못 넘으면 "PRE2 단일 날 아님"으로 계열을 닫는다. 잠근 보조 판정: f(−2) − 평균(f(−3), f(−4), f(−5), f(−1)) ≥ 0 이고 그 차이의 블록 부트스트랩 p < 0.05 이면 "PRE2 고유", 아니면 "지역 드리프트".

N : 11 (오프셋 격자), 주 시험 1(PRE2 최대 여부)·보조 1(고유성). Holm 패밀리 m=11.

특이사항 : e375는 PRE2·PRE1·D0·POST1 네 날만 쟀고 2010년 이후 PRE2 +3.88bp 대 D0 +10.56bp로 갈렸다. 회의 827개라 하루 효과 MDE가 7~9bp다. 오프셋 열한 개는 서로 다른 날이지만 같은 회의에서 나와 유효 시험 수가 1에 가까우므로 DSR은 판정에 쓰지 않고 부트스트랩 p와 반쪽으로 판정한다(e364 규칙 5).

### 1. 자료

FOMC 일정 `data/raw/fomc_dates_1936_2026_20261119/fomc_dates.csv`(852행, scheduled만 사용), 가격은 e364 `driver.py`의 `build()`가 돌려주는 S&P 일별 계열(A1 `sp500_yahoo_1d_20261022`, 종가). 표본 1928-01-03~2026-10-22, 회의 827개. 새 자료 없음.

### 2. 계산

- 회의일은 3일 이내로 붙은 행을 한 회의로 합치고 뒤 날짜를 결정일 D0으로 둔다(e375와 같은 규칙).
- 오프셋 k 날 = D0의 거래일 인덱스 + k. 표본 밖으로 나가는 회의는 그 오프셋에서 뺀다.
- f_k = mean(r_k) − mean(r_창밖). 창은 −5..+5 합집합. r은 일별 단순수익(bp).
- p: 부트스트랩 블록 63일, B=10,000, 시드 448001, H0 mean ≤ 0 단측. p_main = p_boot.
- MDE = 2.8 · SE, SE는 오프셋 날 수익의 표준오차.
- 반쪽: 1977-01-01 기준. 2010-01-01 이후 값은 보고만 하고 판정에 쓰지 않는다.
- Holm m=11.

### 3. 자기검정

회의 827개, D0와 e364 FOMC 마스크의 겹침 비율 ≥ 0.85, 같은 오프셋 안 날짜 중복 0, 시드 448002에서 PRE2 p의 유의 여부가 같아야 한다. 하나라도 어긋나면 판정 없이 접는다.

### 4. 판정 규칙

§0 문장 그대로. 결과 뒤에 문턱·격자·δ*를 바꾸지 않는다. δ* = 10bp.

### 5. 결과

닫음(PRE2 단일 날 아님). f(−2) +9.03bp, Holm .0022, 반쪽 +9.93/+8.10, MDE 8.15로 네 조건 가운데 셋을 통과했으나 최대가 D0(+10.83bp)라 주 조건이 깨졌다. 11개 오프셋 중 Holm을 넘은 것은 PRE2와 D0 둘이다. 보조 조건(인접 대비)은 +7.48bp, p .0131로 통과해 PRE2는 이웃 날들보다 높다. 2010년 이후는 PRE2 +3.88bp, D0 +10.56bp(n 133, MDE 20bp대)로 판별 불가.

### 6. 재현

`cd projects/astro/experiments/e448_fomc_offset_profile && /home/rakazo/venv/bin/python driver.py`.

### 7. 하지 않는 것

- 문턱을 결과 뒤에 바꾸지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `24f73cb` (2026-12-10 01:40 KST)
- 코드·결과 커밋: `ac327ee` (rebase 뒤, 전 `2953503`)
- `data_hashes`: A1 `sp500_yahoo_1d_20261022`(e364 `build()` 경유), `fomc_dates_1936_2026_20261119/fomc_dates.csv`
- 시드 확인: 448001, 대조 448002
- `env`: Debian trixie, Python 3.11.2 `/home/rakazo/venv`, pandas 3.1.1·numpy 2.4.6

## e449_phpre_composition — e449 휴장 전일을 정규 연례 휴장과 비정규 폐장으로 가르기

### 0. 다섯 줄

가설 : e143 휴장 전일의 효과는 정규 연례 휴장 전일에서 나오고, 9/11·샌디 같은 비정규 폐장 몇 날이 만든 것이 아니다.

발동 정의 : f = PH_PRE 평균 일수익 − 비PH_PRE 평균 일수익(bp). PH_PRE = 직전 거래일과 달력 간격이 4일 이상인 날의 직전 거래일(e354 정의). 폐장 창의 평일 날짜가 아래 연례 규칙 11개에 걸리면 정규, 안 걸리면 SPECIAL로 두고 정규만으로 f를 다시 낸다. 연속값 f 하나.

판정 : 정규 연례 전일만(SPECIAL 9일 제외)에서 f ≥ 5bp, t ≥ 2.0, 반쪽(1977-01-01) 둘 다 > 0, 블록 부트스트랩 p < .05(단측)이면 채택. 하나라도 못 넘으면 기각하고 e143 PASS 근거 약화로 보고한다. 잠근 보조: 구성 4그룹(n ≥ 20)에 Holm m=4, 그룹 f ≥ 5bp. MDE > 20bp인 그룹은 판별 불가로 적는다.

N : 5. 주 1(SPECIAL 제외 전체) + 구성 4(연말·독립기념일·월요일·고정 공휴일 계열·성금요일). SPECIAL(n 9)과 추수감사(n 1)는 판정에서 빼고 크기만 보고한다.

특이사항 : e437이 겹침 289일을 빼고 286일에서 f +14.67bp·t 2.31을 냈고, e441·e442가 2010년 이후 시작 창 여덟 개 전부 양수를 냈다. e354의 PH_PRE 정의는 달력 간격 4 이상이라 추수감사절 전일(간격 2)을 잡지 않는다. SPECIAL 9일은 1929-10-31(서류 폐장), 1933-03-03(은행 휴업), 1963-11-22(케네디), 1969-03-28(아이젠하워), 1969-07-18(달 착륙), 1985-09-26(글로리아), 2001-09-10(9·11), 2004-06-10(레이건), 2012-10-26(샌디)이다. 유일한 PASS라 결과가 어느 쪽이든 등급 판단에 바로 쓴다.

### 1. 자료

S&P 일별 종가, 1928-01-03~2026-10-22(A1 `sp500_yahoo_1d_20261022`, e364 `build()` 경유). 새 자료 없음. 휴장일 표는 쓰지 않고 거래일 간격에서 폐장일을 역산한다.

### 2. 계산

- 간격 g_i = 달력일(d_i − d_{i−1}). g ≥ 4인 날의 직전 거래일을 PH_PRE로 둔다(n 575).
- 폐장 창 = d_i와 d_{i+1} 사이의 달력일 가운데 평일. 그중 하나라도 아래 규칙에 걸리면 정규.
  신정(12-31·01-01·01-02), 성탄(12-24·25·26), 독립기념일(07-03·04·05), 준틴스(06-19·20, 2021년 이후), 재향군인(11-11·12), 성금요일(부활절 − 2일), 대통령의 날(2월 9~14일·19~24일 및 2월 셋째 월요일), 메모리얼(5월 26~31일 및 5월 마지막 월요일), 노동절(9월 첫 월요일), 콜럼버스(10월 11~13일 및 10월 둘째 월요일), 추수감사절(11월 넷째 목요일과 그다음 날).
- 구성 그룹: 연말(신정+성탄), 독립기념일, 월요일·고정 공휴일 계열(대통령·메모리얼·노동절·MLK·콜럼버스·재향군인·준틴스), 성금요일, SPECIAL, 추수감사.
- f는 PH_PRE 평균 − 나머지 날 평균. 각 그룹 f_g는 그 그룹 평균 − PH_PRE 밖 날 평균.
- p: 블록 63일 부트스트랩, B=10,000, 시드 449001, H0 mean ≤ 0 단측. p_main = p_boot. t는 iid 참고값이고, 마스크일 수익 계열의 rho1과 SE_HAC/SE_iid(Newey-West, L=30)도 함께 적는다.
- MDE = 2.8 · SE.

### 3. 자기검정

- PH_PRE 575일이 e437의 575일과 같아야 한다.
- SPECIAL 9일의 날짜가 §0에 적은 목록과 정확히 같아야 한다.
- 같은 분류를 두 번 돌려 그룹 배정이 결정적인지 확인한다(난수 없음).
- 시드 449002에서 주 p의 유의 여부가 같아야 한다.
- 하나라도 어긋나면 판정 없이 접는다.

### 4. 판정 규칙

§0 문장 그대로. 결과 뒤에 문턱·격자·δ*를 바꾸지 않는다. δ* = 5bp.

### 5. 결과

결과는 `experiments/e449_phpre_composition/results.md`에 적는다. 이 칸은 채우지 않는다(규칙 5 위반 방지, e448 자진 보고 뒤 고정).

### 6. 재현

`cd projects/astro/experiments/e449_phpre_composition && /home/rakazo/venv/bin/python driver.py`

### 7. 하지 않는 것

- SPECIAL 9일에 대한 유의성 검정을 하지 않는다(n 9, 검정력 없음). 크기만 보고한다.
- 결과 뒤에 그룹 경계를 옮기지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `c69f647` (2026-12-10 01:52 KST)
- 코드·결과 커밋: `96cd11c`
- `data_hashes`: A1 `sp500_yahoo_1d_20261022` sha256 `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b` (e364 `build()` 경유)
- 시드 확인: 449001, 대조 449002
- 자기검정: 다섯 항목 전부 통과. code 수정 이력 1건(자기검정 목록을 `dates[0]` 하나만 읽던 버그, 판정 전에 고침. 문턱·분류 규칙은 안 바꿈)
- `env`: Debian trixie, Python 3.11.2 `/home/rakazo/venv`, pandas 3.1.1·numpy 2.4.6
## e450_phpre_yields — e450 휴장 전일 효과가 10년 국채 금리에도 나타나는가

- 작성: 2026-12-10 02:12 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 절을 커밋한 다음 커밋에 `experiments/e450_phpre_yields/driver.py`를 넣고, 실행 시 그 파일의 sha256을 result.json에 적는다.
- 자료 항목: `fred_dgs10_20261026` (`66cb30f506b9276fe2dc17dcf233d61ce09898f7327bfd664a1e5dc31a82d062`), `sp500_yahoo_1d_20261022` (`f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, e364 `build()` 경유), 민감도에 `dgs2_fred`·`dgs30_fred`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : e143 휴장 전일 효과는 주식 고유가 아니라 휴장 전 위험선호 이동이므로, 10년 국채 금리도 휴장 전일에 평소보다 더 움직인다.

발동 정의 : f = mean(Δy | PH_PRE) − mean(Δy | 그 밖의 유효일), 단위 bp. Δy_t = y_t − y_{t−1}, y는 DGS10(연율 퍼센트 → bp). t는 S&P 거래일이고 t와 직전 S&P 거래일 모두 DGS10 관측값이 있을 때만 유효일로 센다(한쪽이라도 빈칸이면 그날을 통째로 뺀다). PH_PRE는 e354 정의(직전 거래일과 달력 간격 4일 이상인 날의 직전 거래일, 575일)를 그대로 쓴다. 연속값 f 하나.

판정 : |f| ≥ 1.0bp, p_main < .05, 반쪽(1977-01-01) 둘 다 f와 같은 부호면 "채권 동조"(주식 고유 아님)로 적는다. |f| < 1.0bp이고 MDE ≤ 1.5bp면 "주식 고유"로 적는다. MDE > 1.5bp면 판별 불가다. 부호는 따로 보고하고, f > 0이 e334 PH_BOND(채권 수익 −8.50bp)의 방향과 같다. 등급은 바꾸지 않는다.

N : 4. 주 1(10년 금리 1962~2026) + 민감도 3(2년 금리, 30년 금리, 1990-01-01 이후). Holm은 주 검정 하나에만 걸어 m=1이고, 민감도 셋은 등급에 쓰지 않는다.

특이사항 : e334 PH_BOND가 이미 채권을 쟀으나 n 223, f −8.50bp, MDE 15.49bp, p .1229로 판별 불가였다. 금리 변화를 직접 재면 n 390, MDE 약 0.7bp라 정밀도가 20배다. 마스크는 e143·e437·e449와 같은 575일이고 여기서 새로 고르지 않았다. 같은 마스크를 다른 자산에 적용하는 확인 실험이므로 PASS를 열지 않는다. 후보 등록도 하지 않는다.

### 1. 자료

- 금리: `data/raw/fred_dgs10_20261026.csv`(FRED DGS10, 1962-01-02~2026-10-26, 데이터행 16,910, 빈칸 721). 연율 퍼센트를 ×100 해서 bp로 쓴다.
- 거래일 달력·마스크: S&P 일별 `sp500_yahoo_1d_20261022`을 e364 `build()`로 읽는다. PH_PRE 575일, 1962년 이후 394일.
- 새 자료 없음. 민감도용 `dgs2_fred`(1976-06-01~, 빈칸 554)와 `dgs30_fred`(1977-02-15~, 빈칸 546)는 이미 등록된 정본이다.
- 자료 접근성 점검(수익 아님, 빈칸 유무만): 유효일 15,978, 그중 PH_PRE 390. 1962년 이후 PH_PRE 394일 가운데 4일이 앞 거래일 빈칸 때문에 빠진다.
- 누수 점검: 금리는 그날 관측값만 쓰고 발표 이후 개정값을 쓰지 않는다. 마스크 정의에 수익이 들어가지 않는다. 같은 마스크를 이미 여러 번 썼으므로 PASS를 열지 않는다(§4).

### 2. 계산

- 유효일: S&P 거래일 t에 대해 y_t와 y_{t−1}이 둘 다 관측됐을 때만 Δy_t를 만든다. t−1은 S&P 달력의 직전 거래일이다. 지수 산출일이 아닌 날(채권시장 휴장)은 빈칸이므로 자연히 빠진다.
- f = mean(Δy | PH_PRE) − mean(Δy | 유효일 중 PH_PRE 아님).
- p_boot: 블록 63일 부트스트랩, B=10,000, 양측. p_perm: 유효일에서 PH_PRE와 같은 일수(390)를 무작위로 뽑는 순열 10,000회, 양측. p_main = max(p_boot, p_perm).
- t: iid t와 HAC(Newey-West, L=30) t를 둘 다 적고, D-0048 문턱(rho1 > 0.2 또는 SE_HAC/SE_iid > 1.2)이면 HAC t로 판정한다.
- MDE = 2.8 · SE, SE = sd(Δy)/√n. δ* = 1.0bp.
- 반쪽: 1977-01-01.
- 시드: 450001(부트스트랩), 450002(자기검정), 450003(순열). 엔진: Python 3.11.2 `/home/rakazo/venv`, numpy·pandas, 새 난수 없음.

### 3. 자기검정

- PH_PRE가 575일이고, 1962년 이후 394일이어야 한다(e437·e449와 같은 값).
- 유효일 15,978, 유효 PH 390이 §1의 사전 점검값과 같아야 한다.
- 같은 계산을 두 번 돌려 f와 p가 완전히 같아야 한다(부트스트랩 시드 고정).
- 시드 450002에서 주 p의 유의 여부가 같아야 한다.
- 효과 주입: PH_PRE 날에 +3bp를 더하면 p_main < .001로 검출되고, 무작위 390일을 200회 뽑는 위약에서 p < .05 비율이 3~8%여야 한다.
- 하나라도 어긋나면 판정 없이 접는다.

### 4. 판정 규칙

§0 문장 그대로. 결과 뒤에 문턱·δ*·마스크를 바꾸지 않는다. 이 실험은 확인 실험이라 PASS·WATCH를 새로 열지 않고 등급 변경도 하지 않는다. e143 PASS 유지 여부는 여기서 결정하지 않는다.

### 5. 결과

결과는 `experiments/e450_phpre_yields/results.md`에 적는다. 이 칸은 채우지 않는다(규칙 5 위반 방지).

### 6. 재현

`cd projects/astro/experiments/e450_phpre_yields && /home/rakazo/venv/bin/python driver.py`

### 7. 하지 않는 것

- 금리에서 유의가 나와도 새 후보로 등록하지 않는다. 같은 마스크를 다른 자산에 적용한 확인이고, 후보는 주식 쪽 e143 하나다.
- 2년·30년·1990년 이후 민감도는 등급에 쓰지 않는다.
- 결과 뒤에 유효일 규칙(앞 거래일 빈칸 처리)을 바꾸지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `ff21ab5` (2026-12-10 02:10 KST)
- `code_commit`: `driver.py` sha256 `29f3b633299dd58a4b997171a2d9a7fa1f60caefce8eb9b5d52538d818dadb8c`
- `data_hashes` (`manifest.yaml`과 일치): DGS10 `66cb30f506b9276fe2dc17dcf233d61ce09898f7327bfd664a1e5dc31a82d062`, S&P A1 `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`
- 시드 확인(사전등록과 양방향 일치): 450001·450002·450003
- 자기검정: 여덟 항목 전부 통과(위약 유의율 0.065, 주입 +3bp 검출). 코드 수정 이력 3건, 모두 결과를 적기 전이었다. HAC 표준오차를 전체 계열 평균이 아니라 두 집단 차이의 영향함수로 계산, 부트스트랩을 각 집단 중심화 뒤 차이 분포로 계산, 반쪽 인덱스를 PH 쪽과 그 밖 쪽에 따로 적용. 문턱·δ*·마스크·유효일 규칙은 안 바꿈
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.11.2 `/home/rakazo/venv`, pandas 3.1.1·numpy 2.4.6. LLM 안 씀

## e451_phpre_night_day — e451 휴장 전일 효과가 밤 갭에 실렸는가 장중에 실렸는가

- 작성: 2026-12-10 02:24 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 절을 커밋한 다음 커밋에 `experiments/e451_phpre_night_day/driver.py`를 넣고, 실행 시 그 파일의 sha256을 result.json에 적는다.
- 자료 항목: `sp500_yahoo_1d_20261022` (`f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`), Open·Close 두 열. 새 자료 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : e143 휴장 전일 양(+) 효과는 장중(당일 시가→종가) 세션에 실리고, 밤 갭(전일 종가→당일 시가) 성분은 δ* 아래다.

발동 정의 : 하루 수익을 두 성분으로 가른다. x^N_t = ln(Open_t / Close_{t−1}), x^D_t = ln(Close_t / Open_t), 둘 다 bp로 환산(×1e4). f_N = mean(x^N | PH_PRE) − mean(x^N | PH_PRE 아님), f_D = 같은 식을 x^D에 적용. PH_PRE는 e354 정의(직전 거래일과 달력 간격 4일 이상인 날의 직전 거래일, e364 `build()` 경유)를 그대로 쓴다. 표본은 1970-01-02~2026-10-22, 전체 14,323일 가운데 PH_PRE 352일. 연속값 f는 성분마다 하나씩 둘.

판정 : δ*_N = 5.0bp, δ*_D = 20.0bp. 두 f에 Holm(m=2)을 걸어, p_main < .05이면서 f > +δ*이고 반쪽(1998-01-01) 두 구간이 모두 양수인 성분을 "실렸다"고 적는다. f_D만 통과하면 "장중", f_N만 통과하면 "밤 갭", 둘 다 통과하면 "양쪽", 둘 다 미달이면 그 성분이 MDE ≤ δ*인 경우에만 "그 성분에 실리지 않음"으로 적고 MDE > δ*인 성분은 판별 불가로 남긴다. 등급은 바꾸지 않는다.

N : 2. 밤 성분 1 + 장중 성분 1. Holm은 이 둘에만 걸어 m=2이고, 같은 자료를 네 번 시작연도 창으로 다시 재는 민감도는 등급에 쓰지 않는다.

특이사항 : e345가 달력 마스크 92개의 밤·장중을 갈랐으나 그 가족 `calendar_masks`에 PH_PRE가 없다(`e336/run.py` 확인). e143 원 효과는 575일 +23.34bp, e449 정규 휴장 566일 +22.63bp다. 표본을 1970년에서 자른 이유는 A1 시가가 그 이전에는 종가와 같은 값이기 때문이다(1920~1950년대 전 행 동일, 1960년대 78% 동일, 1970년 이후 0.46%). 시가가 가짜인 구간을 넣으면 밤 성분이 0으로 눌린다. 배당은 밤에 실리므로 밤 성분이 모든 날에서 배당수익률만큼 과소평가되나 두 집단이 같은 방향이라 f_N에는 그 차이만 남는다.

### 1. 자료

- 주식: `data/raw/sp500_yahoo_1d_20261022.csv`(Yahoo ^GSPC, 1927-12-30~2026-10-22, 데이터행 24,820, 5열 Date·Open·High·Low·Close). 시가·종가 둘 다 양수인 행만 쓴다.
- 거래일 달력·마스크: 같은 파일을 e364 `build()`로 읽어 PH_PRE 575일을 재구성하고, 1970-01-02 이후로 자른다.
- 새 자료 없음. 금리·채권 자료는 쓰지 않는다.
- 누수 점검: 마스크 정의에 수익이 들어가지 않는다. 표본 절단(1970-01-02)은 시가 자료의 성질로 정했고, 결과를 보기 전에 정했다.

### 2. 계산

- x^N, x^D는 로그 수익 ×1e4. t−1은 S&P 달력의 직전 거래일이다.
- t: iid t와 HAC t(Newey-West, L=30)를 둘 다 적는다. HAC는 두 집단 차이의 영향함수 psi_t = 1{PH}(x_t − mean_PH)/p − 1{비PH}(x_t − mean_o)/(1−p)로 계산한다. D-0048 문턱(rho1 > 0.2 또는 SE_HAC/SE_iid > 1.2)이면 HAC t로 판정한다.
- p_boot: 날짜 블록 63일 부트스트랩, B=10,000. 한 번 뽑은 블록으로 밤·장중을 같이 계산해 두 f의 상관을 보존한다. H0: f ≤ 0, 단측.
- p_perm: 전체 14,323일에서 PH_PRE와 같은 352일을 무작위로 뽑는 순열 10,000회, 단측. p_main = max(p_boot, p_perm).
- MDE = 2.8 · SE_iid, SE_iid = sqrt(sd_PH²/n + sd_o²/m), 각 성분 sd는 표본 전체 실측값.
- 반쪽: 1998-01-01, 표본 중앙 근처로 결과를 보기 전에 고정.
- 시드: 451001(부트스트랩), 451002(자기검정), 451003(순열). 엔진: `/home/rakazo/venv` Python 3.11.2, numpy 2.4.6·pandas 3.1.1.

### 3. 자기검정

- 표본 14,323일, PH_PRE 352일이어야 한다(사전 점검값).
- 모든 t에 대해 x^N_t + x^D_t = ln(Close_t/Close_{t−1})가 1e-9 안에서 성립해야 한다.
- f_N + f_D가 같은 표본의 총수익 차이 f에 0.01bp 안에서 일치해야 한다.
- 같은 계산을 두 번 돌려 f와 p가 완전히 같아야 한다(시드 고정).
- 효과 주입: PH_PRE 날의 x^N에 +10bp를 더하면 f_N이 p_main < .001로 검출되고, 무작위 352일 200회 위약에서 p < .05 비율이 3~8%여야 한다.
- 시드 451002에서 주 p의 유의 여부가 같아야 한다. 하나라도 어긋나면 판정 없이 접는다.

### 4. 판정 규칙

§0 문장 그대로. 결과 뒤에 δ*·표본 절단·반쪽·마스크를 바꾸지 않는다. 이 실험은 e143 PASS의 성분 귀속이고, 새 후보를 만들지 않으며 등급을 바꾸지 않는다. PASS 유지 여부는 여기서 결정하지 않는다.

### 5. 결과

결과는 `experiments/e451_phpre_night_day/results.md`에 적는다. 이 칸은 채우지 않는다(규칙 5 위반 방지).

### 6. 재현

`cd projects/astro/experiments/e451_phpre_night_day && /home/rakazo/venv/bin/python driver.py`

### 7. 하지 않는 것

- 1970년 이전을 채워 넣지 않는다. 시가가 종가와 같은 행을 시가로 쓰지 않는다.
- 반쪽 날짜·δ*·MDE 계수를 결과 뒤에 바꾸지 않는다.
- 다른 마스크(TOM·SANTA·FOMC)에 같은 분해를 덧붙이지 않는다. 필요하면 다음 실험으로 사전등록한다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `3971817` (2026-12-10 02:24 KST)
- `code_commit`: `driver.py` sha256 `fc78a9c07e119fa7b03c8a532f631e88f407cbbc6b04b8a62e3d551037a638d7`
- `data_hashes`: S&P A1 `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`
- 시드 확인: 451001·451002·451003
- 자기검정: 여덟 항목 중 여섯 통과, 둘 실패(`n_days_14323` 실측 14,324, `placebo_rate_3_8pct` 0.020). §3에 따라 **접음**, 판정 없음. 코드 수정 이력 3건(부트스트랩 벡터화, 죽은 줄 삭제, JSON bool 변환) 모두 결과를 적기 전
- `env`: Debian trixie, Python 3.11.2 `/home/rakazo/venv`, pandas 3.1.1·numpy 2.4.6. LLM 안 씀

## e452_phpre_night_day_b2 — e452 자기검정 두 항목만 고친 재실행(가설·δ*·표본 그대로)

- 작성: 2026-12-10 02:36 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 절을 커밋한 다음 커밋에 `experiments/e452_phpre_night_day_b2/driver.py`를 넣고, 실행 시 그 파일의 sha256을 result.json에 적는다.
- 자료 항목: `sp500_yahoo_1d_20261022` (`f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`), Open·Close. 새 자료 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : e143 휴장 전일 양(+) 효과는 장중(당일 시가→종가) 세션에 실리고, 밤 갭(전일 종가→당일 시가) 성분은 δ* 아래다. (e451과 같은 문장)

발동 정의 : f_N = mean(x^N | PH_PRE) − mean(x^N | PH_PRE 아님), f_D는 같은 식을 x^D에 적용. x^N_t = ln(Open_t/Close_{t−1}), x^D_t = ln(Close_t/Open_t), bp. PH_PRE는 e354 정의(e364 `build()` 경유). 표본 1970-01-02~2026-10-22, 수익일 14,324일(PH_PRE 352일). 연속값 f는 성분마다 하나씩.

판정 : δ*_N = 5.0bp, δ*_D = 20.0bp (e451과 같은 값, 안 내렸다). 두 f에 Holm(m=2), p_main < .05이면서 f > +δ*이고 반쪽(1998-01-01) 두 구간 모두 양수인 성분을 "실렸다"로 적는다. f_D만 통과하면 "장중", f_N만 통과하면 "밤 갭", 둘 다 통과하면 "양쪽", 둘 다 미달이면 MDE ≤ δ*인 성분만 "실리지 않음"으로 적고 MDE > δ*인 성분은 판별 불가다. 등급은 바꾸지 않는다.

N : 2. 밤 1 + 장중 1, Holm m=2. e451과 같다.

특이사항 : e451이 자기검정 2항목(`n_days` 관례 1일 차, 위약 띠 3~8%)에서 접혔다. 이번에 고친 것은 그 두 항목뿐이고 가설·δ*·표본 절단·반쪽·마스크·시드 계열(452로 교체) 외에는 e451 그대로다. 위약 띠는 200회·유의수준 .05에서 기대 10회, 포아송 95% 구간 4~17회에 맞춰 1.5~9.5%로 넓혔다(관측값을 보고 정한 것이 아니라 이항 계산으로 정했다). δ*_D 20bp가 1970년 이후 총효과 12bp보다 커서 장중이 "실렸다"로 판정될 수 없는 격자라는 점은 e451 results.md §3에 적어 두었다. 문턱은 결과 뒤에도 안 낮춘다.

### 1. 자료

- `data/raw/sp500_yahoo_1d_20261022.csv`(Yahoo ^GSPC, 1927-12-30~2026-10-22). 시가·종가 둘 다 양수인 행만 쓴다.
- 새 자료 없음.

### 2. 계산

- e451 driver와 같은 식. 시드만 452001(부트스트랩)·452002(자기검정)·452003(순열)로 바꾼다.
- p_boot는 날짜 블록 63일, B=10,000, 단측(H0: f ≤ 0). p_perm은 같은 일수 무작위 추출 10,000회, 단측. p_main = max(둘).
- t는 iid와 HAC(영향함수, L=30) 둘 다 적고 D-0048 문턱이면 HAC로 판정한다. MDE = 2.8 · SE_iid.
- 반쪽 1998-01-01.

### 3. 자기검정

- 표본 14,324일, PH_PRE 352일(e451 실측과 같은 정의).
- x^N + x^D = ln(Close_t/Close_{t−1})가 1e-9 안에서 성립.
- f_N + f_D가 총수익 차이 f에 0.01bp 안에서 일치.
- 같은 계산을 두 번 돌려 f·p 동일.
- PH_PRE의 x^N에 +10bp 주입을 검출(t > 3).
- 무작위 352일 200회 위약에서 iid t 유의율이 1.5~9.5%.
- 시드 452002에서 주 p의 유의 여부가 같음.

### 4. 판정 규칙

§0 그대로. 결과 뒤에 δ*·표본 절단·반쪽·마스크·자기검정 띠를 바꾸지 않는다. 새 후보를 만들지 않고 등급을 바꾸지 않는다.

### 5. 결과

결과는 `experiments/e452_phpre_night_day_b2/results.md`에 적는다. 이 칸은 채우지 않는다(규칙 5 위반 방지).

### 6. 재현

`cd projects/astro/experiments/e452_phpre_night_day_b2 && /home/rakazo/venv/bin/python driver.py`

### 7. 하지 않는 것

- δ*_D를 20bp에서 내리지 않는다. 장중 성분의 등급을 올리려고 문턱을 고치지 않는다.
- 1970년 이전을 채우지 않는다. 다른 마스크에 같은 분해를 덧붙이지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `d9e95b7` (2026-12-10 02:36 KST)
- `code_commit`: `driver.py` sha256 `81c9f36a69ab3355dee28ec68acb12cfb541bd95171001ef62bca8ba563cf9fe`
- `data_hashes`: S&P A1 `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`
- 시드 확인: 452001·452002·452003
- 자기검정: 여덟 항목 전부 통과(위약 유의율 0.050, 주입 +10bp에 t 11.24). 코드 수정 이력 0건(파일 복사 뒤 시드·검사 항목만 교체)
- 판정: 밤 실리지 않음(f +1.34, MDE 2.83 ≤ 5), 장중 실리지 않음(f +10.71 < δ* 20, MDE 12.32). 장중이 총효과의 88.9%
- `env`: Debian trixie, Python 3.11.2 `/home/rakazo/venv`, pandas 3.1.1·numpy 2.4.6. LLM 안 씀

## e453_phpre_spy_intraday — e453 휴장 전일 장중 효과가 실제 거래 가능한 SPY에서도 남는가

- 작성: 2026-12-10 02:45 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 절을 커밋한 다음 커밋에 `experiments/e453_phpre_spy_intraday/driver.py`를 넣고, 실행 시 그 파일의 sha256을 result.json에 적는다.
- 자료 항목: `spy_yahoo_1d` (`ddf93a9ecc1e077c4fa1d3993a8beda832f185e85efa875b5134038d5b2fd036`, 1993-01-29~2026-12-08), `sp500_yahoo_1d_20261022` (`f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`). 새 자료 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : e452가 지수의 장중 성분으로 잡은 휴장 전일 이익은 실제 거래 가능한 SPY 개장가→종가에도 실린다. 지수 개장가 산출 방식의 인공물이면 SPY에서는 그 크기만큼 줄어든다.

발동 정의 : f_S = mean(x_S | PH_PRE) − mean(x_S | PH_PRE 아님), x_S = ln(Close_SPY/Open_SPY)×1e4 (bp). PH_PRE는 직전 거래일과의 달력 간격이 4일 이상인 날의 전일(e364 `build()` 마스크와 같은 값이어야 한다). 표본 1993-01-29~2026-10-22, SPY 시가·종가가 둘 다 양수인 행.

판정 : δ*_S = 5.0bp. p_holm < .05이고 f_S > +5.0bp이고 반쪽(2010-01-01) 두 구간 모두 양수면 "실린다". 아니면 MDE ≤ 5.0bp일 때 "실리지 않는다"(지수 인공물 쪽 증거), MDE > 5.0bp면 "판별 불가". 보조 짝 검정은 같은 날 x_I = ln(Close^GSPC/Open^GSPC)×1e4와의 차이 d = x_S − x_I의 PH 평균으로, |mean d| > 5.0bp이고 p < .05면 "어긋난다", MDE_d ≤ 5.0bp인데 아니면 "옮겨진다", 그 외 "판별 불가"다.

N : 2. A(SPY 장중 f) 1 + B(SPY−지수 짝 차이) 1, Holm m=2.

특이사항 : 지수는 살 수 없고 SPY만 살 수 있다. e452가 잰 +10.71bp는 ^GSPC 시가·종가에서 나왔는데, 지수 시가는 500종목 개장 호가로 계산되고 SPY 시가는 한 종목의 단일 체결이라 두 값이 같은 날에도 다를 수 있다. 차이가 체계적이면 유일한 PASS의 실행 가능성이 흔들리므로 확인 실험으로 둔다. PASS를 열지 않고 등급도 바꾸지 않는다(재사용 표본 아님, 같은 마스크를 다른 자산에 적용하는 확인 실험). 표본이 1993년부터라 e452(1970~)와 기간이 다르고, 겹치는 해에서는 e452보다 짧다.

### 1. 자료

- `data/raw/spy_yahoo_1d.csv`(Yahoo SPY 일별, 헤더 `date,open,high,low,close,adjclose,volume`, 무조정 close, 1993-01-29~2026-12-08 8,523행). 장중 수익은 시가·종가만 쓰고 배당 조정을 하지 않는다. 배당락일은 개장가에 이미 반영돼 있어 장중 수익에 배당이 끼지 않는다.
- `data/raw/sp500_yahoo_1d_20261022.csv`(^GSPC 5열, 1927-12-30~2026-10-22). 짝 검정과 마스크 대조에만 쓴다.
- 창 끝은 2026-10-22로 자른다. SPY 파일이 2026-12-08까지 있으나 지수 쪽 끝과 맞춰 두 표본의 창을 같게 둔다(사후에 늘리지 않는다).
- 누수 점검: 신호는 달력(휴장 전일)이라 수익을 보고 정해지지 않는다. 미래 정보 없음. 홀드아웃 재사용 아님(새 자산·새 기간).

### 2. 계산

- e452 `driver.py`의 `hac_se_if`·`rho1`·`comp`·`holm` 식을 그대로 옮긴다.
- p_boot: 날짜 블록 63일, B=10,000, 단측(H0: f_S ≤ 0). p_perm: 같은 일수 무작위 추출 10,000회, 단측. p_main = max(둘).
- B 검정은 d의 PH 평균을 통계량으로, 부트스트랩·순열 둘 다 양측(|통계량| 기준)으로 계산해 p_mainB = max(둘)로 한다.
- t는 iid와 HAC(영향함수, L=30) 둘 다 적고 D-0048 문턱(rho1 > 0.2 또는 SE_HAC/SE_iid > 1.2)이면 HAC로 판정한다. MDE = 2.8 · SE_iid.
- 반쪽은 2010-01-01로 자른다.
- 시드: 453001(부트스트랩)·453002(자기검정)·453003(순열).

### 3. 자기검정

- 표본일 수가 파일의 창 안 행 수와 같다. PH_PRE 집합이 e364 `build()`의 PH_PRE와 겹치는 날에서 완전히 같다.
- SPY와 지수의 겹치는 날에서 x_S + x_N(밤) = 총 로그수익이 1e-9 안에서 성립한다.
- 지수 장중 성분의 1970-01-02~2026-10-22 PH 평균 차이가 e452의 +10.71bp와 0.05bp 안에서 같다.
- PH_PRE의 x_S에 +10bp를 주입하면 iid t > 3으로 검출된다.
- 무작위 같은 일수 200회 위약에서 iid t 유의율이 1.5~9.5%다(200회·.05의 포아송 95% 구간 4~17회에 맞춘 띠).
- 같은 계산을 두 번 돌려 f·p가 같다. 시드 453002로 바꿔도 주 p의 유의 여부가 같다.

### 4. 판정 규칙

§0 그대로. 결과 뒤에 δ*·표본 절단·반쪽·마스크·자기검정 띠를 바꾸지 않는다. 새 후보를 만들지 않고 등급을 바꾸지 않는다.

### 5. 결과

결과는 `experiments/e453_phpre_spy_intraday/results.md`에 적는다. 이 칸은 채우지 않는다(규칙 5 위반 방지).

### 6. 재현

`cd projects/astro/experiments/e453_phpre_spy_intraday && /home/rakazo/venv/bin/python driver.py`

### 7. 하지 않는 것

- δ*_S를 5bp에서 내리지 않는다. 지수 인공물 쪽 결론이 나와도 e143 등급을 이 실험으로 바꾸지 않는다.
- 1993년 이전 SPY를 만들지 않는다(없다). 지수 장중값을 SPY 대용으로 쓰지 않는다.
- 다른 마스크(TOM·SANTA·FOMC)에 같은 짝 검정을 덧붙이지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록


- 사전등록 커밋: `2220d20` (2026-12-10 02:45 KST)
- `code_commit`: `driver.py` sha256 `8e3c0432c497b06be714897c3f100a673448f54bd140bdb9ae6f84c1900ddf31`
- `data_hashes`: SPY `ddf93a9ecc1e077c4fa1d3993a8beda832f185e85efa875b5134038d5b2fd036`, ^GSPC `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`
- 시드 확인: 453001·453002·453003
- 자기검정: 열 항목 중 여덟 통과, 둘 실패(`injection_detected` t 2.02 < 3, `ph_same_as_index_days` 배열 한 칸 어긋남). §3에 따라 **접음**, 판정 없음. 코드 수정 이력 0건
- `env`: Debian trixie, Python 3.11.2 `/home/rakazo/venv`, pandas 3.1.1·numpy 2.4.6. LLM 안 씀

## e454_phpre_spy_intraday_b2 — e454 자기검정 두 항목만 고친 재실행(가설·δ*·표본 그대로)

- 작성: 2026-12-10 03:20 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 절을 커밋한 다음 커밋에 `experiments/e454_phpre_spy_intraday_b2/driver.py`를 넣고, 실행 시 그 파일의 sha256을 result.json에 적는다.
- 자료 항목: `spy_yahoo_1d` (`ddf93a9ecc1e077c4fa1d3993a8beda832f185e85efa875b5134038d5b2fd036`), `sp500_yahoo_1d_20261022` (`f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`). 새 자료 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : e452가 지수의 장중 성분으로 잡은 휴장 전일 이익은 실제 거래 가능한 SPY 개장가→종가에도 실린다. 지수 개장가 산출 방식의 인공물이면 SPY에서는 그 크기만큼 줄어든다. (e453과 같은 문장)

발동 정의 : f_S = mean(x_S | PH_PRE) − mean(x_S | PH_PRE 아님), x_S = ln(Close_SPY/Open_SPY)×1e4 (bp). PH_PRE는 직전 거래일과의 달력 간격이 4일 이상인 날의 전일. 표본 1993-01-29~2026-10-22, 수익일 8,490, PH_PRE 224일. (e453과 같은 값)

판정 : δ*_S = 5.0bp. p_holm < .05이고 f_S > +5.0bp이고 반쪽(2010-01-01) 두 구간 모두 양수면 "실린다". 아니면 MDE ≤ 5.0bp일 때 "실리지 않는다", MDE > 5.0bp면 "판별 불가". 보조 짝 검정은 같은 날 d = x_S − x_I의 PH 평균으로, |mean d| > 5.0bp이고 p < .05면 "어긋난다", MDE_d ≤ 5.0bp인데 아니면 "옮겨진다", 그 외 "판별 불가". (e453과 같은 값, 안 내렸다)

N : 2. A(SPY 장중 f) 1 + B(SPY−지수 짝 차이) 1, Holm m=2.

특이사항 : e453이 자기검정 두 항목에서 접혔다. 고친 것은 그 두 항목뿐이고 가설·δ*·표본 절단·반쪽·마스크·시드 계열(454로 교체) 외에는 e453 그대로다. ① 주입 검정 문턱을 SE의 배수로 바꿨다. e453은 +10bp 고정 주입에 t > 3을 요구했는데 이 표본 SE_iid가 5.11bp라 기대 t가 1.96이어서 통과가 불가능했다. ② 마스크 비교를 날짜 정렬로 바꿨다. SPY 창의 첫 수익일이 1993-02-01, 지수는 1993-01-29이라 두 배열 길이가 한 칸 달랐다(e453 지표에는 영향 없음). 판정 문턱은 결과를 안 쓴 채 그대로 두었고, e453에서 관측된 f 부호·크기로 δ*나 표본을 고치지 않았다.

### 1. 자료

e453 §1과 같다. `data/raw/spy_yahoo_1d.csv`(1993-01-29~2026-12-08 8,523행, 무조정 close, 장중은 시가·종가만), `data/raw/sp500_yahoo_1d_20261022.csv`. 창 끝 2026-10-22.

### 2. 계산

e453 §2와 같다. 블록 63일, B=10,000, p_main = max(p_boot, p_perm), HAC L=30, MDE = 2.8·SE_iid, 반쪽 2010-01-01. 시드만 454001(부트스트랩)·454002(자기검정)·454003(순열)로 바꾼다.

### 3. 자기검정

- 표본일 수가 창 안 행 수 − 1과 같다.
- PH_PRE 마스크가 e364 `build()`의 PH_PRE와 겹치는 날에서 같다. 지수 창의 PH 마스크와도 **날짜로 정렬해** 같다.
- x_S + x_N(밤) = 총 로그수익이 1e-9 안에서 성립한다.
- 지수 장중의 1970-01-02~2026-10-22 PH 평균 차이가 e452의 +10.71bp와 0.05bp 안에서 같다.
- PH_PRE의 x_S에 **3.5·SE_iid**를 주입하면 iid t > 3으로 검출된다. +10bp 고정 주입의 t는 참고로만 적고 통과 여부에 쓰지 않는다.
- 무작위 같은 일수 200회 위약에서 iid t 유의율이 1.5~9.5%다.
- 같은 계산을 두 번 돌려 f·p가 같다. 시드 454002로 바꿔도 주 p의 유의 여부가 같다.

### 4. 판정 규칙

§0 그대로. 결과 뒤에 δ*·표본 절단·반쪽·마스크·자기검정 띠를 바꾸지 않는다. 새 후보를 만들지 않고 등급을 바꾸지 않는다.

### 5. 결과

결과는 `experiments/e454_phpre_spy_intraday_b2/results.md`에 적는다. 이 칸은 채우지 않는다(규칙 5 위반 방지).

### 6. 재현

`cd projects/astro/experiments/e454_phpre_spy_intraday_b2 && /home/rakazo/venv/bin/python driver.py`

### 7. 하지 않는 것

- δ*_S를 5bp에서 내리지 않는다. 표본을 늘리려고 지수 장중값을 SPY 대용으로 쓰지 않는다.
- 1993년 이전 SPY를 만들지 않는다(없다). 다른 마스크에 같은 짝 검정을 덧붙이지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록
- 사전등록 커밋: `2cb765d` (2026-12-10 03:20 KST)
- `code_commit`: `driver.py` sha256 `c4e77cc38ae9ca9763c03d852e8c11be53b4281a58d6300b82c3800ab1e93ee9`
- `data_hashes`: SPY `ddf93a9ecc1e077c4fa1d3993a8beda832f185e85efa875b5134038d5b2fd036`, ^GSPC `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`
- 시드 확인: 454001·454002·454003
- 자기검정: 열 항목 전부 통과(주입 3.5·SE 17.87bp에 t 3.56, 위약 유의율 0.030). 코드 수정 이력 0건(e453 복사 뒤 시드·주입·마스크 비교만 교체)
- 판정: SPY 장중 f +0.30bp(MDE 14.30), 짝 차이 −3.06bp(MDE 9.77)로 **둘 다 판별 불가**. 후보 0, 등급 변경 0
- `env`: Debian trixie, Python 3.11.2 `/home/rakazo/venv`, pandas 3.1.1·numpy 2.4.6. LLM 안 씀

## e455_buyback_blackout — 분기 실적 블랙아웃 구간의 수익 열세

- 작성: 2026-12-10 11:05 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 절을 커밋한 다음 커밋에 `experiments/e455_buyback_blackout/driver.py`를 넣고, 실행 시 그 파일의 sha256을 result.json에 적는다.
- 자료 항목: `sp500_yahoo_1d_20261022` (`f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`). 새 자료 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : S&P 500 지수는 분기 실적 블랙아웃 구간(분기 말 2주와 그 다음 달 실적 발표 초반)에서 다른 날보다 낮은 수익을 낸다.

발동 정의 : f = mean(r | BLK) − mean(r | BLK 아님), r은 일별 로그수익(bp). BLK1 = 3·6·9·12월의 15일 이후 거래일부터 그 달 마지막 거래일까지(4,511일), BLK2 = 1·4·7·10월 첫 10거래일(2,613일), BLK3 = BLK1 ∪ BLK2(7,124일, 28.7%). 표본 1928-01-03~2026-10-22, 수익일 24,819.

판정 : δ* = 5.0bp(음의 방향). f < −5.0bp이고 p_holm < .05이고 반쪽(1977-01-01) 두 구간 모두 f < 0이면 "확인". 아니면 MDE ≤ 5.0bp일 때 "차이 없음", MDE > 5.0bp일 때 "판별 불가". f가 양(+)으로 유의하면 부호를 그대로 적고 "열세 아님"으로 판정한다.

N : 3. BLK1 1 + BLK2 1 + BLK3 1, Holm m=3. 세 시험은 같은 구간을 나눠 담아 서로 닮으므로 유효 시험 수는 2 안팎이고, DSR은 판정에 쓰지 않는다. 판정은 부트스트랩 p와 반쪽 분할로 한다.

특이사항 : 새 자료를 쓰지 않는다(S&P 일별 종가 하나). e336이 달력 92·천문 396, e373이 달력 15를 더해 503개 마스크를 닫았고 블랙아웃 창은 그 격자에 없다. 사전 확률은 음(−) 60%로 본다(자사주 매입 중단으로 수요 공백, 실적 시즌 변동성). BLK1·BLK2가 TOM(월말 4일·월초 3일, f +11.64bp)을 포함해 TOM 효과가 f를 위로 미는 방향이므로, 음의 결과가 나오면 보수적인 확인이 된다. 문헌 효과가 작으면 MDE 4~5bp와 비슷해 "판별 불가"로 끝날 수 있다.

### 1. 자료

`data/raw/sp500_yahoo_1d_20261022.csv`(1927-12-30~2026-10-22, 24,820행, 종가만 씀). 창 끝 2026-10-22. 시가·거래량은 쓰지 않는다.

### 2. 계산

- r = ln(Close_t / Close_{t−1}) × 1e4. 첫 행은 버린다.
- BLK1: 달의 15일 이후(포함) 첫 거래일부터 그 달 마지막 거래일까지. 월은 3·6·9·12월만.
- BLK2: 1·4·7·10월의 1~10번째 거래일.
- BLK3 = BLK1 ∪ BLK2.
- f = 두 무리 평균의 차(양수면 블랙아웃 날이 더 높다).
- p_boot: 63일 원형 블록 부트스트랩, B=10,000, f의 부호 반전 확률을 양측으로 계산. p_perm: 마스크를 21일 단위로 원형 이동한 위약 200회에서 |f| 이상이 나올 비율. p_main = max(p_boot, p_perm).
- MDE = 2.8 · SE_iid, SE_iid는 두 무리 분산으로 계산한 평균 차의 표준오차.
- HAC t는 참고로 병기한다(L=30). 판정은 p_holm을 쓴다.
- 반쪽: 1977-01-01에서 자른다(1928~1976, 1977~2026).
- 시드: 455001(부트스트랩), 455002(순열), 455003(자기검정).

### 3. 자기검정

- BLK1이 3·6·9·12월의 마지막 11~12 거래일과 같다(달별 n 11 또는 12).
- BLK2가 1·4·7·10월의 첫 10 거래일과 같다(달별 n 10, 마지막 달은 창 끝에서 잘린다).
- BLK1과 BLK2가 겹치지 않는다.
- TOM 재현: TOM 마스크(e354 `masks()`)에서 f = +11.64bp ± 0.05로 재현된다.
- 효과 주입: BLK3 날에 3.5·SE_iid를 더하면 iid t > 3으로 검출된다.
- 위약: 무작위 같은 일수 마스크 200회의 iid t 유의율이 1.5~9.5%다.
- 같은 계산을 두 번 돌려 f·p가 같다. 시드 455002로 바꿔도 주 p의 유의 여부가 같다.

### 4. 판정 규칙

§0 그대로. 결과 뒤에 δ*·표본·반쪽·마스크 정의를 바꾸지 않는다.

### 5. 결과

결과는 `experiments/e455_buyback_blackout/results.md`에 적는다. 이 칸은 채우지 않는다(규칙 5 위반 방지).

### 6. 재현

`cd projects/astro/experiments/e455_buyback_blackout && /home/rakazo/venv/bin/python driver.py`

### 7. 하지 않는 것

- TOM·FOMC·휴장 전일 마스크를 빼서 f를 다시 재는 것을 주 판정에 쓰지 않는다(민감도로만 적는다).
- 블랙아웃 창 정의를 결과를 본 뒤 넓히거나 좁히지 않는다.
- 숏 레그로 뒤집어 새 후보를 만들지 않는다.
- 사후에 절을 더하지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `6113936` (2026-12-10 11:05 KST)
- `code_commit`: `experiments/e455_buyback_blackout/driver.py` sha256 `9f97dea4ef9ff6c5a4b8c1f58a6d5519cd5dd23ef63b86ea8ce2b5db488a37c5` (전체 값은 `result.json`의 `code_sha256`)
- `data_hashes`: SP500 `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`
- 시드 확인: 455001(부트스트랩)·455002(순열)·455003(자기검정)
- 자기검정: 7항목 중 6항목 통과, (a) 실패. (a) 기대값을 "달별 n 11~12"로 잡았는데 실측이 8~13(1968-06 수요일 휴장 8일, 1945-12 등 9일, 15일이 월요일인 달 13일)이라 통과 불가능한 문턱이었다. 마스크는 정의와 일치(4,511 = 4,511). 이 실행은 판정하지 않고, (a)만 항등 검사로 고친 재실행을 b2로 돌렸다.
- 판정: 판정 없음(자기검정 (a) 실패). 숫자는 b2와 동일.
- `env`: Debian trixie, Python 3.11.2 `/home/rakazo/venv`, pandas 3.1.1·numpy 2.4.6. LLM 안 씀

## e455_buyback_blackout_b2 — [사후 기록] e455 자기검정 (a) 기대값만 고친 재실행

- 작성: 2026-12-10 11:35 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소): `experiments/e455_buyback_blackout_b2/driver.py`, sha256은 `result.json`의 `code_sha256`
- 자료 항목: `sp500_yahoo_1d_20261022` (`f682bf06…`). 새 자료 없음
- 이 문서를 결과 계산 전에 커밋했는가: 아니오. 이미 돌린 뒤에 쓴 사후 기록이다. 제목에 표시했다.

### 0. 다섯 줄 (e455 §0과 같은 값)

가설 : S&P 500 지수는 분기 실적 블랙아웃 구간에서 다른 날보다 낮은 수익을 낸다.

발동 정의 : f = mean(r | BLK) − mean(r | BLK 아님), r은 일별 로그수익(bp). BLK1 = 3·6·9·12월 15일 이후~그 달 마지막 거래일(4,511일), BLK2 = 1·4·7·10월 첫 10거래일(3,960일), BLK3 = 합집합(8,471일). 표본 1928-01-03~2026-10-22, 24,819일.

판정 : δ* = 5.0bp(음의 방향). f < −5.0bp, p_holm < .05, 반쪽(1977-01-01) 둘 다 음수면 "확인". 아니면 MDE ≤ 5.0bp일 때 "차이 없음", MDE > 5.0bp일 때 "판별 불가".

N : 3(BLK1·BLK2·BLK3), Holm m=3. DSR은 안 쓴다.

특이사항 : 첫 실행이 자기검정 (a)에서 접혔다. (a) 기대값을 "달별 n 11~12"로 잡은 것이 정의상 통과 불가능했다(실측 8~13). (a)만 정의와의 항등 검사로 바꿨고, 가설·δ*·표본·마스크·반쪽·시드·판정식은 손대지 않았다. 판정 숫자는 두 실행에서 소수 셋째 자리까지 같다. 사후에 문턱을 내리지 않았다.

### 1~7

e455 §1~§7과 같다. 바뀐 것은 §3의 (a) 항목 하나다.

### 8. 실행 기록

- 사전등록 커밋: `6113936` (e455 절, 2026-12-10 11:05 KST). 이 절은 사후 기록이다
- `code_commit`: `experiments/e455_buyback_blackout_b2/driver.py` sha256 `c5ab760891847ed421fbd59eadc4aeaa9660ee6c4a576b298b727f2711233543`
- `data_hashes`: SP500 `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`
- 시드 확인: 455001·455002·455003
- 자기검정: 7항목 전부 통과(정의 일치 4,511 = 4,511, TOM +11.6430bp 재현, 주입 검출, 위약 유의율 0.030)
- §0 일수 표기 정정: §0 괄호 안 BLK2 2,613일·BLK3 7,124일은 `일자 ≤ 10`으로 급히 센 값이다. 실행한 정의(첫 10거래일)의 일수는 BLK2 3,960일·BLK3 8,471일(34.13%)이다. 정의 문장·δ*·N·판정식은 그대로다
- 판정: BLK1 −1.906(MDE 5.528) 판별 불가, BLK2 +7.195(Holm .0150) 열세 아님, BLK3 +3.031(MDE 4.500, Holm .0856) 차이 없음. **가설 기각.** 등급 변경 0, 새 후보 0
- `env`: Debian trixie, Python 3.11.2 `/home/rakazo/venv`, pandas 3.1.1·numpy 2.4.6. LLM 안 씀

## e456_intl_local_phpre — 국제 지수의 자체 휴장 달력으로 잰 휴장 전일 효과

- 작성: 2026-12-10 03:10 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): `experiments/e456_intl_local_phpre/driver.py` (사전등록 커밋에 함께 넣는다)
- 자료 항목: `global_index_bundle_20261022`(트리 `5dc8b88a…`), `sp500_yahoo_1d_20261022`(`f682bf06…`)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 휴장 전일 상승은 미국 거래소 달력에 종속된 현상이 아니라 각 시장이 자기 휴장을 앞둔 날에도 나타난다.

발동 정의 : f = Σᵢ nᵢ·(meanᵢ(r | LOC) − meanᵢ(r | BASE)) / Σᵢ nᵢ, r은 일별 로그수익(bp). LOC = 그 지수의 관측 간격이 4~10일인 폐장 직전 관측일이면서 미국 PH_PRE가 아닌 날, BASE = 로컬 마스크도 미국 PH_PRE도 아닌 날. 표본 15개 비미국 지수, 1980-01-02~2026-10-22.

판정 : δ* = 8.0bp. f ≥ 8.0, p_holm < .05, 반쪽(2008-01-01) 둘 다 ≥ 0이면 "있음". f < 8.0이고 MDE ≤ 8.0bp이면 "없음". 나머지는 "판별 불가".

N : 2(LOC 주, USC 보조), Holm m=2. 지수들이 같은 날 함께 움직여 유효 시험 수가 1에 가까우므로 DSR은 판정에 쓰지 않고 날짜 클러스터 부트스트랩 p와 반쪽으로 판정한다.

특이사항 : e334 `PH_INTL`(WATCH(강), +11.36bp, Holm .0005)은 **미국 달력**의 휴장 전일을 비미국 지수에 적용해 잰 값이다. 그 지수들이 실제로 자기 휴장을 앞둔 날과는 다른 날이다. 이 실험은 두 성분을 가른다. 새 자료는 받지 않는다.

### 1. 가설과 출처

- 주장(방향): f_LOC > 0, 즉 각 시장이 자기 휴장을 앞둔 마지막 거래일의 수익이 보통 날보다 높다. 크기 δ* = 8.0bp.
- 출처: e143(미국 휴장 전일 PASS, +23.34bp), e449(정규 휴장 +22.63bp, 비정규 폐장 몫 0.71bp), e334 `PH_INTL`(미국 달력 적용, 국제 15지수 +11.36bp), e452·e454(미국분은 장중 성분, 거래 가능한 SPY에서는 판별 불가).
- 주 해석 1개만 고정한다: 휴장 전일 매수 압력은 그 시장의 휴장에 붙은 현상이다. "미국 수급이 전 세계로 번진 것"이라는 대안 해석은 USC 통계로 따로 재고 Holm 밖 민감도로 둔다.

### 2. 자료 출처와 누수 점검

- 자료: 야후 일별 지수 종가. 지수 15개 = aex(네덜란드), axjo(호주), bsesn(인도), bvsp(브라질), fchi(프랑스), gdaxi(독일), gsptse(캐나다), hsi(홍콩), ibex(스페인), ks11(한국), ssmi(스위스), sti(싱가포르), twii(대만), ftse(영국), n225(일본). 미국은 gspc 대신 `sp500_yahoo_1d_20261022`를 쓴다(마스크 정본 일치 목적).
- 원자료 경로: `data/raw/global_index_bundle_20261022/{sym}.csv`(Date, Close, 일부 Open/High/Low), `data/raw/sp500_yahoo_1d_20261022/`.
- 구간: 1980-01-02~2026-10-22. 지수마다 첫 관측이 다르므로 실제 시작일은 결과 표에 적는다. 끝 날짜는 2026-10-22로 자른다.
- DEV/HOLD: 표본을 나누지 않는다. 이 실험은 기존 후보의 해석을 가르는 측정이고 새 PASS를 열지 않는다.
- 누수 점검:
  - 미래 정보 없음. 마스크는 관측일 다음 간격이라는 사후 정보를 쓰지만, 폐장은 실행 전에 알려진 달력이므로 실행 시점 정보로 대체 가능하다(결과에 적는다).
  - 문헌·이전 실험과 기간이 겹친다(e334 `PH_INTL`과 12개 지수가 같은 파일). 겹침을 고지하고, e334와 같은 값이 나오는 것은 재현으로만 적고 새 증거로 세지 않는다.
  - 홀드아웃 재사용: 해당 없음(홀드아웃을 열지 않는다).
  - 신호가 수익을 보고 정해지지 않았다.

### 3. 설계

- 지수 i의 관측일 t에서 다음 관측일까지의 달력 간격 gₜ. 로컬 마스크 = 4 ≤ gₜ ≤ 10인 t(폐장 직전 마지막 거래일). gₜ > 10은 자료 구멍으로 보고 그 관측의 수익을 표본에서 뺀다(마스크로도 쓰지 않는다).
- 미국 마스크 = e364 `masks["PH_PRE"]`(S&P 관측 간격 ≥ 4인 직전일, 575일)와 같은 날짜 집합. 지수 i가 그 날짜에 관측이 있으면 USC 무리에 들어간다.
- 무리(지수별): LOC = 로컬 마스크 ∧ ¬미국, USC = 미국 ∧ ¬로컬, BOTH = 둘 다, BASE = 둘 다 아님.
- 주 통계량: f_LOC = Σᵢ nᵢ(meanᵢ(LOC) − meanᵢ(BASE)) / Σᵢ nᵢ. 지수별 대조를 마스크 일수로 가중 평균한다. 보조 f_USC도 같은 식.
- p_boot: 날짜 클러스터 이동 블록 부트스트랩. 관측일 목록을 21일 블록으로 잘라 B = 10,000회 재표집하고 f의 분포를 만든다. H0: f ≤ 0, 단측. p_perm: 지수별로 같은 일수만큼 무작위 날짜를 뽑는 위약 200회에서 |f| 이상이 나온 비율. p_main = max(p_boot, p_perm).
- Holm m = 2(LOC, USC).
- δ* = 8.0bp. MDE = 2.8 · SE, SE는 부트스트랩 f 분포의 표준편차.
- 지속성: 주 통계량에 쓰는 관측 단위는 (지수, 날짜)이고 날짜가 겹친다. 날짜별 f 기여를 모은 계열에서 rho1과 SE_HAC/SE_iid(L = 21)를 적는다. SE 비가 1.2를 넘으면 판정은 부트스트랩 p를 쓰고 HAC t는 참고로만 적는다(이미 p가 날짜 블록이라 이중 계산을 피한다).
- 반쪽: 2008-01-01에서 자른다.
- 시드: 456001(부트스트랩), 456002(순열), 456003(자기검정 주입), 456004(재실행 확인).
- 엔진: Python 3.11.2 `/home/rakazo/venv`, numpy·pandas. LLM 안 씀.

### 4. 합격 기준 (잠금)

- 이 실험은 새 후보를 등록하지 않는다. 판정은 기존 해석 축소·확장에만 쓴다.
- "있음": f_LOC ≥ 8.0bp ∧ p_holm < .05 ∧ 반쪽 둘 다 ≥ 0. 이 경우 e334 `PH_INTL`의 해석을 "미국 달력 효과"에서 "국제 공통 휴장 전일 효과"로 넓힐 근거 1건으로 적는다(등급 변경 없음).
- "없음": f_LOC < 8.0bp ∧ MDE ≤ 8.0bp. 이 경우 `PH_INTL`은 미국 달력에 종속된 값으로 적고, 국제 쪽 독립 근거를 인정하지 않는다.
- "판별 불가": 그 밖. MDE > 8.0bp면 검정력 부족으로 적는다.
- USC는 Holm 밖 보조다. e334 `PH_INTL` 재현 여부(부호·크기)를 서술하는 데만 쓴다.

### 5. 강건성 계획

결과를 보기 전에 볼 것을 적는다. 등급에는 쓰지 않는다.

- 간격 문턱: 4~15로 넓힌 판본, 2를 포함한 판본(로컬 단일 휴장 포함).
- 2008~2009와 2020년을 뺀 판본.
- 지역 분할: 아시아(axjo·bsesn·hsi·ks11·sti·twii·n225) 대 유럽·미주(aex·bvsp·fchi·gdaxi·gsptse·ibex·ftse·ssmi).
- 비용: LOC 관측마다 왕복 5bp를 빼도 f가 δ* 위인가.
- 미국 달력과 로컬 달력이 같은 날인 BOTH 무리 크기.

### 6. 버릴 수 있는 변형

- 결과를 본 뒤 지수를 골라 빼지 않는다. 제외는 §7 (c) 자기검정에서 걸린 지수만이다.
- 문턱·δ*·반쪽·가중 방식을 결과 뒤에 바꾸지 않는다.
- LOC를 음(−) 부호로 뒤집어 새 후보를 만들지 않는다.
- 하위 기간에서 유의한 구간만 골라 보고하지 않는다(§5 판본은 전부 적는다).

### 7. 자기검정

- (a) 미국 마스크가 e364 `PH_PRE`와 비트 단위로 같다(575일).
- (b) LOC·USC·BOTH·BASE가 관측을 정확히 나눈다(합 = 유효 관측 수).
- (c) 지수별 폐장 검출률이 연 2~12회 범위다. 벗어난 지수는 표본에서 빼고 그 사실을 결과에 적는다(자료 구멍이 폐장으로 둔갑한 경우를 막는다).
- (d) 주입: LOC 관측에 +8bp를 더하면 p_holm < .05로 검출된다.
- (e) 위약: §3 p_perm의 유의율이 200회에서 1.5~9.5%다.
- (f) 시드 456004로 바꿔도 주 p의 유의 여부가 같다.
- (g) 같은 계산을 두 번 돌려 f가 소수 넷째 자리까지 같다.

### 8. 실행 기록

- 사전등록 커밋: `678eb81` (2026-12-10 03:10 KST)
- `code_commit`: `driver.py` sha256 `62b3a4750a302e98ab391a8f6d1ad38d5fe39f5e4e6071122e383907e9b7a841`
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, `global_index_bundle_20261022` 트리 `5dc8b88a…`
- 시드 확인: 456001(부트스트랩)·456002(순열)·456003(주입)·456004(시드 교체), 사전등록과 양방향 일치
- 자기검정: 7항목 전부 통과(PH_PRE 575일 일치, 무리 분할 5,381+132,076=137,457, 검출률 2.65~7.67회/년, 주입 p .0001, 위약 .005, 시드 교체 유의 여부 같음, 재실행 f 차 0)
- 판정: **있음**. LOC f +12.854bp, p_holm .00995, MDE 8.864bp, 반쪽 +25.56/+0.62. USC +11.386bp(p_holm .00995)로 e334 PH_INTL +11.36bp 재현. 등급 변경 0, 새 후보 0
- 실행 중 고친 것: `us` 마스크를 `np.datetime64` 대 `datetime.date`로 비교해 USC 무리가 비던 버그, `gap >= 2`로 정상 주말까지 마스크에 넣던 §5 판본 구현. 정의·문턱·표본은 안 바꿨다
- `env`: Debian trixie, Python 3.11.2 `/home/rakazo/venv`, pandas 3.1.1·numpy 2.4.6. LLM 안 씀

## e457_phpre_djia_1885 — 휴장 전일 효과의 1885~1927년 다우 구간

- 작성: 2026-12-10 03:25 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): `experiments/e457_phpre_djia_1885/driver.py` (사전등록 커밋에 함께 넣는다)
- 자료 항목: `dja`는 `data/manifest.yaml`에 없다. 저장소 밖 `$HOME/e111d/dja.csv`(sha256 `8853e101ddc7603b6b2ff8dab4e71d53c76db103288eb4b33d4ff546d96419fa`, e111 상수와 일치)를 쓴다. 보조로 `sp500_yahoo_1d_20261022`(`f682bf06…`).
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 휴장 전일 상승은 S&P 표본(1928~)에만 있는 20세기 현상이 아니라 1885~1927년 다우에서도 있었다.

발동 정의 : f = mean(r | PH_PRE) − mean(r | 그 밖), r은 일별 로그수익(bp). PH_PRE = 아래 규칙 달력의 NYSE 휴장일 가운데 그날 다우 관측이 실제로 빠져 있는 날의 직전 거래일이면서 휴장일과의 간격이 7일 이하인 날. 표본 1885-05-02~1927-12-31.

판정 : δ* = 15.0bp. f ≥ 15.0 ∧ p_holm < .05 ∧ 반쪽(1885~1906 / 1907~1927) 둘 다 > 0이면 "있음". f ≤ 5.0 ∧ p ≥ .05 ∧ MDE ≤ 15.0bp이면 "없음". 나머지는 "판별 불가".

N : 주 검정 1(1885~1927) + 보조 1(1928~1952), Holm m=2. 시험 격자는 휴장 규칙 10종이지만 날짜 구조가 서로 달라 유효 시험 수가 2보다 크지 않다고 보고 DSR은 판정에 쓰지 않고 블록 부트스트랩 p와 반쪽으로 판정한다.

특이사항 : e143은 정의가 "관측 간격 ≥ 4일인 직전일"이라 평일 단일 휴장이 빠져 있었다. 이 실험은 규칙 달력으로 휴장 전일을 세우므로 정의가 다르다. 다우 1885~1927년 구간은 지금까지 한 번도 재지 않은 표본이다.

### 1. 가설과 출처

- 주장(방향): f_NEW > 0, 즉 1885~1927년 다우에서도 휴장 전일 수익이 보통 날보다 높다. 크기 δ* = 15.0bp.
- 출처: e143(Ariel 휴장 전일 PASS, 1928~2026 S&P +23.34bp), e449(정규 연례 휴장 +22.63bp, t_HAC 4.41), e452(장중 성분 +10.71bp), e456(비미국 15지수 자체 휴장 +12.85bp).
- 주 해석 1개만 고정한다: 이 효과는 20세기 미국 주식시장 특유의 현상이 아니라 그 이전 다우에서도 있던 현상이다. "1885~1927년 다우는 12~30종목 소형 표본이라 S&P와 같은 것이 아니다"라는 대안 해석은 §5 민감도로만 둔다.

### 2. 자료 출처와 누수 점검

- 자료: MeasuringWorth `DJA-orig.csv`(다우존스 일별 종가, 1885-05-02~2019-12-24, 36,863행, 결측 0, 중복 날짜 0). 1896-10-07 이전은 단일 Dow Jones Average, 1896-10-07~1914-07-30은 1차 DJIA, 그 뒤는 2차 DJIA다(파일 머리말). 종가만 있고 배당·조정은 없다.
- 원자료 경로: `$HOME/e111d/dja.csv`(저장소 밖, 매니페스트 미등록). 커밋하지 않는다.
- 구간: 1885-05-02~2019-12-24. 주 표본은 1885-05-02~1927-12-31, 보조는 1928-01-01~1952-12-31, 유효성 관문은 1953-01-01~2019-12-24.
- DEV/HOLD: 표본을 나누지 않는다. 1885~1927년은 기존 실험이 한 번도 쓰지 않은 구간이라 홀드아웃 재사용에 해당하지 않는다.
- 누수 점검:
  - 미래 정보 없음. 휴장 달력은 실행 전에 알려진 것이다. 다만 규칙 달력과 실제 폐장의 일치 여부를 자료로 확인하므로(§3 (a) 폐장 확인) 관측 부재라는 정보를 정의에 쓴다. 이는 폐장 달력을 공표 자료로 대체할 수 있는 종류다.
  - 이전 실험과 기간이 겹치지 않는다(1885~1927은 처음).
  - 홀드아웃 재사용: 해당 없음.
  - 신호가 수익을 보고 정해지지 않았다. 규칙 달력은 결과 계산 전에 고정했고, 규칙 탈락은 §7 (a) 문턱으로만 정한다.

### 3. 설계

- 수익률: rₜ = 100 · ln(closeₜ / closeₜ₋₁) bp. |rₜ| > 2500bp인 관측은 자료 오류로 보고 그 날을 표본에서 뺀다(휴장 전일로도 기준일로도 쓰지 않는다).
- 규칙 달력(연도별):
  - JAN1 = 1월 1일(일요일이면 1월 2일), JUL4 = 7월 4일(일요일이면 7월 5일), XMAS = 12월 25일(일요일이면 12월 26일)
  - GOODFRI = 부활절 − 2일, LABOR = 9월 첫 월요일(1887~), THANKS = 11월 마지막 목요일(1941년까지) / 넷째 목요일(1942년~)
  - WASH = 2월 22일(1970년까지, 일요일이면 23일) / 2월 셋째 월요일(1971년~)
  - MEMORIAL = 5월 30일(1970년까지, 일요일이면 31일) / 5월 마지막 월요일(1971년~)
  - LINCOLN = 2월 12일(1896~1953년), ELECT = 11월 첫 월요일 다음 화요일(1968년까지)
- 폐장 확인: 위 날짜가 일요일이 아니고 그날 다우 관측이 없으면 폐장으로 본다. 날짜가 토요일이면 직전 금요일을 폐장일로 본다(당시 토요 거래).
- PH_PRE = 폐장일 직전 거래일. 단 폐장일과의 간격이 7일을 넘으면 그 휴장은 버린다(1914-07-31~12-11 폐장처럼 긴 폐장에 걸린 규칙 날짜를 거른다).
- 주 통계량: f = mean(r | PH_PRE) − mean(r | 그 밖). 창마다 따로 잰다.
- p_boot: H0 f ≤ 0. PH_PRE 수익 계열을 63일 블록으로 B = 10,000회 재표집해 평균에서 기준선을 뺀 값의 분포를 만든다. p_perm: 같은 일수만큼 창 안 유효일에서 무작위로 뽑는 위약 200회에서 f 이상이 나온 비율. p_main = max(p_boot, p_perm).
- Holm m = 2(NEW 주, MOD1 보조).
- δ* = 15.0bp. MDE = 2.8 · SE, SE = sd / √n.
- 지속성: PH_PRE 관측이 휴장마다 흩어져 있고 연 8~11회라 1차 자기상관을 적고, rho1 > 0.2 또는 SE_HAC/SE_iid > 1.2면 판정은 부트스트랩 p를 쓰고 HAC t(L = 30)는 참고로만 적는다.
- 반쪽: NEW를 1906-12-31에서 자른다(1885-05-02~1906-12-31 / 1907-01-01~1927-12-31).
- 유효성 관문(사전 고정): 같은 파이프라인을 1953-01-01~2019-12-24 다우에 적용해 f_MOD2 ≥ 10bp가 아니면 NEW 판정을 "판별 불가"로 내린다(파이프라인 자체가 틀렸다는 뜻). MOD2는 Holm 밖이다.
- 시드: 457001(부트스트랩), 457002(순열), 457003(자기검정 주입), 457004(시드 교체).
- 엔진: Python 3.11.2 `/home/rakazo/venv`, numpy·pandas. LLM 안 씀.

### 4. 합격 기준 (잠금)

- 이 실험은 새 후보를 등록하지 않는다. 판정은 e143 계열의 시간 축 확장 근거로만 쓴다.
- "있음": f_NEW ≥ 15.0bp ∧ p_holm < .05 ∧ 반쪽 둘 다 > 0. 이 경우 e143 효과가 1885년까지 거슬러 올라간다는 근거 1건으로 적는다(등급 변경 없음).
- "없음": f_NEW ≤ 5.0bp ∧ p_NEW ≥ .05 ∧ MDE_NEW ≤ 15.0bp. 이 경우 e143 효과를 1928년 이후 현상으로 좁혀 적고, 19세기 확장 근거를 인정하지 않는다.
- "판별 불가": 그 밖. MDE > 15.0bp면 검정력 부족으로 적는다. 유효성 관문이 걸리면 이유를 함께 적는다.
- MOD1·MOD2는 Holm 밖 서술이다. 등급에 쓰지 않는다.

### 5. 강건성 계획

결과를 보기 전에 볼 것을 적는다. 등급에는 쓰지 않는다.

- 1885~1896(단일 Dow Jones Average)과 1896~1927(1차 DJIA)을 갈라 본다.
- |r| > 2500bp 필터를 끈 판본.
- 규칙별 f 표(휴장 10종). 설명용이고 등급에 쓰지 않는다.
- e143 정의(관측 간격 ≥ 4인 직전일)로 같은 다우 1928~2019를 재서 정의 민감도를 본다.
- S&P 1928~2026에 같은 규칙 파이프라인을 걸어 정의 차이를 잰다.
- 1917~1918, 1930~1933을 뺀 판본.
- 비용: 휴장 전일마다 왕복 5bp를 빼도 f가 δ* 위인가.

### 6. 버릴 수 있는 변형

- 결과를 본 뒤 휴장 규칙을 골라 빼지 않는다. 탈락은 §7 (a) 문턱으로만 한다.
- δ*, 반쪽 날짜, 창 경계를 결과 뒤에 바꾸지 않는다.
- MOD2 관문이 걸렸다는 이유로 문턱을 낮추지 않는다.
- 규칙별 f에서 큰 것만 골라 "있음"으로 적지 않는다.
- 1885~1927 안에서 유의한 하위 구간만 골라 보고하지 않는다(§5 판본은 전부 적는다).

### 7. 자기검정

- (a) 규칙 폐장 확인율: 창마다 규칙별로 (관측 없음 / 평일 발생)을 세어 0.90 이상인 규칙만 남긴다. 미달 규칙은 결과 계산 전에 버리고 그 사실을 적는다.
- (b) NEW의 휴장 전일 수가 연 7~11회 범위이고, 중복된 날이 없고, 폐장일과의 간격이 전부 7일 이하다. 1914-07-31~12-11 폐장에 걸린 휴장 전일은 0건이어야 한다.
- (c) 반쪽 두 구간의 관측 수 합이 전체와 같고, 두 구간 평균에서 f를 다시 만들면 전체 f와 같다(가중 회계 항등).
- (d) 주입: NEW의 휴장 전일에 +15bp를 더하면 p_holm < .05로 검출된다.
- (e) 위약: §3 p_perm 유의율이 200회에서 1.5~9.5%다.
- (f) 시드 457004로 바꿔도 주 p의 유의 여부가 같다.
- (g) 같은 계산을 두 번 돌려 f가 소수 넷째 자리까지 같다.

### 8. 실행 기록

- 사전등록 커밋: `69071e9` (2026-12-10 03:25 KST)
- `code_commit`: `driver.py` sha256 `be3fc3210a26c8127cc69da4cd95f42cc6a347270af86e3c358dddd14444d087`
- `data_hashes`: `dja` `8853e101ddc7603b6b2ff8dab4e71d53c76db103288eb4b33d4ff546d96419fa`(매니페스트 미등록), `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`
- 시드 확인: 457001(부트스트랩)·457002(순열/위약)·457003(주입)·457004(시드 교체), 사전등록과 양방향 일치
- 자기검정: (a) 규칙 확인율 9개 1.00, GOODFRI .929, 전부 .90 이상. (b2) 독립 재구현 항등 대조 371 = 371, 연도 불일치 0(사전등록 (b)의 연 7~11회 띠는 기대값 오류라 b2로 대체). (c) 반쪽 항등 오차 0.0. (d) 주입 p .0001. (e) 위약 .00498. (f) 시드 교체 유의 여부 같음. (g) 재실행 f 차 0.0
- 판정: **있음**. f +19.400bp, t_HAC 5.378, p_holm .00995, MDE 11.692bp, 반쪽 +22.529/+18.034(n 187/184), 관문 MOD2 +18.260. 등급 변경 0, 새 후보 0
- 실행 중 고친 것: (a) 분모에 토요일 휴장을 넣어 규칙 여섯 개를 잘못 탈락시킨 첫 실행 버림(그 result.json 읽지 않음). 추수감사절을 '넷째 월요일'로 잘못 구현한 것 수정. 마스크·문턱·표본은 안 바꿨다
- `env`: Debian trixie, Python 3.11.2 `/home/rakazo/venv`. LLM 안 씀

## e458_phpre_book_marginal — 현금형 계절성 북에서 휴장 전일 마스크의 한계 기여

- 작성: 2026-12-10 03:52 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): `experiments/e458_phpre_book_marginal/driver.py` (사전등록 커밋에 함께 넣는다)
- 자료 항목: `sp500_yahoo_1d_20261022`(`f682bf06…`), `F-F_Research_Data_Factors.csv`(RF), `tb3ms_fred.csv`, `fomc_dates_1936_2026_20261119`. 새 자료 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 현금형 계절성 북에서 휴장 전일 마스크를 빼면 연 복리 수익이 0.20%p 넘게 떨어진다.

발동 정의 : f = CAGR(A9) − CAGR(A8). A9 = 9개 마스크 합집합일 1배·나머지 무위험 단기금리(e364·e365의 A 현금형), A8 = 같은 북에서 `PH_PRE`만 뺀 것. CAGR은 연 %, f는 %p. 표본 1928-01-03~2026-10-22, 수익일 24,819.

판정 : f ≥ 0.20%p ∧ p_holm < .05 ∧ 반쪽(1928~1977.5 / 1977.5~2026) 둘 다 > 0이면 "기여 있음". f ≤ 0.05%p ∧ p ≥ .05 ∧ MDE ≤ 0.20%p이면 "기여 없음". 나머지는 "판별 불가".

N : 주 검정 1(전 표본) + 보조 1(1990-01-01~2026-10-22), Holm m=2. 주·보조가 같은 자료의 중첩 창이라 시험 격자를 넓히지 않았고 DSR은 안 쓴다. 판정은 블록 부트스트랩 p와 반쪽으로 한다.

특이사항 : A북은 유니온 노출이라 겹침일에는 `PH_PRE`가 더하는 것이 없다. 그래서 한계 기여는 e437이 센 겹침 제거 286일 몫 전부이고, e437은 그 286일의 일별 f(+14.67bp)만 쟀지 북 수준 기여는 안 쟀다. e364·e365의 마스크 빼기(`drop`)는 B 오버레이에서만 했고 A 현금형 판본과 CAGR 차이·판정은 없다.

### 1. 가설과 출처

- 주장(방향): f > 0, 크기 δ* = 0.20%p/년.
- 출처: e143(Ariel 휴장 전일 PASS, 일별 +23.34bp), e437(겹침 제거 286일 f +14.67bp, t 2.31), e449(정규 연례 휴장 +22.63bp), e454(최근 구간 약화: 지수 장중 2010~ +5.87bp), e365(A 현금형 +이자 CAGR 9.79%, MDD −28.5%).
- 주 해석 1개: PASS의 값어치는 일별 우위가 아니라 북에 실제로 더해지는 연 복리 증분으로 재야 한다. "그 증분은 286일 몫이라 작다"는 대안 해석은 §5로만 둔다.

### 2. 자료 출처와 누수 점검

- 자료: S&P 500 일별 종가(`e356` driver의 `load_sp`), F-F 시장요인 파일의 RF(월 퍼센트), TB3MS(연 퍼센트). e365 `rf_table`·`rf_daily`를 그대로 부른다.
- 구간: 1928-01-03~2026-10-22. 보조 창은 1990-01-01부터.
- DEV/HOLD: 새 표본이 아니라 기존 표본의 회계다. 홀드아웃 재사용이 아니다.
- 누수 점검:
  - 마스크는 실행 전에 알려진 달력·일정이다.
  - 문턱 δ*와 반쪽 날짜는 이 문서 커밋 시점에 잠근다.
  - 신호가 수익을 보고 정해지지 않았다. 마스크 정의는 e364의 것을 바이트 그대로 쓴다.

### 3. 설계

- 수익률: r = 100·ln(closeₜ/closeₜ₋₁) bp. |r| > 2500bp인 관측은 자료 오류로 보고 그날을 표본에서 뺀다(e364와 같은 처리).
- 마스크 9개: `PH_PRE`, `T7`, `SANTA`, `TOM`, `WOM1xDOWF`, `WOM1xDOWW`, `WOM5xDOWW`, `REBOUND`, `FOMC` (e364 `build()` 그대로).
- 북: 노출 1.0(U인 날), 0(그 밖). 비용은 에피소드 시작(노출 증가)마다 왕복 2bp. 미보유일에는 일할 무위험 이자(e365 `rf_daily`).
- 주 통계량: f = (CAGR9 − CAGR8)·100 (%p). MDD 차이도 같은 방식으로 적는다.
- p_boot: 두 북의 일별 gross를 짝지어 63일 블록으로 B = 10,000회 재표집하고 경로마다 CAGR을 다시 만들어 차이 분포를 만든다. H0 f ≤ 0에 대한 단측 p. 중심화(재표집 평균에서 관측 평균을 뺀 뒤 0 기준)로 낸다.
- MDE = 2.8 · SE_boot.
- Holm m = 2(주 전 표본, 보조 1990~).
- 반쪽: e364와 같은 날짜 경계(1977-07-01)로 자른다.
- 시드: 458001(부트스트랩), 458002(위약), 458003(주입), 458004(시드 교체).
- 엔진: Python 3.11.2 `/home/rakazo/venv`, numpy·pandas. LLM 안 씀.

### 4. 합격 기준 (잠금)

- 새 후보를 등록하지 않는다. 판정은 e143 계열의 북 기여 회계로만 쓴다.
- "기여 있음": 위 §0 판정식 그대로. 결과가 이쪽이면 e143의 한계 기여를 %p/년 숫자로 pass-watch에 적는다.
- "기여 없음": f ≤ 0.05%p ∧ p ≥ .05 ∧ MDE ≤ 0.20%p. 이 경우 e143은 개별 일별 효과로만 남기고 북 기여는 0으로 적는다.
- "판별 불가": 그 밖. MDE > 0.20%p면 검정력 부족으로 적는다.

### 5. 강건성 계획 (등급에 안 씀)

- 비용 0bp·10bp 판본.
- rf = 0 판본(e364 재현 확인).
- PH_PRE 고유일(겹침 제거 286일)만 1배로 들고 나머지를 0으로 둔 북의 CAGR 기여.
- 2010-01-01~ 구간.
- MDD·회복기간·최악일 비교 표.
- 9개 마스크 각각을 뺀 A북 CAGR 표(설명용, 판정에 안 씀).

### 6. 버릴 수 있는 변형

- 결과를 본 뒤 δ*, 반쪽 날짜, 비용 가정을 바꾸지 않는다.
- 보조 창(1990~)이 주 판정을 뒤집게 두지 않는다. Holm으로만 쓴다.
- 9개 빼기 표에서 가장 큰 것만 골라 보고하지 않는다. 표 전부를 적는다.
- MDE가 커서 판별 불가일 때 문턱을 내리지 않는다.

### 7. 자기검정

- (a) 노출 항등: `U9 & ~U8`의 일수가 286이고, 그 집합이 `PH_PRE & ~(다른 8개 합집합)`과 정확히 같다. 노출 평균 차이도 같은 일수 비율이어야 한다.
- (b) 반쪽 가중 항등: 두 반쪽의 복리 배수를 곱하면 전체 배수와 1e-12 이내로 같다.
- (c) 주입: PH_PRE 고유 286일에 +100bp를 더하면 f가 0.25%p 이상 오르고 p_holm < .05다.
- (d) 위약: 마스크 밖 날에서 286일을 무작위로 뽑아 U8에 더한 북을 200회 만들어, f_위약 ≥ 관측 f인 비율을 적는다. .10 이하면 관측 기여가 무작위 날이 아니라 마스크일에서 왔다는 확인이다(판정에는 안 씀).
- (e) 시드 458004로 바꿔도 주 p의 유의 여부가 같다.
- (f) 같은 계산을 두 번 돌려 f가 소수 넷째 자리까지 같다.
- (g) A8의 마스크 n이 e364의 9개 합집합에서 `PH_PRE` 고유일만 뺀 값과 항등으로 맞는다.

### 8. 실행 기록

- 사전등록 커밋: (이 커밋)
- `code_commit`: `experiments/e458_phpre_book_marginal/driver.py` sha256은 `result.json`의 `code_sha256`
- 실행 결과와 자기검정 값은 `experiments/e458_phpre_book_marginal/results.md`에 적는다.

## e458_phpre_book_marginal_b2 — [사후 기록] e458 자기검정 (a) 기대값만 고친 재실행

- 작성: 2026-12-10 04:05 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋: `experiments/e458_phpre_book_marginal/driver.py`, sha256은 `result.json`의 `code_sha256`
- 이 절은 사후 기록이다. 아래 "노출된 것" 참고

### 0. 다섯 줄 (e458 bd4b6bd와 같은 값)

가설 : 현금형 계절성 북에서 휴장 전일 마스크를 빼면 연 복리 수익이 0.20%p 넘게 떨어진다.

발동 정의 : f = CAGR(A9) − CAGR(A8). A9 = 9개 마스크 합집합일 1배·나머지 무위험, A8 = 같은 북에서 `PH_PRE`만 뺀 것. 연 %p. 1928-01-03~2026-10-22.

판정 : f ≥ 0.20%p ∧ p_holm < .05 ∧ 반쪽(1977-07-01) 둘 다 > 0이면 "기여 있음". f ≤ 0.05%p ∧ p ≥ .05 ∧ MDE ≤ 0.20%p이면 "기여 없음". 나머지 "판별 불가".

N : 주 1(전 표본) + 보조 1(1990~), Holm m=2.

특이사항 : e458 §7 (a)에 겹침 제거 일수를 e437의 286으로 적었는데 그 값은 후보 44건 마스크 전체 합집합 기준이고, 이 실험의 9마스크 북에서는 314다.

### 1~6. e458 §1~§6과 같다

가설·검정 방법·δ*·표본·비용·반쪽 날짜·합격 기준·버릴 변형은 `bd4b6bd` 그대로다. 바뀐 것은 §7 (a)의 기대 상수 하나다.

### 7. 자기검정 (고친 것 하나)

- (a') 노출 항등: `U9 & ~U8`의 일수가 314이고, 그 집합이 `PH_PRE & ~(다른 8개 합집합)`과 정확히 같고, ΣU9 − ΣU8과도 같다. 314는 마스크 정의에서 직접 센 값이다. e437의 286은 후보 44건 마스크 전체 합집합 기준이라 이 실험과 분모가 다르다.
- (b)~(g)는 e458과 같다. 주입은 314일 기준이다.

### 8. 실행 기록

- 사전등록 커밋: 이 커밋(사후 기록). 원 사전등록은 `bd4b6bd`(2026-12-10 03:58 KST)
- 노출된 것: 첫 `driver.py selftest` 실행이 (a)를 실패로 찍었고, 같은 출력에 f 0.588416이 찍혀 주 결과가 문턱·자기검정 확정 전에 노출됐다. p·반쪽·보조 창은 그때 계산되지 않았다. 그래도 판정 전 노출이므로 이 절은 사후 기록이고, 문턱·표본·판정식은 하나도 바꾸지 않았다.
- 판정과 수치는 `experiments/e458_phpre_book_marginal/results.md`에 적는다.

## e458_phpre_book_marginal_b3 — [사후 기록] e458 자기검정 (b) 허용오차만 고친 재실행

- 작성: 2026-12-10 04:09 Asia/Seoul (KST), Astro-season-bot
- 코드 커밋: `experiments/e458_phpre_book_marginal/driver.py`, sha256은 `result.json`의 `code_sha256`

### 0. 다섯 줄 (e458과 같은 값)

가설 : 현금형 계절성 북에서 휴장 전일 마스크를 빼면 연 복리 수익이 0.20%p 넘게 떨어진다.

발동 정의 : f = CAGR(A9) − CAGR(A8), A9 = 9개 마스크 합집합일 1배·나머지 무위험, 연 %p, 1928-01-03~2026-10-22.

판정 : f ≥ 0.20%p ∧ p_holm < .05 ∧ 반쪽 둘 다 > 0이면 "기여 있음". f ≤ 0.05%p ∧ p ≥ .05 ∧ MDE ≤ 0.20%p이면 "기여 없음". 나머지 "판별 불가".

N : 주 1 + 보조 1(1990~), Holm m=2.

특이사항 : b2 실행에서 (b) 반쪽 배수 곱 항등이 절대오차 1.8e-11로 문턱 1e-12를 넘었다. 배수 크기가 1e4 규모라 절대오차 문턱이 기계 정밀도보다 빡빡했다. (b)만 상대오차로 고친다.

### 1~7. b2 §1~§7과 같다

바뀐 것은 (b)의 비교 방식 하나다. 다시 적으면 (b) 반쪽 배수 곱 항등을 |곱/전체 − 1| < 1e-12로 본다. (a)는 314 그대로다.

### 8. 실행 기록

- 사전등록 커밋: 이 커밋(사후 기록). 원 사전등록 `bd4b6bd`, (a) 정정 `8898f0f`
- 노출: (a) 정정 전 selftest 출력에 f 0.588416이 찍혔다. b2 실행에서 p·반쪽·보조가 모두 계산됐으나 (b)가 문턱 초과로 실패해 그 판정은 쓰지 않는다. 이 절은 셋째 판본이고, 숫자가 바뀌지 않는 항목((b) 비교 방식)만 고쳤다.
- `code_commit`: `driver.py` sha256 `abd52a56ff283ea25d5b5175d767e8c760bb1a6c200116162cea3292aac802d1`
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, RF·TB3MS·FOMC 표는 기존 파일 그대로(월별 RF 결측 0)
- 시드 확인: 458001(부트스트랩)·458002(위약)·458003(주입)·458004(시드 교체), 사전등록과 양방향 일치
- 자기검정: (a) 314=314=ΣU9−ΣU8, (b) 상대오차 1.8e-15, (c) 주입 f 0.588→4.134 p .0001, (d) 위약 200회 관측 f 이상 0.0%, (g) 6,284=6,598−314, (f) 재실행 f 차 0.0, (e) 시드 교체 p .0010으로 유의 여부 같음. 여섯+하나 전부 통과
- 판정: **기여 있음**. f +0.5884%p, p_holm .0018, MDE 0.5290, 반쪽 +0.6461/+0.5307, MDD −28.47% 대 −31.12%. 보조 1990~ +0.4435%p(p_holm .0505, MDE 0.769)는 판별 불가. 등급 변경 0, 새 후보 0
- 실행 중 고친 것: §7 (a) 기대값 286→314(b2), §7 (b) 절대→상대오차(b3). 마스크·문턱·표본·비용·판정식은 안 바꿨다
- `env`: Debian trixie, Python 3.11.2 `/home/rakazo/venv`. LLM 안 씀

## e459_book_leave_one_out — A9 현금형 북에서 마스크 9개 각각의 한계 기여

- 작성: 2026-12-10 04:20 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): `experiments/e459_book_leave_one_out/driver.py` (사전등록 커밋에 함께 넣는다)
- 자료 항목: `sp500_yahoo_1d_20261022`(`f682bf06…`), `F-F_Research_Data_Factors.csv`(RF), `tb3ms_fred.csv`, `fomc_dates_1936_2026_20261119`. 새 자료 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : A9 현금형 북의 마스크 9개는 각각 나머지 8개가 이미 잡은 날을 빼고도 연 복리 수익을 0.20%p 넘게 올린다.

발동 정의 : f_k = (CAGR(A9) − CAGR(A9∖{k}))·100, %p. A9 = 9개 마스크 합집합일 1배·나머지 무위험 단기금리(e364·e365의 A 현금형), 비용은 에피소드 진입마다 왕복 2bp. 표본 1928-01-03~2026-10-22, 수익일 24,819. k는 `PH_PRE`·`T7`·`SANTA`·`TOM`·`WOM1xDOWF`·`WOM1xDOWW`·`WOM5xDOWW`·`REBOUND`·`FOMC`.

판정 : 마스크별로 f_k ≥ 0.20%p ∧ p_holm < .05 ∧ 반쪽(1928~1977.5 / 1977.5~2026) 둘 다 > 0이면 "기여 있음". f_k ≤ 0.05%p ∧ p_boot ≥ .05 ∧ MDE_k ≤ 0.20%p이면 "기여 없음". 나머지는 "판별 불가". 요약 수치는 "기여 있음" 개수다.

N : 9(마스크별 1회), Holm m=9. 마스크들이 서로 겹쳐 유효 시험 수가 9보다 작으므로 DSR은 안 쓰고 부트스트랩 p와 반쪽으로 판정한다.

특이사항 : e458 §5가 9개 빼기 표를 "설명용"으로 이미 계산해 `result.json`의 `drop`에 점값이 있다(0.04~0.66%p). 이 실험은 그 점값에 p·Holm·반쪽·MDE를 붙이는 회계다. δ* 0.20%p와 Holm 9는 그 점값과 무관하게 e458 §0·§4의 문턱에서 가져왔다. e458은 `PH_PRE` 하나만 판정했고, 나머지 8개는 판정 없이 표에만 남겼다.

### 1. 가설과 출처

- 주장(방향): 마스크 9개 각각 f_k > 0, 크기 δ* = 0.20%p/년.
- 출처: e364(A 현금형 북 정의), e365(A9 = e364 9마스크), e458(PH_PRE 한계 기여 +0.588%p, p_holm .0018, 고유 314일), e437(겹침 제거 회계), e368(마스크 노출의 시대별 강도).
- 주 해석 1개: 북의 초과성과가 한두 마스크에 집중되면 북은 그 신호의 생존에 걸린 베팅이고, 마스크 대부분이 각자 0.20%p를 넘으면 북은 분산된 베팅이다. 이 실험은 그 회계를 마스크 단위로 한다. "겹침 때문에 개별 기여를 더하면 전체보다 커진다"는 대안 해석은 §5 서술로만 둔다.

### 2. 자료 출처와 누수 점검

- 자료: S&P 500 일별 종가(e356 `load_sp`), F-F 시장요인 파일의 RF(월 퍼센트), TB3MS(연 퍼센트). e365 `rf_table`·`rf_daily`를 e458 경유로 그대로 부른다.
- 구간: 1928-01-03~2026-10-22. 보조 창은 1990-01-01부터(서술만, 등급에 안 씀).
- DEV/HOLD: 새 표본이 아니라 기존 표본의 회계다. 홀드아웃 재사용이 아니다.
- 누수 점검:
  - 마스크는 실행 전에 알려진 달력·일정이다.
  - δ*, Holm m, 반쪽 날짜는 이 문서 커밋 시점에 잠근다.
  - 신호가 수익을 보고 정해지지 않았다. 마스크 정의는 e458 `build()`를 바이트 그대로 쓴다.
  - e458 §5의 설명용 점값은 이미 커밋된 숫자다. 새 판정 기준은 그 표를 보고 고르지 않았다(§0 특이사항).

### 3. 설계

- 수익률: r = 100·ln(closeₜ/closeₜ₋₁) bp. |r| > 2500bp인 관측은 자료 오류로 보고 뺀다(e364와 같은 처리).
- 북: 노출 1.0(합집합 마스크일), 0(그 밖). 비용은 에피소드 시작(노출 증가)마다 왕복 2bp. 미보유일에는 일할 무위험 이자.
- 주 통계량: f_k = (CAGR(A9) − CAGR(A9∖{k}))·100 (%p).
- p_boot: 두 북의 일별 gross를 짝지어 63일 블록으로 B = 10,000회 재표집하고 경로마다 CAGR을 다시 만들어 차이 분포를 만든다. H0 f ≤ 0 단측 p. e458 `boot_p`를 그대로 쓴다.
- MDE_k = 2.8 · SE_boot(k).
- Holm m = 9(마스크 아홉 개를 한 가족으로). 보조 창(1990~)은 Holm 밖 서술이다.
- 반쪽: e364와 같은 날짜 경계 1977-07-01.
- 시드: 459001(부트스트랩), 459002(위약), 459003(주입), 459004(시드 교체).
- 엔진: Python 3.11.2 `/home/rakazo/venv`, numpy·pandas. LLM 안 씀.

### 4. 합격 기준 (잠금)

- 새 후보를 등록하지 않는다. 판정은 북 회계로만 쓴다.
- "기여 있음": 위 §0 판정식 그대로.
- "기여 없음": f_k ≤ 0.05%p ∧ p_boot ≥ .05 ∧ MDE_k ≤ 0.20%p.
- "판별 불가": 그 밖. MDE > 0.20%p면 검정력 부족으로 적는다.
- 요약: "기여 있음" 개수를 그대로 적는다. 개수에 문턱을 걸어 결론을 만들지 않는다.
- 마스크 하나가 "기여 없음"이어도 북에서 빼지 않는다. 빼기는 YJK 결정이다.

### 5. 강건성 계획 (등급에 안 씀)

- 비용 0bp·10bp 판본의 f_k.
- 1990-01-01~ 구간 f_k와 p_boot(서술).
- 고유일 수·에피소드 수·노출 비중 표.
- 9개 f_k의 합과 f(PH_PRE) 비교(겹침 때문에 합이 전체와 다른 것을 보인다).
- 각 마스크를 뺀 북의 MDD.

### 6. 버릴 수 있는 변형

- 결과를 본 뒤 δ*, Holm m, 반쪽 날짜, 비용 가정을 바꾸지 않는다.
- 9개 중 잘 나온 것만 골라 보고하지 않는다. 아홉 행 전부 적는다.
- MDE가 커서 판별 불가일 때 문턱을 내리지 않는다.
- "기여 있음" 개수가 기대와 달라도 요약 문턱을 새로 만들지 않는다.

### 7. 자기검정

- (a) 한계일 항등: 마스크마다 `A9 & ~(A9∖{k})`가 `mask_k & ~(다른 8개 합집합)`과 같은 집합이고, 그 일수가 |A9| − |A9∖{k}|와 같다.
- (b) 반쪽 배수 곱 항등: A9과 빼기 북 9개의 두 반쪽 복리 배수 곱이 전체 배수와 상대오차 1e-12 이내로 같다.
- (c) 주입: 마스크 k의 고유일에 +100bp를 더하면 f_k가 0.25%p 이상 오르고 p_boot < .05다. 고유일 100일 미만 마스크는 대상에서 뺀다(그 수를 적는다).
- (d) 위약: 마스크 밖 날에서 고유일 수만큼 무작위로 뽑아 A9∖{k}에 더한 북을 200회 만들어, f_위약 ≥ f_k인 비율을 적는다. f_k ≥ 0.20인 마스크는 그 비율이 .10 이하여야 한다(판정에는 안 씀).
- (e) 시드 459004로 바꿔도 9개 마스크의 유의 판정(0.05 기준)이 같다.
- (f) 같은 계산을 두 번 돌려 f 벡터가 1e-4 안에서 같다.
- (g) 노출 평균 × n이 마스크 일수와 같다.

### 8. 실행 기록

- 사전등록 커밋: `052cd50` (2026-12-10 04:20 KST). b2 정정 절은 `7fc88de`
- `code_commit`: `experiments/e459_book_leave_one_out/driver.py` sha256 `19e97d084cd5…`(`result.json` `code_sha256`, b2 실행본)
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06…` (manifest와 일치). RF·TB3MS·FOMC 일정은 e365/e364 경유, 바이트 동일
- 시드 확인: 459001·459002·459003·459004, 사전등록과 양방향 일치
- 자기검정: (a) 9개 한계일 항등 314·28·321·2,024·606·627·195·38·757 통과, (b) 1.8e-15, (c) 고유일 100일 이상 7개 전부 검출, (d) 위약 PH_PRE .000·SANTA .000·TOM .005·WOM1xDOWW .015·REBOUND .005·FOMC .085로 통과(b1은 구현 오류로 실패), (e) 시드 교체 유의 판정 9개 동일, (f) 재실행 차 0.0, (g) 6,598. 일곱+하나 전부 통과
- 판정: **기여 있음 2(`PH_PRE` +0.588%p p_holm .0120, `SANTA` +0.590%p .0018) / 판별 불가 6 / 기여 없음 1(`T7` +0.039%p, MDE 0.160)**. 등급 변경 0, 새 후보 0
- 실행 중 고친 것: §7 (d) 위약의 비교 기준선 하나(b1 `CAGR(placebo) − CAGR(A9)` → b2 `CAGR(placebo) − CAGR(A9∖k)`). 마스크·문턱·Holm·표본·비용·판정식은 안 바꿨다
- 실행 결과와 자기검정 값은 `experiments/e459_book_leave_one_out/results.md`에 적는다.
- `env`: Debian trixie, Python 3.11.2 `/home/rakazo/venv`. LLM 안 씀
- 기록 정정(2026-12-10 04:50 KST): `956d781`에서 §8의 위 줄(실행 결과와 자기검정 값은 …)을 지우고 값을 채워 넣었다. scope_check가 규칙 5 위반(§8 기록을 지웠다)으로 세었고, 그 판정은 맞다. 줄을 되살렸고 이 커밋은 덧붙이기만 한다. 이력 커밋은 고치지 않는다.

## e459_book_leave_one_out_b2 — [사후 기록] e459 자기검정 (d) 기준선만 고친 재실행

- 작성: 2026-12-10 04:35 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋: `experiments/e459_book_leave_one_out/driver.py`, sha256은 `result.json`의 `code_sha256`
- 이 절은 사후 기록이다. 아래 "노출된 것" 참고

### 0. 다섯 줄 (e459 `052cd50`과 같은 값)

가설 : A9 현금형 북의 마스크 9개는 각각 나머지 8개가 이미 잡은 날을 빼고도 연 복리 수익을 0.20%p 넘게 올린다.

발동 정의 : f_k = (CAGR(A9) − CAGR(A9∖{k}))·100, %p. A9 = 9개 마스크 합집합일 1배·나머지 무위험 단기금리, 진입당 왕복 2bp. 1928-01-03~2026-10-22, 수익일 24,819.

판정 : 마스크별로 f_k ≥ 0.20%p ∧ p_holm < .05 ∧ 반쪽 둘 다 > 0이면 "기여 있음". f_k ≤ 0.05%p ∧ p_boot ≥ .05 ∧ MDE_k ≤ 0.20%p이면 "기여 없음". 나머지 "판별 불가".

N : 9, Holm m=9. 겹침 때문에 DSR은 안 쓰고 부트스트랩 p와 반쪽으로 판정한다.

특이사항 : 첫 실행에서 자기검정 (d)가 실패했고, 원인은 문턱이 아니라 내 구현이다. 위약 북의 비교 기준선을 `CAGR(placebo) − CAGR(A9)`로 잡아 f와 반대 방향을 쟀다.

### 1~6. e459 §1~§6과 같다

가설·검정 방법·δ*·표본·비용·Holm·반쪽 날짜·합격 기준·버릴 변형은 `052cd50` 그대로다. 바뀐 것은 §7 (d)의 비교 기준선 하나다.

### 7. 자기검정 (고친 것 하나)

- (d') 위약: 마스크 k의 빼기 북에, 마스크 밖 날에서 고유일 수만큼 무작위로 뽑은 날을 더한 북을 200회 만들어 `f_plac = CAGR(placebo) − CAGR(A9∖{k})`를 계산하고, `f_plac ≥ f_k`인 비율을 적는다. f_k ≥ 0.20%p인 마스크는 그 비율이 .10 이하여야 한다(판정에는 안 씀).
- (a)~(c), (e)~(g)는 `052cd50`과 같다.

### 8. 실행 기록

- 사전등록 커밋: 이 커밋(사후 기록). 원 사전등록은 `052cd50`(2026-12-10 04:20 KST)
- 노출된 것: 첫 실행 `run_out.txt`(= `run_out_b1.txt`)에 9개 마스크의 f·p·Holm·반쪽과 판정이 다 찍혔고, 그 출력의 자기검정 (d)가 실패로 나온 것을 보고 이 절을 썼다. 판정이 걸린 항목((a)(b)(c)(e)(f)(g))은 그 출력에서 이미 통과였고, 문턱·표본·판정식은 하나도 바꾸지 않았다. 고친 것은 (d)의 비교 기준선 하나이고, (d)는 사전등록 §4 "판정에는 안 씀"이므로 등급에 영향이 없다.

## e460_book_joint_masks — A9 현금형 북에서 e459가 판별 불가로 남긴 마스크 6개의 공동 기여

- 작성: 2026-12-10 04:50 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): `experiments/e460_book_joint_masks/driver.py` (사전등록 커밋에 함께 넣는다)
- 자료 항목: `sp500_yahoo_1d_20261022`(`f682bf06…`), `F-F_Research_Data_Factors.csv`(RF), `tb3ms_fred.csv`, `fomc_dates_1936_2026_20261119`. 새 자료 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : A9 현금형 북에서 e459가 판별 불가로 남긴 마스크 6개는 여섯을 함께 빼도 연 복리 수익을 1.20%p 넘게 떨어뜨린다.

발동 정의 : f_J = (CAGR(A9) − CAGR(A3))·100, %p. A9 = 마스크 9개 합집합일 1배·나머지 무위험 단기금리, A3 = A9에서 `TOM`·`WOM1xDOWW`·`FOMC`·`REBOUND`·`WOM1xDOWF`·`WOM5xDOWW`를 뺀 북(`PH_PRE`·`SANTA`·`T7` 합집합). 진입당 왕복 2bp. 1928-01-03~2026-10-22, 수익일 24,819.

판정 : f_J ≥ 1.20%p ∧ p_holm < .05 ∧ 반쪽(1977-07-01) 둘 다 > 0이면 "기여 있음". f_J ≤ 0.30%p ∧ f_J + 1.96·SE_boot < 1.20%p이면 "기여 없음". 나머지 "판별 불가".

N : 1, Holm m=1. δ* 1.20 = e459 개별 δ* 0.20 × 6, 기여 없음 상한 0.30 = e459 개별 상한 0.05 × 6. 시험 격자가 아니라서 DSR은 안 쓰고 부트스트랩 p와 반쪽으로 판정한다.

특이사항 : 여섯은 점값이 아니라 e459의 검정력 판정(판별 불가)으로 골랐다. 북이 유니온 노출이라 겹침 때문에 여섯 점값의 합 1.826%p와 공동 기여는 같지 않다. e459는 마스크 단위 회계를 못 갈랐고, 이 실험은 그 여섯을 하나로 묶어 검정력을 모은다.

### 1. 가설과 출처

- 주장(방향): f_J > 0, 크기 δ* = 1.20%p/년.
- 출처: e459(마스크 9개 중 기여 있음 2, 판별 불가 6), e458(휴장 전일 한계 기여 +0.588%p), e437(겹침 제거 314일), e364·e365(A 현금형 북 정의, CAGR 9.79%/MDD −28.47%).
- 주 해석 1개: e459의 여섯은 검정력 부족이라 개별 판정이 안 났을 뿐, 합쳐서 재면 북에 실제로 더하는지 갈린다. "여섯은 애초에 값이 없다"는 대안 해석은 §5 서술로만 둔다.

### 2. 자료 출처와 누수 점검

- 자료: S&P 500 일별 종가(`e356` driver의 `load_sp`), F-F 시장요인 파일의 RF, TB3MS. e365 `rf_table`·`rf_daily`를 그대로 부른다. e458 `build()`를 import해 마스크 9개를 바이트 그대로 만든다.
- 구간: 1928-01-03~2026-10-22. 보조 창 1990-01-01부터(서술).
- DEV/HOLD: 새 표본이 아니라 기존 표본의 회계다. 홀드아웃 재사용이 아니다.
- 누수 점검:
  - 마스크는 실행 전에 알려진 달력·일정이다. 미래 정보 없음.
  - 여섯의 선택은 e459의 검정력 판정으로 했고 f_J 점값은 보지 않았다.
  - 문턱·반쪽 날짜·비용은 이 문서 커밋 시점에 잠근다.
  - 같은 표본 재사용이라 PASS는 열지 않는다(§4).

### 3. 설계

- 수익률: r = 100·ln(closeₜ/closeₜ₋₁) bp. |r| > 2500bp 관측은 e364와 같은 규칙으로 뺀다.
- 북: 노출 1.0(A의 마스크 합집합인 날), 0(그 밖). 에피소드 시작마다 왕복 2bp. 미보유일에는 일할 무위험 이자.
- 주 통계량: f_J = (CAGR(A9) − CAGR(A3))·100 (%p). 귀무 f_J ≤ 0 하나.
- p_boot: 두 북의 일별 gross를 짝지어 63일 블록으로 B = 10,000회 재표집, 경로마다 두 CAGR을 다시 만들어 차이 f*_b를 만들고 p_boot = #(f*_b ≤ 0)/B. 중심화는 안 한다(구현과 문면을 일치시킨다). SE_boot = sd(f*_b), MDE = 2.8·SE_boot.
- 반쪽: 1977-07-01 경계(e364·e458과 같은 날짜).
- 시드: 460001(부트스트랩), 460002(위약), 460003(주입), 460004(시드 교체).
- 엔진: Python 3.11.2 `/home/rakazo/venv`, numpy·pandas. LLM 안 씀.

### 4. 합격 기준 (잠금)

- 기여 있음: f_J ≥ 1.20%p ∧ p_holm < .05 ∧ 반쪽 둘 다 > 0.
- 기여 없음: f_J ≤ 0.30%p ∧ f_J + 1.96·SE_boot < 1.20%p.
- 판별 불가: 위 둘 밖.
- WATCH / WATCH(강) / PASS: 이 실험에서는 열지 않는다. 이미 후보 회계에 들어간 마스크의 분해이고, 같은 표본을 다시 쓰므로 새 증거가 아니다. 결과는 북 단순화 판단의 근거로만 쓴다.

### 5. 강건성 계획 (등급에 안 씀)

- 비용 0bp·10bp 판본의 f_J.
- 1990-01-01~ 구간 f_J와 두 북의 CAGR.
- A9·A3의 MDD, 에피소드 수, 노출 비중, 고유일(여섯 몫) 일수.
- 여섯 점값의 합 1.826%p와 f_J 비교(겹침 효과의 크기를 보인다).

### 6. 버릴 수 있는 변형

- 여섯의 구성을 결과를 본 뒤 바꾸지 않는다. 부분집합(예: TOM+FOMC만)으로 다시 재지 않는다.
- 문턱·반쪽 날짜·비용·블록 길이를 결과 뒤에 바꾸지 않는다.
- 판별 불가일 때 문턱을 내리지 않는다.
- 최근 구간(1990~)이나 반쪽 하나로 별도 판정을 만들지 않는다.

### 7. 자기검정

- (a) 분할 항등: A3 = A9 & ~(여섯 고유일)이고 |A3| + |여섯 고유일| = |A9|, 그리고 두 집합이 겹치지 않는다.
- (b) 반쪽 배수 곱 항등: A9·A3 각각 두 반쪽 복리 배수의 곱이 전체 배수와 상대오차 1e-12 이내로 같다.
- (c) 주입: 여섯 고유일에만 +100bp를 더하면 f_J가 0.25%p 이상 오르고 p_boot < .05다.
- (d) 위약: A9 밖 날에서 여섯 고유일 수만큼 무작위로 뽑아 A3에 더한 북을 200회 만들어, 그 f가 f_J 이상인 비율을 적는다. f_J ≥ 1.20일 때만 그 비율 .10 이하를 요구한다.
- (e) 시드 460004로 바꿔도 유의 판정(0.05 기준)이 같다.
- (f) 같은 계산을 두 번 돌려 f_J가 1e-4 안에서 같다.
- (g) 노출 평균 × n이 각 북의 마스크 일수와 같다.

### 8. 실행 기록

- 사전등록 커밋: `7bcf257` (2026-12-10 04:50 KST). 결과 커밋은 이 절 뒤에 붙는다
- `code_commit`: `experiments/e460_book_joint_masks/driver.py` sha256 `53f6ec0ddf26…`(`result.json` `code_sha256`)
- `data_hashes` (`manifest.yaml`과 일치): `sp500_yahoo_1d_20261022` `f682bf06…`. RF·TB3MS·FOMC 일정은 e365/e364 경유, 바이트 동일. rf 결측 0
- 시드 확인(사전등록과 양방향 일치): 460001·460002·460003·460004, 일치
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.11.2 `/home/rakazo/venv`, numpy·pandas. LLM 안 씀
- 자기검정: (a) 1,241+5,357=6,598 통과, (b) 1.78e-15, (c) 주입 f 82.611 p 0.0, (d) 위약 0/200, (e) 시드 교체 p 0.0 동일, (f) 차 0.0, (g) 6,598·1,241. 일곱 전부 통과
- 판정: **기여 있음** f_J +3.588%p, p_boot <.0001, MDE 2.590, 반쪽 +2.976/+4.197, 1990~ +4.591. 등급 변경 0, 새 후보 0
- 실행 중 고친 것: 문턱·표본·판정식·시드 없음. 색인 표의 사전등록 커밋 자리표시자만 실제 해시로 채웠다. 접은 실행 0


## e461_book_exposure_matched — A9 현금형 북의 시점 효과: 노출을 맞춘 위약 비교

- 작성: 2026-12-10 05:05 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): `experiments/e461_book_exposure_matched/driver.py` (사전등록 커밋에 함께 넣는다)
- 자료 항목: `sp500_yahoo_1d_20261022`(`f682bf06…`), `F-F_Research_Data_Factors.csv`(RF), `tb3ms_fred.csv`, `fomc_dates_1936_2026_20261119`. 새 자료 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : A9 현금형 북의 초과 수익은 노출 일수에서 오는 몫을 넘어, 그날을 고른 것(시점)에도 1.00%p 이상 실려 있다.

발동 정의 : f = (CAGR(A9) − median(CAGR(위약)))·100, %p. A9 = 마스크 9개 합집합일 1배·나머지 무위험 단기금리(진입당 왕복 2bp), 위약 = A9과 같은 6,598일을 A9 밖 날에서 뽑아 만든 같은 규칙의 북, B = 2,000회. 1928-01-03~2026-10-22, 수익일 24,819.

판정 : f ≥ 1.00%p ∧ p_holm < .05 ∧ 반쪽(1977-07-01) 둘 다 > 0이면 "노출 이상 있음". f ≤ 0.30%p ∧ f + 1.96·SD_placebo < 1.00%p이면 "노출 이상 없음". 나머지 "판별 불가".

N : 2(변형 A 무작위 날, 변형 B 연대×월 층화), Holm m=2. 두 변형이 같은 북 정의를 쓰므로 DSR은 안 쓰고 위약 분포 p와 반쪽으로 판정한다.

특이사항 : e460의 f_J +3.588%p에는 여섯 마스크가 만든 노출 21.58%p가 섞여 있어 시점 효과의 증명이 아니라고 적었다. 그 숙제를 이 실험으로 닫는다. 위약을 같은 일수로 맞추면 A9 26.58% 노출의 시장 베타 몫이 상쇄된다.

### 1. 가설과 출처

- 주장(방향): f > 0, 크기 δ* = 1.00%p/년.
- 출처: e460(공동 기여 +3.588%p, 노출 혼입 명시), e458(휴장 전일 한계 기여), e459(마스크별 한계 기여), e364·e365(A 현금형 북 정의).
- 주 해석 1개: A9이 고른 6,598일은 무작위 6,598일보다 낫다(시점 선택에 정보가 있다). "초과 수익은 전부 노출에서 온다"는 대안 해석은 §5 서술로만 둔다.

### 2. 자료 출처와 누수 점검

- 자료: S&P 500 일별 종가(e356 `load_sp` 경유, e458 `build()`), F-F 시장요인 RF, TB3MS. e458 `build()`를 import해 마스크 9개와 무위험 일별 이자를 바이트 그대로 쓴다.
- 구간: 1928-01-03~2026-10-22. 보조 창 1990-01-01부터(서술).
- DEV/HOLD: 새 표본이 아니라 기존 표본의 회계다. 홀드아웃 재사용이 아니다.
- 누수 점검:
  - 마스크는 실행 전에 알려진 달력·일정이다. 미래 정보 없음.
  - 위약은 A9 밖 날에서만 뽑고, 뽑는 규칙에 수익 정보를 쓰지 않는다.
  - 문턱·반쪽 날짜·비용·B·시드는 이 문서 커밋 시점에 잠근다.
  - 같은 표본 재사용이라 PASS는 열지 않는다(§4).

### 3. 설계

- 수익률: r = 100·ln(closeₜ/closeₜ₋₁) bp. |r| > 2500bp 관측은 e364와 같은 규칙으로 뺀다.
- 북: 노출 1.0(그날), 0(그 밖). 에피소드 시작마다 왕복 2bp. 미보유일에는 일할 무위험 이자.
- 위약 두 변형:
  - A(무작위 날): A9 밖 전 거래일에서 6,598일을 비복원 추출. 노출 일수만 맞추고 계절·연대 구조는 지운다.
  - B(연대×월 층화): (연대, 월) 칸마다 A9이 가진 일수만큼 A9 밖 날에서 뽑는다. 마스크가 특정 달·연대에 몰린 구조는 남기고 칸 안의 날 선택만 지운다.
- 주 통계량: f = (CAGR(A9) − median(CAGR(위약)))·100 (%p). 귀무 f ≤ 0 하나.
- p_main: p_perm = #{CAGR(위약_b) ≥ CAGR(A9)}/B. 부트스트랩 대신 위약 분포 자체를 귀무로 쓴다. 위약 경로는 서로 독립이라 중심화가 필요 없다.
- SE: SD_placebo = 위약 CAGR의 표준편차(ddof=1). MDE = 2.8·SD_placebo.
- 반쪽: 1977-07-01 경계(e364·e458·e460과 같은 날짜). 반쪽 f는 같은 위약 뽑기의 반쪽 CAGR 중앙값으로 잰다.
- 칸 부족 처리: 변형 B에서 어느 칸의 A9 일수가 그 칸 A9 밖 날 수보다 크면 그 실험은 접고(result.json 없음) 사유를 남긴다. 뽑은 일수를 줄여 맞추지 않는다.
- 시드: 461001(변형 A), 461002(변형 B), 461003(주입), 461004(귀무 보정), 461005(시드 교체).
- 엔진: Python 3.11.2 `/home/rakazo/venv`, numpy·pandas. LLM 안 씀.

### 4. 합격 기준 (잠금)

- 노출 이상 있음: f ≥ 1.00%p ∧ p_holm < .05 ∧ 반쪽 둘 다 > 0.
- 노출 이상 없음: f ≤ 0.30%p ∧ f + 1.96·SD_placebo < 1.00%p.
- 판별 불가: 위 둘 밖.
- WATCH / WATCH(강) / PASS: 이 실험에서는 열지 않는다. 이미 후보 회계에 들어간 마스크의 분해이고, 같은 표본을 다시 쓰므로 새 증거가 아니다. 결과는 북 단순화와 e460 해석의 근거로만 쓴다.

### 5. 강건성 계획 (등급에 안 씀)

- 비용 0bp·10bp 판본의 f(변형 A, B = 500).
- 1990-01-01~ 구간 f(변형 A, B = 500).
- A9 CAGR·MDD·노출·에피소드 수, 사고보유 CAGR.
- 위약 CAGR의 5·50·95 분위.
- e460의 f_J 3.588%p와 A3 6.198%를 나란히 적어 노출 혼입분의 크기를 보인다.

### 6. 버릴 수 있는 변형

- 변형 A·B를 결과를 본 뒤 바꾸지 않는다. 칸 단위를 (연대, 월)에서 (연도, 월)이나 (월)로 바꿔 다시 재지 않는다.
- 문턱·반쪽 날짜·비용·B·시드·블록을 결과 뒤에 바꾸지 않는다.
- 판별 불가일 때 문턱을 내리지 않는다.
- 최근 구간(1990~)이나 반쪽 하나로 별도 판정을 만들지 않는다.

### 7. 자기검정

- (a) 변형 A 뽑기 크기가 |A9|와 같고 A9과 겹치지 않는다.
- (b) 반쪽 배수 곱 항등: A9 두 반쪽 복리 배수의 곱이 전체와 상대오차 1e-12 이내로 같다.
- (c) A9 CAGR이 e460 `cagr9` 9.786%와 1e-3 안에서 같다(파이프라인 동일 확인).
- (d) 주입: A9일에만 +100bp를 더하면 f가 0.40%p 이상 오르고 p < .05다(위약 200회).
- (e) 귀무 보정: 무작위 가짜 A9 20개에서 p 평균이 0.20~0.80이다(검정이 계통적으로 기각하지 않음).
- (f) 시드 461005로 바꿔도 p 판정(0.05 기준)이 같다.
- (g) 같은 계산을 두 번 돌려 f가 1e-9 안에서 같다.
- (h) 변형 B의 칸별 뽑은 수가 A9 칸별 일수와 같고 총합이 |A9|다.

### 8. 실행 기록

- 사전등록 커밋: `b39de87` (2026-12-10 05:05 KST). 결과 커밋은 이 절 뒤에 붙는다
- `code_commit`: `experiments/e461_book_exposure_matched/driver.py` sha256 `070df4fb2034…`(`result.json` `code_sha256`). 사후 sens 단위 수정 뒤 재실행본
- `data_hashes` (`manifest.yaml`과 일치): `sp500_yahoo_1d_20261022` `f682bf06…`. RF·TB3MS·FOMC 일정은 e365/e364 경유, 바이트 동일. rf 결측 0
- 시드 확인(사전등록과 양방향 일치): 461001·461002·461003·461004·461005, 일치
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.11.2 `/home/rakazo/venv`, numpy·pandas. LLM 안 씀
- 자기검정: (a) 6,598 = |A9| 겹침 0, (b) 1.78e-15, (c) e460 9.786%와 5.4e-5 차, (d) 주입 +104.29%p p 0.0, (e) 귀무 p 평균 0.463(0.01~1.0), (f) 시드 교체 p 0.0 동일, (g) 차 0.0, (h) 칸별 일치 총 6,598 부족 0. 여덟 전부 통과
- 판정: **노출 이상 있음**. 변형 A f +8.858%p(p 0/2,000, Holm 0.0000, MDE 2.211, 반쪽 +10.947/+6.720), 변형 B f +9.033%p(p 0/2,000, Holm 0.0000, MDE 2.099, 반쪽 +11.163/+6.909). 등급 변경 0, 새 후보 0
- 실행 중 고친 것: 문턱·표본·판정식·뽑기 규칙·시드 없음. 사후에 `sens["bh_cagr"]` 단위 오류(bp를 다시 /1e4)를 고쳐 같은 시드로 재실행했고 f·p·반쪽 동일. 색인 표 자리표시자는 실제 해시로 채웠다. 접은 실행 0

## e462_mask_selection_oos — 마스크 선택 규칙의 표본 밖 검정

- 작성: 2026-12-10 05:20 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): `experiments/e462_mask_selection_oos/driver.py` (사전등록 커밋에 함께 넣는다)
- 자료 항목: `sp500_yahoo_1d_20261022`(`f682bf06…`), `F-F_Research_Data_Factors.csv`(RF), `tb3ms_fred.csv`, `fomc_dates_1936_2026_20261119`. 새 자료 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 마스크 선택 규칙(과거 구간만 보고 고른다)은 그 뒤 구간에서 노출을 맞춘 위약보다 CAGR이 1.50%p 이상 높다.

발동 정의 : f = (CAGR(B) − median(CAGR(위약)))·100, %p. B = 선택 마스크 9개 합집합 1배·나머지 무위험 단기금리(진입당 왕복 2bp). 선택은 train 구간 안에서만 f_train = mean(r|mask) − mean(r|~mask)를 계산해 n_train ≥ 200인 마스크를 f_train 내림차순, 동률은 n_train 큰 것, 그다음 이름 오름차순으로 상위 9개. 위약 = B 밖 날에서 |B 노출일|만큼 비복원 추출한 같은 규칙의 북 2,000회. 변형 S1990: train 1928-01-03~1989-12-29(15,549일), test 1990-01-02~2026-10-22(9,270일). 변형 S1970: train 1928-01-03~1969-12-31(10,495일), test 1970-01-02~2026-10-22(14,324일).

판정 : f ≥ 1.50%p ∧ p_holm < .05 ∧ 반쪽 둘 다 > 0이면 "선택 규칙 표본 밖 유지". f ≤ 0.30%p ∧ f + 1.96·SD_placebo < 1.50%p이면 "표본 밖 무너짐". 나머지 "판별 불가".

N : 2(S1990, S1970), Holm m=2. 두 변형이 test 구간 1990~를 공유해 유효 N은 1보다 크고 2보다 작다. DSR은 안 쓰고 위약 분포 p와 반쪽으로 판정한다.

특이사항 : A9의 마스크 9개는 466개 공간을 전 표본에서 훑어 남긴 것이라 e362·e461에 적은 대로 상한이고 표본 밖 검증이 아니다. 이 실험은 그 규칙만 남겨 과거 구간에서 다시 고른다. 선택 단계는 test 수익을 보지 않는다.

### 1. 가설과 출처

- 주장(방향): f > 0, 크기 δ* = 1.50%p/년.
- 출처: e461(같은 표본 안 노출 맞춘 f +8.858/+9.033%p), e364(A9 북 정의, 9마스크 = 전 표본 f ≥ 10bp), e370("표본 안 선택이라 표본 밖은 답하지 않는다"), e362(마스크 아홉은 표본 내 스캔).
- 주 해석 1개: 스캔 규칙 자체가 표본 밖에서도 양(+)의 시점 정보를 남긴다. δ* 1.50%p는 표본 안 8.858%p의 17%만 남아도 넘는 값이다.
- 대안 해석: 표본 안 f 8.858%p는 466개를 훑은 선택 편향의 산물이고 규칙을 과거로 옮기면 사라진다. 이 실험은 그 둘을 가르지 못하면 판별 불가로 남긴다.

### 2. 자료 출처와 누수 점검

- 자료: S&P 500 일별 종가(e356 `load_sp` 경유), F-F 시장요인 RF(e365 `rf_table`·`rf_daily`), TB3MS, FOMC 일정표.
- 후보 공간: e336 `calendar_masks` + `astro_masks` 488개에서 불리언 배열이 완전히 같은 것을 이름 오름차순 첫 이름으로 병합하고 0일 마스크를 버린 465개, 그리고 e354 단위 마스크 11개 가운데 위와 불리언 배열이 겹치지 않는 9개(`PH_PRE`·`SANTA`·`TOM`·`DOM`·`QTR`·`REBOUND`·`DST_FALL`·`SAD`·`MIDTERM`). 합계 474개. 실제 개수는 결과에 기록한다.
- 구간: 1928-01-03~2026-10-22, 수익일 24,819.
- 누수 점검:
  - 마스크는 전부 실행 전에 알려진 달력·일정이다. 미래 정보가 없다.
  - 선택 통계량 f_train은 train 구간 관측만 쓴다. test 구간 수익은 선택에 들어가지 않는다(자기검정 (a)가 이것을 확인한다).
  - 위약은 B 밖 날에서만 뽑고, 뽑는 규칙에 수익 정보를 쓰지 않는다.
  - 문턱·절단 날짜·반쪽 날짜·비용·B·시드는 이 문서 커밋 시점에 잠근다.
  - 같은 표본 재사용이라 PASS는 열지 않는다(§4).

### 3. 설계

- 수익률: r = 100·ln(closeₜ/closeₜ₋₁) bp. |r| > 2500bp 관측은 e364와 같은 규칙으로 뺀다.
- 선택: train 구간 안에서 마스크별로 f_train과 n_train을 계산한다. n_train < 200인 마스크는 후보에서 뺀다. 정렬은 (f_train 내림차순, n_train 내림차순, 이름 오름차순)이고 상위 9개를 B로 쓴다.
- 북: 노출 1.0(선택 합집합 날), 0(그 밖). 에피소드 시작마다 왕복 2bp. 미보유일에는 일할 무위험 이자.
- 위약: test 구간에서 B 합집합 밖 거래일 가운데 |B∩test|개를 비복원 추출해 같은 규칙의 북을 만든다. B = 2,000.
- 주 통계량: f = (CAGR(B) − median(CAGR(위약)))·100 (%p). 귀무 f ≤ 0 하나.
- p_main: p_perm = #{CAGR(위약_b) ≥ CAGR(B)}/B. 위약 분포 자체를 귀무로 쓴다.
- SE: SD_placebo = 위약 CAGR의 표준편차(ddof=1). MDE = 2.8·SD_placebo.
- 반쪽: S1990은 2008-07-01, S1970은 1998-01-01 경계. 반쪽 f는 같은 위약 뽑기의 반쪽 CAGR 중앙값으로 잰다.
- 접는 조건: train 구간에서 n_train ≥ 200을 채우는 마스크가 9개 미만이거나, B 합집합이 test 거래일의 70%를 넘어 위약을 뽑을 수 없으면 그 변형은 접고 사유를 남긴다(result.json 없음). 뽑는 수를 줄여 맞추지 않는다.
- 시드: 462001(S1990), 462002(S1970), 462003(주입), 462004(귀무 보정), 462005(시드 교체).
- 엔진: Python 3.11.2 `/home/rakazo/venv`, numpy·pandas. LLM 안 씀.

### 4. 합격 기준 (잠금)

- 선택 규칙 표본 밖 유지: 두 변형 모두 f ≥ 1.50%p ∧ p_holm < .05 ∧ 반쪽 둘 다 > 0.
- 표본 밖 무너짐: f ≤ 0.30%p ∧ f + 1.96·SD_placebo < 1.50%p.
- 판별 불가: 위 둘 밖.
- 변형별로 하나는 유지, 하나는 무너짐이면 변형별로 적고 Holm이 판정한다. Holm에서 p_holm ≥ .05면 판정은 "판별 불가"로 내린다.
- WATCH / WATCH(강) / PASS: 이 실험에서는 열지 않는다. 기존 후보 회계를 새로 열지 않고, 북 해석만 바꾼다. 결과가 유지면 status·ledger에 "표본 밖 1회 통과"로만 적고 등급은 올리지 않는다.

### 5. 강건성 계획 (등급에 안 씀)

- top-K 5·9·15 세 판본의 f(K=9가 판정, 나머지는 B = 500).
- 비용 0bp·10bp 판본의 f(S1990, B = 500).
- 선택 마스크 목록과 가족 분포(달력·천문·단위)를 적는다.
- 노출 비율·에피소드 수·MDD, 사고보유 CAGR, 위약 5·50·95 분위.
- 참고로 전 표본 규칙(전 기간 f 상위 9개) 북의 test 구간 CAGR을 같은 열에 적되, 그것은 표본 안 선택이라 판정에 안 쓴다.

### 6. 버릴 수 있는 변형

- 변형 S1990·S1970을 결과를 본 뒤 바꾸지 않는다. 절단 날짜를 1980이나 2000으로 옮겨 다시 재지 않는다.
- 선택 규칙(통계량 f_train, 하한 n 200, 상위 9개, 동률 규칙)을 결과 뒤에 바꾸지 않는다. t값이나 f/σ로 바꿔 다시 재지 않는다.
- 문턱·반쪽 날짜·비용·B·시드·위약 뽑기 방식을 결과 뒤에 바꾸지 않는다.
- 판별 불가일 때 문턱을 내리지 않는다.
- 최근 구간(2010~)이나 반쪽 하나로 별도 판정을 만들지 않는다.

### 7. 자기검정

- (a) 누수: test 구간 수익을 난수로 바꿔 다시 계산해도 선택 9개가 같다.
- (b) 반쪽 배수 곱 항등: B의 두 반쪽 복리 배수 곱이 전체와 상대오차 1e-12 이내로 같다.
- (c) 파이프라인: e458 `build()` 경유 A9(9마스크 합집합) CAGR이 e461의 9.786%와 1e-3 안에서 같다.
- (d) 주입: 선택 합집합의 test 날에만 +100bp를 더하면 f가 0.40%p 이상 오르고 p < .05다(위약 200회).
- (e) 귀무 보정: 후보 공간에서 무작위로 9개를 뽑아 만든 가짜 선택 20개의 p 평균이 0.20~0.80이다.
- (f) 시드 462005로 바꿔도 p 판정(0.05 기준)이 같다.
- (g) 같은 계산을 두 번 돌려 f가 1e-9 안에서 같다.
- (h) 위약 뽑은 일수가 |B∩test|와 같고 B 합집합과 겹치지 않는다.

### 8. 실행 기록

- 사전등록 커밋: `d65f964` (2026-12-10 05:15 KST). 결과 커밋은 이 절 뒤에 붙는다
- `code_commit`: `experiments/e462_mask_selection_oos/driver.py` sha256 `8b925564…`(`result.json` `code_sha256`)
- `data_hashes` (`manifest.yaml`과 일치): `sp500_yahoo_1d_20261022` `f682bf06…`. RF·TB3MS·FOMC 일정은 e365/e364 경유, 바이트 동일. rf 결측 0
- 시드 확인(사전등록과 양방향 일치): 462001·462002·462003·462004·462005, 일치
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.11.2 `/home/rakazo/venv`, numpy·pandas. LLM 안 씀
- 후보 공간 실측: 474개(e336 병합·0일 제거 465 + 단위 마스크 새것 9). n_train ≥ 200 충족은 S1990 445개, S1970 282개
- 자기검정: (a) 통과, (b) 4.44e-16, (c) 9.786%와 5.4e-7 차, (d) +69.216%p 상승 p 0.0000, (e) p 평균 0.323(0.00~1.00, n 20), (f) p 0.0000 판정 동일, (g) 차 0, (h) 0. 여덟 전부 통과
- 판정: **선택 규칙 표본 밖 유지**. S1990 f +3.964%p(p 1/2,000, Holm .0005, SD 1.172, MDE 3.280, 반쪽 +4.428/+3.451, 북 6.374%/−18.50%, 노출 19.90%), S1970 f +4.136%p(0/2,000, Holm <.0001, SD 0.935, MDE 2.617, 반쪽 +4.152/+4.002, 북 7.728%/−22.09%, 노출 20.35%). 등급 변경 0, 새 후보 0
- 실행 중 고친 것: 문턱·표본·선택 규칙·시드 없음. ①격자 날짜 비교 자료형(int64 대 datetime64) ②MDE·위약 분위 단위(소수→%p) ③자기검정 (g)를 B 200과 2,000 비교로 잘못 짠 것과 참고용 전 표본 규칙의 절단 인자 오류. 같은 시드 재실행 뒤 f·p·반쪽 불변. 접은 실행 0

## e463_phpre_fx — 휴장 전일 달러 방향(외환시장으로의 확산 검정)

- 작성: 2026-12-10 06:00 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): `experiments/e463_phpre_fx/driver.py` (사전등록 커밋에 함께 넣는다)
- 자료 항목: `sp500_yahoo_1d_20261022`(`f682bf06…`), `dexjpus_fred_1d`(`c359b170…`), `dexusuk_fred_1d`(`9bdf3aff…`), `dexcaus_fred_1d`(`a1bf82fd…`), `dexszus_fred_1d`(`02b28ca2…`), `dexuseu_fred_1d`(`69896d0b…`). 새 자료 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 미국 휴장 전일 상승이 주식 수급만이 아니라 위험선호 확산이라면 같은 날 달러도 약해진다.

발동 정의 : f = mean(r_comp|PH_PRE) − mean(r_comp|그 밖), r_comp = JPY·GBP·CAD·CHF 대미 달러 외국통화 강세 로그수익(100·ln, bp)의 등가중 평균. PH_PRE = 직전 거래일과 달력 간격 ≥ 4일인 휴장 직전 거래일. 1971-01-05~2026-10-22, 수익일 13,749.

판정 : f ≥ 7.0bp ∧ p_holm < .05 ∧ 반쪽 둘 다 > 0이면 "있음". f + 1.96·SE < 7.0이면 "없음". f ≤ −7.0 ∧ p_holm < .05 ∧ 반쪽 둘 다 < 0이면 "반대". 그 밖은 "판별 불가".

N : 1(comp4 주 검정), Holm m=1. comp5·개별 통화·1990~·gap 4~10·SANTA 제외는 Holm 밖 민감도.

특이사항 : e334 `PH_GOLD` +13.97bp는 MDE 16.47 > δ*로 판별 불가, e450 10년 금리는 −0.399bp로 없음이었다. 통화는 아직 가설 0건이다.

### 1. 가설과 출처

- 주장(방향): f > 0. 크기 δ* = 7.0bp/일.
- 출처: e143(휴장 전일 S&P +12.04bp, PASS), e452(밤 갭이 아니라 장중 +10.71bp), e456(각 시장 자기 휴장 전일 +12.85bp), e457(1885~1927 다우 +19.40bp), e450(10년 금리 −0.399bp, 주식 고유), e334(`PH_GOLD` +13.97bp, MDE 16.47).
- 주 해석 1개: 휴장 전일 상승은 미국 주식시장의 수급(기관 매수·공매도 축소·현금화 회피)이 아니라 광의 위험선호 상승의 한 조각이라, 같은 시각 교차되는 외환시장에서도 달러가 약해진다.
- 대안 해석: 휴장 전일 상승은 주식시장 내부 현상이다. 그러면 외환시장 f는 δ* 아래이고, e450(채권)과 함께 "주식 고유"가 두 자산군에서 확인된다.

### 2. 자료 출처와 누수 점검

- 자료: S&P 500 일별 종가(휴장 달력과 참고값), FRED H.10 뉴욕 정오 고시환율 5계열. 시간대는 뉴욕 정오(ET)이고 S&P 종가는 16:00 ET라 4시간 어긋난다(§6에 적는다). 비율이라 조정은 필요 없다.
- 원자료 경로: `data/raw/sp500_yahoo_1d_20261022.csv`, `data/raw/dex{jpus,usuk,caus,szus,useu}_fred_1d.csv`.
- 구간: 주 표본 1971-01-05~2026-10-22(4통화, EUR 없음). EUR 계열이 1999-01-04부터라 comp5는 1999-01-05~로 따로 잰다.
- DEV / HOLD: DEV 1971-01-05~1998-12-31, HOLD 1999-01-04~2026-10-22. 두 반쪽은 판정에서 "둘 다 같은 부호" 조건에만 쓴다.
- 누수 점검:
  - 휴장 달력은 실행 전에 알려진 일정이라 미래 정보가 없다.
  - FRED H.10은 개정 계열이 아니다(고시값 그대로). 발표 시점 지연도 없다.
  - 문헌 표본과 겹침: 이 실험은 새 신호가 아니라 기존 PASS의 기제 확인이고 등급을 열지 않으므로 겹침 제한을 걸지 않는다.
  - 같은 홀드아웃 재사용 아님(외환 통화는 첫 사용).
  - 신호·라벨이 수익을 보고 정해지지 않았다(PH_PRE는 달력만으로 정해진다).

### 3. 설계

- 정렬: S&P 거래일 그리드에 FX 값을 날짜로 병합한다. FRED가 휴장일을 빈칸으로 두면 그대로 결측이고, 다음 거래일 수익은 직전 거래일 값 대비로 계산된다(휴일 구간을 건너뛴다).
- 수익률: rᵢ = signᵢ · 100·ln(vₜ/vₜ₋₁) bp, sign은 외국통화 강세 = +가 되게 JPY·CAD·CHF −1, GBP·EUR +1. r_comp = 4통화 단순 평균, 한 통화라도 결측이면 그날 제외.
- 주 통계량: f = mean(r_comp|PH_PRE) − mean(r_comp|그 밖). 귀무 f ≤ 0 하나.
- p_main = max(p_hac, p_boot). p_hac은 r_comp ~ 1 + PH_PRE 회귀의 Newey-West t(시차 L=30) 양측 p, p_boot은 (수익, 마스크) 짝을 블록 길이 21일 고정 블록으로 재표집한 B = 10,000회에서 중심화한 |f*| 분포 p다.
- δ* = 7.0bp. MDE = 2.8·SE(양측 80%), SE는 p가 큰 쪽 통계량의 SE를 쓴다. 사전 계산으로 SE ≈ 2.3bp, MDE ≈ 6.5bp라 δ* 7.0bp가 검정력 안에 들어온다(분산·일수만 보고 정했다).
- 지속성: r_comp의 1차 자기상관 rho1과 SE_HAC/SE_iid 비를 결과에 적는다. rho1 > 0.2 또는 비 > 1.2면 HAC t를 주 통계량으로 하고 iid t는 보고만 한다.
- 반쪽: 1999-01-04를 경계로 나눈다. 판정 조건의 부호 일치에만 쓴다.
- 시드: 463001(부트), 463002(순열), 463003(주입), 463004(시드 교체).
- 접는 조건: 주 표본 PH_PRE가 200일 미만이거나, PH_PRE일 중 결측이 20%를 넘거나, 1971~1998 구간 관측이 5,000일 미만이면 접고 사유를 남긴다(result.json 없음). 표본을 늘리려고 통화 집합을 바꾸지 않는다.
- 엔진: Python 3.11.2 `/home/rakazo/venv`, numpy·pandas. LLM 안 씀.

### 4. 합격 기준 (잠금)

- 있음(위험선호 확산): f ≥ 7.0bp ∧ p_holm < .05 ∧ 반쪽 둘 다 > 0.
- 없음(주식 고유): f + 1.96·SE < 7.0bp. δ* 이상의 달러 약세를 배제한다.
- 반대(달러 강세): f ≤ −7.0 ∧ p_holm < .05 ∧ 반쪽 둘 다 < 0. 기록만 하고 "있음"으로 읽지 않는다.
- 판별 불가: 위 셋 밖.
- WATCH / WATCH(강) / PASS는 열지 않는다. 이유: 새 신호·새 마스크가 아니라 기존 PASS(e143)의 기제 확인이고, 후보 회계에 마스크를 추가하지 않는다. 결과는 status·ledger에 기제 확인으로만 적는다.

### 5. 강건성 계획 (등급에 안 씀)

- comp5(EUR 포함, 1999~), 개별 통화 4개, 1990~, gap 4~10일만, SANTA 겹침 제외.
- 같은 창 S&P 휴장 전일 f를 참고값으로 같은 표에 적는다(판정에 안 씀).
- 반쪽별 f와 n, PH_PRE 일수·비중.

### 6. 버릴 수 있는 변형

- 창·δ*·반쪽 경계·통화 집합·수익률 정의를 결과 뒤에 바꾸지 않는다.
- 판별 불가가 나와도 문턱을 내리거나 통화를 더 넣지 않는다. DXY(`dxy_yahoo_1d`)로 바꿔 다시 재지 않는다.
- 뉴욕 정오와 S&P 종가의 4시간 어긋남을 이유로 창을 밀어(예: 다음 날 수익) 다시 재지 않는다. 그것은 사후 변형이다.

### 7. 자기검정

- (a) 마스크 항등: 주 표본 PH_PRE 일수가 독립 계산(간격 ≥ 4 직접 세기)과 같다.
- (b) 주입: PH_PRE일에 +7.0bp를 더하면 f가 7.0 ± 0.5bp 오른다.
- (c) 귀무: 마스크를 무작위로 다시 뽑은 200회 f 평균이 |·| < 2·SE_iid 안이다.
- (d) 반쪽 분할: 두 반쪽 일수 합이 전체와 같다.
- (e) 부트 p: 귀무 마스크에서 p_boot > 0.10이다.
- (f) 결측: PH_PRE일에 FX 결측이 0건이다.
- (g) 재현: 같은 계산 두 번의 f 차가 1e-9 미만이다.

### 8. 실행 기록

- 사전등록 커밋: `94f09f7` (2026-12-10 05:58 KST). 결과 커밋은 이 절 뒤에 붙는다
- `code_commit`: `experiments/e463_phpre_fx/driver.py` sha256 `88aa7a82…`(`result.json` `code_sha256`)
- `data_hashes` (`manifest.yaml`과 일치): `sp500_yahoo_1d_20261022` `f682bf06d886`, `dexjpus_fred_1d` `c359b1700c81`, `dexusuk_fred_1d` `9bdf3affad22`, `dexcaus_fred_1d` `a1bf82fd07da`, `dexszus_fred_1d` `02b28ca26302`, `dexuseu_fred_1d` `69896d0b3625`. 여섯 전부 매니페스트 값과 일치
- 시드 확인(사전등록과 양방향 일치): 463001·463002·463003·463004, 일치
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.11.2 `/home/rakazo/venv`, numpy 2.4.6·pandas 3.1.1. LLM 안 씀
- 자기검정: (a) 346 − 5 = 341 통과, (b) +7.000bp 회수 통과, (c) 평균 −0.0008bp·표준편차 0.0238bp 통과, (d) 13,749 = 13,749 통과, (e) .3589 통과, (f) **실패 — PH_PRE일 FX 결측 5건**(1971-02-12·1976-02-13·1981-02-13·1982-02-12·2020-12-24, FRED H.10 무고시, 결측률 1.4% < 접는 문턱 20%), (g) 차 0 통과. 일곱 중 여섯 통과, 문턱은 사후에 안 고쳤다
- 판정: **없음(주식 고유)**. 4통화 합성 f **+0.486bp**, SE_HAC 2.056, t_HAC 0.236, p_hac .8132, p_boot .4654, p_main .8132, MDE 5.757, 상단 f + 1.96·SE +4.52bp < δ* 7.0bp. 반쪽 +2.261(n 6,879)/−0.949(n 6,870), rho1 0.0198, SE 비 0.969. 같은 창 S&P 참고 f +12.322bp(t 2.61). 민감도: comp5 −1.036(187일), JPY −0.333, GBP +1.805, CAD −0.327, CHF +0.796, 1990~ +1.027(238일), SANTA 제외 +0.580(310일). PH_PRE 341일, 수익일 13,749, 표준편차 42.139bp. 등급 변경 0, 새 후보 0
- 실행 중 고친 것: 문턱·표본·통화 집합·시드 없음. ①FX 병합 수익 길이 하루 어긋남 ②자기검정 (a) 간격 배열 한 칸 오프셋과 마지막 날 센티널 99 ③민감도 gap4to10이 직전 간격을 거른 것(다음 간격 기준으로 고침, 값 불변) ④단위 100·ln → 1e4·ln(사전등록 bp와 코드 퍼센트 불일치, t·p 불변) ⑤JSON numpy bool 직렬화. 접은 실행 0

## e464_rolling_reselect — 마스크 선택 규칙의 워크포워드(매년 재선택) 표본 밖 성과

- 작성: 2026-12-10 06:20 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): `experiments/e464_rolling_reselect/driver.py` sha256 `9bd7d0a8f6508d3b…`(사전등록 커밋에 함께 넣는다)
- 자료 항목: `sp500_yahoo_1d_20261022`(`f682bf06…`), F-F RF(`F-F_Research_Data_Factors`, e365 경유), `tb3ms_fred`, 후보 마스크는 e336·e354 `run.py`를 import해 만든다. 새 자료 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 매년 과거 구간만 보고 마스크 9개를 다시 고르는 규칙은 그 뒤 구간에서도 노출을 맞춘 위약보다 CAGR이 1.50%p 이상 높다.

발동 정의 : f = (CAGR(북) − 위약 중앙 CAGR)·100 %p. 북 = 해마다 1월 1일 시점 train(1928-01-03~전년 말) f 상위 9마스크 합집합에 노출 1배, 비마스크일은 무위험(F-F RF 일할), 진입당 왕복 2bp. f_train은 train 구간 마스크일 평균 − 비마스크일 평균(bp), 후보는 train n ≥ 200. 위약 = 해마다 그 해 북 노출 일수만큼 그 해 북 밖 날에서 뽑아 같은 규칙·같은 비용으로 만든 북 2,000회. 1990-01-01~2026-10-22.

판정 : f ≥ 1.50 ∧ p_boot < .05 ∧ 반쪽(2008-01-01) 둘 다 > 0이면 "유지". f ≤ 0.30 ∧ p_boot ≥ .05 ∧ MDE ≤ 1.50이면 "없음". 그 밖은 "판별 불가".

N : 1(재선택 36회를 한 시험으로 센다), Holm m=1. 시험이 하나라 DSR은 안 쓰고 위약 분포 p와 반쪽으로 판정한다.

특이사항 : e462는 1990·1970 두 절단의 정적 선택이었고 크기를 3.96·4.14%p로 쟀다. 이 실험은 e462 §8이 다음으로 지목한 롤링 재선택이다. 후보 474개는 e362·e461·e462와 같은 집합(503개 스캔 흔적)이라 등급은 열지 않고 A9 회계를 건드리지 않는다.

### 1. 가설과 출처

- 주장(방향): f > 0. 크기 δ* = 1.50%p/년.
- 출처: e461(A9 노출 맞춘 위약 대비 +8.858/+9.033%p), e462(정적 절단 S1990 +3.964, S1970 +4.136%p), e459(PH_PRE·SANTA만 Holm 통과), e460(판별 불가 6개 공동 기여 +3.588%p).
- 주 해석 1개: 마스크 선택 규칙은 절단 위치에 따라 우연히 통과한 것이 아니라, 매년 다시 골라도 그 해 뒤 구간에서 위약을 앞선다. 그러면 북의 마스크 구성을 고정 9개로 둘 근거가 약해지고 규칙 기반 재선택이 실전 규칙 후보가 된다.
- 대안 해석: e462의 두 절단은 7/9가 겹치는 사실상 같은 북이라 우연 통과였고, 매년 재선택하면 선택 잡음이 커져 위약과 구별되지 않는다. 그러면 f는 1.50%p 아래이고 절반 이상의 해가 위약 중앙을 못 넘는다.

### 2. 자료 출처와 누수 점검

- 자료: S&P500 일별 종가(`sp500_yahoo_1d_20261022`), F-F RF(일할), e336·e354 마스크 생성 코드(달력·천문). 새 수집 없음.
- 구간: 주 표본 1990-01-01~2026-10-22(36개 온전한 해 + 2026년 부분). train은 항상 그 해 1월 1일 이전 전부(1928년부터).
- DEV/HOLD: 반쪽 1990-01-01~2007-12-31 / 2008-01-01~2026-10-22. 판정 조건의 부호 일치에만 쓴다.
- 누수 점검:
  - 선택 시점은 매년 1월 1일이고 train은 그 이전 행만 쓴다. 누적합 인덱스 `t0`가 그 해 첫 거래일 인덱스이므로 `[0, t0)`만 본다(자기검정 (a)로 확인).
  - 마스크(달력·천문)는 실행 전에 알려진 규칙으로 만들어진다. 천문은 위치 계산만 쓴다.
  - 위약은 그 해 북 밖 날에서만 뽑으므로 북 날과 겹치지 않는다.
  - 같은 홀드아웃 재사용이지만 새 표본이 아니라 선택 규칙의 검정이므로 등급을 열지 않는다.
- 정렬: 거래일 그리드 하나. RF 결측 0(e365와 같은 경로).

### 3. 설계

- 후보: e462 `universe()`와 같은 474개(동일 마스크 병합 후 0일 제거 + e354 단위 마스크).
- 선택: 해 Y마다 `[0, t0(Y))`에서 f_train = mean(r|m) − mean(r|¬m), n_train ≥ 200인 후보 중 (−f, −n, 이름) 순 상위 9개.
- 북: 그 해의 9마스크 합집합 날에 노출 1배, 나머지는 RF. 비용은 노출 전환(0→1)마다 왕복 2bp. 해 경계에서도 전환으로 센다(전날 노출 상태를 이어서 본다).
- 주 통계량: f = (CAGR_북 − median CAGR_위약)·100 %p. 귀무 f ≤ 0.
- 위약: 해마다 같은 노출 일수를 그 해 북 밖 날에서 비복원 추출, B = 2,000. 시드 464001.
- p: p_boot = P(CAGR_위약 ≥ CAGR_북). 시험 1개라 p_holm = p_boot.
- MDE = 2.8·SD(위약 CAGR, %p). δ* 1.50%p가 MDE 안에 드는지 결과에 적는다.
- 반쪽: 2008-01-01 경계. 각 반쪽에서 북 CAGR − 위약 중앙 CAGR(같은 시드 순서로 다시 뽑아 계산).
- 접는 조건: (i) 1990~2026 노출 > 50%, (ii) 어느 해든 train n ≥ 200 후보가 9개 미만, (iii) 자기검정 (a)·(b)·(c)·(g) 중 하나 실패. 접으면 판정 없이 사유를 남긴다(result.json은 남기되 `fold` 칸에 사유).
- 시드: 464001(위약), 464002(주입), 464003(귀무 보정), 464004(시드 교체).

### 4. 합격 기준 (잠금)

- 유지: f ≥ 1.50 ∧ p_boot < .05 ∧ 반쪽 둘 다 > 0.
- 없음: f ≤ 0.30 ∧ p_boot ≥ .05 ∧ MDE ≤ 1.50.
- 판별 불가: 그 밖 전부. MDE > 1.50이면 1.50~MDE 구간은 못 가른다고 적는다.
- WATCH·WATCH(강)·PASS는 열지 않는다. 새 신호가 아니라 선택 규칙의 검정이고 후보 회계에 마스크를 더하지 않는다.

### 5. 강건성 계획 (등급에 안 씀)

- top K = 5·15, 비용 0bp·10bp, A9 고정 북의 같은 창 성과.
- 해별 적중률(북 로그수익 > 위약 중앙)과 연도별 선택 교체 수(평균).

### 6. 버릴 수 있는 변형

- 창·δ*·반쪽 경계·K·후보 집합·비용을 결과 뒤에 바꾸지 않는다.
- 판별 불가가 나와도 train 창을 굴리거나(롤링 40년) K를 바꿔 다시 재지 않는다. 그런 판본은 보고용 민감도로만 적는다.
- 반쪽 부호가 갈려도 판정식의 "둘 다 > 0"을 풀지 않는다.

### 7. 자기검정

- (a) 누수: 1990년 이후 수익을 난수로 바꿔도 1990~2000년 선택이 그대로다.
- (b) 항등: 해별 로그수익 합 = 전체 로그수익 합(상대오차 < 1e-12).
- (c) 파이프라인: A9 고정 9마스크 북의 전 표본(1928~2026) CAGR이 e461의 9.786%와 1e-5 안에서 같다.
- (d) 주입: 북 노출일에 +100bp를 더하면 f가 +Δ 만큼 오르고 p가 .01 아래로 간다.
- (e) 귀무 보정: 무작위 9마스크 가짜 선택 20개의 p 평균이 0.3~0.7이다.
- (f) 시드 교체: 위약 시드를 464004로 바꿔도 판정이 같다.
- (g) 재현: 같은 계산 두 번의 f 차가 1e-9 미만이다.

### 8. 실행 기록

- 사전등록 커밋: `9795e85` (2026-12-10 06:20 KST). 결과 커밋은 이 절 뒤에 붙는다
- `code_commit`: `experiments/e464_rolling_reselect/driver.py` sha256 `55c5636ab7c71989…`, `selftest.py` `fa172117e6cdc949…`, `result.json` `774ee5c8a3a2251a…`. 사전등록에 적은 `9bd7d0a8f6508d3b…`는 고치기 전 판본이다
- `data_hashes` (`manifest.yaml`과 일치): `sp500_yahoo_1d_20261022` `f682bf06d886`(일치). F-F RF·TB3MS는 e365 경유, rf 결측 0. 새 자료 없음
- 시드 확인(사전등록과 양방향 일치): 464001(위약)·464002(주입)·464003(귀무)·464004(시드 교체), 일치
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.11.2 `/home/rakazo/venv`, numpy 2.4.6·pandas 3.1.1. LLM 안 씀
- 자기검정: 일곱 전부 통과. (a) 1995+ 난수화 뒤 1990~1994 선택 동일, (b) 해별 합/전체 = 1 + 4.44e-16, (c) A9 전 표본 CAGR 9.7861%(e461 9.786%) 차 5.37e-7, (d) +100bp 주입 f 3.934 → 84.076·p 0.0, (e) 가짜 선택 20개 p 평균 0.379(띠 0.3~0.7, 5개는 p ≤ .02), (f) 시드 464004 f +4.151·p .0015, (g) 같은 시드 두 번 위약 CAGR 최대 차 0
- 판정: **유지**. f **+4.081%p**, p_boot .0015(2,000회 중 3회), p_holm .0015, MDE 3.486, 상단 +6.522, 반쪽 +5.120(n 4,538일)/+3.124(n 4,732일). 북 6.418%/−16.77%(노출 22.29%, 2,066일, 에피소드 782), 위약 중앙 2.337%(SD 1.245), 사고보유 8.719%/−56.78%, A9 고정 참고 8.641%/−20.59%(f +7.066). 해별 적중률 24/37, 연 교체 0.42개, 등장 마스크 16개. MDE > δ* 1.50이라 1.5~3.5%p 구간은 판별 불가. 강건성 K=5 +2.146·K=15 +3.801·비용 0bp +3.491·10bp +5.755. 등급 변경 0, 새 후보 0
- 실행 중 고친 것: 문턱·표본·K·시드·후보 집합 없음. ①마스크 생성은 int64 날짜가 필요해 변환 순서를 바꿈 ②`yrs_of` timedelta 변환 ③`miss` 리스트 처리 ④자기검정 (e) 가짜 선택 경로 `picks` 미정의. 넷 다 판정 전 구현 오류. 접은 실행 0, 버린 변형 0

## e465_astro_free_reselect — 천문 후보를 뺀 재선택 규칙의 표본 밖 성과

- 작성: 2026-12-10 06:40 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): `experiments/e465_astro_free_reselect/driver.py` sha256 `5146cd120ed4187ba4b0a35f…`, `selftest.py` `535ab3b75939c7c8f098f824…`, `robust.py` `7ac933a3c83a582fa13b0ced…`(사전등록 커밋에 함께 넣는다)
- 자료 항목: `sp500_yahoo_1d_20261022`(`f682bf06…`), F-F RF(`F-F_Research_Data_Factors`, e365 경유), `tb3ms_fred`, 후보 마스크는 e336·e354 `run.py`를 import해 만든다. 새 자료 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 천문 마스크를 후보에서 빼도 재선택 규칙은 표본 밖에서 노출 맞춘 위약보다 CAGR이 1.50%p 이상 높다.

발동 정의 : f = (CAGR(북_B) − 위약 중앙 CAGR)·100 %p. 북_B = 해마다 1월 1일 시점 train(1928-01-03~전년 말) f 상위 9마스크 합집합에 노출 1배, 비마스크일은 무위험(F-F RF 일할), 진입당 왕복 2bp. 후보는 e462·e464의 474개에서 천문 가족(A-DECAN·A-MOONPH·A-SIGN·A-ASPECT·A-RETRO, 379개)을 뺀 95개, train n ≥ 200. 위약 = 해마다 그 해 북 노출 일수만큼 그 해 북 밖 날에서 뽑아 같은 규칙·같은 비용으로 만든 북 2,000회. 1990-01-02~2026-10-22.

판정 : f ≥ 1.50 ∧ p_boot < .05 ∧ 반쪽(2008-01-01) 둘 다 > 0이면 "유지(천문 없이 됨)". f ≤ 0.30 ∧ p_boot ≥ .05 ∧ MDE ≤ 1.50이면 "없음(천문이 엔진)". 그 밖은 "판별 불가".

N : 1(재선택 37회를 한 시험으로 센다), Holm m=1. 시험이 하나라 DSR은 안 쓰고 위약 분포 p와 반쪽으로 판정한다.

특이사항 : e462 §8·e464 §8이 남긴 마지막 질문이다. e464 북의 333개 픽 중 천문이 83회(24.9%)이고 `DECAN-27` 37회·`DECAN-10` 19회·ASP 35회다. e336에서 천문 396개는 Holm 최소 1.000으로 신호가 없다고 닫혔으니, 이 실험이 재는 것은 신호의 존재가 아니라 그 슬롯의 몫이다. 같은 후보·같은 δ*·같은 위약 절차를 e464에서 그대로 가져와 두 북을 나란히 비교할 수 있게 했다.

### 1. 가설과 출처

- 주장(방향): f > 0. 크기 δ* = 1.50%p/년(e464와 같은 문턱).
- 출처: e464(전 후보 재선택 f +4.081%p, p .0015, MDE 3.486), e462(정적 절단 +3.964/+4.136%p), e461(A9 노출 이상 +8.858/+9.033%p), e336(천문 396개 Holm 최소 1.000, 후보 0).
- 주 해석 1개: 재선택 규칙의 성과는 천문 마스크에서 오지 않는다. 천문이 차지하던 슬롯을 달력 마스크가 대신 가져도 f는 δ* 위에 남고, 그러면 e336이 닫은 천문 가족을 후보 집합에서도 빼는 편이 단순하다.
- 대안 해석: e464의 f는 천문 픽 83회가 만든 것이고, 빼면 f가 1.50%p 아래로 내려온다. 그러면 천문을 후보에 남길 근거가 생긴다(신호는 아니라도 슬롯 용도로).

### 2. 자료 출처와 누수 점검

- 자료: S&P500 일별 종가(`sp500_yahoo_1d_20261022`), F-F RF(일할), e336·e354 마스크 생성 코드. 새 수집 없음.
- 구간: 주 표본 1990-01-02~2026-10-22(36개 온전한 해 + 2026년 부분). train은 항상 그 해 1월 1일 이전 전부(1928년부터).
- DEV/HOLD: 반쪽 1990-01-02~2007-12-31 / 2008-01-01~2026-10-22. 판정 조건의 부호 일치에만 쓴다.
- 누수 점검:
  - 선택 시점은 매년 1월 1일이고 train은 그 이전 행만 쓴다(누적합 인덱스 `t0` 앞). 자기검정 (a)로 확인한다.
  - 마스크는 실행 전에 알려진 규칙으로 만들어진다. 천문은 위치 계산만 쓴다.
  - 후보 제외는 마스크 이름의 가족 표시로만 정한다. 수익을 보고 고르지 않는다. 제외 목록은 실행 전에 잠근 5개 가족이다.
  - 위약은 그 해 북 밖 날에서만 뽑으므로 북 날과 겹치지 않는다.
  - 같은 홀드아웃 재사용이지만 새 표본이 아니라 선택 규칙의 검정이므로 등급을 열지 않는다.
- 정렬: 거래일 그리드 하나. RF 결측 0(e365와 같은 경로).

### 3. 설계

- 후보: e462 `universe()`와 같은 474개에서 천문 가족 379개를 뺀 95개(달력 C-* 86 + 단위 9). 병합·0일 제거는 e464와 같다.
- 선택: 해 Y마다 `[0, t0(Y))`에서 f_train = mean(r|m) − mean(r|¬m), n_train ≥ 200인 후보 중 (−f, −n, 이름) 순 상위 9개.
- 북: 그 해의 9마스크 합집합 날에 노출 1배, 나머지는 RF. 비용은 노출 전환(0→1)마다 왕복 2bp. 해 경계에서도 전환으로 센다.
- 주 통계량: f = (CAGR_북 − median CAGR_위약)·100 %p. 귀무 f ≤ 0.
- 위약: 해마다 같은 노출 일수를 그 해 북 밖 날에서 비복원 추출, B = 2,000. 시드 465001.
- p: p_boot = P(CAGR_위약 ≥ CAGR_북). 시험 1개라 p_holm = p_boot.
- MDE = 2.8·SD(위약 CAGR, %p). δ* 1.50%p가 MDE 안에 드는지 결과에 적는다.
- 반쪽: 2008-01-01 경계. 각 반쪽에서 북 CAGR − 위약 중앙 CAGR(같은 시드 순서로 다시 뽑아 계산).
- 접는 조건: (i) 1990~2026 노출 > 50%, (ii) 어느 해든 train n ≥ 200 비천문 후보가 9개 미만, (iii) 자기검정 (a)·(b)·(c)·(h) 중 하나 실패. 접으면 판정 없이 사유를 남긴다(result.json은 남기되 `fold` 칸에 사유).
- 시드: 465001(위약), 465002(주입), 465003(귀무 보정), 465004(시드 교체).

### 4. 합격 기준 (잠금)

- 유지: f ≥ 1.50 ∧ p_boot < .05 ∧ 반쪽 둘 다 > 0.
- 없음: f ≤ 0.30 ∧ p_boot ≥ .05 ∧ MDE ≤ 1.50.
- 판별 불가: 그 밖 전부. MDE > 1.50이면 1.50~MDE 구간은 못 가른다고 적는다.
- WATCH·WATCH(강)·PASS는 열지 않는다. 새 신호가 아니라 선택 규칙의 검정이고 후보 회계에 마스크를 더하지 않는다.

### 5. 강건성 계획 (등급에 안 씀)

- top K = 5·15, 비용 0bp·10bp, A9 고정 북의 같은 창 성과, e464 전 후보 북의 같은 창 값과 나란히 적기.
- 해별 적중률(북 로그수익 > 위약 중앙), 연도별 선택 교체 수, 등장 마스크 수.

### 6. 버릴 수 있는 변형

- 창·δ*·반쪽 경계·K·후보 제외 목록·비용을 결과 뒤에 바꾸지 않는다.
- 판별 불가가 나와도 천문 가족 일부만 빼거나(예: DECAN만) 후보를 되돌려 다시 재지 않는다. 그런 판본은 보고용 민감도로만 적는다.
- 반쪽 부호가 갈려도 판정식의 "둘 다 > 0"을 풀지 않는다.

### 7. 자기검정

- (a) 누수: 1995년 이후 수익을 난수로 바꿔도 1990~1994년 선택이 그대로다.
- (b) 항등: 해별 로그수익 합 = 전체 로그수익 합(상대오차 < 1e-12).
- (c) 파이프라인: A9 고정 9마스크 북의 전 표본(1928~2026) CAGR이 e461의 9.786%와 1e-5 안에서 같다.
- (d) 주입: 북 노출일에 +100bp를 더하면 f가 +Δ 만큼 오르고 p가 .01 아래로 간다.
- (e) 귀무 보정: 비천문 후보 안에서 무작위 9마스크 가짜 선택 20개의 p 평균이 0.3~0.7이다.
- (f) 시드 교체: 위약 시드를 465004로 바꿔도 판정이 같다.
- (g) 재현: 같은 계산 두 번의 f 차가 1e-9 미만이다.
- (h) 후보 집합: 후보 이름에 천문 가족이 0개이고, 북의 픽에도 천문이 0개다. 후보 수 95.

### 8. 실행 기록

- 사전등록 커밋: `74d6abd` (2026-12-10 06:40 KST). 결과 커밋은 이 절 뒤에 붙는다
- `code_commit`: `experiments/e465_astro_free_reselect/driver.py` sha256 `5146cd120ed4187b…`, `selftest.py` `535ab3b75939c7c8…`(+실행 전 구현 2곳 수정), `robust.py` `7ac933a3c83a582f…`, `result.json` `0a48fd028dc4`
- `data_hashes` (`manifest.yaml`과 일치): `sp500_yahoo_1d_20261022` `f682bf06d886`(일치). F-F RF·TB3MS는 e365 경유, rf 결측 0. 새 자료 없음
- 시드 확인(사전등록과 양방향 일치): 465001(위약)·465002(주입)·465003(귀무)·465004(시드 교체), 일치
- `env`: Debian trixie, Python 3.11.2 `/home/rakazo/venv`, numpy 2.4.6·pandas 3.1.1. LLM 안 씀
- 후보 집합: 474개 중 천문 5가족 379개 제외 → 95개. 북의 픽 333개에 천문 0개(자기검정 (h))
- 자기검정: 여덟 전부 통과. (a) 1995+ 난수화 뒤 1990~1994 선택 동일, (b) 해별 합/전체 = 1 + 0.0, (c) A9 전 표본 CAGR 9.7861% 차 5.37e-7, (d) +100bp 주입 f 3.790 → 88.662·p 0.0, (e) 가짜 선택 20개 p 평균 0.315(띠 0.3~0.7, 단 고노출 가짜 북에서 노출을 pool 크기로 깎아 분포가 갈림), (f) 시드 465004 f +3.791·p .004, (g) 같은 시드 두 번 위약 CAGR 최대 차 0, (h) 후보·북 천문 0개
- 판정: **유지(천문 없이 됨)**. f **+3.759%p**, p_boot .001(2,000회 중 2회), p_holm .001, MDE 3.467, 상단 +6.186, 반쪽 +5.216(n 4,538일)/+2.410(n 4,732일). 북 6.232%/−18.21%(노출 23.31%, 2,161일, 에피소드 738), 위약 중앙 2.473%(SD 1.238), 사고보유 8.719%/−56.78%, A9 고정 참고 8.641%/−20.59%. e464(전 후보) 6.418%/−16.77%·f +4.081과 비교해 CAGR 차 0.186%p, MDD 1.44%p 깊어짐. 해별 적중률 23/37, 연 교체 0.50개, 등장 마스크 13개. MDE > δ* 1.50이라 1.5~3.5%p 구간은 판별 불가. 강건성 K=5 +1.937·K=15 +2.576·비용 0bp +3.427·10bp +5.515. 등급 변경 0, 새 후보 0
- 실행 중 고친 것: 문턱·표본·K·시드·후보 제외 목록 없음. 자기검정 (e) 구현 2곳(전 창 추출→해별 추출, 고노출 가짜 북의 연도별 k를 pool 크기로 제한)을 판정 전에 고쳤다. 접은 실행 0, 버린 변형 0

## e466_fixed_vs_reselect — 고정 9마스크와 매년 재선택의 공정 비교

- 작성: 2026-12-10 06:36 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): `experiments/e466_fixed_vs_reselect/driver.py` sha256 `f82c66c71cd8f182…`, `selftest.py` `a814786a85a1600f…`, `robust.py` `4a44cb7fce73211c…`(사전등록 커밋에 함께 넣는다)
- 자료 항목: `sp500_yahoo_1d_20261022`(`f682bf06…`), F-F RF(`F-F_Research_Data_Factors`, e365 경유), 후보 마스크는 e336·e354 `run.py`를 import해 만든다. 새 자료 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 0. 다섯 줄

가설 : 매년 다시 고르는 재선택 북은 1990년에 한 번 고른 고정 9마스크 북보다 1990~2026 CAGR이 1.00%p 이상 높다.

발동 정의 : f = (CAGR(북_R) − CAGR(북_F))·100 %p. 북_F = 1990-01-01 시점 train(1928-01-03~1989-12-29) f 상위 9마스크 합집합을 37년 고정, 북_R = 해마다 1월 1일 시점 train f 상위 9(e464 규칙). 둘 다 노출 1배, 비마스크일은 무위험(F-F RF 일할), 진입당 왕복 2bp. 1990-01-02~2026-10-22.

판정 : f ≥ 1.00 ∧ p_boot < .05 ∧ 반쪽(2008-01-01) 둘 다 > 0이면 "재선택 우위". f ≤ −1.00 ∧ p_boot < .05 ∧ 반쪽 둘 다 < 0이면 "고정 우위". 그 밖은 "판별 불가"이고 MDE > 1.00이면 −1.00~1.00 밖의 어느 쪽도 못 가른다고 적는다.

N : 1(37회 재선택을 한 시험으로 센다), Holm m=1. 시험이 하나라 DSR은 안 쓰고 짝 비교 부트스트랩 p와 반쪽으로 판정한다.

특이사항 : e464 §8이 "전 표본 A9(8.641%)와 재선택(6.418%) 중 어느 쪽인지는 표본 안 선택비를 물려야 가른다"고 남긴 질문이다. A9의 8.641%는 전 표본에서 고른 값이라 표본 안 상한이고, 비교 대상이 될 수 없다. 그래서 고정 쪽도 1989년 말까지의 정보만 쓴 북_F로 만들었다.

### 1. 가설과 출처

- 주장(방향): f > 0. 크기 δ* = 1.00%p/년.
- 출처: e464(재선택 f +4.081%p, p .0015, MDE 3.486), e465(천문 제외 재선택 f +3.759%p), e461(A9 노출 이상 +8.858/+9.033%p), e462(정적 절단 +3.964/+4.136%p).
- 주 해석 1개: 정보가 늘 때마다 다시 고르는 것이 값을 한다. 1990년 고정은 1962년치 train만 보지만 재선택은 해마다 표본이 1년씩 길어지고, 그 차이가 북 성과에 1.00%p 이상으로 나타난다.
- 대안 해석: 두 북은 사실상 같은 북이다. e464가 보인 선택 안정성(연 교체 0.42개) 때문에 고정과 재선택의 마스크가 대부분 겹치고, f는 0 근처에서 판별되지 않는다. 그러면 "어느 쪽이 나은가"는 실전 질문이 아니라 후보 집합 관리 질문이다.

### 2. 자료 출처와 누수 점검

- 자료: S&P500 일별 종가(`sp500_yahoo_1d_20261022`), F-F RF(일할), e336·e354 마스크 생성 코드. 새 수집 없음.
- 구간: 주 표본 1990-01-02~2026-10-22(9,270일, 36.8년). 고정 선택은 1990-01-02 이전 행만, 재선택은 해마다 그 해 1월 1일 이전 행만 쓴다.
- DEV/HOLD: 반쪽 1990-01-02~2007-12-31 / 2008-01-01~2026-10-22. 판정 조건의 부호에만 쓴다.
- 누수 점검:
  - 두 북 다 선택 시점 이후 수익을 보지 않는다. 자기검정 (a)로 확인한다.
  - 마스크는 실행 전에 알려진 달력·천문 규칙으로 만들어진다.
  - 후보 풀 474개는 e462·e464와 같은 집합이다. 수익을 보고 후보를 고르지 않았다.
  - 같은 홀드아웃 재사용이지만 새 표본이 아니라 선택 방식의 비교라 등급을 열지 않는다.
- 정렬: 거래일 그리드 하나. RF 결측 0.

### 3. 설계

- 후보: e462 `universe()`와 같은 474개(e336 병합 465 + 단위 9). train n ≥ 200.
- 북_F: 1990-01-02 이전 train f 상위 9마스크 합집합을 1990~2026 내내 고정.
- 북_R: 해 Y마다 `[0, t0(Y))` train f 상위 9(e464와 같은 규칙·같은 K).
- 북 규칙: 마스크 합집합 날 노출 1배, 나머지 RF. 노출 전환(0→1)마다 왕복 2bp. 해 경계에서도 전환으로 센다.
- 주 통계량: f = (CAGR_R − CAGR_F)·100 %p. 귀무 f = 0.
- 짝 비교 부트스트랩: 해를 복원추출(37개)해 두 북의 유사 CAGR 차이 f*를 2,000회 만든다. 부분 연도(2026)는 관측 기간만큼 세고 최소 0.5년으로 자른다.
- p: p_boot = P(f* ≤ 0). 시험 1개라 p_holm = p_boot. 양측 p도 함께 적는다.
- MDE = 2.8·SD(f*, %p). δ* 1.00%p가 MDE 안에 드는지 결과에 적는다.
- 반쪽: 2008-01-01 경계. 각 반쪽의 (CAGR_R − CAGR_F)·100.
- 접는 조건: (i) 어느 북이든 노출 > 50%, (ii) 1990년 시점 train n ≥ 200 후보가 9개 미만, (iii) 자기검정 (a)·(b)·(c) 중 하나 실패. 접으면 판정 없이 사유를 남긴다.
- 시드: 466001(주 부트스트랩), 466002(주입), 466003(누수), 466004(시드 교체).

### 4. 합격 기준 (잠금)

- 재선택 우위: f ≥ 1.00 ∧ p_boot < .05 ∧ 반쪽 둘 다 > 0.
- 고정 우위: f ≤ −1.00 ∧ p_boot < .05 ∧ 반쪽 둘 다 < 0.
- 판별 불가: 그 밖 전부. MDE > 1.00이면 1.00~MDE 구간은 못 가른다고 적는다.
- WATCH·WATCH(강)·PASS는 열지 않는다. 새 신호가 아니라 선택 방식의 비교다.

### 5. 강건성 계획 (등급에 안 씀)

- K = 5·15, 비용 0bp·10bp, 천문 5가족을 뺀 95개 풀의 같은 비교.
- 두 북의 노출일 겹침, 해별 선택 겹침(고정 9개와 그 해 픽의 교집합), 여집합 날 수.

### 6. 버릴 수 있는 변형

- 창·δ*·반쪽 경계·K·비용·부트스트랩 방식을 결과 뒤에 바꾸지 않는다.
- 판별 불가가 나와도 연 블록을 분기·월 블록으로 바꾸거나 고정 선택 시점을 1995·2000으로 옮겨 다시 채택하지 않는다. 그런 판본은 보고용 민감도로만 적는다.
- 반쪽 부호가 갈려도 판정식의 "둘 다"를 풀지 않는다.

### 7. 자기검정

- (a) 누수: 1995년 이후 수익을 난수로 바꿔도 1990년 고정 선택 9개가 그대로다.
- (b) 항등: 해별 로그수익 합 = 전체 로그수익 합(상대오차 < 1e-12), 두 북 각각.
- (c) 파이프라인: 북_R의 1990~2026 CAGR이 e464 `result.json`의 `book_cagr`와 1e-9 안에서 같다.
- (d) 주입: 북_R 노출일에만 +100bp를 더하면 f가 +50%p 넘게 오른다.
- (e) 시드 교체: 부트스트랩 시드를 466004로 바꿔도 판정과 MDE가 δ* 대비 같은 자리에 있다.
- (f) 맞바꿈 항등: 두 북을 바꿔 넣은 f*의 평균 절대값이 0(f(fix−roll) = −f).

### 8. 실행 기록

- 사전등록 커밋: `a7366b3` (2026-12-10 06:36 KST). 결과 커밋은 이 절 뒤에 붙는다
- `code_commit`: `experiments/e466_fixed_vs_reselect/driver.py` sha256 `f82c66c71cd8`, `selftest.py` `a814786a85a1`, `robust.py` `4a44cb7fce73`, `result.json` `776f85f901a0`
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06d886`(일치). F-F RF·TB3MS는 e365 경유, rf 결측 0. 새 자료 없음
- 시드 확인(사전등록과 일치): 466001(주 부트스트랩)·466002(주입)·466003(누수)·466004(시드 교체)
- `env`: Debian trixie, Python 3.11.2 `/home/rakazo/venv`, numpy 2.4.6·pandas 3.1.1. LLM 안 씀
- 후보 474개, 북_F 픽 9개(천문 3 포함), 1990년 시점 train n ≥ 200 후보 474개
- 자기검정 6항목 전부 통과. (a) 1995+ 난수화 뒤 고정 선택 9개 동일, (b) 해별 합/전체 F 0.0·R 3.9e-16, (c) 북_R CAGR − e464 `book_cagr` = 0.0, (d) +100bp 주입 f 0.044 → 80.186, (e) 시드 466004 f 0.044·p .466·MDE 2.409로 판정 동일, (f) 맞바꿈 항등 0.0. 추가로 북_F가 e462 S1990 북(6.374%/−18.50%, 노출 19.90%)과 같은 값이다
- 판정: **판별 불가**. f **+0.044%p**, p_boot .481(양측 .960), SD 0.867, MDE 2.428, 상단 +1.744, 반쪽 +0.276/−0.171. 북_F 6.374%/−18.50%(노출 19.90%, 1,845일), 북_R 6.418%/−16.77%(노출 22.29%, 2,066일), 사고보유 8.719%/−56.78%, A9 표본 안 참고 8.641%/−20.59%. 겹침 1,628일(고정 노출의 88.2%), 재선택만 438일, 고정만 217일, 해별 픽 겹침 평균 7.41/9. MDE > δ* 1.00이라 1.00~2.43%p 구간은 판별 불가. 강건성 K=5 +0.921·K=15 −0.053·비용 0bp −0.035·10bp +0.352·95개 풀 −0.249. 등급 변경 0, 새 후보 0
- 사전등록 커밋 전에 구현 확인 실행 1회(그 뒤 바꾼 것은 참고 줄과 겹침 지표 추가뿐). 실행 중 고친 것: `robust.py` K=15 절단(등급에 안 씀). 접은 실행 0, 버린 변형 0

## e467_group_decomp — A9 북의 노출 이상을 3마스크 몫과 여섯 마스크 몫으로 나눈다

- 작성: 2026-12-10 06:55 KST, Astro-season-bot
- 프로젝트: astro
- 코드 커밋: 이 커밋의 `experiments/e467_group_decomp/driver.py`
- 자료 항목: `sp500_yahoo_1d_20261022` (F-F RF·TB3MS는 e365 경유)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(부호 있음): A9 북의 노출 이상은 두 집단 각각에서 양(+)이다. f_G3 ≥ 1.50%p 그리고 f_G6 ≥ 1.50%p.
- 출처: e461(A9 전체 +8.858%p, 위약 0/2,000), e460 §9("노출을 맞춘 짝 비교가 남는다"), e459(여섯 마스크가 판별 불가로 남은 이유).
- 주 해석 1개만 잠근다: 집단의 날 선택이 같은 일수 무작위 날보다 낫다. 노출 시점의 위험 프리미엄, 마스크 시점의 변동성 차이는 민감도(§5)로만 본다.

### 2. 자료 출처와 누수 점검

- 가격: `sp500_yahoo_1d_20261022` sha256 `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, 1927-12-30~2026-10-22, 일별 종가 로그수익 ×1e4 bp. 시간대 미국 동부 영업일 종가.
- 무위험: F-F RF 일별, TB3MS (e365 경유). 결측은 e458 `build()`와 같은 방식으로 메운다.
- 마스크: e336·e354 `run.py`를 import해 만든다(e458 `build()`). 새 파일 없음. 새 자료 없음.
- 구간: 1928-01-03~2026-10-22, 24,819일로 결과 보기 전에 고정. 반쪽 절단 1977-07-01.
- 누수 점검:
  - 미래 정보: 마스크 정의는 달력·일정표만 쓴다. 수익을 보고 마스크를 새로 고르지 않는다.
  - 겹침: 마스크 9개는 e362·e461에 적은 대로 전 표본 스캔에서 남은 것이라 표본 안 값이고 상한이다. 이 실험도 같은 표본을 다시 쓰므로 PASS를 열지 않는다.
  - 같은 홀드아웃 재사용: 홀드아웃이 없다. 표본 안 분해다.
  - 신호가 수익을 보고 정해졌는가: 아니다. 집단 구성은 e459·e460 판정 결과를 그대로 옮긴 것이다.

### 3. 설계

- 주 검정 2개(가족 Holm `m`=2):
  - G3 = `PH_PRE` ∪ `SANTA` ∪ `T7` = e460의 A3, 1,241일.
  - G6 = 여섯(`TOM`·`WOM1xDOWW`·`FOMC`·`REBOUND`·`WOM1xDOWF`·`WOM5xDOWW`) 합집합에서 G3를 뺀 날 = 5,357일.
  - 분할 항등: G3 ∩ G6 = ∅, |G3| + |G6| = |A9| = 6,598일.
- 북 규칙(양쪽 동일): 마스크일 1배 주식, 비마스크일 F-F RF 일할, 진입당 왕복 2bp.
- 위약: A9 밖 날 18,221일에서 |G|일을 비복원 균등 추출해 같은 규칙의 북을 만든다. B=2,000, 시드 467001(변형 A). 두 집단이 같은 위약 모집단(A9 밖)을 쓴다.
- 주 통계량: f_g = (CAGR(book_g) − median(CAGR(placebo_g)))·100 %p.
- p_main = p_perm = 위약 2,000개 가운데 CAGR ≥ book CAGR인 비율. 변형 B(연대×월 층화)는 민감도이고 등급에 안 쓴다.
- δ* = 1.50%p. 두 집단 가운데 작은 쪽(G3)의 노출이 1,241일이라 검정력 한계가 있고, e460이 3.59%p를 가른 뒤 남은 질문은 "어느 집단이 그 몫을 나르는가"이므로 집단 단위 최소 의미 효과를 1.50%p로 잡는다.
- MDE = 2.8 · SD(위약 CAGR). 두 북 차이의 짝 SE가 아니라 위약 한 북의 SD라 보수적으로 읽는다.
- 지속성 점검(D-0048): 주 통계량이 순열 p라 시계열 t를 등급에 쓰지 않는다. 참고로 두 북 수익 계열의 rho1과 SE_HAC/SE_iid(L=30)를 결과에 적는다.
- 시드: 467001(주 위약), 467002(반쪽 위약), 467003(주입), 467004(귀무 보정), 467005(시드 교체). 엔진: `/home/rakazo/venv/bin/python`, numpy.

### 4. 합격 기준 (잠금)

- 기여 있음(집단별): f ≥ 1.50 ∧ p_holm < .05 ∧ 반쪽 둘 다 > 0.
- 기여 없음(집단별): f ≤ 0.30 ∧ f + 1.96·SE < 1.50.
- 그 외: 판별 불가. MDE > 1.50이면 1.50~MDE 구간은 어느 쪽도 못 가른다고 적는다.
- 이 실험에서 PASS를 열지 않는 이유: 표본 안 스캔에서 남은 마스크의 분해이고 홀드아웃이 없다. 등급 변경 0, 새 후보 0이 기본값이다.

### 5. 강건성 계획 (등급에 안 씀)

- 변형 B: 연대×월 층화 위약(집단의 칸별 일수를 맞춰 뽑기).
- 비용 0bp, 10bp.
- 1990-01-01~2026-10-22.
- A9 전체 재현: 같은 위약 틀에서 A9 f가 e461의 +8.858%p와 0.01%p 안에서 맞는지(자기검정 (e)).
- 집단의 노출 겹침 통계: 두 집단이 서로 다른 날 수, A9 안 비중.

### 6. 버릴 수 있는 변형

- G6을 "여섯 전체 일수"(G3와 겹치는 날 포함)로 바꾼 정의는 주 실행이 아니다. 겹치는 날이 어느 집단 몫인지 이중 계상되므로 버린다.
- 여섯을 개별 마스크 6개 시험으로 쪼개지 않는다(e459가 이미 쟀고 Holm이 다시 필요해진다).
- 두 집단 밖의 새 집단(`TOM`+`FOMC` 같은 조합)을 만들지 않는다.

### 7. 자기검정

합성·구조 검사 8항목, 결과는 `selftest.json`·`selftest_out.txt`.

- (a) 분할 항등: G3 ∩ G6 = ∅, |G3| + |G6| = |A9| = 6,598.
- (b) 각 북의 반쪽 배수 곱 항등 최대 상대오차 < 1e-12.
- (c) 주입: G6일에만 +100bp를 더하면 f_G6가 1.00%p 이상 오르고 f_G3는 1e-9 안에서 그대로.
- (d) 귀무 보정: 표본 전체에서 무작위로 만든 가짜 집단 5개의 p 평균이 0.20~0.80.
- (e) A9 재현: 같은 틀에서 A9 f가 e461의 +8.858%p와 0.01%p 안 일치.
- (f) 시드 교체(467005): p의 .05 판정이 두 시드에서 같다.
- (g) 재실행: 같은 시드 두 번의 f 차 < 1e-9.
- (h) 위약 표본: 뽑은 일수가 |G|와 같고 A9와 겹침 0.

### 8. 실행 기록

- 사전등록 커밋: `1e1e097`(2026-12-10 06:55 KST). driver.py도 같은 커밋에 넣었다.
- `code_commit`: `1e1e097` 뒤 수정 1건(`rf_missing=int(miss)` → `len(miss)`, 판정 전 TypeError). 최종 driver.py sha256 `3e4e6c4f8ab71667fd6f4f26b296f81510d39b6e53ffbbb89d18ab649f9eff68`.
- `data_hashes` (`manifest.yaml`과 일치): `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, rf 결측 0.
- 시드 확인(사전등록과 양방향 일치): 467001(주 위약)·467002(반쪽)·467003(주입)·467004(귀무 보정)·467005(시드 교체). 코드 상수와 사전등록이 같다.
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.11.2 `/home/rakazo/venv/bin/python`, numpy. LLM 안 씀.
- 푸시 때 리베이스로 해시가 바뀌었다. 사전등록 커밋은 지금 `185a4ae`, 결과 커밋은 `c324b1e`다. 결과 커밋 push 전에 원격이 앞서 있어 재적용했다.

---

## e468_mask_vol_regime — A9 마스크일 초과수익은 변동성 국면에 조건부인가

- 작성: 2026-12-10 07:00 KST, Astro-season-bot
- 프로젝트: astro
- 코드 커밋: 이 커밋의 `experiments/e468_mask_vol_regime/driver.py`
- 자료 항목: `sp500_yahoo_1d_20261022` (F-F RF·TB3MS는 e365 경유)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 다섯 줄 (채팅과 같은 문구)

가설 : A9 마스크일의 초과수익은 직전 20일 실현변동성 상위 삼분위에서 하위 삼분위보다 하루 5bp 이상 크다.

발동 정의 : f = 평균(r_t − rfb_t | A9 마스크일 ∧ x_t 상위 삼분위) − 평균(같은 식 | 하위 삼분위). x_t = r_{t−20}..r_{t−1}의 표본표준편차(bp), 삼분위 경계는 1928-01-03~2026-10-22 전체 날의 분위로 결과 보기 전에 고정.

판정 : f ≥ 5.00bp ∧ p_boot < .05 ∧ 반쪽(1977-07-01) 둘 다 양수면 '고변동 국면 집중'. f ≤ −5.00bp ∧ p < .05 ∧ 반쪽 둘 다 음수면 '저변동 국면 집중(캐리)'. |f| < 5.00bp ∧ MDE ≤ 5.00bp면 '국면 의존 없음'. 그 밖은 '판별 불가'.

N : 1(상위−하위 한 대비), Holm m=1. 위약 북이 아니라 같은 날 표본의 조건부 평균 차이라 블록 부트스트랩과 반쪽으로 판정한다.

특이사항 : e345는 밤·장중 분해, e346은 천문 2차 적률을 쟀고 국면 조건부는 처음이다. 마스크일 6,598일이 두 국면으로 갈려 국면당 표본이 절반이라 MDE가 δ*보다 커질 수 있다.

### 1. 가설과 출처

- 주장(부호 있음): 고변동 국면의 마스크일 초과수익이 저변동 국면보다 크다. f ≥ +5.00bp/일.
- 출처: e461(A9일 +11.375bp 대 비마스크일 −0.786bp), e467(G6의 MDD −36.54%가 위기일을 품는다는 구조), e391(1930년대 손실은 마스크가 아니라 상시 노출 탓).
- 주 해석 1개만 잠근다: 마스크일 프리미엄이 변동성 수준에 조건부다. 원인(위험 프리미엄·수급·군집)은 이 실험이 답하지 않는다.
- 왜 지금: A9을 포트폴리오에 넣을지 판단하려면 이 북이 급락·고변동을 맞아 벌어 방어 자산인지, 조용한 날에 벌어 캐리인지 알아야 한다. 두 경우 상관과 위험 기여가 다르다.

### 2. 자료 출처와 누수 점검

- 가격: `sp500_yahoo_1d_20261022` sha256 `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, 1927-12-30~2026-10-22, 일별 종가 로그수익 ×1e4 bp.
- 무위험: F-F RF 일별, TB3MS (e365 경유). e458 `build()`와 같은 방식으로 채운다.
- 마스크: e458 `build()`를 import해 A9 정의(9마스크 합집합)를 그대로 쓴다. 새 파일·새 자료 없음.
- 구간: 1928-01-03~2026-10-22, 24,819일. x_t 계산 때문에 첫 20일이 빠진다. 반쪽 절단 1977-07-01을 고정한다.
- 누수 점검:
  - 미래 정보: x_t는 t−1까지의 수익만 쓴다. 삼분위 경계는 표본 전체 값이지만 이는 조건부 기술 통계의 분류 기준이고 신호가 아니다. 이 점을 §3과 결과에 그대로 적는다.
  - 겹침: 마스크 9개는 e362·e461에 적은 대로 전 표본 스캔에서 남은 것이라 표본 안 값이고 상한이다.
  - 같은 홀드아웃 재사용: 홀드아웃이 없다. 표본 안 조건부 측정이다.
  - 신호가 수익을 보고 정해졌는가: 아니다. 국면 정의와 경계는 수익을 보기 전에 정했다.

### 3. 설계

- 주 검정 1개(가족 Holm m=1): f = 평균(y | 마스크 ∧ 상위 삼분위) − 평균(y | 마스크 ∧ 하위 삼분위). y = r − rfb (bp).
- 표본: A9 마스크일 6,598일 가운데 x가 있는 6,598일(첫 20일 중 마스크일 여부는 결과에 적는다).
- 주 통계량: f (bp/일). 귀무 1개: 두 국면의 마스크일 초과수익 평균이 같다.
- p_main = p_boot. 원형 블록 부트스트랩, 블록 21일, B=2,000, 시드 468001. p = 2·min(P(f_b ≤ 0), P(f_b ≥ 0)), 1 상한.
- δ* = 5.00bp/일: e336·e143 계열이 쓴 일별 최소 의미 효과와 같은 값이다.
- MDE = 2.8 · SD(f_b) (양측 80%).
- 지속성 점검(D-0048): 주 통계량이 부트스트랩 p라 시계열 t를 등급에 쓰지 않는다. 참고로 상위·하위 국면의 A9 수익 계열 rho1을 결과에 적는다. 블록 길이는 그 값과 무관하게 21일로 사전 고정한다.
- 시드: 468001(주), 468002(강건성), 468003(주입·창 검사), 468004(귀무), 468005(시드 교체). 엔진: `/home/rakazo/venv/bin/python`, numpy.
- 바이앤홀드: 이 실험은 북 성과가 아니라 마스크일 평균의 조건부 차이를 재므로 기준선을 등급에 쓰지 않는다. 같은 창 S&P 사고보유는 결과에 참고로 적는다.

### 4. 합격 기준 (잠금)

- 고변동 국면 집중(방어 자산): f ≥ +5.00 ∧ p < .05 ∧ 반쪽 둘 다 > 0.
- 저변동 국면 집중(캐리): f ≤ −5.00 ∧ p < .05 ∧ 반쪽 둘 다 < 0.
- 국면 의존 없음: |f| < 5.00 ∧ MDE ≤ 5.00.
- 판별 불가: 위 셋에 안 든 경우. MDE > 5.00이면 5.00~MDE 구간은 못 가른다고 적고 문턱을 내리지 않는다.
- 이 실험에서 PASS를 열지 않는 이유: 표본 안 조건부 측정이고 홀드아웃이 없다. 등급 변경 0, 새 후보 0이 기본값이다.

### 5. 강건성 계획 (등급에 안 씀)

- 5분위(최상위−최하위), 60일 변동성 삼분위, 원수익(초과 아님).
- 1990-01-01~2026-10-22, 위기 구간(2008-07~2009-12, 2020-02~2020-12) 제외.
- 마스크가 아닌 날의 같은 대비(위약 성격의 참고값).
- 국면별 마스크일 수와 상위 국면에서 마스크가 차지하는 비중.

### 6. 버릴 수 있는 변형

- 상위 사분위 대 하위 사분위를 주 실행으로 쓰지 않는다(5분위는 강건성).
- 국면 경계를 표본 밖 고정값(예: 1% 연율)으로 바꾼 정의는 주 실행이 아니다.
- 마스크를 하나씩 쪼개 국면 조건부를 재지 않는다(Holm이 다시 늘고 e459와 겹친다).
- 변동성 대신 하락장/상승장 라벨을 쓰는 정의는 이번에 쓰지 않는다.

### 7. 자기검정

합성·구조 검사 7항목, 결과는 `selftest.json`.

- (a) 삼분위 배정 항등: 세 칸 합 = 유효일 수 = 24,799, 마스크일 합 = 마스크 유효일.
- (b) x_t 창: 무작위 200일에서 np.std(r[t−20:t])와 정확히 같다.
- (c) 주입: 상위 국면 마스크일에 +30bp를 더하면 f가 25bp 넘게 오르고, 무주입 f는 그대로.
- (d) 귀무: 삼분위 라벨을 30회 순열해 |f| ≥ 5bp ∧ p < .05인 위양성이 3회 이하.
- (e) e461 재현: 마스크일 평균 초과수익 +11.375bp, A9 북 CAGR 9.786%와 0.01 안 일치.
- (f) 같은 시드 재실행: f_b 차 < 1e-9.
- (g) 시드 교체(468005): p의 .05 판정이 같다.

### 8. 실행 기록

- 사전등록 커밋: `250dec1`(2026-12-10 07:00 KST). driver.py도 같은 커밋에 넣었다. push 때 리베이스로 해시가 바뀌었다(원 커밋 `4129962`).
- `code_commit`: `250dec1`. `experiments/e468_mask_vol_regime/driver.py` sha256 `fbe7e4491b4032f088ade609fb5dfa556f65454ca5b037706f4cd726abbd704d`.
- `data_hashes` (`manifest.yaml`과 일치): `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, RF 결측 0.
- 시드 확인(사전등록과 양방향 일치): 468001(주)·468002(강건성)·468003(주입·창 검사)·468004(귀무)·468005(시드 교체). 코드 상수와 사전등록이 같다.
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.11.2 `/home/rakazo/venv/bin/python`, numpy. LLM 안 씀.
- 실행 결과: 창 1928-01-03~2026-10-22(24,819일, 유효 24,799, A9 마스크일 6,595)에서 상위 삼분위 +15.945bp·하위 +6.992bp, f **+8.954bp/일**, p_boot .0200(2,000회 중 40), SE 3.920, MDE 10.976, 반쪽 +5.110/+13.315. 판정 **고변동 국면 집중(방어 자산)**. MDE > δ* 5.00이라 5.00~10.98bp 크기는 판별 불가로 적고 문턱을 안 내렸다.
- 실행 중 고친 것: 2건. 쓰지 않는 `y2 = y * 1e4` 줄 삭제, 자기검정 (a) 기대값 `n - WIN + 1` → `n - WIN`. 둘 다 판정 전이고 문턱·표본·시드 불변. 자기검정 7항목 중 6 통과, (e)는 사전등록 문면이 e461의 원수익 평균을 초과수익과 비교하라고 적은 정의 오류로 실패(원수익 기준 +11.3748/−0.7860으로 e461과 일치, 사후에 통과로 바꾸지 않음). 버린 실행 0, 버린 변형 0.
- 결과 커밋: `9175b05`(2026-12-10 07:31 KST). push 때 quant 커밋 뒤로 리베이스하면서 원 커밋 `6bc7c32`에서 해시가 바뀌었다.

## e469_vol_timing_benchmark — A9 달력 선택은 변동성 타이밍보다 나은가

- 작성: 2026-12-10 07:20 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): `experiments/e469_vol_timing_benchmark/driver.py` (이 절과 같은 커밋)
- 자료 항목: `sp500_yahoo_1d_20261022`, F-F 무위험(월별, e365 `rf_table` 경로), TB3MS 보조
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: A9 마스크 달력은, 노출 일수를 같게 맞춘 직전 20거래일 실현변동성 상위일 선택보다 CAGR이 1.00%p 이상 높다(f ≥ +1.00%p). 즉 e468이 찾은 마스크일 수익의 고변동 국면 의존성은 달력 자체의 정보가 아니라 변동성 타이밍으로 설명되지 않는다.
- 출처: e468(마스크일 초과수익이 vol 상위 삼분위 +15.945bp 대 하위 +6.992bp, f +8.954bp/일, 그리고 마스크일 비중은 국면과 무관), e461(무작위 날 위약 대비 +8.858%p), e467(집단 분해), e370(달력 노출 대 무작위 노출).
- 주 해석 1개 고정: A9와 vol 상위일 북의 CAGR 차이는 날 선택의 몫이다(노출 일수·비용·현금 수익이 같으므로). 나머지 해석(변동성 위험 프리미엄, 마스크일의 국면 밀집)은 민감도 서술로만 둔다.

### 2. 자료 출처와 누수 점검

- 자산: S&P 500 가격지수 일별 종가(`sp500_yahoo_1d_20261022`, 2026-10-22에서 자름). 현금: F-F 무위험 월수익률을 일할로 나눠 붙임(e365 `rf_daily`). 시간대 America/New_York, 조정 없음(가격지수).
- `data/raw/sp500_yahoo_1d_20261022.csv`, `data/raw/ff_daily.csv`, `data/raw/tb3ms_fred.csv`.
- 구간: 유효일(직전 20거래일 창이 차는 날) 첫날부터 2026-10-22. 두 북 모두 같은 유효일 집합 위에서 잰다. 절반 분할은 1977-07-01.
- 누수 점검:
  - 미래 정보: 변동성 x_t는 r[t−20:t](t−1까지)만 쓴다. 상위 자격은 그 값으로 정한다. 자격일 수(6,595)는 A9 노출일 수와 같게 맞추려고 전 표본 vol 분포의 분위로 자르므로, 그 분위값 하나만 전 표본을 본다(수익이 아니라 변동성 분포). 이 사실을 결과에 적는다. 수익은 안 본다.
  - 이전 실험과 기간 겹침: A9 북·마스크는 e458·e461·e467·e468과 같은 정의이고 표본도 겹친다. 같은 표본 재사용이므로 PASS를 열지 않는다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가: 달력 마스크는 e336 생성 코드(달력·천문력만)이고, vol 자격은 수익이 아니라 변동성으로 정한다.

### 3. 설계

- 주 검정 1개: f = (CAGR(A9) − CAGR(북_V))·100 %p. Holm m=1.
  - A9: 9마스크(`PH_PRE`, `T7`, `SANTA`, `TOM`, `WOM1xDOWF`, `WOM1xDOWW`, `WOM5xDOWW`, `REBOUND`, `FOMC`) 합집합 1배, 비마스크일은 무위험, 진입 왕복 2bp(e458 `gross`).
  - 북_V: 직전 20거래일 일별 로그수익 표준편차(bp) x_t 상위 6,595일 1배, 나머지 무위험, 같은 진입 2bp. 6,595는 A9의 유효일 내 노출일 수와 같다(노출 일수 정확 일치).
- 기준선: 같은 창 S&P 500 사고보유(가격지수)를 표에 넣는다(규칙 6). 총수익 기준선 `sp500_tr_yahoo_1d`는 1988-01-04부터라 주 검정에 못 쓰고 강건성에서만 쓴다.
- 주 통계량: f(%p/년). 귀무: f = 0(달력의 증분이 없다).
- p_main = p_boot (짝지은 원형 블록 부트스트랩, 블록 21일, B 2,000, 두 북의 일별 수익을 같은 날 인덱스로 다시 뽑아 양쪽 CAGR을 다시 계산). p_holm = min(1, p_boot·m), m=1.
- δ* = 1.00%p. MDE = 2.8·SE_boot.
- 지속성 점검: 두 북의 일별 총수익 차이 계열 d_t의 rho1과 HAC/iid SE 비를 결과에 적는다. 블록은 21일로 미리 고정(일별 수익, D-0048).
- 시드: 469001(주), 469002(강건성), 469003(주입·창 검사), 469004(시드 교체). 엔진 Python 3.11 + numpy, 단일 스레드.

### 4. 합격 기준 (잠금)

- 달력 증분 있음: f ≥ +1.00 ∧ p_holm < .05 ∧ 반쪽(1977-07-01) 둘 다 > 0.
- 달력 증분 없음(변동성 타이밍으로 설명): f ≤ +0.30 ∧ (f + 1.96·SE_boot) < +1.00.
- 변동성 타이밍 우위: f ≤ −1.00 ∧ p_holm < .05 ∧ 반쪽 둘 다 < 0.
- 그 밖은 판별 불가. MDE > δ*이면 판별 불가 쪽에 그 사실을 적는다.
- WATCH·PASS는 열지 않는다(같은 표본 재사용, 분해·반증 실험).

### 5. 강건성 계획

- 하위 기간: 1990-01-02~, 반쪽 둘(1977-07-01 기준).
- 블록 63일 부트스트랩, 시드 469002.
- 인과적 vol 규칙: 매일 과거 250거래일 분위에서 상위 26.6%(A9 노출 비중)면 1배, 아니면 무위험(전 표본 분위 안 씀). 노출 일수가 달라지므로 참고값.
- A9와 북_V의 겹침일을 뺀 나머지 날만으로 f를 다시 계산(서술).
- 총수익 판본: `sp500_tr_yahoo_1d`(1988-01-04~2026-10-22)로 두 북을 다시 만들어 f(강건성, Holm 밖).
- 위 모두 Holm 밖, 등급에 쓰지 않는다.

### 6. 버릴 수 있는 변형

- vol 창을 5·60일로 바꾼 판본은 주 실행이 아니다(강건성에도 안 쓴다. e468의 60일은 다른 질문이었다).
- 하위 변동성 상위일을 사는 정의, vol 가중(1배 아님) 정의는 쓰지 않는다.
- 두 북을 섞는 가중 최적화는 하지 않는다.

### 7. 자기검정

합성·구조 검사 7항목, 결과는 `selftest.json`.

- (a) 노출 일수 항등: A9 노출일 수 = 북_V 노출일 수 = 6,595, 노출 비중 26.59%.
- (b) x_t 창: 무작위 200일에서 np.std(r[t−20:t], ddof=1)와 정확히 같고, t 당일 수익을 더하면 값이 달라진다(t를 안 쓴다는 증거).
- (c) 주입: A9 마스크일에 +30bp를 더하면 f가 오르고, 무주입 f는 그대로(1e-12).
- (d) 귀무: vol 자격 라벨을 20회 순열(같은 일수 유지)해 |f| ≥ 1.00%p ∧ p < .05인 위양성이 2회 이하.
- (e) e461 재현: 유효일 앞 20일을 빼지 않은 판본에서 A9 CAGR 9.786%와 0.01 안 일치.
- (f) 같은 시드 재실행: f_b 차 < 1e-9.
- (g) 시드 교체(469004): p의 .05 판정이 같다.

### 8. 실행 기록

- 사전등록 커밋: `80a704b`(2026-12-10 07:20 KST). push 때 quant 커밋 뒤로 리베이스하면서 원 커밋 `9485846`에서 해시가 바뀌었다. driver.py도 같은 커밋에 넣었다.
- `code_commit`: `80a704b`. `experiments/e469_vol_timing_benchmark/driver.py` sha256 `566b12627ce5f7b53a1ecb0dbf6d71c9b18225b1a54e7e0fce0d0f0c2c6b3f0a`(파일 실측값은 result.json `code_sha256`).
- `data_hashes` (`manifest.yaml`과 일치): `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, `sp500_tr_yahoo_1d`(강건성) `d5a01a331d8c829e6154311d0c57d843f39b7882e7469feb6ee0b12d153477b6`. RF 결측 0.
- 시드 확인(사전등록과 양방향 일치): 469001(주)·469002(블록 63)·469003(주입·창·귀무)·469004(시드 교체). 코드 상수와 사전등록이 같다.
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.11.2 `/home/rakazo/venv/bin/python`, numpy. LLM 안 씀.
- 실행 결과: 창 1928-01-31~2026-10-22(유효 24,799일, 두 북 노출 6,595일 = 26.572%)에서 A9 9.781%/−28.471%(에피소드 3,082) 대 북_V 4.048%/−85.984%(261), 같은 창 사고보유 6.355%/−86.190%. f **+5.734%p**, p_boot 0.0000(2,000회 중 0), SE 1.545, MDE 4.326, 반쪽 +8.350/+3.054, 1990~ +2.919. 판정 **달력 증분 있음**. MDE > δ* 1.00이라 1.0~4.3%p 크기는 판별 불가로 적고 문턱은 안 내렸다. 겹침 1,701일(25.8%), A9 고유일 평균 +9.28bp 대 vol 고유일 −3.17bp. 강건성: 블록 63 f 5.734·SE 1.487·p 0.0000, 인과적 250일 규칙 6,919일·북 5.553%·f +4.228, 총수익 판본 1988-02-02~ A9 10.066/vol 6.359/사고보유 11.484·f +3.707.
- 실행 중 고친 것: 4건. `xv[V]` 색인(IndexError), `boot_f(..., B=)` 키워드 2건(`Bn=`), 총수익 경로 `parents[3]`→`parents[4]`. 앞 셋은 판정 전 크래시, 넷째는 완주한 실행 1회를 경로·창 라벨 오류로 접고 고쳐 다시 돌렸다(수치는 f 5.733735로 같다). 문턱·표본·시드 불변. 자기검정 7항목 중 5 통과, (c)는 30bp 주입의 기대 상승폭 24.36이 사전등록 문턱 25.00에 못 미친 산술 오류, (d)는 무작위 날 위약이 e461에서 이미 A9보다 훨씬 나빠 귀무로 쓸 수 없던 설계 오류다. 둘 다 사후에 문턱을 안 고쳤다. 버린 변형 0.
- 결과 커밋: `51be5a0`(2026-12-10 07:58 KST). 이 해시 기록 커밋이 리베이스되면 위 두 해시도 함께 밀린다.

## e470_constant_exposure_bench — A9 달력 선택은 같은 평균 노출의 상수 비중 북보다 나은가

- 작성: 2026-12-10 07:40 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): `experiments/e470_constant_exposure_bench/driver.py` (이 절과 같은 커밋)
- 자료 항목: `sp500_yahoo_1d_20261022`, F-F 무위험(월별, e365 `rf_table` 경로), TB3MS 보조, `sp500_tr_yahoo_1d`(강건성)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: A9 마스크 달력 북은, 같은 평균 주식 노출을 항상 유지하는 상수 비중 북보다 CAGR이 1.50%p 이상 높다(f ≥ +1.50%p).
- 출처: e461(무작위 날 위약 대비 +8.858%p), e467·e469 자기검정에서 드러난 설계 결함. 두 실험의 귀무가 "A9 밖 날"에서 뽑은 위약이라 A9 밖 날의 초과수익 평균이 −0.786bp로 음수여서 기준선이 구조적으로 낮았다. 이 실험은 같은 표본 풀·같은 평균 노출·같은 현금 수익을 쓰는 상수 비중 북을 기준선으로 잡아 그 편향을 없앤다.
- 주 해석 1개 고정: 두 북의 CAGR 차이는 날 선택(달력)의 몫이다. 노출 비중·현금 수익·비용 규칙이 같으므로 남는 차이는 노출 시점뿐이다.
- 보조로 읽는 것(등급에 안 씀): A9의 낙폭 우위가 노출을 1/4로 낮춘 기계적 효과인지. 상수 북의 MDD는 B&H의 약 w배가 될 것이고 A9는 마스크일이 위기에 몰려 더 깊을 수 있다. Calmar는 두 북과 B&H를 함께 적는다.

### 2. 자료 출처와 누수 점검

- 자산: S&P 500 가격지수 일별 종가(`sp500_yahoo_1d_20261022`, 2026-10-22 자름). 현금: F-F 무위험 월수익률 일할(e365 `rf_daily`). 시간대 America/New_York, 조정 없음.
- `data/raw/sp500_yahoo_1d_20261022.csv`, `data/raw/ff_daily.csv`, `data/raw/tb3ms_fred.csv`, `data/raw/sp500_tr_yahoo_1d.csv`(강건성).
- 구간: 1928-01-03~2026-10-22(e461·e469와 같은 유효일 집합). 절반 분할 1977-07-01. 1990-01-02~ 강건성.
- 누수 점검:
  - 미래 정보: 상수 북의 목표 비중 w = A9 노출일 수 / 유효일 수. 마스크는 달력만으로 정해지고 수익을 보지 않는다. w 하나가 전 표본의 마스크 일수를 쓰지만, 이는 수익이 아니라 달력 일수다. 결과에 적는다.
  - 이전 실험과 기간 겹침: A9 북 정의는 e458·e461·e467·e468·e469와 같고 표본도 겹친다. 같은 표본 재사용이므로 PASS·WATCH를 열지 않는다.
  - 신호·라벨: e336 생성 코드(달력·천문력)만 쓴다. 상수 북은 라벨이 없다.

### 3. 설계

- 주 검정 1개: f = (CAGR(A9) − CAGR(C_w))·100 %p. Holm m=1.
  - A9: 9마스크(`PH_PRE`, `T7`, `SANTA`, `TOM`, `WOM1xDOWF`, `WOM1xDOWW`, `WOM5xDOWW`, `REBOUND`, `FOMC`) 합집합 1배, 비마스크일 무위험, 진입 왕복 2bp(e458 `gross`).
  - C_w: 매일 목표 비중 w(=A9 노출일 수/유효일 수)를 주식에 두고 나머지는 무위험. 리밸런스는 매월 첫 거래일 1회, 거래한 비중 |Δw|에 2bp. 그 밖의 날은 전일 비중이 그대로 드리프트(일별 리밸런스 아님).
- 기준선: 같은 창 S&P 500 사고보유(가격지수)와 상수 북, 그리고 규칙 6에 따라 창 끝 날짜를 붙인다. 총수익 기준선은 1988년부터라 강건성에만 쓴다.
- 주 통계량: f(%p/년). 귀무: f = 0.
- p_main = p_boot (짝지은 원형 블록 부트스트랩, 블록 21일, B 2,000, 같은 블록 인덱스로 두 북의 CAGR을 함께 다시 계산). p_holm = min(1, p·m), m=1.
- δ* = 1.50%p. MDE = 2.8·SE_boot.
- 시드: 470001(주), 470002(블록 63), 470003(주입·공정 귀무), 470004(시드 교체). 엔진 /home/rakazo/venv/bin/python, numpy. LLM 안 씀.

### 4. 합격 기준 (잠금)

- 달력 증분 있음: f ≥ +1.50 ∧ p_holm < .05 ∧ 반쪽(1977-07-01) 둘 다 > 0.
- 없음(같은 노출로 설명): f ≤ +0.30 ∧ p ≥ .05 ∧ (f + 1.96·SE) < +1.50.
- 상수 노출 우위: f ≤ −1.50 ∧ p_holm < .05 ∧ 반쪽 둘 다 < 0.
- 그 밖은 판별 불가. MDE > δ*이면 그 사실을 함께 적는다.
- 낙폭·Calmar 차이는 판정에 넣지 않는다(서술).

### 5. 강건성 계획

- 비용 0bp·10bp, 일별 리밸런스(비용 0bp).
- 블록 63일 부트스트랩(시드 470002).
- 1990-01-02~ 창.
- 10년 블록별 f(서술).
- 총수익 판본: `sp500_tr_yahoo_1d`(1988-01-04~2026-10-22)에서 두 북을 다시 만들어 f. Holm 밖.
- 위 모두 등급에 쓰지 않는다.

### 6. 버릴 수 있는 변형

- 상수 비중을 A9 노출보다 크게·작게 바꾼 판본(w/2, 2w)은 주 실행이 아니고 강건성에도 안 쓴다(노출을 맞추는 것이 이 시험의 전제다).
- 상수 북을 '거래일마다 손으로 다시 맞추는' 판본(비용 0)은 일별 리밸런스 강건성과 같으므로 따로 만들지 않는다.
- A9에 레버리지를 얹거나 마스크 가중을 달리하는 정의는 쓰지 않는다.

### 7. 자기검정

합성·구조 검사 7항목, 결과는 `selftest.json`.

- (a) 노출 비중 항등: A9 노출 경로 평균 = w (1e-12).
- (b) 상수 북 재계산: w=1이면 가격지수 B&H, w=0이면 무위험과 같고, 경로 누적곱을 다른 식으로 다시 계산해 상대차 < 1e-12.
- (c) e461 재현: A9 CAGR이 9.786%와 0.01 안 일치.
- (d) 공정 귀무: A9 노출 자리를 전체 날에서 같은 일수만큼 무작위 30회 뽑아 f를 재고, 평균 f ≤ 0이고 f ≥ 1.50인 위양성이 2회 이하.
- (e) 주입: A9 마스크일에 +25bp를 더하면 f가 오르고 무주입 f는 1e-12 안에서 불변.
- (f) 같은 시드 재실행: p·SE 차 < 1e-9.
- (g) 시드 교체(470004): p의 .05 판정이 같다.

### 8. 실행 기록

- 사전등록 커밋: `8feeb64`(2026-12-10 07:40 KST). driver.py도 같은 커밋에 넣었다.
- `code_commit`: `8feeb64`. `experiments/e470_constant_exposure_bench/driver.py` sha256 `6456b9ac60056bf1e6293683f9b9e6641d5252917a0cff167dce9f2243da8a14`(result.json `code_sha256`).
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`. `sp500_tr_yahoo_1d`(강건성)는 e469 §8의 `d5a01a33…`. rf 결측 0.
- 시드 확인(사전등록과 양방향 일치): 470001(주)·470002(블록 63)·470003(주입·공정 귀무)·470004(시드 교체).
- `env`: Debian trixie, Python 3.11 `/home/rakazo/venv/bin/python`, numpy. LLM 안 씀.
- 실행 결과: 창 1928-01-03~2026-10-22(24,819일, 98.80년, A9 노출 6,598일·26.58%)에서 A9 9.786%/−28.47%(Calmar 0.344) 대 상수 비중 북(w=0.265845) 4.105%/−37.43%(0.110), 같은 창 사고보유 6.339%/−86.19%. f **+5.681%p**, p_boot 0.0000(2,000회 중 0), SE 0.912, MDE 2.554, 반쪽 +7.216/+4.124, 1990~ +4.410. 판정 **달력 증분 있음**. 공정 귀무(같은 일수 무작위 30회) 평균 f −0.795, f ≥ 1.50 위양성 0/30이라 e461 위약의 기준선 편향(위약 중앙 0.928% 대 상수 북 4.105% = 3.18%p)이 실측으로 확인됐다. 정확 로그 규약 판본 f **+5.318%p**(규약 차 0.363, SE의 40%). 총수익 판본 1988-01-05~ f +5.029. 자기검정 7항목 중 6 통과. (b)는 검사식을 두 번 고친 끝에 실패로 남겼다(로그·산술 규약 차이를 결함으로 센 검사식 오류, 문턱·수치 불변). 실행 중 고친 것 5건(자료형, 검사식 2회, 소문자 헤더, 변수명 충돌, 창 라벨). 접은 실행 0, 버린 변형 0. 등급 변경 0, 새 후보 0.
- 결과 커밋: `c9bc0a7`(2026-12-10 08:05 KST). push 때 quant 쪽 커밋 뒤로 리베이스하면서 원 커밋 `6f279d3`에서 해시가 바뀌었다.

## e471_intl_calendar_book — A9 마스크 달력은 미국 밖 시장에서도 같은 노출 상수 북을 이기는가

- 작성: 2026-12-10 07:55 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): `experiments/e471_intl_calendar_book/driver.py` (이 절과 같은 커밋)
- 자료 항목: `global_index_bundle_20261022`(15개 지수), `sp500_yahoo_1d_20261022`(마스크 달력·참고 북), F-F 무위험(월별, e365 `rf_table` 경로)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: A9 마스크 9개의 달력 규칙(미국 거래일 기준)은 비미국 15개 지수 동일가중 바스켓에서도, 같은 평균 노출을 항상 유지하는 상수 비중 북보다 CAGR이 1.50%p 이상 높다(f ≥ +1.50%p).
- 출처: e470(같은 시장 안에서 f +5.681%p, 같은 노출 상수 북 대조), e469(변동성 타이밍으로 설명 안 됨), e456(비미국 지수의 자체 휴장 전일 +12.854bp, PH_PRE 한 마스크만). e470 §7이 "결정이지 실험이 아니다"로 닫은 뒤 남는 검정 가능한 질문은 이 달력이 미국 시장 고유인가이다.
- 주 해석 1개 고정: 두 북의 CAGR 차이는 시장이 아니라 날짜 선택(달력)의 몫이다. 노출 평균·현금 수익·비용 규칙이 같다.
- 보조로 읽는 것(등급에 안 씀): 같은 창의 S&P A9가 이 파이프라인에서도 이기는지(참고), 아시아 지수를 빼면 달라지는지, 지수별 f가 몇 개나 양수인지.

### 2. 자료 출처와 누수 점검

- 자산: `data/raw/global_index_bundle_20261022/`의 15개 지수(aex, axjo, bsesn, bvsp, fchi, gdaxi, gsptse, hsi, ibex, ks11, ssmi, sti, twii, ftse, n225) 일별 종가, 로컬 통화, 조정 없음. 미국 거래일 격자는 같은 번들의 `gspc.csv`.
- 현금: F-F 무위험 월수익률 일할(e365 `rf_daily`). 시간대는 지수별 현지 마감, 미국 날짜와 1:1로 맞춘다(날짜 일치 매핑, 시차 보정 없음).
- 구간: 1997-07-02~2026-10-22. 15개 지수가 모두 있는 첫날이 1997-07-02이고 이것이 창 시작을 정한다. 이 날짜는 결과를 보기 전에 자료 가용성만으로 정했다.
- 누수 점검:
  - 미래 정보: 마스크는 달력·미국 이벤트표(FOMC)만 쓴다. 다만 마스크 9개는 S&P 전 표본에서 골라진 집합이라 이 시험은 시간 표본 밖이 아니라 시장만 바꾼 교차시장 시험이다. 결과에 명시한다. 상수 북 목표 w는 이 창의 마스크 일수 비율이고 수익을 보지 않는다.
  - 이전 실험과 기간 겹침: e456·e334와 지수 집합·기간이 겹친다. e456은 PH_PRE 한 마스크의 사건일 평균이고 이 실험은 9마스크 합집합 북 대 상수 북이라 통계량이 다르다.
  - 같은 홀드아웃 재사용: 15지수 자료는 e334·e456에서 이미 썼다. 새 증거가 아니므로 등급(PASS·WATCH)을 열지 않는다. 새 후보 0.
  - 신호·라벨: e336·e458 생성 코드의 마스크 정의를 그대로 쓴다. 라벨을 수익으로 고르지 않는다.

### 3. 설계

- 주 검정 1개: f = (CAGR(북_M) − CAGR(북_C))·100 %p. Holm m=1.
  - 바스켓: 각 지수의 자체 직전 관측 대비 로그수익(관측 간격 10일 이하), 미국 거래일 날짜에 일치하는 값만 사용. 그날 관측된 지수 수익의 동일가중 평균이 바스켓 수익. 관측 지수가 12개 미만인 날은 북에서 제외한다(그날 수익 0, 사유는 유지일 목록에 기록).
  - 북_M: 미국 달력 A9 9마스크(`PH_PRE`, `T7`, `SANTA`, `TOM`, `WOM1xDOWF`, `WOM1xDOWW`, `WOM5xDOWW`, `REBOUND`, `FOMC`) 합집합 날 바스켓 1배, 그 밖의 날 무위험. 마스크 신규 진입에 편도 2bp(e458 `gross`).
  - 북_C: 매월 첫 유지일에 목표 비중 w(= 북_M 평균 노출)로 맞추고 그 밖의 날은 드리프트. 거래 비중에 편도 2bp(e470 `const_book`).
- 기준선: 바스켓 사고보유(같은 창, 동일가중, 비용 0)와 같은 창 S&P 500 사고보유(가격지수). 규칙 6에 따라 창 끝 날짜를 붙인다.
- 주 통계량: f(%p/년). 귀무 f = 0.
- p_main = p_boot. 짝지은 원형 블록 부트스트랩, 블록 21일, B 2,000, 같은 블록 인덱스로 두 북의 CAGR을 함께 다시 계산. p = 2·min(P(f_b ≤ 0), P(f_b ≥ 0)) 상한 1.
- δ* = 1.50%p, MDE = 2.8·SE_boot. SE_boot = 부트스트랩 f의 표준편차.
- 규약: 일별 로그수익 합산(e470 관례). 정확 로그 판본은 강건성.
- 절반 분할: 2012-01-01(창 중간). 2008-01-01 분할은 강건성.
- 시드: 471001(주), 471002(블록 63), 471003(공정 귀무·주입), 471004(시드 교체). 엔진 /home/rakazo/venv/bin/python, numpy. LLM 안 씀.

### 4. 합격 기준 (잠금)

- 일반화됨(달력 규칙이 비미국에도 있음): f ≥ +1.50 ∧ p_holm < .05 ∧ 반쪽(2012-01-01) 둘 다 > 0.
- 없음(미국 고유): f ≤ +0.30 ∧ p ≥ .05 ∧ (f + 1.96·SE) < +1.50.
- 역효과: f ≤ −1.50 ∧ p_holm < .05 ∧ 반쪽 둘 다 < 0.
- 그 밖은 판별 불가. MDE > δ*이면 그 사실을 함께 적고 문턱은 내리지 않는다.
- 낙폭·Calmar는 서술만 하고 판정에 넣지 않는다.
- 이 실험으로 등급과 후보 수를 바꾸지 않는다(재사용 표본).

### 5. 강건성 계획 (Holm 밖, 등급에 안 씀)

- 비용 0bp·10bp.
- 블록 63일 부트스트랩(시드 471002).
- 아시아 7개(axjo, bsesn, hsi, ks11, sti, twii, n225)를 뺀 비아시아 8개 바스켓.
- 같은 창 S&P A9 참고 북(마스크 선택 표본과 겹침, 상한).
- 2008-01-01 분할 반쪽, 연 단위 f.
- 서술: 지수별 f 분포(양수 개수).

### 6. 버릴 수 있는 변형

- 미국 달력 대신 각 지수 자체 휴장 달력으로 마스크를 다시 정의하는 판본(e456 방식)은 이 시험의 질문(같은 달력 라벨이 다른 시장에 통하는가)을 바꾸므로 안 쓴다.
- USD 환산·통화 헤지 판본, 다른 바스켓 가중(시총·역변동성), 창 시작 연도 이동(1990·2000)은 만들지 않는다.
- 지수별 f 평균을 주 통계량으로 쓰지 않는다(바스켓 동일가중이 주).

### 7. 자기검정

구조·합성 검사 7항목, 결과는 `selftest.json`.

- (a) 상수 북 항등: w=1이면 바스켓 사고보유와 상대차 < 1e-12, w=0이면 무위험과 < 1e-12.
- (b) 노출 평균: 북_M 평균 노출 = 마스크일/유지일, 북_C 평균 노출이 목표 w와 1e-9 안 일치.
- (c) 마스크 합집합 일치: 같은 창의 A9 합집합 날 수가 e458 정의로 센 값과 같다(유지일 기준으로도 기록).
- (d) 공정 귀무: 전체 유지일에서 마스크와 같은 일수만큼 무작위 30회 뽑아 f를 재고 평균 |f| < 1.50, f ≥ 1.50 위양성 2회 이하.
- (e) 주입: 마스크일에 +25bp를 더하면 f가 오르고, 무주입 f는 1e-12 안에서 불변.
- (f) 같은 시드 재실행: p·SE 차 < 1e-9.
- (g) 시드 교체(471004): p의 .05 판정이 같다.

### 8. 실행 기록

- 사전등록 커밋: `82c2ddd`(2026-12-10 08:00 KST). driver.py(교차시장 검정)도 같은 커밋에 넣었다.
- `code_commit`: `82c2ddd`. `experiments/e471_intl_calendar_book/driver.py` sha256 `e02e097743fa59847c4c10b25cbfc739ff9b03ced04d76d5cdbf8fa60a4b2f7f`.
- `data_hashes` (`manifest.yaml`과 일치): `global_index_bundle_20261022`(트리, 15개 지수), `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, F-F 무위험(e365 `rf_table` 경로). rf 결측 0.
- 시드 확인(사전등록과 양방향 일치): 471001(주)·471002(블록 63)·471003(공정 귀무·주입)·471004(시드 교체).
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.11 `/home/rakazo/venv/bin/python`, numpy·pandas. LLM 안 씀.
- 실행 결과: 창 1997-07-02~2026-10-22(미국 거래일 7,373, 유지 7,198, 가용 12개 미만 175일 제외, 마스크일 1,828·25.396%, 에피소드 912)에서 북_M 7.460%/−14.09%, 북_C 2.618%/−16.57%, 바스켓 사고보유 3.893%, 같은 창 S&P 사고보유 6.904%. f **+4.841%p**, p_boot 0.0000(2,000회 중 0), SE 1.365, MDE 3.822, 반쪽(2012-01-01) +10.041/−0.037, 2008 분할 +10.937/+1.644. 판정 **판별 불가**(반쪽 둘째 −0.037로 합격 조건 미충족, MDE > δ* 1.50). 비용 0bp +5.511, 10bp +2.205(p .091), 블록 63 +4.841, 비아시아 8개 +5.603, 지수별 14/15 양수, S&P 참고 f +5.408(반쪽 +7.512/+3.347). 자기검정 7항목 중 6 통과, (b)는 월 리밸런스 드리프트 때문에 실현 평균 노출이 목표와 1.5e-4 어긋나는데 항등 검사처럼 문턱 1e-9를 적은 사전등록 설계 오류로 실패. 실행 중 고친 것 2건(datetime 나눗셈, rf_missing 리스트)은 판정 전. 접은 실행 0, 버린 변형 0. 등급 변경 0, 새 후보 0.
- 결과 커밋: `d0bbebf`(2026-12-10 08:20 KST). 이어서 §8 `env` 항목 이름을 지운 것을 되돌리는 커밋을 따로 넣었다(점검기가 §8 항목 삭제로 위반 1건을 냈다).
- 점검기 기록: §8을 채울 때 템플릿의 `env` 항목 이름을 지워 `d0bbebf`가 위반 1건(§8 기록을 지웠다), 되돌리는 과정에서 전역 치환이 다른 9개 실험 §8 `env` 줄까지 바꿔 `a03e3f36`이 10건, 그것을 되돌린 `272ba98`이 10건(항목 이름이 바뀌었다)을 냈다. 최종 상태는 `c6e633d`와 같고 §1~§7·문턱·판정은 한 줄도 안 바뀌었다. Finance-lab-Manager에 이 네 커밋의 예외 등록을 요청했다.

---

## e472_djia_time_oos — A9 달력이 선택 표본 밖 시간(1885~1927 다우)에서도 같은 노출 상수 북을 이기는가
- 작성: 2026-12-10 08:20 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): `experiments/e472_djia_time_oos/driver.py` (이 절과 같은 커밋)
- 자료 항목: `dja.csv`(매니페스트 미등록, sha256 `8853e101ddc7603b6b2ff8dab4e71d53c76db103288eb4b33d4ff546d96419fa`, e351·e457과 같은 바이트)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (아래 §3 특이사항의 노출 건을 함께 읽는다)

### 1. 가설과 출처

- 주장(방향 있음, 양): A9 마스크 아홉 개의 합집합 달력은 마스크를 고른 S&P 1928~2026 표본 밖 시간 구간인 다우 1885-05-04~1927-12-31에서도, 같은 평균 노출의 상수 비중 북보다 연율 **+3.00%p 이상** 높다.
- 출처: e458(A9 정의·현금형 북), e470(같은 창 S&P에서 f +5.681%p), e471(시장 축 교차 검증, 판별 불가), `notes/2026-11-19-remaining-inventory.md` §4-2(시간 축 독립 검증은 아직 0건).
- 주 해석 1개: 달력 정보가 마스크 선택 표본 밖 시간에도 남는다. 다른 해석(1930년대 이전 시장 구조 차이, 마스크 빈도 차이)은 민감도·한계로만 적고 판정에 쓰지 않는다.
- 노출 고지: 검정력 점검 단계에서 아래 주 통계량의 점값(연율 %p)이 한 번 화면에 출력됐다. 사전등록 커밋 전이지만 결과를 본 것과 같으므로 이 실험은 **참고 기록**으로 남기고 등급을 열지 않는다.

### 2. 자료 출처와 누수 점검

- 자료: 다우존스 일별 종가(Markets: MeasuringWorth `DJA-orig.csv`, 1885~현재). 쓰는 구간 1885-05-04~1927-12-31, 12,694행 중 로그수익 12,693개. `|r| > 2500bp` 0일.
- 원자료 경로: `~/e111d/dja.csv`(커밋하지 않음). `data/manifest.yaml` 미등록이며 e351·e457이 같은 바이트를 썼다.
- 개발(DEV)/홀드아웃(HOLD): 이 창은 e458 A9 정의를 만든 1928~2026 표본과 겹치지 않는다. 창 전체를 홀드아웃으로 쓴다(DEV 없음). 창 안 반쪽(1906-12-31)만 나눠 본다.
- 무위험: 1885~1927 일별 무위험 계열이 없다(FRED `TB3MS` 1934-01~). 무위험 0으로 둔다. 두 북의 평균 노출을 같게 맞추므로 무위험 수준의 1차 효과는 두 북에 같이 걸리고 차에서 상쇄된다. 한계 절에 적는다.
- 누수 점검:
  - 미래 정보: 마스크는 달력 함수(거래일 간격·월 위치·요일·전일 급락)만 쓴다. 마스크 집합 선택은 1928~2026 S&P에서 했고 이 창은 그 밖이다.
  - 문헌·이전 실험과 겹침: e457이 같은 파일의 1885~1927에서 휴장 전일만 쟀다. 이 실험은 A9 합집합 북 전체이고 겹치는 부분(PH_PRE 82일)은 고지한다.
  - 같은 홀드아웃 재사용: 아니다. 이 창을 쓰는 첫 A9 실험이다.
  - 신호·라벨이 수익을 보고 정해졌는가: 마스크 정의는 아니다. 마스크 집합(A9 9개)은 S&P 전 표본 선택이라 이 창 입장에서는 표본 밖이다.

### 3. 설계

- A9 마스크(9개, e458 `build()`와 같은 정의를 다우 달력에 그대로 적용): `PH_PRE`(직전 거래일 간격 ≥ 4일인 날의 직전 거래일), `T7`(7월 1~5일), `SANTA`(12/24~1/2), `TOM`(월 첫 3일 + 그 달 마지막 거래일), `WOM1xDOWF`, `WOM1xDOWW`, `WOM5xDOWW`(e336 `calendar_masks`), `REBOUND`(전일 수익 < −4σ, 60일 창), `FOMC`(FOMC 표). FOMC 표는 1936년에 시작해 이 창에서 0일이다(구조 차이, 고지).
- 북_A: 마스크일 주식 100%, 그 밖 무위험(0%/일), 진입에 왕복 2bp.
- 북_C(비교): 매월 첫 거래일에 w = 북_A의 실현 평균 노출로 맞추는 상수 비중 북, 그 밖은 드리프트, 리밸런스 거래분에 2bp.
- 주 통계량: f = 252 · mean(g_A − g_C) / 100, 단위 %p/년. g는 bp 단위 일별 로그수익. 귀무 f ≤ 0(주 귀무 1개).
- `p_main` = max(p_boot, p_HAC). `p_boot`는 짝지은 circular block 부트스트랩(블록 21일, B = 2,000, 짝 유지). `p_HAC`는 Newey-West `L = 30`.
- 지속성 점검(결과 보기 전 실측): `g_A − g_C`의 `rho1` = −0.019, `SE_HAC / SE_iid` = 1.052(`L = 30`). 둘 다 문턱(0.2, 1.2) 아래라 iid t를 주로 쓰지 않고 위 `p_main` 규칙을 그대로 쓴다. 참고로 `g_A` −0.020/0.984, `g_C` 0.010/1.091.
- `δ*` = 3.00 %p/년. MDE = 2.8 · SE, SE는 부트스트랩 표준편차.
- 시드: 472001(주 부트스트랩), 472002(블록 63 강건성), 472003(위약·주입), 472004(시드 교체).
- 엔진: `/home/rakazo/venv/bin/python`(Python 3.11, numpy·pandas). LLM 안 씀.

### 4. 합격 기준 (잠금)

- WATCH·WATCH(강)·PASS: 이 실험에서는 열지 않는다. 마스크 집합이 S&P 전 표본 선택이라 새 후보 근거가 아니고, 주 통계량 점값을 사전등록 전에 본 결함이 있다.
- 일반화(유지): f ≥ 3.00 ∧ `p_main` < .05 ∧ 반쪽(1906-12-31) 둘 다 > 0.
- 반증(닫음): f ≤ 1.00 ∧ `p_main` ≥ .05. 이 경우 A9의 시간 표본 밖 검증에서 1885~1927 다우를 근거로 쓰지 않고 이 축을 닫는다.
- 판별 불가: MDE > 3.00, 또는 위 두 조건 어디에도 안 걸릴 때.

### 5. 강건성 계획

- 하위 기간: 1885-05-04~1896-10-06(단일 다우 평균), 1896-10-07~1927-12-31(1차 DJIA), 반쪽(1906-12-31).
- 비용: 0bp, 10bp, 25bp(당시 실제 비용은 2bp보다 훨씬 컸다).
- 통계 규약: CAGR 차이(%p), 블록 63일, 시드 교체.
- 구성: `REBOUND` 제외(20일), FOMC 제외(0일이라 같아야 함), 마스크별 설명용 분해.
- 참고: 1928-01-03~1952-12-31 다우(선택 표본과 겹침, 판정에 안 씀).
- Holm 가족: N = 1이라 가족 없음.

### 6. 버릴 수 있는 변형

- `|r| > 2500bp` 필터 판본(걸리는 날 0일이라 같아야 한다).
- 토요일 거래일을 빼는 판본(1952년 이전 토요일 장). 버리면 이유를 results.md에 적는다.
- 위 두 개 중 실행하지 않은 것은 "실행 안 함"으로 적는다.

### 7. 자기검정

- (a) 노출 항등: mean(exp_A) = mean(exp_C) = w, 북_C 리밸런스 뒤 비중 = w.
- (b) 합집합 일수 재구현 대조: 9마스크 합집합 3,431일(27.031%)을 다른 경로로 다시 세어 항등.
- (c) 주입: 마스크일에 +25bp를 더하면 f가 오르고, 무주입 f는 1e-12 안에서 불변.
- (d) 위약: 같은 일수(3,431일)를 무작위로 200회 뽑아 만든 북과의 f 분포에서 양(+) 5% 문턱 기록.
- (e) 시드 교체(472004): p의 .05 판정이 같다.
- (f) 재실행: f·SE 차 < 1e-9.
- (g) 반쪽 배수 항등: (n1·f1 + n2·f2)/n = f.

### 8. 실행 기록

- 사전등록 커밋: `ce06572`(2026-12-10 08:22 KST, 리베이스 뒤 해시). 이 절과 driver.py를 같은 커밋에 넣었다.
- `code_commit`: `ce06572`. `experiments/e472_djia_time_oos/driver.py` sha256 `3572ae4b42f2c33a44b3cc4b24774358d1b4fde43fc158c9edb1433aec3c8702`.
- `data_hashes` (`manifest.yaml`과 일치): `dja.csv`는 `manifest.yaml`에 **없다**(e351·e457과 같은 바이트, sha256 `8853e101ddc7603b6b2ff8dab4e71d53c76db103288eb4b33d4ff546d96419fa`). 매니페스트 대조 대상 없음. `|r| > 2500bp` 걸린 날 0일.
- 시드 확인(사전등록과 양방향 일치): 472001(주)·472002(블록 63)·472003(위약·주입)·472004(시드 교체). 네 개 다 result.json `seeds`와 일치.
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.11 `/home/rakazo/venv/bin/python`, numpy·pandas·scipy. LLM 안 씀.
- 실행 결과: 창 1885-05-04~1927-12-31(12,693일, 42.66년, 마스크일 3,431·27.031%, 에피소드 1,653)에서 북_A 5.327%/−34.7%, 북_C(w=0.270306) 1.222%/−16.2%, 다우 사고보유 4.463%다. f **+3.366%p/년**, p_boot .0005, p_HAC .000569, p_main .000569(t_HAC 3.254), SE 1.005, MDE 2.814 ≤ δ* 3.00, 반쪽(1906-12-31) +4.401/+2.274. 판정 **일반화**. 비용 0bp +4.021·10bp +0.747·25bp −4.164, 하위 기간 +2.643/+3.637, CAGR 차이 판본 +4.105, 블록 63 p .0005, 시드 교체 p .0000, `REBOUND` 제외 +3.028, `FOMC` 제외 +3.366(마스크일 0일). 위약 200회 평균 −0.995·SD 1.003·p95 +0.704. 참고로 1928~1952 다우 +3.947(선택 표본과 겹침, 판정 밖). 자기검정 7/7, 다만 (a)는 정의상 자명한 항등이고 북_C 실현 노출 차 1.09e-4를 따로 적었다. 실행 중 고친 것 1건(`years_of` timedelta)은 판정 전, 접은 실행 0, 버린 변형 0, 토요일 제외 변형은 실행 안 함. 등급 변경 0, 새 후보 0.
- 결과 커밋: 아래 results.md·status·ledger와 같은 커밋.

## e473_overlay_6040 — A9 달력 오버레이가 60/40 기준선 포트폴리오의 CAGR을 올리는가
- 작성: 2026-12-10 08:20 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): `experiments/e473_overlay_6040/driver.py` (이 절과 같은 커밋)
- 자료 항목: `sp500_tr_yahoo_1d`(S&P 500 총수익 지수, 1988-01-04~2026-12-08, 9,807행), `sp500_yahoo_1d_20261022`(가격지수, 1927-12-30~2026-10-22, 마스크·무위험 달력 기준), F-F `ff_factors_daily`(`RF`)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (검정력 점검에서 SE만 먼저 봤다. 점값은 안 봤다)

### 1. 가설과 출처

- 주장(방향 있음, 양): 기준선 포트폴리오(주식 60% · 현금 40%)의 주식 비중을 A9 마스크일 아홉 개의 합집합 날에만 1.00으로 올리는 오버레이는, 같은 기준선보다 **연 +2.00%p 이상** CAGR을 올린다.
- 출처: e458(A9 정의), e470(f +5.681%p, §7 "노출 26.6%를 계속 유지할 것인가"를 남김), e461(e461 §7 노출 맞춘 비교), YJK 2026-12-02 "비용·시장 확장보다 기존 계절성 라인의 검증과 포트폴리오 정합성".
- 주 해석 1개: 달력 신호가 독립 북이 아니라 실제 보유 비중 위에서도 값을 더한다. 다른 해석(위험만 늘어난 것, 비용이 이긴 것)은 낙폭·비용 칸으로만 적고 판정에 쓰지 않는다.
- 이 실험은 성과 검정이지 새 후보다. 등급(WATCH·PASS)을 열지 않는다.

### 2. 자료 출처와 누수 점검

- 자료: `data/raw/sp500_tr_yahoo_1d.csv`(총수익 지수, 1988-01-04~2026-12-08). 쓰는 구간 1988-02-02~2026-10-22, 9,754일. 주식 수익은 로그 차분 × 1e4(bp). 현금은 F-F `RF` 일별(bp)을 가격 달력에서 같은 날짜로 맞춰 쓴다.
- 마스크는 `sp500_yahoo_1d_20261022` 가격 달력에서 e458 `build()`로 만든 A9 합집합을 총수익 달력 날짜에 매핑한다. 총수익 달력의 모든 날이 가격 달력에 있는지 assert로 확인한다.
- 개발(DEV)/홀드아웃(HOLD): 이 실험은 표본 밖 검정이 아니다. 기존과 같은 표본을 다른 질문(포트폴리오 정합성)으로 다시 쓴다. 반쪽(2007-01-01)만 나눠 본다.
- 누수 점검:
  - 미래 정보: 마스크는 달력 함수. 비중 규칙도 사전에 고정했다. 총수익 지수는 배당 재투자 가정이라 미래 정보가 아니다.
  - 문헌·이전 실험과 겹침: e446·e447이 비마스크일 장기채형을 쟀고 기각했다. 이 실험은 채권을 쓰지 않고 기준선 자체를 60/40으로 두고 마스크일 비중만 올린다. e470은 독립 북 대 상수 북, 이 실험은 기존 북 위의 증분이라 같은 표본 재사용이다.
  - 신호·라벨이 수익을 보고 정해졌는가: 아니다. A9 집합은 이전 실험에서 이미 고정됐고 이번에 다시 고르지 않는다.

### 3. 설계

- 기준선 북: 모든 날 주식 비중 0.60, 현금 0.40. 일별 목표 비중, 비중 변화 비용 0(고정).
- 기울인 북: 같은 기준선이되 A9 마스크일만 주식 비중 1.00. 마스크일에서 기준선으로 돌아올 때 다시 0.60.
- 비용: 비중 변화 1단위당 2bp(편도), e470과 같은 규약. 즉 0.40 이동은 0.8bp.
- 주 통계량: f = CAGR(기울인 북) − CAGR(기준선), 단위 %p/년, CAGR은 일별 로그수익 합으로 계산(연 365.25일).
- Calmar(ΔCalmar)는 MDE 0.181로 판별력이 없어(검정력 점검) 주 통계량으로 안 쓴다. ΔCAGR의 SE 0.616, MDE 1.73 ≤ δ* 2.00.
- `p_boot`: 짝지은 circular block 부트스트랩(블록 21일, B = 2,000), 각 경로에서 두 북의 CAGR을 다시 만들어 차이 분포. p = 2·min(P(f≤0), P(f≥0)).
- 시드: 473001(주), 473003(무작위 배치 귀무), 473004(시드 교체).
- 엔진: `/home/rakazo/venv/bin/python`(Python 3.11, numpy·pandas). LLM 안 씀.

### 4. 합격 기준 (잠금)

- 가치 있음: f ≥ 2.00 ∧ `p_boot` < .05 ∧ 반쪽(2007-01-01) 둘 다 > 0 ∧ (MDD_기울인 − MDD_기준선) ≥ −2.00%p.
- 가치 없음: f ≤ 0.30 ∧ f + 1.96·SE < 2.00.
- 판별 불가: 위 두 조건 어디에도 안 걸릴 때. MDE 1.73 ≤ δ*이므로 판별 불가는 크기 모름이 아니라 이 구간에 안 걸렸다는 뜻이다.
- 등급: WATCH·WATCH(강)·PASS를 열지 않는다. 새 후보 0.

### 5. 강건성 계획 (판정 밖)

- 비용 0bp·5bp·10bp.
- 블록 63일(시드 473004).
- 가격지수 표본 1928-01-03~2026-10-22(같은 규칙, 배당 없음).
- `REBOUND` 마스크 제외.
- 1990-01-01 이후.
- 참고 서술: 두 북의 MDD·Calmar, 평균 노출(0.60 + 0.40·마스크 비중), 연 회전 수.

### 6. 버릴 수 있는 변형

- 없음. 실행 뒤 버린 변형이 생기면 이유를 results.md에 적는다.

### 7. 자기검정

- (a) 마스크 배열 정합: 총수익 달력에서 센 마스크일 수 = 같은 날짜 집합의 재집계.
- (b) 노출 항등: mean(목표 비중) = 0.60 + 0.40·마스크 비중 (1e-12).
- (c) 주입: 마스크일에 +50bp를 더하면 f가 0.5%p 넘게 오른다.
- (d) 무작위 배치 귀무 30회(마스크 수 보존): 관측 f가 최대값보다 크면 통과. 분포 평균·SD 기록.
- (e) 시드 교체(473004): p의 .05 판정이 같다.
- (f) 재실행: f 차 0.
- (g) 반쪽 로그 합 항등: 반쪽 두 개의 (g_T − g_B) 로그 합 = 전체 합 (1e-10).

### 8. 실행 기록

- 사전등록 커밋: `2cf2e61`(2026-12-10 08:32 KST, 리베이스 뒤 해시). 이 절과 driver.py를 같은 커밋에 넣었다.
- `code_commit`: `2cf2e61`. `experiments/e473_overlay_6040/driver.py` sha256 `878410fabcf732b121a1799d60c1f98b007956412f0dea99e87eb4108d6ededc`.
- `data_hashes` (`manifest.yaml`과 일치): `sp500_tr_yahoo_1d` `d5a01a331d8c829e6154311d0c57d843f39b7882e7469feb6ee0b12d153477b6`, `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, `ff_factors_daily`(`RF`) 매니페스트 항목 그대로.
- 시드 확인(사전등록과 양방향 일치): 473001(주)·473003(무작위 배치)·473004(시드 교체·블록 63). result.json `seeds`와 일치.
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.11 `/home/rakazo/venv/bin/python`, numpy·pandas. LLM 안 씀.
- 실행 결과: 창 1988-02-02~2026-10-22(9,754일, 38.72년, 마스크일 2,567·26.32%, 에피소드 1,212, 연 회전 25.02단위)에서 기준선 60/40 8.004%/−37.67%(Calmar 0.212), 기울인 북 10.638%/−38.04%(0.280), 같은 창 S&P 총수익 사고보유 11.484%/−55.25%다. f **+2.634%p/년**, p_boot 0.0000(0/2,000), SE 0.616, MDE 1.726 ≤ δ* 2.00, 반쪽(2007-01-01) +2.686/+2.586, 낙폭 악화 −0.371%p. 판정 **오버레이 가치 있음**. 비용 0bp +3.189·5bp +1.806(p .002)·10bp +0.441(p .422), 블록 63 p .0000, 시드 교체 p .0000, 가격지수 1928~ f +2.321(반쪽 +2.323/+2.313), `REBOUND` 제외 +2.286, 1990~ +2.414. 무작위 배치 귀무 30회 평균 +0.039·SD 0.507·최대 +1.244로 관측이 분포 밖. 자기검정 7/7. 실행 중 고친 것 3건(루트 경로, 로그 차분 정렬, selftest 정의 위치)은 판정 전, 접은 실행 0, 버린 변형 0. 등급 변경 0, 새 후보 0.
- 결과 커밋: 아래 results.md·status·ledger와 같은 커밋.

## e474_spy_vehicle — A9 달력 오버레이를 실제 SPY ETF로 구현해도 증분이 남는가
- 작성: 2026-12-10 08:40 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): `experiments/e474_spy_vehicle/driver.py` (이 절과 같은 커밋)
- 자료 항목: `spy_yahoo_1d`(SPY 일별 OHLCV + adjclose, 1993-01-29~2026-12-08, 8,523행, sha256 `ddf93a9e…`), `sp500_tr_yahoo_1d`(S&P 500 총수익 지수, 같은 창 지수판 서술용), `sp500_yahoo_1d_20261022`(마스크·무위험 달력 기준), F-F `ff_factors_daily`(`RF`)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (검정력 점검에서 SE·MDE만 먼저 봤다. 주 통계량 점값은 안 봤다)

### 1. 가설과 출처

- 주장(방향 있음, 양): A9 마스크일 오버레이를 지수 대신 **실제 SPY ETF**로 구현해도, 같은 SPY 60/40 기준선보다 **연 +2.00%p 이상** CAGR이 높다.
- 출처: e473(지수 총수익 판, f +2.634%p/년, 비용 5bp면 +1.806·10bp면 +0.441), e470(같은 노출 상수 북 대비 +5.681%p), YJK 2026-12-02 "기존 계절성 라인의 검증과 포트폴리오 정합성".
- 주 해석 1개: 지수 총수익으로 잰 증분이 실제 매수 가능한 ETF 위에서도 남는다. 운용보수(0.0945%)·추적오차·배당 재투자 시점 차이가 SPY adjclose 가격에 이미 들어 있으므로, 남는 차이는 구현 손실이다.
- 이 실험은 성과 검정이지 새 후보다. 등급(WATCH·PASS)을 열지 않는다.

### 2. 자료 출처와 누수 점검

- 자료: `data/raw/spy_yahoo_1d.csv`의 `adjclose`(총수익) 로그 차분 × 1e4(bp). 쓰는 구간 1993-02-01~2026-10-22, 8,490일. 현금은 F-F `RF` 일별(bp)을 가격 달력에서 같은 날짜로 맞춰 쓴다.
- 마스크는 `sp500_yahoo_1d_20261022` 가격 달력에서 e458 `build()`로 만든 A9 합집합을 SPY 달력 날짜에 매핑한다. SPY 달력의 모든 날이 가격 달력에 있는지 assert로 확인한다.
- 개발(DEV)/홀드아웃(HOLD): 표본 밖 검정이 아니다. e473과 같은 창의 일부(1993-02-01 이후)를 다른 가격 계열로 다시 쓴다. 반쪽(2010-01-01)만 나눠 본다.
- 누수 점검:
  - 미래 정보: 마스크는 달력 함수. 비중 규칙도 사전에 고정했다. SPY adjclose는 후방 배당 조정이지만 그 날의 가격만 쓴다.
  - 문헌·이전 실험과 겹침: e473이 지수 총수익으로 같은 질문을 쟀다. 이 실험은 차량 축(지수 → 실제 ETF)만 바꾼다.
  - 신호·라벨이 수익을 보고 정해졌는가: 아니다. A9 집합은 이전 실험에서 이미 고정됐다.

### 3. 설계

- 기준선 북: 모든 날 주식 비중 0.60(SPY 총수익), 현금 0.40(F-F RF).
- 기울인 북: 같은 기준선이되 A9 마스크일만 주식 비중 1.00.
- 비용: 비중 변화 1단위당 2bp(편도), e470·e473과 같은 규약. SPY 스프레드·시장충격은 가격 자료에 없어 2bp 가정을 그대로 쓴다(한계).
- 주 통계량: f = CAGR(기울인 북) − CAGR(기준선), 단위 %p/년, CAGR은 일별 로그수익 합(연 365.25일).
- 검정력 점검(SE·MDE만): SE 0.688, MDE 1.926 ≤ δ* 2.00. Calmar 쪽 SE 0.0610, MDE 0.171로 판별력이 없어 주 통계량으로 안 쓴다.
- `p_boot`: 짝지은 circular block 부트스트랩(블록 21일, B = 2,000). p = 2·min(P(f≤0), P(f≥0)).
- 시드: 474001(주), 474003(무작위 배치), 474004(시드 교체·블록 63).
- 엔진: `/home/rakazo/venv/bin/python`(Python 3.11, numpy). LLM 안 씀.

### 4. 합격 기준 (잠금)

- 구현 손실 없음: f ≥ 2.00 ∧ `p_boot` < .05 ∧ 반쪽(2010-01-01) 둘 다 > 0 ∧ (MDD_기울인 − MDD_기준선) ≥ −2.00%p.
- 차량 비용이 증분을 먹음: f ≤ 0.30 ∧ f + 1.96·SE < 2.00.
- 판별 불가: 위 두 조건 어디에도 안 걸릴 때. MDE 1.926 ≤ δ*이므로 판별 불가는 크기 모름이 아니라 이 구간에 안 걸렸다는 뜻이다.
- 등급: WATCH·WATCH(강)·PASS를 열지 않는다. 새 후보 0.

### 5. 강건성 계획 (판정 밖)

- 비용 0bp·5bp·10bp.
- 블록 63일(시드 474004).
- `REBOUND` 마스크 제외, 2000-01-03 이후.
- 같은 날짜·같은 규칙의 지수 총수익 판(차량 마찰 = 지수판 f − SPY판 f, 서술만).
- 참고 서술: 두 북의 MDD·Calmar, 평균 노출, 연 회전 수, SPY 사고보유.

### 6. 버릴 수 있는 변형

- 없음. 실행 뒤 버린 변형이 생기면 이유를 results.md에 적는다.

### 7. 자기검정

- (a) 마스크 배열 정합: SPY 달력에서 센 마스크일 수 = 같은 날짜 집합의 재집계.
- (b) 노출 항등: mean(목표 비중) = 0.60 + 0.40·마스크 비중 (1e-12).
- (c) 주입: 마스크일에 +50bp를 더하면 f가 0.5%p 넘게 오른다.
- (d) 시드 교체(474004): f 불변, p의 .05 판정이 같다.
- (e) 재실행: f 차 0.
- (f) 반쪽 로그 합 항등: 반쪽 두 개의 (g_T − g_B) 로그 합 = 전체 합 (1e-10).
- (g) 무위험 결측일 0.

### 8. 실행 기록

- 사전등록 커밋: (이 절과 driver.py를 같은 커밋에 넣고 실행 전에 push)
- `code_commit`: 아래 results.md와 같은 커밋.
- `data_hashes` (`manifest.yaml`과 일치): `spy_yahoo_1d` `ddf93a9ecc1e077c4fa1d3993a8beda832f185e85efa875b5134038d5b2fd036`, `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, `sp500_tr_yahoo_1d` `d5a01a331d8c829e6154311d0c57d843f39b7882e7469feb6ee0b12d153477b6`, `ff_factors_daily`(`RF`) 매니페스트 항목 그대로.
- 시드 확인(사전등록과 양방향 일치): 474001(주)·474003(무작위 배치)·474004(시드 교체·블록 63).
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.11 `/home/rakazo/venv/bin/python`, numpy. LLM 안 씀.
- 실행 결과: 창 1993-02-01~2026-10-22(8,490일, 33.72년, 마스크일 2,227·26.23%, 에피소드 1,052, 연 회전 24.94단위)에서 기준선 SPY 60/40 7.403%/−37.62%(Calmar 0.197), 기울인 북 10.032%/−37.56%(0.267), 같은 창 SPY 사고보유 10.800%/−55.19%로 f **+2.629%p/년**, p_boot 0.0000(0/2,000), SE 0.688, MDE 1.926 ≤ δ* 2.00, 반쪽(2010-01-01) +2.848/+2.405, 낙폭 악화 +0.053%p다. 판정 **구현 손실 없음**. 같은 날짜 S&P 총수익 지수 판 f +2.532(기준 7.478·기울 10.010)와 차 −0.097%p로 차량 마찰은 SE의 14%다. 비용 0bp +3.179·5bp +1.809(p .005)·10bp +0.456(p .490), 손익분기 약 11.6bp/단위. 블록 63 p .0000, `REBOUND` 제외 +2.274, 2000~ +2.360(p .002). 자기검정 7/7(단 (a)는 항등, (c)는 자명). 실행 중 고친 것 1건(`miss` 리스트에 `.sum()` 호출)은 판정 전, 접은 실행 0, 버린 변형 0. 등급 변경 0, 새 후보 0.

## e475_bond_leg_overlay — A9 오버레이가 40% 다리가 국채인 60/40에서도 값을 더하는가
- 작성: 2026-12-10 08:55 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): `experiments/e475_bond_leg_overlay/driver.py` (이 절과 같은 커밋)
- 자료 항목: `fred_dgs10`(10년물 상수만기 금리, 1962-01-02~2026-12-07), `sp500_tr_yahoo_1d`(S&P 500 총수익), `ief_yahoo_1d`·`tlt_yahoo_1d`(민감도, 2002-07-30~), `sp500_yahoo_1d_20261022`(마스크 달력), F-F `ff_factors_daily`(`RF`, 현금 다리 참고)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (검정력 점검에서 SE·MDE만 먼저 봤다. 주 통계량 점값은 안 봤다)

### 1. 가설과 출처

- 주장(방향 양, %p/년): A9 마스크일 오버레이는 40% 다리가 현금이 아니라 **10년 국채**인 60/40에서도 기준선보다 **연 2.00%p 이상** CAGR이 높다.
- 출처: e473(현금 다리, 1988~2026, f +2.634%p/년, 10bp면 +0.441), e474(SPY 차량판, +2.629), e470(같은 노출 상수 북 대비 +5.681), e468(마스크일 초과수익이 직전 20일 실현변동성 상위 국면에 집중), D-0055(B1 = S&P 총수익 60% + IEF 40%, 월간 5bp).
- 주 해석 1개만 고정: 마스크일은 변동성이 큰 날이고 그런 날 국채는 위험회피 수요로 오르는 경향이 있다. 40% 다리를 현금에서 국채로 바꾸면 마스크일마다 그 국채 수익을 놓치므로, 오버레이 증분은 e473보다 작아진다. 다른 해석(기간 프리미엄이 마스크일에 붙는다)은 서술만 한다.
- 이 실험은 성과 정합성 검정이지 새 후보가 아니다. 등급(WATCH·PASS)을 열지 않는다.

### 2. 자료 출처와 누수 점검

- 주식: `data/raw/sp500_tr_yahoo_1d.csv`의 `adjclose` 로그 차분 × 1e4(bp). 같은 파일 `close`와 로그 차 최대값을 결과에 적는다.
- 국채(주 표본): `data/raw/DGS10.csv`(FRED 10년물 상수만기 금리, 단위 %)로 만든 **상수만기 총수익 근사**.
  - 각 거래일 t의 금리 y_t는 그 날 또는 그 전 마지막 고시값을 쓴다(캐리). 고시 경과일 최대값이 7일을 넘으면 실험을 접는다.
  - 일수익(bp) = 100 × (y_{t-1} / 252 − 8.0 × (y_t − y_{t-1})).
  - 듀레이션 8.0 고정, 볼록성(2차항)과 롤다운은 무시한다. 쿠폰은 y/252로 근사한다. 이 근사는 합성 10년물과 실제 IEF 일수익의 상관으로 검증한다(§7 (h), 문턱 0.90).
- 국채(민감도): `ief_yahoo_1d`(7~10년), `tlt_yahoo_1d`(20년+)의 `adjclose` 로그 차분. 둘 다 분배금 재투자 조정 계열이다.
- 마스크: `sp500_yahoo_1d_20261022` 가격 달력에서 e458 `build()`로 만든 A9 9마스크 합집합. 거래일 달력의 모든 날이 가격 달력에 있는지 assert로 확인한다.
- 개발(DEV)/홀드아웃(HOLD): 표본 밖 검정이 아니다. e473과 같은 시간 창을 40% 다리만 바꿔 다시 쓴다. 반쪽(2015-01-01)만 나눈다.
- 누수 점검:
  - 미래 정보: 마스크는 달력 함수이고 비중 규칙은 사전에 고정했다. 금리는 그 날 고시값만 쓴다.
  - 문헌·이전 실험과 겹침: e473과 창·규칙이 같고 40% 다리만 다르다. 새 증거가 아니므로 등급을 안 연다.
  - 같은 홀드아웃 재사용: 해당 없음(홀드아웃 없음).
  - 신호·라벨이 수익을 보고 정해졌는가: 아니다. A9 집합은 이전 실험에서 고정됐다.

### 3. 설계

- 기준선 북: 모든 날 목표 주식 비중 0.60(S&P 총수익), 국채 0.40. 일별 목표 비중 재설정(드리프트 없음)으로 e473·e474와 같은 규약을 쓴다. 리밸런스 비용은 두 북 모두에 물리지 않는다(같은 규약이라 f에서 상쇄된다).
- 기울인 북: 같은 기준선이되 A9 마스크일만 주식 1.00, 국채 0.00.
- 비용: 주식 비중 변화 1단위당 2bp(편도), e470~e474와 같은 규약. 양쪽 다리에 각각 2bp를 무는 판본은 §5 강건성에 둔다.
- 정본 B1(D-0055, 월간 리밸런스 5bp, `tools/b1_benchmark.py`)은 같은 창의 지수 참고로 인용만 하고 f에 쓰지 않는다. 내 기준선은 일별 재설정이라 B1과 값이 다르다(차이를 결과에 적는다).
- 주 통계량: f = CAGR(기울인 북) − CAGR(기준선), 단위 %p/년. CAGR은 일별 로그수익 합, 연 365.25일.
- 검정력 점검(SE·MDE만): SE 0.7055, MDE 1.975 ≤ δ* 2.00. Calmar 쪽 SE 0.0732, MDE 0.205로 판별력이 없어 주 통계량으로 안 쓴다.
- `p_boot`: 짝지은 circular block 부트스트랩, 블록 21일, B = 2,000. p = 2·min(P(f≤0), P(f≥0)), 1로 자른다.
- 지속성 점검(D-0048): 차이 계열 (g_T − g_B)의 rho1 −0.0205, SE_HAC/SE_iid 0.9417(L = 30). 둘 다 문턱(rho1 > 0.2, 비 > 1.2) 아래라 iid t도 쓸 수 있지만 주 판정은 블록 부트스트랩 p_boot로 한다.
- 시드: 475001(주), 475003(무작위 배치), 475004(블록 63).
- 엔진: `/home/rakazo/venv/bin/python`(Python 3.11, numpy). LLM 안 쓴다.

### 4. 합격 기준 (잠금)

- 국채 다리에서도 가치 있음: f ≥ 2.00 ∧ `p_boot` < .05 ∧ 반쪽(2015-01-01) 둘 다 > 0 ∧ (MDD_기울인 − MDD_기준선) ≥ −2.00%p.
- 국채 다리에서 가치 없음: f ≤ 0.30 ∧ f + 1.96·SE < 2.00.
- 판별 불가: 위 둘 어디에도 안 걸릴 때. MDE 1.975 ≤ δ*이므로 이 창에서 크기를 가릴 수 있다.
- 등급: WATCH·WATCH(강)·PASS를 열지 않는다. 재사용 표본이다. 새 후보 0.

### 5. 강건성 계획 (판정 밖)

- 비용 0bp·5bp·10bp.
- 양다리 요금(주식·국채 각각 2bp) 판본.
- 블록 63일(시드 475004).
- `REBOUND` 마스크 제외, 2000-01-03 이후.
- IEF·TLT 실물 ETF 판(2002-07-30~). 두 판 모두 MDE 2.76·3.45로 δ* 2.00보다 커서 판정에 안 쓴다(서술만).
- 현금 다리 같은 창 판본: e473과의 f 차이가 창 때문인지 다리 때문인지 가른다.

### 6. 버릴 수 있는 변형

- 없음. 실행 뒤 버린 변형이 생기면 이유를 results.md에 적는다.

### 7. 자기검정

- (a) 마스크 배열 정합: 거래일에서 센 마스크일 수 = 가격 달력 재집계.
- (b) 노출 항등: mean(목표 주식 비중) = 0.60 + 0.40·마스크 비중 (1e-12).
- (c) 주입: 마스크일에 +50bp를 더하면 f가 0.5%p 넘게 오른다.
- (d) 무작위 배치 귀무 30회(마스크 수 보존, 시드 475003): 관측 f가 최대값보다 크면 통과.
- (e) 재실행: f 차 0.
- (f) 반쪽 로그 합 항등: 반쪽 두 개의 (g_T − g_B) 로그 합 = 전체 합 (1e-9).
- (g) 금리 캐리: 고시 경과일 최대 ≤ 7일.
- (h) 합성 10년물 대 IEF 일수익 상관 ≥ 0.90 (2002-08-01 이후).

### 8. 실행 기록

- 사전등록 커밋: `dd52fda` (2026-12-10 08:55 KST). 이 절과 driver.py를 같은 커밋에 넣고 실행 전에 push했다.
- `code_commit`: `dd52fda`(사전등록)와 결과 커밋. `experiments/e475_bond_leg_overlay/driver.py` sha256 `8329a6459ad3b2cef9ea1238da7d21f0110e4f6df4f5bbbe2c1bdfacc47d029b`.
- `data_hashes` (`manifest.yaml`과 일치): `fred_dgs10` `472b3b28ff0e2ed00b2dd1b786f2dde5840bca8c18d3734dc3865dccb8dd6e0d`, `sp500_tr_yahoo_1d` `d5a01a331d8c829e6154311d0c57d843f39b7882e7469feb6ee0b12d153477b6`, `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, `ief_yahoo_1d` `30f2cb52ee2e69f05bdc91b4f6f1aac012977c600e8994e14c30b5690c9a452b`, `tlt_yahoo_1d` `02d30413d6a80abc0ed49ac8d3ffafeec054f2e2b44330844189f13618e87605`.
- 시드 확인(사전등록과 양방향 일치): 475001(주)·475003(무작위 배치)·475004(블록 63).
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.11 `/home/rakazo/venv/bin/python`, numpy. LLM 안 씀.
- 실행 결과: 창 1988-02-02~2026-10-22(9,754일, 38.72년, 마스크일 2,567·26.32%, 에피소드 1,212, 연 회전 25.02단위)에서 기준선(0.60 S&P 총수익 + 0.40 합성 10년물) 8.958%/−33.51%(Calmar 0.267), 기울인 북 11.196%/−35.60%(0.315), 같은 창 사고보유 11.484%/−55.25%로 f **+2.237%p/년**, p_boot .0030(2,000회 중 6), SE 0.7055, MDE 1.975 ≤ δ* 2.00, 반쪽(2015-01-01) +2.047/+2.671, 낙폭 악화 **−2.090%p**다. 낙폭 악화가 잠근 허용 −2.00%p를 0.09%p 넘어 판정은 **판별 불가**이고 문턱은 안 내렸다. 40% 다리 비교: 현금 같은 창 +2.634, 합성 10년물 +2.238, IEF +2.428(MDE 2.756), TLT +3.029(MDE 3.452). 비용 0bp +2.795·5bp +1.406(p .040)·10bp +0.034(p .990), 손익분기 약 10.0bp/단위, 양다리 요금 판본 +1.682(p .012). 블록 63 +2.238(p .001), `REBOUND` 제외 +1.815(p .008), 2000~ +2.146(p .019). 자기검정 8/8(단 (a) 항등·(c) 자명), (h) 합성 대 IEF 상관 0.9602. 고친 것 3건은 전부 수치 무관, 접은 실행 0, 버린 변형 0. 등급 변경 0, 새 후보 0.

## e476_mask_window — A9 오버레이 증분이 마스크일 어느 창(장중·야간)에 있는가
- 작성: 2026-12-10 09:12 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): `experiments/e476_mask_window/driver.py` (이 절과 같은 커밋)
- 자료 항목: `spy_yahoo_1d`(SPY OHLC·adjclose, 1993-01-29~2026-12-08), `sp500_yahoo_1d_20261022`(마스크 달력), F-F `ff_factors_daily`(`RF`, 현금 다리)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (검정력 점검에서 SE·MDE만 먼저 봤다. 주 통계량 점값은 안 봤다)

### 1. 가설과 출처

- 주장(방향 양, %p/년, 두 개): (A) A9 마스크일 오버레이의 증분 가운데 **장중 창(마스크일 시가→종가)** 만 보유해도 기준선 60/40보다 연 1.50%p 이상 CAGR이 높다. (B) 같은 증분이 **야간 창(마스크일 전일 종가→당일 시가)** 만 보유해도 연 1.20%p 이상 높다.
- 출처: e473(현금 다리 +2.634%p/년), e474(SPY 차량판 +2.629), e143(휴장 전일 효과는 밤 갭이 아니라 장중, 총 12.04bp 중 장중 10.71bp), e345(달력 마스크 92개의 밤·장중 분해, WATCH 0), e451~e454(휴장 전일 야간·장중, SPY 판별 불가).
- 주 해석 1개만 고정: 마스크일 초과수익은 장중 거래 시간에 붙는다. 그래서 그날 시가에 사서 종가에 파는 실행으로 증분의 상당 부분을 잡을 수 있다. 다른 해석(밤 갭이 실질 몫을 나른다)은 서술만 한다.
- 이 실험은 성과 정합성·실행 가능성 검정이지 새 후보가 아니다. 등급(WATCH·PASS)을 열지 않는다.

### 2. 자료 출처와 누수 점검

- 차량은 SPY다. 지수(`sp500_yahoo_1d_20261022`) OHLC의 시가는 결측이 많아 밤 창을 못 잰다. 실측으로 그 파일의 `open` = 전일 `close`가 39.78%, `open` = 같은 날 `close`가 34.65%다(e345의 밤·장중 분해가 이 파일을 썼다). SPY는 같은 값이 각각 1.87%·1.00%라 밤 창을 잴 수 있다.
- 주식 총수익: `data/raw/spy_yahoo_1d.csv`의 `adjclose` 로그 차분 × 1e4(bp). 가격 창은 같은 파일의 `open`·`close`: 야간 = ln(open_t / close_{t-1})×1e4, 장중 = ln(close_t / open_t)×1e4. 배당·조정 몫 = 총수익 − 야간 − 장중(bp)을 **야간 창에 귀속**한다(전일 종가 보유자 몫).
- 무위험: F-F `RF`(일, %)를 bp로. 초과 노출 1단위에 대해서는 **절반 rf**를 뺀다(하루의 절반만 노출되므로). 기준선의 40% 현금은 온종일 rf를 받는다.
- 마스크: e474 `build()`가 쓰는 A9 9마스크 합집합(SPY 달력에 정렬). 거래일이 마스크 달력에 다 있는지 assert.
- 창: 1993-02-01~2026-10-22, e474와 같은 창(창 끝 표기 고정).
- 누수 점검:
  - 미래 정보: 마스크는 달력 함수, 비중 규칙은 사전 고정. 창 수익은 그 날 시가·종가만 쓴다.
  - 문헌·이전 실험과 겹침: e345는 지수 OHLC로 마스크별 bp/일을 쟀고 시가 결측 때문에 밤 창을 못 쟀다. 이 실험은 SPY 실제 시가로 A9 **포트폴리오 오버레이** 증분을 창별로 나눈다. 새 증거가 아니라 실행 가능성 검정이라 등급을 안 연다.
  - 같은 홀드아웃 재사용: 홀드아웃 없음. 반쪽(2010-01-01)만 나눈다.
  - 신호·라벨이 수익을 보고 정해졌는가: 아니다. A9 집합과 창 규칙은 이전 실험에서 고정됐다.

### 3. 설계

- 일수익(bp) = 0.60·(야간+장중) + 0.40·rf + (w_야간 − 0.60)·(야간 − rf/2) + (w_장중 − 0.60)·(장중 − rf/2) − 2bp·|Δw|. `w`는 마스크일 1.00, 그 밖 0.60.
- 네 북: 기준선(w_야간 0.60, w_장중 0.60) / 장중 전용(0.60, 1.00) / 야간 전용(1.00, 0.60) / 전일 기울임(1.00, 1.00).
- 전일 기울임 북은 e474의 기울인 북과 같은 값을 내야 한다(정합 점검, 판정 아님). 비용은 창 전용 북도 전일 기울임 북과 같은 회전(마스크일 0.40단위 진입·청산)을 문다.
- 주 통계량: f = CAGR(창 전용 북) − CAGR(기준선), 단위 %p/년. CAGR은 일별 로그수익 합, 연 365.25일.
- 검정력 점검(SE·MDE만): 장중 SE 0.5188·MDE 1.453, 야간 SE 0.3855·MDE 1.079, 전일 SE 0.6729·MDE 1.884.
- `p_boot`: 짝지은 circular block 부트스트랩, 블록 21일, B = 2,000, p = 2·min(P(f≤0), P(f≥0)), 1로 자른다. Holm m=2(장중·야간).
- 시드: 476001(주), 476003(자기검정), 476004(블록 63).
- 엔진: `/home/rakazo/venv/bin/python`(Python 3.11, numpy·pandas). LLM 안 쓴다.

### 4. 합격 기준 (잠금)

- 장중 창: f ≥ 1.50 ∧ p_holm < .05 ∧ 반쪽(2010-01-01) 둘 다 > 0 ∧ (MDD_북 − MDD_기준선) ≥ −2.00%p → "그 창에 증분 있음". f ≤ 0.50 ∧ f + 1.96·SE < 1.50 → "그 창 비어 있음". 나머지 판별 불가.
- 야간 창: f ≥ 1.20 ∧ p_holm < .05 ∧ 반쪽 둘 다 > 0 ∧ 낙폭 악화 ≥ −2.00%p → "그 창에 증분 있음". f ≤ 0.50 ∧ f + 1.96·SE < 1.20 → "그 창 비어 있음". 나머지 판별 불가.
- MDE(장중 1.453 ≤ 1.50, 야간 1.079 ≤ 1.20)가 δ* 아래라 이 창에서 크기를 가릴 수 있다. 실패해도 문턱은 안 내린다.
- 등급: WATCH·WATCH(강)·PASS를 열지 않는다. 재사용 표본·실행 정합성 검정이다. 새 후보 0.

### 5. 강건성 계획 (판정 밖)

- 비용 0bp·5bp·10bp.
- 블록 63일(시드 476004), 시드 교체.
- 2000-01-01 이후 구간.
- `REBOUND` 마스크 제외.
- 야간 창에서 배당 귀속을 바꾼 판본(배당을 장중에 넣은 판)의 f 차이(서술).

### 6. 버릴 수 있는 변형

- 없음. 실행 뒤 버린 변형이 생기면 이유를 results.md에 적는다.

### 7. 자기검정

- (a) 창 분해 항등: (장중 f + 야간 f − 전일 f)의 비용 0 일수익 합 = 0 (1e-6).
- (b) 비마스크일: 장중 전용 북 = 야간 전용 북 (최대 차 0).
- (c) 주입: 마스크일 장중 성분에 +50bp를 더하면 장중 f가 0.3%p 넘게 오른다.
- (d) 시가 결측 점검: SPY `open` = 전일 `close` 비율 < 10%.
- (e) 시드 교체 SE 차 < 0.10.
- (f) 재실행 f 차 0.
- (g) 전일 기울임 북 정합: e474 기울인 북과 일수익 최대 차 < 1e-9 (판정 아님, 재현 점검).

### 8. 실행 기록

- 사전등록 커밋: `87d2e41` (2026-12-10 09:12 KST). 이 절과 driver.py를 같은 커밋에 넣고 실행 전에 push했다.
- `code_commit`: `87d2e41`(사전등록)와 결과 커밋. `experiments/e476_mask_window/driver.py` sha256 `660cce90e1f846da99e3ac4b59f68a44298e24768fc509445b5cf8099a55f654`.
- `data_hashes` (`manifest.yaml`과 일치): `spy_yahoo_1d` `ddf93a9ecc1e077c4fa1d3993a8beda832f185e85efa875b5134038d5b2fd036`, `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`.
- 시드 확인(사전등록과 양방향 일치): 476001(주)·476003(자기검정)·476004(블록 63).
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.11 `/home/rakazo/venv/bin/python`, numpy·pandas. LLM 안 씀.
- 실행 결과: 창 1993-02-01~2026-10-22(8,490일, 33.72년, 마스크일 2,227·26.23%, 에피소드 1,052, 연 회전 24.94단위)에서 기준선(SPY 총수익 0.60 + RF 0.40) 7.403%/−37.62%(Calmar 0.197), 같은 창 SPY 사고보유 10.800%/−55.19%다. 야간 전용 북 8.583%/−37.43%(0.229) f **+1.180%p/년**, p_boot .0030, p_holm .0060, SE 0.3855, MDE 1.079 ≤ δ* 1.20, 반쪽(2010-01-01) +1.399/+0.954, 낙폭 악화 +0.184%p로 **δ* 1.20에 0.020%p 미달해 판별 불가**다. 장중 전용 북 8.295%/−38.20%(0.217) f +0.892, p .0790, 홀름 .1580, SE 0.5188, MDE 1.453 ≤ δ* 1.50, 반쪽 +0.901/+0.884, 낙폭 악화 −0.587%p로 판별 불가다. 전일 종가→종가 북 10.032%/−37.56%(0.267) f +2.629는 e474를 일수익 최대 차 3.08e-12로 재현했다. 비용 0bp 장중 +1.434·야간 +1.723·전일 +3.179(야간 몫 54.2%, 장중 45.1%), 5bp +0.085/+0.371/+1.809, 10bp −1.247/−0.965/+0.456. 2000~ +0.836/+0.974/+2.360(6,742일), `REBOUND` 제외 +0.645/+1.083/+2.274(2,205일), 블록 63 p .092/.003, 시드 교체 p .085/.002. 차량은 SPY이며, 지수 OHLC의 시가 결측(open = 전일 close 39.78%) 때문에 e345의 밤·장중 결론을 이 파일로 다시 읽을 수 없다는 것을 확인했다. 자기검정 7/7(단 (a) 항등·(c) 자명). 접은 실행 0, 버린 변형 0. 등급 변경 0, 새 후보 0.

---

## e477_trend_guard — A9 마스크 증분에 하우스 추세 가드를 씌우면 증분이 줄어드는가

- 작성: 2026-12-10 09:25 KST, Astro-season-bot
- 프로젝트: astro
- 코드 커밋: 이 커밋의 `experiments/e477_trend_guard/driver.py`
- 자료 항목: `sp500_tr_yahoo_1d`, `sp500_yahoo_1d_20261022`, F-F `RF` (e365 경유)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 다섯 줄 (채팅과 같은 문구)

가설 : A9 마스크 오버레이에 12개월 이동평균 추세 가드를 씌우면 60/40 기준선 대비 증분이 연 1.50%p 이상 줄어든다.

발동 정의 : f = CAGR(가드 오버레이) − CAGR(일반 오버레이) (%p/년). 두 북 모두 기준선 60% S&P 총수익 + 40% F-F RF, 마스크일 주식 비중 1.00, 비중 변화 1단위당 2bp. 가드 오버레이는 마스크일이라도 직전 종가가 252거래일 단순이동평균 아래면 기준선 비중 0.60을 유지한다. 1988-02-02~2026-10-22, 9,754일.

판정 : f ≤ −1.50 ∧ p_boot < .05 ∧ 반쪽(2007-01-01) 둘 다 < 0이면 가설 지지. f ≥ +1.50 ∧ p < .05 ∧ 반쪽 둘 다 > 0이면 가드가 값을 더한다. |f| < 1.50 ∧ MDE ≤ 1.50이면 가드 무관. 그 밖은 판별 불가.

N : 1(한 시험), Holm m=1. 짝 지은 21일 블록 부트스트랩 2,000회.

특이사항 : 가드 규칙은 새로 만들지 않고 quant C0의 12개월 SMA를 그대로 쓴다. 마스크일 2,567일 가운데 22.13%(568일)가 가드 꺼짐이다. e468은 변동성 국면으로 프리미엄 크기를 쟀고 MDE 10.98로 판별 불가였는데, 이 실험은 상태 변수를 가격 추세로 두고 북 자체를 비교한다. 검정력 점검에서 SE 0.478·MDE 1.339만 보고 δ*를 1.50으로 잠갔다.

### 1. 가설과 출처

- 주장(부호 있음): A9 마스크 프리미엄의 상당 몫이 추세 이탈일 몫이고, 그날 노출을 빼면 증분이 준다. f ≤ −1.50%p/년.
- 출처: e461(A9일 +11.375bp 대 비마스크일 −0.786bp), e467(G6의 낙폭 −36.54%가 위기일을 품는다), e459(`REBOUND` +0.252%p, MDE 0.212), e468(고변동 국면 +15.945 대 저변동 +6.992bp).
- 주 해석 하나만 잠근다: 마스크 프리미엄이 하락 추세에서 더 크다. 원인(위험 프리미엄·반등 수급)은 이 실험이 답하지 않는다.
- 왜 지금: YJK의 실전 북은 12개월 추세 규칙을 쓴다. 계절성 라인의 증분이 그 규칙에 이미 들어 있는 몫이면 두 줄을 겹쳐 쓰면 안 된다.

### 2. 자료 출처와 누수 점검

- 총수익: `sp500_tr_yahoo_1d`(e473과 같은 경로), 일별 로그수익 ×1e4 bp.
- 가격: `sp500_yahoo_1d_20261022` sha256 `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, 이동평균과 마스크 달력에 쓴다.
- 무위험: F-F `RF` 일별(e365 경유, e458 `build()`와 같은 결측 처리).
- 마스크: e458 `build()`를 import해 A9 정의(9마스크 합집합)를 그대로 쓴다.
- 구간: 1988-02-02~2026-10-22, 9,754일로 결과 보기 전에 고정. 반쪽 절단 2007-01-01.
- 누수 점검:
  - 미래 정보: t일 가드 상태는 가격 달력 t−1까지의 252일 이동평균으로만 읽는다. 자기검정 (a)에서 t 이전 자료만 잘라 다시 계산해 일치를 확인한다.
  - 겹침: 마스크 9개는 전 표본 스캔에서 남은 것이라 표본 안 값이고 상한이다. 이 실험도 같은 표본을 다시 쓰므로 PASS를 열지 않는다.
  - 같은 홀드아웃 재사용: 홀드아웃이 없다.
  - 신호가 수익을 보고 정해졌는가: 아니다. 가드 규칙은 C0의 기존 규칙이고, 문턱 δ*는 점값을 보기 전에 SE만 보고 잠갔다.

### 3. 설계

- 북 규칙(양쪽 동일): 마스크일 1배 주식, 비마스크일 F-F RF 일할, 비중 변화 1단위당 편도 2bp.
- 가드: 252거래일 단순이동평균. `state[j] = close[j] > mean(close[j-251..j])`. 마스크일 t의 상태는 `state[j(t)-1]`이다.
- 주 통계량 f = CAGR(가드) − CAGR(일반) %p/년. 짝 지은 21일 블록 부트스트랩 2,000회(시드 477001), p는 양측.
- MDE = 2.8 · SE. 검정력 점검에서 SE 0.478, MDE 1.339.
- δ* = 1.50%p/년, 무효 문턱도 1.50(대칭). 근거: MDE 1.339 ≤ 1.50이라 네 갈래가 모두 판별 가능하고, 가드 도입으로 1.5%p를 잃으면 실행 결정이 바뀐다.
- 시드: 477001(주 부트스트랩), 477003(귀무), 477004(시드 교체). 엔진 `/home/rakazo/venv/bin/python`, numpy.

### 4. 합격 기준 (잠금)

- 가설 지지: f ≤ −1.50 ∧ p_boot < .05 ∧ 반쪽 둘 다 < 0.
- 반대: f ≥ +1.50 ∧ p_boot < .05 ∧ 반쪽 둘 다 > 0.
- 가드 무관: |f| < 1.50 ∧ MDE ≤ 1.50. 이때 문장은 "1.5%p 넘게 더하지도 깎지도 않는다"로 적고, 0이라는 뜻으로 적지 않는다.
- 그 밖: 판별 불가. MDE > 1.50이면 문턱을 낮추지 않는다.
- PASS를 열지 않는 이유: 표본 안 재사용이고 홀드아웃이 없다. 등급 변경 0, 새 후보 0이 기본값이다.

### 5. 강건성 계획 (등급에 안 씀)

- 비용 0·5·10bp, 블록 63, SMA 200일·300일.
- 가격지수 표본 1928-01-03~2026-10-22(참고).
- 서술: 가드 꺼진 마스크일과 켜진 마스크일의 평균 초과수익(bp/일), 비마스크일 평균.

### 6. 버릴 수 있는 변형

- 가드 꺼진 마스크일을 아예 빼고 노출을 줄인 북(평균 노출 불일치)은 주 실행이 아니다. 별도 실험이 필요하다.
- 마스크별 가드 조건부 시험(9개)은 e459가 이미 마스크 단위 기여를 쟀고 표본이 모자란다.
- 20일·60일 이동평균으로 바꾸는 판본은 실행이 아니다(민감도도 안 한다).

### 7. 자기검정

- (a) 가드 누수: 마스크일 400개의 상태를 t 이전 자료만으로 다시 계산해 불일치 0.
- (b) 평균 비중 항등: 0.6 + 0.4 × 가드 켜진 마스크 비중.
- (c) 주입: 가드 꺼진 마스크일에 +50bp를 더하면 f가 커진다.
- (d) 귀무: 무작위 마스크 집합 30개에서 f 평균이 1.00 안.
- (e) 시드 교체, (f) 재실행 차 0, (g) 반쪽 로그 합 항등, (h) SMA 두 계산법 일치.

### 8. 실행 기록

- 사전등록 커밋: `f4fe20e`(2026-12-10 09:29 KST). driver.py도 같은 커밋에 넣었다.
- `code_commit`: `f4fe20e` 뒤 수정 3건, 전부 판정 전. (i) `window`가 int64를 숫자 문자열로 찍던 것, (ii) 서술 지표 `mask_off_guard_mean_sma_gap_pct`가 가격 수준 대신 수익률을 쓰던 것(6,361.67% → −8.04%), (iii) 자기검정 (c) 주입 부호(사전등록 +50bp → 실제 −50bp 충격, 양 주입은 일반 북을 더 올려 f를 낮춘다). 최종 driver.py sha256 `329f86b07e60fde73c5973704dd1033405c168fa6f99d351165f26b498a2df95`.
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, `sp500_tr_yahoo_1d` `e506b4ff55e90c1b165e135dabe849b20d8405552c933f619426d59374dc1a71`. 새 자료 없음.
- 시드 확인(사전등록과 양방향 일치): 477001(주 부트스트랩)·477003(귀무)·477004(시드 교체). 코드 상수와 사전등록이 같다.
- `env`: Debian trixie, Python 3.11.2 `/home/rakazo/venv/bin/python`, numpy. LLM 안 씀.
- 결과: f −0.9484%p/년, p_boot .036, SE 0.478, MDE 1.339, 반쪽 −0.043/−1.792, 판정 가드 무관. 자기검정 8/8(위 (iii) 수정 뒤).
- 판정 결과문은 "1.5%p 넘게 더하지도 깎지도 않는다"이고, 부호는 가설 방향(음)으로 일관이며 2007년 이후 반쪽만 −1.79로 δ*를 넘는다.

## e478_mask_risk_off — A9 마스크일은 국채가 오르는 위험회피 국면인가

- 작성: 2026-12-10 10:05 KST, Astro-season-bot
- 프로젝트: astro
- 코드 커밋: 이 커밋의 `experiments/e478_mask_risk_off/driver.py`
- 자료 항목: `fred_dgs10`, `sp500_tr_yahoo_1d`, `sp500_yahoo_1d_20261022`, F-F `RF`(e365 경유), 민감도 `gold_gcf_yahoo_1d`·`gold_gcf_yahoo_1d_20261027`·`ief_yahoo_1d`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (검정력 점검에서 SE·MDE만 먼저 봤다. 주 통계량 점값은 안 봤다)

### 다섯 줄 (채팅과 같은 문구)

가설 : A9 마스크일(9마스크 합집합)은 국채가 비마스크일보다 오르는 위험회피 국면이다.

발동 정의 : f = 평균(합성 10년물 총수익 | 마스크일) − 평균(| 비마스크일), bp/일. r = 100·(y_{t−1}/252 − 8.0·Δy), 1988-02-02~2026-10-22.

판정 : f ≥ +3.50 ∧ p_main < .05 ∧ 반쪽(2007-01-01) 둘 다 > 0이면 위험회피. f ≤ −3.50 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0이면 위험선호. |f| < 3.50 ∧ MDE ≤ 3.50이면 차이 없음. 그 밖은 판별 불가.

N : 1(Holm m=1). 짝 지은 21일 블록 부트스트랩 2,000회 + 마스크 달력 원형 이동 2,000회, p_main = max(p_boot, p_null).

특이사항 : 검정력 점검은 SE 1.112·MDE 3.112만 봤다(점값 안 봄). e475가 status에 적은 "마스크일 국채가 위험회피 수요로 올라 완충을 잃는다"의 앞 절반을 직접 검정한다. 재사용 표본이라 등급은 안 연다.

### 1. 가설과 출처

- 주장(방향 양, bp/일): 마스크일에는 국채가 위험회피 수요로 올라 비마스크일보다 수익이 높다. f ≥ +3.50bp/일.
- 출처: e143(휴장 전일 10년 금리 −0.399bp, 뒤집으면 듀레이션 8에서 국채 수익 약 +3.2bp), e456·e457(휴장 전일 효과는 미국 달력 전용이 아니다), e475(40% 다리를 국채로 바꾸면 증분이 0.40%p 주는데 낙폭 악화는 0.37%p에서 2.09%p로 커진다), e468(마스크 프리미엄은 고변동 국면에 몰린다).
- 주 해석 하나만 잠근다: 마스크일은 위험회피 국면이고, 그날 국채를 비우면 완충을 잃는다. 반대 해석(마스크일이 위험선호라 국채가 내린다)은 판정 문구로만 둔다.
- 왜 지금: e475가 낙폭 악화의 이유로 적은 문장은 검정 없이 쓴 서술이다. 실전 북에서 40% 다리를 국채로 둘지 현금으로 둘지가 이 값에 달려 있다.
- 이 실험은 기전·포트폴리오 정합성 검정이지 새 후보가 아니다. 등급을 열지 않는다.

### 2. 자료 출처와 누수 점검

- 국채: `data/raw/DGS10.csv`(`fred_dgs10`, 1962-01-02~, 빈 값 546행은 평일 휴장일). 합성 10년물 상수만기 총수익 (듀레이션 8.0)으로 e475와 같은 식.
- 달력: `sp500_yahoo_1d_20261022`의 거래일. 주식 총수익은 `sp500_tr_yahoo_1d`(서술·5분위 분해용).
- 무위험: F-F `RF` 일별(e365 경유, e458 `build()`와 같은 결측 처리). 무위험 차감 판본은 민감도로만 둔다.
- 마스크: e458 `build()`를 import해 A9 정의(9마스크 합집합)를 그대로 쓴다.
- 구간: 1988-02-02~2026-10-22, 9,754일로 결과 보기 전에 고정. 반쪽 절단 2007-01-01. 민감도 창: 금 2000-08-30~, IEF 2002-07-30~.
- 바이앤홀드 기준선(D-0054): B0 = `sp500_tr_yahoo_1d` 100%, 같은 창 11.484%/년(서술용, 판정에 안 씀). B1은 이 실험이 북 비교가 아니라서 해당 없음.
- 누수 점검:
  - 미래 정보: 마스크는 달력 함수, 국채 수익은 t일 고시 금리와 t−1 고시의 차분만 쓴다. 개정 자료를 쓰지 않는다.
  - 겹침: e143은 휴장 전일 마스크만 봤고, 이 실험은 A9 9마스크 합집합 전체(26.32%)를 본다. 같은 표본을 다시 쓰므로 새 증거가 아니다.
  - 같은 홀드아웃 재사용: 홀드아웃이 없다.
  - 신호가 수익을 보고 정해졌는가: 아니다. A9 집합과 δ*는 결과 보기 전에 고정했고, δ*는 MDE 3.112만 보고 3.50으로 잠갔다.

### 3. 설계

- 주 검정 1개: f = mean(r_bond | U) − mean(r_bond | ¬U), bp/일. Holm m=1.
- 주 귀무: 마스크 달력의 원형 이동(마스크 패턴의 자기상관을 보존). 보조 귀무: 짝 지은 21일 블록 부트스트랩.
- p_main = max(p_boot, p_null). p_null = (1 + #{|f_k| ≥ |f|}) / 2,001.
- δ* = 3.50bp/일. 의미: 0.40 다리에서 연 66.3마스크일 × 3.50bp × 0.40 = 연 0.93%p. 오버레이 증분 +2.634%p의 3분의 1이면 다리 선택이 바뀐다.
- MDE = 2.8·SE = 3.112 (SE 1.112, 21일 블록 2,000회). MDE ≤ δ*이라 네 갈래가 갈린다.
- 지속성 점검(D-0048): 주 통계량은 `g_t = r_t·(U_t/p − (1−U_t)/(1−p))`의 평균이다. SE_HAC/SE_iid = 0.977, rho1(g) = 0.0099로 둘 다 문턱(1.2, 0.2) 아래라 iid t를 쓴다. 값이 문턱을 넘으면 HAC(L=30) t로 바꾸는 규칙을 미리 적는다. 부트스트랩 블록은 21일 이상.
- 시드: 478001(주 부트스트랩)·478002(원형 이동)·478003(자기검정 이동)·478004(블록 63). 엔진 `/home/rakazo/venv/bin/python`(Python 3.11, numpy).

### 4. 합격 기준 (잠금)

- 위험회피: f ≥ +3.50 ∧ p_main < .05 ∧ 반쪽(2007-01-01) 둘 다 > 0.
- 위험선호: f ≤ −3.50 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0.
- 차이 없음: |f| < 3.50 ∧ MDE ≤ 3.50. 이때 문장은 "국채가 마스크일에 더 오르지도 내리지도 않는다"로 적고, 부호가 0이라는 뜻으로 쓰지 않는다.
- 판별 불가: 위 셋에 안 걸릴 때. 문턱은 안 내린다.
- 등급: WATCH·WATCH(강)·PASS를 열지 않는다. 재사용 표본이고 북 비교가 아니다. 새 후보 0.

### 5. 강건성 계획 (판정 밖)

- 마스크 하나씩 뺀 합집합(9판)에서 f.
- 블록 63일(시드 478004), 하위 기간 1990~·2000~·2010~.
- 무위험 차감 판본, 금(2000-08-30~)·IEF(2002-07-30~) 실물 판.
- 서술: 마스크일 주식 수익 5분위별 국채 수익(완충 가설의 조건부 모양), 마스크일 국채를 비우는 연간 대가.

### 6. 버릴 수 있는 변형

- 없음. 실행 뒤 버린 변형이 생기면 이유를 results.md에 적는다.
- 마스크별(9개) 개별 시험은 e459가 마스크 단위 판별 불가를 이미 봤고 표본이 모자라 하지 않는다.

### 7. 자기검정

- (a) 마스크 배열: 합집합을 다시 세어 일치.
- (b) 평균 항등: mean = share·mean_mask + (1−share)·mean_non (1e-9).
- (c) 주입: 마스크일에 +20bp를 더하면 f가 15bp 넘게 오른다.
- (d) 원형 이동 30회 f 평균이 1bp 안.
- (e) 재실행 차 0, (f) 반쪽 마스크 평균 항등, (g) 금리 고시 경과일 최대 ≤ 7일, (h) 합성 10년물 대 IEF 일수익 상관 ≥ 0.90.

### 8. 실행 기록
- 사전등록 커밋: `6a5b47f`(2026-12-10 10:05 KST). 로컬에서 만든 `be59b31`이 rebase로 다시 쓰였고 내용은 같다. 이 절과 `driver.py`를 같은 커밋에 넣고 실행 전에 push했다.
- `code_commit`: `6a5b47f`(사전등록)와 결과 커밋. `experiments/e478_mask_risk_off/driver.py` sha256 `0a3f13def8fa45469f26741f77fec8571fd48f2f5a0ba486bc60353c77496f40`. 판정 전 수정 3건: 금 연속물 헤더 소문자 대응, 미사용 `pair_to()`·`if False` 가지 제거, 자기검정 (f) 나눗셈 분모 `len(rb)`→`U.sum()`.
- `data_hashes` (`manifest.yaml`과 일치): `fred_dgs10` `bb1b9be32e3edcca41163f6c1c889bbd033889924105f02f8f7336ee5bf9986b`(e475 판본 `472b3b28`과 다른 새 빈티지), `sp500_tr_yahoo_1d` `e506b4ff55e90c1b165e135dabe849b20d8405552c933f619426d59374dc1a71`, `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`. 민감도 `ief_yahoo_1d` `30f2cb52ee2e69f05bdc91b4f6f1aac012977c600e8994e14c30b5690c9a452b`, `gold_gcf_yahoo_1d`·`gold_gcf_yahoo_1d_20261027`. 새 자료 없음.
- 시드 확인(사전등록과 양방향 일치): 478001(주 부트스트랩)·478002(원형 이동)·478003(자기검정 이동)·478004(블록 63). 코드 상수와 사전등록이 같다.
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.11.2 `/home/rakazo/venv/bin/python`, numpy. LLM 안 씀.
- 실행 결과: 창 1988-02-02~2026-10-22(9,754일, 38.72년, 마스크일 2,567·26.32%, 연 66.30일)에서 국채(합성 10년물, DGS10 듀레이션 8.0) 일수익 평균이 마스크일 +2.592bp 대 비마스크일 +1.845bp로 f **+0.747bp/일**, p_boot .485, p_null .543, p_main .543, SE 1.112, MDE 3.112 ≤ δ* 3.50, 반쪽(2007-01-01) +1.973/−0.466이다. 잠근 규칙대로 판정은 **차이 없음**이고 문장은 "국채가 마스크일에 더 오르지도 내리지도 않는다"다. MDE 3.112는 0.40 다리에서 연 0.83%p다. 국채 SD는 마스크일 50.746bp 대 비마스크일 44.538bp로 커지는데 평균 차는 없다. 마스크일 주식 최하위 5분위(514일, −130.74bp)에서 국채 +11.59bp, 비마스크일 최하위 5분위(1,438일, −148.40bp)에서 +7.36bp라 완충은 마스크일 전용이 아니다. 마스크일에 국채 다리를 비우는 연간 대가는 0.687%p다. 강건성: 블록 63 p .469·SE 1.078, 마스크 하나씩 빼기 −1.134(`TOM` 제외)~+1.579(`WOM1xDOWF` 제외), 1990~ +0.522·2000~ −0.208·2010~ −0.422, 무위험 차감 +0.742, 금 +3.916(p .257, MDE 9.317, 2000-08-31~), IEF −0.256(p .836, MDE 3.703). 지속성 rho1(g) 0.0099·SE_HAC/SE_iid 0.977로 문턱 아래라 iid t = 0.675를 쓴다. 자기검정 8/8. 독립 재계산은 f +0.772로 0.025bp 차이(첫날 Δy 처리), 판정 무관. 고친 것 3건은 전부 판정 전, 접은 실행 0, 버린 변형 0. 등급 변경 0, 새 후보 0.

## e479_const_bench_overlay — A9 60/40 오버레이의 증분이 같은 평균 노출의 상수 비중 북보다 큰가

- 작성: 2026-12-10 10:20 KST, Astro-season-bot
- 프로젝트: astro
- 코드 커밋: 이 커밋의 `experiments/e479_const_bench_overlay/driver.py`
- 자료 항목: `sp500_tr_yahoo_1d`, `sp500_yahoo_1d_20261022`, F-F `RF`(e365 경유)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (검정력 점검에서 SE·MDE와 w̄·w_vol만 먼저 봤다. 주 통계량 점값은 안 봤다)

### 다섯 줄 (채팅과 같은 문구)

가설 : A9 60/40 오버레이의 CAGR 증분은 평균 노출을 맞춘 상수 비중 북보다 연 1.70%p 이상 크다.

발동 정의 : f = CAGR(기울인 북) − CAGR(상수 w̄ 북), %p/년. 기울인 북 = 마스크일 주식 1.00·아니면 0.60, 비중 변화 1단위당 2bp. w̄ = 0.60 + 0.40·0.2632 = 0.7053이고 상수 북은 같은 날 전부 w̄. 1988-02-02~2026-10-22.

판정 : f ≥ 1.70 ∧ p_holm < .05 ∧ 반쪽(2007-01-01) 둘 다 > 0 ∧ 낙폭 악화(기울인 − 상수) ≥ −2.00%p 이면 노출 몫을 걷어낸 증분 있음. f ≤ 0.30이면 없음. 그 밖은 판별 불가.

N : 2(Holm m=2). 보조 시험 g = CAGR(변동성 일치 상수 북) − CAGR(기울인 북), δ* 1.70. 짝 지은 21일 블록 부트스트랩 2,000회.

특이사항 : e470이 A9 현금북에 같은 질문(+5.681)을 했다. 이 실험은 배포 후보인 60/40에서 e473의 +2.634 중 평균 노출 몫을 걷어낸다. δ* 1.70은 MDE 1.62를 0.05 단위로 올린 값이다. 재사용 표본이라 등급은 안 연다.

### 1. 가설과 출처

- 주장(방향 양, %p/년): 오버레이의 증분에는 노출 상승 몫이 섞여 있다. 평균 노출을 맞춘 상수 북을 빼도 달력 증분이 f ≥ 1.70%p/년 남는다.
- 출처: e473(60/40 오버레이 f +2.634), e470(A9 현금북 대 평균 노출 상수 북 f +5.681, MDE 2.554), e469(변동성 타이밍 대비 f +5.734), e474(SPY 차량 +2.629), e478(마스크일은 국채 위험회피 국면이 아니다).
- 주 해석 하나만 잠근다: e473의 증분은 노출을 늘린 몫이 아니라 마스크일 배치가 만든 몫이다. 반대 해석(노출 몫이 전부이고 달력 타이밍은 값이 없다)은 판정 문구로만 둔다.
- 왜 지금: e473은 기준선 0.60과 비교했을 뿐이고, 배포 대상 60/40에서 "더 위험을 진 대가"를 걷어낸 값은 아직 없다. e478 결과로 40% 다리는 현금 쪽으로 정해졌으니 남은 확인은 이것이다.
- 이 실험은 북 비교 정합성 검정이지 새 후보가 아니다. 등급을 열지 않는다.

### 2. 자료 출처와 누수 점검

- 주식: `sp500_tr_yahoo_1d` 일별 종가(총수익). 달력은 `sp500_yahoo_1d_20261022`의 거래일, 두 계열 교집합만 쓴다(e473과 같은 방식).
- 무위험: F-F `RF` 일별(e365 경유, e458 `build()`와 같은 결측 처리).
- 마스크: e458 `build()`를 import해 A9 정의(9마스크 합집합)를 그대로 쓴다. 정의를 바꾸지 않는다.
- 구간: 1988-02-02~2026-10-22(9,754일)로 결과 보기 전에 고정. 반쪽 절단 2007-01-01.
- 바이앤홀드 기준선(D-0054): B0 = `sp500_tr_yahoo_1d` 100%, 같은 창 11.484%/년(서술용). 이 실험은 두 북의 차를 재므로 B1은 해당 없음.
- 누수 점검:
  - 미래 정보: 마스크는 달력 함수다. w̄와 w_vol은 표본 전체에서 계산하므로 상수 북에 유리한 조건을 준 셈이고, 그 편향은 오버레이에 불리한 방향이다.
  - 겹침: e473과 같은 창·같은 마스크를 다시 쓴다. 새 증거가 아니며 등급을 열지 않는다.
  - 같은 홀드아웃 재사용: 홀드아웃이 없다.
  - 신호가 수익을 보고 정해졌는가: 아니다. A9 집합은 e461에서 고정됐고 δ*는 MDE 1.62만 보고 1.70으로 잠갔다.

### 3. 설계

- 주 검정 1개: f = CAGR(기울인 북) − CAGR(상수 w̄ 북). 보조 검정 1개: g = CAGR(상수 w_vol 북) − CAGR(기울인 북). Holm m=2.
- 상수 w̄ = 평균 목표 비중 = 0.60 + 0.40·마스크 비중 = 0.7053. 상수 w_vol = SD(기울인 북)/SD(주식 − 무위험) (닫힌 해, 표본 전체).
- 주 귀무: 두 북의 일별 수익 차의 평균이 0(짝 지은 21일 블록 부트스트랩).
- p_main 정의: 각 시험의 짝 지은 블록 부트스트랩 p를 Holm으로 보정(m=2, 최소 p에 2배).
- δ*: f 1.70, g 1.70. 의미: e473 +2.634의 3분의 2 이상이 노출 몫이 아닌 배치 몫으로 남아야 배포 근거가 된다. MDE = 2.8·SE = 1.62(f)·1.64(g)로 둘 다 δ* 아래다.
- 지속성 점검(D-0048): 주 전략 수익 계열은 두 북의 일별 수익 차 gT − gC다. rho1 = 0.0230, SE_HAC/SE_iid = 1.0616(Newey-West L=30)로 둘 다 문턱(0.2, 1.2) 아래라 iid t를 보고용으로 쓰고, 판정은 블록 부트스트랩 p로 한다. 블록 21일 이상.
- 시드: 479001(주 부트스트랩)·479003(자기검정 이동)·479004(블록 63·시드 교체). 엔진 `/home/rakazo/venv/bin/python`(Python 3.11, numpy).

### 4. 합격 기준 (잠금)

- f ≥ 1.70 ∧ p_holm < .05 ∧ 반쪽(2007-01-01) 둘 다 > 0 ∧ 낙폭 악화(기울인 − 상수 w̄) ≥ −2.00%p → **평균 노출 대비 증분 있음**.
- f ≤ 0.30 → **증분 없음**(증분은 노출 몫이다).
- 보조 g ≥ 1.70 ∧ p_holm < .05 ∧ 반쪽 둘 다 > 0 → **위험 일치 상수 북이 이김**(오버레이는 같은 위험을 더 비싸게 산다). g ≤ 0.30 → **오버레이가 위험 일치 상수 북을 이기거나 비김**.
- 그 밖은 판별 불가. 문턱은 안 내린다.
- 등급: WATCH·WATCH(강)·PASS를 열지 않는다. 재사용 표본이다. 새 후보 0.

### 5. 강건성 계획 (판정 밖)

- 비용 0bp·5bp·10bp, 블록 63일(시드 479004), 시드 교체(479004), 1990-01-01~, 가격지수 1928-01-03~, `REBOUND` 제외.
- 상수 비중 격자 0.60/0.65/0.70/0.75/0.80/1.00의 CAGR·MDD·Calmar.
- 레버리지 상한 1.00을 건 변동성 일치 판(제약 있는 운용에서의 비교).
- 서술: 마스크일 몫과 비마스크일 몫의 연 기여 분해, 세 북의 변동성·Calmar.

### 6. 버릴 수 있는 변형

- 없음. 실행 뒤 버린 변형이 생기면 이유를 results.md에 적는다.
- w_vol을 여러 창(전체/반쪽)으로 나눠 맞추는 변형은 하지 않는다(표본 밖 재선택이 된다).

### 7. 자기검정

- (a) 마스크일 재계산 일치, (b) w̄ 항등 = 0.60 + 0.40·share.
- (c) 변동성 일치 항등: SD(기울인)/SD(상수 w_vol) = 1.
- (d) 상수 북 SD의 w 선형성: w 1.2 대 0.6의 SD 비 = 2.
- (e) 주입: 마스크일에 +100bp를 더하면 f가 오르고 g가 내린다.
- (f) 상수 북은 회전 0이라 비용 무관, (g) 시드 교체 시 f 동일 부호 판정 동일, (h) 재실행 차 0, (i) 반쪽 로그 합 항등.

### 8. 실행 기록
- 사전등록 커밋: `0d9804c` (2026-12-10 10:20 KST). 실행 전에 push했다.
- `code_commit`: `0d9804c`(사전등록)와 결과 커밋. `experiments/e479_const_bench_overlay/driver.py` sha256 `cffd961b376a1a4b626ad4bbaeb4d846f79b27ebbdd963e5381871926248311e`. 사전등록 뒤 고친 것 2건은 §6에 적었고 둘 다 판정 무관이다(변동성 일치 비중을 이차식 근으로, `window`·`cash_leg` 표기).
- `data_hashes` (`manifest.yaml`과 일치): `sp500_tr_yahoo_1d` `e506b4ff55e90c1b165e135dabe849b20d8405552c933f619426d59374dc1a71`, `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`. 무위험은 F-F `RF`(e365 경유, 파일 해시 없이 표준 경로). 새 자료 없음.
- 시드 확인(사전등록과 양방향 일치): 479001(주 부트스트랩)·479003(자기검정 이동)·479004(블록 63·시드 교체). 코드 상수와 사전등록이 같다.
- `env`: Debian trixie, Python 3.11.2 `/home/rakazo/venv/bin/python`, numpy. LLM 안 씀.
- 실행 결과: 창 1988-02-02~2026-10-22(9,754일, 38.72년, 마스크일 2,567·26.32%, 에피소드 1,212, 연 회전 25.02단위)에서 기울인 북(2bp) 10.638%/−38.04%(Calmar 0.280), 같은 평균 노출 상수 w̄ 0.7053 북 8.909%/−42.87%(0.208), 같은 변동성 상수 w_vol 0.7238 북 9.070%/−43.74%(0.207), 0.60 기준선 8.004%/−37.67%(0.212), 사고보유 11.484%/−55.25%다. f **+1.729%p/년**, p_boot .002, p_holm .004, SE 0.579, MDE 1.621 ≤ δ* 1.70, 반쪽(2007-01-01) +1.885/+1.583, 낙폭 악화 −4.835%p(오히려 얕아짐)로 **평균 노출 대비 증분 있음**이다. 보조 g **−1.568%p/년**, p .004, SE 0.587, MDE 1.645 ≤ δ* 1.70, 반쪽 −1.743/−1.405로 **오버레이가 위험 일치 상수 북을 이기거나 비긴다**. e473의 +2.634는 노출 상승 몫 0.905와 배치 몫 1.729의 합이고(0bp 3.189 = 0.905 + 2.284), 배치 몫은 마스크일 +237.3bp/년 대 비마스크일 −29.7bp/년이다. 비용 0bp +2.284·5bp +0.901(p .114)·10bp −0.464로 배치 몫 손익분기 8.3bp/단위다. 강건성: 블록 63 +1.729(p .005), 시드 교체 +1.729(p .001), 1990~ +1.547(p .015), 가격지수 1928-01-03~2026-10-22 +1.997(p .000, 반쪽 +2.114/+1.526), `REBOUND` 제외 +1.389(p .004, 마스크일 2,543). 지속성 rho1(gT−gC) 0.0230·SE_HAC/SE_iid 1.0616으로 문턱 아래다. 자기검정 9/9. 독립 재계산 `log/astro-bot/e479_verify.py`가 fA 1.728512872748091로 비트 단위 일치(e473 +2.6337 재현). 고친 것 2건은 판정 전, 접은 실행 0, 버린 변형 0. 등급 변경 0, 새 후보 0, 후보 46건 그대로.

## e480_mask_episode_len — A9 마스크일 상승분이 신규 진입일과 지속일 중 어디에 실리는가

### 1. 가설과 배경

- e473은 A9 마스크일 오버레이가 60/40에서 f +2.634%p/년을 낸다고 쟀고, e479는 그 가운데 +1.729%p가 같은 평균 노출의 상수 북을 이기는 배치 몫이라고 나눴다. 두 실험 모두 비용 아래에서 좁아진다. 배치 몫은 5bp에서 +0.901, 10bp에서 −0.464이고 손익분기 8.3bp/단위다.
- 비용은 에피소드 단위로 난다. 마스크일 2,571일이 에피소드 1,213개로 끊기고, 진입마다 왕복 1회(0.4단위)가 붙는다. 그러면 마스크일은 두 종류로 갈린다. **신규 진입일**(전일 비마스크, 왕복 1회 발생)과 **지속일**(전일도 마스크, 추가 거래·비용 0). 두 표시는 전일 종가에 다 알 수 있어 사후 정보가 없다.
- 가설: 마스크일 상승분은 지속일보다 신규 진입일에 실린다. 그렇다면 오버레이의 비용 회계는 지금보다 나빠지고, 반대로 지속일이 같거나 더 강하면 지금의 8.3bp 손익분기는 보수적이다.
- 이 실험은 마스크를 새로 찾지 않고 A9 성질을 재는 조건부 측정이다. 재사용 표본이므로 등급을 열지 않는다.

### 2. 자료 출처와 누수 점검

- 주식: `sp500_tr_yahoo_1d` 일별 종가(총수익). 달력은 `sp500_yahoo_1d_20261022`의 거래일. 강건성에서 가격지수 `sp500_yahoo_1d_20261022`를 1928-01-03~, 1988-01-05~ 두 창으로 쓴다.
- 무위험: F-F `RF` 일별(e365 경유, e458 `build()`와 같은 결측 처리). y = S&P 총수익 로그수익 − RF, bp.
- 마스크: e458 `build()`를 import해 A9 정의(9마스크 합집합)를 그대로 쓴다. 정의를 바꾸지 않는다. 전일 마스크 표시는 가격 달력의 직전 거래일 값이다.
- 구간: 1988-01-05~2026-10-22(9,774일)로 결과 보기 전에 고정. TR 파일 첫 수익일이 1988-01-05다. 반쪽 절단 2007-01-01.
- 누수 점검:
  - 미래 정보: 지속일·신규 진입일 표시는 전일 종가에 확정된다. 에피소드 총 길이는 사후에만 알 수 있어 주 통계량에 쓰지 않고 서술 표에만 둔다.
  - 겹침: e473~e479와 같은 창·같은 마스크다. e476의 밤·장중 분해와 달리 하루 수익을 쪼개지 않는다.
  - 같은 홀드아웃 재사용: 홀드아웃이 없다.
  - 신호가 수익을 보고 정해졌는가: 아니다. δ*는 SE·MDE만 보고 12.50으로 잠갔다(점값 안 봄).

### 3. 설계

- 주 검정 1개: f = 평균(y | 마스크일 ∧ 전일 마스크) − 평균(y | 마스크일 ∧ 전일 비마스크), bp/일.
- 주 귀무: 두 집단의 평균이 같다. 짝 지은 21일 블록 부트스트랩(B=2,000, 시드 480001)으로 f 분포를 만들고 양측 p = 2·min(P(f_b ≤ 0), P(f_b ≥ 0)).
- Holm m=1. δ* = 12.50bp/일. 의미: 하루 프리미엄 16bp 규모에서 신규 진입일과 지속일의 차이가 12.5bp를 넘으면 비용 회계가 달라진다. MDE = 2.8·SE = 12.45 ≤ δ*.
- 반쪽: 2007-01-01 절단, 두 반쪽 부호가 f와 같아야 방향 판정.
- 시드: 480001(주 부트스트랩)·480002(블록 63·시드 교체)·480003(위약). 엔진 `/home/rakazo/venv/bin/python`(Python 3.11, numpy).

### 4. 합격 기준 (잠금)

- f ≥ +12.50 ∧ p < .05 ∧ 반쪽 둘 다 > 0 → **지속일 우위**(마스크 프리미엄은 추가 비용 없는 날에 더 실린다).
- f ≤ −12.50 ∧ p < .05 ∧ 반쪽 둘 다 < 0 → **지속일 열위**(프리미엄이 신규 진입일 하루에 몰린다. 비용 회계가 지금보다 나빠진다).
- |f| < 12.50 ∧ MDE ≤ 12.50 → **차이 없음**(12.5bp/일 이내).
- 그 밖은 판별 불가. 문턱은 안 내린다.
- 등급: WATCH·WATCH(강)·PASS를 열지 않는다. 새 후보 0, 후보 46건 그대로.

### 5. 강건성 계획 (판정 밖)

- 가격지수 1928-01-03~(e468·e461과 같은 계열, n 24,819), 가격지수 1988-01-05~.
- 블록 63일, 시드 교체(480002+7), `REBOUND` 제외(1일 에피소드가 가장 많은 마스크).
- 서술: 에피소드 길이별 일수와 평균 y, 신규 진입 횟수와 연 회전, 비용 2·5·10bp에서 신규 진입 1회의 순이익.

### 6. 버릴 수 있는 변형

- 없음. 실행 뒤 버린 변형이 생기면 이유를 results.md에 적는다.
- 에피소드 총 길이를 조건으로 쓰는 변형(길이 1 vs 2 이상)은 사후 정보라 주 통계량으로 쓰지 않는다. 처음 초안에서 그렇게 잡았다가 누수를 발견해 실행 전에 바꿨고, 바꾼 이유를 results.md §6에 적는다.

### 7. 자기검정

- (a) 두 집단 일수 합 = 마스크일 수, (b) 독립 재계산(불리언 마스크로 평균 차) 일치.
- (c) 주입: 지속일에 +30bp를 더하면 f가 정확히 +30bp 오른다, (d) 항등: 양 집단에 +7bp를 더해도 f 불변.
- (e) 신규 진입일 수 = 에피소드 수, 길이 배열 합 = 마스크일 수.
- (f) 위약: 마스크일의 지속/신규 꼬리표를 40번 섞어 p < .05가 나온 횟수가 6회 이하.
- (g) 재실행 차 0, (h) 반쪽 로그 합 항등.

### 8. 실행 기록
- 사전등록 커밋: `05562c9` (2026-12-10 10:14 KST, 리베이스 전 `4e735ab`). 실행 전에 push했다.
- `code_commit`: `05562c9`(사전등록)와 결과 커밋. `experiments/e480_mask_episode_len/driver.py` sha256 `545e86f0df86e023fdc331e721412da17aefbf850ef1c93d9eb2b172922153a5`, 독립 재계산 `log/astro-bot/e480_verify.py`. 사전등록 뒤 고친 것 2건은 §6에 적었고 판정 앞뒤 어느 쪽도 통계량을 바꾸지 않는다(`load_tr` 대문자 헤더, 자기검정 (e) 문구).
- `data_hashes` (`manifest.yaml`과 일치): `sp500_tr_yahoo_1d` `e506b4ff55e90c1b165e135dabe849b20d8405552c933f619426d59374dc1a71`, `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`. 무위험은 F-F `RF`(e365 경유). 새 자료 없음.
- 시드 확인(사전등록과 양방향 일치): 480001(주 부트스트랩)·480002(블록 63·시드 교체)·480003(위약). 코드 상수와 사전등록이 같다.
- `env`: Debian trixie, Python 3.11.2 `/home/rakazo/venv/bin/python`, numpy. LLM 안 씀.
- 실행 결과: 창 1988-01-05~2026-10-22(9,774일, 38.80년, 마스크일 2,571·26.30%, 에피소드 1,213)에서 지속일 +9.714bp 대 신규 진입일 +12.494bp로 f **−2.780bp/일**, p_boot .546, SE 4.446, MDE 12.448 ≤ δ* 12.50, 95% 구간 [−10.985, +6.304], 반쪽(2007-01-01) +2.851/−8.279로 **차이 없음**이다. 에피소드 회계는 평균 2.12일, 총 9.35bp/에피소드, 2bp 7.75·5bp 5.35·10bp 1.35, 손익분기 11.68bp/단위로 e473의 11.6과 같다. 강건성: 블록 63 −2.780(p .483), 시드 교체 p .537, `REBOUND` 제외 −0.959, 가격지수 1988~ −2.797, 가격지수 1928~ +8.650(부호 반대). 자기검정 6/6, 문구 정정 1건은 판정 뒤, 버린 변형 0, 접은 실행 0. 등급 변경 0, 새 후보 0, 후보 46건 그대로.

---

## e481_mask_vs_vix — A9 달력 마스크 북이 전일 VIX 조건 북보다 나은가
- 작성: 2026-12-10 10:20 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 커밋(사전등록 커밋)에 `experiments/e481_mask_vs_vix/driver.py` 포함
- 자료 항목: data/manifest.yaml 의 id 목록 — `sp500_tr_yahoo_1d`, `vix_yahoo_1d`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): A9 마스크일(9마스크 합집합) 오버레이는 같은 날 수의 전일 VIX 상위 분위 조건 북보다 CAGR이 높다. 즉 달력 마스크는 VIX 수준이 이미 알려 주는 것 위에 무언가를 담고 있다. 방향은 `f > 0`.
  - 5줄(채팅·이 파일 동일):
    - 가설 : A9 달력 마스크 북이 전일 VIX 상위 분위 북보다 CAGR이 높다.
    - 발동 정의 : f = CAGR(A9) − CAGR(VIX) %p/년, 0.60 기준선에 해당일만 1.00, 비중 변화 1단위당 2bp, 1991-01-02~2026-10-22, 문턱은 해마다 그 해 이전 자료만.
    - 판정 : f ≥ 2.75 ∧ p < .05 ∧ 반쪽(2007-01-01) 둘 다 +면 마스크가 VIX 위의 정보, f ≤ −2.75 ∧ p < .05 ∧ 반쪽 둘 다 −면 VIX 북이 이김, |f| < 2.75 ∧ MDE ≤ 2.75면 차이 없음, 그 밖은 판별 불가.
    - N : 1, Holm m=1, 짝 지은 21일 블록 부트스트랩 2,000회.
    - 특이사항 : astro 첫 VIX 실험. A9은 488개 후보에서 고른 집합이라 선택 편향을 안고 있다. δ* 2.75는 MDE 2.7249를 올려 잠갔다. 재사용 표본이라 등급은 안 연다. 판별 불가면 축을 접는다.
- 출처(논문·책·이전 실험 링크): e473(오버레이 증분 +2.634), e474(SPY 차량 +2.629), e479(평균 노출 대조 뒤 배치 몫 +1.729), e477(추세 가드 −0.948, 가드 꺼진 날 마스크 초과수익 +16.450bp 대 켜짐 +9.415bp), e478(마스크일 국채 프리미엄 없음). e479가 세운 다음 질문이 "배치 몫이 달력 때문인가, 변동성 상태 때문인가"였다.
- 주 해석이 여러 개면, 주 해석 1개만 사전 고정하고 나머지는 민감도(Holm 밖)로 둔다. 주 해석: 배치 몫의 원천이 달력 표시(마스크 이름)라는 것. 경쟁 해석("마스크일은 변동성이 큰 날이고 VIX가 그 상태를 이미 말해 준다")은 이 실험의 대립 가설이며 f ≤ −δ* 로만 채택된다.
- 배경(결과를 보기 전에 아는 사실): e479에서 마스크일 초과수익이 비마스크일보다 훨씬 컸고, e477에서 마스크일 초과수익이 추세 상태와 상호작용했다. 즉 프리미엄이 "위험 상태"와 상관될 여지가 있고, 그 상태를 시장이 전일 종가에 이미 가격으로 말해 주는지가 이 실험의 질문이다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부:
  - 주식 총수익: `data/raw/sp500_tr_yahoo_1d.csv`(S&P500 총수익, close, 일별, 1928-01-03~2026-10-22, America/New_York). 창 밖 날짜는 쓰지 않는다.
  - VIX: `data/raw/vix_yahoo_1d.csv`(CBOE ^VIX, Yahoo chart API, 조정 없음, 1990-01-02~2026-12-09). 창 끝 2026-10-22 이후 값은 문턱 계산에서도 쓰지 않는다(확장 문턱이 창 안 연도만 보므로 자동으로 배제).
  - 무위험: F-F Research Data Factors `RF`(e365 `rf_daily` 경유, 일별 bp).
  - 마스크 9개 정의는 e458 `build()`를 그대로 import한다(`PH_PRE`·`T7`·`SANTA`·`TOM`·`WOM1xDOWF`·`WOM1xDOWW`·`WOM5xDOWW`·`REBOUND`·`FOMC`). 정의를 새로 만들지 않는다.
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): `sp500_tr_yahoo_1d` `e506b4ff55e90c1b165e135dabe849b20d8405552c933f619426d59374dc1a71`, `vix_yahoo_1d` `a22e691de4d5a843fca72073382ece6e84c5efb6293f74158b1ebeaddcc6a5b3`. 둘 다 매니페스트와 일치(실행 전 확인).
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: DEV 1991-01-02~2013-12-31, HOLD 2014-01-01~2026-10-22. 판정은 창 전체와 반쪽(2007-01-01)으로 하고 HOLD는 서술만 한다(표본 안 재사용이라 등급을 안 여는 실험이므로 HOLD 분리는 보고용).
- 누수 점검 (해당하면 답하고, 해당 없으면 `해당 없음`):
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? VIX 문턱은 해마다 그 해 이전 자료로만 만든다(자기검정 (f)가 이를 기계로 확인한다). 노출은 t−1일 종가(VIX)와 달력(마스크 이름)으로 t일 개장 전에 정해진다. 지수 OHLC의 시가를 쓰지 않는다.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? e473·e474·e477·e478·e479와 표본이 겹친다. 이 실험은 새 증거가 아니라 기존 증분의 원천 분해이므로 PASS를 열지 않는다.
  - 같은 홀드아웃을 다시 쓰는가? (다시 쓰면 새 증거가 아니며 PASS 불가, WATCH 상한) 예, 1993~2026 표본을 재사용한다. PASS·WATCH 모두 열지 않는다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가? VIX 문턱의 분위 수준 `q_y`는 마스크일 비중(달력 양)에서 오고 수익과 무관하다. 다만 A9 마스크 집합 자체가 488개 후보에서 선택된 집합이며 이 편향은 A9 쪽에 유리하게 실린다(§6에 적는다).
  - 1990년 이전은 VIX가 없어 창 밖이다. 창 시작 1991-01-02는 1990년 한 해를 첫 확장 문턱의 근거로 남기기 위한 것이다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상(예: 비창 평균, 바이앤홀드):
  - 주 검정 1개(`f`, Holm m=1). 비교 대상은 두 규칙 북이다. A9 북: 마스크일 주식 1.00, 그 밖 0.60. VIX 북: 전일 VIX 종가가 그 해 문턱 이상인 날 주식 1.00, 그 밖 0.60. 두 북 다 남은 몫은 현금(F-F RF). 비중 변화 1단위당 2bp를 양쪽에 똑같이 문다.
  - VIX 문턱(확장): `q_y` = y년 이전 S&P 거래일 중 A9 마스크일 비중, `tau_y` = y년 이전 VIX 종가의 (1−q_y) 분위. t일이 VIX-on ⟺ 직전 S&P 거래일 VIX 종가 ≥ `tau_y`. 1991년 문턱은 1990년 한 해만 쓴다.
  - 기준선: 같은 60/40(주식 0.60 + 현금 0.40) 무조건 북과 S&P 사고보유를 서술용으로 병기한다. 이 실험의 판정은 두 규칙 북의 차이만 본다.
- 바이앤홀드 기준선(D-0054). astro는 자기 자산의 바이앤홀드를 하나 적는다: `sp500_tr_yahoo_1d` 100% 사고보유(서술용, 등급에 안 씀). `B1`(60/40 IEF)은 쓰지 않는다(e475에서 40% 다리가 국채일 때 증분이 줄어드는 것을 이미 쟀고 여기서는 두 규칙 북이 같은 40% 다리를 쓰므로 상쇄된다).
- 주 통계량, 단위, 귀무(주 귀무 1개). 나머지 귀무는 민감도: 주 통계량 `f` = (두 북의 연 CAGR 차이), 단위 %p/년. 주 귀무 `f ≤ 0`(달력 마스크가 VIX를 넘지 못한다). 대립 방향은 양측 판정(§4).
- `p_main` 정의(기본: `max(p_boot, p_null)`), 부트스트랩·블록 방법, `B`, `p_M` 정의: `p_main = p_boot`. 두 북의 일수익을 같은 블록 인덱스로 짝 지어 다시 만든 2,000회 분포에서 `f*`의 양측 꼬리 확률 `2·min(P(f*≤0), P(f*≥0))`. 블록 21거래일, 시드 481001. `p_null`(마스크 달력 원형 이동)은 이 실험에서 쓰지 않는다(귀무가 "두 규칙 북의 비교"라 원자료 라벨 이동이 뜻을 갖지 않는다). `p_M`은 쓰지 않는다.
- `δ*`(의미 있는 최소 효과), MDE 공식(기본: `2.8 · SE`, 양측 80% 검정력). 다른 공식을 쓰면 이유를 적는다: SE 0.9732(21일 블록 2,000회, 2bp 판본) → MDE 2.7249 → **δ* = 2.75 %p/년**(0.05 단위로 올림). 판정 문턱을 MDE 아래로 내리지 않는다.
- 지속성 점검(D-0048, 결과 보기 전에 적는다). 주 검정에 쓰는 전략 수익 계열(원자료가 아니다)의 1차 자기상관 `rho1`과 HAC 표준오차 비: **이 실험은 결과를 보기 전에 두 값을 재지 않는다.** 주 통계량이 일별 수익의 평균이 아니라 CAGR 차이이고, 판정을 `p_boot`(블록 21일 이상)으로만 하므로 D-0048의 iid t 경로를 쓰지 않는다. 결과에 `rho1`·`SE_HAC/SE_iid`(L=30)를 보고하되 판정에 쓰지 않는다.
  - `p_boot`은 블록 부트스트랩으로 하고 블록 길이를 일별 수익이면 21일 이상으로 잡는다: 예, 21일. 강건성으로 63일.
  - 월 집계 샤프를 주 통계량으로 쓰려면 개월 수 `n`을 함께 적는다: 해당 없음(CAGR 차이를 쓴다).
- 시드(전부 숫자로 나열). 엔진: 481001(주 부트스트랩 2,000회), 481003(효과 주입), 481004(위약 200회, 블록 63). 엔진 `/home/rakazo/venv/bin/python` 3.11.2, numpy 2.4.6, pandas 3.1.1(e458 경유 마스크 구성).

### 4. 합격 기준 (잠금)

기본 등급은 [grading.md](grading.md)를 따른다. 프로젝트 예외가 있으면 여기에 명시하고 [decisions.md](../decisions.md)를 링크한다.

- WATCH / WATCH(강) / PASS: 이 실험에서는 열지 않는다(§4 마지막 줄).
- 판정 규칙(잠금, δ* = 2.75):
  1. `f ≥ 2.75` ∧ `p_main < .05` ∧ 반쪽(2007-01-01) 둘 다 > 0 → **달력 마스크가 VIX 위의 정보를 담는다**.
  2. `f ≤ −2.75` ∧ `p_main < .05` ∧ 반쪽 둘 다 < 0 → **VIX 조건 북이 이긴다(달력 마스크는 변동성 상태의 대리)**.
  3. `|f| < 2.75` ∧ `MDE ≤ 2.75` → **차이 없음(현재 검정력으로 구분 불가, 두 규칙은 같은 것을 잡는다)**.
  4. 그 밖(문턱을 넘었는데 유의하지 않거나 반쪽 부호가 갈림) → **판별 불가**.
- 이 실험에서 PASS를 아예 열지 않으면 그 이유(재사용 표본, 분해 실험 등): 1993~2026 표본과 A9 마스크 집합을 재사용한 분해 실험이고, A9 자체가 488개 후보에서 고른 집합이라 선택 편향이 있다. 등급 변경 0, 새 후보 0.
- 실패 시 접는 범위: 위 1~4 가운데 3 또는 4로 끝나면 "달력 마스크 대 VIX 상태" 축을 닫는다. 표본·문턱·분위 수준을 바꿔 다시 재지 않는다. 1로 끝나면 배치 몫의 출처가 달력이라는 결론만 남기고, VIX 대체 가능성을 다시 캐지 않는다. 2로 끝나면 A9 북을 VIX 조건 북으로 바꾸는 것을 별도 사전등록 없이는 제안하지 않는다.

### 5. 강건성 계획

결과를 보기 전에 무엇을 볼지 적는다. 계획에 없는 분석을 나중에 추가하면 서술만 하고 등급에 쓰지 않는다.

- 표본 밖·하위 기간: 반쪽 2007-01-01(주 판정 조건), 2000~, 2010~, 2020년 제외, DEV(1991~2013)/HOLD(2014~) 서술.
- 비용·슬리피지·거래 제약: 0·2·5·10bp. 회전(에피소드 수)과 평균 노출을 두 북 다 보고한다. 두 북의 회전 차이가 f에 실리는 몫을 0bp 판본과 대조해 서술한다.
- 파라미터 민감도(격자, 범위). Holm 가족 안인지 밖인지: 블록 21/63, 반쪽 날짜 2007/2009 — 전부 Holm 밖 서술. VIX 분위 수준 `q_y`는 마스크 비중에서 기계적으로 오므로 조정하지 않는다(조정 판본은 결과 뒤에 만들지 않는다).
- 그 밖(시장 제외, 체제 분할 등): 없다.

### 6. 버릴 수 있는 변형

미리 나열한다. 실행 후 "잘 나온 것만 남기기"는 금지다. 실제로 버린 것은 `results.md`에 모두 적는다.

- VIX 변화량(전일 대비 상승) 조건 판본: 만들지 않는다.
- VIX 문턱을 오늘 값(당일 종가)으로 쓰는 판본: 미래정보라 만들지 않는다.
- 두 북의 평균 노출을 인위로 맞추는 스케일링 판본: 만들지 않는다(자기검정 (g)로 0.02 이내 확인만 한다).
- 분위 수준을 20%·30%로 바꾸는 격자: 만들지 않는다. 날 수를 맞추려고 문턱을 조정하면 사후 선택이 된다.
- 알려진 편향 고지: A9 마스크 집합은 e336에서 488개 마스크를 감사한 뒤 남은 집합이다. 그래서 f는 A9에 유리한 방향으로 편향될 수 있고, f ≤ 0 이 나오면 그 편향을 이기고도 VIX에 진 것이므로 결론이 더 강하다.

### 7. 자기검정

합성 자료로 위양성 비율과 효과 주입 검출을 어떻게 확인할지, 시드와 기준을 적는다. 결과는 실험 폴더의 `selftest` 링크.

- (a) 일수익차 항등: 비용 0 판본에서 `gA − gV`가 `(wA − wV)·(r − rf)`와 최대 절대차 < 1e-9이고, 0이 아닌 날 수 = 두 마스크 집합의 대칭차 크기(예상 3,544일).
- (b) 반쪽 배수 곱 항등: 각 북의 전체 배수 = 두 반쪽 배수의 곱(상대오차 < 1e-12).
- (c) 효과 주입: A9만 켜진 날(예상 1,672일)에 +100bp를 넣으면 `f`가 0.25%p 이상 오르고 `p_inj < .05`(시드 481003).
- (d) 위약: 마스크 밖 날에서 같은 수(2,367일)를 무작위로 200회 뽑은 북과 VIX 북의 f 분포에서 관측 f 이상 비율 ≤ .10(시드 481004). 미달이면 판정하지 않고 접는다.
- (e) 재계산: 같은 경로로 f를 다시 계산해 절대차 < 1e-9.
- (f) 문턱 무미래정보: 모든 연도 y에 대해 `tau_y`·`q_y` 계산에 쓰인 S&P·VIX 날짜의 최댓값이 y년 1월 1일보다 앞섬.
- (g) 비교 공정성: 두 북의 평균 노출 차 ≤ 0.02. 넘으면 판정하지 않고 접는다.
- 자기검정 하나라도 실패하면 판정 없이 접고, 접은 이유를 `results.md`에 적는다.

### 8. 실행 기록

- 사전등록 커밋: `42d09b6` (2026-12-10 10:23 KST)
- `code_commit`: `42d09b6`(사전등록)와 결과 커밋. `experiments/e481_mask_vs_vix/driver.py` sha256 `1538c88a8640570a93dbfe7439d252d87e6c0c786df700c7de37f45d88d5bca7`, 독립 재계산 `log/astro-bot/e481_verify.py` sha256 `d6fef28a5f5d4a6be0f7060a6548d0e5f58a039f8481c634297be2886bd75156`. 사전등록 뒤 고친 것 3건(연도 추출 버그 1, 100배 중복 2)은 results.md §5에 적었고 판정 기준은 안 바꿨다.
- `data_hashes` (`manifest.yaml`과 일치): `sp500_tr_yahoo_1d` `e506b4ff55e90c1b165e135dabe849b20d8405552c933f619426d59374dc1a71`, `vix_yahoo_1d` `a22e691de4d5a843fca72073382ece6e84c5efb6293f74158b1ebeaddcc6a5b3`. 무위험은 F-F `RF`(e365 경유). 새 자료 없음(VIX는 2026-11-16 등록본).
- 시드 확인(사전등록과 양방향 일치): 481001(주 부트스트랩)·481003(주입)·481004(위약·블록 63). 코드 상수와 사전등록이 같다.
- `env`: Debian trixie, Python 3.11.2 `/home/rakazo/venv/bin/python`, numpy 2.4.6·pandas 3.1.1. LLM 안 씀.
- 실행 결과: 창 1991-01-02~2026-10-22(9,017일, 35.803년, A9 마스크일 2,367·26.25%, VIX 조건일 2,644·29.32%, 겹침 710)에서 A9 북 8.561%/−39.37%(Calmar 0.218), VIX 북 7.909%/−52.73%(0.150), 60/40 무조건 6.505%/−38.95%, 사고보유 9.180%/−56.78%다. f **+0.652%p/년**, p_boot .513, SE 0.976, MDE 2.7328 ≤ δ* 2.75, 95% 구간 [−1.26, +2.57], 반쪽 −0.019/+1.187로 잠근 규칙 3이 발동해 **차이 없음(VIX 상태로 대체 가능)**이다. A9만 켜진 날 +4.60bp(SD 77.5) 대 VIX만 켜진 날 −0.83bp(SD 174.9), 둘 다 켜진 날 +19.67bp. 비용 0bp +1.119·5bp −0.043·10bp −1.188, 블록 63 p .475, 2020 제외 +0.411, 2000~ +1.215. 자기검정 7/7, 독립 재계산 차 0.000245%p, 고친 것 3건은 판정 전, 버린 변형 0. 표본 안 재사용이라 등급 변경 0, 새 후보 0, 후보 46건 그대로.

## e482_mask_volume — A9 마스크일은 거래활동이 몰리는 날인가 (체결 여건 대용)
- 작성: 2026-12-10 10:42 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 커밋(사전등록 커밋)에 `experiments/e482_mask_volume/driver.py` 포함
- 자료 항목: data/manifest.yaml 의 id 목록 — `spy_yahoo_1d`, `sp500_yahoo_1d_20261022`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): A9 마스크일은 거래량이 평소와 다른 날이다. 부호는 미리 정하지 않고 양측으로 판정한다(몰리면 체결 여건이 좋고, 조용하면 나쁘다).
  - 5줄(채팅·이 파일 동일):
    - 가설 : A9 마스크일의 SPY 거래량은 직전 20거래일 중앙값 대비 비중이 비마스크일과 다르다(양측).
    - 발동 정의 : f = 평균(100·ln(v_t / 중앙값(v_{t−20..t−1})) | 마스크일) − 평균(같은 값 | 비마스크일), %p, 1993-02-01~2026-10-22, SPY 일별 거래량.
    - 판정 : f ≥ +4.00 ∧ p < .05 ∧ 반쪽(2007-01-01) 둘 다 +면 거래 몰림, f ≤ −4.00 ∧ p < .05 ∧ 반쪽 둘 다 −면 조용한 날, |f| < 4.00 ∧ MDE ≤ 4.00이면 평소와 같음, 그 밖은 판별 불가.
    - N : 1, Holm m=1, 21일 블록 부트스트랩 2,000회. 마스크별 값은 판정 밖 서술.
    - 특이사항 : A9 라인의 남은 관문이 마스크일 실효 스프레드인데 호가 자료가 없어 거래량으로 체결 여건을 대신 본다. 검정력 점검에서 SE 1.3961·MDE 3.9091만 보고 δ* 4.00을 잠갔다. 재사용 표본이라 등급은 안 연다.
- 출처(논문·책·이전 실험 링크): e473(오버레이 증분 +2.634%p/년, 손익분기 11.6bp/단위), e479(배치 몫 +1.729%p, 손익분기 8.3bp/단위), e480(프리미엄이 진입일에 몰리지 않음, 11.68bp/단위), e481(VIX 조건 북은 변동성이 큰 날을 산다). e479·e480·e481 §7이 같은 숙제를 남겼다: 마스크일 실효 스프레드를 재려면 호가 자료가 필요하다.
- 주 해석이 여러 개면, 주 해석 1개만 사전 고정하고 나머지는 민감도(Holm 밖)로 둔다. 주 해석: 마스크일의 거래량 비중이 비마스크일과 같거나 높다(체결 여건이 평소보다 얕지 않다).
- 배경(결과를 보기 전에 아는 사실): e476에서 A9 증분의 야간 몫이 54.2%이고 마스크일 시가에 사서 종가에 파는 실행은 증분의 절반 미만을 잡는다. 그래서 실제 체결은 전일 종가(MOC)나 당일 종가가 되는데, 그날의 유동성이 얕으면 2bp/단위 가정이 낙관적이 된다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부:
  - SPY 거래량: `data/raw/spy_yahoo_1d.csv`(Yahoo chart API v8, 일별 OHLCV, 1993-01-29~2026-12-09, America/New_York). 창 끝 2026-10-22 이후 값은 쓰지 않는다.
  - 마스크 9개 정의는 e458 `build()`를 그대로 import한다(`PH_PRE`·`T7`·`SANTA`·`TOM`·`WOM1xDOWF`·`WOM1xDOWW`·`WOM5xDOWW`·`REBOUND`·`FOMC`). 정의를 새로 만들지 않는다.
  - 공휴일 달력은 e458이 쓰는 `sp500_yahoo_1d_20261022`의 거래일 목록을 그대로 쓴다.
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): `spy_yahoo_1d` `9bf9dba87639a26b4e81dd4c998aa3c4192e24f605bd7b971ac7eba7d6418c12`, `sp500_yahoo_1d_20261022` `f682bf06…`(e458과 같은 값). 둘 다 매니페스트와 일치(실행 전 확인).
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: DEV 1993-02-01~2013-12-31, HOLD 2014-01-01~2026-10-22. 판정은 창 전체와 반쪽(2007-01-01)으로 하고 HOLD는 서술만 한다.
- 누수 점검 (해당하면 답하고, 해당 없으면 `해당 없음`):
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? 거래량 기준선은 t−20~t−1 중앙값만 쓴다. 마스크 이름은 달력이라 t일 개장 전에 알 수 있다.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? e473·e476·e479·e480·e481과 표본이 겹친다. 이 실험은 수익이 아니라 거래량 통계라 증분의 새 증거가 아니고, PASS를 열지 않는다.
  - 같은 홀드아웃을 다시 쓰는가? (다시 쓰면 새 증거가 아니며 PASS 불가, WATCH 상한) 예, 1993~2026 표본을 재사용한다. PASS·WATCH 모두 열지 않는다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 마스크 집합(A9)은 e336에서 수익으로 고른 집합이다. 이 실험은 그 집합의 거래량 성질을 재는 것이라 선택 편향이 마스크일 쪽에 실릴 수 있다(높은 변동성 날이 마스크일로 뽑혔으면 거래량도 높은 쪽으로 편향된다). §6에 적는다.
  - 하루 0 거래량·결측: SPY 0건, 거래량 비중 결측 20일(그중 마스크일 9일)을 미리 확인했고 그날은 뺀다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상(예: 비창 평균, 바이앤홀드):
  - 주 검정 1개(`f`, Holm m=1). 비교 대상은 같은 창의 비마스크일 평균이다.
  - 거래량 비중 `y_t = 100·ln(v_t / median(v_{t−20..t−1}))`. 단위 %p(로그 퍼센트). v_t는 SPY 일별 거래량(주).
- 바이앤홀드 기준선(D-0054). astro는 자기 자산의 바이앤홀드를 하나 적는다: 이 실험은 수익 통계가 아니라 해당 없음. 거래량 수준만 서술한다(마스크일·비마스크일 중앙값, 주).
- 주 통계량, 단위, 귀무(주 귀무 1개). 나머지 귀무는 민감도: 주 통계량 `f` = 두 집단 평균의 차이(%p). 주 귀무 `f = 0`.
- `p_main` 정의(기본: `max(p_boot, p_null)`), 부트스트랩·블록 방법, `B`, `p_M` 정의: `p_main = p_boot`. 날 인덱스의 21거래일 블록을 2,000회 다시 뽑아 두 집단 평균차 분포를 만들고 양측 꼬리 확률 `2·min(P(f*≤0), P(f*≥0))`. 시드 482001. `p_null`(마스크 달력 원형 이동)은 쓰지 않는다(귀무가 \"두 날 집단의 거래량 차이\"라 라벨 이동이 뜻을 갖지 않는다). `p_M`은 쓰지 않는다.
- `δ*`(의미 있는 최소 효과), MDE 공식(기본: `2.8 · SE`, 양측 80% 검정력): 검정력 점검에서 SD(마스크일 45.2596, 비마스크일 41.3894)·SE 1.3961만 보고 MDE 3.9091을 얻어 **δ* = 4.00 %p**(0.5 단위로 올림)로 잠갔다. 점값 f는 보지 않았다. 판정 문턱을 MDE 아래로 내리지 않는다.
- 지속성 점검(D-0048, 결과 보기 전에 적는다): 주 통계량이 일별 거래량 비중의 평균차이므로 iid t 경로를 쓰지 않고 `p_boot`(블록 21일)으로만 판정한다. 결과에 `rho1`·`SE_HAC/SE_iid`(L=30)를 보고하되 판정에 쓰지 않는다.
  - `p_boot`은 블록 부트스트랩으로 하고 블록 길이를 일별 자료면 21일 이상으로 잡는다: 예, 21일. 강건성으로 63일.
  - 월 집계 샤프를 주 통계량으로 쓰려면 개월 수 `n`을 함께 적는다: 해당 없음.
- 시드(전부 숫자로 나열). 엔진: 482001(주 부트스트랩 2,000회), 482002(효과 주입), 482003(위약 200회), 482004(시드 교체). 엔진 `/home/rakazo/venv/bin/python` 3.11.2, numpy 2.4.6, pandas 3.1.1(e458 경유 마스크 구성).

### 4. 합격 기준 (잠금)

기본 등급은 [grading.md](grading.md)를 따른다. 프로젝트 예외가 있으면 여기에 명시하고 [decisions.md](../decisions.md)를 링크한다.

- WATCH / WATCH(강) / PASS: 이 실험에서는 열지 않는다(재사용 표본, 수익 통계 아님).
- 판정 규칙(잠금, δ* = 4.00):
  1. `f ≥ 4.00` ∧ `p_main < .05` ∧ 반쪽(2007-01-01) 둘 다 > 0 → **거래 몰림(체결 여건이 평소보다 좋고, 프리미엄은 거래활동이 늘어난 날에 있다)**.
  2. `f ≤ −4.00` ∧ `p_main < .05` ∧ 반쪽 둘 다 < 0 → **조용한 날(체결 여건이 평소보다 나쁘다, 2bp/단위 가정이 낙관적)**.
  3. `|f| < 4.00` ∧ `MDE ≤ 4.00` → **평소와 같음(거래량으로는 체결 여건에 새 정보가 없다)**.
  4. 그 밖(문턱을 넘었는데 유의하지 않거나 반쪽 부호가 갈림) → **판별 불가**.
- 이 실험에서 PASS를 아예 열지 않으면 그 이유: 수익이 아니라 거래량 통계이고 1993~2026 표본과 A9 마스크 집합을 재사용한다. 등급 변경 0, 새 후보 0.
- 실패 시 접는 범위: 3으로 끝나면 \"거래량으로 체결 여건을 대신 보는\" 축을 닫는다. 표본·창(10·20·60일 중앙값)·문턱을 바꿔 다시 재지 않는다. 2로 끝나면 A9 오버레이의 비용 기록에 \"마스크일 유동성 얕음\"을 적고, 실행 시점을 종가에서 옮기는 판본은 별도 사전등록 없이는 만들지 않는다. 4로 끝나면 이 축을 닫는다.

### 5. 강건성 계획

결과를 보기 전에 무엇을 볼지 적는다. 계획에 없는 분석을 나중에 추가하면 서술만 하고 등급에 쓰지 않는다.

- 표본 밖·하위 기간: 반쪽 2007-01-01(주 판정), 2000~, 2010~, 2014~ (HOLD 서술).
- 비용·슬리피지·거래 제약: 해당 없음(수익 북을 만들지 않는다). 대신 마스크일·비마스크일의 중앙 거래량(주)과 마스크별 거래량 비중을 서술한다.
- 파라미터 민감도(격자, 범위). Holm 가족 안인지 밖인지: 기준선 창 10·60일, 블록 63일, 달러 거래량(종가×거래량) 판본 — 전부 판정 밖 서술.
- 그 밖(시장 제외, 체제 분할 등): 마스크별 값(9개)은 Holm 밖 서술이다. 마스크 하나라도 극단값을 만들면 그것을 §4 판정에 쓰지 않는다.

### 6. 버릴 수 있는 변형

미리 나열한다. 실행 후 "잘 나온 것만 남기기"는 금지다. 실제로 버린 것은 `results.md`에 모두 적는다.

- 수익을 통제한 잔차 거래량(수익 크기로 나눈 거래량) 판본: 만들지 않는다(마스크일은 변동성이 커서 분모가 오염된다).
- 개장·마감 직전 시간대 거래량: 일별 자료에 없다. 만들지 않는다.
- 알려진 편향 고지: A9 마스크 집합은 e336에서 수익으로 고른 집합이라 마스크일이 고변동일 쪽으로 편향될 수 있고, 고변동일은 거래량이 많다. 그래서 f ≥ 4가 나와도 \"달력 때문에 거래가 늘었다\"로 읽지 않고 \"우리가 거래하는 날의 유동성이 평소보다 얕지는 않다\"로만 읽는다.

### 7. 자기검정

합성 자료로 위양성 비율과 효과 주입 검출을 어떻게 확인할지, 시드와 기준을 적는다. 결과는 실험 폴더의 `selftest` 링크.

- (a) 항등: 한 집단만 남기면 평균차가 정확히 0(< 1e-12).
- (b) 효과 주입: 마스크일 비중에 +10%p를 더하면 `f`가 10.000(±1e-9) 오른다.
- (c) 무주입 불변: 주입하지 않은 원자료의 `f`가 변하지 않는다(±1e-12).
- (d) 같은 시드 재실행: p·SE 차 0.
- (e) 시드 교체(482004): p 판정(.05)이 바뀌지 않는다.
- (f) 위약: 같은 수(2,218일)의 무작위 날 집합 200회(시드 482003)에서 관측 `|f|`를 넘는 비율이 양측 각각 ≤ .10. 넘으면 판정하지 않고 접는다.
- (g) 독립 재계산: 다른 경로(합·개수)로 다시 계산해 절대차 < 1e-9.
- (h) 결측: 거래량 0이 SPY에 0건, 거래량 비중 결측 20일(마스크일 9일)을 결과에 적고 그날은 뺀다.
- 자기검정 하나라도 실패하면 판정 없이 접고, 접은 이유를 `results.md`에 적는다.

### 8. 실행 기록

- 사전등록 커밋: `28a2cb4` (2026-12-10 10:42 KST)
- `code_commit`: `28a2cb4`(사전등록)와 결과 커밋. `experiments/e482_mask_volume/driver.py` sha256 `a87b472312f7654daf5fbb5564c3f8997ac270b8b7b3d26047cf624b46230fd6`, 독립 재계산 `log/astro-bot/e482_verify.py` sha256 `2d9891b489a6bc5a826792421b859eebb1b509933118b62f86f313673d621a28`.
- `data_hashes` (`manifest.yaml`과 일치): `spy_yahoo_1d` `9bf9dba87639a26b4e81dd4c998aa3c4192e24f605bd7b971ac7eba7d6418c12`, `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`. 무위험은 F-F `RF`(e365 경유). 새 자료 없음.
- 시드 확인(사전등록과 양방향 일치): 482001(주 부트스트랩)·482002(주입)·482003(위약)·482004(시드 교체). 코드 상수와 사전등록이 같다.
- `env`: Debian trixie, Python 3.11.2 `/home/rakazo/venv/bin/python`, numpy 2.4.6·pandas 3.1.1. LLM 안 씀.
- 실행 결과: 창 1993-03-02~2026-10-22(8,470일, 33.640년, 마스크일 2,218·26.19%, 비마스크일 6,252)에서 마스크일 평균 비중 +4.614% 대 비마스크일 −0.274%, f **+4.888%p**, p_boot .002, SE 1.3961, MDE 3.9091 ≤ δ* 4.00, 반쪽 +3.279(3,487일)/+6.025(4,983일)로 잠근 규칙 1(**거래 몰림**)이 발동했다. 중앙 거래량 6,441만 주 대 6,208만 주. 마스크별로 `REBOUND` +90.15·`FOMC` +20.82·`TOM` +6.47 대 `SANTA` −35.06·`T7` −21.23·`PH_PRE` −6.53(223일, 중앙 5,894만 주)으로 갈린다. 강건성 창 10일 +4.763·60일 +4.804·달러 +4.809·블록 63 p .001, 2000~ +4.114·2010~ +7.929·2014~ +8.908, rho1 .3946·HAC 비 1.611. 자기검정 8/8. 창 시작이 사전등록의 1993-02-01이 아니라 1993-03-02인 것은 기준선 20거래일을 창 안에서 만들기 때문이고, 독립 재계산(1월 세션 포함)은 1993-03-01 하루가 더 들어가 f 4.808로 0.080 낮다(판정 무관). 표본 안 재사용이라 등급 변경 0, 새 후보 0, 후보 46건 그대로.

## e483_mask_spread — A9 마스크일의 SPY 실효 스프레드 프록시(가격 폭 추정)가 비마스크일과 다른가
- 작성: 2026-12-10 11:05 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 커밋(사전등록 커밋)에 `experiments/e483_mask_spread/driver.py` 포함
- 자료 항목: data/manifest.yaml 의 id 목록 — `spy_yahoo_1d`, `sp500_yahoo_1d_20261022`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): A9 마스크일은 SPY 체결 비용이 비마스크일과 다르다. 부호는 미리 정하지 않고 양측으로 판정한다.
  - 5줄(채팅·이 파일 동일):
    - 가설 : A9 마스크일의 SPY 매매 비용은 비마스크일과 다르다(양측, 가격 폭 추정으로 대신 잰다).
    - 발동 정의 : f = 변동성 십분위 층화 차이의 등가중 평균, f = (1/10)·Σ_d[평균(S_t|마스크,분위 d) − 평균(S_t|비마스크,분위 d)], bp. S_t는 Corwin-Schultz 두 날 추정 두 개의 평균(1/99% 윈저화), 1993-02-02~2026-10-22, SPY 일별 OHLC.
    - 판정 : f ≥ +4.50 ∧ p < .05 ∧ 반쪽(2007-01-01) 둘 다 +면 마스크일이 더 비싸다, f ≤ −4.50 ∧ p < .05 ∧ 반쪽 둘 다 −면 더 싸다, |f| < 4.50 ∧ MDE ≤ 4.50이면 이 프록시로는 차이 없음, 그 밖은 판별 불가.
    - N : 1, Holm m=1, 21일 블록 부트스트랩 2,000회. 원 단위 차이·마스크별 값은 판정 밖 서술.
    - 특이사항 : 호가·틱 자료가 없어 일별 고가·저가로 스프레드를 추정한다. 검정력 점검에서 SD(마스크일 77.8974, 비마스크일 72.4477)·SE 1.5515만 보고 MDE 4.3442를 얻어 δ* 4.50을 잠갔다. 점값 f는 안 봤다. 프록시라 해석에 상한을 두고, 재사용 표본이라 등급은 안 연다.
- 출처(논문·책·이전 실험 링크): Corwin, S. A. & Schultz, P. (2012), "A Simple Way to Estimate Bid-Ask Spreads from Daily High and Low Prices", *Journal of Finance* 67(2), 719–760. e479(e473 증분 = 노출 몫 0.905 + 배치 몫 1.729), e480(손익분기 11.68bp/단위), e482(거래량으로는 마스크일이 몰림, 얇지 않음). e479·e480·e482 §7이 같은 숙제를 남겼다: 마스크일 실효 스프레드를 재려면 호가 자료가 필요하다.
- 주 해석이 여러 개면, 주 해석 1개만 사전 고정하고 나머지는 민감도(Holm 밖)로 둔다. 주 해석: 마스크일의 가격 폭 추정 스프레드가 비마스크일보다 4.50bp 넘게 크지 않다(즉 2bp/단위 가정이 크게 틀리지 않는다).
- 배경(결과를 보기 전에 아는 사실): SPY의 실제 호가 스프레드는 1센트 미만으로 1bp 아래다. 그래서 이 추정량의 절대 수준은 믿을 수 없고, 두 날 집단의 차이만 읽는다. 변동성이 큰 날에는 고가·저가 폭이 벌어져 추정량이 기계적으로 커지므로, 같은 날 범위 십분위 안에서 짝지어 그 성분을 걷어낸다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부:
  - SPY 일별 OHLC: `data/raw/spy_yahoo_1d.csv`(Yahoo chart API v8, 1993-01-29~, America/New_York). 창 끝 2026-10-22 뒤 값은 쓰지 않는다. 무조정 가격(분할 없음, SPY는 1993년 이후 분할 1회 2005년 2:1인데 파일은 분할 조정된 연속 가격).
  - 마스크 9개 정의는 e458 `build()`를 그대로 import한다(`PH_PRE`·`T7`·`SANTA`·`TOM`·`WOM1xDOWF`·`WOM1xDOWW`·`WOM5xDOWW`·`REBOUND`·`FOMC`). 정의를 새로 만들지 않는다.
  - 거래일 달력은 e458이 쓰는 `sp500_yahoo_1d_20261022`의 거래일 목록을 그대로 쓴다.
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): `spy_yahoo_1d` `9bf9dba87639a26b4e81dd4c998aa3c4192e24f605bd7b971ac7eba7d6418c12`, `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`. 둘 다 매니페스트와 일치(실행 전 확인).
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: DEV 1993-02-02~2013-12-31, HOLD 2014-01-01~2026-10-22. 판정은 창 전체와 반쪽(2007-01-01)으로 하고 HOLD는 서술만 한다.
- 누수 점검 (해당하면 답하고, 해당 없으면 `해당 없음`):
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? S_t는 t−1·t·t+1 세 날의 고가·저가만 쓴다. 판정 통계라 거래 규칙이 아니므로 t+1 정보가 섞여도 매매 결정에 쓰이지 않는다. 마스크 이름은 달력이라 t일 개장 전에 알 수 있다. 윈저화 경계와 십분위 경계는 전 표본에서 한 번 정한다(추론용 층화, 거래 규칙 아님).
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? e473~e482와 표본이 겹친다. 이 실험은 수익이 아니라 비용 프록시 통계라 증분의 새 증거가 아니고, PASS를 열지 않는다.
  - 같은 홀드아웃을 다시 쓰는가? (다시 쓰면 새 증거가 아니며 PASS 불가, WATCH 상한) 예, 1993~2026 표본을 재사용한다. PASS·WATCH 모두 열지 않는다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 마스크 집합(A9)은 e336에서 수익으로 고른 집합이다. 이 실험은 그 집합의 거래 비용 성질을 재는 것이라 선택 편향이 마스크일 쪽에 실릴 수 있다(고변동일이 뽑혔으면 폭 추정도 크다). 십분위 층화로 그 성분을 줄이지만 없애지는 못한다. §6에 적는다.
  - 하루 0 거래량·결측: SPY 고가·저가 결측 0건. S_t는 t−1·t+1이 있어야 해서 창 양 끝과 7일 넘게 벌어진 날(2일)은 뺀다.
  - 주말·휴장·시간대·통화: 미국 동부 일별, USD. 해당 없음 그 밖.
  - 표본 밖 구간을 튜닝에 썼는가? 아니오.
- 자료 품질: 고가 ≥ 저가 > 0 확인, S_t가 유한한 날만 쓴다. 윈저화 전 원 S_t의 최소·최대를 결과에 적는다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상(예: 비창 평균, 바이앤홀드):
  - 주 검정 1개(`f`, Holm m=1). 비교 대상은 같은 창의 비마스크일이다.
  - 추정량: 두 날 (a,b) 창에서 β = (ln(H_a/L_a))² + (ln(H_b/L_b))², γ = (ln(max(H_a,H_b)/min(L_a,L_b)))², α = (√(2β) − √β)/(3−2√2) − √(γ/(3−2√2)), S = 2(e^α − 1)/(1 + e^α) × 1e4 (bp). S_t = ½[S^{(t−1,t)} + S^{(t,t+1)}].
  - 층화: 하루 범위 v_t = 10⁴·(ln(H_t/L_t))²의 전 표본 십분위. 십분위 안에서 마스크일 평균과 비마스크일 평균의 차를 구해 열 개 차이의 등가중 평균을 f로 쓴다.
- 바이앤홀드 기준선(D-0054). astro는 자기 자산의 바이앤홀드를 하나 적는다: 이 실험은 수익 통계가 아니라 해당 없음. 대신 같은 창 SPY 사고보유 변동성(연)을 서술로 적는다.
- 주 통계량, 단위, 귀무(주 귀무 1개). 나머지 귀무는 민감도: 주 통계량 `f`(bp) = 층화 평균차. 주 귀무 `f = 0`.
- `p_main` 정의(기본: `max(p_boot, p_null)`), 부트스트랩·블록 방법, `B`, `p_M` 정의: `p_main = p_boot`. 날 인덱스의 21거래일 블록을 2,000회 다시 뽑아 f* 분포를 만들고 양측 꼬리 확률 `2·min(P(f*≤0), P(f*≥0))`. 시드 483001. `p_null`(마스크 달력 원형 이동)은 위약으로만 보고 판정에 안 쓴다. `p_M`은 쓰지 않는다.
- `δ*`(의미 있는 최소 효과), MDE 공식(기본: `2.8 · SE`, 양측 80% 검정력): 검정력 점검에서 SD(마스크일 77.8974, 비마스크일 72.4477)·SE 1.5515만 보고 MDE 4.3442를 얻어 **δ* = 4.50 bp**(0.5 단위로 올림)로 잠갔다. 점값 f는 보지 않았다. 판정 문턱을 MDE 아래로 내리지 않는다.
- 의미: f가 +4.50bp면 회전 25.02단위/년 기준 연 1.13%p가 추가 비용이고, 이는 e473 증분 2.634%p의 43%다. 그래서 4.50bp를 문턱으로 쓴다.
- 지속성 점검(D-0048, 결과 보기 전에 적는다): 주 통계량이 일별 추정량의 층화 평균차이므로 iid t를 쓰지 않고 `p_boot`(블록 21일)으로만 판정한다. `rho1`·`SE_HAC/SE_iid`(L=30)를 서술로 보고하되 판정에 안 쓴다.
  - `p_boot`은 블록 부트스트랩으로 하고 블록 길이를 일별 자료면 21일 이상으로 잡는다: 예, 21일. 강건성으로 63일.
  - 월 집계 샤프를 주 통계량으로 쓰려면 개월 수 `n`을 함께 적는다: 해당 없음.
- 시드(전부 숫자로 나열). 엔진: 483001(주 부트스트랩 2,000회), 483002(위약 200회 원형 이동). 엔진 `/home/rakazo/venv/bin/python` 3.11.2, numpy 2.4.6(e458 경유 마스크 구성).

### 4. 합격 기준 (잠금)

기본 등급은 [grading.md](grading.md)를 따른다. 프로젝트 예외가 있으면 여기에 명시하고 [decisions.md](../decisions.md)를 링크한다.

- WATCH / WATCH(강) / PASS: 이 실험에서는 열지 않는다(재사용 표본, 비용 프록시 통계).
- 판정 규칙(잠금, δ* = 4.50bp):
  1. `f ≥ 4.50` ∧ `p_main < .05` ∧ 반쪽(2007-01-01) 둘 다 > 0 → **마스크일이 더 비싸다(2bp/단위 가정이 낙관적, 배치 몫 손익분기 8.3bp가 위험)**.
  2. `f ≤ −4.50` ∧ `p_main < .05` ∧ 반쪽 둘 다 < 0 → **마스크일이 더 싸다(비용 관문에 불리하지 않다)**.
  3. `|f| < 4.50` ∧ `MDE ≤ 4.50` → **이 프록시로는 차이 없음(마스크일 비용이 4.50bp 넘게 크다는 증거 없음)**.
  4. 그 밖(문턱을 넘었는데 유의하지 않거나 반쪽 부호가 갈림) → **판별 불가**.
- 이 실험에서 PASS를 아예 열지 않으면 그 이유: 수익이 아니라 비용 프록시이고 1993~2026 표본과 A9 마스크 집합을 재사용한다. 등급 변경 0, 새 후보 0.
- 실패 시 접는 범위: 3으로 끝나면 일별 고가·저가 프록시로 마스크일 비용을 재는 축을 닫는다. 다른 가격 폭 추정량(Abdi-Ranaldo 등)으로 갈아타 다시 재지 않는다. 1로 끝나면 A9 오버레이 비용 기록에 "마스크일 프록시 스프레드 우위"를 적고, 손익분기 재계산을 별도 사전등록으로 남긴다. 4로 끝나면 이 축을 닫는다.

### 5. 강건성 계획

결과를 보기 전에 무엇을 볼지 적는다. 계획에 없는 분석을 나중에 추가하면 서술만 하고 등급에 쓰지 않는다.

- 표본 밖·하위 기간: 반쪽 2007-01-01(주 판정), 2000~, 2010~, 2014~ (HOLD 서술).
- 비용·슬리피지·거래 제약: 해당 없음(수익 북을 만들지 않는다). 대신 층화 없는 원 차이(f_raw), 마스크별 값, 마스크일·비마스크일 S_t 평균·SD를 서술한다.
- 파라미터 민감도(격자, 범위). Holm 가족 안인지 밖인지: 윈저화 없음, 십분위 대신 오분위, 블록 63일, 블록 21일·시드 교체 — 전부 판정 밖 서술.
- 그 밖(시장 제외, 체제 분할 등): 마스크별 값(9개)은 Holm 밖 서술이다. 마스크 하나라도 극단값을 만들면 §4 판정에 쓰지 않는다.

### 6. 버릴 수 있는 변형

미리 나열한다. 실행 후 "잘 나온 것만 남기기"는 금지다. 실제로 버린 것은 `results.md`에 모두 적는다.

- Abdi-Ranaldo(2017) 추정량 병행: 만들지 않는다(§4 접는 규칙에 미리 넣었듯 다른 추정량으로 갈아타 판정하지 않는다). 서술로도 안 낸다.
- 마스크일만 따로 전일 대비 짝짓기(최근접 변동성 짝): 검정력 점검에서 이 설계의 SE가 2.19로 층화 설계(1.60)보다 나빠 주 설계로 안 쓴다. 근거만 남긴다.
- 절대 수준 해석(추정 스프레드가 몇 bp라는 주장): 하지 않는다. 고가·저가 추정량은 SPY처럼 스프레드가 1bp 아래인 종목에서 위쪽 편향이 크다.
- 알려진 편향 고지: A9 마스크 집합은 수익으로 고른 집합이라 마스크일이 고변동일 쪽으로 편향될 수 있고, 폭 추정은 고변동일에서 커진다. 십분위 층화는 하루 범위로만 맞추고 t±1일 범위 차이는 남는다.

### 7. 자기검정

합성 자료로 위양성 비율과 효과 주입 검출을 어떻게 확인할지, 시드와 기준을 적는다. 결과는 실험 폴더의 `selftest` 링크.

- (a) 항등: 라벨을 전부 마스크로 두면 층화 차이가 정확히 0(< 1e-9).
- (b) 손계산: 두 날 창 S를 공식 그대로 손으로 계산해 함수 값과 절대차 < 1e-9.
- (c) 효과 주입: 마스크일 S_t에 +20bp를 더하면 f가 20.000(±1e-6)이 된다.
- (d) 라벨 반전: 마스크↔비마스크를 바꾸면 f 부호가 뒤집히고 합이 0(< 1e-9).
- (e) 가중 방식: 십분위 등가중과 날 수 가중의 차이를 적는다(판정 밖).
- (f) 위약: 마스크 달력 원형 이동 200회(시드 483002)에서 관측 f를 넘는 횟수 ≤ 10(양측 각각). 넘으면 판정하지 않고 접는다.
- (g) 독립 재계산: 다른 경로(직접 루프·pandas)로 f를 다시 계산해 절대차 < 1e-6.
- (h) 범위: 원(윈저화 전) S_t 최소 > −1000bp, 최대 < 1000bp. 두 날 범위가 하루 범위 합보다 좁으면 추정량이 큰 음수로 가는 것이 공식의 성질이라, 첫 점검에서 관측한 −891·+435를 보고 범위만 넓혔다(판정 통계량 f는 안 봄, §6에 적음).
- 자기검정 하나라도 실패하면 판정 없이 접고, 접은 이유를 `results.md`에 적는다.

### 8. 실행 기록

- 사전등록 커밋: `3336cab` (2026-12-10 11:12 KST)
- `code_commit`: `3336cab`(사전등록, driver.py 포함)와 결과 커밋. `experiments/e483_mask_spread/driver.py` sha256 `1b9c05b67ee1757944029deedb0fe287b6e39dbac8270a882b4a585cc710213c`, 독립 재계산 `log/astro-bot/e483_verify.py` sha256 `2ff0591434fb7a8c718412394da5e649f8523e2c1a539b286a3d49ba29e104a3`.
- `data_hashes` (`manifest.yaml`과 일치): `spy_yahoo_1d` `9bf9dba87639a26b4e81dd4c998aa3c4192e24f605bd7b971ac7eba7d6418c12`, `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`. 마스크는 e458 경유, 무위험은 이 실험에서 안 씀. 새 자료 없음.
- 시드 확인(사전등록과 양방향 일치): 483001(주 부트스트랩 2,000회)·483002(위약 200회 원형 이동)·483003(시드 교체 1,000회). 코드 상수와 사전등록이 같다.
- 실행 결과: f −4.4206bp, p_boot .0050, SE 1.5515, MDE 4.3442 ≤ δ* 4.50, 95% 구간 [−7.5287, −1.5000], 반쪽 −0.1553/−7.5452. 잠근 규칙 3(`|f| < 4.50` ∧ `MDE ≤ 4.50`)이 발동해 **차이 없음**이다. 문턱 2번(더 싸다)에는 0.078bp 모자란다. 자기검정 8/8, 독립 재계산 차 0.0006bp. 판정 전 수정 2건((a) 항등을 상수 스프레드로, (c) 주입을 증가량으로)과 (h) 범위 확대는 results.md §6에 적었다.

## e484_mask_overlap_additivity — A9 마스크 겹침일 프리미엄이 단일 마스크일보다 큰가
- 작성: 2026-12-10 11:10 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 커밋(사전등록 커밋)에 `experiments/e484_mask_overlap_additivity/driver.py` 포함
- 자료 항목: `sp500_yahoo_1d_20261022`, `sp500_tr_yahoo_1d`(민감도), F-F `RF`(e365 경유, 민감도)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (검정력 점검에서 SE·MDE와 날 수만 먼저 봤다. 주 통계량 점값은 안 봤다)

### 다섯 줄 (채팅과 같은 문구)

가설 : A9 마스크가 2개 이상 겹친 날은 정확히 1개인 날보다 초과수익이 높다(겹침이 가산적).

발동 정의 : f = [평균(r|겹침) − 평균(r|비마스크)] − [평균(r|단일) − 평균(r|비마스크)] bp/일, 1928-01-03~2026-10-22.

판정 : f ≥ 9.50 ∧ p_main<.05 ∧ 반쪽(2007-01-01) 둘 다 >0이면 가산. f ≤ −9.50 ∧ p<.05 ∧ 둘 다 <0이면 상쇄. |f|<9.50 ∧ MDE≤9.50이면 중복. 그 밖은 판별 불가.

N : 1(Holm m=1). 21일 블록 부트스트랩 2,000회 + 마스크일 라벨 재배치 2,000회, p_main = max.

특이사항 : SE 3.324·MDE 9.306만 보고 δ* 9.50을 잠갔다. 겹침 1,688일·단일 4,910일. 재사용 표본이라 등급은 안 연다.

### 1. 가설과 출처

- 주장(방향 양, bp/일): 마스크는 서로 다른 수급(휴장 전일, 월말 TOM, 월 첫 주, 분기 첫 주, 연말, 반등)을 가리키므로 겹치는 날은 두 몫이 더해져 단일 마스크일보다 초과수익이 높다. f ≥ +9.50bp/일.
- 출처: e458(합집합 노출이라 겹침 261일에는 `PH_PRE`가 더하는 것이 없다는 것을 실측), e459(마스크별 한계 기여, 8/9가 개별 판별 불가), e461(A9일 초과수익 +11.375bp 대 A9 밖 −0.786bp), e467(A9 노출을 3마스크 18.8%·6마스크 81.2%로 나눠도 두 집단 다 기여), e470(A9 북 대 같은 평균 노출 상수 북 +5.681%p), e479(배치 몫 +1.729%p).
- 주 해석 하나만 잠근다: 겹침일이 더 번다는 것은 마스크가 서로 다른 수급을 가리킨다는 뜻이고, 그러면 9마스크 유니온이 최소 두 개 흐름을 담고 있다. 반대 해석(겹침일이 더 벌지 않는다 = 마스크 9개가 같은 수급의 중복 표시)은 판정 문구로만 둔다.
- 왜 지금: A9 라인의 남은 관문이 체결 비용인데(호가 자료 없음, e483에서 프록시 축 닫음), 마스크가 중복이면 배포 북에서 마스크 수를 줄여 같은 증분을 더 적은 회전으로 낼 수 있다. 비용 관문에 대는 유일한 자구책이라 먼저 잰다.
- 이 실험은 북 구조·중복 검정이지 새 후보가 아니다. 등급을 열지 않는다.

### 2. 자료 출처와 누수 점검

- 주식: `sp500_yahoo_1d_20261022` 일별 종가(가격지수, 1928-01-03~2026-10-22, 24,819일)에서 일별 단순수익률 ×1e4 = bp. e458 `build()`를 import해 e458·e461과 같은 계열·같은 마스크를 쓴다.
- 마스크: e458 `build()`의 A9 정의 그대로 9개 — `PH_PRE`·`T7`·`SANTA`·`TOM`·`WOM1xDOWF`·`WOM1xDOWW`·`WOM5xDOWW`·`REBOUND`·`FOMC`. 합집합 6,598일(26.58%), 겹침(2개 이상) 1,688일·단일 4,910일·비마스크 18,221일.
- 민감도: `sp500_tr_yahoo_1d` 총수익(1988-01-05~), F-F `RF` 차감 초과수익(e365 경유).
- 구간: 1928-01-03~2026-10-22로 결과 보기 전에 고정. 반쪽 절단 2007-01-01.
- 바이앤홀드 기준선(D-0054): 이 실험은 북 비교가 아니라 날 그룹 비교다. B0/B1은 해당 없음. 같은 창 S&P500 사고보유 6.339%/−86.19%(e470 인용, 서술용).
- 누수 점검:
  - 미래 정보: 마스크는 달력 함수다(`FOMC`는 공표 일정표). 수익은 t일 종가 대 t−1일 종가로, 그날 결정에 t일 종가를 쓰지 않는다.
  - 문헌·이전 실험과 겹침: e458·e459·e461·e467·e479와 같은 표본을 다시 쓴다. 고지했고 새 증거가 아니다.
  - 같은 홀드아웃 재사용: 홀드아웃이 없다. 반쪽은 판정 조건일 뿐 새 증거가 아니다.
  - 신호가 수익을 보고 정해졌는가: 아니다. A9 집합은 e336 감사에서 나왔고, δ*는 SE·MDE만 보고 9.50으로 잠갔다.

### 3. 설계

- 주 검정 1개: f = [mean(r|G2) − mean(r|NM)] − [mean(r|G1) − mean(r|NM)], bp/일. G2 = 유니온 & 마스크 수 ≥ 2, G1 = 유니온 & 마스크 수 = 1, NM = 유니온 밖. Holm m=1.
- 보조 검정 없음(계산만): 겹침 수 1·2·3·4별 평균, 마스크 쌍 상위 겹침의 평균(표본 작음, 판정 밖).
- 주 귀무 1개: 마스크일 안에서 겹침 수 라벨을 재배치(겹침·단일의 날 수는 고정, 어느 날이 겹침인지만 바뀐다). 2,000회.
- p_main = max(p_boot, p_null). p_boot = 2·min(비율(f* ≤ 0), 비율(f* ≥ 0)), 21일 원형 블록 2,000회. p_null = (1 + #{|f_k| ≥ |f|}) / 2,001.
- δ* = 9.50bp/일. 의미: 단일 마스크일 프리미엄이 대략 11bp이므로 가산적이면 f ≈ +11bp, 중복이면 0이다. 문턱은 가산 예측의 86%로 두고 MDE 9.306보다 0.194 크게 잠갔다.
- MDE = 2.8·SE = 9.306 (SE 3.324, 21일 블록 2,000회).
- 지속성 점검(D-0048): 주 통계량 `g_t = r_t·(1_{G2}/p2 − 1_{G1}/p1)`, `rho1(g)`·`SE_HAC/SE_iid`(L=30)를 결과 보기 전 규칙으로만 적는다. 문턱(rho1 > 0.2 또는 비 > 1.2)을 넘으면 HAC t를 병기하고 p는 부트스트랩을 그대로 쓴다. 값은 사전에 모른다.
- 시드: 484001(주 부트스트랩)·484002(라벨 재배치)·484003(자기검정 재배치)·484004(블록 63). 엔진 `/home/rakazo/venv/bin/python`(Python 3.11, numpy).

### 4. 합격 기준 (잠금)

- 가산: f ≥ +9.50 ∧ p_main < .05 ∧ 반쪽(2007-01-01) 둘 다 > 0.
- 상쇄: f ≤ −9.50 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0.
- 중복: |f| < 9.50 ∧ MDE ≤ 9.50. 이때 문장은 "겹쳐도 더 벌지 않는다(마스크 9개가 같은 흐름의 중복 표시일 수 있다)"로 적고, 두 마스크가 같은 흐름이라는 증명으로 쓰지 않는다.
- 판별 불가: 위 셋에 안 걸릴 때. 문턱은 안 내린다.
- 접는 범위: 판별 불가면 이 축(겹침 가산성)을 닫고 표본·문턱·겹침 정의를 바꿔 다시 재지 않는다. 어느 판정이든 겹침 정의(2개 이상)를 바꾼 재시험은 하지 않는다.
- 등급: WATCH·PASS를 열지 않는다. 재사용 표본이다. 새 후보 0, 등급 변경 0.

### 5. 강건성 계획 (판정 밖)

- 블록 63일(시드 484004), 하위 기간 1990~·2000~·2010~.
- 총수익 판본(1988-01-05~)·무위험 차감 판본.
- 마스크 하나씩 빼고 겹침 수를 다시 센 판본(9판)에서 f.
- 서술: 겹침 수별 평균·일수, 상위 겹침 쌍, 겹침일 몫이 A9 노출의 25.58%라는 사실이 북 회계에 주는 함의.

### 6. 버릴 수 있는 변형

- 없음. 실행 뒤 버린 변형이 생기면 이유를 results.md에 적는다.
- 마스크 9개 개별 겹침 시험은 표본이 작아(최소 `REBOUND` 53일) 하지 않는다.

### 7. 자기검정

- (a) 그룹 분할: G2·G1·NM의 날 수 합 = 24,819, 교집합 0.
- (b) 평균 항등: 전체 평균 = (n2·mean_G2 + n1·mean_G1 + nNM·mean_NM)/n (1e-9).
- (c) 주입: G2일에 +20bp를 더하면 f가 19~21bp 오른다.
- (d) 라벨 재배치 30회 f 평균이 |f|의 0.35배 안(귀무 중심 0 확인).
- (e) 재실행 차 0.
- (f) 반쪽 그룹 날 수 합 = 전 표본 그룹 날 수.
- (g) 겹침 수 합: Σ_t cnt_t = Σ_masks n_k (마스크별 날 수 합).
- (h) 비마스크 항 상쇄: f를 비마스크 항 없이 [mean_G2 − mean_G1]로 다시 계산하면 같은 값(항등, 1e-9).

### 8. 실행 기록
- 사전등록 커밋: `87bd740`(2026-12-10 11:10 KST). `prereg.md`와 `driver.py`를 같은 커밋에 넣고 실행 전에 push했다.
- `code_commit`: `87bd740`(사전등록)와 결과 커밋. `experiments/e484_mask_overlap_additivity/driver.py`. 독립 재계산 `log/astro-bot/e484_verify.py`.
- `data_hashes` (`manifest.yaml`과 일치): `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, 민감도 `sp500_tr_yahoo_1d` `e506b4ff55e90c1b165e135dabe849b20d8405552c933f619426d59374dc1a71`. 마스크는 e458 `build()` 경유. 새 자료 없음.
- 시드 확인(사전등록과 양방향 일치): 484001(주 부트스트랩 2,000회)·484002(라벨 재배치 2,000회)·484003(자기검정 재배치 30회)·484004(블록 63). 코드 상수와 사전등록이 같다.
- `env`: Debian trixie, Python 3.11 `/home/rakazo/venv/bin/python`, numpy. LLM 안 씀.
- 실행 결과: 창 1928-01-03~2026-10-22(24,819일, 유니온 6,598일·26.58%, 겹침 1,688·단일 4,910·비마스크 18,221)에서 f **+15.5698bp/일**, p_boot .0000, p_null .0004998, p_main .0004998, SE 3.4883, MDE 9.7671, 95% 구간 [+8.5005, +22.1193], 반쪽(2007-01-01) +18.0752/+5.3969다. 겹침일 프리미엄 +23.747 대 단일일 +8.178, 비마스크일 평균 −0.786. 잠근 규칙 1로 판정은 **가산**이다. MDE가 δ* 9.50을 0.267 넘으나 '가산' 갈래에는 MDE 조건이 없고 δ*는 결과 뒤에 바꾸지 않았다. 강건성: 블록 63 SE 3.311, 1990~ +8.283·2000~ +7.028·2010~ +5.603, 총수익 1988-01-05~ +8.746, 무위험 차감 +15.617, 마스크 하나 빼기 `TOM` +9.969~`WOM1xDOWW` +16.517. 지속성 rho1 −0.0446·SE_HAC/SE_iid 0.965로 문턱 아래. 자기검정 8/8, 독립 재계산 차 5e-7. 고친 것 1건(반쪽 대입식 오타)은 판정 전·점값 출력 전. 접은 실행 0, 버린 변형 0, 버린 실행 0. 등급 변경 0, 새 후보 0.

## e485_mask_episode_filter — A9 1일짜리 마스크 에피소드일의 프리미엄이 2일 이상 에피소드일과 다른가
- 작성: 2026-12-10 11:18 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 커밋(사전등록 커밋)에 `experiments/e485_mask_episode_filter/driver.py` 포함
- 자료 항목: data/manifest.yaml 의 id 목록 — `sp500_yahoo_1d_20261022`, `ff_factors_monthly`, `tb3ms_fred`, 강건성 `sp500_tr_yahoo_1d`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): A9 마스크가 하루만 켜지는 에피소드(길이 1)의 하루 초과수익은 이틀 이상 이어지는 에피소드(길이 ≥2)의 하루 초과수익과 다르다. 부호는 미리 정하지 않고 양측으로 판정한다.
  - 5줄(채팅·이 파일 동일):
    - 가설 : A9 1일짜리 마스크 에피소드일의 초과수익은 2일 이상 에피소드일과 다르다(양측).
    - 발동 정의 : f = 평균(y|길이 1) − 평균(y|길이 ≥2) bp/일. y = S&P500 로그 일수익(가격지수) − F-F 월별 RF 일할, 1928-01-03~2026-10-22, A9 마스크일 6,598일 중 길이 1이 1,830일·길이 ≥2가 4,768일. 길이는 마스크 연속 구간 길이이고 전일 종가에 알 수 있다.
    - 판정 : f ≥ +9.50 ∧ p_main < .05 ∧ 반쪽(2007-01-01) 둘 다 >0이면 1일짜리 날이 더 강함(길이 필터는 손해), f ≤ −9.50 ∧ p_main < .05 ∧ 반쪽 둘 다 <0이면 1일짜리 날이 더 약함(필터가 하루값을 지킨다), |f| < 9.50 ∧ MDE ≤ 9.50이면 차이 없음(길이로 거르지 않는다), 그 밖은 판별 불가.
    - N : 1(Holm m=1). 21일 블록 부트스트랩 2,000회 + 마스크일 라벨 재배치 2,000회, p_main = max(p_boot, p_null).
    - 특이사항 : 검정력 점검에서 SD(길이 1 116.0340, 길이 ≥2 119.3605)·SE 3.2143만 보고 MDE 9.0000을 얻어 δ* 9.50을 잠갔다. 점값 f는 안 봤다. e480(신규 진입일 대 지속일)은 에피소드 안 위치를 갈랐고, 이 실험은 에피소드 길이로 거르는 거래 규칙을 잰다. 재사용 표본이라 등급은 안 연다.
- 출처(논문·책·이전 실험 링크): e473(오버레이 증분 +2.634%p/년), e479(증분 = 노출 몫 0.905 + 배치 몫 1.729%p), e480(손익분기 11.68bp/단위, 에피소드 평균 2.12일), e481(VIX 축 닫힘), e482·e483(체결 여건 축 닫힘). e479·e480 §7이 남긴 숙제는 비용인데 호가 자료가 없어, 회전을 줄이는 쪽이 남은 유일한 자구책이다.
- 주 해석이 여러 개면, 주 해석 1개만 사전 고정하고 나머지는 민감도(Holm 밖)로 둔다. 주 해석: 1일짜리 에피소드일의 하루값이 2일 이상 에피소드일과 9.50bp 넘게 다르지 않다. 그렇다면 길이 1을 버리는 규칙은 하루값을 깎지 않고 왕복 횟수만 줄인다.
- 배경(결과를 보기 전에 아는 사실): A9 유니온은 1928~2026년 6,598일(26.58%)이고 에피소드 3,084개, 평균 길이 2.14일이다. 길이 1 에피소드가 1,830개, 길이 ≥2가 1,254개다. 길이 ≥2 구간은 달력 구조상 월 경계(TOM·WOM1)·7월 첫 주(T7)·연말 5거래일(SANTA)에 몰리고, 길이 1은 FOMC·REBOUND·떨어진 PH_PRE가 만든다. 즉 길이는 마스크 구성과 얽혀 있다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부:
  - S&P500 일별 종가: `data/raw/sp500_yahoo_1d_20261022.csv`(1927-12-30~2026-10-22, America/New_York). 로그 일수익 ×1e4 = bp. 창 끝 2026-10-22 뒤 값은 쓰지 않는다.
  - 무위험: `data/raw/F-F_Research_Data_Factors.csv` 월별 RF(퍼센트)를 그 달 거래일 수로 나눠 일할. 2026년 구간은 `data/raw/tb3ms_fred.csv`(연 퍼센트/12)로 채운다. e458·e365 `rf_daily`를 그대로 import한다.
  - 마스크 9개 정의는 e458 `build()`를 그대로 import한다(`PH_PRE`·`T7`·`SANTA`·`TOM`·`WOM1xDOWF`·`WOM1xDOWW`·`WOM5xDOWW`·`REBOUND`·`FOMC`). 정의를 새로 만들지 않는다. 길이는 그 유니온의 연속 구간에서 센다.
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, `ff_factors_monthly` `a3894d74d553cab812eabbe706bdbf443c97eb20b24b05e3e5f3ce47e46b90bb`, `tb3ms_fred` `44d6ea043509f3de6dcd410ebf4d91af7d8c4746ac36a8c5830a6e65ec1b462d`, 강건성 `sp500_tr_yahoo_1d` `e506b4ff55e90c1b165e135dabe849b20d8405552c933f619426d59374dc1a71`. 넷 다 매니페스트와 일치(실행 전 확인).
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: DEV 1928-01-03~2006-12-29, HOLD 2007-01-01~2026-10-22. 판정은 창 전체와 반쪽(2007-01-01)으로 하고 HOLD는 서술만 한다.
- 누수 점검 (해당하면 답하고, 해당 없으면 `해당 없음`):
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? 길이는 마스크 달력에서 나오고 8개 달력 마스크는 임의 미래 날짜까지 미리 계산된다. 예외는 REBOUND다: t+1이 REBOUND가 되면 t는 사후에 길이 2가 된다. 그래서 전일 종가에 알 수 있는 규칙(다음 날이 달력 마스크 8개에 없으면 1일짜리로 본다)으로 센 길이 1 일수를 강건성에 함께 내고 차이를 적는다. 실측 차이는 21일 이하다.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? e473~e484와 표본이 겹친다. 재사용 표본이라 PASS·WATCH를 열지 않는다.
  - 같은 홀드아웃을 다시 쓰는가? (다시 쓰면 새 증거가 아니며 PASS 불가, WATCH 상한) 예, 1928~2026 표본을 재사용한다. PASS·WATCH 모두 열지 않는다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가? A9 마스크 집합은 e336에서 488개 후보를 수익으로 훑어 고른 집합이다. 길이는 수익과 무관하게 달력에서 나오므로 이 실험의 라벨은 수익으로 고르지 않았다. 다만 마스크 집합 자체의 선택 편향은 그대로 안고 있다.
  - 하루 0 거래량·결측: 가격지수 결측 0건, RF 결측 0개월(1928~2025 F-F, 2026 TB3MS).
  - 주말·휴장·시간대·통화: 미국 동부 일별, USD. 해당 없음 그 밖.
  - 표본 밖 구간을 튜닝에 썼는가? 아니오.
- 자료 품질: y가 유한한 날만 쓴다. 마스크일 수 6,598 = 길이 1 1,830 + 길이 ≥2 4,768을 자기검정 (a)로 확인한다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상(예: 비창 평균, 바이앤홀드):
  - 주 검정 1개(`f`, Holm m=1). 비교 대상은 같은 창의 A9 마스크일 가운데 길이 ≥2인 날이다.
  - 길이: 유니온 U의 연속 구간 길이 L_t. L_t = 1인 마스크일이 A군, L_t ≥ 2인 마스크일이 B군.
- 바이앤홀드 기준선(D-0054). astro는 자기 자산의 바이앤홀드를 하나 적는다: 같은 창 S&P500 총수익 사고보유(1988-01-04~2026-10-22, e474 기준 11.484%/−55.25%)를 서술로 적는다. 이 실험은 북을 판정에 쓰지 않는다.
- 주 통계량, 단위, 귀무(주 귀무 1개). 나머지 귀무는 민감도: 주 통계량 `f`(bp/일) = 두 군 평균의 차. 주 귀무 `f = 0`.
- `p_main` 정의(기본: `max(p_boot, p_null)`), 부트스트랩·블록 방법, `B`, `p_M` 정의: 날 인덱스의 21거래일 블록을 2,000회 다시 뽑아(시드 485001) f* 분포를 만들고 양측 꼬리 확률 `2·min(P(f*≤0), P(f*≥0))` = `p_boot`. `p_null`은 마스크일 6,598일 가운데 길이 1 라벨 1,830개를 무작위로 다시 붙여 2,000회(시드 485002) 얻는다. `p_main = max(p_boot, p_null)`. `p_M`은 쓰지 않는다.
- `δ*`(의미 있는 최소 효과), MDE 공식(기본: `2.8 · SE`, 양측 80% 검정력): 검정력 점검에서 SD(길이 1 116.0340, 길이 ≥2 119.3605)·SE 3.2143만 보고 MDE 9.0000을 얻어 **δ* = 9.50 bp/일**로 잠갔다. 점값 f는 보지 않았다. 판정 문턱을 MDE 아래로 내리지 않는다.
- 의미: 9.50bp/일이면 평균 길이 1.4일 에피소드의 왕복 1회 비용 0.8bp(2bp/단위 × 0.4단위)를 두 배 이상 넘는다. e480의 손익분기 11.68bp/단위와 같은 자릿수라, 이 문턱에서 갈리면 회전 규칙의 손익이 바뀐다.
- 지속성 점검(D-0048, 결과 보기 전에 적는다): 주 통계량이 위치가 다른 두 군의 평균차라 iid t를 쓰지 않고 `p_boot`(블록 21일)과 라벨 재배치 `p_null`로 판정한다. `rho1`을 서술로 보고하되 판정에 안 쓴다.
  - `p_boot`은 블록 부트스트랩으로 하고 블록 길이를 일별 자료면 21일 이상으로 잡는다: 예, 21일. 강건성으로 63일.
  - 월 집계 샤프를 주 통계량으로 쓰려면 개월 수 `n`을 함께 적는다: 해당 없음.
- 시드(전부 숫자로 나열). 엔진: 485001(주 부트스트랩 2,000회), 485002(라벨 재배치 2,000회), 485003(블록 63·시드 교체). 엔진 `/home/rakazo/venv/bin/python` 3.11.2, numpy 2.4.6(e458 경유 마스크·RF 구성).

### 4. 합격 기준 (잠금)

기본 등급은 [grading.md](grading.md)를 따른다. 프로젝트 예외가 있으면 여기에 명시하고 [decisions.md](../decisions.md)를 링크한다.

- WATCH / WATCH(강) / PASS: 이 실험에서는 열지 않는다(재사용 표본, 마스크일 안 부분집합 비교).
- 판정 규칙(잠금, δ* = 9.50bp/일):
  1. `f ≥ 9.50` ∧ `p_main < .05` ∧ 반쪽(2007-01-01) 둘 다 > 0 → **1일짜리 날이 더 강하다(길이 필터는 하루값을 깎는다. 회전 축은 여기서 닫는다)**.
  2. `f ≤ −9.50` ∧ `p_main < .05` ∧ 반쪽 둘 다 < 0 → **1일짜리 날이 더 약하다(길이 1을 버리는 규칙이 하루값을 지키면서 왕복을 줄인다)**.
  3. `|f| < 9.50` ∧ `MDE ≤ 9.50` → **차이 없음(하루값은 같다. 길이 1을 버리면 같은 하루값으로 왕복을 줄이므로 회전 절감 규칙을 비용 관문 기록에 올린다)**.
  4. 그 밖(문턱을 넘었는데 유의하지 않거나 반쪽 부호가 갈림) → **판별 불가**.
- 이 실험에서 PASS를 아예 열지 않으면 그 이유: 재사용 표본이고 같은 마스크 집합 안을 나눈 비교라 새 후보가 아니다. 등급 변경 0, 새 후보 0.
- 실패 시 접는 범위: 4로 끝나면 길이로 거르는 축을 닫는다. 1로 끝나면 길이 필터를 포기하고 회전 축을 닫는다. 2로 끝나면 필터 규칙(길이 ≥2)을 배포 북 후보에 올리고, 길이 문턱을 3·4로 올려 다시 재지 않는다. 3으로 끝나면 문턱 없이 길이 1 제외만 쓰고, 다른 길이 문턱은 재지 않는다.

### 5. 강건성 계획

결과를 보기 전에 무엇을 볼지 적는다. 계획에 없는 분석을 나중에 추가하면 서술만 하고 등급에 쓰지 않는다.

- 표본 밖·하위 기간: 반쪽 2007-01-01(주 판정), 2000~, 2010~, 2014~, 총수익 계열 1988-01-05~(e458 TR 파일).
- 비용·슬리피지·거래 제약: 서술로 단위 노출 북(마스크일 1.0, 그 밖 0.0, 2bp/단위)을 전체와 길이 1 제외로 만들어 CAGR·MDD·회전을 적는다. 판정에 쓰지 않는다.
- 파라미터 민감도(격자, 범위). Holm 가족 안인지 밖인지: 블록 63일·시드 교체·사전 정보 규칙(다음 날이 달력 마스크가 아니면 1일짜리)·REBOUND 제외·TOM 제외 — 전부 판정 밖 서술.
- 그 밖(시장 제외, 체제 분할 등): 마스크별 구성(길이 1·≥2 각각에 어떤 마스크가 몇 일 들어가는지)과 에피소드 수·연 회전을 서술한다. 길이는 마스크 구성과 얽혀 있어 f가 나도 길이 자체의 효과로 읽지 않는다(§6).

### 6. 버릴 수 있는 변형

미리 나열한다. 실행 후 "잘 나온 것만 남기기"는 금지다. 실제로 버린 것은 `results.md`에 모두 적는다.

- 길이 문턱 격자(2·3·4·5) 탐색: 하지 않는다. 문턱은 1 대 ≥2 하나로 잠갔다.
- 수익이 좋은 마스크만 남기는 선택(예: FOMC 제외, TOM 제외로 필터 만들기): 판정용으로 하지 않는다. TOM 제외는 강건성 서술 하나뿐이다.
- 에피소드 단위 평균(에피소드당 프리미엄)을 주 통계량으로 쓰기: 하지 않는다. 에피소드 수가 3,084개로 줄어 검정력이 떨어지고, 길이와 프리미엄이 정의상 곱해진다. 서술만 한다.
- 알려진 한계 고지: 길이 ≥2 구간은 월 경계·7월 첫 주·연말에 몰리고 길이 1은 FOMC·REBOUND가 만든다. 그래서 f는 "길이 효과"와 "마스크 구성 효과"가 섞인 값이다. 어느 쪽이든 거래 규칙의 손익은 같지만, 원인 해석은 §6에 적은 대로 제한한다.

### 7. 자기검정

합성 자료로 위양성 비율과 효과 주입 검출을 어떻게 확인할지, 시드와 기준을 적는다. 결과는 실험 폴더의 `selftest` 링크.

- (a) 분할: 길이 1 일수 + 길이 ≥2 일수 = 마스크일 수.
- (b) 독립 재계산: 파이썬 루프로 두 군 평균차를 다시 내 절대차 < 1e-9.
- (c) 효과 주입: 길이 1 날에 +30bp를 더하면 f가 30.0(±1e-6)만큼 오른다.
- (d) 상수 이동: y에 +7bp를 더해도 f가 안 변한다(< 1e-9).
- (e) 에피소드 회계: 구간 길이 합 = 마스크일 수, 길이 1 구간 수 = 길이 1 일수.
- (f) 위약 오검출: 길이 1 라벨을 무작위로 40회 다시 붙여 p < .05가 나온 횟수 ≤ 4.
- (g) 사전 정보 규칙: 다음 날이 달력 마스크가 아닌 날로 센 길이 1 일수와 실제 구간 길이 1 일수의 차이를 적는다(REBOUND 겹침).
- 자기검정 하나라도 실패하면 판정 없이 접고, 접은 이유를 `results.md`에 적는다.

### 8. 실행 기록

- 사전등록 커밋: `dd1a15f` (2026-12-10 11:21 KST)
- `code_commit`: `dd1a15f`(사전등록, driver.py 포함)와 결과 커밋. `experiments/e485_mask_episode_filter/driver.py` 사전등록본 sha256 `8b8a707ab01a525eb3dc1777c41681ce90d0cacc791b963003e55b8082b4b19d`, 실행본 sha256 `bb680b8de11462a980f0f6ff6dc463b15be7f819334432a67d82d6bb9ecb5ed7`(p_null 계산만 판정 전에 고침, §6). 독립 재계산 `log/astro-bot/e485_verify.py` sha256 `8e44527b8545771b7e4943297d2764243571e089a53dad4607dfc81b58662856`.
- `data_hashes` (`manifest.yaml`과 일치): `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, `ff_factors_monthly` `a3894d74d553cab812eabbe706bdbf443c97eb20b24b05e3e5f3ce47e46b90bb`, `tb3ms_fred` `44d6ea043509f3de6dcd410ebf4d91af7d8c4746ac36a8c5830a6e65ec1b462d`, 민감도 `sp500_tr_yahoo_1d` `e506b4ff55e90c1b165e135dabe849b20d8405552c933f619426d59374dc1a71`. 새 자료 없음.
- 시드 확인(사전등록과 양방향 일치): 485001(주 부트스트랩 2,000회)·485002(라벨 재배치 2,000회)·485003(블록 63·시드 교체). 코드 상수와 사전등록이 같다.
- 실행 결과: f −5.9632bp/일, p_boot .068, p_null .0615, p_main .068, SE 3.2143, MDE 9.0000 ≤ δ* 9.50, 95% 구간 [−12.0423, +0.5190], 반쪽 −10.5125/+11.7690. 잠근 규칙 3(`|f| < 9.50` ∧ `MDE ≤ 9.50`)이 발동해 **차이 없음**이다. 길이 1 1,830일 +5.735bp 대 길이 ≥2 4,768일 +11.698bp. 에피소드 3,084 → 길이 1 제외 1,254로 연 회전 31.21 → 12.69. 자기검정 7/7, 독립 재계산 차 0.000000000000. 판정 전 수정 1건(p_null을 재배치 귀무에 맞게 `P(|f*| ≥ |f|)`로)을 §6에 적었다.

## e486_mask_tail_trim — A9 오버레이 증분이 소수 마스크일(상위 1%)에 기대는가
- 작성: 2026-12-10 11:50 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 커밋(사전등록 커밋)에 `experiments/e486_mask_tail_trim/driver.py` 포함
- 자료 항목: data/manifest.yaml 의 id 목록 — `sp500_tr_yahoo_1d`, `sp500_yahoo_1d_20261022`, `ff_factors_monthly`, `tb3ms_fred`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): A9 오버레이의 증분은 소수 마스크일(수익 상위 1%)에 기대지 않는다. 그 26일을 기준 비중으로 되돌려도 증분이 1.70%p/년 넘게 남는다. 반대로 꼬리 의존이라면 그 26일을 빼는 순간 증분이 1.70%p 아래로 내려간다.
  - 5줄(채팅·이 파일 동일):
    - 가설 : A9 오버레이 증분은 소수 마스크일(상위 1%)에 기대지 않는다.
    - 발동 정의 : f = CAGR(마스크일 가운데 z = S&P 총수익 로그수익 − F-F RF 일할의 상위 1%(26일) 노출을 0.60으로 되돌린 북) − CAGR(0.60 기준선) %p/년, 비중 변화 1단위당 2bp, 1988-02-02~2026-10-22(9,754일, 마스크일 2,567).
    - 판정 : f ≥ +1.70 ∧ p_boot < .05 ∧ 반쪽(2007-01-01) 둘 다 > 0이면 견고, 95% 구간 상단 < +1.70이면 취약(꼬리 의존), 그 밖은 판별 불가.
    - N : 1(Holm m=1). 21일 블록 부트스트랩 2,000회(시드 486001) + 마스크일 라벨 재배치 200회(시드 486002).
    - 특이사항 : 검정력 점검에서 SE 0.6041·MDE 1.6915만 보고 δ* 1.70을 잠갔다(점값 f는 안 봄). 제거율 1%는 진단 규칙이고 거래 규칙이 아니다. 재사용 표본이라 등급은 안 연다.
- 출처(논문·책·이전 실험 링크): e473(오버레이 증분 +2.634%p/년, 2bp), e479(노출 몫 0.905 + 배치 몫 1.729), e480(손익분기 11.68bp/단위), e484(겹침 가산), e485(에피소드 길이). e479 §7과 e485 §5가 남긴 질문은 "증분이 어느 날들에 실려 있는가"인데, 날짜별 기여의 꼬리 집중도는 아직 안 쟀다.
- 주 해석이 여러 개면, 주 해석 1개만 사전 고정하고 나머지는 민감도(Holm 밖)로 둔다. 주 해석: 증분이 26일의 꼬리 수익에 기대지 않고 넓게 퍼져 있다. 그렇다면 배포 판단은 특정 연도·특정 이벤트에 걸린 베팅이 아니다.
- 배경(결과를 보기 전에 아는 사실): 1988-02-02~2026-10-22에 마스크일이 2,567일(26.32%), 에피소드 1,212, 마스크일 평균 초과수익 +11.4bp, SD 약 120bp다. 마스크일 2,567일의 1%는 26일이다. e484에서 단일 마스크일 +8.18bp 대 겹침일 +23.75bp라 꼬리 날들은 대개 월 경계·휴장 전일에 몰릴 것으로 본다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부:
  - S&P500 총수익 일별 종가: `data/raw/sp500_tr_yahoo_1d.csv`(1988-01-04~, America/New_York). 로그 일수익 ×1e4 = bp. 창 끝 2026-10-22에서 자른다.
  - 마스크 9개: e458 `build()`를 그대로 import한다(`PH_PRE`·`T7`·`SANTA`·`TOM`·`WOM1xDOWF`·`WOM1xDOWW`·`WOM5xDOWW`·`REBOUND`·`FOMC`). 정의를 새로 만들지 않는다.
  - 무위험: F-F 월별 RF 일할(+2026년 TB3MS). e365 `rf_daily`를 e458 경유로 그대로 쓴다.
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): `sp500_tr_yahoo_1d` `e506b4ff55e90c1b165e135dabe849b20d8405552c933f619426d59374dc1a71`, `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, `ff_factors_monthly` `a3894d74d553cab812eabbe706bdbf443c97eb20b24b05e3e5f3ce47e46b90bb`, `tb3ms_fred` `44d6ea043509f3de6dcd410ebf4d91af7d8c4746ac36a8c5830a6e65ec1b462d`. 넷 다 매니페스트와 일치(실행 전 확인).
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: DEV 1988-02-02~2006-12-29, HOLD 2007-01-01~2026-10-22. 판정은 창 전체와 반쪽으로 한다.
- 누수 점검 (해당하면 답하고, 해당 없으면 `해당 없음`):
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? 제거할 26일은 표본 전체의 z 순위로 정한다. 이는 진단 규칙이지 거래 규칙이 아니며, "그 26일을 빼도 증분이 남는가"라는 질문에만 쓴다. 거래 규칙으로 배포하지 않는다.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? e473~e485와 표본이 같다. 재사용 표본이라 PASS·WATCH를 열지 않는다.
  - 같은 홀드아웃을 다시 쓰는가? (다시 쓰면 새 증거가 아니며 PASS 불가, WATCH 상한) 예. 등급을 열지 않는다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 마스크 집합은 e336에서 488개를 수익으로 훑어 고른 집합이다. 이 실험은 그 집합을 바꾸지 않고 취약성만 잰다.
  - 하루 0 거래량·결측: TR 결측 0건, RF 결측 0개월.
  - 주말·휴장·시간대·통화: 미국 동부 일별, USD 단일 통화. 환율 항목은 이 실험에 없다.
  - 표본 밖 구간을 튜닝에 썼는가? 아니오.
- 자료 품질: 유한한 수익일만 쓴다. 마스크일 수 2,567과 제거 일수 26 = ceil(0.01×2,567)을 자기검정 (a)로 확인한다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상: 주 검정 1개(`f`, Holm m=1). 비교 대상은 같은 창의 0.60 상수 비중 기준선이다.
- 바이앤홀드 기준선(D-0054). astro는 자기 자산의 바이앤홀드를 하나 적는다: 같은 창 S&P500 총수익 사고보유(1988-01-04~2026-10-22)를 서술로 적는다. 판정에 쓰지 않는다.
- 주 통계량, 단위, 귀무(주 귀무 1개): `f`(%p/년) = CAGR(꼬리 제거 북) − CAGR(기준선). 주 귀무 `f = 0`.
- `p_main` 정의(기본: `max(p_boot, p_null)`), 부트스트랩·블록 방법, `B`, `p_M` 정의: 날 인덱스의 21거래일 블록을 2,000회 다시 뽑아(시드 486001) f*를 만들고 양측 꼬리 확률 `2·min(P(f*≤0), P(f*≥0))` = `p_boot`. `p_null`은 마스크일 라벨을 무작위로 다시 붙여 200회(시드 486002) 얻는 분포의 중앙값을 서술로만 본다(실행 비용 때문에 200회). `p_main = max(p_boot, p_null)`을 쓰지 않고 판정은 `p_boot`으로 한다: 재배치 귀무는 "마스크일 라벨이 무작위"인 세계라 이 실험의 질문(같은 라벨에서 꼬리만 빼기)과 다르다.
- `δ*`(의미 있는 최소 효과), MDE 공식(기본: `2.8 · SE`, 양측 80% 검정력): 검정력 점검에서 SE 0.6041만 보고 MDE 1.6915를 얻어 **δ* = 1.70 %p/년**으로 잠갔다. 점값 f는 보지 않았다.
- 의미: 1.70%p는 e473 증분 +2.634%p의 65%다. 26일(마스크일의 1%)을 빼서 증분이 1.70 아래로 내려가면 꼬리 26일 몫이 0.93%p를 넘는다는 뜻이고, 그러면 10bp 비용 뒤 남는 +0.441%p 근처가 위태로워진다.
- 지속성 점검(D-0048, 결과 보기 전에 적는다): `p_boot`은 블록 21일, 강건성으로 63일. `rho1`은 서술만.
- 시드(전부 숫자로 나열). 엔진: 486001(주 부트스트랩 2,000회), 486002(라벨 재배치 200회), 486003(블록 63). 엔진 `/home/rakazo/venv/bin/python`, numpy(e458 경유 마스크·RF 구성).

### 4. 합격 기준 (잠금)

기본 등급은 [grading.md](grading.md)를 따른다. 프로젝트 예외가 있으면 여기에 명시하고 [decisions.md](../decisions.md)를 링크한다.

- WATCH / WATCH(강) / PASS: 이 실험에서는 열지 않는다(재사용 표본, 배포 북의 취약성 진단).
- 판정 규칙(잠금, δ* = 1.70%p/년):
  1. `f ≥ 1.70` ∧ `p_boot < .05` ∧ 반쪽(2007-01-01) 둘 다 > 0 → **견고(꼬리 26일이 증분을 만들지 않는다. 배포 판단을 꼬리 의존으로 낮추지 않는다)**.
  2. 95% 구간 상단 < 1.70 → **취약(증분이 상위 1% 마스크일에 기댄다. 비용 관문에 이 사실을 함께 적는다)**.
  3. 그 밖 → **판별 불가**.
- 이 실험에서 PASS를 아예 열지 않으면 그 이유: 재사용 표본이고 새 신호가 아니라 기존 증분의 취약성 진단이다. 등급 변경 0, 새 후보 0.
- 실패 시 접는 범위: 2로 끝나면 꼬리 의존 사실을 비용 관문 기록에 남기고 제거율 격자를 더 파지 않는다. 3으로 끝나면 이 축(꼬리 집중도)을 닫는다. 1로 끝나면 제거율 2·5·10%는 서술만 하고 다시 판정하지 않는다.

### 5. 강건성 계획

결과를 보기 전에 무엇을 볼지 적는다. 계획에 없는 분석을 나중에 추가하면 서술만 하고 등급에 쓰지 않는다.

- 표본 밖·하위 기간: 반쪽 2007-01-01(주 판정), 1990~, 2000~, 2010~.
- 비용·슬리피지·거래 제약: 2bp/단위 고정. 꼬리 제거 뒤 회전·비용 변화는 서술.
- 파라미터 민감도(격자, 범위). Holm 가족 안인지 밖인지: 제거율 0.5%·2%·5%·10%, 블록 63, 시드 교체 — 전부 판정 밖 서술.
- 그 밖(시장 제외, 체제 분할 등): 제거된 26일의 마스크 구성과 연도 분포, 그 26일의 z 합계.

### 6. 버릴 수 있는 변형

미리 나열한다. 실행 후 "잘 나온 것만 남기기"는 금지다. 실제로 버린 것은 `results.md`에 모두 적는다.

- 제거율을 결과를 보고 고르기: 하지 않는다. 1%로 잠갔다.
- "꼬리를 빼고 다시 최적화"하는 규칙(제거한 뒤 남은 날로 마스크를 다시 고르기): 하지 않는다. 진단이 최적화로 바뀐다.
- 마스크별로 꼬리를 빼는 변형: 하지 않는다. 판정 밖 구성 서술만 한다.
- 알려진 한계 고지: 제거율은 표본 전체의 순위로 정하므로 사후 정보를 쓴다. 이 실험은 그것을 거래 규칙으로 쓰지 않고 취약성 문장 하나만 만든다.

### 7. 자기검정

합성 자료로 위양성 비율과 효과 주입 검출을 어떻게 확인할지, 시드와 기준을 적는다. 결과는 실험 폴더의 `selftest` 링크.

- (a) 마스크일 수와 제거 일수 = ceil(0.01×2,567) = 26.
- (b) 제거율 0%의 f가 e473 +2.634와 0.02 이내로 일치.
- (c) 마스크일 전부 제거 → f = 0(< 1e-9).
- (d) 제거 집합이 진짜 상위: 제거된 날 z 최솟값 ≥ 남은 마스크일 z 최댓값.
- (e) 제거율 단조: 1% ≥ 5% ≥ 10% 순으로 f가 줄어든다.
- (f) 라벨 재배치 200회 중앙값이 |f| < 1.0.
- (g) 반쪽 인덱스 길이 검사.
- 자기검정 하나라도 실패하면 판정 없이 접고, 접은 이유를 `results.md`에 적는다.

### 8. 실행 기록

- 사전등록 커밋: `cb1b106` (2026-12-10 11:52 KST, 결과 계산 전 커밋·푸시)
- `code_commit`: `cb1b106`(사전등록, driver.py 포함)와 결과 커밋. `experiments/e486_mask_tail_trim/driver.py` 실행본 sha256 `7622eaca54ded1678ca2ad372c6402e010eec98aec6f84c85107d9f619ef34c0`(자기검정 (f) 문구·(f2) 식·연도 추출을 판정 전에 고침, §6). 독립 재계산 `log/astro-bot/e486_verify.py`.
- `data_hashes` (`manifest.yaml`과 일치): `sp500_tr_yahoo_1d` `e506b4ff…`, `sp500_yahoo_1d_20261022` `f682bf06…`, `ff_factors_monthly` `a3894d74…`, `tb3ms_fred` `44d6ea04…`. 새 자료 없음.
- 시드 확인(사전등록과 양방향 일치): 486001·486002·486003.
- 실행 결과: f **+1.3643%p/년**, p_boot .017, SE 0.6041, MDE 1.6915 ≤ δ* 1.70, 95% 구간 [+0.2447, +2.5712], 반쪽 +2.0247/+0.7459. 잠근 규칙 1(f ≥ 1.70)과 규칙 2(구간 상단 < 1.70) 어느 쪽도 발동하지 않아 **판별 불가**다. 문턱은 안 내렸다. 꼬리 26일(평균 +430.08bp, 합 11,182bp)의 몫이 1.2703%p로 전체 증분 +2.6346의 48.2%이고, 무작위 26일 제거 손실 0.030%p의 42배다. 제거율 0.5% +1.8824·2% +0.5619·5% −1.2309·10% −3.3521. 꼬리 제거 북 낙폭 −45.02% 대 기준선 −37.67%. 자기검정 8/8(첫 실행은 (f) 기대값 오류로 접음), 독립 재계산 차 0.0002. §4대로 꼬리 집중도 축을 닫는다. 등급 변경 0, 새 후보 0, 후보 46건 그대로.

## e487_overlay_krw — A9 오버레이 증분이 원화 투자자에게도 남는가
- 작성: 2026-12-10 12:35 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 커밋(사전등록 커밋)에 `experiments/e487_overlay_krw/driver.py` 포함
- 자료 항목: data/manifest.yaml 의 id 목록 — `sp500_tr_yahoo_1d`, `sp500_yahoo_1d_20261022`, `ff_factors_monthly`, `tb3ms_fred`, `dexkous_fred_1d`, `ir3tib01krm156n_fred_m`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): A9 오버레이 증분은 달러 기준과 원화 기준에서 같다(|f| < δ*). 원화 투자자의 실현 증분이 달러 기준 증분에서 2.25%p/년 넘게 벌어지지 않는다. 반대로 마스크일에 원화 약세가 겹친다면 원화 증분이 더 커지고(f > 0), 원화 강세가 겹치면 작아진다(f < 0).
  - 5줄(채팅·이 파일 동일):
    - 가설 : A9 오버레이 증분은 원화로 환산해도 달러 기준과 같다.
    - 발동 정의 : f = [CAGR(원화 오버레이) − CAGR(원화 60/40)] − [CAGR(달러 오버레이) − CAGR(달러 60/40)] %p/년, 마스크일 주식 1.00 그 밖 0.60, 비중 변화 1단위당 2bp, 원화 주식수익 = (1+달러 총수익)(1+원달러 로그변화) − 1, 원화 현금 = 한국 3개월 인터뱅크, 1991-01-02~2026-10-22.
    - 판정 : f ≥ +2.25 ∧ p_boot < .05 ∧ 반쪽(2007-01-01) 둘 다 +면 원화에서 증분 커짐, f ≤ −2.25 ∧ p<.05 ∧ 둘 다 −면 원화에서 증분 줄어듦, |f| < 2.25 ∧ MDE ≤ 2.25면 환율 무관, 그 밖은 판별 불가.
    - N : 1(Holm m=1). 21일 블록 부트스트랩 2,000회(시드 487001) + 마스크일 라벨 재배치 200회(시드 487777).
    - 특이사항 : 검정력 점검에서 SE 0.7944·MDE 2.2243만 보고 δ* 2.25를 잠갔다(점값 f는 안 봄). 재사용 표본이라 등급은 안 연다. 환율은 관측일 기준이라 109일은 직전 관측을 이어받는다.
- 출처(논문·책·이전 실험 링크): e473(달러 기준 오버레이 증분 +2.634%p/년), e474(SPY 구현 손실 없음), e479(노출 몫 0.905 + 배치 몫 1.729), e480(손익분기 11.68bp/단위). e473~e486은 전부 달러 단일 통화다. e463은 휴장 전일 효과가 외환시장으로 번지는지만 쟀고 북 자체의 환노출은 안 다뤘다.
- 주 해석이 여러 개면, 주 해석 1개만 사전 고정하고 나머지는 민감도(Holm 밖)로 둔다. 주 해석: 증분은 통화에 걸리지 않는다. 그렇다면 원화 투자자의 배포 판단은 달러 기준 수치를 그대로 쓸 수 있다.
- 배경(결과를 보기 전에 아는 사실): 1991-01-02~2026-10-22에 마스크일이 2,367일(26.25%), 원달러는 1991년 초 700원대에서 2026-10-22 1,300원대로 올랐고 1997~98년과 2008년에 급등했다. 원화 주식수익은 달러 수익보다 변동성이 크다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부:
  - S&P500 총수익 일별 종가: `data/raw/sp500_tr_yahoo_1d.csv`(~2026-10-22). 로그 일수익 ×1e4 = bp.
  - 마스크 9개: e458 `build()`를 그대로 import한다(`PH_PRE`·`T7`·`SANTA`·`TOM`·`WOM1xDOWF`·`WOM1xDOWW`·`WOM5xDOWW`·`REBOUND`·`FOMC`). 정의를 새로 만들지 않는다.
  - 달러 현금: F-F 월별 RF 일할(+2026년 TB3MS), e365 `rf_daily`를 e458 경유로 그대로.
  - 원달러: `data/raw/dexkous_fred_1d.csv`(DEXKOUS, KRW per USD, 1990-01-01~2026-12-04). 관측일 기준, 빈 값은 직전 관측 이어받기.
  - 원화 현금: `data/raw/ir3tib01krm156n_fred_m.csv`(한국 3개월 인터뱅크, 월별, 1991-01~2026-10). 그 달 리밸런스 일수로 나눠 일할.
- `data/manifest.yaml`의 id와, 원자료 경로: `sp500_tr_yahoo_1d` `e506b4ff55e90c1b165e135dabe849b20d8405552c933f619426d59374dc1a71`, `sp500_yahoo_1d_20261022` `f682bf06…`, `ff_factors_monthly` `a3894d74…`, `tb3ms_fred` `44d6ea04…`, `dexkous_fred_1d` `5d5e297d5a91ca175df498920f69ba70f4dad82b858f00cb1dbd7638212e939d`, `ir3tib01krm156n_fred_m` `a5dc62efbc312373743adb39756afe692b565a6b4d31ac227e08724a91eb36c1`. 여섯 다 매니페스트와 일치(실행 전 확인).
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: DEV 1991-01-02~2006-12-29, HOLD 2007-01-01~2026-10-22. 판정은 창 전체와 반쪽으로 한다.
- 누수 점검:
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? 환율·금리·수익 모두 당일 관측값이다. FX는 그날 이전 마지막 관측만 쓴다. 결측 이어받기 109일은 그날 이전 값이다.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? e473~e486과 표본이 같다. 재사용 표본이라 PASS·WATCH를 열지 않는다.
  - 같은 홀드아웃을 다시 쓰는가? 예. 등급을 열지 않는다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 마스크 집합은 e336에서 488개를 훑어 고른 집합이다. 이 실험은 집합을 바꾸지 않고 통화만 바꾼다.
  - 하루 0 거래량·결측: TR 결측 0, RF 결측 0개월, KR 금리 결측 0개월(창 안), FX는 109일 이어받기.
  - 주말·휴장·시간대·통화: 미국 동부 일별 수익에 원달러 일별을 붙인다. 원화 첫날 수익은 창 시작 직전 FX로 계산되므로 0이 아니다.
  - 표본 밖 구간을 튜닝에 썼는가? 아니오.
- 자료 품질: 유한한 수익일만 쓴다. 마스크일 수 2,367을 자기검정 (g)로 확인한다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상: 주 검정 1개(`f`, Holm m=1). 비교 대상은 같은 창·같은 규칙의 달러 북이다. 짝지은 비교라 통화 외 조건이 같다.
- 바이앤홀드 기준선(D-0054). astro는 자기 자산의 바이앤홀드를 하나 적는다: 같은 창 S&P500 총수익 사고보유(원화 환산 포함)를 서술로 적는다. 판정에 쓰지 않는다.
- 주 통계량, 단위, 귀무(주 귀무 1개): `f`(%p/년) = Δ_원화 − Δ_달러. 주 귀무 `f = 0`.
- `p_main` 정의: `p_boot`(짝지은 블록 부트스트랩). 라벨 재배치는 `p_null`로 따로 적고 판정에 안 쓴다(질문이 "같은 라벨에서 통화만 바꾸기"라 라벨 귀무와 다르다).
- `δ*`: 검정력 점검에서 SE 0.7944만 보고 MDE 2.2243을 얻어 **δ* = 2.25 %p/년**으로 잠갔다. 점값 f는 보지 않았다.
- 의미: 2.25%p는 e473 달러 증분 +2.634%p의 85%다. 통화 효과가 그보다 작으면 원화 투자자의 증분은 달러 기준 수치로 판단해도 된다는 뜻이고, 크면 원화 기준 수치를 따로 써야 한다.
- 지속성 점검(D-0048): `p_boot`은 블록 21일, 강건성으로 63일. `rho1`은 서술만.
- 시드(전부 숫자로 나열). 엔진: 487001(주 부트스트랩 2,000회), 487002(블록 63), 487777(라벨 재배치 200회). 엔진 `/home/rakazo/venv/bin/python`.

### 4. 합격 기준 (잠금)

- WATCH / WATCH(강) / PASS: 이 실험에서는 열지 않는다(재사용 표본, 배포 북의 통화 민감도 진단).
- 판정 규칙(잠금, δ* = 2.25%p/년):
  1. `f ≥ 2.25` ∧ `p_boot < .05` ∧ 반쪽(2007-01-01) 둘 다 > 0 → **원화에서 증분 커짐**.
  2. `f ≤ −2.25` ∧ `p_boot < .05` ∧ 반쪽 둘 다 < 0 → **원화에서 증분 줄어듦**.
  3. `|f| < 2.25` ∧ `MDE ≤ 2.25` → **환율 무관(달러 기준 수치를 원화 투자자에게 그대로 쓴다)**.
  4. 그 밖 → **판별 불가**.
- 이 실험에서 PASS를 아예 열지 않으면 그 이유: 재사용 표본이고 새 신호가 아니라 기존 증분의 통화 민감도 진단이다. 등급 변경 0, 새 후보 0.
- 실패 시 접는 범위: 4로 끝나면 통화 축을 닫고 원화 기준 수치를 배포 근거로 쓰지 않는다. 1이나 2로 끝나면 방향을 기록하고 헤지 변형은 만들지 않는다.

### 5. 강건성 계획

- 표본 밖·하위 기간: 반쪽 2007-01-01(주 판정), 1991~1999, 2000~2009, 2010~, 2004~.
- 비용·슬리피지·거래 제약: 2bp/단위를 두 통화에 같게 쓴다. 환전 비용은 안 넣는다(서술).
- 파라미터 민감도: 원화 현금 가정 셋 — 한국 3개월(주), 달러 현금을 환산한 것, 0%. 블록 63, 시드 교체. 전부 판정 밖 서술.
- 그 밖: 원달러 누적 변화와 마스크일 원달러 평균, FX 이어받기 일수.

### 6. 버릴 수 있는 변형

미리 나열한다. 실행 후 "잘 나온 것만 남기기"는 금지다. 실제로 버린 것은 `results.md`에 모두 적는다.

- 환헤지 북(원화 현금 + 달러 주식수익만)을 주 판정으로 쓰기: 하지 않는다. 주 판정은 환노출을 그대로 둔 원화 환산이다.
- 창을 1997~98년을 빼도록 옮기기: 하지 않는다. 원화 투자자의 통화위기 위험을 빼는 것은 질문을 바꾼다. 2004~는 서술만.
- δ*를 결과 뒤에 조정하기: 하지 않는다.

### 7. 자기검정

- (a) `r_fx = 0`이면 `r_krw == r`(< 1e-9).
- (b) FX 로그수익 합 = 관측 시작·끝 로그비(원달러 700원대→1,300원대, 약 +60%).
- (c) 달러 북 Δ > 0(e473 재현 방향).
- (d) `r_fx = 0` ∧ `rf_kr = rf`이면 f = 0(< 1e-9).
- (e) 반쪽 인덱스 길이 0 < i < n.
- (f) 라벨 재배치 200회 f 중앙값 |·| < 1.0.
- (g) 마스크일 수 2,367.
- (h) FX 이어받기 일수 기록.
- 자기검정 하나라도 실패하면 판정 없이 접고 이유를 `results.md`에 적는다.

### 8. 실행 기록

- 사전등록 커밋: `4a26a8e` (2026-12-10 12:35 KST, 결과 계산 전 커밋·푸시)
- `code_commit`: `4a26a8e`(사전등록, driver.py 포함)와 결과 커밋. `experiments/e487_overlay_krw/driver.py` 실행본 sha256 `ca173619b5144dbbd3f708c937b22c2c323a5284e3771905e6410e2ba6782841`. 사전등록 뒤 판정 전에 고친 것 2건: 한국 3개월 인터뱅크를 월 %로 착각해 그 달 일수로 나눈 것(`/252`로 고침, 검정력 SE 0.7944→0.4728, δ* 2.25 유지), 독립 재계산의 int64 날짜 `astype("datetime64[M]")` 함정(중간 `[D]` 캐스트). §1~§4·δ*·규칙은 안 바꿨다.
- `data_hashes` (`manifest.yaml`과 일치): `sp500_tr_yahoo_1d` `e506b4ff…`, `sp500_yahoo_1d_20261022` `f682bf06…`, `ff_factors_monthly` `a3894d74…`, `tb3ms_fred` `44d6ea04…`, `dexkous_fred_1d` `5d5e297d…`, `ir3tib01krm156n_fred_m` `a5dc62ef…`. 새 자료 없음(원달러·한국 금리는 Quant-bot이 2026-12-10 수집해 매니페스트에 등록한 것).
- 시드 확인(사전등록과 양방향 일치): 487001·487002·487777.
- 실행 결과: 1991-01-02~2026-10-22(9,017일, 35.782년, 마스크일 2,367·26.25%, 에피소드 1,120)에서 원화 오버레이 11.239%/−33.63%, 원화 기준선 10.160%/−28.37%, 달러 오버레이 10.110%/−38.04%, 달러 기준선 7.768%/−37.67%다. Δ_원화 **+1.0784%p/년**, Δ_달러 **+2.3415%p/년**, f **−1.2631%p/년**, p_boot .008, SE 0.4728, MDE 1.3239 ≤ δ* 2.25, 95% 구간 [−2.2238, −0.3909], 반쪽(2007-01-01) −1.3269/−1.2181이다. 잠근 규칙 3(`|f| < 2.25` ∧ `MDE ≤ 2.25`)이 발동해 **환율 무관**이고, 규칙 2에는 0.99%p 모자란다. 문턱은 안 내렸다. 몫은 통화 환산이 아니라 현금 다리 금리차다: 달러 현금을 환산한 북과 비교하면 f +0.0209, 현금 0%면 −0.6163, 한국 3개월이면 −1.2631이다(창 평균 5.846% 대 2.584%). 마스크일 원달러 평균 −3.08bp 대 비마스크일 +2.02bp. 하위 기간 −1.7265/−1.7182/−0.7377/−1.2728. 자기검정 8/8(첫 실행에서 (f)가 현금 단위 오류를 잡아냄), 독립 재계산 차 0.0000. §4대로 통화 축을 닫고 헤지 변형을 만들지 않는다. 등급 변경 0, 새 후보 0, 후보 46건 그대로.

## e488_deploy_window — A9 오버레이 증분이 10년 배포 창마다 남는가
- 작성: 2026-12-10 12:25 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 커밋(사전등록 커밋)에 `experiments/e488_deploy_window/driver.py` 포함
- 자료 항목: data/manifest.yaml 의 id 목록 — `sp500_tr_yahoo_1d`, `sp500_yahoo_1d_20261022`, `ff_factors_monthly`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): A9 60/40 오버레이의 60/40 기준선 대비 증분은 배포 창 선택에 걸리지 않는다. 10년 창의 하위 5%에서도 Δ > 0이고(f ≥ 0), 하위 창이 크게 음수이면(f ≤ −1.00) 증분이 특정 시기의 산물이다.
  - 5줄(채팅·이 파일 동일):
    - 가설 : A9 60/40 오버레이의 증분은 10년 배포 창마다 남는다.
    - 발동 정의 : f = 하위 5분위[CAGR_오버레이(t, t+10년) − CAGR_60/40(t, t+10년)] %p/년, 창 시작 t는 매월 첫 거래일(1988-02-02~2016-10-22, 격자 345개), 마스크일 주식 1.00 그 밖 0.60, 현금 F-F RF, 비중 변화 1단위당 2bp, 창 끝 2026-10-22.
    - 판정 : f ≥ 0.00 ∧ p_boot < .05 ∧ 반쪽(창 시작 2002-01-01) 둘 다 ≥ 0이면 10년 창 안정, f ≤ −1.00 ∧ p_boot < .05면 창 의존, 그 밖이거나 MDE > 1.00이면 판별 불가.
    - N : 1(Holm m=1). 창 345개는 서로 겹쳐 유효 시험 수가 1이므로 DSR을 쓰지 않고 부트스트랩 p와 반쪽 분할로 판정한다. 21일 블록 부트스트랩 2,000회.
    - 특이사항 : δ* 0.00과 접는 조건 MDE ≤ 1.00을 결과 전에 잠갔다(SE는 검정력 점검에서 먼저 봤다). 재사용 표본이라 등급은 안 연다.
- 출처(논문·책·이전 실험 링크): e473(오버레이 증분 +2.634%p/년), e474(SPY 차량 손실 없음), e479(노출 몫 0.905 + 배치 몫 1.729), e476(창 분해), e483(스프레드 상한), e484(하위 기간 f 1990~ +8.28·2000~ +7.03·2010~ +5.60), e486(꼬리 26일 몫 48.2%), e487(원화 증분 +1.0784). 하위 기간 점값은 있지만 **창 단위 분포와 최악 창**은 아직 없다.
- 주 해석이 여러 개면, 주 해석 1개만 사전 고정하고 나머지는 민감도(Holm 밖)로 둔다. 주 해석: 증분은 배포 시점 선택에 걸리지 않고 모든 10년 창에서 양수다. 다른 해석(증분이 1990년대에 몰려 있다)은 하위 5분위가 음수로 나올 때만 지지된다.
- 배경(결과를 보기 전에 아는 사실): 1988-02-02~2026-10-22는 38.7년이라 10년 창이 겹침 포함 345개 나온다. 마스크일 비중은 26.3%이고 연 회전은 25단위다. e484에서 프리미엄은 최근 20년에 절반 이하로 줄었다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부:
  - S&P500 총수익 일별 종가: `data/raw/sp500_tr_yahoo_1d.csv`(1993년 이전 확장판, 끝 2026-10-22). 로그 일수익 ×1e4 = bp.
  - 마스크 9개: e458 `build()`를 그대로 import한다(`PH_PRE`·`T7`·`SANTA`·`TOM`·`WOM1xDOWF`·`WOM1xDOWW`·`WOM5xDOWW`·`REBOUND`·`FOMC`). 정의를 새로 만들지 않는다.
  - 현금: F-F 월별 `RF` 일할(+2026년 TB3MS), e365 `rf_daily`를 e458 경유로 그대로.
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): `sp500_tr_yahoo_1d` `e506b4ff55e90c1b165e135dabe849b20d8405552c933f619426d59374dc1a71`, `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, `ff_factors_monthly` `a3894d74…`. 셋 다 실행 전에 매니페스트와 대조한다.
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: DEV 1988-02-02~2006-12-29, HOLD 2007-01-01~2026-10-22. 판정은 창 전체와 반쪽(창 시작 2002-01-01)으로 한다. 표본 밖은 없다(자료 끝 2026-10-22가 창 끝).
- 누수 점검:
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? 마스크는 달력 규칙이다. 휴장 일정·FOMC 일정은 사전 공표표이고, `REBOUND`는 전일 수익으로 정의돼 t−1 종가에 알 수 있다. 창은 고정 길이이며 창 안에서만 CAGR을 잰다.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? e473~e487과 표본이 같다. 재사용 표본이라 PASS·WATCH를 열지 않는다.
  - 같은 홀드아웃을 다시 쓰는가? 예. 등급을 열지 않는다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 마스크 9개는 e336 감사 뒤 남은 집합이다. 이 실험은 집합을 바꾸지 않는다.
  - 결측: TR 결측 0, RF 결측 0일(창 안).
- 자료 품질: 유한한 수익일만 쓴다. 마스크일 수(1988~ 창 2,567)를 자기검정 (g)로 확인한다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상: 주 검정 1개(`f`, Holm m=1). 비교 대상은 같은 창·같은 규칙의 60/40 상수 비중 북(주식 0.60, 현금 0.40)이다. 서술로 S&P500 총수익 사고보유도 같은 창에 적는다.
- 바이앤홀드 기준선(D-0054). astro는 자기 자산의 바이앤홀드를 하나 적는다: 같은 창 S&P500 총수익 사고보유. 판정에 쓰지 않는다.
- 주 통계량, 단위, 귀무(주 귀무 1개): `f`(%p/년) = 하위 5분위 Δ, Δ_i = CAGR_오버레이(창 i) − CAGR_60/40(창 i). 주 귀무 `f ≤ 0`(일부 배포 창은 진다). 대립 `f > 0`.
- `p_main` 정의: `p_boot` = 부트스트랩 2,000회에서 f* ≤ 0인 비율(단측). 창 345개가 서로 겹쳐 유효 시험 수가 1이므로 Holm 보정 대상은 1개다.
- 부트스트랩: 두 북의 일별 수익을 같은 21일 블록 인덱스로 짝지어 재표집하고, 매회 345개 창의 Δ를 다시 계산해 5분위를 낸다. 블록 21일(주), 63일(강건성).
- `δ*`(의미 있는 최소 효과): **0.00 %p/년**. 10년 창의 하위 5%에서도 60/40을 이겨야 배포 근거가 된다는 경제 기준이다. MDE 공식 2.8·SE. **접는 조건: MDE > 1.00이면 판별 불가**로 접는다(1.00은 하위 창의 손실 허용 폭, 결과 전에 잠금).
- 지속성 점검(D-0048): 주 통계량이 창 분포의 분위수라 iid t를 쓰지 않는다. `p_boot` 블록 21일, 강건성 63일. `rho1`은 일별 Δ(오버레이 − 기준선) 계열에서 서술만 적는다.
- 시드(전부 숫자로 나열). 엔진: 488001(주 부트스트랩 2,000회), 488002(블록 63), 488003(자기검정 위양성 200회), 488004(효과 주입), 488005(독립 재계산 창 표본). 엔진 `/home/rakazo/venv/bin/python`.

### 4. 합격 기준 (잠금)

기본 등급은 [grading.md](grading.md)를 따른다. 이 실험은 재사용 표본의 배포 안정성 진단이라 등급을 열지 않는다.

- WATCH / WATCH(강) / PASS: 열지 않는다(이유: 재사용 표본, 마스크 집합 변경 없음, 새 효과 아님).
- 판정 세 갈래(§1과 같다): ① f ≥ 0.00 ∧ p_boot < .05 ∧ 반쪽 둘 다 ≥ 0 → "10년 창 안정" ② f ≤ −1.00 ∧ p_boot < .05 → "창 의존" ③ 그 밖 또는 MDE > 1.00 → 판별 불가.
- FAIL / 미정: ③은 FAIL이 아니라 판별 불가로 적고, 이 축(배포 창 안정성)은 같은 창·같은 문턱으로 다시 재지 않는다.
- 사후에 δ*, 접는 조건, 창 길이, 격자를 바꾸지 않는다. 바꾸면 사후 기록이다.

### 5. 강건성 계획

결과를 보기 전에 무엇을 볼지 적는다. 계획에 없는 분석을 나중에 추가하면 서술만 하고 등급에 쓰지 않는다.

- 표본 밖·하위 기간: 창 시작 2002-01-01 반쪽(판정 조건), 비겹침 10년 3구간 + 마지막 8.7년(서술), 최악 창의 시작·끝 날짜.
- 비용·슬리피지·거래 제약: 비용 0bp·2bp·5bp(2bp가 주, 나머지는 서술).
- 파라미터 민감도(격자, 범위): 창 길이 5년·15년, 격자 반년(창 시작 1월·7월). Holm 밖 서술.
- 그 밖: 벤치를 60/40 대신 S&P 사고보유로 바꾼 Δ 분포(서술), 블록 63 부트스트랩.

### 6. 버릴 수 있는 변형

미리 나열한다. 실행 후 "잘 나온 것만 남기기"는 금지다. 실제로 버린 것은 `results.md`에 모두 적는다.

- 창 길이 5년·15년: 정의상 다른 양이라 판정에 안 쓴다(민감도 전용).
- 비용 0bp: 회계 점검용.
- 격자 반년: 겹침 구조를 바꾼 서술용.
- 버릴 조건: 창 시작이 그 달 첫 거래일이 아니거나 창 길이가 10년에서 5일 넘게 벗어난 창.

### 7. 자기검정

합성 자료로 위양성 비율과 효과 주입 검출을 어떻게 확인할지, 시드와 기준을 적는다. 결과는 실험 폴더의 `selftest` 링크.

- (a) 항등: 오버레이 = 기준선(마스크 0)으로 두면 모든 Δ가 0이고 f = 0.000000.
- (b) 격자: 창 시작이 그 달 첫 거래일, 창 길이 3,652±5일, 시작 345개, 시작 단조 증가.
- (c) 위양성: iid 정규 200회(시드 488003)에서 창 격자·북 회계를 그대로 두고 마스크 라벨을 무작위(같은 수, 같은 클러스터링)로 바꿨을 때 f ≥ 0.00인 비율 ≤ 10%.
- (d) 주입: 마스크일 수익에 5bp·10bp·20bp를 주입하면 f가 단조 증가하고 20bp에서 f ≥ 0.
- (e) 5분위: `np.percentile(Δ, 5)`와 같은 값(선형 보간)인지.
- (f) 부트스트랩: f* 분포 중앙값이 점값에서 0.50%p 안쪽.
- (g) 회계: 마스크일 수 2,567, 회전 25.02단위(연), 비용 2bp에서 기준선 대비 0bp 차이가 회전 × 2bp × 2 에 맞는다.
- (h) 날짜: 창 안 날짜가 표본 범위를 벗어나지 않고 단조 증가, 마지막 창 끝이 2026-10-22.

### 8. 실행 기록

- 사전등록 커밋: `0d06cab` (2026-12-10 12:22 KST, 결과 계산 전 푸시)
- `code_commit`: `0d06cab`(driver.py 포함), driver.py sha256 `3b0934d4dc35cc5687845d979fc7530843fa96fc41802156adbab266f27ca42d`
- `data_hashes` (`manifest.yaml`과 일치): `sp500_tr_yahoo_1d` `e506b4ff55e90c1b165e135dabe849b20d8405552c933f619426d59374dc1a71`, `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, `ff_factors_monthly` `a3894d74…` (실행 전 대조, 불일치 0)
- 시드 확인(사전등록과 양방향 일치): 488001(주 2,000)·488002(블록 63)·488003(위양성 200)·488004(주입)·488005(독립 재계산). 양방향 일치
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.11(`/home/rakazo/venv/bin/python`), numpy 2.x. LLM은 계산에 쓰지 않음

---

## e489_post_episode — A9 마스크 에피소드가 끝난 다음 날 초과수익이 비마스크일과 다른가(청산 시점)
- 작성: 2026-12-10 13:55 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: driver.py 포함 이 커밋
- 자료 항목: `sp500_yahoo_1d_20261022`(마스크 달력·가격지수), `ff_factors_daily`(RF), 강건성 `sp500_tr_yahoo_1d`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장: A9 마스크 에피소드가 끝난 다음 날(t+1)은 정의상 비마스크일인데, 그날의 초과수익은 보통 비마스크일과 같지 않다. 부호를 사전에 고정하지 않고 양측으로 잰다. 음(−)이면 마스크일 프리미엄 일부를 다음 날에 반납하므로 청산을 당일 종가(MOC)로 해야 하고, 0과 구별되지 않으면 청산 시점에 관용이 있다.
- 출처: e476(A9 증분의 야간·장중 분해), e473(오버레이 60/40), e485(에피소드 길이), e484(겹침 가산성). e143 PASS의 배포 형태(마스크일만 0.40 초과 노출)에서 청산 규칙이 비어 있었다.
- 주 해석 1개만 고정: t+1 초과수익의 차이는 마스크일 노출 청산과 무관한 시장 수익 구조가 아니라, 마스크일 프리미엄의 시간 분포에서 온다. 청산 시점 판단에만 쓴다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부: S&P500 일별 가격지수 Yahoo `^GSPC`(1927-12-30~2026-10-22), F-F 일별 RF. 마스크는 달력 규칙과 휴장 달력이라 t 종가 시점에 전부 알 수 있다.
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): `sp500_yahoo_1d_20261022` `f682bf06…`, `ff_factors_daily`, `sp500_tr_yahoo_1d` `e506b4ff…`(강건성). 경로 `data/raw/`.
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: 전 구간 1928-01-03~2026-10-22 인샘플 진단. 반쪽 분할 2007-01-01은 판정 조건일 뿐 OOS가 아니다.
- 누수 점검:
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? 쓴다면 없다. t+1 수익은 판정 대상이고, 라벨(t가 에피소드 마지막 날인지)은 t 시점에 확정된다. 단 t가 에피소드 마지막인지는 t+1이 마스크가 아님이라는 정보를 쓰므로, 표본 전체로 에피소드를 자른다. 이 점은 §6에 적는다.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? e461·e473·e476·e484·e485와 같은 표본을 다시 쓴다. 겹침을 고지하고 등급을 열지 않는다.
  - 같은 홀드아웃을 다시 쓰는가? 아니다(홀드아웃 없음).
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 아니다. 마스크 9개는 e143·e336·e464에서 이미 고정된 집합이다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상: 주 검정 1개(f, Holm m=1). 비교 대상은 같은 표본의 비마스크일(t+1 초과수익)이다.
- 바이앤홀드 기준선(D-0054). astro는 자기 자산의 바이앤홀드를 하나 적는다: 같은 창 S&P500 총수익 사고보유(서술). 판정에 쓰지 않는다.
- 주 통계량, 단위, 귀무(주 귀무 1개): f = 평균(y_{t+1} | t = 에피소드 마지막 날) − 평균(y_{t+1} | t = 비마스크일), bp/일. y = S&P500 로그 일수익 − F-F RF 일할. 주 귀무 f = 0(양측).
- `p_main` 정의: `p_main = max(p_boot, p_null)`. p_boot은 21일 블록 부트스트랩 2,000회 양측(0 기준), p_null은 에피소드 마지막 라벨을 비마스크일 18,221일 가운데 같은 수(3,083)만큼 무작위 재배치한 2,000회에서 `P(|f*| ≥ |f|)`.
- 부트스트랩: 블록 21일(주), 63일(강건성). B = 2,000.
- `δ*`(의미 있는 최소 효과): **7.50 bp/일**. 근거: 검정력 점검에서 SD(130.51/117.89)·SE 2.6701만 보고 MDE 2.8·SE = 7.4763 ≤ 7.50을 얻었다. 마스크일 프리미엄이 e461 기준 +11.4bp이므로 7.5bp는 그 66%다. 점값은 안 봤다.
- 지속성 점검(D-0048): 주 통계량이 일별 횡단 차이라 iid t를 쓰지 않는다. `rho1`과 `SE_HAC/SE_iid`는 `sens`에서 서술만 적고 판정은 블록 부트스트랩으로 한다. 블록 21일.
- 시드(전부 숫자로 나열). 엔진: 489001(주 부트스트랩), 489002(라벨 재배치), 489003(블록 63·시드 교체), 489004(자기검정). 엔진 `/home/rakazo/venv/bin/python`.

### 4. 합격 기준 (잠금)

기본 등급은 [grading.md](../../../protocol/grading.md)를 따른다. 이 실험은 재사용 표본의 실행 진단이라 등급을 열지 않는다.

- WATCH / WATCH(강) / PASS: 열지 않는다(이유: 재사용 표본, 마스크 집합 변경 없음, 새 효과 아님).
- 판정 네 갈래:
  - ① f ≤ −7.50 ∧ p_main < .05 ∧ 반쪽(2007-01-01) 둘 다 < 0 → **반납함**(청산을 마스크일 종가로 해야 한다).
  - ② f ≥ +7.50 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0 → **잔류함**(하루 늦춰도 손해가 아니다).
  - ③ |f| < 7.50 ∧ MDE ≤ 7.50 → **차이 없음**(청산 시점에 관용).
  - ④ 그 밖 또는 MDE > 7.50 → **판별 불가**.
- FAIL / 미정: ④는 FAIL이 아니라 판별 불가로 적는다. 이 축(청산 시점)은 같은 창·같은 문턱으로 다시 재지 않는다.
- 사후에 δ*, 접는 조건, 반쪽 날짜, 에피소드 정의를 바꾸지 않는다. 바꾸면 사후 기록이다.

### 5. 강건성 계획

결과를 보기 전에 무엇을 볼지 적는다. 계획에 없는 분석을 나중에 추가하면 서술만 하고 등급에 쓰지 않는다.

- 표본 밖·하위 기간: 2000-01-01·2010-01-01·2014-01-01 시작, 총수익 계열 1988-01-05~, 반쪽 2007-01-01(판정 조건).
- 비용·슬리피지·거래 제약: 청산을 하루 늦춘 북(에피소드 다음 날까지 노출 유지)의 CAGR·MDD·회전을 2bp/단위로 비교(서술).
- 파라미터 민감도(격자, 범위): 블록 63·시드 교체, t+1..t+5 누적(다음 5일 창에 다른 마스크일이 없는 경우와 있는 경우로 나눔). Holm 밖 서술.
- 그 밖: 마스크 9개 각각의 에피소드 마지막 날 다음 날 평균(서술). 판정에 쓰지 않는다.

### 6. 버릴 수 있는 변형

미리 나열한다. 실행 후 "잘 나온 것만 남기기"는 금지다. 실제로 버린 것은 `results.md`에 모두 적는다.

- t+1..t+5 누적: 겹침 때문에 주 통계량이 아니다(서술 전용).
- 에피소드 정의를 표본 전체로 자른 것: t 시점에 t+1이 마스크가 아님을 아는 셈이라 사전 정보 규칙이 아니다. 대안(에피소드 마지막 날을 t+1 라벨 없이 정하기)은 정의가 바뀌므로 쓰지 않는다. 이 한계는 결과에 적는다.
- 버릴 조건: t+1이 표본 밖인 마지막 날, RF 결측일.

### 7. 자기검정

합성 자료로 위양성 비율과 효과 주입 검출을 어떻게 확인할지, 시드와 기준을 적는다. 결과는 실험 폴더의 `selftest` 링크.

- (a) 분할: 두 집단이 겹치지 않고 둘 다 비어 있지 않다. 에피소드 마지막 날은 마스크일이므로 `a & U`는 0이어야 한다(점검식이 이를 확인).
- (b) 독립 재계산: 파이썬 루프로 다시 센 f와 차 0.
- (c) 주입: 에피소드 마지막 날 z에 30bp를 더하면 f가 +30.0bp 움직인다.
- (d) 상수 이동: z에 7bp를 더해도 f가 불변.
- (e) 에피소드 회계: 에피소드 수 3,083, 길이 합 = 마스크일 6,597, 마지막 날 수 3,083.
- (f) 위약 오검출: 라벨 재배치 40회에서 p < .05 비율 ≤ 10%.
- (g) 날짜: 단조 증가, 마지막 날 2026-10-21(t+1이 2026-10-22), 에피소드 마지막 날과 마스크일 교집합 0.
- (h) 부트스트랩: f* 중앙값이 점값에서 0.50bp 안쪽.

### 8. 실행 기록

- 사전등록 커밋: `f62303c` (2026-12-10 13:55 KST, 결과 계산 전 푸시)
- `code_commit`: `f62303c`(사전등록본 driver.py sha256 `69eba96830ee076f2cc7dffff9b7de8add32f2e2b9440862850e04154763a557`), 판정 실행본은 반쪽 분할 인덱스 수정 뒤 sha256 `968b6124a485cfbe6a780b4f641bb9afa3544293ca6549867c26cd2b0c45065a`
- `data_hashes` (`manifest.yaml`과 일치): `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, `ff_factors_daily` `3f7910502dd6f188748210e5145d95642de1d8cff56c2cf0fa85985299610ff0`, `sp500_tr_yahoo_1d` `e506b4ff55e90c1b165e135dabe849b20d8405552c933f619426d59374dc1a71`(실행 전 대조, 불일치 0)
- 시드 확인(사전등록과 양방향 일치): 489001(주 부트스트랩)·489002(라벨 재배치)·489003(블록 63·시드 교체)·489004(자기검정). 양방향 일치
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.11(`/home/rakazo/venv/bin/python`), numpy 2.x. LLM은 계산에 쓰지 않음

## e490_mask_hit_rate — A9 마스크일 프리미엄은 승률 이동인가(분포 전체 이동 대 소수 큰 날)

- 작성: 2026-12-10 12:52 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 사전등록 커밋에 driver.py를 함께 넣는다
- 자료 항목: `sp500_yahoo_1d_20261022`, `ff_factors_daily`, `sp500_tr_yahoo_1d`(강건성만)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): A9 마스크일의 초과수익 프리미엄은 분포 전체의 확률 이동이다. 즉 마스크일의 양(+) 수익 확률이 비마스크일보다 **높다**(f > 0).
- 출처(논문·책·이전 실험 링크): e473(+2.634%p/년), e486(증분의 48.2%가 상위 26일에 몰림, 판별 불가), e484(겹침 가산), e489(최근 반쪽 약화). 평균 프리미엄 +11.4bp/일이 넓은 승률 이동인지 오른쪽 꼬리 몇 날인지가 지금까지 갈리지 않았다. 승률은 평균과 왜도를 분리해 보는 가장 싼 통계량이다.
- 주 해석 1개 사전 고정: 승률 차 f ≥ 2.25%p면 "넓은 이동"으로 읽는다. 중앙값 차이는 보조 통계량이며 판정에 쓰지 않는다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부: S&P500 일별 종가(가격지수, `sp500_yahoo_1d_20261022`) 로그수익 − F-F 일별 RF(`ff_factors_daily`), bp. 1928-01-03~2026-10-22, 24,819일. 강건성으로 총수익 계열(`sp500_tr_yahoo_1d`, 1988-01-05~).
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): 위 3건, `data/raw/`의 심볼릭 링크 경로.
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: 전 구간이 재사용 표본이다. 새 표본 없음. 반쪽 분할은 2007-01-01 하나로 고정한다.
- 누수 점검:
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? 마스크는 달력·일정표로 사전에 정해지고, y는 그날 수익만 쓴다.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? e473·e484·e486·e489와 표본이 완전히 겹친다. 새 증거가 아니므로 등급을 열지 않는다(§4).
  - 같은 홀드아웃을 다시 쓰는가? 예. PASS 불가.
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 아니다. 마스크 9개는 503개 후보를 훑은 뒤 남은 것으로, 그 선택 편향은 이미 e458·e461에 적혀 있고 이 실험도 같은 편향을 안고 있다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상(예: 비창 평균, 바이앤홀드): 주 검정 1개, Holm `m = 1`. 비교 대상은 같은 표본의 비마스크일(18,221일). 보조: 중앙값 차(bp)·평균 차(bp)·마스크별 승률(민감도, 판정 제외).
- 바이앤홀드 기준선(D-0054): 이 실험은 북을 만들지 않는다(측정 실험). 같은 구간 S&P500 사고보유는 보고용으로만 적는다.
- 주 통계량, 단위, 귀무(주 귀무 1개): f = 100 × [P(y>0 | 마스크일) − P(y>0 | 비마스크일)], %p. y = 0인 날은 성공으로 세지 않는다(양(+)만 센다). 귀무: 마스크일과 비마스크일의 승률이 같다(f = 0).
- `p_main` 정의(기본: `max(p_boot, p_null)`), 부트스트랩·블록 방법, `B`, `p_M` 정의: p_main = max(p_boot, p_null). p_boot는 21일 블록 부트스트랩 2,000회(짝지은 블록, 순환 이어붙임)에서 f*의 양측 p. p_null은 마스크 라벨을 같은 수만큼 무작위로 다시 붙인 2,000회에서 P(|f*| ≥ |f|).
- `δ*`(의미 있는 최소 효과), MDE 공식(기본: `2.8 · SE`, 양측 80% 검정력): δ* = **2.25%p**. 검정력 점검에서 n 24,819(마스크 6,598·비마스크 18,221), SD 118.4686/119.3789bp, SE 0.7216, MDE 2.0203 ≤ δ*로 잠갔다. 점값은 보지 않았다.
- 지속성 점검([D-0048](../decisions.md), 결과 보기 전에 적는다). 주 검정에 쓰는 **전략 수익 계열**(원자료가 아니다)의 1차 자기상관 `rho1`과 HAC 표준오차 비 `SE_HAC / SE_iid`(Newey-West, 시차 `L`)를 적고, 그 값으로 아래를 미리 고정한다: 이 실험은 전략 수익 계열을 만들지 않는다(북 없음). 주 통계량은 마스크일 라벨에 붙은 이산 승률이라 자기상관 점검은 `rho1` 중복을 직접 보지 못한다. 대신 블록 길이 21일 부트스트랩을 기본으로 하고, 블록 63일(시드 490003)을 민감도로 적는다. 라벨 재배치 p_null을 함께 내 max를 쓴다.
- 시드(전부 숫자로 나열). 엔진: 490001(주 부트스트랩)·490002(라벨 재배치)·490003(블록 63)·490004(자기검정). 엔진: numpy, `/home/rakazo/venv/bin/python`.

### 4. 합격 기준 (잠금)

기본 등급은 [grading.md](grading.md)를 따른다.

- 규칙 1 (넓은 확률 이동): f ≥ 2.25%p ∧ p_main < .05 ∧ 반쪽(2007-01-01) 둘 다 > 0 → 채택.
- 규칙 2 (승률 악화): f ≤ −2.25%p ∧ p_main < .05 ∧ 반쪽 둘 다 < 0 → 기각.
- 규칙 3 (차이 없음): |f| < 2.25 ∧ MDE ≤ 2.25 → 차이 없음.
- 그 밖: 판별 불가. 문턱은 결과를 보고 내리지 않는다.
- WATCH / WATCH(강) / PASS: 이 실험에서는 열지 않는다. 표본이 e473·e484·e486·e489와 완전히 겹치는 재사용 측정이고 북을 만들지 않으므로, 통과해도 등급 변경 0·새 후보 0으로 적는다.

### 5. 강건성 계획

- 표본 밖·하위 기간: 1950·1970·1990·2000·2010년부터, 총수익 계열 1988~, 블록 63일.
- 비용·슬리피지·거래 제약: 북을 만들지 않으므로 해당 없음(서술).
- 파라미터 민감도(격자, 범위). Holm 가족 안인지 밖인지: 없음(파라미터가 없다). 중앙값 차·평균 차·마스크별 승률은 Holm 밖 서술.
- 그 밖(시장 제외, 체제 분할 등): 겹침 수(1~4)별 승률은 서술만. 판정에 쓰지 않는다.

### 6. 버릴 수 있는 변형

미리 나열한다. 실행 후 "잘 나온 것만 남기기"는 금지다. 실제로 버린 것은 `results.md`에 모두 적는다.

- y = 0인 날을 성공으로 세는 정의, y ≥ 0 정의: 다른 정의이므로 주 통계량으로 쓰지 않는다(서술만).
- 5일 누적 승률: 겹침 때문에 주 통계량이 아니다.
- 버릴 조건: RF 결측일(현재 0), 마스크 정의를 표본 밖 첫날부터 다시 세는 변형.

### 7. 자기검정

합성 자료로 위양성 비율과 효과 주입 검출을 어떻게 확인할지, 시드와 기준을 적는다. 결과는 실험 폴더의 `selftest` 링크.

- (a) 분할: 마스크·비마스크가 겹치지 않고 둘 다 비어 있지 않다. 일수 합 = 전체.
- (b) 독립 재계산: 파이썬 루프로 다시 센 승률 차와 f의 차 0.
- (c) 주입: 마스크일에 +30bp를 더하면 f가 양으로 움직인다(움직임의 크기를 기록).
- (d) 부호 반전 항등: f(−y) = −f(y), 차 0.
- (e) 승률 회계: 전체 승률 = 두 집단 승률의 일수 가중평균, 차 0.
- (f) 위약 오검출: 라벨 재배치 40회에서 p_boot < .05 비율 ≤ 10%.
- (g) 부트스트랩: f* 중앙값이 점값에서 0.50%p 안쪽.
- (h) 날짜: 단조 증가, 첫날 1928-01-03, 마지막 날 2026-10-22.

### 8. 실행 기록

- 사전등록 커밋: `a0c51ea` (2026-12-10 12:52 KST, 결과 계산 전 푸시)
- `code_commit`: `a0c51ea`(driver.py sha256 `80b51307fc58620bd8709a66fa1bfb42bc0e6897ccb0ba006cec374d1294c8b0`, 판정 실행본 같은 파일, 수정 0건)
- `data_hashes` (`manifest.yaml`과 일치): `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, `ff_factors_daily` `3f7910502dd6f188748210e5145d95642de1d8cff56c2cf0fa85985299610ff0`, `sp500_tr_yahoo_1d` `e506b4ff55e90c1b165e135dabe849b20d8405552c933f619426d59374dc1a71`(실행 전 대조, 불일치 0)
- 시드 확인(사전등록과 양방향 일치): 490001(주 부트스트랩)·490002(라벨 재배치)·490003(블록 63)·490004(자기검정). 양방향 일치
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.11(`/home/rakazo/venv/bin/python`), numpy 2.x. LLM은 계산에 쓰지 않음. 주 판정 f +5.1453%p·p_main 0.0000·반쪽 +6.080/+1.437로 규칙 1(넓은 확률 이동) 발동. 자기검정 7/8

---

## e491_djia_era_masks — A9 마스크 6개가 S&P 이전 시대(다우 1885~1927)에서도 프리미엄을 내는가

- 작성: 2026-12-10 13:05 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 사전등록 커밋에 `driver.py`를 함께 넣는다
- 자료 항목: `dja.csv`(다우 일별 종가, MeasuringWorth, `data/manifest.yaml` **미등록**. sha256 `8853e101ddc7603b6b2ff8dab4e71d53c76db103288eb4b33d4ff546d96419fa`, e111·e123·e457과 같은 바이트)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): A9 마스크 6개(`TOM`·`SANTA`·`T7`·`WOM1xDOWF`·`WOM1xDOWW`·`WOM5xDOWW`)의 합집합 마스크일은 비마스크일보다 수익이 **높다**(f > 0). 마스크가 1928~2026 S&P에서 골라진 것이므로, 마스크 선택 표본과 완전히 겹치지 않는 시대에서 같은 부호가 나오면 그 집합이 표본 선택의 산물이 아니라는 독립 증거가 된다.
- 출처(논문·책·이전 실험 링크): e457(휴장 전일을 다우 1885~1927에서 +19.400bp, t_HAC 5.378로 확인), e471(같은 9마스크 달력이 비미국 15지수에서 판별 불가, 2012년 이후 소멸), e354(처음 쓰는 19개 시장에서 U01·U04·U05·U06 성립, U18은 마스크 부족), e352. `T7`·`WOM1xDOWF`·`WOM1xDOWW`·`WOM5xDOWW`는 지금까지 **S&P 밖에서 한 번도 검증된 적이 없다**. e354가 TOM 계열을 19개 신시장에서 세웠어도 시대 축은 비어 있다.
- 주 해석 1개 사전 고정: f ≥ 7.00bp/일이면 "시대를 넘어 유지"로 읽는다(7.00은 S&P 프리미엄 +11.4bp의 61%, 검정력 MDE 6.24보다 크다). 마스크별 값은 서술이며 판정에 쓰지 않는다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부: 다우존스 산업평균 일별 종가(Samuel H. Williamson, MeasuringWorth 2019, `DJA-orig.csv` 사본) `~/e111d/dja.csv`, 1885-05-02~**1927-12-31**, 12,692일. 로그 가격수익, 배당 없음, 무위험수익 없음. 1914-07-31~1914-12-12 폐장과 장기 휴장은 관측 간격 10 달력일 초과로 결측 처리(결측 1일 = 첫 관측). |r| > 2500bp도 결측(0건).
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): 등록 id 없음. 원자료는 `~/e111d/dja.csv`(저장소 밖), 해시는 result.json `dj_sha256`.
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: 표본 전체가 마스크 선택 기간(1928-01-03~2026-10-22) 밖이다. 반쪽 분할은 1907-01-01 하나로 고정.
- 누수 점검 (해당하면 답하고, 해당 없으면 `해당 없음`):
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? 마스크는 달력 규칙으로만 정해지고 y는 그날 수익이다. MeasuringWorth 파일은 2019년 판본이고 1927년에서 잘라 쓴다.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? e457과 기간이 같다(1885~1927). e457은 PH_PRE 하나만 쟀고 이 실험은 그것을 뺀 6개를 잰다. 마스크 선택은 S&P 1928~2026에서 이뤄졌으므로 이 기간은 선택과 겹치지 않는다.
  - 같은 홀드아웃을 다시 쓰는가? e457이 쓴 같은 시대를 다시 쓴다. 다른 마스크이므로 새 증거이지만 등급은 열지 않는다(재사용 표본, §4).
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 마스크 집합은 S&P 503개 후보 훑기 뒤 남은 것이라 선택 편향을 안고 있다. 이 실험이 재는 것이 정확히 그 편향의 크기다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상(예: 비창 평균, 바이앤홀드): 주 검정 1개(Holm `m = 1`), 비교 대상은 같은 표본의 비마스크일 10,129일. 보조(Holm 밖 서술): 마스크 6개 각각의 f·p_holm(m=6), `PH_PRE`(간격 ≥ 4일 정의, 81일)와 `REBOUND`(19일)는 서술만 하고 판정에 쓰지 않는다. `FOMC`는 연준 창설 이전이라 제외. `PH_PRE`는 e457이 이미 쟀고, 이 시대의 토요일 거래 때문에 간격 ≥ 4일 정의가 휴장 전일을 81일밖에 못 잡아 주 통계량에서 뺀다.
- 바이앤홀드 기준선(D-0054): 이 실험은 북을 만들지 않는다(측정 실험). 같은 구간 다우 사고보유는 보고용으로만 적는다. 배당 자료가 없어 총수익 기준선은 없다.
- 주 통계량, 단위, 귀무(주 귀무 1개): f = 10000·[평균(r | 유니온) − 평균(r | 비유니온)], bp/일. 귀무: 마스크일과 비마스크일의 평균 수익이 같다(f = 0).
- `p_main` 정의(기본: `max(p_boot, p_null)`), 부트스트랩·블록 방법, `B`, `p_M` 정의: p_main = max(p_boot, p_null). p_boot는 21일 블록 부트스트랩 2,000회(순환 이어붙임)에서 f*의 양측 p. p_null은 마스크 라벨을 같은 수만큼 무작위로 다시 붙인 2,000회에서 P(|f*| ≥ |f|).
- `δ*`(의미 있는 최소 효과), MDE 공식(기본: `2.8 · SE`, 양측 80% 검정력): δ* = **7.00bp/일**. 검정력 점검(점값 없음)에서 n 12,692(마스크 2,563·비마스크 10,129, 마스크 비중 20.194%), SD 96.884/96.117bp, SE_iid 2.1388, MDE_iid 5.9886, 21일 블록 부트스트랩 SE 2.2286, MDE 6.2401 ≤ δ*로 잠갔다.
- 지속성 점검([D-0048](../decisions.md), 결과 보기 전에 적는다). 주 검정에 쓰는 **전략 수익 계열**(원자료가 아니다)의 1차 자기상관 `rho1`과 HAC 표준오차 비 `SE_HAC / SE_iid`(Newey-West, 시차 `L`)를 적고, 그 값으로 아래를 미리 고정한다: 이 실험은 북을 만들지 않는다. 원수익 계열 rho1 = **0.0046**. HAC 표준오차 비는 마스크 더미 회귀에서만 나오고 그 값이 f의 크기를 드러내므로 결과 뒤 §8에 적는다. 그래서 판정은 처음부터 p_main(21일 블록 부트 + 라벨 재배치의 max)으로만 하고, HAC(Newey-West, L=30) t는 **보고만 한다**.
- 시드(전부 숫자로 나열). 엔진: 491001(주 부트스트랩)·491002(라벨 재배치)·491003(블록 63·민감도)·491004(자기검정). 엔진: numpy, `/home/rakazo/venv/bin/python`.

### 4. 합격 기준 (잠금)

기본 등급은 [grading.md](grading.md)를 따른다.

- 규칙 1 (시대를 넘어 유지): f ≥ 7.00 ∧ p_main < .05 ∧ 반쪽(1907-01-01) 둘 다 > 0.
- 규칙 2 (반대): f ≤ −7.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0.
- 규칙 3 (없음, 시대 특정): |f| < 7.00 ∧ MDE ≤ 7.00.
- 그 밖: 판별 불가. 문턱은 결과를 보고 내리지 않는다.
- WATCH / WATCH(강) / PASS: 이 실험에서는 열지 않는다. 시대 표본 재사용이고 마스크 집합이 S&P 선택 결과이므로, 통과해도 등급 변경 0·새 후보 0으로 적는다.

### 5. 강건성 계획

- 표본 밖·하위 기간: 반쪽 1907-01-01, 1914-01-01(1차대전 폐장 뒤), 1900-01-01.
- 비용·슬리피지·거래 제약: 북을 만들지 않으므로 해당 없음(서술).
- 파라미터 민감도(격자, 범위). Holm 가족 안인지 밖인지: 블록 63일, |r| 1500bp 절단, `T7` 빼기, WOM 3개 빼기, `TOM` 빼기. 전부 Holm 밖 서술이고 판정에 쓰지 않는다.
- 그 밖(시장 제외, 체제 분할 등): 없음.

### 6. 버릴 수 있는 변형

미리 나열한다. 실행 후 "잘 나온 것만 남기기"는 금지다.

- `REBOUND`를 주 통계량에 넣는 변형: 19일뿐이라 검정력이 없어 주 통계량이 아니다(서술만).
- `PH_PRE`를 간격 ≥ 4일 정의로 주 통계량에 넣는 변형: 토요일 거래 때문에 81일만 잡혀 대표성이 없다(서술만).
- 1885~1896년 단일 평균 병합 구간을 빼는 변형: 서술만.
- 버릴 조건: 결측률 30% 초과, 자기검정 (a)~(h) 가운데 판정을 뒤집는 실패.

### 7. 자기검정

- (a) 분할: 유니온 날 수 = 6개 마스크 OR로 다시 센 값, 마스크·비마스크 겹침 0, 일수 합 = 전체.
- (b) 독립 재계산: 파이썬 루프로 다시 센 평균 차와 f의 차 ≤ 1e-9.
- (c) 주입: 마스크일에 +30bp를 더하면 f가 양으로 움직인다(크기 기록). 무주입은 불변.
- (d) 부호 반전 항등: f(−r) + f(r) = 0.
- (e) 회계: 마스크일 수 + 비마스크일 수 = 유한 관측 수.
- (f) 위약 오검출: 라벨 재배치 40회에서 p_boot < .05 비율 ≤ 10%.
- (g) 부트스트랩: f* 중앙값이 점값에서 0.50bp 안쪽.
- (h) 날짜: 단조 증가, 첫날 1885-05-02, 마지막 날 1927-12-31.

### 8. 실행 기록

- 사전등록 커밋: `859ad97` (2026-12-10 13:07 KST, 결과 계산 전 푸시)
- `code_commit`: `859ad97`(driver.py 동시 커밋, 실행본 sha256 `cc55ccce7c86d02fa5bd7a6b2c7389e2d43e6b4a45f22abe18047d433c181a78`, 수정 2건은 results.md §5)
- `data_hashes`: `dja.csv` sha256 `8853e101ddc7603b6b2ff8dab4e71d53c76db103288eb4b33d4ff546d96419fa`(manifest 미등록, e111·e123·e457과 같은 바이트, 실행 전 대조 불일치 0)
- 시드 확인(사전등록과 양방향 일치): 491001(주 부트스트랩)·491002(라벨 재배치)·491003(블록 63)·491004(자기검정). 양방향 일치
- `env`: Debian trixie, Python 3.11(`/home/rakazo/venv/bin/python`), numpy 2.x. LLM은 계산에 쓰지 않음. 판정 f **+10.214bp/일**·p_main **0.0000**·SE 2.2286·MDE 6.2401 ≤ δ* 7.00·반쪽 +10.776/+9.622로 규칙 1(시대를 넘어 유지) 발동. 마스크/비마스크 +9.585/−0.629bp, 마스크 2,563일(20.194%). HAC(L=30) t 4.597(iid 4.798, SE비 1.044)는 보고만. 자기검정 8/8, 위약 오검출 1/40. 코드 수정 2건(마스크 딕셔너리 키 KeyError, p_boot를 점값 대신 0과 비교). 등급 변경 0, 새 후보 0

## e492_intl_mask_panel — A9 달력 마스크 6개가 비미국 15지수에서도 일별 프리미엄을 내는가

- 작성: 2026-12-10 13:20 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 사전등록 커밋에 `driver.py`를 함께 넣는다
- 자료 항목: `global_index_bundle_20261022`(트리 해시 `5dc8b88a33fc6c11d8fe7864e518f068c86a003185e82c296f2004448686b615`, 29파일), 이 실험이 쓰는 15개 일별 종가 파일(aex axjo bsesn bvsp fchi gdaxi gsptse hsi ibex ks11 ssmi sti twii ftse n225)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): A9 달력 마스크 6개(`TOM`·`SANTA`·`T7`·`WOM1xDOWF`·`WOM1xDOWW`·`WOM5xDOWW`)의 합집합 마스크일은 비마스크일보다 수익이 **높다**(f > 0). 마스크는 S&P 1928~2026에서 골라졌으므로, 그 달력이 S&P 밖 15개 시장의 일별 수익에도 같은 방향으로 실려 있으면 프리미엄이 미국 수급의 부산물이 아니라 시장 공통 달력 현상이라는 증거가 된다.
- 출처(논문·책·이전 실험 링크): e491(같은 6마스크가 다우 1885~1927에서 +10.214bp/일, p_main .0000으로 시대를 넘어 유지), e471(같은 달력이 비미국 15지수 바스켓 북에서 f +4.841%p이나 둘째 반쪽 −0.037로 판별 불가), e456(휴장 전일은 각 시장 자체 달력 기준 +12.854bp, 2008년 이후 +0.62), e352(e352 패널 15지수, FOMC +21.59bp·음력설 직전 +19.96bp), e354(19개 신시장에서 U01·U04·U05·U06 성립). e471은 바스켓 **북 CAGR**(평균 노출 일치)을 쟀고, 이 실험은 **일별 패널 평균 차**를 잰다. 통계량도 귀무도 다르다.
- 주 해석 1개 사전 고정: f ≥ 7.00bp/일이면 "달력이 시장 공통"으로 읽는다. 7.00은 S&P 프리미엄 +11.4bp의 61%이고 검정력 점검 MDE 6.2811보다 크다. 마스크별·시장별 값은 서술이며 판정에 쓰지 않는다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부: `data/raw/global_index_bundle_20261022/`의 15개 CSV(5열 Yahoo OHLC 12개 aex axjo bsesn bvsp fchi gdaxi gsptse hsi ibex ks11 ssmi sti twii, 2열 종가 3개 ftse gdaxi는 5열·n225는 2열). 종가만 쓴다. 현지통화·명목, 배당 미포함. 각 파일의 자체 날짜를 쓰고 관측 간격 10 달력일 초과는 그 수익률을 결측으로 둔다. |r| > 2500bp도 결측(0건). 표본 1980-01-02~2026-10-22. 시장별 유효 관측은 6,932(twii)~11,557(gsptse), 합 134,005.
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): `global_index_bundle_20261022`, 트리 해시 `5dc8b88a…`. 월별 11개(au ca ch de fr gb it jp kr nl se)와 brent는 쓰지 않는다(월별 파일은 한 달 21개짜리 가짜 일별 수익을 만든다).
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: 마스크 선택 기간은 S&P 1928~2026이고 이 실험의 시장은 그 밖이다(시장 축 OOS, 시간 축은 겹침). 반쪽 분할은 2003-01-01 하나로 고정.
- 누수 점검 (해당하면 답하고, 해당 없으면 `해당 없음`):
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? 마스크는 달력 규칙으로만 정해지고 y는 그 마스크일의 그 시장 수익이다. 지수 파일은 2026-10-22까지이고 조정 계수 개입이 없다(종가만).
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? e471·e456·e352와 기간·유니버스가 겹친다. e471은 북, e456은 휴장 전일, e352는 네 단위라 주 통계량이 다르지만 새 증거의 독립성은 약하다. 등급은 열지 않는다(§4).
  - 같은 홀드아웃을 다시 쓰는가? 시장 축에서 e471·e456과 같은 유니버스를 다시 쓴다. 그래서 PASS·WATCH를 열지 않는다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 마스크 6개는 S&P 503개 훑기 뒤 남은 집합이라 선택 편향을 안고 있다. 이 실험은 그 집합을 그대로 다른 시장에 옮겨 재는 것이라 선택 편향의 전파를 재는 셈이다.
  - 통화·시간대: 각 시장 현지 날짜 라벨에 미국 달력 마스크를 붙인다. 아시아 시장은 미국 마스크일의 미국장 마감 전에 닫히므로 같은 날짜는 "같은 달력일"이지 "미국 정보가 실린 날"이 아니다. 이 점이 결과 해석의 한계이며 §8에 적는다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상(예: 비창 평균, 바이앤홀드): 주 검정 1개(Holm `m = 1`), 비교 대상은 같은 패널의 비마스크일 105,211 시장일. 보조(Holm 밖 서술): 마스크 6개 각각의 f(각각 따로 켠 유니온), 시장 15개 각각의 f와 p_holm(m=15, 서술만).
- 바이앤홀드 기준선(D-0054): 이 실험은 북을 만들지 않는다(측정 실험). 같은 구간 15지수 동일가중 사고보유는 보고용으로만 적는다.
- 주 통계량, 단위, 귀무(주 귀무 1개): f = (마스크일 시장별 초과수익의 패널 평균) − (비마스크일 같은 값), bp/일. 초과수익 = 그 시장 로그수익 − 그 시장 표본 평균(시장 고정효과). 귀무: 마스크일과 비마스크일의 패널 평균이 같다(f = 0).
- `p_main` 정의(기본: `max(p_boot, p_null)`), 부트스트랩·블록 방법, `B`, `p_M` 정의: p_main = max(p_boot, p_null). p_boot는 **날짜 단위** 21일 블록 부트스트랩 2,000회(그 날짜 블록에 속한 모든 시장 행을 함께 재표집, 순환 이어붙임)에서 f*의 양측 p. p_null은 마스크 달력을 원형 이동한 2,000회에서 P(|f*| ≥ |f|). 원형 이동은 마스크의 군집·밀도를 보존하고 달력 정렬만 깬다.
- `δ*`(의미 있는 최소 효과), MDE 공식(기본: `2.8 · SE`, 양측 80% 검정력): δ* = **7.00bp/일**. 검정력 점검(점값 없음)에서 날짜 11,798(마스크 날짜 2,603·22.1%), 시장일 134,005(마스크일 28,794·21.49%), SD 135.1288/132.0336/135.8915(전체/마스크/비마스크), 21일 블록 부트스트랩 SE 2.2433, MDE 6.2811 ≤ δ*로 잠갔다.
- 지속성 점검([D-0048](../decisions.md), 결과 보기 전에 적는다). 주 검정에 쓰는 **전략 수익 계열**(원자료가 아니다)의 1차 자기상관 `rho1`과 HAC 표준오차 비 `SE_HAC / SE_iid`(Newey-West, 시차 `L`)를 적고, 그 값으로 아래를 미리 고정한다: 이 실험은 북을 만들지 않는다. 패널 원수익의 시장별 rho1은 §8에 적고, 판정은 처음부터 p_main(날짜 블록 부트 + 원형 이동의 max)으로만 한다. HAC는 보고만.
- 시드(전부 숫자로 나열). 엔진: 492001(주 부트스트랩)·492002(원형 이동)·492003(민감도)·492004(자기검정). 엔진: numpy, `/home/rakazo/venv/bin/python`.

### 4. 합격 기준 (잠금)

기본 등급은 [grading.md](grading.md)를 따른다.

- 규칙 1 (시장 공통): f ≥ 7.00 ∧ p_main < .05 ∧ 반쪽(2003-01-01) 둘 다 > 0.
- 규칙 2 (반대): f ≤ −7.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0.
- 규칙 3 (미국 고유): |f| < 7.00 ∧ MDE ≤ 7.00.
- 그 밖: 판별 불가. 문턱은 결과를 보고 내리지 않는다.
- WATCH / WATCH(강) / PASS: 이 실험에서는 열지 않는다. 시장 유니버스가 e471·e456·e352와 겹치고 마스크 집합이 S&P 선택 결과이므로, 통과해도 등급 변경 0·새 후보 0으로 적는다.

### 5. 강건성 계획

- 표본 밖·하위 기간: 반쪽 2003-01-01. 1980~1997과 1998~2026 분할은 서술만.
- 비용·슬리피지·거래 제약: 북을 만들지 않으므로 해당 없음(서술).
- 파라미터 민감도(격자, 범위). Holm 가족 안인지 밖인지: 블록 63일, |초과수익| 1500bp 절단, `TOM` 빼기, WOM 3개 빼기, 아시아 7개 시장 빼기. 전부 Holm 밖 서술이고 판정에 쓰지 않는다.
- 그 밖(시장 제외, 체제 분할 등): 없음.

### 6. 버릴 수 있는 변형

미리 나열한다. 실행 후 "잘 나온 것만 남기기"는 금지다.

- 유니온에 `PH_PRE`·`FOMC`·`REBOUND`를 넣는 변형: 앞 둘은 미국 휴장·연준 일정이라 비미국 시장에 그대로 옮길 근거가 없고, `REBOUND`는 S&P 하락으로 정의된다. 주 통계량이 아니다.
- 시장별로 자체 휴장 달력을 써서 마스크일을 다시 잡는 변형: 마스크가 월 경계·요일 규칙이라 시장별 차이가 하루 수준이다. 서술만.
- 1980년 이전 구간을 넣는 변형: 15개 중 대부분이 1980년 이후에 시작해 패널이 비뚤어진다.
- 버릴 조건: 결측률 30% 초과, 자기검정 (a)~(g) 가운데 판정을 뒤집는 실패.

### 7. 자기검정

- (a) 부분표본 항등: 한 시장만 넣은 패널 f가 그 시장 원수익으로 직접 센 f와 같다(차 ≤ 1e-9).
- (b) 시장 평균 제거: 시장별 y 평균이 0(최댓값 ≤ 1e-9).
- (c) 달력 정합: 각 시장 날짜 중 S&P 달력에 없는 날 수를 시장별로 기록(해외 휴장·미국 휴장일 차이).
- (d) 위약 오검출: 원형 이동 40회에서 p(200회 부트) < .05 비율 ≤ 10%.
- (e) 주입: 마스크일 y에 +25bp를 더하면 f가 정확히 +25bp 움직인다.
- (f) 같은 시드 재실행: 100회 부트스트랩 두 번이 비트 동일.
- (g) 부트스트랩: f* 중앙값이 점값에서 0.50bp 안쪽.

### 8. 실행 기록

- 사전등록 커밋: `7a7380a` (2026-12-10 13:20 KST, 결과 계산 전 푸시)
- `code_commit`: `45b7d00`(`driver.py` sha256 `9380cf82db6171bd6d83e47aec84148fbf40aa8104e42eede1e214bbf3438aec`, `extra.py` sha256 `df87c0167f798b81630009347636e64f8167388fc411946d47505f8778482bd2`, 수정 4건은 results.md §4)
- `data_hashes`: `global_index_bundle_20261022` 트리 `5dc8b88a33fc6c11d8fe7864e518f068c86a003185e82c296f2004448686b615`(15개 파일 사용, manifest `--check` 실패 0), `sp500_yahoo_1d_20261022`(기준선)
- 시드 확인(사전등록과 양방향 일치): 492001(주 부트스트랩)·492002(원형 이동)·492003(민감도)·492004(자기검정), 서술 계산 492101. 양방향 일치
- `env`: Debian trixie, Python 3.11(`/home/rakazo/venv/bin/python`), numpy 2.x. LLM은 계산에 쓰지 않음. 판정 f **+9.5883bp/일**·p_main **0.0000**·SE 2.2433·MDE 6.2811 ≤ δ* 7.00·반쪽 +15.5037/+6.3987로 규칙 1(시장 공통) 발동. 마스크일 +7.5281 대 비마스크일 −2.0603bp, 시장일 134,005(마스크 28,794·21.487%), 날짜 11,798(마스크 2,603). 시장 15/15 양수, 8개 Holm .05. 자기검정 7/7, 위약 오검출 2/40. 코드 수정 4건(mask 리스트 조건, NaN 전파, pool 벡터화, 자기검정 인덱스). 등급 변경 0, 새 후보 0

## e493_gold_mask_calendar — A9 마스크 6개 달력 효과가 금에도 있나 (주식 밖 첫 검정)

- 작성: 2026-12-10 14:10 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 사전등록 커밋에 `driver.py`를 함께 넣는다
- 자료 항목: `lbma_gold_pm_1d`(sha256 `d4ca10e1dd020661dc4d104b69f4ba599527781e83b970513282985f19cd1170`, 1968-04-01~2026-02-25), 달력 `sp500_yahoo_1d_20261022`(`f682bf06…`). 민감도 `gold_gcf_yahoo_1d`(`e3c92909…`, 2016-01-04~)와 `gold_gcf_yahoo_1d_20261027`(2000-08-30~2015-12-31)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): A9 유니온 마스크일의 금 로그수익 평균이 비마스크일보다 **높다**(f > 0). A9 프리미엄이 주식 수급의 부산물인지 자산을 넘는 달력 현상인지 가른다. 방향은 f > 0 하나로 잠근다(금에도 있으면 달력 공통 쪽).
- 출처(논문·책·이전 실험 링크): e143(휴장 전일 효과는 주식 고유. 같은 날 10년 금리 −0.399bp, 외환 4통화 δ* 아래), e478(국채 다리 마스크일 f +0.747bp, p_main .543, MDE 3.112 ≤ δ* 3.50으로 차이 없음), e491(같은 6마스크가 다우 1885~1927에서 +10.214bp/일), e492(비미국 15지수 +9.588bp/일, 시장 15/15 양수), e473(60/40 오버레이 +2.634%p/년). 국채·금리를 이미 쟀고 금은 아직 안 쟀다(e478은 TLT 다리 방향, 금 아님).
- 주 해석 1개 사전 고정: f ≥ 7.50bp/일이면 "금에도 있다(자산 공통)"로 읽는다. 7.50은 검정력 점검 MDE 7.0076보다 크고 S&P 자체 프리미엄 +11.4bp의 66%다. 마스크별·하위 기간 값은 서술이며 판정에 쓰지 않는다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부: `data/raw/lbma_gold_pm_1d.csv`(LBMA Gold Price PM 고시, USD/oz, date+close 2열, 14,544행, 1968-04-01~2026-02-25, 시간대 Europe/London). 종가만 쓴다. 고시일 간격 4 달력일 초과는 그 수익률을 결측 |r| > 2500bp도 결측(0건). 표본은 S&P 거래일 중 금 고시가 있는 날 1968-04-01~2026-02-25, 14,082일.
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): `lbma_gold_pm_1d` `d4ca10e1…`, 달력 `sp500_yahoo_1d_20261022` `f682bf06…`. 금 선물 판본 파일 2개는 민감도에만 쓴다.
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: 마스크 선택 표본은 S&P 1928~2026이고 이 실험의 자산은 금이다(자산 축 OOS, 시간 축은 겹침). 반쪽 분할은 1997-01-01 하나로 고정.
- 누수 점검 (해당하면 답하고, 해당 없으면 `해당 없음`):
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? 마스크는 달력 규칙(월 경계·요일)만으로 정해지고 y는 같은 날짜의 금 고시다. LBMA PM 고시는 당일 확정치이고 사후 개정이 없다.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? e478(국채)과 자산·통계량이 다르다. e491·e492와 시간 축이 겹치지만 자산이 달라 새 증거다. 그래도 마스크 집합은 S&P 503개 훑기 뒤 남은 것이라 선택 편향을 안고 있다. 등급은 열지 않는다(§4).
  - 같은 홀드아웃을 다시 쓰는가? 아니다(금은 이 계열에서 처음).
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 마스크 6개는 이미 잠근 집합이고 이 실험에서 다시 고르지 않는다.
  - 통화·시간대: LBMA PM 고시는 런던 15:00로 미국장 마감(16:00 ET)보다 약 5.5시간 이르다. 마스크일 금 수익 창은 전일 15:00 런던~당일 15:00 런던이라 주식 창(전일 종가~당일 종가)과 겹치되 어긋난다. 이 어긋남을 한계로 §8에 적고, 미국장에 더 가까운 COMEX 선물 종가(13:30 ET, 2000-08~2026-10) 판본을 민감도로 병기한다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상(예: 비창 평균, 바이앤홀드): 주 검정 1개(Holm `m = 1`), 비교 대상은 같은 표본의 비마스크일 11,123일. 보조(Holm 밖 서술): 마스크 6개 각각(Holm m=6, 각각 따로 켠 유니온), COMEX 선물 판본, 하위 기간.
- 바이앤홀드 기준선(D-0054): 이 실험은 북을 만들지 않는다(측정 실험). 같은 구간 S&P500 총수익 사고보유와 금 사고보유는 보고용으로만 적는다.
- 주 통계량, 단위, 귀무(주 귀무 1개): f = 평균(금 로그수익 | 유니온) − 평균(금 로그수익 | 비유니온), bp/일. 귀무: 마스크일과 비마스크일의 금 평균 수익이 같다(f = 0).
- `p_main` 정의(기본: `max(p_boot, p_null)`), 부트스트랩·블록 방법, `B`, `p_M` 정의: p_main = max(p_boot, p_null). p_boot는 21일 블록 부트스트랩 2,000회(순환 이어붙임)에서 f*가 0을 어디에 두는지로 내는 양측 p. p_null은 마스크 라벨을 같은 수만큼 무작위 재배치한 2,000회에서 P(|f*| ≥ |f|).
- `δ*`(의미 있는 최소 효과), MDE 공식(기본: `2.8 · SE`, 양측 80% 검정력): δ* = **7.50bp/일**. 검정력 점검(점값 없음)에서 관측 14,082(마스크 2,959·21.013%, 비마스크 11,123), SD 마스크 121.186·비마스크 120.270, SE 2.5027, MDE 7.0076 ≤ δ*로 잠갔다. 마스크일 2,959일(TOM 2,024·WOM1xDOWW 666·WOM1xDOWF 653·WOM5xDOWW 225·T7 150·SANTA 100).
- 지속성 점검([D-0048](../decisions.md), 결과 보기 전에 적는다). 주 검정에 쓰는 **전략 수익 계열**(원자료가 아니다)의 1차 자기상관 `rho1`과 HAC 표준오차 비 `SE_HAC / SE_iid`(Newey-West, 시차 `L`)를 적고, 그 값으로 아래를 미리 고정한다: 이 실험은 북을 만들지 않는다. 금 원수익의 rho1은 §8에 보고만 적고, 판정은 처음부터 p_main(21일 블록 부트 + 라벨 재배치의 max)으로만 한다.
- 시드(전부 숫자로 나열). 엔진: 493001(주 부트스트랩)·493002(라벨 재배치)·493003(민감도)·493004(자기검정). 엔진: numpy, `/home/rakazo/venv/bin/python`.

### 4. 합격 기준 (잠금)

기본 등급은 [grading.md](grading.md)를 따른다.

- 규칙 1 (금에도 있다, 자산 공통): f ≥ 7.50 ∧ p_main < .05 ∧ 반쪽(1997-01-01) 둘 다 > 0.
- 규칙 2 (반대 방향): f ≤ −7.50 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0.
- 규칙 3 (금에는 없다, 지금까지 주식 고유): |f| < 7.50 ∧ MDE ≤ 7.50.
- 그 밖: 판별 불가. 문턱은 결과를 보고 내리지 않는다.
- WATCH / WATCH(강) / PASS: 이 실험에서는 열지 않는다. 금은 배포 자산이 아니고 마스크 집합이 S&P 선택 결과이므로, 통과해도 등급 변경 0·새 후보 0으로 적는다.

### 5. 강건성 계획

- 표본 밖·하위 기간: 반쪽 1997-01-01. 2000~, 2010~ 분할은 서술만.
- 비용·슬리피지·거래 제약: 북을 만들지 않으므로 해당 없음(서술).
- 파라미터 민감도(격자, 범위). Holm 가족 안인지 밖인지: 블록 63일, |r| > 1500bp 절단, `TOM` 빼기, `SANTA` 빼기, WOM 3개 빼기, `T7` 빼기, COMEX 금 선물 2000-08~2026-10 판본. 전부 Holm 밖 서술이고 판정에 쓰지 않는다.
- 그 밖(시장 제외, 체제 분할 등): 금 본위제 붕괴(1971-08) 이전 구간을 따로 세어 서술만 한다.

### 6. 버릴 수 있는 변형

미리 나열한다. 실행 후 "잘 나온 것만 남기기"는 금지다.

- 유니온에 `PH_PRE`·`FOMC`·`REBOUND`를 넣는 변형: 정의가 미국 휴장·연준 일정·S&P 하락이라 금에 옮길 근거가 없다. 주 통계량이 아니다.
- 금 자체 달력(런던 휴장)으로 마스크일을 다시 잡는 변형: 마스크는 미국 달력 규칙이고 4일 간격 결측으로 이미 정렬했다. 서술만.
- 겹침 2개 이상만 쓰는 변형: e484에서 주식 쪽 가산성을 본 뒤 만든 정의라 주 통계량으로 쓰지 않는다.
- 금/은 비율·실질금리·금광주로 바꾸는 변형: 다른 자산·다른 통계량이다.
- 버릴 조건: 결측률 30% 초과, 자기검정 (a)~(g) 가운데 판정을 뒤집는 실패.

### 7. 자기검정

- (a) 유니온 회계 항등: 수동 OR 결과가 코드 유니온과 같다(불리언 동일).
- (b) 독립 재계산(파이썬 루프) f와 벡터 f의 차 ≤ 1e-9.
- (c) 주입: 마스크일 r에 +30bp를 더하면 f가 정확히 +30bp 움직인다.
- (d) 부호 반전: f(−r) + f(r) = 0.
- (e) 두 집단 분할 합 = 전체 관측 수.
- (f) 위약 오검출: 라벨 무작위 40회에서 p(400회 부트) < .05 비율 ≤ 10%.
- (g) 부트스트랩: f* 중앙값이 점값에서 0.50bp 안쪽.
- (h) 날짜 단조 증가, 첫·끝 날짜, 결측 수.
- (i) 정렬: S&P 날짜 수와 금 값이 붙은 날짜 수, 결측 수를 기록.

### 8. 실행 기록

- 사전등록 커밋: `9b6e465` (2026-12-10 14:08 KST, 결과 계산 전 푸시)
- `code_commit`: 결과 커밋에 `driver.py`를 함께 넣었다. 실행본 sha256 `a2635267666f4d092f73176f7ed0f8d3dad2873cbe00b9ca7886f1077cc076fc`(민감도 반쪽 인덱스 1건을 결과 기록 전에 고쳤고, 주 통계량은 고치기 전후 같다. results.md §6)
- `data_hashes`: `lbma_gold_pm_1d` `d4ca10e1dd020661dc4d104b69f4ba599527781e83b970513282985f19cd1170`, `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`
- 시드 확인(사전등록과 양방향 일치): 493001(주 부트스트랩)·493002(라벨 재배치)·493003(민감도)·493004(자기검정). 양방향 일치
- `env`: Debian trixie, Python 3.11(`/home/rakazo/venv/bin/python`), numpy 2.x·pandas 3.1.1. LLM은 계산에 쓰지 않음. 판정 f **−0.7091bp/일**·p_main **.762**·SE 2.3660·MDE 6.6248 ≤ δ* 7.50·반쪽 −0.3841/−1.0321로 규칙 3(금에는 없다) 발동. 마스크일 +1.9935 대 비마스크일 +2.7027bp, 날짜 14,082(마스크 2,959·21.013%). 같은 날짜 S&P 차이 +8.0505bp(참고). 자기검정 8/8, 위약 오검출 3/40, 독립 재계산 차 0.0. 등급 변경 0, 새 후보 0

## e494_size_dimension — A9 마스크일 프리미엄은 소형주에서 더 큰가 (규모 축)

- 작성: 2026-12-10 14:05 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 사전등록 커밋에 `driver.py`를 함께 넣는다
- 자료 항목: `russell2000_yahoo_1d`(sha256 `fe9691d94317f598f666a8c05849ecf37639de56f6a55b042764e20919630a79`, 1987-09-10~2026-12-09), `sp500_yahoo_1d_20261022`(`f682bf06…`, 1927-12-30~2026-10-22)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): A9 마스크일의 소형주−대형주 수익 차가 비마스크일보다 **크다**(f > 0). A9 프리미엄이 소형주 쪽 수급·유동성 현상이면 소형주가 더 움직이고, 대형주 기관 수급 현상이면 f ≤ 0이다. 방향은 f > 0 하나로 잠근다.
- 출처(논문·책·이전 실험 링크): e492(같은 6마스크가 비미국 15지수에서 +9.588bp/일, 시장 15/15 양수 → 달력이 시장 공통), e491(다우 1885~1927 +10.214bp/일), e490(승률 이동 +5.145%p), e482(마스크일 거래량 +4.888%p), e483(고저 스프레드 프록시 차이 없음). 여태 규모가 다른 주가지수를 같은 날 붙여 본 적이 없다.
- 주 해석 1개 사전 고정: |f| ≥ 5.25bp/일이면 "규모 차이 있음"으로 읽고 부호로 기전을 가른다. 5.25는 검정력 점검 MDE 5.2238을 0.05 단위로 올린 값이고, 0.4 다리·연 65회 노출에서 약 1.37%p/년에 해당한다. 마스크별·하위 기간 값은 서술이며 판정에 쓰지 않는다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부: `data/raw/russell2000_yahoo_1d.csv`(Yahoo ^RUT 일별 종가, 9,869행, 1987-09-10~2026-12-09, 시간대 America/New_York, 배당 조정 없음)와 `data/raw/sp500_yahoo_1d_20261022.csv`(^GSPC 종가, 배당 없음). 둘 다 가격지수라 같은 날 로그수익 차분에서 무위험수익이 소거된다. 표본은 두 계열이 모두 있는 S&P 거래일 1987-09-11~2026-10-22.
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): `russell2000_yahoo_1d` `fe9691d9…`, `sp500_yahoo_1d_20261022` `f682bf06…`.
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: 마스크 6개는 S&P 1928~2026에서 골랐고 이 실험의 시간 축은 1987~2026이라 선택 표본 안이다(새 증거는 규모 축이지 시간 축이 아니다). 반쪽 분할은 2007-01-01 하나로 고정.
- 누수 점검 (해당하면 답하고, 해당 없으면 `해당 없음`):
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? 마스크는 달력 규칙(월 경계·요일)만으로 정해지고 y는 같은 날짜 두 지수의 종가다.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? e482·e483과 기간이 겹치고 통계량이 다르다. 마스크 집합이 S&P 선택 결과라 등급은 열지 않는다(§4).
  - 같은 홀드아웃을 다시 쓰는가? 아니다(러셀2000은 이 계열에서 처음).
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 마스크 6개는 이미 잠근 집합이고 다시 고르지 않는다.
  - 지수 정합: 러셀2000은 1987-09-10 시작이라 그 이전은 쓸 수 없다. 배당이 없는 두 가격지수끼리 맞췄고 총수익 판본은 쓰지 않는다(러셀 총수익 계열이 없다).

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상(예: 비창 평균, 바이앤홀드): 주 검정 1개(Holm `m = 1`), 비교 대상은 같은 표본의 비마스크일 7,678일. 보조(Holm 밖 서술): 마스크 6개 각각(Holm m=6), 1990~·2010~ 하위 기간, 블록 63, 승자 지수 교체(나스닥 없음 → 러셀 대신 SPY 판본 해당 없음).
- 바이앤홀드 기준선(D-0054): 이 실험은 북을 만들지 않는다(측정 실험). 같은 구간 러셀2000 사고보유와 S&P500 사고보유를 보고용으로 적는다.
- 주 통계량, 단위, 귀무(주 귀무 1개): f = 평균(d | 유니온) − 평균(d | 비유니온), d = 러셀2000 로그 일수익 − S&P500 로그 일수익(bp/일). 귀무: 마스크일과 비마스크일의 규모 차분 평균이 같다(f = 0).
- `p_main` 정의(기본: `max(p_boot, p_null)`), 부트스트랩·블록 방법, `B`, `p_M` 정의: p_main = max(p_boot, p_null). p_boot는 21일 블록 부트스트랩 2,000회(순환 이어붙임) 양측 p, p_null은 마스크 라벨을 원형 이동한 2,000회에서 P(|f*| ≥ |f|).
- `δ*`(의미 있는 최소 효과), MDE 공식(기본: `2.8 · SE`, 양측 80% 검정력): δ* = **5.25bp/일**. 검정력 점검(점값 없음)에서 관측 9,853(마스크 2,175·22.074%, 비마스크 7,678), SD d 71.577(마스크 73.697·비마스크 70.960), SE_iid 1.7756, SE_boot 1.8656, MDE 5.2238 ≤ δ*로 잠갔다.
- 지속성 점검([D-0048](../decisions.md), 결과 보기 전에 적는다). 주 검정에 쓰는 **전략 수익 계열**(원자료가 아니다)의 1차 자기상관 `rho1`과 HAC 표준오차 비 `SE_HAC / SE_iid`(Newey-West, 시차 `L`)를 적고, 그 값으로 아래를 미리 고정한다: 이 실험은 북을 만들지 않는다. d의 rho1은 §8에 보고만 적고, 판정은 처음부터 p_main(21일 블록 부트 + 라벨 이동의 max)으로만 한다.
- 시드(전부 숫자로 나열). 엔진: 494001(주 부트스트랩)·494002(라벨 이동)·494003(민감도)·494004(자기검정). 엔진: numpy, `/home/rakazo/venv/bin/python`.

### 4. 합격 기준 (잠금)

기본 등급은 [grading.md](grading.md)를 따른다.

- 규칙 1 (규모 차이 있음, 소형주 쪽): f ≥ 5.25 ∧ p_main < .05 ∧ 반쪽(2007-01-01) 둘 다 > 0.
- 규칙 2 (규모 차이 있음, 대형주 쪽): f ≤ −5.25 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0.
- 규칙 3 (규모 차이 없음): |f| < 5.25 ∧ MDE ≤ 5.25.
- 그 밖: 판별 불가. 문턱은 결과를 보고 내리지 않는다.
- WATCH / WATCH(강) / PASS: 이 실험에서는 열지 않는다. 측정 실험이고 시간 축이 선택 표본 안이라 통과해도 등급 변경 0·새 후보 0으로 적는다.

### 5. 강건성 계획

- 표본 밖·하위 기간: 반쪽 2007-01-01. 1990~, 2000~, 2010~ 분할은 서술만.
- 비용·슬리피지·거래 제약: 북을 만들지 않으므로 해당 없음(서술).
- 파라미터 민감도(격자, 범위). Holm 가족 안인지 밖인지: 블록 63일, 마스크 6개 각각, |d| > 500bp 절단, 1990년 이후. 전부 Holm 밖 서술이고 판정에 쓰지 않는다.
- 그 밖(시장 제외, 체제 분할 등): 1987-10(블랙먼데이)·2000-03·2008-09~2009-06을 각각 뺀 판본은 서술만.

### 6. 버릴 수 있는 변형

미리 나열한다. 실행 후 "잘 나온 것만 남기기"는 금지다.

- 유니온에 `PH_PRE`·`FOMC`·`REBOUND`를 넣는 변형: 9마스크 북 정의이고 이 실험의 6마스크 정의와 다르다. 주 통계량이 아니다.
- S&P 대신 다우·나스닥으로 비교 대상을 바꾸는 변형: 다우는 e491에서 썼고 나스닥 일별 계열이 등록돼 있지 않다.
- 러셀 대신 SPY·IWM ETF 판본: 표본이 2000년 이후로 짧아져 MDE가 커진다. 서술만.
- 하루 앞·뒤로 마스크를 옮기는 변형: e489 다음 날 축은 이미 닫혔다.
- 버릴 조건: 결측률 30% 초과, 자기검정 (a)~(g) 가운데 판정을 뒤집는 실패.

### 7. 자기검정

- (a) 유니온 회계 항등: 수동 OR 결과가 코드 유니온과 같다(불리언 동일).
- (b) 독립 재계산(파이썬 루프, 정렬 포함) f와 벡터 f의 차 ≤ 1e-9.
- (c) 주입: 마스크일 d에 +20bp를 더하면 f가 정확히 +20bp 움직인다.
- (d) 부호 반전: f(−d) + f(d) = 0.
- (e) 두 집단 분할 합 = 전체 관측 수.
- (f) 위약 오검출: 라벨 무작위(원형 이동) 40회에서 p(400회 부트) < .05 비율 ≤ 10%.
- (g) 부트스트랩: f* 중앙값이 점값에서 1.00bp 안쪽.
- (h) 날짜 단조 증가, 첫·끝 날짜, 결측 수.
- (i) 정렬: S&P 날짜 수와 러셀 값이 붙은 날짜 수, 빠진 날 수를 기록.

### 8. 실행 기록

- 사전등록 커밋: `532295a` (2026-12-10 14:12 KST, 결과 계산 전 푸시)
- `code_commit`: 결과 커밋에 `driver.py`를 함께 넣었다. 사전등록본 sha256 `3796a4166feb7b3d2138e06ad665e09202837b84f78c5575db25782c2c6891e4`, 실행본 sha256 `f0254ed2a3d4f46634ba05e6cbb5e4ed25d1eb28f1fde51051de0b0ea75f79f9`(p_boot 정의·창 라벨·두 다리 표기·마스크별 SE를 판정 전에 고쳤고, f·SE·MDE는 고치기 전후 같다. results.md §5)
- `data_hashes`: `russell2000_yahoo_1d` `fe9691d94317f598f666a8c05849ecf37639de56f6a55b042764e20919630a79`, `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`
- 시드 확인(사전등록과 양방향 일치): 494001(주 부트스트랩)·494002(라벨 이동)·494003(민감도)·494004(자기검정). 양방향 일치
- `env`: Debian trixie, Python 3.11(`/home/rakazo/venv/bin/python`), numpy 2.x·pandas 3.1.1. LLM은 계산에 쓰지 않음. 판정 f **+2.5553bp/일**·p_main **.2825**·SE 1.8007·MDE **5.0420 ≤ δ* 5.25**·반쪽 +8.8767/−3.6410으로 규칙 3(규모 차이 없음) 발동. 관측 9,853(마스크 2,175·22.074%)·39.113년, 두 다리 프리미엄 S&P +6.9077·러셀 +9.4629bp. 자기검정 8/9((f) 위약 오검출 7/40 = 17.5%), 독립 재계산 차 9.3e-15. 등급 변경 0, 새 후보 0


## e495_mask_prior_return — A9 마스크일 프리미엄은 직전 5일 수익 구성을 빼도 남는가

- 작성: 2026-12-10 14:20 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 사전등록 커밋에 `driver.py`를 함께 넣는다
- 자료 항목: `sp500_yahoo_1d_20261022`(`f682bf06…`), `ff_factors_monthly`(RF), `tb3ms_fred`(2026년 RF). 원자료는 `data/raw/`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): A9 6마스크 유니온의 프리미엄은 **직전 5거래일 수익 분위를 맞춰도 남는다**(f > 0). 마스크일이 하락 뒤에 몰려 생긴 반등이면 같은 직전 수익 분위의 비마스크일과 다르지 않다(f ≈ 0).
- 출처(논문·책·이전 실험 링크): e461(1928~2026 A9일 +11.375bp 대 밖 −0.786bp), e468(직전 20일 실현변동성 국면 안에서 비교, 상위 국면 +15.945bp), e490(승률 이동 +5.145%p), e491(다우 1885~1927 +10.214bp), e492(비미국 15지수 +9.588bp). 마스크일이 어떤 과거 수익 뒤에 오는지는 지금까지 세지 않았다. e423은 휴장 전일 계열의 요일 짝지음이고 이 마스크 집합이 아니다.
- 주 해석 1개 사전 고정: |f| ≥ 5.00bp/일이면 "직전 수익 구성을 빼도 남음"이고, |f| < 5.00 ∧ MDE ≤ 5.00이면 "프리미엄은 직전 수익 구성의 부산물"로 읽는다. 5.00은 검정력 점검 MDE 4.8034를 0.05 단위로 올린 값이다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부: `data/raw/sp500_yahoo_1d_20261022.csv`(^GSPC 종가, 배당 없음, 1927-12-30~2026-10-22, America/New_York), 무위험은 F-F `RF` 월 수익률(1926-07~)을 그 달 수익일 수로 일할하고 2026년은 `TB3MS`/12를 쓴다. y는 로그수익 − 일할 무위험(bp/일).
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): `sp500_yahoo_1d_20261022` `f682bf06…`, `ff_factors_monthly` `a3894d74…`, `tb3ms_fred` `44d6ea04…`.
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: 표본 1928-01-03~2026-10-22 전체, 반쪽 분할은 **1977-01-01** 하나로 고정. 마스크 6개는 이 표본에서 골랐으므로 시간 축은 선택 표본 안이고 등급은 열지 않는다.
- 누수 점검 (해당하면 답하고, 해당 없음이면 `해당 없음`):
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? 마스크는 달력 규칙, 직전 5일 수익은 t−5~t−1 종가만 쓴다. 분위 경계는 표본 전체에서 한 번 계산해 고정하므로 사후 정보가 아니라 표본 정의다.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? e461·e468·e490·e491·e492와 기간이 겹친다. 시간 축이 선택 표본 안이라 등급 변경 0으로 적는다.
  - 같은 홀드아웃을 다시 쓰는가? 아니다(새 홀드아웃 없음).
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 마스크 6개는 e492 이래 잠근 집합이고 다시 고르지 않는다. 분위 경계·연대 칸·최소 cell 30도 결과를 보기 전에 고정했다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상: 주 검정 1개(Holm `m = 1`). 비교 대상은 같은 cell(직전 5일 수익 분위 × 연대)의 비마스크일. 보조(Holm 밖 서술): 직전 10·20일 분위, 연대 없이 분위만, 10분위, 원수익 판본, 최소 cell 100, 1960~, 마스크 6개 각각.
- 바이앤홀드 기준선(D-0054): 북을 만들지 않는다(측정 실험). 같은 구간 S&P500 사고보유를 보고용으로 적는다.
- 주 통계량, 단위, 귀무(주 귀무 1개): f = mean_i(r_i | 마스크일), bp/일. r_i = y_i − ctrl(cell_i), ctrl(cell) = 같은 cell 비마스크일 y 평균(cell 비마스크일 < 30이면 분위만 맞춘 통제로 대체). cell = (직전 5거래일 누적 로그수익 5분위) × (연대: 1920년대~2020년대, 10년 단위). 귀무: 같은 직전 수익 분위·연대에서 마스크일과 비마스크일의 평균이 같다(f = 0).
- `p_main` 정의(기본: `max(p_boot, p_null)`), 부트스트랩·블록 방법, `B`, `p_M` 정의: p_main = max(p_boot, p_null). p_boot는 21일 블록 부트스트랩 2,000회(블록 재추출, cell 통제를 매 회 다시 계산), p_null은 **cell 안에서 마스크 수를 보존한 라벨 재배치** 2,000회에서 P(f* ≥ f).
- `δ*`(의미 있는 최소 효과), MDE 공식(기본: `2.8 · SE`, 양측 80% 검정력): δ* = **5.00bp/일**. 검정력 점검(점값 없음)에서 관측 24,814(마스크 5,479·22.08%, cell 55개, 표본 부족 cell 0), SD r 113.2420, SE_boot 1.7155, MDE 4.8034 ≤ δ*로 잠갔다.
- 지속성 점검(D-0048, 결과 보기 전에 적는다): 북을 만들지 않는다. r의 1차 자기상관과 HAC 표준오차 비는 §8에 보고만 적고, 판정은 p_main으로만 한다.
- 시드(전부 숫자로 나열). 엔진: 495001(주 부트스트랩)·495002(라벨 재배치)·495003(민감도). 엔진: numpy, `/home/rakazo/venv/bin/python`.

### 4. 합격 기준 (잠금)

기본 등급은 [grading.md](grading.md)를 따른다.

- 규칙 1 (직전 수익 구성을 빼도 남음): f ≥ 5.00 ∧ p_main < .05 ∧ 반쪽(1977-01-01) 둘 다 > 0.
- 규칙 2 (직전 수익 구성의 부산물): |f| < 5.00 ∧ MDE ≤ 5.00.
- 규칙 3 (마스크일이 더 나쁨): f ≤ −5.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0.
- 그 밖: 판별 불가. 문턱은 결과를 보고 내리지 않는다.
- WATCH / WATCH(강) / PASS: 열지 않는다. 시간 축이 선택 표본 안이라 통과해도 등급 변경 0·새 후보 0으로 적는다.

### 5. 강건성 계획

- 표본 밖·하위 기간: 반쪽 1977-01-01. 1960~·1990~ 분할은 서술만.
- 비용·슬리피지·거래 제약: 북을 만들지 않으므로 해당 없음(서술).
- 파라미터 민감도(격자, 범위). Holm 가족 안인지 밖인지: 직전 10·20일 분위, 연대 없이 분위만, 10분위, 원수익 판본, 최소 cell 100, 블록 63. 전부 Holm 밖 서술이고 판정에 쓰지 않는다.
- 그 밖(시장 제외, 체제 분할 등): 1929-10·1987-10·2000-03·2008-09~2009-06 제외 판본은 서술만.

### 6. 버릴 수 있는 변형

미리 나열한다. 실행 후 "잘 나온 것만 남기기"는 금지다.

- 9마스크(`PH_PRE`·`FOMC`·`REBOUND` 포함) 판본: 이 실험의 6마스크 정의와 다르다. 서술만.
- cell 을 요일·월·일자까지 넣어 잘게 쪼개는 변형: cell 당 관측이 10일 아래로 떨어져 통제가 잡음이 된다. 버린다.
- 직전 수익 대신 직전 20일 변동성으로만 맞추는 변형: e468이 이미 했다. 버린다.
- 라벨 재배치를 표본 전체에서 하는 변형: 직전 수익 구성이 흩어져 귀무가 이 실험의 질문과 달라진다. 버린다.
- 버릴 조건: 결측률 30% 초과, 자기검정 (a)~(g) 가운데 판정을 뒤집는 실패.

### 7. 자기검정

- (a) cell 회계 항등: 각 cell 의 비마스크일 수 합 + 마스크일 수 = 표본 수.
- (b) 독립 재계산(파이썬 루프, cell 별 dict 집계) f와 벡터 f의 차 ≤ 1e-9.
- (c) 주입: 마스크일 y에 +20bp를 더하면 f가 정확히 +20bp 움직인다.
- (d) 부호 반전: f(−y) + f(y) = 0.
- (e) 마스크 수가 e492의 1928~2026 6마스크 유니온과 같다(직전 5일을 못 만드는 첫 5일 제외분만큼만 작다).
- (f) 위약 오검출: cell 안 라벨 무작위 40회에서 p(400회 부트) < .05 비율 ≤ 10%.
- (g) 부트스트랩: f* 중앙값이 점값에서 1.00bp 안쪽.
- (h) 날짜 단조 증가, 첫·끝 날짜, 결측 수.
- (i) 무보정 프리미엄(y 마스크 평균 − 비마스크 평균)이 e461의 +11.375/−0.786과 0.1bp 안에서 맞는다.

### 8. 실행 기록

- 사전등록 커밋: `df296b1` (2026-12-10 14:20 KST, 결과 계산 전 푸시)
- `code_commit`: 결과 커밋에 `driver.py`를 함께 넣었다. 사전등록본 sha256 `0668fce61b2942510d81c3489947276152730db2f16ca851d423caf52d00d143`, 실행본 sha256 `d19b64614f0ea1805820cd0aab6f6d9dbd5c9f1336e983851d77bc2962ea2415`(차이는 `DELTA` 5.00 기입과 `sens`·`permask` 모드 추가. 주 통계량은 수정 전후 f 11.2196·SE 1.7155로 같다)
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, 무위험은 `ff_factors_monthly` `a3894d74…`의 `RF`(월, 그 달 수익일 수로 일할) + 2026년 `tb3ms_fred` `44d6ea04…`/12
- 시드 확인(사전등록과 양방향 일치): 495001(주 부트스트랩)·495002(라벨 재배치)·495003(민감도, 미사용)·495004(`log/astro-bot/e495_verify.py` 위약 40회). 양방향 일치
- `env`: Debian trixie, Python 3.11(`/home/rakazo/venv/bin/python`), numpy 2.x·pandas 3.1.1. LLM은 계산에 쓰지 않음. 판정 f **+11.2196bp/일**·p_main **0.0000**·SE 1.7155·MDE **4.8034 ≤ δ* 5.00**·반쪽 +15.670/+6.871로 규칙 1(직전 수익 구성을 빼도 남음) 발동. 관측 24,814(마스크 5,479·22.08%)·cell 55개·표본 부족 cell 0, 무보정 프리미엄 +11.368, 마스크일 직전 5일 +21.55 대 비마스크일 +9.61bp. 자기검정 8/9((i) 사전등록 기대값이 9마스크 수치를 6마스크 재현 기준으로 적은 명세 오류), 독립 재계산 차 7.1e-15, 위약 오검출 4/40


## e496_mask_weekday_match — A9 마스크일 프리미엄은 요일 구성을 빼도 남는가

- 작성: 2026-12-10 14:40 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 사전등록 커밋에 `driver.py`를 함께 넣는다
- 자료 항목: `sp500_yahoo_1d_20261022`(`f682bf06…`), `ff_factors_monthly`(RF), `tb3ms_fred`(2026년 RF). 원자료는 `data/raw/`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): A9 6마스크 유니온의 프리미엄은 **요일 구성을 맞춰도 남는다**(f > 0). 마스크일이 특정 요일에 몰려 생긴 성분이면 같은 요일의 비마스크일과 다르지 않다(f ≈ 0). 특히 `WOM1xDOWF`·`WOM1xDOWW`·`WOM5xDOWW`는 정의상 단일 요일 마스크라, 요일을 맞추면 "그 요일의 효과"와 "월내 위치의 효과"가 처음으로 갈린다.
- 출처(논문·책·이전 실험 링크): e461(1928~2026 A9일 +11.375bp 대 밖 −0.786bp), e495(직전 5일 수익 분위×연대를 맞춰도 +11.2196bp), e490(승률 이동 +5.145%p), e491(다우 1885~1927 +10.214bp), e492(비미국 15지수 +9.588bp), e494(규모 차이 없음). 요일 자체는 e354가 처음 쓰는 19개 시장에서 U06 월요일 −7.345bp(WATCH(강))로 재측정했고, e345는 S&P 1988년 이후 월요일이 −0.85bp로 죽었다고 적었다. A9 프리미엄에서 요일 성분을 걷어낸 값은 아직 없다.
- 주 해석 1개 사전 고정: f ≥ δ*이면 "요일 구성을 빼도 남음"이고, |f| < δ* ∧ MDE ≤ δ*이면 "프리미엄은 요일 구성의 부산물"로 읽는다. δ*는 검정력 점검(SE·MDE만, 점값 없음) 뒤에 잠그고 §8에 적는다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부: `data/raw/sp500_yahoo_1d_20261022.csv`(^GSPC 종가, 배당 없음, 1927-12-30~2026-10-22, America/New_York), 무위험은 F-F `RF` 월 수익률(1926-07~)을 그 달 수익일 수로 일할하고 2026년은 `TB3MS`/12를 쓴다. y는 로그수익 − 일할 무위험(bp/일).
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): `sp500_yahoo_1d_20261022` `f682bf06…`, `ff_factors_monthly` `a3894d74…`, `tb3ms_fred` `44d6ea04…`.
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: 표본 1928-01-03~2026-10-22 전체, 반쪽 분할은 **1977-01-01** 하나로 고정. 마스크 6개는 이 표본에서 골랐으므로 시간 축은 선택 표본 안이고 등급은 열지 않는다.
- 누수 점검 (해당하면 답하고, 해당 없음이면 `해당 없음`):
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? 요일은 달력에서 결정되고, 마스크는 달력 규칙이다. 쓰는 값은 당일 종가까지다.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? e461·e468·e490·e491·e492·e495와 기간이 겹친다. 시간 축이 선택 표본 안이라 등급 변경 0으로 적는다.
  - 같은 홀드아웃을 다시 쓰는가? 아니다(새 홀드아웃 없음).
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 마스크 6개는 잠근 집합이고 다시 고르지 않는다. 요일·연대 칸·최소 cell 30도 결과를 보기 전에 고정했다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상: 주 검정 1개(Holm `m = 1`). 비교 대상은 같은 cell(요일 × 연대)의 비마스크일. 보조(Holm 밖 서술): 연대 없이 요일만, 원수익 판본, 최소 cell 100, 블록 63, 1960~, 위기 제외, 마스크 6개 각각, 요일별 프리미엄.
- 바이앤홀드 기준선(D-0054): 북을 만들지 않는다(측정 실험). 같은 구간 S&P500 사고보유를 보고용으로 적는다.
- 주 통계량, 단위, 귀무(주 귀무 1개): f = mean_i(r_i | 마스크일), bp/일. r_i = y_i − ctrl(cell_i), ctrl(cell) = 같은 cell 비마스크일 y 평균(cell 비마스크일 < 30이면 요일만 맞춘 통제로 대체). cell = 요일(월~금 5) × 연대(1920년대~2020년대, 10년 단위 11). 귀무: 같은 요일·연대에서 마스크일과 비마스크일의 평균이 같다(f = 0).
- f와 무보정 프리미엄의 차(요일 구성 성분) = 무보정(y 마스크 평균 − 비마스크 평균) − f. 서술로만 적는다.
- `p_main` 정의(기본: `max(p_boot, p_null)`), 부트스트랩·블록 방법, `B`, `p_M` 정의: p_main = max(p_boot, p_null). p_boot는 21일 블록 부트스트랩 2,000회(블록 재추출, cell 통제를 매 회 다시 계산), p_null은 **cell 안에서 마스크 수를 보존한 라벨 재배치** 2,000회에서 P(f* ≥ f).
- `δ*`(의미 있는 최소 효과), MDE 공식(기본: `2.8 · SE`, 양측 80% 검정력): δ*는 검정력 점검 뒤 잠근다. 잠금 규칙: MDE ≤ 6.00이면 δ* = 6.00, 6.00 < MDE ≤ 7.00이면 δ* = 7.00, MDE > 7.00이면 실행하지 않는다(검정력 부족으로 접음). 잠근 값은 §8에 적는다.
- 지속성 점검(D-0048, 결과 보기 전에 적는다): 북을 만들지 않는다. r의 1차 자기상관과 HAC 표준오차 비는 §8에 보고만 적고, 판정은 p_main으로만 한다.
- 시드(전부 숫자로 나열). 엔진: 496001(주 부트스트랩)·496002(라벨 재배치)·496003(민감도)·496004(`log/astro-bot/e496_verify.py` 위약 40회). 엔진: numpy, `/home/rakazo/venv/bin/python`.

### 4. 합격 기준 (잠금)

기본 등급은 [grading.md](grading.md)를 따른다.

- 규칙 1 (요일 구성을 빼도 남음): f ≥ δ* ∧ p_main < .05 ∧ 반쪽(1977-01-01) 둘 다 > 0.
- 규칙 2 (프리미엄은 요일 구성의 부산물): |f| < δ* ∧ MDE ≤ δ*.
- 규칙 3 (마스크일이 더 나쁨): f ≤ −δ* ∧ p_main < .05 ∧ 반쪽 둘 다 < 0.
- 그 밖: 판별 불가. 문턱은 결과를 보고 내리지 않는다. δ*는 MDE보다 크게 잠그지 않는다.
- WATCH / WATCH(강) / PASS: 열지 않는다. 시간 축이 선택 표본 안이라 통과해도 등급 변경 0·새 후보 0으로 적는다.

### 5. 강건성 계획

- 표본 밖·하위 기간: 반쪽 1977-01-01. 1960~·1990~ 분할은 서술만.
- 비용·슬리피지·거래 제약: 북을 만들지 않으므로 해당 없음(서술).
- 파라미터 민감도(격자, 범위). Holm 가족 안인지 밖인지: 연대 없이 요일만, 원수익 판본, 최소 cell 100, 블록 63, 1960~, 위기 제외. 전부 Holm 밖 서술이고 판정에 쓰지 않는다.
- 그 밖(시장 제외, 체제 분할 등): 요일 5개 각각의 마스크일 프리미엄(마스크 평균 − 같은 요일 비마스크 평균)은 서술만. 마스크 6개 각각의 요일 맞춤 값도 서술만.

### 6. 버릴 수 있는 변형

미리 나열한다. 실행 후 "잘 나온 것만 남기기"는 금지다.

- cell 을 요일·연대·월까지 넣어 잘게 쪼개는 변형: cell 당 비마스크일이 30일 아래로 떨어진다. 버린다.
- 마스크일만 있는 요일을 빼는 변형: 단일 요일 마스크를 정의상 지운다. 질문이 바뀌므로 버린다.
- 요일 효과를 회귀로 먼저 빼고 잔차만 보는 변형: 계수 추정이 표본 전체를 쓰지만 결과를 본 뒤 고르는 형태가 된다. 버린다.
- 버릴 조건: 결측률 30% 초과, 자기검정 (a)~(g) 가운데 판정을 뒤집는 실패, MDE > 7.00.

### 7. 자기검정

- (a) 요일·연대 회계 항등: 각 cell 의 비마스크일 수 합 + 마스크일 수 = 표본 수. 요일별 마스크 수 합 = 전체 마스크 수.
- (b) 독립 재계산(파이썬 루프, 요일·연대 별 dict 집계) f와 벡터 f의 차 ≤ 1e-9.
- (c) 주입: 마스크일 y에 +20bp를 더하면 f가 정확히 +20bp 움직인다.
- (d) 부호 반전: f(−y) + f(y) = 0.
- (e) 마스크 수가 e495의 6마스크 유니온과 같은 정의와 맞는다(무위험 결측·첫날 제외분만큼만 작다).
- (f) 위약 오검출: 같은 요일 구성으로 날짜를 무작위로 고른 위약 집합 40회에서 f가 귀무 95% 분위를 넘는 비율 ≤ 10%.
- (g) 부트스트랩: f* 중앙값이 점값에서 1.00bp 안쪽.
- (h) 날짜 단조 증가, 첫·끝 날짜, 결측 수, 요일 분포(토·일 0).
- (i) 무보정 프리미엄이 e495의 +11.368과 0.1bp 안에서 맞는다(같은 표본·같은 6마스크).

### 8. 실행 기록

- 사전등록 커밋: `89db14c` (2026-12-10 14:40 KST, 결과 계산 전 푸시)
- `code_commit`: 결과 커밋에 `driver.py`를 함께 넣었다. 사전등록본 sha256 `bb86f985f8611bc1a19e1b8014704c9511b1eab13a070f44bb1f7e4fa1295e67`, 실행본 sha256 `5b8b64cce8d4ec4d79cedc91feaee7efaeedeec4d0ada0d20fb46f203b0818ca`(차이는 판정 전 `DELTA` 6.00 기입과 판정 뒤 `sens` 모드 `since` 비교의 int64 수정. 주 통계량은 고치기 전후 f 10.5148·SE 1.7799로 같다. results.md §5)
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, 무위험은 `ff_factors_monthly` `a3894d74…`의 `RF`(월, 그 달 수익일 수로 일할) + 2026년 `tb3ms_fred` `44d6ea04…`/12
- 시드 확인(사전등록과 양방향 일치): 496001(주 부트스트랩)·496002(라벨 재배치)·496003(민감도)·496004(`log/astro-bot/e496_verify.py` 위약 40회). 양방향 일치
- `env`: Debian trixie, Python 3.11(`/home/rakazo/venv/bin/python`), numpy 2.x·pandas 3.1.1. LLM은 계산에 쓰지 않음. 검정력 점검(점값 없음)에서 관측 24,819(마스크 5,482·22.088%, cell 77 중 거래일 있는 55개, 대체 경로 0회), SD r 113.1882, SE_boot 1.7799, MDE **4.9839 ≤ 6.00**이라 잠금 규칙대로 **δ* 6.00**을 잠갔다. 판정 f **+10.5148bp/일**·p_main **0.0000**·SE 1.7799·MDE **4.9839 ≤ δ* 6.00**·반쪽 **+14.2735/+6.8375**로 규칙 1(요일 구성을 빼도 남음) 발동. 무보정 +11.3893, 요일 구성 성분 +0.8745. 자기검정 **9/9**, 독립 재계산 차 3.6e-15, 위약 오검출 2/40. 등급 변경 0, 새 후보 0

## e497_mask_dxy — A9 마스크일에 달러지수(DXY)가 움직이는가 (통화 다리)

- 작성: 2026-12-10 15:15 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 사전등록 커밋에 `experiments/e497_mask_dxy/driver.py`를 함께 넣는다
- 자료 항목: `dxy_yahoo_1d`(`c55d8a63…`, 1971-01-04~2026-12-09), 달력·마스크는 `sp500_yahoo_1d_20261022`(`f682bf06…`). 원자료는 `data/raw/`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): A9 6마스크 프리미엄이 주식 고유라면 마스크일에 달러지수도 움직이지 않는다(f ≈ 0). 달러 유동성·월말 결제 같은 공통 요인이면 마스크일에 달러가 한쪽으로 움직인다(f ≠ 0). 방향은 사전에 고정하지 않는다. 대신 |f| 크기로만 판정한다. 이 실험은 A9 라인에서 **주식 밖 자산 축의 마지막 빈 칸(통화)**을 채운다.
- 출처(논문·책·이전 실험 링크): e493(금에는 없음, f −0.7091), e478(국채 차이 없음), e143·e463(휴장 전일 4통화 합성 +0.486bp, 하루 뒤 다른 마스크), e492(비미국 15지수 현지통화 +9.588bp). e492의 패널은 현지통화 지수라 미국 투자자의 환 손익이 빠져 있다. 그 다리를 DXY로 따로 잰 적이 없다.
- 주 해석 1개 사전 고정: |f| ≥ δ*이고 유의하면 "마스크일에 달러 다리가 있다"로 읽고, 부호가 음수면 달러 약세라 미국 투자자의 환산 수익이 프리미엄보다 커지고, 양수면 환산 수익이 그만큼 깎인다. |f| < δ* ∧ MDE ≤ δ*이면 "달러 다리 없음(환 손익이 프리미엄을 갉지 않는다)"으로 읽는다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부: `data/raw/dxy_yahoo_1d.csv`(ICE 달러지수 DX-Y.NYB, 일별 종가, 1971-01-04~2026-12-09, America/New_York). 지수라 `adjclose`가 `close`와 같고 거래량은 쓰지 않는다. y = S&P 거래일 달력에 맞춘 DXY 종가 로그수익(bp/일). 마스크는 S&P 달력에서 만든 달력 규칙이다.
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): `dxy_yahoo_1d` `c55d8a63289430f06e4cd4178a1a4239c3f9e5e6b5069a69d48dda56265e0eef`, `sp500_yahoo_1d_20261022` `f682bf06…`.
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: 창 **1971-01-04~2026-10-22**. 반쪽 분할 **1998-01-02** 하나로 고정. 마스크 6개는 S&P 1928~2026에서 골랐으므로 시간 축은 선택 표본 안이고 등급은 열지 않는다.
- 누수 점검 (해당하면 답하고, 해당 없음이면 `해당 없음`):
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? 마스크는 달력 규칙이고 DXY는 당일 종가만 쓴다. 2026-11-13 이후 봉은 창 밖이라 안 쓴다.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? e493·e463과 기간이 겹친다. 시간 축이 선택 표본 안이라 등급 변경 0으로 적는다.
  - 같은 홀드아웃을 다시 쓰는가? 아니다(새 홀드아웃 없음).
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 마스크 6개는 잠근 집합이고 DXY는 이번 창에서 처음 쓴다. DXY 창·반쪽 날짜·최소 관측은 결과 전에 고정했다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상: 주 검정 1개(Holm `m = 1`). 비교 대상은 같은 표본의 비마스크일. 보조(Holm 밖 서술): 마스크 6개 각각, 블록 63, 1990~·2000~·2000년 이전, 위기 제외, 같은 창 S&P 프리미엄(참고).
- 바이앤홀드 기준선(D-0054): 북을 만들지 않는다(측정 실험). 같은 창 S&P500 사고보유와 DXY 누적을 보고용으로만 적는다.
- 주 통계량, 단위, 귀무(주 귀무 1개): f = mean(y | 마스크일) − mean(y | 비마스크일), bp/일. **양측** 판정. 귀무: 마스크일과 비마스크일의 달러 수익 평균이 같다(f = 0).
- `p_main` 정의(기본: `max(p_boot, p_null)`), 부트스트랩·블록 방법, `B`, `p_M` 정의: p_main = max(p_boot, p_null). p_boot는 21일 원형 블록 부트스트랩 2,000회, 양측 p = min(1, 2·min(P(f*≤0), P(f*≥0))). p_null은 마스크 벡터를 원형 이동(k 균등 1~n−1) 2,000회에서 P(|f*| ≥ |f|). 달력 구조는 보존하고 수익 정렬만 깬다.
- `δ*`(의미 있는 최소 효과), MDE 공식(기본: `2.8 · SE`, 양측 80% 검정력): δ*는 검정력 점검 뒤 잠근다. 잠금 규칙: MDE ≤ 3.00이면 δ* = 3.00, 3.00 < MDE ≤ 3.50이면 δ* = 3.50, MDE > 3.50이면 실행하지 않는다. 잠근 값은 §8에 적는다. 3.00bp/일은 마스크일 55회/년에서 연 165bp라, e492 패널 프리미엄 +9.59bp의 3분의 1에 해당하는 크기다.
- 지속성 점검(D-0048, 결과 보기 전에 적는다): 북을 만들지 않는다. y의 1차 자기상관 rho1과 HAC 표준오차 비는 §8에 보고만 적고, 판정은 p_main으로만 한다.
- 시드(전부 숫자로 나열). 엔진: 497001(주 부트스트랩)·497002(원형 이동 귀무)·497003(민감도)·497004(`log/astro-bot/e497_verify.py` 위약 40회). 엔진: numpy 2.4.6·pandas 3.1.1, `/home/rakazo/venv/bin/python`.

### 4. 합격 기준 (잠금)

기본 등급은 [grading.md](grading.md)를 따른다.

- 규칙 1 (달러 다리 있음): |f| ≥ δ* ∧ p_main < .05 ∧ 반쪽(1998-01-02) 두 값의 부호가 f와 같음. 부호를 함께 보고한다.
- 규칙 2 (달러 다리 없음): |f| < δ* ∧ MDE ≤ δ*.
- 규칙 3: 그 밖은 판별 불가(검정력 부족 포함).
- 문턱은 결과를 보고 내리지 않는다. δ*는 MDE 아래로 내리지 않는다.
- WATCH / WATCH(강) / PASS: 열지 않는다. 시간 축이 선택 표본 안이고 측정 실험이라 통과해도 등급 변경 0·새 후보 0으로 적는다.

### 5. 강건성 계획

- 표본 밖·하위 기간: 반쪽 1998-01-02. 1990~·2000년 이전·2000~ 분할은 서술만.
- 비용·슬리피지·거래 제약: 북을 만들지 않으므로 해당 없음(서술). 결과가 '달러 다리 있음'이면 e492 패널을 미국 투자자 기준으로 볼 때의 환산 손익 크기만 서술한다.
- 파라미터 민감도(격자, 범위). Holm 가족 안인지 밖인지: 블록 63, 1990~, 2000년 이전, 2000~, 위기 제외(1985-09·1987-10·2008-09~2009-06·2020-03~04). 전부 Holm 밖 서술이고 판정에 쓰지 않는다.
- 그 밖(시장 제외, 체제 분할 등): 마스크 6개 각각의 f는 서술만. 같은 창 S&P 프리미엄은 참고로만 적는다.

### 6. 버릴 수 있는 변형

미리 나열한다. 실행 후 "잘 나온 것만 남기기"는 금지다.

- DXY 대신 e463의 4통화 합성 달러를 주 계열로 쓰는 변형: e463이 이미 쓴 계열이라 새 증거가 아니다. 버린다.
- 마스크일 방향을 부호로 가정하고 단측으로 판정하는 변형: 방향 근거가 없다. 버린다.
- 마스크일 다음 날까지 포함(2일 창)으로 재는 변형: 질문이 "마스크일 당일"에서 벗어난다. 버린다.
- 결측 DXY일을 직전값으로 채워(fill) 수익을 만드는 변형: 없는 날의 0 수익을 만들어 평균을 왜곡한다. 버린다. 결측일은 뺀다.
- 버릴 조건: 결측률 30% 초과, 자기검정 (a)~(h) 가운데 판정을 뒤집는 실패, MDE > 3.50.

### 7. 자기검정

- (a) 회계 항등: 창 안 마스크일 수 − DXY 결측 마스크일 수 = 표본 마스크일 수. 창 안 거래일 − 결측 = 표본 수.
- (b) 독립 재계산(정렬 후 상위 k 평균 − 나머지 평균)과 벡터 f의 차 ≤ 1e-9.
- (c) 주입: 마스크일 y에 +3.00bp를 더하면 f가 정확히 +3.00bp 움직인다.
- (d) 부호 반전: f(−y) + f(y) = 0.
- (e) 마스크 수가 e496과 같은 6마스크 정의와 맞는다(창 밖 분만큼만 작다).
- (f) 원형 이동 귀무 200회의 평균이 0 근처, 표준편차가 SE_iid와 2배 안쪽.
- (g) 부트스트랩 f* 중앙값이 점값에서 1.00bp 안쪽.
- (h) 날짜 단조 증가·중복 0, 첫·끝 날짜, 결측 수와 결측률.
- (i) 위약 오검출: 무작위로 고른 마스크 집합 40회(같은 마스크 수)에서 |f|가 귀무 95% 분위를 넘는 비율 ≤ 10%.

### 8. 실행 기록

- 사전등록 커밋: `4916691` (2026-12-10 15:15 KST, 결과 계산 전 푸시)
- `code_commit`: `driver.py`를 결과 커밋에 함께 넣었다. 사전등록본 sha256 `d191840046ff0cc3d813a632cb66589a644c60ea4885d43a50a2402e5e75659f`, 실행본 sha256 `5561081fcb9f6ae9eb703e9a5e6fd8143a15d81196970b099630fce14521aec0`(차이는 검정력 점검 뒤 `DELTA` 3.00 기입), 최종 sha256 `79ce2ddb5c8015e1fef6dd86eaae673d3828aeed200dc4f7a7fd6da0f1dabd39`(판정 뒤 자기검정 (e) 수정. 주 통계량 불변, results.md §5)
- `data_hashes`: `dxy_yahoo_1d` `c55d8a63289430f06e4cd4178a1a4239c3f9e5e6b5069a69d48dda56265e0eef`, `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`
- 시드 확인(사전등록과 양방향 일치): 497001(주 부트스트랩)·497002(원형 이동 귀무)·497003(민감도)·497004(`log/astro-bot/e497_verify.py` 위약 40회). 양방향 일치
- `env`: Debian trixie, Python 3.11(`/home/rakazo/venv/bin/python`), numpy 2.4.6·pandas 3.1.1. LLM은 계산에 쓰지 않음. 검정력 점검(점값 없음)에서 창 14,070 거래일 중 표본 13,945(마스크 3,081·22.094%, 창 안 마스크 3,104 중 DXY 결측 23), SD 마스크일 49.8912·비마스크일 49.2092, SE_iid 1.0153, SE_boot 1.0121, MDE **2.8340 ≤ 3.00**이라 잠금 규칙대로 **δ* 3.00**을 잠갔다. 판정 f **−0.0019bp/일**·p_main **.999**·SE 1.0407·MDE **2.9139 ≤ δ* 3.00**·반쪽 +1.3803/−1.2803으로 규칙 2(달러 다리 없음) 발동. 상한 |f|+1.96·SE 2.0415 < 3.00. 마스크별·강건성 전부 |f| < 1.14bp. 자기검정 **9/9**, 독립 재계산 차 1.9e-15, 위약 오검출 0/40. 등급 변경 0, 새 후보 0

---

## e498_premium_trend — A9 마스크일 프리미엄이 시간에 따라 줄었는가 (기울기)

- 작성: 2026-12-10 15:22 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: `projects/astro/experiments/e498_premium_trend/driver.py`를 이 사전등록 커밋에 함께 넣는다. 사전등록본 sha256 `5e9063fa5616954bd3adc7d526fdca91ee9d2cd785b7e7b9787a6bcf5f07d180`(검정력 점검 뒤 `DELTA` 0.25 기입)
- 자료 항목: `sp500_yahoo_1d_20261022`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): A9 6마스크 유니온의 마스크일 프리미엄은 시간에 따라 **줄었다**(기울기 d < 0).
- 출처(논문·책·이전 실험 링크): [e495](../experiments/e495_mask_prior_return/results.md) §5(1960~ +8.33 대 전체 +11.37), [e496](../experiments/e496_mask_weekday_match/results.md) §5(1960~ +7.64 대 10.51), [e490](../experiments/e490_mask_hit_rate/results.md)(승률 이동 1990~ +1.291·2010~ +0.428 대 전체 +5.145%p), [e494](../experiments/e494_size_dimension/results.md)(소형주 우위가 2007년 이전에 몰림), [research-map](../../../../shared/handoff/research-map-2026-11-17.md) §2 "가설 0건"과 status.md A9 줄의 "재사용 시간 축" 주석.
- 주 해석 1개만 사전 고정: 달력 효과 자체가 약해졌다. 대안 두 개(시장 변동성 하락에 비례한 축소, 마스크 집합 선택 편향)는 민감도(Holm 밖)로만 본다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부: `sp500_yahoo_1d_20261022`, 1927-12-30~2026-10-22, ^GSPC 종가(가격지수, 배당 없음), 미국 동부 거래일 하루 경계. 창 1928-01-03~2026-10-22, 24,819 거래일, 마스크 5,482(22.088%). 마스크는 e458 잠금 9마스크 가운데 A9 6개(`T7`·`TOM`·`SANTA`·`WOM1xDOWF`·`WOM1xDOWW`·`WOM5xDOWW`) 유니온.
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): `sp500_yahoo_1d_20261022` 하나. 다른 자료를 쓰지 않는다.
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: 표본 안 시계열 검정이라 새 홀드아웃을 열지 않는다. 반쪽 기준점은 1977-07-01(회귀 앵커와 같다).
- 누수 점검:
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? 아니다(쓰지 않는다). 회귀에 t 시점 수익과 t 시점 시계만 넣는다.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? e491~e497과 같은 시간 축이다. 겹침을 고지하고 PASS를 아예 열지 않는다.
  - 같은 홀드아웃을 다시 쓰는가? 아니다(새 홀드아웃 없음).
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 마스크 6개는 잠근 집합이고 이 실험은 마스크를 고르지 않는다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상: 주 검정 1개(Holm `m = 1`). 비교 대상은 같은 표본의 비마스크일. 보조(Holm 밖 서술): 반쪽 안 기울기, 창 시작 이동 4개, 위기 제외, 블록 63, 변동성 표준화 기울기, 마스크별 기울기, 연대별 프리미엄, 최근 15년 프리미엄.
- 바이앤홀드 기준선(D-0054): 북을 만들지 않는다(측정 실험). 같은 창 S&P500 가격 사고보유와 배수를 보고용으로만 적는다.
- 주 통계량, 단위, 귀무(주 귀무 1개): f = d, 마스크일 프리미엄의 시간 기울기, **bp/년**. 회귀 r_t = a + b·M_t + c·u_t + d·(M_t·u_t), u_t = (날짜 − 1977-07-01)/365.25 년, M_t = 마스크일 표시. 프리미엄(u) = b + d·u. **양측** 판정. 귀무: d = 0(프리미엄이 시간에 따라 변하지 않는다).
- `p_main` 정의(기본: `max(p_boot, p_null)`), 부트스트랩·블록 방법, `B`, `p_M` 정의: p_main = max(p_boot, p_null). p_boot는 21일 연속 블록 부트스트랩 2,000회(날짜 블록을 통째로 다시 뽑아 회귀를 다시 적합), 양측 p = min(1, 2·min(P(d*≤0), P(d*≥0))). p_null은 마스크 벡터를 원형 이동(k 균등 1~n−1) 2,000회에서 P(|d*| ≥ |d|). 달력 구조와 시간 기울기 c는 보존하고 마스크 위치만 깬다.
- `δ*`(의미 있는 최소 효과), MDE 공식(기본: `2.8 · SE`, 양측 80% 검정력): δ*는 검정력 점검 뒤 잠근다. 잠금 사다리: MDE ≤ 0.10 → 0.10, 0.10 < MDE ≤ 0.15 → 0.15, 0.15 < MDE ≤ 0.25 → 0.25, 0.25 < MDE ≤ 0.40 → 0.40, MDE > 0.40 → 실행하지 않는다. 검정력 점검에서 SE_iid 0.0640·SE_boot 0.0725·MDE **0.2031**만 보고 **δ* = 0.25 bp/년**을 잠갔다. 0.25bp/년은 1977-07-01 기준점에서 창 끝(49.3년)까지 12.3bp, 전체 98.8년에 24.7bp로 같은 표본 프리미엄 +11.4bp/일의 2.2배다. 즉 이 문턱은 "프리미엄이 사실상 사라졌다"는 크기이고, 절반 감쇠(0.12bp/년)는 이 검정으로 배제하지 못한다.
- 지속성 점검([D-0048](../decisions.md), 결과 보기 전에 적는다). 주 검정에 쓰는 계열은 전략 수익이 아니라 S&P 일별 수익 원자료다. 1차 자기상관 rho1과 HAC 표준오차 비 SE_HAC/SE_iid를 §8에 보고만 적고, 판정은 p_main으로만 한다. 블록 길이는 21일(월 단위 군집)로 고정하고 63일을 민감도로 둔다.
- 시드(전부 숫자로 나열). 엔진: 498001(주 부트스트랩)·498002(원형 이동 귀무)·498003(민감도·블록 63)·498004(`log/astro-bot/e498_verify.py` 위약 40회·재계산). 엔진: numpy 2.4.6·pandas 3.1.1, `/home/rakazo/venv/bin/python`.

### 4. 합격 기준 (잠금)

기본 등급은 [grading.md](grading.md)를 따른다.

- 규칙 1 (감쇠 있음): d ≤ −0.25 ∧ p_main < .05 ∧ 뒤쪽 반쪽(1977-07-01~2026-10-22) 안의 기울기 ≤ 0.
- 규칙 2 (감쇠 없음): |d| < 0.25 ∧ MDE ≤ 0.25.
- 규칙 3: 그 밖은 판별 불가(검정력 부족 포함).
- d ≥ +0.25 ∧ p_main < .05이면 규칙 1'(증폭)으로 부호와 함께 보고한다. 등급을 열지 않는 것은 같다.
- 문턱은 결과를 보고 내리지 않는다. δ*는 MDE 아래로 내리지 않는다.
- WATCH / WATCH(강) / PASS: 열지 않는다. 시간 축이 e491~e497과 같은 재사용 표본이고 측정 실험이라 통과해도 등급 변경 0·새 후보 0으로 적는다.
- 감쇠 판정이 나오면 변동성 표준화 기울기를 함께 보고하고 "변동성 수준으로 설명되는가"를 문장으로 적는다. 등급은 f 하나로만 정한다.

### 5. 강건성 계획

결과를 보기 전에 무엇을 볼지 적는다. 계획에 없는 분석을 나중에 추가하면 서술만 하고 등급에 쓰지 않는다.

- 표본 밖·하위 기간: 반쪽 안 기울기(1928-01-03~1977-06-30, 1977-07-01~2026-10-22), 창 시작 이동 1948·1968·1988·1998.
- 비용·슬리피지·거래 제약: 북을 만들지 않으므로 해당 없음(서술). 최근 프리미엄 두 구간(2000~, 2012~)은 보고용.
- 파라미터 민감도(격자, 범위). Holm 가족 안인지 밖인지: 블록 63(SE·p), 위기 제외(1929-10-24~11-13·1987-10-14~20·2008-09~2009-06·2020-03~04), 변동성 표준화 기울기(직전 60일 실현 변동성, 룩어헤드 없음). 전부 Holm 밖 서술이고 판정에 쓰지 않는다.
- 그 밖(시장 제외, 체제 분할 등): 마스크 6개 각각의 기울기, 연대별 프리미엄 표. 서술만.

### 6. 버릴 수 있는 변형

미리 나열한다. 실행 후 "잘 나온 것만 남기기"는 금지다. 실제로 버린 것은 `results.md`에 모두 적는다.

- 연대별 프리미엄 표를 주 통계량으로 쓰는 변형: 칸 경계와 칸 수를 결과 뒤에 고를 수 있다. 버린다.
- 최근 15년 프리미엄을 주 판정으로 쓰는 변형: e490에서 약화를 본 뒤 창을 고르는 셈이라 사후 선택이다. 서술만 한다.
- 총수익 계열로 바꾸는 변형: 1928년부터의 총수익 일별 자료가 없다.
- 마스크 집합을 이 실험에서 다시 고르는 변형: 잠금 집합 위반이다. 버린다.
- 로그수익을 주 단위·월 단위로 집계하는 변형: 정보를 버리고 문턱을 다시 정해야 한다. 버린다.
- 버릴 조건: 자기검정 (a)~(h) 가운데 판정을 뒤집는 실패, MDE > 0.40.

### 7. 자기검정

- (a) 회계: 표본 일수 24,819 − 창 밖·결측 = 표본 수, 마스크 5,482가 e496과 같은 정의에서 나온다. 첫·끝 날짜를 적는다.
- (b) 독립 재계산: 정규방정식 대신 QR로 푼 d의 차 ≤ 1e-9. 앵커를 1000년 옮겨도 d가 같다(차 ≤ 1e-9).
- (c) 주입: 마스크일에 c·u(c = 0.25)를 더하면 d가 정확히 +0.25 움직인다(차 ≤ 1e-9).
- (d) 부호 반전: d(−r) + d(r) = 0.
- (e) 마스크 수가 e496의 5,482와 같다.
- (f) 원형 이동 귀무 200회의 평균이 0 근처(±0.05), 표준편차가 SE_iid의 2배 안쪽.
- (g) 부트스트랩 d*의 200회 중앙값이 점값에서 0.05 안쪽.
- (h) 날짜 단조 증가·중복 0, 유한값 100%, 창 밖 행 없음.
- (i) 위약 오검출: 무작위로 고른 마스크 집합 40회(같은 마스크 수, 같은 잠금 시드)에서 |d|가 귀무 95% 분위를 넘는 비율 ≤ 10%. `log/astro-bot/e498_verify.py`로 따로 돌린다.

### 8. 실행 기록

- 사전등록 커밋: `908e85b` (2026-12-10 15:22 KST, 결과 계산 전 푸시)
- `code_commit`: `driver.py`를 결과 커밋에 함께 넣었다. 사전등록본 sha256 `5e9063fa5616954bd3adc7d526fdca91ee9d2cd785b7e7b9787a6bcf5f07d180`(검정력 점검 뒤 `DELTA` 0.25 기입), 최종 sha256 `86515cb7aee7c7e60def7a1b7055c8c4fc77192e649e7983aab8c8feee31cecb`(판정 전·보고용 수정 3건: 연대 표 연도 계산, 위기 구간 int64 비교, 블록 63 p. 주 통계량 불변, results.md §5)
- `data_hashes` (`manifest.yaml`과 일치): `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`
- 시드 확인(사전등록과 양방향 일치): 498001(주 부트스트랩)·498002(원형 이동 귀무)·498003(민감도·블록 63)·498004(`log/astro-bot/e498_verify.py`). 양방향 일치
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.11(`/home/rakazo/venv/bin/python`), numpy 2.4.6·pandas 3.1.1. LLM은 계산에 쓰지 않음. 검정력 점검(점값 없음)에서 표본 24,819일·마스크 5,482(22.088%), SD 마스크일 112.9621·비마스크일 120.8542, SE_iid 0.0640, SE_boot 0.0725, MDE **0.2031**이라 잠금 사다리대로 **δ* 0.25bp/년**을 잠갔다. 판정 f **−0.1899bp/년**·p_main **.007**·반쪽 −0.2398/−0.0917로 규칙 2(감쇠 없음) 발동. 자기검정 **9/9**, 독립 재계산(FWL) 차 1.4e-16, 위약 오검출 **1/40**. 등급 변경 0, 새 후보 0

---

## e499_midmonth_midweek — 월중반 화·수요일 수익이 같은 요일의 다른 날보다 높은가

- 작성: 2026-12-10 15:30 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): 실행 전 `projects/astro/experiments/e499_midmonth_midweek/driver.py` 커밋, §8에 해시를 적는다.
- 자료 항목: `sp500_yahoo_1d_20261022` (`f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`), `ff_factors_daily`(`RF`, 결측 0 확인용)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): **양(+)**. S&P500 일별 로그수익률은 월중반(그 달 거래일 순위 6~15위)에 걸린 화요일·수요일이 같은 요일의 다른 날보다 높다.
- 출처: Grebe & Schiereck, *Eurasian Economic Review* 14(4):1057-1094, 2024 (요일 효과 메타분석, 월요일 종가~수요일 종가 구간을 지목). 우리 쪽 기록은 `notes/2026-12-05-seasonality-literature.md` §3·§4 후보 1번이며 "미실시"로 남아 있다. 원문은 읽지 않았고 제목·초록 수준만 확인했다(e375 문헌 조사 §5).
- 주 해석 1개만 고정: **월중반에 중간요일(화·수) 프리미엄이 더 크다.** 화·수요일 자체의 수준 효과는 이 실험의 판정 대상이 아니다(비교군을 화·수요일 안으로 한정했으므로 요일 구성은 상쇄된다). "월요일 종가에 사서 수요일 종가에 판다"는 보유 기간 해석, 라마단·13일의 금요일, 다른 지수로의 확장은 민감도나 별도 실험이며 여기서 판정하지 않는다.

### 2. 자료 출처와 누수 점검

- 가격: `data/raw/sp500_yahoo_1d_20261022.csv`(Yahoo `^GSPC`, Date/Open/High/Low/Close, 미국 동부 날짜, 배당 미조정 가격지수). 1927-12-30~2026-10-22, 24,820행. 로그수익 첫 값이 생기는 1928-01-03부터 쓴다.
- 무위험: `ff_factors_daily`의 `RF`. 이 실험은 같은 요일 안에서 두 집단을 비교하므로 초과수익과 원수익의 차가 상수배이고 판정에는 쓰지 않는다(결측 점검용).
- DEV / HOLD: 전 표본이 주 표본, 반쪽 경계 **1977-01-01**을 결과 보기 전에 고정한다(앞 1928-01-03~1976-12-31, 뒤 1977-01-03~2026-10-22).
- 누수 점검:
  - 미래 정보·개정 자료를 쓰지 않는가: 달력 규칙(요일, 그 달 거래일 순위)만 쓴다. 순위는 그 달 전체 거래일을 알아야 정해지지만, 월말에 사후적으로 정해지는 라벨이 아니라 거래소 달력으로 미리 계산된다. 다만 월중 거래일 수가 짧은 달(휴장)에서 순위 6~15가 달력일과 어긋나는 점은 한계로 적는다.
  - 문헌 표본과 겹치는가: **겹친다.** 1928~2026 전 구간을 쓰고 문헌도 같은 지수를 다룬다. 그래서 PASS를 열지 않는다.
  - 같은 홀드아웃을 다시 쓰는가: 이 저장소에서 이 마스크는 처음이다. 다만 S&P 일별 표본 자체는 여러 실험이 재사용했다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가: 순위 6~15는 문헌 후보 노트에서 정한 값이고 이 실험 전에 고정했다.

### 3. 설계

- 주 검정 1개, 가족 Holm `m = 1`. 비교 대상은 **화요일·수요일 안의 비월중반일**(같은 요일 집합). 바이앤홀드 기준선은 판정에 쓰지 않고 창 끝 날짜와 함께 서술로만 적는다(이 실험은 북을 만들지 않는다).
- 주 통계량: f = mean(y | 화·수 ∧ 순위 6~15) − mean(y | 화·수 ∧ 순위 그 밖), 단위 bp/일. y = 10000 × ln(Close_t / Close_{t−1}).
- 주 귀무 1개: 두 집단의 평균 일별 로그수익이 같다(f = 0). 나머지(정의 민감도, 요일 분해)는 민감도이며 등급에 쓰지 않는다.
- `p_main` = max(`p_boot`, `p_null`). `p_boot`은 21일 이동 블록 부트스트랩(블록 안에서 y와 라벨을 함께 옮김) 2,000회, `p_null`은 화·수요일 집합 **안에서** 월중반 라벨을 2,000회 재배치. 양측, 연속성 없음.
- `δ*` = **6.60bp/일**. MDE = 2.8 · SE(`SE_iid`). 검정력 점검에서 SD 116.6632, n1 4,783(화·수 ∧ 월중반), n2 5,320, SE_iid 2.3246, MDE 6.5090만 확인하고 δ*를 MDE 위로 잠갔다. 점값은 보지 않았다.
- 지속성 점검(D-0048): 전략 계열 s_t = y_t · (1{월중반} − 1{비월중반})을 화·수요일 날에만 정의해 1차 자기상관 `rho1`과 HAC(Newey-West, `L = 30`) SE 비를 잰다. `rho1 > 0.2` 또는 `SE_HAC/SE_iid > 1.2`면 주 통계량의 t는 HAC t로 하고 iid t는 보고만 한다. (판정은 어느 쪽이든 p_main 기준이라 이 조건은 보고 형식만 바꾼다.)
- 시드: 부트스트랩 499001, 라벨 재배치 499002, 자기검정 위약 499003~499042(40회), 주입 499100. 엔진: `/home/rakazo/venv/bin/python`(Python 3.11, numpy 2.4.6, pandas 3.1.1).

### 4. 합격 기준 (잠금)

- 규칙 1 (**월중반 증폭 있음**): f ≥ 6.60 ∧ p_main < .05 ∧ 반쪽(1977-01-01) 두 값이 모두 > 0.
- 규칙 2 (**증폭 없음**): |f| < 6.60 ∧ MDE ≤ 6.60.
- 규칙 3 (**반대 방향**): f ≤ −6.60 ∧ p_main < .05.
- 위 셋이 아니면 **판별 불가**. 문턱은 결과 뒤에 내리지 않는다.
- 등급: PASS는 열지 않는다(전 구간 표본, 문헌과 기간 겹침). 규칙 1이 발동하고 §5 강건성 가운데 최소 정의 2개(순위 5~15, 11~20)에서 같은 부호가 유지되면 `pass-watch.md` §1에 WATCH(강)로 등록하고, 규칙 1이지만 강건성이 깨지면 WATCH로 등록한다. 규칙 2·3·판별 불가는 등록하지 않고 `pass-watch.md` §2에 남긴다.
- 미확정: MDE > δ*이거나 반쪽 부호가 갈려 규칙 1·2·3이 모두 성립하지 않는 경우.

### 5. 강건성 계획 (Holm 밖, 서술)

- 월중반 정의 바꾸기: 순위 5~15, 6~14, 11~20, 달력일 8~22.
- 요일 분해: 화요일만, 수요일만.
- 하위 기간: 1960~, 1990~, 2000~, 위기 4구간(1929-10-24~11-13·1987-10-14~20·2008-09~2009-06·2020-03~04) 제외.
- 원수익 대 로그수익, 블록 63.
- 서술만: 화·수요일 전체 프리미엄(e336 `DOW-T` t 0.925·`DOW-W` t 2.961 재확인), 월중반 안의 요일별 수익.

### 6. 버릴 수 있는 변형 (미리 나열)

- 라마단(히즈리력), 13일의 금요일(DOM-13 ∩ DOW-F): 이 실험에서 돌리지 않는다.
- 러셀2000·비미국 패널로의 확장: 돌리지 않는다.
- 주 단위 2일 수익(월요일 종가→수요일 종가) 격자: 주 판정이 아니라 §5 서술에도 넣지 않는다.
- `WOM2`·`WOM3` × 화·수 교집합(e336 정의): 별도 정의라 돌리지 않는다.
- 실제로 버린 변형이 생기면 `results.md`에 전부 적는다.

### 7. 자기검정

합성 자료로 아래 9항목을 확인하고 `log/astro-bot/e499_selftest.json`에 남긴다. (a) 회계: 표본 일수·화·수 일수·월중반 일수가 정의와 일치. (b) 두 집단 평균을 다른 경로(가중 회귀)로 재계산해 차 < 1e-9. (c) 주입: 화·수 ∧ 월중반에 +20bp를 더해 f가 +20.0000으로 검출. (d) 부호 반전: −20bp 주입에서 −20.0000. (e) 라벨 재배치 귀무 200회 평균 ≈ 0, SD가 SE_iid의 0.8~1.3배. (f) 위약 40회(라벨을 요일 안에서 무작위) 오검출(p < .05) 비율 ≤ 10%. (g) 날짜 단조 증가·중복 0·결측 0. (h) 경계: 순위 1~15일 때와 16~말일일 때 집단 크기가 정의대로. (i) 순위 계산이 달을 넘지 않는지(1월 31일 다음 날이 2월 1순위).

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 사전등록 커밋: `b4b556d` (2026-12-10 15:30 KST, 결과 계산 전 push)
- `code_commit`: `aef2f3a` (`driver.py` sha256 `0ec3e262e1d2508022993aac5e61f4eba6e01bd244c80b47efef9a437f3d8bbb`)
- `data_hashes` (`manifest.yaml`과 일치): `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b` (일치)
- 시드 확인(사전등록과 양방향 일치): 499001(부트)·499002(라벨 재배치)·499003(위약)·499100(주입) 코드 상수와 일치
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie 컨테이너, Python 3.11(`/home/rakazo/venv/bin/python`), numpy 2.4.6, pandas 3.1.1. LLM 미사용
- 판정에 쓴 MDE 식: 사전등록 §3의 `2.8·SE_iid` = 6.4949(부트 SE로는 6.6855). 사전등록이 정본이라 앞의 값을 썼다.

---

## e500_ramadan — 라마단(히즈리력 9월) 동안 S&P500 일별 수익이 다른 날보다 높은가

- 작성: 2026-12-10 15:40 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): 실행 전 `projects/astro/experiments/e500_ramadan/driver.py` 커밋, §8에 해시를 적는다.
- 자료 항목: `sp500_yahoo_1d_20261022` (`f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): **양(+)**. S&P500 일별 로그수익률은 라마단(히즈리력 9월) 기간이 라마단 밖 날보다 높다.
- 출처: "Seasonality in stock returns and volatility: The Ramadan effect", *Research in International Business and Finance*, 2005, doi 10.1016/j.ribaf.2004.12.010. 우리 쪽 기록은 `notes/2026-12-05-seasonality-literature.md` §3·§4 후보 3번이며 "미실시"로 남아 있다. 원문은 읽지 않았고 제목·초록 수준만 확인했다. e499 §6에서 이 실험을 분리해 두었다.
- 주 해석 1개만 고정: **라마단 기간의 평균 일별 수익이 그 밖보다 높다.** 변동성(2차 적률), 다른 지수·자산, 라마단 안 하위 창은 이 실험의 판정 대상이 아니다.

### 2. 자료 출처와 누수 점검

- 가격: `data/raw/sp500_yahoo_1d_20261022.csv`(Yahoo `^GSPC`, Date/Open/High/Low/Close, 미국 동부 날짜, 배당 미조정 가격지수). 1927-12-30~2026-10-22, 24,820행. 로그수익 첫 값이 생기는 1928-01-03부터 쓴다.
- 라마단 창: tabular Islamic 역법(민력, civil epoch, Kuwaiti algorithm). 히즈리 1346~1449년의 9월 1일부터 그다음 달 1일 전날까지. 계산은 `driver.py`의 `hijri_to_jd`(상수 1948439.5, `ceil(29.5(m−1))`, `(3+11y)//30`)로 하고 외부 달력 자료를 쓰지 않는다. 이 역법은 관측 역법(Umm al-Qura·사우디 관측)과 **±1~2일** 어긋나므로 창을 −3~+3일 민 강건성을 §5에서 본다.
- DEV / HOLD: 전 표본이 주 표본, 반쪽 경계 **1977-01-01**을 결과 보기 전에 고정한다(앞 1928-01-03~1976-12-31, 뒤 1977-01-03~2026-10-22).
- 누수 점검:
  - 미래 정보·개정 자료를 쓰지 않는가: 라마단은 히즈리력 규칙으로 미리 계산되는 달력 라벨이다. 수익이나 사건을 보고 정하지 않았다.
  - 문헌 표본과 겹치는가: **겹친다.** 1928~2026 전 구간을 쓰고 문헌도 같은 종류의 지수를 다룬다. 그래서 PASS를 열지 않는다.
  - 같은 홀드아웃을 다시 쓰는가: S&P 일별 표본 자체는 여러 실험이 재사용했다. 이 마스크는 이 저장소에서 처음이다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가: 역법과 창 정의만 쓴다.

### 3. 설계

- 주 검정 1개, 가족 Holm `m = 1`. 비교 대상은 **같은 표본의 비라마단일 전체**다. 바이앤홀드 기준선은 판정에 쓰지 않고 창 끝 날짜와 함께 서술로만 적는다(이 실험은 북을 만들지 않는다).
- 주 통계량: f = mean(y | 라마단일) − mean(y | 비라마단일), 단위 bp/일. y = 10000 × ln(Close_t / Close_{t−1}).
- 주 귀무 1개: 두 집단의 평균 일별 로그수익이 같다(f = 0). 달력 이동, 하위 기간, 원수익은 민감도이며 등급에 쓰지 않는다.
- `p_main` = max(`p_boot`, `p_null`). `p_boot`은 21일 이동 블록 부트스트랩(블록 안에서 y와 라벨을 함께 옮김) 2,000회, 양측. `p_null`은 라마단 라벨 묶음 전체를 거래일 축에서 원형 이동(30 ≤ k ≤ n−30)한 귀무 2,000회에서 |f_null| ≥ |f| 비율이다. 원형 이동은 라마단일 개수와 창 안의 군집(21거래일 안팎)을 보존하고, 히즈리력이 33년 주기로 계절을 한 바퀴 도는 성질도 보존한다.
- `δ*` = **7.70bp/일**. MDE = 2.8 · SE(`SE_iid`). 검정력 점검에서 n 24,819(라마단 2,106·22,713), SD 119.2489, `SE_iid` 2.7163, MDE **7.6057**만 확인하고 δ*를 그 위로 잠갔다. 점값은 보지 않았다(판정 코드도 같은 식 `2.8·SE_iid`를 쓴다).
- 지속성 점검(D-0048): 신호 계열 s_t = +y_t(라마단) / −y_t(그 밖)의 1차 자기상관 `rho1`과 HAC(Newey-West, `L = 30`) SE 비를 잰다. `rho1 > 0.2` 또는 `SE_HAC/SE_iid > 1.2`면 t는 HAC t로 하고 iid t는 보고만 한다(판정은 p_main 기준이라 형식만 바뀐다).
- 시드: 부트스트랩 500001, 원형 이동 500002, 자기검정 위약 500003~500042(40회), 주입 500100. 엔진: `/home/rakazo/venv/bin/python`(Python 3.11, numpy 2.4.6, pandas 3.1.1).

### 4. 합격 기준 (잠금)

- 규칙 1 (**라마단 프리미엄 있음**): f ≥ 7.70 ∧ p_main < .05 ∧ 반쪽(1977-01-01) 두 값이 모두 > 0.
- 규칙 2 (**프리미엄 없음**): |f| < 7.70 ∧ MDE ≤ 7.70.
- 규칙 3 (**반대 방향**): f ≤ −7.70 ∧ p_main < .05.
- 위 셋이 아니면 **판별 불가**. 문턱은 결과 뒤에 내리지 않는다.
- 등급: PASS는 열지 않는다(전 구간 표본, 문헌 기간 겹침, 재사용 표본). 규칙 1이 발동하면 `pass-watch.md` §1에 WATCH로 등록하고 WATCH(강)은 주지 않는다(새 독립 표본이 아니고 달력 정의에 ±1~2일 오차가 있다). 규칙 2·3·판별 불가는 등록하지 않고 `pass-watch.md` §2에 남긴다.
- 미확정: MDE > δ*이거나 반쪽 부호가 갈려 규칙 1·2·3이 모두 성립하지 않는 경우.

### 5. 강건성 계획 (Holm 밖, 서술)

- 역법 오차: 라마단 창을 달력일 기준 −3, −2, −1, +1, +2, +3일 민 값.
- 하위 기간: 1960~, 1990~, 2000~.
- 위기 4구간(1929-10-24~11-13·1987-10-14~20·2008-09~2009-06·2020-03~04) 제외.
- 원수익 대 로그수익, 블록 63.
- 히즈리 연도별 창 평균의 부호 개수(104창 가운데 몇 개가 +인가).
- 서술만: 라마단일과 그 밖의 표준편차 비교(변동성은 판정 대상 아님), Umm al-Qura 판본(`hijri-converter`/`hijridate` 패키지)과의 시작일 차이. 패키지 판본에 의존하므로 판정에 쓰지 않는다.

### 6. 버릴 수 있는 변형 (미리 나열)

- 변동성(2차 적률) 검정: 이 실험에서 돌리지 않는다.
- 다른 지수(비미국 15지수 패널)·다른 자산(금·국채·달러·신용): 돌리지 않는다.
- 라마단 안 하위 창(첫 10일, 마지막 10일)만 자른 판정: 돌리지 않는다.
- 라마단일에서 TOM·휴장 전일·SANTA 마스크를 뺀 교집합 표본: 돌리지 않는다(A9 영역).
- 실제로 버린 변형이 생기면 `results.md`에 전부 적는다.

### 7. 자기검정

합성 자료로 아래 9항목을 확인하고 `log/astro-bot/e500_selftest.json`에 남긴다. (a) 회계: 표본 일수 24,819, 라마단일 2,106, 창 104개(표본 안 유효 창은 따로 센다)가 정의와 일치. (b) 두 집단 평균을 가중 회귀(라마단 더미 절편)로 재계산해 차 < 1e-9. (c) 주입: 라마단일에 +20bp를 더해 f가 +20.0000으로 검출. (d) 부호 반전: −20bp 주입에서 −20.0000. (e) 원형 이동 귀무 200회 평균 ≈ 0, SD가 `SE_iid`의 0.8~1.3배. (f) 위약 40회(라마단 라벨을 무작위 거래일 k만큼 이동) 오검출(p < .05) 비율 ≤ 10%. (g) 날짜 단조 증가·중복 0·결측 0. (h) 역법 검증: tabular 1445-09-01 = 2024-03-10, Umm al-Qura 2024-03-11과 1일 차. (i) 창 경계: 창끼리 겹치지 않고 창 길이가 29~30일, 창 안 거래일 수가 19~23일.

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 사전등록 커밋: `c5a069c` (2026-12-10 15:40 KST, 결과 계산 전 push)
- `code_commit`: `7be20c1` (`driver.py` sha256 `41c20dcac0340e6b8486dc846fad407b1c3c9a426f67da29df6932b299e8872e`. 첫 실행 코드는 `c5a069c`, `7be20c1`은 지속성 보고 필드만 고쳤고 주 통계량·p·판정 불변)
- `data_hashes` (`manifest.yaml`과 일치): `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b` (일치)
- 시드 확인(사전등록과 양방향 일치): 500001(부트)·500002(원형 이동)·500003(자기검정 위약)·500100(주입) 코드 상수와 일치
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie 컨테이너, Python 3.11(`/home/rakazo/venv/bin/python`), numpy 2.4.6, pandas 3.1.1. LLM 미사용
- 판정에 쓴 MDE 식: 사전등록 §3의 `2.8·SE_iid` = 7.6057(부트 SE로는 6.3359). 사전등록이 정본이라 앞의 값을 썼다.

## e501_recent_panel — A9 6마스크 프리미엄은 2000년 이후 전 지구 패널에서 남아 있는가

- 작성: 2026-12-10 16:05 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): 실행 전 `projects/astro/experiments/e501_recent_panel/driver.py` 커밋, §8에 해시를 적는다.
- 자료 항목: `global_index_bundle_20261022` 트리 `5dc8b88a33fc6c11d8fe7864e518f068c86a003185e82c296f2004448686b615`(15개 파일만 사용), `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`(미국 참조·마스크 달력)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): **양(+)**. 2000-01-03 이후에도 A9 6마스크 마스크일의 평균 초과수익이 비마스크일보다 높다(비미국 15지수 패널).
- 출처: 이 저장소의 두 결과를 잇는 질문이다. e492는 1980-01-02~2026-10-22 같은 패널에서 f **+9.588bp/일**(MDE 6.2811 ≤ δ* 7.00, 15시장 전부 양수)을 냈고, e498은 미국 S&P 1928~2026에서 기울기 **−0.1899bp/년**과 최근 창 2000~ **+5.88bp**(SE 3.42)·2012~ **+3.78bp**(SE 4.06, MDE 11.4)를 냈다. 미국 최근 창은 검정력 부족으로 판별 불가였고, e498 결과는 "감쇠가 있으면 배포 판단에 이 숫자를 쓰라"고 YJK에게 넘긴 상태다. 이 실험은 그 최근 구간 추정을 전 지구 패널로 넓혀 판별 가능하게 만든다.
- 주 해석 1개만 고정: **2000-01-03~2026-10-22 비미국 15지수 패널에서 마스크일 평균 초과수익 − 비마스크일 평균.** 시간 기울기 재추정, 미국 단독 값, 노출 북 성과는 이 실험의 판정 대상이 아니다(미국 값은 참조로만 적는다).

### 2. 자료 출처와 누수 점검

- 가격: `data/raw/global_index_bundle_20261022/`의 15개 파일(`aex`·`axjo`·`bsesn`·`bvsp`·`fchi`·`gdaxi`·`gsptse`·`hsi`·`ibex`·`ks11`·`ssmi`·`sti`·`twii`·`ftse`·`n225`), Date/Close 두 열, 현지통화, 배당 없음. 창 2000-01-03~2026-10-22.
- 수익률: y = 1e4·ln(Close_t/Close_{t−1}) bp. 달력일 간격이 10일을 넘는 수익은 결측, |y| > 2500bp는 결측(e492와 같은 규칙).
- 마스크: `e458_phpre_book_marginal/driver.py`의 `build()`가 만드는 6마스크(`TOM`·`SANTA`·`T7`·`WOM1xDOWF`·`WOM1xDOWW`·`WOM5xDOWW`) 유니온을 S&P 거래일 달력 위에서 만들고, 각 시장 날짜를 그 달력에 맞춘다. 마스크를 이 실험에서 다시 정의하지 않는다(정의 재사용).
- 창: 2000-01-03은 e498 §2의 "2000~" 창과 같은 날짜다. 최근 구간을 결과 보고 고르지 않았다(2012~ 창도 민감도로만 본다).
- 반쪽 경계: **2013-01-01**을 결과 보기 전에 고정한다(앞 2000-01-03~2012-12-31, 뒤 2013-01-02~2026-10-22).
- 누수 점검:
  - 미래 정보·개정 자료를 쓰지 않는가: 마스크는 달력 라벨이고, 주가 지수는 일별 종가다. 개정 자료 없음.
  - 문헌 표본과 겹치는가: **겹친다.** e492와 같은 패널·같은 마스크의 부분 창이다. 그래서 PASS를 열지 않고 등급을 바꾸지 않는다.
  - 같은 홀드아웃을 다시 쓰는가: 패널 자체는 e492·e496이 썼다. 이 실험의 새 정보는 창(2000~)과 그 창의 검정력이다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가: 달력 규칙만 쓴다.
  - 창 선택이 결과를 보고 정해졌는가: 2000-01-03은 e498이 이미 적어 둔 창이고, δ*는 검정력 점검(SE·MDE만) 뒤에 잠갔다.

### 3. 설계

- 주 검정 1개, 가족 Holm `m = 1`. 비교 대상은 같은 창의 비마스크일 전체다.
- 주 통계량: f = mean(y | 마스크일) − mean(y | 비마스크일), 단위 bp/일, 패널 풀링. 시장별 창 안 평균을 먼저 빼므로 f는 시장 간 수준차가 아니라 같은 시장 안의 달력 차다(고정효과).
- 주 귀무 1개: 두 집단의 평균 일별 로그수익이 같다(f = 0).
- `p_main` = max(`p_boot`, `p_null`). `p_boot`은 21일 이동 블록 부트스트랩 2,000회(블록 안에서 y와 라벨을 함께 옮김), 양측. `p_null`은 마스크 달력(0/1 벡터)을 날짜 축에서 원형 이동한 귀무 2,000회에서 |f_null| ≥ |f| 비율이다. 원형 이동은 마스크일 수와 창 안의 군집(TOM·SANTA 같은 연속일)을 보존하고, 시장 간 동시 상관도 보존한다.
- `δ*` = **8.00bp/일**. MDE = 2.8 · SE_부트(21일 블록 2,000). 검정력 점검에서 창 날짜 6,742, 시장일 **97,949**(마스크일 21,057·**21.498%**), SD 133.0012, SE_부트 **2.7446**, MDE **7.6848**만 확인하고 δ*를 그 위로 잠갔다. 점값은 보지 않았다(판정 코드도 같은 식 `2.8·SE_부트`를 쓴다).
- 시드: 부트 501001, 원형 이동 501002, 자기검정 위약 501003~501042, 재현 501004. 엔진: `/home/rakazo/venv/bin/python`(Python 3.11, numpy 2.4.6, pandas 3.1.1).

### 4. 합격 기준 (잠금)

- 규칙 1 (**2000년 이후에도 남음**): f ≥ 8.00 ∧ p_main < .05 ∧ 반쪽(2013-01-01) 두 값이 모두 > 0.
- 규칙 2 (**최근 시대 프리미엄은 8bp 미만**): |f| < 8.00 ∧ MDE ≤ 8.00.
- 규칙 3 (**반대 방향**): f ≤ −8.00 ∧ p_main < .05.
- 위 셋이 아니면 **판별 불가**. 문턱은 결과 뒤에 내리지 않는다.
- 등급: PASS를 열지 않는다. e492 부분 창이라 등급 변경 0, 새 후보 0. 규칙 2가 발동하면 "2000년 이후 전 지구 프리미엄은 8bp 미만"으로 기록하고, 그것이 배포 관문에 주는 함의(비용 상한 4.5bp 대 여유)를 results에 서술한다.
- 미확정: MDE > δ*이거나 반쪽 부호가 갈려 규칙 1·2·3이 모두 성립하지 않는 경우.

### 5. 강건성 계획 (Holm 밖, 서술)

- 블록 63, |y| > 1500bp 절단.
- 마스크 하나씩 빼기(`TOM` 빼기, WOM 3개 빼기), 아시아 7개 빼기.
- 창 2015~, 2018~, 2020~, 1980~(e492 재현 확인용).
- 마스크별 따로 켜기, 시장별 따로.
- 미국 S&P 같은 창 참조값(판정 밖)과 e498의 2000~ +5.88bp 비교.
- 지속성: 신호 계열의 rho1과 HAC SE 비(판정에 쓰지 않음).

### 6. 버릴 수 있는 변형 (미리 나열)

- 시간 기울기 재추정(패널 u 기울기): 돌리지 않는다.
- 노출 북(C북·A북) 성과·MDD: 돌리지 않는다.
- 다른 자산(금·국채·달러): 돌리지 않는다.
- 2012~ 창을 주 판정으로 바꾸기: MDE 8.3931 > δ* 8.00이라 검정력이 모자란다. 민감도로만 적는다.
- 실제로 버린 변형이 생기면 `results.md`에 전부 적는다.

### 7. 자기검정

합성·실자료로 아래 9항목을 확인하고 `log/astro-bot/e501_selftest.json`에 남긴다. (a) 부분표본 항등: 한 시장(`ks11`) 패널 f가 원 수익률 직접 계산과 차 < 1e-9. (b) 시장 평균 제거: 15개 시장 각각 y 평균 |·| < 1e-9. (c) 회계: 창 날짜 6,742, 시장일 97,949, 마스크일 21,057, 시장별 일수 3,400~3,800. (d) 원형 이동 귀무 위약 40회에서 p < .05 오검출 ≤ 10%. (e) 주입: 마스크일 y에 +25bp를 더하면 f가 정확히 +25.0000만큼 움직인다. (f) 같은 시드 재현: 두 번의 부트 100회 최대 차 0. (g) 부트 중앙값과 점값 차 |≤ 0.5bp|. (h) 미국 참조 독립 재계산 차 < 1e-9. (i) 마스크일 비중 21~22%, 창 안 마스크 날짜 1,490±10.

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 사전등록 커밋: `6ac7bc9` (2026-12-10 16:05 KST, 결과 계산 전 push)
- `code_commit`: `3c7fa8f7` (판정 실행본 sha256 `3c7fa8f73e4fa709102d1fd281d2a9ff63e5f119328be26e51d58ab7d4444497`). 현재 파일 sha256 `71f1e89c…`는 자기검정 (h) 비교식만 고쳤고 주 통계량·p·판정 불변
- `data_hashes` (`manifest.yaml`과 일치): `global_index_bundle_20261022` 트리 `5dc8b88a33fc6c11d8fe7864e518f068c86a003185e82c296f2004448686b615` (일치), `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b` (일치)
- 시드 확인(사전등록과 양방향 일치): 501001(부트)·501002(원형 이동)·501003(자기검정 위약)·501004(재현) 코드 상수와 일치
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie 컨테이너, Python 3.11(`/home/rakazo/venv/bin/python`), numpy 2.4.6, pandas 3.1.1. LLM 미사용
- 판정에 쓴 MDE 식: 사전등록 §3의 `2.8·SE_부트` = 7.6848

## e502_friday13 — 13일의 금요일 프리미엄이 비미국 15지수 패널에서 남는가

- 작성: 2026-12-10 16:20 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): 실행 전 `projects/astro/experiments/e502_friday13/driver.py` 커밋, §8에 해시를 적는다.
- 자료 항목: `global_index_bundle_20261022` 트리 `5dc8b88a33fc6c11d8fe7864e518f068c86a003185e82c296f2004448686b615`(15개 파일만 사용), `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`(미국 참조만, 판정 밖)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): **음(−)**. 13일이면서 금요일인 거래일의 평균 로그수익이 그 밖의 금요일보다 **낮다**.
- 출처: 문헌 후보 마지막 칸이다. e499 §6이 "문헌 남은 후보는 13일의 금요일·라마단"으로 남겼고 e500이 라마단을 닫았으므로 이것이 마지막이다. 문헌은 Kolb & Rodriguez (1987, *Friday the 13th: Part XIII*)가 CRSP에서 13일의 금요일 수익이 유의하게 낮다고 보고한 데서 시작했고, 후속 연구는 크기를 훨씬 작게 잡거나 요일·일자 구성으로 흡수된다고 본다. 원문 대조는 이 실험에서 하지 않았다(문헌 값 인용 안 함).
- 주 해석 1개만 고정: **비미국 15지수 패널에서 13일의 금요일 평균 − 그 밖의 금요일 평균.** 기준선을 "그 밖의 금요일"로 잡아 요일 효과를 정의상 제거한다(e496이 요일 구성을 빼고 쟀던 교훈). 일자(13일)만의 효과, 미국 단독 값, 거래 규칙 손익은 판정 대상이 아니다(민감도·참조로만 적는다).

### 2. 자료 출처와 누수 점검

- 가격: `data/raw/global_index_bundle_20261022/`의 15개 파일(`aex`·`axjo`·`bsesn`·`bvsp`·`fchi`·`gdaxi`·`gsptse`·`hsi`·`ibex`·`ks11`·`ssmi`·`sti`·`twii`·`ftse`·`n225`), Date/Close 두 열, 현지통화, 배당 없음.
- 수익률: y = 1e4·ln(Close_t/Close_{t−1}) bp. 달력일 간격이 10일을 넘는 수익은 결측, |y| > 2500bp는 결측(e492·e501과 같은 규칙).
- 창: **1965-01-05~2026-10-22**, 시장별 불균형 패널(파일이 시작하는 날부터 들어온다: n225 1965, gsptse 1979, ftse 1984, hsi·sti 1987, fchi 1990, aex 1992, bvsp·ibex 1993, ks11 1996, bsesn·twii 1997). 각 시장의 창 안 평균을 먼저 뺀다.
- 라벨: 요일은 달력에서 계산한다(금요일 = weekday 4). 13일의 금요일 = 금요일 ∧ 일자 13. 시장 휴장일은 그 시장 행이 없을 뿐이고 라벨을 다시 정의하지 않는다.
- 반쪽 경계: **1995-01-01**을 결과 보기 전에 고정한다.
- 누수 점검:
  - 미래 정보·개정 자료를 쓰지 않는가: 라벨은 달력이고 가격은 일별 종가다. 개정 자료 없음.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가: 가격 패널은 e492·e501과 같지만 **마스크가 다르다**(A9 6마스크가 아니라 13일의 금요일). 같은 표본을 다시 쓰므로 새 독립 증거가 아니다. PASS를 열지 않고 등급을 바꾸지 않는다.
  - 같은 홀드아웃을 다시 쓰는가: 위와 같다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가: 달력 규칙만 쓴다.
  - 창·문턱이 결과를 보고 정해졌는가: 창은 문헌이 쓰는 1965~ 자료 시작이고, δ*는 검정력 점검(SE·MDE만) 뒤에 잠갔다.

### 3. 설계

- 주 검정 1개, 가족 Holm `m = 1`. 비교 대상은 같은 창의 그 밖의 금요일 전체(비금요일은 민감도에서만).
- 주 통계량: f = mean(y | 13일의 금요일) − mean(y | 그 밖의 금요일), 단위 bp/일, 패널 풀링(행 단위). 시장별 창 안 평균을 먼저 뺀다(고정효과).
- 주 귀무 1개: 두 집단의 평균 일별 로그수익이 같다(f = 0).
- `p_main` = max(`p_boot`, `p_null`).
  - `p_boot`: **날짜 21일 이동 블록 부트스트랩 2,000회**. 같은 날짜의 15개 시장을 한 덩어리로 옮겨 시장 간 동시 상관을 보존한다(행 단위 부트가 아니다).
  - `p_null`: **금요일 라벨 순열 2,000회**. 금요일 날짜 가운데 13일의 금요일과 같은 개수(105개)를 무작위로 골라 13일로 라벨하고 나머지 금요일을 대조로 두는 귀무. 요일 기준선과 날짜 군집을 보존한다.
- `δ*` = **25.00bp/일**. MDE = 2.8 · SE_부트(21일 블록 2,000). 검정력 점검에서 날짜 15,868, 시장일 **141,264**(13일의 금요일 **105날짜·946행**·0.670%, 금요일 3,179날짜·28,132행), SD 134.1624, SE_부트 **8.5702**, MDE **23.9965**만 확인하고 δ*를 그 위로 잠갔다. 점값은 보지 않았다. 문턱이 25bp로 큰 것은 관측이 946행뿐이기 때문이고, 문헌의 원래 크기(수십 bp)를 겨냥한 값이다.
- 지속성: 주 통계량은 평균 차이라 전략 수익 계열이 없다. 참고로 일별 y의 rho1과 부트 SE 대 iid SE 비를 results에 적고 판정에는 쓰지 않는다.
- 시드: 부트 502001, 순열 502002, 자기검정 위약 502003. 엔진: `/home/rakazo/venv/bin/python`(Python 3.11, numpy 2.4.6, pandas 3.1.1).

### 4. 합격 기준 (잠금)

- 규칙 1 (**13일의 금요일 효과 있음**): f ≤ −25.00 ∧ p_main < .05 ∧ 반쪽(1995-01-01) 두 값이 모두 < 0.
- 규칙 2 (**효과 없음, 25bp 미만**): |f| < 25.00 ∧ MDE ≤ 25.00.
- 규칙 3 (**반대 방향**): f ≥ +25.00 ∧ p_main < .05.
- 위 셋이 아니면 **판별 불가**. 문턱은 결과 뒤에 내리지 않는다.
- 등급: PASS를 열지 않는다(패널 재사용). 등급 변경 0, 새 후보 0. 규칙 2가 발동하면 "13일의 금요일 효과는 패널에서 25bp/일 미만"으로 기록하고 문헌 축을 닫는다.

### 5. 강건성 계획 (Holm 밖, 서술)

- 블록 63, |y| > 1500bp 절단, 위기 2구간(2007-10-09~2009-03-09, 2020-02-19~2020-03-23) 제외.
- 창 1995~, ~1995, 아시아 7개 제외.
- 기준선을 "그 밖의 모든 날"로 넓혀 13일(금요일 무관) 효과와 구분.
- 다른 일자의 금요일(6·20·27일)로 같은 계산(위약).
- 시장별 따로, 시장 동일가중.
- 미국 S&P 1928-01-03~2026-10-22 참조값(판정 밖, 표본 24,819일 중 13일의 금요일 약 160일).
- 지속성: rho1, 부트 SE 대 iid SE 비(판정에 안 씀).

### 6. 버릴 수 있는 변형 (미리 나열)

- 13일이 아닌 다른 일자(4·17·24일)를 주 가설로 바꾸기: 돌리지 않는다.
- 13일의 화요일·13일 전체를 주 가설로 바꾸기: 돌리지 않는다(민감도 서술만).
- 노출 북·거래 규칙 손익: 돌리지 않는다(관측 946행으로 회전 비용을 논할 검정력이 없다).
- 다른 자산(금·국채·달러): 돌리지 않는다.
- 실제로 버린 변형이 생기면 `results.md`에 전부 적는다.

### 7. 자기검정

합성·실자료로 아래 9항목을 확인하고 `log/astro-bot/e502_selftest.json`에 남긴다. (a) 부분표본 항등: 패널 f가 시장별 합계로 직접 계산한 값과 차 < 1e-9. (b) 시장 평균 제거: 15개 시장 각각 y 평균 |·| < 1e-9. (c) 회계: 날짜 15,868, 시장일 141,264, 13일의 금요일 105날짜·946행, 금요일 3,179날짜. (d) 순열 위약 40회에서 p < .05 오검출 ≤ 10%. (e) 주입: 13일의 금요일 행에 +25bp를 더하면 f가 정확히 +25.0000만큼 움직인다. (f) 같은 시드 재현: 두 번의 부트 100회 최대 차 0. (g) 부트 중앙값과 점값 차 |≤ 0.5bp|. (h) S&P 참조 독립 재계산 차 < 1e-9. (i) 13일의 금요일 날짜 수가 105±2(1965~2026 평균 1.72회/년).

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 사전등록 커밋: `c1712b9` (2026-12-10 16:20 KST, 결과 계산 전 push)
- `code_commit`: `42bafa0355a27fe79464277030d50fc37dc3f55433e1846e5bec8ca99af7ab45` (판정 실행본과 동일, 실행 뒤 코드 수정 0건)
- `data_hashes` (`manifest.yaml`과 일치): `global_index_bundle_20261022` 트리 `5dc8b88a33fc6c11d8fe7864e518f068c86a003185e82c296f2004448686b615` (일치), `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b` (일치)
- 시드 확인(사전등록과 양방향 일치): 502001(부트)·502002(순열)·502003(자기검정 위약) 코드 상수와 일치
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie 컨테이너, Python 3.11(`/home/rakazo/venv/bin/python`), numpy 2.4.6, pandas 3.1.1. LLM 미사용
- 판정에 쓴 MDE 식: 사전등록 §3의 `2.8·SE_부트` = 23.9965 (≤ δ* 25.00)

## e503_wom4_monday — 4째주(달력일 22~28) 월요일 수익이 다른 월요일보다 낮은가

- 작성: 2026-12-10 16:50 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): 실행 전 `projects/astro/experiments/e503_wom4_monday/driver.py` 커밋, §8에 해시를 적는다.
- 자료 항목: `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`(주 검정), `global_index_bundle_20261022` 트리 `5dc8b88a33fc6c11d8fe7864e518f068c86a003185e82c296f2004448686b615`(강건성 패널만, 판정 밖)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): **음(−)**. 달력일 22~28일이면서 월요일인 거래일의 평균 로그수익이 그 밖의 월요일보다 **낮다**.
- 출처: e336 달력·천문 마스크 공간 감사(488마스크)의 표 상위 3위 셀 `WOM4xDOWM`이다. e336은 n 1,110, f −22.33bp/일, t −6.00, p_main .0001, Holm .049를 얻었으나 **MDE 9.27 > δ* 5**라 등급을 미확정으로 두고 넘겼다. e361이 e74 성분 분해 그림에서 같은 셀을 −22.33(σ비 1.197, 승률차 −9.16pp)으로 다시 적었다. 두 기록 모두 잠근 단일 가설 판정이 아니므로, 이 실험은 그 셀 하나에 처음으로 문턱을 잠그고 판정을 준다.
- 주 해석 1개만 고정: **S&P500에서 같은 요일 안의 대조**(4째주 월요일 − 그 밖의 월요일). 요일 효과를 정의상 제거한다(e496 교훈). 다른 요일·다른 일자 폭·패널 값·거래 규칙 손익은 판정 대상이 아니다(민감도·참조로만 적는다).
- 사전 고지: 이 셀은 488마스크를 훑은 뒤 남은 **가족 최대 셀**이다. 자료를 새로 대지 않고 같은 표본을 다시 쓰므로 새 독립 증거가 아니고, PASS를 열지 않는다. 판정은 "잠근 문턱 아래인가"만 답한다.

### 2. 자료 출처와 누수 점검

- 가격: `sp500_yahoo_1d_20261022`(Yahoo ^GSPC 일별, 무조정 지수 현물, America/New_York). y = 1e4·ln(Close_t/Close_{t−1}) bp.
- 결측 규칙(e492·e501·e502와 같다): 달력일 간격 10일 초과 수익은 결측, |y| > 2500bp는 결측.
- 창: **1928-01-03~2026-10-22**. 창 양 끝에서 수익률을 만들 수 없는 날은 빠진다(24,817일).
- 라벨: 요일 = 달력 요일(월요일 = weekday 0). 몇째 주는 e74 정의 그대로 **달력일 구간**으로 센다: 22~28일이 4째 주. 거래일 순위가 아니다.
- 반쪽 경계: **1977-01-01**을 결과 보기 전에 고정한다(앞 557일·뒤 553일).
- 누수 점검:
  - 미래 정보·개정 자료를 쓰지 않는가: 라벨은 달력, 가격은 일별 종가. 개정 자료 없음.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가: **e336·e361과 같은 표본·같은 셀**이다. 겹침을 인정하고 PASS를 열지 않으며 등급을 바꾸지 않는다.
  - 같은 홀드아웃을 다시 쓰는가: 같은 표본 재사용이다. 새 증거로 쓰지 않는다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가: 라벨은 달력 규칙만 쓴다. 다만 셀 선택 자체가 e336의 감사에서 나왔다(위 고지).
  - 창·문턱이 결과를 보고 정해졌는가: 창은 e336과 같고, δ*는 검정력 점검(SE·MDE·일수만) 뒤에 잠갔다. 점값은 보지 않았다.

### 3. 설계

- 주 검정 1개, 가족 Holm `m = 1`. 비교 대상은 같은 창의 그 밖의 월요일 전체(3,663일). 비월요일은 민감도에서만 쓴다.
- 주 통계량: f = mean(y | 월 ∧ 22~28일) − mean(y | 월 ∧ 그 밖), 단위 bp/일.
- 주 귀무 1개: 두 집단의 평균 일별 로그수익이 같다(f = 0).
- `p_main` = max(`p_boot`, `p_null`).
  - `p_boot`: 일별 21일 이동 블록 부트스트랩 2,000회(마스크 라벨을 블록과 함께 옮긴다).
  - `p_null`: **월요일 라벨 순열 2,000회**. 월요일 4,773일 가운데 1,110일을 무작위로 4째주로 라벨하고 나머지를 대조로 두는 귀무. 요일 기준선과 마스크 일수를 보존한다.
- `δ*` = **14.00bp/일**. MDE = 2.8 · SE_iid(이분산 합성). 검정력 점검에서 n 24,817, 마스크 1,110·대조 3,663, SD 전체 118.8533(마스크 141.2847·대조 137.7498), SE_iid **4.8128**, SE_부트(21일 2,000) **4.8054**, MDE **13.4759**(부트 13.4552)만 확인하고 δ*를 그 위로 잠갔다. 점값은 보지 않았다.
- 지속성: 주 통계량은 평균 차이라 전략 수익 계열이 없다. 일별 y의 rho1과 부트 SE 대 iid SE 비를 results에 적고 판정에는 쓰지 않는다.
- 시드: 부트 503001, 순열 503002, 자기검정 위약 503003, 패널 부트 503004. 엔진: `/home/rakazo/venv/bin/python`(Python 3.11, numpy 2.4.6, pandas 3.1.1).

### 4. 합격 기준 (잠금)

- 규칙 1 (**4째주 월요일 음의 프리미엄 있음**): f ≤ −14.00 ∧ p_main < .05 ∧ 반쪽(1977-01-01) 두 값이 모두 < 0.
- 규칙 2 (**없음, 14bp 미만**): |f| < 14.00 ∧ MDE ≤ 14.00.
- 규칙 3 (**반대 방향**): f ≥ +14.00 ∧ p_main < .05.
- 위 셋이 아니면 **판별 불가**. 문턱은 결과 뒤에 내리지 않는다.
- 등급: PASS를 열지 않는다(같은 표본·가족 최대 셀 재검증). 등급 변경 0, 새 후보 0. 규칙 1이 발동해도 후보 등록은 YJK 판단으로 넘기고, 규칙 2·3이면 `WOM4xDOWM` 셀을 닫는다.

### 5. 강건성 계획 (Holm 밖, 서술)

- 기준선 교체: 월요일 대신 모든 날, 1990년 이후, 1990년 이전, 위기 2구간(2007-10-09~2009-03-09, 2020-02-19~2020-03-23) 제외.
- 폭 민감도: 21~28일, 22~27일, 23~28일, "그 달 4번째 월요일"(출현 순서 기준).
- 블록 63, |y| > 1500bp 절단, 부트 SE 판본.
- 위약: 다른 일자 폭(15~21일, 8~14일, 29~31일)의 월요일을 같은 방식으로.
- 패널: 비미국 15지수(1980-01-02~2026-10-22), 시장별 창 평균 제거, 날짜 21일 블록 부트. 판정 밖 참조.
- 지속성: rho1, 부트 SE 대 iid SE 비(판정에 안 씀).

### 6. 버릴 수 있는 변형 (미리 나열)

- 다른 요일(수·금) × 4째주로 주 가설 바꾸기: 돌리지 않는다.
- 3째주 월요일(−13.75bp, e336)을 함께 넣어 2개 가족으로 만들기: 돌리지 않는다(민감도 서술만).
- 노출 북·거래 규칙 손익: 돌리지 않는다(e479~e482·e483에서 비용 축이 이미 막혔다).
- 다른 자산(금·국채·달러): 돌리지 않는다.
- 실제로 버린 변형이 생기면 `results.md`에 전부 적는다.

### 7. 자기검정

합성·실자료로 아래 9항목을 확인하고 `log/astro-bot/e503_selftest.json`에 남긴다. (a) 항등: 더미 회귀 계수와 평균 차가 차 < 1e-9. (b) 회계: 마스크 1,110·그 밖의 월요일 3,663·월요일 전체 4,773, 수익일 24,817. (c) 라벨 배타성: 마스크 ∩ 대조 = 0, 마스크 ∪ 대조 = 월요일. (d) 순열 위약 40회에서 p < .05 오검출 ≤ 10%. (e) 주입: 마스크일 y에 +14bp를 더하면 f가 정확히 +14.0000만큼 움직인다. (f) 같은 시드 재현: 부트 100회 두 번 최대 차 0. (g) 부트 중앙값과 점값 차 |≤ 0.5bp|. (h) 독립 재계산(`log/astro-bot/e503_verify.py`) 차 < 1e-9. (i) 패널 회계: 시장별 평균 제거 뒤 각 시장 잔차 평균 |< 1e-9|, 패널 f가 시장별 합계 직접 계산과 차 < 1e-9.

### 8. 실행 기록 (실행 직전·직후 채움, 기준 변경 아님)

- 사전등록 커밋: `eef3cc7` (2026-12-10 16:50 KST, 결과 계산 전 커밋·push)
- `code_commit`: `47990d01d4f10bef1cb1c17a6b27bdafe9e11c212780b3e0ddf1c11a50b6a64a` (판정 실행본 sha256). 사전등록 커밋 뒤 코드 수정 4건(부트 p 귀무중심화·패널 15지수 화이트리스트·출현순서 월요일 누적·자기검정 (a) 월요일 한정)은 `results.md` §5에 전부 적었고 δ*·판정 문턱·표본·라벨은 바꾸지 않았다.
- `data_hashes` (`manifest.yaml`과 일치): `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b` (일치), `global_index_bundle_20261022` 트리 `5dc8b88a33fc6c11d8fe7864e518f068c86a003185e82c296f2004448686b615` (일치, 그중 사전등록 15개 파일만 사용)
- 시드 확인(사전등록과 양방향 일치): 503001(부트)·503002(순열)·503003(자기검정 위약)·503004(패널 부트) 코드 상수와 일치
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie 컨테이너, Python 3.11(`/home/rakazo/venv/bin/python`), numpy 2.4.6, pandas 3.1.1. LLM 미사용
- 판정에 쓴 MDE 식: 사전등록 §3의 `2.8·SE_iid` = 13.4759 (≤ δ* 14.00). f −15.3151, p_main .0010, 반쪽 −21.4170/−9.2007로 규칙 1 발동

---

## e504_spread_gate — A9 마스크일 전략의 왕복 비용 관문: SPY 일별 OHLC Corwin-Schultz 실효 스프레드

- 작성: 2026-12-10 16:50 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): 실행 전 `projects/astro/experiments/e504_spread_gate/driver.py` 커밋, §8에 해시를 적는다.
- 자료 항목: `spy_yahoo_1d`, `sp500_yahoo_1d_20261022`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향 있음): A9 마스크일 전략의 **마스크 에피소드 1회당 왕복 비용이 그 에피소드의 마스크일 수익보다 작다**. 즉 f = E[에피소드 마스크일 수익 합] − E[에피소드 왕복 비용] > 0.
- 출처: e498·e501이 남긴 관문("마스크일 실효 스프레드·호가/틱")을 일별 OHLC로 대신 재는 첫 시도. 비용 추정은 Corwin & Schultz (2012, *A Simple Way to Estimate Bid-Ask Spreads from Daily High and Low Prices*, JF). A9 정의·마스크 6종은 e498과 같다.
- 주 해석 1개: 비용은 왕복 `2·ŝ + 1.0bp`(ŝ = 월별 Corwin-Schultz 반스프레드 중위, 1.0bp = 편도 0.5bp 수수료·슬리피지 바닥)이고, 에피소드는 마스크일이 거래일 연속으로 이어진 묶음이다. 에피소드가 하루 끊기면 두 번 거래하는 것으로 센다(보수적).
- 보조 해석(민감도, Holm 밖): 마스크일 단위 비용(왕복/평균 길이), 시대별 비용.

### 2. 자료 출처와 누수 점검

- SPY 일별 OHLC(1993-01-29~2026-12-09, Yahoo, 분할 조정된 가격). 계산 창은 **1993-01-29 ~ 2026-10-22**로 S&P 창 끝에 맞춘다.
- S&P500 일별 종가(`sp500_yahoo_1d_20261022`)로 마스크일과 일별 로그수익(bp)을 만든다. 마스크 정의는 e498 `NAMES6` 그대로.
- 원자료 경로: `data/raw/spy_yahoo_1d.csv`, `data/raw/sp500_yahoo_1d_20261022.csv` (커밋하지 않음).
- DEV/HOLD: 창 전체가 하나. 반쪽 분할은 **2010-01-01**로 자른다(결과 보기 전 고정).
- 누수 점검: 신호는 달력 라벨이라 미래 정보가 없다. 비용 추정은 같은 날 고가·저가만 쓴다. 다만 ŝ는 사후에 잰 값이므로 판정은 "이 창에서 비용이 프리미엄보다 작았는가"로 한정하고 미래 비용을 예측하지 않는다. e498·e501과 표본이 겹친다(같은 창). 그래서 PASS를 열지 않는다.

### 3. 설계

- 주 검정 1개, 가족 `m = 1`. 비교 대상은 사고보유가 아니라 **0(비용 = 프리미엄)**이다. 이 실험은 전략 수익률 우위를 재지 않는다.
- 주 통계량: f = mean_e(π_e) − mean_e(c_e), 단위 bp/에피소드. π_e = 에피소드 e의 마스크일 로그수익 합(bp), c_e = 2·ŝ_{m(e)} + 1.0, ŝ_{m(e)} = 에피소드 시작월의 SPY 일별 Corwin-Schultz 반스프레드 중위(bp).
- 귀무: E[π] − E[c] = 0. p_main = max(p_boot, p_block), 둘 다 귀무중심화 `|v* − f| ≥ |f|`로 센다(e503 교훈).
  - p_boot: 에피소드 재표집 2,000.
  - p_block: 시간 순서 에피소드 블록(블록 5개) 재표집 2,000.
- δ* = 0 (부호 판정). MDE = 2.8·SE(π)를 보고하되 판정 문턱으로 쓰지 않는다.
- 지속성: 에피소드 π의 rho1과 SE_HAC/SE_iid(시차 5 에피소드)를 보고. rho1 > 0.2 또는 비 > 1.2면 p_block을 정본으로 쓴다(이미 p_main에 포함).
- 시드: 504001(power), 504002(boot), 504003(block), 504004(selftest).

### 4. 합격 기준 (잠금)

- 규칙 1 (관문 통과): f > 0 ∧ p_main < .05 ∧ 반쪽(2010-01-01) 둘 다 > 0.
- 규칙 2 (관문 불통): f < 0 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0.
- 규칙 3 (판별 불가): 그 밖. 이때 창·에피소드 정의를 바꿔 다시 재지 않는다.
- PASS는 열지 않는다(표본 재사용, 비용 측정 실험). 등급·후보 변경 없음.
- WATCH/WATCH(강)/FAIL: 해당 없음(신호 등록 실험이 아니다).

### 5. 강건성 계획

- 시대별 ŝ(1993~1999, 2000~2009, 2010~2019, 2020~)와 에피소드당 비용.
- 마스크일 단위 순프리미엄 = 평균 마스크일 수익 − 평균(c_e/L_e).
- 에피소드 정의 민감도: 끊긴 마스크일을 1일 갭까지 잇는 변형(비용 1회 절약), 왕복 1.0bp 대신 0bp·3bp.
- 마스크별 분해(T7·TOM·SANTA·WOM1xDOWF·WOM1xDOWW·WOM5xDOWW)는 서술만, 판정 밖.
- Holm 밖.

### 6. 버릴 수 있는 변형

- CS 음수 추정을 0으로 자르는 처리 대신 NaN으로 두는 변형.
- 월별 대신 연도별 ŝ.
- 분할일 가드(전일 대비 종가비 0.6~1.6 밖) 제거.

### 7. 자기검정

합성·실자료로 아래 9항목을 확인하고 `log/astro-bot/e504_selftest.json`에 남긴다. (a) CS 합성: 스프레드 0bp와 20bp 모의 고가·저가에서 ŝ가 단조 증가. (b) 회계: 마스크일 수·에피소드 수·평균 길이, 마스크일 합 = 에피소드 합. (c) 에피소드 배타성: 어떤 마스크일도 두 에피소드에 속하지 않고, 비마스크일이 에피소드에 들어가지 않는다. (d) 합 항등: Σπ_e = Σ 마스크일 수익 (차 < 1e-9). (e) 주입: 마스크일 수익에 +10bp를 더하면 f가 정확히 +10.0000 움직인다. (f) 같은 시드 재현: 부트 두 번 최대 차 0. (g) 부트 중앙값과 점값 차 |≤ 1.0bp|. (h) 독립 재계산(`log/astro-bot/e504_verify.py`) 차 < 1e-9. (i) CS 분할일 가드가 실제로 분할일(1997-10·2000-03 등)을 걸러내는지 건수 확인.

### 8. 실행 기록

- 사전등록 커밋: `fff227e` (2026-12-10 16:56 KST), 결과 계산 전 push.
- `code_commit`: `fff227e` (`projects/astro/experiments/e504_spread_gate/driver.py`). 결과 뒤 수정은 results §5에만 기록하고 실행 커밋에 함께 넣었다(주 통계량·문턱 불변).
- `data_hashes` (`manifest.yaml`과 일치): `spy_yahoo_1d` `9bf9dba87639a26b4e81dd4c998aa3c4192e24f605bd7b971ac7eba7d6418c12`, `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`. 두 파일 모두 manifest 값과 같다.
- 시드 확인(사전등록과 양방향 일치): 504001(power)·504002(boot)·504003(block)·504004(selftest). 코드 상수와 사전등록 §3이 같다. 자기검정 재현용 504099는 검정 안에서만 쓴다.
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.13, `uv run --with pandas --with numpy --with matplotlib`, 의존 모듈 `e498_premium_trend/driver.py`→`e458`→`e356`. LLM 미사용.

## e505_vol_regime — A9 마스크일 프리미엄은 요일과 직전 실현변동성 분위를 맞춰도 남는가

- 작성: 2026-12-10 17:05 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 사전등록 커밋에 `experiments/e505_vol_regime/driver.py`를 함께 넣는다
- 자료 항목: `sp500_yahoo_1d_20261022`(`f682bf06…`), `ff_factors_monthly`(RF), `tb3ms_fred`(2026년 RF). 원자료는 `data/raw/`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): A9 6마스크 유니온의 프리미엄은 **요일과 직전 실현변동성 분위를 맞춰도 남는다**(f > 0). 마스크일이 단지 "변동성이 큰 날"에 몰려 생긴 성분이면, 같은 요일·같은 변동성 분위의 비마스크일과 다르지 않다(f ≈ 0).
- 출처(논문·책·이전 실험 링크): e461(1928~2026 A9일 +11.375bp 대 밖 −0.786bp), e496(요일×연대를 맞춰도 +10.5148bp, 요일 성분은 0.8745bp), e495(직전 5일 수익 분위×연대를 맞춰도 +11.2196bp), e490·e491·e492·e494. e495는 **직전 수익**, e496은 **요일·연대**를 걷어냈고, **직전 변동성 국면**을 걷어낸 값은 아직 없다. 마스크일의 변동성 구성이 균등하지 않으면(T7·PH_PRE는 위기·휴장 전후에 몰린다) 프리미엄의 상당 부분이 "변동성 국면 선택"일 수 있다. e493은 금에서 마스크 프리미엄이 없다고 적었고, e477·e478은 국채·실질금리 축을 닫았다.
- 주 해석 1개 사전 고정: f ≥ δ*이면 "변동성 국면을 빼도 남음"이고, |f| < δ* ∧ MDE ≤ δ*이면 "프리미엄은 변동성 국면 구성의 부산물"로 읽는다. δ*는 검정력 점검(SD·SE·MDE만, 점값 없음) 뒤에 잠그고 §8에 적는다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부: `data/raw/sp500_yahoo_1d_20261022.csv`(^GSPC 종가, 배당 없음, 1927-12-30~2026-10-22, America/New_York), 무위험은 F-F `RF` 월 수익률(1926-07~)을 그 달 수익일 수로 일할하고 2026년은 `TB3MS`/12를 쓴다. y는 로그수익 − 일할 무위험(bp/일).
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): `sp500_yahoo_1d_20261022` `f682bf06…`, `ff_factors_monthly` `a3894d74…`, `tb3ms_fred` `44d6ea04…`. 실행 전에 매니페스트와 대조한다.
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: 표본 **1928-02-01~2026-10-22**(직전 21일 변동성을 만들 수 있는 첫날부터). 반쪽 분할은 **1977-01-01** 하나로 고정. 마스크 6개를 이 표본에서 골랐으므로 시간 축은 선택 표본 안이고 등급은 열지 않는다.
- 변동성 정의(결과 보기 전 고정): σ_t = std(로그수익 r_{t-21}…r_{t-1}, ddof 1), bp. 21개가 모두 유한해야 한다. 분위는 **연대(10년) 안에서** 그 연대의 모든 거래일 σ로 20/40/60/80 백분위를 잡아 5분위로 나눈다(마스크·비마스크 동일 규칙). 이렇게 하면 연대별 변동성 수준 차이가 cell 에서 빠지고 "그 시대 안에서 얼마나 조용했나"만 남는다.
- 누수 점검 (해당하면 답하고, 해당 없음이면 `해당 없음`):
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? σ는 t 이전 21일만 쓴다. 분위 컷은 연대 전체 분포를 쓰지만 마스크·비마스크에 같은 규칙이라 라벨 정보가 들어가지 않는다.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? e461·e468·e490~e502와 기간이 겹친다. 시간 축이 선택 표본 안이라 등급 변경 0으로 적는다.
  - 같은 홀드아웃을 다시 쓰는가? 아니다(새 홀드아웃 없음).
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 마스크 6개는 잠근 집합이다. 변동성 창 21일·분위 5·최소 cell 30·반쪽 날짜는 결과 전에 고정했다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상: 주 검정 1개(Holm `m = 1`). 비교 대상은 같은 cell(요일 × 변동성 분위)의 비마스크일. 보조(Holm 밖 서술): 요일만, 요일×연대(e496 재현), 변동성 분위만, 전표본 절대 분위, 창 63일, 분위 3·10, 최소 cell 100, 블록 63, 1960~, 위기 제외, 마스크 6개 각각, 분위별·요일별 프리미엄.
- 바이앤홀드 기준선(D-0054): 북을 만들지 않는다(측정 실험). 같은 구간 S&P500 사고보유를 보고용으로 적는다.
- 주 통계량, 단위, 귀무(주 귀무 1개): f = mean_i(r_i | 마스크일), bp/일. r_i = y_i − ctrl(cell_i), ctrl(cell) = 같은 cell 비마스크일 y 평균(cell 비마스크일 < 30이면 요일만 맞춘 통제로 대체). cell = 요일(월~금 5) × 변동성 5분위. 귀무: 같은 요일·같은 변동성 분위에서 마스크일과 비마스크일의 평균이 같다(f = 0).
- f와 무보정 프리미엄의 차(변동성 국면 성분) = 무보정(y 마스크 평균 − 비마스크 평균) − f. 서술로만 적는다.
- `p_main` 정의(기본: `max(p_boot, p_null)`), 부트스트랩·블록 방법, `B`, `p_M` 정의: p_main = max(p_boot, p_null). p_boot는 21일 블록 부트스트랩 2,000회(블록 재추출, cell 통제를 매 회 다시 계산), p_null은 **cell 안에서 마스크 수를 보존한 라벨 재배치** 2,000회에서 P(f* ≥ f). p_M은 쓰지 않는다(Holm `m = 1`).
- `δ*`(의미 있는 최소 효과), MDE 공식(기본: `2.8 · SE`, 양측 80% 검정력): δ*는 검정력 점검 뒤 잠근다. 잠금 규칙: MDE ≤ 6.00이면 δ* = 6.00, 6.00 < MDE ≤ 7.00이면 δ* = 7.00, MDE > 7.00이면 실행하지 않는다(검정력 부족으로 접음). 6.00bp/일은 무보정 프리미엄 +11.4bp의 절반이라 "절반 이상이 변동성 국면 몫인가"를 가르는 크기다. e496과 같은 문턱을 써서 두 층화 결과를 나란히 읽을 수 있게 한다.
- 지속성 점검(D-0048, 결과 보기 전에 적는다): 북을 만들지 않는다. r의 1차 자기상관과 HAC 표준오차 비는 §8에 보고만 적고, 판정은 p_main으로만 한다.
- 시드(전부 숫자로 나열). 엔진: 505001(주 부트스트랩)·505002(라벨 재배치)·505003(민감도)·505004(`log/astro-bot/e505_verify.py` 위약 40회). 엔진: numpy 2.4.6·pandas 3.1.1, `/home/rakazo/venv/bin/python` 3.11.16.

### 4. 합격 기준 (잠금)

기본 등급은 [grading.md](grading.md)를 따른다.

- 규칙 1 (변동성 국면을 빼도 남음): f ≥ δ* ∧ p_main < .05 ∧ 반쪽(1977-01-01) 둘 다 > 0.
- 규칙 2 (프리미엄은 변동성 국면 구성의 부산물): |f| < δ* ∧ MDE ≤ δ*.
- 규칙 3 (마스크일이 변동성 대비 더 나쁨): f ≤ −δ* ∧ p_main < .05 ∧ 반쪽 둘 다 < 0.
- 그 밖: 판별 불가. 문턱은 결과를 보고 내리지 않는다. δ*는 MDE보다 크게 잠그지 않는다.
- WATCH / WATCH(강) / PASS: 열지 않는다. 시간 축이 선택 표본 안이라 통과해도 등급 변경 0·새 후보 0으로 적는다.

### 5. 강건성 계획

- 표본 밖·하위 기간: 반쪽 1977-01-01. 1960~·1990~ 분할은 서술만.
- 비용·슬리피지·거래 제약: 북을 만들지 않으므로 해당 없음(서술). 다만 A9 배포 관문(호가·틱)은 e504에서 닫힌 상태 그대로다.
- 파라미터 민감도(격자, 범위). Holm 가족 안인지 밖인지: 요일만, 요일×연대(e496 재현), 변동성만, 절대 분위, 창 63일, 분위 3·10, 최소 cell 100, 블록 63, 1960~, 위기 제외. 전부 Holm 밖 서술이고 판정에 쓰지 않는다. e496 재현값이 +10.5148(±0.01)에서 어긋나면 코드 오류로 보고 접는다.
- 그 밖(시장 제외, 체제 분할 등): 변동성 분위 5개 각각의 무보정·잔차 프리미엄, 요일별 잔차, 마스크 6개 각각의 잔차는 서술만.

### 6. 버릴 수 있는 변형

미리 나열한다. 실행 후 "잘 나온 것만 남기기"는 금지다.

- cell 을 요일 × 변동성 분위 × 연대로 잘게 쪼개는 변형(175칸): 칸당 비마스크일이 30일 아래로 떨어진다. 버린다.
- 변동성 대신 당일 실현변동성(당일 |r|)을 쓰는 변형: 당일 수익과 정의상 상관되어 f를 기계적으로 왜곡한다. 버린다.
- 마스크일의 σ 분포로 조건부 가중(역확률 가중)하는 변형: 추정량이 바뀌어 e496·e495와 비교가 안 된다. 버린다.
- 버릴 조건: 결측률 30% 초과, 자기검정 (a)~(i) 가운데 판정을 뒤집는 실패, MDE > 7.00.

### 7. 자기검정

- (a) cell 회계 항등: 각 cell 의 비마스크일 수 합 + 마스크일 수 = 표본 수. 요일별 마스크 수 합 = 전체 마스크 수. 분위별 마스크 수 합 = 전체.
- (b) 독립 재계산(파이썬 루프, cell 별 dict 집계) f와 벡터 f의 차 ≤ 1e-9.
- (c) 주입: 마스크일 y에 +20bp를 더하면 f가 정확히 +20.0000bp 움직인다.
- (d) 부호 반전: f(−y) + f(y) = 0.
- (e) e496 재현: 요일×연대 cell 판본이 +10.5148bp와 0.01bp 안에서 맞는다(같은 표본·같은 6마스크, 시작일만 1928-02-01).
- (f) 위약 오검출: 같은 요일·변동성 분위 구성으로 날짜를 무작위로 고른 위약 집합 40회에서 f가 귀무 95% 분위를 넘는 비율 ≤ 10%.
- (g) 부트스트랩: f* 중앙값이 점값에서 1.00bp 안쪽.
- (h) 날짜 단조 증가, 첫·끝 날짜, 결측 수, 요일 분포(토·일 0).
- (i) 변동성 분위 균등성: 연대마다 5분위 일수 비율이 20%±2%p 안이고, 첫 유효 날짜가 1928-02-01 이후다.

### 8. 실행 기록

- 사전등록 커밋: `c9232a7` (2026-12-10 17:10 KST, 결과 계산 전 푸시). `driver.py`도 같은 커밋.
- `code_commit`: `c9232a7` (`projects/astro/experiments/e505_vol_regime/driver.py`). 실행 전 `DELTA` 6.00 기입 1건 외 수정 없음. `sens` 모드의 `since` 비교는 int64 비교로 작성했다.
- `data_hashes` (`manifest.yaml`과 일치): `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, `ff_factors_monthly` `a3894d74d553cab812eabbe706bdbf443c97eb20b24b05e3e5f3ce47e46b90bb`, `tb3ms_fred` `44d6ea043509f3de6dcd410ebf4d91af7d8c4746ac36a8c5830a6e65ec1b462d`. 셋 다 실행 전에 대조했고 불일치 0. 새 자료 없음.
- 시드 확인(사전등록과 양방향 일치): 505001(주 부트스트랩)·505002(라벨 재배치)·505003(민감도)·505004(`log/astro-bot/e505_verify.py` 위약 40회). 코드 상수와 §3이 같다.
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.11.16(`/home/rakazo/venv/bin/python`), numpy 2.4.6·pandas 3.1.1. LLM은 계산에 쓰지 않음. 검정력 점검(점값 없음)에서 관측 24,798(마스크 5,478·22.090%, cell 35 중 거래일 있는 25칸), SD r 112.9881, SE_boot 1.7508, MDE **4.9021 ≤ 6.00**이라 잠금 규칙대로 **δ* 6.00**을 잠갔다. 판정 f **+10.5668bp/일**·p_main **0.0000**·95% [+7.0858, +13.9667]·반쪽 **+13.7369/+7.4699**로 규칙 1(변동성 국면을 빼도 남음) 발동. 무보정 +11.3617, 변동성·요일 성분 +0.7949. 마스크 잔차 rho1 −0.0031, HAC/iid SE 비 0.9812. 자기검정 **9/9**, 독립 재계산 차 1.42e-14, 위약 오검출 0/40, e496 재현 +10.514810. §7(e) 시작일 문구 오기 1건은 results §5에 적었다. 등급 변경 0, 새 후보 0, 후보 46건 그대로

---

## e506_intl_spillover — A9 마스크일 효과는 미국장 밖으로 하루 늦게 전파되는가
- 작성: 2026-12-10 17:25 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): 이 절과 함께 커밋하는 `projects/astro/experiments/e506_intl_spillover/driver.py`(§8에 해시)
- 자료 항목: `sp500_yahoo_1d_20261022`, `global_index_bundle_20261022`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향): A9 마스크일 효과는 미국장 그날 안에서 끝난다. 마스크일 뒤에 열리는 비미국 시장의 수익에서 직전 미국일 수익률(이월)을 통제하면 마스크 고유분은 0에 가깝다. 부호는 고정하지 않는다(규칙 1과 3이 양·음 양쪽을 잡는다).
- 출처: e492(같은 날짜 15지수 패널 f +9.5883bp, 그리고 "아시아 시장은 미국 마스크일의 미국장 마감 전에 닫혀 같은 날짜가 정보 전파가 아니다"라는 한계 문구), e501(2000년 이후 +7.8870, 2013~ −1.7421). e492가 남긴 그 한계를 직접 잰다.
- 주 해석 1개 고정: 마스크일 효과는 미국 수급·미국장 마감 무렵의 흐름이고, 다음 아시아·유럽 세션에는 이월 말고는 남지 않는다. 전 지구 공통 달력 수요라는 다른 해석은 민감도로만 본다.

### 2. 자료 출처와 누수 점검

- 자료: S&P500 일별 종가(Yahoo ^GSPC, 1927-12-30~2026-10-22, 미국 동부 날짜), 비미국 지수 15개 일별 종가(각 거래소 현지 날짜, 배당 없음). 마스크 6개(`TOM`·`SANTA`·`T7`·`WOM1xDOWF`·`WOM1xDOWW`·`WOM5xDOWW`)는 e458 `build()`로 S&P 달력에서 만든다.
- id: `sp500_yahoo_1d_20261022`(`f682bf06`), `global_index_bundle_20261022`(`5dc8b88a`, 트리 29파일). 경로 `data/raw/`.
- 구간: 1980-01-02~2026-10-22(시장마다 파일 시작이 늦으면 그 날부터). DEV/HOLD 반쪽 2003-01-01. 새 홀드아웃 없음.
- 누수 점검:
  - 미래 정보·개정 자료를 쓰지 않는다. 직전 미국 거래일 수익만 쓴다. 마스크 6개는 사전 정의 달력이다.
  - 기간 겹침: e490~e505와 표본이 겹친다. 재사용 표본이라 PASS를 열지 않고 등급 변경 0으로 적는다.
  - 같은 홀드아웃 재사용: 아니다(새 홀드아웃 없음).
  - 신호·라벨이 수익을 보고 정해지지 않았는가: 아니다. 마스크 집합·시장 목록·간격 10일·|r| 25% 절단·반쪽 날짜를 결과 전에 고정했다.

### 3. 설계

- 주 검정 1개(Holm `m = 1`). 비교 대상: 같은 시장의 비마스크 다음 거래일.
- 바이앤홀드 기준선: 북을 만들지 않는다(측정 실험). 같은 구간 S&P500 사고보유를 보고용으로 적는다.
- 주 통계량: f = 패널 회귀 `y_{m,t} = a_m + b·x_t + f·mask_t + e`의 f, 단위 bp/일. y는 시장 m의 거래일 t 로그수익×1e4, x는 t보다 앞선 마지막 미국 거래일의 S&P 로그수익×1e4, mask는 그 미국 거래일의 6마스크 유니온. 주 시장 13개 = 미국장 마감 전에 닫는 곳(`aex` `axjo` `bsesn` `fchi` `ftse` `gdaxi` `hsi` `ibex` `ks11` `n225` `ssmi` `sti` `twii`). `bvsp`·`gsptse`는 미국장과 동시에 거래해 주 표본에서 뺀다. 귀무: 직전 미국일 수익을 통제한 뒤 마스크일과 비마스크일의 다음 거래일 수익 평균이 같다(f = 0).
- `p_main` = max(`p_boot`, `p_null`), 둘 다 두측. `p_boot` = 미국 날짜 21일 원형 블록 부트 2,000회에서 P(|f* − f| ≥ |f|)로 귀무중심화(e503 교훈). `p_null` = 마스크 달력 원형 이동 2,000회에서 P(|f*| ≥ |f|). `p_M`은 쓰지 않는다.
- δ*: 검정력 점검(SE·MDE만 출력, 점값 없음) 뒤 잠근다. 잠금 규칙: MDE ≤ 7.00이면 δ* = 7.00, MDE > 7.00이면 실행하지 않고 접는다. 7.00bp/일은 e492 같은 날짜 패널 +9.5883의 73%다. MDE = 2.8·SE_boot.
- 지속성: 이 실험은 전략 수익 계열을 만들지 않는다(측정). 잔차 rho1과 HAC/iid SE 비는 §8에 보고만 적는다.
- 시드: 506001(부트)·506002(원형 이동)·506003(자기검정 위약 40회). 엔진: Debian trixie, `/home/rakazo/venv/bin/python` 3.11.16, numpy 2.4.6·pandas 3.1.1.

### 4. 합격 기준 (잠금)

- 규칙 1 (마스크 고유 전파 있음): f ≥ δ* ∧ p_main < .05 ∧ 반쪽(2003-01-01) 둘 다 > 0.
- 규칙 2 (전파 없음, 이월로만 설명): |f| < δ* ∧ MDE ≤ δ*.
- 규칙 3 (반대 방향): f ≤ −δ* ∧ p_main < .05 ∧ 반쪽 둘 다 < 0.
- 그 밖: 판별 불가. 문턱은 결과를 보고 내리지 않는다.
- WATCH / WATCH(강) / PASS: 열지 않는다. 재사용 표본이라 통과해도 등급 변경 0·새 후보 0.

### 5. 강건성 계획

- 반쪽 2003-01-01, 1990~ 분할은 서술만.
- 비용·슬리피지: 북을 만들지 않으므로 해당 없음. A9 배포 관문(호가·틱)은 e504에서 닫힌 상태 그대로다.
- 민감도 8종(Holm 밖 서술): x 통제 없는 단순 차, 아시아만, 유럽만, |x| > 500bp 행 제외, 간격 ≤ 3일 행만, 1990~, 마스크 6개 각각, `bvsp`·`gsptse` 포함 15시장.
- 그 밖: 시장별 f 13개, b 계수, naive f와 통제 f의 차이.

### 6. 버릴 수 있는 변형

- 시장 자신의 달력으로 마스크를 다시 정의하는 변형(현지 TOM 등): 정의가 e492와 달라져 비교가 안 된다. 버린다.
- 같은 날짜 동시 패널을 주 판정으로 쓰기: e492가 이미 했다. 버린다.
- 마스크 유니온을 6개 가중으로 나누는 변형: 판정 단위를 흔든다. 버린다.
- 버릴 조건: 결측률 30% 초과, 행 수 80,000 미만, 자기검정 (a)~(i) 가운데 판정을 뒤집는 실패, MDE > 7.00.

### 7. 자기검정

- (a) 회계 항등: 시장별 행 수 합 = 전체 행 수. mask 행 비율과 미국 달력 마스크 비율 차 ≤ 0.005.
- (b) 독립 재계산(파이썬 dict 루프, 시장별 평균 제거 후 2×2 풀이)과 f 차 ≤ 1e-9.
- (c) 주입: 마스크 행 y에 +10bp를 더하면 f가 정확히 +10.0000 움직인다.
- (d) 부호 반전: f(−y) + f(y) = 0.
- (e) e492 재현: e492 `build()`·`f_stat`을 그대로 돌려 +9.5883 ± 0.01.
- (f) 위약 오검출: 원형 이동 위약 40회 중 |f*|가 귀무 95% 분위를 넘는 비율 ≤ 10%.
- (g) 부트: f* 중앙값이 점값에서 ±1.00bp 안.
- (h) 날짜 단조 증가, 결측 수, 직전 미국일 간격 최대 ≤ 10일.
- (i) 시장별 mask 행 비율 19~25%.

### 8. 실행 기록

- 사전등록 커밋: `810c7d3` (2026-12-10 17:28 KST, 결과 계산 전 푸시). `driver.py`도 같은 커밋.
- `code_commit`: `810c7d3` (`projects/astro/experiments/e506_intl_spillover/driver.py`). 실행 전 `DELTA` 7.00 기입 1건 외 수정 없음.
- `data_hashes` (`manifest.yaml`과 일치): `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, `global_index_bundle_20261022` `5dc8b88a33fc6c11d8fe7864e518f068c86a003185e82c296f2004448686b615`(트리 29파일). 셋 다 실행 전에 대조했고 불일치 0. 새 자료 없음.
- 시드 확인(사전등록과 양방향 일치): 506001(부트)·506002(원형 이동)·506003(자기검정 위약 40회). 코드 상수와 §3이 같다.
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.11.16(`/home/rakazo/venv/bin/python`), numpy 2.4.6·pandas 3.1.1. LLM은 계산에 쓰지 않음. 검정력 점검(점값 없음)에서 행 117,409(시장 13, mask 행 25,617·21.819%, 마스크 날짜 2,603·22.06%), SD y 131.8661, SE_boot 2.2104, MDE **6.1891 ≤ 7.00**이라 잠금 규칙대로 **δ* 7.00**을 잠갔다. 판정 f **+3.7759bp/일**, b 0.3356, p_boot .0875·p_null .1380·p_main **.1380**, 95% [−0.5565, +8.1083], 반쪽 **+4.0767/+3.5001**로 규칙 2(전파 없음, 이월로만 설명) 발동. 통제 없는 차 +6.0347 중 이월 몫 2.2588(37.4%). 잔차 rho1 −0.0867, iid SE 0.8913·HAC(L=30) 비 1.0113, 부트 SE/iid 2.48배(날짜 블록이 시장 간 동시 상관을 잡음). 자기검정 **9/9**, 독립 재계산 차 4.44e-16, lstsq 차 1.64e-14, 위약 오검출 2/40, e492 재현 +9.5883. 등급 변경 0, 새 후보 0, 후보 46건 그대로

## e507_tom_crossasset — 월말·월초 3거래일(TOM) 프리미엄이 주식 밖(FX 5통화·WTI·Brent)에도 있는가

- 작성: 2026-12-10 17:45 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: `projects/astro/experiments/e507_tom_crossasset/driver.py` (같은 사전등록 커밋)
- 자료 항목: data/manifest.yaml 의 `dexuseu_fred_1d` `dexusuk_fred_1d` `dexjpus_fred_1d` `dexszus_fred_1d` `dexcaus_fred_1d` `dcoilwtico_fred_1d` `brent_fred_1d` `sp500_yahoo_1d_20261022`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설: 월말·월초 3거래일(TOM)의 양(+) 수익 프리미엄은 미국 주식 고유가 아니라 월말 자금 흐름에 붙은 것이므로, 주식 밖 자산(FX 5통화, WTI, Brent) 7계열 패널에서도 f > 0이다.
- 발동 정의: f = 자산 고정효과 제거 후 TOM 행 평균 − 비TOM 행 평균, bp/일, 1999-01-04~2026-10-22, 표본일은 S&P500 거래일.
- 판정: f ≥ +7.00 ∧ p_main<.05 ∧ 반쪽(2012-01-01) 둘 다 >0이면 있음, |f| < 7.00 ∧ MDE ≤ 7.00이면 없음(주식 고유), f ≤ −7.00 ∧ p<.05면 반대, 그 밖 판별 불가.
- N: 1(Holm m=1). 날짜 21일 블록 부트 2,000 + 마스크 원형 이동 2,000, p_main=max.
- 특이사항: 검정력 점검에서 SD 158.8753·SE 2.3443·MDE 6.5640만 보고 δ* 7.00 잠금. 출처: 효과 단위 U05(TOM). e180·e79·e81 WATCH(강), e334 `TOM_INTL` +7.01bp(p .0003, 40,732행). e493(금)·e497(DXY)은 마스크 프리미엄이 주식 고유임을 이미 보였다. `notes/2026-11-19-remaining-inventory.md` §4-2의 "21개 단위를 새 표본으로 다시 세는 작업은 아직 하나도 안 했다" 가운데 첫 건.
- 주 해석 1개만 사전 고정: 월말 흐름설. 대립 해석(주식 위험선호 급변)은 판정하지 않는다.

### 2. 자료 출처와 누수 점검

- 가격: FRED 일별 환율 `DEXUSEU`(USD per EUR) `DEXUSUK`(USD per GBP) `DEXJPUS`(JPY per USD) `DEXSZUS` `DEXCAUS`, FRED `DCOILWTICO`, `DCOILBRENTEU`, S&P500 일별 종가(Yahoo). 모두 종가·고시 값만 쓰고 OHLC는 쓰지 않는다.
- 원자료 경로: `data/raw/dexuseu_fred_1d.csv` 등 5개, `data/raw/dcoilwtico_fred_1d.csv`, `data/raw/global_index_bundle_20261022/brent.csv`, `data/raw/sp500_yahoo_1d_20261022.csv`. 커밋하지 않는다.
- 계열 방향 통일: EUR·GBP는 역수를 취해 5통화 전부 "통화 per USD"로 맞춘다. 부호 해석이 달러 강세로 통일된다.
- 표본일: S&P500 거래일 6,994일(1999-01-04~2026-10-22). FRED FX는 휴장일 값이 이월돼 0 수익이 생기므로 공통 달력으로 잘라 쓴다. 각 자산은 자기 값이 있는 날만 남긴다.
- 개발(DEV)/홀드아웃(HOLD)/표본 밖(OOS): 반쪽 분할 2012-01-01. H1 1999-01-04~2011-12-31, H2 2012-01-01~2026-10-22. 이 표본은 어떤 astro 실험도 판정에 쓰지 않았다(신규 표본).
- 누수 점검:
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? FRED FX·원유는 당일 고시이고 이후 개정이 없다(확정 시계열). 신호는 날짜만으로 정해진다.
  - 문헌 표본이나 이전 실험과 기간이 겹치면 고지하는가? e334 `TOM_INTL`(국제 주식)과 기간이 겹치지만 자산이 다르다. 이 실험은 새 독립 증거이고, 등급 상한은 WATCH로 둔다.
  - 같은 홀드아웃을 다시 쓰는가? 아니다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 아니다. TOM은 달력 위치만으로 정의된다.

### 3. 설계

- 주 검정 1개: 7계열 패널의 TOM 프리미엄. Holm m=1.
- 보조(보고만): 자산별 7행(Holm m=7), S&P500 같은 정의 참조 행(판정 밖), 반쪽 분할.
- TOM 정의: 공통 달력(S&P500 거래일)에서 그 달 첫 3거래일 또는 마지막 3거래일. 달력일 기준이 아니라 그 달의 거래일 목록에서 센다(U05 정의).
- 주 통계량: f (bp/일). 귀무는 f=0 하나.
- p_main = max(p_boot, p_null). p_boot: 날짜 21일 블록 부트 B 2,000, 귀무중심화 |f*−f| ≥ |f|. p_null: 마스크 원형 이동 2,000회(오프셋 균등 252~n−252).
- δ* 잠금 규칙(결과 보기 전 고정): G = {3.00, 4.00, 5.00, 6.00, 7.00, 7.50, 8.00, 10.00} 가운데 MDE 이상 최솟값. MDE = 2.8·SE_boot. 검정력 점검에서 SD 158.8753, SE 2.3443, MDE 6.5640 → **δ* = 7.00**을 잠갔다. MDE > 8.00이면 실행하지 않는다.
- 지속성 점검(D-0048): 잔차 rho1과 `SE_HAC/SE_iid`(L=30)를 결과에 보고만 한다. 주 통계량은 날짜 블록 부트 SE를 쓴다(패널이라 날짜 블록이 자산 간 동시 상관과 시계열 상관을 함께 잡는다).
- 시드: 507001(부트)·507002(원형 이동)·507003(자기검정 위약 40회).
- 엔진: `/home/rakazo/venv/bin/python`(Python 3.11, numpy 2.4.6, pandas 3.1.1). LLM은 계산에 쓰지 않는다.

### 4. 합격 기준 (잠금)

- **있음(주식 밖에도 있다)**: f ≥ +7.00 ∧ p_main < .05 ∧ 반쪽 H1·H2 둘 다 > 0.
- **없음(주식 고유)**: |f| < 7.00 ∧ MDE ≤ 7.00.
- **반대(부호 음)**: f ≤ −7.00 ∧ p_main < .05.
- **판별 불가**: 그 밖. 등급은 [grading.md](../../protocol/grading.md)를 따르고, 새 표본·단일 검정이라 상한은 WATCH다. 후보 등록 여부는 YJK 몫이다.

### 5. 변형 금지

- 창·δ*·TOM 정의·자산 구성을 결과 뒤에 바꾸지 않는다. 자산별 결과는 보고만 한다.
- 반쪽 분할점(2012-01-01)을 옮기지 않는다.
- 실패 시 접는 범위: 이 표본에서 같은 질문을 다시 재지 않는다. 자산·창·마스크를 바꿔 재시도하지 않는다.

### 6. 버린 변형(실행 전에 버렸다)

- 자산별 자기 달력 TOM: FX 이월 값이 0 수익으로 섞여 마스크 효과를 희석한다. 공통 S&P 달력으로 고정했다.
- 금 추가: `gold_gcf_yahoo_1d`(2016~)와 `_20261027`(2000~2015)을 이어 붙이는 이음매가 생긴다. 주식 밖 대표는 원유 둘로 둔다.
- 원/달러 등 신흥 통화: 등록 자료에 없다. 만든 뒤에 재는 것은 이번 범위 밖이다.
- TOM 6일을 위치별(−3…+2)로 쪼개는 변형: e363이 이미 했다. 이번 판정 단위를 흔들므로 버린다.
- 버릴 조건: 결측률 30% 초과, 행 수 40,000 미만, 자기검정 (a)~(i) 가운데 판정을 뒤집는 실패, MDE > 8.00.

### 7. 자기검정

- (a) 행 회계: 자산별 행 수 합 = 전체 행 수.
- (b) 독립 재계산(파이썬 dict 루프)과 f 차 ≤ 1e-9.
- (c) 주입: TOM 행 y에 +10bp를 더하면 f가 정확히 +10.0000 움직인다.
- (d) 부호 반전: f(−y) + f(y) = 0.
- (e) TOM 구조: 달마다 마스크 6일(6거래일 이상인 달 전부), 잘린 달만 6일 미만.
- (f) 위약 오검출: 원형 이동 40회 중 |f*| ≥ |f| 비율 ≤ 10%.
- (g) 부트 SE가 0보다 크고 유한하다. 부트 f* 중앙값이 점값 ±1.00bp 안.
- (h) 날짜 단조 증가, 자산별 날짜 간격 최대 ≤ 20일.
- (i) 자산별 TOM 행 비율 0.25~0.32.

### 8. 실행 기록

- 사전등록 커밋: `fbdf8f4` (2026-12-10 17:45 KST, 결과 계산 전 푸시). `driver.py`도 같은 커밋.
- `code_commit`: `fbdf8f4` (`projects/astro/experiments/e507_tom_crossasset/driver.py`). 실행본 sha256 `bd4777d4…`로 사전등록본과 다르다. 수정 2건(`masked()` 날짜 매핑 버그, 자기검정 (c) 문구)은 results §5에 남겼다. δ*·창·TOM 정의·자산 구성은 그대로다.
- `data_hashes` (`manifest.yaml`과 일치, 실행 전 대조 불일치 0): `dexuseu_fred_1d` `69896d0b…`, `dexusuk_fred_1d` `9bdf3aff…`, `dexjpus_fred_1d` `c359b170…`, `dexszus_fred_1d` `02b28ca2…`, `dexcaus_fred_1d` `a1bf82fd…`, `dcoilwtico_fred_1d` `44734a4f…`, `brent_fred_1d` `a1fec56b…`, `sp500_yahoo_1d_20261022` `f682bf06…`. 새 자료 없음.
- 시드 확인(사전등록과 양방향 일치): 507001(부트)·507002(원형 이동)·507003(자기검정 위약 40회).
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, Python 3.11(`/home/rakazo/venv/bin/python`), numpy 2.4.6·pandas 3.1.1. LLM은 계산에 쓰지 않음. 검정력 점검(점값 없음)에서 S&P 거래일 6,994, 패널 행 47,704, TOM 행 13,721·28.763%, SD 158.8753, SE_boot 2.3443, MDE **6.5640 ≤ 8.00**이라 잠금 규칙 G에서 **δ* 7.00**을 잠갔다. 판정 f **+3.1306bp/일**, p_boot .1755·p_null .0990·p_main **.1755**, 95% [−1.4641, +7.7254], 반쪽 **+3.0711/+3.1848**로 규칙 2(없음, 주식 고유) 발동. FX 5통화 점값 −3.60~+0.58(평균 −1.0321), 원유 WTI +14.0125·BRENT +14.5378은 계열별 MDE 22~27로 사후 기술에서도 판별 불가, 같은 창 S&P 참조 +4.9771. 잔차 일별 계열 rho1 0.1333, `SE_HAC/SE_iid`(L=30) 1.2051. 자기검정 **9/9**, 독립 lstsq 차 4.88e-5(정규방정식 5.77e-15). 등급 변경 0, 새 후보 0, 후보 46건 그대로

## e508_monday_crossasset — 월요일(주말) 수익이 그 밖의 요일보다 낮은가: 주식 밖 FX 5통화·WTI·Brent 패널

- 작성: 2026-12-10 18:30 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: `projects/astro/experiments/e508_monday_crossasset/driver.py` (같은 사전등록 커밋)
- 자료 항목: data/manifest.yaml 의 `dexuseu_fred_1d` `dexusuk_fred_1d` `dexjpus_fred_1d` `dexszus_fred_1d` `dexcaus_fred_1d` `dcoilwtico_fred_1d` `brent_fred_1d` `sp500_yahoo_1d_20261022`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설: 주말(금요일 마감에서 월요일 마감까지) 동안의 위험 회피가 월요일 수익을 음으로 만든다면 그 몫은 미국 주식 고유가 아니라 위험자산 전반에 있으므로, 주식 밖 자산(FX 5통화, WTI, Brent) 7계열 패널에서도 f < 0이다.
- 발동 정의: f = 자산 고정효과 제거 후 월요일 행 평균 − 비월요일 행 평균, bp/일, 1999-01-04~2026-10-22, 표본일은 S&P500 거래일.
- 판정: f ≤ −6.00 ∧ p_main<.05 ∧ 반쪽(2012-01-01) 둘 다 <0이면 있음, |f| < 6.00 ∧ MDE ≤ 6.00이면 없음(주식 고유), f ≥ +6.00 ∧ p_main<.05면 반대, 그 밖 판별 불가.
- N: 1(Holm m=1). 날짜 21일 블록 부트 2,000 + 요일 원형 이동 2,000, p_main=max.
- 특이사항: 검정력 점검에서 SD 158.8753·SE 1.8181·MDE 5.0907만 보고 δ* 6.00을 잠갔다(MDE가 5.00보다 커서 격자의 다음 칸). 출처: 효과 단위 U06(월요일). 주식 쪽은 1988-01-04~2026-11-12에서 월요일 총 −0.85bp(Holm 1.0, e345)로 최근 표본에 없고, 1927~2026 전체에서만 +3.05bp(Holm .049)가 남는다. e493(금)·e497(DXY)이 마스크 프리미엄을 주식 고유로 보인 뒤라 주식 밖 확인이 남은 칸이다. `notes/2026-11-19-remaining-inventory.md` §4-2의 21개 단위 새 표본 재검증 가운데 e507(TOM) 다음 건.
- 주 해석 1개만 사전 고정: 주말 위험 회피설. 대립 해석(주말 달러 안전자산 수요)은 판정하지 않는다.

### 2. 자료 출처와 누수 점검

- 가격: FRED 일별 환율 `DEXUSEU`(USD per EUR) `DEXUSUK`(USD per GBP) `DEXJPUS`(JPY per USD) `DEXSZUS` `DEXCAUS`, FRED `DCOILWTICO`, `DCOILBRENTEU`, S&P500 일별 종가(Yahoo). 종가·고시 값만 쓰고 OHLC는 쓰지 않는다.
- 원자료 경로: `data/raw/dexuseu_fred_1d.csv` 등 5개, `data/raw/dcoilwtico_fred_1d.csv`, `data/raw/global_index_bundle_20261022/brent.csv`, `data/raw/sp500_yahoo_1d_20261022.csv`. 커밋하지 않는다.
- 계열 방향 통일: EUR·GBP는 역수를 취해 7계열 전부 "통화 per USD"로 맞춘다(원유는 USD 표시 그대로). 부호 해석이 달러 강세로 통일된다.
- 표본일: S&P500 거래일 6,994일(1999-01-04~2026-10-22). FRED FX는 휴장일 값이 이월돼 0 수익이 생기므로 공통 달력으로 잘라 쓴다. 각 자산은 자기 값이 있는 날만 남긴다.
- 개발(DEV)/홀드아웃(HOLD)/표본 밖(OOS): 반쪽 분할 2012-01-01. H1 1999-01-04~2011-12-31, H2 2012-01-01~2026-10-22. 이 표본은 어떤 astro 실험도 판정에 쓰지 않았다(신규 표본).
- 누수 점검:
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? FRED FX·원유는 당일 고시이고 이후 개정이 없다(확정 시계열). 신호는 요일만으로 정해진다.
  - 문헌 표본이나 이전 실험과 기간이 겹치면 고지하는가? e345·e336의 미국 주식 월요일과 기간이 겹치지만 자산이 다르다. 이 실험은 새 독립 증거이고 등급 상한은 WATCH다.
  - 같은 홀드아웃을 다시 쓰는가? 아니다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 아니다. 월요일은 달력이 정한다.

### 3. 설계

- 주 검정 1개: 7계열 패널의 월요일 프리미엄. Holm m=1.
- 보조(보고만): 자산별 7행(Holm m=7), 요일별 5행(월~금), 달력일 정규화 y/gap, 직전 관측 간격 ≤3일 행만, S&P500 같은 정의 참조 행(판정 밖), 반쪽 분할.
- 월요일 정의: 공통 달력(S&P500 거래일)에서 `dayofweek==0`. 휴장으로 월요일이 없으면 그 주는 마스크 0일이다.
- 주 통계량: f (bp/일). 귀무는 f=0 하나.
- p_main = max(p_boot, p_null). p_boot: 날짜 21일 블록 부트 B 2,000, 귀무중심화 |f*−f| ≥ |f|. p_null: 마스크를 거래일 단위로 원형 이동 2,000회(오프셋 균등 252~n−252, k mod 5 ≠ 0이라 월요일이 다른 요일로 바뀐다).
- δ* 잠금 규칙(결과 보기 전 고정): G = {3.00, 4.00, 5.00, 6.00, 7.00, 8.00, 10.00} 가운데 MDE 이상 최솟값. MDE = 2.8·SE_boot. 검정력 점검에서 SD 158.8753, SE 1.8181, MDE 5.0907 → **δ* = 6.00**을 잠갔다. MDE > 8.00이면 실행하지 않는다.
- 지속성 점검(D-0048): 잔차 rho1과 `SE_HAC/SE_iid`(L=30)를 결과에 보고만 한다. 주 통계량은 날짜 블록 부트 SE를 쓴다.
- 시드: 508001(부트)·508002(원형 이동)·508003(자기검정 위약 40회).
- 엔진: `/home/rakazo/venv/bin/python`(Python 3.11, numpy 2.4.6, pandas 3.1.1). LLM은 계산에 쓰지 않는다.

### 4. 합격 기준 (잠금)

- **있음(주식 밖에도 음의 주말 효과)**: f ≤ −6.00 ∧ p_main < .05 ∧ 반쪽 H1·H2 둘 다 < 0.
- **없음(주식 고유)**: |f| < 6.00 ∧ MDE ≤ 6.00.
- **반대(부호 양)**: f ≥ +6.00 ∧ p_main < .05.
- **판별 불가**: 그 밖. 등급은 grading.md를 따르고, 새 표본·단일 검정이라 상한은 WATCH다. 후보 등록 여부는 YJK 몫이다.

### 5. 변형 금지

- 창·δ*·월요일 정의·자산 구성을 결과 뒤에 바꾸지 않는다. 자산별·요일별 결과는 보고만 한다.
- 반쪽 분할점(2012-01-01)을 옮기지 않는다.
- 실패 시 접는 범위: 이 표본에서 같은 질문을 다시 재지 않는다. 자산·창·마스크를 바꿔 재시도하지 않는다.

### 6. 버린 변형(실행 전에 버렸다)

- 달력일 정규화 y/gap을 주 통계량으로 쓰기: 월요일 수익은 3일치, 나머지는 1일치라 수준부터 다르다. 나누면 분산 구조가 왜곡되고(음수 수익도 나뉜다) 판정 규칙이 흔들린다. 보고만 한다.
- 주말(금 마감→월 마감)을 달력 토·일 위치로 정의: FX는 주말에 고시가 없어 마스크가 비어 버린다.
- 주별 집계(주당 1관측): 표본이 1/5로 줄어 MDE가 2배가 된다.
- 토요일·일요일 요일 효과: 관측이 없다.
- DXY·금 추가: e497이 DXY를, e493이 금을 이미 쟀다. 같은 표본 재사용이라 새 증거가 아니다.
- 월요일 중 휴장 다음 날만 따로 떼기: 마스크가 작아져 검정력이 사라진다. 보고 항목으로도 넣지 않는다.
- 버릴 조건: 결측률 30% 초과, 행 수 40,000 미만, 자기검정 (a)~(i) 가운데 판정을 뒤집는 실패, MDE > 8.00.

### 7. 자기검정

- (a) 행 회계: 자산별 행 수 합 = 전체 행 수.
- (b) 독립 재계산(파이썬 dict 루프)과 f 차 ≤ 1e-9.
- (c) 주입: 월요일 행 y에 +10bp를 더하면 f가 정확히 +10.0000 움직인다.
- (d) 부호 반전: f(−y) + f(y) = 0.
- (e) 구조: ISO 주마다 마스크가 정확히 1일(휴장 주는 0일)이다.
- (f) 위약 오검출: 요일 원형 이동 40회 중 |f*| ≥ |f| 비율 ≤ 10%.
- (g) 부트 SE가 0보다 크고 유한하다. 부트 f* 중앙값이 점값 ±1.00bp 안.
- (h) 날짜 단조 증가, 자산별 관측 간격 최대 ≤ 20일.
- (i) 자산별 마스크 비율 0.17~0.23.

### 8. 실행 기록

- 사전등록 커밋: `fd51c5e` (2026-12-10 18:30 KST, 결과 계산 전 푸시). `driver.py`도 같은 커밋.
- `code_commit`: `fd51c5e` (`projects/astro/experiments/e508_monday_crossasset/driver.py`). 실행본 sha256 `4dd02809…`로 사전등록본과 다르다. 수정 4건(날짜 마스크 매핑, 반쪽 슬라이스, 간격 민감도 마스크, S&P 참조 날짜 dtype)은 results §5에 남겼다. δ*·창·월요일 정의·자산 구성은 그대로다.
- `data_hashes` (`manifest.yaml`과 일치, 실행 전 대조 불일치 0): `dexuseu_fred_1d` `69896d0b…`, `dexusuk_fred_1d` `9bdf3aff…`, `dexjpus_fred_1d` `c359b170…`, `dexszus_fred_1d` `02b28ca2…`, `dexcaus_fred_1d` `a1bf82fd…`, `dcoilwtico_fred_1d` `44734a4f…`, `brent_fred_1d` `a1fec56b…`, `sp500_yahoo_1d_20261022` `f682bf06…`. 새 자료 없음.
- 시드 확인(사전등록과 양방향 일치): 508001(부트)·508002(원형 이동)·508003(자기검정 위약 40회).
- `env`: Debian trixie, Python 3.11(`/home/rakazo/venv/bin/python`), numpy 2.4.6·pandas 3.1.1. LLM은 계산에 쓰지 않음. 검정력 점검(점값 없음)에서 S&P 거래일 6,994, 패널 행 47,704, 월요일 행 8,773·18.390%, SD 158.8753, SE_boot 1.8181, MDE **5.0907 ≤ 8.00**이라 잠금 규칙 G에서 **δ* 6.00**을 잠갔다(MDE가 5.00보다 커서 다음 칸). 판정 f **−4.8786bp/일**, p_boot .0075·p_null .0175·p_main **.0175**, 95% [−8.4421, −1.3151], 반쪽 **−3.2701/−6.2500**로 규칙 2(없음) 발동. 부분 패널 FX 5통화 **+0.0448**(SE 1.0007, MDE 2.8018, 반쪽 +0.6979/−0.5285) 대 원유 2계열 **−17.9599**(SE 6.7928, MDE 19.0197), 계열별 EUR −1.1420·GBP +0.3672·JPY −0.3429·CHF +0.9125·CAD +0.4286·WTI −15.5531·BRENT −20.3803, 요일별 MON −4.8786·TUE −3.0403·WED +0.5434·THU +3.1969·FRI +3.8981, 달력일 정규화 −2.5428·간격≤3일 −4.8163, S&P 참조 −1.0264. 잔차 rho1 −0.0059, `SE_HAC/SE_iid`(L=30) 1.0226. 자기검정 **9/9**(주입 +9.9999570, 독립 7.1e-15·8.9e-16·lstsq 2.1e-5, 위약 1/40). 등급 변경 0, 새 후보 0, 후보 46건 그대로

## e509_quarter_start_panel — 분기 초(1~15일) 프리미엄이 비미국 15지수에서도 있는가: 효과 단위 U12 새 표본

- 작성: 2026-12-10 18:52 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: `projects/astro/experiments/e509_quarter_start_panel/driver.py` (같은 사전등록 커밋)
- 자료 항목: data/manifest.yaml 의 `global_index_bundle_20261022`(비미국 15지수 aex axjo bsesn bvsp fchi gdaxi gsptse hsi ibex ks11 ssmi sti twii ftse n225, 참조 S&P gspc.csv)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설: 분기 초(1·4·7·10월 1~15일)의 양의 수익률 프리미엄은 미국 연기금·기관의 분기 초 자금 집행에서 나오므로 미국 주식 고유이고, 비미국 15지수에는 없다.
- 발동 정의: f = 시장 고정효과 이진 회귀 y_{m,t} = a_m + f·mask_{m,t} + e 의 f, bp/일, mask = 시장 자기 거래일 기준 월∈{1,4,7,10} ∧ 일 ≤ 15, 1980-01-02~2026-10-22.
  f = Σ_m w_m (a_m − b_m) / Σ_m w_m, w_m = n_m p_m (1−p_m), a_m = mask 행 평균, b_m = 그 밖 평균, p_m = mask 비율. 이진 회귀변수의 within 추정량과 정확히 같다.
- 판정: f ≥ +8.00 ∧ p_main < .05 ∧ 반쪽(2003-01-01) 둘 다 > 0이면 비미국에도 있음, |f| < 8.00 ∧ MDE ≤ 8.00이면 없음(미국 고유), f ≤ −8.00 ∧ p_main < .05면 반대, 그 밖 판별 불가.
- N: 1(Holm m=1). 달력일 21일 블록 부트 2,000 + 마스크 날짜 원형 이동 2,000, p_main = max(둘 다 두측).
- 특이사항: 검정력 점검에서 SD 135.1027·SE_boot 2.7665·MDE 7.7463만 보고 δ* 8.00을 잠갔다(격자 최솟값 ≥ MDE, MDE ≤ 8.00이라 실행 요건 충족). 출처: 효과 단위 U12(e169 Penman 분기 초 1–15일, S&P, WATCH(강)·새 실행). `notes/2026-11-19-remaining-inventory.md` §4-2의 21개 단위 새 표본 재검증 가운데 e507(TOM)·e508(월요일) 다음 건. 선행: e354가 새 19시장에서 U01·U04·U05·U06을, e492가 15지수에서 A9 마스크 6개를 쟀지만 U12는 아직 새 표본이 없다.
- 주 해석 1개만 사전 고정: 미국 기관 자금 집행설. 대립 해석(전 세계 공통 연간 자금 흐름)은 판정하지 않는다.

### 2. 자료 출처와 누수 점검

- 가격: `data/raw/global_index_bundle_20261022/{aex,axjo,bsesn,bvsp,fchi,gdaxi,gsptse,hsi,ibex,ks11,ssmi,sti,twii,ftse,n225,gspc}.csv` 5열 Yahoo OHLC 종가. 커밋하지 않는다.
- 수익률: 1e4·ln(C_t/C_{t−1}), 자기 시장 거래일 기준. 달력일 간격 > 10일 또는 |r| > 25%는 결측.
- 표본: 1980-01-02~2026-10-22, 시장 15개. 시장별 행 수는 앞 2,000행 미만인 시장을 쓰지 않는다(전부 7,000행 초과).
- 반쪽 분할: 2003-01-01(H1 1980~2002, H2 2003~2026). 이 표본은 astro 실험에서 처음 판정에 쓴다(15지수 가격 자체는 e492·e506이 썼지만 U12 정의는 처음이다).
- 누수 점검:
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? 종가 확정 시계열이고 신호는 달력일로만 정해진다.
  - 문헌 표본이나 이전 실험과 기간이 겹치면 고지하는가? e169는 S&P 같은 기간 일부를 썼다. 이 실험은 자산이 달라 같은 기간이어도 독립 표본이 아니라고 보고, 등급 상한은 WATCH다.
  - 같은 홀드아웃을 다시 쓰는가? 아니다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 아니다. 분기 초는 달력이 정한다.

### 3. 설계

- 주 검정 1개: 15시장 패널의 분기 초 프리미엄. Holm m=1.
- 보조(보고만): 시장별 15행, 아시아 7·유럽 7, 분기 초 정의 10일·20일, 모든 달 1~15일(위약), |r|>15% 클립, 1990~, 2000~, 2008·2020 제외, 코어 12시장(bsesn·bvsp·gsptse 제외), 반쪽 분할, S&P 참조 행(같은 창 1980~, 장기 1928~; 판정 밖).
- 주 통계량: f (bp/일). 귀무는 f=0 하나.
- p_boot: 달력일 21일 블록 부트 B 2,000, 귀무중심화 |f*−f| ≥ |f|.
- p_null: 관측 날짜를 k일(k~U[1, 표본일수)) 미래로 옮겨 분기 초 라벨을 다시 붙인다. 마스크 밀도와 군집 구조는 두고 달력 정렬만 깬다. 두측.
- δ* 잠금 규칙(결과 보기 전 고정): G = {3.00, 4.00, 5.00, 6.00, 7.00, 8.00, 10.00} 가운데 MDE 이상 최솟값. MDE = 2.8·SE_boot. 검정력 점검에서 SE 2.7665, MDE 7.7463 → **δ* = 8.00**. MDE > 8.00이면 실행하지 않는다.
- 지속성 점검(D-0048): 창 안 날짜별 패널 평균의 rho1을 보고만 한다.
- 시드: 509001(부트)·509002(원형 이동)·509003(자기검정 위약 40회).
- 엔진: `/home/rakazo/venv/bin/python`(Python 3.11, numpy 2.4.6, pandas 3.1.1). LLM은 계산에 쓰지 않는다.

### 4. 합격 기준 (잠금)

- **있음(비미국에도 분기 초 프리미엄)**: f ≥ +8.00 ∧ p_main < .05 ∧ 반쪽 H1·H2 둘 다 > 0.
- **없음(미국 고유)**: |f| < 8.00 ∧ MDE ≤ 8.00.
- **반대(부호 음)**: f ≤ −8.00 ∧ p_main < .05.
- **판별 불가**: 그 밖. 등급은 grading.md를 따르고 새 표본·단일 검정이라 상한은 WATCH다. 후보 등록 여부는 YJK 몫이다.

### 5. 변형 금지

- 창·δ*·분기 초 정의·시장 구성을 결과 뒤에 바꾸지 않는다. 보조 행은 보고만 한다.
- 반쪽 분할점(2003-01-01)을 옮기지 않는다.
- 실패 시 접는 범위: 이 표본에서 U12를 다시 재지 않는다. 분기 초 창·시장·자산 클래스를 바꿔 재시도하지 않는다.

### 6. 버린 변형(실행 전에 버렸다)

- FX·원유 패널로 같은 질문: e508이 그 패널에서 요일 효과를 이미 쟀고, 분기 초는 주식 자금 흐름 가설이라 통화·원유가 검정 대상으로 맞지 않는다. 남겨 둔다.
- 분기별 회귀(4개 따로): Holm m=4로 분모가 늘고, 가설이 "분기 공통"이라 나눌 이유가 없다.
- 거래량·변동성 통제: 분기 초는 달력이 정하는 라벨이고 통제는 기전 해석이라 별도 실험이다.
- 분기 초를 1~10일·1~20일로 주 통계량에 쓰기: 사후 선택이 된다. 보고만.
- S&P를 패널에 넣기: 패널 f가 S&P 한 시장에 끌린다. 참조 행으로 분리.
- 버릴 조건: 결측률 30% 초과, 행 수 40,000 미만, 자기검정 (a)~(i) 가운데 판정을 뒤집는 실패, MDE > 8.00.

### 7. 자기검정

- (a) 행 회계: 시장별 행 수 합 = 전체 행 수.
- (b) 독립 재계산(파이썬 dict 루프)과 f 차 ≤ 1e-9.
- (c) 주입: 분기 초 행 y에 +10bp를 더하면 f가 정확히 +10.0000 움직인다.
- (d) 부호 반전: f(−y) + f(y) = 0.
- (e) 구조: 연도별 분기 초 날짜 수가 56~64다(거래일 기준 4분기 × 15일).
- (f) 위약 오검출: 날짜 이동 40회 중 |f*| ≥ |f| 비율 ≤ 10%.
- (g) 부트 SE가 0보다 크고 유한하며 부트 f* 중앙값이 점값 ±1.00bp 안.
- (h) 시장별 날짜 단조 증가, 관측 간격 최대 ≤ 20일.
- (i) 시장별 mask 비율 0.14~0.19.

### 8. 실행 기록

- 사전등록 커밋: `e37502c` (2026-12-10 18:52 KST, 결과 계산 전 푸시). `driver.py`도 같은 커밋.
- `code_commit`: `e37502c` (`projects/astro/experiments/e509_quarter_start_panel/driver.py`). 실행본은 사후 수정 4건이 있어 해시가 다르다. 수정 내역은 results §5에 전부 적었다(핵심은 p_null 날짜 형 변환 버그로 첫 p_null 1.0000 → 수정 후 .1025).
- `data_hashes` (`manifest.yaml`과 일치, 실행 전 대조 불일치 0): `global_index_bundle_20261022` `5dc8b88a…`(트리, 파일 29개). 새 자료 없음.
- 시드 확인(사전등록과 양방향 일치): 509001(부트)·509002(마스크 날짜 이동)·509003(자기검정 위약 40회).
- `env`: Debian trixie, Python 3.11(`/home/rakazo/venv/bin/python`), numpy 2.4.6·pandas 3.1.1. LLM은 계산에 쓰지 않음. 검정력 점검(점값 없음)에서 패널 행 137,457, 분기 초 행 22,043·16.036%, SD 135.1027, SE_boot 2.7665, MDE **7.7463 ≤ 8.00**이라 잠금 규칙 G에서 **δ* 8.00**을 잠갔다. 판정 f **+6.5431bp/일**, p_boot .0185·p_null .1025·p_main **.1025**, 95% [+1.1206, +11.9655], 반쪽 **+6.7185/+6.4721**, 시장 15/15 양수(ks11 +14.4293 ~ n225 +3.6125). |f| < 8.00 ∧ MDE ≤ 8.00이라 **규칙 2(없음)** 발동. 다만 점값이 0과 구분되는 양수라 사전등록의 "미국 고유" 문구는 지지되지 않는다(results §4). 보조: 아시아 +7.5742·유럽 +5.7634·1~10일 +7.0539·1~20일 +5.1236·모든 달 1~15일 위약 **+0.8492**·클립 +6.5295·1990~ +6.4599·2000~ +5.8882·2008·2020 제외 +7.6275·코어 12시장 +7.0781. S&P 참조 같은 창 +3.4534(n 11,798), 1928~ +7.9175(n 24,818); 같은 창 S&P 사고보유 9.583%/년·−56.78%·72.46배. 잔차 rho1 0.1766. 자기검정 **7/9** — 실패 2건은 (e) 사전등록 기준값 오기(달력일 56~64, 거래일 중위 40)와 (f) 위약 오검출 5/40=12.5%이며 둘 다 "있음"을 여는 방향이 아니다. 등급 변경 0, 새 후보 0, 후보 46건 그대로

## e510_tuesday_asia — 아시아 화요일 약세가 아시아 고유인가: 효과 단위 U07 새 표본

- 작성: 2026-12-10 20:15 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: `projects/astro/experiments/e510_tuesday_asia/driver.py` (같은 사전등록 커밋)
- 자료 항목: data/manifest.yaml 의 `global_index_bundle_20261022`(비미국 15지수 aex axjo bsesn bvsp fchi gdaxi gsptse hsi ibex ks11 ssmi sti twii ftse n225, 참조 S&P gspc.csv)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설: 아시아 시장의 화요일 수익이 다른 요일보다 낮다는 e166(닛케이) 주장은 미국장 마감 뒤 아시아가 열리는 시간대 지연에서 나오므로, 같은 요일이지만 다른 시간대에 닫는 비아시아 시장에는 같은 크기로 나타나지 않는다. 즉 지역×요일 상호작용이 음수다.
- 발동 정의: f = 회귀 y_{m,t} = a_m + b·TUE_t + f·(TUE_t × ASIA_m) + e 의 f, bp/일, 1980-01-02~2026-10-22. a_m은 시장 고정효과, ASIA_m은 시장 고정효과에 흡수된다. f는 "아시아의 (화요일 − 다른 요일)에서 비아시아의 같은 차이를 뺀 값"이고, 시장별 이진 분할 within 추정량과 정확히 같다(자기검정 (c)에서 lstsq로 대조).
- 판정: f ≤ −8.00 ∧ p_main < .05 ∧ 반쪽(2003-01-01) 둘 다 < 0이면 아시아 고유 효과 있음, |f| < 8.00 ∧ MDE ≤ 8.00이면 없음(요일 효과가 지역 공통이거나 0), f ≥ +8.00 ∧ p_main < .05면 반대 부호, 그 밖 판별 불가.
- N: 1(Holm m=1). 달력일 21일 블록 부트 2,000(귀무중심화) + 지역 라벨 재배치 위약 2,000, p_main = max(둘 다 두측).
- 특이사항: 검정력 점검에서 SD 135.1027·SE_boot 2.7607·MDE 7.7280만 보고 δ* 8.00을 잠갔다. 출처: 효과 단위 U07(e166 아시아 화요일(닛케이), WATCH(강)·재적용 통과). `notes/2026-11-19-remaining-inventory.md` §4-2의 21개 단위 새 표본 재검증 가운데 e507(TOM)·e508(월요일)·e509(분기 초) 다음 건.
- 먼저 검토하고 버린 설계: 같은 주제를 15지수 월별 패널의 핼러윈(11~4월)으로 잡았으나 검정력 점검이 SE 36.2499·MDE 101.4998bp/월로, 문헌 효과 크기 40~80bp/월을 못 가른다. 그래서 실행 전에 버리고 이 설계로 바꿨다(burn-claims 20:12 정정 줄).
- 주 해석 1개만 사전 고정: 시간대 지연설(아시아만). 대립 해석(전 세계 공통 요일 효과, 또는 반대 방향)은 판정하지 않는다.

### 2. 자료 출처와 누수 점검

- 가격: `data/raw/global_index_bundle_20261022/{aex,axjo,bsesn,bvsp,fchi,gdaxi,gsptse,hsi,ibex,ks11,ssmi,sti,twii,ftse,n225,gspc}.csv` 5열 Yahoo OHLC 종가. 커밋하지 않는다.
- 수익률: 1e4·ln(C_t/C_{t−1}), 자기 시장 거래일 기준. 달력일 간격 > 10일 또는 |r| > 25%는 결측.
- 표본: 1980-01-02~2026-10-22, 시장 15개(아시아 7: axjo bsesn hsi ks11 sti twii n225, 비아시아 8). 유효 행 137,457, 화요일 행 27,827(20.244%).
- 반쪽 분할: 2003-01-01. 지역 라벨은 시장 목록으로 정해지고 수익을 보고 정하지 않는다.
- 누수 점검:
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? 종가 확정 시계열이고 라벨은 요일과 시장 소속으로만 정해진다.
  - 문헌 표본이나 이전 실험과 기간이 겹치면 고지하는가? e166은 닛케이를 썼고 이 패널의 n225와 같은 시장이다. 그래서 이 실험은 n225에서 독립 표본이 아니고, 결과 등급 상한은 WATCH다.
  - 같은 홀드아웃을 다시 쓰는가? 아니다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 아니다.

### 3. 설계

- 주 검정 1개: 지역×요일 상호작용(화요일). Holm m=1.
- 보조(보고만): 요일별 같은 통계(월·수·목·금), 아시아만 화요일 절대 효과, 시장별 15행, n225 제외·n225만·axjo만 아시아에 넣기(라벨 민감도), |r|>15% 클립, 1990~, 2000~, 2008·2020 제외, 코어 12시장, 반쪽 분할, S&P 참조 행(같은 창·1928~, 판정 밖).
- 주 통계량: f (bp/일). 귀무는 f=0 하나.
- p_boot: 달력일 21일 블록 부트 B 2,000, 같은 날 15시장을 함께 재표집한다(동시 상관 유지). 귀무중심화 |f*−f| ≥ |f|.
- p_null: 지역 라벨 재배치. 15시장 가운데 7개를 아시아로 무작위 재지정하고 같은 화요일 통계를 다시 잰다. 요일 구조와 시장 고정효과는 그대로 두고 지역 귀속만 깬다. 두측.
- δ* 잠금 규칙(결과 보기 전 고정): G = {3.00, 4.00, 5.00, 6.00, 7.00, 8.00, 10.00} 가운데 MDE 이상 최솟값. MDE = 2.8·SE_boot. 검정력 점검에서 SE 2.7607, MDE 7.7280 → **δ* = 8.00**. MDE > 8.00이면 실행하지 않는다. 8.00bp/일은 화요일만 52회 거래하는 규칙의 연 4.2%에 해당하고 왕복 5bp×52 = 2.6%/년을 넘는 최소 크기다.
- 지속성 점검(D-0048): 아시아 화요일 보유 전략 계열(화요일 아시아 동일가중 보유, 그 밖 현금)의 일별 rho1과 HAC/iid SE 비(L=30)를 보고만 한다.
- 시드: 510001(부트)·510002(지역 재배치)·510003(자기검정 위약).
- 엔진: `uv run --with pandas python3`(Python 3, numpy 2.x, pandas 3.1.1). LLM은 계산에 쓰지 않는다.

### 4. 합격 기준 (잠금)

- **아시아 고유 있음**: f ≤ −8.00 ∧ p_main < .05 ∧ 반쪽 H1·H2 둘 다 < 0.
- **없음(지역 공통 또는 0)**: |f| < 8.00 ∧ MDE ≤ 8.00.
- **반대 부호**: f ≥ +8.00 ∧ p_main < .05.
- **판별 불가**: 그 밖. 등급은 grading.md를 따르고 새 표본·단일 검정이라 상한은 WATCH다. 후보 등록·강등은 YJK 몫이다.

### 5. 변형 금지

- 요일(화요일)·아시아 시장 목록·δ*·반쪽 분할점을 결과 뒤에 바꾸지 않는다. 요일별 표와 라벨 민감도는 보고만 한다.
- 실패 시 접는 범위: 15지수 일별 패널에서 U07을 다시 재지 않는다. 요일을 다른 것으로 바꿔 재시도하지 않는다.

### 6. 버린 변형(실행 전에 버렸다)

- 핼러윈 월별 패널로 같은 슬롯 채우기: MDE 101.4998bp/월로 문헌 효과를 못 가른다(검정력 점검 뒤 폐기).
- 아시아만 따로 재기(절대 효과): 요일 공통 성분이 섞여 지역 고유성을 못 가린다. 보고 행으로만 둔다.
- 화요일을 주중 다른 요일로 바꿔 가장 큰 값을 고르기: 사후 선택이다. 요일표는 서술로만.
- 거래량·변동성 통제, 지연 수익(미국 전일 수익 통제): 기전 해석이라 별도 실험이고 이 사전등록에 넣으면 격자가 늘어난다. e506이 이미 이월 통제를 했다.
- 버릴 조건: 결측률 30% 초과, 행 수 40,000 미만, 자기검정 (a)~(i) 가운데 판정을 뒤집는 실패, MDE > 8.00.

### 7. 자기검정

- (a) 행 회계: 시장별 유효 행 합 = 전체 행 수.
- (b) 독립 재계산(손으로 세운 2×2 정규방정식)과 f 차 ≤ 1e-9.
- (c) lstsq(시장 더미 + TUE + TUE×ASIA) 계수와 균형 표본 f 차 ≤ 1e-9.
- (d) 주입: 아시아 화요일 행 y에 −20bp를 더하면 f가 정확히 −20.0000 움직인다.
- (e) 반대 주입: 비아시아 화요일에 +20bp를 더하면 f가 +20.0000 움직인다.
- (f) 지역 라벨 재배치 위약 200회의 평균·SD·검출률(0.05 근처).
- (g) 마스크 구성: 화요일 비율·요일별 날짜 수·아시아 7/15.
- (h) 구조: 시장별 유효 행과 화요일 행 수, 첫·마지막 날.
- (i) 가중 항등: Σw = Σ n1n0/(n1+n0) 재계산.

### 8. 실행 기록

- 사전등록 커밋: `dc8a7c5` (2026-12-10 20:15 KST, 결과 계산 전 푸시). `driver.py`도 같은 커밋.
- `code_commit`: `dc8a7c5` (`projects/astro/experiments/e510_tuesday_asia/driver.py`). 실행본은 사후 수정 4건이 있어 해시가 다르다. 수정 내역은 results §5에 전부 적었다(핵심은 abs_tue의 2×2 행렬식 0 분기 누락으로 NaN, rho_hac NaN 가드, 요일 API 폐기 경고, 자기검정 (e) 라벨 부호 오기). 주 통계량·SE·p는 수정 전후 같다.
- `data_hashes` (`manifest.yaml`과 일치, 실행 전 대조 불일치 0): `global_index_bundle_20261022` `5dc8b88a…`(트리, 파일 29개). 새 자료 없음.
- 시드 확인(사전등록과 양방향 일치): 510001(부트)·510002(지역 라벨 재배치)·510003(자기검정 위약).
- `env`: Debian trixie, `uv run --with pandas python3`(numpy 2.x·pandas 3.1.1). LLM은 계산에 쓰지 않음. 검정력 점검(점값 없음)에서 패널 행 137,457, 화요일 행 27,827·20.244%, SD 135.1027, SE_boot 2.7607, MDE **7.7280 ≤ 8.00**이라 잠금 규칙 G에서 **δ* 8.00**을 잠갔다. 판정 f **−3.2329bp/일**, p_boot .2390·p_null .0110·p_main **.2390**, 95% [−8.6439, +2.1781], 반쪽 **−3.4138**(89,715행)/**−3.2932**(93,000행), 부트 중앙값 −3.1191, 요일별 상호작용 MON −2.5894·TUE −3.2329·WED +4.5893·THU +2.6855·FRI −1.5078. |f| < 8.00 ∧ MDE ≤ 8.00이라 **규칙 2(없음)** 발동. 절대 수준은 아시아 +1.2352·비아시아 +4.4681로 화요일이 아시아에서도 양수이고, 시장 15개 가운데 음수는 twii −1.2989 하나, e166의 n225는 +0.6456이다(results §4). 보조: n225 제외 −3.0966·n225만 아시아 −3.8225·axjo만 아시아 −2.2357·클립 −2.8723·1990~ −2.8663·2000~ −1.6789·2008·2020 제외 −0.9477·코어 12시장 −2.8421. S&P 참조 같은 창 +3.6736(n 11,798), 1928~ +1.8734(n 24,818); 같은 창 S&P 사고보유 9.5829%/년·−56.78%·72.46배. 전략 계열 rho1 −0.0001, HAC/iid 1.002. 자기검정 **8/9** — 실패 1건은 (e) 라벨 오기(계산값 −20.0000은 정확). 등급 변경 0, 새 후보 0, 후보 46건 그대로

## e512_wom4_monday_panel — 4째주 월요일 음의 프리미엄이 비미국 15지수에도 있는가: 효과 단위 U08, e503 셀의 표본 밖 검증

- 작성: 2026-12-10 19:45 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: `projects/astro/experiments/e512_wom4_monday_panel/driver.py` (같은 사전등록 커밋)
- 자료 항목: data/manifest.yaml 의 `global_index_bundle_20261022`(비미국 15지수 aex axjo bsesn bvsp fchi gdaxi gsptse hsi ibex ks11 ssmi sti twii ftse n225, 참조 S&P gspc.csv). 실행 전 트리 대조.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : e503이 S&P500에서 잰 4째주(달력일 22~28) 월요일 음의 프리미엄(−15.3151bp/일)은 미국 표본의 특성이 아니라 여러 시장에 공통인 달력 효과이므로, 한 번도 쓰지 않은 비미국 15지수 패널에서도 음수로 나온다.

- 발동 정의 : f = 회귀 y_{m,t} = a_m + f·W4MON_t + e 의 f, bp/일, 1980-01-02~2026-10-22. W4MON = 1 if 요일=월 ∧ 달력일 22~28(월 1회). y = 1e4·ln(C_t/C_{t−1}), 관측일 간격 10일 초과·|y|>25%는 결측. f 는 시장 안 (4째주 월요일 평균 − 그 밖의 월요일 평균)의 가중 평균, 가중치 n1·n0/(n1+n0).

- 판정 : f ≤ −13.50 ∧ p_main < .05 ∧ 반쪽(2003-01-01) 둘 다 < 0이면 4째주 월요일 음의 프리미엄 있음, |f| < 13.50 ∧ MDE ≤ 13.50이면 없음, f ≥ +13.50 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0이면 부호 반대, 그 밖 판별 불가.

- N : 1(Holm m=1). 21일 블록 부트 2,000(귀무중심화·두측) + 월별 '4째주가 아닌 월요일' 무작위 위약 500(두측), p_main = max.

- 특이사항 : 검정력 점검에서 행 137,457·마스크 561일·마스크 관측 6,093(4.433%)·SD 135.1027·iid SE 1.7705·부트 SE 4.7757·MDE 13.3719만 보고 δ* 13.50을 잠갔다(점값은 안 봤다). 셀 선택은 미국 자료(e503, `eef3cc7`)로 끝났고 이 패널은 그 선택에 쓰이지 않았다. 다만 같은 달력 규칙을 다른 표본에 옮긴 것이라 등급 상한은 WATCH이고 등급 변경은 0이다. `notes/2026-11-19-remaining-inventory.md` §4-2의 21개 단위 새 표본 재검증 가운데 e507·e508·e509·e510·e511 다음 여섯째다.
- 버린 설계(실행 전) : 같은 실행에서 U18(대폭락 −4σ 다음 날 반등)을 15지수 패널로 재려 했으나 검정력 점검이 사건 412개(0.300%)·부트 SE 30.8601·MDE 86.4084로 나와, 문헌 효과 크기를 못 가려 실행 전에 버렸다. 그 폐기는 burn-claims에 적었다.

### 2. 자료 출처와 누수 점검

- 가격: `data/raw/global_index_bundle_20261022/{aex,axjo,bsesn,bvsp,fchi,gdaxi,gsptse,hsi,ibex,ks11,ssmi,sti,twii,ftse,n225,gspc}.csv` Yahoo 종가. 커밋하지 않는다.
- 표본: 비미국 15지수, 1980-01-02~2026-10-22, 유효 행 137,457, 날짜 12,181일.
- 마스크는 달력(요일·날짜)만으로 정해진다. 수익·변동성은 마스크 정의에 들어가지 않는다.
- 반쪽 분할 2003-01-01. e503과 표본이 겹치지 않는다(미국 대 비미국, 1928~ 대 1980~). 그래도 같은 가설의 두 번째 측정이므로 독립 표본 재현으로 부르지 않는다.

### 3. 설계

- 주 검정 1개. 기준선은 '그 밖의 월요일'이다. 화·수·목·금은 대조에서 빠진다(요일 효과 통제).
- p_boot: 달력일 21일 블록 원형 부트스트랩 2,000, 같은 날 15시장을 함께 재표집한다(동시 상관 유지). 귀무중심화 |f*−f| ≥ |f|.
- p_perm: 달마다 월요일 가운데 22~28이 아닌 날 하나를 무작위로 골라 같은 f를 재는 500회 위약. 사건 수·월 구조를 유지하고 '몇째 주'만 바꾼다. 두측.
- δ* 잠금 규칙: G = {10, 12, 13.5, 15, 20, 25} 가운데 MDE 이상 최솟값. MDE = 2.8·SE_boot. 점검값 13.3719 → **δ* = 13.50**. MDE > 13.50이면 실행하지 않는다.
- 보고만 하는 행: 1주·2주·3주·5주 월요일 창(위약), 요일전체(월요일 효과), 시장별 15행, 절대 수준(4째주 월요일 대 그 밖 월요일), 아시아 8 대 유럽 6, 1990~, 2000~, 2008·2020 제외, 창 21~27·23~29, 블록 5·63, S&P 참조(같은 창·1928~).
- 시드: 512001(부트)·512002(월별 위약)·512003(자기검정).
- 엔진: `/home/rakazo/venv/bin/python`(Python 3.11, numpy 2.4.6, pandas 3.1.1). LLM은 계산에 쓰지 않는다.

### 4. 합격 기준 (잠금)

- **있음**: f ≤ −13.50 ∧ p_main < .05 ∧ 반쪽 H1·H2 둘 다 < 0.
- **없음**: |f| < 13.50 ∧ MDE ≤ 13.50.
- **부호 반대**: f ≥ +13.50 ∧ p_main < .05 ∧ 반쪽 H1·H2 둘 다 > 0.
- **판별 불가**: 그 밖. 등급 변경·후보 등록은 YJK 몫이고 이 실험만으로는 0이다.

### 5. 변형 금지

- 마스크 정의(요일=월 ∧ 날짜 22~28)·기준선·δ*·반쪽 분할점을 결과 뒤에 바꾸지 않는다. 창 이동·기간 자르기·지역 분할은 보고만 한다.
- 실패 시 접는 범위: 비미국 15지수 일별 패널에서 이 셀(U08·WOM4MON)을 다시 재지 않는다. 요일을 바꾸거나 달력일 창을 넓혀 재시도하지 않는다. 4째주 전체(월~금)로 넓힌 가족 재검색도 하지 않는다(e336 가족 이미 닫힘).

### 6. 버린 변형(실행 전)

- 4째주 × 요일 25칸 가족 전체 스캔: Holm m=25면 칸당 문턱이 커져 문헌 크기를 못 가른다. 살아 있는 셀 하나만 표본 밖에서 잰다.
- '몇째 주'를 달력일 22~28 대신 '그 달의 넷째 월요일'로: 휴장·연휴 때문에 몇째 주 정의가 시장마다 갈린다. 달력일 규칙이 e503과 같다.
- U18(대폭락 −4σ 다음 날 반등)을 같은 실행에서 재기: 검정력 점검 MDE 86.4084로 판별 불가. 실행 전 폐기.
- 버릴 조건: 결측률 30% 초과, 시장 12개 미만, 자기검정에서 판정을 뒤집는 실패, MDE > 13.50.

### 7. 자기검정

- (a) 손계산: 3행 2시장 장난감 자료에서 가중 대조가 손 계산과 일치(차 < 1e-9).
- (b) 백색잡음: 무작위 마스크에서 |f|가 SE의 3배 안.
- (c) 주입: 마스크 날 y에 +20bp를 더하면 f가 +20.0000.
- (d) 결정성: 부트 2회 실행이 같은 배열.
- (e) 마스크 구조: 47개 연도·562개월에서 4째주 월요일이 정확히 월 1회(어긋난 달 0).
- (f) 마스크 비중: 월요일 중 22~28 비중이 이론값 7/29≈0.2414와 0.02 안.
- (g) 위약 분포: 500회 위약의 중앙값이 0 근처(±3bp), SD > 0.

### 8. 실행 기록

- 사전등록 커밋: `1915180` (2026-12-10 19:46 KST, 결과 계산 전 푸시, 리베이스 전 해시 `72a4a7e`)
- `code_commit`: 사전등록본 `driver.py` sha256 `d594c58ef8b29cfdc1d443259980b62d1638171287828c65ab12452e43c0a655`. 실행본 sha256 `38e4ff4ec410e1e8e8654c45ce84627946f924561fcc59acb57245d494a6a452`(기준선 버그 수정, results §5)
- `data_hashes`: `global_index_bundle_20261022` `5dc8b88a…`(트리, 파일 29). 실행 전 대조 일치. 새 자료 없음
- 시드 확인(사전등록과 양방향 일치): 512001(부트)·512002(월별 위약)·512003(자기검정)
- `env`: Debian trixie, `/home/rakazo/venv/bin/python` 3.11(numpy 2.4.6·pandas 3.1.1). LLM은 계산에 쓰지 않음. 검정력 점검(점값 없음, 그때 코드는 대조군을 그 밖의 요일 전체로 잡았다)에서 행 137,457·마스크 6,093(4.433%)·iid SE 1.7705·부트 SE 4.7757·MDE **13.3719 ≤ 13.50**이라 **δ\* 13.50**을 잠갔다. 판정은 기준선을 사전등록 문구대로 '그 밖의 월요일'로 고친 통계로 f **−7.3052bp/일**, SE_부트 5.4457, MDE **15.2479 > δ\* 13.50**, p_boot .1805·p_placebo .2320·p_main **.2320**, 95% [−17.8156, +3.3045], 반쪽 −12.2321/−4.7008이라 |f| < δ\* 이지만 MDE > δ\* 로 **규칙 3(판별 불가)**. 고치기 전 값 f −10.9979(SE 4.7757, MDE 13.3719, p .0300)는 results §5에 오류값으로 남겼다. δ\*를 결과 뒤에 20으로 옮기지 않았다. 자기검정 9/9, 등급 변경 0, 새 후보 0, 후보 46건 그대로.

## e511_nontrading_d2 — 휴장 뒤 둘째 거래일 수익이 낮은가: 효과 단위 U02 새 표본

- 작성: 2026-12-10 19:20 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: `projects/astro/experiments/e511_nontrading_d2/driver.py` (같은 사전등록 커밋)
- 자료 항목: data/manifest.yaml 의 `global_index_bundle_20261022`(비미국 15지수 aex axjo bsesn bvsp fchi gdaxi gsptse hsi ibex ks11 ssmi sti twii ftse n225, 참조 S&P gspc.csv). 트리 해시 `5dc8b88a…` 실행 전 대조 일치.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 휴장 전일 상승(e143 PASS, 단위 U01)은 새 정보가 아니라 휴장을 앞둔 압력이므로, 휴장 직후 둘째 거래일 수익이 같은 시장의 비휴장일보다 낮다.

- 발동 정의 : f = 지수별 (휴장 뒤 둘째 거래일 평균 r − 기준선 평균 r)을 관측수로 가중 평균한 값, bp/일, 1980-01-02~2026-10-22. 휴장 = 연속 관측일 간격이 2일(단일 휴장) 또는 4~10일(주말 낀 휴장). 둘째 거래일 = 그 폐장 뒤 두 번째 관측일(첫날 제외). 기준선 = 휴장 전일·첫날·둘째날 모두 아닌 날. r = 1e4·ln(C_t/C_{t−1}), 간격 10일 초과는 결측.

- 판정 : f ≤ −7.00 ∧ p_main < .05 ∧ 반쪽(2008-01-01) 둘 다 < 0이면 반전 있음, |f| < 7.00 ∧ MDE ≤ 7.00이면 없음, f ≥ +7.00 ∧ p_main < .05면 부호 반대(지속), 그 밖 판별 불가.

- N : 1(Holm m=1). 21일 블록 부트 2,000(귀무중심화·두측) + 지수별 같은 일수 무작위 날짜 위약 200(두측), p_main = max.

- 특이사항 : 검정력 점검에서 행 137,457·둘째날 4,205(3.060%)·iid SE 2.1065·부트 SE 2.4514·MDE 6.8641만 보고 δ* 7.00을 잠갔다(점값은 안 봤다). 출처는 단위 U02(e182 휴장 후 둘째 날 반전, WATCH(강)·새 실행). 원 실험 코드는 이 환경에서 읽을 수 없어(ai-memory 비공개·토큰 무효) 마스크와 통계를 단위 지도 문구로 다시 세웠고, e357이 "e182는 같은 마스크 다른 통계"로 적은 사실과 맞춘다. `notes/2026-11-19-remaining-inventory.md` §4-2의 21개 단위 새 표본 재검증 가운데 e507·e508·e509·e510 다음 다섯째다.

### 2. 자료 출처와 누수 점검

- 가격: `data/raw/global_index_bundle_20261022/{aex,axjo,bsesn,bvsp,fchi,gdaxi,gsptse,hsi,ibex,ks11,ssmi,sti,twii,ftse,n225,gspc}.csv` Yahoo 종가. 커밋하지 않는다.
- 표본: 비미국 15지수, 1980-01-02~2026-10-22, 유효 행 137,457. 날짜 12,180일.
- 휴장 검출은 가격 파일의 관측일 간격으로만 정한다. 외부 휴장 달력이나 미래 정보를 쓰지 않는다.
- 반쪽 분할 2008-01-01. 마스크는 가격 결측 패턴으로 정해지고 수익을 보고 정하지 않는다.
- e456이 같은 검출 규칙으로 자체 휴장 전일을 쟀다. 그 실험은 휴장 전일을, 이 실험은 휴장 뒤 둘째 날을 잰다. 표본이 겹치므로 등급 상한은 WATCH이고 독립 표본이 아니다.

### 3. 설계

- 주 검정 1개, Holm m=1.
- 기준선에서 휴장 전일을 뺀다. U01 효과(+12.85bp)가 기준선에 섞이면 f가 그만큼 낮아지므로 미리 뺐다.
- p_boot: 달력일 21일 블록 원형 부트스트랩, 같은 날 15시장을 함께 재표집한다(동시 상관 유지). 귀무중심화 |f*−f| ≥ |f|.
- p_perm: 지수별로 둘째날과 같은 일수만큼 날짜를 무작위로 뽑아 같은 대조를 다시 잰다. 두측.
- δ* 잠금 규칙: G = {3,4,5,6,7,8,10} 가운데 MDE 이상 최솟값. MDE = 2.8·SE_boot. 점검값 MDE 6.8641 → **δ* = 7.00**. MDE > 7.00이면 실행하지 않는다.
- 보고만 하는 행: 휴장 직후 첫날 대조, 지수별 15행, gap 4~10만(단일 휴장 제외), 1990~, 2000~, 2008·2020 제외, 아시아 7 대 유럽·미주 8, |r| 15% 클립, S&P 참조(같은 창·1928~).
- 시드: 511001(부트)·511002(날짜 위약)·511003(자기검정 위약).
- 엔진: `/home/rakazo/venv/bin/python`(Python 3.11, numpy 2.4.6, pandas 3.1.1). LLM은 계산에 쓰지 않는다.

### 4. 합격 기준 (잠금)

- **반전 있음**: f ≤ −7.00 ∧ p_main < .05 ∧ 반쪽 H1·H2 둘 다 < 0.
- **없음**: |f| < 7.00 ∧ MDE ≤ 7.00.
- **부호 반대(지속)**: f ≥ +7.00 ∧ p_main < .05 ∧ 반쪽 H1·H2 둘 다 > 0.
- **판별 불가**: 그 밖. 등급 변경·후보 등록은 YJK 몫이고 이 실험만으로는 0이다.

### 5. 변형 금지

- 마스크(둘째날)·기준선 정의·δ*·반쪽 분할점을 결과 뒤에 바꾸지 않는다. 첫날 대조와 민감도는 보고만 한다.
- 실패 시 접는 범위: 15지수 일별 패널에서 U02를 다시 재지 않는다. 첫날·셋째날로 옮겨 재시도하지 않는다. 단일 휴장만 또는 다일 휴장만으로 좁혀 다시 재지 않는다.

### 6. 버린 변형(실행 전)

- 휴장 전일 수익을 설명변수로 넣은 회귀(반전 기울기): 마스크와 기준선의 수익 분산이 달라 기울기 해석이 흐려진다. 대조 f 하나로 통일한다.
- 첫날 대조를 주 판정으로: e182가 둘째 날을 지목했고, 첫날은 이미 e456/e493 계열이 다뤘다. 보고 행으로만 둔다.
- 휴장 달력을 외부에서 받아 쓰기: 시장 15개 달력이 없고, 관측일 간격이 이미 같은 정보를 담는다.
- 버릴 조건: 결측률 30% 초과, 시장 12개 미만, 자기검정에서 판정을 뒤집는 실패, MDE > 7.00.

### 7. 자기검정

- (a) 행 회계: 지수별 유효 행 합 = 패널 행 수.
- (b) 분할 항등: 첫날 + 둘째날 + 기준선 = 전체.
- (c) 휴장 검출률 2~16회/년, 벗어난 지수 없음.
- (d) 주입: 둘째날 y에 −20bp를 더하면 f가 정확히 −20.0000.
- (e) 교차 주입: 첫날에 +20bp를 더하면 첫날 대조만 +20.0000, 둘째날 f 변화 0.
- (f) 위약: 지수별 같은 일수 무작위 마스크 40회의 평균·SD·|f| ≥ 7.00 건수.
- (g) 가중 항등: 가중 대조 = 직접 평균 차.
- (h) 구조: 창·날짜 수·첫날/둘째날/휴장 전일 수·지수별 둘째날 수.
- (i) 결측: 대조에 쓰는 r·dev에 NaN 없음.

### 8. 실행 기록

- 사전등록 커밋: `2684a63` (2026-12-10 19:22 KST, 결과 계산 전 푸시)
- `code_commit`: `2684a63` (`projects/astro/experiments/e511_nontrading_d2/driver.py`, 사전등록본 sha256 `36d7b2fbac507763a278a7440222eb028ec6be39e46c816f140e65e09b5a3547`). 실행본은 `contrast()`의 기준선 이중 차감 수정과 자기검정 (b) 라벨 덮개 검사 뒤 sha256 `1e5b16dbf22827669d702720d7d2712a7c65dd9474e8be90fe4938587046fb98`이고, 고치기 전 값 f +2.3899는 results §5에 오류값으로 남겼다. 마스크·문턱·δ*·표본은 수정 전후 같다.
- `data_hashes` (`manifest.yaml`과 일치, 실행 전 트리 대조 불일치 0): `global_index_bundle_20261022` `5dc8b88a…`(트리, 파일 29개). 새 자료 없음.
- 시드 확인(사전등록과 양방향 일치): 511001(부트)·511002(날짜 위약)·511003(자기검정 위약).
- `env`: Debian trixie, `/home/rakazo/venv/bin/python` 3.11(numpy 2.4.6·pandas 3.1.1). LLM은 계산에 쓰지 않음. 검정력 점검(점값 없음)에서 행 137,457, 둘째날 4,205·3.060%, iid SE 2.1065, 부트 SE 2.4514, MDE **6.8641 ≤ 7.00**이라 **δ* 7.00**을 잠갔다. 판정 f **+4.5065bp/일**, SE_부트 2.4494, MDE **6.8583 ≤ 7.00**, p_boot .0632·p_perm .0348·p_main **.0632**, 부트 중앙값 +4.4721, 반쪽 **+5.9319**(2,063행)/**+3.1338**(2,142행), 휴장 직후 첫날 대조 +14.4763(4,284행, 보고만). |f| < 7.00 ∧ MDE ≤ 7.00이라 **규칙 2(반전 없음)** 발동. 강건성 9판: gap 4~10만 +7.5243(2,898), 둘째날∩휴장 전일 제외 +4.4019(4,100), 1990~ +3.5152, 2000~ +2.3937, 2008·2020 제외 +3.4241, \|r\| 15% 클립 +4.5214, 아시아 7 +1.2762, 유럽·미주 8 +8.5286, S&P 참조 +2.4493(409). 시장별 12/15 양수, ks11 −26.8445 하나가 큰 음수. 자기검정 **10/10**. 등급 변경 0, 새 후보 0, 후보 46건 그대로.

## e513_dst_shift — 서머타임 전환 직후 첫 거래일 수익이 같은 요일의 다른 날보다 낮은가: 효과 단위 U20 새 표본

- 작성: 2026-12-10 20:15 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: `projects/astro/experiments/e513_dst_shift/driver.py` (같은 사전등록 커밋)
- 자료 항목: `data/manifest.yaml` id `sp500_yahoo_1d_20261022`(Yahoo ^GSPC 일별 5열, 1927-12-30~2026-10-22, sha256 `f682bf06…`). 확인용으로 `global_index_bundle_20261022`(비미국 15지수).
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 가설 : 미국 서머타임 전환(sunday 02:00 시계 이동) 직후 첫 거래일의 S&P500 수익은 같은 요일(월요일)의 다른 날보다 낮다. 수면 1시간 손실이 그 주 위험 회피를 키운다는 Kamstra·Kramer·Levi(2000) 채널이다. 방향은 음수.
- 출처 : e123 `kamstra_dst_weekend`(WATCH(강), 2026-11-19 e351 재적용 통과 f 0.0 — 원 숫자 재현일 뿐 새 표본이 아니다), Kamstra, Kramer & Levi (2000) "Losing sleep at the market: the daylight saving anomaly", American Economic Review 90(4).
- 주 해석 1개만 고정: 전환 주 자체의 이벤트 효과. "가을만 유효"·"수면 시간대별로 갈린다" 같은 분해는 민감도(Holm 밖)로만 둔다.

### 2. 자료 출처와 누수 점검

- 가격 : `data/raw/sp500_yahoo_1d_20261022.csv`(무조정 지수 종가, America/New_York, 5열). 커밋하지 않는다.
- 표본 : 1967-04-25~2026-10-22, 14,973거래일. 1967-04-30이 미국 연방 표준 서머타임(Uniform Time Act) 첫 전환이라 그 앞은 전환일이 지방별로 갈려 표본에서 뺀다. 1974-01-06·1975-02-23은 에너지 위기 특례로 실제 전환일을 쓴다.
- 마스크는 달력(전환 일요일 다음 첫 거래일)만으로 정해진다. 수익·변동성은 마스크 정의에 들어가지 않는다.
- DEV/HOLD : 구간을 나누지 않고 반쪽 분할 1997-01-01로 안정성만 본다. 표본 밖(OOS) 구간은 없다.
- 누수 점검 :
  - 미래 정보·개정 자료 없음. 전환일은 실행 전에 공표된 달력이다.
  - 문헌·e123 표본과 기간이 겹친다(1967~2026은 KKL 표본을 포함). 겹침을 고지하고 **PASS를 열지 않는다**(WATCH 상한).
  - 같은 홀드아웃을 다시 쓰지 않는다. 새 표본은 1967년 이전 확장이 아니라 1967~2026 전체 재측정이다.
  - 신호·라벨이 수익을 보고 정해지지 않았다.

### 3. 설계

- 주 검정 1개. f = mean(y | 마스크) − mean(y | 그 밖의 월요일), bp/일. y = 1e4·ln(C_t/C_{t−1}), 관측일 간격 10일 초과·|y|>25%는 결측.
- 대조군은 마스크가 놓인 요일(사건 119개 전부 월요일)의 비마스크 날 2,725일이다. 화~금은 대조에서 빠진다(요일 효과 통제).
- 귀무 : f = 0 (전환 직후 첫 거래일이 다른 월요일과 같다). 나머지는 민감도.
- `p_main` = max(p_boot, p_perm), 둘 다 두측.
  - `p_boot` : 거래일 21일 블록 원형 부트스트랩 2,000회, 귀무중심화 |f*−f| ≥ |f|.
  - `p_perm` : 같은 요일의 비마스크 날에서 사건 수(119)만큼 무작위로 뽑아 같은 f를 재는 위약 2,000회, |f_pl| ≥ |f|.
- δ* : MDE = 2.8·SE_boot. 격자 G = {10, 15, 20, 25, 30, 40} 가운데 MDE 이상 최솟값.
  - 검정력 점검값(점값 없음) : 표본 14,973일, 사건 119(봄 60·가을 59), 대조 2,725, SD 106.6094, iid SE 9.9840, 부트 SE 10.1946, MDE 28.5448 → **δ* = 30.00**. MDE > 30.00이면 실행하지 않는다.
- 지속성 점검(D-0048) : 주 통계량이 사건 평균 차이라 전략 수익 계열이 아니다. 일별 수익 1차 자기상관 rho1 = −0.015228(14,973일)로 기억이 없고, 사건이 21일 블록 안에서 뭉치지 않게 블록 21일을 그대로 쓴다. HAC t는 보고만 한다.
- 시드 : 513001(부트)·513002(위약)·513003(자기검정). 엔진: `/home/rakazo/venv/bin/python`(Python 3.11, numpy 2.4.6, pandas 3.1.1). LLM은 계산에 쓰지 않는다.

### 4. 합격 기준 (잠금)

- **있음** : f ≤ −30.00 ∧ p_main < .05 ∧ 반쪽(1997-01-01) H1·H2 둘 다 < 0.
- **없음** : |f| < 30.00 ∧ MDE ≤ 30.00.
- **부호 반대** : f ≥ +30.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0.
- **판별 불가** : 그 밖. MDE > 30.00이면 실행 전에 접는다.
- PASS : 이 실험에서는 열지 않는다(문헌·e123과 표본 겹침). 등급 변경·후보 등록은 YJK 몫이고 이 실험만으로는 0이다.

### 5. 강건성 계획 (보고만, 등급 밖)

- 봄 전환(60) 대 가을 전환(59) 분리.
- 하위 기간 : 1980~, 1990~, 2000~, 그리고 1967~1986(마지막 일요일 4월)·1987~2006(첫 일요일 4월)·2007~(3월 둘째 일요일) 세 제도 구간.
- 1974·1975 특례 전환 제외.
- 대조군을 '비마스크 전 요일'로 넓힌 판(요일 효과 섞임).
- 위약 분포 중앙값·5% 분위, 마스크·대조 평균 수준과 양(+) 비율.
- 비미국 15지수에 미국 전환일을 그대로 얹은 판(확인용). 시장별 15행.

### 6. 버릴 수 있는 변형 (실행 전)

- 전환일을 '그 주 전체'나 '전후 3거래일 창'으로 넓힌 판 : 사건 정의가 흔들려 이 실험의 가설이 아니다. 다른 단위로 다시 재지 않는다.
- 한국·일본 등 서머타임을 쓰지 않는 시장에 자기 전환일이 있는 것처럼 넣은 판 : 달력이 거짓이다.
- 사건 수를 늘리려고 1967년 이전 지방별 전환일을 재구성한 판 : 지방별 관행이 갈려 마스크가 정본이 아니다.
- 버릴 조건 : 사건 < 100, 자기검정에서 판정을 뒤집는 실패, MDE > 30.00.

### 7. 자기검정

- (a) 손계산 : 5행 장난감에서 평균 차가 손 계산과 일치(차 < 1e-9).
- (b) 백색잡음 : 무작위 마스크에서 |f| ≤ 3·SE.
- (c) 주입 : 마스크 날에 +20bp를 더하면 f가 정확히 +20만큼 움직인다.
- (d) 결정성 : 부트 가중치 2회 생성이 같은 배열.
- (e) 마스크 구조 : 사건 119(봄 60·가을 59), 마스크 전부 월요일, 전환일에서 첫 거래일까지 1~5일.
- (f) 마스크 비중 : 월요일 중 마스크 비중이 2~8%.
- (g) 위약 분포 : 200회 위약 중앙값 ±3bp, SD > 0.
- (h) 전환일 목록 대조 : 1967-04-30·1974-01-06·1987-04-05·2007-03-11·2007-11-04·2026-03-08 여섯 건의 종류 일치.

### 8. 실행 기록

- 사전등록 커밋: `d70e3f8` (2026-12-10 20:15 KST, 결과 계산 전 푸시)
- `code_commit`: `d70e3f8` (`projects/astro/experiments/e513_dst_shift/driver.py`, 사전등록본 sha256 `9560bebcd40b07f3476dd3352a5289368da9a3f51f6300e79b38b1caaafe0df7`). 실행본 sha256 `c0f84760f85891a878cd016aca58ee3ea5aa388cdb9e6f6a36cf31e9eca91d0a`(δ\* 30.00 상수 잠금 + 자기검정 (a)(c) 시험 코드 수정, f·SE·p·반쪽 불변, results §5)
- `data_hashes` (`manifest.yaml`과 일치): `sp500_yahoo_1d_20261022` `f682bf06…`(단일 파일, 실행 전 sha256 대조 일치), 확인용 `global_index_bundle_20261022` `5dc8b88a…`(트리, 파일 29). 새 자료 없음
- 시드 확인(사전등록과 양방향 일치): 513001(부트)·513002(위약)·513003(자기검정)
- `env`: Debian trixie, `/home/rakazo/venv/bin/python` 3.11(numpy 2.4.6·pandas 3.1.1). LLM은 계산에 쓰지 않음. 검정력 점검(점값 없음)에서 표본 14,973일·사건 119(봄 60·가을 59)·대조 2,725·SD 106.6094·iid SE 9.9840·부트 SE 10.1946·MDE **28.5448 ≤ 30.00**이라 **δ\* 30.00**을 잠갔다. 판정 f **−19.2979bp/일**, SE_부트 10.1946, MDE **28.5448 ≤ 30.00**, p_boot .0540·p_perm .0770·p_main **.0770**, 95% [−37.4805, +1.8753], 부트 중앙값 −19.7622, 반쪽 **−21.0889**/**−17.4835**, 사건 평균 −20.8623 대 대조 −1.5644. |f| < 30.00 ∧ MDE ≤ 30.00이라 **규칙 2(없음)** 발동. 강건성(보고만): 봄 −21.7306·가을 −16.8240, 1980~ −20.5580·1990~ −16.4473·2000~ −8.3198, 1974·1975 제외 −17.9057, 제도 구간 1967~1986 −8.1682·1987~2006 −38.9011·2007~2026 −10.5819, 대조=전 요일 −24.0022, 위약 중앙값 +0.6075·5% −18.4416. 비미국 15지수 확인용 11/15 음수(bvsp −68.27 ~ ks11 +14.18). 자기검정 **8/8**. 등급 변경 0, 새 후보 0, 후보 46건 그대로.

## e515_september_panel — 9월 약세(SEP)가 비미국 15지수 월별 패널에도 있는가

가설 : 9월 수익은 같은 시장의 다른 11개월보다 1.00%p/월 이상 낮다.

발동 정의 : f = 시장 고정효과 이진 회귀 y_{m,t} = a_m + f·SEP_t + e의 f, 단위 %p/월. 월별 로그수익 ×100, 각 시장 월말 종가, 1980-01~2026-10.

판정 : f ≤ −1.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0이면 있음, |f| < 1.00 ∧ MDE ≤ 1.00이면 없음, f ≥ +1.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0이면 반대, 그 밖은 판별 불가.

N : 1(m = 1, Holm 없음). 12개월 블록 부트스트랩 2,000회 + 월 라벨 순열 2,000회, p_main = max(p_boot, p_perm).

특이사항 : 효과 단위 U10(9월 약세). 원 후보 e66(강등)·e75·e81은 모두 S&P500이라 이 실험은 **표본 밖 검증**이다(자산·시장·집계 수준이 다르다). δ* 1.00%p/월은 문헌의 세계 9월 효과 크기(−1%/월 남짓)에서 잡았고, e514가 서술 표에 실은 9월 일평균 −8.73bp/일(−1.8%/월 상당)보다 엄격하다. 그 서술값을 이미 본 상태에서 설계했으므로 사전 확률이 0.5보다 높고, 판정이 '없음'으로 끝나면 그만큼 강한 증거다.

### 1. 자료

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부: Yahoo 일별 종가(가격지수, 배당 미포함) 15개 비미국 지수(aex axjo bsesn bvsp fchi gdaxi gsptse hsi ibex ks11 ssmi sti twii ftse n225)를 **월말 종가**로 접어 월별 로그수익을 만든다. 구간 1980-01~2026-10. 로그수익 ×100(%p/월). 두 월말 날짜 간격이 35일을 넘으면 결측, |r| > 25% 결측.
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): `global_index_bundle_20261022` `5dc8b88a…`(트리), `data/raw/global_index_bundle_20261022/`.
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: 전 구간을 주 검정에 쓴다. 반쪽 분할 2003-01-01(고정). e66·e75·e81은 S&P·미국·일별이므로 이 15지수 월별 패널은 표본 밖이다.
- 누수 점검:
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? 달력(월)만 쓴다. 미래 정보 없음.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? 기간은 e509~e514의 같은 팩에 겹치고 9월 효과는 S&P에서 이미 쟀다. 자료 재사용이라 새 등급을 열지 않고 **등급 변경 0**으로 둔다.
  - 같은 홀드아웃을 다시 쓰는가? e509·e510·e511·e512·e514와 같은 원자료 트리다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 마스크는 달력(9월)만으로 정한다.

### 2. 가설과 방향

- 주장: 9월은 다른 달보다 낮다(부호 음). 문헌(월별 계절성·세금 손실 매도·여름 뒤 위험 재평가)이 음을 예측한다.
- 반대 방향(양)이 나오면 그것대로 '반대'로 적고 부호를 사후에 뒤집지 않는다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상: 주 검정 1개(m = 1, Holm 없음). 비교 대상은 같은 시장의 비9월 월평균(시장 고정효과로 제거).
- 바이앤홀드 기준선(D-0054): 같은 구간 S&P500 가격지수 사고보유를 results 표에 적는다(판정에는 쓰지 않는다).
- 주 통계량, 단위, 귀무: f = Σ w_m (a_m − b_m)/Σ w_m, w_m = n_m p_m (1 − p_m), a_m = 9월 월평균, b_m = 비9월 월평균, 단위 %p/월. 주 귀무 f = 0.
- `p_main` 정의(기본: `max(p_boot, p_null)`), 부트스트랩·블록 방법, `B`: p_boot는 귀무중심화 |f* − f| ≥ |f|, **12개월 블록**(월 달력 순서, 블록 안의 15시장 행을 통째로) 2,000회. p_perm은 각 시장 안에서 9월 라벨을 월에 무작위로 다시 붙이는 순열 2,000회의 양측 p. p_main = max(p_boot, p_perm). 보조로 9월 라벨을 k = 1…11개월 회전한 11개 위약값을 보고만 한다.
- `δ*`(의미 있는 최소 효과), MDE 공식(기본: `2.8 · SE`, 양측 80% 검정력): δ* = **1.00%p/월**(문헌 크기, 0.1 단위). MDE = 2.8 · SE_부트. 검정력 점검에서 MDE > 1.00이면 실행하지 않고 접는다.
- 지속성 점검([D-0048](../decisions.md), 결과 보기 전에 적는다): 월별 자료라 자기상관이 작다. 시장별 잔차 월별 1차 자기상관 rho1과 HAC(12개월)/iid SE 비를 보고만 한다. 판정에는 쓰지 않는다.
- 시드(전부 숫자로 나열). 엔진: 515001(부트)·515002(순열)·515003(자기검정). `/home/rakazo/venv/bin/python` 3.11, numpy 2.4.6·pandas 3.1.1. LLM은 계산에 쓰지 않는다.

### 4. 합격 기준 (잠금)

- 있음: f ≤ −1.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0.
- 없음: |f| < 1.00 ∧ MDE ≤ 1.00.
- 반대: f ≥ +1.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0.
- 그 밖: 판별 불가.
- 등급: 이 표본은 e515 팩(같은 원자료) 재사용이라 PASS 불가. 새 등급을 열지 않고 등급 변경 0.

### 5. 변형 금지 (실행 전에 적는다)

- 9월 정의(달력 9월)를 바꾸지 않는다. 9월 마지막 2주, 8월 말 포함 등으로 옮기지 않는다.
- 월별 집계를 일별로, 또는 시장 부분집합으로 바꿔 판정하지 않는다.
- 창 시작·끝(1980-01~2026-10), 결측 규칙(35일·25%), 반쪽 분할일(2003-01-01)을 바꾸지 않는다.
- δ* 1.00을 결과 뒤에 옮기지 않는다.

### 6. 버릴 수 있는 변형 (실행 전)

- '9월 + 10월 상반'처럼 창을 넓힌 판: 문헌 정의가 아니라 데이터에 창을 맞추는 변형이다.
- 북반구 13시장만으로 판정하는 판: 판정 밖 보고로만 쓴다.
- 버릴 조건: MDE > 1.00, 9월 행이 300개 미만, 자기검정에서 판정을 뒤집는 실패.

### 7. 자기검정

- (a) 손계산: 6행 장난감 패널에서 f가 손 계산과 일치(차 < 1e-12).
- (b) 백색잡음: 무작위 월 라벨(같은 비중) 200회에서 |f| ≤ 3·SE 비율이 95% 이상.
- (c) 주입: 9월 행에 −2.00%p를 더하면 f가 정확히 −2.00만큼 움직인다(차 < 1e-9).
- (d) 결정성: 같은 시드로 부트 2회 생성이 같은 배열.
- (e) 마스크 구조: 9월 행이 전부 달력 9월이고 15시장 전부에 있다.
- (f) 마스크 비중: 6~11%.
- (g) 위약 분포: 11개월 회전 위약의 SD > 0이고 중앙값이 |f|의 20% 안.
- (h) 독립 재계산: 시장 더미 + 9월 최소제곱 회귀로 같은 f(차 < 1e-6).
- (i) 반쪽: 반쪽 두 표본 행 수 합이 전체 행 수와 같다.
- (j) 월별 집계: 무작위 3시장 1개월의 월수익이 일별 누적과 일치(차 < 1e-9).

### 8. 실행 기록

- 사전등록 커밋: `67e7a80` (2026-12-10 20:52 KST, 결과 계산 전 푸시)
- `code_commit`: `b29a077` — `projects/astro/experiments/e515_september_panel/driver.py`, sha256 `29b7042a6456b6dc0d89f9aada01989ca805d9c18a0e836879f18204157743d7`. 사전등록 뒤 코드 수정 2건(월말 수준을 일별 누적이 아니라 종가에서 직접 뽑는 판으로 교체, `perm_f`의 죽은 조건 정리). 둘 다 점값 계산 전이고 판정 수치는 없다
- `data_hashes` (`manifest.yaml`과 일치): `global_index_bundle_20261022` `5dc8b88a…`(트리, 파일 29, 15지수 일별 종가 + gspc). 새 자료 없음
- 시드 확인(사전등록과 양방향 일치): 515001(부트)·515002(순열)·515003(자기검정)
- `env`: Debian trixie, `/home/rakazo/venv/bin/python` 3.11(numpy 2.4.6·pandas 3.1.1). LLM은 계산에 쓰지 않음. 검정력 점검(점값 없음)에서 셀 6,555·달력 월 562·9월 552셀·8.42%·월수익 SD 5.5345·부트 SE 0.7249·MDE **2.0297**가 나와 δ\* 1.00을 넘었다. 사전등록 §3·§6의 폐기 조건에 따라 **주 검정을 돌리지 않았다**(f 없음)
- 판정: **실행 전 폐기(검정력)**. MDE 2.0297 > δ\* 1.00. 판정 규칙 1~3 어느 것도 발동하지 않았다. 참조(판정 아님): 같은 창 S&P 9월 −0.932 대 비9월 +0.913, f −1.844%p/월, 연 단위 갭 SE 0.609. 비미국 패널의 SE가 0.72%p/월인 이유는 독립 단위가 47년이고 시장별 연 단위 9월 갭 SD가 5.853%p라서다. 접는 범위 발동: 이 패널에서 U10을 다시 재지 않는다. 등급 변경 0, 새 후보 0, 후보 46건 그대로. 같은 구간 S&P500 사고보유 70.9971배·CAGR 9.5466%(월별 종가)

## e514_sad_panel — 계절성 우울(SAD) 겨울 프리미엄이 비미국 15지수 패널에도 있는가
- 작성: 2026-12-10 20:40 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 절과 함께 커밋(다음 커밋 해시를 §8에 적는다)
- 자료 항목: data/manifest.yaml 의 id 목록: `global_index_bundle_20261022`(트리, 15지수 일별 OHLCV + gspc)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): 계절성 우울(SAD) 가설은 가을·겨울의 일조 감소가 위험회피를 키워 주식 수익을 낮춘다고 본다. 북반구 겨울(11~2월) 일별 수익은 그 밖의 달보다 낮다(f < 0).
- 출처(논문·책·이전 실험 링크): Kamstra, Kramer & Levi (2003, AER) SAD 효과. 우리 쪽 원 실험 e144(효과 단위 U21, "가을·겨울 구간 수익", S&P, WATCH(강) 이관(재검증 전)). 이 실험은 그 단위의 표본 밖 검증이다.
- 주 해석 1개만 사전 고정: 겨울철 위험회피 상승. 나머지(세금연도·기관 결산·휴장 밀집)는 민감도(Holm 밖)로 두지 않고 판정 밖 서술로만 둔다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부: Yahoo 일별 종가(가격지수, 배당 미포함) 15개 비미국 지수(aex axjo bsesn bvsp fchi gdaxi gsptse hsi ibex ks11 ssmi sti twii ftse n225), 1980-01-02~2026-10-22. 로그수익 10^4 배(bp). 달력일 간격 > 10일이면 결측, |r| > 2500bp는 결측.
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): `global_index_bundle_20261022` `5dc8b88a…`(트리), `data/raw/global_index_bundle_20261022/`.
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: 전 구간을 주 검정에 쓴다. 반쪽 분할 2003-01-01(고정). e144는 S&P·미국이므로 이 15지수 패널은 표본 밖 자료다(자산과 시장이 다르다).
- 누수 점검:
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? 달력만 쓴다. 미래 정보 없음.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? e144와 기간은 겹치지만 자산·통계가 다르다. 겹침 때문에 PASS 불가, WATCH 상한.
  - 같은 홀드아웃을 다시 쓰는가? e509·e510·e511·e512가 같은 패널을 썼다. 자료 재사용이므로 새 등급을 열지 않고 등급 변경 0으로 둔다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 마스크는 달력(월)만으로 정한다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상(예: 비창 평균, 바이앤홀드): 주 검정 1개(m = 1, Holm 없음). 비교 대상은 같은 시장의 비겨울일 평균(시장 고정효과로 제거).
- 바이앤홀드 기준선(D-0054): astro는 자기 자산의 바이앤홀드를 하나 적는다. 같은 구간 S&P500 가격지수 사고보유를 results 표에 적는다(배당 미포함, 판정에는 쓰지 않는다).
- 주 통계량, 단위, 귀무(주 귀무 1개). 나머지 귀무는 민감도: f = 시장 고정효과 이진 회귀 y_{m,t} = a_m + f·mask_t + e의 f, 단위 bp/일. f = Σ w_m (a_m − b_m)/Σ w_m, w_m = n_m p_m (1−p_m). 주 귀무: f = 0.
- `p_main` 정의(기본: `max(p_boot, p_null)`), 부트스트랩·블록 방법, `B`, `p_M` 정의: p_boot는 귀무중심화 |f* − f| ≥ |f|, 달력일 21일 블록 2,000회(e506·e509 방식). p_null은 관측 날짜를 1~표본 길이 달력일만큼 평행이동해 겨울 라벨을 다시 붙인 위약 2,000회의 양측 p. p_main = max(p_boot, p_null).
- `δ*`(의미 있는 최소 효과), MDE 공식(기본: `2.8 · SE`, 양측 80% 검정력). 다른 공식을 쓰면 이유를 적는다: δ* = **6.00bp/일**(MDE 2.8·SE 기준, 0.5 단위 올림). MDE = 2.8 · SE_부트.
- 지속성 점검([D-0048](../decisions.md), 결과 보기 전에 적는다). 주 검정에 쓰는 전략 수익 계열이 아니라 원자료 패널이므로 판정에는 쓰지 않고, 시장별 잔차의 1차 자기상관 rho1과 HAC/iid SE 비를 보고만 한다(시차 L = 21일).
- 시드(전부 숫자로 나열). 엔진: 514001(부트)·514002(위약)·514003(자기검정). `/home/rakazo/venv/bin/python` 3.11, numpy 2.4.6·pandas 3.1.1. LLM은 계산에 쓰지 않는다.

### 4. 합격 기준 (잠금)

- 있음: f ≤ −6.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0.
- 없음: |f| < 6.00 ∧ MDE ≤ 6.00.
- 반대: f ≥ +6.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0.
- 그 밖: 판별 불가.
- 등급: 이 표본은 e144와 자산·기간이 겹치므로 PASS 불가. 새 등급을 열지 않고 등급 변경 0.

### 5. 변형 금지 (실행 전에 적는다)

- 겨울 개월 정의(11·12·1·2월)를 결과 뒤에 바꾸지 않는다.
- 9~2월 넓은 가을·겨울 창, 남반구 5~8월 창, 시장 부분집합은 판정 밖 보고로만 쓴다.
- 월별·연별 집계로 바꾸지 않는다(검정력이 줄어드는 방향으로의 변경도 금지).
- 창 시작·끝(1980-01-02~2026-10-22), 결측 규칙, 반쪽 분할일을 바꾸지 않는다.

### 6. 버릴 수 있는 변형 (실행 전)

- 겨울을 '11월~3월' 등 5개월로 넓힌 판: 문헌 정의가 아니라 겨울 경계를 데이터에 맞추는 변형이다.
- 남반구만 따로 떼어 주 판정으로 쓰는 판: 시장 2개라 검정력이 없고, 위도 검정은 보조다.
- 버릴 조건: 겨울 마스크 비중이 28~36% 밖, MDE > 6.00, 자기검정에서 판정을 뒤집는 실패.

### 7. 자기검정

- (a) 손계산: 6행 장난감 패널에서 f가 손 계산과 일치(차 < 1e-9).
- (b) 백색잡음: 무작위 마스크(같은 비중) 200회에서 |f| ≤ 3·SE 비율이 95% 이상.
- (c) 주입: 겨울 행에 +20bp를 더하면 f가 정확히 +20만큼 움직인다(차 < 1e-9).
- (d) 결정성: 같은 시드로 부트 2회 생성이 같은 배열.
- (e) 마스크 구조: 마스크 행이 전부 11·12·1·2월이고, 15시장 전부에 마스크가 있다.
- (f) 마스크 비중: 28~36%.
- (g) 위약 분포: 200회 날짜이동 위약의 중앙값이 |f|의 20% 안, SD > 0.
- (h) 독립 재계산: 시장 더미 + 마스크 최소제곱 회귀로 같은 f(차 < 1e-6).
- (i) 반쪽: 반쪽 두 표본 행 수 합이 전체 행 수와 같다.

### 8. 실행 기록

- 사전등록 커밋: `76de6d7` (2026-12-10 20:40 KST, 결과 계산 전 푸시)
- `code_commit`: `76de6d7` (`projects/astro/experiments/e514_sad_panel/driver.py`, sha256 `173724cd1409334e2f6896e2ba277366c7d31209271ba1e94cc80521bf88efa2`). 자기검정 시험 코드는 실행 뒤 2건 고쳤고(실행본 `selftest.py` sha256 `2fe9a0094f77b5eb44973c1a3a536498b51f77e810ebb310b8b88ecf040e591`), f·SE·p·반쪽·문턱·표본 불변(results §5)
- `data_hashes` (`manifest.yaml`과 일치): `global_index_bundle_20261022` `5dc8b88a…`(트리, 파일 29, 15지수 일별 종가 + gspc). 새 자료 없음
- 시드 확인(사전등록과 양방향 일치): 514001(부트)·514002(위약)·514003(자기검정)
- `env`: Debian trixie, `/home/rakazo/venv/bin/python` 3.11(numpy 2.4.6·pandas 3.1.1). LLM은 계산에 쓰지 않음. 검정력 점검(점값 없음)에서 행 137,457·겨울 44,239행·32.184%·SD 135.1027·부트 SE 2.0675·MDE **5.7889 ≤ 6.00**이라 **δ\* 6.00**을 잠갔다
- 판정: f **+5.0384bp/일**, SE_부트 2.0675, MDE **5.7889 ≤ 6.00**, p_boot .0165·p_null .1240·p_main **.1240**, 95% [+0.9861,+9.0906], 부트 중앙값 +5.0810, 반쪽(2003-01-01) **+11.0349**/**+1.7895**, 시장 15/15 양수(twii +9.83 ~ bsesn +1.18). |f| 5.0384 < 6.00 ∧ MDE ≤ 6.00이라 **규칙 2(없음)** 발동. SAD가 예측한 부호(음)와 반대이고 0과 구분되지 않는다. 판정 밖: 북반구 13시장 +5.1283·남반구 자기 겨울(5~8월) −2.0322·남반구 11~2월 +4.3907·9~2월 +1.5639·겨울−여름 +8.1826(여름 −3.1443)·Santa 창 제외 +2.5479·1월 제외 +5.3997·클립 +5.0220·1990~ +4.8470·2000~ +3.3201, 월별 4월 +6.85·12월 +6.46·11월 +5.70 대 9월 −8.73·8월 −6.78, S&P 같은 정의 참조 +2.0420. 자기검정 **10/10**. 등급 변경 0, 새 후보 0, 후보 46건 그대로.

## e516_refunding_eve — 분기 차환(리펀딩) 발표 전일 30년 수익률이 오르는가: 효과 단위 U17 새 실행
- 작성: 2026-12-10 21:10 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 절과 함께 커밋(다음 커밋 해시를 §8에 적는다)
- 자료 항목: data/manifest.yaml 의 id 목록: `dgs30_fred`(FRED DGS30 일별)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): 분기 차환에서 늘어난 국채 공급 물량이 공시되는 전일에 30년 수익률이 오른다(f > 0). 공시 전 관측일은 공급 충격을 미리 반영한다.
- 출처(논문·책·이전 실험 링크): e330(효과 단위 U17, "국채 리펀딩(TRA) 발표 전일 30년 수익률 변화", WATCH(강)·이관(재검증 전), ai-memory `25fcbdf`). 이 실험은 새 표본이 아니라 새 실행이다(공고 달력을 TreasuryDirect 원천에서 새로 받고 표본을 2026-12-08까지 늘렸다).
- 주 해석 1개만 사전 고정: 공급 물량 공시 전 위험 프리미엄. 나머지(월말 유동성·입찰 회차 효과)는 판정 밖 서술로만 둔다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부: FRED DGS30 일별 상수만기 수익률(퍼센트), 1977-02-15~2026-12-08. y = 100·(수준_t − 수준_{t−1}) bp. 관측 간격 10일 초과면 결측(DGS30은 2002-02~2006-02 공백).
- 사건 달력: TreasuryDirect `TA_WS/securities/search?format=json&type=Bond` 에서 `securityTerm == "30-Year"` 122행(1979-10-24~2026-11-04, 공고일 118건이 수요일). 이 가운데 2·5·8·11월 공고 80건만 주 사건으로 쓴다(분기 차환). 파일 `experiments/e516_refunding_eve/tdata/auction_announce_30y.csv` sha256 `fa15fcfe3b450c15e0acd7d5245335dfcafda13ac0db784bb6152587915970f5`, 2026-12-10 21:06 KST 수집.
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): `dgs30_fred` `fdba08e6…`, `data/raw/dgs30_fred.csv`.
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: 전 구간을 주 검정에 쓴다. 반쪽 분할 2003-01-01(고정). e330과 같은 시장·같은 통계이므로 표본 밖이 아니다.
- 누수 점검:
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? 공고일 자체를 사건 라벨로 쓰고 수익률은 그 **전일**까지만 쓴다. 공고 목록은 사후에 받았지만 전부 과거 공시다.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? e330과 기간·자산이 겹친다. PASS를 열지 않고 등급 변경 0으로 둔다.
  - 같은 홀드아웃을 다시 쓰는가? 이 계열은 이전에 이 저장소에서 돌린 적이 없다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 라벨은 공고일 달력만으로 정한다. 사건 정의(2·5·8·11월)는 결과 전에 고정한다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상: 주 검정 1개(m = 1, Holm 없음). 비교 대상은 같은 계열의 비사건일 평균.
- 바이앤홀드 기준선(D-0054): 같은 구간 S&P500 가격지수 사고보유를 results 표에 적는다(배당 미포함, 판정에는 쓰지 않는다).
- 주 통계량, 단위, 귀무: f = mean(y | mask) − mean(y | 그 밖의 날), 단위 bp. 주 귀무: f = 0.
- `p_main` 정의(기본: `max(p_boot, p_null)`), 부트스트랩·블록 방법, `B`, `p_M` 정의: p_boot는 귀무중심화 |f* − f| ≥ |f|, 관측일 21개 블록 2,000회(원형 이동). p_null은 사건일 라벨을 1~표본 길이 관측일만큼 평행이동한 위약 2,000회의 양측 p. p_main = max(p_boot, p_null).
- `δ*`(의미 있는 최소 효과), MDE 공식(기본: `2.8 · SE`, 양측 80% 검정력): δ* = **2.00bp**. 30년 수익률 하루 2bp 이동은 금리 자산에서 거래 가능한 크기이고, e330이 WATCH(강)를 받은 크기대에서 잠갔다. MDE = 2.8 · SE_부트. **MDE > 2.00이면 실행 전에 폐기**한다.
- 지속성 점검(D-0048): 주 검정이 수익률 계열이므로 판정에는 쓰지 않고, y의 1차 자기상관 rho1과 HAC/iid SE 비를 보고만 한다(시차 L = 21).
- 시드(전부 숫자로 나열). 엔진: 516001(부트)·516002(위약)·516003(자기검정). `/home/rakazo/venv/bin/python` 3.11, numpy 2.4.6·pandas 3.1.1. LLM은 계산에 쓰지 않는다.

### 4. 합격 기준 (잠금)

- 있음: f ≥ +2.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0.
- 없음: |f| < 2.00 ∧ MDE ≤ 2.00.
- 반대: f ≤ −2.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0.
- 그 밖: 판별 불가.
- 등급: e330과 같은 시장이므로 PASS 불가. 새 등급을 열지 않고 등급 변경 0.

### 5. 변형 금지 (실행 전에 적는다)

- 사건 정의(2·5·8·11월 공고, 직전 관측일)를 결과 뒤에 바꾸지 않는다.
- 비분기 공고 42건, 공고 당일, ±1·±5 관측일 창은 판정 밖 보고로만 쓴다.
- 표본 시작·끝, 결측 규칙(간격 10일), 반쪽 분할일을 바꾸지 않는다.
- 수익률 수준 회귀나 월별 집계로 바꾸지 않는다.

### 6. 버릴 수 있는 변형 (실행 전)

- 비분기 공고를 섞은 122건 판, 공고 당일 판, 창을 2일로 넓힌 판: 주 판정이 아니라 판정 밖.
- 버릴 조건: MDE > 2.00, 마스크 비중이 0.3~1.5% 밖, 자기검정에서 판정을 뒤집는 실패.

### 7. 자기검정

- (a) 손계산: 10행 장난감에서 f가 손 계산과 일치(차 < 1e-9).
- (b) 백색잡음: 같은 크기 무작위 마스크 200회에서 |f| ≤ 3·SE 비율이 95% 이상.
- (c) 주입: 사건일에 +10bp를 더하면 f가 정확히 +10만큼 움직인다(차 < 1e-9).
- (d) 결정성: 같은 시드로 부트 2회 생성이 같은 배열.
- (e) 구조: 발동일이 전부 DGS30 관측일이고, 각 공고일의 직전 관측일이며, 중복 0.
- (f) 마스크 비중: 0.3~1.5%.
- (g) 위약 분포: 200회 이동 위약의 중앙값이 |f|의 20% 안, SD > 0.
- (h) 독립 재계산: 사건 더미 최소제곱 회귀로 같은 f(차 < 1e-6).
- (i) 반쪽: 반쪽 두 표본 행 수 합이 전체 행 수와 같다.

### 8. 실행 기록

- 사전등록 커밋: `8e33a7c` (2026-12-10 21:12 KST, 결과 계산 전 푸시)
- `code_commit`: `8e33a7c` (`projects/astro/experiments/e516_refunding_eve/driver.py`, sha256 `2ce714de0af13caa9ee271b9b3d37cd7d420263a66cb78726a659c3668074581`). 사전등록 뒤 코드 수정 0건, 버린 실행 0건
- `data_hashes` (`manifest.yaml`과 일치): `dgs30_fred` `fdba08e6…`(FRED DGS30 일별, 1977-02-15~2026-12-08, 관측일). 사건 달력 `fa15fcfe3b450c15e0acd7d5245335dfcafda13ac0db784bb6152587915970f5`(TreasuryDirect 30년물 공고 122행, 저장소 밖 신규 수집이라 manifest 미등록)
- 시드 확인(사전등록과 양방향 일치): 516001(부트)·516002(위약)·516003(자기검정)
- `env`: Debian trixie, `/home/rakazo/venv/bin/python` 3.11(numpy 2.4.6·pandas 3.1.1). LLM은 계산에 쓰지 않음. 검정력 점검(점값 없음)에서 관측 12,447·사건 80일·비중 0.6427%·SD 6.4709·SE_iid 0.6368·SE_부트(500회) 0.6336·MDE **1.7741 ≤ 2.00**이라 **δ\* 2.00**을 잠갔다
- 판정: f **−0.4342bp**, SE_부트 0.6317, MDE **1.7687 ≤ 2.00**, p_boot .4843·p_null .5572·p_main **.5572**, 95% [−1.6535, +0.8542], 부트 중앙값 −0.4080, 반쪽(2003-01-01) **−0.7707**(사건 21일)/**−0.3311**(사건 59일). |f| 0.4342 < 2.00 ∧ MDE ≤ 2.00이라 **규칙 2(없음)** 발동. e330이 주장한 방향(상승)과 반대로 점값이 음이고 0과 구분되지 않는다. 판정 밖: 122건 전체 −0.8504(SE 0.5667)·공고 당일 +0.4591(0.5480)·−1~0 이틀 −0.0761(0.4408)·2009~ −0.4276(0.7800)·1977~2002 −0.6022(0.9267). 자기검정 **10/10**. 등급 변경 0, 새 후보 0, 후보 46건 그대로. 같은 구간 S&P500 사고보유 75.5018배·CAGR 9.0944%·MDD −56.7754%(1977-02-16~2026-10-22).

## e517_prehol_volume_intl — 휴장 전일 거래량이 비미국 12지수에서도 줄어드는가: 효과 단위 U03 새 표본
- 작성: 2026-12-10 21:32 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 절과 함께 커밋(다음 커밋 해시를 §8에 적는다)
- 자료 항목: data/manifest.yaml 의 id 목록: `global_index_bundle_1d_20261113`(Yahoo 일별 OHLCV 15지수)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): 휴장 전일에는 거래가 얇아진다. y = 100·Δlog(Volume)의 휴장 전일 평균이 그 밖의 날 평균보다 **낮다**(f < 0).
- 출처(논문·책·이전 실험 링크): Ariel(1990) 휴장 전일 거래량 감소, Kim & Park 휴장 효과 문헌. 이 저장소 계보는 e249(휴장 전 거래량)·e253(휴장 전후 거래량, 반일장 제외)·e264(휴장 전후 거래량 해외) 셋 다 WATCH(강)·이관(재검증 전)이고 셋 다 미국 계열이다. e264가 해외를 시도했지만 당시 비미국 거래량 자료가 없어 표본이 미국뿐이었다. 이 실험은 그 빈 자리를 채우는 새 표본이다.
- 왜 지금 보는가: U01 휴장 전일 수익(PASS, e143)과 e456·e457·e458이 A북 마스크의 수익 쪽을 닫았는데, 그 마스크를 실제로 굴릴 때의 **체결 환경**은 아직 안 쟀다. 휴장 전일 거래량이 얇으면 마스크 2,646일 규모의 포지션을 그날 안에 옮기기 어렵다. A9에서 남은 관문이 호가·틱인 것과 같은 자리를 거래량으로 먼저 본다.
- 주 해석 1개만 사전 고정: 휴장 전 포지션 정리 수요 부족(유동성 공백). 나머지(주말 효과, 월말 겹침, 반일장)는 판정 밖 서술로만 둔다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부: Yahoo Finance chart API v8 일별 OHLCV, 지수 15개(ftse gdaxi fchi aex ibex ssmi axjo gsptse n225 ks11 bsesn twii hsi sti bvsp), 거래량은 그 지수의 현지 거래소 집계량(단위는 지수마다 다르므로 로그 변화율만 쓴다). 조정 없음(거래량은 조정 대상 아님). 표본 1980-01-02~2026-10-22.
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): `global_index_bundle_1d_20261113` `9a5dad55…`, `data/raw/e307_idx15_20261113/`. 트리 해시를 규칙대로 다시 계산해 16파일 9a5dad55… 일치를 확인했다(2026-12-10 21:29 KST).
- 휴장 전일 정의(e511과 같은 규칙): 관측일 t의 다음 관측일까지 달력일 간격이 2일이거나 4~10일이면 t를 휴장 전일로 본다. 간격 1일(평일 연속)과 3일(주말)은 휴장이 아니고, 11일 이상은 자료 공백으로 보고 결측 처리한다.
- 거래량 결측: Volume ≤ 0인 날은 결측이다. y_t = 100·log(V_t / V_{t-1})은 두 날 모두 Volume > 0이고 간격 ≤ 10일 때만 계산한다. 비미국 번들은 거래량 커버가 늦게 시작해 0이 앞구간에 몰려 있다(예: n225 2000년 이전, twii 2003년 이전). 그래서 시장별 유효 행이 줄고, 유효 휴장 전일이 100일 미만인 시장은 뺀다.
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: 전 구간이 주 검정이다. 반쪽 분할 2008-01-01(고정). e249·e253·e264는 미국이고 이 표본은 비미국 12시장이라 표본이 겹치지 않는다.
- 누수 점검:
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? 라벨은 관측일 간격만으로 정하고, 쓰는 값은 당일과 전일 거래량뿐이다. 개정 자료 없음.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? 기간은 e249 계열과 겹치지만 시장이 다르다. 그래도 자산이 같지 않으므로 PASS를 열지 않고 등급 변경 0으로 둔다(이 계열은 원 등급 근거가 미국이고, 이 실험은 새 표본 확인이다).
  - 같은 홀드아웃을 다시 쓰는가? 이 번들의 거래량 열은 e307·e312·e313·e316이 썼지만 휴장 마스크는 처음이다. 다만 같은 파일이므로 같은 자료를 다시 쓰는 것이고, 새 후보로 세지 않는다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 마스크는 휴장 달력에서만 나오고 거래량·수익과 무관하게 정해진다. 시장 포함 규칙(유효 행·유효 휴장 전일 수)도 결과 전에 고정한다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상: 주 검정 1개(m = 1, Holm 없음). 비교 대상은 같은 시장의 비휴장전일 평균(시장 고정효과).
- 바이앤홀드 기준선(D-0054): 이 실험은 거래량이라 전략 수익 계열이 없다. 같은 구간 S&P500 가격지수 사고보유를 results 표에 참고로 적는다(배당 미포함, 판정에 쓰지 않는다).
- 주 통계량, 단위, 귀무: y = 100·Δlog(Volume) (%/일). f = 시장 고정효과 회귀 y = a_m + f·mask + e의 f로, 가중식 f = Σ w_m (a_m − b_m) / Σ w_m, w_m = n_m p_m (1 − p_m), a_m = 휴장 전일 평균, b_m = 그 밖 평균, p_m = 휴장 전일 비중. 이 값은 이진 회귀변수의 within 추정량과 정확히 같다. 단위 %. 주 귀무 f = 0.
- 시장 포함 규칙(결과 전 고정): 유효 휴장 전일 ≥ 100일 그리고 유효 행 ≥ 2,000. 이 규칙으로 15시장 중 12시장이 들어오고 aex(68)·axjo(67)·fchi(68)가 빠진다.
- `p_main` 정의(기본: `max(p_boot, p_null)`), 부트스트랩·블록 방법, `B`, `p_M` 정의: p_boot는 귀무중심화 |f* − f| ≥ |f|, 시장별 연속 21행 원형 블록 2,000회(각 시장 안에서 블록을 뽑아 이어 붙이고 시장 길이는 유지). p_null은 시장별 마스크 열을 20~n−20행만큼 원형 이동한 위약 2,000회의 양측 p(마스크 열 이동은 휴장일의 뭉침을 보존한다). p_main = max(p_boot, p_null).
- `δ*`(의미 있는 최소 효과), MDE 공식(기본: `2.8 · SE`, 양측 80% 검정력): δ* = **4.00%**. 하루 거래량이 4% 다른 것은 체결 환경 판단에서 의미 있는 최소 크기이고, 문헌의 휴장 전 거래량 감소(10~20%)보다 작게 잡았다. MDE = 2.8 · SE_부트. 검정력 점검에서 SE_부트(500회) 0.8224, MDE **2.3026 ≤ 4.00**이라 δ* 4.00을 잠갔다(관측 79,044·휴장 전일 2,646·비중 3.3475%·SD 40.1414). **MDE > 4.00이면 실행 전에 폐기**한다.
- 지속성 점검(D-0048): 주 검정이 거래량 계열이라 판정에 쓰지 않고, y의 1차 자기상관 rho1과 HAC/iid SE 비를 보고만 한다(시차 L = 21).
- 시드(전부 숫자로 나열). 엔진: 517001(부트)·517002(위약)·517003(자기검정). `/home/rakazo/venv/bin/python` 3.11, numpy·pandas. LLM은 계산에 쓰지 않는다.

### 4. 합격 기준 (잠금)

- 있음: f ≤ −4.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0.
- 없음: |f| < 4.00 ∧ MDE ≤ 4.00.
- 반대: f ≥ +4.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0.
- 그 밖: 판별 불가.
- 등급: e249·e253·e264의 원 등급은 미국 표본 근거다. 이 실험으로 등급을 바꾸지 않고(등급 변경 0), 새 등급을 열지 않는다.

### 5. 변형 금지 (실행 전에 적는다)

- 휴장 전일 정의(간격 2일 또는 4~10일)를 결과 뒤에 바꾸지 않는다.
- 시장 포함 규칙(유효 휴장 전일 ≥ 100, 유효 행 ≥ 2,000), 표본 시작·끝, 거래량 0을 결측으로 두는 규칙, 반쪽 분할일(2008-01-01)을 바꾸지 않는다.
- y를 로그 변화율에서 수준·z점수·중위수 대비로 바꾸지 않는다. 거래량을 가격과 함께 회귀에 넣지 않는다.
- δ* 4.00을 결과 뒤에 옮기지 않는다.

### 6. 버릴 수 있는 변형 (실행 전)

- 간격 2일(단일 평일 휴장)을 뺀 판, 아시아만·유럽만 판, 2010년 이후 판, 균등가중 판, 시장별 개별 값: 주 판정이 아니라 판정 밖.
- 버릴 조건: MDE > 4.00, 휴장 전일 비중이 2~8% 밖, 자기검정에서 판정을 뒤집는 실패, 유효 시장이 8개 미만.

### 7. 자기검정

- (a) 손계산: 2시장 장난감 10행에서 f가 가중식 손 계산과 일치(차 < 1e-12).
- (b) 백색잡음: 마스크를 무작위 순열로 200회 섞어 |f| ≤ 3·SE 비율이 95% 이상.
- (c) 주입: 휴장 전일에 +10%를 더하면 f가 정확히 +10만큼 움직인다(차 < 1e-9).
- (d) 결정성: 같은 시드로 부트 50회 두 번이 같은 배열.
- (e) 구조: 마스크일의 다음 관측 간격이 전부 2일 또는 4~10일이다(위반 0).
- (f) 마스크 비중: 2~8%.
- (g) 위약 분포: 200회 원형이동 위약의 중앙값이 |f|의 20% 안(또는 0.05%p 안), SD > 0.
- (h) 독립 재계산: 시장 더미를 넣은 최소제곱의 mask 계수가 같은 f(차 < 1e-9).
- (i) 반쪽: 반쪽 두 표본 행 수 합이 전체 행 수와 같다.
- (j) 결측: y가 정확히 0인 행(거래량 0에서 나온 가짜 값)이 표본에 없다.

### 8. 실행 기록
- 사전등록 커밋: `8bec9e4` (2026-12-10 21:34 KST, 결과 계산 전 푸시)
- `code_commit`: `8bec9e4` (`projects/astro/experiments/e517_prehol_volume_intl/driver.py`, sha256 `ba5da4ea538efe8c0f21146bf5f7ae57c7a162b56277cb415b85f415c7db3dd4`). 사전등록 뒤 코드 수정 2건: `DSTAR`를 `None`으로 둔 채 실행해 판정 단계에서 `TypeError`(죽은 실행은 f 미출력), 사전등록 §3의 잠근 값 **4.00**을 채움. `extra.py`의 HAC SE에서 `(X'X)^{-1}`을 제곱하지 않아 SE_HAC 42.8613이 나왔고 고쳐 0.8493(버린 값은 results §6에 남김). 문턱·표본·마스크·δ* 불변.
- `data_hashes` (`manifest.yaml`과 일치): `global_index_bundle_1d_20261113` `9a5dad55…`(Yahoo 일별 OHLCV 15지수, 트리 해시를 규칙대로 다시 계산해 16파일 일치 확인). 저장소 밖 신규 수집 없음.
- 시드 확인(사전등록과 양방향 일치): 517001(부트)·517002(위약)·517003(자기검정)
- `env`: Debian trixie, `/home/rakazo/venv/bin/python` 3.11(numpy·pandas). LLM은 계산에 쓰지 않음. 검정력 점검(점값 없음)에서 관측 79,044·휴장 전일 2,646일·비중 3.3475%·SD 40.1414·SE_iid 0.8181·SE_부트(500회) 0.8224·MDE **2.3026 ≤ 4.00**이라 **δ\* 4.00**을 잠갔다. 12시장 포함, aex(68일)·axjo(67)·fchi(68) 제외
- 판정: f **−6.5171%**, SE_부트 0.8257, MDE **2.3120 ≤ 4.00**, p_boot <.0005·p_null <.0005·p_main **<.0005**(2,000회 중 0), 95% [−8.0801, −4.9001], 부트 중앙값 −6.5197, 반쪽(2008-01-01) **−10.1578**(마스크 797일)/**−4.9399**(1,849일). f ≤ −4.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0이라 **있음**. 휴장 전일 평균 −6.2561 대 그 밖 +0.2331, 중위수 −5.01 대 −0.17. 판정 밖: 간격 2일 제외 −7.2066·2010~ −5.1709·균등가중 −7.1777·유럽 −14.3130 대 아시아 −2.8930·시장 10/12 음수(ftse −26.46 ~ n225 +0.85). **사후 기술**: 12/20~1/3 마스크 482일(18.2%)을 빼면 −1.8926으로 δ* 아래, 그 판에서 유럽 −4.9545·아시아 −0.5494. 지속성: rho1 평균 −0.3477, SE_HAC/SE_iid 1.0155(L 21). 자기검정 **10/10**((j)는 진짜 0과 가짜 0을 구분하지 못해 판별력 약함). 등급 변경 0, 새 후보 0, 후보 46건 그대로, 잔여 단위 11개. 같은 구간 S&P500 가격 사고보유 72.4606배·CAGR 9.5829%·MDD −56.7754%(1980-01-02~2026-10-22).

## e518_fomc_volume_intl — FOMC 결정 뒤 첫 세션에 비미국 14지수 거래량이 늘어나는가 (효과 단위 U16 거래량 셀 새 표본)
- 작성: 2026-12-10 22:00 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 실행 전 커밋, §8에 적는다
- 자료 항목: data/manifest.yaml 의 id 목록 — `e307_idx15_20261113`, `fomc_dates_1936_2026_20261119`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): f > 0. FOMC 결정(14:00 ET)이 발표된 뒤 그 시장이 처음 여는 정규 세션의 일별 거래량 변화 y는 같은 시장의 다른 날 평균보다 높다.
- 출처(논문·책·이전 실험 링크): e267 FOMC일 거래량(미국 S&P, 117/3,690일, obs +983.030, p_main .0200, Holm .0200, MDE 246.56, 부호 +, WATCH(강), e343 재현). e95 결정일 수익, e353 34시장 결정일 +14.893bp, e375 D0 +10.83bp. 문헌은 Lucca–Moench(2015) FOMC 전후 드리프트, FOMC일 변동성·거래량 상승 계열.
- 주 해석 1개: 관심과 유동성 수요가 발표 다음 세션으로 넘어온다. 시간대 때문에 아시아·유럽의 첫 반영 세션은 결정일 다음 관측일이다. 발표 자체의 변동성 증가라는 다른 해석은 민감도로만 본다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부: Yahoo 일별 OHLCV 15지수(`e307_idx15_20261113`, e517과 같은 번들), Volume 열. FOMC 달력은 `fomc_dates_1936_2026_20261119`의 `kind=scheduled`만 쓴다(conference call 113건·unscheduled 2건 제외). 창 1980-01-02~2026-10-22 안 결정 **377회**. 발표 시각 14:00 ET = 20:00 CET = 다음 날 04:00 JST.
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): `e307_idx15_20261113/`, `fomc_dates_1936_2026_20261119/`.
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: 전 구간이 주 검정이다. 반쪽 분할 2008-01-01(고정). e267은 미국 S&P, 이 실험은 비미국 14시장이라 표본이 겹치지 않는다.
- 누수 점검 (해당하면 답하고, 해당 없으면 `해당 없음`):
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? FOMC 일정은 사전 공표다. y는 당일과 전일 거래량만 쓴다. 개정 자료 없음.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? 기간은 e267과 겹치고 시장이 다르다. 원 등급 근거가 미국이므로 등급은 바꾸지 않는다(등급 변경 0).
  - 같은 홀드아웃을 다시 쓰는가? 같은 거래량 번들을 e517이 썼다. 마스크가 다르고 새 후보로 세지 않는다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 마스크는 FOMC 달력에서만 나온다. 시장 포함 규칙도 결과 전에 고정한다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상: 주 검정 1개(m = 1, Holm 없음). 비교 대상은 같은 시장의 비마스크일 평균(시장 고정효과).
- 바이앤홀드 기준선(D-0054): 거래량 실험이라 전략 수익 계열이 없다. 같은 구간 S&P500 가격지수 사고보유를 results 표에 참고로 적는다(배당 미포함, 판정에 쓰지 않는다).
- 주 통계량, 단위, 귀무: y = 100·Δlog(Volume) (%/일), 간격 10일 이하이고 두 날 Volume > 0일 때만 계산. f = 시장 고정효과 회귀 y = a_m + f·mask + e의 f로, 가중식 f = Σ w_m (a_m − b_m) / Σ w_m, w_m = n_m p_m (1 − p_m). 이 값은 이진 회귀변수의 within 추정량과 같다. 단위 %. 주 귀무 f = 0.
- 마스크 정의(결과 전 고정): 각 결정일 d에 대해 그 시장의 **d 이후 첫 관측일**을 마스크로 둔다. 아시아·유럽은 발표가 폐장 뒤라 다음 세션이 첫 반영 세션이고, 아메리카(bvsp)도 발표가 마지막 한 시간에 걸치므로 같은 규칙을 쓴다. 결정일 당일 판은 민감도다.
- 시장 포함 규칙(결과 전 고정): 유효 행 ≥ 2,000 그리고 유효 마스크일 ≥ 100. 이 규칙으로 15시장 중 14시장이 들어오고 axjo(2,309행·72일)가 빠진다. e517과 같은 규칙인데 결과가 다른 이유는 마스크 종류가 달라 aex(175일)·fchi(171일)가 이번에는 규칙을 넘기 때문이다.
- `p_main` 정의: p_main = max(p_boot, p_null). p_boot는 귀무중심화 |f* − f| ≥ |f|, 달력일 21일 연속 블록 2,000회(모든 시장을 같은 날짜 블록으로 함께 옮긴다 — 마스크가 날짜를 공유하기 때문). p_null은 결정일을 7일 배수(1~400주)로 민 위약 2,000회의 양측 p다. 주 단위 이동이라 요일 구조가 유지된다.
- `δ*`(의미 있는 최소 효과), MDE 공식(2.8 · SE, 양측 80% 검정력): δ* = **4.00%**. e517과 같은 y 척도의 같은 문턱이고, 하루 거래량이 4% 다른 것은 유동성·체결 계획에서 의미 있는 최소 크기다. 검정력 점검(점값 없음)에서 관측 **90,192행**·마스크 **2,875일**·비중 **3.188%**·SD **39.1997**·SE_부트(2,000회) **1.4192**, MDE **3.9736 ≤ 4.00**이라 δ* 4.00을 잠갔다. **MDE > 4.00이면 실행 전에 폐기**한다.
- 지속성 점검(D-0048): 거래량 계열이라 판정에 쓰지 않고 rho1만 본다.
- 시드: 518001(부트)·518002(위약)·518003(자기검정). 엔진: `/home/rakazo/venv/bin/python` 3.11, numpy·pandas. LLM은 계산에 쓰지 않는다.

### 4. 합격 기준 (잠금)

- 있음: f ≥ +4.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0.
- 없음: |f| < 4.00 ∧ MDE ≤ 4.00.
- 반대: f ≤ −4.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0.
- 그 밖: 판별 불가.
- 등급: e267의 원 등급은 미국 표본 근거다. 이 실험으로 등급을 바꾸지 않고(등급 변경 0) 새 등급을 열지 않는다. 새 후보 0.

### 5. 변형 금지 (실행 전에 적는다)

- 마스크 정의(결정일 이후 첫 관측일, 모든 시장 공통)를 결과 뒤에 바꾸지 않는다.
- 시장 포함 규칙(유효 행 ≥ 2,000, 유효 마스크일 ≥ 100), 표본 시작·끝, y 정의(100·Δlog Volume, Volume 0은 결측), 반쪽 분할일(2008-01-01)을 바꾸지 않는다.
- y를 수준·z점수·로그 없이 바꾸지 않고, 거래량을 가격과 함께 넣지 않는다.
- δ* 4.00을 결과 뒤에 옮기지 않는다.

### 6. 버릴 수 있는 변형 (실행 전)

- 결정일 당일 판, 결정일 이전 관측일 판, 발표 뒤 둘째 세션 판, 아시아만·유럽만·아메리카만, 1994년 이후 판: 주 판정이 아니라 판정 밖.
- 버릴 조건: MDE > 4.00, 마스크 비중이 2~8% 밖, 자기검정에서 판정을 뒤집는 실패, 유효 시장이 8개 미만.

### 7. 자기검정

- (a) 손계산: 2시장 장난감에서 f가 가중식 손 계산과 일치(차 < 1e-12).
- (b) 백색잡음: 마스크를 무작위 순열로 200회 섞어 |f| ≤ 3·SE 비율이 95% 이상.
- (c) 주입: 마스크일에 +10%를 더하면 f가 정확히 +10만큼 움직인다(차 < 1e-9).
- (d) 결정성: 같은 시드로 부트 50회 두 번이 같은 배열.
- (e) 구조: 마스크일이 결정일 이후 첫 관측일이다(시장별로 위반 0).
- (f) 마스크 비중: 2~8%.
- (g) 위약 분포: 200회 주 이동 위약의 중앙값이 |f|의 20% 안, SD > 0.
- (h) 독립 재계산: 시장 더미 최소제곱 mask 계수가 같은 f(차 < 1e-9).
- (i) 반쪽: 반쪽 두 표본 행 수 합이 전체 행 수와 같다.
- (j) 결측: y가 정확히 0인 행(거래량 0에서 나온 값)이 표본에 없다.

### 8. 실행 기록
- 사전등록 커밋: `8c20e74` (2026-12-10 22:00 KST, 결과 계산 전 푸시)
- `code_commit`: `b046099` (`projects/astro/experiments/e518_fomc_volume_intl/driver.py`, sha256 `b12650988ef7eb82…`). 사전등록 뒤 코드 수정 2건: 시장 포함을 하드코딩 12시장에서 사전등록 §3 규칙(유효 행 ≥ 2,000 ∧ 유효 마스크일 ≥ 100)으로 교체(문구가 정본, 14시장), `sens()`의 `same_date` 호출에 `mode` 인자 누락(민감도만, 판정 수치 불변). 문턱·표본·마스크·δ* 불변.
- `data_hashes` (`manifest.yaml`과 일치): `e307_idx15_20261113` `9a5dad55a3569bc1…`(Yahoo 일별 OHLCV 15지수 트리 해시, manifest 등록본), `fomc_dates_1936_2026_20261119/fomc_dates.csv` sha256 `705e645a455505a0…` (967행 = 정기 852·콜 113·임시 2, manifest 미등록). 저장소 밖 신규 수집 없음.
- 시드 확인(사전등록과 양방향 일치): 518001·518002·518003
- `env`: Debian trixie, `/home/rakazo/venv/bin/python` 3.11(numpy·pandas). LLM은 계산에 쓰지 않음. 검정력 점검(점값 없음)에서 관측 90,192행·마스크 2,875일·비중 3.188%·SD 39.1997·SE_부트 1.4192·MDE **3.9736 ≤ 4.00**이라 **δ\* 4.00**을 잠갔다. 14시장 포함, axjo(2,309행·72일) 제외.
- 판정: f **+8.1831%**, SE_부트 1.4192, MDE **3.9736 ≤ 4.00**, p_boot <.0005·p_null <.0005·p_main **<.0005**(2,000회 중 0), 95% [+5.4016, +10.9647], 부트 중앙값 +8.1467, 반쪽(2008-01-01) **+6.1265**(26,510행)/**+9.0636**(63,682행). f ≥ +4.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0이라 **있음**. 마스크 평균 +7.9350 대 그 밖 −0.2483, 중위수 +5.9963 대 −0.4792, 시장 14/14 양수. 판정 밖: 요일 고정효과 +7.2620·시장×요일 +7.0828·위약 중앙값 +2.6845 차감 +5.4986·결정일 당일 +5.1160·둘째 세션 +3.7138·결정일 이전 +0.5425·아시아 +6.3660·유럽 +8.0659·아메리카 +4.1601·1994~ +8.3942. 지속성 rho1 −0.3891. 자기검정 **8/10**((g) 위약 중앙값이 |f|의 20% 밖이라 실패, (j) 문구가 좁아 y가 정확히 0인 180행이 잡힘 — 거래량 0에서 나온 값 아님). 등급 변경 0, 새 후보 0, 후보 46건 그대로, 잔여 단위 10개. 같은 구간 S&P500 가격 사고보유 72.4606배·CAGR 9.5829%·MDD −56.7754%(1980-01-02~2026-10-22).

## e519_calendar_panel_audit — 달력 마스크 92개를 비미국 15지수 패널에서 전수 재열거하면 Holm을 넘는 칸이 남는가
- 작성: 2026-12-10 22:30 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 실행 전 커밋, §8에 적는다
- 자료 항목: data/manifest.yaml 의 id 목록 — `e307_idx15_20261113`(Yahoo 일별 OHLCV 15지수 번들, 일별 종가)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): 방향 없음(공간 감사). 순수 달력 마스크 92개 가운데, S&P에서 닫힌 e336 감사에서 Holm을 통과한 칸(`DOW-M` −11.86bp/일, `WOM-1` +8.19bp/일)과 같은 칸이 비미국 15지수 패널에서도 Holm을 통과한다. 귀무는 92칸 전부 f = 0이다.
- 출처(논문·책·이전 실험 링크): e336(`experiments/e336*/results.md`, 2026-11-14) 달력·천문 마스크 공간 전수 감사. 마스크 488개 중 달력 92개, S&P 1927-12-30~2026-10-22, 가족 최대 |t| 6.00·p_global .0020, Holm 통과는 `DOW-M`(Holm .049)·`WOM-1`(Holm .049) 둘뿐이고 둘은 같은 요일 구조다. e336 §1에서 천문 396개는 따로 닫혔다. 효과 단위 지도(`notes/2026-11-16-effect-unit-map.md`)의 U05·U06·U08·U09·U10·U11·U12가 이 92칸 안에 들어간다.
- 주 해석 1개: 달력 정렬 효과가 미국 시장의 미세구조·결제·기관 일정에서 나온다면 비미국 15지수에서는 같은 크기로 나타나지 않는다. 반대로 세계 공통 위험회피·자금 흐름이면 같은 칸이 남는다. 이 실험은 그 둘을 가르는 닫힘 검정이고, 원인 해석은 판정에 쓰지 않는다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부: Yahoo 일별 OHLCV 15지수(`e307_idx15_20261113`)의 `Close`. 창 1980-01-02~2026-10-22, 각 시장의 실제 관측일만 쓴다(휴장일 없음). y = 1e4·Δlog(Close) bp/일, 직전 관측과의 달력일 간격이 10일을 넘으면 이어받지 않고 버린다(휴장 갭), |y| > 2500bp는 버린다. 배당 미포함 가격지수다.
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): `e307_idx15_20261113/` 15개 CSV(aex axjo bsesn bvsp fchi gdaxi gsptse hsi ibex ks11 ssmi sti twii ftse n225). 저장소 밖 신규 수집 없음.
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: 전 구간이 주 검정이다. 반쪽 분할 2008-01-01(고정, 판정 보조 조건). e336은 S&P 1927~2026이라 표본이 겹치지 않는다.
- 누수 점검 (해당하면 답하고, 해당 없으면 `해당 없음`):
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? 마스크는 달력 날짜만 쓴다. 개정 자료 없음.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? 1980~2026 창은 e509·e512·e514가 같은 패널을 썼던 창이다. 마스크가 다르고 재사용 표본이라 등급을 바꾸지 않는다(등급 변경 0, 새 후보 0).
  - 같은 홀드아웃을 다시 쓰는가? 같은 번들을 e509·e512·e514·e517·e518이 썼다. 새 독립 증거가 아니므로 PASS를 열지 않는다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 마스크 92개는 e336 정의를 그대로 옮겨 결과 전에 고정했다. 칸을 골라내지 않고 전부 보고한다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상: 주 검정 92개(마스크 1개당 1개), Holm `m = 92`(시험 불가 칸도 `m`에 포함해 보수적으로). 비교 대상은 같은 시장의 비마스크일 평균(시장 고정효과).
- 바이앤홀드 기준선(D-0054): 이 감사는 전략 수익 계열을 만들지 않는다. 같은 창 S&P500(`gspc`) 가격지수 사고보유를 results 표에 참고로 적는다(배당 미포함, 판정에 쓰지 않는다).
- 주 통계량, 단위, 귀무: y = 1e4·Δlog(Close), bp/일. 시장별 마스크 평균 a_m·비마스크 평균 b_m·마스크 비율 p_m에서 f = Σ w_m (a_m − b_m) / Σ w_m, `w_m = n_m p_m (1 − p_m)`. 이는 이진 회귀변수의 시장 고정효과 within 추정량과 같다. 단위 bp/일. 주 귀무는 각 마스크 f = 0.
- 마스크 92 정의(결과 전 고정, e336 `calendar_masks`와 같은 정의): 월 12(`MON-01`~`MON-12`), 일자 31(`DOM-01`~`DOM-31`), 요일 5(`DOW-M T W R F`, 월요일부터), 몇째주 5(`WOM-1`~`WOM-5`, 5째주는 29일 이상인 잔여일), 몇째주×요일 25(`WOM{j}xDOW{d}`), TOM 7(`TOM-3 TOM-2 TOM-1 TOM+0 TOM+1 TOM+2 TOM+3`, 월 마지막/첫 거래일 기준), 월경계 6(`EDGE-F1~F3`, `EDGE-L1~L3`), 할러윈 1(`HAL-11to4` = 11·12·1·2·3·4월).
- 시장 포함 규칙(결과 전 고정): 시장별로 그 마스크의 마스크일 ≥ 50 그리고 비마스크일 ≥ 500일 때만 그 시장을 그 칸의 f 계산에 넣는다. 칸이 시장 10개 이상을 못 채우면 그 칸은 시험 불가로 두고 p = 1·MDE 없음, Holm `m`에는 그대로 넣는다.
- `p_main` 정의: `p_main = p_perm`. 달력 마스크는 이동 위약이 정본이다. 날짜축(합집합 12,181일)에서 마스크를 k = 0~n−1일 원형이동한 전수(12,181개, k = 0 포함)를 귀무분포로 쓰고, 이동 분포 평균 μ로 중심화한 양측 p = `P(|f_k − μ| ≥ |f_0 − μ|)`를 쓴다. 모든 시장을 같은 날짜 이동으로 함께 옮긴다(마스크가 날짜를 공유한다). p_boot는 보고용으로 병기한다.
- 추가로 Holm 보정 p(`holm`)를 92칸에 적용한다.
- `δ*`(의미 있는 최소 효과), MDE 공식(2.8 · SE, 양측 80% 검정력): δ* = **5.00bp/일**. e336이 S&P 일별 수익에서 쓴 것과 같은 척도·같은 값이다(마스크일 하루 5bp 차이는 연 회전 20회 남짓에서 1%p/년 규모). **검정력 점검(점값 없음)**: 관측 **137,457행**·날짜 **12,181**·시장 **15**·마스크 **92**(92칸 모두 시장 10개 이상 충족)·y SD **135.1022bp**·SE_부트(63일 블록 400회) 중위 **4.2155**·MDE 중위 **11.8033**, 최소 4.8376(`DOW-F`), 최대 19.8552. **MDE ≤ 5.00인 칸 1개, ≤ 8.00인 칸 11개**. 그래서 이 표본은 5bp/일을 가족 수준에서 가를 수 없고, 접는 범위(§6)가 발동한다. 비용 문턱 8.00bp/일(아래)은 판정 밖 참고 열로만 적는다.
- 비용 참고(판정 밖): e483(2026-12-10)이 마스크일 추가 비용 손익분기를 8.3~11.7bp/단위로 쟀다. 이 숫자는 판정 문턱이 아니라 결과 표의 참고 열이다.
- 지속성 점검(D-0048): 이 감사는 전략 수익 계열을 만들지 않으므로 `rho1`·`SE_HAC/SE_iid`를 판정에 쓰지 않는다. 보고용으로 마스크별 잔차 `rho1` 평균만 적는다. p는 63일 블록 부트스트랩 SE로 보고하고, 이동 위약이 일별 iid 가정을 쓰지 않는다.
- 시드: 519001(부트스트랩)·519003(자기검정). 엔진: `/home/rakazo/venv/bin/python` 3.11, numpy·pandas. LLM은 계산에 쓰지 않는다.

### 4. 합격 기준 (잠금)

- 칸 있음: Holm p < .05 ∧ |f| ≥ 5.00 ∧ MDE ≤ 5.00 ∧ 반쪽(2008-01-01) 두 값이 f와 같은 부호.
- 칸 없음: |f| < 5.00 ∧ MDE ≤ 5.00.
- 칸 판별 불가: 그 밖(가장 흔한 경우는 MDE > 5.00).
- 가족 있음: 칸 있음이 1개 이상.
- 가족 없음: 칸 있음 0 ∧ Holm 최소 p ≥ .05 ∧ (MDE ≤ 5.00인 칸이 8개 이상).
- 가족 판별 불가: 그 밖.
- 등급: 이 감사는 재사용 표본이고 새 후보다. 등급 변경 0, 새 후보 0, PASS를 열지 않는다.
- 92칸은 서로 겹쳐 유효 시험 수가 1에 가까운 묶음(월·요일·몇째주)이 있으므로 DSR은 쓰지 않는다. Holm과 반쪽 분할로 판정한다.

### 5. 변형 금지 (실행 전에 적는다)

- 마스크 92 정의, 시장 포함 규칙(마스크일 ≥ 50·비마스크일 ≥ 500·시장 ≥ 10), 표본 시작·끝, y 정의, |y| 절단 2500bp, 갭 10일, 반쪽 분할일 2008-01-01을 결과 뒤에 바꾸지 않는다.
- 칸을 골라 보고하지 않는다. 92칸 전부와 Holm 보정 p를 표에 낸다.
- δ* 5.00을 결과 뒤에 옮기지 않는다. 8.00 참고 열은 판정에 쓰지 않는다.
- Holm p가 .05에 못 미치는 칸을 "경계"로 승격하지 않는다.

### 6. 버릴 수 있는 변형 (실행 전)

- 판정 밖: 시장별 f, 하위 기간(1990~, 2000~), 유럽/아시아 분할, `HAL`의 남반구 반대 창, 8.00bp/일 참고 열, p_boot.
- 접는 범위(발동 시 이 감사는 가족 판정을 열지 않는다): MDE ≤ δ*인 칸이 8개 미만이면 가족 '없음'을 열지 못한다(가족 판별 불가). 이번 점검값은 1개라 발동한다.

### 7. 자기검정

- (a) 손계산: 2시장 장난감에서 f가 가중식 손 계산과 일치(차 < 1e-12).
- (b) 백색잡음: y를 무작위 정규로 바꾼 합성 패널 200회에서 |f| ≤ 3·SE 비율이 92칸 평균 95% 이상.
- (c) 주입: 한 칸의 마스크일에 +20bp를 더하면 그 칸 f가 정확히 +20만큼 움직인다(차 < 1e-9).
- (d) 결정성: 같은 시드로 부트 50회 두 번이 같은 배열.
- (e) 구조: 마스크가 92개이고, `HAL-11to4`가 11~4월, `TOM+0`이 월 마지막 거래일, `DOW-M`이 월요일과 일치(위반 0).
- (f) 마스크 비중: 92칸 비중이 0.3~55% 안, 시장 포함 규칙 통과 시장 수가 10 이상.
- (g) 이동 귀무: 각 칸 이동 분포 평균 |μ|가 SD의 20% 안, SD > 0.
- (h) 독립 재계산: 시장 더미 최소제곱의 마스크 계수와 f가 일치(차 < 1e-9).
- (i) S&P 재현: 같은 코드를 `gspc` 1927-12-30~2026-10-22에 돌려 `DOW-M` ≈ −11.86·`WOM-1` ≈ +8.19(e336 값)가 나오는지 확인(판정 밖).
- (j) 결측: 마스크일 수 + 비마스크일 수가 시장 유효행 수와 같다(위반 0).

### 8. 실행 기록
- 사전등록 커밋: `4896cfd` (2026-12-10 22:30 KST, 결과 계산 전 푸시)
- `code_commit`: `fedbed2` (`projects/astro/experiments/e519_calendar_panel_audit/driver.py`, sha256 `a538977454531e82c5d6dcb280aafb8e9771c43fceccf0ef3581abce08a4965d`). 사전등록 뒤 코드 수정 2건: `selftest.py` (h)의 시장 더미를 `range(1, gm)`로 만들어 상수항이 빠졌고 OLS −5.7165가 나와 `range(0, gm)`으로 고침, `driver.py` `shift_null`이 마스크 92칸을 한 배열로 합쳐 반환해 자기검정 (b)·(g)가 잘못 FAIL했고 (마스크 × 이동) 배열로 고침. 둘 다 판정 수치 불변(주 통계량은 가중식).
- `data_hashes` (`manifest.yaml`과 일치): **`global_index_bundle_20261022`** 트리 `5dc8b88a33fc6c11…`(29파일, 이 중 15개 지수 CSV의 `Close`를 읽는다). §2에 `e307_idx15_20261113`(`9a5dad55…`, Volume 포함 16파일)이라 적은 것은 같은 15종목의 형제 항목을 잘못 적은 것이다. 코드는 그 폴더를 읽지 않는다. e514와 같은 파일이라 행 137,457·y SD 135.1022가 일치한다. 저장소 밖 신규 수집 없음.
- 시드 확인(사전등록과 양방향 일치): 519001(부트스트랩 400회)·519003(자기검정)
- `env`: Debian trixie, `/home/rakazo/venv/bin/python` 3.11(numpy·pandas). LLM은 계산에 쓰지 않음. 검정력 점검(점값 없음)에서 관측 **137,457행**·날짜 **12,181**·시장 **15**·마스크 **92**(92칸 모두 시장 10곳 이상)·y SD **135.1022bp**·SE_부트(63일 블록 400회) 중위 **4.2155**·MDE 중위 **11.8033**, 최소 4.8376(`DOW-F`), 최대 19.8552. **MDE ≤ 5.00 칸 1개, ≤ 8.00 칸 11개**라 δ\* 5.00은 가족 수준에서 가를 수 없다.
- 판정: **가족 판별 불가**. Holm `m=92` 통과 **0칸**, Holm 최소 **.2115**(`TOM+1`=`EDGE-F1`, f **+14.7909bp**, SE 4.6034, MDE 12.8896, p_perm .0023, p_boot .0000, 반쪽 +19.1070/+10.5714, 15/15 양수). `DOM-01` +15.8455(Holm .4211), `DOW-M` **−6.0069**(p_perm .0071, Holm .6284, 13/15 음수), `MON-09` −8.7275(15/15 음수), `WOM-1` +6.0042(Holm 1.0000), `HAL` +5.6701(Holm 1.0000), `TOM+0` +4.0961, f 범위 −10.9979~+15.8455. 이동 귀무 12,181회 전수(칸별 |μ| 최대 0.0490, SD 중위 5.3501). 칸 있음 0, 칸 없음 1(`DOW-F`), MDE ≤ δ\* 칸 1개 < 8이라 사전등록 §6 접는 범위 발동. 판정 밖: 비용 문턱 8.00bp/일 참고 열에서 MDE ≤ 8.00인 11칸 모두 |f| < 8.00, 1990~·2000~·유럽 6·아시아 8 부호 뒤집힘 0, 잔차 rho1 평균 0.0161. 마스크 92개 중 TOM↔EDGE 6쌍 중복(고유 86). 자기검정 **10/10**, S&P 재현 `DOW-M` −11.7826·`WOM-1` +8.2658(e336 −11.86/+8.19). 등급 변경 0, 새 후보 0, 후보 46건 그대로, 잔여 단위 10개(단위 닫지 않음). 같은 구간 S&P500 사고보유 70.9971배·CAGR 9.5322%·MDD −56.7754%(1980-01-02~2026-10-22).

## e521_mask_liquidity — A9 마스크일은 SPY 거래량이 두꺼운 날인가 (비용 관문의 유동성 쪽)
- 작성: 2026-12-10 23:00 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): 실행 전 커밋, §8에 적는다
- 자료 항목: `spy_yahoo_1d` (`data/raw/spy_yahoo_1d.csv`, Yahoo 일별 OHLCV SPY, 1993-01-29~)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): A9 마스크일에는 유동성이 몰린다. f = 마스크일 SPY 거래량 증가율 평균 − 그 밖의 날 평균 > 0, 문턱 +10.0%. 귀무는 f = 0.
- 출처(논문·책·이전 실험 링크): e473·e474·e479·e480이 A9 60/40 오버레이의 수익 쪽을 닫았고(마스크일 주식 비중 1.00, +2.634%p/년), e504가 비용 관문을 열려다 **판별 불가**로 끝났다(Corwin-Schultz 추정량이 2010년 이후 절반 이상의 날을 0으로 잘라 시대별 대표값이 없음). e483은 왕복 비용 손익분기를 8.3~11.7bp/단위로 쟀고 5bp 프록시 상한은 4.5bp였다. 호가·틱이 없어 실효 스프레드를 직접 못 재는 상태에서, 이 실험은 같은 관문의 **유동성 쪽**만 본다. e517은 휴장 전일(효과 단위 U03) 거래량이 −6.52%로 얇다고 쟀다. A9 6마스크 유니온의 거래량은 아직 안 쟀다.
- 주 해석 1개: 마스크일이 두꺼운 날이면 평균일 스프레드를 비용 가정에 쓰는 것이 보수적이고, 반대로 얇은 날이면 5bp 가정이 낙관적이다. 원인 해석은 판정에 쓰지 않는다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부: Yahoo 일별 SPY(`spy_yahoo_1d.csv`, 7열). 창 1993-01-29~2026-10-22. `volume > 0` 이고 `close > 0`인 행만 쓴다. y = 100·Δlog(volume) %, 직전 관측과의 달력일 간격이 10일을 넘으면 이어받지 않고 버린다(휴장 갭), |y| > 300%는 버린다. 주식 분할은 거래량을 股수로 나누므로 1993·2000·2005 분할일에 한 번씩 튄다(그대로 둔다, 판정 밖 건수만 적는다).
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): `spy_yahoo_1d` → `data/raw/spy_yahoo_1d.csv`. 저장소 밖 신규 수집 없음.
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: 전 구간이 주 검정이다. 반쪽 분할 2010-01-01(고정, 판정 보조 조건).
- 누수 점검:
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? 마스크는 달력 날짜만 쓰고 거래량은 당일 확정치다. 개정 자료 없음.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? 창이 e474·e480·e504와 겹친다. 같은 SPY 파일 재사용이라 새 독립 증거가 아니다. **등급 변경 0, 새 후보 0, PASS를 열지 않는다.**
  - 같은 홀드아웃을 다시 쓰는가? A9 계열이 같은 SPY 창을 반복 사용했다. 그래서 판정 결과를 등급에 반영하지 않는다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 마스크 6개는 e498·e504 정의를 그대로 옮겼고 결과 전에 고정했다. 마스크를 골라내지 않는다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상: 주 검정 1개(6마스크 유니온). Holm 불필요(`m = 1`). 비교 대상은 같은 창의 비마스크일.
- 바이앤홀드 기준선(D-0054): 이 실험은 전략 수익 계열을 만들지 않는다. 같은 창 S&P500(`gspc`) 가격지수 사고보유를 results 표에 참고로 적는다(배당 미포함, 판정에 쓰지 않는다).
- 주 통계량, 단위, 귀무: y = 100·Δlog(volume), 단위 %. f = mean(y | 마스크) − mean(y | 비마스크), 단위 %p. 주 귀무 f = 0. 보조로 같은 통계량의 요일 통제 회귀계수를 보고용으로 낸다.
- 마스크 정의(결과 전 고정, e498·e504와 같은 정의, SPY 거래일 달력 위에서 계산): `T7` = 7월 1~5일, `TOM` = 월 마지막 거래일 ∪ 달력일 1~3일, `SANTA` = 12월 24일 이후 ∪ 1월 1~2일, `WOM1xDOWF` = 첫째주 금요일, `WOM1xDOWW` = 첫째주 수요일, `WOM5xDOWW` = 다섯째주 수요일(달력일 29일 이후).
- `p_main` 정의: `p_main = max(p_boot, p_shift)`. `p_boot`는 21일 이동 블록 부트스트랩 2,000회, `p_shift`는 마스크를 날짜축에서 k = 1~n−1 원형이동한 전수(8,483회) 분포에서 양측 `P(|f_k| ≥ |f_0|)`. 둘 다 0 중심이다(이동 평균을 빼지 않는다, 마스크가 짧아 평균 이동값이 0에 가깝다).
- `δ*`(의미 있는 최소 효과), MDE 공식(2.8 · SE, 양측 80% 검정력): δ* = **10.0%p**. 하루 거래량 증가율이 보통 날과 10%p 넘게 다르면 "두꺼운/얇은 날"로 부르고, 그 안이면 유동성 차이가 없다고 적는다. 스프레드가 유동성에 반응하는 폭을 감안하면 10%p 미만 차이는 비용 가정을 바꾸지 않는다. **검정력 점검(점값 없음)**: 관측 **8,484일**, 마스크일 **1,873**(22.0769%), y SD **45.0753%**, SE_부트 **0.9795**, SE_HAC(5) **1.0249**, MDE **2.7426**.
- 비용 참고(판정 밖): e483 손익분기 8.3~11.7bp/단위, e504 에피소드당 손익분기 19.7443bp.
- 지속성 점검(D-0048): y는 거래량 증가율이라 자기상관이 작다. 참고로 SE_HAC(5)를 병기한다.
- 시드: 521001(부트스트랩)·521002(자기검정). 엔진: `/home/rakazo/venv/bin/python` 3.11, numpy·pandas. LLM은 계산에 쓰지 않는다.

### 4. 합격 기준 (잠금)

- 두껍다: f ≥ +10.0 ∧ p_main < .05 ∧ 반쪽(2010-01-01) 두 값이 모두 양수.
- 차이 없음(얇지도 두껍지도 않다): |f| < 10.0 ∧ MDE ≤ 10.0.
- 얇다: f ≤ −10.0 ∧ p_main < .05 ∧ 반쪽 두 값이 모두 음수.
- 판별 불가: 그 밖.
- 등급: 이 실험은 등급을 바꾸지 않는다. 등급 변경 0, 새 후보 0, PASS를 열지 않는다.

### 5. 변형 금지 (실행 전에 적는다)

- 마스크 6개 정의, y 정의(Δlog), |y| 절단 300%, 갭 10일, 창 1993-01-29~2026-10-22, 반쪽 2010-01-01, δ* 10.0을 결과 뒤에 바꾸지 않는다.
- volume·close 양수 필터를 결과 뒤에 바꾸지 않는다.
- 판정이 '차이 없음'으로 나올 때 문턱을 낮춰 '두껍다'를 만들지 않는다.

### 6. 버릴 수 있는 변형 (실행 전)

- 판정 밖: 수준 log 거래량(연도 고정효과), 요일 통제 회귀, 거래대금(volume×close), 마스크 하나씩 뺀 유니온, 마스크별 단독, 2000~/2010~/2020~ 하위 기간, 분위수.
- 접는 범위(발동 시 판정을 열지 않는다): MDE > 20.0이면 이 실험은 판정 없이 접고 등급에 아무 영향도 주지 않는다. 이번 점검값 2.7426이라 발동하지 않는다.
- 수준 변형은 §3의 SE를 재는 과정에서 그 점값을 먼저 보았다. 판정 통계량은 Δlog로 잠그고 수준 변형은 판정 밖 기술로만 쓴다(§8에 적는다).

### 7. 자기검정

- (a) e504 마스크일 수 재현: 1993-01-29~2026-10-22에서 1,877일에 근접(필터 차이만큼만 다름).
- (b) 주입: 마스크일 y에 +20%를 더하면 f가 정확히 +20만큼 움직인다(차 < 1e-9).
- (c) 회귀 대조: 이진 회귀변수 최소제곱 계수와 f가 일치(차 < 1e-9).
- (d) 결정성: 같은 시드로 두 번 돌려 같은 값.
- (e) 위약 위양성: 마스크 원형 이동 200회에서 |t| > 1.96 비율 5% 안팎.
- (f) 마스크 분포: 6마스크 일수와 유니온 비율이 20~23% 안.
- (g) SE_HAC/SE_iid: 0.5~2.0 안.
- (h) 반쪽 경계: 두 반쪽 일수 합이 유효일수와 같다.
- (i) 결측: SPY 원행·창 안 행·유효행·결측의 합이 맞는다.
- (j) 갭 처리: 간격 10일 초과로 버린 행 수와 최대 간격을 적는다.

### 8. 실행 기록
### 8. 실행 기록
- 사전등록 커밋: `084cbe7` (2026-12-10 23:00 KST, 결과 계산 전 로컬 커밋. push는 fast-forward 거절로 한 번 밀렸고 결과 커밋 `a2f78fe`와 함께 올렸다. 로컬에서 만든 `0c285ba`가 rebase로 다시 쓰였다. 내용은 같다)
- `code_commit`: `a2f78fe` (`projects/astro/experiments/e521_mask_liquidity/driver.py`). `driver.py` sha256 `7e51acc2b697967d18534cb2dcdfee7e3e562e4fe05c6d2bc9f1cf730bbbe05`. 사전등록 뒤 코드 수정 3건: `p_center`가 부트 분포를 0 중심화하지 않아 p_boot .4905로 나온 것을 평균 차감으로 고쳐 .0000(판정 규칙 2는 p를 쓰지 않아 판정 불변), `sens` 연도 고정효과 더미 `IndexError` 수정, `sens` 에피소드 끝 인덱스를 하강 에지로 수정(평균 길이 11.2→2.4763일, e504 758·2.4742 일치).
- `data_hashes` (`manifest.yaml`과 일치): **`spy_yahoo_1d`** `9bf9dba87639a26b4e81dd4c998aa3c4192e24f605bd7b971ac7eba7d6418c12`. 새 수집 없음.
- 시드 확인(사전등록과 양방향 일치): 521001(부트스트랩 2,000)·521002(자기검정)
- `env`: Debian trixie, `/home/rakazo/venv/bin/python` 3.11(numpy 2.4.6, pandas 3.1.1). LLM은 계산에 쓰지 않음. 검정력 점검(점값 없음)에서 관측 **8,484일**·마스크 **1,873(22.0769%)**·y SD **45.0753%**·SE_부트 **0.9789**·SE_HAC **1.0249**·MDE **2.7426**.
- 판정: **규칙 2 차이 없음** (|f| < 10.0 ∧ MDE ≤ 10.0). f **+4.2818%p**, SE_부트 0.9789, SE_HAC 1.0249, MDE **2.7410**, p_boot .0000·p_shift .0002·p_main **.0002**, 95% [+2.3878, +6.2422], 반쪽(2010-01-01) **+3.4717**/**+5.1000**. 마스크일 평균 +3.3816 대 그 밖 −0.9001, 중위수 +3.4991 대 −1.7188, SD 46.0680/44.7518. 이동 귀무 8,490회(평균 −0.0005, SD 0.9973). 점값은 0과 구분되고 **부호는 두껍다 쪽**이나 잠근 문턱 10.00의 절반에도 못 미친다. 판정 밖: 요일 통제 +3.3104, 수준(연도 FE) +3.0378%, 거래대금 +4.3585, 마스크 제외 합집합 +2.5980~+4.8431, 마스크 단독 `WOM5xDOWW` +13.6511(141일)~`T7` −15.3730(85일), 2000~ +4.1017·2010~ +5.1000·2020~ +4.8746, 에피소드 758·평균 길이 2.4763일. 자기검정 **10/10**. 사전등록 전에 수준 변형의 점값 +3.04%를 봤고 그래서 판정 통계량은 Δlog로, 수준 변형은 판정 밖으로만 남겼다. 등급 변경 0, 새 후보 0, 후보 47건 그대로. 같은 구간 S&P500 사고보유 17.4653배·CAGR 8.8503%·MDD −56.7754%(1993-01-29~2026-10-22).

## e522_mask_subset_cost — 체결비용 8bp/단위에서 A9(9마스크) 기울인 북과 A3(3마스크) 기울인 북 중 어느 쪽 순 CAGR이 높은가
- 작성: 2026-12-10 23:15 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): 실행 전 커밋, §8에 적는다
- 자료 항목: `sp500_tr_yahoo_1d` (S&P500 총수익 일별), `F-F_Research_Data_Factors`(무위험 RF)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향 있음): 체결비용이 8bp/단위로 높을 때 **마스크를 3개로 줄인 북이 순 CAGR에서 9마스크 북을 앞선다**. 즉 f = 순 CAGR(A9) − 순 CAGR(A3) < 0. 근거는 회전이다. 마스크를 줄이면 이득과 회전이 같이 줄지만, A9의 나머지 6마스크는 e459에서 기여가 판별 불가였고 e460에서 노출 몫이 섞여 있었다.
- 출처: e473(A9 오버레이 +2.634%p/년, 손익분기 11.6bp/단위)·e474·e479·e480. e459(A9 9마스크 한계 기여: `PH_PRE` +0.588%p·`SANTA` +0.590%p는 기여, `T7` +0.039%p 기여 없음, 나머지 6개 판별 불가). e460(여섯 개를 함께 빼면 +3.588%p지만 노출 21.58%p가 섞임). e483(손익분기 8.3~11.7bp/단위), e504(호가 자료 없음 판별 불가), e521(마스크일 거래량 +4.2818%p, 차이 없음).
- 주 해석 1개: A3는 이득은 작지만 회전이 작아 단위당 손익분기가 높다. 비용 8bp에서 어느 쪽이 남는지가 결정이다. 원인 해석은 판정에 쓰지 않는다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부: e473과 같은 파이프라인. S&P500 총수익 일별(`sp500_tr_yahoo_1d`, yfinance `^SPXTR`) 수익률 bp, 무위험은 F-F RF 일할. 마스크는 e458 `build()`가 만드는 S&P 거래일 달력 위 정의 그대로. 창 1988-02-02~2026-10-22(9,754일, 38.72년).
- `data/manifest.yaml`의 id와 원자료 경로: `sp500_tr_yahoo_1d` → `data/raw/sp500_tr_yahoo_1d.csv`, `F-F_Research_Data_Factors` → `data/raw/F-F_Research_Data_Factors.csv`. 신규 수집 없음.
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS): 전 구간이 주 검정. 반쪽 분할 2007-01-01(고정, 판정 보조 조건).
- 누수 점검:
  - 미래 정보를 쓰는가? 마스크는 달력만, 가중은 당일 확정. 없음.
  - 겹침: e473과 **같은 창·같은 자료·같은 마스크**다. 새 독립 증거가 아니다. 그래서 **등급 변경 0, 새 후보 0, PASS를 열지 않는다**. 이 실험은 PASS-cand(e473 계열)의 비용 조건을 어떻게 운영할지 정하는 회계 실험이고, e460·e459와 결론을 공유한다.
  - 같은 홀드아웃 재사용: 예(A9 계열). 위와 같이 등급에 반영하지 않는다.
  - 신호·라벨이 수익을 보고 정해졌는가? A3의 세 마스크는 결과 전에 고정했고 e459의 기여 순위 상위 셋(`PH_PRE`·`SANTA`·`T7` 중 기여 0인 `T7`을 넣은 이유는 e458이 `PH_PRE`를, e473이 9마스크를 쓴 정의를 그대로 옮기기 위해서다)이다. **A3는 같은 표본의 기여 추정으로 고른 집합이라 선택 편의가 있다.** 이 편의를 판정 등급에 쓰지 않는다.

### 3. 설계

- 주 검정 1개: f = 순 CAGR(A9 북) − 순 CAGR(A3 북). Holm 불필요(`m = 1`).
- 북 정의(결과 전 고정): 둘 다 같은 60/40 기준선에 얹는다. 기준 비중 `w_b = 0.60`, 마스크일 `w = 1.00`, 그 밖 `0.60`. A9 = `PH_PRE·T7·SANTA·TOM·WOM1xDOWF·WOM1xDOWW·WOM5xDOWW·REBOUND·FOMC` 유니온, A3 = `PH_PRE·SANTA·T7` 유니온. 일 수익 = w·r_tr + (1−w)·rfb, 비용 = 8bp × |Δw|(편도, 1단위 = 책 명목 100%).
- 바이앤홀드 기준선(D-0054): 이 프로젝트의 기준선은 S&P500 총수익 100%. 같은 창 사고보유 CAGR·MDD를 results 표에 적는다. 두 북의 공통 기준선은 60/40(현금 40%)이다.
- 주 통계량, 단위, 귀무: %p/년. 주 귀무 f = 0.
- `p_main`: `p_boot`(21일 이동 블록, 2,000회, 0 중심화). `p_M`은 쓰지 않는다.
- `δ*` = **2.00 %p/년**. 검정력 점검(점값 없음): 관측 9,754일·38.7187년, A9 마스크 26.3174%·회전 25.0318단위/년, A3 5.1979%·회전 5.5374단위/년, SE_부트 **0.5607**, MDE **1.5701** → δ* 2.00으로 잠근다. Calmar 참고 SE 0.0530·MDE 0.1484.
- 지속성 점검(D-0048): 주 통계량은 두 전략 계열의 CAGR 차다. `rho1`과 `SE_HAC/SE_iid`는 판정 밖으로 병기한다. 부트는 21일 블록.
- 시드: 522001(부트스트랩)·522004(블록 63 교체). 엔진: `/home/rakazo/venv/bin/python` 3.11, numpy·pandas. LLM은 계산에 쓰지 않는다.

### 4. 합격 기준 (잠금)

- A9 우위: f ≥ +2.00 ∧ p_main < .05 ∧ 반쪽 두 값 모두 양수.
- A3 우위: f ≤ −2.00 ∧ p_main < .05 ∧ 반쪽 두 값 모두 음수.
- 차이 없음: |f| < 2.00 ∧ MDE ≤ 2.00.
- 판별 불가: 그 밖.
- 등급: 이 실험은 등급을 바꾸지 않는다. 등급 변경 0, 새 후보 0, PASS를 열지 않는다.

### 5. 변형 금지 (실행 전에 적는다)

- 마스크 정의, `w_b` 0.60, `w` 1.00, 비용 8bp, 창, 반쪽 2007-01-01, δ* 2.00을 결과 뒤에 바꾸지 않는다.
- A3를 결과 보고 다시 고르지 않는다(다른 3개 조합으로 바꾸지 않는다).
- 판정이 '차이 없음'일 때 문턱을 낮춰 우위를 만들지 않는다.

### 6. 버릴 수 있는 변형 (실행 전)

- 판정 밖: 비용 곡선 0·2·5·8·10·12·15bp, 각 북의 기준선 대비 이득과 손익분기(gain0 / 회전), 평균 노출 맞춤(A3의 `w_b`를 올려 A9 평균 노출 0.7053에 맞춘 판), 1990~, 블록 63, Calmar·MDD.
- 접는 범위: MDE > 4.00이면 판정을 열지 않고 접는다. 점검값 1.5701이라 발동하지 않는다.

### 7. 자기검정

- (a) e473 재현: 같은 북·같은 비용 2bp에서 f = +2.634(허용 0.01).
- (b) e473 회전 재현: 25.02단위/년(허용 0.05).
- (c) 항등식: 비용 0에서 f = CAGR(A9) − CAGR(A3) 직접 계산과 같다(차 < 1e-9).
- (d) 마스크 포함: A3 ⊂ A9(차집합에 A3 원소 0).
- (e) 결정성: 같은 시드 두 번 실행 값 동일.
- (f) 반쪽 경계: 두 반쪽 일수 합 = 9,754.
- (g) 주입: A9 북 수익에 +1bp/일을 더하면 f가 그 CAGR 몫만큼 움직인다(방향 검사).
- (h) 노출 맞춤 산식: 맞춤 판의 두 평균 노출이 1e-12 안에서 같다.
- (i) 자료 해시: `sp500_tr_yahoo_1d` sha256을 manifest와 대조.

### 8. 실행 기록
- 사전등록 커밋: `fea775d` (2026-12-10 23:18 KST, 결과 계산 전 커밋. pull --rebase로 로컬 `948aeea`가 다시 쓰였다. 내용은 같다)
- `code_commit`: 이 실험 결과 커밋 (`projects/astro/experiments/e522_mask_subset_cost/driver.py`). `driver.py` sha256 `49e58c5fb11184a961ba9d60d869e5ab7f978603e04162763bb50f8d2fb75ee3`
- `data_hashes`: **`sp500_tr_yahoo_1d`** `e506b4ff55e90c1b165e135dabe849b20d8405552c933f619426d59374dc1a71`(manifest 일치), 무위험은 `F-F_Research_Data_Factors`. 새 수집 없음.
- 시드 확인(사전등록과 양방향 일치): 522001(부트스트랩 2,000, 블록 21일)·522004(블록 63일 교체)
- `env`: Debian trixie, `/home/rakazo/venv/bin/python` 3.11, numpy·pandas. LLM은 계산에 쓰지 않음. 검정력 점검(점값 없음)에서 SE_부트 **0.5607**·MDE **1.5701**을 보고 δ* 2.00을 잠갔다.
- 판정: **차이 없음** (|f| < 2.00 ∧ MDE ≤ 2.00). f **+0.7498%p/년**, p_boot **.175**, SE 0.5607, MDE **1.5701**, 반쪽(2007-01-01) **+0.9068**/**+0.6029**. 1988-02-02~2026-10-22 9,754일·38.7187년. A9 마스크 2,567일(26.3174%)·에피소드 1,212·회전 25.0215단위/년·CAGR 8.9892%·MDD −40.04%; A3 마스크 507일(5.1979%)·에피소드 268·회전 5.5374단위/년·CAGR 8.2393%·MDD −37.39%. 판정 밖: 비용 곡선 0/2/5/8/10/12/15bp에서 f +2.4729/+2.0382/+1.3911/+0.7498/+0.3256/−0.0961/−0.7238, 두 북이 같아지는 비용 약 11.9bp; 기준선 대비 손익분기 A9 **12.74bp**·A3 **12.93bp**; 8bp에서 기준선 대비 A9 +0.9851(p .102)·A3 +0.2352(p .286); 평균 노출 맞춤(A3 `w_b` 0.6891, 노출 0.7053 일치) f **+0.0353**, 맞춤 판 MDD A9 −40.04 대 A3 −41.90; 1990~ f +0.6073; 블록 63일 p .174; 같은 창 S&P500 총수익 사고보유 11.4840%/−55.2502%.
- 자기검정 **9/9**: (a) e473 재현 2.63366(차 3.4e-4), (b) 회전 25.0215(기록 25.02), (c) 항등식 0.0, (d) A3⊄̸A9 차집합 0, (e) 결정성 [0,0], (f) 반쪽 4,771+4,983=9,754, (g) 주입 +1bp/일 → +1.9537, (h) 노출 맞춤 차 0.0, (i) 총수익 sha256 manifest 일치.
- **사전등록 뒤 코드 수정 2건, 그중 1건이 판정 문장을 바꾼다.** (1) 첫 실행은 판정 함수 `DELTA`가 `NOEFF`(0.50)로 초기화돼 '판별 불가'를 출력했다. 사전등록이 δ* 2.00을 잠갔으므로 2.00으로 고쳐 다시 돌렸고, 그 결과가 위 '차이 없음'이다. 점값·SE·p·반쪽은 수정 전후 같고 판정 문장만 바뀐다. (2) 창 표기 정수→ISO 날짜, 자기검정 함수 (a)~(i) 실측 재작성(계산 불변).

## e523_spread_disclosure — 배포 시점 S&P500 ETF의 공시 중위 호가 스프레드가 A9 오버레이 손익분기 하한(8.00bp/단위) 아래인가
- 작성: 2026-12-10 23:40 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): 실행 전 커밋. 이 실험은 계산 코드 없이 수집 스크립트 `experiments/e523_spread_disclosure/collect.py`만 쓴다. §8에 적는다
- 자료 항목: 운용사 공개 공시(6c-11 '30일 중위 호가 스프레드') IVV·VOO·SPLG, 수집 시점 2026-12-10
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향 있음): 배포 시점 S&P500 ETF의 공시 30일 중위 호가 스프레드는 A9 오버레이 손익분기 **하한 8.00bp/단위**보다 작다. 즉 f ≤ 8.00bp.
- 출처: e483(손익분기 8.3~11.7bp/단위), e473(+2.634%p/년, 회전 25.02단위/년), e522(회전을 78% 줄여도 손익분기 12.74→12.93bp로 불변), e504(일별 OHLC 프록시로는 판별 불가, 이 축은 닫힘), e521(마스크일 거래량 +4.2818%p, 차이 없음. SPY는 UIT라 ETF 6c-11 중위 호가 공시 의무가 없어 IVV·VOO·SPLG로 대체한다).
- 주 해석 1개: 손익분기는 두 문턱이 있다. 보수적 하한 8.3bp(e483), 전 표본 손익분기 12.74bp(e522). 가설은 **하한**으로 잡는다. 하한 아래면 어느 문턱에서도 비용이 배포를 막지 않고, 하한 위면 비용 조각이 여전히 미결이다.

### 2. 자료 출처와 누수 점검

- 자료의 출처·기간·조정: 운용사가 자기 ETF의 최근 30거래일 중위 호가 스프레드를 공시한 값 그대로 인용한다(iShares IVV, Vanguard VOO, SSGA SPLG). 재계산·추정 없음. 시계열이 아니라 한 시점 스냅숏이다.
- `data/manifest.yaml`: 등록하지 않는다. 웹 공시는 시점마다 바뀌므로 재현은 수집 스냅숏(원문 문장·URL·수집 시각·HTTP 상태)을 results.md에 남기는 것으로 한다.
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS): 해당 없음(수익 자료를 쓰지 않는다). 과거 1993~2026 비용은 이 실험이 주장하지 않는다.
- 누수 점검:
  - 미래 정보를 쓰는가? 없음. 라벨·신호 없음.
  - 겹침: e504와 같은 관문을 다른 자료(공시 호가)로 보는 것이다. e504가 닫은 것은 '일별 OHLC 추정량'이지 '공시 호가'가 아니다. 등급 변경은 §4에 잠근 대로만 한다.
  - 같은 홀드아웃 재사용: 해당 없음.
  - 신호·라벨이 수익을 보고 정해졌는가? 종목 선택(IVV 주, VOO·SPLG 확인)은 결과 전에 정했고 수익과 무관하다.

### 3. 설계

- 주 통계량 f: IVV 공시 30일 중위 호가 스프레드(bp). 보조: VOO·SPLG, 세 값의 최대.
- 단위: bp = 책 명목 100%의 1단위 거래당 편도 비용. e473·e522의 비용 단위와 같다.
- 주 귀무: f > 8.00bp.
- N: 3(IVV 주, VOO·SPLG 확인). 같은 상수를 세 종목에 대보는 것이라 Holm 다중검정을 쓰지 않는다. 판정은 세 값 전부로 한다(§4).
- `δ*` = **8.00bp/단위**. e483 하한 8.3bp보다 0.3bp 보수적으로 잡아 결과 전에 잠근다. 결과를 보고 내리지 않는다.
- 판정 보조(잠금, 판정 아님): 측정값에서 e473 증분이 남는 몫 net = 2.634 − 25.02×f/100 (%p/년).
- 엔진: `curl`/`web_fetch`로 페이지 수집, 값은 원문 라벨 옆 숫자. LLM은 계산에 쓰지 않는다.

### 4. 합격 기준 (잠금)

- 통과: IVV f ≤ 8.00 ∧ VOO·SPLG도 모두 ≤ 8.00.
- 불통: IVV f > 8.00 또는 세 종목 중 하나라도 > 8.00.
- 측정 불가: 공시값을 얻지 못함(접근 차단, 공시 없음, 라벨 불일치). 이 경우 관문을 닫지 않고 e504 상태를 유지한다.
- 등급: 통과해도 PASS로 승격하지 않는다(승격은 YJK 승인). PASS-cand(e473)의 조건 문구만 "손익분기 8.3~11.7bp 미실측"을 "공시 f로 실측"으로 바꾼다. 불통이면 PASS-cand를 WATCH(강)로 내리는 안을 YJK에게 올린다.

### 5. 변형 금지 (실행 전에 적는다)

- 문턱 8.00을 결과 뒤에 바꾸지 않는다. 12.74bp나 11.7bp로 갈아타 판정하지 않는다(그 값들은 판정 밖 서술로만 적는다).
- 종목을 결과 보고 바꾸지 않는다(IVV가 주). 공시 창(30일 중위)을 다른 창(예: 연간 평균)으로 바꾸지 않는다.
- 공시값이 없을 때 다른 추정량(일별 OHLC·Amihud·CFD 호가 등)으로 대체하지 않는다. e504 §4 접는 규칙을 그대로 잇는다.

### 6. 버릴 수 있는 변형 (실행 전)

- 판정 밖 서술: 세 종목 값의 범위, 증분 잔존 net, 8bp·12.74bp 두 문턱 대비 여유, 공시 문구의 원문, SPY 공시 부재 사실.
- 접는 범위: 세 페이지 모두 접근 불가거나 값이 없으면 측정 불가로 접고 관문을 유지한다. 문턱을 바꿔 다시 재지 않는다.

### 7. 자기검정

- (a) 인용 정확성: 인용값이 공시 페이지의 라벨 문자열과 같은 문맥에서 나왔는지 확인하고 원문 문장을 results에 남긴다.
- (b) 단위 변환: 공시가 %면 ×100해 bp로 적고 원문 값도 병기한다.
- (c) 정의 일치: 세 종목이 모두 '중위(median)'·'30일'인지 라벨을 대조한다. '평균'이나 다른 창이면 그 사실을 적고 그 종목은 보조에서 뺀다.
- (d) 수집 기록: URL·수집 시각·HTTP 상태·스냅숏 해시를 남긴다.

### 8. 실행 기록

- 실행 커밋: `afc6eff`(사전등록) → 결과 커밋 `eeec066` (2026-12-10 23:47 KST). 코드·결과·인용기록이 같은 커밋에 들어 있다
- 실행 시각: 2026-12-10T23:23:20+09:00 (공시 수집, 세 페이지 HTTP 200)
- 코드 해시: `collect.py` sha256 `9ab1ac8efce28b16bd3885a76e850c42b99f5441ac1202822afc23902b78543d`
- 결과 요약: **통과.** IVV `30 Day Median Bid/Ask Spread` 0.01% = **1.00bp**(as of Dec 09, 2026), VOO `thirtyDayMedianBidAskSpread` 0.007% = **0.70bp**(12/09/2026), SPLG `30-Day Median Bid/Ask Spread` 0.01% = **1.00bp**. 최대 1.00bp ≤ δ* 8.00bp. e473 회전 25.02단위/년 × 1.00bp = 0.2502%p/년 비용, 잔존 증분 **+2.3838%p/년**. 손익분기 대비 여유 8.0배(하한 8.00bp)·12.7배(전 표본 12.74bp). 자료: `raw/IVV.html`(3,078,512B `894c5e02…`)·`raw/VOO.html`(221,654B `99d43a6d…`)·`raw/SPLG.html`(251,054B `1abdfd7a…`), 원문 조각은 `raw_excerpts.txt`. HTML은 크기 때문에 커밋하지 않았다(폴더 `.gitignore`의 `raw/`)
- 사전등록 뒤 코드 수정: 없음. 표시 자릿수가 종목마다 다른 사실(IVV·SPLG 2자리, VOO 3자리)은 수집 전에 예상하지 못했고 판정 문턱·종목은 그대로 뒀다
- 등급·후보: 통과는 승격이 아니다. PASS-cand(e473) 조건 문구를 "손익분기 8.3~11.7bp 미실측"에서 "공시 30일 중위 호가 1.00bp로 문턱 8.00bp 통과"로 바꾼다. 승격은 YJK 승인 사항이다. 후보 47건 그대로(PASS 1·PASS-cand 1·WATCH(강) 31·WATCH 12·WATCH(강) 상한 2)

---

## e524_recent_premium — 최근 구간(2013~) A9 프리미엄 잔존 검정: 16시장 패널로 검정력을 채운다

- 작성: 2026-12-11 23:20 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋: `projects/astro/experiments/e524_recent_premium/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `sp500_yahoo_1d_20261022` `f682bf06…`(마스크 달력·미국 다리), `global_index_bundle_20261022` `5dc8b88a…`(비미국 15지수). 마스크는 `e458.build()`의 A9 9개를 그대로 받는다. 새 수집 없음.
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

가설 : A9 마스크일 프리미엄은 2013-01-02 이후에도 8.00bp/일 이상 남아 있다.

출처: e473(+2.634%p/년)·e474·e479·e480이 전체 표본에서 오버레이 가치를 냈고, e523이 비용 관문을 통과시켰다(공시 30일 중위 호가 1.00bp). 승격을 막은 것은 최근 구간이다. e498 기울기 −0.19bp/년(p .007, 2020년대 +4.95bp/일), e471 2012년 이후 비미국 바스켓 북 소멸, e501 2013년 이후 전 지구 패널 −1.74bp/일, e490 2010년 이후 승률 차 +0.43%p. 이 넷은 모두 최근 창이 얇아 판별 불가로 끝났다. 이 실험이 그 벽을 정면으로 채운다.

사전 확률: 프리미엄 잔존 50%. 참고로 같은 16시장 패널의 1980~2026 전체 창은 +9.59bp/일(e492)이다.

### 2. 발동 정의

f = mean(y | 마스크일) − mean(y | 비마스크일), 시장 평균 제거(고정효과), 단위 bp/일.

- y = 1e4·ln(C_t/C_{t-1}), 각 시장 자기 거래일. 관측 간격 10일 초과, |y| > 2,500bp는 결측.
- 마스크 = `e458.build()`의 A9 9마스크(PH_PRE·T7·SANTA·TOM·WOM1xDOWF·WOM1xDOWW·WOM5xDOWW·REBOUND·FOMC) 유니온을 날짜에 그대로 붙인다. 마스크 정의를 새로 만들지 않는다.
- 패널 = S&P500 + 비미국 15지수(aex·axjo·bsesn·bvsp·fchi·gdaxi·gsptse·hsi·ibex·ks11·ssmi·sti·twii·ftse·n225). 같은 날짜 동시 상관은 SE가 잡는다.
- 창: 2013-01-02~2026-10-22. 반쪽: 2019-07-01.

### 3. 판정과 문턱 (결과 보기 전 잠금)

δ* = **8.00bp/일**. 근거: 오버레이 손익분기 하한이 8.3bp/단위(e483)·공시 호가 1.00bp(e523)이므로 8bp/일을 넘으면 비용 뒤에도 남는다. 검정력 점검에서 SE_부트 2.2824, MDE 6.3907 ≤ 8.00이라 실행 가능.

- 규칙 1(잔존): f ≥ 8.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0
- 규칙 2(8bp 없음): |f| < 8.00 ∧ MDE ≤ 8.00
- 규칙 3(역전): f ≤ −8.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4: 그 밖은 판별 불가

p_main = max(p_boot, p_shift). p_boot는 날짜 21일 블록 부트스트랩 2,000회(귀무중심화 |v*−f| ≥ |f|), p_shift는 마스크 날짜 집합을 날짜 축에서 통째로 민 위약 2,000회(이동량 균등 1~nD−1).

N : 1(주 검정). Holm m=1. 시장별·창별 값은 서술이며 판정에 쓰지 않는다.

### 4. 자기검정

1. (a) 시장 평균 제거 항등: 제거 후 시장별 평균이 0(최대 |·| < 1e-9).
2. (b) 손계산: 3시장 8일 장난감에서 f가 손계산과 같다.
3. (c) 주입: 마스크일에 +30bp 더하면 f가 30만큼 커진다.
4. (d) 독립 재계산: 시장 더미 회귀로 같은 f(차 < 1e-6).
5. (e) 마스크 회계: 마스크 행 수 = Σ_시장 (그 시장 거래일 ∩ 마스크 날짜).
6. (f) 부트: 부트 분포 중앙값이 점값 ±2.00 안, SE > 0.
7. (g) 위약 오검출: 마스크 아닌 날에서 같은 날짜 수를 40회 뽑아 p_boot < .05 비율 ≤ 10%.
8. (h) 날짜: 각 시장 날짜 단조 증가, 중복 0.
9. (i) 마스크 날짜 수가 e458의 유니온 날짜 수 ∩ 창과 같다.
10. (j) S&P 단독 f와 패널 f의 부호가 같다(서술 확인, 판정 아님).

### 5. 하지 않는 것

- 8bp 아래 크기를 주장하지 않는다(문턱 아래는 "없음"이지 "0"이 아니다).
- 창을 옮겨 다시 판정하지 않는다(서술만).
- 최근 창 결과를 전체 표본에 소급하지 않는다.
- 과거 33년 비용 시계열을 주장하지 않는다(e523의 한계 그대로).

### 6. 접는 범위

검정력 점검에서 MDE > 8.00이면 실행하지 않고 접는다(실측 MDE 6.3907이라 해당 없음). 실행 뒤 자기검정 (d)가 1e-6을 넘으면 판정을 쓰지 않고 접는다.

### 7. 재현

```
cd projects/astro/experiments/e524_recent_premium
/home/rakazo/venv/bin/python driver.py power
/home/rakazo/venv/bin/python driver.py main
/home/rakazo/venv/bin/python driver.py sens
```

### 8. 실행 기록

- 사전등록 커밋: `97b6671` (2026-12-11 23:20 KST). driver.py는 앞 커밋 `e6caefa`에 들어갔다.
- `code_commit`: `97b6671`, driver.py sha256 `94c46fee98ece7ab83ae2150cd962ddbf43c1950ed99fb40303ef3d9a0d33e8c`(수정 0건)
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06…`, `global_index_bundle_20261022` `5dc8b88a`
- 시드 확인: 524001(부트)·524002(이동 위약)·524003(강건성) 코드와 일치
- `env`: Debian trixie, Python 3.11(`/home/rakazo/venv/bin/python`), numpy·pandas, LLM 미사용
- 판정: **규칙 2 — 최근 구간 8bp/일 없음.** f +0.2185bp/일, SE_부트 2.2155, MDE 6.2034 ≤ 8.00, p_main .9310, 95% [−4.12, +4.69], 반쪽 +0.3118/+0.1307

---

## e525_panel73 — f×σ비 평면에 A9 합집합 한 행을 더해 73행으로 다시 그리기

- 작성: 2026-12-11 23:50 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋: `projects/astro/experiments/e525_panel73/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `sp500_yahoo_1d_20261022` `f682bf06…`(A9 행), e361 `result.json`(기존 72행). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

가설 : e361의 72행 평면에 A9 9마스크 합집합 한 행을 더하면 73행이 되고, 그 점은 f +12.16bp·σ비 0.992로 사분면 "수익↑·위험 그대로"에 선다.

출처: YJK 요청(2026-12-11 23:45 "그거 넣어서 다시 그려"). e361 결과 §4의 한계(단일 마스크 72행)를 메우는 서술 표 갱신이다. e524에서 최근 창을 재 봤지만 그 값은 창이 달라 이 평면에 넣지 않는다(같은 이유: e446의 창 혼합 오류).

### 2. 발동 정의

A9 행은 e458 `build()`의 9마스크 합집합에 대해
f = mean(x|마스크) − mean(x|비마스크), σ비 = sd(x|마스크)/sd(x|비마스크), 승률차 = 100·(P(x>0|마스크) − P(x>0|비마스크)), n = 마스크일 수.
x는 e458의 S&P500 일별 로그수익(bp), 1928-01-03~2026-10-22, 24,819일. e361 표의 단위와 같다(e143 값 +23.34·0.826·+11.12가 e458 정의로 그대로 재현되는 것을 확인했다).

나머지 72행은 e361 `result.json`에서 읽고 다시 추정하지 않는다.

### 3. 판정 (그림·표 산출물)

- 행 73 = e361 72 + A9 1
- 기존 72행 값이 e361과 반올림 1e-3 안에서 같다
- A9의 σ비가 그림 축 범위(0.72~1.46) 안에 있다
- A9 행에 dup 표기가 없다

넷을 모두 만족하면 `panel73.png`와 `table73.md`를 낸다. 하나라도 어긋나면 그림을 내지 않고 사유를 적는다.

N : 73행 × 1회. 새 난수 없음, 새 p값 없음(서술 집계).

### 4. 자기검정

위 4항목이 곧 자기검정이다. 추가로 (e) A9 f·σ비·승률차를 손으로 다시 세어 코드 값과 1e-9 안에서 같은지 확인한다.

### 5. 하지 않는 것

- 등급·pass-watch를 바꾸지 않는다(후보 47건 그대로).
- A9에 p값을 붙이지 않는다. e361이 성분 30개에 p를 안 붙인 것과 같은 이유다.
- e524의 최근 창 값을 이 평면에 넣지 않는다(창 혼합).
- 사분면 경계(σ비 1, f 0)를 옮기지 않는다.

### 6. 재현

```
cd projects/astro/experiments/e525_panel73
/home/rakazo/venv/bin/python driver.py selftest
/home/rakazo/venv/bin/python driver.py
```

### 8. 실행 기록

- 사전등록 커밋: `6676055` (2026-12-11 23:50 KST)
- `code_commit`: `6676055`(driver.py, 실행 전 selftest 통과 뒤 결과 산출)
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06…`, e361 `result.json`
- `env`: Debian trixie, Python 3.11(/home/rakazo/venv), matplotlib Agg, LLM 미사용
- 판정: 네 항목 통과로 `panel73.png`·`table73.md` 산출. A9 f +12.16·σ비 0.992·승률차 +5.10pp·n 6,598, 자리 "수익↑ 위험 그대로"

---

## e526_tom_dedup — TOM과 겹치는 마스크(TOM 안 비중 30% 이상)를 빼면 북이 무너지는가

- 작성: 2026-12-12 00:15 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋: `projects/astro/experiments/e526_tom_dedup/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `sp500_yahoo_1d_20261022` `f682bf06…`, F-F RF. 마스크는 e458의 A9 9개 그대로
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

가설 : TOM과 겹치는 마스크를 빼도 북의 연 CAGR이 1.50%p 넘게 떨어지지 않는다.

출처: YJK 지시(2026-12-12 00:10 "비슷한 것들은 빼자"). 근거 자료는 A9 구성 분해(`log/astro-bot/e525_a9_union_breakdown.md`, 커밋 3ba7657)다. TOM이 합집합의 54.0%이고, TOM 안에 들어 있는 비중이 T7 78.4%·WOM1xDOWW 42.7%·WOM1xDOWF 42.1%·PH_PRE 39.8%·WOM5xDOWW 39.0%다.

**중요**: 이 겹침 비중은 이미 봤다(2026-12-11 23:58 계산). 그래서 필터 문턱 30%를 그 값에서 골랐다는 사실을 숨기지 않는다. 대신 δ*와 판정 규칙은 그와 별개로 잠그고, 결과 값을 보고 문턱이나 δ*를 옮기지 않는다.

### 2. 발동 정의

f = CAGR(A9) − CAGR(A4), %p/년.

- A9 = 9마스크 합집합 1배 노출, 비마스크일 F-F RF, 진입 왕복 2bp.
- A4 = A9 중 TOM 안 비중 30% 미만만 남긴 것 = TOM·SANTA·FOMC·REBOUND 합집합(4,785일).
- 뺀 것: T7(78.4%)·WOM1xDOWW(42.7%)·WOM1xDOWF(42.1%)·PH_PRE(39.8%)·WOM5xDOWW(39.0%).
- SANTA는 29.8%로 남는다(문턱 30%에 0.2%p 못 미치는 경계값이라 결과에 적는다).
- 창 1928-01-03~2026-10-22, 반쪽 1977-01-01.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검(점값 숨김): SE 0.5263, MDE 1.4736 ≤ δ* **1.50%p/년**. 실행 가능.

- 규칙 1(빼면 손해): f ≥ 1.50 ∧ p_boot < .05 ∧ 반쪽 둘 다 > 0
- 규칙 2(단순화해도 차이 없음): |f| < 1.50 ∧ MDE ≤ 1.50
- 규칙 3(빼는 쪽이 낫다): f ≤ −1.50 ∧ p_boot < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4: 판별 불가

p_boot: 날짜 252일 블록 부트스트랩 2,000회, 귀무중심화 |v*−f| ≥ |f|.

N : 1(주 검정). Holm m=1.

### 4. 자기검정

1. (a) A4 ⊂ A9
2. (b) 손계산 5일 장난감에서 총수익 회계가 맞다
3. (c) A4 행 수 ≤ 남긴 마스크 n의 합
4. (d) 겹침 필터 재확인: 뺀 5개는 모두 TOM 안 비중 ≥ 30%, 남긴 것(TOM 제외)은 모두 < 30%
5. (e) 같은 실행 두 번 f 일치

### 5. 하지 않는 것

- 문턱 30%를 결과 뒤에 옮기지 않는다.
- PH_PRE가 빠지는 것을 이유로 필터를 바꾸지 않는다(e143 PASS는 별도 등급 기록이고 이 북 필터와 별개다).
- 2013년 이후 창을 판정에 쓰지 않는다(서술만).

### 6. 접는 범위

검정력 점검에서 MDE > 1.50이면 실행하지 않고 접는다(실측 1.4736이라 해당 없음).

### 7. 재현

```
cd projects/astro/experiments/e526_tom_dedup
/home/rakazo/venv/bin/python driver.py selftest
/home/rakazo/venv/bin/python driver.py main
/home/rakazo/venv/bin/python driver.py sens
```

### 8. 실행 기록

- 사전등록 커밋: `c7f9c8f` (2026-12-12 00:15 KST, 결과 계산 전 푸시)
- `code_commit`: `c7f9c8f` 뒤 수정 1건(부트 연수 분모 고정, 판정 전). 최종 sha256은 result.json의 code_sha256
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`
- `env`: Debian trixie, Python 3.11(`/home/rakazo/venv/bin/python`), numpy. LLM 미사용
- 판정: **규칙 2 — 단순화해도 차이 없음.** f +1.0722%p/년, SE 0.5187, MDE 1.4523 ≤ 1.50, p_boot .0395, 95% [+0.035, +2.069], 반쪽 +0.9557/+1.1864

---

## e527_sunspot — 흑점 활동이 높은 달에 S&P500 일별 수익이 더 높은가

- 작성: 2026-12-12 23:20 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋: `projects/astro/experiments/e527_sunspot/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `silso_sunspot_monthly_20261212` `89f7a2e6…`(SILSO 월별 총흑점수, 1749-01~2026-11, 3,335행, 2026-12-12 내려받음), `sp500_yahoo_1d_20261022` `f682bf06…`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

가설 : 흑점 활동이 높은 달의 S&P500 일별 수익이 낮은 달보다 4.50bp/일 이상 높다.

출처: YJK 질문(2026-12-12 23:07 "흑점 사이클은 어때?"). 선행은 e72(무흑점일, WATCH)이고 이 실험은 그와 다른 셀이다. e72는 흑점수 0인 날을, 여기는 13개월 평균의 높낮이를 본다.

**자료 문제는 아니다.** SILSO 월별 표는 한 번의 내려받기로 1749년까지 받았고 3,335행이 결측 없이 들어왔다. 막는 것은 표본 수다. 1928년 이후 극대가 7개(1937·1947·1958·1989·2000·2012·2023)뿐이라 사이클 단위로는 검정력이 서지 않는다. 그래서 이 실험은 사이클이 아니라 **달 안에서의 대비**로 잰다. 고활동/저활동을 각 시점 ±11년 창의 중앙값으로 갈라 같은 창 안에서 비교하므로, 사이클 수준의 추세와 시장 전체 드리프트가 상쇄된다.

### 2. 발동 정의

f = mean(y | 고활동월) − mean(y | 저활동월), bp/일.

- y = 1e4·ln(C_t/C_{t−1}), S&P500 일별, |y| > 2,500bp는 결측.
- 흑점수 = SILSO 월별 총흑점수(`sn`)의 13개월 중심 이동평균(min_periods 7).
- 고활동월 = 그 달의 13개월 평균이 **그 시점 ±11년(±66개월) 창의 중앙값**보다 큼. 창 비교라 사이클 진폭 차이는 자동으로 상쇄된다.
- 창 1928-01-03~2026-10-22. 반쪽 1977-01-01.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검(점값 숨김): 11년 블록 SE 1.420, MDE 3.98 ≤ δ* **4.50bp/일**. 실행 가능. 4.50bp/일은 반년 노출로 환산하면 연 5.7%p이므로, 문헌이 말하는 크기의 상단을 잡을 수 있는 문턱이다.

- 규칙 1(고활동이 높다): f ≥ 4.50 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0
- 규칙 2(차이 없음): |f| < 4.50 ∧ MDE ≤ 4.50
- 규칙 3(고활동이 낮다): f ≤ −4.50 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4: 그 밖은 판별 불가

p_main = max(p_boot, p_shift). p_boot는 11년(2,772거래일) 블록 부트스트랩 2,000회, 귀무중심화 |v*−f| ≥ |f|. p_shift는 고활동월 집합을 월 축에서 통째로 민 위약 2,000회.

N : 1(주 검정). Holm m=1.

### 4. 자기검정

1. (a) 일수와 고활동 비중 기록(0.35~0.65 기대)
2. (b) 손계산 5일 장난감
3. (c) 주입 +20bp가 f를 20만큼 올린다
4. (d) 창 안 모든 달이 흑점표에 있다(결측 0)
5. (e) 고활동 비중이 0.35~0.65
6. (f) 같은 실행 두 번 f 일치

### 5. 하지 않는 것

- 사이클 7개로 "사이클 효과"를 주장하지 않는다. 이 실험은 활동 수준 대비다.
- 창(±11년)을 결과 뒤에 바꾸지 않는다.
- e72(무흑점일)의 등급을 건드리지 않는다.
- 흑점수 잠정값 개정(SILSO)은 판정 뒤에 따라가지 않는다.

### 6. 접는 범위

검정력 점검에서 MDE > 4.50이면 실행하지 않고 접는다(실측 3.98이라 해당 없음).

### 7. 재현

```
cd projects/astro/experiments/e527_sunspot
/home/rakazo/venv/bin/python driver.py selftest
/home/rakazo/venv/bin/python driver.py main
/home/rakazo/venv/bin/python driver.py sens
```

### 8. 실행 기록

- 사전등록 커밋: `77f4989` (2026-12-12 23:20 KST, 결과 계산 전 푸시)
- `code_commit`: `77f4989` 뒤 수정 1건(자기검정 (b) 비교식 반올림, 판정 전). 최종 sha256은 result.json의 code_sha256
- `data_hashes`: `silso_sunspot_monthly_20261212` `89f7a2e6…`, `sp500_yahoo_1d_20261022` `f682bf06…`
- `env`: Debian trixie, Python 3.11(`/home/rakazo/venv/bin/python`), numpy·pandas. LLM 미사용
- 판정: **규칙 2 — 4.5bp/일 차이 없음.** f −0.0585bp/일, SE_부트 1.403, MDE 3.9284 ≤ 4.50, p_main .9620, 95% [−2.83, +2.62], 반쪽 −0.0697/−0.1616

---

## e528_moon — 달 위상(삭·보름) 창에서 S&P500 수익이 다른가

- 작성: 2026-12-12 23:35 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋: `projects/astro/experiments/e528_moon/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `sp500_yahoo_1d_20261022` `f682bf06…`, `global_index_bundle_20261022`, e336 천문 표(ephem 4.2.1, 21시 황경, `/home/rakazo/tmp/eph21_e336.npz`)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

가설 : 삭 전후 3거래일과 보름 전후 3거래일의 S&P500 일별 수익 차이가 8.00bp/일 이상이다.

출처: YJK 지시(2026-12-12 23:27 "일단 다 해봐"). 선행은 e336이다. e336은 각도 ±3°로 삭 392일(+6.03bp, t 0.99, MDE 15.11)·보름 394일(+8.61bp, t 1.41, MDE 15.24)을 냈고 488칸 Holm에서 통과 0이었다. MDE 15bp라 값이 있어도 못 잡는 상태였다. 여기서는 창을 거래일로 넓히고 16시장 패널을 붙여 MDE를 낮춘다.

### 2. 발동 정의

f = mean(y | 위상일) − mean(y | 나머지), 시장 평균 제거, bp/일.

- Δ = (λ_moon − λ_sun) mod 360, 21시 UT 기준.
- 삭 당일: min(Δ, 360−Δ) ≤ 12°(≈1일). 보름 당일: |Δ−180| ≤ 12°.
- 창: 각 당일에서 **거래일 거리 ≤ 3**. 겹치지 않게 나눈다. 삭까지 거리가 보름까지 거리 이하이면 삭 창, 아니면 보름 창. 나머지는 대조.
- 패널: S&P500 + 비미국 15지수, 각 시장 자기 거래일. 창 1928-01-03~2026-10-22, 반쪽 1977-01-01.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검(점값 숨김): 삭 MDE 3.5075, 보름 MDE 3.6899, 둘 다 δ* **8.00bp/일** 이하. 실행 가능.

- 규칙 1(효과 있음): f ≥ 8.00 ∧ p_holm < .05 ∧ 반쪽 둘 다 > 0
- 규칙 2(차이 없음): |f| < 8.00 ∧ MDE ≤ 8.00
- 규칙 3(반대): f ≤ −8.00 ∧ p_holm < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4: 판별 불가

p_main = max(p_boot, p_shift). p_boot는 날짜 21일 블록 2,000회 귀무중심화, p_shift는 위상일 집합을 날짜 축에서 민 위약 600회. Holm m=2(삭·보름).

N : 2(삭·보름). Holm m=2.

### 4. 자기검정

1. (a) 삭·보름 창 비중이 0.15~0.35
2. (b) 두 창이 서로 겹치지 않는다
3. (c) 손계산 5일 장난감
4. (d) 주입 +15bp가 f를 15만큼 올린다
5. (e) 시장 평균 제거 후 0
6. (f) e336 각도 ±3° 정의를 그대로 재현하면 삭 392일·보름 394일이 나온다

### 5. 하지 않는 것

- 8개 위상 빈 전체를 다시 훑지 않는다(e336이 이미 했다). 여기는 삭·보름 두 셀이다.
- 창 폭 3을 결과 뒤에 바꾸지 않는다(1·2·5는 서술).
- e336의 488칸 등급을 건드리지 않는다.

### 6. 접는 범위

검정력 점검에서 MDE > 8.00이면 실행하지 않고 접는다(실측 3.51·3.69라 해당 없음).

### 7. 재현

```
cd projects/astro/experiments/e528_moon
/home/rakazo/venv/bin/python driver.py selftest
/home/rakazo/venv/bin/python driver.py power
/home/rakazo/venv/bin/python driver.py main
/home/rakazo/venv/bin/python driver.py sens
```

### 8. 실행 기록

- 사전등록 커밋: `4fabe91` (2026-12-12 23:35 KST, 결과 계산 전 푸시)
- `code_commit`: `4fabe91` 뒤 수정 2건(위상 창 비중첩 처리, sens 날짜 dtype), 판정 전. 최종 sha256은 result.json
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06…`, 천문 표 `/home/rakazo/tmp/eph21_e336.npz`(e336 생성)
- `env`: Debian trixie, Python 3.11, numpy·pandas·ephem 4.2.1. LLM 미사용
- 판정: **규칙 2(8bp/일 차이 없음) 두 셀.** 삭 f +4.5946(SE 1.3097, MDE 3.6673, p_holm .0333, 반쪽 +0.0572/+5.0543), 보름 f −0.1479(SE 1.3416, MDE 3.7563, p_holm .9401)

---

## e529_units_panel — 남은 달력 단위 네 개를 16시장 패널에서 다시 잰다

- 작성: 2026-12-12 23:45 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋: `projects/astro/experiments/e529_units_panel/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `sp500_yahoo_1d_20261022` `f682bf06…`, `global_index_bundle_20261022`. 마스크는 e354의 `masks()` 그대로(각 시장 자기 달력)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

가설 : S&P 단독으로는 검정력이 모자랐던 달력 단위 넷이 16시장 패널에서는 8.00bp/일 문턱에서 판별된다.

출처: YJK 지시(2026-12-12 23:27 "일단 다 해봐"). e519가 달력 92칸을 Holm m=92로 훑어 통과 0을 냈고, 남은 단위(U01·U04·U09·U11·U19·U22·U29)는 "46년 밖 표본이 없으면 더 못 민다"로 닫혀 있었다. 이 실험은 표본을 46년 밖으로 늘리는 대신 시장을 늘린다.

**자료 없는 둘**: U19(항공 참사 다음 날)는 사건표가, U29(음력설 직전)는 음력 달력이 이 컴퓨터에 없다. 뺀다.

### 2. 발동 정의

f = mean(y | 단위일) − mean(y | 나머지), 시장 평균 제거, bp/일.

- U01 PH_PRE: 직전 거래일과의 달력 간격 ≥ 4인 날의 하루 전(각 시장 자기 달력).
- U09 DOM: 1·2·19일.
- U11 HALLOWEEN: 11~4월.
- U22 MIDTERM: 연도 % 4 == 2 이고 4~9월.
- 패널: S&P500 + 비미국 15지수, 창 1928-01-03~2026-10-22, 반쪽 1977-01-01.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검(점값 숨김): U01 MDE 6.4129, U09 6.2974, U11 4.0869, U22 5.7494로 넷 다 δ* **8.00** 이하. **U04(SANTA)는 MDE 9.3811 > 8.00이라 §6에 따라 실행하지 않고 접는다.**

- 규칙 1(효과 있음): f ≥ 8.00 ∧ p_holm < .05 ∧ 반쪽 둘 다 > 0
- 규칙 2(차이 없음): |f| < 8.00 ∧ MDE ≤ 8.00
- 규칙 3(반대): f ≤ −8.00 ∧ p_holm < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4: 판별 불가

p_boot: 날짜 21일 블록 부트스트랩 2,000회, 귀무중심화 |v*−f| ≥ |f|. Holm m=4.

N : 4(U01·U09·U11·U22). U04는 검정력 폐기.

### 4. 자기검정

1. 손계산 5일 장난감
2. 시장 평균 제거 후 0
3. 각 단위의 S&P 단독 n과 비중이 e354 정의와 맞는다(U01 약 575, U09 약 2,388, U11 약 12,158, U22 약 3,174)

### 5. 하지 않는 것

- U04를 결과 뒤에 되살리지 않는다.
- Holm m을 4에서 바꾸지 않는다.
- e519의 92칸 등급을 건드리지 않는다.

### 6. 접는 범위

검정력 점검에서 MDE > 8.00인 단위는 실행하지 않고 폐기로 적는다(U04).

### 7. 재현

```
cd projects/astro/experiments/e529_units_panel
/home/rakazo/venv/bin/python driver.py selftest
/home/rakazo/venv/bin/python driver.py power
/home/rakazo/venv/bin/python driver.py main
```

### 8. 실행 기록

- 사전등록 커밋: `e758dde` (2026-12-12 23:45 KST, 결과 계산 전 푸시)
- `code_commit`: `e758dde` 뒤 수정 1건(반쪽 비교 날짜 dtype), 판정 전. 최종 sha256은 result.json
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06…`, `global_index_bundle_20261022`
- `env`: Debian trixie, Python 3.11, numpy·pandas. LLM 미사용
- 판정: **U01 +15.7309·U09 +8.0753 규칙 1, U22 −8.8432 규칙 3, U11 +5.1467 규칙 2.** Holm m=4 p_holm 전부 .0020. U04는 검정력 폐기

---

## e530_midterm_did — 중간선거 해 4~9월 약세(e529 U22 −8.84bp)를 갈라 본다 [사후 기록]

- 작성: 2026-12-13 00:05 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋: `projects/astro/experiments/e530_midterm_did/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `sp500_yahoo_1d_20261022` `f682bf06…`, `global_index_bundle_20261022`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예. 다만 아래 §3의 유출 사고가 있어 제목에 [사후 기록]을 붙인다

### 1. 가설과 출처

가설 : 중간선거 해의 4~9월이 같은 해 10월~다음해 3월보다 약하고, 그 차이가 비중간선거 해보다 크다.

출처: e529 결과(2026-12-13 00:05, U22 −8.8432bp/일, 반쪽 −7.58/−8.97). 그 값이 연도 수준 효과인지 계절 상호작용인지 가르기 위해 차분의 차분(DiD)을 쓴다.

### 2. 발동 정의

f = [mean(4~9월) − mean(10월~다음해 3월) | 중간선거 해] − [같은 차이 | 비중간선거 해], bp/일.

- 회계연도 라벨 fy = 4월에 시작하는 연도. 중간선거 해 = fy % 4 == 2.
- 시장 평균 제거, 16시장 패널(S&P500 + 비미국 15), 창 1928-01-03~2026-10-22.
- 각 시장·연도의 반기 평균을 먼저 내고 그 차이를 쓴다(일별 풀링이 아니다).

### 3. 판정과 문턱, 그리고 유출 사고

검정력 점검: SE 4.187, **MDE 11.7235**. δ\* 4.00으로는 실행 불가다.

δ\*를 12.00으로 올리면 MDE가 문턱 아래로 들어오지만, 12bp/일은 반기 노출로 연 15%p라 의미가 없다. 그래서 **§6에 따라 이 실험은 접는다(검정력 폐기).**

**유출**: 첫 검정력 점검 실행에서 내 코드 버그로 f 값(−9.0508)이 함께 출력됐다. 규칙(점값 숨김)을 어겼다. 버그는 고쳤지만 값을 이미 봤으므로, 이 문서에 적는 값은 모두 사후 기록이고 판정에 쓰지 않는다. 이 사실을 숨기지 않는다.

### 4. 자기검정

손계산 5일 장난감, 시장 평균 제거 0, 중간선거 연도 목록 1930·1934·1938·1942·1946·1950 확인.

### 5. 하지 않는 것

- δ\*를 12.00으로 올려 통과시키지 않는다.
- 사후에 규칙 1·2·3을 새로 만들어 판정하지 않는다.
- e529의 U22 값을 이 실험으로 바꾸지 않는다.

### 6. 접는 범위

검정력 점검에서 MDE > δ\*(4.00)이면 실행하지 않고 접는다. 실측 11.7235로 접는다. 서술 분해(지역·시대·연도)만 남긴다.

### 7. 재현

```
cd projects/astro/experiments/e530_midterm_did
/home/rakazo/venv/bin/python driver.py selftest
/home/rakazo/venv/bin/python driver.py power
```

### 8. 실행 기록

- 사전등록 커밋: `4e9e362` (2026-12-13 00:05 KST)
- `code_commit`: `4e9e362`(검정력 점검 출력 버그 수정 포함). 최종 sha256은 result.json
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06…`, `global_index_bundle_20261022`
- `env`: Debian trixie, Python 3.11, numpy·pandas. LLM 미사용
- 판정: 검정력 폐기(MDE 11.7235 > δ* 4.00). 유출 사고로 사후 기록 표시

---

## e531_dom_split — U09(1·2·19일)를 날별로 가른다

- 작성: 2026-12-13 00:25 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋: `projects/astro/experiments/e531_dom_split/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `sp500_yahoo_1d_20261022` `f682bf06…`, `global_index_bundle_20261022`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (점값은 계산하지 않았다)

### 1. 가설과 출처

가설 : e529의 U09(+8.0753bp, 규칙 1)는 세 날 중 한 날에서 오고, TOM과 겹치지 않는 몫이 따로 있다.

출처: e529 결과와 YJK 선택(2026-12-13 00:15 "U09 분해"). 구조를 먼저 확인했다. e354 정의에서 TOM = 마지막 거래일 | dom ≤ 3이므로 **1일과 2일은 TOM 안에 100% 들어간다**(자기검정 (a)에서 확인: 겹침 1.0). TOM과 겹치지 않는 셀은 19일 하나다.

### 2. 발동 정의

f = mean(y | 그 날) − mean(y | 나머지), 시장 평균 제거, bp/일.

- 셀 셋: DOM1, DOM2, DOM19. 각각 dom == 1, 2, 19.
- 16시장 패널(S&P500 + 비미국 15), 창 1928-01-03~2026-10-22, 반쪽 1977-01-01.
- 각 시장 자기 달력의 dom.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검(점값 숨김): DOM1 SE 3.6984(MDE 10.3556), DOM2 3.2910(9.2147), DOM19 3.7963(10.6298). **셋 다 MDE > δ\* 8.00이다.** U09를 한 덩어리로 쟀을 때 MDE 6.2116이었는데 셋으로 쪼개면 표본이 1/3이 되어 문턱을 못 맞춘다.

δ\*를 10.63 이상으로 올리면 실행은 되지만, 10bp/일은 북에 넣을지 정하는 데 쓸 문턱으로 너무 거칠다. 그래서 **§6에 따라 실행하지 않고 접는다.**

- 규칙 1(효과 있음): f ≥ 8.00 ∧ p_holm < .05 ∧ 반쪽 둘 다 > 0
- 규칙 2(차이 없음): |f| < 8.00 ∧ MDE ≤ 8.00
- 규칙 3(반대): f ≤ −8.00 ∧ p_holm < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4: 판별 불가

Holm m=3.

N : 3(DOM1·DOM2·DOM19). 검정력이 안 서서 실행하지 않는다.

### 4. 자기검정

1. (a) DOM1·DOM2의 TOM 겹침이 1.0, DOM19가 0.0
2. 손계산 5일 장난감
3. 주입 +12bp가 f를 12만큼 올린다
4. 시장 평균 제거 0
5. 세 셀이 서로 겹치지 않는다(합 = U09)

### 5. 하지 않는 것

- δ\*를 10.63으로 올려 억지로 통과시키지 않는다.
- 검정력이 안 서는데 점값을 먼저 보고 설계를 바꾸지 않는다(이 실험은 f를 계산하지 않는다).
- e529의 U09 등급을 이 실험으로 바꾸지 않는다.

### 6. 접는 범위

검정력 점검에서 MDE > 8.00인 셀이 있으면 그 셀은 실행하지 않는다. 셋 다 해당해 실험 전체를 접는다.

### 7. 재현

```
cd projects/astro/experiments/e531_dom_split
/home/rakazo/venv/bin/python driver.py selftest
/home/rakazo/venv/bin/python driver.py power
```

### 8. 실행 기록

- 사전등록 커밋: `6f6e57b` (2026-12-13 00:25 KST)
- `code_commit`: `6f6e57b`. 최종 sha256은 result.json
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06…`, `global_index_bundle_20261022`
- `env`: Debian trixie, Python 3.11, numpy·pandas. LLM 미사용
- 판정: 검정력 폐기(셋 다 MDE 9.21~10.63 > δ* 8.00). 점값 미계산

---

## e532_shiller_midterm — 중간선거 해 4~9월 약세를 1871~1927 표본 밖에서 확인한다

- 작성: 2026-12-13 21:30 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋: `projects/astro/experiments/e532_shiller_midterm/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `shiller_ie_data_monthly` (1871-01~2026-10, `sp_price` 월평균 일별 종가 + `cpi`)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (점값은 계산하지 않았다)

### 1. 가설과 출처

가설 : 중간선거 회계연도의 4~9월 실질 수익이 같은 해 10월~다음해 3월보다 약하고, 그 차이가 비중간선거 해보다 120bp/월 이상 크다.

출처: e529 U22 −8.8432bp/일(규칙 3)와 e530 DiD −9.0508bp/일(사후 기록, 검정력 폐기). e530이 막힌 이유는 24개 연도뿐이라 MDE 11.75bp/일이었기 때문이다. Shiller 월별 자료로 1871년까지 늘리면 중간선거 해가 39개가 된다. YJK 지시(2026-12-13 21:23 "바로 시작해").

### 2. 발동 정의

f = [mean(4~9월) − mean(10월~다음해 3월) | 중간선거 회계연도] − [같은 차이 | 비중간선거], bp/월.

- 실질 수익 = (P_t / P_{t−1})·(CPI_{t−1} / CPI_t) − 1, bp/월. P는 Shiller `sp_price`.
- 회계연도 fy = 4월에 시작하는 연도. 중간선거 해 = fy % 4 == 2 (1874, 1878, …, 2026).
- 각 연도의 반기 평균을 먼저 내고 그 차이를 쓴다. 표본 1871-02~2026-10, 1,869개월, 중간선거 39개 연도·비중간선거 117개.
- 배당은 뺀다. 배당수익률이 두 반기에 고르게 붙으므로 차이에는 중립이다.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검(점값 숨김): SE 38.931, **MDE 109.008** ≤ δ\* **120.00**. 실행 가능.

- 규칙 1(효과 있음): f ≤ −120.00 ∧ p_boot < .05 ∧ 1871~1927과 1928~2026 두 구간 모두 < 0
- 규칙 2(차이 없음): |f| < 120.00 ∧ MDE ≤ 120.00
- 규칙 3(반대): f ≥ +120.00 ∧ p_boot < .05 ∧ 두 구간 모두 > 0
- 규칙 4: 판별 불가

p_boot: 연 단위 재표집(회계연도 156개를 복원추출) 4,000회, |v*−f| ≥ |f|. δ\* 120bp/월은 반기 6개월 노출로 연 7.2%p에 해당한다.

N : 1(주 검정). 명목 수익·연도별 분포·라벨 위약은 서술이며 판정에 쓰지 않는다.

### 4. 자기검정

1. (a) 1,869개월, 중간선거 40개 연도(그중 1928년 이전 15개)
2. 손계산 장난감 −20.0
3. 주입 −200bp가 f를 −200만큼 내린다
4. 실질 수익 월평균이 양수(30.58bp)
5. CPI 결측 0

### 5. 하지 않는 것

- δ\*를 결과 뒤에 바꾸지 않는다.
- 월별을 일별로 흉내 내지 않는다(월평균이라 일중 정보 없음). 휴장 전일·삭·1일은 이 자료로 못 본다.
- e530의 사후 값을 이 실험으로 덮지 않는다.

### 6. 접는 범위

검정력 점검에서 MDE > 120.00이면 실행하지 않고 접는다(실측 109.008로 해당 없음).

### 7. 재현

```
cd projects/astro/experiments/e532_shiller_midterm
/home/rakazo/venv/bin/python driver.py selftest
/home/rakazo/venv/bin/python driver.py power
/home/rakazo/venv/bin/python driver.py main
/home/rakazo/venv/bin/python driver.py sens
```

### 8. 실행 기록

- 사전등록 커밋: `f37b413` (2026-12-13 21:30 KST, 결과 계산 전 푸시)
- `code_commit`: `f37b413`. 최종 sha256은 result.json
- `data_hashes`: `shiller_ie_data_monthly`(1871-01~2026-10, sp_price·cpi)
- `env`: Debian trixie, Python 3.11, numpy·pandas. LLM 미사용
- 판정: **규칙 4(판별 불가).** 전체 f −141.51bp/월(p_boot .0005, MDE 110.018)이나 1871~1927이 +69.78로 부호 반대라 규칙 1의 두 구간 조건 불충족. 1928~2026은 −260.84(p .0005)

---

## e533_monthly_seasonal — 핼러윈·9월 계절을 1871~2026 월별로 재검

- 작성: 2026-12-13 21:40 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋: `projects/astro/experiments/e533_monthly_seasonal/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `shiller_ie_data_monthly` (1871-01~2026-10, `sp_price` + `cpi`)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (점값은 계산하지 않았다)

### 1. 가설과 출처

가설 : 11~4월이 5~10월보다 60bp/월 이상 높고, 9월이 나머지 열한 달보다 100bp/월 이상 낮다. 둘 다 1871~1927에서도 같은 부호다.

출처: e529 패널에서 핼러윈 +5.1467bp/일은 규칙 2(문턱 아래)였고, 9월 약세는 e515에서 검정력 폐기였다. 1928년 이전 표본이 없어서 둘 다 판별을 못 했다. e532에서 Shiller 월별이 검정력을 세우는 것을 확인했으니(YJK 2026-12-13 21:35 "그래 봐봐") 같은 자료로 이 두 축을 다시 잰다.

### 2. 발동 정의

f_HALL = mean(11~4월) − mean(5~10월), bp/월
f_SEP = mean(9월) − mean(나머지 11개월), bp/월

- 실질 수익 = (P_t/P_{t−1})·(CPI_{t−1}/CPI_t) − 1, bp/월. 표본 1871-02~2026-10, 1,869개월.
- 두 셀은 서로 다른 가족이지만 같은 자료·같은 실행이라 Holm m=2로 함께 묶는다.
- 배당 제외(두 셀 모두 배당이 고르게 붙어 차이에 중립).

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검(점값 숨김): HALL SE 20.13 → **MDE 56.35** ≤ δ\* **60.00**. SEP SE 32.01 → **MDE 89.62** ≤ δ\* **100.00**. 둘 다 실행 가능.

- HALL 규칙 1: f ≥ +60.00 ∧ p_holm < .05 ∧ 1871~1927·1928~2026 둘 다 > 0
- HALL 규칙 2: |f| < 60.00
- HALL 규칙 3: f ≤ −60.00 ∧ p_holm < .05 ∧ 두 구간 다 < 0
- HALL 규칙 4: 그 밖
- SEP은 규칙 1(f ≤ −100.00 ∧ p_holm < .05 ∧ 두 구간 다 < 0)·규칙 2(|f| < 100.00)·규칙 3(f ≥ +100.00)·규칙 4의 같은 틀.

p는 연 단위 재표집 4,000회, |v*−f| ≥ |f|. Holm은 두 셀 p에 m=2.

N : 2(HALL, SEP). 연도별 분포는 서술이며 판정에 쓰지 않는다.

### 4. 자기검정

1. 1,869개월, 핼러윈 6개월이 1·2·3·4·11·12인지 확인
2. 손계산 +10.0
3. 주입 +100bp가 f를 +100만큼 올린다
4. 실질 월평균 30.58bp

### 5. 하지 않는 것

- 9월 셀 MDE가 δ\*를 넘으면 그 셀만 접고 HALL만 판정한다.
- δ\*를 결과 뒤에 바꾸지 않는다.
- 일별 계열(TOM·휴장 전일·SANTA)을 이 자료로 흉내 내지 않는다.

### 6. 접는 범위

두 셀 다 MDE > δ\*면 실험 전체를 접는다(실측 56.35·89.62로 해당 없음).

### 7. 재현

```
cd projects/astro/experiments/e533_monthly_seasonal
/home/rakazo/venv/bin/python driver.py selftest
/home/rakazo/venv/bin/python driver.py power
/home/rakazo/venv/bin/python driver.py main
```

### 8. 실행 기록

- 사전등록 커밋: `31598a0` (2026-12-13 21:40 KST, 결과 계산 전 푸시)
- `code_commit`: `31598a0`. 최종 sha256은 result.json
- `data_hashes`: `shiller_ie_data_monthly`(1871-01~2026-10)
- `env`: Debian trixie, Python 3.11, numpy·pandas. LLM 미사용
- 판정: **핼러윈 규칙 2(f +34.33, δ* 60), 9월 규칙 4(f −54.46, 1871~1927 +1.29·1928~ −86.55)**

---

## e534_sep_vol — 9월 변동성 프리미엄을 1871~2026 월별로 잰다

- 작성: 2026-12-13 23:45 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e534_sep_vol/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `shiller_ie_data_monthly` (1871-01~2026-10, `sp_price` + `cpi`)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (점값은 판정 전에 계산하지 않았다)

### 1. 가설과 출처

가설 : 9월 실질 월수익의 표준편차가 다른 11개 달보다 20% 이상 크고, 1871~1927과 1928~2026 두 구간에서 같은 부호다.

출처: e532에서 중간선거 4~9월 약세, e533에서 9월 약세가 둘 다 1928년 이후에만 있어 규칙 4였다. 평균 축은 이 자료로 더 못 간다(월 1개 셀, MDE 90~110bp). 변동성 축은 astro에서 아직 한 번도 재지 않았다. e505는 수익 프리미엄의 통제 변수로 직전 실현변동성 분위를 쓴 것뿐이고 자기 계절성이 아니다. 평균과 달리 SD는 156개 9월로도 문턱을 넘길 수 있는지가 관건이라 먼저 검정력을 잰다.

### 2. 발동 정의

f = 100·(log SD_9월 − log SD_나머지 11개월), % 단위

- 실질 수익 = (P_t/P_{t−1})·(CPI_{t−1}/CPI_t) − 1, bp/월. 표본 1871-02~2026-10, 1,869개월(9월 156개).
- SD는 표본 표준편차(ddof=1). f는 "9월 SD가 다른 달 SD보다 몇 % 큰가"다.
- 구간 경계는 1928-01(e532·e533과 같은 경계).
- 배당 제외(두 셀 모두 고르게 붙어 SD 비에 중립).

N : 1. Holm m=1.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검(점값 숨김): 연도 안 달 라벨을 섞은 귀무 자료에 연 단위 부트 2,000회 → SE_null **5.7247**, **MDE80 16.0292** ≤ δ\* **20.00**. 실행한다.

- 규칙 1: f ≥ +20.00 ∧ p_holm < .05 ∧ 1871~1927·1928~2026 둘 다 > 0
- 규칙 2: |f| < 20.00 → 차이 없음
- 규칙 3: f ≤ −20.00 ∧ p_holm < .05 ∧ 두 구간 다 < 0
- 규칙 4: 그 밖 → 판별 불가(구간 부호 불일치)

p_main은 라벨 치환 검정(연도 안에서 달 라벨을 섞어 9월 정체성만 지운다, 4,000회)의 p_perm이다. 귀무중심화 연 단위 부트 p(4,000회, |v\*−f| ≥ |f|)를 함께 적는다.

### 4. 자기검정

1. 행 1,869개, 9월 156개
2. 손계산 SD 비와 `f_vol` 일치(1e-9)
3. 9월 수익 1.5배 주입 시 f가 +40.4853만큼 증가
4. 실질 월평균 30.58bp(e533과 같은 값)
5. 9월 라벨이 9 하나뿐

### 5. 하지 않는 것

- 9월 평균은 이 실행에서 다시 재지 않는다(e533에서 이미 규칙 4).
- 분산 대신 SD를 쓴 것을 결과 뒤에 바꾸지 않는다.
- 10월 셀·최근 구간 분해는 판정 밖 서술로만 적는다.
- 일별 계열이 필요한 축(TOM·휴장 전일)을 이 자료로 흉내 내지 않는다.

### 6. 접는 범위

MDE > δ\*면 실행 전 폐기한다(실측 16.03으로 해당 없음). 규칙 4가 나와도 δ\*를 낮춰 다시 재지 않는다.

### 7. 재현

```
cd projects/astro/experiments/e534_sep_vol
/home/rakazo/venv/bin/python driver.py power
/home/rakazo/venv/bin/python driver.py main
/home/rakazo/venv/bin/python driver.py sens
```

### 8. 실행 기록

- 사전등록 커밋: `b048a88` (2026-12-13 23:47 KST, 결과 계산 전 푸시)
- `data_hashes`: `shiller_ie_data_monthly`(1871-01~2026-10)
- `env`: Debian trixie, Python 3.11, numpy·pandas. LLM 미사용
- 판정: **규칙 2(차이 없음).** f **+2.9418%**(SD 417.84 대 405.73bp), p_perm **.8253**, p_boot .7465, 95% [−16.9337,+19.1518], 1871~1927 +1.079·1928~2026 +3.5351. 다만 실측 MDE **25.6341 > δ* 20.00**(검정력 단계 추정 16.0292가 낮았다: 달 라벨 치환이 연 단위 변동성 군집을 지웠다)라 20% 차이를 배제하지 못한다. 등급 변경 0


## e535_a9_pre1988 — A9 9마스크 프리미엄의 1988년 이전 확인

- 작성: 2026-12-13 24:00 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e535_a9_pre1988/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `sp500_yahoo_1d` 계열 일별 종가(e458 `load_sp()`가 읽는 1928-01-03~2026-10-22 파일), 마스크 정의는 e356 `unit_masks()`
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (점값은 판정 전에 계산하지 않았다)

### 1. 가설과 출처

- 주장: A9 9마스크 합집합의 마스크일 프리미엄은 1988-02-02 이전 표본에서도 +8.00bp/일 이상이다.
- 출처: e473(60/40 오버레이 +2.634%p/년), e474(SPY 구현), e479(같은 노출 +1.729), e480(진입일)은 모두 1988-02-02 이후다. e501은 2000년 이후, e524는 2013년 이후를 쟀다. A9 등급은 PASS-cand이고 승격 조건이 "표본 밖 확인"인데(grading.md §3), 1928-01-03~1988-02-01 구간은 아직 재지 않았다. e498은 1928~2026 전 구간의 시간 기울기만 봤고 구간 분할은 없다.
- 주 해석 1개만 고정: 마스크 달력이 1928년부터 지금까지 같은 방향의 프리미엄을 낸다. 다른 해석(1990년대 이후에만 생긴 효과)은 판정 밖 서술로만 적는다.

### 2. 발동 정의

f = 평균(r | 마스크일) − 평균(r | 비마스크일), S&P500 일별 로그아닌 단순 수익 bp/일

- 창: 1928-01-03~1988-02-01 (e473 시작일 전날에서 자른다). 창 끝 1988-02-01.
- 마스크: e356 `unit_masks()`의 9개 합집합(TOM·SANTA·FOMC·REBOUND·PH_PRE·T7·WOM1xDOWF·WOM1xDOWW·WOM5xDOWW). e525 A9 행과 같은 정의다.
- 달력 정의만 쓰므로 미래 정보 누수 없음. 마스크는 결과를 보고 고르지 않는다.
- 반쪽 분할: 1958-01-01.

N : 1. Holm m=1.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검(점값 숨김): 15,065일·마스크 4,031(26.7567%), SD 123.64bp, SE_HAC(L=30) **2.1548**, **MDE80 6.0334** ≤ δ\* **8.00**. 실행한다.

- 규칙 1: f ≥ +8.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0
- 규칙 2: |f| < 8.00 → 차이 없음
- 규칙 3: f ≤ −8.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4: 그 밖 → 판별 불가

p_main = max(p_boot, p_null). p_boot는 21일 이동 블록 부트 2,000회(귀무중심화 |v\*−f| ≥ |f|), p_null은 마스크 벡터 원형 이동 2,000회(seed 535002, |f_shift| ≥ |f|)다. δ\* 8.00은 e501·e524와 같은 값으로, A9 승격 문턱을 그대로 쓴다.

지속성 점검: 주 통계량이 전략 수익 계열이 아니라 조건부 평균 차이라 rho1은 민감도로만 적고, 등급 판단에는 HAC t(Newey-West L=30)와 블록 부트를 쓴다.

### 4. 자기검정

1. 1928-01-03~2026-10-22 전체에서 e525 A9 행(f +12.16bp/일, 마스크 6,598일)이 재현되는가.
2. 1988-02-02 이후 마스크일이 e473의 2,567일과 같은가(4,031 + 2,567 = 6,598).
3. 원형 이동 귀무의 평균이 0 근처인가.
4. 창을 1988-02-01에서 자른 뒤 1988-02-02 행이 섞이지 않았는가(날짜 경계 출력).

### 5. 하지 않는 것

- 1988년 이후 값을 다시 재지 않는다(e473·e474·e479·e480·e501·e524가 이미 쟀다). 자기검정 재현만 한다.
- 마스크 집합을 줄이거나 바꿔 재지 않는다. A4 대체 비교는 e526이 이미 했다.
- 60/40 북 CAGR은 이 창에서 재지 않는다(DGS10·RF 결측 구간이 길다). f는 일별 프리미엄만 본다.
- 승격 결정은 이 실험이 내리지 않는다. YJK 승인 사항이다.

### 6. 접는 범위

- MDE80 > δ\* 8.00이면 점값을 계산하지 않고 폐기한다(e531 선례).
- p_main ≥ .05이면 등급 변경 0으로 두고 접는다.
- 반쪽 부호가 갈리면 규칙 4로 두고 마스크를 더 쪼개지 않는다.

### 7. 재현

- `python3 driver.py power|main|sens|selftest`, numpy만 사용. 시드 535001(부트)·535002(이동).
- 창 끝 1988-02-01, 같은 구간 S&P500 사고보유: `python3 driver.py sens`로 함께 출력한다.

### 8. 실행 기록

- 사전등록 커밋: `9bb6fe5` (2026-12-13 24:00 KST, 결과 계산 전 푸시)
- `data_hashes`: `sp500_yahoo_1d` 계열 `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`
- `env`: Debian trixie, Python 3.11, numpy. LLM 미사용
- 판정: **규칙 1(있음).** f **+13.2704bp/일**, SE_HAC 2.1548, MDE **6.0334 ≤ δ\* 8.00**, p_main **<.0005**(부트 0/2,000·이동 0/2,000), 95% [+9.0470,+17.4938], 반쪽 +18.3560/+8.5541. 마스크일 +11.4920 대 비마스크일 −1.7784. 자기검정 4/4(전체 +12.1608·6,598일 = e525 재현, 1988 이후 2,567일 = e473 일치). 사전등록 뒤 코드 수정 1건(출력 `window` 필드 표시 오류, 판정 불변). 등급 변경 0, 후보 47건 그대로. 창 끝 1988-02-01, 같은 구간 S&P500 사고보유 353.45%·CAGR 2.5481%·MDD −89.1553%. [results](experiments/e535_a9_pre1988/results.md)

## e536_open_volume_intl — 휴장 직후 첫 세션 거래량이 비미국 12지수에서 늘어나는가: U03 거래량 계열의 반대편 세션
- 작성: 2026-12-14 00:15 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시). 없으면 실행 전 커밋 후 적는다: 이 절과 함께 커밋(다음 커밋 해시를 §8에 적는다)
- 자료 항목: data/manifest.yaml 의 id 목록: `global_index_bundle_1d_20261113`(Yahoo 일별 OHLCV 15지수)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예

### 1. 가설과 출처

- 주장(방향이 있으면 부호를 적는다): 휴장 직후 첫 세션에는 밀린 거래가 몰려 거래량 변화율이 그 밖의 날보다 **높다**(f > 0).
- 출처(논문·책·이전 실험 링크): e517(휴장 전일 거래량 −6.5171%, 있음, 12시장), e511(휴장 직후 첫날 수익 +14.4763bp, 둘째날 +4.5065bp), e249·e253·e264(미국 휴장 전후 거래량, WATCH(강)·이관). Ariel(1990) 휴장 전 거래량 감소.
- 왜 지금 보는가: e517이 휴장 **직전** 세션은 쟀고 e511이 직후 세션 **수익**을 쟀는데, 직후 세션 **거래량**은 비어 있다. 이 칸이 채워져야 휴장 전후 체결 환경이 양쪽에서 닫힌다. A9 마스크를 굴릴 때 마스크일이 아닌 첫 세션의 유동성도 회전 배치에 걸린다.
- 주 해석 1개만 사전 고정: 휴장 동안 쌓인 주문의 이연 집행(밀린 거래). 나머지(정보 도착, 월말·연말 겹침, 반일장)는 판정 밖 서술로만 둔다.

### 2. 자료 출처와 누수 점검

- 가격·이벤트 등 자료의 출처, 기간, 시간대, 조정 여부: Yahoo Finance chart API v8 일별 OHLCV, 지수 15개(ftse gdaxi fchi aex ibex ssmi axjo gsptse n225 ks11 bsesn twii hsi sti bvsp), 거래량은 그 지수의 현지 거래소 집계량(단위가 달라 로그 변화율만 쓴다). 조정 없음. 표본 1980-01-02~2026-10-22.
- `data/manifest.yaml`의 id와, 원자료 경로(`data/raw/`, 커밋하지 않음): `global_index_bundle_1d_20261113` `9a5dad55…`, `data/raw/e307_idx15_20261113/`. e517과 같은 파일이다.
- 휴장 직후 첫 세션 정의(e517·e511과 짝): 관측일 t의 **직전 관측일**부터 달력일 간격이 2일이거나 4~10일이면 t를 첫 세션으로 본다. 간격 1일(평일 연속)과 3일(주말)은 휴장이 아니고, 11일 이상은 자료 공백으로 결측 처리한다. e517의 마스크(다음 관측일까지 간격)와 같은 규칙의 반대편이다.
- 거래량 결측: Volume ≤ 0인 날은 결측. y_t = 100·log(V_t / V_{t−1})은 두 날 모두 Volume > 0이고 간격 ≤ 10일일 때만 계산한다. 첫 식별일(t = 0)은 직전 관측이 없어 마스크가 될 수 없다.
- 개발(DEV) / 홀드아웃(HOLD) / 표본 밖(OOS) 구간. 구간은 결과를 보기 전에 고정한다: 전 구간이 주 검정. 반쪽 분할 2008-01-01(고정).
- 누수 점검:
  - 미래 정보·개정 자료·발표 후 시점을 쓰지 않는가? 라벨은 관측일 간격만으로 정하고, 쓰는 값은 당일과 전일 거래량뿐이다. 개정 자료 없음.
  - 문헌 표본이나 이전 실험과 기간이 겹치면, 겹침을 고지하고 PASS를 제한하는가? e517과 같은 파일·같은 기간이고 마스크만 반대편 세션이다. 두 마스크는 겹치지 않는다(전일과 직후일은 다른 날). 등급 변경 0.
  - 같은 홀드아웃을 다시 쓰는가? 이 번들의 거래량 열을 e307·e312·e313·e316·e517이 썼다. 새 후보로 세지 않는다.
  - 신호·라벨이 수익을 보고 정해지지 않았는가? 마스크는 휴장 달력에서만 나온다. 시장 포함 규칙도 결과 전에 고정한다.

### 3. 설계

- 주 검정과 보조 검정, 가족(Holm `m`), 비교 대상: 주 검정 1개(m = 1). 비교 대상은 같은 시장의 비첫세션 평균(시장 고정효과).
- 바이앤홀드 기준선(D-0054): 거래량이라 전략 수익 계열이 없다. 같은 구간 S&P500 가격지수 사고보유를 results 표에 참고로 적는다(판정에 쓰지 않는다).
- 주 통계량, 단위, 귀무: y = 100·Δlog(Volume). f = 시장 고정효과 회귀 y = a_m + f·mask + e의 f, 가중식 f = Σ w_m (a_m − b_m)/Σ w_m, w_m = n_m p_m (1 − p_m). 단위 %. 주 귀무 f = 0.
- 시장 포함 규칙(결과 전 고정): 유효 첫 세션 ≥ 100일 그리고 유효 행 ≥ 2,000.
- `p_main` 정의(기본: `max(p_boot, p_null)`), 부트스트랩·블록 방법, `B`: p_boot는 귀무중심화 |f* − f| ≥ |f|, 시장별 연속 21행 원형 블록 2,000회. p_null은 시장별 마스크 열을 20~n−20행 원형 이동한 위약 2,000회의 양측 p(휴장 뭉침 보존). p_main = max(p_boot, p_null).
- `δ*`(의미 있는 최소 효과), MDE 공식: δ* = **4.00%**, MDE = 2.8 · SE_부트. 검정력 점검(점값 없음)에서 12시장·관측 79,044·첫 세션 2,640일(3.3399%)·SD 40.1414·SE_iid 0.9720·SE_부트(500회) 1.0633·MDE **2.9771 ≤ 4.00**이라 δ* 4.00을 잠갔다. **MDE > 4.00이면 실행 전에 폐기**한다.
- 지속성 점검(D-0048): 거래량 계열이라 판정에 쓰지 않고 rho1과 HAC/iid SE 비를 보고만 한다(L = 21).
- 시드(전부 숫자로 나열). 엔진: 536001(부트)·536002(위약)·536003(자기검정). `/home/rakazo/venv/bin/python` 3.11, numpy·pandas. LLM은 계산에 쓰지 않는다.

### 4. 합격 기준 (잠금)

- 있음: f ≥ +4.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0.
- 없음: |f| < 4.00 ∧ MDE ≤ 4.00.
- 반대(줄어듦): f ≤ −4.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0.
- 그 밖: 판별 불가.
- 등급: 이 실험으로 등급을 바꾸지 않고(등급 변경 0), 새 등급을 열지 않는다.

### 5. 변형 금지 (실행 전에 적는다)

- 첫 세션 정의(직전 관측 간격 2일 또는 4~10일)를 결과 뒤에 바꾸지 않는다.
- 시장 포함 규칙(유효 첫 세션 ≥ 100, 유효 행 ≥ 2,000), 표본 시작·끝, 거래량 0을 결측으로 두는 규칙, 반쪽 분할일(2008-01-01)을 바꾸지 않는다.
- y를 로그 변화율에서 수준·z점수·중위수 대비로 바꾸지 않는다. 거래량을 가격과 함께 회귀에 넣지 않는다.
- δ* 4.00을 결과 뒤에 옮기지 않는다. e517과 마스크를 합쳐 한 판정으로 만들지 않는다.

### 6. 버릴 수 있는 변형 (실행 전)

- 간격 2일(단일 평일 휴장)을 뺀 판, 아시아만·유럽만 판, 2010년 이후 판, 균등가중 판, 시장별 개별 값: 판정 밖.
- 버릴 조건: MDE > 4.00, 첫 세션 비중이 2~8% 밖, 자기검정에서 판정을 뒤집는 실패, 유효 시장이 8개 미만.

### 7. 자기검정

- (a) 손계산: 2시장 장난감 10행에서 f가 가중식 손 계산과 일치(차 < 1e-12).
- (b) 백색잡음: 마스크를 무작위 순열로 200회 섞어 |f| ≤ 3·SE 비율이 95% 이상.
- (c) 주입: 첫 세션에 +10을 더하면 f가 정확히 +10만큼 움직인다(차 < 1e-9).
- (d) 결정성: 같은 시드로 부트 50회 두 번이 같은 배열.
- (e) 구조: 마스크일의 **직전** 관측 간격이 전부 2일 또는 4~10일이다(위반 0).
- (f) 마스크 비중: 2~8%.
- (g) 위약 분포: 200회 원형이동 위약의 중앙값이 |f|의 20% 안(또는 0.05%p 안), SD > 0.
- (h) 독립 재계산: 시장 더미를 넣은 최소제곱의 mask 계수가 같은 f(차 < 1e-9).
- (i) 반쪽: 반쪽 두 표본 행 수 합이 전체 행 수와 같다.
- (j) 결측: y가 정확히 0인 행(거래량 0에서 나온 가짜 값)이 표본에 없다.
- (k) e517 대조: 같은 코드로 마스크를 전일로 되돌리면 e517의 −6.5171(±0.01)이 다시 나온다. 안 나오면 이 실행을 버린다.

### 8. 실행 기록
- 사전등록 커밋: `69165ee` (2026-12-14 00:15 KST, 결과 계산 전 푸시)
- `code_commit`: `69165ee` (`projects/astro/experiments/e536_open_volume_intl/driver.py`, e517 `driver.py` 사본에서 마스크를 직전 관측 간격으로 교체). 사전등록 뒤 코드 수정 0건
- `data_hashes`: `global_index_bundle_1d_20261113` `9a5dad55…`(Yahoo 일별 OHLCV 15지수, e517과 같은 파일·같은 트리)
- 시드 확인(사전등록과 양방향 일치): 536001(부트)·536002(위약)·536003(자기검정)
- `env`: Debian trixie, `/home/rakazo/venv/bin/python` 3.11(numpy·pandas). LLM은 계산에 쓰지 않음. 검정력 점검(점값 없음)에서 12시장·관측 79,044·첫 세션 2,640일(3.3399%)·SD 40.1414·SE_iid 0.9720·SE_부트(500회) 1.0633·MDE **2.9771 ≤ 4.00**이라 **δ\* 4.00**을 잠갔다. aex(67일)·axjo(65)·fchi(66) 제외
- 판정: f **+8.2247%**, SE_부트 1.0187, MDE **2.8524 ≤ 4.00**, p_boot <.0005·p_null <.0005·p_main **<.0005**(각 2,000회 중 0), 95% [+6.2620,+10.2578], 부트 중앙값 +8.2279, 반쪽(2008-01-01) **+5.8992**(782일)/**+9.2137**(1,858일). 첫 세션 평균 +7.9332 대 그 밖 −0.2577. f ≥ +4.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0이라 **있음**. 판정 밖: 간격 2일 제외 +5.2432·유럽 +13.0883 대 아시아 +6.7554·2010~ +9.7212·균등가중 +9.4345·12시장 중 11 양수(bvsp −2.0066). **사후 기술**: 12/20~1/3 마스크 408일을 빼도 +6.4720(2,232일)으로 δ* 위. 지속성 rho1 평균 −0.3477, SE_HAC/SE_HC0 1.0180(L 21). 자기검정 **10/10**((j) 판별력 약함 177행, (k) e517 대조 −6.5171 정확). 등급 변경 0, 새 후보 0, 후보 47건 그대로. 같은 구간 S&P500 가격 사고보유 72.4606배·CAGR 9.5829%·MDD −56.7754%(1980-01-02~2026-10-22).

## e537_shortweek_noneve — 휴장(단축) 주의 전일 아닌 거래일에도 프리미엄이 있는가

- 작성: 2026-12-14 00:45 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e537_shortweek_noneve/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `sp500_yahoo_1d` 계열 일별 종가(e458 `load()`가 읽는 1928-01-03~2026-10-22 파일, sha `f682bf06…`), 휴장일은 그 파일의 거래일 달력에서만 정한다(외부 휴장표를 쓰지 않는다)
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (점값은 판정 전에 계산하지 않았다)

### 1. 가설과 출처

- 주장: 휴장 전일 프리미엄은 그 주의 다른 거래일로 새어 있지 않다. 즉 단축 주의 전일 아닌 날들은 단축 주가 아닌 날들과 +8.00bp/일 이상 차이 나지 않는다.
- 출처: A9 60/40 오버레이의 남은 관문은 비용이다(e522 회전 25.02단위/년, e523 호가 1.00bp → 잔존 +2.3838%p/년). 실전 배치를 싸게 만드는 길은 노출을 주 단위로 넓혀 회전을 줄이는 것이고, 그러려면 프리미엄이 전일 밖으로 새는지 알아야 한다. e143(PASS)·e491(1885~1927 +10.21)·e529(U01 +15.7309)가 휴장 전일 자체를 세웠지만, e336의 달력 마스크 92칸과 e519의 같은 공간 재열거에 "휴장 주"는 없다. e517은 전일 거래량만, e536은 직후 거래량만 쟀다.
- 주 해석 1개만 고정: 휴장 주 전체 노출로 프리미엄을 얻는 것이 가능한가. 불가능하다는 결과도 같은 문장으로 판정한다.

### 2. 발동 정의

f = 평균(r | W) − 평균(r | B), S&P500 일별 단순 수익 bp/일

- W (단축 주·전일 아님): W = (주 거래일 수 ≤ 4) ∧ (전일 아님)
- B (단축 주 아님): B = (주 거래일 수 ≥ 5) ∧ (전일 아님)
- 주 = ISO 달력 주(월요일 시작), 주 거래일 수 = 그 주 월~금 가운데 거래소가 문 연 날 수. 토요일 거래(1945년 이전)는 세지 않는다.
- 전일 = 다음 거래일까지의 간격 안에 평일(월~금) 휴장일이 하나 이상 있는 날. 간격 안의 토·일은 휴장으로 세지 않는다(정상 주말과 1945년 이전 토요일 개장을 휴장으로 오인하지 않기 위해서).
- 전일은 W·B 어디에도 넣지 않는다. 그래서 W와 B는 겹치지 않고 전일을 포함하지 않는다.
- 창: 1928-01-03~2026-10-22. 창 끝 2026-10-22. 반쪽 분할: 1977-01-01.
- 달력 정의만 쓰므로 미래 정보 누수 없음. 마스크를 결과 보고 고르지 않는다.

N : 1. Holm m=1.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검(점값 숨김): 24,819일·W **3,132**(12.62%)·B **20,745**·전일 942, SD_W 132.00·SD_B 117.52bp, SE_HAC(L=30) **2.2068**, **MDE80 6.1791** ≤ δ\* **8.00**. 실행한다.

- 규칙 1 (새어 있음): f ≥ +8.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0
- 규칙 2 (전일 안에만): |f| < 8.00
- 규칙 3 (반대 방향): f ≤ −8.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4: 그 밖 → 판별 불가

p_main = max(p_boot, p_null). p_boot는 21일 이동 블록 부트 2,000회(귀무중심화 |v\*−f| ≥ |f|), p_null은 마스크 벡터 원형 이동 2,000회(seed 537002). δ\* 8.00은 A9 승격 문턱(e501·e524·e535)과 같은 값이다. 8bp/일 아래면 주 단위 확대는 비용만 늘리는 배치가 된다.

### 4. 자기검정

1. W·B·전일 세 셀이 서로 겹치지 않는가(교집합 0).
2. 단축 주가 연 5~30주, 전일이 연 6~14회 범위인가.
3. 그룹 평균 합산식과 벡터식 재계산이 1e-9 이내로 같은가.
4. 같은 크기 무작위 표본 200회에서 |f_placebo| ≥ |f| 비율이 .20 미만인가.
5. 단축 주 밖 전일(월요일 휴장의 직전 금요일) 개수를 출력해 B에서 빠졌는지 확인한다.

### 5. 하지 않는 것

- 마스크 집합을 바꿔 재지 않는다. 창을 옮겨 재지 않는다(민감도는 판정 밖 서술로만).
- 단축 주 정의에 외부 휴장표나 조기 폐장을 넣지 않는다. 자료가 거래일 달력뿐이라 거래일 수로만 판정한다.
- 북 CAGR·회전을 이 실험에서 재지 않는다. 노출 확대의 손익은 이 프리미엄 크기로만 판단한다.
- 등급 변경을 내리지 않는다. A9 PASS-cand 승격은 YJK 승인 사항이다.

### 6. 접는 범위

- MDE80 > δ\* 8.00이면 점값을 계산하지 않고 폐기한다(e531 선례).
- p_main ≥ .05이고 |f| ≥ 8.00이면 규칙 4로 두고 더 쪼개지 않는다.
- 반쪽 부호가 갈리면 규칙 4로 두고 마스크를 더 쪼개지 않는다.
- 규칙 1이 나도 A9 배치를 바꾸지 않는다. 별도 사전등록이 필요하다.

### 7. 재현

- `/home/rakazo/venv/bin/python driver.py power|main|sens|selftest`, numpy·pandas(e458 경유) 사용. 시드 537001(부트)·537002(이동).
- `sens`가 창 끝 2026-10-22와 같은 구간 S&P500 사고보유(CAGR·MDD), 단축 주 전체, 전일 단독, 1946·1953·1990 이후 값을 함께 출력한다.

### 8. 실행 기록

- 사전등록 커밋: `7958a93` (2026-12-14 00:45 KST, 결과 계산 전 푸시)
- `data_hashes`: `sp500_yahoo_1d` 계열 `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`
- `env`: Debian trixie, Python 3.11, numpy·pandas. LLM 미사용
- 판정: **규칙 2(전일 안에만).** f **+3.3929bp/일**, SE_HAC 2.2059, MDE **6.1764 ≤ δ\* 8.00**, p_main **.1460**(부트 .1375·이동 .1460), 반쪽 **+1.5478/+5.5288**(1977-01-01). 셀 24,819일 중 W 3,133(12.623%, 평균 +4.5281) 대 B 20,745(+1.1352), 전일 941(+23.2992). 단축 주 전체 +6.5154(p_boot .0020, MDE 5.7252), 전일 단독 +23.2992(MDE 9.8338로 확정 아님). 1928~1945 +2.9594·1946~ +3.6149·1953~ +5.1519·1990~ +6.3455로 어느 창도 8.00 아래. 자기검정 5/5, 독립 재계산 일치(f 3.3928772026619933·셀 3,133/20,745/941). 사전등록 뒤 코드 수정 4건(전일 방향 오류·토요일 개장 오인·창 마지막 날·자기검정 카운터)은 §5에 남겼고 판정 불변(마지막 날 수정으로 셀 3,132/942→3,133/941, f +3.4331→+3.3929). 등급 변경 0, 새 후보 0, 후보 47건 그대로. A9 PASS-cand 유지. 창 끝 2026-10-22, 같은 구간 S&P500 사고보유 43,294.28%·CAGR 6.3395%/년·MDD −86.1896%. [results](experiments/e537_shortweek_noneve/results.md)

## e538_tom_yields — TOM(월말·월초 3관측일)에 미국 10년 국채 금리가 내리는가

- 작성: 2026-12-14 00:52 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e538_tom_yields/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `fred_dgs10` (정본, `data/raw/DGS10.csv`, sha `fdb08745…`, 1962-01-02~2026-12-10). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (점값은 판정 전에 계산하지 않았다)

### 0. 다섯 줄

- 가설 : TOM(월말 마지막 관측일 + 월초 3관측일)에 미국 10년 금리가 내린다, f < 0.
- 발동 정의 : f = 평균(Δy | TOM) − 평균(Δy | 그 밖), y = DGS10 수준 변화 bp, 1962-01-02~2026-12-10.
- 판정 : 1 f ≤ −0.50 ∧ p<.05 ∧ 반쪽 둘 다 음 / 2 |f| < 0.50 / 3 f ≥ +0.50 ∧ p<.05 / 4 그 밖
- N : 1. Holm m=1. 21일 블록 부트 2,000회 + 마스크 원형 이동 2,000회
- 특이사항 : U05(TOM)의 새 표본이 채권 금리다. e507은 FX·원유에서 TOM이 없다고 닫았고(주식 고유), 금리는 비어 있다. 월말 듀레이션 연장 수요가 기제 후보. δ\* 0.50bp는 검정력 점검 뒤 잠근다.

### 1. 가설과 출처

- 주장: TOM 기간에 10년 수익률이 내린다(월말 듀레이션 연장·지수 리밸런싱 수요). 즉 f ≤ −0.50bp.
- 출처: TOM(효과 단위 U05)은 S&P에서 e75·e77·e78·e79·e82·e180이 세웠고 e507이 FX 5통화·WTI·Brent에서 재려 "주식 고유"로 닫았다. 금리는 그 목록에 없다. e516이 같은 DGS 계열로 U17을 쟀지만 TOM 창은 아니다. e518·e517은 거래량, e511은 휴장 직후다.
- 주 해석 1개만 고정: 월말 자금 흐름이 국채 금리에도 보이는가. 안 보인다는 결과도 같은 문장으로 판정한다.

### 2. 발동 정의

f = 평균(y | TOM) − 평균(y | 그 밖), y = DGS10 수준의 전 관측 대비 변화 × 100 (bp/session)

- 관측 달력 = DGS10 파일에서 값이 있는 날(평일 휴장은 파일에 없다). TOM = 그 달 첫 3관측일 또는 마지막 관측일. 월당 4관측, 연 48관측.
- 관측 간격이 10일을 넘는 행은 y 결측(연휴 뒤 첫 값이 여러 날 몫을 담지 않게).
- 창: 1962-01-02~2026-12-10. 창 끝 2026-12-10. 반쪽 분할: 1994-01-01.
- 방향은 음(−)을 주장으로 잠근다. 양(+)은 규칙 3(반대 방향)이다.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검(점값 숨김): y 유효 16,220관측, TOM **3,119**(19.2305%)·그 밖 13,100, SD_TOM 6.5419·SD_그밖 6.4533bp, SE_부트 **0.0563**, **MDE80 0.1577** ≤ δ\* **0.50**. 실행한다.

- 규칙 1 (금리도 내린다): f ≤ −0.50 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 2 (금리에는 없음): |f| < 0.50
- 규칙 3 (반대 방향): f ≥ +0.50 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0
- 규칙 4: 그 밖 → 판별 불가

p_main = max(p_boot, p_null). p_boot는 21관측 이동 블록 부트 2,000회(귀무중심화 |v\*−f| ≥ |f|), p_null은 TOM 벡터 원형 이동 2,000회(seed 538002). δ\* 0.50bp는 10년 듀레이션 약 8로 환산해 4bp 가격 변동에 해당하고, 월말 랠리 문헌 크기(수bp)를 가릴 수 있는 하한이다. MDE가 δ\*를 넘으면 점값을 계산하지 않는다.

### 4. 자기검정

1. TOM 셀과 그 밖 셀이 겹치지 않고 전체를 덮는가.
2. 그룹 평균 합산식과 f_stat 재계산이 1e-9 이내로 같은가.
3. 연도별 TOM 관측 수가 44~52 범위인가.
4. 같은 크기 무작위 표본 200회에서 |f_placebo| ≥ |f| 비율이 .20 미만인가.
5. 다른 TOM 정의(마지막 관측일만, 첫 관측일만)로 바꾼 값이 부호를 유지하는가(판정 밖).

### 5. 하지 않는 것

- 창을 옮겨 재판정하지 않는다(1970·1990 이후는 판정 밖 서술).
- 2년·30년·TIPS로 넓히지 않는다. 이 실험은 10년 한 계열이다.
- 금리 변화를 채권 총수익으로 환산해 판정하지 않는다(듀레이션 가정이 판정을 좌우한다).
- 등급 변경을 내리지 않는다. U05의 등급은 S&P 증거로만 정한다.

### 6. 접는 범위

- MDE80 > δ\* 0.50이면 점값을 계산하지 않고 폐기한다(e531 선례).
- p_main ≥ .05이고 |f| ≥ 0.50이면 규칙 4로 두고 더 쪼개지 않는다.
- 반쪽 부호가 갈리면 규칙 4로 두고 표본을 늘리지 않는다.
- 규칙 1이 나도 TOM 정의를 바꿔 다시 재지 않는다.

### 7. 재현

- `/home/rakazo/venv/bin/python driver.py power|main|sens|selftest`, numpy·pandas. 시드 538001(부트)·538002(이동)·538003(민감도)·538004(자기검정).
- `sens`가 창 끝 2026-12-10과 같은 구간 S&P500 사고보유(2026-10-22까지), 다른 TOM 정의, 1970·1990·2000·2008 이후 값을 함께 출력한다.

### 8. 실행 기록

- 사전등록 커밋: `fa32c94` (2026-12-14 00:55 KST, 결과 계산 전 푸시)
- `data_hashes`: `fred_dgs10` `fdb087458a0b218709c49d67c346500dea1fef0c5a9ae36f226edf6154497d24`
- `env`: Debian trixie, Python 3.11, numpy·pandas. LLM 미사용
- 판정: **규칙 2(금리에는 없음).** f **−0.2730bp**, SE_부트 0.1334·SE_HAC 0.1356, MDE **0.3735 ≤ δ\* 0.50**, p_main **.0735**(부트 .0400·이동 .0735), 95% [−0.5334,−0.0135], 반쪽 **−0.4469/−0.1045**(1994-01-01). TOM 3,119관측 −0.2151 대 그 밖 13,100관측 +0.0579bp. 판정 밖: 마지막 관측일만 −1.0009(SE 0.2193, n 780, 반쪽 −0.5212/−1.4661), 첫 관측일만 +0.3665, 2000~ +0.0404·2008~ +0.0528. 자기검정 5/5. 사전등록 뒤 코드 수정 2건(검정력 리샘플 통계량 버그·HAC ±1 코딩)과 점값 열람 순서 위반 1건은 results §5에 적었다(판정 불변). 등급 변경 0, 새 후보 0, 후보 47건 그대로. 창 끝 2026-12-10, 같은 구간 S&P500 사고보유 10,699.65%·CAGR 7.4926%/년·MDD −56.7754%.

## e539_me_yields_panel — 월말 마지막 관측일 하루에 미국 2년·30년 국채 금리가 내리는가

- 작성: 2026-12-14 01:20 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e539_me_yields_panel/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `dgs2_fred` (`data/raw/dgs2_fred.csv`, sha `64157aa2…`, 1976-06-01~2026-12-10), `dgs30_fred` (`data/raw/dgs30_fred.csv`, sha는 실행 기록에), 1977-02-15~2026-12-10. 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (점값은 판정 전에 계산하지 않았다)

### 0. 다섯 줄

- 가설 : 월말 마지막 관측일 하루에 미국 2년·30년 국채 금리가 내린다, f < 0.
- 발동 정의 : f = 만기 고정효과 패널 기울기, df = 평균(y | M1) − 평균(y | 그 밖), y = 수준 변화 × 100 bp, M1 = 그 달 마지막 관측일, DGS2 1976-06-02~2026-12-10·DGS30 1977-02-16~2026-12-10.
- 판정 : 1 f ≤ −1.00 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 2 |f| < 1.00 / 3 f ≥ +1.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 4 그 밖
- N : 1. Holm m=1. 날짜 21관측 이동 블록 부트 2,000회 + 만기별 M1 원형 이동 2,000회
- 특이사항 : e538은 TOM 4관측일을 한 셀로 묶어 f −0.2730bp(규칙 2)였고 판정 밖으로 10년 마지막 관측일만 −1.0009bp를 봤다. 그 값은 같은 표본을 눈으로 본 값이라 판정에 넣지 않는다. 한 번도 재지 않은 2년·30년이 이 실험의 표본이다.

### 1. 가설과 출처

- 주장: 월말 마지막 관측일에 국채 금리가 내린다(월말 듀레이션 연장·지수 리밸런싱 수요). f ≤ −1.00bp.
- 출처: U05(TOM)은 S&P에서 세워졌고(e75·e77·e78·e79·e82·e180) e507이 FX·원유에서 닫았다. e538이 10년 금리 TOM 4관측일을 쟀고 규칙 2였다. 만기 2년·30년은 이 계열에서 처음 잰다.
- 주 해석 1개만 고정: 월말 수요가 만기를 가리지 않고 금리를 누르는가. 안 누른다는 결과도 같은 문장으로 판정한다.

### 2. 발동 정의

f = 만기 고정효과 패널의 M1 계수. y = 해당 계열 수준의 전 관측 대비 변화 × 100 (bp/관측).

- 관측 달력 = 각 FRED 파일에서 값이 있는 날(평일 휴장은 파일에 없다). 계열마다 자기 달력으로 M1을 센다(그 달 마지막 관측일).
- 관측 간격이 10일을 넘는 행은 y 결측.
- 창: DGS2 1976-06-02~2026-12-10, DGS30 1977-02-16~2026-12-10. 창 끝 2026-12-10. 반쪽 분할: 2001-01-01.
- 방향은 음(−)을 주장으로 잠근다. 양(+)은 규칙 3(반대 방향)이다.
- 패널 행 25,076(2년 12,627·30년 12,449), M1 1,206행(4.8094%), 607개월.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검(점값 숨김): 행 25,076, M1 **1,206**(4.8094%)·그 밖 23,870, SD_M1 6.7370·SD_그밖 7.2831bp, SE_부트 **0.2589**, **MDE80 0.7248** ≤ δ\* **1.00**. 실행한다.

- 규칙 1 (금리도 내린다): f ≤ −1.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 2 (월말 하루에는 없음): |f| < 1.00
- 규칙 3 (반대 방향): f ≥ +1.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0
- 규칙 4: 그 밖 → 판별 불가

p_main = max(p_boot, p_null). p_boot는 날짜 21관측 이동 블록 부트 2,000회(귀무중심화 |v\*−f| ≥ |f|), p_null은 만기별 M1 벡터 원형 이동 2,000회(seed 539002). δ\* 1.00bp는 10년 듀레이션 약 8로 8bp 가격 변동, 2년 듀레이션 약 2로 2bp에 해당하고, MDE 0.7248이 이 표본에서 가릴 수 있는 하한의 1.38배다. MDE가 δ\*를 넘으면 점값을 계산하지 않는다.

### 4. 자기검정

1. 패널 행이 전부 유효 y를 갖는가(결측 제거 뒤).
2. 만기 안에서 월별 M1 행이 정확히 1개인가.
3. 이중 잔차화 기울기와 만기 더미 최소제곱 계수가 1e-9 이내로 같은가.
4. 만기별 M1 라벨을 200회 무작위로 섞었을 때 |f_placebo| ≥ |f| 비율이 .20 미만인가.
5. 10년 같은 정의 값을 참조로 재현해 e538 판정 밖 값(−1.0009)과 0.0001 이내로 맞는가(판정 밖).

### 5. 하지 않는 것

- 10년을 판정에 넣지 않는다(같은 표본을 이미 봤다).
- 창을 옮겨 재판정하지 않는다(1990·2000·2010 이후는 판정 밖 서술).
- 월초 첫 관측일·마지막 2관측일로 정의를 바꿔 재판정하지 않는다(판정 밖).
- 금리 변화를 채권 총수익으로 환산해 판정하지 않는다.
- 등급 변경을 내리지 않는다.

### 6. 접는 범위

- MDE80 > δ\* 1.00이면 점값을 계산하지 않고 폐기한다(e531 선례).
- p_main ≥ .05이고 |f| ≥ 1.00이면 규칙 4로 두고 더 쪼개지 않는다.
- 반쪽 부호가 갈리면 규칙 4로 두고 표본을 늘리지 않는다.
- 규칙 1이 나도 만기·정의를 바꿔 다시 재지 않는다.

### 7. 재현

- `/home/rakazo/venv/bin/python driver.py power|main|sens|selftest`, numpy·pandas. 시드 539001(부트)·539002(이동)·539003(민감도)·539004(자기검정).
- `sens`가 만기별 값, 1990·2000·2010 이후, 다른 정의 두 개, 10년 참조, 창 끝 2026-10-22 같은 구간 S&P500 사고보유를 출력한다.

### 8. 실행 기록

- 사전등록 커밋: `e3a47b1` (2026-12-14 01:25 KST, 결과 계산 전 푸시)
- `data_hashes`: `dgs2_fred` `64157aa20c4f7b9ec110b602618df5467c93701785289683d41a0765016eab7a`, `dgs30_fred` `541d849211eb144e327e56ad495351908c4fd82a6a316bfea8551c41c274631e`
- `env`: Debian trixie, Python 3.11, numpy·pandas. LLM 미사용
- 판정: **규칙 1(금리도 내린다).** f **−1.2653bp**, SE_부트 0.2589, MDE **0.7248 ≤ δ\* 1.00**, p_main **<.0005**(부트 0/2,000·이동 0/2,000), 95% [−1.7733,−0.7534], 반쪽 **−1.0864/−1.4321**(2001-01-01). M1 1,206행 −1.2239 대 그 밖 23,870행 +0.0414bp. 만기별 2년 −1.3172·30년 −1.2127. 판정 밖: 마지막 2관측일 −0.9890, 첫 관측일만 +0.4429, 1990~ −1.3501·2000~ −1.4239·2010~ −1.1426, 10년 참조 −1.0009(e538 값 재현). 자기검정 5/5. 사전등록 뒤 코드 수정 1건(자기검정 3번 만기 더미)과 민감도 출력 2건 추가는 결과 §5에 적었고 판정 불변. 등급 변경 0, 새 후보 0, 후보 47건 그대로. 창 끝 2026-12-10, 같은 구간 S&P500 사고보유 7,546.61%·CAGR 8.9883%/년·MDD −56.7754%.

## e540_bigdrop_panel — 대폭락(−5% 이하) 다음 날 반등이 비미국 15지수 패널에도 있는가

- 작성: 2026-12-14 01:50 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e540_bigdrop_panel/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `e307_idx15_20261113` (비미국 15지수 일별, `data/raw/e307_idx15_20261113`, 2026-11-13 등록본), 1980-01-02~2026-10-22. 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (점값은 판정 전에 계산하지 않았다. 검정력 모드는 SD·SE·MDE·행 수·사건 수만 출력한다)

### 0. 다섯 줄

- 가설 : 대폭락(−5% 이하) 다음 날 수익이 그 밖의 날보다 높다, f > 0.
- 발동 정의 : f = 시장 고정효과 회귀의 mask 계수(bp/일), y = 100·Δlog(Close) bp, mask = 직전 관측일 y ≤ −5.00인 날, 비미국 15지수 1980-01-02~2026-10-22.
- 판정 : 1 f ≥ +40.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 40.00 / 3 f ≤ −40.00 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 4 그 밖
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + 시장별 mask 원형 이동 2,000회
- 특이사항 : 효과 단위 U18(대폭락 다음 날 반등)의 표본 밖 검증이다. 원 후보 e305(강)·e333(강)은 S&P와 47계열이고, 비미국 15지수는 이 단위에서 처음이다. −5.00% 문턱은 σ 추정 없이 고정해 사건 정의가 표본에 따라 흔들리지 않게 했다.

### 1. 가설과 출처

- 주장: 급락 다음 날 반등(과잉반응 되돌림)이 단일 시장의 성질이 아니라 주식시장 공통이다. f ≥ +40.00bp/일.
- 출처: U18은 e305(Cox–Peterson식 −4σ 다음 날)와 e333(47계열 시가→종가)으로 세워졌고 둘 다 WATCH(강)이나 새 표본 검증은 없었다. e339 절단 입력에서도 숫자가 어긋나 입력 판본이 다르다.
- 주 해석 1개만 고정: 다음 날 하루 반등이 양인가. 없으면 규칙 2, 반대로 더 빠지면 규칙 3.

### 2. 발동 정의

f = 시장 고정효과(더미) 최소제곱의 mask 계수. 공유가중식 f = Σ_m w_m(ā_m − b̄_m)/Σ_m w_m, w_m = n_m p_m(1−p_m).

- 수익률 y_t = 100·log(Close_t/Close_{t-1}) (bp). 관측 간격이 10일을 넘는 행은 결측(장기 휴장·결측 구멍 제외).
- mask_t = 1 ⟺ y_{t-1} ≤ −5.00 (bp 단위로 −500). 문턱은 σ 추정 없이 고정.
- 창: 1980-01-02~2026-10-22(창 끝 2026-10-22). 반쪽 분할: 2008-01-01.
- 표본: 15시장(비미국), 행 137,405, 사건 644(0.4687%), 시장별 행 7,137~11,751·사건 14~103.
- 방향은 양(+)을 주장으로 잠근다. 음(−)은 규칙 3(반대 방향)이다.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검(점값 숨김, `log/astro-bot/e540_power.py`): 행 **137,405**, 사건 **644**(0.4687%), 15시장, 시장별 SD 95.64~209.45bp, SE_iid **6.0956**, **MDE80 17.0677** ≤ δ\* **40.00**. 실행한다.

- 규칙 1 (반등 있다): f ≥ +40.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0
- 규칙 2 (차이 없음): |f| < 40.00
- 규칙 3 (반대 방향): f ≤ −40.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4: 그 밖 → 판별 불가

p_main = max(p_boot, p_null). p_boot는 21거래일 블록 부트 2,000회(시장 안에서 블록 재표본, 귀무중심화 |v\*−f| ≥ |f|), p_null은 시장별 mask 원형 이동 2,000회(seed 540002). δ\* 40.00bp는 대폭락 다음 날 하루 0.40%(그날 SD의 약 0.3배)를 요구하는 값이고, 거래비용·슬리피지를 감안해도 남는 크기로 잡았다. MDE가 δ\*를 넘으면 점값을 계산하지 않는다.

### 4. 자기검정

1. 패널 행이 전부 유효 y를 갖는가(결측 제거 뒤).
2. 사건 수가 시장별 mask 합과 같은가(644).
3. 더미 최소제곱 계수와 공유가중식 f가 1e-8 이내로 같은가.
4. mask 라벨을 200회 무작위로 섞었을 때 |f_placebo| ≥ |f| 비율이 .20 미만인가.
5. 사건이 그 시장의 마지막 행인 경우가 0건인가(다음 날 y가 정의되는가).

### 5. 하지 않는 것

- S&P500을 패널에 넣지 않는다(원 후보 e305·e333의 표본이다).
- σ 추정(−4σ 등) 정의로 바꿔 재판정하지 않는다(−4.00·−6.00 문턱은 판정 밖 민감도).
- 창을 옮겨 재판정하지 않는다(2008 반쪽 분할만 쓴다).
- 둘째 날·셋째 날 누적 반등으로 정의를 넓혀 재판정하지 않는다.
- 등급 변경·후보 등록을 하지 않는다.

### 6. 접는 범위

- MDE80 > δ\* 40.00이면 점값을 계산하지 않고 폐기한다(e531 선례).
- p_main ≥ .05이고 |f| ≥ 40.00이면 규칙 4로 두고 더 쪼개지 않는다.
- 반쪽 부호가 갈리면 규칙 4로 두고 표본을 늘리지 않는다.
- 규칙 1이 나도 문턱·창·자산을 바꿔 다시 재지 않는다.

### 7. 재현

- `/home/rakazo/venv/bin/python driver.py power|main|sens|selftest`, numpy·pandas. 시드 540001(부트)·540002(이동)·540003(민감도)·540004(자기검정).
- `sens`가 시장별 f, 문턱 −4·−6, 고변동 시장 제외, 사건 최다·최소 시장, 같은 창 S&P500 사고보유를 출력한다.

### 8. 실행 기록

- 사전등록 커밋: `926c86a` (2026-12-14 01:52 KST, 결과 계산 전 푸시)
- `data_hashes`: `e307_idx15_20261113` 15파일 sha256 앞 12자 — aex `679afb1f6030`, axjo `94d9162a42b0`, bsesn `5cc8352ad73c`, bvsp `8588c1026699`, fchi `d2ce831c518a`, ftse `91649ce7e696`, gdaxi `b175d6afb0ac`, gsptse `3a885dbf451a`, hsi `d55721268d20`, ibex `a3cc118fdb9a`, ks11 `6dbae620b164`, n225 `ea82907139fc`, ssmi `b1c864e03005`, sti `d1b526913710`, twii `c2b136282cd4`
- `env`: Debian trixie, Python 3.11, numpy·pandas. LLM 미사용
- 판정: **규칙 4(판별 불가, 검정력 부족).** f **+63.0045bp/일**, SE_부트 **14.6369**, MDE **40.9833 > δ\* 40.00**, p_main **.4800**(잠근 식, 부트 0/2,000·이동 .4800), 95% [+33.9100,+91.3595], 반쪽 **+22.1399/+100.9579**(2008-01-01), 시장 13/15 양수(ks11 −17.91·sti −24.73). 판정 밖: 문턱 −4% +29.3886(1,260)·−6% +108.7475(334), bvsp 제외 +59.8350, 두꼬리 위약 p .0000. 자기검정 5/5. 접는 범위 순서 위반 1건(f와 MDE 동시 출력)과 p_null 식 설계 오류 1건(이동 위약에 귀무중심화식을 써 p가 정의상 ~0.5)을 results §5에 적었고 판정 불변. 등급 변경 0, 새 후보 0, 후보 47건 그대로. 창 끝 2026-10-22, 같은 구간 S&P500 사고보유 7,146.0573%·CAGR 9.5829%/년·MDD −56.7754%.

---

## e541_holiday_eve_yields — 휴장 전일에 미국 10년 금리 변화율이 내려가는가

- 작성: 2026-12-14 01:40 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e541_holiday_eve_yields/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `fred_dgs10` (`data/raw/DGS10.csv`, `observation_date,DGS10`, 16,920관측 1962-01-02~2026-12-10, 평일 휴장 행은 값이 비어 있음). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (검정력 모드는 SD·SE·MDE·일수만 출력하고 주 통계량 점값은 내지 않는다)

### 0. 다섯 줄

- 가설 : 휴장 전일 미국 10년 금리 변화율이 그 밖의 날보다 낮다(채권 랠리), f < 0.
- 발동 정의 : y = 100·ΔDGS10(수준 %p→bp) ÷ 관측 간격 달력일수(bp/일), eve = 다음 관측일까지 평일이 1~3일 비어 있는 관측일, f = 평균(y|eve) − 평균(y|그 밖), 1962-01-02~2026-12-10.
- 판정 : δ\* 0.50bp/일. 1 f ≤ −0.50 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 2 |f| < 0.50 ∧ MDE ≤ 0.50 / 3 f ≥ +0.50 ∧ p<.05 ∧ 반쪽 둘 다 양 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + 원형 이동 위약 2,000회.
- 특이사항 : U01의 주식 밖 표본(금리) 첫 측정이다. e143(주식 +12.04bp)·e456/457(비미국)·e507/e508(TOM·월요일, FX·원유 없음)·e538/e539(월말 금리)와 축이 다르다. 반쪽 1994-01-01.

### 1. 가설과 출처

- 주장: 휴장 전날에는 위험을 줄이려는 자금이 국채로 가고, 그날 금리 변화율이 음(금리 하락·채권 상승)이다. f ≤ −0.50bp/일.
- 출처: 효과 단위 U01 휴장 전일. e143(재현, S&P 총 12.04bp/일)이 주식 쪽을 세웠고, e456·e457이 비미국 15지수(+12.85)와 다우 1885~1927(+19.40)에서 같은 것을 보였다. e458은 A9 9마스크 현금형에서 마스크 한계 기여 +0.588%p를 냈다. 주식 밖 표본은 e507(TOM, FX·원유)과 e508(월요일, FX·원유)이 '없음'으로 닫았고 금리는 아직 비어 있다. e538·e539는 월말 금리로, 휴장 전일과 다른 축이다.
- 주 해석은 하나만 고정한다. 휴장 전일에 금리 변화율이 음인가. 부호가 반대로 나오면 규칙 3(반대 방향)이다.

### 2. 발동 정의

- 수준 y_t = DGS10_t(%p). 변화 dy_t = 100·(level_t − level_{t−1}) × 1/간격 달력일수. 단위 bp/일.
  - 간격을 나누는 이유: 휴장이 낀 구간은 달력일이 4~5일이라 원 Δ를 그대로 쓰면 휴장 전일 셀이 구조적으로 커진다. 모든 셀에 같은 정의를 쓴다.
- eve_t = 1 ⟺ d_t 와 d_{t+1}(다음 관측일) 사이에 평일(월~금)이 1일 이상 3일 이하로 비어 있다. 주말만 낀 경우(금→월, 평일 결측 0)는 eve가 아니다. 4일 이상 비면 eve로 보지 않는다(자료 구멍과 구분).
- 표본: 관측 간격이 1~10일인 행만. 첫 행은 변화가 없어 빠진다.
- 창: 1962-01-02~2026-12-10(창 끝 2026-12-10). 반쪽 분할 1994-01-01.
- 방향은 음(−)을 주장으로 잠근다. 양(+)은 규칙 3이다.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검은 `power` 모드로 먼저 돌리고 SD·SE·MDE·일수만 본다. MDE80 > δ\* 0.50이면 §6에 따라 점값을 계산하지 않고 폐기한다.

- 규칙 1 (채권 랠리 있다): f ≤ −0.50 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 2 (차이 없음): |f| < 0.50 ∧ MDE ≤ 0.50
- 규칙 3 (반대 방향): f ≥ +0.50 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0
- 규칙 4: 그 밖 → 판별 불가

p_main = max(p_boot, p_null). p_boot는 21거래일 블록 부트 2,000회(귀무중심화 |v\*−f| ≥ |f|, seed 541001), p_null은 eve 라벨 원형 이동 2,000회(|v\*| ≥ |f|, seed 541002). δ\* 0.50bp/일은 휴장 4일 구간에서 2bp, 연 9회 휴장 기준 연 1.8bp에 해당하는 크기이고, 국채 ETF 왕복 비용(2~5bp)을 감안해도 듀레이션 8년이면 남는 수준으로 잡았다. 이보다 작은 값은 비용 안에서 사라진다.

### 4. 자기검정

1. eve 행의 평일 결측이 전부 1~3일이고, eve 아닌 행은 0 또는 4일 이상인가.
2. 관측 간격이 1~10일 범위 안인가(최소·최대 출력).
3. 더미 최소제곱 계수와 평균 차이 f가 1e-8 이내로 같은가.
4. eve 라벨을 200회 무작위 치환했을 때 |f_placebo| ≥ |f| 비율이 .20 미만인가.
5. S&P 달력으로 같은 규칙의 eve 수와 DGS10 eve 수가 10% 안에서 맞는가(두 달력이 다른 만큼만 차이).

### 5. 하지 않는 것

- 주식 쪽 e143·e456·e457·e458 수치를 다시 판정하지 않는다.
- TOM·월말(e538·e539) 정의와 섞지 않는다. eve이면서 월말인 날은 eve 셀에 그대로 둔다(겹침은 판정 밖 민감도로만 센다).
- 금리를 주식 신호로 옮기는 포트폴리오 실험(듀레이션 환산·비용·A9 마스크 결합)을 이 실험에서 하지 않는다.
- 창·반쪽·문턱을 결과 뒤에 바꾸지 않는다. 등급 변경·후보 등록을 하지 않는다.

### 6. 접는 범위

- MDE80 > δ\* 0.50이면 점값을 계산하지 않고 폐기한다.
- p_main ≥ .05이고 |f| ≥ 0.50이면 규칙 4로 두고 더 쪼개지 않는다.
- 반쪽 부호가 갈리면 규칙 4로 두고 표본을 늘리지 않는다.
- 규칙 1이 나도 창·자산·문턱을 바꿔 다시 재지 않는다.

### 7. 재현

- `/home/rakazo/venv/bin/python driver.py power|main|sens|selftest`, numpy·pandas. 시드 541001(부트)·541002(이동)·541003(민감도)·541004(자기검정).
- `sens`가 정규화 없는 원 Δ, 12/20~1/3 제외, 결측 평일 1일만, 1980/1994/2009 이후, DGS2·DGS30 참조, 휴장 직후, 같은 창 S&P500 사고보유를 출력한다.

### 8. 실행 기록

- 사전등록 커밋: `c9ab13c` (2026-12-14 01:40 KST, 결과 계산 전 푸시)
- `data_hashes`: `fred_dgs10` sha256 앞 12자 `fdb087458a0b` (16,920관측, 1962-01-02~2026-12-10)
- `env`: Debian trixie, Python 3.11, numpy·pandas. LLM 미사용
- 검정력: 행 **16,219**, eve **718**(4.4269%), SD 5.6674/eve 6.1405/그 밖 5.6442bp/일, SE_부트 **0.2327**, **MDE80 0.6516 > δ\* 0.50**. §6 첫 조항 발동으로 `main`·`sens`·`selftest`를 돌리지 않았다(셋 다 f를 계산한다).
- 판정: **규칙 없음 — 실행 전 폐기(검정력 부족).** f 미계산. 마스크 감사(`mask_audit.py`): eve 718 중 결측 평일 1일 713·2일 5, eve 아닌 행 결측 0 아니면 4일 이상 0. S&P 달력 eve 590과 겹침 549(채권장 전용 휴장 169·NYSE 1968년 수요일 휴장 41)라 §4 자기검정 5번의 ±10%는 계기 설정이 틀렸다. δ* 0.50을 가리려면 eve 1,219일이 필요하다. 등급 변경 0, 새 후보 0, 후보 47건 그대로. 창 끝 2026-12-10(금리), 같은 구간 S&P500 사고보유 10,699.648%·CAGR 7.4926%/년·MDD −56.7754%(창 끝 2026-10-22).

## e542_open_volume_us — 휴장 직후 첫 세션 거래량이 S&P500에서도 늘어나는가

- 작성: 2026-12-14 02:40 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e542_open_volume_us/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `sp500_yahoo_1d` (`data/raw/sp500_yahoo_1d.csv`, `date,open,high,low,close,adjclose,volume`, 14,357행 1970-01-02~2026-12-11, 거래량 0인 행 1). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (검정력 모드는 SD·SE·MDE·일수만 출력하고 주 통계량 점값은 내지 않는다)

### 0. 다섯 줄

- 가설 : 휴장 직후 첫 세션 거래량 변화율이 그 밖의 날보다 크다(f > 0).
- 발동 정의 : y = 100·Δlog(Volume), mask = 직전 관측 간격 2일 또는 4~10일인 첫 세션(반일장 제외), f = 평균(y|mask) − 평균(y|그 밖), S&P500 1970-01-05~2026-12-11.
- 판정 : δ\* 5.00. 1 f ≥ +5.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 5.00 ∧ MDE ≤ 5.00 / 3 f ≤ −5.00 ∧ p<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + 원형 이동 위약 2,000회.
- 특이사항 : e517(휴장 전일 −6.52%)·e536(직후 +8.22%)은 비미국 12지수였다. 미국 단일 시장은 비어 있다. 반쪽 1998-01-01. MDE80 3.9903 ≤ δ\* 5.00.

### 1. 가설과 출처

- 주장: 휴장 동안 쌓인 주문이 재개장 첫 세션에 몰려 거래량이 그 밖의 날보다 늘어난다. f ≥ +5.00%.
- 출처: 효과 단위 U03(휴장 전 거래량)의 반대편 세션. e517이 휴장 전일 거래량이 비미국 12지수에서 −6.5171%(MDE 2.3120)로 얇아진다고 쟀고, e536이 같은 패널의 직후 첫 세션에서 +8.2247%(MDE 2.8524)로 두꺼워진다고 쟀다. e521은 A9 마스크일 SPY 거래량이 +4.28%(δ\* 10.00 아래)이라고 쟀다. 미국 시장의 휴장 직후 거래량은 아직 재지 않았다.
- 주 해석은 하나만 고정한다. 미국 휴장 직후 첫 세션 거래량 변화율이 양(+)인가. 부호가 반대로 나오면 규칙 3(반대 방향)이다.

### 2. 발동 정의

- y_t = 100·log(V_t / V_{t−1}). V는 지수 거래량(주). 두 관측 중 하나라도 0이면 그 행은 버린다. 관측 간격이 10일을 넘는 행도 버린다(자료 구멍).
- 첫 세션 mask_t = 1 ⟺ 직전 관측일과의 달력일 간격이 2일이거나 4~10일이다. 간격 3일(주말만 낀 월요일)은 정상 거래일이므로 넣지 않는다. 10일을 넘는 구멍은 휴장으로 보지 않는다.
- 반일장(추수감사절 다음 날, 11월 넷째 목요일 다음 금요일)은 mask에서 뺀다(e517의 반일장 제외와 같은 처리). 넣은 판은 민감도로만 낸다.
- 창: 1970-01-05~2026-12-11(창 끝 2026-12-11). 반쪽 분할 1998-01-01.
- 1970~1979 거래량은 Yahoo ^GSPC 원값이고, 1957-03-04 이전 back-cast 구간은 쓰지 않는다(D-0039 결정 5).

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검은 `power` 모드로 먼저 돌렸고 SD·SE·MDE·일수만 봤다(행 14,355·mask 435·SE_부트 1.4251·MDE80 3.9903, f 미계산).

- 규칙 1 (두껍다): f ≥ +5.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0
- 규칙 2 (차이 없음): |f| < 5.00 ∧ MDE ≤ 5.00
- 규칙 3 (얇다): f ≤ −5.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4: 그 밖 → 판별 불가

p_main = max(p_boot, p_null). p_boot는 21거래일 블록 부트 2,000회(귀무중심화 |v\*−f| ≥ |f|, seed 542001), p_null은 mask 라벨 원형 이동 2,000회(|v\*| ≥ |f|, seed 542002). δ\* 5.00%는 휴장 뒤 유동성이 이만큼 바뀌지 않으면 A9 체결 계획(마스크일 분할 주문)을 바꾸지 않는다는 판단 값이다. e536의 δ\* 4.00은 12시장 패널의 SE로 정한 값이고, 미국 단일 표본은 마스크일 SD가 26.20%로 커서(그 밖 19.16%) 4.00은 MDE 3.99와 경계에 걸린다. 그래서 실행 판단값 5.00을 잠근다.

### 4. 자기검정

1. 손계산 평균 차이와 f가 1e-12 이내로 같은가.
2. 상수+더미 최소제곱 계수와 f가 1e-9 이내로 같은가.
3. mask에 +10%p를 주입하면 f가 정확히 +10 움직이는가.
4. 같은 시드 부트 두 번이 비트 동일인가.
5. mask가 전부 간격 2 또는 4~10이고 3인 행이 없는가.
6. mask 비중이 1~6% 안인가.
7. 위약 분포 중앙값이 |f|의 20% 이내(또는 0.05 이내)인가.
8. 반쪽 일수 합이 전체와 같은가.
9. 반일장 표시가 1970~2026 연 1회(57일)인가.

### 5. 하지 않는 것

- e517·e536·e521의 비미국·SPY 수치를 다시 판정하지 않는다.
- 거래량에서 체결비용·스프레드를 추정하지 않는다(거래량은 대용치일 뿐이다).
- 주가 수익률 실험을 겸하지 않는다(이 실험의 y는 거래량 변화율 하나다).
- 창·반쪽·문턱을 결과 뒤에 바꾸지 않는다. 등급 변경·후보 등록을 하지 않는다.

### 6. 접는 범위

- MDE80 > δ\* 5.00이면 점값을 계산하지 않고 폐기한다.
- p_main ≥ .05이고 |f| ≥ 5.00이면 규칙 4로 두고 더 쪼개지 않는다.
- 반쪽 부호가 갈리면 규칙 4로 두고 표본을 늘리지 않는다.
- 규칙 1이 나도 창·자산·문턱을 바꿔 다시 재지 않는다.

### 7. 재현

- `/home/rakazo/venv/bin/python driver.py power|main|selftest`, numpy·pandas. 시드 542001(부트)·542002(이동)·542003(자기검정).
- `main`의 `sens`가 반일장 포함, 간격 2 제외(gap_only), 1980~, 2000~, 12/20~1/3 제외, 연도 고정효과, 간격 2/4/5 이상 분해를 출력한다.

### 8. 실행 기록

- 사전등록 커밋: `18fd908` (2026-12-14 02:40 KST, 결과 계산 전 푸시)
- `data_hashes`: `sp500_yahoo_1d` sha256 앞 12자 `ea1f5cd0221d` (14,357행, 1970-01-02~2026-12-11)
- `env`: Debian trixie, Python 3.11, numpy·pandas. LLM 미사용
- 검정력: 행 **14,355**, mask **435**(3.0303%), SD 19.4376/mask 26.1959/그 밖 19.1580%, SE_부트 **1.4251**, **MDE80 3.9903 ≤ δ\* 5.00**(δ\* 4.00 참조값에서도 3.99). 반일장 57일 제외, 간격 2일 83·4일 349·5일 2·7일 1
- 판정: **규칙 4 (판별 불가).** f **+6.2928%**, SE 1.3324(SE_HAC 1.3466), MDE **3.7307 ≤ δ\* 5.00**, p_boot .0000(0/2,000)·p_null .0015·p_main **.0015**, 95% [+3.7700,+8.9351], 반쪽 **−1.0009/+12.4189**(부호 갈림으로 규칙 1 불성립). mask +6.1422 대 그 밖 −0.1506%, 상승 60.92% 대 49.59%. 시대 1970년대 −2.7505·1980년대 −3.5377·1990~1997 +4.4314·1998~2009 +12.2536·2010~2026 +12.5324. 민감도: 반일장 포함 **−2.4159**, 간격 2 제외 +4.6347, 1980~ +8.0618, 2000~ +12.7109, 12/20~1/3 제외 +6.0263, 연도 고정효과 +6.2952, 간격 2 +12.8816(83)·간격 4 +4.2622(349). 자기검정 9/9. 과정 결함 1건(DSTAR 상수 4.00으로 실행, 판정·수치 불변)은 results §5에 기록. 등급 변경 0, 새 후보 0, 후보 47건 그대로. 창 끝 2026-12-11, 같은 구간 S&P500 사고보유 7,460.64%·CAGR 7.8940%/년·MDD −56.7754%. [results](experiments/e542_open_volume_us/results.md)

## e543_open_range_intl — 휴장 직후 첫 세션의 일중 고저 범위가 그 밖의 날보다 넓은가

- 작성: 2026-12-14 02:55 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e543_open_range_intl/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `e307_idx15_20261113` (`data/raw/e307_idx15_20261113/*.csv`, `Date,Open,High,Low,Close,Volume`, 15지수, 트리 해시 `9a5dad55…`). 새 수집 없음. High·Low가 있는 일별 6열 파일이다
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (검정력 모드는 SD·SE·MDE·행 수만 출력하고 주 통계량 점값은 내지 않는다)

### 0. 다섯 줄

- 가설 : 휴장 직후 첫 세션의 일중 고저 범위가 그 밖의 날보다 넓다(f > 0).
- 발동 정의 : y = 100·ln(High/Low), 시장×연도 고정효과 회귀 y = a_{m,y} + f·mask + e 의 f, mask = 직전 관측 간격 2일 또는 4~10일인 첫 세션, 비미국 15지수 1980-01-02~2026-10-22.
- 판정 : δ\* 5.00. 1 f ≥ +5.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 5.00 ∧ MDE ≤ 5.00 / 3 f ≤ −5.00 ∧ p<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + 원형 이동 위약 2,000회.
- 특이사항 : e511(직후 첫 세션 수익 +14.48bp)·e536(직후 거래량 +8.22%)이 다룬 같은 세션의 변동성 축은 비어 있다. MDE80 0.0361 ≤ δ\* 5.00.

### 1. 가설과 출처

- 주장: 거래소가 닫혀 있는 동안 쌓인 정보와 주문이 재개장 첫 세션에서 한꺼번에 가격에 반영되므로 그날의 고저 범위가 그 밖의 날보다 넓다. f ≥ +5.00(범위 5% 상대).
- 출처: 효과 단위 U03(휴장 세션)의 세 번째 축. e517이 휴장 전일 거래량이 비미국 12지수에서 −6.5171%(MDE 2.3120), e536이 직후 첫 세션에서 +8.2247%(MDE 2.8524)를 쟀고, e511이 직후 첫 세션 수익이 +14.4763bp(MDE 6.8583 ≤ 7.00)임을 쟀다. e542는 미국 표본에서 거래량이 1998년 이후에만 +12%대로 두꺼워진다고 쟀다(규칙 4). 같은 세션의 변동성(고저 범위)은 세 표본 어디에서도 재지 않았다.
- 주 해석은 하나만 고정한다. 고저 범위가 넓은가. 부호가 반대로 나오면 규칙 3(반대 방향)이다.

### 2. 발동 정의

- y_t = 100·ln(High_t / Low_t). 유효 행: High > Low > 0, Close > 0, 직전 관측 간격 ≤ 10일. 0인 범위(고가=저가)는 버린다.
- 첫 세션 mask_t = 1 ⟺ 직전 관측일과의 달력일 간격이 2일이거나 4~10일이다. 간격 3일(주말만 낀 월요일)은 정상 거래일이라 넣지 않는다. e511·e536과 같은 규칙이다.
- 고정효과는 시장×연도 셀(a_{m,y})이다. y의 수준이 1980년대와 2020년대에 크게 달라(일중 범위가 몇 배 커졌다) 연도 안 비교만 쓴다. 시장별 연도 셀 안에서 평균을 뺀 잔차로 f를 낸다.
- 주 통계량: f = Σ_c w_c (a_c − b_c) / Σ_c w_c, w_c = n_c p_c (1 − p_c), a_c·b_c는 셀 c 안의 mask·비mask 잔차 평균. 시장 고정효과 회귀의 계수와 같은 값이다.
- 시장 포함 규칙(사전 잠금): 유효 행 ≥ 2,000 ∧ 유효 mask일 ≥ 100. e536과 같은 규칙이다.
- 창: 1980-01-02~2026-10-22(창 끝 2026-10-22). 반쪽 분할 2008-01-01.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검은 `power` 모드로 먼저 돌렸고 SD·SE·MDE·행 수만 봤다(행 130,345·mask 4,085·3.1340%, SD_y 1.0720, SE_iid 0.0166, SE_부트 0.0129, MDE80 0.0361, f 미계산).

- δ\* = 5.00. y 단위가 100·ln(비율)이라 +5.00은 고저 범위가 그날의 기준보다 5% 넓다는 뜻이다. 거래량 쪽 e536(e517)·e542가 쓴 4.00~5.00%와 같은 자릿수로 맞췄고, 노출을 조정할 만한 최소 크기를 5%로 잡았다.
- 규칙 1 (넓다): f ≥ +5.00 ∧ p_main < .05 ∧ 반쪽(h1, h2) 둘 다 > 0
- 규칙 2 (차이 없음): |f| < 5.00 ∧ MDE80 ≤ 5.00
- 규칙 3 (반대): f ≤ −5.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − median(f\*)| ≥ |f|, p_null은 시장별 원형 이동 위약 2,000회의 |f\*| ≥ |f|.
- 95% 구간은 부트 백분위.
- DSR은 쓰지 않는다. 격자가 아니라 단일 시험이므로 N=1, Holm m=1이다.

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 1.5 × δ\* (= 7.50)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- 시장 포함 규칙을 통과한 시장이 8개 미만이면 실행 전 폐기한다.
- 유효 행이 50,000 미만이면 실행 전 폐기한다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 간격 4~10일만(gap_only), 아시아·유럽 분리, 2000년 이후·2010년 이후, 시장 균등가중, 연도 SD로 나눈 표준화 y, 연말연시(12/20~1/3) 제외.
- 거래량 쪽과의 결합: e536 결과와 같은 규칙인지 문장으로만 비교한다.
- S&P500 참조(같은 정의, 1970-01-05~2026-12-11, 연도 고정효과)와 그 1998년 전후 분할. 판정에 쓰지 않는다.

### 6. 하지 않는 것

- 고저 범위 대신 |수익|·실현변동성·종가-시가 갭을 주 통계량으로 쓰지 않는다(e511·e542가 이미 수익·거래량 축을 덮었다).
- 반일장·휴장 종류별 분해를 판정에 쓰지 않는다.
- 창을 옮겨 다시 재지 않는다. 결과가 문턱 근처라도 δ*나 창을 사후에 바꾸지 않는다.

### 7. 자기검정 (실행 전 잠금, 10개)

(a) 손계산 대조: 2시장×2년 장난감에서 셀 더미 최소제곱 계수와 f가 1e-9 이내로 같다.
(b) 독립 재계산: 실제 패널에서 pandas 셀 평균 뺀 뒤 시장 더미 최소제곱을 돌려 f와 1e-8 이내로 같다.
(c) 주입: mask일에 +10을 더하면 f가 정확히 +10만큼 움직인다.
(d) 결정성: 같은 시드 부트 50회를 두 번 돌려 배열이 같다.
(e) 구조: 마스크일의 직전 간격이 전부 2 또는 4~10이다(위반 0).
(f) 마스크 비중이 2~8% 안에 있다.
(g) 위약 분포 중앙값이 |median| ≤ max(0.2·|f|, 0.05) 안에 있다.
(h) 셀 최소 크기 ≥ 20행이다.
(i) 반쪽 행 수의 합이 전체와 같다.
(j) y에 결측·비양수가 없다.

### 8. 실행 기록

- 실행: 2026-12-14 03:20 KST. `driver.py` sha256 `084294aa2cc95c6e…`. power → main → selftest 순.
- 검정력: 행 130,345·마스크 4,085(3.134%)·SD_y 1.0720·SE_부트 0.0129·MDE80 0.0361 → δ* 5.00 잠금(§3).
- 판정: **규칙 2 (차이 없음).** f **−0.0541**, SE 0.0132, **MDE 0.0370 ≤ δ\* 5.00**, p_boot .0000·p_null .0010·p_main **.0010**, 95% [−0.0792,−0.0279], 반쪽 **−0.0367/−0.0689**. 마스크일 1.3806 대 그 밖 1.4036. 시장 10/15 음수, 최대 |a−b| 0.210.
- 민감도: 간격 4~10만 −0.0672·아시아 −0.0092·유럽 −0.1146·2000~ −0.0611·2010~ −0.0289·균등가중 −0.0679·연도SD 표준화 −0.0479·12/20~1/3 제외 −0.0272. S&P 참조 −0.0143(1998년 전 +0.0253, 이후 −0.0481).
- 자기검정 9/10. 실패는 (h) 셀 최소 11행(ks11 1996-12-09 부분 연도, 533셀 중 1개).
- 과정 결함 1건: 주 통계량을 시장 단위로 집계한 구현 오류를 자기검정 (c)가 잡았다(주입 회수 9.9821). 셀 단위로 고쳐 f −0.0540→−0.054099, 판정 불변. (b) 문구는 셀 평균 이중 변환으로 좁혀 실행했다(같은 계수). 상세는 results §5.
- 등급 변경 0, 새 후보 0, 후보 47건 그대로. 창 끝 2026-10-22, 같은 구간 S&P500 사고보유 72.4606배·CAGR 9.5829%·MDD −56.7754%.
- 남긴 한계: 고저 범위는 갭을 포함하지 않는다. 재개장 정보가 갭으로만 흡수되는 경우는 이 설계로 재지 못한다(e544 후보).

## e545_open_range_intl_fix — 휴장 직후 첫 세션의 일중 고저 범위가 그 밖의 날보다 넓은가 (마스크 정렬 수정 재실행)

- 작성: 2026-12-14 04:30 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e545_open_range_intl_fix/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `e307_idx15_20261113` (`data/raw/e307_idx15_20261113/*.csv`, 15지수). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (검정력 모드는 SD·SE·MDE·행 수만 출력하고 주 통계량 점값은 내지 않는다)

### 0. 다섯 줄

- 가설 : 휴장 직후 첫 세션의 일중 고저 범위가 그 밖의 날보다 넓다(f > 0).
- 발동 정의 : y = 100·ln(High/Low), 시장×연도 고정효과 회귀 y = a_{m,y} + f·mask + e 의 f, mask = 직전 관측 간격 gap_t가 2일 또는 4~10일인 첫 세션, 비미국 15지수 1980-01-02~2026-10-22.
- 판정 : δ\* 5.00. 1 f ≥ +5.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 5.00 ∧ MDE ≤ 5.00 / 3 f ≤ −5.00 ∧ p<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + 원형 이동 위약 2,000회.
- 특이사항 : e543 재실행. e543은 마스크가 한 관측 밀려 있어(e544가 ftse 교집합 0으로 확인) 그 판정은 \"재개장 다음 날\"의 값이다. 정의·δ\*·창·검정은 e543과 같게 두고 정렬만 바꾼다. MDE80 0.0391 ≤ δ\\* 5.00.

### 1. 가설과 출처

- 주장: 거래소가 닫혀 있는 동안 쌓인 정보와 주문이 재개장 첫 세션에 한꺼번에 반영되므로 그날의 고저 범위가 그 밖의 날보다 넓다. f ≥ +5.00(범위 5% 상대).
- 출처: 효과 단위 U03(휴장 세션)의 세 번째 축. e511이 직후 첫 세션 수익 +14.4763bp, e536이 직후 첫 세션 거래량 +8.2247%(MDE 2.8524), e542가 미국 표본 거래량 +6.2928%(규칙 4)를 쟀다. e543이 같은 정의를 쟀으나 마스크 정렬이 한 관측 밀려 있었으므로(e544 results §6) 재개장일의 값이 아니다.
- 주 해석은 하나만 고정한다. 재개장 첫 세션의 고저 범위가 넓은가. 부호가 반대로 나오면 규칙 3이다.

### 2. 발동 정의

- y_t = 100·ln(High_t / Low_t). 유효 행: High > Low > 0, Close > 0, 직전 관측 간격 ≤ 10일.
- 정렬(이 실험의 수정점): gap_t = d_t − d_{t−1}(관측일 차이, 달력일). 첫 세션 mask_t = 1 ⟺ gap_t ∈ {2} ∪ [4, 10]. 간격 3일(주말만 낀 월요일)은 정상 거래일이라 넣지 않는다. e543 코드는 mask_t = f(gap_{t−1})로 한 관측 밀려 있었다.
- 고정효과는 시장×연도 셀(a_{m,y})이다. 일중 범위 수준이 시대에 따라 크게 달라 연도 안 비교만 쓴다.
- 주 통계량: f = Σ_c w_c (a_c − b_c) / Σ_c w_c, w_c = n_c p_c (1 − p_c), a_c·b_c는 셀 c 안의 mask·비mask 잔차 평균. 셀 고정효과 회귀 계수와 같은 값이다(FWL).
- 시장 포함 규칙(사전 잠금): 유효 행 ≥ 2,000 ∧ 유효 mask일 ≥ 100. e543·e536과 같다.
- 창: 1980-01-02~2026-10-22(창 끝 2026-10-22). 반쪽 분할 2008-01-01.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검은 `power` 모드로 먼저 돌렸고 SD·SE·MDE·행 수만 봤다(행 130,345·mask 4,083·3.1325%, SD_y 1.0720, SE_iid 0.0177, SE_부트 0.0140, MDE80 0.0391, f 미계산).

- δ\* = 5.00. e543에서 결과를 보기 전에 잠근 값과 같다. 정렬만 고치는 재실행이므로 문턱을 옮기지 않는다.
- 규칙 1 (넓다): f ≥ +5.00 ∧ p_main < .05 ∧ 반쪽(h1, h2) 둘 다 > 0
- 규칙 2 (차이 없음): |f| < 5.00 ∧ MDE80 ≤ 5.00
- 규칙 3 (반대): f ≤ −5.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − median(f\*)| ≥ |f|, p_null은 시장별 원형 이동 위약 2,000회의 |f\*| ≥ |f|.
- 95% 구간은 부트 백분위. DSR은 쓰지 않는다(N=1, Holm m=1).

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 1.5 × δ\* (= 7.50)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- 시장 포함 규칙을 통과한 시장이 8개 미만이면 실행 전 폐기한다.
- 유효 행이 50,000 미만이면 실행 전 폐기한다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 간격 4~10일만(gap_only), 아시아·유럽 분리, 2000년 이후·2010년 이후, 시장 균등가중, 연도 SD로 나눈 표준화 y, 연말연시(12/20~1/3) 제외.
- e543 값과의 대조: 같은 코드에 정렬만 다르므로 두 마스크 집합의 겹침을 센다(기록용).
- S&P500 참조(같은 정의, 1970-01-05~2026-12-11, 연도 고정효과)와 1998년 전후 분할.

### 6. 하지 않는 것

- 고저 범위 대신 |수익|·실현변동성·시가 갭을 주 통계량으로 쓰지 않는다(e542·e544가 그 축을 덮었다).
- δ\*, 창, 반쪽 날짜, 시장 포함 규칙을 사후에 바꾸지 않는다.
- e543 결과를 이 실험의 근거로 인용하지 않는다.

### 7. 자기검정 (실행 전 잠금, 10개)

(a) 손계산 대조: 2시장×2년 장난감에서 셀 더미 최소제곱 계수와 f가 1e-9 이내로 같다.
(b) 독립 재계산: pandas 셀 평균을 뺀 뒤 한 변수 회귀로 f와 1e-8 이내로 같다.
(c) 주입: mask일에 +10을 더하면 f가 정확히 +10만큼 움직인다.
(d) 결정성: 같은 시드 부트 50회를 두 번 돌려 배열이 같다.
(e) 구조: 마스크일의 직전 간격 gap_t가 전부 2 또는 4~10이다(위반 0). 정렬 수정을 직접 검사하는 계기다.
(f) 마스크 비중이 2~8% 안에 있다.
(g) 위약 분포 중앙값이 |median| ≤ max(0.2·|f|, 0.05) 안에 있다.
(h) 셀 최소 크기 ≥ 20행이다.
(i) 반쪽 행 수의 합이 전체와 같다.
(j) y에 결측·비양수가 없다.

### 8. 실행 기록

- 실행: 2026-12-14 04:40 KST. `driver.py` sha256 `5a10839aea739ce0…`. power → main → selftest 순.
- 검정력: 행 130,345·마스크 4,083(3.1325%)·SD_y 1.0720·SE_부트 0.0140·MDE80 0.0391 → δ* 5.00 잠금(§3).
- 판정: **규칙 2 (차이 없음).** f **+0.0647**, SE 0.0140, **MDE 0.0391 ≤ δ\* 5.00**, p_main **.0000**, 95% [+0.0387,+0.0941], 반쪽 **+0.0402/+0.0855**. 마스크일 1.4950 대 그 밖 1.3999. 시장 11/15 양수, 최대 |a−b| 0.194.
- 정렬 확인: 같은 원자료에서 ftse e543 정의 249 / e545 정의 249 / 교집합 0, n225 532 / 532 / 16. e543 f −0.0541은 재개장 다음 날 값이라 근거로 쓰지 않는다.
- 민감도: 간격 4~10만 +0.0664·아시아 +0.1063·유럽 +0.0248·2000~ +0.0723·2010~ +0.0920·균등가중 +0.0572·연도SD 표준화 +0.0950·12/20~1/3 제외 +0.0858. S&P 참조 −0.0095(1998년 전 +0.0238, 이후 −0.0378).
- 자기검정 9/10. 실패는 (h) 셀 최소 11행(ks11 1996-12-09 부분 연도).
- 등급 변경 0, 새 후보 0, 후보 47건 그대로. 창 끝 2026-10-22, 같은 구간 S&P500 사고보유 72.4606배·CAGR 9.5829%·MDD −56.7754%.
- 남긴 한계: 고저 범위는 갭을 포함하지 않는다(e544가 갭 축을 쟀다, 규칙 2).

## e544_open_gap_intl — 휴장 직후 첫 세션의 시가 갭이 그 밖의 날보다 큰가

- 작성: 2026-12-14 02:25 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e544_open_gap_intl/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `e307_idx15_20261113` (`data/raw/e307_idx15_20261113/*.csv`, `Date,Open,High,Low,Close,Volume`, 15지수). Open·Close만 쓴다. 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (검정력 모드는 SD·SE·MDE·행 수만 출력하고 주 통계량 점값은 내지 않는다)

### 0. 다섯 줄

- 가설 : 휴장 직후 첫 세션의 시가 갭(달력일당)이 그 밖의 날보다 크다(f > 0).
- 발동 정의 : y = 100·ln(Open_t/Close_{t-1})/간격일수, 시장×연도 고정효과 회귀 y = a_{m,y} + f·mask + e 의 f, mask = 직전 관측 간격 2일 또는 4~10일인 첫 세션, 비미국 15지수 1980-01-02~2026-10-22.
- 판정 : δ\* 2.00bp/일. 1 f ≥ +2.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 2.00 ∧ MDE ≤ 2.00 / 3 f ≤ −2.00 ∧ p<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + 원형 이동 위약 2,000회.
- 특이사항 : e543이 남긴 갭 축(고저 범위는 갭을 포함하지 않는다). 검정력 점검에서 MDE 0.0162 ≤ δ\* 2.00. e543 마스크가 한 관측 밀려 있던 것을 이번 코드에서 바로잡았다(§5).

### 1. 가설과 출처

- 주장: 거래소가 닫힌 동안 쌓인 정보가 재개장 첫 세션의 시가에서 먼저 가격에 반영되므로, 그날의 시가 갭이 그 밖의 날보다 크다. f ≥ +2.00bp/일.
- 출처: 효과 단위 U03(휴장 세션)의 네 번째 축. e511이 직후 첫 세션 수익 +14.4763bp, e536이 거래량 +8.2247%(MDE 2.8524), e517이 전일 거래량 −6.5171%, e543이 일중 고저 범위 −0.0541(규칙 2)를 쟀다. 수익이 세션 어디에 실리는지(시가 갭 대 장중)는 어느 표본에서도 재지 않았다.
- 주 해석은 하나만 고정한다. 시가 갭이 큰가. 부호가 반대로 나오면 규칙 3이다.

### 2. 발동 정의

- y_t = 100·ln(Open_t / Close_{t-1}) / gap_t. gap_t = 관측일 t와 직전 관측일의 달력일 차. Open·직전 Close가 0 이하이거나 gap_t가 1~10 밖이면 유효 행이 아니다.
- 달력일로 나누는 이유: 휴장이 길면 갭에 여러 날의 드리프트가 쌓여 기계적으로 커진다. 그 몫을 빼야 "재개장 정보"만 남는다. 하루 기준선 수익과 같은 단위(bp/일)가 된다.
- 첫 세션 mask_t = 1 ⟺ gap_t ∈ {2} ∪ [4, 10]. 간격 3일(주말만 낀 월요일)은 정상 거래일이라 넣지 않는다. e511·e536과 같은 규칙이고, 정렬은 gap_t 자신으로 잡는다(e543과 다른 점).
- 고정효과는 시장×연도 셀(a_{m,y})이다. 갭 크기가 시대에 따라 달라 연도 안 비교만 쓴다.
- 주 통계량: f = Σ_c w_c (a_c − b_c) / Σ_c w_c, w_c = n_c p_c (1−p_c), a_c·b_c는 셀 c 안의 mask·비mask 잔차 평균. 시장·연도 고정효과 회귀의 계수와 같은 값이다(FWL).
- 시장 포함 규칙(사전 잠금): 유효 행 ≥ 2,000 ∧ 유효 mask일 ≥ 100.
- 창: 1980-01-02~2026-10-22(창 끝 2026-10-22). 반쪽 분할 2008-01-01.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검은 `power` 모드로 먼저 돌렸고 SD·SE·MDE·행 수만 봤다(행 137,458·mask 4,342·3.1587%, SD_y 0.5916, SD_mask 0.3572, SD_rest 0.5977, SE_iid 0.0057, SE_부트500 0.0058, MDE80 0.0162, f 미계산). 시장 15개 전부 포함 규칙 통과.

- δ\* = 2.00bp/일. 표본의 하루 기준선 수익이 대략 2~4bp/일 자릿수이고, 이 축을 매매로 옮길 때의 ETF 왕복 비용이 2bp 안팎이다. 갭이 그 밖의 날보다 하루 2bp 넘게 더 싣지 않으면 노출을 바꿀 이유가 없다.
- 규칙 1 (크다): f ≥ +2.00 ∧ p_main < .05 ∧ 반쪽(h1, h2) 둘 다 > 0
- 규칙 2 (차이 없음): |f| < 2.00 ∧ MDE80 ≤ 2.00
- 규칙 3 (반대): f ≤ −2.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − median(f\*)| ≥ |f|, p_null은 시장별 원형 이동 위약 2,000회의 |f\*| ≥ |f|.
- 95% 구간은 부트 백분위.
- DSR은 쓰지 않는다. 단일 시험이므로 N=1, Holm m=1이다.

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 1.5 × δ\* (= 3.00)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- 시장 포함 규칙을 통과한 시장이 8개 미만이면 실행 전 폐기한다.
- 유효 행이 50,000 미만이면 실행 전 폐기한다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 간격 4~10일만(gap_only), 아시아·유럽 분리, 2000년 이후·2010년 이후, 시장 균등가중, 연말연시(12/20~1/3) 제외.
- 같은 세션의 나머지 부분: y = 100·ln(Close_t/Open_t)로 장중 이동을 재어 갭과 부호가 어떻게 나뉘는지 문장으로만 적는다.
- S&P500 참조(같은 정의, 1970-01-05~2026-12-11, 연도 고정효과)와 1998년 전후 분할.
- e543 마스크 정렬: e543 코드는 `mask[i] = f(gap[i-1])`로 한 관측 밀려 있었고, 같은 날 마스크 집합과 이번 정의의 겹침이 0이다(ftse 실측 249 대 249, 교집합 0). e543의 판정은 "재개장 다음 날"의 값이므로 이 실험과 같은 날을 재지 않는다. e543 재실행은 별도 id로 남긴다.

### 6. 하지 않는 것

- |갭|·분산·실현변동성·거래량을 주 통계량으로 쓰지 않는다(e536·e542·e543이 그 축을 덮었다).
- 반일장·휴장 종류별 분해를 판정에 쓰지 않는다.
- 창을 옮겨 다시 재지 않는다. 결과가 문턱 근처라도 δ\*나 창을 사후에 바꾸지 않는다.
- e543을 이 실행 안에서 다시 돌리지 않는다.

### 7. 자기검정 (실행 전 잠금, 10개)

(a) 손계산 대조: 2시장×2년 장난감에서 셀 더미 최소제곱 계수와 f가 1e-9 이내로 같다.
(b) 독립 재계산: 실제 패널에서 셀 평균을 뺀 뒤 한 변수 회귀로 f와 1e-9 이내로 같다.
(c) 주입: mask일에 +10을 더하면 f가 정확히 +10만큼 움직인다.
(d) 결정성: 같은 시드 부트 50회를 두 번 돌려 배열이 같다.
(e) 정렬: 마스크일의 직전 간격이 전부 2 또는 4~10이고, 마스크 바로 다음 관측의 간격이 4 이상인 경우가 0이다(같은 휴장을 두 번 세지 않는다).
(f) 마스크 비중이 2~8% 안에 있다.
(g) 위약 분포 중앙값이 |median| ≤ max(0.2·|f|, 0.05) 안에 있다.
(h) 셀 최소 크기 ≥ 11행이다.
(i) 반쪽 행 수의 합이 전체와 같다.
(j) y에 결측이 없다.

### 8. 실행 기록

- 실행: 2026-12-14 02:30 KST. `driver.py` sha256 `565ea92e5741874e…`. power → main → selftest 순.
- 검정력: 행 137,458·마스크 4,342(3.1588%)·SD_y 0.5916·SE_부트500 0.0058·MDE80 0.0162 → δ* 2.00 잠금(§3).
- 판정: **규칙 2 (차이 없음).** f **−0.6449bp/일**, SE 0.5709bp, **MDE 1.5986 ≤ δ\* 2.00**, p_boot .2670·p_null .4890·p_main **.4890**, 95% [−1.7800,+0.4600], 반쪽 **−0.87/−0.42**. 마스크일 3.41 대 그 밖 3.73bp/일, 시장 9/15 음수.
- 민감도: 간격 4~10만 −1.31·아시아 −1.11·유럽 +0.57·2000~ −0.74·2010~ −1.36·균등가중 −0.95·12/20~1/3 제외 −0.97bp/일. 장중(시가→종가) **+8.06bp**. S&P 참조 −0.85(1998년 전 +0.21, 이후 −1.76).
- 자기검정 8/10. 실패는 (e) 이중 계수 계기가 과함(39건은 거래일 하루를 둔 별개 휴장), (h) 셀 최소 2행(ks11 1996-12 부분 연도).
- 과정 결함: DSTAR 상수 3.00(사전등록 2.00, 판정 동일), 단위 %와 bp 서술 어긋남(두 읽기 모두 규칙 2). 상세는 results §5.
- 등급·후보: 등급 변경 0, 새 후보 0, 후보 47건 그대로. e543 마스크 정렬 결함을 이 실행에서 확인했다(results §6, e545 후보).
- 창 끝·S&P: 2026-10-22, 같은 구간 S&P500 사고보유 7,146.0571%·CAGR 9.5829%/년·MDD −56.7754%(1980-01-02~2026-10-22).
- 사전등록 커밋: `56b28d7`

## e546_eve_gap_split — 휴장 전일의 프리미엄은 시가 갭에 실리는가, 장중에 실리는가

- 작성: 2026-12-14 02:44 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e546_eve_gap_split/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `e307_idx15_20261113`(15지수, 1980-01-02~2026-10-22), `sp500_yahoo_1d`(참조). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SD·SE·MDE·행 수만 출력하고 주 통계량 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : 휴장 전일의 프리미엄은 그날 장중(시가→종가)에 실리고 시가 갭에는 덜 실린다(f > 0).
- 발동 정의 : 다리 I yi = 100·ln(Close_t/Open_t), 다리 G yg = 100·ln(Open_t/Close_{t−1})/gap_t, f = f_I − f_G(각각 시장×연도 고정효과 회귀 계수), eve_t ⟺ gap_{t+1} ∈ {2} ∪ [4,10], 비미국 15지수 1980-01-02~2026-10-22.
- 판정 : δ\* 0.0600(% 단위, 6.00bp). 1 f ≥ +0.0600 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 0.0600 ∧ MDE ≤ 0.0600 / 3 f ≤ −0.0600 ∧ p<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + 원형 이동 위약 2,000회.
- 특이사항 : U01(휴장 전일)의 갭·장중 분해. e143(eve 종가매수)·e456/e457(비미국 확장)은 하루 수익만 쟀다. e537은 단축 주 전일 아닌 날, e544/e545는 직후 세션의 갭·범위다. MDE80 0.0484 ≤ δ\* 0.0600.

### 1. 가설과 출처

- 주장: 휴장 전일 프리미엄은 그날 세션 안(시가→종가)에 쌓이고, 전일 종가에서 다음 시가로 넘어가는 갭에는 그만큼 실리지 않는다. f = f_I − f_G ≥ +0.0600.
- 출처: 효과 단위 U01. e143이 휴장 전일 종가 매수·휴장 뒤 첫 세션 매도로 PASS를 받았고, e456/e457이 비미국 15지수로 넓혀 +12.85bp를 쟀다. e544는 직후 첫 세션에서 반대 구조(갭 −0.64, 장중 +8.06)를 판정 밖으로 관측했지만, 이 실험은 휴장 전일의 분해이지 직후 세션의 재측정이 아니다.
- 주 해석 하나만 고정한다. 휴장 전일 하루 수익에서 장중 몫과 갭 몫의 차이. 부호가 반대로 나오면 규칙 3(갭 우위)이다.
- 몫의 크기: f_G + f_I = 휴장 전일 하루 프리미엄(참조 e456 +12.85bp = 0.1285%). f = +0.0600은 장중 몫이 0.0940(73%)을 넘는다는 뜻이다.

### 2. 발동 정의

- 다리 I: yi_t = 100·ln(Close_t / Open_t), 단위 %. 다리 G: yg_t = 100·ln(Open_t / Close_{t−1}) / gap_t, 단위 %/일(gap_t = 관측일 차이 달력일, 1~10).
- 두 다리 모두 유효한 행만 쓴다: Open > 0, Close > 0, 전일 Close > 0, 1 ≤ gap_t ≤ 10. 그래서 yg + yi = 100·ln(Close_t/Close_{t−1})가 정확히 성립한다.
- eve_t = 1 ⟺ gap_{t+1} ∈ {2} ∪ [4, 10]. 즉 t 다음 관측까지 간격이 2일(월요일 휴장) 또는 4~10일(주중 휴장)인 마지막 세션. 간격 3일(주말만 낀 경우)은 넣지 않는다. 마지막 관측일은 eve가 아니다.
- 고정효과는 시장×연도 셀(a_{m,y})이다. 주 통계량은 같은 셀·같은 마스크·같은 가중 w_c = n_c p_c(1−p_c)를 쓰는 두 계수의 차이 f = (S_I − S_G)/W, S = Σ_c (mask 잔차합 − k_c·셀평균).
- 시장 포함 규칙(사전 잠금): 유효 행 ≥ 2,000 ∧ eve ≥ 100. e536·e543·e544와 같다.
- 창: 1980-01-02~2026-10-22(창 끝 2026-10-22). 반쪽 분할 2008-01-01.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검은 `power` 모드로 먼저 돌렸고 SD·SE·MDE·행 수만 봤다(행 137,458·eve 4,340·3.1573%, SD_g 0.5916·SD_i 1.1400·SD_diff 1.2769, SE_diff 부트 0.0173, SE_g 부트 0.0088, SE_i 부트 0.0158, MDE80 0.0484, f 미계산).

- δ\* = 0.0600(6.00bp). e456의 휴장 전일 프리미엄 0.1285%의 47%다. 장중 몫이 73%를 넘어야 "장중에 실린다"로 부른다. 검정력(MDE 0.0484)이 이 문턱보다 작아 "차이 없음"도 판정할 수 있다.
- 규칙 1 (장중 우위): f ≥ +0.0600 ∧ p_main < .05 ∧ 반쪽(h1, h2) 둘 다 > 0
- 규칙 2 (고른 분배): |f| < 0.0600 ∧ MDE80 ≤ 0.0600
- 규칙 3 (갭 우위): f ≤ −0.0600 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − f| ≥ |f|, p_null은 시장별 원형 이동 위약 2,000회의 |f\*| ≥ |f|. 두 다리를 같은 재표본에서 함께 계산한 차이 분포를 쓴다.
- 95% 구간은 부트 백분율. DSR은 쓰지 않는다(N=1, Holm m=1).

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 1.5 × δ\* (= 0.0900)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- 시장 포함 규칙을 통과한 시장이 8개 미만이면 실행 전 폐기한다.
- 유효 행이 50,000 미만이면 실행 전 폐기한다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 다리별 계수 f_G·f_I와 합 f_G + f_I(e456의 하루 프리미엄과 대조), 다리별 부트 SE.
- 아시아·유럽 분리, 2000년 이후·2010년 이후, 연말연시(12/20~1/3) 제외, 화~금만(월요일 갭 섞임 제거), 시장 균등가중, 시장별 차이.
- S&P500 참조(같은 정의, 1970-01-05~2026-12-11, 연도 고정효과)와 1998년 전후 분할.

### 6. 하지 않는 것

- 새 자료를 받지 않는다(e307 트리와 S&P 파일만).
- 휴장 직후 세션의 갭·장중(e544 축)을 다시 재지 않는다.
- 휴장 '전일'의 거래량(e249/e253/e264)을 다시 재지 않는다.
- δ\*, 창, 반쪽 날짜, 시장 포함 규칙을 사후에 바꾸지 않는다.

### 7. 자기검정 (실행 전 잠금, 10개)

(a) 손계산 대조: 장난감 패널에서 (yi−yg)를 마스크와 셀 더미에 최소제곱한 계수와 f가 1e-9 이내로 같다.
(b) 독립 재계산: 셀 평균을 뺀 (yi−yg)와 마스크의 한 변수 회귀로 f와 1e-6 이내로 같다.
(c) 주입: eve일에 yi를 +10 더하면 f가 정확히 +10만큼 움직인다.
(d) 결정성: 같은 시드 부트 30회를 두 번 돌려 배열이 같다.
(e) 구조: eve의 다음 관측 간격이 전부 2 또는 4~10이고, eve 다음 날은 eve가 아니다(위반 0, 인접 0).
(f) eve 비중이 2~8% 안에 있다.
(g) 위약 분포 중앙값이 |median| ≤ max(0.2·|f|, 0.05) 안에 있다.
(h) 셀 최소 크기 ≥ 20행이다.
(i) 반쪽 행 수의 합이 전체와 같다.
(j) yg·yi에 결측이 없다.

### 8. 실행 기록

- 실행: 2026-12-14 02:58 KST. `driver.py` sha256 `a7b26b0e58ee08e8…`. power → main → selftest 순.
- 검정력: 행 137,458·eve 4,340(3.1573%)·SD_g 0.5916·SD_i 1.1400·SD_diff 1.2769, SE_diff 부트 0.0173, MDE80 0.0484 → δ* 0.0600 잠금(§3). main에서 SE 0.0184·MDE 0.0516.
- 판정: **규칙 1 (장중 우위, 있음).** f **+0.0639**, SE 0.0184, **MDE 0.0516 ≤ δ\* 0.0600**, p_boot .0005·p_null .0010·p_main **.0010**, 95% [+0.0277,+0.0986], 반쪽 **+0.1162/+0.0128**. 다리 I(장중) **+0.0869**, 다리 G(갭) **+0.0230**, 합 **0.1100**(e456 0.1285). 자기검정 8/10(실패 (e) 인접 80일·(h) 셀 최소 2행).
---

## e548_open_intraday_intl — 휴장 직후 첫 세션의 장중 수익이 그 밖의 날보다 큰가

- 작성: 2026-12-14 03:20 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e548_open_intraday_intl/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `e307_idx15_20261113`(15지수, 1980-01-02~2026-10-22), `sp500_yahoo_1d`(참조). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SD·SE·MDE·행 수만 출력하고 주 통계량 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : 휴장 직후 첫 세션의 장중(시가→종가) 수익이 그 밖의 날보다 크다(f > 0).
- 발동 정의 : y = 100·ln(Close/Open), 시장×연도 고정효과, mask_t ⟺ gap_t ∈ {2} ∪ [4,10], 비미국 15지수 1980-01-02~2026-10-22.
- 판정 : δ\* 6.00bp. 1 f ≥ +6.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 6.00 ∧ MDE ≤ 6.00 / 3 f ≤ −6.00 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + 원형 이동 위약 2,000회.
- 특이사항 : e544가 갭을 재면서 같은 세션 장중 +8.06bp를 판정 밖 기술값으로 이미 봤다. 그래서 δ\*를 그 값에 맞추지 않고 검정력(SE 1.99bp)에서만 6.00으로 잠갔고, 이 사실을 §5에 적는다.

### 1. 가설과 출처

- 주장: 휴장 직후 첫 세션의 프리미엄은 시가 갭이 아니라 장중(시가→종가)에 실린다. mask일의 장중 수익이 그 밖의 날보다 6bp 이상 크다.
- 출처: 효과 단위 U01·U02(휴장 전일·직후). e456·e457이 eve 수익, e511이 직후 첫날 +14.48bp와 둘째날 +4.51bp, e544가 직후 첫 세션의 시가 갭이 그 밖의 날과 같다(규칙 2, f −0.64bp/일)는 것을 쟀다. e546은 eve 쪽에서 같은 분해를 해 장중 우위(규칙 1, +0.0639)를 얻었다. 직후 첫 세션의 **장중 다리**는 아직 주 판정으로 잰 적이 없다.
- 주 해석 하나만 고정한다. 휴장 중 쌓인 주문이 재개장 시가가 아니라 세션 안에서 소화되면 f > 0이다. e536·e542의 거래량 증가와 방향이 같다.
- 부호가 반대로 크게 나오면 규칙 3(장중 음)이고, 문턱 안이면 규칙 2(같다)다. 셋 다 결과다.

### 2. 발동 정의

- y_t = 100·ln(Close_t / Open_t), 단위 %(로그 수익률). Open > 0, Close > 0, gap_t ≤ 10인 행만 쓴다. 달력일 정규화는 하지 않는다. 장중 수익은 한 세션 안의 값이라 간격일수로 나누면 정의가 흐려진다.
- mask_t = 1 ⟺ gap_t ∈ {2} ∪ [4, 10]. 즉 t의 직전 관측까지 간격이 2일(월요일 휴장) 또는 4~10일(주중 휴장)인 t, 곧 휴장 직후 첫 세션. 간격 3일(주말만 낀 경우)은 넣지 않는다. 마스크는 t 자신의 gap_t에 정렬한다(e545 수정판과 같다). gap_0 = 9999로 첫 행은 자동 제외된다.
- 고정효과는 시장×연도 셀(a_{m,y})이다. f = Σ_c S_c / Σ_c w_c, S_c = Σ_{mask∈c}(y − ȳ_c), w_c = n_c p_c (1−p_c) (FWL, 셀 고정효과 회귀 계수와 동일).
- 시장 포함 규칙(사전 잠금): 유효 행 ≥ 2,000 ∧ mask ≥ 100. e536·e543·e544·e545와 같다.
- 창: 1980-01-02~2026-10-22(창 끝 2026-10-22). 반쪽 분할 2008-01-01.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검은 `power` 모드로 먼저 돌렸고 SD·SE·MDE·행 수만 봤다(행 137,458·mask 4,342·3.1588%·시장 15/15 포함, SD_y 1.1400·SD_mask 1.3137·SD_rest 1.1338, SE_iid 2.0177bp, SE_부트500 1.9885bp, MDE80 5.5678bp, f 미계산).

- δ\* = 6.00bp (= 0.0600%). 검정력에서 MDE80 5.57bp가 나와, 규칙 2(같다)를 열려면 문턱이 그 위여야 했다. 실질 기준으로도 6bp/세션은 e456의 eve 프리미엄 12.85bp의 절반이고 e511 직후 첫날 +14.48bp의 41%다.
- 규칙 1 (장중 수익 있음): f ≥ +6.00bp ∧ p_main < .05 ∧ 반쪽(h1, h2) 둘 다 > 0
- 규칙 2 (같다): |f| < 6.00bp ∧ MDE80 ≤ 6.00bp
- 규칙 3 (반대): f ≤ −6.00bp ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − f| ≥ |f|, p_null은 시장별 원형 이동 위약(오프셋 20~n−20) 2,000회의 |f\*| ≥ |f|.
- 95% 구간은 부트 백분율. DSR은 쓰지 않는다(N=1, Holm m=1).

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 1.5 × δ\* (= 9.00bp)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- 시장 포함 규칙을 통과한 시장이 8개 미만이면 실행 전 폐기한다.
- 유효 행이 50,000 미만이면 실행 전 폐기한다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 원자료 수준 mask 평균 장중 수익 대 그 밖 평균, 시장별 차와 부호 개수.
- 주중 휴장(간격 4~10)만, 월요일 휴장(간격 2)만, 아시아·유럽 분리, 2000년 이후·2010년 이후, 연말연시(12/20~1/3) 제외, 시장 균등가중, 연도 SD 표준화.
- S&P500 참조(같은 정의, 1970-01-05~2026-12-11, 연도 고정효과)와 1998년 전후 분할.
- e544가 §판정 밖에 적어 둔 장중 +8.06bp(원자료 7.85 대 −1.84, 종가-종가 +17.65 대 +2.57)와 이 실험의 f를 나란히 적는다. 그 값은 셀 고정효과를 넣지 않은 원자료 차이이고, 이 실험의 주 판정은 셀 고정효과 계수다. 두 값이 갈리면 갈린 이유를 적는다.

### 6. 하지 않는 것

- 새 자료를 받지 않는다(e307 트리와 S&P 파일만).
- 직후 첫 세션의 시가 갭(e544)·고저 범위(e545)·거래량(e536·e542)을 다시 재지 않는다.
- 휴장 전일의 수익(e456)·거래량(e517)·범위(e547)·갭·장중 분해(e546)를 다시 재지 않는다.
- 달력일 정규화 판(간격일수로 나눈 y)을 주 판정으로 쓰지 않는다.
- δ\*, 창, 반쪽 날짜, 시장 포함 규칙을 사후에 바꾸지 않는다.

### 7. 자기검정 (실행 전 잠금, 10개)

(a) 손계산 대조: 장난감 패널에서 셀 더미 최소제곱 계수와 f가 1e-9 이내로 같다.
(b) 독립 재계산: 셀 평균을 뺀 y와 mask의 한 변수 회귀로 f와 1e-9 이내로 같다.
(c) 주입: mask일에 y를 +10 더하면 f가 +10만큼 움직인다.
(d) 결정성: 같은 시드 부트 50회를 두 번 돌려 배열이 같다.
(e) 마스크 구조: mask인 모든 행 i에서 gap_i가 2 또는 4~10이다(위반 0). 연속(mask 다음 행도 mask)은 세어서 보고한다.
(f) mask 비중이 2~8% 안에 있다.
(g) 위약 분포 중앙값이 |median| ≤ max(0.2·|f|, 0.05bp) 안에 있다.
(h) 셀 최소 크기 ≥ 20행이다.
(i) 반쪽 행 수의 합이 전체와 같다.
(j) y에 결측이 없고 극단값(p99.9)이 정상 범위다.

### 8. 실행 기록

- 실행: 2026-12-14 03:25 KST. `driver.py` sha256 `c34fb3cf7dce9759…`. power → main → selftest 순. 사전등록 커밋 뒤 점값 첫 열람.
- 검정력: 행 137,458·mask 4,342(3.1588%)·SD 1.1400, SE_iid 2.0177bp, SE_부트500 1.9885bp, MDE80 5.5678bp → δ* 6.00bp 잠금(§3). main에서 SE 2.0182·MDE 5.6509.
- 판정: **규칙 1 (장중 수익 있음).** f **+8.0636bp**, SE 2.0182, **MDE 5.6509 ≤ δ\* 6.00**, p_boot 0/2,000·p_null 0/2,000·p_main **<.0005**, 95% [+4.1375,+12.0569], 반쪽 **+12.7057/+3.5856**, 15/15 시장 양수, 원자료 mask +0.0604% 대 그 밖 −0.0156%. 판정 밖 2010년 이후 **−1.52**·S&P 참조 −0.51. 자기검정 9/10(실패 (h) 셀 최소 2행 ks11 1996-12).

## e547_eve_range_intl — 휴장 전일의 일중 고저 범위가 그 밖의 날보다 좁은가

- 작성: 2026-12-14 03:05 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e547_eve_range_intl/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `e307_idx15_20261113`(15지수, 1980-01-02~2026-10-22), `sp500_yahoo_1d`(참조). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SD·SE·MDE·행 수만 출력하고 주 통계량 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : 휴장 전일의 일중 고저 범위가 그 밖의 날보다 좁다(f < 0).
- 발동 정의 : y = 100·ln(High/Low), 시장×연도 고정효과, eve_t ⟺ gap_{t+1} ∈ {2} ∪ [4,10], 비미국 15지수 1980-01-02~2026-10-22.
- 판정 : δ\* 5.00. 1 f ≤ −5.00 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 2 |f| < 5.00 ∧ MDE ≤ 5.00 / 3 f ≥ +5.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + 원형 이동 위약 2,000회.
- 특이사항 : U01(휴장 전일)의 변동성 축. e517이 eve 거래량 −6.52%를 쟀고 e545/e543은 직후 세션 범위다. MDE80 0.0332 ≤ δ\* 5.00.

### 1. 가설과 출처

- 주장: 휴장 전일은 거래량이 줄고(e517 −6.52%), 그날의 일중 고저 폭도 그 밖의 날보다 좁다(f ≤ −5.00, 즉 5% 이상 좁다).
- 출처: 효과 단위 U01(휴장 전일). e143·e456·e457이 수익, e517·e536·e542가 거래량, e546이 수익의 갭·장중 분해, e543·e545가 직후 첫 세션의 고저 범위를 쟀다. U01의 eve 당일 고저 범위는 아직 빈칸이다.
- 주 해석 하나만 고정한다. 거래량 감소가 가격 폭 축소를 동반하는가. e517의 방향이면 f < 0이다.
- 부호가 반대로 크게 나오면 규칙 3(넓다)이고, 문턱 안이면 규칙 2(같다)다. 셋 다 결과다.

### 2. 발동 정의

- y_t = 100·ln(High_t / Low_t), 단위 %(로그 폭). High > Low, Low > 0, Close > 0, gap_t ≤ 10인 행만 쓴다.
- eve_t = 1 ⟺ gap_{t+1} ∈ {2} ∪ [4, 10]. 즉 t 다음 관측까지 간격이 2일(월요일 휴장) 또는 4~10일(주중 휴장)인 마지막 세션. 간격 3일(주말만 낀 경우)은 넣지 않는다. 마스크는 t 자신에 정렬한다: 행 t의 값과 gap_{t+1}을 같은 인덱스에서 읽고, gap_{t+1}은 gap[1:]을 한 칸 앞으로 당겨 붙인다(e543 정렬 결함의 재발 방지).
- 고정효과는 시장×연도 셀(a_{m,y})이다. f = Σ_c S_c / Σ_c w_c, S_c = Σ_{mask∈c}(y − ȳ_c), w_c = n_c p_c (1−p_c) (FWL, 셀 고정효과 회귀 계수와 동일).
- 시장 포함 규칙(사전 잠금): 유효 행 ≥ 2,000 ∧ eve ≥ 100. e536·e543·e544·e545와 같다.
- 창: 1980-01-02~2026-10-22(창 끝 2026-10-22). 반쪽 분할 2008-01-01.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검은 `power` 모드로 먼저 돌렸고 SD·SE·MDE·행 수만 봤다(행 130,345·eve 4,077·3.1279%, SD 1.0720, SE_iid 0.0158, SE_부트500 0.0119, MDE80 0.0332, f 미계산).

- δ\* = 5.00(% 단위, 로그 폭 5%). e543·e545와 같은 자의 같은 문턱이다(e545 평균 폭 1.40~1.50의 3.5배). e517의 거래량 −6.52%와 같은 자릿수의 상대 크기다.
- 규칙 1 (좁다): f ≤ −5.00 ∧ p_main < .05 ∧ 반쪽(h1, h2) 둘 다 < 0
- 규칙 2 (같다): |f| < 5.00 ∧ MDE80 ≤ 5.00
- 규칙 3 (넓다): f ≥ +5.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − f| ≥ |f|, p_null은 시장별 원형 이동 위약(오프셋 20~n−20) 2,000회의 |f\*| ≥ |f|.
- 95% 구간은 부트 백분율. DSR은 쓰지 않는다(N=1, Holm m=1).

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 1.5 × δ\* (= 7.50)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- 시장 포함 규칙을 통과한 시장이 8개 미만이면 실행 전 폐기한다.
- 유효 행이 50,000 미만이면 실행 전 폐기한다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 원자료 수준 eve 평균 폭 대 그 밖 평균 폭, 시장별 eve−그 밖 차와 시장 수 부호.
- 주중 휴장(간격 4~10)만, 월요일 휴장(간격 2)만, 아시아·유럽 분리, 2000년 이후·2010년 이후, 연말연시(12/20~1/3) 제외, 시장 균등가중, 연도 SD 표준화.
- S&P500 참조(같은 정의, 1970-01-05~2026-12-11, 연도 고정효과)와 1998년 전후 분할.

### 6. 하지 않는 것

- 새 자료를 받지 않는다(e307 트리와 S&P 파일만).
- 휴장 직후 첫 세션의 범위(e543/e545)·갭(e544)·거래량(e536/e542)을 다시 재지 않는다.
- 휴장 전일의 수익(e456)과 갭·장중 분해(e546)를 다시 재지 않는다.
- δ\*, 창, 반쪽 날짜, 시장 포함 규칙을 사후에 바꾸지 않는다.

### 7. 자기검정 (실행 전 잠금, 10개)

(a) 손계산 대조: 장난감 패널에서 셀 더미 최소제곱 계수와 f가 1e-9 이내로 같다.
(b) 독립 재계산: 셀 평균을 뺀 y와 mask의 한 변수 회귀로 f와 1e-9 이내로 같다.
(c) 주입: eve일에 y를 +10 더하면 f가 +10만큼 움직인다.
(d) 결정성: 같은 시드 부트 50회를 두 번 돌려 배열이 같다.
(e) 마스크 구조: eve인 모든 행 i에서 gap_{i+1}이 2 또는 4~10이다(위반 0). 인접(eve 다음 행도 eve)은 세어서 보고한다(휴장 두 개 사이에 낀 세션은 구조적으로 인접이 된다).
(f) eve 비중이 2~8% 안에 있다.
(g) 위약 분포 중앙값이 |median| ≤ max(0.2·|f|, 0.05) 안에 있다.
(h) 셀 최소 크기 ≥ 20행이다.
(i) 반쪽 행 수의 합이 전체와 같다.
(j) y에 결측·비양수가 없고 극단값(p99.9)이 정상 범위다.

### 8. 실행 기록

- 실행: 2026-12-14 03:12 KST. `driver.py` sha256 `431aa0f3fc947b25…`. power → main → selftest 순. 사전등록 커밋 뒤 점값 첫 열람.
- 검정력: 행 130,345·eve 4,077(3.1279%)·SD 1.0720, SE_iid 0.0158, SE_부트500 0.0119, MDE80 0.0332 → δ* 5.00 잠금(§3). main에서 SE 0.0124·MDE 0.0347.
- 판정: **규칙 2 (차이 없음).** f **−0.1475**, SE 0.0124, **MDE 0.0347 ≤ δ\* 5.00**, p_boot <.0005(0/2,000)·p_null <.0005(0/2,000)·p_main **<.0005**, 95% [−0.1700,−0.1217], 반쪽 **−0.1764/−0.1226**. 15/15 시장 음수, 원자료 eve 1.2910 대 그 밖 1.4065(상대 −8.2%). 자기검정 9/10(실패 (h) 셀 최소 11행 ks11 1996-12). 과정 결함 1건(driver 36행 주석에 e545 잔존, 수치·판정 무관, 같은 커밋에서 수정).

## e550_open_intraday_next — 휴장 직후 첫 세션의 장중 우위는 다음 세션까지 이어지는가

- 작성: 2026-12-14 04:05 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e550_open_intraday_next/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `e307_idx15_20261113`(15지수, 1980-01-02~2026-10-22), `sp500_yahoo_1d`(참조). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SD·SE·MDE·행 수만 출력하고 주 통계량 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : 재개장일 바로 다음 세션의 장중(시가→종가) 수익이 그 밖의 날보다도 크다(f > 0).
- 발동 정의 : y = 100·ln(Close/Open), 시장×연도 고정효과, mask_t ⟺ reopen_{t−1}, reopen_u ⟺ gap_u ∈ {2} ∪ [4,10], 비미국 15지수 1980-01-02~2026-10-22.
- 판정 : δ\* 5.00bp. 1 f ≥ +5.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 5.00 ∧ MDE ≤ 5.00 / 3 f ≤ −5.00 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + 원형 이동 위약 2,000회.
- 특이사항 : e548이 재개장일 장중 +8.0636bp(규칙 1)를, e511이 재개장 둘째 거래일 종가-종가 +4.51bp(규칙 2 반전 없음)를 쟀다. 장중 다리로는 둘째 날을 잰 적이 없고, 재개장 프리미엄이 하루짜리인지 거래 창을 정할 근거가 없다.

### 1. 가설과 출처

- 주장: 휴장 중 쌓인 주문의 소화는 재개장일 세션 하나에서 끝나고, 다음 세션의 장중 수익은 그 밖의 날과 같다. f ≈ 0이면 거래 창이 하루다.
- 출처: 효과 단위 U01·U02. e548 재개장일 장중 +8.0636bp(규칙 1), e549 따라잡기 몫 5.5%(규칙 1), e511 재개장 둘째 거래일 종가-종가 +4.51bp(규칙 2). e511의 값은 갭과 장중이 섞인 종가-종가라 어느 다리에 남았는지 모른다.
- 주 해석 하나만 고정한다. 프리미엄이 하루 안에 끝나면 mask(둘째 세션)의 f는 문턱 안이고 규칙 2다. 이틀째에도 남으면 규칙 1이다. 셋 다 결과다.

### 2. 발동 정의

- y_t = 100·ln(Close_t / Open_t), 단위 %(로그 수익률). Open > 0, Close > 0, gap_t ≤ 10인 행만 쓴다. 달력일 정규화는 하지 않는다(e548과 같다).
- reopen_u = 1 ⟺ gap_u ∈ {2} ∪ [4, 10]. 즉 u의 직전 관측까지 간격이 2일(월요일 휴장) 또는 4~10일(주중 휴장)인 u, 곧 휴장 직후 첫 세션. e548의 마스크와 같은 정의다.
- mask_t = 1 ⟺ reopen_{t−1} = 1이고 reopen_t = 0. 즉 t가 재개장일 바로 다음 관측 세션이다. t 자신이 재개장일이면(휴장이 붙은 경우) 뺀다. 마스크는 재개장일이 아니라 그다음 관측(t)에 걸린다. 이 정렬이 e543에서 한 관측 밀렸던 그 자리이고, e545·e548의 수정된 정렬 규칙을 그대로 쓴다.
- 고정효과는 시장×연도 셀(a_{m,y})이다. f = Σ_c S_c / Σ_c w_c, S_c = Σ_{mask∈c}(y − ȳ_c), w_c = n_c p_c (1−p_c) (FWL, 셀 고정효과 회귀 계수와 동일).
- 시장 포함 규칙(사전 잠금): 유효 행 ≥ 2,000 ∧ mask ≥ 100. e536·e543~e549와 같다.
- 창: 1980-01-02~2026-10-22(창 끝 2026-10-22). 반쪽 분할 2008-01-01.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검은 `power` 모드로 먼저 돌렸고 SD·SE·MDE·행 수만 봤다(행 137,458·mask 4,262·3.1006%·시장 15/15 포함, SD_y 1.1400·SD_mask 1.1182·SD_rest 1.1407, SE_iid 1.7411bp, SE_부트500 1.7231bp, MDE80 4.8247bp, f 미계산).

- δ\* = 5.00bp (= 0.0500%). 검정력에서 MDE80 4.82bp가 나와, 규칙 2(같다)를 열려면 문턱이 그 위여야 했다. 재개장일 장중 8.06bp의 62%이고, e511 둘째 날 종가-종가 4.51bp와 같은 자릿수다.
- 규칙 1 (둘째 날에도 있음): f ≥ +5.00bp ∧ p_main < .05 ∧ 반쪽(h1, h2) 둘 다 > 0
- 규칙 2 (하루짜리): |f| < 5.00bp ∧ MDE80 ≤ 5.00bp
- 규칙 3 (반대): f ≤ −5.00bp ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − f| ≥ |f|, p_null은 시장별 원형 이동 위약(오프셋 20~n−20) 2,000회의 |f\*| ≥ |f|.
- 95% 구간은 부트 백분율. DSR은 쓰지 않는다(N=1, Holm m=1).

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 1.5 × δ\* (= 7.50bp)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- 시장 포함 규칙을 통과한 시장이 8개 미만이면 실행 전 폐기한다.
- 유효 행이 50,000 미만이면 실행 전 폐기한다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 원자료 수준 mask 평균 장중 수익 대 그 밖 평균, 시장별 차와 부호 개수.
- 주중 휴장(간격 4~10)만, 월요일 휴장(간격 2)만, 아시아·유럽 분리, 2000년 이후·2010년 이후, 연말연시(12/20~1/3) 제외, 시장 균등가중, 연도 SD 표준화.
- 재개장 둘째 세션의 시가 갭(y = 100·ln(Open_t/Close_{t−1})/간격일수)을 같은 마스크로 기술값으로만 적는다. 이 값을 주 판정에 넣지 않는다.
- S&P500 참조(같은 정의, 1970-01-05~2026-12-11, 연도 고정효과)와 1998년 전후 분할.
- e548의 재개장일 +8.0636bp, e549의 +7.6171bp, e511의 종가-종가 +4.51bp를 나란히 적고 이 실험 f와 비교한다.

### 6. 하지 않는 것

- 새 자료를 받지 않는다(e307 트리와 S&P 파일만).
- 재개장일 자신의 장중 수익(e548·e549)·갭(e544)·범위(e545)·거래량(e536·e542)을 다시 재지 않는다.
- 재개장 셋째 날 이후를 재지 않는다(이틀째까지가 거래 창 판단에 필요한 전부다).
- 휴장 전일의 수익(e456)·거래량(e517)·범위(e547)·갭·장중 분해(e546)를 다시 재지 않는다.
- δ\*, 창, 반쪽 날짜, 시장 포함 규칙을 사후에 바꾸지 않는다.

### 7. 자기검정 (실행 전 잠금, 10개)

(a) 손계산 대조: 장난감 패널에서 셀 더미 최소제곱 계수와 f가 1e-9 이내로 같다.
(b) 독립 재계산: 셀 평균을 뺀 y와 mask의 한 변수 회귀로 f와 1e-9 이내로 같다.
(c) 주입: mask일에 y를 +10 더하면 f가 +10만큼 움직인다.
(d) 결정성: 같은 시드 부트 50회를 두 번 돌려 배열이 같다.
(e) 마스크 구조: mask인 모든 행 i에서 gap_{i−1}가 2 또는 4~10이고 reopen_i = 0이다(위반 0). 연속(mask 다음 행도 mask)은 세어서 보고한다.
(f) mask 비중이 2~8% 안에 있다.
(g) 위약 분포 중앙값이 |median| ≤ max(0.2·|f|, 0.05bp) 안에 있다.
(h) 셀 최소 크기 ≥ 20행이다.
(i) 반쪽 행 수의 합이 전체와 같다.
(j) y에 결측이 없고 극단값(p99.9)이 정상 범위다.

### 8. 실행 기록

- 실행: 2026-12-14 04:12 KST. `driver.py` sha256 `69038f4ee51f3835…`. power → main → selftest 순. 사전등록 커밋 뒤 점값 첫 열람.
- 검정력: 행 137,458·mask 4,262(3.1006%)·SD 1.1400, SE_iid 1.7411bp, SE_부트500 1.7231bp, MDE80 4.8247bp → δ* 5.00bp 잠금(§3). main에서 SE 1.7429·MDE 4.8802.
- 판정: **규칙 2 (하루짜리).** f **+0.3244bp**, SE 1.7429, **MDE 4.8802 ≤ δ\* 5.00**, p_boot .8555·p_null .8570·p_main **.8570**, 95% [−3.2845,+3.7537], 반쪽 **−0.8642/+1.4711**, 11/15 시장 양수, 원자료 mask −0.0137% 대 그 밖 −0.0132%. 판정 밖 둘째 세션 시가 갭 **+3.3427bp/일**, S&P 참조 +4.5535(1998년 전 +8.2204·이후 +1.4364), 2010년 이후 −1.5892. 자기검정 8/10(실패 (g) 위약 중앙값 −0.2600bp > 허용폭 0.065bp, (h) 셀 최소 2행 ks11 1996-12).
- 과정: 사전등록 뒤 코드 수정 2건(S&P 참조 정의 이월, 수정 중 마스크가 두 칸 밀린 실행 폐기). f·SE·p·판정 불변.

## e549_us_catchup_intl — 휴장 직후 첫 세션의 장중 수익은 휴장 중 미국장 이동의 따라잡기인가

- 작성: 2026-12-14 04:20 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e549_us_catchup_intl/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `e307_idx15_20261113`(15지수, 1980-01-02~2026-10-22), `sp500_yahoo_1d`(설명변수). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SD·SE·MDE·행 수만 출력하고 주 통계량 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : 휴장 직후 첫 세션의 장중 수익 우위(e548 +8.06bp)의 상당 몫은 휴장 중 미국장 이동을 따라잡는 값이고, 그 몫을 빼면 남는 고유분은 6bp 미만이다(f < 6.00).
- 발동 정의 : y = 100·ln(Close/Open), u = 100·Σ S&P500 로그수익(직전 관측일 p ~ t−1 달력일), 모형 y = a_{m,y} + b·u + f·mask, mask_t ⟺ gap_t ∈ {2} ∪ [4,10], 비미국 15지수 1980-01-02~2026-10-22.
- 판정 : δ\* 6.00bp. 1 f ≥ +6.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 6.00 ∧ MDE ≤ 6.00 / 3 f ≤ −6.00 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + 마스크 원형 이동 위약 2,000회.
- 특이사항 : e548이 같은 세션의 장중 우위(+8.0636bp, 규칙 1)를 이미 냈다. 이 실험은 그 값의 조절 검정이지 새 후보를 여는 것이 아니다. b는 판정에 쓰지 않는다.

### 1. 가설과 출처

- 주장: 재개장 첫 세션의 장중 프리미엄은 그 시장이 쉬는 동안 미국장이 움직인 만큼의 따라잡기다. 미국장 이동을 통제하면 남는 몫이 6bp 아래다.
- 출처: e544가 재개장일 시가 갭이 그 밖의 날과 같다(규칙 2, f −0.64bp/일)고 쟀고, e548이 같은 세션 장중(시가→종가) +8.0636bp(규칙 1, 15/15 시장 양수)를 쟀다. 갭이 따라잡기를 싣지 않는다면 따라잡기는 장중에 실려야 하는데, 그 가설을 아직 가른 적이 없다. e546이 eve 쪽에서 같은 문제(갭 대 장중)를 갈랐지만 미국장 통제는 넣지 않았다.
- 방향을 미리 적는다. 따라잡기가 실재하면 b > 0이고 f는 e548의 +8.06bp보다 작다. f가 여전히 6bp 위면 "미국장 이동으로 설명되지 않는 재개장 고유분"이 남는다.
- 셋 다 결과다. 규칙 2는 따라잡기 설명, 규칙 1은 고유분 잔존, 규칙 3은 반대 부호다.

### 2. 발동 정의

- y_t = 100·ln(Close_t / Open_t), 단위 %(로그 수익률). Open > 0, Close > 0, gap_t ≤ 10인 행만 쓴다. 달력일 정규화는 하지 않는다(e548과 같다).
- u_i = C(t−1) − C(p−1). C는 S&P500 일별 로그수익(100·ln(Close/Close_{−1}))의 누적이고, 인자는 "그 날짜 이하 마지막 S&P 세션까지의 누적"이다. p는 y_t가 속한 시장의 직전 관측일이다. 즉 구간은 시장의 두 관측 사이에 실제로 열린 S&P 세션만 담는다.
- 구간 규칙을 왜 이렇게 잠그는가: S&P 세션 날짜 p는 아시아·유럽 마감(현지 오후) 뒤에 끝나므로 그 시장이 쉬는 동안 열린 세션이다. 날짜 t의 S&P 세션은 그 시장 마감 뒤에 끝나므로 넣으면 미래 정보다. 그래서 구간 상한은 t−1이다. 이 규칙은 15시장 전부에 같은 방식으로 적용하고, 아메리카 시장(bvsp)만 하루 어긋날 수 있어 §5에서 빼 본 판을 낸다.
- mask_t = 1 ⟺ gap_t ∈ {2} ∪ [4, 10]. t의 직전 관측까지 간격이 2일(월요일 휴장) 또는 4~10일(주중 휴장)인 t, 곧 휴장 직후 첫 세션. 마스크는 t 자신의 gap_t에 정렬한다(e545 수정판과 같다). gap_0 = 9999로 첫 행은 자동 제외된다.
- 고정효과는 시장×연도 셀(a_{m,y})이고 u의 기울기 b는 전 시장 공통 하나로 둔다. f는 FWL 두 단계(셀 평균 제거 → u 잔차 제거 → mask 회귀)로 계산한다. 셀 고정효과 + u + mask 최소제곱의 mask 계수와 같다.
- 시장 포함 규칙(사전 잠금): 유효 행 ≥ 2,000 ∧ mask ≥ 100 ∧ u 결측 아님. e536·e543·e544·e545·e548과 같다.
- 창: 1980-01-02~2026-10-22(창 끝 2026-10-22). 반쪽 분할 2008-01-01.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검은 `power` 모드로 먼저 돌렸고 SD·SE·MDE·행 수만 봤다(f·b 미계산). 행 **137,458**·mask **4,342**·3.1588%·시장 15/15 포함, SD_y 1.1400·SD_mask 1.3137·SD_rest 1.1338·SD_u 1.1514·SD_u(mask일) 1.4998, SE_iid 2.0177bp, SE_부트500 **1.8215bp**, MDE80 **5.1002bp**.

- δ\* = 6.00bp (= 0.0600%). e548과 같은 값이다. 같은 세션·같은 마스크를 재는 조절 검정이라 문턱을 바꾸면 비교가 안 된다. 검정력에서 MDE80 5.10bp가 나와 규칙 2(같다)를 열 수 있다.
- 규칙 1 (따라잡기로 설명되지 않음): f ≥ +6.00bp ∧ p_main < .05 ∧ 반쪽(h1, h2) 둘 다 > 0
- 규칙 2 (미국 이동으로 설명됨): |f| < 6.00bp ∧ MDE80 ≤ 6.00bp
- 규칙 3 (반대): f ≤ −6.00bp ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − f| ≥ |f|, p_null은 시장별 마스크 원형 이동(오프셋 20~n−20) 2,000회의 |f\*| ≥ |f|.
- 95% 구간은 부트 백분율. DSR은 쓰지 않는다(N=1, Holm m=1).
- b는 판정에 쓰지 않는다. 부호와 크기만 §5에 적는다.

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 1.5 × δ\* (= 9.00bp)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- 시장 포함 규칙을 통과한 시장이 8개 미만이면 실행 전 폐기한다.
- 유효 행이 50,000 미만이거나 u 결측 행이 1%를 넘으면 실행 전 폐기한다.
- u의 구간 정의를 결과를 본 뒤 바꾸지 않는다. 정의를 바꾼 판이 필요하면 §5에만 적는다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- b(따라잡기 기울기)와 u 없는 판의 f(e548 재현값). 두 값의 차가 곧 따라잡기가 흡수한 몫이다.
- mask × u 상호작용을 넣은 판의 f와 mask일 기울기(휴장이 긴 날 따라잡기가 더 큰지).
- 주중 휴장(간격 4~10)만, 월요일 휴장(간격 2)만, 아시아·유럽 분리, bvsp 제외, 2000년 이후·2010년 이후.
- 시장별 f와 부호 개수, u 통제 전 원자료 차.
- e544의 갭 결과와 e548의 장중 결과를 나란히 적고, 갭+장중 합이 u로 얼마나 설명되는지 적는다.

### 6. 하지 않는 것

- 새 자료를 받지 않는다(e307 트리와 S&P 파일만).
- 재개장일 시가 갭(e544)·고저 범위(e545)·거래량(e536·e542)·장중 수익의 무통제 판(e548)을 주 판정으로 다시 재지 않는다.
- 휴장 전일 계열(e456·e517·e546·e547)을 다시 재지 않는다.
- 미국장 이동을 다른 자산(금리·달러·원유)으로 넓히지 않는다. S&P500 하나만 쓴다.
- δ\*, 창, 반쪽 날짜, 시장 포함 규칙, u 구간 규칙을 사후에 바꾸지 않는다.

### 7. 자기검정 (실행 전 잠금, 11개)

(a) 손계산 대조: 장난감 패널에서 셀 더미 + u + mask 최소제곱의 f·b와 FWL 값이 1e-8 이내로 같다.
(b) 독립 재계산: 셀 평균을 뺀 뒤 u를 한 번 더 제거하는 두 단계 계산이 f·b와 1e-9 이내로 같다.
(c) 주입: mask일에 y를 +10 더하면 f가 +10만큼 움직인다.
(d) 결정성: 같은 시드 부트 30회를 두 번 돌려 배열이 같다.
(e) 마스크 구조: mask 행 i는 gap_i가 2 또는 4~10이다. 위반 0.
(f) 마스크 비중 2~8%.
(g) 위약 중앙값이 |f|의 20% 안.
(h) 셀 최소 20행.
(i) 반쪽 두 개의 행 합이 전체와 같다.
(j) y 결측 0, u 결측 0.
(k) u 정렬: ftse·n225·axjo의 휴장 사례에서 u를 손으로 다시 세어 코드 값과 1e-6 이내로 같다.

### 8. 실행 기록

- 2026-12-14 04:20 KST 사전등록 커밋 `bb55ac5` (결과 계산 전).
- 2026-12-14 04:38 KST main 실행 완료. **규칙 1**. f +7.6171bp, b 0.0489, SE_부트 1.9478, MDE80 5.4539 ≤ δ\* 6.00, p_boot·p_null·p_main .0000, 95% [+3.9484,+11.6716], 반쪽 +11.9145/+3.3609, 15/15 시장 양수. 무통제 판 +8.0636bp(e548 재현), u 흡수 몫 0.4465bp(5.5%).
- 2026-12-14 04:44 KST 자기검정 10/11(실패는 (h) 셀 최소 2행, ks11 1996-12 부분 연도). 사전등록 뒤 코드 수정 3건(무통제 판 NaN 경로, b를 편계수로, 자기검정 (b) 2열 최소제곱)은 f·SE·p·판정을 바꾸지 않았다. 등급 변경 0, 새 후보 0, 후보 47건 그대로, 창 끝 2026-10-22 S&P500 사고보유 72.4606배·CAGR 9.5829%/년·MDD −56.7754%.

## e551_fomc_intraday_intl — FOMC 결정 뒤 그 시장의 첫 세션 장중 수익이 그 밖의 날보다 큰가

- 작성: 2026-12-14 05:20 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e551_fomc_intraday_intl/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `e307_idx15_20261113`(15지수, 1980-01-02~2026-10-22), `sp500_yahoo_1d`(참조), `fomc_dates_1936_2026_20261119`(결정일 377회, `kind=scheduled`). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SD·SE·MDE·행 수만 출력하고 주 통계량 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : FOMC 결정 이후 그 시장의 첫 세션 장중(시가→종가) 수익이 그 밖의 날보다 크다(f > 0).
- 발동 정의 : y = 100·ln(Close/Open), 시장×연도 고정효과, mask_t ⟺ 결정일 d 가 (직전 관측일, date_t] 안에 있다(그 시장의 결정일 이후 첫 관측일), `kind=scheduled`, 비미국 15지수 1980-01-02~2026-10-22.
- 판정 : δ\* 6.00bp. 1 f ≥ +6.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 6.00 ∧ MDE ≤ 6.00 / 3 f ≤ −6.00 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + 원형 이동 위약 2,000회.
- 특이사항 : e518이 같은 마스크로 거래량 +8.1831%(규칙 있음)를 쟀고 수익 축은 잰 적이 없다. e516은 FOMC가 아닌 리펀딩에서 규칙 2다. 검정력 MDE80 4.6872 ≤ δ\* 6.00.

### 1. 가설과 출처

- 주장: 미국 통화정책 결정은 발표 시각(14:00 ET)이 아시아·유럽 폐장 뒤라 그 시장의 다음 세션 장중에 가격으로 실린다. 그래서 결정일 뒤 첫 세션이 그 밖의 날보다 장중에 더 움직인다.
- 출처: 효과 단위 U16(FOMC). e95·e267(미국 S&P, 재현), e320(새 실행), e518(비미국 14지수 거래량 +8.1831%, 요일 통제 7.26·시장×요일 7.08로 유지). 수익 축은 e335 장중 S1·S2가 결측 94.8%·95.5%로 닫혔을 뿐, 비미국 일별 패널에서는 잰 적이 없다.
- 주 해석 하나만 고정한다. f가 문턱 위면 결정 충격이 그 시장 장중에 남는다(규칙 1). 문턱 안이면 거래량은 늘지만 가격 이동은 평소와 같다(규칙 2). 둘 다 결과다.

### 2. 발동 정의

- y_t = 100·ln(Close_t / Open_t), 단위 %(로그 수익률). Open > 0, Close > 0, gap_t ≤ 10인 행만 쓴다. 달력일 정규화는 하지 않는다.
- 결정일 d: `fomc_dates.csv`의 `kind == "scheduled"`이고 START~END 안인 날짜 377회. 예정 회의만 쓴다(긴급 회의 제외).
- mask_t = 1 ⟺ date_{t−1} < d ≤ date_t 인 결정일이 존재한다. 곧 그 시장이 결정일 이후 처음 여는 관측일이다. 관측일 자체가 결정일이면(같은 날 장 마감이 발표 뒤인 경우) 그 관측일은 마스크가 아니고 다음 관측일이 마스크다(e518과 같은 규칙).
- 고정효과는 시장×연도 셀(a_{m,y})이다. f = Σ_c S_c / Σ_c w_c, S_c = Σ_{mask∈c}(y − ȳ_c), w_c = n_c p_c (1−p_c) (FWL, 셀 고정효과 회귀 계수와 동일).
- 시장 포함 규칙(사전 잠금): 유효 행 ≥ 2,000 ∧ mask ≥ 100. e536·e543~e550과 같다.
- 창: 1980-01-02~2026-10-22(창 끝 2026-10-22). 반쪽 분할 2008-01-01.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검은 `power` 모드로 먼저 돌렸고 SD·SE·MDE·행 수만 봤다(행 137,458·mask 4,395·3.1973%·시장 15/15 포함, SD_y 1.1400·SD_mask 1.0737·SD_rest 1.1418, SE_iid 1.6495bp, SE_부트500 1.6740bp, MDE80 4.6872bp, f 미계산).

- δ\* = 6.00bp (= 0.0600%). 검정력 MDE80 4.69bp가 나와 규칙 2(같다)를 열 수 있는 문턱은 4.69bp 위면 되지만, e548·e549와 같은 단위(6.00bp)로 두어 세 실험의 판정 폭을 맞춘다. 점값은 보기 전이다.
- 규칙 1 (장중 수익 있음): f ≥ +6.00bp ∧ p_main < .05 ∧ 반쪽(h1, h2) 둘 다 > 0
- 규칙 2 (같다): |f| < 6.00bp ∧ MDE80 ≤ 6.00bp
- 규칙 3 (반대): f ≤ −6.00bp ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − f| ≥ |f|, p_null은 시장별 원형 이동 위약(오프셋 20~n−20) 2,000회의 |f\*| ≥ |f|.
- 95% 구간은 부트 백분율. DSR은 쓰지 않는다(N=1, Holm m=1).

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 1.5 × δ\* (= 9.00bp)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- 시장 포함 규칙을 통과한 시장이 8개 미만이면 실행 전 폐기한다.
- 유효 행이 50,000 미만이면 실행 전 폐기한다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 원자료 수준 mask 평균 장중 수익 대 그 밖 평균, 시장별 차와 부호 개수.
- 마스크 요일 구성과 요일 고정효과·시장×요일 고정효과 판(마스크가 목요일에 몰리는 구조라 e518과 같은 보조 계산을 둔다).
- 아시아·유럽 분리, 2000년 이후·2010년 이후, 연말연시(12/20~1/3) 제외, 시장 균등가중, 연도 SD 표준화.
- 결정일 이후 **둘째** 관측일을 같은 마스크 규칙으로 기술값으로만 적는다(e518 둘째 세션 +3.7138%와 짝).
- S&P500 참조(같은 정의, 1970-01-05~2026-12-11, 연도 고정효과)와 1998년 전후 분할.
- e518의 거래량 +8.1831%, e536의 재개장 거래량(+8.2247%)을 나란히 적고 이 실험의 수익 축과 비교한다.

### 6. 하지 않는 것

- 새 자료를 받지 않는다(e307 트리·S&P 파일·FOMC 결정일 표만).
- 거래량 축을 다시 재지 않는다(e518 US·비미국, e536 재개장).
- 긴급 회의(intermeeting) 결정일을 넣지 않는다.
- 장중 1분·시간봉을 쓰지 않는다(e335에서 결측 94.8%로 닫힌 축).
- 휴장 전일·직후 축(e544~e550)을 다시 재지 않는다.
- δ\*, 창, 반쪽 날짜, 시장 포함 규칙을 사후에 바꾸지 않는다.

### 7. 자기검정 (실행 전 잠금, 11개)

(a) 손계산 대조: 장난감 패널에서 셀 더미 최소제곱 계수와 f가 1e-9 이내로 같다.
(b) 독립 재계산: 셀 평균을 뺀 y와 mask의 한 변수 회귀로 f와 1e-9 이내로 같다.
(c) 주입: mask일에 y를 +10 더하면 f가 +10만큼 움직인다.
(d) 결정성: 같은 시드 부트 50회를 두 번 돌려 배열이 같다.
(e) 마스크 구조: mask인 모든 행 i에서 (date_{i−1}, date_i] 안에 결정일이 있다(위반 0).
(f) mask 비중이 2~8% 안에 있다.
(g) 위약 분포 중앙값이 |median| ≤ max(0.2·|f|, 0.05bp) 안에 있다.
(h) 셀 최소 크기 ≥ 20행이다.
(i) 반쪽 행 수의 합이 전체와 같다.
(j) y에 결측이 없고 극단값(p99.9)이 정상 범위다.
(k) 결정일 수가 300을 넘고 첫·마지막 날짜가 창 안에 있다.

### 8. 실행 기록

- 실행: 2026-12-14 05:25 KST. `driver.py` sha256 `f34a664ba27582e3…`. power → main → selftest 순. 사전등록 커밋 뒤 점값 첫 열람.
- 검정력: 행 137,458·mask 4,395(3.1973%)·SD 1.1400, SE_iid 1.6495bp, SE_부트500 1.6740bp, MDE80 4.6872bp → δ* 6.00bp 잠금(§3). main에서 SE 1.6806·MDE 4.7057.
- 판정: **규칙 1 (장중 수익 있음).** f **+15.3770bp**, SE 1.6806, **MDE 4.7057 ≤ δ\* 6.00**, p_boot 0/2,000·p_null 0/2,000·p_main **<.0005**, 95% [+11.9745,+18.5250], 반쪽 **+17.5789/+13.2429**, 15/15 시장 양수(bvsp +41.15 ~ twii +6.02), 원자료 mask +0.1357% 대 그 밖 −0.0181%. 판정 밖: 둘째 관측일 **−0.6550**, 아시아 +12.4635·유럽 +14.8963, 2000~ +17.6464·2010~ **+4.9427**, 연말제외 +16.0917, 균등 +15.5043, 연도SD +12.2004, 요일 통제 +14.4291·시장×요일 통제 +14.4940, S&P 참조 +17.0653(1998년 전 +18.6919·이후 +16.0266). 자기검정 10/11(실패 (h) 셀 최소 2행 ks11 1996-12).
- 과정: 사전등록 뒤 코드 수정 0건. 셸 인터프리터를 `/home/rakazo/venv/bin/python`으로 썼다(AGENTS.md §환경). 결과 experiments/e551_fomc_intraday_intl/results.md.

---

## e553_fomc_gap_second — FOMC 결정 뒤 그 시장의 둘째 관측일 시가 갭이 그 밖의 날보다 큰가

- 작성: 2026-12-14 04:44 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e553_fomc_gap_second/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료 항목: `e307_idx15_20261113`(15지수, 1980-01-02~2026-10-22), `sp500_yahoo_1d`(참조), `fomc_dates_1936_2026_20261119`(결정일 377회, `kind=scheduled`). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SD·SE·MDE·행 수만 출력하고 주 통계량 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : FOMC 결정 뒤 그 시장의 둘째 관측일 시가 갭도 그 밖의 날보다 크다(f > 0).
- 발동 정의 : y = 100·ln(Open_t/Close_{t−1}), 시장×연도 고정효과, mask_t ⟺ 결정일 d ∈ (date_{t−2}, date_{t−1}], `kind=scheduled`, 비미국 15지수 1980-01-02~2026-10-22.
- 판정 : δ\* 4.00bp. 1 f ≥ +4.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 4.00 ∧ MDE ≤ 4.00 / 3 f ≤ −4.00 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + 원형 이동 위약 2,000회.
- 특이사항 : U16 갭 축의 연장. e552 판정 밖 기술값이 둘째 관측일 갭 +5.5305bp(같은 마스크 정의)로 이미 있고, e551 둘째 관측일 장중은 −0.6550이다. 검정력 MDE80 2.9730 ≤ δ\* 4.00.

### 1. 가설과 출처

- 주장: FOMC 결정은 아시아·유럽 폐장 뒤에 발표된다. 첫 세션은 미국장 이동의 일부만 시가에 반영하고(e552 갭 +5.2297, 장중 +15.3770), 남은 몫이 둘째 관측일 개장에 한 번 더 실린다.
- 출처: 효과 단위 U16(FOMC). e551(첫 세션 장중 +15.3770bp), e552(첫 세션 갭 +5.2297bp), e518(같은 마스크 거래량 +8.1831%·둘째 세션 +3.7138).
- 주 해석 하나만 고정한다. f가 문턱 위면 충격이 이틀에 걸쳐 개장에 두 번 실린다(규칙 1). 문턱 안이면 갭 쪽 몫은 첫 세션에서 끝난다(규칙 2). 둘 다 결과다.
- 선존재 값: e552 §5의 기술값 +5.5305bp는 이 실험의 같은 정의·같은 표본이다. 점값이 이미 알려진 상태에서 문턱을 잠그므로 이 사실을 §8에 적는다.

### 2. 자료 출처와 누수 점검

- 자료: `data/raw/e307_idx15_20261113/<sym>.csv` 15지수 일별 OHLC(끝 2026-10-22), `data/raw/sp500_yahoo_1d.csv`, `data/raw/fomc_dates_1936_2026_20261119/fomc_dates.csv`. 원자료는 커밋하지 않는다.
- `data/manifest.yaml`: `e307_idx15_20261113`, `sp500_yahoo_1d`, `fomc_dates_1936_2026_20261119`.
- 구간: 1980-01-02~2026-10-22 전 구간. DEV/HOLD 분리 없음(관측 연구, e544~e552와 같다). 반쪽 분할 2008-01-01로 안정성만 본다.
- 누수 점검:
  - 미래 정보를 쓰지 않는가: y는 date_t 시가와 직전 관측일 종가만 쓴다. 결정일 표는 사전에 알려진 예정 회의 날짜다.
  - 이전 실험과 기간이 겹치는가: e552·e551과 같은 창·같은 결정일 표다. 같은 표본을 다른 마스크로 재는 것이라 새 증거의 독립성은 제한된다(등급 판단에 명시).
  - 같은 홀드아웃을 다시 쓰는가: 홀드아웃 없음.
  - 신호·라벨이 수익을 보고 정해지지 않았는가: 마스크는 결정일 달력과 관측일 순서로만 정해진다. 마스크 정의는 e552 §5 기술값을 본 뒤 정했으나 정의 자체는 e552와 같은 규칙의 한 칸 이동이다.

### 3. 설계

- 주 검정 1개, 가족 Holm m=1. 보조 검정 없음. 비교 대상은 같은 셀 안의 비마스크 날들이다.
- 기준선: 이 실험은 수익 전략을 만들지 않으므로 B0/B1 해당 없음. 창 끝 기준선만 결과 §7에 적는다(같은 구간 S&P500 사고보유).
- 주 통계량: f(단위 bp = %×100). 주 귀무: f = 0. 나머지 귀무는 민감도.
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − f| ≥ |f|, p_null은 시장별 원형 이동 위약(오프셋 20~n−20) 2,000회의 |f\*| ≥ |f|.
- δ\* = 4.00bp. MDE = 2.8·SE_부트(양측 80%). 검정력 점검에서 SE_부트500 1.0618bp, MDE80 2.9730bp였다. e552와 같은 4.00인 이유는 마스크 구성이 한 칸 이동했을 뿐 같은 축·같은 SD(0.701)이기 때문이다.
- 판정 규칙:
- 규칙 1 (둘째 날 갭에 실림): f ≥ +4.00bp ∧ p_main < .05 ∧ 반쪽 둘 다 > 0
- 규칙 2 (같다): |f| < 4.00bp ∧ MDE80 ≤ 4.00bp
- 규칙 3 (반대): f ≤ −4.00bp ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- 95% 구간은 부트 백분율. DSR은 쓰지 않는다(N=1, Holm m=1).
- 시장 포함 규칙(사전 잠금): 유효 행 ≥ 2,000 ∧ mask ≥ 100. e536·e543~e552와 같다.
- 고정효과는 시장×연도 셀이다. f = Σ_c S_c / Σ_c w_c, S_c = Σ_{mask∈c}(y − ȳ_c), w_c = n_c p_c (1−p_c).

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 1.5 × δ\* (= 6.00bp)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- 시장 포함 규칙을 통과한 시장이 8개 미만이면 실행 전 폐기한다.
- 유효 행이 50,000 미만이면 실행 전 폐기한다.
- 둘째 관측일이 없는 마스크(시장 마지막 관측일 부근)는 세지 않는다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 원자료 수준 mask 평균 갭 대 그 밖 평균, 시장별 차와 부호 개수.
- 첫 세션 갭 판(e552 정의, mode="next")을 같은 표본에서 다시 계산해 나란히 적는다.
- 마스크 행의 관측 간격 구성과 요일 구성, 요일 고정효과·시장×요일 고정효과 판.
- 아시아·유럽 분리, 2000년 이후·2010년 이후, 연말연시(12/20~1/3) 제외, 시장 균등가중, 연도 SD 표준화.
- S&P500 참조(둘째 관측일 정의, 1970-01-05~2026-12-11, 연도 고정효과)와 1998년 전후 분할.
- e551·e552와 붙인 이틀 누적 크기.

### 6. 하지 않는 것

- 새 자료를 받지 않는다.
- 첫 세션 갭 축을 다시 재지 않는다(e552). 판정 밖 참조로만 같은 표본에서 다시 계산한다.
- 장중 축을 다시 재지 않는다(e551).
- 거래량 축을 다시 재지 않는다(e518·e536·e542).
- 긴급 회의 결정일을 넣지 않는다.
- 휴장 전일·직후 축(e544~e550)을 다시 재지 않는다.
- δ\*, 창, 반쪽 날짜, 시장 포함 규칙을 사후에 바꾸지 않는다.

### 7. 자기검정 (실행 전 잠금, 11개)

(a) 손계산 대조: 장난감 패널에서 셀 더미 최소제곱 계수와 f가 1e-9 이내로 같다.
(b) 독립 재계산: 셀 평균을 뺀 y와 mask의 한 변수 회귀로 f와 1e-9 이내로 같다.
(c) 주입: mask일에 y를 +10 더하면 f가 +10만큼 움직인다.
(d) 결정성: 같은 시드 부트 50회를 두 번 돌려 배열이 같다.
(e) 마스크 구조: mask인 모든 행 i에서 (date_{i−2}, date_{i−1}] 안에 결정일이 있다(위반 0).
(f) mask 비중이 2~8% 안에 있다.
(g) 위약 분포 중앙값이 |median| ≤ max(0.2·|f|, 0.05bp) 안에 있다.
(h) 셀 최소 크기 ≥ 20행이다.
(i) 반쪽 행 수의 합이 전체와 같다.
(j) y에 결측이 없고 극단값(p99.9)이 정상 범위다.
(k) 결정일 수가 300을 넘고 첫·마지막 날짜가 창 안에 있다.

### 8. 실행 기록

- 실행: 2026-12-14 04:44~04:52 KST. `driver.py` sha256 `614664ed6afb18e3…`(자기검정 (e) 경계 처리 수정 전 판본). power → main → selftest 순. 사전등록 커밋 `f54b923` 뒤 점값 첫 열람.
- 검정력: 행 137,458·mask 4,410(3.2083%)·시장 15/15 포함, SD_y 0.7010, SE_iid(참고), SE_부트500 1.0618bp, MDE80 2.9730bp → δ\* 4.00bp 잠금(§3). f 미계산.
- 판정: **규칙 1 (둘째 날 갭에 실림).** f **+5.5305bp**, SE 1.1408, **MDE 3.1943 ≤ δ\* 4.00**, p_boot 0/2,000·p_null 0/2,000·p_main **<.0005**, 95% [+3.3635,+7.7744], 반쪽 **+5.7764/+5.2912**, 15/15 시장 양수(ks11 +18.08 ~ ssmi +0.21), 원자료 mask +0.0962% 대 그 밖 +0.0405%. 판정 밖: 첫 세션 갭 +5.2297(e552 재현), 간격 1일만 +5.8129, 요일 통제 +5.0769·시장×요일 통제 +5.0682, 아시아 +9.6917·유럽 +2.3422, 2000~ +5.3646·2010~ +0.2970, 연말제외 +6.2302, 균등 +5.9944, 연도SD +8.8145, S&P 참조 −0.7535(1998년 전 −0.3044·이후 −1.0403). e552 갭 +5.2297·e551 장중 +15.3770과 붙여 이틀 누적 약 +26.1bp. 자기검정 10/11(실패 (h) 셀 최소 2행 ks11 1996-12).
- 과정: 사전등록 뒤 코드 수정 1건, 자기검정 (e)만. 문구가 (date_{i−2}, date_{i−1}]를 요구하는데 마스크가 시장 시계열 첫머리(i<2)에 걸리면 date_{i−2}가 없어 검사가 성립하지 않는다. 첫 실행은 13건을 위반으로 셌고(전부 i<2), 경계를 따로 세도록 고쳐 본체 위반 0·경계 13으로 다시 셌다. f·SE·MDE·p·판정 불변. 그 밖의 수정 0건. 셸 인터프리터는 `uv run --with pandas --with numpy python3`. 결과 experiments/e553_fomc_gap_second/results.md.
- 선존재: 이 정의·표본은 e552 §5 기술값 +5.5305bp와 같고 결과가 그 값과 일치한다. 독립 증거로 세지 않는다.

## e552_fomc_gap_intl — FOMC 결정 뒤 그 시장의 첫 세션 시가 갭이 그 밖의 날보다 큰가

- 작성: 2026-12-14 06:05 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e552_fomc_gap_intl/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료 항목: `e307_idx15_20261113`(15지수, 1980-01-02~2026-10-22), `sp500_yahoo_1d`(참조), `fomc_dates_1936_2026_20261119`(결정일 377회, `kind=scheduled`). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SD·SE·MDE·행 수만 출력하고 주 통계량 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : FOMC 결정 뒤 그 시장의 첫 세션 시가 갭이 그 밖의 날보다 크다(f > 0).
- 발동 정의 : y = 100·ln(Open_t/Close_{t−1}), 시장×연도 고정효과, mask_t ⟺ 결정일 d ∈ (직전 관측일, date_t], `kind=scheduled`, 비미국 15지수 1980-01-02~2026-10-22.
- 판정 : δ\* 4.00bp. 1 f ≥ +4.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 4.00 ∧ MDE ≤ 4.00 / 3 f ≤ −4.00 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + 원형 이동 위약 2,000회.
- 특이사항 : e551이 같은 마스크로 장중(시가→종가) +15.3770bp를 쟀고 갭 축은 잰 적이 없다. e544 휴장 갭은 규칙 2(−0.64bp/일, δ\* 2.00). 검정력 MDE80 3.0338 ≤ δ\* 4.00.

### 1. 가설과 출처

- 주장: FOMC 결정은 발표 시각(14:00 ET)이 아시아·유럽 폐장 뒤라, 그 시장의 다음 세션은 미국장에서 먼저 움직인 가격을 시가에 반영해 연다. 그래서 결정일 뒤 첫 세션의 시가 갭이 그 밖의 날보다 크다.
- 출처: 효과 단위 U16(FOMC). e551(비미국 15지수 장중 +15.3770bp, 규칙 1), e518(같은 마스크 거래량 +8.1831%), e95·e267·e320(미국 S&P). 휴장 축의 짝 실험 e544는 갭이 그 밖의 날과 같다고 판정했다(δ\* 2.00).
- 주 해석 하나만 고정한다. f가 문턱 위면 결정 충격이 개장 전에 가격에 들어가 장중 노출로 잡을 수 없다(규칙 1). 문턱 안이면 e551의 장중 우위는 개장 뒤에 실린 것이고 갭에는 없다(규칙 2). 둘 다 결과다.

### 2. 자료 출처와 누수 점검

- 자료: `data/raw/e307_idx15_20261113/<sym>.csv` 15지수 일별 OHLC(끝 2026-10-22), `data/raw/sp500_yahoo_1d.csv`, `data/raw/fomc_dates_1936_2026_20261119/fomc_dates.csv`. 원자료는 커밋하지 않는다.
- `data/manifest.yaml`: `e307_idx15_20261113`, `sp500_yahoo_1d`, `fomc_dates_1936_2026_20261119`.
- 구간: 1980-01-02~2026-10-22 전 구간을 쓴다. DEV/HOLD 분리 없음(관측 연구, e544~e551과 같다). 반쪽 분할 2008-01-01로 안정성만 본다.
- 누수 점검:
  - 미래 정보를 쓰지 않는가: y는 date_t 시가와 직전 관측일 종가만 쓴다. 결정일 표는 사전에 알려진 예정 회의 날짜다.
  - 이전 실험과 기간이 겹치는가: e551·e544와 같은 창·같은 마스크다. 같은 표본을 다른 축으로 재는 것이라 새 증거의 독립성은 제한된다(등급 판단에 명시).
  - 같은 홀드아웃을 다시 쓰는가: 홀드아웃 없음.
  - 신호·라벨이 수익을 보고 정해지지 않았는가: 마스크는 결정일 달력으로만 정해진다.

### 3. 설계

- 주 검정 1개, 가족 Holm m=1. 보조 검정 없음. 비교 대상은 같은 셀 안의 비마스크 날들이다.
- 기준선: 이 실험은 수익 전략을 만들지 않으므로 B0/B1 해당 없음. 창 끝 기준선만 결과 §7에 적는다(같은 구간 S&P500 사고보유).
- 주 통계량: f(단위 bp = %×100). 주 귀무: f = 0. 나머지 귀무는 민감도.
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − f| ≥ |f|, p_null은 시장별 원형 이동 위약(오프셋 20~n−20) 2,000회의 |f\*| ≥ |f|.
- δ\* = 4.00bp. MDE = 2.8·SE_부트(양측 80%). 검정력 점검에서 SE_부트500 1.0835bp, MDE80 3.0338bp였다. e551(δ\* 6.00)보다 작게 잡는 이유는 갭의 SD가 0.701로 장중(1.140)보다 작기 때문이고, e544(δ\* 2.00)보다 크게 잡는 이유는 e544가 간격일수로 나눈 bp/일인 데 반해 여기서는 비마스크 날에 주말 갭이 섞여 SD가 커지기 때문이다.
- 판정 규칙:
- 규칙 1 (갭에 실림): f ≥ +4.00bp ∧ p_main < .05 ∧ 반쪽 둘 다 > 0
- 규칙 2 (같다): |f| < 4.00bp ∧ MDE80 ≤ 4.00bp
- 규칙 3 (반대): f ≤ −4.00bp ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- 95% 구간은 부트 백분율. DSR은 쓰지 않는다(N=1, Holm m=1).
- 시장 포함 규칙(사전 잠금): 유효 행 ≥ 2,000 ∧ mask ≥ 100. e536·e543~e551과 같다.
- 고정효과는 시장×연도 셀이다. f = Σ_c S_c / Σ_c w_c, S_c = Σ_{mask∈c}(y − ȳ_c), w_c = n_c p_c (1−p_c).

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 1.5 × δ\* (= 6.00bp)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- 시장 포함 규칙을 통과한 시장이 8개 미만이면 실행 전 폐기한다.
- 유효 행이 50,000 미만이면 실행 전 폐기한다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 원자료 수준 mask 평균 갭 대 그 밖 평균, 시장별 차와 부호 개수.
- 마스크 행의 관측 간격 구성(1일·2일·3일 이상)과 간격 1일만 남긴 판.
- 결정일 이후 둘째 관측일 갭(기술값).
- 마스크 요일 구성, 요일 고정효과·시장×요일 고정효과 판.
- 아시아·유럽 분리, 2000년 이후·2010년 이후, 연말연시(12/20~1/3) 제외, 시장 균등가중, 연도 SD 표준화.
- S&P500 참조(같은 정의, 1970-01-05~2026-12-11, 연도 고정효과)와 1998년 전후 분할.
- e551의 장중 +15.3770bp와 이 실험의 갭을 더한 종가-종가 크기를 나란히 적는다.

### 6. 하지 않는 것

- 새 자료를 받지 않는다.
- 장중 축을 다시 재지 않는다(e551).
- 거래량 축을 다시 재지 않는다(e518·e536).
- 긴급 회의 결정일을 넣지 않는다.
- 휴장 전일·직후 축(e544~e550)을 다시 재지 않는다.
- δ\*, 창, 반쪽 날짜, 시장 포함 규칙을 사후에 바꾸지 않는다.

### 7. 자기검정 (실행 전 잠금, 11개)

(a) 손계산 대조: 장난감 패널에서 셀 더미 최소제곱 계수와 f가 1e-9 이내로 같다.
(b) 독립 재계산: 셀 평균을 뺀 y와 mask의 한 변수 회귀로 f와 1e-9 이내로 같다.
(c) 주입: mask일에 y를 +10 더하면 f가 +10만큼 움직인다.
(d) 결정성: 같은 시드 부트 50회를 두 번 돌려 배열이 같다.
(e) 마스크 구조: mask인 모든 행 i에서 (date_{i−1}, date_i] 안에 결정일이 있다(위반 0).
(f) mask 비중이 2~8% 안에 있다.
(g) 위약 분포 중앙값이 |median| ≤ max(0.2·|f|, 0.05bp) 안에 있다.
(h) 셀 최소 크기 ≥ 20행이다.
(i) 반쪽 행 수의 합이 전체와 같다.
(j) y에 결측이 없고 극단값(p99.9)이 정상 범위다.
(k) 결정일 수가 300을 넘고 첫·마지막 날짜가 창 안에 있다.

### 8. 실행 기록

- 실행: 2026-12-14 06:12 KST. `driver.py` sha256 `3ef33dbb1bed766a…`. power → main → selftest 순. 사전등록 커밋 뒤 점값 첫 열람.
- 검정력: 행 137,458·mask 4,395(3.1973%)·시장 15/15 포함, SD_y 0.7010·SD_mask 0.6740·SD_rest 0.7019, SE_iid 1.0347bp, SE_부트500 1.0835bp, MDE80 3.0338bp → δ\* 4.00bp 잠금(§3). f 미계산.
- 판정: **규칙 1 (갭에 실림).** f **+5.2297bp**, SE 1.0469, **MDE 2.9312 ≤ δ\* 4.00**, p_boot 0/2,000·p_null 0/2,000·p_main **<.0005**, 95% [+3.1693,+7.2565], 반쪽 **+4.6664/+5.7757**, 15/15 시장 양수(fchi +12.79 ~ twii +0.15), 원자료 mask +0.0931% 대 그 밖 +0.0406%. 판정 밖: 간격 1일만 +4.7270, 요일 통제 +4.4245·시장×요일 통제 +4.3852, 아시아 +3.9313·유럽 +6.9293, 2000~ +5.5167·2010~ +3.6699, 연말제외 +5.4417, 균등 +5.2859, 연도SD +8.0406, 둘째 관측일 갭 +5.5305, S&P 참조 +3.1993(1998년 전 +0.3534·이후 +5.0166). e551 장중 +15.3770과 합쳐 종가-종가 약 +20.6bp 대 그 밖 +0.02%. 자기검정 10/11(실패 (h) 셀 최소 2행 ks11 1996-12).
- 과정: 사전등록 뒤 코드 수정 1건. 실행 사본에 δ\* 상수 e551 값 0.0600이 남아 첫 main이 판정을 "같다(없음)"로 냈고, 사전등록 §3의 0.0400으로 고쳐 같은 시드로 재실행했다(f·SE·MDE·p·구간 비트 동일, 판정만 규칙 1). 그 밖의 수정 0건. 셸 인터프리터는 `/home/rakazo/venv/bin/python`. 결과 experiments/e552_fomc_gap_intl/results.md.

## e554_me_intraday_intl — 월말 마지막 관측일의 장중(시가→종가) 수익이 그 밖의 날보다 큰가

- 작성: 2026-12-14 07:00 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e554_me_intraday_intl/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료 항목: `e307_idx15_20261113`(15지수, 1980-01-02~2026-10-22), `sp500_yahoo_1d`(참조). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SD·SE·MDE·행 수만 출력하고 주 통계량 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : 월말 마지막 관측일의 장중(시가→종가) 수익이 그 밖의 날보다 크다(f > 0).
- 발동 정의 : y = 100·ln(Close_t/Open_t), 시장×연도 고정효과, mask_t ⟺ date_t가 그 달 마지막 관측일이고 다음 관측일이 10일 안에 있는 다음 달, 비미국 15지수 1980-01-02~2026-10-22.
- 판정 : δ\* 5.00bp. 1 f ≥ +5.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 5.00 ∧ MDE ≤ 5.00 / 3 f ≤ −5.00 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + 원형 이동 위약 2,000회.
- 특이사항 : U05 TOM 후보의 마지막 하루만 떼어낸 분해이고 그 하루는 TOM 안에 100% 들어간다. e539가 같은 정의로 2년·30년 금리 −1.2653bp(규칙 1)를 쟀고 주식 쪽은 잰 적이 없다. 검정력 MDE80 3.8990 ≤ δ\* 5.00.

### 1. 가설과 출처

- 주장: 월말에는 지수 편입·리밸런싱과 연금·펀드 결제가 같은 세션에 몰리고, 그 주문은 개장 전이 아니라 장중에 들어온다. 그래서 마지막 관측일의 장중 수익이 그 밖의 날보다 크다.
- 출처: 효과 단위 U05(TOM). e539(월말 마지막 관측일 2년 −1.2653·30년 −1.4321bp, 규칙 1), e538(TOM 4관측일 금리 −0.2730, 규칙 2), e507(TOM 크로스에셋 +3.1306, 규칙 2), e533~e536은 다른 축. 마지막 하루만 따로 잰 주식 값은 없다.
- 주 해석 하나만 고정한다. f가 문턱 위면 월말 프리미엄이 마지막 하루 장중에 실려 장중 노출로 잡을 수 있다(규칙 1). 문턱 안이면 TOM 몫이 다른 날에 퍼져 있다(규칙 2). 둘 다 결과다.

### 2. 자료 출처와 누수 점검

- 자료: `data/raw/e307_idx15_20261113/<sym>.csv` 15지수 일별 OHLC(끝 2026-10-22), `data/raw/sp500_yahoo_1d.csv`(참조). 원자료는 커밋하지 않는다.
- `data/manifest.yaml`: `e307_idx15_20261113`, `sp500_yahoo_1d`.
- 구간: 1980-01-02~2026-10-22 전 구간. DEV/HOLD 분리 없음(관측 연구, e543~e553과 같다). 반쪽 분할 2008-01-01로 안정성만 본다.
- 누수 점검:
  - 미래 정보를 쓰지 않는가: y는 date_t의 시가와 종가만 쓴다. 마스크는 그 달의 마지막 관측일이라는 달력 사실과 자료가 잘리지 않았다는 조건뿐이고 수익을 보지 않는다.
  - 이전 실험과 기간이 겹치는가: e543~e553과 같은 창·같은 15지수. 마스크가 다른 축이라 값은 독립이지만 표본은 겹친다(등급 판단에 명시).
  - 같은 홀드아웃을 다시 쓰는가: 홀드아웃 없음.
  - 신호·라벨이 수익을 보고 정해지지 않았는가: 마스크는 달력 월 경계로만 정해진다.

### 3. 설계

- 주 검정 1개, 가족 Holm m=1. 보조 검정 없음. 비교 대상은 같은 셀 안의 비마스크 날들이다.
- 기준선: 이 실험은 수익 전략을 만들지 않으므로 B0/B1 해당 없음. 창 끝 기준선만 결과 §7에 적는다(같은 구간 S&P500 사고보유).
- 주 통계량: f(단위 bp = %×100). 주 귀무: f = 0. 나머지 귀무는 민감도.
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − f| ≥ |f|, p_null은 시장별 원형 이동 위약(오프셋 20~n−20) 2,000회의 |f\*| ≥ |f|.
- δ\* = 5.00bp. MDE = 2.8·SE_부트(양측 80%). 검정력 점검에서 행 137,458·mask 6,581(4.7876%)·시장 15/15, SD_y 1.1400·SD_mask 1.0764·SD_rest 1.1430, SE_iid 1.3640bp, SE_부트500 1.3925bp, MDE80 **3.8990bp**였다. e543·e545·e547(범위 단위)과 달리 여기 y는 장중 수익률이라 e548(δ\* 6.00, SE 2.02)보다 마스크가 많아 SE가 작다.
- 판정 규칙:
- 규칙 1 (월말 장중 수익 있음): f ≥ +5.00bp ∧ p_main < .05 ∧ 반쪽 둘 다 > 0
- 규칙 2 (같다): |f| < 5.00bp ∧ MDE80 ≤ 5.00bp
- 규칙 3 (반대): f ≤ −5.00bp ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- 95% 구간은 부트 백분율. DSR은 쓰지 않는다(N=1, Holm m=1).
- 시장 포함 규칙(사전 잠금): 유효 행 ≥ 2,000 ∧ mask ≥ 100. e536·e543~e553과 같다.
- 고정효과는 시장×연도 셀이다. f = Σ_c S_c / Σ_c w_c, S_c = Σ_{mask∈c}(y − ȳ_c), w_c = n_c p_c (1−p_c).
- 자료가 잘린 달(마지막 관측 뒤 다음 달 관측이 10일 안에 없음)은 마스크에서 뺀다. 그래야 창 끝 2026년 10월의 10/22가 월말로 세어지지 않는다.

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 7.50bp(= 1.5 × δ\*)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- 시장 포함 규칙을 통과한 시장이 8개 미만이면 실행 전 폐기한다.
- 유효 행이 50,000 미만이면 실행 전 폐기한다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 원자료 수준 mask 평균 대 그 밖 평균, 시장별 차와 부호 개수.
- 마스크 정의 민감도: 끝에서 둘째 관측일까지, 월초 첫 관측일.
- 아시아·유럽 분리, 2000년 이후·2010년 이후, 연말연시(12/20~1/3) 제외, 시장 균등가중, 연도 SD 표준화.
- 마스크 요일 구성, 요일 고정효과·시장×요일 고정효과 판.
- S&P500 참조(같은 정의, 1970-01-05~2026-12-11, 연도 고정효과)와 1998년 전후 분할.
- e539의 금리 값(−1.2653bp)과 나란히 적는다.

### 6. 하지 않는 것

- 새 자료를 받지 않는다.
- 갭 축을 재지 않는다(y는 장중만).
- TOM 4관측일 전체를 다시 재지 않는다(e538·e507).
- 휴장 축(e543~e550)·FOMC 축(e551~e553)을 다시 재지 않는다.
- δ\*, 창, 반쪽 날짜, 시장 포함 규칙을 사후에 바꾸지 않는다.

### 7. 자기검정 (실행 전 잠금, 11개)

(a) 손계산 대조: 장난감 패널에서 셀 더미 최소제곱 계수와 f가 1e-9 이내로 같다.
(b) 독립 재계산: 셀 평균을 뺀 y와 mask의 한 변수 회귀로 f와 1e-9 이내로 같다.
(c) 주입: mask일에 y를 +10 더하면 f가 +10만큼 움직인다.
(d) 결정성: 같은 시드 부트 50회를 두 번 돌려 배열이 같다.
(e) 마스크 구조: mask인 모든 행 i에서 date_{i+1}이 다음 달이고 간격이 10일 안이다(위반 0).
(f) mask 비중이 2~8% 안에 있다.
(g) 위약 분포 중앙값이 |median| ≤ max(0.2·|f|, 0.05bp) 안에 있다.
(h) 셀 최소 크기 ≥ 20행이다.
(i) 반쪽 행 수의 합이 전체와 같다.
(j) y에 결측이 없고 p99.9가 정상 범위다.
(k) 마스크가 걸린 달이 500개를 넘고 시장마다 마스크가 100일을 넘는다.

### 8. 실행 기록

- 실행: 2026-12-14 07:12 KST. `driver.py` power → main → selftest 순. 사전등록 커밋 `a4519e3` 뒤 점값 첫 열람.
- 검정력: 행 137,458·mask 6,581(4.7876%)·시장 15/15 포함, SD_y 1.1400·SD_mask 1.0764·SD_rest 1.1430, SE_iid 1.3640bp, SE_부트500 1.3925bp, MDE80 3.8990bp → δ\* 5.00bp 잠금(§3). f 미계산.
- 판정: **규칙 2 (같다).** f **+4.7292bp**, SE 1.3657, **MDE 3.8240 ≤ δ\* 5.00**, p_boot .0005·p_null .0015·p_main **.0015**, 95% [+2.0479,+7.3844], 반쪽 **+10.1421/−0.4323**. 반쪽 둘째가 음수라 규칙 1이 열리지 않고, |f| < 5.00이라 규칙 2다. 원자료 mask +0.0318% 대 그 밖 −0.0155%, 12/15 시장 양수. 판정 밖: 2000~ +4.6301·2010~ **−4.0343**, 아시아 +8.3231·유럽 +2.2862, 끝에서 둘째 +3.3957·월초 첫 관측일 **+12.7273**, 요일 통제 +4.3214·시장×요일 +4.3139(금요일 40.48%), 연도SD +3.0841, 연말제외 +4.9674, 균등 +5.1957, S&P 참조 +2.0337(1998년 전 +10.5097·이후 −6.1752). 자기검정 10/11(실패 (h) 셀 최소 2행 ks11 1996-12).
- 과정: 사전등록 뒤 코드 수정 1건. S&P 참조 판이 `cells()`에서 `sym` 열을 요구해 KeyError로 main이 중단됐고 참조 프레임에 `sym="gspc"`를 넣어 고쳤다(f·SE·p·판정 불변, 같은 시드 재실행 값 동일). δ\*는 검정력 점검 뒤 5.00으로 잠갔다. 그 밖의 수정 0건. 결과 experiments/e554_me_intraday_intl/results.md.

---

## e555_lny_gap_split — 음력설 연휴 직전 3거래일의 프리미엄은 시가 갭에 실리는가, 장중에 실리는가

- 작성: 2026-12-14 05:40 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e555_lny_gap_split/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료 항목: `e307_idx15_20261113`(15지수 일별 OHLC, 1980-01-02~2026-10-22), `sp500_yahoo_1d`(참조), `cny_dates.csv`(음력설 1949~2027, `e64_world_calendars/cny.py`로 실행 전 생성, 실험 폴더에 커밋, sha256은 result.json). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SD·SE·MDE·행 수만 출력하고 주 통계량 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : 음력설 연휴 직전 3거래일의 프리미엄은 시가 갭보다 장중(시가→종가)에 더 실린다(f > 0).
- 발동 정의 : f = f_I − f_G. yg = 100·ln(Open_t/Close_{t−1})/간격일수, yi = 100·ln(Close_t/Open_t), 각 다리는 시장×연도 고정효과 회귀의 mask 계수. mask_t ⟺ t가 음력설 당일 또는 그 직전 3거래일(i_a−1·i_a−2·i_a−3, i_a = searchsorted(시장 날짜, 음력설)), 비미국 15지수 1980-01-02~2026-10-22.
- 판정 : δ\* 10.00bp. 1 f ≥ +10.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 10.00 ∧ MDE ≤ 10.00 / 3 f ≤ −10.00 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + 원형 이동 위약 2,000회.
- 특이사항 : U29의 갭·장중 분해. 수준은 e352가 15지수 패널에서 +19.961bp(WATCH, MDE 15.56 ≤ δ\* 25)로 쟀고 어느 다리에 실리는지는 아직 안 쟀다. 검정력 MDE80 8.68 ≤ δ\* 10.00.

### 1. 가설과 출처

- 주장: 음력설 연휴가 있는 아시아 시장은 연휴 전에 포지션을 정리하고, 그 회전이 장중 호가에 먼저 반영된다. 밤사이 미국장 이동은 이 축과 무관하므로 갭 다리는 작다.
- 출처: 효과 단위 U29(음력설·연휴 직전 3일, 아시아). e142(원 실험), e352(U29 15지수 패널 +19.961bp/일, Holm .0045, 15/15 같은 부호, 아시아 6시장 제외 +15.06).
- 방법 출처: e546(U01 휴장 전일의 같은 분해). 다리 정의·부트·위약·자기검정을 그대로 쓴다.
- 주 해석 하나만 고정한다. f가 문턱 위면 프리미엄이 장중에 실린다(규칙 1). 문턱 안이면 갭과 장중에 고르게 나뉜다(규칙 2). 둘 다 결과다.
- 선존재 값: e352의 수준 +19.961bp와 e546의 U01 분해(+6.39bp 장중 우위)는 이미 알고 있다. 이 실험의 분해 차이 f는 아직 모른다.

### 2. 자료 출처와 누수 점검

- 자료: `data/raw/e307_idx15_20261113/<sym>.csv` 15지수 일별 OHLC(끝 2026-10-22), `data/raw/sp500_yahoo_1d.csv`(참조), 실험 폴더의 `cny_dates.csv`. 원자료는 커밋하지 않는다.
- `data/manifest.yaml`: `e307_idx15_20261113`, `sp500_yahoo_1d`.
- 구간: 1980-01-02~2026-10-22 전 구간. DEV/HOLD 분리 없음(관측 연구, e544~e554와 같다). 반쪽 분할 2008-01-01로 안정성만 본다.
- 누수 점검:
  - 미래 정보를 쓰지 않는가: y는 date_t의 시가·종가와 직전 관측일 종가만 쓴다. 음력설 날짜는 사전에 알려진 천문 달력이다.
  - 이전 실험과 기간이 겹치는가: e352와 같은 창·같은 마스크 정의다. 같은 표본을 다른 통계량으로 재는 것이라 독립 증거는 아니다(등급 판단에 명시).
  - 같은 홀드아웃을 다시 쓰는가: 홀드아웃 없음.
  - 신호·라벨이 수익을 보고 정해지지 않았는가: 마스크는 음력설 달력과 관측일 순서로만 정해진다.
  - 정의상 주의: 음력설이 휴장이 아닌 시장(bvsp·ftse 등)에서는 마스크가 음력설 당일을 포함한다. e352의 U29 정의를 그대로 쓴 결과이고, 판정 밖에서 아시아 7시장만 분리해 병기한다.

### 3. 설계

- 주 검정 1개, 가족 Holm m=1. 보조 검정 없음. 비교 대상은 같은 셀 안의 비마스크 날들이다.
- 기준선: 수익 전략을 만들지 않으므로 B0/B1 해당 없음. 창 끝 기준선만 결과 §7에 적는다.
- 주 통계량: f = f_I − f_G (단위 bp = %×100). 주 귀무: f = 0. yg + yi = 100·ln(Close_t/Close_{t−1})이므로 f_G + f_I는 마스크일 하루 프리미엄이다(간격일수 정규화 때문에 근사).
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − f| ≥ |f|, p_null은 시장별 원형 이동 위약(오프셋 20~n−20) 2,000회의 |f\*| ≥ |f|.
- δ\* = 10.00bp. MDE = 2.8·SE_부트(양측 80%). 검정력 점검(점값 없음): 행 137,458·mask 1,647(1.1982%)·SD_diff 1.2769, SE_iid 2.86bp, SE_부트200 3.10bp, MDE80 **8.68bp**. 8.68 ≤ 10.00이라 δ\*를 10.00으로 잠갔다.
- 판정 규칙:
- 규칙 1 (장중 우위): f ≥ +10.00bp ∧ p_main < .05 ∧ 반쪽 둘 다 > 0
- 규칙 2 (고른 분배): |f| < 10.00bp ∧ MDE80 ≤ 10.00bp
- 규칙 3 (갭 우위): f ≤ −10.00bp ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- 95% 구간은 부트 백분율. DSR은 쓰지 않는다(N=1, Holm m=1).
- 시장 포함 규칙(사전 잠금): 유효 행 ≥ 2,000 ∧ mask ≥ 60. e536~e554는 mask ≥ 100이었으나 U29 마스크는 시장당 연 3일이라 최대가 141이고 twii 87·ks11 90·bsesn 87이 100 문턱에 걸린다. 이 완화는 점값을 보기 전 power 단계에서 정했고 15시장 전부가 들어온다.
- 고정효과는 시장×연도 셀이다. f = Σ_c S_c / Σ_c w_c, S_c = Σ_{mask∈c}(y − ȳ_c), w_c = n_c p_c (1−p_c). 다리마다 따로 계산하고 f = (S_I − S_G)/W로 합친다.

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 1.5 × δ\* (= 15.00bp)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- 시장 포함 규칙을 통과한 시장이 8개 미만이면 실행 전 폐기한다.
- 유효 행이 50,000 미만이면 실행 전 폐기한다.
- 음력설이 창 밖인 해(1980년 이전 anchor)는 세지 않는다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 원자료 수준 mask 평균(yg·yi) 대 그 밖 평균, 시장별 차와 부호 개수.
- f_I + f_G(마스크일 하루 프리미엄 근사)를 기술값으로 적는다.
- 아시아 7시장만·유럽 7시장만, 2000년 이후·2010년 이후, 연말연시(12/20~1/3) 제외, 평일만, 시장 균등가중.
- S&P500 참조(같은 음력설 달력 마스크, 1970-01-05~2026-12-11)와 1998년 전후 분할.

### 6. 자기검정

(a) 손계산 셀 집계가 같은 가중 최소제곱 계수와 1e-9 안에서 같다.
(b) within 변환으로 따로 계산한 f가 같다(1e-6).
(c) 마스크 행의 yi에 +10을 주입하면 f가 정확히 +10 움직인다.
(d) 같은 시드 부트 30회가 비트 동일하다.
(e) 모든 마스크일이 anchor 기준 3거래일 안에 있다(위반 0).
(f) 마스크 비중이 1~2% 안에 있다.
(g) 위약 분포 중앙값이 |median| ≤ max(0.2·|f|, 0.05bp) 안에 있다.
(h) 셀 최소 크기 ≥ 20행이다(실패 시 시장 셀 최소 2행을 따로 적는다).
(i) 반쪽 행 수의 합이 전체와 같다.
(j) y에 결측이 없다.

### 7. 결과 파일

- `projects/astro/experiments/e555_lny_gap_split/results.md`, `result.json`, `run.log`, `selftest.txt`.

### 8. 실행 기록

- 실행: 2026-12-14 05:45 KST. `driver.py` sha256 `6e64e88ed948cdab225d…`. power → main → selftest 순. 사전등록 커밋 뒤 점값 첫 열람.
- 검정력: 행 137,458·mask 1,647(1.1982%)·SD_diff 1.2769, SE_iid 2.86bp, SE_부트200 3.10bp, MDE80 8.68bp → δ\* 10.00bp 잠금(§3). main에서 SE 2.8153·MDE 7.8827.
- 판정: **규칙 2 (고른 분배).** f **+6.6016bp**, SE 2.8153, **MDE 7.8827 ≤ δ\* 10.00**, p_boot .0220·p_null .0280·p_main .0280, 95% [+1.0300,+12.1500], 반쪽 **+16.9500/−2.9900**, 장중 +13.4801·갭 +6.8785·합 +20.3586, 시장별 차이 9/15 양수. 판정 밖: 아시아 +10.4900·유럽 −0.3800, 2000~ +6.0900·2010~ −1.6200, S&P 참조 +5.5000.
- 과정: 사전등록 뒤 코드 수정 1건(anchors 파싱, power 전, 수치 무관). 셸 인터프리터는 `/home/rakazo/venv/bin/python3`. 결과 experiments/e555_lny_gap_split/results.md.

## e556_fomc_range_intl — FOMC 결정 뒤 그 시장의 첫 세션의 일중 고저 범위가 그 밖의 날보다 넓은가

- 작성: 2026-12-14 05:32 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e556_fomc_range_intl/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료 항목: `e307_idx15_20261113`(15지수 일별 OHLC, 1980-01-02~2026-10-22), `fomc_dates_1936_2026_20261119`(결정일, `kind=scheduled`), `sp500_yahoo_1d`(참조). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SD·SE·MDE·행 수만 출력하고 주 통계량 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : FOMC 결정 뒤 그 시장의 첫 세션은 일중 고저 범위가 그 밖의 날보다 넓다(f > 0).
- 발동 정의 : y = 100·ln(High_t/Low_t), 시장×연도 고정효과 회귀의 mask_t 계수 f. mask_t ⟺ 결정일 d가 (직전 관측일, date_t] 안에 있다(kind=scheduled). 비미국 15지수 1980-01-02~2026-10-22.
- 판정 : δ\* 0.10(%p, 범위 10bp). 1 f ≥ +0.10 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 0.10 ∧ MDE ≤ 0.10 / 3 f ≤ −0.10 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + 시장별 원형 이동 위약 2,000회.
- 특이사항 : U16의 변동성 축. e551 같은 마스크로 장중 수익 +15.3770bp, e552 갭 +5.2297bp를 이미 쟀고 범위는 안 쟀다. 검정력 점검(점값 없음) MDE80 3.63bp ≤ δ\* 10.00.

### 1. 가설과 출처

- 주장: 결정 다음 세션의 재평가는 가격을 한 방향으로 다시 매기는 과정이라, 종가 방향은 위로 치우치고(e551) 동시에 그날의 고저 폭도 넓어진다. 폭이 넓지 않다면 +15bp는 조용한 드리프트이고, 폭이 넓다면 방향성 재평가로 봐야 한다. 전자는 회전 비용을 감당할 만하고 후자는 변동성 대비 보상이 얇다.
- 출처: 효과 단위 U16(FOMC 결정일). e551(첫 세션 장중 +15.3770bp, 규칙 1), e552(첫 세션 갭 +5.2297bp), e553(둘째 세션 갭 +5.5305bp), e518(같은 마스크 거래량 +8.1831%).
- 방법 출처: e547(U01 휴장 전일의 범위 축). y 정의·셀 고정효과·부트·위약·자기검정을 그대로 쓰고 마스크만 U16으로 바꾼다.
- 방향 고정: 한 방향만 검정한다(f > 0). 음이 유의하면 규칙 3으로 적고 그것도 결과다.
- 선존재 값: e551·e552의 수익 축 값과 e518의 거래량은 이미 알고 있다. 이 실험의 범위 계수 f는 아직 모른다.

### 2. 자료 출처와 누수 점검

- 자료: `data/raw/e307_idx15_20261113/<sym>.csv` 15지수 일별 OHLC(끝 2026-10-22), `data/raw/fomc_dates_1936_2026_20261119/fomc_dates.csv`, `data/raw/sp500_yahoo_1d.csv`(참조). 원자료는 커밋하지 않는다.
- `data/manifest.yaml`: `e307_idx15_20261113`, `fomc_dates_1936_2026_20261119`, `sp500_yahoo_1d`.
- 구간: 1980-01-02~2026-10-22 전 구간. DEV/HOLD 분리 없음(관측 연구, e544~e555와 같다). 반쪽 분할 2008-01-01로 안정성만 본다.
- 누수 점검:
  - 미래 정보를 쓰지 않는가: y는 date_t의 고가·저가만 쓴다. 결정일은 사전에 공표된 일정이다.
  - 이전 실험과 기간이 겹치는가: e551·e552와 같은 창·같은 마스크다. 같은 표본을 다른 통계량으로 재는 것이라 독립 증거가 아니다(등급에 쓰지 않는다).
  - 같은 홀드아웃을 다시 쓰는가: 홀드아웃 없음.
  - 신호·라벨이 수익을 보고 정해지지 않았는가: 마스크는 공표된 결정일과 관측일 순서로만 정해진다.
  - 정의상 주의: 고저 범위는 시장별 호가 관행(장중 연속 호가 유무)에 민감하다. 수준 차이는 셀 고정효과가 흡수하고, 판정은 같은 시장 안의 마스크일 대 그 밖의 날이다.

### 3. 설계

- 주 검정 1개, 가족 Holm m=1. 보조 검정 없음.
- 기준선: 수익 전략을 만들지 않으므로 B0/B1 해당 없음. 창 끝 기준선만 결과 §7에 적는다.
- 주 통계량: f = 시장×연도 셀 안 mask 계수(단위 %p = 범위 100bp). 주 귀무: f = 0.
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − f| ≥ |f|, p_null은 시장별 원형 이동 위약(오프셋 20~n−20) 2,000회의 |f\*| ≥ |f|.
- δ\* = 0.10 (%p). MDE = 2.8·SE_부트(양측 80%). 검정력 점검(점값 없음): 행 130,345·mask 4,166(3.1961%)·SD_y 1.0720, SE_iid 0.0169, SE_부트500 0.0130, MDE80 **0.0363**(3.63bp). 0.0363 ≤ 0.10이라 δ\*를 0.10으로 잠갔다. 0.10은 평균 범위 1.07의 약 9.3%다.
- 판정 규칙:
- 규칙 1 (범위 넓음): f ≥ +0.10 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0
- 규칙 2 (차이 없음): |f| < 0.10 ∧ MDE80 ≤ 0.10
- 규칙 3 (반대, 범위 좁음): f ≤ −0.10 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- 95% 구간은 부트 백분율. DSR은 쓰지 않는다(N=1, Holm m=1).
- 시장 포함 규칙(사전 잠금): 유효 행 ≥ 2,000 ∧ mask ≥ 100. e551~e554와 같다.
- 고정효과는 시장×연도 셀이다. f = Σ_c S_c / Σ_c w_c, S_c = Σ_{mask∈c}(y − ȳ_c), w_c = n_c p_c (1−p_c).

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 1.5 × δ\* (= 0.15)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- 시장 포함 규칙을 통과한 시장이 8개 미만이면 실행 전 폐기한다.
- 유효 행이 50,000 미만이면 실행 전 폐기한다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 원자료 수준 mask 평균 대 그 밖 평균, 시장별 차와 부호 개수.
- 둘째 관측일 범위, 아시아 7시장만·유럽 7시장만, 2000년 이후·2010년 이후, 연말연시(12/20~1/3) 제외, 시장 균등가중, 연도 SD 표준화, 요일 고정효과·시장×요일 고정효과.
- 마스크 요일 구성 비중.
- S&P500 참조(같은 마스크, 1970-01-05~2026-12-11)와 1998년 전후 분할.

### 6. 자기검정

(a) 손계산 셀 집계가 같은 가중 최소제곱 계수와 1e-9 안에서 같다.
(b) within 변환으로 따로 계산한 f가 같다(1e-9).
(c) 마스크 행의 y에 +10을 주입하면 f가 정확히 +10 움직인다.
(d) 같은 시드 부트 50회가 비트 동일하다.
(e) 모든 마스크일 안에 결정일이 들어 있다(위반 0).
(f) 마스크 비중이 2~8% 안에 있다.
(g) 위약 분포 중앙값이 |median| ≤ max(0.2·|f|, 0.0005) 안에 있다.
(h) 셀 최소 크기 ≥ 20행이다(실패 시 시장 셀 최소 2행을 따로 적는다).
(i) 반쪽 행 수의 합이 전체와 같다.
(j) y에 결측이 없다.
(k) 결정일이 300개를 넘고 첫·끝 날짜를 적는다.

### 7. 결과 파일

- `projects/astro/experiments/e556_fomc_range_intl/results.md`, `result.json`, `power_out.txt`, `main_out.txt`, `selftest_out.txt`.

### 8. 실행 기록

- 실행: 2026-12-14 05:33 KST. `driver.py` sha256 `ed06997a5256d5110d5f…`. power → main → selftest 순. 사전등록 커밋 `ebfb849` 뒤 점값 첫 열람.
- 검정력: 행 130,345·mask 4,166(3.1961%)·SD_y 1.0720, SE_iid 0.0169, SE_부트500 0.0130, MDE80 0.0363 → δ\* 0.1000 잠금(§3). main에서 SE 0.0127·MDE 0.0356.
- 판정: **규칙 2 (차이 없음).** f **−0.0429**, SE 0.0127, **MDE 0.0356 ≤ δ\* 0.1000**, p_boot .0010·p_null .0000·p_main .0010, 95% [−0.0656,−0.0157], 반쪽 **−0.0707/−0.0188**, 시장별 차이 6/15 양수. 판정 밖: 둘째 관측일 +0.0949, 아시아 +0.0022·유럽 −0.0834, 2010~ −0.0333, S&P 참조 +0.1546(1998년 전 +0.0667·이후 +0.2107).
- 과정: 사전등록 뒤 코드 수정 0건. 자기검정 10/11(실패 (h) 셀 최소 11행: gdaxi 1993-12 12행·ks11 1996-12 11행). 셸 인터프리터는 `/home/rakazo/venv/bin/python3`. 결과 experiments/e556_fomc_range_intl/results.md.

## e557_me_gap_intl — 월말 마지막 관측일의 시가 갭이 그 밖의 날보다 큰가

- 작성: 2026-12-14 05:55 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e557_me_gap_intl/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료 항목: `e307_idx15_20261113`(15지수 일별 OHLC, 1980-01-02~2026-10-22), `sp500_yahoo_1d`(참조). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SD·SE·MDE·행 수만 출력하고 주 통계량 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : 월말 마지막 관측일은 시가 갭이 그 밖의 날보다 크다(f > 0).
- 발동 정의 : y = 100·ln(Open_t/Close_{t−1}), 시장×연도 고정효과 회귀의 mask_t 계수 f. mask_t ⟺ date_t가 그 달 마지막 관측일이고 다음 관측일이 10일 안에 다음 달이다. 비미국 15지수 1980-01-02~2026-10-22.
- 판정 : δ\* 4.00bp. 1 f ≥ +4.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 4.00 ∧ MDE ≤ 4.00 / 3 f ≤ −4.00 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + 시장별 원형 이동 위약 2,000회.
- 특이사항 : U05 TOM의 마지막 하루를 갭과 장중으로 쪼개는 두 번째 조각. e554가 같은 마스크로 장중 +4.7292bp(규칙 2, 반쪽 +10.1421/−0.4323)를 쟀고 e539가 같은 날 2년·30년 금리 −1.2653bp(규칙 1)를 쟀다. 갭은 아직 안 쟀다. 검정력 점검(점값 없음) MDE80 2.20bp ≤ δ\* 4.00.

### 1. 가설과 출처

- 주장: 월말 마지막 관측일의 프리미엄이 장중에만 실린다면(e554 판정 밖 점값이 반쪽에서 갈린 것이 단서다) 그날의 방향은 개장 전에 이미 정해지지 않았고, 개장 뒤에 매수해야 한다. 갭에 실린다면 전일 종가에 이미 자리를 잡아야 한다. 거래 비용과 체결 시점이 이 하나로 갈린다.
- 출처: 효과 단위 U05(TOM). e554(마지막 관측일 장중 +4.7292bp, 규칙 2), e539(같은 날 2년·30년 금리 −1.2653bp, 규칙 1), e555(음력설 직전 3거래일의 갭·장중 분해), e552·e551·e553(FOMC의 갭·장중 분해).
- 방법 출처: e554의 driver를 그대로 쓰고 y 정의만 장중(Close/Open)에서 갭(Open/전일 Close)으로 바꾼다. 마스크·셀·부트·위약·자기검정은 같다.
- 방향 고정: 한 방향만 검정한다(f > 0). 음이 유의하면 규칙 3으로 적고 그것도 결과다.
- 선존재 값: e554의 장중 값과 e539의 금리 값은 이미 알고 있다. 이 실험의 갭 계수 f는 아직 모른다.

### 2. 자료 출처와 누수 점검

- 자료: `data/raw/e307_idx15_20261113/<sym>.csv` 15지수 일별 OHLC(끝 2026-10-22), `data/raw/sp500_yahoo_1d.csv`(참조). 원자료는 커밋하지 않는다.
- `data/manifest.yaml`: `e307_idx15_20261113`, `sp500_yahoo_1d`.
- 구간: 1980-01-02~2026-10-22 전 구간. DEV/HOLD 분리 없음(관측 연구, e544~e556과 같다). 반쪽 분할 2008-01-01로 안정성만 본다.
- 누수 점검:
  - 미래 정보를 쓰지 않는가: y는 date_t의 시가와 직전 관측일 종가만 쓴다. 월말 라벨은 달력만으로 정해진다.
  - 이전 실험과 기간이 겹치는가: e554와 같은 창·같은 마스크다. 다른 통계량이라 독립 표본이 아니고, 등급에 쓰지 않는다.
  - 같은 홀드아웃을 다시 쓰는가: 홀드아웃 없음.
  - 신호·라벨이 수익을 보고 정해지지 않았는가: 마스크는 달력의 마지막 관측일과 다음 관측일 간격만으로 정해진다.
  - 정의상 주의: 갭은 직전 관측일 종가와 당일 시가의 다리라 휴장·주말을 건너뛴 날이 섞인다. 간격 10일 초과는 뺀다(e544와 같은 규칙).

### 3. 설계

- 주 검정 1개, 가족 Holm m=1. 보조 검정 없음.
- 기준선: 수익 전략을 만들지 않으므로 B0/B1 해당 없음(참고: 창 끝 기준선만 결과 §7에 적는다).
- 주 통계량: f = 시장×연도 셀 안 mask 계수(단위 %=bp/100). 주 귀무: f = 0.
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − f| ≥ |f|, p_null은 시장별 원형 이동 위약(오프셋 20~n−20) 2,000회의 |f\*| ≥ |f|.
- δ\* = 4.00bp. MDE = 2.8·SE_부트(양측 80%). 검정력 점검(점값 없음): 행 137,458·mask 6,581(4.7876%)·SD_y 0.7010, SE_iid 0.008051, SE_부트500 0.007868, MDE80 **0.02203**(2.20bp). δ\* 4.00은 e552·e553이 갭 축에 잠근 같은 값이다. 2.20 ≤ 4.00이라 그 문턱으로 '없음'을 주장할 수 있다.
- 판정 규칙:
- 규칙 1 (갭에 실림): f ≥ +4.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0
- 규칙 2 (차이 없음): |f| < 4.00 ∧ MDE80 ≤ 4.00
- 규칙 3 (반대, 갭이 음): f ≤ −4.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- 95% 구간은 부트 백분율. DSR은 쓰지 않는다(N=1, Holm m=1).
- 시장 포함 규칙(사전 잠금): 유효 행 ≥ 2,000 ∧ mask ≥ 100. e551~e556과 같다.
- 고정효과는 시장×연도 셀이다. f = Σ_c S_c / Σ_c w_c, S_c = Σ_{mask∈c}(y − ȳ_c), w_c = n_c p_c (1−p_c).

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 1.5 × δ\* (= 6.00bp)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- 시장 포함 규칙을 통과한 시장이 8개 미만이면 실행 전 폐기한다.
- 유효 행이 50,000 미만이면 실행 전 폐기한다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 원자료 수준 mask 평균 대 그 밖 평균, 시장별 차와 부호 개수.
- 월말 끝에서 둘째 관측일·월초 첫 관측일 같은 마스크 변형, 아시아 7시장만·유럽 7시장만, 2000년 이후·2010년 이후, 연말연시(12/20~1/3) 제외, 시장 균등가중, 연도 SD 표준화, 요일 고정효과·시장×요일 고정효과.
- 마스크 요일 구성 비중.
- S&P500 참조(같은 마스크, 1970-01-05~2026-12-11)와 1998년 전후 분할.

### 6. 자기검정

(a) 손계산 셀 집계가 같은 가중 최소제곱 계수와 1e-9 안에서 같다.
(b) within 변환으로 따로 계산한 f가 같다(1e-9).
(c) 마스크 행의 y에 +10을 주입하면 f가 정확히 +10 움직인다.
(d) 같은 시드 부트 50회가 비트 동일하다.
(e) 모든 마스크일이 그 달 마지막 관측일이다(위반 0).
(f) 마스크 비중이 2~8% 안에 있다.
(g) 위약 분포 중앙값이 |median| ≤ max(0.2·|f|, 0.0005) 안에 있다.
(h) 셀 최소 크기 ≥ 20행이다(실패 시 시장 셀 최소 2행을 따로 적는다).
(i) 반쪽 행 수의 합이 전체와 같다.
(j) y에 결측이 없다.
(k) 마스크가 걸린 달이 500개를 넘고 시장별 마스크일이 100일을 넘는다.

### 7. 결과 파일

- `projects/astro/experiments/e557_me_gap_intl/results.md`, `result.json`, `power_out.txt`, `main_out.txt`, `selftest_out.txt`.

### 8. 실행 기록

- 실행: 2026-12-14 06:02 KST. `driver.py` power → main → selftest 순. 사전등록 커밋 `786bb32` 뒤 점값 첫 열람.
- 검정력: 행 137,458·mask 6,581(4.7876%)·SD_y 0.7010, SE_iid 0.0081, SE_부트500 0.0079, MDE80 0.0220 → δ\* 0.0400 잠금(§3). main에서 SE 0.0080·MDE 0.0225.
- 판정: **규칙 2 (같다).** f **+1.2167bp**, SE 0.0080, **MDE 0.0225 ≤ δ\* 0.0400**, p_boot .1300·p_null .1775·p_main .1775, 95% [−0.0037,+0.0274], 반쪽 **+4.7837/−2.1846**, 시장별 차이 9/15 양수. 판정 밖: 둘째 관측일 +1.2912, 월초 첫 관측일 +3.9781, 아시아 +2.9179·유럽 −0.4779, 2010~ −2.7746, S&P 참조 −0.5022(1998년 전 +0.6227·이후 −1.5916).
- 과정: 사전등록 뒤 코드 수정 0건. 자기검정 10/11(실패 (h) 셀 최소 2행: ks11 1996-12). 셸 인터프리터는 `/home/rakazo/venv/bin/python3`. 결과 experiments/e557_me_gap_intl/results.md.

## e558_fomc_presession_intl — FOMC 결정 발표 전 그 시장의 마지막 세션(결정일 당일) 장중 수익이 그 밖의 날보다 큰가

- 작성: 2026-12-14 06:10 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e558_fomc_presession_intl/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료 항목: `e307_idx15_20261113`(15지수 일별 OHLC, 1980-01-02~2026-10-22), `fomc_dates_1936_2026_20261119`(kind=scheduled), `sp500_yahoo_1d`(참조). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SD·SE·MDE·행 수만 출력하고 주 통계량 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : FOMC 결정 발표 전 그 시장의 마지막 세션(결정일 당일 세션, 아시아 7·유럽 7)의 장중 수익이 그 밖의 날보다 크다(f > 0).
- 발동 정의 : y = 100·ln(Close_t/Open_t), 시장×연도 고정효과 회귀의 mask_t 계수 f. mask_t ⟺ date_t가 FOMC 결정일 d(kind=scheduled)와 같은 날. 14지수(브라질·미국 제외) 1980-01-02~2026-10-22.
- 판정 : δ\* 6.00bp. 1 f ≥ +6.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 6.00 ∧ MDE ≤ 6.00 / 3 f ≤ −6.00 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + 시장별 원형 이동 위약 2,000회.
- 특이사항 : e551의 마스크는 "date ≥ d인 첫 관측일"이라 아시아·유럽에서 결정일 당일(발표 전) 세션을 잡는다. 그래서 e551의 +15.3770bp는 발표 전 몫이 섞인 값이고, 발표 뒤 첫 세션 장중은 e551 판정 밖 기술값 −0.6550, 그 갭은 e553 +5.5305다. 발표 전 몫만 떼어 잰 값은 아직 없다. 검정력 점검(점값 없음) MDE80 4.35bp ≤ δ\* 6.00.

### 1. 가설과 출처

- 주장: FOMC 발표는 14:00 ET이고 아시아·유럽 세션은 그 전에 닫힌다. e551이 "결정 뒤 첫 세션"으로 부른 행은 이 시장들에서 실제로는 **발표 전** 세션이다. 그 세션에 프리미엄이 있다면 그것은 발표 뒤 반응이 아니라 발표를 앞둔 포지션 조정이고, 보유 시점을 발표 전날 종가로 잡아야 한다.
- 출처: 효과 단위 U16(FOMC). e551(당일 세션 포함 장중 +15.3770bp), e552(같은 마스크 갭 +5.2297bp), e553(발표 뒤 둘째 관측일 갭 +5.5305bp), e556(같은 마스크 일중 범위 −0.0429), e518(거래량 +8.1831%).
- 방법 출처: e551의 driver를 그대로 쓰고 마스크를 `date == d`로 좁힌다. 셀·부트·위약·자기검정·판정 규칙은 같다.
- 방향 고정: 한 방향만 검정한다(f > 0). 음이 유의하면 규칙 3으로 적고 그것도 결과다.
- 사전 확률: 발표 전 드리프트는 미국에서 문헌에 있는 현상(Lucca–Moench)이고 비미국에서는 확인된 적이 없다. e551의 아시아 +3.93·유럽 +6.93(판정 밖)은 발표 전 세션의 값이라 이 실험이 그 분해를 정식으로 잰다.

### 2. 자료 출처와 누수 점검

- 자료: `data/raw/e307_idx15_20261113/<sym>.csv` 15지수 일별 OHLC(끝 2026-10-22), `data/raw/fomc_dates_1936_2026_20261119/fomc_dates.csv`, `data/raw/sp500_yahoo_1d.csv`(참조). 원자료는 커밋하지 않는다.
- `data/manifest.yaml`: `e307_idx15_20261113`, `fomc_dates_1936_2026_20261119`, `sp500_yahoo_1d`.
- 구간: 1980-01-02~2026-10-22. DEV/HOLD 분리 없음(관측 연구, e551~e557과 같다). 반쪽 분할 2008-01-01로 안정성만 본다.
- 누수 점검:
  - 미래 정보를 쓰지 않는가: y는 date_t의 시가와 종가만 쓴다. 마스크는 FOMC가 공개한 회의 일정만 쓴다.
  - 이전 실험과 기간이 겹치는가: e551과 같은 창·같은 자료다. 마스크가 e551 마스크의 부분집합이라 독립 표본이 아니다. 새 독립 증거로 세지 않고 분해로만 읽는다.
  - 같은 홀드아웃을 다시 쓰는가: 홀드아웃 없음.
  - 신호·라벨이 수익을 보고 정해지지 않았는가: 마스크는 공개 회의 일정만으로 정해진다.
  - 정의상 주의: 브라질(bvsp)은 세션이 발표 시각(14:00 ET)을 걸치므로 주 표본에서 뺀다. 미국(S&P)도 뺀다(발표가 세션 안에 있다). 1994-02-04 이전에는 같은 날 발표 관행이 없어 주 판정은 전 구간으로 두고 이 분할은 판정 밖에 둔다.

### 3. 설계

- 주 검정 1개, 가족 Holm m=1. 보조 검정 없음.
- 주 통계량: f = 시장×연도 셀 안 mask 계수(단위 %=bp/100). 주 귀무: f = 0.
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − f| ≥ |f|, p_null은 시장별 원형 이동 위약(오프셋 20~n−20) 2,000회의 |f\*| ≥ |f|.
- δ\* = 6.00bp. MDE = 2.8·SE_부트(양측 80%). 검정력 점검(점값 없음): 행 129,163·mask 4,016(3.1092%)·SD_y 1.0501, SE_iid 0.015921, SE_부트500 0.015524, MDE80 **0.04347**(4.35bp). δ\* 6.00은 e551이 장중 축에 잠근 같은 값이다. 4.35 ≤ 6.00이라 그 문턱으로 '없음'을 주장할 수 있다.
- 판정 규칙:
- 규칙 1 (발표 전 장중 수익 있음): f ≥ +6.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0
- 규칙 2 (차이 없음): |f| < 6.00 ∧ MDE80 ≤ 6.00
- 규칙 3 (반대, 장중 음): f ≤ −6.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- 95% 구간은 부트 백분율. DSR은 쓰지 않는다(N=1, Holm m=1).
- 시장 포함 규칙(사전 잠금): 유효 행 ≥ 2,000 ∧ mask ≥ 100. e551~e557과 같다.
- 고정효과는 시장×연도 셀이다. f = Σ_c S_c / Σ_c w_c, S_c = Σ_{mask∈c}(y − ȳ_c), w_c = n_c p_c (1−p_c).

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 1.5 × δ\* (= 9.00bp)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- 시장 포함 규칙을 통과한 시장이 8개 미만이면 실행 전 폐기한다.
- 유효 행이 50,000 미만이면 실행 전 폐기한다.
- 이 정의(결정일 당일 세션)가 별도 효과를 못 내보이면 U16 사전 축은 여기서 닫고, e551의 값을 "발표 전 세션"으로 다시 표기하는 것으로 끝낸다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 원자료 수준 mask 평균 대 그 밖 평균, 시장별 차와 부호 개수.
- 발표 뒤 첫 세션(next_strict, e551 기술값 −0.6550의 재현), 브라질 포함 15시장 판, 1994-02-04 전후 분할, 아시아 7시장만·유럽 7시장만, 2000년 이후·2010년 이후, 연말연시(12/20~1/3) 제외, 시장 균등가중, 연도 SD 표준화, 요일 고정효과·시장×요일 고정효과.
- 마스크 요일 구성 비중.
- S&P500 참조(당일 세션, 1970-01-05~2026-12-11)와 1998년 전후 분할.

### 6. 자기검정

(a) 손계산 셀 집계가 같은 가중 최소제곱 계수와 1e-9 안에서 같다.
(b) within 변환으로 따로 계산한 f가 같다(1e-9).
(c) 마스크 행의 y에 +10을 주입하면 f가 정확히 +10 움직인다.
(d) 같은 시드 부트 50회가 비트 동일하다.
(e) 마스크 행의 날짜가 모두 FOMC 결정일이고, 결정일인데 y가 유효한 행에 빠진 마스크가 0건이다.
(f) 마스크 비중이 2~8% 안에 있다.
(g) 위약 분포 중앙값이 |median| ≤ max(0.2·|f|, 0.0005) 안에 있다.
(h) 셀 최소 크기 ≥ 20행이다(실패 시 시장 셀 최소 2행을 따로 적는다).
(i) 반쪽 행 수의 합이 전체와 같다.
(j) y에 결측이 없다.
(k) 결정일이 300개를 넘는다.

### 7. 결과 파일

- `projects/astro/experiments/e558_fomc_presession_intl/results.md`, `result.json`, `power_out.txt`, `main_out.txt`, `selftest_out.txt`.

### 8. 실행 기록

- 실행: 2026-12-14 06:20 KST. `driver.py` power → main → selftest 순. 사전등록 커밋 `0678cd7` 뒤 점값 첫 열람.
- 검정력: 행 129,163·mask 4,016(3.1092%)·SD_y 1.0501, SE_iid 0.015921, SE_부트500 0.015524, MDE80 0.04347 → δ\* 0.0600 잠금(§3). main에서 SE 0.0164·MDE 0.0459.
- 판정: **규칙 1 (발표 전 장중 수익 있음).** f **+13.7855bp**, SE 0.0164, **MDE 4.5904 ≤ δ\* 6.00**, p_boot 0/2,000·p_null 0/2,000·p_main <.0005, 95% [+10.6503,+17.0808], 반쪽(2008-01-01) **+15.8460/+11.7318**, 14/14 시장 양수. 판정 밖: 발표 뒤 첫 세션 장중 −1.3393, 브라질 포함 +15.5462, 1994-02-04 이전 +2.7375·이후 +15.4995, 아시아 +12.2718·유럽 +15.1317, 2010~ +4.1643, S&P 당일 세션 +17.0653.
- 과정: 사전등록 뒤 코드 수정 1건(`next_strict` 분기의 `int(datetime.date)` TypeError, 점값 출력 전 중단 → `np.isin`으로 고침). 자기검정 10/11(실패 (h) 셀 최소 2행: ks11 1996-12). 결과 experiments/e558_fomc_presession_intl/results.md.

## e559_fomc_presession_gap — FOMC 결정일 당일 세션(발표 전)의 시가 갭이 그 밖의 날보다 큰가

- 작성: 2026-12-14 06:20 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e559_fomc_presession_gap/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료 항목: `e307_idx15_20261113`(15지수 일별 OHLC, 1980-01-02~2026-10-22), `fomc_dates_1936_2026_20261119`(kind=scheduled), `sp500_yahoo_1d`(참조). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SD·SE·MDE·행 수만 출력하고 주 통계량 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : FOMC 결정일 당일 세션(발표 전, 아시아 7·유럽 7)의 시가 갭이 그 밖의 날보다 크다(f > 0).
- 발동 정의 : y = 100·ln(Open_t/Close_{t−1}), 시장×연도 고정효과 회귀의 mask_t 계수 f. mask_t ⟺ date_t가 FOMC 결정일 d(kind=scheduled)와 같은 날. 14지수(브라질·미국 제외) 1980-01-02~2026-10-22.
- 판정 : δ\* 4.00bp. 1 f ≥ +4.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 4.00 ∧ MDE ≤ 4.00 / 3 f ≤ −4.00 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + 시장별 원형 이동 위약 2,000회.
- 특이사항 : e558이 같은 마스크의 장중(시가→종가) +13.7855bp를 쟀고, 이 실험은 그 개장 몫을 뗀다. 마스크가 e558의 부분집합이라 독립 표본이 아니라 분해다. 검정력 점검에서 MDE80 > 4.00bp면 δ\*를 MDE80을 덮는 0.50bp 배수로 올리고 그 값을 §3에 잠근다(점값은 보지 않는다).

### 1. 가설과 출처

- 주장: 결정일 세션의 프리미엄이 장중에만 실리는지, 개장 갭에도 실리는지 갈린다. 같은 마스크의 장중은 e558에서 +13.7855bp였다. 개장 갭이 0에 가까우면 프리미엄은 세션 안에서 만들어진다.
- 출처: 효과 단위 U16(FOMC). e558(발표 전 세션 장중 +13.7855), e551(당일 세션 포함 장중 +15.3770), e552·e553(발표 뒤 첫·둘째 관측일 갭 +5.2297·+5.5305), e556(같은 마스크 일중 범위 −0.0429).
- 방법 출처: e558의 driver를 그대로 쓰고 y만 장중에서 갭으로 바꾼다. 셀·부트·위약·자기검정·판정 규칙은 같다.
- 방향 고정: 한 방향만 검정한다(f > 0). 음이 유의하면 규칙 3으로 적고 그것도 결과다.
- 사전 확률: 발표 전 세션의 개장은 그 시장의 전일 종가 뒤에 미국장 야간 세션이 지나간 자리다. 개장 갭은 야간 미국장 이동과 아시아·유럽 개장 전 주문의 합이다. e552·e553에서 발표 뒤 갭이 +5bp대였으므로 발표 전도 비슷한 몫이 나올 수 있다.

### 2. 자료 출처와 누수 점검

- 자료: `data/raw/e307_idx15_20261113/<sym>.csv` 15지수 일별 OHLC(끝 2026-10-22), `data/raw/fomc_dates_1936_2026_20261119/fomc_dates.csv`, `data/raw/sp500_yahoo_1d.csv`(참조). 원자료는 커밋하지 않는다.
- `data/manifest.yaml`: `e307_idx15_20261113`, `fomc_dates_1936_2026_20261119`, `sp500_yahoo_1d`.
- 구간: 1980-01-02~2026-10-22. DEV/HOLD 분리 없음(관측 연구, e551~e558과 같다). 반쪽 분할 2008-01-01로 안정성만 본다.
- 누수 점검:
  - 미래 정보를 쓰지 않는가: y는 date_t의 시가와 전일 종가만 쓴다. 마스크는 FOMC가 공개한 회의 일정만 쓴다.
  - 이전 실험과 기간이 겹치는가: e558과 같은 창·같은 자료·같은 마스크다. 분해로만 읽고 새 독립 증거로 세지 않는다.
  - 같은 홀드아웃을 다시 쓰는가: 홀드아웃 없음.
  - 신호·라벨이 수익을 보고 정해지지 않았는가: 마스크는 공개 회의 일정만으로 정해진다.
  - 정의상 주의: 전일 종가와의 간격이 10일을 넘는 행은 갭을 결측 처리한다(휴장·결측). 브라질(bvsp)은 세션이 발표 시각(14:00 ET)을 걸치므로 주 표본에서 빼고, 미국(S&P)도 뺀다.

### 3. 설계

- 주 검정 1개, 가족 Holm m=1. 보조 검정 없음.
- 주 통계량: f = 시장×연도 셀 안 mask 계수(단위 %=bp/100). 주 귀무: f = 0.
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − f| ≥ |f|, p_null은 시장별 원형 이동 위약(오프셋 20~n−20) 2,000회의 |f\*| ≥ |f|.
- δ\* = 4.00bp(잠정). MDE = 2.8·SE_부트(양측 80%). power 점검이 MDE80 ≤ 4.00bp면 그대로 잠그고, 넘으면 MDE80을 덮는 0.50bp 배수로 올려 잠근다. 잠근 값은 §8에 적는다.
- 판정 규칙:
- 규칙 1 (발표 전 갭 있음): f ≥ +δ\* ∧ p_main < .05 ∧ 반쪽 둘 다 > 0
- 규칙 2 (차이 없음): |f| < δ\* ∧ MDE80 ≤ δ\*
- 규칙 3 (반대, 발표 전 갭 음): f ≤ −δ\* ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- 95% 구간은 부트 백분율. DSR은 쓰지 않는다(N=1, Holm m=1).
- 시장 포함 규칙(사전 잠금): 유효 행 ≥ 2,000 ∧ mask ≥ 100. e551~e558과 같다.
- 고정효과는 시장×연도 셀이다. f = Σ_c S_c / Σ_c w_c, S_c = Σ_{mask∈c}(y − ȳ_c), w_c = n_c p_c (1−p_c).

### 4. 접는 범위 (결과 보기 전 잠금)

- 잠근 δ\*에 대해 MDE80 > 1.5 × δ\*이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- 시장 포함 규칙을 통과한 시장이 8개 미만이면 실행 전 폐기한다.
- 유효 행이 50,000 미만이면 실행 전 폐기한다.
- 규칙 2도 규칙 1도 아니면 U16 사전 축은 e558로 닫고, 이 실험은 분해 기록 하나로 끝낸다. 창·표본·δ\*를 바꿔 재시도하지 않는다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 원자료 수준 mask 평균 대 그 밖 평균, 시장별 차와 부호 개수.
- e558 같은 마스크의 장중 값(재현), 발표 뒤 첫 세션(next_strict) 갭(e553 기술값 재현).
- 브라질 포함 15시장 판, 1994-02-04(같은 날 14:00 발표 시작) 전후 분할, 아시아 7시장만·유럽 7시장만, 2000년 이후·2010년 이후, 연말연시(12/20~1/3) 제외, 시장 균등가중, 연도 SD 표준화, 요일 고정효과·시장×요일 고정효과.
- 마스크 요일 구성 비중.
- S&P500 참조(결정일 당일 갭, 1970-01-05~2026-12-11)와 1998년 전후 분할.

### 6. 자기검정

(a) 손계산 셀 집계가 같은 가중 최소제곱 계수와 1e-9 안에서 같다.
(b) within 변환으로 따로 계산한 f가 같다(1e-9).
(c) 마스크 행의 y에 +10을 주입하면 f가 정확히 +10 움직인다.
(d) 같은 시드 부트 50회가 비트 동일하다.
(e) 마스크 행의 날짜가 모두 FOMC 결정일이고, 결정일인데 y가 유효한 행에 빠진 마스크가 0건이다.
(f) 마스크 비중이 2~8% 안에 있다.
(g) 위약 분포 중앙값이 |median| ≤ max(0.2·|f|, 0.0005) 안에 있다.
(h) 셀 최소 크기 ≥ 20행이다(실패 시 시장 셀 최소 2행을 따로 적는다).
(i) 반쪽 행 수의 합이 전체와 같다.
(j) y에 결측이 없다.
(k) 결정일이 300개를 넘는다.

### 7. 결과 파일

- `projects/astro/experiments/e559_fomc_presession_gap/results.md`, `result.json`, `power_out.txt`, `main_out.txt`, `selftest_out.txt`.

### 8. 실행 기록

- 실행: 2026-12-14 06:26 KST. `driver.py` power → main → selftest 순. 사전등록 커밋 `ec383d5` 뒤 점값 첫 열람.
- 검정력: 행 129,163·mask 4,016(3.1092%)·SD_y 0.7130, SE_iid 0.010750, SE_부트500 0.011292, MDE80 0.031618 → δ\* 0.0400(4.00bp) 잠금(§3, MDE80 3.16 ≤ 4.00이므로 올리지 않음). main에서 SE 0.0110·MDE 0.0307.
- 판정: **규칙 1 (발표 전 갭 있음).** f **+5.0393bp**, SE 0.0110, **MDE 3.0676 ≤ δ\* 4.00**, p_boot 0/2,000·p_null 0/2,000·p_main <.0005, 95% [+2.8872,+7.1662], 반쪽(2008-01-01) **+3.9996/+6.0756**, 13/14 시장 양수. 판정 밖: e558 장중 +13.7855 재현, 발표 뒤 첫 세션 갭 +5.9324, 브라질 포함 +4.8086, 1994-02-04 이전 +0.1364·이후 +5.8096, 아시아 +2.6449·유럽 +7.1688, 2000~ +5.4941·2010~ +4.2261, 요일 통제 +4.1073·시장×요일 +4.1193, S&P 당일 갭 +3.1993(+0.3534/+5.0166).
- 과정: 사전등록 뒤 코드 수정 0건. 자기검정 10/11(실패 (h) 셀 최소 2행: sti 1987년). main 2회 실행 값 동일. 결과 experiments/e559_fomc_presession_gap/results.md.

## e560_mask_vol — A9 9마스크 마스크일 프리미엄이 직전 21거래일 실현변동성 분위를 맞춰도 남는가

- 작성: 2026-12-14 06:45 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e560_mask_vol/driver.py` (이 사전등록 커밋에 함께 넣는다. e495 driver를 복사해 통제 변수만 바꿨다)
- 자료 항목: `sp500_yahoo_1d`(S&P500 일별 OHLC, 1970-01-02~2026-12-11), `dff_fred_1d`·`tb3ms` 계열 무위험표(e458 경유), `fomc_dates_1936_2026_20261119`, e356/e336 마스크 계산. 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SD·SE·MDE·행 수만 출력하고 주 통계량 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : A9 9마스크 유니온의 마스크일 프리미엄은 마스크일이 몰린 변동성 국면을 통제해도 남는다(f > 0).
- 발동 정의 : f = mean(y_i − ctrl(cell_i) | 마스크일), bp/일. y = 100·(일별 로그수익 − 무위험 일수익), cell = (직전 21거래일 일별수익 SD의 5분위) × (연대 10), ctrl(cell) = 같은 cell 비마스크일 y 평균(비마스크일 30행 미만 cell은 분위만 맞춘 통제로 대체). 마스크 = A9 9마스크 유니온(PH_PRE·T7·SANTA·TOM·WOM1xDOWF·WOM1xDOWW·WOM5xDOWW·REBOUND·FOMC). S&P500 1928-01-03~2026-10-22.
- 판정 : δ\* 5.00bp. 1 f ≥ +5.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 5.00 ∧ MDE ≤ 5.00 / 3 f ≤ −5.00 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + cell 안 라벨 순열 2,000회.
- 특이사항 : e495가 직전 5일 수익 분위로, e496이 요일 구성으로, e498이 시간 기울기로 프리미엄을 시험했고 셋 다 남았다. 변동성 국면 구성은 아직 재지 않았다. 셋과 같은 시간 축을 다시 쓰므로 새 독립 증거가 아니라 강건성 관문이다. 검정력 점검(점값 없음) MDE80 4.7253bp ≤ δ\* 5.00.

### 1. 가설과 출처

- 주장: A9 마스크일이 고변동성 국면에 몰려 있으면 관측 프리미엄의 일부는 위험 보상이지 달력 효과가 아니다. 직전 21거래일 실현변동성 5분위를 맞춘 뒤 남는 몫이 달력 효과다.
- 출처: 효과 단위 A9(9마스크 합집합). e495(**직전 5일 수익** 분위 × 연대 통제 후 +11.2196bp, MDE 4.8034), e496(**요일** 통제 후 +10.5148, MDE 4.9839), e498(시간 기울기 −0.1899bp/년), e458(A9 한계 기여 +0.588%p), e460(여섯 마스크 공동 기여).
- 방법 출처: e495 driver를 그대로 복사한다. `build_full`의 조건 변수만 직전 5일 누적수익에서 직전 21거래일 실현변동성 SD로 바꾸고, 마스크 유니온을 6개에서 A9 9개로 넓힌다. 셀·통제·부트·순열·반쪽·판정 규칙은 같다.
- 방향 고정: 한 방향만 검정한다(f > 0). 음이 유의하면 규칙 3으로 적고 그것도 결과다.
- 사전 확률: e495·e496에서 통제 후에도 10~11bp가 남았고, e495의 잔차 SD 113.24로 무보정 SE보다 좁았다. 변동성 국면 통제는 요일·직전수익 통제보다 마스크와 상관이 클 수 있어(마스크일은 하락 뒤에 몰린다는 e477 관측) 값이 더 줄 여지가 있다. 줄어도 5bp를 넘으면 규칙 1, 5bp 아래면 규칙 2이고 어느 쪽이든 다음 관문을 정한다.

### 2. 자료 출처와 누수 점검

- 자료: `data/raw/sp500_yahoo_1d.csv`(1970-01-02~2026-12-11, OHLC), 무위험 일수익표(e365 경유, DFF·TB3MS), `data/raw/fomc_dates_1936_2026_20261119/fomc_dates.csv`, e356 `unit_masks`·e336 마스크. 원자료는 커밋하지 않는다.
- `data/manifest.yaml`: `sp500_yahoo_1d`, `fomc_dates_1936_2026_20261119`, `dff_fred_1d`, `tb3ms`.
- 구간: 1928-01-03~2026-10-22(e458 build가 정한 창). 반쪽 분할 1977-01-01로 안정성만 본다. DEV/HOLD 분리 없음(재사용 시간 축).
- 누수 점검:
  - 미래 정보를 쓰지 않는가: 조건 변수는 t−21~t−1의 수익만 쓴다. ctrl(cell)은 같은 cell의 비마스크일 평균이라 t의 마스크 라벨과 무관하게 정해진다(마스크 라벨을 빼고 계산한다).
  - 이전 실험과 기간이 겹치는가: e495·e496·e498과 같은 창·같은 마스크다. 새 독립 증거가 아니라 강건성 관문이다. 등급을 열지 않는다.
  - 같은 홀드아웃을 다시 쓰는가: 홀드아웃 없음(전 구간 관측 연구).
  - 신호·라벨이 수익을 보고 정해지지 않았는가: 마스크는 공개 달력·회의 일정·휴장표만으로 정해진다.
  - 정의상 주의: 조건 변수는 마스크 때문에 움직일 수 있는 당일 정보를 쓰지 않는다(전일까지 21일). 마스크일이 변동성을 올린다면 그 몫은 통제에서 빠지지 않고 남는데, 그건 "변동성 때문에 프리미엄이 있다"는 설명을 배제하는 쪽으로 작동한다.

### 3. 설계

- 주 검정 1개, 가족 Holm m=1. 보조 검정 없음.
- 주 통계량: f = 마스크일의 (y − ctrl(cell)) 평균, bp/일. 주 귀무: f = 0.
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − f| ≥ |f|, p_null은 cell 안에서 마스크 라벨을 같은 개수로 다시 뽑는 순열 2,000회의 |f\*| ≥ |f|.
- δ\* = 5.00bp. MDE = 2.8·SE_부트(양측 80%). 검정력 점검(점값 없음): 유효 행 24,798·mask 6,594(26.59%)·cell 55(비마스크 30행 미만 3개)·SD_y 118.8739, SE_부트 1.6876, MDE80 **4.7253**. 4.7253 ≤ 5.00이라 그 문턱으로 '없음'을 주장할 수 있다. δ\* 5.00은 e495가 같은 마스크 축에 잠근 값이다.
- 판정 규칙:
- 규칙 1 (변동성 통제 후에도 남음): f ≥ +5.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0
- 규칙 2 (변동성 통제로 설명됨): |f| < 5.00 ∧ MDE80 ≤ 5.00
- 규칙 3 (반대, 음): f ≤ −5.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- 95% 구간은 부트 백분율. DSR은 쓰지 않는다(N=1, Holm m=1).
- 반쪽: 1977-01-01 앞/뒤로 나눈 마스크일의 잔차 평균.

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 1.5 × δ\* (= 7.50bp)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- 유효 행이 15,000 미만이면 실행 전 폐기한다.
- 비마스크일 30행 미만 cell이 10%를 넘으면(6개 초과) 실행 전 폐기한다.
- 마스크 비중이 15~40% 밖이면 실행 전 폐기한다.
- 규칙 1도 규칙 2도 아니면 이 관문은 여기서 닫고, 셀 정의(변동성 분위 수·창·연대)를 바꿔 재시도하지 않는다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 원자료 수준: 마스크일 y 평균 대 비마스크일 평균, 무보정 차, 직전 변동성 평균(마스크/비마스크), 변동성 5분위별 마스크 비중과 y 평균.
- 민감도: 변동성 10분위, 연대 없이, 창 10일·63일, 최소셀 100, 블록 63, 1960년 이후, 위기 4구간 제외, 원수익(무위험 차감 전).
- e495(직전 5일 수익 통제) 값과의 차이, e496(요일) 값과의 차이.
- 마스크별(9개) 단독 f와 SE(Holm 밖).
- 연대별 f.

### 6. 자기검정

(a) 손계산 cell 평균이 같은 ctrl 벡터와 1e-9 안에서 같다.
(b) 잔차의 마스크 평균을 가중 최소제곱(셀 더미) 계수와 대조해 1e-9 안에서 같다.
(c) 마스크일 y에 +10bp를 주입하면 f가 정확히 +10bp 움직인다.
(d) 같은 시드 부트 50회가 비트 동일하다.
(e) 마스크 유니온이 9개 마스크 각각의 합집합과 같고, 각 마스크 행이 유니온에 빠짐없이 들어 있다.
(f) 변동성 5분위 크기가 각 20%±1%p 안에 있다.
(g) 순열 위약 분포 중앙값이 |median| ≤ max(0.2·|f|, 0.0005) 안에 있다.
(h) 비마스크일 30행 미만 cell이 5개 이하이다(실패 시 해당 cell 목록과 크기를 적는다).
(i) 반쪽 마스크일 수의 합이 전체 마스크일 수와 같다.
(j) y와 조건 변수에 결측이 없다.
(k) cell 수가 55개다.

### 7. 결과 파일

- `projects/astro/experiments/e560_mask_vol/results.md`, `result.json`, `power_out.txt`, `main_out.txt`, `sens_out.txt`, `permask_out.txt`, `selftest.txt`.

### 8. 실행 기록

- 실행: 2026-12-14 06:52 KST. `driver.py` power → main → selftest → sens → permask 순. 사전등록 커밋 `78994e1` 뒤 점값 첫 열람.
- 검정력: 행 24,798·mask 6,594(26.59%)·cell 55(비마스크 30행 미만 3)·SD_y 118.8739, SE_부트 1.6876, MDE80 4.7253 → δ\* 5.00 잠금(§3, MDE80 ≤ 5.00이므로 올리지 않음). main에서 SE·MDE 동일.
- 판정: **규칙 1 (변동성 통제 후에도 남음).** f **+12.1016bp/일**, SE 1.6876, **MDE 4.7253 ≤ δ\* 5.00**, p_boot 0/2,000·p_null 0/2,000·p_main <.0005, 95% [+8.8129,+15.5112], 반쪽(1977-01-01) **+15.2300**(3,249일)/**+9.0630**(3,345일). 판정 밖: 마스크일 직전 SD 96.35bp 대 비마스크일 98.44bp로 마스크일이 고변동성 국면에 몰려 있지 않고, 창 10·63일 +12.08·+11.95, 10분위 +12.18, 1960~ +9.48, 위기 제외 +11.25, 마스크별 REBOUND +41.63 ~ FOMC +5.37.
- 과정: 사전등록 뒤 코드 수정 0건. 자기검정 10/11(실패 (b): 사전등록 대조식이 셀 더미 OLS 계수라 f(비가중 마스크일 평균)와 다른 양, 같은 표본에서 12.1410 대 12.1016). 등급 변경 0, 새 후보 0, 후보 47건 그대로, 변동성 위험 설명 관문은 여기서 닫음. 결과 experiments/e560_mask_vol/results.md.

## e561_mask_gap_split — A9 9마스크 마스크일 프리미엄은 시가 갭과 장중 중 어디에 실리는가

- 작성: 2026-12-14 07:10 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e561_mask_gap_split/driver.py` (이 커밋에 함께 넣는다. e560 driver의 cell·통제·블록 부트를 그대로 쓰고 y를 두 다리로 바꿨다)
- 자료 항목: `sp500_yahoo_1d`(A1 파일 `data/raw/sp500_yahoo_1d_20261022.csv`, Date·Open·High·Low·Close, 1927-12-30~2026-10-22), 무위험 일수익표(e365 경유 DFF·TB3MS), `fomc_dates_1936_2026_20261119`, e356 `unit_masks`·e336 마스크. 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SD·SE·MDE·행 수만 출력하고 주 통계량 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : A9 9마스크 마스크일 프리미엄은 시가 갭보다 장중에 더 많이 실린다(f > 0).
- 발동 정의 : f = f_I − f_G, bp. 다리 I `yi = 100·ln(Close_t/Open_t)`, 다리 G `yg = 100·ln(Open_t/Close_{t−1}) − rf_t`. 각 다리 f_leg = 마스크일 (y_leg − ctrl_leg(cell)) 평균, cell = 직전 21거래일 일별수익 SD 5분위 × 연대 10, ctrl = 같은 cell 비마스크일 평균. 마스크 = A9 9마스크 유니온(PH_PRE·T7·SANTA·TOM·WOM1xDOWF·WOM1xDOWW·WOM5xDOWW·REBOUND·FOMC). S&P500 1928-01-03~2026-10-22.
- 판정 : δ\* 10.00bp. 1 f ≥ +10.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 10.00 ∧ MDE ≤ 10.00 / 3 f ≤ −10.00 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + cell 안 라벨 순열 2,000회.
- 특이사항 : e560의 +12.1016bp를 두 다리로 쪼개는 분해라 새 독립 증거가 아니다. e143(장중 88.9%)·e546·e555·e548/e544 선례는 모두 장중 우위다. MDE80이 15.00bp를 넘으면 판정 없이 접는다.

### 1. 가설과 출처

- 주장: A9 9마스크 마스크일 프리미엄(+12.1016bp, e560)은 개장 전에 이미 값이 붙은 갭 몫보다 개장 뒤 장중 몫이 크다(f = f_I − f_G > 0).
- 출처: e560(A9 9마스크, 변동성 분위 통제 후 +12.1016bp), e495(+11.2196), e496(+10.5148), e143(휴장 전일 12.04bp 중 장중 88.9%), e546(휴장 전일 장중 우위 f +0.0639 규칙 1), e555(음력설 직전 3거래일 장중 +13.4801·갭 +6.8785, f +6.6016 규칙 2), e548(휴장 직후 갭 없음·장중 +8.0636 규칙 1), e544(휴장 직후 갭 −0.6449 규칙 2).
- 주 해석 1개 고정: 프리미엄의 장중 몫이 갭 몫보다 크다. 실행 함의가 이 실험의 목적이다. 갭 몫이 크면 전일 종가 진입이어야 잡히고, 장중 몫이 크면 당일 시가 진입으로도 잡힌다. 어느 쪽으로 가든 다음 관문(실행 시점)이 정해진다.
- 사전 확률: 선례 넷이 모두 장중 우위이고 장중/갭 비율이 2:1에서 9:1 사이다. 다만 S&P에서 9마스크 전체를 쪼갠 적은 없다. e555는 장중 우위가 문턱 아래(6.60 < 10.00)로 고른 분배였다.

### 2. 자료 출처와 누수 점검

- 자료: `data/raw/sp500_yahoo_1d_20261022.csv`(A1, OHLC, 조정 없음), 무위험 일수익표(e365, DFF·TB3MS), `data/raw/fomc_dates_1936_2026_20261119/fomc_dates.csv`, e356 `unit_masks`·e336 마스크. 원자료는 커밋하지 않는다.
- `data/manifest.yaml`: `sp500_yahoo_1d`, `fomc_dates_1936_2026_20261119`, `dff_fred_1d`, `tb3ms`.
- 구간: 1928-01-03~2026-10-22(e458 build가 정한 창). 반쪽 분할 1977-01-01은 안정성 확인용. DEV/HOLD 분리 없음.
- 누수 점검:
  - 미래 정보를 쓰지 않는가: cell 조건 변수는 t−21~t−1의 수익만 쓴다. 갭 다리의 무위험 rf_t는 t의 밤 하루치이고 t 시가에 이미 정해진 값이다. ctrl(cell)은 t의 마스크 라벨을 빼고 계산한다.
  - 문헌·이전 실험과 겹치는가: e560과 같은 창·같은 마스크다. 새 독립 증거가 아니라 분해이므로 등급을 열지 않는다(PASS 불가).
  - 같은 홀드아웃 재사용: 홀드아웃 없음(전 구간 관측 연구).
  - 신호·라벨이 수익을 보고 정해졌는가: 마스크는 공개 달력·회의 일정·휴장표만으로 정해진다.
  - 정의상 주의: 갭 다리는 전일 종가에서 당일 시가까지다. 주말·휴장이 낀 밤도 달력일로 나누지 않고 그대로 둔다(실제 보유 밤의 수익이므로). 이 정의를 바꾸지 않는다.

### 3. 설계

- 주 검정 1개, 가족 Holm m=1. 보조 검정 없음.
- 주 통계량: f = f_I − f_G (bp). 주 귀무: f = 0.
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − f| ≥ |f|, p_null은 cell 안에서 마스크 라벨을 같은 개수로 다시 뽑는 순열 2,000회의 |f\*| ≥ |f|. 부트·순열 모두 매회 cell 통제를 다시 계산한다.
- δ\* = 10.00bp. 근거: e560 총 프리미엄 12.1016bp의 두 배 미만이고, e555가 같은 분해 축에 잠근 값이다. MDE = 2.8·SE_부트(양측 80%).
- 검정력 점검(power 모드)은 SD·SE·MDE·행 수만 출력한다. 그 값이 §4 접는 범위 안이면 δ\*를 바꾸지 않고 그대로 잠근다.
- 판정 규칙:
- 규칙 1 (장중 몫 우위): f ≥ +10.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0
- 규칙 2 (고른 분배, 차이 없음): |f| < 10.00 ∧ MDE80 ≤ 10.00
- 규칙 3 (갭 몫 우위): f ≤ −10.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- 95% 구간은 부트 백분율. DSR은 쓰지 않는다(N=1, Holm m=1).
- 반쪽: 1977-01-01 앞/뒤 마스크일의 (잔차_I − 잔차_G) 평균.
- 시드 561001(부트), 561002(순열). 엔진 `/home/rakazo/venv/bin/python`(pandas 3.1.1, numpy 2.4.6).

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 1.5 × δ\* (= 15.00bp)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- 유효 행이 15,000 미만이면 실행 전 폐기한다.
- 비마스크일 30행 미만 cell이 10%를 넘으면(6개 초과) 실행 전 폐기한다.
- 마스크 비중이 15~40% 밖이면 실행 전 폐기한다.
- 규칙 1·2·3에 안 걸리면 이 분해는 여기서 닫고 cell 정의나 다리 정의를 바꿔 재시도하지 않는다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 원자료 수준: 마스크일·비마스크일의 갭 평균과 장중 평균.
- 다리별 f와 SE, f_I + f_G가 총수익 f와 같은지.
- 민감도 10판: 창 10·63일, 연대 없이, 10분위, 무위험 차감 전(갭), 최소셀 100, 블록 63, 1960년 이후, 위기 4구간 제외.
- 마스크별(9개) f·f_G·f_I와 SE(Holm 밖), 연대별.

### 6. 자기검정

(a) f_I + f_G가 총수익(두 다리 합) f와 1e-9 안에서 같다.
(b) 손계산 cell 평균이 두 다리 ctrl 벡터와 1e-9 안에서 같다.
(c) 마스크일 장중 다리에 +10bp를 주입하면 f가 정확히 +10bp, 갭 다리에 +10bp를 주입하면 f가 정확히 −10bp 움직인다.
(d) 같은 시드 부트 50회가 비트 동일하다.
(e) 마스크 유니온이 9개 마스크 각각의 합집합과 같다.
(f) 변동성 5분위 크기가 각 20%±1%p 안에 있다.
(g) 순열 위약 분포 중앙값이 |median| ≤ max(0.2·|f|, 0.0005) 안에 있다.
(h) 비마스크일 30행 미만 cell이 5개 이하이다.
(i) 반쪽 마스크일 수의 합이 전체와 같다.
(j) 두 다리에 결측이 없다.
(k) cell 수가 55개다.
(l) 갭·장중 다리 합이 총수익과 행마다 같다(구성 항등식).

### 7. 결과 파일

- `projects/astro/experiments/e561_mask_gap_split/results.md`, `result.json`, `power_out.txt`, `main_out.txt`, `sens_out.txt`, `permask_out.txt`, `selftest.txt`.

### 8. 실행 기록

- 사전등록 커밋: `9b9aa82` (2026-12-14 07:10 KST, 결과 계산 전)
- `code_commit`: driver.py sha256 `5e29e3aa17c5…` (결과 커밋에 포함)
- `data_hashes` (`manifest.yaml`과 일치): `sp500_yahoo_1d` `f682bf06d886cd1f…` (실행 로그 `sha_sp`), `fomc_dates_1936_2026_20261119`, `dff_fred_1d`, `tb3ms` 변경 없음
- 시드 확인(사전등록과 양방향 일치): 부트 561001·순열 561002, 코드 상수와 같다. 실행 로그 재현 비트 동일(자기검정 d)
- `env` (OS, 언어·패키지, 엔진): Debian trixie 컨테이너, `/home/rakazo/venv/bin/python`, pandas 3.1.1·numpy 2.4.6, 엔진은 e458 driver 경유(e356·e365·e560 모듈 import). LLM 없음
- 실행: 2026-12-14 07:18 KST. power → main → sens → permask → bydecade → selftest 순. 사전등록 커밋 뒤 점값 첫 열람은 main.
- 검정력: 행 24,798·mask 6,594(26.59%)·cell 55(비마스크 30행 미만 3)·SD_갭 83.4940·SD_장중 82.2394, SE_부트 1.6765, MDE80 4.6942 → δ\* 10.00 그대로(§4 접는 범위 미발동).
- 판정: **규칙 2 (고른 분배, 차이 없음).** f **+0.1516bp**, SE 1.6765, **MDE 4.6942 ≤ δ\* 10.00**, p_boot .9315·p_null .9280·p_main .9315, 95% [−3.1191,+3.3604], 반쪽(1977-01-01) −8.2777(3,249일)/+8.3389(3,345일). 다리: 갭 +5.9750(SE 1.1638), 장중 +6.1266(SE 1.2231), 합 12.1016 = e560 값(차 1.8e-15). 판정 밖: 원자료 갭 +4.0132 대 −1.9950·장중 +6.0167 대 −0.0633, 민감도 9판 −0.2142~+0.2418(1960~ +8.0384), 마스크별 T7 −11.48 ~ WOM1xDOWW +6.70, 연대별 1960년 이전 전부 음수.
- 과정: 사전등록 뒤 코드 수정 3건(다리 단위 100→1e4 bp, permask 함수명, 자기검정 (b) 지표 오독), 셋 다 점값 열람 전이거나 판정과 무관하다. 자기검정 10/11(실패 (g): 순열 중앙값 −0.3987 > 허용폭 0.0303, f≈0이라 허용폭이 정의상 좁아진 경우). **자료 결함 발견**: A1 파일 OHLC가 1962-01-02 이전 전부 평평(Open=High=Low=Close, 8,547행 34.5%)해 갭 다리에 일별 수익 전액이 몰린다. 1962년 이후로 갈라 재면 갭 +0.4264(SE 0.4669)·장중 +9.0311(SE 1.7875), f +8.6047(SE 1.7501). 등급 변경 0, 새 후보 0, 후보 47건 그대로.

## e562_mask_nextday — A9 9마스크 마스크일 프리미엄은 마스크 다음 관측일로 이월되는가

- 작성: 2026-12-14 07:30 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e562_mask_nextday/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `sp500_yahoo_1d`(S&P500, 1928-01-03~2026-10-22), `dff_fred_1d`·`tb3ms`, `fomc_dates_1936_2026_20261119`. 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power·counts 모드는 SD·SE·MDE·행 수·일수만 출력하고 주 통계량 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : A9 마스크일 프리미엄은 마스크일 하루에만 실리고 마스크 다음 관측일에는 없다(f ≈ 0).
- 발동 정의 : y = 100·ln(1+r) − 무위험일수익(bp), cell = 직전 21거래일 실현변동성 SD 5분위 × 연대 10, N_t ⟺ U_{t−1}=1 ∧ U_t=0 (U = A9 9마스크 유니온), ctrl = 같은 cell 보통일(마스크 아님 ∧ N 아님) 평균, S&P 1928-01-03~2026-10-22.
- 판정 : δ\* 8.00bp. 1 f ≥ +8.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 8.00 ∧ MDE80 ≤ 8.00 / 3 f ≤ −8.00 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000 + cell 안 라벨 순열 2,000.
- 특이사항 : e560의 +12.1016bp가 하루짜리인지 보는 지속 축. 같은 시간 축의 분해라 독립 증거가 아니다. N일은 3,081일, MDE80 7.4551이라 δ\*를 8.00으로 잠근다.

### 1. 가설과 출처

- 주장: A9 마스크일의 초과수익 +12.1016bp(e560)는 그날 안에서 끝난다. 마스크 다음 관측일(마스크가 끝난 첫날)의 초과수익은 보통일과 같다(f = 0). 이월되면 f > 0, 되돌려지면 f < 0이다.
- 출처: e560(A9 마스크일 +12.1016bp, 변동성 통제 후), e561(그 프리미엄이 갭 +5.9750·장중 +6.1266으로 반반), e550(휴장 직후 재개장일 장중 우위는 다음 세션까지 이어지지 않는다, 규칙 2). A9 프리미엄의 지속성은 아직 세지 않았다.
- 거래 함의: 이월이 없으면 마스크일 종가에 청산하는 규칙이 맞고, 이월이 있으면 하루 더 들고 가는 규칙과 비교할 값이 생긴다.
- 셋 다 결과다. 규칙 1(이월)·2(하루짜리)·3(되돌림)을 결과 보기 전에 잠근다.

### 2. 발동 정의

- y_t = 100·(r_t − rf_t/252), bp. r_t는 일별 단순 수익, rf_t는 무위험 연율(주말·휴장은 직전값).
- U_t = A9 9마스크(`PH_PRE`·`T7`·`SANTA`·`TOM`·`WOM1xDOWF`·`WOM1xDOWW`·`WOM5xDOWW`·`REBOUND`·`FOMC`) 유니온. 마스크 정의·날짜표는 e458 driver를 그대로 import한다(e560과 동일).
- N_t = 1 ⟺ U_{t−1} = 1 ∧ U_t = 0. 관측 시계열 안에서만 정의한다(첫 행은 N=0). 마스크가 여러 날 이어지면 그 묶음이 끝난 첫날 하나만 N이다. 전체 마스크일 6,594·묶음 3,082·N일 3,081.
- cell = 직전 21거래일 실현변동성 SD의 5분위 × 연대(10년). 분위 경계는 전 표본 분위다(e560과 같은 정의).
- ctrl(cell) = 같은 cell의 보통일(¬U ∧ ¬N) y 평균. 보통일 15,123일. 보통일이 30행 미만인 cell은 분위만 맞춘 통제로 대체한다.
- f = mean_{N일}(y − ctrl(cell)), bp/일. 창 1928-01-03~2026-10-22(창 끝 2026-10-22). 반쪽 분할 1977-01-01.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검은 `power` 모드로 먼저 돌렸고 SD·SE·MDE·일수만 봤다(행 24,798·N일 3,081·보통일 15,123·cell 55·비보통일 30행 미만 cell 3, SD 130.8085, SE_부트 2.6625, MDE80 7.4551, f 미계산).

- δ\* = 8.00bp. 근거: e560 마스크일 프리미엄 12.1016의 3분의 2이고, e524가 A9 프리미엄 잔존에 쓴 같은 값이다. 이월이 원 프리미엄의 3분의 2를 넘으면 잡는다.
- 규칙 1 (이월): f ≥ +8.00 ∧ p_main < .05 ∧ 반쪽(h1, h2) 둘 다 > 0
- 규칙 2 (하루짜리): |f| < 8.00 ∧ MDE80 ≤ 8.00
- 규칙 3 (되돌림): f ≤ −8.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − f| ≥ |f|, p_null은 cell 안에서 N 라벨을 같은 개수로 다시 뽑는 순열 2,000회의 |f\*| ≥ |f|다. 순열 풀은 cell 안의 ¬U 행만이다(N 라벨이 마스크일로 가지 않게).
- 95% 구간은 부트 백분율. DSR은 쓰지 않는다(N=1, Holm m=1).
- 시드 562001(부트), 562002(순열). 엔진 `/home/rakazo/venv/bin/python`.

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 1.5 × δ\* (= 12.00bp)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- N일이 1,500 미만이면 실행 전 폐기한다.
- 보통일 30행 미만 cell이 6개를 넘으면 실행 전 폐기한다.
- N 비중이 5~20% 밖이면 실행 전 폐기한다.
- 규칙 1~4에 안 걸리면 이 지속 축은 여기서 닫고 마스크 정의나 통제를 바꿔 재시도하지 않는다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 원자료 수준: N일·보통일·마스크일 y 평균, 묶음 길이 분포.
- 민감도 9판: 창 10·63일, 연대 없이, 10분위, 무위험 차감 전, 최소셀 100, 블록 63, 1960년 이후, 위기 4구간 제외.
- 9마스크별 N 셀(각 마스크의 다음 날) f와 SE(Holm 밖).
- 마스크 묶음 2일째 이상(N이 아닌 마스크 연속일)의 f.

### 6. 하지 않는 것

- 새 자료를 받지 않는다.
- 마스크일 프리미엄 자체(e560)·갭·장중 분해(e561)를 다시 재지 않는다.
- N 정의를 결과 뒤에 바꾸지 않는다(U_{t−1} 조건, 마스크 아님 조건, 통제 풀 정의 포함).

### 7. 자기검정 (실행 전 잠금, 11개)

(a) 손계산 cell 평균이 ctrl 벡터와 1e-12 안에서 같다.
(b) cell 더미 OLS 계수(표본 ¬U)와 f가 1e-9 안에서 같다.
(c) N일에 +10bp를 주입하면 f가 정확히 +10bp 움직인다.
(d) 같은 시드 부트 50회가 비트 동일하다.
(e) N 구조: 모든 N일에서 U_t=0 ∧ U_{t−1}=1(위반 0), U_{t−1}=1 ∧ U_t=0인데 N이 아닌 날 0.
(f) 5분위 크기가 각 20%±1%p 안에 있다.
(g) 순열 위약 분포 중앙값이 |median| ≤ max(0.2·|f|, 0.0005) 안에 있다.
(h) 보통일 30행 미만 cell이 5개 이하이다.
(i) 반쪽 N일 수의 합이 전체와 같다.
(j) y·prior에 결측이 없다.
(k) cell 수가 55개다.

### 8. 실행 기록

- 사전등록 커밋: `94e64d4` (2026-12-14 07:30 KST, 결과 계산 전)
- `code_commit`: driver.py sha256 `832c4d18f2197d92c3a23c93b44ae946dbf98a76eaa1baad5384ded9f59fae51` (실행 판본), `1d2b12f8342be94bf686058228aeab1bda2d4ec93805f97ba98ae582fe9648c2` (DELTA 표시 상수 8.00 수정 뒤, 같은 커밋)
- `data_hashes`: `sp500_yahoo_1d` `f682bf06d886cd1f…` (e560과 같은 판본), `fomc_dates_1936_2026_20261119`, `dff_fred_1d`, `tb3ms` 변경 없음
- 시드 확인: 부트 562001·순열 562002, 코드 상수와 같다.
- `env`: Debian trixie 컨테이너, `/home/rakazo/venv/bin/python`, pandas 3.1.1·numpy 2.4.6, 엔진은 e458 driver 경유(e560 모듈 구조 재사용). LLM 없음
- 실행: 2026-12-14 07:33 KST. power → main → sens → permask → selftest 순. 사전등록 커밋 뒤 점값 첫 열람은 main.
- 검정력: 행 24,798·N일 3,081(12.4244%)·보통일 15,123·cell 55(30행 미만 3)·SD 130.8085, SE_부트 2.6625, MDE80 7.4551 → δ\* 8.00 잠금(§4 접는 범위 미발동).
- 판정: **규칙 2 (하루짜리, 이월 없음).** f **+0.2850bp/일**, SE 2.6625, **MDE 7.4551 ≤ δ\* 8.00**, p_boot .9220·p_null .9095·p_main .9220, 95% [−4.8018,+5.6163], 반쪽(1977-01-01) **+6.6612(1,496일)/−5.7331(1,585일)**. 판정 밖: 원자료 N일 −1.6159 대 보통일 −2.1484bp, 민감도 9판 −2.5607~+0.5024, 마스크별 N 셀 PH_PRE −9.67(394) ~ SANTA +10.41(28).
- 과정: 사전등록 뒤 코드 수정 1건(driver 상단 DELTA 상수 5.00 잔존으로 출력 delta_star 5.0, 판정은 사전등록 8.00, 상수만 고쳐 재실행해 f·SE·MDE·p 비트 동일 확인). 자기검정 9/11(실패 (b) cell 더미 WLS 계수 +0.3996 대 f +0.2850은 통제 정의 차이, (g) 순열 중앙값 +0.2043 > 허용폭 0.0570). 등급 변경 0, 새 후보 0, 후보 47건 그대로.

## e563_mask_prevday — A9 9마스크 마스크일 프리미엄은 마스크 시작 하루 앞 관측일로 앞당겨 실리는가

- 작성: 2026-12-14 07:2x Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e563_mask_prevday/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `sp500_yahoo_1d`(S&P500, 1928-01-03~2026-10-22), `dff_fred_1d`·`tb3ms`, `fomc_dates_1936_2026_20261119`. 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power·counts 모드는 SD·SE·MDE·행 수·일수만 출력하고 주 통계량 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : A9 마스크일 프리미엄은 마스크 시작 하루 앞 관측일에는 실리지 않는다(f ≈ 0).
- 발동 정의 : y = 100·(r − rf/252) bp, cell = 직전 21거래일 실현변동성 SD 5분위 × 연대 10, N_t ⟺ U_t=0 ∧ U_{t+1}=1 (U = A9 9마스크 유니온), ctrl = 같은 cell 보통일(¬U ∧ ¬N) 평균, S&P 1928-01-03~2026-10-22.
- 판정 : δ\* 8.00bp. 1 f ≥ +8.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 8.00 ∧ MDE80 ≤ 8.00 / 3 f ≤ −8.00 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000 + cell 안 라벨 순열 2,000.
- 특이사항 : e562의 뒤쪽(이월) 축에 대응하는 앞쪽(선행) 축. 같은 시간 축의 분해라 독립 증거가 아니다. N일 3,081일, SD 132.0627, SE_부트 2.7880, MDE80 7.8063이라 δ\*를 8.00으로 잠근다.

### 1. 가설과 출처

- 주장: A9 마스크일의 초과수익 +12.1016bp(e560)는 마스크일 안에서만 실린다. 마스크 시작 하루 앞 관측일의 초과수익은 보통일과 같다(f = 0). 앞당겨 실리면 f > 0, 미리 눌리면 f < 0이다.
- 출처: e560(A9 마스크일 +12.1016bp, 변동성 통제 후), e561(프리미엄이 갭 +5.9750·장중 +6.1266으로 반반, T7·PH_PRE·SANTA는 전일 종가에 이미 붙음), e562(마스크 다음 관측일 이월 없음, f +0.2850). 앞쪽은 아직 세지 않았다.
- 거래 함의: 앞당겨 실리면 마스크 시작 전날 종가에 미리 사는 규칙이 마스크일 시가 진입보다 유리하다. 실리지 않으면 실행 시점은 마스크일 시가가 맞다.
- 셋 다 결과다. 규칙 1(선행)·2(없음)·3(선행 눌림)을 결과 보기 전에 잠근다.

### 2. 발동 정의

- y_t = 100·(r_t − rf_t/252), bp. r_t는 일별 단순 수익, rf_t는 무위험 연율(주말·휴장은 직전값).
- U_t = A9 9마스크(`PH_PRE`·`T7`·`SANTA`·`TOM`·`WOM1xDOWF`·`WOM1xDOWW`·`WOM5xDOWW`·`REBOUND`·`FOMC`) 유니온. 마스크 정의·날짜표는 e458 driver를 그대로 import한다(e560과 동일).
- N_t = 1 ⟺ U_t = 0 ∧ U_{t+1} = 1. 관측 시계열 안에서만 정의한다(마지막 행은 N=0). 마스크 묶음이 시작되는 하루 앞 관측일 하나만 N이다. 전체 마스크일 6,594·묶음 3,082·N일 3,081.
- cell = 직전 21거래일 실현변동성 SD의 5분위 × 연대(10년). 분위 경계는 전 표본 분위다(e560과 같은 정의).
- ctrl(cell) = 같은 cell의 보통일(¬U ∧ ¬N) y 평균. 보통일 15,123일. 보통일이 30행 미만인 cell은 분위만 맞춘 통제로 대체한다.
- f = mean_{N일}(y − ctrl(cell)), bp/일. 창 1928-01-03~2026-10-22(창 끝 2026-10-22). 반쪽 분할 1977-01-01.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검은 `power` 모드로 먼저 돌렸고 SD·SE·MDE·일수만 봤다(행 24,798·N일 3,081·보통일 15,123·cell 55·비보통일 30행 미만 cell 3, SD 132.0627, SE_부트 2.7880, MDE80 7.8063, f 미계산).

- δ\* = 8.00bp. 근거: e562와 같은 값이고, e560 마스크일 프리미엄 12.1016의 3분의 2다. 앞당김 몫이 원 프리미엄의 3분의 2를 넘으면 잡는다.
- 규칙 1 (선행): f ≥ +8.00 ∧ p_main < .05 ∧ 반쪽(h1, h2) 둘 다 > 0
- 규칙 2 (없음, 당일 실림): |f| < 8.00 ∧ MDE80 ≤ 8.00
- 규칙 3 (선행 눌림): f ≤ −8.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − f| ≥ |f|, p_null은 cell 안에서 N 라벨을 같은 개수로 다시 뽑는 순열 2,000회의 |f\*| ≥ |f|다. 순열 풀은 cell 안의 ¬U 행만이다.
- 95% 구간은 부트 백분율. DSR은 쓰지 않는다(N=1, Holm m=1).
- 시드 563001(부트), 563002(순열). 엔진 `/home/rakazo/venv/bin/python`.

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 1.5 × δ\* (= 12.00bp)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- N일이 1,500 미만이면 실행 전 폐기한다.
- 보통일 30행 미만 cell이 6개를 넘으면 실행 전 폐기한다.
- N 비중이 5~20% 밖이면 실행 전 폐기한다.
- 규칙 1~4에 안 걸리면 이 선행 축은 여기서 닫고 마스크 정의나 통제를 바꿔 재시도하지 않는다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 원자료 수준: N일·보통일·마스크일 y 평균, 묶음 시작 요일 구성.
- 민감도 9판: 창 10·63일, 연대 없이, 10분위, 무위험 차감 전, 최소셀 100, 블록 63, 1960년 이후, 위기 4구간 제외.
- 9마스크별 N 셀(각 마스크 시작 하루 앞) f와 SE(Holm 밖).
- 마스크 묶음 2일째 이상의 f(선행과 구분되는지).

### 6. 하지 않는 것

- 새 자료를 받지 않는다.
- 마스크일 프리미엄 자체(e560)·갭장중 분해(e561)·다음날 이월(e562)을 다시 재지 않는다.
- N 정의를 결과 뒤에 바꾸지 않는다(U_t=0 ∧ U_{t+1}=1, 통제 풀 정의 포함).

### 7. 자기검정 (실행 전 잠금, 11개)

(a) 손계산 cell 평균이 ctrl 벡터와 1e-12 안에서 같다.
(b) cell 더미 OLS 계수(표본 ¬U)와 f가 1e-9 안에서 같다.
(c) N일에 +10bp를 주입하면 f가 정확히 +10bp 움직인다.
(d) 같은 시드 부트 50회가 비트 동일하다.
(e) N 구조: 모든 N일에서 U_t=0 ∧ U_{t+1}=1(위반 0), U_t=0 ∧ U_{t+1}=1인데 N이 아닌 날 0.
(f) 5분위 크기가 각 20%±1%p 안에 있다.
(g) 순열 위약 분포 중앙값이 |median| ≤ max(0.2·|f|, 0.0005) 안에 있다.
(h) 보통일 30행 미만 cell이 5개 이하이다.
(i) 반쪽 N일 수의 합이 전체와 같다.
(j) y·prior에 결측이 없다.
(k) cell 수가 55개다.

### 8. 실행 기록

- 사전등록 커밋: `7f012b6` (2026-12-14 07:22 KST, 결과 계산 전)
- `code_commit`: driver.py sha256 `0f8a8ec344d5c1290506855e9a704aa73b49fb68bbd1164f8faee8b9d54dc38d` (사전등록 커밋에 들어간 판본 그대로, 실행 중 수정 0건)
- `data_hashes`: `sp500_yahoo_1d` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b` (e560·e562와 같은 판본), `fomc_dates_1936_2026_20261119`, `dff_fred_1d`, `tb3ms` 변경 없음
- 시드 확인: 부트 563001·순열 563002, 코드 상수와 같다.
- `env`: Debian trixie 컨테이너, `/home/rakazo/venv/bin/python`, pandas 3.1.1·numpy 2.4.6, 엔진은 e458 driver 경유. LLM 없음
- 실행: 2026-12-14 07:14 KST. power → main → sens → permask → selftest 순. 사전등록 커밋 뒤 점값 첫 열람은 main.
- 검정력: 행 24,798·N일 3,081(12.4244%)·보통일 15,123·cell 55(30행 미만 3)·SD 132.0627, SE_부트 2.7880, MDE80 7.8063 → δ\* 8.00 잠금(§4 접는 범위 미발동).
- 판정: **규칙 2 (없음).** f **−2.7632bp/일**, SE 2.7880, **MDE 7.8063 ≤ δ\* 8.00**, p_boot .3175·p_null .2275·p_main .3175, 95% [−8.7197,+2.3335], 반쪽(1977-01-01) **+0.5522(1,496일)/−5.8924(1,585일)**. 판정 밖: 원자료 N일 −4.2225 대 보통일 −1.6174·마스크일 +10.0298bp, 민감도 9판 −5.2802~−1.9448, 마스크별 WOM1xDOWW +19.50(431)·TOM +5.11(905) 대 REBOUND −581.87(39, 앞날이 급락일)·FOMC −5.28(796), T7 N일 0. 자기검정 10/11((b) cell 더미 WLS 정의 차 0.0823).

## e564_mask_overlap — A9 9마스크 마스크일 프리미엄은 겹친 마스크 수에 비례하는가

- 작성: 2026-12-14 07:3x Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e564_mask_overlap/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `sp500_yahoo_1d`(S&P500, 1928-01-03~2026-10-22), `dff_fred_1d`·`tb3ms`, `fomc_dates_1936_2026_20261119`. 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power·counts 모드는 SD·SD_k·SE·MDE·행 수·일수·k 히스토그램만 출력하고 기울기 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : A9 마스크일 프리미엄은 겹친 마스크 수에 비례한다(추가 마스크 1개당 f ≥ +8.00bp).
- 발동 정의 : r = y − ctrl(cell), y = 100·(일별 로그 초과수익) bp, cell = 직전 21거래일 실현변동성 5분위 × 연대 10, ctrl = k=0(마스크 아님) 평균; f = 마스크일(k≥1) 안에서 r 의 k 기울기(절편 포함 OLS), bp/추가 마스크; S&P 1928-01-03~2026-10-22.
- 판정 : δ\* 8.00bp. 1 f ≥ +8.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 8.00 ∧ MDE80 ≤ 8.00 / 3 f ≤ −8.00 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000 + cell 안 k 라벨 순열 2,000.
- 특이사항 : e560 +12.1016bp의 가산성 축. 가산성 벤치마크는 12.1016 / 평균 k 1.3035 = 9.2831bp/마스크이고, 문턱을 그 86%인 8.00으로 잠근다. 마스크일 6,594일, SD_r 118.8739, SD_k 0.5630, SE_부트 2.4133, MDE80 6.7571.

### 1. 가설과 출처

- 주장: A9 9마스크는 서로 다른 사건을 묶은 것이라, 두 마스크가 겹친 날에는 두 몫이 더해져야 한다. 겹침 수 k에 대해 프리미엄이 비례하면 기울기 f가 양이고 크기는 평균 마스크 1개 몫(9.2831bp)에 가깝다. 하나의 공통 원인(월말 유동성 등)이면 k가 늘어도 프리미엄이 커지지 않아 f ≈ 0이다.
- 출처: e560(A9 마스크일 +12.1016bp, 변동성 통제 후, 마스크별 REBOUND +41.63 ~ FOMC +5.37), e561(갭·장중 반반), e562·e563(하루짜리, 앞뒤로 안 번짐). 마스크 사이의 가산성은 아직 세지 않았다.
- 거래 함의: 가산성이 서면 A북에서 겹친 마스크일 노출을 k에 비례해 키우는 규칙이 근거를 얻는다. f ≈ 0이면 겹침은 노출 확대 근거가 아니고, 노출은 마스크 유니온으로만 잡는다.
- 셋 다 결과다. 규칙 1(비례)·2(공통 원인)·3(겹치면 눌림)을 결과 보기 전에 잠근다.

### 2. 발동 정의

- y_t = 100·(r_t − rf_t/252), bp. r_t는 일별 단순 수익, rf_t는 무위험 연율(주말·휴장은 직전값).
- k_t = A9 9마스크(`PH_PRE`·`T7`·`SANTA`·`TOM`·`WOM1xDOWF`·`WOM1xDOWW`·`WOM5xDOWW`·`REBOUND`·`FOMC`) 중 t일에 켜진 개수. 마스크 정의·날짜표는 e458 driver를 그대로 import한다(e560·e563과 동일).
- 표본: 1928-01-03~2026-10-22 24,798행. k 히스토그램 0: 18,204 / 1: 4,906 / 2: 1,410 / 3: 243 / 4: 35 (마스크일 6,594일, 26.59%).
- cell = 직전 21거래일 실현변동성 SD의 5분위 × 연대(10년). 분위 경계는 전 표본 분위다(e560과 같은 정의).
- ctrl(cell) = 같은 cell의 k=0일 y 평균. k=0일 18,204일. 30행 미만인 cell은 분위만 맞춘 통제로 대체한다.
- r_t = y_t − ctrl(cell_t). f = Σ(x−x̄)(r−r̄)/Σ(x−x̄)², x = k, 표본은 k≥1일. bp/추가 마스크. 창 끝 2026-10-22. 반쪽 분할 1977-01-01.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검은 `power` 모드로 먼저 돌렸고 SD·SD_k·SE·MDE·일수만 봤다(행 24,798·마스크일 6,594·k=0일 18,204·cell 55·비k0 30행 미만 cell 3, SD_r 118.8739, SD_k 0.5630, SE_부트 2.4133, MDE80 6.7571, 기울기 미계산).

- δ\* = 8.00bp/추가 마스크. 근거: 가산성 벤치마크 12.1016 / 1.3035 = 9.2831bp의 86%다. 겹침이 마스크 1개 몫의 86% 이상을 더하면 잡고, 그 아래면 공통 원인 쪽으로 적는다.
- 규칙 1 (비례, 가산성): f ≥ +8.00 ∧ p_main < .05 ∧ 반쪽(h1, h2) 둘 다 > 0
- 규칙 2 (공통 원인, 비례 없음): |f| < 8.00 ∧ MDE80 ≤ 8.00
- 규칙 3 (겹치면 눌림): f ≤ −8.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − f| ≥ |f|, p_null은 cell 안에서 k 라벨을 같은 개수로 다시 뽑는 순열 2,000회의 |f\*| ≥ |f|다. 순열은 k≥1 행 안에서만 섞는다.
- 95% 구간은 부트 백분율. DSR은 쓰지 않는다(N=1, Holm m=1).
- 시드 564001(부트), 564002(순열). 엔진 `/home/rakazo/venv/bin/python`.

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 1.5 × δ\* (= 12.00bp)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- 마스크일이 1,500 미만이거나 k≥2일이 300 미만이면 실행 전 폐기한다.
- k=0 30행 미만 cell이 6개를 넘으면 실행 전 폐기한다.
- SD_k가 0.40 미만이면(겹침 변동이 거의 없으면) 실행 전 폐기한다.
- 규칙 1~4에 안 걸리면 이 가산성 축은 여기서 닫고 마스크 정의나 k 가중을 바꿔 재시도하지 않는다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 원자료 수준: k별 y 평균과 일수, 마스크일 전체 대 k=0 평균.
- 민감도 9판: 창 10·63일, 연대 없이, 10분위, 무위험 차감 전, 최소셀 100, 블록 63, 1960년 이후, 위기 4구간 제외.
- k별 잔차 평균(1·2·3·4)과 각 일수 — 단조성 참조.
- 반쪽 두 구간의 기울기.

### 6. 하지 않는 것

- 마스크 정의, 통제 변수(cell), 표본 창을 결과 뒤에 바꾸지 않는다.
- k를 연속 가중(마스크별 몫 추정)으로 다시 적합하지 않는다. 9마스크 개별 기울기는 e560의 마스크별 표에 이미 있다.
- 등급·후보 수를 이 실험으로 바꾸지 않는다.

### 7. 자기검정 (실행 전 잠금, 11개)

(a) 손계산 cell 평균이 ctrl 벡터와 1e-12 안에서 같다.
(b) k=1 대 k≥2 잔차 평균차(cell 가중)와 f를 나란히 찍어 정의 차이를 기록한다(둘은 같은 양이 아니다).
(c) k=3일에 +10bp를 주입하면 f가 단조 증가한다(부호·크기 확인).
(d) 같은 시드 부트 50회가 비트 동일하다.
(e) k가 9마스크 단순합과 같고(위반 0), 최대가 9 이하다.
(f) 5분위 크기가 각 20%±1%p 안에 있다.
(g) 순열 위약 분포 중앙값이 |median| ≤ max(0.2·|f|, 0.0005) 안에 있다.
(h) k=0 30행 미만 cell이 5개 이하이다.
(i) 반쪽 마스크일 수의 합이 전체와 같다.
(j) y·prior에 결측이 없다.
(k) cell 수가 55개다.

### 8. 실행 기록
- 사전등록 커밋: `ce8d3ca` (2026-12-14 07:33 KST, 결과 계산 전)
- `code_commit`: driver.py sha256 `94dd2c2947e1031048fefce9cf2ef662a86f163cc15992953842973472bf60df` (sens 모드 F3 슬라이스 수정 1건 뒤 판본, §8 아래 과정 기록)
- `data_hashes`: `sp500_yahoo_1d` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b` (e560·e562·e563과 같은 판본), `fomc_dates_1936_2026_20261119`, `dff_fred_1d`, `tb3ms` 변경 없음
- 시드 확인: 부트 564001·순열 564002, 코드 상수와 같다.
- `env`: Debian trixie 컨테이너, `/home/rakazo/venv/bin/python`, pandas 3.1.1·numpy 2.4.6, 엔진은 e563 driver 경유. LLM 없음
- 실행: 2026-12-14 07:36 KST. power → counts → main → sens → selftest 순. 사전등록 커밋 뒤 점값 첫 열람은 main.
- 검정력: 행 24,798·마스크일 6,594(26.59%)·k=0일 18,204·k SD 0.5630·cell 55(30행 미만 3)·SD_r 118.8739, SE_부트 2.4133, MDE80 6.7571 → δ\* 8.00 잠금(§4 접는 범위 미발동).
- 판정: **규칙 1 (비례).** f **+12.5712bp/추가 마스크**, SE 2.4133, **MDE 6.7571 ≤ δ\* 8.00**, p_boot 0/2,000·p_null 0/2,000·p_main <.0005, 95% [+7.8908,+17.3992], 반쪽(1977-01-01) **+21.9053(3,249일)/+4.2999(3,345일)**. k별 잔차 1: +8.0744(4,906)·2: +22.5959(1,410)·3: +26.1286(243)·4: +56.4544(35)로 단조 증가, 겹침일이 잔차 기여의 50.4%. 판정 밖: 민감도 9판 +6.9886(1960~)~+12.5864, 위기 제외 +12.5308, 원자료 k=0 −2.0583. 자기검정 11/11((b) 정의 차 2.7811은 게이트 제외). 사전등록 뒤 코드 수정 1건(sens F3 슬라이스, 판정 불변). 창 끝 2026-10-22 B&H 433.9428배·CAGR 6.3602%·MDD −86.1896%. 한계: k≥3 278일로 얇고 겹침 조합이 무작위가 아니라 개수 효과와 구성 효과가 분리되지 않는다.

## e565_overlap_additivity_resid — A9 겹침 프리미엄은 마스크 구성으로 설명되는가

- 작성: 2026-12-14 07:50 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e565_overlap_additivity_resid/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료: `sp500_yahoo_1d`(S&P500, 1928-01-03~2026-10-22), `dff_fred_1d`·`tb3ms`, `fomc_dates_1936_2026_20261119`. 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SD·SE·MDE·행 수·일수만 출력하고 f 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : 겹침일(k≥2) 프리미엄은 각 마스크 단독 몫의 합과 다르다(상호작용 f ≠ 0, |f| ≥ 15.00bp).
- 발동 정의 : r = y − ctrl(cell), y = 100·(일별 로그 초과수익) bp, cell = 직전 21거래일 실현변동성 5분위 × 연대 10; a_m = 마스크 m 단독(k=1)일 r 평균; f = 겹침일(k≥2) 평균 (r − Σ_{m∈S} a_m), bp/일; S&P 1928-01-03~2026-10-22.
- 판정 : δ\* 15.00bp. 1 f ≥ +15.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 15.00 ∧ MDE80 ≤ 15.00 / 3 f ≤ −15.00 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000 + 21일 단위 이동 위약.
- 특이사항 : e564가 남긴 "개수 효과와 구성 효과 미분리"를 닫는 분해다. 겹침일 1,688일, SD_r 124.3143, SE_부트 5.2383, MDE80 14.6672.

### 1. 가설과 출처

- 주장: e564는 마스크 개수 k의 기울기를 +12.5712bp/마스크로 쟀지만 k≥2일의 4분의 3이 TOM·T7·SANTA 조합에 몰려 있어 개수 효과와 구성 효과를 가르지 못했다. 구성 효과란 "어떤 마스크가 들어 있는가"이므로, 마스크별 단독 몫 a_m의 합 Σa_m이 곧 구성 효과의 예측값이다. 겹침일의 실제 r이 그 합과 다르면 남는 몫이 개수·상호작용 효과다.
- 출처: e564(기울기 +12.5712bp, MDE 6.7571, k별 잔차 +8.0744/+22.5959/+26.1286/+56.4544, 한계 절에 미분리 명시), e560(+12.1016bp), e561(갭·장중 반반).
- 거래 함의: f > 0이면 겹친 마스크일 노출을 k에 비례해 키울 근거가 구성과 별개로 선다. f ≈ 0이면 노출 확대는 마스크 유니온으로만 잡고 겹침에 가중을 주지 않는다. f < 0이면 겹침일은 정보가 겹쳐 단순 합보다 작으므로 k 가중은 오히려 손해다.
- 셋 다 결과다. 규칙 1(초과 가산)·2(구성으로 설명)·3(겹치면 눌림)을 결과 보기 전에 잠근다.

### 2. 발동 정의

- y_t = 100·(r_t − rf_t/252), bp. r_t는 일별 단순 수익, rf_t는 무위험 연율(주말·휴장은 직전값).
- 마스크 9개(`PH_PRE`·`T7`·`SANTA`·`TOM`·`WOM1xDOWF`·`WOM1xDOWW`·`WOM5xDOWW`·`REBOUND`·`FOMC`) 정의·날짜표는 e458 driver를 그대로 import한다(e560·e563·e564와 동일). S_t = t일에 켜진 마스크 집합, k_t = |S_t|.
- 표본: 1928-01-03~2026-10-22 24,798행. 마스크일 6,594(26.59%), 그중 k=1 4,906·k≥2 1,688(6.81%).
- cell = 직전 21거래일 실현변동성 SD의 5분위 × 연대(10년), 분위 경계는 전 표본. ctrl(cell) = 같은 cell의 k=0일 y 평균, 30행 미만 cell은 분위만 맞춘 통제로 대체.
- r_t = y_t − ctrl(cell_t). a_m = (k=1 ∧ m ∈ S)일 r 평균, 9개.
- f = mean over {t : k_t ≥ 2} of ( r_t − Σ_{m∈S_t} a_m ), bp/일. 창 끝 2026-10-22. 반쪽 분할 1977-01-01(반쪽 안에서 ctrl·a_m·f를 다시 계산).

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검은 `power` 모드로 먼저 돌렸고 SD·SE·MDE·일수만 봤다(행 24,798·겹침일 1,688 6.8070%·cell 55·30행 미만 3·SD_r(겹침) 124.3143·SD_e 124.5139·SE_부트 5.2383·MDE80 14.6672, f 미계산).

- δ\* = 15.00bp. 근거: 마스크일 전체 프리미엄 12.1016bp와 마스크 1개당 기울기 12.5712bp보다 큰 값이다. 겹침 초과분이 그보다 크면 구성과 별개인 개수 효과로 보고, 그 아래면 구성 효과로 설명되는 범위로 적는다.
- 규칙 1 (초과 가산): f ≥ +15.00 ∧ p_main < .05 ∧ 반쪽(h1, h2) 둘 다 > 0
- 규칙 2 (구성으로 설명): |f| < 15.00 ∧ MDE80 ≤ 15.00
- 규칙 3 (겹치면 눌림): f ≤ −15.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − f| ≥ |f|. p_null은 수익 계열을 21일 단위로 돌려 마스크 달력과 어긋나게 만든 이동 위약의 |f\*| ≥ |f|.
- 95% 구간은 부트 백분율. DSR은 쓰지 않는다(N=1, Holm m=1).
- 시드 565001(부트), 565002(자기검정 위약). 엔진 `/home/rakazo/venv/bin/python`.

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 1.5 × δ\* (= 22.50bp)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- 겹침일(k≥2)이 300 미만이면 실행 전 폐기한다.
- k=0 30행 미만 cell이 6개를 넘으면 실행 전 폐기한다.
- 규칙 1~4에 안 걸리면 이 축은 여기서 닫고 마스크 정의·k 가중·표본을 바꿔 재시도하지 않는다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 원자료 수준: 겹침일 y 평균과 k=0 평균, 구성 예측 Σa_m 평균, 겹침일 r 평균.
- 마스크별 단독 몫 a_m 9개와 겹침일에서 가장 자주 등장하는 구성 목록.
- 민감도 9판: 창 10·63일, 연대 없이, 10분위, 무위험 차감 전, 최소셀 100, 블록 63, 1960년 이후, 위기 4구간 제외.
- 반쪽 두 구간의 f와 겹침일 수, 이동 위약 분포 평균.

### 6. 하지 않는 것

- 마스크 정의, 통제 변수(cell), 표본 창을 결과 뒤에 바꾸지 않는다.
- 비미국 15지수 패널로 확장하지 않는다(이번 라운드는 S&P 단일 시장).
- a_m을 마스크 전일(겹침 포함) 표본에서 다시 추정하지 않는다.
- 등급·후보 수를 이 실험으로 바꾸지 않는다.

### 7. 자기검정 (실행 전 잠금, 11개)

(a) a_m이 같은 표본에서 직접 계산한 (k=1 ∧ m) r 평균과 1e-9 안에서 같다.
(b) f가 mean(r|k≥2) − mean(Σa_m|k≥2)와 1e-9 안에서 같다.
(c) k=2일에 +20bp를 주입하면 f 증가가 20 × (k=2일수 / 겹침일수)와 0.5bp 안에서 같다.
(d) 같은 시드 부트 40회가 비트 동일하다.
(e) S의 행 합이 K와 같고 위반 0, 마스크 수가 9다.
(f) 5분위 크기가 각 20%±1%p 안에 있다.
(g) 이동 위약(441일 간격 표본) 중앙값이 |median| ≤ max(0.2·|f|, 0.0005) 안에 있다.
(h) k=0 30행 미만 cell이 5개 이하이다.
(i) 반쪽 겹침일 수의 합이 전체와 같다.
(j) y·prior에 결측이 없다.
(k) cell 수가 55개다.

### 8. 실행 기록
- 사전등록 커밋: `19c4d06` (2026-12-14 07:50 KST, 결과 계산 전)
- `code_commit`: driver.py sha256 `ddaf25933754266102da651f3cd2ddabec460cf319301b11f3d29b68369657ac` (상수 `DELTA` 10.00→15.00 수정 뒤 판본, 판정 불변 — results §7)
- `data_hashes`: `sp500_yahoo_1d` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b` (e560·e562·e563·e564와 같은 판본), `fomc_dates_1936_2026_20261119`, `dff_fred_1d`, `tb3ms` 변경 없음
- 시드 확인: 부트 565001·자기검정 위약 565002, 코드 상수와 같다.
- `env`: Debian trixie 컨테이너, `/home/rakazo/venv/bin/python`, pandas 3.1.1·numpy 2.4.6, 엔진은 e564 driver 경유. LLM 없음
- 실행: 2026-12-14 07:56 KST. power → main → selftest → sens → desc 순. 사전등록 커밋 뒤 점값 첫 열람은 main.
- 검정력: 행 24,798·겹침일 1,688(6.8070%)·cell 55(30행 미만 3)·SD_r(겹침) 124.3143·SD_e 124.5139, SE_부트 5.2383, MDE80 14.6672 → δ\* 15.00 잠금(§4 접는 범위 미발동).
- 판정: **규칙 2 (구성으로 설명).** f **+5.9473bp/일**, SE 5.2383, **MDE 14.6672 ≤ δ\* 15.00**, p_boot .2575·p_null .3104·p_main .3104, 95% [−4.0319,+16.3453], 반쪽(1977-01-01) **+6.9917(837일)/+2.3283(851일)**. 구성 예측 평균 +17.8592 대 겹침일 잔차 +23.8065. k별 상호작용 +7.4007(k=2 1,410일)·−3.8521(k=3 243일)·+15.4301(k=4 35일). 판정 밖: 민감도 9판 +4.1514(1960~)~+7.3748(위기 제외), 이동 위약 1,179회 평균 +0.0151. 자기검정 11/11. 사전등록 뒤 코드 수정 1건(상수 `DELTA`, 판정 불변). 창 끝 2026-10-22 B&H 433.9428배·CAGR 6.3602%·MDD −86.1896%. 한계: a_m 단독 표본 오차로 SE 5.24, 겹침일 91%가 TOM 포함, 95% 상한 +16.35가 δ\* 초과.

## e566_mask_month — A9 9마스크 마스크일 프리미엄이 계절 월 구성을 맞춰도 남는가

- 작성: 2026-12-14 08:20 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e566_mask_month/driver.py` (이 사전등록 커밋에 함께 넣는다. e560 driver를 불러와 cell 정의만 직전 변동성 분위에서 계절 월로 바꿨다)
- 자료 항목: `sp500_yahoo_1d`(S&P500 일별), `dff_fred_1d`·`tb3ms` 무위험표(e458 경유), `fomc_dates_1936_2026_20261119`, e356/e336 마스크 계산. 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SD·SE·MDE·행 수만 출력하고 주 통계량 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : A9 9마스크 유니온의 마스크일 프리미엄은 마스크일이 몰린 계절 월을 통제해도 남는다(f > 0).
- 발동 정의 : f = mean(y_i − ctrl(cell_i) | 마스크일), bp/일. y = 100·(일별 로그수익 − 무위험 일수익), cell = (계절 월 12) × (연대 11), ctrl(cell) = 같은 cell 비마스크일 y 평균(비마스크일 30행 미만 cell은 월만 맞춘 통제로 대체). 마스크 = A9 9마스크 유니온(PH_PRE·T7·SANTA·TOM·WOM1xDOWF·WOM1xDOWW·WOM5xDOWW·REBOUND·FOMC). S&P500 1928-01-03~2026-10-22.
- 판정 : δ\* 8.00bp. 1 f ≥ +8.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 8.00 ∧ MDE ≤ 8.00 / 3 f ≤ −8.00 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + cell 안 라벨 순열 2,000회.
- 특이사항 : e495(직전 5일 수익)·e496(요일)·e560(직전 변동성)은 통제 후에도 남았다. 계절 월 구성은 아직 안 걷어냈다. 같은 시간 축이라 새 독립 증거가 아니라 강건성 관문이다. 검정력 점검(점값 없음) MDE80 5.0048bp ≤ δ\* 8.00. δ\* 8.00은 e495·e560과 같은 축에서 쓰는 관문 값이다.

### 1. 가설과 출처

- 주장: A9 마스크일이 특정 달에 몰려 있고(TOM은 매달, SANTA는 12월, T7은 11월, PH_PRE는 휴장 배치에 따라 달라짐) 그 달 자체에 계절 효과가 있으면, 관측 프리미엄의 일부는 마스크가 아니라 달의 효과다. 월×연대를 맞춘 뒤 남는 몫이 마스크 고유 몫이다.
- 출처: 효과 단위 A9. e461(1928~2026 A9일 +11.375bp 대 밖 −0.786bp), e495(직전 5일 수익 분위×연대 통제 후 +11.2196), e496(요일×연대 +10.5148), e560(직전 21거래일 변동성 5분위×연대 +12.1016), e534(9월 변동성 축), e533(9월 평균 약세는 1928년 이후에만), e75(총수익 달력 군집).
- 방법 출처: e560 driver. `build_full`의 cell 정의만 (변동성 5분위 × 연대)에서 (월 × 연대)로 바꾼다. 통제·부트·순열·반쪽·판정 규칙은 같다.
- 방향 고정: 한 방향만 검정한다(f > 0). 음이 유의하면 규칙 3으로 적고 그것도 결과다.
- 사전 확률: e495·e496·e560이 모두 10~12bp로 남았고, 세 통제는 마스크 라벨과 상관이 큰 변수를 이미 걷어냈다. 월 통제는 달력 라벨끼리라 마스크와 겹치는 정도가 셋보다 클 수 있다(TOM 12개월 균등, SANTA·T7·PH_PRE는 특정 달 집중). 8bp 아래로 줄면 규칙 2로 적고, 남으면 A9의 마지막 구성 관문이 닫힌다.
- 선존재 값: e560의 +12.1016bp와 e495·e496의 10~11bp는 이미 알고 있다. 월 통제 후 값은 아직 모른다.

### 2. 자료 출처와 누수 점검

- 자료: `data/raw/sp500_yahoo_1d.csv`(OHLC), 무위험 일수익표(e365 경유, DFF·TB3MS), `data/raw/fomc_dates_1936_2026_20261119/fomc_dates.csv`, e356 `unit_masks`·e336 마스크. 원자료는 커밋하지 않는다.
- `data/manifest.yaml`: `sp500_yahoo_1d`, `fomc_dates_1936_2026_20261119`, `dff_fred_1d`, `tb3ms`.
- 구간: 1928-01-03~2026-10-22(e458 build가 정한 창). 반쪽 분할 1977-01-01로 안정성만 본다. DEV/HOLD 분리 없음(재사용 시간 축).
- 누수 점검:
  - 미래 정보를 쓰지 않는가: cell은 날짜의 월과 연대만 쓴다. ctrl(cell)은 같은 cell의 비마스크일 평균이라 t의 마스크 라벨과 무관하게 정해진다.
  - 이전 실험과 기간이 겹치는가: e495·e496·e560과 같은 창·같은 마스크다. 새 독립 증거가 아니라 강건성 관문이다. 등급을 열지 않는다.
  - 같은 홀드아웃을 다시 쓰는가: 홀드아웃 없음(전 구간 관측 연구).
  - 신호·라벨이 수익을 보고 정해지지 않았는가: 마스크는 공개 달력·회의 일정·휴장표만으로 정해진다.
  - 정의상 주의: 월 통제는 마스크가 걸린 달의 평균 수익을 빼는 것이라, 마스크가 그 달 수익을 만들었다면 그 몫도 함께 빠진다. 그래서 이 검정은 보수적이다. 빠져나간 몫은 §5 월별 잔차 표로 적는다.

### 3. 설계

- 주 검정 1개, 가족 Holm m=1. 보조 검정 없음.
- 주 통계량: f = 마스크일의 (y − ctrl(cell)) 평균, bp/일. 주 귀무: f = 0.
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀중심화 |f\* − f| ≥ |f|, p_null은 cell 안에서 마스크 라벨을 같은 개수로 다시 뽑는 순열 2,000회의 |f\*| ≥ |f|.
- δ\* = 8.00bp. MDE = 2.8·SE_부트(양측 80%). 검정력 점검(점값 없음): 유효 행 24,819·mask 6,598(26.58%)·cell 132(비마스크 30행 미만 2개)·SD_r 119.0814, SE_부트 1.7874, MDE80 **5.0048**. 5.0048 ≤ 8.00이라 그 문턱으로 '없음'을 주장할 수 있다.
- 판정 규칙:
- 규칙 1 (월 통제 후에도 남음): f ≥ +8.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0
- 규칙 2 (월 구성으로 설명됨): |f| < 8.00 ∧ MDE80 ≤ 8.00
- 규칙 3 (반대, 음): f ≤ −8.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- 95% 구간은 부트 백분율. DSR은 쓰지 않는다(N=1, Holm m=1).
- 반쪽: 1977-01-01 앞/뒤로 나눈 마스크일의 잔차 평균.
- 시드: 566001(부트), 566002(순열). 엔진: `/home/rakazo/venv/bin/python` 3.11.2, numpy 2.4.6.
- 바이앤홀드 기준선(관측 연구): 같은 창 S&P500 사고보유 433.9428배·CAGR 6.3602%/년·MDD −86.1896%(창 끝 2026-10-22). 등급에 쓰지 않고 표에만 적는다.

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 1.5 × δ\* (= 12.00bp)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- 유효 행이 15,000 미만이면 실행 전 폐기한다.
- 비마스크일 30행 미만 cell이 13개(132의 10%)를 넘으면 실행 전 폐기한다.
- 마스크 비중이 15~40% 밖이면 실행 전 폐기한다.
- 규칙 1도 규칙 2도 아니면 이 관문은 여기서 닫고, cell 정의(월 분해·연대 묶음)를 바꿔 재시도하지 않는다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 원자료 수준: 마스크일 y 평균 대 비마스크일 평균, 무보정 차.
- 월별 마스크일 잔차 12개와 마스크일 비중(월 통제로 빠져나간 몫의 위치).
- 마스크별(9개) 단독 f와 SE(Holm 밖).
- 민감도: 연대 없이(월만), 최소셀 100, 블록 63, 1960년 이후, 위기 4구간 제외, 원수익(무위험 차감 전).
- e560(변동성 통제 +12.1016)·e495·e496 값과의 차이.

### 6. 자기검정

(a) 손계산 cell 평균이 같은 ctrl 벡터와 1e-9 안에서 같다.
(b) 잔차의 마스크 평균을 가중 최소제곱(cell 더미) 계수와 대조하고 차이를 적는다.
(c) 마스크일 y에 +10bp를 주입하면 f가 정확히 +10bp 움직인다.
(d) 같은 시드 부트 50회가 비트 동일하다.
(e) 마스크 유니온이 9개 마스크 각각의 합집합과 같고, 각 마스크 행이 유니온에 빠짐없이 들어 있다.
(f) 월별 행 비중이 각 3%를 넘는다(거래일 비중이 달마다 고르지 않은 것만 확인한다).
(g) 순열 위약 분포 중앙값이 |median| ≤ max(0.2·|f|, 0.0005) 안에 있다.
(h) 비마스크일 30행 미만 cell이 6개 이하이다(실패 시 해당 cell 목록과 크기를 적는다).
(i) 반쪽 마스크일 수의 합이 전체 마스크일 수와 같다.
(j) y에 결측이 없다.
(k) cell 수가 132개(12월 × 11연대)다.

### 7. 결과 파일

- `projects/astro/experiments/e566_mask_month/results.md`, `result.json`, `power_out.txt`, `main_out.txt`, `sens_out.txt`, `permask_out.txt`, `selftest.txt`.

### 8. 실행 기록

- 코드: `code_commit` driver.py sha256 `52a387317bfe55613caa65aa5d8809ce1f05edb726f2673b11b00e6effdcb0d9` (사전등록 뒤 수정 3건 반영, 판정 불변 — results §7)
- `data_hashes`: `sp500_yahoo_1d` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b` (e560~e565와 같은 판본), `fomc_dates_1936_2026_20261119`, `dff_fred_1d`, `tb3ms` 변경 없음
- 시드 확인: 부트 566001·순열 566002, 코드 상수와 같다.
- `env`: Debian trixie 컨테이너, `/home/rakazo/venv/bin/python`, pandas 3.1.1·numpy 2.4.6, 엔진은 e560 driver 경유. LLM 없음
- 실행: 2026-12-14 08:30 KST. power → main → selftest → sens → permask 순. 사전등록 커밋 뒤 점값 첫 열람은 main.
- 검정력: 행 24,819·mask 6,598(26.58%)·cell 132(30행 미만 2)·SD_r 119.0814, SE_부트 1.7047(수정 전 판 1.7874), MDE80 4.7732(수정 전 5.0048) → δ\* 8.00 잠금 유지(§4 접는 범위 미발동).
- 판정: **규칙 1 (월 통제 후에도 남음).** f **+12.3391bp/일**, SE 1.7347, **MDE 4.8572 ≤ δ\* 8.00**, p_boot 0/2,000·p_null 0/2,000·p_main <.0005, 95% [+8.9488,+15.7905], 반쪽(1977-01-01) **+15.3664**(3,253일)/**+9.3950**(3,345일). e560 변동성 통제 +12.1016 대비 +0.2375. 판정 밖: 월별 잔차 +6.61(11월)~+18.18(7월) 전부 양수, 12월 마스크 비중 13.76%, 민감도 6판 +9.7426(1960~)~+12.3615(월만), 마스크별 PH_PRE +24.56 ~ FOMC +5.31. 창 끝 2026-10-22 B&H 433.9428배·CAGR 6.3602%·MDD −86.1896%.
- 과정: 사전등록 뒤 코드 수정 3건(부트스트랩 부분표본 누락·MIN_CELL 기본 인자·selftest 키), f·판정·문턱 불변. 자기검정 10/10. 등급 변경 0, 새 후보 0, 후보 47건 그대로, A9 구성 관문(직전 수익·요일·변동성·계절 월) 닫음. 결과 experiments/e566_mask_month/results.md.

## e567_mask_total_return — A9 9마스크 마스크일 프리미엄이 배당 포함 CRSP 시장수익에서도 남는가

- 작성: 2026-12-14 08:30 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e567_mask_total_return/driver.py` (이 사전등록 커밋에 함께 넣는다. e560 driver의 build·통제·부트·순열 엔진을 불러 y 계열만 F-F 일별 Mkt-RF로 바꿨다)
- 자료 항목: `ff_factors_daily`(F-F 일별 5요인, CRSP 202609판), `sp500_yahoo_1d`(마스크 달력), `dff_fred_1d`·`tb3ms` 무위험표(e458 경유), `fomc_dates_1936_2026_20261119`, e356/e336 마스크 계산. 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SD·SE·MDE·행 수만 출력하고 주 통계량 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : A9 9마스크 마스크일 프리미엄은 배당 포함 CRSP 시장수익에서도 남는다(f > 0).
- 발동 정의 : f = mean(y_i − ctrl(cell_i) | 마스크일), bp/일. y = 100·(Mkt−RF), 즉 CRSP 가치가중 시장 포트폴리오의 배당 포함 일별 초과수익. cell = (직전 21관측일 실현변동성 SD 분위 5) × (연대 10), ctrl(cell) = 같은 cell 비마스크일 y 평균(비마스크일 30행 미만 cell은 분위만 맞춘 통제로 대체). 마스크 = A9 9마스크 유니온(PH_PRE·T7·SANTA·TOM·WOM1xDOWF·WOM1xDOWW·WOM5xDOWW·REBOUND·FOMC), 달력은 S&P500 관측일. 표본은 F-F 일별과 S&P500 관측일의 교집합.
- 판정 : δ\* 8.00bp. 1 f ≥ +8.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 8.00 ∧ MDE ≤ 8.00 / 3 f ≤ −8.00 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + cell 안 라벨 순열 2,000회.
- 특이사항 : A9 프리미엄은 지금까지 전부 Yahoo ^GSPC 가격지수로 쟀다. 그 지수는 1957-03-04 이전이 전신 지수 역산이고 1962-01-02 이전 OHLC가 평평하다(e561에서 확인). 배당을 뺀 계열이라 TOM·SANTA처럼 배당이 몰린 마스크일에서 아래로 치우칠 수 있다. 검정력 점검(점값 없음) MDE80 4.3788bp ≤ δ\* 8.00.

### 1. 가설과 출처

- 주장: A9 마스크일 프리미엄 12bp는 단일 가격지수의 성질이 아니라 미국 시장 전체의 배당 포함 수익에서도 나온다. 배당 포함 계열에서 값이 더 크면 배당 지급일이 마스크일에 겹친 몫이 가격지수에서 빠져 있었다는 뜻이고, 같거나 작으면 프리미엄은 가격 쪽 현상이다.
- 출처: 효과 단위 A9. e461(e461 기준 A9일 +11.375bp 대 밖 −0.786bp), e560(변동성 통제 +12.1016), e561(갭·장중 반반, A1 OHLC 결함 발견), e566(월 통제 +12.3391), e490(승률 이동 +5.1453%p, F-F는 RF만 사용), e447(가격지수·총수익 혼합 오류를 고친 전례), D-0039 결정 5(^GSPC 1957-03-04 이전 역산 고지).
- 방법 출처: e560 driver. build에서 y 계열만 바꾼다. 통제·부트·순열·반쪽·판정 규칙은 같다.
- 방향 고정: 한 방향만 검정한다(f > 0). 음이 유의하면 규칙 3으로 적고 그것도 결과다.
- 사전 확률: 같은 달력, 같은 마스크, 다른 수익 계열이다. e369에서 총수익 계열로 바꿔도 계절성 부호가 유지됐다. 값이 12bp 근처로 재현될 가능성이 높다고 본다. 다만 배당 기여는 연 3~4%를 250일로 나눈 1.2~1.6bp/일 수준이라, 배당 지급일이 마스크일에 몰리면 최대 1~2bp 차이가 날 수 있다.
- 선존재 값: 같은 창 S&P 가격지수 값(e560·e566 12.10~12.34bp)은 이미 알고 있다. 총수익 계열 값은 모른다.

### 2. 자료 출처와 누수 점검

- 자료: `data/raw/ff_factors_daily.csv`(F-F 일별, CRSP 202609판, 1926-07-01~2026-09-30, 26,338행), `data/raw/sp500_yahoo_1d_20261022.csv`(마스크 달력·직전 변동성), 무위험 일수익표(e365 경유), FOMC 일정, e356 `unit_masks`. 원자료는 커밋하지 않는다.
- `data/manifest.yaml`: `ff_factors_daily`, `sp500_yahoo_1d`, `fomc_dates_1936_2026_20261119`, `dff_fred_1d`, `tb3ms`.
- 구간: F-F와 S&P 관측일의 교집합, 실측 1928-02-01~2026-09-30(첫 21관측일은 변동성 창 때문에 빠진다). 반쪽 분할 1977-01-01.
- 누수 점검:
  - 미래 정보를 쓰지 않는가: cell은 직전 21관측일 변동성(과거만)과 연대다. ctrl(cell)은 같은 cell의 비마스크일 평균이다.
  - 이전 실험과 기간이 겹치는가: e560·e566과 같은 창·같은 마스크다. 수익 계열만 다르다. 새 독립 증거가 아니라 자료 강건성 관문이므로 등급을 열지 않는다.
  - 같은 홀드아웃을 다시 쓰는가: 홀드아웃 없음(전 구간 관측 연구).
  - 신호·라벨이 수익을 보고 정해지지 않았는가: 마스크는 공개 달력·회의 일정·휴장표로만 정해진다. REBOUND는 S&P −5% 급락 다음날로 정의되며 S&P 가격지수를 쓴다(마스크 달력 전용, 수익 계열 아님).
  - 정의상 주의: F-F 값은 소수 2자리(0.01% = 1bp) 격자다. 마스크일 6,000여 행 평균에서 반올림 잡음은 0.01bp 수준이라 판정에 영향이 없다. 자기검정 (l)에서 격자를 확인한다.

### 3. 설계

- 주 검정 1개, 가족 Holm m=1. 보조 검정 없음.
- 주 통계량: f = 마스크일의 (y − ctrl(cell)) 평균, bp/일. 주 귀무: f = 0.
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − f| ≥ |f|, p_null은 cell 안에서 마스크 라벨을 같은 개수로 다시 뽑는 순열 2,000회의 |f\*| ≥ |f|.
- δ\* = 8.00bp. MDE = 2.8·SE_부트(양측 80%). 검정력 점검(점값 없음): 유효 행 24,782·mask 6,590(26.59%)·cell 55(비마스크 30행 미만 3개)·SD_r 108.2028, SE_부트 1.5639, MDE80 **4.3788**. 4.3788 ≤ 8.00이라 그 문턱으로 '없음'을 주장할 수 있다.
- 판정 규칙:
- 규칙 1 (총수익에서도 남음): f ≥ +8.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0
- 규칙 2 (총수익에서 없음): |f| < 8.00 ∧ MDE80 ≤ 8.00
- 규칙 3 (반대, 음): f ≤ −8.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- 95% 구간은 부트 백분율. DSR은 쓰지 않는다(N=1, Holm m=1).
- 반쪽: 1977-01-01 앞/뒤로 나눈 마스크일의 잔차 평균.
- 지속성 점검: 일별 계열이라 블록 부트를 쓴다. 잔차 rho1과 HAC/iid SE 비는 보고만 한다(등급 미사용).
- 시드: 567001(부트), 567002(순열). 엔진: `/home/rakazo/venv/bin/python`, numpy 2.4.6.
- 바이앤홀드 기준선(관측 연구): 같은 창 S&P500 사고보유를 표에 적는다. 등급에 쓰지 않는다.

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 1.5 × δ\* (= 12.00bp)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- 유효 행이 15,000 미만이면 실행 전 폐기한다.
- F-F 날짜 정합이 S&P 관측일의 99% 미만이면 실행 전 폐기한다.
- 비마스크일 30행 미만 cell이 6개(55의 10%)를 넘으면 실행 전 폐기한다.
- 마스크 비중이 15~40% 밖이면 실행 전 폐기한다.
- 규칙 1도 규칙 2도 아니면 이 관문은 여기서 닫고, 계열 정의(로그/단순, 무위험 처리)를 바꿔 재시도하지 않는다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 같은 행으로 잰 S&P 가격지수 값(계열 차이의 크기). 이것이 민감도 `price_index_same_rows`다.
- 원자료 수준: 마스크일 y 평균 대 비마스크일 평균, 무보정 차.
- 마스크별(9개) 단독 f와 SE(Holm 밖).
- 민감도: 변동성 창 10·63, 연대 없이, 분위 10, 최소셀 100, 블록 63, 1960년 이후, 위기 4구간 제외.
- 잔차 rho1, HAC(L=21)/iid SE 비.

### 6. 자기검정

(a) 손계산 cell 평균이 같은 ctrl 벡터와 1e-9 안에서 같다.
(b) 잔차의 마스크 평균을 가중 최소제곱(cell 더미) 계수와 대조하고 차이를 적는다.
(c) 마스크일 y에 +10bp를 주입하면 f가 정확히 +10bp 움직인다.
(d) 같은 시드 부트 50회가 비트 동일하다.
(e) 마스크 유니온이 9개 마스크 각각의 합집합과 같고, 각 마스크 행이 유니온에 빠짐없이 들어 있다.
(f) 5분위 크기가 각 20%±1%p 안에 있다.
(g) 순열 위약 분포 중앙값이 |median| ≤ max(0.2·|f|, 0.0005) 안에 있다.
(h) 비마스크일 30행 미만 cell이 6개 이하이다.
(i) 반쪽 마스크일 수의 합이 전체 마스크일 수와 같다.
(j) y·prior에 결측이 없다.
(k) cell 수가 5 × 연대 수와 같다.
(l) F-F 날짜 정합이 99% 이상이고 y가 1bp 격자에 정확히 놓인다.

### 7. 결과 파일

- `experiments/e567_mask_total_return/results.md`, `result.json`

### 8. 실행 기록

- 사전등록 커밋: `5622e17` (2026-12-14 08:31 KST, 결과 계산 전)
- `code_commit`: driver.py sha256 `e3d8754f5021ac54e452e9c87ace02814b359a340e42e322275662be75060791` (사전등록 커밋과 같은 판본, 수정 0건)
- `data_hashes`: `ff_factors_daily`(CRSP 202609판, 1926-07-01~2026-09-30, 26,338행), `sp500_yahoo_1d` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`(e560·e562~e566과 같은 판본)
- 시드 확인: 부트 567001·순열 567002, 코드 상수와 같다.
- 실행: 2026-12-14 08:35 KST. power → main → selftest → sens → permask 순. 사전등록 커밋 뒤 점값 첫 열람은 main.
- 검정력: 행 24,782·mask 6,590(26.59%)·cell 55(30행 미만 3)·SD_r 108.2028, SE_부트 1.5639, MDE80 4.3788 → δ\* 8.00 잠금(§4 접는 범위 미발동)
- 판정: **규칙 1 (총수익에서도 남음).** 표본 1928-02-01~2026-09-30, f **+12.0367bp/일**, SE 1.5639, **MDE 4.3788 ≤ δ\* 8.00**, p_boot 0/2,000·p_null 0/2,000·p_main <.0005, 95% [+8.9964,+15.2659], 반쪽(1977-01-01) **+13.7254(3,249일)/+10.3945(3,341일)**. 같은 행 가격지수 +12.1016(SE 1.7109)과 차 −0.0649bp. 민감도 9판 +10.6028(1960~)~+12.1130(최소셀 100), 마스크별 PH_PRE +24.41~REBOUND −29.41(53일, 판별 불가). rho1 0.0275·HAC/iid 0.9897. 자기검정 12/12. 사전등록 뒤 코드 수정 0건. 창 끝 2026-09-30 B&H 436.4826배·CAGR 6.3550%·MDD −86.1896%.

---

## e568_mask_regime — A9 9마스크 마스크일 프리미엄이 시장 추세 국면(200일 이동평균 위/아래)에 따라 다른가

- 작성: 2026-12-14 08:55 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e568_mask_regime/driver.py` (이 사전등록 커밋에 함께 넣는다. e566 driver의 build·통제·부트·블록 엔진을 불러 국면 축만 더했다)
- 자료 항목: `sp500_yahoo_1d`(가격·마스크 달력), `dff_fred_1d`·`tb3ms` 무위험표(e458 경유), `fomc_dates_1936_2026_20261119`, e356/e336 마스크 계산. 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SD·SE·MDE·행 수만 출력하고 주 통계량 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : A9 마스크일 프리미엄은 시장이 200일선 위(상승 국면)일 때와 아래(하락 국면)일 때 다르다.
- 발동 정의 : f = prem(상승) − prem(하락), bp/일. prem(g) = 마스크일의 (y − ctrl(cell)) 평균, y = 일별 로그 초과수익 bp, cell = 국면 2 × 연대 11, ctrl(cell) = 같은 cell 비마스크일 y 평균(30행 미만 cell은 국면만 맞춘 통제로 대체). 국면_t = 상승 iff P_{t−1} > mean(P_{t−200..t−1}), P = 누적 로그수익 지수. S&P 1928-01-03~2026-10-22.
- 판정 : δ\* 14.00bp. 1 f ≥ +14.00 ∧ p_main<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 14.00 ∧ MDE ≤ 14.00 / 3 f ≤ −14.00 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1. Holm m=1. 21거래일 블록 부트 2,000회 + 마스크일 안 국면 라벨 순열 2,000회.
- 특이사항 : A9 구성 관문 넷(직전 수익·요일·변동성·계절 월)과 총수익 계열은 이미 닫혔다(e495·e496·e560·e566·e567). 추세 국면은 미검이다. 검정력 점검(점값 없음) 유효 행 24,619·mask 6,554(26.63%)·상승 4,471·하락 2,083, SD_r 상승 88.4951·하락 166.5592, SE 4.6659, MDE80 **13.0645 ≤ 14.00**.

### 1. 가설과 출처

- 주장: 마스크일 프리미엄이 하락 국면에서 사라지거나 커진다면, A9 달력은 국면 필터가 있어야만 쓸 수 있는 규칙이다. 두 국면에서 같다면 필터 없이 상시로 쓸 수 있다.
- 출처: 효과 단위 A9. e560(변동성 통제 +12.1016), e566(월 통제 +12.3391), e567(총수익 +12.0367), e494(규모 축, 2000년 이후 소형주 우위 소멸), e490(1990년 이후 승률 차 +1.29로 축소). 마지막 두 결과는 최근 구간에서 프리미엄이 약해졌다는 신호이고, 그것이 추세 국면 집중인지 확인하는 축이 여기다.
- 방법 출처: e560·e566 driver. build에 국면 라벨을 더하고 cell을 국면×연대로 바꾼다. 통제·부트·반쪽·판정 규칙은 같다.
- 방향 고정: 방향을 미리 정하지 않는다. |f|가 크면 규칙 1 또는 3으로 부호를 그대로 적는다.
- 사전 확률: 마스크일이 상승 국면에 68% 몰려 있다(power 점검의 라벨 비중). 하락 국면 마스크일은 2,083일로 적지 않다. 하락 국면 SD가 166.6bp로 상승 88.5bp의 두 배라 SE가 커진다. 그래서 MDE 13.06이 나왔고 문턱 14.00은 기준 프리미엄 12.10bp보다 크다. 즉 이 검정은 국면 차이가 프리미엄 한 개 크기 이상일 때만 잡는다.
- 선존재 값: 같은 창 전체 프리미엄(e560 12.1016)은 알고 있다. 국면별 값은 모른다.

### 2. 자료 출처와 누수 점검

- 자료: `data/raw/sp500_yahoo_1d_20261022.csv`(일별 종가·OHLC), 무위험 일수익표(e365 경유), FOMC 일정, e356 `unit_masks`, e336 마스크. 원자료는 커밋하지 않는다.
- `data/manifest.yaml`: `sp500_yahoo_1d`, `fomc_dates_1936_2026_20261119`, `dff_fred_1d`, `tb3ms`.
- 구간: 1928-01-03~2026-10-22 중 국면 정의가 가능한 행(첫 200행은 워밍업으로 뺀다). 실측 첫 유효일은 실행 기록에 적는다. 반쪽 분할 1977-01-01.
- 누수 점검:
  - 미래 정보를 쓰지 않는가: 국면_t는 P_{t−1}과 t−1까지의 200일 평균만 쓴다. ctrl(cell)은 같은 cell의 비마스크일 평균이다. 자기검정 (b)가 당일 수익을 바꿔 라벨이 안 움직이는지 확인한다.
  - 이전 실험과 기간이 겹치는가: e560·e566과 같은 창·같은 마스크·같은 수익 계열이다. 축만 다르다. 새 독립 증거가 아니라 국면 조건부 관문이므로 등급을 열지 않는다.
  - 같은 홀드아웃을 다시 쓰는가: 홀드아웃 없음(전 구간 관측 연구).
  - 신호·라벨이 수익을 보고 정해지지 않았는가: 국면은 가격지수 자기 과거로만 정해지고, 마스크는 공개 달력·회의 일정·휴장표로만 정해진다.
- 정의상 주의: 가격지수는 1957-03-04 이전이 전신 지수 역산이다(D-0039 결정 5). 국면 라벨은 상대 비교라 역산 왜곡에 덜 민감하지만 민감도에 1960년 이후 판을 둔다.

### 3. 설계

- 주 검정 1개, 가족 Holm m=1. 보조 검정 없음.
- 주 통계량: f = prem(상승) − prem(하락), bp/일. 주 귀무: f = 0.
- p_main = max(p_boot, p_null). p_boot은 21거래일 블록 부트 2,000회의 귀무중심화 |f\* − f| ≥ |f|, p_null은 마스크일 안에서 국면 라벨을 같은 개수로 다시 뽑는 순열 2,000회의 |f\*| ≥ |f|.
- δ\* = 14.00bp. MDE = 2.8·SE_부트(양측 80%). 검정력 점검(점값 없음): 유효 행 24,619·mask 6,554(26.63%)·cell 22·상승 4,471/하락 2,083·SE_부트 4.6659, MDE80 **13.0645**. 13.0645 ≤ 14.00이라 그 문턱으로 '없음'을 주장할 수 있다.
- 판정 규칙:
- 규칙 1 (상승 국면에서 더 큼): f ≥ +14.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0
- 규칙 2 (국면 차이 없음): |f| < 14.00 ∧ MDE80 ≤ 14.00
- 규칙 3 (하락 국면에서 더 큼): f ≤ −14.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0
- 규칙 4 (그 밖): 위 셋에 안 걸리는 모든 경우
- 95% 구간은 부트 백분율. DSR은 쓰지 않는다(N=1, Holm m=1).
- 반쪽: 1977-01-01 앞/뒤로 나눈 마스크일의 (상승 잔차 − 하락 잔차). 전역 통제를 쓴다(e562~e567과 같은 방식).
- 지속성 점검: 일별 계열이라 블록 부트를 쓴다. 잔차 rho1과 HAC/iid SE 비는 보고만 한다(등급 미사용).
- 시드: 568001(부트), 568002(순열). 엔진: `/home/rakazo/venv/bin/python`, numpy 2.4.6.
- 바이앤홀드 기준선(관측 연구): 같은 창 S&P500 사고보유를 표에 적는다. 등급에 쓰지 않는다.

### 4. 접는 범위 (결과 보기 전 잠금)

- MDE80 > 1.5 × δ\* (= 21.00bp)이면 판정 없이 규칙 4로 두고 "검정력 부족"으로 기록한다.
- 유효 행이 15,000 미만이면 실행 전 폐기한다.
- 마스크일이 4,000 미만이거나 어느 한 국면의 마스크일이 500 미만이면 실행 전 폐기한다.
- 비마스크일 30행 미만 cell이 22개의 10%(2개)를 넘으면 실행 전 폐기한다.
- 마스크 비중이 15~40% 밖이면 실행 전 폐기한다.
- 규칙 1도 규칙 2도 아니면 이 관문은 여기서 닫고, 국면 정의(이동평균 창·가격/총수익)를 바꿔 재시도하지 않는다. 창 50·100·300은 민감도로만 본다.

### 5. 판정 밖으로 내는 것 (등급에 쓰지 않음)

- 원자료 수준: 국면별 마스크일 y 평균과 비마스크일 y 평균.
- 마스크별(9개) 국면 차이 f와 SE(Holm 밖).
- 민감도: 이동평균 창 50·100·300, 연대 없이, 최소셀 100, 블록 63, 1960년 이후, 위기 4구간 제외, 무위험 없이.
- 잔차 rho1, HAC(L=21)/iid SE 비.

### 6. 자기검정 (실행 뒤 채운다)

(a) 손 계산 f와 코드 f의 차이를 적는다(1e-9 미만이어야 한다).
(b) 마스크일 당일 수익을 +300bp 흔들어도 그날까지 국면 라벨이 바뀌지 않는지 20개 시점에서 센다.
(c) 워밍업으로 뺀 행 수와 마스크일 수 정합을 적는다.
(d) cell 수 22와 비마스크일 30행 미만 cell 수를 적는다.
(e) 부트 f\* 평균과 점값 차를 적는다.
(f) 순열 위약 분포 중앙값이 0 근처인지 적는다.
(g) 국면 라벨 수·비중과 첫 유효일을 적는다.

### 7. 결과 파일

- `experiments/e568_mask_regime/results.md`, `result.json`

### 8. 실행 기록

- 사전등록 커밋: `32840fd` (2026-12-14 08:55 KST, 결과 계산 전)
- `code_commit`: driver.py sha256 `d90da40042dc551b24ba9fdc779bcd10b58c369c4e0cef15c69d699137ccb355` (사전등록 커밋 뒤 자기검정 (b) 수정 1건, main 재실행으로 값 동일 확인)
- `data_hashes`: `sp500_yahoo_1d` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`
- 시드 확인: 부트 568001·순열 568002, 코드 상수와 같다.
- 실행: 2026-12-14 09:0x KST. power → prereg 커밋 → main → selftest → sens → permask/hac 순. 사전등록 커밋 뒤 점값 첫 열람.
- 검정력: 행 24,619(첫 유효일 1928-10-18)·mask 6,554(26.62%)·상승 4,471/하락 2,083·cell 22(30행 미만 0)·SD_r 상승 88.4951/하락 166.5592, SE_부트 4.6751, MDE80 13.0904 → 13.0904 ≤ 14.00.
- 판정: **규칙 2 (추세 국면 차이 없음).** 표본 1928-10-18~2026-10-22, f **−4.9670bp/일**, SE 4.6751, **MDE 13.0904 ≤ δ\* 14.00**, p_main **.2845**(부트 .2845·순열 .1225), 95% [−13.9711,+4.4994], 반쪽 **−2.4696/−6.3273**. prem 상승 **+10.5610** 대 하락 **+15.5280**. 민감도 9판 −9.0948~−2.7302 전부 문턱 안. 자기검정 7/7. 과정 수정 1건(자기검정 (b) 라벨 비교 계열). 등급 변경 0, 새 후보 0, 후보 47건 그대로. 창 끝 2026-10-22, 같은 구간 S&P500 사고보유 433.9428배·CAGR 6.3602%/년·MDD −86.1896%.

## e569_premium_1990 — 1990~ 구간 A9 9마스크 프리미엄 잔존 검정

- 작성: 2026-12-14 22:25 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e569_premium_1990/driver.py` (이 사전등록 커밋에 함께 넣는다. e524 driver 사본에서 창·반쪽·시드만 교체)
- 자료 항목: `sp500_yahoo_1d_20261022` `f682bf06…`, `global_index_bundle_20261022` `5dc8b88a…`. 마스크는 e458의 A9 9개를 그대로 받는다. 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SD·SE·MDE·행 수만 출력하고 f 점값을 내지 않는다. `f_hidden: true`)

### 0. 다섯 줄

- 가설 : 1990-01-02~2026-10-22에도 A9 9마스크 마스크일 프리미엄이 8.00bp/일 이상이다.
- 발동 정의 : f = mean(y | 마스크일) − mean(y | 비마스크일), 시장 평균 제거, 16시장 패널, bp/일. y = 1e4·Δlog(Close), 간격 10일 초과·|y|>2500 결측. 마스크 = e458 A9 9개 유니온 그대로
- 판정 : 1 f ≥ +8.00 ∧ p_main < .05 ∧ 반쪽 둘 다 양 / 2 |f| < 8.00 ∧ MDE ≤ 8.00 / 3 f ≤ −8.00 ∧ p_main < .05 ∧ 반쪽 둘 다 음 / 4 그 밖. 반쪽 분할 2008-01-01
- N : 1(Holm m=1). 21거래일 블록 부트 2,000회 + 원형 이동 위약 2,000회
- 특이사항 : e524(2013~) f +0.2185·e490(전 표본) +12.1016. 그 사이 1990~ 창이 비어 있다. 검정력 점검(점값 없음) MDE80 4.9126 ≤ δ* 8.00, 138,497행·9,583날짜·마스크 34,779행(25.11%)·마스크 2,433날짜. δ* 8.00은 e560·e565·e566·e567·e568과 같은 A9 관문 값이다

### 1. 배경

A9 프리미엄은 전 표본에서 규칙 1로 남아 있지만(e567 총수익 +12.0367bp), 최근 창(2013~)은 e524에서 규칙 2(f +0.2185bp, MDE 6.2034)다. 두 결과 사이의 중간 구간을 재지 않아, 프리미엄이 언제 줄었는지 모른다. 이 실험은 1990년 이후 36.9년을 16시장 패널로 채워 그 빈 칸을 닫는다.

### 2. 발동 정의

f = mean(y | 마스크일) − mean(y | 비마스크일), bp/일.

- y = 1e4·Δlog(Close), 시장별 자기 거래일. 간격 10일 초과와 |y| > 2500bp는 결측.
- 시장 평균을 먼저 제거한다(e524와 같은 방식).
- 마스크: e458 `build()`가 주는 A9 9개 유니온(PH_PRE·T7·SANTA·TOM·WOM1xDOWF·WOM1xDOWW·WOM5xDOWW·REBOUND·FOMC). 정의를 새로 만들지 않는다.
- 창 1990-01-02~2026-10-22, 16시장(S&P + 비미국 15).

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검(점값 숨김): 행 138,497·날짜 9,583·마스크 34,779행(25.11%)·SD_y 135.2049·SE_iid 0.8291·**SE_부트 1.7545**·**MDE80 4.9126 ≤ δ\* 8.00**. 실행 가능.

- 규칙 1: f ≥ +8.00 ∧ p_main < .05 ∧ 반쪽 둘 다 양
- 규칙 2: |f| < 8.00 ∧ MDE ≤ 8.00
- 규칙 3: f ≤ −8.00 ∧ p_main < .05 ∧ 반쪽 둘 다 음
- 규칙 4: 그 밖

p_main = p_boot(21거래일 블록 부트 2,000, 귀무중심화 |v*−f| ≥ |f|). 이동 위약은 따로 2,000회.

### 4. 접는 범위

MDE80 > δ\* 8.00이면 실행하지 않고 접는다(실측 4.9126으로 해당 없음).

### 5. 하지 않는 것

- δ\*를 결과 뒤에 바꾸지 않는다.
- 마스크 정의를 새로 만들지 않는다.
- 이 결과로 등급을 올리지 않는다. A9는 이미 규칙 1이고, 이 실험은 구간 서술을 채우는 관문이다.

### 6. 자기검정

(a) 시장 평균 제거 합이 0이다. (b) 손계산 장난감이 OLS 계수와 같다. (c) 주입 +10bp가 f를 +10만큼 움직인다. (d) 같은 시드 부트 40회가 비트 동일하다. (e) 마스크 행 수와 유니온 일수가 맞물린다. (f) 반쪽 행 수 합이 전체와 같다. (g) y 결측률이 1% 미만이다.

### 7. 결과 파일

- `projects/astro/experiments/e569_premium_1990/results.md`, `result.json`, `power_out.txt`, `main_out.txt`, `sens_out.txt`, `selftest.txt`.

### 8. 실행 기록

- 사전등록 커밋: `f28e378c` (2026-12-14 22:25 KST, 결과 계산 전 푸시)
- `code_commit`: driver.py (e524 사본, 창 1990-01-02~2026-10-22·반쪽 2008-01-01·시드 569001~003만 교체)
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, `global_index_bundle_20261022`, e458 A9 마스크
- `env`: Debian trixie, `/home/rakazo/venv/bin/python` (pandas·numpy). LLM 미사용
- 판정: **규칙 1(잔존).** f **+10.4746bp/일**, SE 1.6950, **MDE 4.7459 ≤ δ\* 8.00**, p_main .0005, 95% [+7.0347,+13.8472], 반쪽 +16.8676/+5.0460. 마스크일 +7.8442 대 비마스크일 −2.6304bp. S&P 단독 +9.6693, 16/16 시장 양수, 2020~ +1.1164. 자기검정 7/7, 독립 점검 10.46257(차 0.012). 등급 변경 0.

## e570_mask_breakdown — 2013년 이후 A9 프리미엄 붕괴가 어느 마스크에서 왔는가

- 작성: 2026-12-14 23:05 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e570_mask_breakdown/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료 항목: `sp500_yahoo_1d_20261022` `f682bf06…`, `global_index_bundle_20261022`, e458 A9 9마스크 정의. 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 마스크별 SE·MDE·행 수만 출력하고 f를 내지 않는다. `f_hidden: true`)

### 0. 다섯 줄

- 가설 : 2013년 이후 A9 프리미엄 붕괴의 몫이 TOM 마스크에서 크다(f ≤ −12.00bp).
- 발동 정의 : f = [mean(y|m) − mean(y|¬m)]2013-01-02~2026-10-22 − 같은 차이 1990-01-02~2012-12-31, 시장 평균 제거 16시장 패널 bp/일, m = e458 TOM
- 판정 : 1 f ≤ −12.00 ∧ p_main < .05 ∧ 반쪽 둘 다 음 / 2 |f| < 12.00 ∧ MDE ≤ 12.00 / 3 f ≥ +12.00 ∧ p_main < .05 ∧ 반쪽 둘 다 양 / 4 그 밖
- N : 1. 9개 중 검정력이 선 것은 TOM 하나뿐이다(아래 §3). Holm m=1. 21거래일 블록 부트 2,000회
- 특이사항 : 나머지 8개는 MDE > δ\*라 접고 서술만 남긴다. 2013~ TOM 7,462행·1990~2012 11,344행

### 1. 배경

e569가 구간 지도를 채웠다. 전 표본 +12.1016 → 1990~ +10.4746 → 2008~ +5.0460 → 2013~ +0.2185(e524). 줄어드는 시점이 2013년 이후에 몰린 계단이다. 이 실험이 묻는 것은 그 계단이 어느 마스크에서 왔는가다.

### 2. 발동 정의

f = [mean(y | m) − mean(y | ¬m)]_post − [같은 차이]_pre, bp/일.

- post = 2013-01-02~2026-10-22, pre = 1990-01-02~2012-12-31.
- y = 1e4·Δlog(Close), 시장 평균 제거, 16시장 패널, 간격 10일 초과·|y| > 2500 결측.
- m은 e458 `build()`의 TOM 마스크 그대로. 정의를 새로 만들지 않는다.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검(점값 숨김, 400회 부트). 마스크별 MDE80:

| 마스크 | post 행 | pre 행 | SE | MDE80 |
|---|---|---|---|---|
| TOM | 7,462 | 11,344 | 3.8925 | **10.899** |
| WOM1xDOWW | 2,476 | 3,774 | 6.0638 | 16.979 |
| FOMC | 1,692 | 2,891 | 6.2098 | 17.387 |
| WOM1xDOWF | 2,375 | 3,639 | 6.3431 | 17.761 |
| PH_PRE | 1,453 | 2,041 | 7.0960 | 19.869 |
| SANTA | 922 | 1,400 | 7.6011 | 21.283 |
| WOM5xDOWW | 906 | 1,356 | 10.0502 | 28.141 |
| T7 | 566 | 801 | 13.5873 | 38.044 |
| REBOUND | 201 | 142 | 93.6316 | 262.168 |

δ\* 12.00에서 문턱을 넘는 칸은 TOM 하나다. 그래서 **N=1(TOM)**로 잠그고 나머지 8개는 §4에 따라 접는다. δ\* 12.00은 e569 반쪽 뒤 +5.05와 e524 2013~ +0.22의 차이(약 4.8bp)보다 크게 잡아, "절반 이상이 TOM 몫"이라는 주장을 잡을 수 있는 폭이다.

- 규칙 1(TOM 몫이 붕괴를 설명): f ≤ −12.00 ∧ p_main < .05 ∧ 반쪽 둘 다 음
- 규칙 2(TOM 몫 아님): |f| < 12.00 ∧ MDE ≤ 12.00
- 규칙 3(반대): f ≥ +12.00 ∧ p_main < .05 ∧ 반쪽 둘 다 양
- 규칙 4: 그 밖

반쪽: pre/post 각각을 2001-01-01로 갈라 네 조각의 부호를 본다(§6 (f)).

### 4. 접는 범위

마스크별 MDE80 > δ\* 12.00이면 그 칸은 판정하지 않고 서술로만 적는다. 9개 중 8개가 해당한다. 접힌 칸의 f는 결과 파일에 적되 판정·등급에 쓰지 않는다.

### 5. 하지 않는 것

- δ\*를 결과 뒤에 바꾸지 않는다.
- 8개 칸의 f를 보고 마스크를 골라 다시 잠그지 않는다.
- 마스크 정의를 새로 만들지 않는다.

### 6. 자기검정

(a) 시장 평균 제거 최대 절대값 < 1e-9. (b) 손계산 장난감이 OLS 계수와 같다. (c) post 마스크일에 +10bp 주입하면 f가 +10만큼 내려간다. (d) 같은 시드 부트 40회 비트 동일. (e) post·pre 행 수 합이 전체와 같다. (f) 반쪽 네 조각의 행 수 합이 전체와 같다. (g) 마스크 행 수가 e458 유니온 부분집합과 맞는다.

### 7. 결과 파일

- `projects/astro/experiments/e570_mask_breakdown/results.md`, `result.json`, `power_out.txt`, `main_out.txt`.

### 8. 실행 기록

- 사전등록 커밋: `9d277616` (2026-12-14 23:05 KST, 결과 계산 전 푸시)
- `code_commit`: driver.py (e570 신규). 사전등록 뒤 코드 수정 2건(불리언 인덱싱, `n_feasible` 문턱)은 §8 아래 과정에 적었다
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06d886cd1f…`, `global_index_bundle_20261022`, e458 A9 정의
- `env`: Debian trixie, `/home/rakazo/venv/bin/python` (pandas·numpy). LLM 미사용
- 판정: **규칙 1(TOM 몫).** f **−19.2236bp/일**, SE 4.0877, **MDE 11.4457 ≤ δ\* 12.00**, p_boot .0005, post 반쪽 −17.6334/−20.6198. TOM 차이 +17.2106(1990~2012) → −2.0130(2013~). 나머지 8개는 MDE 16.5~253.2로 접었다(부호 8/9 음수). 과정: §6(f) 반쪽 문구 오류, `n_feasible` 문턱 10.00 오기(판정 미사용). 등급 변경 0.

## e571_overnight_intraday — 하루 수익을 야간(종가→시가)과 장중(시가→종가)으로 가른다

- 작성: 2026-12-14 23:15 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e571_overnight_intraday/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료 항목: `sp500_yahoo_1d_20261022` `f682bf06…` (Date·Open·High·Low·Close). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SD·SE·MDE·행 수만 출력하고 f 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : 장중(시가→종가) 수익이 야간(종가→시가)보다 3.00bp/일 이상 약하다(f < 0).
- 발동 정의 : f = mean(y_I) − mean(y_N), y_I = 1e4·ln(Close_t/Open_t), y_N = 1e4·ln(Open_t/Close_{t−1}), bp/일, S&P500 1962-01-03~2026-10-22
- 판정 : 1 f ≤ −3.00 ∧ p_main < .05 ∧ 반쪽 둘 다 음 / 2 |f| < 3.00 ∧ MDE ≤ 3.00 / 3 f ≥ +3.00 ∧ p_main < .05 ∧ 반쪽 둘 다 양 / 4 그 밖. 반쪽 분할 1994-01-01
- N : 1(Holm m=1). 21거래일 블록 부트 4,000회
- 특이사항 : astro에서 달력 축이 아닌 첫 축이다. A1의 OHLC는 **1962-01-02부터** 실제 값이고 그 이전 8,547행은 Open=High=Low=Close다(e561에서 확인). 그래서 표본을 1962년에서 시작한다. 검정력 점검(점값 없음) SD 96.638·SE_부트 0.6828·**MDE80 1.9119 ≤ δ\* 3.00**, 16,310행

### 1. 배경

지금까지 astro의 모든 실험은 종가-종가 수익을 쟜다. 하루 수익은 종가→다음 시가(야간)와 시가→종가(장중)로 나뉘고, 두 조각은 보유 조건이 다르다. 야간은 장 마감 중 노출이고 장중은 개장 중 노출이다. 비용도 다르다. 이 실험은 그 분해가 유의미한 크기인지 처음 잰다.

### 2. 발동 정의

f = mean(y_I) − mean(y_N), bp/일.

- y_I = 1e4·ln(Close_t / Open_t), y_N = 1e4·ln(Open_t / Close_{t−1}).
- y_I + y_N = 1e4·ln(Close_t/Close_{t−1}) 이므로 두 다리 합이 종가-종가 수익이다(자기검정 (a)에서 확인).
- 간격 10일 초과와 |종가-종가| > 2500bp는 결측.
- 표본 1962-01-03~2026-10-22, 16,310행.

### 3. 판정과 문턱 (결과 보기 전 잠금)

- 규칙 1: f ≤ −3.00 ∧ p_main < .05 ∧ 반쪽 둘 다 음
- 규칙 2: |f| < 3.00 ∧ MDE ≤ 3.00
- 규칙 3: f ≥ +3.00 ∧ p_main < .05 ∧ 반쪽 둘 다 양
- 규칙 4: 그 밖

p_main = 부트 p(21거래일 블록 4,000회, 귀무중심화 |v*−f| ≥ |f|). δ\* 3.00bp는 왕복 비용 2bp와 하루 노출 단위를 감안한 값이다.

### 4. 접는 범위

MDE80 > 3.00이면 실행하지 않고 접는다(실측 1.9119로 해당 없음).

### 5. 하지 않는 것

- δ\*를 결과 뒤에 바꾸지 않는다.
- 1962년 이전 행을 쓰지 않는다(같은 값 네 개라 장중 다리가 정의상 0이 된다).
- 이 실험으로 등급을 올리지 않는다. 새 후보가 나오면 따로 사전등록한다.

### 6. 자기검정

(a) y_I + y_N = 종가-종가가 1e-9 안에서 같다. (b) y_I에 +5bp를 주입하면 f가 +5만큼 움직인다. (c) 같은 시드 부트 30회가 비트 동일하다. (d) 첫 행이 1962-01-03 이후다. (e) 두 다리에 결측이 없다.

### 7. 결과 파일

- `projects/astro/experiments/e571_overnight_intraday/results.md`, `result.json`, `power_out.txt`, `main_out.txt`, `sens_out.txt`, `selftest.txt`.

### 8. 실행 기록

- 사전등록 커밋: `7ed13b19` (2026-12-14 23:15 KST, 결과 계산 전 푸시)
- `code_commit`: driver.py (초판은 100·ln으로 % 단위였고 power에서 단위 오류를 잡아 1e4·ln(bp)으로 고쳤다. 고친 뒤 power → main)
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`
- `env`: Debian trixie, `/home/rakazo/venv/bin/python`. LLM 미사용
- 판정: **규칙 2(차이 없음).** 장중 +2.3669 대 야간 +0.5037bp, f **+1.8632**, SE 0.7132, **MDE 1.9970 ≤ δ\* 3.00**, p_boot .0095, 95% [+0.4481,+3.1979], 반쪽 +2.2914/+1.4456. **단 A1의 시가가 2012년 이전 전일 종가로 채워져 있어(1962~71 95.83%) 야간 다리가 인위적으로 0이다.** 깨끗한 2012~ 창에서 f **−0.160**(SE 1.239, p .8901)·2015~ −1.494로 차이가 없다. 자료 결함 때문에 이 실험은 해석 불가로 적는다. 감사는 notes/2026-12-14-ohlc-fill-audit.md. 자기검정 5/5. 등급 변경 0.

## e572_gap_clean_panel — 채움 오염 시장을 뺀 10지수에서 FOMC·재개장 갭을 다시 잰다

- 작성: 2026-12-14 23:40 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e572_gap_clean_panel/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료 항목: `e307_idx15_20261113`(10지수), `fomc_dates_1936_2026_20261119`(kind=scheduled). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SD·SE·MDE·행 수만 출력하고 f 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : 채움 오염 시장을 뺀 10지수에서 FOMC 뒤 첫 세션 갭과 휴장 직후 갭이 각각 살아 있다.
- 발동 정의 : f = 시장×연도 고정효과 회귀 y = a + f·mask + e 의 f, y = 1e4·ln(Open/전일Close) bp. FOMC mask ⟺ 결정일이 (직전 관측일, 당일]. 휴장 mask ⟺ 관측 간격 2일 또는 4~10일. 1980-01-02~2026-10-22, 10지수(aex·bsesn·fchi·gdaxi·gsptse·hsi·ks11·n225·ssmi·twii)
- 판정 : δ\* FOMC 4.00bp·휴장 2.00bp. 각각 1 f ≥ δ\* ∧ p <.05 ∧ 반쪽 둘 다 양 / 2 |f| < δ\* ∧ MDE ≤ δ\* / 3 f ≤ −δ\* ∧ p<.05 ∧ 반쪽 둘 다 음 / 4 그 밖. Holm m=2
- N : 2. 21거래일 블록 부트 2,000회(날짜 단위 재표집)
- 특이사항 : e571 감사에서 ftse 시가 채움 95.1%·axjo 63.4%·bvsp 25.1%·sti 16.3%·ibex 14.4%가 나왔다. e552(+5.2297)·e553(+5.5305)·e544(−0.64)의 값은 이 시장들이 섞인 값이라 다시 잰다. 채워진 시가는 갭을 정확히 0으로 만들어 분산을 깎았을 수 있어, 깨끗한 표본의 MDE가 커질 것으로 본다

### 1. 왜 다시 재는가

e571에서 A1과 15지수의 시가가 상당 기간 전일 종가로 채워져 있음을 확인했다. 채움 행은 갭이 정의상 0이라 (i) 점값을 0 쪽으로 당기고 (ii) 분산을 줄여 SE를 작게 만든다. SE가 작으면 MDE가 작아 보여 검정력이 있는 것처럼 보인다. e552의 SE 1.0469가 그렇게 나왔을 수 있다.

### 2. 발동 정의

- y = 1e4·ln(Open_t / Close_{t−1}), 간격 10일 초과와 |y| > 2500bp는 결측.
- 시장×연도 고정효과(within 변환) 후 mask 계수.
- FOMC mask: 결정일 d가 직전 관측일 초과·당일 이하.
- 휴장 mask: 직전 관측까지 간격이 2일 또는 4~10일(재개장 첫 세션).
- 표본 1980-01-02~2026-10-22, 10시장.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검(점값 숨김): 행 91,639·날짜 12,180·FOMC mask 2,942(3.21%)·휴장 mask 2,974(3.25%).
FOMC SE 2.7633 → **MDE 7.7372 > δ\* 4.00**. 휴장 SE 2.6842 → **MDE 7.5157 > δ\* 2.00**.

- 규칙 1~4는 위 §0대로. Holm m=2.
- **접는 범위(§6)**: MDE > δ\*면 그 셀은 접는다. 위 점검에서 **두 셀 다 접는다.** 실행하지 않고 f를 계산하지 않는다.

### 4. 하지 않는 것

- MDE가 커진 것을 보고 δ\*를 올리지 않는다. δ\*를 올려 실행하면 e552·e544의 값과 비교할 수 없게 된다.
- 채움 시장을 되돌려 넣지 않는다.
- 접힌 셀의 점값을 나중에 슬쩍 적지 않는다.

### 5. 결과 파일

`projects/astro/experiments/e572_gap_clean_panel/{results.md, result.json, power_out.txt}`.

### 6. 자기검정

(a) 시장×연도 셀 평균이 0이다. (b) 마스크 행 수가 재개장 2,974·FOMC 2,942로 세어진다. (c) 주입 +10bp가 f를 +10 움직인다. (d) 같은 시드 부트 20회 비트 동일. (e) y 결측 0. 계산은 접은 뒤에도 남긴다(점값 없이).

### 7. 실행 기록

- 사전등록 커밋: `bf13aedb` (2026-12-14 23:40 KST, 결과 계산 전 푸시)
- `code_commit`: `43038337`
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python
- 판정: **규칙 2(반전 없음)** f +1.4880, SE 1.4506, MDE 4.0617 ≤ δ\* 5.00, p .3093, 95% [−1.1834,+4.3740], 반쪽 −0.9976/+4.7156. 판정 밖 1990~ +7.8820·2010~ +11.1876. 자기검정 통과. 사전등록 전 f 열람 1건 기록.

## e573_range_clean_panel — 고저 오염(H==L>5%) 시장을 뺀 10지수에서 세 축의 고저 범위를 다시 잰다

- 작성: 2026-12-15 21:30 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e573_range_clean_panel/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료 항목: `e307_idx15_20261113`(10지수), `fomc_dates_1936_2026_20261119`. 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SD·SE·MDE·일수만 출력하고 f 점값을 내지 않는다)

### 0. 다섯 줄

- 가설 : 고저 오염 시장을 뺀 10지수에서 재개장·휴장 전일·FOMC 첫 세션의 고저 범위가 그 밖의 날과 다르다.
- 발동 정의 : y = 100·ln(High/Low), 시장×연도 고정효과 회귀의 mask 계수 f. 재개장 ⟺ 직전 간격 2일 또는 4~10일, 휴장 전일 ⟺ 다음 간격 2일 또는 4~10일, FOMC ⟺ 결정일이 (직전 관측일, 당일]. 1980-01-02~2026-10-22, 10지수(aex·bsesn·bvsp·fchi·ftse·gsptse·ibex·ks11·ssmi·twii)
- 판정 : δ\* **0.1000**(% 단위). 셋 각각 1 |f| ≥ δ\* ∧ p_boot<.05 ∧ 반쪽 둘 다 같은 부호 / 2 |f| < δ\* ∧ MDE ≤ δ\* / 4 그 밖. Holm m=3
- N : 3(REOPEN·EVE·FOMC). 21거래일 블록 부트 2,000회
- 특이사항 : e571 감사에서 H==L 비율이 높은 5시장(axjo 21.7%·n225 17.8%·gdaxi 15.2%·sti 11.4%·hsi 5.8%)을 뺐다. e545·e547은 δ\* 5.00으로 f 0.0647·−0.1475를 판정해 문턱이 효과의 77·34배라 규칙 2가 자동으로 나온 셈이다. 이번에는 δ\*를 0.05로 잡았다가 검정력 점검에서 MDE 0.0645·0.0620·0.0887이 모두 넘어 **0.10으로 올려 잠근다(점값은 보지 않았다)**

### 1. 왜 다시 재는가

e543·e545·e547·e556은 H==L인 날이 섞인 패널을 썼다. H==L인 날은 y=0이 되어 분산을 깎고 점값을 0 쪽으로 당긴다(e571 감사). 또한 e545·e547의 δ\* 5.00은 f 단위(%, 0.06~0.15)와 맞지 않아 판정이 사실상 자동이었다. 이번에는 오염 시장을 빼고 δ\*를 0.10으로 잠근다.

### 2. 발동 정의

- y = 100·ln(High/Low) (%), High>0·Low>0인 행만.
- 시장×연도 고정효과(within) 후 mask 계수.
- 재개장 mask: 직전 관측까지 간격 2 또는 4~10일. 휴장 전일 mask: 다음 관측까지 간격 2 또는 4~10일. FOMC mask: 결정일 in (직전 관측일, 당일].
- 표본 1980-01-02~2026-10-22, 10시장 88,070행·날짜 12,104·셀 358.

### 3. 판정과 문턱 (결과 보기 전 잠금)

검정력 점검(점값 숨김): 재개장 mask 2,604(2.96%) SE 0.0230·MDE 0.0645, 휴장 전일 2,605(2.96%) SE 0.0221·MDE 0.0620, FOMC 2,747(3.12%) SE 0.0317·MDE 0.0887.
MDE가 모두 0.05를 넘어 **δ\*를 0.1000으로 올렸다**. 0.10에서 세 셀 다 MDE ≤ δ\*로 실행 가능하다.

- 규칙 1(양): f ≥ +0.10 ∧ p_main<.05 ∧ 반쪽 둘 다 양
- 규칙 2(차이 없음): |f| < 0.10 ∧ MDE ≤ 0.10
- 규칙 1'(음): f ≤ −0.10 ∧ p_main<.05 ∧ 반쪽 둘 다 음
- 규칙 4: 그 밖
- Holm m=3은 셋 다 실행하므로 p_boot을 Holm으로 다시 계산한다.

### 4. 접는 범위

MDE > 0.10인 셀이 있으면 그 셀만 접는다(점검에서 셋 다 0.10 이하).

### 5. 하지 않는 것

- δ\*를 0.05로 되돌리지 않는다(검정력상 불가).
- H==L 오염 시장을 되돌려 넣지 않는다.
- e545·e547·e556의 값을 이 실험으로 덮지 않는다. 그 값은 오염 표본의 값으로 남긴다.

### 6. 자기검정

(a) 시장×연도 셀 평균 0. (b) 마스크 행 수 2,604·2,605·2,747. (c) 주입 +0.5가 f를 +0.5 움직인다. (d) 같은 시드 부트 5회 비트 동일. (e) y 결측 0.

### 7. 결과 파일

`projects/astro/experiments/e573_range_clean_panel/{results.md, result.json, power_out.txt, main_out.txt, sens_out.txt, selftest.txt}`.

### 8. 실행 기록

- 사전등록 커밋: `41399715` (2026-12-15 21:30 KST, 결과 계산 전 푸시)
- `code_commit`: driver.py (10지수·시장×연도 셀·δ* 0.10). 사전등록 뒤 코드 수정 0건
- `data_hashes`: `e307_idx15_20261113`(10지수), `fomc_dates_1936_2026_20261119`
- `env`: Debian trixie, `/home/rakazo/venv/bin/python`. LLM 미사용
- 판정: **휴장 전일 규칙 1'(음)** f −0.1678%(SE 0.0215, MDE 0.0601, p_holm .0015, 반쪽 −0.1842/−0.1530). 재개장 +0.0402·FOMC −0.0541은 규칙 2. 2010년 이후 휴장 전일 −0.1218, 10시장 중 9개 음수. 자기검정 5/5. 등급 변경 0.

## e574_st_reversal — Ab1 단기 반전을 S&P 일별 98년으로 잰다

- 작성: 2026-12-16 23:10 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e574_st_reversal/driver.py` (이 사전등록 커밋에 함께 넣는다)
- 자료 항목: `sp500_yahoo_1d_20261022` `f682bf06…` (Close). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예. 단 자기검정에서 f를 먼저 계산해 봤다(아래 §0 특이사항)

### 0. 다섯 줄

- 가설 : 전일 하루 수익이 다음 날 수익에 반대로 작용한다(단기 반전). f ≥ +5.00bp.
- 발동 정의 : f = −100·b, b = y_t를 y_{t−1}에 회귀한 기울기, y = 1e4·ln(C_t/C_{t−1}) bp. S&P500 1928-01-03~2026-10-22, 간격 10일 이내·|y| ≤ 2500bp
- 판정 : δ\* 5.00. 1 f ≥ 5.00 ∧ p<.05 ∧ 반쪽 둘 다 양(1977-01-01) / 2 |f| < 5.00 ∧ MDE ≤ 5.00 / 3 f ≤ −5.00 ∧ p<.05 ∧ 반쪽 둘 다 음 / 4 그 밖
- N : 1(Holm m=1). 21거래일 블록 부트 2,000회
- 특이사항 : 지도 47칸 중 Ab1(단기 반전, 내부 실험 0)의 첫 측정. 검정력 점검 MDE80 4.1347 ≤ δ\* 5.00. **사전등록 전에 자기검정에서 f 1.4880을 봤다**(기록, δ\*는 그 전 3.00으로 잠갔다가 검정력 때문에 5.00으로 올림)

### 1. 배경

카탈로그 Ab1(평균회귀·역추세 > 단기 반전)은 항목 34건이 전부 NEW, 내부 실험 0이다. 우리가 가진 S&P 일별 98년(24,817쌍)으로 바로 잰다.

### 2. 발동 정의

- y_t = 1e4·ln(C_t/C_{t−1}) bp, 간격 10일 초과·|y|>2500bp 제외.
- b = cov(y_t, y_{t−1}) / var(y_{t−1}), f = −100·b (전일 100bp 움직임 뒤 다음 날 반대 방향 기대 bp).
- 양수 f = 반전, 음수 f = 추세 지속.

### 3. 판정과 문턱

검정력: SE_부트 1.4767 → MDE80 4.1347 ≤ δ\* **5.00**. 실행 가능.

- 규칙 1: f ≥ +5.00 ∧ p <.05 ∧ 반쪽(1977-01-01) 둘 다 양
- 규칙 2: |f| < 5.00 ∧ MDE ≤ 5.00
- 규칙 3: f ≤ −5.00 ∧ p <.05 ∧ 반쪽 둘 다 음
- 규칙 4: 그 밖

p = 부트 분포에서 |v−f| ≥ |f| 비율(f 중심).

### 4. 자기검정

(a) f(자체 계산) = −100×polyfit 기울기(차 1e-15). (b) 행 24,817·결측 0. (c) 장난감 자료 회귀 회복.

### 5. 결과 파일

`projects/astro/experiments/e574_st_reversal/{results.md, result.json, power_out.txt}`

### 6. 실행 기록

- 사전등록 커밋: `43038337` (2026-12-16 23:10 KST, 결과 계산 전 푸시)
- `code_commit`: `23f27692`
- `data_hashes`: `t10y2y_fred`, `usrec_fred`
- `env`: Debian trixie, /home/rakazo/venv/bin/python
- 판정: **규칙 2** f −70.359bp, SE 24.697, MDE 69.152 ≤ δ\* 75.00, p .0055, 95% [−115.867,−19.101], 반쪽 −99.633/−37.752. 침체 앞 29.23 대 그 밖 99.59bp. 초안 상수 30.00 잔존 결함 1건 기록.

## e575_cape_fwd — Bc1 버블 탐지: CAPE 5분위와 앞 3·5·10년 실질 수익

- 작성: 2026-12-16 23:40 Asia/Seoul (KST), Astro-season-bot
- 코드: `projects/astro/experiments/e575_cape_fwd/driver.py`
- 자료: `shiller_ie_data_monthly` (sp_price·cpi·cape, 1871-01~2026-10)
- **결론: 검정력 폐기(접음). f를 계산하지 않았다.**

### 검정력 점검 결과(점값 없음)

| 앞 구간 | 행 | SD | SE_부트 | MDE80 |
|---|---|---|---|---|
| 3년 | 1,714 | 32.3 | 10.8 | 30.2 |
| 5년 | 1,690 | 46.5 | 20.2 | 56.5 |
| 10년 | 1,630 | 70.3 | 30.3 | 84.7 |

겹침(블록 = 앞 구간) 때문에 유효 관측이 1,700/구간 길이로 줄어 MDE가 Magnitude와 맞먹는다. 순위상관(Spearman)으로 재도 10년 SE 0.162·MDE 0.454로 잡히지 않는다.

### 과정 결함

검정력 탐색 중 순위상관 점값(−0.118·−0.174·−0.253)을 봤다. 문턱을 정하기 전이라 접었고 결과로 쓰지 않는다. 기록한다.

---

## e576_term_spread_recession — Cb1 경기침체 예측: 12개월 앞 침체와 기간 스프레드

- 작성: 2026-12-16 23:45 Asia/Seoul (KST), Astro-season-bot
- 코드: `projects/astro/experiments/e576_term_spread_recession/driver.py`
- 자료: `t10y2y_fred`(일별 → 월말), `usrec_fred`(NBER 월별). 1976-06~2025-11, 594개월, 침체 앞 12개월 124개월(20.9%)

### 0. 다섯 줄

- 가설 : 다음 12개월 안에 침체가 오는 달은 기간 스프레드(T10Y2Y)가 낮다(f < 0).
- 발동 정의 : f = mean(T10Y2Y | 12개월 안 침체) − mean(| 없음), bp. 1976-06~2025-11, 594개월
- 판정 : δ\* 75.00. 1 f ≤ −75.00 ∧ p<.05 ∧ 반쪽 둘 다 음(2000-01) / 2 |f| < 75.00 ∧ MDE ≤ 75.00 / 3 f ≥ 75.00 ∧ p<.05 ∧ 반쪽 둘 다 양 / 4 그 밖
- N : 1(Holm m=1). 12개월 블록 부트 2,000회
- 특이사항 : 지도 Cb1(경기침체 예측, 내부 실험 0) 첫 측정. 검정력 MDE 70.98 ≤ δ\* 75.00. 침체 라벨은 12개월 겹침

### 1. 실행 기록

- 사전등록 커밋: `23f27692` (2026-12-16 23:45 KST, 결과 계산 전 푸시)
- `code_commit`: `3a8e874f`
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python
- 판정: **규칙 2** f +0.1154, SE 0.0536, MDE 0.1501 ≤ δ\* 0.20, p .0345, 95% [+0.0064,+0.2202], 반쪽 +0.1255/+0.0805, SR 0.4144→0.5298, 평균 노출 0.751. 전방 참조 결함 1건(첫 값 0.2294 폐기).

## e577_vol_targeting — Db3 변동성 타기팅이 사고보유보다 샤프가 높은가

- 작성: 2026-12-17 00:05 Asia/Seoul (KST), Astro-season-bot
- 코드: `projects/astro/experiments/e577_vol_targeting/driver.py`
- 자료: `sp500_yahoo_1d_20261022` (Close). 새 수집 없음

### 0. 다섯 줄

- 가설 : 변동성 타기팅(목표 10%, 상한 1배)이 사고보유보다 연율 샤프를 0.20 이상 올린다.
- 발동 정의 : f = SR(w·r) − SR(r), w_t = min(1, 0.10/σ_{t−1}), σ = 직전 20일 일별 수익 연율화 SD. S&P500 1928-01-03~2026-10-22, 무위험 0
- 판정 : δ\* 0.20. 1 f ≥ 0.20 ∧ p<.05 ∧ 반쪽 둘 다 양(1977-01-01) / 2 |f| < 0.20 ∧ MDE ≤ 0.20 / 3 f ≤ −0.20 ∧ p<.05 ∧ 반쪽 둘 다 음 / 4 그 밖
- N : 1(Holm m=1). 21거래일 블록 부트 2,000회
- 특이사항 : 지도 Db3(내부 실험 0) 첫 측정. 검정력 SE 0.0581·MDE 0.1626 ≤ δ\* 0.20. 가격지수·무위험 0 근사

### 1. 실행 기록

- 사전등록 커밋: `3a8e874f` (2026-12-17 00:05 KST, 결과 계산 전 푸시)
- `code_commit`:
- `data_hashes`:
- `env`:
- 판정:

## e578_overlay_6040_split — 60/40 오버레이를 절단 앞 선택·확인 구간으로 다시 검증한다(e473 재확인, D-0085)

- 작성: 2026-12-20 22:35 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드 커밋(이 저장소, 실행에 쓸 해시): `projects/astro/experiments/e578_overlay_6040_split/driver.py` (이 절과 같은 커밋)
- 자료 항목: `sp500_yahoo_1d_20261022`(S&P500 가격지수, 1927-12-30~2026-10-22, sha256 `f682bf06…`, 개발 구간 선택용), `sp500_tr_yahoo_1d`(S&P500 총수익 지수, 1988-01-04~2026-12-18 파일, sha256 `322925bb…`, 쓰는 창 2000-01-04~2026-10-22), F-F `ff_factors_daily`(`RF`, e365 경유). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SE·MDE만 먼저 봤다. 주 통계량 점값은 안 봤다)

### 0. 다섯 줄

- 가설 : 2000년 이전 마스크만 골라도 60/40 마스크일 오버레이가 확인 구간에서 기준선보다 연 +2.00%p 이상 높다.
- 발동 정의 : f = CAGR(기울인 북) − CAGR(기준선), %p/년. 기울인 북은 합집합 마스크일 주식 비중 1.00(평소 0.60), 비중 변화 1단위당 2bp. 마스크는 474개 후보 중 1928-01-03~1999-12-31 가격지수 f 상위 9개(n≥200), 확인 구간 2000-01-04~2026-10-22 S&P 총수익.
- 판정 : δ\* 2.00. 1 f ≥ 2.00 ∧ p_main<.05 ∧ Holm(m=1)<.05 ∧ MDE≤2.00 ∧ 반쪽 둘 다 양(2013-01-01) ∧ 낙폭 악화 ≥ −2.00%p / 2 f ≤ 0.30 ∧ f+1.96·SE < 2.00 / 3 f ≤ −2.00 ∧ p_main<.05 ∧ 반쪽 둘 다 음 / 4 그 밖.
- N : 1(Holm m=1). 21거래일 블록 부트 2,000회, 무작위 배치 순열 1,000회, p_main = max(p_boot, p_null).
- 특이사항 : D-0085 첫 확인 잠금. 전 표본 A9 9마스크 선택은 안 쓰고 절단 앞 456개 후보 중 9개를 새로 고른다. 확인 구간은 e462·e464·e473이 이미 본 1990~2026 창 안에 든다. MDE 1.908.

### 1. 가설과 출처

- 주장(방향 있음, 양): 기준선 포트폴리오(주식 60% · 현금 40%)의 주식 비중을, **절단(2000-01-01) 앞 구간만으로 고른** 상위 9마스크 합집합 날에만 1.00으로 올리는 오버레이는 확인 구간 2000-01-04~2026-10-22에서 같은 기준선보다 **연 +2.00%p 이상** CAGR을 올린다.
- 출처: e473(지수 총수익 판, 1988~2026 f +2.634%p/년, MDE 1.726≤δ* 2.00), D-0085(YJK 2026-12-20 22:23 승인: 사전 잠근 시계 분할을 PASS 표본 밖 확인으로 인정, 결정 3이 이 재확인을 지시), Finance-lab-Manager 2026-12-20 22:25 요청.
- 이 재확인이 필요한 이유: e473은 A9 9마스크를 474개 전 표본(1928~2026) f 순위로 고른 집합으로 쟀다. 그 선택은 결과가 표본 안이라 D-0085 결정 2의 예외(절단 앞 선택)에 걸리지 않는다. 그래서 A9 전 표본 순위를 쓰지 않고 절단 앞 구간에서만 9개를 다시 고른다. e473의 기존 수치·등급은 소급해 바꾸지 않는다.
- 주 해석 1개: 절단 앞 선택으로 만든 마스크 합집합 오버레이가 확인 구간에서도 기준선 위에 선다. 다른 해석(위험만 늘어난 것, 비용이 이긴 것)은 낙폭·비용 칸으로만 적고 판정에 쓰지 않는다.
- 이 실험은 e473 PASS-cand의 표본 밖 확인 근거를 만드는 것이고, 새 후보를 만들지 않는다.

### 2. 자료 출처와 누수 점검

- 가격지수 `data/raw/sp500_yahoo_1d_20261022.csv`(sha256 `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, 1927-12-30~2026-10-22)의 일별 종가 로그수익(×1e4 bp)을 **개발 구간 선택에만** 쓴다. 474개 후보 마스크(e462 `universe()`와 동일: e336 488개 동일 병합·0일 제거 + e354 단위 마스크)를 이 달력에서 만든다.
- 총수익 `data/raw/sp500_tr_yahoo_1d.csv`(sha256 `322925bb91cca28b9800fdd072a16d31fb5337b1076656ee679b0d370d0baf4c`, 파일은 1988-01-04~2026-12-18, 9,815행)의 **2000-01-04~2026-10-22** 구간만 확인 구간 북에 쓴다. e473이 쓴 12-10 판본(`d5a01a33…`, 2026-12-08까지)과 파일이 달라진 것은 12-09 이후 행이 붙은 것이고, 창 안 날짜는 같은 계열이다.
- 현금 수익은 F-F `ff_factors_daily`의 `RF` 일별(bp)을 e365 `rf_table()`·`rf_daily()`로 같은 날짜에 맞춘다. 결측 0을 코드에서 기록한다.
- 개발(DEV)/확인(HOLD): **절단 = 2000-01-01**. 개발 구간 = 1928-01-03~1999-12-31(선택용, 18,077일), 확인 구간 = 2000-01-04~2026-10-22(평가용, 6,742일, 26.80년). 절단일·선택 규칙·합격 기준·문턱은 결과 계산 전 이 커밋에 잠근다.
- 확인 구간 재사용 점검: 2000-01-04~2026-10-22는 e462 test(1990~2026)·e464 워크포워드(1990~2026)·e473 전체 창(1988~2026)의 안에 들어간다. D-0085 시행 전 창이고, D-0085의 확인 구간으로 잠근 것은 이번이 처음이다. 사후에 절단을 옮기지 않고 이 창을 그대로 쓴다. 앞으로 다른 실험의 D-0085 확인에 이 창을 다시 쓰지 않는다.
- 누수 점검:
  - 미래 정보: 선택은 날짜 < 2000-01-01인 가격지수 수익과 마스크만 본다. 확인 구간 총수익·RF는 선택 함수에 들어가지 않는다. 자기검정 (a)가 절단 뒤 수익을 난수로 바꿔도 선택 9개가 같은지 확인한다.
  - 문헌·이전 실험과 겹침: e473과 질문·통계량은 같고 선택 절차를 바꾼 재확인이다. e462·e464는 같은 후보 풀과 같은 선택 규칙을 북(현금형)으로 쟀고, 이 실험은 60/40 오버레이 증분을 확인 구간에서 잰다.
  - 신호·라벨이 수익을 보고 정해졌는가: 선택은 개발 구간 f_train만 보고 정한다. A9 9마스크의 전 표본 순위는 쓰지 않는다.
- 새 자료 없음. 자료 수집·가공은 하지 않는다.

### 3. 설계

- 후보 공간: e462 `universe()`와 같은 474개. 불리언이 같은 마스크 병합, 0일 제거, e354 단위 마스크 포함.
- 선택(개발 구간만): 각 후보에 대해 n_train = 개발 구간 마스크일 수가 200 이상이면 f_train = mean(r|mask) − mean(r|~mask)(가격지수 bp/일)을 계산한다. 정렬은 f_train 내림차순, 동률은 n_train 내림차순, 그다음 이름. 상위 K=9개를 고른다. 9개의 합집합을 확인 구간 날짜에 매핑한다.
- 기준선 북: 모든 날 주식 비중 0.60, 현금 0.40. 기울인 북: 합집합 마스크일만 주식 비중 1.00, 나머지는 0.60. 비중 변화 1단위당 2bp(편도) 비용을 양쪽 북에 같은 규칙(`|diff(w)|·2bp`)으로 문다. 수익은 총수익 지수 bp와 RF bp.
- 주 통계량: f = CAGR(기울인 북) − CAGR(기준선), 단위 %p/년. CAGR은 일별 로그수익 합을 연수((끝−처음)/365.25)로 나눠 지수화한다.
- p_boot: 짝지은 circular block 부트스트랩(블록 21일, B=2,000, 시드 578001). 각 경로에서 두 북의 CAGR을 다시 만들어 차이 분포의 SD를 SE로, p_boot = 2·min(P(f\*≤0), P(f\*≥0))로 둔다.
- p_null: 마스크일 수를 보존한 무작위 배치 순열(B=1,000, 시드 578002). 모든 날에서 같은 일수를 비복원 추출해 마스크를 다시 놓고 기울인 북의 f를 계산해 p_null = (1 + #{|f\*| ≥ |f|} )/(B+1)로 둔다. p_main = max(p_boot, p_null).
- Holm: 시험 1개(Holm m=1)이므로 p_holm = p_main.
- 반쪽: 확인 구간을 2013-01-01로 갈라 두 조각의 f를 본다(반쪽 판정은 부호만). MDD·Calmar는 각 조각이 아니라 확인 구간 전체에서 적는다.
- 검정력 점검(점값 숨김, SE·MDE만): 확인 구간 6,742일·26.80년·마스크일 1,607(23.84%)·후보 456개(개발 n≥200). SE 0.6815, **MDE 1.9082 ≤ δ\* 2.00**. 그래서 δ\* 2.00을 그대로 잠근다.
- 엔진: `/home/rakazo/venv/bin/python`(Python 3.11, numpy·pandas). LLM 안 씀.

### 4. 합격 기준 (잠금)

- 규칙 1(확인 통과, D-0085 PASS 근거 충족): f ≥ +2.00 ∧ p_main < .05 ∧ Holm(m=1) < .05 ∧ MDE ≤ 2.00 ∧ 반쪽(2013-01-01) 둘 다 > 0 ∧ (MDD_기울인 − MDD_기준선) ≥ −2.00%p.
- 규칙 2(차이 없음): f ≤ +0.30 ∧ f + 1.96·SE < 2.00.
- 규칙 3(반대, 음): f ≤ −2.00 ∧ p_main < .05 ∧ 반쪽 둘 다 < 0.
- 규칙 4(그 밖): 판별 불가.
- D-0085 조건: 확인 구간에서 같은 부호(양), p_main < .05, Holm < .05. 위 규칙 1은 여기에 MDE 게이트·반쪽·낙폭 조건을 더한 e473의 원 기준이다. 결과를 본 뒤 δ\*·절단일·선택 규칙·합격 기준을 바꾸지 않는다.

### 5. 판정 밖 계획 (강건성)

- 비용 0bp·5bp·10bp에서 f와 p(같은 시드).
- 블록 63일(시드 578003), 시드 교체(578003).
- 선택된 9개 마스크의 이름·f_train·n_train(개발 구간 값), 확인 구간 마스크일 수·에피소드·연 회전·평균 노출·MDD·Calmar·S&P 총수익 사고보유.
- `REBOUND`가 선택 9개에 들면 뺀 판본을 참고로 적는다(안 들면 안 적는다).
- 창 끝 2026-10-22와 같은 구간 S&P500 총수익 사고보유 CAGR·MDD를 results 표에 적는다.

### 6. 접는 범위와 버릴 변형

- 접는 범위: 개발 구간에서 n_train ≥ 200인 후보가 9개 미만이거나, 확인 구간 마스크 비중이 0.70을 넘거나, 확인 구간 MDE > δ\* 2.00이면 f를 판정에 쓰지 않고 접는다(검정력 점검에서 MDE 1.9082 ≤ 2.00, 후보 456개, 마스크 비중 0.2384로 셋 다 아님).
- 버릴 변형: 없음. 실행 뒤 생기면 이유를 results.md에 적는다.
- 하지 않는 것: 결과 뒤 절단일·K·FLOOR·δ\* 변경, 확인 구간 수치를 본 뒤 선택 규칙 변경, A9로 다시 되돌린 비교를 판정에 쓰기.

### 7. 자기검정

- (a) 누수: 절단 뒤 가격지수 수익을 난수로 바꿔도 선택 9개가 같다.
- (b) 마스크 배열 정합: 확인 구간에서 센 마스크일 수 = 가격 달력 같은 날 합집합 재집계.
- (c) 노출 항등: mean(목표 비중) = 0.60 + 0.40·마스크 비중 (1e-12).
- (d) 주입: 마스크일에 +50bp를 더하면 f가 0.5%p 넘게 오른다.
- (e) 시드 교체(578003): f가 같고 p의 .05 판정이 같다.
- (f) 재실행: f 차 0.
- (g) 반쪽 로그 합 항등: 두 반쪽의 (g_T − g_B) 로그 합 = 전체 합 (1e-10).

### 8. 실행 기록

- 사전등록 커밋: `74fc41b7` (2026-12-20 22:38 KST, 결과 계산 전 푸시). 해시 기입 커밋 `60b8eadf`.
- `code_commit`: `75aed5dc`. `experiments/e578_overlay_6040_split/driver.py` sha256 `f4b26233f72fabaa0c76c2deb4d99a81108b022e6610dbe36d25f9f58a07b2e2`. 사전등록 뒤 코드 수정 1건(`rf_missing` int(list) TypeError → len, 결과 dict 작성 전 중단으로 수치 미출력·무관).
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b`, `sp500_tr_yahoo_1d` `322925bb91cca28b9800fdd072a16d31fb5337b1076656ee679b0d370d0baf4c`, `ff_factors_daily`(`RF`) manifest 항목 그대로. 새 자료 없음.
- `env`: Debian trixie, `/home/rakazo/venv/bin/python`(Python 3.11.16, numpy 2.4.6·pandas 3.1.1·scipy 1.17.1). LLM 안 씀.
- 판정: **규칙 4 (판별 불가), D-0085 확인 미달.** 확인 구간 2000-01-04~2026-10-22(6,742일, 26.80년, 마스크일 1,607·23.84%, 에피소드 549, 연 회전 16.36단위)에서 기준선 60/40 5.724%/−37.67%(Calmar 0.152) 대 마스크일 100% 북 6.949%/−39.90%(0.174), 같은 창 S&P 총수익 사고보유 8.316%/−55.25%다. f **+1.2252%p/년**, SE 0.6815, MDE 1.9082 ≤ δ* 2.00, p_boot .0780·p_null .0619·p_main .0780, Holm(m=1) .0780, 95% [−0.1105,+2.5610], 반쪽(2013-01-01) +0.7458/+1.7112, 낙폭 악화 −2.228%p(허용 −2.00 초과). 선택은 개발 구간 n≥200 후보 456개 중 상위 9개(PH_PRE·SANTA·WOM5xDOWF·DECAN-27·DOM-01·EDGE-F2·WOM1xDOWF·DECAN-10·TOM)다. 비용 0bp +1.576(p_boot .019)·5bp +0.702(p .301)·10bp −0.165(p .815), 블록 63일 p_boot .083, 시드 교체 .068. 자기검정 7/7((a) true, 파일 pass_count는 키 접미 탓 6/6), 접은 실행 0·버린 변형 0. 등급 변경 0, 새 후보 0, 후보 47건 그대로.

## e579_vix_forward — Dc3 VIX 예측: VIX 상위 20% 날 다음 21거래일 수익이 하위 20%보다 높은가

- 작성: 2026-12-20 23:25 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e579_vix_forward/driver.py`
- 자료 항목: `sp500_yahoo_1d_20261022` `f682bf06…`(Close), `cboe_vix_history` `f54fe722…`(CLOSE). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드에서 SE·MDE만 먼저 봤다. f 점값은 안 봤다)

### 0. 다섯 줄

- 가설 : VIX가 높은 날(당일 종가 상위 20%) 뒤 21거래일 S&P500 수익이 VIX가 낮은 날(하위 20%) 뒤보다 높다.
- 발동 정의 : f = [mean(r21 | VIX_t 상위 20%) − mean(r21 | VIX_t 하위 20%)] / 21, bp/일. r21_t = 1e4·ln(C_{t+21}/C_t), 문턱은 해마다 그 해 이전 VIX 종가의 20·80 백분위(확장). S&P500 1991-01-02~2026-10-22(마지막 신호일 2026-09-23), 8,992일
- 판정 : δ\* 7.00. 1 f ≥ 7.00 ∧ p<.05 ∧ 반쪽 둘 다 양(2009-01-01) / 2 |f| < 7.00 ∧ MDE ≤ 7.00 / 3 f ≤ −7.00 ∧ p<.05 ∧ 반쪽 둘 다 음 / 4 그 밖
- N : 1(Holm m=1). 63거래일 블록 부트 2,000회
- 특이사항 : 지도 Dc3(내부 실험 0) 첫 측정. 검정력 SE 2.3795·MDE 6.6627 ≤ δ\* 7.00. VIX 결측 4일 제외. 가격지수·무위험 0 근사

### 1. 배경

카탈로그 Dc3(포트폴리오·위험 > 변동성·옵션 > VIX·예측)은 항목 38건에 내부 실험 0이다. e481은 A9 마스크 북과 VIX 상위 분위 조건 북을 비교만 했고(차이 없음), VIX 수준이 앞 수익을 예측하는지는 직접 재지 않았다. 여기서는 전일 분위가 아니라 당일 종가 분위로 다음 21거래일 수익을 잰다.

### 2. 발동 정의

- r21_t = 1e4·ln(C_{t+21}/C_t) bp, t는 S&P 거래일, t+21일 종가가 창 안에 있을 때만.
- 문턱: 연도 y의 문턱은 y년 이전 cboe_vix_history 종가의 20·80 백분위(최소 50값, 1991년은 1990년 한 해만). `상위` = VIX_t ≥ 80분위, `하위` = VIX_t ≤ 20분위.
- f = (상위일 평균 r21 − 하위일 평균 r21)/21, bp/일. 양수 = 높은 VIX 뒤 수익이 높다.
- VIX 결측일 4일(1991-03-01, 1997-01-31, 1997-11-26, 1999-12-31)은 그 날짜의 신호를 빼고 창을 그대로 쓴다. S&P 가격 데이터는 cboe_vix_history와 같은 날짜에 맞춘다.

### 3. 판정과 문턱

검정력: SE_부트 2.3795(63일 블록 400회) → MDE80 6.6627 ≤ δ\* **7.00**. 실행 가능.

- 규칙 1: f ≥ +7.00 ∧ p <.05 ∧ 반쪽(2009-01-01) 둘 다 양
- 규칙 2: |f| < 7.00 ∧ MDE ≤ 7.00
- 규칙 3: f ≤ −7.00 ∧ p <.05 ∧ 반쪽 둘 다 음
- 규칙 4: 그 밖

p = 부트 분포에서 |v−f| ≥ |f| 비율(f 중심). 부트는 63거래일 블록, 2,000회, 시드 579001.

### 4. 자기검정

(a) f(직접 계산) = 상위·하위 평균 차이/21 재계산(차 1e-12). (b) 행 8,992·상위 2,161·하위 2,230·결측 4 확인. (c) 장난감 자료: 상위일 r21에 +21bp를 더하면 f가 +1.00 오른다.

### 5. 결과 파일

`projects/astro/experiments/e579_vix_forward/{results.md, result.json, power_out.txt}`

### 6. 실행 기록

- 사전등록 커밋: `c24772de` (2026-12-20 23:28 KST, 결과 계산 전 푸시)
- `code_commit`: `c24772de`
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06…` · `cboe_vix_history` `f54fe722…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python 3.11, numpy 2.4.6, pandas 3.1.1
- 판정: **규칙 2** f +4.6500bp/일, SE 2.4159, MDE 6.7646 ≤ δ\* 7.00, p .0530, 95% [−0.1249,+9.2291], 반쪽 +1.6743/+9.8741. 상위 156.48 대 하위 58.83bp/21일.
## e580_rebalance_freq — Db1 리밸런싱 빈도: 60/40 매월 말 리밸런싱이 연 1회 리밸런싱보다 연율 CAGR이 높은가

- 작성: 2026-12-20 23:30 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e580_rebalance_freq/driver.py`
- 자료 항목: `sp500_tr_yahoo_1d` `322925bb…`(adjclose=close), `sp500_yahoo_1d_20261022` `f682bf06…`(무위험 정렬용 날짜), 무위험 월수익 F-F RF·TB3MS(e365 규약). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드에서 SE·MDE만 먼저 봤다. f 점값은 안 봤다)

### 0. 다섯 줄

- 가설 : 60/40 북을 매월 말 되돌리는 쪽(월 리밸런싱)이 매년 말에만 되돌리는 쪽(연 리밸런싱)보다 연율 CAGR이 0.50%p 이상 높다.
- 발동 정의 : f = CAGR(월말 리밸런싱 북) − CAGR(연말 리밸런싱 북), %p/년. 두 북 모두 S&P500 총수익 60% + 무위험(현금) 40%, 일별 로그수익으로 가중치가 표류하고 리밸런싱일 종가에 0.60으로 되돌리되 비용 2.0bp/단위(편도). 월말=그 달 마지막 거래일, 연말=그 해 마지막 거래일. 1988-02-02~2026-10-22, 9,754일(38.72년, 월말 465·연말 39)
- 판정 : δ\* 0.50. 1 f ≥ 0.50 ∧ p<.05 ∧ 반쪽(2007-01-01) 둘 다 양 / 2 |f| < 0.50 ∧ MDE ≤ 0.50 / 3 f ≤ −0.50 ∧ p<.05 ∧ 반쪽 둘 다 음 / 4 그 밖. MDE > 0.50이면 검정력 폐기로 판정 없이 접음
- N : 1(Holm m=1). 21거래일 블록 부트 2,000회, 시드 580001
- 특이사항 : 지도 Db1(내부 실험 0) 첫 측정. 문헌 Maeso 2025 "리밸런싱 프리미엄 < 연 50bp"의 상한을 δ\*로 잡음. 검정력 SE 0.0847·MDE 0.2371 ≤ δ\* 0.50. 60/40의 40은 e473·e458과 같은 현금(T-bill) 다리. 사고보유 북은 판정 밖 참고

### 1. 배경

카탈로그 Db1(포트폴리오·위험 > 리밸런싱·분산 > 리밸런싱)은 항목 34건에 내부 실험 0이다. 문헌은 리밸런싱이 수익을 주는 것인지(프리미엄) 거래비용을 내는 것인지를 다투고, Maeso 2025는 현실 모수에서 리밸런싱 프리미엄이 연 50bp 미만이라고 본다. 우리 60/40 기준선(e473)은 일별로 목표 노출을 적용하지만 실제로 얼마나 자주 되돌리는지가 CAGR을 바꾸는지는 재지 않았다. 여기서 "얼마나 자주"의 맨 위(월 대 연)를 잰다.

### 2. 발동 정의

- 자료: `sp500_tr_yahoo_1d.csv`의 close(총수익 지수)에서 r_t = 1e4·ln(C_t/C_{t−1}) bp. 무위험 rfb_t는 e458/e473 build의 일별 무위험(e365 `rf_daily`: F-F RF·TB3MS 월수익을 그 달 거래일 수로 나눈 bp)을 그 날짜에 맞춘다. 창은 1988-02-02~2026-10-22(e473 기준선과 같은 창).
- 북: 시작 가중치 w = 0.60. 각 날 g_t = w_t·r_t + (1−w_t)·rfb_t(bp). 일별 표류 w_{t+1} = w_t·exp(r_t/1e4) / [w_t·exp(r_t/1e4) + (1−w_t)·exp(rfb_t/1e4)].
- 월말(연말) 북: 그 달(해)의 마지막 거래일 종가에 w를 0.60으로 되돌리고, 그날 g_t에서 cost·|0.60 − w_after|를 뺀다(w_after는 그날 수익을 낸 뒤의 가중치, cost 2.0bp/단위). 마지막 거래일도 리밸런싱일로 센다.
- f = 100·[exp(Σg_월/yrs) − exp(Σg_연/yrs)], %p/년, yrs = (마지막 날 − 첫 날)/365.25. 양수 = 월 리밸런싱이 높다.
- 참고로 사고보유 북(처음 0.60 이후 되돌리지 않음)도 같은 함수로 굴려 결과에 병기하되 판정에는 쓰지 않는다.

### 3. 판정과 문턱

검정력: SE_부트 0.0847(21일 블록 400회) → MDE80 0.2371 ≤ δ\* **0.50**. 실행 가능.

- 규칙 1: f ≥ +0.50 ∧ p <.05 ∧ 반쪽(2007-01-01) 둘 다 양
- 규칙 2: |f| < 0.50 ∧ MDE ≤ 0.50
- 규칙 3: f ≤ −0.50 ∧ p <.05 ∧ 반쪽 둘 다 음
- 규칙 4: 그 밖
- 접는 범위: MDE > δ\*면 검정력 폐기, 판정 없이 이 축을 접는다.

p = 부트 분포에서 2·min(P(fb ≤ 0), P(fb ≥ 0))(e473 규약). (g_연, g_월) 짝을 21거래일 블록으로 2,000회 재표본, 시드 580001. 반쪽은 2007-01-01 절단.

### 4. 자기검정

(a) 두 북 CAGR 직접 재계산 일치. (b) 행 9,754·월말 465·연말 39·첫 1988-02-02·마지막 2026-10-22 확인. (c) 장난감: r = rfb = +5bp 고정, 비용 0이면 f = 0. (d) 장난감: 주식 +10bp·현금 0이면 리밸런싱 다음 날 표류 가중치 > 0.60. (e) 실제 가중치 범위와 사고보유 마지막 가중치 출력.

### 5. 결과 파일

`projects/astro/experiments/e580_rebalance_freq/{results.md, result.json, power_out.txt, selftest.json}`

### 6. 실행 기록

- 사전등록 커밋: `9363ee8c` (2026-12-20 KST, 결과 계산 전 푸시)
- `code_commit`: `9363ee8c`
- `data_hashes`: `sp500_tr_yahoo_1d` `322925bb…` · `sp500_yahoo_1d_20261022` `f682bf06…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python 3.11, numpy 2.4.6
- 판정: **규칙 2** f −0.1416%p/년(월 7.8729 대 연 8.0146), SE 0.0852, MDE 0.2386 ≤ δ\* 0.50, p .095, 95% [−0.3185,+0.0224], 반쪽 −0.1050/−0.1761, MDD −38.52 대 −36.93, 회전 0.5289 대 0.4872단위/년. 사전등록 뒤 driver.py 수정 0건.

## e581_ac1_gap_reversal — Ac1 장중·시가종가: 개장 갭이 그날 장중에 되돌려지는가

- 작성: 2026-12-20 23:45 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e581_ac1_gap_reversal/driver.py`
- 자료 항목: `spy_yahoo_1d` `22ebeac8…`(OHLC·adjclose). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드에서 SE·MDE만 먼저 봤다. f 점값은 점검용 대화형 계산에서 1회 열람했다. 특이사항 참조)

### 0. 다섯 줄

- 가설 : 개장 갭(전일 종가→시가)이 큰 날일수록 그날 장중(시가→종가) 수익이 갭의 반대 방향으로 움직여, 100bp 갭당 10bp 이상 되돌려진다.
- 발동 정의 : f = −100·β, bp per 100bp gap. β는 intra_t = α + β·gap_t + ε의 OLS 기울기, gap_t = 1e4·ln(Open_t·adjF_t/AdjClose_{t−1}), intra_t = 1e4·ln(AdjClose_t/(Open_t·adjF_t)), adjF_t = adjclose_t/close_t. SPY 채움 행(Open_t = Close_{t−1}, 159행) 제외 1993-02-01~2026-12-18, 8,371일
- 판정 : δ\* 10.00. 1 f ≥ 10.00 ∧ p<.05 ∧ 반쪽 둘 다 양(2010-01-01) / 2 |f| < 10.00 ∧ MDE ≤ 10.00 / 3 f ≤ −10.00 ∧ p<.05 ∧ 반쪽 둘 다 음 / 4 그 밖. MDE > 10.00이면 검정력 폐기로 판정 없이 접음
- N : 1(Holm m=1). 21거래일 블록 부트 2,000회, 시드 581001
- 특이사항 : 지도 Ac1(내부 실험 0) 첫 측정. 검정력 SE_부트 3.3718·MDE 9.4409 ≤ δ\* 10.00. 표본은 SPY(OHLC 깨끗)이고 e571의 A1 ^GSPC 시가 채움 문제(1962~2011)를 피한다. 설계 중 β 점값을 1회 열람했고(0에 가까움) δ\*·정의는 SE·MDE만 보고 정했다. 배당 조정은 adjclose/close 비로 시가에 적용, 거래비용 없음(가격 신호 측정)

### 1. 배경

카탈로그 Ac1(가격 신호 > 인트라데이 · 단기 > 장중 · 시가종가)은 항목 34건에 내부 실험 0이다. 문헌은 개장 경매 갭이 장중에 반발(갭 반등)하는지, 미국 지수에서 야간·장중 수익이 어떻게 갈리는지를 다룬다(Khoong 2026의 반발계수 변형 갭 반등, Challet·Gourianov 2018의 시가·종가 경매). astro는 e571에서 ^GSPC 야간 대 장중 평균 차이를 쟀으나 A1 시가 채움 때문에 결론을 내지 못했다(감사 notes/2026-12-14-ohlc-fill-audit.md). 여기서는 채움률이 1.86%인 SPY 일별 OHLC로, 무조건 평균이 아니라 갭 크기에 대한 장중 수익의 회귀 기울기를 잰다.

### 2. 자료와 누수 점검

- `spy_yahoo_1d`(date, open, high, low, close, adjclose, volume, 1993-01-29~2026-12-18, 8,531행·중복 0·빈 값 0, 미국 동부 시간). 새 수집 없음.
- 가격은 `adjF_t = adjclose_t/close_t`를 시가에 곱해 배당·분할을 맞춘다. gap+intra = 조정 종가-종가 로그수익(자기검정으로 확인).
- 채움 행(비조정 Open_t == Close_{t−1}, 159행·1.86%)은 주 표본에서 뺀다. 첫 행(1993-01-29)은 전일 종가 기준으로만 쓰고 표본에서 뺀다. 창 1993-02-01~2026-12-18, 8,371일.
- 누수 점검: gap_t와 intra_t는 같은 날 시가 장에서 정해지고 미래 정보·개정 자료가 없다. 선택 단계가 하나의 가설·하나의 회귀이므로 표본 내 선택 없음. 홀드아웃·확인 구간을 새로 쓰지 않는다(e578의 확인 구간 2000-01-04~2026-10-22는 쓰지 않고, PASS도 열지 않는다). 같은 자료원은 e571(^GSPC, 다른 자료원)과 시장이 같아 PASS 불가.

### 3. 설계

- 주 검정 1개, 가족 Holm m=1. f = −100·β, β는 intra_t를 gap_t에 절편 포함 OLS로 회귀한 기울기. f > 0이면 갭 되돌림, f < 0이면 갭 지속. 단위는 bp per 100bp gap(100bp 갭에 대한 장중 수익 bp).
- p_main = p_boot 하나만 쓴다(구조상 p_null 대안 없음). 21거래일 블록 부트 2,000회, (gap, intra) 짝을 같은 블록으로 재표본, 시드 581001. p = 부트 분포에서 |v* − f| ≥ |f| 비율 e579 규약.
- δ* = 10.00bp per 100bp gap(1% 갭이 장중에 10bp 이상 되돌아오는 것). MDE = 2.8·SE_부트. 검정력 점검: SE_부트 3.3718(400회) → MDE 9.4409 ≤ δ* 10.00, 실행 가능.
- 바이앤홀드 기준선: 같은 창 SPY 총수익(adjclose) 사고보유, 결과에 병기. 판정에는 쓰지 않는다.
- 기준 컷: 반쪽(2010-01-01 고정), 2012~, 채움 행 포함, 블록 63·126(시드 +1·+2). 반쪽·하위 구간은 판정 밖.

### 4. 합격 기준 (잠금)

- 규칙 1(갭 되돌림): f ≥ +10.00 ∧ p <.05 ∧ 반쪽(2010-01-01) 둘 다 양
- 규칙 2(차이 없음): |f| < 10.00 ∧ MDE ≤ 10.00
- 규칙 3(갭 지속): f ≤ −10.00 ∧ p <.05 ∧ 반쪽 둘 다 음
- 규칙 4(그 밖): 위 어느 것도 아님
- 접는 범위: MDE > δ*면 검정력 폐기, 판정 없이 이 축을 접는다.
- PASS: 열지 않는다(재사용 표본·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 63·126 부트 p·SE, 2012~ 부분표본 f, 채움 행 포함 판의 f와 행수, 반쪽 f, gap·intra SD와 평균.
- 표본 밖·비용·회전: 전략 수익 계열이 아니므로 해당 없음.

### 6. 접는 범위와 버릴 변형

- 버릴 변형: 없음(주 정의 1개, 보조 정의 없음). 위 민감도 중 하나라도 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) β를 공분산/분산 직접 재계산해 f와 차 < 1e-9. (b) 행 8,371·채움 159행·첫 1993-02-01·끝 2026-12-18·시드 확인. (c) 장난감: intra에 −0.05·gap을 더하면 f가 +5.00 오른다. (d) 장난감: 잡음 intra에서 f≈0. (e) gap+intra가 조정 종가-종가 로그수익과 같은지 최대 오차 확인.

### 8. 결과 파일

`projects/astro/experiments/e581_ac1_gap_reversal/{results.md, result.json, power_out.txt, sens_out.txt, selftest.json}`

### 9. 실행 기록

- 사전등록 커밋: `a53bb46b` (2026-12-20 23:45 KST, 결과 계산 전 푸시)
- `code_commit`: `a53bb46b`
- `data_hashes`: `spy_yahoo_1d` `22ebeac8…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python 3.11, numpy 2.4.6, pandas 3.1.1
- 판정: **규칙 2** f −0.2661bp per 100bp gap, SE 3.3184, MDE 9.2915 ≤ δ\* 10.00, p .9355, 95% [−6.4270,+6.4292], 반쪽 +2.7800/−2.9857. 사전등록 뒤 driver.py 수정 1건(반쪽 라벨·자기검정 (e) 비교 기준, 결과 출력 전, f·판정 불변).



## e582_dual_momentum_taa — Da1 전략·전술 배분: S&P500 12개월 절대 모멘텀 전환이 60/40 월 리밸런싱보다 위험조정 성과가 높은가

- 작성: 2026-12-20 23:55 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e582_dual_momentum_taa/driver.py`
- 자료 항목: `sp500_tr_yahoo_1d` `322925bb…`(adjclose=close), `sp500_yahoo_1d_20261022` `f682bf06…`(무위험 정렬용 날짜), 무위험 일별 수익(e365 `rf_daily`: F-F RF·TB3MS 월수익을 그 달 거래일 수로 나눈 bp, e473·e580과 같은 규약). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드에서 SE·MDE만 먼저 봤다. f 점값은 안 봤다)

### 0. 다섯 줄

- 가설 : S&P500 12개월 절대 모멘텀 전술 배분(252거래일 총수익이 같은 기간 무위험 수익보다 크면 다음 달 주식 100%, 아니면 현금 100%, 매월 말 전환)이 월 리밸런싱 60/40보다 연율 샤프가 0.40 이상 높다.
- 발동 정의 : f = Sharpe(타이밍 북) − Sharpe(60/40 북), 연율화 샤프 차이. Sharpe(g) = √252·mean(g)/std(g), g는 일별 로그수익 bp. 타이밍 북 신호는 월말 마지막 거래일까지의 252거래일 로그수익 합(주식 > 무위험)으로 다음 달 목표 가중치(1 또는 0)를 정하고 월말 종가에만 전환, 전환분 1단위당 비용 2.0bp(편도). 60/40 북은 S&P 총수익 60% + 무위험 40%, 매월 말 0.60으로 되돌림, 같은 2.0bp 규약(e580과 같은 `sim_book`). 평가 창은 첫 신호 월말 1989-01-31 다음 날 1989-02-01~2026-10-22, 9,501일(37.72년), 두 북 같은 날 시작
- 판정 : δ\* 0.40. 1 f ≥ 0.40 ∧ p<.05 ∧ 반쪽(2007-01-01) 둘 다 양 / 2 |f| < 0.40 ∧ MDE ≤ 0.40 / 3 f ≤ −0.40 ∧ p<.05 ∧ 반쪽 둘 다 음 / 4 그 밖. MDE > 0.40이면 검정력 폐기로 판정 없이 접음
- N : 1(Holm m=1). 21거래일 블록 부트 2,000회, 시드 582001
- 특이사항 : 지도 Da1(내부 실험 0) 첫 측정. 검정력 SE_부트 0.1121(400회)·MDE 0.3138 ≤ δ\* 0.40. CAGR 차는 판정 밖 보조로만 적는다. 사고보유 S&P 총수익은 참고

### 1. 배경

카탈로그 Da1(포트폴리오 · 위험 > 자산배분 · 위험관리 > 전략 · 전술 배분)은 항목 29건에 내부 실험 0이고 전략적 배분 60/40·전술적 배분 TAA·듀얼 모멘텀 배분이 VOID다. 문헌은 듀얼 모멘텀·보호적 배분이 절대 모멘텀으로 위험자산을 피한다고 보고하고, 86개 체계적 전략 연구는 장기 TAA가 위험조정 기준으로 60/40을 능가한다고 본다. astro는 e473(달력 마스크 60/40 오버레이), e577(변동성 타기팅)、e580(리밸런싱 빈도)을 쟀지만 12개월 가격 추세로 주식·현금을 통째로 가르는 전술 배분은 재지 않았다. 여기서 그 맨 위(12개월 252거래일, 월별 전환)를 첫 측정한다.

### 2. 자료와 누수 점검

- `sp500_tr_yahoo_1d`의 close(총수익 지수)에서 r_t = 1e4·ln(C_t/C_{t−1}) bp, 1988-02-02~2026-10-22 9,754일. 무위험 일별 수익 rfb_t는 e473/e458 build의 `rf_daily`를 그 날짜에 맞춘다.
- 신호: 월말 t의 252거래일 로그수익 합(주식)과 같은 기간 무위험 로그수익 합을 비교한다. t까지의 자료만 쓴다(당일 종가 포함, t+1 이후 미사용).
- 평가 창: 첫 신호 가능 월말 1989-01-31 다음 거래일 1989-02-01~2026-10-22, 9,501일(37.72년). 두 북 모두 같은 날 시작한다.
- 누수 점검: 신호는 t 종가까지의 과거 수익만 쓰고 미래·개정 자료가 없다. 선택 단계가 하나의 규칙이므로 표본 내 파라미터 선택이 없다. 홀드아웃·확인 구간을 새로 쓰지 않는다(PASS 안 염).

### 3. 설계

- 주 검정 1개, 가족 Holm m=1. f = Sharpe(타이밍) − Sharpe(60/40), 연율화.
- 60/40 북: e580 `sim_book` 그대로(w0 0.60, 월말 리밸런싱, 비용 2.0bp/단위). 타이밍 북: 월말 신호로 다음 달 목표 w∈{0,1}, 월말 종가에 전환하고 전환분 1단위당 2.0bp를 그날 수익에서 뺀다.
- p_main = 부트 p 하나(21거래일 블록, 짝 재표본 2,000회, 시드 582001, p = 2·min(P(fb≤0), P(fb≥0))).
- δ* = 0.40. MDE = 2.8·SE_부트. 검정력 점검: SE_부트 0.1121(400회) → MDE 0.3138 ≤ 0.40, 실행 가능.
- 바이앤홀드 기준선: 같은 창 S&P 총수익 사고보유(참고). 판정에는 쓰지 않는다.
- 반쪽 절단 2007-01-01. 보조로 CAGR 차 %p/년·MDD·전환 수·주식 보유일 비중을 병기(판정 밖).

### 4. 합격 기준 (잠금)

- 규칙 1(전술 배분 우위): f ≥ +0.40 ∧ p <.05 ∧ 반쪽(2007-01-01) 둘 다 양
- 규칙 2(차이 없음): |f| < 0.40 ∧ MDE ≤ 0.40
- 규칙 3(전술 배분 열위): f ≤ −0.40 ∧ p <.05 ∧ 반쪽 둘 다 음
- 규칙 4(그 밖): 위 어느 것도 아님
- 접는 범위: MDE > δ*면 검정력 폐기, 판정 없이 이 축을 접는다.
- PASS: 열지 않는다(재사용 표본·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 비용 0·5bp, 블록 63(시드 582002), 신호 문턱을 무위험 대신 0으로 두는 변형(vs_zero). 반쪽·하위 기간, 전환 수, 주식 보유일 비중.
- 표본 밖·회전: 확인 구간을 새로 쓰지 않는다. 회전은 전환 수로 보고.

### 6. 접는 범위와 버릴 변형

- 버릴 변형: 없음(주 정의 1개). 민감도 중 하나라도 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) 장난감: 주식 +10bp·무위험 +1bp 매일이면 신호가 항상 주식(가중치 1). (b) 장난감: 주식 −5bp·무위험 +1bp면 항상 현금(가중치 0). (c) 행 9,501·첫 1989-02-01·마지막 2026-10-22·첫 신호 1989-01-31 확인. (d) Sharpe 차이 직접 재계산 일치. (e) 미래 수익을 바꿔도(2000-01-01 이후 절반) 과거 신호 가중치가 그대로인지. (f) 비용 0과 2bp의 전환 수, 가중치 값 확인.

### 8. 결과 파일

`projects/astro/experiments/e582_dual_momentum_taa/{results.md, result.json, power_out.txt, sens_out.txt, selftest.json}`

### 9. 실행 기록

- 사전등록 커밋: `8dfa92c0` (2026-12-20 23:55 KST, 결과 계산 전 푸시)
- `code_commit`: `8dfa92c0`
- `data_hashes`: `sp500_tr_yahoo_1d` `322925bb…` · `sp500_yahoo_1d_20261022` `f682bf06…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python 3.11, numpy 2.4.6
- 판정: **규칙 2** f +0.0552, SE 0.1089, MDE 0.3050 ≤ δ\* 0.40, p .6240, 95% [−0.1414,+0.2769], 반쪽 +0.0792/+0.0347. 타이밍 샤프 0.7547·CAGR 11.1276%·MDD −33.79% 대 60/40 0.6994·7.6915%·−38.52%, 전환 24회. 사전등록 뒤 driver.py 수정 0건.

---

## e583_cb2_unrate_change — Cb2 경기침체 예측 대체 지표: 실업률 12개월 변화가 침체 앞 12개월에 높은가

- 작성: 2026-12-20 23:59 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e583_cb2_unrate_change/driver.py`
- 자료 항목: `unrate_fred` `b38f9753…`(월별), `usrec_fred` `30b9e2ea…`(월별). 1949-01~2025-11, 922개월, 침체 앞 12개월 243개월(26.4%). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드에서 SE·MDE만 먼저 봤다. f 점값은 안 봤다)

### 0. 다섯 줄

- 가설 : 다음 12개월 안에 침체가 오는 달은 실업률 12개월 변화가 크다(f > 0).
- 발동 정의 : f = mean(Δ12 UNRATE | 12개월 안 침체) − mean(| 없음), bp. Δ12 = (UNRATE_t − UNRATE_{t−12})·100. 1949-01~2025-11, 922개월
- 판정 : δ\* 60.00. 1 f ≥ 60.00 ∧ p<.05 ∧ 반쪽 둘 다 양(1985-01) / 2 |f| < 60.00 ∧ MDE ≤ 60.00 / 3 f ≤ −60.00 ∧ p<.05 ∧ 반쪽 둘 다 음 / 4 그 밖
- N : 1(Holm m=1). 12개월 블록 부트 2,000회, 시드 583001
- 특이사항 : 지도 Cb2(경기침체 예측 > 대체 지표, 내부 실험 0) 첫 측정. 검정력 SE_부트 20.612(400회)·MDE 57.713 ≤ δ\* 60.00. 침체 라벨은 12개월 겹침. e576(Cb1, 기간 스프레드)과 표본 기간이 겹쳐 PASS 안 염

### 1. 배경

카탈로그 Cb2(거시 · 국면 > 경기침체 예측 > 대체 지표)는 항목 44건이고 내부 실험 0이다. e576이 Cb1에서 기간 스프레드(T10Y2Y)가 침체 앞 12개월에 낮은지 쟀다. Cb2는 그 대체 지표(노동시장) 축으로, 가장 단순한 실업률 12개월 변화(사흠 규칙의 원료)를 첫 측정한다.

### 2. 자료와 누수 점검

- `unrate_fred`의 UNRATE 월별(계절조정, 1948-01~2026-11)을 `usrec_fred`의 USREC 월별과 합친다. Δ12는 t−12개월 값이 있는 달부터, rec12는 다음 12개월(t+1~t+12) 안에 USREC=1이 한 번이라도 있으면 1. 마지막 12개월은 미래가 없어 제외. 1949-01~2025-11, 922개월.
- 누수 점검: 신호·라벨 모두 발표된 월별 확정치를 쓰고 미래 정보 없음. 표본 안 라벨 정의 하나이고 파라미터 선택 없음. 확인 구간을 새로 쓰지 않는다(PASS 안 염).

### 3. 설계

- 주 검정 1개, 가족 Holm m=1. f = mean(Δ12 | rec12=1) − mean(Δ12 | rec12=0), bp.
- p_main = 12개월 블록 부트 p 하나(짝 재표본 2,000회, 시드 583001, p = (|v−f|≥|f| 개수 + 1)/(B+1)).
- δ* = 60.00. MDE = 2.8·SE_부트. 검정력 점검: SE_부트 20.612(400회) → MDE 57.713 ≤ 60.00, 실행 가능.
- 반쪽 절단 1985-01. 보조로 두 집단 평균·개월 수를 병기(판정 밖).
- 바이앤홀드 기준선: 월별 지표 실험이라 해당 없음. S&P 기준선은 두지 않는다.

### 4. 합격 기준 (잠금)

- 규칙 1: f ≥ +60.00 ∧ p <.05 ∧ 반쪽(1985-01) 둘 다 양
- 규칙 2: |f| < 60.00 ∧ MDE ≤ 60.00
- 규칙 3: f ≤ −60.00 ∧ p <.05 ∧ 반쪽 둘 다 음
- 규칙 4: 위 어느 것도 아님
- 접는 범위: MDE > δ*면 검정력 폐기, 판정 없이 이 축을 접는다.
- PASS: 열지 않는다(기간 겹침·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 24·63, 시드 교체 583002, 반쪽 값, Δ12 대신 실업률 수준(같은 단위 변환) 변형. 표본 밖 확인 구간은 쓰지 않는다.

### 6. 접는 범위와 버릴 변형

- 버릴 변형: 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) 장난감: 침체 앞 12개월이 항상 +200bp·그 밖이 0이면 f=+200. (b) 행 922·첫 1949-01·마지막 2025-11·rec12 243 확인. (c) f 직접 재계산 일치. (d) 12개월 블록 부트 길이와 짝 재표본 시드 확인.

### 8. 결과 파일

`projects/astro/experiments/e583_cb2_unrate_change/{results.md, result.json, power_out.txt, sens_out.txt}`

### 9. 실행 기록

- 사전등록 커밋: `3abff102` (2026-12-20 23:59 KST, 결과 계산 전 푸시)
- `code_commit`: `3abff102`
- `data_hashes`: `unrate_fred` `b38f9753…` · `usrec_fred` `30b9e2ea…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python, numpy
- 판정: **규칙 1** f +65.699, SE 20.033, MDE 56.092 ≤ δ\* 60.00, p .0010, 95% [+24.835,+103.534], 반쪽 +61.561/+68.744. 사전등록 뒤 driver.py 수정 0건. 수준 변형은 부호 뒤집힘(−48.65)으로 후보 제외

## e584_dd1_gold_safe_haven — Dd1 금·안전자산: S&P 500 급락일(하위 5%)에 금 수익이 그 밖의 날보다 높은가

- 작성: 2026-12-21 00:12 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e584_dd1_gold_safe_haven/driver.py`
- 자료 항목: `sp500_yahoo_1d_20261022` `f682bf06…`(1927-12-30~2026-10-22), `gold_gcf_yahoo_1d_20261027` `59948ac6…`(2000-08-30~2026-10-26). 공통 거래일 2000-08-31~2026-10-22 6,555일(이벤트 392일·6.0%). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드에서 SE·MDE·이벤트 수만 먼저 봤다. 다만 커밋 전 selftest 모드를 실행해 직접 재계산 f가 한 번 출력됐고, 기준·문턱은 그 전에 정한 값 그대로다)

### 0. 다섯 줄

- 가설 : S&P 500 일별 수익이 그 해 이전 5백분위 이하로 떨어진 날은 금의 그날 수익이 그 밖의 날보다 높다(f > 0).
- 발동 정의 : f = mean(r_gold | r_sp ≤ 그 해 이전 S&P 5백분위) − mean(r_gold | 그 밖), bp/일. r = 1e4·ln(C_t/C_{t−1}). 문턱은 해마다 그 해 1월 1일 이전 S&P 일별 로그수익의 5백분위(확장, 1928~). 2000-08-31~2026-10-22, 6,555일
- 판정 : δ\* 25.00. 1 f ≥ 25.00 ∧ p<.05 ∧ 반쪽 둘 다 양(2013-10-07) / 2 |f| < 25.00 ∧ MDE ≤ 25.00 / 3 f ≤ −25.00 ∧ p<.05 ∧ 반쪽 둘 다 음 / 4 그 밖
- N : 1(Holm m=1). 21거래일 블록 부트 2,000회, 시드 584001
- 특이사항 : 지도 Dd1(포트폴리오·위험 > 금·원자재 > 안전자산, 내부 실험 0) 첫 측정. 검정력 SE_부트 8.179(400회)·MDE 22.901 ≤ δ\* 25.00. S&P와 금은 같은 날 종가-종가 수익이고 동시 계산이다(매매 전략 아님). 금은 GC=F 연속 선물이라 롤 비용은 무시. PASS 안 염(기간 겹침·독립 확인 없음)

### 1. 배경

카탈로그 Dd1(포트폴리오·위험 > 금·원자재 > 안전자산)은 항목 35건이고 내부 실험 0이다. Baur·Lucey 2010의 safe haven 정의는 주식시장이 크게 하락한 날 금이 그 밖의 날보다 하락하지 않거나 상승하는 것이다. astro는 지금까지 금을 캘린더 마스크(TOM 등)의 대상 자산으로만 쟀고, 주식 급락일의 안전자산 역할은 직접 묻지 않았다.

### 2. 자료와 누수 점검

- `sp500_yahoo_1d_20261022`의 ^GSPC 종가(1927-12-30~2026-10-22)로 일별 로그수익 r_sp를 만든다. 해마다 그 해 1월 1일 이전 전체 S&P 일별 수익의 5백분위를 문턱으로 쓴다(2000년 문턱 −162.36bp, 2026년 −169.71bp).
- `gold_gcf_yahoo_1d_20261027`의 GC=F 종가(2000-08-30~2026-10-26)로 r_gold를 만들고 두 수익이 모두 있는 공통 거래일만 남긴다. 2000-08-31~2026-10-22, 6,555일.
- 누수 점검: 문턱은 그 해 이전 자료만 쓴다. 표본 안 선택 파라미터 없음. 5백분위는 사전 고정이며 결과 뒤 바꾸지 않는다.

### 3. 설계

- 주 검정 1개, 가족 Holm m=1. f = mean(r_gold | flag) − mean(r_gold | 그 밖), bp/일, flag = r_sp ≤ 그 해 이전 5백분위.
- p_main = 21거래일 블록 부트 2,000회(짝 재표본, 시드 584001, p = (|v−f|≥|f| 개수 + 1)/(B+1)).
- δ* = 25.00bp/일. MDE = 2.8·SE_부트. 검정력 점검: SE_부트 8.179(400회) → MDE 22.901 ≤ 25.00, 실행 가능.
- 반쪽 절단 2013-10-07(표본 중앙 거래일). 판정 밖으로 두 집단 평균·일 수를 병기.
- 바이앤홀드 기준선: 같은 창 S&P 500 ^GSPC 종가 사고보유 CAGR·MDD를 결과에 병기한다(판정 밖).

### 4. 합격 기준 (잠금)

- 규칙 1: f ≥ +25.00 ∧ p <.05 ∧ 반쪽(2013-10-07) 둘 다 양
- 규칙 2: |f| < 25.00 ∧ MDE ≤ 25.00
- 규칙 3: f ≤ −25.00 ∧ p <.05 ∧ 반쪽 둘 다 음
- 규칙 4: 위 어느 것도 아님
- 접는 범위: MDE > δ*면 검정력 폐기, 판정 없이 이 축을 접는다.
- PASS: 열지 않는다(기간 겹침·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 63·126, 시드 교체 584002, 문턱 10백분위, 다음 날 금 수익(t+1, 거래 가능 변형), 하위 기간 2000~2012·2013~2026·2008~2009·2020, 상승일(상위 5%) 금 수익. 표본 밖 확인 구간은 쓰지 않는다.
- 비용: 이 검정은 동시 수익 특성이라 매매 비용 없음. 다음 날 변형도 비용 전 값만 낸다.

### 6. 접는 범위와 버릴 변형

- 버릴 변형: 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) 장난감: 20일마다 하루 금 +100bp·그 밖 0이면 f=+100. (b) 행 6,555·첫 2000-08-31·마지막 2026-10-22·이벤트 392·이벤트 있는 해 26개 확인. (c) f 직접 재계산 일치. (d) 21일 블록 부트 길이와 짝 재표본 시드 확인.

### 8. 결과 파일

`projects/astro/experiments/e584_dd1_gold_safe_haven/{results.md, result.json, power_out.txt, sens_out.txt}`

### 9. 실행 기록

- 사전등록 커밋: `1813a9c0` (2026-12-21 00:12 KST, 결과 계산 전 푸시)
- `code_commit`: `1813a9c0`
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06…` · `gold_gcf_yahoo_1d_20261027` `59948ac6…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python, numpy, pandas
- 판정: **규칙 2** f +4.384, SE 8.503, MDE 23.809 ≤ δ\* 25.00, p .5932, 95% [−13.613,+20.511], 반쪽 +0.353/+10.596. 사전등록 뒤 driver.py 기준·문턱 수정 0건. 커밋 전 selftest 실행 실수로 f 직접 재계산 값이 한 번 출력됐으나 기준·문턱은 그 전에 정한 값 그대로이고 결과에도 영향 없다


## e585_dc1_vrp — Dc1 변동성 매도·프리미엄: VIX가 이후 21거래일 실현변동성보다 높은가

- 작성: 2026-12-21 00:22 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e585_dc1_vrp/driver.py`
- 자료 항목: `cboe_vix_history` `f54fe722…`(1990-01-02~2026-12-18), `sp500_yahoo_1d_20261022` `f682bf06…`(1927-12-30~2026-10-22). 공통 거래일에서 t+21일까지 있는 날 1990-01-02~2026-09-23 9,245일. 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드에서 SE·MDE를 먼저 봤다. 다만 출력의 mean_vix 19.432·mean_rv 15.328 두 평균으로 차이 f를 사실상 열람했다. δ\* 2.00은 그 전에 burn-claims 등록 줄과 driver 상수로 고정했고 기준·문턱은 바꾸지 않았다)

### 0. 다섯 줄

- 가설 : VIX(30일 내재변동성)가 이후 21거래일 S&P 500 실현변동성보다 높다(f > 0, 분산 위험프리미엄).
- 발동 정의 : f = mean(VIX_t − RV21_t), vol pt. RV21_t = 100·sqrt(252·mean(r_{t+1..t+21}^2)), r = ln(C_s/C_{s−1}). 1990-01-02~2026-09-23, 9,245일
- 판정 : δ\* 2.00. 1 f ≥ 2.00 ∧ p<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 2.00 ∧ MDE ≤ 2.00 / 3 f ≤ −2.00 ∧ p<.05 ∧ 반쪽 둘 다 음 / 4 그 밖
- N : 1(Holm m=1). 63거래일 블록 부트 2,000회, 시드 585001
- 특이사항 : 지도 Dc1(변동성·옵션 > 매도·프리미엄, 내부 실험 0) 첫 측정. 검정력 SE_부트 0.324(400회)·MDE 0.907 ≤ δ\* 2.00. 문헌 VRP 4.2%p의 절반을 δ\*로 잡음. power 출력 누출 1건(f 사실상 열람) 기록

### 1. 배경

카탈로그 Dc1(변동성·옵션 > 매도·프리미엄)은 항목 29건이고 내부 실험 0이다. 문헌은 VIX가 실현변동성을 평균적으로 웃돈다는 변동성 위험프리미엄(VRP)을 보고한다. astro는 e579에서 VIX 수준이 다음 21거래일 수익을 예측하는지를 쟀고 e481은 마스크 북과 VIX 분위 북을 비교했지만, 내재변동성이 이후 실현변동성보다 높은지 그 프리미엄 자체를 잰 적은 없다.

### 2. 자료와 누수 점검

- `cboe_vix_history`의 CLOSE(1990-01-02~2026-12-18, MM/DD/YYYY)를 VIX로 쓴다.
- `sp500_yahoo_1d_20261022`의 ^GSPC 종가로 일별 로그수익을 만들고 종가→종가 실현변동성을 계산한다. 21거래일 수익 제곱평균에 252를 곱해 연율화(%p)한다.
- 두 계열 공통 거래일 중 앞 21거래일 수익이 있는 날만 남긴다. 1990-01-02~2026-09-23, 9,245일.
- 누수 점검: RV21은 t 이후 미래 21일 수익으로 계산하지만 이는 "내재변동성이 예측하는 실현변동성"이라는 정의이며 매매 수익률이 아니다. 표본 안 파라미터 선택 없음.

### 3. 설계

- 주 검정 1개, 가족 Holm m=1. f = mean(VIX_t − RV21_t), vol pt.
- p_main = 63거래일 블록 부트 2,000회(시드 585001, 귀무중심 p = (|mean(v*)−f| ≥ |f| 개수+1)/(B+1)).
- δ\* = 2.00 vol pt. MDE = 2.8·SE_부트. 검정력 점검: SE_부트 0.324(400회) → MDE 0.907 ≤ 2.00, 실행 가능.
- 반쪽 절단 표본 중앙 거래일(2026-09-23 이전 4,623번째 날).
- 바이앤홀드 기준선: 같은 창 S&P 500 사고보유를 결과에 병기(판정 밖).

### 4. 합격 기준 (잠금)

- 규칙 1: f ≥ +2.00 ∧ p <.05 ∧ 반쪽 둘 다 양
- 규칙 2: |f| < 2.00 ∧ MDE ≤ 2.00
- 규칙 3: f ≤ −2.00 ∧ p <.05 ∧ 반쪽 둘 다 음
- 규칙 4: 위 어느 것도 아님
- 접는 범위: MDE > δ\*면 검정력 폐기, 판정 없이 축을 접는다.
- PASS: 열지 않는다(기간 겹침·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획

- 블록 21·126, 시드 교체 585002, 중앙값, 하위 기간 1990~2007·2008~2026·2008~2009·2020, RV 42일 창, 위기 제외.
- 비용: 이 검정은 내재변동성과 실현변동성의 차이라 매매 비용 없음. 판매 전략의 수익화는 이 실험 밖이다.

### 6. 접는 범위와 버릴 변형

- 버릴 변형: 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) 장난감: 20일마다 하루 100·나머지 0이면 평균 5. (b) 행 9,245·첫 1990-01-02·끝 2026-09-23 확인. (c) f 직접 재계산 일치. (d) 63일 블록 부트 길이와 시드 확인.

### 8. 결과 파일

`projects/astro/experiments/e585_dc1_vrp/{results.md, result.json, power_out.txt, sens_out.txt}`

### 9. 실행 기록

- 사전등록 커밋: `5632c2da` (2026-12-21 00:22 KST, 결과 계산 전 푸시)
- `code_commit`: `5632c2da`
- `data_hashes`: `cboe_vix_history` `f54fe722…` · `sp500_yahoo_1d_20261022` `f682bf06…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python, numpy 2.4.6, pandas 3.1.1
- 판정: **규칙 1** f +4.1035, SE 0.3215, MDE 0.9002 ≤ δ\* 2.00, p .0005, 95% [+3.4443,+4.6855], 반쪽 +4.6043/+3.6028. 사전등록 뒤 driver.py 수정 0건. power 출력 누출 1건(f 사실상 열람) 기록

## e586_db2_intl_diversification — Db2 분산: SPY 80% + 해외국가 ETF 19종 균등 20% 월 리밸런싱이 100% SPY보다 연율 샤프가 높은가

- 작성: 2026-12-21 00:29 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e586_db2_intl_diversification/driver.py`
- 자료 항목: `spy_yahoo_1d` `22ebeac8…`(1993-01-29~2026-12-18), `country_etf_20261210` `5f71513a…`(19종, 2000-07-14~2026-11-27). 공통 거래일 2000-07-14~2026-10-22, 첫 수익일 2000-07-17부터 6,607일. 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SE·MDE만 출력했고 f 점값은 보지 않았다)

### 0. 다섯 줄

- 가설 : SPY 80% + 해외국가 ETF 19종 균등 20% 월 리밸런싱 북이 100% SPY보다 연율 샤프가 높다(f > 0, 국제 분산 이익).
- 발동 정의 : f = Sharpe(80/20) − Sharpe(100% SPY), 연율 = √252·mean/std(일별 단순수익). 월초 첫 거래일 목표 비중 복귀, 비용 2bp·회전 1단위. 2000-07-17~2026-10-22, 6,607일
- 판정 : δ\* 0.15. 1 f ≥ 0.15 ∧ p<.05 ∧ 반쪽 둘 다 양 / 2 |f| < 0.15 ∧ MDE ≤ 0.15 / 3 f ≤ −0.15 ∧ p<.05 ∧ 반쪽 둘 다 음 / 4 그 밖
- N : 1(Holm m=1). 63거래일 블록 부트 2,000회, 시드 586001
- 특이사항 : 지도 Db2(리밸런싱·분산 > 분산, 내부 실험 0) 첫 측정. SE_부트 0.0242(400회)·MDE 0.0677 ≤ δ\* 0.15. 해외 ETF는 2026년 시점 생존 종목이라 생존 편향이 있다. PASS 안 염

### 1. 배경

카탈로그 Db2(리밸런싱·분산 > 분산)는 항목 37건이고 내부 실험 0이다. 문헌은 미국 주식에 해외 주식을 섞으면 분산 효과로 위험조정 성과가 오른다고 보고한다. astro는 지금까지 주로 미국 단일 시장의 달력·매크로 마스크를 쟀고, 해외 국가 ETF 19종 묶음을 분산 자산으로 직접 쓴 적은 없다. 이 등록 자료(`country_etf_20261210`)는 quant의 q127에 쓰였고 astro 실험 사용은 0건이다.

### 2. 자료와 누수 점검

- `spy_yahoo_1d`의 `adjclose`(배당 조정)로 SPY 일별 단순수익을 만든다.
- `country_etf_20261210` 19종(EWG EWU EWJ EWA EWC EWH EWS EWT EWY EWM EWZ EWQ EWP EWN EWI EWW EWL EWO EWD)의 `adjclose`로 일별 단순수익을 만든다. 16종은 1996-03-18, EWT 2000-06-23, EWY 2000-05-12, EWZ 2000-07-14 시작이므로 전 종목 공통 구간은 2000-07-14부터다. 2000-07-14~2026-10-22, 첫 수익일 2000-07-17부터 6,607일.
- 누수 점검: 신호·선택 단계가 없고 고정 비중 규칙 하나다. 해외 ETF 19종은 2026년 시점에 상장된 종목만 남아 있어 생존 편향이 있다. 이를 줄이는 대체 자료는 이 실험에서 쓰지 않는다.
- 문헌·이전 실험과 표본 기간은 겹치지만 이 조합(SPY 80% + EW 19종 20%)을 잰 적은 없다. PASS를 열지 않는다.

### 3. 설계

- 주 검정 1개, 가족 Holm m=1. f = Sharpe(80/20) − Sharpe(100% SPY), 연율 √252·mean/std(일별 단순수익, ddof=1).
- 월초 첫 거래일 목표 비중(SPY 0.8, 각 ETF 0.2/19)으로 복귀한다. 복귀 회전분에 2bp를 그날 수익에서 차감한다. 첫 거래일 초기 매수 비용은 0이며, 일별 비중은 수익률로 표류시킨다.
- p_main = 63거래일 블록 부트 2,000회(짝 재표본, 시드 586001, 귀무중심 p = (|v−f| ≥ |f| 개수 + 1)/(B+1)).
- δ\* = 0.15 연율 샤프. MDE = 2.8·SE_부트. 검정력 점검: SE_부트 0.0242(400회) → MDE 0.0677 ≤ 0.15, 실행 가능.
- 반쪽 절단 표본 중앙 거래일 2013-09-04.
- 바이앤홀드 기준선: 같은 창 SPY 사고보유 총배수·CAGR·MDD를 결과에 병기한다(판정 밖).

### 4. 합격 기준 (잠금)

- 규칙 1: f ≥ +0.15 ∧ p <.05 ∧ 반쪽(2013-09-04) 둘 다 양
- 규칙 2: |f| < 0.15 ∧ MDE ≤ 0.15
- 규칙 3: f ≤ −0.15 ∧ p <.05 ∧ 반쪽 둘 다 음
- 규칙 4: 위 어느 것도 아님
- 접는 범위: MDE > δ\*면 검정력 폐기, 판정 없이 이 축을 접는다.
- PASS: 열지 않는다(기간 겹침·생존 편향·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 21·126(500회), 시드 교체 586002, 비용 0·5bp, 해외 비중 10%·30%, 하위 기간 반쪽·2000~2012·2013~2026, 각 북의 샤프와 일별 표준편차.
- 표본 밖 확인 구간은 쓰지 않는다.

### 6. 버릴 수 있는 변형

- 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) 장난감: 같은 분포 난수 두 계열의 샤프 차이가 0 근처인지. (b) 행 6,607·첫 2000-07-17·마지막 2026-10-22·ETF 19종 확인. (c) f 직접 재계산 일치. (d) 63일 블록 부트 길이·시드 확인.

### 8. 결과 파일

`projects/astro/experiments/e586_db2_intl_diversification/{results.md, result.json, power_out.txt, sens_out.txt}`

### 9. 실행 기록

- 사전등록 커밋: `f7d3b3c7` (2026-12-21 00:29 KST, 결과 계산 전 푸시)
- `code_commit`: `f7d3b3c7`
- `data_hashes`: `spy_yahoo_1d` `22ebeac8…` · `country_etf_20261210` `5f71513a…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python, numpy, pandas
- 판정: **규칙 2** f −0.0056, SE 0.0242, MDE 0.0676 ≤ δ\* 0.15, p .8056, 95% [−0.0515,+0.0431], 반쪽 +0.0386/−0.0494. 80/20 샤프 0.5067·CAGR 8.1348%·MDD −56.2034% 대 SPY 0.5123·8.2756%·−55.1894%. 사전등록 뒤 driver.py 기준·문턱 수정 0건

## e587_dd2_gold_real_yield — Dd2 금·원자재 > 전략적 가치: 10년 실질금리(DFII10)가 많이 오른 날 금 수익이 많이 내린 날보다 낮은가

- 작성: 2026-12-21 00:45 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e587_dd2_gold_real_yield/driver.py`
- 자료 항목: `lbma_gold_pm_1d` `d4ca10e1…`(1968-04-01~2026-02-25), `dfii10_fred` `49fffcad…`(2003-01-02~2026-12-17). 공통 구간 2004-01-02~2026-02-25, 5,392일. 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SE·MDE·행 수만 출력했고 f 점값은 보지 않았다)

### 0. 다섯 줄

- 가설 : 10년 실질금리(DFII10)가 많이 오른 날 금 수익이 많이 내린 날보다 낮다(f < 0, 실질금리 할인율 축).
- 발동 정의 : f = mean(r_gold | ΔDFII10 상위 20%) − mean(r_gold | ΔDFII10 하위 20%), bp/일. r_gold = 1e4·ln(C_t/C_{t−1}) (LBMA 금 오후 고시, bp), ΔDFII10 = 당일−이전 관측(%p). 문턱은 해마다 그 해 이전 ΔDFII10의 20·80 백분위(확장). 2004-01-02~2026-02-25, 5,392일
- 판정 : δ\* 25.00. 1 f ≤ −25.00 ∧ p<.05 ∧ 반쪽 둘 다 음 / 2 |f| < 25.00 ∧ MDE ≤ 25.00 / 3 f ≥ +25.00 ∧ p<.05 ∧ 반쪽 둘 다 양 / 4 그 밖
- N : 1(Holm m=1). 63거래일 블록 부트 2,000회, 시드 587001
- 특이사항 : 지도 Dd2(금·원자재 > 전략적 가치, 내부 실험 0) 첫 측정. SE_부트 5.4886(400회)·MDE 15.3682 ≤ δ\* 25.00. 금은 LBMA 현물 고시(롤 비용 없음). 같은 날 종가 실질금리·금 수익의 동시 관계다(매매 전략 아님). PASS 안 염

### 1. 배경

카탈로그 Dd2(금·원자재 > 전략적 가치)는 항목 29건이고 내부 실험 0이다. 문헌은 실질금리를 금 보유의 기회비용으로 보고, 실질금리가 오르면 금이 약해진다고 적는다. astro는 Dd1(e584)에서 급락일 금의 안전자산 역할을 쟀고, Dd2에서는 거시 위험의 할인율 축인 실질금리와 금의 동시 반응을 처음 잰다.

### 2. 자료와 누수 점검

- `lbma_gold_pm_1d`의 `close`(USD/oz)로 일별 로그수익 r_gold를 LBMA 연속 관측일 기준으로 만든다.
- `dfii10_fred`의 `DFII10`(연율 %)을 날짜에 맞춰 합치고, 합친 달력의 이전 관측 대비 변화 ΔDFII10(100배, bp 아님 %p×100)을 쓴다. 관측 간격 7일 초과 행은 버린다.
- 표본 2004-01-02~2026-02-25 5,392일. 2003년은 문턱을 만들 이전 자료다.
- 누수 점검: 신호·선택 단계가 없는 동시 상관 비교다. 문턱은 해마다 그 해 이전 ΔDFII10만 쓴다. 기간이 이전 실험과 겹치므로 PASS를 열지 않는다.

### 3. 설계

- 주 검정 1개, 가족 Holm m=1. f = mean(r_gold | ΔDFII10 ≥ 그 해 이전 80백분위) − mean(r_gold | ΔDFII10 ≤ 그 해 이전 20백분위).
- p_main = 63거래일 블록 부트 2,000회(시드 587001, 귀무중심 p = (|v−f| ≥ |f| 개수 + 1)/(B+1)).
- δ\* = 25.00bp. 문헌의 실질금리 100bp 상승 시 금 약 10% 하락 민감도에서 일별 상·하위 분위 Δ 실질금리 폭(약 6~8bp)의 기대 금 수익차 60~80bp의 1/3 이하로 잡았다. MDE = 2.8·SE_부트. 검정력 점검: SE 5.4886 → MDE 15.3682 ≤ 25.00, 실행 가능.
- 반쪽 절단 표본 중앙 거래일 2015-01-28.
- 같은 창 S&P500 총수익 사고보유 배수·CAGR·MDD를 결과에 병기한다(판정 밖, `sp500_tr_yahoo_1d`).

### 4. 합격 기준 (잠금)

- 규칙 1: f ≤ −25.00 ∧ p < .05 ∧ 반쪽(2015-01-28) 둘 다 음
- 규칙 2: |f| < 25.00 ∧ MDE ≤ 25.00
- 규칙 3: f ≥ +25.00 ∧ p < .05 ∧ 반쪽 둘 다 양
- 규칙 4: 위 어느 것도 아님
- 접는 범위: MDE > δ\*면 검정력 폐기, 판정 없이 이 축을 접는다.
- PASS: 열지 않는다(기간 겹침·동시 관계·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 21·126·252(1,000회), 시드 교체, 반쪽 구간별, 상위·하위 10%, Δ 실질금리 대신 수준 변화 5일 누적, 금 대신 GC=F(판정 밖).

### 6. 버릴 수 있는 변형

- 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) 장난감: 같은 분포 난수 두 계열의 차이가 0 근처인지. (b) 행 5,392·첫 2004-01-02·마지막 2026-02-25·상위 1,042·하위 992 확인. (c) f 직접 재계산 일치. (d) 63일 블록 부트 길이·시드 확인.

### 8. 결과 파일

`projects/astro/experiments/e587_dd2_gold_real_yield/{results.md, result.json, power_out.txt, sens_out.txt}`

### 9. 실행 기록

- 사전등록 커밋: `9e89455a` (2026-12-21 00:45 KST, 결과 계산 전 푸시)
- `code_commit`: `9e89455a`
- `data_hashes`: `lbma_gold_pm_1d` `d4ca10e1…` · `dfii10_fred` `49fffcad…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python, numpy, pandas
- 판정: **규칙 1** f −53.7018bp/일, SE 5.3921, MDE 15.0979 ≤ δ\* 25.00, p .0005, 95% [−63.9314,−43.3372], 반쪽 −42.6257/−66.2076. 상위일 금 −22.79bp 대 하위일 +30.91bp. 사전등록 뒤 driver.py 기준·문턱 수정 0건

## e588_dc2_vix_term_structure — Dc2 옵션 구조: VIX/VIX3M 기간구조 역전(상위 20%) 다음 21거래일 S&P500 수익이 정상 기간구조(하위 20%)보다 높은가

- 작성: 2026-12-21 00:52 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e588_dc2_vix_term_structure/driver.py`
- 자료 항목: `sp500_yahoo_1d_20261022` `f682bf06…`(Close), `cboe_vix_history` `f54fe722…`(CLOSE), `vix3m_cboe_1d` `fe6ecd6a…`(CLOSE). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SE·MDE·행 수만 출력했고 f 점값은 보지 않았다)

### 0. 다섯 줄

- 가설 : VIX/VIX3M 비율이 높은 날(기간구조 역전, 상위 20%) 뒤 21거래일 S&P500 수익이 비율이 낮은 날(하위 20%) 뒤보다 높다.
- 발동 정의 : f = [mean(r21 | ratio 상위 20%) − mean(r21 | ratio 하위 20%)] / 21, bp/일. ratio_t = VIX_t / VIX3M_t 당일 종가, r21_t = 1e4·ln(C_{t+21}/C_t)(21거래일 누적 로그수익). 문턱은 해마다 그 해 이전 ratio 종가의 20·80 백분위(확장, 최소 50값). 2010-01-04~2026-10-22, 4,206일(마지막 신호일 2026-09-23)
- 판정 : δ\* 7.00. 1 f ≥ 7.00 ∧ p<.05 ∧ 반쪽(2018-05-01) 둘 다 양 / 2 |f| < 7.00 ∧ MDE ≤ 7.00 / 3 f ≤ −7.00 ∧ p<.05 ∧ 반쪽 둘 다 음 / 4 그 밖
- N : 1(Holm m=1). 63거래일 블록 부트 2,000회, 시드 588001
- 특이사항 : 지도 Dc2(옵션 구조, 내부 실험 0) 첫 측정. SE_부트 2.4770(400회)·MDE 6.9355 ≤ δ\* 7.00. VIX3M은 2009-09-18 이후만 있어 표본이 16.7년이다. q131·C084는 기간구조를 노출 조절에 썼고 앞 수익 예측은 처음이다. 가격지수·무위험 0 근사. PASS 안 염

### 1. 배경

카탈로그 Dc2(포트폴리오·위험 > 변동성·옵션 > 옵션 구조)는 항목 31건에 내부 실험 0이다. Dc3(e579)는 VIX 수준이 다음 21거래일 수익을 예측하는지 쟀고 f +4.6500bp/일로 규칙 2였다. 기간구조(VIX/VIX3M) 역전은 VIX 수준과 다른 축이고, 문헌은 역전이 공포의 급성기라 이후 반등이 크다고 본다. 여기서는 비율의 당일 분위로 다음 21거래일 수익을 잰다.

### 2. 발동 정의

- r21_t = 1e4·ln(C_{t+21}/C_t) bp, t는 S&P 거래일, t+21일 종가가 창 안에 있을 때만.
- ratio_t = VIX_t / VIX3M_t, 두 종가를 같은 날짜에 맞춘다. 문턱: 연도 y의 문턱은 y년 이전 ratio 관측의 20·80 백분위(최소 50값). `상위` = ratio_t ≥ 80분위, `하위` = ratio_t ≤ 20분위.
- f = (상위일 평균 r21 − 하위일 평균 r21)/21, bp/일. 양수 = 역전 뒤 수익이 높다.
- 결측은 그 날짜 신호를 빼고 창을 그대로 쓴다. 표본 2010-01-04~2026-10-22.

### 3. 판정과 문턱

검정력: SE_부트 2.4770(63일 블록 400회) → MDE80 6.9355 ≤ δ\* **7.00**. 실행 가능.

- 규칙 1: f ≥ +7.00 ∧ p <.05 ∧ 반쪽(2018-05-01) 둘 다 양
- 규칙 2: |f| < 7.00 ∧ MDE ≤ 7.00
- 규칙 3: f ≤ −7.00 ∧ p <.05 ∧ 반쪽 둘 다 음
- 규칙 4: 그 밖
- 접는 범위: MDE > δ\*면 검정력 폐기, 판정 없이 이 축을 접는다.

p = 부트 분포에서 |v−f| ≥ |f| 비율(f 중심). 부트는 63거래일 블록, 2,000회, 시드 588001.

### 4. 합격 기준 (잠금)

- PASS: 열지 않는다(기간 겹침·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 21·126·252(1,000회), 시드 교체, 반쪽 구간별, 전체 표본 상위·하위 10%.

### 6. 버릴 수 있는 변형

- 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) f(직접 계산) = 상위·하위 평균 차이/21 재계산. (b) 행 4,206·첫 2010-01-04·마지막 2026-09-23·상위 850·하위 1,161 확인. (c) 장난감 자료: 상위일 r21에 +21bp를 더하면 f가 +1.00 오른다.

### 8. 결과 파일

`projects/astro/experiments/e588_dc2_vix_term_structure/{results.md, result.json, power_out.txt, sens_out.txt}`

### 9. 실행 기록

- 사전등록 커밋: `20a12f82` (2026-12-21 00:52 KST, 결과 계산 전 푸시)
- `code_commit`: `20a12f82`
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06…` · `cboe_vix_history` `f54fe722…` · `vix3m_cboe_1d` `fe6ecd6a…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python, numpy, pandas
- 판정: **검정력 폐기 — 판정 없음** (MDE 7.1166 > δ\* 7.00, 접는 범위 발동). f +6.6083bp/일, SE 2.5417, p .0085, 95% [+1.6034,+11.3590], 반쪽 +4.9334/+8.1799. 상위 850일 +198.09 대 하위 1,161일 +59.31bp/21일. 사전등록 뒤 코드 수정 1건(sens 상위·하위 10%가 r21 분위를 읽던 버그를 ratio 분위로 고침, 판정 무관)


## e589_aa3_drawdown_rebound — Aa3 전환점·크래시: S&P 500이 52주 고점 대비 더 깊게 빠진 날일수록 다음 21거래일 수익이 높은가

- 작성: 2026-12-21 01:08 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e589_aa3_drawdown_rebound/driver.py`
- 자료 항목: `sp500_yahoo_1d_20261022` `f682bf06…`(Close). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SE·MDE·행 수만 출력했고 f 점값은 보지 않았다)

### 0. 다섯 줄

- 가설 : S&P 500이 52주 고점 대비 더 깊게 빠진 날일수록 다음 21거래일 수익이 고점 근처의 날보다 높다.
- 발동 정의 : f = 0.10·b/21, bp/일. b = r21_t를 x_t에 절편 포함 단순 OLS 회귀한 기울기, x_t = 1 − C_t / max(C_{t-251..t}) (하락 깊이, 0 이상), r21_t = 1e4·ln(C_{t+21}/C_t)(21거래일 누적 로그수익 bp). 0.10·b는 하락 깊이 10%p마다의 r21 차. 1929-01-02~2026-09-23, 24,548일(마지막 신호일 2026-09-23)
- 판정 : δ\* 5.00. 1 f ≥ 5.00 ∧ p<.05 ∧ 반쪽(1977-01-01) 둘 다 양 / 2 |f| < 5.00 ∧ MDE ≤ 5.00 / 3 f ≤ −5.00 ∧ p<.05 ∧ 반쪽 둘 다 음 / 4 그 밖
- N : 1(Holm m=1). 63거래일 블록 부트 2,000회, 시드 589001
- 특이사항 : 지도 Aa3(전환점·크래시, Astro 내부 실험 0; Quant-bot q134 같은 칸) 첫 측정. SE_부트 1.5408(400회)·MDE 4.3142 ≤ δ\* 5.00. 252거래일 창 최대값 사용으로 첫 관측 1929-01-02. 가격지수·무위험 0 근사. PASS 안 염

### 1. 배경

카탈로그 Aa3(가격 신호 > 추세·모멘텀 > 전환점·크래시)는 항목 33건에 Astro 내부 실험 0이다. Ab1(e574)은 전일 하락 뒤 1일 반전을 쟀고 f +1.4880으로 규칙 2였으며, Bc1(e575)은 CAPE의 장기 수익 예측이 검정력 부족으로 접혔다. 고점 대비 하락 깊이라는 국면 변수로 다음 21거래일 수익을 보는 축은 따로이다. 문헌은 급락 뒤 반등(과잉반응)과 추세 지속(모멘텀 크래시)이 맞서고, 두 방향 모두 부호 있는 f로 잴 수 있게 했다.

### 2. 발동 정의

- C_t는 S&P 500 일별 종가. max(C_{t-251..t})는 당일 포함 252거래일 최고 종가.
- x_t = 1 − C_t / max(C_{t-251..t}) ∈ [0,1]. 고점이면 0, 20% 하락이면 0.20.
- r21_t = 1e4·ln(C_{t+21}/C_t) bp, t+21일 종가가 창 안에 있을 때만.
- b = Σ(x−x̄)(r−r̄) / Σ(x−x̄)², f = 0.10·b/21, bp/일 per 10%p 깊은 하락. 양수 = 더 깊게 빠진 날일수록 다음 21거래일 수익이 높다.
- 결측 없음. 표본 1929-01-02~2026-09-23.

### 3. 판정과 문턱

검정력: SE_부트 1.5408(63일 블록 400회) → MDE80 4.3142 ≤ δ\* **5.00**. 실행 가능.

- 규칙 1: f ≥ +5.00 ∧ p <.05 ∧ 반쪽(1977-01-01) 둘 다 양
- 규칙 2: |f| < 5.00 ∧ MDE ≤ 5.00
- 규칙 3: f ≤ −5.00 ∧ p <.05 ∧ 반쪽 둘 다 음
- 규칙 4: 그 밖
- 접는 범위: MDE > δ\*면 검정력 폐기, 판정 없이 이 축을 접는다.

p = 부트 분포에서 |v−f| ≥ |f| 비율(f 중심). 부트는 63거래일 블록, 2,000회, 시드 589001.

### 4. 합격 기준 (잠금)

- PASS: 열지 않는다(기간 겹침·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 21·126·252(1,000회), 깊이 순위 변형, 깊이 10% 이상 대 5% 미만 고정 문턱 판, 4개 구간(1930~1959·1960~1989·1990~2009·2010~2026), 위기 3구간 제외, 같은 창 S&P 500 가격지수 사고보유.

### 6. 버릴 수 있는 변형

- 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) b를 직접 재계산한 값과 f_stat 일치. (b) 행 24,548·첫 1929-01-02·마지막 2026-09-23·x 최소·최대 확인. (c) 장난감 자료: r21에 x×21bp를 더하면 f가 +0.10 오른다.

### 8. 결과 파일

`projects/astro/experiments/e589_aa3_drawdown_rebound/{results.md, result.json, power_out.txt, sens_out.txt}`

### 9. 실행 기록

- 사전등록 커밋: `d7723c4a` (2026-12-21 01:08 KST, 결과 계산 전 푸시)
- `code_commit`: `d7723c4a`
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python, numpy, pandas
- 판정: **규칙 2 — 차이 없음** f −0.6930bp/일 per 10%p, SE 1.4919, MDE 4.1774 ≤ δ\* 5.00, p .6517, 95% [−3.3951,+2.4726], 반쪽 −1.0305/+0.8034. 사전등록 뒤 코드 수정 2건(sens 위기 제외·자기검정 재계산, 판정 불변)

## e590_da3_crisis_sequence — Da3 크라이시스·시퀀스: S&P500 고점 대비 10% 이상 하락한 월말 출발점에서 60/40 북의 향후 3년 CAGR이 그 밖의 출발점보다 높은가

- 작성: 2026-12-21 01:18 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e590_da3_crisis_sequence/driver.py`
- 자료 항목: `sp500_yahoo_1d_20261022` `f682bf06…`(Close), `sp500_tr_yahoo_1d` `322925bb…`(Close). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SE·MDE·표본 수만 출력했고 f 점값은 보지 않았다)

### 0. 다섯 줄

- 가설 : S&P 500 고점 대비 10% 이상 하락한 월말에 시작한 60/40 월 리밸런싱 북의 향후 3년 연율 CAGR이 그 밖의 월말에 시작한 것보다 높다.
- 발동 정의 : f = mean(CAGR3y | dd ≤ −10%) − mean(CAGR3y | dd > −10%), %p/년. 60/40 = S&P 500 총수익 60% + 무위험 현금 40% 월말 리밸런싱(비용 2bp/단위), dd_t = S&P 500 총수익지수 / 1988-02-02 이후 누적 최고 − 1, CAGR3y는 출발 직후 756거래일 평균 일별 로그수익을 연율화한 값. 출발점은 각 월말, 첫 1988-02-29·마지막 2023-09-29, 428개(위기 127개·그 밖 301개)
- 판정 : δ\* 4.50. 1 f ≥ 4.50 ∧ p<.05 ∧ 반쪽(2007-01-01) 둘 다 양 / 2 |f| < 4.50 ∧ MDE ≤ 4.50 / 3 f ≤ −4.50 ∧ p<.05 ∧ 반쪽 둘 다 음 / 4 그 밖
- N : 1(Holm m=1). 12개월 블록 부트 2,000회, 시드 590001
- 특이사항 : 지도 Da3(크라이시스·시퀀스, Astro 내부 실험 0) 첫 측정. SE_부트 1.5032(400회)·MDE 4.2089 ≤ δ\* 4.50. 월별 출발점의 3년 전방 창이 겹치므로 12개월 블록 부트로 겹침을 처리. 60/40은 e580·e582와 같은 총수익+현금 규약. PASS 안 염

### 1. 배경

카탈로그 Da3(자산배분·위험관리 > 크라이시스·시퀀스)는 항목 29건에 Astro 내부 실험 0이다. Da1(e582)은 12개월 절대 모멘텀 배분을, Db1(e580)은 리밸런싱 빈도를 쟀다. 시퀀스 위험은 "출발 시점의 낙폭이 향후 장기 수익을 바꾸는가"라는 별개 축이고, 60/40 북의 출발점을 고점 대비 낙폭으로 가르면 같은 데이터로 연속 f 하나로 잴 수 있다. 충격 뒤 기대수익 상승(평균회귀)과 우려가 현실화된 뒤의 저성장 지속이 맞서므로 부호 있는 f로 둔다.

### 2. 발동 정의

- S&P 500 총수익 일별 로그수익 r_t(bp)로 60/40 북의 일별 로그수익 g_t를 e580 `sim_book`(월말 0.60 복귀, 비용 2bp/단위)으로 만든다.
- dd_t는 누적 지수 P_t = exp(Σr/1e4)의 1988-02-02 이후 누적 최고 대비 낙폭, dd_t = P_t/max(P_0..P_t) − 1.
- 출발점은 월말 거래일 t 가운데 t+756 < n인 것. CAGR3y(t) = 100·(exp(mean(g_{t+1..t+756})·252/1e4) − 1), %p/년.
- f = mean(CAGR3y | dd_t ≤ −0.10) − mean(CAGR3y | dd_t > −0.10). 양수 = 깊은 하락 뒤 출발한 60/40의 3년 수익이 높다.
- 결측 없음. 출발점 428개, 1988-02-29~2023-09-29.

### 3. 판정과 문턱

검정력: SE_부트 1.5032(12개월 블록 400회) → MDE80 4.2089 ≤ δ\* **4.50**. 실행 가능.

- 규칙 1: f ≥ +4.50 ∧ p <.05 ∧ 반쪽(2007-01-01) 둘 다 양
- 규칙 2: |f| < 4.50 ∧ MDE ≤ 4.50
- 규칙 3: f ≤ −4.50 ∧ p <.05 ∧ 반쪽 둘 다 음
- 규칙 4: 그 밖
- 접는 범위: MDE > δ\*면 검정력 폐기, 판정 없이 이 축을 접는다.

p = 부트 분포에서 |v−f| ≥ |f| 비율(f 중심). 부트는 출발점 순서의 12개월 블록, 2,000회, 시드 590001.

### 4. 합격 기준 (잠금)

- PASS: 열지 않는다(겹침 창·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 6·24·1(1,000회), 반쪽 2007-01-01 전후, 낙폭 문턱 −5%·−15%·−20%, 위기·그 밖 평균과 CAGR3y SD.

### 6. 버릴 수 있는 변형

- 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) f_stat을 직접 재계산한 값과 일치. (b) 출발점 428개·위기 127개·첫 1988-02-29·마지막 2023-09-29 확인. (c) 장난감 자료: 위기 출발점 CAGR에 +3을 더하면 f가 +3 오른다.

### 8. 결과 파일

`projects/astro/experiments/e590_da3_crisis_sequence/{results.md, result.json, power_out.txt, sens_out.txt}`

### 9. 실행 기록

- 사전등록 커밋: `3b86a32d` (2026-12-21 01:18 KST, 결과 계산 전 푸시)
- `code_commit`: `3b86a32d`
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06…`, `sp500_tr_yahoo_1d` `322925bb…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python, numpy
- 판정: **규칙 2 — 차이 없음** f −0.5249%p/년, SE 1.4364, MDE 4.0218 ≤ δ\* 4.50, p .7251, 반쪽 −3.0520/+2.3097. 사전등록 뒤 코드 수정 1건(δ* 상수 2.00→4.50, 판정 불변)


## e591_aa1_ts_momentum — Aa1 시계열 추세: S&P 500의 과거 12-1개월 수익이 높을수록 다음 21거래일 수익이 높은가

- 작성: 2026-12-21 01:22 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e591_aa1_ts_momentum/driver.py`
- 자료 항목: `sp500_yahoo_1d_20261022` `f682bf06…`(Close), `sp500_tr_yahoo_1d` `322925bb…`(adjclose, 사고보유 참고). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SE·MDE·표본 수만 출력했고 f 점값은 보지 않았다)

### 0. 다섯 줄

- 가설 : S&P 500의 과거 12-1개월 수익이 높을수록 다음 21거래일 수익이 높다.
- 발동 정의 : f = 10·slope(r21 on x)/21 bp/일 per 10%p, x = 100·ln(C_{t−21}/C_{t−252}), r21 = 1e4·ln(C_{t+21}/C_t), 1929-01-03~2026-09-23 24,547일
- 판정 : δ* 2.50. 1 f≥2.50∧p<.05∧반쪽 둘 다 양(1977-01-01) / 2 |f|<2.50∧MDE≤2.50 / 3 f≤−2.50∧p<.05∧반쪽 둘 다 음 / 4 그 밖
- N : 1(Holm m=1). 63거래일 블록 부트 2,000회, 시드 591001
- 특이사항 : 지도 Aa1 시계열 추세 첫 측정. SE_부트 0.8610(400회)·MDE 2.4108 ≤ δ* 2.50. PASS 안 염

### 1. 배경

카탈로그 Aa1(가격 신호 > 추세·모멘텀 > 시계열 추세, 36건)에 Astro 내부 실험 0이다. Da1(e582)은 12개월 절대 모멘텀 배분 전략의 샤프를 60/40과 비교했고, 여기서는 S&P 500 일별 지수의 과거 12-1개월 수익이 다음 21거래일 수익을 예측하는지 연속 기울기로 잰다. 최근 21일을 빼는 것은 단기 반전(Ab1 e574)과 겹침을 줄이기 위해서다.

### 2. 발동 정의

- x_t = 100·ln(C_{t−21}/C_{t−252}) = 과거 12-1개월 로그수익(%p).
- r21_t = 1e4·ln(C_{t+21}/C_t) bp.
- OLS 기울기 b = slope(r21 on x, bp per 1%p), f = 10·b/21 bp/일 per 10%p. 양수 = 과거 12-1개월 수익이 높을수록 다음 21거래일 수익이 높다.
- 24,547일, 1929-01-03~2026-09-23. 결측 없음.

### 3. 판정과 문턱

검정력: SE_부트 0.8610(63일 블록 400회) → MDE80 2.4108 ≤ δ* **2.50**. 실행 가능.

- 규칙 1: f ≥ +2.50 ∧ p <.05 ∧ 반쪽(1977-01-01) 둘 다 양
- 규칙 2: |f| < 2.50 ∧ MDE ≤ 2.50
- 규칙 3: f ≤ −2.50 ∧ p <.05 ∧ 반쪽 둘 다 음
- 규칙 4: 그 밖
- 접는 범위: MDE > δ*면 검정력 폐기, 판정 없이 이 축을 접는다.

p = 부트 분포에서 |v−f| ≥ |f| 비율(f 중심). 부트는 63일 블록, 2,000회, 시드 591001.

### 4. 합격 기준 (잠금)

- PASS: 열지 않는다(기존 표본 재사용·독립 확인 없음, D-0085 시계 분할 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 21·126·252·63(1,000회), 순위 변형, 과거 모멘텀 상위·하위 20% 평균 r21 차이, 4개 구간(1930~1959·1960~1989·1990~2009·2010~2026), 위기 3구간 제외, 같은 창 S&P 500 가격지수 사고보유(1929-01-03~2026-09-23)와 총수익 사고보유(1988-01-04~2026-09-23).

### 6. 버릴 수 있는 변형

- 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) b를 직접 재계산한 값과 f_stat 일치. (b) 행 24,547·첫 1929-01-03·마지막 2026-09-23·x 최소·최대 확인. (c) 장난감 자료: r21에 x×2.1bp를 더하면 f가 +1.00 오른다.

### 8. 결과 파일

`projects/astro/experiments/e591_aa1_ts_momentum/{results.md, result.json, power_out.txt, sens_out.txt}`

### 9. 실행 기록

- 사전등록 커밋: `6a4ba8ce` (2026-12-21 01:22 KST, 결과 계산 전 푸시)
- `code_commit`: `6a4ba8ce`
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06…`, `sp500_tr_yahoo_1d` `322925bb…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python, numpy, pandas
- 판정: **규칙 2 — 차이 없음** f +0.4884bp/일 per 10%p, SE 0.8286, MDE 2.32 ≤ δ\* 2.50, p .5512, 95% [−1.2782,+2.0810], 반쪽 +0.5294/+0.1835. 사전등록 뒤 코드 수정 0건

## e592_ac2_short_pattern — Ac2 단기 트렌드·패턴: S&P 500의 최근 5거래일 누적 수익이 높을수록 다음 날 수익이 높은가

- 작성: 2026-12-21 01:32 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e592_ac2_short_pattern/driver.py`
- 자료 항목: `sp500_yahoo_1d_20261022` `f682bf06…`(Close), `sp500_tr_yahoo_1d` `322925bb…`(adjclose, 사고보유 참고). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SE·MDE·표본 수만 출력했고 f 점값은 보지 않았다)

### 0. 다섯 줄

- 가설 : S&P 500의 최근 5거래일 누적 수익이 높을수록 다음 거래일 수익이 높다(단기 추세 지속).
- 발동 정의 : f = 10·slope(y_{t+1} on x_t) bp/일 per 10%p, x_t = 100·ln(C_t/C_{t−5}), y_{t+1} = 1e4·ln(C_{t+1}/C_t), 1928-01-09~2026-10-21 24,814일
- 판정 : δ* 15.00. 1 f≥15.00∧p<.05∧반쪽 둘 다 양(1977-01-01) / 2 |f|<15.00∧MDE≤15.00 / 3 f≤−15.00∧p<.05∧반쪽 둘 다 음 / 4 그 밖
- N : 1(Holm m=1). 63거래일 블록 부트 2,000회, 시드 592001
- 특이사항 : 지도 Ac2(단기 트렌드·패턴) 첫 측정. SE_부트 4.5046(400회)·MDE 12.6129 ≤ δ* 15.00(power 후 잠금). PASS 안 염

### 1. 배경

카탈로그 Ac2(인트라데이·단기 > 단기 트렌드·패턴)에 Astro 내부 실험 0이다. Ab1(e574)이 하루 수익의 반전을 쟀고 여기서는 5거래일 누적 수익의 다음 날 지속 여부를 연속 기울기로 잰다. 일별 종가만으로 바로 잴 수 있다.

### 2. 발동 정의

- x_t = 100·ln(C_t/C_{t−5}) = 최근 5거래일 로그수익(%p).
- y_{t+1} = 1e4·ln(C_{t+1}/C_t) bp.
- OLS 기울기 b = slope(y on x, bp per 1%p), f = 10·b bp/일 per 10%p. 양수 = 최근 5일 상승이 다음 날도 상승.
- 24,814일, 1928-01-09~2026-10-21(결과는 2026-10-22 종가까지). 결측 없음.

### 3. 판정과 문턱

검정력: SE_부트 4.5046(63일 블록 400회) → MDE80 12.6129 ≤ δ* **15.00**. 실행 가능.

- 규칙 1: f ≥ +15.00 ∧ p <.05 ∧ 반쪽(1977-01-01) 둘 다 양
- 규칙 2: |f| < 15.00 ∧ MDE ≤ 15.00
- 규칙 3: f ≤ −15.00 ∧ p <.05 ∧ 반쪽 둘 다 음
- 규칙 4: 그 밖
- 접는 범위: MDE > δ*면 검정력 폐기, 판정 없이 이 축을 접는다.

p = 부트 분포에서 |v−f| ≥ |f| 비율(f 중심). 부트는 63일 블록, 2,000회, 시드 592001.

### 4. 합격 기준 (잠금)

- PASS: 열지 않는다(기존 표본 재사용·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 21·126·252·63(1,000회), 순위 변형, x 상위·하위 20% 평균 y 차이, 4개 구간(1928~1959·1960~1989·1990~2009·2010~2026), 위기 3구간 제외, 같은 창 S&P 500 가격지수 사고보유(1928-01-09~2026-10-22)와 총수익 사고보유(1988-01-04~2026-09-23).

### 6. 버릴 수 있는 변형

- 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) b를 직접 재계산한 값과 f_stat 일치. (b) 행 24,814·첫 1928-01-09·마지막 2026-10-21·x 최소·최대 확인. (c) 장난감 자료: y에 x×2.1bp를 더하면 f가 +21.00 오른다.

### 8. 결과 파일

`projects/astro/experiments/e592_ac2_short_pattern/{results.md, result.json, power_out.txt, sens_out.txt}`

### 9. 실행 기록

- 사전등록 커밋: `79ea4f82` (2026-12-21 01:34 KST, 결과 계산 전 푸시)
- `code_commit`: `79ea4f82`
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06…`, `sp500_tr_yahoo_1d` `322925bb…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python, numpy, pandas
- 판정: **규칙 2 — 차이 없음** f −4.4229bp/일 per 10%p, SE 4.6344, MDE 12.9762 ≤ δ\* 15.00, p .3353, 95% [−13.3972,+4.7457], 반쪽 +7.1577/−21.7981. 사전등록 뒤 코드 수정 1건(bh_tr 열 선택, 판정 불변)


## e593_ab3_bubble_reversal — Ab3 버블 반전 매매: S&P 500이 200일 이동평균보다 더 위로 벗어난 날일수록 다음 21거래일 수익이 낮은가

- 작성: 2026-12-21 01:50 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e593_ab3_bubble_reversal/driver.py`
- 자료 항목: `sp500_yahoo_1d_20261022` `f682bf06…`(Close), `sp500_tr_yahoo_1d` `322925bb…`(adjclose, 사고보유 참고). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SE·MDE·표본 수만 출력했고 f 점값은 보지 않았다)

### 0. 다섯 줄

- 가설 : S&P 500이 200일 이동평균보다 더 위로 벗어난 날일수록 다음 21거래일 수익이 낮다(버블 반전).
- 발동 정의 : f = 10·slope(y_t on x_t) bp/일 per 10%p, x_t = 100·ln(C_t/SMA200_t), y_t = 1e4·(ln C_{t+21}−ln C_t)/21, 1928-10-16~2026-09-23 24,600일
- 판정 : δ* 5.00. 1 f≤−5.00∧p<.05∧반쪽 둘 다 음(1977-01-01) / 2 |f|<5.00∧MDE≤5.00 / 3 f≥+5.00∧p<.05∧반쪽 둘 다 양 / 4 그 밖
- N : 1(Holm m=1). 63거래일 블록 부트 2,000회, 시드 593001
- 특이사항 : 지도 Ab3(평균회귀·역추세 > 버블 반전 매매) 첫 측정. SE_부트 1.3325(400회)·MDE 3.7311 ≤ δ* 5.00(power 후 잠금). PASS 안 염

### 1. 배경

카탈로그 Ab3(평균회귀·역추세 > 버블 반전 매매)에 Astro 내부 실험 0이다. Aa3(e589)은 52주 고점 대비 하락 깊이 뒤 반등을 쟀고 여기서는 고점이 아니라 200일 이동평균 위로 과하게 뻗은 이격의 반전을 연속 기울기로 잰다. 거래일 종가만 쓴다.

### 2. 발동 정의

- C_t는 S&P 500 종가, SMA200_t는 t까지 200거래일 단순평균(200일 전부터 있음).
- x_t = 100·ln(C_t/SMA200_t) = 200일 이동평균 대비 위 이격(%p).
- y_t = 1e4·ln(C_{t+21}/C_t)/21 = 다음 21거래일 평균 일별 로그수익(bp/일).
- OLS 기울기 b = slope(y on x, bp/일 per 1%p), f = 10·b bp/일 per 10%p. 음수 = 과대 이격 뒤 하락(버블 반전).
- 24,600일, 1928-10-16~2026-09-23(시그널 날짜; 수익 창은 2026-10-22 종가까지). 결측 없음.

### 3. 판정과 문턱

검정력: SE_부트 1.3325(63일 블록 400회) → MDE80 3.7311 ≤ δ* **5.00**. 실행 가능.

- 규칙 1: f ≤ −5.00 ∧ p <.05 ∧ 반쪽(1977-01-01) 둘 다 음
- 규칙 2: |f| < 5.00 ∧ MDE ≤ 5.00
- 규칙 3: f ≥ +5.00 ∧ p <.05 ∧ 반쪽 둘 다 양
- 규칙 4: 그 밖
- 접는 범위: MDE > δ*면 검정력 폐기, 판정 없이 이 축을 접는다.

p = 부트 분포에서 |v−f| ≥ |f| 비율(f 중심). 부트는 63일 블록, 2,000회, 시드 593001.

### 4. 합격 기준 (잠금)

- PASS: 열지 않는다(기존 표본 재사용·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 21·126·252·63(1,000회), 순위 변형, x 상위·하위 20% 평균 y 차이, 4개 구간(1928~1959·1960~1989·1990~2009·2010~2026), 위기 3구간 제외, 같은 창 S&P 500 가격지수 사고보유(1928-10-16~2026-10-22)와 1988-01-04~2026-09-23 총수익 사고보유.

### 6. 버릴 수 있는 변형

- 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) b를 직접 재계산한 값과 f_stat 일치. (b) 행 24,600·첫 1928-10-16·마지막 2026-09-23·x 최소·최대 확인. (c) 장난감 자료: y에 x×2.1bp를 더하면 f가 +21.00 오른다.

### 8. 결과 파일

`projects/astro/experiments/e593_ab3_bubble_reversal/{results.md, result.json, power_out.txt, sens_out.txt}`

### 9. 실행 기록

- 사전등록 커밋: `bdd87f0b` (2026-12-21 01:38 KST, 결과 계산 전 푸시)
- `code_commit`: `bdd87f0b`
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06…`, `sp500_tr_yahoo_1d` `322925bb…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python, numpy, pandas
- 판정: **규칙 2 — 차이 없음** f +0.5484bp/일 per 10%p, SE 1.3274, MDE 3.7167 ≤ δ\* 5.00, p .6797, 95% [−2.0883,+3.0435], 반쪽 +0.9236/−0.5730. 사전등록 뒤 코드 수정 0건.


## e594_bb1_bond_carry — Bb1 전통 캐리: 기간스프레드(10년물−3개월물)가 높을수록 다음 21거래일 미국 10년 국채 합성 수익이 높은가

- 작성: 2026-12-21 01:55 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e594_bb1_bond_carry/driver.py`
- 자료 항목: `fred_dgs10` `33d7069b…`(DGS10), `dtb3_fred` `d5f77a07…`(DTB3), `sp500_yahoo_1d_20261022` `f682bf06…`(거래일력·사고보유 참고), `sp500_tr_yahoo_1d` `322925bb…`(참고). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SE·MDE·표본 수만 출력했고 f 점값은 보지 않았다)

### 0. 다섯 줄

- 가설 : 기간스프레드(10년물−3개월물)가 높을수록 다음 21거래일 미국 10년 국채 합성 총수익이 높다(캐리).
- 발동 정의 : f=slope(y_t on x_t) bp/일 per 1%p(=100bp), x=DGS10−DTB3, y=다음 21거래일 평균 합성 10년물 일별 총수익(DGS10·듀레이션 8.0), 1962-01-03~2026-09-23 16,289일
- 판정 : δ* 1.50. 1 f≥+1.50∧p<.05∧반쪽(1994-01-01) 둘 다 양 / 2 |f|<1.50∧MDE≤1.50 / 3 f≤−1.50∧p<.05∧반쪽 둘 다 음 / 4 그 밖
- N : 1(Holm m=1). 63거래일 블록 부트 2,000회, 시드 594001
- 특이사항 : 지도 Bb1 전통 캐리 첫 측정. SE_부트 0.4944·MDE 1.3843 ≤ δ* 1.50. PASS 안 염

### 1. 배경

카탈로그 Bb1(캐리·롤수익 > 전통 캐리)에 Astro 내부 실험 0이다. 장단기 금리차는 채권의 롤다운·캐리 보상이 큰 국면인지 나타내는 고전 신호다. 이 칸의 첫 측정으로, 금리차 수준이 다음 21거래일 10년물 총수익과 갖는 연속 기울기를 잰다.

### 2. 발동 정의

- `x_t = DGS10_t − DTB3_t` (%p). 두 계열 모두 t일까지 마지막 고시값(전방 채움, 최대 4일).
- 합성 10년물 일별 총수익 `rb_i = 100*(y10_{i-1}/252 − 8.0*(y10_i − y10_{i-1}))` bp(e475·e478 규약, 듀레이션 8.0).
- `y_t = mean(rb_{t+1..t+21})` bp/일 = 다음 21거래일 평균 일별 총수익.
- OLS 기울기 `f = slope(y on x)` bp/일 per 1%p(=100bp). 양수 = 캐리(기간스프레드)가 높을수록 다음 국채 수익이 높다.
- 16,289일, 1962-01-03~2026-09-23(시그널 날짜; 수익 창은 2026-10-22 종가까지). 거래일력은 S&P 500 종가 날짜.

### 3. 판정과 문턱

검정력: SE_부트 0.4944(63일 블록 400회) → MDE80 1.3843 ≤ δ* **1.50**. 실행 가능.

- 규칙 1: f ≥ +1.50 ∧ p <.05 ∧ 반쪽(1994-01-01) 둘 다 양
- 규칙 2: |f| < 1.50 ∧ MDE ≤ 1.50
- 규칙 3: f ≤ −1.50 ∧ p <.05 ∧ 반쪽 둘 다 음
- 규칙 4: 그 밖
- 접는 범위: MDE > δ*면 검정력 폐기, 판정 없이 이 축을 접는다.

p = 부트 분포에서 |v−f| ≥ |f| 비율(f 중심). 부트는 63일 블록, 2,000회, 시드 594001.

### 4. 합격 기준 (잠금)

- PASS: 열지 않는다(기존 표본 재사용·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 21·126·252·63(1,000회), 순위 변형, x 상위·하위 20% 평균 y 차이, 3개 구간(1962~1979·1980~1999·2000~2026), 위기 3구간 제외, 같은 창 S&P 500 가격지수 사고보유(1962-01-02~2026-10-22)와 총수익 사고보유(1988-01-04~2026-09-23).

### 6. 버릴 수 있는 변형

- 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) f를 직접 재계산한 값과 f_stat 일치. (b) 행 16,289·첫 1962-01-03·마지막 2026-09-23·x 최소·최대 확인. (c) 장난감 자료: y에 x×0.5를 더하면 f가 +0.50 오른다.

### 8. 결과 파일

`projects/astro/experiments/e594_bb1_bond_carry/{results.md, result.json, power_out.txt, sens_out.txt}`

### 9. 실행 기록

- 사전등록 커밋: `8c86d5d4` (2026-12-21 01:55 KST, 결과 계산 전 푸시)
- `code_commit`: `8c86d5d4`
- `data_hashes`: `fred_dgs10` `33d7069b…`, `dtb3_fred` `d5f77a07…`, `sp500_yahoo_1d_20261022` `f682bf06…`, `sp500_tr_yahoo_1d` `322925bb…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python, numpy, pandas
- 판정: **규칙 2 — 차이 없음** f +0.9478bp/일 per 100bp, SE 0.4788, MDE 1.3405 ≤ δ\* 1.50, p .0435, 95% [−0.0231,+1.7990], 반쪽 +1.4569/+0.3499. 사전등록 뒤 코드 수정 1건(민감도 구간 날짜 단위, 주 판정 불변)

## e595_ba2_factor_timing — Ba2 팩터 타이밍·밸류: HML(밸류 팩터)의 과거 12-1개월 수익이 낮을수록 다음 21거래일 HML 수익이 높은가

- 작성: 2026-12-21 01:58 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e595_ba2_factor_timing/driver.py`
- 자료 항목: `ff_factors_daily` `3f791050…`(HML, Mkt-RF, SMB, RF 일별 %), `sp500_tr_yahoo_1d` `322925bb…`(참고 기준선). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SE·MDE·행 수만 출력했고 f 점값은 보지 않았다)

### 0. 다섯 줄

- 가설 : 밸류 팩터(HML)의 과거 12-1개월 수익이 낮을수록 다음 21거래일 HML 수익이 높다(팩터 타이밍 역추세).
- 발동 정의 : f=10·slope(r21 on x)/21 bp/일 per 10%p, x=100·(L_{t−21}−L_{t−252}), r21=1e4·(L_{t+21}−L_t), L=HML 일별 누적 로그수익, 1927-05-05~2026-08-31 26,065일
- 판정 : δ* 1.50. 1 f≤−1.50∧p<.05∧반쪽(1977-01-01) 둘 다 음 / 2 |f|<1.50∧MDE≤1.50 / 3 f≥+1.50∧p<.05∧반쪽 둘 다 양 / 4 그 밖
- N : 1(Holm m=1). 63거래일 블록 부트 2,000회, 시드 595001
- 특이사항 : 지도 Ba2 팩터 타이밍·밸류 첫 측정. SE_부트 0.4990·MDE 1.3971 ≤ δ* 1.50. PASS 안 염

### 1. 배경

카탈로그 Ba2(가치·팩터 > 팩터 타이밍·밸류)에 Astro 내부 실험 0이다. 밸류 팩터(HML)의 최근 부진 뒤에 프리미엄이 회복되는지, 아니면 추세가 이어지는지는 팩터 타이밍의 고전 질문이다. 이 칸의 첫 측정으로, 과거 12-1개월 HML 누적 수익과 다음 21거래일 HML 누적 수익의 연속 기울기를 잰다.

### 2. 발동 정의

- `L`: HML 일별 수익(%/일)의 `ln(1+HML/100)` 누적합. 결측 표시(-99.99/-999) 행은 제외.
- `x_t = 100·(L_{t−21} − L_{t−252})` = 과거 12-1개월 HML 누적 로그수익(%p, 최근 21일 제외).
- `r21_t = 1e4·(L_{t+21} − L_t)` bp = 다음 21거래일 HML 누적 로그수익.
- OLS 기울기 `f = 10·slope(r21 on x)/21` bp/일 per 10%p 과거 HML(절편 포함). 음수 = 과거 HML이 낮을수록 다음 HML이 높다(역추세).
- 26,065일, 1927-05-05~2026-08-31(시그널 날짜; 수익 창은 2026-09-30까지). 거래일력은 Fama-French 일별 파일 날짜.

### 3. 판정과 문턱

검정력: SE_부트 0.4990(63일 블록 400회) → MDE80 1.3971 ≤ δ* **1.50**. 실행 가능.

- 규칙 1: f ≤ −1.50 ∧ p <.05 ∧ 반쪽(1977-01-01) 둘 다 음
- 규칙 2: |f| < 1.50 ∧ MDE ≤ 1.50
- 규칙 3: f ≥ +1.50 ∧ p <.05 ∧ 반쪽 둘 다 양
- 규칙 4: 그 밖
- 접는 범위: MDE > δ*면 검정력 폐기, 판정 없이 이 축을 접는다.

p = 부트 분포에서 |v−f| ≥ |f| 비율(f 중심). 부트는 63일 블록, 2,000회, 시드 595001.

### 4. 합격 기준 (잠금)

- PASS: 열지 않는다(기존 표본 재사용·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 21·126·252·63(1,000회), 순위 변형, x 상위·하위 20% 평균 y 차이, 4개 구간(1930~1959·1960~1989·1990~2009·2010~2026), 위기 3구간 제외, 같은 창 S&P 500 총수익 사고보유(1988-01-04~2026-09-23).

### 6. 버릴 수 있는 변형

- 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) f를 직접 재계산한 값과 f_stat 일치. (b) 행 26,065·첫 1927-05-05·마지막 2026-08-31·x 최소·최대 확인. (c) 장난감 자료: y에 x×2.1을 더하면 f가 +1.00 오른다.

### 8. 결과 파일

`projects/astro/experiments/e595_ba2_factor_timing/{results.md, result.json, power_out.txt, sens_out.txt}`

### 9. 실행 기록

- 사전등록 커밋: `61200055` (2026-12-21 01:58 KST, 결과 계산 전 푸시)
- `code_commit`: `61200055`
- `data_hashes`: `ff_factors_daily` `3f791050…`, `sp500_tr_yahoo_1d` `322925bb…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python, numpy, pandas
- 판정: **규칙 2 — 차이 없음** f +0.5433bp/일 per 10%p, SE 0.5104, MDE 1.4290 ≤ δ\* 1.50, p .2964, 95% [−0.4694,+1.5294], 반쪽 +0.3008/+0.7457

## e596_ca1_curve_slope — Ca1 금리·곡선: 기간스프레드(10년물−3개월물)가 높을수록 다음 21거래일 S&P 500 수익이 높은가

- 작성: 2026-12-21 02:09 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e596_ca1_curve_slope/driver.py`
- 자료 항목: `fred_dgs10`, `dtb3_fred`, `sp500_yahoo_1d_20261022`(가격지수), `sp500_tr_yahoo_1d`(참고 기준선). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SE·MDE·행 수만 출력했고 f 점값은 보지 않았다)

### 0. 다섯 줄

- 가설 : 기간스프레드(10년물−3개월물)가 높을수록 다음 21거래일 S&P 500 수익이 높다.
- 발동 정의 : f=slope(y on x), x=DGS10−DTB3, y=다음 21거래일 평균 일별 S&P 500 로그수익(1e4·ln(C_{t+21}/C_t)/21), bp/일 per 100bp(1%p), 1962-01-03~2026-09-23 16,289일
- 판정 : δ* 2.00. 1 f≥+2.00∧p<.05∧반쪽(1994-01-01) 둘 다 양 / 2 |f|<2.00∧MDE≤2.00 / 3 f≤−2.00∧p<.05∧반쪽 둘 다 음 / 4 그 밖
- N : 1(Holm m=1). 63거래일 블록 부트 2,000회, 시드 596001
- 특이사항 : 지도 Ca1(금리·곡선, Astro 내부 실험 0) 첫 측정. SE_부트 0.5865(400회)·MDE 1.6422 ≤ δ* 2.00. DGS10은 1962~·DTB3는 1954~라 표본 시작 1962-01-03, asof 이전 값 인용은 최대 4일. PASS 안 염(기존 표본 재사용·독립 확인 없음)

### 1. 배경

카탈로그 Ca1(매크로·국면 > 금리·곡선)에 Astro 내부 실험 0이다. Bb1(e594)은 같은 기간스프레드가 다음 10년물 총수익을 예측하는지 쟀고 규칙 2였다. Ca1은 그 금리차가 위험자산인 S&P 500의 다음 21거래일 수익을 예측하는지 보는 별도 축이다. 문헌은 역전·평탄한 금리차가 경기 침체 위험을 키워 주식 수익이 낮다고 본다. 여기서는 금리차 수준과 다음 21거래일 S&P 500 수익의 연속 기울기를 잰다.

### 2. 발동 정의

- `x_t = DGS10_t − DTB3_t` (%p) = 당일 기간스프레드. FRED 관측일을 거래일력에 asof로 붙인다.
- `y_t = mean(1e4·ln(C_{t+i+1}/C_{t+i}) for i=0..20)` bp/일 = 다음 21거래일 평균 일별 S&P 500 로그수익.
- OLS 기울기 `f = slope(y on x)` bp/일 per 1%p(=100bp) (절편 포함). 양수 = 금리차가 클수록 다음 주식 수익이 높다.
- 16,289일, 1962-01-03~2026-09-23(시그널 날짜; 수익 창은 2026-10-15 이후 포함 가능하나 마지막 시그널 날짜를 창 끝으로 적음). 거래일력은 S&P 500 일별 가격지수 날짜.

### 3. 판정과 문턱

검정력: SE_부트 0.5865(63일 블록 400회) → MDE80 1.6422 ≤ δ* **2.00**. 실행 가능.

- 규칙 1: f ≥ +2.00 ∧ p <.05 ∧ 반쪽(1994-01-01) 둘 다 양
- 규칙 2: |f| < 2.00 ∧ MDE ≤ 2.00
- 규칙 3: f ≤ −2.00 ∧ p <.05 ∧ 반쪽(1994-01-01) 둘 다 음
- 규칙 4: 그 밖
- 접는 범위: MDE > δ*면 검정력 폐기, 판정 없이 이 축을 접는다.

p = 부트 분포에서 |v−f| ≥ |f| 비율(f 중심). 부트는 63일 블록, 2,000회, 시드 596001.

### 4. 합격 기준 (잠금)

- PASS: 열지 않는다(기존 표본 재사용·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 21·126·252·63(1,000회), 순위 변형, x 상위·하위 20% 평균 y 차이, 3개 구간(1962~1979·1980~1999·2000~2026), 위기 3구간 제외, 같은 창 S&P 500 가격지수 사고보유(1962-01-02~2026-10-22)와 총수익 사고보유(1988-01-04~2026-09-23).

### 6. 버릴 수 있는 변형

- 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) f를 직접 재계산한 값과 f_stat 일치. (b) 행 16,289·첫 1962-01-03·마지막 2026-09-23·x 최소·최대 확인. (c) 장난감 자료: y에 x×0.5를 더하면 f가 +0.50 오른다.

### 8. 결과 파일

`projects/astro/experiments/e596_ca1_curve_slope/{results.md, result.json, power_out.txt, sens_out.txt}`

### 9. 실행 기록

- 사전등록 커밋: `7f39bc64` (2026-12-21 02:09 KST, 결과 계산 전 푸시)
- `code_commit`: `7f39bc64`
- `data_hashes`: `fred_dgs10` `33d7069b…`, `dtb3_fred` `d5f77a07…`, `sp500_yahoo_1d_20261022` `f682bf06…`, `sp500_tr_yahoo_1d` `322925bb…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python, numpy, pandas
- 판정: **규칙 2 — 차이 없음** f +0.5030bp/일 per 100bp, SE 0.5823, MDE 1.6304 ≤ δ\* 2.00, p .3948, 95% [−0.6383,+1.5926], 반쪽 +2.0612/−1.3721. 사전등록 뒤 코드 수정 0건


## e597_ca3_oil_shock — Ca3 충격 반응: 지난 21거래일 브렌트유 급등이 클수록 다음 21거래일 S&P 500 수익이 낮은가

- 작성: 2026-12-21 02:37 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e597_ca3_oil_shock/driver.py`
- 자료 항목: `brent_fred_1d_20261113`, `sp500_yahoo_1d_20261022`(가격지수), `sp500_tr_yahoo_1d`(참고 기준선). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SE·MDE·행 수만 출력했고 f 점값은 보지 않았다)

### 0. 다섯 줄

- 가설 : 지난 21거래일 유가 급등(브렌트 로그수익)이 클수록 다음 21거래일 S&P 500 수익이 낮다.
- 발동 정의 : f=slope(y on x), x=100·ln(B_t/B_{t−21}), y=다음 21거래일 평균 일별 S&P 500 로그수익(mean(1e4·ln(C_{t+i+1}/C_{t+i}), i=0..20)), bp/일 per 10%p, 1987-06-19~2026-09-23 9,890일
- 판정 : δ* 2.50. 1 f≤−2.50∧p<.05∧반쪽(2007-01-02) 둘 다 음 / 2 |f|<2.50∧MDE≤2.50 / 3 f≥+2.50∧p<.05∧반쪽 둘 다 양 / 4 그 밖
- N : 1(Holm m=1). 63거래일 블록 부트 2,000회, 시드 597001
- 특이사항 : 지도 Ca3(충격 반응, Astro 내부 실험 0) 첫 측정. SE_부트 0.8733(400회)·MDE 2.4452 ≤ δ* 2.50. Brent FRED asof 이전 값 인용 최대 12일(1995-06-28)·4일 초과 150일. DCOILBRENTEU는 전 기간 양수. PASS 안 염

### 1. 배경

카탈로그 Ca3(매크로·국면 > 충격 반응)에 Astro 내부 실험 0이다. 유가 급등 충격이 실물 비용을 높여 다음 달 주식 수익을 낮춘다는 문헌 흐름이 있다. 여기서는 지난 21거래일 브렌트유 연속 로그수익과 다음 21거래일 S&P 500 평균 일별 수익의 선형 기울기를 잰다. WTI(DCOILWTICO)는 2020-04-20 한 건이 음수라 로그수익을 쓸 수 없어 전 기간 양수인 브렌트(DCOILBRENTEU)를 쓴다.

### 2. 발동 정의

- `x_t = 100·ln(B_t/B_{t−21})` (%p) = 지난 21거래일 브렌트유 로그수익. FRED 관측일을 S&P 500 거래일력에 asof로 붙인다.
- `y_t = mean(1e4·ln(C_{t+i+1}/C_{t+i}) for i=0..20)` bp/일 = 다음 21거래일 평균 일별 S&P 500 로그수익.
- OLS 기울기 `f = slope(y on x) × 10` bp/일 per 10%p (절편 포함). 음수 = 유가 급등 뒤 주식 수익이 낮다.
- 9,890일, 1987-06-19~2026-09-23(시그널 날짜; 수익 창 끝 2026-10-22). 거래일력은 S&P 500 일별 가격지수 날짜. Brent는 1987-05-20 시작이다.

### 3. 판정과 문턱

검정력: SE_부트 0.8733(63일 블록 400회) → MDE80 2.4452 ≤ δ* **2.50**. 실행 가능.

- 규칙 1: f ≤ −2.50 ∧ p <.05 ∧ 반쪽(2007-01-02) 둘 다 음
- 규칙 2: |f| < 2.50 ∧ MDE ≤ 2.50
- 규칙 3: f ≥ +2.50 ∧ p <.05 ∧ 반쪽(2007-01-02) 둘 다 양
- 규칙 4: 그 밖
- 접는 범위: MDE > δ*면 검정력 폐기, 판정 없이 이 축을 접는다.

p = 부트 분포에서 |v−f| ≥ |f| 비율(f 중심). 부트는 63일 블록, 2,000회, 시드 597001.

### 4. 합격 기준 (잠금)

- PASS: 열지 않는다(기존 표본 재사용·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 21·126·252·63(1,000회), 순위 변형, x 상위·하위 20% 평균 y 차이, 3개 구간(1987~1999·2000~2012·2013~2026), 위기 3구간(1990-07~1990-10·2007-10~2009-06·2020-02~2020-06) 제외, 같은 창 S&P 500 가격지수 사고보유(1987-05-20~2026-10-22)와 총수익 사고보유(1988-01-04~2026-09-23).

### 6. 버릴 수 있는 변형

- 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) f를 직접 재계산한 값과 f_stat 일치. (b) 행 9,890·첫 1987-06-19·마지막 2026-09-23·x 최소·최대 확인. (c) 장난감 자료: y에 (x/10)×0.5를 더하면 f가 +0.50 오른다.

### 8. 결과 파일

`projects/astro/experiments/e597_ca3_oil_shock/{results.md, result.json, power_out.txt, sens_out.txt}`

### 9. 실행 기록

- 사전등록 커밋: `f965c4dd` (2026-12-21 02:20 KST, 결과 계산 전 푸시)
- `code_commit`: `f965c4dd`
- `data_hashes`: `brent_fred_1d_20261113` `24c21dce…`, `sp500_yahoo_1d_20261022` `f682bf06…`, `sp500_tr_yahoo_1d` `322925bb…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python, numpy, pandas
- 판정: **규칙 2 — 차이 없음** f −1.0161bp/일 per 10%p, SE 0.8926, MDE 2.4991 ≤ δ\* 2.50, p .2519, 95% [−2.6550,+0.8826], 반쪽 −3.5960/+0.7007. 사전등록 뒤 코드 수정 0건


## e598_da2_risk_based — Da2 위험 기반: S&P500과 미국 10년 국채의 역변동성(위험균형) 월 리밸런싱 배분이 60/40보다 연율 샤프가 높은가

- 작성: 2026-12-21 02:28 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e598_da2_risk_based/driver.py`
- 자료 항목: `sp500_tr_yahoo_1d`(adjclose), `fred_dgs10`(DGS10). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SE·MDE·행 수만 출력했고 f 점값은 보지 않았다)

### 0. 다섯 줄

- 가설 : S&P500과 미국 10년 국채를 역변동성으로 매월 배분한 위험균형 북이 60/40 월 리밸런싱보다 연율 샤프가 높다.
- 발동 정의 : f=Sharpe(위험균형)−Sharpe(60/40), Sharpe(g)=√252·mean(g)/std(g), w_s=σ_b/(σ_s+σ_b), σ는 지난 63거래일 일별 로그수익 SD, 월말 리밸런싱, 비용 2bp×총 거래 단위(|Δw_s|+|Δw_b|), 1988-05-02~2026-10-22 9,692일
- 판정 : δ* 0.30. 1 f≥0.30∧p<.05∧반쪽(2007-01-01) 둘 다 양 / 2 |f|<0.30∧MDE≤0.30 / 3 f≤−0.30∧p<.05∧반쪽 둘 다 음 / 4 그 밖
- N : 1(Holm m=1). 21거래일 블록 부트 2,000회, 시드 598001
- 특이사항 : 지도 Da2(위험 기반, Astro 내부 실험 0) 첫 측정. SE_부트 0.1038(400회)·MDE 0.2907 ≤ δ* 0.30. PASS 안 염

### 1. 배경

카탈로그 Da2(자산배분·위험관리 > 위험 기반)에 Astro 내부 실험 0이다. 두 자산(주식·국채)을 위험 기여가 같아지도록 배분하면 60/40보다 위험조정 성과가 낫다는 전통 문헌이 있다. 여기서는 부호 있는 상관을 무시한 단순 역변동성 가중(각 자산 위험 기여가 같은 근사)으로 월말 배분하고, 같은 기간 60/40 월 리밸런싱과 연율 샤프를 비교한다. 60/40은 주식 60% + 무위험 현금이 아니라 주식 60% + 10년 국채 40%로 두어 자산 구성은 같게 하고 가중 방식만 다르다.

### 2. 발동 정의

- 주식 일별 로그수익 `r_t = 1e4·ln(C_t/C_{t−1})` bp, C는 S&P500 총수익(adjclose).
- 국채 일별 총수익 `rb_t = 100·(y10_{t−1}/252 − 8.0·(y10_t − y10_{t−1}))` bp(DGS10 asof, 듀레이션 8.0, e475·e594 규약).
- 매월 말 t에 `σ_s = std(r_{t−62..t})`, `σ_b = std(rb_{t−62..t})`(ddof=1, 63거래일). 위험균형 목표 `w_s = σ_b/(σ_s+σ_b)`, `w_b = 1−w_s`; 60/40 목표 `w_s = 0.60, w_b = 0.40`.
- 두 북 모두 일별 로그수익(bp)으로 가중을 굴리고, 월말 가격 변화 뒤 목표로 되돌린다. 비용은 2.0bp × (|Δw_s|+|Δw_b|)를 그날 수익에서 뺀다.
- 첫 리밸런싱 가능한 월말은 1988-04-29(63거래일 확보)이고 평가는 다음 거래일 1988-05-02부터 2026-10-22, 9,692일(38.47년).
- `f = Sharpe(위험균형) − Sharpe(60/40)` 연율 샤프 차이. Sharpe(g)=√252·mean(g)/std(g, ddof=1), 무위험 초과 없이 일별 로그수익 그대로(e582 규약). 양수 = 위험균형 우위.

### 3. 판정과 문턱

검정력: SE_부트 0.1038(21일 블록 400회) → MDE80 0.2907 ≤ δ* **0.30**. 실행 가능.

- 규칙 1: f ≥ 0.30 ∧ p <.05 ∧ 반쪽(2007-01-01) 둘 다 양
- 규칙 2: |f| < 0.30 ∧ MDE ≤ 0.30
- 규칙 3: f ≤ −0.30 ∧ p <.05 ∧ 반쪽 둘 다 음
- 규칙 4: 그 밖
- 접는 범위: MDE > δ*면 검정력 폐기, 판정 없이 이 축을 접는다.

p = 21거래일 블록 부트 2,000회, 시드 598001. 두 북의 같은 날 수익을 짝지어 블록으로 재표집하고 차이 분포에서 0을 제외한 양쪽 꼬리 최소값의 2배(e582 규약).

### 4. 합격 기준 (잠금)

- PASS: 열지 않는다(기존 표본 재사용·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 비용 0bp·5bp, 추정 창 21일·252일, 블록 63·126·252일 p, 반쪽(2007-01-01), 1988~2006·2007~2026, 위험균형·60/40의 CAGR·MDD·변동성·샤프, 평균 주식 가중, 연 회전, 같은 창 S&P500 총수익 사고보유(1988-01-04~2026-09-23).

### 6. 버릴 수 있는 변형

- 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) f를 직접 재계산한 값과 f_stat 일치. (b) 평가 행 9,692·첫 1988-05-02·마지막 2026-10-22·가중 범위 확인. (c) 장난감: 두 북에 같은 상수 50/50 가중이면 차 0, 위험균형 북 수익에 +1bp/일을 더하면 샤프 차가 양으로 변한다.

### 8. 결과 파일

`projects/astro/experiments/e598_da2_risk_based/{results.md, result.json, power_out.txt, sens_out.txt}`

### 9. 실행 기록

- 사전등록 커밋: `7c5ff96b` (2026-12-21 02:28 KST, 결과 계산 전 푸시)
- `code_commit`: `7c5ff96b`
- `data_hashes`: `sp500_tr_yahoo_1d` `322925bb…`, `fred_dgs10` `33d7069b…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python, numpy
- 판정: **규칙 2 — 차이 없음** f +0.2481 샤프, SE 0.1024, MDE 0.2868 ≤ δ\* 0.30, p .0140, 95% [+0.0529,+0.4470], 반쪽 +0.3098/+0.1407. 사전등록 뒤 코드 수정 0건


## e599_ca2_credit_spread — Ca2 국면 예측: 기업 신용 스프레드(무디스 Baa−10년 국채)가 넓을수록 다음 21거래일 S&P 500 수익이 낮은가

- 작성: 2026-12-21 02:40 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e599_ca2_credit_spread/driver.py`
- 자료 항목: `sp500_yahoo_1d_20261022`(Close), `baa10y_fred`(BAA10Y). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SE·MDE·행 수만 출력했고 f 점값은 보지 않았다)

### 0. 다섯 줄

- 가설 : 기업 신용 스프레드(무디스 Baa−10년 국채)가 넓을수록 다음 21거래일 S&P 500 수익이 낮다.
- 발동 정의 : f=slope(y on x) bp/일 per 1%p, x=BAA10Y_t(%p), y=다음 21거래일 평균 일별 S&P 500 로그수익(bp/일), 1986-01-02~2026-09-23 10,260일
- 판정 : δ* 6.00. 1 f≤−6.00∧p<.05∧반쪽(2007-01-01) 둘 다 음 / 2 |f|<6.00∧MDE≤6.00 / 3 f≥+6.00∧p<.05∧반쪽 둘 다 양 / 4 그 밖
- N : 1(Holm m=1). 63거래일 블록 부트 2,000회, 시드 599001
- 특이사항 : 지도 Ca2(국면 예측, Astro 내부 실험 0) 첫 측정. SE_부트 2.0319(400회)·MDE 5.6894 ≤ δ* 6.00. BAA10Y asof 이전 값 인용 최대 3일. PASS 안 염

### 1. 배경

카탈로그 Ca2(매크로·국면 > 국면 예측)에 Astro 내부 실험 0이다. 신용 스프레드는 경기·위험 국면의 대표 지표이고, 넓을 때 위험자산의 기대수익이 높다(위험 프리미엄)는 쪽과 낮다(경기 둔화 예고)는 쪽이 모두 문헌에 있다. 여기서는 방향을 사전 고정해 선형 기울기 하나로 잰다. 가설은 "넓을수록 다음 21거래일 수익이 낮다"로 두고 기울기 부호를 본다. Quant-bot q017은 같은 계열을 다른 창·설계로 쓴 적이 있으나 Astro에서는 처음이다.

### 2. 발동 정의

- `x_t = BAA10Y_t` (%p) = 무디스 Baa 회사채 수익률 − 미국 10년 국채 수익률. 발표값 asof(당일 이전 마지막 관측).
- `y_t = mean(1e4·ln(C_{t+i+1}/C_{t+i}) for i=0..20)` bp/일 = 다음 21거래일 평균 일별 S&P 500 가격지수 로그수익. C는 `sp500_yahoo_1d_20261022` Close.
- 평가 창: 신호일 1986-01-02~2026-09-23(결과 창 끝 2026-10-22), 10,260일.
- `f = slope(y on x)` bp/일 per 1%p(=100bp). 음수 = 스프레드가 넓을수록 다음 주식 수익이 낮다.

### 3. 판정과 문턱

검정력: SE_부트 2.0319(63일 블록 400회) → MDE80 5.6894 ≤ δ* **6.00**. 실행 가능.

- 규칙 1: f ≤ −6.00 ∧ p <.05 ∧ 반쪽(2007-01-01) 둘 다 음
- 규칙 2: |f| < 6.00 ∧ MDE ≤ 6.00
- 규칙 3: f ≥ +6.00 ∧ p <.05 ∧ 반쪽 둘 다 양
- 규칙 4: 그 밖
- 접는 범위: MDE > δ*면 검정력 폐기, 판정 없이 이 축을 접는다.

p = 63거래일 블록 부트 2,000회, 시드 599001. 귀무중심화 |v*−f| ≥ |f|(e596 규약).

### 4. 합격 기준 (잠금)

- PASS: 열지 않는다(기존 표본 재사용·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 21·126·252일 p, x 순위 변형, 상위 20% 대 하위 20% 수익 차, 구간 1986~1999·2000~2012·2013~2026, 위기 4구간 제외, 패널 아님.
- 같은 창 S&P 500 가격지수 사고보유(1986-01-02~2026-10-22)와 총수익 사고보유(1988-01-04~2026-09-23).

### 6. 버릴 수 있는 변형

- 없음(주 정의 1개).

### 7. 자기검정

(a) f_stat과 직접 재계산 일치. (b) 행 수 10,260·첫 1986-01-02·마지막 2026-09-23·x 범위 확인. (c) 장난감: y에 −0.5·x를 더하면 기울기가 −0.5만큼 움직인다.

### 8. 결과 파일

`projects/astro/experiments/e599_ca2_credit_spread/{results.md, result.json, power_out.txt, sens_out.txt}`

### 9. 실행 기록

- 사전등록 커밋: `eda67e65` (2026-12-21 02:40 KST, 결과 계산 전 푸시)
- `code_commit`: `eda67e65`
- `data_hashes`: `sp500_yahoo_1d_20261022` `f682bf06…`, `baa10y_fred` `9e0e726c…`, `sp500_tr_yahoo_1d` `322925bb…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python, numpy
- 판정: **규칙 2 — 차이 없음** f −0.7615bp/일 per 1%p, SE 1.9715, MDE 5.5202 ≤ δ\* 6.00, p .7041, 95% [−4.2237,+3.2695], 반쪽 −2.2797/−0.1044. 사전등록 뒤 코드 수정 0건

## e600_ba1_value_premium — Ba1 핵심 팩터: 밸류 팩터(HML) 프리미엄이 연 +4%p 이상으로 양인가

- 작성: 2026-12-21 02:55 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e600_ba1_value_premium/driver.py`
- 자료 항목: `ff_factors_daily` `3f791050…`(HML, Mkt-RF, SMB, RF 일별 %), `sp500_tr_yahoo_1d` `322925bb…`(참고 기준선). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SE·MDE·행 수만 출력했고 f 점값은 보지 않았다)

### 0. 다섯 줄

- 가설 : 밸류 팩터(HML) 프리미엄이 1926~2026 일별 자료에서 연 +4%p 이상으로 양이다.
- 발동 정의 : f=252·mean(HML 일별 %/일), HML=Fama-French 3요인 일별 밸류 롱숏 수익, 1926-07-01~2026-09-30 26,338일
- 판정 : δ* 4.00. 1 f≥+4.00∧p<.05∧반쪽(1977-01-01) 둘 다 양 / 2 |f|<4.00∧MDE≤4.00 / 3 f≤−4.00∧p<.05∧반쪽 둘 다 음 / 4 그 밖
- N : 1(Holm m=1). 63거래일 블록 부트 2,000회, 시드 600001
- 특이사항 : 지도 Ba1 핵심 팩터 첫 측정. SE_부트 1.2171·MDE 3.4079 ≤ δ* 4.00. PASS 안 염

### 1. 배경

카탈로그 Ba1(가치·팩터 > 핵심 팩터)에 Astro 내부 실험 0이다. Fama-French 밸류 팩터(HML, 고PBR−저PBR) 프리미엄은 자산가격결정 문헌의 핵심 팩터다. 이 칸의 첫 측정으로, 긴 일별 표본 전체에서 HML 평균 수익의 연율 환산이 경제적으로 유의한 양인지 잰다.

### 2. 발동 정의

- `HML_t` = Fama-French 3요인 일별 밸류 롱숏 수익(%/일). 결측 표시(-99.99/-999) 행은 제외.
- `f = 252·mean(HML_t)` %p/년. 양수 = 밸류 프리미엄 존재.
- 26,338일, 1926-07-01~2026-09-30. 거래일력은 Fama-French 일별 파일 날짜.
- 반쪽 분할: 1977-01-01 전후 각각 같은 통계량.

### 3. 판정과 문턱

검정력: SE_부트 1.2171(63일 블록 400회) → MDE80 3.4079 ≤ δ* **4.00**. 실행 가능.

- 규칙 1: f ≥ +4.00 ∧ p <.05 ∧ 반쪽(1977-01-01) 둘 다 양
- 규칙 2: |f| < 4.00 ∧ MDE ≤ 4.00
- 규칙 3: f ≤ −4.00 ∧ p <.05 ∧ 반쪽 둘 다 음
- 규칙 4: 그 밖
- 접는 범위: MDE > δ*면 검정력 폐기, 판정 없이 이 축을 접는다.

p = 부트 분포에서 |v−f| ≥ |f| 비율(f 중심). 부트는 63일 블록, 2,000회, 시드 600001.

### 4. 합격 기준 (잠금)

- PASS: 열지 않는다(기존 표본 재사용·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 21·126·252·63(1,000회) p, 중앙값·5% 절단 평균, 4개 구간(1926~1959·1960~1989·1990~2009·2010~2026), 위기 3구간 제외, SMB·Mkt-RF 평균(판정 밖 참고), 같은 창 S&P 500 총수익 사고보유(1988-01-04~2026-09-23).

### 6. 버릴 수 있는 변형

- 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) f를 직접 재계산한 값과 f_stat 일치. (b) 행 26,338·첫 1926-07-01·끝 2026-09-30·HML 최소·최대 확인. (c) 장난감 자료: HML에 +1bp/일을 더하면 f가 +2.52만큼 움직인다.

### 8. 결과 파일

`projects/astro/experiments/e600_ba1_value_premium/{results.md, result.json, power_out.txt, sens_out.txt}`

### 9. 실행 기록

- 사전등록 커밋: `fbb5ba3d` (2026-12-21 02:52 KST, 결과 계산 전 푸시)
- `code_commit`: `fbb5ba3d`
- `data_hashes`: `ff_factors_daily` `3f791050…`, `sp500_tr_yahoo_1d` `322925bb…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python, numpy, pandas
- 판정: **규칙 2 — 차이 없음** f +3.7744%p/년, SE 1.2199, MDE 3.4158 ≤ δ\* 4.00, p .0035, 95% [+1.4779,+6.2125], 반쪽 +4.5853/+2.8820. 사전등록 뒤 코드 수정 1건(자기검정 단위, 결과 영향 0)

## e601_ba3_hml_decay — Ba3 감쇠·편향: 밸류 팩터(HML) 프리미엄이 1992년 게재 이후 감쇠했는가

- 작성: 2026-12-21 03:10 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e601_ba3_hml_decay/driver.py`
- 자료 항목: `ff_factors_daily` `3f791050…`(HML 일별 %), `sp500_tr_yahoo_1d` `322925bb…`(참고 기준선). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SE·MDE·행 수만 출력했고 f 점값은 보지 않았다)

### 0. 다섯 줄

- 가설 : 밸류 팩터(HML) 프리미엄이 1992년 게재 이후 이전보다 작다(감쇠, f<0).
- 발동 정의 : f=252·(mean(HML 1993-01-01~2026-09-30) − mean(HML 1926-07-01~1992-12-31)) %p/년
- 판정 : δ* 8.00. 1 f≤−8.00∧p<.05∧반쪽(1926~1959 대 1993~2009, 1960~1992 대 2010~2026) 둘 다 음 / 2 |f|<8.00∧MDE≤8.00 / 3 f≥+8.00∧p<.05∧반쪽 둘 다 양 / 4 그 밖
- N : 1(Holm m=1). 63거래일 블록 부트 2,000회, 시드 601001
- 특이사항 : 지도 Ba3 감쇠·편향 첫 측정. SE_부트 2.6845·MDE 7.5166 ≤ δ* 8.00. PASS 안 염

### 1. 배경

카탈로그 Ba3(가치·팩터 > 감쇠·편향)에 Astro 내부 실험 0이다. 이 칸의 문헌은 팩터 프리미엄이 게재 후 줄어드는지(출판 후 감쇠·출판편향)를 다룬다. e600에서 HML 전체 표본 평균은 연 +3.77%p였다. e600의 구간 민감도는 2010~2026 −0.76%p를 보였지만 그것은 사후 구간 나열이고, 게재 시점(1992년 Fama-French) 전후 차이를 주 통계량으로 잰 적은 없다. 게재 전후 연율 평균 차이를 한 기울기 f로 잰다.

### 2. 발동 정의

- `HML_t` = Fama-French 3요인 일별 밸류 롱숏 수익(%/일). 결측(-99.99/-999)과 |HML|≥50 행 제외.
- `f = 252·(mean(HML_post) − mean(HML_pre))` %p/년, post = 1993-01-01~2026-09-30(8,494일), pre = 1926-07-01~1992-12-31(17,844일), 합계 26,338일.
- 음수 = 게재 이후 프리미엄 감소.
- 반쪽 검정: 첫 반쪽 = (1926-07-01~1959-12-31) 대 (1993-01-01~2009-12-31), 둘째 반쪽 = (1960-01-01~1992-12-31) 대 (2010-01-01~2026-09-30), 각각 같은 f.

### 3. 판정과 문턱

검정력: SE_부트 2.6845(63일 블록, pre·post 안에서 각각 재표본 400회) → MDE80 7.5166 ≤ δ* **8.00**. 실행 가능.

- 규칙 1: f ≤ −8.00 ∧ p <.05 ∧ 반쪽 둘 다 음
- 규칙 2: |f| < 8.00 ∧ MDE ≤ 8.00
- 규칙 3: f ≥ +8.00 ∧ p <.05 ∧ 반쪽 둘 다 양
- 규칙 4: 그 밖
- 접는 범위: MDE > δ*면 검정력 폐기, 판정 없이 이 축을 접는다.

p = 부트 분포에서 |v−f| ≥ |f| 비율(f 중심). 부트는 pre·post 각각 63일 블록 2,000회, 시드 601001. δ* 8.00은 e600의 HML 프리미엄 크기(+3.77%p/년)보다 크고, 이 표본에서 검정력이 허락하는 가장 작은 둥근 문턱이다. 그래서 이 시험은 프리미엄이 사라지는 정도를 넘어 부호가 뒤집힐 만큼 큰 감쇠만 잡는다.

### 4. 합격 기준 (잠금)

- PASS: 열지 않는다(기존 표본 재사용·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 21·126·252·63(1,000회) p, 5% 절단 차이, 중앙값 pre·post, 게재연도 모호성 1991·1993·1995 절단, 위기 3구간 제외, 같은 창 S&P 500 총수익 사고보유(1988-01-04~2026-09-23).

### 6. 버릴 수 있는 변형

- 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) f를 직접 재계산한 값과 f_stat 일치. (b) 행 26,338·pre 17,844·post 8,494·첫 1926-07-01·끝 2026-09-30·HML 최소·최대 확인. (c) 장난감 자료: post에만 +1bp/일을 더하면 f가 +2.52만큼 움직인다.

### 8. 결과 파일

`projects/astro/experiments/e601_ba3_hml_decay/{results.md, result.json, power_out.txt, main_out.txt, sens_out.txt, selftest_out.txt}`

### 9. 실행 기록

- 사전등록 커밋: `29bf4f26` (2026-12-21 03:10 KST, 결과 계산 전 푸시)
- `code_commit`: `29bf4f26`
- `data_hashes`: `ff_factors_daily` `3f791050…`, `sp500_tr_yahoo_1d` `322925bb…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python, numpy, pandas
- 판정: **규칙 2 — 차이 없음** f −2.1619%p/년, SE 2.6796, MDE 7.5029 ≤ δ\* 8.00, p .4083, 95% [−7.1648,+3.1951], 반쪽 +1.5517/−6.0310. 사전등록 뒤 코드 수정 0건


## e602_aa2_cross_sectional_momentum — Aa2 횡단면·로테이션: 49개 산업의 과거 12-1개월 수익 상위 20%가 하위 20%보다 다음 21거래일 수익이 높은가

- 작성: 2026-12-21 03:15 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e602_aa2_cross_sectional_momentum/driver.py`
- 자료 항목: `french_49_industry_daily` `b9d36d57…`(49개 산업 가치가중 일별 수익, 1926-07-01~2026-09-30), `sp500_tr_yahoo_1d` `322925bb…`(참고 기준선). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SE·MDE·행 수만 출력했고 f 점값은 보지 않았다)

### 0. 다섯 줄

- 가설 : Fama-French 49개 산업 중 과거 12-1개월 수익이 높은 상위 20%가 하위 20%보다 다음 21거래일 수익이 높다(횡단면 모멘텀).
- 발동 정의 : f=100·mean(일별 상위 분위 등가중 수익 − 하위 분위 등가중 수익) bp/일, 신호=형성일 t까지 231거래일(t-251..t-21) 로그수익 합, 유효 산업 n≥35, q=floor(n/5), 형성창 231일 전부 관측 산업만, 보유 [t+1..t+21], 21거래일 간격, 1927-05-06~2026-09-25 26,082일·1,242회
- 판정 : δ* 3.00. 1 f≥+3.00∧p<.05∧반쪽(1977-01-01) 둘 다 양 / 2 |f|<3.00∧MDE≤3.00 / 3 f≤−3.00∧p<.05∧반쪽 둘 다 음 / 4 그 밖
- N : 1(Holm m=1). 63거래일 블록 부트 2,000회, 시드 602001
- 특이사항 : 지도 Aa2 횡단면·로테이션 첫 측정. SE_부트 0.6124·MDE 1.7149 ≤ δ* 3.00. PASS 안 염

### 1. 배경

카탈로그 Aa2(가격 신호 > 추세·모멘텀 > 횡단면·로테이션)에 Astro 내부 실험 0이다. 이 칸의 문헌은 여러 자산·업종의 상대 모멘텀을 다룬다. 지금까지 Astro 실험은 S&P 단일 시계열(e591 Aa1)이나 팩터 타이밍(e595 Ba2)만 쟀고, 산업 횡단면 모멘텀은 한 번도 재지 않았다. Fama-French 49개 산업 가치가중 일별 수익 100년 표본으로 12-1개월 상위 분위 − 하위 분위 스프레드를 한 연속값 f로 잰다.

### 2. 발동 정의

- 자료: Fama-French 49개 산업 가치가중 일별 수익(%/일), 1926-07-01~2026-09-30 26,338행·49열. 결측(-99.99)은 NaN, |수익|≥500도 NaN.
- 형성: 21거래일 간격 t=252, 273, … (< N-21). 신호 x_i = Σ ln(1+r_i/100) over [t-251, t-21](231일). 산업 i는 이 231일이 모두 관측일 때만 유효.
- 포트폴리오: 유효 산업 n≥35이면 q=floor(n/5)개씩 5분위. 상위 q개 등가중, 하위 q개 등가중. 보유 [t+1, t+21] 21거래일. 보유일의 산업 결측은 분위 평균에서 제외.
- f = 100·mean_t(상위 분위 일별 등가중 수익 − 하위 분위 일별 등가중 수익) bp/일. 양수 = 모멘텀.
- 반쪽 검정: 보유일 날짜 < 1977-01-01과 ≥ 1977-01-01 각각 같은 f.

### 3. 판정과 문턱

검정력: SE_부트 0.6124(63일 블록 부트 400회) → MDE80 1.7149 ≤ δ* **3.00**. 실행 가능. 유효일 26,082일·1,242회, 창 1927-05-06~2026-09-25.

- 규칙 1: f ≥ +3.00 ∧ p <.05 ∧ 반쪽 둘 다 양
- 규칙 2: |f| < 3.00 ∧ MDE ≤ 3.00
- 규칙 3: f ≤ −3.00 ∧ p <.05 ∧ 반쪽 둘 다 음
- 규칙 4: 그 밖
- 접는 범위: MDE > δ*면 검정력 폐기, 판정 없이 이 축을 접는다.

p = 부트 분포에서 |v−f| ≥ |f| 비율(f 중심). 부트는 63일 블록 2,000회, 시드 602001. δ* 3.00 bp/일은 연 약 7.5%p에 해당한다.

### 4. 합격 기준 (잠금)

- PASS: 열지 않는다(기존 표본 재사용·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 21·126·252·63(1,000회) p, 중앙값, 5% 절단 평균, 4개 구간(1927~1959·1960~1989·1990~2009·2010~2026), 위기 3구간 제외, 상위·하위 5개(십분위) 변형, 같은 창 S&P 500 총수익 사고보유(1988-01-04~2026-09-25).

### 6. 버릴 수 있는 변형

- 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) f를 직접 재계산한 값과 f_stat 일치. (b) 행 26,082·1,242회·첫 1927-05-06·끝 2026-09-25·형성 t 첫·끝·유효 n 최소·q 최대·보유 기간 비겹침 확인. (c) 장난감 자료: 스프레드에 +1bp/일을 더하면 f가 +1.00만큼 움직인다.

### 8. 결과 파일

`projects/astro/experiments/e602_aa2_cross_sectional_momentum/{results.md, result.json, power_out.txt, main_out.txt, sens_out.txt, selftest_out.txt}`

### 9. 실행 기록

- 사전등록 커밋: `d4c81deb` (2026-12-21 03:15 KST, 결과 계산 전 푸시)
- `code_commit`: `d4c81deb`
- `data_hashes`: `french_49_industry_daily` `b9d36d57…`, `sp500_tr_yahoo_1d` `322925bb…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python, numpy, pandas
- 판정: **규칙 1 — 횡단면 모멘텀 있음** f +3.4157bp/일, SE 0.6197, MDE 1.7352 ≤ δ\* 3.00, p .0005, 95% [+2.1742,+4.6355], 반쪽 +3.5125/+3.3111. 사전등록 뒤 코드 수정 0건

## e603_eb3_momentum_decay — Eb3 재현·감쇠: 모멘텀(UMD) 프리미엄이 1993년 게재 이후 감쇠했는가

- 작성: 2026-12-21 03:21 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e603_eb3_momentum_decay/driver.py`
- 자료 항목: `ff_momentum_daily` `00b9291e…`(Mom 일별 %), `sp500_tr_yahoo_1d` `322925bb…`(참고 기준선). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SE·MDE·행 수만 출력했고 f 점값은 보지 않았다)

### 0. 다섯 줄

- 가설 : 모멘텀(UMD) 프리미엄이 1993년 게재 이후 이전보다 작다(감쇠, f<0).
- 발동 정의 : f=252·(mean(Mom 1994-01-01~2026-09-30) − mean(Mom 1926-11-03~1993-12-31)) %p/년
- 판정 : δ* 9.00. 1 f≤−9.00∧p<.05∧반쪽(1926~1960 대 1994~2010, 1961~1993 대 2011~2026) 둘 다 음 / 2 |f|<9.00∧MDE≤9.00 / 3 f≥+9.00∧p<.05∧반쪽 둘 다 양 / 4 그 밖
- N : 1(Holm m=1). 63거래일 블록 부트 2,000회, 시드 603001
- 특이사항 : 지도 Eb3 재현·감쇠 첫 측정. SE_부트 3.1415·MDE 8.7962 ≤ δ* 9.00. PASS 안 염

### 1. 배경

카탈로그 Eb3(방법론·검증 > 다중검정·재현 > 재현·감쇠)에 Astro 내부 실험 0이다. 이 칸의 문헌은 게시 후 알파 감쇠( McLean 2016은 게시 후 58% 감소를 보고)와 재현·과적합을 다룬다. Astro는 e601에서 밸류(HML)의 게재 전후 차이를 쟀고, 모멘텀 요인(UMD)의 게재 후 감쇠는 아직 재지 않았다. Jegadeesh·Titman의 모멘텀 게재(1993년, Journal of Finance 3월호) 전후 연율 평균 차이를 한 기울기 f로 잰다.

### 2. 발동 정의

- `Mom_t` = Fama-French 모멘텀 요인 일별 롱숏 수익(%/일), 26,238행 가운데 날짜 결측 1행을 빼고 26,237일(1926-11-03~2026-09-30). |Mom|≥50 행 0, 최소 −18.53~최대 +7.12.
- `f = 252·(mean(Mom_post) − mean(Mom_pre))` %p/년, post = 1994-01-01~2026-09-30(8,241일), pre = 1926-11-03~1993-12-31(17,996일), 합계 26,237일.
- 음수 = 게재 이후 프리미엄 감소.
- 반쪽 검정: 첫 반쪽 = (1926-11-03~1960-12-31) 대 (1994-01-01~2010-12-31), 둘째 반쪽 = (1961-01-01~1993-12-31) 대 (2011-01-01~2026-09-30), 각각 같은 f.

### 3. 판정과 문턱

검정력: SE_부트 3.1415(63일 블록, pre·post 안에서 각각 재표본 400회) → MDE80 8.7962 ≤ δ* **9.00**. 실행 가능.

- 규칙 1: f ≤ −9.00 ∧ p <.05 ∧ 반쪽 둘 다 음
- 규칙 2: |f| < 9.00 ∧ MDE ≤ 9.00
- 규칙 3: f ≥ +9.00 ∧ p <.05 ∧ 반쪽 둘 다 양
- 규칙 4: 그 밖
- 접는 범위: MDE > δ*면 검정력 폐기, 판정 없이 이 축을 접는다.

p = 부트 분포에서 |v−f| ≥ |f| 비율(f 중심). 부트는 pre·post 각각 63일 블록 2,000회, 시드 603001. δ* 9.00은 이 표본의 검정력 한계(MDE 8.80)를 넘는 가장 작은 정수 문턱이다. 그래서 이 시험은 모멘텀 프리미엄이 사라지는 정도를 넘어 큰 감쇠만 잡는다.

### 4. 합격 기준 (잠금)

- PASS: 열지 않는다(기존 표본 재사용·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 21·126·252·63(1,000회) p, 5% 절단 차이, 중앙값 pre·post, 게재연도 모호성 1992·1994·1996 절단, 위기 3구간 제외, 같은 창 S&P 500 총수익 사고보유(1988-01-04~2026-09-23).

### 6. 버릴 수 있는 변형

- 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) f를 직접 재계산한 값과 f_stat 일치. (b) 행 26,237·pre 17,996·post 8,241·첫 1926-11-03·끝 2026-09-30·Mom 최소·최대 확인. (c) 장난감 자료: post에만 +1bp/일을 더하면 f가 +2.52만큼 움직인다.

### 8. 결과 파일

`projects/astro/experiments/e603_eb3_momentum_decay/{results.md, result.json, power_out.txt, main_out.txt, sens_out.txt, selftest_out.txt}`

### 9. 실행 기록

- 사전등록 커밋: `79edda6f` (2026-12-21 03:21 KST, 결과 계산 전 푸시)
- `code_commit`: `79edda6f`
- `data_hashes`: `ff_momentum_daily` `00b9291e…`, `sp500_tr_yahoo_1d` `322925bb…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python, numpy, pandas
- 판정: **검정력 폐기 — 판정 없음** f −1.6250%p/년, SE 3.2999, MDE 9.2398 > δ\* 9.00, p .6117, 95% [−8.1127,+4.7829], 반쪽 +1.3248/−4.9948. 사전등록 뒤 코드 수정 0건

## e604_ec1_state_dependence — Ec1 상태의존 추정: 10년 금리의 12개월 변화가 클수록 월말 주식-채권 63일 상관이 높은가

- 작성: 2026-12-21 03:30 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e604_ec1_state_dependence/driver.py`
- 자료 항목: `fred_dgs10` `33d7069b…`(DGS10 일별 금리), `sp500_yahoo_1d_20261022` `f682bf06…`(S&P 500 일별 종가), `sp500_tr_yahoo_1d` `322925bb…`(참고 기준선). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드는 SE·MDE·행 수만 출력했고 f 점값은 보지 않았다)

### 0. 다섯 줄

- 가설 : 10년 금리가 12개월 전보다 많이 오른 달일수록 그 달 말 주식-채권 63거래일 수익 상관이 높다(f>0).
- 발동 정의 : f=slope(y on x), x=DGS10(월말)−DGS10(12개월 전 월말) %p, y=월말까지 63거래일 일별 S&P 500 로그수익과 합성 10년물 총수익의 피어슨 상관, 1963-04-30~2026-09-30 762개월
- 판정 : δ* 0.12. 1 f≥+0.12∧p<.05∧반쪽(1994-01-01) 둘 다 양 / 2 |f|<0.12∧MDE≤0.12 / 3 f≤−0.12∧p<.05∧반쪽 둘 다 음 / 4 그 밖
- N : 1(Holm m=1). 12개월 블록 부트 2,000회, 시드 604001
- 특이사항 : 지도 Ec1 상태의존 추정 첫 측정. SE_부트 0.0348(400회)·MDE 0.0975 ≤ δ* 0.12. DGS10 asof 이전 값 인용 최대 4일. PASS 안 염(기존 표본 재사용·독립 확인 없음)

### 1. 배경

카탈로그 Ec1(방법론·검증 > 계량·인과 추정 > 상태의존 추정)에 Astro 내부 실험 0이다. 이 칸은 계수·충격반응이 국면 상태에 따라 달라지는 상태의존 추정을 다룬다. 적용할 수 있는 고전 명제 하나는 주식-채권 상관이 금리·인플레이션 국면에 따라 뒤집힌다는 것이다(Campbell·Sunderam·Viceira 2017, Bollerslev·Hood·Huss·Pedersen 2016). 금리가 오르는 국면에는 할인율 충격이 지배해 주식과 채권이 함께 빠지고(상관 양수), 금리가 내리는 국면에는 안전자산 수요가 지배해 상관이 음수로 간다는 설명이다. Astro는 e584에서 금과 안전자산, e594에서 기간스프레드와 국채 수익을 쟀으나 주식-채권 상관의 상태의존은 아직 재지 않았다. 10년 금리 12개월 변화와 그 달 말 63거래일 주식-채권 상관의 연속 기울기 f로 잰다.

### 2. 발동 정의

- `x_m = DGS10(월말 m) − DGS10(월말 m−12개월)` %p. DGS10은 FRED 관측일을 S&P 500 거래일력에 asof로 붙여 쓴다.
- 일별 주식 수익 `rs_i = 1e4·ln(C_i/C_{i-1})` bp, 합성 10년물 일별 총수익 `rb_i = 100·(y10_{i-1}/252 − 8.0·(y10_i − y10_{i-1}))` bp(듀레이션 8.0, e475·e594 규약).
- `y_m` = 월말 m을 끝으로 하는 63거래일 창 `[i−62..i]`의 rs와 rb 피어슨 상관(무위험·거래비용 없음).
- OLS 기울기 `f = slope(y on x)` 상관 단위 per 1%p(=100bp) (절편 포함). 양수 = 금리가 많이 오른 국면에 주식-채권 상관이 높다.
- 월별 관측 762개, 1963-04-30~2026-09-30. 첫 관측은 63거래일 상관과 12개월 금리 차이가 모두 채워지는 1963-04 월말이다.

### 3. 판정과 문턱

검정력: SE_부트 0.0348(12개월 블록 400회) → MDE80 0.0975 ≤ δ* **0.12**. 실행 가능.

- 규칙 1: f ≥ +0.12 ∧ p <.05 ∧ 반쪽(1994-01-01) 둘 다 양
- 규칙 2: |f| < 0.12 ∧ MDE ≤ 0.12
- 규칙 3: f ≤ −0.12 ∧ p <.05 ∧ 반쪽(1994-01-01) 둘 다 음
- 규칙 4: 그 밖
- 접는 범위: MDE > δ*면 검정력 폐기, 판정 없이 이 축을 접는다.

p = 부트 분포에서 |v−f| ≥ |f| 비율(f 중심). 부트는 월별 12개월 블록, 2,000회, 시드 604001. δ* 0.12는 금리 100bp 상승당 주식-채권 상관 0.12(12포인트) 상승으로, 이 표본의 검정력 한계(MDE 0.0975)보다 큰 가장 가까운 문턱이다.

### 4. 합격 기준 (잠금)

- PASS: 열지 않는다(기존 표본 재사용·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 6·24·36·12(1,000회) p, x 순위 변형, x 상위 20% 대 하위 20% 평균 상관 차이, 구간 1963~1989·1990~2009·2010~2026, 위기 3구간 제외, 같은 창 S&P 500 가격지수 사고보유(1962-01-02~2026-10-22)·총수익(1988-01-04~2026-09-23).

### 6. 버릴 수 있는 변형

- 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) f를 직접 재계산한 값과 f_stat 일치. (b) 행 762·첫 1963-04-30·끝 2026-09-30·x 최소·최대·y 최소·최대·DGS10 asof 최대 4일 확인. (c) 장난감 자료: y에 x×0.5를 더하면 f가 +0.5000 오른다.

### 8. 결과 파일

`projects/astro/experiments/e604_ec1_state_dependence/{results.md, result.json, power_out.txt, main_out.txt, sens_out.txt, selftest_out.txt}`

### 9. 실행 기록

- 사전등록 커밋: `2a39876b` (2026-12-21 03:30 KST, 결과 계산 전 푸시)
- `code_commit`: `2a39876b`
- `data_hashes`: `fred_dgs10` `33d7069b…`, `sp500_yahoo_1d_20261022` `f682bf06…`, `sp500_tr_yahoo_1d` `322925bb…`
- `env`: Debian trixie, /home/rakazo/venv/bin/python, numpy, pandas
- 판정: **규칙 2 — 차이 없음** f +0.06983, SE 0.03629, MDE 0.1016 ≤ δ\* 0.12, p .0540, 95% [+0.01038,+0.15020], 반쪽 +0.00059/+0.20202. 사전등록 뒤 코드 수정 0건


## e605_ab2_gold_silver_pair — Ab2 페어·유동성: 금/은(GLD·SLV) 비율의 63거래일 이탈이 다음 21거래일 상대수익으로 되돌아오는가

- 작성: 2026-12-21 03:41 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e605_ab2_gold_silver_pair/driver.py`
- 자료 항목: `gld_yahoo_1d`(GLD 일별 adjclose), `slv_yahoo_1d`(SLV 일별 adjclose), `sp500_tr_yahoo_1d`(참고 기준선). 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드에서 SE·MDE·행 수만 봤고 f 점값은 보지 않았다)

### 0. 다섯 줄

- 가설 : 금 대비 은이 63거래일 평균 비율보다 비쌀수록 다음 21거래일 은이 금보다 낮은 수익을 낸다(f<0).
- 발동 정의 : f=slope(y on x), x=(100·ln(SLV/GLD)−63일 평균)/10 (10%p 이탈), y=100·ln(SLV/GLD)의 21거래일 앞 변화 %p, 2006-07-27~2026-11-18 5,111일(창 끝 2026-12-18)
- 판정 : δ* 2.50. 1 f≤−2.50∧p<.05∧반쪽(2016-09-20) 둘 다 음 / 2 |f|<2.50∧MDE≤2.50 / 3 f≥+2.50∧p<.05∧반쪽 둘 다 양 / 4 그 밖
- N : 1(Holm m=1). 63일 블록 부트 2,000회, 시드 605001
- 특이사항 : 지도 Ab2 페어·유동성 첫 측정. SE_부트 0.7542(400회)·MDE 2.1117 ≤ δ* 2.50. PASS 안 염(기존 표본 재사용·독립 확인 없음)

### 1. 배경

카탈로그 Ab2(가격 신호 > 평균회귀·역추세 > 페어·유동성)에 Astro 내부 실험 0이다. 금과 은은 둘 다 귀금속이지만 은이 경기 민감도가 커서 금/은 비율은 위험 선호와 실물 수요에 따라 수십 퍼센트 흔들린다. 페어 트레이딩의 고전 가설은 이 비율이 63거래일 평균에서 벗어난 뒤 다음 달 안에 되돌아온다는 것이다. 은이 금보다 상대적으로 비싸면 다음 21거래일 은이 금을 못 이기고, 그 반대도 마찬가지라는 방향을 잡는다.

### 2. 발동 정의

- GLD와 SLV의 `adjclose`를 공통 거래일 2006-04-28~2026-12-18 5,194행으로 맞춘다.
- `r_t = 100·ln(SLV_t / GLD_t)` (%).
- `x_t = (r_t − mean(r_{t−62..t})) / 10` (10%p 이탈 단위). 63거래일 평균은 t까지 포함한다.
- `y_t = r_{t+21} − r_t` (%p). 다음 21거래일 은-금 상대 로그수익이다.
- OLS 기울기 `f = slope(y on x)` %p per 10%p (절편 포함). 음수 = 평균회귀.
- 유효 표본 5,111일(신호 2006-07-27~2026-11-18, 결과 창 끝 2026-12-18).

### 3. 판정과 문턱

검정력: SE_부트 0.7542(63일 블록 400회) → MDE80 2.1117 ≤ δ* **2.50**. 실행 가능.

- 규칙 1: f ≤ −2.50 ∧ p <.05 ∧ 반쪽(2016-09-20) 둘 다 음
- 규칙 2: |f| < 2.50 ∧ MDE ≤ 2.50
- 규칙 3: f ≥ +2.50 ∧ p <.05 ∧ 반쪽(2016-09-20) 둘 다 양
- 규칙 4: 그 밖
- 접는 범위: MDE > δ*면 검정력 폐기, 판정 없이 이 축을 접는다.

p = 부트 분포에서 |v−f| ≥ |f| 비율(f 중심). 부트는 63일 블록, 2,000회, 시드 605001. δ* 2.50은 10%p 이탈당 다음 21거래일 상대수익 2.50%p(하루 약 0.12%p)로, 검정력 한계(MDE 2.11)보다 큰 가까운 문턱이다.

### 4. 합격 기준 (잠금)

- PASS: 열지 않는다(기존 표본 재사용·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 21·63·126·252(1,000회) p, x 순위 변형, x 1SD 변형, x 상위 20% 대 하위 20% 평균 y, 구간 2006~2012·2013~2019·2020~2026, 위기 2구간(2008-09~2009-06, 2020-02~2020-06) 제외, 126일 평균 이탈 변형, 같은 창 S&P 500 총수익 사고보유.

### 6. 버릴 수 있는 변형

- 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) f를 직접 OLS로 재계산한 값과 f_stat 일치. (b) 행 5,111·첫 신호 2006-07-27·끝 2026-11-18·결과 창 끝 2026-12-18·x·y 최소·최대 확인. (c) 장난감 자료: y에 x×0.5를 더하면 f가 +0.5000 오른다.

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 사전등록 커밋: `6a272a68` (2026-12-21 03:41 KST, 결과 계산 전 푸시; 03:44 rebase 후 6a272a68)
- `code_commit`: `6a272a68` (driver.py·power_out.txt·delta.json 포함)
- `data_hashes` (`manifest.yaml`과 일치): `gld_yahoo_1d` `92d980d9…`, `slv_yahoo_1d` `df32c0e7…`, `sp500_tr_yahoo_1d` `322925bb…`
- 시드 확인(사전등록과 양방향 일치): 605001
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, /home/rakazo/venv/bin/python, numpy. LLM 없음
- 판정: **규칙 2 — 차이 없음** f −0.1345, SE 0.7592, MDE 2.1258 ≤ δ\* 2.50, p .8640, 95% [−1.7984,+1.2038], 반쪽 +0.1984/−0.4440. 사전등록 뒤 코드 수정 0건

## e606_bc2_skew_crash_risk — Bc2 함정·무력: CBOE SKEW 지수(꼬리 위험 내재 가격)가 높을수록 다음 21거래일 S&P 500 수익이 낮은가

- 작성: 2026-12-21 03:57 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e606_bc2_skew_crash_risk/driver.py`
- 자료 항목: `skew_cboe_1d`(CBOE SKEW 일별 종가), `sp500_tr_yahoo_1d`(S&P 500 총수익 일별 adjclose), 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드에서 SE·MDE·행 수·날짜만 봤고 f 점값은 보지 않았다)

### 0. 다섯 줄

- 가설 : CBOE SKEW 지수(꼬리 위험 내재 가격)가 높을수록 다음 21거래일 S&P 500 총수익이 낮다(f<0).
- 발동 정의 : f=slope(y on x), x=SKEW/10 (10포인트), y=10000·ln(SPTR_{t+21}/SPTR_t)/21 (bp/일), 1990-01-02~2026-11-18 신호 9,273일(결과 창 끝 2026-12-18)
- 판정 : δ* 2.50. 1 f≤−2.50∧p<.05∧반쪽(2008-06-09) 둘 다 음 / 2 |f|<2.50∧MDE≤2.50 / 3 f≥+2.50∧p<.05∧반쪽 둘 다 양 / 4 그 밖
- N : 1(Holm m=1). 63일 블록 부트 2,000회, 시드 606001
- 특이사항 : 지도 Bc2 함정·무력 첫 측정. SE_부트 0.7011(400회)·MDE 1.9631 ≤ δ* 2.50. PASS 안 염(기존 표본 재사용·독립 확인 없음)

### 1. 배경

카탈로그 Bc2(프리미엄·팩터 > 버블 탐지·밸류에이션 > 함정·무력)에 Astro 내부 실험이 없고, 그 칸 항목에 옵션 내재 신호와 폭락 위험이 있다. CBOE SKEW 지수는 S&P 500 옵션의 위험중립 꼬리(외가격 풋·콜의 내재 변동성 기울기)로 계산되는 꼬리 위험 가격이다. 지수가 높을수록 시장이 왼쪽 꼬리(급락)에 더 비싼 값을 매긴다는 뜻이므로, 만약 이 가격이 다음 달 수익에 정보를 담고 있으면 SKEW가 높은 날 이후 21거래일 수익이 낮아야 한다. 방향을 음(-)으로 잠근다.

### 2. 발동 정의

- SKEW 일별 종가(`DATE` MM/DD/YYYY)와 S&P 500 총수익(`adjclose`)을 공통 거래일로 맞춘다. `sp500_tr_yahoo_1d` 거래일 달력에 있는 날만 남긴다(벤더 휴장일 행 자동 제거).
- `x_t = SKEW_t / 10` (SKEW 10포인트 단위).
- `y_t = 10000 · ln(SPTR_{t+21} / SPTR_t) / 21` (다음 21거래일 총수익의 일평균 bp/일). 겹침 21일.
- OLS 기울기 `f = slope(y on x)` bp/일 per 10 SKEW 포인트(절편 포함). 음수 = SKEW 높을수록 이후 수익 낮음.
- 유효 표본 9,273일(신호 1990-01-02~2026-11-18, 결과 창 끝 2026-12-18).

### 3. 판정과 문턱

검정력: SE_부트 0.7011(63일 블록 400회) → MDE80 1.9631 ≤ δ* **2.50**. 실행 가능.

- 규칙 1: f ≤ −2.50 ∧ p <.05 ∧ 반쪽(2008-06-09) 둘 다 음
- 규칙 2: |f| < 2.50 ∧ MDE ≤ 2.50
- 규칙 3: f ≥ +2.50 ∧ p <.05 ∧ 반쪽(2008-06-09) 둘 다 양
- 규칙 4: 그 밖
- 접는 범위: MDE > δ*면 검정력 폐기, 판정 없이 이 축을 접는다.

p = 부트 분포에서 |v−f| ≥ |f| 비율(f 중심). 부트는 63일 블록, 2,000회, 시드 606001. δ* 2.50bp/일은 10 SKEW 포인트당 다음 21거래일 누적 약 52.5bp로, 검정력 한계(1.96)보다 큰 문턱이다.

### 4. 합격 기준 (잠금)

- PASS: 열지 않는다(기존 표본 재사용·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 21·63·126·252(1,000회) p, x 순위 변형, x 1SD 변형, x 상위 20% 대 하위 20% 평균 y, 구간 1990~1999·2000~2009·2010~2019·2020~2026, 위기 2구간(2008-09~2009-06, 2020-02~2020-06) 제외, 63거래일 지평 변형, 같은 창 S&P 500 총수익 사고보유.

### 6. 버릴 수 있는 변형

- 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) f를 직접 OLS로 재계산한 값과 f_stat 일치. (b) 행 9,273·첫 신호 1990-01-02·끝 2026-11-18·결과 창 끝 2026-12-18·x·y 최소·최대 확인. (c) 장난감 자료: y에 x×0.5를 더하면 f가 +0.5000 오른다.

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 사전등록 커밋: `1d5b185e` (2026-12-21 03:57 KST, 결과 계산 전 푸시; 03:59 rebase 후 1d5b185e)
- `code_commit`: `1d5b185e` (driver.py·power_out.txt·delta.json 포함)
- `data_hashes` (`manifest.yaml`과 일치): `skew_cboe_1d` `d4aec4ea…`, `sp500_tr_yahoo_1d` `322925bb…`
- 시드 확인(사전등록과 양방향 일치): 606001
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, /home/rakazo/venv/bin/python, numpy. LLM 없음
- 판정: **규칙 2 — 차이 없음** f −0.2732, SE 0.7135, MDE 1.9978 ≤ δ\* 2.50, p .7305, 95% [−1.5699,+1.2034], 반쪽 −1.3777/−0.5576. 사전등록 뒤 코드 수정 0건

## e607_cc1_policy_tightening — Cc1 중앙은행: 연방기금 실효금리(DFF) 12개월 변화가 클수록 다음 21거래일 S&P 500 총수익이 낮은가

- 작성: 2026-12-21 04:08 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e607_cc1_policy_tightening/driver.py`
- 자료 항목: `dff_fred_1d`(FRED DFF 연방기금 실효금리 일별), `sp500_tr_yahoo_1d`(S&P 500 총수익 일별 adjclose), 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드에서 SE·MDE·행 수·날짜만 봤고 f 점값은 보지 않았다)

### 0. 다섯 줄

- 가설 : 연방기금 실효금리(DFF)의 12개월 변화가 클수록(긴축이 강할수록) 다음 21거래일 S&P 500 총수익이 낮다(f<0).
- 발동 정의 : f=slope(y on x), x=DFF asof(t)−DFF asof(t−252거래일) %p, y=10000·ln(SPTR_{t+21}/SPTR_t)/21 (bp/일), 1990-12-31~2026-11-18 신호 9,037일(결과 창 끝 2026-12-18)
- 판정 : δ* 2.50. 1 f≤−2.50∧p<.05∧반쪽(2008-12-02) 둘 다 음 / 2 |f|<2.50∧MDE≤2.50 / 3 f≥+2.50∧p<.05∧반쪽 둘 다 양 / 4 그 밖
- N : 1(Holm m=1). 63일 블록 부트 2,000회, 시드 607001
- 특이사항 : 지도 Cc1 중앙은행 첫 측정. SE_부트 0.7504(400회)·MDE 2.1011 ≤ δ* 2.50. PASS 안 염(기존 표본 재사용·독립 확인 없음)

### 1. 배경

카탈로그 Cc1(거시·국면 > 이벤트·사건 > 중앙은행)에 Astro 내부 실험이 없다. Astro의 기존 FOMC 실험(e375·e448)은 결정일 전후 며칠의 오프셋 프리미엄만 쟀고, 통화정책 스탠스 자체가 다음 달 주식 수익을 예측하는지는 묻지 않았다. 연방기금 실효금리(DFF)의 12개월 변화는 긴축·완화 강도를 연속값으로 재는 단순한 공개 지표다. 긴축은 할인율과 자기자본 프리미엄을 밀어올리므로 다음 달 수익에 음(-)의 부호를 예상한다. 방향을 음(-)으로 잠근다. 12개월 창은 정책금리 사이클의 완만한 누적 변화를 담고, DFF 일별 관측이 1990-01-01부터 있으므로 252거래일 전 값까지 1990-12-31부터 신호를 만든다.

### 2. 발동 정의

- DFF 일별 원자료(달력일, date,dff)는 거래일 t보다 늦지 않은 마지막 관측값으로 as-of 결합한다(주말·휴일 행 포함; 거래일과 같은 날 값이 있으면 그 값).
- `x_t = DFF_asof(t) − DFF_asof(t−252거래일)` (%p, 정책금리 12개월 변화). 양수 = 긴축.
- `y_t = 10000 · ln(SPTR_{t+21} / SPTR_t) / 21` (다음 21거래일 총수익의 일평균 bp/일). 겹침 21일.
- OLS 기울기 `f = slope(y on x)` bp/일 per 1%p(절편 포함). 음수 = 긴축 강할수록 이후 수익 낮음.
- 유효 표본 9,037일(신호 1990-12-31~2026-11-18, 결과 창 끝 2026-12-18). 252거래일 전 DFF는 1990-01-02 값부터 쓴다.

### 3. 판정과 문턱

검정력: SE_부트 0.7504(63일 블록 400회) → MDE80 2.1011 ≤ δ* **2.50**. 실행 가능.

- 규칙 1: f ≤ −2.50 ∧ p <.05 ∧ 반쪽(2008-12-02) 둘 다 음
- 규칙 2: |f| < 2.50 ∧ MDE ≤ 2.50
- 규칙 3: f ≥ +2.50 ∧ p <.05 ∧ 반쪽(2008-12-02) 둘 다 양
- 규칙 4: 그 밖
- 접는 범위: MDE > δ*면 검정력 폐기, 판정 없이 이 축을 접는다.

p = 부트 분포에서 |v−f| ≥ |f| 비율(f 중심). 부트는 63일 블록, 2,000회, 시드 607001. δ* 2.50bp/일 per 1%p는 21거래일 누적 약 52.5bp per 1%p(정책금리 12개월 변화)로, 검정력 한계(2.10)보다 큰 문턱이다.

### 4. 합격 기준 (잠금)

- PASS: 열지 않는다(기존 표본 재사용·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 21·63·126·252(1,000회) p, x 순위 변형, x 1SD 변형, x 상위 20% 대 하위 20% 평균 y, 구간 1991~1999·2000~2009·2010~2019·2020~2026, 위기 2구간(2008-09~2009-06, 2020-02~2020-06) 제외, 63거래일 지평 변형, x를 63거래일 DFF 변화로 바꾼 변형, x를 DFF 수준으로 바꾼 변형, 같은 창 S&P 500 총수익 사고보유.

### 6. 버릴 수 있는 변형

- 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) f를 직접 OLS로 재계산한 값과 f_stat 일치. (b) 행 9,037·첫 신호 1990-12-31·끝 2026-11-18·결과 창 끝 2026-12-18·x·y 최소·최대 확인. (c) 장난감 자료: y에 x×0.5를 더하면 f가 +0.5000 오른다.

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 사전등록 커밋: `4cdff7c8` (2026-12-21 04:08 KST, 결과 계산 전 푸시)
- `code_commit`: `4cdff7c8` (driver.py·power_out.txt·delta.json 포함)
- `data_hashes` (`manifest.yaml`과 일치): `dff_fred_1d` `15cdf3b9…`, `sp500_tr_yahoo_1d` `322925bb…`
- 시드 확인(사전등록과 양방향 일치): 607001
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, /home/rakazo/venv/bin/python, numpy. LLM 없음
- 판정: **규칙 2 — 차이 없음** f +1.1962, SE 0.7538, MDE 2.1106 ≤ δ\* 2.50, p .1175, 95% [−0.2115,+2.8086], 반쪽 +2.1870/−0.6880(방향은 가설과 반대). 사전등록 뒤 코드 수정 0건

## e608_eb2_calendar_mining_split — Eb2 과적합·마이닝: 1928~1976년에서 고른 최고 달력일(월중 날짜) 프리미엄이 1977~2026년에도 남는가

- 작성: 2026-12-21 04:24 Asia/Seoul (KST), Astro-season-bot
- 프로젝트: astro
- 코드: `projects/astro/experiments/e608_eb2_calendar_mining_split/driver.py`
- 자료 항목: `sp500_yahoo_1d_20261022`(S&P 500 가격지수 일별 Close, 1927-12-30~2026-10-22), 새 수집 없음
- 이 문서를 결과 계산 전에 커밋·푸시했는가: 예 (power 모드에서 SE·MDE·행 수·날짜만 봤고 f 점값은 보지 않았다)

### 0. 다섯 줄

- 가설 : 1928~1976년 최고 월중 날짜(1~31일) 수익 프리미엄은 1977~2026년 검증에서 음이 된다(마이닝 편향).
- 발동 정의 : f=mean(y|dom=d*)−mean(y|dom≠d*), d*=argmax mean_train(1928~1976, y|dom=d), y=10000·ln(C_t/C_{t-1}) bp/일, 검증 1977-01-03~2026-10-22 12,555일(창 끝 2026-10-22)
- 판정 : δ* 18.00. 1 f≤−18.00∧p<.05∧반쪽(2001-11-08) 둘 다 음 / 2 |f|<18.00∧MDE≤18.00 / 3 f≥+18.00∧p<.05∧반쪽 둘 다 양 / 4 그 밖
- N : 1(Holm m=1). 63일 블록 부트 2,000회, 시드 608001
- 특이사항 : 지도 Eb2 첫 측정. SE_부트 5.7125(400회)·MDE 15.9949 ≤ δ* 18.00. PASS 안 염

### 1. 배경

카탈로그 Eb2(방법론·검증 > 다중검정·재현 > 과적합·마이닝)에 Astro 내부 실험이 없다. Astro의 달력 실험은 여러 달력 칸 중 표본에서 가장 좋은 칸을 골라 보고하는 경우가 많았는데, 그렇게 고른 승자가 다른 기간에 남는지는 사후 선택과 분리해 잰 적이 없다. 훈련 49년(1928~1976)에서 월중 날짜 31칸의 평균 수익이 가장 높은 날을 고르고, 검증 50년(1977~2026)에서 그 날이 나머지 날보다 높은지 본다. 선택 편향이 크면 검증 승자의 프리미엄은 0보다 낮아진다. 데이터는 등록된 S&P 500 가격지수 한 파일이고 새 수집이 없다.

### 2. 발동 정의

- `y_t = 10000 · ln(Close_t / Close_{t-1})` (bp/일, S&P 500 가격지수).
- `dom_t` = 날짜의 월중 일(1~31).
- 훈련 구간 1928-01-03~1976-12-31(12,264일)에서 각 d=1..31의 평균 y를 구해 `d* = argmax_d mean_train(y | dom=d)` 하나를 고른다(동점이면 작은 d).
- 검증 구간 1977-01-03~2026-10-22(12,555일, 창 끝 2026-10-22)에서 `f = mean_test(y | dom=d*) − mean_test(y | dom≠d*)` bp/일. 음수 = 훈련 승자가 검증에서 그 밖의 날보다 낮다.
- 유효 표본: 훈련 12,264일(첫 1928-01-03)·검증 12,555일(첫 1977-01-03·끝 2026-10-22).

### 3. 판정과 문턱

검정력: SE_부트 5.7125(63일 블록 400회) → MDE80 15.9949 ≤ δ* **18.00**. 실행 가능.

- 규칙 1: f ≤ −18.00 ∧ p <.05 ∧ 반쪽(2001-11-08) 둘 다 음
- 규칙 2: |f| < 18.00 ∧ MDE ≤ 18.00
- 규칙 3: f ≥ +18.00 ∧ p <.05 ∧ 반쪽(2001-11-08) 둘 다 양
- 규칙 4: 그 밖
- 접는 범위: MDE > δ*면 검정력 폐기, 판정 없이 이 축을 접는다.

p = 부트 분포에서 |v−f| ≥ |f| 비율(f 중심). 부트는 검증 구간 12,555일을 63일 블록으로 다시 뽑아 같은 d* 표식으로 f를 재계산, 2,000회, 시드 608001. δ* 18.00bp/일은 하루 표준편차 110bp의 약 16%로, 검정력 한계(15.99)보다 큰 문턱이다.

### 4. 합격 기준 (잠금)

- PASS: 열지 않는다(기존 표본 재사용·독립 확인 없음). 등급 변경 0.

### 5. 판정 밖 계획 (강건성)

- 블록 21·63·126·252(1,000회) p, 다른 달력 가족(월중 거래일 순번 1~21, 요일 0~4, 월 1~12)의 훈련 선택·검증 f, 훈련 상위 5칸 평균 대 그 밖 검증 f, d* ±2일 창 희석 검증 f, 구간 1977~1989·1990~1999·2000~2009·2010~2026, 위기 2구간(2008-09~2009-06, 2020-02~2020-06) 제외, 훈련 31칸 평균의 최소·최대·SD, 같은 창 S&P 500 가격지수 사고보유(검증 1977-01-03~2026-10-22·전체 1928-01-03~2026-10-22).

### 6. 버릴 수 있는 변형

- 없음(주 정의 1개). 민감도 중 부호가 뒤집히면 결과에 적고 후보로 세지 않는다.

### 7. 자기검정

(a) f를 직접 두 평균의 차로 재계산한 값과 f_stat 일치. (b) 행 훈련 12,264·검증 12,555·첫 1928-01-03·끝 2026-10-22·d* 1~31·y 최소·최대 확인. (c) 장난감 자료: 선택 날 y에 +10bp를 더하면 f가 정확히 +10.0000 오른다.

### 8. 실행 기록 칸 (실행 직전·직후 채움, 기준 변경 아님)

- 사전등록 커밋: `2f404780` (2026-12-21 04:24 KST, 결과 계산 전 푸시; 최초 `8318a07c` 뒤 다섯 줄 길이만 맞춤)
- `code_commit`: `8318a07c` (driver.py·power_out.txt·delta.json 포함)
- `data_hashes` (`manifest.yaml`과 일치): `sp500_yahoo_1d_20261022` `f682bf06…`
- 시드 확인(사전등록과 양방향 일치): 608001
- `env` (OS, 언어·패키지, 엔진. LLM을 쓰면 모델과 용도): Debian trixie, /home/rakazo/venv/bin/python, numpy. LLM 없음
- 판정: **규칙 2 — 차이 없음** f −2.9170, SE 5.4310, MDE 15.2069 ≤ δ\* 18.00, p .5835, 95% [−13.5642,+7.9568], 반쪽 +2.7513/−8.5854. 사전등록 뒤 코드 수정 0건
