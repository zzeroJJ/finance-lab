#!/usr/bin/env python3
"""C301~C310 배치 (2026-12-26 저녁). 사전등록: projects/coin/prereg.md 각 절.

C302·C303·C304·C306·C307·C308·C309·C310: BTC 노출 책 vs B0.
C301·C305: 알트 무기한 XS.
"""
from __future__ import annotations
import json, sys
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


def zs(raw, zw=ZW, zmin=ZMIN):
    mu = raw.rolling(zw, min_periods=zmin).mean()
    sd = raw.rolling(zw, min_periods=zmin).std(ddof=0)
    return ((raw - mu) / sd.replace(0, np.nan)).replace([np.inf, -np.inf], np.nan)


def perf(x):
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


def cell(e_sig, label, cost=COST):
    ex = e_sig.shift(1)
    turn = ex.diff().abs()
    r = ex * D["r_btc"] + (1.0 - ex) * D["r_cash"] - cost * turn
    df = pd.DataFrame({"r": r, "b": D["r_btc"], "e": ex, "t": turn}).loc[(D.index >= START) & (D.index <= END)].dropna()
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


def asof(s):
    s = s.dropna().sort_index().rename("x"); s.index.name = "date"
    df = pd.merge_asof(pd.DataFrame({"date": D.index}), s.reset_index(), on="date", direction="backward", allow_exact_matches=True)
    return df.set_index("date")["x"]


def ext(name, datecol, valcol):
    df = pd.read_csv(EXT / name)
    df["date"] = pd.to_datetime(df[datecol])
    df[valcol] = pd.to_numeric(df[valcol], errors="coerce")
    return df.dropna(subset=[valcol]).drop_duplicates("date").sort_values("date").set_index("date")[valcol]


def w_plus(s, zw=ZW): return (0.5 + 0.5 * zs(s, zw).clip(-2, 2)).clip(0.0, 1.5)


def w_minus(s, zw=ZW): return (0.5 - 0.5 * zs(s, zw).clip(-2, 2)).clip(0.0, 1.5)


# ---------------- signals
def e302(n=20, zw=ZW):
    return w_minus(D["r_btc"].rolling(n).max(), zw)


def e303(n=20, zw=ZW):
    gap = np.log(D["open"] / D["close"].shift(1))
    return w_plus(gap.rolling(n).mean(), zw)


def e304(a=5, b=60, zw=ZW):
    s = np.log(D["volume"].rolling(a).mean() / D["volume"].rolling(b).mean())
    return w_plus(s, zw)


def e306(n=20, zw=ZW):
    v = ext("DGS10.csv", "observation_date", "DGS10")
    return w_plus(-asof(v).diff(n), zw)


def e307(n=60, zw=ZW):
    ndx = ext("nasdaq_comp_yahoo_1d.csv", "date", "close")
    tlt = ext("tlt_yahoo_1d.csv", "date", "close")
    r = (ndx / tlt).dropna()
    return w_plus(asof(np.log(r).diff(n)), zw)


def e308(n=20, zw=ZW):
    v = pd.read_csv(CACHE / "btc_dvol_daily.csv")
    v["date"] = pd.to_datetime(v["date"]); v["close"] = pd.to_numeric(v["close"], errors="coerce")
    s = v.dropna().drop_duplicates("date").sort_values("date").set_index("date")["close"]
    return w_plus(asof(-np.log(s).diff(n)), zw)


HALV = [pd.Timestamp(x) for x in ("2016-07-09", "2020-05-11", "2024-04-20")]


def e309(period=1460.0, lo=0.25):
    d = np.array([(t - max(h for h in HALV if h <= t)).days for t in D.index], dtype=float)
    return pd.Series(np.clip(1.0 - d / period, lo, 1.0), index=D.index)


