"""e598 — Da2 위험 기반: S&P500과 미국 10년 국채의 역변동성(위험균형) 배분이 60/40 월 리밸런싱보다 연율 샤프가 높은가.

위험균형 북: 매월 말 지난 63거래일 일별 로그수익 SD(σ_s, σ_b)로 w_s = σ_b/(σ_s+σ_b), w_b = 1−w_s.
60/40 북: 매월 말 0.60/0.40으로 되돌림.
두 북 모두 비용 2.0bp × 총 거래 단위(|Δw_s|+|Δw_b|, 편도, e473 규약).
f = Sharpe(위험균형) − Sharpe(60/40), 연율 샤프 차이. Sharpe(g)=sqrt(252)·mean(g)/std(g) (e582 규약).
주식 = S&P500 총수익(adjclose) 일별 로그수익 bp. 국채 = 합성 10년물 일별 총수익 bp(DGS10, 듀레이션 8.0, e475·e594 규약).

사용: python driver.py [power|sens|selftest|main]
power 모드는 SE·MDE·일수만 출력하고 f 점값은 내지 않는다.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

D = Path(__file__).parent
ROOT = D.resolve().parents[3]
TR_PATH = ROOT / "data/raw/sp500_tr_yahoo_1d.csv"
DGS_PATH = ROOT / "data/raw/DGS10.csv"

START_EVAL_CUTOFF = "1988-01-04"
END = "2026-10-22"
SPLIT = "2007-01-01"
DUR = 8.0
TRAIL = 63
COST = 2.0
DELTA = None  # power 후 잠근다
K_MDE, BLOCK, B, B_POWER = 2.8, 21, 2000, 400
SEED_B = 598001
SEED_S = 598002


def read_dates_close(path, dcol, ccol):
    d, c = [], []
    with open(path) as f:
        for r in csv.DictReader(f):
            try:
                v = float(r[ccol])
            except (KeyError, TypeError, ValueError):
                continue
            d.append(r[dcol]); c.append(v)
    return np.array(d, dtype="datetime64[D]").astype("int64"), np.array(c, float)


def read_series(path, col):
    d, v = [], []
    with open(path) as f:
        for r in csv.DictReader(f):
            s = r.get(col)
            if s in ("", ".", None):
                continue
            d.append(r["observation_date"]); v.append(float(s))
    return np.array(d, dtype="datetime64[D]").astype("int64"), np.array(v, float)


def asof(dates, sd, sv):
    idx = np.searchsorted(sd, dates, side="right") - 1
    idx = np.clip(idx, 0, len(sd) - 1)
    return sv[idx], (dates - sd[idx]).astype(float)


def load():
    cal, cl = read_dates_close(TR_PATH, "date", "adjclose")
    lo = np.datetime64(START_EVAL_CUTOFF, "D").astype("int64")
    hi = np.datetime64(END, "D").astype("int64")
    m = (cal >= lo) & (cal <= hi)
    cal, cl = cal[m], cl[m]
    y10, _ = asof(cal, *read_series(DGS_PATH, "DGS10"))
    ret_s = np.full(len(cal), np.nan)
    ret_s[1:] = 1e4 * np.log(cl[1:] / cl[:-1])
    yp = np.r_[y10[0], y10[:-1]]
    rb = 100.0 * (yp / 252.0 - DUR * (y10 - yp))
    rb[0] = np.nan
    return cal, cl, y10, ret_s, rb


def month_flags(dates):
    x = dates.astype("datetime64[D]")
    mo = x.astype("datetime64[M]")
    n = len(x)
    f = np.zeros(n, bool)
    f[:-1] = mo[1:] != mo[:-1]
    f[-1] = True
    return f


def sharpe_bp(g):
    g = np.asarray(g, float)
    return float(np.sqrt(252.0) * g.mean() / g.std(ddof=1))


def run_portfolios(dates, ret_s, rb, cost=COST, trail=TRAIL, mode="rp"):
    """두 북의 일별 수익을 같은 시작일부터 낸다. mode: 'rp' 또는 '6040'."""
    mf = month_flags(dates)
    n = len(dates)
    valid = np.isfinite(ret_s) & np.isfinite(rb)
    # 첫 리밸런싱 가능 월말: 최근 trail일이 모두 valid
    first_t = None
    for t in range(n - 1):
        if not mf[t] or t + 1 < trail:
            continue
        if valid[t + 1 - trail:t + 1].all():
            first_t = t
            break
    assert first_t is not None
    start = first_t + 1

    def target_at(t):
        if mode == "6040":
            return 0.60
        ws = float(np.std(ret_s[t + 1 - trail:t + 1], ddof=1))
        wb = float(np.std(rb[t + 1 - trail:t + 1], ddof=1))
        return wb / (ws + wb)

    # 초기 설정: first_t 종가에 목표 가중으로 진입(비용은 평가 밖), 다음 날부터 평가
    w_s = target_at(first_t)
    g = np.empty(n - start)
    w_hist = np.empty(n - start)
    turnover_total = 0.0
    nrebal = 0
    for k, t in enumerate(range(start, n)):
        r_s = ret_s[t]
        r_b = rb[t]
        w_hist[k] = w_s
        val = w_s * r_s + (1.0 - w_s) * r_b
        # 일중 가격 변화 후 가중치 드리프트
        a = 1.0 + r_s / 1e4
        b = 1.0 + r_b / 1e4
        w_drift = w_s * a / (w_s * a + (1.0 - w_s) * b)
        if mf[t] and (t + 1) < n:
            tgt = target_at(t)
            turn = abs(tgt - w_drift) + abs((1.0 - tgt) - (1.0 - w_drift))
            val -= cost * turn
            turnover_total += turn
            nrebal += 1
            w_s = tgt
        else:
            w_s = w_drift
        g[k] = val
    return g, w_hist, start, turnover_total, nrebal


def boot_f(gB, gT, block=BLOCK, Bn=B, seed=SEED_B):
    rng = np.random.default_rng(seed)
    n = len(gT)
    nb = int(np.ceil(n / block))
    f = sharpe_bp(gT) - sharpe_bp(gB)
    fb = np.empty(Bn)
    for b in range(Bn):
        st = rng.integers(0, n, nb)
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        fb[b] = sharpe_bp(gT[ii]) - sharpe_bp(gB[ii])
    p = 2.0 * min(float(np.mean(fb <= 0.0)), float(np.mean(fb >= 0.0)))
    return min(p, 1.0), float(fb.std(ddof=1)), fb, float(f)


def perf(g, dates):
    yrs = float((dates[-1] - dates[0]) / 365.25)
    cum = float(np.sum(g) / 1e4)
    cagr = (np.exp(cum) ** (1.0 / yrs) - 1.0) * 100.0 if yrs > 0 else np.nan
    eq = np.exp(np.cumsum(g) / 1e4)
    peak = np.maximum.accumulate(eq)
    mdd = float((eq / peak - 1.0).min() * 100.0)
    vol = float(np.std(g, ddof=1) * np.sqrt(252.0) / 100.0)
    return {"cagr_pct": round(float(cagr), 4), "mdd_pct": round(mdd, 4),
            "vol_pct": round(vol, 4), "sharpe": round(sharpe_bp(g), 4)}


def main(mode="main"):
    dates, cl, y10, ret_s, rb = load()
    gRP, wRP, start, turnRP, nrebRP = run_portfolios(dates, ret_s, rb, mode="rp")
    gB, wB, startB, turnB, nrebB = run_portfolios(dates, ret_s, rb, mode="6040")
    assert start == startB
    dt = dates[start:]
    n = len(dt)
    yrs = float((dt[-1] - dt[0]) / 365.25)

    if mode == "power":
        _, se, _, _ = boot_f(gB, gRP, Bn=B_POWER, seed=SEED_B)
        out = {"experiment": "e598_da2_risk_based", "stat": "sharpe_diff",
               "eval_rows": n, "years": round(yrs, 4),
               "dates": [str(dt[0].astype('datetime64[D]')), str(dt[-1].astype('datetime64[D]'))],
               "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
               "feasible_against_suggested_delta": None}
        print(json.dumps(out, indent=1))
        (D / "power_out.txt").write_text(json.dumps(out, indent=1))
        return

    if mode == "sens":
        out = {}
        for name, kw in (("cost0", {"cost": 0.0}), ("cost5", {"cost": 5.0}),
                         ("trail21", {"trail": 21}), ("trail252", {"trail": 252})):
            gr, _, _, _, _ = run_portfolios(dates, ret_s, rb, mode="rp", **kw)
            gb, _, _, _, _ = run_portfolios(dates, ret_s, rb, mode="6040", **kw)
            out[name] = {"f": round(sharpe_bp(gr) - sharpe_bp(gb), 4),
                         "sharpe_rp": round(sharpe_bp(gr), 4), "sharpe_6040": round(sharpe_bp(gb), 4)}
        # 등가중 참고
        for blk, sd in ((63, SEED_B + 1), (126, SEED_B + 2), (252, SEED_B + 3)):
            _, se, fb, f = boot_f(gB, gRP, block=blk, Bn=1000, seed=sd)
            out[f"block{blk}"] = {"se": round(se, 4),
                                  "p": round(float((np.sum(np.abs(fb - f) >= abs(f)) + 1) / (len(fb) + 1)), 4)}
        cut = int(np.datetime64(SPLIT, "D").astype("int64"))
        for nm, mask in (("h1", dt < cut), ("h2", dt >= cut)):
            ii = np.where(mask)[0]
            out[nm] = {"f": round(sharpe_bp(gRP[ii]) - sharpe_bp(gB[ii]), 4),
                       "sharpe_rp": round(sharpe_bp(gRP[ii]), 4),
                       "sharpe_6040": round(sharpe_bp(gB[ii]), 4)}
        yrs_all = np.datetime_as_string(dt.astype("datetime64[D]"), unit="Y")
        for lo_y, hi_y in ((1988, 2006), (2007, 2026)):
            m = (yrs_all >= str(lo_y)) & (yrs_all <= str(hi_y))
            out[f"{lo_y}_{hi_y}"] = {"f": round(sharpe_bp(gRP[m]) - sharpe_bp(gB[m]), 4)}
        out["perf_rp"] = perf(gRP, dt)
        out["perf_6040"] = perf(gB, dt)
        out["avg_w_s_rp"] = round(float(wRP.mean()), 4)
        out["turnover_rp_y"] = round(float(turnRP / yrs), 4)
        out["turnover_6040_y"] = round(float(turnB / yrs), 4)
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return

    if mode == "selftest":
        f_manual = sharpe_bp(gRP) - sharpe_bp(gB)
        # 상수 가중치 장난감: 두 북에 같은 상수 가중이면 차 0
        toy_rp = 0.50 * ret_s[start:] + 0.50 * rb[start:]
        toy_b = 0.50 * ret_s[start:] + 0.50 * rb[start:]
        # 기울기 장난감: RP 북에 +1bp/일 더하면 샤프 차가 양으로
        toy_shift = sharpe_bp(gRP + 1.0) - sharpe_bp(gB)
        out = {"f_manual": round(f_manual, 4), "match": bool(abs(f_manual - (sharpe_bp(gRP) - sharpe_bp(gB))) < 1e-12),
               "toy_equal": round(sharpe_bp(toy_rp) - sharpe_bp(toy_b), 6),
               "toy_plus1bp_delta": round(toy_shift - f_manual, 4),
               "rows_eval": n, "first": str(dt[0].astype('datetime64[D]')), "last": str(dt[-1].astype('datetime64[D]')),
               "first_rebal": str(dates[start - 1].astype('datetime64[D]')),
               "w_s_rp_min": round(float(wRP.min()), 4), "w_s_rp_max": round(float(wRP.max()), 4),
               "w_s_6040_min": round(float(wB.min()), 4), "w_s_6040_max": round(float(wB.max()), 4),
               "mean_ret_s_bp": round(float(np.nanmean(ret_s[start:])), 4),
               "mean_rb_bp": round(float(np.nanmean(rb[start:])), 4)}
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "selftest_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return

    global DELTA
    if DELTA is None:
        DELTA = float(json.loads((D / "delta.json").read_text())["delta"])
    p, se, fb, f = boot_f(gB, gRP, Bn=B, seed=SEED_B)
    cut = int(np.datetime64(SPLIT, "D").astype("int64"))
    h1 = sharpe_bp(gRP[dt < cut]) - sharpe_bp(gB[dt < cut])
    h2 = sharpe_bp(gRP[dt >= cut]) - sharpe_bp(gB[dt >= cut])
    res = {"experiment": "e598_da2_risk_based", "stat": "sharpe_diff",
           "eval_rows": n, "years": round(yrs, 4),
           "dates": [str(dt[0].astype('datetime64[D]')), str(dt[-1].astype('datetime64[D]'))],
           "f": round(f, 4), "se": round(se, 4), "mde": round(K_MDE * se, 4), "delta": DELTA,
           "p": round(p, 4), "ci": [round(float(np.percentile(fb, 2.5)), 4), round(float(np.percentile(fb, 97.5)), 4)],
           "half1": round(h1, 4), "half2": round(h2, 4),
           "perf_rp": perf(gRP, dt), "perf_6040": perf(gB, dt),
           "avg_w_s_rp": round(float(wRP.mean()), 4),
           "first_rebal": str(dates[start - 1].astype('datetime64[D]')),
           "turnover_rp_y": round(float(turnRP / yrs), 4),
           "turnover_6040_y": round(float(turnB / yrs), 4),
           "bh_total_return": {"window": ["1988-01-04", "2026-09-23"]}}
    if K_MDE * se > DELTA:
        res["verdict"] = "검정력 폐기 — 판정 없음"
    elif f >= DELTA and p < .05 and h1 > 0 and h2 > 0:
        res["verdict"] = "규칙 1 — 위험균형 샤프 높음"
    elif abs(f) < DELTA:
        res["verdict"] = "규칙 2 — 차이 없음"
    elif f <= -DELTA and p < .05 and h1 < 0 and h2 < 0:
        res["verdict"] = "규칙 3 — 60/40 우위"
    else:
        res["verdict"] = "규칙 4 — 그 밖"
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
