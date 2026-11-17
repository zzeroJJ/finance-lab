"""r010 자기검정: 위양성률과 검출력.

- 위양성: 규칙에 우위가 없는 세상(각국 w 를 12개월 블록 단위로 무작위 재배치)에서
  같은 귀무로 p 를 계산해 명목 .05 에서의 비율을 잰다.
- 검출력: 각국 w 를 오라클(관측된 0의 개수와 같아질 때까지 12개월 창을 수익이 가장
  낮은 순으로 골라 0으로 채움)로 바꿔 검출률을 잰다.
출력: selftest.json
"""
import json

import numpy as np

import panel as P

REPS = 300
S = None
SHIFTS = None


def p_of(sers):
    ds = []
    for s in sers:
        f, ev, w = P.signal_w(s["price"])
        idx = np.arange(P.START, len(w))
        ds.append((w[idx], s["x"][idx]))
    pooled_obs = float(np.mean([12.0 * ((w - w.mean()) * x).mean() for w, x in ds]))
    nul = []
    for sh in SHIFTS:
        nul.append(float(np.mean([12.0 * ((np.roll(w, sh) - w.mean()) * x).mean() for w, x in ds])))
    nul = np.array(nul)
    return pooled_obs, float((1 + int((nul >= pooled_obs).sum())) / (len(SHIFTS) + 1)), nul


def block_shuffle(w, block=12, rng=None):
    nz = np.where(w == 0.0)[0]
    if len(nz) == 0:
        return w.copy()
    nb = int(np.ceil(len(w) / block))
    pad = nb * block - len(w)
    wp = np.concatenate([w, np.ones(pad)])
    blocks = wp.reshape(nb, block)[rng.permutation(nb)]
    return blocks.reshape(-1)[:len(w)]


def oracle(ser, target_zeros):
    x = ser["x"]
    n = len(x)
    chosen = np.zeros(n, bool)
    cands = []
    for i in range(1, n - 11):
        cands.append((float(x[i:i + 12].sum()), i))
    cands.sort()
    for _, i in cands:
        if chosen[i:i + 12].any():
            continue
        chosen[i:i + 12] = True
        full = np.ones(n)
        full[chosen] = 0.0
        if int((full == 0).sum()) >= target_zeros:
            return full
    return np.ones(n)


def main():
    global SHIFTS
    sers = P.load_all()[1:]
    SHIFTS = list(range(1, int(min(len(s["price"]) for s in sers) - P.START)))
    rng = np.random.default_rng(20261117)

    # 위양성
    fps = 0
    for _ in range(REPS):
        fake = []
        for s in sers:
            f, ev, w = P.signal_w(s["price"])
            w2 = block_shuffle(w, 12, rng)
            fake.append(dict(s, price=s["price"], x=s["x"]))
            fake[-1]["_w2"] = w2
        ds = []
        for s in fake:
            idx = np.arange(P.START, len(s["_w2"]))
            ds.append((s["_w2"][idx], s["x"][idx]))
        pooled_obs = float(np.mean([12.0 * ((w - w.mean()) * x).mean() for w, x in ds]))
        nul = np.array([float(np.mean([12.0 * ((np.roll(w, sh) - w.mean()) * x).mean()
                                       for w, x in ds])) for sh in SHIFTS])
        pv = (1 + int((nul >= pooled_obs).sum())) / (len(SHIFTS) + 1)
        fps += int(pv < 0.05)

    # 검출력
    det = 0
    for _ in range(REPS):
        ds = []
        for s in sers:
            f, ev, w = P.signal_w(s["price"])
            tz = int((w == 0.0).sum())
            wo = oracle(s, tz) if tz > 0 else w
            idx = np.arange(P.START, len(wo))
            ds.append((wo[idx], s["x"][idx]))
        pooled_obs = float(np.mean([12.0 * ((w - w.mean()) * x).mean() for w, x in ds]))
        nul = np.array([float(np.mean([12.0 * ((np.roll(w, sh) - w.mean()) * x).mean()
                                       for w, x in ds])) for sh in SHIFTS])
        pv = (1 + int((nul >= pooled_obs).sum())) / (len(SHIFTS) + 1)
        det += int(pv < 0.05)

    out = {"reps": REPS, "shifts": len(SHIFTS), "fp_rate": fps / REPS, "power": det / REPS}
    with open("selftest.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
