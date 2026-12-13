#!/usr/bin/env python3
"""C108 R0131 견고성. 사전등록 prereg.md §C108 (a0eb5c1).

(1) 정상성 부트스트랩 블록 20일 5,000회 CAGR·MDD 분포
(2) 시작일 민감도 2020-01-01~2022-12-31
(3) 상위 10일 제외 CAGR
판정: 5%분위 >= .20, 시작중앙 >= .35 그리고 최소 >= .20, 상위10 제외 >= .30
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = Path("/home/rakazo/coin-frontier-data/cache/computed/r0131_daily.csv")
SEED, REPS, BLOCK = 20261213, 5000, 20


def cagr_mdd(r: pd.Series | np.ndarray) -> tuple[float, float]:
    r = np.asarray(r, dtype=float)
    n = len(r)
    eq = np.cumprod(1 + r)
    yrs = n / 365.25
    c = eq[-1] ** (1 / yrs) - 1 if eq[-1] > 0 else -1.0
    peak = np.maximum.accumulate(eq)
    mdd = float((eq / peak - 1).min())
    return float(c), mdd


def stationary_boot(r: np.ndarray, rng) -> np.ndarray:
    n = len(r)
    p = 1.0 / BLOCK
    idx = np.empty(n, dtype=np.int64)
    i = rng.integers(0, n)
    for t in range(n):
        if t and rng.random() < p:
            i = rng.integers(0, n)
        else:
            i = (i + 1) % n
        idx[t] = i
    return r[idx]


def main() -> int:
    d = pd.read_csv(RAW, index_col=0, parse_dates=True)
    r = d.iloc[:, 0].astype(float).dropna()
    L = []
    L.append(f"C108 R0131 견고성  창 {r.index[0].date()}~{r.index[-1].date()} {len(r)}일")

    base_c, base_m = cagr_mdd(r)
    L.append(f"  원 계열 CAGR {base_c*100:.2f}%  MDD {base_m*100:.2f}%")

    # (1) 부트스트랩
    rng = np.random.default_rng(SEED)
    a = r.to_numpy()
    cs = np.empty(REPS); ms = np.empty(REPS)
    for k in range(REPS):
        s = stationary_boot(a, rng)
        cs[k], ms[k] = cagr_mdd(s)
    q = lambda x, p: float(np.quantile(x, p))
    L.append(f"  (1) CAGR 5% {q(cs,.05)*100:.2f}%  중앙 {q(cs,.5)*100:.2f}%  95% {q(cs,.95)*100:.2f}%  "
             f"P(CAGR<0) {float((cs<0).mean())*100:.2f}%")
    L.append(f"      MDD 중앙 {q(ms,.5)*100:.2f}%  5% {q(ms,.05)*100:.2f}%  95% {q(ms,.95)*100:.2f}%")

    # (2) 시작일 민감도
    starts = []
    for s0 in pd.date_range("2020-01-01", "2022-12-31", freq="D"):
        seg = r.loc[s0:]
        if len(seg) < 252:
            continue
        starts.append((s0, cagr_mdd(seg)[0]))
    sc = np.array([x[1] for x in starts])
    L.append(f"  (2) 시작일 {len(sc)}개  중앙 {np.median(sc)*100:.2f}%  최소 {sc.min()*100:.2f}%  "
             f"최대 {sc.max()*100:.2f}%  20% 미만 {int((sc<0.20).sum())}개")
    worst = min(starts, key=lambda x: x[1]); best = max(starts, key=lambda x: x[1])
    L.append(f"      최악 시작 {worst[0].date()} {worst[1]*100:.2f}%  최선 시작 {best[0].date()} {best[1]*100:.2f}%")

    # (3) 상위 10일 제외
    top = r.nlargest(10)
    r2 = r.copy(); r2.loc[top.index] = 0.0
    c2, m2 = cagr_mdd(r2)
    L.append(f"  (3) 상위 10일 제외 CAGR {c2*100:.2f}%  MDD {m2*100:.2f}%  "
             f"기여 {base_c*100-c2*100:.2f}%p  상위10일 합 {top.sum()*100:.2f}%")

    ok = (q(cs, .05) >= 0.20 and np.median(sc) >= 0.35 and sc.min() >= 0.20 and c2 >= 0.30)
    L.append(f"  조건 {{'boot5': {q(cs,.05)>=0.20}, 'start_med': {np.median(sc)>=0.35}, "
             f"'start_min': {sc.min()>=0.20}, 'top10': {c2>=0.30}}}")
    L.append(f"  판정 {'견고' if ok else '취약'}")

    out = dict(experiment="C108", prereg="a0eb5c1", kind="measurement", grade=None,
               window=[str(r.index[0].date()), str(r.index[-1].date())], n_days=int(len(r)),
               base=dict(cagr=round(base_c, 4), mdd=round(base_m, 4)),
               boot=dict(cagr_q05=round(q(cs, .05), 4), cagr_med=round(q(cs, .5), 4),
                         cagr_q95=round(q(cs, .95), 4), p_neg=round(float((cs < 0).mean()), 4),
                         mdd_med=round(q(ms, .5), 4), mdd_q05=round(q(ms, .05), 4),
                         reps=REPS, block=BLOCK, seed=SEED),
               start_sens=dict(n=int(len(sc)), med=round(float(np.median(sc)), 4),
                               min=round(float(sc.min()), 4), max=round(float(sc.max()), 4),
                               n_below_20pct=int((sc < 0.20).sum()),
                               worst_start=str(worst[0].date()), best_start=str(best[0].date())),
               ex_top10=dict(cagr=round(c2, 4), mdd=round(m2, 4),
                             contribution_pp=round(base_c * 100 - c2 * 100, 2)),
               verdict="견고" if ok else "취약", trial=dict(trial_from=516, trial_to=516))
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    (HERE / "run.log").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
