"""e518 자기검정 (a)~(j).

실행: python selftest.py [main_json]
main_json을 주면 그 실행의 f·SE로 (b)(g)를 채운다.
"""
import json
import sys
import numpy as np
import pandas as pd
import driver as d


def toy_f(y, m, g, nm):
    return d.f_stat(y, m, g, nm)


def hand_toy():
    # 2시장, 마스크 비율이 다르게: a_m - b_m 과 w_m 을 손으로 계산
    y = np.array([1.0, 2.0, 3.0, 4.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0])
    m = np.array([1, 1, 0, 0, 1, 0, 0, 0, 0, 0], bool)
    g = np.array([0, 0, 0, 0, 1, 1, 1, 1, 1, 1])
    got = toy_f(y, m, g, 2)
    a0, b0 = y[g == 0][m[g == 0]].mean(), y[g == 0][~m[g == 0]].mean()
    a1, b1 = y[g == 1][m[g == 1]].mean(), y[g == 1][~m[g == 1]].mean()
    p0, p1 = m[g == 0].mean(), m[g == 1].mean()
    n0, n1 = (g == 0).sum(), (g == 1).sum()
    w0, w1 = n0 * p0 * (1 - p0), n1 * p1 * (1 - p1)
    want = (w0 * (a0 - b0) + w1 * (a1 - b1)) / (w0 + w1)
    return abs(got - want) < 1e-12, got, want


def main(path=None):
    out = {}
    df, info = d.build_panel()
    dat = d.prep(df)
    y, m, g, nm = dat["y"], dat["m"], dat["g"], dat["nm"]
    f = d.f_stat(y, m, g, nm)
    bd = d.boot(dat, Bn=200)
    se = float(np.nanstd(bd, ddof=1))
    res = {}

    ok, got, want = hand_toy()
    res["a_hand"] = dict(pass_=bool(ok), got=round(float(got), 10), want=round(float(want), 10))

    rng = np.random.default_rng(518003)
    cnt = 0
    for _ in range(200):
        m2 = rng.permutation(m)
        cnt += abs(d.f_stat(y, m2, g, nm)) <= 3 * se
    res["b_white_noise"] = dict(pass_=bool(cnt / 200 >= 0.95), share=round(cnt / 200, 4))

    y3 = y.copy()
    y3[m] += 10.0
    f3 = d.f_stat(y3, m, g, nm)
    res["c_injection"] = dict(pass_=bool(abs((f3 - f) - 10.0) < 1e-9),
                              delta=round(float(f3 - f), 10))

    b1 = d.boot(dat, Bn=50)
    b2 = d.boot(dat, Bn=50)
    res["d_determinism"] = dict(pass_=bool(np.array_equal(b1, b2)))

    dec = d.decisions()
    bad = 0
    for sym in dat["syms"]:
        dd, yy = d.load_market(sym)
        mk = d.attention_mask(dd, dec, "next")
        for i in np.where(mk)[0]:
            prev = dd[i - 1] if i > 0 else np.datetime64("1800-01-01")
            hit = dec[(dec >= prev) & (dec < dd[i])]
            if hit.size == 0:
                bad += 1
        # 마스크가 아닌 날은 그 조건을 만족하는 결정일이 없어야 한다
        for i in np.where(~mk)[0]:
            prev = dd[i - 1] if i > 0 else np.datetime64("1800-01-01")
            hit = dec[(dec >= prev) & (dec < dd[i])]
            if hit.size > 0:
                bad += 1
    res["e_structure"] = dict(pass_=bool(bad == 0), violations=int(bad))

    share = 100 * float(m.mean())
    res["f_mask_share"] = dict(pass_=bool(2.0 <= share <= 8.0), share=round(share, 4))

    nd = d.p_perm(dat, Bn=200)
    med = float(np.nanmedian(nd))
    res["g_placebo"] = dict(pass_=bool(abs(med) <= 0.2 * abs(f) and np.nanstd(nd, ddof=1) > 0),
                            median=round(med, 4), sd=round(float(np.nanstd(nd, ddof=1)), 4),
                            f=round(float(f), 4))

    X = np.column_stack([np.ones(len(y)), m.astype(float)]
                        + [(g == k).astype(float) for k in range(1, nm)])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    res["h_ols"] = dict(pass_=bool(abs(beta[1] - f) < 1e-9), beta=round(float(beta[1]), 8),
                        f=round(float(f), 8))

    h1, h2, r1, r2 = d.halves(dat)
    res["i_halves"] = dict(pass_=bool(r1 + r2 == len(y)), r1=int(r1), r2=int(r2), n=int(len(y)),
                           f1=round(h1, 4), f2=round(h2, 4))

    res["j_fake_zero"] = dict(pass_=bool(int((y == 0.0).sum()) == 0), n_zero=int((y == 0.0).sum()))

    npass = sum(1 for k, v in res.items() if v["pass_"])
    res["_total"] = f"{npass}/{len(res)}"
    res["_f"] = round(float(f), 4)
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
