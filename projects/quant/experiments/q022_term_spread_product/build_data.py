"""q022 입력 구성 — q021의 build_data.py를 그대로 돌려 나온 월별 표를 복사한다.

자료는 q021과 같다: Shiller 월별(GS10·CAPE·주가) + FRED TB3MS + q013 캐시의 시장 수익 계열.
FF 업종·팩터 파일은 쓰지 않는다(YJK 2026-11-17). data_monthly.csv는 저장소에 넣지 않는다.
재현: `python ../../experiments/q021_term_spread/build_data.py` 뒤 이 스크립트를 돌린다.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "q021_term_spread" / "data_monthly.csv"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> None:
    raw = SRC.read_bytes()
    (HERE / "data_monthly.csv").write_bytes(raw)
    info = {
        "src": "projects/quant/experiments/q021_term_spread/data_monthly.csv",
        "src_sha256": sha(SRC),
        "dst_sha256": sha(HERE / "data_monthly.csv"),
        "bytes": len(raw),
    }
    (HERE / "data_check.json").write_text(json.dumps(info, indent=2) + "\n")
    print(json.dumps(info, indent=2))


if __name__ == "__main__":
    main()
