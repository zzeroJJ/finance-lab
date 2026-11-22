"""e367 — 시작연도 격자로 B 오버레이와 사고보유 우열 재기. 사전등록 projects/astro/prereg.md §e367.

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
START_YEARS = list(range(1930, 2016))
E365FULL = dict(BH=6.339, A=9.786, B=13.01)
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


def run(dates, r, U, rfb, i0, kind):
    d, rr, uu, ff = dates[i0:], r[i0:], U[i0:], rfb[i0:]
    if kind == "BH":
        gross = rr
    elif kind in ("A", "A8"):
        expo = uu.astype(float)
        add = np.diff(np.r_[0.0, expo])
        fee = np.where(add > 0, COST * np.clip(add, 0, 1), 0.0)
        gross = expo * rr - fee + (1.0 - expo) * ff
    else:  # B 오버레이
        expo = np.ones(len(rr))
        expo[uu] += 1.0
        add = np.diff(np.r_[0.0, expo])
        fee = np.where(add > 0, COST * np.clip(add, 0, 1), 0.0)
        gross = expo * rr - fee - (expo - 1.0) * ff
    cum = np.exp(np.cumsum(gross / 1e4))
    return E.metrics(cum, gross, d, kind, ff), cum


def main(selftest=False):
    dates, r, m, sha = E.build()
    rf = E.rf_table()
    rfb, miss = E.rf_daily(dates, rf)
    U9 = E.union(m)
    U8 = union8(m)
    n = len(r)

    def i0_of(y):
        a = np.datetime64("%d-01-01" % y, "D").astype(int)
        k = int(np.searchsorted(dates, a, side="left"))
        return k

    rows = []
    for y in START_YEARS:
        i0 = i0_of(y)
        q = {}
        for kind, U in (("B", U9), ("A", U9), ("BH", U9)):
            q[kind], _ = run(dates, r, U, rfb, i0, kind)
        q["A8"], _ = run(dates, r, U8, rfb, i0, "A8")
        rows.append(dict(year=y, i0=i0, n=n - i0, **{k: q[k] for k in ("B", "A", "BH", "A8")}))

    ystar = next((x["year"] for x in rows if x["B"]["cagr"] > x["BH"]["cagr"]), None)
    ystar_sh = next((x["year"] for x in rows if x["B"]["sharpe"] > x["BH"]["sharpe"]), None)
    full = dict()
    for kind in ("B", "A", "BH"):
        full[kind], _ = run(dates, r, U9, rfb, 0, kind)
    full["A8"], _ = run(dates, r, U8, rfb, 0, "A8")

    checks = []
    checks.append(("(a) 1928 시작 = e365 (BH 6.339, A 9.786, B 13.01)",
                   abs(full["BH"]["cagr"] * 100 - E365FULL["BH"]) < 0.01
                   and abs(full["A"]["cagr"] * 100 - E365FULL["A"]) < 0.01
                   and abs(full["B"]["cagr"] * 100 - E365FULL["B"]) < 0.02,
                   (round(full["BH"]["cagr"] * 100, 3), round(full["A"]["cagr"] * 100, 3),
                    round(full["B"]["cagr"] * 100, 2))))
    nest = all(rows[i]["i0"] <= rows[i + 1]["i0"] for i in range(len(rows) - 1))
    lens = all(x["n"] == n - x["i0"] for x in rows)
    checks.append(("(b) 시작연도 자르기 중첩·길이", nest and lens, (rows[0]["i0"], rows[-1]["i0"])))
    ok_c = all(abs((1 + x["B"]["cagr"]) ** x["B"]["yrs"] - x["B"]["total"]) < 1e-6 for x in rows)
    checks.append(("(c) CAGR^yrs = 총배수", ok_c, len(rows)))

    # 표
    L = ["# e367 시작연도별 (S&P 수익, 창 끝 %s)" % END_LABEL, "",
         "각 시작연도 1월 첫 거래일부터 2026-10-22까지를 새 표본으로 잡고 그 안에서 다시 잼. 왕복 2bp, 현금은 무위험.",
         "", "| 시작 | 년수 | B CAGR | 사고보유 CAGR | 차 | B MDD | 사고보유 MDD | A CAGR | A MDD | A8 CAGR | A8 MDD | B Sharpe | 사고보유 Sharpe |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for x in rows:
        L.append("| %d | %.1f | %.2f%% | %.2f%% | %+.2f%%p | %.1f%% | %.1f%% | %.2f%% | %.1f%% | %.2f%% | %.1f%% | %.2f | %.2f |"
                 % (x["year"], x["B"]["yrs"], x["B"]["cagr"] * 100, x["BH"]["cagr"] * 100,
                    (x["B"]["cagr"] - x["BH"]["cagr"]) * 100, x["B"]["mdd"] * 100, x["BH"]["mdd"] * 100,
                    x["A"]["cagr"] * 100, x["A"]["mdd"] * 100, x["A8"]["cagr"] * 100, x["A8"]["mdd"] * 100,
                    x["B"]["sharpe"], x["BH"]["sharpe"]))
    (D / "table_start.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    # 그림
    yr = [x["year"] for x in rows]
    fig, ax = plt.subplots(1, 2, figsize=(12.8, 5.0))
    ax[0].plot(yr, [x["B"]["cagr"] * 100 for x in rows], color="#1f6f5c", lw=2, label="B 오버레이")
    ax[0].plot(yr, [x["BH"]["cagr"] * 100 for x in rows], color="#333", lw=2, label="사고보유")
    ax[0].plot(yr, [x["A"]["cagr"] * 100 for x in rows], color="#c2571a", lw=1.6, label="A 현금형")
    ax[0].plot(yr, [x["A8"]["cagr"] * 100 for x in rows], color="#c2571a", lw=1.2, ls=":", label="A8 TOM 제외")
    if ystar:
        ax[0].axvline(ystar, color="#7a7a7a", lw=1, ls="--")
        ax[0].text(ystar + 1, ax[0].get_ylim()[1] * 0.97, "B>BH 시작 %d" % ystar, fontsize=9, va="top")
    ax[0].axvline(1960, color="#b03030", lw=1, ls=":")
    ax[0].text(1960 + 1, ax[0].get_ylim()[0] + 0.6, "1960", fontsize=9, color="#b03030")
    ax[0].set_xlabel("시작연도")
    ax[0].set_ylabel("CAGR (%)")
    ax[0].set_title("시작연도를 옮겼을 때의 CAGR (끝은 항상 2026-10-22)")
    ax[0].legend(fontsize=9, framealpha=0.93)
    ax[0].grid(alpha=0.18)
    ax[1].plot(yr, [x["B"]["mdd"] * 100 for x in rows], color="#1f6f5c", lw=2, label="B 오버레이")
    ax[1].plot(yr, [x["BH"]["mdd"] * 100 for x in rows], color="#333", lw=2, label="사고보유")
    ax[1].plot(yr, [x["A"]["mdd"] * 100 for x in rows], color="#c2571a", lw=1.6, label="A 현금형+이자")
    ax[1].set_xlabel("시작연도")
    ax[1].set_ylabel("최대낙폭 (%)")
    ax[1].set_title("구간 안에서 새로 잰 MDD")
    ax[1].legend(fontsize=9, framealpha=0.93)
    ax[1].grid(alpha=0.18)
    fig.suptitle("e367 시작연도 격자 1930~2015 — S&P 500, 창 끝 %s, 왕복 2bp" % END_LABEL, fontsize=11)
    fig.tight_layout()
    fig.savefig(D / "start_years.png", dpi=150)
    plt.close(fig)

    res = dict(experiment="e367_start1960", end=END_LABEL, sp_sha=sha, n_days=int(n),
               ystar_cagr=ystar, ystar_sharpe=ystar_sh, full={k: {a: b for a, b in full[k].items() if a != "cum"}
                                                             for k in full},
               checks=[[a, bool(b), c] for a, b, c in checks],
               rows=[{k: (v if k == "year" or k == "i0" or k == "n" else v) for k, v in x.items()} for x in rows])
    res["selftest_ok"] = all(b for _, b, _ in checks)
    (D / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")

    for a, b, c in checks:
        print(a, b, c)
    print("y* (B CAGR > BH) =", ystar, "| Sharpe 기준 =", ystar_sh)
    for y in (1960, 1970, 1980, 1990, 2000, 2010):
        x = next(z for z in rows if z["year"] == y)
        print("%d 시작 %.1f년: B %.2f%% MDD %.1f%% | BH %.2f%% MDD %.1f%% | A %.2f%% MDD %.1f%% | A8 %.2f%% MDD %.1f%%"
              % (y, x["B"]["yrs"], x["B"]["cagr"] * 100, x["B"]["mdd"] * 100, x["BH"]["cagr"] * 100,
                 x["BH"]["mdd"] * 100, x["A"]["cagr"] * 100, x["A"]["mdd"] * 100,
                 x["A8"]["cagr"] * 100, x["A8"]["mdd"] * 100))
    print("selftest", res["selftest_ok"])


if __name__ == "__main__":
    main(selftest=sys.argv[1:] == ["selftest"])
