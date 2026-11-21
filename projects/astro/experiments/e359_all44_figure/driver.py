"""e359 — 후보 44건을 단위별 패널 한 장에. 사전등록 projects/astro/prereg.md §e359.

새 추정 없음. e356·e357·e358 result.json 값을 그대로 읽어 집계·그림만 만든다.
사용: python driver.py [selftest]
"""
import sys, json, re
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

D = Path(__file__).parent
EXP = D.parent
ASTRO = EXP.parent
ROOT = D.parents[3]
PW = ASTRO / "pass-watch.md"

fm.fontManager.addfont("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
plt.rcParams["font.family"] = "Noto Sans CJK KR"
plt.rcParams["axes.unicode_minus"] = False

RATE_IDS = ("e82", "e320", "e330")
META_ID = "e80"
BASE_ID = "e76"

LAB = {
    "e63": "화성–토성 60°", "e65": "정지일(수성 제외)", "e67": "태양 데칸", "e74": "달 7일×몇째주",
    "e75": "군집 6개 평균", "e78": "미열람 8시장 W2", "e79": "PH(결합 회귀)", "e81": "PH(LODO)",
    "e83": "7/1~5", "e87": "목성–토성 0°", "e88": "중간선거", "e91": "북교점 사자리",
    "e93": "휴장 전일(1928~59)", "e95": "FOMC", "e99": "월중 반전", "e110": "화성–천왕성",
    "e111": "화성–천왕성(추적)", "e123": "DST 해제", "e129": "태양–달 각", "e134": "목성 356°",
    "e142": "음력설 전 3일", "e143": "휴장 전일", "e144": "계절성 우울", "e147": "항공사고 t+1",
    "e158": "월요일", "e166": "화요일(닛케이)", "e169": "분기 초", "e180": "월말·월초",
    "e182": "휴장 다음날", "e305": "대폭락 다음날", "e311": "월요일(e158 중복)", "e333": "대폭락 다음날(중복)",
    "e334": "교차자산", "e72": "무흑점일", "e76": "달력 scan 최대", "e249": "휴장 전일 거래량",
    "e253": "휴장 전일(반일장 제외)", "e264": "휴장 전일 거래량(29시장)", "e267": "FOMC일 거래량",
    "e82": "TOM 10년물", "e320": "FOMC일 10년물", "e330": "TRA 10년물",
}

SRC = {"e356": "e356", "e357": "e357", "e358": "e358"}


def load45():
    rows = []
    a = json.load(open(EXP / "e356_candidates_two_axes" / "result.json"))
    b = json.load(open(EXP / "e357_candidates_rest23" / "result.json"))
    c = json.load(open(EXP / "e358_runnable10" / "result.json"))
    for x in a["rows"]:
        if x.get("kind") == "사유":
            continue
        rows.append(dict(id=x["id"], src="e356", mask=x["mask"], n=int(x["n"]), f=float(x["f"]),
                         sd=float(x["sd"]), pm=float(x["pm"]), unit="bp", tag=""))
    for x in b["rows"]:
        rows.append(dict(id=x["id"], src="e357", mask=x.get("mask", ""), n=int(x["n"]), f=float(x["f"]),
                         sd=float(x["sd"]), pm=float(x["pm"]), unit=x.get("unit", "bp"), tag=""))
    TAG = {"e72": "판본차", "e76": "기준선", "e78": "8시장", "e79": "회귀", "e81": "LODO",
           "e91": "", "e134": "", "e147": "", "e264": ""}
    for k, v in c["rep"].items():
        if k == META_ID:
            rows.append(dict(id=k, src="e358", mask="V1_adjR2", n=0, f=None, sd=None, pm=None,
                             unit="R2", tag="메타"))
            continue
        rows.append(dict(id=k, src="e358", mask=str(v.get("mask", "")), n=int(v.get("n", 0)),
                         f=float(v["f"]), sd=float(v["sd"]), pm=float(v["pm"]),
                         unit=("log %" if k == "e264" else "bp"), tag=TAG.get(k, "")))
    rows.sort(key=lambda r: r["id"])
    # 중복 표시
    seen = {}
    for r in rows:
        r["twin"] = ""
        r["dup"] = ""
        if r["f"] is None:
            continue
        key = (round(r["f"], 4), round(r["sd"], 4), r["n"], r["unit"])
        if key in seen:
            r["dup"] = seen[key]["id"]
            seen[key]["twin"] = r["id"]
        else:
            seen[key] = r
    return rows


def pw_ids():
    s = PW.read_text()
    i = s.index("## 1.")
    j = s.index("## 2.")
    return sorted(set(re.findall(r"^\| (e\d+) \|", s[i:j], re.M)))


def selftest(rows):
    L = []
    got = sorted(r["id"] for r in rows)
    want = pw_ids()
    L.append("(a) 44 id 집합 일치 %s (got %d want %d)" % (got == want, len(got), len(want)))
    twins = [(r["id"], r["dup"]) for r in rows if r.get("dup")]
    pairs = sorted({tuple(sorted(t)) for t in twins})
    ok_pairs = []
    by = {r["id"]: r for r in rows}
    for x, y in pairs:
        ok_pairs.append((y, x, by[x]["f"] == by[y]["f"] and by[x]["sd"] == by[y]["sd"] and by[x]["n"] == by[y]["n"]))
    L.append("(b) 중복 %d쌍 전부 동일 %s %s" % (len(pairs), all(p[2] for p in ok_pairs), ok_pairs))
    base = by[BASE_ID]
    L.append("(c) e76 %+.3f (기대 +31.831) 근접 %s" % (base["f"], abs(base["f"] - 31.8306) < 0.01))
    n_ret = sum(1 for r in rows if r["unit"] == "bp" and r["id"] not in RATE_IDS)
    n_vol = sum(1 for r in rows if r["unit"] == "log %")
    n_rat = sum(1 for r in rows if r["id"] in RATE_IDS)
    n_met = sum(1 for r in rows if r["unit"] == "R2")
    L.append("(d) 수익 %d + 거래량 %d + 금리 %d + 메타 %d = %d" % (n_ret, n_vol, n_rat, n_met, n_ret + n_vol + n_rat + n_met))
    print("\n".join(L))
    return all(["True" in L[0], all(p[2] for p in ok_pairs), "근접 True" in L[2],
                n_ret + n_vol + n_rat + n_met == 44])


def corr(rows):
    keep = [r for r in rows if r["unit"] == "bp" and r["id"] not in RATE_IDS and not r.get("dup")]
    f = np.array([r["f"] for r in keep])
    pm = np.array([r["pm"] for r in keep])
    sd = np.array([r["sd"] for r in keep])
    return len(keep), float(np.corrcoef(f, pm)[0, 1]), float(np.corrcoef(f, sd)[0, 1])


def draw(rows, out):
    ret = [r for r in rows if r["unit"] == "bp" and r["id"] not in RATE_IDS]
    vol = [r for r in rows if r["unit"] == "log %"]
    rat = [r for r in rows if r["id"] in RATE_IDS]
    n_u, c_pm, c_sd = corr(rows)
    base_f = [r for r in rows if r["id"] == BASE_ID][0]["f"]

    fig = plt.figure(figsize=(15.4, 12.4))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.5, 1.0], height_ratios=[1.05, 0.80],
                          hspace=0.24, wspace=0.18)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[1, 0])
    ax4 = fig.add_subplot(gs[1, 1])

    QC = {"ret+ vol-": "#4C78A8", "ret+ vol+": "#F58518",
          "ret- vol-": "#54A24B", "ret- vol+": "#E45756"}
    top = 1.55
    for r in ret:
        r["q"] = ("ret+" if r["f"] >= 0 else "ret-") + " vol" + ("+" if r["sd"] > 1 else "-")
        r["off"] = r["sd"] > top

    ax1.axhline(1.0, color="#333", lw=1.0)
    ax1.axvline(0.0, color="#333", lw=1.0)
    ax1.axvline(base_f, color="#B07A2A", lw=1.3, ls="--")
    ax1.axvspan(base_f, 52, color="#B07A2A", alpha=0.05)
    ax1.text(base_f + 1.2, 1.235, "e76 scan 최대 +31.83bp\n(366칸×6길이 위양성 기준선)\n이 오른쪽은 scan으로도 안 나온다",
             fontsize=8.2, color="#8A5E1E", va="center")
    seen = set()
    for r in ret:
        y = min(r["sd"], top)
        solid = not r.get("dup")
        if r["off"]:
            ax1.scatter([r["f"]], [top], marker="^", s=62, c=QC[r["q"]], alpha=0.95,
                        edgecolor="white", lw=0.6, zorder=3)
            continue
        ax1.scatter([r["f"]], [y], s=44, c=QC[r["q"]] if solid else "#FFFFFF",
                    edgecolor=QC[r["q"]], lw=1.0, alpha=0.95 if solid else 0.9, zorder=3 if solid else 2)
        if r["q"] not in seen:
            seen.add(r["q"])
    ax1.text(0.012, 0.965, "수익↓ · 위험↑", transform=ax1.transAxes, fontsize=8.6, color="#888",
             ha="left", va="top")
    ax1.text(0.988, 0.05, "수익↑ · 위험↓  좋은 칸", transform=ax1.transAxes, fontsize=8.6,
             color="#888", ha="right", va="bottom")
    ax1.text(0.012, 0.05, "수익↓ · 위험↓  조용히 샘", transform=ax1.transAxes, fontsize=8.6,
             color="#888", ha="left", va="bottom")

    LBL = {"e93": ("휴장 전일(1928~59)", (-10, 10), "right"),
           "e305": ("대폭락 다음날(σ비 4.29, 축 밖)", (-8, -16), "right"),
           "e76": ("달력 scan 최대(기준선)", (8, -3), "left"),
           "e78": ("미열람 8시장 2째주", (8, 4), "left"),
           "e83": ("7/1~5", (8, -3), "left"),
           "e334": ("휴장 전일+산타", (8, -12), "left"),
           "e143": ("휴장 전일", (8, 5), "left"),
           "e79": ("휴장 전일(결합 회귀)", (8, 5), "left"),
           "e75": ("군집 6개 평균", (8, 5), "left"),
           "e180": ("월말·월초", (-6, 8), "right"),
           "e169": ("분기 초", (8, 5), "left"),
           "e95": ("FOMC", (-7, -11), "right"),
           "e91": ("북교점 사자리", (8, -10), "left"),
           "e147": ("항공사고 t+1", (8, 5), "left"),
           "e88": ("중간선거", (-7, -10), "right"),
           "e158": ("월요일", (-7, 8), "right"),
           "e123": ("DST 해제", (-7, 8), "right"),
           "e182": ("휴장 다음날", (8, 5), "left"),
           "e72": ("무흑점일", (8, 5), "left"),
           "e134": ("목성 356°", (8, -11), "left")}
    for r in ret:
        if r.get("dup"):
            continue
        if r["off"]:
            ax1.annotate("%s %s" % (r["id"], "대폭락 다음날(σ비 4.29, 축 밖)"), (r["f"], top),
                         textcoords="offset points", xytext=(-8, -16), fontsize=7.8, color="#333",
                         ha="right")
            continue
        if r["id"] not in LBL:
            continue
        txt, (dx, dy), ha = LBL[r["id"]]
        ax1.annotate("%s %s" % (r["id"], txt), (r["f"], r["sd"]), textcoords="offset points",
                     xytext=(dx, dy), fontsize=7.8, color="#222", ha=ha)
    ax1.set_ylim(0.74, top + 0.02)
    ax1.set_xlim(-19, 50)
    ax1.set_xlabel("f = 마스크 날 − 그 외 날 평균 수익 (bp/일)   →  오른쪽이 유리", fontsize=10)
    ax1.set_ylabel("σ비 = 마스크 날 표준편차 ÷ 그 외 날   ↑ 위가 더 위험", fontsize=10)
    ax1.set_title("① 수익 36행 전체 — f × σ비 (중복 4행은 빈 점, 나머지 16행은 표 참조)",
                  fontsize=12.2, loc="left", pad=9)
    ax1.grid(alpha=0.16)

    f = np.array([r["f"] for r in ret])
    pmv = np.array([r["pm"] for r in ret])
    sdv = np.array([r["sd"] for r in ret])
    tw = np.array([bool(r.get("dup")) for r in ret])
    ax2.axhline(0, color="#333", lw=1.0)
    ax2.axvline(0, color="#333", lw=1.0)
    ax2.scatter(f[~tw], pmv[~tw], s=40, c="#54A24B", alpha=0.9, edgecolor="white", lw=0.6, zorder=3)
    ax2.scatter(f[tw], pmv[tw], s=40, facecolor="white", edgecolor="#8FBF8B", lw=1.0, zorder=2)
    k = np.polyfit(f, pmv, 1)
    xs = np.linspace(-19, 50, 10)
    ax2.plot(xs, np.polyval(k, xs), color="#2F6B2C", lw=1.2, ls=":")
    ax2.set_xlim(-19, 50)
    ax2.set_xlabel("f (bp/일)", fontsize=10)
    ax2.set_ylabel("승률차 (pp)", fontsize=10)
    ax2.set_title("② 같은 36행 f × 승률차 — 상관 %+.3f" % c_pm, fontsize=12.5, loc="left", pad=9)
    ax2.text(0.97, 0.04, "점이 대각선에 붙는다. 승률은 세 번째 축이 아니다.", transform=ax2.transAxes,
             fontsize=9, ha="right", va="bottom", color="#2F6B2C")
    ax2.grid(alpha=0.16)

    vf = np.array([r["f"] for r in vol])
    vsd = np.array([r["sd"] for r in vol])
    ax3.axhline(1.0, color="#333", lw=1.0)
    ax3.axvline(0.0, color="#333", lw=1.0)
    ax3.scatter(vf, vsd, s=48, c="#E45756", alpha=0.9, edgecolor="white", lw=0.6, zorder=3)
    VL = {"e249": "휴장 전일 거래량", "e253": "휴장 전일(반일장 제외)", "e264": "휴장 전일(29시장)",
          "e267": "FOMC일 거래량"}
    for r in vol:
        ax3.annotate("%s %s" % (r["id"], VL.get(r["id"], "")), (r["f"], r["sd"]),
                     textcoords="offset points", xytext=(7, -3), fontsize=8.4)
    ax3.set_xlim(-19, 15)
    ax3.set_ylim(0.85, 1.32)
    ax3.set_xlabel("f = 마스크 날 − 그 외 날 평균 log 거래량 (%)", fontsize=10)
    ax3.set_ylabel("σ비", fontsize=10)
    ax3.set_title("③ 거래량 4행 — 단위가 달라 따로 (음수 f = 거래량 감소)", fontsize=12.5, loc="left", pad=9)
    ax3.grid(alpha=0.16)

    rf = np.array([r["f"] for r in rat])
    rsd = np.array([r["sd"] for r in rat])
    ax4.axhline(1.0, color="#333", lw=1.0)
    ax4.axvline(0.0, color="#333", lw=1.0)
    ax4.scatter(rf, rsd, s=52, c="#B279A2", alpha=0.95, edgecolor="white", lw=0.6, zorder=3)
    RL = {"e82": "TOM 10년물", "e320": "FOMC일 10년물", "e330": "TRA 10년물"}
    for r in rat:
        ax4.annotate("%s %s" % (r["id"], RL.get(r["id"], "")), (r["f"], r["sd"]),
                     textcoords="offset points", xytext=(7, -3), fontsize=8.4)
    ax4.set_xlim(-2.6, 1.1)
    ax4.set_ylim(0.72, 1.30)
    ax4.set_xlabel("f = 10년물 금리 변화 (bp/일)", fontsize=10)
    ax4.set_ylabel("σ비", fontsize=10)
    ax4.set_title("④ 금리 3행 — 셋 다 음수 (주식 오르는 날 금리는 내림)", fontsize=12.5, loc="left", pad=9)
    ax4.grid(alpha=0.16)
    ax4.text(0.40, 0.10, "e80(메타) 9군집 조정 R² 36.0×10⁻⁴ = 0.36%\nf가 없어 점이 없다",
             transform=ax4.transAxes, fontsize=8.6, va="bottom", color="#7A3E6E",
             bbox=dict(boxstyle="round,pad=0.4", fc="#F7EFF5", ec="#D9BED1"))

    cap1 = ("후보 44건 = 수익 36 + 거래량 4 + 금리 3 + 메타 1. 고유 마스크 32개"
            "(중복 4쌍: e158=e311 월요일, e305=e333 대폭락 다음날, e110=e111 화성–천왕성, e79=e81 휴장 전일 → 그림에서 빈 점).")
    cap2 = ("창 끝 2026-10-22, S&P 사고보유 432.9배(CAGR 6.30%%). "
            "corr(f, 승률차) %+.3f · corr(f, σ비) %+.3f (수익 32행, 중복 제외). "
            "등급은 이 그림에서 바뀌지 않는다." % (c_pm, c_sd))
    fig.text(0.012, 0.024, cap1, fontsize=8.8, color="#444")
    fig.text(0.012, 0.008, cap2, fontsize=8.8, color="#444")
    fig.suptitle("후보 44건 전부 — 수익 · 변동성 두 축과 승률의 자리 (창 끝 2026-10-22)",
                 fontsize=15, x=0.012, ha="left", y=0.985)
    fig.savefig(out, dpi=150, bbox_inches="tight")
    print("saved", out, "rows", len(rows), "corr pm %+.3f sd %+.3f" % (c_pm, c_sd))


