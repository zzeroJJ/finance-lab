#!/usr/bin/env python3
"""data/manifest.yaml 의 sha256·period_end 를 실제 파일과 맞춘다 (Finance-lab-Manager).

원자료를 새로 받은 뒤 해시와 기간만 다시 적는다. 값이나 파일 내용은 건드리지 않는다.
디렉터리 항목과 압축 파일은 period_end 를 그대로 둔다.

사용: ~/venv/bin/python data/fetch/sync_manifest.py [--check]
"""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "data" / "manifest.yaml"


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def tail_period(p: Path) -> str | None:
    if p.suffix.lower() != ".csv":
        return None
    try:
        with p.open("rb") as f:
            f.seek(0, 2)
            size = f.tell()
            f.seek(max(0, size - 4096))
            tail = f.read().decode("utf-8", "replace").strip().splitlines()
    except OSError:
        return None
    if len(tail) < 2:
        return None
    first = tail[-1].split(",")[0].strip()
    return first or None


def main() -> None:
    check = "--check" in sys.argv
    text = MANIFEST.read_text(encoding="utf-8")
    blocks = re.split(r"(?m)^(  - id: .*)$", text)
    out = [blocks[0]]
    changed = 0
    bad = []
    for i in range(1, len(blocks), 2):
        head, body = blocks[i], blocks[i + 1]
        m = re.search(r"(?m)^    path: (\S+)$", body)
        if not m:
            out += [head, body]
            continue
        rel = m.group(1)
        target = ROOT / rel
        if not target.exists() or target.is_dir():
            out += [head, body]
            continue
        digest = sha256_file(target)
        new_body = re.sub(r"(?m)^    sha256: .*$", f'    sha256: "{digest}"', body)
        end = tail_period(target)
        if end:
            new_body = re.sub(r"(?m)^    period_end: .*$", f"    period_end: {end}", new_body)
        if new_body != body:
            changed += 1
            bad.append(head.strip())
        out += [head, new_body]
    new_text = "".join(out)
    if check:
        print(f"바뀔 항목 {changed}건")
        for b in bad:
            print("  " + b)
        return
    if changed:
        MANIFEST.write_text(new_text, encoding="utf-8")
    print(f"manifest 갱신 {changed}건")


if __name__ == "__main__":
    main()
