"""e363 — TOM 5일 구조를 위치 6개로 쪼개기. 사전등록 projects/astro/prereg.md §e363.

사용: python driver.py [selftest]
"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

D = Path(__file__).parent
E356 = D.parent / "e356_candidates_two_axes"
TOM_F = 11.643  # e356 e180 (S&P, dom<=3 정의)
POS = ["L-2", "L-1", "L", "F", "F+1", "F+2"]


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


F = imp("e356d", E356 / "driver.py")

fm.fontManager.addfont("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
plt.rcParams["font.family"] = "Noto Sans CJK KR"
plt.rcParams["axes.unicode_minus"] = False


def load():
    dates, r0, sha = F.load_sp()
    return dates, r0 * 1e4, sha


def positions(dates):
    """월 경계 상대 위치 여섯. 마지막/첫 거래일을 거래일 순서로 센다."""
    n = len(dates)
    xd = dates.astype("datetime64[D]")
    mon = xd.astype("datetime64[M]").astype(int)
    # 마지막 거래일: 다음 거래일의 월이 다르거나 마지막 행
    last = np.zeros(n, bool)
    first = np.zeros(n, bool)
    for i in range(n):
        if i == n - 1 or mon[i] != mon[i + 1]:
            last[i] = True
        if i == 0 or mon[i] != mon[i - 1]:
            first[i] = True
    idx_last = np.where(last)[0]
    idx_first = np.where(first)[0]
    out = {}
    out["L"] = last.copy()
    m = np.zeros(n, bool)
    for i in idx_last:
        if i - 1 >= 0:
            m[i - 1] = True
    out["L-1"] = m
    m = np.zeros(n, bool)
    for i in idx_last:
        if i - 2 >= 0:
            m[i - 2] = True
    out["L-2"] = m
    out["F"] = first.copy()
    m = np.zeros(n, bool)
    for i in idx_first:
        if i + 1 < n:
            m[i + 1] = True
    out["F+1"] = m
    m = np.zeros(n, bool)
    for i in idx_first:
        if i + 2 < n:
            m[i + 2] = True
    out["F+2"] = m
    return out


def stat(r, m):
    if m.sum() < 30:
        return None
    rm, ro = r[m], r[~m]
    return dict(
        n=int(m.sum()),
        f=round(float((rm.mean() - ro.mean()) * 1e4) / 1e4, 4) if False else round(float(rm.mean() - ro.mean()), 4),
        sd=round(float(rm.std(ddof=1) / ro.std(ddof=1)), 4),
        pm=round(float(100 * ((rm > 0).mean() - (ro > 0).mean())), 3),
        mean=round(float(rm.mean()), 3),
        tot=round(float(rm.sum()), 1),
    )


def build(dates, r):
    P = positions(dates)
    tom = F.unit_masks(dates, r / 1e4)["TOM"]
    rows = []
    for p in POS:
        s = stat(r, P[p])
        s["pos"] = p
        s["in_tom"] = int((P[p] & tom).sum())
        rows.append(s)
    allrows = s_all = stat(r, tom)
    # 1990 이후
    cut = np.datetime64("1990-01-01", "D").astype(int)
    late = dates >= cut
    rows90 = []
    for p in POS:
        s = stat(r[late], P[p][late])
        s["pos"] = p
        rows90.append(s)
    tom90 = stat(r[late], tom[late])
    return rows, allrows, rows90, tom90, P, tom


def draw(rows, tom_f, out):
    fig, ax = plt.subplots(figsize=(11.2, 5.6))
    xs = np.arange(len(rows))
    f = [x["f"] for x in rows]
    cols = ["#B23A2F" if v < 0 else "#2F6B2C" for v in f]
    ax.bar(xs, f, color=cols, width=0.62)
    ax.axhline(0, color="#333", lw=1.0)
    ax.axhline(tom_f, color="#B07A2A", ls="--", lw=1.3)
    ax.text(len(rows) - 0.55, tom_f + 0.6, "TOM 전체 %+.2f bp/일" % tom_f,
            color="#8A5E1E", fontsize=9, ha="right")
    for i, x in enumerate(rows):
        ax.text(xs[i], x["f"] + (0.7 if x["f"] >= 0 else -0.7), "%+.2f" % x["f"],
                ha="center", va="bottom" if x["f"] >= 0 else "top", fontsize=9)

    ax.set_xticks(xs)
    ax.set_xticklabels(["%s\n%s" % (x["pos"], {"L-2": "마지막-2", "L-1": "마지막-1", "L": "마지막 거래일",
                                               "F": "첫 거래일", "F+1": "첫+1", "F+2": "첫+2"}[x["pos"]]) for x in rows],
                       fontsize=9)
    ax.set_ylabel("f (bp/일)")
    ax.set_ylim(min(f) - 3.5, max(f) + 3.0)
    ax.set_title("e363 TOM 위치 6개 (위치마다 n 1,186) — S&P 1928-01-03~2026-10-22, 사고보유 432.9배(CAGR 6.30%)",
                 fontsize=11)
    ax.grid(axis="y", alpha=0.18)
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    print("saved", out)


def table(rows, rows90, tom, tom90, path):
    L = ["# e363 TOM 위치 6개 (S&P 수익, 창 끝 2026-10-22)", "",
         "정의: e354 `masks()`의 TOM = 그 달 마지막 거래일 ∪ 달력일 1~3일. 위치는 거래일 순서.", "",
         "## 전 표본 1928-01-03~2026-10-22", "",
         "| 위치 | n | TOM 안 | f (bp/일) | σ비 | 승률차 (pp) | 기여 (bp) |", "|---|---|---|---|---|---|---|"]
    for x in rows:
        L.append("| %s | %d | %d | %+.2f | %.3f | %+.2f | %+.0f |"
                 % (x["pos"], x["n"], x["in_tom"], x["f"], x["sd"], x["pm"], x["n"] * x["f"] / 1.0))
    L.append("| **TOM 전체** | %d | %d | **%+.2f** | %.3f | %+.2f | %+.0f |"
             % (tom["n"], tom["n"], tom["f"], tom["sd"], tom["pm"], tom["tot"]))
    L += ["", "## 1990-01-01~2026-10-22", "",
          "| 위치 | n | f (bp/일) | σ비 | 승률차 (pp) |", "|---|---|---|---|---|"]
    for x in rows90:
        L.append("| %s | %d | %+.2f | %.3f | %+.2f |" % (x["pos"], x["n"], x["f"], x["sd"], x["pm"]))
    L.append("| **TOM 전체** | %d | **%+.2f** | %.3f | %+.2f |"
             % (tom90["n"], tom90["f"], tom90["sd"], tom90["pm"]))
    Path(path).write_text("\n".join(L) + "\n", encoding="utf-8")
    print("table", path)


def main(selftest=False):
    dates, r, sha = load()
    rows, tom, rows90, tom90, P, tomm = build(dates, r)
    checks = []
    # (a) 여섯 위치는 서로 겹치지 않는다
    overlap = 0
    for i, a in enumerate(POS):
        for b in POS[i + 1:]:
            overlap += int((P[a] & P[b]).sum())
    checks.append(("(a) 위치 여섯 겹침 0", overlap == 0, overlap))
    # (b) 위치 ∩ TOM 의 n 합 = TOM n
    in_sum = sum(x["in_tom"] for x in rows)
    checks.append(("(b) 위치∩TOM n 합 = TOM n", in_sum == tom["n"], (in_sum, tom["n"])))
    # (c) 위치 ∩ TOM 의 수익 합 = Σr|TOM
    s_in = 0.0
    for p in POS:
        s_in += float(r[P[p] & tomm].sum()) if (P[p] & tomm).sum() else 0.0
    checks.append(("(c) 위치∩TOM 수익 합 = TOM 합", abs(s_in - tom["tot"]) < 3.0, (round(s_in, 1), tom["tot"])))
    for t, o, v in checks:
        print(t, o, v)
    if selftest:
        print("selftest", all(o for _, o, _ in checks))
        return
    if not all(o for _, o, _ in checks):
        print("자기검정 실패 — 표를 내지 않는다")
        return
    draw(rows, tom["f"], D / "tom_days.png")
    table(rows, rows90, tom, tom90, D / "table_tom.md")
    res = dict(experiment="e363_tom_days", end="2026-10-22", sp_sha=sha,
               tom=dict(n=tom["n"], f=tom["f"], sd=tom["sd"], pm=tom["pm"], tot=tom["tot"]),
               rows=rows, rows90=rows90, tom90=tom90, selftest_ok=True)
    (D / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("result.json")
    for x in rows:
        print("%-5s n=%-5d f=%+7.2f sd=%.3f pm=%+6.2f 기여 %+5.0f" % (x["pos"], x["n"], x["f"], x["sd"], x["pm"], x["n"] * x["f"]))
    print("TOM 전체 f %+.2f n %d tot %+.0f" % (tom["f"], tom["n"], tom["tot"]))


if __name__ == "__main__":
    main(selftest=sys.argv[1:] == ["selftest"])
