#!/usr/bin/env python3
"""실행 폴더와 저장소 사본의 엔진 코드를 대조한다.

  python3 engine_sync.py --check    두 벌이 같은지만 본다. 다르면 exit 3
  python3 engine_sync.py --push     이 폴더(저장소) -> 실행 폴더
  python3 engine_sync.py --pull     실행 폴더 -> 이 폴더 (급히 고친 날 커밋용)

실행 폴더 기본값은 /home/rakazo/tmp/cf_v8/coin-frontier. --engine 또는 COIN_ENGINE 으로 바꾼다.
자료(cache/·results/)는 건드리지 않고 .py·README·requirements 만 본다.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import sys
from pathlib import Path

FILES = (
    "charts.py", "config.py", "fetch.py", "gen_html.py", "manifest.py",
    "measure.py", "run.py", "sleeve.py", "weights.py",
    "README.md", "requirements.txt",
)
HERE = Path(__file__).resolve().parent
DEFAULT_ENGINE = "/home/rakazo/tmp/cf_v8/coin-frontier"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--push", action="store_true")
    g.add_argument("--pull", action="store_true")
    ap.add_argument("--engine", default=os.environ.get("COIN_ENGINE", DEFAULT_ENGINE))
    a = ap.parse_args()

    engine = Path(a.engine).expanduser()
    if not engine.is_dir():
        print(f"실행 폴더가 없다: {engine}", file=sys.stderr)
        return 2

    diffs = []
    for name in FILES:
        src, dst = HERE / name, engine / name
        if not src.exists() or not dst.exists():
            diffs.append((name, "한쪽 없음" if src.exists() or dst.exists() else "둘 다 없음"))
        elif sha(src) != sha(dst):
            diffs.append((name, "다름"))

    if a.check:
        if not diffs:
            print(f"같음 {len(FILES)}파일 (engine={engine})")
            return 0
        for name, why in diffs:
            print(f"드리프트 {name}: {why}")
        print(f"--push(저장소->실행) 또는 --pull(실행->저장소)로 맞춘다. {len(diffs)}파일", file=sys.stderr)
        return 3

    src_dir, dst_dir = (HERE, engine) if a.push else (engine, HERE)
    copied = 0
    for name in FILES:
        s, d = src_dir / name, dst_dir / name
        if s.exists() and (not d.exists() or sha(s) != sha(d)):
            shutil.copy2(s, d)
            copied += 1
            print(f"복사 {name}")
    print(f"{'push' if a.push else 'pull'} {copied}파일 ({src_dir} -> {dst_dir})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
