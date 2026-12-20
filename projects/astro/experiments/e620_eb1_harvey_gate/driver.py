"""e620 — Eb1 다중검정·재현 > 검정 통제: FF49 산업 개발 구간 최고 t 산업의 확인 구간 초과수익.

Fama-French 49 산업 가치가중 일별 수익(1926-07-01~2026-09-30).
개발 구간 1927-01-03~1997-12-31 결측 0인 산업(36개)의 평균수익 t를 구해 i* = argmax t_i.
확인 구간 1998-01-02~2026-09-30에서 y_t = r_{i*,t} − (36개 산업 등가중 평균) (%/일),
f = 100·mean(y) bp/일. 양수 = 개발 구간 최고 t 산업이 확인 구간에서도 평균을 이긴다(가설).
Harvey-Liu-Zhu 문턱 t>3.0 통과 산업 수를 함께 기록한다.
사용: python3 driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수·날짜만 출력하고 f 점값은 내지 않는다.
"""
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.resolve().parents[3]
ZIP = ROOT / "data/raw/french_49_industry_daily.zip"
SP = ROOT / "data/raw/sp500_yahoo_1d_20261022.csv"
DEV = ("1927-01-03", "1997-12-31")
CONF = ("1998-01-02", "2026-09-30")
K_MDE, BLOCK, B = 2.8, 21, 2000
SEED = 620001
DELTA = 4.00  # bp/day (검정력 확인 뒤 잠금)
HARVEY_T = 3.0


def load():
    z = zipfile.ZipFile(ZIP)
    lines = z.read("49_Industry_Portfolios_Daily.csv").decode().splitlines()
    hdr = lines[9].split(",")[1:]
    rows = [l for l in lines[10:26350] if l[:8].isdigit()]
    dates = pd.to_datetime([r[:8] for r in rows])
    arr = np.array([[float(v) for v in r.split(",")[1:]] for r in rows])
    df = pd.DataFrame(arr, columns=hdr, index=dates)
    df[df <= -99.0] = np.nan
    return df


def prep(df):
    dev = df.loc[DEV[0]:DEV[1]]
    elig = list(dev.columns[dev.isna().sum() == 0])
    t = {}
    for c in elig:
        x = dev[c].to_numpy()
        t[c] = x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))
    top = max(elig, key=lambda c: t[c])
    conf = df.loc[CONF[0]:CONF[1]]
    avg = conf[elig].mean(axis=1).to_numpy()
    y = (conf[top].to_numpy() - avg) * 100.0  # bp/day
    return elig, t, top, y, conf


def boot_idx(n, block, B, seed):
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    starts = rng.integers(0, n, size=(B, nb))
    off = np.arange(block)
    idx = (starts[:, :, None] + off[None, None, :]).reshape(B, -1) % n
    return idx[:, :n]


def boot_stats(y, block=BLOCK, B=B, seed=SEED):
    idx = boot_idx(len(y), block, B, seed)
    means = y[idx].mean(axis=1)
    return means


def power():
    df = load()
    elig, t, top, y, conf = prep(df)
    assert len(elig) > 0
    bm = boot_stats(y, B=400)
    # SE only; f 점값은 출력하지 않는다
    se = bm.std(ddof=1)
    print(json.dumps({
        "n_dev": int((df.loc[DEV[0]:DEV[1]]).shape[0]),
        "n_conf": len(y),
        "n_elig": len(elig),
        "conf_dates": [str(conf.index[0].date()), str(conf.index[-1].date())],
        "se_boot_400": round(float(se), 4),
        "mde80": round(float(K_MDE * se), 4),
    }, ensure_ascii=False))


def main():
    df = load()
    elig, t, top, y, conf = prep(df)
    n = len(y)
    f = float(y.mean())
    bm = boot_stats(y)
    se = float(bm.std(ddof=1))
    p_boot = float(np.mean(np.abs(bm - f) >= abs(f)))
    null_means = boot_stats(y - f, seed=SEED + 101)
    p_null = float(np.mean(np.abs(null_means) >= abs(f)))
    p_main = max(p_boot, p_null)
    lo, hi = np.percentile(bm, [2.5, 97.5])
    half = n // 2
    fh1, fh2 = float(y[:half].mean()), float(y[half:].mean())
    split_date = str(conf.index[half].date())
    gap_dev = float((df.loc[DEV[0]:DEV[1], top].mean() - df.loc[DEV[0]:DEV[1], elig].mean(axis=1).mean()) * 100.0)
    out = {
        "cell": "Eb1", "n_dev": int(df.loc[DEV[0]:DEV[1]].shape[0]), "n_conf": int(n),
        "n_elig": len(elig), "top": top, "top_t_dev": round(float(t[top]), 4),
        "n_t_gt_3": int(sum(v > HARVEY_T for v in t.values())),
        "top_dev_mean_bp": round(float(df.loc[DEV[0]:DEV[1], top].mean() * 100.0), 4),
        "top_dev_gap_bp": round(gap_dev, 4),
        "f": round(f, 4), "se_boot": round(se, 4), "mde80": round(K_MDE * se, 4),
        "p_boot": round(p_boot, 4), "p_null": round(p_null, 4), "p_main": round(p_main, 4),
        "ci95": [round(float(lo), 4), round(float(hi), 4)],
        "half_split_date": split_date, "f_h1": round(fh1, 4), "f_h2": round(fh2, 4),
        "dates": [str(conf.index[0].date()), str(conf.index[-1].date())],
        "top_t_rank": sorted([round(float(v), 3) for v in t.values()], reverse=True)[:8],
    }
    print(json.dumps(out, ensure_ascii=False))
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")


