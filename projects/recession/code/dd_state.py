"""r189: 이평선10 시점 이득의 낙폭 깊이 분해.

사전등록 projects/recession/prereg.md ## r189.
- 규칙: w_t = 1[P_t >= MA10_t], delay=1 (r019)
- 계좌: r_t = k + w_t*(x_t - k) - 0.10*|dw|,  k = 3.244/12 (%/월)
- 대조 c*: 같은 평균 노출 g 상시, r_c,t = k + g*(x_t - k)
- 시점 이득: d_t = 100*[ln(1+r_t/100) - ln(1+r_c,t/100)]  (로그 %p/월)
- 상태: DD_{t-1} = P_{t-1}/cummax(P) - 1,  P = cumprod(1+x/100)
- 주 통계량: f = mean(d | DD<=-20%) - mean(d | DD>-5%)
- 판정: A |f|>=0.10, B p<.025, C 반쪽 같은 부호, D MDE80<=0.10
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import projx as P  # noqa: E402
import ma_robust as M  # noqa: E402

COST = 0.10
KAPPA = 3.244
KMON = KAPPA / 12.0
SPAN = 10
DEEP = -0.20
NEAR = -0.05
DELTA = 0.10
BLOCK = 120
REPS = 2000
SEED = 189000
Z80 = 2.8016
OUT = os.path.join(ROOT, "log", "recession-bot", "dd_state_r189.json")


def load(cost=COST):
    ser = P.us()
    x = np.asarray(ser["x"], dtype=float)
    w = np.asarray(M.weights_long(ser, span=SPAN, band=0.0, hold=1, delay=1, partial=1.0), dtype=float)
    prev = np.concatenate(([w[0]], w[:-1]))
    r = KMON + w * (x - KMON) - cost * np.abs(w - prev)
    g = float(w.mean())
    rc = KMON + g * (x - KMON)
    d = 100.0 * (np.log1p(r / 100.0) - np.log1p(rc / 100.0))
    Px = np.cumprod(1.0 + x / 100.0)
    dd = Px / np.maximum.accumulate(Px) - 1.0
    return dict(ser=ser, x=x, w=w, r=r, g=g, d=d, dd=dd, month=ser["month"])


def stat(d, dd, start=0, block=BLOCK, reps=REPS, seed=SEED):
    """f, p_boot, SE_boot on sample [start:]. dd[t] is the state for month t+1.
    dd_lag[t] = dd[t-1] (state known at decision time for month t return)."""
    n = len(d)
    idx = np.arange(start, n)
    dt = d[idx]
    st = np.concatenate(([np.nan], dd))[idx]          # lagged drawdown
    ok = ~np.isnan(st) & ~np.isnan(dt)
    dt, st = dt[ok], st[ok]
    deep = st <= DEEP
    near = st > NEAR
    if deep.sum() < 5 or near.sum() < 5:
        return dict(f=float("nan"), p=float("nan"), se=float("nan"), n=len(dt),
                    n_deep=int(deep.sum()), n_near=int(near.sum()))
    f = float(dt[deep].mean() - dt[near].mean())
    rng = np.random.default_rng(seed)
    m = len(dt)
    reps_f = np.empty(reps)
    nb = int(np.ceil(m / block))
    for b in range(reps):
        s = rng.integers(0, m, size=nb)
        ii = (s[:, None] + np.arange(block)[None, :]).ravel() % m
        ii = ii[:m]
        a = dt[ii][deep[ii]]
        c = dt[ii][near[ii]]
        reps_f[b] = a.mean() - c.mean() if (len(a) and len(c)) else np.nan
    reps_f = reps_f[~np.isnan(reps_f)]
    p = float((reps_f <= 0).mean()) if f > 0 else float((reps_f >= 0).mean())
    se = float(reps_f.std(ddof=1))
    return dict(f=f, p=p, se=se, mde=Z80 * se, n=m, n_deep=int(deep.sum()),
                n_near=int(near.sum()), deep_mean=float(dt[deep].mean()),
                near_mean=float(dt[near].mean()), reps_n=int(len(reps_f)))


def sr(v):
    s = v.std(ddof=1)
    return float(np.sqrt(12.0) * v.mean() / s) if s else 0.0


def selfcheck_repro(D):
    """r182 규칙 샤프 0.8587, f_shift +0.2892 재현."""
    x, w = D["x"], D["w"]
    prev = np.concatenate(([w[0]], w[:-1]))
    r = KMON + w * (x - KMON) - COST * np.abs(w - prev)
    n = len(w)
    t = np.arange(n)
    srs = []
    for s in range(1, n):
        ws = w[(t - s) % n]
        pv = np.concatenate(([ws[0]], ws[:-1]))
        rs = KMON + ws * (x - KMON) - COST * np.abs(ws - pv)
        srs.append(sr(rs))
    srs = np.asarray(srs)
    return dict(sr_rule=sr(r), sr_shift_mean=float(srs.mean()),
                f_shift=float(sr(r) - srs.mean()))


def r182_hash(w, x):
    """r182 사전등록은 1927-12~2026-09 전 구간을 쓴다(예열 포함)."""
    return None


def fp_check(D, iters=40, reps=300):
    d, dd = D["d"], D["dd"]
    n = len(d)
    hits = 0
    rows = []
    for j in range(1, iters + 1):
        ds = np.roll(d, j)
        R = stat(ds, dd, start=SPAN, block=BLOCK, reps=reps, seed=SEED + j)
        sig = (abs(R["f"]) >= DELTA) and (R["p"] < 0.025)
        hits += int(sig)
        rows.append(dict(j=j, f=R["f"], p=R["p"]))
    return dict(fp=hits / iters, rows=rows)


def main():
    D = load()
    n = len(D["d"])
    R = stat(D["d"], D["dd"], start=SPAN)
    h = n // 2
    Rh = [stat(D["d"], D["dd"], start=SPAN, reps=600, seed=SEED + 100 + j) for j in (0,)]
    H1 = stat(D["d"][:h], D["dd"][:h], start=SPAN, reps=600, seed=SEED + 101)
    H2 = stat(D["d"][h:], D["dd"][h:], start=SPAN, reps=600, seed=SEED + 102)
    h2 = stat(D["d"], D["dd"], start=h + SPAN, reps=600, seed=SEED + 102)
    out = {}
    out["main"] = R
    out["half1"] = dict(f=H1["f"], n=H1["n"])
    out["half2"] = dict(f=H2["f"], n=H2["n"])
    out["months"] = dict(start=str(D["month"][SPAN]), end=str(D["month"][-1]), n=R["n"], g=D["g"])
    # 세 상태
    dd_lag = np.concatenate(([np.nan], D["dd"]))[:len(D["d"])][SPAN:]
    d = D["d"][SPAN:]
    ok = ~np.isnan(dd_lag)
    dd_lag, d = dd_lag[ok], d[ok]
    buckets = {"deep(<=-20%)": dd_lag <= -0.20,
               "mid(-20%~-5%)": (dd_lag > -0.20) & (dd_lag <= -0.05),
               "near(>-5%)": dd_lag > -0.05}
    tab = {}
    for k, msk in buckets.items():
        tab[k] = dict(n=int(msk.sum()), mean=float(d[msk].mean()),
                      se=float(d[msk].std(ddof=1) / np.sqrt(msk.sum())) if msk.sum() > 1 else float("nan"),
                      share=float(msk.mean()))
    out["buckets"] = tab
    out["total_gap"] = float(d.sum())
    out["gap_per_year"] = float(d.mean() * 12.0)
    # 항등식
    out["identity"] = float(abs(d.mean() * len(d) - d.sum()))
    # 민감도
    sens = {}
    for th in (-0.10, -0.30):
        st = np.concatenate(([np.nan], D["dd"]))[:len(D["d"])][SPAN:]
        okk = ~np.isnan(st)
        dt, stt = D["d"][SPAN:][okk], st[okk]
        sens["deep%+.2f" % th] = float(dt[stt <= th].mean() - dt[stt > NEAR].mean())
    for c in (0.25, 0.50):
        Dc = load(cost=c)
        Rc = stat(Dc["d"], Dc["dd"], start=SPAN, reps=600, seed=SEED + 201)
        sens["cost%.2fbp" % (c * 10)] = dict(f=Rc["f"], p=Rc["p"])
    for bl in (36, 60):
        Rb = stat(D["d"], D["dd"], start=SPAN, block=bl, reps=600, seed=SEED + 202)
        sens["block%d" % bl] = dict(f=Rb["f"], p=Rb["p"])
    # 1929-33 제외
    mm = np.array([int(m) for m in D["month"]])
    keep = ~((mm >= P.mk("1929-01")) & (mm <= P.mk("1933-12")))
    mask_nan = np.where(keep, 0.0, np.nan)
    d2 = D["d"] + mask_nan * 0.0
    R2 = stat(np.where(keep, D["d"], np.nan), D["dd"], start=SPAN, reps=600, seed=SEED + 203)
    sens["no1929_33"] = dict(f=R2["f"], p=R2["p"])
    R3 = stat(np.where(mm >= P.mk("1950-01"), D["d"], np.nan), D["dd"], start=max(SPAN, int(np.argmax(mm >= P.mk("1950-01")))), reps=600, seed=SEED + 204)
    sens["post1950"] = dict(f=R3["f"], p=R3["p"])
    out["sens"] = sens
    # 청산 월만: w가 1->0으로 바뀐 달의 다음달 회피 손실
    w = D["w"][SPAN:]
    ddv = np.concatenate(([np.nan], D["dd"]))[:len(D["d"])][SPAN:][ok]
    x = D["x"][SPAN:][ok]
    exits = np.zeros(len(w), dtype=bool)
    exits[1:] = (w[1:] < w[:-1])
    ex_ret = -(x - KMON)
    out["exits"] = dict(n=int(exits.sum()),
                        deep_mean=float(ex_ret[exits & (ddv <= -0.20)].mean()) if (exits & (ddv <= -0.20)).sum() else None,
                        n_deep=int((exits & (ddv <= -0.20)).sum()),
                        near_mean=float(ex_ret[exits & (ddv > -0.05)].mean()) if (exits & (ddv > -0.05)).sum() else None,
                        n_near=int((exits & (ddv > -0.05)).sum()))
    out["selfcheck_repro"] = selfcheck_repro(D)
    out["fp"] = fp_check(D)
    out["R_det"] = stat(D["d"], D["dd"], start=SPAN)["f"]
    judged = judge(R, H1["f"], H2["f"], out["selfcheck_repro"], out["fp"])
    out["verdict"] = judged
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(json.dumps({k: out[k] for k in ("main", "half1", "half2", "months", "buckets",
                                          "total_gap", "gap_per_year", "identity", "sens",
                                          "exits", "selfcheck_repro", "verdict")},
                     ensure_ascii=False, indent=1))
    print("fp", out["fp"]["fp"], "det", out["R_det"])


def judge(R, f1, f2, repro, fp):
    A = abs(R["f"]) >= DELTA
    B = R["p"] < 0.025
    C = (f1 > 0 and f2 > 0) if R["f"] > 0 else (f1 < 0 and f2 < 0)
    Dk = R["mde"] <= DELTA
    repro_ok = abs(repro["sr_rule"] - 0.8587) < 5e-4 and abs(repro["f_shift"] - 0.2892) < 5e-4
    fp_ok = 0.01 <= fp["fp"] <= 0.08
    if A and B and C and Dk:
        lab = "정보 있음"
    elif A and B and C:
        lab = "정보 있음(판별 불가)"
    elif A:
        lab = "미확정"
    else:
        lab = "정보 없음"
    if not fp_ok:
        lab = lab + " · 자기검정 실패(위양성 " + "%.3f" % fp["fp"] + ")"
    return dict(A=A, B=B, C=C, D=Dk, label=lab, direction=("방어형(깊은 낙폭 몰림)" if R["f"] > 0 else "고점 근처 몰림"),
                repro_ok=repro_ok, repro=f"{repro['sr_rule']:.6f}/{repro['f_shift']:+.6f}", fp_ok=fp_ok)


if __name__ == "__main__":
    main()
