"""q005 실행 — 합의 발동: 섹터 패널 3종 중 2개 이상 동시 발동.

사전등록: projects/quant/prereg.md §q005_breadth_consensus (ca20710, 2026-11-14 01:35 KST).
자료 규칙 R1~R14는 q003·q004 그대로, R15(합의 판정 달력)만 이 실험에서 추가.

출력은 이 폴더에만 쓴다. data/raw/ 는 읽기만 한다(D-0045).
"""
from __future__ import annotations

import io
import json
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parents[4] / "data/raw"
OUT = Path(__file__).resolve().parent

SEEDS = [20261114, 7, 11, 13, 42, 1009, 2026]
B = 2000
Q = 0.10
WIN, MINP = 1260, 756
DELTA_STAR = 2.0
W2_END = "2026-09-30"
BLOCK_M = 3          # 에피소드 묶기 간격(개월)
N_MIN = 8
N_UNDEF = 5


# ---------------------------------------------------------------- 자료 (R1~R14)
def yahoo(fn: str, col: str = "adjclose") -> pd.Series:
    d = pd.read_csv(RAW / fn)
    d.columns = [c.strip().lower() for c in d.columns]
    d["date"] = pd.to_datetime(d["date"] if "date" in d.columns else d["Date"])
    if col not in d.columns:
        col = "close"
    s = pd.to_numeric(d.set_index("date")[col], errors="coerce")
    return s[~s.index.duplicated()].sort_index()


def load_french() -> tuple[pd.DataFrame, pd.DataFrame]:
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
        return df.set_index("date").replace([-99.99, -999.0], np.nan)

    return one(sec[0]), one(sec[1])


def load_sectors() -> pd.DataFrame:
    cols = {}
    for f in sorted((RAW / "sector_spdr_1d_20261113").glob("XL*.csv")):
        cols[f.stem] = yahoo(f"sector_spdr_1d_20261113/{f.name}")
    return pd.DataFrame(cols).sort_index()


spx = yahoo("sp500_yahoo_1d.csv", "close")
sptr = yahoo("sp500_tr_yahoo_1d.csv", "close")
fid = pd.read_csv(RAW / "fid_select_adjclose_20261113.csv.gz", parse_dates=["date"])
fid = fid.set_index("date").sort_index()
_vw, _ew = load_french()
secs = load_sectors()
dtb = pd.read_csv(RAW / "dtb3_fred_20261113.csv")
dtb["observation_date"] = pd.to_datetime(dtb["observation_date"])
dtb = pd.to_numeric(dtb.set_index("observation_date")["DTB3"], errors="coerce")
dtb = dtb[~dtb.index.duplicated()].sort_index()

CAL = spx.index


# ---------------------------------------------------------------- 패널 (q004 동일)
def pct252(panel: pd.DataFrame, min_valid: int) -> pd.Series:
    ma = panel.rolling(252, min_periods=252).mean()
    above = (panel > ma).where(panel.notna() & ma.notna())
    n = above.notna().sum(axis=1)
    return above.sum(axis=1) / n.where(n >= min_valid)


def cum_index(rets: pd.DataFrame) -> pd.DataFrame:
    r = rets.fillna(0.0) / 100.0
    return (1.0 + r).cumprod()


PANELS = {
    "P33": pct252(fid.reindex(CAL), 20),
    "P49": pct252(cum_index(_vw), 25),
    "P11": pct252(secs.reindex(CAL), 8),
}
S1_THR = {"P33": 0.20, "P49": 0.0, "P11": 0.0}


def s2(p: pd.Series) -> tuple[pd.Series, pd.Series]:
    """(발동, 정의됨). 정의됨 = pct252·m63·분위가 모두 있는 날."""
    m = p.rolling(63, min_periods=63).min()
    qt = m.shift(1).rolling(WIN, min_periods=MINP).quantile(Q)
    defined = p.notna() & m.notna() & qt.notna()
    flag = (m <= qt + 1e-12) & (p > p.shift(21)) & defined
    return flag, defined


def s1(p: pd.Series, thr: float) -> pd.Series:
    m = p.rolling(63, min_periods=63).min()
    return (m <= thr + 1e-12) & (p > p.shift(21))


