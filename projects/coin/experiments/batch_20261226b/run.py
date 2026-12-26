#!/usr/bin/env python3
"""C291~C300 배치 (2026-12-26). 사전등록: projects/coin/prereg.md 각 절.

C291·C295·C298·C299·C300: BTC 노출/배분 책 vs B0. C292: BTC·ETH 듀얼 모멘텀.
C293·C294·C296·C297: 알트 무기한 XS.
"""
from __future__ import annotations
import json, math, sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
CACHE = Path("/home/rakazo/coin-frontier-data/cache/raw")
EXT = Path("/home/rakazo/shared/finance-lab-data/raw")
SEED = 20261214
BLOCK = 20
NBOOT = 2000
ANN = 365.25
START = pd.Timestamp("2018-08-17")
END = pd.Timestamp("2026-12-22")
DTHR, PTHR, MDECAP = 0.10, 0.05, 1.00
COST = 5e-4
ZW, ZMIN = 252, 126

px = pd.read_csv(CACHE / "spot_btcusdt_binance_1d.csv", parse_dates=["date"]).sort_values("date").reset_index(drop=True)
for c in ("open", "high", "low", "close", "volume"):
    px[c] = pd.to_numeric(px[c], errors="coerce")
cash = pd.read_csv(CACHE / "cash_DTB3.csv", parse_dates=["observation_date"]).rename(columns={"observation_date": "date"})
cash = cash.dropna().drop_duplicates("date").sort_values("date")
D = pd.merge_asof(px, cash, on="date", direction="backward", allow_exact_matches=False).dropna(subset=["DTB3"]).set_index("date")
D["r_btc"] = D["close"].pct_change()
D["r_cash"] = pd.to_numeric(D["DTB3"], errors="coerce") / 100.0 / 365.0

eth = pd.read_csv(CACHE / "spot_ethusdt_binance_1d.csv", parse_dates=["date"]).sort_values("date").set_index("date")
eth["close"] = pd.to_numeric(eth["close"], errors="coerce")
ETH = eth["close"].reindex(D.index)
D["r_eth"] = ETH.pct_change()
RETS = pd.DataFrame({"btc": D["r_btc"], "eth": D["r_eth"]})


def zs(raw: pd.Series, zw: int = ZW, zmin: int = ZMIN) -> pd.Series:
    mu = raw.rolling(zw, min_periods=zmin).mean()
    sd = raw.rolling(zw, min_periods=zmin).std(ddof=0)
    return ((raw - mu) / sd.replace(0, np.nan)).replace([np.inf, -np.inf], np.nan)


def zexp(raw, zw=ZW):
    return (0.5 + 0.5 * zs(raw, zw).clip(-2, 2)).clip(0.0, 1.5)


def perf(x: np.ndarray):
    eq = np.cumprod(1.0 + x)
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min())
    cagr = float(eq[-1] ** (1.0 / (len(x) / ANN)) - 1.0) if eq[-1] > 0 else -1.0
    return cagr, mdd, (cagr / abs(mdd) if mdd < 0 else np.nan)


def cal_of(x): return perf(x)[2]


def boot(a, b):
    rng = np.random.default_rng(SEED)
    n = len(a); nb = int(np.ceil(n / BLOCK))
    d = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n, nb)
        ix = np.concatenate([(s + np.arange(BLOCK)) % n for s in st])[:n]
        d[i] = cal_of(a[ix]) - cal_of(b[ix])
    return float((d <= 0).mean()), float(d.std(ddof=1))


def cell_weights(W: pd.DataFrame, label: str, cost: float = COST, turn: pd.Series | None = None):
    """W: 미리 shift(1) 한 자산 비중(현금 = 1 − 합)."""
    if turn is None:
        turn = W.diff().abs().sum(axis=1).fillna(0.0)
    turn = turn.reindex(W.index).fillna(0.0)
    r = (W * RETS[W.columns]).sum(axis=1) + (1.0 - W.sum(axis=1)) * D["r_cash"] - cost * turn
    df = pd.DataFrame({"r": r, "b": D["r_btc"], "e": W.sum(axis=1), "t": turn}).loc[(D.index >= START) & (D.index <= END)].dropna()
    ra, ba = df["r"].to_numpy(float), df["b"].to_numpy(float)
    ca, ma, ka = perf(ra); cb, mb, kb = perf(ba)
    f = ka - kb
    p, sd = boot(ra, ba)
    h = len(ra) // 2
    h1 = cal_of(ra[:h]) - cal_of(ba[:h]); h2 = cal_of(ra[h:]) - cal_of(ba[h:])
    out = dict(label=label, cagr=round(ca * 100, 4), mdd=round(ma * 100, 4), calmar=round(ka, 4),
               b0_cagr=round(cb * 100, 4), b0_mdd=round(mb * 100, 4), b0_calmar=round(kb, 4),
               f=round(float(f), 4), p=round(p, 4), mde=round(2.8 * sd, 4),
               half=[round(h1, 4), round(h2, 4)], n=int(len(ra)),
               start=str(df.index[0].date()), end=str(df.index[-1].date()),
               avg_e=round(float(df["e"].mean()), 4), avg_turn=round(float(df["t"].mean()), 4))
    print(f"{label:16s} {ca*100:7.2f}% {ma*100:8.2f}% Cal {ka:.4f} (B0 {cb*100:6.2f}% {mb*100:7.2f}% {kb:.4f}) "
          f"f {f:+.4f} p {p:.4f} MDE {2.8*sd:.4f} half {h1:+.3f}/{h2:+.3f} e {out['avg_e']:.3f} n {len(ra)}", flush=True)
    return out


