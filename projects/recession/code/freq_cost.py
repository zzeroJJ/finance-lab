"""r215: 이평선10 청산 규칙의 신호 빈도 — 편도 25bp에서 일별(200일 이평) 대 월별(10개월 이평).

사전등록 projects/recession/prereg.md ## r215.
e_t = w_t*x_t - 0.0025*|dw_t|,  x = F-F Mkt-RF(일별), rf = F-F RF(일별)
w: R1 전량(s=1 -> 1, s=0 -> 0), R2 부분(s=1 -> 1, s=0 -> 0.5), 지연 1주기
f = SR_ex(일별) - SR_ex(월별)
판정: A f>0(두 행), B p_boot<.025(Holm 2), C 반쪽 둘 다>0, D MDE80<=0.10
"""
import hashlib
import json
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
SRC = os.path.join(ROOT, "data", "raw", "ff_factors_daily.csv")
OUT = os.path.join(ROOT, "projects", "recession", "experiments", "r215")

COST = 0.0025
BLOCKM = 12
REPS = 2000
Z80 = 2.8016
START = 19280101
MA_D = 200
MA_M = 10
ROWS = {"R1": dict(part=1.0, seed=215100), "R2": dict(part=0.5, seed=215110)}


def load():
    d, x, rf = [], [], []
    for line in open(SRC, encoding="utf-8", errors="replace"):
        c = [t.strip() for t in line.split(",")]
        if len(c) < 5 or not re.fullmatch(r"\d{8}", c[0]):
            continue
        d.append(int(c[0]))
        x.append(float(c[1]) / 100.0)
        rf.append(float(c[4]) / 100.0)
    return np.array(d), np.array(x), np.array(rf)


