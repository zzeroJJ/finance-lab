"""e479 독립 재계산 (판정 무관 확인용). 로그: log/astro-bot/e479_verify.txt

driver.py 를 import하지 않고 e458 build만 써서 일별 루프로 북을 다시 만든다.
"""
import importlib.util, json
from pathlib import Path
import numpy as np

ROOT = Path("/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab")
s = importlib.util.spec_from_file_location("e458d", ROOT / "projects/astro/experiments/e458_phpre_book_marginal/driver.py")
E = importlib.util.module_from_spec(s); s.loader.exec_module(E)
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]

dates, rp, M, rfb, sha, miss = E.build()
import csv as _csv
_tr_d, _tr_c = [], []
with open(ROOT / "data/raw/sp500_tr_yahoo_1d.csv") as fh:
    for row in _csv.DictReader(fh):
        _tr_d.append(row["date"]); _tr_c.append(float(row["close"]))
_tr_d = np.array(_tr_d, dtype="datetime64[D]").astype("int64")
_tr_r = np.diff(np.log(np.array(_tr_c))) * 1e4
_tr_d = _tr_d[1:]
_pos = {int(x): k for k, x in enumerate(dates)}
_keep = np.array([int(x) in _pos for x in _tr_d])
_tr_d, _tr_r = _tr_d[_keep], _tr_r[_keep]
U = E.union(M, NAMES9)
lo = int(np.datetime64("1988-02-02","D").astype("int64")); hi = int(np.datetime64("2026-10-22","D").astype("int64"))
sel = (dates >= lo) & (dates <= hi)
_sel = (_tr_d >= lo) & (_tr_d <= hi)
d = _tr_d[_sel]
r = _tr_r[_sel]
rf = rfb[[_pos[int(x)] for x in d]]
m = U[[_pos[int(x)] for x in d]]
n = len(d); yrs = (d[-1] - d[0]) / 365.25

w = np.where(m, 1.0, 0.6)
ga, gb = [], []
prev = w[0]
for t in range(n):
    dw = abs(w[t] - prev) if t else 0.0
    ga.append(w[t] * r[t] + (1 - w[t]) * rf[t] - 2.0 * dw)
    gb.append(0.6 * r[t] + 0.4 * rf[t])
    prev = w[t]
ga, gb = np.array(ga), np.array(gb)


def cagr(g):
    return (np.exp(np.sum(g / 1e4) / yrs) - 1.0) * 100.0


wbar = w.mean()
fA = cagr(ga) - cagr(gb)

# 상수 wbar 북
g0 = wbar * r + (1 - wbar) * rf
fA2 = cagr(ga) - cagr(g0)

# 변동성 일치: 이분법으로 SD 일치 w 찾기
target = ga.std(ddof=1)
lo_w, hi_w = 0.0, 3.0
for _ in range(200):
    mid = 0.5 * (lo_w + hi_w)
    if (mid * r + (1 - mid) * rf).std(ddof=1) < target:
        lo_w = mid
    else:
        hi_w = mid
wvb = 0.5 * (lo_w + hi_w)
fB2 = cagr(wvb * r + (1 - wvb) * rf) - cagr(ga)

print(json.dumps({
    "n": n, "years": yrs, "wbar_loop": wbar,
    "fJ_vs_060": fA, "fA_vs_const_wbar": fA2,
    "wvol_bisect": wvb, "fB_bisect": fB2,
    "cagr_tilt": cagr(ga), "cagr_const_wbar": cagr(g0),
}, indent=2))
