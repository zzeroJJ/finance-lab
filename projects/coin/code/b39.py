"""B39 R0233-R0240: preregistered tests. Run only after prereg commit."""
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
from b37 import _liq_ret, btc_frame, vol_matched_btc, bh_btc, FEE_UM, FEE_SPOT, BOOT_B, BOOT_BL
from b38 import window, pack, HOLD, DEV_F, VT, CAP, SMA_MON, SMA_X, FUND_LB, SIG_N, verdict

WD = 4  # Friday
MIN_AGE = 60
SMA_200, SMA_100 = 200, 100
VOL_TH = 0.60
TOP_TREND, TOP_LV, N_LV = 20, 50, 10


def month_end_on(c):
    sma = c.rolling(SMA_MON, min_periods=SMA_MON).mean()
    is_me = c.index == c.index.to_series().groupby(c.index.to_period("M")).transform("max")
    raw = (c > sma).astype(float)
    on = raw.where(is_me).ffill()
    on[sma.isna()] = 0.0
    return on.fillna(0.0)


def halloween_w(idx):
    return pd.Series(idx.month.isin([11, 12, 1, 2, 3, 4]).astype(float), index=idx)


def apply_spot_w(w, r, fm, two_sided=False):
    w = w.fillna(0.0)
    wh = w.shift().fillna(0)
    turn = w.diff().abs().fillna(0)
    if two_sided:
        turn = turn * 2.0  # only meaningful for 0<->1 asset flips already in |dw|; for single asset leave False
    ret = wh * r - turn.shift().fillna(0) * FEE_SPOT * fm
    return ret.fillna(0), wh


def rot_weights(gate_btc_sma=None, gate_r0228=False):
    D = D_()
    b, e = D["BTC"].close.astype(float), D["ETH"].close.astype(float)
    idx = b.index.intersection(e.index)
    b, e = b.reindex(idx), e.reindex(idx)
    xr = e / b
    sma_x = xr.rolling(SMA_X, min_periods=SMA_X).mean()
    we = (xr > sma_x).astype(float)
    we[sma_x.isna()] = 0.0
    wb = 1.0 - we
    wb[sma_x.isna()] = 1.0
    if gate_btc_sma is not None:
        smab = b.rolling(gate_btc_sma, min_periods=gate_btc_sma).mean()
        ok = (b > smab) & smab.notna()
        we = we.where(ok, 0.0)
        wb = wb.where(ok, 0.0)
    if gate_r0228:
        on = month_end_on(b).reindex(idx).fillna(0)
        we = we * on
        wb = wb * on
    return we, wb, b.pct_change().fillna(0), e.pct_change().fillna(0)


def rot_ret(we, wb, rb, re, fm):
    # two-sided: |d we| + |d wb| (cash or asset switch)
    w_e_h, w_b_h = we.shift().fillna(0), wb.shift().fillna(0)
    turn = we.diff().abs().fillna(0) + wb.diff().abs().fillna(0)
    ret = w_e_h * re + w_b_h * rb - turn.shift().fillna(0) * FEE_SPOT * fm
    return ret.fillna(0)


def r0234_w():
    c, h, l, f = btc_frame()
    f7 = f.rolling(FUND_LB, min_periods=FUND_LB).mean()
    sma = c.rolling(SMA_200, min_periods=SMA_200).mean()
    fund_on = (f7 <= 0) & f7.notna()
    trend_on = (c > sma) & sma.notna()
    w = (fund_on | trend_on).astype(float)
    return w, c.pct_change().fillna(0)


def r0228_w():
    c, _, _, _ = btc_frame()
    return month_end_on(c), c.pct_change().fillna(0)


def r0232_w():
    c, _, _, f = btc_frame()
    f7 = f.rolling(FUND_LB, min_periods=FUND_LB).mean()
    w = (f7 <= 0).astype(float)
    w[f7.isna()] = 0.0
    return w, c.pct_change().fillna(0)


def r0238_w():
    c, _, _, _ = btc_frame()
    sma = c.rolling(SMA_100, min_periods=SMA_100).mean()
    sig = np.log(c).diff().rolling(SIG_N).std() * np.sqrt(A)
    trend = (c > sma) & sma.notna()
    w = pd.Series(0.0, index=c.index)
    w[trend & sig.notna() & (sig <= VOL_TH)] = 1.0
    w[trend & sig.notna() & (sig > VOL_TH)] = 0.5
    return w, c.pct_change().fillna(0)


