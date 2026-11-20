"""r021 사후 진단: 같은 창(1988-10~2026-09)에서 r019 자료(F-F 총수익 + 가격 신호)로 다시 잰다.

자료원 차이인지 창 차이인지 가르는 용도. 판정 밖(사후).
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "r016"))
import decade as D  # noqa: E402

LO = 1988 * 12 + 9
HI = 2026 * 12 + 8


def main():
    ser = D.load_us()
    f = D.signal(ser["price"])
    w = D.weights(f)
    idx = D.seg_idx(ser, LO, HI)
    d = D.delta_sr(ser, w, idx)
    boot = D.block_bootstrap(ser, w, idx, 2000, 36)
    q05 = float(np.percentile(boot, 5))
    q95 = float(np.percentile(boot, 95))
    p = float((1 + int((boot <= 0.0).sum())) / (len(boot) + 1))
    out = {"window": D.ym_str(ser["month"][idx[0]]) + "~" + D.ym_str(ser["month"][idx[-1]]),
           "n": int(len(idx)), "dsr": d["dsr"], "sr": d["sr"], "sr_b0": d["sr_b0"],
           "q05": q05, "q95": q95, "p": p,
           "cagr": d["cagr"], "cagr_b0": d["cagr_b0"],
           "cost_cagr": float(d["cagr_b0"] - d["cagr"]),
           "mdd": d["mdd"], "mdd_b0": d["mdd_b0"],
           "cash": d["cash"]}
    with open(os.path.join(HERE, "diag_postonly.json"), "w") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
