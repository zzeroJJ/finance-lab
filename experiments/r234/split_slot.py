"""r234: 팩터 슬리브 18단계(구현 혼합) — 청산 계좌 20% 팩터 슬롯을 모멘텀 롱숏 10% +
롱온리 산업 모멘텀 10%로 반씩 나누고 가치(HML) 20%를 유지하면, 롱숏 모멘텀 20% + 가치 20%(r230)보다
초과 샤프가 높은가.

사전등록 projects/recession/prereg.md ## r234.
기준 B : r = 0.60*w*x + 0.20*(Mom+rf) + 0.20*(HML+rf) + (1-0.60w-0.40)*rf
             - 0.001*sum|dw| - (0.005/12)*(0.20+0.20)
결합 S : r = 0.60*w*x + 0.10*(Mom+rf) + 0.10*ILM10 + 0.20*(HML+rf) + (1-0.60w-0.40)*rf
             - 0.001*sum|dw| - (0.005/12)*(0.10+0.20)
f      = SR_ex(S) - SR_ex(B), 1927-12~2026-09, 1,186개월, 창 끝 2026-09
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
START = 1927 * 12 + 11
END = 2026 * 12 + 8
IND = os.path.join(RAW, "french_49_industry_monthly.csv")
FFD = os.path.join(RAW, "ff_factors_daily.csv")
FFM = os.path.join(RAW, "ff_momentum_daily.csv")


def sr_ex(e):
    s = e.std(ddof=1)
    return float(np.sqrt(12.0) * e.mean() / s) if s else 0.0


def load_industry():
    with open(IND, encoding="utf-8") as fh:
        head = fh.readline().strip().split(",")
        names = head[1:]
        rows = {}
        for line in fh:
            c = line.strip().split(",")
            if len(c) < len(names) + 1 or "-" not in c[0]:
                continue
            y, m = c[0].split("-")[:2]
            key = int(y) * 12 + int(m) - 1
            vals = []
            for v in c[1:len(names) + 1]:
                try:
                    x = float(v.strip())
                except ValueError:
                    x = np.nan
                if x in (-99.99, -999.0):
                    x = np.nan
                vals.append(x)
            rows[key] = np.array(vals, dtype=float)
    return names, rows


def build_ilm(rows, keys, k, horizon=12):
    ilm = {}
    for m in keys:
        wkeys = [m - horizon + j for j in range(horizon)]
        if any(wk not in rows for wk in wkeys):
            continue
        Wm = np.array([rows[wk] for wk in wkeys])
        cum = np.prod(1.0 + Wm / 100.0, axis=0) - 1.0
        ok = ~np.isnan(cum)
        if ok.sum() < k:
            continue
        idx = np.argsort(-np.where(ok, cum, -np.inf))[:k]
        if m not in rows:
            continue
        r = rows[m][idx]
        good = ~np.isnan(r)
        if good.sum() == 0:
            continue
        ilm[m] = float(np.nanmean(r))
    return ilm


def ymd_key(d):
    d = d.strip().strip('"')
    if "-" in d:
        y, m = d.split("-")[:2]
        return int(y) * 12 + int(m) - 1
    if "/" in d:
        y, m = d.split("/")[:2]
        return int(y) * 12 + int(m) - 1
    return int(d[:4]) * 12 + int(d[4:6]) - 1


def daily_monthly(path, col):
    by_m, head, ci = {}, None, None
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            c = line.strip().split(",")
            if head is None:
                h = [x.strip().lower() for x in c]
                if col.lower() in h:
                    head, ci = c, h.index(col.lower())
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


def arm(X, RF, MO, IL, H, W, a, m, i, h, cost=COST, int_cost=INT_COST):
    """a: 시장 폭, m: 롱숏 모멘텀 폭, i: 롱온리 산업 모멘텀 폭, h: HML 폭."""
    n = len(X)
    rp = np.empty(n)
    turn = np.empty(n)
    wm, wmo, wi, wh = a * W[0], m, i, h
    wc = 1.0 - wm - wmo - wi - wh
    for j in range(n):
        tm, tmo, ti, th = a * W[j], m, i, h
        tc = 1.0 - tm - tmo - ti - th
        dw = abs(tm - wm) + abs(tmo - wmo) + abs(ti - wi) + abs(th - wh) + abs(tc - wc)
        rp[j] = (tm * X[j] + tmo * (MO[j] + RF[j]) + ti * IL[j] + th * (H[j] + RF[j])
                 + tc * RF[j] - cost / 100.0 * dw - (int_cost / 12.0) * (tmo + th))
        d = 1.0 + rp[j] / 100.0
        wm = tm * (1.0 + X[j] / 100.0) / d
        wmo = tmo * (1.0 + (MO[j] + RF[j]) / 100.0) / d
        wi = ti * (1.0 + IL[j] / 100.0) / d
        wh = th * (1.0 + (H[j] + RF[j]) / 100.0) / d
        wc = tc * (1.0 + RF[j] / 100.0) / d
        turn[j] = dw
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
                ci95=[float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))],
                half1=sr_ex(er[:h]) - sr_ex(eb[:h]), half2=sr_ex(er[h:]) - sr_ex(eb[h:]))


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


def stats(rp, e, tn):
    return dict(sr_ex=float(sr_ex(e)), cagr=float(P.cagr(rp)), mdd=float(P.mdd(rp)),
                vol=float(e.std(ddof=1) * np.sqrt(12.0)), turn_ann=float(tn.mean() * 12.0))


def main():
    s = P.us()
    mon0 = np.array([int(m) for m in s["month"]])
    x0 = np.array([float(v) for v in s["x"]])
    rf0 = np.array([float(v) for v in s["cash"]])
    w0 = M.weights_long(s, span=SPAN, delay=1)
    mom = daily_monthly(FFM, "Mom")
    hml = daily_monthly(FFD, "HML")
    names, rows = load_industry()

    keep = [i for i, m in enumerate(mon0) if START <= m <= END]
    MON0, X0, RF0, W0 = mon0[keep], x0[keep], rf0[keep], w0[keep]
    ilm10 = build_ilm(rows, list(MON0), 10)
    ilm5 = build_ilm(rows, list(MON0), 5)
    have = np.array([(m in ilm10) and (m in ilm5) and (m in mom) and (m in hml) for m in MON0])
    MON, X, RF, W = MON0[have], X0[have], RF0[have], W0[have]
    IL10 = np.array([ilm10[m] for m in MON])
    IL5 = np.array([ilm5[m] for m in MON])
    MO = np.array([mom[m] for m in MON])
    H = np.array([hml[m] for m in MON])

    B_ARM = dict(a=0.60, m=0.20, i=0.0, h=0.20)
    S_ARM = dict(a=0.60, m=0.10, i=0.10, h=0.20)

    rp_b, e_b, tn_b = arm(X, RF, MO, IL10, H, W, **B_ARM)
    rp_s, e_s, tn_s = arm(X, RF, MO, IL10, H, W, **S_ARM)
    ev = evaluate(e_s, e_b, 234000)
    v, fl = verdict(ev)
    ev.update(verdict=v, flags=fl, **stats(rp_s, e_s, tn_s),
              cagr_base=float(P.cagr(rp_b)), mdd_base=float(P.mdd(rp_b)))

    sens = {}
    # 반분 비율 민감도 (판정 밖)
    for mv in (0.05, 0.15):
        _, e, _ = arm(X, RF, MO, IL10, H, W, 0.60, mv, 0.20 - mv, 0.20)
        sens["split_m%.2f" % mv] = {"f": sr_ex(e) - sr_ex(e_b), "sr_ex": sr_ex(e)}
    # ILM k=5
    _, e_k5, _ = arm(X, RF, MO, IL5, H, W, 0.60, 0.10, 0.10, 0.20)
    sens["k5"] = {"f": sr_ex(e_k5) - sr_ex(e_b)}
    # r232 계좌(ILM 20% + 가치 20%) 같은 창
    rp_ilm, e_ilm, tn_ilm = arm(X, RF, MO, IL10, H, W, 0.60, 0.0, 0.20, 0.20)
    sens["ilm20_value20"] = {"f": sr_ex(e_ilm) - sr_ex(e_b), **stats(rp_ilm, e_ilm, tn_ilm)}
    # 청산 단독(r228 폭0 기준)
    rp_liq, e_liq, tn_liq = arm(X, RF, MO, IL10, H, W, 1.0, 0.0, 0.0, 0.0)
    sens["liquidation_only"] = stats(rp_liq, e_liq, tn_liq)
    # 모멘텀 단독(r223 계좌)
    rp_mom, e_mom, _ = arm(X, RF, MO, IL10, H, W, 0.80, 0.20, 0.0, 0.0)
    sens["mom20_only"] = {"sr_ex": sr_ex(e_mom), "f_vs_liq": sr_ex(e_mom) - sr_ex(e_liq)}
    # 비용·내부
    for c in (0.0, 0.25, 0.50):
        _, es, _ = arm(X, RF, MO, IL10, H, W, **dict(S_ARM, cost=c))
        _, eb2, _ = arm(X, RF, MO, IL10, H, W, **dict(B_ARM, cost=c))
        sens["cost%.2f" % c] = {"f": sr_ex(es) - sr_ex(eb2)}
    for ic in (0.0, 0.010, 0.020):
        _, es, _ = arm(X, RF, MO, IL10, H, W, **dict(S_ARM, int_cost=ic))
        _, eb2, _ = arm(X, RF, MO, IL10, H, W, **dict(B_ARM, int_cost=ic))
        sens["int%.2f" % ic] = {"f": sr_ex(es) - sr_ex(eb2)}
    # 하위 기간
    for y0 in (1950, 1990):
        k0 = int(np.searchsorted(MON, y0 * 12))
        sens["from%d" % y0] = {"f": sr_ex(e_s[k0:]) - sr_ex(e_b[k0:]),
                               "n": int(len(e_s) - k0)}
    keep33 = ~np.array([(1929 * 12 <= m <= 1933 * 12 + 11) for m in MON])
    sens["no1929_33"] = {"f": sr_ex(e_s[keep33]) - sr_ex(e_b[keep33]),
                         "n": int(keep33.sum())}
    sens["corr_mom_ilm"] = float(np.corrcoef(MO, IL10)[0, 1])
    sens["corr_mom_mkt"] = float(np.corrcoef(MO, X)[0, 1])
    sens["corr_ilm_mkt"] = float(np.corrcoef(IL10, X)[0, 1])
    sens["corr_arms_excess"] = float(np.corrcoef(e_s, e_b)[0, 1])
    sens["corr_arms_vs_ilmaccount"] = float(np.corrcoef(e_s, e_ilm)[0, 1])
    sens["gate_off_pct"] = float((W < 0.5).mean())
    sens["mom_mean_pct"] = float(MO.mean())
    sens["hml_mean_pct"] = float(H.mean())
    sens["ilm_mean_pct"] = float(IL10.mean())
    sens["ind_months"] = int(len(rows))

    sc = {}
    _, e1, _ = arm(X, RF, MO, IL10, H, W, **S_ARM)
    _, e2, _ = arm(X, RF, MO, IL10, H, W, **S_ARM)
    sc["identity_zero"] = float(sr_ex(e1) - sr_ex(e2))
    sc["repro_r230_r1_sr_ex"] = float(sr_ex(e_b))
    sc["repro_gap"] = float(sr_ex(e_b) - 0.7902964)
    ones = np.ones(len(MON))
    _, e_bh, _ = arm(X, RF, MO, IL10, H, ones, 1.0, 0.0, 0.0, 0.0)
    sc["buyhold_sr_ex"] = float(sr_ex(e_bh))
    sc["month_gap_max"] = int(np.max(np.diff(MON)))
    sc["n_months"] = int(len(MON))

    out = {"prereg": "PENDING", "window": [P.ym(int(MON[0])), P.ym(int(MON[-1]))],
           "n_months": int(len(MON)), "delta_star": DELTA, "cost_bp": COST, "span": SPAN,
           "int_cost": INT_COST, "arms": {"B": B_ARM, "S": S_ARM},
           "row": ev, "verdict": v, "flags": fl, "sens": sens, "selfcheck": sc,
           "data_hashes": {n: hashlib.md5(open(f, "rb").read()).hexdigest()
                           for n, f in (("ff_daily", FFD), ("ff_momentum_daily", FFM),
                                        ("industry49", IND))}}
    js = json.dumps(out, indent=1, ensure_ascii=False, default=float)
    open(os.path.join(HERE, "result.json"), "w", encoding="utf-8").write(js)
    print("창 %s~%s n %d 판정 %s %s" % (P.ym(int(MON[0])), P.ym(int(MON[-1])), len(MON), v, fl))
    print("f %.4f p %.4f mde %.4f halves %.4f %.4f SR %.4f 대 %.4f" % (
        ev["f"], ev["p"], ev["mde80"], ev["half1"], ev["half2"], ev["sr_ex"], ev["sr_ex_base"]))
    print("S CAGR %.3f MDD %.2f vol %.2f turn %.3f | B CAGR %.3f MDD %.2f turn %.3f" % (
        ev["cagr"], ev["mdd"], ev["vol"], ev["turn_ann"], ev["cagr_base"], ev["mdd_base"],
        float(tn_b.mean() * 12.0)))
    print("selfcheck", json.dumps(sc, ensure_ascii=False, default=float))
    print("md5", hashlib.md5(js.encode("utf-8")).hexdigest())


if __name__ == "__main__":
    main()
