import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import projx as P
import ma_robust as M
import pred as Q

def clean(o):
    if isinstance(o, dict): return {str(k): clean(v) for k, v in o.items() if not str(k).startswith("_")}
    if isinstance(o, (list, tuple, set)): return [clean(v) for v in o]
    if isinstance(o, np.ndarray): return clean(o.tolist())
    if isinstance(o, np.floating): return float(o)
    if isinstance(o, np.integer): return int(o)
    return o

ser = P.us()
print("months", len(ser["month"]), Q.ym(int(ser["month"][0])), Q.ym(int(ser["month"][-1])))

def run(seed, span=10, band=0.0, hold=1, delay=1, partial=1.0, asset="cash", cost=0.001, start=None):
    w = M.weights_long(ser, span=span, band=band, hold=hold, delay=delay, partial=partial)
    r = M.account(ser, w, asset=asset, cost=cost)
    idx = np.arange(len(ser["month"]))
    if start is not None:
        keep = [i for i, m in enumerate(ser["month"]) if Q.ym(int(m)) >= "1972-01"]
        idx = np.array(keep)
    ev = P.evaluate_raw(r[idx], ser["x"][idx], ser["cash"][idx], ser["month"][idx], seed=seed)
    ev["w_mean"] = float(np.mean(w[idx]))
    return ev

specs = {
    148: dict(cost=0.005),
    149: dict(span=8),
    150: dict(span=12),
    151: dict(span=14),
    152: dict(band=0.02),
    153: dict(asset="bond"),
    154: dict(partial=0.5),
    155: dict(hold=2),
    156: dict(delay=2),
    157: dict(start=1),
}
out = {}
base = run(371000)
print("base dsr %+.4f p %.4f halves %+.4f/%+.4f sr %.4f cdd %.4f" % (base["dsr"], base["p"], base["half1"], base["half2"], base["sr"], base["sr_cdd"]))
out["base"] = base
for vid, kw in specs.items():
    ev = run(371000 + vid, **kw)
    out[vid] = ev
    print("r%d dsr %+.4f p %.4f halves %+.4f/%+.4f sr %.4f cdd %.4f w %.2f" % (vid, ev["dsr"], ev["p"], ev["half1"], ev["half2"], ev["sr"], ev["sr_cdd"], ev["w_mean"]))

ps_ = [out[v]["p"] for v in sorted(specs)]
idx = np.argsort(ps_); m = len(ps_); adj = np.empty(m); runv = 0
for rank, k in enumerate(idx):
    runv = max(runv, min(1.0, (m - rank) * ps_[k])); adj[k] = runv
for k, v in enumerate(sorted(specs)):
    ev = out[v]; ev["holm"] = float(adj[k])
    ok = ev["dsr"] > 0 and ev["p"] < .05 and ev["half1"] > 0 and ev["half2"] > 0 and ev["sr"] > ev["sr_cdd"]
    ev["verdict"] = "정보 있음" if ok else ("미확정" if ev["dsr"] > 0 and ev["p"] < .05 else "정보 없음")
    ev["beats_cdd"] = bool(ev["sr"] > ev["sr_cdd"])
    print("r%d %s holm %.4f beats_cdd %s" % (v, ev["verdict"], ev["holm"], ev["beats_cdd"]))
json.dump(clean(out), open("log/recession-bot/ma_r148_r157.json", "w"), ensure_ascii=False, indent=1)
print("saved")
