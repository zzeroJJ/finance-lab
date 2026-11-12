"""B40 R0241-R0248: preregistered tests. Run only after prereg commit."""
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
from b_common import D_, DEV33, DEV34
from xs import panels
from tr_hist import TR0
from b37 import btc_frame, vol_matched_btc, bh_btc, BOOT_B, BOOT_BL
from b38 import window, pack, HOLD, DEV_F, VT, CAP, FUND_LB, SIG_N, verdict, FEE_SPOT
from b39 import apply_spot_w, rot_ret

DEV_OI = ("2020-10-01", "2022-12-31")
OI_DIR = "/workspace/coin/data/oi"
OI_CACHE = "/workspace/coin/results/_btc_oi_daily.pkl"


def btc_oi():
    if os.path.exists(OI_CACHE):
        s = pd.read_pickle(OI_CACHE)
        return s
    rows = []
    for fn in sorted(os.listdir(OI_DIR)):
        if not fn.endswith(".csv"):
            continue
        path = os.path.join(OI_DIR, fn)
        df = pd.read_csv(path, header=None)
        if df.empty:
            continue
        # col1 symbol, col2 contracts
        row = df.loc[df[1].astype(str).str.upper().eq("BTCUSDT")]
        if row.empty:
            row = df.iloc[[0]]
        day = pd.Timestamp(fn.replace(".csv", ""))
        rows.append((day, float(row.iloc[0, 2])))
    s = pd.Series(dict(rows)).sort_index()
    os.makedirs(os.path.dirname(OI_CACHE), exist_ok=True)
    s.to_pickle(OI_CACHE)
    return s


def um_breadth():
    P = panels()
    C, Q = P["close"], P["qv"]
    age = C.notna().cumsum()
    qv30 = Q.rolling(30, min_periods=20).mean()
    sma = C.rolling(100, min_periods=100).mean()
    br = []
    for t in C.index:
        ok = (age.loc[t] >= 60) & C.loc[t].notna()
        pool = qv30.loc[t][ok].dropna().nlargest(50).index
        if len(pool) < 10:
            br.append(np.nan)
            continue
        sm = sma.loc[t, pool]
        cl = C.loc[t, pool]
        valid = sm.notna() & cl.notna()
        if valid.sum() < 10:
            br.append(np.nan)
            continue
        br.append(float((cl[valid] > sm[valid]).mean()))
    return pd.Series(br, index=C.index)


def tom_w(idx):
    # 1 if next calendar day is in last 5 or first 3 calendar days of its month
    nxt = pd.Series(idx, index=idx).shift(-1)
    # for last day, nxt is NaT -> 0
    def is_tom(ts):
        if pd.isna(ts):
            return 0.0
        ts = pd.Timestamp(ts)
        last = ts + pd.offsets.MonthEnd(0)
        first3 = ts.day <= 3
        last5 = ts >= (last - pd.Timedelta(days=4))
        return 1.0 if (first3 or last5) else 0.0
    return nxt.map(is_tom).fillna(0.0)


def crash_w(c, look=10, th=-0.20, hold=15):
    r10 = c.pct_change(look)
    sig = (r10 <= th) & r10.notna()
    w = pd.Series(0.0, index=c.index)
    idxs = np.flatnonzero(sig.values)
    for i in idxs:
        # hold i+1 .. i+hold (target at i, i+1, ... i+hold-1 applied t+1 => held i+1..i+hold)
        a, b = i, min(i + hold, len(w))  # w[i : i+hold] = 1  (applied next day starts i+1, last hold day i+hold)
        w.iloc[a:b] = 1.0
    return w


