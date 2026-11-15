"""B37 R0224-R0228: preregistered return-seeking tests. Run only after prereg commit."""
import json, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.family"] = ["Gothic A1", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

from r0001 import met, boot, sh, cal, A
from common import dsr
from b4 import judge as judge_c003
from b_common import D_, HOLD as HOLD_OLD, DEV33, DEV34
from xs import panels
from tr_hist import TR0
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)

HOLD = ("2023-01-01", "2026-10-31")
FEE_UM, FEE_SPOT = 0.0005, 0.001
VT, KCAP, N_LEGS, TOPLIQ, MIN_AGE, WD = 0.40, 1.5, 10, 50, 60, 6
LB_MOM, LB_FUND = 28, 7
SMA_PYR, ATR_N, ADD_ATR, CAP_PYR = 100, 20, 1.0, 3.0
SMA_MON = 365
BOOT_B, BOOT_BL = 10000, 30

def cagr_stat(x):
    eq = (1 + x).cumprod()
    if (eq <= 0).any() or len(x) == 0:
        return -1.0
    return float(eq.iloc[-1] ** (A / len(x)) - 1)

def _liq_ret(ret, wh, low, high, pc):
    """Conservative daily wipe if adverse OHLC vs prev close breaches 1/L-0.5%."""
    L = wh.abs()
    th = 1 / L.replace(0, np.inf) - 0.005
    adv = np.where(wh > 0, low / pc - 1, np.where(wh < 0, -(high / pc - 1), 0))
    liq = (wh != 0) & (adv <= -th)
    out = ret.copy()
    out[liq] = -1.0
    return out, pd.Series(liq, index=ret.index)

def btc_frame():
    D = D_()
    b = D["BTC"]
    c, h, l = b.close.astype(float), b.high.astype(float), b.low.astype(float)
    f = D["fBTC"].reindex(c.index)
    return c, h, l, f

def vol_matched_btc(fm=1.0, vt=VT, cap=3.0):
    c, h, l, f = btc_frame()
    sig = np.log(c).diff().rolling(30).std() * np.sqrt(A)
    w = (vt / sig).clip(0, cap)
    w[sig.isna()] = 0.0
    wh = w.shift().fillna(0)
    r = c.pct_change().fillna(0)
    turn = w.diff().abs().fillna(0)
    fr = f.where(f.notna(), 0.10 / A)
    fc = (wh - 1).clip(lower=0) * fr
    ret = wh * r - turn.shift().fillna(0) * FEE_SPOT * fm - (fc.clip(lower=0) * fm + fc.clip(upper=0))
    ret, liq = _liq_ret(ret, wh, l, h, c.shift())
    return ret

def fixed_lev_btc(L=3.0, fm=1.0):
    c, h, l, f = btc_frame()
    w = pd.Series(float(L), c.index)
    w[c.isna()] = 0.0
    wh = w.shift().fillna(0)
    r = c.pct_change().fillna(0)
    turn = w.diff().abs().fillna(0)
    fr = f.where(f.notna(), 0.10 / A)
    fc = (wh - 1).clip(lower=0) * fr
    ret = wh * r - turn.shift().fillna(0) * FEE_SPOT * fm - (fc.clip(lower=0) * fm + fc.clip(upper=0))
    ret, liq = _liq_ret(ret, wh, l, h, c.shift())
    return ret

def bh_btc():
    return D_()["BTC"].close.pct_change().fillna(0)

