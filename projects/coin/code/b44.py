"""B44 R0273-R0282: preregistered tests. Run only after prereg commit."""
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
from b38 import window, pack, HOLD, DEV_F, VT, CAP, SIG_N, verdict, FEE_SPOT
from b39 import apply_spot_w, r0234_w
from b41 import align_ffill
from b42 import three_asset_ret
from b43 import r0262_weights


def main():
    bh = bh_btc()
    vm = vol_matched_btc(1.0, VT, CAP)
    D = D_()
    c, h, l, f = btc_frame()
    e = D["ETH"].close.astype(float).reindex(c.index)
    g = D["gold"].reindex(c.index)
    vol = D["BTC"].volume.astype(float).reindex(c.index)
    rc, re, rg = c.pct_change().fillna(0), e.pct_change().fillna(0), g.pct_change().fillna(0)

    wb0, we0, wg0 = r0262_weights(c, e, g)
    fi = align_ffill("/workspace/coin/data/dfii10_fred.csv", "observation_date", "DFII10", c.index)
    smf = fi.rolling(21, min_periods=21).mean()
    w253 = ((fi < smf) & smf.notna()).astype(float)
    # R0266 weights
    wb66, we66, wg66 = (wb0 + w253) / 2, we0 / 2, wg0 / 2

    sma200 = c.rolling(200, min_periods=200).mean()
    gate = ((c > sma200) & sma200.notna()).astype(float)
    r0273 = three_asset_ret(wb66 * gate, we66 * gate, wg66 * gate, rc, re, rg, 1.0)
    r0273_2 = three_asset_ret(wb66 * gate, we66 * gate, wg66 * gate, rc, re, rg, 2.0)

    r20, r60 = c.pct_change(20), c.pct_change(60)
    w274 = ((r20 > 0) & (r60 > 0) & r20.notna() & r60.notna() & (fi < smf) & smf.notna()).astype(float)
    r0274, _ = apply_spot_w(w274, rc, 1.0)
    r0274_2, _ = apply_spot_w(w274, rc, 2.0)

    sma50 = c.rolling(50, min_periods=50).mean()
    w275 = ((sma50 > sma200) & sma50.notna() & sma200.notna()).astype(float)
    r0275, _ = apply_spot_w(w275, rc, 1.0)
    r0275_2, _ = apply_spot_w(w275, rc, 2.0)

    mid = c.rolling(20, min_periods=20).mean()
    sd = c.rolling(20, min_periods=20).std()
    w276 = ((c > mid + 2 * sd) & mid.notna() & sd.notna()).astype(float)
    r0276, _ = apply_spot_w(w276, rc, 1.0)
    r0276_2, _ = apply_spot_w(w276, rc, 2.0)

    upv = vol.where(rc > 0, 0.0).rolling(20, min_periods=20).sum()
    dnv = vol.where(rc < 0, 0.0).rolling(20, min_periods=20).sum()
    ratio = upv / dnv.replace(0, np.nan)
    w277 = ((ratio > 1.2) & ratio.notna()).astype(float)
    r0277, _ = apply_spot_w(w277, rc, 1.0)
    r0277_2, _ = apply_spot_w(w277, rc, 2.0)

    denom = rc.abs().rolling(20, min_periods=20).sum()
    er = (c - c.shift(20)).abs() / denom.replace(0, np.nan)
    w278 = ((er > 0.30) & er.notna()).astype(float)
    r0278, _ = apply_spot_w(w278, rc, 1.0)
    r0278_2, _ = apply_spot_w(w278, rc, 2.0)

    w34, _ = r0234_w()
    w34 = w34.reindex(c.index).fillna(0)
    r0279 = three_asset_ret((wb66 + w34) / 2, we66 / 2, wg66 / 2, rc, re, rg, 1.0)
    r0279_2 = three_asset_ret((wb66 + w34) / 2, we66 / 2, wg66 / 2, rc, re, rg, 2.0)

    typ = (h + l + c) / 3
    tmid = typ.rolling(20, min_periods=20).mean()
    md = typ.sub(tmid).abs().rolling(20, min_periods=20).mean()
    cci = (typ - tmid) / (0.015 * md.replace(0, np.nan))
    w280 = ((cci > 0) & cci.notna()).astype(float)
    r0280, _ = apply_spot_w(w280, rc, 1.0)
    r0280_2, _ = apply_spot_w(w280, rc, 2.0)

    sig = np.log(c).diff().rolling(SIG_N).std() * np.sqrt(A)
    s = (0.40 / sig).clip(0, 1)
    s[sig.isna()] = 0.0
    r0281 = three_asset_ret(wb66 * s, we66 * s, wg66 * s, rc, re, rg, 1.0)
    r0281_2 = three_asset_ret(wb66 * s, we66 * s, wg66 * s, rc, re, rg, 2.0)

    hi252 = h.shift(1).rolling(252, min_periods=252).max()
    w282 = ((c >= 0.98 * hi252) & hi252.notna()).astype(float)
    r0282, _ = apply_spot_w(w282, rc, 1.0)
    r0282_2, _ = apply_spot_w(w282, rc, 2.0)

    specs = [
        ("R0273", "R0266 + BTC SMA200 gate", r0273, r0273_2, DEV33),
        ("R0274", "20/60d>0 AND DFII10", r0274, r0274_2, DEV33),
        ("R0275", "SMA50>SMA200 golden cross", r0275, r0275_2, DEV33),
        ("R0276", "close>Bollinger upper 2s", r0276, r0276_2, DEV33),
        ("R0277", "20d up/down volume>1.2", r0277, r0277_2, DEV33),
        ("R0278", "Kaufman ER20>0.30", r0278, r0278_2, DEV33),
        ("R0279", "avg R0266 and R0234", r0279, r0279_2, DEV_F),
        ("R0280", "CCI20>0", r0280, r0280_2, DEV33),
        ("R0281", "R0266 x Parkinson-like VT cap1", r0281, r0281_2, DEV33),
        ("R0282", "within 2% of 252d high", r0282, r0282_2, DEV33),
    ]
    # note R0281 uses close-to-close σ30 as preregged, not Parkinson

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
        "R0273_mean_gross": float((wb66 * gate + we66 * gate + wg66 * gate).mean()),
        "R0274_frac": float(w274.mean()), "R0275_frac": float(w275.mean()),
        "R0276_frac": float(w276.mean()), "R0277_frac": float(w277.mean()),
        "R0278_frac": float(w278.mean()), "R0280_frac": float(w280.mean()),
        "R0281_mean_s": float(s.mean()), "R0282_frac": float(w282.mean()),
        "opencode_run1": "empty body, 85s, exit 0",
        "opencode_run2": "did not start (wsl sed error)",
        "ideation": "executor filled 10 slots after OpenCode failure",
    }
    out = {"batch": "B44", "ids": [s[0] for s in specs], "TR0": 273, "n_trials_incl": 283,
           "HOLD_note": "exploratory, not for PASS",
           "dev_windows": {s[0]: list(s[4]) for s in specs}, "notes": notes, "rows": rows}

    os.makedirs("/workspace/coin/charts", exist_ok=True)
    fig, axes = plt.subplots(3, 1, figsize=(13, 14))
    series = [("BTC B&H", bh), ("vol-match 40% cap2", vm)] + [(s[0] + " " + s[1], s[2]) for s in specs]
    ax = axes[0]
    for lab, s in series:
        x = window(s, HOLD)
        if len(x) < 5: continue
        eq = (1 + x).cumprod(); eq = eq / eq.iloc[0]
        ax.plot(eq.index, eq.values, label=lab, lw=1.0)
    ax.set_yscale("log"); ax.set_title("B44 HOLD equity (log, start=1) vs B&H / controls")
    ax.legend(fontsize=6.5, ncol=3); ax.grid(True, alpha=0.3)
    ax = axes[1]
    for lab, s in series:
        x = window(s, HOLD)
        if len(x) < 5: continue
        eq = (1 + x).cumprod()
        ax.plot(eq.index, (eq / eq.cummax() - 1).values, label=lab, lw=0.95)
    ax.set_title("B44 HOLD drawdown"); ax.legend(fontsize=6.5, ncol=3); ax.grid(True, alpha=0.3)
    ax = axes[2]
    labels, c1d, c2d, c1h, c2h, cbh, cvm = [], [], [], [], [], [], []
    for row in rows:
        labels.append(row["id"])
        c1d.append(row["DEV"]["cagr"] * 100); c2d.append(row["DEV_cost2x"]["cagr"] * 100)
        c1h.append(row["HOLD"]["cagr"] * 100); c2h.append(row["HOLD_cost2x"]["cagr"] * 100)
        cbh.append(row["DEV_bh"]["cagr"] * 100); cvm.append(row["DEV_vm"]["cagr"] * 100)
    x = np.arange(len(labels)); w = 0.11
    ax.bar(x - 2.5 * w, c1d, w, label="DEV 1x"); ax.bar(x - 1.5 * w, c2d, w, label="DEV 2x cost")
    ax.bar(x - 0.5 * w, c1h, w, label="HOLD 1x"); ax.bar(x + 0.5 * w, c2h, w, label="HOLD 2x cost")
    ax.bar(x + 1.5 * w, cbh, w, label="DEV B&H"); ax.bar(x + 2.5 * w, cvm, w, label="DEV vol-match")
    ax.axhline(0, color="k", lw=0.6); ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel("CAGR %"); ax.set_title("B44 CAGR 1x/2x vs B&H and vol-match (HOLD exploratory)")
    ax.legend(fontsize=8, ncol=3); ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout(); fig.savefig("/workspace/coin/charts/b44_overview.png", dpi=120); plt.close()
    os.makedirs("/workspace/ai-memory/projects/coin/charts", exist_ok=True)
    shutil.copy("/workspace/coin/charts/b44_overview.png", "/workspace/ai-memory/projects/coin/charts/b44_overview.png")

    for row in rows:
        row.pop("_rd", None)
    with open("/workspace/coin/results_b44.json", "w") as fh:
        json.dump(out, fh, indent=2, default=str)
    os.makedirs("/workspace/ai-memory/projects/coin/results", exist_ok=True)
    shutil.copy("/workspace/coin/results_b44.json", "/workspace/ai-memory/projects/coin/results/results_b44.json")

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
