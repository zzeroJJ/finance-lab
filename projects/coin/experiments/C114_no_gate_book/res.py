#!/usr/bin/env python3
"""C114 게이트를 뺀 w29 단독 책 대 게이트 코어, 전체 기간 Calmar.

사전등록 projects/coin/prereg.md §C114 (커밋 3175943).
f = 100 * [Calmar(단독) - Calmar(게이트)], 2012-02-04 ~ 2026-12-12.
재현 = f >= +10 and MDE <= 20 and 반쪽 둘 다 >= 0 and p < .05
붕괴 = f <= 0 and MDE <= 20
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
END = pd.Timestamp("2026-12-12")
SEED = 20261214
B = 5000
BLOCK = 20


def _stats(x: np.ndarray) -> tuple[float, float, float]:
    lg = np.cumsum(np.log1p(x))
    years = len(x) / C.ANN
    cap = 50.0
    cagr = float(np.expm1(min(lg[-1] / years, cap)))
    mdd = float(np.expm1(max((lg - np.maximum.accumulate(lg)).min(), -cap)))
    return cagr, mdd, (cagr / abs(mdd) if mdd else float("nan"))


def perf(r: pd.Series) -> dict:
    r = pd.Series(r).dropna().astype(float)
    cagr, mdd, calmar = _stats(r.to_numpy())
    return dict(cagr=cagr, mdd=mdd, calmar=calmar,
                n=int(len(r)), start=str(r.index[0].date()), end=str(r.index[-1].date()))


def cal_np(x: np.ndarray) -> float:
    return _stats(x)[2]


def book(c: pd.Series, gate_scale: float | None):
    """gate_scale None 또는 1.0 이면 게이트 없음(배율 1), 0.5 면 엔진 코어."""
    g = S.diff_gate(c.index)
    mul = 1.0 if gate_scale is None else np.where(g, 1.0, gate_scale)
    target = S.w29(c) * mul
    held = target.shift(1)
    fee = held.diff().abs().fillna(0) * FEE
    r = held * c.pct_change(fill_method=None) - fee
    return r, target, g


def f_of(a: pd.Series, b: pd.Series) -> float:
    return 100 * (perf(a)["calmar"] - perf(b)["calmar"])


def f_np(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    out = np.empty(a.shape[0])
    for i in range(a.shape[0]):
        out[i] = 100 * (cal_np(a[i]) - cal_np(b[i]))
    return out


def boot_dcal(a: pd.Series, b: pd.Series, rng) -> np.ndarray:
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


def main() -> int:
    ext = pd.read_csv(ENG / "cache" / "raw" / "btc_usd_ext_1d.csv",
                      parse_dates=["date"], index_col="date")["close"].astype(float).sort_index()
    bn = pd.read_csv(ENG / "cache" / "raw" / "spot_btcusdt_binance_1d.csv",
                     parse_dates=["date"], index_col="date")["close"].astype(float).sort_index()

    # 자기검정 1: 바이낸스에서 두 책이 C112 공표와 맞는지(2020-01-01 이후)
    rb_core, tb_core, g_bn = book(bn, 0.5)
    rb_free, _, _ = book(bn, None)
    i20 = rb_core.dropna().index
    i20 = i20[i20 >= pd.Timestamp("2020-01-01")]
    pub_core = perf(rb_core.loc[i20])
    pub_free = perf(rb_free.loc[i20])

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
    r_gate, t_gate, gate = book(ext, 0.5)
    r_free, t_free, _ = book(ext, None)
    win = (r_gate.index >= START) & (r_gate.index <= END)
    a = r_free.loc[win].dropna()
    b = r_gate.loc[a.index].dropna()
    a = a.loc[b.index]
    pa, pb = perf(a), perf(b)
    f = 100 * (pa["calmar"] - pb["calmar"])
    half = len(a) // 2
    fh1 = f_of(a.iloc[:half], b.iloc[:half])
    fh2 = f_of(a.iloc[half:], b.iloc[half:])
    h1 = dict(free=perf(a.iloc[:half]), gate=perf(b.iloc[:half]))
    h2 = dict(free=perf(a.iloc[half:]), gate=perf(b.iloc[half:]))

    rng = np.random.default_rng(SEED)
    pr = boot_dcal(a, b, rng)
    p_boot = float(((pr <= 0).sum() + 1) / (B + 1))
    p90 = float(np.percentile(pr, 90) - np.percentile(pr, 10))
    mde = float((p90 / 2) / 0.80)          # 사전등록 §3 정의
    mde_sd = float(2.8 * pr.std(ddof=1))    # 가족 관례(진단)
    ci = [float(np.percentile(pr, 5)), float(np.percentile(pr, 95))]

    if mde > 20.0:
        verdict = "판별 불가"
    elif f <= 0:
        verdict = "붕괴"
    elif f >= 10.0 and fh1 >= 0 and fh2 >= 0 and p_boot < 0.05:
        verdict = "재현"
    else:
        verdict = "판별 불가"

    diag = {}
    b0 = ext.pct_change(fill_method=None).loc[a.index]
    diag["b0_same_window"] = perf(b0)
    # 민감도 a: 바이낸스 원천
    wa_full = rb_core.index.intersection(rb_free.index)
    wa_full = wa_full[(wa_full >= pd.Timestamp("2018-03-14")) & (wa_full <= END)]
    fa = rb_free.loc[wa_full].dropna().index
    diag["s_binance"] = dict(free=perf(rb_free.loc[fa]), gate=perf(rb_core.loc[fa]),
                             f=f_of(rb_free.loc[fa], rb_core.loc[fa]),
                             start=str(fa[0].date()))
    # 민감도 b: 회전 10bp
    def book_fee(c, scale, fee_rate):
        g = S.diff_gate(c.index)
        mul = 1.0 if scale is None else np.where(g, 1.0, scale)
        t = S.w29(c) * mul
        h = t.shift(1)
        return h * c.pct_change(fill_method=None) - h.diff().abs().fillna(0) * fee_rate
    ra10 = book_fee(ext, None, 0.0010).loc[a.index]
    rb10 = book_fee(ext, 0.5, 0.0010).loc[a.index]
    diag["s_fee10"] = dict(free=perf(ra10), gate=perf(rb10), f=f_of(ra10, rb10))
    # 민감도 c: 게이트 배율 0.25
    r25, _, _ = book(ext, 0.25)
    r25 = r25.loc[a.index]
    diag["s_scale025"] = dict(gate=perf(r25), f=f_of(a, r25))
    # 노출 성질
    diag["exposure"] = dict(free_mean=float(t_free.loc[a.index].mean()),
                            gate_mean=float(t_gate.loc[a.index].mean()),
                            gate_on=float(gate.loc[a.index].mean()),
                            free_changes=int((t_free.loc[a.index].diff().abs() > 1e-12).sum()))
    diag["price_src"] = dict(ext_rows=int(len(ext)), ext_first=str(ext.index[0].date()),
                             ext_last=str(ext.index[-1].date()), diff_last_obs=last_obs,
                             gate_flip_days=flip)

    res = dict(experiment="C114", prereg="3175943",
               window=dict(start=str(a.index[0].date()), end=str(a.index[-1].date()), n=int(len(a))),
               free=pa, gate=pb, f=float(f), f_h1=float(fh1), f_h2=float(fh2),
               half_split=str(a.index[half].date()), halves=dict(h1=h1, h2=h2),
               p_boot=p_boot, mde=mde, mde_sd=mde_sd, boot_ci90=ci, seed=SEED, boot=B, block=BLOCK,
               verdict=verdict, diag=diag,
               self_checks=dict(binance_core_2020=pub_core, binance_free_2020=pub_free,
                                gate_flip_days=flip, ext_rows=int(len(ext))))
    (HERE / "result.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))
    h = hashlib.sha256((HERE / "result.json").read_bytes()).hexdigest()
    print(f"창 {a.index[0].date()}~{a.index[-1].date()} {len(a)}일  반쪽 분할 {a.index[half].date()}")
    print(f"단독 {pa['cagr']:.2%}/{pa['mdd']:.2%}/{pa['calmar']:.4f}  "
          f"게이트 {pb['cagr']:.2%}/{pb['mdd']:.2%}/{pb['calmar']:.4f}")
    print(f"f {f:+.4f}  반쪽 {fh1:+.4f}/{fh2:+.4f}  p {p_boot:.4f}  MDE {mde:.4f}(관례 {mde_sd:.4f})  CI90 {ci}")
    print(f"반쪽 앞 단독 {h1['free']['cagr']:.2%}/{h1['free']['mdd']:.2%} 대 게이트 "
          f"{h1['gate']['cagr']:.2%}/{h1['gate']['mdd']:.2%} · 뒤 단독 {h2['free']['cagr']:.2%}/"
          f"{h2['free']['mdd']:.2%} 대 게이트 {h2['gate']['cagr']:.2%}/{h2['gate']['mdd']:.2%}")
    print(f"민감도 바이낸스 {diag['s_binance']['f']:+.4f} 비용10bp {diag['s_fee10']['f']:+.4f} "
          f"배율025 {diag['s_scale025']['f']:+.4f}")
    print(f"B0 같은 창 {diag['b0_same_window']['cagr']:.2%}/{diag['b0_same_window']['mdd']:.2%}")
    print(f"자기검정 바이낸스 2020+ 코어 {pub_core['cagr']:.2%}/{pub_core['mdd']:.2%} "
          f"단독 {pub_free['cagr']:.2%}/{pub_free['mdd']:.2%}  게이트 뒤집힘 {flip}일")
    print(f"판정 {verdict}  result.json sha256 {h[:16]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
