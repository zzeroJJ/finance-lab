"""q052 — 낙폭이 깊어지면 배율을 스스로 줄이는가.

사전등록: projects/quant/prereg.md §q052_drawdown_brake (daa812c).

f = DD_t (자기자본 낙폭, %, 연속)
L_t : f > -5% -> LEV_HI, -10% < f <= -5% -> LEV_LO, f <= -10% -> LEV_LO
k = LEV_HI / mean(L) 로 노출 맞춤(고정점 두 번 반복)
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

import c0_lib as A  # noqa: E402
import run as Q51  # noqa: E402  (무비용 규약·빌더 재사용)
import sleeves as S  # noqa: E402

BP = 5.0
LO, HI = "2004-01", "2026-08"
H1 = ("2004-01", "2015-04")
H2 = ("2015-05", "2026-08")
LEV_HI = 2.086
LEV_LO = 1.5
SPREAD = 0.020
DD_IN = -10.0
DD_OUT = -5.0
NBOOT = 500
BLOCK = 12


def metrics(r: pd.Series, tb: pd.Series) -> dict:
    r = r.dropna()
    if len(r) < 24:
        return {}
    eq = (1.0 + r).cumprod()
    yrs = len(r) / 12.0
    cagr = float(eq.iloc[-1] ** (1.0 / yrs) - 1.0) * 100
    mdd = float((eq / eq.cummax() - 1.0).min()) * 100
    tbm = tb.copy()
    tbm.index = pd.PeriodIndex(tbm.index, freq="M")
    ex = r - tbm.reindex(r.index).fillna(0.0)
    sd = float(ex.std(ddof=1))
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2),
            "sharpe": round(float(ex.mean() / sd * np.sqrt(12.0)), 3) if sd else None,
            "vol": round(float(sd * np.sqrt(12.0)) * 100, 2), "months": int(len(r)),
            "start": str(r.index[0]), "end": str(r.index[-1])}


def run_path(M: pd.Series, tb: pd.Series, gross: pd.Series, rule: str) -> pd.Series:
    """배율 경로를 훑어 월 수익을 만든다. rule='fixed' | 'brake'."""
    idx = M.index
    fin = tb.reindex(idx).fillna(0.0) + SPREAD / 12.0
    Mn = M.to_numpy(float)
    gn = gross.reindex(idx).fillna(0.0).to_numpy(float)
    fn = fin.to_numpy(float)
    n = len(idx)
    L = np.empty(n)
    out = np.empty(n)
    eq = 1.0
    peak = 1.0
    prev_L = LEV_HI
    k = 1.0
    for it in range(2):
        eq, peak, prev_L = 1.0, 1.0, LEV_HI
        for t in range(n):
            if rule == "fixed":
                Lt = LEV_HI
            else:
                dd = (eq / peak - 1.0) * 100.0
                if dd > DD_OUT:
                    Lt = LEV_HI
                elif dd > DD_IN:
                    Lt = LEV_LO
                else:
                    Lt = LEV_LO
                Lt = Lt * k
            cost = abs(Lt - prev_L) * gn[t] * BP / 1e4
            r = Lt * Mn[t] - (Lt - 1.0) * fn[t] - cost
            eq *= (1.0 + r)
            peak = max(peak, eq)
            L[t] = Lt
            out[t] = r
            prev_L = Lt
        if rule == "fixed":
            break
        k = LEV_HI / float(L.mean())
    return pd.Series(out, index=idx)


def block_boot(j: pd.DataFrame, seed: int = 7) -> float:
    """짝 블록 부트스트랩: dMDD = MDD(규칙) - MDD(고정) <= 0 인 비율."""
    a = j.iloc[:, 0].to_numpy(float)
    b = j.iloc[:, 1].to_numpy(float)
    n = len(a)
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / BLOCK))
    out = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n - BLOCK, nb)
        pos = np.concatenate([np.arange(s, s + BLOCK) for s in st])[:n]
        aa, bb = a[pos], b[pos]
        ea = np.cumprod(1.0 + aa)
        eb = np.cumprod(1.0 + bb)
        ma = float((ea / np.maximum.accumulate(ea) - 1.0).min()) * 100
        mb = float((eb / np.maximum.accumulate(eb) - 1.0).min()) * 100
        out[i] = ma - mb
    return float((out <= 0.0).mean()), float(np.median(out))


def get(x: pd.Series, win) -> pd.Series:
    lo, hi = pd.Period(win[0], "M"), pd.Period(win[1], "M")
    return x[(x.index >= lo) & (x.index <= hi)]


def main() -> dict:
    tb = S.tb_month()
    Wc, Wg, Wt, R0, chk = Q51.build(tb)
    # 총수익 규약 B: 카드가 이미 T-bill을 포함한다(total_with_cash 이중 가산 제거, 2026-11-22 정정)
    R = pd.DataFrame({"C0": R0["C0"],
                      "G": Q51.month_idx(S.gold_card(tb, BP)[0]),
                      "T": Q51.month_idx(S.tsmom_card(tb, BP)[0])}).reindex(R0.index).dropna()
    lo, hi = pd.Period(LO, "M"), pd.Period(HI, "M")
    m = (R.index >= lo) & (R.index <= hi)
    R = R[m]
    gross_all = (Q51.leg_turnover(Wc).reindex(R.index) * (1 / 3)
                 + Q51.leg_turnover(Wg).reindex(R.index) * (1 / 3)
                 + Q51.leg_turnover(Wt).reindex(R.index) * (1 / 3))

    mix = {"EQ3T": {"C0": 1 / 3, "G": 1 / 3, "T": 1 / 3},
           "LB1": {"C0": 0.5, "G": 0.0, "T": 0.5}}
    out = {"diag": {"tsmom_check": chk.to_dict(), "window": [LO, HI],
                    "note": "k는 고정점 두 번 반복. 감속 판단은 월말 자기자본 낙폭."},
           "baselines": {"B0": "10.98/-50.95/0.671 (q046)", "B1": "8.07/-29.07/0.717 (q046)",
                         "C0": "12.81/-26.36 (이 창 재계산, 규약 B)"},
           "books": {}}

    for nm, w in mix.items():
        M = (R * pd.Series(w)).sum(axis=1)
        if nm == "EQ3T":
            gross = gross_all
        else:
            gross = (Q51.leg_turnover(Wc).reindex(R.index) * 0.5
                     + Q51.leg_turnover(Wt).reindex(R.index) * 0.5)
        r_fix = run_path(M, tb, gross, "fixed")
        r_rule = run_path(M, tb, gross, "brake")
        j = pd.concat([r_rule, r_fix], axis=1, join="inner").dropna()
        j.columns = ["rule", "fixed"]
        p, med = block_boot(j)
        d = {"fixed": metrics(r_fix, tb), "rule": metrics(r_rule, tb),
             "p_dmdd_le0": round(p, 4), "boot_median_dmdd": round(med, 3)}
        d["d_cagr"] = round(d["rule"]["cagr"] - d["fixed"]["cagr"], 2)
        d["d_mdd"] = round(d["rule"]["mdd"] - d["fixed"]["mdd"], 2)
        for tag, win in (("H1", H1), ("H2", H2)):
            a, b = get(r_rule, win), get(r_fix, win)
            d[tag] = {"rule": metrics(a, tb), "fixed": metrics(b, tb)}
            d[tag]["d_mdd"] = round(d[tag]["rule"]["mdd"] - d[tag]["fixed"]["mdd"], 2)
            d[tag]["d_cagr"] = round(d[tag]["rule"]["cagr"] - d[tag]["fixed"]["cagr"], 2)
        sign_ok = (np.sign(d["H1"]["d_mdd"]) == np.sign(d["H2"]["d_mdd"])
                   and np.sign(d["H1"]["d_mdd"]) == np.sign(d["d_mdd"]))
        d["sign_ok"] = bool(sign_ok)
        d["pass"] = bool(d["d_mdd"] >= 0.05 and p < 0.10 and sign_ok and d["d_cagr"] >= -0.50)
        out["books"][nm] = d
        print(nm, json.dumps(d, ensure_ascii=False, default=float), flush=True)

    ok = [k for k, v in out["books"].items() if v["pass"]]
    out["verdict"] = ("채택: " + ", ".join(ok)) if ok else "기각: 두 책 다 문턱 미달"
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1,
                                                 default=float), encoding="utf-8")
    print(out["verdict"])
    return out


if __name__ == "__main__":
    main()
