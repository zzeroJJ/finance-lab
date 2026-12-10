#!/usr/bin/env python3
"""C090 — C035 혼합(R0131+C020)을 2026-12-09 창 끝으로 연장 재측정.

사전등록 projects/coin/prereg.md §C090 (커밋 49d728e). 규칙은 C035와 같다.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]                      # finance-lab
C020 = ROOT / "projects" / "coin" / "experiments" / "C020_basis_carry"
ENG = Path("/home/rakazo/tmp/cf_v8/coin-frontier")

WS = {0.1, 0.2, 0.3, 0.5}
SEED = 20261202
BLOCK = 20
NBOOT = 5000
ANN = 365.25
DTHR = 0.30
PTHR = 0.10
MDDTHR = -0.15


def find_c020() -> Path:
    cands = [p for p in (ROOT / "projects" / "coin" / "experiments").glob("C020*")]
    for c in cands:
        if (c / "run.py").exists() and (c / "book_daily.csv").exists():
            return c
    raise FileNotFoundError("C020 폴더를 못 찾음")


def perf(r: pd.Series) -> dict:
    r = r.dropna()
    eq = (1 + r).cumprod()
    dd = eq / eq.cummax() - 1
    mdd = float(dd.min())
    years = (r.index[-1] - r.index[0]).days / ANN
    cagr = float(eq.iloc[-1] ** (1 / years) - 1) if years > 0 else np.nan
    return dict(cagr=cagr, mdd=mdd, calmar=(cagr / abs(mdd)) if mdd else np.nan,
                n=int(len(r)), start=str(r.index[0].date()), end=str(r.index[-1].date()))


def boot_p(a: np.ndarray, b: np.ndarray, seed=SEED, block=BLOCK, nboot=NBOOT):
    rng = np.random.default_rng(seed)
    n = len(a)
    nb = int(np.ceil(n / block))
    d = np.empty(nboot)
    for i in range(nboot):
        st = rng.integers(0, n, nb)
        idx = np.concatenate([(s + np.arange(block)) % n for s in st])[:n]
        d[i] = _calmar(a[idx]) - _calmar(b[idx])
    return float((d <= 0).mean()), float(d.mean())


def _calmar(x):
    eq = np.cumprod(1 + x)
    mdd = float((eq / np.maximum.accumulate(eq) - 1).min())
    years = len(x) / ANN
    cagr = float(eq[-1] ** (1 / years) - 1)
    return cagr / abs(mdd) if mdd else np.nan


def main() -> int:
    c020 = find_c020()
    import importlib.util
    spec = importlib.util.spec_from_file_location("c020_run", c020 / "run.py")
    R20 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(R20)             # C020 규칙을 파일 경로로 직접 읽는다

    # --- C020 책을 연장 자료로 다시 계산
    spot, frames, con = R20.load()
    d = R20.panel(spot, frames)
    f = R20.weights(d)
    net, _gross, _cost = R20.book(d, f)
    new = pd.Series(net, name="c020").dropna()

    old = pd.read_csv(c020 / "book_daily.csv", parse_dates=["date"]).set_index("date").iloc[:, 0]
    common = new.index.intersection(old.index)
    diff = float((new.reindex(common) - old.reindex(common)).abs().max()) if len(common) else np.nan
    print(f"C020 재계산 대 기존 겹침 {len(common)}일 최대차 {diff:.3e}")
    print(f"C020 연장 끝 {new.index[-1].date()}  n {len(new)}")
    new.to_frame("ret").to_csv(HERE / "book_daily.csv")

    # --- R0131 공표 계열
    r13 = pd.read_csv(ENG / "cache" / "computed" / "r0131_daily.csv", parse_dates=["date"],
                      index_col="date").iloc[:, 0].astype(float).dropna()

    # --- 교집합 창
    idx = r13.index.intersection(new.index)
    idx = idx[idx <= "2026-12-09"]
    a, b = r13.reindex(idx), new.reindex(idx)
    print(f"창 {idx[0].date()} ~ {idx[-1].date()}  n {len(idx)}")

    base_r, base_c = perf(a), perf(b)
    print(f"R0131 단독 {base_r['cagr']*100:.2f}% {base_r['mdd']*100:.2f}% {base_r['calmar']:.4f}")
    print(f"C020      {base_c['cagr']*100:.2f}% {base_c['mdd']*100:.2f}% {base_c['calmar']:.4f}")

    half = idx[len(idx) // 2]
    cells = []
    for w in sorted(WS):
        r = w * b + (1 - w) * a
        pr = perf(r)
        dcal = pr["calmar"] - base_r["calmar"]
        p, dmean = boot_p(r.to_numpy(), a.to_numpy()) if w > 0 else (np.nan, np.nan)
        h1 = perf((w * b + (1 - w) * a)[:half])
        h2 = perf((w * b + (1 - w) * a)[half:])
        d1 = h1["calmar"] - perf(a[:half])["calmar"]
        d2 = h2["calmar"] - perf(a[half:])["calmar"]
        ok = dict(a=bool(dcal >= DTHR), b=bool(p < PTHR), c=bool(d1 * d2 > 0),
                  d=bool(pr["mdd"] >= MDDTHR))
        cells.append(dict(w=w, **pr, dcalmar=dcal, p=p, dmean=dmean,
                          half=[d1, d2], mdd_ok=ok["d"], pass_a=ok["a"], pass_b=ok["b"],
                          pass_c=ok["c"], pass_d=ok["d"], pass_all=all(ok.values())))
        print(f"w={w:<4} {pr['cagr']*100:6.2f}% {pr['mdd']*100:7.2f}% {pr['calmar']:6.4f} "
              f"dCal {dcal:+.4f} p {p:.4f} 반쪽 {d1:+.3f}/{d2:+.3f} "
              f"[a{int(ok['a'])} b{int(ok['b'])} c{int(ok['c'])} d{int(ok['d'])}]")

    winners = [c["w"] for c in cells if c["pass_all"]]
    res = dict(prereg="49d728e", window=[str(idx[0].date()), str(idx[-1].date())], n_days=int(len(idx)),
               half=str(half.date()), validation_diff=diff,
               R0131=base_r, C020=base_c, cells=cells, winners=winners,
               verdict=("pass" if winners else "fail"),
               text=("네 문턱을 다 넘는 w: " + ", ".join(str(w) for w in winners)
                     if winners else "네 문턱을 다 넘는 w 없음"))
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(res["text"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
