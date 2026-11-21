"""r023: BAA-10Y 신용 스프레드에 비례한 노출 축소 — 월별 계좌 판정 (1926~2026).

사전등록 projects/recession/prereg.md ## r023.
f_t = BAA_t - GS10_t (월, %). z_t = 직전 60개월 표준화. w_{t+1} = clip(1 - z_t/2, 0, 1).
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "code"))
sys.path.insert(0, os.path.join(HERE, "..", "r016"))
import lab3 as L  # noqa: E402
import decade as D  # noqa: E402

BLOCK = 60
START = 1926 * 12 + 6   # 1926-07, F-F 시작


def build():
    sh = L.load_shiller()
    baa = L.load_series_1col("baa_fred.csv", "BAA")
    ser = L.ff_ser(START, 2026 * 12 + 9)
    gs = L.align(ser, {k: v["gs10"] for k, v in sh.items()})
    bb = L.align(ser, baa)
    spread = bb - gs
    z = L.trailing_z(spread)
    w = L.weights_from_z(z)
    return ser, spread, z, w


def main():
    ser, spread, z, w = build()
    # 판정 창: z 가 유효해진 뒤(60개월 + 1)부터
    first = 60
    sl = {k: v[first:] for k, v in ser.items()}
    ws = w[first:]
    zs = z[first:]
    sp = spread[first:]
    res = L.judge(sl, ws, BLOCK, blocks_alt=(36, 120))
    res["signal"] = {"name": "BAA-10Y", "mean": float(np.nanmean(sp)),
                     "sd": float(np.nanstd(sp, ddof=1)),
                     "exposure_mean": float(ws.mean()),
                     "exposure_min": float(ws.min())}
    # 서술: 예측력(판정 밖). 다음 12개월 최저점, 통제 = 직전 12개월 실현변동성 + 현금금리.
    x = sl["x"]
    vol = np.full(len(x), np.nan)
    for i in range(12, len(x)):
        vol[i] = np.std(x[i - 12:i], ddof=1)
    pred = L.predictive(sl, zs, [vol, sl["cash"]], horizon=12, lag=12)
    res["predictive_descriptive"] = pred
    with open(os.path.join(HERE, "result.json"), "w") as fh:
        json.dump(res, fh, indent=2, ensure_ascii=False)
    print(json.dumps({k: res[k] for k in ("window", "n", "dsr", "q05", "q95", "p",
                                          "mdd", "mdd_b0", "cost_cagr", "conditions",
                                          "verdict")}, indent=1, ensure_ascii=False))
    print("pred inc_r2 %.4f b %+.4f p %.4f" % (pred["inc_r2"], pred["b"], pred["p_shift"]))


if __name__ == "__main__":
    main()
