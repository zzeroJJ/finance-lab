"""q011 — 주식·채권 상관 국면 조건화.

사전등록: projects/quant/prereg.md §q011_corr_regime_conditioning (커밋 d9b33a4).
실행: /home/rakazo/venv/bin/python run.py

책은 넷. C0(기준), CUT50(q008 as-of), COND(W)(상관<0에서만 회전), CONDP(W)(상관>0에서만 회전, 진단).
창 격자 1차 {12,24,36,48,60}. 양수 ΔCAGR이 하나도 없으면 72·84·96·108·120을 하나씩 더하고
처음 양수가 나온 창에서 멈춘다(사전등록 §3 확장 규칙).
"""
from __future__ import annotations

import importlib.util
import json
import sys
from math import erf, sqrt
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "projects/quant/code"))

import c0_books as BOOKS  # noqa: E402

Q8 = REPO / "projects/quant/experiments/q008_asof_splice_repair"
spec = importlib.util.spec_from_file_location("q8run", Q8 / "run.py")
Q8R = importlib.util.module_from_spec(spec)
sys.modules["q8run"] = Q8R
spec.loader.exec_module(Q8R)  # type: ignore[union-attr]

A = Q8R.A
KS = A.KS
HOLD = Q8R.HOLD
BAD = Q8R.BAD
SPLIT = ("1990-01-02", "2008-12-31"), ("2009-01-01", "2026-08-31")
SEED = 20261116
COST_KEEP = A.COST_BPS


# ---------------------------------------------------------------- 지표
def metrics(r: pd.Series, lo: str = HOLD[0], hi: str = HOLD[1]) -> dict:
    x = r[(r.index >= lo) & (r.index <= hi)].fillna(0.0)
    if len(x) < 2:
        return {}
    eq = (1.0 + x).cumprod()
    yrs = (x.index[-1] - x.index[0]).days / 365.25
    cagr = float(eq.iloc[-1] ** (1.0 / yrs) - 1.0)
    mdd = float((eq / eq.cummax() - 1.0).min())
    mr = (1.0 + x).resample("ME").prod() - 1.0
    tbm = A.R_TB[(A.R_TB.index >= lo) & (A.R_TB.index <= hi)].resample("ME").sum()
    ex = (mr - tbm.reindex(mr.index).fillna(0.0)).dropna()
    sharpe = float(ex.mean() / ex.std() * np.sqrt(12))
    return {"cagr": round(cagr * 100, 2), "mdd": round(mdd * 100, 2), "sharpe": round(sharpe, 3),
            "n_days": int(len(x)),
            "start": str(x.index[0].date()), "end": str(x.index[-1].date())}


def cagr_of(r: np.ndarray) -> float:
    eq = np.cumprod(1.0 + r)
    return float(eq[-1] ** (252.0 / len(r)) - 1.0) if eq[-1] > 0 else np.nan


def mdd_of(r: np.ndarray) -> float:
    eq = np.cumprod(1.0 + r)
    return float((eq / np.maximum.accumulate(eq) - 1.0).min())


def sharpe_of(r: np.ndarray) -> float:
    s = r.std(ddof=1)
    return float(r.mean() / s * np.sqrt(252)) if s > 0 else np.nan


def Phi(z: float) -> float:
    return 0.5 * (1.0 + erf(z / sqrt(2.0)))


