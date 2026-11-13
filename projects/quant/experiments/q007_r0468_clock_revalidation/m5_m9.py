"""q007 강건성 M5~M9 + 바이앤홀드 M7. run.py 뒤에 돌린다."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import sys

REPO = Path(__file__).resolve().parents[4]
Q6D = REPO / "projects/quant/experiments/q006_candidate_reverification"
Q7D = REPO / "projects/quant/experiments/q007_r0468_clock_revalidation"
sys.path.insert(0, str(Q6D))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


q7 = load("q7run2", Q7D / "run.py")
A = sys.modules["analyze"]
Q6RUN = load("q6run2", Q6D / "run.py")
KS = A.KS
HOLD = q7.HOLD
bad_orig = {(0, 2), (2, 2)}
out = {}

# 캐시: k별 책·상태
cache = {}
for k in KS:
    books = Q6RUN.monthly_books(k)
    states = [q7.state_at(pd.Timestamp(d)) for d in pd.DatetimeIndex(books["C0"].index)]
    cache[k] = (books, states)


def series(tag, cost_bps=5.0, drop_none=False, bad=bad_orig):
    per = []
    for k in KS:
        books, states = cache[k]
        w = books["C0"].copy()
        mask = []
        for i, st in enumerate(states):
            hit = (st in bad) and not (drop_none and st is None)
            if hit:
                s = float(w["SPX"].iloc[i])
                w.iloc[i, w.columns.get_loc("SPX")] = s * 0.5
                w.iloc[i, w.columns.get_loc("B10")] += s * 0.5
            mask.append(hit)
        old = A.COST_BPS
        A.COST_BPS = cost_bps
        sim = A.simulate(Q6RUN.ASSETS[["SPX", "B10"]], w, fin_mode="tb")
        A.COST_BPS = old
        per.append(sim["r"])
    return pd.concat(per, axis=1).mean(axis=1), mask


c0 = series("c0", bad=set())[0]
cut5 = series("cut")[0]
out["M5_cost"] = {}
for bp in (5.0, 10.0, 20.0):
    s = series("cut", cost_bps=bp)[0]
    m = q7.metrics(s, *HOLD)
    out["M5_cost"][str(int(bp))] = {"cagr": m["cagr"], "mdd": m["mdd"], "sharpe": m["sharpe"]}

# M8: CPI 미발표(None) 달 제외 — 그 달은 이미 C0 그대로라 수치 동일해야 한다
books0, states0 = cache[0]
out["M8_none_months"] = [str(pd.Timestamp(d).date()) for d, s in zip(books0["C0"].index, states0) if s is None]

# M9: 발동 월 수·연속 구간
mask = [s_ in bad_orig for s_ in cache[0][1]]
per_k0 = pd.Series(mask, index=pd.DatetimeIndex(books0["C0"].index))
out["M9_fire_months"] = int(per_k0.sum())
out["M9_fire_share_pct"] = round(float(per_k0.mean()) * 100, 1)
runs, prev = 0, False
for v in per_k0.to_numpy():
    if v and not prev:
        runs += 1
    prev = v
out["M9_episodes"] = int(runs)

# M6: 최신 개정 계열(빈티지 무시)로 만든 상태
def latest_levels(d):
    sub = d.sort_values("realtime_start").drop_duplicates("observation_date", keep="last")
    return sub.set_index("observation_date")["value"].sort_index()


LAT = {"ind": latest_levels(q7.INDPRO), "cpi": latest_levels(q7.CPI)}


def state_latest(day):
    day = pd.Timestamp(day)
    res = []
    for key, (lo, hi) in (("ind", (-0.01, 0.01)), ("cpi", (-0.005, 0.005))):
        lv = LAT[key]
        avail = lv[lv.index <= day]
        if avail.empty:
            return None
        latest = avail.index.max()
        now = q7.yoy_at(lv, latest)
        six = q7.yoy_at(lv, latest - pd.DateOffset(months=6))
        if not (np.isfinite(now) and np.isfinite(six)):
            return None
        res.append(q7.axis(now - six, lo, hi))
    return (res[0], res[1])


D0 = pd.DatetimeIndex(cache[0][0]["C0"].index)
st_latest = [state_latest(d) for d in D0]
st_asof = cache[0][1]
both = [(a, b) for a, b in zip(st_asof, st_latest) if a is not None and b is not None]
out["M6_agree_pct"] = round(100.0 * sum(a == b for a, b in both) / len(both), 1)
out["M6_n"] = len(both)
w = cache[0][0]["C0"].copy()
for i, st in enumerate(st_latest):
    if st in bad_orig:
        s = float(w["SPX"].iloc[i])
        w.iloc[i, w.columns.get_loc("SPX")] = s * 0.5
        w.iloc[i, w.columns.get_loc("B10")] += s * 0.5
m6 = q7.metrics(A.simulate(Q6RUN.ASSETS[["SPX", "B10"]], w, fin_mode="tb")["r"], *HOLD)
out["M6_cut50_latest"] = {"cagr": m6["cagr"], "mdd": m6["mdd"]}

# M7 바이앤홀드 (정본 규칙 b1_benchmark)
import csv, os
RAW = str(REPO / "data/raw")
def loadpx(n):
    d = {}
    for r in csv.DictReader(open(os.path.join(RAW, n), encoding="utf-8")):
        try:
            d[r["date"]] = float(r["adjclose"])
        except Exception:
            pass
    return d

spx = loadpx("sp500_tr_yahoo_1d.csv")
ief = loadpx("ief_yahoo_1d.csv")
days = sorted(set(spx) & set(ief))
w_hold = [d for d in days if HOLD[0] <= d <= HOLD[1]]
b0d = [d for d in sorted(spx) if HOLD[0] <= d <= HOLD[1]]


def bh(dd, bond, w0=0.6):
    me = []
    for i in range(1, len(dd)):
        if dd[i][:7] != dd[i - 1][:7]:
            me.append(i - 1)
    reb = set(i for i in me)
    v = 1.0 - 0.0005
    ww = w0
    vals = [v]
    prev = dd[0]
    for t in range(1, len(dd)):
        d = dd[t]
        vs = v * ww * spx[d] / spx[prev]
        vb = v * (1 - ww) * bond[d] / bond[prev]
        v = vs + vb
        ww = vs / v
        if t in reb:
            tr = abs(ww - w0) + abs((1 - ww) - (1 - w0))
            v *= 1 - 0.0005 * tr
            ww = w0
        vals.append(v)
        prev = d
    yrs = (len(vals) - 1) / 252.0
    cagr = (vals[-1] ** (1 / yrs) - 1) * 100
    pk, mdd = vals[0], 0.0
    for x in vals:
        pk = max(pk, x)
        mdd = min(mdd, x / pk - 1)
    return round(cagr, 2), round(mdd * 100, 2), dd[0], dd[-1]


out["M7_B0_hold"] = bh(b0d, {d: 1.0 for d in b0d}, w0=1.0)[:2] + (b0d[0], b0d[-1])
out["M7_B1_ief_window"] = bh(w_hold, ief) if len(w_hold) > 300 else None

q7res = json.loads((Q7D / "result.json").read_text())
q7res["m5_m9"] = out
(Q7D / "result.json").write_text(json.dumps(q7res, ensure_ascii=False, indent=2))
print(json.dumps(out, ensure_ascii=False, indent=2))
