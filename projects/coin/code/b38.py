"""B38 R0229-R0232: preregistered tests. Run only after prereg commit."""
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
from b37 import (
    cagr_stat, _liq_ret, btc_frame, vol_matched_btc, bh_btc,
    FEE_UM, FEE_SPOT, BOOT_B, BOOT_BL,
)

HOLD = ("2023-01-01", "2026-10-31")
DEV_F = ("2019-10-01", "2022-12-31")  # R0232: funding available after 2019-09-10 + 7d
VT, CAP = 0.40, 2.0
SMA_MON, SMA_X = 365, 20
HOLD_N, SIG_N = 5, 30
FUND_LB = 7

def window(r, per):
    a, b = per
    x = r.loc[a:b].dropna()
    return x[np.isfinite(x)]

def pack(x):
    if len(x) < 20:
        return {"cagr": float("nan"), "sharpe": float("nan"), "mdd": float("nan"),
                "calmar": float("nan"), "n": int(len(x))}
    m = met(x)
    return {"cagr": m["cagr"], "sharpe": m["sharpe"], "mdd": m["mdd"],
            "calmar": m["calmar"], "n": int(len(x))}

def apply_spot(w, ret, fm, liq_ohlc=None):
    """w at t close -> held t+1. Optional (low, high, prev_close) for liq."""
    wh = w.shift().fillna(0)
    turn = w.diff().abs().fillna(0)
    out = wh * ret - turn.shift().fillna(0) * FEE_SPOT * fm
    nliq = 0
    if liq_ohlc is not None:
        low, high, pc = liq_ohlc
        out, liq = _liq_ret(out, wh, low, high, pc)
        nliq = int(liq.fillna(False).sum())
    return out.fillna(0), nliq, wh

def r0228_family(kind, fm=1.0):
    """kind in {vt2, unlev, fix2}. Monthly close>SMA365 risk-on, then size rule."""
    c, h, l, f = btc_frame()
    sma = c.rolling(SMA_MON, min_periods=SMA_MON).mean()
    # month-end signal: last bar of each month; ffill until next month-end
    me = sma.groupby(sma.index.to_period("M")).transform(lambda s: s.iloc[-1] if len(s) else np.nan)
    ce = c.groupby(c.index.to_period("M")).transform(lambda s: s.iloc[-1] if len(s) else np.nan)
    # signal decided at month-end close only; during month use last decided value
    raw_on = (ce > me).astype(float)
    # only "lock" at month end: set on at month-end dates, ffill
    is_me = c.index == c.index.to_series().groupby(c.index.to_period("M")).transform("max")
    on = raw_on.where(is_me).ffill()
    on[sma.isna()] = 0.0
    sig = np.log(c).diff().rolling(SIG_N).std() * np.sqrt(A)
    if kind == "vt2":
        w = (VT / sig).clip(0, CAP)
        w[sig.isna()] = 0.0
        w = w * on
    elif kind == "unlev":
        w = on.copy()
    elif kind == "fix2":
        w = on * CAP
    else:
        raise KeyError(kind)
    w = w.fillna(0)
    r = c.pct_change().fillna(0)
    turn = w.diff().abs().fillna(0)
    wh = w.shift().fillna(0)
    fr = f.where(f.notna(), 0.10 / A)
    fc = (wh - 1).clip(lower=0) * fr
    ret = wh * r - turn.shift().fillna(0) * FEE_SPOT * fm - (fc.clip(lower=0) * fm + fc.clip(upper=0))
    ret, liq = _liq_ret(ret, wh, l, h, c.shift())
    return ret.fillna(0), int(liq.fillna(False).sum())

def eth_btc_rot(fm=1.0):
    D = D_()
    b, e = D["BTC"].close.astype(float), D["ETH"].close.astype(float)
    idx = b.index.intersection(e.index)
    b, e = b.reindex(idx), e.reindex(idx)
    xr = (e / b)
    sma = xr.rolling(SMA_X, min_periods=SMA_X).mean()
    on_eth = (xr > sma).astype(float)
    on_eth[sma.isna()] = 0.0  # warmup: default BTC (on_eth=0)
    # after warmup, always fully invested: w_eth + w_btc = 1
    we = on_eth.copy()
    we[sma.isna()] = 0.0
    wb = 1.0 - we
    wb[sma.isna()] = 1.0  # warmup stay in BTC (or 0?). prereg: no cash once live. warmup BTC ok.
    rb, re = b.pct_change().fillna(0), e.pct_change().fillna(0)
    # turnover = |Δw_eth| + |Δw_btc| = 2*|Δw_eth| when flipping 100%; fee once on the notional switched
    # charge FEE * |Δw_eth| (one-side switch of the book)
    w_e_h, w_b_h = we.shift().fillna(0), wb.shift().fillna(0)
    turn = we.diff().abs().fillna(0) * 2  # sell + buy on a 100/0 flip
    ret = w_e_h * re + w_b_h * rb - turn.shift().fillna(0) * FEE_SPOT * fm
    return ret.fillna(0), int((turn > 0.5).sum())

