#!/usr/bin/env python3
"""q002 실행 코드: C0 입력의 리비전·생존 편향 영향 측정 (M1~M5).

사전등록: 같은 폴더의 prereg.md (커밋 49adf2f).
원자료: data/raw (커밋하지 않음). 매니페스트: data/manifest.yaml.

사용: uv run --with pandas --with numpy python3 \
        projects/quant/experiments/q002_c0_input_sensitivity/analyze.py
산출: 같은 폴더 result.json (표준출력 요약)
"""
from __future__ import annotations

import json
import os

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "result.json")

MONTHS = pd.period_range("1990-01", "2026-09", freq="M")
THIN = pd.period_range("2025-10", "2026-09", freq="M")  # 마지막 12개월, 판정 제외
SPLIT = pd.Period("2006-12", freq="M")
DUR = 7.0
DUR_ALT = 8.0


def sha256(path):
    import hashlib

    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- M1 ALFRED


def load_vintages():
    v = pd.read_csv(os.path.join(RAW, "cpiaucsl_alfred_vintages.csv"))
    v = v.dropna(subset=["value"]).copy()
    v["rt"] = pd.to_datetime(v["realtime_start"])
    v["obs"] = pd.to_datetime(v["observation_date"]).dt.to_period("M")
    return v[["rt", "obs", "value"]].sort_values(["obs", "rt"])


def rebase_vintages(v):
    """행마다 지수 기준을 최신 기준으로 맞춘다.

    이 ALFRED 추출은 빈티지마다 최근 12개월만 담고, 옛 달은 1994-02-17 빈티지에 한 번 다시 적혔다.
    그래서 as-of 재구성은 1988년 기준 변경(1967=100 -> 1982-84=100) 앞뒤 값이 섞인다.
    같은 관측월의 최신 값 대비 배율이 0.75~1.25면 같은 기준(배율 1), 그 밖이면 그 배율을 적용한다.
    (1985-07 예: 322.8 -> 107.7, 배율 0.3336. 1982-84=100 기준으로 옮기는 값이다.)"""
    ref = v.sort_values("rt").groupby("obs")["value"].last()
    ratio = (ref.reindex(v["obs"]).to_numpy() / v["value"].to_numpy())
    scale = np.where((ratio >= 0.75) & (ratio <= 1.25), 1.0, ratio)
    out = v.copy()
    out["value"] = v["value"].to_numpy() * scale
    out["scale"] = scale
    return out.sort_values(["obs", "rt"])


def asof_panel(v):
    """월말 T마다 그 시점에 알 수 있던 CPIAUCSL 계열(관측월 색인)을 복원한다."""
    prep = {}
    for obs_m, g in v.groupby("obs"):
        gg = g.sort_values("rt")
        prep[obs_m] = (gg["rt"].values.astype("datetime64[ns]"), gg["value"].to_numpy(dtype=float))
    panel = {}
    for T in MONTHS:
        end = np.datetime64(T.end_time.normalize())
        vals = {}
        for obs_m, (rts, vv) in prep.items():
            i = np.searchsorted(rts, end, side="right") - 1
            if i >= 0:
                vals[obs_m] = float(vv[i])
        panel[T] = pd.Series(vals).sort_index()
    return panel


def yoy(series, m):
    prev = m - 12
    if m in series.index and prev in series.index:
        a, b = series.get(m), series.get(prev)
        if np.isfinite(a) and np.isfinite(b) and b != 0:
            return a / b - 1.0
    return np.nan


def infl_state(series, T, min_base=120):
    """yoy[T-1] > mean(yoy[T-2..T-121]). 120개월 미만이면 None(판정 불가)."""
    y1 = yoy(series, T - 1)
    if not np.isfinite(y1):
        return None, None
    base = [yoy(series, m) for m in pd.period_range(T - 121, T - 2, freq="M")]
    base = [x for x in base if np.isfinite(x)]
    if len(base) < min_base:
        return None, len(base)
    return bool(y1 > float(np.mean(base))), len(base)


def episodes(months):
    """연속 구간 목록."""
    out = []
    for m in sorted(months):
        if out and (m - out[-1][-1]) == 1:
            out[-1].append(m)
        else:
            out.append([m])
    return out


