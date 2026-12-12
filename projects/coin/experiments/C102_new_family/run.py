#!/usr/bin/env python3
"""C102 새 신호 가족 탐색: 3일 반전(S1), 7일 펀딩 순위(S2).

사전등록 projects/coin/prereg.md §C102 (커밋 ebfefcb).
모멘텀 슬리브와 같은 틀(유동성 상위 50, 상장 60일, 상하위 4, 역변동성, 주간, 5bp, 펀딩, k 배율).
판정: 단독 또는 50/50 결합 ΔCalmar >= 0.15, 반쪽 둘 다 > 0, p < .025.
"""
from __future__ import annotations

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

N = C.N_SLEEVE
BLOCK, REPS, SEED = 20, 2000, 20261212
LO, HI = "2020-01-01", "2026-12-11"
HALF = "2023-06-22"
DCAL, P_THR = 0.15, 0.025


def stats(a) -> dict:
    a = np.asarray(a, dtype=float)
    lvl = np.cumprod(1 + a)
    n = len(a)
    cagr = float(lvl[-1] ** (365.25 / n) - 1)
    mdd = float((lvl / np.maximum.accumulate(lvl) - 1).min())
    return dict(cagr=cagr, mdd=mdd, calmar=cagr / abs(mdd) if mdd < -1e-9 else float("nan"), n=n)


def build(P, score: pd.DataFrame):
    """score 가 클수록 롱. 모멘텀 슬리브와 같은 틀."""
    close, qv, fund = P["close"], P["qv"], P["fund"]
    ret = close.pct_change(fill_method=None)
    age = close.notna().cumsum()
    qv30 = qv.rolling(30, min_periods=20).mean()
    vol30 = np.log(close).diff().rolling(30, min_periods=20).std()
    days = close.index[(close.index >= pd.Timestamp("2020-01-01"))
                       & (close.index.day_of_week == C.WEEKDAY)]
    W = {}
    for t in days:
        ok = (age.loc[t] >= C.MIN_AGE) & close.loc[t].notna()
        liq = qv30.loc[t][ok].dropna().nlargest(C.TOPLIQ).index
        sc = score.loc[t].reindex(liq).dropna()
        if len(sc) < 2 * N:
            continue
        sc = sc.sort_values()
        lo, hi = sc.index[:N], sc.index[-N:]
        w = pd.Series(0.0, index=close.columns)
        iv = 1 / vol30.loc[t, hi]
        w[hi] = iv / iv.sum()
        iv = 1 / vol30.loc[t, lo]
        w[lo] = -iv / iv.sum()
        W[t] = w
    Wd = pd.DataFrame(W).T.reindex(close.index).ffill().fillna(0)
    base = (Wd.shift() * ret.fillna(0)).sum(axis=1)
    k = pd.Series(np.nan, index=close.index)
    for t in W:
        h = base.loc[:t].iloc[-60:]
        s = h.std() * np.sqrt(C.ANN)
        k[t] = np.clip(C.VOL_TARGET / s, 0, C.K_CAP) if len(h) >= 60 and s > 0 else 1.0
    k = k.ffill().fillna(0)
    Wf = Wd.mul(k, axis=0)
    turn = Wf.diff().abs().sum(axis=1).fillna(0)
    wh = Wf.shift().fillna(0)
    raw = (wh * ret.fillna(0)).sum(axis=1)
    fnd = (wh * fund.fillna(0)).sum(axis=1)
    r = raw - turn.shift().fillna(0) * C.FEE - fnd
    return r, Wf


def boot(a: pd.Series, b: pd.Series):
    d = (a - b).to_numpy()
    bv = b.to_numpy()
    n = len(d)
    rng = np.random.default_rng(SEED)
    nb = int(np.ceil(n / BLOCK))
    out = np.empty(REPS)
    for i in range(REPS):
        st = rng.integers(0, n - BLOCK, size=nb)
        idx = np.concatenate([np.arange(s, s + BLOCK) for s in st])[:n]
        out[i] = stats(bv[idx] + d[idx])["calmar"] - stats(bv[idx])["calmar"]
    return float((out <= 0).mean()), float(np.std(out, ddof=1))


