"""q054 — 낙폭 감속을 일별로 판정하면 나아지는가.

사전등록: projects/quant/prereg.md §q054_daily_brake (eed0cdd).

f = DD_t = (E_t/max E - 1)*100 (일별 종가)
L_t: f > -5 -> 2.086k, -10 < f <= -5 -> 1.5k, f <= -10 -> 1.5k   (다음 거래일 적용)
k = 2.086 / mean(L), 고정점 두 번
판정: dMDD = MDD(규칙) - MDD(고정) >= +0.05%p, p(dMDD <= 0) < 0.10, 반쪽 부호 일치, dCAGR >= -0.50%p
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
sys.path.insert(0, str(REPO / "projects/quant/experiments/q051_turnover_cost"))

import c0_books as Q6B  # noqa: E402

A = __import__("c0_lib")
A.COST_BPS = 0.0
import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402
import run as Q51  # noqa: E402  (TSMOM 비중 재구성 재사용)

A.COST_BPS = 0.0

BP = 5.0
LO, HI = "2004-01-01", "2026-08-31"
H1 = ("2004-01-01", "2015-04-30")
H2 = ("2015-05-01", "2026-08-31")
LEV_HI, LEV_LO = 2.086, 1.5
SPREAD = 0.020
DD_IN, DD_OUT = -10.0, -5.0
NBOOT, BLOCK = 400, 63
THR = 0.05


def daily_assets(tb_m: pd.Series) -> dict:
    """일별 다리 수익: C0, 금, TSMOM (총수익, 미보유분 t-bill)."""
    tb_d = A.R_TB.copy()
    tb_d.index = pd.DatetimeIndex(tb_d.index)

    b = Q6B.monthly_books(0)
    c0 = A.simulate(Q6B.ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")["r"]
    c0.index = pd.DatetimeIndex(c0.index)

    # 금 다리: 월 gross(0/1, 다음 달 적용) x 일별 금 수익
    g_r, g_w = S.gold_card(tb_m, 0.0)
    gold_d = A.gold_d.copy()
    gold_d.index = pd.DatetimeIndex(gold_d.index)
    gold_ret = gold_d.pct_change().reindex(tb_d.index).fillna(0.0)
    gw = g_w.copy()
    gw.index = pd.PeriodIndex(gw.index, freq="M")
    gw_m = pd.Series(gw.to_numpy(), index=pd.PeriodIndex(gw.index, freq="M"))
    per = pd.PeriodIndex(tb_d.index, freq="M")
    w_gold = pd.Series(gw_m.reindex(per).fillna(0.0).to_numpy(), index=tb_d.index)
    gold_leg = tb_d + w_gold * (gold_ret - tb_d)

    # TSMOM 다리: 월 비중 x 일별 자산 수익
    W, g_card, _ = Q51.tsmom_weights(tb_m)
    Wl = W.shift(1)
    Wl.index = pd.PeriodIndex(Wl.index, freq="M")
    px = {
        "SPX": A.R_SPX, "BOND": A.R_B10,
        "GOLD": gold_ret,
        "COM": S.price("spgsci_yahoo_1d.csv").pct_change(),
        "USD": S.price("dxy_yahoo_1d.csv").pct_change(),
    }
    Rd = pd.DataFrame({k: v.reindex(tb_d.index).fillna(0.0) for k, v in px.items()})
    Wd = pd.DataFrame({k: pd.Series(Wl[k].reindex(per).fillna(0.0).to_numpy(),
                                    index=tb_d.index) for k in ("SPX", "BOND", "GOLD", "COM", "USD")})
    gross = Wd.abs().sum(axis=1)
    tsm_leg = (Wd * Rd).sum(axis=1) + (1.0 - gross).clip(lower=0.0) * tb_d

    return {"C0": c0, "G": gold_leg, "T": tsm_leg, "tb": tb_d}


def path(M: np.ndarray, tb: np.ndarray, gross: np.ndarray, rule: str,
         k: float = 1.0) -> tuple[np.ndarray, float, int]:
    """배율 경로 한 번 훑기. 반환 (일별 수익, 평균 배율, 전환일 수)."""
    n = len(M)
    if True:
        eq, peak, prev = 1.0, 1.0, LEV_HI
        Ls = np.empty(n)
        out = np.empty(n)
        sw = 0
        for t in range(n):
            if rule == "fixed":
                Lt = LEV_HI
            else:
                dd = (eq / peak - 1.0) * 100.0
                Lt = LEV_HI if dd > DD_OUT else LEV_LO
                Lt *= k
            cost = abs(Lt - prev) * gross[t] * BP / 1e4
            if abs(Lt - prev) > 1e-12:
                sw += 1
            r = Lt * M[t] - (Lt - 1.0) * (tb[t] + SPREAD / 252.0) - cost
            eq *= (1.0 + r)
            peak = max(peak, eq)
            Ls[t] = Lt
            out[t] = r
            prev = Lt
    return out, float(Ls.mean()), sw


def stats_d(r: np.ndarray, tb: np.ndarray) -> dict:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100
    ex = r - tb
    sd = float(ex.std(ddof=1))
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2),
            "sharpe": round(float(ex.mean() / sd * np.sqrt(252.0)), 3) if sd else None,
            "vol": round(sd * np.sqrt(252.0) * 100, 2), "days": int(len(r))}


def boot_dmdd(a: np.ndarray, b: np.ndarray, seed: int = 13) -> tuple[float, float]:
    n = len(a)
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / BLOCK))
    out = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n - BLOCK, nb)
        pos = np.concatenate([np.arange(s, s + BLOCK) for s in st])[:n]
        ea = np.cumprod(1.0 + a[pos])
        eb = np.cumprod(1.0 + b[pos])
        ma = float((ea / np.maximum.accumulate(ea) - 1.0).min()) * 100
        mb = float((eb / np.maximum.accumulate(eb) - 1.0).min()) * 100
        out[i] = ma - mb
    return float((out <= 0.0).mean()), float(np.median(out))


def main() -> dict:
    k_al = 1.0
    tb_m = S.tb_month()
    D = daily_assets(tb_m)
    idx = D["tb"].index
    m = (idx >= LO) & (idx <= HI)
    idx = idx[m]
    known = [c for c in ("C0", "G", "T") if str(D[c].index[0]) <= LO]
    C = {c: D[c].reindex(idx).ffill().fillna(0.0).to_numpy(float) for c in ("C0", "G", "T")}
    tb = D["tb"].reindex(idx).fillna(0.0).to_numpy(float)

    mixes = {"EQ3T": {"C0": 1 / 3, "G": 1 / 3, "T": 1 / 3},
             "LB1": {"C0": 0.5, "G": 0.0, "T": 0.5}}
    out = {"diag": {"start": str(idx[0].date()), "end": str(idx[-1].date()),
                    "days": int(len(idx)), "legs_covering_start": known},
           "books": {}}

    for nm, w in mixes.items():
        Mv = sum(w[c] * C[c] for c in ("C0", "G", "T"))
        gross = np.ones(len(Mv))  # 결측 없음, 총노출 1 기준
        r_fix, _, _ = path(Mv, tb, gross, "fixed")
        kk = 1.0
        for _ in range(2):
            _, meanL, _ = path(Mv, tb, gross, "brake", kk)
            kk = LEV_HI / meanL
        r_rule, meanL, sw = path(Mv, tb, gross, "brake", kk)
        s_fix, s_rule = stats_d(r_fix, tb), stats_d(r_rule, tb)

        def win(r, lo, hi):
            sel = (idx >= lo) & (idx <= hi)
            return stats_d(r[sel], tb[sel])

        h1f, h1r = win(r_fix, *H1), win(r_rule, *H1)
        h2f, h2r = win(r_fix, *H2), win(r_rule, *H2)
        d_cagr = round(s_rule["cagr"] - s_fix["cagr"], 2)
        d_mdd = round(s_rule["mdd"] - s_fix["mdd"], 2)
        p, med = boot_dmdd(r_rule, r_fix)
        sign_ok = ((h1r["cagr"] - h1f["cagr"]) * (h1r["mdd"] - h1f["mdd"]) > 0
                   and (h2r["cagr"] - h2f["cagr"]) * (h2r["mdd"] - h2f["mdd"]) > 0)
        ok = d_mdd >= THR and p < 0.10 and sign_ok and d_cagr >= -0.50
        out["books"][nm] = {
            "fixed": s_fix, "rule": s_rule, "mean_L": round(meanL, 3), "k": round(kk, 3),
            "switches": sw, "d_cagr": d_cagr, "d_mdd": d_mdd, "sign_ok": bool(sign_ok),
            "p_dmdd_le0": round(p, 4), "boot_median_dmdd": round(med, 2),
            "H1": {"fixed": h1f, "rule": h1r}, "H2": {"fixed": h2f, "rule": h2r},
            "pass": bool(ok),
        }
        print(nm, json.dumps(out["books"][nm], ensure_ascii=False), flush=True)

    npass = [k for k, v in out["books"].items() if v["pass"]]
    out["verdict"] = ("채택: " + ", ".join(npass)) if npass else "기각: 두 책 다 dMDD p 문턱 미달 또는 부호 불일치"
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(out["verdict"])
    return out


if __name__ == "__main__":
    main()
