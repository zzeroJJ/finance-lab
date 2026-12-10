"""r181: 이평선10 규칙의 이득은 침체 국면에 몰리는가 (NBER 국면 분해).

사전등록 projects/recession/prereg.md ## r181.
계좌: r_t = k/12 + w_t*(x_t - k/12) - cost*|w_t - w_{t-1}|  (%p/월, k 연 %)
대조: c_t = k/12 + g*(x_t - k/12), g는 규칙 MDD 맞춤(0.005 격자, 전표본)
d_t = ln(1+r_t/100) - ln(1+c_t/100)
f   = sum_{USREC=1} d_t / sum_t d_t
판정: 침체 집중 f>=0.50 · p_up<.025 · 반쪽 둘 다 >=0.40
      비침체 집중 f<=0.20 · p_down<.025 · 반쪽 둘 다 <=0.25
      그 사이 0.20<f<0.50 -> 정보 없음
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
RAW = os.path.join(ROOT, "data", "raw")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "experiments", "r016"))
import projx as P  # noqa: E402
import ma_robust as M  # noqa: E402

KAPPA = 3.244
COST = 0.10
SPAN = 10
OUT = os.path.join(ROOT, "projects", "recession", "experiments", "r181")


def load_usrec(months):
    """월 키 -> USREC 0/1. 표본 월과 정확히 맞는지 확인한다."""
    lab = {}
    with open(os.path.join(RAW, "usrec_fred.csv"), encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            c = line.strip().split(",")
            if len(c) < 2:
                continue
            try:
                lab[c[0][:7]] = int(float(c[1]))
            except ValueError:
                continue
    rec = np.array([lab[P.ym(k)] for k in months], dtype=float)
    miss = [P.ym(k) for k in months if P.ym(k) not in lab]
    assert not miss, miss[:5]
    return rec


def fit_g(r, x, k):
    target = P.mdd(r)
    grid = np.arange(0.0, 1.2001, 0.005)
    return float(min(grid, key=lambda gg: abs(P.mdd(k + gg * (x - k)) - target)))


def gap(w, x, k):
    """규칙 계좌 r과 낙폭 맞춤 상시 c의 월별 로그 격차."""
    prev = np.concatenate(([w[0]], w[:-1]))
    r = k + w * (x - k) - COST * np.abs(w - prev)
    g = fit_g(r, x, k)
    c = k + g * (x - k)
    d = np.log1p(r / 100.0) - np.log1p(c / 100.0)
    return dict(r=r, c=c, g=g, d=d, sr=P.sr(r), sr_c=P.sr(c), mdd=P.mdd(r),
                mdd_c=P.mdd(c), cagr=P.cagr(r), cagr_c=P.cagr(c), expo=float(w.mean()))


def share(d, rec):
    tot = d.sum()
    return float(d[rec == 1].sum() / tot) if tot > 0 else float("nan")


def shift_null(d, rec):
    n = len(d)
    out = np.empty(n - 1)
    for s in range(1, n):
        out[s - 1] = share(d, np.roll(rec, s))
    return out


def decade(d, rec, months):
    out = []
    for lo in range(1927, 2030, 10):
        idx = [i for i, k in enumerate(months) if lo <= k // 12 < lo + 10]
        if not idx:
            continue
        dd = d[idx]
        out.append(dict(decade="%d-%d" % (lo, min(lo + 9, 2026)),
                        months=len(idx), rec_months=int(rec[idx].sum()),
                        share=float(dd[rec[idx] == 1].sum() / dd.sum()) if dd.sum() > 0 else None,
                        gap=float(dd.sum())))
    return out


def main():
    ser = P.us()
    months = ser["month"]
    x, price = ser["x"], ser["price"]
    rec = load_usrec(months)
    k = KAPPA / 12.0

    w = M.weights_long(ser, span=SPAN, band=0.0, hold=1, delay=1, partial=1.0)
    main_gap = gap(w, x, k)
    d = main_gap["d"]
    n = len(d)
    f = share(d, rec)

    null = shift_null(d, rec)
    p_up = float((null >= f).mean())
    p_down = float((null <= f).mean())

    h = n // 2
    f1 = share(d[:h], rec[:h])
    f2 = share(d[h:], rec[h:])

    # 기전 확인 (서술)
    expo_r = float(w[rec == 1].mean())
    expo_e = float(w[rec == 0].mean())
    mkt_r = float(x[rec == 1].mean())
    mkt_e = float(x[rec == 0].mean())
    top = sorted(range(n), key=lambda i: -d[i])[:5]
    top5 = [dict(month=P.ym(months[i]), d=float(d[i]), w=float(w[i]), rec=int(rec[i])) for i in top]

    # 위양성: 노출 재배열 가짜 규칙 200개
    fp = []
    for j in range(200):
        rng = np.random.default_rng(181000 + j)   # 사전등록 시드
        wp = rng.permutation(w)
        fp.append(share(gap(wp, x, k)["d"], rec))
    fp = np.array(fp)
    fin = np.isfinite(fp)
    fp_rate = float((fp[fin] >= 0.50).mean()) if fin.any() else float("nan")

    # 강건성 (서술)
    decs = decade(d, rec, months)
    mask = ~((months >= 1929 * 12 + 7) & (months <= 1933 * 12 + 2))
    f_ex2933 = share(d[mask], rec[mask])
    # 라벨 정의 민감도
    starts = rec.copy()
    # 창 시작월만 1로 두는 판본
    only_start = np.zeros(n)
    prev = 0.0
    for i in range(n):
        if rec[i] == 1 and prev == 0.0:
            only_start[i] = 1.0
        prev = rec[i]
    f_startonly = share(d, only_start)

    res = dict(
        window=dict(first=P.ym(months[0]), last=P.ym(months[-1]), n=n,
                    rec_months=int(rec.sum()), time_share=float(rec.mean())),
        account=dict(sr=main_gap["sr"], sr_c=main_gap["sr_c"], g=main_gap["g"],
                     mdd=main_gap["mdd"], mdd_c=main_gap["mdd_c"],
                     cagr=main_gap["cagr"], cagr_c=main_gap["cagr_c"],
                     expo=main_gap["expo"], total_gap_log=float(d.sum())),
        f=f, p_up=p_up, p_down=p_down, halves=[f1, f2],
        null=dict(mean=float(null.mean()), sd=float(null.std(ddof=1)),
                  q025=float(np.quantile(null, .025)), q975=float(np.quantile(null, .975)),
                  n=int(len(null))),
        mech=dict(expo_rec=expo_r, expo_exp=expo_e, mkt_rec=mkt_r, mkt_exp=mkt_e),
        top5=top5, decades=decs, f_excl_1929_33=f_ex2933, f_startonly=f_startonly,
        fp=dict(seed0=181000, reps=200, nan=int((~fin).sum()), defined=int(fin.sum()),
                rate_ge_050=fp_rate, rate_ge_050_nan_as_fail=float((fp >= 0.50).mean()),
                mean=float(fp[fin].mean()) if fin.any() else None,
                sd=float(fp[fin].std(ddof=1)) if fin.sum() > 1 else None,
                max=float(fp[fin].max()) if fin.any() else None),
        reproduces_r177=dict(f=P.sr(main_gap["r"]) - P.sr(main_gap["c"]),
                             sr=main_gap["sr"], sr_c=main_gap["sr_c"], g=main_gap["g"]),
    )

    # 판정
    if not np.isfinite(f):
        verdict = "미확정(분해 불가)"
    elif f >= 0.50 and p_up < .025 and f1 >= 0.40 and f2 >= 0.40:
        verdict = "정보 있음 · 침체 집중"
    elif f <= 0.20 and p_down < .025 and f1 <= 0.25 and f2 <= 0.25:
        verdict = "정보 있음 · 비침체 집중"
    elif f >= 0.50 or f <= 0.20:
        verdict = "미확정"
    else:
        verdict = "정보 없음"
    res["verdict"] = verdict

    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=2, default=float)
    print(json.dumps(res, ensure_ascii=False, indent=2, default=float))


if __name__ == "__main__":
    main()
