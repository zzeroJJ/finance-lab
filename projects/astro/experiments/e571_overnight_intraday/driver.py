"""e571 — 하루 수익을 야간(종가→시가)과 장중(시가→종가)으로 가른다.

f = mean(y_I) - mean(y_N), bp/일.
y_I = 1e4*ln(Close_t / Open_t)        (장중)
y_N = 1e4*ln(Open_t / Close_{t-1})   (야간)
S&P500 일별 OHLC. A1은 1962-01-02부터 OHLC가 실제 값이다(그 이전은 네 값이 같다).

사용: python driver.py [power|main|sens|selftest]
power 모드는 SD·SE·MDE·일수만 출력하고 f 점값을 내지 않는다.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
SP = ROOT / "data/raw/sp500_yahoo_1d_20261022.csv"

START, END = "1962-01-02", "2026-10-22"
HALF = "1994-01-01"
DELTA = 3.00
K_MDE, BLOCK, B = 2.8, 21, 4000
SEED_B, SEED_S = 571001, 571002
GAPMAX, CLIP = 10, 2500.0


def load():
    d = pd.read_csv(SP, parse_dates=["Date"])[["Date", "Open", "High", "Low", "Close"]]
    d = d.dropna().sort_values("Date").reset_index(drop=True)
    d = d[(d.Date >= START) & (d.Date <= END)].reset_index(drop=True)
    gap = d.Date.diff().dt.days.fillna(99).to_numpy()
    o, c = d.Open.to_numpy(float), d.Close.to_numpy(float)
    pc = d.Close.shift(1).to_numpy(float)
    yi = 1e4 * np.log(c / o)
    yn = 1e4 * np.log(o / pc)
    tot = 1e4 * np.log(c / pc)
    ok = (gap <= GAPMAX) & np.isfinite(yi) & np.isfinite(yn) & (np.abs(tot) <= CLIP)
    out = pd.DataFrame(dict(date=d.Date[ok], yi=yi[ok], yn=yn[ok], tot=tot[ok]))
    return out.reset_index(drop=True)


def f_of(yi, yn):
    return float(yi.mean() - yn.mean())


def boot_mean(d, Bn=B, seed=SEED_B, block=BLOCK):
    rng = np.random.default_rng(seed)
    n = d.size
    nb = int(np.ceil(n / block))
    out = np.empty(Bn)
    for i in range(Bn):
        st = rng.integers(0, n, size=nb)
        idx = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out[i] = d[idx].mean()
    return out


def main(mode="main"):
    P = load()
    d = (P.yi - P.yn).to_numpy()
    f = f_of(P.yi.to_numpy(), P.yn.to_numpy())
    res = {"experiment": "e571_overnight_intraday", "window": [str(P.date.min().date()), str(P.date.max().date())],
           "rows": int(len(P)), "delta_star": DELTA}
    if mode == "power":
        sd = float(d.std(ddof=1))
        v = boot_mean(d, 500, SEED_B)
        se = float(v.std(ddof=1))
        res.update({"sd_diff": round(sd, 3), "se_iid": round(sd / np.sqrt(len(d)), 4),
                    "se_boot500": round(se, 4), "mde": round(K_MDE * se, 4),
                    "feasible": bool(K_MDE * se <= DELTA)})
        print(json.dumps(res, indent=1, ensure_ascii=False))
        return res

    v = boot_mean(d, B, SEED_B)
    se = float(v.std(ddof=1))
    p_boot = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    mde = K_MDE * se
    h = P.date < np.datetime64(HALF)
    f1 = f_of(P.yi[h].to_numpy(), P.yn[h].to_numpy())
    f2 = f_of(P.yi[~h].to_numpy(), P.yn[~h].to_numpy())

    if f <= -DELTA and p_boot < .05 and f1 < 0 and f2 < 0:
        judge = "규칙 1 — 장중이 야간보다 약하다"
    elif abs(f) < DELTA and mde <= DELTA:
        judge = "규칙 2 — 차이 없음"
    elif f >= DELTA and p_boot < .05 and f1 > 0 and f2 > 0:
        judge = "규칙 3 — 장중이 야간보다 강하다"
    else:
        judge = "규칙 4 — 판별 불가"
    res.update({"mean_intraday": round(float(P.yi.mean()), 4), "mean_overnight": round(float(P.yn.mean()), 4),
                "f": round(f, 4), "se": round(se, 4), "mde": round(mde, 4), "p_boot": p_boot,
                "ci": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)],
                "half1": round(f1, 4), "half2": round(f2, 4), "half_split": HALF,
                "n1": int(h.sum()), "n2": int((~h).sum()), "judge": judge})
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def sens():
    P = load()
    out = {}
    for lab, lo, hi in (("1962_1989", "1962-01-02", "1989-12-31"), ("1990_2026", "1990-01-02", "2026-10-22"),
                        ("2000_2026", "2000-01-01", "2026-10-22"), ("2013_2026", "2013-01-02", "2026-10-22")):
        q = P[(P.date >= np.datetime64(lo)) & (P.date <= np.datetime64(hi))]
        out[lab] = round(f_of(q.yi.to_numpy(), q.yn.to_numpy()), 4)
    out["total_close_to_close"] = round(float(P.tot.mean()), 4)
    out["sum_legs"] = round(float(P.yi.mean() + P.yn.mean()), 4)
    # 무위험 차감(초과수익) 없이도 같은지: 원자료 값 그대로다
    return out


def selftest():
    P = load()
    out = {}
    out["n"] = int(len(P))
    out["a_sum_identity"] = float(np.abs((P.yi + P.yn) - P.tot).max())
    out["a_ok"] = bool(out["a_sum_identity"] < 1e-9)
    yi, yn = P.yi.to_numpy(), P.yn.to_numpy()
    f0 = f_of(yi, yn)
    out["b_inject"] = round(f_of(yi + 5.0, yn) - f0, 6)
    out["b_ok"] = bool(abs(out["b_inject"] - 5.0) < 1e-9)
    d = yi - yn
    out["c_bit"] = bool(np.array_equal(boot_mean(d, 30, SEED_B), boot_mean(d, 30, SEED_B)))
    out["d_first"] = str(P.date.min().date())
    out["d_ok"] = bool(str(P.date.min().date()) >= "1962-01-02")
    out["e_nan"] = int(P[["yi", "yn"]].isna().sum().sum())
    out["e_ok"] = bool(out["e_nan"] == 0)
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "selftest":
        selftest()
    elif mode == "sens":
        print(json.dumps(sens(), indent=1, ensure_ascii=False))
    else:
        main(mode)
