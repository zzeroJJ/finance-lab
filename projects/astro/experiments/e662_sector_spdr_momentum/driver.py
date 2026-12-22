"""e662 — 새 자료 sector SPDR: 미국 섹터 9종의 12-1개월 모멘텀이 다음 달 섹터 횡단면 수익을 예측하는가.

자료: sector_spdr_1d_20261113 9종(XLB XLE XLF XLI XLK XLP XLU XLV XLY, 1998-12-22~2026-11-12, adjclose).
매 21거래일 형성 t에서 x_i = ln(adj_{t-21}/adj_{t-252}) (12-1 모멘텀, 231거래일).
9종 중 x 상위 3개 등가중 − 하위 3개 등가중, 보유 [t+1, t+21] 21거래일의 일별 로그수익 스프레드.
f = 10000·mean(일별 스프레드) bp/일. 양수 = 섹터 모멘텀.
BLOCK=63, B=2000, seed=662001.

사용: /home/rakazo/venv/bin/python driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수만 출력하고 f 점값은 내지 않는다.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
BUNDLE = ROOT / "data/raw/sector_spdr_1d_20261113"
TR = ROOT / "data/raw/sp500_tr_yahoo_1d.csv"

SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
DELTA = 3.00
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 662001
HALF = "2012-01-01"
STEP = 21
FORM = 231


def load():
    frames = {}
    for s in SECTORS:
        d = pd.read_csv(BUNDLE / f"{s}.csv", parse_dates=["date"])[["date", "adjclose"]]
        d = d.dropna().drop_duplicates("date").sort_values("date").set_index("date")["adjclose"]
        frames[s] = d
    px = pd.DataFrame(frames).dropna()
    logr = np.diff(np.log(px.to_numpy(float)), axis=0, prepend=np.nan)
    return px.index, px.to_numpy(float), logr


def build(px):
    N, K = px.shape
    logp = np.log(px)
    logr = np.diff(logp, axis=0, prepend=np.nan)  # logr[0]=nan
    spread_days = []
    dates_idx = []
    periods = []
    t = 252
    while t + STEP < N:
        sig = logp[t - 21] - logp[t - 252]
        order = np.argsort(sig, kind="stable")
        top = order[-3:]
        bot = order[:3]
        for d in range(t + 1, t + 1 + STEP):
            s = float(logr[d, top].mean() - logr[d, bot].mean())
            spread_days.append(s)
            dates_idx.append(d)
        periods.append({"t": t, "top": [SECTORS[i] for i in top], "bot": [SECTORS[i] for i in bot]})
        t += STEP
    return np.array(dates_idx, dtype=int), np.array(spread_days, dtype=float), periods


def f_stat(s):
    return 1e4 * float(np.mean(s))


def boot(s, n, nb, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    out = np.empty(nb)
    for b in range(nb):
        st = rng.integers(0, n, int(np.ceil(n / block)))
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out[b] = 1e4 * float(np.mean(s[ii]))
    return out


def bh_tr(start, end):
    tr = pd.read_csv(TR, parse_dates=["date"])[["date", "adjclose"]].dropna()
    tr = tr.sort_values("date").drop_duplicates("date")
    tr = tr[(tr["date"] >= start) & (tr["date"] <= end)]
    c = tr["adjclose"].to_numpy(float)
    m = c[-1] / c[0]
    yrs = len(c) / 252.0
    mdd = float((c / np.maximum.accumulate(c) - 1).min())
    return {"multiple": round(float(m), 4), "cagr_pct": round(float((m ** (1 / yrs) - 1) * 100), 4),
            "mdd_pct": round(float(mdd * 100), 4),
            "window": [str(tr["date"].iloc[0].date()), str(tr["date"].iloc[-1].date())]}


def main(mode="main"):
    dts, px, _ = load()
    didx, s, periods = build(px)
    n = len(s)
    if mode == "power":
        v = boot(s, n, 400, SEED_B)
        se = float(np.std(v, ddof=1))
        out = {"experiment": "e662_sector_spdr_momentum", "rows": n, "periods": len(periods),
               "dates": [str(dts[didx[0]].date()), str(dts[didx[-1]].date())],
               "se_400": round(se, 4), "mde": round(K_MDE * se, 4), "delta": DELTA,
               "feasible": bool(K_MDE * se <= DELTA)}
        print(json.dumps(out, indent=1))
        (D / "power_out.txt").write_text(json.dumps(out, indent=1))
        return

    f = f_stat(s)

    if mode == "selftest":
        rt = s + 0.01  # +1bp/day
        out = {"direct_f": round(f, 4), "toy_shift": round(f_stat(rt) - f, 4),
               "rows": n, "periods": len(periods),
               "first": str(dts[didx[0]].date()), "last": str(dts[didx[-1]].date()),
               "first_period_t": str(dts[periods[0]["t"]].date()),
               "last_period_t": str(dts[periods[-1]["t"]].date()),
               "nonoverlap_ok": bool(all(periods[k]["t"] + STEP == periods[k + 1]["t"] for k in range(len(periods) - 1))),
               "sectors": SECTORS}
        print(json.dumps(out, indent=1))
        (D / "selftest_out.txt").write_text(json.dumps(out, indent=1))
        return

    if mode == "sens":
        out = {}
        for blk, sd in ((21, SEED_B + 1), (126, SEED_B + 2), (252, SEED_B + 3), (63, SEED_B + 4)):
            v = boot(s, n, 1000, sd, block=blk)
            out[f"block{blk}"] = {"se": round(float(np.std(v, ddof=1)), 4),
                                  "p": round(float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1)), 4)}
        dd = dts[didx]
        yr = dd.year.to_numpy()
        for a, b in ((2000, 2011), (2012, 2019), (2020, 2026)):
            mm = (yr >= a) & (yr <= b)
            out[f"{a}_{b}"] = {"f": round(1e4 * float(np.mean(s[mm])), 4), "n": int(mm.sum())}
        v = boot(s, n, 1000, SEED_B + 5, block=21)
        out["median_bp"] = round(1e4 * float(np.median(s)), 4)
        out["bh_tr"] = bh_tr(dts[0], dts[-1])
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return

    v = boot(s, n, B, SEED_B)
    se = float(np.std(v, ddof=1))
    mde = K_MDE * se
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    qlo, qhi = np.percentile(v - f, [2.5, 97.5])
    dd = pd.DatetimeIndex(dts[didx])
    m1 = (dd < pd.Timestamp(HALF)).to_numpy()
    m2 = ~m1
    f1 = 1e4 * float(np.mean(s[m1]))
    f2 = 1e4 * float(np.mean(s[m2]))
    if mde > DELTA:
        verdict = "검정력 폐기 — 판정 없음(MDE > δ*)"
    elif f >= DELTA and p < .05 and f1 > 0 and f2 > 0:
        verdict = "규칙 1 — 섹터 모멘텀 있음(가설 방향)"
    elif abs(f) < DELTA and mde <= DELTA:
        verdict = "규칙 2 — 차이 없음"
    elif f <= -DELTA and p < .05 and f1 < 0 and f2 < 0:
        verdict = "규칙 3 — 반대 방향(반전)"
    else:
        verdict = "규칙 4 — 그 밖"
    out = {"experiment": "e662_sector_spdr_momentum",
           "window": [str(dd[0].date()), str(dd[-1].date())],
           "rows": n, "periods": len(periods),
           "f": round(f, 4), "se": round(se, 4), "mde": round(mde, 4),
           "delta": DELTA, "p_boot": round(p, 4),
           "ci95": [round(f + qlo, 4), round(f + qhi, 4)],
           "half": {"split": HALF, "f1": round(f1, 4), "f2": round(f2, 4),
                    "n1": int(m1.sum()), "n2": int(m2.sum())},
           "verdict": verdict, "feasible": bool(mde <= DELTA)}
    print(json.dumps(out, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
