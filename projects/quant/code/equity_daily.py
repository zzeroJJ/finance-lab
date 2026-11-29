#!/usr/bin/env python3
"""일별 누적 자산지수 — 보드 그림용 (지시 12 후속, 2026-11-29).

보드가 읽는 파일
  projects/quant/knowledge/weights/equity_daily.csv
  헤더: date,B0,B1,C0,EQ3T,LB1
  date 는 YYYY-MM-DD 일별. 각 열은 그 책의 첫 행에서 1.0 으로 맞춘 누적 자산지수.

무엇을 계산하나
  새 백테스트가 아니다. q037/q052 와 같은 창(2004-01~2026-08), 같은 엔진으로
  곡선만 내보낸다. 일별 경로는 q054 가 쓴 그 기계를 그대로 재사용한다.
    B0   SPX TR 바이앤홀드          A.simulate, 월 목표 SPX 1.0
    B1   60/40 (SPX 0.6 + B10 0.4)  A.simulate, 월 리밸런스
    C0   c0_books(0) C0 카드        A.simulate 그대로(배율 1.0)
    EQ3T (1/3 C0 + 1/3 금 + 1/3 TSMOM) x 고정 2.086
    LB1  (1/2 C0 + 1/2 TSMOM)          x 고정 2.086
  회전 비용은 다섯 열 모두 0 이다(q054 규약). 월별 표는 5bp 를 물리는데 그 차이는
  CAGR 0.03%p 안쪽이다. 조달만 배율에 붙인다.
  EQ3T·LB1 의 일별 다리는 q054.daily_assets 가 만든다(금 월 gross x 일별 금,
  TSMOM 월 비중 x 일별 자산). 배율 고정이라 전환 비용은 0 이고, 조달은
  t-bill + 2.0%/년 x (L-1) 이다. q052/q054 의 "고정 2.086" 과 같은 규약.

검산
  만든 곡선의 CAGR·MDD 가 q054 발표값과 0.02%p 안쪽인지 스스로 확인하고
  어긋나면 SystemExit 으로 멈춘다. 엔진이 바뀌면 조용히 다른 곡선을 내지 않는다.

쓰는 법
  python projects/quant/code/equity_daily.py
  python projects/quant/code/equity_daily.py --lo 2004-01-01 --hi 2026-08-31
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "projects/quant/lib"))
sys.path.insert(0, str(REPO / "projects/quant/experiments/q051_turnover_cost"))

import c0_lib as A  # noqa: E402
import c0_books as Q6B  # noqa: E402
import sleeves as S  # noqa: E402

BP = 5.0
LO, HI = "2004-01-01", "2026-08-31"
LEV = 2.086
HEAD = ["date", "B0", "B1", "C0", "EQ3T", "LB1"]
# q054 결과 §1 의 고정 배율 값. 곡선이 이 값에서 벗어나면 멈춘다.
CHECK = {"EQ3T": (15.33, -29.98), "LB1": (14.03, -29.82)}
TOL = 0.02


def load_q54():
    """q054 run.py 를 별도 이름으로 올린다. q054 폴더를 sys.path 에 넣으면
    그 안의 `import run as Q51` 이 자기 자신을 잡아 tsmom_weights 를 못 찾는다."""
    import importlib.util
    p = REPO / "projects/quant/experiments/q054_daily_brake/run.py"
    spec = importlib.util.spec_from_file_location("q54_daily_brake", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def metrics(r: np.ndarray, tb: np.ndarray) -> tuple[float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return round(cagr, 2), round(mdd, 2)


def build(lo: str = LO, hi: str = HI) -> tuple[pd.DataFrame, dict]:
    Q54 = load_q54()  # q054 의 일별 기계(검증된 것). 폴더를 sys.path 에 넣지 않는다.

    b0 = Q6B.monthly_books(0)
    D0 = pd.DatetimeIndex(b0["m"]["D"])

    # B0 · B1 — q037 과 같은 방식(월 목표, 일별 수익, 편도 5bp)
    A.COST_BPS = 0.0
    b0r = A.simulate(Q6B.ASSETS[["SPX"]], pd.DataFrame([{"SPX": 1.0}] * len(D0), index=D0),
                     fin_mode="tb")["r"]
    b1r = A.simulate(Q6B.ASSETS[["SPX", "B10"]],
                     pd.DataFrame([{"SPX": 0.6, "B10": 0.4}] * len(D0), index=D0),
                     fin_mode="tb")["r"]

    # C0 · 슬리브 다리 — q054 규약(비용 0, 배율 경로에서 조달)
    A.COST_BPS = 0.0
    D = Q54.daily_assets(S.tb_month())
    idx = D["tb"].index
    c0 = A.simulate(Q6B.ASSETS[["SPX", "B10"]], b0["C0"], fin_mode="tb")["r"]
    c0.index = pd.DatetimeIndex(c0.index)

    sel = (idx >= lo) & (idx <= hi)
    idx = idx[sel]
    tb = D["tb"].reindex(idx).fillna(0.0).to_numpy(float)
    C = {c: D[c].reindex(idx).ffill().fillna(0.0).to_numpy(float) for c in ("C0", "G", "T")}

    strict = (str(idx[0].date())[:7] == LO[:7] and str(idx[-1].date())[:7] == HI[:7])
    legs = {"B0": b0r.reindex(idx).fillna(0.0).to_numpy(float),
            "B1": b1r.reindex(idx).fillna(0.0).to_numpy(float),
            "C0": c0.reindex(idx).ffill().fillna(0.0).to_numpy(float)}
    mixes = {"EQ3T": {"C0": 1 / 3, "G": 1 / 3, "T": 1 / 3},
             "LB1": {"C0": 0.5, "G": 0.0, "T": 0.5}}
    diag: dict = {"window": [str(idx[0].date()), str(idx[-1].date())], "days": int(len(idx)), "books": {}}
    for nm, w in mixes.items():
        M = sum(w[c] * C[c] for c in ("C0", "G", "T"))
        r, _, _ = Q54.path(M, tb, np.ones(len(M)), "fixed")
        legs[nm] = r
        cagr, mdd = metrics(r, tb)
        diag["books"][nm] = {"cagr": cagr, "mdd": mdd, "lev": LEV}
        ref = CHECK.get(nm) if strict else None
        if ref and (abs(cagr - ref[0]) > TOL or abs(mdd - ref[1]) > TOL):
            raise SystemExit(f"{nm} 검산 실패: {cagr}/{mdd} 대 q054 {ref[0]}/{ref[1]}")

    # 각 열의 첫 행을 1.0 으로 맞춘 누적 자산지수
    out = pd.DataFrame(index=idx)
    for nm in ("B0", "B1", "C0", "EQ3T", "LB1"):
        r = legs[nm]
        eq = np.empty(len(r))
        eq[0] = 1.0
        eq[1:] = np.cumprod(1.0 + r[1:])
        out[nm] = eq
    for nm in ("B0", "B1", "C0"):
        diag["books"].setdefault(nm, {}).update(dict(zip(("cagr", "mdd"), metrics(legs[nm], tb))))
    return out, diag


def write(frame: pd.DataFrame, path: Path) -> None:
    d = frame.copy()
    d.insert(0, "date", d.index.strftime("%Y-%m-%d"))
    for c in HEAD[1:]:
        d[c] = d[c].map(lambda v: ("%.6f" % float(v)))
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(d[HEAD].to_csv(index=False), encoding="utf-8")
    tmp.replace(path)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lo", default=LO)
    ap.add_argument("--hi", default=HI)
    ap.add_argument("--out", default=str(REPO / "projects/quant/knowledge/weights"))
    a = ap.parse_args()
    frame, diag = build(a.lo, a.hi)
    path = Path(a.out) / "equity_daily.csv"
    write(frame, path)
    print("곡선", diag["window"][0], "~", diag["window"][1], diag["days"], "행")
    for nm, v in diag["books"].items():
        print("  %-4s CAGR %6.2f  MDD %7.2f  배율 %s" % (nm, v.get("cagr", float("nan")),
                                                         v.get("mdd", float("nan")), v.get("lev", 1.0)))
    print("썼다:", path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
