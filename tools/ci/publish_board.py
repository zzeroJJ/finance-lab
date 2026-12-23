#!/usr/bin/env python3
"""finance-lab 보드 파일을 공개 보드 저장소(finance-lab-board)로 옮기고 asof.json 을 새로 쓴다.

Finance-lab-Manager 루틴(09:10 보드 취합·배포)이 하던 기계적 부분을 GitHub Actions 에서
같은 규칙으로 돌리기 위한 스크립트다. 계산은 하지 않는다. finance-lab 에 봇이 쓴 파일을
그대로 복사하고, meta/asof.json 만 파일에서 다시 읽어 만든다.

  python3 tools/ci/publish_board.py \
      --board /home/rakazo/finance-lab-board \
      [--no-push]

하는 일
  1. 보드 저장소를 git pull --ff-only 로 맞춘다.
  2. 아래 9개 파일을 finance-lab 판으로 복사한다(값을 고치지 않는다).
  3. meta/asof.json 을 쓴다.
  4. 바뀐 것이 있으면 커밋·푸시한다(커밋 머리말은 "보드:").
"""
from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COIN = ROOT / "projects" / "coin" / "knowledge" / "board"
QUANT = ROOT / "projects" / "quant" / "knowledge" / "board"

PAIRS = [
    (COIN / "books.csv", "meta/books_coin.csv"),
    (QUANT / "books.csv", "meta/books_quant.csv"),
    (COIN / "weights_latest.csv", "weights/coin_latest.csv"),
    (QUANT / "weights_latest.csv", "weights/quant_latest.csv"),
    (COIN / "sleeve_latest.csv", "equity/coin_sleeve_latest.csv"),
    (COIN / "equity_daily.csv", "equity/coin_equity_daily.csv"),
    (QUANT / "equity_daily.csv", "equity/quant_equity_daily.csv"),
    (COIN / "frontier.csv", "frontier/coin_frontier.csv"),
    (QUANT / "frontier.csv", "frontier/quant_frontier.csv"),
]

QUANT_TICKERS = {"SPX": "SPY", "B10": "TLT", "GOLD": "GLD", "COM": "DBC", "USD": "UUP", "CASH": "SGOV"}
QUANT_TICKER_NOTE = (
    "장부는 지수·자산군 이름으로 적혀 있어서 매수 가능한 티커로 바꿔 표시한다. "
    "SPX는 SPY, B10은 TLT, GOLD는 GLD, COM은 DBC, USD는 UUP, CASH는 SGOV로 근사한 값이다."
)


