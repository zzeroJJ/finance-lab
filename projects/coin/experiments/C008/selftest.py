"""C008 자기검정 — 파이프라인 부호 검출과 p 위양성률.

1) 합성 패널에 변동성-다음 수익 관계를 주입(b>0: 고변동 다음 수익 낮음)하고
   run_book이 롱(저변동)-숏(고변동) 스프레드에서 양의 SR을 내는지 본다.
2) 귀무 자료(iid 정규)에서 p_main의 위양성률이 5% 근처인지 반복으로 확인한다.
결과는 selftest.txt에 남긴다.
"""
import numpy as np
import pandas as pd

from run import boot_sr, null_sr, run_book, sr

RNG = np.random.default_rng(20261116)


def synth_panel(n_sym=100, n_days=1400, b=0.0, seed=3104):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2020-01-01", periods=n_days, freq="D")
    cols = [f"S{i:03d}USDT" for i in range(n_sym)]
    sig = np.exp(rng.uniform(np.log(0.02), np.log(0.10), n_sym))
    rank = pd.Series(sig).rank(pct=True)  # 변동성 순위로 z를 만든다(지수 순서가 아니다)
    z = ((rank - 0.5) * 2).to_numpy()  # -1..1, 저변동 -> 음
    eps = rng.standard_normal((n_days, n_sym)) * sig[None, :]
    r = eps.copy()
    # t일 스프레드가 다음 날 수익에 걸리도록 b를 t+1에 적용
    r[1:] += -b * z[None, :] * 0.01
    close = pd.DataFrame(30000 * np.exp(np.cumsum(r, 0)), index=idx, columns=cols)
    qv = pd.DataFrame(np.exp(rng.standard_normal((n_days, n_sym)) * 0.3) * 1e8,
                      index=idx, columns=cols)
    fund = pd.DataFrame(0.0, index=idx, columns=cols)
    return dict(close=close, qv=qv, fund=fund)


def main():
    lines = []
    # 1) 주입 검출
    for b in [0.0, 0.5, 1.0]:
        P = synth_panel(b=b, seed=3104 + int(b * 10))
        bk, _, _ = run_book(P, top=80, min_names=80, min_sig=40)
        r = bk["net"].values
        lines.append(f"inject b={b:.1f}: n={len(r)} sr={sr(r):+.3f} mean_bp={r.mean()*1e4:+.2f}")
    # 2) 위양성률 (B는 시간 때문에 300으로 줄이고, 실제 실행은 10,000)
    rej = 0
    reps = 300
    n = 1900
    for i in range(reps):
        x = RNG.standard_normal(n) * 0.018
        s = sr(x)
        br = boot_sr(x, B=300, seed=9000 + i)
        nl = null_sr(float(x.std(ddof=1)), n, B=300, seed=9500 + i)
        p = max(float((br >= s).mean()), float((nl >= s).mean()))
        rej += int(p < .05)
    lines.append(f"null false-positive rate at 5%: {rej}/{reps} = {rej/reps:.3f}")
    out = "\n".join(lines)
    open("selftest.txt", "w").write(out + "\n")
    print(out)


if __name__ == "__main__":
    main()
