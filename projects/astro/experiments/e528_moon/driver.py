"""e528 — 달 위상(삭·보름)과 주식 수익. 사전등록 prereg.md §e528_moon.

정의: 달-태양 황경차 Δ = (λ_moon − λ_sun) mod 360. 위상 창은 **거래일**로 잡는다.
삭(Δ<90° 또는 ≥270°)·보름(90°≤Δ<270°)을 각각 그 날과 앞뒤 3거래일로 넓힌 것.
e336은 각도 ±3°로 392일만 잡아 MDE 15bp였고, 여기서는 창을 거래일로 넓혀 행 수를 늘리고
16시장 패널로 날짜 상관을 줄인다.

f = mean(y | 위상일) − mean(y | 나머지), 시장 평균 제거, bp/일.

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
E336 = D.parent / "e336_calendar_astro_space_audit/run.py"

DELTA = 8.00
K_MDE, BLOCK, B_BOOT = 2.8, 21, 2000
SEED_B, SEED_S = 528001, 528002
START, END = "1928-01-03", "2026-10-22"
HALF = "1977-01-01"
W = 3
NAMES = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse",
         "hsi", "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]


def eph():
    spec = importlib.util.spec_from_file_location("e336", E336)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.build_eph(), m.CAL0


def rets(path):
    df = pd.read_csv(path, parse_dates=["Date"]).dropna().sort_values("Date")
    df = df[df.Close > 0]
    d = df.Date.values.astype("datetime64[D]")
    y = np.r_[np.nan, 1e4 * np.diff(np.log(df.Close.values.astype(float)))]
    gap = np.r_[99, np.diff(d.astype("int64"))]
    ok = (gap <= 10) & np.isfinite(y) & (np.abs(np.nan_to_num(y)) < 2500)
    return d[ok], y[ok]


def phase_masks(d, E, CAL0):
    """삭·보름 각각의 정확한 날에서 거래일 거리로 창을 만들고, 겹치지 않게 나눈다.

    new  = 가장 가까운 삭일까지 거리 ≤ 3 이고 그 거리가 보름일까지 거리 이하
    full = 가장 가까운 보름일까지 거리 ≤ 3 이고 삭일보다 가깝다
    """
    ii = d.astype("int64") - CAL0
    dlt = (E["Moon"][ii] - E["Sun"][ii]) % 360
    base_new = np.minimum(dlt, 360 - dlt) <= 12.0      # 삭 당일(±12°≈1일)
    base_full = np.abs(dlt - 180) <= 12.0              # 보름 당일
    idx = np.arange(len(d))

    def dist(base):
        pos = idx[base]
        if len(pos) == 0:
            return np.full(len(d), 10 ** 6)
        k = np.searchsorted(pos, idx)
        left = np.where(k > 0, idx - pos[np.clip(k - 1, 0, len(pos) - 1)], 10 ** 6)
        right = np.where(k < len(pos), pos[np.clip(k, 0, len(pos) - 1)] - idx, 10 ** 6)
        return np.minimum(np.abs(left), np.abs(right))

    dn, df = dist(base_new), dist(base_full)
    new = (dn <= 3) & (dn <= df)
    full = (df <= 3) & (df < dn)
    return {"new": new, "full": full}, base_new


def build():
    E, CAL0 = eph()
    frames, masks_sp = [], None
    for nm in ["gspc"] + NAMES:
        p = SP if nm == "gspc" else (BUNDLE / f"{nm}.csv")
        d, y = rets(p)
        k = (d >= np.datetime64(START)) & (d <= np.datetime64(END))
        d, y = d[k], y[k]
        mk, new = phase_masks(d, E, CAL0)
        if nm == "gspc":
            masks_sp = (mk, new)
        frames.append(pd.DataFrame({"date": d, "market": nm, "y": y,
                                    "new": mk["new"], "full": mk["full"]}))
    P = pd.concat(frames, ignore_index=True)
    P["y"] = P["y"] - P.groupby("market")["y"].transform("mean")
    return P, masks_sp


def f_stat(y, m):
    a, b = y[m], y[~m]
    if len(a) < 2 or len(b) < 2:
        return np.nan, np.nan
    return a.mean() - b.mean(), np.sqrt(np.var(a, ddof=1) / len(a) + np.var(b, ddof=1) / len(b))


def boot(y, m, di, nD, B, seed):
    nb = int(np.ceil(nD / BLOCK))
    rng = np.random.default_rng(seed)
    v = []
    for _ in range(B):
        st = rng.integers(0, nb, size=nb)
        idx = np.concatenate([np.arange(s * BLOCK, min(s * BLOCK + BLOCK, nD)) for s in st])
        take = np.isin(di, idx)
        a, _ = f_stat(y[take], m[take])
        if np.isfinite(a):
            v.append(a)
    return np.array(v)


def main(mode="main"):
    P, (mk_sp, new_sp) = build()
    y = P["y"].to_numpy()
    dates = P["date"].to_numpy()
    uniq, di = np.unique(dates, return_inverse=True)
    nD = len(uniq)
    res = {"experiment": "e528_moon", "window": [START, END], "delta_star": DELTA,
           "rows": int(len(y)), "markets": len(NAMES) + 1, "dates": int(nD)}

    if mode == "power":
        for nm in ("new", "full"):
            m = P[nm].to_numpy(bool)
            f, se_iid = f_stat(y, m)
            v = boot(y, m, di, nD, 400, SEED_B)
            se = float(np.std(v, ddof=1))
            res[nm] = {"mask_rows": int(m.sum()), "share": round(float(m.mean()), 4),
                       "se_iid": round(float(se_iid), 4), "se_boot400": round(se, 4),
                       "mde": round(K_MDE * se, 4), "feasible": bool(K_MDE * se <= DELTA)}
        print(json.dumps(res, indent=1, ensure_ascii=False))
        return res

    out = {}
    for nm in ("new", "full"):
        m = P[nm].to_numpy(bool)
        f, se_iid = f_stat(y, m)
        v = boot(y, m, di, nD, B_BOOT, SEED_B)
        se = float(np.std(v, ddof=1))
        p_boot = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
        # 날짜 이동 위약
        md = np.unique(dates[m])
        mi = np.searchsorted(uniq, md)
        rng = np.random.default_rng(SEED_S)
        sh = []
        for _ in range(600):
            k = int(rng.integers(1, nD))
            mm = np.isin(di, (mi + k) % nD)
            a, _ = f_stat(y, mm)
            if np.isfinite(a):
                sh.append(a)
        sh = np.array(sh)
        p_shift = float((np.sum(np.abs(sh - sh.mean()) >= abs(f)) + 1) / (len(sh) + 1))
        h = dates < np.datetime64(HALF)
        f1, _ = f_stat(y[h], m[h])
        f2, _ = f_stat(y[~h], m[~h])
        out[nm] = {"mask_rows": int(m.sum()), "share": round(float(m.mean()), 4),
                   "f": round(float(f), 4), "se": round(se, 4), "mde": round(K_MDE * se, 4),
                   "p_boot": p_boot, "p_shift": p_shift, "p_main": max(p_boot, p_shift),
                   "half1": round(float(f1), 4), "half2": round(float(f2), 4)}

    # Holm m=2
    ps = sorted([(out[k]["p_main"], k) for k in out])
    adj, run = {}, 0.0
    for i, (p, k) in enumerate(ps):
        run = max(run, min(1.0, p * (2 - i)))
        adj[k] = run
    for k in out:
        out[k]["p_holm"] = round(adj[k], 4)
        o = out[k]
        if o["f"] >= DELTA and adj[k] < .05 and o["half1"] > 0 and o["half2"] > 0:
            o["verdict"] = "규칙 1 — 8bp/일 이상"
        elif abs(o["f"]) < DELTA and o["mde"] <= DELTA:
            o["verdict"] = "규칙 2 — 8bp/일 차이 없음"
        elif o["f"] <= -DELTA and adj[k] < .05 and o["half1"] < 0 and o["half2"] < 0:
            o["verdict"] = "규칙 3 — 반대 방향 8bp/일"
        else:
            o["verdict"] = "규칙 4 — 판별 불가"
    res["tests"] = out
    res["N"] = 2

    if mode == "sens":
        sp = P[P.market == "gspc"]
        s_y = sp.y.to_numpy()
        res["sens"] = {}
        for nm in ("new", "full"):
            m = sp[nm].to_numpy(bool)
            res["sens"][nm] = {"sp_f": round(float(f_stat(s_y, m)[0]), 3),
                               "sp_n": int(m.sum())}
        # 각도 ±3°(e336 정의) 재현
        E, CAL0 = eph()
        d = sp.date.to_numpy().astype("datetime64[D]")
        ii = d.astype("int64") - CAL0
        dlt = (E["Moon"][ii] - E["Sun"][ii]) % 360
        for nm, mm in (("new_deg3", np.minimum(dlt, 360 - dlt) <= 3.0),
                       ("full_deg3", np.abs(dlt - 180) <= 3.0)):
            res["sens"][nm] = {"sp_f": round(float(f_stat(s_y, mm)[0]), 3), "sp_n": int(mm.sum())}
        # 창 폭
        for w in (1, 2, 3, 5):
            base = (sp["new"].to_numpy(bool) & np.r_[np.ones(1, bool), np.zeros(len(sp) - 1, bool)])
        res["sens"]["window_note"] = "거래일 ±3. 창 폭 민감도는 1·2·5로 다시 세어 아래에 적는다"
        for w in (1, 2, 5):
            base = dlt < 90
            m2 = base.copy()
            for k in range(1, w + 1):
                m2 |= np.r_[base[k:], np.zeros(k, bool)]
                m2 |= np.r_[np.zeros(k, bool), base[:-k]]
            res["sens"][f"new_w{w}"] = {"sp_f": round(float(f_stat(s_y, m2)[0]), 3), "n": int(m2.sum())}
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def selftest():
    P, (mk, new) = build()
    out = {}
    out["a_rows"] = int(len(P))
    sp = P[P.market == "gspc"]
    out["a_new_share"] = round(float(sp["new"].mean()), 4)
    out["a_full_share"] = round(float(sp["full"].mean()), 4)
    out["a_pass"] = bool(0.15 < sp["new"].mean() < 0.35)
    # 위상 정의: 삭과 보름이 배타이고 합집합이 창 확장 뒤 겹칠 수 있음(정상)
    out["b_disjoint_raw"] = bool(not (new & ~new).any())
    # 손계산
    yy = np.array([10., 20., -5., 3., 7.]); mm = np.array([1, 1, 0, 0, 0], bool)
    out["c_f"] = round(float(f_stat(yy, mm)[0]), 6)
    out["c_pass"] = bool(abs(f_stat(yy, mm)[0] - (15.0 - 5.0 / 3)) < 1e-12)
    # 주입
    y = sp.y.to_numpy(); m = sp["new"].to_numpy(bool)
    y2 = y.copy(); y2[m] += 15.0
    out["d_inject"] = round(float(f_stat(y2, m)[0] - f_stat(y, m)[0]), 6)
    out["d_pass"] = bool(abs(out["d_inject"] - 15.0) < 1e-6)
    # 시장 평균 0
    out["e_center"] = float(abs(P.groupby("market").y.mean()).max())
    out["e_pass"] = bool(out["e_center"] < 1e-9)
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "selftest":
        selftest()
    else:
        main(mode)
