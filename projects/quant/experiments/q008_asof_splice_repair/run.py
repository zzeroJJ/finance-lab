"""q008 실행 — as-of 접합 규칙 이행(q007 §2 세 번째 문장) 뒤 R0468 수치 재계산.

실행: /home/rakazo/venv/bin/python run.py
사전등록: projects/quant/prereg.md §q008_asof_splice_repair (커밋 ba5313c).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = Path(__file__).resolve().parents[4]
CODE = REPO / "projects/quant/code"
sys.path.insert(0, str(CODE))
import c0_books as Q6RUN  # noqa: E402
import c0_lib as A  # noqa: E402
import asof_vintages as AV  # noqa: E402

RAW = REPO / "data/raw"
Q7 = REPO / "projects/quant/experiments/q007_r0468_clock_revalidation"
KS = A.KS
HOLD = ("1990-01-02", "2026-08-31")
NINETIES = ("1990-01-02", "1999-12-31")
BAD = {(0, 2), (2, 2)}

CPI = AV.load_vintages(RAW / "cpiaucsl_alfred_vintages_20261115.csv")
INDPRO = AV.load_vintages(RAW / "indpro_alfred_vintages_20261115.csv")
L_CPI, L_IND = AV.Levels(CPI), AV.Levels(INDPRO)


def yoy(lv: pd.Series, obs: pd.Timestamp) -> float:
    back = obs - pd.DateOffset(months=12)
    if obs in lv.index and back in lv.index:
        return float(lv[obs] / lv[back] - 1.0)
    return np.nan


def mom(lv: pd.Series) -> float:
    if lv.empty:
        return np.nan
    latest = lv.index.max()
    a, b = yoy(lv, latest), yoy(lv, latest - pd.DateOffset(months=6))
    if not (np.isfinite(a) and np.isfinite(b)):
        return np.nan
    return a - b


def axis(m: float, lo: float, hi: float):
    if not np.isfinite(m):
        return None
    if m < lo:
        return 0
    if m > hi:
        return 2
    return 1


def state_new(day: pd.Timestamp):
    g = axis(mom(L_IND.at(day)), -0.01, 0.01)
    p = axis(mom(L_CPI.at(day)), -0.005, 0.005)
    if g is None or p is None:
        return None
    return (g, p)


def state_old(day: pd.Timestamp):
    g = axis(mom(AV.asof_levels(INDPRO, day)), -0.01, 0.01)
    p = axis(mom(AV.asof_levels(CPI, day)), -0.005, 0.005)
    if g is None or p is None:
        return None
    return (g, p)


def monthly_state_returns(dates, states):
    idx = A.CAL
    starts = {}
    for i in range(1, len(idx)):
        if idx[i].month != idx[i - 1].month:
            starts[pd.Timestamp(idx[i - 1]).to_period("M")] = i - 1
    rows = []
    for lab, st in zip(dates, states):
        per = pd.Timestamp(lab).to_period("M")
        if st is None or per not in starts:
            continue
        i = starts[per]
        if i + 1 >= len(idx):
            continue
        seg, nxt = idx[i], idx[i + 1]
        r = float(np.prod(1.0 + A.R_SPX.loc[(A.R_SPX.index >= seg) & (A.R_SPX.index < nxt)].to_numpy()) - 1.0)
        t = float(np.prod(1.0 + A.R_TB.loc[(A.R_TB.index >= seg) & (A.R_TB.index < nxt)].to_numpy()) - 1.0)
        rows.append((per, st, r - t))
    return pd.DataFrame(rows, columns=["month", "state", "exc"])


def metrics(r: pd.Series, lo: str, hi: str) -> dict:
    x = r[(r.index >= lo) & (r.index <= hi)].fillna(0.0)
    eq = (1.0 + x).cumprod()
    yrs = (x.index[-1].date() - x.index[0].date()).days / 365.25
    cagr = float(eq.iloc[-1] ** (1.0 / yrs) - 1.0)
    mdd = float((eq / eq.cummax() - 1.0).min())
    mr = (1.0 + x).resample("ME").prod() - 1.0
    tbm = A.R_TB[(A.R_TB.index >= lo) & (A.R_TB.index <= hi)].resample("ME").sum()
    ex = (mr - tbm.reindex(mr.index).fillna(0.0)).dropna()
    sharpe = float(ex.mean() / ex.std() * np.sqrt(12))
    return {"cagr": round(cagr * 100, 2), "mdd": round(mdd * 100, 2), "sharpe": round(sharpe, 3),
            "n_days": int(len(x)), "start": str(x.index[0].date()), "end": str(x.index[-1].date())}


def cut(w: pd.DataFrame, states, bad) -> pd.DataFrame:
    w = w.copy()
    for i, st in enumerate(states):
        if st in bad:
            s = float(w["SPX"].iloc[i])
            w.iloc[i, w.columns.get_loc("SPX")] = s * 0.5
            w.iloc[i, w.columns.get_loc("B10")] += s * 0.5
    return w


def rho_hac(r: pd.Series) -> dict:
    x = r.dropna().to_numpy()
    rho1 = float(np.corrcoef(x[:-1], x[1:])[0, 1])
    n, L = len(x), 30
    xc = x - x.mean()
    s0 = float(np.dot(xc, xc) / n)
    s = s0
    for l in range(1, L + 1):
        g = float(np.dot(xc[l:], xc[:-l]) / n)
        s += 2 * (1 - l / (L + 1)) * g
    se_iid = float(x.std(ddof=1) / np.sqrt(n))
    se_hac = float(np.sqrt(max(s, 1e-18) / n))
    return {"rho1": round(rho1, 3), "se_hac_over_iid": round(se_hac / se_iid, 3), "L": L, "n": n}


def main() -> int:
    out = {"hold": HOLD, "nineties": NINETIES, "bad_set": sorted(BAD), "per_k": {}, "state_counts": {}}

    # --- M1 하네스 점검: 현행 방식이 커밋 원장을 재현하는가
    q7 = pd.read_csv(Q7 / "states_asof.csv", dtype=str)
    days = [pd.Timestamp(x) for x in q7.decision_date]
    commit = [None if (str(g) in ("", "nan") or str(p) in ("", "nan")) else (int(float(g)), int(float(p)))
              for g, p in zip(q7.g, q7.p)]
    st_old = [state_old(d) for d in days]
    st_new = [state_new(d) for d in days]
    mis_old = int(sum(a != b for a, b in zip(st_old, commit)))
    diff = [(d.date(), a, b) for d, a, b in zip(days, st_old, st_new) if a != b]
    out["m1_control"] = {"rows": len(days), "old_vs_committed_mismatch": mis_old}
    out["state_change"] = {"n": len(diff), "rows": [[str(d), str(a), str(b)] for d, a, b in diff]}
    out["state_counts"] = {
        "old": {"none": int(sum(s is None for s in st_old)),
                "bad": int(sum(s in BAD for s in st_old))},
        "new": {"none": int(sum(s is None for s in st_new)),
                "bad": int(sum(s in BAD for s in st_new))},
        "nineties_bad_old": int(sum(s in BAD for d, s in zip(days, st_old) if str(d.year) == "1990")),
        "nineties_bad_new": int(sum(s in BAD for d, s in zip(days, st_new) if str(d.year) == "1990")),
    }
    pd.DataFrame({"decision_date": [str(d.date()) for d in days],
                  "state_old": ["" if s is None else "%d,%d" % s for s in st_old],
                  "state_new": ["" if s is None else "%d,%d" % s for s in st_new]}).to_csv(
        HERE / "states_compare.csv", index=False)

    # --- 시뮬레이션: 오프셋별 C0 / CUT50(현행) / CUT50(수리)
    base = {}
    for k in KS:
        books = Q6RUN.monthly_books(k)
        D = pd.DatetimeIndex(books["C0"].index)
        so = [state_old(pd.Timestamp(d)) for d in D]
        sn = [state_new(pd.Timestamp(d)) for d in D]
        out["state_counts"].setdefault("per_offset", {})[k] = {
            "none_old": int(sum(s is None for s in so)), "none_new": int(sum(s is None for s in sn)),
            "bad_old": int(sum(s in BAD for s in so)), "bad_new": int(sum(s in BAD for s in sn))}
        for tag, w in (("c0", books["C0"]), ("cut_old", cut(books["C0"], so, BAD)),
                       ("cut_new", cut(books["C0"], sn, BAD))):
            sim = A.simulate(Q6RUN.ASSETS[["SPX", "B10"]], w, fin_mode="tb")
            mm = metrics(sim["r"], *HOLD)
            mm["_r"] = sim["r"]
            out["per_k"].setdefault(tag, {})[k] = mm
        base[k] = books

    def avg(tag, lo=HOLD[0], hi=HOLD[1]):
        ser = pd.concat([out["per_k"][tag][k]["_r"] for k in KS], axis=1).mean(axis=1)
        return metrics(ser, lo, hi), ser

    res = {}
    ser = {}
    for tag in ("c0", "cut_old", "cut_new"):
        res[tag] = avg(tag)[0]
        ser[tag] = avg(tag)[1]
    for nm, lo, hi in (("1990_1999", NINETIES[0], NINETIES[1]),
                       ("1990_2008", "1990-01-02", "2008-12-31"),
                       ("2009_2026", "2009-01-01", "2026-08-31")):
        blk = {}
        for tag in ("c0", "cut_old", "cut_new"):
            blk[tag] = avg(tag, lo, hi)[0]
        blk["d_old"] = round(blk["cut_old"]["cagr"] - blk["c0"]["cagr"], 2)
        blk["d_new"] = round(blk["cut_new"]["cagr"] - blk["c0"]["cagr"], 2)
        res[nm] = blk
    res["d_cut_old"] = {f: round(res["cut_old"][f] - res["c0"][f], 2) for f in ("cagr", "mdd", "sharpe")}
    res["d_cut_new"] = {f: round(res["cut_new"][f] - res["c0"][f], 2) for f in ("cagr", "mdd", "sharpe")}
    res["offsets_win_old"] = int(sum(1 for k in KS if out["per_k"]["cut_old"][k]["cagr"] > out["per_k"]["c0"][k]["cagr"]))
    res["offsets_win_new"] = int(sum(1 for k in KS if out["per_k"]["cut_new"][k]["cagr"] > out["per_k"]["c0"][k]["cagr"]))

    # --- 1990-03·04 노출
    ex = []
    for k in KS:
        books = base[k]
        D = pd.DatetimeIndex(books["C0"].index)
        so = [state_old(pd.Timestamp(d)) for d in D]
        sn = [state_new(pd.Timestamp(d)) for d in D]
        for tag, st in (("old", so), ("new", sn)):
            for i in range(1, len(D)):
                if D[i].year == 1990 and D[i].month in (3, 4) and str(D[i - 1].month) in ("2", "3"):
                    pass
    for m in ("1990-02", "1990-03", "1990-04", "1990-05"):
        row = {"month": m}
        for tag, st in (("old", st_old), ("new", st_new)):
            labs = [s for d, s in zip(days, st) if str(d)[:7] == m]
            row[tag] = ["" if s is None else "%d,%d" % s for s in sorted(set(labs), key=str)]
            row[tag + "_bad"] = int(sum(s in BAD for s in labs))
        ex.append(row)
    res["nineteen_ninety"] = ex

    res["rho1_cut_new"] = rho_hac(ser["cut_new"])
    res["rho1_cut_old"] = rho_hac(ser["cut_old"])

    # --- 비용 민감도
    costs = {}
    keep = A.COST_BPS
    for bp in (5, 10, 20):
        A.COST_BPS = float(bp)
        row = {}
        for tag in ("cut_old", "cut_new"):
            vals = []
            for k in KS:
                books = base[k]
                D = pd.DatetimeIndex(books["C0"].index)
                st = [state_old(pd.Timestamp(d)) if tag == "cut_old" else state_new(pd.Timestamp(d)) for d in D]
                sim = A.simulate(Q6RUN.ASSETS[["SPX", "B10"]], cut(books["C0"], st, BAD), fin_mode="tb")
                vals.append(metrics(sim["r"], *HOLD)["cagr"])
            row[tag] = round(float(np.mean(vals)), 2)
        costs[str(bp)] = row
    A.COST_BPS = keep
    res["costs"] = costs

    out["summary"] = res
    for tag in ("c0", "cut_old", "cut_new"):
        for k in KS:
            out["per_k"][tag][k].pop("_r", None)
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2, default=str))
    print(json.dumps({k: out[k] for k in ("m1_control", "state_counts")}, ensure_ascii=False, indent=2))
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
