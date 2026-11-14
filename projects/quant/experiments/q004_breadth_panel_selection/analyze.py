"""q004 실행 — 폭 패널 선택 근거: 분해능 맞춤(S2) 발동 규칙과 96년 표본.

사전등록: prereg.md (커밋 693d687). 자료 규칙 R1~R14: prereg §2, q003 data-sanity.md.
출력은 이 폴더에만 쓴다(data/raw/ 금지, D-0045).
"""
from __future__ import annotations

import io
import json
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parents[4] / "data/raw"  # 클론 경로에 의존하지 않는다(D-0062)
OUT = Path(__file__).resolve().parent

# ---------------------------------------------------------------- 자료
def yahoo(fn: str, col: str = "adjclose") -> pd.Series:
    d = pd.read_csv(RAW / fn)
    d.columns = [c.strip().lower() for c in d.columns]
    d["date"] = pd.to_datetime(d["date"] if "date" in d.columns else d["Date"])
    if col not in d.columns:
        col = "close"
    s = pd.to_numeric(d.set_index("date")[col], errors="coerce")
    return s[~s.index.duplicated()].sort_index()


def load_french_vw() -> tuple[pd.DataFrame, pd.DataFrame]:
    """R10: 제1절(VW)·제2절(EW)을 각각 수익률 DataFrame으로."""
    raw = zipfile.ZipFile(RAW / "french_49_industry_daily.zip").read(
        "49_Industry_Portfolios_Daily.csv").decode("latin-1").splitlines()
    sec = [i for i, l in enumerate(raw) if l.strip().endswith("-- Daily")]
    assert len(sec) == 2, sec

    def one(h: int) -> pd.DataFrame:
        cols = [c.strip() for c in raw[h + 1].split(",")][1:]
        rows = []
        for l in raw[h + 2:]:
            s = l.strip()
            if not s or not s[0].isdigit():
                break
            rows.append(s)
        df = pd.read_csv(io.StringIO("\n".join(rows)), header=None)
        df.columns = ["date"] + cols
        df["date"] = pd.to_datetime(df["date"].astype(str))
        for c in cols:
            df[c] = pd.to_numeric(df[c], errors="coerce")
        df = df.set_index("date")
        return df.replace([-99.99, -999.0], np.nan)

    return one(sec[0]), one(sec[1])


def load_sectors() -> pd.DataFrame:
    """R13: 11종 adjclose를 한 표로."""
    cols = {}
    for f in sorted((RAW / "sector_spdr_1d_20261113").glob("XL*.csv")):
        cols[f.stem] = yahoo(f"sector_spdr_1d_20261113/{f.name}")
    return pd.DataFrame(cols).sort_index()


spx = yahoo("sp500_yahoo_1d.csv", "close")
sptr = yahoo("sp500_tr_yahoo_1d.csv", "close")
rut = yahoo("russell2000_yahoo_1d.csv")
ndx = yahoo("nasdaq_comp_yahoo_1d.csv")
dji = pd.read_csv(RAW / "dji_yahoo_1d_20261113.csv")
dji["Date"] = pd.to_datetime(dji["Date"])
dji = pd.to_numeric(dji.set_index("Date")["Close"], errors="coerce").sort_index()

fid = pd.read_csv(RAW / "fid_select_adjclose_20261113.csv.gz", parse_dates=["date"])
fid = fid.set_index("date").sort_index()

_vw, _ew = load_french_vw()
secs = load_sectors()

dtb = pd.read_csv(RAW / "dtb3_fred_20261113.csv")
dtb["observation_date"] = pd.to_datetime(dtb["observation_date"])
dtb = pd.to_numeric(dtb.set_index("observation_date")["DTB3"], errors="coerce")
dtb = dtb[~dtb.index.duplicated()].sort_index()

vix_cboe = pd.read_csv(RAW / "cboe_vix_history.csv")
vix_cboe["DATE"] = pd.to_datetime(vix_cboe["DATE"])
vix_cboe = pd.to_numeric(vix_cboe.set_index("DATE")["CLOSE"], errors="coerce").sort_index()
vix_yh = yahoo("vix_yahoo_1d.csv", "close")

CAL = spx.index  # R1: NYSE 거래일 달력


# ---------------------------------------------------------------- 패널
def pct252(panel: pd.DataFrame, min_valid: int) -> pd.Series:
    ma = panel.rolling(252, min_periods=252).mean()
    above = (panel > ma).where(panel.notna() & ma.notna())
    n = above.notna().sum(axis=1)
    return above.sum(axis=1) / n.where(n >= min_valid)


