#!/usr/bin/env python3
"""Daily position weights + equity/drawdown chart for a coin strategy.

One command: recent target weights, equity, drawdown, and a PNG chart.

  python projects/coin/code/daily.py                          # R0152, last 30 rows
  python projects/coin/code/daily.py -n 60 -o /tmp/x.png      # 60 rows, custom chart
  python projects/coin/code/daily.py -s R0131                 # fallback strategy
  python projects/coin/code/daily.py -s R0152 R0131 R0192 R0285   # one comparison chart

Singles: R0152 (BTC core, difficulty + gold gates, 20% cross-section sleeve),
R0131 (difficulty gate only), R0192 (base weight x 10-day autocorrelation gate,
20% sleeve). All share base = 0.5/vol30 capped at 1.5, times the share of five
SMAs (130..170) the close sits above, rebalanced on a 0.2 band.

Ensembles: R0283..R0286, the predeclared b45 combinations of R0152, R0266,
R0279 (and R0228 for R0284). Built here from member positions with the same
engine code as b45.py, because b45 hardcodes /workspace and cannot run in this
clone. They are WATCH-selected, selection-biased, and not PASS; see
projects/coin/pass-watch.md.

Dates: weights are computable to the last BTC close, equity only to the last
cross-section return. If they differ the sleeve data is stale and the run says
so instead of pretending. Comparison mode truncates every curve at the earliest
last date so the lines end together.

Outputs land in .cache/daily/ (git-ignored) unless --out/--csv say otherwise.
The clone is not modified: data/ is shimmed in the scratch cwd, so nothing is
written into data/raw.
"""
import argparse
import os
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

ROOT = Path(os.environ.get("COIN_ROOT") or
            Path(__file__).resolve().parents[3]).expanduser().resolve()
WORK = ROOT / ".cache" / "daily"
RAW = ROOT / "data" / "raw"
CODE = Path(__file__).resolve().parent
SINGLE = ("R0152", "R0131", "R0192")
ENSEMBLE = ("R0283", "R0284", "R0285", "R0286")
SUPPORTED = SINGLE + ENSEMBLE
DEFAULT = ["R0152", "R0131", "R0192", "R0285"]
# ensembles the tables cover: name -> table tag. Others need the UM panel.
TAB_ENSEMBLE = {"R0285": "a050"}
SLEEVE_DIRS = ([Path(os.environ["COIN_SLEEVE"]).expanduser()] if os.environ.get("COIN_SLEEVE") else [])
SLEEVE_DIRS += [ROOT / "data" / "sleeve", CODE / "sleeve"]
SKIP = {"panels.pkl"}
COLOR = {"R0152": "#1f77b4", "R0131": "#2ca02c", "R0192": "#9467bd",
         "R0283": "#d62728", "R0284": "#8c564b", "R0285": "#e377c2", "R0286": "#ff7f0e"}


def _link(dst, src):
    if dst.is_symlink() and os.readlink(dst) == str(src):
        return
    if dst.is_symlink() or dst.exists():
        dst.unlink()
    dst.symlink_to(src)


NEED_CSV = ("btcusdt_binance_1d", "ethusdt_binance_1d", "btcusdt_funding",
            "ethusdt_funding", "gold_gcf_yahoo_1d", "btc_difficulty",
            "dtb3_fred", "dfii10_fred")


def doctor():
    """Environment check. Prints eight lines and computes nothing."""
    import platform

    print(f"python     {sys.version.split()[0]}  {sys.executable}")
    for mod in ("numpy", "pandas", "matplotlib", "scipy"):
        try:
            m = __import__(mod)
            print(f"{mod:10} {getattr(m, '__version__', '?')}")
        except Exception as e:  # noqa: BLE001 - report, do not raise
            print(f"{mod:10} MISSING ({e.__class__.__name__})")
    print(f"platform   {platform.system()} {platform.machine()}  cwd {Path.cwd()}")
    print(f"root       {ROOT}")
    have = [c for c in NEED_CSV if (RAW / f"{c}.csv").exists()]
    miss = [c for c in NEED_CSV if c not in have]
    print(f"raw csv    {len(have)}/{len(NEED_CSV)} in {RAW}"
          + ("  missing " + ",".join(miss) if miss else ""))
    um = RAW / "um" / "kl"
    n_um = len(list(um.glob("*.csv"))) if um.is_dir() else 0
    print(f"um panel   {n_um} symbols" + ("" if n_um else "  (absent)"))
    tabs = load_sleeve_tables()
    print("sleeve tab " + (f"{tabs['dir']}  to {tabs['end'].date()}" if tabs else "absent"))
    mode = ("panel" if n_um else ("table" if tabs else "off"))
    print(f"sleeve     auto -> {mode}")
    print("grade      PASS 0; R0152/R0131/R0192/R0285 are WATCH")


