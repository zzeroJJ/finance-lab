"""r202: 일별 평가 기준 회계 축. 사전등록 projects/recession/prereg.md ## r202.

같은 달 노출(월별 종가 신호)을 일별로 평가했을 때 초과 샤프 순위가 유지되는가.
"""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "log", "recession-bot", "daily_mark_r202.json")

COST = 0.10      # %p, 편도 10bp
SPAN = 10
BLOCK = 21
REPS = 2000
SEED = 20221214
START = "1988-11"
END = "2026-09"


def load_px():
    path = os.path.join(RAW, "sp500_tr_yahoo_1d.csv")
    out = []
    with open(path, encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            c = line.strip().split(",")
            if len(c) < 7:
                continue
            try:
                px = float(c[5])
            except ValueError:
                continue
            if px > 0:
                out.append((c[0], px))
    return out


def load_rf():
    path = os.path.join(RAW, "DTB3.csv")
    out = []
    with open(path, encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            c = line.strip().split(",")
            if len(c) < 2:
                continue
            try:
                v = float(c[1])
            except ValueError:
                continue
            out.append((c[0], v))
    return out


def month_of(d):
    return d[:7]


def build():
    px = load_px()
    rf = dict(load_rf())
    dates = [d for d, _ in px]
    rets = np.array([0.0] + [100.0 * (px[i][1] / px[i - 1][1] - 1.0) for i in range(1, len(px))])
    # 직전 관측 DTB3 전진 채움
    rfser = []
    last = np.nan
    for d in dates:
        v = rf.get(d, np.nan)
        if np.isfinite(v):
            last = v
        rfser.append(last)
    rfser = np.array(rfser)
    # 월별 마지막 거래일과 월말 종가
    last_day = {}
    for i, d in enumerate(dates):
        last_day[month_of(d)] = i
    months = sorted(last_day)
    close = np.array([px[last_day[m]][1] for m in months])
    return dates, rets, rfser, months, close, last_day


def weights(months, close, span=SPAN):
    """t월 말 신호로 t+1월 노출. 반환: dict month -> w (없으면 None)."""
    w = {}
    for i in range(span - 1, len(months) - 1):
        ma = np.mean(close[i - span + 1:i + 1])
        above = close[i] >= ma
        w[months[i + 1]] = (above, i)
    return w


def daily_series(dates, rets, rfser, months, last_day, wmap, partial=False, cost=COST):
    """일별 초과수익 %p 배열과 날짜 인덱스."""
    idx = [i for i, d in enumerate(dates) if month_of(d) in wmap and START <= month_of(d) <= END]
    e = np.zeros(len(idx))
    wprev = 1.0
    for k, i in enumerate(idx):
        m = month_of(dates[i])
        above = wmap[m][0]
        w = 1.0 if above else (0.5 if partial else 0.0)
        rfd = rfser[i] / 100.0 / 252.0 if np.isfinite(rfser[i]) else 0.0
        v = w * (rets[i] - rfd)
        if k == 0 or (k > 0 and month_of(dates[idx[k - 1]]) != m):
            v -= cost * abs(w - wprev)
            wprev = w
        e[k] = v
    return e, idx


def sr(e):
    sd = np.std(e, ddof=1)
    return math.sqrt(252.0) * float(np.mean(e)) / float(sd)


def sr_m(e):
    sd = np.std(e, ddof=1)
    return math.sqrt(12.0) * float(np.mean(e)) / float(sd)


def mdd(e):
    eq = np.cumprod(1.0 + e / 100.0)
    peak = np.maximum.accumulate(eq)
    return float(100.0 * (eq / peak - 1.0).min())


def boot_p(a, b, block=BLOCK, reps=REPS, seed=SEED):
    rng = np.random.default_rng(seed)
    n = len(a)
    nb = int(math.ceil(n / block))
    fs = np.empty(reps)
    for r in range(reps):
        starts = rng.integers(0, n, nb)
        ii = np.concatenate([(s + np.arange(block)) % n for s in starts])[:n]
        fs[r] = sr(a[ii]) - sr(b[ii])
    return float(np.mean(fs <= 0)), float(np.std(fs, ddof=1)), fs


def halves(ea, eb, idx, dates):
    ms = [month_of(dates[i]) for i in idx]
    mid = len(ms) // 2
    cut = ms[mid]
    h1 = np.array([m < cut for m in ms])
    return (sr(ea[h1]) - sr(eb[h1]), sr(ea[~h1]) - sr(eb[~h1]), cut)


def monthly_recon(dates, rets, rfser, months, last_day, wmap, partial=False, cost=COST, close=None):
    """같은 창을 월별로 재계산(재현 확인용)."""
    e = []
    b = []
    wprev = 1.0
    for j, m in enumerate(months):
        if m not in wmap or not (START <= m <= END):
            continue
        i = last_day[m]
        xm = 100.0 * (close[j] / close[j - 1] - 1.0)
        rfd = rfser[i] / 100.0 / 12.0 if np.isfinite(rfser[i]) else 0.0
        w = 1.0 if wmap[m][0] else (0.5 if partial else 0.0)
        e.append(w * (xm - rfd) - cost * abs(w - wprev))
        b.append(xm - rfd)
        wprev = w
    e = np.array(e)
    b = np.array(b)
    return sr_m(e) - sr_m(b), sr_m(e), sr_m(b), int(len(e))


def main():
    dates, rets, rfser, months, close, last_day = build()
    wmap = weights(months, close)
    print("months", len(months), months[0], months[-1], "signals", len(wmap))

    idx = [i for i, d in enumerate(dates) if month_of(d) in wmap and START <= month_of(d) <= END]
    b0, _ = daily_series(dates, rets, rfser, months, last_day, wmap)
    # B0: 전량 보유(비용 0)
    e_b0 = np.array([rets[i] - (rfser[i] / 100.0 / 252.0 if np.isfinite(rfser[i]) else 0.0) for i in idx])
    full, _ = daily_series(dates, rets, rfser, months, last_day, wmap, partial=False)
    half, _ = daily_series(dates, rets, rfser, months, last_day, wmap, partial=True)
    print("days", len(idx), dates[idx[0]], dates[idx[-1]])

    res = {"window": [dates[idx[0]], dates[idx[-1]]], "days": len(idx),
           "months": len([m for m in months if m in wmap and m >= START]), "cost_bp": COST}
    rows = {}
    for name, e in (("P1_full", full), ("P2_half", half)):
        f = sr(e) - sr(e_b0)
        p, sd, fs = boot_p(e, e_b0)
        h1, h2, cut = halves(e, e_b0, idx, dates)
        rows[name] = {"f_d": f, "p": p, "mde80": 2.487 * sd, "boot_sd": sd,
                      "sr_ex": sr(e), "sr_b0": sr(e_b0),
                      "half1": h1, "half2": h2, "cut_month": cut,
                      "mdd": mdd(e), "worst_day": float(np.min(e)),
                      "w_mean": float(np.mean([1.0 if wmap[month_of(dates[i])][0] else (0.5 if name == "P2_half" else 0.0) for i in idx]))}
        print(name, "f %+.4f p %.4f mde80 %.4f sr %.4f halves %+.4f/%+.4f mdd %.2f worst %.2f"
              % (f, p, 2.487 * sd, sr(e), h1, h2, mdd(e), np.min(e)))
    res["rows"] = rows
    res["b0"] = {"sr_ex": sr(e_b0), "mdd": mdd(e_b0), "worst_day": float(np.min(e_b0))}
    print("B0 sr %.4f mdd %.2f worst %.2f" % (sr(e_b0), mdd(e_b0), np.min(e_b0)))

    # 월별 재계산 (재현)
    rec = {"P1_full": monthly_recon(dates, rets, rfser, months, last_day, wmap, False, close=close),
           "P2_half": monthly_recon(dates, rets, rfser, months, last_day, wmap, True, close=close)}
    for k in rec:
        print("  recon", k, "f %.4f SR %.4f B0 %.4f n %d" % rec[k])
    res["monthly_recon_f_ex"] = rec
    print("monthly recon f_ex", rec)

    # ESS (두 행 상관)
    rho = float(np.corrcoef(full, half)[0, 1])
    ess = 4.0 / (1.0 + 1.0 + 2.0 * rho)
    res["ess"] = ess
    res["rho_rows"] = rho
    print("ESS %.3f rho %.4f" % (ess, rho))

    # 항등식
    const_half = 0.5 * e_b0
    res["identity_const_half"] = float(abs(sr(const_half) - sr(e_b0)))
    res["identity_w1"] = float(abs(sr(e_b0) - sr(e_b0)))

    # 위양성: 노출을 12개월 블록으로 섞은 가짜 규칙 40개
    rng = np.random.default_rng(SEED + 1)
    sig = [(m, wmap[m][0]) for m in months if m in wmap and m >= START]
    base_above = [a for _, a in sig]
    nblk = int(math.ceil(len(sig) / 12))
    cnt = 0
    fps = []
    for _ in range(40):
        perm = rng.permutation(nblk)
        ab = []
        for b in perm:
            ab.extend(base_above[b * 12:(b + 1) * 12])
        ab = ab[:len(sig)]
        wfake = {sig[k][0]: (ab[k], 0) for k in range(len(sig))}
        ef, _ = daily_series(dates, rets, rfser, months, last_day, wfake, partial=False)
        fp = sr(ef) - sr(e_b0)
        fps.append(fp)
        cnt += int(fp > 0)
    res["false_positive"] = cnt / 40.0
    res["fp_mean"] = float(np.mean(fps))
    print("false positive", cnt / 40.0, "mean", float(np.mean(fps)))

    # 검출: 오라클 +0.010 %p/일
    for name, e in (("P1_full", full), ("P2_half", half)):
        fo = sr(e + 0.010) - sr(e_b0)
        res["oracle_" + name] = fo
        print("oracle", name, "%.4f" % fo)

    # 비용 민감도
    sens = {}
    for c in (0.0, 0.25, 0.50):
        ef, _ = daily_series(dates, rets, rfser, months, last_day, wmap, partial=False, cost=c)
        eh, _ = daily_series(dates, rets, rfser, months, last_day, wmap, partial=True, cost=c)
        sens["%g" % c] = [sr(ef) - sr(e_b0), sr(eh) - sr(e_b0)]
    res["cost_sens"] = sens
    print("cost sens", sens)

    # 연도별 f_d 부호
    yrs = {}
    for k, i in enumerate(idx):
        yrs.setdefault(dates[i][:4], []).append(k)
    pos = {"P1_full": 0, "P2_half": 0}
    tot = 0
    for y, ks in sorted(yrs.items()):
        if len(ks) < 100:
            continue
        j = np.array(ks)
        ok = True
        for e in (full, half, e_b0):
            if np.std(e[j], ddof=1) <= 0:
                ok = False
        if not ok:
            continue
        tot += 1
        for nm, e in (("P1_full", full), ("P2_half", half)):
            if sr(e[j]) - sr(e_b0[j]) > 0:
                pos[nm] += 1
    res["year_pos"] = {"years": tot, "P1_full": pos["P1_full"], "P2_half": pos["P2_half"]}
    print("year pos", res["year_pos"])

    # 결정성
    full2, _ = daily_series(dates, rets, rfser, months, last_day, wmap, partial=False)
    res["determinism"] = float(np.max(np.abs(full - full2)))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
    print("saved", OUT)


if __name__ == "__main__":
    main()
