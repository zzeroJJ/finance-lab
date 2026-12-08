import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pred as Q
import pred2 as R
import pred3 as S
import pred4 as T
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

rows = S.build_features()
ps0 = T.base(rows)
print("baseline origins", len(ps0))

# ---- A군: 컨포멀 ----
A = {}
specs = {
    128: dict(mode="split", alpha=0.10),
    129: dict(mode="aci", alpha=0.10, gamma=0.02),
    130: dict(mode="rolling", alpha=0.10, cal=120),
    131: dict(mode="split", alpha=0.10, mondrian=True),
    132: dict(mode="split", alpha=0.20),
}
for vid, kw in specs.items():
    conf = T.conformal(rows, ps0, **kw)
    A[vid] = T.summarize(rows, conf, alpha=kw["alpha"])
    A[vid]["id"] = vid
    if vid == 128:
        conf128 = conf
    a = A[vid]
    okc = a["coverage"] >= kw["alpha"] * -1 + (1 - kw["alpha"]) - 0.03
    oks = a["size"] <= 1.30
    okp = (a["alarm_prec"] >= 0.30) and (a["alarm_rate"] >= 0.05)
    a["verdict"] = "정보 있음" if (okc and oks and okp) else "정보 없음"
    a["ok"] = dict(coverage=bool(okc), size=bool(oks), precision=bool(okp))
    print("r%d cov %.3f size %.3f prec %.3f rate %.3f %s" % (vid, a["coverage"], a["size"], a["alarm_prec"], a["alarm_rate"], a["verdict"]))

# ---- B군: 확률 판본 ----
ps = {}
ps[133] = T._fit_atrisk(rows, ["ts"])
ps[134] = T._fit_atrisk(rows, ["ipyoy", "cpiyoy", "dunemp3", "permityoy", "claimsyoy"])
ps[136] = T.factor_aug(rows, 3)
ps[137] = T.factor_aug_atrisk(rows, 3)

common = sorted(set(ps0) & set(ps[133]) & set(ps[134]) & set(ps[136]) & set(ps[137]))
y = np.array([{r["t"]: r["y"] for r in rows}[t] for t in common], dtype=float)
p0 = np.array([ps0[t] for t in common])
print("common", len(common), Q.ym(common[0]), Q.ym(common[-1]))
base_auc = R.auc(y, p0)
print("baseline AUC %.4f" % base_auc)
B = {}
for vid in (133, 134, 136, 137):
    pv = np.array([ps[vid][t] for t in common])
    p_one, _ = R.block_p(y, pv, p0, block=60)
    half = len(common) // 2
    d = R.auc(y, pv) - base_auc
    h1 = R.auc(y[:half], pv[:half]) - R.auc(y[:half], p0[:half])
    h2 = R.auc(y[half:], pv[half:]) - R.auc(y[half:], p0[half:])
    B[vid] = dict(id=vid, auc=float(R.auc(y, pv)), dauc=float(d), p=float(p_one),
                  half1=float(h1), half2=float(h2), brier=float(R.brier(y, pv)))
    print("r%d AUC %.4f d %+.4f p %.4f halves %+.4f/%+.4f" % (vid, B[vid]["auc"], d, p_one, h1, h2))

# r135: at-risk(기간스프레드) 확률이 아니라 컨포멀 경보로 계좌
us = P.us()
mon = us["month"]; x = us["x"]; cash = us["cash"]
idx = {int(m): i for i, m in enumerate(mon)}
w = np.ones(len(mon))
prev = 1.0
for i, m in enumerate(mon):
    alarm_t = int(m) - 1
    w[i] = 0.1 if (alarm_t in conf128 and conf128[alarm_t]["alarm"]) else 1.0
r = w * x + (1 - w) * cash
cost = np.abs(np.diff(w, prepend=1.0)) * 0.1
r = r - cost
# 원점 구간만 평가
lo = int(common[0]); hi = int(common[-1])
sel = [i for i, m in enumerate(mon) if lo <= int(m) <= hi]
ev = P.evaluate_raw(r[sel], x[sel], cash[sel], np.array([mon[i] for i in sel]), seed=352000)
ok = ev["dsr"] > 0 and ev["p"] < .05 and ev["half1"] > 0 and ev["half2"] > 0 and ev["sr"] > ev["sr_cdd"]
B[135] = dict(id=135, **{k: ev[k] for k in ("dsr", "p", "half1", "half2", "sr", "sr_b0", "sr_cdd", "cagr", "cagr_b0", "mdd", "mdd_b0", "n", "start", "end")},
              verdict="정보 있음" if ok else ("미확정" if ev["dsr"] > 0 and ev["p"] < .05 else "정보 없음"))
print("r135 dsr %+.4f p %.4f halves %+.4f/%+.4f sr %.4f cdd %.4f" % (ev["dsr"], ev["p"], ev["half1"], ev["half2"], ev["sr"], ev["sr_cdd"]))

# Holm m=5
psB = [B[v]["p"] for v in (133, 134, 135, 136, 137)]
idx2 = np.argsort(psB); m = len(psB); adj = np.empty(m); run = 0
for rank, k in enumerate(idx2):
    run = max(run, min(1.0, (m - rank) * psB[k])); adj[k] = run
for k, v in enumerate((133, 134, 135, 136, 137)):
    B[v]["holm"] = float(adj[k])
    if v != 135:
        ok2 = B[v]["dauc"] > 0 and B[v]["p"] < .05 and B[v]["half1"] > 0 and B[v]["half2"] > 0
        B[v]["verdict"] = "정보 있음" if ok2 else ("미확정" if B[v]["dauc"] > 0 and B[v]["p"] < .05 else "정보 없음")
    print("r%d %s holm %.4f" % (v, B[v]["verdict"], B[v]["holm"]))

json.dump(clean({"baseline": {"auc": float(base_auc), "n": len(common), "start": Q.ym(common[0]), "end": Q.ym(common[-1])},
                 "A": A, "B": B}), open("log/recession-bot/pred4_r128_r137.json", "w"), ensure_ascii=False, indent=1)
print("saved")