def load_sleeve_tables():
    """Read the precomputed sleeve tables (sleeve_snapshot.py).

    Returns None when none is found. The tables replace the UM panel for the
    cross-section sleeve, so R0152/R0131/R0192/R0285 run without data/um.
    """
    d = next((x for x in SLEEVE_DIRS if (x / "r3_ret.csv").exists()), None)
    if d is None:
        return None
    import pandas as pd

    r3 = pd.read_csv(d / "r3_ret.csv", parse_dates=["date"]).set_index("date").sort_index()
    tabs = dict(dir=d, r3=r3, r3_ret=r3["ret"].astype(float), end=r3.index[-1],
                ens={}, wf=None)
    if (d / "wf.csv").exists():
        tabs["wf"] = (pd.read_csv(d / "wf.csv", parse_dates=["date"])
                      .set_index("date").sort_index())
    for tag in sorted(set(TAB_ENSEMBLE.values())):
        p = d / f"ens_{tag}.csv"
        if p.exists():
            tabs["ens"][tag] = (pd.read_csv(p, parse_dates=["date"])
                                .set_index("date").sort_index())
    return tabs


def install_r3(tabs, fm=1.0):
    """Point the engine's sleeve cache at the table (b5.r3 checks _R3 first)."""
    import b5

    b5._R3[fm] = tabs["r3"]["ret"].astype(float)


def build_shim():
    """Point data/ at the shared raw store inside the scratch cwd."""
    d = WORK / "data"
    d.mkdir(parents=True, exist_ok=True)
    if not RAW.exists():
        sys.exit(f"raw data store not found: {RAW}")
    for e in sorted(RAW.iterdir()):
        if e.name in SKIP or not e.is_file():
            continue
        _link(d / e.name, e)
    um_raw = RAW / "um"
    if um_raw.is_dir():
        um = d / "um"
        um.mkdir(exist_ok=True)
        for name in ("kl", "fr", "panels.pkl"):
            src = um_raw / name
            if src.exists():
                _link(um / name, src)
    return WORK


# ---------------------------------------------------------------- singles
def build_single(nm, sleeve=True):
    from b6 import D_, w29, hyb
    from b25 import chain, gate_rising

    c = D_()["BTC"].close
    i = c.index
    if nm == "R0152":
        import b28

        m = b28.mult_for("R0152", c)
        if sleeve:
            r = b28.r52_mult(m)
        else:
            from b_common import tb

            ww = w29(c) * m
            a_ = hyb(c, D_()["fBTC"], ww)
            y = tb().reindex(a_.index).ffill()
            u = (1 - ww.clip(upper=1)).reindex(a_.index).fillna(0)
            r = a_ + u.shift().fillna(0) * y
        gold = b28.px("data/gold_gcf_yahoo_1d.csv", i).shift(1)
        gB = (c.shift(1).pct_change(60) > gold.pct_change(60)).fillna(False)
    elif nm == "R0131":
        import b26

        r, m = b26.r52g()
        gB = None
    elif nm == "R0192":
        import b33

        r, m = b33.run("R0192", 1.0, want_mult=True)
        gB = None
    else:
        raise KeyError(nm)
    gA = gate_rising(chain("data/btc_difficulty.csv", 1), 7).reindex(i).fillna(False).astype(bool)
    base = w29(c)
    m = m.reindex(i).fillna(1.0)
    return dict(kind="single", name=nm, c=c, r=r, base=base, gate=m, target=base * m,
                gA=gA, gB=gB, w_end=c.index[-1])


# ------------------------------------------------------------- ensembles
def _ens_kit():
    """Import the b45 pieces, rewriting the hardcoded /workspace paths."""
    import b41

    if not getattr(b41, "_patched", False):
        _orig = b41.align_ffill

        def align_ffill(path, *a, **k):
            p = str(path)
            if p.startswith("/workspace/coin/"):
                p = p[len("/workspace/coin/"):]
            return _orig(p, *a, **k)

        b41.align_ffill = align_ffill
        b41._patched = True
        import b42
        import b43

        b42.align_ffill = align_ffill
        b43.align_ffill = align_ffill

    import numpy as np
    import pandas as pd
    from b_common import D_, tb
    from b6 import w29
    from b28 import mult_for
    from b37 import btc_frame, _liq_ret, FEE_SPOT, FEE_UM
    from b39 import r0228_w, r0234_w
    from b42 import three_asset_ret
    from b43 import r0262_weights
    from xs import panels, mom_score
    from b41 import align_ffill
    return dict(np=np, pd=pd, D_=D_, tb=tb, w29=w29, mult_for=mult_for,
                btc_frame=btc_frame, _liq_ret=_liq_ret, FEE_SPOT=FEE_SPOT,
                FEE_UM=FEE_UM, r0228_w=r0228_w, r0234_w=r0234_w,
                three_asset_ret=three_asset_ret, r0262_weights=r0262_weights,
                panels=panels, mom_score=mom_score, align_ffill=align_ffill)


