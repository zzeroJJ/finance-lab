#!/usr/bin/env python3
"""C240 알트 무기한 30일 펀딩 추세 팩터(C227)의 팩터 모멘텀 타이밍 (Ba2 첫 시험).

사전등록 projects/coin/prereg.md §C240, 커밋 7af100a7.
고정 책: C227 그대로(30일 펀딩 기울기 하위 20% 롱·상위 20% 숏, 주간, 10bp, 펀딩).
타이밍: s_t=직전 60거래일 고정 책 누적 로그수익(t-1까지), sigma_t=직전 252거래일 s 표준편차(유효>=126),
        m_t=tanh(s_t/sigma_t). 리밸런스일 가중 = C227 가중 x m_t.
"""
from __future__ import annotations
import json, math, sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "C147_carry_xs"))
sys.path.insert(0, str(HERE.parent / "C202_taker_xs"))
import engine as E  # noqa: E402
from run import boot  # noqa: E402


def fslope(F, win):
    v = F.notna().astype(float)
    x = pd.Series(np.arange(len(F), dtype=float), index=F.index)
    n = v.rolling(win, min_periods=1).sum()
    xm = (v.mul(x, axis=0)).rolling(win, min_periods=1).sum() / n
    x2m = (v.mul(x * x, axis=0)).rolling(win, min_periods=1).sum() / n
    fm = (F.fillna(0.0)).rolling(win, min_periods=1).sum() / n
    xfm = (F.fillna(0.0).mul(x, axis=0)).rolling(win, min_periods=1).sum() / n
    cov = xfm - xm * fm
    var = x2m - xm ** 2
    out = cov / var.where(var > 1e-12)
    return out.where(n >= math.ceil(win / 2)).shift(1)


def perf(net: pd.Series) -> dict:
    eq = (1 + net).cumprod()
    yrs = len(net) / 365.25
    cagr = float(eq.iloc[-1] ** (1 / yrs) - 1) if eq.iloc[-1] > 0 else -1.0
    mdd = float((eq / eq.cummax() - 1).min())
    return dict(cagr=cagr, mdd=mdd, calmar=(cagr / abs(mdd) if mdd < -1e-12 else None),
                ann_pct=float(net.mean() * 365.25 * 100), n=int(len(net)),
                start=str(net.index[0].date()), end=str(net.index[-1].date()))


def main() -> int:
    C, Q, F = E.panels()
    elig = E.eligible(C, Q)
    rebal = E.weekly_dates(C.index)
    S30 = fslope(F, 30)

    def base_w(t):
        if t not in S30.index:
            return pd.Series(dtype=float)
        s = S30.loc[t].where(elig.loc[t]).dropna()
        if len(s) < 40:
            return pd.Series(dtype=float)
        k = max(len(s) // 5, 1)
        lo = s.nsmallest(k).index
        hi = s.nlargest(k).index
        w = pd.Series(0.0, index=list(lo) + list(hi))
        w.loc[lo] = 0.5 / k
        w.loc[hi] = -0.5 / k
        return w

    base = E.run_book(C, F, base_w, 10.0, rebal)
    first = min(base["weights"].keys())
    bnet = base["net"].loc[first:]
    lr = np.log1p(bnet.clip(lower=-0.999999))

    def mult(L):
        s = lr.rolling(L).sum().shift(1)
        sd = s.rolling(252, min_periods=126).std()
        return np.tanh(s / sd)

    def timed_run(m, cost_bp):
        def wf(t):
            w = base_w(t)
            if len(w) == 0:
                return w
            if t not in m.index or not np.isfinite(m.loc[t]):
                return pd.Series(dtype=float)
            return w * float(m.loc[t])
        return E.run_book(C, F, wf, cost_bp, rebal)

    m60 = mult(60)

    def cells(m, cost_bp):
        rr = timed_run(m, cost_bp)
        tf = next(t for t in sorted(rr["weights"]) if len(rr["weights"][t]))
        tnet = rr["net"].loc[tf:]
        bwin = bnet.loc[tnet.index]
        d = tnet - bwin
        bt = boot(d.to_numpy())
        f = float(365.25 * 100 * d.mean())
        n = len(d)
        mid = n // 2
        f1 = float(365.25 * 100 * d.iloc[:mid].mean())
        f2 = float(365.25 * 100 * d.iloc[mid:].mean())
        return dict(f=round(f, 4), p=round(bt["p"], 4), ci=[round(bt["ci"][0], 4), round(bt["ci"][1], 4)],
                    halves=[round(f1, 4), round(f2, 4)],
                    timed=perf(tnet), base=perf(bwin),
                    mean_m=round(float(m.reindex(tnet.index).mean()), 4),
                    frac_neg=round(float((m.reindex(tnet.index) < 0).mean()), 4),
                    start=str(tnet.index[0].date()), end=str(tnet.index[-1].date()), n=n)

    main_c = cells(m60, 10.0)
    f = main_c["f"]
    c = main_c["ci"]
    h = main_c["halves"]
    if f >= 3.0 and main_c["p"] < 0.05 and c[0] > 0 and h[0] > 0 and h[1] > 0:
        v = "통과"
    elif f <= 1.0 or (h[0] <= 0 and h[1] <= 0):
        v = "미달"
    else:
        v = "판별 불가"

    sens = {"L20": cells(mult(20), 10.0)["f"], "L120": cells(mult(120), 10.0)["f"],
            "cost0": cells(m60, 0.0)["f"]}
    out = {"id": "C240", "prereg": "7af100a7", "verdict": v, "main": main_c, "sens": sens,
           "checks": {"base_reproduces_C227_ann_pct": round(float(bnet.mean() * 365.25 * 100), 4),
                      "rebal_days": int(len(rebal)),
                      "m_valid_from": str(m60.dropna().index[0].date())}}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
