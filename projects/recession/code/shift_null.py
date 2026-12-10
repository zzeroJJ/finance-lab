"""r182: 이평선10 규칙의 샤프 우위는 달력 배치(시점) 몫인가. 순환 이동 귀무.

사전등록 projects/recession/prereg.md ## r182.
- 계좌: r_t = k/12 + w_t*(x_t - k/12) - 0.10*|w_t - w_{t-1}|, k = 3.244 (연 %)
- 규칙: w_t = 1[P_t >= MA10_t], t월 말 판정, t+1월 적용 (r019)
- 귀무: w^(s)_t = w[(t-s) mod n], s = 1..n-1. 노출 다중집합·전환 횟수 동일.
- 주 통계량: f = SR(규칙) - mean_s SR(shift_s)
- p_shift = #{s: SR(shift_s) >= SR(규칙)} / (n-1)
- 판정: A f>0 & p_shift<.025, B 반쪽 둘 다 f>0, C f>=0.05. A거짓 -> 접음.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import projx as P  # noqa: E402
import ma_robust as M  # noqa: E402
import rf_leg as R  # noqa: E402

COST = 0.1
KAPPA = 3.244          # 연 % (r177 κ̄)
KMON = round(KAPPA, 3) / 12.0   # 월 %
SR_SMALL = 0.05
P_THR = 0.025
REPS_FP = 40
OUT = os.path.join(P.ROOT, "log", "recession-bot", "shift_null_r182.json")


def load():
    ser = P.us()
    x = np.asarray(ser["x"], dtype=float)
    rf = np.asarray(ser["cash"], dtype=float)
    w = M.weights_long(ser, span=10, band=0.0, hold=1, delay=1, partial=1.0)
    return ser, x, rf, np.asarray(w, dtype=float)


def account(w, x, k, cost=COST):
    prev = np.concatenate(([w[0]], w[:-1]))
    return k + w * (x - k) - cost * np.abs(w - prev)


def sr(r):
    s = r.std(ddof=1)
    return float(np.sqrt(12.0) * r.mean() / s) if s else 0.0


def sr_rows(A):
    m = A.mean(axis=1)
    s = A.std(axis=1, ddof=1)
    out = np.zeros(len(m))
    ok = s > 0
    out[ok] = np.sqrt(12.0) * m[ok] / s[ok]
    return out


def shift_matrix(w, n=None):
    """(n-1) x n 행렬. W[j-1, t] = w[(t-j) mod n]."""
    w = np.asarray(w, dtype=float)
    n = len(w) if n is None else n
    idx = np.arange(1, n)
    t = np.arange(n)
    return w[(t[None, :] - idx[:, None]) % n]


def shifted_accounts(w, x, k, cost=COST):
    W = shift_matrix(w)
    prev = np.roll(W, 1, axis=1)
    return k + W * (x - k) - cost * np.abs(W - prev)


def stats(w, x, rf, k, smax=None, cost=COST):
    r = account(w, x, k, cost)
    A = shifted_accounts(w, x, k, cost)
    if smax is not None:
        A = A[:smax]
    fam = sr_rows(A)
    s_rule = sr(r)
    n = len(r)
    h = n // 2
    hs = []
    for sl in (slice(0, h), slice(h, n)):
        famh = sr_rows(A[:, sl])
        hs.append(sr(r[sl]) - float(famh.mean()))
    # 초과수익 샤프 판본 (서술)
    e_rule = r - rf
    sr_rule_ex = float(np.sqrt(12.0) * e_rule.mean() / e_rule.std(ddof=1))
    E = A - rf[None, :]
    fam_ex = np.sqrt(12.0) * E.mean(axis=1) / E.std(axis=1, ddof=1)
    g = float(np.mean(w))
    sr_cg = sr(k + g * (x - k))
    return dict(sr_rule=s_rule, sr_shift_mean=float(fam.mean()), sr_shift_sd=float(fam.std(ddof=1)),
                sr_shift_min=float(fam.min()), sr_shift_max=float(fam.max()),
                f=s_rule - float(fam.mean()), p_shift=float(np.mean(fam >= s_rule)),
                mde80=2.8 * float(fam.std(ddof=1)), f_half=hs,
                f_ex=sr_rule_ex - float(fam_ex.mean()), sr_rule_ex=sr_rule_ex,
                sr_shift_ex_mean=float(fam_ex.mean()), sr_excess_const_g=sr_cg, g=g, n=n,
                fam=fam)


def verify_r177(w, x, k):
    r = account(w, x, k)
    g = R.fit_g(r, x, k)
    c = k + g * (x - k)
    return dict(sr=round(sr(r), 6), sr_c=round(sr(c), 6), g=g)


def rho1(r):
    return float(np.corrcoef(r[:-1], r[1:])[0, 1])


def hac_ratio(r, L=12):
    n = len(r)
    e = r - r.mean()
    s2 = float(e @ e) / n
    v = s2
    for l in range(1, L + 1):
        g = float(e[l:] @ e[:-l]) / n
        v += 2.0 * (1.0 - l / (L + 1.0)) * g
    return float(np.sqrt(v / s2))


def fp_random(x, rf, k, mean_w, seed0=182000, reps=REPS_FP):
    """달력 정보 없는 무작위 이진 노출에 같은 검정."""
    n = len(x)
    hits = 0
    fs = []
    for j in range(reps):
        rng = np.random.default_rng(seed0 + j)
        wr = (rng.random(n) < mean_w).astype(float)
        st = stats(wr, x, rf, k)
        fs.append(st["f"])
        if st["f"] > 0 and st["p_shift"] < P_THR:
            hits += 1
    return hits / reps, float(np.mean(fs)), fs


def oracle(x, rf, k, phi=1.0, seed=182620):
    """예지 오라클. w_t = 1[x_{t+1} > k/12] (t월 말 판정, t+1월 적용)."""
    n = len(x)
    good = np.concatenate((x[1:] > k / 12.0, [x[-1] > k / 12.0])).astype(float)
    if phi < 1.0:
        rng = np.random.default_rng(seed)
        coin = (rng.random(n) < 0.5).astype(float)
        mix = rng.random(n) < phi
        good = np.where(mix, good, coin)
    return stats(good, x, rf, k)


def main():
    ser, x, rf, w = load()
    k = KMON
    months = np.asarray(ser["month"])
    st = stats(w, x, rf, k)
    r = account(w, x, k)
    A = shifted_accounts(w, x, k)
    out = {"exp": "r182", "window_end": "2026-09", "n": st["n"],
           "month_first": P.ym(int(months[0])), "month_last": P.ym(int(months[-1])),
           "kappa": k, "cost": COST, "reproduction_r177": verify_r177(w, x, k),
           "main": {kk: st[kk] for kk in ("sr_rule", "sr_shift_mean", "sr_shift_sd", "sr_shift_min",
                                          "sr_shift_max", "f", "p_shift", "mde80", "f_half",
                                          "f_ex", "sr_rule_ex", "sr_shift_ex_mean",
                                          "sr_excess_const_g", "g")},
           "rho1": rho1(r), "hac_ratio_L12": hac_ratio(r), "expo_rule": float(np.mean(w)),
           "turns": int(np.sum(np.abs(np.diff(w)) > 1e-12)), "sr_b0": sr(x)}
    # 10년 단위 f
    decades = []
    edges = list(range(1927, 2030, 10))
    for a, b in zip(edges[:-1], edges[1:]):
        ka = int(months[0]) if a == 1927 else P.mk("%04d-12-01" % a)
        kb = P.mk("%04d-12-01" % b)
        idx = np.where((months >= ka) & (months < kb))[0]
        if len(idx) < 60 or idx[-1] - idx[0] + 1 != len(idx):
            continue
        sl = slice(idx[0], idx[-1] + 1)
        famh = sr_rows(A[:, sl])
        srh = sr(r[sl])
        decades.append(dict(span="%d-%d" % (a, b), n=len(idx), first=P.ym(int(months[idx[0]])),
                            last=P.ym(int(months[idx[-1]])), f=srh - float(famh.mean()),
                            p_shift=float(np.mean(famh >= srh))))
    out["decades"] = decades
    # 1929-08~1933-03 제외
    keep = ~((months >= P.mk("1929-08-01")) & (months < P.mk("1933-03-01")))
    out["ex_1929_33"] = stats(w[keep], x[keep], rf[keep], k)["f"]
    out["cost0_f"] = stats(w, x, rf, k, cost=0.0)["f"]
    out["f_s12"] = stats(w, x, rf, k, smax=12)["f"]
    out["fp_random_rate"], out["fp_random_mean_f"], out["fp_random_fs"] = fp_random(x, rf, k, float(np.mean(w)))
    o1 = oracle(x, rf, k, 1.0, 182600)
    o2 = oracle(x, rf, k, 0.20, 182620)
    out["oracle_full"] = dict(f=o1["f"], p_shift=o1["p_shift"], sr_rule=o1["sr_rule"], g=o1["g"])
    out["oracle_phi20"] = dict(f=o2["f"], p_shift=o2["p_shift"], sr_rule=o2["sr_rule"], g=o2["g"])
    out["determinism"] = stats(w, x, rf, k)["f"]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    show = {kk: v for kk, v in out.items() if kk != "fp_random_fs"}
    print(json.dumps(show, ensure_ascii=False, indent=1)[:4000])


if __name__ == "__main__":
    main()
