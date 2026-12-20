"""e614 — Ea3 머신러닝·전환점: S&P 500의 21거래일 추세 반전 여부를 확장창 로지스틱으로
표본 밖에서 예측하면 AUC가 0.5보다 높은가.

자료: sp500_yahoo_1d_20261022 일별 종가(1927-12-30~2026-10-22).
특징(모두 t 시점까지 관측): r21 = 직전 21거래일 로그수익(%), vol21 = 직전 21거래일 일별
로그수익 표준편차(%), madist = ln(C_t/SMA200_t)*100(%), r252 = 직전 252거래일 로그수익(%).
라벨 z_t = 1 if [sign(R_{t-21,t}) != sign(R_{t,t+21})] else 0 (21거래일 추세 반전).
확장창 로지스틱(IRLS, 능선 1e-6)을 63거래일마다 오직 t+21 < 블록 시작인 행으로 재적합하고
다음 블록을 표본 밖 예측한다. f = OOS AUC - 0.5.

사용: /home/rakazo/venv/bin/python driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수·날짜만 출력하고 f 점값은 내지 않는다.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.resolve().parents[3]
SP_PATH = ROOT / "data/raw/sp500_yahoo_1d_20261022.csv"
TR_PATH = ROOT / "data/raw/sp500_tr_yahoo_1d.csv"

START = "1940-01-02"
HALF = "1983-01-03"
H = 21
REFIT = 63
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 614001
DELTA = None


def load():
    df = pd.read_csv(SP_PATH)
    df["Date"] = pd.to_datetime(df["Date"])
    df = df.dropna(subset=["Close"]).drop_duplicates("Date").sort_values("Date").reset_index(drop=True)
    dates = df["Date"].to_numpy().astype("datetime64[D]").astype("int64")
    C = df["Close"].to_numpy(float)
    n = len(C)
    lr = 100.0 * np.log(C / np.r_[np.nan, C[:-1]])
    s = pd.Series(C)
    sma200 = s.rolling(200, min_periods=200).mean().to_numpy()
    r21 = np.full(n, np.nan); r21[21:] = 100.0 * np.log(C[21:] / C[:-21])
    r252 = np.full(n, np.nan); r252[252:] = 100.0 * np.log(C[252:] / C[:-252])
    vol21 = pd.Series(lr).rolling(21, min_periods=21).std(ddof=1).to_numpy()
    madist = 100.0 * np.log(C / sma200)
    X = np.column_stack([r21, vol21, madist, r252])
    prev = np.full(n, np.nan); prev[21:] = np.log(C[21:] / C[:-21])
    nxt = np.full(n, np.nan); nxt[:-21] = np.log(C[21:] / C[:-21])
    z = np.where(prev * nxt < 0, 1.0, 0.0)
    ok = np.isfinite(X).all(axis=1) & np.isfinite(prev) & np.isfinite(nxt)
    idx = np.where(ok)[0]
    return dates, C, X[idx], z[idx], idx, n


def fit_logit(X, y, ridge=1e-6, iters=30):
    n, k = X.shape
    mu = X.mean(axis=0); sd = X.std(axis=0, ddof=1)
    sd = np.where(sd > 0, sd, 1.0)
    Xs = np.column_stack([np.ones(n), (X - mu) / sd])
    b = np.zeros(k + 1)
    b[0] = np.log(max(y.mean(), 1e-6) / max(1 - y.mean(), 1e-6))
    R = np.diag(np.r_[0.0, np.full(k, ridge)])
    for _ in range(iters):
        eta = np.clip(Xs @ b, -30, 30)
        p = 1.0 / (1.0 + np.exp(-eta))
        w = p * (1 - p) + 1e-12
        g = Xs.T @ (y - p) - R @ b
        Hm = Xs.T @ (Xs * w[:, None]) + R
        step = np.linalg.solve(Hm, g)
        b = b + step
        if np.max(np.abs(step)) < 1e-10:
            break
    return b, mu, sd


def predict_logit(b, mu, sd, X):
    Xs = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    return 1.0 / (1.0 + np.exp(-np.clip(Xs @ b, -30, 30)))


def walkforward(X, y, dates, idx, n, start=START, refit=REFIT):
    """Returns eval indices (within compact arrays), OOS probabilities."""
    m = len(y)
    first = int(np.datetime64(start, "D").astype("int64"))
    i0 = int(np.searchsorted(dates[idx], first, side="left"))
    p_oos = np.full(m, np.nan)
    folds = []
    b0 = i0
    while b0 < m:
        b1 = min(b0 + refit, m)
        s_orig = idx[b0]
        cut_orig = s_orig - (H + 1)
        t_end = int(np.searchsorted(idx, cut_orig, side="right"))
        if t_end >= 300:
            b, mu, sd = fit_logit(X[:t_end], y[:t_end])
            p_oos[b0:b1] = predict_logit(b, mu, sd, X[b0:b1])
            folds.append((int(idx[b0]), int(idx[b1 - 1]), int(t_end)))
        b0 = b1
    ev = np.isfinite(p_oos)
    ev[:i0] = False
    return ev, p_oos, folds


def auc(score, y):
    y = np.asarray(y, float)
    n1 = float(y.sum()); n0 = float(len(y) - n1)
    if n1 == 0 or n0 == 0:
        return np.nan
    order = np.argsort(score, kind="mergesort")
    ranks = np.empty(len(score), float)
    ranks[order] = np.arange(1, len(score) + 1)
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2.0) / (n1 * n0))


def f_stat(p, y):
    return auc(p, y) - 0.5


def boot(p, y, nb, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    n = len(y)
    out = np.empty(nb)
    nblk = int(np.ceil(n / block))
    for b in range(nb):
        st = rng.integers(0, n, nblk)
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out[b] = f_stat(p[ii], y[ii])
    return out


def bh(closes):
    tr = closes[-1] / closes[0]
    years = len(closes) / 252.0
    cagr = tr ** (1 / years) - 1
    peak = np.maximum.accumulate(closes)
    mdd = float((closes / peak - 1).min())
    return {"multiple": round(float(tr), 4), "cagr_pct": round(float(cagr * 100), 4),
            "mdd_pct": round(float(mdd * 100), 4)}


def bh_tr(start, end):
    df = pd.read_csv(TR_PATH)
    dcol = "date" if "date" in df.columns else "Date"
    d = pd.to_datetime(df[dcol]).to_numpy().astype("datetime64[D]").astype("int64")
    c = df["adjclose"].to_numpy(float)
    m = (d >= np.datetime64(start, "D").astype("int64")) & (d <= np.datetime64(end, "D").astype("int64"))
    out = bh(c[m]); out["window"] = [start, end]
    return out


def main(mode="main"):
    dates, C, X, y, idx, nfull = load()
    ev, p_oos, folds = walkforward(X, y, dates, idx, nfull)
    pe, ye, de = p_oos[ev], y[ev], dates[idx[ev]]
    n = len(ye)
    d0 = str(de[0].astype("datetime64[D]")); d1 = str(de[-1].astype("datetime64[D]"))
    if mode == "power":
        v = boot(pe, ye, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        out = {"experiment": "e614_ea3_turning_point", "rows": n, "dates": [d0, d1],
               "folds": len(folds), "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
               "feasible_against_suggested_delta": None}
        print(json.dumps(out, indent=1))
        (D / "power_out.txt").write_text(json.dumps(out, indent=1))
        return
    if mode == "sens":
        f = f_stat(pe, ye)
        out = {}
        for blk, sd in ((21, SEED_B + 1), (126, SEED_B + 2), (252, SEED_B + 3), (63, SEED_B + 4)):
            v = boot(pe, ye, 1000, sd, block=blk)
            out[f"block{blk}"] = {"se": round(float(np.nanstd(v, ddof=1)), 4),
                                  "p": round(float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1)), 4)}
        dts = pd.to_datetime(de, unit="D")
        for lo_y, hi_y in ((1940, 1979), (1980, 1999), (2000, 2026)):
            m = (dts.year.to_numpy() >= lo_y) & (dts.year.to_numpy() <= hi_y)
            out[f"yrs_{lo_y}_{hi_y}"] = {"f_auc_minus_half": round(f_stat(pe[m], ye[m]), 4),
                                          "auc": round(auc(pe[m], ye[m]), 4), "n": int(m.sum()),
                                          "base_rate": round(float(ye[m].mean()), 4)}
        lo, hi = np.percentile(pe, 20), np.percentile(pe, 80)
        out["top20_vs_bottom20_flip_rate"] = {
            "top_auc_quintile_flip_rate": round(float(ye[pe >= hi].mean()), 4),
            "bottom_auc_quintile_flip_rate": round(float(ye[pe <= lo].mean()), 4),
            "n_top": int((pe >= hi).sum()), "n_bottom": int((pe <= lo).sum()),
            "mean_prob_top": round(float(pe[pe >= hi].mean()), 4),
            "mean_prob_bottom": round(float(pe[pe <= lo].mean()), 4)}
        # variant: 3 features only (drop r252)
        ev2, p2, _ = walkforward(X[:, :3], y, dates, idx, nfull)
        out["variant_3feat"] = {"f_auc_minus_half": round(f_stat(p2[ev2], y[ev2]), 4),
                                 "rows": int(ev2.sum())}
        out["base_rate_flip"] = round(float(ye.mean()), 4)
        out["pred_pos_share"] = round(float((pe >= 0.5).mean()), 4)
        # B&H on evaluation window and nearby full available
        first = int(np.datetime64(d0, "D").astype("int64"))
        last = int(np.datetime64("2026-10-22", "D").astype("int64"))
        outc = bh(C[(dates >= first) & (dates <= last)]); outc["window"] = [d0, "2026-10-22"]
        out["bh_price"] = outc
        out["bh_total_return"] = bh_tr("1988-01-04", "2026-10-22")
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "sens_out.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if mode == "selftest":
        toy_p = np.array([0.9, 0.8, 0.2, 0.1]); toy_y = np.array([1, 1, 0, 0])
        b, mu, sd = fit_logit(X[:500], y[:500])
        grad_ok = bool(np.max(np.abs((np.column_stack([np.ones(500), (X[:500] - mu) / sd]).T @ (y[:500] - predict_logit(b, mu, sd, X[:500])))[1:])) < 1e-6)
        out = {"toy_auc_perfect": auc(toy_p, toy_y), "toy_auc_reversed": auc(-toy_p, toy_y),
               "direct_f": round(f_stat(pe, ye), 4),
               "auc_minus_half_match": bool(abs(f_stat(pe, ye) - (auc(pe, ye) - 0.5)) < 1e-12),
               "rows": n, "first": d0, "last": d1, "folds": len(folds),
               "base_rate_flip": round(float(ye.mean()), 4),
               "p_min": round(float(pe.min()), 4), "p_max": round(float(pe.max()), 4),
               "finite": bool(np.isfinite(pe).all() and np.isfinite(ye).all()),
               "logit_grad_small_on_500": grad_ok,
               "seed_check": int(boot(pe[:500], ye[:500], 3, SEED_B)[0] * 1e9) % 100000,
               "selfcheck_repeat_same": bool(abs(boot(pe, ye, 2, SEED_B)[0] - boot(pe, ye, 2, SEED_B)[0]) < 1e-12)}
        print(json.dumps(out, indent=1))
        (D / "selftest_out.txt").write_text(json.dumps(out, indent=1))
        return
    # main
    global DELTA
    if DELTA is None:
        DELTA = float(json.loads((D / "delta.json").read_text())["delta"])
    f = f_stat(pe, ye)
    v = boot(pe, ye, B, SEED_B)
    se = float(np.nanstd(v, ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    h = de < np.datetime64(HALF, "D").astype("int64")
    h1 = f_stat(pe[h], ye[h]); h2 = f_stat(pe[~h], ye[~h])
    lo, hi = np.percentile(pe, 20), np.percentile(pe, 80)
    first = int(np.datetime64(d0, "D").astype("int64"))
    last = int(np.datetime64("2026-10-22", "D").astype("int64"))
    outc = bh(C[(dates >= first) & (dates <= last)]); outc["window"] = [d0, "2026-10-22"]
    res = {"experiment": "e614_ea3_turning_point", "rows": n, "f": round(f, 4),
           "auc": round(auc(pe, ye), 4), "se": round(se, 4), "mde": round(K_MDE * se, 4),
           "delta": DELTA, "p": p,
           "ci": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)],
           "half1_f": round(h1, 4), "half2_f": round(h2, 4),
           "half1_auc": round(auc(pe[h], ye[h]), 4), "half2_auc": round(auc(pe[~h], ye[~h]), 4),
           "dates": [d0, d1], "folds": len(folds),
           "base_rate_flip": round(float(ye.mean()), 4),
           "top20_flip_rate": round(float(ye[pe >= hi].mean()), 4),
           "bottom20_flip_rate": round(float(ye[pe <= lo].mean()), 4),
           "mean_prob_top20": round(float(pe[pe >= hi].mean()), 4),
           "mean_prob_bottom20": round(float(pe[pe <= lo].mean()), 4),
           "bh_price": outc, "bh_total_return": bh_tr("1988-01-04", "2026-10-22")}
    print(json.dumps(res, indent=1, ensure_ascii=False))
    (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
