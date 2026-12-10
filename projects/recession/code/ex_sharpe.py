"""r186: 남은 후보 2건(이평선8, 부분 50%)이 초과수익 샤프에서 상시 B0를 이기는가.

사전등록 projects/recession/prereg.md ## r186.
계좌(초과수익): e_t = w_t*x_t - 0.10*|w_t - w_{t-1}|   (%p/월, 편도 10bp)
B0:            e_t = x_t
주 통계량:     f = SR_ex(규칙) - SR_ex(B0),  SR_ex(a) = sqrt(12)*mean(a)/sd(a)
판정: A f>0, B p_boot<.025(Holm m=2), C 반쪽 둘 다>0, D MDE80<=0.10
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

COST = 0.10            # 10bp, %p/노출 단위
BLOCK = 120
REPS = 2000
SEED = 186000
SEED_MDE = 186007
Z80 = 2.8016           # 80% 양측 검출 기준 승수 (사전등록 §3)

ROWS = {
    "r149": dict(span=8, band=0.0, hold=1, delay=1, partial=1.0, seed=186101),
    "r154": dict(span=10, band=0.0, hold=1, delay=1, partial=0.5, seed=186102),
}
REF = {"r019": dict(span=10, band=0.0, hold=1, delay=1, partial=1.0, seed=186100)}


def sr_ex(e):
    s = e.std(ddof=1)
    return float(np.sqrt(12.0) * e.mean() / s) if s else 0.0


def ex_account(ser, w, cost=COST):
    """계좌 r = cash + w*(x - cash) - cost*|dw| 이므로 초과수익 r - cash = w*(x-cash) - cost*|dw|."""
    x = ser["x"]
    c = ser["cash"]
    prev = np.concatenate(([w[0]], w[:-1]))
    return w * (x - c) - cost * np.abs(w - prev)


def boot(er, eb, block=BLOCK, reps=REPS, seed=SEED):
    n = len(er)
    nb = n // block
    rt = er[: nb * block].reshape(nb, block)
    bt = eb[: nb * block].reshape(nb, block)
    rng = np.random.default_rng(seed)
    out = np.empty(reps)
    for j in range(reps):
        pick = rng.integers(0, nb, nb)
        out[j] = sr_ex(rt[pick].ravel()) - sr_ex(bt[pick].ravel())
    return out


def evaluate(ser, w, cost=COST, seed=SEED, block=BLOCK):
    x = ser["x"]
    er = ex_account(ser, w, cost)
    eb = x - ser["cash"]
    f = sr_ex(er) - sr_ex(eb)
    out = boot(er, eb, block=block, reps=REPS, seed=seed)
    p = float((out <= 0.0).mean())
    se = float(out.std(ddof=1))
    h = len(er) // 2
    prev = np.concatenate(([w[0]], w[:-1]))
    return dict(
        n=int(len(er)), start=P.ym(int(ser["month"][0])), end=P.ym(int(ser["month"][-1])),
        f=f, p=p, se=se, mde80=float(Z80 * se),
        sr_ex=sr_ex(er), sr_ex_b0=sr_ex(eb),
        half1=sr_ex(er[:h]) - sr_ex(eb[:h]), half2=sr_ex(er[h:]) - sr_ex(eb[h:]),
        expo=float(w.mean()), turnover=float(np.mean(np.abs(w - prev))),
        mdd=P.mdd(er), mdd_b0=P.mdd(eb), cagr=P.cagr(er), cagr_b0=P.cagr(eb),
        sr=P.sr(er), sr_b0=P.sr(eb), f_pct=float(out.std(ddof=1)),
        q025=float(np.quantile(out, .025)), q975=float(np.quantile(out, .975)),
    )


def weights(ser, spec):
    return M.weights_long(ser, span=spec["span"], band=spec["band"], hold=spec["hold"],
                          delay=spec["delay"], partial=spec["partial"])


def verdict(ev):
    A = ev["f"] > 0
    B = ev["p"] < .025
    C = ev["half1"] > 0 and ev["half2"] > 0
    D = ev["mde80"] <= 0.10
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
    x = ser["x"]
    print("months %d %s~%s  B0 SR_ex %.4f  B0 SR %.4f  cash mean %.4f"
          % (len(x), P.ym(int(ser["month"][0])), P.ym(int(ser["month"][-1])), sr_ex(x - ser["cash"]), P.sr(x), float(ser["cash"].mean())))
    res = {"meta": dict(n=int(len(x)), start=P.ym(int(ser["month"][0])), end=P.ym(int(ser["month"][-1])),
                        cost=COST, block=BLOCK, reps=REPS, seed=SEED, delta_star=0.10)}

    # 0) 재현: r019 f_ex +0.1430 (0.5847 대 0.4417)
    repro = {}
    for k, spec in REF.items():
        w = weights(ser, spec)
        ev = evaluate(ser, w, seed=spec["seed"])
        ev["verdict"], ev["cond"] = "-", {}
        repro[k] = ev
        print("%s SR_ex %.4f B0 %.4f f %+.4f" % (k, ev["sr_ex"], ev["sr_ex_b0"], ev["f"]))
    res["repro"] = repro
    # r177 §5가 인용한 0.5847/0.4417은 고정 κ(=표본 평균 RF 연 3.244% -> 월 0.27033)를 빼는 정의다.
    # 같은 계좌로 그 정의도 계산해 두 정의의 차이를 편차로 기록한다.
    kbar = float(np.mean(ser["cash"]))
    wref = weights(ser, REF["r019"])
    # 고정 κ 회계: r_t = κ + w_t*(x_t - κ) - 10bp*|dw|  (r177 account_k와 같은 식)
    acc = kbar + wref * (ser["x"] - kbar) - COST * np.abs(wref - np.concatenate(([wref[0]], wref[:-1])))
    def sr_ex_k(a, k=kbar):
        e = a - k
        return float(np.sqrt(12.0) * e.mean() / e.std(ddof=1))
    const_k = dict(kappa_month=kbar, sr_ex_r019=sr_ex_k(acc), sr_ex_b0=sr_ex_k(ser["x"]),
                   f=sr_ex_k(acc) - sr_ex_k(ser["x"]))
    print("const-kappa repro: r019 %.4f B0 %.4f f %+.4f (r177 §5: 0.5847 0.4417 +0.1430)"
          % (const_k["sr_ex_r019"], const_k["sr_ex_b0"], const_k["f"]))
    res["repro_const_kappa"] = const_k
    ok_k = (round(const_k["sr_ex_r019"], 4) == 0.5847 and round(const_k["sr_ex_b0"], 4) == 0.4417)
    print("reproduction under r177 definition ->", "OK" if ok_k else "FAIL")
    res["repro_ok_const_kappa"] = bool(ok_k)

    # 항등식: 상수 배율 c**(g=0.375)의 SR_ex가 B0와 같은가
    g_const = 0.375 * (x - ser["cash"])
    ident = float(abs(sr_ex(g_const) - sr_ex(x - ser["cash"])))
    print("identity |SR_ex(g x) - SR_ex(x)| = %.2e" % ident)
    res["identity"] = ident

    # 1) 주 판정 2행
    out = {}
    for k, spec in ROWS.items():
        w = weights(ser, spec)
        ev = evaluate(ser, w, seed=spec["seed"])
        v, cond = verdict(ev)
        ev["verdict"], ev["cond"] = v, cond
        out[k] = ev
        print("%s span%d partial%.2f f %+.4f p %.4f halves %+.4f/%+.4f SR_ex %.4f B0 %.4f "
              "MDE80 %.4f expo %.3f turn %.3f mdd %.2f cagr %.2f -> %s"
              % (k, spec["span"], spec["partial"], ev["f"], ev["p"], ev["half1"], ev["half2"],
                 ev["sr_ex"], ev["sr_ex_b0"], ev["mde80"], ev["expo"], ev["turnover"],
                 ev["mdd"], ev["cagr"], v))

    # Holm m=2 (단측 문턱 .05/m=2 -> .025와 동치)
    order = sorted(out, key=lambda k: out[k]["p"])
    m = len(order)
    adj = {}
    running = 0.0
    for i, k in enumerate(order):
        running = min(1.0, max(running, (m - i) * out[k]["p"]))
        adj[k] = running
    for k in out:
        out[k]["holm"] = adj[k]
        # D는 Holm 뒤 p와 무관하게 §4 매핑 그대로
        out[k]["verdict"], out[k]["cond"] = verdict(out[k])
    res["rows"] = out

    # 2) 강건성 (판정 밖)
    rob = {}
    for k, spec in ROWS.items():
        w = weights(ser, spec)
        r = {}
        for blk in (36, 60):
            e = evaluate(ser, w, block=blk, seed=SEED)
            r["blk%d" % blk] = dict(f=e["f"], p=e["p"], mde80=e["mde80"])
        for c in (0.0, 0.25, 0.50):
            e = evaluate(ser, w, cost=c, seed=SEED)
            r["cost%.2f" % c] = dict(f=e["f"], p=e["p"], sr_ex=e["sr_ex"])
        # 1929-08~1933-03 제외
        months = ser["month"]
        ms = [P.ym(int(mm)) for mm in months]   # month는 엑셀 일련번호라 문자열로 바꿔 비교한다
        keep = np.array([not ("1929-08" <= t <= "1933-03") for t in ms])
        sub = dict(month=months[keep], x=ser["x"][keep], cash=ser["cash"][keep],
                   price=ser["price"][keep])
        w2 = M.weights_long(dict(month=sub["month"], price=sub["price"], x=sub["x"],
                                 cash=sub["cash"]), span=spec["span"], band=spec["band"],
                            hold=spec["hold"], delay=spec["delay"], partial=spec["partial"])
        e = evaluate(sub, w2, seed=SEED)
        r["ex2933"] = dict(f=e["f"], p=e["p"], n=e["n"])
        for lab, lo in (("1950", "1950-01"), ("1988", "1988-01")):
            keep2 = np.array([t >= lo for t in ms])
            sub2 = dict(month=months[keep2], x=ser["x"][keep2], cash=ser["cash"][keep2],
                        price=ser["price"][keep2])
            assert keep2.sum() > 300
            w3 = M.weights_long(sub2, span=spec["span"], band=spec["band"], hold=spec["hold"],
                                delay=spec["delay"], partial=spec["partial"])
            e = evaluate(sub2, w3, seed=SEED)
            r["from" + lab] = dict(f=e["f"], p=e["p"], n=e["n"])
        # 10년 단위
        dec = {}
        for d in range(1920, 2030, 10):
            sel = np.array([d <= int(t[:4]) <= d + 9 for t in ms])
            if sel.sum() < 24:
                continue
            sub3 = dict(month=months[sel], x=ser["x"][sel], cash=ser["cash"][sel],
                        price=ser["price"][sel])
            w4 = M.weights_long(sub3, span=spec["span"], band=spec["band"], hold=spec["hold"],
                                delay=spec["delay"], partial=spec["partial"])
            dec[str(d)] = float(sr_ex(ex_account(sub3, w4)) - sr_ex(sub3["x"] - sub3["cash"]))
        r["decade"] = dec
        rob[k] = r
    res["robust"] = rob

    # 3) 자기검정: 위양성. (a) 사전등록 문구대로 월 순서 무작위 재배치, (b) 순환 이동
    rng = np.random.default_rng(SEED)
    for label, maker, dseed in (
        ("perm", lambda w, r: r.permutation(w), SEED + 1000),
        ("shift", lambda w, r: np.concatenate((w[(k := int(r.integers(1, len(w)))):], w[:k])), SEED + 2000),
    ):
        wp = weights(ser, ROWS["r154"])
        fp = []
        for j in range(40):
            e = evaluate(ser, maker(wp, rng), seed=dseed + j)
            fp.append(dict(f=e["f"], p=e["p"]))
        ab = float(np.mean([(r["f"] > 0 and r["p"] < .025) for r in fp]))
        res["falsepos_" + label] = dict(rate_AB=ab, reps=len(fp), detail=fp)
        print("false positive A·B (%s) %.3f (목표 0.00~0.10)" % (label, ab))

    # 4) 검출: 완전 예지 오라클
    xv = ser["x"]
    cashv = ser["cash"]
    # w_t가 x_t에 곱해지므로 오프셋 없이 같은 달 부호를 쓴다(완전 예지).
    wo = (xv > cashv).astype(float)
    eo = evaluate(ser, wo, seed=186099)
    res["oracle"] = eo
    print("oracle f %+.4f p %.4f A %s" % (eo["f"], eo["p"], eo["f"] > 0))

    # 5) 결정성
    w2 = weights(ser, ROWS["r149"])
    a = evaluate(ser, w2, seed=SEED)
    b = evaluate(ser, w2, seed=SEED)
    dmax = max(abs(a["f"] - b["f"]), abs(a["p"] - b["p"]))
    res["determinism"] = float(dmax)
    print("determinism %.1e" % dmax)

    json.dump(res, open(os.path.join(ROOT, "log", "recession-bot", "ex_sharpe_r186.json"), "w"),
              ensure_ascii=False, indent=1, default=float)
    print("saved")
    return 0


if __name__ == "__main__":
    sys.exit(main())
