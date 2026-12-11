#!/usr/bin/env python3
"""C099 세 다리 비중 격자(R0131, C020 베이시스, C005 캐리)를 CAGR·MDD 지배로 훑는다.

사전등록 projects/coin/prereg.md §C099 (커밋 51fa721).
발동: r_t = Σ w_i r_i,t, 21거래일 리밸런스, 비용 5bp×½Σ|w*−w_drift|, 0.1 간격 단체 66칸.
판정: 대표칸 w=(0.5,0.3,0.2) 에서 ΔCAGR≥0, ΔMDD≥0, 부트 5분위 ΔCAGR≥0.
      계열로 지배 칸 ≥3, 그 중 반쪽 둘 다 ΔCAGR≥0 인 칸 ≥1.
"""
from __future__ import annotations

import json
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
C092 = ROOT / "projects" / "coin" / "experiments" / "C092_three_way"

LO, HI = "2020-04-24", "2026-12-09"
ANN = 365.25
STEP = 0.1
H = 21
COST_BP = 5.0
PRIMARY = (0.5, 0.3, 0.2)
SEED, BLOCK, NBOOT = 20261211, 20, 4000
TOL = 1e-12
MDD_FLOOR = -1e-4


def perf(x) -> dict:
    x = np.asarray(x, float)
    eq = np.cumprod(1 + x)
    mdd = float((eq / np.maximum.accumulate(eq) - 1).min())
    years = len(x) * ANN
    return dict(cagr=float(eq[-1] ** (ANN / len(x)) - 1), mdd=mdd,
                calmar=(float(eq[-1] ** (ANN / len(x)) - 1) / abs(mdd)) if mdd <= MDD_FLOOR else np.nan,
                n=int(len(x)))


def mix3(legs, w, h=H, cost_bp=COST_BP):
    """세 다리 혼합. w 는 목표 비중, h 거래일마다 되돌린다."""
    X = np.column_stack([np.asarray(s, float) for s in legs])
    n = X.shape[0]
    out = np.zeros(n)
    traded = np.zeros(n)
    w = np.asarray(w, float)
    for t in range(n):
        rp = float(w @ X[t])
        wd = w * (1 + X[t]) / (1 + rp)
        if t > 0 and t % h == 0:
            trade = 0.5 * float(np.abs(w - wd).sum())
            c = cost_bp / 1e4 * trade
            rp -= c
            traded[t] = trade
            w = np.asarray(w, float)
        else:
            w = wd
        out[t] = rp
    return out, traded


def boot_paired(a, b, stat, rng):
    n = len(a)
    nb = int(np.ceil(n / BLOCK))
    d = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n, nb)
        idx = np.concatenate([(s + np.arange(BLOCK)) % n for s in st])[:n]
        d[i] = stat(a[idx]) - stat(b[idx])
    ok = ~np.isnan(d)
    d = d[ok]
    return dict(mean=float(d.mean()), sd=float(d.std(ddof=1)),
                q05=float(np.percentile(d, 5)), q50=float(np.percentile(d, 50)),
                q95=float(np.percentile(d, 95)),
                p=float((d <= 0).mean()), mde=float(2.8 * d.std(ddof=1)), n_nan=int((~ok).sum()))


def cagr_of(x):
    return float(np.prod(1 + np.asarray(x, float)) ** (ANN / len(x)) - 1)


