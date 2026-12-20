"""e586 — Db2 리밸런싱·분산 > 분산: SPY 80% + 해외국가 ETF 19종 균등 20% 월 리밸런싱 북이
100% SPY보다 연율 샤프가 높은가.

f = Sharpe(80/20) − Sharpe(100% SPY), 연율화 = sqrt(252)·mean/std (일별 단순수익).
자료: spy_yahoo_1d.csv와 country_etf_20261210/ 19종 adjclose(배당 조정).
공통 거래일 2000-07-14~2026-10-22, 월초 첫 거래일 목표 비중 복귀, 거래 비용 2bp·회전 1단위.
BLOCK=63 메인, 21·126 강건성.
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
SPY = ROOT / "data/raw/spy_yahoo_1d.csv"
ETF_DIR = ROOT / "data/raw/country_etf_20261210"

START, END = "2000-07-14", "2026-10-22"
DELTA = 0.15
W_INTL = 0.20
COST_BP = 2.0
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 586001


def load_prices():
    spy = pd.read_csv(SPY, parse_dates=["date"])[["date", "adjclose"]].dropna()
    spy = spy.sort_values("date").drop_duplicates("date").rename(columns={"adjclose": "SPY"})
    fs = sorted(p for p in ETF_DIR.glob("*.csv") if p.name != "hashes.csv")
    df = spy.set_index("date")
    etfs = []
    for p in fs:
        t = pd.read_csv(p, parse_dates=["date"])[["date", "adjclose"]].dropna()
        t = t.sort_values("date").drop_duplicates("date").set_index("date").rename(
            columns={"adjclose": p.stem})
        df = df.join(t, how="inner")
        etfs.append(p.stem)
    df = df.loc[(df.index >= START) & (df.index <= END)]
    return df, etfs


def build(df, etfs, w_intl=W_INTL, cost_bp=COST_BP):
    px = df.to_numpy(dtype=float)
    dates = df.index
    rets = px[1:] / px[:-1] - 1.0
    n = len(rets)
    dlist = dates[1:]
    k = 1 + len(etfs)
    target = np.full(k, w_intl / len(etfs))
    target[0] = 1.0 - w_intl
    w = target.copy()
    port = np.zeros(n)
    spy = rets[:, 0].copy()
    turnover = 0.0
    months = dlist.year * 12 + dlist.month
    prev_m = None
    for i in range(n):
        m = months[i]
        c = 0.0
        if prev_m is None:
            # 첫 거래일: 초기 매수 비용은 0
            pass
        elif m != prev_m:
            to = float(np.abs(target - w).sum())
            turnover += to
            c = cost_bp / 1e4 * to
            w = target.copy()
        r = rets[i]
        pr = float(np.dot(w, r)) - c
        port[i] = pr
        denom = 1.0 + pr
        if denom != 0:
            w = w * (1.0 + r) / denom
        prev_m = m
    return dlist, port, spy, turnover


def sharpe(x):
    s = np.std(x, ddof=1)
    return float(np.sqrt(252.0) * np.mean(x) / s) if s > 0 else 0.0


def f_stat(port, spy):
    return sharpe(port) - sharpe(spy)


def boot(port, spy, B, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    n = len(port)
    out = np.empty(B)
    for j in range(B):
        st = rng.integers(0, n, int(np.ceil(n / block)))
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out[j] = sharpe(port[ii]) - sharpe(spy[ii])
    return out


def main(mode="main"):
    df, etfs = load_prices()
    dlist, port, spy, turnover = build(df, etfs)
    n = len(port)
    if mode == "power":
        v = boot(port, spy, 400, SEED_B)
        se = float(np.std(v, ddof=1))
        print(json.dumps({"experiment": "e586_db2_intl_diversification", "rows": n,
                          "n_etfs": len(etfs),
                          "dates": [str(dlist[0].date()), str(dlist[-1].date())],
                          "half_candidate": str(dlist[n // 2].date()),
                          "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
                          "delta": DELTA, "feasible": bool(K_MDE * se <= DELTA)}, indent=1))
        return
    if mode == "selftest":
        # (a) 장난감: 두 계열의 샤프 차이가 0
        rng = np.random.default_rng(1)
        a = rng.normal(0, 0.01, 1000); b = rng.normal(0, 0.01, 1000)
        # (b) 자료 확인
        print(json.dumps({"toy_diff": round(f_stat(a, b), 6),
                          "rows": n, "first": str(dlist[0].date()), "last": str(dlist[-1].date()),
                          "n_etfs": len(etfs), "etfs": etfs,
                          "turnover_total": round(turnover, 3)}, indent=1))
        # (c) 직접 재계산
        direct = float(np.sqrt(252)*np.mean(port)/np.std(port, ddof=1) - np.sqrt(252)*np.mean(spy)/np.std(spy, ddof=1))
        print(json.dumps({"direct_f": round(direct, 6)}))
        return

    f = f_stat(port, spy)
    v = boot(port, spy, B, SEED_B)
    se = float(np.std(v, ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    h = n // 2
    h1 = f_stat(port[:h], spy[:h]); h2 = f_stat(port[h:], spy[h:])
    # 샤프·연율 수익률·변동성·MDD
    def stats(x):
        cum = np.cumprod(1 + x)
        yrs = len(x) / 252.0
        cagr = cum[-1] ** (1 / yrs) - 1
        peak = np.maximum.accumulate(cum)
        mdd = float(np.min(cum / peak - 1))
        return {"sharpe": round(sharpe(x), 4), "cagr_pct": round(100 * cagr, 4),
                "mdd_pct": round(100 * mdd, 4)}
    res = {"experiment": "e586_db2_intl_diversification", "rows": n, "n_etfs": len(etfs),
           "dates": [str(dlist[0].date()), str(dlist[-1].date())],
           "f": round(f, 4), "se": round(se, 4), "mde": round(K_MDE * se, 4), "delta": DELTA,
           "p": p, "ci": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)],
           "half1": round(h1, 4), "half2": round(h2, 4),
           "port": stats(port), "spy": stats(spy), "turnover_total": round(turnover, 3)}
    res["verdict"] = ("규칙 1 — 분산 북 샤프 높다" if f >= DELTA and p < .05 and h1 > 0 and h2 > 0
                      else "규칙 2 — 차이 없음" if abs(f) < DELTA and K_MDE * se <= DELTA
                      else "규칙 3 — 반대" if f <= -DELTA and p < .05 and h1 < 0 and h2 < 0
                      else "규칙 4 — 그 밖")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


def sens():
    df, etfs = load_prices()
    dlist, port, spy, turnover = build(df, etfs)
    out = {}
    out["block21_p"] = None
    for blk in (21, 126):
        v = boot(port, spy, 500, SEED_B + 1, block=blk)
        f = f_stat(port, spy)
        out[f"block{blk}"] = {"se": round(float(v.std(ddof=1)), 4),
                              "p": float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))}
    # 비용 0·5bp
    for bp in (0.0, 5.0):
        _, p2, s2, _ = build(df, etfs, cost_bp=bp)
        out[f"cost_{bp}bp_f"] = round(f_stat(p2, s2), 4)
    out["cost2bp_turnover_total"] = round(float(turnover), 3)
    # 비중 70/30, 90/10
    for wi in (0.10, 0.30):
        _, p2, s2, _ = build(df, etfs, w_intl=wi, cost_bp=0)
        out[f"w_intl_{wi}"] = round(f_stat(p2, s2), 4)
    # 하위 기간
    h = len(port) // 2
    out["half1_f"] = round(f_stat(port[:h], spy[:h]), 4)
    out["half2_f"] = round(f_stat(port[h:], spy[h:]), 4)
    yrs_idx = dlist.year
    for name, mask in (("2000_2012", yrs_idx <= 2012), ("2013_2026", yrs_idx >= 2013)):
        mm = np.asarray(mask)
        out[name] = round(f_stat(port[mm], spy[mm]), 4)
    # 상관계수와 변동성
    out["sd_port"] = round(float(np.std(port, ddof=1)), 5)
    out["sd_spy"] = round(float(np.std(spy, ddof=1)), 5)
    out["sharpe_port"] = round(sharpe(port), 4)
    out["sharpe_spy"] = round(sharpe(spy), 4)
    # 같은 창 SPY 사고보유
    out["spy_bh"] = {"total_mult": round(float(np.prod(1 + spy)), 4),
                     "cagr_pct": round(100 * (np.prod(1 + spy) ** (252 / len(spy)) - 1), 4),
                     "mdd_pct": round(100 * float(np.min(np.cumprod(1 + spy) / np.maximum.accumulate(np.cumprod(1 + spy)) - 1)), 4)}
    print(json.dumps(out, indent=1, ensure_ascii=False))
    (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "sens":
        sens()
    else:
        main(mode)
