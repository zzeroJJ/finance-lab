"""e541 — 휴장 전일에 미국 10년 금리 변화율이 그 밖의 날보다 낮은가.

f = 평균(y|eve) − 평균(y|그 밖), y = 100·ΔDGS10 / 관측 간격 달력일수 (bp/일).
eve = 관측일 i 에서 다음 관측일까지 평일(월~금)이 1~3일 비어 있는 날.
자료: data/raw/DGS10.csv (fred_dgs10, 1962-01-02~2026-12-10).
사전등록: projects/astro/prereg.md §e541_holiday_eve_yields.

사용: python driver.py power|main|sens|selftest
power 모드는 SD·SE·MDE·일수만 출력한다(주 통계량 점값 없음).
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path("/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab")
DGS10 = ROOT / "data/raw/DGS10.csv"

GAPMAX = 10          # 관측 간격 달력일 상한
MISSMAX = 3          # eve 판정: 빈 평일 수 1~MISSMAX
BLOCK = 21
B = 2000
K_MDE = 2.8
SEED_B, SEED_P, SEED_S, SEED_T = 541001, 541002, 541003, 541004
SPLIT = "1994-01-01"
DELTA = 0.50         # bp/일. e541 §3에서 잠근다


def load():
    df = pd.read_csv(DGS10, parse_dates=["observation_date"])
    df = df.rename(columns={"observation_date": "date", "DGS10": "level"})
    df = df.dropna(subset=["level"]).sort_values("date").drop_duplicates("date")
    df = df.reset_index(drop=True)
    gap = df["date"].diff().dt.days
    d = df["date"].to_numpy()
    miss = np.full(len(df), 0)
    for i in range(len(df) - 1):
        g = np.arange(d[i] + np.timedelta64(1, "D"), d[i + 1],
                      dtype="datetime64[D]")
        miss[i] = int(((g.astype(int) + 3) % 7 < 5).sum())
    y = df["level"].diff() * 100.0 / gap
    ok = np.isfinite(y) & (gap >= 1) & (gap <= GAPMAX)
    eve = np.zeros(len(df), bool)
    eve[ok] = (miss[ok] >= 1) & (miss[ok] <= MISSMAX)
    out = pd.DataFrame({"date": df["date"], "y": y, "gap": gap,
                        "miss": miss, "eve": eve})
    out = out[ok].reset_index(drop=True)
    return out


def f_stat(df):
    y = df["y"].to_numpy(float)
    m = df["eve"].to_numpy(bool)
    return float(y[m].mean() - y[~m].mean())


def boot(df, Bn=B, seed=SEED_B, block=BLOCK):
    y = df["y"].to_numpy(float)
    n = y.size
    nb = int(np.ceil(n / block))
    rng = np.random.default_rng(seed)
    starts = rng.integers(0, n, (Bn, nb))
    out = np.empty(Bn)
    for i in range(Bn):
        idx = (starts[i][:, None] + np.arange(block)[None, :]).ravel() % n
        yy = y[idx]
        # eve 라벨은 원 위치에서 가져온다(블록 안에서 함께 이동)
        out[i] = np.nan
        mm = df["eve"].to_numpy(bool)[idx]
        if mm.any() and (~mm).any():
            out[i] = yy[mm].mean() - yy[~mm].mean()
    return out


def p_boot(draws, f):
    d = draws[np.isfinite(draws)]
    v = d - f
    return float(min(1.0, np.mean(np.abs(v) >= abs(f))))


def p_null(df, Bn=B, seed=SEED_P):
    rng = np.random.default_rng(seed)
    y = df["y"].to_numpy(float)
    base = df["eve"].to_numpy(bool)
    n = y.size
    out = np.empty(Bn)
    for i in range(Bn):
        s = int(rng.integers(20, n - 1))
        m = np.roll(base, s)
        out[i] = y[m].mean() - y[~m].mean()
    return out


def p_two(draws, f):
    d = draws[np.isfinite(draws)]
    return float(min(1.0, np.mean(np.abs(d) >= abs(f))))


def halves(df, split=SPLIT):
    cut = np.datetime64(split)
    a = df[df["date"] < cut]
    b = df[df["date"] >= cut]
    return f_stat(a), f_stat(b), int(len(a)), int(len(b))


def cinfo(bd, f):
    d = bd[np.isfinite(bd)] - f
    return [round(float(f + np.percentile(d, 2.5)), 4),
            round(float(f + np.percentile(d, 97.5)), 4)]


def power():
    df = load()
    bd = boot(df)
    se = float(np.nanstd(bd, ddof=1))
    m = df["eve"].to_numpy(bool)
    out = dict(rows=int(len(df)), eve_rows=int(m.sum()),
               pct_eve=round(100.0 * m.mean(), 4),
               sd_all=round(float(df["y"].std(ddof=1)), 4),
               sd_eve=round(float(df.loc[m, "y"].std(ddof=1)), 4),
               sd_non=round(float(df.loc[~m, "y"].std(ddof=1)), 4),
               se_boot=round(se, 4), mde=round(K_MDE * se, 4),
               dates=[str(df["date"].min())[:10], str(df["date"].max())[:10]],
               delta=DELTA)
    print(json.dumps(out, indent=1, ensure_ascii=False))


def main():
    df = load()
    f = f_stat(df)
    bd = boot(df)
    nd = p_null(df)
    pb, pn = p_boot(bd, f), p_two(nd, f)
    se = float(np.nanstd(bd, ddof=1))
    mde = K_MDE * se
    h1, h2, r1, r2 = halves(df)
    m = df["eve"].to_numpy(bool)
    out = dict(f=round(f, 4), se_boot=round(se, 4), mde=round(mde, 4),
               delta=DELTA, mde_ok=bool(mde <= DELTA),
               p_boot=round(pb, 4), p_null=round(pn, 4),
               p_main=round(max(pb, pn), 4),
               mean_eve=round(float(df.loc[m, "y"].mean()), 4),
               mean_non=round(float(df.loc[~m, "y"].mean()), 4),
               eve_rows=int(m.sum()), non_rows=int((~m).sum()),
               halves=dict(split=SPLIT, f1=round(h1, 4), f2=round(h2, 4),
                           n1=r1, n2=r2),
               ci=cinfo(bd, f))
    print(json.dumps(out, indent=1, ensure_ascii=False))


def sens():
    df = load()
    y = df["y"].to_numpy(float)
    m = df["eve"].to_numpy(bool)
    d = df["date"]
    out = {}
    # 1) 정규화 없음: 원 Δ수준(bp)
    raw = 100.0 * df["y"].to_numpy(float) * df["gap"].to_numpy(float)
    out["raw_dy_bp"] = round(float(raw[m].mean() - raw[~m].mean()), 4)
    # 2) 12/20~1/3 제외
    xmas = ((d.dt.month == 12) & (d.dt.day >= 20)) | ((d.dt.month == 1) & (d.dt.day <= 3))
    keep = ~xmas
    out["ex_year_end"] = round(float(y[m & keep].mean() - y[~m & keep].mean()), 4)
    out["year_end_rows"] = int((m & xmas).sum())
    # 3) 빈 평일 정확히 1일만
    one = m & (df["miss"].to_numpy() == 1)
    out["miss_eq_1"] = round(float(y[one].mean() - y[~m].mean()), 4)
    out["miss_eq_1_rows"] = int(one.sum())
    out["miss_counts"] = {int(k): int(v) for k, v in
                          df.loc[m, "miss"].value_counts().sort_index().items()}
    # 4) 구간
    for lo, tag in [("1994-01-01", "y1994"), ("2009-01-01", "y2009"),
                    ("1980-01-01", "y1980")]:
        s = df[d >= lo]
        mm = s["eve"].to_numpy(bool)
        out[tag] = round(float(f_stat(s)), 4)
    # 5) 2년·30년 참조(판정 밖, 패널 고정효과 없이 개별 시리즈)
    for fp, tag in [("data/raw/dgs2_fred.csv", "DGS2"),
                    ("data/raw/dgs30_fred.csv", "DGS30")]:
        t = pd.read_csv(ROOT / fp, parse_dates=["observation_date"])
        t = t.rename(columns={t.columns[0]: "date", t.columns[1]: "level"})
        t = t.dropna(subset=["level"]).sort_values("date").drop_duplicates("date").reset_index(drop=True)
        t = t[t["date"] <= "2026-12-10"].reset_index(drop=True)
        g = t["date"].diff().dt.days
        dd = t["date"].to_numpy()
        mis = np.zeros(len(t), int)
        for i in range(len(t) - 1):
            gg = np.arange(dd[i] + np.timedelta64(1, "D"), dd[i + 1],
                           dtype="datetime64[D]")
            mis[i] = int(((gg.astype(int) + 3) % 7 < 5).sum())
        yy = t["level"].diff() * 100.0 / g
        okk = np.isfinite(yy) & (g >= 1) & (g <= GAPMAX)
        ev = np.zeros(len(t), bool)
        ev[okk] = (mis[okk] >= 1) & (mis[okk] <= MISSMAX)
        out[tag] = dict(f=round(float(yy[okk][ev[okk]].mean() - yy[okk][~ev[okk]].mean()), 4),
                        n=int((okk & ev).sum()))
    # 6) eve 다음 날(휴장 직후) 참조
    nxt = np.zeros(len(df), bool)
    nxt[1:] = m[:-1]
    out["post_holiday"] = round(float(f_stat(df.assign(eve=nxt))), 4)
    # 7) 같은 창 S&P500 사고보유
    sp = pd.read_csv(ROOT / "data/raw/global_index_bundle_20261022/gspc.csv",
                     parse_dates=[0])
    sp = sp.rename(columns={sp.columns[0]: "date", sp.columns[1]: "open",
                            sp.columns[2]: "high", sp.columns[3]: "low",
                            sp.columns[4]: "close"})
    sp = sp[(sp["date"] >= "1962-01-02") & (sp["date"] <= "2026-12-10")]
    c = sp["close"].to_numpy(float)
    out["sp500_bh"] = dict(total_pct=round(100.0 * (c[-1] / c[0] - 1), 4),
                           cagr_pct=round(100.0 * ((c[-1] / c[0]) ** (365.25 / (sp["date"].iloc[-1] - sp["date"].iloc[0]).days) - 1), 4),
                           mdd_pct=round(100.0 * (c / np.maximum.accumulate(c) - 1).min(), 4))
    print(json.dumps(out, indent=1, ensure_ascii=False))


def selftest():
    df = load()
    y = df["y"].to_numpy(float)
    m = df["eve"].to_numpy(bool)
    res = {}
    # (a) eve 는 결측 평일 1~3일, 그 밖은 0 또는 >3
    res["a_miss_range"] = bool(df.loc[m, "miss"].between(1, MISSMAX).all())
    # (b) eve 아닌 날의 평일 결측은 0 아니면 >MISSMAX + 데이터 구멍
    res["b_non_eve_miss"] = {int(k): int(v) for k, v in
                             df.loc[~m, "miss"].value_counts().head(4).items()}
    # (c) 간격 범위
    res["c_gap_range"] = [int(df["gap"].min()), int(df["gap"].max())]
    # (d) OLS 더미 계수 = 평균 차이
    X = np.column_stack([np.ones(len(df)), m.astype(float)])
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    res["d_ols_vs_mean"] = float(abs(beta[1] - f_stat(df)))
    # (e) 라벨 무작위 치환 200회: |f_placebo| >= |f| 비율
    rng = np.random.default_rng(SEED_T)
    f0 = abs(f_stat(df))
    hit = 0
    for _ in range(200):
        mm = rng.permutation(m)
        hit += abs(y[mm].mean() - y[~mm].mean()) >= f0
    res["e_placebo_rate"] = hit / 200
    # (f) e143식 마스크(첫 eve = 1962-01-03 등) 대조: S&P 창 안 eve 수와 ±5% 이내
    sp = pd.read_csv(ROOT / "data/raw/global_index_bundle_20261022/gspc.csv",
                     parse_dates=[0])
    sd = sp.iloc[:, 0].to_numpy()[sp.iloc[:, 0].to_numpy() >= np.datetime64("1962-01-02")]
    miss = 0
    cnt = 0
    for i in range(len(sd) - 1):
        g = np.arange(sd[i] + np.timedelta64(1, "D"), sd[i + 1], dtype="datetime64[D]")
        k = int(((g.astype(int) + 3) % 7 < 5).sum())
        if 1 <= k <= MISSMAX:
            cnt += 1
    res["f_sp_eve_rows"] = cnt
    res["f_dgs_eve_rows"] = int(m.sum())
    res["dates"] = [str(df["date"].min())[:10], str(df["date"].max())[:10]]
    res["rows"] = int(len(df))
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "power"
    {"power": power, "main": main, "sens": sens, "selftest": selftest}[cmd]()
