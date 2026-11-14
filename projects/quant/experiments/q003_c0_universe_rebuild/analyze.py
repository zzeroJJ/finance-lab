"""q003 실행 — 폭 패널 3종(P33·P2·P4)과 B1 오버레이 근사.
사전등록: prereg.md (커밋 479a887). 규칙 R1~R9는 data-sanity.md.
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parents[4] / "data/raw"  # 클론 경로에 의존하지 않는다(D-0062)
OUT = Path(__file__).resolve().parent

def yahoo(fn, col="adjclose"):
    d = pd.read_csv(RAW / fn)
    d.columns = [c.strip().lower() for c in d.columns]
    dc = "date" if "date" in d.columns else "date"
    d[dc] = pd.to_datetime(d[dc])
    if col not in d.columns:
        col = "close"
    s = pd.to_numeric(d.set_index(dc)[col], errors="coerce")
    return s[~s.index.duplicated()].sort_index()

spx = yahoo("sp500_yahoo_1d.csv")
rut = yahoo("russell2000_yahoo_1d.csv")
ndx = yahoo("nasdaq_comp_yahoo_1d.csv")
dji = yahoo("e01_gann_dji_20261113/dji.csv", "close")
fid = pd.read_csv(RAW / "fid_select_adjclose.csv.gz", parse_dates=["date"]).set_index("date").sort_index()
dtb = pd.read_csv(RAW / "dtb3_fred.csv")
dtb["observation_date"] = pd.to_datetime(dtb["observation_date"])
dtb = pd.to_numeric(dtb.set_index("observation_date")["DTB3"], errors="coerce")
dtb = dtb[~dtb.index.duplicated()].sort_index()

CAL = spx.index  # R1

def align(s, limit=5):
    return s.reindex(CAL).ffill(limit=limit)

def pct252(panel: pd.DataFrame, min_valid=20):
    ma = panel.rolling(252, min_periods=252).mean()
    above = (panel > ma).where(panel.notna() & ma.notna())
    n = above.notna().sum(axis=1)
    p = above.sum(axis=1) / n.where(n >= min_valid)
    return p

def b1(p, thr):
    mn = p.rolling(63, min_periods=63).min()
    return (mn <= thr + 1e-12) & (p > p.shift(21))

def monthend(s):
    return s.groupby([s.index.year, s.index.month]).last().droplevel([0, 1]) if False else s.resample("ME").last()

def month_index(s):  # month-end dates actually present
    idx = s.index.to_series().resample("ME").max()
    return pd.DatetimeIndex(idx.dropna().values)

# ---------- panels ----------
P33 = fid[align(fid.notna().mean(axis=1) >= 0).index] if False else fid.copy()
P33 = P33.reindex(CAL)  # 펀드 NAV는 NYSE 달력과 정확히 일치(실측 6,371/6,371)
P2 = pd.concat([align(spx).rename("SPX"), align(rut).rename("RUT")], axis=1)
P4 = pd.concat([align(spx).rename("SPX"), align(ndx).rename("NDX"), align(rut).rename("RUT"), align(dji).rename("DJI")], axis=1)

panels = {
    "P33": (P33, 0.20, 20),
    "P2": (P2, 0.0, 20),
    "P4": (P4, 0.0, 20),
}
breadth = {}
for k, (df, thr, mv) in panels.items():
    p = pct252(df, min_valid=mv if k == "P33" else len(df.columns))
    breadth[k] = (p, b1(p, thr))

# 공통 구간
from datetime import date
LO = pd.Timestamp("2001-06-18"); HI = pd.Timestamp("2026-10-16")

# 월말 신호
me_days = month_index(spx.loc[LO:HI])
def monthly_signal(p_b1):
    s = p_b1.reindex(spx.index).fillna(False)
    return s.reindex(me_days).dropna()

sig = {k: monthly_signal(breadth[k][1]) for k in panels}

# ---------- M1 ----------
def jac(a, b):
    sa, sb = set(a[a].index), set(b[b].index)
    if not sa and not sb: return 1.0
    return len(sa & sb) / len(sa | sb)

m1 = {}
for x, y in [("P33", "P2"), ("P33", "P4"), ("P2", "P4")]:
    a, b = sig[x], sig[y]
    common = a.index.intersection(b.index)
    aa, bb = a.loc[common], b.loc[common]
    j = jac(aa, bb)
    new = sorted(set(bb[bb].index) - set(aa[aa].index))
    lost = sorted(set(aa[aa].index) - set(bb[bb].index))
    m1[f"{x}|{y}"] = dict(jaccard=round(j, 4), n_x=int(aa.sum()), n_y=int(bb.sum()),
                          n_common_months=len(common),
                          new_in_y=[str(pd.Timestamp(d).date()) for d in new],
                          lost_in_y=[str(pd.Timestamp(d).date()) for d in lost])

# ---------- M2 ----------
spx_me = spx.resample("ME").last()
cash = dtb.reindex(CAL).ffill(limit=5)
cash_m = cash.resample("ME").mean() / 100.0 / 12.0

def episodes(idx, gap_months=3):
    idx = sorted(idx)
    eps = []
    for d in idx:
        if eps:
            prev = eps[-1][-1]
            step = (d.year - prev.year) * 12 + (d.month - prev.month)
            if step <= gap_months:
                eps[-1].append(d); continue
        eps.append([d])
    return eps

def fwd12(d):
    pos = spx_me.index.get_indexer([d])[0]
    if pos < 0 or pos + 12 >= len(spx_me):
        return np.nan
    r = spx_me.iloc[pos + 12] / spx_me.iloc[pos] - 1
    c = float((1 + cash_m.iloc[pos:pos + 12]).prod() - 1)
    return float(r - c)

m2 = {}
for k in panels:
    ep = episodes(list(sig[k][sig[k]].index))
    rets = [fwd12(pd.Timestamp(e[0])) for e in ep]
    rets = [r for r in rets if not np.isnan(r)]
    m2[k] = dict(n_episodes=len(ep), n_with_12m=len(rets),
                 median_excess_12m=round(float(np.median(rets)), 4) if rets else None,
                 pos_share=round(float(np.mean([r > 0 for r in rets])), 4) if rets else None,
                 first=str(pd.Timestamp(ep[0][0]).date()) if ep else None,
                 last=str(pd.Timestamp(ep[-1][0]).date()) if ep else None)

# ---------- M3 ----------
def overlay(k, cost=0.0005, lag=1):
    s = sig[k]
    months = spx_me.loc[LO:HI].index
    r_spx = spx_me.pct_change()
    w = pd.Series(0.0, index=months)
    for i, m in enumerate(months):
        j = i - lag
        if j >= 0 and months[j] in s.index:
            w.iloc[i] = 1.0 if bool(s.loc[months[j]]) else 0.0
    rr = pd.Series(0.0, index=months)
    prev_w = 0.0
    turn = 0
    for i, m in enumerate(months):
        ri = w.iloc[i] * (r_spx.get(m, 0.0) if m in r_spx.index else 0.0) \
             + (1 - w.iloc[i]) * (float(cash_m.get(m, 0.0)))
        tc = abs(w.iloc[i] - prev_w) * cost
        if abs(w.iloc[i] - prev_w) > 0:
            turn += 1
        rr.iloc[i] = ri - tc
        prev_w = w.iloc[i]
    eq = (1 + rr).cumprod()
    yrs = len(rr) / 12
    cagr = float(eq.iloc[-1] ** (1 / yrs) - 1)
    vol = float(rr.std() * np.sqrt(12))
    mdd = float((eq / eq.cummax() - 1).min())
    sharpe = float(rr.mean() * 12 / vol) if vol else np.nan
    return dict(cagr=round(cagr, 4), vol=round(vol, 4), mdd=round(mdd, 4), sharpe=round(sharpe, 4),
                switches=int(turn), turnover_per_year=round(turn / yrs, 3),
                exposure=round(float(w.mean()), 4), n_months=int(len(rr)))

m3 = {k: overlay(k) for k in panels}
# 문턱 대조: P33 THR 0.0, P2/P4 THR 0.34
alt = {}
p33b = b1(breadth["P33"][0], 0.0)
alt["P33_thr0.00"] = monthly_signal(p33b)
for k, df in [("P2", P2), ("P4", P4)]:
    pb = b1(pct252(df, min_valid=len(df.columns)), 0.34)
    alt[f"{k}_thr0.34"] = monthly_signal(pb)
sig.update(alt)
m3_alt = {k: overlay(k) for k in alt}

# ---------- M4 ----------
fid_cal = fid.reindex(CAL)
nf = fid_cal.notna().sum(axis=1)
above = fid_cal > fid_cal.rolling(252, min_periods=252).mean()
n_up = above.sum(axis=1)
p_a = n_up / nf.where(nf >= 20)
p_b = n_up / 41.0                       # 없는 8개를 항상 아래로 가정
p_c = (n_up + 8 * 0.5) / 41.0           # 결측 8개를 0.5로 채움
m4 = {}
for lab, p in [("a_valid_only", p_a), ("b_den41_below", p_b), ("c_den41_half", p_c)]:
    bb = b1(p, 0.20)
    s = monthly_signal(bb)
    m4[lab] = dict(n_signal_months=int(s.sum()),
                   jaccard_vs_a=round(jac(monthly_signal(b1(p_a, 0.20)), s), 4),
                   new_months=[str(pd.Timestamp(d).date()) for d in sorted(set(s[s].index) - set(monthly_signal(b1(p_a, 0.20))[monthly_signal(b1(p_a, 0.20))].index))][:20])

# ---------- M5 ----------
hold = {}
hold["SPX"] = align(spx); hold["NDX"] = align(ndx); hold["RUT"] = align(rut); hold["DJI"] = align(dji)
hold["TLT"] = align(yahoo("tlt_yahoo_1d.csv")); hold["IEF"] = align(yahoo("ief_yahoo_1d.csv"))
w = pd.read_csv(RAW / "dcoilwtico_fred_1d.csv")
w["observation_date"] = pd.to_datetime(w["observation_date"])
hold["WTI"] = align(pd.to_numeric(w.set_index("observation_date")["DCOILWTICO"], errors="coerce"))
hold["GLD"] = align(yahoo("gld_yahoo_1d.csv")); hold["SLV"] = align(yahoo("slv_yahoo_1d.csv"))
H = pd.DataFrame(hold).loc["2006-05-01":"2026-10-16"]
r = np.log(H).diff()
def stats(cols):
    x = r[cols].mean(axis=1).dropna()
    eq = x.cumsum().pipe(np.exp)
    vol = float(x.std() * np.sqrt(252)); mdd = float((eq / eq.cummax() - 1).min())
    return dict(vol=round(vol, 4), mdd=round(mdd, 4), sharpe=round(float(x.mean() * 252 / vol), 4), n=int(len(x)))
r = r.replace([np.inf, -np.inf], np.nan)
nine = [c for c in H.columns]
eight = [c for c in nine if c != "SLV"]
m5 = dict(nine=stats(nine), eight=stats(eight),
          corr_gold_silver=round(float(r["GLD"].corr(r["SLV"])), 4),
          corr_silver_spx=round(float(r["SLV"].corr(r["SPX"])), 4))

# ---------- 자기검정 ----------
chk = {}
idx = pd.date_range("2000-01-01", periods=400, freq="B")
s = pd.Series(np.linspace(1, 2, len(idx)), index=idx)
p = pct252(pd.DataFrame({"a": s}), min_valid=1)
chk["pct252_nan_before_252"] = bool(p.iloc[:251].isna().all())
chk["pct252_uptrend_is_1"] = bool(abs(p.iloc[260] - 1.0) < 1e-12)
d19 = pd.DataFrame({f"c{i}": s for i in range(19)})
chk["min_valid_19_nan"] = bool(pct252(d19, 20).isna().all())
d20 = pd.DataFrame({f"c{i}": s for i in range(20)})
chk["min_valid_20_value"] = bool(pct252(d20, 20).notna().iloc[-1])
p3 = pd.Series([0.0, 0.5, 1.0, 0.0, 0.5, 1.0], index=pd.date_range("2020-01-01", periods=6, freq="B"))
chk["thr_same_on_3step"] = bool((b1(p3, 0.20).fillna(False) == b1(p3, 0.0).fillna(False)).all())
vix = pd.read_csv(RAW / "vix_yahoo_1d.csv", parse_dates=["date"]).set_index("date").close
chk["vix_holiday_rows_dropped"] = bool(pd.Timestamp("2026-05-25") in vix.index and pd.Timestamp("2026-05-25") not in CAL)
chk["fid_1987_outside_window"] = bool(pd.Timestamp("1987-10-19") < LO)
rr = overlay("P33")["cagr"]
rr2 = overlay("P33")["cagr"]
chk["deterministic"] = bool(rr == rr2)


# ---------- 벤치마크와 부가 통계 ----------
months = spx_me.loc[LO:HI].index
r_spx_m = spx_me.pct_change().reindex(months).fillna(0.0)
cash_m_win = cash_m.reindex(months).fillna(0.0)
def perf(rr):
    eq = (1 + rr).cumprod(); yrs = len(rr) / 12
    vol = float(rr.std() * np.sqrt(12))
    return dict(cagr=round(float(eq.iloc[-1] ** (1 / yrs) - 1), 4), vol=round(vol, 4),
                mdd=round(float((eq / eq.cummax() - 1).min()), 4),
                sharpe=round(float(rr.mean() * 12 / vol), 4) if vol else None)
bench = dict(always_cash=perf(cash_m_win), always_spx=perf(r_spx_m),
             months=int(len(months)))

# M2 부호 일치율 (에피소드 시작일 교집합 기준)
def episode_map(k):
    ep = episodes(list(sig[k][sig[k]].index))
    return {pd.Timestamp(e[0]): fwd12(pd.Timestamp(e[0])) for e in ep}
em = {k: episode_map(k) for k in panels}
m2_agree = {}
for x, y in [("P33", "P2"), ("P33", "P4"), ("P2", "P4")]:
    com = [d for d in em[x] if d in em[y] and not (np.isnan(em[x][d]) or np.isnan(em[y][d]))]
    if com:
        agree = float(np.mean([np.sign(em[x][d]) == np.sign(em[y][d]) for d in com]))
        m2_agree[f"{x}|{y}"] = dict(n_overlap=len(com), sign_agree=round(agree, 4),
                                    median_diff_pp=round(float(np.median([em[y][d] - em[x][d] for d in com])), 4))

# M1 부가: 일별 pct252 상관과 에피소드 단위 자카드
m1_corr = {}
for x, y in [("P33", "P2"), ("P33", "P4"), ("P2", "P4")]:
    a, b = breadth[x][0].loc[LO:HI], breadth[y][0].loc[LO:HI]
    j = pd.concat([a, b], axis=1).dropna()
    m1_corr[f"{x}|{y}"] = dict(corr=round(float(j.iloc[:, 0].corr(j.iloc[:, 1])), 4), n_days=int(len(j)))

res = dict(
    window=dict(lo=str(LO.date()), hi=str(HI.date()), n_days=int(len(spx.loc[LO:HI]))),
    panel_steps={k: dict(n_levels=int(breadth[k][0].loc[LO:HI].dropna().nunique()),
                         n_levels_full=int(breadth[k][0].dropna().nunique()),
                         n_days=int(breadth[k][0].notna().sum()),
                         first=str(breadth[k][0].first_valid_index().date()),
                         last=str(breadth[k][0].last_valid_index().date())) for k in panels},
    M1=m1, M1_corr=m1_corr, M2=m2, M2_agree=m2_agree, M3=m3, M3_alt=m3_alt, bench=bench, M4=m4, M5=m5, selfcheck=chk,
)
(OUT / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2))
print(json.dumps(res, ensure_ascii=False, indent=2))
