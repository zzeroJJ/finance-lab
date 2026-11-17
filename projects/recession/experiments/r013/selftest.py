"""r013 자기검정: 위양성률과 검출력.

사전등록 projects/recession/prereg.md ## r013 §6.
- 위양성: FIX12 마스크를 12개월 블록으로 무작위 재배치한 세상에서 D 를 같은 귀무로 계산,
  300회. 명목 .05 에서 .02~.08 이면 통과.
- 검출력: 사전등록이 고정한 방향(D<0)이 참인 세상을 만든다. 현금 달의 x 를 |D_obs| 만큼 올려
  "청산이 반등을 놓친" 세상으로 바꾸고, p(D<0) < .05 비율 300회. .80 미만이면
  "배제하지 못한다".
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
HALF_SHIFTS = 200


def block_shuffle(w, rng, block=12):
    n = len(w)
    nb = n // block
    order = rng.permutation(nb)
    out = np.ones(n)
    for j, src in enumerate(order):
        out[j * block:(j + 1) * block] = w[src * block:(src + 1) * block]
    out[nb * block:] = w[nb * block:]
    return out


def step_shift(shifts):
    if len(shifts) <= HALF_SHIFTS:
        return shifts
    k = len(shifts) // HALF_SHIFTS
    return shifts[::k]


def prep():
    sers = R.load_all()
    rows = []
    for ser in sers:
        f = R.signal(ser["price"])
        idx = np.arange(R.START, len(ser["price"]))
        rows.append({"ser": ser, "idx": idx,
                     "w": {m: R.weights(f, m) for m in ("MA", "FIX12")}})
    T = min(len(r["idx"]) for r in rows[1:])
    return rows, step_shift(list(range(1, T - 12 + 1)))


def diff_rows(rows):
    return float(np.mean([R.delta(r["ser"], r["w"]["MA"], r["idx"])
                          - R.delta(r["ser"], r["w"]["FIX12"], r["idx"]) for r in rows]))


def null_of(rows, shifts):
    out = []
    for s in shifts:
        vals = []
        for r in rows:
            idx = r["idx"]
            x = r["ser"]["x"][idx]
            dm = 12.0 * float(np.mean((np.roll(r["w"]["MA"], s)[idx] - r["w"]["MA"][idx].mean()) * x))
            df = 12.0 * float(np.mean((np.roll(r["w"]["FIX12"], s)[idx] - r["w"]["FIX12"][idx].mean()) * x))
            vals.append(dm - df)
        out.append(float(np.mean(vals)))
    return np.array(out)


def main():
    rows, shifts = prep()
    intl = rows[1:]
    rng = np.random.default_rng(SEED)
    obs = diff_rows(intl)
    null = null_of(intl, shifts)
    p_obs = R.pval(null, obs, "<")

    fp = 0
    for _ in range(REPS_FP):
        sub = []
        for r in intl:
            w = dict(r["w"])
            w["FIX12"] = block_shuffle(r["w"]["FIX12"], rng)
            sub.append({"ser": r["ser"], "idx": r["idx"], "w": w})
        if R.pval(null_of(sub, shifts), diff_rows(sub), "<") < ALPHA:
            fp += 1
    fp_rate = fp / float(REPS_FP)

    sig = abs(obs)
    hit = 0
    for _ in range(REPS_PW):
        sub = []
        for r in intl:
            ser = dict(r["ser"])
            ser["x"] = ser["x"] + sig * (1.0 - r["w"]["MA"])  # 현금 달의 반등을 놓친다
            sub.append({"ser": ser, "idx": r["idx"], "w": r["w"]})
        if R.pval(null_of(sub, shifts), diff_rows(sub), "<") < ALPHA:
            hit += 1
    power = hit / float(REPS_PW)

    out = {"alpha": ALPHA, "reps_fp": REPS_FP, "reps_pw": REPS_PW,
           "shifts_used": len(shifts), "obs_D": obs, "p_obs": p_obs,
           "fp_rate": fp_rate, "fp_ok": bool(0.02 <= fp_rate <= 0.08),
           "injected_D_direction": "D<0 (사전등록 방향)", "injected_size": sig,
           "power": power, "power_ok": bool(power >= 0.80)}
    with open("selftest.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    for k, v in out.items():
        print("%-22s %s" % (k, v))


if __name__ == "__main__":
    main()
