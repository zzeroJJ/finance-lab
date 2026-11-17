"""r016 자기검정: 위양성률과 검출력.

사전등록 projects/recession/prereg.md ## r016 §4.
- 위양성: 보유 마스크 w 를 12개월 블록으로 무작위 재배치한 세상 300회. 각 세상에서 같은
  부트스트랩(400회)으로 p 를 계산하고, p<.05 이고 DeltaSR>0 인 비율을 센다.
- 검출력: 관측 DeltaSR 만큼 현금 달의 x 를 내린 세상 300회에서 같은 p<.05 비율.
출력: selftest.json
"""
import json

import numpy as np

import decade as D

REPS = 300
BOOT = 400
ALPHA = 0.05
SEED = 20261217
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


def p_of(ser, w, idx, rng):
    boot = D.block_bootstrap(ser, w, idx, reps=BOOT, block=BLOCK,
                             seed=int(rng.integers(1, 10 ** 6)))
    p = float((1 + int((boot <= 0.0).sum())) / (len(boot) + 1))
    return p, D.delta_sr(ser, w, idx)["dsr"]


def main():
    ser = D.load_us()
    f = D.signal(ser["price"])
    w0 = D.weights(f)
    full = D.seg_idx(ser, 0, 9999 * 12)
    obs = D.delta_sr(ser, w0, full)["dsr"]
    rng = np.random.default_rng(SEED)

    hits = 0
    dsrs = []
    for k in range(REPS):
        w = block_shuffle(w0, rng)
        p, d = p_of(ser, w, full, rng)
        dsrs.append(d)
        if p < ALPHA and d > 0:
            hits += 1
    fp = hits / float(REPS)

    sig = abs(obs)
    hits2 = 0
    for k in range(REPS):
        s2 = dict(ser)
        s2["x"] = ser["x"] + sig * (1.0 - w0)
        p, d = p_of(s2, w0, full, rng)
        if p < ALPHA and d > 0:
            hits2 += 1
    power = hits2 / float(REPS)

    out = {"obs_dsr": obs, "fp_rate": fp, "fp_ok": bool(0.02 <= fp <= 0.08),
           "null_dsr_mean": float(np.mean(dsrs)),
           "null_dsr_sd": float(np.std(dsrs, ddof=1)),
           "inject_size": sig, "power": power, "power_ok": bool(power >= 0.80),
           "reps": REPS, "boot": BOOT}
    with open("selftest.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    for k, v in out.items():
        print("%-16s %s" % (k, v))


if __name__ == "__main__":
    main()
