"""e493 — A9 마스크 6개 달력 효과가 금에도 있나 (주식 밖 첫 검정).

주 통계량 f = 10000 * [평균(r | 유니온) - 평균(r | 비유니온)], bp/일.
r = LBMA 금 오후 고시(USD/oz) 일별 로그수익, bp. 기준 달력은 S&P 거래일.
유니온 = TOM, SANTA, T7, WOM1xDOWF, WOM1xDOWW, WOM5xDOWW (e491·e492와 같은 6개).

사용: python driver.py [power|main|sens|selftest]
power 모드는 SD·SE·MDE와 일수만 출력한다(주 통계량 점값 없음).
"""
import sys, json, hashlib
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
RAW = Path(__file__).resolve().parents[4] / "data" / "raw"
SP = RAW / "sp500_yahoo_1d_20261022.csv"
AU = RAW / "lbma_gold_pm_1d.csv"
GC = RAW / "gold_gcf_yahoo_1d.csv"
GC_OLD = RAW / "gold_gcf_yahoo_1d_20261027.csv"

START, END = "1968-04-01", "2026-02-25"
SPLIT = "1997-01-01"
GAPMAX = 4           # 금 고시일 간격이 이보다 크면 그 수익률은 결측(연휴·휴장)
RCLIP = 2500.0       # |r| > 25% 는 결측
BLOCK = 21
B = 2000
K_MDE = 2.8
SEED_B, SEED_P, SEED_S, SEED_T = 493001, 493002, 493003, 493004
NAMES = ["TOM", "SANTA", "T7", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW"]

# δ* 는 검정력 점검(SE·MDE만) 뒤 아래 값을 잠근다. prereg.md e493 §3
DELTA = 7.50          # bp/일 · 검정력 점검(MDE 7.0076) 뒤 잠금


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def sp_dates():
    df = pd.read_csv(SP, usecols=["Date", "Close"])
    df["Date"] = pd.to_datetime(df["Date"])
    df = df.sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
    return df["Date"].values.astype("datetime64[D]").astype("int64"), df["Close"].values.astype(float)


def gold_series(path, date_col="date", val_col="close"):
    df = pd.read_csv(path)
    df.columns = [c.strip().lower() for c in df.columns]
    df = df.rename(columns={date_col: "d", val_col: "v"})[["d", "v"]]
    df["d"] = pd.to_datetime(df["d"])
    df = df.dropna().astype({"v": float}).sort_values("d").drop_duplicates("d").reset_index(drop=True)
    return df


def build(gold_path=AU, date_col="date", val_col="close"):
    sdt, sc = sp_dates()
    g = gold_series(gold_path, date_col, val_col)
    gd = g["d"].values.astype("datetime64[D]").astype("int64")
    gv = g["v"].values
    gr = np.full(len(gv), np.nan)
    gr[1:] = 1e4 * np.diff(np.log(gv))
    gap = np.r_[9999, np.diff(gd)]
    gr[gap > GAPMAX] = np.nan
    gr[np.abs(gr) > RCLIP] = np.nan
    # S&P 달력에 금 값을 얹는다
    pos = np.searchsorted(gd, sdt)
    same = np.zeros(len(sdt), bool)
    okpos = pos < len(gd)
    same[okpos] = gd[pos[okpos]] == sdt[okpos]
    dt = sdt[same]
    r = gr[pos[same]]
    lo = int(np.datetime64(START, "D").astype("int64"))
    hi = int(np.datetime64(END, "D").astype("int64"))
    sel = (dt >= lo) & (dt <= hi)
    dt, r = dt[sel], r[sel]
    m = masks(dt)
    m = {k: v & np.isfinite(r) for k, v in m.items()}
    U = np.zeros(len(dt), bool)
    for k in NAMES:
        U |= m[k]
    return dict(dt=dt, r=r, m=m, U=U, hashes=dict(sp=sha(SP), gold=sha(gold_path)))


def masks(dt):
    x = dt.astype("datetime64[D]")
    mon = x.astype("datetime64[M]")
    mo = mon.astype("int64") % 12 + 1
    dom = (x - mon).astype("int64") + 1
    dow = (dt + 3) % 7                       # 0=월
    wom = np.minimum((dom - 1) // 7 + 1, 5)
    out = {}
    out["T7"] = (mo == 7) & (dom <= 5)
    out["SANTA"] = ((mo == 12) & (dom >= 24)) | ((mo == 1) & (dom <= 2))
    last = np.zeros(len(dt), bool)
    for y in np.unique(x.astype("datetime64[Y]")):
        sel = x.astype("datetime64[Y]") == y
        for m in np.unique(mo[sel]):
            ii = np.where(sel & (mo == m))[0]
            last[ii[-1]] = True
    out["TOM"] = last | (dom <= 3)
    out["WOM1xDOWF"] = (wom == 1) & (dow == 4)
    out["WOM1xDOWW"] = (wom == 1) & (dow == 2)
    out["WOM5xDOWW"] = (wom == 5) & (dow == 2)
    return out


def f_stat(r, U):
    ok = np.isfinite(r)
    a, b = U & ok, (~U) & ok
    if a.sum() < 2 or b.sum() < 2:
        return np.nan
    return float(r[a].mean() - r[b].mean())


def boot(dat, U=None, Bn=B, seed=SEED_B, block=BLOCK):
    r = dat["r"]
    U = dat["U"] if U is None else U
    rng = np.random.default_rng(seed)
    n = len(r)
    nb = int(np.ceil(n / block))
    out = np.empty(Bn)
    for i in range(Bn):
        st = rng.integers(0, n, nb)
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out[i] = f_stat(r[ii], U[ii])
    return out


def p_boot(draws):
    d = draws[np.isfinite(draws)]
    return float(min(1.0, 2.0 * min(np.mean(d <= 0.0), np.mean(d >= 0.0))))


def p_null(dat, U=None, Bn=B, seed=SEED_P):
    r = dat["r"]
    U = dat["U"] if U is None else U
    k = int(U.sum())
    rng = np.random.default_rng(seed)
    n = len(r)
    out = np.empty(Bn)
    for i in range(Bn):
        ai = np.zeros(n, bool)
        ai[rng.choice(n, k, replace=False)] = True
        out[i] = f_stat(r, ai)
    return out


def p_two_from_null(draws, f):
    d = draws[np.isfinite(draws)]
    return float(min(1.0, 2.0 * min(np.mean(d <= f), np.mean(d >= f))))


def halves(dat, U=None, split=SPLIT):
    r = dat["r"]
    U = dat["U"] if U is None else U
    sp = int(np.datetime64(split, "D").astype("int64"))
    a, b = dat["dt"] < sp, dat["dt"] >= sp
    return f_stat(r[a], U[a]), f_stat(r[b], U[b]), int(a.sum()), int(b.sum())


def holm(ps):
    ps = np.asarray(ps, float)
    idx = np.argsort(ps)
    m = len(ps)
    adj = np.empty(m)
    run = 0.0
    for rank, i in enumerate(idx):
        val = min(1.0, (m - rank) * ps[i])
        run = max(run, val)
        adj[i] = run
    return adj


def power():
    dat = build()
    r, U = dat["r"], dat["U"]
    ok = np.isfinite(r)
    n1, n0 = int((U & ok).sum()), int((~U & ok).sum())
    sd1, sd0 = float(np.nanstd(r[U & ok], ddof=1)), float(np.nanstd(r[~U & ok], ddof=1))
    se = float(np.sqrt(sd1**2 / n1 + sd0**2 / n0))
    out = dict(n_obs=int(ok.sum()), n_mask=n1, n_non=n0, w_mask=round(100 * n1 / ok.sum(), 3),
               sd_mask=round(sd1, 3), sd_non=round(sd0, 3), se=round(se, 4),
               mde=round(K_MDE * se, 4))
    per = {k: int(v.sum()) for k, v in dat["m"].items()}
    print(json.dumps(dict(power=out, mask_days=per,
                          dates=[str(dat["dt"][0].astype("datetime64[D]")),
                                 str(dat["dt"][-1].astype("datetime64[D]"))]), indent=1))
    return out


def main(delta=None):
    dat = build()
    f = f_stat(dat["r"], dat["U"])
    bd = boot(dat)
    nd = p_null(dat)
    pb = p_boot(bd)
    pn = p_two_from_null(nd, f)
    se = float(np.nanstd(bd, ddof=1))
    h1, h2, n1, n2 = halves(dat)
    per = {}
    for k in NAMES:
        fk = f_stat(dat["r"], dat["m"][k])
        bk = boot(dat, U=dat["m"][k])
        nk = p_null(dat, U=dat["m"][k])
        per[k] = dict(n=int(dat["m"][k].sum()), f=round(fk, 4),
                      p_boot=round(p_boot(bk), 4),
                      p_null=round(p_two_from_null(nk, fk), 4),
                      mde=round(K_MDE * float(np.nanstd(bk, ddof=1)), 4),
                      p_main=round(float(max(p_boot(bk), p_two_from_null(nk, fk))), 4))
    pm = [per[k]["p_main"] for k in NAMES]
    adj = holm(pm)
    for k, h in zip(NAMES, adj):
        per[k]["p_holm"] = round(float(h), 4)
    out = dict(f=round(f, 4), p_boot=round(pb, 4), p_null=round(pn, 4),
               p_main=round(max(pb, pn), 4), se=round(se, 4), mde=round(K_MDE * se, 4),
               half1=round(h1, 4), half2=round(h2, 4), n_half1=n1, n_half2=n2,
               n_obs=int(np.isfinite(dat["r"]).sum()), n_mask=int(dat["U"].sum()),
               w_mask=round(100 * dat["U"].sum() / np.isfinite(dat["r"]).sum(), 3),
               mean_mask=round(float(dat["r"][dat["U"]].mean()), 4),
               mean_non=round(float(dat["r"][~dat["U"] & np.isfinite(dat["r"])].mean()), 4),
               boot_med=round(float(np.nanmedian(bd)), 4), delta=delta, per=per,
               hashes=dat["hashes"],
               dates=[str(dat["dt"][0].astype("datetime64[D]")), str(dat["dt"][-1].astype("datetime64[D]"))])
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def sens():
    dat = build()
    res = {}
    variants = {"block63": dict(block=63), "clip1500": None,
                "noT7": dict(drop=["T7"]), "noWOM": dict(drop=["WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW"]),
                "noTOM": dict(drop=["TOM"]), "noSANTA": dict(drop=["SANTA"]),
                "split2000": None}
    for name, kw in variants.items():
        d2 = dict(dat)
        if name == "clip1500":
            r = dat["r"].copy()
            r[np.abs(r) > 1500] = np.nan
            d2["r"] = r
        if kw and kw.get("drop"):
            U = np.zeros(len(dat["r"]), bool)
            for k in NAMES:
                if k not in kw["drop"]:
                    U |= dat["m"][k]
            d2["U"] = U
        f = f_stat(d2["r"], d2["U"])
        bd = boot(d2, block=(kw or {}).get("block", BLOCK))
        nd = p_null(d2)
        h1, h2, _, _ = halves(d2, split="2000-01-01" if name == "split2000" else SPLIT)
        res[name] = dict(f=round(f, 4), p_main=round(max(p_boot(bd), p_two_from_null(nd, f)), 4),
                         se=round(float(np.nanstd(bd, ddof=1)), 4),
                         half1=round(h1, 4), half2=round(h2, 4), n_mask=int(d2["U"].sum()))
    # 금 선물(COMEX 종가) 판본: 2000-08~2026-10, 두 파일 이어 붙임
    g = pd.concat([gold_series(GC_OLD), gold_series(GC)])
    g = g.drop_duplicates("d").sort_values("d")
    tmp = D / "_gc_concat.csv"
    g.to_csv(tmp, index=False)
    d3 = build(gold_path=tmp)
    f = f_stat(d3["r"], d3["U"])
    bd = boot(d3)
    nd = p_null(d3)
    h1, h2, _, _ = halves(d3, split="2013-01-01")
    res["gold_fut_2000"] = dict(f=round(f, 4), p_main=round(max(p_boot(bd), p_two_from_null(nd, f)), 4),
                                se=round(float(np.nanstd(bd, ddof=1)), 4),
                                half1=round(h1, 4), half2=round(h2, 4),
                                n_mask=int(d3["U"].sum()), n_obs=int(np.isfinite(d3["r"]).sum()),
                                first=str(d3["dt"][0].astype("datetime64[D]")),
                                last=str(d3["dt"][-1].astype("datetime64[D]")))
    tmp.unlink()
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def selftest():
    dat = build()
    r, U = dat["r"], dat["U"]
    ok = np.isfinite(r)
    out = {}
    manual = np.zeros(len(r), bool)
    for k in NAMES:
        manual |= dat["m"][k]
    out["a_union_identical"] = bool(np.array_equal(manual, U))
    out["a_counts"] = dict(union=int(U.sum()), sum_masks=int(sum(dat["m"][k].sum() for k in NAMES)))
    a = [r[i] for i in range(len(r)) if U[i] and ok[i]]
    b = [r[i] for i in range(len(r)) if (not U[i]) and ok[i]]
    f_loop = float(np.mean(a) - np.mean(b))
    out["b_f_loop"] = f_loop
    out["c_f_vec"] = round(f_stat(r, U), 6)
    out["b_diff"] = abs(f_loop - f_stat(r, U))
    r2 = r.copy()
    r2[U & ok] += 30.0
    out["c_inject_delta"] = round(f_stat(r2, U) - f_stat(r, U), 4)
    out["d_flip_sum"] = round(f_stat(-r, U) + f_stat(r, U), 12)
    out["e_split_sum"] = int((U & ok).sum() + (~U & ok).sum()) == int(ok.sum())
    rng = np.random.default_rng(SEED_T)
    k = int(U.sum())
    hits = 0
    for i in range(40):
        ai = np.zeros(len(r), bool)
        ai[rng.choice(len(r), k, replace=False)] = True
        bd = boot(dat, U=ai, Bn=400, seed=SEED_T + 1 + i)
        if p_boot(bd) < 0.05:
            hits += 1
    out["f_false_pos"] = dict(hits=hits, of=40, rate=hits / 40)
    bd = boot(dat)
    out["g_boot_med"] = round(float(np.nanmedian(bd)), 4)
    out["g_f"] = round(f_stat(r, U), 4)
    out["g_gap"] = round(abs(float(np.nanmedian(bd)) - f_stat(r, U)), 4)
    out["h_monotone"] = bool(np.all(np.diff(dat["dt"]) > 0))
    out["h_first"] = str(dat["dt"][0].astype("datetime64[D]"))
    out["h_last"] = str(dat["dt"][-1].astype("datetime64[D]"))
    out["h_nan_obs"] = int((~ok).sum())
    # (i) 정렬 점검: 금 값이 있는 S&P 날짜수 / S&P 날짜수
    sdt, _ = sp_dates()
    lo = int(np.datetime64(START, "D").astype("int64"))
    hi = int(np.datetime64(END, "D").astype("int64"))
    s_win = sdt[(sdt >= lo) & (sdt <= hi)]
    out["i_sp_days"] = int(len(s_win))
    out["i_joined"] = int(len(dat["dt"]))
    out["i_missing"] = int(len(s_win) - len(dat["dt"]))
    out["i_hashes"] = dat["hashes"]
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "power"
    if mode == "power":
        power()
    elif mode == "main":
        main(delta=DELTA)
    elif mode == "sens":
        sens()
    elif mode == "selftest":
        selftest()
