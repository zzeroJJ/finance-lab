#!/usr/bin/env python3
"""하루 로그 한 줄 생성 — 손으로 로그를 쓰지 않는다.

    python3 tools/digest.py --bot finance-lab-manager            오늘(KST)
    python3 tools/digest.py --bot astro-bot --date 2026-11-12
    python3 tools/digest.py --bot finance-lab-manager --append    생성한 줄을 로그에 붙인다

왜: 2026-11-12 00:00 KST 이후 26시간 동안 finance-lab-manager 커밋 51건 중
19건이 기록만 남기는 커밋이었고, 그중 10건은 로그 한 줄 때문에 만든 커밋이었다.
로그 39줄 중 17줄은 앞선 로그 줄을 고치는 줄이었고, 30줄이 해시를, 38줄이 시각을
손으로 옮겨 적고 있었다. 해시와 시각은 git이 이미 갖고 있고, push 전 해시를 적으면
리베이스로 틀려진다(9032ec8, 46ba473이 그 정정 커밋이다).

그래서 로그는 커밋마다 손으로 쓰지 않고, 하루에 한 번 git에서 생성한다.
생성 시점에는 이미 push된 해시이므로 어긋나지 않는다.
"""
import argparse
import collections
import datetime
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KST = datetime.timezone(datetime.timedelta(hours=9))
DEC = re.compile(r"D-(\d{4})")


def sh(args):
    env = dict(os.environ, TZ="Asia/Seoul")
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, env=env)
    if p.returncode != 0:
        sys.exit(f"git 실패: {' '.join(args)}\n{p.stderr.strip()}")
    return p.stdout


def commits(bot, since, until):
    out = sh([
        "git", "log", f"--since={since}", f"--until={until}",
        "--date=format-local:%m-%d %H:%M",
        "--pretty=H:%h%x09%ad%x09%s", "--name-only",
    ])
    rows, cur = [], None
    for line in out.split("\n"):
        if line.startswith("H:"):
            h, t, s = line[2:].split("\t", 2)
            cur = {"hash": h, "time": t, "subject": s, "files": []}
            rows.append(cur)
        elif line.strip() and cur is not None:
            cur["files"].append(line.strip())
    prefix = bot + ":"
    return [r for r in rows if r["subject"].startswith(prefix)]


def digest(bot, day):
    start = datetime.datetime.combine(day, datetime.time(0), KST)
    end = start + datetime.timedelta(days=1)
    rows = commits(bot, start.isoformat(), end.isoformat())
    if not rows:
        return None

    decisions, files = [], collections.Counter()
    for r in rows:
        for d in DEC.findall(r["subject"]):
            name = f"D-{d}"
            if name not in decisions:
                decisions.append(name)
        for f in r["files"]:
            parts = f.split("/")
            key = "/".join(parts[:2]) + "/" if len(parts) > 2 else f
            files[key] += 1

    first, last = rows[-1], rows[0]
    span = (f"{first['time']}~{last['time']}" if first["time"] != last["time"]
            else last["time"])
    dec = ("결정 " + "·".join(decisions) + ", ") if decisions else ""
    top = ", ".join(f"{k} {v}" for k, v in files.most_common(3))
    return (f"- {day.isoformat()} {bot} 커밋 {len(rows)}건 {span} — {dec}"
            f"주요 경로 {top}. 마지막 `{last['hash']}`.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bot", required=True)
    ap.add_argument("--date", default=None, help="YYYY-MM-DD (기본 오늘 KST)")
    ap.add_argument("--append", action="store_true", help="로그 파일 끝에 붙인다")
    a = ap.parse_args()

    day = (datetime.datetime.strptime(a.date, "%Y-%m-%d").date() if a.date
           else datetime.datetime.now(KST).date())
    line = digest(a.bot, day)
    if line is None:
        print(f"{day} {a.bot} 커밋 없음")
        return

    print(line)
    if a.append:
        path = os.path.join(ROOT, "log", a.bot, f"{day.strftime('%Y-%m')}.md")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        exists = os.path.exists(path)
        with open(path, "a") as fh:
            if not exists:
                fh.write(f"# log/{a.bot}/{day.strftime('%Y-%m')}.md\n\n")
            fh.write(line + "\n")
        print(f"-> {path} 에 붙였다", file=sys.stderr)


if __name__ == "__main__":
    main()
