"""C014 — 공적분 페어 트레이딩(유동성 상위 20, 스프레드 z 진입·청산).

사전등록: projects/coin/prereg.md ## C014 (커밋 TBD).
s = log P_i − β log P_j (β는 120일 OLS), z = (s − 60일 평균)/60일 표준편차.
|z| > 문턱 진입, |z| < 0.5 또는 10거래일 보유 후 청산. 달러중립, 활성 쌍 동일가중, 비용 5bp/회전.
"""
import itertools
import json
import platform
from pathlib import Path

import numpy as np
import pandas as pd

import data as D

OUT = Path(__file__).resolve().parent

ANN = 365.0
FEE = 0.0005
TOP = 20
MIN_NAMES = 40
MIN_AGE = 60
BETA_WIN = 120
Z_WIN = 60
MAX_HOLD = 10
EXIT_Z = 0.5
THR_MAIN = 2.0
THR_GRID = [1.5, 2.5]
START = pd.Timestamp("2021-08-01")
B = 10000
BLOCK = 21
HAC_L = 30
DELTA_STAR = 1.5
SEEDS = [20261118, 20261119, 20261120]


def month_ends(idx):
    s = pd.Series(idx, index=idx)
    return [pd.Timestamp(x) for x in s.groupby([idx.year, idx.month]).max().values]


def build_universe(C, Q, top=TOP, min_names=MIN_NAMES):
    age = C.notna().cumsum()
    qv30 = Q.rolling(30, min_periods=20).mean()
    uni = {}
    for me in month_ends(C.index):
        ok = (age.loc[me] >= MIN_AGE) & C.loc[me].notna() & qv30.loc[me].notna()
        cand = qv30.loc[me][ok].dropna()
        if len(cand) < min_names:
            continue
        uni[me] = list(cand.nlargest(top).index)
    return uni


def pair_z(L, i, j, t0, t1):
    """해당 월 구간의 z 시계열. β는 t0 직전 120일로 추정한다."""
    hist = L.loc[:t0].iloc[-(BETA_WIN + 1):]
    if len(hist) < BETA_WIN * 0.8 or hist[i].isna().any() or hist[j].isna().any():
        return None
    y = hist[i].values
    x = hist[j].values
    vx = np.var(x, ddof=1)
    if vx <= 0:
        return None
    beta = float(np.cov(y, x, ddof=1)[0, 1] / vx)
    if not np.isfinite(beta) or beta <= 0.1 or beta > 10:
        return None
    win = L.loc[:t1].iloc[-(Z_WIN + 80):]
    sp = win[i] - beta * win[j]
    mu = sp.rolling(Z_WIN, min_periods=int(Z_WIN * 0.8)).mean()
    sd = sp.rolling(Z_WIN, min_periods=int(Z_WIN * 0.8)).std(ddof=1)
    z = (sp - mu) / sd
    z = z.loc[(z.index > t0) & (z.index <= t1)]
    return beta, z


def pair_pnl(L, R, i, j, beta, z, thr):
    """z 경로에서 진입·청산 상태기계를 돌려 (일별 손익, 회전, 보유 여부)을 만든다.

    t일 종가에 내린 결정은 t+1일 수익부터 먹는다. 그래서 손익은 직전 결정의
    포지션으로 계산한다(당일 수익을 신호와 겹쳐 먹는 순환을 막는다).
    """
    idx = z.index
    held = 0
    out, turn, live = [], [], []
    w_i, w_j = 1.0 / (1 + beta), beta / (1 + beta)
    prev_pos = 0.0
    for t in idx:
        zi = z.loc[t]
        pos = prev_pos
        if np.isfinite(zi):
            if prev_pos == 0.0:
                if zi <= -thr:
                    pos, held = 1.0, 0
                elif zi >= thr:
                    pos, held = -1.0, 0
            else:
                held += 1
                if abs(zi) < EXIT_Z or held >= MAX_HOLD:
                    pos, held = 0.0, 0
        # 직전 결정으로 보유한 포지션의 오늘 손익
        cur = (prev_pos * w_i, -prev_pos * w_j)
        nxt = (pos * w_i, -pos * w_j)
        turn.append(abs(nxt[0] - cur[0]) + abs(nxt[1] - cur[1]))
        live.append(1.0 if prev_pos != 0.0 else 0.0)
        pnl = cur[0] * R.loc[t, i] + cur[1] * R.loc[t, j]
        out.append(0.0 if not np.isfinite(pnl) else pnl)
        prev_pos = pos
    return np.array(out), np.array(turn), np.array(live)


