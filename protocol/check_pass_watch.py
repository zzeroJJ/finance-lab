#!/usr/bin/env python3
"""`projects/*/pass-watch.md`가 protocol/pass-watch-template.md 양식을 따르는지 점검한다.

AGENTS.md §7(프로젝트 폴더 양식)의 실행 점검기다. 문서를 읽기만 하고 고치지 않는다.

사용:
    python3 protocol/check_pass_watch.py
    python3 protocol/check_pass_watch.py projects/coin/pass-watch.md
    python3 protocol/check_pass_watch.py --diff <base>..<head>

파일 점검은 구조(머리·목차·절·표 열)와 내용 정합(등급 용어, 합계·요약 숫자, 근거 링크 형식,
id 중복, 날짜)을 본다. `--diff`는 커밋마다 직전 커밋과 비교해 `projects/*/pass-watch.md`의
등급·요지 변경과 행 삭제를 보고하고(`REPORT`), 연구 봇 머리말(`astro-bot:`·`coin-bot:`·
`quant-bot:`·`recession-bot:`, 과거 `rakazo:`·`astro:`·`coin:`·`quant:`·`recession:`)이
아닌 커밋에서 나오면 위반(`FAIL`)으로 센다(AGENTS §6, D-0025, D-0033).
등급 값이 맞는지 원 기록과 대조하는 일은 못 한다. 그건 사람이나 감사가 한다.

종료 코드는 위반이 있으면 1, 없으면 0이다. Python 3 표준 라이브러리만 쓴다.
"""

from __future__ import annotations

import datetime
import glob
import os
import re
import subprocess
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
CANDIDATE_SECTIONS = ("## 1. 현재 후보", "## 3. 기록용 후보")
NO_TABLE_SECTIONS = ("## 4. 판단이 갈린 항목", "## 5. 범위 밖")

# 등급 칸은 이 용어로 시작해야 한다(grading.md 용어 + 프로젝트 내부 라벨). 앞에 `구엔진 `이 붙을 수 있다.
GRADE_OK = re.compile(r"^(구엔진 )?(PASS-cand|PASS|WATCH|FAIL|미확정|무효|관찰)(?![A-Za-z])")
PASS_ROW = re.compile(r"^(구엔진 )?PASS(?!-)(?![A-Za-z])")
PASS_MARK = ("이관(재검증 전)", "OOS")
DEMOTED = re.compile(r"철회|강등|무효|FAIL")
# 합계·요약의 `PASS 2`·`WATCH(강) 35`·`WATCH 15` 같은 낱말과 행 수를 맞춰 본다.
CAT_TOKEN = re.compile(r"(?:구엔진 )?(PASS|WATCH\(강\)|WATCH) (\d+)(?![\d건절])")
CAT_ROW = re.compile(r"^(?:구엔진 )?(PASS|WATCH\(강\)|WATCH)(?:-selected)? · ")  # coin의 WATCH-selected는 WATCH로 센다
PINNED = re.compile(r"^https://github\.com/zzeroJJ/(ai-memory|0001_quant)/(blob|tree)/[0-9a-f]{40}/")
UNPINNED_OK = ("https://github.com/zzeroJJ/0001_quant",)  # 코드 저장소 루트 링크 하나만 예외
LINK = re.compile(r"\]\(([^)\s]+)\)")
RESEARCH_HEADERS = (
    "rakazo",
    "astro-bot",
    "coin-bot",
    "quant-bot",
    "recession-bot",
    # 2026-11-12까지의 과거 커밋 호환(D-0033)
    "astro",
    "coin",
    "quant",
    "recession",
)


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
        for got, want in zip(quotes, BLOCK_KEYS):
            if got.startswith(want) and not got[len(want):].strip():
                problems.append("%s: '%s' 칸이 비었다(없으면 '없음'과 이유를 쓴다)" % (path, want))
        stamp = quotes[3].split()[-1]
        if not DATE.match(stamp):
            problems.append("%s: 갱신 날짜가 YYYY-MM-DD가 아니다: %s" % (path, stamp))
        else:
            try:
                day = datetime.date.fromisoformat(stamp)
                # CI는 UTC라 KST보다 하루 늦을 수 있어 내일까지는 허용한다
                if day > datetime.date.today() + datetime.timedelta(days=1):
                    problems.append("%s: 갱신 날짜가 미래다: %s" % (path, stamp))
            except ValueError:
                problems.append("%s: 갱신 날짜가 달력에 없다: %s" % (path, stamp))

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

    check_content(path, lines, quotes, sections, problems)


