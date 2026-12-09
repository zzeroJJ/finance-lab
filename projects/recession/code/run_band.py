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

def run(seed, span=10, band=0.0, band_exit=0.0, partial=1.0, cost=0.001, start=None):
    w = M.weights_long(ser, span=span, band=band, band_exit=band_exit, partial=partial)
    r = M.account(ser, w, asset="cash", cost=cost)
    idx = np.arange(len(ser["month"]))
    if start:
        idx = np.array([i for i, m in enumerate(ser["month"]) if Q.ym(int(m)) >= start])
    ev = P.evaluate_raw(r[idx], ser["x"][idx], ser["cash"][idx], ser["month"][idx], seed=seed)
    ev["w_mean"] = float(np.mean(w[idx]))
    ev["trades"] = int(np.sum(np.abs(np.diff(w[idx])) > 1e-9))
    return ev

specs = {
    158: dict(band=0.01),
    159: dict(band=0.02),
    160: dict(band=0.03),
    161: dict(band=0.05),
    162: dict(band=0.02, band_exit=0.02),
    163: dict(span=8, band=0.02),
    164: dict(span=12, band=0.02),
    165: dict(band=0.02, partial=0.5),
    166: dict(band=0.02, start="1972-01"),
    167: dict(band=0.02, cost=0.005),
}
out = {}
for vid, kw in specs.items():
    seed = 381000 if vid == 159 else 381000 + vid
    ev = run(seed, **kw)
    out[vid] = ev
    print("r%d dsr %+.4f p %.4f halves %+.4f/%+.4f sr %.4f cdd %.4f w %.2f trades %d" % (
        vid, ev["dsr"], ev["p"], ev["half1"], ev["half2"], ev["sr"], ev["sr_cdd"], ev["w_mean"], ev["trades"]))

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
json.dump(clean(out), open("log/recession-bot/ma_band_r158_r167.json", "w"), ensure_ascii=False, indent=1)
print("saved")