def fifty_fifty(fm=1.0):
    D = D_()
    b, e = D["BTC"].close.astype(float), D["ETH"].close.astype(float)
    idx = b.index.intersection(e.index)
    rb, re = b.reindex(idx).pct_change().fillna(0), e.reindex(idx).pct_change().fillna(0)
    w = pd.Series(0.5, index=idx)
    # daily 50/50: turnover from drift; fee on both legs' rebalance
    # approximate: each day weights drift by returns, rebalance back; two-sided turnover
    # use: held 0.5/0.5 every day, turn ≈ |0.5*rb - 0.5*re| / 1  * 2? Standard:
    # end weights: 0.5*(1+rb) and 0.5*(1+re) over (1+0.5rb+0.5re); trade to 0.5
    port = 0.5 * rb + 0.5 * re
    we_end = 0.5 * (1 + re) / (1 + port.replace(-1, np.nan))
    turn = (we_end - 0.5).abs() * 2  # both legs
    turn = turn.fillna(0)
    # fee charged next? turn measured at close t applied immediately at close; conservative: same day
    ret = port - turn * FEE_SPOT * fm
    return ret.fillna(0)

def new_listing(fm=1.0):
    P = panels()
    C, H, L, F = P["close"], P["high"], P["low"], P["fund"].reindex(P["close"].index)
    R = C.pct_change(fill_method=None)
    first = C.apply(lambda s: s.first_valid_index())
    tmin = C.index.min()
    # W[t] = target at close t for t+1 hold
    W = pd.DataFrame(0.0, index=C.index, columns=C.columns)
    active_by_date = {d: [] for d in C.index}
    loc = {d: i for i, d in enumerate(C.index)}
    n_sig = 0
    skipped_left = 0
    for col, t0 in first.items():
        if pd.isna(t0):
            continue
        if t0 == tmin:
            skipped_left += 1
            continue
        i0 = loc[t0]
        # held bars: i0+1 .. i0+HOLD_N inclusive
        for k in range(1, HOLD_N + 1):
            j = i0 + k
            if j >= len(C.index):
                break
            active_by_date[C.index[j]].append(col)
        n_sig += 1
    # target W at t = equal weight of names held on t+1
    dates = list(C.index)
    for i, t in enumerate(dates[:-1]):
        names = active_by_date[dates[i + 1]]
        if not names:
            continue
        n = len(names)
        for col in names:
            W.at[t, col] = 1.0 / n
    Wh = W.shift().fillna(0)
    # do not ffill: already explicit; zero names with no close that day
    valid = C.notna()
    Wh = Wh.where(valid, 0.0)
    turn = W.diff().abs().fillna(0).sum(axis=1)
    # funding: pay when long; missing fund=0
    Fc = F.reindex(C.index).fillna(0)
    fund = (Wh * Fc).sum(axis=1)
    raw = (Wh * R.fillna(0)).sum(axis=1)
    ret = raw - turn.shift().fillna(0) * FEE_UM * fm - (fund.clip(lower=0) * fm + fund.clip(upper=0))
    # conservative portfolio liq: if any name's adverse move vs prev close breaches 1/w_i-0.5%, wipe that leg (-w)
    # and if that would bankrupt book, -100%. Use: if sum of wiped notionals + remaining PnL <= -1, -100%;
    # simpler prereg-consistent: if ANY position with w_i>0 is liquidated and |w_i|>=1, or residual equity<=0.
    # Per-name: if liq, that name contributes -1 * |w| instead of w*r (lose the allocated slice).
    pc = C.shift()
    # long-only
    th = 1 / Wh.replace(0, np.inf) - 0.005
    adv = L / pc - 1
    liq = (Wh > 0) & (adv <= -th)
    # replace liquidated name returns: portfolio add ( -Wh - Wh*R ) = -Wh*(1+R) extra vs raw... 
    # name PnL should be -Wh (lose the slice), not Wh*R
    extra = ((-Wh) - Wh * R.fillna(0)).where(liq, 0).sum(axis=1)
    ret = ret + extra
    # if remaining equity after liqs <=0, set -100%
    # start-of-day equity=1, after name-level wipes:
    slice_loss = Wh.where(liq, 0).sum(axis=1)
    ret = ret.where(slice_loss < 1.0, -1.0)
    nliq = int((liq.any(axis=1)).sum())
    return ret.fillna(0), nliq, n_sig, skipped_left

