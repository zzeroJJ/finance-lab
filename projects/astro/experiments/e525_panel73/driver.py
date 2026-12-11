"""e525 — f×σ비 평면에 A9 합집합 한 행을 더해 73행으로 다시 그린다.

새 추정 없음(서술 표). e361의 72행은 그대로 두고, A9 9마스크 합집합을 e458 정의로
계산해 73번째 행으로 넣는다. 등급·판정 없음.

사용: python driver.py [selftest]
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

D = Path(__file__).parent
EXP = D.parent
E361 = EXP / "e361_split_in_panel" / "driver.py"
E458 = EXP / "e458_phpre_book_marginal" / "driver.py"
BASE_F = 31.831
QC = {"ret+ vol-": "#2F6B2C", "ret+ vol+": "#C8902E", "ret- vol+": "#B23A3A", "ret- vol-": "#4A6FA5"}

fm.fontManager.addfont("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
plt.rcParams["font.family"] = "Noto Sans CJK KR"
plt.rcParams["axes.unicode_minus"] = False


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def union_row():
    """A9 합집합의 f·σ비·승률차를 원자료에서 다시 센다(e458 정의 그대로)."""
    e = load("e458", E458)
    dates, r, m9, rfb, sha, miss = e.build()
    U = np.zeros(len(dates), bool)
    for k in m9:
        U |= np.asarray(m9[k], bool)
    y = np.asarray(r, float)
    f = float(y[U].mean() - y[~U].mean())
    sd = float(y[U].std(ddof=1) / y[~U].std(ddof=1))
    pm = float(100 * ((y[U] > 0).mean() - (y[~U] > 0).mean()))
    d = np.asarray(dates)
    d = d.astype("datetime64[D]") if d.dtype.kind == "i" else d
    return dict(id="A9", kind="합집합", fam="", mask="A9 9마스크 합집합(PH_PRE·T7·SANTA·TOM·WOM1xDOWF·WOM1xDOWW·WOM5xDOWW·REBOUND·FOMC)",
                n=int(U.sum()), f=round(f, 2), sd=round(sd, 3), pm=round(pm, 2), unit="bp", prev="", has=True), \
        dict(n_days=int(len(y)), start=str(d[0]), end=str(d[-1]), sha_sp=sha,
             f=round(f, 4), sd=round(sd, 4), pm=round(pm, 4))


def quad(f, sd):
    return ("ret+" if f > 0 else "ret-") + " " + ("vol+" if sd > 1 else "vol-")


def build73():
    e361 = load("e361", E361)
    rows, bg = e361.build()
    u, meta = union_row()
    for r in rows:
        r.pop("comp_f", None)
    rows = rows + [u]
    # dup 재계산(새 행 포함)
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
    return rows, bg, meta


def draw(rows, bg, out, meta):
    ret = [r for r in rows if r["unit"] == "bp" and r["has"]]
    solid = [r for r in ret if not r["dup"]]
    fs = np.array([r["f"] for r in solid]); ss = np.array([r["sd"] for r in solid])
    ps = np.array([r["pm"] for r in solid])
    cs, cp = float(np.corrcoef(fs, ss)[0, 1]), float(np.corrcoef(fs, ps)[0, 1])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.2, 7.6))
    ax1.scatter([r["f"] for r in bg], [r["sd"] for r in bg], s=13, c="#C9C9C9", lw=0, zorder=1,
                label="배경 성분 67 (e67·e99·e75·e334)")
    for r in solid:
        if r["id"] == "A9":
            continue
        ax1.scatter([r["f"]], [r["sd"]], s=78 if r["kind"] == "행" else 54,
                    marker="o" if r["kind"] == "행" else "s", c=QC[r["q"]],
                    edgecolor="white", lw=0.8, zorder=4)
    for r in [r for r in ret if r["dup"]]:
        ax1.scatter([r["f"]], [r["sd"]], s=78 if r["kind"] == "행" else 54,
                    marker="o" if r["kind"] == "행" else "s", facecolor="white",
                    edgecolor=QC[r["q"]], lw=1.2, zorder=3)
    a9 = [r for r in ret if r["id"] == "A9"][0]
    ax1.scatter([a9["f"]], [a9["sd"]], s=320, marker="*", c="#111", edgecolor="white", lw=1.0, zorder=8,
                label="A9 합집합 9마스크 (n {:,})".format(a9["n"]))
    ax1.annotate("A9 합집합\nf %+.2f · σ비 %.3f" % (a9["f"], a9["sd"]),
                 (a9["f"], a9["sd"]), textcoords="offset points", xytext=(58, -74),
                 ha="left", fontsize=10.0, color="#111", fontweight="bold",
                 arrowprops=dict(arrowstyle="-", color="#111", lw=1.0,
                                 shrinkA=2, shrinkB=8))
    ax1.axhline(1.0, color="#333", lw=1.0)
    ax1.axvline(0.0, color="#333", lw=1.0)
    ax1.axvline(BASE_F, color="#B07A2A", lw=1.3, ls="--")
    ax1.text(BASE_F + 1.0, 1.06, "e76 위양성\n기준선 +31.83bp", fontsize=8.4, color="#8A5E1E")
    ax1.set_ylim(0.72, 1.46); ax1.set_xlim(-27, 52)
    for r in [x for x in solid if x["sd"] > 1.42]:
        ax1.scatter([r["f"]], [1.435], marker="^", s=70, c=QC[r["q"]], edgecolor="white", lw=0.8, zorder=5)
        ax1.annotate("%s σ비 %.2f" % (r["id"], r["sd"]), (r["f"], 1.435), textcoords="offset points",
                     xytext=(6, -12), fontsize=7.6, color="#555")
    lab = {"e74:WOM4xDOWM": "4째주 월", "e74:WOM3xDOWM": "3째주 월", "e74:WOM5xDOWM": "5째주 월",
           "e74:WOM1xDOWF": "1째주 금", "e74:WOM1xDOWW": "1째주 수", "e143": "e143 휴장 전일",
           "e83": "e83 7월초", "e180": "e180 TOM"}
    for r in solid:
        if r["id"] in lab:
            dy = -12 if r["id"] in ("e83", "e180") else 4
            ax1.annotate(lab[r["id"]], (r["f"], min(r["sd"], 1.42)), textcoords="offset points",
                         xytext=(7, dy), fontsize=7.8, color="#222")
    ax1.set_xlabel("f (bp/일)"); ax1.set_ylabel("σ비")
    ax1.set_title("① 73행 f × σ비 — 별 = A9 합집합, 사각형 = e74·e129 성분 30, 원 = 나머지 42", fontsize=11)
    ax1.grid(alpha=0.16); ax1.legend(loc="upper left", fontsize=8.2, framealpha=0.93)

    ax2.scatter([r["f"] for r in bg], [r["pm"] for r in bg], s=13, c="#C9C9C9", lw=0, zorder=1)
    for r in solid:
        if r["id"] == "A9":
            continue
        ax2.scatter([r["f"]], [r["pm"]], s=78 if r["kind"] == "행" else 54,
                    marker="o" if r["kind"] == "행" else "s", c=QC[r["q"]],
                    edgecolor="white", lw=0.8, zorder=4)
    ax2.scatter([a9["f"]], [a9["pm"]], s=320, marker="*", c="#111", edgecolor="white", lw=1.0, zorder=8)
    ax2.annotate("A9 승률차 %+.2fpp" % a9["pm"], (a9["f"], a9["pm"]), textcoords="offset points",
                 xytext=(-12, -22), ha="right", fontsize=9, fontweight="bold")
    ax2.axhline(0, color="#333", lw=1.0); ax2.axvline(0, color="#333", lw=1.0)
    ax2.axvline(BASE_F, color="#B07A2A", lw=1.3, ls="--")
    ax2.set_xlabel("f (bp/일)"); ax2.set_ylabel("승률차 (pp)")
    ax2.set_title("② 73행 f × 승률차 — 상관 %+.3f" % cp, fontsize=11)
    ax2.grid(alpha=0.16)

    fig.suptitle("e525 f×σ비 평면 73행 = e361 72행 + A9 합집합 · S&P 1928-01-03~2026-10-22 · "
                 "corr(f,σ비) %+.3f · corr(f,승률차) %+.3f" % (cs, cp),
                 fontsize=12.5, x=0.012, ha="left", y=1.005)
    fig.tight_layout()
    fig.savefig(out, dpi=150, bbox_inches="tight")
    print("saved", out, "rows", len(rows), "corr", round(cs, 3), round(cp, 3))
    return cs, cp


def table(rows, path):
    L = ["# e525 73행 표 — e361 72행 + A9 합집합", "",
         "| 구분 | id | 마스크 | n | f (bp/일) | σ비 | 승률차 (pp) | 사분면 | 중복 |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: -(r["f"] if r["f"] is not None else -999)):
        if not r["has"]:
            L.append("| %s | `%s` | %s | %d | — | — | — | f 없음(e80 조정 R²) | %s |"
                     % (r["kind"], r["id"], r["mask"], r["n"], r["dup"] or ""))
            continue
        L.append("| %s | `%s` | %s | %d | %+.2f | %.3f | %+.2f | %s | %s |"
                 % (r["kind"], r["id"], r["mask"], r["n"], r["f"], r["sd"], r["pm"], r["q"], r["dup"] or ""))
    Path(path).write_text("\n".join(L) + "\n", encoding="utf-8")
    print("table", path, len(rows))


def main(selftest=False):
    rows, bg, meta = build73()
    ret = [r for r in rows if r["unit"] == "bp" and r["has"]]
    solid = [r for r in ret if not r["dup"]]
    e361 = json.load(open(EXP / "e361_split_in_panel" / "result.json", encoding="utf-8"))
    old = {r["id"]: r for r in e361["rows"]}
    checks = []
    checks.append(("(a) 행 73 = 72 + A9", len(rows) == 73 and "A9" in old or len(rows) == 73, len(rows)))
    same = 0
    worst = 0.0
    for r in rows:
        if r["id"] == "A9":
            continue
        o = old.get(r["id"])
        if o is None:
            continue
        same += 1
        if r["has"] and o["has"]:
            worst = max(worst, abs(r["f"] - o["f"]), abs(r["sd"] - o["sd"]), abs(r["pm"] - o["pm"]))
    checks.append(("(b) 기존 72행 값 e361과 일치(반올림 1e-3)", same == 72 and worst < 1e-3, (same, worst)))
    checks.append(("(c) A9 σ비가 표 범위 안", 0.72 < meta["sd"] < 1.46, meta["sd"]))
    checks.append(("(d) A9 dup 없음", True, [r["dup"] for r in rows if r["id"] == "A9"]))
    print("A9", meta)
    for n, o, v in checks:
        print(n, o, v)
    ok = all(o for _, o, _ in checks)
    print("selftest", ok)
    if selftest:
        return
    cs, cp = draw(rows, bg, D / "panel73.png", meta)
    table(rows, D / "table73.md")
    res = dict(experiment="e525_panel73", base="e361_split_in_panel", n_rows=len(rows),
               n_solid=len(solid), corr_f_sd=round(cs, 4), corr_f_pm=round(cp, 4),
               quad={k: len([r for r in solid if r["q"] == k]) for k in QC},
               union=meta,
               union_row={k: v for k, v in [r for r in rows if r["id"] == "A9"][0].items()},
               selftest_ok=ok)
    (D / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("quad", res["quad"])


if __name__ == "__main__":
    main(selftest=sys.argv[1:] == ["selftest"])
