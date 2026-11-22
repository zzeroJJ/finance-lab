"""e365 — 현금형에 무위험 단기금리를 붙여 다시 재기. 사전등록 projects/astro/prereg.md §e365.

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
ROOT = D.parents[3]
FF = ROOT / "data" / "raw" / "F-F_Research_Data_Factors.csv"
TB3 = ROOT / "data" / "raw" / "tb3ms_fred.csv"
COST = 2.0
END_LABEL = "2026-10-22"
NAMES = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
A364 = dict(cagr=0.0722, mdd=-0.296)  # e364 현금형(rf=0) 재현 목표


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


def rf_table():
    """(연,월) -> 그 달 수익률(퍼센트). F-F RF 는 월 단위 퍼센트, TB3MS 는 연 퍼센트라 /12."""
    out = {}
    tb = {}
    with open(TB3) as f:
        next(f)
        for line in f:
            p = line.strip().split(",")
            if len(p) < 2 or not p[1]:
                continue
            y, mo = p[0][:4], p[0][5:7]
            tb[(int(y), int(mo))] = float(p[1]) / 12.0
    with open(FF) as f:
        lines = f.read().replace("\r", "").split("\n")
    for line in lines:
        p = [q.strip() for q in line.split(",")]
        if len(p) < 5 or len(p[0]) != 6 or not p[0].isdigit():
            continue
        key = (int(p[0][:4]), int(p[0][4:6]))
        val = float(p[4]) if p[4] else 0.0
        if val == 0.0 and key in tb:
            val = tb[key]  # F-F 의 0 은 결측 대체가 아니라 실제 0 이지만 2026년은 없음
        out[key] = val
    for k, v in tb.items():
        if k not in out or k[0] >= 2026:
            out[k] = v
    return out


def rf_daily(dates, rf, zero=False):
    x = dates.astype("datetime64[D]")
    yr = x.astype("datetime64[Y]").astype(int) + 1970
    mo = x.astype("datetime64[M]").astype(int) % 12 + 1
    keys = list(zip(yr.tolist(), mo.tolist()))
    from collections import Counter
    cnt = Counter(keys)
    out = np.zeros(len(dates))
    miss = set()
    for i, k in enumerate(keys):
        if zero:
            continue
        if k not in rf:
            miss.add(k)
            continue
        out[i] = rf[k] / 100.0 / cnt[k] * 1e4  # rf 는 이미 월 단위 퍼센트
    return out, sorted(miss)


def union(m):
    U = np.zeros(len(next(iter(m.values()))), bool)
    for k in NAMES:
        U |= m[k]
    return U


def episodes(U):
    return int(np.sum(U & ~np.r_[False, U[:-1]]))


def equity(r, U, variant, rfb, cost=COST):
    n = len(r)
    expo = np.zeros(n)
    if variant == "A":
        expo[U] = 1.0
    else:
        expo[:] = 1.0
        expo[U] += 1.0
    add = np.diff(np.r_[0.0, expo])
    fee = np.where(add > 0, cost * np.clip(add, 0, 1), 0.0)
    if variant == "A":
        gross = expo * r - fee + (1.0 - expo) * rfb
    else:
        gross = expo * r - fee - (expo - 1.0) * rfb
    cum = np.exp(np.cumsum(gross / 1e4))
    return cum, gross, expo


def metrics(cum, gross, dates, label, rfb=None):
    yrs = (dates[-1] - dates[0]) / 365.25
    cagr = cum[-1] ** (1 / yrs) - 1
    peak = np.maximum.accumulate(cum)
    dd = cum / peak - 1
    mdd = dd.min()
    k = int(np.argmin(dd))
    rec = np.where(cum[k:] >= peak[k])[0]
    rec_m = 0.0 if len(rec) == 0 else (dates[k + rec[0]] - dates[k]) / 30.44
    vol = gross.std(ddof=1) / 1e4 * np.sqrt(252)
    ex = gross - (rfb if rfb is not None else 0.0)
    sharpe = (ex.mean() / ex.std(ddof=1)) * np.sqrt(252) if ex.std() > 0 else 0.0
    return dict(label=label, cagr=float(cagr), mdd=float(mdd), vol=float(vol),
                sharpe=float(sharpe), total=float(cum[-1]), worst=float(gross.min()),
                mdd_rec_months=float(rec_m), yrs=float(yrs))


def main(selftest=False):
    dates, r, m, sha = build()
    U = union(m)
    n = len(r)
    yrs = (dates[-1] - dates[0]) / 365.25
    rf = rf_table()
    rfb, miss = rf_daily(dates, rf)
    rfb0, _ = rf_daily(dates, rf, zero=True)

    rows = []
    for k in NAMES:
        mk = m[k]
        rows.append(dict(mask=k, n=int(mk.sum()), f=float(r[mk].mean() - r[~mk].mean())))
    expo_pct = 100.0 * U.sum() / n
    ep = episodes(U)

    out = {}
    for v, lab in (("A", "A 현금형(마스크일만 1배 + 현금이자)"), ("B", "B 오버레이(상시 1 + 마스크일 1)")):
        cum, gross, expo = equity(r, U, v, rfb)
        out[v] = metrics(cum, gross, dates, lab, rfb)
        out[v]["cum"] = cum
        out[v]["exposure_mean"] = float(expo.mean())
    cum_bh = np.exp(np.cumsum(r / 1e4))
    out["BH"] = metrics(cum_bh, r, dates, "사고보유", rfb)
    out["BH"]["cum"] = cum_bh
    out["CASH"] = metrics(np.exp(np.cumsum(rfb / 1e4)), rfb, dates, "전부 현금(무위험)", rfb)
    out["CASH"]["cum"] = np.exp(np.cumsum(rfb / 1e4))
    # 사전등록 (b): rf=0 재현
    cum0, gross0, _ = equity(r, U, "A", rfb0)
    out["A_rf0"] = metrics(cum0, gross0, dates, "A rf=0 (e364 재현)", None)
    out["A_rf0"]["cum"] = cum0

    def split(lo, hi):
        sel = (dates >= np.datetime64(lo, "D").astype(int)) & (dates < np.datetime64(hi, "D").astype(int))
        q = {}
        for v in ("A", "B"):
            cum, gross, expo = equity(r[sel], U[sel], v, rfb[sel])
            q[v] = metrics(cum, gross, dates[sel], v, rfb[sel])
        q["BH"] = metrics(np.exp(np.cumsum(r[sel] / 1e4)), r[sel], dates[sel], "BH", rfb[sel])
        q["CASH"] = metrics(np.exp(np.cumsum(rfb[sel] / 1e4)), rfb[sel], dates[sel], "CASH", rfb[sel])
        return q

    per = {
        "1928~1989": split("1928-01-01", "1990-01-01"),
        "1990~2026": split("1990-01-01", "2027-01-01"),
        "1928~1977.5": split("1928-01-01", "1977-07-01"),
        "1977.5~2026": split("1977-07-01", "2027-01-01"),
    }

    drop = {}
    for k in NAMES:
        rest = np.zeros(n, bool)
        for o in NAMES:
            if o != k:
                rest |= m[o]
        cum, gross, expo = equity(r, rest, "A", rfb)
        mt = metrics(cum, gross, dates, "A-" + k, rfb)
        drop[k] = dict(cagr=mt["cagr"], mdd=mt["mdd"], exposure_mean=float(expo.mean()))

    checks = []
    checks.append(("(a) 마스크 n 9개 e364와 일치",
                   [x["n"] for x in rows] == [575, 259, 517, 3561, 1121, 1153, 405, 53, 955],
                   [(x["mask"], x["n"]) for x in rows]))
    checks.append(("(b) rf=0 이면 e364 현금형 재현",
                   abs(out["A_rf0"]["cagr"] - A364["cagr"]) < 0.0005 and abs(out["A_rf0"]["mdd"] - A364["mdd"]) < 0.0005,
                   (round(out["A_rf0"]["cagr"] * 100, 3), round(out["A_rf0"]["mdd"] * 100, 2))))
    # (c) 일할 합 = 월 금리
    x = dates.astype("datetime64[D]")
    ym = [(int(str(d)[:4]), int(str(d)[5:7])) for d in x.tolist()]
    worst = 0.0
    seen = set()
    for i, k in enumerate(ym):
        if k in seen:
            continue
        seen.add(k)
        s = sum(rfb[j] for j in range(n) if ym[j] == k) / 1e4
        if k in rf:
            worst = max(worst, abs(s - rf[k] / 100.0))
    checks.append(("(c) 일할 합 = 월 금리", worst < 1e-9, worst))
    checks.append(("(d) 사고보유 CAGR 6.34%",
                   abs(out["BH"]["cagr"] - 0.06339) < 0.0002, round(out["BH"]["cagr"] * 100, 3)))
    checks.append(("(e) rf 결측 0", len(miss) == 0, miss[:5]))

    res = dict(experiment="e365_cash_interest", end=END_LABEL, sp_sha=sha, n_days=n, years=float(yrs),
               masks=rows, exposure_pct=float(expo_pct), episodes=ep, cost_bp=COST,
               rf_source="F-F RF 1926-07~, 2026년 TB3MS/12",
               rf_mean_pct=float(np.mean([v for k, v in rf.items() if 1928 <= k[0] <= 2026])),
               A={k: v for k, v in out["A"].items() if k != "cum"},
               B={k: v for k, v in out["B"].items() if k != "cum"},
               BH={k: v for k, v in out["BH"].items() if k != "cum"},
               CASH={k: v for k, v in out["CASH"].items() if k != "cum"},
               A_rf0={k: v for k, v in out["A_rf0"].items() if k != "cum"},
               periods=per, drop=drop,
               selftest=[c[0] + " " + str(c[1]) for c in checks],
               selftest_ok=bool(all(c[1] for c in checks)))

    if selftest:
        for c in checks:
            print(c[0], c[1], c[2])
        print("selftest", res["selftest_ok"])
        return

    # 그림
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12.6, 10.4), height_ratios=[1.35, 0.85])
    xd = np.array([np.datetime64(int(d), "D") for d in dates.tolist()])
    series = (("BH", "사고보유 100%", "#333333"),
              ("B", "B 오버레이(상시 1 + 마스크일 1)", "#1F5C3A"),
              ("A", "A 현금형(마스크일 1배 + 현금 무위험 이자)", "#B07A2A"),
              ("CASH", "전부 현금(무위험)", "#7A7A9A"))
    for k, lab, c in series:
        ax1.plot(xd, out[k]["cum"], lw=1.5, c=c,
                 label="%s  CAGR %.2f%%  MDD %.0f%%  Sharpe %.2f"
                       % (lab, out[k]["cagr"] * 100, out[k]["mdd"] * 100, out[k]["sharpe"]))
    ax1.set_yscale("log")
    ax1.set_ylabel("자산곡선 (1928-01-03 = 1, 로그)")
    ax1.grid(alpha=0.18, which="both")
    ax1.legend(loc="upper left", fontsize=9.0, framealpha=0.93)
    ax1.set_title("e365 현금 이자 포함 — S&P 500 1928-01-03~%s, 사고보유 %.1f배(CAGR 6.34%%), 왕복 %.0fbp, 현금·조달 = 무위험 단기금리"
                  % (END_LABEL, out["BH"]["total"], COST), fontsize=11)
    for k, lab, c in series[:3]:
        cum = out[k]["cum"]
        dd = cum / np.maximum.accumulate(cum) - 1
        ax2.plot(xd, dd * 100, lw=0.9, c=c, label="%s  MDD %.0f%%" % (lab.split("(")[0], out[k]["mdd"] * 100))
    ax2.set_ylabel("고점 대비 낙폭 (%)")
    ax2.grid(alpha=0.18)
    ax2.legend(loc="lower left", fontsize=9, framealpha=0.93)
    ax2.set_title("같은 자산곡선의 낙폭", fontsize=10)
    fig.tight_layout()
    fig.savefig(D / "cash_interest.png", dpi=130)
    print("saved", D / "cash_interest.png")

    # 표
    lines = ["# e365 현금 이자 포함 (S&P 수익, 창 끝 %s)\n" % END_LABEL,
             "무위험: F-F `RF` 월 1926-07~, 2026년은 `TB3MS`/12. 일할은 그 달 수익일 수로 나눔. 왕복 %.0fbp.\n" % COST,
             "## 전 표본 1928-01-03~%s (%.2f년, 수익일 %d)\n" % (END_LABEL, yrs, n),
             "| 계열 | CAGR | MDD | 회복(개월) | 변동성 | Sharpe | 총배수 | 최악일(bp) |",
             "|---|---|---|---|---|---|---|---|"]
    for k, lab in (("BH", "사고보유 100%"), ("B", "B 오버레이"), ("A", "A 현금형+이자"),
                   ("A_rf0", "A 현금형(이자 0, e364)"), ("CASH", "전부 현금(무위험)")):
        v = out[k]
        lines.append("| %s | %.2f%% | %.1f%% | %.1f | %.1f%% | %.2f | %.1f배 | %+.0f |"
                     % (lab, v["cagr"] * 100, v["mdd"] * 100, v["mdd_rec_months"],
                        v["vol"] * 100, v["sharpe"], v["total"], v["worst"]))
    lines.append("\n## 구간\n")
    lines.append("| 구간 | 사고보유 CAGR | 사고보유 MDD | A CAGR | A MDD | B CAGR | B MDD | 현금 CAGR |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for pn, q in per.items():
        lines.append("| %s | %.2f%% | %.1f%% | %.2f%% | %.1f%% | %.2f%% | %.1f%% | %.2f%% |"
                     % (pn, q["BH"]["cagr"] * 100, q["BH"]["mdd"] * 100, q["A"]["cagr"] * 100,
                        q["A"]["mdd"] * 100, q["B"]["cagr"] * 100, q["B"]["mdd"] * 100,
                        q["CASH"]["cagr"] * 100))
    lines.append("\n## 마스크 하나 빼기 (A 현금형+이자)\n")
    lines.append("| 뺀 마스크 | CAGR | Δ | MDD |")
    lines.append("|---|---|---|---|")
    for k in NAMES:
        lines.append("| %s | %.2f%% | %+.2f%%p | %.1f%% |"
                     % (k, drop[k]["cagr"] * 100, (drop[k]["cagr"] - out["A"]["cagr"]) * 100,
                        drop[k]["mdd"] * 100))
    (D / "table_cash.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("table", D / "table_cash.md")

    (D / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print("A %.2f%% MDD %.1f%% | B %.2f%% MDD %.1f%% | BH %.2f%% MDD %.1f%% | CASH %.2f%%"
          % (out["A"]["cagr"] * 100, out["A"]["mdd"] * 100, out["B"]["cagr"] * 100,
             out["B"]["mdd"] * 100, out["BH"]["cagr"] * 100, out["BH"]["mdd"] * 100,
             out["CASH"]["cagr"] * 100))


if __name__ == "__main__":
    main(selftest=sys.argv[1:] == ["selftest"])
