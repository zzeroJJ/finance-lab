"""r174 자기검정: 위양성(블록 재배치 60회)과 r030 재현 확인.

사전등록 §7. 시드 174100~174159, B=500. 등급에 쓰지 않는다.
"""
import importlib.util
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("r174run", os.path.join(HERE, "run.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

BLOCK_Y = 18
DRAWS = 60
B = 500


def main():
    d = m.R27RUN.build()
    month = d["month"]
    dU, dIP = m.rt_series(month, m.month_end_day)
    y = d["y"]
    ok = np.isfinite(np.column_stack(
        [y, d["vol12"], d["ddpeak"], d["spread"], d["cape"], d["dunemp"], d["ipyoy"],
         dU, dIP])).all(1)
    idx = np.flatnonzero(ok)
    month_i = month[idx]
    y_i = y[idx]
    one = np.ones((len(idx), 1))
    X1 = np.column_stack([one, d["vol12"][idx], d["ddpeak"][idx]])
    X2 = np.column_stack([X1, d["spread"][idx], d["cape"][idx], dU[idx], dIP[idx]])
    k0, k1 = m.mk(m.ORIGIN_START), m.mk(m.ORIGIN_END)
    origins = [i for i in range(len(idx)) if k0 <= month_i[i] <= k1 and i >= m.MIN_TRAIN]

    hits, fs, l1s, l2s = 0, [], [], []
    for r in range(DRAWS):
        rng = np.random.default_rng(174100 + r)
        nb = int(np.ceil(len(y_i) / BLOCK_Y))
        order = rng.permutation(nb)
        pick = np.concatenate([np.arange(b * BLOCK_Y, min((b + 1) * BLOCK_Y, len(y_i)))
                               for b in order])[:len(y_i)]
        yperm = y_i[pick]
        L0, L1, L2, ys, q1, qs = m.losses(month_i, yperm, None, X1, {"rt": X2}, origins)
        f = float(1.0 - L2["rt"].mean() / L1.mean())
        p, _, _ = m.boot_p(L2["rt"], L1, reps=B, seed=174100 + r)
        fs.append(f)
        l1s.append(float(L1.mean()))
        l2s.append(float(L2["rt"].mean()))
        hits += int(p < .05)
    obs = 0.04641559214902791
    fs_a = np.array(fs)
    out = {"draws": DRAWS, "B": B, "block_y": BLOCK_Y,
           "frac_null_ge_observed": float(np.mean(fs_a >= obs)),
           "null_mean_loss_M1": float(np.mean(l1s)),
           "null_mean_loss_M2": float(np.mean(l2s)),
           "false_positive_rate": hits / DRAWS,
           "f_mean": float(np.mean(fs)), "f_q05": float(np.quantile(fs, .05)),
           "f_q95": float(np.quantile(fs, .95))}
    with open(os.path.join(HERE, "selftest.json"), "w") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
