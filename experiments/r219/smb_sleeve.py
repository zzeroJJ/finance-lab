"""r219: 팩터 슬리브 4단계(반증) — 시장 20%를 F-F SMB로 옮긴 계좌 대 시장 100%.

사전등록 projects/recession/prereg.md ## r219.
e   = 0.80*(x-rf) + 0.20*SMB - 0.001*|dw|
e_0 = (x-rf) - 0.001*|dw_0|
f   = SR_ex(e) - SR_ex(e_0)
판정: A f>0, B p_boot<.05, C 반쪽 둘 다>0, D MDE80<=0.10
"""
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RAW = os.path.join(ROOT, "data", "raw")
OUT = HERE
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))
import projx as P  # noqa: E402

COST = 0.10
BLOCK = 120
REPS = 2000
Z80 = 2.8016
DELTA = 0.10
M_HOLM = 1
START = 1927 * 12 + 0
WF = 0.20
SEED = 219100


def sr_ex(e):
    s = e.std(ddof=1)
    return float(np.sqrt(12.0) * e.mean() / s) if s else 0.0


def daily_monthly(path, col):
    """일별 %p 수익을 월별 복리 %p로. 결측(-99.99, -999)은 버린다."""
    by_m = {}
    head = None
    ci = None
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            c = line.strip().split(",")
            if head is None:
                h = [x.strip().lower() for x in c]
                if col.lower() in h:
                    head = c
                    ci = h.index(col.lower())
                continue
            if ci is None or len(c) <= ci:
                continue
            try:
                v = float(c[ci])
            except ValueError:
                continue
            if v in (-99.99, -999.0):
                continue
            d = c[0].strip()
            if len(d) < 6 or not d.isdigit():
                continue
            key = int(d[:4]) * 12 + (int(d[4:6]) - 1)
            by_m.setdefault(key, []).append(v)
    return {m: 100.0 * (np.prod([1.0 + v / 100.0 for v in vs]) - 1.0) for m, vs in by_m.items()}


def account(wf, fac, cost=COST):
    """목표 비중 (1-wf) 시장 + wf 팩터, 매월 말 복원, |dw|에 편도 cost."""
    n = len(X)
    rp = np.empty(n)
    ex = np.empty(n)
    turn = np.zeros(n)
    prev = None
    for i in range(n):
        if prev is None:
            wm, wf_prev = 1.0 - wf, wf
        else:
            wm = prev[0] * (1.0 + X[i - 1] / 100.0) / (1.0 + rp[i - 1] / 100.0)
            wf_prev = prev[1] * (1.0 + (fac[i - 1] + RF[i - 1]) / 100.0)
            wf_prev = wf_prev / (1.0 + rp[i - 1] / 100.0)
        dw = abs((1.0 - wf) - wm) + abs(wf - wf_prev)
        turn[i] = dw
        ex[i] = (1.0 - wf) * (X[i] - RF[i]) + wf * fac[i] - (cost / 100.0) * dw
        rp[i] = ex[i] + RF[i]
        prev = (1.0 - wf, wf)
    return rp, ex, turn


def block_boot(e, e0, seed, block=BLOCK, reps=REPS):
    rng = np.random.default_rng(seed)
    n = len(e)
    nb = int(np.ceil(n / block))
    out = np.empty(reps)
    base = sr_ex(e) - sr_ex(e0)
    for b in range(reps):
        starts = rng.integers(0, n - block + 1, size=nb)
        idx = np.concatenate([np.arange(s, s + block) for s in starts])[:n]
        out[b] = (sr_ex(e[idx]) - sr_ex(e0[idx])) - base
    return out


def evaluate(e, e0, seed):
    obs = sr_ex(e) - sr_ex(e0)
    boots = block_boot(e, e0, seed) + obs
    p = float((boots <= 0).mean())
    h = len(e) // 2
    return dict(f=float(obs), p=p, se=float(boots.std(ddof=1)),
                mde80=float(Z80 * boots.std(ddof=1)),
                half1=float(sr_ex(e[:h]) - sr_ex(e0[:h])),
                half2=float(sr_ex(e[h:]) - sr_ex(e0[h:])),
                sr_slv=float(sr_ex(e)), sr_b0=float(sr_ex(e0)))


def verdict(ev):
    A = ev["f"] > 0
    B = ev["p"] < 0.05
    C = ev["half1"] > 0 and ev["half2"] > 0
    D = ev["mde80"] <= DELTA
    if A and B and C and D:
        v = "정보 있음"
    elif A and B and C:
        v = "정보 있음(판별 불가)"
    elif not A:
        v = "정보 없음"
    else:
        v = "미확정"
    return v, dict(A=bool(A), B=bool(B), C=bool(C), D=bool(D))


def rho1(x):
    x = x - x.mean()
    return float((x[1:] * x[:-1]).sum() / (x * x).sum())


def hac_ratio(x, L=12):
    x = x - x.mean()
    n = len(x)
    g0 = float((x * x).sum() / n)
    s = g0
    for k in range(1, L + 1):
        gk = float((x[k:] * x[:-k]).sum() / n)
        s += 2.0 * (1.0 - k / (L + 1.0)) * gk
    se_iid = np.sqrt(g0 / n)
    return float(np.sqrt(max(s, 0.0) / n) / se_iid)


X = None
RF = None


