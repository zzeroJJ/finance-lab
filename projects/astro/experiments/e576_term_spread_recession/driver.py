"""e576 — Cb1 경기침체 예측: 다음 12개월 안에 침체가 오는 달은 기간 스프레드가 낮은가.

f = mean(T10Y2Y | 12개월 안 침체 있음) - mean(T10Y2Y | 없음), bp.
자료: t10y2y_fred.csv (1976-06~), usrec_fred.csv (NBER 월별 침체 더미).
겹침(12개월)을 반영해 12개월 블록 부트로 SE를 낸다.

사용: python driver.py [power|main|sens|selftest]
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
TN = ROOT / "data/raw/t10y2y_fred.csv"
REC = ROOT / "data/raw/usrec_fred.csv"

START, END = "1976-06", "2025-12"
HALF = "2000-01"
DELTA = 30.00
K_MDE, BLOCK, B = 2.8, 12, 2000
SEED_B = 576001


def load():
    a = pd.read_csv(TN)
    b = pd.read_csv(REC)
    a["d"] = pd.to_datetime(a["observation_date"]); a = a.sort_values("d")
    a["m"] = a["d"].dt.to_period("M")
    a = a.groupby("m", as_index=False)["T10Y2Y"].last()
    b["m"] = pd.PeriodIndex(b["observation_date"], freq="M")
    d = a.merge(b[["m", "USREC"]], on="m", how="left").dropna()
    d = d.sort_values("m").reset_index(drop=True)
    # 12개월 앞 침체 존재 여부 (t+1 .. t+12)
    r = d["USREC"].to_numpy()
    n = len(r)
    lab = np.zeros(n, bool)
    for i in range(n):
        j = min(i + 12, n - 1)
        if i + 1 <= n - 1:
            lab[i] = bool(r[i + 1:j + 1].any())
    d["rec12"] = lab.astype(float)
    d.loc[n - 12:, "rec12"] = np.nan   # 마지막 12개월은 앞을 못 봐 제외
    d = d.dropna(subset=["rec12"]).copy()
    d["rec12"] = d["rec12"].astype(bool)
    d = d[(d["m"].astype(str) >= START) & (d["m"].astype(str) <= END)].reset_index(drop=True)
    d["spread_bp"] = d["T10Y2Y"] * 100.0
    return d


def f_stat(d):
    lab = d["rec12"].astype(bool)
    a = d.loc[lab, "spread_bp"]
    b = d.loc[~lab, "spread_bp"]
    return float(a.mean() - b.mean()), len(a), len(b)


def boot(d, n, nb, seed):
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(nb):
        st = rng.integers(0, n, int(np.ceil(n / BLOCK)))
        ii = ((st[:, None] + np.arange(BLOCK)[None, :]) % n).ravel()[:n]
        out.append(f_stat(d.iloc[ii])[0])
    return np.array(out)


def main(mode="main"):
    d = load()
    n = len(d)
    if mode == "power":
        v = boot(d, n, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        print(json.dumps({"experiment": "e576_term_spread_recession", "rows": n,
                          "dates": [str(d.m.iloc[0]), str(d.m.iloc[-1])],
                          "rec_months": int(d["rec12"].sum()), "share": round(float(d["rec12"].mean()), 3),
                          "se_boot400": round(se, 3), "mde": round(K_MDE * se, 3),
                          "delta": DELTA, "feasible": bool(K_MDE * se <= DELTA)}, indent=1))
        return
    f, n1, n0 = f_stat(d)
    v = boot(d, n, B, SEED_B)
    se = float(v.std(ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    h = (d["m"].astype(str) < HALF).to_numpy()
    h1 = f_stat(d[h])[0]; h2 = f_stat(d[~h])[0]
    res = {"experiment": "e576_term_spread_recession", "rows": n, "f": round(f, 3),
           "se": round(se, 3), "mde": round(K_MDE * se, 3), "delta": DELTA, "p": p,
           "ci": [round(float(np.percentile(v, 2.5)), 3), round(float(np.percentile(v, 97.5)), 3)],
           "half1": round(h1, 3), "half2": round(h2, 3), "n_rec": n1, "n_other": n0,
           "mean_rec": round(float(d.loc[d["rec12"], "spread_bp"].mean()), 2),
           "mean_other": round(float(d.loc[~d["rec12"], "spread_bp"].mean()), 2)}
    res["verdict"] = ("규칙 1 — 침체 앞 12개월 스프레드 낮다" if f <= -DELTA and p < .05 and h1 < 0 and h2 < 0
                      else "규칙 2 — 차이 없음" if abs(f) < DELTA and K_MDE * se <= DELTA
                      else "규칙 3 — 반대" if f >= DELTA and p < .05 and h1 > 0 and h2 > 0
                      else "규칙 4 — 그 밖")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
