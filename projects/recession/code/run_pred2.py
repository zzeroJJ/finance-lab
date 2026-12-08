import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pred as Q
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

rows = Q.build()
# EBP 붙이기
ebp = {}
with open(os.path.join(Q.RAW, "ebp_fed_m.csv"), encoding="utf-8") as fh:
    next(fh)
    for line in fh:
        c = line.strip().split(",")
        if len(c) < 4:
            continue
        try:
            ebp[Q.mk(c[0][:7])] = float(c[3])
        except ValueError:
            continue
for r in rows:
    r["ebp"] = ebp.get(r["t"])
rows = [r for r in rows if r["ebp"] is not None]
print("rows", len(rows), Q.ym(rows[0]["t"]), Q.ym(rows[-1]["t"]))

def run(feats, kind="probit", horizon=Q.GAP, min_train=R.MIN_TRAIN):
    X = np.array([[1.0] + [r[f] for f in feats] for r in rows])
    ts = np.array([r["t"] for r in rows])
    ys = {}
    for i, r in enumerate(rows):
        y = 0
        for k in range(r["t"] + 1, r["t"] + horizon + 1):
            if k in starts:
                y = 1; break
        ys[r["t"]] = y
    y = np.array([ys[t] for t in ts], float)
    out_t, out_p = [], []
    for i, t in enumerate(ts):
        if t < R.EVAL_START:
            continue
        train = [j for j in range(i) if ts[j] + horizon <= ts[i]]
        if len(train) < min_train or len(set(y[train])) < 2:
            continue
        if kind == "probit":
            b = R.fit_probit(X[train], y[train]); p = float(R.cdf(np.array([X[i] @ b]))[0])
        elif kind == "logit":
            b = R.fit_logit(X[train], y[train]); p = float(R.sigmoid(np.array([X[i] @ b]))[0])
        else:
            bs = R.fit_bag(X[train], y[train], reps=40)
            p = float(np.mean([R.cdf(np.array([X[i] @ b]))[0] for b in bs])) if bs else 0.13
        out_t.append(int(t)); out_p.append(p)
    return np.array(out_t), np.array(out_p), np.array([ys[t] for t in out_t], float)

starts = Q.recession_starts(Q.read_fred(os.path.join(Q.RAW, "usrec_fred.csv")))
F5 = ["ts", "ipyoy", "dunemp3", "baa10y", "cpiyoy"]
CFG = [
 (108, "기간스프레드 프로빗", ["ts"], "probit", 12),
 (109, "+산업생산", ["ts", "ipyoy"], "probit", 12),
 (110, "+실업률", ["ts", "ipyoy", "dunemp3"], "probit", 12),
 (111, "+신용스프레드", ["ts", "ipyoy", "dunemp3", "baa10y"], "probit", 12),
 (112, "다섯 특징", F5, "probit", 12),
 (115, "로짓", F5, "logit", 12),
 (116, "배깅 프로빗", F5, "bag", 12),
 (117, "지평 6개월", F5, "probit", 6),
]
res = {}
for vid, name, feats, kind, hz in CFG:
    t, p, y = run(feats, kind, hz)
    res[vid] = dict(id=vid, name=name, feats=feats, kind=kind, horizon=hz, t=t, p=p, y=y,
                    auc=R.auc(y, p), brier=R.brier(y, p), n=int(len(y)), base=float(y.mean()))
    print("r%d %-14s AUC %.4f Brier %.4f n %d base %.3f" % (vid, name, res[vid]["auc"], res[vid]["brier"], len(y), y.mean()))
# EBP 판본: 발표 확률을 그대로
t_ebp = np.array([r["t"] for r in rows if r["t"] >= R.EVAL_START])
p_ebp = np.array([r["ebp"] for r in rows if r["t"] >= R.EVAL_START])
ys = {}
for r in rows:
    y = 0
    for k in range(r["t"] + 1, r["t"] + 13):
        if k in starts:
            y = 1; break
    ys[r["t"]] = y
