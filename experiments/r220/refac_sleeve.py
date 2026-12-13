"""r220: 팩터 슬리브 5단계(달력 정정) — 정정 달력 + 팩터 내부 비용 연 0.50%.

사전등록 projects/recession/prereg.md ## r220.
e = 0.80*(x-rf) + 0.20*F - 0.001*|dw| - (0.005/12)*0.20
f = SR_ex(슬리브) - SR_ex(B0, 시장 100%)
판정: A 두 행 f>0, B p_boot<.025(Holm m=2), C 반쪽 둘 다>0, D MDE80<=0.10

달력 정정: 일별 날짜 YYYYMMDD 를 YYYY*12+(M-1) 로 직접 파싱한다
(r216~r218 은 P.mk 로 읽어 달력이 어긋났다, r219 §8 사후 기록).
"""
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # experiments/r220 -> repo root
RAW = os.path.join(ROOT, "data", "raw")
OUT = HERE
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))
import projx as P  # noqa: E402

COST = 0.10          # 편도 10bp
INT_COST = 0.005     # 팩터 내부 비용 연 0.50 (=0.005)
BLOCK = 120
REPS = 2000
Z80 = 2.8016
DELTA = 0.10
START = 1927 * 12 + 0     # 1927-01
ROWS = {
    "R1": dict(fac="Mom", wf=0.2, seed=220100),
    "R2": dict(fac="HML", wf=0.2, seed=220110),
}


def sr_ex(e):
    s = e.std(ddof=1)
    return float(np.sqrt(12.0) * e.mean() / s) if s else 0.0


def ymd_key(d):
    """YYYYMMDD 또는 YYYY-MM-DD -> YYYY*12+(M-1)."""
    d = d.strip()
    if "-" in d:
        y, m = d.split("-")[:2]
        return int(y) * 12 + int(m) - 1
    return int(d[:4]) * 12 + int(d[4:6]) - 1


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
            if len(c) <= ci:
                continue
            try:
                v = float(c[ci])
            except ValueError:
                continue
            if v in (-99.99, -999.0):
                continue
            by_m.setdefault(ymd_key(c[0]), []).append(v)
    out = {}
    for k, vals in by_m.items():
        p = 1.0
        for v in vals:
            p *= 1.0 + v / 100.0
        out[k] = 100.0 * (p - 1.0)
    return out


def account(wf, fac, cost=COST, int_cost=INT_COST):
    """목표 비중 (1-wf) 시장 + wf 팩터, 매월 말 복원. 총수익과 초과수익."""
    wm = 1.0 - wf
    rp = np.empty(len(fac))
    turn = np.empty(len(fac))
    w_m = wm
    w_f = wf
    for i in range(len(fac)):
        rp[i] = w_m * X[i] + w_f * (fac[i] + RF[i])
        w_m = w_m * (1.0 + X[i] / 100.0) / (1.0 + rp[i] / 100.0)
        w_f = 1.0 - w_m
        dw = abs(w_m - wm) + abs(w_f - wf)
        turn[i] = dw
        rp[i] -= cost / 100.0 * dw
        rp[i] -= (int_cost / 12.0) * wf
        w_m, w_f = wm, wf
    e = rp - RF
    return rp, e, turn


def cboot(er, eb, block=BLOCK, reps=REPS, seed=0):
    n = len(er)
    nb = n // block
    rng = np.random.default_rng(seed)
    out = np.empty(reps)
    for j in range(reps):
        st = rng.integers(0, n, nb)
        idx = (st[:, None] + np.arange(block)[None, :]) % n
        idx = idx.ravel()
        out[j] = sr_ex(er[idx]) - sr_ex(eb[idx])
    return out


