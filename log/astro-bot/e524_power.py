"""e524 검정력 점검 — 2013~ 최근 구간 A9 프리미엄을 다시 잴 때 검정력이 서는가.

점값 f는 출력하지 않는다. SD·SE·MDE·일수만 낸다.
패널: S&P500 + 비미국 15지수, 각 시장 자기 거래일, 마스크는 미국 달력의 A9 유니온을
그 날짜에 그대로 붙인다(e492·e496과 같은 정의). 구간 2013-01-02~2026-10-22.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path("/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab")
BUNDLE = ROOT / "data/raw/global_index_bundle_20261022"
SP = ROOT / "data/raw/sp500_yahoo_1d_20261022.csv"
START, END = "2013-01-02", "2026-10-22"
GAPMAX, RCLIP = 10, 2500.0
K_MDE, BLOCK, B = 2.8, 21, 2000

NAMES = ["gspc", "aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse",
         "hsi", "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]


def rets(path, datecol="Date", closecol="Close"):
    df = pd.read_csv(path, parse_dates=[datecol])
    df = df[[datecol, closecol]].dropna().sort_values(datecol)
    d = df[datecol].values.astype("datetime64[D]")
    c = df[closecol].values.astype(float)
    gap = np.r_[99, np.diff(d.astype("int64"))]
    y = np.r_[np.nan, 1e4 * np.diff(np.log(c))]
    ok = (gap <= GAPMAX) & np.isfinite(y)
    y = np.where(ok, y, np.nan)
    y[np.abs(y) > RCLIP] = np.nan
    return d, y


def a9_mask(dates):
    """S&P 달력 기준 A9 유니온: PH_PRE·T7·SANTA·TOM·WOM1xDOWF·WOM1xDOWW·WOM5xDOWW·REBOUND·FOMC."""
    dd = pd.DatetimeIndex(dates)
    yr = dd.year
    mo = dd.month
    dom = dd.day
    dow = dd.dayofweek
    nth = (dom - 1) // 7 + 1
    m = np.zeros(len(dates), bool)
    # TOM: 월말 3거래일 + 월초 3거래일
    mk = yr * 100 + mo
    rev = mk[::-1]
    last = np.r_[True, rev[1:] != rev[:-1]][::-1]
    first = np.r_[True, mk[1:] != mk[:-1]]
    idx = np.arange(len(dates))
    lastidx = np.maximum.accumulate(np.where(last, idx, -1))
    firstidx = np.maximum.accumulate(np.where(first, idx, -1))
    m |= (lastidx >= idx) & (lastidx - idx < 3)
    m |= (firstidx >= 0) & (idx - firstidx < 3)
    # T7: 7월 1~5일
    m |= (mo == 7) & (dom <= 5)
    # SANTA: 12월 24일~1월 6일
    m |= ((mo == 12) & (dom >= 24)) | ((mo == 1) & (dom <= 6))
    # 1째주 금·수, 5째주 수
    m |= (nth == 1) & (dow == 4)
    m |= (nth == 1) & (dow == 2)
    m |= (nth == 5) & (dow == 2)
    # REBOUND: 전일 -4σ
    s = pd.Series(D[SP_Y]).rolling(60, min_periods=40).std().values if False else None
    return m


def main():
    sp_d, sp_y = rets(SP)
    keep = (sp_d >= np.datetime64(START)) & (sp_d <= np.datetime64(END))
    sp_d2, sp_y2 = sp_d[keep], sp_y[keep]
    globals()["SP_Y"] = sp_y
    dd = pd.DatetimeIndex(sp_d2)
    mask_sp = a9_mask(sp_d2)
    # REBOUND는 전일 -4σ(60일)
    sd60 = pd.Series(sp_y).rolling(60, min_periods=40).std().values
    prev_i = np.searchsorted(sp_d, sp_d2) - 1
    sd_at = sd60[prev_i]
    r_prev = sp_y[prev_i]
    rebound = r_prev < -4.0 * sd_at
    mask_sp = mask_sp | rebound

    mask_by_date = pd.Series(mask_sp.astype(bool), index=dd)

    rows = []
    for nm in NAMES:
        p = SP if nm == "gspc" else (BUNDLE / f"{nm}.csv")
        d, y = rets(p)
        k = (d >= np.datetime64(START)) & (d <= np.datetime64(END))
        d, y = d[k], y[k]
        sel = np.isfinite(y)
        d, y = d[sel], y[sel]
        mk = mask_by_date.reindex(pd.DatetimeIndex(d)).fillna(False).values.astype(bool)
        rows.append(pd.DataFrame({"date": d, "market": nm, "y": y, "mask": mk}))

    P = pd.concat(rows, ignore_index=True)
    # 시장 평균 제거(고정효과)
    P["y"] = P["y"] - P.groupby("market")["y"].transform("mean")
    y = P["y"].to_numpy()
    m = P["mask"].to_numpy().astype(bool)
    dates = P["date"].to_numpy()

    uniq = np.unique(dates)
    di = np.searchsorted(uniq, dates)
    nD = len(uniq)

    def f_stat(yy, mm):
        a, b = yy[mm], yy[~mm]
        w = mm.sum() / len(mm)
        v = np.var(a, ddof=1) / mm.sum() + np.var(b, ddof=1) / (~mm).sum()
        return a.mean() - b.mean(), np.sqrt(v)

    f, se_iid = f_stat(y, m)
    nb = int(np.ceil(nD / BLOCK))
    rng = np.random.default_rng(524001)
    vals = []
    for _ in range(400):
        starts = rng.integers(0, nb, size=nb)
        idx = np.concatenate([np.arange(s * BLOCK, min(s * BLOCK + BLOCK, nD)) for s in starts])
        take = np.isin(di, idx)
        v, _ = f_stat(y[take], m[take])
        if np.isfinite(v):
            vals.append((v, int(take.sum()), int((m & take).sum())))
    vv = np.array([x[0] for x in vals])
    se_b = float(np.std(vv, ddof=1))
    out_dbg = {"n_vals": len(vv), "v_min": float(vv.min()), "v_max": float(vv.max()),
               "take_rows_min": min(x[1] for x in vals), "mask_rows_min": min(x[2] for x in vals)}
    print(out_dbg)

    out = {
        "window": [START, END],
        "rows": int(len(y)), "markets": len(NAMES),
        "dates": int(nD), "mask_rows": int(m.sum()),
        "mask_share": round(float(m.sum() / len(m)), 4),
        "mask_dates": int(np.unique(dates[m]).size),
        "sd_y": round(float(np.std(y, ddof=1)), 4),
        "se_iid": round(float(se_iid), 4),
        "se_boot400": round(se_b, 4),
        "se_ratio": round(se_b / float(se_iid), 3),
        "mde_boot": round(K_MDE * se_b, 4),
        "mde_iid": round(K_MDE * float(se_iid), 4),
        "corr_same_date_across_markets": "아래",
    }
    # 같은 날 시장 간 상관(마스크일만)
    piv = P.pivot_table(index="date", columns="market", values="y")
    pm = piv.loc[np.unique(dates[m])]
    C = np.corrcoef(pm.dropna(axis=1, how="all").values.T)
    iu = np.triu_indices(C.shape[0], 1)
    out["corr_same_date_across_markets"] = round(float(np.nanmean(C[iu])), 4)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
