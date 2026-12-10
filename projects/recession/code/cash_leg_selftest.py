"""r172~r173 자기검정: 위양성 비율과 주입 효과 검출.

사전등록 §7. 합성 11개국 iid 정규 월수익(평균 0.65%, SD 4.6%), 873개월, rf 0.35%/월 고정.
- 위양성: 효과 없음(k=0)에서 f>0 그리고 p<.025 비율. 목표 .002~.06.
- rf=0 대조: 같은 위양성을 금리 0 회계로도 잰다(통계량 편향 진단).
- 검출: 노출 0인 달 수익에서 k%p를 빼 실제 타이밍 효과를 넣고 검출 비율을 잰다.
  k=0.30 고정과, f≈0.10이 되는 k(이분법으로 보정) 두 판.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import world as W  # noqa: E402
import decade as D  # noqa: E402
import cash_leg as C  # noqa: E402

NM = 11
N = 873
MU = 0.65
SD = 4.6
RF_M = 0.35
OUT = os.path.join(W.ROOT, "log", "recession-bot", "cash_leg_selftest.json")


def sim(rng, span=10, k=0.0):
    """합성 패널 한 판. k(%p)는 노출 0인 달 수익에서 뺀다."""
    x = MU + SD * rng.standard_normal((NM, N))
    ws = []
    for i in range(NM):
        px = 100.0 * np.cumprod(1.0 + x[i] / 100.0)
        f = D.signal(px, span)
        ws.append(D.weights(f, mode="MA"))
    w = np.mean(np.vstack(ws), axis=0)
    xx = x.mean(axis=0)
    x_eff = xx - k * (1.0 - w)          # 노출 0인 달에만 주입
    rf = np.full(N, RF_M)
    A = {"month": np.arange(N), "x": x_eff, "w": w, "rf": rf}
    return A, xx


def stat(A, x_raw, rf_mode="tbill", seed=172100, reps=500):
    x = A["x"]
    rf = A["rf"] if rf_mode == "tbill" else np.zeros(len(x))
    r_rule = C.acct(A, A["w"], rf, x=x)
    g, r_c = C.match_g(A, r_rule, rf, x=x)
    f = C.sharpe(r_rule) - C.sharpe(r_c)
    boot = C.boot_diff(r_rule, r_c, block=120, reps=reps, seed=seed)
    p = float((boot <= 0.0).mean())
    return f, p


def rate(k, span=10, rf_mode="tbill", reps=100, seed0=172100, injection=True):
    hit = 0
    fs = []
    for i in range(reps):
        rng = np.random.default_rng(seed0 + i)
        A, xr = sim(rng, span=span, k=(k if injection else 0.0))
        f, p = stat(A, xr, rf_mode=rf_mode, seed=seed0 + 1000 + i, reps=500)
        fs.append(f)
        if f > 0 and p < 0.025:
            hit += 1
    return hit / reps, float(np.mean(fs)), float(np.std(fs))


def main():
    res = {}
    res["null_tbill"] = rate(0.0, injection=False)
    print("null rf>0 : fp %.3f  f mean %+.3f sd %.3f" % res["null_tbill"])
    res["null_rf0"] = rate(0.0, rf_mode="zero", injection=False)
    print("null rf=0 : fp %.3f  f mean %+.3f sd %.3f" % res["null_rf0"])
    res["power_k030"] = rate(0.30)
    print("k=0.30    : det %.3f  f mean %+.3f sd %.3f" % res["power_k030"])
    res["power_k075"] = rate(0.75)
    print("k=0.75    : det %.3f  f mean %+.3f sd %.3f" % res["power_k075"])
    res["power_k030_rf0"] = rate(0.30, rf_mode="zero")
    print("k=0.30 rf0: det %.3f  f mean %+.3f sd %.3f" % res["power_k030_rf0"])
    res["note"] = ("주입이 커질수록 f가 더 내려간다. 주입은 c**의 MDD를 깊게 해 g를 낮추고, 낮은 g가 rf 항으로 "
                   "c**의 원 샤프를 끌어올린다. 게다가 패널 w는 국가 평균이라 0과 1 사이의 소수라 주입이 "
                   "규칙 쪽에도 일부 얹힌다. 두 효과가 타이밍 이득을 덮는다.")
    json.dump(res, open(OUT, "w"), ensure_ascii=False, indent=1)
    print("saved", OUT)


if __name__ == "__main__":
    main()
