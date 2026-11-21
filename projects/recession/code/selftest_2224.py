"""r022·r023·r024 자기검정을 한 번에 돌린다. 각 실험 폴더의 selftest.json 에 쓴다."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "projects", "recession", "code"))
sys.path.insert(0, os.path.join(REPO, "projects", "recession", "experiments", "r016"))
sys.path.insert(0, os.path.join(REPO, "projects", "recession", "experiments", "r022"))
sys.path.insert(0, os.path.join(REPO, "projects", "recession", "experiments", "r023"))
sys.path.insert(0, os.path.join(REPO, "projects", "recession", "experiments", "r024"))

import lab3 as L  # noqa: E402
import decade as D  # noqa: E402
import importlib.util  # noqa: E402


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    reps, boot = 40, 250
    out = {}

    # r022
    ser = L.shiller_ser(1871 * 12 + 1, 1930 * 12)
    f = D.signal(ser["price"])
    w = D.weights(f)
    out["r022"] = L.selftest_A(ser, w, 36, reps=reps, boot=boot, seed=22001)

    # r023
    r23 = load("r023run", os.path.join(REPO, "projects/recession/experiments/r023/run.py"))
    ser23, _, _, w23 = r23.build()
    sl23 = {k: v[60:] for k, v in ser23.items()}
    out["r023"] = L.selftest_A(sl23, w23[60:], 60, reps=reps, boot=boot, seed=23001)

    # r024
    r24 = load("r024run", os.path.join(REPO, "projects/recession/experiments/r024/run.py"))
    ser24, _, _, w24 = r24.build()
    sl24 = {k: v[60:] for k, v in ser24.items()}
    out["r024"] = L.selftest_A(sl24, w24[60:], 60, reps=reps, boot=boot, seed=24001)

    for k, v in out.items():
        path = os.path.join(REPO, "projects/recession/experiments", k, "selftest.json")
        with open(path, "w") as fh:
            json.dump(v, fh, indent=2)
        print(k, json.dumps(v))


if __name__ == "__main__":
    main()