A = 365
CACHE = WORK / "_r3_wf.pkl"


def r3_target_weights(K):
    if CACHE.exists():
        return K["pd"].read_pickle(CACHE)
    np, pd, panels, mom_score = K["np"], K["pd"], K["panels"], K["mom_score"]
    P = panels()
    C, lookback, N, topliq, min_age, weekday, vt, kcap = P["close"], 28, 10, 50, 60, 6, 0.40, 1.5
    R = C.pct_change(fill_method=None)
    age = C.notna().cumsum()
    qv30 = P["qv"].rolling(30, min_periods=20).mean()
    vol30 = np.log(C).diff().rolling(30, min_periods=20).std()
    dates = C.index[(C.index >= pd.Timestamp("2020-01-01")) & (C.index.weekday == weekday)]
    W = {}
    for t in dates:
        ok = (age.loc[t] >= min_age) & C.loc[t].notna()
        liq = qv30.loc[t][ok].dropna().nlargest(topliq).index
        sc = mom_score(P, t, lookback).reindex(liq).dropna()
        if len(sc) < 2 * N:
            continue
        sc = sc.sort_values()
        lo, hi = sc.index[:N], sc.index[-N:]
        w = pd.Series(0.0, index=C.columns)
        iv = 1 / vol30.loc[t, hi]
        w[hi] = iv / iv.sum()
        iv = 1 / vol30.loc[t, lo]
        w[lo] = -iv / iv.sum()
        W[t] = w
    Wd = pd.DataFrame(W).T.reindex(C.index).ffill().fillna(0)
    base = (Wd.shift().fillna(0) * R.fillna(0)).sum(1)
    k = pd.Series(np.nan, index=C.index)
    for t in W:
        h = base.loc[:t].iloc[-60:]
        s = h.std() * np.sqrt(A)
        k[t] = np.clip(vt / s, 0, kcap) if len(h) >= 60 and s > 0 else 1.0
    k = k.ffill().fillna(0)
    Wf = Wd.mul(k, axis=0)
    Wf.to_pickle(CACHE)
    return Wf


def r0152_positions(K, Wf):
    pd = K["pd"]
    D = K["D_"]()
    c = D["BTC"].close.astype(float)
    m = K["mult_for"]("R0152", c)
    ww = (K["w29"](c) * m.reindex(c.index).fillna(1.0)).fillna(0.0)
    W = Wf.reindex(c.index).fillna(0.0)
    w_btc_xs = W["BTCUSDT"] if "BTCUSDT" in W.columns else pd.Series(0.0, index=c.index)
    w_eth_xs = W["ETHUSDT"] if "ETHUSDT" in W.columns else pd.Series(0.0, index=c.index)
    drop = [x for x in ("BTCUSDT", "ETHUSDT") if x in W.columns]
    Wxs = W.drop(columns=drop) * 0.2
    w_btc = 0.8 * ww + 0.2 * w_btc_xs.reindex(c.index).fillna(0)
    w_eth = 0.2 * w_eth_xs.reindex(c.index).fillna(0)
    w_gold = pd.Series(0.0, index=c.index)
    return w_btc, w_eth, w_gold, Wxs, ww


def r0266_positions(K):
    D = K["D_"]()
    c = D["BTC"].close.astype(float)
    e = D["ETH"].close.astype(float).reindex(c.index)
    g = D["gold"].reindex(c.index)
    wb0, we0, wg0 = K["r0262_weights"](c, e, g)
    fi = K["align_ffill"]("data/dfii10_fred.csv", "observation_date", "DFII10", c.index)
    smf = fi.rolling(21, min_periods=21).mean()
    w253 = ((fi < smf) & smf.notna()).astype(float)
    return (wb0 + w253) / 2, we0 / 2, wg0 / 2


def r0279_positions(K):
    wb, we, wg = r0266_positions(K)
    w34, _ = K["r0234_w"]()
    w34 = w34.reindex(wb.index).fillna(0)
    return (wb + w34) / 2, we / 2, wg / 2


def r0228_positions(K):
    pd = K["pd"]
    w, _ = K["r0228_w"]()
    z = pd.Series(0.0, index=w.index)
    return w.fillna(0), z, z


def combine(K, alphas, members, idx):
    pd = K["pd"]
    wb = pd.Series(0.0, index=idx)
    we = pd.Series(0.0, index=idx)
    wg = pd.Series(0.0, index=idx)
    for a, (b, e, g) in zip(alphas, members):
        if not isinstance(a, pd.Series):
            a = pd.Series(float(a), index=idx)
        a = a.reindex(idx).fillna(0)
        wb = wb + a * b.reindex(idx).fillna(0)
        we = we + a * e.reindex(idx).fillna(0)
        wg = wg + a * g.reindex(idx).fillna(0)
    return wb, we, wg


