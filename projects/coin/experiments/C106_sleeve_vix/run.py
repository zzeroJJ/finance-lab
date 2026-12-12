#!/usr/bin/env python3
"""C106 DVOL 이 높을 때 알트 슬리브 gross 를 줄인다.

사전등록 projects/coin/prereg.md §C106 (커밋 015c911).
q = DVOL 직전 252일 백분위(shift 1), h = 1 - 0.5*max(0, q-0.5)/0.5.
판정: ΔCalmar >= 0.15, ΔMDD >= +2.0pp, ΔCAGR >= -2.0pp, 부트 p < .10, 반쪽 둘 다 > 0.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "projects" / "coin" / "code" / "v8"))
sys.path.insert(0, str(ROOT / "projects" / "coin" / "experiments" / "C102_new_family"))
import config as C          # noqa: E402
import sleeve as S          # noqa: E402
import run as R102          # noqa: E402

LO, HI = "2022-03-01", "2026-12-11"
HALF = "2024-06-01"
QW, QMIN = 252, 200
LAM = 0.5
FEE = C.FEE
DCAL, DMDD_PP, DCAGR_PP, P_THR = 0.15, 2.0, -2.0, 0.10


def main() -> int:
    P = S.panels()
    close = P["close"]
    L = []

    mom = close / close.shift(C.LOOKBACK) - 1
    r_sv, Wf = R102.build(P, mom)
    gross = Wf.abs().sum(axis=1)
    idx = r_sv.index

    dv = pd.read_csv(S.RAW / "btc_dvol_daily.csv", parse_dates=["date"], index_col="date").close.astype(float)
    dv = dv.sort_index().reindex(idx).ffill()
    q = dv.rolling(QW, min_periods=QMIN).apply(lambda a: (a[:-1] < a[-1]).mean(), raw=True).shift(1)
    h = (1.0 - LAM * ((q - 0.5).clip(lower=0) / 0.5)).clip(0.3, 1.0)
    h = h.fillna(1.0)

    hs = h.shift(1).fillna(1.0)
    turn = (h - h.shift(1)).abs().fillna(0) * gross
    r_v = hs * r_sv - turn.shift().fillna(0) * FEE

    mbar = float(h.loc[LO:HI].mean())
    r_c = mbar * r_sv - 0.0 * r_sv          # 상수 배율 대조(회전 없음)

    a = r_v.loc[LO:HI].dropna()
    b = r_c.reindex(a.index)
    sa, sb = R102.stats(a), R102.stats(b)
    d = sa["calmar"] - sb["calmar"]
    dmdd = (sa["mdd"] - sb["mdd"]) * 100
    dcagr = (sa["cagr"] - sb["cagr"]) * 100
    p, se = R102.boot(a, b)
    hf = a.index < pd.Timestamp(HALF)
    d1 = R102.stats(a[hf])["calmar"] - R102.stats(b[hf])["calmar"]
    d2 = R102.stats(a[~hf])["calmar"] - R102.stats(b[~hf])["calmar"]

    ok = (d >= DCAL and dmdd >= DMDD_PP and dcagr >= DCAGR_PP and p < P_THR
          and d1 > 0 and d2 > 0)

    L.append(f"C106 DVOL 슬리브 오버레이  창 {a.index[0].date()}~{a.index[-1].date()} {len(a)}일  반쪽 {HALF}")
    L.append(f"  주 책 {sa['cagr']*100:.2f}%/{sa['mdd']*100:.2f}%/{sa['calmar']:.4f}  평균 h {mbar:.4f}")
    L.append(f"  대조   {sb['cagr']*100:.2f}%/{sb['mdd']*100:.2f}%/{sb['calmar']:.4f}")
    L.append(f"  ΔCalmar {d:+.4f}  ΔMDD {dmdd:+.4f}pp  ΔCAGR {dcagr:+.4f}pp")
    L.append(f"  부트 p {p:.4f}  MDE {2.8*se:.4f}  반쪽 {d1:+.4f}/{d2:+.4f}")
    L.append(f"  h 분포: 중앙 {float(h.loc[LO:HI].median()):.4f}  10분위 {float(h.loc[LO:HI].quantile(.1)):.4f}  "
             f"h=1 인 날 {float((h.loc[LO:HI]>=0.999).mean())*100:.1f}%  h<0.7 인 날 {float((h.loc[LO:HI]<0.7).mean())*100:.1f}%")
    L.append(f"  조건 {{'dcalmar': {d>=DCAL}, 'dmdd': {dmdd>=DMDD_PP}, 'dcagr': {dcagr>=DCAGR_PP}, "
             f"'p': {p<P_THR}, 'halves': {d1>0 and d2>0}}}")
    L.append(f"  판정 {'통과' if ok else '미달'}")

    out = dict(experiment="C106", prereg="015c911", kind="overlay", grade=None,
               window=[LO, HI], half=HALF, n_days=int(len(a)),
               book={k: round(v, 6) for k, v in sa.items()},
               control={k: round(v, 6) for k, v in sb.items()},
               d_calmar=round(d, 4), d_mdd_pp=round(dmdd, 4), d_cagr_pp=round(dcagr, 4),
               p=round(p, 4), mde=round(2.8 * se, 4), halves=[round(d1, 4), round(d2, 4)],
               mean_h=round(mbar, 4), verdict="통과" if ok else "미달",
               rule=dict(d_calmar=DCAL, d_mdd_pp=DMDD_PP, d_cagr_pp=DCAGR_PP, p=P_THR),
               trial=dict(trial_from=514, trial_to=515))
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    (HERE / "run.log").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
