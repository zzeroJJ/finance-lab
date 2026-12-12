#!/usr/bin/env python3
"""Quant-bot 요청(q131 후속, 2026-12-12) 변동성·부동산·신용 계열 수집.

받는 것
  CBOE 지수 이력 (벤더 원본 바이트 그대로 저장)
    VIX_History.csv      cboe_vix_history.csv    (기존 등록본 갱신)
    VIX9D_History.csv    vix9d_cboe_1d.csv       (기존 등록본 갱신)
    VIX3M_History.csv    vix3m_cboe_1d.csv       (기존 등록본 갱신)
    VIX6M_History.csv    vix6m_cboe_1d.csv       (신규)
    SKEW_History.csv     skew_cboe_1d.csv        (신규)
  Yahoo Finance (이 컴퓨터 IP가 429를 받아 r.jina.ai 리더 프록시 경유)
    ^MOVE  move_yahoo_1d.csv   date,close
    VNQ    vnq_yahoo_1d.csv    date,close,adjclose
    VNQI   vnqi_yahoo_1d.csv   date,close,adjclose
  FRED
    BAMLC0A0CM  ig_oas_fred_1d.csv  date,value   (FRED가 최근 3년만 준다)

받지 못하는 것
  CBOE VX 선물 만기별 정산가. 무료 경로가 없다. 확인한 것:
  - https://www.cboe.com/us/futures/market_statistics/settlement/csv/?dt=YYYY-MM-DD 는
    dt를 무시하고 당일 표만 준다(2010-01-04, 2004-01-05 질의에 2026-12-11 표가 왔다).
  - https://cdn.cboe.com/data/us/futures/market_statistics/historical_data/VX/VX_<날짜>.csv 는 403.
  - 같은 경로의 cfevoloi.csv는 상품별 거래량·미결제약정 집계라 계약별 정산가가 없다.
  전 기간 계약별 정산가는 Cboe DataShop 유료다.

사용
    ~/venv/bin/python data/fetch/fetch_manager_quant_20261212_vol.py
    ~/venv/bin/python data/fetch/fetch_manager_quant_20261212_vol.py --only move
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) finance-lab manager fetch"}

CBOE = [
    ("VIX", "cboe_vix_history.csv"),
    ("VIX9D", "vix9d_cboe_1d.csv"),
    ("VIX3M", "vix3m_cboe_1d.csv"),
    ("VIX6M", "vix6m_cboe_1d.csv"),
    ("SKEW", "skew_cboe_1d.csv"),
]

YAHOO = [
    ("^MOVE", "move_yahoo_1d.csv", "2002-01-01"),
    ("VNQ", "vnq_yahoo_1d.csv", "2004-01-01"),
    ("VNQI", "vnqi_yahoo_1d.csv", "2009-01-01"),
]

FRED = [("BAMLC0A0CM", "ig_oas_fred_1d.csv")]


def get(url: str, timeout: int = 90, tries: int = 3) -> bytes:
    last = None
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(3 + 4 * k)
    raise RuntimeError(f"{url}: {last}")


# ---------------------------------------------------------------- CBOE

def do_cboe(report: list[dict]) -> None:
    for sym, fname in CBOE:
        url = f"https://cdn.cboe.com/api/global/us_indices/daily_prices/{sym}_History.csv"
        data = get(url)
        (RAW / fname).write_bytes(data)
        rows = list(csv.reader(io.StringIO(data.decode("utf-8", "replace"))))
        head, body = rows[0], [r for r in rows[1:] if r and r[0].strip()]
        cls = head.index("CLOSE") if "CLOSE" in head else len(head) - 1
        dates = [datetime.strptime(r[0].strip(), "%m/%d/%Y").date() for r in body]
        report.append({
            "id": fname[:-4],
            "file": fname,
            "source": url,
            "rows": len(body),
            "header": ",".join(head),
            "start": str(min(dates)),
            "end": str(max(dates)),
            "dupes": len(dates) - len(set(dates)),
            "blanks": sum(1 for r in body if not r[cls].strip()),
            "last_close": body[-1][cls].strip() if body else None,
            "bytes": len(data),
        })
        time.sleep(1)


# ---------------------------------------------------------------- Yahoo

def yahoo_chart(symbol: str, start: str, end: str) -> list[tuple[str, float, float]]:
    """Yahoo 일별 종가·조정종가. r.jina.ai 프록시를 4년 창으로 나눠 부른다."""
    p1 = int(datetime.strptime(start, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
    p2 = int(datetime.strptime(end, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
    out: dict[str, tuple[str, float, float]] = {}
    step = 4 * 365 * 86400
    a = p1
    while a < p2:
        b = min(a + step, p2)
        q = urllib.parse.quote(symbol, safe="")
        url = (f"https://r.jina.ai/https://query1.finance.yahoo.com/v8/finance/chart/"
               f"{q}?interval=1d&period1={a}&period2={b}&events=div%2Csplits")
        txt = get(url, timeout=120).decode("utf-8", "replace")
        js = json.loads(txt[txt.index("{"): txt.rindex("}") + 1])
        res = js["chart"]["result"][0]
        ts = res.get("timestamp") or []
        q0 = res["indicators"]["quote"][0]
        adj = (res["indicators"].get("adjclose") or [{}])[0].get("adjclose") or q0.get("close")
        for i, t in enumerate(ts):
            c = q0["close"][i]
            a0 = adj[i] if i < len(adj) else None
            if c is None:
                continue
            d = datetime.fromtimestamp(t, timezone.utc).date().isoformat()
            out[d] = (d, float(c), float(a0) if a0 is not None else float(c))
        a = b
        time.sleep(2)
    return [out[k] for k in sorted(out)]


def do_yahoo(report: list[dict], only: set[str] | None) -> None:
    for sym, fname, t0 in YAHOO:
        if only and fname[:-4] not in only:
            continue
        rows = yahoo_chart(sym, t0, "2026-12-12")
        if not rows:
            raise RuntimeError(f"{sym}: 빈 응답")
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(["date", "close", "adjclose"])
        for d, c, a in rows:
            w.writerow([d, f"{c:.6f}", f"{a:.6f}"])
        (RAW / fname).write_text(buf.getvalue(), encoding="utf-8")
        report.append({
            "id": fname[:-4],
            "file": fname,
            "source": f"Yahoo Finance chart {sym} (r.jina.ai 프록시 경유)",
            "rows": len(rows),
            "header": "date,close,adjclose",
            "start": rows[0][0],
            "end": rows[-1][0],
            "last_close": f"{rows[-1][1]:.6f}",
            "last_adjclose": f"{rows[-1][2]:.6f}",
        })
        time.sleep(2)


# ---------------------------------------------------------------- FRED

def do_fred(report: list[dict], only: set[str] | None) -> None:
    key = os.environ.get("FRED_API_KEY")
    if not key:
        raise RuntimeError("FRED_API_KEY 없음")
    for sid, fname in FRED:
        if only and fname[:-4] not in only:
            continue
        url = ("https://api.stlouisfed.org/fred/series/observations"
               f"?series_id={sid}&api_key={key}&file_type=json")
        js = json.loads(get(url, timeout=90))
        obs = [o for o in js["observations"] if o["value"] not in (".", "")]
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(["date", "value"])
        for o in obs:
            w.writerow([o["date"], o["value"]])
        (RAW / fname).write_text(buf.getvalue(), encoding="utf-8")
        report.append({
            "id": fname[:-4],
            "file": fname,
            "source": f"FRED API / {sid}",
            "rows": len(obs),
            "header": "date,value",
            "start": obs[0]["date"],
            "end": obs[-1]["date"],
            "last_value": obs[-1]["value"],
        })


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="", help="쉼표로 고른 id 접두(예: move,vnq)")
    ap.add_argument("--skip", default="", help="건너뛸 묶음(cboe,yahoo,fred)")
    args = ap.parse_args()
    only = {s.strip() for s in args.only.split(",") if s.strip()} or None
    skip = {s.strip() for s in args.skip.split(",") if s.strip()}

    report: list[dict] = []
    if "cboe" not in skip:
        do_cboe(report)
    if "yahoo" not in skip:
        do_yahoo(report, only)
    if "fred" not in skip:
        do_fred(report, only)

    for r in report:
        print(json.dumps(r, ensure_ascii=False))


if __name__ == "__main__":
    main()