def main():
    bh = bh_btc()
    vm = vol_matched_btc(1.0, VT, CAP)
    D = D_()
    c, _, _, f = btc_frame()
    e = D["ETH"].close.astype(float).reindex(c.index)
    g = D["gold"].reindex(c.index)
    rc = c.pct_change().fillna(0)
    re = e.pct_change().fillna(0)

    # R0241 breadth
    print("breadth...", flush=True)
    br = um_breadth()
    sma50 = c.rolling(50, min_periods=50).mean()
    br_al = br.reindex(c.index)
    w241 = ((br_al >= 0.50) & br_al.notna() & (c > sma50) & sma50.notna()).astype(float)
    r0241, _ = apply_spot_w(w241, rc, 1.0)
    r0241_2, _ = apply_spot_w(w241, rc, 2.0)

    # R0242 dual mom 126d
    lb = 126
    rb126 = c / c.shift(lb) - 1
    re126 = e / e.shift(lb) - 1
    we = ((re126 > rb126) & (re126 > 0) & re126.notna()).astype(float)
    wb = ((rb126 >= re126) & (rb126 > 0) & rb126.notna()).astype(float)
    # if eth nan, just btc rule
    both_na = rb126.isna() | re126.isna()
    we[both_na] = 0.0
    wb[both_na] = 0.0
    r0242 = rot_ret(we, wb, rc, re.fillna(0), 1.0)
    r0242_2 = rot_ret(we, wb, rc, re.fillna(0), 2.0)

    # R0243 OI 7d change
    print("oi...", flush=True)
    oi = btc_oi().reindex(c.index)
    oi7 = oi - oi.shift(7)
    w243 = ((oi7 > 0) & oi7.notna()).astype(float)
    r0243, _ = apply_spot_w(w243, rc, 1.0)
    r0243_2, _ = apply_spot_w(w243, rc, 2.0)

    # R0244 gold and btc > SMA100
    smag = g.rolling(100, min_periods=100).mean()
    smab = c.rolling(100, min_periods=100).mean()
    w244 = ((g > smag) & smag.notna() & (c > smab) & smab.notna()).astype(float)
    r0244, _ = apply_spot_w(w244, rc, 1.0)
    r0244_2, _ = apply_spot_w(w244, rc, 2.0)

    # R0245 TOM
    w245 = tom_w(c.index)
    r0245, _ = apply_spot_w(w245, rc, 1.0)
    r0245_2, _ = apply_spot_w(w245, rc, 2.0)

    # R0246 crash rebound
    w246 = crash_w(c)
    r0246, _ = apply_spot_w(w246, rc, 1.0)
    r0246_2, _ = apply_spot_w(w246, rc, 2.0)

    # R0247 funding z
    f7 = f.rolling(FUND_LB, min_periods=FUND_LB).mean()
    mu = f7.rolling(365, min_periods=180).mean()
    sd = f7.rolling(365, min_periods=180).std()
    z = (f7 - mu) / sd.replace(0, np.nan)
    w247 = ((z <= -0.5) & z.notna()).astype(float)
    r0247, _ = apply_spot_w(w247, rc, 1.0)
    r0247_2, _ = apply_spot_w(w247, rc, 2.0)

    # R0248 risk parity
    sb = np.log(c).diff().rolling(SIG_N).std() * np.sqrt(A)
    se = np.log(e).diff().rolling(SIG_N).std() * np.sqrt(A)
    invb, inve = 1 / sb.replace(0, np.nan), 1 / se.replace(0, np.nan)
    den = invb + inve
    wb48 = (invb / den).fillna(0.0)
    we48 = (inve / den).fillna(0.0)
    ok = sb.notna() & se.notna()
    wb48 = wb48.where(ok, 0.0)
    we48 = we48.where(ok, 0.0)
    r0248 = rot_ret(we48, wb48, rc, re.fillna(0), 1.0)
    r0248_2 = rot_ret(we48, wb48, rc, re.fillna(0), 2.0)

    specs = [
        ("R0241", "UM breadth>=0.5 and BTC>SMA50", r0241, r0241_2, DEV34),
        ("R0242", "dual mom 126d BTC/ETH/cash", r0242, r0242_2, DEV33),
        ("R0243", "BTC OI 7d change>0", r0243, r0243_2, DEV_OI),
        ("R0244", "gold>SMA100 and BTC>SMA100", r0244, r0244_2, DEV33),
        ("R0245", "turn-of-month last5+first3", r0245, r0245_2, DEV33),
        ("R0246", "10d crash<=-20% then 15d", r0246, r0246_2, DEV33),
        ("R0247", "funding z<=-0.5", r0247, r0247_2, DEV_F),
        ("R0248", "BTC-ETH vol risk parity", r0248, r0248_2, DEV33),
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
        "R0241_frac_on": float(w241.mean()), "R0241_breadth_mean": float(br_al.mean(skipna=True)),
        "R0242_frac_btc": float(wb.mean()), "R0242_frac_eth": float(we.mean()),
        "R0243_frac_on": float(w243.mean()), "R0243_oi_start": str(btc_oi().index.min().date()),
        "R0244_frac_on": float(w244.mean()),
        "R0245_frac_on": float(w245.mean()),
        "R0246_frac_on": float(w246.mean()), "R0246_events": int(((c.pct_change(10) <= -0.20) & c.pct_change(10).notna()).sum()),
        "R0247_frac_on": float(w247.mean()),
        "R0248_mean_wbtc": float(wb48.mean()),
        "funding_start": "2019-09-10",
    }
    out = {
        "batch": "B40", "ids": [s[0] for s in specs], "TR0": 241, "n_trials_incl": 241 + 8,
        "HOLD_note": "exploratory, not for PASS",
        "dev_windows": {s[0]: list(s[4]) for s in specs},
        "notes": notes, "rows": rows,
    }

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
    ax.set_yscale("log")
    ax.set_title("B40 HOLD equity (log, start=1) vs B&H / controls")
    ax.legend(fontsize=7, ncol=3); ax.grid(True, alpha=0.3)
    ax = axes[1]
    for lab, s in series:
        x = window(s, HOLD)
        if len(x) < 5:
            continue
        eq = (1 + x).cumprod()
        ax.plot(eq.index, (eq / eq.cummax() - 1).values, label=lab, lw=1.0)
    ax.set_title("B40 HOLD drawdown")
    ax.legend(fontsize=7, ncol=3); ax.grid(True, alpha=0.3)
    ax = axes[2]
    labels, c1d, c2d, c1h, c2h, cbh, cvm = [], [], [], [], [], [], []
    for row in rows:
        labels.append(row["id"])
        c1d.append(row["DEV"]["cagr"] * 100)
        c2d.append(row["DEV_cost2x"]["cagr"] * 100)
        c1h.append(row["HOLD"]["cagr"] * 100)
        c2h.append(row["HOLD_cost2x"]["cagr"] * 100)
        cbh.append(row["DEV_bh"]["cagr"] * 100)
        cvm.append(row["DEV_vm"]["cagr"] * 100)
    x = np.arange(len(labels)); w = 0.12
    ax.bar(x - 2.5 * w, c1d, w, label="DEV 1x")
    ax.bar(x - 1.5 * w, c2d, w, label="DEV 2x cost")
    ax.bar(x - 0.5 * w, c1h, w, label="HOLD 1x")
    ax.bar(x + 0.5 * w, c2h, w, label="HOLD 2x cost")
    ax.bar(x + 1.5 * w, cbh, w, label="DEV B&H")
    ax.bar(x + 2.5 * w, cvm, w, label="DEV vol-match")
    ax.axhline(0, color="k", lw=0.6)
    ax.set_xticks(x); ax.set_xticklabels(labels)
    ax.set_ylabel("CAGR %")
    ax.set_title("B40 CAGR 1x/2x vs B&H and vol-match (HOLD exploratory)")
    ax.legend(fontsize=8, ncol=3); ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig("/workspace/coin/charts/b40_overview.png", dpi=120)
    plt.close()
    os.makedirs("/workspace/ai-memory/projects/coin/charts", exist_ok=True)
    shutil.copy("/workspace/coin/charts/b40_overview.png", "/workspace/ai-memory/projects/coin/charts/b40_overview.png")

    for row in rows:
        row.pop("_rd", None)
    with open("/workspace/coin/results_b40.json", "w") as fh:
        json.dump(out, fh, indent=2, default=str)
    os.makedirs("/workspace/ai-memory/projects/coin/results", exist_ok=True)
    shutil.copy("/workspace/coin/results_b40.json", "/workspace/ai-memory/projects/coin/results/results_b40.json")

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
