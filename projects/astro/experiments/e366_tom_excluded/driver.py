"""e366 — TOM을 뺀 현금형을 구간별로 분해. 사전등록 projects/astro/prereg.md §e366.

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
E365 = D.parent / "e365_cash_interest"
COST = 2.0
END_LABEL = "2026-10-22"
A9_365 = dict(cagr=0.0978605, mdd=-0.2847098, expo=26.584471574197188, ep=3084)
A8_365 = dict(cagr=0.0912, mdd=-0.225)

fm.fontManager.addfont("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
plt.rcParams["font.family"] = "Noto Sans CJK KR"
plt.rcParams["axes.unicode_minus"] = False


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e365d", E365 / "driver.py")


def union8(m):
    U = np.zeros(len(m["PH_PRE"]), bool)
    for k in E.NAMES:
        if k == "TOM":
            continue
        U |= m[k]
    return U


def book(r, U, rfb, cost=COST):
    """현금형: 마스크일만 1배, 나머지는 무위험."""
    expo = U.astype(float)
    add = np.diff(np.r_[0.0, expo])
    fee = np.where(add > 0, cost * np.clip(add, 0, 1), 0.0)
    gross = expo * r - fee + (1.0 - expo) * rfb
    cum = np.exp(np.cumsum(gross / 1e4))
    return cum, gross, expo


def window(dates, r, U, rfb, lo, hi):
    a = np.datetime64(lo, "D").astype(int)
    b = np.datetime64(hi, "D").astype(int)
    sel = (dates >= a) & (dates < b)
    d, rr, uu, ff = dates[sel], r[sel], U[sel], rfb[sel]
    cum, gross, expo = book(rr, uu, ff)
    mt = E.metrics(cum, gross, d, "A", ff)
    mt["exposure_mean"] = float(expo.mean())
    mt["episodes"] = int(np.sum(uu & ~np.r_[False, uu[:-1]]))
    mt["cum"] = cum
    bhc = np.exp(np.cumsum(rr / 1e4))
    mt["BH"] = E.metrics(bhc, rr, d, "BH", ff)
    return mt


def main(selftest=False):
    dates, r, m, sha = E.build()
    rf = E.rf_table()
    rfb, miss = E.rf_daily(dates, rf)
    U9 = E.union(m)
    U8 = union8(m)
    n = len(r)

    checks = []
    checks.append(("(a) U9 노출 = e365 26.58%", abs(100.0 * U9.sum() / n - A9_365["expo"]) < 0.01,
                   round(100.0 * U9.sum() / n, 2)))
    checks.append(("(a2) U9 에피소드 = 3,084", E.episodes(U9) == A9_365["ep"], E.episodes(U9)))
    tot = int(U9.sum() - U8.sum())
    want = int((m["TOM"] & ~union8(m)).sum())
    sub = bool(np.all(U9 == (U8 | m["TOM"])))
    only_tom = int((m["TOM"] & union8(m)).sum())
    checks.append(("(d) U9 = U8|TOM, 제외 일수 = TOM 단독분", tot == want and sub,
                   (tot, want, "TOM 중 다른 마스크와 겹친 날 %d" % only_tom)))

    full = {"A9": window(dates, r, U9, rfb, "1928-01-01", "2027-01-01"),
            "A8": window(dates, r, U8, rfb, "1928-01-01", "2027-01-01")}
    checks.append(("(b) A9 전 표본 = e365 9.786%/-28.47%",
                   abs(full["A9"]["cagr"] * 100 - 9.786) < 0.01 and abs(full["A9"]["mdd"] * 100 + 28.47) < 0.02,
                   (round(full["A9"]["cagr"] * 100, 3), round(full["A9"]["mdd"] * 100, 2))))
    checks.append(("(c) A8 전 표본 = e365 9.12%/-22.5%",
                   abs(full["A8"]["cagr"] * 100 - 9.12) < 0.05 and abs(full["A8"]["mdd"] * 100 + 22.5) < 0.1,
                   (round(full["A8"]["cagr"] * 100, 2), round(full["A8"]["mdd"] * 100, 2))))

    per = {
        "전 표본 1928~2026": ("1928-01-01", "2027-01-01"),
        "1928~1989": ("1928-01-01", "1990-01-01"),
        "1990~2026": ("1990-01-01", "2027-01-01"),
        "1960~2026": ("1960-01-01", "2027-01-01"),
    }
    rows = {}
    for lab, (lo, hi) in per.items():
        a9 = window(dates, r, U9, rfb, lo, hi)
        a8 = window(dates, r, U8, rfb, lo, hi)
        rows[lab] = dict(A9=a9, A8=a8)

    L = ["# e366 TOM 제외 구간 분해 (S&P 수익, 창 끝 %s)" % END_LABEL, "",
         "현금형 A: 마스크일만 1배, 나머지는 무위험(F-F RF). 왕복 2bp. 구간 안에서 MDD 새로 잼.", "",
         "| 구간 | 계열 | 노출 | 에피소드 | CAGR | MDD | 변동성 | Sharpe | 회복(개월) | 사고보유 CAGR | 사고보유 MDD |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for lab in per:
        q = rows[lab]
        for key, nm in (("A9", "A9 (9개)"), ("A8", "A8 (TOM 제외)")):
            v = q[key]
            L.append("| %s | %s | %.1f%% | %d | %.2f%% | %.1f%% | %.1f%% | %.2f | %.1f | %.2f%% | %.1f%% |"
                     % (lab, nm, 100 * v["exposure_mean"], v["episodes"], v["cagr"] * 100, v["mdd"] * 100,
                        v["vol"] * 100, v["sharpe"], v["mdd_rec_months"],
                        v["BH"]["cagr"] * 100, v["BH"]["mdd"] * 100))
    (D / "table_tom.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    # 그림: 구간별 A9 vs A8 MDD/CAGR
    labs = list(per)
    x = np.arange(len(labs))
    fig, ax = plt.subplots(1, 2, figsize=(12.4, 4.9))
    for k, (key, col) in enumerate((("A9", "#1f6f5c"), ("A8", "#c2571a"))):
        ax[0].bar(x + (k - 0.5) * 0.38, [rows[l][key]["cagr"] * 100 for l in labs], 0.36,
                  color=col, label=("A9 9개" if key == "A9" else "A8 TOM 제외"))
        ax[1].bar(x + (k - 0.5) * 0.38, [rows[l][key]["mdd"] * 100 for l in labs], 0.36, color=col)
    ax[0].plot(x, [rows[l]["A9"]["BH"]["cagr"] * 100 for l in labs], "k_", ms=22, mew=2, label="사고보유")
    ax[0].set_ylabel("CAGR (%)")
    ax[0].set_title("CAGR: 구간별 (검은 선 = 사고보유)")
    ax[1].set_ylabel("최대낙폭 (%)")
    ax[1].set_title("MDD: 구간별")
    for a in ax:
        a.set_xticks(x)
        a.set_xticklabels(["전 표본\n1928~2026", "1928~1989", "1990~2026", "1960~2026"], fontsize=9)
        a.grid(alpha=0.18, axis="y")
        a.axhline(0, color="#444", lw=0.8)
    ax[0].legend(fontsize=9, framealpha=0.93)
    ax[1].set_ylim(min(rows[l]["A8"]["mdd"] for l in labs) * 100 - 6, 2)
    fig.suptitle("e366 TOM 제외 구간 분해 — S&P 500, 창 끝 %s, 왕복 2bp, 현금은 무위험" % END_LABEL, fontsize=11)
    fig.tight_layout()
    fig.savefig(D / "tom_excluded.png", dpi=150)
    plt.close(fig)

    res = dict(experiment="e366_tom_excluded", end=END_LABEL, sp_sha=sha,
               n_days=int(n), exposure_pct=100.0 * U8.sum() / n,
               checks=[[a, bool(b), c] for a, b, c in checks],
               periods={lab: dict(A9={k: v for k, v in rows[lab]["A9"].items() if k != "cum"},
                                  A8={k: v for k, v in rows[lab]["A8"].items() if k != "cum"}) for lab in per})
    res["selftest_ok"] = all(b for _, b, _ in checks)
    (D / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")

    for a, b, c in checks:
        print(a, b, c)
    for lab in per:
        q = rows[lab]
        print("%-18s A9 %6.2f%% MDD %6.1f%% | A8 %6.2f%% MDD %6.1f%% | BH %6.2f%% %6.1f%%"
              % (lab, q["A9"]["cagr"] * 100, q["A9"]["mdd"] * 100, q["A8"]["cagr"] * 100,
                 q["A8"]["mdd"] * 100, q["A9"]["BH"]["cagr"] * 100, q["A9"]["BH"]["mdd"] * 100))
    print("selftest", res["selftest_ok"])


if __name__ == "__main__":
    main(selftest=sys.argv[1:] == ["selftest"])
