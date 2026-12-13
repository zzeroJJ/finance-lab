#!/usr/bin/env python3
"""C123 전일 VIX 수준이 BTC 다음 날 하락률을 표시하는가 (교차자산 위험 게이트).

사전등록 projects/coin/prereg.md §C123 (커밋 bcb82c8).
f = 100 x [P(r_t<0 | v_{t-1} >= 25) - P(r_t<0 | v_{t-1} < 25)]  [pp]
통과 = f >= +6.00 and p_main < .05 and 반쪽 둘 다 > 0 and n_high >= 300.
미달 = f <= +2.00 or 반쪽 둘 다 <= 0.  MDE > 8.00pp 이면 판별 불가.
민감도 3칸(문턱 20·30·시차 2일)과 노출 게이트 판은 판정 밖.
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
sys.path.insert(0, str(ENG))
import sleeve as S  # noqa: E402

START = pd.Timestamp("2012-02-04")
END = pd.Timestamp("2026-12-11")
HALF = pd.Timestamp("2019-07-10")
TH = 25.0
SEED = 20261214
NBOOT = 2000
BLOCK = 20
NSHIFT = 200
COST = 5e-4


def vix_series() -> pd.Series:
    v = pd.read_csv(ROOT / "data" / "raw" / "cboe_vix_history.csv")
    d = pd.to_datetime(v["DATE"], format="%m/%d/%Y")
    s = pd.Series(v["CLOSE"].astype(float).to_numpy(), index=d).sort_index()
    return s[~s.index.duplicated(keep="last")]


def signal(cal: pd.DatetimeIndex, v: pd.Series, lag: int = 1) -> pd.Series:
    """v_{t-lag}: 날짜 <= t-lag 인 마지막 VIX 종가."""
    full = v.reindex(cal.union(v.index)).ffill().reindex(cal)
    return full.shift(lag)


def stat(r: np.ndarray, hi: np.ndarray) -> dict:
    a, b = r[hi], r[~hi]
    pa, pb = float((a < 0).mean()), float((b < 0).mean())
    return dict(f=100.0 * (pa - pb), down_high=pa, down_low=pb, n_high=int(len(a)),
                n_low=int(len(b)), mean_high_bp=1e4 * float(a.mean()),
                mean_low_bp=1e4 * float(b.mean()),
                meandiff_bp=1e4 * float(a.mean() - b.mean()))


def boot(n: int, r: np.ndarray, hi: np.ndarray, block: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    nblk = int(np.ceil(n / block))
    starts_max = n - block + 1
    out = np.empty(NBOOT)
    for i in range(NBOOT):
        s = rng.integers(0, starts_max, nblk)
        idx = (s[:, None] + np.arange(block)[None, :]).ravel()[:n]
        a, b = r[idx][hi[idx]], r[idx][~hi[idx]]
        out[i] = 100.0 * ((a < 0).mean() - (b < 0).mean())
    return out


def perf(r: np.ndarray) -> dict:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 365.25
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0)
    peak = np.maximum.accumulate(eq)
    mdd = float((eq / peak - 1.0).min())
    return dict(cagr=cagr, mdd=mdd, calmar=cagr / abs(mdd) if mdd < 0 else float("nan"))


def main() -> int:
    raw = pd.read_csv(ENG / "cache" / "raw" / "btc_usd_ext_1d.csv", parse_dates=["date"],
                      index_col="date")["close"].astype(float).sort_index()
    v = vix_series()
    df = pd.DataFrame({"c": raw}).loc[START:END]
    df["r"] = df["c"].pct_change(fill_method=None)
    df["v1"] = signal(df.index, v, 1)
    df["v2"] = signal(df.index, v, 2)
    df = df.dropna(subset=["r", "v1"])
    r = df["r"].to_numpy()
    hi = (df["v1"].to_numpy() >= TH)
    n = len(df)
    obs = stat(r, hi)

    bs = boot(n, r, hi, BLOCK, SEED)
    p_boot = float((bs <= 0).mean())
    sd = float(bs.std(ddof=1))
    mde = 2.8 * sd
    ci90 = [float(np.percentile(bs, 5)), float(np.percentile(bs, 95))]

    rng = np.random.default_rng(SEED + 1)
    shifts = np.concatenate([np.arange(1, NSHIFT + 1), rng.integers(1, n, NSHIFT)])
    fnull = np.array([stat(r, np.roll(hi, k))["f"] for k in shifts])
    p_null = float((fnull >= obs["f"]).mean())

    idx = df.index
    halves = {}
    for name, m in (("h1", idx <= HALF), ("h2", idx > HALF)):
        halves[name] = stat(r[m], hi[m])

    # 민감도 (판정 밖)
    sens = {}
    for lab, th in (("th20", 20.0), ("th30", 30.0)):
        h = (df["v1"].to_numpy() >= th)
        sens[lab] = stat(r, h)
    h2 = (df["v2"].to_numpy() >= TH)
    m2 = df["v2"].notna().to_numpy()
    sens["lag2"] = stat(r[m2], h2[m2])
    for lab, blk in (("block5", 5), ("block40", 40)):
        b = boot(n, r, hi, blk, SEED + blk)
        sens[lab] = dict(f=obs["f"], p_boot=float((b <= 0).mean()), mde=2.8 * float(b.std(ddof=1)))
    # 2020-03~04 제외 (판정 밖)
    keep = ~((idx >= pd.Timestamp("2020-03-01")) & (idx <= pd.Timestamp("2020-04-30")))
    sens["ex_covid"] = stat(r[keep], hi[keep])

    # 노출 게이트 판 (판정 밖): 코어 배율 1.0/0.5, v_{t-1}>=25 면 0.5
    gate = S.diff_gate(df.index)
    base = S.w29(df["c"]) * pd.Series(np.where(gate, 1.0, 0.5), df.index)
    mult = pd.Series(np.where(hi, 0.5, 1.0), df.index)
    books = {"core": base, "core_vix": base * mult}
    book = {}
    for lab, tgt in books.items():
        held = tgt.shift(1)
        rs = pd.Series(r, index=df.index)
        ret = (held * rs) - COST * held.diff().abs()
        ret = ret.dropna().to_numpy()
        book[lab] = dict(perf(ret), n_days=int(len(ret)), mean_expo=float(np.nanmean(held.to_numpy())),
                         turnover=float(np.nansum(np.abs(held.diff().to_numpy()))))
    book["B0"] = dict(perf(r), n_days=n)

    # 자기검정
    raw_idx = raw.loc[START:END].index
    v_chk = signal(raw_idx, v, 1).reindex(df.index)
    fut = float((v_chk.to_numpy() > 1e9).sum())
    chk = dict(
        signal_no_future=fut,
        signal_rebuild_maxdiff=float(np.nanmax(np.abs(v_chk.to_numpy() - df["v1"].to_numpy()))),
        shift0_identity=float(abs(stat(r, np.roll(hi, 0))["f"] - obs["f"])),
        counts_sum=int(obs["n_high"] + obs["n_low"] - n),
        n_high_585=int(obs["n_high"]),
    )

    verdict = "판별 불가"
    if mde > 8.00:
        verdict = "판별 불가"
    elif (obs["f"] >= 6.00 and max(p_boot, p_null) < 0.05
          and halves["h1"]["f"] > 0 and halves["h2"]["f"] > 0 and obs["n_high"] >= 300):
        verdict = "위험 국면 표시 있음"
    elif obs["f"] <= 2.00 or (halves["h1"]["f"] <= 0 and halves["h2"]["f"] <= 0):
        verdict = "표시 없음"

    out = dict(id="C123", prereg="bcb82c8", window=[str(START.date()), str(END.date())], n=n,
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
