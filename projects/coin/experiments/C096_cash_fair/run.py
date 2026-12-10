#!/usr/bin/env python3
"""C096 — 유휴 현금 DTB3 회계를 혼합 후보에 적용한 재판정.

사전등록 projects/coin/prereg.md §C096 (커밋 f322403).
주 판정: 같은 회계(R0131 + cash·y/365.25)의 R0131 단독을 기준으로
  (a-e) C091 w=0.5, (f-j) C092 c=0.2 가 ΔCalmar ≥ 0.15, p < .10,
  반쪽 둘 다 > 0, ΔCAGR ≥ 0, ΔMDD ≥ 0.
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
W_CELLS = (0.3, 0.5, 0.7)
C_PRIMARY = 0.2
SEED, BLOCK, NBOOT = 20261202, 20, 5000
DTHR, PTHR = 0.15, 0.10
MDD_FLOOR = -1e-4          # 이보다 얕은 낙폭은 Calmar 분모가 0 에 가까워 정의 불가


def load_mod(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


B = load_mod(BATCH, "batch_run")
B.END = pd.Timestamp(HI)          # 슬리브 총노출 재구성 상한을 창 끝에 맞춘다


def perf(r: pd.Series) -> dict:
    r = r.dropna()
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
    if mdd > MDD_FLOOR:            # 재표본 경로에 낙폭이 없으면 Calmar 정의 불가
        return np.nan
    return float(eq[-1] ** (ANN / len(x)) - 1) / abs(mdd)


def boot(a, b, seed=SEED, block=BLOCK, nboot=NBOOT):
    """짝지은 블록 부트스트랩. 같은 재표본 경로에서 두 책의 Calmar 차이를 잰다."""
    rng = np.random.default_rng(seed)
    n = len(a)
    nb = int(np.ceil(n / block))
    d = np.empty(nboot)
    for i in range(nboot):
        st = rng.integers(0, n, nb)
        idx = np.concatenate([(s + np.arange(block)) % n for s in st])[:n]
        d[i] = _calmar(a[idx]) - _calmar(b[idx])
    ok = ~np.isnan(d)
    return dict(p=float((d[ok] <= 0).mean()), mean=float(np.nanmean(d)),
                sd=float(np.nanstd(d, ddof=1)), mde=float(2.8 * np.nanstd(d, ddof=1)),
                n_nan=int((~ok).sum()), n_ok=int(ok.sum()))


def main() -> int:
    L: list[str] = []
    r13 = pd.read_csv(COMP / "r0131_daily.csv", parse_dates=["date"], index_col="date").iloc[:, 0].astype(float).dropna()
    c020 = pd.read_csv(C091 / "book_daily.csv", parse_dates=["date"]).set_index("date").iloc[:, 0].astype(float).dropna()
    c005 = pd.read_csv(C092 / "book_daily.csv", parse_dates=["date"]).set_index("date")["c005"].astype(float)

    # --- 현금 계열 (C061 식 그대로: cash = 1 − (0.8·held + 0.2·gross))
    c = B.load_close("spot_btcusdt_binance_1d.csv")
    m = B.diff_gate(c.index).astype(float)
    held = (B.w29(c) * np.where(m > 0, 1.0, 0.5)).shift(1)
    _, Wd = B.sleeve_rebuild(neutral=True)
    gross = Wd.abs().sum(axis=1)

    d = pd.read_csv(RAW / "cash_DTB3.csv")
    d.columns = ["date", "dtb3"]
    d["date"] = pd.to_datetime(d["date"])
    rate = (d.set_index("date")["dtb3"].astype(float) / 100 / ANN).ffill()

    cash_all = (1 - (0.8 * held.reindex(r13.index).ffill().fillna(0.0)
                     + 0.2 * gross.reindex(r13.index).ffill().fillna(0.0))).clip(0, 1)
    y_all = rate.reindex(r13.index).ffill().fillna(0.0)

    idx = r13.index.intersection(c020.index).intersection(c005.index)
    idx = idx[(idx >= LO) & (idx <= HI)]
    a = r13.reindex(idx)
    b = c020.reindex(idx)
    c3 = c005.reindex(idx)
    cash = cash_all.reindex(idx)
    y = y_all.reindex(idx)
    credit = cash * y
    L.append(f"C096 현금 이자 회계 재판정  창 {idx[0].date()}~{idx[-1].date()}  n {len(idx)}  창 끝 {idx[-1].date()}")
    L.append(f"  유휴 현금 평균 {cash.mean():.4f}  최대 {cash.max():.4f}  DTB3 평균 연율 {y.mean() * ANN * 100:.2f}%  "
             f"연 이자 기여 {credit.mean() * ANN * 100:.2f}%p")

    # --- 자기검정 1: y=0 이면 공표 C091·C092 재현
    p91 = perf(0.5 * a + 0.5 * b)
    p92 = perf(0.5 * a + 0.3 * b + 0.2 * c3)
    L.append(f"  [자기검정 1] y=0 재현: C091 w0.5 {p91['cagr']*100:.2f}%/{p91['mdd']*100:.2f}%/{p91['calmar']:.4f}"
             f" (공표 28.16/-9.64/2.9213)  C092 c0.2 {p92['cagr']*100:.2f}%/{p92['mdd']*100:.2f}%/{p92['calmar']:.4f} (공표 29.00/-9.12/3.1798)")

    # --- 자기검정 2: C061 재현 (2020-01-01~2026-12-05)
    i61 = r13.loc["2020-01-01":"2026-12-05"].index
    s61 = perf(r13.reindex(i61) + cash_all.reindex(i61) * y_all.reindex(i61))
    s61b = perf(r13.reindex(i61))
    L.append(f"  [자기검정 2] C061 재현(2020-01-01~2026-12-05): {s61b['cagr']*100:.2f}%/{s61b['mdd']*100:.2f}% → "
             f"{s61['cagr']*100:.2f}%/{s61['mdd']*100:.2f}%/{s61['calmar']:.4f} (공표 47.00/-19.78/2.3763)")

    # --- 기준 책 = 같은 회계의 R0131 단독
    base = a + credit
    pb = perf(base)
    pb0 = perf(a)
    L.append(f"  기준(같은 회계 R0131 단독) {pb['cagr']*100:.2f}%/{pb['mdd']*100:.2f}%/{pb['calmar']:.4f}"
             f"   현금 0% R0131 단독 {pb0['cagr']*100:.2f}%/{pb0['mdd']*100:.2f}%/{pb0['calmar']:.4f}")

    half = idx[len(idx) // 2]
    cells = []

    def judge(label, cand, primary):
        pc = perf(cand)
        dcal = pc["calmar"] - pb["calmar"]
        bt = boot(cand.to_numpy(), base.to_numpy())
        h1 = perf(cand[:half])["calmar"] - perf(base[:half])["calmar"]
        h2 = perf(cand[half:])["calmar"] - perf(base[half:])["calmar"]
        chk = dict(a=bool(dcal >= DTHR), b=bool(bt["p"] < PTHR), c_=bool(h1 > 0 and h2 > 0),
                   d=bool(pc["cagr"] >= pb["cagr"]), e=bool(pc["mdd"] >= pb["mdd"]))
        row = dict(label=label, **pc, dcalmar=dcal, **bt, half=[h1, h2],
                   d_cagr=pc["cagr"] - pb["cagr"], d_mdd=pc["mdd"] - pb["mdd"],
                   checks=chk, pass_all=all(chk.values()), primary=primary)
        cells.append(row)
        L.append(f"  {'주 판정' if primary else '격자  '} {label}: {pc['cagr']*100:.2f}%/{pc['mdd']*100:.2f}%/{pc['calmar']:.4f} "
                 f"ΔCal {dcal:+.4f} ΔCAGR {row['d_cagr']*100:+.2f}%p ΔMDD {row['d_mdd']*100:+.2f}%p "
                 f"p {bt['p']:.4f} MDE {bt['mde']:.4f} 반쪽 {h1:+.3f}/{h2:+.3f} (버린 재표본 {bt['n_nan']}) {chk}")
        return row

    def mix091(w):
        return (1 - w) * (a + credit) + w * b      # 현금은 R0131 몫에만 붙는다

    def mix092(cc):
        return 0.5 * (a + credit) + (0.5 - cc) * b + cc * c3

    for w in W_CELLS:
        judge(f"C091 w={w}", mix091(w), w == 0.5)
    r92 = judge(f"C092 c={C_PRIMARY}", mix092(C_PRIMARY), True)

    m2 = mix091(0.5)
    bd = boot(mix092(C_PRIMARY).to_numpy(), m2.to_numpy())
    L.append(f"  [판정 밖] C092 c=0.2 vs 두 갈래 혼합(같은 회계): {perf(mix092(C_PRIMARY))['calmar']:.4f} 대 "
             f"{perf(m2)['calmar']:.4f} ΔCal {perf(mix092(C_PRIMARY))['calmar'] - perf(m2)['calmar']:+.4f} p {bd['p']:.4f}")
    L.append("  [판정 밖] 현금을 안 붙였을 때 같은 대조: " + ", ".join(
        f"w{w} ΔCal {perf(0.5*a + w*b)['calmar'] - pb0['calmar']:+.4f}" for w in W_CELLS))
    L.append("")
    L.append(f"  판정: C091 w=0.5 {'통과' if cells[1]['pass_all'] else '미달'} / "
             f"C092 c=0.2 {'통과' if r92['pass_all'] else '미달'}")

    out = dict(experiment="C096", window=[str(idx[0].date()), str(idx[-1].date())], n=int(len(idx)),
               half_boundary=str(half.date()),
               cash=dict(avg=float(cash.mean()), max=float(cash.max()),
                         rate_avg_ann=float(y.mean() * ANN), credit_ann=float(credit.mean() * ANN)),
               base=pb, base_no_credit=pb0, cells=cells, c092=r92,
               diag_c092_vs_mix2=dict(**bd, mix2=perf(m2), cand=perf(mix092(C_PRIMARY))),
               c061_rebuild=dict(window="2020-01-01~2026-12-05", base=s61b, credited=s61),
               thresholds=dict(dcal=DTHR, p=PTHR), mdd_floor=MDD_FLOOR,
               seed=SEED, block=BLOCK, nboot=NBOOT, trials=dict(before=496, after=498))
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float))
    (HERE / "run.log").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
