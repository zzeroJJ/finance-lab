"""C0 공용 라이브러리 — 자료·규칙·시뮬레이터. q006과 q007이 함께 쓴다.

원래 `experiments/q006_candidate_reverification/analyze.py`였다. 2026-11-14 폴더 구조 통일
(D-0062)로 `projects/quant/code/`로 옮겼고 계산식은 그대로다. import 전용이며 직접 실행하지
않는다. 사전등록은 `projects/quant/prereg.md`의 ## q006 절. 규칙 R1~R13은 q003/q004 자료 규칙.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

_BASE = Path(__file__).resolve().parent
# 저장소(projects/quant/code) 안이면 finance-lab 루트, 단독 폴더(D:\finance-lab)면 그 폴더.
REPO = _BASE.parents[2] if len(_BASE.parents) > 2 and (_BASE.parents[2] / "projects").is_dir() else _BASE
RAW = REPO / "data/raw" if REPO != _BASE else _BASE / "cache" / "raw"
MISSING = []   # 없는 자료 파일 이름. 실행기가 화면에 찍는다

COST_BPS = 5.0
KS = tuple(range(-5, 6))
MAIN_START = "2004-01-02"
REPRO_START = "1990-01-02"
END = os.environ.get("C0_END", "2026-11-12")   # 실험 기본값은 고정. 보드 곡선만 늘린다
LIVE_TAIL = os.environ.get("C0_LIVE_TAIL") == "1"
TB = 0.0040          # 조달 스프레드: T-bill + 0.4%
TB_ALT = 0.0050      # 대조: 10년물 + 0.5%
MAX_GROSS = 2.0
TV = 0.13


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _col(fn: str, col: str = "close") -> pd.Series:
    p = RAW / fn
    if not p.exists():   # 단독 폴더 실행에서 안 쓰는 계열(금·TLT)은 없어도 된다
        MISSING.append(fn)
        return pd.Series(dtype=float)
    d = pd.read_csv(p)
    d.columns = [c.strip().lower() for c in d.columns]
    dc = "date" if "date" in d.columns else "observation_date"
    d[dc] = pd.to_datetime(d[dc])
    if col not in d.columns:
        col = "close"
    s = pd.to_numeric(d.set_index(dc)[col], errors="coerce")
    return s[~s.index.duplicated(keep="last")].sort_index().dropna()


# ---------------- 자료 ----------------
spxt = _col("sp500_tr_yahoo_1d.csv")
spxp = _col("sp500_yahoo_1d.csv")
gold_new = _col("gold_gcf_yahoo_1d.csv")
gold_old = _col("gold_gcf_yahoo_1d_20261027.csv", "Close")
gold = pd.concat([gold_old[gold_old.index < gold_new.index.min()], gold_new]).sort_index()
gold = gold[~gold.index.duplicated(keep="last")]
tlt = _col("tlt_yahoo_1d.csv", "adjclose")
ief = _col("ief_yahoo_1d.csv", "adjclose")

dgs10 = _col("fred_dgs10_20261113.csv", "dgs10")
dtb3 = _col("dtb3_fred_20261113.csv", "dtb3")


def _tail(base: pd.Series, live_fn: str, col: str) -> pd.Series:
    """고정본 뒤에만 최신 파일의 새 날짜를 잇는다. 겹치는 구간은 고정본 값을 지킨다."""
    live = _col(live_fn, col)
    if base.empty or live.empty or live.index.max() <= base.index.max():
        return base
    return pd.concat([base, live[live.index > base.index.max()]]).sort_index()


# 보드 곡선만 C0_END 로 패널을 늘린다. 실험은 기본값(2026-11-12) 그대로다.
if LIVE_TAIL and not dgs10.empty and dgs10.index.max() < pd.Timestamp(END):
    dgs10 = _tail(dgs10, "DGS10.csv", "dgs10")
    dtb3 = _tail(dtb3, "dtb3_fred.csv", "dtb3")
    # 마지막 달 금리가 없으면 그 달 채권 수익이 0 으로 조용히 채워진다. 먼저 멈춘다.
    lag = (pd.Timestamp(END) - dgs10.index.max()).days
    if lag > 10:
        raise SystemExit("DGS10 최신 %s, 패널 끝 %s (%d일). 원자료를 먼저 갱신하라"
                         % (dgs10.index.max().date(), END, lag))

dtb3 = dtb3.where(dtb3 > 0)  # R4: 0 이하 결측

_FID = RAW / "fid_select_adjclose_20261113.csv.gz"
if _FID.exists():
    fid = pd.read_csv(_FID, parse_dates=["date"]).set_index("date").sort_index()
else:   # 폭 신호 자료가 없으면 b1 은 전부 비발동이 된다(경고는 실행기가 찍는다)
    MISSING.append(_FID.name)
    fid = pd.DataFrame({"date": pd.to_datetime([])}).set_index("date")
_SH = RAW / "shiller_ie_data_monthly.csv"
if not _SH.exists():
    raise FileNotFoundError("Shiller CPI 월별 파일이 없다: " + str(_SH))
sh = pd.read_csv(_SH, parse_dates=["month"]).set_index("month").sort_index()

sectors = {}
for f in sorted((RAW / "sector_spdr_1d_20261113").glob("XL*.csv")):
    if f.name == "hashes.csv":
        continue
    d = pd.read_csv(f)
    d["date"] = pd.to_datetime(d["date"])
    s = pd.to_numeric(d.set_index("date")["adjclose"], errors="coerce")
    sectors[f.stem] = s[~s.index.duplicated(keep="last")].sort_index()

CAL = spxt.index[(spxt.index >= "1988-01-04") & (spxt.index <= END)]


def align(s: pd.Series, limit: int = 5) -> pd.Series:
    return s.reindex(CAL).ffill(limit=limit)


# ---------------- 10년물 총수익 (Swinkels 액면 근사) ----------------
def par_bond_price(y, coupon, mat):
    y, c = np.asarray(y, float), np.asarray(coupon, float)
    h, n = y / 2.0, 2.0 * mat
    disc = (1.0 + h) ** (-n)
    ann = np.where(np.abs(h) > 1e-12, (1.0 - disc) / np.where(np.abs(h) > 1e-12, h, 1.0), n)
    return c / 2.0 * ann + disc


y_daily = align(dgs10)
y_me = y_daily.groupby([y_daily.index.year, y_daily.index.month]).last()
y_me.index = pd.to_datetime([f"{a}-{b:02d}-01" for a, b in y_me.index]) + pd.offsets.MonthEnd(0)
y0 = (y_me / 100.0).shift(1)
r_b_m = par_bond_price(y_me / 100.0, y0, 10.0 - 1.0 / 12.0) - 1.0 + y0 / 12.0
r_b_m.index = pd.DatetimeIndex(r_b_m.index)

tb_m = align(dtb3).groupby([align(dtb3).index.year, align(dtb3).index.month]).mean() / 100.0
tb_m.index = pd.to_datetime([f"{a}-{b:02d}-01" for a, b in tb_m.index]) + pd.offsets.MonthEnd(0)


def spread_daily(r_m: pd.Series, cal: pd.DatetimeIndex) -> pd.Series:
    """월 수익을 그 달 거래일에 균등 분배(기하)."""
    n = cal.to_series().groupby([cal.year, cal.month]).transform("size").to_numpy()
    key = pd.MultiIndex.from_arrays([cal.year, cal.month])
    rm = r_m.reindex(pd.DatetimeIndex([k for k in []]))  # placeholder
    vals = []
    lut = {(d.year, d.month): v for d, v in r_b_m.items()}
    lutb = {(d.year, d.month): v for d, v in tb_m.items()}
    for (yy, mm), nn in zip(key, n):
        vals.append((lut.get((yy, mm), np.nan), lutb.get((yy, mm), np.nan), nn))
    rb = np.array([(1.0 + v[0]) ** (1.0 / v[2]) - 1.0 if np.isfinite(v[0]) else 0.0 for v in vals])
    tbd = np.array([v[1] / 12.0 / v[2] if np.isfinite(v[1]) else 0.0 for v in vals])
    return pd.Series(rb, index=cal), pd.Series(tbd, index=cal)


b10_d, tb_d = spread_daily(r_b_m, CAL)
R_SPX = align(spxt).pct_change().fillna(0.0)
R_B10 = pd.Series(b10_d, index=CAL).fillna(0.0)
R_TB = pd.Series(tb_d, index=CAL).fillna(0.0)

# ---------------- 폭 B1 ----------------
fid_c = fid.reindex(CAL)
ma = fid_c.rolling(252, min_periods=252).mean()
above = (fid_c > ma).where(fid_c.notna() & ma.notna())
n_valid = above.notna().sum(axis=1)
p33 = above.sum(axis=1) / n_valid.where(n_valid >= 20)
b1 = (p33.rolling(63, min_periods=63).min() <= 0.20 + 1e-12) & (p33 > p33.shift(21))

# ---------------- 월간 입력 ----------------
spxp_d = align(spxp)
vol63 = R_SPX.rolling(63).std() * np.sqrt(252)
vol252 = R_SPX.rolling(252).std() * np.sqrt(252)

spxt_d = align(spxt)
gold_d = align(gold)
sect_d = pd.DataFrame({k: align(v) for k, v in sectors.items()}).reindex(CAL)

cpi = sh["cpi"].astype(float)
cape = sh["cape"].astype(float)
y10m = sh["gs10"].astype(float)


def month_ends(cal: pd.DatetimeIndex) -> pd.DatetimeIndex:
    s = pd.Series(cal, index=cal)
    return pd.DatetimeIndex(s.groupby([cal.year, cal.month]).last().to_numpy())


ME = month_ends(CAL)
LAB = pd.PeriodIndex(ME, freq="M")


def asof(s: pd.Series, dates) -> np.ndarray:
    ss = s[~s.index.duplicated(keep="last")].sort_index()
    p = ss.index.searchsorted(pd.DatetimeIndex(dates), side="right") - 1
    return np.where(p >= 0, ss.to_numpy(float)[np.maximum(p, 0)], np.nan)


def monthly_view(k: int) -> pd.DataFrame:
    """결정일 D = 월말 + k 거래일. 그 시점 값만 쓴다."""
    pos = CAL.get_indexer(ME) + k
    keep = (pos >= 0) & (pos < len(CAL))
    D = CAL[pos[keep]]
    lab = LAB[keep]
    m = pd.DataFrame(index=lab)
    m["D"] = D
    m["spx_price"] = spxp_d.reindex(D).to_numpy()
    m["spx_tr"] = spxt_d.reindex(D).to_numpy()
    m["gold"] = gold_d.reindex(D).to_numpy()
    m["b10"] = (1.0 + R_B10).cumprod().reindex(D).to_numpy()
    m["tbill_idx"] = (1.0 + R_TB).cumprod().reindex(D).to_numpy()
    m["vol63"] = vol63.reindex(D).to_numpy()
    m["vol252"] = vol252.reindex(D).to_numpy()
    m["p33"] = p33.reindex(D).to_numpy()
    m["b1"] = b1.reindex(D).fillna(False).to_numpy()
    sect_m = sect_d.reindex(D)
    sect_m.index = lab
    return m, sect_m


# ---------------- C0 규칙 (원 코드 이식) ----------------
def sma_state(p: pd.Series, L: int) -> pd.Series:
    return (p > p.rolling(L).mean()).astype(float).where(p.rolling(L).count() == L)


def c0_targets(m: pd.DataFrame) -> pd.DataFrame:
    mm = pd.PeriodIndex(m.index, freq="M")
    p = m["spx_price"].astype(float)
    up = sma_state(pd.Series(p.to_numpy(), index=m.index), 12)
    Ta = pd.DataFrame({"S": up, "B": 1.0 - up}, index=m.index)

    # 인플레: yoy[T-1] > mean(yoy[T-121..T-2])
    c = cpi.copy()
    c.index = pd.PeriodIndex(c.index, freq="M")
    yoy = (c / c.shift(12) - 1.0) * 100.0
    cnt = yoy.rolling(120, min_periods=120).count()
    base = yoy.rolling(120, min_periods=120).mean().where(cnt == 120)
    infl_cmp = yoy.reindex(mm - 1).to_numpy(float)
    infl_base = base.reindex(mm - 2).to_numpy(float)
    infl_high = np.where(np.isfinite(infl_cmp) & np.isfinite(infl_base), infl_cmp > infl_base, np.nan)

    # EY vs 10년물 (T-1월)
    ey = (100.0 / cape.where(cape > 0)).copy()
    ey.index = pd.PeriodIndex(ey.index, freq="M")
    yy = y10m.copy()
    yy.index = pd.PeriodIndex(yy.index, freq="M")
    ey_v = ey.reindex(mm - 1).to_numpy(float)
    y_v = yy.reindex(mm - 1).to_numpy(float)
    ey_on = np.where(np.isfinite(ey_v) & np.isfinite(y_v), ey_v > y_v, np.nan)

    vol_high = (m["vol63"] > m["vol252"]).to_numpy()

    rows, br = [], []
    for i, ts in enumerate(m.index):
        has = np.isfinite(Ta["S"].iloc[i])
        tr = (float(Ta["S"].iloc[i]), float(Ta["B"].iloc[i])) if has else (1.0, 0.0)
        if np.isfinite(infl_high[i]) and infl_high[i]:
            s, b = tr
            lab = "INFL"
        elif np.isfinite(ey_on[i]) and ey_on[i]:
            s, b = (1.5, 0.0)
            lab = "EY"
        elif bool(vol_high[i]):
            s, b = tr
            lab = "VOL"
        else:
            s, b = tr
            lab = "TREND"
        rows.append((s, b))
        br.append(lab)
    raw = pd.DataFrame(rows, columns=["S", "B"], index=m.index)
    branch = pd.Series(br, index=m.index)

    # F1: EY 달의 추세 게이트
    f1 = raw.copy()
    for i, ts in enumerate(m.index):
        if branch.iloc[i] != "EY" or not np.isfinite(Ta["S"].iloc[i]):
            continue
        if float(Ta["S"].iloc[i]) > 0.5:
            f1.iloc[i] = (1.5, 0.0)
        else:
            f1.iloc[i] = (float(Ta["S"].iloc[i]), float(Ta["B"].iloc[i]))

    # B1 재진입
    raw2 = f1.copy()
    for i, ts in enumerate(m.index):
        s0, b0 = float(raw2["S"].iloc[i]), float(raw2["B"].iloc[i])
        ta = Ta["S"].iloc[i]
        if s0 < 0.5 and b0 > 0.5 and np.isfinite(ta) and ta < 0.5 and bool(m["b1"].iloc[i]):
            raw2.iloc[i] = (1.0, 0.0)

    # F2 비대칭 3개월 평활
    s = raw2["S"].to_numpy(float)
    b = raw2["B"].to_numpy(float)
    out = np.full_like(raw2.to_numpy(float), np.nan)
    for i in range(len(s)):
        if i < 2:
            continue
        As, Ab = s[i - 2:i + 1].mean(), b[i - 2:i + 1].mean()
        out[i] = (s[i], b[i]) if s[i] < As - 1e-12 else (As, Ab)
    T = pd.DataFrame(out, columns=["S", "B"], index=m.index).dropna()
    T["D"] = m["D"].reindex(T.index).to_numpy()
    T["branch"] = branch.reindex(T.index).to_numpy()
    return T


# ---------------- 시뮬레이터 ----------------
def simulate(assets: pd.DataFrame, tgt: pd.DataFrame, fin_mode: str = "tb") -> dict:
    """assets: 일별 단순수익(현금 열 없음). tgt: 결정일 인덱스 + 자산 가중치 열."""
    idx = assets.index
    tgt = tgt.reindex(columns=assets.columns, fill_value=0.0)
    A = assets.to_numpy(float)
    pos = idx.get_indexer(tgt.index)
    if (pos < 0).any():
        raise ValueError("결정일이 달력에 없다")
    exe = {}
    # 집행 지연(거래일). 1 = 결정일 다음 거래일 종가(기존 규약), 0 = 결정일 종가.
    # 보드 곡선은 YJK 가 MOC 집행을 확인한 2026-12-02 부터 0 을 쓴다(q057).
    exe_lag = int(os.environ.get("C0_EXE_LAG", "1"))
    for p, row in zip(pos, tgt.to_numpy(float)):
        gross = row.sum()
        if gross > MAX_GROSS + 1e-12 or row.min() < -1e-12:
            raise ValueError(f"gross/long 위반 {gross}")
        if 0 <= p + exe_lag < len(idx):
            exe[p + exe_lag] = row
    n, k = A.shape
    h = np.zeros(k)
    r = np.zeros(n)
    turn = np.zeros(n)
    c = COST_BPS / 1e4
    tb = R_TB.to_numpy(float)
    fin = (y_daily.shift(1).to_numpy(float) / 100.0 / 252.0 + TB_ALT / 252.0) if fin_mode == "y10" else (tb + TB / 252.0)
    for t in range(n):
        cash = 1.0 - h.sum()
        R = float(h @ A[t]) + (cash * (fin[t] if cash < 0 else tb[t]))
        if 1.0 + R > 0:
            h = h * (1.0 + A[t]) / (1.0 + R)
        if t in exe:
            tgt_w = exe[t]
            tr = float(np.abs(tgt_w - h).sum())
            R = (1.0 + R) * (1.0 - c * tr) - 1.0
            turn[t] = tr
            h = tgt_w.copy()
        r[t] = R
    return {"r": pd.Series(r, index=idx), "turn": pd.Series(turn, index=idx)}


def leverage_overlay(r_mix: pd.Series, tv: float = TV, cap: float = MAX_GROSS) -> pd.Series:
    """월간 스케일 = min(cap, tv / 36개월 실현변동성). 스케일 변화에 5bp."""
    rm = r_mix.resample(pd.offsets.MonthEnd()).apply(lambda x: np.prod(1.0 + x) - 1.0)
    vol = rm.rolling(36, min_periods=24).std() * np.sqrt(12)
    sc = (tv / vol).clip(upper=cap)
    sc = sc.reindex(CAL, method="ffill").shift(1).fillna(1.0)
    r_lev = sc * r_mix + (1.0 - sc) * R_TB - np.maximum(sc - 1.0, 0.0) * (TB / 252.0)
    cost = (sc.diff().abs().fillna(0.0)) * COST_BPS / 1e4
    return r_lev - cost


def metrics(r: pd.Series, start: str = MAIN_START) -> dict:
    x = r[(r.index >= start) & (r.index <= END)].fillna(0.0)
    eq = (1.0 + x).cumprod()
    yrs = (x.index[-1] - x.index[0]).days / 365.25
    cagr = float(eq.iloc[-1] ** (1.0 / yrs) - 1.0)
    mdd = float((eq / eq.cummax() - 1.0).min())
    mr = (1.0 + x).resample(pd.offsets.MonthEnd()).prod() - 1.0
    tbm = R_TB[(R_TB.index >= start) & (R_TB.index <= END)].resample(pd.offsets.MonthEnd()).sum()
    ex = (mr - tbm.reindex(mr.index).fillna(0.0)).dropna()
    sharpe = float(ex.mean() / ex.std() * np.sqrt(12))
    return {"cagr": round(cagr * 100, 2), "mdd": round(mdd * 100, 2), "sharpe": round(sharpe, 3),
            "vol": round(float(x.std() * np.sqrt(252) * 100), 2), "n_days": int(len(x)),
            "start": str(x.index[0].date()), "end": str(x.index[-1].date())}


def turnover_annual(turn: pd.Series, start: str = MAIN_START) -> float:
    x = turn[(turn.index >= start) & (turn.index <= END)]
    yrs = (x.index[-1] - x.index[0]).days / 365.25
    return round(float(x.sum() / yrs), 2)
