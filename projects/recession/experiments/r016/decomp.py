"""r016 §5 사후 분해(판정 밖): DeltaSR 이 평균 타이밍에서 오는가 변동성 타이밍에서 오는가.

1990~2026 구간에서 (1) 블록 재배치 귀무 300회로 DeltaSR 의 p, (2) 평균 몫과 변동성 몫 분해,
(3) 노출만 맞춘 계좌(규칙 수익률을 현금 달에 xbar 를 넣어 만든 반사실) 비교.
출력: decomp.json
"""
import json

import numpy as np

import decade as D

REPS = 300
BLOCK = 12


def block_shuffle(w, rng, block=BLOCK):
    n = len(w)
    nb = n // block
    order = rng.permutation(nb)
    out = np.ones(n)
    for j, src in enumerate(order):
        out[j * block:(j + 1) * block] = w[src * block:(src + 1) * block]
    out[nb * block:] = w[nb * block:]
    return out


def parts(ser, w, idx, cost=D.COST):
    r = D.rseries(ser, w, idx, cost)
    b = ser["cash"][idx] + ser["x"][idx]
    x = ser["x"][idx]
    ww = w[idx]
    xbar = x.mean()
    r_meanfix = D.rseries(ser, w, idx, cost) + ww * (xbar - x) * 0.0
    # 평균 타이밍 몫: 현금 달의 x 를 표본 평균으로 바꾼 반사실과의 차이
    cash_drag = 12.0 * float((ww * (x - xbar)).mean())
    sr_r, sr_b = D.sharpe(r), D.sharpe(b)
    return {"sr": sr_r, "sr_b0": sr_b, "dsr": sr_r - sr_b,
            "mean_part_dsr": 12.0 * float((ww * (x - xbar)).mean()),
            "sd_rule": float(r.std(ddof=1)), "sd_b0": float(b.std(ddof=1)),
            "mean_rule": float(r.mean()), "mean_b0": float(b.mean()),
            "cash": float(1.0 - ww.mean()),
            "mean_cash_months_x": float(x[ww < 0.5].mean()) if (ww < 0.5).sum() else float("nan"),
            "mean_invested_months_x": float(x[ww > 0.5].mean()) if (ww > 0.5).sum() else float("nan"),
            "sd_invested_months_x": float(x[ww > 0.5].std(ddof=1)),
            "sd_cash_months_x": float(x[ww < 0.5].std(ddof=1)) if (ww < 0.5).sum() > 2 else float("nan")}


def main():
    ser = D.load_us()
    f = D.signal(ser["price"])
    w0 = D.weights(f)
    out = {}
    rng = np.random.default_rng(20261217)
    for lo, hi, nm in D.SEGMENTS:
        idx = D.seg_idx(ser, lo, hi)
        if len(idx) < 24:
            continue
        p = parts(ser, w0, idx)
        null = np.array([D.delta_sr(ser, block_shuffle(w0, rng), idx)["dsr"]
                         for _ in range(REPS)])
        p["null_mean"] = float(null.mean())
        p["null_sd"] = float(null.std(ddof=1))
        p["p_ge"] = float((1 + int((null >= p["dsr"]).sum())) / (len(null) + 1))
        out[nm] = p
    with open("decomp.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    for nm, p in out.items():
        print("%-9s dSR %+.3f  null %.3f(sd %.3f) p %.4f | sd %.2f/%.2f mean %.2f/%.2f "
              "| x 현금달 %+.2f 투자달 %+.2f sd %.2f/%.2f"
              % (nm, p["dsr"], p["null_mean"], p["null_sd"], p["p_ge"],
                 p["sd_rule"], p["sd_b0"], p["mean_rule"], p["mean_b0"],
                 p["mean_cash_months_x"], p["mean_invested_months_x"],
                 p["sd_cash_months_x"], p["sd_invested_months_x"]))


if __name__ == "__main__":
    main()
