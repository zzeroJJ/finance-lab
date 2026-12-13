"""r230: 팩터 슬리브 14단계(청산 계좌 두 팔) — 이평선10 청산이 깔린 계좌에서 모멘텀 20%에
가치(HML) 20%를 더 얹으면 모멘텀 20% 단독보다 초과 샤프가 더 높은가.

사전등록 projects/recession/prereg.md ## r230.
기준 B : r = 0.80*w*x + 0.20*(Mom+rf) + (1-0.80*w-0.20)*rf - 0.001*sum|dw| - (0.005/12)*0.20
결합 S : r = 0.60*w*x + 0.20*(Mom+rf) + 0.20*(HML+rf) + (1-0.60*w-0.40)*rf - 0.001*sum|dw| - (0.005/12)*0.40
w      : 월말 종가가 10개월 이평선 위면 1, 아래면 0 (신호 t, 수익 t+1)
f      = SR_ex(S) - SR_ex(B), 1927-12~2026-09, 1,186개월, 창 끝 2026-09
판정: A f>0, B p_boot<.05(N=1), C 반쪽 둘 다>0, D MDE80<=0.10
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
import ma_robust as M  # noqa: E402

COST = 0.10
INT_COST = 0.005
BLOCK = 120
REPS = 2000
Z80 = 2.8016
DELTA = 0.10
SPAN = 10
START = 1927 * 12 + 11  # 1927-12
END = 2026 * 12 + 8     # 2026-09

B_ARM = dict(a=0.80, b1=0.20, b2=0.00)   # 모멘텀 20% 단독
S_ARM = dict(a=0.60, b1=0.20, b2=0.20)   # 모멘텀 20% + 가치 20%


def sr_ex(e):
    s = e.std(ddof=1)
    return float(np.sqrt(12.0) * e.mean() / s) if s else 0.0


def ymd_key(d):
    d = d.strip()
    if "-" in d:
        p = d.split("-")
    elif "/" in d:
        p = d.split("/")
    else:
        return None
    if len(p) < 2:
        return None
    try:
        return int(p[0]) * 12 + int(p[1]) - 1
    except ValueError:
        return None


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
            k = ymd_key(c[0])
            if k is None:
                continue
            by_m.setdefault(k, []).append(v)
    out = {}
    for k, vals in by_m.items():
        p = 1.0
        for v in vals:
            p *= 1.0 + v / 100.0
        out[k] = 100.0 * (p - 1.0)
    return out


def arm(X, RF, F1, F2, W, a, b1, b2, cost=COST, int_cost=INT_COST):
    n = len(X)
    rp = np.empty(n)
    turn = np.empty(n)
    wm, w1, w2 = a * W[0], b1, b2
    wc = 1.0 - wm - w1 - w2
    for i in range(n):
        tm, t1, t2 = a * W[i], b1, b2
        tc = 1.0 - tm - t1 - t2
        dw = abs(tm - wm) + abs(t1 - w1) + abs(t2 - w2) + abs(tc - wc)
        rp[i] = (tm * X[i] + t1 * (F1[i] + RF[i]) + t2 * (F2[i] + RF[i])
                 + tc * RF[i] - cost / 100.0 * dw - (int_cost / 12.0) * (t1 + t2))
        d = 1.0 + rp[i] / 100.0
        wm = tm * (1.0 + X[i] / 100.0) / d
        w1 = t1 * (1.0 + (F1[i] + RF[i]) / 100.0) / d
        w2 = t2 * (1.0 + (F2[i] + RF[i]) / 100.0) / d
        wc = tc * (1.0 + RF[i] / 100.0) / d
        turn[i] = dw
    return rp, rp - RF, turn


def cboot(er, eb, block=BLOCK, reps=REPS, seed=0):
    n = len(er)
    nb = n // block
    rng = np.random.default_rng(seed)
    out = np.empty(reps)
    for j in range(reps):
        st = rng.integers(0, n, nb)
        idx = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()
        out[j] = sr_ex(er[idx]) - sr_ex(eb[idx])
    return out


def evaluate(er, eb, seed):
    f = sr_ex(er) - sr_ex(eb)
    out = cboot(er, eb, seed=seed)
    se = float(out.std(ddof=1))
    h = len(er) // 2
    return dict(n=int(len(er)), f=f, p=float((out <= 0.0).mean()), se=se, mde80=Z80 * se,
                sr_ex=float(sr_ex(er)), sr_ex_base=float(sr_ex(eb)),
                half1=sr_ex(er[:h]) - sr_ex(eb[:h]), half2=sr_ex(er[h:]) - sr_ex(eb[h:])), out


def verdict(ev):
    A = ev["f"] > 0
    Bc = ev["p"] < .05
    C = ev["half1"] > 0 and ev["half2"] > 0
    D = ev["mde80"] <= DELTA
    if A and Bc and C and D:
        v = "정보 있음"
    elif A and Bc and C:
        v = "정보 있음(판별 불가)"
    elif not A:
        v = "정보 없음"
    else:
        v = "미확정"
    return v, dict(A=bool(A), B=bool(Bc), C=bool(C), D=bool(D))


def rho1(x):
    x = x - x.mean()
    return float((x[1:] * x[:-1]).sum() / (x * x).sum())


def main():
    s = P.us()
    mon0 = np.array([int(m) for m in s["month"]])
    x0 = np.array([float(v) for v in s["x"]])
    rf0 = np.array([float(v) for v in s["cash"]])
    w0 = M.weights_long(s, span=SPAN, delay=1)
    hml = daily_monthly(os.path.join(RAW, "ff_factors_daily.csv"), "HML")
    mom = daily_monthly(os.path.join(RAW, "ff_momentum_daily.csv"), "Mom")

    keep = [i for i, m in enumerate(mon0) if START <= m <= END and m in hml and m in mom]
    MON = mon0[keep]
    X = x0[keep]
    RF = rf0[keep]
    MOM = np.array([mom[m] for m in MON])
    HML = np.array([hml[m] for m in MON])
    W = w0[keep]

    rp_b, e_b, turn_b = arm(X, RF, MOM, HML, W, **B_ARM)
    rp_s, e_s, turn_s = arm(X, RF, MOM, HML, W, **S_ARM)

    ev, boot = evaluate(e_s, e_b, 230000)
    v, fl = verdict(ev)
    ev.update(verdict=v, flags=fl, cagr=float(P.cagr(rp_s)), mdd=float(P.mdd(rp_s)),
              cagr_base=float(P.cagr(rp_b)), mdd_base=float(P.mdd(rp_b)),
              vol=float(e_s.std(ddof=1) * np.sqrt(12)), vol_base=float(e_b.std(ddof=1) * np.sqrt(12)),
              turn_ann=float(turn_s.mean() * 12.0), turn_ann_base=float(turn_b.mean() * 12.0),
              ci95=[float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))],
              rho1=rho1(e_s), rho1_base=rho1(e_b))
    print("R1 f %.4f p %.4f mde %.4f halves %.4f %.4f SR %.4f 대 %.4f %s" % (
        ev["f"], ev["p"], ev["mde80"], ev["half1"], ev["half2"], ev["sr_ex"], ev["sr_ex_base"], v))

    out = {"prereg": "PENDING", "window": [P.ym(int(MON[0])), P.ym(int(MON[-1]))],
           "n_months": int(len(MON)), "delta_star": DELTA, "cost_bp": COST, "span": SPAN,
           "int_cost": INT_COST, "arms": {"B": B_ARM, "S": S_ARM},
           "rows": {"R1": ev}, "sens": {}, "selfcheck": {}}

    sens = {}
    for w2 in (0.10, 0.30):
        _, e, _ = arm(X, RF, MOM, HML, W, 0.80 - w2, 0.20, w2)
        sens["val%02d" % round(w2 * 100)] = {"f": sr_ex(e) - sr_ex(e_b)}
    for c in (0.0, 0.25, 0.50):
        _, eS, _ = arm(X, RF, MOM, HML, W, **dict(S_ARM, cost=c))
        _, eB, _ = arm(X, RF, MOM, HML, W, **dict(B_ARM, cost=c))
        sens["cost%.2f" % c] = {"f": sr_ex(eS) - sr_ex(eB)}
    for ic in (0.0, 0.0015, 0.0100):
        _, eS, _ = arm(X, RF, MOM, HML, W, **dict(S_ARM, int_cost=ic))
        _, eB, _ = arm(X, RF, MOM, HML, W, **dict(B_ARM, int_cost=ic))
        sens["int%.2f%%" % (ic * 100)] = {"f": sr_ex(eS) - sr_ex(eB)}
    for y0 in (1950, 1990):
        k = int(np.searchsorted(MON, y0 * 12))
        sens["from%d" % y0] = {"f": sr_ex(e_s[k:]) - sr_ex(e_b[k:])}
    keep33 = ~np.array([(1929 * 12 <= m <= 1933 * 12 + 11) for m in MON])
    sens["no1929_33"] = {"f": sr_ex(e_s[keep33]) - sr_ex(e_b[keep33])}
    sh = []
    for sft in range(20, 60):
        _, e, _ = arm(X, RF, MOM, np.roll(HML, sft), W, **S_ARM)
        sh.append(sr_ex(e) - sr_ex(e_b))
    sh = np.array(sh)
    sens["placebo"] = {"mean": float(sh.mean()), "sd": float(sh.std(ddof=1)),
                       "pctile": float((sh < ev["f"]).mean())}

    ones = np.ones(len(MON))
    _, e_bh, _ = arm(X, RF, MOM, HML, ones, 1.0, 0.0, 0.0)
    sens["buyhold_sr_ex"] = float(sr_ex(e_bh))
    sens["mom_arm_sr_ex"] = float(sr_ex(e_b))
    _, e_hml, _ = arm(X, RF, MOM, HML, W, 0.80, 0.0, 0.20)
    sens["value_arm_r229_f"] = float(sr_ex(e_hml) - sr_ex(arm(X, RF, MOM, HML, W, 1.0, 0.0, 0.0)[1]))
    sens["corr_hml_mkt"] = float(np.corrcoef(HML, X)[0, 1])
    sens["corr_mom_mkt"] = float(np.corrcoef(MOM, X)[0, 1])
    sens["corr_hml_mom"] = float(np.corrcoef(HML, MOM)[0, 1])
    sens["gate_off_pct"] = float((W < 0.5).mean())
    out["sens"] = sens

    _, e_id1, _ = arm(X, RF, MOM, HML, W, **S_ARM)
    _, e_id2, _ = arm(X, RF, MOM, HML, W, **S_ARM)
    out["selfcheck"]["identity_zero"] = float(sr_ex(e_id1) - sr_ex(e_id2))
    out["selfcheck"]["repro_r223_mom"] = float(sr_ex(e_b) - sr_ex(arm(X, RF, MOM, HML, W, 1.0, 0.0, 0.0)[1]))
    out["selfcheck"]["repro_r223_mom_gap"] = float(out["selfcheck"]["repro_r223_mom"] - 0.0923)
    out["selfcheck"]["buyhold_sr_ex"] = float(sr_ex(e_bh))
    out["selfcheck"]["month_gap_max"] = int(np.max(np.diff(MON)))
    out["selfcheck"]["n_months"] = int(len(MON))
    out["data_hashes"] = {n: hashlib.md5(open(os.path.join(RAW, f), "rb").read()).hexdigest()
                          for n, f in (("ff_factors_daily", "ff_factors_daily.csv"),
                                       ("ff_momentum_daily", "ff_momentum_daily.csv"))}

    os.makedirs(OUT, exist_ok=True)
    js = json.dumps(out, indent=1, ensure_ascii=False, default=float)
    open(os.path.join(OUT, "result.json"), "w", encoding="utf-8").write(js)
    print("md5", hashlib.md5(js.encode("utf-8")).hexdigest())
    print("창 %s~%s n %d 노출 %.4f" % (P.ym(int(MON[0])), P.ym(int(MON[-1])), len(MON), W.mean()))
    print("B: SR_ex %.4f CAGR %.3f MDD %.2f | S: SR_ex %.4f CAGR %.3f MDD %.2f" % (
        sr_ex(e_b), P.cagr(rp_b), P.mdd(rp_b), sr_ex(e_s), P.cagr(rp_s), P.mdd(rp_s)))
    print("selfcheck", json.dumps(out["selfcheck"], ensure_ascii=False, default=float))
    print("sens", json.dumps(sens, ensure_ascii=False, default=float))


if __name__ == "__main__":
    main()
