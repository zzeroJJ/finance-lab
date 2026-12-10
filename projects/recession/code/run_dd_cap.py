"""r178 실행: 래칭 낙폭 한도 대 낙폭 맞춤 상시, 미국 계좌. 사전등록 ## r178."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import projx as P  # noqa: E402
import rf_leg as R  # noqa: E402
import dd_cap as C  # noqa: E402


def main():
    ser = P.us()
    x = ser["x"]
    rf = ser["cash"]
    kbar = round(float(np.mean(rf) * 12.0), 3)
    k = kbar / 12.0
    out = {"kbar": kbar, "n": int(len(x)),
           "first": int(ser["month"][0]), "last": int(ser["month"][-1]),
           "sr_b0": P.sr(x), "mdd_b0": P.mdd(x), "cagr_b0": P.cagr(x),
           "sr_b0_ex": R.sr_ex(x, k)}

    # 주 판정
    m, w, r, b = C.main_rule(ser, x, k)
    out["main"] = m

    # 부 통계량: 이평선10
    ma = C.ma_rule(ser, x, k)
    out["ma"] = ma
    out["f_vs_ma"] = m["sr"] - ma["sr"]
    h = len(r) // 2
    rma = C.account(R.rule_w(ser, 10, 0.0), x, k)
    out["half_vs_ma"] = (P.sr(r[:h]) - P.sr(rma[:h]), P.sr(r[h:]) - P.sr(rma[h:]))
    out["nan"] = dict(latch=int(np.isnan(r).sum()), ma=int(np.isnan(rma).sum()))
    out["f_ex_latch"] = R.sr_ex(r, k) - R.sr_ex(x, k)
    out["sr_ex"] = {"latch": R.sr_ex(r, k), "ma": R.sr_ex(rma, k), "b0": R.sr_ex(x, k)}

    # 격자 (서술 전용)
    grid = []
    for i, d in enumerate(C.GRID_D):
        for j, lam in enumerate(C.GRID_LAM):
            ww = C.latch_weights(x, k, d, lam)
            rr = C.account(ww, x, k)
            g, bb = C.bench(rr, x, k)
            grid.append(dict(d=d, lam=lam, sr=P.sr(rr), sr_c=P.sr(bb), f=P.sr(rr) - P.sr(bb),
                             mdd=P.mdd(rr), cagr=P.cagr(rr), cagr_c=P.cagr(bb), g=g,
                             expo=float(ww.mean()), zero=int((ww <= 1e-12).sum())))
    out["grid"] = grid
    out["grid_pos"] = int(sum(1 for gg in grid if gg["f"] > 0))

    # 회계 민감도
    sens = {}
    for tag, kk in (("k0", 0.0), ("k405", 4.05)):
        ww = C.latch_weights(x, kk / 12.0, 0.20, 3)
        rr = C.account(ww, x, kk / 12.0)
        g, bb = C.bench(rr, x, kk / 12.0)
        sens[tag] = dict(f=P.sr(rr) - P.sr(bb), sr=P.sr(rr), sr_c=P.sr(bb), g=g)
    for tag, cost in (("c25", 0.25), ("c50", 0.5)):
        ww = C.latch_weights(x, k, 0.20, 3, cost=cost)
        rr = C.account(ww, x, k, cost=cost)
        g, bb = C.bench(rr, x, k)
        sens[tag] = dict(f=P.sr(rr) - P.sr(bb), sr=P.sr(rr), sr_c=P.sr(bb), g=g)
    ww = C.latch_weights(x, rf, 0.20, 3)
    rr = C.account_var(ww, x, rf)
    g, bb = C.bench(rr, x, rf)
    sens["rf"] = dict(f=P.sr(rr) - P.sr(bb), sr=P.sr(rr), sr_c=P.sr(bb), g=g)
    out["sens"] = sens

    # 자기검정
    repro = R.f_at(R.rule_w(ser, 10, 0.0), x, k)
    out["repro_r019"] = {kk: repro[kk] for kk in ("f", "sr", "sr_c", "g")}
    out["fp_rate"], out["fp_mean_f"] = C.selftest_false_positive(x, k)
    out["oracle_f"] = C.selftest_oracle(x, k)

    with open(os.path.join(HERE, "r178_out.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
