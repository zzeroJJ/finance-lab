#!/usr/bin/env python3
"""C113 코어 규칙의 2020년 이전 표본 확인.

사전등록 projects/coin/prereg.md §C113 (커밋 5194a20).
f = 100 * [Calmar(core) - Calmar(B0)], 2012-02-04 ~ 2019-12-31.
재현 = f >= +30 and MDE <= 30 and 반쪽 둘 다 >= 0 and p < .05
붕괴 = f <= 0 and MDE <= 30
그 밖 = 판별 불가.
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
import config as C      # noqa: E402
import sleeve as S      # noqa: E402

FEE = C.FEE
START = pd.Timestamp("2012-02-04")
END = pd.Timestamp("2019-12-31")
SEED = 20261214
B = 5000
BLOCK = 20


def _stats(x: np.ndarray) -> tuple[float, float, float]:
    """로그누적으로 계산(같은 식, 넘침만 막는다). CAGR, MDD, Calmar."""
    lg = np.cumsum(np.log1p(x))
    years = len(x) / C.ANN
    cap = 50.0                      # 넘침 방지(재표본에서 드물게 터진다), 판정에 영향 없음
    cagr = float(np.expm1(min(lg[-1] / years, cap)))
    mdd = float(np.expm1(max((lg - np.maximum.accumulate(lg)).min(), -cap)))
    return cagr, mdd, (cagr / abs(mdd) if mdd else float("nan"))


def perf(r: pd.Series) -> dict:
    r = pd.Series(r).dropna().astype(float)
    cagr, mdd, calmar = _stats(r.to_numpy())
    return dict(cagr=cagr, mdd=mdd, calmar=calmar,
                n=int(len(r)), start=str(r.index[0].date()), end=str(r.index[-1].date()))


def cal_np(x: np.ndarray) -> float:
    """배열용 CAGR/|MDD| (perf 와 같은 식)."""
    return _stats(x)[2]


def core(c: pd.Series, gate_scale: float = 0.5) -> tuple[pd.Series, pd.Series, pd.Series]:
    g = S.diff_gate(c.index)
    mul = pd.Series(np.where(g, 1.0, gate_scale), c.index)
    target = S.w29(c) * mul
    held = target.shift(1)
    fee = held.diff().abs().fillna(0) * FEE
    r = held * c.pct_change(fill_method=None) - fee
    return r, target, g


def boot_f(a: pd.Series, b: pd.Series, rng) -> np.ndarray:
    """짝지은 20일 블록 재추출로 귀무 ΔCalmar 분포(각 계열 자기 평균 제거)."""
    a = (a - a.mean()).to_numpy()
    b = (b - b.mean()).to_numpy()
    n = len(a)
    nb = int(np.ceil(n / BLOCK))
    obs = np.arange(n)
    out = np.empty(B)
    for i in range(B):
        starts = rng.integers(0, n - BLOCK + 1, size=nb)
        idx = np.concatenate([obs[s:s + BLOCK] for s in starts])[:n]
        out[i] = 100 * (cal_np(a[idx]) - cal_np(b[idx]))
    return out


def boot_paired(a: pd.Series, b: pd.Series, rng) -> np.ndarray:
    a = a.to_numpy()
    b = b.to_numpy()
    n = len(a)
    nb = int(np.ceil(n / BLOCK))
    obs = np.arange(n)
    out = np.empty(B)
    for i in range(B):
        starts = rng.integers(0, n - BLOCK + 1, size=nb)
        idx = np.concatenate([obs[s:s + BLOCK] for s in starts])[:n]
        out[i] = 100 * (cal_np(a[idx]) - cal_np(b[idx]))
    return out


def f_of(a: pd.Series, b: pd.Series) -> float:
    return 100 * (perf(a)["calmar"] - perf(b)["calmar"])


def main() -> int:
    ext = pd.read_csv(ENG / "cache" / "raw" / "btc_usd_ext_1d.csv",
                      parse_dates=["date"], index_col="date")["close"].astype(float).sort_index()
    bn = pd.read_csv(ENG / "cache" / "raw" / "spot_btcusdt_binance_1d.csv",
                     parse_dates=["date"], index_col="date")["close"].astype(float).sort_index()
    cb = pd.read_csv(ROOT / "data" / "raw" / "btcusd_coinbase_1d.csv",
                     parse_dates=["date"], index_col="date")["close"].astype(float).sort_index()

    # 자기검정 1: 구현 재현(바이낸스 계열에서 엔진과 같은 코어)
    r_bn, _, _ = core(bn)
    _, _, _, r_eng = S.core_series()
    idx20 = r_bn.dropna().index.intersection(r_eng.dropna().index)
    idx20 = idx20[idx20 >= pd.Timestamp("2020-01-01")]
    diff_eng = float((r_bn.loc[idx20] - r_eng.loc[idx20]).abs().max())

    # 자기검정 2: 게이트 정보 시점
    d = pd.read_csv(ENG / "cache" / "raw" / "btc_difficulty.csv", header=None,
                    names=["date", "value"])
    s = pd.Series(d["value"].astype(float).values, pd.to_datetime(d["date"])).sort_index()
    grid = pd.date_range(s.index.min(), ext.index.max(), freq="D")
    s1 = s.reindex(grid).ffill().shift(C.GATE_CHAIN)
    s2 = s.reindex(grid).ffill().shift(C.GATE_CHAIN + 1)
    g1 = (s1.pct_change(C.DIFF_LOOKBACK) > 0).reindex(ext.index)
    g2 = (s2.pct_change(C.DIFF_LOOKBACK) > 0).reindex(ext.index)
    flip = int((g1.fillna(False) != g2.fillna(False)).sum())
    last_obs = str(pd.to_datetime(d["date"]).max().date())

    # 주 판
    r_core, target, gate = core(ext)
    r_b0 = ext.pct_change(fill_method=None)
    w = r_core.loc[(r_core.index >= START) & (r_core.index <= END)].dropna()
    b = r_b0.loc[w.index]
    pc, pb = perf(w), perf(b)
    f = 100 * (pc["calmar"] - pb["calmar"])
    half = len(w) // 2
    f_h1 = f_of(w.iloc[:half], b.iloc[:half])
    f_h2 = f_of(w.iloc[half:], b.iloc[half:])
    h1 = dict(core=perf(w.iloc[:half]), b0=perf(b.iloc[:half]))
    h2 = dict(core=perf(w.iloc[half:]), b0=perf(b.iloc[half:]))

    rng = np.random.default_rng(SEED)
    nu = boot_f(w, b, rng)
    p_perm = float(((nu >= f).sum() + 1) / (B + 1))
    mde = float(2.8 * nu.std(ddof=1))
    rng2 = np.random.default_rng(SEED + 1)
    pr = boot_paired(w, b, rng2)
    ci = [float(np.percentile(pr, 5)), float(np.percentile(pr, 95))]
    p_boot = float(((pr <= 0).sum() + 1) / (B + 1))
    mde_pair = float(2.8 * pr.std(ddof=1))

    if mde > 30.0:
        verdict = "판별 불가"
    elif f <= 0:
        verdict = "붕괴"
    elif f >= 30.0 and f_h1 >= 0 and f_h2 >= 0 and p_perm < 0.05:
        verdict = "재현"
    else:
        verdict = "판별 불가"

    # 진단
    diag = {}
    # 2020년 이후 같은 가격 계열(coinbase) 코어
    w2 = r_core.loc[r_core.index >= pd.Timestamp("2020-01-01")].dropna()
    b2 = r_b0.loc[w2.index]
    diag["ext_2020"] = dict(core=perf(w2), b0=perf(b2),
                            f=100 * (perf(w2)["calmar"] - perf(b2)["calmar"]))
    # 게이트 고정 코어 대조(게이트 자체의 기여)
    rg, _, _ = core(ext, gate_scale=1.0)
    wg = rg.loc[w.index].dropna()
    diag["nogate_same_window"] = dict(core=perf(wg), dcalmar=100 * (pc["calmar"] - perf(wg)["calmar"]))
    wg2 = rg.loc[w2.index].dropna()
    diag["nogate_2020"] = dict(core=perf(wg2), dcalmar=100 * (perf(w2)["calmar"] - perf(wg2)["calmar"]))
    # 민감도: 바이낸스 원천만
    rb, _, _ = core(bn)
    wb = rb.loc[(rb.index >= pd.Timestamp("2018-03-14")) & (rb.index <= END)].dropna()
    rb0 = bn.pct_change(fill_method=None)
    diag["s_binance"] = dict(core=perf(wb), b0=perf(rb0.loc[wb.index]),
                             f=100 * (perf(wb)["calmar"] - perf(rb0.loc[wb.index])["calmar"]),
                             start=str(wb.index[0].date()))
    # 민감도: 2015 시작
    w5 = r_core.loc[(r_core.index >= pd.Timestamp("2015-01-01")) & (r_core.index <= END)].dropna()
    diag["s_2015"] = dict(core=perf(w5), b0=perf(r_b0.loc[w5.index]),
                          f=100 * (perf(w5)["calmar"] - perf(r_b0.loc[w5.index])["calmar"]))
    # 민감도: coinbase 단독 2015-07-20~2019-12-31
    rc, _, _ = core(cb)
    wc = rc.loc[(rc.index >= pd.Timestamp("2015-07-20")) & (rc.index <= END)].dropna()
    diag["s_coinbase_only"] = dict(core=perf(wc), b0=perf(cb.pct_change(fill_method=None).loc[wc.index]),
                                   f=100 * (perf(wc)["calmar"] - perf(cb.pct_change(fill_method=None).loc[wc.index])["calmar"]))
    # 노출·게이트 성질
    tw = target.loc[w.index]
    diag["exposure"] = dict(mean=float(tw.mean()), median=float(tw.median()),
                            zero_days=int((tw == 0).sum()),
                            gate_on=float(gate.loc[w.index].mean()),
                            changes=int((tw.diff().abs() > 1e-12).sum()))
    diag["price_src"] = dict(ext_rows=int(len(ext)), ext_first=str(ext.index[0].date()),
                             ext_last=str(ext.index[-1].date()),
                             diff_last_obs=last_obs, gate_flip_days=flip)

    res = dict(experiment="C113", prereg="5194a20",
               window=dict(start=str(w.index[0].date()), end=str(w.index[-1].date()), n=int(len(w))),
               core=pc, b0=pb, f=float(f), f_h1=float(f_h1), f_h2=float(f_h2),
               half_split=str(w.index[half].date()), halves=dict(h1=h1, h2=h2),
               p_perm=p_perm, p_boot=p_boot, mde=mde, mde_pair=mde_pair, boot_ci90=ci, seed=SEED, boot=B, block=BLOCK,
               verdict=verdict, diag=diag,
               self_checks=dict(engine_max_abs_diff=diff_eng, gate_flip_days=flip,
                                ext_rows=int(len(ext))))
    (HERE / "result.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))
    h = hashlib.sha256((HERE / "result.json").read_bytes()).hexdigest()
    print(f"창 {w.index[0].date()}~{w.index[-1].date()} {len(w)}일  반쪽 분할 {w.index[half].date()}")
    print(f"코어 {pc['cagr']:.2%}/{pc['mdd']:.2%}/{pc['calmar']:.4f}  "
          f"B0 {pb['cagr']:.2%}/{pb['mdd']:.2%}/{pb['calmar']:.4f}")
    print(f"f {f:+.4f}  반쪽 {f_h1:+.4f}/{f_h2:+.4f}  p_boot {p_boot:.4f} p_null {p_perm:.4f}  "
          f"MDE {mde:.4f}/{mde_pair:.4f}  CI90 {ci}")
    print(f"반쪽 성질 앞 코어 {h1['core']['cagr']:.2%}/{h1['core']['mdd']:.2%} 대 B0 "
          f"{h1['b0']['cagr']:.2%}/{h1['b0']['mdd']:.2%} · 뒤 코어 {h2['core']['cagr']:.2%}/"
          f"{h2['core']['mdd']:.2%} 대 B0 {h2['b0']['cagr']:.2%}/{h2['b0']['mdd']:.2%}")
    print(f"판정 {verdict}  자기검정 엔진차 {diff_eng:.3e} 게이트 뒤집힘 {flip}일")
    print(f"진단 게이트고정 {diag['nogate_same_window']['dcalmar']:+.4f} "
          f"민감도 {diag['s_binance']['f']:+.4f}/{diag['s_2015']['f']:+.4f}/{diag['s_coinbase_only']['f']:+.4f}")
    print(f"result.json sha256 {h[:16]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
