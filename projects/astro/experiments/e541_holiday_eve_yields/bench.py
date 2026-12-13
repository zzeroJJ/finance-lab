"""e541 참조 — 같은 창 S&P500 사고보유만 계산한다(f 미계산)."""
import json
import numpy as np
import pandas as pd

ROOT = "/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab"
sp = pd.read_csv(f"{ROOT}/data/raw/global_index_bundle_20261022/gspc.csv", parse_dates=[0])
sp = sp.rename(columns={sp.columns[0]: "date", sp.columns[4]: "close"})
sp = sp[(sp["date"] >= "1962-01-02") & (sp["date"] <= "2026-12-10")].reset_index(drop=True)
c = sp["close"].to_numpy(float)
yrs = (sp["date"].iloc[-1] - sp["date"].iloc[0]).days / 365.25
print(json.dumps({
    "window": [str(sp["date"].iloc[0].date()), str(sp["date"].iloc[-1].date())],
    "total_pct": round(100 * (c[-1] / c[0] - 1), 4),
    "cagr_pct": round(100 * ((c[-1] / c[0]) ** (1 / yrs) - 1), 4),
    "mdd_pct": round(100 * (c / np.maximum.accumulate(c) - 1).min(), 4),
    "n": int(len(c)),
}, indent=1, ensure_ascii=False))