def cum_index(rets: pd.DataFrame) -> pd.DataFrame:
    """R10: 결측은 수익률 0(지수 정지). % 수익률 → 누적지수."""
    r = rets.fillna(0.0) / 100.0
    return (1.0 + r).cumprod()


def align(s: pd.Series, limit: int = 5) -> pd.Series:
    return s.reindex(CAL).ffill(limit=limit)


P33 = pct252(fid.reindex(CAL), 20)
P49 = pct252(cum_index(_vw), 25)
P49EW = pct252(cum_index(_ew), 25)
P11 = pct252(secs.reindex(CAL), 8)
_p9 = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
P9 = pct252(secs[_p9].reindex(CAL), 9)
P2 = pct252(pd.DataFrame({"SPX": align(spx), "RUT": align(rut)}), 2)
P4 = pct252(pd.DataFrame({"SPX": align(spx), "NDX": align(ndx),
                          "RUT": align(rut), "DJI": align(dji)}), 4)

PANELS = {"P33": P33, "P49": P49, "P11": P11, "P9": P9, "P2": P2, "P4": P4}
S1_THR = {"P33": 0.20}
MINV = {"P33": 20, "P49": 25, "P11": 8, "P9": 9, "P2": 2, "P4": 4}


def m63(p: pd.Series) -> pd.Series:
    return p.rolling(63, min_periods=63).min()


def b1_s1(p: pd.Series, thr: float) -> pd.Series:
    m = m63(p)
    return (m <= thr + 1e-12) & (p > p.shift(21))


def b1_s2(p: pd.Series, q: float = 0.10, win: int = 1260, minp: int = 756) -> pd.Series:
    """R: 분위 문턱은 t−1까지의 창으로만 계산한다(shift(1))."""
    m = m63(p)
    qt = m.shift(1).rolling(win, min_periods=minp).quantile(q)
    return (m <= qt + 1e-12) & (p > p.shift(21)) & qt.notna()


def month_end_flags(flags: pd.Series) -> pd.Series:
    """각 달의 마지막 관측일 값. 인덱스는 그 관측일(날짜)."""
    f = flags.dropna().astype(bool)
    per = pd.PeriodIndex(f.index, freq="M")
    last = pd.Series(f.index, index=per).groupby(level=0).max()
    val = f.groupby(per).last().astype(bool)
    return pd.Series(val.values, index=pd.DatetimeIndex(last.reindex(val.index).values))


sig1 = {k: month_end_flags(b1_s1(p, S1_THR.get(k, 0.0))) for k, p in PANELS.items()}
sig2 = {k: month_end_flags(b1_s2(p)) for k, p in PANELS.items()}


def month_key(ts) -> tuple[int, int]:
    return (ts.year, ts.month)


