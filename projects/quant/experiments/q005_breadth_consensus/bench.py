"""q005 결과 표에 넣을 B0·B1·C0를 같은 창(W2)으로 다시 낸다. 책 성과는 이 표에만 쓴다."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "projects/quant/code"))
import c0_books as B  # noqa: E402

books = B.monthly_books(1)
m = books["m"]
w_c0 = books["C0"]
W2 = (pd.Period("2003-03", "M"), pd.Period("2026-09", "M"))

spx_r = m["spx_tr"].pct_change()
b10_r = m["b10"].pct_change()
gold_r = m["gold"].pct_change()

w = w_c0.copy()
w.index = pd.PeriodIndex(w.index, freq="M")
w = w[~w.index.duplicated(keep="last")].reindex(m.index).fillna(0.0)

r_c0 = (w.shift(1)["SPX"].fillna(0.0) * spx_r + w.shift(1)["B10"].fillna(0.0) * b10_r)
r_b0 = spx_r
r_b1 = 0.6 * spx_r + 0.4 * b10_r


def met(r: pd.Series) -> dict:
    r = r.dropna()
    pi = pd.PeriodIndex(r.index, freq="M")
    r = r[(pi >= W2[0]) & (pi <= W2[1])]
    eq = (1.0 + r).cumprod()
    yrs = len(r) / 12.0
    dd = float((eq / eq.cummax() - 1).min())
    return {"cagr": round(float(eq.iloc[-1] ** (1 / yrs) - 1) * 100, 2),
            "mdd": round(dd * 100, 2),
            "calmar": round((float(eq.iloc[-1] ** (1 / yrs) - 1)) / abs(dd), 3),
            "n_months": int(len(r))}


for name, r in [("B0", r_b0), ("B1", r_b1), ("C0", r_c0)]:
    print(name, met(r))
