"""e486 독립 재계산 — pandas 경로로 f, 반쪽, 제거일을 다시 낸다.

driver.py와 코드를 공유하지 않는 부분: 수익률(가격비 → 로그), 순위(DataFrame.rank),
CAGR(누적곱), 비용(전일 가중치 차이 절댓값).
마스크 정의와 RF만 e458 경유(정의를 새로 만들지 않는 규칙).
"""
import importlib.util, json
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = Path("/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab")
E458 = ROOT / "projects/astro/experiments/e458_phpre_book_marginal/driver.py"


def imp(n, p):
    s = importlib.util.spec_from_file_location(n, p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e458v", E458)
dates, r_px, m, rfb, sha_sp, miss = E.build()
U = E.union(m, E.NAMES9 if hasattr(E, "NAMES9") else ["PH_PRE", "T7", "SANTA", "TOM",
        "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"])

tr = pd.read_csv(ROOT / "data/raw/sp500_tr_yahoo_1d.csv", usecols=["date", "close"])
tr["d"] = pd.to_datetime(tr["date"]).values.astype("datetime64[D]").astype("int64")
# 수익률을 창 자르기 전에 낸다(창 첫날 수익이 사라지지 않게)
tr["r"] = np.log(tr["close"]).diff() * 1e4
tr = tr[(tr["d"] >= np.datetime64("1988-02-02").astype("datetime64[D]").astype("int64")) &
        (tr["d"] <= np.datetime64("2026-10-22").astype("datetime64[D]").astype("int64"))]
tr = tr.dropna()

pos = {int(d): i for i, d in enumerate(dates)}
idx = np.array([pos[int(d)] for d in tr["d"]])
r = tr["r"].to_numpy()
rf = rfb[idx]
u = U[idx]
n = len(r)

z = r - rf
df = pd.DataFrame({"z": z, "u": u})
mm = df.index[df["u"]].to_numpy()
k = int(np.ceil(0.01 * len(mm)))
rank = df.loc[mm, "z"].rank(ascending=False, method="first")
drop = np.zeros(n, bool)
drop[mm[(rank <= k).to_numpy()]] = True

w = np.where(u, 1.0, 0.6)
w_trim = np.where(drop, 0.6, w)
dw = np.abs(np.diff(np.r_[0.0, w_trim]))
g_o = w_trim * r + (1 - w_trim) * rf - 2.0 * dw
w_b = np.full(n, 0.6)
g_b = w_b * r + (1 - w_b) * rf - 2.0 * np.abs(np.diff(np.r_[0.0, w_b]))


def cagrp(g, n_):
    # 저장소 관례(로그합): e473 기준선 8.004%가 이 관례로 나온다
    return (np.exp(np.sum(g / 1e4) * 252.0 / n_) - 1.0) * 100.0


f = cagrp(g_o, n) - cagrp(g_b, n)
cut = int(np.searchsorted(tr["d"].to_numpy(), np.datetime64("2007-01-01").astype("datetime64[D]").astype("int64")))
h1 = cagrp(g_o[:cut], cut) - cagrp(g_b[:cut], cut)
h2 = cagrp(g_o[cut:], n - cut) - cagrp(g_b[cut:], n - cut)
wfull = np.where(u, 1.0, 0.6)
dwf = np.abs(np.diff(np.r_[0.0, wfull]))
g_full = wfull * r + (1 - wfull) * rf - 2.0 * dwf
out = {"n_days": int(n), "mask_days": int(u.sum()), "n_dropped": int(k),
       "f": round(float(f), 4), "half": [round(float(h1), 4), round(float(h2), 4)],
       "full_f": round(float(cagrp(g_full, n) - cagrp(g_b, n)), 4),
       "dropped_sum_bp": round(float(z[drop].sum()), 2),
       "cagr_o": round(float(cagrp(g_o, n)), 4), "cagr_b": round(float(cagrp(g_b, n)), 4)}
print(json.dumps(out, ensure_ascii=False))
res = json.loads((ROOT / "projects/astro/experiments/e486_mask_tail_trim/result.json").read_text())
print("차:", round(out["f"] - res["f"], 6), round(out["full_f"] - res["full_f"], 6))
(D / "e486_verify_out.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
