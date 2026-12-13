"""r201: 인플레이션 조정 실질 기준에서도 이평선10 계열의 초과 샤프 우위가 남는가.

사전등록 projects/recession/prereg.md ## r201.
명목 초과수익 e_t (%p/월) -> 실질 z_t = 100*((1+e/100)/(1+pi/100) - 1)
주 통계량 f_real = SR_ex(z_규칙) - SR_ex(z_B0), SR_ex(a)=sqrt(12)*mean/sd
판정 A f>0, B p_boot<.025(Holm m=2), C 반쪽 둘 다>0, D MDE80<=0.10
"""
import csv
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import projx as P  # noqa: E402
import ex_sharpe as X  # noqa: E402  (sr_ex, ex_account, boot, weights, verdict)
import ma_robust as M  # noqa: E402

RAW = os.path.join(ROOT, "data", "raw")
COST = 0.10
BLOCK = 120
REPS = 2000
SEED = 201000
SEED_ORACLE = 201099
Z80 = 2.8016

ROWS = {
    "r149": dict(span=8, band=0.0, hold=1, delay=1, partial=1.0),
    "r154": dict(span=10, band=0.0, hold=1, delay=1, partial=0.5),
}
REF019 = dict(span=10, band=0.0, hold=1, delay=1, partial=1.0)
R186 = {"r149": 0.087788, "r154": 0.106181}


