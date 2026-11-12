"""B42 R0257-R0264: preregistered tests. Run only after prereg commit."""
import json, warnings, os, shutil
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.family"] = ["Gothic A1", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

from r0001 import met, boot, sh, cal, A
from common import dsr
from b_common import D_, DEV33
from tr_hist import TR0
from b37 import btc_frame, vol_matched_btc, bh_btc, BOOT_B, BOOT_BL
from b38 import window, pack, HOLD, DEV_F, VT, CAP, FUND_LB, verdict, FEE_SPOT
from b39 import apply_spot_w, r0234_w, halloween_w
from b41 import align_ffill

def three_asset_ret(wb, we, wg, rb, re, rg, fm):
    turn = wb.diff().abs().fillna(0) + we.diff().abs().fillna(0) + wg.diff().abs().fillna(0)
    ret = (wb.shift().fillna(0) * rb + we.shift().fillna(0) * re + wg.shift().fillna(0) * rg
           - turn.shift().fillna(0) * FEE_SPOT * fm)
    return ret.fillna(0)


def main():
    bh = bh_btc()
    vm = vol_matched_btc(1.0, VT, CAP)
    D = D_()
    c, h, l, f = btc_frame()
    e = D["ETH"].close.astype(float).reindex(c.index)
    g = D["gold"].reindex(c.index)
    rc = c.pct_change().fillna(0)
    re = e.pct_change().fillna(0)
    rg = g.pct_change().fillna(0)

    w34, _ = r0234_w()
    fi = align_ffill("/workspace/coin/data/dfii10_fred.csv", "observation_date", "DFII10", c.index)
    smf = fi.rolling(21, min_periods=21).mean()
    w253 = ((fi < smf) & smf.notna()).astype(float)
    w257 = (w34.reindex(c.index).fillna(0).gt(0) & w253.gt(0)).astype(float)
    r0257, _ = apply_spot_w(w257, rc, 1.0)
    r0257_2, _ = apply_spot_w(w257, rc, 2.0)

    dtb = align_ffill("/workspace/coin/data/dtb3_fred.csv", "observation_date", "DTB3", c.index)
    # rise vs previous raw observation: use ffilled series diff; >0 cash else long if valid
    w258 = ((dtb.diff() <= 0) & dtb.notna() & dtb.shift().notna()).astype(float)
    r0258, _ = apply_spot_w(w258, rc, 1.0)
    r0258_2, _ = apply_spot_w(w258, rc, 2.0)

    rng = (h - l) / c.replace(0, np.nan)
    w259 = ((rng <= rng.shift(1)) & rng.notna() & rng.shift(1).notna()).astype(float)
    r0259, _ = apply_spot_w(w259, rc, 1.0)
    r0259_2, _ = apply_spot_w(w259, rc, 2.0)

    sma_e = e.rolling(200, min_periods=200).mean()
    sma_b = c.rolling(200, min_periods=200).mean()
    w260 = ((e > sma_e) & sma_e.notna() & (c < sma_b) & sma_b.notna()).astype(float)
    r0260, _ = apply_spot_w(w260, re, 1.0)
    r0260_2, _ = apply_spot_w(w260, re, 2.0)

    down = rc < 0
    five = down & down.shift(1) & down.shift(2) & down.shift(3) & down.shift(4)
    w261 = five.astype(float)
    r0261, _ = apply_spot_w(w261, rc, 1.0)
    r0261_2, _ = apply_spot_w(w261, rc, 2.0)

    lb = 63
    mb, me, mg = c / c.shift(lb) - 1, e / e.shift(lb) - 1, g / g.shift(lb) - 1
    mx = pd.concat([mb, me, mg], axis=1).max(axis=1)
    wb = ((mb >= me) & (mb >= mg) & (mb > 0) & mb.notna()).astype(float)
    we = ((me > mb) & (me >= mg) & (me > 0) & me.notna()).astype(float)
    wg = ((mg > mb) & (mg > me) & (mg > 0) & mg.notna()).astype(float)
    r0262 = three_asset_ret(wb, we, wg, rc, re, rg, 1.0)
    r0262_2 = three_asset_ret(wb, we, wg, rc, re, rg, 2.0)

    rawd = pd.read_csv("/workspace/coin/data/btc_difficulty.csv", header=None, names=["date", "diff"], parse_dates=["date"])
    d = rawd.set_index("date")["diff"].astype(float).sort_index()
    d = d[~d.index.duplicated(keep="last")]
    up = (d.diff() > 0).astype(float)
    up[d.diff().isna()] = np.nan
    w263 = up.reindex(up.index.union(c.index)).sort_index().ffill().reindex(c.index).fillna(0.0)
    r0263, _ = apply_spot_w(w263, rc, 1.0)
    r0263_2, _ = apply_spot_w(w263, rc, 2.0)

    # NR7: today's range is min of last 7 including today
    rn = (h - l)
    w264 = ((rn <= rn.rolling(7, min_periods=7).min()) & rn.rolling(7, min_periods=7).min().notna()).astype(float)
    r0264, _ = apply_spot_w(w264, rc, 1.0)
    r0264_2, _ = apply_spot_w(w264, rc, 2.0)

    specs = [
        ("R0257", "R0234 AND DFII10<SMA21", r0257, r0257_2, DEV_F),
        ("R0258", "DTB3 not rising -> BTC", r0258, r0258_2, DEV33),
        ("R0259", "intraday range not expanding", r0259, r0259_2, DEV33),
        ("R0260", "ETH>SMA200 and BTC<SMA200", r0260, r0260_2, DEV33),
        ("R0261", "5 down days then 1d long", r0261, r0261_2, DEV33),
        ("R0262", "best of BTC/ETH/gold 63d", r0262, r0262_2, DEV33),
        ("R0263", "difficulty up vs prior print", r0263, r0263_2, DEV33),
        ("R0264", "NR7 range squeeze", r0264, r0264_2, DEV33),
    ]

    rows, p_raw = [], []
    for rid, name, r1, r2, dev in specs:
        rd, hd = window(r1, dev), window(r1, HOLD)
        bd, bhld = window(bh, dev), window(bh, HOLD)
        vd, vh = window(vm, dev), window(vm, HOLD)
        r2d, r2h = window(r2, dev), window(r2, HOLD)
        p = float(boot(rd, bd, cal, B=BOOT_B, bl=BOOT_BL)[1]) if len(rd) > 50 and len(bd) > 50 else 1.0
        p_raw.append(p)
        rows.append({
            "id": rid, "name": name, "dev": list(dev),
            "DEV": pack(rd), "HOLD": pack(hd),
            "DEV_bh": pack(bd), "HOLD_bh": pack(bhld),
            "DEV_vm": pack(vd), "HOLD_vm": pack(vh),
            "DEV_cost2x": pack(r2d), "HOLD_cost2x": pack(r2h),
            "p_raw": p, "_rd": rd,
        })

    m = len(p_raw)
    order = np.argsort(p_raw)
    holm, prev = [None] * m, 0.0
    for rank, i in enumerate(order):
        adj = max(prev, min(1.0, p_raw[i] * (m - rank)))
        holm[i] = float(adj)
        prev = adj
    sharpes = list(TR0) + [rows[i]["DEV"]["sharpe"] if np.isfinite(rows[i]["DEV"]["sharpe"]) else 0.0 for i in range(m)]
    for i, row in enumerate(rows):
        d, bd, vd = row["DEV"], row["DEV_bh"], row["DEV_vm"]
        econ = (
            np.isfinite(d["cagr"]) and np.isfinite(bd["cagr"]) and np.isfinite(vd["cagr"])
            and d["cagr"] > bd["cagr"] and d["cagr"] > vd["cagr"]
            and abs(d["mdd"]) <= abs(bd["mdd"])
        )
        row["p_holm"] = holm[i]
        row["econ"] = bool(econ)
        row["verdict"] = verdict(econ, holm[i])
        ds = dsr(row["_rd"], sharpes)
        row["DSR"] = ds["dsr"]
        row["DSR_detail"] = ds

    notes = {
        "R0257_frac": float(w257.mean()), "R0258_frac": float(w258.mean()),
        "R0259_frac": float(w259.mean()), "R0260_frac": float(w260.mean()),
        "R0261_frac": float(w261.mean()), "R0261_events": int(w261.sum()),
        "R0262_frac_btc": float(wb.mean()), "R0262_frac_eth": float(we.mean()), "R0262_frac_gold": float(wg.mean()),
        "R0263_frac": float(w263.mean()), "R0264_frac": float(w264.mean()),
        "H1_fix": "R0234 is fund<=0 OR close>SMA200, not close<SMA200",
        "H8_replace": "NR7 instead of DXY<SMA21",
    }
    out = {"batch": "B42", "ids": [s[0] for s in specs], "TR0": 257, "n_trials_incl": 265,
           "HOLD_note": "exploratory, not for PASS",
           "dev_windows": {s[0]: list(s[4]) for s in specs}, "notes": notes, "rows": rows}

    os.makedirs("/workspace/coin/charts", exist_ok=True)
    fig, axes = plt.subplots(3, 1, figsize=(12, 14))
    series = [("BTC B&H", bh), ("vol-match 40% cap2", vm)] + [(s[0] + " " + s[1], s[2]) for s in specs]
    ax = axes[0]
    for lab, s in series:
        x = window(s, HOLD)
        if len(x) < 5: continue
        eq = (1 + x).cumprod(); eq = eq / eq.iloc[0]
        ax.plot(eq.index, eq.values, label=lab, lw=1.05)
    ax.set_yscale("log"); ax.set_title("B42 HOLD equity (log, start=1) vs B&H / controls")
    ax.legend(fontsize=7, ncol=3); ax.grid(True, alpha=0.3)
    ax = axes[1]
    for lab, s in series:
        x = window(s, HOLD)
        if len(x) < 5: continue
        eq = (1 + x).cumprod()
        ax.plot(eq.index, (eq / eq.cummax() - 1).values, label=lab, lw=1.0)
    ax.set_title("B42 HOLD drawdown"); ax.legend(fontsize=7, ncol=3); ax.grid(True, alpha=0.3)
    ax = axes[2]
    labels, c1d, c2d, c1h, c2h, cbh, cvm = [], [], [], [], [], [], []
    for row in rows:
        labels.append(row["id"])
        c1d.append(row["DEV"]["cagr"] * 100); c2d.append(row["DEV_cost2x"]["cagr"] * 100)
        c1h.append(row["HOLD"]["cagr"] * 100); c2h.append(row["HOLD_cost2x"]["cagr"] * 100)
        cbh.append(row["DEV_bh"]["cagr"] * 100); cvm.append(row["DEV_vm"]["cagr"] * 100)
    x = np.arange(len(labels)); w = 0.12
    ax.bar(x - 2.5 * w, c1d, w, label="DEV 1x"); ax.bar(x - 1.5 * w, c2d, w, label="DEV 2x cost")
    ax.bar(x - 0.5 * w, c1h, w, label="HOLD 1x"); ax.bar(x + 0.5 * w, c2h, w, label="HOLD 2x cost")
    ax.bar(x + 1.5 * w, cbh, w, label="DEV B&H"); ax.bar(x + 2.5 * w, cvm, w, label="DEV vol-match")
    ax.axhline(0, color="k", lw=0.6); ax.set_xticks(x); ax.set_xticklabels(labels)
    ax.set_ylabel("CAGR %"); ax.set_title("B42 CAGR 1x/2x vs B&H and vol-match (HOLD exploratory)")
    ax.legend(fontsize=8, ncol=3); ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout(); fig.savefig("/workspace/coin/charts/b42_overview.png", dpi=120); plt.close()
    os.makedirs("/workspace/ai-memory/projects/coin/charts", exist_ok=True)
    shutil.copy("/workspace/coin/charts/b42_overview.png", "/workspace/ai-memory/projects/coin/charts/b42_overview.png")

    for row in rows:
        row.pop("_rd", None)
    with open("/workspace/coin/results_b42.json", "w") as fh:
        json.dump(out, fh, indent=2, default=str)
    os.makedirs("/workspace/ai-memory/projects/coin/results", exist_ok=True)
    shutil.copy("/workspace/coin/results_b42.json", "/workspace/ai-memory/projects/coin/results/results_b42.json")

    for r in rows:
        def rnd(d):
            return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in d.items()}
        print(r["id"], r["verdict"], "DEV", rnd(r["DEV"]),
              "BH", round(r["DEV_bh"]["cagr"], 4), "VM", round(r["DEV_vm"]["cagr"], 4),
              "2x", round(r["DEV_cost2x"]["cagr"], 4) if np.isfinite(r["DEV_cost2x"]["cagr"]) else None,
              "HOLD", rnd(r["HOLD"]), "p", round(r["p_holm"], 4), "DSR", round(r["DSR"], 4))
    print("notes", notes)
    return out


if __name__ == "__main__":
    main()
