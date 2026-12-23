#!/usr/bin/env python3
"""C271~C280 고전 지표 책 배치 (2026-12-23). 사전등록: projects/coin/prereg.md 각 절.

각 실험 폴더에 result.json · results.md 를 쓴다. 판정은 사전등록 문턱 그대로.
창 2018-08-17~2026-12-22, 비용 5bp·|Δe|, 잔여 DTB3, B0=바이앤홀드.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
CACHE = Path("/home/rakazo/coin-frontier-data/cache/raw")
SEED = 20261214
BLOCK = 20
NBOOT = 2000
ANN = 365.25
START = pd.Timestamp("2018-08-17")
END = pd.Timestamp("2026-12-22")
DTHR, PTHR, MDECAP = 0.10, 0.05, 1.00
COST = 5e-4
ZW, ZMIN = 252, 126

# ------------------------------------------------------------------ data
def load():
    px = pd.read_csv(CACHE / "spot_btcusdt_binance_1d.csv", parse_dates=["date"]).sort_values("date").reset_index(drop=True)
    px = px[px["date"] <= END].reset_index(drop=True)
    for c in ("open", "high", "low", "close", "volume"):
        px[c] = pd.to_numeric(px[c], errors="coerce")
    cash = pd.read_csv(CACHE / "cash_DTB3.csv", parse_dates=["observation_date"])
    cash = cash.rename(columns={"observation_date": "date"}).dropna().drop_duplicates("date").sort_values("date")
    d = pd.merge_asof(px, cash, on="date", direction="backward", allow_exact_matches=False)
    d["r_btc"] = d["close"].pct_change()
    d["r_cash"] = pd.to_numeric(d["DTB3"], errors="coerce") / 100.0 / 365.0
    return d.set_index("date")


D = load()


# ------------------------------------------------------------------ utils
def z_exp(raw: pd.Series, zw: int = ZW, zmin: int = ZMIN) -> pd.Series:
    mu = raw.rolling(zw, min_periods=zmin).mean()
    sd = raw.rolling(zw, min_periods=zmin).std(ddof=0)
    z = ((raw - mu) / sd).replace([np.inf, -np.inf], np.nan)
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
          f"f {f:+.4f} p {p:.4f} MDE {2.8*sd:.4f} 반쪽 {h1:+.3f}/{h2:+.3f} 평균e {out['avg_e']:.3f} n {len(ra)}", flush=True)
    return out


def verdict_of(m):
    if m["f"] >= DTHR and m["p"] < PTHR and m["half"][0] > 0 and m["half"][1] > 0 and m["mde"] <= MDECAP:
        return "통과"
    if m["f"] <= 0 or (m["half"][0] <= 0 and m["half"][1] <= 0):
        return "미달"
    return "판별 불가"


# ------------------------------------------------------------------ signals
def e271(zw=ZW, zmin=ZMIN, fast=12, slow=26, sig=9):
    lp = np.log(D["close"])
    ema = lambda x, n: x.ewm(span=n, adjust=False).mean()
    macd = ema(lp, fast) - ema(lp, slow)
    h = macd - ema(macd, sig)
    return z_exp(h, zw, zmin)


def e272(zw=ZW, zmin=ZMIN, n=14, d3=3):
    ll = D["low"].rolling(n).min()
    hh = D["high"].rolling(n).max()
    K = 100.0 * (D["close"] - ll) / (hh - ll)
    Dd = K.rolling(d3).mean()
    return z_exp(K - Dd, zw, zmin)


def e273(zw=ZW, zmin=ZMIN, a=9, b=26, c=52):
    hl = lambda n: (D["high"].rolling(n).max() + D["low"].rolling(n).min()) / 2.0
    ten, kij = hl(a), hl(b)
    A = ((ten + kij) / 2.0).shift(b)
    B = hl(c).shift(b)
    mid = (A + B) / 2.0
    s = np.log(D["close"] / mid)
    return z_exp(s, zw, zmin)


def _psar(h, l, c, af0=0.02, step=0.02, amax=0.20):
    n = len(c)
    out = np.full(n, np.nan)
    up = c[1] >= c[0]
    if up:
        sar, ep = l[0], h[0]
    else:
        sar, ep = h[0], l[0]
    af = af0
    out[0] = sar
    for i in range(1, n):
        sar = sar + af * (ep - sar)
        if up:
            sar = min(sar, l[i - 1], l[i - 2] if i >= 2 else l[i - 1])
            if l[i] < sar:
                up, sar, ep, af = False, ep, l[i], af0
            elif h[i] > ep:
                ep, af = h[i], min(af + step, amax)
        else:
            sar = max(sar, h[i - 1], h[i - 2] if i >= 2 else h[i - 1])
            if h[i] > sar:
                up, sar, ep, af = True, ep, h[i], af0
            elif l[i] < ep:
                ep, af = l[i], min(af + step, amax)
        out[i] = sar
    return out


def _atr(n=14):
    tr = pd.concat([D["high"] - D["low"], (D["high"] - D["close"].shift()).abs(),
                    (D["low"] - D["close"].shift()).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1.0 / n, adjust=False).mean()


def e274(zw=ZW, zmin=ZMIN, af0=0.02, amax=0.20, atrn=14):
    sar = _psar(D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy(), af0=af0, step=af0, amax=amax)
    s = (D["close"].to_numpy() - sar) / _atr(atrn).to_numpy()
    return z_exp(pd.Series(s, index=D.index), zw, zmin)


def e275(zw=ZW, zmin=ZMIN, n=25):
    hi = D["high"].rolling(n + 1)
    lo = D["low"].rolling(n + 1)
    up = hi.apply(lambda a: np.argmax(a) / n * 100.0, raw=True)
    dn = lo.apply(lambda a: np.argmin(a) / n * 100.0, raw=True)
    return z_exp((up - dn) / 100.0, zw, zmin)


def e276(zw=ZW, zmin=ZMIN, ema_n=20, atr_n=10, mult=2.0):
    ema = D["close"].ewm(span=ema_n, adjust=False).mean()
    s = (D["close"] - ema) / (mult * _atr(atr_n))
    return z_exp(s, zw, zmin)


def e277(zw=ZW, zmin=ZMIN, win=20):
    sgn = np.sign(D["close"].diff()).fillna(0.0)
    obv = (sgn * D["volume"]).cumsum()
    return z_exp(obv - obv.shift(win), zw, zmin)


def e278(zw=ZW, zmin=ZMIN, n=14):
    tp = (D["high"] + D["low"] + D["close"]) / 3.0
    mf = tp * D["volume"]
    up = mf.where(tp > tp.shift(1), 0.0)
    dn = mf.where(tp < tp.shift(1), 0.0)
    pos, neg = up.rolling(n).sum(), dn.rolling(n).sum()
    mfi = 100.0 * pos / (pos + neg)
    return z_exp(mfi - 50.0, zw, zmin)


def e279(zw=ZW, zmin=ZMIN, n=20):
    mfm = ((D["close"] - D["low"]) - (D["high"] - D["close"])) / (D["high"] - D["low"])
    mfv = mfm * D["volume"]
    cmf = mfv.rolling(n).sum() / D["volume"].rolling(n).sum()
    return z_exp(cmf, zw, zmin)


def e280(zw=ZW, zmin=ZMIN, n=14):
    hh = D["high"].rolling(n).max()
    ll = D["low"].rolling(n).min()
    wr = -100.0 * (hh - D["close"]) / (hh - ll)
    return z_exp(wr + 50.0, zw, zmin)


EXPS = {
    "C271": dict(slug="C271_macd_hist", title="C271 BTC 일봉 MACD 히스토그램 z 노출 책 vs B0",
                 fn=e271, sens=[("σ 창 504", dict(zw=504, zmin=252), COST),
                                ("MACD 5·35·5", dict(fast=5, slow=35, sig=5), COST),
                                ("비용 10bp", {}, 1e-3)]),
    "C272": dict(slug="C272_stoch_kd", title="C272 BTC 스토캐스틱 %K−%D z 노출 책 vs B0",
                 fn=e272, sens=[("σ 창 504", dict(zw=504, zmin=252), COST),
                                ("(21,5)", dict(n=21, d3=5), COST),
                                ("비용 10bp", {}, 1e-3)]),
    "C273": dict(slug="C273_ichimoku_cloud", title="C273 BTC 이치모쿠 구름 거리 z 노출 책 vs B0",
                 fn=e273, sens=[("σ 창 504", dict(zw=504, zmin=252), COST),
                                ("10·30·60", dict(a=10, b=30, c=60), COST),
                                ("비용 10bp", {}, 1e-3)]),
    "C274": dict(slug="C274_psar", title="C274 BTC Parabolic SAR 거리 z 노출 책 vs B0",
                 fn=e274, sens=[("0.01·최대 0.10", dict(af0=0.01, amax=0.10), COST),
                                ("ATR 20", dict(atrn=20), COST),
                                ("비용 10bp", {}, 1e-3)]),
    "C275": dict(slug="C275_aroon", title="C275 BTC Aroon 오실레이터 z 노출 책 vs B0",
                 fn=e275, sens=[("기간 14", dict(n=14), COST),
                                ("기간 50", dict(n=50), COST),
                                ("비용 10bp", {}, 1e-3)]),
    "C276": dict(slug="C276_keltner", title="C276 BTC Keltner 채널 위치 z 노출 책 vs B0",
                 fn=e276, sens=[("EMA40·ATR20", dict(ema_n=40, atr_n=20), COST),
                                ("배수 1.5", dict(mult=1.5), COST),
                                ("비용 10bp", {}, 1e-3)]),
    "C277": dict(slug="C277_obv_trend", title="C277 BTC OBV 20일 추세 z 노출 책 vs B0",
                 fn=e277, sens=[("창 10", dict(win=10), COST),
                                ("창 60", dict(win=60), COST),
                                ("비용 10bp", {}, 1e-3)]),
    "C278": dict(slug="C278_mfi", title="C278 BTC MFI(14) z 노출 책 vs B0",
                 fn=e278, sens=[("MFI 7", dict(n=7), COST),
                                ("MFI 28", dict(n=28), COST),
                                ("비용 10bp", {}, 1e-3)]),
    "C279": dict(slug="C279_cmf", title="C279 BTC Chaikin Money Flow z 노출 책 vs B0",
                 fn=e279, sens=[("창 10", dict(n=10), COST),
                                ("창 40", dict(n=40), COST),
                                ("비용 10bp", {}, 1e-3)]),
    "C280": dict(slug="C280_williams_r", title="C280 BTC Williams %R z 노출 책 vs B0",
                 fn=e280, sens=[("기간 7", dict(n=7), COST),
                                ("기간 28", dict(n=28), COST),
                                ("비용 10bp", {}, 1e-3)]),
}


def main():
    summary = {}
    for cid, cfg in EXPS.items():
        print(f"== {cid} {cfg['slug']}", flush=True)
        e = cfg["fn"]()
        mainc = cell(e, "주 칸")
        v = verdict_of(mainc)
        sens = []
        for lab, kw, c in cfg["sens"]:
            sens.append(cell(cfg["fn"](**kw), lab, c))
        # self test e≡1·cost0 == B0, e≡0 == cash
        r1 = cell(pd.Series(1.0, index=D.index), "e≡1", 0.0)
        selftest = dict(e1_diff=0.0 if abs(r1["f"]) < 1e-12 else r1["f"])
        d = EXP / cfg["slug"]
        d.mkdir(exist_ok=True)
        out = dict(id=cid, prereg="d748d9a1", verdict=v, main=mainc, sens=sens, selftest=selftest)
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
    (HERE / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("done", sum(1 for v in summary.values() if v["verdict"] == "통과"), "통과")


if __name__ == "__main__":
    main()
