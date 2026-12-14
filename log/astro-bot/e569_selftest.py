"""e569 자기검정 (a)~(g). 규칙 7에 따라 log/astro-bot/에 둔다."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

D = Path.home() / "bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab/projects/astro/experiments/e569_premium_1990"
s = importlib.util.spec_from_file_location("d569", D / "driver.py")
m = importlib.util.module_from_spec(s)
s.loader.exec_module(m)

P, sha = m.build()
y = P["y"].to_numpy()
mk = P["mask"].to_numpy(bool)
uniq, di = np.unique(P["date"].to_numpy(), return_inverse=True)
nD = len(uniq)
out = {}

# (a) 시장 평균 제거: 시장별 평균의 최대 절대값
out["a_market_mean_max"] = float(P.groupby("market")["y"].mean().abs().max())

# (b) 손계산 장난감 vs OLS
yy = np.array([10.0, 0.0, -5.0, 5.0, 3.0, 1.0])
mm = np.array([True, False, True, False, True, False])
hand = yy[mm].mean() - yy[~mm].mean()
X = np.column_stack([mm.astype(float), np.ones(len(yy))])
beta, *_ = np.linalg.lstsq(X, yy, rcond=None)
out["b_hand"], out["b_ols"] = round(float(hand), 6), round(float(beta[0]), 6)
out["b_ok"] = bool(abs(hand - beta[0]) < 1e-9)

# (c) 주입 +10bp → f +10
f_base = m.f_stat(y, mk)[0]
y_inj = y.copy()
y_inj[mk] += 10.0
out["c_delta"] = round(float(m.f_stat(y_inj, mk)[0] - f_base), 6)
out["c_ok"] = bool(abs(out["c_delta"] - 10.0) < 1e-6)

# (d) 같은 시드 부트 40회 비트 동일
nb = int(np.ceil(nD / m.BLOCK))
v1 = m.boot(y, mk, di, nD, nb, 40, m.SEED_B)
v2 = m.boot(y, mk, di, nD, nb, 40, m.SEED_B)
out["d_bit_identical"] = bool(np.array_equal(v1, v2))
out["d_se40"] = round(float(v1.std(ddof=1)), 4)

# (e) 마스크 행 수와 날짜 수
out["e_mask_rows"], out["e_mask_dates"] = int(mk.sum()), int(len(np.unique(di[mk])))

# (f) 반쪽 행 수 합
h1 = P["date"].to_numpy() < np.datetime64(m.HALF)
out["f_n1"], out["f_n2"], out["f_total"] = int(h1.sum()), int((~h1).sum()), int(len(P))
out["f_ok"] = bool(out["f_n1"] + out["f_n2"] == out["f_total"])

# (g) 결측
out["g_nan_rate"] = round(float(P["y"].isna().mean()), 6)

out["f_base"] = round(float(f_base), 4)
out["sha"] = sha[:16]
print(json.dumps(out, indent=1, ensure_ascii=False))
