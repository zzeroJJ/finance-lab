"""C010 자기검정 — 주입 회수와 귀무 위양성률.

prereg.md §7:
  - 합성 자료에 b·f를 주입(b = 0, 2, 5, 10bp/일)하고 파이프라인이 부호와 크기를 되찾는지.
  - 귀무 자료에서 p_main < .05 비율이 5% 근처인지 300회 반복.

실행 부트스트랩은 시간을 줄이려 500회로 낮춘다(본실행은 10,000회). 판정식은 같다.
"""
import numpy as np
import pandas as pd

import run as R

N_SYM = 100
N_DAYS = 1400
START = "2020-01-01"
K = 5
BOOT = 500
REPS_NULL = 300


def synth_panel(b=0.0, seed=0, n_sym=N_SYM, n_days=N_DAYS):
    """BTC 공통요인 + 알트 베타·개별변동. b>0이면 매주 갭만큼 다음 주 드리프트를 넣는다."""
    rng = np.random.default_rng(seed)
    idx = pd.date_range(START, periods=n_days, freq="D")
    cols = ["BTCUSDT"] + [f"A{i:03d}USDT" for i in range(n_sym - 1)]
    beta = np.concatenate([[1.0], rng.uniform(0.5, 1.6, n_sym - 1)])
    vol = np.concatenate([[0.030], rng.uniform(0.02, 0.06, n_sym - 1)])
    common = rng.standard_normal(n_days) * 0.03 + 0.0004
    idio = rng.standard_normal((n_days, n_sym)) * vol[None, :]
    base = beta[None, :] * common[:, None] + idio
    base[:, 0] = common

    L = np.zeros((n_days, n_sym))
    L[0] = np.log(100.0)
    drift = np.zeros(n_sym)
    for t in range(1, n_days):
        L[t] = L[t - 1] + base[t] + drift
        if b > 0 and idx[t].weekday() == 6 and t > 130:
            C = pd.DataFrame(np.exp(L[: t + 1]), index=idx[: t + 1], columns=cols)
            rk = C.iloc[-1] / C.iloc[-1 - K]
            btc_rk = rk.iloc[0] - 1.0
            bt = R.betas(C).iloc[-1].fillna(1.0)
            g = bt.values * btc_rk - (rk.values - 1.0)
            z = (g - g.mean()) / g.std(ddof=1)
            f = np.clip(z, -R.CLIP, R.CLIP)
            f = f - f.mean()
            drift = (b * 1e-4) * f  # b bp/일
        if idx[t].weekday() >= 5:
            pass
    C = pd.DataFrame(np.exp(L), index=idx, columns=cols)
    QV = pd.DataFrame(10_000_000.0, index=idx, columns=cols)
    QV = QV * (1.0 + 0.05 * rng.standard_normal((n_days, n_sym)))
    FR = pd.DataFrame(0.0, index=idx, columns=cols)
    return {"close": C, "qv": QV, "fund": FR}


def patch_boot(n):
    R.boot_sr.__defaults__ = (n, R.BLOCK, R.SEEDS[0], R.ANN)
    R.null_sr.__defaults__ = (n, R.SEEDS[1], R.ANN)


def main():
    patch_boot(BOOT)
    lines = []
    print("=== 주입 회수 (b = 0, 2, 5, 10 bp/일) ===")
    for b in [0.0, 2.0, 5.0, 10.0]:
        P = synth_panel(b=b, seed=3104 + int(b * 10))
        book, uni, _ = R.run_book(P, top=80, min_names=80)
        r = book["net"]
        j = R.judge(r)
        j2 = R.summarize("net", r)
        msg = (f"inject b={b}: sr={j2['sr']:+.2f} t={j2['t_hac']:+.2f} "
               f"bp={j2['mean_bp']:+.1f} p_main={j['p_main']:.3f}")
        print(msg)
        lines.append(msg)

    print("=== 귀무 위양성률 (300회) ===")
    hit = 0
    for i in range(REPS_NULL):
        P = synth_panel(b=0.0, seed=91_000 + i)
        book, _, _ = R.run_book(P, top=80, min_names=80)
        if R.judge(book["net"])["p_main"] < 0.05:
            hit += 1
    msg = f"null false-positive rate at 5%: {hit}/{REPS_NULL} = {hit / REPS_NULL:.3f}"
    print(msg)
    lines.append(msg)
    (R.OUT / "selftest.txt").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
