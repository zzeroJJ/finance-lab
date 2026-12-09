"""e465 §5 강건성 (등급에 안 씀): top K 5·15, 비용 0·10bp, 해별·반쪽 세부."""
import sys, json, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
spec = importlib.util.spec_from_file_location("e465d", D / "driver.py")
E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)
B458 = E.B458

dates_i, r, m9, rfb, sha, miss = B458.build()
r0 = r / 1e4
U = E.universe(dates_i, r0)
names = E.pool_names(U)
M = np.stack([U[n][0] for n in names])
cumr, cann, Stot = E.prep(names, M, r)
d64 = dates_i.astype("datetime64[D]")
yb, yr = E.year_bounds(d64, E.Y0, E.Y1)
start_idx = int(np.flatnonzero(d64 >= np.datetime64("1990-01-01", "D"))[0])
win = d64 >= np.datetime64("1990-01-01", "D")
d_w, r_w, rfb_w = d64[win], r[win], rfb[win]
yrs = E.yrs_of(d_w)
yr_win = yr[win]
out = {"robust": []}


def run(K, cost, seed, B=500):
    E.K = K
    Ub, picks = E.build_book(d64, r, U, names, M, cumr, cann, Stot, yb, start_idx)
    u_w = Ub[win]
    g, _ = B458.gross(r_w, u_w, rfb_w, cost)
    cg = E.cagr(g, yrs)
    book_by = {y: int(((yr_win == y) & u_w).sum()) for y in yb}
    outs = {y: np.flatnonzero((yr_win == y) & ~u_w) for y in yb}
    rng = np.random.default_rng(seed)
    cgp = np.empty(B)
    for b in range(B):
        pm = np.zeros(len(d_w), bool)
        for y in yb:
            k = book_by[y]
            if k:
                pm[rng.choice(outs[y], size=k, replace=False)] = True
        cgp[b] = E.cagr(B458.gross(r_w, pm, rfb_w, cost)[0], yrs)
    return dict(K=K, cost=cost, cagr=cg, mdd=E.mdd(g), exposure=float(u_w.mean()),
                f=(cg - float(np.median(cgp))) * 100.0,
                p=float(np.mean(cgp >= cg)),
                n_masks=len(set().union(*[set(v) for v in picks.values()])))


for K, cost in ((5, 2.0), (15, 2.0), (9, 0.0), (9, 10.0)):
    out["robust"].append(run(K, cost, 465100 + K * 10 + int(cost)))

E.K = 9
Ub, picks = E.build_book(d64, r, U, names, M, cumr, cann, Stot, yb, start_idx)
u_w = Ub[win]
h1 = d_w < np.datetime64(E.HALF, "D")
out["halves"] = dict(
    h1=dict(days=int(h1.sum()), cagr=E.cagr(r_w[h1], E.yrs_of(d_w[h1])),
            mdd=E.mdd(r_w[h1]), expo=float(u_w[h1].mean()),
            book=float(np.sum(B458.gross(r_w[h1], u_w[h1], rfb_w[h1])[0] / 1e4))),
    h2=dict(days=int((~h1).sum()), cagr=E.cagr(r_w[~h1], E.yrs_of(d_w[~h1])),
            mdd=E.mdd(r_w[~h1]), expo=float(u_w[~h1].mean()),
            book=float(np.sum(B458.gross(r_w[~h1], u_w[~h1], rfb_w[~h1])[0] / 1e4))),
)
from collections import Counter
c = Counter()
for y, v in picks.items():
    for nm in v:
        c[nm] += 1
out["mask_counts"] = c.most_common()
out["picks_by_year"] = {str(k): v for k, v in picks.items()}
print(json.dumps(out, indent=1, ensure_ascii=False))
(D / "robust.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
