#!/usr/bin/env python3
"""q128 — LB1이 월말 결정일 하루에 걸려 있는가.

사전등록: projects/quant/prereg.md §q128_month_offset (커밋 dd97564).
결정일 D_k = 월말 + k 거래일, k ∈ {−5, −2, 0, +2, +5}.
규칙은 보드 사양 그대로: LB1 = 1.64 × (0.5 C0 + 0.5 T′), T′ = T-bill + k_T (T − T-bill),
k_T = clip(0.08/σ36, 0, 3), 조달 T-bill + 2.0%/yr, 혼합 회전 5bp, MOC.
창 2004-01-02~2026-11-30.

12개월 변동성은 결정일까지 일별 252일 표준편차로 잰다(오프셋 중립 정의).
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

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402

LO, HI = "2004-01-02", "2026-11-30"
KSET = tuple(int(x) for x in os.environ.get("Q128_K", "-5,-2,0,2,5").split(","))
LEV, VOL_K_TGT, VOL_K_CAP, SPREAD = 1.64, 0.08, 3.0, 0.02
BPS = float(os.environ.get("Q128_BPS", "5.0"))
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")


def main() -> int:
    A.COST_BPS = 0.0
    cal = pd.DatetimeIndex(A.CAL)
    tb = pd.Series(np.asarray(A.R_TB, float), index=cal).fillna(0.0)
    r_spx = pd.Series(np.asarray(A.R_SPX, float), index=cal).fillna(0.0)
    r_b10 = pd.Series(np.asarray(A.R_B10, float), index=cal).fillna(0.0)
    spx_px = pd.Series(np.asarray(A.spxt_d, float), index=cal).ffill()
    b10_px = (1.0 + r_b10).cumprod()
    tb_px = (1.0 + tb).cumprod()
    gold_px = pd.Series(np.asarray(A.gold_d, float), index=cal).ffill()
    com_px = S.price("spgsci_yahoo_1d.csv").reindex(cal).ffill()
    usd_px = S.price("dxy_yahoo_1d.csv").reindex(cal).ffill()

    px = {"SPX": spx_px, "BOND": b10_px, "GOLD": gold_px, "COM": com_px, "USD": usd_px, "TB": tb_px}
    rd = {"SPX": r_spx, "BOND": r_b10, "GOLD": gold_px.pct_change().fillna(0.0),
          "COM": com_px.pct_change().fillna(0.0), "USD": usd_px.pct_change().fillna(0.0)}
    EXC = ("SPX", "BOND", "GOLD")

    me = pd.DatetimeIndex(A.ME)
    mpos = cal.get_indexer(me)
    masks = {}

    out = {"prereg": "dd97564", "window": [LO, HI], "ks": list(KSET),
           "spec": {"lev": LEV, "vol_k_tgt": VOL_K_TGT, "vol_k_cap": VOL_K_CAP,
                    "spread": SPREAD, "bps": BPS,
                    "vol_def": "trailing 252 trading days, annualised",
                    "exe": "decision-day close (MOC)"},
           "offsets": {}, "basis": {},
           "discarded_run": {"why": "TSMOM 역변동성 가중을 일별 252일 표준편차로 재던 첫 판은 공표 LB1을 못 재현했다(0 오프셋 12.43/−29.47 대 15.86/−24.90). 책 재현이 사전 조건이라 폐기.", "offset0": {"lb1": [12.43, -29.47], "c0": [13.0, -26.39], "k_mean": 2.309}}}

    def sim(assets: pd.DataFrame, tgt: pd.DataFrame, spread: float) -> pd.Series:
        """simulate 와 같은 규칙: 결정일 종가에 목표 비중으로 바꾸고 그 사이는 드리프트."""
        idx = assets.index
        Tg = tgt.reindex(columns=assets.columns).fillna(0.0)
        pos = idx.get_indexer(pd.DatetimeIndex(Tg.index))
        if (pos < 0).any():
            raise ValueError("결정일이 달력에 없다")
        exe = {int(p): r for p, r in zip(pos, Tg.to_numpy(float))}
        M = assets.to_numpy(float)
        n, m = M.shape
        h = np.zeros(m)
        out = np.zeros(n)
        tbr = tb.reindex(idx).fillna(0.0).to_numpy(float)
        for t in range(n):
            cash = 1.0 - h.sum()
            R = float(h @ M[t]) + cash * (tbr[t] + (spread / 252.0 if cash < 0 else 0.0))
            if 1.0 + R > 0:
                h = h * (1.0 + M[t]) / (1.0 + R)
            if t in exe:
                h = exe[t].copy()
            out[t] = R
        return pd.Series(out, index=idx)

    for k in KSET:
        pos = mpos + k
        keep = (pos >= 12) & (pos < len(cal) - 1)
        D = cal[pos[keep]]

        # ---- C0 목표 (결정일 기준)
        m, _ = A.monthly_view(k)
        c0t = A.c0_targets(m)
        c0t = c0t.dropna(subset=["S", "B"])
        wC = pd.DataFrame({"SPX": c0t["S"].to_numpy(float), "B10": c0t["B"].to_numpy(float)},
                          index=pd.DatetimeIndex(c0t["D"]))
        wC = wC[~wC.index.duplicated(keep="last")]

        # ---- TSMOM 목표 (결정일 기준 1·3·12개월, 변동성은 252거래일 일별)
        lev = pd.DataFrame({a: px[a].reindex(D).to_numpy(float) for a in ASSETS_T}, index=D)
        tbx = px["TB"].reindex(D).to_numpy(float)
        f = pd.DataFrame(0.0, index=D, columns=list(ASSETS_T))
        cnt = pd.DataFrame(0, index=D, columns=list(ASSETS_T))
        for h in (1, 3, 12):
            r_h = lev / lev.shift(h) - 1.0
            for a in EXC:
                r_h[a] = r_h[a] - (tbx / np.roll(tbx, h) - 1.0)
            r_h.iloc[:h] = np.nan
            f += (r_h > 0).astype(float).where(r_h.notna(), 0.0)
            cnt += r_h.notna().astype(int)
        f = f / cnt.replace(0, np.nan)
        rmat = pd.DataFrame({a: rd[a].reindex(cal).to_numpy(float) for a in ASSETS_T}, index=cal)
        # 역변동성 가중: 책과 같은 정의(12개 결정구간 수익의 표준편차)
        p1 = lev / lev.shift(1) - 1.0
        for a in EXC:
            p1[a] = p1[a] - (tbx / np.roll(tbx, 1) - 1.0)
        p1.iloc[:1] = np.nan
        inv = (1.0 / p1.rolling(12, min_periods=12).std()).replace([np.inf, -np.inf], np.nan)
        wT = (f * inv.div(inv.sum(axis=1), axis=0)).fillna(0.0)

        # ---- 다리별 일별 수익
        rC = sim(rmat[["SPX", "BOND"]], wC.rename(columns={"B10": "BOND"}), A.TB)
        rT = sim(rmat, wT, 0.0)
        tb_d = tb.reindex(cal).fillna(0.0)

        # ---- k_T: 구간 수익의 36개 표준편차
        segn = np.searchsorted(D.to_numpy(), cal.to_numpy(), side="right") - 1
        segs = pd.Series(segn, index=cal)
        keepd = cal[(segn >= 0) & (cal <= D[-1])]
        sg = segs.reindex(keepd)
        per_r = (1.0 + rT.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
        per_tb = (1.0 + tb_d.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
        idxs = D[[i for i in per_r.index if i < len(D)]]
        tex = pd.Series(per_r.reindex(range(len(idxs))).to_numpy(float) - per_tb.reindex(range(len(idxs))).to_numpy(float),
                        index=idxs)
        sig = tex.rolling(36, min_periods=24).std() * np.sqrt(12.0)
        Kv = (VOL_K_TGT / sig).clip(upper=VOL_K_CAP).shift(1)

        # ---- 혼합과 배율 (월 단위로 책 수익 조립, 드리프트 없음)
        kd = Kv.reindex(D).fillna(1.0)
        mix = 0.5 * rC + 0.5 * (tb_d + kd.reindex(cal).ffill().fillna(1.0).shift(0) * 0.0)
        # 책 수익은 일별로: T′ = tb + k(T − tb), k는 결정일 값이 다음 구간에 적용
        kday = pd.Series(np.nan, index=cal)
        for d, v in kd.items():
            kday.loc[d] = v
        kday = kday.ffill()
        rT2 = tb_d + kday * (rT - tb_d)
        mix = 0.5 * rC + 0.5 * rT2.reindex(cal).fillna(0.0)
        r = LEV * mix - (LEV - 1.0) * (tb_d + SPREAD / 252.0)
        r = r.reindex(cal)

        # ---- 회전 비용: 혼합 목표 비중 변화 x 1.64 x 5bp
        mw = pd.DataFrame(0.0, index=D, columns=["SPX", "BOND", "GOLD", "COM", "USD"])
        mw["SPX"] = 0.5 * wC["SPX"].reindex(D).fillna(0.0) + 0.5 * kd * wT["SPX"].reindex(D).fillna(0.0)
        mw["BOND"] = 0.5 * wC["B10"].reindex(D).fillna(0.0) + 0.5 * kd * wT["BOND"].reindex(D).fillna(0.0)
        for a in ("GOLD", "COM", "USD"):
            mw[a] = 0.5 * kd * wT[a].reindex(D).fillna(0.0)
        to = mw.diff().abs().sum(axis=1).fillna(0.0)
        cost = pd.Series(0.0, index=cal)
        cost.loc[D] = (to.reindex(D).to_numpy(float) * LEV * BPS / 1e4)
        r = r - cost

        # ---- 기준선 B0, B1 (같은 오프셋, 같은 비용 규약)
        wB0 = pd.DataFrame({"SPX": 1.0, "B10": 0.0}, index=D)
        wB1 = pd.DataFrame({"SPX": 0.6, "B10": 0.4}, index=D)
        b0 = sim(rmat[["SPX", "BOND"]], wB0.rename(columns={"B10": "BOND"}), 0.0)
        b1 = sim(rmat[["SPX", "BOND"]], wB1.rename(columns={"B10": "BOND"}), 0.0)

        def mets(x: pd.Series) -> dict:
            y = x[(x.index >= LO) & (x.index <= HI)].fillna(0.0)
            eq = (1.0 + y).cumprod()
            days = (y.index[-1] - y.index[0]).days
            cagr = float(eq.iloc[-1] ** (365.25 / days) - 1.0) * 100.0
            mdd = float((eq / eq.cummax() - 1.0).min()) * 100.0
            return {"cagr": round(cagr, 2), "mdd": round(mdd, 2),
                    "calmar": round(cagr / abs(mdd), 3), "n": int(len(y)),
                    "start": str(y.index[0].date()), "end": str(y.index[-1].date())}

        out["offsets"][str(k)] = {
            "lb1": mets(r), "c0": mets(rC), "b0": mets(b0), "b1": mets(b1),
            "first_decision": str(D[0].date()), "last_decision": str(D[-1].date()),
            "k_mean": round(float(Kv.dropna().mean()), 3),
            "to_yr": round(float(to.mean() * 12.0), 2),
            "legs": {"T": mets(rT), "T2": mets(rT2), "mix": mets(mix),
                     "grossT": round(float(wT.where(wT > 0).sum(axis=1).mean()), 3)},
        }
        print(k, out["offsets"][str(k)]["lb1"], out["offsets"][str(k)]["c0"],
              "TO", out["offsets"][str(k)]["to_yr"], "k", out["offsets"][str(k)]["k_mean"], flush=True)

    # ---- 판정
    wins = 0
    detail = {}
    for k in KSET:
        o = out["offsets"][str(k)]
        win = (o["lb1"]["cagr"] > o["c0"]["cagr"]) and (o["lb1"]["mdd"] >= o["c0"]["mdd"])
        detail[str(k)] = {"win": bool(win),
                          "dcagr": round(o["lb1"]["cagr"] - o["c0"]["cagr"], 2),
                          "dmdd": round(o["lb1"]["mdd"] - o["c0"]["mdd"], 2),
                          "dcalmar": round(o["lb1"]["calmar"] - o["c0"]["calmar"], 3)}
        wins += int(win)
    cagrs = [out["offsets"][str(k)]["lb1"]["cagr"] for k in KSET]
    mdds = [out["offsets"][str(k)]["lb1"]["mdd"] for k in KSET]
    span = round(max(cagrs) - min(cagrs), 2)
    cond1 = wins >= 4
    cond2 = span <= 0.60
    cond3 = min(mdds) >= -27.0
    verdict = ("월말 고정 의존 아님" if (cond1 and cond2 and cond3)
               else ("월말 하루 의존" if not cond1 else "조건부"))
    out["judge"] = {"wins": wins, "span_cagr": span, "worst_mdd": min(mdds),
                    "cond1_4of5": bool(cond1), "cond2_span": bool(cond2),
                    "cond3_mdd": bool(cond3), "verdict": verdict, "detail": detail}
    (HERE / os.environ.get("Q128_OUT", "result.json")).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("JUDGE", out["judge"]["verdict"], wins, span, min(mdds))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
