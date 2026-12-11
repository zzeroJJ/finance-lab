"""e524 자기검정 (a)~(j). 결과는 log/astro-bot/e524_selftest.json 에 남긴다."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path("/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab/projects/astro/experiments/e524_recent_premium")
spec = importlib.util.spec_from_file_location("e524", D / "driver.py")
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

out = {}
P, sha = M.build()
y = P["y"].to_numpy(); m = P["mask"].to_numpy(bool); dates = P["date"].to_numpy()
uniq, di = np.unique(dates, return_inverse=True); nD = len(uniq)
f, se = M.f_stat(y, m)

# (a) 시장 평균 제거 항등
mx = max(abs(P.groupby("market")["y"].mean().to_numpy()).max(), 0.0)
out["a_center_max"] = float(mx); out["a_pass"] = bool(mx < 1e-9)

# (b) 손계산 3시장 8일
yy = np.array([10., 20., -5., 3., 7., -2., 1., 4.]); mm = np.array([1, 1, 0, 0, 1, 0, 0, 0], bool)
hand = yy[mm].mean() - yy[~mm].mean()
out["b_hand_diff"] = float(abs(hand - M.f_stat(yy, mm)[0])); out["b_pass"] = bool(out["b_hand_diff"] < 1e-9)

# (c) 주입 +30bp
y2 = y.copy(); y2[m] += 30.0
g = M.f_stat(y2, m)[0] - f
out["c_inject_gain"] = round(float(g), 6); out["c_pass"] = bool(abs(g - 30.0) < 1e-6)

# (d) 독립 재계산: 시장 더미 OLS
X = pd.get_dummies(P["market"]).to_numpy(float)
X = np.column_stack([np.ones(len(P)), X[:, 1:], m.astype(float)])
beta, *_ = np.linalg.lstsq(X, y, rcond=None)
out["d_dummy_f"] = round(float(beta[-1]), 6)
out["d_diff"] = float(abs(beta[-1] - f)); out["d_pass"] = bool(out["d_diff"] < 1e-6)

# (e) 마스크 회계
cnt = 0
for nm in M.NAMES:
    s = P[P.market == nm]
    cnt += int(s["mask"].sum())
out["e_mask_rows"] = int(m.sum()); out["e_accounted"] = int(cnt); out["e_pass"] = bool(cnt == int(m.sum()))

# (f) 부트 중앙값
nb = int(np.ceil(nD / M.BLOCK))
vals = M.boot(y, m, di, nD, nb, 400, M.SEED_B)
out["f_boot_median_gap"] = float(abs(np.median(vals) - f)); out["f_pass"] = bool(out["f_boot_median_gap"] < 2.0 and np.std(vals) > 0)

# (g) 위약 오검출
rng = np.random.default_rng(M.SEED_S)
kd = int(np.unique(dates[m]).size)
hits = 0
for _ in range(40):
    pick = np.isin(di, rng.choice(nD, size=kd, replace=False))
    v, _ = M.f_stat(y, pick)
    if not np.isfinite(v):
        continue
    bg = M.boot(y, pick, di, nD, nb, 60, M.SEED_B)
    p = (np.sum(np.abs(bg - v) >= abs(v)) + 1) / (len(bg) + 1)
    hits += int(p < .05)
out["g_placebo_hits"] = hits; out["g_pass"] = bool(hits / 40 <= .10)

# (h) 날짜 단조·중복
ok = True
for nm in M.NAMES:
    d = P[P.market == nm]["date"].to_numpy()
    ok &= bool(np.all(np.diff(d.astype("int64")) > 0))
out["h_pass"] = ok

# (i) 마스크 날짜 수 = e458 유니온 ∩ 창
ser, _ = M.a9_series()
w = ser.loc[(ser.index >= pd.Timestamp(M.START)) & (ser.index <= pd.Timestamp(M.END))]
out["i_e458_dates_in_window"] = int(w.sum()); out["i_mask_dates"] = int(np.unique(dates[m]).size)
out["i_pass"] = bool(out["i_e458_dates_in_window"] == out["i_mask_dates"])

# (j) S&P 단독 부호
sp = P[P.market == "gspc"]
fsp, _ = M.f_stat(sp.y.to_numpy(), sp["mask"].to_numpy(bool))
out["j_sp_f"] = round(float(fsp), 4); out["j_panel_f"] = round(float(f), 4)
out["j_pass"] = bool(np.sign(fsp) == np.sign(f))

out["passed"] = sum(1 for k, v in out.items() if k.endswith("_pass") and v)
out["total"] = 10
Path("/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab/log/astro-bot/e524_selftest.json").write_text(
    json.dumps(out, indent=1, ensure_ascii=False))
print(json.dumps(out, indent=1, ensure_ascii=False))
