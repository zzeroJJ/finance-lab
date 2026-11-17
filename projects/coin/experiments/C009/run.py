"""C009 — 브레드스 타이밍: 상위 100 중 MA 위 비율로 BTC 일별 노출을 조절.

사전등록: projects/coin/prereg.md ## C009.
주 통계량: r_{t+1}(bp) = a + beta*f_t + e 의 기울기 beta. HAC(30) t, 귀무중심 블록 부트스트랩 p.
자료: data/raw/um/panels.pkl (um_perp_klines_c004 캐시), data/raw/btcusdt_binance_1d.csv
"""
import json
import platform
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
RAW = ROOT / "data" / "raw"
OUT = Path(__file__).resolve().parent

ANN = 365.0
FEE = 10.0            # bp per unit turnover (C007과 같은 값)
TOP = 100
MIN_NAMES = 120
MIN_AGE = 60
START = pd.Timestamp("2021-10-01")
MA_MAIN = 50
MA_GRID = [50, 100, 200]
HAC_L = 30
BLOCK = 21
B = 10000
DELTA_STAR = 10.0     # bp/day per 1 f
SEEDS = [20261117, 3201, 3202, 3203, 3204]
PLACEBO = 200

EXCL_RE = re.compile(
    r"^(USDC|BUSD|TUSD|FDUSD|USDP|DAI|EUR|GBP|AEUR|BTCDOM|DEFI|FOOTBALL|BLUEBIRD"
    r"|USDE|RLUSD|PAXG|XAUT)USDT$"
)


# ---------- 자료 ----------
def load_panel():
    P = pd.read_pickle(RAW / "um" / "panels.pkl")
    common = set(P["close"].columns) & set(P["qv"].columns)
    cols = [c for c in P["close"].columns
            if c in common and not EXCL_RE.match(c) and "_" not in c and "SETTLED" not in c]
    return {k: v[cols] for k, v in P.items() if k in ("close", "qv")}


def load_btc():
    d = pd.read_csv(RAW / "btcusdt_binance_1d.csv", parse_dates=["date"], index_col="date")
    d = d[~d.index.duplicated()].sort_index()
    return d.close.astype(float)


def month_ends(idx):
    s = pd.Series(idx, index=idx)
    return [pd.Timestamp(x) for x in s.groupby([idx.year, idx.month]).max().values]


def build_universe(C, QV, top=TOP, min_names=MIN_NAMES):
    age = C.notna().cumsum()
    qv30 = QV.rolling(30, min_periods=20).mean()
    uni = {}
    for me in month_ends(C.index):
        ok = (age.loc[me] >= MIN_AGE) & C.loc[me].notna() & qv30.loc[me].notna()
        cand = qv30.loc[me][ok].dropna()
        if len(cand) < min_names:
            continue
        uni[me] = list(cand.nlargest(top).index)
    return uni


def breadth(C, uni, ma):
    """b_t = 그날 유니버스 중 종가 > SMA_ma 인 비율. 월 단위로 유니버스를 적용한다."""
    above = (C > C.rolling(ma, min_periods=ma).mean()).astype(float).where(C.notna())
    out = pd.Series(index=C.index, dtype=float)
    for me in sorted(uni):
        names = [n for n in uni[me] if n in above.columns]
        out.loc[me:] = above[names].loc[me:].mean(axis=1)
    return out.dropna()


def signal_series(C, uni, ma):
    b = breadth(C, uni, ma)
    f = 2.0 * b - 1.0
    return f.loc[START:]


# ---------- 통계 ----------
def ols_beta(x, y):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    xc = x - x.mean()
    return float((xc * (y - y.mean())).sum() / (xc * xc).sum())


def nw_se(x, y, lag=HAC_L):
    """기울기와 Newey-West(HAC) SE. 샌드위치를 x 스케일과 무관하게 계산한다.

    2026-11-17 정정: C007에서 물려받은 구현은 se²를 s/(sxx·n)으로 나눠
    참값의 var(x)배가 됐다. x의 표준편차가 1이 아니면 SE가 sqrt(var(x))배로
    줄어 t가 부풀었다. 아래는 Var(b) = S/(Σxc²)² 를 그대로 쓴다.
    """
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    xc, yc = x - x.mean(), y - y.mean()
    sxx = float((xc * xc).sum())
    b = float((xc * yc).sum() / sxx)
    u = yc - b * xc
    xu = xc * u
    S = float((xu * xu).sum())
    for l in range(1, lag + 1):
        w = 1.0 - l / (lag + 1.0)
        S += 2.0 * w * float((xu[l:] * xu[:-l]).sum())
    se = float(np.sqrt(S / (sxx * sxx) * n / (n - 2)))
    se_iid = float(np.sqrt(((u * u).sum() / (n - 2)) / sxx))
    return b, se, se_iid


