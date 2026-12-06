import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import proj as P

ser = P.D.load_us()
baa = P.align(ser, P.load_extra("baa"))
dgs10 = P.align(ser, P.load_extra("dgs10"))
dtb3 = P.align(ser, P.load_extra("dtb3"))

def make():
    out = []
    out.append((73, "이평선 6개월 청산", P.w_ma(ser, 6)))
    out.append((74, "이평선 12개월 청산", P.w_ma(ser, 12)))
    out.append((75, "이평선 10개월 밴드 ±2%", P.w_band(ser, 10, -2.0, 2.0)))
    out.append((76, "이평선 10개월 복귀 2개월 연속", P.w_confirm(ser, 10, 2)))
    out.append((77, "이평선 10개월 이탈 후 3개월 고정", P.w_fixed(ser, 10, 3)))
    wv, okv = P.w_voltarget(ser); out.append((78, "실현변동성 역수 노출", wv))
    out.append((79, "고점대비 -10% 청산 -5% 복귀", P.w_drawdown(ser, -10.0, -5.0)))
    wc, okc = P.w_credit(ser, baa); out.append((80, "BAA 백분위 노출", wc))
    wt, okt = P.w_term(ser, dgs10, dtb3); out.append((81, "10년-3개월 백분위 노출", wt))
    out.append((82, "12개월 모멘텀 z", P.w_momentum(ser, 12)))
    return out

rows, series, extra = [], [], {}
for vid, name, w in make():
    r = P.judge(ser, w)
    idx = P.D.seg_idx(ser, 0, 9999 * 12)
    idx = idx[np.isfinite(w[idx])]
    series.append(P.rseries(ser, w, idx))
    r.update({"id": vid, "name": name}); r.pop("q05", None)
    rows.append(r)
    print("r%03d %-32s dSR %+.4f p %.4f h %+.4f/%+.4f SR %.4f c** %.4f %s~%s n %d"
          % (vid, name, r["dsr"], r["p"], r["half1"], r["half2"], r["sr"], r["sr_cdd"], r["start"], r["end"], r["n"]))
ps = [r["p"] for r in rows]
adj = P.holm(ps)
for r, a in zip(rows, adj):
    r["holm"] = float(a)
e, rbar = P.ess([{"_r": s} for s in series])
j = {"batch": "r073~r082", "prereg": "5ce5dec", "block": 120, "reps": 2000, "ess": e, "mean_corr": rbar,
     "grid_start": P.fmt(ser["month"][0]), "grid_end": P.fmt(ser["month"][-1]), "rows": rows}
os.makedirs("log/recession-bot", exist_ok=True)
open("log/recession-bot/proj_r073_r082.json", "w", encoding="utf-8").write(json.dumps(j, ensure_ascii=False, indent=1))
print("ESS %.2f mean_corr %.4f" % (e, rbar))
for r in rows:
    ok = r["dsr"] > 0 and r["p"] < .05
    ok2 = ok and r["half1"] > 0 and r["half2"] > 0
    ok3 = ok2 and r["sr"] > r["sr_cdd"]
    print("r%03d %s holm %.2f" % (r["id"], "정보 있음" if ok3 else ("미확정" if ok else "정보 없음"), r["holm"]))