def build():
    d, x, rf = load()
    # 월 집계
    keys = [k // 100 for k in d]
    uk, first = [], {}
    for i, k in enumerate(keys):
        if i == 0 or k != keys[i - 1]:
            uk.append(k)
            first[k] = i
    m_x, m_rf, m_idx = [], [], []
    lev = [1.0]
    for k in uk:
        f = first[k]
        n = d.shape[0] - f if k == uk[-1] else None
        if n is None:
            nxt = [j for j, kk in enumerate(keys) if kk > k]
            n = nxt[0] - f
        gx = float(np.prod(1.0 + x[f:f + n]))
        gr = float(np.prod(1.0 + rf[f:f + n]))
        m_x.append(gx - 1.0)
        m_rf.append(gr - 1.0)
        lev.append(lev[-1] * gx)
    m_level = np.array(lev[1:])
    m_x = np.array(m_x)
    m_rf = np.array(m_rf)
    # 일 지수
    d_level = np.cumprod(1.0 + x)
    return dict(d=d, x=x, rf=rf, keys=np.array(keys), uk=np.array(uk),
                m_x=m_x, m_rf=m_rf, m_level=m_level, d_level=d_level)


def weights(level, window, part, monthly):
    n = level.shape[0]
    s = np.zeros(n, dtype=bool)
    for i in range(window - 1, n):
        s[i] = level[i] >= level[i - window + 1:i + 1].mean()
    w = np.zeros(n)
    w[0] = 1.0 if s[0] else (1.0 - part * (1.0 if not s[0] else 0.0))
    for i in range(1, n):
        w[i] = 1.0 if s[i - 1] else (1.0 - part)
    return s, w


def sr(e, periods):
    return math.sqrt(periods) * float(np.mean(e)) / float(np.std(e, ddof=1))


def cagr_mdd(r):
    t = 1.0 + r
    c = float(np.prod(t)) ** (365.25 * (len(r) / len(r)) / 252.0)
    # 연환산은 기간으로: 일별 입력
    return c


def stats_from_daily(r):
    t = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(t[-1]) ** (1.0 / yrs) - 1.0
    peak = np.maximum.accumulate(t)
    mdd = float(np.min(t / peak - 1.0))
    return cagr, mdd


def run():
    D = build()
    d, x, rf, keys, uk = D["d"], D["x"], D["rf"], D["keys"], D["uk"]
    m_x, m_level = D["m_x"], D["m_level"]

    # 월 인덱스 -> 일 범위
    m_start = {}
    for i, k in enumerate(keys):
        if k not in m_start:
            m_start[k] = i

    # 판정 창 월
    rows = {}
    for name, cfg in ROWS.items():
        _, w_d = weights(D["d_level"], MA_D, cfg["part"], False)
        _, w_m = weights(m_level, MA_M, cfg["part"], True)
        rows[name] = dict(w_d=w_d, w_m=w_m)

    ev_m = [i for i, k in enumerate(uk) if k * 100 + 1 >= START]
    m0, m1 = ev_m[0], ev_m[-1]
    ev_d = np.where(d >= START)[0]
    d0, d1 = int(ev_d[0]), int(ev_d[-1]) + 1

    out = {}
    boot_store = {}
    for name, cfg in ROWS.items():
        w_d = rows[name]["w_d"][d0:d1]
        w_m = rows[name]["w_m"][m0:m1 + 1]
        e_d = w_d * x[d0:d1] - COST * np.abs(np.diff(np.r_[w_d[0], w_d]))
        e_m = w_m * m_x[m0:m1 + 1] - COST * np.abs(np.diff(np.r_[w_m[0], w_m]))

        # 일별 월 그룹(판정 창)
        mon_dates = keys[d0:d1]
        day_e = {}
        for i, k in enumerate(mon_dates):
            day_e.setdefault(k, []).append(e_d[i])
        mon_order = [uk[i] for i in range(m0, m1 + 1) if uk[i] in day_e]
        e_m_al = e_m[np.isin(np.array([uk[i] for i in range(m0, m1 + 1)]), mon_order)]

        def f_of(dayvals, mvals):
            ed = np.concatenate(dayvals) if isinstance(dayvals, list) else dayvals
            return sr(ed, 252) - sr(mvals, 12)

        daylists = [np.array(day_e[k]) for k in mon_order]
        f = f_of(daylists, e_m_al)

        # 반쪽
        h = len(mon_order) // 2
        f_a = f_of(daylists[:h], e_m_al[:h])
        f_b = f_of(daylists[h:], e_m_al[h:])

        # 부트스트랩: 12개월 블록, 월 재표집
        rng = np.random.default_rng(cfg["seed"])
        n = len(mon_order)
        nb = math.ceil(n / BLOCKM)
        starts = np.arange(0, n - BLOCKM + 1)
        fs = np.empty(REPS)
        for r in range(REPS):
            pick = rng.choice(starts, size=nb, replace=True)
            idx = np.concatenate([np.arange(s, s + BLOCKM) for s in pick])[:n]
            fs[r] = f_of([daylists[i] for i in idx], e_m_al[idx])
        p = float(np.mean(fs <= 0.0))
        mde = Z80 * float(np.std(fs, ddof=1))
        boot_store[name] = fs

        # 계좌 통계(일별 집행)
        r_d = w_d * x[d0:d1] - COST * np.abs(np.diff(np.r_[w_d[0], w_d])) + (1 - w_d) * rf[d0:d1]
        cagr, mdd = stats_from_daily(r_d)
        r_m = (w_m * x[d0:d1] if False else None)
        # 월별 집행 계좌 복리
        r_m2 = w_m * m_x[m0:m1 + 1] - COST * np.abs(np.diff(np.r_[w_m[0], w_m])) + (1 - w_m) * D["m_rf"][m0:m1 + 1]
        tm = np.cumprod(1.0 + r_m2)
        yrs = len(r_m2) / 12.0
        cagr_m, mdd_m = float(tm[-1]) ** (1 / yrs) - 1.0, float(np.min(tm / np.maximum.accumulate(tm) - 1.0))

        out[name] = dict(
            f=f, p_boot=p, mde80=mde, f_a=f_a, f_b=f_b,
            sr_d=sr(e_d, 252), sr_m=sr(e_m_al, 12),
            switch_d=int(np.sum(np.abs(np.diff(w_d)) > 1e-12)),
            switch_m=int(np.sum(np.abs(np.diff(w_m)) > 1e-12)),
            expo_d=float(np.mean(w_d)), expo_m=float(np.mean(w_m)),
            zero_days=float(np.mean(w_d < 0.999)), cagr_d=cagr, mdd_d=mdd,
            cagr_m=cagr_m, mdd_m=mdd_m,
            sr_tot_d=sr(r_d, 252), sr_tot_m=sr(r_m2, 12),
            n_days=int(d1 - d0), n_months=int(len(mon_order)),
        )

    # 위약/오라클/민감도
    def arm_sr(cost, ma_d, ma_m, part, start=START):
        _, wd = weights(D["d_level"], ma_d, part, False)
        _, wm = weights(m_level, ma_m, part, True)
        e_d = wd[d0:d1] * x[d0:d1] - cost * np.abs(np.diff(np.r_[wd[d0], wd[d0:d1]]))
        e_m = wm[m0:m1 + 1] * m_x[m0:m1 + 1] - cost * np.abs(np.diff(np.r_[wm[m0], wm[m0:m1 + 1]]))
        return sr(e_d, 252) - sr(e_m, 12)

    sens = {}
    for tag, c in [("cost0", 0.0), ("cost25", 0.0025), ("cost50", 0.005)]:
        sens[tag] = {n: arm_sr(c, MA_D, MA_M, ROWS[n]["part"]) for n in ROWS}
    for tag, md, mm in [("ma150_m8", 150, 8), ("ma250_m12", 250, 12)]:
        sens[tag] = {n: arm_sr(COST, md, mm, ROWS[n]["part"]) for n in ROWS}

    # 오라클: 다음 기간 부호
    orc = {}
    for part in (1.0, 0.5):
        wd = (x > 0).astype(float)
        wd = 1.0 - part * (1.0 - wd)
        wm = (m_x > 0).astype(float)
        wm = 1.0 - part * (1.0 - wm)
        orc[str(part)] = sr(wd[d0:d1] * x[d0:d1] - COST * np.abs(np.diff(np.r_[wd[d0], wd[d0:d1]])), 252) - \
            sr(wm[m0:m1 + 1] * m_x[m0:m1 + 1] - COST * np.abs(np.diff(np.r_[wm[m0], wm[m0:m1 + 1]])), 12)

    # 항등식 1: 일별 팔에 월별 가중 고정
    ident = {}
    for name in ROWS:
        w_m_full = rows[name]["w_m"]
        w_exp = np.empty(d1 - d0)
        for i, k in enumerate(keys[d0:d1]):
            mi = int(np.where(uk == k)[0][0])
            w_exp[i] = w_m_full[mi]
        e_d = w_exp * x[d0:d1] - COST * np.abs(np.diff(np.r_[w_exp[0], w_exp]))
        w_m = w_m_full[m0:m1 + 1]
        e_m = w_m * m_x[m0:m1 + 1] - COST * np.abs(np.diff(np.r_[w_m[0], w_m]))
        ident[name] = sr(e_d, 252) - sr(e_m, 12)

    # 두 행 상관 / ESS
    w1, w2 = rows["R1"]["w_m"][m0:m1 + 1], rows["R2"]["w_m"][m0:m1 + 1]
    e1 = w1 * m_x[m0:m1 + 1]
    e2 = w2 * m_x[m0:m1 + 1]
    rho = float(np.corrcoef(e1, e2)[0, 1])
    ess = 2.0 / (1.0 + rho)

    # 상시 상대: 같은 평균 노출 고정
    same = {}
    for name in ROWS:
        u = out[name]["expo_d"]
        same[name] = sr(u * x[d0:d1], 252)

    # 자기상관
    ac = {}
    for name in ROWS:
        w_m = rows[name]["w_m"][m0:m1 + 1]
        e_m = w_m * m_x[m0:m1 + 1] - COST * np.abs(np.diff(np.r_[w_m[0], w_m]))
        ac[name] = dict(rho1_m=float(np.corrcoef(e_m[:-1], e_m[1:])[0, 1]))

    # 기간 민감도
    subs = {}
    for name, cfg in ROWS.items():
        w_d = rows[name]["w_d"][d0:d1]
        w_m = rows[name]["w_m"][m0:m1 + 1]
        ed_all = w_d * x[d0:d1] - COST * np.abs(np.diff(np.r_[w_d[0], w_d]))
        em_all = w_m * m_x[m0:m1 + 1] - COST * np.abs(np.diff(np.r_[w_m[0], w_m]))
        day_e, day_order = {}, []
        for i, k in enumerate(keys[d0:d1]):
            if k not in day_e:
                day_e[k] = []
                day_order.append(k)
            day_e[k].append(ed_all[i])
        mkeys = [uk[i] for i in range(m0, m1 + 1)]
        pos = {k: j for j, k in enumerate(mkeys)}
        for tag, cond in [("post1950", lambda k: k >= 195001), ("post1990", lambda k: k >= 199001),
                          ("no1929_33", lambda k: not (192901 <= k <= 193312))]:
            ks = [k for k in mkeys if cond(k) and k in day_e]
            subs.setdefault(tag, {})[name] = sr(np.concatenate([np.array(day_e[k]) for k in ks]), 252) - \
                sr(np.array([em_all[pos[k]] for k in ks]), 12)

    res = dict(rows=out, subs=subs, sens=sens, oracle=orc, identity=ident, rho_rows=rho, ess=ess,
               same_expo=same, ac=ac, window=dict(start=int(d[d0]), end=int(d[d1 - 1]),
                                                 n_days=int(d1 - d0), n_months=int(out["R1"]["n_months"])))
    return res


if __name__ == "__main__":
    r = run()
    os.makedirs(OUT, exist_ok=True)
    txt = json.dumps(r, indent=1, sort_keys=True, default=float)
    open(os.path.join(OUT, "result.json"), "w", encoding="utf-8").write(txt)
    print(json.dumps(r, indent=1, sort_keys=True, default=float))
    print("MD5", hashlib.md5(txt.encode()).hexdigest())
