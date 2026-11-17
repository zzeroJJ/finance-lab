"""r013 자기검정: 위양성률과 검출력.

사전등록 projects/recession/prereg.md ## r013 §6.
- 위양성: FIX12 마스크를 12개월 블록으로 무작위 재배치한 세상에서 D 를 같은 귀무로 계산,
  300회. 명목 .05 에서 .02~.08 이면 통과.
- 검출력: 표본에서 관측한 |D| 만큼 MA 쪽 x 를 올린(내린) 세상에서 p<.05 비율 300회.
  .80 미만이면 "배제하지 못한다".
출력: selftest.json
"""
import json

import numpy as np

import reentry as R
import run as RUN

REPS_FP = 300
REPS_PW = 300
ALPHA = 0.05
SEED = 20261217


def block_shuffle(w, rng, block=12):
    n = len(w)
    nb = n // block
    order = rng.permutation(nb)
    out = np.ones(n)
    for j, src in enumerate(order):
        out[j * block:(j + 1) * block] = w[src * block:(src + 1) * block]
    out[nb * block:] = w[nb * block:]
    return out


def prep():
    sers = R.load_all()
    rows = []
    for ser in sers:
        f = R.signal(ser["price"])
        idx = np.arange(R.START, len(ser["price"]))
        rows.append({"ser": ser, "idx": idx,
                     "w": {m: R.weights(f, m) for m in ("MA", "FIX12")}})
    T = min(len(r["idx"]) for r in rows[1:])
    return rows, list(range(1, T - 12 + 1))


def diff_of(rows, shifts, ma_key="MA", fx_key="FIX12"):
    return RUN.null_diff([dict(idx=r["idx"], ser=r["ser"], w={ma_key: r["w"][ma_key],
                                                              fx_key: r["w"][fx_key]})
                          for r in rows], shifts)


def main():
    rows, shifts = prep()
    intl = rows[1:]
    rng = np.random.default_rng(SEED)
    obs = RUN.pooled_diff([{"delta": {"MA": R.delta(r["ser"], r["w"]["MA"], r["idx"]),
                                      "FIX12": R.delta(r["ser"], r["w"]["FIX12"], r["idx"])}}
                           for r in intl])
    base = diff_of(intl, shifts)
    p_obs = R.pval(base, obs, "<")

    fp = 0
    for _ in range(REPS_FP):
        sub = []
        for r in intl:
            w = dict(r["w"])
            w["FIX12"] = block_shuffle(r["w"]["FIX12"], rng)
            sub.append({"idx": r["idx"], "ser": r["ser"], "w": w})
        null = diff_of(sub, shifts[: max(50, len(shifts) // 2)])
        o = RUN.pooled_diff([{"delta": {"MA": R.delta(r["ser"], r["w"]["MA"], r["idx"]),
                                        "FIX12": R.delta(r["ser"], r["w"]["FIX12"], r["idx"])}}
                             for r in sub])
        if R.pval(null, o, "<") < ALPHA:
            fp += 1
    fp_rate = fp / float(REPS_FP)

    sig = abs(obs)
    hit = 0
    for _ in range(REPS_PW):
        sub = []
        for r in intl:
            ser = dict(r["ser"])
            x = ser["x"].copy()
            if obs < 0:
                x = x + sig * (1.0 - r["w"]["MA"])
            else:
                x = x - sig * (1.0 - r["w"]["MA"])
            ser["x"] = x
            sub.append({"idx": r["idx"], "ser": ser, "w": r["w"]})
        null = diff_of(sub, shifts[: max(50, len(shifts) // 2)])
        o = RUN.pooled_diff([{"delta": {"MA": R.delta(r["ser"], r["w"]["MA"], r["idx"]),
                                        "FIX12": R.delta(r["ser"], r["w"]["FIX12"], r["idx"])}}
                             for r in sub])
        if R.pval(null, o, "<") < ALPHA:
            hit += 1
    power = hit / float(REPS_PW)

    out = {"alpha": ALPHA, "reps_fp": REPS_FP, "reps_pw": REPS_PW,
           "obs_D": obs, "p_obs": p_obs,
           "fp_rate": fp_rate, "fp_ok": bool(0.02 <= fp_rate <= 0.08),
           "injected": sig, "power": power, "power_ok": bool(power >= 0.80)}
    with open("selftest.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    for k, v in out.items():
        print("%-12s %s" % (k, v))


if __name__ == "__main__":
    main()
