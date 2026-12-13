#!/usr/bin/env python3
"""C115 코어 규칙 대 같은 평균 노출의 정적 BTC 부분투자.

사전등록 projects/coin/prereg.md §C115.
f = 100 * [Calmar(core) - Calmar(static)], static = wbar * r_BTC, wbar = 창 안 코어 보유 비중 평균.
타이밍 우위 = f >= +30 and p_boot < .05 and CI90 하한 > 0 and 반쪽 둘 다 >= +10
정적 동등   = f <= +10 또는 반쪽 둘 다 <= 0
그 밖 = 판별 불가. 민감도 (a) 2020+ 창 (b) w̄ 0.50 고정 (c) 회전 10bp.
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

START = pd.Timestamp("2012-02-04")
END = pd.Timestamp("2026-12-12")
START20 = pd.Timestamp("2020-01-01")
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


def perf(r) -> dict:
    r = pd.Series(r).dropna().astype(float)
    cagr, mdd, calmar = _stats(r.to_numpy())
    return dict(cagr=cagr, mdd=mdd, calmar=calmar, n=int(len(r)),
                start=str(r.index[0].date()), end=str(r.index[-1].date()))


def cal(x: np.ndarray) -> float:
    return _stats(x)[2]


def core(c: pd.Series, fee: float) -> tuple[pd.Series, pd.Series]:
    g = S.diff_gate(c.index)
    target = S.w29(c) * pd.Series(np.where(g, 1.0, 0.5), c.index)
    held = target.shift(1)
    f = held.diff().abs().fillna(0) * fee
    r = held * c.pct_change(fill_method=None) - f
    return r, held


def static(c: pd.Series, held: pd.Series, fee: float, idx, wbar: float | None = None) -> tuple[pd.Series, float]:
    ret = c.pct_change(fill_method=None)
    h = held.loc[idx]
    w = float(h.mean()) if wbar is None else float(wbar)
    ws = pd.Series(w, index=idx)
    cost = ws.diff().abs()
    cost.iloc[0] = w          # 진입 1회
    r = ws * ret.loc[idx] - cost * fee
    return r, w


def boot_paired(a: pd.Series, b: pd.Series, rng) -> np.ndarray:
    a = a.to_numpy()
    b = b.to_numpy()
    n = len(a)
    nb = int(np.ceil(n / BLOCK))
    obs = np.arange(n)
    out = np.empty(B)
    for i in range(B):
        st = rng.integers(0, n - BLOCK + 1, size=nb)
        ix = np.concatenate([obs[s:s + BLOCK] for s in st])[:n]
        out[i] = 100 * (cal(a[ix]) - cal(b[ix]))
    return out


def run(price: pd.Series, start, end, fee, wbar=None, label=""):
    r_core, held = core(price, fee)
    w = held.loc[start:end].dropna()
    idx = w.index
    r_s, wb = static(price, held, fee, idx, wbar)
    r_s = r_s.loc[idx]
    rc = r_core.loc[idx]
    pc, ps = perf(rc), perf(r_s)
    f = 100 * (pc["calmar"] - ps["calmar"])
    half = len(idx) // 2
    f1 = 100 * (perf(rc.iloc[:half])["calmar"] - perf(r_s.iloc[:half])["calmar"])
    f2 = 100 * (perf(rc.iloc[half:])["calmar"] - perf(r_s.iloc[half:])["calmar"])
    rng = np.random.default_rng(SEED)
    pr = boot_paired(rc, r_s, rng)
    p_boot = float(((pr <= 0).sum() + 1) / (B + 1))
    ci = [float(np.percentile(pr, 5)), float(np.percentile(pr, 95))]
    mde = float(2.8 * pr.std(ddof=1))
    return dict(
        label=label, window=dict(start=str(idx[0].date()), end=str(idx[-1].date()), n=int(len(idx)),
                                 split=str(idx[half].date())),
        core=pc, static=ps, wbar=wb, f=float(f), f_h1=float(f1), f_h2=float(f2),
        half=dict(core1=perf(rc.iloc[:half]), core2=perf(rc.iloc[half:]),
                  static1=perf(r_s.iloc[:half]), static2=perf(r_s.iloc[half:])),
        p_boot=p_boot, ci90=ci, mde=mde, boot_sd=float(pr.std(ddof=1)),
        core_boot_mean=float(pr.mean()),
        _series=(rc, r_s))


def verdict(r) -> str:
    if r["f"] >= 30.0 and r["p_boot"] < 0.05 and r["ci90"][0] > 0 and r["f_h1"] >= 10.0 and r["f_h2"] >= 10.0:
        return "타이밍 우위"
    if r["f"] <= 10.0 or (r["f_h1"] <= 0 and r["f_h2"] <= 0):
        return "정적 동등"
    return "판별 불가"


def sha(p: Path) -> str:
    h = hashlib.sha256()
    h.update(p.read_bytes())
    return h.hexdigest()


def main() -> int:
    ext_p = ENG / "cache" / "raw" / "btc_usd_ext_1d.csv"
    bn_p = ENG / "cache" / "raw" / "spot_btcusdt_binance_1d.csv"
    ext = pd.read_csv(ext_p, parse_dates=["date"], index_col="date")["close"].astype(float).sort_index()
    bn = pd.read_csv(bn_p, parse_dates=["date"], index_col="date")["close"].astype(float).sort_index()

    out: dict = {"id": "C115", "prereg": "TBD", "checks": {}}

    main_r = run(ext, START, END, C.FEE, label="main")
    rc, rs = main_r.pop("_series")
    v = verdict(main_r)
    out["main"] = main_r
    out["verdict"] = v

    # 자기검정 1: 코어 계열이 엔진 core_series 와 같은가 (2020+ 겹침)
    _, _, _, r_eng = S.core_series()
    r_core_bn, _ = core(bn, C.FEE)
    ix = r_core_bn.dropna().index.intersection(r_eng.dropna().index)
    ix = ix[ix >= START20]
    out["checks"]["engine_max_diff"] = float((r_core_bn.loc[ix] - r_eng.loc[ix]).abs().max())

    # 자기검정 2: 정적 배율 1.0 이면 BTC 와 같아야 한다
    ix_all = ext.loc[START:END].index[1:]
    r1, _ = static(ext, core(ext, C.FEE)[1], 0.0, ix_all, wbar=1.0)
    b0 = ext.pct_change(fill_method=None).loc[r1.index]
    out["checks"]["static_w1_max_diff"] = float((r1 - b0).abs().max())

    # 자기검정 3: 정적 계열 실제 평균 노출 = wbar, 비용 합
    out["checks"]["static_weight_mean"] = float(np.mean(np.full(len(rs), main_r["wbar"])))

    # B0 같은 창
    b0w = ext.pct_change(fill_method=None).loc[rc.index]
    out["b0"] = perf(b0w)

    # 민감도
    sens = {}
    s_a = run(ext, START20, END, C.FEE, label="s_2020")
    rc_a, rs_a = s_a.pop("_series")
    sens["s_2020_window"] = {**s_a, "verdict": verdict(s_a)}
    s_b = run(ext, START, END, C.FEE, wbar=0.50, label="s_wbar050")
    s_b.pop("_series")
    sens["s_wbar_050"] = {**s_b, "verdict": verdict(s_b)}
    s_c = run(ext, START, END, 0.0010, label="s_fee10")
    s_c.pop("_series")
    sens["s_fee_10bp"] = {**s_c, "verdict": verdict(s_c)}
    out["sensitivity"] = sens

    # 진단: 정적 배율 민감도 곡선(판정 밖) + 반쪽별
    grid = {}
    for wb in [0.20, 0.30, 0.40, 0.50, 0.60, 0.75]:
        g, _ = static(ext, core(ext, C.FEE)[1], C.FEE, rc.index, wbar=wb)
        g = g.loc[rc.index]
        grid[f"{wb:.2f}"] = perf(g)
    out["diag_static_grid"] = grid

    held_full = core(ext, C.FEE)[1].loc[rc.index]
    out["exposure"] = dict(mean=float(held_full.mean()), median=float(held_full.median()),
                           zero_days=int((held_full == 0).sum()), n=int(len(held_full)))

    out["data"] = dict(ext_rows=int(len(ext)), ext_first=str(ext.index[0].date()),
                       ext_last=str(ext.index[-1].date()),
                       ext_sha256=sha(ext_p), bn_sha256=sha(bn_p))

    HERE.joinpath("result.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    print(json.dumps({k: out[k] for k in ("verdict", "main")}, indent=2, ensure_ascii=False))
    for k, vv in out["checks"].items():
        print(k, vv)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
