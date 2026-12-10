"""r187: 부분 50%의 두 관문 통과가 청산 비율 축의 한 칸 인공물인가.

사전등록 projects/recession/prereg.md ## r187 (커밋 29b09ba).

칸: span 10, band 0, hold 1, delay 1, 편도 10bp, 청산 자산 현금(RF).
    p = 0.25 / 0.50 / 0.75 / 1.00  (p=0.50 은 r154, p=1.00 은 r019 재현 칸)
통계량: f_ex = SR_ex(칸) - SR_ex(B0),  e_t = w_t (x_t - cash_t) - 0.10 |dw_t|
        dc   = SR(칸) - SR(c**),        c** = g x + (1-g) cash (g 는 MDD 최소 격자)
주 통계량: f = f_ex(1.00) - f_ex(0.25)
판정: A f>0, B p_boot<.025, C 반쪽 둘 다>0, D MDE80<=0.10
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

COST = 0.10             # 10bp, %p/노출 단위
BLOCK = 120
REPS = 2000
SEED = 187000
SEED_BLK = 187007
SEED_FP = 187000
SEED_ORC = 187099
Z80 = 2.8016
CELLS = (0.25, 0.50, 0.75, 1.00)
GCELLS = np.arange(0.0, 1.2001, 0.005)


def sr_ex(e):
    s = e.std(ddof=1)
    return float(np.sqrt(12.0) * e.mean() / s) if s else 0.0


def w_of(ser, p):
    return M.weights_long(ser, span=10, band=0.0, hold=1, delay=1, partial=p)


def ex_e(ser, w, cost=COST):
    prev = np.concatenate(([w[0]], w[:-1]))
    return w * (ser["x"] - ser["cash"]) - cost * np.abs(w - prev)


def acct(ser, w, cost=COST):
    prev = np.concatenate(([w[0]], w[:-1]))
    return w * ser["x"] + (1.0 - w) * ser["cash"] - cost * np.abs(w - prev)


def cstar(ser, w, cost=COST):
    """같은 최대낙폭의 상시 노출. projx.evaluate_raw 정의와 같은 0.005 격자."""
    r = acct(ser, w, cost)
    target = P.mdd(r)
    x, c = ser["x"], ser["cash"]
    g = float(min(GCELLS, key=lambda gg: abs(P.mdd(gg * x + (1 - gg) * c) - target)))
    return g, g * x + (1 - g) * c


def cell(ser, p, cost=COST, seed=SEED, block=BLOCK):
    x, c = ser["x"], ser["cash"]
    w = w_of(ser, p)
    e = ex_e(ser, w, cost)
    r = acct(ser, w, cost)
    g, bdd = cstar(ser, w, cost)
    prev = np.concatenate(([w[0]], w[:-1]))
    return dict(p=p, w=w, e=e, r=r, g=g, sr_ex=sr_ex(e), f_ex=sr_ex(e) - sr_ex(x - c),
                sr=P.sr(r), sr_cdd=P.sr(bdd), dc=P.sr(r) - P.sr(bdd),
                mdd=P.mdd(r), mdd_b0=P.mdd(x), cagr=P.cagr(r), cagr_b0=P.cagr(x),
                expo=float(w.mean()), turnover=float(np.mean(np.abs(w - prev))))


def blocks(v, block):
    n = len(v)
    nb = n // block
    return v[: nb * block].reshape(nb, block)


def boot_arrays(e_hi_v, e_lo_v, e0_v, seed=SEED, block=BLOCK, reps=REPS):
    """f* = SR_ex(e_hi)* - SR_ex(e_lo)*, B0 항은 상쇄되지만 정의대로 같이 뽑는다."""
    e_hi = blocks(e_hi_v, block)
    e_lo = blocks(e_lo_v, block)
    e0 = blocks(e0_v, block) if e0_v is not None else None
    nb = e_hi.shape[0]
    rng = np.random.default_rng(seed)
    out = np.empty(reps)
    for j in range(reps):
        pick = rng.integers(0, nb, nb)
        hi = sr_ex(e_hi[pick].ravel())
        lo = sr_ex(e_lo[pick].ravel())
        if e0 is not None:
            b = sr_ex(e0[pick].ravel())
            out[j] = (hi - b) - (lo - b)
        else:
            out[j] = hi - lo
    return out


def boot_f(ev, seed=SEED, block=BLOCK, reps=REPS):
    return boot_arrays(ev[1.00]["e"], ev[0.25]["e"], ev.get("b0"), seed=seed, block=block, reps=reps)


def verdict(f, p, h1, h2, mde):
    A = f > 0
    B = p < .025
    C = h1 > 0 and h2 > 0
    D = mde <= 0.10
    if A and B and C and D:
        v = "정보 있음"
    elif A and B and C:
        v = "정보 있음(판별 불가)"
    elif not A:
        v = "정보 없음"
    else:
        v = "미확정"
    return v, dict(A=bool(A), B=bool(B), C=bool(C), D=bool(D))


def main():
    ser = P.us()
    x, cash, months = ser["x"], ser["cash"], ser["month"]
    n = len(x)
    b0 = x - cash
    s0 = sr_ex(b0)
    print("months %d %s~%s  B0 SR %.4f  B0 SR_ex %.4f  cash mean %.4f"
          % (n, P.ym(int(months[0])), P.ym(int(months[-1])), P.sr(x), s0, float(cash.mean())))

    ev = {p: cell(ser, p) for p in CELLS}
    ev["b0"] = b0
    out = {"meta": dict(n=n, start=P.ym(int(months[0])), end=P.ym(int(months[-1])), cost=COST,
                        block=BLOCK, reps=REPS, seed=SEED, seeds=[SEED, SEED_BLK, SEED_FP, SEED_ORC],
                        delta_star=0.10, window_end=P.ym(int(months[-1])))}

    # 1) 재현 자기검정 (r154·r019)
    repro = {}
    for p, want in ((0.50, dict(sr=0.7842, sr_cdd=0.7355, g=0.600, sr_ex=0.5470, f_ex=0.1062)),
                    (1.00, dict(sr=0.8625, sr_cdd=0.8982, g=0.385, sr_ex=0.5870, f_ex=0.1462))):
        got = dict(sr=round(ev[p]["sr"], 4), sr_cdd=round(ev[p]["sr_cdd"], 4), g=round(ev[p]["g"], 4),
                   sr_ex=round(ev[p]["sr_ex"], 4), f_ex=round(ev[p]["f_ex"], 4))
        ok = all(abs(got[k] - want[k]) < 5e-5 for k in ("sr", "sr_cdd", "sr_ex", "f_ex")) and abs(got["g"] - want["g"]) < 5e-5
        repro["p%.2f" % p] = dict(got=got, want=want, ok=bool(ok))
        print("repro p%.2f sr %.4f c** %.4f g %.3f sr_ex %.4f f_ex %+.4f -> %s"
              % (p, got["sr"], got["sr_cdd"], got["g"], got["sr_ex"], got["f_ex"], "OK" if ok else "FAIL"))
    out["repro"] = repro
    # 사전등록 §7의 p=1.00 기준값 c** 0.9118 g 0.375는 r177의 고정 kappa 회계 값이다.
    # 이 실험 계정(현금=RF)과 회계가 달라 0.8982/0.385가 정본이다. 고정 kappa 회계도 같이 적는다.
    kb = float(cash.mean())
    w_hi = ev[1.00]["w"]
    prev = np.concatenate(([w_hi[0]], w_hi[:-1]))
    r_k = kb + w_hi * (x - kb) - COST * np.abs(w_hi - prev)
    gk = float(min(GCELLS, key=lambda gg: abs(P.mdd(gg * x + (1 - gg) * kb) - P.mdd(r_k))))
    out["repro_kappa"] = dict(sr=P.sr(r_k), mdd=P.mdd(r_k), g=gk, sr_cdd=P.sr(gk * x + (1 - gk) * kb))
    print("kappa 회계(r177 인용값): SR %.4f c** %.4f g %.3f (사전등록 §7 값 0.8587/0.9118/0.375)"
          % (out["repro_kappa"]["sr"], out["repro_kappa"]["sr_cdd"], gk))
    out["repro_ok"] = all(v["ok"] for v in repro.values())
    if not out["repro_ok"]:
        print("STOP: 재현 실패")
        json.dump(out, open(os.path.join(HERE, "r187_out.json"), "w"), indent=1, ensure_ascii=False, default=float)
        return 2

    # 2) 칸별 값
    print("\n칸별: p  f_ex  dc  g  SR  c**  MDD  CAGR  노출  회전")
    tbl = {}
    for p in CELLS:
        e = ev[p]
        tbl["%.2f" % p] = dict(p=p, f_ex=round(e["f_ex"], 4), dc=round(e["dc"], 4), g=round(e["g"], 4),
                               sr=round(e["sr"], 4), sr_ex=round(e["sr_ex"], 4), sr_cdd=round(e["sr_cdd"], 4),
                               mdd=round(e["mdd"], 2), mdd_b0=round(e["mdd_b0"], 2),
                               cagr=round(e["cagr"], 3), expo=round(e["expo"], 4),
                               turnover=round(e["turnover"], 4),
                               both=bool(e["f_ex"] > 0 and e["dc"] > 0))
        print("  %.2f %+.4f %+.4f %.3f %.4f %.4f %.2f %.3f %.4f %.4f %s"
              % (p, e["f_ex"], e["dc"], e["g"], e["sr"], e["sr_cdd"], e["mdd"], e["cagr"],
                 e["expo"], e["turnover"], "두관문" if tbl["%.2f" % p]["both"] else ""))
    out["cells"] = tbl

    # 3) 주 통계량
    f = ev[1.00]["f_ex"] - ev[0.25]["f_ex"]
    sims = boot_f(ev, seed=SEED)
    p_boot = float((sims <= 0).mean())
    se = float(sims.std(ddof=1))
    mde = Z80 * se
    h = n // 2
    def f_ex_half(a, b):
        return sr_ex(ev[a]["e"][b]) - sr_ex(b0[b])
    h1 = f_ex_half(1.00, slice(0, h)) - f_ex_half(0.25, slice(0, h))
    h2 = f_ex_half(1.00, slice(h, n)) - f_ex_half(0.25, slice(h, n))
    v, cond = verdict(f, p_boot, h1, h2, mde)
    print("\n주 판정 f = f_ex(1.00) - f_ex(0.25) = %+.4f  p %.4f  반쪽 %+.4f/%+.4f  MDE80 %.4f  -> %s"
          % (f, p_boot, h1, h2, mde, v))
    print("95%% [%+.4f,%+.4f]  SE %.4f" % (np.quantile(sims, .025), np.quantile(sims, .975), se))
    out["main"] = dict(f=f, p=p_boot, se=se, mde80=mde, half1=h1, half2=h2,
                       q025=float(np.quantile(sims, .025)), q975=float(np.quantile(sims, .975)),
                       verdict=v, cond=cond)
    # 칸 대조(서술): 이웃 칸 차이
    steps = {}
    for a, b in ((0.25, 0.50), (0.50, 0.75), (0.75, 1.00)):
        steps["%.2f_%.2f" % (a, b)] = round(ev[b]["f_ex"] - ev[a]["f_ex"], 4)
    out["steps"] = steps
    print("이웃 칸 f_ex 차:", steps)

    # 4) ESS (네 칸 노출의 상관)
    ess, rbar = P.ess([ev[p]["e"] for p in CELLS])
    out["ess"] = dict(ess=float(ess), mean_corr=float(rbar))
    print("ESS %.3f (평균 상관 %.4f)" % (ess, rbar))

    # 5) 항등식
    ident = float(abs(sr_ex(ev[0.50]["g"] * b0) - s0))
    print("identity |SR_ex(g b0) - SR_ex(b0)| = %.2e" % ident)
    out["identity"] = ident

    # 6) 위양성: 두 칸 노출을 각각 무작위 재배치
    fp = []
    for j in range(40):
        rng = np.random.default_rng(SEED_FP + j)
        w_hi = ev[1.00]["w"][rng.permutation(n)]
        w_lo = ev[0.25]["w"][rng.permutation(n)]
        d = {}
        for key, w in ((1.00, w_hi), (0.25, w_lo)):
            prev = np.concatenate(([w[0]], w[:-1]))
            d[key] = w * (x - cash) - COST * np.abs(w - prev)
        d["b0"] = b0
        sims_j = boot_arrays(d[1.00], d[0.25], b0, seed=SEED_FP + j, reps=300)
        fj = sr_ex(d[1.00]) - sr_ex(d[0.25])
        pj = float((sims_j <= 0).mean())
        fp.append(dict(j=j, f=float(fj), p=pj, AB=bool(fj > 0 and pj < .025)))
    fps = float(np.mean([r["AB"] for r in fp]))
    print("위양성 A·B 통과율 %.3f (40회)" % fps)
    out["false_positive"] = dict(rate=fps, reps=len(fp), detail=fp)

    # 7) 검출: 완전 예지 오라클
    up = x > cash
    orc = {}
    for p in (0.25, 1.00):
        w = np.where(up, 1.0, 1.0 - p)
        prev = np.concatenate(([w[0]], w[:-1]))
        orc[p] = w * (x - cash) - COST * np.abs(w - prev)
    orc["b0"] = b0
    oc_sims = boot_arrays(orc[1.00], orc[0.25], b0, seed=SEED_ORC)
    of = sr_ex(orc[1.00]) - sr_ex(orc[0.25])
    op = float((oc_sims <= 0).mean())
    print("오라클 f %+.4f p %.4f" % (of, op))
    out["oracle"] = dict(f=float(of), p=op, detected=bool(of > 0 and op < .025))

    # 8) 강건성 (판정 밖)
    rob = {}
    for tag, kw in (("blk36", dict(block=36)), ("blk60", dict(block=60))):
        s = boot_f(ev, seed=SEED, block=kw["block"])
        rob[tag] = dict(f=f, p=float((s <= 0).mean()), mde80=float(Z80 * s.std(ddof=1)))
    for c in (0.0, 0.25, 0.50):
        lo, hi = cell(ser, 0.25, cost=c), cell(ser, 1.00, cost=c)
        rob["cost%.2f" % c] = dict(f=hi["f_ex"] - lo["f_ex"], f_lo=lo["f_ex"], f_hi=hi["f_ex"],
                                   sr_lo=lo["sr"], sr_hi=hi["sr"], cdd_lo=lo["sr_cdd"], cdd_hi=hi["sr_cdd"])
    ms = [P.ym(int(m)) for m in months]
    for tag, keep_fn in (("ex2933", lambda t: not ("1929-08" <= t <= "1933-03")),
                         ("from1950", lambda t: t >= "1950-01"), ("from1988", lambda t: t >= "1988-01")):
        keep = np.array([keep_fn(t) for t in ms])
        sub = dict(month=months[keep], x=x[keep], cash=cash[keep], price=ser["price"][keep])
        s_lo, s_hi = cell(sub, 0.25), cell(sub, 1.00)
        sims_s = boot_arrays(s_hi["e"], s_lo["e"], sub["x"] - sub["cash"], seed=SEED)
        rob[tag] = dict(n=int(keep.sum()), f=s_hi["f_ex"] - s_lo["f_ex"],
                        p=float((sims_s <= 0).mean()),
                        f_lo=s_lo["f_ex"], f_hi=s_hi["f_ex"])
    dec = {}
    for d in range(1920, 2030, 10):
        k = np.array([("%04d-01" % d) <= t <= ("%04d-12" % (d + 9)) for t in ms])
        if k.sum() < 60:
            continue
        dec[str(d)] = dict(n=int(k.sum()),
                           f_ex=dict(("%.2f" % p, round(sr_ex(ev[p]["e"][k]) - sr_ex(b0[k]), 4)) for p in CELLS))
    rob["decades"] = dec
    out["robust"] = rob
    print("\n강건성: 비용 %.2f f %+.4f / %.2f f %+.4f / %.2f f %+.4f"
          % (0.0, rob["cost0.00"]["f"], 0.25, rob["cost0.25"]["f"], 0.50, rob["cost0.50"]["f"]))
    print("부분표본: ex2933 %+.4f(p %.4f)  1950~ %+.4f(p %.4f)  1988~ %+.4f(p %.4f)"
          % (rob["ex2933"]["f"], rob["ex2933"]["p"], rob["from1950"]["f"], rob["from1950"]["p"],
             rob["from1988"]["f"], rob["from1988"]["p"]))
    for k, vv in dec.items():
        print("  %s n %4d  " % (k, vv["n"]) + "  ".join("%s %+.3f" % (kk, vvv) for kk, vvv in vv["f_ex"].items()))

    # 9) 결정성
    f2 = ev[1.00]["f_ex"] - ev[0.25]["f_ex"]
    sims2 = boot_f(ev, seed=SEED)
    out["determinism"] = float(abs(f2 - f) + abs(float((sims2 <= 0).mean()) - p_boot))
    print("결정성 차 %.1e" % out["determinism"])

    json.dump(out, open(os.path.join(HERE, "r187_out.json"), "w"), indent=1, ensure_ascii=False, default=float)
    print("\nwrote r187_out.json ; 판정", v, cond)
    return 0


if __name__ == "__main__":
    sys.exit(main())
