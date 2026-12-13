"""r209: 60/30/10 계좌에서 금 10%를 자기 10개월 이평으로 재는 규칙.

사전등록 projects/recession/prereg.md ## r209.
e0 = 0.60(x-rf) + 0.30(b-rf) + 0.10(g-rf)
ey = 0.60(x-rf) + 0.30(b-rf) + w*(g-rf) - 0.10*|w-w_prev|,  w = 0.10*s (R1), 0.10*(1-0.5(1-s)) (R2)
f = SR_ex(ey) - SR_ex(e0)
판정 A f>0(두 행), B p_boot<.025(Holm m=2), C 반쪽 둘 다>0, D MDE80<=0.10
"""
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import projx as P  # noqa: E402
import ma_robust as M  # noqa: E402
import bond_leg as B  # noqa: E402

COST = 0.10
BLOCK = 120
REPS = 2000
Z80 = 2.8016
DELTA = 0.10
START = "1969-02"          # 이평 10개월 워밍(금 1968-04 시작) 뒤 첫 달
END = "2026-02"            # 배타. 창 끝 2026-01
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "log", "recession-bot", "gold_sleeve_r209.json")

A_EQUITY, A_BOND, A_GOLD = 0.60, 0.30, 0.10
ROWS = {
    "R1": dict(span=10, partial=1.0, seed=209100),
    "R2": dict(span=10, partial=0.5, seed=209110),
}


def sr_ex(e):
    s = np.std(e, ddof=1)
    return float(np.sqrt(12.0) * np.mean(e) / s) if s else 0.0


def cagr(r):
    g = np.prod(1.0 + r / 100.0)
    return float(100.0 * (g ** (12.0 / len(r)) - 1.0))


def mdd(r):
    c = np.cumprod(1.0 + r / 100.0)
    peak = np.maximum.accumulate(c)
    return float(100.0 * (c / peak - 1.0).min())


def rho1_hac(e, L=12):
    x = e - e.mean()
    r1 = float(np.corrcoef(x[:-1], x[1:])[0, 1])
    n = len(x)
    g0 = float(np.dot(x, x) / n)
    v = g0
    for l in range(1, L + 1):
        w = 1.0 - l / (L + 1.0)
        gl = float(np.dot(x[:-l], x[l:]) / n)
        v += 2.0 * w * gl
    return r1, float(np.sqrt(v / g0))