def evaluate(er, eb, seed):
    f = sr_ex(er) - sr_ex(eb)
    out = cboot(er, eb, seed=seed)
    se = float(out.std(ddof=1))
    h = len(er) // 2
    return dict(n=int(len(er)), f=f, p=float((out <= 0.0).mean()), se=se, mde80=Z80 * se,
                sr_ex=float(sr_ex(er)), sr_ex_b0=float(sr_ex(eb)),
                half1=sr_ex(er[:h]) - sr_ex(eb[:h]), half2=sr_ex(er[h:]) - sr_ex(eb[h:])), out


def verdict(ev):
    A = ev["f"] > 0
    B = ev["p"] < .025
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


MONTHS = None
X = None
RF = None


def main():
    global MONTHS, X, RF
    s = P.us()
    mk = list(s["month"])
    xmap = {int(m): float(v) for m, v in zip(s["month"], s["x"])}
    rfmap = {int(m): float(v) for m, v in zip(s["month"], s["cash"])}
    mom = daily_monthly(os.path.join(RAW, "ff_momentum_daily.csv"), "Mom")
    hml = daily_monthly(os.path.join(RAW, "ff_factors_daily.csv"), "HML")

    months = sorted(m for m in mk if m >= START and m in xmap and m in mom and m in hml)
    MONTHS = np.array(months)
    X = np.array([xmap[m] for m in months])
    RF = np.array([rfmap[m] for m in months])
    e0 = X - RF
    # 기준 계좌 B0 (시장 100%, 편도 10bp)
    w = 1.0
    rp0 = np.empty(len(X))
    for i in range(len(X)):
        rp0[i] = w * X[i]
        w = w * (1.0 + X[i] / 100.0) / (1.0 + rp0[i] / 100.0)
        rp0[i] -= COST / 100.0 * abs(w - 1.0)
        w = 1.0
    e0 = rp0 - RF

    out = {"prereg": "r220(사전등록 커밋)", "window": [P.ym(months[0]), P.ym(months[-1])],
           "n_months": int(len(months)), "delta_star": DELTA, "cost_bp": COST,
           "int_cost_annual": INT_COST, "rows": {}, "sens": {}, "selfcheck": {}}

    builds = {}
    for key, cfg in ROWS.items():
        fac = np.array([mom[m] if cfg["fac"] == "Mom" else hml[m] for m in months])
        rp, e, turn = account(cfg["wf"], fac)
        builds[key] = (rp, e, turn, fac)
        ev, boot = evaluate(e, e0, cfg["seed"])
        ev.update(fac=cfg["fac"], wf=cfg["wf"], cagr=float(P.cagr(rp)), mdd=float(P.mdd(rp)),
                  cagr_b0=float(P.cagr(rp0)), mdd_b0=float(P.mdd(rp0)),
                  turn_ann=float(turn.mean() * 12.0), p_holm=float(min(1.0, ev["p"] * 2)),
                  sd_boot=ev["se"], ci95=[float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))],
                  rho1=rho1(e), hac=hac_ratio(e), rho1_b0=rho1(e0), sr_ex_b0_raw=float(sr_ex(e0)))
        v, flags = verdict(ev)
        ev["verdict"] = v
        ev["flags"] = flags
        out["rows"][key] = ev
        print(key, cfg["fac"], "f %.4f p %.4f mde %.4f halves %.4f %.4f sr %.4f" % (
            ev["f"], ev["p"], ev["mde80"], ev["half1"], ev["half2"], ev["sr_ex"]), v)

    # 민감도 (등급 제외)
    for key, cfg in ROWS.items():
        rp, e, turn, fac = builds[key]
        d = {}
        for w_ in (0.1, 0.3):
            _, e2, _ = account(w_, fac)
            d["w%.1f" % w_] = sr_ex(e2) - sr_ex(e0)
        for c in (0.0, 0.25, 0.50):
            _, e2, _ = account(cfg["wf"], fac, cost=c)
            d["cost%.2f" % c] = sr_ex(e2) - sr_ex(e0)
        for ic in (0.0, 0.0015, 0.010):
            _, e2, _ = account(cfg["wf"], fac, int_cost=ic)
            d["int%.4f" % ic] = sr_ex(e2) - sr_ex(e0)
        for st in (1950 * 12, 1990 * 12):
            k = months.index(st)
            d["from%d" % (st // 12)] = sr_ex(e[k:]) - sr_ex(e0[k:])
        keep = ~np.array([1929 * 12 + 0 <= m <= 1933 * 12 + 11 for m in months])
        d["no1929_33"] = sr_ex(e[keep]) - sr_ex(e0[keep])
        sh = []
        for sft in range(20, 20 + 40):
            f2 = np.roll(fac, sft)
            _, e2, _ = account(cfg["wf"], f2)
            sh.append(sr_ex(e2) - sr_ex(e0))
        sh = np.array(sh)
        d["placebo_mean"] = float(sh.mean())
        d["placebo_sd"] = float(sh.std(ddof=1))
        d["placebo_pctile"] = float((sh < out["rows"][key]["f"]).mean())
        d["placebo_pos"] = float((sh > 0).mean())
        out["sens"][key] = d

    # 자기검정
    fac1 = builds["R1"][3]
    _, e_zero, _ = account(0.0, fac1)
    out["selfcheck"]["identity_zero_sleeve"] = float(sr_ex(e_zero) - sr_ex(e0))
    _, e_full, _ = account(1.0, fac1, cost=0.0, int_cost=0.0)
    out["selfcheck"]["identity_full_sleeve_noCost"] = float(sr_ex(e_full) - sr_ex(fac1))
    # 달력 검사
    out["selfcheck"]["calendar_n"] = int(len(months))
    out["selfcheck"]["calendar_head"] = [P.ym(months[0]), P.ym(months[1])]
    out["selfcheck"]["calendar_tail"] = [P.ym(months[-1])]
    out["selfcheck"]["calendar_consecutive"] = bool(
        all(months[i + 1] - months[i] == 1 for i in range(len(months) - 1)))
    out["selfcheck"]["calendar_1926_out"] = [P.ym(1926 * 12 + 11), P.ym(1926 * 12 + 12)]
    out["selfcheck"]["b0_sr_ex"] = float(sr_ex(e0))
    out["selfcheck"]["b0_cagr"] = float(P.cagr(rp0))
    out["selfcheck"]["b0_mdd"] = float(P.mdd(rp0))
    out["selfcheck"]["b0_sr_ex_nocost"] = float(sr_ex(X - RF))
    corr = np.corrcoef(np.vstack([X[1:], fac1[1:], builds["R2"][3][1:]]))
    out["selfcheck"]["corr_mkt_mom_hml"] = [[round(float(v), 4) for v in row] for row in corr]
    out["selfcheck"]["sr_ex_mom_alone"] = float(sr_ex(fac1))
    out["selfcheck"]["sr_ex_hml_alone"] = float(sr_ex(builds["R2"][3]))
    out["data_hashes"] = {n: hashlib.md5(open(os.path.join(RAW, f), "rb").read()).hexdigest()
                          for n, f in (("ff_factors_daily", "ff_factors_daily.csv"),
                                       ("ff_momentum_daily", "ff_momentum_daily.csv"),
                                       ("tb3ms_fred", "tb3ms_fred.csv"))}
    os.makedirs(OUT, exist_ok=True)
    js = json.dumps(out, indent=1, ensure_ascii=False, default=float)
    open(os.path.join(OUT, "result.json"), "w", encoding="utf-8").write(js)
    print("md5", hashlib.md5(js.encode("utf-8")).hexdigest())
    print("B0 SR_ex %.4f CAGR %.3f MDD %.2f  n %d  %s~%s" % (
        sr_ex(e0), P.cagr(rp0), P.mdd(rp0), len(months), P.ym(months[0]), P.ym(months[-1])))


if __name__ == "__main__":
    main()