def main() -> int:
    P = S.panels()
    close, fund = P["close"], P["fund"]
    L = []

    mom = close / close.shift(C.LOOKBACK) - 1
    r_mom, _ = build(P, mom)
    base = r_mom.loc[LO:HI].dropna()
    sm = stats(base)
    L.append(f"기준 모멘텀 슬리브 {sm['cagr']*100:.2f}%/{sm['mdd']*100:.2f}%/{sm['calmar']:.4f} "
             f"창 {base.index[0].date()}~{base.index[-1].date()} {sm['n']}일")

    fams = {
        "S1 3일 반전": -(close / close.shift(3) - 1),
        # 사전등록: 펀딩이 클수록 숏. build 는 점수가 클수록 롱이므로 부호를 뒤집는다.
        "S2 7일 펀딩": -fund.rolling(7, min_periods=3).mean(),
    }
    out, adv = {}, []
    for name, sc in fams.items():
        r, Wf = build(P, sc)
        s = r.loc[LO:HI].dropna()
        ss = stats(s)
        d = ss["calmar"] - sm["calmar"]
        p, se = boot(s, base.reindex(s.index))
        h = s.index < pd.Timestamp(HALF)
        d1 = stats(s[h])["calmar"] - stats(base.reindex(s.index)[h])["calmar"]
        d2 = stats(s[~h])["calmar"] - stats(base.reindex(s.index)[~h])["calmar"]
        corr = float(np.corrcoef(s.values, base.reindex(s.index).values)[0, 1])
        mix = 0.5 * s + 0.5 * base.reindex(s.index)
        smix = stats(mix)
        dmix = smix["calmar"] - sm["calmar"]
        pmix, _ = boot(mix, base.reindex(s.index))
        m1 = stats(mix[h])["calmar"] - stats(base.reindex(s.index)[h])["calmar"]
        m2 = stats(mix[~h])["calmar"] - stats(base.reindex(s.index)[~h])["calmar"]
        ok_solo = d >= DCAL and d1 > 0 and d2 > 0 and p < P_THR
        ok_mix = dmix >= DCAL and m1 > 0 and m2 > 0 and pmix < P_THR
        L.append("")
        L.append(f"{name}  {ss['cagr']*100:.2f}%/{ss['mdd']*100:.2f}%/{ss['calmar']:.4f}  n {ss['n']}")
        L.append(f"  단독 ΔCalmar {d:+.4f}  p {p:.4f}  MDE {2.8*se:.4f}  반쪽 {d1:+.4f}/{d2:+.4f}  "
                 f"모멘텀과 상관 {corr:+.3f}")
        L.append(f"  50/50 결합 {smix['cagr']*100:.2f}%/{smix['mdd']*100:.2f}%/{smix['calmar']:.4f}  "
                 f"ΔCalmar {dmix:+.4f}  p {pmix:.4f}  반쪽 {m1:+.4f}/{m2:+.4f}")
        L.append(f"  조건 단독 {ok_solo} 결합 {ok_mix}")
        if ok_solo or ok_mix:
            adv.append(name)
        out[name] = dict(solo={k: round(v, 6) for k, v in ss.items()}, d_calmar=round(d, 4),
                         p=round(p, 4), mde=round(2.8 * se, 4), halves=[round(d1, 4), round(d2, 4)],
                         corr=round(corr, 4),
                         mix={k: round(v, 6) for k, v in smix.items()},
                         d_calmar_mix=round(dmix, 4), p_mix=round(pmix, 4),
                         halves_mix=[round(m1, 4), round(m2, 4)],
                         ok_solo=bool(ok_solo), ok_mix=bool(ok_mix))

    L.append("")
    L.append(f"  정식 시험으로 올릴 가족: {adv if adv else '없음'}")
    res = dict(experiment="C102", prereg="ebfefcb", kind="screen", grade=None,
               window=[LO, HI], half=HALF, base={k: round(v, 6) for k, v in sm.items()},
               families=out, advanced=adv, rule=dict(d_calmar=DCAL, p=P_THR),
               trial=dict(trial_from=509, trial_to=511))
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    (HERE / "run.log").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
