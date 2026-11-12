#!/usr/bin/env python3
"""기본 자료 세트를 받아 data/raw/ 에 저장하고 sha256을 출력한다.

Finance-lab-Manager가 2026-11-13에 만든 기본선이다(D-0034). YJK 지시:
"data에는 data가 있어야하는거 아니야? 기본적인 데이터는 필요하지 않나...
S&P500이나 등등 봇들이 필요한 각종 자료들 말이야"

받는 곳은 둘 다 키가 필요 없다.
- FRED 그래프 CSV: https://fred.stlouisfed.org/graph/fredgraph.csv?id=<SERIES>
- Yahoo Finance chart API: https://query1.finance.yahoo.com/v8/finance/chart/<SYMBOL>
- Kenneth French Data Library: zip 안의 CSV

사용:
    python3 data/fetch/fetch_baseline.py            # 없는 것만 받는다
    python3 data/fetch/fetch_baseline.py --force    # 전부 다시 받는다
    python3 data/fetch/fetch_baseline.py --manifest # 매니페스트에 붙일 YAML만 출력
    python3 data/fetch/fetch_baseline.py --check    # 매니페스트 전 항목을 YAML로 읽어 해시 대조

주의: 저장 위치는 data/raw/ 이고, 이 경로는 공유 저장소
/home/rakazo/shared/finance-lab-data/raw 를 가리키는 심볼릭 링크다.
클론마다 따로 받지 않는다.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import pathlib
import sys
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(ROOT, "data", "raw")
UA = {"User-Agent": "Mozilla/5.0 (finance-lab baseline fetch)"}

FRED_SERIES = [
    # id, FRED series, 설명, 단위, 주기
    ("unrate_fred", "UNRATE", "실업률 (계절조정)", "percent", "monthly"),
    ("icsa_fred", "ICSA", "신규 실업수당 청구건수 (계절조정)", "persons", "weekly"),
    ("t10y2y_fred", "T10Y2Y", "10년-2년 국채 스프레드", "percent", "daily"),
    ("baa10y_fred", "BAA10Y", "무디스 Baa 회사채 - 10년 국채 스프레드", "percent", "daily"),
    ("hy_oas_fred", "BAMLH0A0HYM2", "미국 하이일드 OAS (ICE BofA). FRED 그래프 CSV가 최근 3년만 주므로 period_start가 짧다. 전체 이력은 FRED API 키가 필요하다", "percent", "daily"),
    ("usrec_fred", "USREC", "NBER 경기침체 기간 표시 (0/1)", "flag", "monthly"),
    ("dgs2_fred", "DGS2", "2년 국채 금리", "percent", "daily"),
]

YAHOO_SYMBOLS = [
    # id, 심볼, 설명
    ("sp500_yahoo_1d", "^GSPC", "S&P 500 지수 일별 OHLC"),
    ("nasdaq_comp_yahoo_1d", "^IXIC", "NASDAQ 종합 지수 일별 OHLC"),
    ("vix_yahoo_1d", "^VIX", "CBOE 변동성 지수 일별 종가"),
    ("russell2000_yahoo_1d", "^RUT", "Russell 2000 지수 일별 OHLC"),
]

FRENCH = [
    # id, zip URL, zip 안 CSV 이름 조각, 설명
    (
        "ff_factors_daily",
        "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_daily_CSV.zip",
        "F-F_Research_Data_Factors_daily",
        "Fama-French 3요인 + RF 일별",
    ),
    (
        "ff_momentum_daily",
        "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Momentum_Factor_daily_CSV.zip",
        "F-F_Momentum_Factor_daily",
        "Fama-French 모멘텀 요인 일별",
    ),
]


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def get(url: str, timeout: int = 90) -> bytes:
    request = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def write_if_needed(path: str, data: bytes, force: bool) -> str:
    if os.path.exists(path) and not force:
        return "kept"
    tmp = path + ".part"
    with open(tmp, "wb") as handle:
        handle.write(data)
    os.replace(tmp, path)
    return "wrote"


def fetch_fred(force: bool) -> list[dict]:
    rows = []
    for did, series, desc, unit, freq in FRED_SERIES:
        url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=" + series
        try:
            body = get(url)
        except Exception as exc:  # noqa: BLE001
            print(f"[fail] {did}: {exc}", file=sys.stderr)
            continue
        text = body.decode("utf-8", "replace")
        lines = [line for line in text.splitlines() if line.strip()]
        if len(lines) < 10:
            print(f"[fail] {did}: 행이 {len(lines)}개뿐", file=sys.stderr)
            continue
        path = os.path.join(RAW, did + ".csv")
        state = write_if_needed(path, body, force)
        first = lines[1].split(",")[0]
        last = lines[-1].split(",")[0]
        rows.append(
            dict(
                id=did,
                source=f"FRED / {series} (fredgraph.csv, API 키 없음)",
                path=f"data/raw/{did}.csv",
                sha256=sha256_file(path),
                period_start=first,
                period_end=last,
                timezone="America/New_York",
                unit=unit,
                frequency=freq,
                notes=f"{desc}. {datetime.now(timezone.utc).date()} 수집.",
            )
        )
        print(f"[ok] {did} {first}..{last} rows={len(lines)-1} {state}")
    return rows


def fetch_yahoo(force: bool) -> list[dict]:
    rows = []
    now = int(datetime.now(timezone.utc).timestamp())
    for did, symbol, desc in YAHOO_SYMBOLS:
        url = (
            "https://query1.finance.yahoo.com/v8/finance/chart/"
            f"{urllib.parse.quote(symbol)}?period1=0&period2={now}"
            "&interval=1d&events=div%2Csplit"
        )
        try:
            body = get(url)
            payload = json.loads(body)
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
        path = os.path.join(RAW, did + ".csv")
        state = write_if_needed(path, buffer.getvalue().encode("utf-8"), force)
        rows.append(
            dict(
                id=did,
                source=f"Yahoo Finance chart API / {symbol} (interval=1d, 조정 없음 close + adjclose)",
                path=f"data/raw/{did}.csv",
                sha256=sha256_file(path),
                period_start=date_first(path),
                period_end=date_last(path),
                timezone="America/New_York",
                unit="index_points",
                frequency="daily",
                notes=f"{desc}. 거래일만. adjclose는 close의 복제다(지수라 배당 조정이 없다). 배당 포함 수익률은 이 파일로 낼 수 없다. {datetime.now(timezone.utc).date()} 수집.",
            )
        )
        print(f"[ok] {did} rows={kept} {state}")
    return rows


def date_first(path: str) -> str:
    with open(path, encoding="utf-8") as handle:
        handle.readline()
        return handle.readline().split(",")[0]


def date_last(path: str) -> str:
    with open(path, encoding="utf-8") as handle:
        lines = [line for line in handle if line.strip()]
    return lines[-1].split(",")[0]


def fetch_french(force: bool) -> list[dict]:
    rows = []
    for did, url, needle, desc in FRENCH:
        try:
            blob = get(url)
            archive = zipfile.ZipFile(io.BytesIO(blob))
            name = next(n for n in archive.namelist() if needle in n and n.lower().endswith(".csv"))
            body = archive.read(name)
        except Exception as exc:  # noqa: BLE001
            print(f"[fail] {did}: {exc}", file=sys.stderr)
            continue
        path = os.path.join(RAW, did + ".csv")
        state = write_if_needed(path, body, force)
        text = body.decode("latin-1")
        dates = [line.split(",")[0].strip() for line in text.splitlines() if line[:8].isdigit()]
        rows.append(
            dict(
                id=did,
                source=f"Kenneth R. French Data Library / {name}",
                path=f"data/raw/{did}.csv",
                sha256=sha256_file(path),
                period_start=fmt_french(dates[0]) if dates else "TBD",
                period_end=fmt_french(dates[-1]) if dates else "TBD",
                timezone="America/New_York",
                unit="percent",
                frequency="daily",
                notes=f"{desc}. 원 파일 머리말·꼬리말 그대로. -99.99/-999는 원 라이브러리 결측 표시. {datetime.now(timezone.utc).date()} 수집.",
            )
        )
        print(f"[ok] {did} rows={len(dates)} {state}")
    return rows


def fmt_french(value: str) -> str:
    value = value.strip()
    if len(value) == 8:
        return f"{value[:4]}-{value[4:6]}-{value[6:]}"
    return value


def emit_manifest(rows: list[dict]) -> None:
    for row in rows:
        print(f"  - id: {row['id']}")
        print(f'    source: "{row["source"]}"')
        print(f"    path: {row['path']}")
        print(f'    sha256: "{row["sha256"]}"')
        print(f"    period_start: {row['period_start']}")
        print(f"    period_end: {row['period_end']}")
        print(f"    timezone: {row['timezone']}")
        print(f'    notes: "{row["notes"]}"')
        print()


def tree_hash(d: str) -> tuple[str, int]:
    """디렉터리 트리 해시. 상대경로 사전순으로 `sha256  상대경로` 줄을 만들고 개행으로 잇는다."""
    base = pathlib.Path(d)
    lines = []
    for f in sorted(base.rglob("*"), key=lambda x: str(x.relative_to(base))):
        if f.is_file():
            lines.append(hashlib.sha256(f.read_bytes()).hexdigest() + "  " + f.relative_to(base).as_posix())
    blob = "".join(line + "\n" for line in lines)
    return hashlib.sha256(blob.encode()).hexdigest(), len(lines)


def check_manifest() -> int:
    """매니페스트를 YAML로 읽어 전 항목의 필드와 파일 해시를 대조한다.

    정규식 기반 검증기(projects/coin/experiments/C004/verify_hashes.py)는 YAML이
    깨져도 항목을 건너뛰고 "ok"로 보고한다. 2026-11-13 D-0034의 unrate_fred
    들여쓰기 오류가 그 경우였다(29건 중 28건만 보고). 이 함수는 파싱 실패를
    그 자체로 실패로 만들고, 항목 수와 해시를 한 번에 센다.
    """
    import yaml

    path = os.path.join(ROOT, "data", "manifest.yaml")
    try:
        doc = yaml.safe_load(open(path, encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL 파싱: {exc}", file=sys.stderr)
        return 2

    bad = 0
    unknown = [k for k in (doc or {}) if k not in ("version", "datasets")]
    for k in unknown:
        print(f"FAIL 최상위 키 {k!r}: 허용된 키는 version, datasets 뿐이다")
        bad += 1

    items = (doc or {}).get("datasets") or []
    seen: dict[str, int] = {}
    trees = 0
    for it in items:
        did = it.get("id") or "<id 없음>"
        seen[did] = seen.get(did, 0) + 1
        missing = [k for k in ("id", "source", "path", "sha256", "period_start", "period_end")
                   if not it.get(k)]
        if missing:
            print(f"FAIL 필드 {did}: {', '.join(missing)}")
            bad += 1
            continue
        target = os.path.join(ROOT, it["path"])
        if not os.path.exists(target):
            print(f"FAIL 없음 {did}: {it['path']}")
            bad += 1
            continue
        if os.path.isdir(target):
            trees += 1
            if not it.get("sha256_scope"):
                print(f"FAIL 트리 범위 {did}: sha256_scope 없음")
                bad += 1
                continue
            th, n = tree_hash(target)
            if th != it["sha256"]:
                print(f"FAIL 트리 해시 {did}: 기대 {it['sha256'][:12]} 실제 {th[:12]} ({n}파일)")
                bad += 1
            continue
        h = hashlib.sha256(open(target, "rb").read()).hexdigest()
        if h != it["sha256"]:
            print(f"FAIL 해시 {did}: 기대 {it['sha256'][:12]} 실제 {h[:12]}")
            bad += 1

    dup = [k for k, v in seen.items() if v > 1]
    for d in dup:
        print(f"FAIL 중복 id: {d} x{seen[d]}")
        bad += len(dup)

    print(f"매니페스트 {len(items)}건 (단일 {len(items) - trees}, 트리 {trees}), 실패 {bad}건, 중복 id {len(dup)}건")
    return 0 if bad == 0 else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="finance-lab 기본 자료 세트 수집")
    parser.add_argument("--force", action="store_true", help="이미 있어도 다시 받는다")
    parser.add_argument("--manifest", action="store_true", help="매니페스트 YAML만 출력")
    parser.add_argument("--check", action="store_true", help="매니페스트 전 항목 점검")
    args = parser.parse_args()

    if args.check:
        return check_manifest()

    if not os.path.isdir(RAW):
        print(f"data/raw 가 없다: {RAW}", file=sys.stderr)
        return 2

    rows: list[dict] = []
    rows += fetch_fred(args.force)
    rows += fetch_yahoo(args.force)
    rows += fetch_french(args.force)

    if args.manifest:
        emit_manifest(rows)
    print(f"완료: {len(rows)}건")
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
