#!/usr/bin/env python3
"""C097 — 거래소 신용비용 장부 (보유 gross 단위당 연 κ).

사전등록 projects/coin/prereg.md §C097 (커밋 844bcd8).
주 판정 κ=1%: (0.5·R0131+0.5·C005) − R0131 단독
  ΔCalmar ≥ 0.15, p < .10, 반쪽 둘 다 > 0, ΔMDD ≥ 0, 손익분기 κ* ≥ 1.0%/년.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ENG = Path("/home/rakazo/tmp/cf_v8/coin-frontier")
RAW = ENG / "cache" / "raw"
COMP = ENG / "cache" / "computed"
C091 = ROOT / "projects" / "coin" / "experiments" / "C091_mix_basis_ext"
C092 = ROOT / "projects" / "coin" / "experiments" / "C092_three_way"
BATCH = ROOT / "projects" / "coin" / "experiments" / "batch_20261207" / "run.py"

LO, HI = "2020-04-24", "2026-12-09"
ANN = 365.25
KAPPA = (0.005, 0.010, 0.020)      # 판정 격자 (연)
K_PRIMARY = 0.010
SLV_GROSS = 2.0                    # 현물 롱 + 숏 1
SEED, BLOCK, NBOOT = 20261210, 20, 5000
DTHR, PTHR = 0.15, 0.10
KSTAR_MIN = 0.010
FINE = tuple(round(0.0025 * i, 6) for i in range(0, 21))   # 0~5%, 0.25%p
MDD_FLOOR = -1e-4


def load_mod(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


B = load_mod(BATCH, "batch_run")
B.END = pd.Timestamp(HI)


def perf(r) -> dict:
    r = pd.Series(r).dropna()
    eq = (1 + r).cumprod()
    mdd = float((eq / eq.cummax() - 1).min())
    years = (r.index[-1] - r.index[0]).days / ANN
    cagr = float(eq.iloc[-1] ** (1 / years) - 1)
    return dict(cagr=cagr, mdd=mdd, calmar=cagr / abs(mdd), n=int(len(r)),
                start=str(r.index[0].date()), end=str(r.index[-1].date()),
                vol=float(r.std(ddof=1) * np.sqrt(ANN)))


def _calmar(x):
    eq = np.cumprod(1 + x)
    mdd = float((eq / np.maximum.accumulate(eq) - 1).min())
    if mdd > MDD_FLOOR:
        return np.nan
    return float(eq[-1] ** (ANN / len(x)) - 1) / abs(mdd)


def boot(a, b):
    rng = np.random.default_rng(SEED)
    n = len(a)
    nb = int(np.ceil(n / BLOCK))
    d = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n, nb)
        idx = np.concatenate([(s + np.arange(BLOCK)) % n for s in st])[:n]
        d[i] = _calmar(a[idx]) - _calmar(b[idx])
    ok = ~np.isnan(d)
    return dict(p=float((d[ok] <= 0).mean()), mean=float(np.nanmean(d)),
                sd=float(np.nanstd(d, ddof=1)), mde=float(2.8 * np.nanstd(d, ddof=1)),
                n_nan=int((~ok).sum()))


def main() -> int:
    L: list[str] = []
    r13 = pd.read_csv(COMP / "r0131_daily.csv", parse_dates=["date"], index_col="date").iloc[:, 0].astype(float).dropna()
    c020 = pd.read_csv(C091 / "book_daily.csv", parse_dates=["date"]).set_index("date").iloc[:, 0].astype(float).dropna()
    c005 = pd.read_csv(C092 / "book_daily.csv", parse_dates=["date"]).set_index("date")["c005"].astype(float)

    c = B.load_close("spot_btcusdt_binance_1d.csv")
    m = B.diff_gate(c.index).astype(float)
    held = (B.w29(c) * np.where(m > 0, 1.0, 0.5)).shift(1)
    _, Wd = B.sleeve_rebuild(neutral=True)
    gross_slv = Wd.abs().sum(axis=1)

    d = pd.read_csv(RAW / "cash_DTB3.csv")
    d.columns = ["date", "dtb3"]
    d["date"] = pd.to_datetime(d["date"])
    rate = (d.set_index("date")["dtb3"].astype(float) / 100 / ANN).ffill()

    cash_all = (1 - (0.8 * held.reindex(r13.index).ffill().fillna(0.0)
                     + 0.2 * gross_slv.reindex(r13.index).ffill().fillna(0.0))).clip(0, 1)
    y_all = rate.reindex(r13.index).ffill().fillna(0.0)
    gross_core_all = (held.reindex(r13.index).ffill().fillna(0.0)
                      + gross_slv.reindex(r13.index).ffill().fillna(0.0)).clip(lower=0.0)

    idx = r13.index.intersection(c020.index).intersection(c005.index)
    idx = idx[(idx >= LO) & (idx <= HI)]
    a = r13.reindex(idx)
    b = c020.reindex(idx)
    c3 = c005.reindex(idx)
    credit = cash_all.reindex(idx) * y_all.reindex(idx)
    gc = gross_core_all.reindex(idx)

    L.append(f"C097 거래소 신용비용 장부  창 {idx[0].date()}~{idx[-1].date()}  n {len(idx)}  창 끝 {idx[-1].date()}")
    L.append(f"  코어 gross 평균 {gc.mean():.4f} 최대 {gc.max():.4f}  슬리브 gross {SLV_GROSS:.1f}  "
             f"연 비용(κ=1%): 코어 {1e-2*gc.mean()*100:.2f}%p 슬리브 {1e-2*SLV_GROSS*100:.2f}%p")

    def cost(gross, k):
        return k * gross / ANN

    def core(k, gross_scale=1.0):
        return a + credit - cost(gc * gross_scale, k)

    def mix(series, k, w=0.5, gross_scale=1.0):
        slv = series - cost(pd.Series(SLV_GROSS * gross_scale, index=series.index), k)
        return (1 - w) * (a + credit) + w * slv

    # 자기검정 1: κ=0 에서 C096 공표 재현
    p_core0, p_b0, p_c005_0 = perf(core(0.0)), perf(mix(b, 0.0)), perf(mix(c3, 0.0))
    L.append(f"  [자기검정 1] κ=0: 코어 {p_core0['cagr']*100:.2f}%/{p_core0['mdd']*100:.2f}%/{p_core0['calmar']:.4f} (공표 51.59/-19.78/2.6083)"
             f"  C091 w0.5 {p_b0['cagr']*100:.2f}%/{p_b0['mdd']*100:.2f}%/{p_b0['calmar']:.4f} (공표 29.28/-8.74/3.3514)"
             f"  캐리 혼합 {p_c005_0['cagr']*100:.2f}%/{p_c005_0['mdd']*100:.2f}%/{p_c005_0['calmar']:.4f}")

    # 자기검정 2: gross 를 0 으로 두면 κ 와 무관하게 같은 값
    g0 = [perf(core(k, 0.0))["calmar"] for k in KAPPA] + [perf(core(k, 0.0))["calmar"] for k in KAPPA[:1]]
    L.append(f"  [자기검정 2] gross=0 이면 κ 무관 항등: Calmar {min(g0):.10f}~{max(g0):.10f} (차 {max(g0)-min(g0):.2e})")

    half = idx[len(idx) // 2]
    cells = []

    def judge(label, cand, base, primary):
        pc, pb = perf(cand), perf(base)
        bt = boot(cand.to_numpy(), base.to_numpy())
        h1 = perf(cand[:half])["calmar"] - perf(base[:half])["calmar"]
        h2 = perf(cand[half:])["calmar"] - perf(base[half:])["calmar"]
        dcal = pc["calmar"] - pb["calmar"]
        chk = dict(a=bool(dcal >= DTHR), b=bool(bt["p"] < PTHR), c_=bool(h1 > 0 and h2 > 0),
                   d=bool(pc["mdd"] >= pb["mdd"]))
        row = dict(label=label, **pc, dcalmar=dcal, **bt, half=[h1, h2],
                   d_cagr=pc["cagr"] - pb["cagr"], d_mdd=pc["mdd"] - pb["mdd"],
                   checks=chk, pass_all=bool(all(chk.values())), primary=primary)
        cells.append(row)
        L.append(f"  {'주 판정' if primary else '격자  '} {label}: {pc['cagr']*100:.2f}%/{pc['mdd']*100:.2f}%/{pc['calmar']:.4f} "
                 f"ΔCal {dcal:+.4f} ΔCAGR {row['d_cagr']*100:+.2f}%p ΔMDD {row['d_mdd']*100:+.2f}%p "
                 f"p {bt['p']:.4f} MDE {bt['mde']:.4f} 반쪽 {h1:+.3f}/{h2:+.3f} {chk}")
        return row

    main_row = None
    for k in KAPPA:
        r1 = judge(f"κ={k*100:.1f}% 캐리 혼합 − 코어", mix(c3, k), core(k), k == K_PRIMARY)
        judge(f"κ={k*100:.1f}% 캐리 혼합 − 베이시스 혼합", mix(c3, k), mix(b, k), False)
        if k == K_PRIMARY:
            main_row = r1

    # 손익분기 κ* (진단, 판정 칸 아님)
    def kstar(series, base_series):
        """ΔCalmar 가 처음 음수가 되는 κ 와, 그 직전(양수) κ·ΔCalmar."""
        prev_k, prev_d = None, None
        for k in FINE:
            dcal = perf(mix(series, k))["calmar"] - perf(base_series(k))["calmar"]
            if dcal < 0:
                return dict(k_break=k, k_last=prev_k, d_last=prev_d, d_break=dcal)
            prev_k, prev_d = k, dcal
        return dict(k_break=None, k_last=prev_k, d_last=prev_d, d_break=None)

    ks_carry = kstar(c3, core)
    ks_basis = kstar(b, core)
    fmt = lambda k: (f"{k*100:.2f}%" if k is not None else ">5%")
    L.append(f"  [진단] 손익분기 κ*: 캐리 혼합 {fmt(ks_carry['k_break'])}"
             f" (직전 {fmt(ks_carry['k_last'])} ΔCal {ks_carry['d_last']:+.4f})"
             f"  베이시스 혼합 {fmt(ks_basis['k_break'])} (직전 {fmt(ks_basis['k_last'])} ΔCal {ks_basis['d_last']:+.4f})")
    # 캐리 vs 베이시스 손익분기
    dcal_k = [perf(mix(c3, k))["calmar"] - perf(mix(b, k))["calmar"] for k in FINE]
    L.append(f"  [진단] 캐리 − 베이시스 ΔCalmar 격자: " + ", ".join(f"{k*100:.2f}%:{d:+.3f}" for k, d in zip(FINE[::4], dcal_k[::4])))

    cond_kstar = bool(ks_carry['k_break'] is None or ks_carry['k_break'] >= KSTAR_MIN)
    verdict = "통과" if (main_row["pass_all"] and cond_kstar) else "미달"
    L.append(f"  판정: {verdict} (주 칸 네 조건 {'통과' if main_row['pass_all'] else '실패'}, κ* 조건 {'참' if cond_kstar else '거짓'}, MDE {main_row['mde']:.4f})")

    out = dict(experiment="C097", window=[str(idx[0].date()), str(idx[-1].date())], n=int(len(idx)),
               half_boundary=str(half.date()), kappa_grid=list(KAPPA), k_primary=K_PRIMARY,
               cost_ann=dict(core=float(K_PRIMARY * gc.mean()), sleeve=float(K_PRIMARY * SLV_GROSS)),
               base_k0=dict(core=p_core0, basis_mix=p_b0, carry_mix=p_c005_0),
               cells=cells, primary=main_row, kstar=dict(carry=ks_carry, basis=ks_basis, kstar_min=KSTAR_MIN),
               verdict=verdict, thresholds=dict(dcal=DTHR, p=PTHR), seed=SEED, block=BLOCK,
               nboot=NBOOT, trials=dict(before=498, after=501))
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float))
    (HERE / "run.log").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
