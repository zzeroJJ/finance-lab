"""e481 독립 재계산 — driver.py 를 import 하지 않고 날짜 사전·일별 루프로 f 를 다시 낸다."""
import csv, json, importlib.util
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "projects/astro/experiments"
s = importlib.util.spec_from_file_location("e458", D / "e458_phpre_book_marginal/driver.py")
E = importlib.util.module_from_spec(s)
s.loader.exec_module(E)

START, END, COST = "1991-01-02", "2026-10-22", 0.02  # 0.02% = 2bp
dates, r, m, rfb, sha_sp, miss = E.build()
U = np.zeros(len(dates), bool)
for k in ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]:
    U |= m[k]

dstr = [d.astype("datetime64[D]").item().isoformat() for d in dates]
keep = [i for i, d in enumerate(dstr) if START <= d <= END]
vix = {row["date"]: float(row["close"]) for row in csv.DictReader(open(ROOT / "data/raw/vix_yahoo_1d.csv"))}

# 연도 문턱: y년 이전 S&P 거래일의 마스크 비중 q, y년 이전 VIX 종가의 (1-q) 분위
yrs_sp = np.array([int(d[:4]) for d in dstr])
vkeys = sorted(vix)
yrs_v = np.array([int(k[:4]) for k in vkeys])
tau = {}
for y in range(1991, int(yrs_sp[keep].max()) + 1):
    q = U[yrs_sp < y].mean()
    vv = np.array([vix[k] for k in vkeys if int(k[:4]) < y])
    tau[y] = float(np.percentile(vv, 100 * (1 - q)))


def run(is_mask):
    tot, prev_w = 0.0, 0.0
    for j, i in enumerate(keep):
        if is_mask == "mask":
            w = 1.0 if U[i] else 0.60
        else:
            pv = vix[dstr[i - 1]]          # 직전 S&P 거래일 VIX 종가
            w = 1.0 if pv >= tau[int(dstr[i][:4])] else 0.60
        daily = w * r[i] + (1 - w) * rfb[i] - (COST * 100 * abs(w - prev_w))
        tot += daily / 10000.0
        prev_w = w
    n_yrs = (np.datetime64(dstr[keep[-1]]) - np.datetime64(dstr[keep[0]])).astype(int) / 365.25
    return np.exp(tot / n_yrs) - 1.0


a, v = run("mask"), run("vix")
res = json.load(open(D / "e481_mask_vs_vix/result.json"))
print(json.dumps(dict(cagr_A=a * 100, cagr_V=v * 100, f=(a - v) * 100,
                      f_result=res["f"], diff=abs((a - v) * 100 - res["f"]),
                      cagr_A_result=res["cagr_A"], diff_A=abs(a * 100 - res["cagr_A"])), indent=1))
