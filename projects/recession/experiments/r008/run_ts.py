"""r008 본 실행: VIX 기간구조 역전의 증분 정보.

사전등록: projects/recession/prereg.md ## r008 절 (커밋 a6f08ba).
신호 f = VIX_t / VXV_t. 종속 y1 = log(실현변동성_{t+1}), y2 = 최저점_{t+1}.
통제: log(실현변동성_t), log(VIX_t). 통계량: 증분 R². 귀무: 신호 원형 이동 전수.
"""
import csv
import datetime
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = Path(__file__).resolve().parents[4]
RAW = REPO / "data" / "raw"
HAC_LAG = 6


def pdate(s):
    s = (s or "").strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y"):
        try:
            return datetime.datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return None


def read_daily(name, col):
    out = {}
    with open(RAW / name, newline="") as f:
        for row in csv.DictReader(f):
            r = {k.lower(): v for k, v in row.items() if k}
            dt = pdate(r.get("date") or r.get("observation_date"))
            v = (r.get(col) or "").strip()
            if dt is None or not v or v.upper() == "NULL":
                continue
            out[dt] = float(v)
    return out


def main():
    sp = []
    with open(RAW / "sp500_tr_yahoo_1d.csv", newline="") as f:
        for row in csv.DictReader(f):
            r = {k.lower(): v for k, v in row.items() if k}
            dt = pdate(r.get("date"))
            v = (r.get("adjclose") or "").strip()
            if dt and v:
                sp.append((dt, float(v)))
    sp.sort()

    vix = read_daily("cboe_vix_history.csv", "close")
    vxv = read_daily("vxvcls_fred_1d.csv", "vxvcls")
    vix3m = read_daily("vix3m_cboe_1d.csv", "close")
    vix9d = read_daily("vix9d_cboe_1d.csv", "close")

    # 월별 집계. 달력은 sp500_tr.
    months = []
    cur = None
    buf = []
    for dt, v in sp:
        key = (dt.year, dt.month)
        if key != cur:
            if buf:
                months.append((cur, buf))
            cur, buf = key, []
        buf.append((dt, v))
    months.append((cur, buf))

    rows = []
    for key, days in months:
        if len(days) < 5:
            continue
        px = [v for _, v in days]
        rets = [math.log(px[i] / px[i - 1]) for i in range(1, len(px))]
        if not rets:
            continue
        mean = sum(rets) / len(rets)
        sd = math.sqrt(sum((x - mean) ** 2 for x in rets) / (len(rets) - 1))
        cum = 0.0
        mdd = 0.0
        for x in rets:
            cum += x
            mdd = min(mdd, cum)
        last = days[-1][0]
        rows.append(dict(
            key=key, rv=sd * math.sqrt(252.0), mdd=mdd,
            vix=vix.get(last), vxv=vxv.get(last),
            vix3m=vix3m.get(last), vix9d=vix9d.get(last),
        ))

    rows = rows[:-1]  # 마지막 달(부분월)은 종속이 미완결이라 버린다
    idx = {r["key"]: i for i, r in enumerate(rows)}
    sample = []
    for i, r in enumerate(rows[:-1]):
        nxt = rows[i + 1]
        if r["vix"] is None or r["vxv"] is None:
            continue
        if r["rv"] <= 0 or nxt["rv"] <= 0:
            continue
        f = r["vix"] / r["vxv"]
        sample.append(dict(
            key=r["key"], f=f, y1=math.log(nxt["rv"]), y2=nxt["mdd"],
            crv=math.log(r["rv"]), cvix=math.log(r["vix"]),
            vix=r["vix"], vix3m=r["vix3m"], vix9d=r["vix9d"], nxt=nxt["key"],
        ))

    T = len(sample)
    f = np.array([s["f"] for s in sample])
    y1 = np.array([s["y1"] for s in sample])
    y2 = np.array([s["y2"] for s in sample])
    C = np.column_stack([np.ones(T), [s["crv"] for s in sample], [s["cvix"] for s in sample]])

    def ols(X, y):
        beta, *_ = np.linalg.lstsq(X, y, rcond=None)
        resid = y - X @ beta
        return beta, resid

    def rsq(resid, y):
        sst = float(((y - y.mean()) ** 2).sum())
        return 1.0 - float((resid ** 2).sum()) / sst

    def incr(fv, y, Cd=None):
        Cd = C if Cd is None else Cd
        Xc = Cd
        Xf = np.column_stack([Cd, fv])
        _, rc = ols(Xc, y)
        bf, rf = ols(Xf, y)
        return (rsq(rf, y) - rsq(rc, y)), bf

    def hac_t(X, resid, k):
        n, p = X.shape
        XtX = X.T @ X
        inv = np.linalg.pinv(XtX)
        S = np.zeros((p, p))
        for lag in range(-k, k + 1):
            w = 1.0 - abs(lag) / (k + 1.0)
            for t in range(n):
                if 0 <= t + lag < n:
                    S += w * np.outer(X[t], X[t + lag]) * resid[t] * resid[t + lag]
        V = inv @ S @ inv
        return V

    out = {}
    for name, y in (("F1_vol", y1), ("F2_mdd", y2)):
        obs, bf = incr(f, y)
        se = math.sqrt(max(hac_t(np.column_stack([C, f]), y - (np.column_stack([C, f]) @ bf), HAC_LAG)[3, 3], 0.0))
        tstat = float(bf[3]) / se if se > 0 else float("nan")
        null = np.empty(T - 1)
        for want, s in enumerate(range(1, T)):
            null[want] = incr(np.roll(f, s), y)[0]
        p = (1.0 + float((null >= obs).sum())) / T
        half = T // 2
        o1 = incr(f[:half], y[:half], C[:half])[1][3]
        o2 = incr(f[half:], y[half:], C[half:])[1][3]
        out[name] = dict(
            n=T, incr_r2=round(float(obs), 4), b=round(float(bf[3]), 4),
            hac_t=round(tstat, 3), p_one_sided=round(p, 6),
            mde80=round(float(np.quantile(null, 0.80)), 4),
            null_median=round(float(np.median(null)), 4),
            half_b=[round(float(o1), 4), round(float(o2), 4)],
            half_r2=[round(float(incr(f[:half], y[:half], C[:half])[0]), 4),
                     round(float(incr(f[half:], y[half:], C[half:])[0]), 4)],
            null_q=dict(q05=round(float(np.quantile(null, 0.05)), 4),
                        q50=round(float(np.quantile(null, 0.50)), 4),
                        q95=round(float(np.quantile(null, 0.95)), 4)),
        )

    # 민감도 (§4): log 신호, 3점 기울기 부분표본, 통제 제외, 부분표본.
    sens = {}
    lf = np.log(f)
    o, bf = incr(lf, y1)
    sens["log_signal_F1"] = dict(incr_r2=round(float(o), 4), b=round(float(bf[3]), 4))
    o, bf = incr(lf, y2)
    sens["log_signal_F2"] = dict(incr_r2=round(float(o), 4), b=round(float(bf[3]), 4))

    def drop_controls(fv, y):
        r = np.corrcoef(fv, y)[0, 1]
        return r * r
    sens["no_controls_F1"] = round(float(drop_controls(f, y1)), 4)
    sens["no_controls_F2"] = round(float(drop_controls(f, y2)), 4)

    m3 = [i for i, s in enumerate(sample) if s["vix9d"] and s["vix3m"]]
    if len(m3) > 60:
        i3 = np.array(m3)
        sl = (np.array([sample[i]["vix9d"] for i in m3]) - np.array([sample[i]["vix"] for i in m3])) / \
             (np.array([sample[i]["vix"] for i in m3]) - np.array([sample[i]["vix3m"] for i in m3]))
        sub = {}
        for name, y in (("F1_vol", y1), ("F2_mdd", y2)):
            Csub = C[i3]
            Xc = Csub
            Xf = np.column_stack([Csub, sl])
            _, rc = ols(Xc, y[i3])
            bf3, rf = ols(Xf, y[i3])
            sub[name] = dict(n=len(m3),
                             incr_r2=round(float(rsq(rf, y[i3]) - rsq(rc, y[i3])), 4),
                             b=round(float(bf3[3]), 4))
        sens["three_point_2011"] = sub

    for lo, hi, tag in ((0, 108, "2007-12~2016-11"), (108, T, "2016-12~2026-09")):
        sub = {}
        for name, y in (("F1_vol", y1), ("F2_mdd", y2)):
            o, bf = incr(f[lo:hi], y[lo:hi], C[lo:hi])
            sub[name] = dict(n=hi - lo, incr_r2=round(float(o), 4), b=round(float(bf[3]), 4))
        sens[tag] = sub

    res = dict(
        experiment="r008", sample=[str(sample[0]["key"]), str(sample[-1]["key"])],
        n_months=T, hac_lag=HAC_LAG, signal="VIX/VXV monthly last trading day",
        families=out, sensitivity=sens,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    with open(HERE / "result_raw.json", "w") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
