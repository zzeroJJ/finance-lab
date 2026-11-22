"""r025: HOPE 순서 가설의 O 칸 제외 판본 (H -> P -> E).

사전등록 projects/recession/prereg.md ## r025.
시장 수익은 쓰지 않는다. 판정 통계 S 하나.
"""
import json
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
RAW = os.path.join(ROOT, "data", "raw")

WIN_START = "1959-01-01"
WIN_END = "2026-04-01"
PAIR = 36          # 짝짓기 창 +-36개월
DRAWS = 5000
SEED = 250225
SPLIT = "1992-12-01"


def load(fname, col):
    df = pd.read_csv(os.path.join(RAW, fname), parse_dates=["observation_date"])
    return df.set_index("observation_date")[col].astype(float).sort_index()


def y_monthly(s):
    """100*(x/MA12 - 1). 첫 11개월은 NaN."""
    ma = s.rolling(12, min_periods=12).mean()
    return 100.0 * (s / ma - 1.0)


def y_quarterly(s):
    ma = s.rolling(4, min_periods=4).mean()
    return 100.0 * (s / ma - 1.0)


def peaks_monthly(y, min_run=6):
    """min_run개월 이상 연속 양수 뒤 처음 0 이하로 내려간 달의 직전 달."""
    out = []
    run = 0
    prev = None
    for t, v in y.items():
        if np.isnan(v):
            run = 0
            prev = None
            continue
        if v > 0:
            run += 1
        else:
            if run >= min_run and prev is not None:
                out.append(prev)
            run = 0
        prev = t
    return out


def peaks_quarterly(y, min_run=2):
    out = []
    run = 0
    prev = None
    for t, v in y.items():
        if np.isnan(v):
            run = 0
            prev = None
            continue
        if v > 0:
            run += 1
        else:
            if run >= min_run and prev is not None:
                out.append(prev)
            run = 0
        prev = t
    return out


def to_month(ts):
    return ts.year * 12 + ts.month - 1


def nearest(peaks_m, target, window=PAIR):
    best = None
    for m in peaks_m:
        d = m - target
        if abs(d) <= window and (best is None or abs(d) < abs(best - target)):
            best = m
    return best


def score(h_pk, p_pk, e_pk, h_use=None):
    hs = h_pk if h_use is None else h_use
    hp, pe = [], []
    for h in hs:
        p = nearest(p_pk, h)
        e = nearest(e_pk, h)
        if p is None or e is None:
            continue
        hp.append(1.0 if h < p else 0.0)
        pe.append(1.0 if p < e else 0.0)
    if not hp:
        return None, 0, 0, 0
    return (np.mean(hp) + np.mean(pe)) / 2.0, len(hp), float(np.mean(hp)), float(np.mean(pe))


def main():
    houst = load("houst_fred_m.csv", "HOUST")
    profit = load("cprofit_fred_q.csv", "CPROFIT")
    unrate = load("unrate_fred.csv", "UNRATE")

    houst = houst[(houst.index >= WIN_START) & (houst.index <= WIN_END)]
    unrate = unrate[(unrate.index >= WIN_START) & (unrate.index <= WIN_END)]
    profit = profit[(profit.index >= WIN_START) & (profit.index <= WIN_END)]

    yh = y_monthly(houst)
    ye = -y_monthly(unrate)          # 실업률 상승 = 고용 악화
    yp = y_quarterly(profit)

    h_pk = [to_month(t) for t in peaks_monthly(yh)]
    e_pk = [to_month(t) for t in peaks_monthly(ye)]
    p_pk = [to_month(t) for t in peaks_quarterly(yp)]

    s, n, s1, s2 = score(h_pk, p_pk, e_pk)

    rng = np.random.default_rng(SEED)
    null = []
    for _ in range(DRAWS):
        dp = rng.integers(-PAIR, PAIR + 1, size=len(p_pk))
        de = rng.integers(-PAIR, PAIR + 1, size=len(e_pk))
        ps = [m + int(d) for m, d in zip(p_pk, dp)]
        es = [m + int(d) for m, d in zip(e_pk, de)]
        sn, _, _, _ = score(h_pk, ps, es)
        if sn is not None:
            null.append(sn)
    null = np.array(null)
    p_val = float((null >= s).mean()) if len(null) else None

    cut = to_month(pd.Timestamp(SPLIT))
    first = [m for m in h_pk if m < cut]
    second = [m for m in h_pk if m >= cut]
    s_a, n_a, _, _ = score(h_pk, p_pk, e_pk, h_use=first)
    s_b, n_b, _, _ = score(h_pk, p_pk, e_pk, h_use=second)

    # 사건별 표
    rows = []
    for h in h_pk:
        p = nearest(p_pk, h)
        e = nearest(e_pk, h)
        if p is None or e is None:
            rows.append({"h": h, "h_ym": None, "p": p, "p_ym": None, "e": e, "e_ym": None,
                         "h_lt_p": None, "p_lt_e": None})
            continue
        rows.append({
            "h": h,
            "h_ym": f"{h // 12}-{h % 12 + 1:02d}",
            "p": p,
            "p_ym": f"{p // 12}-{p % 12 + 1:02d}",
            "e": e,
            "e_ym": f"{e // 12}-{e % 12 + 1:02d}",
            "h_lt_p": bool(h < p),
            "p_lt_e": bool(p < e),
            "lag_hp": p - h,
            "lag_pe": e - p,
        })

    out = {
        "experiment": "r025",
        "window": "1959-01~2026-04",
        "n_h_peaks": len(h_pk),
        "n_paired": n,
        "n_p_peaks": len(p_pk),
        "n_e_peaks": len(e_pk),
        "S": round(float(s), 4),
        "share_h_lt_p": s1,
        "share_p_lt_e": s2,
        "null_mean": round(float(null.mean()), 4),
        "null_q95": round(float(np.quantile(null, 0.95)), 4),
        "null_q99": round(float(np.quantile(null, 0.99)), 4),
        "p_move": p_val,
        "half_pre": {"n": n_a, "S": None if s_a is None else round(float(s_a), 4)},
        "half_post": {"n": n_b, "S": None if s_b is None else round(float(s_b), 4)},
        "peaks": {"h": [f"{m // 12}-{m % 12 + 1:02d}" for m in h_pk],
                  "p": [f"{m // 12}-{m % 12 + 1:02d}" for m in p_pk],
                  "e": [f"{m // 12}-{m % 12 + 1:02d}" for m in e_pk]},
        "events": rows,
    }
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(json.dumps({k: v for k, v in out.items() if k != "events"}, ensure_ascii=False, indent=2))
    print("H peaks:", out["peaks"]["h"])
    print("P peaks:", out["peaks"]["p"])
    print("E peaks:", out["peaks"]["e"])


if __name__ == "__main__":
    main()
