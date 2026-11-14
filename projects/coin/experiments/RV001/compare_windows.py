# RV001 부속: 4건 창별 비교(등급 아님). cwd /tmp/rv, 원 엔진 import만.
import sys, json, warnings
warnings.filterwarnings("ignore")
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "projects/coin/code"))
import numpy as np, pandas as pd
import b26, b28, b33, b1
from b6 import D_

C = {"R0131": lambda: b26.r52g(fm=1.0),
     "R0152": lambda: b28.run("R0152", fm=1.0, want_mult=True),
     "R0192": lambda: b33.run("R0192", fm=1.0, want_mult=True),
     "R0141": lambda: b26.run("R0141", fm=1.0, want_mult=True)}
W = {"DEV 2020-05~2022-12": ("2020-04-13", "2022-12-31"),
     "HOLD 2023~2026": ("2023-01-01", "2026-11-03"),
     "  a 2023-2024": ("2023-01-01", "2024-12-31"),
     "  b 2025~2026": ("2025-01-01", "2026-11-03"),
     "2018~2022 long": ("2018-08-01", "2022-12-31")}
out = {}
for nm, f in C.items():
    r, m = f()
    row = {}
    for wn, (a, b) in W.items():
        x = r.loc[a:b].dropna(); mm = m.reindex(x.index)
        met = b1.met(x)
        gated = float((mm < 1 - 1e-9).mean())
        row[wn] = dict(n=len(x), cagr=met["cagr"], mdd=met["mdd"], calmar=met["calmar"],
                       sharpe=met["sharpe"], worst=float(x.min()), gate_share=gated,
                       mean_mult=float(mm.mean()))
    out[nm] = row
btc = D_()["BTC"].close.pct_change().fillna(0)
bh = {}
for wn, (a, b) in W.items():
    x = btc.loc[a:b].dropna(); met = b1.met(x)
    bh[wn] = dict(cagr=met["cagr"], mdd=met["mdd"], calmar=met["calmar"], sharpe=met["sharpe"])
json.dump({"cand": out, "bh": bh}, open("/tmp/rv/pick.json", "w"), indent=1, default=float)
for wn in W:
    print("==", wn, " BTC Calmar %.3f CAGR %.3f MDD %.3f" % (bh[wn]["calmar"], bh[wn]["cagr"], bh[wn]["mdd"]))
    for nm in C:
        d = out[nm][wn]
        print("  %s n=%4d Cal %6.3f CAGR %7.3f MDD %7.3f Sh %5.2f worst %6.3f gate %4.1f%% mult %.3f"
              % (nm, d["n"], d["calmar"], d["cagr"], d["mdd"], d["sharpe"], d["worst"], 100*d["gate_share"], d["mean_mult"]))
