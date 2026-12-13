#!/usr/bin/env python3
"""C121 BTC 코어 마스크(노출 0일)가 ETH 수익에도 하락 집중을 표시하는가.

사전등록 projects/coin/prereg.md §C121 (커밋 396ef80).
f = 100 x [P(r_ETH,t<0 | held_BTC,t=0) - P(r_ETH,t<0 | held_BTC,t>0)]  [pp]
공통 위험 국면 = f >= +3.00 and p_main < .05 and 반쪽 둘 다 > 0 and n_flat >= 500
BTC 고유 = f <= +1.00 or 반쪽 둘 다 <= 0
MDE > 4.00pp 이면 판별 불가. 민감도는 판정 밖.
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
import config as C  # noqa: E402

START = pd.Timestamp("2018-02-05")
END = pd.Timestamp("2026-12-12")
BTC_START = pd.Timestamp("2012-02-04")
SEED = 20261214
NBOOT = 2000
BLOCK = 20
NSHIFT = 200
MIN_FLAT = 500
MDE_MAX = 4.00


def btc_close() -> pd.Series:
    return pd.read_csv(ENG / "cache" / "raw" / "btc_usd_ext_1d.csv", parse_dates=["date"],
                       index_col="date")["close"].astype(float).sort_index()


def mask_of(c: pd.Series) -> pd.DataFrame:
    gate = pd.Series(np.where(diff_gate(c.index), 1.0, 0.5), c.index)
    target = w29(c) * gate
    return pd.DataFrame({"target": target, "held": target.shift(1)})


def diff_gate(idx: pd.DatetimeIndex) -> np.ndarray:
    import sleeve as S
    return S.diff_gate(idx)


def w29(c: pd.Series) -> pd.Series:
    import sleeve as S
    return S.w29(c)


def stat(r: np.ndarray, flat: np.ndarray) -> dict:
    a, b = r[flat], r[~flat]
    pa, pb = float((a < 0).mean()), float((b < 0).mean())
    return dict(f=100.0 * (pa - pb), down_flat=pa, down_hold=pb, n_flat=int(len(a)),
                n_hold=int(len(b)), mean_flat_bp=1e4 * float(a.mean()),
                mean_hold_bp=1e4 * float(b.mean()),
                meandiff_bp=1e4 * float(a.mean() - b.mean()))


def boot(r: np.ndarray, flat: np.ndarray, block: int, seed: int) -> np.ndarray:
    n = len(r)
    rng = np.random.default_rng(seed)
    nblk = int(np.ceil(n / block))
    starts_max = n - block + 1
    out = np.empty(NBOOT)
    for i in range(NBOOT):
        s = rng.integers(0, starts_max, nblk)
        idx = (s[:, None] + np.arange(block)[None, :]).ravel()[:n]
        a, b = r[idx][flat[idx]], r[idx][~flat[idx]]
        out[i] = 100.0 * ((a < 0).mean() - (b < 0).mean())
    return out


def null_p(r: np.ndarray, flat: np.ndarray, obs_f: float, seed: int) -> float:
    n = len(r)
    rng = np.random.default_rng(seed)
    shifts = np.concatenate([np.arange(1, NSHIFT + 1), rng.integers(1, n, NSHIFT)])
    fnull = np.array([stat(r, np.roll(flat, k))["f"] for k in shifts])
    return float((fnull >= obs_f).mean())


def run(name: str, r_asset: pd.Series, held_btc: pd.Series, lo, hi, half) -> dict:
    d = pd.DataFrame({"r": r_asset, "held": held_btc}).loc[lo:hi].dropna()
    r = d["r"].to_numpy()
    flat = (d["held"].to_numpy() == 0.0)
    n = len(d)
    obs = stat(r, flat)
    bs = boot(r, flat, BLOCK, SEED)
    p_boot = float((bs <= 0).mean())
    sd = float(bs.std(ddof=1))
    mde = 2.8 * sd
    ci90 = [float(np.percentile(bs, 5)), float(np.percentile(bs, 95))]
    p_null = null_p(r, flat, obs["f"], SEED + 1)
    halves = {}
    for lab, (a, b) in {"h1": (lo, half), "h2": (half, hi)}.items():
        m = np.asarray(d.index > a) if lab == "h2" else np.asarray(d.index <= b)
        halves[lab] = stat(r[m], flat[m])
    verdict = "판별 불가"
    if mde <= MDE_MAX:
        if (obs["f"] >= 3.00 and max(p_boot, p_null) < 0.05
                and halves["h1"]["f"] > 0 and halves["h2"]["f"] > 0
                and obs["n_flat"] >= MIN_FLAT):
            verdict = "공통 위험 국면"
        elif obs["f"] <= 1.00 or (halves["h1"]["f"] <= 0 and halves["h2"]["f"] <= 0):
            verdict = "BTC 고유"
    return dict(asset=name, window=[str(d.index[0].date()), str(d.index[-1].date())], n=n,
                obs=obs, p_boot=p_boot, p_null=p_null, p_main=max(p_boot, p_null),
                sd=sd, mde=mde, ci90=ci90, halves=halves, verdict=verdict,
                corr_btc=None)


def main() -> int:
    cbtc = btc_close()
    m = mask_of(cbtc)
    held_btc = m["held"]

    # 자기검정 4: 마스크 재구축 항등
    m2 = mask_of(cbtc)
    chk_mask = float(np.nanmax(np.abs(m["target"].to_numpy() - m2["target"].to_numpy())))

    ceth = pd.read_csv(ENG / "cache" / "raw" / "spot_ethusdt_binance_1d.csv", parse_dates=["date"],
                       index_col="date")["close"].astype(float).sort_index()
    r_eth = ceth.pct_change(fill_method=None)

    eth = run("ETH", r_eth, held_btc, START, END, pd.Timestamp("2022-07-10"))

    # 판정 밖: BTC 자기 재현 (전체 창 = C119 값, 같은 창 = 구조 대조)
    r_btc = cbtc.pct_change(fill_method=None)
    btc_full = run("BTC_full", r_btc, held_btc, BTC_START, END, pd.Timestamp("2019-07-10"))
    btc_same = run("BTC_same_window", r_btc, held_btc, START, END, pd.Timestamp("2022-07-10"))

    # 민감도 (판정 밖): 블록 5·40
    d = pd.DataFrame({"r": r_eth, "held": held_btc}).loc[START:END].dropna()
    r = d["r"].to_numpy()
    flat = (d["held"].to_numpy() == 0.0)
    sens = {"f": eth["obs"]["f"]}
    for lab, blk in (("block5", 5), ("block40", 40)):
        b = boot(r, flat, blk, SEED + blk)
        sens[lab] = dict(p_boot=float((b <= 0).mean()), mde=2.8 * float(b.std(ddof=1)))
    sens["btc_same_window"] = dict(f=btc_same["obs"]["f"], p_main=btc_same["p_main"],
                                   mde=btc_same["mde"])
    sens["btc_full_window"] = dict(f=btc_full["obs"]["f"], p_main=btc_full["p_main"],
                                   mde=btc_full["mde"], n=btc_full["n"])
    common = pd.DataFrame({"e": r_eth, "b": r_btc}).dropna()
    sens["corr_eth_btc"] = float(common["e"].corr(common["b"]))

    # 자기검정
    chk = dict(
        mask_rebuild_maxdiff=chk_mask,
        shift0_identity=float(abs(stat(r, np.roll(flat, 0))["f"] - eth["obs"]["f"])),
        counts_sum=int(eth["obs"]["n_flat"] + eth["obs"]["n_hold"] - eth["n"]),
        btc_full_f=btc_full["obs"]["f"],
        btc_full_c119_target=4.3880,
        btc_full_gap=float(abs(btc_full["obs"]["f"] - 4.3880)),
        flat_frac=float(flat.mean()),
        n_flat=eth["obs"]["n_flat"],
        prereg_says_same_window_for_btc_check=True,
    )

    out = dict(id="C121", prereg="396ef80", eth=eth, checks=chk, sens=sens,
               verdict=eth["verdict"])
    body = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True)
    (HERE / "result.json").write_text(body + "\n")
    md5 = hashlib.md5(body.encode()).hexdigest()
    (HERE / "result.md5").write_text(md5 + "\n")
    print(body)
    print("md5", md5)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
