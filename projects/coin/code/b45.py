"""B45 R0283-R0286: predeclared ensembles. Run only after prereg commit."""
import json, warnings, os, shutil
warnings.filterwarnings("ignore")
os.chdir("/workspace/coin")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.family"] = ["Gothic A1", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

from r0001 import met, boot, sh, cal, A
from common import dsr
from b_common import D_, DEV34, tb
from tr_hist import TR0
from b37 import btc_frame, vol_matched_btc, bh_btc, BOOT_B, BOOT_BL, _liq_ret, FEE_UM, FEE_SPOT
from b38 import window, pack, HOLD, VT, CAP, verdict
from b28 import run as run_r0152, mult_for
from b6 import w29
from b39 import r0228_w, r0234_w
from b43 import r0262_weights
from b41 import align_ffill
from xs import panels, mom_score

R3_CACHE = "/workspace/coin/results/_r3_wf.pkl"
DEV = DEV34  # intersection: all members exist


def r3_target_weights():
    """xs.backtest default target Wf at close t (applied t+1). Cached."""
    if os.path.exists(R3_CACHE):
        return pd.read_pickle(R3_CACHE)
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
    os.makedirs(os.path.dirname(R3_CACHE), exist_ok=True)
    Wf.to_pickle(R3_CACHE)
    return Wf


def r0152_positions():
    """Return w_btc, w_eth, w_gold, W_xs (UM residual), ww_raw."""
    D = D_()
    c = D["BTC"].close.astype(float)
    m = mult_for("R0152", c)
    ww = (w29(c) * m.reindex(c.index).fillna(1.0)).fillna(0.0)
    Wf = r3_target_weights().reindex(c.index).fillna(0.0)
    w_btc_xs = Wf["BTCUSDT"] if "BTCUSDT" in Wf.columns else pd.Series(0.0, index=c.index)
    w_eth_xs = Wf["ETHUSDT"] if "ETHUSDT" in Wf.columns else pd.Series(0.0, index=c.index)
    drop = [x for x in ("BTCUSDT", "ETHUSDT") if x in Wf.columns]
    Wxs = Wf.drop(columns=drop) * 0.2
    w_btc = 0.8 * ww + 0.2 * w_btc_xs.reindex(c.index).fillna(0)
    w_eth = 0.2 * w_eth_xs.reindex(c.index).fillna(0)
    w_gold = pd.Series(0.0, index=c.index)
    return w_btc, w_eth, w_gold, Wxs, ww


def r0266_positions():
    D = D_()
    c = D["BTC"].close.astype(float)
    e = D["ETH"].close.astype(float).reindex(c.index)
    g = D["gold"].reindex(c.index)
    wb0, we0, wg0 = r0262_weights(c, e, g)
    fi = align_ffill("/workspace/coin/data/dfii10_fred.csv", "observation_date", "DFII10", c.index)
    smf = fi.rolling(21, min_periods=21).mean()
    w253 = ((fi < smf) & smf.notna()).astype(float)
    return (wb0 + w253) / 2, we0 / 2, wg0 / 2


def r0279_positions():
    wb, we, wg = r0266_positions()
    w34, _ = r0234_w()
    w34 = w34.reindex(wb.index).fillna(0)
    return (wb + w34) / 2, we / 2, wg / 2


def r0228_positions():
    w, _ = r0228_w()
    z = pd.Series(0.0, index=w.index)
    return w.fillna(0), z, z


def combine(alphas, members, Wxs_0152, idx):
    """alphas: list of Series or floats, members: list of (wb,we,wg) on possibly different idx."""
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
    # XS only from R0152, first member if present — caller passes xs_alpha series
    return wb, we, wg