def category_counts(rows):
    out = {}
    for r in rows:
        m = CAT_ROW.match(r[1]) if len(r) > 1 else None
        if m:
            out[m.group(1)] = out.get(m.group(1), 0) + 1
    return out


def check_content(path, lines, quotes, sections, problems):
    """구조가 맞은 파일의 내용 정합. 표 행을 읽어 등급·합계·요약·링크·id를 확인한다."""
    by_section = {head: table_rows(block) for head, block in sections if head != "## 목차"}
    all_ids = []
    base_dir = os.path.dirname(path)

    for head, rows in by_section.items():
        if rows and head in NO_TABLE_SECTIONS:
            problems.append("%s: '%s'에 표 행이 있다. 후보 표는 §1–§3에만 둔다(%s 등)" % (path, head, rows[0][0]))
        for r in rows:
            if len(r) != 4 or not all(r):
                continue  # 위에서 이미 보고했다
            rid, grade, _summary, evidence = r
            all_ids.append(rid)
            if not GRADE_OK.match(grade):
                problems.append("%s: '%s' 등급 용어가 허용 목록에 없다: %s = '%s'" % (path, head, rid, grade))
            if PASS_ROW.match(grade) and not any(m in grade + " " + _summary for m in PASS_MARK):
                problems.append("%s: PASS 행에 '이관(재검증 전)'이나 'OOS' 표기가 없다: %s" % (path, rid))
            if head == "## 2. 철회와 강등" and not DEMOTED.search(grade):
                problems.append("%s: §2 등급에 철회·강등·무효·FAIL 표시가 없다: %s = '%s'" % (path, rid, grade))
            check_links(path, base_dir, rid, evidence, problems)

    dup = sorted({i for i in all_ids if all_ids.count(i) > 1})
    if dup:
        problems.append("%s: 같은 id가 여러 절에 나온다: %s" % (path, ", ".join(dup)))

    for head, block in sections:
        if head not in SUBTOTAL_REQUIRED:
            continue
        rows = by_section.get(head, [])
        for line in block:
            if not SUBTOTAL.match(line):
                continue
            m = re.match(r"^합계 (\d+)", line)
            if not m:
                problems.append("%s: '%s' 합계 줄이 '합계 <숫자>'로 시작하지 않는다" % (path, head))
                break
            if int(m.group(1)) != len(rows):
                problems.append(
                    "%s: '%s' 합계 %s이 표 행 수 %d와 다르다" % (path, head, m.group(1), len(rows))
                )
            have = category_counts(rows)
            for cat, n in CAT_TOKEN.findall(line):
                if have.get(cat, 0) != int(n):
                    problems.append(
                        "%s: '%s' 합계 줄의 %s %s이 표의 %d행과 다르다" % (path, head, cat, n, have.get(cat, 0))
                    )
            break

    if len(quotes) == 4 and quotes[0].startswith("> 요약:"):
        summary = quotes[0]
        n1 = len(by_section.get("## 1. 현재 후보", []))
        n2 = len(by_section.get("## 2. 철회와 강등", []))
        n3 = len(by_section.get("## 3. 기록용 후보", []))
        m = re.match(r"> 요약: 후보 (\d+)건", summary)
        if m:
            if int(m.group(1)) not in (n1 + n3, n1 + n2 + n3):
                problems.append(
                    "%s: 요약 '후보 %s건'이 표와 다르다(§1+§3=%d, §1+§2+§3=%d)" % (path, m.group(1), n1 + n3, n1 + n2 + n3)
                )
        elif summary.startswith("> 요약: 후보 없음"):
            if n1 + n2 + n3:
                problems.append("%s: 요약은 '후보 없음'인데 표 행이 %d개 있다" % (path, n1 + n2 + n3))
        else:
            problems.append("%s: 요약이 '후보 N건' 또는 '후보 없음'으로 시작하지 않는다" % path)
        have = category_counts(by_section.get("## 1. 현재 후보", []) + by_section.get("## 3. 기록용 후보", []))
        tally = {}
        for cat, n in CAT_TOKEN.findall(summary):
            tally[cat] = tally.get(cat, 0) + int(n)
        for cat, n in tally.items():
            if have.get(cat, 0) != n:
                problems.append("%s: 요약의 %s 합 %d이 §1+§3 표의 %d행과 다르다" % (path, cat, n, have.get(cat, 0)))


