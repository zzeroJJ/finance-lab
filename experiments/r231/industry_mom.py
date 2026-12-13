"""r231: 팩터 슬리브 15단계(구현 가능성) — 이평선10 청산 계좌에서 모멘텀 롱숏 20%를
F-F 49산업 롱온리 모멘텀(상위 k)으로 바꿔도 청산 단독보다 초과 샤프가 높은가.

사전등록 projects/recession/prereg.md ## r231 (커밋 58e2ae16).
기준 B : r = w*x + (1-w)*rf - 0.001*|dw|
결합 S : r = 0.80*w*x + 0.20*ILM + (1-0.80*w-0.20)*rf - 0.001*(|dw_mkt| + |dw_ilm|)
w      : 월말 종가가 10개월 이평선 위면 1, 아래면 0 (신호 t, 수익 t+1)
ILM    : t월 말 t-11~t 12개월 누적 수익 상위 k개 산업 동일가중, t+1월 보유
f      = SR_ex(S) - SR_ex(B), 1927-12~2026-09, 1,186개월, 창 끝 2026-09
판정: A 두 행 f>0, B p_boot<.025(Holm m=2), C 두 행 반쪽 다>0, D 두 행 MDE80<=0.10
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
BLOCK = 120
REPS = 2000
Z80 = 2.8016
DELTA = 0.10
SPAN = 10
START = 1927 * 12 + 11  # 1927-12
END = 2026 * 12 + 8     # 2026-09
IND = os.path.join(RAW, "french_49_industry_monthly.csv")


def sr_ex(e):
    s = e.std(ddof=1)
    return float(np.sqrt(12.0) * e.mean() / s) if s else 0.0


def load_industry():
    """49산업 월별 수익(%) 행렬. 키는 y*12+m-1, 결측은 nan."""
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
                v = v.strip()
                try:
                    x = float(v)
                except ValueError:
                    x = np.nan
                if x in (-99.99, -999.0):
                    x = np.nan
                vals.append(x)
            rows[key] = np.array(vals, dtype=float)
    return names, rows


def build_ilm(rows, keys, k, horizon=12, shift=0):
    """월별 롱온리 산업 모멘텀 수익(%). shift>0이면 순위 신호를 뒤로 민다(위약)."""
    ilm = {}
    sel = {}
    for m in keys:
        wkeys = [m - horizon - shift + j for j in range(horizon)]
        if any(wk not in rows for wk in wkeys):
            continue
        Wm = np.array([rows[wk] for wk in wkeys])          # horizon x 49
        cum = np.prod(1.0 + Wm / 100.0, axis=0) - 1.0
        ok = ~np.isnan(cum)
        if ok.sum() < k:
            continue
        idx = np.argsort(-np.where(ok, cum, -np.inf))[:k]
        r = rows[m][idx] if m in rows else np.full(k, np.nan)
        good = ~np.isnan(r)
        if good.sum() == 0:
            continue
        ilm[m] = float(np.nanmean(r))
        sel[m] = np.array(idx)
    return ilm, sel


def arm(X, RF, ILM, W, a, b, cost=COST):
    """a: 시장 폭, b: 롱온리 산업 모멘텀 폭. b=0이면 청산 단독."""
    n = len(X)
    rp = np.empty(n)
    turn = np.empty(n)
    wm, wf = a * W[0], b
    wc = 1.0 - wm - wf
    for i in range(n):
        tm, tf = a * W[i], b
        tc = 1.0 - tm - tf
        dw = abs(tm - wm) + abs(tf - wf) + abs(tc - wc)
        rp[i] = tm * X[i] + tf * ILM[i] + tc * RF[i] - cost / 100.0 * dw
        d = 1.0 + rp[i] / 100.0
        wm = tm * (1.0 + X[i] / 100.0) / d
        wf = tf * (1.0 + ILM[i] / 100.0) / d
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
                ci95=[float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))],
                half1=sr_ex(er[:h]) - sr_ex(eb[:h]), half2=sr_ex(er[h:]) - sr_ex(eb[h:])), out


def verdict(rows):
    """두 행 통합 판정. 행끼리 갈리면 나쁜 쪽."""
    A = all(r["f"] > 0 for r in rows)
    Bc = all(r["p"] < .025 for r in rows)
    C = all(r["half1"] > 0 and r["half2"] > 0 for r in rows)
    D = all(r["mde80"] <= DELTA for r in rows)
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
    w0 = M.weights_long(s, span=SPAN, delay=1)
    names, rows = load_industry()

    all_keys = [m for m in range(START - 24, END + 2)]
    need = {m: (m in rows) for m in mon0}
    keep = [i for i, m in enumerate(mon0) if START <= m <= END and need[m]]
    MON = mon0[keep]
    X, RF, W = x0[keep], rf0[keep], w0[keep]

    ilm10, sel10 = build_ilm(rows, list(MON), 10)
    ilm5, sel5 = build_ilm(rows, list(MON), 5)
    have = np.array([m in ilm10 and m in ilm5 for m in MON])
    MON, X, RF, W = MON[have], X[have], RF[have], W[have]
    I10 = np.array([ilm10[m] for m in MON])
    I5 = np.array([ilm5[m] for m in MON])

    rp_b, e_b, turn_b = arm(X, RF, I10, W, 1.0, 0.0)
    rp1, e1, turn1 = arm(X, RF, I10, W, 0.80, 0.20)
    rp2, e2, turn2 = arm(X, RF, I5, W, 0.80, 0.20)

    ev1, boot1 = evaluate(e1, e_b, 231000)
    ev2, boot2 = evaluate(e2, e_b, 231001)
    for ev, rp, tn in ((ev1, rp1, turn1), (ev2, rp2, turn2)):
        ev["cagr"] = float(P.cagr(rp))
        ev["mdd"] = float(P.mdd(rp))
        ev["cagr_base"] = float(P.cagr(rp_b))
        ev["mdd_base"] = float(P.mdd(rp_b))
        ev["turn_ann"] = float(tn.mean() * 12.0)
        ev["turn_ann_base"] = float(turn_b.mean() * 12.0)
    ev_b = dict(sr_ex=float(sr_ex(e_b)), cagr=float(P.cagr(rp_b)), mdd=float(P.mdd(rp_b)),
                vol=float(e_b.std(ddof=1) * np.sqrt(12.0)),
                turn_ann=float(turn_b.mean() * 12.0))
    for ev in (ev1, ev2):
        er = e1 if ev is ev1 else e2
        ev["vol"] = float(er.std(ddof=1) * np.sqrt(12.0))
        ev["vol_base"] = ev_b["vol"]

    v, fl = verdict([ev1, ev2])
    print("R1 f %.4f p %.4f mde %.4f halves %.4f %.4f SR %.4f 대 %.4f" % (
        ev1["f"], ev1["p"], ev1["mde80"], ev1["half1"], ev1["half2"],
        ev1["sr_ex"], ev1["sr_ex_base"]))
    print("R2 f %.4f p %.4f mde %.4f halves %.4f %.4f SR %.4f 대 %.4f" % (
        ev2["f"], ev2["p"], ev2["mde80"], ev2["half1"], ev2["half2"],
        ev2["sr_ex"], ev2["sr_ex_base"]))
    print("판정", v, fl)

    out = {"prereg": "58e2ae16", "window": [P.ym(int(MON[0])), P.ym(int(MON[-1]))],
           "n_months": int(len(MON)), "delta_star": DELTA, "cost_bp": COST, "span": SPAN,
           "arms": {"B": "청산 단독", "R1": "청산+롱온리 산업 모멘텀 20% (k=10)",
                    "R2": "청산+롱온리 산업 모멘텀 20% (k=5)"},
           "rows": {"R1": ev1, "R2": ev2}, "base": ev_b,
           "verdict": v, "flags": fl, "sens": {}, "selfcheck": {}}

    sens = {}
    i25, _ = build_ilm(rows, list(MON), 25)
    ok25 = np.array([m in i25 for m in MON])
    I25 = np.array([i25[m] for m in MON[ok25]])
    _, e25, _ = arm(X[ok25], RF[ok25], I25, W[ok25], 0.80, 0.20)
    _, eb25, _ = arm(X[ok25], RF[ok25], I25, W[ok25], 1.0, 0.0)
    e_b25 = eb25
    sens["k25"] = {"f": sr_ex(e25) - sr_ex(e_b25), "n": int(ok25.sum())}
    for c in (0.0, 0.25, 0.50):
        _, ea, _ = arm(X, RF, I10, W, 0.80, 0.20, cost=c)
        _, eb2, _ = arm(X, RF, I10, W, 1.0, 0.0, cost=c)
        sens["cost%.2f" % c] = {"f": sr_ex(ea) - sr_ex(eb2)}
    for y0 in (1950, 1990):
        k0 = int(np.searchsorted(MON, y0 * 12))
        sens["from%d" % y0] = {"f": sr_ex(e1[k0:]) - sr_ex(e_b[k0:])}
    keep33 = ~np.array([(1929 * 12 <= m <= 1933 * 12 + 11) for m in MON])
    sens["no1929_33"] = {"f": sr_ex(e1[keep33]) - sr_ex(e_b[keep33])}
    for hz in (6, 24):
        ih, _ = build_ilm(rows, list(MON), 10, horizon=hz)
        ok = np.array([m in ih for m in MON])
        if ok.sum() > 600:
            Ii = np.array([ih[m] for m in MON if m in ih])
            _, eh, _ = arm(X[ok], RF[ok], Ii, W[ok], 0.80, 0.20)
            _, ebh, _ = arm(X[ok], RF[ok], Ii, W[ok], 1.0, 0.0)
            sens["horizon%d" % hz] = {"f": sr_ex(eh) - sr_ex(ebh), "n": int(ok.sum())}
    ip, _ = build_ilm(rows, list(MON), 10, shift=6)
    okp = np.array([m in ip for m in MON])
    if okp.sum() > 600:
        Ip = np.array([ip[m] for m in MON if m in ip])
        _, ep, _ = arm(X[okp], RF[okp], Ip, W[okp], 0.80, 0.20)
        _, ebp, _ = arm(X[okp], RF[okp], Ip, W[okp], 1.0, 0.0)
        sens["placebo_shift6"] = {"f": sr_ex(ep) - sr_ex(ebp), "n": int(okp.sum())}
    _, e_m20, _ = arm(X, RF, X, W, 0.80, 0.20)   # 팔을 시장 20% 상시로 바꾼 대조
    sens["sleeve_is_market20"] = {"f": sr_ex(e_m20) - sr_ex(e_b),
                                  "sr_ex": sr_ex(e_m20), "cagr": float(P.cagr(arm(X, RF, X, W, 0.80, 0.20)[0])),
                                  "mdd": float(P.mdd(arm(X, RF, X, W, 0.80, 0.20)[0]))}
    ones = np.ones(len(MON))
    _, e_bh, _ = arm(X, RF, I10, ones, 1.0, 0.0)
    sens["buyhold_sr_ex"] = float(sr_ex(e_bh))
    _, e_ilm, _ = arm(X, RF, I10, W, 0.0, 1.0)
    sens["ilm_only_sr_ex"] = float(sr_ex(e_ilm))
    sens["ilm_only_cagr"] = float(P.cagr(arm(X, RF, I10, W, 0.0, 1.0)[0]))
    sens["ilm_only_mdd"] = float(P.mdd(arm(X, RF, I10, W, 0.0, 1.0)[0]))
    sens["corr_ilm_mkt"] = float(np.corrcoef(I10, X)[0, 1])
    sens["corr_ilm5_mkt"] = float(np.corrcoef(I5, X)[0, 1])
    sens["ilm_mean_pct"] = float(I10.mean())
    sens["gate_off_pct"] = float((W < 0.5).mean())
    sens["r223_longshort_f"] = 0.0923
    out["sens"] = sens

    _, e_id1, _ = arm(X, RF, I10, W, 0.80, 0.20)
    _, e_id2, _ = arm(X, RF, I10, W, 0.80, 0.20)
    out["selfcheck"]["identity_zero"] = float(sr_ex(e_id1) - sr_ex(e_id2))
    out["selfcheck"]["repro_ma10_sr_ex"] = float(sr_ex(e_b))
    out["selfcheck"]["repro_gap"] = float(sr_ex(e_b) - 0.5992426)
    out["selfcheck"]["buyhold_sr_ex"] = float(sr_ex(e_bh))
    out["selfcheck"]["month_gap_max"] = int(np.max(np.diff(MON)))
    out["selfcheck"]["n_months"] = int(len(MON))
    cov = np.array([(~np.isnan(rows[m])).mean() for m in rows])
    out["selfcheck"]["ind_missing_share"] = float(1.0 - cov.mean())
    out["selfcheck"]["ind_months"] = int(len(rows))
    out["selfcheck"]["ind_first_last"] = [P.ym(min(rows)), P.ym(max(rows))]
    out["selfcheck"]["n_sel_missing"] = int(len(MON) - len(ilm10))
    out["data_hashes"] = {n: hashlib.md5(open(os.path.join(RAW, f), "rb").read()).hexdigest()
                          for n, f in (("industry49", "french_49_industry_monthly.csv"),)}

    js = json.dumps(out, indent=1, ensure_ascii=False, default=float)
    open(os.path.join(OUT, "result.json"), "w", encoding="utf-8").write(js)
    print("md5", hashlib.md5(js.encode("utf-8")).hexdigest())
    print("창 %s~%s n %d 게이트꺼짐 %.4f" % (P.ym(int(MON[0])), P.ym(int(MON[-1])),
                                       len(MON), W.mean()))
    print("B: SR_ex %.4f CAGR %.3f MDD %.2f | R1: SR_ex %.4f CAGR %.3f MDD %.2f" % (
        sr_ex(e_b), P.cagr(rp_b), P.mdd(rp_b), sr_ex(e1), P.cagr(rp1), P.mdd(rp1)))
    print("selfcheck", json.dumps(out["selfcheck"], ensure_ascii=False, default=float))
    print("sens", json.dumps(sens, ensure_ascii=False, default=float))


if __name__ == "__main__":
    main()
