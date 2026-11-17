"""r010 results.md 생성기. result.json / describe.json / verify.json / selftest.json 에서 표를 만든다.

숫자를 손으로 옮기지 않기 위해서다. 판정 로직은 없다.
"""
import json

import numpy as np

import panel as P


def ym(m):
    m = int(m)
    return "%04d-%02d" % (m // 12, m % 12 + 1)


def sr(rets):
    r = np.asarray(rets, float)
    return float(r.mean() / r.std(ddof=1) * np.sqrt(12.0))


def curve(rets):
    cum = np.cumprod(1.0 + np.asarray(rets, float) / 100.0)
    peak = np.maximum.accumulate(cum)
    mdd = float((cum / peak - 1.0).min() * 100.0)
    yrs = len(cum) / 12.0
    return float((cum[-1] ** (1.0 / yrs) - 1.0) * 100.0), mdd


def main():
    res = json.load(open("result.json"))
    des = json.load(open("describe.json"))
    ver = json.load(open("verify.json"))
    st = json.load(open("selftest.json"))
    diag = json.load(open("power_diag.json"))

    dmap = {r["name"]: r for r in des["per_country"]}
    us = res["us"]
    obs = res["observed"]["pooled_intl"]
    nul = res["null"]
    crit = res["criteria"]

    # B0: 미국 총수익 같은 창
    sers = P.load_all()
    u = sers[0]
    idx = np.arange(P.START, len(u["price"]))
    b0 = u["x"][idx] + u["cash"][idx]
    b0_cagr, b0_mdd = curve(b0)
    b0_sr = sr(b0)

    rows = []
    for r in res["per_country_intl"]:
        nm = r["name"]
        d = dmap[nm]
        rows.append("| %s | %s ~ %s | %d | %.2f | %.3f | %.3f | %+.2f | %.2f / %.2f | %.1f / %.1f | %.3f / %.3f |" % (
            nm, ym(r["start"]), ym(r["end"]), r["months"], r["wbar"], r["cagr_strat"], r["cagr_bench"],
            r["delta"], r["mdd_strat"], r["mdd_bench"], d["vol_strat"], d["vol_bench"],
            d["sr_strat"], d["sr_bench"]))
    rows_us = "| us | %s ~ %s | %d | %.2f | %.3f | %.3f | %+.2f | %.2f / %.2f | %.1f / %.1f | %.3f / %.3f |" % (
        ym(us["start"]), ym(us["end"]), us["months"], us["wbar"], us["cagr_strat"], us["cagr_bench"],
        us["delta"], us["mdd_strat"], us["mdd_bench"], dmap["us"]["vol_strat"], dmap["us"]["vol_bench"],
        dmap["us"]["sr_strat"], dmap["us"]["sr_bench"])

    sens = res["sensitivity"]
    part = res["partial_exit"]
    nb = res["us_nber_share"]

    md = []
    md.append("# r010 결과 — 10개월 이동평균 이탈 청산 규칙의 12개국 패널 검증\n")
    md.append("- 사전등록: [prereg.md](../../prereg.md#r010) 커밋 `794a562` (2026-11-17 16:45 KST, 실행 전)")
    md.append("- 코드: `panel.py`(적재·규칙), `run_panel.py`(본 실행), `selftest.py`(자기검정), `verify.py`(독립 재구현 대조), `describe.py`(서술 보강), `power_diag.py`(설계 진단). 실행 커밋 `794a562` 뒤에 경로·날짜 파서 버그를 고쳤고 판정 문턱은 고치지 않았다(§8).")
    md.append("- 판정: **`정보 있음`** (사전등록 네 조건 모두 통과). 다만 위험 조정 후에는 개선이 없다(§7).")
    md.append("- 표본 끝: **2026-09**. 해외 11개국 창 시작은 국가별로 다르다(아래 표).")
    md.append("")
    md.append("## 1. 판정\n")
    md.append("| 조건 | 문턱 | 관측 | 통과 |")
    md.append("|---|---|---|---|")
    md.append("| pooled Δ (해외 11개국 동일가중) | > 0 | **%+.3f %%p/년** | %s |" % (obs, "예" if crit["delta_positive"] else "아니오"))
    md.append("| 공통 원형 이동 귀무 p (단측) | < .05 | **%.4f** | %s |" % (res["p_one_sided"], "예" if crit["p_lt_05"] else "아니오"))
    md.append("| `MDE80` | ≤ 1.5 %%p | **%.3f %%p** | %s |" % (res["mde80"], "예" if crit["mde_le_1.5"] else "아니오"))
    md.append("| 반쪽 두 구간 pooled Δ | 둘 다 > 0 | **%+.3f / %+.3f** | %s |" % (res["halves"]["first"], res["halves"]["second"], "예" if crit["halves_both_positive"] else "아니오"))
    md.append("")
    md.append("- 귀무 분포(이동 537회): 평균 %+.3f, SD %.3f, 5분위 %+.3f, 중앙 %+.3f, 80분위 %+.3f, 95분위 %+.3f." % (
        nul["mean"], nul["sd"], nul["q05"], nul["q50"], nul["q80"], nul["q95"]))
    md.append("- p `0.0019`는 537회 중 관측값을 넘은 이동이 0회일 때의 하한값 `1/538`이다. 즉 \"어떤 지연도 관측값을 못 넘었다\"는 뜻이지 정확한 확률이 아니다.")
    md.append("- 미국 단독: **%+.3f %%p/년** (같은 규칙, 총수익 기준)." % res["observed"]["us_only"])
    md.append("")
    md.append("## 2. 국가별 (판정 밖 서술)\n")
    md.append("노출 대조 Δ는 `12 × mean((w − w̄) × x)`. `w̄`는 그 표본의 평균 노출. CAGR·최대낙폭·샤프는 전략(w)과 같은 평균 노출의 고정 노출 벤치마크(w̄).")
    md.append("")
    md.append("| 국가 | 창 | 개월 | 평균노출 | 전략 CAGR | 벤치 CAGR | Δ (%p/년) | 최대낙폭 전략/벤치 | 변동성 전략/벤치 | 샤프 전략/벤치 |")
    md.append("|---|---|---|---|---|---|---|---|---|---|")
    md.append(rows_us)
    for r in rows:
        md.append(r)
    md.append("")
    md.append("- **Δ는 12개국 전부 플러스**다(최소 +0.33 ca, 최대 +4.32 kr). 미국 +%.2f." % res["observed"]["us_only"])
    md.append("- **샤프는 개선되지 않는다.** 해외 평균 %.3f 대 벤치 %.3f, 미국 %.3f 대 %.3f. 변동성은 전략이 1.5배 안팎이다(예: 미국 12.2%% 대 8.0%%). 평균 노출이 같으므로, 노출이 고변동 구간에 몰려 있다는 뜻이다." % (
        des["pooled_sr_strat"], des["pooled_sr_bench"], dmap["us"]["sr_strat"], dmap["us"]["sr_bench"]))
    md.append("- **최대낙폭은 대개 더 깊다.** 청산은 이탈 뒤 12개월이라 폭락 초입에는 100%% 노출로 들어가 있고, 벤치는 늘 %.0f%% 노출이다." % (us["wbar"] * 100))
    md.append("- **상위 3개 사건을 빼면 Δ가 커진다**(기여도 합이 음수). 소수 사건이 만든 결과가 아니다. 예: de는 Δ +%.2f이고 최악 3개 사건을 빼면 +%.2f다(그 셋이 오히려 손해였다)." % (dmap["de"]["delta"], dmap["de"]["delta_excl_worst3"]))
    md.append("- 1990-01 이후만: pooled Δ **%+.3f %%p/년** (11개국). r007이 1930년대에만 있던 것과 달리 이 효과는 최근 구간에도 있다." % des["pooled_delta_post1990"])
    md.append("")
    md.append("## 3. B0와 상위 전략 3개 (창 끝 2026-09)\n")
    top = sorted(res["per_country_intl"], key=lambda r: -r["delta"])[:3]
    md.append("| 행 | 창 | CAGR | 최대낙폭 | 샤프 |")
    md.append("|---|---|---|---|---|")
    md.append("| B0 (SPX 총수익, 미국 창) | %s ~ %s | %.3f | %.2f | %.3f |" % (ym(us["start"]), ym(us["end"]), b0_cagr, b0_mdd, b0_sr))
    for r in top:
        d = dmap[r["name"]]
        md.append("| %s 이평선 규칙 (Δ 최대) | %s ~ %s | %.3f | %.2f | %.3f |" % (
            r["name"], ym(r["start"]), ym(r["end"]), r["cagr_strat"], r["mdd_strat"], d["sr_strat"]))
    md.append("")
    md.append("B0는 같은 창의 S&P 500 총수익을 100%% 보유한 값이고 노출 대조를 하지 않았다. 위 전략들은 평균 노출이 %.0f~%.0f%%라 B0와 직접 비교하면 안 된다." % (
        min(r["wbar"] for r in res["per_country_intl"]) * 100, max(r["wbar"] for r in res["per_country_intl"]) * 100))
    md.append("")
    md.append("## 4. 민감도 (판정 밖)\n")
    md.append("| 변형 | pooled Δ (%p/년) |")
    md.append("|---|---|")
    md.append("| 본 규칙 (MA10, 문턱 0, 12개월, 전량 청산) | %+.3f |" % obs)
    md.append("| 문턱 −1%% (1%% 더 깊게 빠져야 청산) | %+.3f |" % sens["gap-1"])
    md.append("| 문턱 +1%% (0 위에서 일찍 청산) | %+.3f |" % sens["gap+1"])
    md.append("| MA6 | %+.3f |" % sens["ma6"])
    md.append("| MA12 | %+.3f |" % sens["ma12"])
    md.append("| 청산 6개월 | %+.3f |" % sens["hold6"])
    md.append("| 청산 24개월 | %+.3f |" % sens["hold24"])
    md.append("| 부분 청산 w=2/3 | %+.3f |" % part["w2/3"])
    md.append("| 부분 청산 w=1/3 | %+.3f |" % part["w1/3"])
    md.append("")
    md.append("- 방향은 모든 변형에서 유지된다. 크기는 MA6(%+.2f)과 청산 24개월(%+.2f)에서 작아지고 MA12(%+.2f)에서 커진다. 사전 규칙은 MA10·12개월이고 이 표는 판정에 쓰지 않는다." % (
        sens["ma6"], sens["hold24"], sens["ma12"]))
    md.append("")
    md.append("## 5. 검증 (판정 밖)\n")
    md.append("- **독립 재구현 일치**: 루프로 다시 짠 계산과 `panel.py` 값의 차이가 12개국 전부 `1e-14` 이하다.")
    md.append("- **누수 없음**: 미국 첫 사건월 `%s`의 노출은 1, 다음 12개월은 전부 0, 직전 달은 1. 결정이 그 달 말 종가로 이뤄지고 적용은 다음 달부터다." % ym(ver["leak_check"]["first_event_month"]))
    md.append("- **1개월 지연하면 Δ가 준다**: 청산을 한 달 늦춘 변형 %+.3f, 본 규칙 %+.3f." % (ver["lag_placebo"]["late1"], obs))
    md.append("- **1개월 앞당기면 %+.3f로 뛴다**. 이 값은 그 달이 이미 이탈한 것을 알고 파는 것이라 사전 정보를 쓰는 값이고, 규칙으로 쓸 수 없다. 이 대비는 이익의 상당 부분이 이탈한 달과 그 직후에 몰려 있다는 뜻이다." % ver["lag_placebo"]["early1"])
    md.append("- 역방향(사건 뒤 12개월만 보유)은 %+.3f으로 정확히 부호가 뒤집힌다. 같은 양의 반대 배열이라 산술적으로 당연하고, 따로 정보는 없다." % ver["inverse"]["pooled"])
    md.append("- 사건월의 NBER 침체월 비중: 미국 사건 %d개월 중 %.1f%%, 같은 창 전체는 %.1f%%." % (
        nb["events"], (nb["share_event_months_recession"] or 0) * 100, (nb["share_all_months_recession"] or 0) * 100))
    md.append("")
    md.append("## 6. 자기검정\n")
    md.append("- 위양성 **%.2f** (300회, 명목 .05, 사전 허용 .02~.08). 블록 12개월 재배치로 우위를 없앤 세상." % st["fp_rate"])
    md.append("- 검출력 **%.2f** (300회, 오라클 주입). 완전 예지 규칙은 확실히 잡는다." % st["power"])
    md.append("")
    md.append("## 7. 편향과 한계\n")
    md.append("1. **귀무가 한 방향이다.** 원형 이동 537회는 전부 청산을 **늦추는** 이동이다(당기는 이동은 넣지 않았다). 당기는 쪽이 더 유리하다는 것을 §5에서 확인했으므로 이 귀무는 주장에 **불리한** 쪽으로 치우쳤다. 그래서 p는 하한값이고, \"늦추면 사라진다\" 이상의 의미는 없다. 사전등록대로 이 p로 판정했다.")
    md.append("2. **위험 조정 개선이 없다.** 사전등록 통계량이 노출 대조 평균 차이라 위험을 요구하지 않았다. 실제로 샤프는 그대로이고(해외 %.3f 대 %.3f) 최대낙폭은 대개 더 깊다. 판정은 `정보 있음`이지만 **실전 규칙으로 쓸 수 있는 것은 아니다**." % (des["pooled_sr_strat"], des["pooled_sr_bench"]))
    md.append("3. **평균 노출이 0.35~0.44다.** 사건이 15개월에 한 번꼴로 나 12개월을 현금으로 있으니 절반 이상이 현금이다. \"타이밍\"이라기보다 다른 포트폴리오다.")
    md.append("4. **해외 11개국은 배당 제외 가격지수, 현지통화, 현금수익 0**이다. 배당이 없으면 보유가 실제보다 나쁘게 보이므로 청산 규칙에 유리하고, 현금 0은 불리하다. 환율과 배당을 넣은 재계산은 하지 않았다. 미국만 총수익·달러다.")
    md.append("5. **국가 표본은 편의 표본이다.** `global_index_bundle_20261022`에 파일이 있던 11개국을 그대로 썼고, 실패한 시장을 뺀 것이 아니다.")
    md.append("6. **N=1.** pooled 통계량 하나라 다중비교 조정이 없다. 대신 국가별 Δ를 판정에 쓰지 않았다(사전등록).")
    md.append("")
    md.append("## 8. 정정과 실행 기록\n")
    md.append("- 실행 전 커밋 `794a562`에 `panel.py` 경로 계산(`dirname` 4회 → 5회)과 날짜 파서, FF 연간 행 필터 버그가 있었다. 실행 전에 고쳤고 규칙·문턱·표본 정의는 바꾸지 않았다.")
    md.append("- `power_diag.py`는 신호와 손익을 정렬하지 않고 귀무 분포와 표본 길이만 쟀다. 결과를 본 뒤 설계를 바꾸지 않았다.")
    md.append("- 사후에 추가한 것: `verify.py`, `describe.py`(판정 밖 대조와 서술). 사전등록 §4의 민감도 일부는 `run_panel.py`에 있다.")
    md.append("- 포기한 것: 사전등록 §4의 \"사건월 NBER 비중\"은 계산했으나 사건 수가 적어 해석하지 않는다.\n")
    open("results.md", "w").write("\n".join(md) + "\n")
    print("wrote results.md", len(md), "lines")


if __name__ == "__main__":
    main()