def PhiInv(p: float) -> float:
    lo, hi = -12.0, 12.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if Phi(mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# ---------------------------------------------------------------- 회전 조건
def cut_gated(w: pd.DataFrame, states, corr: np.ndarray, thr: float = 0.0,
              mode: str = "neg", warm: str = "open", ratio: float = 0.5):
    """BAD이면서 상관 조건을 만족하는 결정일에서만 SPX ratio만큼 B10으로 옮긴다.

    warm='open'  이면 상관이 아직 없을 때(NaN) 회전을 허용한다(= CUT50과 같다).
    warm='closed'면 막는다(= C0과 같다).
    """
    w = w.copy()
    si = w.columns.get_loc("SPX")
    bi = w.columns.get_loc("B10")
    gate, blocked = [], 0
    for i, st in enumerate(states):
        if st not in BAD:
            gate.append(False)
            continue
        c = float(corr[i]) if i < len(corr) else np.nan
        if not np.isfinite(c):
            if warm == "open":
                gate.append(True)
            else:
                gate.append(False)
                blocked += 1
            continue
        ok = (c < thr) if mode == "neg" else (c > thr)
        gate.append(bool(ok))
        if not ok:
            blocked += 1
    for i in np.where(gate)[0]:
        s = float(w["SPX"].iloc[i])
        w.iloc[i, si] = s * (1.0 - ratio)
        w.iloc[i, bi] += s * ratio
    return w, int(np.sum(gate)), blocked


def corr_series(m: pd.DataFrame, W: int, D: pd.DatetimeIndex) -> np.ndarray:
    """결정일 D까지의 최근 W개월 수익률 상관(그 시점 값만).

    m은 라벨 단위로 467행이고 책의 결정일 D는 앞 두 행이 평활 때문에 빠진다.
    인덱스를 결정일로 붙여 D에 맞춰 정렬한다(어긋나면 2개월 밀린다).
    """
    spx = m["spx_tr"].astype(float).pct_change()
    b10 = m["b10"].astype(float).pct_change()
    r = spx.rolling(W, min_periods=W).corr(b10)
    ser = pd.Series(r.to_numpy(), index=pd.DatetimeIndex(m["D"]))
    return ser.reindex(D).to_numpy()


def avg_series(d: dict) -> pd.Series:
    """오프셋 k -> 일별 수익 Series 사전을 11개 평균한다."""
    return pd.concat([d[k] for k in KS], axis=1).mean(axis=1)


def main() -> int:
    rng = np.random.default_rng(SEED)

    # ---- 오프셋별 입력 캐시
    cache = {}
    for k in KS:
        books = BOOKS.monthly_books(k)
        D = pd.DatetimeIndex(books["C0"].index)
        m = books["m"]
        cache[k] = {
            "cut": (Q8R.cut(books["C0"], [Q8R.state_new(pd.Timestamp(d)) for d in D], BAD), D),
            "states": [Q8R.state_new(pd.Timestamp(d)) for d in D],
            "m": m, "D": D, "c0": books["C0"],
        }

    out = {"prereg": "d9b33a4", "hold": HOLD, "bad_set": sorted(BAD), "seed": SEED,
           "corr_def": "W개월 월별 SPX·B10 단순수익 피어슨, 결정일 포함, min_periods=W",
           "windows": {}, "extension_used": False}

    # ---- 기준선과 CUT50
    per_k = {"c0": {}, "cut": {}}
    for k in KS:
        c = cache[k]
        per_k["c0"][k] = A.simulate(BOOKS.ASSETS[["SPX", "B10"]], c["c0"], fin_mode="tb")["r"]
        per_k["cut"][k] = A.simulate(BOOKS.ASSETS[["SPX", "B10"]], c["cut"][0], fin_mode="tb")["r"]
    base = {"c0": metrics(avg_series(per_k["c0"])), "cut": metrics(avg_series(per_k["cut"]))}
    base["d_cut"] = {f: round(base["cut"][f] - base["c0"][f], 2) for f in ("cagr", "mdd", "sharpe")}
    out["base"] = base
    x0 = avg_series(per_k["c0"]).loc[HOLD[0]:HOLD[1]].fillna(0.0)

    # ---- 창별 실행
    def run_window(W: int, tag: str, thr: float = 0.0, mode: str = "neg",
                   warm: str = "open", ratio: float = 0.5) -> dict:
        pk, rot, blk, bad_n = {}, 0, 0, 0
        for k in KS:
            c = cache[k]
            corr = corr_series(c["m"], W, c["D"])
            w, nrot, nblk = cut_gated(c["c0"], c["states"], corr, thr, mode, warm, ratio)
            rot += nrot
            blk += nblk
            bad_n += sum(1 for s in c["states"] if s in BAD)
            pk[k] = A.simulate(BOOKS.ASSETS[["SPX", "B10"]], w, fin_mode="tb")["r"]
        ser = avg_series(pk)
        mm = metrics(ser)
        mm["d_cagr"] = round(mm["cagr"] - base["c0"]["cagr"], 2)
        mm["d_mdd"] = round(mm["mdd"] - base["c0"]["mdd"], 2)
        mm["d_sharpe"] = round(mm["sharpe"] - base["c0"]["sharpe"], 3)
        mm["rot_months"] = int(rot)
        mm["blocked_bad_months"] = int(blk)
        mm["bad_months"] = int(bad_n)
        mm["blocked_share"] = round(blk / bad_n, 3) if bad_n else None
        return mm, ser, pk

    primary = [12, 24, 36, 48, 60]
    compute = list(primary)
    for W in compute:
        mm, ser, pk = run_window(W, "cond")
        per_k.setdefault("cond", {})[W] = ser
        mm2, _, _ = run_window(W, "condp", mode="pos")
        mm["control_pos"] = {k: mm2[k] for k in ("d_cagr", "d_mdd", "d_sharpe", "rot_months")}
        out["windows"][str(W)] = mm
        print(f"W={W:3d} dCAGR={mm['d_cagr']:+.2f} dMDD={mm['d_mdd']:+.2f} "
              f"dSR={mm['d_sharpe']:+.3f} rot={mm['rot_months']:4d} "
              f"ctrl={mm['control_pos']['d_cagr']:+.2f}", flush=True)

    # ---- 확장 규칙
    if max(out["windows"][str(W)]["d_cagr"] for W in primary) <= 0:
        out["extension_used"] = True
        for W in (72, 84, 96, 108, 120):
            mm, ser, pk = run_window(W, "cond")
            per_k.setdefault("cond", {})[W] = ser
            mm2, _, _ = run_window(W, "condp", mode="pos")
            mm["control_pos"] = {k: mm2[k] for k in ("d_cagr", "d_mdd", "d_sharpe", "rot_months")}
            out["windows"][str(W)] = mm
            compute.append(W)
            print(f"W={W:3d} dCAGR={mm['d_cagr']:+.2f} (확장)", flush=True)
            if mm["d_cagr"] > 0:
                break
    out["windows_tried"] = compute
    out["N_trials"] = len(compute)

    keys = sorted(out["windows"], key=lambda s: int(s))
    best = max(keys, key=lambda s: out["windows"][s]["d_cagr"])
    Wb = int(best)
    out["best"] = {"W": Wb, "n_trials": len(compute), **out["windows"][best]}
    xb = per_k["cond"][Wb].loc[HOLD[0]:HOLD[1]].fillna(0.0)
    xb2 = xb.reindex(x0.index).fillna(0.0).to_numpy()
    x0v = x0.to_numpy()

    # ---- 부트스트랩(p)
    T = len(x0v)
    B = 2000
    boot = {}
    for L in (21, 63, 126, 252):
        nblk = int(np.ceil(T / L))
        dC, dM, dS = np.empty(B), np.empty(B), np.empty(B)
        for b in range(B):
            starts = rng.integers(0, T - L + 1, nblk)
            idx = np.concatenate([np.arange(s, s + L) for s in starts])[:T]
            a, bb = x0v[idx], xb2[idx]
            dC[b] = cagr_of(bb) - cagr_of(a)
            dM[b] = mdd_of(bb) - mdd_of(a)
            dS[b] = sharpe_of(bb) - sharpe_of(a)
        boot[f"L{L}"] = {
            "p_dcagr_le0": round(float((dC <= 0).mean()), 4),
            "p_dmdd_le0": round(float((dM <= 0).mean()), 4),
            "p_dsharpe_le0": round(float((dS <= 0).mean()), 4),
            "d_cagr_mean": round(float(dC.mean()), 3),
            "d_cagr_sd": round(float(dC.std(ddof=1)), 3),
            "d_cagr_ci90": [round(float(np.percentile(dC, 5)), 3), round(float(np.percentile(dC, 95)), 3)],
            "dmdd_ci90": [round(float(np.percentile(dM, 5)), 3), round(float(np.percentile(dM, 95)), 3)],
        }
    out["bootstrap"] = boot

    # ---- DSR (N = 실제로 계산한 창 수). sr은 전부 일별 단위로 둔다.
    def daily_sr(r: pd.Series) -> float:
        x = r.loc[HOLD[0]:HOLD[1]].fillna(0.0).to_numpy()
        return float(x.mean() / x.std(ddof=1))

    trial_sr = [daily_sr(per_k["cond"][W]) for W in compute]
    sr_d = daily_sr(per_k["cond"][Wb])
    g3 = float(pd.Series(xb2).skew())
    g4 = float(pd.Series(xb2).kurtosis() + 3.0)
    gam = 0.5772156649
    var_sr = float(np.var(trial_sr, ddof=1)) if len(trial_sr) > 1 else 0.0
    dsr = {}
    for N in (1, len(compute)):
        z = (1 - gam) * PhiInv(1 - 1.0 / N) + gam * PhiInv(1 - 1.0 / (N * np.e))
        sr0 = sqrt(var_sr) * z if N > 1 else 0.0
        den = sqrt(max(1e-12, 1 - g3 * sr_d + (g4 - 1) / 4 * sr_d ** 2))
        dsr[f"N{N}"] = round(Phi((sr_d - sr0) * sqrt(T - 1) / den), 4)
    out["dsr"] = {"trial_sharpe_ann": [round(s * sqrt(252), 3) for s in trial_sr],
                  "trial_sr_sd_daily": round(sqrt(var_sr), 5),
                  "sr_best_ann": round(sr_d * sqrt(252), 3),
                  "skew": round(g3, 3), "kurt": round(g4, 3), "by_N": dsr,
                  "note": "N은 창 격자에서 실제로 계산한 개수(확장 포함). sr은 일별 단위."}

    # ---- 판정 5조건
    out["halves"] = {"first_cagr": round(metrics(per_k["cond"][Wb], *SPLIT[0])["cagr"], 2),
                     "first_c0_cagr": round(metrics(avg_series(per_k["c0"]), *SPLIT[0])["cagr"], 2),
                     "second_cagr": round(metrics(per_k["cond"][Wb], *SPLIT[1])["cagr"], 2),
                     "second_c0_cagr": round(metrics(avg_series(per_k["c0"]), *SPLIT[1])["cagr"], 2)}
    out["halves"]["d_first"] = round(out["halves"]["first_cagr"] - out["halves"]["first_c0_cagr"], 2)
    out["halves"]["d_second"] = round(out["halves"]["second_cagr"] - out["halves"]["second_c0_cagr"], 2)

    nb = {}
    for W in (Wb - 12, Wb + 12):
        if str(W) in out["windows"]:
            nb[str(W)] = out["windows"][str(W)]["d_cagr"]
        elif W >= 12:
            mm, ser, _ = run_window(W, "cond")
            nb[str(W)] = mm["d_cagr"]
            out["windows"][str(W)] = mm
            out["neighbor_added"] = out.get("neighbor_added", []) + [W]
    out["neighbors"] = nb

    p_all = [boot[f"L{L}"]["p_dcagr_le0"] for L in (21, 63, 126, 252)]
    conds = {
        "c1_d_cagr_pos": out["best"]["d_cagr"] > 0,
        "c2_p_lt_010": max(p_all) < 0.10,
        "c3_dsr_ge_095": dsr.get(f"N{len(compute)}", 0.0) >= 0.95,
        "c4_both_halves_pos": out["halves"]["d_first"] > 0 and out["halves"]["d_second"] > 0,
        "c5_neighbors_pos": all(v > 0 for v in nb.values()) if nb else False,
    }
    out["verdict_conditions"] = conds
    out["verdict"] = "후보 등록 가능" if all(conds.values()) else "미입증"

    # ---- 강건성 (판정에 안 씀)
    rob = {}
    keep = A.COST_BPS
    for bp in (5.0, 10.0, 20.0):
        A.COST_BPS = bp
        mm, _, _ = run_window(Wb, "cond")
        rob[f"cost_{int(bp)}bp"] = mm["d_cagr"]
    A.COST_BPS = keep
    for thr in (-0.1, 0.1):
        mm, _, _ = run_window(Wb, "cond", thr=thr)
        rob[f"thr_{thr:+.1f}"] = mm["d_cagr"]
    for ratio in (0.25, 1.0):
        mm, _, _ = run_window(Wb, "cond", ratio=ratio)
        rob[f"ratio_{ratio:.2f}"] = mm["d_cagr"]
    mm, _, _ = run_window(Wb, "cond", warm="closed")
    rob["warmup_closed"] = mm["d_cagr"]
    out["robustness"] = rob

    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2, default=str))
    print(json.dumps({k: out[k] for k in ("base", "best", "verdict_conditions", "verdict",
                                          "halves", "neighbors", "robustness", "dsr")},
                     ensure_ascii=False, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
