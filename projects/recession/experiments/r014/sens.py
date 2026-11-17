"""r014 §4 민감도(판정 밖): 계좌 수준, 이평선 기간, r010 재시작 규약.

출력: sens.json
"""
import json

import numpy as np

import holdout as H


def ma_signal(price, span):
    n = len(price)
    ma = np.full(n, np.nan)
    for i in range(span - 1, n):
        ma[i] = price[i - span + 1:i + 1].mean()
    f = np.full(n, np.nan)
    ok = ~np.isnan(ma)
    f[ok] = 100.0 * np.log(price[ok] / ma[ok])
    return f


def weights_restart(f, hold=12):
    """r010 규약: 현금 중 재이탈하면 시계 재시작."""
    n = len(f)
    w = np.ones(n)
    for i in H.events(f):
        w[i + 1:i + 1 + hold] = 0.0
    return w


def acct(ser, w, idx):
    x = ser["x"][idx]
    r = w[idx] * x
    return {"cagr": H.cagr(r), "mdd": H.mdd(r), "sr": H.sharpe(r),
            "cash": float(1.0 - w[idx].mean())}


def main():
    sers = H.load_all()
    rows, var, acct_rows = [], {}, []
    for ser in sers:
        f = H.signal(ser["price"])
        idx = np.arange(H.start_index(ser), len(ser["price"]))
        w_ma = H.weights(f, "MA")
        w_fx = H.weights(f, "FIX12")
        rows.append({"code": ser["code"], "name": ser["name"],
                     "D": H.delta(ser, w_ma, idx) - H.delta(ser, w_fx, idx)})
        acct_rows.append({"code": ser["code"], "name": ser["name"],
                          "B0": acct(ser, np.ones(len(f)), idx),
                          "MA": acct(ser, w_ma, idx),
                          "FIX12": acct(ser, w_fx, idx)})
        for span in (4, 6, 12):
            fs = ma_signal(ser["price"], span)
            ws = H.weights(fs, "MA")
            var.setdefault("MA%d" % span, []).append(
                H.delta(ser, ws, idx) - H.delta(ser, H.weights(fs, "FIX12"), idx))
        w_rs = weights_restart(f)
        var.setdefault("FIX12_restart(r010)", []).append(
            H.delta(ser, w_ma, idx) - H.delta(ser, w_rs, idx))

    out = {
        "pooled_D": float(np.mean([r["D"] for r in rows])),
        "variants": {k: float(np.mean(v)) for k, v in var.items()},
        "countries": rows,
        "account": acct_rows,
        "account_pooled": {
            "B0_cagr": float(np.mean([a["B0"]["cagr"] for a in acct_rows])),
            "MA_cagr": float(np.mean([a["MA"]["cagr"] for a in acct_rows])),
            "FIX12_cagr": float(np.mean([a["FIX12"]["cagr"] for a in acct_rows])),
            "B0_mdd": float(np.mean([a["B0"]["mdd"] for a in acct_rows])),
            "MA_mdd": float(np.mean([a["MA"]["mdd"] for a in acct_rows])),
            "FIX12_mdd": float(np.mean([a["FIX12"]["mdd"] for a in acct_rows])),
            "B0_sr": float(np.mean([a["B0"]["sr"] for a in acct_rows])),
            "MA_sr": float(np.mean([a["MA"]["sr"] for a in acct_rows])),
            "FIX12_sr": float(np.mean([a["FIX12"]["sr"] for a in acct_rows])),
        },
        "n_positive_D": int(sum(1 for r in rows if r["D"] > 0)),
        "n_countries": len(rows),
    }
    with open("sens.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("pooled D %+.3f  positive %d/%d" % (out["pooled_D"], out["n_positive_D"],
                                              out["n_countries"]))
    for k, v in out["variants"].items():
        print("  %-22s %+.3f" % (k, v))
    ap = out["account_pooled"]
    print("  account CAGR B0 %.2f  MA %.2f  FIX12 %.2f" % (ap["B0_cagr"], ap["MA_cagr"],
                                                           ap["FIX12_cagr"]))
    print("  account MDD  B0 %.1f  MA %.1f  FIX12 %.1f" % (ap["B0_mdd"], ap["MA_mdd"],
                                                          ap["FIX12_mdd"]))
    print("  account SR   B0 %.3f  MA %.3f  FIX12 %.3f" % (ap["B0_sr"], ap["MA_sr"],
                                                          ap["FIX12_sr"]))


if __name__ == "__main__":
    main()
