"""e533 — 월 단위로 잡히는 계절(핼러윈 11~4월 우위, 9월 약세)을 1871~2026에서 재검.

Shiller 월별 실질 수익(bp/월). 반년 블록이 필요한 핼러윈은 검정력이 서고, 한 달짜리 9월 셀은
보통 안 선다. power 모드에서 둘을 따로 재고, 선 것만 주 검정으로 쓴다.

f_HALL = mean(11~4월) − mean(5~10월)
f_SEP  = mean(9월)   − mean(나머지 11개월)

사용: python driver.py [power|main|sens|selftest]
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
SRC = ROOT / "data/raw/shiller_ie_data_monthly.csv"

K_MDE, B_BOOT = 2.8, 4000
SEED_B = 533001
OOS = 1928


def load(real=True):
    d = pd.read_csv(SRC)
    d["t"] = pd.PeriodIndex(d.month, freq="M").to_timestamp()
    d = d.sort_values("t").reset_index(drop=True)
    p = d.sp_price.astype(float)
    r = p.pct_change() * 10000.0
    if real:
        c = d.cpi.astype(float)
        r = ((1 + r / 10000.0) * (c.shift(1) / c) - 1) * 10000.0
    d["r"] = r
    d = d.dropna(subset=["r"]).reset_index(drop=True)
    d["yr"] = d.t.dt.year
    d["mo"] = d.t.dt.month
    d["hall"] = (d.mo >= 11) | (d.mo <= 4)          # 11~4월
    d["sep"] = d.mo == 9
    return d


def f_hall(d):
    a = d[d.hall].r
    b = d[~d.hall].r
    return float(a.mean() - b.mean())


def f_sep(d):
    return float(d[d.sep].r.mean() - d[~d.sep].r.mean())


def boot(d, fn, B, seed):
    """연 단위 재표집: 연도를 뽑아 그 해 월들을 통째로 넣는다."""
    rng = np.random.default_rng(seed)
    yrs = np.unique(d.yr.to_numpy())
    groups = {y: d[d.yr == y] for y in yrs}
    out = []
    n = len(yrs)
    for _ in range(B):
        s = rng.integers(0, n, size=n)
        q = pd.concat([groups[yrs[i]] for i in s], ignore_index=True)
        try:
            out.append(fn(q))
        except Exception:
            continue
    return np.array(out)


def main(mode="main"):
    d = load()
    res = {"experiment": "e533_monthly_seasonal", "window": [str(d.t.min().date()), str(d.t.max().date())],
           "rows": int(len(d)), "source": "shiller_ie_data_monthly 실질(CPI)"}
    if mode == "power":
        for nm, fn in (("HALL", f_hall), ("SEP", f_sep)):
            v = boot(d, fn, 500, SEED_B)
            se = float(v.std(ddof=1))
            res[nm] = {"se": round(se, 2), "mde": round(K_MDE * se, 2), "n": int(len(d))}
        print(json.dumps(res, indent=1, ensure_ascii=False))
        return res

    out = {}
    for nm, fn, delta in (("HALL", f_hall, 60.0), ("SEP", f_sep, 100.0)):
        f = fn(d)
        v = boot(d, fn, B_BOOT, SEED_B + (0 if nm == "HALL" else 1))
        se = float(v.std(ddof=1))
        p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
        pre, post = d[d.yr < OOS], d[d.yr >= OOS]
        out[nm] = {"f": round(f, 2), "se": round(se, 2), "mde": round(K_MDE * se, 2), "p_boot": p,
                   "delta": delta, "oos_pre": round(fn(pre), 2), "oos_post": round(fn(post), 2),
                   "feasible": bool(K_MDE * se <= delta)}
    res["cells"] = out

    # 핼러윈 주 검정 판정 (δ* 40)
    h = out["HALL"]
    if h["f"] >= 60 and h["p_boot"] < .05 and h["oos_pre"] > 0 and h["oos_post"] > 0:
        hv = "규칙 1 — 11~4월 우위가 156년에서 유지된다"
    elif abs(h["f"]) < 60 and h["mde"] <= 60:
        hv = "규칙 2 — 차이 없음"
    elif h["f"] <= -60 and h["p_boot"] < .05 and h["oos_pre"] < 0 and h["oos_post"] < 0:
        hv = "규칙 3 — 반대"
    else:
        hv = "규칙 4 — 판별 불가"
    res["HALL_verdict"] = hv
    res["note_sep"] = "9월 셀은 MDE가 δ*를 넘어 판정에 쓰지 않는다" if out["SEP"]["mde"] > out["SEP"]["delta"] else "9월 셀 판정 가능"
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def selftest():
    d = load()
    out = {"rows": int(len(d)), "first": str(d.t.min().date()), "last": str(d.t.max().date())}
    out["n_hall_months"] = int(d.hall.sum())
    out["n_sep"] = int(d.sep.sum())
    out["a_pass"] = bool(out["rows"] > 1800 and out["n_hall_months"] > 900)
    # 손계산
    T = pd.DataFrame({"r": [10., 10., 0., 0.], "hall": [True, True, False, False],
                      "sep": [False, False, True, False], "yr": [1, 1, 1, 2]})
    out["hand_hall"] = round(T[T.hall].r.mean() - T[~T.hall].r.mean(), 6)
    out["hand_pass"] = bool(abs(out["hand_hall"] - 10.0) < 1e-9)
    # 주입
    Q = d.copy()
    Q.loc[Q.hall, "r"] += 100.0
    f0, f1 = f_hall(d), f_hall(Q)
    out["inject"] = round(f1 - f0, 3)
    out["inject_pass"] = bool(abs((f1 - f0) - 100.0) < 1e-6)
    out["mean_real_bp"] = round(float(d.r.mean()), 2)
    # 월 개수 균형: 핼러윈 6개월이 맞는지
    c = d.mo.value_counts().sort_index()
    out["hall_months"] = sorted(c[(c.index >= 11) | (c.index <= 4)].index.tolist())
    out["b_pass"] = bool(out["hall_months"] == [1, 2, 3, 4, 11, 12])
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "selftest":
        selftest()
    else:
        main(mode)
