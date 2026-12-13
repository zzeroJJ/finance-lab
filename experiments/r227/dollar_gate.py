"""r227: 달러 축(첫 시험) — 달러 지수가 자기 10개월 이평선 위인 달에 시장 노출 축소.

사전등록 projects/recession/prereg.md ## r227.
B  : r = x (시장 총수익 = Mkt-RF + RF)
R1 : r = w*x + (1-w)*rf - 0.001*|dw|
R2 : r = w2*x + (1-w2)*rf - 0.001*|dw2|, w2 = 0.5 + 0.5*w
w  : 월말 달러 지수가 10개월 이평선 이상이면 1, 아래면 0 (신호 t, 수익 t+1)
f  = SR_ex(행) - SR_ex(B), 1971-11~2026-09, 659개월, 창 끝 2026-09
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
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))
import projx as P  # noqa: E402
import ma_robust as M  # noqa: E402

COST = 0.10
BLOCK = 120
REPS = 2000
Z80 = 2.8016
DELTA = 0.10
SPAN = 10
START = 1971 * 12 + 10  # 1971-11
END = 2026 * 12 + 8     # 2026-09
ROWS = {"R1": dict(floor=0.0, seed=227100), "R2": dict(floor=0.5, seed=227110)}


def ymd_key(d):
    d = d.strip()
    if "-" in d:
        y, m = d.split("-")[:2]
        return int(y) * 12 + int(m) - 1
    return int(d[:4]) * 12 + int(d[4:6]) - 1


def dxy_monthly(path):
    by_m = {}
    with open(path, encoding="utf-8") as fh:
        head = None
        ci = None
        for line in fh:
            c = line.strip().split(",")
            if head is None:
                h = [x.strip().lower() for x in c]
                ci = h.index("close")
                head = h
                continue
            try:
                v = float(c[ci])
            except (ValueError, IndexError):
                continue
            if v <= 0:
                continue
            by_m[ymd_key(c[0])] = v  # 파일이 날짜 오름차순이라 마지막 값이 월말
    return by_m


def gate_from(DXY, MON, span):
    """월말 지수 대 자기 span개월 이평(그 달 포함). 관측이 모자라면 nan."""
    w = np.full(len(MON), np.nan)
    for i, m in enumerate(MON):
        vals = [DXY.get(m - k) for k in range(span)]
        if any(v is None for v in vals) or DXY.get(m) is None:
            continue
        ma = float(np.mean(vals))
        w[i] = 1.0 if DXY[m] >= ma else 0.0
    return w


def sr_ex(e):
    s = e.std(ddof=1)
    return float(np.sqrt(12.0) * e.mean() / s) if s else 0.0


def run(X, RF, W, floor, cost=COST):
    """게이트 W(0/1) -> 노출 floor + (1-floor)*W. 매월 말 목표 복원, 드리프트 반영 회전."""
    n = len(X)
    tgt = floor + (1.0 - floor) * W
    rp = np.empty(n)
    turn = np.empty(n)
    prev = float(tgt[0])
    for i in range(n):
        dw = abs(float(tgt[i]) - prev)
        rp[i] = tgt[i] * X[i] + (1.0 - tgt[i]) * RF[i] - cost / 100.0 * dw
        d = 1.0 + rp[i] / 100.0
        prev = tgt[i] * (1.0 + X[i] / 100.0) / d if d else tgt[i]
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


def main():
    s = P.us()
    mon0 = np.array([int(m) for m in s["month"]])
    x0 = np.array([float(v) for v in s["x"]])
    rf0 = np.array([float(v) for v in s["cash"]])
    DXY = dxy_monthly(os.path.join(RAW, "dxy_yahoo_1d.csv"))

    W0 = gate_from(DXY, mon0, SPAN)
    keep = [i for i, m in enumerate(mon0) if START <= m <= END and not np.isnan(W0[i])]
    MON = mon0[keep]
    X = x0[keep]
    RF = rf0[keep]
    W = W0[keep]

    rp_b, e_b, turn_b = run(X, RF, np.ones(len(MON)), 0.0)
    rp_bh = rp_b
    out = {"prereg": "TBD", "window": [P.ym(int(MON[0])), P.ym(int(MON[-1]))],
           "n_months": int(len(MON)), "delta_star": DELTA, "cost_bp": COST, "span": SPAN,
           "rows": {}, "sens": {}, "selfcheck": {}}

    boots = {}
    for rid, cfg in ROWS.items():
        rp, e, turn = run(X, RF, W, cfg["floor"])
        ev, boot = evaluate(e, e_b, cfg["seed"])
        boots[rid] = boot
        v, fl = verdict(ev, .025)
        ev.update(verdict=v, flags=fl, cagr=float(P.cagr(rp)), mdd=float(P.mdd(rp)),
                  cagr_base=float(P.cagr(rp_b)), mdd_base=float(P.mdd(rp_b)),
                  turn_ann=float(turn.mean() * 12.0), turn_ann_base=float(turn_b.mean() * 12.0),
                  ci95=[float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))],
                  exposure=float((cfg["floor"] + (1 - cfg["floor"]) * W).mean()),
                  gate_off_share=float((W < 0.5).mean()))
        out["rows"][rid] = ev
        print("%s f %+.4f p %.4f mde %.4f halves %+.4f %+.4f SR %.4f 대 %.4f %s" % (
            rid, ev["f"], ev["p"], ev["mde80"], ev["half1"], ev["half2"],
            ev["sr_ex"], ev["sr_ex_base"], v))

    corr = float(np.corrcoef(boots["R1"], boots["R2"])[0, 1])
    out["boot_corr"] = corr
    out["ess"] = float(2.0 / (1.0 + corr))

    sens = {}
    for sp in (6, 12):
        Ws0 = gate_from(DXY, mon0, sp)
        kk = [i for i, m in enumerate(mon0) if START <= m <= END and not np.isnan(Ws0[i])]
        if len(kk) != len(keep):
            sens["span%d_note" % sp] = "창이 달라져 %d개월" % len(kk)
            continue
        Ws = Ws0[keep]
        _, e1, _ = run(X, RF, Ws, 0.0)
        _, e2, _ = run(X, RF, Ws, 0.5)
        sens["span%d" % sp] = {"f": sr_ex(e1) - sr_ex(e_b), "f2": sr_ex(e2) - sr_ex(e_b)}
    for c in (0.0, 0.25, 0.50):
        _, e1, _ = run(X, RF, W, 0.0, cost=c)
        _, e2, _ = run(X, RF, W, 0.5, cost=c)
        _, eb, _ = run(X, RF, np.ones(len(MON)), 0.0, cost=c)
        sens["cost%.2f" % c] = {"f": sr_ex(e1) - sr_ex(eb), "f2": sr_ex(e2) - sr_ex(eb)}
    _, e_full, _ = run(X, RF, W, 0.0)
    _, e_half, _ = run(X, RF, W, 0.5)
    for y0 in (1990, 2000):
        kk = int(np.searchsorted(MON, y0 * 12))
        sens["from%d" % y0] = {"f": sr_ex(e_full[kk:]) - sr_ex(e_b[kk:]),
                               "f2": sr_ex(e_half[kk:]) - sr_ex(e_b[kk:])}
    keep08 = ~np.array([(2008 * 12 <= m <= 2009 * 12 + 11) for m in MON])
    sens["no2008_09"] = {"f": sr_ex(e_full[keep08]) - sr_ex(e_b[keep08]),
                         "f2": sr_ex(e_half[keep08]) - sr_ex(e_b[keep08])}
    pl = []
    for sft in range(20, 60):
        Ws = np.roll(W, sft)
        _, e_p, _ = run(X, RF, Ws, 0.0)
        _, e_pb, _ = run(X, RF, Ws, 0.5)
        pl.append([sr_ex(e_p) - sr_ex(e_b), sr_ex(e_pb) - sr_ex(e_b)])
    pl = np.array(pl)
    sens["placebo"] = {"mean": float(pl[:, 0].mean()), "sd": float(pl[:, 0].std(ddof=1)),
                       "pctile": float((pl[:, 0] < out["rows"]["R1"]["f"]).mean()),
                       "mean2": float(pl[:, 1].mean()), "sd2": float(pl[:, 1].std(ddof=1)),
                       "pctile2": float((pl[:, 1] < out["rows"]["R2"]["f"]).mean()),
                       "note": "게이트 이동은 평균 노출을 보존, 시점만 파괴"}

    off = W < 0.5
    nxt = np.r_[X[1:], np.nan]
    sens["gate_off_share"] = float(off.mean())
    sens["gate_off_n"] = int(off.sum())
    sens["mkt_mean_off"] = float(X[off].mean())
    sens["mkt_mean_on"] = float(X[~off].mean())
    sens["mkt_next_off"] = float(np.nanmean(nxt[off][:-1]))
    sens["mkt_next_on"] = float(np.nanmean(nxt[~off][:-1]))
    # r019 비교: 같은 창에서 시장 자기 이평선10 게이트
    msig = M.weights_long(s, span=SPAN, delay=1)
    Wm = np.array([float(msig[i]) for i in keep])
    _, e_m1, _ = run(X, RF, Wm, 0.0)
    _, e_m2, _ = run(X, RF, Wm, 0.5)
    sens["market_ma10_same_window"] = {"f": sr_ex(e_m1) - sr_ex(e_b), "f2": sr_ex(e_m2) - sr_ex(e_b),
                                       "off_share": float((Wm < 0.5).mean()),
                                       "agree": float((Wm == W).mean())}
    out["sens"] = sens

    # 자기검정
    ones = np.ones(len(MON))
    _, e_id, _ = run(X, RF, ones, 0.0)
    sc = {"identity_f": float(sr_ex(e_id) - sr_ex(e_b))}
    sc["buyhold_direct"] = sr_ex(X - RF)
    sc["buyhold_path"] = float(sr_ex(e_b))
    sc["buyhold_diff"] = abs(sc["buyhold_direct"] - sc["buyhold_path"])
    gaps = np.diff(MON)
    sc["calendar_contiguous"] = bool((gaps == 1).all())
    sc["months"] = [P.ym(int(MON[0])), P.ym(int(MON[-1]))]
    sc["n_months"] = int(len(MON))
    sc["dxy_missing"] = int(sum(1 for m in MON if m not in DXY))
    sc["span_needed_first"] = P.ym(int(MON[0] - 1))
    out["selfcheck"] = sc

    out["buyhold"] = {"sr_ex": float(sr_ex(e_b)), "cagr": float(P.cagr(rp_bh)),
                      "mdd": float(P.mdd(rp_bh))}
    blob = json.dumps(out, sort_keys=True, ensure_ascii=False)
    out["md5"] = hashlib.md5(blob.encode("utf-8")).hexdigest()
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1, ensure_ascii=False, sort_keys=True)
    print("B0 SR_ex %.4f CAGR %.3f MDD %.2f | md5 %s" % (
        out["buyhold"]["sr_ex"], out["buyhold"]["cagr"], out["buyhold"]["mdd"], out["md5"]))
    print("selfcheck", json.dumps(sc, ensure_ascii=False))
    print("sens", json.dumps(sens, ensure_ascii=False)[:1600])


if __name__ == "__main__":
    main()
