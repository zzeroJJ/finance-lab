#!/usr/bin/env python3
"""C239 — 2026-12-21 라운드 통과 전략 + 보드 책 CAGR·MDD 프론티어 (측정, 등급 없음).

창 2020-04-13~2026-12-19 하나로 맞춘다. 지배: CAGR_A ≥ CAGR_B+0.05%p 그리고 MDD_A ≥ MDD_B+0.05%p.
반쪽 분할 유지율 |F1∩F2|/|F1| >= 0.60. 레버리지 참조선은 R0131 1.0~3.0배.
"""
from __future__ import annotations
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path("/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab")
OUT = Path(__file__).resolve().parent
SER = ROOT / "log/coin-bot/2026-12-21-frontier-series"
BOARD = ROOT / "projects/coin/knowledge/board/equity_daily.csv"

LO = pd.Timestamp("2020-04-13")
HI = pd.Timestamp("2026-12-19")
TOL = 0.0005
ANN = 365.25

ALT = ["C147", "C174", "C175", "C202", "C207", "C216", "C227", "C228", "C230",
       "C232", "C233", "C234", "C235", "C236", "C237", "C238"]


def perf(r: pd.Series) -> dict:
    r = r.dropna().astype(float)
    eq = (1 + r).cumprod()
    yrs = len(r) / ANN
    cagr = float(eq.iloc[-1] ** (1 / yrs) - 1) if eq.iloc[-1] > 0 else -1.0
    mdd = float((eq / eq.cummax() - 1).min())
    return dict(cagr=cagr, mdd=mdd, n=int(len(r)), start=str(r.index[0].date()),
                end=str(r.index[-1].date()), years=round(yrs, 2))


def frontier(rows: dict) -> list[str]:
    """rows: book -> dict(cagr, mdd). 비지배 집합."""
    books = list(rows)
    out = []
    for a in books:
        dominated = False
        for b in books:
            if a == b:
                continue
            if rows[b]["cagr"] >= rows[a]["cagr"] + TOL and rows[b]["mdd"] >= rows[a]["mdd"] + TOL:
                dominated = True
                break
        if not dominated:
            out.append(a)
    return sorted(out, key=lambda k: -rows[k]["cagr"])


def main():
    board = pd.read_csv(BOARD, parse_dates=["date"]).set_index("date")
    rets = {}
    for c in ["B0", "B1", "B2", "R0131", "C032"]:
        rets[c] = board[c].pct_change(fill_method=None)
    for c in ALT:
        s = pd.read_csv(SER / f"{c}.csv", index_col=0, parse_dates=True)["net"]
        rets[c] = s
    series = {}
    for k, r in rets.items():
        r = r.loc[(r.index >= LO) & (r.index <= HI)].dropna()
        series[k] = r
    rows = {}
    for k, r in series.items():
        p = perf(r)
        rows[k] = dict(book=k, **p, calmar=(p["cagr"] / abs(p["mdd"]) if p["mdd"] else None))
    fr = frontier({k: rows[k] for k in rows})

    all_dates = sorted(set().union(*[set(r.index) for r in series.values()]))
    mid = LO + (HI - LO) / 2
    h1_end, h2_start = pd.Timestamp(mid.date()), pd.Timestamp(mid.date()) + pd.Timedelta(days=1)
    h1rows, h2rows = {}, {}
    for k, r in series.items():
        a = r.loc[r.index <= h1_end]
        b = r.loc[r.index >= h2_start]
        h1rows[k] = perf(a) if len(a) >= 30 else None
        h2rows[k] = perf(b) if len(b) >= 30 else None
    f1 = frontier({k: v for k, v in h1rows.items() if v})
    f2 = frontier({k: v for k, v in h2rows.items() if v})
    keep = len(set(f1) & set(f2)) / len(f1) if f1 else 0.0

    r13 = series["R0131"]
    eq = (1 + r13).cumprod()
    lev = {}
    for k in [1.0, 1.5, 2.0, 2.5, 3.0]:
        e = eq ** k
        cagr = float(e.iloc[-1] ** (1 / (len(e) / ANN)) - 1)
        mdd = float((e / e.cummax() - 1).min())
        lev[str(k)] = dict(cagr=cagr, mdd=mdd)

    out = dict(window=dict(lo=str(LO.date()), hi=str(HI.date()), n_days=int(len(set(all_dates)))),
               tol=TOL, rows=rows, frontier=fr,
               halves=dict(h1_end=str(h1_end.date()), h2_start=str(h2_start.date()),
                           f1=f1, f2=f2, keep=keep),
               h1=h1rows, h2=h2rows, leverage=lev,
               note="측정, 등급 없음. 창 2020-04-13~2026-12-19. C147·C174~C238 은 일별 순수익 재현(capture), 보드 책은 equity_daily.")
    (OUT / "frontier.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    for k in sorted(rows, key=lambda x: -rows[x]["cagr"]):
        r = rows[k]
        tag = "*" if k in fr else " "
        print(f"{tag} {k:6s} CAGR {r['cagr']*100:7.2f}%  MDD {r['mdd']*100:8.2f}%  Calmar {(r['calmar'] or 0):5.2f}  n {r['n']}")
    print("frontier", fr)
    print("f1", f1)
    print("f2", f2)
    print("keep", round(keep, 3))
    print("lev", {k: (round(v['cagr']*100,1), round(v['mdd']*100,1)) for k, v in lev.items()})


if __name__ == "__main__":
    main()
