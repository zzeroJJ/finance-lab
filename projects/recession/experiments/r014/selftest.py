"""r014 자기검정: 위양성률과 검출력.

사전등록 projects/recession/prereg.md ## r014 §6.
- 위양성: FIX12 마스크를 12개월 블록으로 무작위 재배치한 세상에서 같은 귀무로 D 계산, 300회.
- 검출력: 사전등록 방향(D>0)이 참인 세상. 현금 달의 x 를 |D_obs| 만큼 내려 청산이 하락을
  피한 것으로 바꾸고 p 계산, 300회.
출력: selftest.json
"""
import json

import numpy as np

import holdout as H
import run as RUN

REPS_FP = 300
REPS_PW = 300
ALPHA = 0.05
SEED = 20261217
MAX_SHIFTS = 300


def block_shuffle(w, rng, block=12):
    n = len(w)
    nb = n // block
    order = rng.permutation(nb)
    out = np.ones(n)
    for j, src in enumerate(order):
        out[j * block:(j + 1) * block] = w[src * block:(src + 1) * block]
    out[nb * block:] = w[nb * block:]
    return out


def trim(shifts):
    if len(shifts) <= MAX_SHIFTS:
        return shifts
    step = len(shifts) / float(MAX_SHIFTS)
    return [shifts[int(i * step)] for i in range(MAX_SHIFTS)]


def null_of(rows, shifts):
    out = []
    for s in shifts:
        ds = []
        for r in rows:
            idx = r["idx"]
            x = r["ser"]["x"][idx]
            wm = np.roll(r["w"]["MA"], s)[idx]
            wf = np.roll(r["w"]["FIX12"], s)[idx]
            dm = 12.0 * float(np.mean((wm - wm.mean()) * x))
            df = 12.0 * float(np.mean((wf - wf.mean()) * x))
            ds.append(dm - df)
        out.append(float(np.mean(ds)))
    return np.array(out)


def prep():
    rows = []
    for ser in H.load_all():
        f = H.signal(ser["price"])
        idx = np.arange(H.start_index(ser), len(ser["price"]))
        wors = {m: H.weights(f, m) for m in H.MODES}
        rows.append({"ser": ser, "f": f, "idx": idx,
                     "w": wors, "D": H.delta(ser, wors["MA"], idx)
                     - H.delta(ser, wors["FIX12"], idx)})
    s_min = min(len(r["idx"]) - H.START - 1 for r in rows)
    return rows, trim(list(range(1, s_min + 1)))


def main():
    rng = np.random.default_rng(SEED)
    rows, shifts = prep()
    obs = float(np.mean([r["D"] for r in rows]))
    sig = abs(obs)

    fps = []
    for _ in range(REPS_FP):
        sub = []
        for r in rows:
            w2 = {m: r["w"][m].copy() for m in H.MODES}
            w2["FIX12"] = block_shuffle(r["w"]["FIX12"], rng)
            idx = r["idx"]
            d = H.delta(r["ser"], w2["MA"], idx) - H.delta(r["ser"], w2["FIX12"], idx)
            sub.append({"ser": r["ser"], "f": r["f"], "idx": idx, "w": w2, "D": d})
        o = float(np.mean([q["D"] for q in sub]))
        nl = null_of(sub, shifts[:120])
        fps.append(H.pval(nl, o, ">"))
    fp_rate = float((np.array(fps) < ALPHA).mean())

    pws = []
    for _ in range(REPS_PW):
        sub = []
        for r in rows:
            ser = {"code": r["ser"]["code"], "name": r["ser"]["name"],
                   "month": r["ser"]["month"], "price": r["ser"]["price"],
                   "x": r["ser"]["x"].copy()}
            ser["x"] = ser["x"] - sig * (1.0 - r["w"]["MA"])
            idx = r["idx"]
            d = H.delta(ser, r["w"]["MA"], idx) - H.delta(ser, r["w"]["FIX12"], idx)
            sub.append({"ser": ser, "f": r["f"], "idx": idx, "w": r["w"], "D": d})
        o = float(np.mean([q["D"] for q in sub]))
        nl = null_of(sub, shifts[:120])
        pws.append(H.pval(nl, o, ">"))
    power = float((np.array(pws) < ALPHA).mean())

    out = {"obs_D": obs, "injected_size": sig,
           "fp_rate": fp_rate, "fp_ok": bool(0.02 <= fp_rate <= 0.08),
           "power": power, "power_ok": bool(power >= 0.80),
           "alpha": ALPHA, "n_shifts": len(shifts)}
    with open("selftest.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    for k, v in out.items():
        print("%-14s %s" % (k, v))


if __name__ == "__main__":
    main()
