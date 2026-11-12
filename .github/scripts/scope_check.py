#!/usr/bin/env python3
"""AGENTS.md §6(쓰기 권한)·§8(커밋 머리말)·§4(기록 규칙)을 커밋 단위로 사후 점검한다.

push를 막는 장치가 아니라 경보 장치다. 위반이 있으면 종료 코드 1로 끝나
GitHub Actions에서 빨간 X가 뜬다. 되돌리는 일은 작성자가 `git revert`로 한다.

Python 3 표준 라이브러리만 쓴다.

사용:
    python3 .github/scripts/scope_check.py --range <base>..<head>
    python3 .github/scripts/scope_check.py --single <commit>      # 부모와 비교해 한 커밋만
    python3 .github/scripts/scope_check.py --range <base>..<head> --owners .github/scope-owners
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys

DEFAULT_OWNERS = ".github/scope-owners"
APPROVED = "[approved]"
HEADER = re.compile(r"^(?P<role>[A-Za-z0-9][A-Za-z0-9._-]*):")

# 커밋 머리말 → 역할. 표에 없는 이름은 `<봇>-bot` 형태만 그 이름대로 인정한다.
# D-0033(2026-11-13): 주체 이름은 봇 폴더 이름 하나다(astro-bot, coin-bot, quant-bot,
# recession-bot). 짧은 이름 astro·coin·quant·recession은 2026-11-12까지의 과거 커밋
# 호환용으로만 남긴다. 새 커밋은 짧은 이름을 쓰지 않는다.
ROLE_ALIASES = {
    "astro": "astro-bot",
    "coin": "coin-bot",
    "quant": "quant-bot",
    "recession": "recession-bot",
    "rakazo": "rakazo",
    "system-manager": "system-manager",
    "finance-lab-manager": "finance-lab-manager",
    "yjk": "yjk",
}

EXPERIMENT = re.compile(
    r"^projects/([^/]+)/experiments/([^/]+)/(prereg\.md|results\.md|result\.json)$"
)
RESULT_FILES = ("results.md", "result.json")
DYNAMIC_PREFIXES = ("exchange/requests/", "exchange/replies/", "log/")

# 사후 승인 목록(D-0025). 규칙 6을 어긴 과거 커밋 중 YJK가 나중에 확인한 건은
# 위반으로 세지 않고 NOTE로만 출력한다. 전체 해시와 이유를 적는다.
POST_APPROVED = {
    "620c02aedd6cae4c06e90dcd68cb00a8fc7434ba":
        "D-0021 pass-watch 서식 통일, YJK 사후 확인 2026-11-12 21:43 KST (D-0025)",
}
NOTES = []


class GitError(SystemExit):
    pass


def git(*args: str) -> str:
    proc = subprocess.run(
        ("git",) + args,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if proc.returncode != 0:
        raise GitError("git " + " ".join(args) + " 실패: " + proc.stderr.strip())
    return proc.stdout


def git_ok(*args: str) -> bool:
    proc = subprocess.run(
        ("git",) + args,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    return proc.returncode == 0


def load_owners(path: str):
    rules = []
    with open(path, encoding="utf-8") as handle:
        for raw in handle:
            line = raw.split("#", 1)[0].strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) < 2:
                raise SystemExit(path + ": 형식 오류(패턴 뒤에 역할이 없다): " + line)
            pattern = parts[0]
            if not pattern.endswith("/") and "/" in pattern:
                pass  # 파일 경로
            rules.append((pattern, tuple(parts[1:])))
    return rules


def owner_roles(path: str, rules):
    """지도의 아래 줄이 위 줄보다 우선한다."""
    for pattern, roles in reversed(rules):
        if pattern.endswith("/"):
            if path.startswith(pattern):
                return roles
        elif path == pattern:
            return roles
    return None


def dynamic_roles(path: str):
    """exchange/requests/<보낸이>/, exchange/replies/<답하는이>/, log/<주체>/ 는 폴더 이름이 주체다."""
    for prefix in DYNAMIC_PREFIXES:
        if path.startswith(prefix):
            rest = path[len(prefix):]
            if "/" not in rest:
                return None
            return (rest.split("/", 1)[0],)
    return None


def parse_role(summary: str):
    match = HEADER.match(summary.strip())
    if not match:
        return None
    raw = match.group("role").lower()
    if raw in ROLE_ALIASES:
        return ROLE_ALIASES[raw]
    if raw.endswith("-bot"):
        return raw
    return None


def commits_in_range(spec: str):
    base, sep, head = spec.partition("..")
    if not sep or not head:
        raise SystemExit("--range 형식은 <base>..<head> 이다: " + spec)
    return git("rev-list", "--reverse", base + ".." + head).split()


def parent_of(commit: str):
    row = git("rev-list", "--parents", "-n", "1", commit).split()
    return row[1] if len(row) > 1 else None


def changed_files(commit: str):
    parent = parent_of(commit)
    if parent is None:
        out = git(
            "diff-tree", "--no-commit-id", "--name-status", "-r", "-M", "--root", commit
        )
    else:
        out = git("diff", "--name-status", "-M", parent, commit)
    rows = []
    for line in out.splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        status = parts[0][0]
        if status in ("R", "C"):
            rows.append((status, parts[2], parts[1]))
        else:
            rows.append((status, parts[1], None))
    return parent, rows


def blob(commit: str, path: str):
    proc = subprocess.run(
        ("git", "show", commit + ":" + path),
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    return proc.stdout if proc.returncode == 0 else None


def append_only(old: str, new: str) -> bool:
    old_lines = old.splitlines()
    return new.splitlines()[: len(old_lines)] == old_lines


def is_append_only_path(path: str) -> bool:
    if path.startswith("log/"):
        return True
    if not path.startswith("projects/"):
        return False
    return path.endswith("/ledger.md") or path.endswith("/engine-changes.md")


def has_result(commit: str, project: str, expid: str) -> bool:
    folder = "projects/%s/experiments/%s/" % (project, expid)
    for name in RESULT_FILES:
        if git_ok("cat-file", "-e", commit + ":" + folder + name):
            return True
    return False


def check_commit(commit: str, rules, failures):
    summary = git("log", "-1", "--format=%s", commit).strip()
    message = git("log", "-1", "--format=%B", commit)
    role = parse_role(summary)

    if role is None:
        failures.append((commit, "?", "(머리말)", "0", "머리말이 없거나 표에 없는 주체: " + summary))
        return 0

    parent, rows = changed_files(commit)
    checked = 0

    # 규칙 6: `yjk:` 커밋이 projects/를 건드리면 [approved]가 있어야 한다(AGENTS §6, D-0025)
    if role == "yjk" and APPROVED not in message:
        project_paths = [
            p for _, path, old in rows for p in (path, old) if p and p.startswith("projects/")
        ]
        if project_paths:
            full = git("rev-parse", commit).strip()
            if full in POST_APPROVED:
                NOTES.append("NOTE %s 규칙 6 사후 승인: %s" % (full[:8], POST_APPROVED[full]))
            else:
                failures.append(
                    (commit, role, project_paths[0], "6", "projects/를 고치는 yjk: 커밋에 [approved] 없음")
                )

    for status, path, old_path in rows:
        checked += 1
        touched = [path] + ([old_path] if old_path else [])

        # 규칙 0: .github/ 는 [approved] 필요
        github_paths = [p for p in touched if p.startswith(".github/")]
        if github_paths:
            if APPROVED not in message:
                failures.append((commit, role, github_paths[0], "0", ".github/ 수정에 [approved] 없음"))
            continue

        roles = dynamic_roles(path) or owner_roles(path, rules)

        # 규칙 1: 범위
        if roles is None:
            failures.append((commit, role, path, "1", "scope-owners에 없는 경로"))
        elif role != "yjk" and role not in roles:
            failures.append(
                (commit, role, path, "1", "담당이 아님(담당: " + ", ".join(roles) + ")")
            )

        # 규칙 2: 요청 파일은 추가만
        # 예외: YJK가 승인한 정리(`yjk:` 머리말 + `[approved]`)는 이동·수정을 허용한다(D-0015).
        if (
            path.startswith("exchange/requests/")
            and status in ("M", "D", "R", "T")
            and not (role == "yjk" and APPROVED in message)
        ):
            failures.append((commit, role, path, "2", "요청 파일 수정·이동·삭제 금지"))

        # 규칙 3: append-only
        if is_append_only_path(path) and status in ("M", "D"):
            if status == "D":
                failures.append((commit, role, path, "3", "append-only 파일 삭제"))
            else:
                old = blob(parent, path) if parent else ""
                new = blob(commit, path)
                if old is None or new is None or not append_only(old, new):
                    failures.append((commit, role, path, "3", "기존 줄이 바뀌었다(끝에 추가만 허용)"))

        match = EXPERIMENT.match(path)
        if not match:
            continue
        project, expid, name = match.group(1), match.group(2), match.group(3)
        folder = "projects/%s/experiments/%s/" % (project, expid)

        # 규칙 4: 사전등록이 결과보다 먼저
        if status == "A" and name in RESULT_FILES:
            if parent is None or not git_ok("cat-file", "-e", parent + ":" + folder + "prereg.md"):
                failures.append(
                    (commit, role, path, "4", "부모 커밋에 prereg.md가 없다(사전등록이 먼저여야 한다)")
                )

        # 규칙 5: 결과가 있는 실험의 prereg.md 수정은 WATCH 상한
        if status == "M" and name == "prereg.md":
            if parent and has_result(parent, project, expid):
                failures.append(
                    (commit, role, path, "5", "결과가 이미 있는 실험의 prereg.md 수정 → WATCH 상한 대상")
                )

    return checked


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="AGENTS.md 쓰기 권한·기록 규칙 사후 점검")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--range", help="<base>..<head>")
    group.add_argument("--single", help="한 커밋만(부모와 비교)")
    parser.add_argument("--owners", default=DEFAULT_OWNERS)
    args = parser.parse_args(argv)

    rules = load_owners(args.owners)

    if args.range:
        commits = commits_in_range(args.range)
    else:
        commits = [args.single]

    failures = []
    checked = 0
    for commit in commits:
        checked += check_commit(commit, rules, failures)

    for note in NOTES:
        print(note)

    for commit, role, path, rule, reason in failures:
        print(
            "FAIL %s [%s] %s — 규칙 %s: %s"
            % (commit[:8], role, path, rule, reason)
        )

    print("scope-check: 커밋 %d건, 경로 %d건 점검, 위반 %d건" % (len(commits), checked, len(failures)))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
