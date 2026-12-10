"""e516 판정 밖 민감도(사전등록 §5). 판정에 쓰지 않는다."""
import csv
import datetime as dt
import numpy as np
import pandas as pd
import sys

sys.path.insert(0, "/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab/projects/astro/experiments/e516_refunding_eve")
from driver import load_yield, ANN, f_stat, boot_f, SEED_BOOT


def all_ann():
    out = []
    with open(ANN) as fh:
        for row in csv.DictReader(fh):
            out.append(pd.Timestamp(dt.date.fromisoformat(row["announcementDate"])))
    return sorted(set(out))


def mask_from(dates, events, off):
    """off=0 발동일(직전 관측일), off=1 공고 당일 포함(관측일이면), off=-1 이틀 전."""
    m = np.zeros(len(dates), dtype=np.int8)
    pos = 0
    idx = set()
    for e in events:
        while pos < len(dates) and dates[pos] < e:
            pos += 1
        if pos == 0:
            continue
        i = pos - 1
        for o in off:
            j = i + o
            if 0 <= j < len(dates):
                idx.add(j)
    for j in idx:
        m[j] = 1
    return m


df = load_yield()
dates = list(df["date"])
y = df["y"].to_numpy(float)
q = [e for e in all_ann() if e.month in (2, 5, 8, 11)]
a = all_ann()

rows = []
for name, evs, off, sel in [
    ("주 판정(80건, 발동일)", q, [0], None),
    ("122건 전체, 발동일", a, [0], None),
    ("80건, 공고 당일(관측일이면)", q, [1], None),
    ("80건, -1~0 이틀 창", q, [-1, 0], None),
    ("80건, 발동일, 2009~", q, [0], ("2009-01-01", "2026-12-08")),
    ("80건, 발동일, 1977~2002", q, [0], ("1977-02-16", "2002-01-31")),
]:
    d = df if sel is None else df[(df["date"] >= sel[0]) & (df["date"] <= sel[1])]
    dd = list(d["date"])
    yy = d["y"].to_numpy(float)
    mm = mask_from(dd, evs, off)
    f = f_stat(yy, mm)
    bf = boot_f(yy, mm, 21, 500, SEED_BOOT)
    rows.append({"case": name, "n": len(yy), "days": int(mm.sum()), "f": round(f, 4),
                 "se": round(float(bf.std(ddof=1)), 4)})
print(pd.DataFrame(rows).to_string(index=False))
