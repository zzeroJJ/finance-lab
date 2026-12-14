#!/usr/bin/env python3
"""C146 유휴 현금 캐리 다리의 연 기여 (사전등록 5184ce5).

leg_t = cash_{t-1} * h * r_C005,t - 5bp * |d cash_t|
f = 365.25 * mean(leg)  (%p/년)
통과 = h=0.70 f >= +1.50 and CI90 하한 > 0 and 반쪽 둘 다 > 0
미달 = h=0.70 f <= +0.50 또는 반쪽 부호 반대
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
import sleeve as S  # noqa: E402

START = pd.Timestamp("2020-04-24")
END = pd.Timestamp("2026-12-09")
SEED = 20261214
B = 2000
BLOCK = 20


def core_held(c: pd.Series) -> pd.Series:
    g = S.diff_gate(c.index)
    target = S.w29(c) * pd.Series(np.where(g, 1.0, 0.5), c.index)
    return target.shift(1)


def leg(cash: pd.Series, carry: pd.Series, h: float, fee: float) -> pd.Series:
    cp = cash.shift(1).fillna(cash.iloc[0])
    return cp * h * carry.reindex(cash.index).fillna(0.0) - cp.diff().abs().fillna(0.0) * fee


def ann(x: pd.Series) -> float:
    return float(x.mean() * C.ANN * 100)


def main() -> int:
    ext = pd.read_csv(RAW / "btc_usd_ext_1d.csv", parse_dates=["date"], index_col="date")["close"].astype(float).sort_index()
    bd = pd.read_csv(ROOT / "projects" / "coin" / "experiments" / "C092_three_way" / "book_daily.csv",
                     parse_dates=["date"]).set_index("date")
    carry = bd["c005"].astype(float).dropna()

    idx = ext.loc[START:END].index.intersection(carry.index)
    held = core_held(ext).reindex(idx).astype(float)
    cash = (1.0 - held).clip(0.0, 1.0)

    out = {"id": "C146", "prereg": "5184ce5", "window": {
        "start": str(idx[0].date()), "end": str(idx[-1].date()), "n": int(len(idx)),
        "split": str(idx[len(idx) // 2].date())}}

    main_leg = leg(cash, carry, 0.70, C.FEE)
    full_leg = leg(cash, carry, 1.00, C.FEE)
    out["main"] = dict(h=0.70, f_ann_pct=ann(main_leg), fee_bp=5.0)
    out["full"] = dict(h=1.00, f_ann_pct=ann(full_leg))

    # 짝지은 블록 부트스트랩: 다리 계열 평균의 재표본 분포
    a = main_leg.to_numpy()
    rng = np.random.default_rng(SEED)
    n = len(a)
    nb = int(np.ceil(n / BLOCK))
    obs = np.arange(n)
    bs = np.empty(B)
    for i in range(B):
        st = rng.integers(0, n - BLOCK + 1, size=nb)
        ix = np.concatenate([obs[s:s + BLOCK] for s in st])[:n]
        bs[i] = C.ANN * 100 * a[ix].mean()
    ci = [float(np.percentile(bs, 5)), float(np.percentile(bs, 95))]
    p = float(((bs <= 0).sum() + 1) / (B + 1))
    out["boot"] = dict(p_le0=p, ci90=ci, sd=float(bs.std(ddof=1)),
                       mde=float(2.8 * bs.std(ddof=1)))

    half = n // 2
    f1, f2 = ann(main_leg.iloc[:half]), ann(main_leg.iloc[half:])
    out["halves"] = dict(f_h1=f1, f_h2=f2)

    f = out["main"]["f_ann_pct"]
    if f >= 1.50 and ci[0] > 0 and f1 > 0 and f2 > 0:
        v = "통과"
    elif f <= 0.50 or (f1 <= 0 and f2 <= 0):
        v = "미달"
    else:
        v = "판별 불가"
    out["verdict"] = v

    out["cash"] = dict(mean=float(cash.mean()), full_days=int((cash > 0.999).sum()))
    out["sensitivity"] = {
        "h_0.50": ann(leg(cash, carry, 0.50, C.FEE)),
        "fee_10bp": ann(leg(cash, carry, 0.70, 0.0010)),
        "ex_2020_2022": ann(main_leg.loc[main_leg.index > pd.Timestamp("2022-12-31")]),
    }

    # 자기검정
    chk = {}
    off = leg(cash, carry * 0.0, 0.70, 0.0)
    chk["carry_off_zero"] = float(off.abs().max())
    cp = cash.shift(1).fillna(cash.iloc[0])
    chk["reconstruct"] = float((main_leg - (cp * 0.70 * carry.reindex(idx).fillna(0.0)
                                            - cp.diff().abs().fillna(0.0) * C.FEE)).abs().max())
    chk["ann_identity"] = float(abs(ann(main_leg) - 365.25 * main_leg.mean() * 100))
    chk["cash_mean"] = float(cash.mean())
    chk["carry_expo"] = float(cp.mean())
    out["checks"] = chk

    txt = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True)
    (HERE / "result.json").write_text(txt + "\n")
    md5 = hashlib.md5((txt + "\n").encode()).hexdigest()
    (HERE / "result.md5").write_text(md5 + "\n")
    print(txt)
    print("md5", md5)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
