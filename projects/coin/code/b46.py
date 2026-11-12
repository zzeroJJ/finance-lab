"""B46 R0287-R0292: preregistered breadth tests. Run only after prereg commit."""
import json, warnings, os, shutil
warnings.filterwarnings("ignore")
os.chdir("/workspace/coin")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.family"] = ["Gothic A1", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

from r0001 import met, boot, cal, A
from common import dsr
from b_common import D_, DEV33, DEV34
from tr_hist import TR0
from b37 import btc_frame, vol_matched_btc, bh_btc, BOOT_B, BOOT_BL
from b38 import window, pack, HOLD, VT, CAP, verdict, FEE_SPOT
from b39 import apply_spot_w
from b40 import btc_oi, DEV_OI
from b41 import align_ffill
from b28 import run as run_r0152
from xs import panels

DEV_H = ("2019-02-01", "2022-12-31")  # 1h data from 2019-01-01


def session_returns():
    h = pd.read_csv("data/btcusdt_binance_1h.csv", parse_dates=["dt"], index_col="dt")
    c = h["close"].astype(float)
    o = h["open"].astype(float)
    day = c.index.floor("D")
    off, us = [], []
    days = []
    for d, g in c.groupby(day):
        og = o.reindex(g.index)
        t0 = d + pd.Timedelta(hours=0)
        t13 = d + pd.Timedelta(hours=13)
        t14 = d + pd.Timedelta(hours=14)
        t23 = d + pd.Timedelta(hours=23)
        if t0 not in og.index or t13 not in g.index or t14 not in og.index or t23 not in g.index:
            off.append(np.nan)
            us.append(np.nan)
        else:
            off.append(float(g.loc[t13] / og.loc[t0] - 1.0))
            us.append(float(g.loc[t23] / og.loc[t14] - 1.0))
        days.append(pd.Timestamp(d))
    idx = pd.DatetimeIndex(days)
    return pd.Series(off, index=idx), pd.Series(us, index=idx)


def premium_cb_bn(idx):
    cb = pd.read_csv("data/btcusd_coinbase_1d.csv", parse_dates=["date"], index_col="date").close.astype(float)
    bn = pd.read_csv("data/btcusdt_binance_1d.csv", parse_dates=["date"], index_col="date").close.astype(float)
    prem = (cb.reindex(idx) / bn.reindex(idx) - 1.0)
    return prem


def hysteresis_w(prem, lb=14):
    rmin = prem.rolling(lb, min_periods=lb).min()
    rmed = prem.rolling(lb, min_periods=lb).median()
    w = np.zeros(len(prem), dtype=float)
    state = 0.0
    pv, mn, md = prem.values, rmin.values, rmed.values
    for i in range(len(prem)):
        p, a, b = pv[i], mn[i], md[i]
        if not (np.isfinite(p) and np.isfinite(a) and np.isfinite(b)):
            state = 0.0
        elif p <= a and p >= b:
            state = 0.0
        elif p <= a:
            state = 1.0
        elif p >= b:
            state = 0.0
        w[i] = state
    return pd.Series(w, index=prem.index)


def rolling_resid(y, X, win=60):
    n = len(y)
    resid = np.full(n, np.nan)
    Y = y.values.astype(float)
    Xa = np.column_stack([np.ones(n), X.values.astype(float)])
    for i in range(win - 1, n):
        yy = Y[i - win + 1:i + 1]
        xx = Xa[i - win + 1:i + 1]
        if not (np.isfinite(yy).all() and np.isfinite(xx).all()):
            continue
        beta, *_ = np.linalg.lstsq(xx, yy, rcond=None)
        resid[i] = yy[-1] - xx[-1].dot(beta)
    return pd.Series(resid, index=y.index)


