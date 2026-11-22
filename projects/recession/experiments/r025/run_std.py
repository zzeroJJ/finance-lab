"""r025 (stdlib 판): HOPE 순서 가설의 O 칸 제외 판본 (H -> P -> E).

사전등록 projects/recession/prereg.md ## r025.
numpy/pandas 없이 돌린다(컨테이너 I/O 지연 대응). 계산은 run.py 와 같다.
"""
import csv
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
RAW = os.path.join(ROOT, "data", "raw")

WIN_START = (1959, 1)
WIN_END = (2026, 4)
PAIR = 36
DRAWS = 5000
SEED = 250225
SPLIT_Y = 1992


def load(fname, col):
    out = []
    with open(os.path.join(RAW, fname), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            d = row["observation_date"]
            v = row[col]
            if v in ("", "."):
                continue
            y, m = int(d[:4]), int(d[5:7])
            out.append((y * 12 + m - 1, float(v)))
    out.sort()
    return out


def in_win(m):
    lo = WIN_START[0] * 12 + WIN_START[1] - 1
    hi = WIN_END[0] * 12 + WIN_END[1] - 1
    return lo <= m <= hi


def y_ratio(ser, k):
    """100*(x/MAk - 1). 인덱스는 원 관측 순서 그대로."""
    ys = []
    for i, (m, v) in enumerate(ser):
        if i + 1 < k:
            ys.append((m, None))
            continue
        ma = sum(x[1] for x in ser[i - k + 1:i + 1]) / k
        ys.append((m, 100.0 * (v / ma - 1.0)))
    return ys


def peaks(ys, min_run):
    out = []
    run = 0
    prev = None
    for m, v in ys:
        if v is None:
            run = 0
            prev = None
            continue
        if v > 0:
            run += 1
        else:
            if run >= min_run and prev is not None:
                out.append(prev)
            run = 0
        prev = m
    return out


def nearest(pk, target, window=PAIR):
    best = None
    for m in pk:
        d = abs(m - target)
        if d <= window and (best is None or d < abs(best - target)):
            best = m
    return best


def score(hpk, ppk, epk, huse=None):
    hs = hpk if huse is None else huse
    hp, pe = [], []
    for h in hs:
        p = nearest(ppk, h)
        e = nearest(epk, h)
        if p is None or e is None:
            continue
        hp.append(1.0 if h < p else 0.0)
        pe.append(1.0 if p < e else 0.0)
    if not hp:
        return None, 0, 0.0, 0.0
    a = sum(hp) / len(hp)
    b = sum(pe) / len(pe)
    return (a + b) / 2.0, len(hp), a, b


def ym(m):
    return "%d-%02d" % (m // 12, m % 12 + 1)


def main():
    houst = [(m, v) for m, v in load("houst_fred_m.csv", "HOUST") if in_win(m)]
    unrate = [(m, v) for m, v in load("unrate_fred.csv", "UNRATE") if in_win(m)]
    profit = [(m, v) for m, v in load("cprofit_fred_q.csv", "CPROFIT") if in_win(m)]

    yh = y_ratio(houst, 12)
    ye = [(m, None if v is None else -v) for m, v in y_ratio(unrate, 12)]
    yp = y_ratio(profit, 4)

    hpk = peaks(yh, 6)
    epk = peaks(ye, 6)
    ppk = peaks(yp, 2)

    s, n, s1, s2 = score(hpk, ppk, epk)

    rnd = random.Random(SEED)
    null = []
    for _ in range(DRAWS):
        ps = [m + rnd.randint(-PAIR, PAIR) for m in ppk]
        es = [m + rnd.randint(-PAIR, PAIR) for m in epk]
        sn, _, _, _ = score(hpk, ps, es)
        if sn is not None:
            null.append(sn)
    null.sort()
    p_val = sum(1 for x in null if x >= s) / len(null)
    q95 = null[int(0.95 * (len(null) - 1))]
    q99 = null[int(0.99 * (len(null) - 1))]
    mean_null = sum(null) / len(null)

    cut = SPLIT_Y * 12 + 11
    first = [m for m in hpk if m < cut]
    second = [m for m in hpk if m >= cut]
    sa, na, _, _ = score(hpk, ppk, epk, huse=first)
    sb, nb, _, _ = score(hpk, ppk, epk, huse=second)

    events = []
    for h in hpk:
        p = nearest(ppk, h)
        e = nearest(epk, h)
        events.append({
            "h_ym": ym(h),
            "p_ym": None if p is None else ym(p),
            "e_ym": None if e is None else ym(e),
            "h_lt_p": None if p is None else (h < p),
            "p_lt_e": None if (p is None or e is None) else (p < e),
            "lag_hp": None if p is None else p - h,
            "lag_pe": None if (p is None or e is None) else e - p,
        })

    out = {
        "experiment": "r025",
        "window": "1959-01~2026-04",
        "n_h_peaks": len(hpk),
        "n_paired": n,
        "n_p_peaks": len(ppk),
        "n_e_peaks": len(epk),
        "S": round(s, 4),
        "share_h_lt_p": s1,
        "share_p_lt_e": s2,
        "null_mean": round(mean_null, 4),
        "null_q95": q95,
        "null_q99": q99,
        "p_move": p_val,
        "half_pre": {"n": na, "S": None if sa is None else round(sa, 4)},
        "half_post": {"n": nb, "S": None if sb is None else round(sb, 4)},
        "peaks": {"h": [ym(m) for m in hpk], "p": [ym(m) for m in ppk],
                  "e": [ym(m) for m in epk]},
        "events": events,
    }
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(json.dumps({k: v for k, v in out.items() if k != "events"},
                     ensure_ascii=False, indent=2))
    print("H", out["peaks"]["h"])
    print("P", out["peaks"]["p"])
    print("E", out["peaks"]["e"])


if __name__ == "__main__":
    main()
