"""r175: 같은 모수 수 귀무(블록 재배치)로 다시 판정한 낙폭 90분위 예측.

사전등록 projects/recession/prereg.md ## r175. 잠근 문턱만 쓴다.
f = 1 - PL(M2_rt)/PL(M1), tau 0.90, 원점 1980-03~2024-09.
귀무: 특징 4열(spread, cape, dunemp_rt, ipyoy_rt)을 18개월 블록으로 재배치한 M2_perm.
p_perm = (1 + #{f_perm >= f_obs}) / (B+1).
"""
import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
R174 = os.path.abspath(os.path.join(HERE, "..", "r174"))
sys.path.insert(0, R174)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R174RUN = load("r174run", os.path.join(R174, "run.py"))

TAU = 0.90
BLOCK = 18
B = 400
SEED = 175001
ORIGIN_START = "1980-03"
ORIGIN_END = "2024-09"


def fit_q_fast(y, X):
    XtX = X.T @ X
    Xty = X.T @ y
    try:
        b = np.linalg.solve(XtX, Xty)
    except np.linalg.LinAlgError:
        b = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ b
    return b, float(np.quantile(e, TAU))


def pinball(y, q, tau=TAU):
    u = y - q
    return tau * u if u >= 0 else (tau - 1.0) * u


def loss_path(y, Xbase, Xadd, origins):
    """Xadd는 None이면 상수 모형 M0 대신 M1만. 각 원점의 핀볼 손실."""
    out = np.empty(len(origins))
    for j, i in enumerate(origins):
        if Xadd is None:
            b, e = fit_q_fast(y[:i], Xbase[:i])
            q = float(Xbase[i] @ b) + e
        else:
            Xall = np.column_stack([Xbase, Xadd])
            b, e = fit_q_fast(y[:i], Xall[:i])
            q = float(Xall[i] @ b) + e
        out[j] = pinball(y[i], q)
    return out


def block_perm_rows(n, block, rng):
    """원형 블록 재배치 순서(정수 배열, 길이 n). 블록 안 붙어 있는 구조가 남는다."""
    nb = int(np.ceil(n / block))
    starts = rng.integers(0, n, nb)
    idx = np.concatenate([(np.arange(s, s + block) % n) for s in starts])
    return idx[:n]


def f_of(a, b):
    return float(1.0 - a.mean() / b.mean())


