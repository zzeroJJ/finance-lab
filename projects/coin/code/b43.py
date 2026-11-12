"""B43 R0265-R0272: preregistered tests. Run only after prereg commit."""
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
from b38 import window, pack, HOLD, VT, CAP, SMA_MON, verdict, FEE_SPOT
from b39 import apply_spot_w, month_end_on
from b41 import align_ffill
from b42 import three_asset_ret


def r0262_weights(c, e, g, lb=63):
    mb, me, mg = c / c.shift(lb) - 1, e / e.shift(lb) - 1, g / g.shift(lb) - 1
    wb = ((mb >= me) & (mb >= mg) & (mb > 0) & mb.notna()).astype(float)
    we = ((me > mb) & (me >= mg) & (me > 0) & me.notna()).astype(float)
    wg = ((mg > mb) & (mg > me) & (mg > 0) & mg.notna()).astype(float)
    return wb, we, wg


def rsi14(c, n=14):
    d = c.diff()
    up, dn = d.clip(lower=0), -d.clip(upper=0)
    au = up.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    ad = dn.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    rs = au / ad.replace(0, np.nan)
    return 100 - 100 / (1 + rs)


def rsi_sticky(rsi):
    # 0 cash, 1 long; start cash; <=30 go long, >=70 go cash
    w = np.zeros(len(rsi))
    state = 0.0
    vals = rsi.values
    for i, x in enumerate(vals):
        if x == x:
            if x <= 30:
                state = 1.0
            elif x >= 70:
                state = 0.0
        w[i] = state if x == x else 0.0
    return pd.Series(w, index=rsi.index)


