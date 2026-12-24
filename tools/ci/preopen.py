#!/usr/bin/env python3
"""GitHub Actions 아침 준비 — 08:50 KST 옵션 스냅숏, 08:57 KST 봉 도착 프로브.

옛 Coin-bot 루틴 둘을 시각 그대로 CI 에서 돈다:
  - 23:50:00 UTC  fetch_opt.py  (Deribit DVOL 증분 + 체인 한 장)
  - 23:59:50 UTC  rollover_probe.py 1구간 (i 0..14)
  - 00:01:40 UTC  rollover_probe.py 2구간 (i 22..38), 15..21 은 옛 루틴처럼 비운다
  - rollover_summary.py → log/coin-bot/<NEXT>-rollover 커밋·푸시
  - 스냅숏이 들어갔으면 GITHUB_ENV 에 PREOPEN_STATE=1 (상태 자산을 다시 올리게)

GitHub cron 은 몇 분 늦게 뜨므로 워크플로는 23:35 UTC 에 시작해서 절대 시각까지
여기서 기다린다. 창 밖에 수동 dispatch 로 불리면 연결 점검만 하고 끝난다.
"""
from __future__ import annotations

import os
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PY = sys.executable
V8 = ROOT / "projects" / "coin" / "code" / "v8"
COIN_CODE = ROOT / "projects" / "coin" / "code"

ENV = dict(os.environ)
ENV["PYTHONUNBUFFERED"] = "1"
ENV["TZ"] = "Asia/Seoul"
# api.binance.com 은 미국 러너에서 451. www.binance.com 은 열려 있다(일일 파이프라인에서 확인).
ENV["ROLLOVER_BINANCE_BASE"] = "https://www.binance.com"

CHAIN_DIR = Path("/home/rakazo/coin-frontier-data/cache/raw/opt_chain")
DVOL = Path("/home/rakazo/coin-frontier-data/cache/raw/btc_dvol_daily.csv")
FAIL_LOG = ROOT / "log" / "coin-bot" / "opt-fetch-fail.log"


def run(label: str, args: list, cwd: Path = ROOT, timeout: int = 900,
        check: bool = True) -> int:
    print(f"\n=== [{label}] {' '.join(str(a) for a in args)}", flush=True)
    t0 = time.time()
    try:
        rc = subprocess.run([str(a) for a in args], cwd=str(cwd), env=ENV, timeout=timeout).returncode
    except subprocess.TimeoutExpired:
        rc = 124
    print(f"=== [{label}] exit {rc}  ({time.time() - t0:.0f}s)", flush=True)
    if check and rc != 0:
        raise SystemExit(f"[preopen] {label} 실패 (exit {rc})")
    return rc


def git(args: list, check: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run(["git", *args], cwd=str(ROOT), env=ENV, text=True, capture_output=True)
    if r.stdout.strip():
        print(r.stdout.strip()[-1500:], flush=True)
    if r.stderr.strip():
        print(r.stderr.strip()[-800:], flush=True)
    if check and r.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} 실패")
    return r


def wait_until(t: datetime, label: str = "") -> None:
    last = -1
    while True:
        d = (t - datetime.now(timezone.utc)).total_seconds()
        if d <= 0:
            break
        left = int(d)
        if left // 60 != last // 60:
            print(f"[preopen] {label} {t:%H:%M:%S} UTC 까지 {left}s", flush=True)
            last = left
        time.sleep(min(d, 5) if d < 30 else 30)


def http_code(url: str, timeout: int = 15) -> str:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "coin-bot-preopen/1"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return str(r.status)
    except Exception as e:  # noqa: BLE001
        return f"{type(e).__name__}: {e}"


def check_only() -> int:
    print("[preopen] 창 밖 → 연결 점검만 한다", flush=True)
    urls = [
        ("deribit", "https://www.deribit.com/api/v2/public/get_time"),
        ("binance www", ENV["ROLLOVER_BINANCE_BASE"] + "/api/v3/time"),
        ("coinbase", "https://api.exchange.coinbase.com/time"),
    ]
    bad = 0
    for name, u in urls:
        c = http_code(u)
        print(f"[preopen] {name}: {c}", flush=True)
        if not c.startswith("200"):
            bad += 1
    return 1 if bad else 0


def push_finance(paths: list, msg: str) -> None:
    git(["add", "--", *paths])
    st = git(["status", "--porcelain"]).stdout.strip()
    if not st:
        print("[preopen] 커밋할 변화 없음", flush=True)
        return
    git(["commit", "-q", "-m", msg])
    for attempt in range(4):
        r = git(["push", "-q", "origin", "main"], check=False)
        if r.returncode == 0:
            return
        print(f"[preopen] push 거절 {attempt + 1}회 → pull --rebase --autostash", flush=True)
        git(["-c", "rebase.autoStash=true", "pull", "--rebase", "-q", "origin", "main"], check=False)
    raise SystemExit("[preopen] finance-lab push 실패")