def month_end(val: pd.Series) -> pd.Series:
    """R15: NYSE 달력의 그 달 마지막 영업일 값. 인덱스는 PeriodIndex(M)."""
    per = pd.PeriodIndex(val.index, freq="M")
    last = pd.Series(val.index, index=per).groupby(level=0).max()
    out = val.groupby(per).last()
    out.index = pd.PeriodIndex(out.index, freq="M")
    return out.sort_index()


FLAG_M, DEF_M, S1_M = {}, {}, {}
for k, p in PANELS.items():
    f, d = s2(p)
    FLAG_M[k] = month_end(f.where(d))
    DEF_M[k] = month_end(d.astype(float))
    S1_M[k] = month_end(s1(p, S1_THR[k]))


def to_bool(s: pd.Series) -> pd.Series:
    return s.map(lambda x: None if pd.isna(x) else bool(x))


FLAG_M = {k: to_bool(v) for k, v in FLAG_M.items()}


# ---------------------------------------------------------------- W2 (실행 시점 확정)
allm = pd.PeriodIndex(sorted(set().union(*[set(v.index) for v in FLAG_M.values()])), freq="M")
DEF = pd.DataFrame({k: v.reindex(allm) for k, v in FLAG_M.items()})
ok = DEF.notna().all(axis=1)
W2 = allm[(ok) & (allm <= pd.Period(W2_END, "M"))]
W2_START = W2[0]
C = DEF.reindex(W2).astype(bool)
NC = C.sum(axis=1)
CONS = (NC >= 2)
CONS3 = (NC >= 3)

# ---------------------------------------------------------------- 월별 수익
def monthly(s: pd.Series) -> pd.Series:
    per = pd.PeriodIndex(s.index, freq="M")
    return s.groupby(per).last().sort_index()


SPX_M = monthly(sptr)
DTB_M = monthly(dtb).ffill()


def monthly_ret(s: pd.Series) -> pd.Series:
    return s.pct_change()


SPX_R = monthly_ret(SPX_M)
DTB_R = (1.0 + DTB_M / 100.0) ** (1.0 / 12.0) - 1.0   # 연율 → 월


def ex12(month: pd.Period) -> float:
    """발동 월 다음 달부터 12개월 총수익 − 같은 기간 T-bill 이자(%p)."""
    try:
        i = list(SPX_R.index).index(month)
    except ValueError:
        return np.nan
    seg = SPX_R.iloc[i + 1:i + 13]
    cb = DTB_R.iloc[i + 1:i + 13]
    if len(seg) < 12 or seg.isna().any():
        return np.nan
    return float(((1.0 + seg).prod() - (1.0 + cb).prod()) * 100.0)


def episodes(months: list[pd.Period]) -> list[pd.Period]:
    """3개월 간격으로 묶는다. 에피소드 대표는 첫 발동 월."""
    eps, last = [], None
    for m in sorted(months):
        if last is None or (m - last).n > BLOCK_M:
            eps.append(m)
        last = m
    return eps


def ex_by_episode(months: list[pd.Period]) -> np.ndarray:
    v = [ex12(m) for m in episodes(months)]
    return np.array([x for x in v if not np.isnan(x)], float)


def trig_months(series: pd.Series) -> list[pd.Period]:
    return [m for m, v in series.items() if bool(v)]


T_CONS = trig_months(CONS)
T_CONS3 = trig_months(CONS3)
T_PAN = {k: trig_months(C[k]) for k in C.columns}

EX = {k: ex_by_episode(T_PAN[k]) for k in C.columns}
EX_CONS = ex_by_episode(T_CONS)

# ---------------------------------------------------------------- M1
n_months = len(W2)
m1 = {"months": n_months, "start": str(W2_START), "end": str(W2[-1])}
for k in C.columns:
    m1[k] = {"months": int(C[k].sum()), "per_year": round(float(C[k].sum()) / (n_months / 12.0), 3)}
m1["cons2"] = {"months": int(len(T_CONS)), "per_year": round(len(T_CONS) / (n_months / 12.0), 3)}
m1["cons3"] = {"months": int(len(T_CONS3)), "per_year": round(len(T_CONS3) / (n_months / 12.0), 3)}

# ---------------------------------------------------------------- M2
def desc(a: np.ndarray) -> dict:
    return {"n": int(len(a)), "median": round(float(np.median(a)), 3),
            "mean": round(float(a.mean()), 3), "pos_ratio": round(float((a > 0).mean()), 3)}


m2 = {"consensus": desc(EX_CONS), "cons3": desc(ex_by_episode(T_CONS3))}
for k in C.columns:
    m2[k] = desc(EX[k])
