#!/usr/bin/env python3
"""Daily position weights + equity/drawdown chart for a coin strategy.

One command: recent target weights, equity, drawdown, and a PNG chart.

  python tools/coin/daily.py                      # R0152, last 30 rows
  python tools/coin/daily.py -n 60 -o /tmp/x.png  # 60 rows, custom chart path
  python tools/coin/daily.py -s R0131             # the fallback strategy

Supported now: R0152 (BTC core with difficulty + gold gates) and R0131
(difficulty gate only). Both share the base weight: 0.5/vol30 capped at 1.5,
times the share of five SMAs (130..170) the close sits above, rebalanced on a
0.2 band. R0152 gets a 20% cross-section sleeve from the UM panels.

Two dates matter and the run prints both: weights are computable to the last
BTC close, equity to the last cross-section return. If they differ the sleeve
data is stale and the tool says so instead of pretending.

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

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / ".cache" / "daily"
RAW = ROOT / "data" / "raw"
CODE = ROOT / "projects" / "coin" / "code"
SUPPORTED = ("R0152", "R0131")
SKIP = {"panels.pkl"}


def _link(dst, src):
    if dst.is_symlink() and os.readlink(dst) == str(src):
        return
    if dst.is_symlink() or dst.exists():
        dst.unlink()
    dst.symlink_to(src)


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


def build(nm, sleeve=True):
    """Return close, strategy returns, target weight, base weight, gate flags."""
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
    else:
        import b26

        r, m = b26.r52g()
        gB = None
    gA = gate_rising(chain("data/btc_difficulty.csv", 1), 7).reindex(i).fillna(False).astype(bool)
    return dict(c=c, r=r, m=m.reindex(i).fillna(1.0), base=w29(c), gA=gA, gB=gB)


def main():
    ap = argparse.ArgumentParser(description="coin strategy: recent weights + equity/MDD chart")
    ap.add_argument("-s", "--strategy", default="R0152", choices=SUPPORTED)
    ap.add_argument("-n", "--days", type=int, default=30, help="recent rows to print (default 30)")
    ap.add_argument("--since", default="2020-04-13", help="equity window start (default DEV34 start)")
    ap.add_argument("-o", "--out", default=None, help="chart PNG path")
    ap.add_argument("--csv", default=None, help="weights CSV path")
    ap.add_argument("--core-only", action="store_true",
                    help="drop the 20%% cross-section sleeve (runs to the last close; not R0152 as graded)")
    ap.add_argument("--quiet", action="store_true", help="skip the console table")
    a = ap.parse_args()

    os.chdir(build_shim())
    sys.path.insert(0, str(CODE))

    import numpy as np
    import pandas as pd
    from r0001 import met

    x = build(a.strategy, sleeve=not a.core_only)
    c, r, m, base = x["c"], x["r"], x["m"], x["base"]
    target = base * m
    held = target.shift(1)

    r = r.loc[pd.Timestamp(a.since):].dropna()
    b = c.pct_change().fillna(0).reindex(r.index)
    eq, eqb = (1 + r).cumprod(), (1 + b).cumprod()
    dd, ddb = eq / eq.cummax() - 1, eqb / eqb.cummax() - 1
    s, sb = met(r), met(b)
    last_c, last_r = c.index[-1], r.index[-1]
    gap = (last_c - last_r).days
    stale = (pd.Timestamp.now().normalize() - last_c).days

    tgt = float(target.loc[last_c])
    prev = float(held.loc[last_c]) if pd.notna(held.loc[last_c]) else 0.0
    gate_desc = f"diff {'on' if x['gA'].loc[last_c] else 'off'}"
    if x["gB"] is not None:
        gate_desc += f", gold {'on' if x['gB'].loc[last_c] else 'off'}"

    print(f"{a.strategy}  close {last_c.date()} ({stale}d old)  weights to {last_c.date()}  "
          f"equity to {last_r.date()}" + (f"  SLEEVE STALE {gap}d" if gap > 1 else ""))
    print(f"base {float(base.loc[last_c]):.4f}  gate {float(m.loc[last_c]):.2f} ({gate_desc})"
          f"  target {tgt:.4f}  held {prev:.4f}  move {tgt - prev:+.4f}  cash {max(0.0, 1 - min(tgt, 1.0)):.4f}")
    print(f"strategy  CAGR {s['cagr'] * 100:+.2f}%  MDD {s['mdd'] * 100:+.2f}%  Calmar {s['calmar']:.2f}"
          f"  Sharpe {s['sharpe']:.2f}  equity {float(eq.loc[last_r]):.4f}")
    print(f"BTC       CAGR {sb['cagr'] * 100:+.2f}%  MDD {sb['mdd'] * 100:+.2f}%  Calmar {sb['calmar']:.2f}"
          f"  Sharpe {sb['sharpe']:.2f}  equity {float(eqb.loc[last_r]):.4f}")

    rows = []
    for t in target.loc[last_c - pd.Timedelta(days=a.days - 1):].index:
        live = t in r.index
        rows.append(dict(
            date=str(t.date()), close=round(float(c.loc[t]), 2),
            base=round(float(base.loc[t]), 4), gate=round(float(m.loc[t]), 2),
            target=round(float(target.loc[t]), 4),
            held=round(float(held.loc[t]), 4) if pd.notna(held.loc[t]) else 0.0,
            ret=round(float(r.loc[t]) * 100, 3) if live else None,
            equity=round(float(eq.loc[t]), 4) if live else None,
            dd=round(float(dd.loc[t]) * 100, 3) if live else None))
    if not a.quiet:
        print()
        print(f"{'date':10} {'close':>9} {'base':>6} {'gate':>5} {'target':>7} {'held':>7}"
              f" {'ret%':>7} {'equity':>8} {'dd%':>7}")
        for z in rows:
            ret = f"{z['ret']:7.3f}" if z["ret"] is not None else f"{'-':>7}"
            e = f"{z['equity']:8.4f}" if z["equity"] is not None else f"{'-':>8}"
            d = f"{z['dd']:7.3f}" if z["dd"] is not None else f"{'-':>7}"
            print(f"{z['date']:10} {z['close']:9.0f} {z['base']:6.3f} {z['gate']:5.2f}"
                  f" {z['target']:7.3f} {z['held']:7.3f} {ret} {e} {d}")

    WORK.mkdir(parents=True, exist_ok=True)
    tag = a.strategy + ("_core" if a.core_only else "")
    suffix = " (core only)" if a.core_only else ""
    csv_path = Path(a.csv) if a.csv else WORK / f"weights_{tag}.csv"
    out = Path(a.out) if a.out else WORK / f"daily_{tag}.png"
    pd.DataFrame(rows).to_csv(csv_path, index=False)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(11, 8), sharex=True,
                                        gridspec_kw=dict(height_ratios=[2.4, 1.0, 0.85], hspace=0.08))
    ax1.plot(eq.index, eq.values, lw=1.8, color="#1f77b4",
             label=f"{a.strategy}  CAGR {s['cagr'] * 100:.1f}%  MDD {s['mdd'] * 100:.1f}%  Calmar {s['calmar']:.2f}")
    ax1.plot(eqb.index, eqb.values, lw=1.1, color="#999999",
             label=f"BTC buy&hold  CAGR {sb['cagr'] * 100:.1f}%  MDD {sb['mdd'] * 100:.1f}%  Calmar {sb['calmar']:.2f}")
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

    wt = target.loc[pd.Timestamp(a.since):]
    ax3.plot(wt.index, wt.values, lw=1.0, color="#2ca02c")
    ax3.axhline(1.0, color="k", lw=0.5, ls="--")
    ax3.fill_between(wt.index, wt.values, 0, color="#2ca02c", alpha=0.12)
    ax3.set_ylabel("target weight")
    ax3.set_ylim(0, max(1.6, float(wt.max()) * 1.05))
    ax3.annotate(f"{tgt * 100:.1f}%", (wt.index[-1], tgt), xytext=(-34, 4),
                 textcoords="offset points", fontsize=8, color="#2ca02c")
    ax3.grid(alpha=0.25, lw=0.5)

    shade = last_c - pd.Timedelta(days=a.days - 1)
    for ax in (ax1, ax2, ax3):
        ax.axvspan(shade, last_c + pd.Timedelta(days=1), color="#ff9f1c", alpha=0.10, lw=0)
        ax.axvline(pd.Timestamp("2023-01-01"), color="k", lw=0.6, ls=":")
    ax1.set_title(f"{a.strategy}{suffix}  target {tgt * 100:.1f}%  weights {last_c.date()}  "
                  f"equity {last_r.date()}  shaded last {a.days}d  dotted out-of-sample start",
                  fontsize=10, loc="left")
    fig.savefig(out, dpi=130, bbox_inches="tight")
    print(f"\nchart {out}")
    print(f"csv   {csv_path}")


if __name__ == "__main__":
    main()
