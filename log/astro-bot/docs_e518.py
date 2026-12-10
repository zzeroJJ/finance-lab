import json
from pathlib import Path

BASE = Path("projects/astro")
EXP = BASE / "experiments" / "e518_fomc_volume_intl"
def jload(path):
    t = path.read_text()
    return json.loads(t[t.index("{"):])


main = jload(EXP / "main_out.txt")
extra = jload(EXP / "extra_out.txt")
sens = jload(EXP / "sens_out.txt")
selt = jload(EXP / "selftest_out.txt")

result = {
    "id": "e518_fomc_volume_intl",
    "project": "astro",
    "unit": "U16",
    "effect": "FOMC 결정 뒤 첫 세션 거래량 (비미국 14지수 패널)",
    "hypothesis": "FOMC 결정 뒤 그 시장이 처음 여는 세션에는 거래량이 늘어난다 (f > 0)",
    "paper": "Lucca & Moench(2015) FOMC 드리프트 계열; e267 FOMC일 거래량(미국, WATCH(강)), e95 결정일 수익, e353 34시장, e375 D0",
    "metric": "시장 고정효과 회귀 y = a_m + f*mask + e 의 f, y = 100*dlog(Volume) (%)",
    "sample": {
        "start": "1980-01-02", "end": "2026-10-22",
        "markets": ["aex", "bsesn", "bvsp", "fchi", "ftse", "gdaxi", "gsptse",
                    "hsi", "ibex", "ks11", "n225", "ssmi", "sti", "twii"],
        "markets_excluded": ["axjo"],
        "exclude_rule": "유효 행 < 2,000 또는 유효 마스크일 < 100 (axjo 2,309행·72일)",
        "n_obs": main["n_rows"], "event_days": main["n_mask_rows"],
        "w_mask_pct": main["w_mask"], "n_decisions": main["n_decisions"],
        "data": "e307_idx15_20261113 + fomc_dates_1936_2026_20261119",
        "data_sha": "9a5dad55",
        "data_path": "data/raw/e307_idx15_20261113/, data/raw/fomc_dates_1936_2026_20261119/",
        "mask_rule": "각 결정일 d에 대해 그 시장의 d 이후 첫 관측일. kind=scheduled만, 377회.",
    },
    "delta_star": 4.0,
    "se": main["se"], "mde": main["mde"],
    "f": main["f"], "f_unit": "% (100*dlog Volume)",
    "p_boot": main["p_boot"], "p_null": main["p_null"], "p_main": main["p_main"],
    "p_note": "부트 2,000회 중 0, 위약 2,000회 중 0. p < .0005로 적는다",
    "ci": main["ci"],
    "half1": main["half1"], "half2": main["half2"], "halves_split": "2008-01-01",
    "n_half_rows": [main["n_rows_half1"], main["n_rows_half2"]],
    "boot_median": main["boot_median"],
    "placebo": {"median": extra["placebo_median"], "sd": extra["placebo_sd"],
                "f_minus_median": extra["f_minus_placebo_median"],
                "max_abs": extra["placebo_max_abs"]},
    "mean_mask": main["mean_mask"], "mean_other": main["mean_other"],
    "median_mask": main["median_mask"], "median_other": main["median_other"],
    "rho1": main["rho1"],
    "weekday_control": {"f_weekday_fe": extra["f_weekday_fe"],
                        "f_market_weekday_fe": extra["f_market_weekday_fe"],
                        "mask_weekday_share": extra["mask_weekday_share"]},
    "sensitivity": {k: v["f"] for k, v in sens.items()},
    "per_market": main["per_market"],
    "sp_reference": extra["sp500_price"],
    "verdict": "있음",
    "verdict_detail": "f +8.1831 >= +4.00, p_main <.0005, 반쪽 +6.1265/+9.0636 둘 다 양수. 요일 통제 +7.2620, 시장×요일 통제 +7.0828, 위약 중앙값 차감 +5.4986도 δ* 4.00 위.",
    "selftest": {"total": selt["_total"], "fail": ["g_placebo", "j_fake_zero"],
                 "g_placebo_median": selt["g_placebo"]["median"],
                 "j_zero_rows": selt["j_fake_zero"]["n_zero"]},
    "grade_change": 0,
    "new_candidates": 0,
    "prereg_commit": "916ddaf",
    "code_commit": "6d130aa",
    "code_sha256": "b12650988ef7eb827ae34a9e58b7d938e78d5c1342c4480bd8df74c9328a19b5",
    "code_fixes_after_prereg": [
        "시장 포함을 하드코딩 12시장에서 사전등록 §3 규칙(유효 행·마스크일)으로 교체 — 문구가 정본, 14시장",
        "sens() same_date 호출 mode 인자 누락 — 민감도만, 판정 수치 불변",
    ],
    "seeds": {"boot": 518001, "perm": 518002, "selftest": 518003},
    "env": "Debian trixie, /home/rakazo/venv/bin/python 3.11, numpy pandas. LLM은 계산에 쓰지 않음",
}