def measure_m1(v, shiller):
    panel = asof_panel(v)
    rows = []
    for T in MONTHS:
        a, na = infl_state(panel[T], T)
        s_series = shiller["cpi"].dropna()
        b, nb = infl_state(s_series, T)
        rows.append({"T": str(T), "asof": a, "shiller": b, "base_n_asof": na, "base_n_shiller": nb})
    df = pd.DataFrame(rows)
    ok = df.dropna(subset=["asof", "shiller"])
    mism = ok[ok["asof"] != ok["shiller"]]["T"].tolist()
    eps = episodes([pd.Period(x, freq="M") for x in mism])
    early = [x for x in mism if pd.Period(x, freq="M") <= SPLIT]
    late = [x for x in mism if pd.Period(x, freq="M") > SPLIT]
    # 정의 차이 분리: 수정 SA(최신 빈티지) 대 as-of SA
    latest = v[v["rt"] == v["rt"].max()].set_index("obs")["value"]
    rows2 = []
    for T in MONTHS:
        a, _ = infl_state(panel[T], T)
        c, _ = infl_state(latest, T)
        rows2.append({"T": str(T), "asof": a, "latest": c})
    d2 = pd.DataFrame(rows2).dropna()
    mism2 = d2[d2["asof"] != d2["latest"]]["T"].tolist()
    return {
        "n_compared": int(len(ok)),
        "n_unavailable": int(len(df) - len(ok)),
        "mismatch_months": len(mism),
        "mismatch_rate": round(len(mism) / len(ok), 4) if len(ok) else None,
        "mismatch_list": mism,
        "n_episodes": len(eps),
        "longest_episode": max((len(e) for e in eps), default=0),
        "mismatch_1990_2006": len(early),
        "mismatch_2007_2026": len(late),
        "sa_vs_sa_mismatch_months": len(mism2),
        "sa_vs_sa_mismatch_list": mism2,
        "band": 0.10,
    }


# ---------------------------------------------------------------- M2 EY lag


def measure_m2(shiller):
    cape = shiller["cape"].dropna()
    gs10 = shiller["gs10"].dropna()

    def S(m):
        c = cape.get(m, np.nan)
        y = gs10.get(m, np.nan)
        if np.isfinite(c) and np.isfinite(y) and c > 0:
            return 1.5 if (100.0 / c) > y else 1.0
        return 1.0  # 결측은 otherwise 분기(원 코드와 같다)

    base = {T: S(T - 1) for T in MONTHS}
    out = {"base_n_1p5": int(sum(1 for v in base.values() if v == 1.5)), "by_lag": {}}
    for k in (1, 2, 3):
        cur = {T: S(T - 1 - k) for T in MONTHS}
        ch = [T for T in MONTHS if cur[T] != base[T]]
        up = sum(1 for T in ch if cur[T] > base[T])
        down = len(ch) - up
        out["by_lag"][str(k)] = {
            "changed_months": len(ch),
            "changed_rate": round(len(ch) / len(MONTHS), 4),
            "up": up,
            "down": down,
            "changed_1990_2006": sum(1 for T in ch if T <= SPLIT),
            "changed_2007_2026": sum(1 for T in ch if T > SPLIT),
            "changed_list": [str(T) for T in ch],
            "max_rate": 0.05,
        }
    return out


# ---------------------------------------------------------------- M3 breadth


def load_fid():
    px = pd.read_csv(os.path.join(RAW, "fid_select_adjclose.csv.gz"), index_col=0, parse_dates=True)
    return px.sort_index()


def breadth_daily(px, extra_up=0, extra_down=0, min_valid=20):
    ma = px.rolling(252, min_periods=252).mean()
    above = (px > ma) & ma.notna()
    n_up = above.sum(axis=1).astype(float)
    n_valid = ma.notna().sum(axis=1).astype(float)
    denom = n_valid + extra_up + extra_down
    num = n_up + extra_up
    b = (num / denom).where(denom >= min_valid)
    return b


def b1_daily(b, thr=0.20):
    mn = b.rolling(63, min_periods=63).min()
    lag = b.shift(21)
    return (mn <= thr) & (b > lag)


