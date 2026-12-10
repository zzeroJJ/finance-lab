"""r172~r173: 현금 이자를 붙인 11개국 패널에서 이평선 규칙이 낙폭 맞춤 상시 c**를 넘는가.

사전등록 projects/recession/prereg.md ## r172~r173.
회계: r = rf + w*(x - rf) - COST*|dw|, rf = 미국 3개월 T-bill 월별 평균 / 12.
주 통계량: f = SR(규칙) - SR(c**), c** = rf + g*(x - rf) (g는 규칙 MDD에 맞춤, 전표본 고정).
판정: f > 0, 120개월 블록 짝 부트스트랩 단측 p < .025, 반쪽 둘 다 > 0, MDE80 <= 0.10.
"""
import csv
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import world as W  # noqa: E402
import decade as D  # noqa: E402

RAW = W.RAW
COST = D.COST          # 0.1 %p per unit |dw|
BLOCK = 120
REPS = 2000
OUT = os.path.join(W.ROOT, "log", "recession-bot", "cash_leg_r172_r173.json")
START = W.mk("1954-01-01")
END = W.mk("2026-09-01")


def load_rf_monthly():
    """DTB3 일별 관측치를 달별 평균한 뒤 /12 (월 수익 %)."""
    acc = {}
    with open(os.path.join(RAW, "dtb3_fred.csv"), encoding="utf-8") as fh:
        r = csv.reader(fh)
        next(r)
        for row in r:
            if len(row) < 2 or row[1].strip() == "":
                continue
            try:
                k = W.mk(row[0])
                acc.setdefault(k, []).append(float(row[1]))
            except ValueError:
                continue
    return {int(k): float(np.mean(v)) / 12.0 for k, v in acc.items()}


def build_panel(spans):
    """국가별 월수익과 이평선 상태를 만들어 패널 축에 올린다."""
    sers = []
    for c in W.MONTHLY:
        px = W.px_monthly(os.path.join(W.BUNDLE, c + ".csv"))
        sers.append(W.with_returns(W.series(px)))
    ps = W.panel_series(sers)                     # 동일가중 월 가격수익 x
    wmap = {}
    for span in spans:
        pairs = []
        for s in sers:
            f = D.signal(s["price"], span)
            pairs.append((s["month"], D.weights(f, mode="MA")))
        m, w = W.panel_weights(pairs)
        wmap[span] = (m, w)
    return ps, wmap


def align(ps, m_w, rf, lo=START, hi=END):
    """패널 축과 상태 축, rf를 같은 월 인덱스로 맞춘다."""
    wlook = {int(k): float(v) for k, v in zip(*m_w)}
    keep = [i for i, mm in enumerate(ps["month"])
            if lo <= int(mm) < hi and int(mm) in wlook and int(mm) in rf]
    month = np.array([int(ps["month"][i]) for i in keep])
    x = np.array([ps["x"][i] for i in keep])
    w = np.array([wlook[m] for m in month])
    rf = np.array([rf[m] for m in month])
    return {"month": month, "x": x, "w": w, "rf": rf}


def sharpe(r):
    s = r.std(ddof=1)
    return float(np.sqrt(12.0) * r.mean() / s) if s > 0 else 0.0


def cagr(r):
    n = len(r)
    return float((np.prod(1.0 + r / 100.0) ** (12.0 / n) - 1.0) * 100.0)


def mdd(r):
    c = np.cumprod(1.0 + r / 100.0)
    return float((c / np.maximum.accumulate(c) - 1.0).min() * 100.0)


def acct(A, w, rf, cost=COST, x=None):
    """r = rf + w*(x - rf) - cost*|dw|."""
    x = A["x"] if x is None else x
    rf = A["rf"] if rf is None else rf
    prev = np.concatenate(([1.0], w[:-1]))
    return rf + w * (x - rf) - cost * np.abs(w - prev)


def match_g(A, rule_r, rf, x=None, grid=np.arange(0.0, 1.0001, 0.001)):
    """규칙 MDD와 같은 낙폭이 되는 고정 노출 g."""
    x = A["x"] if x is None else x
    rf = A["rf"] if rf is None else rf
    target = mdd(rule_r)
    md = np.array([mdd(rf + g * (x - rf)) for g in grid])
    g = float(grid[int(np.argmin(np.abs(md - target)))])
    return g, rf + g * (x - rf)


def boot_diff(r_rule, r_c, block=BLOCK, reps=REPS, seed=172001):
    """블록 짝 부트스트랩: SR(규칙) - SR(c**)의 표본 분포."""
    n = len(r_rule)
    nb = n // block
    edges = [(k * block, min((k + 1) * block, n)) for k in range(nb + (1 if n % block else 0))]
    tab = []
    for lo, hi in edges:
        a, b = r_rule[lo:hi], r_c[lo:hi]
        tab.append((len(a), a.sum(), (a ** 2).sum(), b.sum(), (b ** 2).sum()))
    T = np.array(tab, dtype=float)
    rng = np.random.default_rng(seed)
    pick = rng.integers(0, len(T), (reps, len(T)))
    n = T[pick, 0].sum(1)
    sr_a = _sr(T[pick, 1].sum(1), T[pick, 2].sum(1), n)
    sr_b = _sr(T[pick, 3].sum(1), T[pick, 4].sum(1), n)
    return sr_a - sr_b


