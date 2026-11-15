"""q008 새 원장(states_asof_q008.csv) 생성. q007 원장은 건드리지 않는다."""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "projects/quant/code"))
import asof_vintages as AV  # noqa: E402

RAW = REPO / "data/raw"
Q7 = REPO / "projects/quant/experiments/q007_r0468_clock_revalidation"

CPI = AV.load_vintages(RAW / "cpiaucsl_alfred_vintages_20261115.csv")
INDPRO = AV.load_vintages(RAW / "indpro_alfred_vintages_20261115.csv")
L_CPI, L_IND = AV.Levels(CPI), AV.Levels(INDPRO)


def yoy(lv, obs):
    b = obs - pd.DateOffset(months=12)
    return float(lv[obs] / lv[b] - 1.0) if (obs in lv.index and b in lv.index) else float("nan")


def mom(lv):
    if lv.empty:
        return float("nan")
    last = lv.index.max()
    a, b = yoy(lv, last), yoy(lv, last - pd.DateOffset(months=6))
    return a - b if (a == a and b == b) else float("nan")


def axis(m, lo, hi):
    if m != m:
        return None
    return 0 if m < lo else (2 if m > hi else 1)


BAD = {(0, 2), (2, 2)}
dates = [pd.Timestamp(x) for x in pd.read_csv(Q7 / "states_asof.csv", dtype=str).decision_date]
rows = []
for d in dates:
    ig, ic = mom(L_IND.at(d)), mom(L_CPI.at(d))
    g, p = axis(ig, -0.01, 0.01), axis(ic, -0.005, 0.005)
    st = None if (g is None or p is None) else (g, p)
    rows.append({"decision_date": d.date(), "month": d.strftime("%Y-%m"),
                 "ind_mom": "" if ig != ig else round(ig, 6), "cpi_mom": "" if ic != ic else round(ic, 6),
                 "g": "" if g is None else g, "p": "" if p is None else p,
                 "state": "" if st is None else "%d,%d" % st,
                 "bad": 0 if st is None else int(st in BAD)})
out = pd.DataFrame(rows)
out.to_csv(HERE / "states_asof_q008.csv", index=False)
print("rows", len(out), "empty", int((out.state == "").sum()), "bad", int(out.bad.sum()))
print("1990-02~05:")
print(out[(out.decision_date >= pd.Timestamp("1990-02-01").date())
          & (out.decision_date <= pd.Timestamp("1990-05-31").date())].head(12).to_string(index=False))
