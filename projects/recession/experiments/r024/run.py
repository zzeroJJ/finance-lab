"""r024: CAPE(10년 조정 배당수익률의 역수 근사) 조건화 — 월별 계좌 판정.

사전등록 projects/recession/prereg.md ## r024.
f_t = CAPE_t. z_t = 직전 60개월 표준화. w_{t+1} = clip(1 - z_t/2, 0, 1).
자료: shiller_ie_data_monthly.csv 의 cape, 시장 수익은 F-F 총수익(1926-07~).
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
START = 1926 * 12 + 6


def build():
    sh = L.load_shiller()
    ser = L.ff_ser(START, 2026 * 12 + 9)
    cape = L.align(ser, {k: v["cape"] for k, v in sh.items()})
    z = L.trailing_z(cape)
    w = L.weights_from_z(z)
    return ser, cape, z, w


def main():
    ser, cape, z, w = build()
    first = 60
    sl = {k: v[first:] for k, v in ser.items()}
    ws, zs, cv = w[first:], z[first:], cape[first:]
    res = L.judge(sl, ws, BLOCK, blocks_alt=(36, 120))
    res["signal"] = {"name": "CAPE", "mean": float(np.nanmean(cv)),
                     "sd": float(np.nanstd(cv, ddof=1)),
                     "min": float(np.nanmin(cv)), "max": float(np.nanmax(cv)),
                     "exposure_mean": float(ws.mean()), "exposure_min": float(ws.min())}
    x = sl["x"]
    vol = np.full(len(x), np.nan)
    for i in range(12, len(x)):
        vol[i] = np.std(x[i - 12:i], ddof=1)
    pred12 = L.predictive(sl, zs, [vol, sl["cash"]], horizon=12, lag=12)
    pred60 = L.predictive(sl, zs, [vol, sl["cash"]], horizon=60, lag=24)
    res["predictive_descriptive"] = {"h12": pred12, "h60": pred60}
    # 반쪽 노출: 규칙이 실제로 얼마나 자주 현금에 있었는지
    res["exposure_share_below_1"] = float((ws < 1.0).mean())
    with open(os.path.join(HERE, "result.json"), "w") as fh:
        json.dump(res, fh, indent=2, ensure_ascii=False)
    print(json.dumps({k: res[k] for k in ("window", "n", "dsr", "q05", "q95", "p",
                                          "mdd", "mdd_b0", "cost_cagr", "conditions",
                                          "verdict")}, indent=1, ensure_ascii=False))
    print("pred h12 inc %.4f p %.4f | h60 inc %.4f p %.4f"
          % (pred12["inc_r2"], pred12["p_shift"], pred60["inc_r2"], pred60["p_shift"]))


if __name__ == "__main__":
    main()
