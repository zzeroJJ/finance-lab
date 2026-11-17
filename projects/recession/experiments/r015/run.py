"""r015 본 실행: 1990 이전으로 규칙을 고르고 1990 이후로 판정한다.

사전등록: projects/recession/prereg.md ## r015 (N=1, 다섯 조건 전부 통과 = 정보 있음)
출력: result.json
"""
import json

import numpy as np

import split as S


def grid_rows(ser):
    out = []
    cal = S.window_idx(ser, 0, S.CAL_END)
    for span in S.SPANS:
        f = S.signal(ser["price"], span)
        for mode in S.MODES:
            w = S.weights(f, mode)
            r = S.rseries(ser, w, cal)
            out.append({"span": span, "mode": mode,
                        "cal_sr": S.sharpe(r), "cal_cagr": S.cagr(r),
                        "cal_mdd": S.mdd(r),
                        "cal_delta": S.delta(ser, w, cal),
                        "cal_cash": float(1.0 - w[cal].mean()),
                        "cal_events": len([i for i in S.events(f) if i in set(cal.tolist())])})
    return out


def judge(ser, span, mode):
    f = S.signal(ser["price"], span)
    w = S.weights(f, mode)
    idx = S.window_idx(ser, S.JUDGE_START, S.JUDGE_END)
    r = S.rseries(ser, w, idx)
    b0 = S.rseries(ser, np.ones(len(w)), idx)
    d = S.delta(ser, w, idx)
    T = len(idx)
    shifts = list(range(1, T - 11))
    shifts = sorted(set([1 + int(round(k * (T - 12) / 400.0)) for k in range(400)]))
    null = []
    for s in shifts:
        wr = np.roll(w[idx], s)
        ws = wr
        dc = np.abs(np.diff(np.insert(wr, 0, 1.0)))
        null.append(12.0 * float(np.mean((ws - ws.mean()) * ser["x"][idx] - S.COST * dc)))
    null = np.array(null)
    sd = float(np.nanstd(null, ddof=1))
    return {"span": span, "mode": mode,
            "window": S.ym_str(ser["month"][idx[0]]) + "~" + S.ym_str(ser["month"][idx[-1]]),
            "n": int(T),
            "delta": d, "p": S.pval(null, d),
            "null_mean": float(np.nanmean(null)), "null_sd": sd,
            "null_ge": int((null >= d).sum()), "n_shift": int(len(null)),
            "mde80": float(1.645 + 0.842) * sd,
            "halves": None,
            "cashshare": float(1.0 - w[idx].mean()),
            "events": int(len([i for i in S.events(f) if idx[0] <= i <= idx[-1]])),
            "acct": {"cagr": S.cagr(r), "mdd": S.mdd(r), "sr": S.sharpe(r)},
            "b0": {"cagr": S.cagr(b0), "mdd": S.mdd(b0), "sr": S.sharpe(b0)},
            "cost_drag": 12.0 * float(np.mean(S.COST * S.dw(w)[idx]))}


def main():
    ser = S.load_us()
    grid = grid_rows(ser)
    best = max(grid, key=lambda r: r["cal_sr"])
    j = judge(ser, best["span"], best["mode"])

    # 반쪽 (판정 밖 서술)
    idx = S.window_idx(ser, S.JUDGE_START, S.JUDGE_END)
    h = len(idx) // 2
    f = S.signal(ser["price"], j["span"])
    w = S.weights(f, j["mode"])
    j["halves"] = [S.delta(ser, w, idx[:h]), S.delta(ser, w, idx[h:])]
    j["halves_window"] = [S.ym_str(ser["month"][idx[0]]) + "~" + S.ym_str(ser["month"][idx[h - 1]]),
                          S.ym_str(ser["month"][idx[h]]) + "~" + S.ym_str(ser["month"][idx[-1]])]

    crit = {
        "1_delta>0": bool(j["delta"] > 0),
        "2_p<.05": bool(j["p"] < 0.05),
        "3_sr_better": bool(j["acct"]["sr"] > j["b0"]["sr"]),
        "4_mdd>=15": bool(j["acct"]["mdd"] - j["b0"]["mdd"] >= 15.0),
        "5_mde<=1.5": bool(j["mde80"] <= 1.5),
    }
    npass = int(sum(crit.values()))
    if npass == 5:
        verdict = "정보 있음"
    elif crit["1_delta>0"] and crit["2_p<.05"] and npass == 3:
        verdict = "미확정"
    else:
        verdict = "정보 없음"

    out = {"experiment": "r015", "window_end": "2026-09",
           "cost_bp_oneway": S.COST, "cal_window": "1929-01~1989-12",
           "judge_window": "1990-01~2026-09",
           "grid": grid, "selected": {"span": best["span"], "mode": best["mode"],
                                      "cal_sr": best["cal_sr"]},
           "judge": j, "criteria": crit, "npass": npass, "verdict": verdict}
    with open("result.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)

    print("selected span %d mode %s (cal SR %.3f)" % (best["span"], best["mode"], best["cal_sr"]))
    print("grid (cal SR):")
    for g in grid:
        print("  span %2d %-5s  SR %.3f  cagr %.2f  mdd %.1f  D %+.2f  cash %.2f"
              % (g["span"], g["mode"], g["cal_sr"], g["cal_cagr"], g["cal_mdd"],
                 g["cal_delta"], g["cal_cash"]))
    print()
    print("judge %s  Delta %+.3f  p %.4f  null mean %+.3f sd %.3f ge %d/%d"
          % (j["window"], j["delta"], j["p"], j["null_mean"], j["null_sd"],
             j["null_ge"], j["n_shift"]))
    print("MDE80 %.3f  halves %+.3f / %+.3f  cash %.3f  events %d"
          % (j["mde80"], j["halves"][0], j["halves"][1], j["cashshare"], j["events"]))
    print("acct cagr %.2f mdd %.1f sr %.3f  vs B0 %.2f %.1f %.3f  cost drag %.3f"
          % (j["acct"]["cagr"], j["acct"]["mdd"], j["acct"]["sr"],
             j["b0"]["cagr"], j["b0"]["mdd"], j["b0"]["sr"], j["cost_drag"]))
    print("crit", crit, "verdict", verdict)


if __name__ == "__main__":
    main()
