"""e482 강건성(판정 밖, 사전등록 §5). 기준선 창 10·60일, 블록 63, 달러 거래량, 부분 창, rho1·HAC."""
import importlib.util, json
from pathlib import Path
import numpy as np

D = Path(__file__).parent
s = importlib.util.spec_from_file_location("drv", D / "driver.py")
M = importlib.util.module_from_spec(s); s.loader.exec_module(M)
F = M.E

dates, vr, ok, U, m, sha_sp, sha_v, missing, cl, v = M.build()
sel = ok


def f_of(y):
    xs, us = y[sel], U[sel]
    return float(np.mean(xs[us]) - np.mean(xs[~us]))


out = {}
out["main"] = f_of(vr)

# 기준선 창 교체(10·60일 중앙값)
for W in (10, 60):
    vv = v
    y = np.full(len(vv), np.nan)
    for i in range(W, len(vv)):
        b = np.median(vv[i - W:i])
        if b > 0 and vv[i] > 0:
            y[i] = 100.0 * np.log(vv[i] / b)
    okW = ~np.isnan(y)
    xs, us = y[okW], U[okW]
    out["win%d_f" % W] = float(np.mean(xs[us]) - np.mean(xs[~us]))
    out["win%d_n" % W] = int(okW.sum())

# 달러 거래량(종가×거래량)
dv = cl * v
y = np.full(len(dv), np.nan)
for i in range(20, len(dv)):
    b = np.median(dv[i - 20:i])
    if b > 0 and dv[i] > 0:
        y[i] = 100.0 * np.log(dv[i] / b)
okd = ~np.isnan(y)
xs, us = y[okd], U[okd]
out["dollar_f"] = float(np.mean(xs[us]) - np.mean(xs[~us]))

# 블록 63 부트스트랩 p
f63, p63, se63 = M.boot(vr, U, sel, block=63, seed=482005)
out["block63"] = {"f": f63, "p": p63, "se": se63}

# 부분 창
for tag, lo in (("2000", "2000-01-01"), ("2010", "2010-01-01"), ("hold2014", "2014-01-01")):
    sub = sel & (dates >= np.datetime64(lo))
    xs, us = vr[sub], U[sub]
    out[tag] = {"f": float(np.mean(xs[us]) - np.mean(xs[~us])), "n": int(sub.sum()),
                "n_mask": int(us.sum())}

# 반쪽별 마스크일 수
for tag, hi in (("h1", "2007-01-01"),):
    sub = sel & (dates < np.datetime64(hi))
    out["h1_n_mask"] = int(U[sub].sum())
sub = sel & (dates >= np.datetime64("2007-01-01"))
out["h2_n_mask"] = int(U[sub].sum())

# 지속성(판정에 안 씀): 마스크 더미 회귀 잔차의 자기상관
xs, us = vr[sel], U[sel]
resid = xs - np.where(us, np.mean(xs[us]), np.mean(xs[~us]))
r1 = float(np.corrcoef(resid[:-1], resid[1:])[0, 1])


def hac(x, lags=30):
    n = len(x); mu = x.mean(); e = x - mu
    g0 = np.dot(e, e) / n
    g = g0
    for L in range(1, lags + 1):
        gl = np.dot(e[L:], e[:-L]) / n
        g += 2 * (1 - L / (lags + 1)) * gl
    return np.sqrt(max(g, 0) / n)


se_iid = float(np.std(xs, ddof=1) / np.sqrt(len(xs)))
out["rho1"] = r1
out["se_iid"] = se_iid
out["se_hac"] = float(hac(resid))
out["hac_ratio"] = float(hac(resid) / se_iid)
print(json.dumps(out, ensure_ascii=False, indent=1))
