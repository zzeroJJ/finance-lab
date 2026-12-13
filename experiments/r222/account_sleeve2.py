"""r222: 팩터 슬리브 7단계 — 60/40 계좌의 주식 다리 20%p를 모멘텀·가치로 옮긴 계좌 대 기준 60/40 (정정 달력·내부 비용 연 0.50%).

사전등록 projects/recession/prereg.md ## r218.
e      = 0.40*(x-rf) + 0.20*F + 0.40*(b-rf) - 0.001*|dw| - (0.005/12)*0.20
e_0    = 0.60*(x-rf) + 0.40*(b-rf) - 0.001*|dw|
f      = SR_ex(슬리브) - SR_ex(기준)
판정: A 두 행 f>0, B p_boot<.025(Holm m=2), C 반쪽 둘 다>0, D MDE80<=0.10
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
import bond_leg as B  # noqa: E402

COST = 0.10
INT_COST = 0.005
BLOCK = 120
REPS = 2000
Z80 = 2.8016
DELTA = 0.10
START = "1962-01"
ROWS = {"R1": dict(fac="Mom", seed=222100), "R2": dict(fac="HML", seed=222110)}
B0 = (0.60, 0.0, 0.40)
SLV = (0.40, 0.20, 0.40)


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
            by_m.setdefault(ymd_key(c[0]), []).append(v)
    out = {}
    for k, vals in by_m.items():
        p = 1.0
        for v in vals:
            p *= 1.0 + v / 100.0
        out[k] = 100.0 * (p - 1.0)
    return out


def account(w, fac, cost=COST, int_cost=INT_COST):
    """목표 비중 w=(시장, 팩터, 국채), 매월 말 복원. 총수익 rp(%p/월)와 초과수익 e, 회전."""
    wm0, wf0, wb0 = w
    n = len(MON)
    rp = np.empty(n)
    turn = np.empty(n)
    wm, wf, wb = wm0, wf0, wb0
    for i in range(n):
        rp[i] = wm * X[i] + wf * (fac[i] + RF[i]) + wb * BOND[i]
        d = 1.0 + rp[i] / 100.0
        wm = wm * (1.0 + X[i] / 100.0) / d
        wf = wf * (1.0 + (fac[i] + RF[i]) / 100.0) / d
        wb = wb * (1.0 + BOND[i] / 100.0) / d
        dw = abs(wm - wm0) + abs(wf - wf0) + abs(wb - wb0)
        turn[i] = dw
        rp[i] -= cost / 100.0 * dw
        rp[i] -= (int_cost / 12.0) * wf0
        wm, wf, wb = wm0, wf0, wb0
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
    Bc = ev["p"] < .025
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


def hac_ratio(x, L=12):
    x = x - x.mean()
    n = len(x)
    g0 = float((x * x).sum() / n)
    s = g0
    for k in range(1, L + 1):
        gk = float((x[k:] * x[:-k]).sum() / n)
        s += 2.0 * (1.0 - k / (L + 1.0)) * gk
    return float(np.sqrt(max(s, 0.0) / n) / np.sqrt(g0 / n))


MON = X = RF = BOND = None


def main():
    global MON, X, RF, BOND
    s = P.us()
    xmap = {int(m): float(v) for m, v in zip(s["month"], s["x"])}
    rfmap = {int(m): float(v) for m, v in zip(s["month"], s["cash"])}
    yy = B.dgs10_monthly()
    bmap = {}
    for m in xmap:
        if m in yy and m + 1 in yy:
            bmap[m] = float(B.bond_ret(yy[m], yy[m + 1]))
    dmm = daily_monthly(os.path.join(RAW, "ff_momentum_daily.csv"), "Mom")
    dmh = daily_monthly(os.path.join(RAW, "ff_factors_daily.csv"), "HML")
    start = P.mk(START + "-01") if False else (1962 * 12 + 0)

    end = 2026 * 12 + 8
    months = sorted(m for m in xmap if start <= m <= end and m in bmap and m in dmm and m in dmh)
    MON = np.array(months)
    X = np.array([xmap[m] for m in months])
    RF = np.array([rfmap[m] for m in months])
    BOND = np.array([bmap[m] for m in months])
    mom = np.array([dmm[m] for m in months])
    hml = np.array([dmh[m] for m in months])

    rp0, e0, turn0 = account(B0, mom)
    arms = {k: account(SLV, mom if ROWS[k]["fac"] == "Mom" else hml) for k in ROWS}

    out = {"prereg": "bd507f0a", "window": [P.ym(months[0]), P.ym(months[-1])],
           "n_months": int(len(months)), "delta_star": DELTA, "cost_bp": COST,
           "b0_weights": list(B0), "sleeve_weights": list(SLV), "rows": {}, "sens": {}, "selfcheck": {}}

    boots = {}
    for key, cfg in ROWS.items():
        rp_b, e_b, turn_b = arms[key]
        ev, boot = evaluate(e_b, e0, cfg["seed"])
        boots[key] = boot
        ev.update(fac=cfg["fac"], cagr=float(P.cagr(rp_b)), mdd=float(P.mdd(rp_b)),
                  cagr_base=float(P.cagr(rp0)), mdd_base=float(P.mdd(rp0)),
                  turn_ann=float(turn_b.mean() * 12.0), turn_ann_base=float(turn0.mean() * 12.0),
                  p_holm=float(min(1.0, ev["p"] * 2)),
                  ci95=[float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))],
                  rho1=rho1(e_b), rho1_base=rho1(e0), hac=hac_ratio(e_b),
                  b0_sr_ex=float(sr_ex(e0)))
        v, fl = verdict(ev)
        ev["verdict"], ev["flags"] = v, fl
        out["rows"][key] = ev
        print(key, cfg["fac"], "f %.4f p %.4f mde %.4f halves %.4f %.4f" % (
            ev["f"], ev["p"], ev["mde80"], ev["half1"], ev["half2"]), v)

    cr = float(np.corrcoef(boots["R1"], boots["R2"])[0, 1])
    out["selfcheck"]["boot_f_corr"] = cr
    out["selfcheck"]["ess"] = float(2.0 / (1.0 + cr))
    out["selfcheck"]["dsr_used"] = False

    sens = {}
    for wid in (0.10, 0.30):
        w = (0.60 - wid, wid, 0.40)
        _, e, _ = account(w, mom if True else mom)
        sens["w%02d_mom" % round(wid * 100)] = {"f": sr_ex(e) - sr_ex(e0)}
        _, e, _ = account(w, hml)
        sens["w%02d_hml" % round(wid * 100)] = {"f": sr_ex(e) - sr_ex(e0)}
    _, e, _ = account((0.40, 0.10, 0.40), mom)  # 자리표시, 아래에서 혼합 재계산
    mix = account((0.40, 0.10, 0.40), mom)
    half_mix = np.empty(len(MON))
    # 10/10 혼합은 두 팔을 따로 들고 있어야 하므로 아래 전용 루프 사용
    wm0, wmo0, wh0, wb0 = 0.40, 0.10, 0.10, 0.40
    wm, wmo, wh, wb = wm0, wmo0, wh0, wb0
    mrp = np.empty(len(MON))
    for i in range(len(MON)):
        mrp[i] = wm * X[i] + wmo * (mom[i] + RF[i]) + wh * (hml[i] + RF[i]) + wb * BOND[i]
        d = 1.0 + mrp[i] / 100.0
        wm = wm * (1.0 + X[i] / 100.0) / d
        wmo = wmo * (1.0 + (mom[i] + RF[i]) / 100.0) / d
        wh = wh * (1.0 + (hml[i] + RF[i]) / 100.0) / d
        wb = wb * (1.0 + BOND[i] / 100.0) / d
        dw = abs(wm - wm0) + abs(wmo - wmo0) + abs(wh - wh0) + abs(wb - wb0)
        mrp[i] -= COST / 100.0 * dw
        wm, wmo, wh, wb = wm0, wmo0, wh0, wb0
    half_mix = mrp - RF
    sens["split10_10"] = {"f": sr_ex(half_mix) - sr_ex(e0), "sr_ex": sr_ex(half_mix)}
    for ic in (0.0, 0.0015, 0.0100):
        _, eM, _ = account(SLV, mom, int_cost=ic)
        _, eH, _ = account(SLV, hml, int_cost=ic)
        sens["int%.2f%%" % (ic * 100)] = {"f_mom": sr_ex(eM) - sr_ex(e0), "f_hml": sr_ex(eH) - sr_ex(e0)}
    for c in (0.0, 0.25, 0.50):
        _, eM, _ = account(SLV, mom, cost=c)
        _, eH, _ = account(SLV, hml, cost=c)
        _, e0c, _ = account(B0, mom, cost=c)
        sens["cost%.2f" % c] = {"f_mom": sr_ex(eM) - sr_ex(e0c), "f_hml": sr_ex(eH) - sr_ex(e0c)}
    for y0 in (1990, 2000):
        k = months.index(y0 * 12)
        sens["from%d" % y0] = {"f_mom": sr_ex(arms["R1"][1][k:]) - sr_ex(e0[k:]),
                               "f_hml": sr_ex(arms["R2"][1][k:]) - sr_ex(e0[k:])}
    keep = ~np.array([(m in (2008 * 12 + 8, 2008 * 12 + 9)) for m in months])
    sens["no2008_09_10"] = {"f_mom": sr_ex(arms["R1"][1][keep]) - sr_ex(e0[keep]),
                            "f_hml": sr_ex(arms["R2"][1][keep]) - sr_ex(e0[keep])}
    for key in ("R1", "R2"):
        fac = mom if key == "R1" else hml
        sh = []
        for sft in range(20, 60):
            _, e, _ = account(SLV, np.roll(fac, sft))
            sh.append(sr_ex(e) - sr_ex(e0))
        sh = np.array(sh)
        sens["placebo_" + key] = {"mean": float(sh.mean()), "sd": float(sh.std(ddof=1)),
                                  "pctile": float((sh < out["rows"][key]["f"]).mean()),
                                  "note": "순환 이동은 팩터 평균을 보존해 무정보"}
    out["sens"] = sens

    # 자기검정
    _, e_zero, _ = account((0.60, 0.0, 0.40), mom)
    out["selfcheck"]["identity_zero"] = float(sr_ex(e_zero) - sr_ex(e0))
    _, e_mkt, _ = account(SLV, X - RF, cost=0.0, int_cost=0.0)
    _, e_b0, _ = account(B0, X - RF, cost=0.0, int_cost=0.0)
    out["selfcheck"]["identity_market_fac"] = float(sr_ex(e_mkt) - sr_ex(e_b0))
    out["selfcheck"]["repro_r204_b0"] = float(sr_ex(e0) - 0.5012675)
    out["selfcheck"]["repro_r204_b0_cagr"] = float(P.cagr(rp0))
    out["selfcheck"]["corr_mkt_mom_hml"] = [
        [round(float(v), 4) for v in row] for row in
        np.corrcoef(np.vstack([X[1:], mom[1:], hml[1:]]))]
    out["selfcheck"]["sample_head"] = [[P.ym(m), round(float(x), 6)] for m, x in zip(months[:3], X[:3])]
    out["selfcheck"]["sample_tail"] = [[P.ym(m), round(float(x), 6)] for m, x in zip(months[-3:], X[-3:])]
    out["data_hashes"] = {n: hashlib.md5(open(os.path.join(RAW, f), "rb").read()).hexdigest()
                          for n, f in (("ff_factors_daily", "ff_factors_daily.csv"),
                                       ("ff_momentum_daily", "ff_momentum_daily.csv"),
                                       ("DGS10", "DGS10.csv"))}
    os.makedirs(OUT, exist_ok=True)
    js = json.dumps(out, indent=1, ensure_ascii=False, default=float)
    open(os.path.join(OUT, "result.json"), "w", encoding="utf-8").write(js)
    print("md5", hashlib.md5(js.encode("utf-8")).hexdigest())
    print("ESS %.4f corr %.4f" % (out["selfcheck"]["ess"], cr))
    print("B0 SR_ex %.7f CAGR %.4f MDD %.2f n %d %s~%s" % (
        sr_ex(e0), P.cagr(rp0), P.mdd(rp0), len(months), P.ym(months[0]), P.ym(months[-1])))
    print("sens", json.dumps(sens, ensure_ascii=False, default=float))


if __name__ == "__main__":
    main()
