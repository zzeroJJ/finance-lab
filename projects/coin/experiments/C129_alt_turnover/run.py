"""C129: 알트 거래대금 급증(수급 충격)이 다음 날 수익을 표시하는가.

f_t = Σ s y / Σ s² (절편 없는 횡단면 회귀 기울기, bp/1SD), s = log(qv/qv30) 의 당일 횡단면 표준화(±3).
y = 100*ln(C_{t+1}/C_t) bp. 판정은 prereg.md C129 절에 잠근 그대로.
"""
import json
import numpy as np, pandas as pd

PANEL = "/home/rakazo/shared/finance-lab-data/raw/um/panels.pkl"
START, END = "2020-08-28", "2026-10-30"
SPLIT = "2023-09-29"
TOPN = 100
QVWIN = 30
CLIP = 3.0
SEED = 20261214
BLOCK = 20
BOOT = 5000
OUT = "projects/coin/experiments/C129_alt_turnover/"


def frames(qvwin=QVWIN):
    P = pd.read_pickle(PANEL)
    C, Q = P["close"], P["qv"]
    qvmean = Q.rolling(qvwin, min_periods=max(5, qvwin // 2)).mean()
    shock = np.log(Q.where(Q > 0)) - np.log(qvmean.where(qvmean > 0))
    age = C.notna().cumsum()
    elig = (age >= 60) & C.notna() & C.shift(-1).notna() & qvmean.notna() & (Q > 0) & (qvmean > 0)
    y = 100.0 * np.log(C).diff().shift(-1)      # t+1 수익, t일에 정렬
    return C, Q, qvmean, shock, elig, y


def build(topn=TOPN, qvwin=QVWIN, clipz=CLIP):
    C, Q, qvmean, shock, elig, y = frames(qvwin)
    rank = qvmean.where(elig).rank(axis=1, ascending=False)
    top = elig & (rank <= topn)
    mask = top & shock.notna() & y.notna()
    x = shock.where(mask)
    r = y.where(mask)
    n = mask.sum(axis=1)
    mu = x.mean(axis=1)
    sd = x.std(axis=1, ddof=0)
    s = ((x.sub(mu, axis=0)).div(sd.replace(0, np.nan), axis=0)).clip(-clipz, clipz)
    num = (s * r).sum(axis=1)
    den = (s * s).sum(axis=1)
    f = num / den.replace(0, np.nan)
    out = pd.DataFrame({"f_t": f, "n": n})
    out = out[(out.index >= pd.Timestamp(START)) & (out.index <= pd.Timestamp(END)) & (out["n"] >= 30)]
    out.index.name = "date"
    return out.dropna()


def boot_means(v, block=BLOCK, B=BOOT, seed=SEED):
    v = np.asarray(v, float); n = len(v)
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    means = np.empty(B)
    off = np.arange(block)
    for b in range(B):
        st = rng.integers(0, n, nb)
        idx = ((st[:, None] + off[None, :]).reshape(-1)[:n]) % n
        means[b] = v[idx].mean()
    return means


def hac(v, L=30):
    v = np.asarray(v, float); n = len(v)
    e = v - v.mean()
    g0 = (e @ e) / n
    var = g0
    for l in range(1, L + 1):
        var += 2 * (1 - l / (L + 1)) * ((e[l:] @ e[:-l]) / n)
    se_h = np.sqrt(var / n); se_i = np.sqrt(g0 / n)
    return (v.mean() / se_h if se_h > 0 else np.nan), se_h, se_i


def rebuild_check(days, ref, seed=7):
    """행 단위 독립 재구축: 종목 순서를 섞고 파이썬 루프로 다시 계산."""
    C, Q, qvmean, shock, elig, y = frames()
    rng = np.random.default_rng(seed)
    diffs = []
    for t in days:
        m = elig.loc[t]
        if m.sum() < 30:
            continue
        uni = list(qvmean.loc[t][m].nlargest(TOPN).index)
        rng.shuffle(uni)
        xs, ys = [], []
        for sym in uni:
            q_, mm = Q.loc[t, sym], qvmean.loc[t, sym]
            yy = y.loc[t, sym]
            if not (q_ > 0 and mm > 0) or not np.isfinite(yy):
                continue
            xs.append(np.log(q_ / mm)); ys.append(yy)
        xs = np.array(xs); ys = np.array(ys)
        s = np.clip((xs - xs.mean()) / xs.std(), -CLIP, CLIP)
        got = (s * ys).sum() / (s * s).sum()
        if t in ref.index:
            diffs.append(abs(got - ref.loc[t, "f_t"]))
    return float(max(diffs))


def main():
    df = build()
    f = df["f_t"]
    n_days = len(f)
    mean = float(f.mean())
    means = boot_means(f.values)
    p_boot = float((means <= 0).mean())
    mde = float(means.std(ddof=1) * 2.8)
    t_h, se_h, se_i = hac(f.values)
    rho1 = float(f.autocorr(1))
    split = pd.Timestamp(SPLIT)
    h1 = float(f[f.index <= split].mean()); h2 = float(f[f.index > split].mean())
    ci = [float(np.percentile(means, 5)), float(np.percentile(means, 95))]

    days = list(df.index[::40])
    s1 = rebuild_check(days, df)

    # 정렬 점검: 수익을 t+1 대신 t(당일)로 쓰면 계열이 달라져야 한다(같으면 정렬 오류)
    C, Q, qvmean, shock, elig, y = frames()
    same = 100.0 * np.log(C).diff()
    m = elig & shock.notna() & same.notna()
    x = shock.where(m); r = same.where(m)
    mu = x.mean(axis=1); sd = x.std(axis=1, ddof=0)
    ss = ((x.sub(mu, axis=0)).div(sd.replace(0, np.nan), axis=0)).clip(-CLIP, CLIP)
    f_same = ((ss * r).sum(axis=1) / (ss * ss).sum(axis=1)).reindex(df.index)
    s3 = float((f_same - f).abs().min())
    d2 = build(topn=TOPN, qvwin=QVWIN)  # 같은 식 두 번째 실행
    s2 = float((d2["f_t"] - f).abs().max())

    res = dict(id="C129", window=[str(f.index[0].date()), str(f.index[-1].date())],
               n_days=n_days, n_universe_median=float(df["n"].median()),
               f_bp_per_sd=mean, p_boot=p_boot, ci90=ci, mde=mde, rho1=rho1,
               hac_t=t_h, se_hac=se_h, se_iid=se_i, hac_ratio=float(se_h / se_i),
               half1=dict(frm=str(f.index[0].date()), to=SPLIT, n=int((f.index <= split).sum()), f=h1),
               half2=dict(frm=SPLIT, to=str(f.index[-1].date()), n=int((f.index > split).sum()), f=h2),
               selfcheck=dict(rebuild_maxdiff=s1, rerun_maxdiff=s2, same_day_min_absdiff=s3),
               mean_abs_f=float(f.abs().mean()), f_sd=float(f.std(ddof=1)))
    sens = {}
    for name, kw in {"uni50": dict(topn=50), "uni200": dict(topn=200), "qv7": dict(qvwin=7)}.items():
        d = build(**kw)
        sens[name] = dict(n_days=len(d), f=float(d["f_t"].mean()))
    res["sens"] = sens
    print(json.dumps(res, ensure_ascii=False, indent=1, default=str))
    with open(OUT + "result.json", "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
    df.to_csv(OUT + "daily_f.csv", float_format="%.6f")
    return res


if __name__ == "__main__":
    main()