def e310(n=7, zw=ZW):
    um = pd.read_csv(CACHE / "um" / "fr" / "BTCUSDT.csv", header=None, names=["ts", "h", "rate"])
    um["d"] = pd.to_datetime(um["ts"], unit="ms").dt.normalize()
    fd = um.groupby("d")["rate"].sum()
    s = -fd.rolling(n, min_periods=min(n, max(2, n // 2))).mean()
    return w_plus(asof(s), zw)


# ================= XS =================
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
        lo = srt.index[:k]; hi = srt.index[-k:]
        if not long_high:
            hi, lo = lo, hi
        w = pd.Series(0.0, index=list(hi) + list(lo))
        w.loc[hi] = 0.5 / k
        w.loc[lo] = -0.5 / k
        return w

    rr = E.run_book(C, F, fn, cost, rebal)
    first = min(rr["weights"].keys())
    net = rr["net"].loc[first:]
    st = E.stats(net); bt = xboot(net.to_numpy()); n = len(net)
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


def write_book(cid, slug, title, v, main, sens):
    d = EXP / slug; d.mkdir(exist_ok=True)
    (d / "result.json").write_text(json.dumps(dict(id=cid, prereg="cf489d2f", verdict=v, main=main, sens=sens), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [f"# {title}", "", f"**판정: {v}**", "",
             f"- f {main['f']:+.4f}, p {main['p']:.4f}, MDE {main['mde']:.4f}, 반쪽 {main['half'][0]:+.4f}/{main['half'][1]:+.4f}",
             f"- 책 CAGR {main['cagr']:.2f}% / MDD {main['mdd']:.2f}% / Calmar {main['calmar']:.4f} 대 B0 {main['b0_cagr']:.2f}% / {main['b0_mdd']:.2f}% / {main['b0_calmar']:.4f}",
             f"- 창 {main['start']}~{main['end']} ({main['n']}일, 창 끝 {main['end']}), 평균 노출 {main['avg_e']:.3f}",
             "- 민감도: " + ", ".join(f"{s['label']} {s['f']:+.4f}(p {s['p']:.4f})" for s in sens),
             "", f"- 사전등록: `projects/coin/prereg.md` §{cid}", "- 측정, 등급 없음. 새 자료 0."]
    (d / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_xs(cid, slug, title, v, main, sens):
    d = EXP / slug; d.mkdir(exist_ok=True)
    (d / "result.json").write_text(json.dumps(dict(id=cid, prereg="cf489d2f", verdict=v, main=main, sens=sens), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [f"# {title}", "", f"**판정: {v}**", "",
             f"- f {main['ann_pct']:+.4f}%p, p {main['p']:.4f}, CI90 {main['ci']}, 반쪽 {main['f_h1']:+.4f}/{main['f_h2']:+.4f}",
             f"- CAGR {main['cagr']:.2f}% / MDD {main['mdd']:.2f}%, 창 {main['start']}~{main['end']} ({main['n']}일, 창 끝 {main['end']})",
             "- 민감도: " + ", ".join(f"{k} {v2:+.4f}" for k, v2 in sens.items()),
             "", f"- 사전등록: `projects/coin/prereg.md` §{cid}", "- 측정, 등급 없음. 새 자료 0."]
    (d / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    summary = {}
    pack = xs_setup()
    E, xboot, C, Q, F, elig, rebal = pack
    lc = np.log(C); lr = lc.diff()

    # C301 vol-adjusted momentum XS
    print("== C301", flush=True)
    def vam(n):
        return (lc.diff(n) / (lr.rolling(n, min_periods=max(10, n // 2)).std(ddof=0) * np.sqrt(n))).shift(1)
    S = vam(30)
    m = xs_run(pack, S, 10.0, True); v = verdict_x(m)
    sens = {"창60": xs_run(pack, vam(60), 10.0, True)["ann_pct"], "창15": xs_run(pack, vam(15), 10.0, True)["ann_pct"], "비용0": xs_run(pack, S, 0.0, True)["ann_pct"]}
    write_xs("C301", "C301_voladj_mom_xs", "C301 알트 무기한 변동성 조정 모멘텀 상위 롱·하위 숏", v, m, sens); summary["C301"] = dict(verdict=v, main=m)

    # C302 BTC MAX
    print("== C302", flush=True)
    mainc = cell(e302(), "주 칸")
    sens = [cell(e302(30), "창 30일"), cell(e302(zw=504), "z 창 504"), cell(e302(), "비용 10bp", 1e-3)]
    v = verdict_of(mainc); write_book("C302", "C302_btc_max20", "C302 BTC 20일 최대 일간 수익(복권) z 노출 축소 책 vs B0", v, mainc, sens); summary["C302"] = dict(verdict=v, main=mainc)

    # C303 overnight drift
    print("== C303", flush=True)
    mainc = cell(e303(), "주 칸")
    sens = [cell(e303(60), "창 60일"), cell(e303(zw=504), "z 창 504"), cell(e303(), "비용 10bp", 1e-3)]
    v = verdict_of(mainc); write_book("C303", "C303_overnight_drift", "C303 BTC 야간 드리프트 z 노출 책 vs B0", v, mainc, sens); summary["C303"] = dict(verdict=v, main=mainc)

    # C304 volume trend
    print("== C304", flush=True)
    mainc = cell(e304(), "주 칸")
    sens = [cell(e304(20, 120), "추세 20/120일"), cell(e304(zw=504), "z 창 504"), cell(e304(), "비용 10bp", 1e-3)]
    v = verdict_of(mainc); write_book("C304", "C304_btc_vol_trend", "C304 BTC 거래대금 추세 z 노출 책 vs B0", v, mainc, sens); summary["C304"] = dict(verdict=v, main=mainc)

    # C305 vol expansion XS
    print("== C305", flush=True)
    def vex(a, b):
        return (lr.rolling(a, min_periods=max(5, a // 2)).std(ddof=0) / lr.rolling(b, min_periods=max(10, b // 2)).std(ddof=0)).shift(1)
    S = vex(10, 30)
    m = xs_run(pack, S, 10.0, False); v = verdict_x(m)
    sens = {"5/30": xs_run(pack, vex(5, 30), 10.0, False)["ann_pct"], "20/60": xs_run(pack, vex(20, 60), 10.0, False)["ann_pct"], "비용0": xs_run(pack, S, 0.0, False)["ann_pct"]}
    write_xs("C305", "C305_vol_expand_xs", "C305 알트 무기한 변동성 확장 상위 숏·하위 롱", v, m, sens); summary["C305"] = dict(verdict=v, main=m)

    # C306 DGS10
    print("== C306", flush=True)
    mainc = cell(e306(), "주 칸")
    sens = [cell(e306(60), "변화 60일"), cell(e306(zw=504), "z 창 504"), cell(e306(), "비용 10bp", 1e-3)]
    v = verdict_of(mainc); write_book("C306", "C306_dgs10_chg", "C306 BTC 10년 금리 변화 z 노출 책 vs B0", v, mainc, sens); summary["C306"] = dict(verdict=v, main=mainc)

    # C307 NDX/TLT
    print("== C307", flush=True)
    mainc = cell(e307(), "주 칸")
    sens = [cell(e307(20), "변화 20일"), cell(e307(zw=504), "z 창 504"), cell(e307(), "비용 10bp", 1e-3)]
    v = verdict_of(mainc); write_book("C307", "C307_ndx_tlt", "C307 BTC 나스닥/TLT 상대 모멘텀 z 노출 책 vs B0", v, mainc, sens); summary["C307"] = dict(verdict=v, main=mainc)

    # C308 DVOL change
    print("== C308", flush=True)
    mainc = cell(e308(), "주 칸")
    sens = [cell(e308(60), "변화 60일"), cell(e308(zw=504), "z 창 504"), cell(e308(), "비용 10bp", 1e-3)]
    v = verdict_of(mainc); write_book("C308", "C308_dvol_chg", "C308 BTC 내재변동성 20일 변화 z 노출 책 vs B0", v, mainc, sens); summary["C308"] = dict(verdict=v, main=mainc)

    # C309 halving cycle
    print("== C309", flush=True)
    mainc = cell(e309(), "주 칸")
    sens = [cell(e309(lo=0.0), "하한 0"), cell(e309(period=1095.0), "주기 1095일"), cell(e309(lo=0.5), "하한 0.5")]
    v = verdict_of(mainc); write_book("C309", "C309_halving_cycle", "C309 BTC 반감기 경과일 선형 노출 책 vs B0", v, mainc, sens); summary["C309"] = dict(verdict=v, main=mainc)

    # C310 funding level
    print("== C310", flush=True)
    mainc = cell(e310(), "주 칸")
    sens = [cell(e310(1), "평균 1일"), cell(e310(30), "평균 30일"), cell(e310(), "비용 10bp", 1e-3)]
    v = verdict_of(mainc); write_book("C310", "C310_funding_level", "C310 BTC 무기한 펀딩레이트 수준 z 노출 책 vs B0", v, mainc, sens); summary["C310"] = dict(verdict=v, main=mainc)

    (HERE / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("done", sum(1 for v in summary.values() if v["verdict"] == "통과"), "통과", flush=True)


if __name__ == "__main__":
    main()
