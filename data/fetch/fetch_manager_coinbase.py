#!/usr/bin/env python3
"""Coinbase Exchange BTC-USD 일봉 수집기 (Manager 소유, D-0045).

엔드포인트: GET https://api.exchange.coinbase.com/products/BTC-USD/candles
  granularity=86400, 300봉 상한이라 구간을 200일씩 나눠 받는다.
응답: [[time, low, high, open, close, volume], ...]  (내림차순)
출력: date,open,high,low,close,volume  UTC 00:00 마감 종가, 오름차순

사용: python3 fetch_manager_coinbase.py <출력경로>
"""
import json
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone

BASE = "https://api.exchange.coinbase.com/products/BTC-USD/candles"
START = datetime(2014, 12, 1, tzinfo=timezone.utc)
END = datetime(2026, 11, 13, tzinfo=timezone.utc)  # 배타
STEP = timedelta(days=200)


def get(start, end):
    url = (f"{BASE}?granularity=86400"
           f"&start={start:%Y-%m-%dT%H:%M:%SZ}&end={end:%Y-%m-%dT%H:%M:%SZ}")
    req = urllib.request.Request(url, headers={"User-Agent": "finance-lab/1.0"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode())
        except Exception as e:  # noqa: BLE001
            if attempt == 4:
                raise
            print(f"  재시도 {attempt + 1}: {e}", file=sys.stderr)
            time.sleep(2.0 * (attempt + 1))
    return []


def main():
    out = sys.argv[1]
    rows = {}
    cur = START
    while cur < END:
        nxt = min(cur + STEP, END)
        got = get(cur, nxt)
        for ts, low, high, op, close, vol in got:
            rows[int(ts)] = (op, high, low, close, vol)
        print(f"{cur:%Y-%m-%d}~{nxt:%Y-%m-%d} {len(got)}봉 누적 {len(rows)}", file=sys.stderr)
        cur = nxt
        time.sleep(0.35)

    with open(out, "w", newline="\n") as f:
        f.write("date,open,high,low,close,volume\n")
        for ts in sorted(rows):
            op, high, low, close, vol = rows[ts]
            d = datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d")
            f.write(f"{d},{op:.8f},{high:.8f},{low:.8f},{close:.8f},{vol:.8f}\n")
    print(f"wrote {out} rows={len(rows)}", file=sys.stderr)


if __name__ == "__main__":
    main()
