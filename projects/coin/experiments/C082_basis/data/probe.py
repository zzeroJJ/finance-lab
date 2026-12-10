#!/usr/bin/env python3
"""C082 자료 점검: 분기물 베이시스 계열 길이·겹침만 본다. 수익률 계산 없음."""
import glob, os
import pandas as pd

RAW = "/home/rakazo/shared/finance-lab-data/raw"
rows = []
for p in sorted(glob.glob(f"{RAW}/binance_quarterly/BTCUSDT_*.csv")):
    exp = os.path.basename(p).split("_")[1].split(".")[0]
    d = pd.read_csv(p)
    rows.append(dict(expiry=pd.Timestamp("20" + exp), f=d["date"].min(), l=d["date"].max(), n=len(d)))
o = pd.DataFrame(rows).sort_values("expiry")
print(o.to_string(index=False))
# 겹침: 각 날짜에 살아있는 계약 수
days = pd.date_range(o.f.min(), o.l.max(), freq="D")
cnt = [(e, (days >= f) & (days <= l)) for e, f, l in zip(o.expiry, o.f, o.l)]
import numpy as np
s = pd.Series(np.sum([np.asarray(c[1]).astype(int) for c in cnt], axis=0), index=days)
s.index = days
print("\n계약 1개 이상 날:", int((s >= 1).sum()), " 2개 이상:", int((s >= 2).sum()), " 3개:", int((s >= 3).sum()))
print("2개 이상 구간:", s[s >= 2].index.min().date(), "~", s[s >= 2].index.max().date())
print("3개 이상 구간:", (s[s >= 3].index.min().date() if (s >= 3).any() else None), "~", (s[s >= 3].index.max().date() if (s >= 3).any() else None))
print("\n연도별 2개 이상 날수:")
print((s >= 2).groupby((s >= 2).index.year).sum().to_string())
