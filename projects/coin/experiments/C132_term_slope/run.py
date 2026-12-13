#!/usr/bin/env python3
"""C132 베이시스 기간구조 경사로 C020 베이시스 북 배율 조절.

사전등록 projects/coin/prereg.md §C132 (커밋 681811c).
s = b_far - b_near (%p/년), b = (F/S-1)*365/dte, 각 다리 clip [-0.50, +1.00].
z = (s - 직전 252관측 평균)/SD, f = clip(z/2,-1,1), m = clip(1+0.50 f, 0.50, 1.50).
f_stat = 100*(CAGR 후보 - CAGR 대조) %p, 대조 = m 의 확장평균.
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
CACHE = ENG / "cache" / "raw"
QDIR = ROOT / "data" / "raw" / "deribit_quarterly"
sys.path.insert(0, str(ENG))
import config as C  # noqa: E402

SEED = 20261214
B = 2000
BLOCK = 20
ANN = 365.25
MON = {m: i for i, m in enumerate(["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL",
                                   "AUG", "SEP", "OCT", "NOV", "DEC"], 1)}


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
    d = pd.read_csv(CACHE / "cash_DTB3.csv")
    d.columns = [c.strip().lower() for c in d.columns]
    d = d.rename(columns={"observation_date": "date"})
    d["date"] = pd.to_datetime(d["date"])
    rate = (d.set_index("date")["dtb3"].astype(float) / 100 / ANN).ffill()
    return rate.reindex(idx).ffill().fillna(0.0)


def term_panel() -> pd.DataFrame:
    frames = []
    for f in sorted(QDIR.glob("BTC-*.csv")):
        tail = f.stem.split("-")[1]
        exp = pd.Timestamp(2000 + int(tail[5:]), MON[tail[2:5]], int(tail[:2]))
        d = pd.read_csv(f)
        d["date"] = pd.to_datetime(d["date"])
        d["name"] = f.stem
        d["expiry"] = exp
        frames.append(d[["date", "close", "name", "expiry"]])
    q = pd.concat(frames, ignore_index=True)
    q["dte"] = (q["expiry"] - q["date"]).dt.days
    q = q[(q["dte"] >= 7) & (q["close"] > 0)]
    spot = pd.read_csv(CACHE / "btc_usd_ext_1d.csv", parse_dates=["date"],
                       index_col="date")["close"].astype(float)
    q["S"] = q["date"].map(spot)
    q = q.dropna(subset=["S"])
    q["b"] = ((q["close"] / q["S"] - 1.0) * 365.0 / q["dte"]).clip(-0.50, 1.00)
    near = q[q["dte"] >= 14].sort_values(["date", "dte"]).groupby("date").first()
    far = q[q["dte"] >= 60].sort_values(["date", "dte"]).groupby("date").last()
    df = pd.DataFrame({"b_near": near["b"], "b_far": far["b"],
                       "dte_near": near["dte"], "dte_far": far["dte"],
                       "n_near": near["name"], "n_far": far["name"]}).dropna()
    df = df[(df["n_near"] != df["n_far"]) & ((df["dte_far"] - df["dte_near"]) >= 30)]
    df["s"] = (df["b_far"] - df["b_near"]) * 100.0
    return df


def signal(s: pd.Series, win: int = 252) -> pd.Series:
    mean = s.rolling(win, min_periods=win).mean().shift(1)
    sd = s.rolling(win, min_periods=win).std().shift(1)
    z = (s - mean) / sd.replace(0.0, np.nan)
    f = (z / 2.0).clip(-1.0, 1.0)
    return (1.0 + 0.50 * f).clip(0.50, 1.50), z


def books(rb: pd.Series, y: pd.Series, m: pd.Series, fee: float, borrow_bp: float) -> dict:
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
    tp = term_panel()
    m_full, z_full = signal(tp["s"], 252)
    book = pd.read_csv(ROOT / "projects" / "coin" / "experiments" / "C020" / "book_daily.csv",
                       parse_dates=["date"]).set_index("date")["net"].astype(float)
    idx = m_full.dropna().index.intersection(book.index)
    rb_all = book.reindex(idx).astype(float)
    bad = rb_all.abs() > 0.05
    n_bad = int(bad.sum())
    idx = idx[~bad]
    rb, y, m, z = rb_all.loc[idx], dtb3(idx), m_full.loc[idx], z_full.loc[idx]

    out: dict = {"id": "C132", "prereg": "681811c", "checks": {}}
    bl = books(rb, y, m, C.FEE, 50.0)
    out["main"] = judge(bl)
    out["verdict"] = out["main"]["verdict"]
    out["data"] = dict(n_days=int(len(idx)), n_excluded_bad=n_bad,
                       term_days=int(len(tp)), term_start=str(tp.index.min().date()),
                       term_end=str(tp.index.max().date()),
                       dte_near_median=float(tp["dte_near"].median()),
                       dte_far_median=float(tp["dte_far"].median()),
                       slope_mean=float(tp["s"].mean()), slope_sd=float(tp["s"].std()),
                       slope_p5=float(tp["s"].quantile(.05)), slope_p95=float(tp["s"].quantile(.95)))
    out["m"] = dict(mean=float(bl["m"].mean()), std=float(bl["m"].std()),
                    min=float(bl["m"].min()), max=float(bl["m"].max()),
                    hi_sat=float((bl["m"] > 1.4999).mean()), lo_sat=float((bl["m"] < 0.5001).mean()),
                    ctrl_mean=float(bl["m_ctrl"].mean()),
                    n_changes=int((bl["m"].diff().abs() > 1e-12).sum()), n_days=int(len(bl["m"])))
    out["book_solo"] = perf(rb)
    out["dtb3_annual_pct"] = float(y.mean() * ANN * 100)
    ext = pd.read_csv(CACHE / "btc_usd_ext_1d.csv", parse_dates=["date"], index_col="date")["close"].astype(float)
    out["b0"] = perf(ext.pct_change(fill_method=None).loc[idx])
    out["diag"] = dict(corr_s_bfar=float(tp.loc[idx, "s"].corr(tp.loc[idx, "b_far"])),
                       corr_s_blevel=float(tp.loc[idx, "b_far"].corr(tp.loc[idx, "b_near"])))

    # 경사 5분위별 다음 20거래일 북 누적수익 (판정 아님)
    fwd = (1 + rb).rolling(20).apply(np.prod, raw=True).shift(-20) - 1
    q = pd.qcut(tp.loc[idx, "s"], 5, labels=False)
    out["diag"]["quintile_fwd20_bp"] = [float(fwd[q == k].mean() * 1e4) for k in range(5) if (q == k).any()]

    # 자기검정
    one = pd.Series(1.0, index=idx)
    o = books(rb, y, one, 0.0, 50.0)
    out["checks"]["m1_identity_max_diff"] = float((o["cand"] - rb).abs().max())
    mm_lag = m.shift(1).loc[bl["m"].index].iloc[1:]
    out["checks"]["shift_check"] = int((bl["m"].iloc[1:].to_numpy() == mm_lag.to_numpy()).all())
    d, dp = idx[300], idx[299]
    mm = float(bl["m"].loc[d])
    hand = mm * float(rb.loc[d]) + (1 - mm) * float(y.loc[d]) - max(mm - 1, 0) * (float(y.loc[d]) + 50 / 1e4 / ANN) - C.FEE * abs(mm - float(bl["m"].loc[dp]))
    out["checks"]["hand_calc_diff"] = float(abs(hand - float(bl["cand"].loc[d])))
    ex = m.loc[idx].shift(1).expanding(min_periods=20).mean().loc[bl["m"].index]
    out["checks"]["ctrl_is_expanding_mean"] = float((bl["m_ctrl"] - ex).abs().max())
    # 경사 손재계산: 첫 유효일 한 날을 원자료에서 다시 만든다
    day = idx[0]
    spot = pd.read_csv(CACHE / "btc_usd_ext_1d.csv", parse_dates=["date"], index_col="date")["close"].astype(float)
    rows = []
    for f in sorted(QDIR.glob("BTC-*.csv")):
        tail = f.stem.split("-")[1]
        exp = pd.Timestamp(2000 + int(tail[5:]), MON[tail[2:5]], int(tail[:2]))
        dd = pd.read_csv(f)
        dd["date"] = pd.to_datetime(dd["date"])
        r = dd[dd["date"] == day]
        if len(r):
            dte = (exp - day).days
            if dte >= 7:
                rows.append((f.stem, dte, float(r["close"].iloc[0])))
    S = float(spot.loc[day])
    near = min([r for r in rows if r[1] >= 14], key=lambda x: x[1])
    far = max([r for r in rows if r[1] >= 60], key=lambda x: x[1])
    bcalc = lambda r: float(np.clip((r[2] / S - 1) * 365.0 / r[1], -0.50, 1.00))
    s_hand = (bcalc(far) - bcalc(near)) * 100
    out["checks"]["slope_hand_calc_diff"] = float(abs(s_hand - float(tp.loc[day, "s"])))
    out["checks"]["slope_hand_day"] = str(day.date())

    sens = {}
    for lab, mm_ in (("lam_0.25", (1 + 0.25 * (z / 2).clip(-1, 1)).clip(0.5, 1.5)),
                     ("lam_0.75", (1 + 0.75 * (z / 2).clip(-1, 1)).clip(0.5, 1.5))):
        sens[lab] = judge(books(rb, y, mm_.loc[idx], C.FEE, 50.0), lab)
    m126, _ = signal(tp["s"], 126)
    sens["win_126"] = judge(books(rb, y, m126.loc[idx], C.FEE, 50.0), "win126")
    sens["borrow_0"] = judge(books(rb, y, m, C.FEE, 0.0), "borrow0")
    # 클리핑 없음 신호
    tp2 = tp.copy()
    tp2["s"] = tp2["s"]  # 클리핑은 다리 단위라 s 재계산으로 대체 불가, 다리 clip 전 값을 복원
    frames = []
    for f in sorted(QDIR.glob("BTC-*.csv")):
        tail = f.stem.split("-")[1]
        exp = pd.Timestamp(2000 + int(tail[5:]), MON[tail[2:5]], int(tail[:2]))
        dd = pd.read_csv(f)
        dd["date"] = pd.to_datetime(dd["date"])
        dd["name"] = f.stem
        dd["expiry"] = exp
        frames.append(dd[["date", "close", "name", "expiry"]])
    q = pd.concat(frames, ignore_index=True)
    q["dte"] = (q["expiry"] - q["date"]).dt.days
    q = q[(q["dte"] >= 7) & (q["close"] > 0)]
    sp = pd.read_csv(CACHE / "btc_usd_ext_1d.csv", parse_dates=["date"], index_col="date")["close"].astype(float)
    q["S"] = q["date"].map(sp)
    q = q.dropna(subset=["S"])
    q["b"] = (q["close"] / q["S"] - 1.0) * 365.0 / q["dte"]
    nr = q[q["dte"] >= 14].sort_values(["date", "dte"]).groupby("date").first()
    fr = q[q["dte"] >= 60].sort_values(["date", "dte"]).groupby("date").last()
    d2 = pd.DataFrame({"b_near": nr["b"], "b_far": fr["b"], "n_near": nr["name"], "n_far": fr["name"],
                       "dte_near": nr["dte"], "dte_far": fr["dte"]}).dropna()
    d2 = d2[(d2["n_near"] != d2["n_far"]) & ((d2["dte_far"] - d2["dte_near"]) >= 30)]
    s_nc = (d2["b_far"] - d2["b_near"]) * 100.0
    m_nc, _ = signal(s_nc, 252)
    keep = idx.intersection(m_nc.dropna().index)
    sens["no_clip"] = judge(books(rb.loc[keep], y.loc[keep], m_nc.loc[keep], C.FEE, 50.0), "noclip")
    out["sens"] = sens

    (HERE / "result.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("verdict", "data", "m", "book_solo", "b0", "diag", "checks")}, indent=2, ensure_ascii=False))
    print(json.dumps(out["main"], indent=2, ensure_ascii=False))
    print(json.dumps({k: dict(f=v["f"], p=v["p_boot"], mde=v["mde"], h1=v["f_h1"], h2=v["f_h2"],
                              cagr=v["cand"]["cagr"], mdd=v["cand"]["mdd"], calmar=v["cand"]["calmar"],
                              ccagr=v["ctrl"]["cagr"]) for k, v in sens.items()}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
