#!/usr/bin/env python3
"""GitHub Actions 일일 보드 파이프라인 (에이전트 없이).

Finance-lab-Manager 의 09:10 보드 취합·배포 루틴과 Coin-bot 의 08:50·08:57·09:05 루틴을
스크립트로 굳혀 한 번에 돌린다. 시각 정시성은 요구하지 않는다 — 데이터가 다 들어온 뒤
한 번 돌면 된다.

순서
  1. data/fetch/refresh_daily.py              공유 원자료 갱신 (manifest 포함)
  3. v8/fetch_vision.py                       바이낸스 선물 일봉·펀딩 (data.binance.vision)
  4. v8/fetch.py --only spot                  현물·Coinbase·난이도·DTB3
  5. trim_open_candle → check_raw_integrity → sleeve --series → run --no-fetch
  6. sleeve_r3_extend → reanchor_r0131 → export_board
  7. engine_sync --check
  8. 월 1일이면 quant board_weights.py --equity, coin RV002 rv002_score.py
  9. finance-lab 커밋·푸시
 10. 보드 저장소로 복사 + 계약 검사 + 커밋·푸시 (tools/ci/publish_board.py)

실패하면 0 아닌 코드로 끝난다. 로그는 표준출력으로 남는다.
"""
from __future__ import annotations

import csv
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PY = sys.executable
COIN_CODE = ROOT / "projects" / "coin" / "code"
V8 = COIN_CODE / "v8"
BOARD = Path("/home/rakazo/finance-lab-board")
KST = timezone(timedelta(hours=9))

ENV = dict(os.environ)
ENV["COIN_SAPI"] = "https://data-api.binance.vision"   # 미국 IP 에서 api.binance.com 은 451
ENV["COIN_FAPI"] = "https://www.binance.com"           # fapi.binance.com 도 451, www.binance.com/fapi 는 열림
ENV["PYTHONUNBUFFERED"] = "1"
ENV["TZ"] = "Asia/Seoul"


def run(label: str, args: list, cwd: Path = ROOT, timeout: int = 2400,
        check: bool = True) -> int:
    print(f"\n=== [{label}] {' '.join(str(a) for a in args)}", flush=True)
    t0 = time.time()
    try:
        r = subprocess.run([str(a) for a in args], cwd=str(cwd), env=ENV, timeout=timeout)
        rc = r.returncode
    except subprocess.TimeoutExpired:
        print(f"[{label}] TIMEOUT {timeout}s", flush=True)
        rc = 124
    print(f"=== [{label}] exit {rc}  ({time.time() - t0:.0f}s)", flush=True)
    if check and rc != 0:
        raise SystemExit(f"[{label}] 실패 (exit {rc}) — 다음 단계로 가지 않는다")
    return rc


def out(label: str, args: list, cwd: Path = ROOT, timeout: int = 600) -> tuple[int, str]:
    """출력을 읽어야 하는 명령."""
    print(f"\n=== [{label}] {' '.join(str(a) for a in args)}", flush=True)
    r = subprocess.run([str(a) for a in args], cwd=str(cwd), env=ENV, timeout=timeout,
                       capture_output=True, text=True)
    txt = (r.stdout or "") + (r.stderr or "")
    print(txt[-6000:], flush=True)
    print(f"=== [{label}] exit {r.returncode}", flush=True)
    return r.returncode, txt


def git(args: list, cwd: Path = ROOT, check: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run(["git", *args], cwd=str(cwd), env=ENV, text=True, capture_output=True)
    if r.stdout.strip():
        print(r.stdout.strip()[-2000:], flush=True)
    if r.stderr.strip():
        print(r.stderr.strip()[-1000:], flush=True)
    if check and r.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} 실패\n{r.stdout}\n{r.stderr}")
    return r