y_ebp = np.array([ys[t] for t in t_ebp], float)
res[113] = dict(id=113, name="EBP 발표 확률", feats=["ebp"], kind="published", horizon=12, t=t_ebp, p=p_ebp, y=y_ebp,
                auc=R.auc(y_ebp, p_ebp), brier=R.brier(y_ebp, p_ebp), n=int(len(y_ebp)), base=float(y_ebp.mean()))
print("r113 EBP AUC %.4f Brier %.4f n %d" % (res[113]["auc"], res[113]["brier"], len(y_ebp)))
# EBP + 기간스프레드: 두 확률의 로짓 평균 대신 특징으로 넣은 프로빗
res[114] = dict(id=114, name="EBP + 기간스프레드", feats=["ebp", "ts"], kind="probit", horizon=12,
                t=None, p=None, y=None, auc=float("nan"), brier=float("nan"), n=0, base=0.0)
t, p, y = run(["ebp", "ts"], "probit", 12)
res[114].update(t=t, p=p, y=y, auc=R.auc(y, p), brier=R.brier(y, p), n=int(len(y)), base=float(y.mean()))
print("r114 EBP+ts AUC %.4f Brier %.4f" % (res[114]["auc"], res[114]["brier"]))
base_t, base_p = res[108]["t"], res[108]["p"]
rows_out = []
for vid in sorted(res):
    r = res[vid]
    ok_t = list(r["t"])
    if vid == 108:
        dauc, pv, h1, h2 = 0.0, float("nan"), float("nan"), float("nan")
        pa = pb = r["p"]
    else:
        common = [t for t in ok_t if t in set(base_t)]
        ia = [list(ok_t).index(t) for t in common]
        ib = [list(base_t).index(t) for t in common]
        pa, pb, yy = r["p"][ia], base_p[ib], r["y"][ia]
        dauc = R.auc(yy, pa) - R.auc(yy, pb)
        pv, _ = R.block_p(yy, pa, pb, block=60, reps=1500, seed=11 + vid)
        h = len(common) // 2
        h1 = R.auc(yy[:h], pa[:h]) - R.auc(yy[:h], pb[:h])
        h2 = R.auc(yy[h:], pa[h:]) - R.auc(yy[h:], pb[h:])
    row = dict(id=vid, name=r["name"], feats=r["feats"], kind=r["kind"], horizon=r["horizon"],
               n=r["n"], base=r["base"], auc=r["auc"], brier=r["brier"],
               dauc=float(dauc), p=(None if pv != pv else float(pv)),
               half1=(None if h1 != h1 else float(h1)), half2=(None if h2 != h2 else float(h2)),
               skill=(float(1 - r["brier"] / res[108]["brier"]) if vid != 108 else 0.0))
    rows_out.append(row)
    print("r%d %-16s AUC %.4f dAUC %+.4f p %s half %+.3f/%+.3f BSS %+.3f" % (
        vid, r["name"], r["auc"], dauc, ("%.4f" % pv) if pv == pv else "-",
        (h1 if h1 == h1 else float("nan")), (h2 if h2 == h2 else float("nan")), row["skill"]))
# 판정
ps = [row["p"] for row in rows_out if row["p"] is not None and row["id"] != 108]
order = np.argsort(ps); m = len(ps); adj = np.empty(m); run_ = 0.0
for rank, j in enumerate(order):
    run_ = max(run_, min(1.0, (m - rank) * ps[j])); adj[j] = run_
k = 0
for row in rows_out:
    if row["id"] == 108:
        row["holm"] = None; row["verdict"] = "기준선"; continue
    row["holm"] = float(adj[k]); k += 1
    ok = (row["dauc"] > 0) and (row["p"] is not None and row["p"] < .05) and (row["half1"] or 0) > 0 and (row["half2"] or 0) > 0
    row["verdict"] = "정보 있음" if ok else "정보 없음"
print({row["id"]: (row["verdict"], round(row["holm"], 4) if row["holm"] is not None else None) for row in rows_out})
json.dump(clean({"rows": rows_out}), open("log/recession-bot/pred2_r108_r117.json", "w"), ensure_ascii=False, indent=1)
print("saved")