def portfolio_ret(wb, we, wg, Wxs, fm=1.0, xs_alpha=None):
    D = D_()
    c, h, l, f = btc_frame()
    e = D["ETH"].close.astype(float).reindex(c.index)
    g = D["gold"].reindex(c.index)
    idx = c.index
    wb, we, wg = wb.reindex(idx).fillna(0), we.reindex(idx).fillna(0), wg.reindex(idx).fillna(0)
    rb, re, rg = c.pct_change().fillna(0), e.pct_change().fillna(0), g.pct_change().fillna(0)
    # XS
    P = panels()
    if Wxs is not None and len(Wxs.columns):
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
        # conservative XS liq: any name wipe of its slice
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
        liq = None

    whb, whe, whg = wb.shift().fillna(0), we.shift().fillna(0), wg.shift().fillna(0)
    turn_s = wb.diff().abs().fillna(0) + we.diff().abs().fillna(0) + wg.diff().abs().fillna(0)
    raw = whb * rb + whe * re + whg * rg
    # funding on BTC excess
    fr = f.reindex(idx)
    fr = fr.where(fr.notna(), 0.10 / A)
    fc = (whb - 1).clip(lower=0) * fr
    fund = fc + fund_xs
    ret = raw + raw_xs - turn_s.shift().fillna(0) * FEE_SPOT * fm - turn_xs.shift().fillna(0) * FEE_UM * fm
    ret = ret - (fund.clip(lower=0) * fm + fund.clip(upper=0))
    # BTC/ETH conservative liq if levered
    ret_b, liqb = _liq_ret(whb * rb, whb, l.reindex(idx), h.reindex(idx), c.shift())
    eh, el = D["ETH"].high.astype(float).reindex(idx), D["ETH"].low.astype(float).reindex(idx)
    ret_e, liqe = _liq_ret(whe * re, whe, el, eh, e.shift())
    ret = ret - whb * rb - whe * re + ret_b + ret_e
    ret = ret.where(~((ret <= -1)), -1.0)
    # cash residual T-bill
    long_g = (wb.clip(lower=0) + we.clip(lower=0) + wg.clip(lower=0)).clip(upper=1)
    cash = (1 - long_g).clip(lower=0)
    y = tb().reindex(idx).ffill().fillna(0)
    ret = ret + cash.shift().fillna(0) * y
    nliq = int((liqb.fillna(False) | liqe.fillna(False)).sum())
    return ret.fillna(0), dict(mean_wbtc=float(whb.mean()), mean_abs_btc=float(whb.abs().mean()),
                               frac_btc_gt1=float((whb.abs() > 1).mean()), mean_weth=float(whe.mean()),
                               mean_wgold=float(whg.mean()), mean_cash=float(cash.shift().fillna(0).mean()),
                               nliq=nliq)


def invvol_alphas(rets, idx, lb=60):
    """Member official 1x returns -> daily alphas at t for t+1, 60d inv vol."""
    df = pd.concat(rets, axis=1).reindex(idx)
    sig = df.rolling(lb, min_periods=lb).std()
    inv = 1 / sig.replace(0, np.nan)
    s = inv.sum(axis=1)
    a = inv.div(s, axis=0)
    # if all nan: equal
    eq = 1.0 / df.shape[1]
    a = a.fillna(eq)
    return [a.iloc[:, i] for i in range(a.shape[1])]


