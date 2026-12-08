import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pred as Q
import projx as P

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

rows = Q.build()
print("rows", len(rows), Q.ym(rows[0]["t"]), Q.ym(rows[-1]["t"]), "base rate %.3f" % np.mean([r["y"] for r in rows]))
# 시장 자료: F-F 요인 (미국)
us = None
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import importlib.util
spec = importlib.util.spec_from_file_location("dec", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "experiments", "r016", "decade.py"))
dec = importlib.util.module_from_spec(spec); spec.loader.exec_module(dec)
us = dec.load_us()
mon = us["month"]; x = us["x"]; cash = us["cash"]
idx = {int(m): i for i, m in enumerate(mon)}

CFG = [(103, ["ts"]), (104, ["ts", "ipyoy"]), (105, ["ts", "ipyoy", "dunemp3"]),
       (106, ["ts", "ipyoy", "dunemp3", "baa10y"]), (107, ["ts", "ipyoy", "dunemp3", "baa10y", "cpiyoy"])]
out, series = [], {}
for vid, feats in CFG:
    ps = Q.predict(rows, feats)
    ts = sorted(ps)
    ts = [t for t in ts if t in idx and t + 1 in idx]
    r, mons = [], []
    prev_w = 1.0
    for t in ts:
        i = idx[t + 1]
        w = float(np.clip(1.0 - 1.6 * ps[t], 0.1, 1.0))
        r.append(w * x[i] + (1.0 - w) * cash[i] - 0.1 * abs(w - prev_w))
        prev_w = w
        mons.append(int(mon[i]))
    r = np.array(r)
    ev = P.evaluate_raw(r, x[[idx[t + 1] for t in ts]], cash[[idx[t + 1] for t in ts]], mons, seed=344000 + (vid - 103))
    ok = ev["dsr"] > 0 and ev["p"] < .05
    ok2 = ok and ev["half1"] > 0 and ev["half2"] > 0
    ok3 = ok2 and ev["sr"] > ev["sr_cdd"]
    ev["verdict"] = "정보 있음" if ok3 else ("미확정" if ok else "정보 없음")
    ev.update(id=vid, feats=feats, mean_p=float(np.mean([ps[t] for t in ts])), w_mean=float(np.mean([np.clip(1 - 1.6 * ps[t], .1, 1) for t in ts])))
    out.append(ev); series[vid] = r
    print("r%d %s dsr %+.4f p %.4f half %+.3f/%+.3f sr %.3f b0 %.3f cdd %.3f mdd %.1f expo %.2f n %d" % (
      vid, ev["verdict"], ev["dsr"], ev["p"], ev["half1"], ev["half2"], ev["sr"], ev["sr_b0"], ev["sr_cdd"], ev["mdd"], ev["w_mean"], ev["n"]))
from itertools import combinations
cs = [float(np.corrcoef(series[a], series[b])[0, 1]) for a, b in combinations(sorted(series), 2)]
m = len(cs); rbar = float(np.mean(cs)); e = max(1.0, min(m, m / (1 + (m - 1) * max(0.0, rbar))))
adj = P.holm([o["p"] for o in out])
for o, a in zip(out, adj):
    o["holm"] = float(a)
print("ESS", round(e, 2), "corr", round(rbar, 4))
print({o["id"]: (o["verdict"], round(o["holm"], 4)) for o in out})
json.dump(clean({"rows": out, "ess": e, "mean_corr": rbar}), open("log/recession-bot/pred_r103_r107.json", "w"), ensure_ascii=False, indent=1)