def snapshot(day: str) -> bool:
    """23:50:00 UTC 스냅숏. 성공하면 True."""
    t_snap = datetime.strptime(day + " 23:50:00", "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    wait_until(t_snap, "옵션 스냅숏")
    now = datetime.now(timezone.utc)
    if now > t_snap + timedelta(seconds=20):
        msg = f"{day} 23:50:00 UTC 표본 놓침: CI 시작이 {now:%H:%M:%S} UTC (20초 넘게 늦음)"
        print("[preopen] " + msg, flush=True)
        write_fail(msg)
        return False
    ok = True
    for attempt in (1, 2):
        rc = run(f"fetch_opt {attempt}", [PY, V8 / "fetch_opt.py"], cwd=V8, check=False)
        if rc == 0 and chain_ok(day):
            break
        ok = False
        if attempt == 1:
            print("[preopen] fetch_opt 실패 → 한 번 더", flush=True)
            time.sleep(2)
    else:
        write_fail(f"{day} 옵션 스냅숏 실패: fetch_opt 두 번 실패 또는 검증 미달")
        return False
    if ok:
        print(f"[preopen] 옵션 스냅숏 OK {day}", flush=True)
    return ok


def chain_ok(day: str) -> bool:
    p = CHAIN_DIR / f"{day}.csv"
    if not p.is_file():
        print(f"[preopen] 체인 파일 없음 {p}", flush=True)
        return False
    n = sum(1 for _ in p.open(encoding="utf-8")) - 1
    last_dvol = ""
    if DVOL.is_file():
        last_dvol = DVOL.read_text(encoding="utf-8").strip().splitlines()[-1].split(",")[0].strip()
    print(f"[preopen] 체인 {n}행, DVOL 끝 {last_dvol} (원하는 {day})", flush=True)
    return n > 800 and last_dvol == day


def write_fail(msg: str) -> None:
    FAIL_LOG.parent.mkdir(parents=True, exist_ok=True)
    with FAIL_LOG.open("a", encoding="utf-8") as f:
        f.write(f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC {msg}\n")
    print("[preopen] 실패 기록 → " + str(FAIL_LOG.relative_to(ROOT)), flush=True)


def main() -> int:
    now = datetime.now(timezone.utc)
    print(f"[preopen] 시작 {now:%Y-%m-%d %H:%M:%S} UTC", flush=True)
    if not (now.hour == 23 and now.minute >= 30):
        return check_only()

    day_dt = now.date()
    day = day_dt.isoformat()
    nxt = (day_dt + timedelta(days=1)).isoformat()
    out_rel = f"log/coin-bot/{nxt}-rollover"

    snap_ok = snapshot(day)
    if os.environ.get("GITHUB_ENV"):
        with open(os.environ["GITHUB_ENV"], "a", encoding="utf-8") as f:
            f.write("PREOPEN_STATE=1\n")

    t_p1 = datetime.strptime(day + " 23:59:50", "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    wait_until(t_p1, "프로브 1구간")
    if datetime.now(timezone.utc) > t_p1 + timedelta(seconds=50):
        msg = f"{nxt} 프로브 1구간 놓침(CI 지연)"
        print("[preopen] " + msg, flush=True)
        write_fail(msg)
    else:
        run("프로브 1구간", [PY, COIN_CODE / "rollover_probe.py",
                           "--start", f"{day}T23:59:50Z", "--end", f"{nxt}T00:01:00Z",
                           "--out", out_rel, "--step", "5", "--i0", "0"],
            timeout=300, check=False)

    t_p2 = datetime.strptime(nxt + " 00:01:40", "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    wait_until(t_p2, "프로브 2구간")
    if datetime.now(timezone.utc) > t_p2 + timedelta(seconds=50):
        msg = f"{nxt} 프로브 2구간 놓침(CI 지연)"
        print("[preopen] " + msg, flush=True)
        write_fail(msg)
    else:
        run("프로브 2구간", [PY, COIN_CODE / "rollover_probe.py",
                           "--start", f"{nxt}T00:01:40Z", "--end", f"{nxt}T00:03:00Z",
                           "--out", out_rel, "--step", "5", "--i0", "22"],
            timeout=300, check=False)

    if (ROOT / out_rel / "rollover_samples.csv").is_file():
        run("프로브 요약", [PY, COIN_CODE / "rollover_summary.py",
                           "--out", out_rel, "--day", day, "--next", nxt], timeout=120, check=False)

    title = f"coin-bot: 롤오버 프로브 {nxt} (CI)"
    delays = probe_delays(ROOT / out_rel / "rollover_samples.csv", nxt)
    if delays:
        title += " — " + ", ".join(f"{k} +{v:.1f}초" for k, v in delays.items())
    paths = [out_rel, "log/coin-bot/opt-fetch-fail.log"]
    push_finance(paths, title)
    print(f"[preopen] 끝 (스냅숏 {snap_ok})", flush=True)
    return 0


def probe_delays(csv_path: Path, nxt: str) -> dict:
    """새 봉 첫 관측 지연(초)을 원천별로. 커밋 제목에만 쓴다."""
    import csv as _csv
    import json as _json
    if not csv_path.is_file():
        return {}
    base = datetime.strptime(nxt, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()
    first = {}
    with csv_path.open(newline="", encoding="utf-8") as f:
        for r in _csv.DictReader(f):
            if r["bars"].startswith("ERR"):
                continue
            try:
                bars = _json.loads(r["bars"])
                if bars and bars[0][0][:10] == nxt and r["src"] not in first:
                    t = datetime.strptime(r["server_utc"], "%Y-%m-%dT%H:%M:%S.%fZ") \
                        .replace(tzinfo=timezone.utc).timestamp()
                    first[r["src"]] = t - base
            except Exception:  # noqa: BLE001
                pass
    return {k: first[k] for k in sorted(first)}


if __name__ == "__main__":
    sys.exit(main())
