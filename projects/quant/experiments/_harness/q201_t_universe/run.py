#!/usr/bin/env python3
"""q201 — T 다리 시장을 5개에서 24개로 늘리면 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q201_t_universe.
닫힌 축(q173: 은·천연가스·FX 5쌍)의 미시험 조각인 국가 주식 ETF 19개를 더한다.
A(5개)와 B(24개)를 같은 코드로 다시 계산해 비교한다.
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
os.environ["C0_END"] = "2026-11-30"

import sleeves as S  # noqa: E402
import c0_lib as A  # noqa: E402

LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
THR, ALPHA, NBOOT, BLOCK, SEED = 0.020, 0.10, 2000, 12, 20261209
VOL_K_TGT, VOL_K_CAP, SPREAD, TARGET_LONG = 0.08, 3.0, 0.02, 2.0
RAW = REPO / "data/raw"
CTR = RAW / "country_etf_20261210"
CODES = ["EWA", "EWC", "EWD", "EWG", "EWH", "EWI", "EWJ", "EWL", "EWM", "EWN",
         "EWO", "EWP", "EWQ", "EWS", "EWT", "EWU", "EWW", "EWY", "EWZ"]


def metrics(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def boot_p(a: np.ndarray, b: np.ndarray, idx: pd.DatetimeIndex) -> float:
    per = pd.PeriodIndex(idx, freq="M")
    order = np.unique(per)
    rng = np.random.default_rng(SEED)
    n, nb = len(order), int(np.ceil(len(order) / BLOCK))
    dif = a - b
    fs = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n - BLOCK + 1, nb)
        take = np.concatenate([order[s:s + BLOCK] for s in st])[:n]
        fs[i] = float(np.sum([dif[per == m].sum() for m in take]))
    lo_, hi_ = np.percentile(fs, [5, 95])
    return float(min((fs <= 0).mean(), (fs >= 0).mean()) * 2.0) if lo_ * hi_ > 0 else 1.0


def panel() -> tuple[pd.DatetimeIndex, pd.DataFrame, pd.Series]:
    cal = pd.DatetimeIndex(A.CAL)
    d = pd.DataFrame(index=cal)
    d["SPX"] = pd.Series(np.asarray(A.R_SPX, float), index=cal)
    d["B10"] = pd.Series(np.asarray(A.R_B10, float), index=cal)
    d["GOLD"] = pd.Series(np.asarray(A.gold_d, float), index=cal).pct_change()
    d["COM"] = S.price("spgsci_yahoo_1d.csv").reindex(cal).pct_change()
    d["USD"] = S.price("dxy_yahoo_1d.csv").reindex(cal).pct_change()
    for c in CODES:
        px = pd.read_csv(CTR / (c + ".csv"), parse_dates=["date"]).set_index("date")["adjclose"]
        d[c] = px.reindex(cal).ffill().pct_change()
    tb = pd.Series(np.asarray(A.R_TB, float), index=cal) / 252.0
    return cal, d.fillna(0.0), tb


def book(cal, R, tb, universe):
    """월말 신호 -> 다음 달 일별 적용. 반환: 일별 책 수익, 롱 노출."""
    per = pd.PeriodIndex(cal, freq="M")
    mret = (1.0 + R).groupby(per).prod() - 1.0
    mtb = (1.0 + tb).groupby(per).prod() - 1.0
    ex = mret.sub(mtb, axis=0)
    sig = sum(np.sign(ex.shift(h)) for h in (1, 3, 12)) / 3.0
    inv = 1.0 / ex[universe].rolling(12, min_periods=12).std()
    w = (sig[universe] * inv)
    w = w.div(inv.sum(axis=1), axis=0).fillna(0.0)
    wm = w.shift(1)                                    # 1개월 지연
    # 일별 T 초과수익
    wd = wm.reindex(per).ffill().fillna(0.0)
    wd.index = cal
    tex = (R[universe] - tb.to_numpy()[:, None]).mul(wd.to_numpy(), axis=1).sum(axis=1)
    tex_m = (1.0 + tex).groupby(per).prod() - 1.0
    vol36 = tex_m.rolling(36, min_periods=24).std() * np.sqrt(12.0)
    k = (VOL_K_TGT / vol36).clip(upper=VOL_K_CAP).shift(1)
    kd = k.reindex(per).ffill().fillna(1.0)
    kd.index = cal
    T = tb.to_numpy() + kd.to_numpy() * tex.to_numpy()
    return T, kd, wd


def main() -> int:
    cal, R, tb = panel()
    m = (cal >= LO) & (cal <= HI)
    idx = cal[m]
    R, tb = R.loc[idx], tb.loc[idx]

    # C0 일별 수익: 보드 곡선에서 되돌린다(같은 엔진, 검증된 값).
    board = pd.read_csv(REPO / "projects/quant/knowledge/board/equity_daily.csv",
                        parse_dates=["date"]).set_index("date")
    rC0 = board["C0"].pct_change().reindex(idx).fillna(0.0).to_numpy(float)

    out = {"window": [LO, HI], "days": int(len(idx)), "books": {}}
    res = {}
    for name, uni in (("A5", ["SPX", "B10", "GOLD", "COM", "USD"]),
                      ("B24", ["SPX", "B10", "GOLD", "COM", "USD"] + CODES)):
        T, kd, wd = book(idx, R, tb, uni)
        longT = wd.abs().sum(axis=1).to_numpy() * kd.to_numpy()
        long_mix = 0.5 * 1.0 + 0.5 * longT
        L = TARGET_LONG / float(np.mean(long_mix))
        r = L * (0.5 * rC0 + 0.5 * T) - (L - 1.0) * (tb.to_numpy() + SPREAD / 252.0)
        cg, md, cm = metrics(r)
        res[name] = (r, (cg, md, cm))
        out["books"][name] = {"n_assets": len(uni), "lev": round(L, 3),
                              "cagr": round(cg, 2), "mdd": round(md, 2), "calmar": round(cm, 3),
                              "k_mean": round(float(kd.mean()), 2),
                              "long_mean": round(float(np.mean(long_mix * L)), 2)}

    rb, mb = res["A5"]
    rn, mn = res["B24"]
    p = boot_p(rn, rb, idx)
    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    h1 = metrics(rn[i1])[2] - metrics(rb[i1])[2]
    h2 = metrics(rn[i2])[2] - metrics(rb[i2])[2]
    fcal = mn[2] - mb[2]
    ok = (fcal >= THR) and (p <= ALPHA) and (mn[1] >= mb[1]) and (h1 > 0) and (h2 > 0)
    out.update({"dcalmar": round(fcal, 3), "dcagr": round(mn[0] - mb[0], 2),
                "dmdd": round(mn[1] - mb[1], 2), "p": round(p, 4),
                "h1": round(h1, 3), "h2": round(h2, 3), "verdict": "채택" if ok else "미달"})
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
