"""r011 자기검정: 위양성률과 검출력.

- 위양성: 규칙에 우위가 없는 세상(각국 w 를 12개월 블록으로 무작위 재배치)에서 같은
  귀무(공통 원형 이동)로 p 를 계산해 명목 .05 에서의 비율을 잰다.
- 검출력: 각국 w 를 오라클(관측된 0의 개수만큼 12개월 창을 수익 낮은 순으로 골라 0)로
  바꿔 검출률을 잰다.
출력: selftest.json
"""
import json

import numpy as np

import cond as C

THETA = 15.4
REPS = 300


def block_shuffle(w, block, rng):
    nz = np.where(w == 0.0)[0]
    if len(nz) == 0:
        return w.copy()
    nb = int(np.ceil(len(w) / block))
    pad = nb * block - len(w)
    wp = np.concatenate([w, np.ones(pad)])
    return wp.reshape(nb, block)[rng.permutation(nb)].reshape(-1)[:len(w)]


def oracle(ser, target_zeros):
    x = ser["x"]
    n = len(x)
    chosen = np.zeros(n, bool)
    cands = sorted((float(x[i:i + 12].sum()), i) for i in range(1, n - 11))
    for _, i in cands:
        if chosen[i:i + 12].any():
            continue
        chosen[i:i + 12] = True
        full = np.ones(n)
        full[chosen] = 0.0
        if int((full == 0).sum()) >= target_zeros:
            return full
    return np.ones(n)


def p_of(pairs, shifts):
    obs = float(np.mean([12.0 * ((w - w.mean()) * x).mean() for w, x in pairs]))
    nul = np.array([float(np.mean([12.0 * ((np.roll(w, sh) - w.mean()) * x).mean()
                                   for w, x in pairs])) for sh in shifts])
    return obs, (1 + int((nul >= obs).sum())) / (len(shifts) + 1)


def main():
    sers = C.load_all()[1:]
    shifts = list(range(1, int(min(len(s["price"]) for s in sers) - C.START)))
    rng = np.random.default_rng(20261117)
    base = []
    for s in sers:
        f, _, _ = C.signal(s["price"])
        w, _ = C.weights(f, THETA)
        base.append((w, s["x"]))

    fps = 0
    for _ in range(REPS):
        pairs = []
        for w, x in base:
            w2 = block_shuffle(w, 12, rng)
            idx = np.arange(C.START, len(w2))
            pairs.append((w2[idx], x[idx]))
        _, pv = p_of(pairs, shifts)
        fps += int(pv < 0.05)

    det = 0
    for _ in range(REPS):
        pairs = []
        for (w, x), s in zip(base, sers):
            tz = int((w == 0.0).sum())
            wo = oracle(s, tz) if tz > 0 else w
            idx = np.arange(C.START, len(wo))
            pairs.append((wo[idx], x[idx]))
        _, pv = p_of(pairs, shifts)
        det += int(pv < 0.05)

    out = {"reps": REPS, "shifts": len(shifts), "theta": THETA,
           "fp_rate": fps / REPS, "power": det / REPS}
    with open("selftest.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