def run_book(C, R, uni, thr, start=START):
    idx = C.index
    gross = pd.Series(0.0, index=idx)
    cost = pd.Series(0.0, index=idx)
    active = pd.Series(0.0, index=idx)
    n_pairs_used = 0
    uni_keys = sorted(uni)
    for me in uni_keys:
        names = uni[me]
        t0 = me
        later = [x for x in uni_keys if x > me]
        if not later:
            continue
        t1 = later[0]
        days = idx[(idx > t0) & (idx <= t1)]
        if len(days) == 0:
            continue
        for i, j in itertools.combinations(names, 2):
            r = pair_z(np.log(C), i, j, t0, t1)
            if r is None:
                continue
            beta, z = r
            pnl, turn, lv = pair_pnl(C, R, i, j, beta, z, thr)
            if len(pnl) == 0:
                continue
            s = pd.Series(pnl, index=z.index)
            gross.loc[s.index] += s.values
            cost.loc[s.index] += turn * FEE
            active.loc[s.index] += lv
            n_pairs_used += 1
    live = active > 0
    gross = (gross / active.replace(0, np.nan))[live].fillna(0.0)
    cost = (cost / active.replace(0, np.nan))[live].fillna(0.0)
    net = gross - cost
    return dict(gross=gross, cost=cost, net=net, active=active[live],
                pairs=n_pairs_used, turn=cost / FEE)


def hac_t(x, lags=HAC_L):
    x = np.asarray(x, float)
    n = len(x)
    e = x - x.mean()
    var = float(e @ e) / n
    for L in range(1, lags + 1):
        w = 1 - L / (lags + 1)
        var += 2 * w * float(e[L:] @ e[:-L]) / n
    se = np.sqrt(max(var, 1e-18) / n)
    return float(x.mean() / se), float(se)


def summarize(r):
    r = np.asarray(r, float)
    sr = float(r.mean() / r.std(ddof=1) * np.sqrt(ANN))
    t_h, se = hac_t(r)
    T = len(r) / ANN
    se_sr = float(np.sqrt((1 + sr ** 2 / 2) / T))
    c = (1 + r).cumprod()
    return dict(sr=sr, mean_bp=float(r.mean() * 1e4), sd_bp=float(r.std(ddof=1) * 1e4),
                n=int(len(r)), t_hac=t_h, t_iid=float(r.mean() / (r.std(ddof=1) / np.sqrt(len(r)))),
                rho1=float(pd.Series(r).autocorr(1)), se_sr=se_sr, mde=2.8 * se_sr,
                cagr=float(c[-1] ** (ANN / len(r)) - 1),
                mdd=float((c / np.maximum.accumulate(c) - 1).min()))


def boot_sr(x, B=B, block=BLOCK, seed=None):
    rng = np.random.default_rng(seed if seed is not None else SEEDS[1])
    x = np.asarray(x, float)
    n = len(x)
    nb = int(np.ceil(n / block))
    out = np.empty(B)
    for b in range(B):
        st = rng.integers(0, n, nb)
        idx = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        s = x[idx]
        out[b] = s.mean() / s.std(ddof=1) * np.sqrt(ANN)
    return out