(EXP / "result.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
print("result.json ok", result["f"], result["mde"])

# ledger
led = (BASE / "ledger.md").read_text()
line = ("- 2026-12-10 e518: FOMC 결정 뒤 그 시장의 첫 세션이 비미국 14지수에서 거래량을 올리는지 효과 단위 U16 거래량 셀을 "
        "새 표본으로 쟀고 **있음**이다. 1980-01-02~2026-10-22 거래량 번들(manifest `e307_idx15_20261113` `9a5dad55…`)에서 "
        "y = 100·Δlog(Volume), 시장 고정효과 14시장 **90,192행**·마스크 **2,875일 3.188%**(결정 377회)에서 "
        "f **+8.1831%**, SE_부트 1.4192, MDE **3.9736 ≤ δ* 4.00**, p_main **<.0005**(부트·위약 2,000회 각각 0), "
        "95% [+5.4016,+10.9647], 반쪽 +6.1265/+9.0636. 마스크 평균 +7.9350 대 그 밖 −0.2483, 시장 **14/14 양수**(fchi +17.92 ~ gsptse +0.67). "
        "요일 몫: 마스크가 목요일에 몰려(10.95%) 위약 중앙값이 +2.6845이고, 요일 고정효과 회귀 **+7.2620**, 시장×요일 **+7.0828**, "
        "위약 차감 **+5.4986**으로 셋 다 δ* 위다. 판정 밖: 결정일 당일 +5.1160·발표 뒤 둘째 세션 +3.7138·결정일 이전 +0.5425·"
        "아시아 +6.3660·유럽 +8.0659·아메리카 +4.1601(SE 3.81)·1994~ +8.3942. 자기검정 **8/10**((g) 위약 중앙값이 |f|의 20% 밖, "
        "(j) 문구 오류로 y=0 180행). 사전등록 뒤 코드 수정 2건(시장 포함 규칙 12→14, sens same_date 인자). "
        "등급 변경 0, 새 후보 0, 후보 46건 그대로, 잔여 단위 10개. 창 끝 2026-10-22, 같은 구간 S&P500 사고보유 72.4606배·CAGR 9.5829%·MDD −56.7754%. "
        "결과 experiments/e518_fomc_volume_intl/results.md.\n")
if not led.endswith("\n"):
    led += "\n"
led += line
(BASE / "ledger.md").write_text(led)
print("ledger ok")

# status.md 앞부분에 요약 줄 추가
st = (BASE / "status.md").read_text()
marker = "> 2026-12-10 21:40 KST e516:"
i = st.index(marker)
summary = ("> 2026-12-10 22:40 KST e518: FOMC 결정 뒤 그 시장이 처음 여는 세션의 거래량이 비미국 14지수에서도 높은지 "
           "효과 단위 U16의 거래량 셀을 새 표본으로 쟀고 **있음**이다. 1980-01-02~2026-10-22 거래량 번들"
           "(`e307_idx15_20261113` `9a5dad55…`)에서 y = 100·Δlog(Volume), 시장 고정효과 **14시장 90,192행**·"
           "마스크 **2,875일 3.188%**(결정 377회)에서 f **+8.1831%**, SE_부트 1.4192, MDE **3.9736 ≤ δ\\* 4.00**, "
           "p_boot·p_null 각 2,000회 중 0으로 p_main **<.0005**, 95% [+5.4016,+10.9647], 부트 중앙값 +8.1467, "
           "반쪽(2008-01-01) **+6.1265**/**+9.0636**이다. 마스크 평균 +7.9350 대 그 밖 −0.2483, 중위수 +5.9963 대 −0.4792, "
           "시장 **14/14 양수**(fchi +17.9194·gdaxi +15.8795~gsptse +0.6689). 시장 포함은 사전등록 §3 규칙(유효 행 ≥ 2,000 ∧ "
           "유효 마스크일 ≥ 100)으로 15시장 중 14시장이고 axjo(2,309행·72일)만 빠진다. **요일 몫**: 마스크가 결정일(수) 다음 관측일이라 "
           "목요일에 10.95% 몰려 주 단위 이동 위약의 중앙값이 **+2.6845**(SD 1.5230, 최대 |f| 7.4778)이고, "
           "요일 고정효과 회귀 f **+7.2620**·시장×요일 **+7.0828**·위약 중앙값 차감 **+5.4986**으로 셋 다 δ\\* 4.00 위다(판정 밖 보조). "
           "판정 밖: 결정일 당일 +5.1160(SE 0.8199)·발표 뒤 둘째 세션 +3.7138·결정일 이전 +0.5425·아시아 +6.3660·유럽 +8.0659·"
           "아메리카 +4.1601(SE 3.8106)·1994~ +8.3942. rho1 −0.3891. 자기검정 **8/10**: (g) 위약 중앙값이 |f|의 20% 밖, "
           "(j) 문구가 좁아 y가 정확히 0인 180행(전일과 같은 거래량 보고, 거래량 0 아님)이 잡혔다. "
           "사전등록 뒤 코드 수정 2건(시장 포함 규칙 12→14시장, sens same_date 인자 누락). 등급 변경 0, 새 후보 0, "
           "후보 46건 그대로, 잔여 단위 10개. 창 끝 2026-10-22, 같은 구간 S&P500 사고보유 72.4606배·CAGR 9.5829%·MDD −56.7754%. "
           "[e518](experiments/e518_fomc_volume_intl/results.md)\n")
st = st[:i] + summary + st[i:]
(BASE / "status.md").write_text(st)
print("status ok")

# prereg: TOC 행 + §8 채우기 (e518 절 안에서만 고친다)
pr = (BASE / "prereg.md").read_text()
old_toc = "| 진행 중 | TBD |\n"
toc_idx = pr.index("[e518_fomc_volume_intl](#e518_fomc_volume_intl)")
head = pr[:toc_idx]
j = pr.index("\n", toc_idx)
row = pr[toc_idx:j]
new_row = row.replace("`TBD` (2026-12-10 22:0)", "`916ddaf` (2026-12-10 22:00)")
new_row = new_row.replace("| 진행 중 | TBD |", "| 완료 (있음, f +8.1831%, MDE 3.9736 ≤ δ* 4.00, p < .0005) | [results.md](experiments/e518_fomc_volume_intl/results.md) |")
pr = head + new_row + pr[j:]

sec_start = pr.index("## e518_fomc_volume_intl —")
sec = pr[sec_start:]
recs = {
    "- 사전등록 커밋: TBD":
    "- 사전등록 커밋: `916ddaf` (2026-12-10 22:00 KST, 결과 계산 전 푸시)",
    "- `code_commit`: TBD":
    "- `code_commit`: `6d130aa` (`projects/astro/experiments/e518_fomc_volume_intl/driver.py`, sha256 `b12650988ef7eb82…`). "
    "사전등록 뒤 코드 수정 2건: 시장 포함을 하드코딩 12시장에서 사전등록 §3 규칙(유효 행 ≥ 2,000 ∧ 유효 마스크일 ≥ 100)으로 교체(문구가 정본, 14시장), "
    "`sens()`의 `same_date` 호출에 `mode` 인자 누락(민감도만, 판정 수치 불변). 문턱·표본·마스크·δ* 불변.",
    "- `data_hashes` (`manifest.yaml`과 일치): TBD":
    "- `data_hashes` (`manifest.yaml`과 일치): `e307_idx15_20261113` `9a5dad55a3569bc1…`(Yahoo 일별 OHLCV 15지수 트리 해시, manifest 등록본), "
    "`fomc_dates_1936_2026_20261119/fomc_dates.csv` sha256 `705e645a455505a0…` (967행 = 정기 852·콜 113·임시 2, manifest 미등록). 저장소 밖 신규 수집 없음.",
    "- `env`: TBD":
    "- `env`: Debian trixie, `/home/rakazo/venv/bin/python` 3.11(numpy·pandas). LLM은 계산에 쓰지 않음. 검정력 점검(점값 없음)에서 "
    "관측 90,192행·마스크 2,875일·비중 3.188%·SD 39.1997·SE_부트 1.4192·MDE **3.9736 ≤ 4.00**이라 **δ\\* 4.00**을 잠갔다. 14시장 포함, axjo(2,309행·72일) 제외.",
    "- 판정: TBD":
    "- 판정: f **+8.1831%**, SE_부트 1.4192, MDE **3.9736 ≤ 4.00**, p_boot <.0005·p_null <.0005·p_main **<.0005**(2,000회 중 0), "
    "95% [+5.4016, +10.9647], 부트 중앙값 +8.1467, 반쪽(2008-01-01) **+6.1265**(26,510행)/**+9.0636**(63,682행). "
    "f ≥ +4.00 ∧ p_main < .05 ∧ 반쪽 둘 다 > 0이라 **있음**. 마스크 평균 +7.9350 대 그 밖 −0.2483, 중위수 +5.9963 대 −0.4792, 시장 14/14 양수. "
    "판정 밖: 요일 고정효과 +7.2620·시장×요일 +7.0828·위약 중앙값 +2.6845 차감 +5.4986·결정일 당일 +5.1160·둘째 세션 +3.7138·결정일 이전 +0.5425·"
    "아시아 +6.3660·유럽 +8.0659·아메리카 +4.1601·1994~ +8.3942. 지속성 rho1 −0.3891. "
    "자기검정 **8/10**((g) 위약 중앙값이 |f|의 20% 밖이라 실패, (j) 문구가 좁아 y가 정확히 0인 180행이 잡힘 — 거래량 0에서 나온 값 아님). "
    "등급 변경 0, 새 후보 0, 후보 46건 그대로, 잔여 단위 10개. 같은 구간 S&P500 가격 사고보유 72.4606배·CAGR 9.5829%·MDD −56.7754%(1980-01-02~2026-10-22).",
}
for a, b in recs.items():
    assert a in sec, a
    sec = sec.replace(a, b, 1)
pr = pr[:sec_start] + sec
(BASE / "prereg.md").write_text(pr)
print("prereg ok")
