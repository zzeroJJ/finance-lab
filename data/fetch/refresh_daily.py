#!/usr/bin/env python3
"""공유 원자료 일별 계열을 최신까지 채운다 (Finance-lab-Manager).

원칙
- 기존 파일의 머리글과 표기(소수 자리)를 그대로 두고, 마지막 날짜 뒤의 행만 덧붙인다.
- 쓰기 전에 기존 파일을 data/raw/snapshots/ 에 마지막 날짜를 붙여 보관한다.
- data/manifest.yaml 의 sha256 과 period_end 를 새 값으로 고친다.
- 실패한 계열은 이름과 사유를 모아 출력하고 계속 진행한다. 지난 값을 짐작해 채우지 않는다.

사용
    ~/venv/bin/python data/fetch/refresh_daily.py            # 갱신
    ~/venv/bin/python data/fetch/refresh_daily.py --dry-run   # 받아만 보고 쓰지 않음
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
SNAP = RAW / "snapshots"
MANIFEST = ROOT / "data" / "manifest.yaml"
UA = {"User-Agent": "Mozilla/5.0 (finance-lab refresh_daily)"}
# GitHub Actions 러너(미국 IP)에서는 api/fapi.binance.com 이 451 이다. 환경변수로 바꾼다.
BINANCE_API = os.environ.get("COIN_SAPI", "https://api.binance.com")
FAPI_API = os.environ.get("COIN_FAPI", "https://fapi.binance.com")

YAHOO = {
    "spy_yahoo_1d.csv": "SPY",
    "tlt_yahoo_1d.csv": "TLT",
    "gld_yahoo_1d.csv": "GLD",
    "dbc_yahoo_1d.csv": "DBC",
    "dxy_yahoo_1d.csv": "DX-Y.NYB",
    "uso_yahoo_1d.csv": "USO",
    "slv_yahoo_1d.csv": "SLV",
    "ief_yahoo_1d.csv": "IEF",
    "bwx_yahoo_1d.csv": "BWX",
    "sp500_yahoo_1d.csv": "^GSPC",
    "nasdaq_comp_yahoo_1d.csv": "^IXIC",
    "vix_yahoo_1d.csv": "^VIX",
    "russell2000_yahoo_1d.csv": "^RUT",
    "gold_gcf_yahoo_1d.csv": "GC=F",
    "si_f_yahoo_1d.csv": "SI=F",
    "spgsci_yahoo_1d.csv": "^SPGSCI",
    "sp500_tr_yahoo_1d.csv": "^SP500TR",
    "move_yahoo_1d.csv": "^MOVE",
    "vnq_yahoo_1d.csv": "VNQ",
    "vnqi_yahoo_1d.csv": "VNQI",
}

# CBOE 지수 이력은 파일 전체를 다시 받아 통째로 바꾼다. 날짜가 MM/DD/YYYY라
# append 방식이 먹지 않고, 파일이 작다(200~480KB).
CBOE = {
    "cboe_vix_history.csv": "VIX",
    "vix9d_cboe_1d.csv": "VIX9D",
    "vix3m_cboe_1d.csv": "VIX3M",
    "vix6m_cboe_1d.csv": "VIX6M",
    "skew_cboe_1d.csv": "SKEW",
}

FRED = {
    "dtb3_fred.csv": "DTB3",
    "dfii10_fred.csv": "DFII10",
    "t10y2y_fred.csv": "T10Y2Y",
    "baa10y_fred.csv": "BAA10Y",
    "dgs2_fred.csv": "DGS2",
    "dgs30_fred.csv": "DGS30",
    "DGS10.csv": "DGS10",
    "hy_oas_fred.csv": "BAMLH0A0HYM2",
    "vxvcls_fred_1d.csv": "VXVCLS",
    "icsa_fred.csv": "ICSA",
    "unrate_fred.csv": "UNRATE",
    "usrec_fred.csv": "USREC",
    "ig_oas_fred_1d.csv": "BAMLC0A0CM",
    "t5yie_fred_1d.csv": "T5YIE",
    "t10yie_fred_1d.csv": "T10YIE",
    "t5yifr_fred_1d.csv": "T5YIFR",
}

BINANCE = {"btcusdt_binance_1d.csv": "BTCUSDT", "ethusdt_binance_1d.csv": "ETHUSDT"}
FUNDING = {"btcusdt_funding.csv": "BTCUSDT", "ethusdt_funding.csv": "ETHUSDT"}
COINBASE = {"btcusd_coinbase_1d.csv": "BTC-USD"}


def get(url: str, timeout: int = 45) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def get_plain(url: str, timeout: int = 45) -> bytes:
    """UA 헤더 없이 받는다. FRED 는 브라우저 비슷한 UA 를 30초 넘게 붙잡는다(2026-12-24 확인).
    GitHub Actions 러너에서 fredgraph.csv 가 모두 TimeoutError 로 실패한 원인이었다."""
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def get_via_reader(url: str, timeout: int = 120) -> bytes:
    """Yahoo가 이 컴퓨터 IP를 429로 막을 때 r.jina.ai 리더를 거쳐 받는다.

    2026-12-12 확인: query1/query2 모두 429 "Edge: Too Many Requests"이고
    쿠키(fc.yahoo.com)를 붙여도 같다. 리더는 같은 응답 본문을 그대로 돌려준다.
    """
    body = get("https://r.jina.ai/" + url, timeout=timeout)
    txt = body.decode("utf-8", "replace")
    i, j = txt.find("{"), txt.rfind("}")
    if i < 0 or j <= i:
        raise RuntimeError("리더 응답에 JSON이 없음")
    return txt[i:j + 1].encode()


def cboe_replace(path: Path, sym: str, dry: bool) -> tuple[int, str]:
    """CBOE 이력 CSV를 통째로 받아 바꾼다. 새 파일이 더 짧거나 머리글이 다르면 거부한다."""
    url = f"https://cdn.cboe.com/api/global/us_indices/daily_prices/{sym}_History.csv"
    data = get(url, timeout=90)
    new = data.decode("utf-8", "replace").splitlines()
    old = path.read_text(encoding="utf-8").splitlines()
    if not new or not old:
        return 0, "빈 파일"
    if new[0].strip() != old[0].strip():
        return 0, f"머리글 다름({new[0][:40]})"
    if len(new) < len(old):
        return 0, f"행이 줄어듦({len(old)}->{len(new)})"
    if len(new) == len(old) and new[-1].strip() == old[-1].strip():
        return 0, "끝값 같음"
    if not dry:
        SNAP.mkdir(exist_ok=True)
        stamp = old[-1].split(",")[0].strip().replace("/", "-")
        shutil.copy2(path, SNAP / f"{path.stem}_{stamp}{path.suffix}")
        path.write_bytes(data)
    return len(new) - len(old), f"{old[-1].split(',')[0]} -> {new[-1].split(',')[0]}"


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_rows(p: Path):
    with p.open(newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    return (rows[0], rows[1:]) if rows else ([], [])


def yahoo_rows(sym: str):
    url = ("https://query1.finance.yahoo.com/v8/finance/chart/"
           + urllib.parse.quote(sym) + "?range=1mo&interval=1d")
    try:
        body = get(url)
    except Exception:  # noqa: BLE001  429면 리더 경유
        body = get_via_reader(url)
    d = json.loads(body)
    res = d["chart"]["result"][0]
    ts = res.get("timestamp") or []
    q = res["indicators"]["quote"][0]
    adj = (res["indicators"].get("adjclose") or [{}])[0].get("adjclose") or q["close"]
    out = []
    for i, t in enumerate(ts):
        if q["close"][i] is None:
            continue
        day = datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d")
        a = adj[i] if adj[i] is not None else q["close"][i]
        out.append([day, q["open"][i], q["high"][i], q["low"][i],
                    q["close"][i], a, q["volume"][i] if q["volume"][i] is not None else 0])
    return out


def fred_rows(series: str):
    key = os.environ.get("FRED_API_KEY", "")
    if key:
        url = ("https://api.stlouisfed.org/fred/series/observations?series_id=" + series
               + "&api_key=" + key + "&file_type=json&observation_start=2000-01-01")
        d = json.loads(get(url))
        out = [[o["date"], o["value"]] for o in d.get("observations", [])
               if o["value"] not in ("", ".")]
        if out:
            return out
    body = get_plain("https://fred.stlouisfed.org/graph/fredgraph.csv?id=" + series, timeout=45)
    lines = [x for x in body.decode("utf-8", "replace").splitlines() if x.strip()]
    out = []
    for ln in lines[1:]:
        parts = ln.split(",")
        if len(parts) >= 2 and parts[1] not in ("", "."):
            out.append([parts[0], parts[1]])
    return out


def binance_rows(sym: str):
    out, end = [], None
    for _ in range(10):
        url = f"{BINANCE_API}/api/v3/klines?symbol={sym}&interval=1d&limit=1000"
        if end:
            url += f"&endTime={end}"
        ks = json.loads(get(url))
        if not ks:
            break
        for k in ks:
            out.append([datetime.fromtimestamp(k[0] / 1000, timezone.utc).strftime("%Y-%m-%d"),
                        k[1], k[2], k[3], k[4], k[5]])
        if len(ks) < 1000:
            break
        end = ks[0][0] - 1
    return out


def coinbase_rows(product: str):
    rows = json.loads(get("https://api.exchange.coinbase.com/products/" + product
                          + "/candles?granularity=86400&limit=300"))
    out = []
    for t, low, high, o, c, v in rows:
        out.append([datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d"),
                    o, high, low, c, v])
    return out


def funding_rows(sym: str, start_ms: int | None = None):
    out, start = [], start_ms
    for _ in range(20):
        url = f"{FAPI_API}/fapi/v1/fundingRate?symbol={sym}&limit=1000"
        if start:
            url += f"&startTime={start}"
        rows = json.loads(get(url))
        if not rows:
            break
        for r in rows:
            stamp = datetime.fromtimestamp(r["fundingTime"] / 1000, timezone.utc)
            out.append([stamp.strftime("%Y-%m-%d %H:%M:%S.") + f"{r['fundingTime'] % 1000:03d}",
                        r["fundingRate"]])
        if len(rows) < 1000:
            break
        start = rows[-1]["fundingTime"] + 1
    return out


def fmt(val, like: str) -> str:
    if val is None:
        return ""
    if like and "." in like:
        dec = len(like.split(".")[1])
        try:
            return f"{float(val):.{dec}f}"
        except (TypeError, ValueError):
            return str(val)
    return str(val)


YAHOO_COLS = ["date", "open", "high", "low", "close", "adjclose", "volume"]


def align_row(row, header, sample):
    """새 행을 기존 머리글 폭에 맞춘다. 이름이 같으면 이름으로 고른다.

    Yahoo 7칸 행을 date,close 2칸 파일에 그대로 붙여 파일을 깨뜨린 일이 있어
    (2026-12-01, gold_gcf·si_f) 폭이 다르면 이름으로 맞추고, 이름을 못 찾으면
    자르거나 빈 칸으로 채운다. 기존 표기를 깨지 않는 쪽이 우선이다.
    """
    if len(row) == len(header):
        return [str(v) for v in row]
    if len(row) == len(YAHOO_COLS):
        by_name = dict(zip(YAHOO_COLS, row))
        if all(h in by_name for h in header):
            return [str(by_name[h]) for h in header]
    out = []
    for i, h in enumerate(header):
        if i == 0:
            out.append(str(row[0]))
        elif i < len(row):
            out.append(fmt(row[i], sample[i] if i < len(sample) else ""))
        else:
            out.append("")
    return out


def append_new(path: Path, new_rows, dry: bool):
    header, old = read_rows(path)
    if not old:
        return 0, "", "빈 파일"
    last = old[-1][0]
    sample = old[-1]
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    fresh = sorted([r for r in new_rows
                    if r[0] > last and not (len(r[0]) == 10 and r[0] >= today)],
                   key=lambda r: r[0])
    if not fresh:
        return 0, last, "새 행 없음"
    shaped = [align_row(r, header, sample) for r in fresh]
    if not dry:
        SNAP.mkdir(exist_ok=True)
        shutil.copy2(path, SNAP / f"{path.stem}_{last}{path.suffix}")
        with path.open("a", newline="", encoding="utf-8") as f:
            csv.writer(f, lineterminator="\n").writerows(shaped)
    return len(shaped), last, f"{shaped[0][0]}..{shaped[-1][0]}"


def last_date(path: Path) -> str:
    _, rows = read_rows(path)
    return rows[-1][0] if rows else ""


def update_manifest(changed: dict[str, Path]) -> int:
    text = MANIFEST.read_text(encoding="utf-8")
    blocks = re.split(r"(?m)^(  - id: .*)$", text)
    out, touched = [blocks[0]], 0
    for i in range(1, len(blocks), 2):
        head, body = blocks[i], blocks[i + 1]
        m = re.search(r"(?m)^    path: (\S+)$", body)
        target = changed.get(m.group(1)) if m else None
        if target and target.exists():
            body = re.sub(r"(?m)^    sha256: .*$", f'    sha256: "{sha256_file(target)}"', body)
            body = re.sub(r"(?m)^    period_end: .*$", f"    period_end: {last_date(target)}", body)
            touched += 1
        out.append(head)
        out.append(body)
    new_text = "".join(out)
    if touched and new_text != text:
        MANIFEST.write_text(new_text, encoding="utf-8")
    return touched


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    changed, fails = {}, []

    jobs = [("yahoo", n, s) for n, s in YAHOO.items()]
    jobs += [("fred", n, s) for n, s in FRED.items()]
    jobs += [("binance", n, s) for n, s in BINANCE.items()]
    jobs += [("coinbase", n, s) for n, s in COINBASE.items()]
    jobs += [("funding", n, s) for n, s in FUNDING.items()]
    jobs += [("cboe", n, s) for n, s in CBOE.items()]

    for kind, name, sym in jobs:
        path = RAW / name
        if not path.exists():
            fails.append((name, "파일 없음"))
            continue
        try:
            if kind == "yahoo":
                rows = yahoo_rows(sym)
            elif kind == "fred":
                rows = fred_rows(sym)
            elif kind == "cboe":
                n, note = cboe_replace(path, sym, args.dry_run)
                if n:
                    changed[f"data/raw/{name}"] = path
                    print(f"[갱신] {name:30s} +{n:3d}행  {note}", flush=True)
                else:
                    print(f"[같음] {name:30s} {note}", flush=True)
                continue
            elif kind == "binance":
                rows = binance_rows(sym)
            elif kind == "coinbase":
                rows = coinbase_rows(sym)
            else:
                _, old = read_rows(path)
                start = None
                if old:
                    stamp = datetime.strptime(old[-1][0][:19], "%Y-%m-%d %H:%M:%S")
                    start = int(stamp.replace(tzinfo=timezone.utc).timestamp() * 1000)
                rows = funding_rows(sym, start)
        except Exception as exc:  # noqa: BLE001
            fails.append((name, f"{type(exc).__name__}: {str(exc)[:70]}"))
            print(f"[실패] {name:30s} {type(exc).__name__}", flush=True)
            continue
        if not rows:
            fails.append((name, "응답 비어 있음"))
            print(f"[실패] {name:30s} 응답 비어 있음", flush=True)
            continue
        n, prev, note = append_new(path, rows, args.dry_run)
        if n:
            changed[f"data/raw/{name}"] = path
            print(f"[갱신] {name:30s} +{n:3d}행  {prev} -> {note}", flush=True)
        else:
            print(f"[같음] {name:30s} 끝 {prev} ({note})", flush=True)

    if not args.dry_run and changed:
        print(f"manifest 갱신 {update_manifest(changed)}건", flush=True)
    print("\n실패:", flush=True)
    if not fails:
        print("  없음", flush=True)
    for name, why in fails:
        print(f"  {name}: {why}", flush=True)


if __name__ == "__main__":
    main()
