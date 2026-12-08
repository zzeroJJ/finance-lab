import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pred as Q
import pred2 as R
import pred5 as V
import projx as P

def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items() if not str(k).startswith("_")}
    if isinstance(o, (list, tuple, set)):
        return [clean(v) for v in o]
    if isinstance(o, np.ndarray):
        return clean(o.tolist())
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.integer):
        return int(o)
    return o

out = {}

# ---- 기준선: 12개월, 10년-3개월 ----
rows12 = V.build(12)
ps12 = V.fit_series(rows12, 12)
print("baseline origins", len(ps12), Q.ym(min(ps12)), Q.ym(max(ps12)))
y12 = {r["t"]: r["y"] for r in rows12}

# r138: 표본 확장 안정성
ts_all = sorted(ps12)
cut = Q.mk("1983-12")
full = [t for t in ts_all]
sub = [t for t in ts_all if t >= cut]
auc_full = R.auc(np.array([y12[t] for t in full]), np.array([ps12[t] for t in full]))
auc_sub = R.auc(np.array([y12[t] for t in sub]), np.array([ps12[t] for t in sub]))
out[138] = dict(id=138, auc=auc_full, auc_sub=auc_sub, gap=auc_full - auc_sub,
                n=len(full), n_sub=len(sub), start=Q.ym(full[0]), end=Q.ym(full[-1]),
                verdict="정보 있음" if auc_full >= auc_sub - 0.02 else "정보 없음")
print("r138 full %.4f sub %.4f gap %+.4f %s" % (auc_full, auc_sub, auc_full - auc_sub, out[138]["verdict"]))

# ---- 지평 격자 ----
for vid, h in ((139, 3), (140, 9), (141, 18), (142, 24)):
    rh = V.build(h)
    ph = V.fit_series(rh, h)
    common = sorted(set(ps12) & set(ph))
    yh = {r["t"]: r["y"] for r in rh}
    y = np.array([yh[t] for t in common]); p1 = np.array([ph[t] for t in common]); p0 = np.array([ps12[t] for t in common])
    half = len(common) // 2
    pv, _ = R.block_p(y, p1, p0, block=60)
    out[vid] = dict(id=vid, horizon=h, auc=float(R.auc(y, p1)), dauc=float(R.auc(y, p1) - R.auc(y, p0)),
                    p=float(pv), half1=float(R.auc(y[:half], p1[:half]) - R.auc(y[:half], p0[:half])),
                    half2=float(R.auc(y[half:], p1[half:]) - R.auc(y[half:], p0[half:])),
                    n=len(common), start=Q.ym(common[0]), end=Q.ym(common[-1]))
    print("r%d h=%d AUC %.4f d %+.4f p %.4f halves %+.4f/%+.4f" % (vid, h, out[vid]["auc"], out[vid]["dauc"], pv, out[vid]["half1"], out[vid]["half2"]))

# ---- r143: 10년-2년 ----
r2 = V.build(12, spread=("DGS10.csv", "dgs2_fred.csv"))
p2 = V.fit_series(r2, 12)
common = sorted(set(ps12) & set(p2))
y2 = {r["t"]: r["y"] for r in r2}
y = np.array([y2[t] for t in common]); p1 = np.array([p2[t] for t in common]); p0 = np.array([ps12[t] for t in common])
half = len(common) // 2
pv, _ = R.block_p(y, p1, p0, block=60)
out[143] = dict(id=143, auc=float(R.auc(y, p1)), dauc=float(R.auc(y, p1) - R.auc(y, p0)), p=float(pv),
                half1=float(R.auc(y[:half], p1[:half]) - R.auc(y[:half], p0[:half])),
                half2=float(R.auc(y[half:], p1[half:]) - R.auc(y[half:], p0[half:])),
                n=len(common), start=Q.ym(common[0]), end=Q.ym(common[-1]))
print("r143 AUC %.4f d %+.4f p %.4f" % (out[143]["auc"], out[143]["dauc"], pv))

# ---- r144: 기간스프레드 + BAA 스프레드 ----
baa = Q.read_fred(os.path.join(V.RAW, "baa_fred.csv"))
dgs10 = {r["t"]: r["ts"] * 0 for r in rows12}
rows_b = V.build(12)
for r in rows_b:
    r["baa10y"] = baa[r["t"]] - (r["ts"] * 0) if r["t"] in baa else None
# BAA-10년: baa - (ts + 3개월금리)
tb3 = None
import csv
def _f(path, ci=1):
    d = {}
    with open(path, encoding="utf-8") as fh:
        fh.readline()
        for line in fh:
            c = line.strip().split(",")
            if len(c) > ci:
                try: d[Q.mk(c[0][:7])] = float(c[ci])
                except ValueError: pass
    return d
tb3 = _f(os.path.join(V.RAW, "DTB3.csv"))
for r in rows_b:
    if r["t"] in baa and r["t"] in tb3:
        r["baa10y"] = baa[r["t"]] - (r["ts"] + tb3[r["t"]])