def main():
    print("building member positions...", flush=True)
    btc_bh = bh_btc()
    vm = vol_matched_btc(1.0, VT, CAP)
    w152 = r0152_positions()
    wb152, we152, wg152, Wxs, ww = w152
    wb266, we266, wg266 = r0266_positions()
    wb279, we279, wg279 = r0279_positions()
    wb228, we228, wg228 = r0228_positions()
    idx = D_()["BTC"].close.index

    # official member returns (for corr, charts, inv-vol)
    print("official member returns...", flush=True)
    r0152 = run_r0152("R0152", 1.0)
    from b42 import three_asset_ret
    rc = D_()["BTC"].close.astype(float).pct_change().fillna(0)
    re = D_()["ETH"].close.astype(float).reindex(rc.index).pct_change().fillna(0)
    rg = D_()["gold"].reindex(rc.index).pct_change().fillna(0)
    r0266 = three_asset_ret(wb266, we266, wg266, rc, re, rg, 1.0)
    r0279 = three_asset_ret(wb279, we279, wg279, rc, re, rg, 1.0)
    from b39 import apply_spot_w
    r0228, _ = apply_spot_w(wb228, rc, 1.0)

    mems3 = [(wb152, we152, wg152), (wb266, we266, wg266), (wb279, we279, wg279)]
    mems4 = mems3 + [(wb228, we228, wg228)]

    def alphas_const(n, idx):
        return [1.0 / n] * n

    print("ensembles...", flush=True)
    # R0283 equal 1/3
    a3 = alphas_const(3, idx)
    wb, we, wg = combine(a3, mems3, Wxs, idx)
    r0283, n283 = portfolio_ret(wb, we, wg, Wxs, 1.0, xs_alpha=1.0 / 3)
    r0283_2, _ = portfolio_ret(*combine(a3, mems3, Wxs, idx), Wxs, 2.0, xs_alpha=1.0 / 3)

    # R0284 equal 1/4
    a4 = alphas_const(4, idx)
    r0284, n284 = portfolio_ret(*combine(a4, mems4, Wxs, idx), Wxs, 1.0, xs_alpha=1.0 / 4)
    r0284_2, _ = portfolio_ret(*combine(a4, mems4, Wxs, idx), Wxs, 2.0, xs_alpha=1.0 / 4)

    # R0285 50/50 R0152 + R0266
    a2 = [0.5, 0.5]
    mems2 = [(wb152, we152, wg152), (wb266, we266, wg266)]
    r0285, n285 = portfolio_ret(*combine(a2, mems2, Wxs, idx), Wxs, 1.0, xs_alpha=0.5)
    r0285_2, _ = portfolio_ret(*combine(a2, mems2, Wxs, idx), Wxs, 2.0, xs_alpha=0.5)

    # R0286 inv-vol of 3 base official returns
    al = invvol_alphas([r0152, r0266, r0279], idx, 60)
    r0286, n286 = portfolio_ret(*combine(al, mems3, Wxs, idx), Wxs, 1.0, xs_alpha=al[0])
    r0286_2, _ = portfolio_ret(*combine(al, mems3, Wxs, idx), Wxs, 2.0, xs_alpha=al[0])

    specs = [
        ("R0283", "eq wt R0152+R0266+R0279", r0283, r0283_2, DEV, n283),
        ("R0284", "eq wt +R0228 (1/4)", r0284, r0284_2, DEV, n284),
        ("R0285", "R0152+R0266 50/50", r0285, r0285_2, DEV, n285),
        ("R0286", "inv-vol 60d of base 3", r0286, r0286_2, DEV, n286),
    ]

    bh = btc_bh
    rows, p_raw = [], []
    for rid, name, r1, r2, dev, notes_n in specs:
        rd, hd = window(r1, dev), window(r1, HOLD)
        bd, bhld = window(bh, dev), window(bh, HOLD)
        vd, vh = window(vm, dev), window(vm, HOLD)
        r2d, r2h = window(r2, dev), window(r2, HOLD)
        p = float(boot(rd, bd, cal, B=BOOT_B, bl=BOOT_BL)[1]) if len(rd) > 50 and len(bd) > 50 else 1.0
        p_raw.append(p)
        # vs R0152 alone
        r15d, r15h = window(r0152, dev), window(r0152, HOLD)
        rows.append({
            "id": rid, "name": name, "dev": list(dev),
            "DEV": pack(rd), "HOLD": pack(hd),
            "DEV_bh": pack(bd), "HOLD_bh": pack(bhld),
            "DEV_vm": pack(vd), "HOLD_vm": pack(vh),
            "DEV_cost2x": pack(r2d), "HOLD_cost2x": pack(r2h),
            "DEV_r0152": pack(r15d), "HOLD_r0152": pack(r15h),
            "p_raw": p, "_rd": rd, "exposure": notes_n,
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
        off = verdict(econ, holm[i])
        # prereg: do not promote to PASS-candidate
        if off == "PASS-candidate":
            row["verdict"] = "WATCH-selected"
            row["official_verdict_would_be"] = "PASS-candidate"
        elif off == "WATCH":
            row["verdict"] = "WATCH-selected"
        else:
            row["verdict"] = "FAIL"
        ds = dsr(row["_rd"], sharpes)
        row["DSR"] = ds["dsr"]
        row["DSR_detail"] = ds

    # correlations of official members
    def corr_block(a, b, per):
        x, y = window(a, per), window(b, per)
        i = x.index.intersection(y.index)
        return float(x.loc[i].corr(y.loc[i])) if len(i) > 20 else float("nan")

    members = {"R0152": r0152, "R0266": r0266, "R0279": r0279, "R0228": r0228}
    corr = {"DEV": {}, "HOLD": {}}
    names = list(members)
    for per_n, per in ("DEV", DEV), ("HOLD", HOLD):
        for i, ni in enumerate(names):
            for nj in names[i:]:
                corr[per_n][f"{ni}:{nj}"] = corr_block(members[ni], members[nj], per)

    # mean inv-vol weights
    mean_al = {k: float(al[i].loc[DEV[0]:DEV[1]].mean()) for i, k in enumerate(["R0152", "R0266", "R0279"])}
    mean_al_h = {k: float(al[i].loc[HOLD[0]:HOLD[1]].mean()) for i, k in enumerate(["R0152", "R0266", "R0279"])}

    notes = {
        "DEV_window": list(DEV),
        "selection_bias": "members chosen after seeing campaign HOLD; HOLD contaminated; DEV not independent",
        "overlap": "R0279 already contains 1/2 R0266; base 1/3 each => net R0152 1/3, R0266 1/2, R0234 1/6",
        "R0283_exposure": n283, "R0284_exposure": n284, "R0285_exposure": n285, "R0286_exposure": n286,
        "invvol_mean_alpha_DEV": mean_al, "invvol_mean_alpha_HOLD": mean_al_h,
        "member_corr": corr,
        "R0152_official_HOLD_cagr": float(pack(window(r0152, HOLD))["cagr"]),
    }
    out = {"batch": "B45", "ids": [s[0] for s in specs], "TR0": 283, "n_trials_incl": 287,
           "HOLD_note": "exploratory and selection-contaminated, not for PASS",
           "dev_windows": {s[0]: list(DEV) for s in specs}, "notes": notes, "rows": rows}

    os.makedirs("/workspace/coin/charts", exist_ok=True)
    fig, axes = plt.subplots(4, 1, figsize=(12, 18))
    mem_series = [("BTC B&H", bh), ("R0152", r0152), ("R0266", r0266), ("R0279", r0279), ("R0228", r0228)]
    ens_series = [(s[0] + " " + s[1], s[2]) for s in specs]

    def plot_eq(ax, per, title):
        for lab, s in mem_series + ens_series:
            x = window(s, per)
            if len(x) < 5:
                continue
            eq = (1 + x).cumprod()
            eq = eq / eq.iloc[0]
            lw = 1.8 if lab.startswith("R028") else (2.0 if lab == "BTC B&H" else 1.0)
            ax.plot(eq.index, eq.values, label=lab, lw=lw)
        ax.set_yscale("log")
        ax.set_title(title)
        ax.legend(fontsize=7, ncol=3)
        ax.grid(True, alpha=0.3)

    plot_eq(axes[0], DEV, "B45 DEV equity (log, start=1) vs B&H and members — 2020-04-13–2022-12-31")
    plot_eq(axes[1], HOLD, "B45 HOLD equity (log, start=1) vs B&H and members — exploratory / selection-biased")
    ax = axes[2]
    for lab, s in mem_series + ens_series:
        x = window(s, HOLD)
        if len(x) < 5:
            continue
        eq = (1 + x).cumprod()
        ax.plot(eq.index, (eq / eq.cummax() - 1).values, label=lab, lw=1.0)
    ax.set_title("B45 HOLD drawdown (exploratory)")
    ax.legend(fontsize=7, ncol=3)
    ax.grid(True, alpha=0.3)
    ax = axes[3]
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
    x = np.arange(len(labels)); w = 0.10
    ax.bar(x - 3.0 * w, c1d, w, label="DEV 1x")
    ax.bar(x - 2.0 * w, c2d, w, label="DEV 2x cost")
    ax.bar(x - 1.0 * w, c1h, w, label="HOLD 1x")
    ax.bar(x + 0.0 * w, c2h, w, label="HOLD 2x cost")
    ax.bar(x + 1.0 * w, cbh, w, label="DEV B&H")
    ax.bar(x + 2.0 * w, cvm, w, label="DEV vol-match")
    ax.bar(x + 3.0 * w, c15d, w, label="DEV R0152")
    ax.bar(x + 4.0 * w, c15h, w, label="HOLD R0152")
    ax.axhline(0, color="k", lw=0.6)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("CAGR %")
    ax.set_title("B45 CAGR 1x/2x vs B&H, vol-match, and R0152 (HOLD exploratory)")
    ax.legend(fontsize=7, ncol=4)
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig("/workspace/coin/charts/b45_overview.png", dpi=120)
    plt.close()
    os.makedirs("/workspace/ai-memory/projects/coin/charts", exist_ok=True)
    shutil.copy("/workspace/coin/charts/b45_overview.png", "/workspace/ai-memory/projects/coin/charts/b45_overview.png")

    for row in rows:
        row.pop("_rd", None)
    with open("/workspace/coin/results_b45.json", "w") as fh:
        json.dump(out, fh, indent=2, default=str)
    os.makedirs("/workspace/ai-memory/projects/coin/results", exist_ok=True)
    shutil.copy("/workspace/coin/results_b45.json", "/workspace/ai-memory/projects/coin/results/results_b45.json")

    for r in rows:
        def rnd(d):
            return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in d.items()}
        print(r["id"], r["verdict"], "DEV", rnd(r["DEV"]),
              "BH", round(r["DEV_bh"]["cagr"], 4), "VM", round(r["DEV_vm"]["cagr"], 4),
              "R0152d", round(r["DEV_r0152"]["cagr"], 4),
              "2x", round(r["DEV_cost2x"]["cagr"], 4),
              "HOLD", rnd(r["HOLD"]), "R0152h", round(r["HOLD_r0152"]["cagr"], 4),
              "p", round(r["p_holm"], 4), "DSR", round(r["DSR"], 4),
              "exp", r["exposure"])
    print("corr", json.dumps(corr, indent=2))
    print("invvol alpha DEV", mean_al, "HOLD", mean_al_h)
    return out


if __name__ == "__main__":
    main()
