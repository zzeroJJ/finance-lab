#!/usr/bin/env python3
"""프론티어 표 — 보드용 (지시 12 후속, 2026-11-29).

보드가 읽는 파일
  projects/quant/knowledge/weights/frontier.csv
  헤더: book,name,kind,cagr,mdd,calmar,start,end,n_days
  kind 는 strategy, c0, benchmark 중 하나. cagr·mdd·calmar 는 소수(0.1534, -0.2998).
  start·end 는 YYYY-MM-DD, n_days 는 곡선 행수(일수).

무엇을 하나
  새로 백테스트하지 않는다. equity_daily.csv 를 읽어 그 곡선에서 CAGR·MDD 를
  다시 잰다. 보드가 그림에서 직접 재는 값과 표가 어긋나지 않게 하려는 것이다.
  연수는 equity_daily.metrics 와 같이 행수/252 다.
    B0   SPX TR 바이앤홀드        kind=benchmark
    B1   60/40 (SPX 0.6 B10 0.4)  kind=benchmark
    C0   c0_books(0) 카드, 배율 1   kind=c0
    EQ3T 고정 2.086 혼합          kind=strategy
    LB1  고정 2.086 혼합          kind=strategy
  calmar = cagr/|mdd|.

쓰는 법
  python projects/quant/code/frontier_csv.py
  python projects/quant/code/board_weights.py --equity      # 곡선과 함께 갱신
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
HEAD = ["book", "name", "kind", "cagr", "mdd", "calmar", "start", "end", "n_days"]
ORDER = ["B0", "B1", "C0", "EQ3T", "LB1"]
KIND = {"B0": "benchmark", "B1": "benchmark", "C0": "c0",
        "EQ3T": "strategy", "LB1": "strategy"}


def stats(eq: np.ndarray) -> tuple[float, float, float]:
    yrs = len(eq) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0)
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min())
    return cagr, mdd, cagr / abs(mdd)


def build(curve: Path) -> pd.DataFrame:
    d = pd.read_csv(curve)
    if len(d) == 0 or d.columns[0] != "date":
        raise SystemExit("곡선 첫 칸이 date 가 아니다: " + str(curve))
    rows = []
    for book in ORDER:
        if book not in d.columns:
            raise SystemExit("곡선에 열이 없다: " + book)
        eq = d[book].to_numpy(float)
        if not np.isfinite(eq).all():
            raise SystemExit(book + " 곡선에 빈 값이 있다")
        if abs(eq[0] - 1.0) > 1e-9:
            raise SystemExit(book + " 곡선 첫 행이 1.0 이 아니다")
        cagr, mdd, calmar = stats(eq)
        rows.append({"book": book, "name": "", "kind": KIND[book],
                     "cagr": "%.4f" % cagr, "mdd": "%.4f" % mdd,
                     "calmar": "%.4f" % calmar,
                     "start": str(d["date"].iloc[0]), "end": str(d["date"].iloc[-1]),
                     "n_days": len(d)})
    return pd.DataFrame(rows, columns=HEAD)


def write(frame: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(frame[HEAD].to_csv(index=False), encoding="utf-8")
    tmp.replace(path)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--curve", default=str(REPO / "projects/quant/knowledge/weights/equity_daily.csv"))
    ap.add_argument("--out", default=str(REPO / "projects/quant/knowledge/weights/frontier.csv"))
    a = ap.parse_args()
    f = build(Path(a.curve))
    p = Path(a.out)
    write(f, p)
    print("저장 " + str(p) + "  %d행  %s~%s  %s일"
          % (len(f), f["start"].iloc[0], f["end"].iloc[0], f["n_days"].iloc[0]))
    for _, r in f.iterrows():
        print("  %-4s %-9s CAGR %7s  MDD %8s  Calmar %s"
              % (r["book"], r["kind"], r["cagr"], r["mdd"], r["calmar"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