OBS = float(np.median(EX_CONS)) - max(float(np.median(EX[k])) for k in C.columns)
BEST = max(C.columns, key=lambda k: float(np.median(EX[k])))


# ---------------------------------------------------------------- M4 / M5
# 짝지은(pairing 보존) 12개월 블록 부트스트랩. 같은 달 묶음을 네 집단에 함께 쓴다.
MONTHS = list(W2)
EXM = np.array([ex12(m) for m in MONTHS], float)
MEM = {"cons": np.array([bool(CONS.get(m)) for m in MONTHS]),
       "cons3": np.array([bool(CONS3.get(m)) for m in MONTHS])}
for k in C.columns:
    MEM[k] = np.array([bool(C.loc[m, k]) for m in MONTHS])


def block_idx(rng: np.random.Generator, L: int, nb: int = B) -> np.ndarray:
    n = len(MONTHS)
    nblk = int(np.ceil(n / L))
    st = rng.integers(0, n - L + 1, (nb, nblk))
    idx = (st[:, :, None] + np.arange(L)[None, None, :]).reshape(nb, -1)[:, :n]
    return idx


def med_masks(idx: np.ndarray, exm: np.ndarray) -> dict:
    out = {}
    for g, mask in MEM.items():
        vals = np.where(mask[idx], exm[idx], np.nan)
        with np.errstate(all="ignore"):
            out[g] = np.nanmedian(vals, axis=1)
    return out


# 에피소드 단위 짝지은 부트스트랩: 같은 에피소드 시점을 네 집단에 함께 쓴다.
EP_SET = {g: set(episodes(T_PAN[g]) if g in T_PAN else episodes(T_CONS)) for g in list(C.columns) + ["cons"]}
EP_ALL = sorted(set().union(*[EP_SET[g] for g in EP_SET]))
EP_EX = np.array([ex12(m) for m in EP_ALL], float)
EP_MEM = {g: np.array([m in EP_SET[g] for m in EP_ALL]) for g in EP_SET}


def p_boot_paired(rng: np.random.Generator, inj: np.ndarray = None, nb: int = B) -> float:
    base = EP_EX if inj is None else EP_EX + inj
    rows = rng.integers(0, len(EP_ALL), (nb, len(EP_ALL)))
    vals = np.where(EP_MEM["cons"][rows], base[rows], np.nan)
    with np.errstate(all="ignore"):
        mc = np.nanmedian(vals, axis=1)
    mp = []
    for k in C.columns:
        v = np.where(EP_MEM[k][rows], base[rows], np.nan)
        with np.errstate(all="ignore"):
            mp.append(np.nanmedian(v, axis=1))
    global _DBG
    _DBG = {"boot_median_cons": round(float(np.nanmean(mc)), 3),
            "boot_median_panel_max": round(float(np.nanmean(np.column_stack(mp).max(axis=1))), 3)}
    return float(((mc - np.column_stack(mp).max(axis=1)) <= 0).mean())


def p_boot_episodes(rng: np.random.Generator, ex_c: np.ndarray, ex_p: dict,
                    nb: int = B) -> float:
    """세 집단을 따로 재표집하던 첫 구현. 짝짓기를 깨므로 참고값으로만 남긴다."""
    med_p = np.column_stack([
        np.median(ex_p[k][rng.integers(0, len(ex_p[k]), (nb, len(ex_p[k])))], axis=1)
        for k in ex_p])
    med_c = np.median(ex_c[rng.integers(0, len(ex_c), (nb, len(ex_c)))], axis=1)
    return float(((med_c - med_p.max(axis=1)) <= 0).mean())


def p_null(rng: np.random.Generator, pool: np.ndarray, n_draw: int, obs_median: float,
           nb: int = B) -> float:
    """M4(b)·M5 일관: 무작위로 같은 개월 수를 뽑았을 때 중앙값이 관측 합의 중앙값 이상일 확률."""
    med_n = np.median(pool[rng.integers(0, len(pool), (nb, n_draw))], axis=1)
    return float((med_n >= obs_median).mean())


POOL = np.array([x for x in EXM if not np.isnan(x)], float)


