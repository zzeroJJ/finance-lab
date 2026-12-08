import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pred3 as S
import pred2 as R

def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items() if not str(k).startswith("_")}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, np.ndarray):
        return clean(o.tolist())
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.integer):
        return int(o)
    return o

rows = S.build_features()
print("rows", len(rows), S.Q.ym(rows[0]["t"]), S.Q.ym(rows[-1]["t"]))
base = S.predict_variant(rows, ["ts"])
preds = {108: base}
for vid, (feats, name) in S.VARIANTS.items():
    preds[vid] = S.predict_variant(rows, feats)
    print(vid, name, "origins", len(preds[vid]))

common = sorted(set(preds[108]).intersection(*[set(p) for p in preds.values()]))
common = [t for t in common if t >= 1979*12]
print("common origins", len(common), S.Q.ym(common[0]), S.Q.ym(common[-1]))
ymap = {r["t"]: r for r in rows}
y = np.array([ymap[t]["y"] for t in common])
pb = np.array([preds[108][t] for t in common])
print("baseline AUC %.4f brier %.4f" % (R.auc(y, pb), R.brier(y, pb)))

out = []
for vid in sorted(preds):
    if vid == 108:
        continue
    p = np.array([preds[vid][t] for t in common])
    a, ab = R.auc(y, p), R.auc(y, pb)
    h = len(common)//2
    pv, md = R.block_p(y, p, pb, block=60, reps=2000, seed=11 + vid)
    out.append(dict(id=vid, name=S.VARIANTS[vid][1], feats=S.VARIANTS[vid][0],
                    auc=a, auc_base=ab, dauc=a-ab, p=pv, boot_mean=md,
                    half1=R.auc(y[:h], p[:h]) - R.auc(y[:h], pb[:h]),
                    half2=R.auc(y[h:], p[h:]) - R.auc(y[h:], pb[h:]),
                    brier=R.brier(y, p)))
    print("r%d %-34s AUC %.4f d %+.4f p %.4f h %+.4f/%+.4f" % (vid, S.VARIANTS[vid][1], a, a-ab, pv,
          out[-1]["half1"], out[-1]["half2"]))
json.dump(clean({"baseline": {"auc": float(R.auc(y, pb)), "brier": float(R.brier(y, pb)), "n": len(common),
                              "start": S.Q.ym(common[0]), "end": S.Q.ym(common[-1])},
                 "rows": out}), open("log/recession-bot/pred3_r118_r127.json", "w"), ensure_ascii=False, indent=1)
print("saved")
