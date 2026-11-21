"""e361 — 쪼갠 성분 30개(e74·e129)를 f×σ비 평면에 다시 넣기. 사전등록 prereg.md §e361.

새 추정 없음. e359 result.json 44행 + e360 result.json 성분 30개를 읽어 72행을 만들고 그린다.
사용: python driver.py [selftest]
"""
import sys, json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

D = Path(__file__).parent
EXP = D.parent
E359 = EXP / "e359_all44_figure" / "result.json"
E360 = EXP / "e360_split_families" / "result.json"
BASE_F = 31.831
SPLIT = ("e74", "e129")
BG = ("e67", "e99", "e75", "e334")

fm.fontManager.addfont("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
plt.rcParams["font.family"] = "Noto Sans CJK KR"
plt.rcParams["axes.unicode_minus"] = False

QC = {"ret+ vol-": "#2F6B2C", "ret+ vol+": "#C8902E", "ret- vol+": "#B23A3A", "ret- vol-": "#4A6FA5"}


def quad(f, sd):
    return ("ret+" if f > 0 else "ret-") + " " + ("vol+" if sd > 1 else "vol-")


def build():
    a = json.load(open(E359, encoding="utf-8"))
    b = json.load(open(E360, encoding="utf-8"))
    rows = []
    for r in a["rows"]:
        if r["id"] in SPLIT:
            continue
        has = r["f"] is not None and r["sd"] is not None
        rows.append(dict(id=r["id"], kind="행", fam="", mask=r["mask"], n=int(r["n"]),
                         f=float(r["f"]) if r["f"] is not None else None,
                         sd=float(r["sd"]) if r["sd"] is not None else None,
                         pm=float(r["pm"]) if r["pm"] is not None else None,
                         unit=r["unit"], prev=r.get("dup") or "", has=has))
    for e in SPLIT:
        for c in b["families"][e]["comps"]:
            rows.append(dict(id="%s:%s" % (e, c["mask"]), kind="성분", fam=e, mask=c["mask"],
                             n=int(c["n"]), f=float(c["f"]), sd=float(c["sd"]),
                             pm=float(c["pm"]), unit="bp", prev="", has=True,
                             comp_f=float(c["f"])))
    bg = []
    for e in BG:
        for c in b["families"][e]["comps"]:
            bg.append(dict(id="%s:%s" % (e, c["mask"]), fam=e, f=float(c["f"]),
                           sd=float(c["sd"]), pm=float(c["pm"]), n=int(c["n"])))
    seen = {}
    for r in rows:
        r["dup"] = ""
        if not r["has"]:
            r["q"] = "f 없음"
            continue
        k = (round(r["f"], 4), round(r["sd"], 4), r["n"], r["unit"])
        if k in seen:
            r["dup"] = seen[k]
        else:
            seen[k] = r["id"]
        r["q"] = quad(r["f"], r["sd"])
    return rows, bg


def corr(sub):
    sub = [r for r in sub if r["has"]]
    f = np.array([r["f"] for r in sub])
    s = np.array([r["sd"] for r in sub])
    p = np.array([r["pm"] for r in sub])
    return float(np.corrcoef(f, s)[0, 1]), float(np.corrcoef(f, p)[0, 1])


def draw(rows, bg, out):
    ret = [r for r in rows if r["unit"] == "bp" and r["has"]]
    solid = [r for r in ret if not r["dup"]]
    cs, cp = corr(ret)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.2, 7.6))

    ax1.scatter([r["f"] for r in bg], [r["sd"] for r in bg], s=13, c="#C9C9C9",
                lw=0, zorder=1, label="배경 성분 67 (e67·e99·e75·e334)")
    for r in solid:
        ax1.scatter([r["f"]], [r["sd"]], s=78 if r["kind"] == "행" else 54,
                    marker="o" if r["kind"] == "행" else "s",
                    c=QC[r["q"]], edgecolor="white", lw=0.8, zorder=4)
    for r in [r for r in ret if r["dup"]]:
        ax1.scatter([r["f"]], [r["sd"]], s=78 if r["kind"] == "행" else 54,
                    marker="o" if r["kind"] == "행" else "s",
                    facecolor="white", edgecolor=QC[r["q"]], lw=1.2, zorder=3)
    ax1.axhline(1.0, color="#333", lw=1.0)
    ax1.axvline(0.0, color="#333", lw=1.0)
    ax1.axvline(BASE_F, color="#B07A2A", lw=1.3, ls="--")
    ax1.text(BASE_F + 1.0, 1.06, "e76 위양성\n기준선 +31.83bp", fontsize=8.4, color="#8A5E1E")
    ax1.set_ylim(0.72, 1.46)
    ax1.set_xlim(-27, 52)

    lab = {"e74:WOM4xDOWM": "4째주 월", "e74:WOM3xDOWM": "3째주 월", "e74:WOM5xDOWM": "5째주 월",
           "e74:WOM1xDOWF": "1째주 금", "e74:WOM2xDOWM": "2째주 월", "e74:WOM1xDOWW": "1째주 수",
           "e129:ASP-Sun-Moon-60": "달 60°", "e129:ASP-Sun-Moon-180": "보름", "e129:ASP-Sun-Moon-0": "삭"}
    off = [r for r in solid if r["sd"] > 1.42]
    off += [r for r in [x for x in ret if x["dup"]] if r["sd"] > 1.42]
    for r in off:
        ax1.scatter([r["f"]], [1.435], marker="^", s=70, c=QC[r["q"]],
                    edgecolor="white", lw=0.8, zorder=5)
        ax1.annotate("%s σ비 %.2f" % (r["id"], r["sd"]), (r["f"], 1.435),
                     textcoords="offset points", xytext=(6, -12), fontsize=7.6, color="#555")
    for r in solid:
        if r["id"] in lab:
            dx, dy = (8, 3) if r["sd"] < 1.10 else (-8, 6)
            ax1.annotate(lab[r["id"]], (r["f"], min(r["sd"], 1.42)), textcoords="offset points",
                         xytext=(dx, dy), ha="left" if dx > 0 else "right",
                         fontsize=7.6, color="#222")
    for r in solid:
        if r["id"] in ("e93", "e83", "e143", "e180", "e91", "e76", "e78"):
            ax1.annotate(r["id"], (r["f"], min(r["sd"], 1.42)), textcoords="offset points",
                         xytext=(5, -12), fontsize=7.6, color="#555")
    ax1.set_xlabel("f (bp/일)")
    ax1.set_ylabel("σ비")
    ax1.set_title("① 72행 f × σ비 — 사각형 = e74·e129 성분 30, 원 = 나머지 42", fontsize=11)
    ax1.grid(alpha=0.16)
    ax1.legend(loc="upper left", fontsize=8.4, framealpha=0.92)

    ax2.scatter([r["f"] for r in bg], [r["pm"] for r in bg], s=13, c="#C9C9C9", lw=0, zorder=1)
    for r in solid:
        ax2.scatter([r["f"]], [r["pm"]], s=78 if r["kind"] == "행" else 54,
                    marker="o" if r["kind"] == "행" else "s",
                    c=QC[r["q"]], edgecolor="white", lw=0.8, zorder=4)
    xs = np.linspace(-20, 50, 50)
    ax2.axhline(0, color="#333", lw=1.0)
    ax2.axvline(0, color="#333", lw=1.0)
    ax2.axvline(BASE_F, color="#B07A2A", lw=1.3, ls="--")
    ax2.set_xlabel("f (bp/일)")
    ax2.set_ylabel("승률차 (pp)")
    ax2.set_title("② 72행 f × 승률차 — 상관 %+.3f" % cp, fontsize=11)
    ax2.grid(alpha=0.16)

    fig.suptitle("e361 쪼갠 성분을 f×σ비 평면에 재삽입 — 72행(42행 + 성분 30), 배경 67 · S&P 1928-01-03~2026-10-22, "
                 "사고보유 432.9배(CAGR 6.30%%) · corr(f,σ비) %+.3f" % cs,
                 fontsize=12.5, x=0.012, ha="left", y=1.005)
    fig.tight_layout()
    fig.savefig(out, dpi=150, bbox_inches="tight")
    print("saved", out, "rows", len(rows), "corr", round(cs, 3), round(cp, 3))