def sh(args: list[str], cwd: Path, check: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run(args, cwd=str(cwd), text=True, capture_output=True)
    if check and r.returncode != 0:
        raise SystemExit(f"명령 실패: {' '.join(args)}\n{r.stdout}\n{r.stderr}")
    return r


def rows_of(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def last_nonempty_date(rows: list[dict], col: str) -> str | None:
    out = None
    for r in rows:
        v = (r.get(col) or "").strip()
        if v:
            out = r["date"]
    return out


def git_meta(rel_path: str) -> tuple[str, str]:
    r = sh(["git", "log", "-1", "--format=%h%x00%cI", "--", rel_path], cwd=ROOT, check=False)
    out = (r.stdout or "").strip()
    if "\x00" in out:
        h, t = out.split("\x00", 1)
        return h, t
    return "", ""


def fmt_pct(v: str, digits: int = 2) -> str:
    try:
        return f"{float(v) * 100:.{digits}f}%"
    except (TypeError, ValueError):
        return str(v)


def frontier_note(rows: list[dict]) -> str:
    bits = []
    for r in rows:
        cal = f"(Calmar {r['calmar']})" if (r.get("calmar") or "").strip() else ""
        bits.append(f"{r['book']} {fmt_pct(r['cagr'])}/{fmt_pct(r['mdd'])}{cal}")
    return "프론티어는 " + ", ".join(bits) + " 다."


def build_quant(board: Path) -> dict:
    w = rows_of(QUANT / "weights_latest.csv")
    eq = rows_of(QUANT / "equity_daily.csv")
    fr = rows_of(QUANT / "frontier.csv")
    d = w[0]
    rel = "projects/quant/knowledge/board/weights_latest.csv"
    commit, when = git_meta(rel)
    cols = [c for c in eq[0].keys() if c != "date"] if eq else []
    curve_ends = {c: last_nonempty_date(eq, c) for c in cols}
    rows = {}
    for r in w:
        rows[r["book"]] = {
            "leverage": float(r["leverage"]),
            "gross": float(r["gross"]),
            "net": float(r["net"]),
        }
    last = eq[-1]["date"] if eq else None
    stale = False
    try:
        stale = (date.today() - date.fromisoformat(d["decision_date"])).days > 45
    except Exception:
        pass
    note = (
        f"곡선은 {eq[0]['date']} 부터 결정일 {d['decision_date']}까지다. "
        + frontier_note(fr)
        + " 연수는 (end-start).days/365.25 이고 +1 을 쓰지 않는다."
    ) if eq else ""
    return {
        "file": "weights/quant_latest.csv",
        "decision_date": d["decision_date"],
        "asof": d["asof"],
        "applies_from": d["applies_from"],
        "source": f"finance-lab {rel}",
        "source_commit": commit,
        "source_commit_time": when,
        "stale": stale,
        "tickers": QUANT_TICKERS,
        "ticker_note": QUANT_TICKER_NOTE,
        "rows": rows,
        "equity_end": last,
        "curve_ends": curve_ends,
        "equity_note": note,
        "books_note": "책 목록은 meta/books_quant.csv 다. finance-lab projects/quant/knowledge/board/books.csv 사본.",
    }


def build_coin(board: Path) -> dict:
    w = rows_of(COIN / "weights_latest.csv")
    eq = rows_of(COIN / "equity_daily.csv")
    fr = rows_of(COIN / "frontier.csv")
    sl = rows_of(COIN / "sleeve_latest.csv")
    d = w[0]
    rel = "projects/coin/knowledge/board/weights_latest.csv"
    commit, when = git_meta(rel)
    cols = [c for c in eq[0].keys() if c != "date"] if eq else []
    curve_ends = {c: last_nonempty_date(eq, c) for c in cols}
    rows = {}
    for r in w:
        rows[r["book"]] = {
            "name": r.get("name", ""),
            "leverage": float(r["leverage"]),
            "gross": float(r["gross"]),
            "net": float(r["net"]),
            "alt_sleeve": float(r["alt_sleeve"]),
            "cash": float(r["cash"]),
        }
    last = eq[-1]["date"] if eq else None
    # 곡선 레벨·전일 대비
    levels = []
    if len(eq) >= 2:
        prev, cur = eq[-2], eq[-1]
        for c in cols:
            try:
                ch = (float(cur[c]) / float(prev[c]) - 1.0) * 100
                levels.append(f"{c} {float(cur[c]):.6f}({ch:+.4f}%)")
            except (ValueError, ZeroDivisionError):
                pass
    sleeve_date = max((r["date"] for r in sl), default=None)
    sleeve = []
    gross_sl = 0.0
    for r in sl:
        if r["date"] != sleeve_date:
            continue
        wv = float(r["w_book"])
        gross_sl += abs(wv)
        sleeve.append((r["ticker"], r["side"], wv))
    longs = [f"{t} {wv * 100:.2f}%" for t, s, wv in sleeve if s == "long"]
    shorts = [f"{t} {abs(wv) * 100:.2f}%" for t, s, wv in sleeve if s == "short"]
    sleeve_note = ""
    if sleeve:
        sleeve_note = (
            f"슬리브는 일요일 리밸런스이고 비중을 일별로 이월한다. 마지막 리밸런스는 {sleeve_date} 이다. "
            f"롱 {'·'.join(longs) if longs else '없음'}. 숏 {'·'.join(shorts) if shorts else '없음'}. "
            f"총노출 {gross_sl * 100:.4f}%."
        )
    note = ""
    if levels:
        note = (
            f"곡선 {', '.join(cols)} 이 결정일 {d['decision_date']}까지 온다. 곡선 레벨은 "
            + ", ".join(levels)
            + " 이다. "
            + frontier_note(fr)
            + " 연수는 (end-start).days/365.25 이고 +1 을 쓰지 않는다."
        )
    r0131 = rows.get("R0131", {})
    net_note = (
        f"R0131 alt_sleeve {r0131.get('alt_sleeve', 0) * 100:.4f}%는 슬리브 총노출이고 방향은 net으로 읽는다. "
        f"gross {r0131.get('gross', 0) * 100:.4f}%, net {r0131.get('net', 0) * 100:.4f}%, cash {r0131.get('cash', 0) * 100:.4f}%."
    )
    return {
        "file": "weights/coin_latest.csv",
        "decision_date": d["decision_date"],
        "asof": d["asof"],
        "applies_from": d["applies_from"],
        "source": f"finance-lab {rel}",
        "source_commit": commit,
        "source_commit_time": when,
        "rows": rows,
        "stale": False,
        "net_note": net_note,
        "equity_end": last,
        "curve_ends": curve_ends,
        "sleeve_date": sleeve_date,
        "sleeve_file_date": sleeve_date,
        "equity_note": note,
        "sleeve_note": sleeve_note,
        "books_note": "책 목록은 meta/books_coin.csv 다. finance-lab projects/coin/knowledge/board/books.csv 사본.",
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--board", default="/home/rakazo/finance-lab-board")
    ap.add_argument("--no-push", action="store_true")
    ap.add_argument("--stage-only", action="store_true", help="파일 복사와 asof.json 쓰기만 한다(커밋 안 함)")
    ap.add_argument("--commit-only", action="store_true", help="이미 놓인 변경을 커밋·푸시만 한다")
    a = ap.parse_args()
    board = Path(a.board)
    if not (board / ".git").exists():
        print(f"보드 저장소가 없다: {board}")
        return 2

    if a.commit_only:
        return commit_board(board, a.no_push)

    sh(["git", "pull", "--ff-only", "-q", "origin", "main"], board, check=False)

    changed = []
    for src, rel in PAIRS:
        dst = board / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        data = src.read_bytes()
        if not dst.exists() or dst.read_bytes() != data:
            dst.write_bytes(data)
            changed.append(rel)

    asof = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "generated_by": "GitHub Actions daily-board",
        "note": "이 파일은 보드가 읽을 사본이다. 계산은 finance-lab 저장소에서 한다. GitHub Actions tools/ci/publish_board.py 가 만든다.",
        "books": {"quant": build_quant(board), "coin": build_coin(board)},
    }
    apath = board / "meta" / "asof.json"
    apath.write_text(json.dumps(asof, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    st = sh(["git", "status", "--porcelain"], board).stdout.strip()
    print("보드: 바뀐 파일\n" + (st or "  (없음)"))
    if a.stage_only:
        return 0
    if not st:
        print("보드: 바뀐 것 없음")
        return 0
    return commit_board(board, a.no_push)


def commit_board(board: Path, no_push: bool) -> int:
    st = sh(["git", "status", "--porcelain"], board).stdout.strip()
    if not st:
        print("보드: 커밋할 것 없음")
        return 0
    asof = json.loads((board / "meta" / "asof.json").read_text(encoding="utf-8"))
    sh(["git", "add", "--", "meta", "weights", "equity", "frontier"], board)
    q, c = asof["books"]["quant"], asof["books"]["coin"]
    msg = (
        f"보드: GitHub Actions 자동 갱신 (코인 결정일 {c['decision_date']}·곡선끝 {c['equity_end']}, "
        f"퀀트 결정일 {q['decision_date']}·곡선끝 {q['equity_end']})"
    )
    sh(["git", "commit", "-q", "-m", msg], board)
    if no_push:
        print("보드: --no-push 라 푸시하지 않음")
        return 0
    r = sh(["git", "push", "-q", "origin", "main"], board, check=False)
    if r.returncode != 0:
        print("보드: push 거절 → pull --rebase 뒤 다시")
        sh(["git", "pull", "--rebase", "-q", "origin", "main"], board, check=False)
        sh(["git", "push", "-q", "origin", "main"], board)
    print("보드: 푸시 완료")
    return 0


if __name__ == "__main__":
    sys.exit(main())
