"""r210: 인출 단계에서 이평선10 청산이 30년 안전 인출률(SWR)을 높이는가.

사전등록 projects/recession/prereg.md ## r210.
규칙 계좌(명목): r_t = rf_t + w_t(x_t - rf_t) - 0.10|w_t - w_{t-1}|
기준 계좌(B0):   r_t = x_t
실질: g_t = (1+r/100)/(1+pi/100) - 1
창 360개월, 월말 인출 c: B_0 = 1, B_t = B_{t-1}(1+g_t) - c
c*(s) = exp(-L_s) / (C[s+T] - C[s]), L = cumsum(log1p(g)), C = cumsum(exp(-L))
SWR(s) = 12 c* (%p/년),  f = mean_s SWR_rule - mean_s SWR_base
판정: A f>0 두 행, B p_boot<.025(Holm m=2), C 반쪽 둘 다>0, D MDE80<=0.50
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

COST = 0.10
T_WIN = 360
BLOCK = 120
REPS = 2000
Z80 = 2.8016
DELTA = 0.50
CPI_PATH = os.path.join(ROOT, "data", "raw", "shiller_ie_data_monthly.csv")

ROWS = {"R1": dict(partial=1.0, seed=210100), "R2": dict(partial=0.5, seed=210110)}


def cpi_map():
    out = {}
    with open(CPI_PATH, encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            c = line.strip().split(",")
            if len(c) < 3 or not c[2]:
                continue
            y, m = c[0].split("-")
            try:
                out[int(y) * 12 + int(m) - 1] = float(c[2])
            except ValueError:
                continue
    return out


def prev_month(k):
    return k - 1


def inflation(months, cp):
    pi = np.full(len(months), np.nan)
    for i, k in enumerate(months):
        p0 = cp.get(prev_month(int(k)))
        p1 = cp.get(int(k))
        if p0 and p1:
            pi[i] = 100.0 * (p1 / p0 - 1.0)
    return pi


def real_of(r, pi):
    return (1.0 + r / 100.0) / (1.0 + pi / 100.0) - 1.0


def swr_path(g, t_win=T_WIN):
    """창별 SWR(%p/년) 배열. 월말 인출, B_360 >= 0 경계."""
    L = np.concatenate(([0.0], np.cumsum(np.log1p(g))))
    L = L - L.mean()
    A = np.exp(-L)
    C = np.concatenate(([0.0], np.cumsum(A)))
    n = len(g)
    starts = np.arange(0, n - t_win + 1)
    num = np.exp(-L[starts])
    den = C[starts + t_win] - C[starts]
    return 1200.0 * num / den  # %p/년 (12·c*×100)


def mean_swr(g, t_win=T_WIN):
    return float(swr_path(g, t_win).mean())


def f_of(g_rule, g_base, t_win=T_WIN):
    return mean_swr(g_rule, t_win) - mean_swr(g_base, t_win)


def boot(g_rule, g_base, seed, t_win=T_WIN, reps=REPS, block=BLOCK):
    n = len(g_rule)
    nb = n // block
    rt = g_rule[: nb * block].reshape(nb, block)
    bt = g_base[: nb * block].reshape(nb, block)
    rng = np.random.default_rng(seed)
    out = np.empty(reps)
    for j in range(reps):
        pick = rng.integers(0, nb, nb)
        out[j] = f_of(rt[pick].ravel(), bt[pick].ravel(), t_win)
    return out


def sr(r):
    s = np.std(r, ddof=1)
    return float(np.sqrt(12.0) * np.mean(r) / s) if s else 0.0


def rho_hac(x, L=12):
    x = np.asarray(x, float)
    n = len(x)
    d = x - x.mean()
    v0 = d @ d / n
    s = v0
    for k in range(1, L + 1):
        c = d[k:] @ d[:-k] / n
        s += 2.0 * (1.0 - k / (L + 1.0)) * c
    return float(d[1:] @ d[:-1] / (d @ d)), float(np.sqrt(s / v0))


def weights(ser, partial):
    return M.weights_long(ser, span=10, band=0.0, band_exit=0.0, hold=1, delay=1, partial=partial)


def nominal(ser, w, cost=COST):
    x, c = ser["x"], ser["cash"]
    prev = np.concatenate(([w[0]], w[:-1]))
    return c + w * (x - c) - cost * np.abs(w - prev)


def survival_share(g, rate=4.0, t_win=T_WIN):
    c = rate / 100.0 / 12.0
    ok = 0
    tot = 0
    n = len(g)
    for s in range(0, n - t_win + 1):
        b = 1.0
        for t in range(s, s + t_win):
            b = b * (1.0 + g[t]) - c
            if b <= 0:
                break
        tot += 1
        ok += 1 if b > 0 else 0
    return ok / tot


def evaluate(ser, pi, partial, seed, cost=COST, t_win=T_WIN):
    w = weights(ser, partial)
    g_rule = real_of(nominal(ser, w, cost), pi)
    g_base = real_of(ser["x"], pi)
    ok = ~np.isnan(g_rule) & ~np.isnan(g_base) & ~np.isnan(pi)
    g_rule, g_base = g_rule[ok], g_base[ok]
    months = ser["month"][ok]
    f = f_of(g_rule, g_base, t_win)
    out = boot(g_rule, g_base, seed, t_win)
    p = float((out <= 0.0).mean())
    se = float(np.std(out, ddof=1))
    sw = swr_path(g_rule, t_win) - swr_path(g_base, t_win)
    h = len(sw) // 2
    r1, hc = rho_hac(sw)
    return dict(n=int(len(g_rule)), months=int(t_win), windows=int(len(sw)),
                start=P.ym(int(months[0])), end=P.ym(int(months[-1])),
                f=f, p=p, se=se, mde80=float(Z80 * se),
                swr_rule=mean_swr(g_rule, t_win), swr_base=mean_swr(g_base, t_win),
                half1=float(sw[:h].mean()), half2=float(sw[h:].mean()),
                q025=float(np.quantile(out, .025)), q975=float(np.quantile(out, .975)),
                rho1=r1, hac_ratio=hc, windows_first=P.ym(int(months[0])),
                surv4_rule=survival_share(g_rule, 4.0, t_win),
                surv4_base=survival_share(g_base, 4.0, t_win),
                expo=float(w[ok].mean()))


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


def selftest(ser, pi):
    out = {}
    x = ser["x"]
    g_base = real_of(x, pi)
    ones = np.ones(len(x))
    out["identity_ones"] = f_of(real_of(nominal(ser, ones), pi), g_base)
    w = weights(ser, 1.0)
    out["identity_same_w"] = f_of(real_of(nominal(ser, w), pi), real_of(nominal(ser, w), pi))
    er = w * (x - ser["cash"]) - COST * np.abs(w - np.concatenate(([w[0]], w[:-1])))
    out["repro_sr_ex_rule"] = sr(er)
    out["repro_sr_ex_b0"] = sr(x - ser["cash"])
    out["repro_f_ex"] = out["repro_sr_ex_rule"] - out["repro_sr_ex_b0"]
    # 오라클: 그 달 실질 주식수익 > 실질 현금수익인 달만 노출 1(완전예지)
    xr = real_of(x, pi)
    cr = real_of(ser["cash"], pi)
    sig = np.zeros(len(x))
    for t in range(len(x)):
        sig[t] = 1.0 if xr[t] > cr[t] else 0.0  # 같은 달 실질수익 비교(완전예지, 지연 0)
    out["oracle_f"] = f_of(real_of(nominal(ser, sig), pi), g_base)
    # 위약: 위치 순환 이동 40회
    sh = []
    n = len(w)
    for k in range(1, 41):
        sh.append(f_of(real_of(nominal(ser, np.roll(w, k)), pi), g_base))
    sh = np.array(sh)
    return out, sh


def main():
    ser = P.us()
    cp = cpi_map()
    pi = inflation(ser["month"], cp)
    print("months %d %s~%s  cpi missing %d"
          % (len(ser["x"]), P.ym(int(ser["month"][0])), P.ym(int(ser["month"][-1])),
             int(np.isnan(pi).sum())))
    res = {"meta": dict(start=P.ym(int(ser["month"][0])), end=P.ym(int(ser["month"][-1])),
                        n=int(len(ser["x"])), t_win=T_WIN, cost=COST, block=BLOCK,
                        reps=REPS, delta_star=DELTA, z80=Z80)}

    st, sh = selftest(ser, pi)
    st["placebo_mean"] = float(sh.mean())
    st["placebo_sd"] = float(sh.std(ddof=1))
    res["selftest"] = st
    print("selftest", json.dumps({k: (round(v, 6) if isinstance(v, float) else v) for k, v in st.items()}))

    rows = {}
    for name, spec in ROWS.items():
        ev = evaluate(ser, pi, spec["partial"], spec["seed"])
        ev["verdict"], ev["cond"] = verdict(ev)
        rows[name] = ev
        print(name, ev["verdict"], "f %+.4f p %.4f mde %.4f sr_rule %.4f sr_base %.4f half %+.4f/%+.4f"
              % (ev["f"], ev["p"], ev["mde80"], ev["swr_rule"], ev["swr_base"], ev["half1"], ev["half2"]))
    res["rows"] = rows

    sens = {}
    for name, spec in ROWS.items():
        d = {}
        for c in (0.0, 0.25, 0.50):
            d["cost_%g" % c] = evaluate(ser, pi, spec["partial"], spec["seed"], cost=c)["f"]
        for tw in (240, 480):
            d["win_%d" % tw] = evaluate(ser, pi, spec["partial"], spec["seed"], t_win=tw)["f"]
        sens[name] = d
    sens["R25"] = dict(f=evaluate(ser, pi, 0.25, 210125)["f"])
    # 1990년 이후 시작 창만
    late = {}
    for name, spec in ROWS.items():
        w = weights(ser, spec["partial"])
        g_rule = real_of(nominal(ser, w), pi)
        g_base = real_of(ser["x"], pi)
        ok = ~np.isnan(g_rule) & ~np.isnan(pi)
        gr, gb, mo = g_rule[ok], g_base[ok], ser["month"][ok]
        s0 = int(np.searchsorted(mo, 1990 * 12))  # month = year*12+month-1
        late[name] = f_of(gr[s0:], gb[s0:])
    sens["late_1990"] = late
    res["sensitivity"] = sens
    print("sens", json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in sens.items() if k != "late_1990"}))
    print("late", json.dumps({k: round(v, 4) for k, v in late.items()}))

    body = json.dumps(res, sort_keys=True, default=float)
    res["md5"] = hashlib.md5(body.encode()).hexdigest()
    out = os.path.join(ROOT, "log", "recession-bot", "withdraw_r210.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True, default=float)
    print("md5", res["md5"], "->", out)


if __name__ == "__main__":
    main()
