#!/usr/bin/env python3
"""엔진 cache/raw 의 CSV 가 깨졌는지 본다. 기본은 보고만, --fix 주면 고친다.

2026-12-08 사고 대응: 컴퓨터가 크래시로 다시 올라오면서 패널 캐시 49파일의 한 줄이
NUL 바이트로 덮였다. 그 줄을 읽은 fetch.last_key() 가 쓰레기를 돌려줘 75일 창을 통째로
다시 붙였고, 같은 시각 행이 72개씩 중복됐다. pandas 는 NUL 때문에 파싱에서 죽었다.

검사 항목:
  NUL   파일 안에 NUL 바이트가 있는 줄
  DUP   같은 첫 칸(시각·날짜)이 두 번 이상 나오는 행
  ORDER 첫 칸이 줄 순서대로 커지지 않는 곳
  GAP   최근 --days 일 안에서 하루(또는 파일 간격)가 빠진 곳
  FIELDS 칸 수가 그 파일의 최빈값과 다른 줄

--fix 는 NUL 줄과 칸 수가 어긋난 줄을 버리고, 첫 칸 기준으로 중복을 없애고 정렬해
다시 쓴다. 원본은 --backup 폴더에 남긴다. 자료를 새로 받지 않으므로, 지워진 행이
창 안이면 다음 fetch 가 그 구간을 다시 붙인다(fetch 는 이제 중복을 거른다).
"""
from __future__ import annotations

import argparse
import collections
import re
import shutil
import sys
from pathlib import Path

KEY_RE = re.compile(r"^(?:\d{10,13}|\d{4}-\d{2}-\d{2})$")

# 구멍을 따로 보는 결정용 계열. 알트 패널 전체는 상장·거래정지로 구멍이 정상이라 뺀다.
# 시각 계열이 아닌 진단·상태 파일. 여기 있는 이름은 검사에서 뺀다.
SKIP = {"sleeve_positions_1y.csv"}

CRITICAL = {
    "spot_btcusdt_binance_1d.csv",
    "spot_ethusdt_binance_1d.csv",
    "um/fr/BTCUSDT.csv",
    "um/kl/BTCUSDT.csv",
}


def scan(path: Path, days: int) -> dict:
    raw = path.read_bytes()
    out = {"nul": 0, "fields": 0, "dup": 0, "order": 0, "gap": []}
    lines = raw.split(b"\n")
    keys: list[str] = []
    field_counts: collections.Counter[int] = collections.Counter()
    parsed: list[tuple[str, list[str]]] = []
    for line in lines:
        if not line:
            continue
        if b"\x00" in line:
            out["nul"] += 1
            continue
        parts = line.decode("utf-8", "replace").split(",")
        field_counts[len(parts)] += 1
        parsed.append((parts[0].strip(), parts))
    if not parsed:
        return out
    mode = field_counts.most_common(1)[0][0]
    kept: list[tuple[str, list[str]]] = []
    for key, parts in parsed:
        if len(parts) != mode or not KEY_RE.match(key):
            out["fields"] += 1
            continue
        kept.append((key, parts))
        keys.append(key)
    seen: set[str] = set()
    for key in keys:
        if key in seen:
            out["dup"] += 1
        seen.add(key)
    for a, b in zip(keys, keys[1:]):
        if b <= a:
            out["order"] += 1
    uniq = sorted(seen)
    if not uniq:
        return out
    try:
        nums = [float(k) for k in uniq]
        step = 86400000.0
        recent = [n for n in nums if n > nums[-1] - days * step]
        for a, b in zip(recent, recent[1:]):
            if b - a > step * 1.5:
                out["gap"].append((a, b))
    except ValueError:
        if "-" in uniq[0]:
            from datetime import date

            def to_d(s: str) -> date:
                y, m, d = s.split("-")
                return date(int(y), int(m), int(d))

            ds = [to_d(k) for k in sorted(seen)]
            recent = [d for d in ds if (ds[-1] - d).days <= days]
            for a, b in zip(recent, recent[1:]):
                if (b - a).days > 1:
                    out["gap"].append((a.isoformat(), b.isoformat()))
    return out


def fix(path: Path, backup: Path | None, root: Path) -> tuple[int, int]:
    raw = path.read_bytes()
    field_counts: collections.Counter[int] = collections.Counter()
    parsed: list[tuple[str, list[str]]] = []
    for line in raw.split(b"\n"):
        if not line or b"\x00" in line:
            continue
        parts = line.decode("utf-8", "replace").split(",")
        field_counts[len(parts)] += 1
        parsed.append((parts[0].strip(), parts))
    if not parsed:
        return 0, 0
    mode = field_counts.most_common(1)[0][0]
    keep: dict[str, list[str]] = {}
    for key, parts in parsed:
        if len(parts) == mode and KEY_RE.match(key):
            keep[key] = parts
    ordered = sorted(keep, key=lambda k: (float(k) if k.isdigit() else k))
    body = "\n".join(",".join(keep[k]) for k in ordered) + "\n"
    if body.encode("utf-8") == raw:
        return len(parsed), 0
    if backup is not None:
        target = backup / path.relative_to(root).parent
        target.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target / path.name)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(body, encoding="utf-8")
    tmp.replace(path)
    return len(parsed), len(ordered)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="cache/raw")
    ap.add_argument("--days", type=int, default=400)
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("--backup", default="/tmp/raw-integrity-backup")
    args = ap.parse_args()
    root = Path(args.raw)
    # 0파일 통과를 막는다. 기본값이 cwd 기준 상대경로라 저장소 뿌리에서 돌리면
    # 아무것도 안 보고 "깨짐 0"으로 exit 0 이 났다(2026-12-08 지적).
    if not root.is_dir():
        print(f"검사 경로가 없다: {args.raw} (해석: {root.resolve()})", file=sys.stderr)
        return 2
    files = sorted(p for p in root.rglob("*.csv") if p.name not in SKIP)
    if not files:
        print(
            f"검사 0파일: {root.resolve()} 에 csv 가 없다. 엔진 폴더에서 --raw cache/raw 로 준다.",
            file=sys.stderr,
        )
        return 2
    bad = []
    gaps = []
    for p in files:
        rep = scan(p, args.days)
        if rep["nul"] or rep["dup"] or rep["order"]:
            bad.append((p, rep))
        if rep["gap"] and str(p.relative_to(root)) in CRITICAL:
            gaps.append((p, rep))
    print(f"검사 {len(files)}파일, 깨짐 {len(bad)}파일, 결정용 구멍 {len(gaps)}파일 (창 {args.days}일)")
    for p, rep in bad:
        print(f"  {p.relative_to(root)}  NUL {rep['nul']}  DUP {rep['dup']}  ORDER {rep['order']}")
    for p, rep in gaps:
        for a, b in rep["gap"][:3]:
            print(f"  구멍 {p.relative_to(root)}  {a} -> {b}")
    if not args.fix:
        return 1 if (bad or gaps) else 0
    back = Path(args.backup) if args.backup else None
    fixed = 0
    for p, _ in bad:
        before, after = fix(p, back, root)
        if before != after:
            fixed += 1
            print(f"  고침 {p.relative_to(root)}: {before}행 -> {after}행")
    print(f"고친 파일 {fixed}개, 원본 {args.backup}")
    left = [p for p in files if scan(p, args.days)["nul"] or scan(p, args.days)["dup"]]
    print(f"남은 NUL·DUP 파일 {len(left)}개")
    return 0 if not left else 2


if __name__ == "__main__":
    sys.exit(main())
