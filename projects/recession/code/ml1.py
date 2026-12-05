"""r055~r064 배치: ML·로짓 신호를 r041 방어 교체 규칙에 넣기.

사전등록 projects/recession/prereg.md ## r055~r064. 초모수는 §3 표의 고정값만 쓴다.
계좌·대조·판정은 rcore.evaluate 그대로이고, 신호 모형만 바꾼다.
"""
import json
import math
import os
import sys

import numpy as np
from scipy.special import erf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)

import rcore as C  # noqa: E402

RAW = C.RAW
TAU = 0.90
MIN_TRAIN = 240
BLOCK = 60
REPS = 2000
SEED0 = 550055


def mk(code):
    y, m = code.split("-")[:2]
    return int(y) * 12 + int(m) - 1


def load_usrec():
    out = {}
    with open(os.path.join(RAW, "usrec_fred.csv"), encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            c = line.strip().split(",")
            if len(c) < 2:
                continue
            try:
                out[mk(c[0])] = int(float(c[1]))
            except ValueError:
                continue
    return out


def load_ebp():
    out = {}
    with open(os.path.join(RAW, "ebp_fed_m.csv"), encoding="utf-8") as fh:
        head = fh.readline().strip().split(",")
        j = head.index("ebp")
        for line in fh:
            c = line.strip().split(",")
            if len(c) <= j:
                continue
            try:
                out[mk(c[0])] = float(c[j])
            except ValueError:
                continue
    return out


def ncdf(x):
    return 0.5 * (1.0 + erf(np.asarray(x) / math.sqrt(2.0)))


def standardize(Xtr, xi):
    mu = Xtr.mean(0)
    sd = Xtr.std(0)
    sd[sd == 0] = 1.0
    return (Xtr - mu) / sd, (xi - mu) / sd, mu, sd


def fit_logit(Xtr, ytr, xi):
    from sklearn.linear_model import LogisticRegression
    if len(np.unique(ytr)) < 2:
        return float(ytr.mean())
    Xs, xs, _, _ = standardize(Xtr, xi)
    m = LogisticRegression(penalty=None, solver="lbfgs", max_iter=2000)
    m.fit(Xs, ytr)
    return float(m.predict_proba(xs.reshape(1, -1))[0, 1])


def fit_probit(Xtr, ytr, xi):
    """프로빗 MLE: 표준화 계수 리지 lam=1.0, L-BFGS-B. (IRLS는 준분리에서 발산해 교체)"""
    from scipy.optimize import minimize
    if len(np.unique(ytr)) < 2:
        return float(ytr.mean())
    Xs, xs, _, _ = standardize(Xtr, xi)
    Z = np.column_stack([np.ones(len(Xs)), Xs])
    z1 = np.concatenate(([1.0], xs))
    lam = 1.0

    def nll(b):
        eta = np.clip(Z @ b, -20.0, 20.0)
        p = np.clip(0.5 * (1.0 + erf(eta / math.sqrt(2.0))), 1e-12, 1 - 1e-12)
        return -float(np.sum(ytr * np.log(p) + (1 - ytr) * np.log(1 - p))) + 0.5 * lam * float(np.sum(b[1:] ** 2))

    def grad(b):
        eta = np.clip(Z @ b, -20.0, 20.0)
        p = 0.5 * (1.0 + erf(eta / math.sqrt(2.0)))
        s = (p - ytr) / np.maximum(p * (1 - p), 1e-12)
        g = Z.T @ s
        g[1:] += lam * b[1:]
        return g

    b0 = np.zeros(Z.shape[1])
    b0[0] = math.log(max(ytr.mean(), 1e-3) / max(1 - ytr.mean(), 1e-3))
    r = minimize(nll, b0, jac=grad, method="L-BFGS-B", options={"maxiter": 500, "ftol": 1e-12})
    return float(0.5 * (1.0 + erf(np.clip(z1 @ r.x, -20.0, 20.0) / math.sqrt(2.0))))


def fit_l1(Xtr, ytr, xi):
    from sklearn.linear_model import LogisticRegression
    if len(np.unique(ytr)) < 2:
        return float(ytr.mean())
    Xs, xs, _, _ = standardize(Xtr, xi)
    m = LogisticRegression(penalty="l1", solver="liblinear", C=0.05, max_iter=2000)
    m.fit(Xs, ytr)
    return float(m.predict_proba(xs.reshape(1, -1))[0, 1])


def fit_gb_quant(Xtr, ytr, xi):
    from sklearn.ensemble import GradientBoostingRegressor
    m = GradientBoostingRegressor(loss="quantile", alpha=TAU, n_estimators=100, max_depth=2,
                                  learning_rate=0.1, random_state=0)
    m.fit(Xtr, ytr)
    return float(m.predict(xi.reshape(1, -1))[0])


def fit_qrf(Xtr, ytr, xi):
    from sklearn.ensemble import RandomForestRegressor
    rf = RandomForestRegressor(n_estimators=300, min_samples_leaf=10, random_state=0)
    rf.fit(Xtr, ytr)
    ltr = rf.apply(Xtr)
    li = rf.apply(xi.reshape(1, -1))[0]
    pool = []
    for t in range(ltr.shape[1]):
        sel = ltr[:, t] == li[t]
        if sel.any():
            pool.append(ytr[sel])
    pool = np.concatenate(pool) if pool else ytr
    return float(np.quantile(pool, TAU))


def fit_mlp(Xtr, ytr, xi):
    from sklearn.neural_network import MLPRegressor
    mu = Xtr.mean(0)
    sd = Xtr.std(0)
    sd[sd == 0] = 1.0
    Xs = (Xtr - mu) / sd
    xs = (xi - mu) / sd
    m = MLPRegressor(hidden_layer_sizes=(16,), alpha=1e-3, max_iter=800, random_state=0)
    m.fit(Xs, ytr)
    ptr = m.predict(Xs)
    q = float(np.quantile(ytr - ptr, TAU))
    return float(m.predict(xs.reshape(1, -1))[0]) + q


def fit_lin_gb(Xtr, ytr, xi):
    from sklearn.ensemble import GradientBoostingRegressor
    Z = np.column_stack([np.ones(len(Xtr)), Xtr])
    b = np.linalg.lstsq(Z, ytr, rcond=None)[0]
    res = ytr - Z @ b
    gb = GradientBoostingRegressor(loss="squared_error", n_estimators=100, max_depth=2,
                                   learning_rate=0.1, random_state=0)
    gb.fit(Xtr, res)
    fit_tr = gb.predict(Xtr)
    q = float(np.quantile(res - fit_tr, TAU))
    return float(np.concatenate(([1.0], xi)) @ b) + float(gb.predict(xi.reshape(1, -1))[0]) + q


def rolling(fitfn, target, X, fin, min_train=MIN_TRAIN, limit=None):
    n = X.shape[0]
    out = np.full(n, np.nan)
    tr_base = fin & np.isfinite(target)
    rng = range(n) if limit is None else range(max(0, n - limit), n)
    for i in rng:
        if not np.isfinite(X[i]).all():
            continue
        tr = tr_base & (np.arange(n) < i)
        if tr.sum() < min_train:
            continue
        try:
            out[i] = fitfn(X[tr], target[tr], X[i])
        except Exception as e:  # noqa: BLE001
            print("fit fail", i, type(e).__name__, e, file=sys.stderr)
    return out


def holm(ps):
    order = np.argsort(ps)
    m = len(ps)
    adj = np.empty(m)
    run = 0.0
    for rank, j in enumerate(order):
        run = max(run, (m - rank) * ps[j])
        adj[j] = min(1.0, run)
    return adj


def ess(R):
    c = np.corrcoef(R.T)
    ev = np.linalg.eigvalsh(c)
    ev = np.clip(ev, 1e-12, None)
    n1 = float(ev.sum() ** 2 / (ev ** 2).sum())
    off = c[~np.eye(c.shape[0], dtype=bool)]
    rho = float(off.mean())
    n2 = float(1.0 + (c.shape[0] - 1) * (1.0 - rho))
    return n1, n2, rho


def main():
    only = sys.argv[1:] or None
    d = C.r027()
    month = np.asarray(d["month"])
    n = len(month)
    y = np.asarray(d["y"])
    X = np.column_stack([d["vol12"], d["ddpeak"], d["spread"], d["cape"], d["dunemp"], d["ipyoy"]])
    fin = np.isfinite(X).all(1) & np.isfinite(y)

    usrec = load_usrec()
    lab = np.full(n, np.nan)
    for i in range(n - 12):
        ok = True
        hit = 0
        for j in range(1, 13):
            v = usrec.get(int(month[i]) + j)
            if v is None:
                ok = False
                break
            hit |= v
        if ok:
            lab[i] = float(hit)

    ebp = load_ebp()
    ebp_a = np.array([ebp.get(int(m), np.nan) for m in month])
    X7 = np.column_stack([X, ebp_a])

    rm_all = C.ret_of(os.path.join(RAW, "spy_yahoo_1d.csv"))
    rd_all = [C.ret_of(os.path.join(C.SECT, k + ".csv")) for k in ("XLP", "XLV")]

    plan = [
        ("r055", "logit", "lab", X, MIN_TRAIN),
        ("r056", "probit", "lab", X, MIN_TRAIN),
        ("r057", "l1", "lab", X, MIN_TRAIN),
        ("r058", "gbq", "y", X, MIN_TRAIN),
        ("r059", "qrf", "y", X, MIN_TRAIN),
        ("r060", "mlp", "y", X, MIN_TRAIN),
        ("r061", "lingb", "y", X, MIN_TRAIN),
        ("r063", "gbq", "y", X, 120),
        ("r064", "gbq", "y", X7, MIN_TRAIN),
    ]
    fits = {"logit": fit_logit, "probit": fit_probit, "l1": fit_l1, "gbq": fit_gb_quant,
            "qrf": fit_qrf, "mlp": fit_mlp, "lingb": fit_lin_gb}

    raw = {}
    for eid, model, tgt, XX, mt in plan:
        if only and eid not in only and eid != "r062":
            continue
        target = lab if tgt == "lab" else y
        print("fit", eid, model, flush=True)
        raw[eid] = rolling(fits[model], target, XX, np.isfinite(XX).all(1) & np.isfinite(target), mt)

    # r062: r030 선형 분위 p와 r058 p의 평균
    if not only or "r062" in only:
        _, qlin = C.q_series(12)
        p_lin = C.pct_rank_prev(qlin)
    else:
        p_lin = None

    out = {}
    rules = {}
    ps = []
    ids = []
    for eid, model, tgt, XX, mt in plan:
        if eid not in raw:
            continue
        p = C.pct_rank_prev(raw[eid])
        idx, ym, rm, rds = C.window(month, p, rm_all, rd_all, start_k=C.START_K)
        seed = SEED0 + int(eid[1:]) - 55
        res = C.evaluate(idx, ym, rm, rds, p, C.linear(), block=BLOCK, reps=REPS, seed=seed)
        res["signal"] = "model"
        res["model"] = model
        res["min_train"] = mt
        out[eid] = res
        ids.append(eid)
        ps.append(res["boot"]["p"])
        w = C.weights(idx, p, C.linear())
        rd = np.mean(np.vstack(rds), axis=0)
        rr, _, _ = C.accounts(w, rm, rd)
        rules[eid] = rr

    if (not only or "r062" in only) and p_lin is not None and "r058" in raw:
        p = 0.5 * (p_lin + C.pct_rank_prev(raw["r058"]))
        idx, ym, rm, rds = C.window(month, p, rm_all, rd_all, start_k=C.START_K)
        res = C.evaluate(idx, ym, rm, rds, p, C.linear(), block=BLOCK, reps=REPS,
                         seed=SEED0 + 62 - 55)
        res["signal"] = "model"
        res["model"] = "ensemble"
        res["min_train"] = MIN_TRAIN
        out["r062"] = res
        ids.append("r062")
        ps.append(res["boot"]["p"])
        w = C.weights(idx, p, C.linear())
        rd = np.mean(np.vstack(rds), axis=0)
        rr, _, _ = C.accounts(w, rm, rd)
        rules["r062"] = rr

    order = np.argsort(ps)
    m = len(ps)
    adj = np.empty(m)
    run = 0.0
    for rank, j in enumerate(order):
        run = max(run, (m - rank) * ps[j])
        adj[j] = min(1.0, run)
    for j, eid in enumerate(ids):
        out[eid]["holm"] = {"m": m, "p_adj": float(adj[j]),
                            "first_threshold": float(0.05 / m)}
        out[eid]["verdict_holm"] = out[eid]["verdict"] if adj[j] < .05 else "정보 없음"

    R = np.column_stack([rules[k] for k in ids])
    n1, n2, rho = ess(R)
    summary = {"experiments": ids, "p": [float(v) for v in ps],
               "holm_p_adj": [float(v) for v in adj],
               "ess_eigen": n1, "ess_avgcorr": n2, "mean_corr": rho,
               "holm_first_threshold_nominal": 0.05 / m,
               "holm_first_threshold_ess_eigen": 0.05 / n1,
               "n_months": int(R.shape[0]),
               "window_start": out[ids[0]]["window_start"], "window_end": out[ids[0]]["window_end"]}

    os.makedirs(os.path.join(ROOT, "log", "recession-bot"), exist_ok=True)
    path = os.path.join(ROOT, "log", "recession-bot", "ml1_r055_r064.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"summary": summary, "results": out}, fh, indent=2, ensure_ascii=False)
    for eid in ids:
        C.save(eid, out[eid])
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print("written", path)


if __name__ == "__main__":
    main()
