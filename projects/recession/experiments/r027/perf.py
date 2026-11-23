"""r027 부록: 판정 창(1949-02~2025-09)에서 네 계좌의 성과. 판정 아님, 표기용."""
import json
import os
import sys

import numpy as np

HERE = "/home/rakazo/bots/cmwc4anx8tzpr80diwjofm5nm/finance-lab/projects/recession/experiments/r027"
sys.path.insert(0, HERE)
import run as R  # noqa: E402

D = R.D
LO, HI = 1949 * 12 + 1, 2026 * 12 + 9


def stats(r):
    c = np.cumprod(1.0 + r / 100.0)
    mdd = float((c / np.maximum.accumulate(c) - 1.0).min() * 100.0)
    n = len(r)
    cagr = float((c[-1] ** (12.0 / n) - 1.0) * 100.0)
    sd = r.std(ddof=1)
    return {"cagr": cagr, "mdd": mdd, "vol": float(sd), "sr": float(np.sqrt(12.0) * r.mean() / sd)}


def main():
    us = D.load_us()
    idx = D.seg_idx(us, LO, HI)
    f = D.signal(us["price"])
    w = D.weights(f)
    out = {"window_start": D.ym_str(int(us["month"][idx[0]])),
           "window_end": D.ym_str(int(us["month"][idx[-1]])),
           "n_months": int(len(idx))}
    b0 = us["cash"][idx] + us["x"][idx]
    out["B0"] = stats(b0)
    out["rule_ma10"] = stats(D.rseries(us, w, idx))
    for c in (0.683, 0.385):
        out["c_%.3f" % c] = stats(np.full(len(idx), c) * us["x"][idx] + us["cash"][idx])
    with open(os.path.join(HERE, "perf.json"), "w") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    print(json.dumps(out, indent=2, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