def month_end_asof(daily, me, tol_days=7):
    """월말 T에서 T 이하 마지막 관측(7일 이내)을 쓴다."""
    out = {}
    idx = daily.dropna().index
    for T in me:
        end = T.end_time.normalize()
        start = end - pd.Timedelta(days=tol_days)
        sel = idx[(idx <= end) & (idx >= start)]
        out[T] = daily.loc[sel[-1]] if len(sel) else np.nan
    return pd.Series(out)


def measure_m3(px, french):
    base = breadth_daily(px)
    upper = breadth_daily(px, extra_up=8)
    lower = breadth_daily(px, extra_down=8)
    res = {}
    acts = {}
    for name, b in (("base", base), ("upper", upper), ("lower", lower)):
        s = b1_daily(b)
        me = month_end_asof(s.astype(float), MONTHS)
        on = [str(T) for T in MONTHS if me.get(T) == 1.0]
        acts[name] = set(on)
        res[name] = {
            "n_on_months": len(on),
            "on_months": on,
            "last_breadth": float(month_end_asof(b, MONTHS).get(MONTHS[-1], np.nan)),
        }
    for name in ("upper", "lower"):
        res[name]["newly_on"] = sorted(acts[name] - acts["base"])
        res[name]["newly_off"] = sorted(acts["base"] - acts[name])
    # 보조: French 49 월별 폭(12개월 누적수익 부호 비율)과 FID pct252 월평균 상관
    f = french.set_index("month")
    rets = f / 100.0
    cum12 = (1 + rets).rolling(12, min_periods=12).apply(np.prod, raw=True) - 1
    fr_breadth = (cum12 > 0).sum(axis=1) / cum12.notna().sum(axis=1).replace(0, np.nan)
    fr_breadth.index = pd.PeriodIndex(fr_breadth.index, freq="M")
    fid_breadth = month_end_asof(base, MONTHS)
    common = [T for T in MONTHS if T in fr_breadth.index and np.isfinite(fid_breadth.get(T, np.nan))]
    rho = None
    if len(common) > 10:
        a = pd.Series([fid_breadth[T] for T in common])
        b = pd.Series([fr_breadth[T] for T in common])
        # 순위 상관(scipy 없이): 양쪽을 순위로 바꿔 피어슨
        rho = float(a.rank().corr(b.rank()))
    res["aux_french"] = {"n_months": len(common), "spearman": None if rho is None else round(rho, 4)}
    return res


# ---------------------------------------------------------------- M4 2025-10


def measure_m4(shiller):
    cpi = shiller["cpi"].dropna()
    patched = cpi.copy()
    if pd.Period("2025-10", freq="M") in patched.index:
        patched = patched.drop(pd.Period("2025-10", freq="M"))
    rows = []
    for T in THIN:
        a, na = infl_state(cpi, T)          # 현행(추정치 포함)
        b, nb = infl_state(patched, T)      # 추정치 결측, 엄격 120개월
        c, nc = infl_state(patched, T, min_base=100)  # 완화(가용 100개월 이상)
        rows.append({"T": str(T), "with_est": a, "without_strict": b,
                     "without_relaxed": c, "base_n": nb})
    ch = [r["T"] for r in rows if r["with_est"] != r["without_relaxed"]]
    return {
        "window": [str(THIN[0]), str(THIN[-1])],
        "rows": rows,
        "changed_months_relaxed": ch,
        "n_changed": len(ch),
        "note": "창이 12개월이라 등급 근거로 쓰지 않는다(사전등록 §3 M4)",
    }


# ---------------------------------------------------------------- M5 yield


def monthly_returns(y, dur=DUR):
    y = y.dropna() / 100.0
    prev = y.shift(1)
    return prev / 12.0 - dur * (y - prev)


def perf(r):
    r = r.dropna()
    if len(r) < 24:
        return None
    eq = (1 + r).cumprod()
    mdd = float((eq / eq.cummax() - 1).min())
    vol = float(r.std(ddof=1) * np.sqrt(12))
    cagr = float(eq.iloc[-1] ** (12 / len(r)) - 1)
    return {"n": int(len(r)), "vol": vol, "cagr": cagr, "mdd": mdd,
            "sharpe": None if vol == 0 else cagr / vol}


