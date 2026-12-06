#!/usr/bin/env python3
"""FRED DFF(연방기금 실효금리, 일별)를 받아 data/raw/에 등록 해시 그대로 쓴다.

Finance-lab-Manager 도구. Quant-bot 등록 커밋 dc66571(data/manifest.yaml, id dff_fred_1d)의 재현용이다.
q108·q113이 연준 정책금리 12개월 변화 신호로 이 계열을 쓴다(둘 다 기각, 재현 목적).

  FRED_API_KEY=... python3 data/fetch/fetch_manager_dff_fred.py [--start 1990-01-01] [--end 2026-12-03]

출력: data/raw/dff_fred_1d.csv  (date,dff 2열, CRLF, 값 없음 '.' 행 제외)
받은 뒤 sha256을 계산해 manifest 등록값과 비교하고 다르면 알린다.

DFF는 달력일 계열이다. 주말·휴일 행도 값이 있고 그 값은 직전 영업일 값이다(전체 13,486행 중 3,852행이 주말).
FRED가 새 관측을 하루이틀 늦게 붙이므로 끝 날짜는 받은 시점의 마지막 관측일이다.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import sys
import urllib.request
from pathlib import Path

RAW = Path(__file__).resolve().parents[2] / "data" / "raw"
OUT = RAW / "dff_fred_1d.csv"
REGISTERED_SHA = "15cdf3b92b9d56b21eef713c278db42719ad63940935b6d0b4516b0419fb97ae"
URL = (
    "https://api.stlouisfed.org/fred/series/observations"
    "?series_id=DFF&file_type=json&observation_start={start}"
)


def fetch(start: str, end: str | None) -> list[list[str]]:
    key = os.environ.get("FRED_API_KEY")
    if not key:
        sys.exit("FRED_API_KEY 환경변수가 없다")
    url = URL.format(start=start) + f"&api_key={key}"
    if end:
        url += f"&observation_end={end}"
    with urllib.request.urlopen(url, timeout=180) as r:
        doc = json.loads(r.read().decode("utf-8"))
    rows = [[o["date"], o["value"]] for o in doc["observations"] if o["value"] != "."]
    rows.sort(key=lambda x: x[0])
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default="1990-01-01")
    ap.add_argument("--end", default=None, help="생략하면 받은 시점의 마지막 관측까지")
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()

    rows = fetch(a.start, a.end)
    buf = io.StringIO(newline="")
    w = csv.writer(buf, lineterminator="\r\n")
    w.writerow(["date", "dff"])
    w.writerows(rows)
    data = buf.getvalue().encode("utf-8")

    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)

    sha = hashlib.sha256(data).hexdigest()
    print(f"{out}: {len(rows)}행 {rows[0][0]}~{rows[-1][0]}")
    print(f"sha256 {sha}")
    if a.out == str(OUT):
        if sha == REGISTERED_SHA:
            print("manifest 등록 해시와 같다")
        else:
            print(f"manifest 등록값과 다르다(등록 {REGISTERED_SHA}). 새 관측이 붙었으면 manifest를 갱신한다")


if __name__ == "__main__":
    main()