def verdict_of(m):
    if m["f"] >= DTHR and m["p"] < PTHR and m["half"][0] > 0 and m["half"][1] > 0 and m["mde"] <= MDECAP:
        return "통과"
    if m["f"] <= 0 or (m["half"][0] <= 0 and m["half"][1] <= 0):
        return "미달"
    return "판별 불가"


def asof(s: pd.Series) -> pd.Series:
    s = s.dropna().sort_index().rename("x")
    s.index.name = "date"
    df = pd.merge_asof(pd.DataFrame({"date": D.index}), s.reset_index(), on="date", direction="backward", allow_exact_matches=True)
    return df.set_index("date")["x"]


def ext(name, datecol, valcol, path=EXT):
    df = pd.read_csv(path / name)
    df["date"] = pd.to_datetime(df[datecol])
    df[valcol] = pd.to_numeric(df[valcol], errors="coerce")
    return df.dropna(subset=[valcol]).drop_duplicates("date").sort_values("date").set_index("date")[valcol]


def single(e):
    return pd.DataFrame({"btc": e.shift(1)})


# ---------------- C291 Bollinger mean reversion
def e291(n=20, zw=ZW):
    sma = D["close"].rolling(n).mean()
    sd = D["close"].rolling(n).std(ddof=0)
    b = (D["close"] - sma) / (2 * sd)
    z = zs(b, zw)
    return (0.5 - 0.5 * z.clip(-2, 2)).clip(0.0, 1.5)


# ---------------- C292 BTC-ETH dual momentum
def w292(n=60, zw=ZW):
    rb = np.log(D["close"] / D["close"].shift(n))
    re = np.log(ETH / ETH.shift(n))
    m = np.maximum(rb, re)
    T = (0.5 + 0.5 * zs(m, zw).clip(-2, 2)).clip(0.0, 1.0)
    sh = (0.5 + 0.5 * zs(re - rb, zw).clip(-2, 2)).clip(0.0, 1.0)
    return pd.DataFrame({"btc": T * (1 - sh), "eth": T * sh}).shift(1)


