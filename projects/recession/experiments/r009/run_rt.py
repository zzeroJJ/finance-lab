"""r009 본 실행: 실시간 빈티지 SAHM과 NFCI 신용지수의 이후 12개월 변동성·낙폭 증분 정보.

사전등록: projects/recession/prereg.md ## r009 절 (실행 전 커밋, 해시는 §7).
신호: sahm_rt(빈티지 첫 발표치), nfci_credit(월말). 종속: vol12, mdd12.
통제: [1, log σ_t(직전 12개월), r12_t]. 통계량: 증분 R². 귀무: f 원형 이동 전수.
증분 R²는 벡터화 항등식으로 계산한다: incr = ((z·y_res)² / |z|²) / SST.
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
HORIZON = 12
HAC_LAG = 12
ZMIN = 60


def ym(s):
    s = (s or "").strip()
    try:
        d = datetime.date.fromisoformat(s[:10])
    except ValueError:
        return None
    return (d.year, d.month)


def load_ff():
    keys, rets = [], []
    with open(RAW / "F-F_Research_Data_Factors.csv", newline="") as f:
        for row in csv.reader(f):
            if len(row) < 5:
                continue
            s = row[0].strip()
            if len(s) != 6 or not s.isdigit():
                continue
            y, m = int(s[:4]), int(s[4:])
            if not (1900 < y < 2030):
                continue
            keys.append((y, m))
            rets.append((float(row[1]) + float(row[4])) / 100.0)
    return keys, np.array(rets)


def sahm_series(u):
    n = len(u)
    ma3 = np.full(n, np.nan)
    for i in range(2, n):
        seg = u[i - 2:i + 1]
        if not np.isnan(seg).any():
            ma3[i] = seg.mean()
    out = np.full(n, np.nan)
    for i in range(13, n):
        win = ma3[i - 12:i + 1]
        if not np.isnan(win).any():
            out[i] = ma3[i] - win.min()
    return out


def load_vintage_sahm():
    with open(RAW / "unrate_alfred_vintages_20261116.csv", newline="") as f:
        rd = csv.reader(f)
        head = next(rd)
        vintages = head[1:]
        obs, rows = [], []
        for row in rd:
            k = ym(row[0])
            if k is None:
                continue
            obs.append(k)
            rows.append([np.nan if (c or "").strip() in ("", ".") else float(c) for c in row[1:]])
    M = np.array(rows, dtype=float)
    rt = {}
    prov = {}
    for j in range(M.shape[1]):
        col = M[:, j]
        ok = ~np.isnan(col)
        if not ok.any():
            continue
        last = int(np.where(ok)[0][-1])
        s = sahm_series(col[:last + 1])
        t = obs[last]
        if t not in rt and not np.isnan(s[last]):
            rt[t] = float(s[last])
            prov[t] = vintages[j]
    return rt, prov


def monthly_last(name, col):
    best = {}
    with open(RAW / name, newline="") as f:
        for row in csv.DictReader(f):
            r = {k.lower(): v for k, v in row.items() if k}
            k = ym(r.get("observation_date") or r.get("date"))
            v = (r.get(col) or "").strip()
            if k is None or not v or v.upper() in ("NULL", "."):
                continue
            best[k] = float(v)
    return best


def final_sahm(unrate):
    ks = sorted(unrate)
    s = sahm_series(np.array([unrate[k] for k in ks]))
    return {ks[i]: float(s[i]) for i in range(len(ks)) if not np.isnan(s[i])}


def expanding_z(keys, series):
    z = np.full(len(keys), np.nan)
    seen = []
    for i, k in enumerate(keys):
        v = series.get(k)
        if v is None:
            continue
        seen.append(v)
        if len(seen) >= ZMIN:
            arr = np.array(seen)
            sd = arr.std(ddof=1)
            if sd > 0:
                z[i] = (v - arr.mean()) / sd
    return z


def targets(r, hz=HORIZON):
    n = len(r)
    vol = np.full(n, np.nan)
    mdd = np.full(n, np.nan)
    r12 = np.full(n, np.nan)
    sig = np.full(n, np.nan)
    for t in range(n - hz):
        seg = np.log1p(r[t + 1:t + 1 + hz])
        vol[t] = seg.std(ddof=1) * math.sqrt(12.0) * 100.0
        cum = np.cumsum(seg)
        mdd[t] = (cum - np.maximum.accumulate(np.concatenate(([0.0], cum)))[1:]).min() * 100.0
    for t in range(11, n):
        seg = r[t - 11:t + 1]
        sig[t] = np.log1p(seg).std(ddof=1) * math.sqrt(12.0)
        r12[t] = np.log1p(seg).sum() * 100.0
    return vol, mdd, sig, r12


def ols(X, y):
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    return b, y - X @ b


def rsq(resid, y):
    sst = float(((y - y.mean()) ** 2).sum())
    return 1.0 - float((resid ** 2).sum()) / sst


def hac_cov(X, resid, k):
    n, p = X.shape
    inv = np.linalg.pinv(X.T @ X)
    S = np.zeros((p, p))
    for lag in range(-k, k + 1):
        w = 1.0 - abs(lag) / (k + 1.0)
        for t in range(n):
            if 0 <= t + lag < n:
                S += w * np.outer(X[t], X[t + lag]) * resid[t] * resid[t + lag]
    return inv @ S @ inv


def null_incr(fv, y, C):
    """f를 1..T-1 원형 이동한 증분 R² 전수(벡터화)."""
    T = len(y)
    P = C @ np.linalg.pinv(C.T @ C) @ C.T
    yres = y - P @ y
    sst = float(((y - y.mean()) ** 2).sum())
    F = np.empty((T - 1, T))
    for s in range(1, T):
        F[s - 1] = np.roll(fv, s)
    Z = F - F @ P.T
    num = Z @ yres
    den = np.einsum("ij,ij->i", Z, Z)
    return (num ** 2 / den) / sst


def run_test(fv, y, C, sign):
    T = len(y)
    Xf = np.column_stack([C, fv])
    bf, resid = ols(Xf, y)
    b = float(bf[-1])
    V = hac_cov(Xf, resid, HAC_LAG)
    se = math.sqrt(max(V[-1, -1], 0.0))
    tstat = b / se if se > 0 else float("nan")
    obs = rsq(resid, y) - rsq(ols(C, y)[1], y)
    null = null_incr(fv, y, C)
    cnt = float((null >= obs).sum()) if sign > 0 else float((null <= obs).sum())
    p = (1.0 + cnt) / T
    h = T // 2
    b1 = float(ols(np.column_stack([C[:h], fv[:h]]), y[:h])[0][-1])
    b2 = float(ols(np.column_stack([C[h:], fv[h:]]), y[h:])[0][-1])
    return dict(
        n=T, incr_r2=round(float(obs), 4), b=round(b, 4), hac_t=round(float(tstat), 3),
        p_raw=round(float(p), 6), mde80=round(float(np.quantile(null, 0.80)), 4),
        null_q05=round(float(np.quantile(null, 0.05)), 4),
        null_med=round(float(np.median(null)), 4),
        half_b=[round(b1, 4), round(b2, 4)],
        half_ok=bool((b1 > 0) == (sign > 0) and (b2 > 0) == (sign > 0)),
        sign_ok=bool((b > 0) == (sign > 0)),
    )


def holm(pv):
    order = np.argsort(pv)
    m = len(pv)
    adj = np.empty(m)
    run = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, pv[idx] * (m - rank))
        run = max(run, val)
        adj[idx] = run
    return adj


def build():
    keys, r = load_ff()
    vol, mdd, sig, r12 = targets(r)
    sahm_rt, prov = load_vintage_sahm()
    sahm_fin = final_sahm(monthly_last("unrate_fred.csv", "unrate"))
    nfci = monthly_last("nfcicredit_fred_w.csv", "nfcicredit")
    baa = monthly_last("baa10y_fred.csv", "baa10y")
    d = dict(keys=keys, r=r, vol=vol, mdd=mdd, sig=sig, r12=r12,
             sahm_rt=sahm_rt, sahm_fin=sahm_fin, nfci=nfci, baa=baa, prov=prov,
             z_rt=expanding_z(keys, sahm_rt), z_fin=expanding_z(keys, sahm_fin),
             z_nf=expanding_z(keys, nfci), z_baa=expanding_z(keys, baa))
    return d


def main():
    d = build()
    keys = d["keys"]
    vol, mdd, sig, r12 = d["vol"], d["mdd"], d["sig"], d["r12"]
    base = ~np.isnan(sig) & ~np.isnan(r12)
    Cfull = np.column_stack([np.ones(len(keys)), sig, r12])

    def sample(fv, dep=None):
        m = base & ~np.isnan(fv) & ~np.isnan(vol) & ~np.isnan(mdd)
        if dep is not None:
            m = m & ~np.isnan(dep)
        return np.where(m)[0]

    tests = [
        ("sahm_rt", "vol12", d["z_rt"], "vol", +1),
        ("sahm_rt", "mdd12", d["z_rt"], "mdd", -1),
        ("nfci_credit", "vol12", d["z_nf"], "vol", +1),
        ("nfci_credit", "mdd12", d["z_nf"], "mdd", -1),
    ]
    dep = {"vol": vol, "mdd": mdd}
    out, pv = {}, []
    for sig_name, dep_name, fv, kind, sign in tests:
        idx = sample(fv)
        res = run_test(fv[idx], dep[kind][idx], Cfull[idx], sign)
        res["first"] = str(keys[idx[0]])
        res["last"] = str(keys[idx[-1]])
        out["%s|%s" % (sig_name, dep_name)] = res
        pv.append(res["p_raw"])
    for (key, res), a in zip(out.items(), holm(pv)):
        res["p_holm"] = round(float(a), 6)
        res["passes"] = bool(a < 0.05 and res["incr_r2"] >= 0.05
                             and res["mde80"] <= 0.05 and res["half_ok"] and res["sign_ok"])

    ctrl = {}
    for dep_name, kind, sign in (("vol12", "vol", +1), ("mdd12", "mdd", -1)):
        for name, fv in (("sahm_final", d["z_fin"]), ("baa_lvl", d["z_baa"])):
            idx = sample(fv)
            r0 = run_test(fv[idx], dep[kind][idx], Cfull[idx], sign)
            r0["first"] = str(keys[idx[0]])
            r0["last"] = str(keys[idx[-1]])
            ctrl["%s|%s" % (name, dep_name)] = r0

    sens = {}
    for hz in (6, 3):
        v2, d2, _s, _r = targets(d["r"], hz=hz)
        sub = {}
        for sig_name, fv in (("sahm_rt", d["z_rt"]), ("nfci_credit", d["z_nf"])):
            for dep_arr, kind in ((v2, "vol"), (d2, "mdd")):
                m = base & ~np.isnan(fv) & ~np.isnan(dep_arr)
                idx = np.where(m)[0]
                b = float(ols(np.column_stack([Cfull[idx], fv[idx]]), dep_arr[idx])[0][-1])
                inc = rsq(ols(np.column_stack([Cfull[idx], fv[idx]]), dep_arr[idx])[1], dep_arr[idx]) - \
                    rsq(ols(Cfull[idx], dep_arr[idx])[1], dep_arr[idx])
                sub["%s|%s" % (sig_name, kind)] = dict(n=len(idx), incr_r2=round(float(inc), 4), b=round(b, 4))
        sens["horizon%d" % hz] = sub

    nocon = {}
    for sig_name, fv in (("sahm_rt", d["z_rt"]), ("nfci_credit", d["z_nf"])):
        for kind in ("vol", "mdd"):
            idx = sample(fv)
            One = np.ones((len(idx), 1))
            inc = rsq(ols(np.column_stack([One, fv[idx]]), dep[kind][idx])[1], dep[kind][idx]) - \
                rsq(ols(One, dep[kind][idx])[1], dep[kind][idx])
            nocon["%s|%s" % (sig_name, kind)] = round(float(inc), 4)
    sens["no_controls"] = nocon

    ret12 = np.full(len(d["r"]), np.nan)
    for t in range(len(d["r"]) - HORIZON):
        ret12[t] = np.log1p(d["r"][t + 1:t + 1 + HORIZON]).sum() * 100.0
    retp = {}
    for sig_name, fv in (("sahm_rt", d["z_rt"]), ("nfci_credit", d["z_nf"])):
        idx = sample(fv)
        b = float(ols(np.column_stack([Cfull[idx], fv[idx]]), ret12[idx])[0][-1])
        inc = rsq(ols(np.column_stack([Cfull[idx], fv[idx]]), ret12[idx])[1], ret12[idx]) - \
            rsq(ols(Cfull[idx], ret12[idx])[1], ret12[idx])
        retp[sig_name] = dict(n=len(idx), incr_r2=round(float(inc), 4), b=round(b, 4))
    sens["return12"] = retp

    common = [k for k in d["sahm_fin"] if k in d["sahm_rt"]]
    a = np.array([d["sahm_rt"][k] for k in common])
    b2 = np.array([d["sahm_fin"][k] for k in common])
    diff = dict(n=len(common), first=str(min(common)), last=str(max(common)),
                mean_rt=round(float(a.mean()), 4), mean_fin=round(float(b2.mean()), 4),
                diff_mean=round(float((a - b2).mean()), 4),
                diff_sd=round(float((a - b2).std(ddof=1)), 4),
                abs_p90=round(float(np.quantile(np.abs(a - b2), 0.90)), 4),
                abs_max=round(float(np.abs(a - b2).max()), 4),
                corr=round(float(np.corrcoef(a, b2)[0, 1]), 5))

    signals = {}
    for name, s in (("sahm_rt", d["sahm_rt"]), ("sahm_final", d["sahm_fin"]),
                    ("nfci_credit", d["nfci"]), ("baa10y", d["baa"])):
        v = np.array([s[k] for k in s])
        signals[name] = dict(n=len(v), first=str(min(s)), last=str(max(s)),
                             mean=round(float(v.mean()), 4), sd=round(float(v.std(ddof=1)), 4),
                             p90=round(float(np.quantile(v, 0.90)), 4), max=round(float(v.max()), 4))

    res = dict(experiment="r009", horizon=HORIZON, hac_lag=HAC_LAG,
               sample_note="종속 t+1..t+12, FF 월별, 표본 끝 2026-09",
               tests=out, controls=ctrl, sensitivity=sens, rt_vs_final=diff,
               signals=signals, passed=[k for k, v in out.items() if v["passes"]])
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
