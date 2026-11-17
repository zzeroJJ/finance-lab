"""r012 RF 약분 확인: 산술 회계에서 현금 이자가 노출 대조 통계량에서 사라지는지.

사전등록 projects/recession/prereg.md ## r012 §1 마지막 항.
- 산술: r_s = cash + w x, r_b = cash + wbar x  =>  차이는 (w - wbar) x, cash 소거.
- 로그: log(1+cash) + w log(1+x/(1+cash)) 형태라 소거되지 않는다. r002 가 로그로 계산해
  현금 RF=0 변형에서 Delta 가 0.8%p 움직인 이유다.
출력: cancel.json
"""
import json

import numpy as np

import acct as A

THETA = A.THETA


def main():
    us = A.load_us()
    f = A.signal(us["price"])
    w, _ = A.weights(f, THETA)
    idx = np.arange(A.START, len(w))
    cash, x, ws = us["cash"][idx], us["x"][idx], w[idx]
    wbar = ws.mean()

    # (1) 산술: 현금 포함 vs 제외
    d_with_cash = 12.0 * np.mean((cash + ws * x) - (cash + wbar * x))
    d_no_cash = 12.0 * np.mean((ws * x) - (wbar * x))
    d_formula = 12.0 * np.mean((ws - wbar) * x)

    # (2) 로그: 포함 vs 제외
    lo_s = np.log1p(cash / 100.0) * 0.0  # placeholder to keep shape clear
    del lo_s
    rs_log = (1.0 - ws) * np.log1p(cash / 100.0) + ws * np.log1p((cash + x) / 100.0)
    rb_log = (1.0 - wbar) * np.log1p(cash / 100.0) + wbar * np.log1p((cash + x) / 100.0)
    d_log_with = 12.0 * 100.0 * np.mean(rs_log - rb_log)
    rs_log0 = ws * np.log1p(x / 100.0)
    rb_log0 = wbar * np.log1p(x / 100.0)
    d_log_no = 12.0 * 100.0 * np.mean(rs_log0 - rb_log0)

    out = {
        "theta": THETA, "n": int(len(idx)), "cashshare": float(1.0 - wbar),
        "arith_with_cash": float(d_with_cash),
        "arith_no_cash": float(d_no_cash),
        "arith_formula": float(d_formula),
        "arith_gap": float(abs(d_with_cash - d_no_cash)),
        "log_with_cash": float(d_log_with),
        "log_no_cash": float(d_log_no),
        "log_gap": float(d_log_with - d_log_no),
        "cash_mean": float(cash.mean()),
        "verdict_arith_cancels": bool(abs(d_with_cash - d_no_cash) < 1e-9),
        "verdict_log_cancels": bool(abs(d_log_with - d_log_no) < 1e-9),
    }
    with open("cancel.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    for k, v in out.items():
        print("%-24s %s" % (k, v))


if __name__ == "__main__":
    main()
