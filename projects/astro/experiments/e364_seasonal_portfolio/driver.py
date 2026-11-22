"""e364 — 수익 f ≥ +10bp 계절성 9개를 합친 포트폴리오의 CAGR·MDD. 사전등록 prereg.md §e364.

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
COST = 2.0          # 에피소드당 왕복 bp
FUND = 0.04         # 추가 노출 조달 연 4%
END_LABEL = "2026-10-22"
NAMES = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


F = imp("e356d", E356 / "driver.py")

fm.fontManager.addfont("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
plt.rcParams["font.family"] = "Noto Sans CJK KR"
plt.rcParams["axes.unicode_minus"] = False


def build():
    dates, r0, sha = F.load_sp()
    r = r0 * 1e4
    MU = F.unit_masks(dates, r0)
    M36 = F.e336_masks(dates)
    x = dates.astype("datetime64[D]")
    mo = x.astype("datetime64[M]").astype(int) % 12 + 1
    dom = (x - x.astype("datetime64[M]")).astype(int) + 1
    m = {
        "PH_PRE": MU["PH_PRE"],
        "T7": (mo == 7) & (dom <= 5),
        "SANTA": MU["SANTA"],
        "TOM": MU["TOM"],
        "WOM1xDOWF": M36["WOM1xDOWF"][0],
        "WOM1xDOWW": M36["WOM1xDOWW"][0],
        "WOM5xDOWW": M36["WOM5xDOWW"][0],
        "REBOUND": MU["REBOUND"],
        "FOMC": F.fomc_mask(dates),
    }
    return dates, r, m, sha


def union(m):
    U = np.zeros(len(next(iter(m.values()))), bool)
    for k in NAMES:
        U |= m[k]
    return U


def episodes(U):
    """0->1 전이 횟수."""
    return int(np.sum(U & ~np.r_[False, U[:-1]]))


def equity(r, U, variant, cost=COST, fund=FUND):
    n = len(r)
    expo = np.zeros(n)
    if variant == "A":
        expo[U] = 1.0
    else:
        expo[:] = 1.0
        expo[U] += 1.0
    # 비용: 노출이 늘어나는 날(에피소드 시작) 왕복
    add = np.diff(np.r_[0.0, expo])
    fee = np.where(add > 0, cost * np.clip(add, 0, 1), 0.0)
    gross = expo * r - fee
    if variant == "B":
        gross = gross - np.where(expo > 1.0, fund / 252.0 * 1e4, 0.0)
    logret = gross / 1e4
    cum = np.exp(np.cumsum(logret))
    return cum, gross, expo


def metrics(cum, gross, dates, label):
    yrs = (dates[-1] - dates[0]) / 365.25
    cagr = cum[-1] ** (1 / yrs) - 1
    peak = np.maximum.accumulate(cum)
    dd = cum / peak - 1
    mdd = dd.min()
    # MDD 지속: 최저점 이후 회복까지
    k = int(np.argmin(dd))
    rec = np.where(cum[k:] >= peak[k])[0]
    rec_m = 0.0 if len(rec) == 0 else (dates[k + rec[0]] - dates[k]) / 30.44
    vol = gross.std(ddof=1) / 1e4 * np.sqrt(252)
    sharpe = (gross.mean() / gross.std(ddof=1)) * np.sqrt(252) if gross.std() > 0 else 0.0
    return dict(label=label, cagr=float(cagr), mdd=float(mdd), vol=float(vol),
                sharpe=float(sharpe), total=float(cum[-1]), worst=float(gross.min()),
                mdd_rec_months=float(rec_m), yrs=float(yrs))


def main(selftest=False):
    dates, r, m, sha = build()
    U = union(m)
    yrs = (dates[-1] - dates[0]) / 365.25
    n = len(r)
    rows = []
    for k in NAMES:
        mk = m[k]
        f = 1e4 * (r[mk].mean() - r[~mk].mean()) / 1e4
        rows.append(dict(mask=k, n=int(mk.sum()), f=float(f)))
    expo_pct = 100.0 * U.sum() / n

    out = {}
    for v, lab in (("A", "A 현금형(U에만 1배)"), ("B", "B 오버레이(상시 1 + U에 1)")):
        cum, gross, expo = equity(r, U, v)
        out[v] = metrics(cum, gross, dates, lab)
        out[v]["cum"] = cum
        out[v]["exposure_mean"] = float(expo.mean())
    # 사고보유
    cum_bh = np.exp(np.cumsum(r / 1e4))
    out["BH"] = metrics(cum_bh, r, dates, "사고보유")
    out["BH"]["cum"] = cum_bh

    # 기준선: 전부 현금
    cash = np.exp(np.zeros(n))
    out["CASH"] = metrics(cash, np.zeros(n), dates, "전부 현금")

    # 구간 분할
    def split(lo, hi):
        sel = (dates >= np.datetime64(lo, "D").astype(int)) & (dates < np.datetime64(hi, "D").astype(int))
        q = {}
        for v in ("A", "B"):
            cum, gross, expo = equity(r[sel], U[sel], v)
            q[v] = metrics(cum, gross, dates[sel], v)
        cum_bh = np.exp(np.cumsum(r[sel] / 1e4))
        q["BH"] = metrics(cum_bh, r[sel], dates[sel], "BH")
        return q

    per = {
        "1928~1989": split("1928-01-01", "1990-01-01"),
        "1990~2026": split("1990-01-01", "2027-01-01"),
        "1928~1977.5": split("1928-01-01", "1977-07-01"),
        "1977.5~2026": split("1977-07-01", "2027-01-01"),
    }

    # 마스크 하나씩 빼기
    drop = {}
    for k in NAMES:
        rest = np.zeros(n, bool)
        for o in NAMES:
            if o != k:
                rest |= m[o]
        cum, gross, expo = equity(r, rest, "B")
        mt = metrics(cum, gross, dates, "B-" + k)
        drop[k] = dict(cagr=mt["cagr"], mdd=mt["mdd"], exposure_mean=float(expo.mean()))

    ep = episodes(U)
    res = dict(experiment="e364_seasonal_portfolio", end=END_LABEL, sp_sha=sha,
               n_days=n, years=float(yrs), masks=rows, exposure_pct=float(expo_pct),
               episodes=ep, episodes_per_year=float(ep / yrs),
               cost_bp=COST, fund=FUND,
               A=out["A"], B=out["B"], BH=out["BH"], CASH=out["CASH"],
               periods=per, drop=drop)

    # 자기검정
    checks = []
    a_ok = all(abs(x["n"] - e) / max(e, 1) < 0.005 for x, e in zip(rows, [575, 259, 517, 3561, 1121, 1153, 405, 53, 955]))
    checks.append(("(a) 마스크 n 9개 사전 기대값 일치", a_ok,
                   [(x["mask"], x["n"]) for x in rows]))
    checks.append(("(b) U 비중 25~40%", 25 <= expo_pct <= 40, round(expo_pct, 2)))
    checks.append(("(c) 전부 현금 CAGR 0", abs(out["CASH"]["cagr"]) < 1e-12, out["CASH"]["cagr"]))
    checks.append(("(d) 사고보유 CAGR 6.30~6.40%", 0.0630 <= out["BH"]["cagr"] <= 0.0640,
                   round(out["BH"]["cagr"] * 100, 3)))
    res["selftest"] = [c[0] + " " + str(c[1]) for c in checks]
    res["selftest_ok"] = bool(all(c[1] for c in checks))

    if selftest:
        for c in checks:
            print(c[0], c[1], c[2])
        print("selftest", res["selftest_ok"])
        return

    # 그림
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12.6, 10.4), height_ratios=[1.35, 0.85])
    t = dates.astype("datetime64[D]").astype("datetime64[Y]").astype(object)
    xd = np.array([np.datetime64(int(d), "D") for d in dates.tolist()])
    for k, lab, c, ls in (("BH", "사고보유 100%", "#333333", "-"),
                          ("B", "B 오버레이(상시 1 + 마스크일 1)", "#1F5C3A", "-"),
                          ("A", "A 현금형(마스크일만 1)", "#B07A2A", "-")):
        ax1.plot(xd, out[k]["cum"], lw=1.6 if k != "A" else 1.4, c=c, ls=ls,
                 label="%s  CAGR %.2f%%  MDD %.0f%%" % (lab, out[k]["cagr"] * 100, out[k]["mdd"] * 100))
    ax1.set_yscale("log")
    ax1.set_ylabel("자산곡선 (1928-01-03 = 1, 로그)")
    ax1.grid(alpha=0.18, which="both")
    ax1.legend(loc="upper left", fontsize=9.5, framealpha=0.93)
    ax1.set_title("e364 계절성 9개 합친 포트폴리오 — S&P 500 1928-01-03~%s, 사고보유 433.9배(CAGR 6.34%%), 왕복 %.0fbp 반영"
                  % (END_LABEL, COST), fontsize=11.5)

    for k, lab, c in (("BH", "사고보유", "#333333"), ("B", "B 오버레이", "#1F5C3A"), ("A", "A 현금형", "#B07A2A")):
        cum = out[k]["cum"]
        peak = np.maximum.accumulate(cum)
        ax2.plot(xd, (cum / peak - 1) * 100, lw=1.1, c=c, label="%s  MDD %.1f%%" % (lab, out[k]["mdd"] * 100))
    ax2.set_ylabel("고점 대비 낙폭 (%)")
    ax2.grid(alpha=0.18)
    ax2.legend(loc="lower left", fontsize=9.5, framealpha=0.93)
    ax2.set_title("같은 자산곡선의 낙폭", fontsize=10)

    fig.savefig(D / "portfolio.png", dpi=150, bbox_inches="tight")

    # 표
    lines = ["# e364 계절성 9개 합친 포트폴리오 (창 끝 %s)" % END_LABEL, "",
             "합집합 비중 %.2f%%, 에피소드 %d회(연 %.1f회), 왕복 비용 %.0fbp." % (expo_pct, ep, ep / yrs, COST), "",
             "## 전 표본 1928-01-03~%s (%.2f년)" % (END_LABEL, yrs), "",
             "| 전략 | CAGR | MDD | 연 변동성 | Sharpe | 총배수 | 최악일 | MDD 회복 |",
             "|---|---|---|---|---|---|---|---|"]
    for k in ("BH", "B", "A"):
        v = out[k]
        lines.append("| %s | %.2f%% | %.1f%% | %.1f%% | %.2f | %.1f배 | %.0fbp | %.0f개월 |"
                     % (v["label"], v["cagr"] * 100, v["mdd"] * 100, v["vol"] * 100, v["sharpe"],
                        v["total"], v["worst"], v["mdd_rec_months"]))
    lines += ["", "## 구간별", "", "| 구간 | 전략 | CAGR | MDD | 노출 |", "|---|---|---|---|---|"]
    for pn, q in per.items():
        for k in ("BH", "B", "A"):
            v = q[k]
            lines.append("| %s | %s | %.2f%% | %.1f%% | |" % (pn, k, v["cagr"] * 100, v["mdd"] * 100))
    lines += ["", "## 마스크별", "", "| 마스크 | n | f (bp/일) |", "|---|---|---|"]
    for x in rows:
        lines.append("| %s | %d | %+.2f |" % (x["mask"], x["n"], x["f"]))
    lines += ["", "## 하나씩 뺐을 때 (B 오버레이)", "", "| 뺀 마스크 | CAGR | MDD | 노출 |", "|---|---|---|---|"]
    for k in NAMES:
        v = drop[k]
        lines.append("| %s | %.2f%% | %.1f%% | %.1f%% |" % (k, v["cagr"] * 100, v["mdd"] * 100, v["exposure_mean"] * 100))
    (D / "table_portfolio.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    for k in ("A", "B", "BH", "CASH"):
        res[k] = {kk: vv for kk, vv in out[k].items() if kk != "cum"}
    (D / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")

    for k in ("BH", "B", "A"):
        v = out[k]
        print("%-28s CAGR %6.2f%%  MDD %6.1f%%  vol %5.1f%%  Sharpe %5.2f  x %.1f"
              % (v["label"], v["cagr"] * 100, v["mdd"] * 100, v["vol"] * 100, v["sharpe"], v["total"]))
    print("노출 %.2f%%, 에피소드 %d (연 %.1f)" % (expo_pct, ep, ep / yrs))
    for pn, q in per.items():
        print("%-14s BH %5.2f%%/MDD %5.1f%% | B %5.2f%%/MDD %5.1f%% | A %5.2f%%/MDD %5.1f%%"
              % (pn, q["BH"]["cagr"] * 100, q["BH"]["mdd"] * 100,
                 q["B"]["cagr"] * 100, q["B"]["mdd"] * 100, q["A"]["cagr"] * 100, q["A"]["mdd"] * 100))
    print("selftest", res["selftest_ok"])


if __name__ == "__main__":
    main(selftest=sys.argv[1:] == ["selftest"])
