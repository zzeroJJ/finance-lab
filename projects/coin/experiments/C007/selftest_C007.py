"""C007 자기검정 (§7). 합성 자료로 p_main의 위양성률과 검출률을 잰다.

사전등록: projects/coin/prereg.md ## C007 §7.
시드: 3102(위양성), 3103(효과 주입).
p는 두 정의를 모두 적는다.
  (a) 사전등록 §3 문구: 재표본 beta* 중 관측 beta 이상인 비율 (중심이 관측값이라 판별력이 없다)
  (b) 귀무 중심: beta* <= 0 인 비율 (양의 방향 단측 p)
"""
import numpy as np

SEED_FP = 3102
SEED_PW = 3103
N = 3313
SD = 350.0     # bp, BTC 일별 표준편차 근사
B = 300
BLOCK = 21
LAG = 10


def nw_t(x, y, lag=LAG):
    n = len(x)
    xc = x - x.mean()
    yc = y - y.mean()
    sxx = (xc * xc).sum() / n
    b = (xc * yc).sum() / (xc * xc).sum()
    u = yc - b * xc
    xu = xc * u
    s = (xu * xu).sum() / n
    for l in range(1, lag + 1):
        w = 1.0 - l / (lag + 1.0)
        s += 2.0 * w * (xu[l:] * xu[:-l]).sum() / n
    return b, b / np.sqrt(s / sxx / n)


def boot_p(x, y, rng, B=B, block=BLOCK):
    n = len(x)
    xc = x - x.mean()
    yc = y - y.mean()
    obs = (xc * yc).sum() / (xc * xc).sum()
    nb = int(np.ceil(n / block))
    starts = rng.integers(0, n, size=(B, nb))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]) % n
    idx = idx.reshape(B, nb * block)[:, :n]
    fs = xc[idx]
    ys = yc[idx]
    bs = (fs * ys).sum(axis=1) / (fs * fs).sum(axis=1)
    return obs, (bs >= obs).mean(), (bs <= 0).mean()


def gen(rng, beta):
    f = np.zeros(N)
    e = rng.normal(0, 1, N)
    for i in range(1, N):
        f[i] = 0.3 * f[i - 1] + np.sqrt(1 - 0.09) * e[i]
    r = beta * f + rng.normal(0, SD, N)
    return f, r


def run(beta, reps, seed):
    rng = np.random.default_rng(seed)
    t_hits5 = 0
    pa_hits = 0
    pb_hits = 0
    for _ in range(reps):
        f, r = gen(rng, beta)
        b, t = nw_t(f, r)
        _, p_a, p_b = boot_p(f, r, rng)
        if abs(t) > 1.96:
            t_hits5 += 1
        if p_a < 0.05:
            pa_hits += 1
        if p_b < 0.05:
            pb_hits += 1
    return {"beta": beta, "reps": reps, "t_two_sided_5pct": t_hits5 / reps,
            "p_prereg_def": pa_hits / reps, "p_null_centred": pb_hits / reps}


if __name__ == "__main__":
    rows = [run(0.0, 300, SEED_FP),
            run(5.0, 200, SEED_PW),
            run(10.0, 200, SEED_PW + 1),
            run(20.0, 200, SEED_PW + 2)]
    for r in rows:
        print(r)
    with open("projects/coin/experiments/C007/selftest.txt", "w", encoding="utf-8") as fh:
        fh.write("C007 자기검정. n=%d, SD=%.0fbp, B=%d, block=%d, HAC lag=%d\n" % (N, SD, B, BLOCK, LAG))
        fh.write("합성: f ~ AR(1) rho=0.3, r = beta*f + N(0, SD)\n")
        fh.write("위양성 시드 %d(300회), 효과주입 시드 %d(각 200회)\n\n" % (SEED_FP, SEED_PW))
        fh.write("| beta(bp/일) | HAC t 양측 5% 기각률 | 사전등록 p 정의 | 귀무중심 p |\n")
        fh.write("|---|---|---|---|\n")
        for r in rows:
            fh.write("| %.0f | %.3f | %.3f | %.3f |\n" % (
                r["beta"], r["t_two_sided_5pct"], r["p_prereg_def"], r["p_null_centred"]))
        fh.write("\n사전등록 §3의 p_boot('재표본 beta >= 관측 beta 비율')는 재표본 분포의 중심이 관측값이라\n")
        fh.write("효과가 0이어도 0.5 근처가 나와 판별력이 없다. 귀무중심 정의(beta* <= 0)가 맞다.\n")
    print("saved selftest.txt")
