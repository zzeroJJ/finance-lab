#!/usr/bin/env python3
"""C126 BTC 주말(토·일 UTC) 수익이 평일보다 낮은가 (달력 효과 첫 판).

사전등록 projects/coin/prereg.md §C126 (커밋 6143814).
f = 100 x [P(r_t>0 | w_t in {5,6}) - P(r_t>0 | w_t in {0..4})]  [pp]
통과 = f <= -6.00 and p_main < .05 and 반쪽 둘 다 < 0 and n_weekend >= 1,200.
표시 없음 = f >= -2.00 or 반쪽 둘 다 >= 0.  MDE > 8.00pp 이면 판별 불가.
민감도(토만·일만·2020+·코로나 제외), 블록 5·40, 책 진단은 판정 밖.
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
END = pd.Timestamp("2026-12-12")
HALF = pd.Timestamp("2019-07-10")
SEED = 20261214
NBOOT = 2000
BLOCK = 20
COST = 5e-4
TH_PASS = -6.00
TH_NULL = -2.00
MDE_MAX = 8.00
NMIN = 1200


def stat(r: np.ndarray, hi: np.ndarray) -> dict:
    a, b = r[hi], r[~hi]
    pa, pb = float((a > 0).mean()), float((b > 0).mean())
    return dict(f=100.0 * (pa - pb), up_weekend=pa, up_weekday=pb,
                n_weekend=int(len(a)), n_weekday=int(len(b)),
                mean_weekend_bp=1e4 * float(a.mean()),
                mean_weekday_bp=1e4 * float(b.mean()),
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
    df = pd.DataFrame({"c": raw}).loc[START:END]
    df["r"] = df["c"].pct_change(fill_method=None)
    df = df.dropna(subset=["r"])
    w = df.index.day_of_week.to_numpy()
    hi = w >= 5
    r = df["r"].to_numpy()
    n = len(df)
    obs = stat(r, hi)

    bs = boot(n, r, hi, BLOCK, SEED)
    p_boot = float((bs >= 0).mean())
    sd = float(bs.std(ddof=1))
    mde = 2.8 * sd
    ci90 = [float(np.percentile(bs, 5)), float(np.percentile(bs, 95))]

    # 위약: 요일 마스크 1~7일 이동 (7칸, p 최소 1/7 이라 판정에 쓰지 않음)
    fn = np.array([stat(r, np.roll(hi, k))["f"] for k in range(1, 8)])
    p_null7 = float((fn <= obs["f"]).mean())

    idx = df.index
    halves = {name: stat(r[m], hi[m]) for name, m in
              (("h1", idx <= HALF), ("h2", idx > HALF))}

    # 민감도 (판정 밖)
    sens = {}
    for lab, wd in (("sat_only", 5), ("sun_only", 6)):
        sel = w < 5
        a = r[w == wd]
        b = r[sel]
        sens[lab] = dict(f=100.0 * (float((a > 0).mean()) - float((b > 0).mean())),
                         up_part=float((a > 0).mean()), up_weekday=float((b > 0).mean()),
                         n_part=int(len(a)), n_weekday=int(len(b)),
                         mean_part_bp=1e4 * float(a.mean()),
                         mean_weekday_bp=1e4 * float(b.mean()))
    for lab, m in (("y2020", idx >= pd.Timestamp("2020-01-01")),):
        sens[lab] = stat(r[m], hi[m])
    keep = ~((idx >= pd.Timestamp("2020-03-01")) & (idx <= pd.Timestamp("2020-04-30")))
    sens["ex_covid"] = stat(r[keep], hi[keep])
    for lab, blk in (("block5", 5), ("block40", 40)):
        b = boot(n, r, hi, blk, SEED + blk)
        sens[lab] = dict(f=obs["f"], p_boot=float((b >= 0).mean()),
                         mde=2.8 * float(b.std(ddof=1)))
    # 평균 수익 차이의 HAC t 와 블록 부트스트랩 (판정 밖)
    m1 = float(r[hi].mean() - r[~hi].mean())
    d = np.where(hi, r - r[hi].mean(), r - r[~hi].mean())
    n1 = len(r[hi])
    L = 20
    g0 = float(np.dot(d, d)) / n
    g = g0
    for k in range(1, L + 1):
        g += 2.0 * (1.0 - k / (L + 1.0)) * float(np.dot(d[:-k], d[k:])) / n
    se_m = np.sqrt(max(g, 0.0) * (1.0 / n1 + 1.0 / (n - n1)))
    rng = np.random.default_rng(SEED + 7)
    starts_max = n - BLOCK + 1
    bm = np.empty(NBOOT)
    for i in range(NBOOT):
        s0 = rng.integers(0, starts_max, int(np.ceil(n / BLOCK)))
        ix = (s0[:, None] + np.arange(BLOCK)[None, :]).ravel()[:n]
        aa, bb = r[ix][hi[ix]], r[ix][~hi[ix]]
        bm[i] = 1e4 * (aa.mean() - bb.mean())
    sens["mean_diff"] = dict(f=1e4 * m1, hac_t=float(m1 / se_m) if se_m > 0 else float("nan"),
                             se_hac_bp=1e4 * float(se_m),
                             p_boot_mean=float((bm >= 0).mean()),
                             ci90_mean=[float(np.percentile(bm, 5)), float(np.percentile(bm, 95))],
                             mde_mean=2.8 * float(bm.std(ddof=1)))
    sens["full_sample_f"] = obs["f"]

    # 책 진단 (판정 밖): 코어, 주말 노출 0, 같은 평균 노출 정적
    gate = S.diff_gate(df.index)
    core = S.w29(df["c"]) * pd.Series(np.where(gate, 1.0, 0.5), df.index)
    mult = pd.Series(np.where(hi, 0.0, 1.0), df.index)
    rs = pd.Series(r, index=df.index)
    books = {}
    for lab, tgt in (("core", core), ("core_no_weekend", core * mult)):
        held = tgt.shift(1)
        if lab == "core_no_weekend":
            wbar = float(np.nanmean(held.to_numpy()))
        ret = (held * rs) - COST * held.diff().abs()
        ret = ret.dropna().to_numpy()
        books[lab] = dict(perf(ret), n_days=int(len(ret)),
                          mean_expo=float(np.nanmean(held.to_numpy())),
                          turnover=float(np.nansum(np.abs(held.diff().to_numpy()))))
    stat_ret = (wbar * rs).dropna().to_numpy()
    books["static_matched"] = dict(perf(stat_ret), n_days=int(len(stat_ret)),
                                   mean_expo=wbar)
    books["B0"] = dict(perf(r), n_days=n)

    # 자기검정
    w_chk = pd.DatetimeIndex(df.index).weekday.to_numpy()
    chk = dict(
        weekday_label_maxdiff=int(np.abs(w_chk - w).max()),
        counts_sum=int(obs["n_weekend"] + obs["n_weekday"] - n),
        n_weekend_1550=int(obs["n_weekend"]),
        shift0_identity=float(abs(stat(r, np.roll(hi, 0))["f"] - obs["f"])),
        decomp_resid=float(abs(sum(stat(r, np.roll(hi, k))["f"] for k in range(7)) + obs["f"])),
    )

    verdict = "판별 불가"
    if mde > MDE_MAX:
        verdict = "판별 불가"
    elif (obs["f"] <= TH_PASS and p_boot < 0.05 and halves["h1"]["f"] < 0
          and halves["h2"]["f"] < 0 and obs["n_weekend"] >= NMIN):
        verdict = "주말 약세 있음"
    elif obs["f"] >= TH_NULL or (halves["h1"]["f"] >= 0 and halves["h2"]["f"] >= 0):
        verdict = "표시 없음"

    out = dict(id="C126", prereg="6143814", window=[str(START.date()), str(END.date())], n=n,
               start=str(idx[0].date()), end=str(idx[-1].date()), obs=obs,
               p_boot=p_boot, p_null7=p_null7, p_main=p_boot, sd=sd, mde=mde, ci90=ci90,
               halves=halves, sens=sens, book=books, checks=chk, verdict=verdict)
    body = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True)
    (HERE / "result.json").write_text(body + "\n")
    md5 = hashlib.md5(body.encode()).hexdigest()
    (HERE / "result.md5").write_text(md5 + "\n")
    print(body)
    print("md5", md5)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