# ---------------- C295 coinm - usdt funding spread
def s295(win=7):
    cm = pd.read_csv(CACHE / "binance_coinm" / "btcusd_perp_funding.csv")
    cm["d"] = pd.to_datetime(cm["funding_time"], unit="ms").dt.normalize()
    cmd = cm.groupby("d")["rate"].sum()
    um = pd.read_csv(CACHE / "um" / "fr" / "BTCUSDT.csv", header=None, names=["ts", "h", "rate"])
    um["d"] = pd.to_datetime(um["ts"], unit="ms").dt.normalize()
    umd = um.groupby("d")["rate"].sum()
    j = pd.concat([cmd.rename("cm"), umd.rename("um")], axis=1).dropna()
    s = -(j["cm"] - j["um"]).rolling(win, min_periods=min(win, max(2, win // 2))).mean()
    return asof(s)


# ---------------- C298 USDKRW
def s298(n=20):
    v = ext("fx_usdkrw_fred.csv", "date", "krw_per_usd", CACHE)
    return asof(-np.log(v).diff(n))


# ---------------- C299 silver/gold
def s299(n=60):
    si = ext("si_f_yahoo_1d.csv", "date", "close")
    au = ext("gold_gcf_yahoo_1d.csv", "date", "close")
    r = (si / au).dropna()
    return asof(np.log(r).diff(n))


# ---------------- C300 BTC-ETH 50:50 rebalance
def w300(wb=0.5, freq="M"):
    idx = D.index
    cols = ["btc", "eth"]
    W = pd.DataFrame(0.0, index=idx, columns=cols)
    TURN = pd.Series(0.0, index=idx)
    rb = D["r_btc"].fillna(0.0).to_numpy(); re = D["r_eth"].fillna(0.0).to_numpy()
    per = idx.to_period("M" if freq == "M" else "Q")
    cur = np.array([wb, 1 - wb])
    for i in range(len(idx)):
        if i > 0 and per[i] != per[i - 1]:
            tgt = np.array([wb, 1 - wb])
            TURN.iloc[i] = float(np.abs(tgt - cur).sum())
            cur = tgt
        W.iloc[i] = cur
        cur = cur * (1 + np.array([rb[i], re[i]]))
        cur = cur / cur.sum()
    return W, TURN


# ================= XS runner =================
def xs_setup():
    sys.path.insert(0, str(EXP / "C147_carry_xs"))
    sys.path.insert(0, str(EXP / "C202_taker_xs"))
    import engine as E
    from run import boot as xboot
    C, Q, F = E.panels()
    elig = E.eligible(C, Q)
    rebal = E.weekly_dates(C.index)
    return E, xboot, C, Q, F, elig, rebal


def xs_run(pack, S, cost=10.0, long_high=True):
    E, xboot, C, Q, F, elig, rebal = pack

    def fn(t):
        if t not in S.index:
            return pd.Series(dtype=float)
        s = S.loc[t].where(elig.loc[t]).dropna()
        if len(s) < 40:
            return pd.Series(dtype=float)
        k = max(len(s) // 5, 1)
        srt = s.sort_values(kind="mergesort")
        lo = srt.index[:k]; hi = srt.index[-k:]   # 동점 겹침 방지(안정 정렬)
        if not long_high:
            hi, lo = lo, hi
        w = pd.Series(0.0, index=list(hi) + list(lo))
        w.loc[hi] = 0.5 / k
        w.loc[lo] = -0.5 / k
        return w

    rr = E.run_book(C, F, fn, cost, rebal)
    first = min(rr["weights"].keys())
    net = rr["net"].loc[first:]
    st = E.stats(net)
    bt = xboot(net.to_numpy())
    n = len(net)
    out = dict(ann_pct=round(float(st["ann_pct"]), 4), cagr=round(float(st["cagr"]) * 100, 4),
               mdd=round(float(st["mdd"]) * 100, 4), n=int(n),
               start=str(net.index[0].date()), end=str(net.index[-1].date()),
               p=round(float(bt["p"]), 4), ci=[round(float(x), 4) for x in bt["ci"]],
               f_h1=round(float(net.iloc[: n // 2].mean() * 365.25 * 100), 4),
               f_h2=round(float(net.iloc[n // 2:].mean() * 365.25 * 100), 4))
    print(f"  XS cost{cost:.0f} ann {out['ann_pct']:+.3f}% p {out['p']:.4f} CI {out['ci']} half {out['f_h1']:+.2f}/{out['f_h2']:+.2f} n {n}", flush=True)
    return out


def verdict_x(r):
    if r["ann_pct"] >= 3.0 and r["p"] < 0.05 and r["ci"][0] > 0 and r["f_h1"] > 0 and r["f_h2"] > 0:
        return "통과"
    if r["ann_pct"] <= 1.0 or (r["f_h1"] <= 0 and r["f_h2"] <= 0):
        return "미달"
    return "판별 불가"


def write_book(cid, slug, title, v, main, sens, extra_lines=None):
    d = EXP / slug; d.mkdir(exist_ok=True)
    out = dict(id=cid, prereg="07ec89ba", verdict=v, main=main, sens=sens)
    (d / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [f"# {title}", "", f"**판정: {v}**", "",
             f"- f {main['f']:+.4f}, p {main['p']:.4f}, MDE {main['mde']:.4f}, 반쪽 {main['half'][0]:+.4f}/{main['half'][1]:+.4f}",
             f"- 책 CAGR {main['cagr']:.2f}% / MDD {main['mdd']:.2f}% / Calmar {main['calmar']:.4f} 대 B0 {main['b0_cagr']:.2f}% / {main['b0_mdd']:.2f}% / {main['b0_calmar']:.4f}",
             f"- 창 {main['start']}~{main['end']} ({main['n']}일, 창 끝 {main['end']}), 평균 노출 {main['avg_e']:.3f}",
             "- 민감도: " + ", ".join(f"{s['label']} {s['f']:+.4f}(p {s['p']:.4f})" for s in sens),
             "", f"- 사전등록: `projects/coin/prereg.md` §{cid}", "- 측정, 등급 없음. 새 자료 0."]
    if extra_lines:
        lines += [""] + extra_lines
    (d / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_xs(cid, slug, title, v, main, sens, extra_lines=None):
    d = EXP / slug; d.mkdir(exist_ok=True)
    out = dict(id=cid, prereg="07ec89ba", verdict=v, main=main, sens=sens)
    (d / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [f"# {title}", "", f"**판정: {v}**", "",
             f"- f {main['ann_pct']:+.4f}%p, p {main['p']:.4f}, CI90 {main['ci']}, 반쪽 {main['f_h1']:+.4f}/{main['f_h2']:+.4f}",
             f"- CAGR {main['cagr']:.2f}% / MDD {main['mdd']:.2f}%, 창 {main['start']}~{main['end']} ({main['n']}일, 창 끝 {main['end']})",
             "- 민감도: " + ", ".join(f"{k} {v2:+.4f}" for k, v2 in sens.items()),
             "", f"- 사전등록: `projects/coin/prereg.md` §{cid}", "- 측정, 등급 없음. 새 자료 0."]
    if extra_lines:
        lines += [""] + extra_lines
    (d / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    summary = {}

    # ---- C291
    print("== C291", flush=True)
    mainc = cell_weights(single(e291()), "주 칸")
    sens = [cell_weights(single(e291(zw=504)), "z 창 504"), cell_weights(single(e291(n=30)), "밴드 30일"), cell_weights(single(e291()), "비용 10bp", 1e-3)]
    v = verdict_of(mainc); write_book("C291", "C291_bollinger_mr", "C291 BTC 볼린저 밴드 평균회귀 노출 책 vs B0", v, mainc, sens)
    summary["C291"] = dict(verdict=v, main=mainc)

    # ---- C292
    print("== C292", flush=True)
    mainc = cell_weights(w292(), "주 칸")
    sens = [cell_weights(w292(n=30), "모멘텀 30일"), cell_weights(w292(zw=504), "z 창 504"), cell_weights(w292(), "비용 10bp", 1e-3)]
    v = verdict_of(mainc); write_book("C292", "C292_btc_eth_dual", "C292 BTC·ETH 듀얼 모멘텀 위험 배분 책 vs B0", v, mainc, sens)
    summary["C292"] = dict(verdict=v, main=mainc)

    # ---- XS pack
    pack = xs_setup()
    E, xboot, C, Q, F, elig, rebal = pack

    # ---- C293 funding persistence
    print("== C293", flush=True)
    S = (F > 0).where(F.notna()).rolling(30, min_periods=15).mean().shift(1)
    m = xs_run(pack, S, 10.0, long_high=False); v = verdict_x(m)
    sens = {"창10": xs_run(pack, (F > 0).where(F.notna()).rolling(10, min_periods=5).mean().shift(1), 10.0, False)["ann_pct"],
            "창60": xs_run(pack, (F > 0).where(F.notna()).rolling(60, min_periods=30).mean().shift(1), 10.0, False)["ann_pct"],
            "비용0": xs_run(pack, S, 0.0, False)["ann_pct"]}
    write_xs("C293", "C293_funding_persist_xs", "C293 알트 무기한 펀딩 지속성 상위 숏·하위 롱", v, m, sens); summary["C293"] = dict(verdict=v, main=m)

    # ---- C294 momentum acceleration
    print("== C294", flush=True)
    lc = np.log(C)
    S = (lc.diff(5) - lc.diff(30) / 6).shift(1)
    m = xs_run(pack, S, 10.0, True); v = verdict_x(m)
    sens = {"가속10일": xs_run(pack, (lc.diff(10) - lc.diff(30) / 3).shift(1), 10.0, True)["ann_pct"],
            "기준60일": xs_run(pack, (lc.diff(5) - lc.diff(60) / 12).shift(1), 10.0, True)["ann_pct"],
            "비용0": xs_run(pack, S, 0.0, True)["ann_pct"]}
    write_xs("C294", "C294_mom_accel_xs", "C294 알트 무기한 모멘텀 가속 상위 롱·하위 숏", v, m, sens); summary["C294"] = dict(verdict=v, main=m)

    # ---- C295 coinm funding spread
    print("== C295", flush=True)
    mainc = cell_weights(single(zexp(s295(7))), "주 칸")
    sens = [cell_weights(single(zexp(s295(1))), "평균 1일"), cell_weights(single(zexp(s295(30))), "평균 30일"), cell_weights(single(zexp(s295(7))), "비용 10bp", 1e-3)]
    v = verdict_of(mainc); write_book("C295", "C295_coinm_funding_spread", "C295 BTC 코인마진−USDT마진 펀딩 스프레드 z 노출 책 vs B0", v, mainc, sens)
    summary["C295"] = dict(verdict=v, main=mainc)

    # ---- C296 residual momentum
    print("== C296", flush=True)
    lr = np.log(C).diff()
    xb = lr["BTCUSDT"]
    n_b = 60

    def resid_s(beta_win=60, sum_win=30):
        mn = max(20, beta_win // 2)
        cov = lr.mul(xb, axis=0).rolling(beta_win, min_periods=mn).mean() - lr.rolling(beta_win, min_periods=mn).mean().mul(xb.rolling(beta_win, min_periods=mn).mean(), axis=0)
        var = xb.rolling(beta_win, min_periods=mn).var(ddof=0)
        beta = cov.div(var, axis=0)
        res = lr.sub(beta.mul(xb, axis=0))
        return res.rolling(sum_win, min_periods=max(10, sum_win // 2)).sum().shift(1)

    S = resid_s(60, 30)
    m = xs_run(pack, S, 10.0, True); v = verdict_x(m)
    sens = {"잔차창60": xs_run(pack, resid_s(60, 60), 10.0, True)["ann_pct"],
            "베타창120": xs_run(pack, resid_s(120, 30), 10.0, True)["ann_pct"],
            "비용0": xs_run(pack, S, 0.0, True)["ann_pct"]}
    write_xs("C296", "C296_resid_mom_xs", "C296 알트 무기한 베타 잔차 30일 모멘텀 상위 롱·하위 숏", v, m, sens); summary["C296"] = dict(verdict=v, main=m)

    # ---- C297 90d momentum
    print("== C297", flush=True)
    S = lc.diff(90).shift(1)
    m = xs_run(pack, S, 10.0, True); v = verdict_x(m)
    sens = {"창180": xs_run(pack, lc.diff(180).shift(1), 10.0, True)["ann_pct"],
            "창60": xs_run(pack, lc.diff(60).shift(1), 10.0, True)["ann_pct"],
            "비용0": xs_run(pack, S, 0.0, True)["ann_pct"]}
    write_xs("C297", "C297_mom90_xs", "C297 알트 무기한 90일 모멘텀 상위 롱·하위 숏", v, m, sens); summary["C297"] = dict(verdict=v, main=m)

    # ---- C298 USDKRW
    print("== C298", flush=True)
    mainc = cell_weights(single(zexp(s298(20))), "주 칸")
    sens = [cell_weights(single(zexp(s298(60))), "변화 60일"), cell_weights(single(zexp(s298(20), 504)), "z 창 504"), cell_weights(single(zexp(s298(20))), "비용 10bp", 1e-3)]
    v = verdict_of(mainc); write_book("C298", "C298_usdkrw_chg", "C298 BTC 원/달러 환율 변화 z 노출 책 vs B0", v, mainc, sens)
    summary["C298"] = dict(verdict=v, main=mainc)

    # ---- C299 silver/gold
    print("== C299", flush=True)
    mainc = cell_weights(single(zexp(s299(60))), "주 칸")
    sens = [cell_weights(single(zexp(s299(20))), "변화 20일"), cell_weights(single(zexp(s299(60), 504)), "z 창 504"), cell_weights(single(zexp(s299(60))), "비용 10bp", 1e-3)]
    v = verdict_of(mainc); write_book("C299", "C299_silver_gold", "C299 BTC 실버/금 비율 모멘텀 z 노출 책 vs B0", v, mainc, sens)
    summary["C299"] = dict(verdict=v, main=mainc)

    # ---- C300 50:50 BTC ETH monthly rebalance
    print("== C300", flush=True)
    W, T = w300(0.5, "M")
    mainc = cell_weights(W, "주 칸", turn=T)
    sens = []
    for lab, wb, fr, c in [("분기 리밸런스", 0.5, "Q", COST), ("BTC 70:30", 0.7, "M", COST), ("비용 10bp", 0.5, "M", 1e-3)]:
        W2, T2 = w300(wb, fr)
        sens.append(cell_weights(W2, lab, c, turn=T2))
    v = verdict_of(mainc); write_book("C300", "C300_btc_eth_5050", "C300 BTC·ETH 50:50 등가중 월간 리밸런스 책 vs B0", v, mainc, sens)
    summary["C300"] = dict(verdict=v, main=mainc)

    (HERE / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("done", sum(1 for v in summary.values() if v["verdict"] == "통과"), "통과", flush=True)


if __name__ == "__main__":
    main()
