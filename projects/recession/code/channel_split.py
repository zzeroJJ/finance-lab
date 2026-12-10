"""r183: 이평선10 시점 몫의 채널 분해 — 평균(고점 매도) 대 분산(방어).

사전등록 projects/recession/prereg.md ## r183.
계좌: r_t = k/12 + w_t*(x_t - k/12) - 0.10*|w_t - w_{t-1}|, k = 3.244 (연 %)
대조: c* = k/12 + wbar*(x_t - k/12), wbar = 규칙 평균 노출 (전표본)
분해: a_mean = sqrt12*(mu_r - mu_c)/sd_c,  a_var = sqrt12*mu_r*(1/sd_r - 1/sd_c)
      a_mean + a_var = SR_r - SR_c = f_timing,  sh_var = a_var / f_timing
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import projx as P  # noqa: E402
import ma_robust as M  # noqa: E402
import rf_leg as R  # noqa: E402

COST = 0.1
KAPPA = 3.244
KMON = round(KAPPA, 3) / 12.0
BLOCK = 120
REPS = 2000
SEED = 183000
REPS_FP = 40
OUT = os.path.join(P.ROOT, "log", "recession-bot", "channel_split_r183.json")


def load():
    ser = P.us()
    x = np.asarray(ser["x"], dtype=float)
    rf = np.asarray(ser["cash"], dtype=float)
    w = np.asarray(M.weights_long(ser, span=10, band=0.0, hold=1, delay=1, partial=1.0), dtype=float)
    return ser, x, rf, w


def account(w, x, k, cost=COST):
    prev = np.concatenate(([w[0]], w[:-1]))
    return k + w * (x - k) - cost * np.abs(w - prev)


def sr(r, k=None):
    r = np.asarray(r, dtype=float)
    s = r.std(ddof=1)
    return float(np.sqrt(12.0) * r.mean() / s) if s else 0.0


def split(r, c):
    """채널 분해. 반환값 단위는 샤프."""
    r = np.asarray(r, dtype=float)
    c = np.asarray(c, dtype=float)
    mu_r, mu_c = float(r.mean()), float(c.mean())
    sd_r, sd_c = float(r.std(ddof=1)), float(c.std(ddof=1))
    a_mean = float(np.sqrt(12.0) * (mu_r - mu_c) / sd_c)
    a_var = float(np.sqrt(12.0) * mu_r * (1.0 / sd_r - 1.0 / sd_c))
    f = sr(r) - sr(c)
    return dict(mu_r=mu_r, mu_c=mu_c, sd_r=sd_r, sd_c=sd_c,
                sr_r=sr(r), sr_c=sr(c), f=f,
                a_mean=a_mean, a_var=a_var,
                sh_var=(a_var / f) if f > 0 else float("nan"))


def main():
    ser, x, rf, w = load()
    n = len(x)
    k = KMON
    r = account(w, x, k)
    wbar = float(w.mean())
    c = k + wbar * (x - k)

    base = split(r, c)
    dec = {
        "n": n, "start": str(ser["month"][0]), "end": str(ser["month"][-1]),
        "wbar": wbar, "flips": int(np.sum(np.abs(np.diff(w)) > 0)), "cost": COST, "kappa": KAPPA,
        **base,
    }

    # 재현 검사 (r177·r182)
    g = R.fit_g(r, x, k)
    dec["repro"] = dict(sr=round(sr(r), 6), sr_cdd=round(P.sr(k + g * (x - k)), 6),
                        g=g, sr_cstar=round(P.sr(c), 6))

    # 반쪽 (wbar 전표본 고정)
    h = n // 2
    dec["half"] = [split(r[:h], c[:h]), split(r[h:], c[h:])]

    # 블록 부트스트랩 (B=2000, 120개월 짝 블록)
    nb = n // BLOCK
    rt = r[:nb * BLOCK].reshape(nb, BLOCK)
    ct = c[:nb * BLOCK].reshape(nb, BLOCK)
    rng = np.random.default_rng(SEED)
    fb = np.empty(REPS)
    sb = np.empty(REPS)
    am = np.empty(REPS)
    for j in range(REPS):
        pick = rng.integers(0, nb, nb)
        rr = rt[pick].ravel()
        cc = ct[pick].ravel()
        s = split(rr, cc)
        fb[j] = s["f"]
        am[j] = s["a_mean"]
        sb[j] = s["a_var"] / s["f"] if s["f"] > 0 else np.nan
    ok = ~np.isnan(sb)
    dec["boot"] = dict(B=REPS, block=BLOCK, seed=SEED,
                       f_mean=float(fb.mean()), f_sd=float(fb.std(ddof=1)),
                       p_main=float((fb <= 0).mean()),
                       f_q025=float(np.quantile(fb, 0.025)),
                       sh_mean=float(np.nanmean(sb)), sh_q025=float(np.nanquantile(sb, 0.025)),
                       sh_q975=float(np.nanquantile(sb, 0.975)),
                       sh_defined=int(ok.sum()))
    dec["mde80"] = 2.8 * float(fb.std(ddof=1))

    # 결정성
    r2 = account(w, x, k)
    c2 = k + wbar * (x - k)
    dec["determinism"] = split(r2, c2)["sh_var"] == base["sh_var"]

    # 자기검정: 위양성 40개 (같은 노출 다중집합, 무작위 순서)
    fp = []
    for j in range(REPS_FP):
        g2 = np.random.default_rng(SEED + j)
        wf = g2.permutation(w)
        rf_ = account(wf, x, k)
        cf = k + float(wf.mean()) * (x - k)
        s = split(rf_, cf)
        fp.append(dict(sh_var=s["sh_var"], f=s["f"], a_mean=s["a_mean"],
                       pass_B=bool(s["f"] > 0 and s["sh_var"] >= 0.60 and s["a_mean"] <= 0)))
    dec["fp"] = dict(reps=REPS_FP, rate=float(np.mean([d["pass_B"] for d in fp])),
                     f_pos=float(np.mean([d["f"] > 0 for d in fp])),
                     sh_mean=float(np.nanmean([d["sh_var"] for d in fp])))
    dec["fp_rows"] = fp

    # 자기검정: 두 오라클
    or_mean_w = (x > 0).astype(float)
    med = float(np.median(np.abs(x)))
    or_var_w = (np.abs(x) <= med).astype(float)
    for name, wo in (("oracle_mean", or_mean_w), ("oracle_var", or_var_w)):
        ro = account(wo, x, k)
        co = k + float(wo.mean()) * (x - k)
        dec[name] = split(ro, co)

    # 서술: 노출 조건부 시장 통계
    m1, m0 = x[w > 0], x[w <= 0]
    dec["cond"] = dict(mu_w1=float(m1.mean()), mu_w0=float(m0.mean()),
                       sd_w1=float(m1.std(ddof=1)), sd_w0=float(m0.std(ddof=1)),
                       down_w1=float(np.mean(m1 < 0)), down_w0=float(np.mean(m0 < 0)),
                       n_w1=int(len(m1)), n_w0=int(len(m0)))

    # 서술: 10년 단위
    dec_years = []
    for y0 in range(1927, 2030, 10):
        a = max(0, (y0 - 1927) * 12 - 0)
        b = min(n, a + 120)
        if b - a < 120:
            continue
        s = split(r[a:b], c[a:b])
        dec_years.append(dict(span="%d-%d" % (y0, min(y0 + 9, 2026)), f=s["f"], sh=s["sh_var"],
                              sr_r=s["sr_r"], sr_c=s["sr_c"]))
    dec["decades"] = dec_years

    # 서술: 0bp, κ0, κ4.05, f_ex 판본
    for tag, kk, cc in (("cost0", k, 0.0), ("k0", 0.0, COST), ("k405", round(4.05, 3) / 12.0, COST)):
        r3 = account(w, x, kk, cc)
        c3 = kk + wbar * (x - kk)
        dec[tag] = split(r3, c3)
    ex_r, ex_c = r - rf, c - rf
    dec["f_ex"] = dict(f=sr(ex_r) - sr(ex_c), sr_r=sr(ex_r), sr_c=sr(ex_c),
                       a_mean=float(np.sqrt(12.0) * (ex_r.mean() - ex_c.mean()) / ex_c.std(ddof=1)),
                       a_var=float(np.sqrt(12.0) * ex_r.mean() * (1.0 / ex_r.std(ddof=1) - 1.0 / ex_c.std(ddof=1))))

    # 지속성
    dec["rho1"] = float(np.corrcoef(r[:-1], r[1:])[0, 1])
    e = r - r.mean()
    L = 12
    s2 = float(e @ e) / n
    v = s2
    for l in range(1, L + 1):
        v += 2.0 * (1.0 - l / (L + 1.0)) * float(e[l:] @ e[:-l]) / n
    dec["hac_ratio"] = float(np.sqrt(v / s2))

    dec["skip"] = dict(span="1929-08~1933-03")
    m = np.array(ser["month"], dtype=int)
    keep = ~((m >= P.mk("1929-08")) & (m <= P.mk("1933-03")))
    dec["no2933"] = split(r[keep], c[keep])

    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(dec, fh, indent=1, default=float, ensure_ascii=False)

    print(json.dumps({kk: vv for kk, vv in dec.items() if kk not in ("fp_rows", "decades")},
                     indent=1, default=float, ensure_ascii=False))
    print("decades", json.dumps(dec_years, default=float, ensure_ascii=False))


if __name__ == "__main__":
    main()
