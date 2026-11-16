"""r007 설계 진단: 왜 가중치 원형 이동 귀무를 버렸는가.

상수 조건부 샤프 세상(mu_t = lambda*sigma_t)을 60회 만들고, 각 세상에서
(a) 원형 이동 귀무로 낸 p<.05 비율(위양성)과
(b) 모형 귀무로 낸 같은 비율을 비교한다.
(a)가 .767로 나오면 원형 이동 귀무는 이 통계량에서 성립하지 않는다.
정렬만으로도 변동성 타깃이 벤치마크를 이기기 때문이다.
"""
import json
from pathlib import Path

import importlib.util
import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("run_vt", HERE / "run_vt.py")
rv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rv)

W = 12
CAP = 2.0
COST = 0.0010
NSIM = 60


def sr(ex):
    return ex.mean() / ex.std(ddof=1) * np.sqrt(12.0)


def one(seed, lam, sigma_m):
    rng = np.random.default_rng(seed)
    eps = rng.standard_normal(len(sigma_m))
    rm = lam * sigma_m + sigma_m * eps
    s = rv.sigma_hat(rm, W)
    w = rv.weights(s, CAP)
    ok = ~np.isnan(s)
    m, ww = rm[ok], w[ok]
    turn = np.abs(np.diff(np.concatenate([[0.0], ww])))
    rp = ww * m - COST * turn
    obs = sr(rp) - sr(m)
    nul = []
    for L in range(1, len(ww)):
        wsh = np.roll(ww, L)
        tsh = np.roll(turn, L)
        nul.append(sr(wsh * m - COST * tsh) - sr(m))
    nul = np.array(nul)
    return float(obs), float((1.0 + np.sum(nul >= obs)) / (1.0 + len(nul)))


def main():
    ym, mkt, rf = rv.series()
    sr_bh = sr(mkt - rf)
    s = rv.sigma_hat(mkt, W)
    ok = ~np.isnan(s)
    sigma_m = s[ok] / np.sqrt(12.0)
    lam = sr_bh / np.sqrt(12.0)
    obs, ps = [], []
    for i in range(NSIM):
        o, p = one(770000 + i, lam, sigma_m)
        obs.append(o)
        ps.append(p)
    obs = np.array(obs)
    ps = np.array(ps)
    return dict(n_sim=NSIM, window=W, cap=CAP, cost=COST,
                lambda_annual_sr=float(sr_bh),
                shift_null_false_positive_05=float((ps < .05).mean()),
                shift_null_false_positive_10=float((ps < .10).mean()),
                median_dsr_under_constant_sharpe=float(np.median(obs)),
                sd_dsr=float(np.std(obs, ddof=1)))


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
