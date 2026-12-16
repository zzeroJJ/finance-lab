#!/usr/bin/env python3
"""C151 — R0131 + C147(펀딩 횡단면 캐리) 혼합 배분 (사전등록 789480f7).

f = Calmar(mix) - Calmar(R0131), 대표 w=0.3, 격자 0.1/0.2/0.3/0.5.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
C147 = HERE.parent / "C147_carry_xs"
ENG = Path("/home/rakazo/coin-frontier-data")
R13 = ENG / "cache" / "computed" / "r0131_daily.csv"

WS = [0.1, 0.2, 0.3, 0.5]
MAIN_W = 0.3
SEED = 20261214
BLOCK = 20
NBOOT = 2000
ANN = 365.25
DTHR, PTHR = 0.10, 0.10


def spec_load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def perf(r: pd.Series) -> dict:
    eq = (1 + r).cumprod()
    dd = eq / eq.cummax() - 1
    mdd = float(dd.min())
    years = (r.index[-1] - r.index[0]).days / ANN
    cagr = float(eq.iloc[-1] ** (1 / years) - 1) if years > 0 else np.nan
    return dict(cagr=cagr, mdd=mdd, calmar=(cagr / abs(mdd)) if mdd else np.nan,
                n=int(len(r)), start=str(r.index[0].date()), end=str(r.index[-1].date()))


def calmar_of(x: np.ndarray) -> float:
    eq = np.cumprod(1 + x)
    mdd = float((eq / np.maximum.accumulate(eq) - 1).min())
    years = len(x) / ANN
    cagr = float(eq[-1] ** (1 / years) - 1)
    return cagr / abs(mdd) if mdd else np.nan


def boot_p(a: np.ndarray, b: np.ndarray) -> tuple[float, float]:
    rng = np.random.default_rng(SEED)
    n = len(a)
    nb = int(np.ceil(n / BLOCK))
    d = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n, nb)
        idx = np.concatenate([(s + np.arange(BLOCK)) % n for s in st])[:n]
        d[i] = calmar_of(a[idx]) - calmar_of(b[idx])
    return float((d <= 0).mean()), float(d.mean())


def main() -> int:
    E = spec_load(C147 / "engine.py", "c147_engine")
    R = spec_load(C147 / "run.py", "c147_run")

    C, Q, F = E.panels()
    elig = E.eligible(C, Q)
    fund7 = F.rolling(7, min_periods=3).mean().shift(1)
    rebal = E.weekly_dates(C.index)
    fn = R.make_weights(C, Q, F, elig, fund7)
    rr = E.run_book(C, F, fn, 6.0, rebal)
    first = min(rr["weights"].keys())
    c147 = rr["net"].loc[first:].dropna()
    c147.to_frame("ret").to_csv(HERE / "book_daily.csv")

    old = json.loads((C147 / "result.json").read_text())["main"]
    print(f"C147 재계산 연 {float(c147.mean()*365.25*100):.4f}  (기존 {old['ann_pct']:.4f})  "
          f"끝 {c147.index[-1].date()} n {len(c147)}")

    r13 = pd.read_csv(R13, parse_dates=["date"], index_col="date").iloc[:, 0].astype(float).dropna()
    idx = r13.index.intersection(c147.index)
    idx = idx[idx <= "2026-12-15"]
    a = r13.reindex(idx)
    b = c147.reindex(idx)
    print(f"창 {idx[0].date()} ~ {idx[-1].date()}  n {len(idx)}")

    base_r, base_c = perf(a), perf(b)
    print(f"R0131 {base_r['cagr']*100:.2f}% {base_r['mdd']*100:.2f}% Calmar {base_r['calmar']:.4f}")
    print(f"C147  {base_c['cagr']*100:.2f}% {base_c['mdd']*100:.2f}% Calmar {base_c['calmar']:.4f}")

    half = len(idx) // 2
    cells = []
    for w in WS:
        mix = (1 - w) * a + w * b
        pr = perf(mix)
        dcal = pr["calmar"] - base_r["calmar"]
        p, dm = boot_p(mix.to_numpy(), a.to_numpy())
        d1 = calmar_of(mix.iloc[:half].to_numpy()) - calmar_of(a.iloc[:half].to_numpy())
        d2 = calmar_of(mix.iloc[half:].to_numpy()) - calmar_of(a.iloc[half:].to_numpy())
        cells.append(dict(w=w, **pr, dcalmar=dcal, p=p, dmean=dm, half=[d1, d2],
                          corr=float(np.corrcoef(a, b)[0, 1])))
        print(f"w={w:<4} {pr['cagr']*100:6.2f}% {pr['mdd']*100:7.2f}% Calmar {pr['calmar']:.4f} "
              f"dCal {dcal:+.4f} p {p:.4f} 반쪽 {d1:+.3f}/{d2:+.3f}")

    m = next(c for c in cells if c["w"] == MAIN_W)
    if m["dcalmar"] >= DTHR and m["p"] < PTHR and m["half"][0] > 0 and m["half"][1] > 0:
        verdict = "통과"
    elif m["dcalmar"] <= 0 or (m["half"][0] <= 0 and m["half"][1] <= 0):
        verdict = "미달"
    else:
        verdict = "판별 불가"

    out = dict(id="C151", prereg="789480f7", window=[str(idx[0].date()), str(idx[-1].date())],
               n_days=int(len(idx)), half_date=str(idx[half].date()), main_w=MAIN_W,
               R0131=base_r, C147=base_c, c147_rebuild_ann_pct=float(c147.mean() * 365.25 * 100),
               corr=float(np.corrcoef(a, b)[0, 1]), cells=cells, verdict=verdict)
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print("판정", verdict)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
