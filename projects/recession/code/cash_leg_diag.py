"""r172~r173 판정 밖 진단: 무위험 차감 샤프(SR_ex)와 회전·노출.

raw 샤프(mean/SD)는 rf>0이면 현금 비중이 큰 계좌를 기계적으로 유리하게 만든다.
현금 몫을 뺀 SR_ex = mean(r - rf)/SD(r)로 같은 비교를 다시 적는다.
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

OUT = os.path.join(W.ROOT, "log", "recession-bot", "cash_leg_diag.json")


def srex(r, rf):
    return float(np.sqrt(12.0) * (r - rf).mean() / r.std(ddof=1))


def main():
    rf = C.load_rf_monthly()
    ps, wmap = C.build_panel([10, 6])
    rows = []
    for tag, span in (("r172", 10), ("r173", 6)):
        A = C.align(ps, wmap[span], rf)
        w, x, rf_v = A["w"], A["x"], A["rf"]
        r_rule = C.acct(A, w, rf_v)
        g, r_c = C.match_g(A, r_rule, rf_v)
        r_b0 = rf_v + (x - rf_v)
        rows.append({
            "tag": tag, "span": span, "g": g, "expo": float(w.mean()),
            "switches": float(np.abs(np.diff(np.concatenate(([1.0], w)))).sum()),
            "sr_raw_rule": C.sharpe(r_rule), "sr_raw_c": C.sharpe(r_c),
            "sr_raw_b0": C.sharpe(r_b0),
            "sr_ex_rule": srex(r_rule, rf_v), "sr_ex_c": srex(r_c, rf_v),
            "sr_ex_b0": srex(r_b0, rf_v),
            "mdd_rule": C.mdd(r_rule), "mdd_c": C.mdd(r_c), "mdd_b0": C.mdd(r_b0),
            "cagr_rule": C.cagr(r_rule), "cagr_c": C.cagr(r_c), "cagr_b0": C.cagr(r_b0),
            "avg_rf_m": float(rf_v.mean()), "sd_x": float(x.std(ddof=1)),
            "mean_x": float(x.mean()),
            # rf 0 창 대조
            "sr_raw_rule_rf0": C.sharpe(C.acct(A, w, np.zeros(len(x)), x=x)),
            "sr_raw_c_rf0": C.sharpe(C.match_g(A, C.acct(A, w, np.zeros(len(x)), x=x), np.zeros(len(x)), x=x)[1]),
            # 같은 창 r084·r087 대조(노출 대조 없이 상시 대비)
            "sr_raw_b0_rf0": C.sharpe(x),
            "f_vs_b0": C.sharpe(r_rule) - C.sharpe(r_b0),
            "f_vs_b0_rf0": C.sharpe(C.acct(A, w, np.zeros(len(x)), x=x)) - C.sharpe(x),
        })
        print("%s g %.3f expo %.3f sw %.1f | raw SR rule %.4f c %.4f b0 %.4f | SR_ex rule %.4f c %.4f b0 %.4f | rf0 raw rule %.4f c %.4f b0 %.4f" % (
            tag, g, w.mean(), rows[-1]["switches"], rows[-1]["sr_raw_rule"], rows[-1]["sr_raw_c"],
            rows[-1]["sr_raw_b0"], rows[-1]["sr_ex_rule"], rows[-1]["sr_ex_c"], rows[-1]["sr_ex_b0"],
            rows[-1]["sr_raw_rule_rf0"], rows[-1]["sr_raw_c_rf0"], rows[-1]["sr_raw_b0_rf0"]))
    json.dump({"rows": rows}, open(OUT, "w"), ensure_ascii=False, indent=1)
    print("saved", OUT)


if __name__ == "__main__":
    main()
