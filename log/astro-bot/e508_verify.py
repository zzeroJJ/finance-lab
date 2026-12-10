"""e508 독립 점검 — driver.py와 다른 경로로 f를 다시 낸다.

1) pandas groupby 연쇄로 자산 평균을 빼고 마스크 평균차를 낸다.
2) 자산 더미 + 마스크로 최소제곱(lstsq)을 풀어 마스크 계수를 뽑는다.
3) 날짜 단위 S1,N1,S0,N0 합으로 f를 다시 센다.
셋이 같으면 driver의 f_stat 경로가 맞다.
"""
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.abspath(os.path.join(HERE, "..", "..", "projects", "astro",
                                  "experiments", "e508_monday_crossasset"))
sys.path.insert(0, EXP)
import driver as D  # noqa: E402

dates, df = D.load_all()
m = df["mask"].values.astype(float)

# 1) groupby 연쇄
df2 = df.copy()
df2["yd"] = df2["y"] - df2.groupby("asset")["y"].transform("mean")
g = df2.groupby("mask")["yd"].mean()
f1 = float(g.loc[1.0] - g.loc[0.0])

# 2) lstsq: y = a_asset + f*mask
assets = sorted(df["asset"].unique())
X = np.zeros((len(df), len(assets) + 1))
for i, a in enumerate(assets):
    X[:, i] = (df["asset"].values == a).astype(float)
X[:, -1] = m
coef, *_ = np.linalg.lstsq(X, df["y"].values.astype(float), rcond=None)
f2 = float(coef[-1])

# 3) 날짜 합 재계산
s1, n1, s0, n0, nd = D.vecs(df, m)
f3 = float(s1.sum() / n1.sum() - s0.sum() / n0.sum())

out = {"f_groupby": f1, "f_lstsq": f2, "f_datevec": f3,
       "diff_1_3": abs(f1 - f3), "diff_2_3": abs(f2 - f3),
       "rows": int(len(df)), "mask_rows": int(m.sum()), "dates": int(nd)}
json.dump(out, open(os.path.join(HERE, "e508_verify.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
