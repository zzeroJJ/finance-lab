"""C011 자기검정 — 캐리 주입 회수와 귀무 위양성률.

주입: 캐리 가중치 w에 b(bp/일)를 곱한 드리프트를 다음 주 수익에 넣고 되찾는지 본다.
귀무: 펀딩과 수익을 독립으로 만들고 p_main < .05 비율을 200회 센다(부트스트랩 500회로 축소).
"""
import numpy as np
import pandas as pd

import run as R

N_SYM = 100
N_DAYS = 1400
BOOT = 500
REPS = 200


def synth(b=0.0, seed=0, n_sym=N_SYM, n_days=N_DAYS, indep=False):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2020-01-01", periods=n_days, freq="D")
    cols = ["BTCUSDT"] + [f"A{i:03d}USDT" for i in range(n_sym - 1)]
    btc = rng.standard_normal(n_days) * 0.03
    beta = np.concatenate([[1.0], rng.uniform(0.5, 1.6, n_sym - 1)])
    r = btc[:, None] * beta[None, :] + rng.standard_normal((n_days, n_sym)) * 0.02
    fund = rng.standard_normal((n_days, n_sym)) * 0.0006 + 0.0002
    C = pd.DataFrame(70000 * np.exp(np.cumsum(r, 0)), index=idx, columns=cols)
    F = pd.DataFrame(fund, index=idx, columns=cols)
    Q = pd.DataFrame(1e8, index=idx, columns=cols)
    if b != 0.0:
        uni = {t: list(cols) for t in idx}
        W, _ = R.make_weights(C, F, uni)
        Wi = W.reindex(C.index).fillna(0.0).values
        den = (Wi ** 2).sum(1, keepdims=True)
        den[den == 0] = 1.0
        # 북의 포트폴리오 드리프트가 정확히 b(bp/일)가 되게 넣는다.
        r2 = r + b * 1e-4 * Wi / den
        C = pd.DataFrame(70000 * np.exp(np.cumsum(r2, 0)), index=idx, columns=cols)
    return {"close": C, "fund": F, "qv": Q}


def light(r):
    r = np.asarray(r, float)
    sr = float(r.mean() / r.std(ddof=1) * np.sqrt(R.ANN))
    if sr <= 0:
        return sr, 1.0
    br = R.boot_sr(r - r.mean(), B=BOOT)  # 중심을 0으로 옮긴 귀무 부트스트랩
    nl = R.null_sr(float(np.std(r, ddof=1)), len(r), B=BOOT)
    p = max(float((br >= sr).mean()), float((nl >= sr).mean()))
    return sr, p


def main():
    lines = ["=== 주입 회수 (b = 0, 2, 5, 10 bp/일) ==="]
    for b in [0.0, 2.0, 5.0, 10.0]:
        P = synth(b=b, seed=1100 + int(b))
        uni = R.build_universe(P["close"], P["qv"], P["fund"], top=100, min_names=80)
        W, _ = R.make_weights(P["close"], P["fund"], uni)
        r = R.book(P["close"], P["fund"], W)["net"]
        sr, p = light(r)
        msg = f"inject b={b}: n={len(r)} sr={sr:+.2f} p={p:.3f} mean_bp={r.mean()*1e4:+.1f}"
        print(msg)
        lines.append(msg)

    lines.append("=== 귀무 위양성률 (200회) ===")
    hit = 0
    for i in range(REPS):
        P = synth(b=0.0, seed=5000 + i, indep=True)
        uni = R.build_universe(P["close"], P["qv"], P["fund"], top=100, min_names=80)
        W, _ = R.make_weights(P["close"], P["fund"], uni)
        sr, p = light(R.book(P["close"], P["fund"], W)["net"])
        if p < 0.05:
            hit += 1
    msg = f"null false-positive rate at 5%: {hit}/{REPS} = {hit / REPS:.3f}"
    print(msg)
    lines.append(msg)
    (R.OUT / "selftest.txt").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
