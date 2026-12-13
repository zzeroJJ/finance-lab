"""r208: 국가 ETF 단면 12개월 모멘텀 상위 N개국이 16개국 동일가중을 이기는가.

사전등록 projects/recession/prereg.md ## r208.
e_t = w_t*(x_t - rf_t) - 0.10*|w_t - w_{t-1}|   (퍼센트, 편도 10bp)
f   = SR_ex(상위 N) - SR_ex(16개국 동일가중)
판정: A f>0 두 행, B p_boot<.025(Holm m=2), C 반쪽 둘 다>0, D MDE80<=0.15
"""
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import world as W  # noqa: E402
import cash_leg as CL  # noqa: E402

ETFDIR = os.path.join(W.RAW, "country_etf_20261210")
OUT = os.path.join(ROOT, "log", "recession-bot", "country_xsect_r208.json")
COST = 0.10
BLOCK = 24
REPS = 2000
Z80 = 2.8016
DELTA = 0.15
JLO = W.mk("1998-01")
JHI = W.mk("2026-11")          # 배타. 마지막 판정 창 2026-10
FORM = 12
SEED = {"R1": 208100, "R2": 208110}
PLACEBO_SEED = 208200

MONTHLY16 = ["EWA", "EWC", "EWD", "EWG", "EWH", "EWI", "EWJ", "EWL",
             "EWM", "EWN", "EWO", "EWP", "EWQ", "EWS", "EWU", "EWW"]
EXTRA3 = ["EWT", "EWY", "EWZ"]
ROWS = {"R1": 3, "R2": 6}


def load(tickers):
    prices = {}
    for c in tickers:
        p = W.px_monthly(os.path.join(ETFDIR, c + ".csv"))
        prices[c] = {m: v for m, v in p.items() if m <= W.mk("2026-11")}
    return prices


def matrix(prices, tickers):
    common = None
    for c in tickers:
        ks = set(prices[c])
        common = ks if common is None else (common & ks)
    months = np.array(sorted(common))
    mat = np.array([[prices[c][int(m)] for c in tickers] for m in months])
    return months, mat


def sr_ex(e):
    s = e.std(ddof=1)
    return float(np.sqrt(12.0) * e.mean() / s) if s > 0 else 0.0


def build(months, mat, rf, n_hold, form=FORM, cost=COST, jlo=JLO, jhi=JHI, selector=None):
    """selector(rank_vals) -> bool mask. 기본은 상위 n_hold."""
    index = {int(m): i for i, m in enumerate(months)}
    er, eb, rs, rf_v, ms, ws = [], [], [], [], [], []
    prev_w = None
    cnt = np.zeros(mat.shape[1])
    for i, m in enumerate(months):
        m = int(m)
        if i + 1 >= len(months):
            break
        j = i + 1
        if m < jlo or m >= jhi:
            continue
        if m - form not in index:
            continue
        base = index[m - form]
        mom = mat[i] / mat[base] - 1.0
        if selector is None:
            order = np.argsort(-mom)
            hold = np.zeros(len(mom))
            hold[order[:n_hold]] = 1.0
        else:
            hold = selector(mom).astype(float)
        w = hold / hold.sum()
        if prev_w is None:
            dw = 0.0
        else:
            dw = float(np.abs(w - prev_w).sum())
        prev_w = w
        x = 100.0 * (mat[j] / mat[i] - 1.0)
        r = float(rf[m])
        e = float(w @ (x - r)) - cost * float(dw)
        b = float((x - r).mean())
        er.append(e)
        eb.append(b)
        rs.append(r)
        ms.append(m)
        ws.append(w)
        cnt += hold
    return dict(month=np.array(ms), er=np.array(er), eb=np.array(eb),
                rf=np.array(rs), w=np.array(ws), count=cnt)


def boot(er, eb, seed, block=BLOCK, reps=REPS):
    n = len(er)
    nb = n // block
    rt = er[: nb * block].reshape(nb, block)
    bt = eb[: nb * block].reshape(nb, block)
    rng = np.random.default_rng(seed)
    out = np.empty(reps)
    for k in range(reps):
        pick = rng.integers(0, nb, nb)
        out[k] = sr_ex(rt[pick].ravel()) - sr_ex(bt[pick].ravel())
    return out


def judge(d, seed, block=BLOCK):
    er, eb = d["er"], d["eb"]
    f = sr_ex(er) - sr_ex(eb)
    bs = boot(er, eb, seed, block=block)
    se = float(bs.std(ddof=1))
    h = len(er) // 2
    acc = d["rf"] + er
    bacc = d["rf"] + eb
    return dict(n=int(len(er)), start=W.ym(int(d["month"][0])), end=W.ym(int(d["month"][-1])),
                f=float(f), p=float((bs <= 0.0).mean()), se=se, mde80=float(Z80 * se),
                sr_ex=sr_ex(er), sr_ex_b0=sr_ex(eb),
                half1=float(sr_ex(er[:h]) - sr_ex(eb[:h])),
                half2=float(sr_ex(er[h:]) - sr_ex(eb[h:])),
                q025=float(np.quantile(bs, .025)), q975=float(np.quantile(bs, .975)),
                cagr=CL.cagr(acc), cagr_b0=CL.cagr(bacc),
                mdd=CL.mdd(acc), mdd_b0=CL.mdd(bacc),
                rho1=float(np.corrcoef(er[:-1], er[1:])[0, 1]))


def verdict(ev):
    A = ev["f"] > 0
    Bc = ev["p"] < .025
    C = ev["half1"] > 0 and ev["half2"] > 0
    Dd = ev["mde80"] <= DELTA
    if A and Bc and C and Dd:
        v = "정보 있음"
    elif A and Bc and C:
        v = "정보 있음(판별 불가)"
    elif not A:
        v = "정보 없음"
    else:
        v = "미확정"
    return v, dict(A=bool(A), B=bool(Bc), C=bool(C), D=bool(Dd))


