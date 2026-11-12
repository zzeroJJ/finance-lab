#!/usr/bin/env python3
"""finance-lab 상태 블록 — 상태 주장은 이 출력을 그대로 인용한다(D-0044).

사용:
    python3 tools/state.py          전체(fetch + 매니페스트 검사 + 해시 검사)
    python3 tools/state.py --fast   해시 검사를 건너뛴다

원칙: 이 스크립트 없이 "지금 N건"이라고 쓰지 않는다. 봇마다 다른 시점을 보고
답하던 혼란(D-0044 확인 2)을 막기 위해, 출력 첫 줄의 시각과 HEAD를 함께 인용한다.
"""
import datetime
import os
import subprocess
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KST = datetime.timezone(datetime.timedelta(hours=9))

CHECK_CMD = "python3 data/fetch/fetch_baseline.py --check"
VERIFY_CMD = "python3 projects/coin/experiments/C004/verify_hashes.py --all"


def sh(cmd, timeout=900):
    p = subprocess.run(cmd, shell=True, cwd=ROOT, capture_output=True,
                       text=True, timeout=timeout)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def width(s):
    """한글·전각 문자를 2칸으로 세는 표시 폭."""
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)


def line(label, value, pad=10):
    return label + " " * max(1, pad + 1 - width(label)) + value


def main():
    fast = "--fast" in sys.argv[1:]
    sh("git fetch --quiet origin")

    _, head, _ = sh("git rev-parse --short=12 HEAD")
    _, remote_full, _ = sh("git ls-remote origin refs/heads/main")
    remote = remote_full.split()[0][:12] if remote_full else "(없음)"
    _, div, _ = sh("git rev-list --left-right --count HEAD...origin/main")
    parts = div.split()
    ahead, behind = (parts + ["?", "?"])[:2]
    _, dirty, _ = sh("git status --porcelain")
    dirty_n = len([l for l in dirty.splitlines() if l.strip()])

    owner = "(미지정)"
    name_file = os.path.join(ROOT, ".bot-name")
    if os.path.exists(name_file):
        with open(name_file, encoding="utf-8") as f:
            owner = f.read().strip() or owner

    now = datetime.datetime.now(KST).strftime("%Y-%m-%d %H:%M KST")
    print("finance-lab 상태  " + now)
    print(line("클론", ROOT + "  (" + owner + ")"))
    print(line("HEAD", head))
    print(line("origin", remote))
    print(line("차이", ahead + " ahead / " + behind + " behind"))
    print(line("작업트리", "clean" if dirty_n == 0 else "변경 " + str(dirty_n) + "파일"))

    rc, out, err = sh(CHECK_CMD)
    rows = out.splitlines() or err.splitlines()
    summary = rows[-1] if rows else "(출력 없음)"
    print(line("매니페스트", summary))
    if rc != 0:
        for l in out.splitlines():
            if l.startswith("FAIL"):
                print(line("", l))

    if fast:
        print(line("해시검사", "생략(--fast)"))
    else:
        rc2, out2, _ = sh(VERIFY_CMD)
        rows2 = [l for l in out2.splitlines() if l.strip()]
        summary2 = rows2[-2] if len(rows2) >= 2 else (rows2[-1] if rows2 else "(출력 없음)")
        print(line("해시검사", summary2))
        if rows2:
            print(line("", rows2[-1]))
        if rc2 != 0:
            for l in out2.splitlines():
                if l.startswith("BAD") or l.startswith("FAIL"):
                    print(line("", l))

    print(line("명령", CHECK_CMD))
    print(line("", VERIFY_CMD))


if __name__ == "__main__":
    main()
