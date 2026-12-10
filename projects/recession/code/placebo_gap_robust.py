"""r192 강건성 (판정 밖). 사전등록 §4."""
import sys
import os

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import placebo_gap as PG  # noqa: E402

data = PG.build()
out = {}
for tag, A in data.items():
    rows = {}
    w = A["w"]
    base = (A["x"] > -1e9)
    variants = {}
    for blk in (12, 36, 60):
        variants["block%d" % blk] = dict(block=blk, cost=PG.COST)
    for cst in (0.0, 0.25, 0.50):
        variants["cost%.2f" % cst] = dict(block=PG.BLK, cost=cst)
    for cst in (0.0, 0.25, 0.50):
        variants["cost%.2f" % cst] = dict(block=PG.BLK, cost=cst)
    for rfv in (0.0, 2.0, 4.0):
        variants["rf%.1f" % rfv] = dict(block=PG.BLK, cost=PG.COST, rf=rfv)
    for name, v in variants.items():
        A2 = dict(A)
        if "rf" in v:
            A2["rf"] = np.full_like(A["rf"], v["rf"] / 12.0)
        rng = np.random.default_rng(PG.ROWS[tag]["seed"])
        P = PG.block_shuffle_placebos(w, rng, blk=v["block"])
        cs, mdds, _ = PG.pick_c_multi(A2, w[None, :])
        cstar = float(cs[0])
        r_r = PG.acc_rule_multi(A2, w[None, :], cost=v["cost"])[0]
        rc_r = PG.acc_c(A2, cstar)
        f = float(PG.cagr_rows(r_r[None, :])[0] - PG.cagr_rows(rc_r[None, :])[0])
        R_P = PG.acc_rule_multi(A2, P, cost=v["cost"])
        csP, _, _ = PG.pick_c_multi(A2, P)
        RC_P = A2["rf"][None, :] + csP[:, None] * (A2["x"] - A2["rf"])[None, :]
        gP = PG.cagr_rows(R_P) - PG.cagr_rows(RC_P)
        d = float(f - gP.mean())
        p = float((1 + int((gP >= f).sum())) / (PG.NPLC + 1))
        rows[name] = dict(f=f, d=d, p_perm=p, gap_mean=float(gP.mean()), c=cstar)
    out[tag] = rows

# 부분표본·연대 (기본 설정)
sub = {}
for tag, A in data.items():
    w = A["w"]
    n = len(w)
    rng = np.random.default_rng(PG.ROWS[tag]["seed"])
    P = PG.block_shuffle_placebos(w, rng)
    gapP, _, _ = PG.gaps_for(A, P)
    base = float(PG.gaps_for(A, w[None, :])[0][0] - gapP.mean())
    entry = {"base": base}
    # 2008-09 제외
    yrs = np.array([m // 12 for m in A["month"]])
    mons = np.array([m % 12 + 1 for m in A["month"]])
    drop = ~((yrs == 2008) | (yrs == 2009))
    for name, mask in (("ex2008_09", drop), ("post2010", A["month"] >= 2010 * 12)):
        Am = {k: (v[mask] if isinstance(v, np.ndarray) else v) for k, v in A.items()}
        fh = float(PG.gaps_for(Am, w[mask][None, :])[0][0])
        gh, _, _ = PG.gaps_for(Am, P[:, mask])
        entry[name] = fh - float(gh.mean())
    # 10년 단위
    dec = {}
    for y0 in (1990, 2000, 2010, 2020):
        msk = (A["month"] >= y0 * 12) & (A["month"] < (y0 + 10) * 12)
        if msk.sum() < 24:
            continue
        Am = {k: (v[msk] if isinstance(v, np.ndarray) else v) for k, v in A.items()}
        fh = float(PG.gaps_for(Am, w[msk][None, :])[0][0])
        gh, _, _ = PG.gaps_for(Am, P[:, msk])
        dec["%ds" % y0] = fh - float(gh.mean())
    entry["decades"] = dec
    sub[tag] = entry

for tag in out:
    print(tag, {k: {kk: round(vv, 4) for kk, vv in v.items()} for k, v in out[tag].items()})
print("SUB", {t: {k: (round(v, 4) if isinstance(v, float) else {kk: round(vv, 4) for kk, vv in v.items()}) for k, v in s.items()} for t, s in sub.items()})
import json
with open(os.path.join(PG.ROOT, "log", "recession-bot", "placebo_gap_r192_robust.json"), "w", encoding="utf-8") as fh:
    json.dump(dict(variants=out, subsample=sub), fh, ensure_ascii=False, indent=1)
