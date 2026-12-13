"""e532 — 중간선거 해 4~9월 약세를 1871~1927 표본 밖에서 확인한다.

자료: Shiller 월별 S&P(1871-01~2026-10, sp_price 월평균 + cpi). 실질 수익 = (P_t/P_{t-1})·(CPI_{t-1}/CPI_t) − 1.

주 검정(차분의 차분, 월 단위):
f = [mean(4~9월) − mean(10~3월) | 중간선거 회계연도] − [같은 차이 | 비중간선거], bp/월.

사용: python driver.py [power|main|sens|selftest]
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
SRC = ROOT / "data/raw/shiller_ie_data_monthly.csv"

DELTA = 120.0
K_MDE, BLOCK, B_BOOT = 2.8, 6, 4000      # 월 단위라 블록 6개월
SEED_B, SEED_S = 532001, 532002
OOS = 1928                               # 여기부터가 기존 표본


def load(real=True):
    d = pd.read_csv(SRC)
    d["t"] = pd.PeriodIndex(d.month, freq="M").to_timestamp()
    d = d.sort_values("t").reset_index(drop=True)
    p = d.sp_price.astype(float)
    r = p.pct_change() * 10000.0            # bp/월
    if real:
        c = d.cpi.astype(float)
        r = ((1 + r / 10000.0) * (c.shift(1) / c) - 1) * 10000.0
    d["r"] = r
    d = d.dropna(subset=["r"]).reset_index(drop=True)
    d["yr"] = d.t.dt.year
    d["mo"] = d.t.dt.month
    d["weak"] = (d.mo >= 4) & (d.mo <= 9)
    d["fy"] = np.where(d.mo >= 4, d.yr, d.yr - 1)
    d["mid"] = (d.fy % 4) == 2
    return d


def did(d):
    g = d.groupby(["fy", "mid", "weak"]).r.mean().unstack("weak").dropna()
    diff = g[True] - g[False]
    mid = diff[diff.index.get_level_values("mid")]
    non = diff[~diff.index.get_level_values("mid")]
    return float(mid.mean() - non.mean()), mid, non


def did_boot(d, B, seed):
    """연 단위 재표집(월 블록 6개 = 1년이 아니라 연도 자체를 뽑는다)."""
    rng = np.random.default_rng(seed)
    g = d.groupby(["fy", "mid", "weak"]).r.mean().unstack("weak").dropna()
    diff = g[True] - g[False]
    lbl = diff.index.get_level_values("mid").to_numpy()
    v = diff.to_numpy(dtype=float)
    yrs = diff.index.get_level_values("fy").to_numpy()
    uy = np.unique(yrs)
    idx = {y: i for i, y in enumerate(uy)}
    take = np.array([idx[y] for y in yrs])
    n = len(uy)
    out = []
    for _ in range(B):
        s = rng.integers(0, n, size=n)
        m = np.isin(take, s)
        a, b = v[m & lbl], v[m & ~lbl]
        if len(a) > 1 and len(b) > 1:
            out.append(a.mean() - b.mean())
    return np.array(out)


def main(mode="main"):
    d = load(real=True)
    f, mid, non = did(d)
    res = {"experiment": "e532_shiller_midterm", "window": [str(d.t.min().date()), str(d.t.max().date())],
           "rows": int(len(d)), "delta_star": DELTA,
           "n_mid_years": int(len(mid)), "n_non_years": int(len(non)),
           "source": "shiller_ie_data_monthly (sp_price 월평균, cpi 실질)"}
    if mode != "power":
        res.update({"mid_year_mean": round(float(mid.mean()), 2),
                    "non_year_mean": round(float(non.mean()), 2), "f": round(float(f), 3)})

    if mode == "power":
        v = did_boot(d, 500, SEED_B)
        se = float(v.std(ddof=1))
        res.update({"se_boot500": round(se, 3), "mde": round(K_MDE * se, 3),
                    "feasible": bool(K_MDE * se <= DELTA)})
        print(json.dumps(res, indent=1, ensure_ascii=False))
        return res

    v = did_boot(d, B_BOOT, SEED_B)
    se = float(v.std(ddof=1))
    p_boot = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    mde = K_MDE * se

    # 표본 밖(1871~1927)과 기존(1928~) 반쪽
    pre = d[d.fy < OOS]
    post = d[d.fy >= OOS]
    f_pre, mid_pre, _ = did(pre)
    f_post, mid_post, _ = did(post)

    # 위약: 중간선거 라벨 4년 밀기
    Q = d.copy()
    Q["mid"] = ((Q.fy + 2) % 4) == 2
    f_plac, _, _ = did(Q)

    # 명목
    dn = load(real=False)
    f_nom, _, _ = did(dn)

    if f <= -DELTA and p_boot < .05 and f_pre < 0 and f_post < 0:
        verdict = "규칙 1 — 중간선거 해 4~9월이 실제로 더 약하다"
    elif abs(f) < DELTA and mde <= DELTA:
        verdict = "규칙 2 — 계절 상호작용 없음"
    elif f >= DELTA and p_boot < .05 and f_pre > 0 and f_post > 0:
        verdict = "규칙 3 — 반대 방향"
    else:
        verdict = "규칙 4 — 판별 불가"
    res.update({"se": round(se, 3), "mde": round(mde, 3), "p_boot": p_boot,
                "oos_pre1928": round(float(f_pre), 3), "n_mid_pre": int(len(mid_pre)),
                "in_sample_1928plus": round(float(f_post), 3), "n_mid_post": int(len(mid_post)),
                "placebo_shift2": round(float(f_plac), 3), "nominal_f": round(float(f_nom), 3),
                "verdict": verdict})

    if mode == "sens":
        res["sens"] = by_year(d)
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def by_year(d):
    g = d.groupby(["fy", "mid", "weak"]).r.mean().unstack("weak").dropna()
    diff = (g[True] - g[False])
    mid = diff[diff.index.get_level_values("mid")]
    out = {int(i): round(float(v), 1) for i, v in mid.items()}
    s = np.array(list(out.values()))
    return {"by_year": out, "mid_year_sd": round(float(s.std(ddof=1)), 2),
            "n_negative": int((s < 0).sum()), "n_years": int(len(s)),
            "us_era_pre1928_sd": None}


def selftest():
    d = load(real=True)
    out = {"rows": int(len(d)), "first": str(d.t.min().date()), "last": str(d.t.max().date())}
    out["mid_years"] = int(d[d.mid].fy.nunique())
    out["mid_years_pre1928"] = int(d[(d.mid) & (d.fy < 1928)].fy.nunique())
    out["a_pass"] = bool(out["mid_years"] >= 35 and out["rows"] > 1800)
    # 손계산 장난감
    T = pd.DataFrame({"fy": [2000, 2000, 2002, 2002], "mid": [False, False, True, True],
                      "weak": [True, False, True, False], "r": [10., 0., -5., 5.]})
    f, _, _ = did(T)
    out["hand"] = round(f, 6)
    out["hand_pass"] = bool(abs(f - (-20.0)) < 1e-9)
    # 주입: 중간선거 해 4~9월에서 200bp 빼면 f가 약 200만큼 내려간다
    Q = d.copy()
    Q.loc[Q.mid & Q.weak, "r"] -= 200.0
    f0, _, _ = did(d)
    f1, _, _ = did(Q)
    out["inject"] = round(f1 - f0, 3)
    out["inject_pass"] = bool(abs((f1 - f0) + 200.0) < 1e-6)
    # 실질 수익 sanity: 1871~2026 월평균 > 0
    out["mean_real_bp"] = round(float(d.r.mean()), 2)
    out["real_pass"] = bool(d.r.mean() > 0)
    out["cpi_used"] = bool(d.cpi.notna().all())
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "selftest":
        selftest()
    else:
        main(mode)
