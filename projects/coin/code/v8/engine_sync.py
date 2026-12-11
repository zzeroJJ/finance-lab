#!/usr/bin/env python3
"""엔진 코드와 자료 링크를 점검한다.

  python3 engine_sync.py --check    코드 대조 + 자료 링크 점검. 하나라도 어긋나면 exit 3

2026-12-11 이동 뒤로 코드는 이 폴더 한 벌뿐이다(옛 실행 폴더는 이 폴더를 가리키는 심링크).
그래서 --check 는 같은 폴더를 자기가 자기와 비교하지 않고 "코드 한 벌(대조 없음)"을 인쇄한다.
실제로 보는 것은 자료 링크다.
cache·results·charts 가 저장소 밖(/home/rakazo/coin-frontier-data)을 가리켜야 한다.
링크가 끊기면 fetch 가 저장소 안에 새 cache/raw 를 만들어 원자료가 갈라진다.

--push/--pull 은 옛 두 벌 시절 도구다. --engine 으로 다른 폴더를 주면 지금도 쓴다.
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
DATA_LINKS = ("cache", "results", "charts")
DEFAULT_ENGINE = str(HERE)   # 2026-12-11 이동: 코드와 실행 폴더가 하나다


def data_links() -> list[str]:
    """자료 링크가 저장소 밖을 가리키는지 본다. 어긋난 링크를 문장으로 돌려준다."""
    bad = []
    for name in DATA_LINKS:
        p = HERE / name
        if not p.is_symlink():
            bad.append(f"{name}: 심링크가 아니다(저장소 안에 실제 폴더가 생겼다)")
        elif not p.exists():
            bad.append(f"{name}: 대상이 없다 -> {os.readlink(p)}")
        else:
            tgt = p.resolve()
            if tgt == HERE or HERE in tgt.parents:
                bad.append(f"{name}: 저장소 안({tgt})을 가리킨다")
    return bad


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

    self_copy = engine.resolve() == HERE.resolve()

    diffs = []
    for name in FILES:
        src, dst = HERE / name, engine / name
        if not src.exists() or not dst.exists():
            diffs.append((name, "한쪽 없음" if src.exists() or dst.exists() else "둘 다 없음"))
        elif sha(src) != sha(dst):
            diffs.append((name, "다름"))

    if a.check:
        bad = data_links()
        if not diffs:
            if self_copy:
                print(f"코드 한 벌(대조 없음) (engine={engine})")
            else:
                print(f"같음 {len(FILES)}파일 (engine={engine})")
        for name, why in diffs:
            print(f"드리프트 {name}: {why}")
        if bad:
            for line in bad:
                print(f"자료 링크 {line}", file=sys.stderr)
            print(f"자료 링크 {len(bad)}/{len(DATA_LINKS)} 어긋남. 링크를 고치기 전에는 돌리지 않는다.", file=sys.stderr)
            return 3
        for name in DATA_LINKS:
            print(f"자료 링크 {name} -> {os.readlink(HERE / name)}")
        if not diffs:
            return 0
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
