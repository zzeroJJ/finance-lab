"""e371 — 계절성 현금형의 변동성 일치 레버리지. 사전등록 prereg.md §e371.

사용: python driver.py [selftest]
"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
E365 = D.parent / "e365_cash_interest"
ROOT = D.parents[3]
TR_PATH = ROOT / "data" / "raw" / "sp500_tr_yahoo_1d.csv"

W0 = "1988-01-05"
W1 = "2026-09-30"
CAP = 3.0
SPREAD = 50.0          # bp/년
COST = 2.0             # bp per episode
VOL_WIN = 252
VOL_MIN = 60
EXPECT_N = {"PH_PRE": 575, "T7": 259, "SANTA": 517, "TOM": 3561, "WOM1xDOWF": 1121,
            "WOM1xDOWW": 1153, "WOM5xDOWW": 405, "REBOUND": 53, "FOMC": 955}


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e365", E365 / "driver.py")


def build():
    dates, r, m, sha = E.build()             # r: 가격 일별 로그수익 bp, m: 9개 마스크
    rf = E.rf_table()
    rfb, miss = E.rf_daily(dates, rf)
    U = E.union(m)
    return dates, r, rfb, m, U, sha, miss


def load_tr():
    t = pd.read_csv(TR_PATH)
    col = {c.lower(): c for c in t.columns}
    dc = col["date"]
    cc = col.get("adjclose") or col.get("adj close") or col["close"]
    t = t[[dc, cc]].dropna()
    t = t[pd.to_numeric(t[cc], errors="coerce") > 0]
    t[dc] = pd.to_datetime(t[dc])
    t = t.sort_values(dc).drop_duplicates(dc)
    d = t[dc].values.astype("datetime64[D]").astype("int64")
    lp = np.log(t[cc].values.astype(float))
    return d[1:], np.diff(lp) * 1e4


def align(dates, r, rfb, U, trd, trr):
    lo = int(np.datetime64(W0, "D").astype("int64"))
    hi = int(np.datetime64(W1, "D").astype("int64"))
    tr = dict(zip(trd.tolist(), trr.tolist()))
    keep = np.array([(d >= lo) and (d <= hi) and (d in tr) for d in dates])
    idx = np.where(keep)[0]
    d = dates[idx]
    return d, r[idx], rfb[idx], {k: v[idx] for k, v in U.items()} if isinstance(U, dict) else U[idx], np.array([tr[x] for x in d.tolist()])


def travol(x, win=VOL_WIN, mn=VOL_MIN):
    s = pd.Series(x)
    v = s.rolling(win, min_periods=mn).std().values * np.sqrt(252.0)
    return v


def episode_fee(U, cost=COST):
    start = U & ~np.r_[False, U[:-1]]
    return cost * start


def series(r, rfb, U, L, spread=SPREAD):
    w = L * U.astype(float)
    dw = np.r_[0.0, np.diff(w)]
    fee = COST * np.abs(dw) * 0.0 + episode_fee(U)     # 레버리지 재조정 비용은 넣지 않는다(§7)
    fund = np.maximum(w - 1.0, 0.0) * (rfb + spread / 252.0)
    return w * r + (1.0 - w) * rfb - fund - fee


def stats(g, label):
    cum = np.exp(np.cumsum(g / 1e4))
    n = len(g)
    yrs = n / 252.0
    cagr = cum[-1] ** (1 / yrs) - 1
    peak = np.maximum.accumulate(cum)
    mdd = float((cum / peak - 1).min())
    vol = float(np.std(g / 1e4) * np.sqrt(252))
    sh = float(np.mean(g / 1e4) * 252 / vol) if vol > 0 else float("nan")
    return dict(label=label, n=int(n), cagr=float(cagr), mdd=mdd, vol=vol, sharpe=sh)


def run(spread=SPREAD, fixed=None, selftest=False):
    dates, r, rfb, m, U, sha, miss = build()
    trd, trr = load_tr()
    d, r, rfb, U, tr = align(dates, r, rfb, U, trd, trr)
    ys = d.astype("datetime64[D]").astype("datetime64[Y]").astype(int) + 1970
    # 마스크일 노출은 총수익(배당 재투자)으로 잡는다. e369와 같은 기준이라 A1이 그 실험을 재현한다.
    gA = series(tr, rfb, U, np.ones(len(d)), spread)
    sA = stats(gA, "A 1배")
    sTR = stats(tr, "TR 사고보유")

    vA = travol(gA)
    vT = travol(tr)
    with np.errstate(divide="ignore", invalid="ignore"):
        L = np.where((vA > 0) & np.isfinite(vA) & np.isfinite(vT), vT / vA, 1.0)
    L = np.clip(np.nan_to_num(L, nan=1.0), 1.0, CAP)
    if fixed is not None:
        L = np.full(len(d), float(fixed))
    gL = series(tr, rfb, U, L, spread)
    sL = stats(gL, "A 레버리지")

    wv = L * U.astype(float)
    fund_bp_yr = float(np.mean(np.maximum(wv - 1.0, 0.0) * (rfb + spread / 252.0)) * 252)
    fee_bp_yr = float(np.mean(episode_fee(U)) * 252)
    out = dict(sha=sha, window=[W0, W1], rf_missing=miss, cells={},
               costs=dict(funding_bp_yr=fund_bp_yr, fee_bp_yr=fee_bp_yr,
                          rf_bp_day=float(rfb.mean()), rf_pct_yr=float(rfb.mean() * 252 / 100)),
               masks={k: int(v.sum()) for k, v in m.items()}, leverage=dict(
                   mean=float(L.mean()), max=float(L.max()), min=float(L.min()),
                   above1=float((L > 1.0000001).mean())))
    for lab, g in (("A1", gA), ("AL", gL), ("TR", tr)):
        s = stats(g, lab)
        out["cells"][lab] = s

    halves = {}
    for key, k in (("h1", ys < 2007), ("h2", ys >= 2007)):
        c = {}
        for lab, g in (("A1", gA), ("AL", gL), ("TR", tr)):
            c[lab] = stats(g[k], lab)
        halves[key] = c
    out["halves"] = halves

    # 판정
    def ok(c):
        return c["AL"]["cagr"] > c["TR"]["cagr"] and c["AL"]["mdd"] > c["TR"]["mdd"]

    full = ok(out["cells"])
    h1 = ok(halves["h1"])
    h2 = ok(halves["h2"])
    out["judge"] = "채택" if (full and h1 and h2) else "기각"
    out["judge_detail"] = dict(full=full, half1=h1, half2=h2)

    # 자기검정
    chk = {}
    chk["masks"] = all(out["masks"].get(k) == v for k, v in EXPECT_N.items())
    chk["A369"] = abs(sA["cagr"] - 0.1010) < 0.0015 and abs(sA["mdd"] + 0.200) < 0.02
    chk["fund_zero_at_L1"] = bool(np.allclose(
        np.maximum(np.ones(len(d)) * U - 1.0, 0.0), 0.0))
    chk["TR369"] = abs(sTR["cagr"] - 0.1147) < 0.002
    Lf = np.r_[L[1:], L[-1]]
    gF = series(tr, rfb, U, Lf, spread)
    chk["lead_changes"] = bool(abs(stats(gF, "x")["cagr"] - sL["cagr"]) > 1e-6)
    out["selfcheck"] = chk

    if selftest:
        return out

    out["cells_aux"] = {}
    for fx, sp in [(2.0, SPREAD), (None, 0.0), (2.0, 0.0)]:
        aux = run(spread=sp, fixed=fx, selftest=True)
        key = ("fixed2" if fx else "roll") + ("_sp%d" % int(sp))
        out["cells_aux"][key] = {k: aux["cells"][k] for k in ("A1", "AL", "TR")}
        out["cells_aux"][key]["judge"] = aux["judge"]

    if not selftest:
        (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out



def plot():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager as fm
    fm.fontManager.addfont("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
    plt.rcParams["font.family"] = "Noto Sans CJK KR"
    plt.rcParams["axes.unicode_minus"] = False

    dates, r, rfb, m, U, sha, miss = build()
    trd, trr = load_tr()
    d, r, rfb, U, tr = align(dates, r, rfb, U, trd, trr)
    gA = series(tr, rfb, U, np.ones(len(d)), 0.0)
    vA, vT = travol(gA), travol(tr)
    with np.errstate(divide="ignore", invalid="ignore"):
        L = np.clip(np.nan_to_num(vT / vA, nan=1.0), 1.0, CAP)
    gL = series(tr, rfb, U, L, SPREAD)

    x = d.astype("datetime64[D]").astype("datetime64[s]")
    fig, ax = plt.subplots(figsize=(10, 5.2))
    yrs = (int(d[-1]) - int(d[0])) / 365.25
    for g, lab, c in ((tr, "S&P 500 총수익 사고보유", "#888888"),
                      (gA, "현금형 1배", "#1f77b4"),
                      (gL, "변동성 일치 레버리지", "#d62728")):
        eq = np.exp(np.cumsum(g / 1e4))
        cagr = (eq[-1] ** (1 / yrs) - 1) * 100
        mdd = (eq / np.maximum.accumulate(eq) - 1).min() * 100
        ax.plot(x, eq, label="%s  CAGR %.1f%%  MDD %.1f%%" % (lab, cagr, mdd),
                color=c, lw=1.4)
    ax.set_yscale("log")
    ax.set_ylabel("자산 배수(로그)")
    ax.set_title("e371 계절성 현금형 변동성 일치 레버리지  1988-01-05~2026-09-30")
    ax.legend(loc="upper left", fontsize=9)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(D / "leverage.png", dpi=130)
    print("saved", D / "leverage.png")


def main():
    if "--plot" in sys.argv:
        return plot()
    sel = "--selftest" in sys.argv
    o = run(selftest=sel)
    for k, v in o["cells"].items():
        print("%-3s n %5d CAGR %7.2f%% MDD %7.2f%% vol %5.2f%% sharpe %5.2f" % (
            k, v["n"], v["cagr"] * 100, v["mdd"] * 100, v["vol"] * 100, v["sharpe"]))
    print("비용: 조달 %.1fbp/년, 거래 %.1fbp/년, rf 평균 %.2f%%/년" % (
        o["costs"]["funding_bp_yr"], o["costs"]["fee_bp_yr"], o["costs"]["rf_pct_yr"]))
    print("레버리지 평균 %.2f 최대 %.2f 1 초과 비율 %.1f%%" % (
        o["leverage"]["mean"], o["leverage"]["max"], o["leverage"]["above1"] * 100))
    for h, c in o["halves"].items():
        print("반쪽 %s: A1 %6.2f%%/%6.1f%%  AL %6.2f%%/%6.1f%%  TR %6.2f%%/%6.1f%%" % (
            h, c["A1"]["cagr"] * 100, c["A1"]["mdd"] * 100, c["AL"]["cagr"] * 100,
            c["AL"]["mdd"] * 100, c["TR"]["cagr"] * 100, c["TR"]["mdd"] * 100))
    print("자기검정:", o["selfcheck"])
    print("판정:", o["judge"], o["judge_detail"])
    if not sel:
        for k, v in o.get("cells_aux", {}).items():
            print("보조 %-14s AL CAGR %6.2f%% MDD %7.2f%% 판정 %s" % (
                k, v["AL"]["cagr"] * 100, v["AL"]["mdd"] * 100, v["judge"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
