#!/usr/bin/env python3
"""C122 코어 유휴 현금의 분기물 베이시스(C020) 배치.

사전등록 projects/coin/prereg.md §C122 (커밋 e4c64e7).
기준 = 코어 + cash*DTB3/365, 후보 = 코어 + cash.shift(1)*r_C020 - 5bp*|d cash|.
f = 100*(CAGR 후보 - CAGR 기준) %p.
통과 = f>=+2.00 and p<.05 and CI90 하한>0 and 반쪽 둘 다>0 and dMDD>=-3.00
미달 = f<=0 또는 반쪽 둘 다<=0 또는 dMDD<-6.00 (MDE<=4.00 일 때)
판별 불가 = MDE > 4.00
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ENG = ROOT / "projects" / "coin" / "code" / "v8"
RAW = ENG / "cache" / "raw"
sys.path.insert(0, str(ENG))
import config as C      # noqa: E402
import sleeve as S      # noqa: E402

START = pd.Timestamp("2020-04-24")
END = pd.Timestamp("2026-11-20")
SEED = 20261214
B = 2000
BLOCK = 20


def _stats(x: np.ndarray) -> tuple[float, float, float]:
    lg = np.cumsum(np.log1p(x))
    years = len(x) / C.ANN
    cap = 50.0
    cagr = float(np.expm1(min(lg[-1] / years, cap)))
    mdd = float(np.expm1(max((lg - np.maximum.accumulate(lg)).min(), -cap)))
    return cagr, mdd, (cagr / abs(mdd) if mdd else float("nan"))


def perf(r) -> dict:
    r = pd.Series(r).dropna().astype(float)
    cagr, mdd, calmar = _stats(r.to_numpy())
    return dict(cagr=cagr, mdd=mdd, calmar=calmar, n=int(len(r)),
                start=str(r.index[0].date()), end=str(r.index[-1].date()))


def cal(x: np.ndarray) -> float:
    return _stats(x)[0]


def core(c: pd.Series, fee: float) -> tuple[pd.Series, pd.Series]:
    g = S.diff_gate(c.index)
    target = S.w29(c) * pd.Series(np.where(g, 1.0, 0.5), c.index)
    held = target.shift(1)
    f = held.diff().abs().fillna(0) * fee
    r = held * c.pct_change(fill_method=None) - f
    return r, held


def dtb3(idx) -> pd.Series:
    d = pd.read_csv(RAW / "cash_DTB3.csv")
    d.columns = [c.strip().lower() for c in d.columns]
    d = d.rename(columns={"observation_date": "date"})
    d["date"] = pd.to_datetime(d["date"])
    rate = (d.set_index("date")["dtb3"].astype(float) / 100 / C.ANN).ffill()
    return rate.reindex(idx).ffill().fillna(0.0)


def books(c: pd.Series, carry: pd.Series, idx, fee: float = C.FEE,
          haircut: float = 1.0, base_dtb3: bool = True) -> dict:
    r_core, held = core(c, fee)
    h = held.loc[idx].astype(float)
    cash = (1.0 - h).clip(0.0, 1.0)
    y = dtb3(idx)
    rc = r_core.loc[idx]

    if base_dtb3:
        r_base = rc + cash * y
    else:
        r_base = rc.copy()

    cprev = cash.shift(1).fillna(cash.iloc[0])
    carry_col = carry.reindex(idx).fillna(0.0)
    cost = cprev.diff().abs().fillna(0.0) * fee
    r_cand = rc + cash * y + cprev * (haircut * carry_col) - cost
    return dict(core=rc, base=r_base, cand=r_cand, cash=cash, held=h)


def boot_paired(a: pd.Series, b: pd.Series, rng) -> np.ndarray:
    a = a.to_numpy()
    b = b.to_numpy()
    n = len(a)
    nb = int(np.ceil(n / BLOCK))
    obs = np.arange(n)
    out = np.empty(B)
    for i in range(B):
        st = rng.integers(0, n - BLOCK + 1, size=nb)
        ix = np.concatenate([obs[s:s + BLOCK] for s in st])[:n]
        out[i] = 100 * (cal(a[ix]) - cal(b[ix]))
    return out


def judge(bl: dict, label: str = "") -> dict:
    pb, pc = perf(bl["base"]), perf(bl["cand"])
    f = 100 * (pc["cagr"] - pb["cagr"])
    dmdd = 100 * (pc["mdd"] - pb["mdd"])
    n = len(bl["base"])
    half = n // 2
    b1, c1 = bl["base"].iloc[:half], bl["cand"].iloc[:half]
    b2, c2 = bl["base"].iloc[half:], bl["cand"].iloc[half:]
    f1 = 100 * (perf(c1)["cagr"] - perf(b1)["cagr"])
    f2 = 100 * (perf(c2)["cagr"] - perf(b2)["cagr"])
    rng = np.random.default_rng(SEED)
    pr = boot_paired(bl["cand"], bl["base"], rng)
    p_boot = float(((pr <= 0).sum() + 1) / (B + 1))
    mde = float(2.8 * pr.std(ddof=1))
    ci = [float(np.percentile(pr, 5)), float(np.percentile(pr, 95))]

    if mde > 4.0:
        v = "판별 불가"
    elif f >= 2.0 and p_boot < 0.05 and ci[0] > 0 and f1 > 0 and f2 > 0 and dmdd >= -3.0:
        v = "통과"
    elif f <= 0 or (f1 <= 0 and f2 <= 0) or dmdd < -6.0:
        v = "미달"
    else:
        v = "판별 불가"
    return dict(label=label, base=pb, cand=pc, f=float(f), dmdd=float(dmdd),
                f_h1=float(f1), f_h2=float(f2), p_boot=p_boot, ci90=ci,
                mde=mde, boot_sd=float(pr.std(ddof=1)), boot_mean=float(pr.mean()),
                half=dict(base1=perf(b1), base2=perf(b2), cand1=perf(c1), cand2=perf(c2)),
                window=dict(start=str(bl["base"].index[0].date()),
                            end=str(bl["base"].index[-1].date()), n=int(n),
                            split=str(bl["base"].index[half].date())),
                verdict=v)


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    ext_p = RAW / "btc_usd_ext_1d.csv"
    bn_p = RAW / "spot_btcusdt_binance_1d.csv"
    ext = pd.read_csv(ext_p, parse_dates=["date"], index_col="date")["close"].astype(float).sort_index()
    bn = pd.read_csv(bn_p, parse_dates=["date"], index_col="date")["close"].astype(float).sort_index()
    c020_p = RAW / "books" / "C020.csv"
    carry = pd.read_csv(c020_p, parse_dates=["date"], index_col="date")["net"].astype(float).dropna()
    bd = pd.read_csv(ROOT / "projects" / "coin" / "experiments" / "C092_three_way" / "book_daily.csv",
                     parse_dates=["date"]).set_index("date")
    carry_c005 = bd["c005"].astype(float).dropna()

    idx = ext.loc[START:END].index
    idx = idx.intersection(carry.index)
    out: dict = {"id": "C122", "prereg": "e4c64e7", "checks": {}}

    bl = books(ext, carry, idx)
    main_r = judge(bl, "main")
    out["main"] = main_r
    out["verdict"] = main_r["verdict"]

    b0 = ext.pct_change(fill_method=None).loc[idx]
    out["b0"] = perf(b0)
    out["basis_solo"] = perf(carry.loc[idx])
    out["carry_solo_c005"] = perf(carry_c005.reindex(idx).dropna())
    out["cash"] = dict(mean=float(bl["cash"].mean()), median=float(bl["cash"].median()),
                       full=int((bl["cash"] > 0.999).sum()), n=int(len(bl["cash"])))
    out["dtb3_annual_pct"] = float(dtb3(idx).mean() * C.ANN * 100)

    # 자기검정 1: 다리 끄면 두 책이 코어와 정확히 같다
    off = books(ext, carry * 0.0, idx, fee=0.0, haircut=0.0)
    out["checks"]["off_cand_vs_base_max_diff"] = float((off["cand"] - off["base"]).abs().max())
    cp = bl["cash"].shift(1).fillna(bl["cash"].iloc[0])
    leg = cp * carry.reindex(idx).fillna(0.0) - cp.diff().abs().fillna(0.0) * C.FEE
    out["checks"]["leg_reconstruction_max_diff"] = float(
        ((bl["cand"] - bl["base"]) - leg).abs().max())
    out["checks"]["leg_annual_pct"] = float(leg.mean() * C.ANN * 100)
    # 자기검정 2: 코어 계열이 엔진과 같다 (2020+ 겹침)
    _, _, _, r_eng = S.core_series()
    rc_bn, _ = core(bn, C.FEE)
    ix = rc_bn.dropna().index.intersection(r_eng.dropna().index)
    ix = ix[ix >= pd.Timestamp("2020-01-01")]
    out["checks"]["engine_max_diff"] = float((rc_bn.loc[ix] - r_eng.loc[ix]).abs().max())
    # 자기검정 3: 캐리 다리 평균 노출 = 현금 평균
    cprev = bl["cash"].shift(1).fillna(bl["cash"].iloc[0])
    out["checks"]["basis_exposure_mean"] = float(cprev.mean())
    out["checks"]["cash_mean"] = float(bl["cash"].mean())
    out["checks"]["basis_exposure_minus_cash"] = float(cprev.mean() - bl["cash"].mean())

    # 민감도 (판정 밖)
    sens = {}
    s_h = judge(books(ext, carry, idx, haircut=0.70), "s_haircut70")
    sens["s_haircut_70"] = s_h
    s_f = judge(books(ext, carry, idx, fee=0.0010), "s_fee10")
    sens["s_fee_10bp"] = s_f
    s_n = judge(books(ext, carry, idx, base_dtb3=False), "s_base_nocash")
    sens["s_base_no_interest"] = s_n
    out["sensitivity"] = sens

    out["data"] = dict(ext_rows=int(len(ext)), ext_first=str(ext.index[0].date()),
                       ext_last=str(ext.index[-1].date()), ext_sha256=sha(ext_p),
                       bn_sha256=sha(bn_p),
                       cash_dtb3_sha256=sha(RAW / "cash_DTB3.csv"),
                       c092_sha256=sha(ROOT / "projects" / "coin" / "experiments"
                                       / "C092_three_way" / "book_daily.csv"),
                       c020_sha256=sha(c020_p),
                       basis_rows=int(len(carry)), basis_first=str(carry.index[0].date()),
                       basis_last=str(carry.index[-1].date()))

    HERE.joinpath("result.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    print(json.dumps({k: out[k] for k in ("verdict", "main", "b0", "basis_solo", "carry_solo_c005", "cash", "dtb3_annual_pct")},
                     indent=2, ensure_ascii=False))
    for k, v in out["checks"].items():
        print(k, v)
    for k, v in out["sensitivity"].items():
        print(k, v["verdict"], round(v["f"], 4), round(v["dmdd"], 4), v["p_boot"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