def um_xs(score_kind, fm=1.0):
    """PIT weekly L/S. Delist: do not ffill weights after last valid close."""
    P = panels()
    C, H, L, Q, F = P["close"], P["high"], P["low"], P["qv"], P["fund"].reindex(P["close"].index)
    R = C.pct_change(fill_method=None)
    # age: cumulative valid observations (listing left-censor)
    age = C.notna().cumsum()
    qv30 = Q.rolling(30, min_periods=20).mean()
    vol30 = np.log(C).diff().rolling(30, min_periods=20).std()
    if score_kind == "mom":
        sc_all = C / C.shift(LB_MOM) - 1
    elif score_kind == "rev":
        sc_all = -(C / C.shift(LB_MOM) - 1)
    elif score_kind == "fund":
        sc_all = -F.rolling(LB_FUND, min_periods=3).mean()
    else:
        raise KeyError(score_kind)
    dates = C.index[(C.index >= pd.Timestamp("2020-01-01")) & (C.index.weekday == WD)]
    W = {}
    for t in dates:
        if t not in C.index:
            continue
        ok = (age.loc[t] >= MIN_AGE) & C.loc[t].notna()
        liq = qv30.loc[t][ok].dropna().nlargest(TOPLIQ).index
        sc = sc_all.loc[t].reindex(liq).dropna()
        if len(sc) < 2 * N_LEGS:
            W[t] = pd.Series(0.0, index=C.columns)
            continue
        sc = sc.sort_values()
        lo, hi = sc.index[:N_LEGS], sc.index[-N_LEGS:]
        w = pd.Series(0.0, index=C.columns)
        iv = 1 / vol30.loc[t, hi].replace(0, np.nan)
        if iv.notna().any():
            w[hi] = iv / iv.sum()
        ivs = 1 / vol30.loc[t, lo].replace(0, np.nan)
        if ivs.notna().any():
            w[lo] = -ivs / ivs.sum()
        W[t] = w
    if not W:
        return pd.Series(dtype=float)
    Wd = pd.DataFrame(W).T.reindex(C.index)
    # ffill only between rebalances, then zero names with no close that day (delist/gap exit)
    Wd = Wd.ffill().fillna(0)
    Wd = Wd.where(C.notna(), 0.0)
    # unscaled book for k
    Wh0 = Wd.shift().fillna(0)
    base = (Wh0 * R.fillna(0)).sum(1)
    k = pd.Series(np.nan, index=C.index)
    for t in W:
        h = base.loc[:t].iloc[-60:]
        s = h.std() * np.sqrt(A)
        k[t] = np.clip(VT / s, 0, KCAP) if len(h) >= 60 and s and s > 0 else 1.0
    k = k.ffill().fillna(0)
    Wf = Wd.mul(k, axis=0)
    Wf = Wf.where(C.notna(), 0.0)
    Wh = Wf.shift().fillna(0)
    turn = Wf.diff().abs().sum(1).fillna(0)
    # funding: missing rate = 0; cost2x only on paid (positive) funding
    FP = Wh * F.fillna(0)
    fund = (FP.clip(lower=0) * fm + FP.clip(upper=0)).sum(1)
    ret = (Wh * R.fillna(0)).sum(1) - turn.shift().fillna(0) * FEE_UM * fm - fund
    # portfolio conservative liquidation using name OHLC
    pc = C.shift()
    adv = (Wh.clip(lower=0) * (L / pc - 1).fillna(0)).sum(1) + ((-Wh.clip(upper=0)) * (-(H / pc - 1)).fillna(0)).sum(1)
    gross = Wh.abs().sum(1)
    th = 1 / gross.replace(0, np.inf) - 0.005
    liq = (gross > 0) & (adv <= -th)
    ret[liq] = -1.0
    first = Wh.abs().sum(1).gt(0).idxmax() if (Wh.abs().sum(1) > 0).any() else ret.index[0]
    return ret.loc[first:]

