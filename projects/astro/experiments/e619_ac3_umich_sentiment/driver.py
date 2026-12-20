"""e619 — Ac3 뉴스·센티먼트: UMCSENT(미시간 소비자심리) 12개월 변화가 다음 달 S&P 500 수익을 양의 방향으로 예측하는가.

x_t = 표본 내 z-score(100·ln(UMCSENT_t/UMCSENT_{t-12}))
y_t = 10000·ln(월말종가_{t+1}/월말종가_t) bp/월 (S&P 500 가격지수)
f = OLS slope(y on x) bp/월 per 1 SD. 양수 = 심리 개선 뒤 다음 달 수익 높음(가설 방향).
사용: python3 driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수·날짜만 출력하고 f 점값은 내지 않는다.
"""
import csv, json, sys
from pathlib import Path
import numpy as np

D = Path(__file__).parent
ROOT = D.resolve().parents[3]
SP = ROOT / "data/raw/sp500_yahoo_1d_20261022.csv"
UM = ROOT / "data/raw/umcsent_fred_m_20261220.csv"
START, END = "1979-01-31", "2026-08-31"
K_MDE, BLOCK, B = 2.8, 24, 2000
SEED = 619001
DELTA = 80.00  # bp/month per 1 SD (검정력 확인 뒤 잠금)


def load():
    # 월말 S&P 500 종가 (파일 마지막 완전 월 2026-09-30까지; 2026-10-22는 부분 월 제외)
    close_m = {}
    with open(SP) as f:
        for r in csv.DictReader(f):
            d = r["Date"]
            if d <= "2026-09-30":
                close_m[d[:7]] = float(r["Close"])
    months = sorted(close_m)
    # UMCSENT 월별
    um = {}
    with open(UM) as f:
        for r in csv.DictReader(f):
            if r["UMCSENT"] != ".":
                um[r["observation_date"][:7]] = float(r["UMCSENT"])
    # t월 UMCSENT와 t−12월 UMCSENT, t월 말 종가와 t+1월 말 종가
    dates, xr, y = [], [], []
    for i in range(12, len(months) - 1):
        m = months[i]
        m12 = months[i - 12]
        if m not in um or m12 not in um:
            continue
        if m < "1979-01":
            continue
        dates.append(m + "-28")
        xr.append(100.0 * np.log(um[m] / um[m12]))
        y.append(10000.0 * np.log(close_m[months[i + 1]] / close_m[months[i]]))
    xr = np.array(xr, float); y = np.array(y, float)
    x = (xr - xr.mean()) / xr.std(ddof=0)
    dates = np.array(dates)
    # 실제 각 월의 마지막 거래일 날짜로 교체(표시용)
    lastday = {}
    with open(SP) as f:
        for r in csv.DictReader(f):
            d = r["Date"]
            if d <= "2026-09-30":
                lastday[d[:7]] = d
    for k, m in enumerate(months):
        pass
    # dates의 m은 months[i]와 일치하므로 마지막 거래일로 복원
    idx = [months.index(d[:7]) for d in dates]
    dates = np.array([lastday[months[i]] for i in idx])
    # 월말 종가 배열(시점 t의 종가; y는 t→t+1)
    close_t = np.array([close_m[months[i]] for i in idx], float)
    close_next = np.array([close_m[months[i + 1]] for i in idx], float)
    close_win = np.array([close_m[m] for m in months], float)
    close_dates = np.array([lastday[m] for m in months])
    return dates, y, x, xr, close_t, close_next, close_win, close_dates


def slope(y, x):
    xd = x - x.mean()
    return float((xd * (y - y.mean())).sum() / (xd * xd).sum())


def boot_f(y, x, block, b, seed):
    rng = np.random.default_rng(seed)
    n = len(y); nb = int(np.ceil(n / block))
    out = np.empty(b)
    for k in range(b):
        starts = rng.integers(0, n - block + 1, size=nb)
        sel = (starts[:, None] + np.arange(block)[None, :]).ravel()[:n]
        out[k] = slope(y[sel], x[sel])
    return out


