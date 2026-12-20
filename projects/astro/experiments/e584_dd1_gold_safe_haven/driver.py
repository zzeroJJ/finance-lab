"""e584 — Dd1 금·원자재 > 안전자산: S&P 500 급락일에 금이 그 밖의 날보다 높은가.

f = mean(r_gold | S&P 일별 수익 <= 그 해 이전 S&P 5백분위) - mean(r_gold | 그 밖), bp/일.
r = 1e4 * ln(C_t / C_{t-1}) (bp). 문턱은 해마다 그 해 1월 1일 이전 S&P 500 전체 일별
로그수익의 5백분위(확장, 1928~). S&P 500 ^GSPC(1927-12-30~2026-10-22)와
GC=F(2000-08-30~2026-10-26)의 공통 거래일, 2000-08-31~2026-10-22.
BLOCK=21 메인, 63·126 강건성.

사용: /home/rakazo/venv/bin/python driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수·이벤트 수만 출력하고 f 점값은 내지 않는다.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
SP = ROOT / "data/raw/sp500_yahoo_1d_20261022.csv"
AU = ROOT / "data/raw/gold_gcf_yahoo_1d_20261027.csv"

START, END = "2000-08-31", "2026-10-22"
HALF = "2013-10-07"
DELTA = 25.00
PCT = 5.0
K_MDE, BLOCK, B = 2.8, 21, 2000
SEED_B = 584001


def load():
    sp = pd.read_csv(SP, parse_dates=["Date"])[["Date", "Close"]].dropna()
    sp = sp.sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
    sp["r_all"] = 1e4 * (np.log(sp["Close"]) - np.log(sp["Close"].shift(1)))
    # 해마다 그 해 이전 전체 S&P 일별 수익의 PCT 백분위
    thr = {}
    for y in range(2000, 2027):
        prior = sp.loc[sp["Date"] < pd.Timestamp(f"{y}-01-01"), "r_all"].dropna().to_numpy()
        thr[y] = float(np.percentile(prior, PCT))
    sp["r_sp"] = sp["r_all"]
    sp = sp[["Date", "r_sp"]].dropna()

    au = pd.read_csv(AU, parse_dates=["Date"])[["Date", "Close"]].dropna()
    au = au.sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
    au["r_gold"] = 1e4 * (np.log(au["Close"]) - np.log(au["Close"].shift(1)))
    au = au[["Date", "r_gold"]].dropna()

    d = au.merge(sp, on="Date", how="inner").dropna().reset_index(drop=True)
    d["year"] = d["Date"].dt.year
    d["cut"] = d["year"].map(thr)
    d["flag"] = d["r_sp"] <= d["cut"]
    d = d[(d["Date"] >= START) & (d["Date"] <= END)].reset_index(drop=True)
    return d, thr


def f_stat(d, col="r_gold", flag="flag"):
    lab = d[flag].astype(bool)
    a = d.loc[lab, col]
    b = d.loc[~lab, col]
    return float(a.mean() - b.mean()), int(len(a)), int(len(b))


def boot(d, n, nb, seed, col="r_gold", flag="flag", block=BLOCK):
    rng = np.random.default_rng(seed)
    arr = d[["r_gold", "flag"]].to_numpy()
    out = []
    for _ in range(nb):
        st = rng.integers(0, n, int(np.ceil(n / block)))
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        sub = arr[ii]
        m = sub[:, 1].astype(bool)
        out.append(sub[m, 0].mean() - sub[~m, 0].mean())
    return np.array(out)


def main(mode="main"):
    d, thr = load()
    n = len(d)
    if mode == "power":
        v = boot(d, n, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        print(json.dumps({"experiment": "e584_dd1_gold_safe_haven", "rows": n,
                          "dates": [str(d["Date"].iloc[0].date()), str(d["Date"].iloc[-1].date())],
                          "events": int(d["flag"].sum()), "share": round(float(d["flag"].mean()), 3),
                          "half_candidate": str(d["Date"].iloc[n // 2].date()),
                          "sd_gold": round(float(d["r_gold"].std(ddof=1)), 3),
                          "cut_2000": round(thr[2000], 3), "cut_2026": round(thr[2026], 3),
                          "se_boot400": round(se, 3), "mde": round(K_MDE * se, 3),
                          "delta": DELTA, "feasible": bool(K_MDE * se <= DELTA)}, indent=1))
        return
    if mode == "selftest":
        toy = pd.DataFrame({"r_gold": np.where(np.arange(100) % 20 == 0, 100.0, 0.0),
                            "flag": np.arange(100) % 20 == 0})
        print(json.dumps({"toy_f": f_stat(toy)[0], "toy_n": f_stat(toy)[1]}))
        # 실제 자료 직접 재계산
        direct = np.mean(d.loc[d["flag"], "r_gold"]) - np.mean(d.loc[~d["flag"], "r_gold"])
        print(json.dumps({"direct_f": float(direct), "rows": n,
                          "first": str(d["Date"].iloc[0].date()), "last": str(d["Date"].iloc[-1].date()),
                          "events": int(d["flag"].sum()),
                          "event_years": int((d.groupby("year")["flag"].sum() > 0).sum())}))
        return

    f, n1, n0 = f_stat(d)
    v = boot(d, n, B, SEED_B)
    se = float(v.std(ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    h = (d["Date"] < pd.Timestamp(HALF)).to_numpy()
    h1 = f_stat(d[h])[0]; h2 = f_stat(d[~h])[0]
    res = {"experiment": "e584_dd1_gold_safe_haven", "rows": n, "events": n1, "non_events": n0,
           "dates": [str(d["Date"].iloc[0].date()), str(d["Date"].iloc[-1].date())],
           "f": round(f, 3), "se": round(se, 3), "mde": round(K_MDE * se, 3), "delta": DELTA, "p": p,
           "ci": [round(float(np.percentile(v, 2.5)), 3), round(float(np.percentile(v, 97.5)), 3)],
           "half1": round(h1, 3), "half2": round(h2, 3),
           "mean_flag": round(float(d.loc[d["flag"], "r_gold"].mean()), 3),
           "mean_other": round(float(d.loc[~d["flag"], "r_gold"].mean()), 3)}
    res["verdict"] = ("규칙 1 — 급락일 금 수익 높다" if f >= DELTA and p < .05 and h1 > 0 and h2 > 0
                      else "규칙 2 — 차이 없음" if abs(f) < DELTA and K_MDE * se <= DELTA
                      else "규칙 3 — 반대" if f <= -DELTA and p < .05 and h1 < 0 and h2 < 0
                      else "규칙 4 — 그 밖")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "sens":
        # 판정 밖 민감도
        sens = {}
        for bl in (63, 126):
            vv = boot(d, n, B, SEED_B + bl, block=bl)
            sens[f"se_block{bl}"] = round(float(vv.std(ddof=1)), 3)
            sens[f"p_block{bl}"] = float((np.sum(np.abs(vv - f) >= abs(f)) + 1) / (len(vv) + 1))
        vv = boot(d, n, B, SEED_B + 7)
        sens["p_seed2"] = float((np.sum(np.abs(vv - f) >= abs(f)) + 1) / (len(vv) + 1))
        # 문턱 10백분위
        thr10 = {}
        sp = pd.read_csv(SP, parse_dates=["Date"])[["Date", "Close"]].dropna()
        sp["r"] = 1e4 * (np.log(sp["Close"]) - np.log(sp["Close"].shift(1)))
        for y in range(2000, 2027):
            thr10[y] = float(np.percentile(sp.loc[sp["Date"] < pd.Timestamp(f"{y}-01-01"), "r"].dropna(), 10.0))
        d10 = d.copy(); d10["flag"] = d10["r_sp"] <= d10["year"].map(thr10)
        sens["pct10_f"], sens["pct10_events"] = round(f_stat(d10)[0], 3), f_stat(d10)[1]
        # 다음 날 금 수익
        d1 = d.copy(); d1["r_gold"] = d1["r_gold"].shift(-1); d1 = d1.dropna(subset=["r_gold"])
        sens["nextday_f"] = round(f_stat(d1)[0], 3)
        # 하위 기간
        for nm, a, b in (("2000_2012", "2000-01-01", "2012-12-31"), ("2013_2026", "2013-01-01", "2026-12-31"),
                         ("2008_2009", "2008-01-01", "2009-12-31"), ("2020", "2020-01-01", "2020-12-31")):
            sub = d[(d["Date"] >= a) & (d["Date"] <= b)]
            sens[f"sub_{nm}_f"], sens[f"sub_{nm}_n1"] = round(f_stat(sub)[0], 3), f_stat(sub)[1]
        # 상승일(상위 5%) 금 수익 대 그 밖
        du = d.copy(); du["flag"] = du["r_sp"] >= du["cut"].apply(lambda c: -c)
        sens["upday_f_negcut"] = round(f_stat(du)[0], 3)
        print(json.dumps(sens, indent=1))
    return res


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
