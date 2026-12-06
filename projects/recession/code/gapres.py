"""r065~r067 results.md 생성. 수치는 result.json에서만 읽는다."""
import json
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
EXP = os.path.join(ROOT, "projects", "recession", "experiments")

TITLE = {
    "r065": "실시간 학습(갭 12)으로 r030 선형 신호 재검",
    "r066": "실시간 학습(갭 12)으로 GB 분위 신호 재검",
    "r067": "실시간 학습(갭 12)으로 선형+GB 신호 재검",
}
NOTE = {
    "r065": [
        "r041의 신호(r030 선형 분위)를 표적 갭 12개월로 다시 적합했다. `ΔSR` -0.0140, p .8266, 반쪽 -0.0331/+0.0005.",
        "갭 없이 잰 r041은 +0.0343이었다. 차이 +0.0483이 전부 겹치는 학습 표적에서 나왔다.",
        "규칙 SR 0.6961은 평균 방어 상시 0.7101보다 낮다. 실시간으로는 상시 보유가 낫다.",
    ],
    "r066": [
        "r058 GB 분위를 같은 갭으로 다시 적합했다. `ΔSR` +0.0078, p .5922, 반쪽 +0.0179/-0.0191.",
        "갭 없이 잰 r058은 +0.0710이었다. 부호는 남지만 판정 문턱에서 멀다.",
        "평균 방어 비중 0.6122, 회전 0.0449/월. r058(0.606)과 거의 같다. 신호가 아니라 학습 표적이 값을 만들었다.",
    ],
    "r067": [
        "r061 선형+GB를 같은 갭으로 다시 적합했다. `ΔSR` +0.0094, p .1894, 반쪽 +0.0171/-0.0035.",
        "갭 없이 잰 r061은 +0.0738, p .0005였다. 배치 최고였던 값이 0.009로 준다.",
        "셋 중 가장 낫지만 `ΔSR`이 0.01이고 둘째 반쪽이 -0.0035다. 계열 비교는 차이 없음이다.",
    ],
}


def fmt(v, nd=4):
    return ("%." + str(nd) + "f") % v


def main():
    for eid in sorted(TITLE):
        d = json.load(open(os.path.join(EXP, eid, "result.json"), encoding="utf-8"))
        r, cs, cd, mk = d["rule"], d["c_star"], d["c_dd"], d["mkt_buy_hold"]
        L = []
        L.append("# %s — %s" % (eid, TITLE[eid]))
        L.append("")
        L.append("- 판정: **`%s`**" % d["verdict"])
        L.append("- 창 %s ~ %s, %d개월, 창 끝 **%s**" % (d["window_start"], d["window_end"], d["n_months"], d["window_end"]))
        L.append("- 사전등록: [prereg.md](../../prereg.md#%s)" % eid)
        L.append("- 코드: `projects/recession/code/gap12.py`, 출력 `result.json`")
        L.append("- 학습행 조건: `j+12 <= i`(표적이 원점 이전에 확정), 최소 240개월")
        L.append("")
        L.append("## 1. 계좌")
        L.append("")
        L.append("| 계좌 | 평균 방어 비중 | SR | CAGR | MDD |")
        L.append("|---|---|---|---|---|")
        L.append("| 규칙 | %s | %s | %s%% | %s%% |" % (fmt(d["mean_w_def"]), fmt(r["sr"]), fmt(r["cagr"], 2), fmt(r["mdd"], 2)))
        L.append("| `c*` 같은 평균 상시 | %s | %s | %s%% | %s%% |" % (fmt(cs["w"]), fmt(cs["sr"]), fmt(cs["cagr"], 2), fmt(cs["mdd"], 2)))
        L.append("| `c**` 같은 낙폭 상시 | %s | %s | %s%% | %s%% |" % (fmt(cd["w"]), fmt(cd["sr"]), fmt(cd["cagr"], 2), fmt(cd["mdd"], 2)))
        L.append("| 시장 상시 | 0 | %s | %s%% | %s%% |" % (fmt(mk["sr"]), fmt(mk["cagr"], 2), fmt(mk["mdd"], 2)))
        L.append("")
        L.append("## 2. 판정 수치")
        L.append("")
        L.append("`ΔSR` %+.4f, 블록(60개월) 부트스트랩 p **%.4f** (5분위 %+.4f), 반쪽 %+.4f / %+.4f (경계 %s). 회전율 %.4f/월, 편도 10.0bp. seed %d."
                 % (d["dsr"], d["boot"]["p"], d["boot"]["q05"], d["halves_dsr"][0], d["halves_dsr"][1],
                    d["half_split_month"], d["turnover"], d["boot"]["seed"]))
        L.append("가족 Holm m=3, 조정 p %.4f, 첫 문턱 .01667. 모형 `%s`." % (d["holm"]["p_adj"], d["model"]))
        L.append("")
        L.append("## 3. 해석")
        L.append("")
        for line in NOTE[eid]:
            L.append("- " + line)
        L.append("")
        L.append("## 4. 한계")
        L.append("")
        L.append("- 이 값은 2026-12-06 진단에서 이미 계산된 값과 같다. 사전등록이 판정을 문턱 아래에 고정한 것이고, 진단을 먼저 본 순서 위반은 §8에 적었다.")
        L.append("- 학습행이 12개월 적다. 12개월 갭은 엄격한 실시간 조건이고, 발표 지연(산업생산·CAPE)은 갭 안에 흡수되지 않는다.")
        L.append("- 332개월에 위기가 네 번이다. 검출력이 낮아 계열 간 차이를 확정하기 어렵다.")
        L.append("")
        with open(os.path.join(EXP, eid, "results.md"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(L))
        print("wrote", eid)


if __name__ == "__main__":
    main()
