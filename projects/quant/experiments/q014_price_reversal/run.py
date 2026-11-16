"""q014 — 가격 되돌림 코어: 지수 수준 1·3·6·12개월 반전이 추세 코어(C0)를 대체하는가.

사전등록: projects/quant/prereg.md §q014_price_reversal (커밋 먼저, 실행 나중).
실행: /home/rakazo/venv/bin/python run.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LO, HI = "1926-07-31", "2026-08-31"
HALF_A = ("1926-07-31", "1976-06-30")
HALF_B = ("1976-07-31", "2026-08-31")
POST = ("1990-01-31", "2026-08-31")
COST_BPS = 10.0
SEED = 20261116
BLOCK = 24
BOOT = 2000
KS = (1, 3, 6, 12)
MINP = 120  # 확장창 분위·노출 배율의 최소 관측 개월


def load() -> pd.DataFrame:
    """신호용 이력(1871~)을 버리지 않는다. 수익 계열은 1926-07부터라 평가 구간 밖은 NaN이다.

    실행 1판은 여기서 r_stock·r_bond 결측 행을 먼저 지워 분위 이력이 1926-07부터 시작했고,
    1926-07~1936-12가 전액 채권이 됐다(사전등록 §2와 불일치). 그 결함을 고친 판이다.
    """
    return pd.read_csv(HERE / "data_monthly.csv", index_col=0, parse_dates=True)


def metrics(r: pd.Series, lo: str, hi: str) -> dict:
    x = r.loc[lo:hi].fillna(0.0)
    if len(x) < 12:
        return {}
    eq = (1 + x).cumprod()
    yrs = len(x) / 12.0
    cagr = float(eq.iloc[-1] ** (1 / yrs) - 1) * 100
    mdd = float((eq / eq.cummax() - 1).min()) * 100
    vol = float(x.std(ddof=1) * np.sqrt(12)) * 100
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2), "vol": round(vol, 2),
            "calmar": round(cagr / abs(mdd), 3) if mdd else None,
            "months": int(len(x)), "end": str(x.index[-1].date())}


def pct_rank(s: pd.Series, minp: int = MINP) -> pd.Series:
    """확장창 분위(0~1). t 시점까지의 값만 쓴다."""
    return s.expanding(min_periods=minp).rank(pct=True)


def weights_trend(d: pd.DataFrame, w: int = 12) -> pd.DataFrame:
    """C0 축약(C0L): 12개월 SMA 추세 + EY 1.5배. t월 말 신호 -> t+1월 보유."""
    sma = d["sp_price"].rolling(w, min_periods=w).mean()
    sig = (d["sp_price"] > sma).astype(float).where(sma.notna())
    base = sig.shift(1)
    ey = 100.0 / d["cape"]
    cond = ((ey > d["gs10"]) & d["cape"].notna()).shift(1).fillna(False)
    stock = base.copy()
    stock = stock.where(~((stock > 0) & cond), 1.5)
    return _bonds_cash(stock)


def _bonds_cash(stock: pd.Series) -> pd.DataFrame:
    stock = stock.fillna(0.0).clip(lower=0.0, upper=1.5)
    cash = -(stock - 1.0).clip(lower=0.0)
    bond = (1.0 - stock).clip(lower=0.0)
    return pd.DataFrame({"stock": stock, "bond": bond, "cash": cash}, index=stock.index)


def weights_reversal(d: pd.DataFrame, k: int, match: bool = True, lev: bool = True,
                     c0l_stock: pd.Series | None = None) -> pd.DataFrame:
    """k개월 누적 주가 수익의 확장창 분위 pct -> f = pct, 주식 비중 w = c·(1-pct).

    c는 C0L 평균 주식 비중과 (1-pct) 평균의 비율을 확장창으로 잰 값(t-1까지의 정보).
    """
    pr_k = d["sp_price"] / d["sp_price"].shift(k) - 1.0
    pct = pct_rank(pr_k.dropna()).reindex(d.index)
    raw = (1.0 - pct).clip(lower=0.0, upper=1.0)
    if match:
        tgt = c0l_stock.expanding(min_periods=MINP).mean()
        src = raw.expanding(min_periods=MINP).mean()
        c = (tgt / src).shift(1)
        w = (c * raw).clip(upper=1.5)
    else:
        w = raw
    if lev:
        ey = 100.0 / d["cape"]
        cond = (ey > d["gs10"]) & d["cape"].notna()
        levon = (w > 0) & cond
        w = w.where(~levon, (w * 1.5).clip(upper=1.5))
    w = w.shift(1)
    return _bonds_cash(w)


def weights_fixed(stock_frac: float) -> dict:
    return {"stock": stock_frac, "bond": 1.0 - stock_frac, "cash": 0.0}


def simulate(d: pd.DataFrame, wdf: pd.DataFrame | dict, lo: str = LO, hi: str = HI,
             cost_bps: float = COST_BPS) -> pd.Series:
    if isinstance(wdf, dict):
        wdf = pd.DataFrame([wdf], index=d.index).ffill()
    w = wdf.reindex(d.index).ffill().fillna(0.0)
    prev = w.shift(1).fillna(0.0)
    turn = (w - prev).abs().sum(axis=1).fillna(0.0)
    r = (w["stock"] * d["r_stock"] + w["bond"] * d["r_bond"] + w["cash"] * d["r_cash"])
    r = r - turn * cost_bps / 1e4
    return r.loc[lo:hi]


def cagr_arr(x: np.ndarray) -> float:
    return float(np.prod(1 + x) ** (12.0 / len(x)) - 1) * 100


def boot_diff(a: pd.Series, b: pd.Series, rng, block: int = BLOCK, reps: int = BOOT) -> dict:
    """짝지은 월별 차이 a-b를 블록 재표집해 ΔCAGR 분포. 같은 블록 인덱스를 양쪽에 쓴다."""
    xa = a.to_numpy(); xb = b.to_numpy()
    n = len(xa)
    nb = int(np.ceil(n / block))
    out = np.empty(reps)
    for i in range(reps):
        s = rng.integers(0, n - block + 1, nb)
        idx = np.concatenate([np.arange(j, j + block) for j in s])[:n]
        out[i] = cagr_arr(xa[idx]) - cagr_arr(xb[idx])
    return {"p_le0": round(float((out <= 0).mean()), 4),
            "median": round(float(np.median(out)), 2),
            "q05": round(float(np.quantile(out, 0.05)), 2),
            "q95": round(float(np.quantile(out, 0.95)), 2)}


def ols_t(y: pd.Series, x: pd.Series) -> dict:
    z = pd.concat([y, x], axis=1).dropna()
    yv = z.iloc[:, 0].to_numpy(); xv = z.iloc[:, 1].to_numpy()
    xm = np.column_stack([np.ones(len(xv)), xv])
    beta, *_ = np.linalg.lstsq(xm, yv, rcond=None)
    resid = yv - xm @ beta
    s2 = resid @ resid / (len(yv) - 2)
    se = float(np.sqrt(s2 * np.linalg.inv(xm.T @ xm)[1, 1]))
    r2 = 1 - (resid @ resid) / float(((yv - yv.mean()) ** 2).sum())
    return {"slope": round(float(beta[1]), 4), "t": round(float(beta[1] / se), 2),
            "r2": round(float(r2), 4), "n": int(len(yv))}


def main() -> int:
    rng = np.random.default_rng(SEED)
    d = load()
    out: dict = {"prereg": "TBD", "id": "q014_price_reversal",
                 "eval": {"main": [LO, HI], "half_a": list(HALF_A), "half_b": list(HALF_B),
                          "post": list(POST)},
                 "cost_bps_oneway": COST_BPS, "seed": SEED, "block_months": BLOCK, "boot": BOOT,
                 "data": "Shiller 월별 주가·GS10·CAPE + FF 월별 Mkt-RF/RF, 채권은 GS10 par 10년 근사",
                 "sign_conv": "d_mdd_improv = MDD(C0L) - MDD(core). 양수가 낙폭 개선(%p)"}

    trend = weights_trend(d, 12)
    books: dict[str, object] = {
        "B0": weights_fixed(1.0),
        "B1": weights_fixed(0.6),
        "C0L": trend,
    }
    for k in KS:
        books[f"RC{k}"] = weights_reversal(d, k, match=True, lev=True, c0l_stock=trend["stock"])
        books[f"RC{k}_nomatch"] = weights_reversal(d, k, match=False, lev=True)

    series = {k: simulate(d, v) for k, v in books.items()}

    tab: dict = {}
    for k, s in series.items():
        tab[k] = {"main": metrics(s, LO, HI), "half_a": metrics(s, *HALF_A),
                  "half_b": metrics(s, *HALF_B), "post": metrics(s, *POST)}
    base = tab["C0L"]
    for k in tab:
        for seg in ("main", "half_a", "half_b", "post"):
            tab[k][seg]["d_cagr_vs_c0l"] = round(tab[k][seg]["cagr"] - base[seg]["cagr"], 2)
            tab[k][seg]["d_mdd_improv"] = round(base[seg]["mdd"] - tab[k][seg]["mdd"], 2)
            tab[k][seg]["d_cagr_vs_b0"] = round(tab[k][seg]["cagr"] - tab["B0"][seg]["cagr"], 2)
    out["table"] = tab

    # 신호·노출 진단
    diag: dict = {}
    for k in KS:
        w = books[f"RC{k}"].loc[LO:HI]
        pct = pct_rank((d["sp_price"] / d["sp_price"].shift(k) - 1.0).dropna()).loc[LO:HI]
        diag[f"RC{k}"] = {
            "avg_stock_w": round(float(w["stock"].mean()), 3),
            "share_f_ge_050": round(float((pct >= 0.50).mean()), 3),
            "share_f_ge_075": round(float((pct >= 0.75).mean()), 3),
            "turnover_yr": round(float(w.diff().abs().sum(axis=1).sum() / (len(w) / 12.0)), 3),
        }
    wc = trend.loc[LO:HI]
    diag["C0L"] = {"avg_stock_w": round(float(wc["stock"].mean()), 3),
                   "share_f_ge_050": round(float((wc["stock"] < 0.5).mean()), 3),
                   "turnover_yr": round(float(wc.diff().abs().sum(axis=1).sum() / (len(wc) / 12.0)), 3)}
    out["diag"] = diag

    # 예측력 진단(판정 미사용): 다음 달 주식-채권 수익률 차를 f로 회귀
    fwd = (d["r_stock"] - d["r_bond"]).shift(-1)
    pred: dict = {}
    for k in KS:
        p = pct_rank((d["sp_price"] / d["sp_price"].shift(k) - 1.0).dropna())
        pred[f"f{k}"] = ols_t(fwd.loc[LO:HI], p.loc[LO:HI])
    out["predictive"] = pred

    # 부트스트랩: ΔCAGR(RC - C0L), 주 판정 k=12
    out["boot"] = {f"RC{k}": boot_diff(series[f"RC{k}"], series["C0L"], rng) for k in KS}
    out["boot"]["RC12_nomatch"] = boot_diff(series["RC12_nomatch"], series["C0L"], rng, reps=500)

    # 판정 (k=12가 네 조건을 모두 넘어야 통과)
    s = tab["RC12"]
    cond = {
        "c1_d_cagr_ge_030": bool(s["main"]["d_cagr_vs_c0l"] >= 0.30),
        "c2_boot_p_lt010": bool(out["boot"]["RC12"]["p_le0"] < 0.10),
        "c3_d_mdd_improv_ge0": bool(s["main"]["d_mdd_improv"] >= 0.0),
        "c4_both_halves_gt0": bool(s["half_a"]["d_cagr_vs_c0l"] > 0 and s["half_b"]["d_cagr_vs_c0l"] > 0),
    }
    out["verdict"] = {"conditions": cond, "pass": bool(all(cond.values())),
                      "signs_of_other_k": {f"k{k}": tab[f"RC{k}"]["main"]["d_cagr_vs_c0l"] for k in KS}}
    print(json.dumps(out, ensure_ascii=False, indent=1, default=str))
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