def table(rows, path):
    L = ["# e361 72행 표 — e74·e129를 성분으로 바꿔 다시 적음", "",
         "| 구분 | id | 마스크 | n | f (bp/일) | σ비 | 승률차 (pp) | 사분면 | 중복 |",
         "|---|---|---|---|---|---|---|---|---|"]
    def key(r):
        return -(r["f"] if r["f"] is not None else -999)
    for r in sorted(rows, key=key):
        if not r["has"]:
            L.append("| %s | `%s` | %s | %d | — | — | — | f 없음(e80 조정 R²) | %s |"
                     % (r["kind"], r["id"], r["mask"], r["n"], r["dup"] or ""))
            continue
        L.append("| %s | `%s` | %s | %d | %+.2f | %.3f | %+.2f | %s | %s |"
                 % (r["kind"], r["id"], r["mask"], r["n"], r["f"], r["sd"], r["pm"], r["q"],
                    r["dup"] or ""))
    Path(path).write_text("\n".join(L) + "\n", encoding="utf-8")
    print("table", path, len(rows))


def main(selftest=False):
    rows, bg = build()
    ret = [r for r in rows if r["unit"] == "bp"]
    b = json.load(open(E360, encoding="utf-8"))
    comps = [r for r in rows if r["kind"] == "성분"]
    checks = []
    n_dot = len([r for r in rows if r["has"] and r["unit"] == "bp"])
    checks.append(("(a) 행 72·배경 67·점 67(bp)", len(rows) == 72 and len(bg) == 67 and n_dot == 67,
                   (len(rows), len(bg), n_dot)))
    worst = 0.0
    for r in comps:
        e = r["fam"]
        src = [c for c in b["families"][e]["comps"] if c["mask"] == r["mask"]][0]
        worst = max(worst, abs(src["f"] - r["f"]), abs(src["sd"] - r["sd"]), abs(src["pm"] - r["pm"]))
    checks.append(("(b) 성분 30값 e360 일치", worst < 1e-3, worst))
    over = [r["id"] for r in comps if r["has"] and abs(r["f"]) > BASE_F]
    checks.append(("(c) 신규 성분 중 |f|>31.83", len(over) == 0, over))
    dups = [(r["id"], r["dup"]) for r in rows if r["dup"]]
    checks.append(("(d) 72행 dup 표기", True, dups))
    for n, o, v in checks:
        print(n, o, v)
    print("selftest", all(o for _, o, _ in checks))
    if selftest:
        return
    draw(ret, bg, D / "panel72.png")
    table(rows, D / "table72.md")
    cs, cp = corr(ret)
    res = dict(experiment="e361_split_in_panel", end="2026-10-22", n_rows=len(rows), n_bg=len(bg),
               n_solid=len([r for r in ret if not r["dup"]]),
               corr_f_sd=round(cs, 4), corr_f_pm=round(cp, 4),
               quad={k: len([r for r in ret if r["q"] == k and not r["dup"]]) for k in QC},
               dups=dups, over_baseline=over,
               rows=[{k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()
                      if k != "comp_f"} for r in rows])
    (D / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("result.json", len(rows), "solid", res["n_solid"], res["quad"])


if __name__ == "__main__":
    main(selftest=sys.argv[1:] == ["selftest"])
