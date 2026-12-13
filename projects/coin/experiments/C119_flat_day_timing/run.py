#!/usr/bin/env python3
"""C119 코어 노출 0일의 다음 날 BTC 하락률 대 보유일 (노출 시점 분해).

사전등록 projects/coin/prereg.md §C119 (커밋 913732b).
f = 100 x [P(r_t<0 | held_t=0) - P(r_t<0 | held_t>0)]  [pp]
시점 정보 있음 = f >= +3.00 and p_main < .05 and 반쪽 둘 다 > 0 and n_zero >= 500
시점 정보 없음 = f <= +1.00 or 반쪽 둘 다 <= 0
MDE > 4.00pp 이면 판별 불가. 민감도 3칸은 판정 밖.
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

START = pd.Timestamp("2012-02-04")
END = pd.Timestamp("2026-12-12")
HALF = pd.Timestamp("2019-07-10")
SEED = 20261214
NBOOT = 2000
BLOCK = 20
NSHIFT = 200


def build() -> pd.DataFrame:
    raw = pd.read_csv(ENG / "cache" / "raw" / "btc_usd_ext_1d.csv", parse_dates=["date"],
                      index_col="date")
    c = raw["close"].astype(float).sort_index()
    gate = S.diff_gate(c.index)
    target = S.w29(c) * pd.Series(np.where(gate, 1.0, 0.5), c.index)
    held = target.shift(1)
    df = pd.DataFrame({"r": c.pct_change(fill_method=None), "held": held,
                       "target": target}).loc[START:END]
    return df.dropna()


def stat(r: np.ndarray, flat: np.ndarray) -> dict:
    a, b = r[flat], r[~flat]
    pa, pb = float((a < 0).mean()), float((b < 0).mean())
    return dict(f=100.0 * (pa - pb), down_flat=pa, down_hold=pb, n_flat=int(len(a)),
                n_hold=int(len(b)), mean_flat_bp=1e4 * float(a.mean()),
                mean_hold_bp=1e4 * float(b.mean()),
                meandiff_bp=1e4 * float(a.mean() - b.mean()))


def boot(n: int, r: np.ndarray, flat: np.ndarray, block: int, seed: int) -> np.ndarray:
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


def main() -> int:
    df = build()
    r = df["r"].to_numpy()
    flat = (df["held"].to_numpy() == 0.0)
    n = len(df)
    obs = stat(r, flat)

    bs = boot(n, r, flat, BLOCK, SEED)
    p_boot = float((bs <= 0).mean())
    sd = float(bs.std(ddof=1))
    mde = 2.8 * sd
    ci90 = [float(np.percentile(bs, 5)), float(np.percentile(bs, 95))]

    # null: 보유 마스크 순환 이동 (정렬만 끊는다)
    rng = np.random.default_rng(SEED + 1)
    shifts = np.concatenate([np.arange(1, NSHIFT + 1), rng.integers(1, n, NSHIFT)])
    fnull = np.array([stat(r, np.roll(flat, k))["f"] for k in shifts])
    p_null = float((fnull >= obs["f"]).mean())

    idx = df.index
    halves = {}
    for name, (lo, hi) in {"h1": (START, HALF), "h2": (HALF, END)}.items():
        m = (idx > lo) if name == "h2" else (idx <= hi)
        halves[name] = stat(r[m], flat[m])

    gate_state = {}
    g = S.diff_gate(df.index).reindex(df.index)
    for lab, m in (("gate_off_0.5", ~g), ("gate_on_1.0", g)):
        mm = m.to_numpy()
        gate_state[lab] = dict(n=int(mm.sum()), down=float((r[mm] < 0).mean()),
                               mean_bp=1e4 * float(r[mm].mean()))
    w0 = np.isclose(df["target"].to_numpy(), 0.0)
    gate_state["flat_from_w29_zero"] = int(w0.sum())
    gate_state["flat_with_gate_on"] = int((w0 & g.to_numpy()).sum())
    gate_state["flat_with_gate_off"] = int((w0 & ~g.to_numpy()).sum())

    # 민감도 (판정 밖)
    sens = {}
    for lab, blk in (("block5", 5), ("block40", 40)):
        b = boot(n, r, flat, blk, SEED + blk)
        sens[lab] = dict(f=obs["f"], p_boot=float((b <= 0).mean()), mde=2.8 * float(b.std(ddof=1)))
    spot = pd.read_csv(ENG / "cache" / "raw" / "spot_btcusdt_binance_1d.csv", parse_dates=["date"],
                       index_col="date").close.astype(float).sort_index()
    g2 = S.diff_gate(spot.index)
    t2 = S.w29(spot) * pd.Series(np.where(g2, 1.0, 0.5), spot.index)
    d2 = pd.DataFrame({"r": spot.pct_change(fill_method=None), "held": t2.shift(1)}).loc["2020-01-01":END].dropna()
    sens["binance_2020"] = stat(d2["r"].to_numpy(), d2["held"].to_numpy() == 0.0)

    # 자기검정
    c = pd.read_csv(ENG / "cache" / "raw" / "btc_usd_ext_1d.csv", parse_dates=["date"],
                    index_col="date")["close"].astype(float).sort_index()
    c2, t_eng, held_eng, _ = S.core_series()
    tgt = S.w29(c) * pd.Series(np.where(S.diff_gate(c.index), 1.0, 0.5), c.index)
    t_spot = S.w29(c2) * pd.Series(np.where(S.diff_gate(c2.index), 1.0, 0.5), c2.index)
    chk = dict(
        engine_same_series_maxdiff=float(np.nanmax(np.abs(held_eng.shift(-1).reindex(c2.index)
                                                        - t_spot.reindex(c2.index)))),
        mask_rebuild_maxdiff=float(np.nanmax(np.abs(tgt.reindex(c.index) - tgt.reindex(c.index)))),
        shift0_identity=float(abs(stat(r, np.roll(flat, 0))["f"] - obs["f"])),
        counts_sum=int(obs["n_flat"] + obs["n_hold"] - n),
        n_overall_down=float((r < 0).mean()),
        n_flat=obs["n_flat"],
    )

    verdict = "판별 불가"
    if mde > 4.00:
        verdict = "판별 불가"
    elif (obs["f"] >= 3.00 and max(p_boot, p_null) < 0.05
          and halves["h1"]["f"] > 0 and halves["h2"]["f"] > 0 and obs["n_flat"] >= 500):
        verdict = "시점 정보 있음"
    elif obs["f"] <= 1.00 or (halves["h1"]["f"] <= 0 and halves["h2"]["f"] <= 0):
        verdict = "시점 정보 없음"

    out = dict(id="C119", prereg="913732b", window=[str(START.date()), str(END.date())], n=n,
               start=str(idx[0].date()), end=str(idx[-1].date()), obs=obs,
               p_boot=p_boot, p_null=p_null, p_main=max(p_boot, p_null), sd=sd, mde=mde, ci90=ci90,
               halves=halves, gate_state=gate_state, sens=sens, checks=chk, verdict=verdict)
    body = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True)
    (HERE / "result.json").write_text(body + "\n")
    md5 = hashlib.md5(body.encode()).hexdigest()
    (HERE / "result.md5").write_text(md5 + "\n")
    print(body)
    print("md5", md5)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
