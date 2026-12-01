#!/usr/bin/env python3
"""프론티어 표 — 보드용 (지시 12 후속, 2026-11-29).

보드가 읽는 파일
  projects/quant/knowledge/board/frontier.csv
  헤더: book,name,kind,cagr,mdd,calmar,start,end,n_days
  kind 는 strategy, c0, benchmark 중 하나. cagr·mdd·calmar 는 소수(0.1534, -0.2998).
  start·end 는 YYYY-MM-DD, n_days 는 곡선 행수(일수).

무엇을 하나
  새로 백테스트하지 않는다. equity_daily.csv 를 읽어 그 곡선에서 CAGR·MDD 를
  다시 잰다. 보드가 그림에서 직접 재는 값과 표가 어긋나지 않게 하려는 것이다.
  연수는 equity_daily.metrics 와 같이 행수/252 다.
  책 목록·이름·구분(kind)은 books.csv 에서 읽는다. 여기에 목록을 따로 두지 않는다.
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
BOOKS = REPO / "projects/quant/knowledge/board/books.csv"
BCOLS = ["order", "book", "name", "kind", "color", "weights", "chart", "source", "spec"]


def books() -> pd.DataFrame:
    """책 목록·이름·구분은 books.csv 하나에서 온다(2026-12-01 정리)."""
    if not BOOKS.is_file():
        raise SystemExit("책 목록이 없습니다: " + str(BOOKS))
    b = pd.read_csv(BOOKS, dtype=str).fillna("")
    miss = [c for c in BCOLS if c not in b.columns]
    if miss:
        raise SystemExit("books.csv 에 %s 가 없습니다" % miss)
    b = b[BCOLS].copy()
    b["order"] = pd.to_numeric(b["order"])
    b = b.sort_values("order").reset_index(drop=True)
    for c in ("book", "name", "kind"):
        b[c] = b[c].astype(str).str.strip()
    return b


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
    for r in books().itertuples():
        book = r.book
        if book not in d.columns:
            raise SystemExit("곡선에 열이 없다: " + book)
        eq = d[book].to_numpy(float)
        if not np.isfinite(eq).all():
            raise SystemExit(book + " 곡선에 빈 값이 있다")
        if abs(eq[0] - 1.0) > 1e-9:
            raise SystemExit(book + " 곡선 첫 행이 1.0 이 아니다")
        cagr, mdd, calmar = stats(eq)
        rows.append({"book": book, "name": r.name, "kind": r.kind,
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
    ap.add_argument("--curve", default=str(REPO / "projects/quant/knowledge/board/equity_daily.csv"))
    ap.add_argument("--out", default=str(REPO / "projects/quant/knowledge/board/frontier.csv"))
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