def _sr(s1, s2, n):
    mean = s1 / n
    var = np.maximum((s2 - n * mean ** 2) / (n - 1.0), 1e-18)
    return np.sqrt(12.0) * mean / np.sqrt(var)


def sr_of(r):
    return dstats(r)["sr"]


def dstats(r):
    return {"sr": sharpe(r), "cagr": cagr(r), "mdd": mdd(r), "n": int(len(r)),
            "turnover": float(np.abs(np.diff(np.concatenate(([1.0], np.ones(len(r)))))).sum())}


def run(A, span, tag, seed, cost=COST, rf_mode="tbill", rf_const=None):
    if rf_mode == "zero":
        rf = np.zeros(len(A["x"]))
        x = A["x"]
    elif rf_mode == "const":
        rf = np.full(len(A["x"]), float(rf_const) / 12.0)
        x = A["x"]
    else:
        rf = A["rf"]
        x = A["x"]
    w = A["w"]
    r_rule = acct(A, w, rf, cost=cost, x=x)
    g, r_c = match_g(A, r_rule, rf, x=x)
    diff = sharpe(r_rule) - sharpe(r_c)
    boot = boot_diff(r_rule, r_c, seed=seed)
    p = float((boot <= 0.0).mean())
    half = len(r_rule) // 2
    h1 = sharpe(r_rule[:half]) - sharpe(r_c[:half])
    h2 = sharpe(r_rule[half:]) - sharpe(r_c[half:])
    se = float(boot.std(ddof=1))
    turn = float(np.abs(np.diff(np.concatenate(([w[0]], w)))).sum())
    return {
        "tag": tag, "span": span, "window": [W.ym(int(A["month"][0])), W.ym(int(A["month"][-1]))],
        "n": int(len(r_rule)), "rf_mode": rf_mode, "rf_const": rf_const, "cost": cost,
        "f": float(diff), "p": p, "se": se, "mde": 2.8 * se,
        "ci95": [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))],
        "half1": float(h1), "half2": float(h2),
        "sr_rule": sharpe(r_rule), "cagr_rule": cagr(r_rule), "mdd_rule": mdd(r_rule),
        "sr_b0": sharpe(rf + (x - rf)), "cagr_b0": cagr(rf + (x - rf)), "mdd_b0": mdd(rf + (x - rf)),
        "sr_c": sharpe(r_c), "cagr_c": cagr(r_c), "mdd_c": mdd(r_c), "g": g,
        "expo": float(w.mean()), "switches": turn, "avg_rf_m": float(rf.mean()),
        "rho1": float(np.corrcoef(r_rule[:-1], r_rule[1:])[0, 1]),
        "p_b12": float((boot_diff(r_rule, r_c, block=12, seed=seed + 7) <= 0.0).mean()),
        "p_b60": float((boot_diff(r_rule, r_c, block=60, seed=seed + 11) <= 0.0).mean()),
    }


def main():
    rf = load_rf_monthly()
    ps, wmap = build_panel([10, 6])
    out = {"rows": [], "descriptive": []}
    specs = [("r172", 10, 172001), ("r173", 6, 172002)]
    Alist = {}
    for tag, span, seed in specs:
        A = align(ps, wmap[span], rf)
        Alist[tag] = (A, span, seed)
        row = run(A, span, tag, seed)
        out["rows"].append(row)
        print("%s span%d %s~%s n%d f %+.4f p %.4f half %+.4f/%+.4f SR %.4f c %.4f(g %.3f) mde %.4f" % (
            tag, span, row["window"][0], row["window"][1], row["n"], row["f"], row["p"],
            row["half1"], row["half2"], row["sr_rule"], row["sr_c"], row["g"], row["mde"]))

    # 판정 밖 서술: 같은 창 rf=0, 고정 rf, 비용 격자, kr 제외
    for tag, span, seed in specs:
        A, span, seed = Alist[tag]
        out["descriptive"].append(run(A, span, tag + "_rf0", seed + 100, rf_mode="zero"))
        out["descriptive"].append(run(A, span, tag + "_rf2", seed + 200, rf_mode="const", rf_const=2.0))
        out["descriptive"].append(run(A, span, tag + "_rf4", seed + 300, rf_mode="const", rf_const=4.0))
        for c in (0.0, 0.25, 0.5):
            out["descriptive"].append(run(A, span, tag + "_cost%d" % int(c * 100), seed + 400 + int(c * 100), cost=c))
    # kr 제외
    ps9, wmap9 = None, None
    sers = []
    for c in W.MONTHLY:
        if c == "kr":
            continue
        px = W.px_monthly(os.path.join(W.BUNDLE, c + ".csv"))
        sers.append(W.with_returns(W.series(px)))
    ps9 = W.panel_series(sers)
    for tag, span, seed in specs:
        pairs = [(s["month"], D.weights(D.signal(s["price"], span), mode="MA")) for s in sers]
        m, w = W.panel_weights(pairs)
        A9 = align(ps9, (m, w), rf)
        out["descriptive"].append(run(A9, span, tag + "_noKR", seed + 500))
    for d in out["descriptive"]:
        print("  %-12s f %+.4f p %.4f mde %.4f SR %.4f c %.4f" % (
            d["tag"], d["f"], d["p"], d["mde"], d["sr_rule"], d["sr_c"]))
    json.dump(out, open(OUT, "w"), ensure_ascii=False, indent=1)
    print("saved", OUT)


if __name__ == "__main__":
    main()