def measure_m5(shiller, dgs10):
    # A: 월평균 금리(Shiller GS10)
    ya = shiller["gs10"].dropna()
    ya.index = pd.PeriodIndex(ya.index, freq="M")
    ya = ya[(ya.index >= pd.Period("1989-12", freq="M")) & (ya.index <= MONTHS[-1])]
    # B: 월말 금리(DGS10 마지막 관측)
    d = dgs10.copy()
    d["observation_date"] = pd.to_datetime(d["observation_date"])
    d["DGS10"] = pd.to_numeric(d["DGS10"], errors="coerce")
    d = d.dropna().set_index("observation_date")["DGS10"]
    yb = d.groupby(d.index.to_period("M")).last()
    yb = yb[(yb.index >= pd.Period("1989-12", freq="M")) & (yb.index <= MONTHS[-1])]
    out = {"window": [str(MONTHS[0]), str(MONTHS[-1])], "dur": DUR, "by_dur": {}}
    for dur in (DUR, DUR_ALT):
        ra = monthly_returns(ya, dur)
        rb = monthly_returns(yb, dur)
        common = ra.dropna().index.intersection(rb.dropna().index)
        pa, pb = perf(ra.reindex(common)), perf(rb.reindex(common))
        out["by_dur"][str(dur)] = {
            "A_monthly_avg": pa,
            "B_month_end": pb,
            "d_sharpe": None if not pa or not pb else round(pb["sharpe"] - pa["sharpe"], 4),
            "d_mdd_pp": None if not pa or not pb else round((pb["mdd"] - pa["mdd"]) * 100, 2),
            "d_vol_pp": None if not pa or not pb else round((pb["vol"] - pa["vol"]) * 100, 2),
        }
    return out


# ---------------------------------------------------------------- selftest


def selftests(v, px):
    out = {}
    # (i)(ii)(iii) as-of 복원
    g = v[v["obs"] == pd.Period("2020-03", freq="M")].sort_values("rt")
    t1 = pd.Period("2020-04", freq="M")
    t2 = pd.Period("2020-05", freq="M")
    t0 = pd.Period("2020-02", freq="M")
    def one(T):
        end = T.end_time.normalize()
        gg = g[g["rt"] <= end]
        return None if not len(gg) else float(gg["value"].iloc[-1])
    out["asof_sees_april_print"] = one(t1)
    out["asof_sees_later_vintage"] = one(t2)
    out["asof_before_print_none"] = one(t0) is None
    out["monotone_latest"] = float(g["value"].iloc[-1])
    # 개정이 실제로 있는지: 2020-04 시점 값과 최신 값의 차이 개월 수
    end = t1.end_time.normalize()
    asof_apr = v[v["rt"] <= end].groupby("obs")["value"].last()
    ref = v.sort_values("rt").groupby("obs")["value"].last()
    common = asof_apr.index.intersection(ref.index)
    diff = (asof_apr.reindex(common) - ref.reindex(common)).abs()
    out["revision_count_to_2020_04"] = int((diff > 1e-9).sum())
    out["revision_max_abs"] = round(float(diff.max()), 6) if len(diff) else None
    # M3 분모
    b_up = breadth_daily(px.iloc[1500:2500], extra_up=8)
    b_lo = breadth_daily(px.iloc[1500:2500], extra_down=8)
    last = slice(-1, None)
    cmp = pd.DataFrame({"up": b_up, "lo": b_lo}).dropna()
    out["bound_up_ge_lower_months"] = int((cmp["up"] >= cmp["lo"] - 1e-12).sum())
    out["bound_compared_months"] = int(len(cmp))
    # M5 일정 금리
    flat = pd.Series(4.0, index=pd.period_range("2000-01", "2001-12", freq="M"))
    r = monthly_returns(flat).dropna()
    out["flat_yield_return"] = round(float(r.iloc[0]), 8)
    out["flat_yield_expected"] = round(0.04 / 12, 8)
    return out