def holm(ps):
    m = len(ps)
    order = sorted(range(m), key=lambda i: ps[i])
    adj = [0.0] * m
    run = 0.0
    for rank, i in enumerate(order):
        run = min(1.0, max(run, (m - rank) * ps[i]))
        adj[i] = run
    return adj


def main():
    rf = CL.load_rf_monthly()
    tick16 = MONTHLY16
    prices = load(tick16 + EXTRA3)
    months, mat = matrix(prices, tick16)

    res = {}
    ev = {}
    for rid, n_hold in ROWS.items():
        d = build(months, mat, rf, n_hold)
        ev[rid] = judge(d, SEED[rid])
        v, cond = verdict(ev[rid])
        ev[rid]["verdict"] = v
        ev[rid]["cond"] = cond
        ev[rid]["expo"] = float(d["w"].sum(axis=1).mean())
        ev[rid]["turnover"] = float(np.mean([np.abs(d["w"][k] - d["w"][k - 1]).sum() for k in range(1, len(d["w"]))]))
        ev[rid]["top_count"] = {c: int(k) for c, k in zip(tick16, d["count"])}
        res[rid] = d
    adj = holm([ev["R1"]["p"], ev["R2"]["p"]])
    for rid, a in zip(["R1", "R2"], adj):
        ev[rid]["p_holm"] = float(a)

    out = {"rows": ev}

    # 자기검정 1: N=16 항등식
    d16 = build(months, mat, rf, 16)
    out["id_n16"] = float(sr_ex(d16["er"]) - sr_ex(d16["eb"]))
    # 자기검정 2: 비용 0에서 동일가중
    deq = build(months, mat, rf, 16, cost=0.0)
    out["id_eq_cost0"] = float(sr_ex(deq["er"]) - sr_ex(deq["eb"]))
    # 기준선 창 값
    out["b0"] = dict(sr_ex=ev["R1"]["sr_ex_b0"], n=ev["R1"]["n"],
                     start=ev["R1"]["start"], end=ev["R1"]["end"])

    # 오라클: 다음 달 수익 상위 N을 미리 아는 판
    index = {int(m): i for i, m in enumerate(months)}
    for rid, n_hold in ROWS.items():
        er, eb, ms = [], [], []
        for i, m in enumerate(months):
            m = int(m)
            if i + 1 >= len(months) or m < JLO or m >= JHI:
                continue
            x = 100.0 * (mat[i + 1] / mat[i] - 1.0)
            order = np.argsort(-x)
            hold = np.zeros(len(x))
            hold[order[:n_hold]] = 1.0
            w = hold / hold.sum()
            r = float(rf[m])
            er.append(float(w @ (x - r)))
            eb.append(float((x - r).mean()))
            ms.append(m)
        out["oracle_" + rid] = float(sr_ex(np.array(er)) - sr_ex(np.array(eb)))
    del index

    # 위약: 매월 순위 무작위 재배치(구성 보존)
    rng = np.random.default_rng(PLACEBO_SEED)
    for rid, n_hold in ROWS.items():
        draws = np.empty(500)
        for k in range(500):
            def sel(mom, rng=rng, n=n_hold):
                perm = rng.permutation(len(mom))
                hold = np.zeros(len(mom))
                hold[perm[:n]] = 1.0
                return hold
            d = build(months, mat, rf, n_hold, selector=sel)
            draws[k] = sr_ex(d["er"]) - sr_ex(d["eb"])
        obs = ev[rid]["f"]
        out["placebo_" + rid] = dict(mean=float(draws.mean()), sd=float(draws.std(ddof=1)),
                                      share_ge=float((draws >= obs).mean()),
                                      q95=float(np.quantile(draws, .95)))

    # 민감도: 19개국
    months19, mat19 = matrix(prices, tick16 + EXTRA3)
    lo19 = W.mk("2001-08")
    for rid, n_hold in ROWS.items():
        d = build(months19, mat19, rf, n_hold, jlo=lo19)
        f = sr_ex(d["er"]) - sr_ex(d["eb"])
        out["s19_" + rid] = dict(f=float(f), sr_ex=sr_ex(d["er"]), sr_ex_b0=sr_ex(d["eb"]),
                                 n=int(len(d["er"])), start=W.ym(int(d["month"][0])),
                                 end=W.ym(int(d["month"][-1])))
    # 민감도: 형성 6·3개월
    for form in (6, 3):
        for rid, n_hold in ROWS.items():
            d = build(months, mat, rf, n_hold, form=form)
            out["form%d_%s" % (form, rid)] = float(sr_ex(d["er"]) - sr_ex(d["eb"]))
    # 민감도: 비용
    for cost in (0.0, 0.25, 0.50):
        for rid, n_hold in ROWS.items():
            d = build(months, mat, rf, n_hold, cost=cost)
            out["cost%02d_%s" % (int(cost * 100), rid)] = float(sr_ex(d["er"]) - sr_ex(d["eb"]))
    # 민감도: 10년 단위
    for rid, n_hold in ROWS.items():
        dec = {}
        for lo in range(1998, 2027, 10):
            d = build(months, mat, rf, n_hold, jlo=W.mk("%d-01" % lo), jhi=W.mk("%d-01" % (lo + 10)))
            if len(d["er"]) > 30:
                dec[str(lo)] = float(sr_ex(d["er"]) - sr_ex(d["eb"]))
        out["decade_" + rid] = dec

    blob = json.dumps(out, sort_keys=True, ensure_ascii=False)
    out["md5"] = hashlib.md5(blob.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
