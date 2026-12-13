#!/usr/bin/env python3
"""C125 코인베이스 프리미엄이 BTC 다음 날 상승 우위를 표시하는가 (교차거래소 수요 게이지).

사전등록 projects/coin/prereg.md §C125 (커밋 4e4f90b).
p_t = 100 x ln(CB_t / BN_t), z = (p - 직전 252관측 평균)/직전 252관측 SD
f = 100 x [P(r_t>0 | z_{t-1} >= +0.50) - P(r_t>0 | z_{t-1} < +0.50)]  [pp]
통과 = f >= +6.00 and p_main < .05 and 반쪽 둘 다 > 0 and n_high >= 400.
미달 = f <= +2.00 or 반쪽 둘 다 <= 0.  MDE > 8.00pp 이면 판별 불가.
민감도 3칸(문턱 +0.25·+1.00·시차 2일)과 블록 5·40, 바이낸스 수익 계열 판은 판정 밖.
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
RAWC = ENG / "cache" / "raw"
DATA = ROOT / "data" / "raw"

START = pd.Timestamp("2018-04-26")
END = pd.Timestamp("2026-12-12")
HALF = pd.Timestamp("2022-08-19")
TH = 0.50
SEED = 20261214
NBOOT = 2000
BLOCK = 20
NSHIFT = 200


def load_close(path: Path) -> pd.Series:
    d = pd.read_csv(path, parse_dates=["date"], index_col="date")["close"]
    return d.astype(float).sort_index()


def premium(cb: pd.Series, bn: pd.Series) -> pd.Series:
    both = cb.index.intersection(bn.index)
    return 100.0 * np.log(cb.reindex(both) / bn.reindex(both))


def zscore(p: pd.Series) -> pd.Series:
    mu = p.rolling(252, min_periods=252).mean()
    sd = p.rolling(252, min_periods=252).std()
    return (p - mu) / sd


def stat(r: np.ndarray, hi: np.ndarray) -> dict:
    a, b = r[hi], r[~hi]
    pa, pb = float((a > 0).mean()), float((b > 0).mean())
    return dict(f=100.0 * (pa - pb), up_hi=pa, up_rest=pb, n_high=int(len(a)),
                n_rest=int(len(b)), mean_high_bp=1e4 * float(a.mean()),
                mean_rest_bp=1e4 * float(b.mean()),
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
        out[i] = 100.0 * ((a > 0).mean() - (b > 0).mean())
    return out


def main() -> int:
    ext = load_close(RAWC / "btc_usd_ext_1d.csv")
    cb = load_close(DATA / "btcusd_coinbase_1d.csv")
    bn = load_close(DATA / "btcusdt_binance_1d.csv")

    p = premium(cb, bn)
    z = zscore(p)

    df = pd.DataFrame({"c": ext}).loc[START:END]
    df["r"] = df["c"].pct_change(fill_method=None)
    grid = df.index
    zf = z.reindex(grid.union(z.index)).ffill()
    df["z1"] = zf.shift(1).reindex(grid)
    df["r_bn"] = bn.reindex(grid.union(bn.index)).ffill().reindex(grid).pct_change(fill_method=None)
    df = df.dropna(subset=["r", "z1"])
    r = df["r"].to_numpy()
    hi = (df["z1"].to_numpy() >= TH)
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
    for lab, th in (("th0.25", 0.25), ("th1.00", 1.00)):
        sens[lab] = stat(r, df["z1"].to_numpy() >= th)
    z2 = zf.shift(2).reindex(df.index)
    m2 = df["z1"].notna().to_numpy() & z2.notna().to_numpy()
    sens["lag2"] = stat(r[m2], z2.to_numpy()[m2] >= TH)
    for lab, blk in (("block5", 5), ("block40", 40)):
        b = boot(n, r, hi, blk, SEED + blk)
        sens[lab] = dict(f=obs["f"], p_boot=float((b <= 0).mean()), mde=2.8 * float(b.std(ddof=1)))
    keep = ~((idx >= pd.Timestamp("2020-03-01")) & (idx <= pd.Timestamp("2020-04-30")))
    sens["ex_covid"] = stat(r[keep], hi[keep])
    mb = df["r_bn"].notna().to_numpy()
    sens["r_binance"] = stat(df["r_bn"].to_numpy()[mb], hi[mb])

    # 자기검정
    left = pd.DataFrame({"d": df.index - pd.Timedelta(days=1)}).sort_values("d")
    right = pd.DataFrame({"d": z.index, "v": z.to_numpy()}).sort_values("d")
    rec = pd.merge_asof(left, right, on="d", direction="backward")["v"].to_numpy()
    # 두 번째 경로: 교집합 대신 수익 계열 날짜에 두 종가를 재색인
    p_alt = 100.0 * np.log(cb.reindex(grid.union(cb.index)).ffill().reindex(grid)
                           / bn.reindex(grid.union(bn.index)).ffill().reindex(grid))
    z_alt = zscore(p_alt).shift(1).reindex(df.index)
    chk = dict(
        signal_no_future=int(z.index.max() > df.index.max()),
        signal_rebuild_maxdiff=float(np.nanmax(np.abs(rec - df["z1"].to_numpy()))),
        shift0_identity=float(abs(stat(r, np.roll(hi, 0))["f"] - obs["f"])),
        counts_sum=int(obs["n_high"] + obs["n_rest"] - n),
        n_high_design=int(obs["n_high"]),
        premium_path_maxdiff=float(np.nanmax(np.abs(z_alt.to_numpy() - df["z1"].to_numpy()))),
    )

    if mde > 8.00:
        verdict = "판별 불가"
    elif (obs["f"] >= 6.00 and max(p_boot, p_null) < 0.05
          and halves["h1"]["f"] > 0 and halves["h2"]["f"] > 0 and obs["n_high"] >= 400):
        verdict = "상승 우위 표시 있음"
    elif obs["f"] <= 2.00 or (halves["h1"]["f"] <= 0 and halves["h2"]["f"] <= 0):
        verdict = "표시 없음"
    else:
        verdict = "판별 불가"

    out = dict(id="C125", prereg="4e4f90b", window=[str(START.date()), str(END.date())], n=n,
               start=str(idx[0].date()), end=str(idx[-1].date()), th=TH, obs=obs,
               p_boot=p_boot, p_null=p_null, p_main=max(p_boot, p_null), sd=sd, mde=mde,
               ci90=ci90, halves=halves, sens=sens, checks=chk, verdict=verdict,
               premium_pct=dict(mean=float(p.mean()), sd=float(p.std()),
                                last=float(p.iloc[-1])),
               raw=dict(cb_days=int(len(cb)), bn_days=int(len(bn)),
                        overlap=int(len(cb.index.intersection(bn.index)))))
    body = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True)
    (HERE / "result.json").write_text(body + "\n")
    md5 = hashlib.md5(body.encode()).hexdigest()
    (HERE / "result.md5").write_text(md5 + "\n")
    print(body)
    print("md5", md5)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
