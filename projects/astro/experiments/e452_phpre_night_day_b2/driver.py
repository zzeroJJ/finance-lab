"""e452 — e143 휴장 전일 효과의 밤 갭·장중 성분 분해.

prereg.md §e452_phpre_night_day. 실행: python driver.py [selftest]
"""
import json
import hashlib
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
E364 = D.parent / "e364_seasonal_portfolio"
ROOT = D.parents[3]
RAW = ROOT / "data" / "raw" / "sp500_yahoo_1d_20261022.csv"

BLOCK = 63
B = 10_000
SEED = 452001
SEED2 = 452002
SEED3 = 452003
HALF = "1998-01-01"
MDEK = 2.8
DSTAR_N = 5.0
DSTAR_D = 20.0
HAC_L = 30
START = "1970-01-02"
END = "2026-10-22"


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def load():
    d = pd.read_csv(RAW, parse_dates=["Date"]).sort_values("Date")
    d = d[(d["Close"] > 0) & (d["Open"] > 0)]
    dt = d["Date"].values.astype("datetime64[D]").astype("int64")
    op = d["Open"].values.astype(float)
    cl = d["Close"].values.astype(float)
    return dt, op, cl


def build():
    dt, op, cl = load()
    dates = dt[1:]
    night = np.log(op[1:] / cl[:-1]) * 1e4
    day = np.log(cl[1:] / op[1:]) * 1e4
    tot = np.log(cl[1:] / cl[:-1]) * 1e4
    gap = np.concatenate([[99], np.diff(dt.astype("int64"))])
    ph = np.zeros(len(dates), bool)
    idx = np.where(gap[1:] >= 4)[0]
    idx = idx[idx > 0] - 1
    ph[idx] = True
    keep = (dates >= int(np.datetime64(START, "D").astype("int64"))) & (
        dates <= int(np.datetime64(END, "D").astype("int64"))
    )
    return dates[keep], night[keep], day[keep], tot[keep], ph[keep]


def hac_se_if(x, mask, L=HAC_L):
    """두 집단 차이의 영향함수 기반 HAC 표준오차."""
    p = mask.mean()
    psi = np.where(mask, (x - x[mask].mean()) / p, -(x - x[~mask].mean()) / (1.0 - p))
    n = len(x)
    m = psi.mean()
    z = psi - m
    s = float(np.dot(z, z)) / n
    for l in range(1, L + 1):
        w = 1.0 - l / (L + 1.0)
        s += 2.0 * w * float(np.dot(z[l:], z[:-l])) / n
    return float(np.sqrt(max(s, 0.0) / n))


def rho1(v):
    x = v - v.mean()
    return float(np.dot(x[1:], x[:-1]) / np.dot(x, x))


def boot_p(night, day, mask, seed, block=BLOCK, b=B, chunk=250):
    """H0: f <= 0, 단측. 블록 하나로 밤·장중을 같이 계산한다."""
    rng = np.random.default_rng(seed)
    n = len(night)
    nb = int(np.ceil(n / block))
    span = np.arange(block)
    hitN = hitD = 0
    left = b
    while left > 0:
        c = min(chunk, left)
        st = rng.integers(0, n, size=(c, nb))
        idx = ((st[:, :, None] + span[None, None, :]) % n).reshape(c, -1)[:, :n]
        mk = mask[idx]
        cnt = mk.sum(1)
        ok = (cnt > 0) & (cnt < n)
        inv = (~mk).sum(1)
        sN = np.where(mk, night[idx], 0.0).sum(1)
        sD = np.where(mk, day[idx], 0.0).sum(1)
        tN = np.where(mk, 0.0, night[idx]).sum(1)
        tD = np.where(mk, 0.0, day[idx]).sum(1)
        with np.errstate(divide="ignore", invalid="ignore"):
            fN = sN / cnt - tN / inv
            fD = sD / cnt - tD / inv
        fN = np.where(ok, fN, 0.0)
        fD = np.where(ok, fD, 0.0)
        hitN += int(np.sum(fN <= 0))
        hitD += int(np.sum(fD <= 0))
        left -= c
    return float((1 + hitN) / (b + 1)), float((1 + hitD) / (b + 1))


def perm_p(night, day, mask, seed, b=B):
    rng = np.random.default_rng(seed)
    n = len(mask)
    k = int(mask.sum())
    fNo = night[mask].mean() - night[~mask].mean()
    fDo = day[mask].mean() - day[~mask].mean()
    hn = hd = 0
    for _ in range(b):
        sel = rng.choice(n, size=k, replace=False)
        m = np.zeros(n, bool)
        m[sel] = True
        hn += (night[m].mean() - night[~m].mean()) >= fNo
        hd += (day[m].mean() - day[~m].mean()) >= fDo
    return float((1 + hn) / (b + 1)), float((1 + hd) / (b + 1))


def holm(ps):
    m = len(ps)
    order = np.argsort(ps)
    adj = np.empty(m)
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, (m - rank) * ps[i])
        adj[i] = min(1.0, run)
    return adj


