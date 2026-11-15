"""q007 실행 — R0468 9D CUT50 재검증. 사전등록 q007_r0468_clock_revalidation/prereg.md.

실행: /home/rakazo/venv/bin/python run.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = Path(__file__).resolve().parents[4]  # finance-lab 루트. 클론 경로에 의존하지 않는다
CODE = REPO / "projects/quant/code"
sys.path.insert(0, str(CODE))
import c0_books as Q6RUN  # noqa: E402  공용 책 조립(D-0062)
import c0_lib as A  # noqa: E402  공용 자료·시뮬레이터(D-0062)

RAW = REPO / "data/raw"
KS = A.KS
HOLD = ("1990-01-02", "2026-08-31")
DEV = ("1960-01-01", "1989-12-31")


def load_vintages(fn: str) -> pd.DataFrame:
    d = pd.read_csv(RAW / fn, dtype=str)
    d.columns = [c.strip().lower() for c in d.columns]
    d = d[d["value"].str.strip() != "."].copy()
    d["value"] = d["value"].astype(float)
    # ALFRED 가 열린 빈티지에 쓰는 9999-12-31 은 nanosecond Timestamp 범위를 넘는다.
    # coerce 로 NaT 로 만든 뒤 Timestamp.max 로 채운다. 비교에서 그 값의 뜻은
    # "결정일보다 나중에 끝난다"뿐이라 결과에 영향이 없다. 다른 날짜가 걸리면 멈춘다.
    raw_end = d["realtime_end"].astype(str).str.strip()
    for c in ("realtime_start", "realtime_end", "observation_date"):
        d[c] = pd.to_datetime(d[c], format="%Y-%m-%d", errors="coerce")
    open_rows = d["realtime_end"].isna()
    if not (raw_end[open_rows] == "9999-12-31").all():
        raise SystemExit("realtime_end 에 9999-12-31 외에 읽히지 않는 날짜가 있다")
    d["realtime_end"] = d["realtime_end"].fillna(pd.Timestamp.max)
    if d["realtime_start"].isna().any() or d["observation_date"].isna().any():
        raise SystemExit("realtime_start·observation_date 에 읽히지 않는 날짜가 있다")
    return d.sort_values("realtime_start")


INDPRO = load_vintages("indpro_alfred_vintages.csv")
CPI = load_vintages("cpiaucsl_alfred_vintages.csv")


def asof_levels(d: pd.DataFrame, day: pd.Timestamp) -> pd.Series:
    first = d["realtime_start"].min()
    if day < first:
        sub = d[d["realtime_start"] == first]
        sub = sub[sub["observation_date"] <= day - pd.DateOffset(months=2)]
    else:
        sub = d[(d["realtime_start"] <= day) & (d["realtime_end"] >= day)]
    if sub.empty:
        return pd.Series(dtype=float)
    sub = sub.sort_values("realtime_start").drop_duplicates("observation_date", keep="last")
    return sub.set_index("observation_date")["value"].sort_index()


def yoy_at(levels: pd.Series, obs: pd.Timestamp) -> float:
    back = obs - pd.DateOffset(months=12)
    if obs in levels.index and back in levels.index:
        return float(levels[obs] / levels[back] - 1.0)
    return np.nan


def mom_at(d: pd.DataFrame, day: pd.Timestamp) -> float:
    lv = asof_levels(d, day)
    if lv.empty:
        return np.nan
    latest = lv.index.max()
    now = yoy_at(lv, latest)
    six = yoy_at(lv, latest - pd.DateOffset(months=6))
    if not (np.isfinite(now) and np.isfinite(six)):
        return np.nan
    return now - six


def axis(m: float, lo: float, hi: float):
    if not np.isfinite(m):
        return None
    if m < lo:
        return 0
    if m > hi:
        return 2
    return 1


def state_at(day: pd.Timestamp):
    g = axis(mom_at(INDPRO, day), -0.01, 0.01)
    p = axis(mom_at(CPI, day), -0.005, 0.005)
    if g is None or p is None:
        return None
    return (g, p)


SPX_R = A.R_SPX
TB_R = A.R_TB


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
        seg = idx[i]
        nxt = idx[i + 1]
        r = float(np.prod(1.0 + SPX_R.loc[(SPX_R.index >= seg) & (SPX_R.index < nxt)].to_numpy()) - 1.0)
        t = float(np.prod(1.0 + TB_R.loc[(TB_R.index >= seg) & (TB_R.index < nxt)].to_numpy()) - 1.0)
        rows.append((per, st, r - t))
    return pd.DataFrame(rows, columns=["month", "state", "exc"])


def metrics(r: pd.Series, lo: str, hi: str) -> dict:
    x = r[(r.index >= lo) & (r.index <= hi)].fillna(0.0)
    eq = (1.0 + x).cumprod()
    yrs = (x.index[-1].date() - x.index[0].date()).days / 365.25
    cagr = float(eq.iloc[-1] ** (1.0 / yrs) - 1.0)
    mdd = float((eq / eq.cummax() - 1.0).min())
    mr = (1.0 + x).resample("ME").prod() - 1.0
    tbm = TB_R[(TB_R.index >= lo) & (TB_R.index <= hi)].resample("ME").sum()
    ex = (mr - tbm.reindex(mr.index).fillna(0.0)).dropna()
    sharpe = float(ex.mean() / ex.std() * np.sqrt(12))
    return {"cagr": round(cagr * 100, 2), "mdd": round(mdd * 100, 2),
            "sharpe": round(sharpe, 3), "n_days": int(len(x)),
            "start": str(x.index[0].date()), "end": str(x.index[-1].date())}


def cut(w: pd.DataFrame, states, bad) -> pd.DataFrame:
    w = w.copy()
    for i, st in enumerate(states):
        if st in bad:
            s = float(w["SPX"].iloc[i])
            w.iloc[i, w.columns.get_loc("SPX")] = s * 0.5
            w.iloc[i, w.columns.get_loc("B10")] += s * 0.5
    return w


def main() -> int:
    out = {"hold": HOLD, "dev": DEV, "per_k": {}, "state_counts": {}}

    me_dates = [A.CAL[i - 1] for i in range(1, len(A.CAL)) if A.CAL[i].month != A.CAL[i - 1].month]
    dev_dates = [pd.Timestamp(d) for d in me_dates if DEV[0] <= str(pd.Timestamp(d).date()) <= DEV[1]]
    dev_states = [state_at(pd.Timestamp(d)) for d in dev_dates]
    dev_tab = monthly_state_returns(dev_dates, dev_states)
    bad_mine = set()
    for st, grp in dev_tab.groupby("state"):
        if len(grp) >= 24 and grp["exc"].mean() < 0:
            bad_mine.add(st)
    bad_orig = {(0, 2), (2, 2)}
    out["dev_state_means"] = {str(st): {"n": int(len(g)), "mean_exc_pct": round(float(g["exc"].mean()) * 100, 3)}
                              for st, g in dev_tab.groupby("state")}
    out["bad_orig"] = sorted(bad_orig)
    out["bad_mine"] = sorted(bad_mine)
    out["dev_none"] = int(sum(s is None for s in dev_states))

    base = {}
    for k in KS:
        books = Q6RUN.monthly_books(k)
        D = pd.DatetimeIndex(books["C0"].index)
        states = [state_at(pd.Timestamp(d)) for d in D]
        out["state_counts"][k] = {"n": len(states), "none": int(sum(s is None for s in states)),
                                  "bad_orig": int(sum(s in bad_orig for s in states))}
        for tag, bad in (("c0", None), ("cut_orig", bad_orig), ("cut_mine", bad_mine)):
            w = books["C0"] if bad is None else cut(books["C0"], states, bad)
            sim = A.simulate(Q6RUN.ASSETS[["SPX", "B10"]], w, fin_mode="tb")
            mm = metrics(sim["r"], *HOLD)
            mm["_r"] = sim["r"]
            out["per_k"].setdefault(tag, {})[k] = mm
        base[k] = (books, states)

    def avg(tag):
        ser = pd.concat([out["per_k"][tag][k]["_r"] for k in KS], axis=1).mean(axis=1)
        return metrics(ser, *HOLD)

    res = {"c0": avg("c0"), "cut_orig": avg("cut_orig"), "cut_mine": avg("cut_mine")}
    for tag in ("cut_orig", "cut_mine"):
        res["d_" + tag] = {f: round(res[tag][f] - res["c0"][f], 2) for f in ("cagr", "mdd", "sharpe")}
    res["offsets_win"] = int(sum(1 for k in KS if out["per_k"]["cut_orig"][k]["cagr"] > out["per_k"]["c0"][k]["cagr"]))
    res["halves"] = {}
    for nm, lo, hi in (("1990_2008", "1990-01-02", "2008-12-31"),
                       ("2009_2026", "2009-01-01", "2026-08-31")):
        c0s = pd.concat([out["per_k"]["c0"][k]["_r"] for k in KS], axis=1).mean(axis=1)
        cus = pd.concat([out["per_k"]["cut_orig"][k]["_r"] for k in KS], axis=1).mean(axis=1)
        c0v = metrics(c0s, lo, hi)["cagr"]
        cuv = metrics(cus, lo, hi)["cagr"]
        res["halves"][nm] = {"c0": c0v, "cut50": cuv, "delta": round(cuv - c0v, 2)}
    # 직렬화용 정리
    for tag in ("c0", "cut_orig", "cut_mine"):
        for k in KS:
            out["per_k"][tag][k].pop("_r", None)
    out["summary"] = res
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2, default=str))
    print(json.dumps({k: out[k] for k in ("bad_orig", "bad_mine", "dev_state_means", "dev_none")},
                     ensure_ascii=False, indent=2))
    print(json.dumps(res, ensure_ascii=False, indent=2))
    print(json.dumps(out["state_counts"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