def main():
    bh = bh_btc()
    vm = vol_matched_btc(1.0, VT, CAP)
    D = D_()
    c, h, l, f = btc_frame()
    e = D["ETH"].close.astype(float).reindex(c.index)
    g = D["gold"].reindex(c.index)
    rc, re, rg = c.pct_change().fillna(0), e.pct_change().fillna(0), g.pct_change().fillna(0)
    wb0, we0, wg0 = r0262_weights(c, e, g)

    sma200 = c.rolling(200, min_periods=200).mean()
    gate = ((c > sma200) & sma200.notna()).astype(float)
    r0265 = three_asset_ret(wb0 * gate, we0 * gate, wg0 * gate, rc, re, rg, 1.0)
    r0265_2 = three_asset_ret(wb0 * gate, we0 * gate, wg0 * gate, rc, re, rg, 2.0)

    fi = align_ffill("/workspace/coin/data/dfii10_fred.csv", "observation_date", "DFII10", c.index)
    smf = fi.rolling(21, min_periods=21).mean()
    w253 = ((fi < smf) & smf.notna()).astype(float)
    # average targets: r0262 btc weight + 0.5*w253 on btc, eth/gold half
    wb6 = (wb0 + w253) / 2
    we6, wg6 = we0 / 2, wg0 / 2
    r0266 = three_asset_ret(wb6, we6, wg6, rc, re, rg, 1.0)
    r0266_2 = three_asset_ret(wb6, we6, wg6, rc, re, rg, 2.0)

    rsi = rsi14(c)
    w267 = rsi_sticky(rsi)
    r0267, _ = apply_spot_w(w267, rc, 1.0)
    r0267_2, _ = apply_spot_w(w267, rc, 2.0)

    # 12-1 TSMOM month-end: use price at month-end, P.shift(21)/P.shift(252)-1
    mom = c.shift(21) / c.shift(252) - 1
    is_me = c.index == c.index.to_series().groupby(c.index.to_period("M")).transform("max")
    on = mom.where(is_me)
    on = (on > 0).astype(float).where(is_me & mom.notna())
    w268 = on.ffill()
    w268[mom.isna() & is_me] = 0.0
    w268 = w268.ffill().fillna(0.0)
    # after first valid month-end only; if sma-like warmup not ready, 0 already
    r0268, _ = apply_spot_w(w268, rc, 1.0)
    r0268_2, _ = apply_spot_w(w268, rc, 2.0)

    # Parkinson vol target cap 1
    hl = np.log(h / l.replace(0, np.nan)).pow(2) / (4 * np.log(2))
    pk = np.sqrt(hl.rolling(30, min_periods=30).mean() * A)
    w269 = (0.40 / pk).clip(0, 1)
    w269[pk.isna()] = 0.0
    r0269, _ = apply_spot_w(w269, rc, 1.0)
    r0269_2, _ = apply_spot_w(w269, rc, 2.0)

    smb = c.rolling(100, min_periods=100).mean()
    smg = g.rolling(100, min_periods=100).mean()
    onb = ((c > smb) & smb.notna()).astype(float)
    ong = ((g > smg) & smg.notna()).astype(float)
    n = onb + ong
    wb70 = np.where(n > 0, onb / n, 0.0)
    wg70 = np.where(n > 0, ong / n, 0.0)
    wb70 = pd.Series(wb70, index=c.index)
    wg70 = pd.Series(wg70, index=c.index)
    r0270 = three_asset_ret(wb70, pd.Series(0.0, index=c.index), wg70, rc, re, rg, 1.0)
    r0270_2 = three_asset_ret(wb70, pd.Series(0.0, index=c.index), wg70, rc, re, rg, 2.0)

    st = align_ffill("/workspace/coin/data/stable_total_llama.csv", "date", "usd", c.index)
    w271 = ((st.diff(14) > 0) & st.diff(14).notna() & (fi < smf) & smf.notna()).astype(float)
    r0271, _ = apply_spot_w(w271, rc, 1.0)
    r0271_2, _ = apply_spot_w(w271, rc, 2.0)

    r20, r60 = c.pct_change(20), c.pct_change(60)
    w272 = ((r20 > 0) & (r60 > 0) & r20.notna() & r60.notna()).astype(float)
    r0272, _ = apply_spot_w(w272, rc, 1.0)
    r0272_2, _ = apply_spot_w(w272, rc, 2.0)

    specs = [
        ("R0265", "R0262 + BTC SMA200 gate", r0265, r0265_2, DEV33),
        ("R0266", "avg R0262 and DFII10 filter", r0266, r0266_2, DEV33),
        ("R0267", "RSI14 sticky 30/70", r0267, r0267_2, DEV33),
        ("R0268", "12-1 month TSMOM", r0268, r0268_2, DEV33),
        ("R0269", "Parkinson vol-target cap1", r0269, r0269_2, DEV33),
        ("R0270", "BTC+gold SMA100 equal wt", r0270, r0270_2, DEV33),
        ("R0271", "stable 14d up AND DFII10", r0271, r0271_2, DEV33),
        ("R0272", "20d and 60d ret >0", r0272, r0272_2, DEV33),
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
        "R0265_frac_on": float(((wb0 * gate + we0 * gate + wg0 * gate) > 0).mean()),
        "R0267_frac": float(w267.mean()), "R0268_frac": float(w268.mean()),
        "R0269_mean_w": float(w269.mean()), "R0270_mean_btc": float(wb70.mean()),
        "R0271_frac": float(w271.mean()), "R0272_frac": float(w272.mean()),
        "H8_source": "executor-filled multi-horizon (model H8 empty)",
        "run1": "truncated at H3", "run2": "complete but vague",
    }
    out = {"batch": "B43", "ids": [s[0] for s in specs], "TR0": 265, "n_trials_incl": 273,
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
    ax.set_yscale("log"); ax.set_title("B43 HOLD equity (log, start=1) vs B&H / controls")
    ax.legend(fontsize=7, ncol=3); ax.grid(True, alpha=0.3)
    ax = axes[1]
    for lab, s in series:
        x = window(s, HOLD)
        if len(x) < 5: continue
        eq = (1 + x).cumprod()
        ax.plot(eq.index, (eq / eq.cummax() - 1).values, label=lab, lw=1.0)
    ax.set_title("B43 HOLD drawdown"); ax.legend(fontsize=7, ncol=3); ax.grid(True, alpha=0.3)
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
    ax.set_ylabel("CAGR %"); ax.set_title("B43 CAGR 1x/2x vs B&H and vol-match (HOLD exploratory)")
    ax.legend(fontsize=8, ncol=3); ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout(); fig.savefig("/workspace/coin/charts/b43_overview.png", dpi=120); plt.close()
    os.makedirs("/workspace/ai-memory/projects/coin/charts", exist_ok=True)
    shutil.copy("/workspace/coin/charts/b43_overview.png", "/workspace/ai-memory/projects/coin/charts/b43_overview.png")

    for row in rows:
        row.pop("_rd", None)
    with open("/workspace/coin/results_b43.json", "w") as fh:
        json.dump(out, fh, indent=2, default=str)
    os.makedirs("/workspace/ai-memory/projects/coin/results", exist_ok=True)
    shutil.copy("/workspace/coin/results_b43.json", "/workspace/ai-memory/projects/coin/results/results_b43.json")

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