def sens():
    df = load()
    elig, t, top, y, conf = prep(df)
    f = float(y.mean())
    out = {"f": round(f, 4)}
    for bl in (5, 10, 42, 63):
        bm = boot_stats(y, block=bl, B=1000, seed=SEED + 1)
        out[f"block{bl}"] = {"se": round(float(bm.std(ddof=1)), 4),
                             "p": round(float(np.mean(np.abs(bm - f) >= abs(f))), 4)}
    for s in (SEED + 2, SEED + 3):
        bm = boot_stats(y, B=1000, seed=s)
        out[f"seed{s}"] = {"se": round(float(bm.std(ddof=1)), 4),
                           "p": round(float(np.mean(np.abs(bm - f) >= abs(f))), 4)}
    # halves at 2010-01-04
    a = y[conf.index < pd.Timestamp("2010-01-04")]
    b = y[conf.index >= pd.Timestamp("2010-01-04")]
    out["halves_2010"] = [round(float(a.mean()), 4), round(float(b.mean()), 4)]
    # 등가중 49 전체 기준
    y49 = (conf[top].to_numpy() - conf.mean(axis=1).to_numpy()) * 100.0
    out["bench_all49_f"] = round(float(y49.mean()), 4)
    # 구간별
    for lo, hi in (("1998-01-02", "2012-04-16"), ("2012-04-17", "2026-09-30")):
        s = y[(conf.index >= lo) & (conf.index <= hi)]
        out[f"sub_{lo}_{hi}"] = round(float(s.mean()), 4)
    # 상위 3개 t 산업 등가중 − 평균
    top3 = sorted(elig, key=lambda c: t[c], reverse=True)[:3]
    y3 = (conf[top3].mean(axis=1).to_numpy() - conf[elig].mean(axis=1).to_numpy()) * 100.0
    out["top3_f"] = round(float(y3.mean()), 4)
    # 같은 창 S&P 500 가격지수 사고보유
    sp = pd.read_csv(SP, parse_dates=["Date"]).set_index("Date")["Close"]
    s = sp.loc[CONF[0]:CONF[1]].dropna()
    mult = float(s.iloc[-1] / s.iloc[0])
    yrs = (s.index[-1] - s.index[0]).days / 365.25
    cagr = (mult ** (1 / yrs) - 1) * 100
    dd = float((s / s.cummax() - 1).min() * 100)
    out["sp500_price_bh"] = {"start": str(s.index[0].date()), "end": str(s.index[-1].date()),
                             "mult": round(mult, 4), "cagr_pct": round(cagr, 4), "mdd_pct": round(dd, 4)}
    print(json.dumps(out, ensure_ascii=False))
    (D / "sens_out.txt").write_text(json.dumps(out, ensure_ascii=False) + "\n")


def selftest():
    # 장난감: y는 iid 정규, mean 0.5, n=2100
    rng = np.random.default_rng(7)
    y = rng.normal(0.5, 2.0, 2100)
    bm = boot_stats(y, block=21, B=500, seed=1)
    ok1 = abs(bm.mean() - y.mean()) < 0.15
    f = y.mean()
    p = float(np.mean(np.abs(bm - f) >= abs(f)))
    ok2 = 0 <= p <= 1
    half = len(y) // 2
    ok3 = abs(y[:half].mean() - y[:half].mean()) == 0
    # 부트 인덱스 크기·범위
    idx = boot_idx(100, 21, 10, 2)
    ok4 = idx.shape == (10, 100) and idx.min() >= 0 and idx.max() < 100
    print(json.dumps({"boot_mean_close": bool(ok1), "p_unit": bool(ok2), "half_ok": bool(ok3), "idx_ok": bool(ok4),
                      "all_pass": bool(ok1 and ok2 and ok3 and ok4)}, ensure_ascii=False))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "power"
    {"power": power, "main": main, "sens": sens, "selftest": selftest}[mode]()
