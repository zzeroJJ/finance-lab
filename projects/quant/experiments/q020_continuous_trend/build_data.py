"""q020 입력 구성 — q013 캐시를 그대로 받아 해시를 남긴다.

원자료: Shiller 월별(sp_price, cape, gs10) + FF 월별 Mkt-RF·RF(시장 수익 계열로만 사용).
신호는 Shiller 월별 주가만 쓴다. FF 업종·팩터 자료는 쓰지 않는다(YJK 2026-11-17).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "q013_long_sample_trend" / "data_monthly.csv"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> None:
    raw = SRC.read_bytes()
    (HERE / "data_monthly.csv").write_bytes(raw)
    info = {
        "src": str(SRC.relative_to(HERE.parents[1])),
        "src_sha256": sha(SRC),
        "dst_sha256": sha(HERE / "data_monthly.csv"),
        "bytes": len(raw),
    }
    (HERE / "data_check.json").write_text(json.dumps(info, indent=2) + "\n")
    print(json.dumps(info, indent=2))


if __name__ == "__main__":
    main()
