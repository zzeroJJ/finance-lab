"""r175 §7 자기검정: 위양성(표적 블록 재배치 40세계)과 주입 검출."""
import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


RUN = load("r175run", os.path.join(HERE, "run.py"))
B = RUN.B
BLOCK = RUN.BLOCK


def data():
    d, dU, dIP, _, _ = RUN.R174RUN.build()
    month = d["month"]
    cols = [d["y"], d["vol12"], d["ddpeak"], d["spread"], d["cape"],
            d["dunemp"], d["ipyoy"], dU, dIP]
    ok = np.isfinite(np.column_stack(cols)).all(1)
    idx = np.flatnonzero(ok)
    one = np.ones((len(idx), 1))
    X1 = np.column_stack([one, d["vol12"][idx], d["ddpeak"][idx]])
    add = np.column_stack([d["spread"][idx], d["cape"][idx], dU[idx], dIP[idx]])
    k0, k1 = RUN.R174RUN.mk(RUN.ORIGIN_START), RUN.R174RUN.mk(RUN.ORIGIN_END)
    mi = month[idx]
    origins = [i for i in range(len(idx)) if k0 <= mi[i] <= k1 and i >= RUN.R174RUN.MIN_TRAIN]
    return d["y"][idx], X1, add, origins


def judge(y, X1, add, origins, seed):
    L1 = RUN.loss_path(y, X1, None, origins)
    f_obs = RUN.f_of(RUN.loss_path(y, X1, add, origins), L1)
    rng = np.random.default_rng(seed)
    null = np.empty(B)
    for r in range(B):
        pm = RUN.block_perm_rows(len(add), BLOCK, rng)
        null[r] = RUN.f_of(RUN.loss_path(y, X1, add[pm], origins), L1)
    p = float((1.0 + np.sum(null >= f_obs)) / (B + 1.0))
    return f_obs, p


def main():
    y, X1, add, origins = data()
    fp = []
    for w in range(40):
        rng = np.random.default_rng(175100 + w)
        pm = RUN.block_perm_rows(len(y), BLOCK, rng)
        _, p = judge(y[pm], X1, add, origins, 175300 + w)
        fp.append(p)
        print("world", w, "p", round(p, 4), flush=True)
    fp = np.array(fp)
    det = {}
    for inj in (0.10, 0.20):
        _, p = judge(y + inj, X1, add, origins, 175500 + int(inj * 100))
        det[str(inj)] = {"p": p}
        print("inject", inj, "p", round(p, 4), flush=True)
    out = {
        "experiment": "r175",
        "fpr_rates": [float(np.mean(fp < a)) for a in (.01, .05, .10)],
        "n_worlds": 40,
        "p_values": [float(v) for v in fp],
        "detection": det,
        "repro_f_obs": float(RUN.f_of(
            RUN.loss_path(y, X1, add, origins), RUN.loss_path(y, X1, None, origins))),
    }
    with open(os.path.join(HERE, "selftest.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
