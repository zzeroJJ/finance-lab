"""e500 — 라마단(히즈리력 9월) 동안 S&P500 일별 수익이 다른 날보다 높은가.

사전등록: projects/astro/prereg.md §e500_ramadan
f = mean(y | 라마단일) − mean(y | 비라마단일), bp/일

사용: python driver.py power | main
  power = 검정력 점검. 점값(f)을 출력하지 않고 n·SD·SE·MDE만 낸다.
"""
import json
import hashlib
import math
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

START = "1928-01-03"
END = "2026-10-22"
SPLIT = "1977-01-01"
DELTA = 7.70          # 검정력 점검(MDE 7.6057) 뒤 잠금
K_MDE = 2.8
BLOCK = 21
B = 2000
SEED_B, SEED_N, SEED_W, SEED_INJ = 500001, 500002, 500003, 500100
DATA = Path("/home/rakazo/shared/finance-lab-data/raw/sp500_yahoo_1d_20261022.csv")
OUT = Path(__file__).resolve().parent


# ---------- 히즈리력 (tabular Islamic, civil epoch / Kuwaiti algorithm) ----------
def hijri_to_jd(y, m, d):
    return (d + math.ceil(29.5 * (m - 1)) + (y - 1) * 354
            + (3 + 11 * y) // 30 + 1948439.5 - 1)


def jd_to_date(jd):
    return date(2000, 1, 1) + timedelta(days=int(jd + 0.5) - 2451545)


def ramadan_ranges(h_from, h_to):
    out = []
    for h in range(h_from, h_to + 1):
        s = jd_to_date(hijri_to_jd(h, 9, 1))
        e = jd_to_date(hijri_to_jd(h, 10, 1)) - timedelta(days=1)
        out.append((h, s, e))
    return out


# ---------- 자료 ----------
def build(shift=0, window=None):
    """shift: 라마단 창을 달력일 단위로 민다(민감도). window: (시작, 끝) 히즈리 연도 제한."""
    raw = pd.read_csv(DATA, parse_dates=["Date"]).sort_values("Date").reset_index(drop=True)
    sha = hashlib.sha256(DATA.read_bytes()).hexdigest()
    raw["y"] = np.log(raw["Close"] / raw["Close"].shift(1)) * 1e4
    raw = raw[(raw["Date"] >= START) & (raw["Date"] <= END)].reset_index(drop=True)
    d = raw["Date"].values.astype("datetime64[D]").astype(np.int64)
    y = raw["y"].values
    keep = np.isfinite(y)
    h0, h1 = (1346, 1449) if window is None else window
    M = np.zeros(len(d), bool)
    eps = []
    for h, s, e in ramadan_ranges(h0, h1):
        s2, e2 = s + timedelta(days=shift), e + timedelta(days=shift)
        a = np.datetime64(s2, "D").astype("int64")
        b = np.datetime64(e2, "D").astype("int64")
        M |= (d >= a) & (d <= b)
        if window is None:
            eps.append((h, s2.isoformat(), e2.isoformat()))
    return dict(dates=d, y=y, M=M & keep, keep=keep, sha=sha, rows=int(len(raw)), eps=eps)


def fstat(y, M, mask=None):
    sel = np.ones(len(y), bool) if mask is None else mask
    a = sel & M
    b = sel & ~M
    return float(y[a].mean() - y[b].mean()), float(y[a].std(ddof=1)), float(y[b].std(ddof=1)), int(a.sum()), int(b.sum())


def idx_blocks(rng, n, block=BLOCK, b=B):
    nb = int(np.ceil(n / block))
    return [np.concatenate([np.arange(s, s + block) for s in rng.integers(0, n - block + 1, nb)])[:n]
            for _ in range(b)]


def boot(F, seed=SEED_B, block=BLOCK, b=B):
    y, M = F["y"], F["M"]
    rng = np.random.default_rng(seed)
    out = np.empty(b)
    for j, ix in enumerate(idx_blocks(rng, len(y), block, b)):
        yy, MM = y[ix], M[ix]
        out[j] = yy[MM].mean() - yy[~MM].mean()
    return out


def null_shift(F, seed=SEED_N, b=B):
    """라마단 라벨 묶음을 거래일 축에서 원형 이동한 귀무 분포(군집·개수 보존)."""
    y, M = F["y"], F["M"]
    n = len(y)
    rng = np.random.default_rng(seed)
    out = np.empty(b)
    lo, hi = 30, n - 30
    for j in range(b):
        k = int(rng.integers(lo, hi))
        Ms = np.roll(M, k)
        out[j] = y[Ms].mean() - y[~Ms].mean()
    return out


def power():
    F = build()
    f, sd1, sd2, n1, n2 = fstat(F["y"], F["M"])
    pooled = math.sqrt(((n1 - 1) * sd1 ** 2 + (n2 - 1) * sd2 ** 2) / (n1 + n2 - 2))
    se = pooled * math.sqrt(1 / n1 + 1 / n2)
    bs = boot(F)
    return dict(n=int(len(F["y"])), n_ramadan=n1, n_other=n2,
                sd_pooled=pooled, sd_ramadan=sd1, sd_other=sd2,
                se_iid=float(se), mde_iid=float(K_MDE * se),
                se_boot=float(np.std(bs, ddof=1)), mde_boot=float(K_MDE * np.std(bs, ddof=1)),
                ramadan_months=len(F["eps"]),
                first=F["eps"][0], last=F["eps"][-1])


def main():
    global DELTA
    assert DELTA is not None, "DELTA(δ*)를 검정력 점검 뒤 잠그고 코드에 적는다"
    F = build()
    y, M, ds = F["y"], F["M"], F["dates"]
    f, sd1, sd2, n1, n2 = fstat(y, M)
    pooled = math.sqrt(((n1 - 1) * sd1 ** 2 + (n2 - 1) * sd2 ** 2) / (n1 + n2 - 2))
    se_iid = pooled * math.sqrt(1 / n1 + 1 / n2)
    mde = K_MDE * se_iid

    bs = boot(F)
    se_boot = float(np.std(bs, ddof=1))
    p_boot = float(min(1.0, 2 * min(float(np.mean(bs <= 0)), float(np.mean(bs >= 0)))))
    ns = null_shift(F)
    p_null = float(np.mean(np.abs(ns) >= abs(f)))
    p_main = max(p_boot, p_null)
    q = np.percentile(bs, [2.5, 97.5])

    sp = np.datetime64(SPLIT, "D").astype("int64")
    m1 = ds < sp
    f_h1, *_ = fstat(y, M, m1)
    f_h2, *_ = fstat(y, M, ~m1)
    n_h1 = int((M & m1).sum()); n_h2 = int((M & ~m1).sum())

    # 지속성(D-0048): 신호 계열 s = +y(라마단) / −y(그 밖)
    s = np.where(M, y, -y)
    rho1 = float(np.corrcoef(s[:-1], s[1:])[0, 1])
    nb = len(s); yy = s - s.mean(); L = 30
    g = float(np.dot(yy, yy) / nb)
    g0 = g
    for l in range(1, L + 1):
        g += 2 * (1 - l / (L + 1)) * float(np.dot(yy[l:], yy[:-l]) / nb)
    se_iid_s = math.sqrt(g0 / nb); se_hac = math.sqrt(max(g, 0) / nb)
    t_iid = f / se_iid; t_hac = f / se_hac

    # 판정 (사전등록 §4)
    if f >= DELTA and p_main < 0.05 and f_h1 > 0 and f_h2 > 0:
        verdict = "규칙 1 (라마단 프리미엄 있음)"
    elif abs(f) < DELTA and mde <= DELTA:
        verdict = "규칙 2 (프리미엄 없음)"
    elif f <= -DELTA and p_main < 0.05:
        verdict = "규칙 3 (반대 방향)"
    else:
        verdict = "판별 불가"

    # 강건성 (Holm 밖, 서술)
    rob = {}
    for sh in (-3, -2, -1, 0, 1, 2, 3):
        Fs = F if sh == 0 else build(shift=sh)
        fb, *_r = fstat(Fs["y"], Fs["M"])
        rob[f"shift_{sh:+d}d"] = round(float(fb), 4)
    for tag, a, b in (("1960~", "1960-01-01", END), ("1990~", "1990-01-01", END), ("2000~", "2000-01-01", END)):
        sel = (ds >= np.datetime64(a, "D").astype("int64"))
        fb, *_r = fstat(y, M, sel)
        rob[tag] = round(float(fb), 4)
    crisis = np.zeros(len(ds), bool)
    for a, b in (("1929-10-24", "1929-11-13"), ("1987-10-14", "1987-10-20"),
                 ("2008-09-01", "2009-06-30"), ("2020-03-01", "2020-04-30")):
        crisis |= (ds >= np.datetime64(a, "D").astype("int64")) & (ds <= np.datetime64(b, "D").astype("int64"))
    fb, *_r = fstat(y, M, ~crisis)
    rob["crisis_excl"] = round(float(fb), 4)
    b63 = boot(F, block=63)
    rob["block63"] = round(float(np.mean(b63)), 4)
    rob["block63_p"] = round(float(min(1.0, 2 * min(float(np.mean(b63 <= 0)), float(np.mean(b63 >= 0))))), 4)
    # 원수익(로그 대신)
    raw = pd.read_csv(DATA, parse_dates=["Date"]).sort_values("Date").reset_index(drop=True)
    raw["r"] = (raw["Close"] / raw["Close"].shift(1) - 1) * 1e4
    raw = raw[(raw["Date"] >= START) & (raw["Date"] <= END)].reset_index(drop=True)
    r = raw["r"].values
    keep = np.isfinite(r)
    fb = float(r[M & keep].mean() - r[~M & keep].mean())
    rob["raw_return"] = round(fb, 4)
    # 창을 히즈리력이 아닌 그레고리력 같은 달로 옮긴 위약(참고)
    rob["n_ramadan_days"] = int(n1)

    # 히즈리 연도별 프리미엄(서술)
    by_year = []
    for h, s0, e0 in F["eps"]:
        a = np.datetime64(s0, "D").astype("int64"); b2 = np.datetime64(e0, "D").astype("int64")
        mm = (ds >= a) & (ds <= b2) & F["keep"]
        if mm.sum() > 0:
            by_year.append((h, s0, int(mm.sum()), round(float(y[mm].mean()), 2)))
    pos = sum(1 for _, _, _, v in by_year if v > 0)

    # 달력 월 분해: 라마단이 어느 달에 걸렸는지에 따른 수익(서술)
    mon = pd.to_datetime(pd.Series(ds)).dt.month.values

    res = dict(
        id="e500_ramadan", start=START, end=END, split=SPLIT,
        n=int(len(y)), n_ramadan=n1, n_other=n2, share=round(n1 / len(y) * 100, 3),
        ramadan_months=len(F["eps"]), first_month=F["eps"][0], last_month=F["eps"][-1],
        f=round(f, 4), sd_pooled=round(pooled, 4), sd_ramadan=round(sd1, 4), sd_other=round(sd2, 4),
        se_iid=round(float(se_iid), 4), se_boot=round(se_boot, 4), mde=round(float(mde), 4),
        delta_star=DELTA, p_boot=p_boot, p_null=p_null, p_main=p_main,
        ci95=[round(float(q[0]), 2), round(float(q[1]), 2)],
        half1=round(f_h1, 4), half2=round(f_h2, 4), half1_n=n_h1, half2_n=n_h2,
        rho1=round(rho1, 5), se_hac=round(se_hac, 4), se_iid_s=round(se_iid_s, 4),
        se_hac_ratio=round(se_hac / se_iid_s, 4), t_iid=round(t_iid, 4), t_hac=round(t_hac, 4),
        mean_ramadan=round(float(y[M].mean()), 4), mean_other=round(float(y[~M].mean()), 4),
        verdict=verdict, robustness=rob, decade_pos=pos, decade_n=len(by_year),
        by_year=by_year, data_sha=sha_check(), rows=F["rows"], seeds=dict(boot=SEED_B, null=SEED_N, selftest=SEED_W, inject=SEED_INJ),
        env="Debian trixie, Python 3.11 /home/rakazo/venv/bin/python, numpy 2.4.6, pandas 3.1.1",
    )
    (OUT / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2))
    print(json.dumps({k: v for k, v in res.items() if k not in ("by_year",)}, ensure_ascii=False, indent=2))
    return res


def sha_check():
    return hashlib.sha256(DATA.read_bytes()).hexdigest()


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "power"
    if mode == "power":
        print(json.dumps(power(), ensure_ascii=False, indent=2))
    else:
        main()