rows_b = [r for r in rows_b if r.get("baa10y") is not None]
pb = V.fit_series(rows_b, 12, feats=("ts", "baa10y"))
common = sorted(set(ps12) & set(pb))
yb = {r["t"]: r["y"] for r in rows_b}
y = np.array([yb[t] for t in common]); p1 = np.array([pb[t] for t in common]); p0 = np.array([ps12[t] for t in common])
half = len(common) // 2
pv, _ = R.block_p(y, p1, p0, block=60)
out[144] = dict(id=144, auc=float(R.auc(y, p1)), dauc=float(R.auc(y, p1) - R.auc(y, p0)), p=float(pv),
                half1=float(R.auc(y[:half], p1[:half]) - R.auc(y[:half], p0[:half])),
                half2=float(R.auc(y[half:], p1[half:]) - R.auc(y[half:], p0[half:])),
                n=len(common), start=Q.ym(common[0]), end=Q.ym(common[-1]))
print("r144 AUC %.4f d %+.4f p %.4f" % (out[144]["auc"], out[144]["dauc"], pv))

# ---- 계좌 r145~r147 ----
us = P.us()
mon = us["month"]; x = us["x"]; cash = us["cash"]
ts_sorted = sorted(ps12)
lo, hi = ts_sorted[0], ts_sorted[-1]
sel = [i for i, m in enumerate(mon) if lo <= int(m) <= hi]
pvec = np.array([ps12.get(int(mon[i]), np.nan) for i in sel])
def run(w, seed):
    w = np.asarray(w, dtype=float)
    r = w * x[sel] + (1 - w) * cash[sel] - np.abs(np.diff(w, prepend=w[0])) * 0.1
    return P.evaluate_raw(r, x[sel], cash[sel], np.array([mon[i] for i in sel]), seed=seed)
w145 = np.where(np.nan_to_num(pvec, nan=0.0) > 0.30, 0.1, 1.0)
w146 = np.ones(len(sel))
for k in range(len(sel)):
    past = pvec[:k + 1]
    past = past[~np.isnan(past)]
    if len(past) < 60:
        continue
    thr = float(np.quantile(past, 0.80))
    w146[k] = 0.1 if (not np.isnan(pvec[k]) and pvec[k] > thr) else 1.0
w147 = np.ones(len(sel))
for k in range(len(sel)):
    if k >= 3 and not np.isnan(pvec[k]) and not np.isnan(pvec[k - 3]):
        w147[k] = float(np.clip(1.0 - 3.0 * max(0.0, pvec[k] - pvec[k - 3]), 0.1, 1.0))
for vid, w, seed in ((145, w145, 361000), (146, w146, 361001), (147, w147, 361002)):
    ev = run(w, seed)
    ok = ev["dsr"] > 0 and ev["p"] < .05 and ev["half1"] > 0 and ev["half2"] > 0 and ev["sr"] > ev["sr_cdd"]
    out[vid] = dict(id=vid, **{k: ev[k] for k in ("dsr", "p", "half1", "half2", "sr", "sr_b0", "sr_cdd", "cagr", "cagr_b0", "mdd", "mdd_b0", "n", "start", "end")},
                    w_mean=float(np.mean(w)), verdict="정보 있음" if ok else ("미확정" if ev["dsr"] > 0 and ev["p"] < .05 else "정보 없음"))
    print("r%d dsr %+.4f p %.4f halves %+.4f/%+.4f sr %.4f cdd %.4f wmean %.2f" % (vid, ev["dsr"], ev["p"], ev["half1"], ev["half2"], ev["sr"], ev["sr_cdd"], float(np.mean(w))))

# Holm: 예측군 m=6 (139~144), 계좌군 m=3 (145~147)
for grp in ((139, 140, 141, 142, 143, 144), (145, 146, 147)):
    ps_ = [out[v]["p"] for v in grp]
    idx = np.argsort(ps_); m = len(ps_); adj = np.empty(m); run_ = 0
    for rank, k in enumerate(idx):
        run_ = max(run_, min(1.0, (m - rank) * ps_[k])); adj[k] = run_
    for k, v in enumerate(grp):
        out[v]["holm"] = float(adj[k])
        if v in (139, 140, 141, 142, 143, 144):
            ok2 = out[v]["dauc"] > 0 and out[v]["p"] < .05 and out[v]["half1"] > 0 and out[v]["half2"] > 0
            out[v]["verdict"] = "정보 있음" if ok2 else ("미확정" if out[v]["dauc"] > 0 and out[v]["p"] < .05 else "정보 없음")
        print("r%d %s holm %.4f" % (v, out[v]["verdict"], out[v]["holm"]))

acc = V.acc_stats(rows12, ps12, horizon=12, thr=0.5)
print("accuracy", acc)
band = {}
for lo_p, hi_p in ((0.0, 0.10), (0.10, 0.25), (0.25, 0.50), (0.50, 1.01)):
    sel_t = [t for t in ps12 if lo_p <= ps12[t] < hi_p]
    band["%.2f-%.2f" % (lo_p, hi_p)] = dict(n=len(sel_t), hit_rate=float(np.mean([y12[t] for t in sel_t])) if sel_t else None)
print("bands", band)

json.dump(clean({"rows": out, "accuracy": acc, "bands": band,
                 "baseline": {"auc": float(R.auc(np.array([y12[t] for t in sorted(ps12)]), np.array([ps12[t] for t in sorted(ps12)]))),
                              "n": len(ps12), "start": Q.ym(min(ps12)), "end": Q.ym(max(ps12))}}),
          open("log/recession-bot/pred5_r138_r147.json", "w"), ensure_ascii=False, indent=1)
print("saved")
