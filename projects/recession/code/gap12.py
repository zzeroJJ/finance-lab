"""r065~r067: 실시간 학습(표적 갭 12개월)으로 방어 교체 규칙 재검.

사전등록 projects/recession/prereg.md ## r065~r067. 계좌·판정은 rcore.evaluate 그대로.
학습행 j는 j+12 <= 원점 i를 만족할 때만 쓴다.
"""
import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)

import ml1  # noqa: E402
import rcore as C  # noqa: E402

MIN_TRAIN = 240
GAP = 12


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R30 = load("r030run_gap", os.path.join(C.R30, "run.py"))


def rolling_gap(fitfn, target, X, fin, gap=GAP, min_train=MIN_TRAIN):
    n = X.shape[0]
    out = np.full(n, np.nan)
    ar = np.arange(n)
    for i in range(n):
        if not np.isfinite(X[i]).all():
            continue
        tr = fin & (ar < i) & (ar + gap <= i)
        if tr.sum() < min_train:
            continue
        out[i] = fitfn(X[tr], target[tr], X[i])
    return out


def fit_q(Xtr, ytr, xi):
    b, e = R30.fit_q(ytr, Xtr)
    return float(xi @ b) + e


def fit_lingb(Xtr, ytr, xi):
    return ml1.fit_lin_gb(Xtr, ytr, xi)


def main():
    d = C.r027()
    month = np.asarray(d["month"])
    y = np.asarray(d["y"])
    F = np.column_stack([d["vol12"], d["ddpeak"], d["spread"], d["cape"], d["dunemp"], d["ipyoy"]])
    fin = np.isfinite(F).all(1) & np.isfinite(y)
    Xlin = np.column_stack([np.ones(len(y)), F])
    X = F

    rm_all = C.ret_of(os.path.join(C.RAW, "spy_yahoo_1d.csv"))
    rd_all = [C.ret_of(os.path.join(C.SECT, k + ".csv")) for k in ("XLP", "XLV")]

    plan = [("r065", "linear", fit_q, Xlin, 341204),
            ("r066", "gbq", ml1.fit_gb_quant, X, 550058),
            ("r067", "lingb", fit_lingb, X, 550061)]
    res = {}
    rules = {}
    ps = []
    ids = []
    for eid, name, fn, XX, seed in plan:
        print("fit", eid, name, flush=True)
        q = rolling_gap(fn, y, XX, fin)
        p = C.pct_rank_prev(q)
        idx, ym, rm, rds = C.window(month, p, rm_all, rd_all, start_k=C.START_K)
        r = C.evaluate(idx, ym, rm, rds, p, C.linear(), block=60, reps=2000, seed=seed)
        r["model"] = name
        r["gap_months"] = GAP
        r["min_train"] = MIN_TRAIN
        res[eid] = r
        ids.append(eid)
        ps.append(r["boot"]["p"])
        w = C.weights(idx, p, C.linear())
        rd = np.mean(np.vstack(rds), axis=0)
        rr, _, _ = C.accounts(w, rm, rd)
        rules[eid] = rr

    order = np.argsort(ps)
    m = len(ps)
    adj = np.empty(m)
    run = 0.0
    for rank, j in enumerate(order):
        run = max(run, (m - rank) * ps[j])
        adj[j] = min(1.0, run)
    for j, eid in enumerate(ids):
        res[eid]["holm"] = {"m": m, "p_adj": float(adj[j]), "first_threshold": 0.05 / m}

    R = np.column_stack([rules[k] for k in ids])
    ev = np.clip(np.linalg.eigvalsh(np.corrcoef(R.T)), 1e-12, None)
    ess1 = float(ev.sum() ** 2 / (ev ** 2).sum())
    off = np.corrcoef(R.T)[~np.eye(3, dtype=bool)]
    rho = float(off.mean())
    ess2 = float(1.0 + 2.0 * (1.0 - rho))
    summary = {"experiments": ids, "p": [float(v) for v in ps],
               "holm_p_adj": [float(v) for v in adj],
               "ess_eigen": ess1, "ess_avgcorr": ess2, "mean_corr": rho,
               "window_start": res[ids[0]]["window_start"],
               "window_end": res[ids[0]]["window_end"],
               "n_months": res[ids[0]]["n_months"]}
    os.makedirs(os.path.join(ROOT, "log", "recession-bot"), exist_ok=True)
    with open(os.path.join(ROOT, "log", "recession-bot", "gap12_r065_r067.json"), "w", encoding="utf-8") as fh:
        json.dump({"summary": summary, "results": res}, fh, indent=2, ensure_ascii=False)
    for eid in ids:
        os.makedirs(os.path.join(ROOT, "projects", "recession", "experiments", eid), exist_ok=True)
        C.save(eid, res[eid])
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
