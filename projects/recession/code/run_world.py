import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import decade as D

def country(cc):
    px = W.px_monthly(os.path.join(W.BUNDLE, cc + ".csv"))
    return W.with_returns(W.series(px))

def pair(ser, span):
    f = D.signal(ser["price"], span)
    w = D.weights(f, mode="MA")
    idx = np.arange(span, len(ser["price"]))
    return ser, w, idx

def panel_report(codes, span, vid, seed, start=None):
    sers, pairs = [], []
    for cc in codes:
        s = country(cc)
        _, w, _ = pair(s, span)
        sers.append(s); pairs.append((s["month"], w))
    ps = W.panel_series(sers)
    m, w = W.panel_weights(pairs)
    idx = np.arange(max(span, 0), len(ps["price"]))
    if start is not None:
        idx = idx[ps["month"][idx] >= start]
    r = W.evaluate(ps, w, idx, seed); r["id"] = vid
    r["note"] = "panel " + "+".join(codes)
    return r

rows = []
# r083: 11개국 개별 부호 일치
per = []
for cc in W.MONTHLY:
    s = country(cc); _, w, idx = pair(s, 10)
    d = W.evaluate(s, w, idx, 341300)
    per.append({"country": cc, "start": d["start"], "end": d["end"], "n": d["n"],
                "dsr": d["dsr"], "p": d["p"], "sr": d["sr"], "sr_b0": d["sr_b0"],
                "sr_cdd": d["sr_cdd"], "half1": d["half1"], "half2": d["half2"]})
k = sum(1 for x in per if x["dsr"] > 0)
from math import comb
pbinom = sum(comb(len(per), i) for i in range(k, len(per) + 1)) / 2 ** len(per)
rows.append({"id": 83, "k": k, "n_country": len(per), "p_binom": pbinom, "per": per,
             "verdict": "정보 있음" if (pbinom < .05 and np.mean([x["dsr"] for x in per]) > 0) else "정보 없음"})
print("r083", k, "/", len(per), "binom p %.4f" % pbinom)

rows.append(dict(panel_report(W.MONTHLY, 10, 84, 341301), verdict=None))
rows.append(dict(panel_report(W.LONG, 10, 85, 341302), verdict=None))
rows.append(dict(panel_report(W.SHORT, 10, 86, 341303), verdict=None))
rows.append(dict(panel_report(W.MONTHLY, 6, 87, 341304), verdict=None))
for r in rows[1:]:
    ok = r["dsr"] > 0 and r["p"] < .05
    ok2 = ok and r["half1"] > 0 and r["half2"] > 0
    ok3 = ok2 and r["sr"] > r["sr_cdd"]
    r["verdict"] = "정보 있음" if ok3 else ("미확정" if ok else "정보 없음")
    print("r%d %s %.4f %.4f" % (r["id"], r["verdict"], r["dsr"], r["p"]))
def clean(o):
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items() if not k.startswith("_")}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, np.ndarray):
        return clean(o.tolist())
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    return o

json.dump(clean({"rows": rows}), open("log/recession-bot/world_partC.json", "w"), ensure_ascii=False, indent=1)
