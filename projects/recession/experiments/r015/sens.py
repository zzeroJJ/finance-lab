"""r015 §5 민감도(판정 밖).

- 비용 5bp·20bp
- 보정 구간을 1950-01~1989-12로 바꿨을 때 고르는 규칙
- 11개국 pooled(창 끝 2026-10) 같은 규칙
출력: sens.json
"""
import json

import numpy as np

import split as S

CAL2 = 1950 * 12


def grid_rows(ser, cal_lo, cal_hi):
    out = []
    cal = S.window_idx(ser, cal_lo, cal_hi)
    for span in S.SPANS:
        f = S.signal(ser["price"], span)
        for mode in S.MODES:
            w = S.weights(f, mode)
            r = S.rseries(ser, w, cal)
            out.append({"span": span, "mode": mode, "cal_sr": S.sharpe(r)})
    return out


def main():
    ser = S.load_us()
    res = {}

    g2 = grid_rows(ser, CAL2, S.CAL_END)
    b2 = max(g2, key=lambda r: r["cal_sr"])
    res["cal_1950"] = {"selected": b2, "grid": g2}

    span, mode = 10, "MA"
    f = S.signal(ser["price"], span)
    w = S.weights(f, mode)
    idx = S.window_idx(ser, S.JUDGE_START, S.JUDGE_END)
    costs = {}
    for c in [0.05, 0.1, 0.2]:
        r = S.rseries(ser, w, idx, cost=c)
        costs[str(c)] = {"delta": S.delta(ser, w, idx, cost=c),
                         "cagr": S.cagr(r), "mdd": S.mdd(r), "sr": S.sharpe(r)}
    res["cost"] = costs

    b0 = S.rseries(ser, np.ones(len(w)), idx)
    res["b0"] = {"cagr": S.cagr(b0), "mdd": S.mdd(b0), "sr": S.sharpe(b0)}

    intl = []
    for nm in S.INTL:
        s2 = S.load_country(nm)
        f2 = S.signal(s2["price"], span)
        w2 = S.weights(f2, mode)
        ix2 = S.window_idx(s2, S.JUDGE_START, S.JUDGE_END)
        if len(ix2) < 120:
            continue
        intl.append({"name": nm, "n": int(len(ix2)), "delta": S.delta(s2, w2, ix2),
                     "cash": float(1.0 - w2[ix2].mean()),
                     "cagr": S.cagr(S.rseries(s2, w2, ix2)),
                     "b0_cagr": S.cagr(S.rseries(s2, np.ones(len(w2)), ix2))})
    res["intl_1990"] = intl
    res["intl_pooled_delta"] = float(np.mean([x["delta"] for x in intl])) if intl else None

    with open("sens.json", "w") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
    print("cal1950 selected span %d mode %s (SR %.3f)" % (b2["span"], b2["mode"], b2["cal_sr"]))
    for c, v in costs.items():
        print("cost %4s bp  D %+.3f  cagr %.2f  mdd %.1f  sr %.3f" %
              (c, v["delta"], v["cagr"], v["mdd"], v["sr"]))
    print("B0 cagr %.2f mdd %.1f sr %.3f" % (res["b0"]["cagr"], res["b0"]["mdd"], res["b0"]["sr"]))
    print("intl 1990+ pooled D %+.3f  n %d" % (res["intl_pooled_delta"], len(intl)))
    for x in intl:
        print("  %-3s D %+.2f cash %.2f cagr %.2f vs %.2f" %
              (x["name"], x["delta"], x["cash"], x["cagr"], x["b0_cagr"]))


if __name__ == "__main__":
    main()
