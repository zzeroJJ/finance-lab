"""r214: 일별 이평선 청산에 히스테리시스를 붙이면 무히스테리시스 일별 규칙을 이기는가.

사전등록 projects/recession/prereg.md ## r214.
f = SR_ex(R_규칙, 일별 252) - SR_ex(R_무히스테리시스, 일별 252), 편도 10bp
R1 밴드: 청산 P<MA200, 재진입 P>1.02*MA200
R2 분리: 청산 P<MA250, 재진입 P>=MA100
판정: A f>0(두 행), B p_boot<.025(Holm 2), C 반쪽 둘 다>0, D MDE80<=0.08
"""
import hashlib
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from freq_daily import build, weights, sr, stats_from_daily  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), "experiments", "r214")
COST = 0.001
BLOCKM = 12
REPS = 2000
Z80 = 2.8016
START = 19280101
BASE_MA = 200
ROWS = {
    "R1": dict(kind="band", band=0.02, slow=200, fast=0, part=1.0, seed=214100),
    "R2": dict(kind="split", band=0.0, slow=250, fast=100, part=1.0, seed=214110),
}


def roll_mean(a, n):
    c = np.concatenate(([0.0], np.cumsum(a)))
    m = np.full(a.shape[0], np.nan)
    m[n - 1:] = (c[n:] - c[:-n]) / n
    return m


def hyst_state(level, kind, band, slow, fast):
    n = level.shape[0]
    ma_s = roll_mean(level, slow)
    ma_f = roll_mean(level, fast) if fast else None
    state = np.zeros(n, dtype=int)
    cur = 0
    prev_s, prev_f = np.nan, np.nan
    for i in range(n):
        s, fa = ma_s[i], (ma_f[i] if fast else np.nan)
        if np.isnan(s) or (fast and np.isnan(fa)):
            state[i] = 0
            cur = 0
            continue
        if kind == "band":
            if cur == 1:
                cur = 0 if level[i] < s else 1
            else:
                cur = 1 if level[i] > (1.0 + band) * s else 0
        else:
            if cur == 1:
                cur = 0 if level[i] < s else 1
            else:
                cur = 1 if level[i] >= fa else 0
        state[i] = cur
    return state


def to_weights(state, part):
    n = state.shape[0]
    w = np.empty(n)
    w[0] = 1.0 if state[0] else 1.0 - part
    for i in range(1, n):
        w[i] = 1.0 if state[i - 1] else 1.0 - part
    return w


def series(w, x, cost):
    return w * x - cost * np.abs(np.diff(np.r_[w[0], w]))


def hac_ratio(e, L=30):
    n = e.shape[0]
    mu = e - e.mean()
    g0 = float(np.mean(mu * mu))
    s = g0
    for l in range(1, L + 1):
        gl = float(np.mean(mu[l:] * mu[:-l]))
        s += 2.0 * (1.0 - l / (L + 1.0)) * gl
    se_hac = math.sqrt(max(s, 0.0) / n)
    se_iid = float(np.std(e, ddof=1)) / math.sqrt(n)
    return se_hac / se_iid if se_iid > 0 else float("nan")


