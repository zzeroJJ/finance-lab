"""C009 자기검정 — 주입 회수, 귀무 위양성률, 지속 신호에서의 SE 거동.

시행이 아니다. 파이프라인이 부호와 크기를 제대로 읽는지만 확인한다.
"""
import numpy as np
import pandas as pd

import run as R

B_SELF = 1000
REPS = 300
rng = np.random.default_rng(3203)


def main():
    P = R.load_panel()
    C, QV = P["close"], P["qv"]
    uni = R.build_universe(C, QV)
    f = R.signal_series(C, uni, R.MA_MAIN).shift(1).dropna()
    f = f.loc[: pd.Timestamp("2026-10-31")]
    n = len(f)
    x = f.to_numpy()
    print(f"f: n={n} sd={x.std(ddof=1):.3f} ac1={f.autocorr(1):.3f}", flush=True)

    # 1) 주입 회수
    lines = []
    for beta_bp in (0.0, 5.0, 10.0, 20.0):
        bhat, tb, pv = [], [], []
        for r in range(20):
            eps = rng.standard_t(4, n) / np.sqrt(2.0)   # 분산 1로 맞춘 t4
            y = beta_bp * x + 3.4e4 / 1e4 * 0 + 350.0 * eps
            b, se, _ = R.nw_se(x, y, R.HAC_L)
            _, pb = R.boot_beta_null(x, y, B=B_SELF, seed=3204 + r)
            pn = R.null_p_normal(x, y, B=B_SELF, seed=3300 + r)
            bhat.append(b); tb.append(b / se); pv.append(max(pb, pn))
        lines.append(f"inject {beta_bp:5.1f}bp: beta_hat={np.mean(bhat):+7.2f}bp "
                     f"t={np.mean(tb):+5.2f} p_main(median)={np.median(pv):.3f} "
                     f"검출률(p<.05)={np.mean(np.array(pv) < .05):.2f}")
        print(lines[-1], flush=True)

    # 2) 귀무 위양성률
    fp = 0
    for r in range(REPS):
        y = 350.0 * rng.standard_t(4, n) / np.sqrt(2.0)
        b, se, _ = R.nw_se(x, y, R.HAC_L)
        _, pb = R.boot_beta_null(x, y, B=B_SELF, seed=4000 + r)
        pn = R.null_p_normal(x, y, B=B_SELF, seed=5000 + r)
        fp += int(max(pb, pn) < .05)
    lines.append(f"null false-positive rate at 5%: {fp}/{REPS} = {fp/REPS:.3f}")
    print(lines[-1], flush=True)

    # 3) 지속 신호에서 HAC 시차별 SE
    y = 350.0 * rng.standard_t(4, n) / np.sqrt(2.0)
    for L in (10, 30, 60, 120):
        b, se, sei = R.nw_se(x, y, L)
        lines.append(f"HAC L={L:3d}: SE={se:6.2f}bp SE_iid={sei:6.2f}bp 비율={se/sei:.2f}")
        print(lines[-1], flush=True)

    open("selftest.txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