def null_sr(std, n, B=B, seed=None):
    rng = np.random.default_rng(seed if seed is not None else SEEDS[2])
    z = rng.standard_normal((B, n)) * std
    return z.mean(1) / z.std(1, ddof=1) * np.sqrt(ANN)


def judge(r):
    s = summarize(r)
    br = boot_sr(r)
    p_boot = float((br >= s["sr"]).mean())
    nl = null_sr(float(np.std(r, ddof=1)), len(r))
    p_null = float((nl >= s["sr"]).mean())
    s.update(p_boot=p_boot, p_null=p_null, p_main=max(p_boot, p_null))
    return s


def main():
    P = D.build()
    C, Q = P["close"], P["qv"]
    R = np.log(C).diff()
    uni = build_universe(C, Q)
    res = {"meta": dict(built=pd.Timestamp.utcnow().strftime("%Y-%m-%dT%H:%M"),
                        python=platform.python_version(), symbols=P["meta"]["symbols"], seeds=SEEDS)}

    bk = run_book(C, R, uni, THR_MAIN)
    r = bk["net"]
    s = judge(r.values)
    s["delta_star"] = DELTA_STAR
    res["sample"] = dict(start=str(r.index[0].date()), end=str(r.index[-1].date()),
                         days=int(len(r)), years=float(len(r) / ANN), months=len(uni),
                         pairs=int(bk["pairs"]), turn_mean=float(bk["turn"].mean()),
                         cost_drag=float(bk["cost"].mean() * ANN),
                         active_mean=float(bk["active"].mean()))
    res["main"] = s
    mid = len(r) // 2
    res["halves"] = dict(split=str(r.index[mid].date()),
                         h1=summarize(r.values[:mid]), h2=summarize(r.values[mid:]))
    res["grid"] = {}
    for thr in THR_GRID:
        bg = run_book(C, R, uni, thr)
        res["grid"][f"thr{thr}"] = summarize(bg["net"].values)
    res["robust"] = dict(cost_zero=summarize(bk["gross"].values)["sr"],
                         cost_2x=summarize((bk["gross"] - 2 * bk["cost"]).values)["sr"])
    btc = C["BTCUSDT"].pct_change().reindex(r.index)
    res["bench"] = dict(btc=summarize(btc.dropna().values),
                        corr_btc=float(np.corrcoef(r.values, btc.fillna(0).values)[0, 1]))
    res["by_year"] = {str(y): dict(n=int(len(g)), sr=float(g.mean() / g.std(ddof=1) * np.sqrt(ANN)),
                                   mean_bp=float(g.mean() * 1e4))
                      for y, g in r.groupby(r.index.year)}
    ok_sign = s["sr"] > 0
    ok_p = s["p_main"] < 0.05
    ok_mde = s["mde"] <= DELTA_STAR
    ok_h = res["halves"]["h1"]["sr"] > 0 and res["halves"]["h2"]["sr"] > 0
    verdict = "미확정" if not ok_mde else ("WATCH" if (ok_sign and ok_p and ok_h) else "FAIL")
    res["verdict"] = dict(verdict=verdict, sign_ok=ok_sign, p_ok=ok_p, mde_ok=ok_mde, halves_ok=ok_h)

    (OUT / "result.json").write_text(json.dumps(res, indent=1, default=float, ensure_ascii=False))
    r.to_csv(OUT / "book_daily.csv")
    print("sample", res["sample"])
    print("main", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in s.items()})
    print("halves", round(res["halves"]["h1"]["sr"], 3), round(res["halves"]["h2"]["sr"], 3))
    print("grid", {k: (round(v["sr"], 3), round(v["t_hac"], 2)) for k, v in res["grid"].items()})
    print("robust", {k: round(v, 3) for k, v in res["robust"].items()})
    print("by_year", {k: (round(v["sr"], 2), round(v["mean_bp"], 1)) for k, v in res["by_year"].items()})
    print("verdict", res["verdict"])


if __name__ == "__main__":
    main()
