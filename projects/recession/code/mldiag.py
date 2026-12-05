"""r055~r064 진단: 학습 표적 창 누설 점검과 선행·후행.

판정에 쓰지 않는다. §7 한계에 적을 서술용.
1) gap: 학습행의 표적 창(i_tr+12)이 원점 i를 넘지 않게 잘라 다시 적합.
2) lag: r061 규칙 가중치를 -12 / 0 / +3 / +6 / +12개월 옮겨 ΔSR.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)

import ml1  # noqa: E402
import rcore as C  # noqa: E402


def rolling_gap(fitfn, target, X, fin, gap=12, min_train=240):
    n = X.shape[0]
    out = np.full(n, np.nan)
    base = fin & np.isfinite(target)
    ar = np.arange(n)
    for i in range(n):
        if not np.isfinite(X[i]).all():
            continue
        tr = base & (ar < i) & (ar + gap <= i)
        if tr.sum() < min_train:
            continue
        out[i] = fitfn(X[tr], target[tr], X[i])
    return out


def main():
    d = C.r027()
    month = np.asarray(d["month"])
    y = np.asarray(d["y"])
    X = np.column_stack([d["vol12"], d["ddpeak"], d["spread"], d["cape"], d["dunemp"], d["ipyoy"]])
    fin = np.isfinite(X).all(1) & np.isfinite(y)
    rm_all = C.ret_of(os.path.join(C.RAW, "spy_yahoo_1d.csv"))
    rd_all = [C.ret_of(os.path.join(C.SECT, k + ".csv")) for k in ("XLP", "XLV")]

    res = {}
    for eid, fitfn in (("r058", ml1.fit_gb_quant), ("r061", ml1.fit_lin_gb)):
        print("gap fit", eid, flush=True)
        q = rolling_gap(fitfn, y, X, fin)
        p = C.pct_rank_prev(q)
        idx, ym, rm, rds = C.window(month, p, rm_all, rd_all, start_k=C.START_K)
        r = C.evaluate(idx, ym, rm, rds, p, C.linear(), block=60, reps=2000,
                       seed=ml1.SEED0 + int(eid[1:]) - 55)
        res[eid + "_gap12"] = {"n_months": r["n_months"], "dsr": r["dsr"],
                               "p": r["boot"]["p"], "halves": r["halves_dsr"],
                               "window_start": r["window_start"], "window_end": r["window_end"]}

    with open(os.path.join(ROOT, "log", "recession-bot", "mldiag_gap.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=2, ensure_ascii=False)

    # 선행·후행: r061 가중치를 옮겨 본다
    q = ml1.rolling(ml1.fit_lin_gb, y, X, fin)
    p = C.pct_rank_prev(q)
    lagres = {}
    for lag in (-12, -6, 0, 1, 3, 6, 12):
        idx, ym, rm, rds = C.window(month, p, rm_all, rd_all, lag=lag, start_k=C.START_K)
        r = C.evaluate(idx, ym, rm, rds, p, C.linear(), block=60, reps=2000,
                       seed=ml1.SEED0 + 6, lag=lag)
        lagres[str(lag)] = {"dsr": r["dsr"], "p": r["boot"]["p"]}

    out = {"experiment": "diag_r055_r064", "gap12": res, "lag_r061": lagres}
    path = os.path.join(ROOT, "log", "recession-bot", "mldiag_r055_r064.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