def main():
    v = rebase_vintages(load_vintages())
    shiller = pd.read_csv(os.path.join(RAW, "shiller_ie_data_monthly.csv"))
    shiller["month"] = pd.PeriodIndex(shiller["month"], freq="M")
    shiller = shiller.set_index("month")
    french = pd.read_csv(os.path.join(RAW, "french_49_industry_monthly.csv"))
    px = load_fid()
    dgs10 = pd.read_csv(os.path.join(RAW, "DGS10.csv"))

    res = {
        "experiment": "q002",
        "unit": "month / %p",
        "window": [str(MONTHS[0]), str(MONTHS[-1])],
        "n_months": len(MONTHS),
        "data_hashes": {
            "cpiaucsl_alfred_vintages": sha256(os.path.join(RAW, "cpiaucsl_alfred_vintages.csv")),
            "shiller_ie_data_monthly": sha256(os.path.join(RAW, "shiller_ie_data_monthly.csv")),
            "french_49_industry_monthly": sha256(os.path.join(RAW, "french_49_industry_monthly.csv")),
            "fid_select_adjclose": sha256(os.path.join(RAW, "fid_select_adjclose.csv.gz")),
            "fred_dgs10": sha256(os.path.join(RAW, "DGS10.csv")),
        },
        "M1": measure_m1(v, shiller),
        "M2": measure_m2(shiller),
        "M3": measure_m3(px, french),
        "M4": measure_m4(shiller),
        "M5": measure_m5(shiller, dgs10),
        "selftest": selftests(v, px),
        "env": {"python": "3.11", "pandas": pd.__version__, "numpy": np.__version__,
                "os": "Linux (Rakazo 컨테이너)", "engine": "uv run --with pandas --with numpy"},
    }

    # 판정문 (사전등록 §4)
    m1 = res["M1"]
    m2 = res["M2"]["by_lag"]
    m3 = res["M3"]
    m5 = res["M5"]["by_dur"][str(DUR)]
    m1_ok = m1["mismatch_rate"] is not None and m1["mismatch_rate"] <= m1["band"]
    m2_ok = all(
        vv["changed_months"] <= vv["max_rate"] * len(MONTHS)
        and 0.30 <= (vv["up"] / vv["changed_months"] if vv["changed_months"] else 0.5) <= 0.70
        for vv in m2.values()
    )
    m3_ok = not m3["upper"]["newly_on"] and not m3["upper"]["newly_off"] and \
            not m3["lower"]["newly_on"] and not m3["lower"]["newly_off"]
    m5_ok = m5["d_sharpe"] is not None and abs(m5["d_sharpe"]) <= 0.10 and abs(m5["d_mdd_pp"]) <= 3.0
    res["verdict"] = {
        "M1_within_band": bool(m1_ok),
        "M2_within_band": bool(m2_ok),
        "M3_within_band": bool(m3_ok),
        "M4_n_changed": res["M4"]["n_changed"],
        "M5_within_band": bool(m5_ok),
        "verdict": "영향 없음" if (m1_ok and m2_ok and m3_ok and m5_ok and res["M4"]["n_changed"] == 0)
        else ("영향 있음" if (not m1_ok or not m3_ok) else "부분 영향"),
    }

    with open(OUT, "w") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    print(json.dumps(res["verdict"], ensure_ascii=False, indent=1))
    print("M1", {k: m1[k] for k in ("n_compared", "mismatch_months", "mismatch_rate", "n_episodes",
                                     "mismatch_1990_2006", "mismatch_2007_2026",
                                     "sa_vs_sa_mismatch_months")})
    print("M2", {k: (vv["changed_months"], vv["up"], vv["down"]) for k, vv in m2.items()})
    print("M3", {"base": m3["base"]["n_on_months"], "upper_new": len(m3["upper"]["newly_on"]),
                 "upper_off": len(m3["upper"]["newly_off"]),
                 "lower_new": len(m3["lower"]["newly_on"]), "lower_off": len(m3["lower"]["newly_off"]),
                 "aux": m3["aux_french"]})
    print("M4", res["M4"]["n_changed"], res["M4"]["changed_months_relaxed"])
    print("M5", {k: (v5["A_monthly_avg"]["sharpe"], v5["B_month_end"]["sharpe"], v5["d_sharpe"], v5["d_mdd_pp"])
                 for k, v5 in res["M5"]["by_dur"].items()})
    print("selftest", res["selftest"])


if __name__ == "__main__":
    main()
