"""q011 진단2 — 게이트가 2010·2022에 실제로 무엇을 막았는지."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "projects/quant/code"))
import c0_books as BOOKS  # noqa: E402

spec = importlib.util.spec_from_file_location("q8run", REPO / "projects/quant/experiments/q008_asof_splice_repair/run.py")
Q8R = importlib.util.module_from_spec(spec)
sys.modules["q8run"] = Q8R
spec.loader.exec_module(Q8R)
spec2 = importlib.util.spec_from_file_location("q11run", HERE / "run.py")
R = importlib.util.module_from_spec(spec2)
sys.modules["q11run"] = R
spec2.loader.exec_module(R)

W = 24
b = BOOKS.monthly_books(0)
D = pd.DatetimeIndex(b["C0"].index)
st = [Q8R.state_new(pd.Timestamp(d)) for d in D]
corr = R.corr_series(b["m"], W, D)

rows = []
for i, d in enumerate(D):
    if st[i] not in Q8R.BAD:
        continue
    rows.append((str(d.date()), "%d,%d" % st[i], None if not np.isfinite(corr[i]) else round(float(corr[i]), 3),
                 bool(np.isfinite(corr[i]) and corr[i] < 0)))
df = pd.DataFrame(rows, columns=["date", "state", "rho24", "rotates"])
for tag, sel in (("2010", df.date.str.startswith("2010")), ("2022", df.date.str.startswith("2022"))):
    print(f"== {tag} BAD 결정일 {int(sel.sum())}개, 회전 {int(df[sel].rotates.sum())}개")
    print(df[sel].to_string(index=False))
out = {"W": W, "blocked_by_year": df.assign(y=df.date.str[:4]).groupby("y").agg(
    bad=("rotates", "size"), rot=("rotates", "sum")).to_dict("index")}
out["blocked_by_year"] = {k: {kk: int(vv) for kk, vv in v.items()} for k, v in out["blocked_by_year"].items()}
(HERE / "diag2.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
print(json.dumps(out["blocked_by_year"], ensure_ascii=False))