def um_weekly(kind, fm=1.0):
    P = panels()
    C, F, Q = P["close"], P["fund"].reindex(P["close"].index), P["qv"]
    R = C.pct_change(fill_method=None)
    age = C.notna().cumsum()
    qv30 = Q.rolling(30, min_periods=20).mean()
    vol30 = np.log(C).diff().rolling(30, min_periods=20).std()
    sma100 = C.rolling(SMA_100, min_periods=SMA_100).mean()
    dates = C.index[(C.index >= pd.Timestamp("2020-01-01")) & (C.index.weekday == WD)]
    W = {}
    n_reb = 0
    for t in dates:
        ok = (age.loc[t] >= MIN_AGE) & C.loc[t].notna()
        if kind == "trend":
            pool = qv30.loc[t][ok].dropna().nlargest(TOP_TREND).index
            pick = [c for c in pool if sma100.loc[t, c] == sma100.loc[t, c] and C.loc[t, c] > sma100.loc[t, c]]
        elif kind == "lowvol":
            pool = qv30.loc[t][ok].dropna().nlargest(TOP_LV).index
            vs = vol30.loc[t].reindex(pool).dropna()
            vs = vs[vs > 0]
            pick = list(vs.nsmallest(N_LV).index)
            if len(pick) < 3:
                pick = []
        else:
            raise KeyError(kind)
        w = pd.Series(0.0, index=C.columns)
        if pick:
            w.loc[pick] = 1.0 / len(pick)
        W[t] = w
        n_reb += 1
    if not W:
        return pd.Series(dtype=float), 0, 0
    Wd = pd.DataFrame(W).T.reindex(C.index)
    Wd = Wd.ffill().fillna(0.0)
    valid = C.notna()
    # target at t is last Friday's choice (ffill), held t+1
    # zero names with no close on decision? zero on hold day via Wh.where(valid)
    Wh = Wd.shift().fillna(0).where(valid, 0.0)
    turn = Wd.diff().abs().fillna(0).sum(axis=1)
    Fc = F.reindex(C.index).fillna(0)
    fund = (Wh * Fc).sum(axis=1)
    raw = (Wh * R.fillna(0)).sum(axis=1)
    ret = raw - turn.shift().fillna(0) * FEE_UM * fm - (fund.clip(lower=0) * fm + fund.clip(upper=0))
    return ret.fillna(0), n_reb, int((Wh.sum(axis=1) > 0).sum())


def align_w(*ws):
    idx = ws[0].index
    for w in ws[1:]:
        idx = idx.union(w.index)
    idx = idx.sort_values()
    return [w.reindex(idx).fillna(0.0) for w in ws]


