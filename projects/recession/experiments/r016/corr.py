"""r013·r014 정정 계산(판정 밖): 같은 규칙을 룩어헤드 없는 규약으로 다시 잰다.

r013·r014 는 복귀 판정 달의 수익률까지 현금으로 두는 규약을 썼다(f_t 를 t월 수익률에 적용
= 룩어헤드). r016 에서 잡았다. 두 실험의 표를 같은 규칙·같은 자료로 다시 계산해 차이를 적는다.
출력: correction.json
"""
import json
import os
import sys

import numpy as np

import decade as D

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "r014"))
sys.path.insert(0, os.path.join(HERE, "..", "r013"))
import reentry as R13

BUNDLE = D.BUNDLE
INTL = ["au", "ca", "ch", "de", "fr", "gb", "it", "jp", "kr", "nl", "se"]
HOLD6 = ["hsi", "sti", "bvsp", "ibex", "twii", "bsesn"]
COST = 0.1
MODES = ["MA", "FIX12", "FIX6", "FLIP"]


def load_country(nm, monthly):
    """월별 파일은 (날짜, 값), 일별 파일은 (날짜, 시/고/저/종) -> 월말 종가."""
    px = {}
    path = os.path.join(BUNDLE, nm + ".csv")
    with open(path) as fh:
        head = next(fh)
        ncol = len(head.split(","))
        if ncol >= 5:
            for line in fh:
                c = line.split(",")
                if len(c) < 5:
                    continue
                try:
                    px[D.mk(c[0])] = float(c[4])
                except ValueError:
                    continue
        else:
            for line in fh:
                c = line.split(",")
                if len(c) < 2:
                    continue
                try:
                    px[D.mk(c[0])] = float(c[1])
                except ValueError:
                    continue
    keys = sorted(px)
    p = np.array([px[k] for k in keys])
    r = 100.0 * np.log(p[1:] / p[:-1])
    return {"name": nm, "month": np.array(keys[1:]), "price": p[1:], "x": r,
            "cash": np.zeros(len(r))}


def wof(f, m):
    if m == "MA":
        return D.weights(f, "MA")
    if m == "FIX12":
        return D.weights(f, "FIX12", hold=12)
    if m == "FIX6":
        return D.weights(f, "FIX6", hold=6)
    return D.weights(f, "FLIP", flip=5.0)


def run_set(sers, span, label):
    out = []
    for ser in sers:
        f = D.signal(ser["price"], span)
        idx = np.arange(span, len(ser["price"]))
        rows = {}
        for m in MODES:
            w = wof(f, m)
            d = D.delta_sr(ser, w, idx)
            rows[m] = {"delta": 12.0 * float(np.mean(
                (w[idx] - w[idx].mean()) * ser["x"][idx] - COST * np.abs(
                    w[idx] - np.concatenate(([1.0], w[idx][:-1]))))),
                "cagr": d["cagr"], "mdd": d["mdd"], "sr": d["sr"], "cash": d["cash"]}
        out.append({"name": ser["name"],
                    "window": D.ym_str(ser["month"][idx[0]]) + "~" + D.ym_str(ser["month"][idx[-1]]),
                    "n": int(len(idx)), "rows": rows})
    pooled = {m: float(np.mean([r["rows"][m]["delta"] for r in out])) for m in MODES}
    return {"label": label, "span": span, "countries": out, "pooled": pooled}


def main():
    us = D.load_us()
    us["name"] = "us"
    intl = [load_country(nm, True) for nm in INTL]
    hold = [load_country(nm, False) for nm in HOLD6]

    res = {"cost_bp_per_side": COST, "rule_span": 10,
           "note": "사전등록·판정 아님. r013·r014 표를 룩어헤드 없는 규약으로 다시 계산"}

    a = run_set([us] + intl, 10, "r013 12개국")
    res["r013"] = a
    res["r013"]["pooled_MA_minus_FIX12"] = a["pooled"]["MA"] - a["pooled"]["FIX12"]

    b = run_set(hold, 10, "r014 6개국")
    res["r014"] = b
    res["r014"]["pooled_D"] = b["pooled"]["MA"] - b["pooled"]["FIX12"]
    res["r014"]["positive"] = sum(1 for c in b["countries"]
                                  if c["rows"]["MA"]["delta"] - c["rows"]["FIX12"]["delta"] > 0)

    # 초안(룩어헤드) 규약과의 차이
    f = D.signal(us["price"], 10)
    idx = np.arange(10, len(us["price"]))
    dis = {}
    for m in MODES:
        wc = wof(f, m)
        wl = R13.weights(f, m)
        dc = D.delta_sr(us, wc, idx)
        dl = D.delta_sr(us, wl, idx)
        dis[m] = {"sr_canon": dc["sr"], "sr_look": dl["sr"],
                  "dsr_canon": dc["dsr"], "dsr_look": dl["dsr"],
                  "cagr_canon": dc["cagr"], "cagr_look": dl["cagr"],
                  "cash_canon": dc["cash"], "cash_look": dl["cash"],
                  "months_diff": int((wc != wl).sum())}
    res["us_rule_discrepancy"] = dis

    with open("correction.json", "w") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)

    for key in ["r013", "r014"]:
        r = res[key]
        print("%s pooled %s" % (key, {k: round(v, 3) for k, v in r["pooled"].items()}))
    print("r013 pooled MA-FIX12 %+.3f   r014 pooled D %+.3f (%d/6 양수)"
          % (res["r013"]["pooled_MA_minus_FIX12"], res["r014"]["pooled_D"],
             res["r014"]["positive"]))
    for m, d in dis.items():
        print("  %-5s dSR canon %+.3f look %+.3f | cagr %.2f/%.2f | cash %.3f/%.3f | months %d"
              % (m, d["dsr_canon"], d["dsr_look"], d["cagr_canon"], d["cagr_look"],
                 d["cash_canon"], d["cash_look"], d["months_diff"]))
    for c in res["r014"]["countries"]:
        print("  %-6s D %+.2f" % (c["name"], c["rows"]["MA"]["delta"] - c["rows"]["FIX12"]["delta"]))


if __name__ == "__main__":
    main()