def pyramid_btc(fm=1.0):
    D = D_()
    b = D["BTC"]
    c, h, l = b.close.astype(float), b.high.astype(float), b.low.astype(float)
    f = D["fBTC"].reindex(c.index)
    pc = c.shift()
    tr = pd.concat([(h - l).abs(), (h - pc).abs(), (l - pc).abs()], axis=1).max(axis=1)
    atr = tr.rolling(ATR_N).mean()
    sma = c.rolling(SMA_PYR).mean()
    w = pd.Series(0.0, c.index)
    pos, last = 0.0, np.nan
    cv, sv, av = c.values, sma.values, atr.values
    for i in range(len(c)):
        if not np.isfinite(sv[i]) or not np.isfinite(av[i]) or not np.isfinite(cv[i]):
            pos, last = 0.0, np.nan
            w.iloc[i] = 0.0
            continue
        if cv[i] <= sv[i]:
            pos, last = 0.0, np.nan
        else:
            if pos == 0:
                pos, last = 1.0, cv[i]
            else:
                step = ADD_ATR * av[i]
                if step > 0:
                    while pos < CAP_PYR and cv[i] >= last + step:
                        pos += 1.0
                        last = last + step
                        if pos >= CAP_PYR:
                            pos = CAP_PYR
                            break
        w.iloc[i] = pos
    wh = w.shift().fillna(0)
    r = c.pct_change().fillna(0)
    turn = w.diff().abs().fillna(0)
    fr = f.where(f.notna(), 0.10 / A)
    fc = (wh - 1).clip(lower=0) * fr
    ret = wh * r - turn.shift().fillna(0) * FEE_SPOT * fm - (fc.clip(lower=0) * fm + fc.clip(upper=0))
    ret, liq = _liq_ret(ret, wh, l, h, pc)
    return ret

def monthly_trend(fm=1.0):
    c, h, l, f = btc_frame()
    sma = c.rolling(SMA_MON).mean()
    w = pd.Series(np.nan, c.index)
    me = c.groupby([c.index.year, c.index.month]).tail(1).index
    for t in me:
        if pd.notna(sma.loc[t]) and pd.notna(c.loc[t]):
            w.loc[t] = 1.0 if c.loc[t] > sma.loc[t] else 0.0
    w = w.ffill().fillna(0)
    wh = w.shift().fillna(0)
    r = c.pct_change().fillna(0)
    turn = w.diff().abs().fillna(0)
    ret = wh * r - turn.shift().fillna(0) * FEE_SPOT * fm
    ret, liq = _liq_ret(ret, wh, l, h, c.shift())
    return ret

STRATS = {
    "R0224": ("mom", "xs", DEV34),
    "R0225": ("rev", "xs", DEV34),
    "R0226": ("fund", "xs", DEV34),
    "R0227": (None, "pyr", DEV33),
    "R0228": (None, "mon", DEV33),
}

def run(nm, fm=1.0):
    kind, typ, _per = STRATS[nm]
    if typ == "xs":
        return um_xs(kind, fm)
    if typ == "pyr":
        return pyramid_btc(fm)
    if typ == "mon":
        return monthly_trend(fm)
    raise KeyError(nm)

def window(r, per):
    x = r.loc[per[0]:per[1]].dropna()
    b = bh_btc().reindex(x.index).fillna(0)
    vm = vol_matched_btc(1.0).reindex(x.index).fillna(0)
    assert len(x) > 200 and x.notna().all()
    return x, b, vm

def verdict(ms, mb, mv, p_holm):
    c1 = ms["cagr"] > mb["cagr"]
    c2 = ms["cagr"] > mv["cagr"]
    c3 = abs(ms["mdd"]) <= abs(mb["mdd"])
    ok = c1 and c2 and c3
    if not ok:
        v = "FAIL"
    elif p_holm < 0.20:
        v = "PASS-candidate"
    else:
        v = "WATCH"
    return v, dict(cagr_gt_bh=c1, cagr_gt_volmatch=c2, mdd_le_bh=c3)

def pack(r, b, vm, extra_p=None):
    ms, mb, mv = met(r), met(b), met(vm)
    p_cal = boot(r, b, cal, B=BOOT_B, bl=BOOT_BL)
    p_sh = boot(r, b, sh, B=BOOT_B, bl=BOOT_BL)
    p_cagr = boot(r, b, cagr_stat, B=BOOT_B, bl=BOOT_BL)
    p_cal_vm = boot(r, vm, cal, B=BOOT_B, bl=BOOT_BL)
    return dict(strategy=ms, bh=mb, volmatch=mv, p_calmar=p_cal, p_sharpe=p_sh, p_cagr=p_cagr, p_calmar_vs_vm=p_cal_vm)

