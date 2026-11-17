"""r015 자기검정: 위양성률과 검출력.

사전등록 projects/recession/prereg.md ## r015 §4.
- 위양성: 고른 규칙의 `FIX12` 환산 마스크를 12개월 블록으로 재배치한 세상 300회, 같은 귀무로 p.
- 검출력: 사전 방향이 참인 세상(현금 달 x 를 |Delta_obs| 만큼 내림) 300회.
출력: selftest.json
"""
import json

import numpy as np

import split as S

REPS = 300
ALPHA = 0.05
SEED = 20261217
COST = 0.1


def block_shuffle(w, rng, block=12):
    n = len(w)
    nb = n // block
    order = rng.permutation(nb)
    out = np.ones(n)
    for j, src in enumerate(order):
        out[j * block:(j + 1) * block] = w[src * block:(src + 1) * block]
    out[nb * block:] = w[nb * block:]
    return out


def d_of(w_win, x, cost=COST):
    dc = np.abs(np.diff(np.insert(w_win, 0, 1.0)))
    ws = w_win
    return 12.0 * float(np.mean((ws - ws.mean()) * x - cost * dc))


def null_of(w_win, x, k=200):
    T = len(w_win)
    shifts = sorted(set([1 + int(round(i * (T - 12) / float(k - 1))) for i in range(k)]))
    return np.array([d_of(np.roll(w_win, s), x) for s in shifts])


def main():
    import run as RUN

    rng = np.random.default_rng(SEED)
    ser = S.load_us()
    grid = RUN.grid_rows(ser)
    best = max(grid, key=lambda r: r["cal_sr"])
    f = S.signal(ser["price"], best["span"])
    w = S.weights(f, best["mode"])
    idx = S.window_idx(ser, S.JUDGE_START, S.JUDGE_END)
    ww = w[idx].copy()
    x = ser["x"][idx].copy()
    obs = d_of(ww, x)

    fp = []
    for _ in range(REPS):
        wq = block_shuffle(ww, rng)
        null = null_of(wq, x)
        p = float((1 + int((null >= d_of(wq, x)).sum())) / (len(null) + 1))
        fp.append(p < ALPHA)
    fp_rate = float(np.mean(fp))

    inj = abs(obs)
    sub = dict(ser)
    sub["x"] = ser["x"].copy()
    sub["x"][idx] -= inj * (1.0 - ww)
    x2 = sub["x"][idx]
    obs2 = d_of(ww, x2)
    null2 = null_of(ww, x2)
    p2 = float((1 + int((null2 >= obs2).sum())) / (len(null2) + 1))

    out = {"obs_delta": obs, "fp_rate": fp_rate, "fp_ok": bool(0.02 <= fp_rate <= 0.08),
           "injected": inj, "delta_after_inject": obs2, "p_after_inject": p2,
           "power": float(p2 < ALPHA), "power_ok": False,
           "note": "검출력은 주입 크기가 관측 |Delta| 하나뿐이라 점 추정이 아니라 확인용"}
    with open("selftest.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    for k, v in out.items():
        print("%-16s %s" % (k, v))


if __name__ == "__main__":
    main()