def portfolio_ret(K, wb, we, wg, Wxs, fm=1.0, xs_alpha=None, xs_tab=None, capture=None):
    np, pd = K["np"], K["pd"]
    D = K["D_"]()
    c, h, l, f = K["btc_frame"]()
    e = D["ETH"].close.astype(float).reindex(c.index)
    g = D["gold"].reindex(c.index)
    idx = c.index
    wb = wb.reindex(idx).fillna(0)
    we = we.reindex(idx).fillna(0)
    wg = wg.reindex(idx).fillna(0)
    rb = c.pct_change().fillna(0)
    re_ = e.pct_change().fillna(0)
    rg = g.pct_change().fillna(0)
    if xs_tab is not None:
        raw_xs = xs_tab["raw_xs"].reindex(idx).fillna(0)
        turn_xs = xs_tab["turn_xs"].reindex(idx).fillna(0)
        fund_xs = xs_tab["fund_xs"].reindex(idx).fillna(0)
    elif Wxs is not None and len(Wxs.columns):
        P = K["panels"]()
        if xs_alpha is None:
            xs_alpha = pd.Series(1.0, index=idx)
        if not isinstance(xs_alpha, pd.Series):
            xs_alpha = pd.Series(float(xs_alpha), index=idx)
        xa = xs_alpha.reindex(idx).fillna(0)
        cols = Wxs.columns
        Wx = Wxs.reindex(idx).fillna(0).mul(xa, axis=0)
        Rx = P["close"].reindex(columns=cols).pct_change(fill_method=None).reindex(idx).fillna(0)
        Fx = P["fund"].reindex(columns=cols).reindex(idx).fillna(0)
        Wxh = Wx.shift().fillna(0)
        valid = P["close"].reindex(index=idx, columns=cols).notna()
        Wxh = Wxh.where(valid, 0.0)
        raw_xs = (Wxh * Rx.fillna(0)).sum(axis=1)
        turn_xs = Wx.diff().abs().fillna(0).sum(axis=1)
        fund_xs = (Wxh * Fx.fillna(0)).sum(axis=1)
        pc = P["close"].reindex(columns=cols).shift().reindex(idx)
        Lx = P["low"].reindex(index=idx, columns=cols)
        Hx = P["high"].reindex(index=idx, columns=cols)
        th = 1 / Wxh.abs().replace(0, np.inf) - 0.005
        adv = np.where(Wxh > 0, Lx / pc - 1, np.where(Wxh < 0, -(Hx / pc - 1), 0))
        liq = (Wxh != 0) & (adv <= -th)
        extra = ((-Wxh.abs()) - Wxh * Rx.fillna(0)).where(liq, 0).sum(axis=1)
        raw_xs = raw_xs + extra
    else:
        raw_xs = pd.Series(0.0, index=idx)
        turn_xs = pd.Series(0.0, index=idx)
        fund_xs = pd.Series(0.0, index=idx)
    if capture is not None:
        capture.update(raw_xs=raw_xs, turn_xs=turn_xs, fund_xs=fund_xs)
    whb, whe, whg = wb.shift().fillna(0), we.shift().fillna(0), wg.shift().fillna(0)
    turn_s = wb.diff().abs().fillna(0) + we.diff().abs().fillna(0) + wg.diff().abs().fillna(0)
    raw = whb * rb + whe * re_ + whg * rg
    fr = f.reindex(idx)
    fr = fr.where(fr.notna(), 0.10 / A)
    fund = (whb - 1).clip(lower=0) * fr + fund_xs
    ret = (raw + raw_xs - turn_s.shift().fillna(0) * K["FEE_SPOT"] * fm
           - turn_xs.shift().fillna(0) * K["FEE_UM"] * fm)
    ret = ret - (fund.clip(lower=0) * fm + fund.clip(upper=0))
    ret_b, _ = K["_liq_ret"](whb * rb, whb, l.reindex(idx), h.reindex(idx), c.shift())
    eh = D["ETH"].high.astype(float).reindex(idx)
    el = D["ETH"].low.astype(float).reindex(idx)
    ret_e, _ = K["_liq_ret"](whe * re_, whe, el, eh, e.shift())
    ret = ret - whb * rb - whe * re_ + ret_b + ret_e
    ret = ret.where(~(ret <= -1), -1.0)
    long_g = (wb.clip(lower=0) + we.clip(lower=0) + wg.clip(lower=0)).clip(upper=1)
    cash = (1 - long_g).clip(lower=0)
    y = K["tb"]().reindex(idx).ffill().fillna(0)
    ret = ret + cash.shift().fillna(0) * y
    return ret.fillna(0)


def invvol_alphas(K, rets, idx, lb=60):
    pd = K["pd"]
    df = pd.concat(rets, axis=1).reindex(idx)
    sig = df.rolling(lb, min_periods=lb).std()
    inv = 1 / sig.replace(0, K["np"].nan)
    a = inv.div(inv.sum(axis=1), axis=0)
    return [a.iloc[:, i].fillna(1.0 / df.shape[1]) for i in range(a.shape[1])]