def funding_spot_filter(fm=1.0):
    c, h, l, f = btc_frame()
    # daily summed funding: f in D_() is already daily? Check
    # btc_frame uses D['fBTC'] — typically daily sum already in prior batches
    f7 = f.rolling(FUND_LB, min_periods=FUND_LB).mean()
    on = (f7 <= 0).astype(float)
    on[f7.isna()] = 0.0
    w = on
    r = c.pct_change().fillna(0)
    ret, nliq, _ = apply_spot(w, r, fm, liq_ohlc=None)  # no leverage
    return ret, int((w.shift().fillna(0) > 0).sum()), int(f7.notna().sum())

def verdict(econ, p_holm):
    if econ and p_holm < 0.20:
        return "PASS-candidate"
    if econ:
        return "WATCH"
    return "FAIL"

def main():
    bh = bh_btc()
    vm = vol_matched_btc(1.0, VT, CAP)
    r0229, nliq229 = r0228_family("vt2", 1.0)
    r0229_2, _ = r0228_family("vt2", 2.0)
    unlev, _ = r0228_family("unlev", 1.0)
    fix2, nliq_fix = r0228_family("fix2", 1.0)
    r0230, nflip = eth_btc_rot(1.0)
    r0230_2, _ = eth_btc_rot(2.0)
    ff = fifty_fifty(1.0)
    r0231, nliq231, nsig, skipL = new_listing(1.0)
    r0231_2, _, _, _ = new_listing(2.0)
    r0232, ndays_on, nfund = funding_spot_filter(1.0)
    r0232_2, _, _ = funding_spot_filter(2.0)

    specs = [
        ("R0229", "vol-target R0228 cap2x", r0229, r0229_2, DEV33, {"unlev_R0228": unlev, "fix2x": fix2}),
        ("R0230", "ETH/BTC SMA20 rotation", r0230, r0230_2, DEV33, {"fifty50": ff}),
        ("R0231", "UM new-listing 5d drift", r0231, r0231_2, DEV34, {}),
        ("R0232", "funding<=0 spot filter", r0232, r0232_2, DEV_F, {}),
    ]

    rows = []
    p_raw = []
    for rid, name, r1, r2, dev, extra in specs:
        rd, hd = window(r1, dev), window(r1, HOLD)
        bd, bhld = window(bh, dev), window(bh, HOLD)
        vd, vh = window(vm, dev), window(vm, HOLD)
        r2d, r2h = window(r2, dev), window(r2, HOLD)
        # bootstrap p: calmar(strat)-calmar(bh)
        if len(rd) > 50 and len(bd) > 50:
            p_cal = boot(rd, bd, cal, B=BOOT_B, bl=BOOT_BL)
            p = float(p_cal[1])
        else:
            p_cal = (float("nan"), 1.0)
            p = 1.0
        p_raw.append(p)
        rows.append({
            "id": rid, "name": name, "dev": list(dev),
            "DEV": pack(rd), "HOLD": pack(hd),
            "DEV_bh": pack(bd), "HOLD_bh": pack(bhld),
            "DEV_vm": pack(vd), "HOLD_vm": pack(vh),
            "DEV_cost2x": pack(r2d), "HOLD_cost2x": pack(r2h),
            "p_raw": p,
            "_rd": rd,
            "extra": {k: {"DEV": pack(window(v, dev)), "HOLD": pack(window(v, HOLD))} for k, v in extra.items()},
        })

    # Holm
    m = len(p_raw)
    order = np.argsort(p_raw)
    holm = [None] * m
    prev = 0.0
    for rank, i in enumerate(order):
        adj = min(1.0, p_raw[i] * (m - rank))
        adj = max(adj, prev)
        holm[i] = float(adj)
        prev = adj
    sharpes = list(TR0) + [rows[i]["DEV"]["sharpe"] if np.isfinite(rows[i]["DEV"]["sharpe"]) else 0.0 for i in range(m)]
    for i, row in enumerate(rows):
        d = row["DEV"]
        bd, vd = row["DEV_bh"], row["DEV_vm"]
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

    out = {
        "batch": "B38",
        "ids": ["R0229", "R0230", "R0231", "R0232"],
        "TR0": 229,
        "n_trials_incl": 229 + 4,
        "HOLD_note": "exploratory, not for PASS",
        "dev_windows": {"R0229": list(DEV33), "R0230": list(DEV33), "R0231": list(DEV34), "R0232": list(DEV_F)},
        "notes": {
            "R0229_nliq": nliq229, "fix2_nliq": nliq_fix,
            "R0230_flips": nflip,
            "R0231_nliq_days": nliq231, "R0231_n_signals": nsig, "R0231_skipped_left_censor": skipL,
            "R0232_days_on_all": ndays_on, "R0232_funding_obs": nfund,
            "funding_start": "2019-09-10",
        },
        "rows": rows,
    }

    # charts
    os.makedirs("/workspace/coin/charts", exist_ok=True)
    fig, axes = plt.subplots(3, 1, figsize=(12, 14))
    # equity log HOLD
    ax = axes[0]
    series = [("BTC B&H", bh), ("vol-match 40% cap2", vm),
              ("R0229 vt-R0228", r0229), ("R0228 unlev", unlev), ("R0228 fix2x", fix2),
              ("R0230 ETH/BTC rot", r0230), ("50/50", ff),
              ("R0231 listing", r0231), ("R0232 fund filter", r0232)]
    for lab, s in series:
        x = window(s, HOLD)
        if len(x) < 5:
            continue
        eq = (1 + x).cumprod()
        eq = eq / eq.iloc[0]
        ax.plot(eq.index, eq.values, label=lab, lw=1.1)
    ax.set_yscale("log")
    ax.set_title("B38 HOLD equity (log, start=1) vs B&H / controls")
    ax.legend(fontsize=8, ncol=3)
    ax.grid(True, alpha=0.3)
    # drawdown HOLD
    ax = axes[1]
    for lab, s in series:
        x = window(s, HOLD)
        if len(x) < 5:
            continue
        eq = (1 + x).cumprod()
        dd = eq / eq.cummax() - 1
        ax.plot(dd.index, dd.values, label=lab, lw=1.0)
    ax.set_title("B38 HOLD drawdown")
    ax.legend(fontsize=8, ncol=3)
    ax.grid(True, alpha=0.3)
    # CAGR bars DEV/HOLD 1x/2x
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
    x = np.arange(len(labels))
    w = 0.12
    ax.bar(x - 2.5 * w, c1d, w, label="DEV 1x")
    ax.bar(x - 1.5 * w, c2d, w, label="DEV 2x cost")
    ax.bar(x - 0.5 * w, c1h, w, label="HOLD 1x")
    ax.bar(x + 0.5 * w, c2h, w, label="HOLD 2x cost")
    ax.bar(x + 1.5 * w, cbh, w, label="DEV B&H")
    ax.bar(x + 2.5 * w, cvm, w, label="DEV vol-match")
    ax.axhline(0, color="k", lw=0.6)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("CAGR %")
    ax.set_title("B38 CAGR 1x/2x vs B&H and vol-match (HOLD exploratory)")
    ax.legend(fontsize=8, ncol=3)
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig("/workspace/coin/charts/b38_overview.png", dpi=120)
    plt.close()

    # also copy equity-only just in case
    mem_chart = "/workspace/ai-memory/projects/coin/charts"
    os.makedirs(mem_chart, exist_ok=True)
    shutil.copy("/workspace/coin/charts/b38_overview.png", mem_chart + "/b38_overview.png")

    for row in rows:
        row.pop("_rd", None)
    os.makedirs("/workspace/coin/results", exist_ok=True)
    with open("/workspace/coin/results_b38.json", "w") as f:
        json.dump(out, f, indent=2, default=str)
    shutil.copy("/workspace/coin/results_b38.json", "/workspace/ai-memory/projects/coin/results/results_b38.json")
    print(json.dumps({k: ({"verdict": r["verdict"], "DEV": r["DEV"], "HOLD": r["HOLD"],
                           "p_holm": r["p_holm"], "DSR": r["DSR"], "DEV_bh": r["DEV_bh"]["cagr"],
                           "DEV_vm": r["DEV_vm"]["cagr"], "DEV_2x": r["DEV_cost2x"]["cagr"]}
                          if k == "x" else None) for k in []}) or "")
    for r in rows:
        print(r["id"], r["verdict"],
              "DEV", {k: round(r["DEV"][k], 4) if isinstance(r["DEV"][k], float) else r["DEV"][k] for k in r["DEV"]},
              "BH", round(r["DEV_bh"]["cagr"], 4), "VM", round(r["DEV_vm"]["cagr"], 4),
              "2x", round(r["DEV_cost2x"]["cagr"], 4) if np.isfinite(r["DEV_cost2x"]["cagr"]) else None,
              "HOLD", {k: round(r["HOLD"][k], 4) if isinstance(r["HOLD"][k], float) else r["HOLD"][k] for k in r["HOLD"]},
              "p", round(r["p_holm"], 4), "DSR", round(r["DSR"], 4))
    print("notes", out["notes"])
    return out

if __name__ == "__main__":
    main()