def months_between(k, tol=1):
    y, m = k
    out = []
    for d in range(-tol, tol + 1):
        mm = m - 1 + d
        out.append((y + mm // 12, mm % 12 + 1))
    return out


def jaccard(a: pd.Series, b: pd.Series, lo=None, hi=None):
    ia = {month_key(t) for t in a[a].index}
    ib = {month_key(t) for t in b[b].index}
    if lo is not None:
        ia = {k for k in ia if lo <= k <= hi}
        ib = {k for k in ib if lo <= k <= hi}
    if not ia and not ib:
        return float("nan"), 0, 0
    return len(ia & ib) / len(ia | ib), len(ia), len(ib)


def within1_months(a: pd.Series, b: pd.Series, lo, hi):
    ib = {month_key(t) for t in b[b].index}
    hit = tot = 0
    for t in a[a].index:
        k = month_key(t)
        if not (lo <= k <= hi):
            continue
        tot += 1
        if any(c in ib for c in months_between(k)):
            hit += 1
    return (hit, tot, round(hit / tot, 4) if tot else None)


# ---------------------------------------------------------------- 월별 수익률
me_tr = sptr.resample("ME").last()
m_tr = me_tr.pct_change().dropna()
me_spx = spx.resample("ME").last()
m_spx = me_spx.pct_change().dropna()

# 현금: 월별 DTB3 단리 누적
d_rate = (dtb / 100.0 / 252.0).reindex(CAL).ffill(limit=5)
m_cash = d_rate.groupby([d_rate.index.year, d_rate.index.month]).sum()
m_cash.index = pd.PeriodIndex([f"{y}-{m:02d}" for y, m in m_cash.index], freq="M").to_timestamp("M")
m_cash = m_cash.reindex(m_tr.index).fillna(0.0)


def mcash_for(month_ts) -> float:
    k = pd.Timestamp(month_ts)
    if k in m_cash.index:
        return float(m_cash.loc[k])
    return 0.0


def monthly_pos(flags: pd.Series, idx: pd.DatetimeIndex) -> pd.Series:
    """신호 월 t → 포지션은 t+1월(그 달 수익률에 적용)."""
    s = pd.Series(np.nan, index=idx, dtype=float)
    for t in flags.index:
        if not flags.loc[t]:
            continue
        k = month_key(t)
        y, m = k[0] + (k[1] // 12), k[1] % 12 + 1
        nxt = pd.Timestamp(f"{y}-{m:02d}-01") + pd.offsets.MonthEnd(0)
        if nxt in s.index:
            s.loc[nxt] = 1.0
    return s.fillna(0.0)


def overlay(flags: pd.Series, idx: pd.DatetimeIndex, cost=0.0005):
    pos = monthly_pos(flags, idx)
    r = pos * m_tr.reindex(idx).fillna(0.0) + (1 - pos) * m_cash.reindex(idx).fillna(0.0)
    sw = pos.diff().abs().fillna(pos.abs())
    r = r - sw * cost
    yrs = (idx[-1] - idx[0]).days / 365.25
    eq = (1 + r).cumprod()
    cagr = eq.iloc[-1] ** (1 / yrs) - 1
    vol = r.std(ddof=1) * np.sqrt(12)
    dd = (eq / eq.cummax() - 1).min()
    sharpe = r.mean() / r.std(ddof=1) * np.sqrt(12) if r.std(ddof=1) > 0 else np.nan
    return dict(cagr=round(float(cagr) * 100, 3), vol=round(float(vol) * 100, 3),
                mdd=round(float(dd) * 100, 3), sharpe=round(float(sharpe), 4),
                switches=int(sw.sum()), years=round(yrs, 2),
                turnover=round(float(sw.sum() / yrs), 3),
                exposure=round(float(pos.mean()) * 100, 2))


def episodes(flags: pd.Series, gap: int = 3):
    ks = [month_key(t) for t in flags[flags].index]
    ks.sort()
    eps, cur = [], None
    for k in ks:
        if cur is None:
            cur = [k]
        else:
            d = (k[0] - cur[-1][0]) * 12 + (k[1] - cur[-1][1])
            if d <= gap:
                cur.append(k)
            else:
                eps.append(cur)
                cur = [k]
    if cur:
        eps.append(cur)
    return eps


def fwd12(ep, series_m: pd.Series, cash_m: pd.Series, price_only=False):
    """에피소드 첫 달 다음 달부터 12개월 누적 초과수익(%)."""
    y, m = ep[0]
    k = (y + m // 12, m % 12 + 1)
    start = pd.Timestamp(f"{k[0]}-{k[1]:02d}-01") + pd.offsets.MonthEnd(0)
    if start not in series_m.index:
        return None
    i = series_m.index.get_loc(start)
    if i + 12 > len(series_m):
        return None
    r = series_m.iloc[i:i + 12]
    c = cash_m.reindex(r.index).fillna(0.0)
    return float(((1 + r).prod() - 1 - c.sum()) * 100)


# ---------------------------------------------------------------- W1 재현 (S1)
lo1, hi1 = (2001, 6), (2026, 10)
m1_s1 = {}
for a, b in [("P33", "P2"), ("P33", "P4"), ("P2", "P4")]:
    j, na, nb = jaccard(sig1[a], sig1[b], lo1, hi1)
    h, t, r = within1_months(sig1[a], sig1[b], lo1, hi1)
    m1_s1[f"{a}|{b}"] = dict(jaccard=round(j, 4), n_a=na, n_b=nb,
                             within1=f"{h}/{t}", within1_rate=r)
n_s1 = {k: int(sum(1 for t in v[v].index if lo1 <= month_key(t) <= hi1)) for k, v in sig1.items()}
m1_s1["n_trigger_months"] = n_s1

# ---------------------------------------------------------------- W2 (S2 주 판정)
firsts = {}
for k, f in sig2.items():
    ok = [t for t in f.index if f.loc[t]]
    firsts[k] = min(ok).strftime("%Y-%m") if ok else None
    # 첫 유효 신호 월: m63 분위가 존재하기 시작한 달
margin = {k: str(PANELS[k].rolling(63, min_periods=63).min().dropna().index.min())[:10] for k in PANELS}
s2_valid_from = {}
for k, p in PANELS.items():
    m = m63(p)
    qt = m.shift(1).rolling(1260, min_periods=756).quantile(0.10)
    v = qt.dropna()
    s2_valid_from[k] = str(v.index.min())[:10] if len(v) else None
lo2_str = max([v for v in s2_valid_from.values() if v])
lo2 = (int(lo2_str[:4]), int(lo2_str[5:7]))
hi2 = (2026, 11)

m1_s2 = {}
keys = list(PANELS.keys())
for i, a in enumerate(keys):
    for b in keys[i + 1:]:
        j, na, nb = jaccard(sig2[a], sig2[b], lo2, hi2)
        h, t, r = within1_months(sig2[a], sig2[b], lo2, hi2)
        m1_s2[f"{a}|{b}"] = dict(jaccard=round(j, 4), n_a=na, n_b=nb,
                                 within1=f"{h}/{t}", within1_rate=r)
n_s2 = {k: int(sum(1 for t in v[v].index if lo2 <= month_key(t) <= hi2)) for k, v in sig2.items()}
m1_s2["n_trigger_months"] = n_s2
m1_s2["window"] = f"{lo2[0]}-{lo2[1]:02d}~{hi2[0]}-{hi2[1]:02d}"

# ---------------------------------------------------------------- M2
idx_tr = [t for t in m_tr.index if lo2 <= month_key(t) <= hi2]
m2 = {}
for k in keys:
    f = sig2[k]
    f = f[[t for t in f.index if lo2 <= month_key(t) <= hi2]]
    eps = episodes(f)
    vals = [v for v in (fwd12(e, m_tr, m_cash) for e in eps) if v is not None]
    m2[k] = dict(episodes=len(eps), n12=len(vals),
                 median=round(float(np.median(vals)), 2) if vals else None,
                 pos_rate=round(float(np.mean([v > 0 for v in vals])), 3) if vals else None)

# ---------------------------------------------------------------- M3
m3 = {k: overlay(sig2[k], pd.DatetimeIndex(idx_tr)) for k in keys}
bh = overlay(pd.Series(False, index=m_tr.index), pd.DatetimeIndex(idx_tr), cost=0.0)
_yrs_w2 = (idx_tr[-1] - idx_tr[0]).days / 365.25
bh_tr = dict(cagr=round(float(((1 + m_tr.reindex(idx_tr)).prod() ** (1 / _yrs_w2) - 1) * 100), 3),
             vol=round(float(m_tr.reindex(idx_tr).std(ddof=1) * np.sqrt(12) * 100), 3),
             years=round(_yrs_w2, 2))

# ---------------------------------------------------------------- M4 (P49 장기)
eras = [((1930, 7), (1945, 12)), ((1946, 1), (1969, 12)),
        ((1970, 1), (1999, 12)), ((2000, 1), (2026, 9))]
# 시장 대용: 1970년 이전은 SPX 계열이 없다. P49의 49개 산업 동일가중 평균 수익률을 쓴다.
_proxy_d = _vw.mean(axis=1, skipna=True) / 100.0
m_proxy = (1 + _proxy_d).resample("ME").prod() - 1
m_zero = pd.Series(0.0, index=m_proxy.index)
m4 = {}
for (a, b) in eras:
    f = sig2["P49"]
    f = f[[t for t in f.index if a <= month_key(t) <= b]]
    yrs = (b[0] - a[0]) + (b[1] - a[1] + 1) / 12
    eps = episodes(f)
    if a[0] >= 1988:
        mk, cs, lab = m_tr, m_cash, "SP500 총수익 − DTB3"
    elif a[0] >= 1970:
        mk, cs, lab = m_spx, m_cash, "SP500 가격수익 − DTB3"
    else:
        mk, cs = m_proxy, m_zero, 
        lab = "49산업 동일가중 평균 − 현금 0(자료 없음)"
    vals = []
    for e in eps:
        v = fwd12(e, mk, cs)
        if v is not None:
            vals.append(v)
    pp = P49[(P49.index >= pd.Timestamp(f"{a[0]}-{a[1]:02d}-01")) &
             (P49.index <= pd.Timestamp(f"{b[0]}-{b[1]:02d}-30"))]
    m4[f"{a[0]}-{a[1]:02d}~{b[0]}-{b[1]:02d}"] = dict(
        years=round(yrs, 1), trigger_episodes=len(eps),
        trigger_per_year=round(len(eps) / yrs, 2),
        pct252_mean=round(float(pp.mean()), 3),
        n12=len(vals),
        median_excess=round(float(np.median(vals)), 2) if vals else None,
        pos_rate=round(float(np.mean([v > 0 for v in vals])), 3) if vals else None,
        market=lab)

# ---------------------------------------------------------------- M5
w2_mask = [t for t in CAL if lo2 <= month_key(t) <= hi2]
corr = {}
for i, a in enumerate(keys):
    for b in keys[i + 1:]:
        x = PANELS[a].reindex(w2_mask)
        y = PANELS[b].reindex(w2_mask)
        m = x.notna() & y.notna()
        corr[f"{a}|{b}"] = round(float(x[m].corr(y[m])), 4)
ma200 = spx.rolling(200, min_periods=200).mean()
below_spx = (spx < ma200)
b1_any = None
for k in keys:
    f = b1_s2(PANELS[k])
    f = f.reindex(pd.DatetimeIndex(w2_mask)).fillna(False)
    b = below_spx.reindex(pd.DatetimeIndex(w2_mask)).fillna(False)
    inter = int((f & b).sum())
    union = int((f | b).sum())
    corr.setdefault("vs_spx_below200", {})[k] = dict(
        days=int(f.sum()), jaccard=round(inter / union, 4) if union else None)

# ---------------------------------------------------------------- 자기검정
checks = {}
checks["pct252_252일_전_NaN"] = bool(P49.iloc[:251].isna().all() and pd.notna(P49.iloc[251]))
_lv = cum_index(_vw)
checks["P49_지수_시작_1.0"] = bool(abs(_lv.iloc[0].iloc[0] - (1 + _vw.fillna(0).iloc[0].iloc[0] / 100)) < 1e-12)
checks["결측_-99.99_NaN"] = bool(_vw.isna().sum().sum() > 0 and (_vw <= -90).sum().sum() == 0)
_cnt = secs.reindex(CAL).notna().sum(axis=1)
checks["P11_상장_전_개수"] = dict(
    before_xlre=int(_cnt[_cnt.index < pd.Timestamp("2015-10-08")].max()),
    after_xlc=int(_cnt[_cnt.index > pd.Timestamp("2018-06-19")].min()))
_p49_before = int((P49.index.day_of_week >= 5).sum())
checks["P49_토요일_행"] = _p49_before
# S2 과거 전용: 2010년에서 잘라도 그 이전 발동이 같은가
cut = pd.Timestamp("2010-01-01")
f_full = b1_s2(P49)
f_cut = b1_s2(P49[P49.index <= cut])
_a = f_full[(f_full.index <= cut)]
_b = f_cut.reindex(_a.index).fillna(False)
checks["S2_미래_절단_불변"] = bool((_a.fillna(False) == _b).all())
checks["S1_q003_재현"] = n_s1
_1987 = _vw.loc["1987-10-19"]
checks["P49_1987-10-19_움직임"] = dict(n_moved=int((_1987.abs() > 1e-9).sum()),
                                     median=round(float(_1987.median()), 2))
_fid87 = fid.loc["1987-10-19"]
_prev = fid.loc["1987-10-16"]
checks["FID_1987-10-19_정지"] = dict(n_same=int((_fid87 == _prev).sum()), n=int(_fid87.notna().sum()))
checks["결정적_재계산"] = None
_r1 = overlay(sig2["P33"], pd.DatetimeIndex(idx_tr))
_r2 = overlay(sig2["P33"], pd.DatetimeIndex(idx_tr))
checks["결정적_재계산"] = bool(_r1 == _r2)
checks["VIX_CBOE_휴장일행"] = dict(
    n_cboe=int(len(vix_cboe)), not_in_cal=int((~vix_cboe.index.isin(CAL)).sum()),
    n_yahoo=int(len(vix_yh)), yahoo_not_in_cal=int((~vix_yh.index.isin(CAL)).sum()))

# ---------------------------------------------------------------- 강건성
rob = {}
for q in (0.05, 0.20):
    s = {k: month_end_flags(b1_s2(PANELS[k], q=q)) for k in keys}
    js = []
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            j, _, _ = jaccard(s[a], s[b], lo2, hi2)
            js.append(j)
    rob[f"q={q}"] = dict(min_jaccard=round(float(min(js)), 4), n={k: int(s[k].sum()) for k in keys})
for win, minp in ((756, 504), (2520, 1260)):
    s = {k: month_end_flags(b1_s2(PANELS[k], win=win, minp=minp)) for k in keys}
    js = []
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            j, _, _ = jaccard(s[a], s[b], lo2, hi2)
            js.append(j)
    rob[f"win={win}"] = dict(min_jaccard=round(float(min(js)), 4))

# P49 EW절
s_ew = month_end_flags(b1_s2(P49EW))
j_ew, _, _ = jaccard(sig2["P49"], s_ew, lo2, hi2)
rob["P49_EW절"] = dict(jaccard_vs_VW=round(float(j_ew), 4))
# 하위 기간 2008~2026
lo3 = (2008, 1)
js = []
for i, a in enumerate(keys):
    for b in keys[i + 1:]:
        j, _, _ = jaccard(sig2[a], sig2[b], lo3, hi2)
        js.append(j)
rob["2008이후_최소자카드"] = round(float(min(js)), 4)
# 비용
rob["비용"] = {c: overlay(sig2["P49"], pd.DatetimeIndex(idx_tr), cost=c)["cagr"] for c in (0.0, 0.0005, 0.001)}

# ---------------------------------------------------------------- 사후 진단 (판정에 쓰지 않음)
# 1) 에피소드 단위 일치: 3개월 간격으로 묶은 에피소드의 첫 달끼리 비교
post = {}
eps_sets = {}
for k in keys:
    f = sig2[k]
    f = f[[t for t in f.index if lo2 <= month_key(t) <= hi2]]
    eps_sets[k] = {e[0] for e in episodes(f)}
for i, a in enumerate(keys):
    for b in keys[i + 1:]:
        A, B = eps_sets[a], eps_sets[b]
        post[f"{a}|{b}"] = dict(
            n_ep_a=len(A), n_ep_b=len(B),
            episode_jaccard=round(len(A & B) / len(A | B), 4) if (A | B) else None)
# 2) 우연 기준선: W2 개월 수 N에서 독립이면 기대 자카드
N = len([t for t in m_tr.index if lo2 <= month_key(t) <= hi2])
chance = {}
for i, a in enumerate(keys):
    for b in keys[i + 1:]:
        na, nb = m1_s2[f"{a}|{b}"]["n_a"], m1_s2[f"{a}|{b}"]["n_b"]
        e_inter = na * nb / N
        chance[f"{a}|{b}"] = round(e_inter / (na + nb - e_inter), 4)
post["chance_jaccard"] = chance
post["N_months"] = N
# 3) 월 단위 지속 길이: 에피소드 하나가 몇 달짜리인가
dur = {}
for k in keys:
    f = sig2[k]
    f = f[[t for t in f.index if lo2 <= month_key(t) <= hi2]]
    ep = episodes(f)
    dur[k] = dict(episodes=len(ep),
                  mean_months=round(float(np.mean([len(e) for e in ep])), 2) if ep else None,
                  max_months=int(max((len(e) for e in ep), default=0)))

# ---------------------------------------------------------------- 패널 지목
med_j = {}
for k in keys:
    vals = [m1_s2[f"{a}|{b}"]["jaccard"] for a, b in
            [(x, y) for i, x in enumerate(keys) for y in keys[i + 1:] if k in (x, y)]]
    med_j[k] = round(float(np.median(vals)), 4)
hist_start = {k: str(PANELS[k].dropna().index.min())[:10] for k in keys}
order = sorted(keys, key=lambda k: (-med_j[k], hist_start[k]))
pick = order[0]

out = dict(
    exp="q004_breadth_panel_selection",
    prereg_commit="693d687",
    window_w2=m1_s2["window"],
    panel_start=hist_start,
    s2_valid_from=s2_valid_from,
    m1_s1_w1=m1_s1,
    post_hoc=dict(episodes=post, duration=dur),
    m1_s2_w2=m1_s2,
    m2=m2,
    m3=m3,
    m3_buyhold=m3.get("_", None),
    m3_buyhold_tr=bh_tr,
    m4=m4,
    m5=corr,
    median_jaccard=med_j,
    panel_pick=pick,
    panel_order=order,
    checks=checks,
    robustness=rob,
    env=dict(python="3.11.2", pandas=pd.__version__, numpy=np.__version__),
    data=dict(
        fid="fid_select_adjclose_20261113", french="french_49_industry_daily",
        sectors="sector_spdr_1d_20261113", tr="sp500_tr_yahoo_1d",
        dji="dji_yahoo_1d_20261113", dtb="dtb3_fred_20261113", vix="cboe_vix_history"),
)
del out["m3_buyhold"]

(OUT / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1))
