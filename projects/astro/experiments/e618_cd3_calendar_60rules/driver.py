"""e618 — Cd3 천문·달력 > 데이터마이닝: S&P 500 월×요일 60개 캘린더 룰의 최고 셀 초과수익.

y_t = 10000·ln(Close_t/Close_{t-1}) bp/일 (S&P 500 가격지수).
cell_t = (월-1)*5 + 요일(월=0..금=4), 60개.
f = max_cell mean(y | cell=c) - mean(y) bp/일. (연속값, 최고 셀의 전체평균 대비 초과)
p = 원형 블록 부트스트랩 null(각 y−전체평균)에서 max 셀 평균 ≥ f 인 비율.
사용: python driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수·날짜만 출력하고 f 점값은 내지 않는다.
"""
import csv, datetime as dt, json, sys
from pathlib import Path
import numpy as np

D = Path(__file__).parent
ROOT = D.resolve().parents[3]
SP = ROOT / "data/raw/sp500_yahoo_1d_20261022.csv"
START, END = "1928-01-03", "2026-10-22"
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED = 618001
DELTA = 15.00  # 검정력 확인 뒤 잠금


def load():
    dates, closes = [], []
    with open(SP) as f:
        for r in csv.DictReader(f):
            dates.append(r["Date"]); closes.append(float(r["Close"]))
    dates = np.array(dates); c = np.array(closes, float)
    y = np.full(len(c), np.nan); y[1:] = 10000.0 * np.log(c[1:] / c[:-1])
    keep = (dates >= START) & (dates <= END) & ~np.isnan(y)
    dates, y = dates[keep], y[keep]; c = c[keep]
    mon = np.array([int(d[5:7]) for d in dates])
    wd = np.array([dt.date(int(d[:4]), int(d[5:7]), int(d[8:10])).weekday() for d in dates])
    cell = (mon - 1) * 5 + wd
    return dates, y, cell, c


def cell_means(y, cell):
    return np.array([y[cell == k].mean() for k in range(60)])


def stat(y, cell):
    cm = cell_means(y, cell)
    return float(cm.max() - y.mean()), int(cm.argmax())


def boot_stat(y, cell, block, b, seed):
    rng = np.random.default_rng(seed)
    n = len(y); nb = int(np.ceil(n / block))
    yc = y - y.mean()
    out = np.empty(b)
    for k in range(b):
        starts = rng.integers(0, n - block + 1, size=nb)
        sel = (starts[:, None] + np.arange(block)[None, :]).ravel()[:n]
        out[k] = cell_means(yc[sel], cell[sel]).max()
    return out


def buy_hold(dates, close, d0, d1):
    m = (dates >= d0) & (dates <= d1); a_d, a_c = dates[m], close[m]
    if len(a_c) < 2: return None
    p0, p1 = a_c[0], a_c[-1]
    yrs = (np.datetime64(a_d[-1]) - np.datetime64(a_d[0])).astype(int) / 365.25
    peak, mdd = p0, 0.0
    for v in a_c:
        peak = max(peak, v); mdd = min(mdd, v / peak - 1.0)
    return {"multiple": round(float(p1 / p0), 4),
            "cagr_pct": round(float(100.0 * ((p1 / p0) ** (1.0 / yrs) - 1.0)), 4),
            "mdd_pct": round(float(100.0 * mdd), 4),
            "window": [str(a_d[0]), str(a_d[-1])]}