def gold_monthly():
    by = {}
    with open(os.path.join(RAW, "lbma_gold_pm_1d.csv"), encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            c = line.strip().split(",")
            if len(c) < 2 or not c[1]:
                continue
            try:
                v = float(c[1])
            except ValueError:
                continue
            by[P.mk(c[0])] = v          # 같은 달 뒤 관측이 덮어쓴다 → 월말 마지막
    return by


def build():
    ser = P.us()
    yy = B.dgs10_monthly()
    gold = gold_monthly()
    gmonths = sorted(gold)
    gprice = np.array([gold[m] for m in gmonths], float)
    gser = {"month": np.array(gmonths), "price": gprice,
            "x": np.concatenate(([0.0], 100.0 * (gprice[1:] / gprice[:-1] - 1.0)))}

    xmap = {int(m): float(v) for m, v in zip(ser["month"], ser["x"])}
    rmap = {int(m): float(v) for m, v in zip(ser["month"], ser["cash"])}
    bmap = {}
    for m in ser["month"]:
        m = int(m)
        if m in yy and m + 1 in yy:
            bmap[m] = B.bond_ret(yy[m], yy[m + 1])
    gmap = {int(m): float(v) for m, v in zip(gser["month"], gser["x"])}
    gpmap = {int(m): float(v) for m, v in zip(gser["month"], gprice)}

    lo, hi = P.mk(START), P.mk(END)
    keep = [m for m in gmonths if lo <= m < hi and m in xmap and m in bmap
            and m in rmap and m in gmap and m - 1 in gpmap]
    return dict(month=np.array(keep), x=np.array([xmap[m] for m in keep]),
                rf=np.array([rmap[m] for m in keep]), bond=np.array([bmap[m] for m in keep]),
                gold=np.array([gmap[m] for m in keep]), gprice=gprice, gmonths=gmonths)


def gold_weights(samp, span, partial, cost=COST):
    gm = list(samp["gmonths"])
    pos = {m: i for i, m in enumerate(gm)}
    idx = np.array([pos[m] for m in samp["month"]])
    gser = {"price": samp["gprice"]}
    w_all = M.weights_long(gser, span=span, band=0.0, hold=1, delay=1, partial=partial)
    s = np.array([w_all[i] for i in idx], float)
    w = A_GOLD * s
    return w, s


def legs(samp, w, cost=COST):
    er = samp["x"] - samp["rf"]
    br = samp["bond"] - samp["rf"]
    gr = samp["gold"] - samp["rf"]
    prev = np.concatenate(([A_GOLD * 1.0], w[:-1]))
    dw = cost * np.abs(w - prev)
    e0 = A_EQUITY * er + A_BOND * br + A_GOLD * gr
    ey = A_EQUITY * er + A_BOND * br + w * gr - dw
    return e0, ey, w


def boot_pair(ey, e0, block=BLOCK, reps=REPS, seed=0):
    rng = np.random.default_rng(seed)
    n = len(ey)
    nb = int(np.ceil(n / block))
    out = np.empty(reps)
    hi = n - block
    for r in range(reps):
        st = rng.integers(0, hi + 1, size=nb)
        idx = np.concatenate([np.arange(s, s + block) for s in st])[:n]
        out[r] = sr_ex(ey[idx]) - sr_ex(e0[idx])
    return out


def judge(samp, span, partial, seed, cost=COST, block=BLOCK, reps=REPS):
    w, s = gold_weights(samp, span, partial, cost)
    e0, ey, w = legs(samp, w, cost)
    f = sr_ex(ey) - sr_ex(e0)
    out = boot_pair(ey, e0, block=block, reps=reps, seed=seed)
    se = float(out.std(ddof=1))
    h = len(ey) // 2
    r1, hac = rho1_hac(ey)
    return dict(n=int(len(ey)), f=f, p=float((out <= 0.0).mean()), se=se, mde80=Z80 * se,
                sr_y=sr_ex(ey), sr_b=sr_ex(e0),
                half1=sr_ex(ey[:h]) - sr_ex(e0[:h]),
                half2=sr_ex(ey[h:]) - sr_ex(e0[h:]),
                q025=float(np.quantile(out, .025)), q975=float(np.quantile(out, .975)),
                rho1=r1, hac_ratio=hac,
                cagr_y=cagr(ey + samp["rf"]), cagr_b=cagr(e0 + samp["rf"]),
                mdd_y=mdd(ey + samp["rf"]), mdd_b=mdd(e0 + samp["rf"]),
                vol_y=float(np.std(ey + samp["rf"], ddof=1) * np.sqrt(12.0)),
                vol_b=float(np.std(e0 + samp["rf"], ddof=1) * np.sqrt(12.0)),
                gold_w_mean=float(np.mean(w)), exit_months=int(np.sum(s < 1.0 - 1e-12)),
                switches=int(np.sum(s[1:] != s[:-1]))), s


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


def oracle(samp):
    w = np.where(samp["gold"] > 0, A_GOLD, 0.0)
    e0, ey, _ = legs(samp, w)
    return float(sr_ex(ey) - sr_ex(e0))


def placebo(samp, span, partial, seeds=range(209200, 209240)):
    w, s = gold_weights(samp, span, partial)
    n = len(w)
    e0, _, _ = legs(samp, w)
    fs = []
    for sd in seeds:
        rng = np.random.default_rng(sd)
        k = int(rng.integers(1, n - 1))
        wp = np.roll(w, k)
        _, ey, _ = legs(samp, wp)
        fs.append(sr_ex(ey) - sr_ex(e0))
    return float(np.mean(fs)), float(np.std(fs, ddof=1)), fs


def main():
    samp = build()
    res = {"meta": dict(n=int(len(samp["month"])), start=P.ym(int(samp["month"][0])),
                        end=P.ym(int(samp["month"][-1])), cost=COST, block=BLOCK, reps=REPS,
                        delta_star=DELTA, start_lock=START,
                        w=dict(eq=A_EQUITY, bond=A_BOND, gold=A_GOLD),
                        x_mean=float(np.mean(samp["x"])), rf_mean=float(np.mean(samp["rf"])),
                        bond_mean=float(np.mean(samp["bond"])),
                        gold_mean=float(np.mean(samp["gold"])))}

    res["rows"] = {}
    sig = {}
    for k, cfg in ROWS.items():
        ev, s = judge(samp, cfg["span"], cfg["partial"], cfg["seed"])
        v, fl = verdict(ev)
        ev["verdict"] = v
        ev["flags"] = fl
        res["rows"][k] = ev
        sig[k] = s

    # 자기검정 1: 금 항상 보유(s=1)면 f=0
    ones = np.ones(len(samp["month"]))
    e0, ey, _ = legs(samp, A_GOLD * ones)
    res["identity_hold"] = float(abs(sr_ex(ey) - sr_ex(e0)))
    # 자기검정 2: 비용 0에서 가중이 같으면 f=0
    e0, ey, _ = legs(samp, A_GOLD * ones, cost=0.0)
    res["identity_equal_w"] = float(abs(sr_ex(ey) - sr_ex(e0)))
    # 오라클
    res["oracle"] = oracle(samp)

    # 벤치마크: B0(SPX TR 100%), 상시 금 계좌
    r0 = samp["x"]
    res["B0"] = dict(sr_ex=sr_ex(r0 - samp["rf"]), cagr=cagr(r0), mdd=mdd(r0),
                     vol=float(np.std(r0, ddof=1) * np.sqrt(12.0)))
    e0_all, _, _ = legs(samp, A_GOLD * np.ones(len(samp["month"])))
    res["always_gold"] = dict(sr_ex=sr_ex(e0_all), cagr=cagr(e0_all + samp["rf"]),
                              mdd=mdd(e0_all + samp["rf"]),
                              vol=float(np.std(e0_all + samp["rf"], ddof=1) * np.sqrt(12.0)))

    # 위약(순환 이동)
    pl = {}
    for k, cfg in ROWS.items():
        mu, sd, fs = placebo(samp, cfg["span"], cfg["partial"])
        obs = res["rows"][k]["f"]
        pl[k] = dict(mean=mu, sd=sd, quantile=float(np.mean(np.array(fs) <= obs)), n=len(fs))
    res["placebo"] = pl

    # 민감도(등급 제외)
    sens = {}
    for cost in (0.0, 0.25, 0.50):
        sens["cost_%g" % cost] = {k: judge(samp, c["span"], c["partial"],
                                          c["seed"] + 500, cost=cost)[0]["f"] for k, c in ROWS.items()}
    for span, tag in ((6, "ma6"), (12, "ma12")):
        sens[tag] = {k: judge(samp, span, c["partial"], c["seed"] + 700)[0]["f"] for k, c in ROWS.items()}
    for part, tag in ((0.25, "partial025"),):
        sens[tag] = judge(samp, 10, part, 209120)[0]["f"]
    for start, tag in (("1990-01", "from1990"), ("2000-01", "from2000")):
        lo, hi = P.mk(start), P.mk(END)
        keep = (samp["month"] >= lo) & (samp["month"] < hi)
        sub = {k: v[keep] for k, v in samp.items() if isinstance(v, np.ndarray) and len(v) == len(keep)}
        sub["gmonths"] = samp["gmonths"]
        sub["gprice"] = samp["gprice"]
        sens[tag] = {k: judge(sub, c["span"], c["partial"], c["seed"] + 900)[0]["f"] for k, c in ROWS.items()}
    res["sensitivity"] = sens

    blob = json.dumps(res, sort_keys=True, ensure_ascii=False)
    res["md5"] = hashlib.md5(blob.encode("utf-8")).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1, sort_keys=True)
    print(json.dumps({k: res[k] for k in ("meta", "rows", "B0", "always_gold", "oracle",
                                          "identity_hold", "identity_equal_w", "placebo",
                                          "sensitivity", "md5")},
                     ensure_ascii=False, indent=1))
    print("WROTE", OUT)


if __name__ == "__main__":
    main()
