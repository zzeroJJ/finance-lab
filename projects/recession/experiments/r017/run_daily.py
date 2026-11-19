"""r017 본 실행: VIX 기간구조 역전의 다음 20거래일 낙폭 정보 (일별, 가용 창 전부).

사전등록: projects/recession/prereg.md ## r017 절 (실행 전 커밋).
신호 f_t = VIX_t / VIX3M_t (그날 종가). 종속 y = 다음 20거래일 누적 로그수익의 최저점.
통제: log(VIX_t), 직전 20거래일 실현변동성. 통계량: 증분 R². 귀무: f 원형 이동 2,000회.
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
HORIZON = 20
NW_LAG = 20
N_SHIFT = 2000
SEED = 20261119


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


def build():
    """달력은 sp500_tr. 신호일 t, 종속 t+1..t+20."""
    sp = []
    with open(RAW / "sp500_tr_yahoo_1d.csv", newline="") as f:
        for row in csv.DictReader(f):
            r = {k.lower(): v for k, v in row.items() if k}
            dt = pdate(r.get("date"))
            v = (r.get("adjclose") or "").strip()
            if dt and v:
                sp.append((dt, float(v)))
    sp.sort()
    dates = [d for d, _ in sp]
    px = np.array([p for _, p in sp])
    lr = np.diff(np.log(px))  # lr[i] = 수익률 dates[i] -> dates[i+1]

    vix = read_daily("cboe_vix_history.csv", "close")
    vxv = read_daily("vxvcls_fred_1d.csv", "vxvcls")

    idx = {d: i for i, d in enumerate(dates)}
    rows = []
    n = len(dates)
    for i, d in enumerate(dates):
        if d not in vix or d not in vxv:
            continue
        if i < HORIZON or i + HORIZON >= n:
            continue
        f = vix[d] / vxv[d]
        # 종속: 다음 20거래일 누적 로그수익 경로의 최저점
        path = np.cumsum(lr[i:i + HORIZON])
        dd = float(path.min())
        # 통제: log VIX, 직전 20일 실현변동성
        rv = float(np.std(lr[i - HORIZON:i], ddof=1) * math.sqrt(252))
        if rv <= 0:
            continue
        nxt = dates[i + HORIZON]
        rows.append((d, nxt, f, math.log(vix[d]), rv, dd))
    return rows


def design(rows):
    f = np.array([r[2] for r in rows])
    C = np.column_stack([
        np.ones(len(rows)),
        np.array([r[3] for r in rows]),
        np.array([r[4] for r in rows]),
    ])
    y = np.array([r[5] for r in rows])
    return f, C, y


def partial_resid(x, C):
    beta, *_ = np.linalg.lstsq(C, x, rcond=None)
    return x - C @ beta


def inc_r2(rf, ry, sst):
    if np.dot(rf, rf) == 0:
        return 0.0
    b = np.dot(rf, ry) / np.dot(rf, rf)
    return float((b * np.dot(rf, ry)) / sst)


def nw_tstat(x, e, lag):
    """b = x'e / x'x 의 HAC t. e는 잔차."""
    xx = np.dot(x, x)
    b = np.dot(x, e) / xx
    g0 = np.dot((x * e), (x * e))
    s = g0
    for L in range(1, lag + 1):
        w = 1.0 - L / (lag + 1.0)
        a = (x * e)[L:] * (x * e)[:-L]
        s += 2.0 * w * float(np.sum(a))
    se = math.sqrt(max(s, 1e-18)) / xx
    return b, b / se


def fit(f, C, y):
    """f를 더한 회귀: 증분 R², 계수, HAC t."""
    rf = partial_resid(f, C)
    ry = partial_resid(y, C)
    sst = float(np.dot(ry, ry))
    r2 = inc_r2(rf, ry, sst)
    b = float(np.dot(rf, ry) / np.dot(rf, rf)) if np.dot(rf, rf) else 0.0
    e = ry - b * rf
    _, t = nw_tstat(rf, e, NW_LAG)
    return r2, b, t


def shift_null(f, C, y, n_shift=N_SHIFT, seed=SEED):
    """f를 원형 이동해 만든 귀무 분포. 이동량은 HORIZON 이상."""
    rng = np.random.default_rng(seed)
    n = len(f)
    ry = partial_resid(y, C)
    sst = float(np.dot(ry, ry))
    vals = []
    tried = set()
    while len(vals) < n_shift:
        k = int(rng.integers(HORIZON, n - HORIZON))
        if k in tried:
            continue
        tried.add(k)
        rf = partial_resid(np.roll(f, k), C)
        vals.append(inc_r2(rf, ry, sst))
    return np.array(vals)


def power_curve(f, C, y, levels, reps=200, seed=SEED + 1):
    """주입한 증분 R² 수준에서 p<.05 검출률."""
    rng = np.random.default_rng(seed)
    rf = partial_resid(f, C)
    ry = partial_resid(y, C)
    sst = float(np.dot(ry, ry))
    z = rf / np.linalg.norm(rf)
    u = ry / np.linalg.norm(ry)
    # u와 직교화한 노이즈 바탕
    noise = rng.standard_normal((len(y), 1))
    noise = partial_resid(noise[:, 0], np.column_stack([C, u]))
    noise = noise / np.linalg.norm(noise)
    out = {}
    for r2 in levels:
        hit = 0
        for _ in range(reps):
            sig = math.sqrt(r2) * u + math.sqrt(max(1.0 - r2, 0.0)) * noise
            sig = sig / np.linalg.norm(sig) * np.linalg.norm(ry)
            test = partial_resid(sig, C)
            val = inc_r2(test, ry, sst)
            # 같은 귀무(이동 분포)의 95분위와 비교하는 대신, 이동 200회로 p를 매긴다
            null = []
            for _k in range(60):
                k = int(rng.integers(HORIZON, len(y) - HORIZON))
                null.append(inc_r2(partial_resid(np.roll(sig, k), C), ry, sst))
            if val > np.quantile(null, 0.95):
                hit += 1
        out[r2] = hit / reps
    return out


def main():
    rows = build()
    f, C, y = design(rows)
    n = len(rows)
    r2, b, t = fit(f, C, y)

    null = shift_null(f, C, y)
    p_shift = float((np.sum(null >= r2) + 1) / (len(null) + 1))

    half = n // 2
    r2a, ba, ta = fit(f[:half], C[:half], y[:half])
    r2b, bb, tb = fit(f[half:], C[half:], y[half:])

    # 월별 대조(참고): 각 월 마지막 신호일
    monthly = {}
    for d, nxt, ff, lv, rv, dd in rows:
        monthly[(d.year, d.month)] = (d, ff, lv, rv, dd)
    mk = sorted(monthly)
    mf = np.array([monthly[k][1] for k in mk])
    mC = np.column_stack([np.ones(len(mk)), np.array([monthly[k][2] for k in mk]),
                          np.array([monthly[k][3] for k in mk])])
    my = np.array([monthly[k][4] for k in mk])
    mr2, mb, mt = fit(mf, mC, my)

    res = {
        "n_days": n,
        "first": str(rows[0][0]),
        "last": str(rows[-1][0]),
        "last_dependent": str(rows[-1][1]),
        "inc_r2": r2,
        "b": b,
        "t_hac20": t,
        "p_shift": p_shift,
        "null_q50": float(np.quantile(null, 0.5)),
        "null_q95": float(np.quantile(null, 0.95)),
        "r2_first_half": r2a, "b_first_half": ba, "t_first_half": ta,
        "r2_second_half": r2b, "b_second_half": bb, "t_second_half": tb,
        "monthly_n": len(mk),
        "monthly_inc_r2": mr2, "monthly_b": mb, "monthly_t": mt,
        "f_quantiles": {q: float(np.quantile(f, q / 100)) for q in (5, 25, 50, 75, 95)},
        "inversion_share": float(np.mean(f > 1)),
    }

    levels = [0.02, 0.03, 0.05, 0.08]
    pw = power_curve(f, C, y, levels)
    res["power"] = {str(k): v for k, v in pw.items()}

    with open(HERE / "result.json", "w") as fh:
        json.dump(res, fh, indent=2, ensure_ascii=False)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