def cpi_shiller():
    out = {}
    with open(os.path.join(RAW, "shiller_ie_data_monthly.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            try:
                out[P.mk(r["month"] + "-01")] = float(r["cpi"])
            except (TypeError, ValueError):
                continue
    return out


def cpi_alfred_latest():
    """관측별 최신 빈티지(realtime_start 최대) 값. 교차 확인용."""
    best = {}
    with open(os.path.join(RAW, "cpiaucsl_alfred_vintages.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            try:
                v = float(r["value"])
            except (TypeError, ValueError):
                continue
            d = r["observation_date"]
            k = P.mk(d)
            rs = r["realtime_start"]
            if k not in best or rs > best[k][0]:
                best[k] = (rs, v)
    return {k: v for k, (_, v) in best.items()}


def infl(months, cpi):
    """월별 인플레이션 %(CPI 변화율). 직전 달 값이 없으면 0이 아니라 마지막 값으로 채운다."""
    out = np.zeros(len(months))
    last = 0.0
    prev = None
    for i, m in enumerate(months):
        v = cpi.get(int(m))
        if v is None:
            out[i] = last
            continue
        if prev is not None and prev > 0:
            last = 100.0 * (v / prev - 1.0)
        prev = v
        out[i] = last
    return out


def real_excess(e, pi):
    """초과수익 e는 이미 r-rf다. 실질 초과수익 = (r-rf)/(1+pi/100) (pi는 %)."""
    return e / (1.0 + pi / 100.0)


def real_total(r, pi):
    """총수익(계좌 복리 경로)의 실질 환산."""
    return 100.0 * ((1.0 + r / 100.0) / (1.0 + pi / 100.0) - 1.0)


deflate = real_excess


def sr(a):
    s = a.std(ddof=1)
    return float(np.sqrt(12.0) * a.mean() / s) if s else 0.0


def judge(zr, zb, seed=SEED, block=BLOCK, reps=REPS):
    f = sr(zr) - sr(zb)
    b = X.boot(zr, zb, block=block, reps=reps, seed=seed)
    se = float(b.std(ddof=1))
    h = len(zr) // 2
    return dict(n=int(len(zr)), f=f, p=float((b <= 0.0).mean()), se=se,
                mde80=float(Z80 * se), sr_ex=sr(zr), sr_ex_b0=sr(zb),
                half1=sr(zr[:h]) - sr(zb[:h]), half2=sr(zr[h:]) - sr(zb[h:]),
                q025=float(np.quantile(b, .025)), q975=float(np.quantile(b, .975)))


def account_nom(ser, w, cost=COST):
    prev = np.concatenate(([w[0]], w[:-1]))
    return w * ser["x"] + (1.0 - w) * ser["cash"] - cost * np.abs(w - prev)


def main():
    ser = P.us()
    months = ser["month"]
    cpi = cpi_shiller()
    pi = infl(months, cpi)
    b0_nom = ser["x"] - ser["cash"]
    b0_real = deflate(b0_nom, pi)
    print("months %d %s~%s  B0 SR_ex nominal %.4f real %.4f  pi mean %.4f sd %.4f"
          % (len(months), P.ym(int(months[0])), P.ym(int(months[-1])),
             sr(b0_nom), sr(b0_real), pi.mean(), pi.std(ddof=1)))

    res = {"id": "r201", "window": "1927-12~2026-09", "n": int(len(months)),
           "window_end": "2026-09", "cost_bp": 10, "block": BLOCK, "reps": REPS,
           "seeds": {"boot": SEED, "oracle": SEED_ORACLE}, "delta_star": 0.10,
           "cpi": "shiller_ie_data_monthly.cpi", "pi_mean": float(pi.mean()),
           "pi_sd": float(pi.std(ddof=1))}

    rows = {}
    nom_repro = {}
    for k, spec in ROWS.items():
        w = X.weights(ser, spec)
        e_nom = X.ex_account(ser, w, COST)
        zr = deflate(e_nom, pi)
        ev = judge(zr, b0_real)
        v, cond = X.verdict(ev)
        # 명목 재현 (r186 값 확인)
        nom = judge(e_nom, b0_nom)
        nom_repro[k] = dict(f=nom["f"], p=nom["p"], sr_ex=nom["sr_ex"], sr_ex_b0=nom["sr_ex_b0"])
        # 실질 계좌 복리·낙폭
        r_acc_real = real_total(account_nom(ser, w), pi)
        ev.update(dict(verdict=v, cond=cond, expo=float(w.mean()),
                       turnover=float(np.mean(np.abs(w - np.concatenate(([w[0]], w[:-1]))))),
                       cagr_real_real=P.cagr(r_acc_real), mdd_real=P.mdd(r_acc_real),
                       f_nominal=nom["f"], sr_ex_nominal=nom["sr_ex"],
                       sr_ex_real=ev["sr_ex"], sr_ex_real_b0=ev["sr_ex_b0"]))
        rows[k] = ev
        print("%s f_real %+.4f p %.4f halves %+.4f/%+.4f SR_ex_real %.4f B0 %.4f MDE80 %.4f "
              "| nom f %+.4f SR_ex %.4f | real CAGR %.3f MDD %.2f"
              % (k, ev["f"], ev["p"], ev["half1"], ev["half2"], ev["sr_ex"], ev["sr_ex_b0"],
                 ev["mde80"], nom["f"], nom["sr_ex"], ev["cagr_real_real"], ev["mdd_real"]))
    # Holm m=2
    order = sorted(rows, key=lambda k: rows[k]["p"])
    m, run = len(order), 0.0
    for i, k in enumerate(order):
        run = min(1.0, max(run, (m - i) * rows[k]["p"]))
        rows[k]["holm"] = run
        rows[k]["verdict"], rows[k]["cond"] = X.verdict(rows[k])
    res["rows"] = rows
    res["repro_nominal"] = nom_repro
    res["repro_ok"] = all(round(nom_repro[k]["f"], 4) == round(R186[k], 4) for k in ROWS)

    b0_real_cagr = P.cagr(real_total(ser["x"], pi))
    b0_real_mdd = P.mdd(real_total(ser["x"], pi))
    res["b0"] = dict(sr_ex_real=float(sr(b0_real)), sr_ex_nominal=float(sr(b0_nom)),
                     cagr_real=float(b0_real_cagr), mdd_real=float(b0_real_mdd))
    print("B0 real CAGR %.3f MDD %.2f" % (b0_real_cagr, b0_real_mdd))

    # 항등식 1: pi=0 이면 f_real == f_nom
    z0 = deflate(b0_nom, np.zeros_like(pi))
    id1 = float(np.max(np.abs(z0 - b0_nom)))
    # 항등식 2: pi 상수면 SR 불변
    w154 = X.weights(ser, ROWS["r154"])
    e154 = X.ex_account(ser, w154, COST)
    id2 = float(abs(sr(deflate(e154, np.full_like(pi, pi.mean()))) - sr(e154)))
    print("identity pi=0 %.2e   identity const-pi SR diff %.2e" % (id1, id2))
    res["identity_pi0"] = id1
    res["identity_constpi"] = id2

    # ESS (행 사이 상관) -> 2행이면 정의상 1
    ess, rbar = P.ess([deflate(X.ex_account(ser, X.weights(ser, ROWS[k])), pi) for k in ROWS])
    res["ess"] = dict(ess=float(ess), rbar=float(rbar))
    print("ESS %.3f (rbar %.3f)" % (ess, rbar))

    # 오라클: r019 노출의 실질 초과수익에 +0.30 %p/월
    w019 = X.weights(ser, REF019)
    e019 = X.ex_account(ser, w019, COST)
    zr_o = deflate(e019, pi) + 0.30
    orc = judge(zr_o, b0_real, seed=SEED_ORACLE)
    print("oracle f_real %+.4f p %.4f" % (orc["f"], orc["p"]))
    res["oracle"] = orc

    # 위양성: 노출을 12개월 블록으로 섞은 가짜 규칙 40개
    rng = np.random.default_rng(201111)
    nb = len(months) // 12
    wblk = w154[: nb * 12].reshape(nb, 12)
    pos = []
    for j in range(40):
        pick = rng.integers(0, nb, nb)
        wj = np.concatenate((wblk[pick].ravel(), w154[nb * 12:]))
        za = deflate(X.ex_account(ser, wj, COST), pi)
        pos.append(sr(za) - sr(b0_real))
    pa = np.array(pos)
    fp = float(np.mean(pa > 0))
    print("false positive %.3f (mean f %+.4f sd %.4f q90 %+.4f max %+.4f)" % (fp, float(pa.mean()), float(pa.std(ddof=1)), float(np.quantile(pa, .90)), float(pa.max())))
    res["false_positive"] = dict(rate=fp, mean=float(pa.mean()), sd=float(pa.std(ddof=1)),
                                 q90=float(np.quantile(pa, .90)), mx=float(pa.max()), mn=float(pa.min()), reps=40)

    # 강건성 (판정 밖)
    rob = {}
    for k, spec in ROWS.items():
        w = X.weights(ser, spec)
        zr = deflate(X.ex_account(ser, w, COST), pi)
        r = {}
        for blk in (36, 60):
            e = judge(zr, b0_real, block=blk)
            r["blk%d" % blk] = dict(f=e["f"], p=e["p"])
        for c in (0.0, 0.25, 0.50):
            e = judge(deflate(X.ex_account(ser, w, c), pi), b0_real)
            r["cost%.2f" % c] = dict(f=e["f"], p=e["p"])
        ms = np.array([P.ym(int(mm)) for mm in months])
        for lab, lo, hi in (("ex2933", None, None), ("1973", "1973-01", "1982-12"),
                            ("1950", "1950-01", "9999-99"), ("1988", "1988-01", "9999-99"),
                            ("2020", "2020-01", "9999-99")):
            if lab == "ex2933":
                keep = ~((ms >= "1929-08") & (ms <= "1933-03"))
            else:
                keep = (ms >= lo) & (ms <= hi)
            e = judge(zr[keep], b0_real[keep])
            r[lab] = dict(f=e["f"], p=e["p"], n=e["n"])
        # 실질 계좌 복리 비교
        r["account"] = dict(cagr_real=float(P.cagr(real_total(account_nom(ser, w), pi))),
                            mdd_real=float(P.mdd(real_total(account_nom(ser, w), pi))),
                            cagr_nominal=float(P.cagr(account_nom(ser, w))))
        rob[k] = r
    res["robust"] = rob
    for k in ROWS:
        print("%s rob ex2933 %+.4f 1973 %+.4f 1950 %+.4f 1988 %+.4f 2020 %+.4f | cagr_real %.3f"
              % (k, rob[k]["ex2933"]["f"], rob[k]["1973"]["f"], rob[k]["1950"]["f"],
                 rob[k]["1988"]["f"], rob[k]["2020"]["f"], rob[k]["account"]["cagr_real"]))

    # CPIAUCSL 교차 확인 (1948-02~): 관측 최신 빈티지
    cpi2 = cpi_alfred_latest()
    pi2 = infl(months, cpi2)
    cross = {}
    keep = months >= P.mk("1948-02-01")
    for k, spec in ROWS.items():
        w = X.weights(ser, spec)
        zr = deflate(X.ex_account(ser, w, COST), pi2)
        zb = deflate(b0_nom, pi2)
        f_all = sr(zr) - sr(zb)
        cross[k] = dict(f_full=float(f_all), f_window=float(sr(zr[keep]) - sr(zb[keep])))
        print("%s CPI-U 교차 f(전 구간) %+.4f f(1948-02~) %+.4f" % (k, f_all, cross[k]["f_window"]))
    res["cross_cpiaucsl"] = cross

    # 결정성
    w154b = X.weights(ser, ROWS["r154"])
    det = float(abs(judge(deflate(X.ex_account(ser, w154b, COST), pi), b0_real)["f"]
                    - rows["r154"]["f"]))
    res["determinism"] = det
    print("determinism %.2e" % det)

    out = os.path.join(ROOT, "log", "recession-bot", "real_terms_r201.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
    with open(os.path.join(HERE, "..", "experiments", "r201", "result.json"), "w",
              encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
    print("saved", out)


if __name__ == "__main__":
    main()
