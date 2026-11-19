"""r019: 이평선 청산 규칙의 지표 위계 확정과 10년 블록 부트스트랩 재판정.

사전등록 projects/recession/prereg.md ## r019.
지표: 계좌 샤프(정본) / 노출 대조(서술). r016 과 같은 규칙, 같은 표본, 구간 추정량만 120개월 블록.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "r016"))
import decade as D  # noqa: E402

BT = 2000
BLOCK = 120
BLOCK_ALT = 60


def judge(ser, w):
    full = D.seg_idx(ser, 0, 9999 * 12)
    ful = D.delta_sr(ser, w, full)
    out = {}
    for nm, blk in (("b120", BLOCK), ("b60", BLOCK_ALT), ("b12", 12)):
        boot = D.block_bootstrap(ser, w, full, BT, blk)
        p = float((1 + int((boot <= 0.0).sum())) / (len(boot) + 1))
        out[nm] = {"block": blk, "reps": BT,
                   "q05": D.pct(boot, 5), "ci95": [D.pct(boot, 2.5), D.pct(boot, 97.5)],
                   "p_one_sided_le0": p, "mean": float(boot.mean()),
                   "sd": float(boot.std(ddof=1))}
    return ful, out


def main():
    ser = D.load_us()
    f = D.signal(ser["price"])
    w = D.weights(f)
    ful, boots = judge(ser, w)

    # MDD 는 부호 있는 값(예: -45.6). 개선 = 낙폭 크기 감소 = |MDD(B0)| - |MDD(규칙)|.
    # 사전등록 §3 의 "MDD(B0) - MDD(규칙)" 는 낙폭을 크기로 읽는 관례를 따른 표기다.
    d_mdd = abs(ful["mdd_b0"]) - abs(ful["mdd"])
    cost_cagr = ful["cagr_b0"] - ful["cagr"]    # 양수면 수익 희생(%p)
    per_mdd = cost_cagr / d_mdd if d_mdd > 0 else float("nan")

    A = bool(ful["dsr"] > 0 and boots["b120"]["q05"] > 0 and boots["b120"]["p_one_sided_le0"] < 0.05)
    Bc = bool(d_mdd >= 20.0)
    C = bool(cost_cagr <= 1.0)
    if not A:
        verdict = "정보 없음"
    elif Bc and C:
        verdict = "정보 있음"
    else:
        verdict = "미확정"

    res = {
        "experiment": "r019",
        "window_end": D.ym_str(ser["month"][D.seg_idx(ser, 0, 9999 * 12)[-1]]),
        "window_start": D.ym_str(ser["month"][D.seg_idx(ser, 0, 9999 * 12)[0]]),
        "rule": {"span": 10, "reentry": "MA", "cost_bp_per_side": 10.0},
        "metric_doctrine": "계좌 샤프 정본, 노출 대조 서술",
        "full": ful,
        "bootstrap": boots,
        "mdd_gain_pp": d_mdd,
        "cagr_cost_pp": cost_cagr,
        "cagr_cost_per_mdd_pp": per_mdd,
        "conditions": {"A_dsr_q05_b120_gt0": A, "B_mdd_gain_ge20": Bc, "C_cagr_cost_le1": C},
        "verdict_script": verdict,
    }
    with open(os.path.join(HERE, "result.json"), "w") as fh:
        json.dump(res, fh, indent=2, ensure_ascii=False)
    print("dSR %+.3f  b120 q05 %+.3f ci95 [%+.3f, %+.3f] p %.4f"
          % (ful["dsr"], boots["b120"]["q05"], boots["b120"]["ci95"][0],
             boots["b120"]["ci95"][1], boots["b120"]["p_one_sided_le0"]))
    print("dMDD %+.1f  cagr cost %+.2f  per MDD %+.3f" % (d_mdd, cost_cagr, per_mdd))
    print("A %s B %s C %s -> %s" % (A, Bc, C, verdict))


if __name__ == "__main__":
    main()
