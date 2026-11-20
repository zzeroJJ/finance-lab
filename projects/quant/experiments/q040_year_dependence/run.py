"""q040 — 역년 제외(leave-one-year-out)로 프론티어 책의 낙폭 우위가 한 해에 몰렸는지 잰다.

사전등록: projects/quant/prereg.md §q040_year_dependence (e17ad8e).

f_i = 1 − min_Y ΔMDD_i(−Y) / ΔMDD_i(전 구간)
ΔMDD_i(X) = MDD_i(X) − MDD_C0(X),  MDD_i(−Y) = Y년 12개월을 뺀 계열의 낙폭
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
F_THRESH = 0.50
NEED = 4          # 6책 중 4책 이상이면 가설 채택(사전등록 §3)
BASE = "C0"


def path_stats(r: pd.Series) -> dict:
    eq = (1.0 + r).cumprod()
    mdd = float((eq / eq.cummax() - 1.0).min()) * 100.0
    n = len(r)
    cagr = float((eq.iloc[-1]) ** (12.0 / n) - 1.0) * 100.0
    return {"cagr": round(cagr, 4), "mdd": round(mdd, 4), "months": n,
            "start": r.index[0].strftime("%Y-%m"), "end": r.index[-1].strftime("%Y-%m")}


def main() -> dict:
    S = json.loads((HERE / "series.json").read_text())
    books = {k: pd.Series({pd.Period(p, "M"): v for p, v in d.items()}).sort_index()
             for k, d in S["books"].items()}
    c0_all = books[BASE]

    out = {"exp": "q040_year_dependence", "prereg": "e17ad8e", "bp": S["bp"],
           "f_threshold": F_THRESH, "need": NEED, "base": BASE, "books": {}, "descriptive": {}}

    for nm, r in books.items():
        if nm == BASE:
            continue
        j = r.index.intersection(c0_all.index)
        rb, rc = r.reindex(j).dropna(), c0_all.reindex(j).dropna()
        j = rb.index.intersection(rc.index)
        rb, rc = rb.reindex(j), rc.reindex(j)

        full_b, full_c = path_stats(rb), path_stats(rc)
        d_mdd = full_b["mdd"] - full_c["mdd"]
        d_cagr = full_b["cagr"] - full_c["cagr"]

        years = sorted({p.year for p in j})
        rows = []
        for y in years:
            keep = j[[p.year != y for p in j]]
            if len(keep) < 36:
                continue
            sb, sc = path_stats(rb.reindex(keep)), path_stats(rc.reindex(keep))
            rows.append({"year": y, "mdd_book": sb["mdd"], "mdd_c0": sc["mdd"],
                         "d_mdd": round(sb["mdd"] - sc["mdd"], 4),
                         "cagr_book": sb["cagr"], "cagr_c0": sc["cagr"],
                         "d_cagr": round(sb["cagr"] - sc["cagr"], 4)})

        rec = {"window": [full_b["start"], full_b["end"]], "months": full_b["months"],
               "mdd": full_b["mdd"], "cagr": full_b["cagr"],
               "mdd_c0": full_c["mdd"], "cagr_c0": full_c["cagr"],
               "d_mdd_full": round(d_mdd, 4), "d_cagr_full": round(d_cagr, 4),
               "years": len(rows), "cells": rows}

        if d_mdd > 0 and rows:
            worst = min(rows, key=lambda x: x["d_mdd"])
            rec["min_year"], rec["min_d_mdd"] = worst["year"], worst["d_mdd"]   # 가장 불리한 해
            rec["best_year"] = max(rows, key=lambda x: x["d_mdd"])["year"]      # 우위를 키운 해
            rec["f_mdd"] = round(1.0 - worst["d_mdd"] / d_mdd, 4)
            rec["hold"] = bool(rec["f_mdd"] <= F_THRESH and worst["d_mdd"] > 0)
            rec["verdict"] = "여러 해 유지" if rec["hold"] else "한 해 의존"
        else:
            rec["f_mdd"] = None
            rec["hold"] = False
            rec["verdict"] = "우위 없음"

        if d_cagr > 0 and rows:
            wc = min(rows, key=lambda x: x["d_cagr"])
            rec["f_cagr"] = round(1.0 - wc["d_cagr"] / d_cagr, 4)
            rec["min_year_cagr"] = wc["year"]
        else:
            rec["f_cagr"] = None
        out["books"][nm] = rec

    # 부기: C0 자체 낙폭에서 2022년이 차지하는 몫
    c0_full = path_stats(c0_all)
    c22 = [p for p in c0_all.index if p.year != 2022]
    c0_no22 = path_stats(c0_all.reindex(c22))
    out["descriptive"]["C0_2022"] = {
        "mdd_full": c0_full["mdd"], "mdd_without_2022": c0_no22["mdd"],
        "share_of_mdd": round((c0_no22["mdd"] - c0_full["mdd"]) / abs(c0_full["mdd"]), 4),
        "cagr_full": c0_full["cagr"], "cagr_without_2022": c0_no22["cagr"]}

    holds = [nm for nm, v in out["books"].items() if v["hold"]]
    out["holds"] = holds
    out["verdict"] = ("가설 채택" if len(holds) >= NEED else "가설 기각") + \
                     f" ({len(holds)}/{len(out['books'])}책 여러 해 유지, 기준 {NEED})"

    (HERE / "result.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n",
                                      encoding="utf-8")
    for nm, v in out["books"].items():
        print(f"{nm:6s} {v['window'][0]}~{v['window'][1]} m={v['months']:3d} "
              f"MDD {v['mdd']:7.2f} (C0 {v['mdd_c0']:7.2f}) ΔMDD {v['d_mdd_full']:7.2f} "
              f"f={v['f_mdd']} {v['verdict']} (최악 {v.get('min_year')}, f_CAGR={v['f_cagr']})", flush=True)
    print("C0 2022", out["descriptive"]["C0_2022"])
    print(out["verdict"])
    return out


if __name__ == "__main__":
    main()
