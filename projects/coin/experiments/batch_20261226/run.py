#!/usr/bin/env python3
"""C281~C290 새 입력 배치 (2026-12-26). 사전등록: projects/coin/prereg.md 각 절.

C281~C289: BTC 노출 책 vs B0 (Calmar 차). C290: 알트 무기한 BTC 대비 상대 모멘텀 롱숏.
각 실험 폴더에 result.json · results.md. 판정은 사전등록 문턱 그대로.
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

# ------------------------------------------------------------------ BTC base
px = pd.read_csv(CACHE / "spot_btcusdt_binance_1d.csv", parse_dates=["date"]).sort_values("date").reset_index(drop=True)
for c in ("open", "high", "low", "close", "volume"):
    px[c] = pd.to_numeric(px[c], errors="coerce")
cash = pd.read_csv(CACHE / "cash_DTB3.csv", parse_dates=["observation_date"])
cash = cash.rename(columns={"observation_date": "date"}).dropna().drop_duplicates("date").sort_values("date")
D = pd.merge_asof(px, cash, on="date", direction="backward", allow_exact_matches=False)
D = D.dropna(subset=["DTB3"]).set_index("date")
D["r_btc"] = D["close"].pct_change()
D["r_cash"] = pd.to_numeric(D["DTB3"], errors="coerce") / 100.0 / 365.0


# ------------------------------------------------------------------ utils
def ext(name: str, datecol: str, valcol: str) -> pd.Series:
    df = pd.read_csv(EXT / name)
    df = df[[datecol, valcol]].dropna()
    df["date"] = pd.to_datetime(df[datecol])
    df[valcol] = pd.to_numeric(df[valcol], errors="coerce")
    s = df.dropna().drop_duplicates("date").sort_values("date").set_index("date")[valcol]
    return s


def asof(s: pd.Series) -> pd.Series:
    s = s.dropna().sort_index()
    df = pd.merge_asof(pd.DataFrame({"date": D.index}), s.rename("x").reset_index().rename(columns={"index": "date"}),
                       on="date", direction="backward", allow_exact_matches=True)
    return df.set_index("date")["x"]


def z_exp(raw: pd.Series, zw: int = ZW, zmin: int = ZMIN) -> pd.Series:
    mu = raw.rolling(zw, min_periods=zmin).mean()
    sd = raw.rolling(zw, min_periods=zmin).std(ddof=0)
    z = ((raw - mu) / sd.replace(0, np.nan)).replace([np.inf, -np.inf], np.nan)
    return (0.5 + 0.5 * z.clip(-2, 2)).clip(0.0, 1.5)


def perf(x: np.ndarray):
    eq = np.cumprod(1.0 + x)
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min())
    cagr = float(eq[-1] ** (1.0 / (len(x) / ANN)) - 1.0) if eq[-1] > 0 else -1.0
    cal = (cagr / abs(mdd)) if mdd < 0 else np.nan
    return cagr, mdd, cal


def cal_of(x: np.ndarray) -> float:
    return perf(x)[2]


def boot(a: np.ndarray, b: np.ndarray):
    rng = np.random.default_rng(SEED)
    n = len(a)
    nb = int(np.ceil(n / BLOCK))
    d = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n, nb)
        ix = np.concatenate([(s + np.arange(BLOCK)) % n for s in st])[:n]
        d[i] = cal_of(a[ix]) - cal_of(b[ix])
    return float((d <= 0).mean()), float(d.std(ddof=1))


def cell(e_sig: pd.Series, label: str, cost: float = COST):
    ex = e_sig.shift(1)
    turn = ex.diff().abs()
    r = ex * D["r_btc"] + (1.0 - ex) * D["r_cash"] - cost * turn
    df = pd.DataFrame({"r": r, "b": D["r_btc"], "e": ex})
    df = df.loc[(df.index >= START) & (df.index <= END)].dropna()
    ra, ba = df["r"].to_numpy(float), df["b"].to_numpy(float)
    ca, ma, ka = perf(ra)
    cb, mb, kb = perf(ba)
    f = ka - kb
    p, sd = boot(ra, ba)
    half = len(ra) // 2
    h1 = cal_of(ra[:half]) - cal_of(ba[:half])
    h2 = cal_of(ra[half:]) - cal_of(ba[half:])
    out = dict(label=label, cagr=round(ca * 100, 4), mdd=round(ma * 100, 4), calmar=round(ka, 4),
               b0_cagr=round(cb * 100, 4), b0_mdd=round(mb * 100, 4), b0_calmar=round(kb, 4),
               f=round(float(f), 4), p=round(p, 4), mde=round(2.8 * sd, 4),
               half=[round(h1, 4), round(h2, 4)], n=int(len(ra)),
               start=str(df.index[0].date()), end=str(df.index[-1].date()),
               avg_e=round(float(ex.loc[df.index].mean()), 4))
    print(f"{label:14s} {ca*100:7.2f}% {ma*100:8.2f}% Cal {ka:.4f} (B0 {cb*100:6.2f}% {mb*100:7.2f}% {kb:.4f}) "
          f"f {f:+.4f} p {p:.4f} MDE {2.8*sd:.4f} half {h1:+.3f}/{h2:+.3f} e {out['avg_e']:.3f} n {len(ra)}", flush=True)
    return out


def verdict_of(m):
    if m["f"] >= DTHR and m["p"] < PTHR and m["half"][0] > 0 and m["half"][1] > 0 and m["mde"] <= MDECAP:
        return "통과"
    if m["f"] <= 0 or (m["half"][0] <= 0 and m["half"][1] <= 0):
        return "미달"
    return "판별 불가"


# ------------------------------------------------------------------ signals
def s_t10yie(lb=60):
    v = ext("t10yie_fred_1d.csv", "date", "value")
    return asof(v.diff(lb))


def s_cuau(lb=60):
    cu = ext("copper_hg_yahoo_1d.csv", "date", "close")
    au = ext("gold_gcf_yahoo_1d.csv", "date", "close")
    r = (cu / au).dropna()
    return asof(np.log(r).diff(lb))


def s_walcl(lb=13):
    v = ext("walcl_fred_w_20261221.csv", "date", "WALCL")
    return asof(np.log(v).diff(lb))


def s_stlfsi(lb=20):
    v = ext("fred_stlfsi4_20261226.csv", "observation_date", "value")
    return -asof(v).diff(lb)


def s_puell(avg=365, mp=300):
    issue = pd.Series(1800.0, index=D.index)  # 12.5 BTC/block x 144
    issue[D.index >= "2020-05-11"] = 900.0    # 6.25 x 144
    issue[D.index >= "2024-04-20"] = 450.0    # 3.125 x 144
    rev = issue * D["close"]
    puell = rev / rev.rolling(avg, min_periods=mp).mean()
    return -np.log(puell)


def s_rut_spx(lb=60):
    r = ext("russell2000_yahoo_1d.csv", "date", "close")
    sp = ext("sp500_yahoo_1d.csv", "date", "close")
    ratio = (r / sp).dropna()
    return asof(np.log(ratio).diff(lb))


def s_icsa(lb=13, avg=True):
    v = ext("icsa_fred.csv", "observation_date", "ICSA")
    if avg:
        v = v.rolling(4).mean()
        s = np.log(v).diff(lb)
    else:
        s = v.diff(lb)
    return asof(s)


def s_umcsent(lb=3):
    v = ext("umcsent_fred_m_20261220.csv", "observation_date", "UMCSENT")
    return asof(v.diff(lb))


def s_spgsci(lb=60):
    v = ext("spgsci_yahoo_1d.csv", "date", "close")
    return asof(np.log(v).diff(lb))


EXPS = {
    "C281": dict(slug="C281_t10yie_chg", title="C281 BTC 10년 기대인플레이션 변화 z 노출 책 vs B0",
                 fn=s_t10yie, sens=[("변화 20일", dict(lb=20), COST), ("z 창 504", dict(zw=504), COST), ("비용 10bp", {}, 1e-3)],
                 zw=ZW),
    "C282": dict(slug="C282_copper_gold", title="C282 BTC 구리/금 비율 모멘텀 z 노출 책 vs B0",
                 fn=s_cuau, sens=[("변화 20일", dict(lb=20), COST), ("z 창 504", dict(zw=504), COST), ("비용 10bp", {}, 1e-3)],
                 zw=ZW),
    "C283": dict(slug="C283_walcl_chg", title="C283 BTC 연준 대차대조표 변화 z 노출 책 vs B0",
                 fn=s_walcl, sens=[("변화 26주", dict(lb=26), COST), ("z 창 504", dict(zw=504), COST), ("비용 10bp", {}, 1e-3)],
                 zw=ZW),
    "C284": dict(slug="C284_stlfsi4_chg", title="C284 BTC 금융스트레스 완화 z 노출 책 vs B0",
                 fn=s_stlfsi, sens=[("변화 60일", dict(lb=60), COST), ("z 창 504", dict(zw=504), COST), ("비용 10bp", {}, 1e-3)],
                 zw=ZW),
    "C285": dict(slug="C285_puell", title="C285 BTC 푸엘 배수 z 노출 책 vs B0",
                 fn=s_puell, sens=[("평균 180일", dict(avg=180, mp=150), COST), ("z 창 504", dict(zw=504), COST), ("비용 10bp", {}, 1e-3)],
                 zw=ZW),
    "C286": dict(slug="C286_rut_spx", title="C286 BTC 러셀2000/SP500 상대 모멘텀 z 노출 책 vs B0",
                 fn=s_rut_spx, sens=[("변화 20일", dict(lb=20), COST), ("z 창 504", dict(zw=504), COST), ("비용 10bp", {}, 1e-3)],
                 zw=ZW),
    "C287": dict(slug="C287_icsa_chg", title="C287 BTC 신규 실업수당 청구 증가 z 노출 책 vs B0",
                 fn=s_icsa, sens=[("주간 원값", dict(lb=13, avg=False), COST), ("z 창 504", dict(zw=504), COST), ("비용 10bp", {}, 1e-3)],
                 zw=ZW),
    "C288": dict(slug="C288_umcsent_chg", title="C288 BTC 미시간 소비자심리 변화 z 노출 책 vs B0",
                 fn=s_umcsent, sens=[("변화 1개월", dict(lb=1), COST), ("z 창 504", dict(zw=504), COST), ("비용 10bp", {}, 1e-3)],
                 zw=ZW),
    "C289": dict(slug="C289_spgsci_mom", title="C289 BTC 상품지수 모멘텀 z 노출 책 vs B0",
                 fn=s_spgsci, sens=[("변화 20일", dict(lb=20), COST), ("z 창 504", dict(zw=504), COST), ("비용 10bp", {}, 1e-3)],
                 zw=ZW),
}


# ------------------------------------------------------------------ C290 XS
def run_c290():
    sys.path.insert(0, str(EXP / "C147_carry_xs"))
    sys.path.insert(0, str(EXP / "C202_taker_xs"))
    import engine as E
    from run import boot as xboot

    C, Q, F = E.panels()
    elig = E.eligible(C, Q)
    rebal = E.weekly_dates(C.index)
    B = 2000

    def qfn(S, long_high=True, q=5):
        def fn(t):
            if t not in S.index:
                return pd.Series(dtype=float)
            s = S.loc[t].where(elig.loc[t]).dropna()
            if len(s) < 40:
                return pd.Series(dtype=float)
            k = max(len(s) // q, 1)
            if long_high:
                lo = s.nlargest(k).index
                hi = s.nsmallest(k).index
            else:
                lo = s.nsmallest(k).index
                hi = s.nlargest(k).index
            w = pd.Series(0.0, index=list(lo) + list(hi))
            w.loc[lo] = 0.5 / k
            w.loc[hi] = -0.5 / k
            return w
        return fn

    def eval_book(S, cost=10.0):
        rr = E.run_book(C, F, qfn(S), cost, rebal)
        first = min(rr["weights"].keys())
        net = rr["net"].loc[first:]
        st = E.stats(net)
        bt = xboot(net.to_numpy())
        n = len(net)
        return dict(ann_pct=round(float(st["ann_pct"]), 4), cagr=round(float(st["cagr"]), 4),
                    mdd=round(float(st["mdd"]), 4), n=n,
                    start=str(net.index[0].date()), end=str(net.index[-1].date()),
                    p=round(float(bt["p"]), 4), ci=[round(x, 4) for x in bt["ci"]],
                    f_h1=round(float(net.iloc[: n // 2].mean() * 365.25 * 100), 4),
                    f_h2=round(float(net.iloc[n // 2:].mean() * 365.25 * 100), 4))

    def verdict_f(r):
        if r["ann_pct"] >= 3.0 and r["p"] < 0.05 and r["ci"][0] > 0 and r["f_h1"] > 0 and r["f_h2"] > 0:
            return "통과"
        if r["ann_pct"] <= 1.0 or (r["f_h1"] <= 0 and r["f_h2"] <= 0):
            return "미달"
        return "판별 불가"

    lc = np.log(C)
    btc = lc["BTCUSDT"].diff(30)
    S30 = lc.diff(30).sub(btc, axis=0).shift(1)
    main = eval_book(S30)
    v = verdict_f(main)
    sens = {"창60": eval_book(lc.diff(60).sub(lc["BTCUSDT"].diff(60), axis=0).shift(1))["ann_pct"],
            "창10": eval_book(lc.diff(10).sub(lc["BTCUSDT"].diff(10), axis=0).shift(1))["ann_pct"],
            "비용0": eval_book(S30, cost=0.0)["ann_pct"]}
    d = EXP / "C290_relmom_xs"
    d.mkdir(exist_ok=True)
    res = dict(id="C290", title="C290 알트 무기한 30일 BTC 대비 상대 모멘텀 상위 롱·하위 숏", prereg="6640e396",
               verdict=v, main=main, sens=sens)
    (d / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = ["# C290 — 알트 무기한 30일 BTC 대비 상대 모멘텀 상위 롱·하위 숏", "", f"**판정: {v}**", "",
             f"- f {main['ann_pct']:+.4f}%p, p {main['p']:.4f}, CI90 {main['ci']}, 반쪽 {main['f_h1']:+.4f}/{main['f_h2']:+.4f}",
             f"- CAGR {main['cagr']}% / MDD {main['mdd']}%, 창 {main['start']}~{main['end']} ({main['n']}일, 창 끝 {main['end']})",
             f"- 민감도: " + ", ".join(f"{k} {v2:+.4f}" for k, v2 in sens.items()),
             "", "- 사전등록: `projects/coin/prereg.md` §C290", "- 측정, 등급 없음. 새 자료 0."]
    (d / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("C290", v, main, flush=True)
    return res


def main():
    summary = {}
    for cid, cfg in EXPS.items():
        print(f"== {cid} {cfg['slug']}", flush=True)
        s0 = cfg["fn"]()
        e = z_exp(s0, cfg["zw"]) if "zw" in cfg else z_exp(s0)
        mainc = cell(e, "주 칸")
        v = verdict_of(mainc)
        sens = []
        for lab, kw, c in cfg["sens"]:
            kw2 = dict(kw)
            zw = kw2.pop("zw", ZW)
            sens.append(cell(z_exp(cfg["fn"](**kw2), zw), lab, c))
        r1 = cell(pd.Series(1.0, index=D.index), "e≡1", 0.0)
        selftest = dict(e1_diff=0.0 if abs(r1["f"]) < 1e-9 else r1["f"])
        d = EXP / cfg["slug"]
        d.mkdir(exist_ok=True)
        out = dict(id=cid, prereg="6640e396", verdict=v, main=mainc, sens=sens, selftest=selftest)
        (d / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        lines = [f"# {cfg['title']}", "", f"**판정: {v}**", "",
                 f"- f {mainc['f']:+.4f}, p {mainc['p']:.4f}, MDE {mainc['mde']:.4f}, 반쪽 {mainc['half'][0]:+.4f}/{mainc['half'][1]:+.4f}",
                 f"- 책 CAGR {mainc['cagr']:.2f}% / MDD {mainc['mdd']:.2f}% / Calmar {mainc['calmar']:.4f} 대 B0 {mainc['b0_cagr']:.2f}% / {mainc['b0_mdd']:.2f}% / {mainc['b0_calmar']:.4f}",
                 f"- 창 {mainc['start']}~{mainc['end']} ({mainc['n']}일, 창 끝 {mainc['end']}), 평균 노출 {mainc['avg_e']:.3f}",
                 f"- 민감도: " + ", ".join(f"{s['label']} {s['f']:+.4f}(p {s['p']:.4f})" for s in sens),
                 "", "- 사전등록: `projects/coin/prereg.md` §" + cid,
                 "- 측정, 등급 없음. 새 자료 0."]
        (d / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        summary[cid] = out
    summary["C290"] = run_c290()
    (HERE / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("done", sum(1 for v in summary.values() if v["verdict"] == "통과"), "통과", flush=True)


if __name__ == "__main__":
    main()
