#!/usr/bin/env python3
"""C049 자기검정 (§5). 합성 iid 정규 두 자산으로 같은 규칙을 돌려 dCalmar 분포를 만든다.

BTC 연 변동성 55%, ETH 75%, 상관 0.75, 3,397일, 300회, 시드 20261206.
등급에는 쓰지 않는다. 관측 dCalmar 가 잡음 분포 어디에 있는지만 본다.
"""
import numpy as np

N = 3397
REPS = 300
SEED = 20261206
SIG_B, SIG_E, RHO = 0.55, 0.75, 0.75
COST = 0.0008
LS = [20, 60, 120]


def perf(r):
    eq = np.cumprod(1.0 + r)
    years = len(r) / 365.25
    cagr = eq[-1] ** (1.0 / years) - 1.0 if eq[-1] > 0 else -1.0
    peak = np.maximum.accumulate(np.concatenate([[1.0], eq]))[1:]
    mdd = float((eq / peak - 1.0).min())
    return cagr, mdd, (cagr / abs(mdd) if mdd < 0 else float('inf'))


def book(w_tgt, r_b, r_e, start):
    wa = w_tgt[start]
    out = []
    for i in range(start, len(r_b)):
        t = w_tgt[i]
        c = COST * abs(t - wa)
        r = t * r_e[i] + (1 - t) * r_b[i] - c
        out.append(r)
        num = t * (1 + r_e[i])
        den = num + (1 - t) * (1 + r_b[i])
        wa = num / den if den > 0 else t
    return np.array(out)


def signal(p_b, p_e, L):
    R = p_e / p_b
    dR = np.full(len(R), np.nan)
    dR[1:] = np.log(R[1:] / R[:-1])
    w = np.full(len(R), np.nan)
    for i in range(L + 1, len(R)):
        g = np.log(R[i - 1] / R[i - 1 - L])
        s = np.std(dR[i - L:i], ddof=1)
        if not np.isfinite(s) or s <= 0:
            continue
        f = max(-2.0, min(2.0, g / (s * np.sqrt(L))))
        w[i] = max(0.0, min(1.0, 0.5 + 0.25 * f))
    return np.where(np.isfinite(w), w, 0.5)


def main():
    rng = np.random.default_rng(SEED)
    start = max(LS) + 1
    deltas = {L: [] for L in LS}
    for _ in range(REPS):
        z1 = rng.standard_normal(N)
        z2 = rng.standard_normal(N)
        rb = (SIG_B / np.sqrt(365.25)) * z1
        re = (SIG_E / np.sqrt(365.25)) * (RHO * z1 + np.sqrt(1 - RHO ** 2) * z2)
        pb = np.cumprod(1 + rb)
        pe = np.cumprod(1 + re)
        rc = book(np.full(N, 0.5), rb, re, start)
        cal_c = perf(rc)[2]
        for L in LS:
            rs = book(signal(pb, pe, L), rb, re, start)
            deltas[L].append(perf(rs)[2] - cal_c)
    lines = ['# C049 자기검정 (합성 iid, 등급에 쓰지 않음)', '',
             f'- BTC 연 변동성 {SIG_B:.2f}, ETH {SIG_E:.2f}, 상관 {RHO:.2f}, {N}일, {REPS}회, 시드 {SEED}',
             '- 신호를 넣지 않은 난수라 참 dCalmar 의 기대는 0 이다. 분포 폭만 본다.', '',
             '| L | 평균 | 표준편차 | 5% | 95% | 관측 dCalmar | 관측 백분위 |',
             '|---|---|---|---|---|---|---|']
    obs = {20: 0.177, 60: 0.027, 120: 0.001}
    for L in LS:
        a = np.array(deltas[L])
        q5, q95 = np.percentile(a, 5), np.percentile(a, 95)
        pct = float((a < obs[L]).mean() * 100)
        lines.append(f'| {L} | {a.mean():+.3f} | {a.std(ddof=1):.3f} | {q5:+.3f} | {q95:+.3f} | '
                     f'{obs[L]:+.3f} | {pct:.0f}% |')
    lines += ['', '관측 백분위는 잡음 분포에서 그 값이 몇 번째인지를 뜻한다. 95% 아래면 잡음과 구분되지 않는다.']
    out = HERE / 'selftest.md'
    out.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('\n'.join(lines))


HERE = __import__('pathlib').Path(__file__).resolve().parent

if __name__ == '__main__':
    main()