if __name__ == "__main__":
    assert len(TR0) == 224, len(TR0)
    o = {"meta": dict(hold=HOLD, dev33=DEV33, dev34=DEV34, n_trials_before=224, funding_missing_treated_as_zero=True, um_symbols_in_panel=None, gap_2026_10_28="absent from UM index; 10-29 may span 2 days")}
    P = panels()
    o["meta"]["um_symbols_in_panel"] = int(P["close"].shape[1])
    o["meta"]["um_date_min"] = str(P["close"].index.min().date())
    o["meta"]["um_date_max"] = str(P["close"].index.max().date())
    close_n = int(P["close"].notna().sum().sum())
    fund_n = int((P["close"].notna() & P["fund"].notna()).sum().sum())
    o["meta"]["um_funding_coverage_when_close"] = fund_n / close_n if close_n else None

    TR = list(TR0)
    ps = []
    for nm, (_k, _t, per) in STRATS.items():
        print("DEV", nm, flush=True)
        r, b, vm = window(run(nm, 1.0), per)
        x = pack(r, b, vm)
        TR.append(0.0 if x["strategy"]["sharpe"] != x["strategy"]["sharpe"] else float(x["strategy"]["sharpe"]))
        x["deflated"] = dsr(r, list(TR))
        r2, _, _ = window(run(nm, 2.0), per)
        x2 = met(r2)
        o[nm] = {"DEV": x, "DEV_cost2x": x2}
        ps.append(x["p_calmar"][1])
    holm_adj = __import__("r0001", fromlist=["holm"]).holm(ps)
    for nm, h in zip(STRATS, holm_adj):
        d = o[nm]["DEV"]
        d["holm_calmar"] = h
        v, chk = verdict(d["strategy"], d["bh"], d["volmatch"], h)
        d["checks"] = chk
        d["verdict"] = v

    # HOLD exploratory for all + controls
    for nm, (_k, typ, _p) in STRATS.items():
        print("HOLD", nm, flush=True)
        r, b, vm = window(run(nm, 1.0), HOLD)
        x = pack(r, b, vm)
        v, chk = verdict(x["strategy"], x["bh"], x["volmatch"], o[nm]["DEV"]["holm_calmar"])
        x["checks"] = chk
        x["verdict_exploratory"] = v
        x["note"] = "HOLD contaminated; exploratory only"
        r2, _, _ = window(run(nm, 2.0), HOLD)
        o[nm]["HOLD"] = x
        o[nm]["HOLD_cost2x"] = met(r2)

    # controls on DEV/HOLD (not trials)
    o["controls"] = {}
    for lab, fn in [("volmatch", vol_matched_btc), ("fixed3x", lambda fm=1.0: fixed_lev_btc(3.0, fm))]:
        o["controls"][lab] = {
            "DEV33": met(window(fn(1.0), DEV33)[0]),
            "DEV34": met(window(fn(1.0), DEV34)[0]),
            "HOLD": met(window(fn(1.0), HOLD)[0]),
        }
    o["controls"]["bh"] = {
        "DEV33": met(window(bh_btc(), DEV33)[0]),
        "DEV34": met(window(bh_btc(), DEV34)[0]),
        "HOLD": met(window(bh_btc(), HOLD)[0]),
    }
    o["tr_len_after"] = len(TR)

    json.dump(o, open("results_b37.json", "w"), indent=1, default=float)
    open("tr_hist.py", "w").write("TR0=" + repr([float(x) for x in TR]) + "\n")

    # charts
    fig, ax = plt.subplots(2, 2, figsize=(16, 10))
    start = pd.Timestamp("2020-04-13")
    bh = bh_btc()
    vm = vol_matched_btc(1.0)
    f3 = fixed_lev_btc(3.0, 1.0)
    for nm in STRATS:
        z = run(nm, 1.0).loc[start:HOLD[1]]
        ax[0, 0].plot((1 + z).cumprod(), label=nm, lw=1.2)
    sl = bh.loc[start:HOLD[1]]
    ax[0, 0].plot((1 + sl).cumprod(), "k--", lw=1.6, label="BTC B&H")
    ax[0, 0].plot((1 + vm.loc[start:HOLD[1]]).cumprod(), "k:", lw=1.4, label="vol-match 40%")
    ax[0, 0].plot((1 + f3.loc[start:HOLD[1]]).cumprod(), color="0.4", ls="-.", lw=1, label="fixed 3x")
    ax[0, 0].axvline(pd.Timestamp("2023-01-01"), c="r", ls="--", lw=0.8)
    ax[0, 0].set_yscale("log")
    ax[0, 0].legend(fontsize=7)
    ax[0, 0].set_title("B37 equity (log), from 2020-04-13")
    ax[0, 0].grid(alpha=0.3)

    for nm in STRATS:
        z = run(nm, 1.0).loc[HOLD[0]:HOLD[1]]
        eq = (1 + z).cumprod()
        ax[0, 1].plot(eq / eq.cummax() - 1, label=nm, lw=1)
    eqb = (1 + bh.loc[HOLD[0]:HOLD[1]]).cumprod()
    ax[0, 1].plot(eqb / eqb.cummax() - 1, "k--", lw=1.4, label="BTC B&H")
    ax[0, 1].legend(fontsize=7)
    ax[0, 1].set_title("B37 HOLD drawdown")
    ax[0, 1].grid(alpha=0.3)

    ids = list(STRATS)
    x = np.arange(len(ids))
    ax[1, 0].bar(x - 0.2, [o[n]["DEV"]["strategy"]["cagr"] * 100 for n in ids], 0.4, label="DEV 1x")
    ax[1, 0].bar(x + 0.2, [o[n]["DEV_cost2x"]["cagr"] * 100 for n in ids], 0.4, label="DEV 2x")
    ax[1, 0].set_xticks(x)
    ax[1, 0].set_xticklabels(ids)
    ax[1, 0].axhline(o["controls"]["bh"]["DEV33"]["cagr"] * 100, c="k", ls=":", label="B&H DEV33")
    ax[1, 0].axhline(o["controls"]["bh"]["DEV34"]["cagr"] * 100, c="0.5", ls=":", label="B&H DEV34")
    ax[1, 0].set_ylabel("CAGR %")
    ax[1, 0].legend(fontsize=7)
    ax[1, 0].set_title("DEV net CAGR 1x vs 2x cost")
    ax[1, 0].grid(alpha=0.3, axis="y")

    ax[1, 1].bar(x - 0.2, [o[n]["HOLD"]["strategy"]["cagr"] * 100 for n in ids], 0.4, label="HOLD 1x")
    ax[1, 1].bar(x + 0.2, [o[n]["HOLD_cost2x"]["cagr"] * 100 for n in ids], 0.4, label="HOLD 2x")
    ax[1, 1].set_xticks(x)
    ax[1, 1].set_xticklabels(ids)
    ax[1, 1].axhline(o["controls"]["bh"]["HOLD"]["cagr"] * 100, c="k", ls=":", label="B&H HOLD")
    ax[1, 1].set_ylabel("CAGR %")
    ax[1, 1].legend(fontsize=7)
    ax[1, 1].set_title("HOLD net CAGR 1x vs 2x (exploratory)")
    ax[1, 1].grid(alpha=0.3, axis="y")
    fig.tight_layout()
    fig.savefig(CH / "b37_overview.png", dpi=110)
    print("wrote charts/b37_overview.png")

    for nm in STRATS:
        d = o[nm]["DEV"]
        s, b, v = d["strategy"], d["bh"], d["volmatch"]
        hld = o[nm]["HOLD"]["strategy"]
        print(
            nm, d["verdict"],
            "DEV CAGR %.3f/%.3f(vm %.3f) MDD %.3f/%.3f Cal %.3f Sh %.2f pCal %.3f holm %.3f dsr %.2f 2xCAGR %.3f | HOLD CAGR %.3f MDD %.3f Sh %.2f 2x %.3f"
            % (
                s["cagr"], b["cagr"], v["cagr"], s["mdd"], b["mdd"], s["calmar"], s["sharpe"],
                d["p_calmar"][1], d["holm_calmar"], d["deflated"].get("dsr", -1),
                o[nm]["DEV_cost2x"]["cagr"], hld["cagr"], hld["mdd"], hld["sharpe"], o[nm]["HOLD_cost2x"]["cagr"],
            )
        )
