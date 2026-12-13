#!/usr/bin/env python3
"""C120 코어 규칙(w29 x 난이도 게이트)을 ETH 에 그대로 옮겨도 ETH 바이앤홀드를 이기는가.

사전등록 projects/coin/prereg.md §C120 (커밋 724c21c).
f = 100 x [Calmar(ETH 코어) - Calmar(ETH 바이앤홀드)]  [Calmar 단위 x 100]
통과 = f >= +25.00 and p_boot < .05 and 반쪽 둘 다 >= +5.00 and MDE <= 40.00
미달 = f <= +5.00 or 반쪽 둘 다 <= 0.  MDE > 40.00 이면 판별 불가. 민감도는 판정 밖.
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
import sleeve as S  # noqa: E402

START = pd.Timestamp("2018-02-05")
END = pd.Timestamp("2026-12-12")
BTC_START = pd.Timestamp("2012-02-04")
SEED = 20261214
NBOOT = 2000
BLOCK = 20


def perf(r: np.ndarray) -> dict:
    r = np.asarray(r, dtype=float)
    eq = np.cumprod(1.0 + r)
    years = len(r) / 365.25
    cagr = float(eq[-1] ** (1.0 / years) - 1.0)
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min())
    return dict(cagr=cagr, mdd=mdd, calmar=cagr / abs(mdd) if mdd < 0 else float("inf"))


def build_eth() -> pd.DataFrame:
    c = pd.read_csv(ENG / "cache" / "raw" / "spot_ethusdt_binance_1d.csv", parse_dates=["date"],
                    index_col="date")["close"].astype(float).sort_index()
    gate = S.diff_gate(c.index)
    target = S.w29(c) * pd.Series(np.where(gate, 1.0, 0.5), c.index)
    held = target.shift(1)
    r = c.pct_change(fill_method=None)
    fee = held.diff().abs().fillna(0.0) * C.FEE
    df = pd.DataFrame({"r_bh": r, "r_core": held * r - fee, "held": held, "target": target,
                       "gate": pd.Series(np.where(gate, 1.0, 0.5), c.index)})
    return df.loc[START:END].dropna()


def build_btc() -> pd.DataFrame:
    c = pd.read_csv(ENG / "cache" / "raw" / "btc_usd_ext_1d.csv", parse_dates=["date"],
                    index_col="date")["close"].astype(float).sort_index()
    gate = S.diff_gate(c.index)
    target = S.w29(c) * pd.Series(np.where(gate, 1.0, 0.5), c.index)
    held = target.shift(1)
    r = c.pct_change(fill_method=None)
    fee = held.diff().abs().fillna(0.0) * C.FEE
    df = pd.DataFrame({"r_bh": r, "r_core": held * r - fee, "held": held})
    return df.loc[BTC_START:END].dropna()


def f_stat(rc: np.ndarray, rb: np.ndarray) -> dict:
    pc, pb = perf(rc), perf(rb)
    return dict(f=100.0 * (pc["calmar"] - pb["calmar"]), core=pc, bh=pb)


def boot_f(rc: np.ndarray, rb: np.ndarray, block: int, seed: int, nboot: int = NBOOT):
    n = len(rc)
    rng = np.random.default_rng(seed)
    nblk = int(np.ceil(n / block))
    starts_max = n - block + 1
    out = np.empty(nboot)
    for i in range(nboot):
        s = rng.integers(0, starts_max, nblk)
        idx = (s[:, None] + np.arange(block)[None, :]).ravel()[:n]
        out[i] = f_stat(rc[idx], rb[idx])["f"]
    return out


def main() -> int:
    df = build_eth()
    idx = df.index
    rc = df["r_core"].to_numpy()
    rb = df["r_bh"].to_numpy()
    n = len(df)
    obs = f_stat(rc, rb)

    bs = boot_f(rc, rb, BLOCK, SEED)
    p_boot = float((bs <= 0).mean())
    sd = float(bs.std(ddof=1))
    mde = 2.8 * sd
    ci90 = [float(np.percentile(bs, 5)), float(np.percentile(bs, 95))]

    half = idx[n // 2]
    halves = {}
    for name, m in (("h1", idx <= half), ("h2", idx > half)):
        halves[name] = f_stat(rc[m], rb[m])
        halves[name]["n"] = int(m.sum())
        halves[name]["end"] = str(idx[m][-1].date())

    # 판정 밖 병기
    held = df["held"].to_numpy()
    wbar = float(held.mean())
    static = np.empty(n)
    static[0] = wbar * rb[0] - wbar * C.FEE
    static[1:] = wbar * rb[1:]
    side = dict(
        avg_exposure=wbar, exposure_median=float(np.median(held)),
        gate_on_share=float((df["gate"].to_numpy() == 1.0).mean()),
        flat_days=int((held == 0.0).sum()),
        turnover=float(np.abs(np.diff(np.concatenate([[0.0], held]))).sum()),
        static_control=perf(static),
        corr_core_bh=float(np.corrcoef(rc, rb)[0, 1]),
    )

    # 민감도 (판정 밖)
    c_eth = pd.read_csv(ENG / "cache" / "raw" / "spot_ethusdt_binance_1d.csv", parse_dates=["date"],
                        index_col="date")["close"].astype(float).sort_index()
    r_eth = c_eth.pct_change(fill_method=None)
    sens = {}
    # (1) 게이트를 뺀 w29 단독
    t_ng = S.w29(c_eth)
    h_ng = t_ng.shift(1)
    r_ng = (h_ng * r_eth - h_ng.diff().abs().fillna(0.0) * C.FEE).loc[START:END].dropna()
    m = df.index.intersection(r_ng.index)
    sens["no_gate"] = f_stat(r_ng.loc[m].to_numpy(), r_eth.loc[m].to_numpy())
    # (2) 회전 10bp
    fee10 = df["held"].diff().abs().fillna(0.0) * 0.0010
    r10 = (df["held"] * df["r_bh"] - fee10).to_numpy()
    sens["fee10"] = f_stat(r10, rb)
    # (3) 2020-01-01~ 부분 창
    m3 = df.index >= pd.Timestamp("2020-01-01")
    sens["from_2020"] = f_stat(rc[m3], rb[m3])
    sens["from_2020"]["n"] = int(m3.sum())

    # 자기검정
    btc = build_btc()
    btc_perf = perf(btc["r_core"].to_numpy())
    eth_gate_share = side["gate_on_share"]
    tgt_rebuild = S.w29(c_eth) * pd.Series(np.where(S.diff_gate(c_eth.index), 1.0, 0.5), c_eth.index)
    chk = dict(
        btc_core_cagr_pct=100.0 * btc_perf["cagr"], btc_core_mdd_pct=100.0 * btc_perf["mdd"],
        btc_core_calmar=btc_perf["calmar"],
        target_rebuild_maxdiff=float(np.nanmax(np.abs(tgt_rebuild.loc[df.index] - df["target"]))),
        held_shift_maxdiff=float(np.nanmax(np.abs(tgt_rebuild.shift(1).loc[df.index] - df["held"]))),
        gate_share=eth_gate_share,
        gate_share_in_range=bool(0.0 < eth_gate_share < 1.0),
    )

    verdict = "판별 불가"
    both_pos = halves["h1"]["f"] >= 5.00 and halves["h2"]["f"] >= 5.00
    both_neg = halves["h1"]["f"] <= 0 and halves["h2"]["f"] <= 0
    if (obs["f"] >= 25.00 and p_boot < 0.05 and both_pos and mde <= 40.00):
        verdict = "규칙 이전됨"
    elif obs["f"] <= 5.00 or both_neg:
        verdict = "미달"
    if mde > 40.00:
        verdict = "판별 불가"

    out = dict(id="C120", prereg="724c21c", window=[str(START.date()), str(END.date())], n=n,
               start=str(idx[0].date()), end=str(idx[-1].date()), half=str(half.date()),
               obs=obs, p_boot=p_boot, sd=sd, mde=mde, ci90=ci90, halves=halves,
               side=side, sens=sens, checks=chk, verdict=verdict)
    body = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True)
    (HERE / "result.json").write_text(body + "\n")
    md5 = hashlib.md5(body.encode()).hexdigest()
    (HERE / "result.md5").write_text(md5 + "\n")
    print(json.dumps(dict(verdict=verdict, f=obs["f"], p_boot=p_boot, mde=mde, ci90=ci90,
                          core=obs["core"], bh=obs["bh"],
                          h1=halves["h1"]["f"], h2=halves["h2"]["f"],
                          n=n, start=str(idx[0].date()), end=str(idx[-1].date()),
                          half=str(half.date()), checks=chk, md5=md5), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
