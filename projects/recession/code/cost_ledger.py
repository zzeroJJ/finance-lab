"""r176 공통 비용 장부: r097·r098·r101 계좌의 회전 기반 비용 민감도.

사전등록 projects/recession/prereg.md ## r176.

노출과 턴오버 정의(잠금)
- r097: w97 = 0.5*w6 + 0.5*w10, 턴오버 = |w_t - w_{t-1}|
- r098: 자산 i 노출 e_i in {0, 0.2}, 턴오버 = 0.5*(sum|Δe_i| + |Δcash|)
- r101: 국가 i 노출 = g*share_i (살아 있는 국가만), cash = 1-g, 같은 식
- 계좌 r_t = sum(노출*x) + cash*cash_t - (c/1e4)*턴오버_t
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import projx as P  # noqa: E402


def turnover(E):
    """E: (n,k) 노출 행렬. 첫 달은 매매 없음. 0.5*(sum|Δ노출| + |Δcash|)."""
    n = E.shape[0]
    T = np.zeros(n)
    prev = E[0].copy()
    prevc = 1.0 - prev.sum()
    for t in range(1, n):
        cur = E[t]
        curc = 1.0 - cur.sum()
        T[t] = 0.5 * (np.abs(cur - prev).sum() + abs(curc - prevc))
        prev, prevc = cur, curc
    return T


def account(E, X, cashret, cbp, T=None):
    """회전 기반 비용을 뺀 계좌 수익(%). cbp는 편도 bp/턴오버 1단위."""
    if T is None:
        T = turnover(E)
    gross = (E * X).sum(axis=1) + (1.0 - E.sum(axis=1)) * cashret
    return gross - (cbp / 1e4) * T, T


# ---------- 계좌 생성 (원 실험과 같은 경로) ----------

def build_097():
    ser = P.us()
    idx = np.arange(10, len(ser["month"]))
    w6 = P.weights_ma(P.ma_f(ser["price"], 6))[idx]
    w10 = P.weights_ma(P.ma_f(ser["price"], 10))[idx]
    w97 = 0.5 * w6 + 0.5 * w10
    E = w97.reshape(-1, 1)
    X = ser["x"][idx].reshape(-1, 1)
    cash = ser["cash"][idx]
    b = ser["x"][idx]              # B0: 전액 투자
    return dict(id=97, name="6·10개월 계좌 반반 혼합", E=E, X=X, cash=cash, b=b,
                months=ser["month"][idx], block=120, seed=343004)


def build_098():
    px = {k: P.month_end(os.path.join(P.RAW, v)) for k, v in P.ETF5.items()}
    keys = list(px.keys())
    allm = sorted(set.intersection(*[set(v) for v in px.values()]))
    nA = len(allm)
    cashe = P.cash_vec(np.array(allm))
    expo = []
    Erows = []
    for i in range(10, nA - 1):
        on = []
        for k in keys:
            hist = [px[k][x] for x in allm[: i + 1]]
            f = 100.0 * np.log(hist[-1] / np.mean(hist[-11:]))
            on.append(0.2 if f >= 0 else 0.0)
        Erows.append((i + 1, on))
    keep = list(range(11, nA))
    Emap = {t: e for t, e in Erows}
    E = np.array([Emap[t] for t in keep])
    X = np.array([[100.0 * (px[k][allm[t]] / px[k][allm[t - 1]] - 1.0) for k in keys] for t in keep])
    cash = cashe[keep]
    b = X.mean(axis=1)   # B0: 5자산 동일가중 100%
    return dict(id=98, name="Faber 10개월 SMA 5자산 배분", E=E, X=X, cash=cash, b=b,
                months=np.array(allm)[keep], block=60, seed=343005)


def build_101():
    zmap, smap = {}, {}
    for cc in P.MONTHLY:
        s = P.country(cc)
        p_ = s["price"]
        z = np.full(len(p_), np.nan)
        for i in range(13, len(p_)):
            if i >= 24:
                sd = s["x"][i - 24:i].std(ddof=1)
                if sd > 0:
                    z[i] = 100.0 * (p_[i] / p_[i - 12] - 1.0) / (sd * np.sqrt(12.0))
        smap[cc] = s
        zmap[cc] = dict(zip([int(x) for x in s["month"]], z))
    allm = sorted(set.union(*[set(smap[c]["month"]) for c in P.MONTHLY]))
    pm = {c: dict(zip([int(x) for x in smap[c]["month"]], smap[c]["price"])) for c in P.MONTHLY}
    cm = {c: dict(zip([int(x) for x in smap[c]["month"]], smap[c]["cash"])) for c in P.MONTHLY}
    have = set().union(*[set(pm[c]) for c in pm])
    codes = list(P.MONTHLY)
    rows = []
    for m in allm:
        if m + 1 not in have:
            continue
        live = [c for c in codes if m in zmap[c] and not np.isnan(zmap[c][m])
                and (m + 1) in pm[c] and m in pm[c]]
        if len(live) < 5:
            continue
        vals = np.array([zmap[c][m] for c in live])
        zp = float(vals.mean())
        g = float(np.clip(0.5 + 0.5 * zp, 0.0, 1.0))
        pos = np.array([max(0.0, v) for v in vals])
        tot = pos.sum()
        if tot <= 0:
            continue
        share = pos / tot
        xs = np.array([100.0 * (pm[c][m + 1] / pm[c][m] - 1.0) for c in live])
        cs = np.array([float(cm[c][m + 1]) for c in live])
        e = {c: 0.0 for c in codes}
        for j, c in enumerate(live):
            e[c] = g * share[j]
        rows.append((m + 1, e, xs, cs))
    mon = np.array([r[0] for r in rows])
    E = np.array([[r[1][c] for c in codes] for r in rows])
    X = np.array([[100.0 * (pm[c][mon[j]] / pm[c][mon[j] - 1] - 1.0) if E[j, i] > 0 else 0.0
                   for i, c in enumerate(codes)] for j in range(len(mon))])
    cash = np.array([r[3].mean() for r in rows])
    b = np.array([r[2].mean() for r in rows])   # B0: 살아 있는 국가 동일가중 100%
    return dict(id=101, name="Antonacci 듀얼 모멘텀(11개국)", E=E, X=X, cash=cash, b=b,
                months=mon, block=120, seed=343008)


BUILDERS = {97: build_097, 98: build_098, 101: build_101}


# ---------- 판정 ----------

def evaluate(r, b, cash, block, seed, reps=P.REPS):
    target = P.mdd(r)
    grid = np.arange(0.0, 1.2001, 0.005)
    g = float(min(grid, key=lambda gg: abs(P.mdd(gg * b + (1 - gg) * cash) - target)))
    b_dd = g * b + (1 - g) * cash
    half = len(r) // 2
    p = P.block_p(r, b, block, reps, seed)
    return dict(n=int(len(r)), dsr=P.sr(r) - P.sr(b), p=float(p),
                half1=P.sr(r[:half]) - P.sr(b[:half]),
                half2=P.sr(r[half:]) - P.sr(b[half:]),
                sr=P.sr(r), sr_b0=P.sr(b), sr_cdd=P.sr(b_dd), g_dd=g,
                cagr=P.cagr(r), mdd=target, mdd_b0=P.mdd(b))


def break_even(ds, cgrid):
    """ΔSR(c) 부호가 바뀌는 지점의 선형 보간. 부호 반전이 없으면 nan."""
    prev_c, prev_d = None, None
    for c, d in zip(cgrid, ds):
        if prev_d is not None and prev_d > 0 >= d:
            return float(prev_c + (c - prev_c) * prev_d / (prev_d - d))
        prev_c, prev_d = c, d
    return float("nan")
