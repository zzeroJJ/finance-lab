"""e507 독립 점검 — f 재계산(다른 경로), 일별 전략 계열의 rho1·HAC 비, 원유 두 계열 부트 SE[사후 기술].

판정에는 쓰지 않는다. 실행: /home/rakazo/venv/bin/python e507_verify.py
"""
import json
import os
import sys

import numpy as np
import pandas as pd

EXP = "/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab/projects/astro/experiments/e507_tom_crossasset"
sys.path.insert(0, EXP)
import driver as D  # noqa: E402


def main():
    dates = D.sp_dates()
    df = D.add_mask(D.build_panel(dates), dates)
    # (1) 다른 경로 재계산: lstsq 더미 회귀
    assets = sorted(df["asset"].unique())
    A = np.zeros((len(df), len(assets) + 1))
    for j, a in enumerate(assets):
        A[:, j] = (df["asset"].values == a).astype(float)
    A[:, -1] = df["mask"].values
    beta, *_ = np.linalg.lstsq(A, df["y"].values, rcond=None)
    f_ols = float(beta[-1])
    f_main = float(D.f_stat(df)[0])
    # (2) 일별 전략 계열: 마스크일이면 자산 평균 제거 수익의 횡단 평균, 아니면 0
    df = df.copy()
    am = df.groupby("asset")["y"].transform("mean")
    df["yd"] = df["y"] - am
    g = df.groupby("date")
    s = (g["yd"].mean() * g["mask"].first()).astype(float)
    s = s.sort_index()
    x = s.values
    x = x - x.mean()
    rho1 = float(np.sum(x[1:] * x[:-1]) / np.sum(x * x))
    n = len(x)
    se_iid = float(x.std(ddof=1) / np.sqrt(n))
    L = 30
    gam0 = float(np.sum(x * x) / n)
    s_hac = gam0
    for l in range(1, L + 1):
        gl = float(np.sum(x[l:] * x[:-l]) / n)
        s_hac += 2 * (1 - l / (L + 1)) * gl
    se_hac = float(np.sqrt(s_hac / n))
    # (3) 원유 두 계열 부트 SE [사후 기술]
    out = {"f_ols": f_ols, "f_main": f_main, "diff": abs(f_ols - f_main),
           "daily_series_mean_bp": float(s.mean()), "rho1": rho1,
           "se_iid_daily": se_iid, "se_hac30_daily": se_hac,
           "hac_over_iid": se_hac / se_iid, "n_days": int(n)}
    post = {}
    for name in ("WTI", "BRENT"):
        d = df[df["asset"] == name]
        p, se = D.boot_p(d, dates)
        post[name] = {"f": float(D.f_stat(d)[0]), "se_boot": se,
                      "mde": 2.8 * se, "p_boot": p}
    out["oil_post_hoc"] = post
    json.dump(out, open(os.path.join(EXP, "verify.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
