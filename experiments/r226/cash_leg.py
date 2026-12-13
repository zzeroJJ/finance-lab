"""r226: 팩터 슬리브 11단계 — 이평선10 청산 계좌의 청산분(현금)을 모멘텀 팩터로 대체.

사전등록 projects/recession/prereg.md ## r226.
기준 B : r = w*x + (1-w)*rf - 0.001*sum|dw|
R1     : r = w*x + (1-w)*(Mom+rf) - 0.001*sum|dw| - (0.005/12)*(1-w)
R2     : r = w*x + 0.5*(1-w)*(Mom+rf) + 0.5*(1-w)*rf - 0.001*sum|dw| - (0.005/12)*0.5*(1-w)
w      : 월말 지수가 10개월 이평선 위면 1, 아래면 0 (신호 t, 수익 t+1)
f      = SR_ex(행) - SR_ex(B), 1927-12~2026-09, 1,186개월, 창 끝 2026-09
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
ROWS = {
    "R1": dict(k=1.0, seed=226100),
    "R2": dict(k=0.5, seed=226110),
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


def arm(X, RF, FAC, W, k, cost=COST, int_cost=INT_COST):
    """k=청산분 중 팩터로 옮기는 비율(0이면 현금 100%). 매월 말 목표 복원, 드리프트 반영 회전."""
    n = len(X)
    rp = np.empty(n)
    turn = np.empty(n)
    fw = np.empty(n)
    wm = float(W[0])
    wf = k * (1.0 - W[0])
    wc = 1.0 - wm - wf
    for i in range(n):
        tm = float(W[i])
        tf = k * (1.0 - W[i])
        tc = 1.0 - tm - tf
        dw = abs(tm - wm) + abs(tf - wf) + abs(tc - wc)
        rp[i] = (tm * X[i] + tf * (FAC[i] + RF[i]) + tc * RF[i]
                 - cost / 100.0 * dw - (int_cost / 12.0) * tf)
        d = 1.0 + rp[i] / 100.0
        wm = tm * (1.0 + X[i] / 100.0) / d
        wf = tf * (1.0 + (FAC[i] + RF[i]) / 100.0) / d
        wc = tc * (1.0 + RF[i] / 100.0) / d
        turn[i] = dw
        fw[i] = tf
    return rp, rp - RF, turn, fw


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


def verdict(ev, alpha):
    A = ev["f"] > 0
    Bc = ev["p"] < alpha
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


def main():
    s = P.us()
    mon0 = np.array([int(m) for m in s["month"]])
    x0 = np.array([float(v) for v in s["x"]])
    rf0 = np.array([float(v) for v in s["cash"]])
    w0 = M.weights_long(s, span=SPAN, delay=1)
    mm = daily_monthly(os.path.join(RAW, "ff_momentum_daily.csv"), "Mom")

    keep = [i for i, m in enumerate(mon0) if START <= m <= END and m in mm]
    MON = mon0[keep]
    X = x0[keep]
    RF = rf0[keep]
    FAC = np.array([mm[m] for m in MON])
    W = np.array([float(v) for v in w0[keep]])

    rp_b, e_b, turn_b, fw_b = arm(X, RF, FAC, W, 0.0)

    out = {"prereg": "TBD", "window": [P.ym(int(MON[0])), P.ym(int(MON[-1]))],
           "n_months": int(len(MON)), "delta_star": DELTA, "cost_bp": COST, "span": SPAN,
           "int_cost": INT_COST, "rows": {}, "sens": {}, "selfcheck": {}}

    boot_store = {}
    for rid, cfg in ROWS.items():
        rp, e, turn, fw = arm(X, RF, FAC, W, cfg["k"])
        ev, boot = evaluate(e, e_b, cfg["seed"])
        boot_store[rid] = boot
        v, fl = verdict(ev, .025)
        ev.update(verdict=v, flags=fl, cagr=float(P.cagr(rp)), mdd=float(P.mdd(rp)),
                  cagr_base=float(P.cagr(rp_b)), mdd_base=float(P.mdd(rp_b)),
                  turn_ann=float(turn.mean() * 12.0), turn_ann_base=float(turn_b.mean() * 12.0),
                  ci95=[float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))],
                  rho1=rho1(e), rho1_base=rho1(e_b), hac=hac_ratio(e),
                  exposure=float(W.mean()), factor_w_mean=float(fw.mean()),
                  factor_ret_mean=float((FAC + RF)[fw > 0].mean()) if (fw > 0).any() else 0.0,
                  cash_months=int((W < 0.5).sum()))
        out["rows"][rid] = ev
        print("%s f %.4f p %.4f mde %.4f halves %.4f %.4f SR %.4f 대 %.4f %s" % (
            rid, ev["f"], ev["p"], ev["mde80"], ev["half1"], ev["half2"],
            ev["sr_ex"], ev["sr_ex_base"], v))

    corr = float(np.corrcoef(boot_store["R1"], boot_store["R2"])[0, 1])
    out["boot_corr"] = corr
    out["ess"] = float(2.0 / (1.0 + corr))

    # 민감도 (판정 밖)
    sens = {}
    for k in (0.25, 0.75):
        _, e, _, _ = arm(X, RF, FAC, W, k)
        sens["k%.2f" % k] = {"f": sr_ex(e) - sr_ex(e_b)}
    for c in (0.0, 0.25, 0.50):
        _, e1, _, _ = arm(X, RF, FAC, W, 1.0, cost=c)
        _, e2, _, _ = arm(X, RF, FAC, W, 0.5, cost=c)
        _, eb2, _, _ = arm(X, RF, FAC, W, 0.0, cost=c)
        sens["cost%.2f" % c] = {"f": sr_ex(e1) - sr_ex(eb2), "f2": sr_ex(e2) - sr_ex(eb2)}
    for ic in (0.0, 0.0015, 0.0100):
        _, e1, _, _ = arm(X, RF, FAC, W, 1.0, int_cost=ic)
        _, e2, _, _ = arm(X, RF, FAC, W, 0.5, int_cost=ic)
        _, eb2, _, _ = arm(X, RF, FAC, W, 0.0, int_cost=ic)
        sens["int%.2f%%" % (ic * 100)] = {"f": sr_ex(e1) - sr_ex(eb2), "f2": sr_ex(e2) - sr_ex(eb2)}
    _, e_full, _, _ = arm(X, RF, FAC, W, 1.0)
    _, e_half, _, _ = arm(X, RF, FAC, W, 0.5)
    for y0 in (1950, 1990):
        kk = int(np.searchsorted(MON, y0 * 12))
        sens["from%d" % y0] = {"f": sr_ex(e_full[kk:]) - sr_ex(e_b[kk:]),
                               "f2": sr_ex(e_half[kk:]) - sr_ex(e_b[kk:])}
    keep33 = ~np.array([(1929 * 12 <= m <= 1933 * 12 + 11) for m in MON])
    sens["no1929_33"] = {"f": sr_ex(e_full[keep33]) - sr_ex(e_b[keep33]),
                         "f2": sr_ex(e_half[keep33]) - sr_ex(e_b[keep33])}
    # 위약: 이평선 신호를 20~59개월 순환 이동(평균 노출 보존, 시점 파괴)
    pl = []
    for sft in range(20, 60):
        Ws = np.roll(W, sft)
        rp_p, e_p, _, _ = arm(X, RF, FAC, Ws, 1.0)
        _, e_pb, _, _ = arm(X, RF, FAC, Ws, 0.0)
        pl.append(sr_ex(e_p) - sr_ex(e_pb))
    pl = np.array(pl)
    sens["placebo"] = {"mean": float(pl.mean()), "sd": float(pl.std(ddof=1)),
                       "pctile": float((pl < out["rows"]["R1"]["f"]).mean()),
                       "note": "신호 이동은 평균 노출을 보존, 시점만 파괴"}
    # 현금 유지 기간의 팩터 성과 서술
    cash = W < 0.5
    sens["cash_months"] = int(cash.sum())
    sens["cash_share"] = float(cash.mean())
    sens["fac_mean_cash"] = float((FAC + RF)[cash].mean())
    sens["fac_mean_inv"] = float((FAC + RF)[~cash].mean())
    sens["mkt_mean_cash"] = float(X[cash].mean())
    out["sens"] = sens

    # 매수보유 기준과 청산 단독 대 매수보유
    ones = np.ones(len(MON))
    _, e_bh, _, _ = arm(X, RF, FAC, ones, 0.0)
    out["sens"]["buyhold_sr_ex"] = float(sr_ex(e_bh))
    out["sens"]["ma_base_minus_bh"] = float(sr_ex(e_b) - sr_ex(e_bh))
    out["sens"]["r019_style_cagr"] = float(P.cagr(rp_b))

    # 자기검정
    out["selfcheck"]["identity_zero"] = float(sr_ex(e_b) - sr_ex(e_b))
    out["selfcheck"]["repro_r223_base_sr_ex"] = float(sr_ex(e_b))
    out["selfcheck"]["repro_r223_base_gap"] = float(sr_ex(e_b) - 0.5992)
    out["selfcheck"]["buyhold_sr_ex"] = float(sr_ex(e_bh))
    out["selfcheck"]["buyhold_gap"] = float(sr_ex(e_bh) - 0.440834)
    out["selfcheck"]["month_gap_max"] = int(np.max(np.diff(MON)))
    out["selfcheck"]["sample_head"] = [[P.ym(int(m)), round(float(x), 6), int(w)]
                                       for m, x, w in zip(MON[:3], X[:3], W[:3])]
    out["selfcheck"]["sample_tail"] = [[P.ym(int(m)), round(float(x), 6), int(w)]
                                       for m, x, w in zip(MON[-3:], X[-3:], W[-3:])]
    out["data_hashes"] = {n: hashlib.md5(open(os.path.join(RAW, f), "rb").read()).hexdigest()
                          for n, f in (("ff_factors_daily", "ff_factors_daily.csv"),
                                       ("ff_momentum_daily", "ff_momentum_daily.csv"))}

    os.makedirs(OUT, exist_ok=True)
    js = json.dumps(out, indent=1, ensure_ascii=False, default=float)
    open(os.path.join(OUT, "result.json"), "w", encoding="utf-8").write(js)
    print("md5", hashlib.md5(js.encode("utf-8")).hexdigest())
    print("창 %s~%s n %d 노출 %.4f 현금달 %d" % (P.ym(int(MON[0])), P.ym(int(MON[-1])),
                                              len(MON), W.mean(), sens["cash_months"]))
    print("B: SR_ex %.4f CAGR %.3f MDD %.2f | R1 SR_ex %.4f CAGR %.3f MDD %.2f | R2 %.4f %.3f %.2f" % (
        sr_ex(e_b), P.cagr(rp_b), P.mdd(rp_b), out["rows"]["R1"]["sr_ex"],
        out["rows"]["R1"]["cagr"], out["rows"]["R1"]["mdd"],
        out["rows"]["R2"]["sr_ex"], out["rows"]["R2"]["cagr"], out["rows"]["R2"]["mdd"]))
    print("ess", out["ess"], "boot_corr", corr)
    print("selfcheck", json.dumps(out["selfcheck"], ensure_ascii=False, default=float)[:500])
    print("sens", json.dumps(sens, ensure_ascii=False, default=float))


if __name__ == "__main__":
    main()
