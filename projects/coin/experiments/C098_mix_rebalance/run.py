#!/usr/bin/env python3
"""C098 — 혼합의 리밸런스 주기·비용 장부.

사전등록 projects/coin/prereg.md §C098 (커밋 3d0cfe3).
주 판정 h=21·5bp/단위: (0.5·R0131+0.5·C005) − R0131 단독
  ΔCalmar >= 0.15, p < .10, 반쪽 둘 다 > 0, ΔMDD >= 0, 연 비용 끌림 < 0.30%p.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ENG = Path("/home/rakazo/tmp/cf_v8/coin-frontier")
RAW = ENG / "cache" / "raw"
COMP = ENG / "cache" / "computed"
C092 = ROOT / "projects" / "coin" / "experiments" / "C092_three_way"
BATCH = ROOT / "projects" / "coin" / "experiments" / "batch_20261207" / "run.py"

LO, HI = "2020-04-24", "2026-12-09"
ANN = 365.25
H_GRID = (1, 5, 21, 63)
H_MAIN = 21
COST_BP = 5.0
DRAG_MAX = 0.0030
SEED, BLOCK, NBOOT = 20261211, 20, 5000
DTHR, PTHR = 0.15, 0.10
MDD_FLOOR = -1e-4


def load_mod(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


B = load_mod(BATCH, "batch_run")
B.END = pd.Timestamp(HI)


def perf(r) -> dict:
    r = pd.Series(r).dropna()
    eq = (1 + r).cumprod()
    mdd = float((eq / eq.cummax() - 1).min())
    years = (r.index[-1] - r.index[0]).days / ANN
    cagr = float(eq.iloc[-1] ** (1 / years) - 1)
    return dict(cagr=cagr, mdd=mdd, calmar=cagr / abs(mdd), n=int(len(r)),
                start=str(r.index[0].date()), end=str(r.index[-1].date()),
                vol=float(r.std(ddof=1) * np.sqrt(ANN)))


def _calmar(x):
    eq = np.cumprod(1 + x)
    mdd = float((eq / np.maximum.accumulate(eq) - 1).min())
    if mdd > MDD_FLOOR:
        return np.nan
    return float(eq[-1] ** (ANN / len(x)) - 1) / abs(mdd)


def boot(a, b):
    rng = np.random.default_rng(SEED)
    n = len(a)
    nb = int(np.ceil(n / BLOCK))
    d = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n, nb)
        idx = np.concatenate([(s + np.arange(BLOCK)) % n for s in st])[:n]
        d[i] = _calmar(a[idx]) - _calmar(b[idx])
    ok = ~np.isnan(d)
    return dict(p=float((d[ok] <= 0).mean()), mean=float(np.nanmean(d)),
                sd=float(np.nanstd(d, ddof=1)), mde=float(2.8 * np.nanstd(d, ddof=1)),
                n_nan=int((~ok).sum()))


def mix_path(r1: pd.Series, r2: pd.Series, h: int | None, cost_bp: float):
    """리밸런스 주기 h(거래일). h=None 이면 완전 드리프트(무리밸런스).

    반환: (혼합 일별 수익, 그날 물린 비용, 거래량).
    """
    x1 = r1.to_numpy(float)
    x2 = r2.to_numpy(float)
    n = len(x1)
    out = np.empty(n)
    costs = np.zeros(n)
    trades = np.zeros(n)
    w = np.array([0.5, 0.5])
    for t in range(n):
        rp = w[0] * x1[t] + w[1] * x2[t]
        # 하루 수익 반영 뒤 표류한 비중
        wd = w * (1 + np.array([x1[t], x2[t]])) / (1 + rp)
        rebal = (h is not None) and (t > 0) and (t % h == 0)
        if rebal:
            trade = 0.5 * (abs(0.5 - wd[0]) + abs(0.5 - wd[1]))
            c = cost_bp / 1e4 * trade
            rp -= c
            costs[t] = c
            trades[t] = trade
            w = np.array([0.5, 0.5])
        else:
            w = wd
        out[t] = rp
    return (pd.Series(out, index=r1.index), pd.Series(costs, index=r1.index),
            pd.Series(trades, index=r1.index))


def main() -> int:
    L: list[str] = []
    r13 = pd.read_csv(COMP / "r0131_daily.csv", parse_dates=["date"], index_col="date").iloc[:, 0].astype(float).dropna()
    c005 = pd.read_csv(C092 / "book_daily.csv", parse_dates=["date"]).set_index("date")["c005"].astype(float)

    c = B.load_close("spot_btcusdt_binance_1d.csv")
    m = B.diff_gate(c.index).astype(float)
    held = (B.w29(c) * np.where(m > 0, 1.0, 0.5)).shift(1)
    _, Wd = B.sleeve_rebuild(neutral=True)
    gross_slv = Wd.abs().sum(axis=1)

    d = pd.read_csv(RAW / "cash_DTB3.csv")
    d.columns = ["date", "dtb3"]
    d["date"] = pd.to_datetime(d["date"])
    rate = (d.set_index("date")["dtb3"].astype(float) / 100 / ANN).ffill()

    cash_all = (1 - (0.8 * held.reindex(r13.index).ffill().fillna(0.0)
                     + 0.2 * gross_slv.reindex(r13.index).ffill().fillna(0.0))).clip(0, 1)
    y_all = rate.reindex(r13.index).ffill().fillna(0.0)

    idx = r13.index.intersection(c005.index)
    idx = idx[(idx >= LO) & (idx <= HI)]
    a = r13.reindex(idx)
    c3 = c005.reindex(idx)
    credit = (cash_all.reindex(idx) * y_all.reindex(idx))

    core = a + credit                      # C096·C097 과 같은 회계
    p_core = perf(core)

    L.append(f"C098 혼합 리밸런스 주기·비용 장부  창 {idx[0].date()}~{idx[-1].date()}  n {len(idx)}  창 끝 {idx[-1].date()}")
    L.append(f"  코어 단독 {p_core['cagr']*100:.2f}%/{p_core['mdd']*100:.2f}%/{p_core['calmar']:.4f}  (C097 공표 51.59/-19.78/2.6083)")

    # 자기검정 1: h=1·비용 0 이면 C097 κ=0 공표 재현
    m0, _, _ = mix_path(core, c3, 1, 0.0)
    p_m0 = perf(m0)
    sc1 = abs(p_m0["calmar"] - 3.8084571228002324) < 5e-4
    L.append(f"  [자기검정 1] h=1 비용 0 혼합 {p_m0['cagr']*100:.2f}%/{p_m0['mdd']*100:.2f}%/{p_m0['calmar']:.4f}"
             f"  (C097 κ=0 캐리 혼합 31.35/-8.23/3.8085)  일치 {sc1}")
    rm1, rc1, rt1 = mix_path(core, c3, 1, COST_BP)
    sc2 = abs(rc1.sum() - COST_BP / 1e4 * rt1.sum()) < 1e-15 and abs(rt1.sum() - 5.0700) < 0.05
    L.append(f"  [자기검정 2] h=1·5bp 누적비용 {rc1.sum():.8f} 대 5bp×회전 {COST_BP/1e4*rt1.sum():.8f}  회전 {rt1.sum():.4f}  일치 {sc2}")

    half_at = idx[len(idx) // 2]
    rows = {}
    cells = []
    for h in H_GRID:
        rm, rc, rt = mix_path(core, c3, h, COST_BP)
        p = perf(rm)
        years = (idx[-1] - idx[0]).days / ANN
        drag = float(rc.sum()) / years
        cells.append(dict(h=h, perf=p, drag=drag, turnover=float(rt.sum()),
                          n_reb=int((rt > 0).sum())))
        rows[f"h{h}"] = rm
    rm_d, _, _ = mix_path(core, c3, None, 0.0)
    cells.append(dict(h=None, perf=perf(rm_d), drag=0.0, turnover=0.0, n_reb=0))

    L.append("  주기별 (5bp/단위)")
    for k in cells:
        tag = "드리프트" if k["h"] is None else f"h={k['h']:>2}"
        L.append(f"    {tag:>8}  {k['perf']['cagr']*100:6.2f}%/{k['perf']['mdd']*100:7.2f}%/{k['perf']['calmar']:6.4f}"
                 f"  ΔCalmar {k['perf']['calmar']-p_core['calmar']:+.4f}"
                 f"  ΔMDD {(abs(p_core['mdd'])-abs(k['perf']['mdd']))*100:+.2f}%p"
                 f"  비용끌림 {k['drag']*100:.3f}%p/년  회전 {k['turnover']:.2f}  리밸 {k['n_reb']}")

    main_cell = next(k for k in cells if k["h"] == H_MAIN)
    rm = rows[f"h{H_MAIN}"]
    bst = boot(rm.to_numpy(float), core.to_numpy(float))

    halves = {}
    for nm, sl in (("앞", idx <= half_at), ("뒤", idx > half_at)):
        pp = perf(rm[sl])
        pc = perf(core[sl])
        halves[nm] = dict(mix=pp, core=pc, dcal=pp["calmar"] - pc["calmar"],
                          dcagr=pp["cagr"] - pc["cagr"])
        _w = idx[sl]
        L.append(f"  반쪽 {nm} {str(_w[0].date())}~{str(_w[-1].date())}"
                 f"  혼합 {pp['cagr']*100:.2f}%/{pp['mdd']*100:.2f}%/{pp['calmar']:.4f}"
                 f"  코어 {pc['cagr']*100:.2f}%/{pc['mdd']*100:.2f}%/{pc['calmar']:.4f}"
                 f"  ΔCalmar {pp['calmar']-pc['calmar']:+.4f}")

    dcal = main_cell["perf"]["calmar"] - p_core["calmar"]
    dcagr = main_cell["perf"]["cagr"] - p_core["cagr"]
    dmdd = abs(p_core["mdd"]) - abs(main_cell["perf"]["mdd"])
    conds = {
        "dcal_ge": dcal >= DTHR,
        "p_lt": bst["p"] < PTHR,
        "halves_pos": all(halves[n]["dcal"] > 0 for n in halves),
        "dmdd_ge": dmdd >= 0,
        "drag_lt": main_cell["drag"] < DRAG_MAX,
    }
    verdict = "통과" if all(conds.values()) else "미달"

    L.append(f"  주 칸 h={H_MAIN}: 혼합 {main_cell['perf']['cagr']*100:.2f}%/{main_cell['perf']['mdd']*100:.2f}%/{main_cell['perf']['calmar']:.4f}"
             f"  코어 {p_core['cagr']*100:.2f}%/{p_core['mdd']*100:.2f}%/{p_core['calmar']:.4f}")
    L.append(f"  ΔCalmar {dcal:+.4f}  ΔCAGR {dcagr*100:+.2f}%p  ΔMDD {dmdd*100:+.2f}%p"
             f"  p {bst['p']:.4f}  MDE {bst['mde']:.4f}  SD {bst['sd']:.4f}  nan {bst['n_nan']}")
    L.append(f"  비용 끌림 {main_cell['drag']*100:.3f}%p/년 (문턱 0.30)  회전 {main_cell['turnover']:.2f}  리밸 {main_cell['n_reb']}회")
    L.append(f"  조건: {conds}  → {verdict}")

    out = dict(
        experiment="C098", title="혼합의 리밸런스 주기·비용 장부",
        window=dict(start=str(idx[0].date()), end=str(idx[-1].date()), n=int(len(idx))),
        prereg="3d0cfe3", cost_bp=COST_BP, h_main=H_MAIN,
        core=dict(cagr=p_core["cagr"], mdd=p_core["mdd"], calmar=p_core["calmar"]),
        main=dict(**main_cell["perf"], drag=main_cell["drag"], turnover=main_cell["turnover"],
                  n_reb=main_cell["n_reb"], dcal=dcal, dcagr=dcagr, dmdd=dmdd, **bst),
        cells=[{**k, "perf": k["perf"]} for k in cells],
        halves={n: dict(dcal=halves[n]["dcal"], dcagr=halves[n]["dcagr"]) for n in halves},
        conds=conds, verdict=verdict,
        selfcheck_h1_cost0=dict(cagr=p_m0["cagr"], mdd=p_m0["mdd"], calmar=p_m0["calmar"],
                               calmar_match=bool(sc1)),
        selfcheck_cost_def=dict(cost_sum=float(rc1.sum()), turnover=float(rt1.sum()),
                                match=bool(sc2)),
    )
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    (HERE / "run.log").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
