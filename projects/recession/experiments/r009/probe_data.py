"""r009 자료 점검: 빈티지 SAHM 실시간 값과 신용 축 월별 값의 표본을 확인한다.
실행 전 진단용. 관측 신호와 종속을 정렬해 판정하지 않는다.
"""
import csv
import datetime
import json
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
RAW = REPO / "data" / "raw"


def ym(s):
    s = (s or "").strip()
    try:
        d = datetime.date.fromisoformat(s[:10])
    except ValueError:
        return None
    return (d.year, d.month)


with open(RAW / "unrate_alfred_vintages_20261116.csv", newline="") as f:
    rd = csv.reader(f)
    head = next(rd)
    vintages = head[1:]
    obs, rows = [], []
    for row in rd:
        key = ym(row[0])
        if key is None:
            continue
        obs.append(key)
        rows.append([np.nan if (c or "").strip() in ("", ".") else float(c) for c in row[1:]])

M = np.array(rows, dtype=float)  # (obs, vintage)
print("vintages", M.shape[1], "obs", M.shape[0], obs[0], obs[-1])


def sahm_from_series(u):
    n = len(u)
    ma3 = np.full(n, np.nan)
    for i in range(2, n):
        seg = u[i - 2:i + 1]
        if not np.isnan(seg).any():
            ma3[i] = seg.mean()
    out = np.full(n, np.nan)
    for i in range(13, n):
        win = ma3[i - 12:i + 1]
        if not np.isnan(win).any():
            out[i] = ma3[i] - win.min()
    return out


sahm_rt = {}
first_vintage_of = {}
for j in range(M.shape[1]):
    col = M[:, j]
    ok = ~np.isnan(col)
    if not ok.any():
        continue
    last = int(np.where(ok)[0][-1])
    s = sahm_from_series(col[:last + 1])
    t = obs[last]
    first_vintage_of.setdefault(t, vintages[j])
    if t not in sahm_rt and not np.isnan(s[last]):
        sahm_rt[t] = float(s[last])

keys = sorted(sahm_rt)
print("sahm_rt months", len(keys), "first", keys[0], "last", keys[-1])
print("2020-04", round(sahm_rt.get((2020, 4), float("nan")), 3),
      "2025-09", round(sahm_rt.get((2025, 9), float("nan")), 3),
      "2025-10", (2025, 10) in sahm_rt, "2025-11", (2025, 11) in sahm_rt)
print("tail", [(str(k), round(sahm_rt[k], 3)) for k in keys[-5:]])


def monthly_last(name, col):
    best = {}
    with open(RAW / name, newline="") as f:
        for row in csv.DictReader(f):
            r = {k.lower(): v for k, v in row.items() if k}
            key = ym(r.get("observation_date") or r.get("date"))
            v = (r.get(col) or "").strip()
            if key is None or not v or v.upper() in ("NULL", "."):
                continue
            best[key] = float(v)
    return best


nfci = monthly_last("nfcicredit_fred_w.csv", "nfcicredit")
baa = monthly_last("baa10y_fred.csv", "baa10y")
u_final = monthly_last("unrate_fred.csv", "unrate")
print("nfcicredit", len(nfci), min(nfci), max(nfci))
print("baa10y", len(baa), min(baa), max(baa))
print("unrate_final", len(u_final), min(u_final), max(u_final))

uf = sorted(u_final)
arr = np.array([u_final[k] for k in uf])
s_fin = sahm_from_series(arr)
fin = {k: float(s_fin[i]) for i, k in enumerate(uf) if not np.isnan(s_fin[i])}
print("sahm_final", len(fin), min(fin), max(fin))

common = [k for k in fin if k in sahm_rt and k <= (2025, 9)]
a = np.array([sahm_rt[k] for k in common])
b = np.array([fin[k] for k in common])
d = a - b
print(json.dumps({
    "common": len(common),
    "rt_mean": round(float(a.mean()), 4), "fin_mean": round(float(b.mean()), 4),
    "diff_mean": round(float(d.mean()), 4), "diff_sd": round(float(d.std(ddof=1)), 4),
    "abs_p90": round(float(np.quantile(np.abs(d), 0.90)), 4),
    "abs_max": round(float(np.abs(d).max()), 4),
    "corr": round(float(np.corrcoef(a, b)[0, 1]), 5),
    "rt_max": round(float(a.max()), 3), "fin_max": round(float(b.max()), 3),
}, ensure_ascii=False))
