#!/usr/bin/env python3
"""C124 전일 펀딩 z 가 BTC 다음 날 상승률을 표시하는가 (크립토 내부 심리 게이지).

사전등록 projects/coin/prereg.md §C124 (커밋 2cb2fdd).
f = 100 x [P(r_t>0 | z_{t-1} <= -0.50) - P(r_t>0 | z_{t-1} > -0.50)]  [pp]
통과 = f >= +6.00 and p_main < .05 and 반쪽 둘 다 > 0 and n_low >= 400.
미달 = f <= +2.00 or 반쪽 둘 다 <= 0.  MDE > 8.00pp 이면 판별 불가.
민감도 3칸(문턱 -1.00·음수 펀딩 라벨·3일 스무딩)과 노출 게이트 판은 판정 밖.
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
import sleeve as S  # noqa: E402

START = pd.Timestamp("2020-05-12")
END = pd.Timestamp("2026-10-31")
HALF = pd.Timestamp("2023-08-07")
TH = -0.50
SEED = 20261214
NBOOT = 2000
BLOCK = 20
NSHIFT = 200
COST = 5e-4


def daily_funding() -> pd.Series:
    d = pd.read_csv(ROOT / "data" / "raw" / "um" / "fr" / "BTCUSDT.csv", header=None)
    t = pd.to_numeric(d[0], errors="coerce")
    keep = t.notna()
    idx = pd.to_datetime(t[keep].astype("int64"), unit="ms").dt.normalize()
    s = pd.Series(d.iloc[:, 2].astype(float).to_numpy()[keep.to_numpy()], idx)
    return s.groupby(level=0).sum().sort_index()


def zscore(f: pd.Series, smooth: int = 7) -> pd.Series:
    s = f.rolling(smooth).mean()
    mu = s.rolling(252, min_periods=126).mean()
    sd = s.rolling(252, min_periods=126).std()
    return (s - mu) / sd


def stat(r: np.ndarray, lo: np.ndarray) -> dict:
    a, b = r[lo], r[~lo]
    pa, pb = float((a > 0).mean()), float((b > 0).mean())
    return dict(f=100.0 * (pa - pb), up_low=pa, up_rest=pb, n_low=int(len(a)),
                n_rest=int(len(b)), mean_low_bp=1e4 * float(a.mean()),
                mean_rest_bp=1e4 * float(b.mean()),
                meandiff_bp=1e4 * float(a.mean() - b.mean()))


def boot(n: int, r: np.ndarray, lo: np.ndarray, block: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    nblk = int(np.ceil(n / block))
    starts_max = n - block + 1
    out = np.empty(NBOOT)
    for i in range(NBOOT):
        s = rng.integers(0, starts_max, nblk)
        idx = (s[:, None] + np.arange(block)[None, :]).ravel()[:n]
        a, b = r[idx][lo[idx]], r[idx][~lo[idx]]
        out[i] = 100.0 * ((a > 0).mean() - (b > 0).mean())
    return out


def perf(r: np.ndarray) -> dict:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 365.25
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0)
    peak = np.maximum.accumulate(eq)
    mdd = float((eq / peak - 1.0).min())
    return dict(cagr=cagr, mdd=mdd, calmar=cagr / abs(mdd) if mdd < 0 else float("nan"))


def main() -> int:
    raw = pd.read_csv(RAW / "btc_usd_ext_1d.csv", parse_dates=["date"],
                      index_col="date")["close"].astype(float).sort_index()
    f = daily_funding()
    zf = zscore(f, 7)
    zf3 = zscore(f, 3)
    df = pd.DataFrame({"c": raw}).loc[START:END]
    df["r"] = df["c"].pct_change(fill_method=None)
    grid = df.index
    full = zf.reindex(grid.union(zf.index)).ffill()
    df["z1"] = full.shift(1).reindex(grid)
    full3 = zf3.reindex(grid.union(zf3.index)).ffill()
    df["z3"] = full3.shift(1).reindex(grid)
    ffull = f.reindex(grid.union(f.index)).ffill()
    df["f1"] = ffull.shift(1).reindex(grid)
    df = df.dropna(subset=["r", "z1"])
    r = df["r"].to_numpy()
    lo = (df["z1"].to_numpy() <= TH)
    n = len(df)
    obs = stat(r, lo)

    bs = boot(n, r, lo, BLOCK, SEED)
    p_boot = float((bs <= 0).mean())
    sd = float(bs.std(ddof=1))
    mde = 2.8 * sd
    ci90 = [float(np.percentile(bs, 5)), float(np.percentile(bs, 95))]

    rng = np.random.default_rng(SEED + 1)
    shifts = np.concatenate([np.arange(1, NSHIFT + 1), rng.integers(1, n, NSHIFT)])
    fnull = np.array([stat(r, np.roll(lo, k))["f"] for k in shifts])
    p_null = float((fnull >= obs["f"]).mean())

    idx = df.index
    halves = {}
    for name, m in (("h1", idx <= HALF), ("h2", idx > HALF)):
        halves[name] = stat(r[m], lo[m])

    # 민감도 (판정 밖)
    sens = {}
    for lab, th in (("th-1.00", -1.00), ("th0.00", 0.00)):
        sens[lab] = stat(r, df["z1"].to_numpy() <= th)
    neg = df["f1"].to_numpy() < 0.0
    sens["neg_label"] = stat(r, neg)
    m3 = df["z3"].notna().to_numpy()
    sens["smooth3"] = stat(r[m3], df["z3"].to_numpy()[m3] <= TH)
    for lab, blk in (("block5", 5), ("block40", 40)):
        b = boot(n, r, lo, blk, SEED + blk)
        sens[lab] = dict(f=obs["f"], p_boot=float((b <= 0).mean()), mde=2.8 * float(b.std(ddof=1)))
    keep = ~((idx >= pd.Timestamp("2020-03-01")) & (idx <= pd.Timestamp("2020-04-30")))
    sens["ex_covid"] = stat(r[keep], lo[keep])

    # 노출 게이트 판 (판정 밖): 저펀딩 날 코어 1.5배, 그 밖 1.0배
    gate = S.diff_gate(df.index)
    base = S.w29(df["c"]) * pd.Series(np.where(gate, 1.0, 0.5), df.index)
    mult = pd.Series(np.where(lo, 1.5, 1.0), df.index)
    books = {"core": base, "core_fund": base * mult}
    book = {}
    rs = pd.Series(r, index=df.index)
    for lab, tgt in books.items():
        held = tgt.shift(1)
        ret = (held * rs) - COST * held.diff().abs()
        ret = ret.dropna().to_numpy()
        book[lab] = dict(perf(ret), n_days=int(len(ret)), mean_expo=float(np.nanmean(held.to_numpy())),
                         turnover=float(np.nansum(np.abs(held.diff().to_numpy()))))
    book["B0"] = dict(perf(r), n_days=n)

    # 자기검정
    left = pd.DataFrame({"d": df.index - pd.Timedelta(days=1)}).sort_values("d")
    right = pd.DataFrame({"d": zf.index, "v": zf.to_numpy()}).sort_values("d")
    rec = pd.merge_asof(left, right, on="d", direction="backward")["v"].to_numpy()
    fut = int((zf.index.max() > df.index.max()))
    chk = dict(
        signal_no_future=fut,
        signal_rebuild_maxdiff=float(np.nanmax(np.abs(rec - df["z1"].to_numpy()))),
        shift0_identity=float(abs(stat(r, np.roll(lo, 0))["f"] - obs["f"])),
        counts_sum=int(obs["n_low"] + obs["n_rest"] - n),
        n_low_793=int(obs["n_low"]),
    )

    verdict = "판별 불가"
    if mde > 8.00:
        verdict = "판별 불가"
    elif (obs["f"] >= 6.00 and max(p_boot, p_null) < 0.05
          and halves["h1"]["f"] > 0 and halves["h2"]["f"] > 0 and obs["n_low"] >= 400):
        verdict = "상승 우위 표시 있음"
    elif obs["f"] <= 2.00 or (halves["h1"]["f"] <= 0 and halves["h2"]["f"] <= 0):
        verdict = "표시 없음"

    out = dict(id="C124", prereg="2cb2fdd", window=[str(START.date()), str(END.date())], n=n,
               start=str(idx[0].date()), end=str(idx[-1].date()), th=TH, obs=obs,
               p_boot=p_boot, p_null=p_null, p_main=max(p_boot, p_null), sd=sd, mde=mde,
               ci90=ci90, halves=halves, sens=sens, book=book, checks=chk, verdict=verdict)
    body = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True)
    (HERE / "result.json").write_text(body + "\n")
    md5 = hashlib.md5(body.encode()).hexdigest()
    (HERE / "result.md5").write_text(md5 + "\n")
    print(body)
    print("md5", md5)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
