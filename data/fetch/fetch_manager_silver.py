#!/usr/bin/env python3
"""은(SLV·은 선물) 일별 자료를 받아 data/raw/ 에 저장하고 매니페스트 YAML을 출력한다.

Finance-lab-Manager 전용(D-0045). 요청: exchange/requests/quant-bot/20261113-2348-quant-silver-data.md
(YJK 지시 2026-11-13 "은도 넣고", q003_c0_universe_rebuild 입력).

사용:
    python3 data/fetch/fetch_manager_silver.py            # 없는 것만 받는다
    python3 data/fetch/fetch_manager_silver.py --force    # 다시 받는다
    python3 data/fetch/fetch_manager_silver.py --yaml     # 매니페스트에 붙일 YAML만 출력

열은 기존 Yahoo 계열과 같다: date,open,high,low,close,adjclose,volume (LF, 날짜 오름차순).
완결된 봉만 저장한다. 미국 장중(16:00 ET 이전)에 받으면 그날 봉을 뺀다.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(ROOT, "data", "raw")
UA = {"User-Agent": "Mozilla/5.0 (finance-lab manager fetch)"}

SYMBOLS = [
    # id, 심볼, 설명, 단위, 비고
    (
        "slv_yahoo_1d",
        "SLV",
        "iShares Silver Trust 일별 OHLC + 조정종가",
        "usd",
        "ETF라 운용보수가 NAV에서 빠지지만 분배금이 없어 5,169행 전부 adjclose가 close와 같다"
        "(내 실측). 그래서 이 파일의 총수익률은 가격수익률과 같고, 운용보수는 이미 값 안에 있다. "
        "상장 2006-04-28 이전 봉은 없다.",
    ),
    (
        "si_f_yahoo_1d",
        "SI=F",
        "COMEX 은 선물 연속 일별 OHLC + 조정종가",
        "usd_per_oz",
        "선물 연속물이라 롤 조정은 벤더 기본값이다. 롤 비용을 따로 재려면 개별 계약물이 필요하고 "
        "이 파일로는 못 낸다. 현물 환율 표기 XAGUSD=X는 404라 쓰지 않았다. "
        "거래량은 벤더가 계약 단위로 주지 않아 745행이 0이고 값 자체도 들쭉날쭉하다(최근 30봉 중앙값 21). "
        "거래량을 쓰는 계산에는 넣지 않는다.",
    ),
]


def ny_now() -> datetime:
    """미국 동부 시간. 3월 둘째 일요일~11월 첫째 일요일은 EDT(-4), 나머지는 EST(-5)."""
    now = datetime.now(timezone.utc)
    year = now.year
    march = datetime(year, 3, 8, tzinfo=timezone.utc)
    dst_start = march + timedelta(days=(6 - march.weekday()) % 7, hours=7)
    nov = datetime(year, 11, 1, tzinfo=timezone.utc)
    dst_end = nov + timedelta(days=(6 - nov.weekday()) % 7, hours=6)
    offset = -4 if dst_start <= now < dst_end else -5
    return now + timedelta(hours=offset)


def get(url: str) -> bytes:
    request = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def fetch(force: bool) -> list[dict]:
    rows = []
    now = int(datetime.now(timezone.utc).timestamp())
    local = ny_now()
    for did, symbol, desc, unit, note in SYMBOLS:
        url = (
            "https://query1.finance.yahoo.com/v8/finance/chart/"
            f"{urllib.parse.quote(symbol)}?period1=0&period2={now}"
            "&interval=1d&events=div%2Csplit"
        )
        try:
            payload = json.loads(get(url))
            result = payload["chart"]["result"][0]
            stamps = result["timestamp"]
            quote = result["indicators"]["quote"][0]
            adj = (result["indicators"].get("adjclose") or [{}])[0].get("adjclose") or [None] * len(stamps)
        except Exception as exc:  # noqa: BLE001
            print(f"[fail] {did}: {exc}", file=sys.stderr)
            continue
        buffer = io.StringIO()
        writer = csv.writer(buffer, lineterminator="\n")
        writer.writerow(["date", "open", "high", "low", "close", "adjclose", "volume"])
        kept = 0
        for index, stamp in enumerate(stamps):
            close = quote["close"][index]
            if close is None:
                continue
            date = datetime.fromtimestamp(stamp, timezone.utc).strftime("%Y-%m-%d")
            writer.writerow(
                [
                    date,
                    quote["open"][index],
                    quote["high"][index],
                    quote["low"][index],
                    close,
                    adj[index] if index < len(adj) else "",
                    quote["volume"][index],
                ]
            )
            kept += 1
        if kept < 100:
            print(f"[fail] {did}: 유효 행이 {kept}개뿐", file=sys.stderr)
            continue
        text = buffer.getvalue()
        lines = text.splitlines()
        if len(lines) > 1 and lines[-1].split(",")[0] == local.strftime("%Y-%m-%d") and local.hour < 16:
            print(f"[note] {did}: {lines[-1].split(',')[0]} 봉은 미국 장중({local:%H:%M} ET)이라 뺐다", file=sys.stderr)
            lines = lines[:-1]
            kept -= 1
        data = ("\n".join(lines) + "\n").encode("utf-8")
        path = os.path.join(RAW, did + ".csv")
        if force or not os.path.exists(path) or open(path, "rb").read() != data:
            with open(path, "wb") as handle:
                handle.write(data)
            state = "updated"
        else:
            state = "unchanged"
        first, last = first_last(path)
        rows.append(
            dict(
                id=did,
                source=f"Yahoo Finance chart API / {symbol} (interval=1d, close + adjclose)",
                path=f"data/raw/{did}.csv",
                sha256=sha256_file(path),
                period_start=first,
                period_end=last,
                timezone="America/New_York",
                unit=unit,
                frequency="daily",
                rows=kept,
                notes=f"{desc}. 거래일만. {note} "
                f"완결된 봉만 넣었고 2026-11-13 23:5x KST 수집 시점이 미국 장중이라 2026-11-13 봉은 뺐다. "
                f"{datetime.now(timezone.utc).date()} 수집.",
            )
        )
        print(f"[ok] {did} {first}..{last} rows={kept} {state}")
    return rows


def first_last(path: str) -> tuple[str, str]:
    with open(path, encoding="utf-8") as handle:
        handle.readline()
        lines = [line for line in handle if line.strip()]
    return lines[0].split(",")[0], lines[-1].split(",")[0]


def as_yaml(rows: list[dict]) -> str:
    out = []
    for row in rows:
        out.append(f"  - id: {row['id']}")
        out.append(f"    source: \"{row['source']}\"")
        out.append(f"    path: {row['path']}")
        out.append(f"    sha256: \"{row['sha256']}\"")
        out.append(f"    period_start: {row['period_start']}")
        out.append(f"    period_end: {row['period_end']}")
        out.append(f"    timezone: {row['timezone']}")
        out.append(f"    unit: {row['unit']}")
        out.append(f"    frequency: {row['frequency']}")
        out.append("    canonical: true")
        out.append(f"    notes: \"{row['notes']}\"")
        out.append("")
    return "\n".join(out)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--yaml", action="store_true")
    args = parser.parse_args()
    rows = fetch(args.force)
    if args.yaml:
        print(as_yaml(rows))
    return 0 if len(rows) == len(SYMBOLS) else 1


if __name__ == "__main__":
    sys.exit(main())
