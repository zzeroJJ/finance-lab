"""q045 — 하루짜리 과매도를 사는 슬리브가 C0를 개선하는가.

사전등록: projects/quant/prereg.md §q045_intraday_reversion (7b77b40).

신호 셋(모두 일별 SPY OHLC)
- IBS  : (C-L)/(H-L) <= 0.20 그리고 C > SMA200
- RSI2 : 2일 RSI < 10 그리고 C > SMA200
- DN3  : 3연속 하락 종가 그리고 C > SMA200

집행: 신호일 t의 다음 거래일 t+1 시가 진입, t+1 종가 청산. 노출은 C0 자본의 20%.
오버레이 수익 r = r_C0 + w*r_SPX(t+1) - 왕복 비용(10bp * w).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "projects/quant/code"))
sys.path.insert(0, str(REPO / "projects/quant/lib"))

import c0_books as Q6B  # noqa: E402
import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402

BP = 5.0
W0 = 0.20
LO, HI = "1993-02", "2026-08"
H1 = ("1993-02", "2010-01")
H2 = ("2010-02", "2026-08")
RAW = REPO / "data/raw"


def load_ohlc() -> pd.DataFrame:
    df = pd.read_csv(RAW / "spy_yahoo_1d.csv", parse_dates=["date"]).set_index("date")
    df = df[["open", "high", "low", "close", "adjclose"]].dropna()
    # 조정 계수로 OHLC 전부 조정(배당 반영)
    f = df["adjclose"] / df["close"]
    for c in ("open", "high", "low", "close"):
        df[c] = df[c] * f
    return df


def signals(df: pd.DataFrame) -> dict[str, pd.Series]:
    c, h, l = df["close"], df["high"], df["low"]
    sma200 = c.rolling(200, min_periods=200).mean()
    up = c > sma200

    rng = (h - l).replace(0.0, np.nan)
    ibs = (c - l) / rng
    sig_ibs = (ibs <= 0.20) & up

    d = c.diff()
    gain = d.clip(lower=0.0).rolling(2).mean()
    loss = (-d.clip(upper=0.0)).rolling(2).mean()
    rs = gain / loss.replace(0.0, np.nan)
    rsi2 = 100.0 - 100.0 / (1.0 + rs)
    rsi2 = rsi2.where(loss > 0, 100.0)  # 하락이 없으면 100
    sig_rsi = (rsi2 < 10) & up

    dn = (c.diff() < 0) & (c.diff().shift(1) < 0) & (c.diff().shift(2) < 0)
    sig_dn3 = dn & up

    return {"IBS": sig_ibs.fillna(False), "RSI2": sig_rsi.fillna(False),
            "DN3": sig_dn3.fillna(False)}


def metrics_m(r: pd.Series, tb: pd.Series, lo: str = LO, hi: str = HI) -> dict:
    """월별로 접어 CAGR·MDD·Sharpe."""
    m = r.copy()
    m.index = m.index.to_period("M")
    m = m.groupby(level=0).apply(lambda x: float((1.0 + x).prod() - 1.0))
    tbm = tb.copy()
    tbm.index = pd.PeriodIndex(tbm.index, freq="M")
    j = m.loc[lo:hi].index.intersection(tbm.loc[lo:hi].index)
    x, f = m.loc[j], tbm.loc[j]
    eq = (1.0 + x).cumprod()
    n = len(x)
    cagr = float(eq.iloc[-1] ** (12.0 / n) - 1.0) * 100
    mdd = float((eq / eq.cummax() - 1.0).min()) * 100
    ex = x - f
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2),
            "sharpe": round(float(ex.mean() / ex.std(ddof=1) * np.sqrt(12)), 3),
            "vol": round(float(x.std(ddof=1) * np.sqrt(12)) * 100, 2),
            "months": n, "start": str(j[0]), "end": str(j[-1])}


def block_bootstrap(x: pd.Series, y: pd.Series, n_boot: int = 4000, block: int = 12,
                    seed: int = 45) -> dict:
    """ΔMDD* <= 0 인 비율."""
    rng = np.random.default_rng(seed)
    j = x.index.intersection(y.index)
    xv, yv = x.loc[j].to_numpy(), y.loc[j].to_numpy()
    n = len(xv)
    nb = int(np.ceil(n / block))
    out = np.empty(n_boot)
    for i in range(n_boot):
        starts = rng.integers(0, n - block + 1, size=nb)
        idx = np.concatenate([np.arange(s, s + block) for s in starts])[:n]
        ex = np.cumprod(1.0 + xv[idx])
        ey = np.cumprod(1.0 + yv[idx])
        mdx = (ex / np.maximum.accumulate(ex) - 1.0).min()
        mdy = (ey / np.maximum.accumulate(ey) - 1.0).min()
        out[i] = (mdx - mdy) * 100.0
    return {"p_le0": float((out <= 0).mean()), "median": float(np.median(out))}


def main() -> dict:
    A.COST_BPS = BP
    tb = S.tb_month()
    df = load_ohlc()
    b = Q6B.monthly_books(0)
    D0 = pd.DatetimeIndex(b["m"]["D"])
    # 일별 수익을 그대로 쓴다(mret_daily는 월별로 접는다)
    c0 = A.simulate(Q6B.ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")["r"]
    if isinstance(c0.index, pd.PeriodIndex):
        c0 = c0.copy()
        c0.index = c0.index.to_timestamp()
    c0.index = pd.DatetimeIndex(c0.index)

    # SPX TR 일별(오버레이 수익): SPY 조정 종가가 배당 조정되어 있으므로 그대로 쓴다
    spx = df["close"].pct_change()
    sig = signals(df)

    idx = c0.index.intersection(spx.index)
    c0 = c0.reindex(idx)
    spx = spx.reindex(idx)

    out = {"window": [LO, HI], "weight": W0, "cost_bps": BP,
           "c0": {w: metrics_m(c0, tb, *win) for w, win in
                  (("full", (LO, HI)), ("H1", H1), ("H2", H2))},
           "signals": {}}

    for nm, s in sig.items():
        # 신호일 t → 다음 거래일 t+1 보유
        hold = s.reindex(idx).shift(1).fillna(False).astype(bool)
        # 신호일 개수 = shift 전 True 개수
        n_sig = int(s.reindex(idx).sum())
        days = int(hold.sum())
        ov = c0 + W0 * spx.where(hold, 0.0) - (2.0 * BP / 1e4) * W0 * hold.astype(float)
        res = {}
        for tag, win in (("full", (LO, HI)), ("H1", H1), ("H2", H2)):
            res[tag] = metrics_m(ov, tb, *win)
            res[tag]["d_cagr"] = round(res[tag]["cagr"] - out["c0"][tag]["cagr"], 2)
            res[tag]["d_mdd"] = round(res[tag]["mdd"] - out["c0"][tag]["mdd"], 2)
        # 보유일 SPX 평균 수익
        h = spx.where(hold, np.nan).dropna()
        bt = block_bootstrap(ov, c0)
        sign_ok = (res["H1"]["d_mdd"] > 0) == (res["H2"]["d_mdd"] > 0)
        passed = (res["full"]["d_cagr"] >= 0 and res["full"]["d_mdd"] >= 0.05
                  and sign_ok and bt["p_le0"] < 0.05)
        out["signals"][nm] = {"signals": n_sig, "days": days,
                              "hit_mean_pct": round(float(h.mean()) * 100, 3),
                              "hit_win": round(float((h > 0).mean()) * 100, 1), **res,
                              "boot": bt, "sign_ok": bool(sign_ok), "pass": bool(passed)}
        print(nm, "sig", n_sig, "days", days, "hitmean", round(float(h.mean()) * 100, 3),
              "full", res["full"], "p", round(bt["p_le0"], 4), "pass", passed, flush=True)

    n_pass = sum(1 for v in out["signals"].values() if v["pass"])
    out["verdict"] = ("채택" if n_pass else "기각") + f": 통과 {n_pass}/3"
    (HERE / "result.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    print("C0", out["c0"]["full"])
    print(out["verdict"])
    return out


if __name__ == "__main__":
    main()