def main():
    d, dU, dIP, _dU15, _dIP15 = R174RUN.build()
    month = d["month"]
    y = d["y"]
    vol12 = d["vol12"]
    ddpeak = d["ddpeak"]
    spread = d["spread"]
    cape = d["cape"]
    dunemp = d["dunemp"]
    ipyoy = d["ipyoy"]

    ok = np.isfinite(np.column_stack(
        [y, vol12, ddpeak, spread, cape, dunemp, ipyoy, dU, dIP])).all(1)
    idx = np.flatnonzero(ok)
    month_i = month[idx]
    y = y[idx]
    one = np.ones((len(idx), 1))
    X1 = np.column_stack([one, vol12[idx], ddpeak[idx]])
    add_rt = np.column_stack([spread[idx], cape[idx], dU[idx], dIP[idx]])
    add_fin = np.column_stack([spread[idx], cape[idx], dunemp[idx], ipyoy[idx]])
    add_rt2 = np.column_stack([dU[idx], dIP[idx]])

    k0, k1 = R174RUN.mk(ORIGIN_START), R174RUN.mk(ORIGIN_END)
    origins = [i for i in range(len(idx)) if k0 <= month_i[i] <= k1 and i >= R174RUN.MIN_TRAIN]
    m = len(origins)

    L1 = loss_path(y, X1, None, origins)
    L_rt = loss_path(y, X1, add_rt, origins)
    L_fin = loss_path(y, X1, add_fin, origins)
    L_rt2 = loss_path(y, X1, add_rt2, origins)
    q0 = np.array([float(np.quantile(y[:i], TAU)) for i in origins])
    L0 = np.array([pinball(y[i], q0[j]) for j, i in enumerate(origins)])

    f_obs = f_of(L_rt, L1)
    f_fin = f_of(L_fin, L1)
    f_rt2 = f_of(L_rt2, L1)
    f0_rt = f_of(L_rt, L0)

    # 귀무 세계: 특징 블록 재배치. 원점·학습창·표적은 그대로.
    rng = np.random.default_rng(SEED)
    f_perm = np.empty(B)
    f_perm_fin = np.empty(B)
    for r in range(B):
        pm = block_perm_rows(len(idx), BLOCK, rng)
        f_perm[r] = f_of(loss_path(y, X1, add_rt[pm], origins), L1)
        f_perm_fin[r] = f_of(loss_path(y, X1, add_fin[pm], origins), L1)

    f_perm2 = np.empty(B)
    rng2 = np.random.default_rng(SEED + 9)
    for r in range(B):
        pm = block_perm_rows(len(idx), BLOCK, rng2)
        f_perm2[r] = f_of(loss_path(y, X1, add_rt2[pm], origins), L1)

    def pperm(f, null):
        return float((1.0 + np.sum(null >= f)) / (len(null) + 1.0))

    p_obs = pperm(f_obs, f_perm)
    p_fin = pperm(f_fin, f_perm_fin)
    p_rt2 = pperm(f_rt2, f_perm2)

    half = m // 2
    fh = [f_of(L_rt[:half], L1[:half]), f_of(L_rt[half:], L1[half:])]
    fh0 = [f_of(L_rt[:half], L0[:half]), f_of(L_rt[half:], L0[half:])]

    dL = L_rt - L1
    rho1 = float(np.corrcoef(dL[:-1], dL[1:])[0, 1]) if m > 2 else float("nan")

    # 강건성: 블록 길이 6·12·36
    rob = {}
    for blk in (6, 12, 36):
        rr = np.random.default_rng(SEED + blk)
        null = np.empty(B)
        for r in range(B):
            pm = block_perm_rows(len(idx), blk, rr)
            null[r] = f_of(loss_path(y, X1, add_rt[pm], origins), L1)
        rob[str(blk)] = {"mean": float(null.mean()), "sd": float(null.std()),
                         "p_perm": pperm(f_obs, null),
                         "q95": float(np.quantile(null, .95))}

    cond = {
        "f_positive": bool(f_obs > 0),
        "p_perm_below_05": bool(p_obs < .05),
        "halves_positive": bool(all(v > 0 for v in fh)),
        "f0_positive": bool(f0_rt > 0),
    }
    core = cond["f_positive"] and cond["f0_positive"]
    soft = cond["p_perm_below_05"] and cond["halves_positive"]
    verdict = "정보 있음" if (core and soft) else ("미확정" if core else "정보 없음")

    out = {
        "experiment": "r175",
        "tau": TAU,
        "block": BLOCK,
        "B": B,
        "seed": SEED,
        "sample_start": R174RUN.ym(month_i[0]),
        "sample_end": R174RUN.ym(month_i[-1]),
        "origin_start": R174RUN.ym(month_i[origins[0]]),
        "origin_end": R174RUN.ym(month_i[origins[-1]]),
        "n_origins": int(m),
        "train_min": R174RUN.MIN_TRAIN,
        "pl_m1": float(L1.mean()),
        "pl_rt": float(L_rt.mean()),
        "pl_fin": float(L_fin.mean()),
        "pl_rt2": float(L_rt2.mean()),
        "pl_m0": float(L0.mean()),
        "f_obs": f_obs,
        "f0_rt": f0_rt,
        "f_fin": f_fin,
        "f_rt2": f_rt2,
        "p_perm": p_obs,
        "p_perm_fin": p_fin,
        "p_perm_rt2": p_rt2,
        "null4_mean": float(f_perm.mean()),
        "null4_sd": float(f_perm.std()),
        "null4_q50": float(np.quantile(f_perm, .50)),
        "null4_q80": float(np.quantile(f_perm, .80)),
        "null4_q90": float(np.quantile(f_perm, .90)),
        "null4_q95": float(np.quantile(f_perm, .95)),
        "null4_max": float(f_perm.max()),
        "null2_mean": float(f_perm2.mean()),
        "null2_q95": float(np.quantile(f_perm2, .95)),
        "halves": fh,
        "halves_f0": fh0,
        "rho1_loss_diff": rho1,
        "robust_block": rob,
        "conditions": cond,
        "verdict": verdict,
    }
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as fh_:
        json.dump(out, fh_, ensure_ascii=False, indent=2)
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
