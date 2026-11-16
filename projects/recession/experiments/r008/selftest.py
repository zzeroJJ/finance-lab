"""r008 §6 자기검정.

- 크기: 신호를 시장과 무관한 AR(1)(ρ .80/.90/.95)로 교체해 200회. 위양성률 <= .10 확인.
- 검출력: 증분 R² 를 주입해 200회. .10 에서 .80 이상인지, MDE80 은 얼마인지.
빠른 경로(잔차 상관)와 본 실행 incr() 의 값이 같은지 먼저 확인한다.
"""
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rng = np.random.default_rng(20261116)


def load_sample():
    import importlib.util
    spec = importlib.util.spec_from_file_location("run_ts", HERE / "run_ts.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def fast_incr_r2(C, f, y):
    """증분 R² = (f'Py)² / ((f'Pf)·SST). 분모는 SST이지 SSE가 아니다."""
    XtX = np.linalg.pinv(C.T @ C)
    def resid(v):
        return v - C @ (XtX @ (C.T @ v))
    rf = resid(f)
    ry = resid(y)
    sst = float(((y - y.mean()) ** 2).sum())
    return float((rf @ ry) ** 2 / ((rf @ rf) * sst))


def shift_null(C, f, y, T):
    """원형 이동 전수의 증분 R² 배열."""
    XtX = np.linalg.pinv(C.T @ C)
    P = np.eye(T) - C @ XtX @ C.T
    F = np.empty((T - 1, T))
    for i, s in enumerate(range(1, T)):
        F[i] = np.roll(f, s)
    RF = F @ P
    ry = P @ y
    num = (RF @ ry) ** 2
    sst = float(((y - y.mean()) ** 2).sum())
    den = (RF ** 2).sum(axis=1) * sst
    return num / den


def main():
    mod = load_sample()
    # 본 실행과 같은 표본 만들기: run_ts 의 main 을 흉내 내지 않고 자료를 다시 만든다.
    import csv
    REPO = Path(__file__).resolve().parents[4]
    RAW = REPO / "data" / "raw"

    def pdate(s):
        s = (s or "").strip()
        for fmt in ("%Y-%m-%d", "%m/%d/%Y"):
            try:
                import datetime
                return datetime.datetime.strptime(s, fmt).date()
            except ValueError:
                pass
        return None

    def read_daily(name, col):
        out = {}
        with open(RAW / name, newline="") as fh:
            for row in csv.DictReader(fh):
                r = {k.lower(): v for k, v in row.items() if k}
                dt = pdate(r.get("date") or r.get("observation_date"))
                v = (r.get(col) or "").strip()
                if dt is None or not v or v.upper() == "NULL":
                    continue
                out[dt] = float(v)
        return out

    sp = []
    with open(RAW / "sp500_tr_yahoo_1d.csv", newline="") as fh:
        for row in csv.DictReader(fh):
            r = {k.lower(): v for k, v in row.items() if k}
            dt = pdate(r.get("date"))
            v = (r.get("adjclose") or "").strip()
            if dt and v:
                sp.append((dt, float(v)))
    sp.sort()
    vix = read_daily("cboe_vix_history.csv", "close")
    vxv = read_daily("vxvcls_fred_1d.csv", "vxvcls")

    months, cur, buf = [], None, []
    for dt, v in sp:
        key = (dt.year, dt.month)
        if key != cur:
            if buf:
                months.append((cur, buf))
            cur, buf = key, []
        buf.append((dt, v))
    months.append((cur, buf))
    months = months[:-1]

    rows = []
    for key, days in months:
        px = [v for _, v in days]
        rets = [math.log(px[i] / px[i - 1]) for i in range(1, len(px))]
        if len(rets) < 5:
            continue
        m = sum(rets) / len(rets)
        sd = math.sqrt(sum((x - m) ** 2 for x in rets) / (len(rets) - 1))
        last = days[-1][0]
        rows.append(dict(key=key, rv=sd * math.sqrt(252.0), vix=vix.get(last), vxv=vxv.get(last)))

    sample = []
    for i, r in enumerate(rows[:-1]):
        nxt = rows[i + 1]
        if r["vix"] is None or r["vxv"] is None or r["rv"] <= 0 or nxt["rv"] <= 0:
            continue
        sample.append((r["vix"] / r["vxv"], math.log(nxt["rv"]), math.log(r["rv"]), math.log(r["vix"])))

    f = np.array([s[0] for s in sample])
    y = np.array([s[1] for s in sample])
    C = np.column_stack([np.ones(len(sample)), [s[2] for s in sample], [s[3] for s in sample]])
    T = len(f)

    # 빠른 경로 검증
    XtX = np.linalg.pinv(C.T @ C)
    P = np.eye(T) - C @ XtX @ C.T
    ry = P @ y
    rf = P @ f
    sst = float(((y - y.mean()) ** 2).sum())
    r2_fast = float((rf @ ry) ** 2 / ((rf @ rf) * sst))
    Xf = np.column_stack([C, f])
    b, *_ = np.linalg.lstsq(Xf, y, rcond=None)
    resid = y - Xf @ b
    b0, *_ = np.linalg.lstsq(C, y, rcond=None)
    r2_ols = 1 - (resid ** 2).sum() / ((y - y.mean()) ** 2).sum() - (1 - ((y - C @ b0) ** 2).sum() / ((y - y.mean()) ** 2).sum())
    check = dict(T=T, fast=round(r2_fast, 8), ols=round(float(r2_ols), 8),
                 gap=round(abs(r2_fast - r2_ols), 10))

    # 통제계수와 잔차 규모
    g, *_ = np.linalg.lstsq(C, y, rcond=None)
    e_sd = float(np.std(y - C @ g, ddof=4))

    def false_rate(rho, reps):
        hits = 0
        ps = []
        for _ in range(reps):
            fs = np.empty(T)
            fs[0] = rng.normal()
            for t in range(1, T):
                fs[t] = rho * fs[t - 1] + math.sqrt(1 - rho * rho) * rng.normal()
            ys = C @ g + rng.normal(0, e_sd, T)
            null = shift_null(C, fs, ys, T)
            obs = fast_incr_r2(C, fs, ys)
            p = (1 + float((null >= obs).sum())) / T
            ps.append(p)
            hits += p < .05
        return dict(rho=rho, reps=reps, false_rate=round(hits / reps, 4),
                    p_median=round(float(np.median(ps)), 4))

    def power(r2_target, reps):
        hits = 0
        for _ in range(reps):
            fs = np.empty(T)
            fs[0] = rng.normal()
            for t in range(1, T):
                fs[t] = 0.9 * fs[t - 1] + math.sqrt(1 - 0.9 ** 2) * rng.normal()
            u = P @ fs                      # 통제와 직교화
            u = u / math.sqrt(u @ u)
            e = rng.normal(0, e_sd, T)
            sst = float(((C @ g + e - (C @ g + e).mean()) ** 2).sum())
            beta = math.sqrt(r2_target * sst)
            ys = C @ g + e + beta * u       # 증분 R² = r2_target
            null = shift_null(C, fs, ys, T)
            obs = fast_incr_r2(C, fs, ys)
            p = (1 + float((null >= obs).sum())) / T
            hits += p < .05
        return dict(target=r2_target, reps=reps, power=round(hits / reps, 4))

    out = dict(
        experiment="r008", check_fast_path=check, n=T,
        size=[false_rate(r, 200) for r in (0.80, 0.90, 0.95)],
        power=[power(v, 200) for v in (0.02, 0.04, 0.06, 0.10)],
    )
    print(json.dumps(out, ensure_ascii=False, indent=2))
    with open(HERE / "selftest.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
