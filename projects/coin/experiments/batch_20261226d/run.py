#!/usr/bin/env python3
"""C311~C320 규칙 기반 전략 배치 (2026-12-26 밤). 사전등록: projects/coin/prereg.md 각 절.

C311~C319: BTC 단일자산 규칙 전략 vs B0. C320: 알트 상위 50 동일가중 지수 추세 전략.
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


def eval_r(r, b, label, start=START, end=END):
    df = pd.DataFrame({"r": r, "b": b}).loc[(r.index >= start) & (r.index <= end)].dropna()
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
               start=str(df.index[0].date()), end=str(df.index[-1].date()))
    print(f"{label:16s} {ca*100:7.2f}% {ma*100:8.2f}% Cal {ka:.4f} (B0 {cb*100:6.2f}% {mb*100:7.2f}% {kb:.4f}) "
          f"f {f:+.4f} p {p:.4f} MDE {2.8*sd:.4f} half {h1:+.3f}/{h2:+.3f} n {len(ra)}", flush=True)
    return out


def cell(e_sig, label, cost=COST):
    ex = e_sig.shift(1)
    turn = ex.diff().abs()
    r = ex * D["r_btc"] + (1.0 - ex) * D["r_cash"] - cost * turn
    out = eval_r(r, D["r_btc"], label)
    out["avg_e"] = round(float(ex.reindex(r.index).dropna().mean()), 4)
    return out


def verdict_of(m):
    if m["f"] >= DTHR and m["p"] < PTHR and m["half"][0] > 0 and m["half"][1] > 0 and m["mde"] <= MDECAP:
        return "통과"
    if m["f"] <= 0 or (m["half"][0] <= 0 and m["half"][1] <= 0):
        return "미달"
    return "판별 불가"


C = D["close"]; H = D["high"]; L = D["low"]; O = D["open"]
TR = pd.concat([H - L, (H - C.shift(1)).abs(), (L - C.shift(1)).abs()], axis=1).max(axis=1)
ATR14 = TR.rolling(14).mean()
ATR20 = TR.rolling(20).mean()
R = D["r_btc"]


def asof(s):
    s = s.dropna().sort_index().rename("x"); s.index.name = "date"
    df = pd.merge_asof(pd.DataFrame({"date": D.index}), s.reset_index(), on="date", direction="backward", allow_exact_matches=True)
    return df.set_index("date")["x"]


# ---------- strategies ----------
def e311(fast=50, slow=200):
    sma_f = C.rolling(fast).mean(); sma_s = C.rolling(slow).mean()
    return pd.Series(np.where(sma_s.isna(), np.nan, (sma_f > sma_s).astype(float)), index=D.index)


def e312(entry=55, exit_=20):
    hi = C.rolling(entry).max().shift(1); lo = C.rolling(exit_).min().shift(1)
    out = np.full(len(D), np.nan); cur = 0.0
    cv, hv, lv = C.to_numpy(), hi.to_numpy(), lo.to_numpy()
    for i in range(len(D)):
        if np.isnan(hv[i]):
            out[i] = np.nan; continue
        if cv[i] > hv[i]:
            cur = 1.0
        elif cv[i] < lv[i]:
            cur = 0.0
        out[i] = cur
    return pd.Series(out, index=D.index)


def e313(sma=50, mult=3.0):
    sma_ = C.rolling(sma).mean().to_numpy(); cv = C.to_numpy(); atr = ATR20.shift(1).to_numpy()
    out = np.full(len(D), np.nan); inpos = False; peak = np.nan
    for i in range(len(D)):
        if np.isnan(sma_[i]) or np.isnan(atr[i]):
            out[i] = np.nan; continue
        if inpos:
            peak = max(peak, cv[i])
            if cv[i] < peak - mult * atr[i]:
                inpos = False; out[i] = 0.0
            else:
                out[i] = 1.0
        else:
            if cv[i] > sma_[i]:
                inpos = True; peak = cv[i]; out[i] = 1.0
            else:
                out[i] = 0.0
    return pd.Series(out, index=D.index)


def e314(n=252, skip=21):
    s = np.log(C.shift(skip) / C.shift(n))
    per = D.index.to_period("M")
    out = np.full(len(D), np.nan); cur = np.nan
    for i in range(len(D)):
        if i == 0 or per[i] != per[i - 1]:
            if not np.isnan(s.iloc[i]):
                cur = 1.0 if s.iloc[i] > 0 else 0.0
        out[i] = cur
    return pd.Series(out, index=D.index)


def r315(k=0.5, cost=10e-4):
    thr = O + k * ATR14.shift(1)
    trig = (H >= thr) & thr.notna()
    ret = (C / thr - 1.0)
    r = np.where(trig, ret, D["r_cash"])
    r = pd.Series(r, index=D.index) - pd.Series(np.where(trig, cost, 0.0), index=D.index)
    return r


def e316(dd=0.30):
    cv = C.to_numpy(); out = np.full(len(D), np.nan); ath = -np.inf; inpos = False
    for i in range(len(D)):
        ath = max(ath, cv[i])
        if inpos:
            if cv[i] >= ath:
                inpos = False
            out[i] = 1.0 if inpos else 0.0
        else:
            if cv[i] <= (1 - dd) * ath:
                inpos = True; out[i] = 1.0
            else:
                out[i] = 0.0
    return pd.Series(out, index=D.index)


def e317(k=3):
    cv = R.to_numpy()
    out = np.full(len(D), np.nan); inpos = False
    for i in range(len(D)):
        if i < k or np.isnan(cv[i - k + 1:i + 1]).any():
            out[i] = np.nan; continue
        w = cv[i - k + 1:i + 1]
        if not inpos and (w < 0).all():
            inpos = True
        elif inpos and (w > 0).all():
            inpos = False
        out[i] = 1.0 if inpos else 0.0
    return pd.Series(out, index=D.index)


def e318(n=200):
    sma_ = C.rolling(n).mean()
    return pd.Series(np.where(sma_.isna(), np.nan, (C > sma_).astype(float)), index=D.index)


def e319(n=200):
    sp = pd.read_csv(EXT / "sp500_yahoo_1d.csv")
    sp["date"] = pd.to_datetime(sp["date"]); sp["close"] = pd.to_numeric(sp["close"], errors="coerce")
    s = sp.dropna().drop_duplicates("date").sort_values("date").set_index("date")["close"]
    s = asof(s)
    sma_ = s.rolling(n).mean()
    return pd.Series(np.where(sma_.isna(), np.nan, (s > sma_).astype(float)), index=D.index)


def write_book(cid, slug, title, v, main, sens, extra=None):
    d = EXP / slug; d.mkdir(exist_ok=True)
    (d / "result.json").write_text(json.dumps(dict(id=cid, prereg="a1fe74a9", verdict=v, main=main, sens=sens), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [f"# {title}", "", f"**판정: {v}**", "",
             f"- f {main['f']:+.4f}, p {main['p']:.4f}, MDE {main['mde']:.4f}, 반쪽 {main['half'][0]:+.4f}/{main['half'][1]:+.4f}",
             f"- 책 CAGR {main['cagr']:.2f}% / MDD {main['mdd']:.2f}% / Calmar {main['calmar']:.4f} 대 B0 {main['b0_cagr']:.2f}% / {main['b0_mdd']:.2f}% / {main['b0_calmar']:.4f}",
             f"- 창 {main['start']}~{main['end']} ({main['n']}일, 창 끝 {main['end']}), 평균 노출 {main.get('avg_e', float('nan')):.3f}",
             "- 민감도: " + ", ".join(f"{s['label']} {s['f']:+.4f}(p {s['p']:.4f})" for s in sens),
             "", f"- 사전등록: `projects/coin/prereg.md` §{cid}", "- 측정, 등급 없음. 새 자료 0."]
    if extra: lines += [""] + extra
    (d / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    summary = {}
    # C311
    print("== C311", flush=True)
    m = cell(e311(), "주 칸"); v = verdict_of(m)
    sens = [cell(e311(20, 100), "SMA 20/100"), cell(e311(100, 300), "SMA 100/300"), cell(e311(), "비용 10bp", 1e-3)]
    write_book("C311", "C311_golden_cross", "C311 BTC 골든크로스(SMA50/200) 롱·현금 전략 vs B0", v, m, sens); summary["C311"] = dict(verdict=v, main=m)

    # C312
    print("== C312", flush=True)
    m = cell(e312(), "주 칸"); v = verdict_of(m)
    sens = [cell(e312(20, 10), "20/10"), cell(e312(100, 40), "100/40"), cell(e312(), "비용 10bp", 1e-3)]
    write_book("C312", "C312_turtle_donchian", "C312 BTC 터틀 돌파(55일 고가 진입·20일 저가 청산) 전략 vs B0", v, m, sens); summary["C312"] = dict(verdict=v, main=m)

    # C313
    print("== C313", flush=True)
    m = cell(e313(), "주 칸"); v = verdict_of(m)
    sens = [cell(e313(mult=2.0), "배수 2×"), cell(e313(mult=4.0), "배수 4×"), cell(e313(), "비용 10bp", 1e-3)]
    write_book("C313", "C313_chandelier", "C313 BTC 추세+ATR 추적손절(샹들리에) 전략 vs B0", v, m, sens); summary["C313"] = dict(verdict=v, main=m)

    # C314
    print("== C314", flush=True)
    m = cell(e314(), "주 칸"); v = verdict_of(m)
    sens = [cell(e314(252, 0), "252−0"), cell(e314(126, 21), "126−21"), cell(e314(), "비용 10bp", 1e-3)]
    write_book("C314", "C314_tsmom_12_1", "C314 BTC 12-1 시계열 모멘텀 월간 전략 vs B0", v, m, sens); summary["C314"] = dict(verdict=v, main=m)

    # C315
    print("== C315", flush=True)
    m = eval_r(r315(0.5), D["r_btc"], "주 칸"); v = verdict_of(m)
    sens = [eval_r(r315(0.3), D["r_btc"], "k=0.3"), eval_r(r315(0.7), D["r_btc"], "k=0.7"), eval_r(r315(0.5, 0.0), D["r_btc"], "비용 0")]
    write_book("C315", "C315_vol_breakout", "C315 BTC 변동성 돌파(래리 윌리엄스) 일중 전략 vs B0", v, m, sens); summary["C315"] = dict(verdict=v, main=m)

    # C316
    print("== C316", flush=True)
    m = cell(e316(), "주 칸"); v = verdict_of(m)
    sens = [cell(e316(0.25), "문턱 −25%"), cell(e316(0.35), "문턱 −35%"), cell(e316(), "비용 10bp", 1e-3)]
    write_book("C316", "C316_drawdown_buyer", "C316 BTC 낙폭 매수(사상 최고 대비 −30% 진입·신고가 청산) 전략 vs B0", v, m, sens); summary["C316"] = dict(verdict=v, main=m)

    # C317
    print("== C317", flush=True)
    m = cell(e317(), "주 칸"); v = verdict_of(m)
    sens = [cell(e317(2), "2일/2일"), cell(e317(4), "4일/4일"), cell(e317(), "비용 10bp", 1e-3)]
    write_book("C317", "C317_3day_reversal", "C317 BTC 3일 연속 하락 매수·3일 연속 상승 청산 전략 vs B0", v, m, sens); summary["C317"] = dict(verdict=v, main=m)

    # C318
    print("== C318", flush=True)
    m = cell(e318(), "주 칸"); v = verdict_of(m)
    sens = [cell(e318(100), "SMA 100일"), cell(e318(300), "SMA 300일"), cell(e318(), "비용 10bp", 1e-3)]
    write_book("C318", "C318_price_sma200", "C318 BTC 종가 200일선 위/아래 추세 필터 전략 vs B0", v, m, sens); summary["C318"] = dict(verdict=v, main=m)

    # C319
    print("== C319", flush=True)
    m = cell(e319(), "주 칸"); v = verdict_of(m)
    sens = [cell(e319(100), "SMA 100일"), cell(e319(300), "SMA 300일"), cell(e319(), "비용 10bp", 1e-3)]
    write_book("C319", "C319_spx200_filter", "C319 S&P500 200일선 위면 BTC 롱·아래면 현금 전략 vs B0", v, m, sens); summary["C319"] = dict(verdict=v, main=m)

    # C320 alt index trend
    print("== C320", flush=True)
    sys.path.insert(0, str(EXP / "C147_carry_xs"))
    sys.path.insert(0, str(EXP / "C202_taker_xs"))
    import engine as E
    from run import boot as xboot
    Cp, Qp, Fp = E.panels()
    elig = E.eligible(Cp, Qp)
    rebal = E.weekly_dates(Cp.index)
    qmed = Qp.rolling(30, min_periods=15).median()

    def fn(t):
        if t not in qmed.index:
            return pd.Series(dtype=float)
        s = qmed.loc[t].where(elig.loc[t]).dropna()
        if len(s) < 50:
            return pd.Series(dtype=float)
        idx = s.sort_values(kind="mergesort").index[-50:]
        return pd.Series(1.0 / 50, index=idx)

    rr = E.run_book(Cp, Fp, fn, 10.0, rebal)
    first = min(rr["weights"].keys())
    inet = rr["net"].loc[first:]
    gnet = rr["gross"].loc[first:]
    lvl = (1 + gnet).cumprod()
    sma50 = lvl.rolling(50).mean()
    state = (lvl > sma50).astype(float)
    state[lvl.index < lvl.index[49]] = np.nan

    def run_alt(sv, idx_net, swc=5e-4):
        ex = sv.shift(1)
        turn = ex.diff().abs()
        rc = D["r_cash"].reindex(idx_net.index)
        r = ex * idx_net + (1 - ex) * rc - swc * turn
        return r

    r = run_alt(state, inet)
    m = eval_r(r, D["r_btc"].reindex(r.index), "주 칸")
    s20 = (lvl > lvl.rolling(20).mean()).astype(float); s20[lvl.index < lvl.index[19]] = np.nan
    s100 = (lvl > lvl.rolling(100).mean()).astype(float); s100[lvl.index < lvl.index[99]] = np.nan
    sens = [eval_r(run_alt(s20, inet), D["r_btc"].reindex(r.index), "SMA 20일"),
            eval_r(run_alt(s100, inet), D["r_btc"].reindex(r.index), "SMA 100일"),
            eval_r(run_alt(state, gnet), D["r_btc"].reindex(r.index), "지수 비용 0bp")]
    v = verdict_of(m)
    write_book("C320", "C320_alt_index_trend", "C320 알트 상위 50 동일가중 지수 50일선 추세 전략 vs B0", v, m, sens); summary["C320"] = dict(verdict=v, main=m)

    (HERE / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("done", sum(1 for x in summary.values() if x["verdict"] == "통과"), "통과", flush=True)


if __name__ == "__main__":
    main()