def judge(ex_c: np.ndarray, ex_p: dict, n_ep: int, seed: int,
          inj: np.ndarray = None) -> dict:
    rng = np.random.default_rng(seed)
    if n_ep < N_UNDEF or len(ex_c) == 0:
        return {"verdict": "미확정", "delta": None, "p_boot": None, "p_boot_ep": None,
                "p_null": None, "p_main": None, "q95": None}
    med_c = float(np.median(ex_c))
    delta = med_c - max(float(np.median(ex_p[k])) for k in ex_p)
    pb = p_boot_paired(rng, inj)
    pbe = p_boot_episodes(rng, ex_c, ex_p)
    pn = p_null(rng, POOL, len(ex_c), med_c)
    pm = max(pb, pn)
    draws = np.median(POOL[rng.integers(0, len(POOL), (B, len(ex_c)))], axis=1)
    q95 = float(np.quantile(draws, 0.95))
    if delta <= 0:
        v = "기각"
    elif pm < 0.10 and n_ep >= N_MIN and med_c > q95:
        v = "지지"
    else:
        v = "부분 지지"
    return {"verdict": v, "delta": round(delta, 3), "p_boot": round(pb, 4),
            "p_boot_ep": round(pbe, 4), "p_null": round(pn, 4), "p_main": round(pm, 4),
            "p_main_ep": round(max(pbe, pn), 4), "q95": round(q95, 3)}


EP_CONS_CHECK = np.array([ex12(m) for m in sorted(EP_SET["cons"])], float)
EP_CONS_CHECK = EP_CONS_CHECK[~np.isnan(EP_CONS_CHECK)]
J = judge(EX_CONS, EX, len(EX_CONS), SEEDS[0])

# ---------------------------------------------------------------- M3 (오버레이)
def overlay(months: list[pd.Period], cost_bp: float = 5.0) -> dict:
    trg = set(months)
    idx = [m for m in W2 if m in SPX_R.index]
    r, pos, prev = [], [], 0
    for m in idx:
        p = 1 if m in trg else 0
        x = SPX_R.get(m, np.nan)
        if np.isnan(x):
            continue
        base = (1.0 + x) if p else (1.0 + DTB_R.get(m, 0.0))
        c = cost_bp / 1e4 * abs(p - prev)
        r.append(base - c)
        pos.append(p)
        prev = p
    r = np.array(r)
    eq = np.cumprod(r)
    yrs = len(r) / 12.0
    cagr = eq[-1] ** (1 / yrs) - 1
    vol = r.std(ddof=1) * np.sqrt(12)
    dd = float((eq / np.maximum.accumulate(eq) - 1).min())
    turns = sum(abs(pos[i] - pos[i - 1]) for i in range(1, len(pos)))
    return {"cagr": round(float(cagr) * 100, 3), "mdd": round(dd * 100, 2),
            "vol": round(float(vol) * 100, 2),
            "sharpe": round(float(r.mean() / r.std(ddof=1) * np.sqrt(12)), 3),
            "exposure": round(float(np.mean(pos)), 3),
            "turn_per_year": round(turns / yrs, 2)}


m3 = {"consensus": overlay(T_CONS), "cons3": overlay(T_CONS3)}
for k in C.columns:
    m3[k] = overlay(T_PAN[k])
m3["buyhold"] = overlay([])

# ---------------------------------------------------------------- M6
def jac(a: list, b: list) -> float:
    sa, sb = set(a), set(b)
    return round(len(sa & sb) / len(sa | sb), 3) if (sa | sb) else np.nan


m6 = {"jaccard": {k: jac(T_CONS, T_PAN[k]) for k in C.columns},
      "cons3_vs_cons2": jac(T_CONS, T_CONS3)}
spx_ma = spx.rolling(200, min_periods=200).mean()
below = (spx < spx_ma)
bl_m = month_end(below.astype(float))
m6["spx_below_200dma"] = round(float(np.mean([bool(bl_m.get(m, np.nan)) for m in T_CONS])), 3)
m6["spx_below_share_W2"] = round(float(bl_m.reindex(W2).fillna(0).mean()), 3)