def board_summary() -> tuple[str, str]:
    """(코인 결정일, 퀀트 결정일) — 커밋 메시지에 쓴다."""
    def dec(p: Path) -> str:
        try:
            with open(p, newline="", encoding="utf-8") as f:
                return next(csv.DictReader(f))["decision_date"]
        except Exception:
            return "?"
    return dec(ROOT / "projects/coin/knowledge/board/weights_latest.csv"), \
           dec(ROOT / "projects/quant/knowledge/board/weights_latest.csv")


def main() -> int:
    t0 = time.time()
    now_kst = datetime.now(KST)
    monthly = now_kst.day == 1
    print(f"[daily] 시작 {now_kst:%Y-%m-%d %H:%M} KST  monthly={monthly}")

    # 1. 공유 원자료
    run("원자료 갱신", [PY, ROOT / "data/fetch/refresh_daily.py"], check=False)

    # 2. 옵션 스냅숏은 여기서 돌리지 않는다. 그 계열은 매일 23:50 UTC 정시 표본이라
    #    시각이 다른 CI 실행이 끼어들면 표본 규약이 깨진다(2026-12-24 확인).

    # 3. 바이낸스 (선물 일봉·펀딩 + 현물·Coinbase·난이도·DTB3) — 봇 09:05 루틴과 같은 fetch.py 한 번.
    #    00:05 UTC 에 돌면 00:00 UTC 에 닫힌 전날 봉까지 받는다. www.binance.com 이 열려 있어
    #    data.binance.vision(일별 파일이 11:00 UTC 에 나옴)을 기다리지 않는다.
    rc = run("fetch", [PY, V8 / "fetch.py"], cwd=V8, timeout=1800, check=False)
    if rc != 0:
        print("[daily] fetch 실패 → 한 번 더 시도", flush=True)
        rc = run("fetch 재시도", [PY, V8 / "fetch.py"], cwd=V8, timeout=1800, check=False)
    yday = (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y-%m-%d")
    yday_ms = str(int((datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
                       - timedelta(days=1)).timestamp() * 1000))
    crit = {
        "spot BTC": (V8 / "cache/raw/spot_btcusdt_binance_1d.csv", yday),
        "spot ETH": (V8 / "cache/raw/spot_ethusdt_binance_1d.csv", yday),
        "funding BTCUSDT": (V8 / "cache/raw/um/fr/BTCUSDT.csv", yday_ms),
    }
    missing = []
    for name, (path, want) in crit.items():
        last = None
        if path.is_file():
            for ln in reversed(path.read_text(errors="ignore").splitlines()[-5:]):
                c = ln.split(",")[0].strip()
                if c:
                    last = c
                    break
        ok = last is not None and last >= want
        print(f"[daily] 결정용 {name}: 끝 {last} (원하는 최소 {want}) {'OK' if ok else 'MISSING'}", flush=True)
        if not ok:
            missing.append(name)
    if missing:
        raise SystemExit(f"[daily] 결정용 계열이 어제까지 안 옴: {missing} — 보드 갱신 중단")

    # 5. 정리·검사·엔진
    run("trim", [PY, COIN_CODE / "trim_open_candle.py", "--raw", "cache/raw"], cwd=V8)
    rc, txt = out("무결성", [PY, COIN_CODE / "check_raw_integrity.py", "--raw", "cache/raw"], cwd=V8)
    if rc == 1:
        run("무결성 복구", [PY, COIN_CODE / "check_raw_integrity.py", "--raw", "cache/raw",
                          "--fix", "--backup", "/tmp/raw-integrity-backup"], cwd=V8)
        run("trim 재실행", [PY, COIN_CODE / "trim_open_candle.py", "--raw", "cache/raw"], cwd=V8)
    elif rc == 2:
        raise SystemExit("무결성 검사 경로 오류(2) — 멈춘다")

    run("sleeve --series", [PY, V8 / "sleeve.py", "--series"], cwd=V8, timeout=1200)
    run("run --no-fetch", [PY, V8 / "run.py", "--no-fetch"], cwd=V8, timeout=1200)
    run("sleeve_r3_extend", [PY, COIN_CODE / "sleeve_r3_extend.py"], timeout=900, check=False)
    run("reanchor_r0131", [PY, COIN_CODE / "reanchor_r0131.py"], timeout=300, check=False)
    run("export_board", [PY, COIN_CODE / "export_board.py",
                         "--results", "/home/rakazo/coin-frontier-data/results",
                         "--raw", "/home/rakazo/coin-frontier-data/cache/raw",
                         "--cash-alt", "/home/rakazo/shared/finance-lab-data/raw/dtb3_fred.csv"],
        timeout=600)
    run("engine_sync", [PY, V8 / "engine_sync.py", "--check"], check=False)

    # 6. 월간 (매월 1일 KST)
    if monthly:
        run("quant board_weights", [PY, ROOT / "projects/quant/code/board_weights.py", "--equity"],
            timeout=1800, check=False)
        run("RV002", [PY, ROOT / "projects/coin/experiments/RV002/rv002_score.py"],
            timeout=600, check=False)

    # 7. finance-lab 커밋
    paths = ["projects/coin/knowledge/board", "data/manifest.yaml",
             "projects/coin/code/sleeve/r3_ret.csv"]
    if monthly:
        paths += ["projects/quant/knowledge/board", "projects/coin/experiments/RV002"]
    git(["add", "--", *paths])
    st = git(["status", "--porcelain"]).stdout.strip()
    if st:
        cd, qd = board_summary()
        msg = (f"daily-ci: 보드 일일 갱신 (코인 결정일 {cd}, 퀀트 결정일 {qd}, "
               f"원자료 manifest) — GitHub Actions")
        git(["commit", "-q", "-m", msg])
        pushed = False
        for attempt in range(4):
            r = git(["push", "-q", "origin", "main"], check=False)
            if r.returncode == 0:
                pushed = True
                break
            print(f"[daily] push 거절 {attempt + 1}회 → pull --rebase --autostash", flush=True)
            rb = git(["-c", "rebase.autoStash=true", "pull", "--rebase", "-q",
                      "origin", "main"], check=False)
            if rb.returncode != 0:
                print(f"[daily] pull --rebase 실패: {(rb.stderr or '')[-300:]}", flush=True)
        if not pushed:
            raise SystemExit("[daily] finance-lab push 실패 — 커밋을 밀지 못했다")
    else:
        print("[daily] finance-lab: 커밋할 변화 없음")

    # 8. 보드 발행
    if BOARD.is_dir() and (BOARD / ".git").exists():
        rc = run("publish_board stage", [PY, ROOT / "tools/ci/publish_board.py",
                                         "--board", BOARD, "--stage-only"], check=False)
        if rc != 0:
            raise SystemExit("보드 stage 실패")
        crc, ctxt = out("계약 검사", [PY, ROOT / "tools/check_board_contract.py"], timeout=600)
        m = re.search(r"요약: FAIL (\d+), NOTE (\d+)", ctxt)
        fails = int(m.group(1)) if m else 99
        print(f"[daily] 계약 검사 FAIL {fails}", flush=True)
        if fails == 0 and crc == 0:
            have_token = bool(os.environ.get("BOARD_TOKEN"))
            args = [PY, ROOT / "tools/ci/publish_board.py", "--board", BOARD, "--commit-only"]
            if not have_token:
                args.append("--no-push")
                print("[daily] BOARD_TOKEN 없음 → 보드 커밋만 하고 푸시 안 함", flush=True)
            run("publish_board commit", args)
        else:
            print("[daily] 계약 검사 FAIL → 보드 저장소를 되돌리고 발행하지 않는다", flush=True)
            git(["checkout", "--", "."], cwd=BOARD, check=False)
            git(["clean", "-fdq"], cwd=BOARD, check=False)
            return 1
    else:
        print("[daily] 보드 저장소 클론이 없다. 보드 발행을 건너뛴다")

    print(f"[daily] 끝 ({time.time() - t0:.0f}s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
