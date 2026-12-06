import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tsmom as T

CFG = [(68, 12, 12, 0.5, 341204), (69, 6, 12, 0.5, 341205), (70, 3, 12, 0.5, 341206),
       (71, 24, 24, 0.5, 341207), (72, 12, 6, 0.5, 341208)]
keys, names, R, rf = T.build()
print("grid", T.fmt_m(keys[0]), T.fmt_m(keys[-1]), "months", len(keys))
out, series, ps = [], [], []
for vid, look, vol, k, seed in CFG:
    r = T.run(look, vol, k, keys=keys, R=R, rf=rf, force_start=T.mk('2008-05-01'))
    ps.append(r["p"]); series.append(r["_r"])
    r.pop("_r", None); r.pop("_rcs", None)
    r.update({"id": vid, "look": look, "volwin": vol, "k": k, "seed": seed})
    out.append(r)
    print("r%03d L%d V%d  dSR %+.4f p %.4f  h %+.4f/%+.4f  SR %.4f cs %.4f cdd %.4f  CAGR %.2f MDD %.2f expo %.3f turn %.4f  %s~%s n %d" % (
        vid, look, vol, r["dSR"], r["p"], r["half1"], r["half2"], r["sr_rule"], r["sr_cs"], r["sr_cdd"],
        r["cagr_rule"], r["mdd_rule"], r["expo_mean"], r["turnover"],
        T.fmt_m(r["start"]), T.fmt_m(r["end"]), r["n"]))
adj = T.holm(ps)
for r, a in zip(out, adj):
    r["holm"] = float(a)
e1, e2, rbar = T.ess(series)
print("ESS eig %.2f corr %.2f mean corr %.4f" % (e1, e2, rbar))
print("holm", [round(float(x), 4) for x in adj])
j = {"family": "r068~r072 TSMOM", "ess_eig": e1, "ess_corr": e2, "mean_corr": rbar,
     "grid_start": T.fmt_m(keys[0]), "grid_end": T.fmt_m(keys[-1]), "rows": out}
p = "log/recession-bot/tsmom_r068_r072.json"
open(p, "w", encoding="utf-8").write(json.dumps(j, ensure_ascii=False, indent=1))
print("saved", p)
