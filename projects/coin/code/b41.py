"""B41 R0249-R0256: preregistered tests. Run only after prereg commit."""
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
from b37 import btc_frame, vol_matched_btc, bh_btc, BOOT_B, BOOT_BL, _liq_ret, FEE_UM, FEE_SPOT
from b38 import window, pack, HOLD, VT, CAP, verdict
from b39 import apply_spot_w, rot_ret

DEV_DVOL = ("2021-04-24", "2022-12-31")


def align_ffill(path, datecol, valcol, idx, header=0, names=None):
    kw = dict(parse_dates=[datecol])
    if names is not None:
        df = pd.read_csv(path, header=None, names=names, parse_dates=[datecol])
    else:
        df = pd.read_csv(path, parse_dates=[datecol])
    s = df.set_index(datecol)[valcol].astype(float).sort_index()
    s = s[~s.index.duplicated(keep="last")]
    # reindex to idx, ffill last known (no future)
    return s.reindex(s.index.union(idx)).sort_index().ffill().reindex(idx)


def pair_ret(wb, we, fm=1.0):
    D = D_()
    b, e = D["BTC"], D["ETH"]
    idx = wb.index.intersection(b.index).intersection(e.index)
    wb, we = wb.reindex(idx).fillna(0), we.reindex(idx).fillna(0)
    rb = b.close.astype(float).reindex(idx).pct_change().fillna(0)
    re = e.close.astype(float).reindex(idx).pct_change().fillna(0)
    fb = D["fBTC"].reindex(idx).fillna(0)
    fe = D["fETH"].reindex(idx).fillna(0)
    # UM fees on total turnover
    turn = wb.diff().abs().fillna(0) + we.diff().abs().fillna(0)
    whb, whe = wb.shift().fillna(0), we.shift().fillna(0)
    fund = whb * fb + whe * fe
    raw = whb * rb + whe * re
    ret = raw - turn.shift().fillna(0) * FEE_UM * fm - (fund.clip(lower=0) * fm + fund.clip(upper=0))
    # conservative per-leg liq
    lb, hb = b.low.astype(float).reindex(idx), b.high.astype(float).reindex(idx)
    le, he = e.low.astype(float).reindex(idx), e.high.astype(float).reindex(idx)
    pcb, pce = b.close.astype(float).reindex(idx).shift(), e.close.astype(float).reindex(idx).shift()
    retb, liqb = _liq_ret(whb * rb, whb, lb, hb, pcb)
    rete, liqe = _liq_ret(whe * re, whe, le, he, pce)
    # replace raw legs with liq-adjusted, keep fees
    ret = (ret - raw + retb + rete).fillna(0)
    # if both legs / residual wipe equity
    ret = ret.where(~((ret <= -1) | (liqb & (whb.abs() >= 1)) | (liqe & (whe.abs() >= 1))), -1.0)
    return ret.fillna(0), int((liqb | liqe).sum())