def build_ensemble(nm, K=None, tab=None, wf=None):
    K = K or _ens_kit()
    D = K["D_"]()
    idx = D["BTC"].close.index
    if tab is None:
        Wf = r3_target_weights(K)
        live = Wf.index[Wf.abs().sum(1) > 0]
        Wxs = None
    else:
        if wf is None:
            sys.exit(f"{nm}: sleeve table found but wf.csv is missing")
        lv = wf["live"] if "live" in wf.columns else None
        Wf = wf.drop(columns=[c for c in ("live",) if c in wf.columns])
        Wf = Wf.rename(columns={"w_btcx": "BTCUSDT", "w_ethx": "ETHUSDT"})
        Wf = Wf.reindex(idx.union(Wf.index)).ffill().reindex(idx).fillna(0.0)
        if lv is None:
            live = Wf.index[Wf.abs().sum(1) > 0]
        else:
            # never extend past the table: the sleeve has no weights after its end
            live = lv.index[(lv.fillna(0).astype(bool)) & lv.index.isin(idx)]
        Wxs = None
    p152 = r0152_positions(K, Wf)
    Wxs = p152[3] if tab is None else None
    p266 = r0266_positions(K)
    p279 = r0279_positions(K)
    if nm == "R0285":
        mems = [p152[:3], p266]
        alphas = [0.5, 0.5]
        xs_alpha = 0.5
    elif nm == "R0284":
        p228 = r0228_positions(K)
        mems = [p152[:3], p266, p279, p228]
        alphas = [1 / 4] * 4
        xs_alpha = 1 / 4
    elif nm == "R0283":
        mems = [p152[:3], p266, p279]
        alphas = [1 / 3] * 3
        xs_alpha = 1 / 3
    elif nm == "R0286":
        mems = [p152[:3], p266, p279]
        rc = D["BTC"].close.astype(float).pct_change().fillna(0)
        re_ = D["ETH"].close.astype(float).reindex(rc.index).pct_change().fillna(0)
        rg = D["gold"].reindex(rc.index).pct_change().fillna(0)
        r152 = portfolio_ret(K, *p152[:3], Wxs, 1.0, xs_alpha=1.0)
        r266 = K["three_asset_ret"](*p266, rc, re_, rg, 1.0)
        r279 = K["three_asset_ret"](*p279, rc, re_, rg, 1.0)
        alphas = invvol_alphas(K, [r152, r266, r279], idx, 60)
        xs_alpha = alphas[0]
    else:
        raise KeyError(nm)
    wb, we, wg = combine(K, alphas, mems, idx)
    r = portfolio_ret(K, wb, we, wg, Wxs, 1.0, xs_alpha=xs_alpha, xs_tab=tab)
    target = (wb + we + wg).reindex(idx)
    if tab is not None:
        sleeve = tab["gross"].reindex(idx).fillna(0.0)
    else:
        sleeve = Wxs.reindex(idx).fillna(0).mul(
            xs_alpha if hasattr(xs_alpha, "reindex") else float(xs_alpha), axis=0).abs().sum(axis=1)
    w_end = min(D["BTC"].close.index[-1], live[-1]) if len(live) else D["BTC"].close.index[-1]
    return dict(kind="ensemble", name=nm, c=D["BTC"].close, r=r, target=target,
                base=target, gate=None, gA=None, gB=None, sleeve=sleeve, w_end=w_end)


def build(nm, sleeve=True, tab=None, wf=None):
    if nm in ENSEMBLE:
        return build_ensemble(nm, tab=tab, wf=wf)
    return build_single(nm, sleeve=sleeve)


