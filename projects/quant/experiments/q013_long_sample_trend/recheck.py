"""q013 재확인: load()가 1926-07 이전 행을 지워 SMA 워밍업이 사라진 결함을 고친 판.

q014 실행 중에 발견했다. q013 §1~§7은 고치지 않고, 표 수치가 움직이는지만 확인한다.
실행: /home/rakazo/venv/bin/python recheck.py
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

import run as q13

HERE = Path(__file__).resolve().parent


def load_full() -> pd.DataFrame:
    return pd.read_csv(HERE / "data_monthly.csv", index_col=0, parse_dates=True)


def main() -> int:
    q13.load = load_full  # 워밍업 결함 제거
    d = q13.load()
    books = {"B0": q13.weights_fixed(1.0), "B1": q13.weights_fixed(0.6),
             "T6": q13.weights_book(d, 6), "T12": q13.weights_book(d, 12),
             "T24": q13.weights_book(d, 24), "C0L": q13.weights_ey(d, 12)}
    out = {}
    for k, v in books.items():
        s = q13.simulate(d, v, q13.PRE[0], q13.POST[1])
        out[k] = {"pre": q13.metrics(s, *q13.PRE), "post": q13.metrics(s, *q13.POST)}
    print(json.dumps(out, ensure_ascii=False, indent=1, default=str))
    (HERE / "recheck.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