def main():
    bh = bh_btc()
    vm = vol_matched_btc(1.0, VT, CAP)
    D = D_()
    c, h, l, f = btc_frame()
    e = D["ETH"].close.astype(float).reindex(c.index)
    rc = c.pct_change().fillna(0)
    vol = D["BTC"].volume.astype(float).reindex(c.index)

    dxy = align_ffill("/workspace/coin/data/dxy_fred.csv", "observation_date", "DTWEXBGS", c.index)
    dvol = align_ffill("/workspace/coin/data/dvol_btc.csv", "date", "close", c.index)
    hr = align_ffill("/workspace/coin/data/btc_hashrate.csv", "date", "hash", c.index, names=["date", "hash"])
    st = align_ffill("/workspace/coin/data/stable_total_llama.csv", "date", "usd", c.index)
    fi = align_ffill("/workspace/coin/data/dfii10_fred.csv", "observation_date", "DFII10", c.index)

    # R0249 DXY < SMA100
    smad = dxy.rolling(100, min_periods=100).mean()
    w249 = ((dxy < smad) & smad.notna()).astype(float)
    r0249, _ = apply_spot_w(w249, rc, 1.0)
    r0249_2, _ = apply_spot_w(w249, rc, 2.0)

    # R0250 DVOL < prior 20d high
    dhi = dvol.shift(1).rolling(20, min_periods=20).max()
    w250 = ((dvol < dhi) & dhi.notna() & dvol.notna()).astype(float)
    r0250, _ = apply_spot_w(w250, rc, 1.0)
    r0250_2, _ = apply_spot_w(w250, rc, 2.0)

    # R0251 hashrate > SMA28
    smh = hr.rolling(28, min_periods=28).mean()
    w251 = ((hr > smh) & smh.notna()).astype(float)
    r0251, _ = apply_spot_w(w251, rc, 1.0)
    r0251_2, _ = apply_spot_w(w251, rc, 2.0)

    # R0252 stable 14d change > 0
    w252 = ((st.diff(14) > 0) & st.diff(14).notna()).astype(float)
    r0252, _ = apply_spot_w(w252, rc, 1.0)
    r0252_2, _ = apply_spot_w(w252, rc, 2.0)

    # R0253 DFII10 < SMA21
    smf = fi.rolling(21, min_periods=21).mean()
    w253 = ((fi < smf) & smf.notna()).astype(float)
    r0253, _ = apply_spot_w(w253, rc, 1.0)
    r0253_2, _ = apply_spot_w(w253, rc, 2.0)

    # R0254 pair residual
    spread = np.log(c) - np.log(e)
    mu = spread.rolling(20, min_periods=20).mean()
    sd = spread.rolling(20, min_periods=20).std()
    z = (spread - mu) / sd.replace(0, np.nan)
    wb = pd.Series(0.0, index=c.index)
    we = pd.Series(0.0, index=c.index)
    wb[z <= -1] = 0.5
    we[z <= -1] = -0.5
    wb[z >= 1] = -0.5
    we[z >= 1] = 0.5
    r0254, nliq = pair_ret(wb, we, 1.0)
    r0254_2, _ = pair_ret(wb, we, 2.0)

    # R0255 volume breakout
    hh = h.shift(1).rolling(20, min_periods=20).max()
    v20 = vol.rolling(20, min_periods=20).mean()
    w255 = ((c > hh) & hh.notna() & (vol > v20) & v20.notna()).astype(float)
    r0255, _ = apply_spot_w(w255, rc, 1.0)
    r0255_2, _ = apply_spot_w(w255, rc, 2.0)

    # R0256 corr < 0.85
    rb, re_ = np.log(c).diff(), np.log(e).diff()
    corr = rb.rolling(60, min_periods=60).corr(re_)
    w256 = ((corr < 0.85) & corr.notna()).astype(float)
    r0256, _ = apply_spot_w(w256, rc, 1.0)
    r0256_2, _ = apply_spot_w(w256, rc, 2.0)

    specs = [
        ("R0249", "DXY < SMA100 long BTC", r0249, r0249_2, DEV33),
        ("R0250", "DVOL below 20d high", r0250, r0250_2, DEV_DVOL),
        ("R0251", "hashrate > SMA28", r0251, r0251_2, DEV33),
        ("R0252", "stable mcap 14d up", r0252, r0252_2, DEV33),
        ("R0253", "DFII10 < SMA21", r0253, r0253_2, DEV33),
        ("R0254", "BTC-ETH residual L/S 0.5", r0254, r0254_2, DEV33),
        ("R0255", "20d high + volume confirm", r0255, r0255_2, DEV33),
        ("R0256", "BTC-ETH 60d corr<0.85", r0256, r0256_2, DEV33),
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
        "R0249_frac": float(w249.mean()), "R0250_frac": float(w250.mean()),
        "R0251_frac": float(w251.mean()), "R0252_frac": float(w252.mean()),
        "R0253_frac": float(w253.mean()), "R0254_frac_on": float(((wb != 0) | (we != 0)).mean()),
        "R0254_nliq": nliq, "R0255_frac": float(w255.mean()), "R0256_frac": float(w256.mean()),
        "H5_sign": "DFII10 < SMA21 (economic correction)",
        "H8_thresh": 0.85,
    }
    out = {"batch": "B41", "ids": [s[0] for s in specs], "TR0": 249, "n_trials_incl": 257,
           "HOLD_note": "exploratory, not for PASS",
           "dev_windows": {s[0]: list(s[4]) for s in specs}, "notes": notes, "rows": rows}

    os.makedirs("/workspace/coin/charts", exist_ok=True)
    fig, axes = plt.subplots(3, 1, figsize=(12, 14))
    series = [("BTC B&H", bh), ("vol-match 40% cap2", vm)] + [(s[0] + " " + s[1], s[2]) for s in specs]
    ax = axes[0]
    for lab, s in series:
        x = window(s, HOLD)
        if len(x) < 5:
            continue
        eq = (1 + x).cumprod(); eq = eq / eq.iloc[0]
        ax.plot(eq.index, eq.values, label=lab, lw=1.05)
    ax.set_yscale("log"); ax.set_title("B41 HOLD equity (log, start=1) vs B&H / controls")
    ax.legend(fontsize=7, ncol=3); ax.grid(True, alpha=0.3)
    ax = axes[1]
    for lab, s in series:
        x = window(s, HOLD)
        if len(x) < 5:
            continue
        eq = (1 + x).cumprod()
        ax.plot(eq.index, (eq / eq.cummax() - 1).values, label=lab, lw=1.0)
    ax.set_title("B41 HOLD drawdown"); ax.legend(fontsize=7, ncol=3); ax.grid(True, alpha=0.3)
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
    ax.set_ylabel("CAGR %"); ax.set_title("B41 CAGR 1x/2x vs B&H and vol-match (HOLD exploratory)")
    ax.legend(fontsize=8, ncol=3); ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout(); fig.savefig("/workspace/coin/charts/b41_overview.png", dpi=120); plt.close()
    os.makedirs("/workspace/ai-memory/projects/coin/charts", exist_ok=True)
    shutil.copy("/workspace/coin/charts/b41_overview.png", "/workspace/ai-memory/projects/coin/charts/b41_overview.png")

    for row in rows:
        row.pop("_rd", None)
    with open("/workspace/coin/results_b41.json", "w") as fh:
        json.dump(out, fh, indent=2, default=str)
    os.makedirs("/workspace/ai-memory/projects/coin/results", exist_ok=True)
    shutil.copy("/workspace/coin/results_b41.json", "/workspace/ai-memory/projects/coin/results/results_b41.json")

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