def main():
    ap = argparse.ArgumentParser(description="coin strategy: recent weights + equity/MDD chart")
    ap.add_argument("-s", "--strategy", nargs="+", default=DEFAULT, choices=SUPPORTED)
    ap.add_argument("-n", "--days", type=int, default=30, help="recent rows to print (default 30)")
    ap.add_argument("--since", default="2020-04-13", help="equity window start (default DEV34 start)")
    ap.add_argument("-o", "--out", default=None, help="chart PNG path")
    ap.add_argument("--csv", default=None, help="weights CSV path")
    ap.add_argument("--core-only", action="store_true",
                    help="drop the 20%% cross-section sleeve from R0152 (not R0152 as graded)")
    ap.add_argument("--doctor", action="store_true",
                    help="print eight lines about the environment and exit")
    ap.add_argument("--sleeve", default="auto", choices=("auto", "panel", "table", "off"),
                    help="cross-section sleeve source: auto=UM panel if present else table, "
                         "panel=data/um, table=precomputed CSVs, off=no sleeve")
    ap.add_argument("--quiet", action="store_true", help="skip the console table")
    a = ap.parse_args()

    if a.doctor:
        doctor()
        return
    names = list(dict.fromkeys(a.strategy))
    panel_ok = (RAW / "um" / "kl").is_dir()
    off = a.core_only or a.sleeve == "off"
    tabs = load_sleeve_tables() if (not off and a.sleeve in ("auto", "table")) else None
    use_tab = a.sleeve == "table" or (a.sleeve == "auto" and tabs is not None and not panel_ok)
    if use_tab and tabs is None:
        sys.exit("no precomputed sleeve tables; looked in "
                 + ", ".join(str(d) for d in SLEEVE_DIRS)
                 + "\nRun sleeve_snapshot.py once with the UM panel, or pass --sleeve panel.")
    if a.sleeve == "panel" and not panel_ok:
        sys.exit(f"cross-section sleeve data missing under {RAW / 'um'}.\n"
                 "Run fetch_um.py, or pass --sleeve table / --core-only.")
    need_sleeve = not off and any(n in ("R0152", "R0192") or n in ENSEMBLE for n in names)
    if need_sleeve and not panel_ok and not use_tab:
        sys.exit(f"cross-section sleeve data missing under {RAW / 'um'}.\n"
                 "Run fetch_um.py, or pass --core-only to drop the sleeve "
                 "(not R0152 as graded).")
    if use_tab:
        bad = [n for n in names if n in ENSEMBLE and n not in TAB_ENSEMBLE]
        if bad:
            sys.exit(f"sleeve tables cover {', '.join(TAB_ENSEMBLE)}; "
                     f"{', '.join(bad)} needs the UM panel (--sleeve panel).")
    # resolve user paths before the cwd moves to the scratch dir
    if a.out:
        a.out = str(Path(a.out).expanduser().resolve())
    if a.csv:
        a.csv = str(Path(a.csv).expanduser().resolve())
    os.chdir(build_shim())
    sys.path.insert(0, str(CODE))
    if any(n in ENSEMBLE for n in names):
        os.environ.setdefault("MPLBACKEND", "Agg")

    import numpy as np
    import pandas as pd
    from r0001 import met

    K = _ens_kit() if any(n in ENSEMBLE for n in names) else None
    tab = wf = None
    if use_tab:
        install_r3(tabs)
        tab = tabs["ens"].get(TAB_ENSEMBLE["R0285"])
        wf = tabs["wf"]
    built = [build(n, sleeve=not off, tab=tab, wf=wf) for n in names]
    for x in built:
        x["held"] = x["target"].shift(1)

    # common equity window: all series end where the shortest one ends
    ends = []
    for x in built:
        r = x["r"].loc[pd.Timestamp(a.since):].dropna()
        ends.append(r.index[-1])
    end = min(ends)
    tag_common = "" if len({e for e in ends}) == 1 else f"  aligned to {end.date()}"

    stats = {}
    for x in built:
        r = x["r"].loc[pd.Timestamp(a.since):end].dropna()
        c = x["c"].reindex(r.index)
        b = c.pct_change().fillna(0)
        eq = (1 + r).cumprod()
        eb = (1 + b).cumprod()
        stats[x["name"]] = dict(r=r, eq=eq, s=met(r), sb=met(b), eq_all=eq, dd=eq / eq.cummax() - 1,
                                b=b, eb=eb, ddb=eb / eb.cummax() - 1)
    x0 = built[0]
    last_c = max(x["c"].index[-1] for x in built)
    stale = (pd.Timestamp.now().normalize() - last_c).days

    w_dates = "  ".join(f"{x['name']} {x['w_end'].date()}" for x in built)
    if use_tab:
        src = f"precomputed sleeve table {tabs['end'].date()}"
    elif off:
        src = "sleeve off"
    else:
        src = "UM panel"
    print(f"{' '.join(names)}  close {last_c.date()} ({stale}d old)  equity to {end.date()}{tag_common}")
    print(f"sleeve: {src}")
    print(f"weights to: {w_dates}")
    if not a.quiet:
        print()
        print(f"{'strategy':8} {'base':>6} {'gate':>5} {'target':>7} {'held':>7} {'move':>7} {'cash':>6}"
              f" {'CAGR%':>7} {'MDD%':>7} {'Calmar':>6} {'Sharpe':>6} {'equity':>8}")
    for x in built:
        t = x["w_end"]
        tgt = float(x["target"].loc[t])
        prev = float(x["held"].loc[t]) if pd.notna(x["held"].loc[t]) else 0.0
        st = stats[x["name"]]
        gate = f"{float(x['gate'].loc[t]):5.2f}" if x["gate"] is not None else f"{'-':>5}"
        base = f"{float(x['base'].loc[t]):6.3f}" if x["base"] is not None else f"{'-':>6}"
        print(f"{x['name']:8} {base} {gate} {tgt:7.4f} {prev:7.4f} {tgt - prev:+7.4f}"
              f" {max(0.0, 1 - min(tgt, 1.0)):6.3f} {st['s']['cagr'] * 100:7.2f}"
              f" {st['s']['mdd'] * 100:7.2f} {st['s']['calmar']:6.2f} {st['s']['sharpe']:6.2f}"
              f" {float(st['eq'].iloc[-1]):8.4f}")
    st0 = stats[x0["name"]]
    print(f"{'BTC':8} {'':6} {'':5} {'':7} {'':7} {'':7} {'':6} {st0['sb']['cagr'] * 100:7.2f}"
          f" {st0['sb']['mdd'] * 100:7.2f} {st0['sb']['calmar']:6.2f} {st0['sb']['sharpe']:6.2f}"
          f" {float(st0['eb'].iloc[-1]):8.4f}   buy&hold")
    for x in built:
        g = []
        if x["gA"] is not None:
            ta = x["c"].index[-1]
            g.append(f"diff {'on' if x['gA'].loc[ta] else 'off'}")
        if x["gB"] is not None:
            ta = x["c"].index[-1]
            g.append(f"gold {'on' if x['gB'].loc[ta] else 'off'}")
        if g:
            print(f"         {x['name']} gates: {', '.join(g)}")

    # recent weight rows
    w_last = min(x["w_end"] for x in built)
    first = w_last - pd.Timedelta(days=a.days - 1)
    grid = [t for t in x0["c"].index if first <= t <= w_last]
    rows = []
    for t in grid:
        row = {"date": str(t.date()), "close": round(float(x0["c"].loc[t]), 2)}
        for x in built:
            v = x["target"].loc[t] if t in x["target"].index else np.nan
            row[x["name"]] = round(float(v), 4) if pd.notna(v) else None
        rows.append(row)
    if not a.quiet:
        print()
        head = f"{'date':10} {'close':>9}" + "".join(f" {n:>7}" for n in names)
        print(head)
        for row in rows:
            cells = "".join(
                (f" {row[n]:7.3f}" if row[n] is not None else f" {'-':>7}") for n in names)
            print(f"{row['date']:10} {row['close']:9.0f}{cells}")

    WORK.mkdir(parents=True, exist_ok=True)
    tag = "_".join(names) + ("_core" if a.core_only else "")
    csv_path = Path(a.csv) if a.csv else WORK / f"weights_{tag}.csv"
    out = Path(a.out) if a.out else WORK / (
        f"daily_{tag}.png" if len(names) == 1 else "daily_compare.png")
    pd.DataFrame(rows).to_csv(csv_path, index=False)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.family"] = ["DejaVu Sans"]

    if len(names) == 1:
        x = x0
        st = stats[x["name"]]
        s, sb, eq, eqb, dd, ddb = st["s"], st["sb"], st["eq"], st["eb"], st["dd"], st["ddb"]
        fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(11, 8), sharex=True,
                                            gridspec_kw=dict(height_ratios=[2.4, 1.0, 0.85], hspace=0.08))
        ax1.plot(eq.index, eq.values, lw=1.8, color="#1f77b4",
                 label=f"{x['name']}  CAGR {s['cagr'] * 100:.1f}%  MDD {s['mdd'] * 100:.1f}%  "
                       f"Calmar {s['calmar']:.2f}")
        ax1.plot(eqb.index, eqb.values, lw=1.1, color="#999999",
                 label=f"BTC buy&hold  CAGR {sb['cagr'] * 100:.1f}%  MDD {sb['mdd'] * 100:.1f}%  "
                       f"Calmar {sb['calmar']:.2f}")
        ax1.set_yscale("log")
        ax1.set_ylabel("equity (x, log)")
        ax1.legend(loc="upper left", fontsize=8, frameon=False)
        ax1.grid(alpha=0.25, lw=0.5)
        ax2.plot(dd.index, dd.values * 100, lw=1.2, color="#1f77b4")
        ax2.fill_between(dd.index, dd.values * 100, 0, color="#1f77b4", alpha=0.18)
        ax2.plot(ddb.index, ddb.values * 100, lw=0.9, color="#999999")
        ax2.fill_between(ddb.index, ddb.values * 100, 0, color="#999999", alpha=0.12)
        k = int(np.argmin(dd.values))
        ax2.annotate(f"MDD {s['mdd'] * 100:.1f}% {dd.index[k].date()}",
                     (dd.index[k], dd.iloc[k] * 100), xytext=(6, -12),
                     textcoords="offset points", fontsize=8, color="#1f77b4")
        ax2.set_ylabel("drawdown (%)")
        ax2.grid(alpha=0.25, lw=0.5)
        wt = x["target"].loc[pd.Timestamp(a.since):]
        ax3.plot(wt.index, wt.values, lw=1.0, color="#2ca02c")
        ax3.axhline(1.0, color="k", lw=0.5, ls="--")
        ax3.fill_between(wt.index, wt.values, 0, color="#2ca02c", alpha=0.12)
        ax3.set_ylabel("target weight")
        ax3.set_ylim(0, max(1.6, float(wt.max()) * 1.05))
        ax3.annotate(f"{float(x['target'].loc[last_c]) * 100:.1f}%", (wt.index[-1], float(x["target"].loc[last_c])),
                     xytext=(-34, 4), textcoords="offset points", fontsize=8, color="#2ca02c")
        ax3.grid(alpha=0.25, lw=0.5)
        shade = last_c - pd.Timedelta(days=a.days - 1)
        for ax in (ax1, ax2, ax3):
            ax.axvspan(shade, last_c + pd.Timedelta(days=1), color="#ff9f1c", alpha=0.10, lw=0)
            ax.axvline(pd.Timestamp("2023-01-01"), color="k", lw=0.6, ls=":")
        suffix = " (core only)" if a.core_only else ""
        tgt = float(x["target"].loc[last_c])
        ax1.set_title(f"{x['name']}{suffix}  target {tgt * 100:.1f}%  weights {last_c.date()}  "
                      f"equity {end.date()}  shaded last {a.days}d  dotted out-of-sample start",
                      fontsize=10, loc="left")
    else:
        fig = plt.figure(figsize=(12, 9.5))
        gs = fig.add_gridspec(3, 1, height_ratios=[2.6, 1.0, 1.05], hspace=0.14)
        ax1 = fig.add_subplot(gs[0])
        ax2 = fig.add_subplot(gs[1], sharex=ax1)
        ax3 = fig.add_subplot(gs[2])          # own x range: weights only, last 365d
        for x in built:
            st = stats[x["name"]]
            s = st["s"]
            ax1.plot(st["eq"].index, st["eq"].values, lw=1.8, color=COLOR.get(x["name"]),
                     label=f"{x['name']}  CAGR {s['cagr'] * 100:.1f}%  MDD {s['mdd'] * 100:.1f}%  "
                           f"Calmar {s['calmar']:.2f}  Sharpe {s['sharpe']:.2f}")
        st0b = stats[built[0]["name"]]
        ax1.plot(st0b["eb"].index, st0b["eb"].values, lw=1.1, color="#999999",
                 label=f"BTC buy&hold  CAGR {st0b['sb']['cagr'] * 100:.1f}%  "
                       f"MDD {st0b['sb']['mdd'] * 100:.1f}%  Calmar {st0b['sb']['calmar']:.2f}")
        ax1.set_yscale("log")
        ax1.set_ylabel("equity (x, log)")
        ax1.legend(loc="upper left", fontsize=8, frameon=False)
        ax1.grid(alpha=0.25, lw=0.5)
        for x in built:
            st = stats[x["name"]]
            ax2.plot(st["dd"].index, st["dd"].values * 100, lw=1.0, alpha=0.95,
                     color=COLOR.get(x["name"]), label=x["name"])
        ax2.plot(st0b["ddb"].index, st0b["ddb"].values * 100, lw=0.8, color="#999999", label="BTC")
        ax2.set_ylabel("drawdown (%)")
        ax2.legend(loc="lower left", fontsize=7, ncol=5, frameon=False)
        ax2.grid(alpha=0.25, lw=0.5)
        w_from = max(pd.Timestamp(a.since), w_last - pd.Timedelta(days=365))
        for x in built:
            wt = x["target"].loc[w_from:w_last]
            ax3.plot(wt.index, wt.values, lw=1.1, drawstyle="steps-post",
                     color=COLOR.get(x["name"]), label=x["name"])
        ax3.axhline(1.0, color="k", lw=0.5, ls="--")
        ax3.set_ylabel("weight, 365d")
        top = max(1.2, max(float(x["target"].loc[w_from:w_last].max()) for x in built) * 1.08)
        ax3.set_ylim(0, top)
        ax3.legend(loc="upper left", fontsize=7, ncol=5, frameon=False)
        ax3.grid(alpha=0.25, lw=0.5)
        shade = last_c - pd.Timedelta(days=a.days - 1)
        for ax in (ax1, ax2):
            ax.axvspan(shade, last_c + pd.Timedelta(days=1), color="#ff9f1c", alpha=0.10, lw=0)
            ax.axvline(pd.Timestamp("2023-01-01"), color="k", lw=0.6, ls=":")
        ax3.axvspan(w_last - pd.Timedelta(days=a.days - 1), w_last, color="#ff9f1c",
                    alpha=0.10, lw=0)
        tgt_s = "  ".join(
            f"{x['name']} {float(x['target'].loc[x['w_end']]) * 100:.0f}%" for x in built)
        for ax in (ax1, ax2, ax3):
            ax.margins(x=0.01)
        ax1.set_title(f"{' vs '.join(names)}   weights {last_c.date()}  equity {end.date()}{tag_common}\n"
                      f"{tgt_s}   shaded last {a.days}d   dotted out-of-sample start",
                      fontsize=10, loc="left")
    fig.savefig(out, dpi=130, bbox_inches="tight")
    print(f"\nchart {out}")
    print(f"csv   {csv_path}")


if __name__ == "__main__":
    main()
