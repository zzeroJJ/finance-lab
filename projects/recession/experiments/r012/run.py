"""r012 본 실행: 현금 이자 축. θ=10 규칙에 실현 단기금리를 붙인 계좌 회계.

사전등록: projects/recession/prereg.md ## r012 ([사후 설계], 잠금 θ=10, p < .0083)
출력: result.json
"""
import json

import numpy as np

import acct as A

THETA = A.THETA
SPLIT = 1990 * 12  # 1990-01


def row(ser, theta=THETA):
    f = A.signal(ser["price"])
    w, ev = A.weights(f, theta)
    idx = np.arange(A.START, len(w))
    r = A.acct(ser, w, idx)
    r["events"] = len(ev)
    r["name"] = ser["name"]
    r["window"] = A.ym_str(ser["month"][idx[0]]) + "~" + A.ym_str(ser["month"][idx[-1]])
    return r, w, idx


def main():
    sers = A.load_all()
    us, intl = sers[0], sers[1:]

    f = A.signal(us["price"])
    w, ev = A.weights(f, THETA)
    idx = np.arange(A.START, len(w))

    full = A.acct(us, w, idx)
    full["events"] = len(ev)
    full["window"] = A.ym_str(us["month"][idx[0]]) + "~" + A.ym_str(us["month"][idx[-1]])

    sub = idx[us["month"][idx] >= SPLIT]
    late = A.acct(us, w, sub)
    late["window"] = A.ym_str(us["month"][sub[0]]) + "~" + A.ym_str(us["month"][sub[-1]])

    early = idx[us["month"][idx] < SPLIT]
    early_r = A.acct(us, w, early)
    early_r["window"] = A.ym_str(us["month"][early[0]]) + "~" + A.ym_str(us["month"][early[-1]])

    noint = A.acct_nointerest(us, w, idx)
    noint_late = A.acct_nointerest(us, w, sub)

    # 고정 현금 w=0 (판정 밖 대조)
    zero = A.acct(us, np.zeros_like(w), idx)
    zero_hi = 12.0 * float(((-1.0) * us["x"][idx])[us["cash"][idx] >= A.HI_RATE].mean())

    # 귀무: 원형 이동 전수
    S = len(idx) - 12
    shifts = list(range(1, S + 1))
    null_g, null_hi = A.null_shifts(us, w, idx, shifts)
    p_hi = A.pval(null_hi, full["G_hi"])
    p_g = A.pval(null_g, full["G"])

    crit = {
        "1_Ghi>=0": bool(full["G_hi"] >= 0),
        "2_G>=-0.5": bool(full["G"] >= -0.5),
        "3_mdd>=15": bool(full["mdd_improve"] >= 15.0),
        "4_p<.0083": bool(p_hi < 0.0083),
        "5_late_1and3": bool(late["G_hi"] >= 0 and late["mdd_improve"] >= 15.0),
    }
    npass = sum(crit.values())

    # 민감도 (판정 밖)
    sens = {"hi_rate": {}, "theta": {}}
    for hr in [3.0, 4.0, 5.0, 6.0]:
        m = us["cash"][idx] >= hr / 12.0
        sens["hi_rate"]["%g" % hr] = {
            "G_hi": 12.0 * float(((w[idx] - 1.0) * us["x"][idx])[m].mean()),
            "n": int(m.sum())}
    for th in [0.0, 5.0, 15.4, 20.0, 25.0]:
        r, _, _ = row(us, th)
        sens["theta"]["%g" % th] = {"G": r["G"], "G_hi": r["G_hi"],
                                    "mdd_improve": r["mdd_improve"],
                                    "cashshare": r["cashshare"], "events": r["events"]}

    intl_rows = []
    for s in intl:
        r, _, _ = row(s)
        intl_rows.append(r)

    out = {
        "experiment": "r012", "theta": THETA, "post_hoc": True,
        "window_end": A.ym_str(us["month"][idx[-1]]), "shifts": S,
        "criteria": crit, "npass": npass,
        "us_full": full, "us_late": late, "us_early": early_r,
        "no_interest": noint, "no_interest_late": noint_late,
        "cash_only": {"G": zero["G"], "G_hi": zero_hi, "mdd_s": zero["mdd_s"]},
        "p_hi": p_hi, "p_G": p_g,
        "null_hi_q": {"mean": float(np.nanmean(null_hi)),
                      "sd": float(np.nanstd(null_hi, ddof=1)),
                      "q05": float(np.nanpercentile(null_hi, 5)),
                      "q50": float(np.nanpercentile(null_hi, 50)),
                      "q95": float(np.nanpercentile(null_hi, 95))},
        "null_g_q": {"mean": float(np.nanmean(null_g)),
                     "sd": float(np.nanstd(null_g, ddof=1)),
                     "q05": float(np.nanpercentile(null_g, 5)),
                     "q50": float(np.nanpercentile(null_g, 50)),
                     "q95": float(np.nanpercentile(null_g, 95))},
        "intl": intl_rows, "sens": sens,
    }
    with open("result.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)

    print("theta %.1f  window %s  shifts %d" % (THETA, full["window"], S))
    print("US  cashshare %.3f  events %d  hi_n %d  hi_rate_mean %.2f  lo %.2f"
          % (full["cashshare"], full["events"], full["hi_n"],
             full["hi_rate_mean"], full["lo_rate_mean"]))
    print("G %+.3f  (cagr_s %.2f vs b0 %.2f)  p_G %.4f" %
          (full["G"], full["cagr_s"], full["cagr_b0"], p_g))
    print("G_hi %+.3f  p_hi %.4f  null sd %.3f q05 %+.3f q95 %+.3f" %
          (full["G_hi"], p_hi, float(np.nanstd(null_hi, ddof=1)),
           float(np.nanpercentile(null_hi, 5)), float(np.nanpercentile(null_hi, 95))))
    print("MDD %.2f vs B0 %.2f  improve %+.2f  SR %.3f vs %.3f" %
          (full["mdd_s"], full["mdd_b0"], full["mdd_improve"], full["sr_s"], full["sr_b0"]))
    print("late  %s  G %+.3f  G_hi %+.3f  mdd_improve %+.2f" %
          (late["window"], late["G"], late["G_hi"], late["mdd_improve"]))
    print("early %s  G %+.3f  G_hi %+.3f  mdd_improve %+.2f" %
          (early_r["window"], early_r["G"], early_r["G_hi"], early_r["mdd_improve"]))
    print("no-interest  G %+.3f  mdd_improve %+.2f  | late G %+.3f mdd %+.2f" %
          (noint["G"], noint["mdd_improve"], noint_late["G"], noint_late["mdd_improve"]))
    print("cash-only G %+.3f  G_hi %+.3f  mdd %.2f" % (zero["G"], zero_hi, zero["mdd_s"]))
    print("criteria", crit)
    for k, v in sens["hi_rate"].items():
        print("  hi_rate %s  G_hi %+.3f  n %d" % (k, v["G_hi"], v["n"]))
    for k, v in sens["theta"].items():
        print("  theta %5s  G %+.3f  G_hi %+.3f  mdd %+.1f  cash %.3f  ev %d" %
              (k, v["G"], v["G_hi"], v["mdd_improve"], v["cashshare"], v["events"]))
    for r in intl_rows:
        print("  %s  %s  cash %.2f  ev %2d  G %+.2f  mdd %+.1f" %
              (r["name"], r["window"], r["cashshare"], r["events"],
               r["G"], r["mdd_improve"]))


if __name__ == "__main__":
    main()
