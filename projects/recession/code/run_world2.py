import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import decade as D

def clean(o):
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items() if not k.startswith("_")}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, np.ndarray):
        return clean(o.tolist())
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.integer):
        return int(o)
    return o

rows = []
# r088 S&P500 총수익
adj = W.px_monthly(os.path.join(W.RAW, "sp500_tr_yahoo_1d.csv"))
us = D.load_us()
rf = {int(m): c for m, c in zip(us["month"], us["cash"])}
ms = sorted(m for m in adj if m in rf and m - 1 in adj)
ser = {"month": np.array(ms), "price": np.array([adj[m] for m in ms])}
tr = np.zeros(len(ms)); tr[0] = 100.0 * (adj[ms[0]] / adj[ms[0] - 1] - 1.0)
tr[1:] = 100.0 * (np.array([adj[m] for m in ms[1:]]) / np.array([adj[m] for m in ms[:-1]]) - 1.0)
cash = np.array([rf[m] for m in ms])
ser["cash"] = cash
ser["x"] = tr - cash
f = D.signal(ser["price"], 10); w = D.weights(f, mode="MA")
idx = np.arange(10, len(ms))
r = W.evaluate(ser, w, idx, 341308); r["id"] = 88; r["note"] = "S&P500 TR (배당 포함)"
rows.append(r)

# r089 1950-01 이후
ser2 = dict(us)
f = D.signal(ser2["price"], 10); w = D.weights(f, mode="MA")
idx = np.arange(10, len(ser2["month"]))
idx = idx[ser2["month"][idx] >= W.mk("1950-01-01")]
r = W.evaluate(ser2, w, idx, 341309); r["id"] = 89; r["note"] = "1950-01 이후"
rows.append(r)

# r090 일별 5거래일 확인
day = {}
with open(os.path.join(W.BUNDLE, "gspc.csv"), encoding="utf-8") as fh:
    next(fh)
    for line in fh:
        c = line.split(",")
        if len(c) >= 5:
            try:
                day[W.mk(c[0])] = day.get(W.mk(c[0]), 0)
                day[(c[0],)] = 0
                day[(c[0],)] = float(c[4])
            except ValueError:
                continue
days = sorted(d for d in day if isinstance(d, tuple))
fd = []
for i, d in enumerate(days):
    if i < 209:
        fd.append(np.nan); continue
    ma = np.mean([day[d2] for d2 in days[i - 209:i + 1]])
    fd.append(100.0 * np.log(day[d] / ma))
state, last, w = 1, 1, []
cur = None
for i, d in enumerate(days):
    m = W.mk(d[0])
    if m != cur and cur is not None:
        w.append((cur, state))
        cur = m
    if cur is None:
        cur = m
    x = fd[i]
    if np.isnan(x):
        continue
    if state == 1 and i >= 4 and all((not np.isnan(fd[j])) and fd[j] < 0 for j in range(i - 4, i + 1)):
        state = 0
    elif state == 0 and x >= 0:
        state = 1
w.append((cur, state))
wm = {}
for i in range(len(w)):
    wm[w[i][0] + 1] = float(w[i][1])
ser3 = dict(us)
wv = np.ones(len(ser3["month"]))
for i, m in enumerate(ser3["month"]):
    wv[i] = wm.get(int(m), wv[i - 1] if i else 1.0)
idx = np.arange(10, len(ser3["month"])); idx = idx[ser3["month"][idx] >= W.mk("1928-12-01")]
r = W.evaluate(ser3, wv, idx, 341310); r["id"] = 90; r["note"] = "일별 5거래일 확인"
rows.append(r)

# r091 현금 0%
ser4 = {"month": us["month"], "price": us["price"],
        "x": us["x"] + us["cash"], "cash": np.zeros(len(us["month"]))}
f = D.signal(ser4["price"], 10); w = D.weights(f, mode="MA")
idx = np.arange(10, len(ser4["month"]))
r = W.evaluate(ser4, w, idx, 341311); r["id"] = 91; r["note"] = "현금 금리 0"
rows.append(r)

# r092 섹터 9개 패널(총수익 adjclose)
sers, pairs = [], []
for t in W.SECTORS:
    px = W.px_monthly(os.path.join(W.SECT, t + ".csv"))
    s = W.with_returns(W.series(px))
    f = D.signal(s["price"], 10); ww = D.weights(f, mode="MA")
    sers.append(s); pairs.append((s["month"], ww))
ps = W.panel_series(sers)
m, wv2 = W.panel_weights(pairs)
idx = np.arange(10, len(ps["price"]))
r = W.evaluate(ps, wv2, idx, 341312); r["id"] = 92; r["note"] = "섹터 9개 패널"
rows.append(r)

for r in rows:
    ok = r["dsr"] > 0 and r["p"] < .05
    ok2 = ok and r["half1"] > 0 and r["half2"] > 0
    ok3 = ok2 and r["sr"] > r["sr_cdd"]
    r["verdict"] = "정보 있음" if ok3 else ("미확정" if ok else "정보 없음")
    print("r%d %s dsr %.4f p %.4f half %+.4f/%+.4f sr %.3f cdd %.3f %s~%s n%d" % (
        r["id"], r["verdict"], r["dsr"], r["p"], r["half1"], r["half2"], r["sr"], r["sr_cdd"], r["start"], r["end"], r["n"]))
json.dump(clean({"rows": rows}), open("log/recession-bot/world_partD.json", "w"), ensure_ascii=False, indent=1)
