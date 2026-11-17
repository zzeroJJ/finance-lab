"""r016 본 실행: 계좌 샤프 재판정 + 10년 구간 분해.

사전등록: projects/recession/prereg.md ## r016 (조건 A·B·C)
출력: result.json
"""
import json

import numpy as np

import decade as D

BT = 2000
BLOCK = 12


def main():
    ser = D.load_us()
    f = D.signal(ser["price"])
    w = D.weights(f)
    full = D.seg_idx(ser, 0, 9999 * 12)

    seg = []
    for lo, hi, nm in D.SEGMENTS:
        idx = D.seg_idx(ser, lo, hi)
        if len(idx) < 24:
            continue
        d = D.delta_sr(ser, w, idx)
        d["name"] = nm
        d["window"] = D.ym_str(ser["month"][idx[0]]) + "~" + D.ym_str(ser["month"][idx[-1]])
        seg.append(d)

    ful = D.delta_sr(ser, w, full)
    boot = D.block_bootstrap(ser, w, full, BT, BLOCK)
    p = float((1 + int((boot <= 0.0).sum())) / (len(boot) + 1))
    lo95, hi95 = D.pct(boot, 2.5), D.pct(boot, 97.5)
    mde = 2.802 * float(boot.std(ddof=1))

    base = seg[0]["dsr"]
    share = float(seg[0]["dsr"] / ful["dsr"]) if ful["dsr"] > 0 else float("nan")
    last = [s for s in seg if s["name"] == "1990-2026"][0]

    A = bool(ful["dsr"] > 0 and lo95 > 0 and p < 0.05)
    Bc = bool(share > 0.50) if ful["dsr"] > 0 else False
    C = bool(last["dsr"] <= 0.05)
    if not A:
        verdict = "정보 없음"
    elif Bc and C:
        verdict = "정보 있음"
    else:
        verdict = "미확정"

    costs = {}
    for c in [0.05, 0.1, 0.2]:
        costs["%.2f" % c] = D.delta_sr(ser, w, full, c)["dsr"]

    out = {"experiment": "r016", "prereg_commit": "PENDING",
           "window_end": D.ym_str(ser["month"][full[-1]]),
           "window_start": D.ym_str(ser["month"][full[0]]),
           "n_full": int(len(full)), "events": len(D.events(f)),
           "rule": {"span": 10, "reentry": "MA", "cost_bp_per_side": 10.0},
           "full": ful, "segments": seg,
           "bootstrap": {"reps": BT, "block": BLOCK, "p_one_sided_le0": p,
                         "ci95": [lo95, hi95], "mean": float(boot.mean()),
                         "sd": float(boot.std(ddof=1))},
           "mde80_dsr": mde,
           "share_from_1929_1949": share,
           "conditions": {"A_full_dsr_gt0": A, "B_share_1929_1949_gt50": Bc,
                          "C_1990_2026_dsr_le_0.05": C},
           "verdict_script": verdict,
           "cost_sensitivity": costs,
           "caveats": ["전 구간 사용 = 표본 안. 등급 서술.",
                       "가격지수(배당 없음) - 규칙에 유리한 방향",
                       "구간마다 사건 한두 개, 분해는 서술"]}
    with open("result.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)

    print("full  SR %.3f vs B0 %.3f  dSR %+.3f  boot p %.4f ci [%+.3f, %+.3f] MDE %.3f"
          % (ful["sr"], ful["sr_b0"], ful["dsr"], p, lo95, hi95, mde))
    print("share 1929-1949 %.3f   A %s B %s C %s  verdict %s" % (share, A, Bc, C, verdict))
    for s in seg:
        print("  %-9s %s n %3d SR %.3f vs %.3f dSR %+.3f cagr %.2f vs %.2f mdd %.1f vs %.1f cash %.2f"
              % (s["name"], s["window"], s["n"], s["sr"], s["sr_b0"], s["dsr"],
                 s["cagr"], s["cagr_b0"], s["mdd"], s["mdd_b0"], s["cash"]))
    print("cost 5bp %+.3f  10bp %+.3f  20bp %+.3f" % (costs["0.05"], costs["0.10"], costs["0.20"]))


if __name__ == "__main__":
    main()