def main(mode):
    dates, y, cell, close = load(); n = len(y)
    if mode == "power":
        bs = boot_stat(y, cell, BLOCK, 400, SEED)
        se = float(bs.std(ddof=1))
        cnt = np.array([(cell == k).sum() for k in range(60)])
        print(json.dumps({"rows": n, "first": str(dates[0]), "last": str(dates[-1]),
                          "window_end": str(dates[-1]), "y_sd": round(float(y.std()), 4),
                          "cell_n_min": int(cnt.min()), "cell_n_max": int(cnt.max()),
                          "se_400": round(se, 4), "mde": round(K_MDE * se, 4)}, indent=1))
        return
    f, best = stat(y, cell)
    if mode == "main":
        bs = boot_stat(y, cell, BLOCK, B, SEED)
        se = float(bs.std(ddof=1)); mde = K_MDE * se
        p = float(np.mean(bs >= f))
        ci = [float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))]
        mid = n // 2
        cm_all = cell_means(y, cell); ov = y.mean()
        m_abs, w_abs = best // 5 + 1, best % 5
        m_mask = ((cell // 5) + 1 == m_abs) & (cell % 5 == w_abs)
        h1 = float(y[:mid][m_mask[:mid]].mean() - y[:mid].mean())
        h2 = float(y[mid:][m_mask[mid:]].mean() - y[mid:].mean())
        top = np.argsort(cm_all)[::-1][:5]
        out = {"experiment": "e618_cd3_calendar_60rules", "rows": n,
               "window": [str(dates[0]), str(dates[-1])], "window_end": str(dates[-1]),
               "f": round(f, 4), "se": round(se, 4), "mde": round(mde, 4),
               "delta": DELTA, "p": p, "ci": [round(c, 4) for c in ci],
               "best_cell": {"month": int(m_abs), "weekday": int(w_abs), "n": int(m_mask.sum()),
                             "mean_bp": round(float(y[m_mask].mean()), 4),
                             "excess_bp": round(f, 4)},
               "top5": [{"month": int(k // 5 + 1), "weekday": int(k % 5),
                         "mean_bp": round(float(cm_all[k]), 4)} for k in top],
               "half_split": str(dates[mid]), "half1": round(h1, 4), "half2": round(h2, 4),
               "y_min": round(float(y.min()), 4), "y_max": round(float(y.max()), 4),
               "bh": buy_hold(dates, close, START, END)}
        print(json.dumps(out, indent=1, ensure_ascii=False)); return
    if mode == "sens":
        out = {}
        for blk in (21, 63, 126, 252):
            bs = boot_stat(y, cell, blk, 1000, SEED)
            out[f"block{blk}"] = {"se": round(float(bs.std(ddof=1)), 4),
                                  "p": round(float(np.mean(bs >= f)), 4)}
        for sd in (618002, 618003):
            bs = boot_stat(y, cell, BLOCK, 1000, sd)
            out[f"seed{sd}"] = {"se": round(float(bs.std(ddof=1)), 4),
                                "p": round(float(np.mean(bs >= f)), 4)}
        for name, a, b in (("1928_1959", "1928-01-01", "1959-12-31"),
                           ("1960_1989", "1960-01-01", "1989-12-31"),
                           ("1990_2009", "1990-01-01", "2009-12-31"),
                           ("2010_2026", "2010-01-01", "2026-12-31")):
            m = (dates >= a) & (dates <= b)
            fs, ks = stat(y[m], cell[m])
            out[name] = {"n": int(m.sum()), "f": round(fs, 4), "best_cell": int(ks)}
        cr = ((dates >= "2008-09-01") & (dates <= "2009-06-30")) | \
             ((dates >= "2020-02-01") & (dates <= "2020-06-30"))
        fs, _ = stat(y[~cr], cell[~cr])
        out["ex_crisis_f"] = round(fs, 4); out["ex_crisis_n"] = int((~cr).sum())
        print(json.dumps(out, indent=1, ensure_ascii=False)); return
    if mode == "selftest":
        ok = []
        f2, _ = stat(y, cell); ok.append(abs(f2 - f) < 1e-12)
        ok.append(len(y) == len(dates) and len(np.unique(dates)) == len(dates))
        ok.append(str(dates[0]) == START and str(dates[-1]) == END)
        ok.append(bool(np.isfinite(y).all()))
        fshift, _ = stat(y + 1000.0, cell); ok.append(abs(fshift - f) < 1e-9)
        rng = np.random.default_rng(7)
        ty = rng.normal(0, 40, size=6000); tc = np.arange(6000) % 60
        ty[tc == 0] += 50.0
        ft, kt = stat(ty, tc); ok.append(abs(ft - 50.0) < 25.0 and kt == 0)
        print(json.dumps({"selftest_ok": [bool(x) for x in ok], "all_ok": bool(all(ok)),
                          "rows": n, "first": str(dates[0]), "last": str(dates[-1]),
                          "toy_f": round(ft, 4)}, indent=1)); return


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
