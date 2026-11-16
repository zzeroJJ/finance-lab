"""q015 R5 — 확장 구간 1911-01~1926-06 방향 확인 (판정 미사용).

1926년 6월 이전 월별 주식 총수익이 저장소에 없어서 Shiller ie_data.xls의 월별 배당 열로
`(P_t + D_t/12)/P_{t-1} - 1`을 만든다. Shiller P는 월평균가라 월 잡음이 크다
(CRSP 월별 수익과 상관 0.6735, 월 차이 표준편차 4.02%p, 1927-08~2026-08).
그래서 이 구간은 방향만 보고하고 판정에 쓰지 않는다.

원자료는 저장소에 넣지 않는다. 캐시(~/.cache/quant/q015)에 내려받아 읽는다.
실행: /home/rakazo/venv/bin/python build_ext.py
"""
from __future__ import annotations

import json
import os
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
CACHE = Path("/home/rakazo/.cache/quant/q015")
XLS = CACHE / "ie_cur.xls"
URL = ("https://img1.wsimg.com/blobby/go/e5e77e0b-59d1-44d9-ab25-4763ac982e53/downloads/"
       "1449043e-a1ed-4e2e-8e9c-7b9a2a064493/ie_data.xls?ver=1791297298731")
LO, HI = "1911-01-31", "1926-06-30"

import run as R  # 같은 폴더의 run.py 재사용


def fetch() -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    if XLS.exists() and XLS.stat().st_size > 100_000:
        return XLS
    req = urllib.request.Request(URL, headers={"User-Agent": "finance-lab quant-bot q015"})
    with urllib.request.urlopen(req, timeout=120) as f:
        blob = f.read()
    XLS.write_bytes(blob)
    return XLS


def dividends() -> pd.DataFrame:
    raw = pd.read_excel(fetch(), sheet_name="Data", header=None)
    rows = []
    for _, r in raw.iterrows():
        a = r[0]
        if not isinstance(a, float) or a != a or a < 1871:
            continue
        ym = f"{a:.2f}"
        y, m = ym.split(".")
        if not (1 <= int(m) <= 12):
            continue
        rows.append({"ym": f"{y}-{int(m):02d}",
                     "P": pd.to_numeric(r[1], errors="coerce"),
                     "D": pd.to_numeric(r[2], errors="coerce")})
    x = pd.DataFrame(rows).drop_duplicates("ym").sort_values("ym")
    x["D_t"] = pd.to_datetime(x["ym"] + "-01") + pd.offsets.MonthEnd(0)
    return x.set_index("D_t")[["P", "D"]]


def build() -> pd.DataFrame:
    d = R.load()
    div = dividends()
    d = d.join(div, how="left")
    d["r_stock"] = np.nan
    tr = (d["P"] + d["D"] / 12.0) / d["P"].shift(1) - 1.0
    d["r_stock"] = tr.where(d["P"].notna() & d["P"].shift(1).notna())
    d["r_cash"] = d["gs10"] / 1200.0   # 1926년 이전 단기금리 대용(보수적: 10년물)
    d["rf"] = d["rf"].fillna(d["gs10"] / 12.0)  # 1926-06 이전 조달 기준금리도 10년물
    return d


def main() -> int:
    d = build()
    d.loc[LO:HI].to_csv(HERE / "data_ext.csv", float_format="%.8f")
    out = {"id": "q015_valuation_regression", "seg": "R5 확장 구간", "window": [LO, HI],
           "note": "Shiller 월평균가 총수익. 방향만 보고, 판정 미사용.",
           "data": {"months": int(len(d.loc[LO:HI])),
                    "stock_months": int(d.loc[LO:HI, "r_stock"].notna().sum()),
                    "bond_months": int(d.loc[LO:HI, "r_bond"].notna().sum())}}
    trend = R.weights_trend(d, 12)
    books = {"B0": R.weights_fixed(1.0), "B1": R.weights_fixed(0.6), "C0L": trend}
    for mode in ("EX", "R30"):
        for lam in R.LAMS:
            w, _ = R.weights_valuation(d, mode, lam)
            books[f"V_{mode}_{int(round(lam * 100)):03d}"] = w
    tab = {}
    for k, w in books.items():
        s = R.simulate(d, w, lo=LO, hi=HI,
                       borrow_spread=R.BORROW_SPREAD if k.startswith("V_") else 0.0)
        tab[k] = R.metrics(s, LO, HI)
    base = tab["C0L"]
    for k in tab:
        tab[k]["d_cagr_vs_c0l"] = round(tab[k]["cagr"] - base["cagr"], 2)
        tab[k]["d_mdd"] = round(tab[k]["mdd"] - base["mdd"], 2)
    out["table"] = tab
    (HERE / "ext.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    os.chdir(HERE)
    raise SystemExit(main())