def main():
    bh = bh_btc()
    vm = vol_matched_btc(1.0, VT, CAP)
    c, h, l, f = btc_frame()
    rc = c.pct_change().fillna(0)
    idx = c.index

    # R0287 session split
    roff, rus = session_returns()
    roff, rus = roff.reindex(idx), rus.reindex(idx)
    w287 = ((roff > 0) & (rus > 0) & roff.notna() & rus.notna()).astype(float)
    r0287, _ = apply_spot_w(w287, rc, 1.0)
    r0287_2, _ = apply_spot_w(w287, rc, 2.0)

    # R0288 CB-BN premium hysteresis
    prem = premium_cb_bn(idx)
    w288 = hysteresis_w(prem, 14)
    r0288, _ = apply_spot_w(w288, rc, 1.0)
    r0288_2, _ = apply_spot_w(w288, rc, 2.0)

    # R0289 funding>0 AND OI up
    oi = btc_oi().reindex(idx)
    doi = oi.diff()
    w289 = ((f > 0) & (doi > 0) & f.notna() & doi.notna()).astype(float)
    r0289, _ = apply_spot_w(w289, rc, 1.0)
    r0289_2, _ = apply_spot_w(w289, rc, 2.0)

    # R0290 UM funding median>0 and breadth at 14d low
    P = panels()
    fund = P["fund"]
    med = fund.median(axis=1)
    br = fund.max(axis=1) - fund.min(axis=1)
    bmin = br.rolling(14, min_periods=14).min()
    med = med.reindex(idx)
    br = br.reindex(idx)
    bmin = bmin.reindex(idx)
    w290 = ((med > 0) & (br <= bmin) & med.notna() & br.notna() & bmin.notna()).astype(float)
    r0290, _ = apply_spot_w(w290, rc, 1.0)
    r0290_2, _ = apply_spot_w(w290, rc, 2.0)

    # R0291 60d residual > 21d MA
    gold = D_()["gold"].reindex(idx)
    dxy = align_ffill("data/dxy_fred.csv", "observation_date", "DTWEXBGS", idx)
    dtb = align_ffill("data/dtb3_fred.csv", "observation_date", "DTB3", idx)
    dfi = align_ffill("data/dfii10_fred.csv", "observation_date", "DFII10", idx)
    X = pd.DataFrame({
        "gold": gold.pct_change(),
        "dxy": dxy.pct_change(),
        "dtb": dtb.diff(),
        "dfi": dfi.diff(),
    }, index=idx)
    y = c.pct_change()
    resid = rolling_resid(y, X, 60)
    rma = resid.rolling(21, min_periods=21).mean()
    w291 = ((resid > rma) & resid.notna() & rma.notna()).astype(float)
    r0291, _ = apply_spot_w(w291, rc, 1.0)
    r0291_2, _ = apply_spot_w(w291, rc, 2.0)

    # R0292 30d semi-deviation
    rpos = rc.clip(lower=0.0)
    rneg = rc.clip(upper=0.0)
    sig_up = (rpos.pow(2).rolling(30, min_periods=30).mean() ** 0.5)
    sig_dn = (rneg.pow(2).rolling(30, min_periods=30).mean() ** 0.5)
    w292 = ((sig_dn <= sig_up) & sig_dn.notna() & sig_up.notna()).astype(float)
    r0292, _ = apply_spot_w(w292, rc, 1.0)
    r0292_2, _ = apply_spot_w(w292, rc, 2.0)

    r0152 = run_r0152("R0152", 1.0)

    specs = [
        ("R0287", "1h off-US and US ret>0", r0287, r0287_2, DEV_H),
        ("R0288", "CB-BN premium 14d hysteresis", r0288, r0288_2, DEV33),
        ("R0289", "funding>0 AND OI up", r0289, r0289_2, DEV_OI),
        ("R0290", "UM fund median>0 and tight breadth", r0290, r0290_2, DEV34),
        ("R0291", "macro residual > SMA21", r0291, r0291_2, DEV33),
        ("R0292", "30d down-semi <= up-semi", r0292, r0292_2, DEV33),
    ]

    rows, p_raw = [], []
    for rid, name, r1, r2, dev in specs:
        rd, hd = window(r1, dev), window(r1, HOLD)
        bd, bhld = window(bh, dev), window(bh, HOLD)
        vd, vh = window(vm, dev), window(vm, HOLD)
        r2d, r2h = window(r2, dev), window(r2, HOLD)
        r15d, r15h = window(r0152, dev), window(r0152, HOLD)
        p = float(boot(rd, bd, cal, B=BOOT_B, bl=BOOT_BL)[1]) if len(rd) > 50 and len(bd) > 50 else 1.0
        p_raw.append(p)
        rows.append({
            "id": rid, "name": name, "dev": list(dev),
            "DEV": pack(rd), "HOLD": pack(hd),
            "DEV_bh": pack(bd), "HOLD_bh": pack(bhld),
            "DEV_vm": pack(vd), "HOLD_vm": pack(vh),
            "DEV_cost2x": pack(r2d), "HOLD_cost2x": pack(r2h),
            "DEV_r0152": pack(r15d), "HOLD_r0152": pack(r15h),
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
        "R0287_frac": float(w287.mean()),
        "R0288_frac": float(w288.mean()),
        "R0289_frac": float(w289.mean()),
        "R0290_frac": float(w290.mean()),
        "R0291_frac": float(w291.mean()),
        "R0292_frac": float(w292.mean()),
        "oi_start": str(btc_oi().index.min().date()),
        "um_fund_start": str(P["fund"].index.min().date()),
        "ideation": "WSL OpenCode Nemotron plan 70s exit 0; executor fixed H1 session split, H2 CB-BN, H6 60d window, H7 30d daily",
    }
    out = {"batch": "B46", "ids": [s[0] for s in specs], "TR0": 287, "n_trials_incl": 293,
           "HOLD_note": "exploratory, not for PASS",
           "dev_windows": {s[0]: list(s[4]) for s in specs}, "notes": notes, "rows": rows}

    os.makedirs("/workspace/coin/charts", exist_ok=True)
    fig, axes = plt.subplots(3, 1, figsize=(13, 14))
    series = [("BTC B&H", bh), ("R0152", r0152), ("vol-match 40% cap2", vm)] + [(s[0] + " " + s[1], s[2]) for s in specs]
    ax = axes[0]
    for lab, s in series:
        x = window(s, HOLD)
        if len(x) < 5:
            continue
        eq = (1 + x).cumprod()
        eq = eq / eq.iloc[0]
        lw = 1.8 if lab in ("BTC B&H", "R0152") else 1.0
        ax.plot(eq.index, eq.values, label=lab, lw=lw)
    ax.set_yscale("log")
    ax.set_title("B46 HOLD equity (log, start=1) vs B&H / R0152")
    ax.legend(fontsize=7, ncol=3)
    ax.grid(True, alpha=0.3)
    ax = axes[1]
    for lab, s in series:
        x = window(s, HOLD)
        if len(x) < 5:
            continue
        eq = (1 + x).cumprod()
        lw = 1.8 if lab in ("BTC B&H", "R0152") else 1.0
        ax.plot(eq.index, (eq / eq.cummax() - 1).values, label=lab, lw=lw)
    ax.set_title("B46 HOLD drawdown vs B&H / R0152")
    ax.legend(fontsize=7, ncol=3)
    ax.grid(True, alpha=0.3)
    ax = axes[2]
    labels, c1d, c2d, c1h, c2h, cbh, cvm, c15d, c15h = [], [], [], [], [], [], [], [], []
    for row in rows:
        labels.append(row["id"])
        c1d.append(row["DEV"]["cagr"] * 100)
        c2d.append(row["DEV_cost2x"]["cagr"] * 100)
        c1h.append(row["HOLD"]["cagr"] * 100)
        c2h.append(row["HOLD_cost2x"]["cagr"] * 100)
        cbh.append(row["DEV_bh"]["cagr"] * 100)
        cvm.append(row["DEV_vm"]["cagr"] * 100)
        c15d.append(row["DEV_r0152"]["cagr"] * 100)
        c15h.append(row["HOLD_r0152"]["cagr"] * 100)
    x = np.arange(len(labels))
    w = 0.09
    ax.bar(x - 3.5 * w, c1d, w, label="DEV 1x")
    ax.bar(x - 2.5 * w, c2d, w, label="DEV 2x cost")
    ax.bar(x - 1.5 * w, c1h, w, label="HOLD 1x")
    ax.bar(x - 0.5 * w, c2h, w, label="HOLD 2x cost")
    ax.bar(x + 0.5 * w, cbh, w, label="DEV B&H")
    ax.bar(x + 1.5 * w, cvm, w, label="DEV vol-match")
    ax.bar(x + 2.5 * w, c15d, w, label="DEV R0152")
    ax.bar(x + 3.5 * w, c15h, w, label="HOLD R0152")
    ax.axhline(0, color="k", lw=0.6)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel("CAGR %")
    ax.set_title("B46 CAGR 1x/2x vs B&H, vol-match, and R0152 (HOLD exploratory)")
    ax.legend(fontsize=7, ncol=4)
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig("/workspace/coin/charts/b46_overview.png", dpi=120)
    plt.close()
    os.makedirs("/workspace/ai-memory/projects/coin/charts", exist_ok=True)
    shutil.copy("/workspace/coin/charts/b46_overview.png", "/workspace/ai-memory/projects/coin/charts/b46_overview.png")

    for row in rows:
        row.pop("_rd", None)
    with open("/workspace/coin/results_b46.json", "w") as fh:
        json.dump(out, fh, indent=2, default=str)
    os.makedirs("/workspace/ai-memory/projects/coin/results", exist_ok=True)
    shutil.copy("/workspace/coin/results_b46.json", "/workspace/ai-memory/projects/coin/results/results_b46.json")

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