def main() -> int:
    df = pd.read_csv(C092 / "book_daily.csv", parse_dates=["date"]).set_index("date")
    df = df[(df.index >= LO) & (df.index <= HI)]
    legs = [df["r0131"].to_numpy(float), df["c020"].to_numpy(float), df["c005"].to_numpy(float)]
    idx = df.index
    n = len(idx)

    base = legs[0]                                  # R0131 단독(리밸런스 없음, 비용 0)
    pb = perf(base)
    rng = np.random.default_rng(SEED)
    L: list[str] = []
    L.append(f"C099 세 다리 비중 격자  창 {idx[0].date()}~{idx[-1].date()}  n {n}  창 끝 {idx[-1].date()}")
    L.append(f"  기준 R0131 단독 {pb['cagr']*100:.2f}%/{pb['mdd']*100:.2f}%/{pb['calmar']:.4f}")
    L.append(f"  다리 단독: C020 {perf(legs[1])['cagr']*100:.2f}%/{perf(legs[1])['mdd']*100:.2f}%  "
             f"C005 {perf(legs[2])['cagr']*100:.2f}%/{perf(legs[2])['mdd']*100:.2f}%")

    # 자기검정 1: 단일 다리 격자 칸이 그 다리와 정확히 같아야 한다(비용 0 경로).
    for k, nm in ((0, "R0131"), (1, "C020"), (2, "C005")):
        w = [0.0, 0.0, 0.0]
        w[k] = 1.0
        x, _ = mix3(legs, w, h=1, cost_bp=0.0)
        L.append(f"  [자기검정 1] w=100%{nm} 배율1 항등 최대차 {float(np.abs(x - legs[k]).max()):.3e}")
    # 자기검정 2: 리밸런스 날이 아닌 날의 비용은 0
    x, tr = mix3(legs, PRIMARY)
    L.append(f"  [자기검정 2] 리밸런스 {int((tr > 0).sum())}회, 누적 거래량 {float(tr.sum()):.3f}단위, "
             f"누적 비용 {COST_BP/1e4*float(tr.sum())*100:.2f}%")

    cells = []
    for i in range(11):
        for j in range(11 - i):
            w1, w2 = round(i * STEP, 10), round(j * STEP, 10)
            w3 = round(1 - w1 - w2, 10)
            x, tr = mix3(legs, (w1, w2, w3))
            p = perf(x)
            half = n // 2
            cells.append(dict(w=[w1, w2, w3], **p,
                              d_cagr=p["cagr"] - pb["cagr"], d_mdd=p["mdd"] - pb["mdd"],
                              d_calmar=(p["calmar"] - pb["calmar"]) if not np.isnan(p["calmar"]) else np.nan,
                              traded=float(tr.sum()),
                              half_cagr=[cagr_of(x[:half]) - cagr_of(base[:half]),
                                         cagr_of(x[half:]) - cagr_of(base[half:])]))
    L.append(f"  칸 {len(cells)}개, 평균 거래량 {np.mean([c['traded'] for c in cells]):.3f}단위")

    dom = [c for c in cells
           if c["d_cagr"] >= -TOL and c["d_mdd"] >= -TOL
           and (c["d_cagr"] > TOL or c["d_mdd"] > TOL)]
    same = [c for c in cells if abs(c["d_cagr"]) <= TOL and abs(c["d_mdd"]) <= TOL]
    L.append(f"  지배 칸 {len(dom)}개, 동일 칸 {len(same)}개(단일 다리 3칸이 여기 든다)")

    prim = next(c for c in cells if all(abs(a - b) < 1e-9 for a, b in zip(c["w"], PRIMARY)))
    xp, _ = mix3(legs, PRIMARY)
    b_cagr = boot_paired(xp, base, cagr_of, rng)
    b_cal = boot_paired(xp, base, lambda z: perf(z)["calmar"] if perf(z)["mdd"] <= MDD_FLOOR else np.nan, rng)
    L.append(f"  주 칸 {PRIMARY}: {prim['cagr']*100:.2f}%/{prim['mdd']*100:.2f}%/{prim['calmar']:.4f}")
    L.append(f"    ΔCAGR {prim['d_cagr']*100:+.2f}%p  부트 5분위 {b_cagr['q05']*100:+.2f}%p  중앙 {b_cagr['q50']*100:+.2f}%p  p {b_cagr['p']:.4f}")
    L.append(f"    ΔMDD {prim['d_mdd']*100:+.2f}%p  ΔCalmar {prim['d_calmar']:+.4f}  부트 5분위 {b_cal['q05']:+.4f}  p {b_cal['p']:.4f}  MDE {b_cal['mde']:.4f}")
    L.append(f"    반쪽 ΔCAGR {prim['half_cagr'][0]*100:+.2f}%p / {prim['half_cagr'][1]*100:+.2f}%p")

    cond = dict(d_cagr=bool(prim["d_cagr"] >= -TOL), d_mdd=bool(prim["d_mdd"] >= -TOL),
                boot_q05=bool(b_cagr["q05"] >= -TOL), dom_count=bool(len(dom) >= 3),
                halves_ok=bool(any(c["half_cagr"][0] >= -TOL and c["half_cagr"][1] >= -TOL for c in dom)))
    verdict = "통과" if all(cond.values()) else "미달"
    if b_cal["mde"] > 0.30:
        L.append("  ΔCalmar MDE>0.30 이므로 Calmar 로는 판별 불가로 적는다(지배 판정은 CAGR·MDD 로 한다).")

    top_mdd = sorted(cells, key=lambda c: -c["mdd"])[:5]
    top_cagr = sorted(cells, key=lambda c: -c["cagr"])[:5]
    L.append("  MDD 낮은 순:")
    for c in top_mdd:
        L.append(f"    w={c['w']}  {c['cagr']*100:.2f}%/{c['mdd']*100:.2f}%/{c['calmar']:.4f}  "
                 f"ΔCAGR {c['d_cagr']*100:+.2f}%p ΔMDD {c['d_mdd']*100:+.2f}%p")
    L.append("  CAGR 높은 순:")
    for c in top_cagr:
        L.append(f"    w={c['w']}  {c['cagr']*100:.2f}%/{c['mdd']*100:.2f}%/{c['calmar']:.4f}  "
                 f"ΔCAGR {c['d_cagr']*100:+.2f}%p ΔMDD {c['d_mdd']*100:+.2f}%p")

    out = dict(experiment="C099", window=[str(idx[0].date()), str(idx[-1].date())], n=n,
               primary=list(PRIMARY), base=pb, legs=dict(c020=perf(legs[1]), c005=perf(legs[2])),
               cond=cond, verdict=verdict, cells=cells, n_dom=len(dom),
               boot_cagr=b_cagr, boot_calmar=b_cal, seed=SEED, block=BLOCK, nboot=NBOOT,
               trials=dict(before=506, after=507))
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    (HERE / "run.log").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L) + f"\n  판정 {verdict}  조건 {cond}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
