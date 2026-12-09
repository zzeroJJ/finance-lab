#!/usr/bin/env python3
"""q124 — 원자재 추세 책(COMT)을 C0와 섞으면 Calmar가 오른가.

사전등록: projects/quant/prereg.md §q124_com_trend_mix (22130e4).

f = SPGSCI 월말 가격 12개월 초과수익 − T-bill 12개월 수익 (연속)
z = f / (σ36 × √12), σ36 = SPGSCI 월수익 36개월 실현변동성(최소 24개월)
m = clip(1 + z, 0, 2), 다음 달 적용(MOC)
COMT = T-bill + m × (SPGSCI 일별 가격수익 − T-bill)
칸 = w × C0 + (1 − w) × COMT, w ∈ {0.70, 0.50, 0.30}, 배율 1.0
창 1988-01-04~2026-11-30, 비용 5bp, 조달 없음.
주 통계량 ΔCalmar = Calmar(칸) − Calmar(C0), 문턱 +0.030, p ≤ 0.10.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
sys.path.insert(0, str(REPO / "projects/quant/code"))
os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = "2026-11-30"
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402

LO, HI = "1988-01-04", "2026-11-30"
LO2 = "2004-01-02"
H1 = ("1988-01-04", "2007-12-31")
H2 = ("2008-01-01", "2026-11-30")
THR, ALPHA, NBOOT, BLOCK, SEED = 0.030, 0.10, 2000, 12, 20261209
WS = (0.70, 0.50, 0.30)
BP = 5.0


def metrics(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def boot_p(a: np.ndarray, b: np.ndarray, idx: pd.DatetimeIndex) -> float:
    """12개월 블록 부트스트랩. p(ΔCalmar ≤ 0)."""
    per = pd.PeriodIndex(idx, freq="M")
    order = np.unique(per)
    pos = {m: np.where(per == m)[0] for m in order}
    rng = np.random.default_rng(SEED)
    n = len(order)
    nb = int(np.ceil(n / BLOCK))
    fs = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n, nb)
        take = np.concatenate([order[s:s + BLOCK] for s in st])[:n]
        rows = np.concatenate([pos[m] for m in take])
        fs[i] = metrics(a[rows])[2] - metrics(b[rows])[2]
    return float((fs <= 0).mean())


def main() -> int:
    cal = pd.DatetimeIndex(A.CAL)
    sel = (cal >= LO) & (cal <= HI)
    idx = cal[sel]
    tb = A.R_TB.reindex(cal).fillna(0.0).to_numpy(float)[sel]

    # ---- C0 다리 (월 목표, MOC 집행, 비용 5bp) ----
    m, _ = A.monthly_view(0)
    TT = A.c0_targets(m)
    D = pd.DatetimeIndex(TT["D"].to_numpy())
    lab = pd.PeriodIndex(TT.index, freq="M")
    assets = pd.DataFrame({"SPX": A.R_SPX, "B10": A.R_B10})
    Tc = pd.DataFrame({"SPX": TT["S"].to_numpy(float), "B10": TT["B"].to_numpy(float)}, index=D)
    sim = A.simulate(assets, Tc, fin_mode="tb")
    c0 = sim["r"].reindex(cal).fillna(0.0).to_numpy(float)[sel]

    # ---- 기준선 B0(SPX TR 바이앤홀드) · B1(60/40) ----
    b0w = pd.DataFrame({"SPX": np.ones(len(D))}, index=D)
    b1w = pd.DataFrame({"SPX": np.full(len(D), 0.6), "B10": np.full(len(D), 0.4)}, index=D)
    b0 = A.simulate(assets, b0w, fin_mode="tb")["r"].reindex(cal).fillna(0.0).to_numpy(float)[sel]
    b1 = A.simulate(assets, b1w, fin_mode="tb")["r"].reindex(cal).fillna(0.0).to_numpy(float)[sel]

    # ---- 원자재 다리 COMT ----
    com_px = S.price("spgsci_yahoo_1d.csv")
    com_d = com_px.reindex(cal).ffill()
    com_ret = com_d.pct_change().fillna(0.0).to_numpy(float)[sel]

    # 신호 워밍업은 C0 창이 아니라 SPGSCI 자체 이력(1984-01~)으로 잡는다.
    cm = com_px.groupby(pd.PeriodIndex(com_px.index, freq="M")).last()
    cm.index = pd.PeriodIndex(cm.index, freq="M")
    tbi_all = (1.0 + A.R_TB).cumprod()
    tbm = tbi_all.groupby(pd.PeriodIndex(tbi_all.index, freq="M")).last()
    tb12 = tbm / tbm.shift(12) - 1.0
    f = cm / cm.shift(12) - 1.0 - tb12                      # 연속 f
    sig = cm.pct_change().rolling(36, min_periods=24).std() * np.sqrt(12.0)
    z = f / (sig * np.sqrt(12.0))
    w_sig = (1.0 + z).clip(0.0, 2.0)
    w_sig = w_sig.where(z.notna()).fillna(0.0)

    per = pd.PeriodIndex(idx, freq="M")
    w_m = w_sig.shift(1)                                    # 결정일 t 신호는 t+1월에 적용
    w_d = w_m.reindex(per).ffill().fillna(0.0)
    w_day = pd.Series(w_d.to_numpy(float), index=idx)
    turn = w_day.diff().abs().fillna(w_day.abs())
    comt = tb + w_day.to_numpy(float) * (com_ret - tb) - turn.to_numpy(float) * BP / 1e4

    # 선물 콜ateral 수익을 더한 robustness 변형(판정 안 함)
    comt_fut = tb + w_day.to_numpy(float) * com_ret - turn.to_numpy(float) * BP / 1e4

    mc, mm_, mcal = metrics(c0)
    res = {}
    for w in WS:
        r = w * c0 + (1.0 - w) * comt
        cagr, mdd, calmar = metrics(r)
        p = boot_p(r, c0, idx)
        i1 = (idx >= H1[0]) & (idx <= H1[1])
        i2 = (idx >= H2[0]) & (idx <= H2[1])
        h1 = metrics(r[i1])[2] - metrics(c0[i1])[2]
        h2 = metrics(r[i2])[2] - metrics(c0[i2])[2]
        fcal = calmar - mcal
        dmdd = mdd - mm_
        ok = (fcal >= THR) and (p <= ALPHA) and (dmdd >= 0.0) \
            and (np.sign(h1) == np.sign(h2)) and ((cagr - mc) >= -0.50)
        # 보조 창(robustness, 판정 안 함)
        j = idx >= LO2
        c2, m2, cal2 = metrics(r[j])
        b2c, b2m, b2cal = metrics(c0[j])
        rf = w * c0 + (1.0 - w) * comt_fut
        cf, mf, calf = metrics(rf)
        res["w%.2f" % w] = {
            "w": w, "cagr": round(cagr, 2), "mdd": round(mdd, 2), "calmar": round(calmar, 3),
            "dcagr": round(cagr - mc, 2), "dmdd": round(dmdd, 2), "dfcal": round(fcal, 3),
            "p": round(p, 3), "h1": round(h1, 3), "h2": round(h2, 3),
            "exposure_mean": round(float(w_day.mean()), 3),
            "pass": bool(ok),
            "aux_2004": {"cagr": round(c2, 2), "mdd": round(m2, 2), "calmar": round(cal2, 3),
                         "dcagr": round(c2 - b2c, 2), "dmdd": round(m2 - b2m, 2),
                         "dfcal": round(cal2 - b2cal, 3),
                         "cagr_fut": round(cf, 2), "mdd_fut": round(mf, 2), "calmar_fut": round(calf, 3)},
        }

    # 진단(판정 무관)
    eq_c = np.cumprod(1.0 + comt)
    dd_c = eq_c / np.maximum.accumulate(eq_c) - 1.0
    tr = int(dd_c.argmin())
    pk = int(eq_c[:tr].argmax())
    w_mo = w_m.reindex(per).ffill().fillna(0.0)
    diag = {
        "corr_C0_COMT_daily": round(float(np.corrcoef(c0, comt)[0, 1]), 3),
        "months_m_zero": round(float((w_mo == 0).mean()), 3),
        "COMT_mdd_peak": str(idx[pk].date()), "COMT_mdd_trough": str(idx[tr].date()),
        "COMT_turn_annual": round(float(turn.sum() / (len(idx) / 252.0)), 2),
    }

    base = {
        "C0": {"cagr": round(mc, 2), "mdd": round(mm_, 2), "calmar": round(mcal, 3)},
        "B0": dict(zip(("cagr", "mdd", "calmar"), (round(x, 2) for x in metrics(b0)))),
        "B1": dict(zip(("cagr", "mdd", "calmar"), (round(x, 2) for x in metrics(b1)))),
        "COMT": dict(zip(("cagr", "mdd", "calmar"), (round(x, 2) for x in metrics(comt)))),
    }
    j = idx >= LO2
    base["aux_2004"] = {"C0": dict(zip(("cagr", "mdd", "calmar"), (round(x, 2) for x in metrics(c0[j])))),
                        "B0": dict(zip(("cagr", "mdd", "calmar"), (round(x, 2) for x in metrics(b0[j])))),
                        "B1": dict(zip(("cagr", "mdd", "calmar"), (round(x, 2) for x in metrics(b1[j])))),
                        "COMT": dict(zip(("cagr", "mdd", "calmar"), (round(x, 2) for x in metrics(comt[j]))))}

    # 보드 곡선(2004 창) 대조
    bd = pd.read_csv(REPO / "projects/quant/knowledge/board/equity_daily.csv",
                     parse_dates=["date"]).set_index("date").loc[LO2:HI]
    board = {}
    for c in ("B0", "B1", "C0", "EQ3T", "LB1"):
        rr = bd[c].pct_change().fillna(0.0).to_numpy(float)
        cg, md, cm = metrics(rr)
        board[c] = {"cagr": round(cg, 2), "mdd": round(md, 2), "calmar": round(cm, 3)}

    out = {
        "window": [LO, HI], "days": int(len(idx)), "n": len(WS), "cost_bps": BP,
        "thr_fcal": THR, "alpha": ALPHA, "nboot": NBOOT, "block": BLOCK, "seed": SEED,
        "data": {"com": "spgsci_yahoo_1d.csv (1984-01-03~2026-12-07, 가격지수)",
                 "sig_first": str(w_sig.index[0]) if len(w_sig) else None,
                 "sig_valid_from": str(w_sig[w_sig > 0].index[0]) if (w_sig > 0).any() else None,
                 "sig_window": [str(w_sig.index[0]), str(w_sig.index[-1])],
                 "m_mean": round(float(w_day.mean()), 3), "m_min": round(float(w_day.min()), 3),
                 "m_max": round(float(w_day.max()), 3)},
        "base": base, "diagnostics": diag, "results": res, "board_2004": board,
        "verdict": "채택" if any(v["pass"] for v in res.values()) else "미달",
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    print("창 %s ~ %s %d행 (MOC, 비용 %dbp)" % (LO, HI, len(idx), int(BP)))
    print("원자재 신호 첫 유효 %s, m 평균 %.3f (최소 %.2f 최대 %.2f)" %
          (out["data"]["sig_valid_from"], out["data"]["m_mean"], out["data"]["m_min"], out["data"]["m_max"]))
    print("기준 C0  CAGR %.2f  MDD %.2f  Calmar %.3f" % (mc, mm_, mcal))
    print("B0 %.2f/%.2f  B1 %.2f/%.2f  COMT %.2f/%.2f/%.3f" %
          (base["B0"]["cagr"], base["B0"]["mdd"], base["B1"]["cagr"], base["B1"]["mdd"],
           base["COMT"]["cagr"], base["COMT"]["mdd"], base["COMT"]["calmar"]))
    print("%-8s %7s %7s %7s %6s %6s %6s %5s %6s %6s  %s" %
          ("칸", "CAGR", "MDD", "Calmar", "ΔCAGR", "ΔCalmar", "ΔMDD", "p", "앞", "뒤", "판정"))
    for k, v in res.items():
        print("%-8s %7.2f %7.2f %7.3f %+6.2f %+6.3f %+6.2f %5.3f %+6.3f %+6.3f  %s" %
              (k, v["cagr"], v["mdd"], v["calmar"], v["dcagr"], v["dfcal"], v["dmdd"], v["p"],
               v["h1"], v["h2"], "채택" if v["pass"] else "미달"))
    print("진단:", diag)
    print("보드 2004 창:", board)
    print("판정:", out["verdict"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
