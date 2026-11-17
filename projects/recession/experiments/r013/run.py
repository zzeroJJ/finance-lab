"""r013 본 실행: 같은 청산 사건에 네 가지 재진입 시점.

사전등록: projects/recession/prereg.md ## r013 (잠금, N=1, p < .05 단측)
출력: result.json
"""
import json

import numpy as np

import reentry as R


def build(ser):
    f = R.signal(ser["price"])
    idx = np.arange(R.START, len(ser["price"]))
    ws = {m: R.weights(f, m) for m in R.MODES}
    d = {m: R.delta(ser, ws[m], idx) for m in R.MODES}
    return f, idx, ws, d


def pooled_delta(rows, mode):
    return float(np.mean([r["delta"][mode] for r in rows]))


def pooled_diff(rows):
    v = [r["delta"]["MA"] - r["delta"]["FIX12"] for r in rows]
    return float(np.mean(v))


def null_diff(rows, shifts):
    out = []
    for s in shifts:
        diffs = []
        for r in rows:
            idx = r["idx"]
            wm = np.roll(r["w"]["MA"], s)[idx]
            wf = np.roll(r["w"]["FIX12"], s)[idx]
            x = r["ser"]["x"][idx]
            dm = 12.0 * float(np.mean((wm - wm.mean()) * x))
            df = 12.0 * float(np.mean((wf - wf.mean()) * x))
            diffs.append(dm - df)
        out.append(float(np.mean(diffs)))
    return np.array(out)


def main():
    sers = R.load_all()
    rows = []
    for ser in sers:
        f, idx, ws, d = build(ser)
        rows.append({"ser": ser, "name": ser["name"], "idx": idx, "w": ws, "delta": d,
                     "window": R.ym_str(ser["month"][idx[0]]) + "~" + R.ym_str(ser["month"][idx[-1]]),
                     "n": int(len(idx)),
                     "events": len(R.events(f)),
                     "cashshare": float(np.mean([1.0 - ws[m][idx].mean() for m in R.MODES]))})

    us, intl = rows[0], rows[1:]
    keys = ["MA", "FIX12", "FIX6", "FLIP"]
    pooled = {m: pooled_delta(intl, m) for m in keys}
    usd = {m: us["delta"][m] for m in keys}
    D_obs = pooled_diff(intl)
    T = min(len(r["idx"]) for r in intl)
    shifts = list(range(1, T - 12 + 1))
    null = null_diff(intl, shifts)
    p = R.pval(null, D_obs, "<")
    sd = float(np.nanstd(null, ddof=1))
    mde = 2.802 * sd

    h1 = pooled_diff([dict(delta={k: r["delta"][k] for k in keys},
                            idx=r["idx"][:len(r["idx"]) // 2]) for r in intl])
    # 반쪽은 국가별 창을 반으로 가른 뒤 pooled 를 다시 계산한다
    halves = []
    for part in (0, 1):
        sub = []
        for r in intl:
            idx = r["idx"]
            h = len(idx) // 2
            cut = idx[:h] if part == 0 else idx[h:]
            dm = R.delta(r["ser"], r["w"]["MA"], cut)
            df = R.delta(r["ser"], r["w"]["FIX12"], cut)
            sub.append(dm - df)
        halves.append(float(np.mean(sub)))

    crit = {"1_D<0": D_obs < 0,
            "2_p<.05": p < 0.05,
            "3_mde<=1.5": mde <= 1.5,
            "4_halves_both<0": halves[0] < 0 and halves[1] < 0}
    npass = int(sum(crit.values()))
    if crit["1_D<0"] and crit["2_p<.05"] and crit["4_halves_both<0"] and not crit["3_mde<=1.5"]:
        verdict = "미확정"
    elif crit["1_D<0"] and crit["2_p<.05"] and not crit["4_halves_both<0"]:
        verdict = "미확정"
    elif crit["1_D<0"] and crit["2_p<.05"]:
        verdict = "정보 있음"
    elif (not crit["1_D<0"]) and crit["2_p<.05"]:
        verdict = "정보 있음(반대 방향)"
    else:
        verdict = "정보 없음"

    # 계좌 수익 (미국, B0 대비). 노출 대조와 달리 계좌 수익은 현금 포함.
    cash = us["ser"]["cash"][us["idx"]]
    x = us["ser"]["x"][us["idx"]]
    acct = {"B0": {"cagr": R.cagr(cash + x), "mdd": R.mdd(cash + x),
                   "sr": R.sharpe(cash + x)}}
    for m in ["MA", "FIX12", "FIX6"]:
        w = us["w"][m][us["idx"]]
        r = cash + w * x
        acct[m] = {"cagr": R.cagr(r), "mdd": R.mdd(r), "sr": R.sharpe(r),
                   "cashshare": float(1.0 - w.mean())}

    out = {"experiment": "r013", "window_end": "2026-09",
           "primary": "D = Delta(MA) - Delta(FIX12), pooled 11개국",
           "pooled": pooled, "us": usd,
           "D": D_obs, "p_one_sided_less": p,
           "null_mean": float(np.nanmean(null)), "null_sd": sd,
           "null_min": float(np.nanmin(null)), "null_max": float(np.nanmax(null)),
           "null_le_obs": int((null <= D_obs).sum()), "null_n": int(len(null)),
           "shifts": len(shifts), "mde80": mde, "halves": halves,
           "criteria": crit, "npass": npass, "verdict": verdict,
           "us_account": acct,
           "countries": [{"name": r["name"], "window": r["window"], "n": r["n"],
                          "events": r["events"],
                          "delta": r["delta"]} for r in rows]}
    out["ma_beats_fix12"] = sum(1 for r in rows
                                if r["delta"]["MA"] > r["delta"]["FIX12"])
    out["countries_measured"] = len(rows)
    with open("result.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)

    print("D %.3f  p %.4f  null mean %.3f sd %.3f range [%.2f, %.2f]  le %d/%d" %
          (D_obs, p, out["null_mean"], sd, out["null_min"], out["null_max"],
           out["null_le_obs"], out["null_n"]))
    print("MDE80 %.3f  halves %.3f / %.3f  crit %s  verdict %s" %
          (mde, halves[0], halves[1], crit, verdict))
    for m in keys:
        print("  pooled %-5s %+.3f   us %+.3f" % (m, pooled[m], usd[m]))
    for m in acct:
        a = acct[m]
        print("  acct %-5s cagr %.2f mdd %.2f sr %.3f cash %.3f" %
              (m, a["cagr"], a["mdd"], a["sr"], a.get("cashshare", 0.0)))
    print("MA > FIX12 in %d/%d countries" % (out["ma_beats_fix12"], out["countries_measured"]))
    for r in rows:
        print("   %-3s %s n %4d ev %2d  MA %+.2f FIX12 %+.2f FIX6 %+.2f FLIP %+.2f" %
              (r["name"], r["window"], r["n"], r["events"], r["delta"]["MA"],
               r["delta"]["FIX12"], r["delta"]["FIX6"], r["delta"]["FLIP"]))


if __name__ == "__main__":
    main()
