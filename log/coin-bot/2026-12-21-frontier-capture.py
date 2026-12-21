#!/usr/bin/env python3
"""오늘 통과한 알트 롱숏 실험들의 일별 순수익 계열을 뽑는다 (프론티어 표 재료).

각 실험 run.py 를 모듈로 불러 main() 을 돌리되, E.run_book 을 감싸 첫 호출(주 칸)의 net 을 저장한다.
result.json 은 건드리지 않는다(Path.write_text 가로채기).
"""
from __future__ import annotations
import importlib.util
import pathlib
import sys
from pathlib import Path

import pandas as pd

ROOT = Path("/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab")
EXP = ROOT / "projects/coin/experiments"
OUT = ROOT / "log/coin-bot/2026-12-21-frontier-series"
OUT.mkdir(parents=True, exist_ok=True)

# 결과 파일 쓰기 차단
_orig_write_text = pathlib.Path.write_text
def _guard(self, *a, **k):
    if self.name == "result.json":
        return len(a[0]) if a else 0
    return _orig_write_text(self, *a, **k)
pathlib.Path.write_text = _guard

sys.path.insert(0, str(EXP / "C147_carry_xs"))
sys.path.insert(0, str(EXP / "C202_taker_xs"))
import engine as E  # noqa: E402

_orig_run_book = E.run_book
_cap = {"done": False}

def _wrapped(*a, **k):
    res = _orig_run_book(*a, **k)
    if not _cap["done"]:
        _cap["done"] = True
        _cap["net"] = res["net"].copy()
    return res

E.run_book = _wrapped

BOOKS = {
    "C147": "C147_carry_xs",
    "C174": "C174_amihud_xs",
    "C175": "C175_amihud_resid",
    "C202": "C202_taker_xs",
    "C207": "C207_taker_resid",
    "C216": "C216_blend_resid",
    "C227": "C227_funding_trend_xs",
    "C228": "C228_funding_trend_resid_xs",
    "C230": "C230_funding_trend_mom_resid",
    "C232": "C232_funding_trend_fstd_resid",
    "C233": "C233_funding_trend_qv_resid",
    "C234": "C234_funding_trend_qvtrend_resid",
    "C235": "C235_funding_trend_qvvol_resid",
    "C236": "C236_funding_trend_taker_resid",
    "C237": "C237_funding_trend_tradesize_resid",
    "C238": "C238_funding_trend_beta_resid",
}

for code, d in BOOKS.items():
    path = EXP / d / "run.py"
    if not path.exists():
        print(code, "MISSING", flush=True)
        continue
    _cap["done"] = False
    _cap.pop("net", None)
    spec = importlib.util.spec_from_file_location(f"m_{code}", path)
    m = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(m)
        m.main()
    except SystemExit:
        pass
    net = _cap.get("net")
    if net is None:
        print(code, "NO NET", flush=True)
        continue
    net.to_csv(OUT / f"{code}.csv", header=["net"])
    print(code, len(net), str(net.index[0].date()), str(net.index[-1].date()), flush=True)
print("done")