def check_links(path, base_dir, rid, evidence, problems):
    urls = LINK.findall(evidence)
    if not urls:
        problems.append("%s: 근거 칸에 링크가 없다: %s" % (path, rid))
        return
    pinned = 0
    for url in urls:
        if PINNED.match(url):
            pinned += 1
        elif url in UNPINNED_OK:
            continue
        elif re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:|^//", url):
            problems.append("%s: 근거 링크가 고정 커밋 형식이 아니다: %s → %s" % (path, rid, url))
        else:
            target = os.path.normpath(os.path.join(base_dir, url.split("#", 1)[0]))
            if os.path.exists(target):
                pinned += 1
            else:
                problems.append("%s: 근거 상대 링크가 가리키는 파일이 없다: %s → %s" % (path, rid, url))
    if pinned == 0:
        problems.append("%s: 근거에 고정 커밋 링크나 저장소 안 파일 링크가 없다: %s" % (path, rid))


# ---- 커밋 사이 변경 점검 (--diff) ----

def git(*args):
    proc = subprocess.run(("git",) + args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise SystemExit("git " + " ".join(args) + " 실패: " + proc.stderr.strip())
    return proc.stdout


def git_show(commit, path):
    proc = subprocess.run(
        ("git", "show", commit + ":" + path), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True
    )
    return proc.stdout if proc.returncode == 0 else None


def rows_by_id(text):
    """모든 표 행을 id → (등급, 요지)로. 새·옛 서식 모두 id|등급|요지|… 순서라 같은 방식으로 읽는다."""
    out = {}
    for r in table_rows((text or "").splitlines()):
        if len(r) >= 3:
            out[r[0]] = (r[1], r[2])
    return out


def commit_role(subject):
    m = re.match(r"^([A-Za-z0-9][A-Za-z0-9._-]*):", subject.strip())
    return m.group(1).lower() if m else "?"


def content_changes(old_text, new_text):
    old, new = rows_by_id(old_text), rows_by_id(new_text)
    out = []
    for rid, (grade, summary) in old.items():
        if rid not in new:
            out.append((rid, "행 삭제"))
            continue
        if new[rid][0] != grade:
            out.append((rid, "등급 변경 '%s' → '%s'" % (grade, new[rid][0])))
        if new[rid][1] != summary:
            out.append((rid, "요지 변경"))
    return out


def diff_main(rng):
    commits = git("rev-list", "--reverse", rng).split()
    files = changes = 0
    failures = []
    for commit in commits:
        parents = git("rev-list", "--parents", "-n", "1", commit).split()[1:]
        if not parents:
            continue
        parent = parents[0]
        subject = git("log", "-1", "--format=%s", commit).strip()
        role = commit_role(subject)
        for path in git("diff", "--name-only", parent, commit).split("\n"):
            if not re.match(r"^projects/[^/]+/pass-watch\.md$", path):
                continue
            old = git_show(parent, path)
            if old is None:
                continue  # 새 파일은 비교할 옛 행이 없다
            files += 1
            for rid, what in content_changes(old, git_show(commit, path)):
                changes += 1
                print("REPORT %s [%s] %s %s: %s" % (commit[:8], role, path, rid, what))
                if role not in RESEARCH_HEADERS:
                    failures.append(
                        "FAIL %s [%s] %s %s: %s — 등급·요지 변경과 행 삭제는 연구 봇 머리말 커밋만 한다"
                        % (commit[:8], role, path, rid, what)
                    )
    for line in failures:
        print(line)
    print("pass-watch-diff: 커밋 %d건, 변경 파일 %d개, 내용 변경 %d건, 위반 %d건" % (len(commits), files, changes, len(failures)))
    return 1 if failures else 0


def main(argv):
    if argv[:1] == ["--diff"]:
        if len(argv) != 2:
            print("사용: check_pass_watch.py --diff <base>..<head>")
            return 1
        return diff_main(argv[1])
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