def boot_beta_null(x, y, B=B, block=BLOCK, seed=SEEDS[0]):
    """귀무중심: 잔차를 블록 재표본해 y* = mean(y) + e* 로 만들고 같은 x에 회귀."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    b_obs = ols_beta(x, y)
    e = y - (y.mean() + b_obs * (x - x.mean()))
    e = e - e.mean()
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    hits = 0
    done = 0
    while done < B:
        m = min(1000, B - done)
        starts = rng.integers(0, n, size=(m, nb))
        idx = (starts[:, :, None] + np.arange(block)[None, None, :]) % n
        idx = idx.reshape(m, nb * block)[:, :n]
        ys = y.mean() + e[idx]                      # (m, n) 귀무 표본
        xc = x - x.mean()
        bs = (yc_of(ys) * xc).sum(axis=1) / (xc * xc).sum()
        hits += int((bs >= b_obs).sum())
        done += m
    return b_obs, hits / B


def yc_of(ys):
    return ys - ys.mean(axis=1, keepdims=True)


def null_p_normal(x, y, B=B, seed=SEEDS[1]):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    b_obs = ols_beta(x, y)
    rng = np.random.default_rng(seed)
    mu, sd = y.mean(), y.std(ddof=1)
    xc = x - x.mean()
    hits = 0
    done = 0
    while done < B:
        m = min(1000, B - done)
        ys = rng.normal(mu, sd, size=(m, len(x)))
        bs = (yc_of(ys) * xc).sum(axis=1) / (xc * xc).sum()
        hits += int((bs >= b_obs).sum())
        done += m
    return hits / B


def perf(r_bp):
    x = np.asarray(r_bp, float)
    eq = np.cumprod(1.0 + x / 10000.0)
    n = len(x)
    cagr = eq[-1] ** (ANN / n) - 1.0
    peak = np.maximum.accumulate(eq)
    mdd = float((eq / peak - 1.0).min())
    sd = x.std(ddof=1)
    return {"n": int(n), "cagr": float(cagr), "mdd": mdd,
            "sharpe": float(x.mean() / sd * np.sqrt(ANN)) if sd > 0 else None,
            "calmar": float(cagr / abs(mdd)) if mdd < 0 else None,
            "total": float(eq[-1] - 1.0),
            "mean_bp": float(x.mean()), "sd_bp": float(sd)}


def book(f, btc_ret_bp, fee=FEE):
    """w_t = clip(0.5+0.5f_{t-1},0,1) 로 t일 수익을 받는다."""
    w = (0.5 + 0.5 * f.shift(1)).clip(0, 1)
    df = pd.concat({"w": w, "r": btc_ret_bp}, axis=1).dropna()
    turn = df.w.diff().abs().fillna(df.w.iloc[0])
    gross = df.w * df.r
    net = gross - turn * fee
    return df, w, gross, net, turn, df.index


def main():
    res = {}
    P = load_panel()
    C, QV = P["close"], P["qv"]
    uni = build_universe(C, QV)
    btc = load_btc()
    r_btc = np.log(btc).diff() * 10000.0

    # 유니버스/표본 확인
    res["sample"] = {
        "uni_months": len(uni), "uni_first": str(min(uni).date()) if uni else None,
        "uni_last": str(max(uni).date()) if uni else None,
        "uni_mean_names": float(np.mean([len(v) for v in uni.values()])),
    }

    # 시장 폭 자체의 성질
    b_main = breadth(C, uni, MA_MAIN)
    res["breadth_desc"] = {
        "start": str(b_main.index.min().date()), "days": int(len(b_main)),
        "mean": float(b_main.mean()), "sd": float(b_main.std(ddof=1)),
        "ac1": float(b_main.autocorr(1)),
        "min": float(b_main.min()), "max": float(b_main.max()),
    }

    # 주 검정
    f_main = signal_series(C, uni, MA_MAIN)
    pair = pd.concat({"f": f_main.shift(1), "r": r_btc}, axis=1).dropna()
    x, y = pair.f.to_numpy(), pair.r.to_numpy()
    b, se, se_iid = nw_se(x, y, HAC_L)
    mde = 2.8 * se
    _, p_boot = boot_beta_null(x, y)
    p_null = null_p_normal(x, y)
    res["main"] = {
        "ma": MA_MAIN, "n": int(len(x)),
        "start": str(pair.index.min().date()), "end": str(pair.index.max().date()),
        "beta_bp": b, "se_hac_bp": se, "se_iid_bp": se_iid,
        "se_ratio": se / se_iid, "t_hac": b / se, "t_iid": b / se_iid,
        "mde_bp": mde, "delta_star_bp": DELTA_STAR,
        "p_boot": p_boot, "p_null": p_null, "p_main": max(p_boot, p_null),
        "f_sd": float(pair.f.std(ddof=1)), "f_ac1": float(f_main.autocorr(1)),
        "rho1_y": float(np.corrcoef(y[1:], y[:-1])[0, 1]),
    }

    # 성과
    df, w, gross, net, turn, idx = book(f_main, r_btc)
    res["perf_tilt"] = perf(net)
    res["perf_tilt"]["turnover_per_day"] = float(turn.mean())
    res["perf_tilt"]["exposure_mean"] = float(df.w.mean())
    res["perf_const50"] = perf(0.5 * df.r - 0.0)
    bh = df.r
    res["perf_bh"] = perf(bh)
    # 반쪽
    mid = df.index[len(df) // 2]
    halves = {}
    for name, mask in (("h1", df.index <= mid), ("h2", df.index > mid)):
        sub = pair.loc[pair.index.isin(df.index[mask])]
        if len(sub) > 100:
            bh_, seh, _ = nw_se(sub.f.to_numpy(), sub.r.to_numpy(), HAC_L)
            halves[name] = {"end": str(sub.index.max().date()), "n": int(len(sub)),
                            "beta_bp": bh_, "t_hac": bh_ / seh,
                            "sr_tilt": perf(net[df.index.isin(sub.index)])["sharpe"]}
    res["halves"] = halves

    # 격자
    grid = {}
    ws = {}
    for ma in MA_GRID:
        f = signal_series(C, uni, ma)
        pr = pd.concat({"f": f.shift(1), "r": r_btc}, axis=1).dropna()
        bb, ss, _ = nw_se(pr.f.to_numpy(), pr.r.to_numpy(), HAC_L)
        grid[f"ma{ma}"] = {"n": int(len(pr)), "beta_bp": bb, "t_hac": bb / ss,
                           "mde_bp": 2.8 * ss}
        d_, w_, g_, n_, t_, _ = book(f, r_btc)
        ws[ma] = d_.w
    res["grid"] = grid
    corr = pd.DataFrame(ws).dropna().corr()
    res["grid_corr"] = {"median": float(np.median(corr.to_numpy()[np.triu_indices(3, 1)])),
                        "matrix": corr.round(4).to_dict()}

    # 강건성
    rob = {}
    for name, fee in (("cost0", 0.0), ("cost2x", 20.0)):
        d_, w_, g_, n_, t_, _ = book(f_main, r_btc, fee=fee)
        rob[name] = {"cagr": perf(n_)["cagr"], "mdd": perf(n_)["mdd"],
                     "sharpe": perf(n_)["sharpe"]}
    rob["long_only_universe_ew"] = None
    # 유니버스 동일가중 롱온리 (비교용)
    ew = C.pct_change().mean(axis=1) * 10000.0
    ew = ew.loc[df.index]
    rob["universe_ew"] = perf(ew)
    res["robust"] = rob

    # 플라시보: 무작위 100종목 유니버스로 만든 브레드스 (같은 MA·회전)
    rng = np.random.default_rng(SEEDS[2])
    allcols = list(C.columns)
    pl = []
    for i in range(PLACEBO):
        names = rng.choice(allcols, size=min(TOP, len(allcols)), replace=False)
        sub_uni = {me: [n for n in names if n in C.columns] for me in uni}
        fb = breadth(C, sub_uni, MA_MAIN)
        pr = pd.concat({"f": (2 * fb - 1).shift(1), "r": r_btc}, axis=1).dropna()
        if len(pr) < 500:
            continue
        pl.append(ols_beta(pr.f.to_numpy(), pr.r.to_numpy()))
    pl = np.array(pl)
    res["placebo"] = {"n": int(len(pl)), "mean_bp": float(pl.mean()),
                      "sd_bp": float(pl.std(ddof=1)),
                      "q05_bp": float(np.quantile(pl, .05)), "q95_bp": float(np.quantile(pl, .95)),
                      "p_placebo": float((pl >= b).mean())}

    # 연도별
    yr = {}
    for k, g in pair.groupby(pair.index.year):
        if len(g) > 60:
            yr[str(k)] = {"n": int(len(g)), "beta_bp": ols_beta(g.f, g.r),
                          "mean_bp": float(g.r.mean())}
    res["by_year"] = yr

    # 판정
    h1, h2 = halves.get("h1", {}).get("beta_bp"), halves.get("h2", {}).get("beta_bp")
    sign_ok = bool(h1 is not None and h2 is not None and h1 > 0 and h2 > 0)
    if b > 0 and res["main"]["p_main"] < .05 and mde <= DELTA_STAR and sign_ok:
        verdict = "WATCH"
    elif b <= 0 and (res["main"]["p_main"] < .05):
        verdict = "FAIL"
    elif mde > DELTA_STAR:
        verdict = "미확정"
    elif res["main"]["p_main"] >= .05:
        verdict = "FAIL"
    else:
        verdict = "미확정"
    res["verdict"] = {"verdict": verdict, "sign_ok": sign_ok,
                      "mde_le_delta": bool(mde <= DELTA_STAR)}
    res["env"] = {"python": platform.python_version(), "pandas": pd.__version__,
                  "numpy": np.__version__, "seeds": SEEDS}

    (OUT / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), "utf-8")
    print(json.dumps({k: res[k] for k in ("main", "verdict", "halves", "grid")},
                     indent=1, ensure_ascii=False))
    print("perf tilt", {k: round(v, 4) for k, v in res["perf_tilt"].items() if isinstance(v, float)})
    print("perf const50", {k: round(v, 4) for k, v in res["perf_const50"].items() if isinstance(v, float)})
    print("perf bh", {k: round(v, 4) for k, v in res["perf_bh"].items() if isinstance(v, float)})
    print("placebo", res["placebo"])
    print("breadth", res["breadth_desc"])


if __name__ == "__main__":
    main()
