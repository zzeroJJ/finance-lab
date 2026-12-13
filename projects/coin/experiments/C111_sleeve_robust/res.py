#!/usr/bin/env python3
"""C111 알트 슬리브 견고성 측정.

사전등록 projects/coin/prereg.md §C111 (커밋 57c2208).
f = 100 × (상위 10일 누적 로그수익 합 ÷ 전체 누적 로그수익 합), 슬리브 단독.
판정: T1 f<=60.00, T2 상위3종목 제외 CAGR >= 원의 0.50배, T3 반쪽 둘 다 CAGR>=15.00%,
      T4 부트 20일·5,000회 P(CAGR<=0) < .05 — 넷 다면 분산, 하나라도 어기면 집중.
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
ENG = ROOT / "projects" / "coin" / "code" / "v8"
sys.path.insert(0, str(ENG))
import config as C          # noqa: E402
import sleeve as S          # noqa: E402

spec = importlib.util.spec_from_file_location(
    "c100run", ROOT / "projects" / "coin" / "experiments" / "C100_sleeve_taper" / "run.py")
c100 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c100)

SEED = 20261214
NBOOT = 5000
BLOCK = 20
LO, HI = "2020-01-01", "2026-12-12"
T1, T2R, T3, T4 = 60.00, 0.50, 0.15, 0.05


def perf(r):
    r = pd.Series(r).dropna().astype(float)
    eq = (1 + r).cumprod()
    years = len(r) / C.ANN
    cagr = float(eq.iloc[-1] ** (1 / years) - 1)
    mdd = float((eq / eq.cummax() - 1).min())
    return dict(cagr=cagr, mdd=mdd, calmar=cagr / abs(mdd) if mdd else float("nan"),
                n=int(len(r)), start=str(r.index[0].date()), end=str(r.index[-1].date()))


def boot_zero(r, block, nboot=NBOOT, seed=SEED):
    rng = np.random.default_rng(seed)
    x = r.values.astype(float)
    n = len(x)
    nb = int(np.ceil(n / block))
    st = rng.integers(0, n, size=(nboot, nb))
    out = np.empty(nboot)
    for i in range(nboot):
        idx = (st[i][:, None] + np.arange(block)[None, :]).ravel() % n
        eq = np.cumprod(1 + x[idx[:n]])
        out[i] = eq[-1] ** (C.ANN / n) - 1
    return dict(p_zero=float((out <= 0).mean()), q05=float(np.quantile(out, 0.05)),
                median=float(np.median(out)), q95=float(np.quantile(out, 0.95)),
                block=block, nboot=nboot, seed=seed)


def main():
    L = []
    P = S.panels()
    n = C.N_SLEEVE

    base, Wb, kb, _, _ = c100.sleeve_taper(P, n, float("inf"))
    ref, _, _ = S.sleeve(P, n, 60)

    idx = pd.date_range(LO, HI)
    r = base.reindex(idx).dropna()
    refc = ref.reindex(r.index).dropna()
    common = r.index.intersection(refc.index)
    r, refc = r.loc[common], refc.loc[common]
    sc1 = float(np.abs(r.values - refc.values).max())

    c, target, held, core = S.core_series()
    ri = pd.read_csv(ENG / "cache" / "computed" / "r0131_daily.csv", parse_dates=["date"], index_col="date")["0"]
    mix = C.W_CORE * core.reindex(ri.index).fillna(0) + C.W_SLEEVE * r.reindex(ri.index).fillna(0)
    sc2 = float(np.abs(mix.values - ri.values).max())

    pb = perf(r)
    logr = np.log1p(r)
    tot = float(logr.sum())
    top = {k: float(logr.nlargest(k).sum()) for k in (5, 10, 20)}
    f = 100 * top[10] / tot
    sc3 = float(abs(top[10] + float(logr.sum() - logr.nlargest(10).sum()) - tot))

    ret = P["close"].pct_change(fill_method=None)
    contrib = (Wb.shift().reindex(r.index).fillna(0) * ret.reindex(r.index).fillna(0)).sum()
    contrib = contrib.sort_values(ascending=False)
    top3 = list(contrib.index[:3])

    P2 = dict(P)
    close2 = P["close"].copy()
    close2[top3] = np.nan
    P2["close"] = close2
    ex, _, _, _, _ = c100.sleeve_taper(P2, n, float("inf"))
    exr = ex.reindex(r.index).dropna()
    common2 = r.index.intersection(exr.index)
    exr = exr.loc[common2]
    pe = perf(exr)
    ratio = pe["cagr"] / pb["cagr"]

    mid = r.index[len(r) // 2]
    h1, h2 = r.index < mid, r.index >= mid
    p1, p2 = perf(r[h1]), perf(r[h2])

    b20 = boot_zero(r, 20)
    b10 = boot_zero(r, 10)
    b40 = boot_zero(r, 40)

    shift = 60
    alt1 = r.index[len(r) // 2 - shift]
    alt2 = r.index[len(r) // 2 + shift]
    hp = {}
    for name, cut in (("mid-60", alt1), ("mid+60", alt2)):
        a = r.index < cut
        hp[name] = (float(perf(r[a])["cagr"]), float(perf(r[~a])["cagr"]))

    rho1 = float(pd.Series(r).autocorr(1))

    cond = dict(T1=bool(f <= T1), T2=bool(ratio >= T2R),
                T3=bool(p1["cagr"] >= T3 and p2["cagr"] >= T3),
                T4=bool(b20["p_zero"] < T4))
    verdict = "분산" if all(cond.values()) else "집중"

    L.append(f"C111 알트 슬리브 견고성  창 {r.index[0].date()}~{r.index[-1].date()}  n {len(r)}  창 끝 {r.index[-1].date()}")
    L.append(f"  [자기검정 1] θ=∞ 대 sleeve.py 최대차 {sc1:.3e}")
    L.append(f"  [자기검정 2] 0.8코어+0.2슬리브 대 r0131_daily.csv 최대차 {sc2:.3e}")
    L.append(f"  [자기검정 3] 상위10일+나머지−전체 {sc3:.3e}")
    L.append("")
    L.append(f"  원 슬리브  CAGR {pb['cagr']*100:.2f}%  MDD {pb['mdd']*100:.2f}%  Calmar {pb['calmar']:.4f}")
    L.append(f"  f(상위10일 몫) {f:.2f}%   상위5일 {100*top[5]/tot:.2f}%   상위20일 {100*top[20]/tot:.2f}%")
    L.append(f"  상위3종목 {top3}  기여 {[round(float(contrib[k]), 3) for k in top3]}")
    L.append(f"  제외 슬리브 CAGR {pe['cagr']*100:.2f}%  MDD {pe['mdd']*100:.2f}%  Calmar {pe['calmar']:.4f}  비율 {ratio:.4f}")
    L.append(f"  반쪽 {p1['cagr']*100:.2f}% ({r.index[0].date()}~{mid.date()}) / {p2['cagr']*100:.2f}% ({mid.date()}~{r.index[-1].date()})")
    L.append(f"  부트20 P(CAGR<=0) {b20['p_zero']:.4f}  5% {b20['q05']*100:.2f}%  중앙 {b20['median']*100:.2f}%  95% {b20['q95']*100:.2f}%")
    L.append(f"  민감도 블록10 {b10['p_zero']:.4f}/{b10['q05']*100:.2f}%  블록40 {b40['p_zero']:.4f}/{b40['q05']*100:.2f}%")
    L.append(f"  민감도 반쪽 {hp}")
    L.append(f"  rho1 {rho1:+.4f}")
    L.append(f"  조건 {cond}")
    L.append(f"  판정 {verdict}")

    out = dict(experiment="C111", lo=LO, hi=HI, n=int(len(r)),
               end=str(r.index[-1].date()), base=pb, f_pct=float(f),
               top_share_pct={str(k): 100 * v / tot for k, v in top.items()},
               top_contributors={k: float(contrib[k]) for k in top3},
               excluded=dict(perf=pe, cagr_ratio=float(ratio), names=top3, n=int(len(exr))),
               halves=dict(mid=str(mid.date()), first=p1, second=p2, alt=hp),
               boot=dict(b20=b20, b10=b10, b40=b40), rho1=rho1,
               thresholds=dict(T1=T1, T2_ratio=T2R, T3=T3, T4=T4),
               cond=cond, verdict=verdict,
               selfcheck=dict(sleeve=sc1, r0131=sc2, identity=sc3),
               trial=517, trial_change=0)
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    (HERE / "run.log").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