def comp(x, mask, dates, name, seed):
    v = x[mask]
    o = x[~mask]
    f = float(v.mean() - o.mean())
    sdp = float(v.std(ddof=1))
    sdo = float(o.std(ddof=1))
    n, m = len(v), len(o)
    se = float(np.sqrt(sdp ** 2 / n + sdo ** 2 / m))
    seh = hac_se_if(x, mask)
    hs = int(np.datetime64(HALF, "D").astype("int64"))
    ds = dates[mask]
    return dict(
        name=name, n=n, n_other=m, f=f, mean_sel=float(v.mean()), mean_other=float(o.mean()),
        sd=float(x.std(ddof=1)), se_iid=se, se_hac=seh, t=f / se, t_hac=f / seh,
        mde=MDEK * se, rho1=rho1(v), half1=float(v[ds < hs].mean() - o[dates[~mask] < hs].mean()),
        half2=float(v[ds >= hs].mean() - o[dates[~mask] >= hs].mean()),
        half1_n=int((ds < hs).sum()), half2_n=int((ds >= hs).sum()),
    )


def judge(st, dstar, p_holm):
    ok = p_holm < 0.05 and st["f"] > dstar and st["half1"] > 0 and st["half2"] > 0
    if ok:
        return "실렸다"
    if st["mde"] <= dstar:
        return "실리지 않음"
    return "판별 불가"


def run(selftest=False):
    dates, night, day, tot, ph = build()
    code_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    data_sha = hashlib.sha256(RAW.read_bytes()).hexdigest()

    E = imp("e364d", E364 / "driver.py")
    d2, r2, masks, sha2 = E.build()
    ph2 = masks["PH_PRE"]
    common = np.intersect1d(d2, dates)
    assert len(common) == len(dates), "달력이 다르다"
    pos = np.searchsorted(d2, dates)
    assert np.array_equal(ph2[pos], ph), "PH_PRE 재구성이 e364와 다르다"

    n = len(dates)
    k = int(ph.sum())
    noci = night.copy()
    noci_not = day.copy()

    # 효과 주입·위약 (자기검정)
    inj = night.copy()
    inj[ph] += 10.0
    injN = comp(inj, ph, dates, "night_inj", SEED)
    rng = np.random.default_rng(SEED2)
    hits = 0
    for _ in range(200):
        s = rng.choice(n, size=k, replace=False)
        m = np.zeros(n, bool)
        m[s] = True
        f = noci[m].mean() - noci[~m].mean()
        se = np.sqrt(noci[m].std(ddof=1) ** 2 / k + noci[~m].std(ddof=1) ** 2 / (n - k))
        hits += (f / se) > 1.96
    placebo = hits / 200.0

    sN = comp(night, ph, dates, "night", SEED)
    sD = comp(day, ph, dates, "day", SEED)
    sT = comp(tot, ph, dates, "total", SEED)
    pb_N, pb_D = boot_p(night, day, ph, SEED)
    pp_N, pp_D = perm_p(night, day, ph, SEED3)
    sN["p_boot"], sN["p_perm"] = pb_N, pp_N
    sD["p_boot"], sD["p_perm"] = pb_D, pp_D
    sN["p_main"] = max(pb_N, pp_N)
    sD["p_main"] = max(pb_D, pp_D)
    adj = holm([sN["p_main"], sD["p_main"]])
    sN["p_holm"], sD["p_holm"] = float(adj[0]), float(adj[1])
    sN["judge"] = judge(sN, DSTAR_N, sN["p_holm"])
    sD["judge"] = judge(sD, DSTAR_D, sD["p_holm"])

    # 반복 실행 일치
    sN2 = comp(night, ph, dates, "night", SEED)
    pb2, _ = boot_p(night, day, ph, SEED)
    sN3 = comp(night, ph, dates, "night", SEED2)
    pb4, _ = boot_p(night, day, ph, SEED2)

    checks = {
        "n_days_14324": n == 14324,
        "ph_352": k == 352,
        "identity_1e-9": float(np.max(np.abs(night + day - tot))) < 1e-9,
        "component_sum_matches_total": abs(sN["f"] + sD["f"] - sT["f"]) < 0.01,
        "repeat_identical": (sN2["f"] == sN["f"]) and (pb2 == pb_N),
        "injection_detected": injN["f"] / injN["se_iid"] > 3.0,
        "placebo_rate_1_5_9_5pct": 0.015 <= placebo <= 0.095,
        "seed2_same_significance": (pb4 < 0.05) == (pb_N < 0.05),
    }
    out = dict(
        exp="e452_phpre_night_day", code_sha=code_sha, data_sha=data_sha, start=START, end=END,
        n_days=n, n_ph=k, night=sN, day=sD, total=sT, dstar_n=DSTAR_N, dstar_d=DSTAR_D,
        placebo_rate=placebo, inject_f=injN["f"], inject_t=injN["f"] / injN["se_iid"],
        checks={k2: bool(v2) for k2, v2 in checks.items()}, checks_pass=bool(all(checks.values())),
    )
    return out


if __name__ == "__main__":
    o = run()
    print(json.dumps(o, ensure_ascii=False, indent=1))
