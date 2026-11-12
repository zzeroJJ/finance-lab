#!/usr/bin/env python3
"""`projects/*/pass-watch.md`가 protocol/pass-watch-template.md 양식을 따르는지 점검한다.

AGENTS.md §7(프로젝트 폴더 양식)의 실행 점검기다. 문서를 읽기만 하고 고치지 않는다.

사용:
    python3 protocol/check_pass_watch.py
    python3 protocol/check_pass_watch.py projects/coin/pass-watch.md

종료 코드는 위반이 있으면 1, 없으면 0이다. Python 3 표준 라이브러리만 쓴다.
"""

from __future__ import annotations

import datetime
import glob
import os
import re
import sys

TITLE = "# PASS·WATCH 후보 — "
PURPOSE = "살아남은 PASS·WATCH 후보만 적는다. 철회·강등은 줄을 지우지 않고 이유를 남긴다."
BLOCK_KEYS = ("> 요약:", "> 등급 기준:", "> 원천:", "> 갱신:")
SECTIONS = (
    "## 1. 현재 후보",
    "## 2. 철회와 강등",
    "## 3. 기록용 후보",
    "## 4. 판단이 갈린 항목",
    "## 5. 범위 밖",
)
TOC = (
    "1. [현재 후보](#1-현재-후보)",
    "2. [철회와 강등](#2-철회와-강등)",
    "3. [기록용 후보](#3-기록용-후보)",
    "4. [판단이 갈린 항목](#4-판단이-갈린-항목)",
    "5. [범위 밖](#5-범위-밖)",
)
TABLE_HEAD = "| id | 등급 | 한 줄 요지 | 근거 |"
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SUBTOTAL = re.compile(r"^합계 ")
SUBTOTAL_REQUIRED = ("## 1. 현재 후보", "## 2. 철회와 강등", "## 3. 기록용 후보")


def split_sections(lines):
    """'## ' 제목과 그 절의 줄 목록. 첫 제목 앞의 줄은 버린다."""
    out = []
    cur = None
    for line in lines:
        if line.startswith("## "):
            cur = (line, [])
            out.append(cur)
        elif cur is not None:
            cur[1].append(line)
    return out


def table_rows(block):
    """절 안의 표 데이터 행. 머리줄·구분선은 뺀다."""
    rows = []
    for line in block:
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and cells[0] == "id":
            continue
        if cells and all(all(ch in "-: " for ch in c) for c in cells):
            continue
        rows.append(cells)
    return rows


def check(path, problems):
    lines = open(path, encoding="utf-8").read().splitlines()
    project = os.path.basename(os.path.dirname(path))

    if not lines or lines[0] != TITLE + project:
        problems.append("%s:1 첫 줄이 '%s%s'가 아니다" % (path, TITLE, project))

    quotes = [l for l in lines[:10] if l.startswith(">")]
    if len(quotes) != 4:
        problems.append("%s: 인용 블록이 네 줄이 아니다(%d줄)" % (path, len(quotes)))
    else:
        for got, want in zip(quotes, BLOCK_KEYS):
            if not got.startswith(want):
                problems.append(
                    "%s: 인용 블록 순서가 다르다. '%s' 자리에 '%s'" % (path, want, got)
                )
        stamp = quotes[3].split()[-1]
        if not DATE.match(stamp):
            problems.append("%s: 갱신 날짜가 YYYY-MM-DD가 아니다: %s" % (path, stamp))
        else:
            datetime.date.fromisoformat(stamp)

    if PURPOSE not in lines:
        problems.append("%s: 목적 문장이 없다(인용 블록 아래 한 줄)" % path)

    if "## 목차" not in lines:
        problems.append("%s: '## 목차'가 없다" % path)
    else:
        idx = lines.index("## 목차")
        got = [l for l in lines[idx + 1 : idx + 12] if l.strip() and not l.startswith("#")][:5]
        if tuple(got) != TOC:
            problems.append("%s: 목차 다섯 항목이 기준과 다르다" % path)

    sections = split_sections(lines)
    names = [s[0] for s in sections if s[0] != "## 목차"]
    if tuple(names) != SECTIONS:
        problems.append("%s: 절 제목·순서가 다르다: %s" % (path, " / ".join(names)))
        return

    for head, block in sections:
        if head == "## 목차":
            continue
        rows = table_rows(block)
        body = [l for l in block if l.strip()]
        if rows:
            heads = [l for l in block if l.startswith("| id ")]
            if not heads or heads[0].strip() != TABLE_HEAD:
                problems.append("%s: '%s' 표 머리가 기준과 다르다" % (path, head))
            ids = [r[0] for r in rows]
            if len(set(ids)) != len(ids):
                problems.append("%s: '%s'에 같은 id가 두 번 나온다" % (path, head))
            for r in rows:
                if len(r) != 4:
                    problems.append("%s: '%s' 행의 열이 4개가 아니다: %s" % (path, head, r[0]))
                    break
                if not all(c for c in r):
                    problems.append("%s: '%s' 빈 칸이 있다: %s" % (path, head, r[0]))
                    break
        elif not body:
            problems.append("%s: '%s'가 비었다. 내용이나 '없음.' 한 줄을 써야 한다" % (path, head))

        if head in SUBTOTAL_REQUIRED:
            has_rows = bool(rows)
            has_sum = any(SUBTOTAL.match(l) for l in block)
            if has_rows and not has_sum:
                problems.append("%s: '%s' 표 아래에 '합계' 줄이 없다" % (path, head))


def main(argv):
    paths = argv or sorted(glob.glob("projects/*/pass-watch.md"))
    if not paths:
        print("대상 파일이 없다: projects/*/pass-watch.md")
        return 1

    problems = []
    for path in paths:
        if not os.path.isfile(path):
            problems.append("%s: 파일이 없다" % path)
            continue
        check(path, problems)

    for p in problems:
        print("FAIL " + p)
    print("pass-watch-check: 파일 %d개, 위반 %d건" % (len(paths), len(problems)))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
