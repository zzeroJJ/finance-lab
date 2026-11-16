"""e339_window_cut_b1 입력 절단.

e338 build_log.json 이 canon: 또는 yahoo-chart: 로 적은 파일, 즉 e338 에서 새로
재구성하거나 다시 받은 파일에서 `Date > 2026-10-22` 행을 지운다. 원본 바이트로 남아
있던 파일(/tmp/e307 의 ETF 21개, 레포 커밋본)은 건드리지 않는다.

절단 규칙은 사전등록 §2 하나다. 파일마다 날짜 문턱을 달리하지 않는다.
행을 지울 때 남는 행은 바이트 그대로 둔다(파싱 후 다시 쓰지 않는다).

사용:
    /home/rakazo/venv/bin/python truncate_inputs.py --dry-run
    /home/rakazo/venv/bin/python truncate_inputs.py
결과: truncate_log.json (파일별 절단 전후 행 수·첫 봉·끝 봉·sha256)
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD_LOG = HERE.parent / "e338_daily_repro_b2" / "build_log.json"
OUT = HERE / "truncate_log.json"
CUT = dt.date(2026, 10, 22)
DATE_NAMES = ("date", "observation_date", "datetime", "time")


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def date_index(header: str) -> int | None:
    names = [h.strip().strip('"').lower() for h in header.split(",")]
    for i, n in enumerate(names):
        if n in DATE_NAMES:
            return i
    return None


def probe(lines: list[str], idx: int) -> tuple:
    if len(lines) < 2:
        return (None, None, 0)
    first = lines[1].split(",")[idx].strip()[:10]
    last = lines[-1].split(",")[idx].strip()[:10]
    return (first, last, len(lines) - 1)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    log = []
    src = json.loads(BUILD_LOG.read_text())
    for e in src:
        p = Path(e["path"])
        rec = dict(path=str(p), who=e["who"], source=e["source"])
        if not p.exists():
            rec.update(status="missing")
            log.append(rec)
            continue
        lines = p.read_text().splitlines()
        if not lines:
            rec.update(status="empty")
            log.append(rec)
            continue
        idx = date_index(lines[0])
        if idx is None:
            rec.update(status="no_date_column", header=lines[0][:120])
            log.append(rec)
            continue
        kept = [lines[0]]
        bad = 0
        dropped = 0
        for ln in lines[1:]:
            f = ln.split(",")
            raw = f[idx].strip()[:10] if idx < len(f) else ""
            try:
                d = dt.date.fromisoformat(raw)
            except ValueError:
                kept.append(ln)          # 날짜를 못 읽는 행은 남긴다
                bad += 1
                continue
            if d <= CUT:
                kept.append(ln)
            else:
                dropped += 1
        b_first, b_last, b_rows = probe(lines, idx)
        a_first, a_last, a_rows = probe(kept, idx)
        rec.update(before_rows=b_rows, after_rows=a_rows, dropped=dropped, unparsed=bad,
                   before_first=b_first, before_last=b_last,
                   after_first=a_first, after_last=a_last,
                   sha256_before=sha(p))
        if dropped and not a.dry_run:
            p.write_text("\n".join(kept) + "\n")
            rec["sha256_after"] = sha(p)
        elif dropped:
            rec["sha256_after"] = None
        else:
            rec["sha256_after"] = rec["sha256_before"]
        rec["status"] = "cut" if dropped else "unchanged"
        log.append(rec)
        print("%-22s rows %6s -> %6s  drop %4d  %s -> %s  %s" % (
            p.name, b_rows, a_rows, dropped, b_last, a_last, rec["status"]), flush=True)
    if not a.dry_run:
        OUT.write_text(json.dumps(log, ensure_ascii=False, indent=1) + "\n")
        tot = sum(r.get("dropped", 0) for r in log)
        print("wrote", OUT, "files", len(log), "dropped rows", tot)
    else:
        print("dry-run. dropped rows total", sum(r.get("dropped", 0) for r in log))


if __name__ == "__main__":
    main()