def main():
    global X, RF
    s = P.us()
    xmap = {int(m): float(v) for m, v in zip(s["month"], s["x"])}
    rfmap = {int(m): float(v) for m, v in zip(s["month"], s["cash"])}
    smb = daily_monthly(os.path.join(RAW, "ff_factors_daily.csv"), "SMB")
    mom = daily_monthly(os.path.join(RAW, "ff_momentum_daily.csv"), "Mom")
    hml = daily_monthly(os.path.join(RAW, "ff_factors_daily.csv"), "HML")

    months = sorted(m for m in xmap if m >= START and m in rfmap and m in smb
                    and m in mom and m in hml)
    X = np.array([xmap[m] for m in months])
    RF = np.array([rfmap[m] for m in months])
    F = np.array([smb[m] for m in months])
    e0 = X - RF

    rp, e, turn = account(WF, F)
    ev = evaluate(e, e0, SEED)
    v, flags = verdict(ev)
    ev.update(fac="SMB", wf=WF, verdict=v, flags=flags,
              p_holm=float(min(1.0, ev["p"] * M_HOLM)),
              cagr=float(P.cagr(rp)), mdd=float(P.mdd(rp)),
              cagr_b0=float(P.cagr(X)), mdd_b0=float(P.mdd(X)),
              turn_ann=float(turn.mean() * 12.0), rho1=rho1(e), hac=hac_ratio(e),
              rho1_b0=rho1(e0), sr_smb_alone=float(sr_ex(F)))

    print("SMB f %.4f p %.4f mde %.4f halves %.4f %.4f %s" %
          (ev["f"], ev["p"], ev["mde80"], ev["half1"], ev["half2"], v))

    sens = {}
    for w in (0.1, 0.3):
        _, ew, _ = account(w, F)
        sens["w%.1f" % w] = sr_ex(ew) - sr_ex(e0)
    for c in (0.0, 0.25, 0.50):
        _, ec, _ = account(WF, F, cost=c)
        sens["cost%.2f" % c] = sr_ex(ec) - sr_ex(e0)
    for st in (1950 * 12, 1990 * 12):
        k = months.index(st)
        sens["from%d" % (st // 12)] = sr_ex(e[k:]) - sr_ex(e0[k:])
    keep = ~np.array([1929 * 12 + 0 <= m <= 1933 * 12 + 11 for m in months])
    sens["no1929_33"] = sr_ex(e[keep]) - sr_ex(e0[keep])
    sh = []
    for sft in range(20, 60):
        _, es, _ = account(WF, np.roll(F, sft))
        sh.append(sr_ex(es) - sr_ex(e0))
    sh = np.array(sh)
    sens["placebo_mean"] = float(sh.mean())
    sens["placebo_sd"] = float(sh.std(ddof=1))
    sens["placebo_pctile"] = float((sh < ev["f"]).mean())
    sens["placebo_pos"] = float((sh > 0).mean())

    selfchk = {}
    _, e_zero, _ = account(0.0, F)
    selfchk["identity_zero_sleeve"] = float(sr_ex(e_zero) - sr_ex(e0))
    _, e_mkt, _ = account(WF, X - RF, cost=0.0)
    selfchk["identity_market_as_factor_noCost"] = float(sr_ex(e_mkt) - sr_ex(e0))
    selfchk["b0_sr_ex"] = float(sr_ex(e0))
    selfchk["b0_cagr"] = float(P.cagr(X))
    selfchk["b0_mdd"] = float(P.mdd(X))
    selfchk["sample_head"] = [[P.ym(m), round(float(x), 6), round(float(r), 6)]
                              for m, x, r in zip(months[:3], X[:3], RF[:3])]
    selfchk["sample_tail"] = [[P.ym(m), round(float(x), 6), round(float(r), 6)]
                              for m, x, r in zip(months[-3:], X[-3:], RF[-3:])]
    corr = np.corrcoef(np.vstack([X[1:], F[1:], np.array([mom[m] for m in months])[1:],
                                  np.array([hml[m] for m in months])[1:]]))
    selfchk["corr_mkt_smb_mom_hml"] = [[round(float(v), 4) for v in row] for row in corr]

    out = {"prereg": "2fdb31d8", "window": [P.ym(months[0]), P.ym(months[-1])],
           "n_months": int(len(months)), "delta_star": DELTA, "cost_bp": COST,
           "rows": {"R1": ev}, "sens": sens, "selfcheck": selfchk,
           "data_hashes": {n: hashlib.md5(open(os.path.join(RAW, f), "rb").read()).hexdigest()
                           for n, f in (("ff_factors_daily", "ff_factors_daily.csv"),
                                        ("ff_momentum_daily", "ff_momentum_daily.csv"),
                                        ("tb3ms_fred", "tb3ms_fred.csv"))}}
    os.makedirs(OUT, exist_ok=True)
    js = json.dumps(out, indent=1, ensure_ascii=False, default=float)
    open(os.path.join(OUT, "result.json"), "w", encoding="utf-8").write(js)
    print("md5", hashlib.md5(js.encode("utf-8")).hexdigest())
    print("B0 SR_ex %.4f CAGR %.3f MDD %.2f  n %d  %s~%s" %
          (sr_ex(e0), P.cagr(X), P.mdd(X), len(months), P.ym(months[0]), P.ym(months[-1])))
    print(json.dumps(sens, indent=1, default=float))


if __name__ == "__main__":
    main()
