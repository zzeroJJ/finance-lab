#!/usr/bin/env python3
"""C128 분기물 베이시스 레벨로 C020 베이시스 북의 배율 조절.

사전등록 projects/coin/prereg.md §C128 (커밋 b79109b).
f = 100*(CAGR 후보 - CAGR 대조) %p. 대조 = 같은 식에 m 대신 m 확장평균.
통과 = f>=+1.50 AND dMDD>=-1.00 AND p_boot<.10 AND 반쪽 둘 다 f>0.
판별 불가 = MDE > 2.00.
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
import config as C  # noqa: E402

SEED = 20261214
B = 2000
BLOCK = 20
ANN = 365.25


def _stats(x: np.ndarray) -> tuple[float, float, float]:
    lg = np.cumsum(np.log1p(x))
    years = len(x) / ANN
    cap = 50.0
    cagr = float(np.expm1(min(lg[-1] / years, cap)))
    mdd = float(np.expm1(max((lg - np.maximum.accumulate(lg)).min(), -cap)))
    return cagr, mdd, (cagr / abs(mdd) if mdd else float("nan"))


def perf(r) -> dict:
    r = pd.Series(r).dropna().astype(float)
    c, m, k = _stats(r.to_numpy())
    return dict(cagr=c, mdd=m, calmar=k, n=int(len(r)),
                start=str(r.index[0].date()), end=str(r.index[-1].date()))


def dtb3(idx) -> pd.Series:
    d = pd.read_csv(RAW / "cash_DTB3.csv")
    d.columns = [c.strip().lower() for c in d.columns]
    d = d.rename(columns={"observation_date": "date"})
    d["date"] = pd.to_datetime(d["date"])
    rate = (d.set_index("date")["dtb3"].astype(float) / 100 / ANN).ffill()
    return rate.reindex(idx).ffill().fillna(0.0)


def signal(panel: pd.DataFrame, win: int, lam: float, clip_hi: float | None,
           mode: str = "compound") -> pd.Series:
    if mode == "compound":
        b = (panel["F"] / panel["S"]) ** (365.0 / panel["dte"]) - 1.0
    else:
        b = (panel["F"] / panel["S"] - 1.0) * 365.0 / panel["dte"]
    b = b.where(panel["dte"] >= 7)
    b = b.ffill()
    if clip_hi is not None:
        b = b.clip(-0.50, clip_hi)
    mean = b.rolling(win, min_periods=win).mean().shift(1)
    sd = b.rolling(win, min_periods=win).std().shift(1)
    z = (b - mean) / sd.replace(0.0, np.nan)
    f = (z / 2.0).clip(-1.0, 1.0)
    return (1.0 + lam * f).clip(0.50, 1.50)


def books(rb: pd.Series, y: pd.Series, m: pd.Series, fee: float,
          borrow_bp: float) -> dict:
    ml = m.shift(1)
    mc = ml.expanding(min_periods=20).mean()
    cost = ml.diff().abs().fillna(0.0) * fee

    def leg(mm: pd.Series) -> pd.Series:
        up = (mm - 1.0).clip(lower=0.0)
        return (mm * rb + (1.0 - mm) * y - up * (y + borrow_bp / 1e4 / ANN) - cost)

    out = dict(cand=leg(ml), ctrl=leg(mc), m=ml, m_ctrl=mc)
    ok = out["cand"].notna() & out["ctrl"].notna() & out["m"].notna() & out["m_ctrl"].notna()
    return {k: v[ok] for k, v in out.items()}


def boot(a: pd.Series, b: pd.Series, rng) -> np.ndarray:
    a = a.to_numpy()
    b = b.to_numpy()
    n = len(a)
    nb = int(np.ceil(n / BLOCK))
    obs = np.arange(n)
    out = np.empty(B)
    for i in range(B):
        st = rng.integers(0, n - BLOCK + 1, size=nb)
        ix = np.concatenate([obs[s:s + BLOCK] for s in st])[:n]
        out[i] = 100 * (_stats(a[ix])[0] - _stats(b[ix])[0])
    return out


def judge(bl: dict, label: str = "main") -> dict:
    pc, pb = perf(bl["cand"]), perf(bl["ctrl"])
    f = 100 * (pc["cagr"] - pb["cagr"])
    dmdd = 100 * (pc["mdd"] - pb["mdd"])
    n = len(bl["cand"])
    h = n // 2
    f1 = 100 * (perf(bl["cand"].iloc[:h])["cagr"] - perf(bl["ctrl"].iloc[:h])["cagr"])
    f2 = 100 * (perf(bl["cand"].iloc[h:])["cagr"] - perf(bl["ctrl"].iloc[h:])["cagr"])
    rng = np.random.default_rng(SEED)
    pr = boot(bl["cand"], bl["ctrl"], rng)
    p_boot = float(((pr <= 0).sum() + 1) / (B + 1))
    mde = float(2.8 * pr.std(ddof=1))
    ci = [float(np.percentile(pr, 5)), float(np.percentile(pr, 95))]
    if mde > 2.0:
        v = "판별 불가"
    elif f >= 1.50 and dmdd >= -1.00 and p_boot < 0.10 and f1 > 0 and f2 > 0:
        v = "통과"
    elif mde <= 2.0:
        v = "미달"
    else:
        v = "판별 불가"
    return dict(label=label, cand=pc, ctrl=pb, f=float(f), dmdd=float(dmdd),
                f_h1=float(f1), f_h2=float(f2), p_boot=p_boot, ci90=ci,
                mde=mde, boot_sd=float(pr.std(ddof=1)),
                window=dict(start=str(bl["cand"].index[0].date()),
                            end=str(bl["cand"].index[-1].date()), n=int(n),
                            split=str(bl["cand"].index[h].date())),
                verdict=v)


def main() -> int:
    panel = pd.read_csv(ROOT / "projects" / "coin" / "experiments" / "C020" / "panel_daily.csv",
                        parse_dates=["date"]).set_index("date")
    book = pd.read_csv(ROOT / "projects" / "coin" / "experiments" / "C020" / "book_daily.csv",
                       parse_dates=["date"]).set_index("date")["net"].astype(float)
    ext = pd.read_csv(RAW / "btc_usd_ext_1d.csv", parse_dates=["date"], index_col="date")["close"].astype(float)

    # 저장된 basis 열은 단리 연율화 (F/S-1)*365/dte 다. 사전등록 식(복리)은 dte 가 작을 때
    # 폭발하므로 clip 으로만 다룬다. 저장 열과의 왕복 검사는 단리 식으로 한다.
    b_store = (panel["F"] / panel["S"] - 1.0) * 365.0 / panel["dte"]
    b_diff = float((b_store - panel["basis"]).abs().max())
    b_comp = (panel["F"] / panel["S"]) ** (365.0 / panel["dte"]) - 1.0
    dte1 = int((panel["dte"] < 7).sum())

    m = signal(panel, 252, 0.50, 1.00)
    idx = m.dropna().index.intersection(book.index)
    rb = book.reindex(idx).astype(float)
    # 자료 이상 규칙: |rb| > 5% 인 날 제외
    bad = rb.abs() > 0.05
    n_bad = int(bad.sum())
    idx = idx[~bad]
    rb = rb.loc[idx]
    y = dtb3(idx)
    m = m.loc[idx]

    out: dict = {"id": "C128", "prereg": "b79109b", "checks": {}}
    bl = books(rb, y, m, C.FEE, 50.0)
    out["main"] = judge(bl)
    out["verdict"] = out["main"]["verdict"]
    out["data"] = dict(basis_roundtrip_max_diff=b_diff, n_dte_lt_7=dte1,
                       compound_stored_max_diff_abs=float((b_comp - panel["basis"]).abs().median()),
                       n_days=int(len(idx)),
                       n_excluded_bad=n_bad, basis_mean_pct=float(panel.loc[idx, "basis"].mean()),
                       basis_median_pct=float(panel.loc[idx, "basis"].median()),
                       dte_min=int(panel.loc[idx, "dte"].min()))
    out["m"] = dict(mean=float(bl["m"].mean()), std=float(bl["m"].std()),
                    min=float(bl["m"].min()), max=float(bl["m"].max()),
                    hi_sat=float((bl["m"] > 1.4999).mean()), lo_sat=float((bl["m"] < 0.5001).mean()),
                    ctrl_mean=float(bl["m_ctrl"].mean()),
                    n_changes=int((bl["m"].diff().abs() > 1e-12).sum()),
                    n_days=int(len(bl["m"])))
    out["basis_solo"] = perf(rb)
    out["dtb3_annual_pct"] = float(y.mean() * ANN * 100)
    b0 = ext.pct_change(fill_method=None).loc[idx]
    out["b0"] = perf(b0)

    # 자기검정 1: m=1 상수면 후보가 베이시스 북 단독과 같다
    one = pd.Series(1.0, index=idx)
    o = books(rb, y, one, 0.0, 50.0)
    out["checks"]["m1_identity_max_diff"] = float((o["cand"] - rb).abs().max())
    # 자기검정 2: 하루 밀기 (m_lag_t == m_{t-1})
    mm_lag = m.shift(1).loc[bl["m"].index].iloc[1:]
    lag_ok = int((bl["m"].iloc[1:].to_numpy() == mm_lag.to_numpy()).all())
    out["checks"]["shift_check"] = lag_ok
    # 자기검정 3: 손계산 한 날
    d = idx[300]
    mm = float(bl["m"].loc[d])
    dp = idx[299]
    hand = mm * float(rb.loc[d]) + (1 - mm) * float(y.loc[d]) - max(mm - 1, 0) * (float(y.loc[d]) + 50 / 1e4 / ANN) - C.FEE * abs(mm - float(bl["m"].loc[dp]))
    out["checks"]["hand_calc_diff"] = float(abs(hand - float(bl["cand"].loc[d])))
    # 자기검정 4: 대조 배율이 후보 배율의 확장평균과 일치
    ex = m.loc[idx].shift(1).expanding(min_periods=20).mean().loc[bl["m"].index]
    out["checks"]["ctrl_is_expanding_mean"] = float((bl["m_ctrl"] - ex).abs().max())
    out["checks"]["n_cand_eq_ctrl"] = bool(bl["cand"].notna().sum() == bl["ctrl"].notna().sum())

    sens = {}
    sens["lam_0.25"] = judge(books(rb, y, signal(panel, 252, 0.25, 1.00).loc[idx], C.FEE, 50.0), "lam0.25")
    sens["lam_0.75"] = judge(books(rb, y, signal(panel, 252, 0.75, 1.00).loc[idx], C.FEE, 50.0), "lam0.75")
    sens["win_126"] = judge(books(rb, y, signal(panel, 126, 0.50, 1.00).loc[idx], C.FEE, 50.0), "win126")
    sens["borrow_0"] = judge(books(rb, y, m, C.FEE, 0.0), "borrow0")
    sens["no_clip"] = judge(books(rb, y, signal(panel, 252, 0.50, None).loc[idx], C.FEE, 50.0), "noclip")
    sens["signal_simple_ann"] = judge(books(rb, y, signal(panel, 252, 0.50, 1.00, "simple").loc[idx], C.FEE, 50.0), "simple")
    m22 = m.loc[m.index >= pd.Timestamp("2022-01-01")]
    idx22 = m22.index
    sens["start_2022"] = judge(books(book.reindex(idx22), dtb3(idx22), m22, C.FEE, 50.0), "start2022")
    keep = idx[rb.abs() <= 0.02]
    sens["drop_big_2pct"] = judge(books(rb.loc[keep], y.loc[keep], m.loc[keep], C.FEE, 50.0), "dropbig")
    out["sens"] = sens

    (HERE / "result.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("verdict", "data", "m", "basis_solo", "b0", "checks")}, indent=2, ensure_ascii=False))
    print(json.dumps(out["main"], indent=2, ensure_ascii=False))
    print(json.dumps({k: dict(f=v["f"], p=v["p_boot"], mde=v["mde"], h1=v["f_h1"], h2=v["f_h2"],
                              cagr=v["cand"]["cagr"], mdd=v["cand"]["mdd"], calmar=v["cand"]["calmar"],
                              ccagr=v["ctrl"]["cagr"]) for k, v in sens.items()}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
