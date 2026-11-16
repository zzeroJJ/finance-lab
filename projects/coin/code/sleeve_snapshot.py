#!/usr/bin/env python3
"""Precompute the cross-section sleeve tables that daily.py can run without.

The sleeve needs the UM panel (~160MB, 1040 symbols). The panel does not travel
with the delivery package, so this script freezes the part the strategies use:

  r3_ret.csv   backtest(panels(), mom_score).ret  -> what b5.r3 returns for
               R0152/R0131/R0192 (the 20% sleeve inside mix34)
  wf.csv       weekly sleeve weights on BTCUSDT/ETHUSDT -> R0152's 0.2*btc part
               and the "live" date the ensemble weights stop at
  ens_a100.csv sleeve components at full size (portfolio_ret, xs_alpha=1.0)
  ens_a050.csv the same at half size (R0285, xs_alpha=0.5)

Each stage runs in its own process: one panel pass at a time fits the 2GB
cgroup limit, three in one process does not.

Usage (inside the clone, UM panel present):
    python projects/coin/code/sleeve_snapshot.py            # all three stages
    python projects/coin/code/sleeve_snapshot.py r3|wf|ens  # one stage
"""
import gc
import os
import subprocess
import sys
from pathlib import Path

import daily


def setup(out):
    os.chdir(daily.build_shim())
    sys.path.insert(0, str(daily.CODE))
    out.mkdir(parents=True, exist_ok=True)
    return out


def stage_r3(out):
    import pandas as pd
    from xs import backtest, mom_score, panels

    P = panels()
    print(f"panel {P['close'].shape[0]} days x {P['close'].shape[1]} symbols")
    T = backtest(P, mom_score, fund_mult=1.0)[["ret", "gross", "net", "turn", "fund"]]
    T.index.name = "date"
    T.to_csv(out / "r3_ret.csv")
    print(f"r3_ret.csv {len(T)} rows  {T.index[0].date()}..{T.index[-1].date()}")
    del P, T
    gc.collect()


def stage_wf(out):
    import pandas as pd

    K = daily._ens_kit()
    Wf = daily.r3_target_weights(K)
    wf = pd.DataFrame({"w_btcx": Wf["BTCUSDT"], "w_ethx": Wf["ETHUSDT"]})
    wf["live"] = (Wf.abs().sum(1) > 0).astype(int)
    wf.index.name = "date"
    wf.to_csv(out / "wf.csv")
    live = Wf.index[Wf.abs().sum(1) > 0]
    print(f"wf.csv {len(wf)} rows  sleeve live {live[0].date()}..{live[-1].date()}")
    del Wf, wf
    gc.collect()


def stage_ens(out):
    import pandas as pd

    K = daily._ens_kit()
    idx = K["D_"]()["BTC"].close.index
    Wf = daily.r3_target_weights(K)
    p152 = daily.r0152_positions(K, Wf)
    Wxs = p152[3]
    p266 = daily.r0266_positions(K)
    wb, we, wg = daily.combine(K, [0.5, 0.5], [p152[:3], p266], idx)
    for alpha, tag in ((1.0, "a100"), (0.5, "a050")):
        cap = {}
        r = daily.portfolio_ret(K, wb, we, wg, Wxs, 1.0, xs_alpha=alpha, capture=cap)
        g = Wxs.reindex(idx).fillna(0).mul(alpha, axis=0).abs().sum(axis=1)
        t = pd.DataFrame(dict(raw_xs=cap["raw_xs"], turn_xs=cap["turn_xs"],
                              fund_xs=cap["fund_xs"], gross=g))
        t.index.name = "date"
        t.to_csv(out / f"ens_{tag}.csv")
        print(f"ens_{tag}.csv {len(t)} rows  equity {float((1 + r).prod()):.4f}")


STAGES = dict(r3=stage_r3, wf=stage_wf, ens=stage_ens)


def main():
    args = [a for a in sys.argv[1:]]
    stage = args[0] if args and args[0] in STAGES else "all"
    rest = args[1:] if stage != "all" else args
    out = Path(rest[0]).resolve() if rest else daily.CODE / "sleeve"
    if stage != "all":
        setup(out)
        STAGES[stage](out)
        return
    for nm in STAGES:
        rc = subprocess.call([sys.executable, __file__, nm, str(out)])
        if rc != 0:
            sys.exit(f"stage {nm} failed with {rc}")
    for p in sorted(out.glob("*.csv")):
        print(f"{p.name:14} {p.stat().st_size:7} bytes")


if __name__ == "__main__":
    main()
