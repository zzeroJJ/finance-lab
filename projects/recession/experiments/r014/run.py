"""r014 본 실행: 표본 밖 6개국에서 MA 재진입 우위 판정.

사전등록: projects/recession/prereg.md ## r014 (N=1, p < .05 단측 '>')
출력: result.json
"""
import json

import numpy as np

import holdout as H


def per_country(ser):
    f = H.signal(ser["price"])
    idx = np.arange(H.start_index(ser), len(ser["price"]))
    w = {m: H.weights(f, m) for m in H.MODES}
    d = {m: H.delta(ser, w[m], idx) for m in H.MODES}
    return {"code": ser["code"], "name": ser["name"],
            "window": H.ym_str(ser["month"][idx[0]]) + "~" + H.ym_str(ser["month"][idx[-1]]),
            "n": int(len(idx)), "events": len(H.events(f)),
            "delta": d, "D": d["MA"] - d["FIX12"],
            "cash_ma": float(1.0 - w["MA"][idx].mean()),
            "cash_fix": float(1.0 - w["FIX12"][idx].mean()),
            "idx": idx, "w": w, "f": f}


def pooled_D(rows):
    return float(np.mean([r["D"] for r in rows]))


def pooled_delta(rows, mode):
    return float(np.mean([r["delta"][mode] for r in rows]))


def null_pooled(rows):
    """두 마스크를 같은 이동량으로 함께 옮긴 귀무."""
    shifts = []
    for r in rows:
        t = len(r["idx"])
        shifts.append(t - H.START - 1)
    s_min = min(shifts)
    out = []
    for s in range(1, s_min + 1):
        ds = []
        for r in rows:
            idx = r["idx"]
            f = r["f"]
            wm = np.roll(r["w"]["MA"], s)[idx]
            wf = np.roll(r["w"]["FIX12"], s)[idx]
            x = r["ser"]["x"][idx]
            dm = 12.0 * float(np.mean((wm - wm.mean()) * x))
            df = 12.0 * float(np.mean((wf - wf.mean()) * x))
            ds.append(dm - df)
        out.append(float(np.mean(ds)))
    return np.array(out)


def halves_pooled(rows):
    a, b = [], []
    for r in rows:
        idx = r["idx"]
        h = len(idx) // 2
        x = r["ser"]["x"]
        for part, store in ((idx[:h], a), (idx[h:], b)):
            wm = r["w"]["MA"][part]
            wf = r["w"]["FIX12"][part]
            dm = 12.0 * float(np.mean((wm - wm.mean()) * x[part]))
            df = 12.0 * float(np.mean((wf - wf.mean()) * x[part]))
            store.append(dm - df)
    return float(np.mean(a)), float(np.mean(b))


def main():
    sers = H.load_all()
    rows = []
    for ser in sers:
        r = per_country(ser)
        r["ser"] = ser
        rows.append(r)

    D = pooled_D(rows)
    null = null_pooled(rows)
    p = H.pval(null, D, ">")
    sd = float(np.nanstd(null, ddof=1))
    mde = 2.802 * sd
    h1, h2 = halves_pooled(rows)
    dma = pooled_delta(rows, "MA")
    dfx = pooled_delta(rows, "FIX12")

    crit = {"1_D>0": bool(D > 0), "2_p<.05": bool(p < 0.05),
            "3_mde<=1.5": bool(mde <= 1.5),
            "4_halves_both>0": bool(h1 > 0 and h2 > 0),
            "5_pooled_MA>0": bool(dma > 0)}
    if all(crit.values()):
        verdict = "정보 있음"
    elif crit["1_D>0"] and crit["2_p<.05"] and crit["4_halves_both>0"] \
            and crit["3_mde<=1.5"] and not crit["5_pooled_MA>0"]:
        verdict = "미확정"
    else:
        verdict = "정보 없음"

    out = {
        "experiment": "r014",
        "window_end": H.ym_str(max(int(s["month"][-1]) for s in sers)),
        "D": D, "pooled_delta_MA": dma, "pooled_delta_FIX12": dfx,
        "p_one_sided_greater": p,
        "null_mean": float(np.nanmean(null)), "null_sd": sd,
        "null_min": float(np.nanmin(null)), "null_max": float(np.nanmax(null)),
        "null_n": int(len(null)), "null_ge_obs": int((null >= D).sum()),
        "mde80": float(mde), "halves": [h1, h2], "criteria": crit,
        "npass": int(sum(crit.values())), "verdict": verdict,
        "countries": [{k: r[k] for k in ("code", "name", "window", "n", "events",
                                         "delta", "D", "cash_ma", "cash_fix")}
                      for r in rows],
    }
    with open("result.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)

    print("D %+.3f  p %.4f  null mean %+.3f sd %.3f range [%.2f, %.2f]  ge %d/%d"
          % (D, p, out["null_mean"], sd, out["null_min"], out["null_max"],
             out["null_ge_obs"], len(null)))
    print("MDE80 %.3f  halves %+.3f / %+.3f  crit %s  verdict %s"
          % (mde, h1, h2, crit, verdict))
    print("pooled MA %+.3f  FIX12 %+.3f" % (dma, dfx))
    for r in rows:
        print("  %-4s %-8s %s n %3d ev %2d  MA %+7.2f FIX12 %+7.2f  D %+7.2f  cash %.2f/%.2f"
              % (r["code"], r["name"], r["window"], r["n"], r["events"],
                 r["delta"]["MA"], r["delta"]["FIX12"], r["D"],
                 r["cash_ma"], r["cash_fix"]))


if __name__ == "__main__":
    main()
