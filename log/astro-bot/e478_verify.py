"""e478 독립 재계산 점검. experiments/에 두지 않는다(규칙 7).

result.json의 f를 DGS10 원자료에서 따로 만든 합성 10년물 계열로 다시 센다.
마스크 집합은 e458 build()를 쓴다(정의 재사용).
"""
import json, csv, importlib.util
from pathlib import Path
import numpy as np

ROOT = Path("/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab")
EXP = ROOT / "projects/astro/experiments"
E458 = EXP / "e458_phpre_book_marginal"
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF",
          "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]

s = importlib.util.spec_from_file_location("e458d", E458 / "driver.py")
E = importlib.util.module_from_spec(s)
s.loader.exec_module(E)

# 1) 달력: S&P 거래일 (가격 파일에서 직접)
px = []
with open(ROOT / "data/raw/sp500_yahoo_1d_20261022.csv") as f:
    rd = csv.DictReader(f)
    for row in rd:
        row = {(k or "").strip().lower(): v for k, v in row.items()}
        px.append(row["date"])
dt = np.array(px, dtype="datetime64[D]").astype("int64")

# 2) 금리: DGS10 원자료
yy, vv = [], []
with open(ROOT / "data/raw/DGS10.csv") as f:
    for row in csv.DictReader(f):
        v = row["DGS10"]
        if v in ("", ".", None):
            continue
        yy.append(row["observation_date"])
        vv.append(float(v))
yd = np.array(yy, dtype="datetime64[D]").astype("int64")
yv = np.array(vv, float)

k = np.searchsorted(yd, dt, side="right") - 1
k = np.clip(k, 0, len(yd) - 1)
y = yv[k]
yp = np.r_[y[0], y[:-1]]
rb = 100.0 * (yp / 252.0 - 8.0 * (y - yp))

# 3) 마스크 합집합
p_dates, p_r, m, rfb_all, sha_sp, miss = E.build()
U9 = np.zeros(len(p_dates), bool)
for n in NAMES9:
    U9 |= m[n]

lo = int(np.datetime64("1988-02-02", "D").astype("int64"))
hi = int(np.datetime64("2026-10-22", "D").astype("int64"))
sel = (dt >= lo) & (dt <= hi)
dt2, rb2 = dt[sel], rb[sel]
pos = {int(d): i for i, d in enumerate(p_dates)}
U = np.array([U9[pos[int(d)]] for d in dt2])

f = float(rb2[U].mean() - rb2[~U].mean())
res = json.loads((EXP / "e478_mask_risk_off/result.json").read_text())
print(json.dumps({
    "f_verify": f,
    "f_recorded": res["main"]["f_bp"],
    "diff": abs(f - res["main"]["f_bp"]),
    "n_verify": int(sel.sum()),
    "n_recorded": res["n_days"],
    "mask_verify": int(U.sum()),
    "mask_recorded": res["mask_days"],
    "mean_mask_verify": float(rb2[U].mean()),
    "mean_nonmask_verify": float(rb2[~U].mean()),
}, indent=2))