# ---------------------------------------------------------------- 종합
m1_w2 = {"n_months": n_months, "start": str(W2_START), "end": str(W2[-1])}
out = {
    "prereg": "q005_breadth_consensus",
    "prereg_commit": "ca20710",
    "window": [str(W2_START), str(W2[-1])],
    "n_months": n_months,
    "verdict": J["verdict"],
    "delta_vs_best_panel": J["delta"],
    "best_panel": BEST,
    "p_boot_paired_L12": J["p_boot"],
    "p_boot_unpaired": J["p_boot_ep"],
    "p_null_random_months": J["p_null"],
    "p_main": J["p_main"],
    "p_main_unpaired": J["p_main_ep"],
    "q95_random_median": J["q95"],
    "episode_months": len(EP_ALL),
    "delta_star": DELTA_STAR,
    "m1": m1_w2 | {"panels": m1},
    "m2": m2,
    "m3": m3,
    "m6": m6,
    "seeds": SEEDS,
    "B": B,
    "env": {"python": "3.11", "pandas": pd.__version__, "numpy": np.__version__,
            "engine": "/home/rakazo/venv/bin/python"},
    "data": {"fid": "fid_select_adjclose_20261113", "french": "french_49_industry_daily",
             "sectors": "sector_spdr_1d_20261113", "tr": "sp500_tr_yahoo_1d",
             "spx": "sp500_yahoo_1d", "dtb": "dtb3_fred_20261113"},
}

# ---------------------------------------------------------------- §7 자기검정
def main_answer(ex_c, ex_p, n_ep, seed, inj=None) -> str:
    return judge(ex_c, ex_p, n_ep, seed, inj)["verdict"]


def selftest() -> dict:
    st = {}
    rng = np.random.default_rng(SEEDS[1])
    # 1) 위양성률: 12개월 초과수익을 달 사이에서 섞어 효과를 없앤다
    fp = 0
    mp = pd.Series(POOL, index=[m for m in W2 if not np.isnan(ex12(m))])
    for _ in range(200):
        perm = rng.permutation(len(POOL))
        pool_s = POOL[perm]
        mps = pd.Series(pool_s, index=mp.index)
        e_c = np.array([mps.get(m, np.nan) for m in episodes(T_CONS)], float)
        e_c = e_c[~np.isnan(e_c)]
        e_p = {k: np.array([mps.get(m, np.nan) for m in episodes(T_PAN[k])], float) for k in C.columns}
        e_p = {k: v[~np.isnan(v)] for k, v in e_p.items()}
        if main_answer(e_c, e_p, len(e_c), SEEDS[2]) == "지지":
            fp += 1
    st["false_positive_rate"] = round(fp / 200, 4)
    st["fp_pass_le_0.05"] = bool(fp / 200 <= 0.05)

    # 2) 효과 주입: 합의 발동 12개월에 +8%p
    pw = 0
    dbg = None
    inj = 8.0 * EP_MEM["cons"].astype(float)
    for _ in range(200):
        e_c = EX_CONS + 8.0
        j = judge(e_c, EX, len(e_c), SEEDS[3], inj=inj)
        dbg = j
        if j["verdict"] == "지지":
            pw += 1
    st["power_debug"] = dbg
    st["bootstrap_bias"] = _DBG
    st["power_at_8pp"] = round(pw / 200, 4)
    st["power_pass_ge_0.80"] = bool(pw / 200 >= 0.80)

    # 3) 미래 차단: 2012-12-31에서 잘라 그 이전 발동이 같은지
    cut = pd.Timestamp("2012-12-31")
    n_diff = 0
    for k, p in PANELS.items():
        f_full, d_full = s2(p)
        p_cut = p.loc[:cut]
        f_cut, d_cut = s2(p_cut)
        a = month_end(f_full.where(d_full))[: pd.Period("2012-12", "M")]
        b = month_end(f_cut.where(d_cut))[: pd.Period("2012-12", "M")]
        common = a.index.intersection(b.index)
        n_diff += int((a.reindex(common).fillna(False).astype(bool)
                       != b.reindex(common).fillna(False).astype(bool)).sum())
    st["future_block_diff_months"] = n_diff
    st["future_block_pass"] = bool(n_diff == 0)

    # 4) 결정성: 같은 시드로 두 번
    r1 = judge(EX_CONS, EX, len(EX_CONS), SEEDS[0])
    r2 = judge(EX_CONS, EX, len(EX_CONS), SEEDS[0])
    st["deterministic"] = bool(json.dumps(r1, sort_keys=True) == json.dumps(r2, sort_keys=True))
    st["seeds"] = SEEDS
    return st


ST = selftest()
out["selftest"] = ST

(OUT / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
(OUT / "selftest.txt").write_text(
    "\n".join([f"{k}: {v}" for k, v in ST.items()]) + "\n", encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1))
