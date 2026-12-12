"""e530 — 중간선거 해 4~9월 약세(e529 U22 −8.84bp)를 갈라 본다.

주 검정(차분의 차분): 같은 해 안에서 4~9월과 10월~다음해 3월을 비교해 연도 수준 효과를 없앤 뒤,
중간선거 해와 아닌 해의 차이를 뺀다.

f = [mean(4~9월) − mean(10~3월) | 중간선거 해] − [같은 차이 | 비중간선거 해], bp/일.

사용: python driver.py [power|main|sens|selftest]
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
SP = ROOT / "data/raw/sp500_yahoo_1d_20261022.csv"
BUNDLE = ROOT / "data/raw/global_index_bundle_20261022"

DELTA = 4.00
K_MDE, BLOCK, B_BOOT = 2.8, 21, 2000
SEED_B, SEED_S = 530001, 530002
START, END = "1928-01-03", "2026-10-22"
HALF = "1977-01-01"
NAMES = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse",
         "hsi", "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]


def rets(path):
    df = pd.read_csv(path, parse_dates=["Date"]).dropna().sort_values("Date")
    df = df[df.Close > 0]
    d = df.Date.values.astype("datetime64[D]")
    c = df.Close.values.astype(float)
    y = np.r_[np.nan, 1e4 * np.diff(np.log(c))]
    gap = np.r_[99, np.diff(d.astype("int64"))]
    ok = (gap <= 10) & np.isfinite(y) & (np.abs(np.nan_to_num(y)) < 2500)
    return d[ok], y[ok]


def season(d):
    """weak = 4~9월, strong = 10월~다음해 3월. 회계연도 라벨 = 4월에 시작하는 연도."""
    yr = d.astype("datetime64[Y]").astype(int) + 1970
    mo = d.astype("datetime64[M]").astype(int) % 12 + 1
    weak = (mo >= 4) & (mo <= 9)
    fy = np.where(mo >= 4, yr, yr - 1)
    return weak, fy


def build():
    frames = []
    for nm in ["gspc"] + NAMES:
        p = SP if nm == "gspc" else (BUNDLE / f"{nm}.csv")
        d, y = rets(p)
        k = (d >= np.datetime64(START, "D")) & (d <= np.datetime64(END, "D"))
        d, y = d[k], y[k]
        weak, fy = season(d)
        frames.append(pd.DataFrame({"date": d, "market": nm, "y": y, "weak": weak, "fy": fy}))
    P = pd.concat(frames, ignore_index=True)
    P["y"] = P["y"] - P.groupby("market")["y"].transform("mean")
    P["mid"] = (P.fy % 4) == 2
    return P


def did(P):
    """f_DiD = (약한반기−강한반기 | 중간선거) − (같은 차이 | 비중간선거)."""
    g = P.groupby(["market", "fy", "mid", "weak"]).y.mean().unstack("weak")
    g = g.dropna()
    # g[True] = 4~9월 평균, g[False] = 10~3월 평균
    diff = g[True] - g[False]
    mid = diff[diff.index.get_level_values("mid")]
    non = diff[~diff.index.get_level_values("mid")]
    return float(mid.mean() - non.mean()), mid, non


def did_boot(P, di, nD, B, seed):
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(nD / BLOCK))
    v = []
    for _ in range(B):
        st = rng.integers(0, nb, size=nb)
        idx = np.concatenate([np.arange(s * BLOCK, min(s * BLOCK + BLOCK, nD)) for s in st])
        take = np.isin(di, idx)
        try:
            f, _, _ = did(P[take])
            if np.isfinite(f):
                v.append(f)
        except Exception:
            continue
    return np.array(v)


def main(mode="main"):
    P = build()
    uniq, di = np.unique(P.date.to_numpy(), return_inverse=True)
    nD = len(uniq)
    f, mid, non = did(P)
    res = {"experiment": "e530_midterm_did", "window": [START, END], "delta_star": DELTA,
           "rows": int(len(P)), "dates": int(nD),
           "n_mid_years": int(len(mid)), "n_non_years": int(len(non))}
    if mode != "power":
        res["mid_year_mean"] = round(float(mid.mean()), 3)
        res["non_year_mean"] = round(float(non.mean()), 3)
        res["f"] = round(float(f), 4)

    if mode == "power":
        v = did_boot(P, di, nD, 400, SEED_B)
        se = float(v.std(ddof=1))
        res.update({"se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
                    "feasible": bool(K_MDE * se <= DELTA)})
        print(json.dumps(res, indent=1, ensure_ascii=False))
        return res

    v = did_boot(P, di, nD, B_BOOT, SEED_B)
    se = float(v.std(ddof=1))
    p_boot = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    # 위약: 중간선거 연도 라벨을 4년 주기로 밀기
    rng = np.random.default_rng(SEED_S)
    sh = []
    for k in (1, 3):
        Q = P.copy()
        Q["mid"] = ((Q.fy + k) % 4) == 2
        try:
            a, _, _ = did(Q)
            if np.isfinite(a):
                sh.append(a)
        except Exception:
            pass
    h = P.date.to_numpy() < np.datetime64(HALF, "D")
    f1, _, _ = did(P[h])
    f2, _, _ = did(P[~h])
    mde = K_MDE * se
    if f <= -DELTA and p_boot < .05 and f1 < 0 and f2 < 0:
        verdict = "규칙 1 — 중간선거 해 4~9월이 실제로 더 약하다"
    elif abs(f) < DELTA and mde <= DELTA:
        verdict = "규칙 2 — 계절 상호작용 없음(연도 수준 효과)"
    elif f >= DELTA and p_boot < .05 and f1 > 0 and f2 > 0:
        verdict = "규칙 3 — 반대 방향"
    else:
        verdict = "규칙 4 — 판별 불가"
    res.update({"se": round(se, 4), "mde": round(mde, 4), "p_boot": p_boot,
                "shift_k1_k3": [round(float(x), 3) for x in sh],
                "half1": round(float(f1), 4), "half2": round(float(f2), 4),
                "verdict": verdict})

    if mode == "sens":
        out = {}
        # 연도별 기여
        out["by_year"] = {int(i[1]): round(float(v), 1) for i, v in mid.items()}
        # 지역
        for grp, nm in ((P.market == "gspc", "us"), (P.market != "gspc", "nonus")):
            a, _, _ = did(P[grp])
            out[nm] = round(float(a), 3)
        # 시대
        for lo, hi in ((1928, 1969), (1970, 2026)):
            sel = (P.fy >= lo) & (P.fy <= hi)
            try:
                a, _, _ = did(P[sel])
                out[f"era_{lo}_{hi}"] = round(float(a), 3)
            except Exception:
                out[f"era_{lo}_{hi}"] = None
        # e529 원래 정의(4~9월 대 나머지)를 연도 고정 없이
        m = P.weak.to_numpy(bool)
        y = P.y.to_numpy()
        a, b = y[m], y[~m]
        out["raw_u22"] = round(float(a.mean() - b.mean()), 3)
        out["raw_u22_mid_only"] = round(float(y[m & P.mid.to_numpy()].mean()
                                             - y[~m & P.mid.to_numpy()].mean()), 3)
        res["sens"] = out
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def selftest():
    P = build()
    out = {"rows": int(len(P)), "mid_rows": int(P.mid.sum())}
    f, mid, non = did(P)
    out["did"] = round(float(f), 4)
    # 손계산 장난감
    T = pd.DataFrame({"market": ["a"] * 8, "fy": [2000, 2000, 2001, 2001, 2002, 2002, 2003, 2003],
                      "mid": [False, False, False, False, True, True, True, True],
                      "weak": [True, False, True, False, True, False, True, False],
                      "y": [10., 0., 10., 0., -5., 5., 0., 0.]})
    g = T.groupby(["market", "fy", "mid", "weak"]).y.mean().unstack("weak")
    d_ = g[True] - g[False]
    mid_ = d_[d_.index.get_level_values("mid")]
    non_ = d_[~d_.index.get_level_values("mid")]
    out["hand"] = round(float(mid_.mean() - non_.mean()), 6)
    out["hand_pass"] = bool(abs(out["hand"] - ((0.0 + 0.0) / 2 - (10.0 + 10.0) / 2)) < 1e-9)
    out["center"] = float(abs(P.groupby("market").y.mean()).max())
    out["center_pass"] = bool(out["center"] < 1e-9)
    out["mid_year_list"] = sorted({int(x) for x in P[P.mid].fy.unique()})[:6]
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "selftest":
        selftest()
    else:
        main(mode)
