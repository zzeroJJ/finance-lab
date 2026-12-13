#!/usr/bin/env python3
"""C112 코어 규칙 체결 시차 장부.

사전등록 projects/coin/prereg.md §C112 (커밋 8bf4771).
f = CAGR(held=target.shift(2)) - CAGR(held=target.shift(1))  [%p]
견고 = f >= -3.00 그리고 dMDD_2 <= +2.00%p 이고 반쪽 f 둘 다 >= -5.00%p
취약 = f <= -8.00 또는 dMDD_2 >= +5.00%p 또는 반쪽 f 둘 다 <= -5.00%p
그 밖 = 판별 불가. 민감도 k=3,5. 시가 체결은 진단으로만.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ENG = ROOT / "projects" / "coin" / "code" / "v8"
sys.path.insert(0, str(ENG))
import config as C      # noqa: E402
import sleeve as S      # noqa: E402

START = pd.Timestamp("2020-01-01")
END = pd.Timestamp("2026-12-12")
FEE = C.FEE
KS = [1, 2, 3, 5]


def perf(r: pd.Series) -> dict:
    """엔진 sleeve.perf 와 같은 식(연수 = n/365)."""
    r = pd.Series(r).dropna().astype(float)
    eq = (1 + r).cumprod()
    years = len(r) / C.ANN
    cagr = float(eq.iloc[-1] ** (1 / years) - 1)
    mdd = float((eq / eq.cummax() - 1).min())
    return dict(cagr=cagr, mdd=mdd,
                calmar=cagr / abs(mdd) if mdd else float("nan"),
                n=len(r), start=str(r.index[0].date()), end=str(r.index[-1].date()))


def main() -> int:
    c = pd.read_csv(ENG / "cache" / "raw" / "spot_btcusdt_binance_1d.csv",
                    parse_dates=["date"], index_col="date")
    op = c["open"].astype(float).sort_index()
    c = c["close"].astype(float).sort_index()
    gate = S.diff_gate(c.index)
    target = S.w29(c) * pd.Series(np.where(gate, 1.0, 0.5), c.index)
    ret = c.pct_change(fill_method=None)

    out: dict = {"id": "C112", "prereg": "8bf4771", "window": [str(START.date()), str(END.date())],
                 "k_grid": {}, "checks": {}}

    series = {}
    for k in KS:
        held = target.shift(k)
        fee = held.diff().abs().fillna(0) * FEE
        r = (held * ret - fee).loc[START:END]
        series[k] = (held, r)
        out["k_grid"][f"k{k}"] = perf(r)

    # 시가 체결 진단: t일 종가 신호 -> t+1일 시가 매수, t+1 시가~t+2 시가 수익
    hd = target.shift(1)
    r_open = (hd * (op.shift(-1) / op - 1) - hd.diff().abs().fillna(0) * FEE).loc[START:END]

    # 주 칸
    f = (out["k_grid"]["k2"]["cagr"] - out["k_grid"]["k1"]["cagr"]) * 100.0
    dmdd = (out["k_grid"]["k2"]["mdd"] - out["k_grid"]["k1"]["mdd"]) * 100.0
    r1, r2 = series[1][1], series[2][1]
    mid = len(r1) // 2
    h1 = (perf(r2.iloc[:mid])["cagr"] - perf(r1.iloc[:mid])["cagr"]) * 100.0
    h2 = (perf(r2.iloc[mid:])["cagr"] - perf(r1.iloc[mid:])["cagr"]) * 100.0

    if f >= -3.00 and dmdd <= 2.00 and h1 >= -5.00 and h2 >= -5.00:
        verdict = "견고"
    elif f <= -8.00 or dmdd >= 5.00 or (h1 <= -5.00 and h2 <= -5.00):
        verdict = "취약"
    else:
        verdict = "판별 불가"

    out["f_pct"] = round(f, 4)
    out["dmdd_pct"] = round(dmdd, 4)
    out["halves"] = {"split": str(r1.index[mid].date()), "f_first": round(h1, 4),
                     "f_second": round(h2, 4)}
    out["verdict"] = verdict
    for k in (3, 5):
        out[f"f_k{k}"] = round((out["k_grid"][f"k{k}"]["cagr"]
                                - out["k_grid"]["k1"]["cagr"]) * 100.0, 4)
    out["open_exec"] = perf(r_open)
    out["open_exec"]["dcagr_vs_k1"] = round((out["open_exec"]["cagr"]
                                             - out["k_grid"]["k1"]["cagr"]) * 100.0, 4)

    # 자기검정
    _, _, held_eng, r_eng = S.core_series()
    r_eng = r_eng.loc[START:END]
    out["checks"]["k1_vs_engine_maxdiff"] = float(np.nanmax(np.abs(series[1][1] - r_eng)))
    tgt = target.loc[START:END]
    out["checks"]["change_days"] = int((tgt.diff().abs() > 0).sum())
    shift_ok = True
    for k in KS:
        d = target.shift(k).loc[START:END].diff().abs()
        shift_ok &= int((d > 0).sum()) == out["checks"]["change_days"]
    out["checks"]["change_days_same_across_k"] = bool(shift_ok)
    out["checks"]["avg_held"] = {f"k{k}": round(float(series[k][0].loc[START:END].mean()), 6)
                                 for k in KS}
    out["checks"]["n_days"] = int(len(series[1][1]))
    out["checks"]["first_day"] = str(series[1][1].index[0].date())
    out["checks"]["last_day"] = str(series[1][1].index[-1].date())

    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
