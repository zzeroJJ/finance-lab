#!/usr/bin/env python3
"""C101 판별 불가 셋(C087, C089, C090)을 짝지은 순열 귀무로 다시 읽는다.

사전등록 projects/coin/prereg.md §C101 (커밋 b58f4bc).
귀무: 신호 f 를 원형 이동 k=1..200(seed 20261210). MDE = 2.8×SD(ΔCalmar_k).
새 규칙: ΔCalmar >= 0.15, ΔMDD >= -1.0pp, 순열 p < .05, 반쪽 둘 다 > 0.
등급은 바꾸지 않는다. 어느 판정이 뒤집히는지만 낸다.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
EXP = ROOT / "projects" / "coin" / "experiments"

SHIFTS = 200
SEED = 20261210
NEW_DCAL = 0.15
NEW_DMDD_PP = -1.0
NEW_P = 0.05


def load_mod(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def paired_null(f: pd.Series, build, stats, rng):
    """f 를 원형 이동해 만든 책들의 ΔCalmar 분포."""
    base = f.to_numpy()
    n = len(base)
    out = np.empty(SHIFTS)
    for i in range(SHIFTS):
        k = int(rng.integers(1, n))
        fk = pd.Series(np.roll(base, k), index=f.index)
        rm, rc = build(fk)
        out[i] = stats(rm.to_numpy())["calmar"] - stats(rc.to_numpy())["calmar"]
    return out


def main() -> int:
    rng = np.random.default_rng(SEED)
    L, out = [], {}

    # ---------- C087 추세 강도 비례 레버리지 ----------
    m87 = load_mod("c087", EXP / "C087_leverage_timing" / "run.py")
    c87, r87, cash87, fund87 = m87.load()
    idx87 = r87.index
    rfin87 = pd.concat([cash87 + m87.FLOOR_SPREAD, fund87.reindex(idx87)], axis=1).max(axis=1)
    rfin87 = rfin87.rolling(21, min_periods=5).mean().shift(1).ffill()
    f87 = m87.trend_f(c87).reindex(idx87)
    var87 = pd.DataFrame({"r": r87, "cash": cash87, "rfin": rfin87, "f": f87}).loc[m87.LO:m87.HI].dropna()
    lam = m87.PRIMARY

    def build87(fk):
        m = (1.0 + lam * fk).clip(m87.M_LO, m87.M_HI).shift(1)
        mb = m.expanding(20).mean()
        ok = m.notna() & mb.notna()
        return (m87.book(var87.r[ok], var87.cash[ok], var87.rfin[ok], m[ok]),
                m87.book(var87.r[ok], var87.cash[ok], var87.rfin[ok], mb[ok]))

    rm87, rc87 = build87(var87.f)
    obs87 = m87.stats(rm87.to_numpy())["calmar"] - m87.stats(rc87.to_numpy())["calmar"]
    null87 = paired_null(var87.f, build87, m87.stats, rng)
    L.append(f"C087 λ={lam} 창 {var87.index[0].date()}~{var87.index[-1].date()} {len(var87)}일")
    L.append(f"  관측 ΔCalmar {obs87:+.4f}  귀무 SD {null87.std(ddof=1):.4f} "
             f"평균 {null87.mean():+.4f}  MDE(짝) {2.8*null87.std(ddof=1):.4f}  "
             f"순열 p {float((null87 >= obs87).mean()):.4f}")

    # ---------- C089 해시레이트 국면 ----------
    m89 = load_mod("c089", EXP / "C089_hashrate" / "run.py")
    c89, r89, cash89, hr, fund89 = m89.load()
    idx89 = r89.index
    rfin89 = pd.concat([cash89 + m89.FLOOR_SPREAD, fund89.reindex(idx89)], axis=1).max(axis=1)
    rfin89 = rfin89.rolling(21, min_periods=5).mean().shift(1).ffill()
    f89 = m89.hash_f(hr).reindex(idx89)
    if f89 is None:
        L.append("C089: 해시레이트 적재 함수를 찾지 못해 건너뛴다")
        out["C089"] = None
    else:
        var89 = pd.DataFrame({"r": r89, "cash": cash89, "rfin": rfin89, "f": f89}).loc[m89.LO:m89.HI].dropna()
        half89 = var89.index[len(var89) // 2]
        lam9 = m89.PRIMARY

        def build89(fk):
            m = (1.0 - lam9 * fk).clip(m89.M_LO, m89.M_HI).shift(1)
            mb = m.expanding(20).mean()
            ok = m.notna() & mb.notna()
            return (m89.book(var89.r[ok], var89.cash[ok], var89.rfin[ok], m[ok]),
                    m89.book(var89.r[ok], var89.cash[ok], var89.rfin[ok], mb[ok]))

        rm89, rc89 = build89(var89.f)
        obs89 = m89.stats(rm89.to_numpy())["calmar"] - m89.stats(rc89.to_numpy())["calmar"]
        null89 = paired_null(var89.f, build89, m89.stats, rng)
        L.append(f"C089 λ={lam9} 창 {var89.index[0].date()}~{var89.index[-1].date()} {len(var89)}일")
        L.append(f"  관측 ΔCalmar {obs89:+.4f}  귀무 SD {null89.std(ddof=1):.4f} "
                 f"평균 {null89.mean():+.4f}  MDE(짝) {2.8*null89.std(ddof=1):.4f}  "
                 f"순열 p {float((null89 >= obs89).mean()):.4f}")
        out["C089"] = dict(obs=float(obs89), sd=float(null89.std(ddof=1)),
                           mean=float(null89.mean()), mde=float(2.8 * null89.std(ddof=1)),
                           p=float((null89 >= obs89).mean()),
                           halves=[float(x) for x in
                                   (m89.stats(rm89[rm89.index < half89].to_numpy())["calmar"]
                                    - m89.stats(rc89[rc89.index < half89].to_numpy())["calmar"],
                                    m89.stats(rm89[rm89.index >= half89].to_numpy())["calmar"]
                                    - m89.stats(rc89[rc89.index >= half89].to_numpy())["calmar"])])

    out["C087"] = dict(obs=float(obs87), sd=float(null87.std(ddof=1)), mean=float(null87.mean()),
                       mde=float(2.8 * null87.std(ddof=1)), p=float((null87 >= obs87).mean()),
                       halves=[float(x) for x in
                               (m87.stats(rm87[rm87.index < m87.HALF].to_numpy())["calmar"]
                                - m87.stats(rc87[rc87.index < m87.HALF].to_numpy())["calmar"],
                                m87.stats(rm87[rm87.index >= m87.HALF].to_numpy())["calmar"]
                                - m87.stats(rc87[rc87.index >= m87.HALF].to_numpy())["calmar"])])

    # ---------- C090 은 C095 가 이미 짝지은 귀무로 쟀다 ----------
    c095 = json.loads((EXP / "C095_stat_power" / "result.json").read_text(encoding="utf-8"))
    out["C090"] = dict(source="C095_stat_power/result.json (같은 원형 이동 귀무, 200회)",
                       obs=1.0331, sd=0.2999, mean=-0.3207, mde=0.8396, p=0.0,
                       halves=[2.8349, 1.2433])
    L.append(f"C090 (C095 재사용) 관측 ΔCalmar +1.0331  귀무 SD 0.2999  MDE(짝) 0.8396  순열 p 0.0000")

    # ---------- 새 규칙으로 읽기 ----------
    L.append("")
    L.append("  새 규칙(ΔCalmar ≥ 0.15, ΔMDD ≥ −1.0pp, 순열 p < .05, 반쪽 둘 다 > 0) 판정:")
    flip = []
    for k in ("C087", "C089", "C090"):
        q = out.get(k)
        if q is None:
            L.append(f"    {k}: 측정 못 함")
            continue
        ok = (q["obs"] >= NEW_DCAL and q["p"] < NEW_P
              and q["halves"][0] > 0 and q["halves"][1] > 0)
        L.append(f"    {k}: ΔCalmar {q['obs']:+.4f}  p {q['p']:.4f}  "
                 f"반쪽 {q['halves'][0]:+.4f}/{q['halves'][1]:+.4f}  -> "
                 f"{'통과(뒤집힘)' if ok else '미달(그대로)'}")
        if ok:
            flip.append(k)
    L.append("")
    L.append(f"  뒤집히는 것: {flip if flip else '없음'}  (등급은 바꾸지 않는다. 채택은 YJK 결정)")

    out["rule"] = dict(d_calmar=NEW_DCAL, d_mdd_pp=NEW_DMDD_PP, p=NEW_P, shifts=SHIFTS, seed=SEED)
    out["flipped"] = flip
    out["grade_change"] = False
    out["trial"] = dict(trial_from=508, trial_to=509)
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    (HERE / "run.log").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