def main():
    bh = bh_btc()
    vm = vol_matched_btc(1.0, VT, CAP)

    we33, wb33, rb, re = rot_weights(gate_btc_sma=SMA_200)
    r0233 = rot_ret(we33, wb33, rb, re, 1.0)
    r0233_2 = rot_ret(*rot_weights(gate_btc_sma=SMA_200)[:2], rb, re, 2.0)

    w34, rbtc = r0234_w()
    r0234, _ = apply_spot_w(w34, rbtc, 1.0)
    r0234_2, _ = apply_spot_w(w34, rbtc, 2.0)

    r0235, nreb5, ndays5 = um_weekly("trend", 1.0)
    r0235_2, _, _ = um_weekly("trend", 2.0)
    r0236, nreb6, ndays6 = um_weekly("lowvol", 1.0)
    r0236_2, _, _ = um_weekly("lowvol", 2.0)

    c, _, _, _ = btc_frame()
    rc = c.pct_change().fillna(0)
    w37 = halloween_w(c.index)
    r0237, _ = apply_spot_w(w37, rc, 1.0)
    r0237_2, _ = apply_spot_w(w37, rc, 2.0)

    w38, _ = r0238_w()
    r0238, _ = apply_spot_w(w38, rc, 1.0)
    r0238_2, _ = apply_spot_w(w38, rc, 2.0)

    we39, wb39, rb39, re39 = rot_weights(gate_r0228=True)
    r0239 = rot_ret(we39, wb39, rb39, re39, 1.0)
    r0239_2 = rot_ret(we39, wb39, rb39, re39, 2.0)

    w228, _ = r0228_w()
    w232, _ = r0232_w()
    w228, w232, w37a, rca = align_w(w228, w232, w37, rc)
    w40 = (w228 + w232 + w37a) / 3.0
    r0240, _ = apply_spot_w(w40, rca, 1.0)
    r0240_2, _ = apply_spot_w(w40, rca, 2.0)

    specs = [
        ("R0233", "rot + BTC SMA200 cash", r0233, r0233_2, DEV33),
        ("R0234", "fund<=0 or SMA200", r0234, r0234_2, DEV_F),
        ("R0235", "UM top20 SMA100 trend", r0235, r0235_2, DEV34),
        ("R0236", "UM top50 lowvol10", r0236, r0236_2, DEV34),
        ("R0237", "Halloween Nov-Apr BTC", r0237, r0237_2, DEV33),
        ("R0238", "SMA100 x vol regime", r0238, r0238_2, DEV33),
        ("R0239", "R0228 gate x ETH/BTC rot", r0239, r0239_2, DEV33),
        ("R0240", "eq-wt R0228+R0232+Hall", r0240, r0240_2, DEV_F),
    ]

    rows, p_raw = [], []
    rets_1x = {s[0]: s[2] for s in specs}
    for rid, name, r1, r2, dev in specs:
        rd, hd = window(r1, dev), window(r1, HOLD)
        bd, bhld = window(bh, dev), window(bh, HOLD)
        vd, vh = window(vm, dev), window(vm, HOLD)
        r2d, r2h = window(r2, dev), window(r2, HOLD)
        if len(rd) > 50 and len(bd) > 50:
            p = float(boot(rd, bd, cal, B=BOOT_B, bl=BOOT_BL)[1])
        else:
            p = 1.0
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
    sharpes = list(TR0) + [
        rows[i]["DEV"]["sharpe"] if np.isfinite(rows[i]["DEV"]["sharpe"]) else 0.0 for i in range(m)
    ]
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
        "R0235_nreb": nreb5, "R0235_days_on": ndays5,
        "R0236_nreb": nreb6, "R0236_days_on": ndays6,
        "funding_start": "2019-09-10",
        "R0234_frac_on": float(w34.mean()),
        "R0237_frac_on": float(w37.mean()),
        "R0238_mean_w": float(w38.mean()),
        "R0240_mean_w": float(w40.mean()),
    }
    out = {
        "batch": "B39",
        "ids": [s[0] for s in specs],
        "TR0": 233,
        "n_trials_incl": 233 + 8,
        "HOLD_note": "exploratory, not for PASS",
        "dev_windows": {s[0]: list(s[4]) for s in specs},
        "notes": notes,
        "rows": rows,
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
    ax.set_title("B39 HOLD equity (log, start=1) vs B&H / controls")
    ax.legend(fontsize=7, ncol=3)
    ax.grid(True, alpha=0.3)
    ax = axes[1]
    for lab, s in series:
        x = window(s, HOLD)
        if len(x) < 5:
            continue
        eq = (1 + x).cumprod()
        ax.plot(eq.index, (eq / eq.cummax() - 1).values, label=lab, lw=1.0)
    ax.set_title("B39 HOLD drawdown")
    ax.legend(fontsize=7, ncol=3)
    ax.grid(True, alpha=0.3)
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
    ax.set_title("B39 CAGR 1x/2x vs B&H and vol-match (HOLD exploratory)")
    ax.legend(fontsize=8, ncol=3)
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig("/workspace/coin/charts/b39_overview.png", dpi=120)
    plt.close()
    mem_chart = "/workspace/ai-memory/projects/coin/charts"
    os.makedirs(mem_chart, exist_ok=True)
    shutil.copy("/workspace/coin/charts/b39_overview.png", mem_chart + "/b39_overview.png")

    for row in rows:
        row.pop("_rd", None)
    os.makedirs("/workspace/coin/results", exist_ok=True)
    with open("/workspace/coin/results_b39.json", "w") as f:
        json.dump(out, f, indent=2, default=str)
    os.makedirs("/workspace/ai-memory/projects/coin/results", exist_ok=True)
    shutil.copy("/workspace/coin/results_b39.json", "/workspace/ai-memory/projects/coin/results/results_b39.json")

    for r in rows:
        def rnd(d):
            return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in d.items()}
        print(r["id"], r["verdict"],
              "DEV", rnd(r["DEV"]),
              "BH", round(r["DEV_bh"]["cagr"], 4), "VM", round(r["DEV_vm"]["cagr"], 4),
              "2x", round(r["DEV_cost2x"]["cagr"], 4) if np.isfinite(r["DEV_cost2x"]["cagr"]) else None,
              "HOLD", rnd(r["HOLD"]),
              "p", round(r["p_holm"], 4), "DSR", round(r["DSR"], 4))
    print("notes", notes)
    return out


if __name__ == "__main__":
    main()