def run():
    D = build()
    d, x, rf, keys = D["d"], D["x"], D["rf"], D["keys"]
    level = D["d_level"]

    ev_d = np.where(d >= START)[0]
    d0, d1 = int(ev_d[0]), int(ev_d[-1]) + 1

    # 기준 팔
    _, w_base = weights(level, BASE_MA, 1.0, False)
    e_base = series(w_base[d0:d1], x[d0:d1], COST)

    rows, boot_store, daily = {}, {}, {}
    for name, cfg in ROWS.items():
        st = hyst_state(level, cfg["kind"], cfg["band"], cfg["slow"], cfg["fast"])
        w = to_weights(st, cfg["part"])
        e = series(w[d0:d1], x[d0:d1], COST)
        daily[name] = e
        f = sr(e, 252) - sr(e_base, 252)

        # 월 그룹
        kd = keys[d0:d1]
        day_rule, day_base, order = {}, {}, []
        for i, k in enumerate(kd):
            if k not in day_rule:
                day_rule[k] = []
                day_base[k] = []
                order.append(k)
            day_rule[k].append(e[i])
            day_base[k].append(e_base[i])
        lists_r = [np.array(day_rule[k]) for k in order]
        lists_b = [np.array(day_base[k]) for k in order]

        def f_of(idx):
            er = np.concatenate([lists_r[i] for i in idx])
            eb = np.concatenate([lists_b[i] for i in idx])
            return sr(er, 252) - sr(eb, 252)

        h = len(order) // 2
        f_a = f_of(np.arange(0, h))
        f_b = f_of(np.arange(h, len(order)))

        rng = np.random.default_rng(cfg["seed"])
        n = len(order)
        nb = math.ceil(n / BLOCKM)
        starts = np.arange(0, n - BLOCKM + 1)
        fs = np.empty(REPS)
        for r in range(REPS):
            pick = rng.choice(starts, size=nb, replace=True)
            idx = np.concatenate([np.arange(s, s + BLOCKM) for s in pick])[:n]
            fs[r] = f_of(idx)
        p = float(np.mean(fs <= 0.0))
        mde = Z80 * float(np.std(fs, ddof=1))
        boot_store[name] = fs

        cagr, mdd = stats_from_daily(e + rf[d0:d1])
        cagr_b, mdd_b = stats_from_daily(e_base + rf[d0:d1])
        sw = int(np.sum(np.abs(np.diff(w[d0:d1])) > 1e-12))
        sw_b = int(np.sum(np.abs(np.diff(w_base[d0:d1])) > 1e-12))

        # 월별 규칙 대비(서술)
        m_lvl = D["m_level"]
        from freq_daily import weights as wfun
        _, wm = wfun(m_lvl, 10, cfg["part"], True)
        m_x, m_rf = D["m_x"], D["m_rf"]
        mm = [i for i, k in enumerate(D["uk"]) if k * 100 + 1 >= START]
        m0, m1 = mm[0], mm[-1]
        e_m = wm[m0:m1 + 1] * m_x[m0:m1 + 1] - COST * np.abs(np.diff(np.r_[wm[m0], wm[m0:m1 + 1]]))

        rows[name] = dict(
            f=f, p_boot=p, mde80=mde, f_a=f_a, f_b=f_b,
            sr_d=sr(e, 252), sr_base=sr(e_base, 252),
            switch=int(sw), switch_base=int(sw_b), exposure=float(np.mean(w[d0:d1])),
            cagr=float(cagr), mdd=float(mdd), cagr_base=float(cagr_b), mdd_base=float(mdd_b),
            f_vs_monthly=float(sr(e, 252) - sr(e_m, 12)),
            rho1=float(np.corrcoef(e[:-1], e[1:])[0, 1]), hac=hac_ratio(e),
        )

    # 민감도
    def arm(kind, band, slow, fast, cost):
        st = hyst_state(level, kind, band, slow, fast)
        w = to_weights(st, 1.0)
        eb = series(w_base[d0:d1] * 0 + w_base[d0:d1], x[d0:d1], cost)
        return sr(series(w[d0:d1], x[d0:d1], cost), 252) - sr(eb, 252)

    sens = {}
    for tag, c in [("cost0", 0.0), ("cost25", 0.0025), ("cost50", 0.005)]:
        sens[tag] = {n: arm(cf["kind"], cf["band"], cf["slow"], cf["fast"], c) for n, cf in ROWS.items()}
    for tag in ("band1", "band3", "band5"):
        b = {"band1": 0.01, "band3": 0.03, "band5": 0.05}[tag]
        sens[tag] = {"R1": arm("band", b, 200, 0, COST)}
    sens["ma150_200"] = {"R1": arm("band", 0.02, 150, 0, COST), "R2": arm("split", 0.0, 200, 80, COST)}
    sens["ma250_300"] = {"R1": arm("band", 0.02, 250, 0, COST), "R2": arm("split", 0.0, 300, 120, COST)}
    sens["r1_ma250"] = {"R1": arm("band", 0.02, 250, 0, COST)}
    sens["r2_fast60"] = {"R2": arm("split", 0.0, 200, 60, COST)}

    # 하위 기간
    uk = D["uk"]
    mkeys = [uk[i] for i in range(m0, m1 + 1)]
    subs = {}
    for name, cfg in ROWS.items():
        st = hyst_state(level, cfg["kind"], cfg["band"], cfg["slow"], cfg["fast"])
        w = to_weights(st, 1.0)
        e = series(w[d0:d1], x[d0:d1], COST)
        day_e = {}
        for i, k in enumerate(keys[d0:d1]):
            day_e.setdefault(k, []).append(e[i])
        day_b = {}
        for i, k in enumerate(keys[d0:d1]):
            day_b.setdefault(k, []).append(e_base[i])
        for tag, cond in [("post1950", lambda k: k >= 195001), ("post1990", lambda k: k >= 199001),
                          ("no1929_33", lambda k: not (192901 <= k <= 193312))]:
            ks = [k for k in mkeys if cond(k) and k in day_e]
            er = np.concatenate([np.array(day_e[k]) for k in ks])
            eb = np.concatenate([np.array(day_b[k]) for k in ks])
            subs.setdefault(tag, {})[name] = float(sr(er, 252) - sr(eb, 252))

    # 자기검정
    ident = {n: float(sr(series(w_base[d0:d1], x[d0:d1], COST), 252) - sr(e_base, 252)) for n in ROWS}
    rowcorr = float(np.corrcoef(daily["R1"], daily["R2"])[0, 1])
    res = dict(rows=rows, sens=sens, subs=subs, identity=ident, window=dict(
        start=int(d[d0]), end=int(d[d1 - 1]), n_days=int(d1 - d0), n_months=int(len(mkeys))),
        base=dict(sr=sr(e_base, 252)), corr_rows=rowcorr)
    return res


if __name__ == "__main__":
    r = run()
    os.makedirs(OUT, exist_ok=True)
    txt = json.dumps(r, indent=1, sort_keys=True, default=float)
    open(os.path.join(OUT, "result.json"), "w", encoding="utf-8").write(txt)
    print(json.dumps(r, indent=1, sort_keys=True, default=float))
    print("MD5", hashlib.md5(txt.encode()).hexdigest())
