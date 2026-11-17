"""r012 자기검정: 위양성률과 검출력.

사전등록 projects/recession/prereg.md ## r012 §3-4.
- 위양성: w 를 12개월 블록으로 무작위 재배치한 세상에서 같은 원형 이동 귀무로 p 를 계산,
  300회. 명목 .0083 에서 .002~.02 면 통과.
- 검출력: 청산이 실제로 손실을 피한 세상(w=0 인 달의 x 를 d 만큼 내림)을 만들고 p 를 계산.
  d = 1·2·3 %p/월 세 크기에서 각 100회, 검출 비율. .80 미만이면 "배제하지 못한다".
출력: selftest.json
"""
import json

import numpy as np

import acct as A

THETA = A.THETA
REPS_FP = 300
REPS_PW = 100
ALPHA = 0.0083
SEED = 20261217
DELTAS = [1.0, 2.0, 3.0]


def block_shuffle(w, rng, block=12):
    n = len(w)
    nb = n // block
    order = rng.permutation(nb)
    out = np.ones(n)
    for j, src in enumerate(order):
        out[j * block:(j + 1) * block] = w[src * block:(src + 1) * block]
    out[nb * block:] = w[nb * block:]
    return out


def p_under(us, w, idx, shifts):
    _, null_hi = A.null_shifts(us, w, idx, shifts)
    obs = 12.0 * float(((w[idx] - 1.0) * us["x"][idx])[us["cash"][idx] >= A.HI_RATE].mean())
    return A.pval(null_hi, obs)


def main():
    rng = np.random.default_rng(SEED)
    us = A.load_us()
    f = A.signal(us["price"])
    w, _ = A.weights(f, THETA)
    idx = np.arange(A.START, len(w))
    S = len(idx) - 12
    shifts = list(range(1, S + 1))

    fp = np.array([p_under(us, block_shuffle(w, rng), idx, shifts) for _ in range(REPS_FP)])

    zero = np.flatnonzero(w == 0)
    power = {}
    for d in DELTAS:
        hits = 0
        for _ in range(REPS_PW):
            synth = dict(us)
            x = us["x"].copy()
            x[zero] = x[zero] - d
            synth["x"] = x
            if p_under(synth, w, idx, shifts) < ALPHA:
                hits += 1
        power["%g" % d] = hits / REPS_PW

    fp_rate = float((fp < ALPHA).mean())
    out = {
        "theta": THETA, "reps_fp": REPS_FP, "reps_power": REPS_PW,
        "alpha": ALPHA, "shifts": S, "zero_months": int(len(zero)),
        "fp_rate": fp_rate,
        "fp_q": {"q10": float(np.percentile(fp, 10)), "q50": float(np.percentile(fp, 50))},
        "power": power,
        "fp_ok": bool(0.002 <= fp_rate <= 0.02),
        "power_ok": bool(min(power.values()) >= 0.80),
    }
    with open("selftest.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    for k, v in out.items():
        print("%-14s %s" % (k, v))


if __name__ == "__main__":
    main()
