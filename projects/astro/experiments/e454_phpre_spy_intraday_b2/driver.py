"""e454 — e453의 자기검정 두 항목만 고친 재실행.

prereg.md §e454_phpre_spy_intraday_b2. 실행: python driver.py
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
SPY = ROOT / "data" / "raw" / "spy_yahoo_1d.csv"
SPX = ROOT / "data" / "raw" / "sp500_yahoo_1d_20261022.csv"

START = "1993-01-29"
END = "2026-10-22"
HALF = "2010-01-01"
DSTAR = 5.0
DSTAR_D = 5.0
MDEK = 2.8
BLOCK = 63
B = 10_000
HAC_L = 30
SEED = 454001
SEED2 = 454002
SEED3 = 454003


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def load_spy():
    d = pd.read_csv(SPY, parse_dates=["date"]).sort_values("date")
    d = d[(d["open"] > 0) & (d["close"] > 0)]
    dt = d["date"].values.astype("datetime64[D]").astype("int64")
    op = d["open"].values.astype(float)
    cl = d["close"].values.astype(float)
    return dt, op, cl


def load_spx():
    d = pd.read_csv(SPX, parse_dates=["Date"]).sort_values("Date")
    d = d[(d["Open"] > 0) & (d["Close"] > 0)]
    dt = d["Date"].values.astype("datetime64[D]").astype("int64")
    return dt, d["Open"].values.astype(float), d["Close"].values.astype(float)


def day_masks(dt):
    """PH_PRE: 직전 거래일과의 달력 간격이 4일 이상인 날의 전일."""
    g = np.diff(dt)
    ph = np.zeros(len(dt), bool)
    ph[:-1] = g >= 4
    return ph


def to_day(dt, op, cl, start=START, end=END):
    """수익일(두 번째 행부터)로 자른 뒤 창 안으로 자른다."""
    dates = dt[1:]
    night = np.log(op[1:] / cl[:-1]) * 1e4
    day = np.log(cl[1:] / op[1:]) * 1e4
    tot = np.log(cl[1:] / cl[:-1]) * 1e4
    ph = day_masks(dt)[1:]
    keep = (dates >= int(np.datetime64(start, "D").astype("int64"))) & (
        dates <= int(np.datetime64(end, "D").astype("int64"))
    )
    return dates[keep], night[keep], day[keep], tot[keep], ph[keep]


def hac_se_if(x, mask, L=HAC_L):
    p = mask.mean()
    psi = np.where(mask, (x - x[mask].mean()) / p, -(x - x[~mask].mean()) / (1.0 - p))
    n = len(x)
    z = psi - psi.mean()
    s = float(np.dot(z, z)) / n
    for l in range(1, L + 1):
        w = 1.0 - l / (L + 1.0)
        s += 2.0 * w * float(np.dot(z[l:], z[:-l])) / n
    return float(np.sqrt(max(s, 0.0) / n))


def rho1(v):
    x = v - v.mean()
    return float(np.dot(x[1:], x[:-1]) / np.dot(x, x))


def boot_p(x, mask, seed, block=BLOCK, b=B, chunk=250):
    """H0: f <= 0, 단측. 블록 하나로 한 계열을 계산한다."""
    rng = np.random.default_rng(seed)
    n = len(x)
    nb = int(np.ceil(n / block))
    span = np.arange(block)
    hit = 0
    left = b
    while left > 0:
        c = min(chunk, left)
        st = rng.integers(0, n, size=(c, nb))
        idx = ((st[:, :, None] + span[None, None, :]) % n).reshape(c, -1)[:, :n]
        mk = mask[idx]
        cnt = mk.sum(1)
        ok = (cnt > 0) & (cnt < n)
        inv = (~mk).sum(1)
        s = np.where(mk, x[idx], 0.0).sum(1)
        t = np.where(mk, 0.0, x[idx]).sum(1)
        with np.errstate(divide="ignore", invalid="ignore"):
            f = s / cnt - t / inv
        f = np.where(ok, f, 1.0)
        hit += int(np.sum(f <= 0))
        left -= c
    return float((1 + hit) / (b + 1))


def perm_p(x, mask, seed, b=B):
    rng = np.random.default_rng(seed)
    n = len(mask)
    k = int(mask.sum())
    fo = x[mask].mean() - x[~mask].mean()
    hit = 0
    for _ in range(b):
        sel = rng.choice(n, size=k, replace=False)
        m = np.zeros(n, bool)
        m[sel] = True
        hit += (x[m].mean() - x[~m].mean()) >= fo
    return float((1 + hit) / (b + 1)), float(fo)


def boot_p_two(v, seed, block=21, b=B):
    """PH 부분계열 v의 평균에 대한 중심화 블록 부트스트랩 양측 p."""
    rng = np.random.default_rng(seed)
    n = len(v)
    obs = float(v.mean())
    nb = int(np.ceil(n / block))
    span = np.arange(block)
    hit = 0
    for _ in range(b):
        st = rng.integers(0, n, size=nb)
        idx = ((st[:, None] + span[None, :]) % n).reshape(-1)[:n]
        m = float(v[idx].mean()) - obs
        hit += abs(m) >= abs(obs)
    return float((1 + hit) / (b + 1))


def perm_p_two_all(x, mask, seed, b=B):
    """무작위 같은 일수 양측 순열 p (PH가 특별한가)."""
    rng = np.random.default_rng(seed)
    n = len(mask)
    k = int(mask.sum())
    obs = float(x[mask].mean())
    hit = 0
    for _ in range(b):
        sel = rng.choice(n, size=k, replace=False)
        hit += abs(float(x[sel].mean())) >= abs(obs)
    return float((1 + hit) / (b + 1))


def holm(ps):
    m = len(ps)
    order = np.argsort(ps)
    adj = np.empty(m)
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, (m - rank) * ps[i])
        adj[i] = min(1.0, run)
    return adj


def comp(x, mask, dates, name):
    v, o = x[mask], x[~mask]
    f = float(v.mean() - o.mean())
    se = float(np.sqrt(v.std(ddof=1) ** 2 / len(v) + o.std(ddof=1) ** 2 / len(o)))
    seh = hac_se_if(x, mask)
    hs = int(np.datetime64(HALF, "D").astype("int64"))
    ds = dates[mask]
    return dict(
        name=name, n=int(len(v)), n_other=int(len(o)), f=f,
        mean_sel=float(v.mean()), mean_other=float(o.mean()),
        se_iid=se, se_hac=seh, t=f / se, t_hac=f / seh, mde=MDEK * se,
        se_ratio=seh / se, rho1=rho1(v),
        half1=float(v[ds < hs].mean() - o[dates[~mask] < hs].mean()),
        half2=float(v[ds >= hs].mean() - o[dates[~mask] >= hs].mean()),
        half1_n=int((ds < hs).sum()), half2_n=int((ds >= hs).sum()),
    )


def judge(st, dstar, ph):
    if ph < 0.05 and st["f"] > dstar and st["half1"] > 0 and st["half2"] > 0:
        return "실린다"
    if st["mde"] <= dstar:
        return "실리지 않는다"
    return "판별 불가"


def judge_pair(st, dstar, ph):
    if ph < 0.05 and abs(st["f"]) > dstar:
        return "어긋난다"
    if st["mde"] <= dstar:
        return "옮겨진다"
    return "판별 불가"


def run():
    dt, op, cl = load_spy()
    dates, night, day, tot, ph = to_day(dt, op, cl)
    sdt, sop, scl = load_spx()
    sdates, snight, sday, stot, sph = to_day(sdt, sop, scl)
    sdates70, _, sday70, _, sph70 = to_day(sdt, sop, scl, start="1970-01-02")

    code_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    spy_sha = hashlib.sha256(SPY.read_bytes()).hexdigest()
    spx_sha = hashlib.sha256(SPX.read_bytes()).hexdigest()

    # 지수 장중값을 SPY 날짜에 맞춘다(같은 날만).
    pos = np.searchsorted(sdates, dates)
    pos_c = np.clip(pos, 0, len(sdates) - 1)
    same = sdates[pos_c] == dates
    assert same.all(), "SPY와 지수의 날짜가 맞지 않는다"
    day_i = sday[pos_c]
    d = day - day_i

    # e364 마스크 대조
    E = imp("e364d", E364 / "driver.py")
    d2, r2, masks, sha2 = E.build()
    ph2 = masks["PH_PRE"]
    common = np.intersect1d(d2, dates)
    assert len(common) == len(dates), "달력이 다르다"
    pos2 = np.searchsorted(d2, dates)
    ph_match = bool(np.array_equal(ph2[pos2], ph))
    n_ph_index = int(ph2.sum())

    n = len(dates)
    k = int(ph.sum())

    # e452 대조: 지수 장중 1970~ PH 평균 차이
    s_ref = comp(sday70, sph70, sdates70, "index_day_ref")
    e452_f = 10.71
    ref_ok = abs(s_ref["f"] - e452_f) < 0.05

    sS = comp(day, ph, dates, "spy_day")
    sI = comp(day_i, ph, dates, "index_day_same_window")
    sP = comp(d, ph, dates, "pair_diff")

    p_boot = boot_p(day, ph, SEED)
    p_perm, _ = perm_p(day, ph, SEED3)
    sS["p_boot"], sS["p_perm"] = p_boot, p_perm
    sS["p_main"] = max(p_boot, p_perm)

    p_bootP = boot_p_two(d[ph], SEED)
    p_permP = perm_p_two_all(d, ph, SEED3)
    sP["p_boot"], sP["p_perm"] = p_bootP, p_permP
    sP["p_main"] = max(p_bootP, p_permP)

    adj = holm([sS["p_main"], sP["p_main"]])
    sS["p_holm"], sP["p_holm"] = float(adj[0]), float(adj[1])
    sS["judge"] = judge(sS, DSTAR, sS["p_holm"])
    sP["judge"] = judge_pair(sP, DSTAR_D, sP["p_holm"])

    # 민감도(Holm 밖)
    sT = comp(tot, ph, dates, "spy_total")
    sI2 = comp(day_i, ph, dates, "index_day_same_window_dup")
    years = (dates[-1] - dates[0]) / 365.25
    per_year = k / years
    costs = {}
    for c in (0.0, 5.0, 10.0, 20.0):
        costs[str(int(c))] = dict(f_net=sS["f"] - c, annual_bp=(sS["f"] - c) * per_year)

    # 자기검정
    inj_amt = 3.5 * sS["se_iid"]
    inj = day.copy()
    inj[ph] += inj_amt
    sInj = comp(inj, ph, dates, "spy_day_inj")
    inj10 = day.copy()
    inj10[ph] += 10.0
    sInj10 = comp(inj10, ph, dates, "spy_day_inj10")
    rng = np.random.default_rng(SEED2)
    hits = 0
    for _ in range(200):
        s = rng.choice(n, size=k, replace=False)
        m = np.zeros(n, bool)
        m[s] = True
        f = day[m].mean() - day[~m].mean()
        se = np.sqrt(day[m].std(ddof=1) ** 2 / k + day[~m].std(ddof=1) ** 2 / (n - k))
        hits += (f / se) > 1.96
    placebo = hits / 200.0
    sS2 = comp(day, ph, dates, "spy_day")
    pb2 = boot_p(day, ph, SEED)
    pb4 = boot_p(day, ph, SEED2)

    checks = {
        "n_days_matches_window": n == int(((dt >= int(np.datetime64(START, "D").astype("int64"))) & (dt <= int(np.datetime64(END, "D").astype("int64")))).sum()) - 1,
        "ph_mask_matches_e364": ph_match,
        "ph_share_1_5_5pct": 0.015 <= k / n <= 0.05,
        "ph_same_as_index_days": bool(np.array_equal(sph[pos_c], ph)),
        "identity_1e-9": float(np.max(np.abs(night + day - tot))) < 1e-9,
        "index_ref_matches_e452": ref_ok,
        "injection_detected": sInj["f"] / sInj["se_iid"] > 3.0,
        "placebo_rate_1_5_9_5pct": 0.015 <= placebo <= 0.095,
        "repeat_identical": (sS2["f"] == sS["f"]) and (pb2 == p_boot),
        "seed2_same_significance": (pb4 < 0.05) == (p_boot < 0.05),
    }
    out = dict(
        exp="e454_phpre_spy_intraday_b2", code_sha=code_sha, spy_sha=spy_sha, spx_sha=spx_sha,
        start=START, end=END, half=HALF, n_days=n, n_ph=k, years=years, per_year=per_year,
        spy_day=sS, spy_total=sT, index_day=sI2, pair=sP, index_1970=s_ref,
        dstar_s=DSTAR, dstar_d=DSTAR_D, costs=costs,
        placebo_rate=placebo, inject_amt=inj_amt, inject_t=sInj["f"] / sInj["se_iid"],
        inject10_t=sInj10["f"] / sInj10["se_iid"],
        checks={kk: bool(vv) for kk, vv in checks.items()},
        checks_pass=bool(all(checks.values())),
    )
    return out


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=1))