def table(rows, path):
    order = {"bp": 0, "log %": 1, "R2": 2}
    ret = [r for r in rows if r["unit"] == "bp" and r["id"] not in RATE_IDS]
    vol = [r for r in rows if r["unit"] == "log %"]
    rat = [r for r in rows if r["id"] in RATE_IDS]
    met = [r for r in rows if r["unit"] == "R2"]
    L = ["| 단위 | id | 마스크 | n | f | σ비 | 승률차 (pp) | 표시 |", "|---|---|---|---|---|---|---|---|"]
    for grp, uname in ((sorted(ret, key=lambda r: -r["f"]), "수익 bp"),
                       (sorted(vol, key=lambda r: -r["f"]), "거래량 log %"),
                       (sorted(rat, key=lambda r: -r["f"]), "금리 bp"),
                       (met, "메타")):
        for r in grp:
            mark = []
            if r["id"] == BASE_ID:
                mark.append("기준선")
            if r["id"] == META_ID:
                mark.append("f 없음(R² 36.0×10⁻⁴)")
            if r.get("tag"):
                mark.append(r["tag"])
            if r.get("dup"):
                mark.append("중복 " + r["dup"])
            L.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
                uname, r["id"], (r["mask"] or "")[:30], r["n"] if r["n"] else "—",
                "—" if r["f"] is None else "%+.2f" % r["f"],
                "—" if r["sd"] is None else "%.3f" % r["sd"],
                "—" if r["pm"] is None else "%+.2f" % r["pm"], " · ".join(mark)))
    Path(path).write_text("\n".join(L) + "\n", encoding="utf-8")
    print("table", path, len(L) - 2, "rows")


def main(selftest_only=False):
    rows = load45()
    ok = selftest(rows)
    if selftest_only:
        print("selftest", ok)
        return
    out = D / "all44.png"
    draw(rows, out)
    table(rows, D / "table44_all.md")
    n_u, c_pm, c_sd = corr(rows)
    res = dict(experiment="e359_all44_figure", end="2026-10-22", n_candidates=len(rows),
               n_ret=sum(1 for r in rows if r["unit"] == "bp" and r["id"] not in RATE_IDS),
               n_vol=sum(1 for r in rows if r["unit"] == "log %"),
               n_rate=sum(1 for r in rows if r["id"] in RATE_IDS),
               n_meta=sum(1 for r in rows if r["unit"] == "R2"),
               n_unique_mask=n_u, corr_f_pm=c_pm, corr_f_sd=c_sd,
               twins=[[r["id"], r["twin"]] for r in rows if r["twin"]],
               selftest_ok=bool(ok), rows=rows)
    (D / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("result.json", len(rows))


if __name__ == "__main__":
    main(selftest_only=sys.argv[1:] == ["selftest"])
