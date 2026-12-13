"""r221: 팩터 슬리브 6단계(달력 정정 2) — 혼합 10/10 대 단일 20%.

사전등록 projects/recession/prereg.md ## r221.
e = 0.8*(x-rf) + w1*Mom + w2*HML - 0.001*|dw| - (0.005/12)*(w1+w2)
f1 = SR_ex(mix) - SR_ex(Mom20), f2 = SR_ex(mix) - SR_ex(HML20)
판정: A 두 행 f>0, B p_boot<.025(Holm m=2), C 반쪽 둘 다>0, D MDE80<=0.10

달력: r220 의 정정 파서(YYYYMMDD 직접 파싱)를 그대로 쓴다.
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

COST = 0.10
INT_COST = 0.005
BLOCK = 120
REPS = 2000
Z80 = 2.8016
DELTA = 0.10
START = 1927 * 12 + 0
ROWS = {
    "R1": dict(ref="Mom20", seed=221100),
    "R2": dict(ref="HML20", seed=221110),
}


def sr_ex(e):
    s = e.std(ddof=1)
    return float(np.sqrt(12.0) * e.mean() / s) if s else 0.0


def ymd_key(d):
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
            if len(c) <= ci:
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


def account(ws, mats, cost=COST, int_cost=INT_COST):
    """ws = (w_mkt, w_mom, w_hml) 목표 비중. mats = (X, Mom, HML, RF)."""
    X, Mom, HML, RF = mats
    n = len(X)
    rp = np.empty(n)
    turn = np.empty(n)
    w = np.array(ws, float)
    for i in range(n):
        rp[i] = w[0] * X[i] + w[1] * (Mom[i] + RF[i]) + w[2] * (HML[i] + RF[i])
        grow = np.array([1.0 + X[i] / 100.0, 1.0 + (Mom[i] + RF[i]) / 100.0,
                         1.0 + (HML[i] + RF[i]) / 100.0])
        w = w * grow / (1.0 + rp[i] / 100.0)
        dw = float(np.abs(w - np.array(ws, float)).sum())
        turn[i] = dw
        rp[i] -= cost / 100.0 * dw
        rp[i] -= (int_cost / 12.0) * (ws[1] + ws[2])
        w = np.array(ws, float)
    return rp, rp - RF, turn


def cboot(er, eb, block=BLOCK, reps=REPS, seed=0):
    n = len(er)
    nb = n // block
    rng = np.random.default_rng(seed)
    out = np.empty(reps)
    for j in range(reps):
        st = rng.integers(0, n, nb)
        idx = (st[:, None] + np.arange(block)[None, :]) % n
        idx = idx.ravel()
        out[j] = sr_ex(er[idx]) - sr_ex(eb[idx])
    return out


def evaluate(er, eb, seed):
    f = sr_ex(er) - sr_ex(eb)
    out = cboot(er, eb, seed=seed)
    se = float(out.std(ddof=1))
    h = len(er) // 2
    return dict(n=int(len(er)), f=f, p=float((out <= 0.0).mean()), se=se, mde80=Z80 * se,
                sr_ex=float(sr_ex(er)), sr_ex_ref=float(sr_ex(eb)),
                half1=sr_ex(er[:h]) - sr_ex(eb[:h]), half2=sr_ex(er[h:]) - sr_ex(eb[h:])), out


def verdict(ev):
    A = ev["f"] > 0
    B = ev["p"] < .025
    C = ev["half1"] > 0 and ev["half2"] > 0
    D = ev["mde80"] <= DELTA
    if A and B and C and D:
        v = "정보 있음"
    elif A and B and C:
        v = "정보 있음(판별 불가)"
    elif not A:
        v = "정보 없음"
    else:
        v = "미확정"
    return v, dict(A=bool(A), B=bool(B), C=bool(C), D=bool(D))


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
    se_iid = np.sqrt(g0 / n)
    return float(np.sqrt(max(s, 0.0) / n) / se_iid)


def main():
    s = P.us()
    mk = list(s["month"])
    xmap = {int(m): float(v) for m, v in zip(s["month"], s["x"])}
    rfmap = {int(m): float(v) for m, v in zip(s["month"], s["cash"])}
    mom = daily_monthly(os.path.join(RAW, "ff_momentum_daily.csv"), "Mom")
    hml = daily_monthly(os.path.join(RAW, "ff_factors_daily.csv"), "HML")

    months = sorted(m for m in mk if m >= START and m in xmap and m in mom and m in hml)
    X = np.array([xmap[m] for m in months])
    RF = np.array([rfmap[m] for m in months])
    MO = np.array([mom[m] for m in months])
    HM = np.array([hml[m] for m in months])
    mats = (X, MO, HM, RF)

    w = 1.0
    rp0 = np.empty(len(X))
    for i in range(len(X)):
        rp0[i] = w * X[i]
        w = w * (1.0 + X[i] / 100.0) / (1.0 + rp0[i] / 100.0)
        rp0[i] -= COST / 100.0 * abs(w - 1.0)
        w = 1.0
    e0 = rp0 - RF

    out = {"prereg": "r221(사전등록 커밋)", "window": [P.ym(months[0]), P.ym(months[-1])],
           "n_months": int(len(months)), "delta_star": DELTA, "cost_bp": COST,
           "int_cost_annual": INT_COST, "rows": {}, "arms": {}, "sens": {}, "selfcheck": {}}

    arms = {"mix": (0.8, 0.10, 0.10), "Mom20": (0.8, 0.20, 0.0), "HML20": (0.8, 0.0, 0.20)}
    built = {}
    for name, ws in arms.items():
        rp, e, turn = account(ws, mats)
        built[name] = (rp, e, turn)
        out["arms"][name] = dict(w=ws, sr_ex=float(sr_ex(e)), cagr=float(P.cagr(rp)),
                                 mdd=float(P.mdd(rp)), turn_ann=float(turn.mean() * 12.0))
        print(name, "SR_ex %.4f CAGR %.3f MDD %.2f" % (sr_ex(e), P.cagr(rp), P.mdd(rp)))

    for key, cfg in ROWS.items():
        ev, boot = evaluate(built["mix"][1], built[cfg["ref"]][1], cfg["seed"])
        ev.update(ref=cfg["ref"], p_holm=float(min(1.0, ev["p"] * 2)),
                  ci95=[float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))],
                  rho1=rho1(built["mix"][1]), hac=hac_ratio(built["mix"][1]),
                  rho1_ref=rho1(built[cfg["ref"]][1]))
        v, flags = verdict(ev)
        ev["verdict"] = v
        ev["flags"] = flags
        out["rows"][key] = ev
        print(key, cfg["ref"], "f %.4f p %.4f mde %.4f halves %.4f %.4f" % (
            ev["f"], ev["p"], ev["mde80"], ev["half1"], ev["half2"]), v)

    # 배분·폭·비용·하위기간 민감도 (등급 제외)
    d = {}
    for name, ws in (("5_15", (0.8, 0.05, 0.15)), ("15_5", (0.8, 0.15, 0.05)),
                     ("20_20", (0.6, 0.20, 0.20))):
        _, e2, _ = account(ws, mats)
        d[name] = float(sr_ex(e2) - sr_ex(built["mix"][1]))
        d[name + "_vsMom20"] = float(sr_ex(e2) - sr_ex(built["Mom20"][1]))
        d[name + "_vsHML20"] = float(sr_ex(e2) - sr_ex(built["HML20"][1]))
    for c in (0.0, 0.25, 0.50):
        _, e2, _ = account(arms["mix"], mats, cost=c)
        _, eM, _ = account(arms["Mom20"], mats, cost=c)
        _, eH, _ = account(arms["HML20"], mats, cost=c)
        d["cost%.2f" % c] = [float(sr_ex(e2) - sr_ex(eM)), float(sr_ex(e2) - sr_ex(eH))]
    for ic in (0.0, 0.0015, 0.010):
        _, e2, _ = account(arms["mix"], mats, int_cost=ic)
        _, eM, _ = account(arms["Mom20"], mats, int_cost=ic)
        _, eH, _ = account(arms["HML20"], mats, int_cost=ic)
        d["int%.4f" % ic] = [float(sr_ex(e2) - sr_ex(eM)), float(sr_ex(e2) - sr_ex(eH))]
    for st in (1950 * 12, 1990 * 12):
        k = months.index(st)
        d["from%d" % (st // 12)] = [float(sr_ex(built["mix"][1][k:]) - sr_ex(built["Mom20"][1][k:])),
                                    float(sr_ex(built["mix"][1][k:]) - sr_ex(built["HML20"][1][k:]))]
    keep = ~np.array([1929 * 12 + 0 <= m <= 1933 * 12 + 11 for m in months])
    d["no1929_33"] = [float(sr_ex(built["mix"][1][keep]) - sr_ex(built["Mom20"][1][keep])),
                      float(sr_ex(built["mix"][1][keep]) - sr_ex(built["HML20"][1][keep]))]
    # 위약: 두 팩터를 같은 양만큼 순환 이동 (서술만)
    sh = []
    for sft in range(20, 60):
        rp2, e2, _ = account(arms["mix"], (X, np.roll(MO, sft), np.roll(HM, sft), RF))
        sh.append(sr_ex(e2) - sr_ex(built["Mom20"][1]))
    sh = np.array(sh)
    d["placebo_mean"] = float(sh.mean())
    d["placebo_sd"] = float(sh.std(ddof=1))
    d["placebo_pctile"] = float((sh < out["rows"]["R1"]["f"]).mean())
    d["placebo_pos"] = float((sh > 0).mean())
    out["sens"] = d

    # 자기검정
    _, e_id, _ = account((0.8, 0.20, 0.0), mats)
    out["selfcheck"]["identity_mix_equals_ref"] = float(sr_ex(e_id) - sr_ex(built["Mom20"][1]))
    out["selfcheck"]["repro_r220_mom20_sr"] = float(sr_ex(built["Mom20"][1]))
    out["selfcheck"]["repro_r220_hml20_sr"] = float(sr_ex(built["HML20"][1]))
    out["selfcheck"]["b0_sr_ex"] = float(sr_ex(e0))
    out["selfcheck"]["b0_cagr"] = float(P.cagr(rp0))
    out["selfcheck"]["b0_mdd"] = float(P.mdd(rp0))
    out["selfcheck"]["calendar_n"] = int(len(months))
    out["selfcheck"]["calendar_head"] = [P.ym(months[0]), P.ym(months[1])]
    out["selfcheck"]["calendar_tail"] = [P.ym(months[-1])]
    out["selfcheck"]["calendar_consecutive"] = bool(
        all(months[i + 1] - months[i] == 1 for i in range(len(months) - 1)))
    out["selfcheck"]["corr_mkt_mom_hml"] = [[round(float(v), 4) for v in row]
                                            for row in np.corrcoef(np.vstack([X, MO, HM]))]
    out["data_hashes"] = {n: hashlib.md5(open(os.path.join(RAW, f), "rb").read()).hexdigest()
                          for n, f in (("ff_factors_daily", "ff_factors_daily.csv"),
                                       ("ff_momentum_daily", "ff_momentum_daily.csv"),
                                       ("tb3ms_fred", "tb3ms_fred.csv"))}
    os.makedirs(OUT, exist_ok=True)
    js = json.dumps(out, indent=1, ensure_ascii=False, default=float)
    open(os.path.join(OUT, "result.json"), "w", encoding="utf-8").write(js)
    print("md5", hashlib.md5(js.encode("utf-8")).hexdigest())
    print("B0 SR_ex %.4f CAGR %.3f MDD %.2f  n %d  %s~%s" % (
        sr_ex(e0), P.cagr(rp0), P.mdd(rp0), len(months), P.ym(months[0]), P.ym(months[-1])))


if __name__ == "__main__":
    main()
