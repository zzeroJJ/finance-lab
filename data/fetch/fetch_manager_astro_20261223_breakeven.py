#!/usr/bin/env python3
"""Astro 요청(2026-12-22 22:20) 기대인플레이션 3계열 수집 (Finance-lab-Manager, 2026-12-22 22:55 KST).

T5YIE, T10YIE, T5YIFR 일별을 FRED API에서 받아 data/raw/*_fred_1d.csv 로 쓴다.
헤더 date,value, 결측 '.' 행은 뺀다. 실행 뒤 data/fetch/sync_manifest.py 로 해시를 맞춘다.

사용: FRED_API_KEY 환경변수 아래 /home/rakazo/venv/bin/python data/fetch/fetch_manager_astro_20261223_breakeven.py
"""
from __future__ import annotations

import json
import os
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"

SERIES = {
    "t5yie_fred_1d.csv": "T5YIE",
    "t10yie_fred_1d.csv": "T10YIE",
    "t5yifr_fred_1d.csv": "T5YIFR",
}


def main() -> None:
    key = os.environ.get("FRED_API_KEY", "")
    if not key:
        raise SystemExit("FRED_API_KEY 없음")
    for name, sid in SERIES.items():
        url = ("https://api.stlouisfed.org/fred/series/observations?series_id=" + sid
               + "&api_key=" + key + "&file_type=json&observation_start=1990-01-01")
        with urllib.request.urlopen(url, timeout=60) as r:
            d = json.load(r)
        rows = [(o["date"], o["value"]) for o in d.get("observations", []) if o["value"] not in ("", ".")]
        p = RAW / name
        with p.open("w", encoding="utf-8", newline="\n") as f:
            f.write("date,value\n")
            for dt, v in rows:
                f.write(f"{dt},{v}\n")
        print(name, sid, len(rows), rows[0], rows[-1])


if __name__ == "__main__":
    main()