def buy_hold(dates, close, d0, d1):
    m = (dates >= d0) & (dates <= d1)
    a_d, a_c = dates[m], close[m]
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
    dates, y, x, xr, close_t, close_next, close_win, close_dates = load()
    n = len(y)
    f = slope(y, x)
    if mode == "power":
        bs = boot_f(y, x, BLOCK, 400, SEED)
        se = float(bs.std(ddof=1))
        print(json.dumps({"rows": n, "first": str(dates[0]), "last": str(dates[-1]),
                          "window_end": str(dates[-1]),
                          "x_sd": round(float(x.std()), 4), "xr_sd": round(float(xr.std()), 4),
                          "y_sd": round(float(y.std()), 4),
                          "se_400": round(se, 4), "mde": round(K_MDE * se, 4)}, indent=1))
        return
    if mode == "main":
        bs = boot_f(y, x, BLOCK, B, SEED)
        se = float(bs.std(ddof=1)); mde = K_MDE * se
        p = float(np.mean(np.abs(bs - f) >= abs(f)))
        ci = [float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))]
        mid_i = n // 2
        h1 = slope(y[:mid_i], x[:mid_i]); h2 = slope(y[mid_i:], x[mid_i:])
        q = np.quantile(x, [0.2, 0.8])
        out = {"experiment": "e619_ac3_umich_sentiment", "cell": "Ac3 뉴스·센티먼트",
               "rows": n, "window": [str(dates[0]), str(dates[-1])],
               "window_end": str(dates[-1]),
               "f": round(f, 4), "se": round(se, 4), "mde": round(mde, 4),
               "delta": DELTA, "p": p, "ci": [round(c, 4) for c in ci],
               "half_split": str(dates[mid_i]), "half1": round(h1, 4), "half2": round(h2, 4),
               "y_min": round(float(y.min()), 4), "y_max": round(float(y.max()), 4),
               "top20_y": round(float(y[x >= q[1]].mean()), 4),
               "bottom20_y": round(float(y[x <= q[0]].mean()), 4),
               "top20_n": int((x >= q[1]).sum()), "bottom20_n": int((x <= q[0]).sum()),
               "bh": buy_hold(close_dates, close_win, START, END)}
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if mode == "sens":
        out = {}
        for blk in (6, 12, 24, 36):
            bs = boot_f(y, x, blk, 1000, SEED)
            out[f"block{blk}"] = {"se": round(float(bs.std(ddof=1)), 4),
                                  "p": round(float(np.mean(np.abs(bs - f) >= abs(f))), 4)}
        for sd in (619002, 619003):
            bs = boot_f(y, x, BLOCK, 1000, sd)
            out[f"seed{sd}"] = {"se": round(float(bs.std(ddof=1)), 4),
                                "p": round(float(np.mean(np.abs(bs - f) >= abs(f))), 4)}
        r = np.argsort(np.argsort(x)).astype(float)
        out["rank_f"] = round(slope(y, r), 4)
        for name, a, b in (("1979_1989", "1979-01-01", "1989-12-31"),
                           ("1990_2009", "1990-01-01", "2009-12-31"),
                           ("2010_2026", "2010-01-01", "2026-12-31")):
            m = (dates >= a) & (dates <= b)
            out[name] = {"n": int(m.sum()), "f": round(slope(y[m], x[m]), 4)}
        cr = ((dates >= "2008-09-01") & (dates <= "2009-06-30")) | \
             ((dates >= "2020-02-01") & (dates <= "2020-06-30"))
        out["ex_crisis_f"] = round(slope(y[~cr], x[~cr]), 4)
        out["ex_crisis_n"] = int((~cr).sum())
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if mode == "selftest":
        ok = []
        direct = float(np.polyfit(x, y, 1)[0])
        ok.append(abs(direct - f) < 1e-9)
        ok.append(len(y) == len(dates) and len(np.unique(dates)) == len(dates))
        ok.append(str(dates[0]) == START and str(dates[-1]) == END)
        ok.append(np.isfinite(y).all() and np.isfinite(x).all())
        ok.append(abs((slope(y + 0.5 * x, x) - f) - 0.5) < 1e-9)
        ok.append(abs(x.mean()) < 1e-12 and abs(x.std() - 1.0) < 1e-9)
        # y가 월말 종가 로그수익과 일치
        chk = np.max(np.abs(y - 10000.0 * np.log(close_next / close_t)))
        ok.append(chk < 1e-6)
        print(json.dumps({"selftest_ok": [bool(q) for q in ok], "all_ok": bool(all(ok)),
                          "rows": n, "first": str(dates[0]), "last": str(dates[-1]),
                          "y_match_max_diff": float(chk)}, indent=1))
        return


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
