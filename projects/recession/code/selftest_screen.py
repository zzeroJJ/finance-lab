"""r005·r006 자기검정 (사전등록 각 §7). projects/recession/code/ 공용.

1) 위양성: 시장 월수익을 36개월 블록으로 복원한 합성 경로 200개. 신호는 실제 값 그대로.
   r005(신호별 Holm)와 r006(S 결합) 절차를 그대로 돌려 Holm p<.05 비율을 낸다.
2) 검출: 신호 하나를 이후 12개월 변동성의 5%를 설명하는 인공 변수로 바꿔 넣고
   그 신호의 Holm p<.05 검출률을 본다.

시드 20261116.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EXP = HERE.parent / "experiments"
sys.path.insert(0, str(EXP / "r004"))
sys.path.insert(0, str(EXP / "r005"))
import run_batch as rb  # noqa: E402
from run_screen import targets  # noqa: E402

SEED = 20261116
PATHS = 200
SHIFTS = 199
COMMON = "1993-01"
HORIZON = 12
FAMILIES = {"return": -1, "vol": +1, "drawdown": -1}


def holm(pv):
    order = np.argsort(pv)
    m = len(pv)
    adj = np.empty(m)
    run = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, pv[idx] * (m - rank))
        run = max(run, val)
        adj[idx] = run
    return adj


def block_path(rng, r, length):
    n = len(r)
    blocks = int(np.ceil(length / 36))
    starts = rng.integers(0, n - 36, size=blocks)
    idx = np.concatenate([np.arange(s, s + 36) for s in starts])[:length]
    return r[idx]


def p_one_sided(xc, denom, y, sign, rng):
    n = len(y)
    shifts = rng.choice(np.arange(1, n), size=min(SHIFTS, n - 1), replace=False)
    Y = np.array([np.roll(y, s) for s in shifts])
    nb = ((Y - Y.mean(axis=1, keepdims=True)) * xc[None, :]).sum(axis=1) / denom
    b = float((xc * (y - y.mean())).sum() / denom)
    if sign < 0:
        return b, (1.0 + float((nb <= b).sum())) / (1.0 + len(nb))
    return b, (1.0 + float((nb >= b).sum())) / (1.0 + len(nb))


def main():
    months, mi, r_mkt_all, r_rf_all, sig = rb.build_signals()
    lo = next(i for i, m in enumerate(months) if m >= COMMON)
    nfit = len(months) - lo - HORIZON
    X, names = {}, []
    for name, f, _t, _ in sig:
        seg = f[lo : lo + nfit]
        X[name] = (seg - seg.mean()) / seg.std(ddof=1)
        names.append(name)
    real = dict(zip(["return", "vol", "drawdown"], targets(r_mkt_all, lo, len(months) - 1)))
    rng0 = np.random.default_rng(SEED)

    out = {"seed": SEED, "paths": PATHS, "shifts": SHIFTS,
           "common_window": [months[lo], months[lo + nfit - 1]],
           "false_positive_r005": {}, "false_positive_r006": {}, "power": {}}

    fp5 = {fam: 0 for fam in FAMILIES}
    fp6 = {fam: 0 for fam in FAMILIES}
    for _ in range(PATHS):
        r = block_path(rng0, r_mkt_all, nfit + HORIZON)
        y_all = dict(zip(["return", "vol", "drawdown"], targets(r, 0, nfit + HORIZON - 1)))
        rng = np.random.default_rng(rng0.integers(0, 2**31 - 1))
        for fam, sign in FAMILIES.items():
            y = y_all[fam][:nfit]
            ps = []
            for nm in names:
                x = X[nm]
                xc = x - x.mean()
                _, p = p_one_sided(xc, (xc * xc).sum(), y, sign, rng)
                ps.append(p)
            adj = holm(np.array(ps))
            if (adj < 0.05).any():
                fp5[fam] += 1

    for fam in FAMILIES:
        out["false_positive_r005"][fam] = fp5[fam] / PATHS

    # r006: S 결합 위양성
    for _ in range(PATHS):
        r = block_path(rng0, r_mkt_all, nfit + HORIZON)
        y_all = dict(zip(["return", "vol", "drawdown"], targets(r, 0, nfit + HORIZON - 1)))
        pv = []
        for fam, sign in FAMILIES.items():
            y = y_all[fam][:nfit]
            n = len(y)
            rng = np.random.default_rng(rng0.integers(0, 2**31 - 1))
            shifts = rng.choice(np.arange(1, n), size=min(SHIFTS, n - 1), replace=False)
            Y = np.array([np.roll(y, s) for s in shifts])
            Yc = Y - Y.mean(axis=1, keepdims=True)
            b_std, S_null = [], np.zeros(len(shifts))
            for nm in names:
                x = X[nm]
                xc = x - x.mean()
                denom = (xc * xc).sum()
                nb = (Yc * xc[None, :]).sum(axis=1) / denom
                sd = nb[1:].std(ddof=1)
                b = float((xc * (y - y.mean())).sum() / denom)
                b_std.append(b / sd)
                S_null += nb / sd
            S_null /= len(names)
            S = float(np.mean(b_std))
            if sign < 0:
                pv.append((1.0 + float((S_null <= S).sum())) / (1.0 + len(S_null)))
            else:
                pv.append((1.0 + float((S_null >= S).sum())) / (1.0 + len(S_null)))
        adj = holm(np.array(pv))
        for fam, a in zip(FAMILIES, adj):
            if a < 0.05:
                fp6[fam] += 1
    for fam in FAMILIES:
        out["false_positive_r006"][fam] = fp6[fam] / PATHS

    # 검출: 신호 하나를 vol의 5%를 설명하는 인공 변수로 교체
    y = real["vol"]
    rng = np.random.default_rng(SEED + 7)
    hits = 0
    for _ in range(PATHS):
        base = rng.standard_normal(len(y))
        target_r2 = 0.05
        rho = np.sqrt(target_r2)
        x_syn = rho * ((y - y.mean()) / y.std(ddof=1)) + np.sqrt(1 - rho**2) * base
        Xs = dict(X)
        Xs[names[0]] = (x_syn - x_syn.mean()) / x_syn.std(ddof=1)
        ps = []
        for nm in names:
            x = Xs[nm]
            xc = x - x.mean()
            _, p = p_one_sided(xc, (xc * xc).sum(), y, +1, rng)
            ps.append(p)
        adj = holm(np.array(ps))
        hits += adj[0] < 0.05
    out["power"]["vol_r2_5pct_rate"] = hits / PATHS

    (HERE / "selftest_screen.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
