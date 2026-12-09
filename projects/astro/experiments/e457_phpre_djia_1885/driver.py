"""e457 — 휴장 전일 효과의 1885~1927년 다우 구간.

prereg.md §e457_phpre_djia_1885. 실행: python driver.py [selftest|sens]
"""
import bisect
import json
import hashlib
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
DJ = Path.home() / "e111d" / "dja.csv"
SP = ROOT / "data" / "raw" / "sp500_yahoo_1d_20261022.csv"

NEW = ("1885-05-02", "1927-12-31")
MOD1 = ("1928-01-01", "1952-12-31")
MOD2 = ("1953-01-01", "2019-12-24")
HALF = "1906-12-31"
GAP_MAX = 7
RCLIP = 2500.0
BLOCK = 63
B = 10_000
B_PERM = 200
SEED = 457001
SEED2 = 457002
SEED3 = 457003
SEED4 = 457004
DSTAR = 15.0
MDEK = 2.8
HAC_L = 30


# ---------- 달력 규칙 ----------
def easter(y):
    a = y % 19
    b = y // 100
    c = y % 100
    dd = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - dd - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    mm = (a + 11 * h + 22 * l) // 451
    mo = (h + l - 7 * mm + 114) // 31
    da = ((h + l - 7 * mm + 114) % 31) + 1
    return date(y, mo, da)


def nth_mon(y, mo, n):
    x = date(y, mo, 1)
    while x.weekday() != 0:
        x += timedelta(1)
    return x + timedelta(7 * (n - 1))


def nth_wd(y, mo, wd, n):
    x = date(y, mo, 1)
    while x.weekday() != wd:
        x += timedelta(1)
    return x + timedelta(7 * (n - 1))


def last_mon(y, mo):
    x = date(y, mo + 1, 1) - timedelta(1)
    while x.weekday() != 0:
        x -= timedelta(1)
    return x


def sun_shift(d):
    return d + timedelta(1) if d.weekday() == 6 else d


def rules_for(y):
    out = [("JAN1", sun_shift(date(y, 1, 1))),
           ("JUL4", sun_shift(date(y, 7, 4))),
           ("XMAS", sun_shift(date(y, 12, 25))),
           ("GOODFRI", easter(y) - timedelta(2))]
    if y >= 1887:
        out.append(("LABOR", nth_mon(y, 9, 1)))
    if y <= 1941:
        d = date(y, 11, 30)
        while d.weekday() != 3:
            d -= timedelta(1)
        out.append(("THANKS", d))
    else:
        out.append(("THANKS", nth_wd(y, 11, 3, 4)))
    if y <= 1970:
        out.append(("WASH", sun_shift(date(y, 2, 22))))
        out.append(("MEMORIAL", sun_shift(date(y, 5, 30))))
    else:
        out.append(("WASH", nth_mon(y, 2, 3)))
        out.append(("MEMORIAL", last_mon(y, 5)))
    if 1896 <= y <= 1953:
        out.append(("LINCOLN", sun_shift(date(y, 2, 12))))
    if y <= 1968:
        out.append(("ELECT", nth_mon(y, 11, 1) + timedelta(1)))
    return out


# ---------- 자료 ----------
def load_dj():
    df = pd.read_csv(DJ, skiprows=5, header=None, names=["d", "v"])
    df["d"] = pd.to_datetime(df["d"], format="%m/%d/%Y")
    df = df.dropna(subset=["v"]).sort_values("d").drop_duplicates("d").reset_index(drop=True)
    ds = list(df["d"].dt.date)
    c = df["v"].values.astype(float)
    r = np.concatenate([[np.nan], np.diff(np.log(c)) * 1e4])
    sha = hashlib.sha256(DJ.read_bytes()).hexdigest()
    return ds, r, sha


def load_sp():
    t = pd.read_csv(SP, parse_dates=["Date"]).sort_values("Date").drop_duplicates("Date")
    ds = [x.date() for x in t["Date"]]
    c = t["Close"].values.astype(float)
    r = np.concatenate([[np.nan], np.diff(np.log(c)) * 1e4])
    sha = hashlib.sha256(SP.read_bytes()).hexdigest()
    return ds, r, sha


# ---------- 휴장 전일 ----------
def build(ds, r, w0, w1):
    """창 안 규칙 달력 → 폐장 확인 → 직전 거래일. r 인덱스 목록과 규칙 이름을 돌려준다."""
    lo, hi = pd.Timestamp(w0).date(), pd.Timestamp(w1).date()
    cal = {}
    for y in range(lo.year, hi.year + 1):
        for nm, dd in rules_for(y):
            cal.setdefault(nm, []).append(dd)
    stat = {}
    pairs = []
    for nm, lst in sorted(cal.items()):
        wk = cl = 0
        for hol in lst:
            if hol < lo or hol > hi:
                continue
            # 토요일 휴장은 금요일을 닫지 않는다(자료 확인: 1928~1952까지 금요일 전부 거래).
            # 일요일 휴장은 sun_shift가 월요일로 옮겼다. 따라서 평일 휴장만 센다.
            if hol.weekday() >= 5:
                continue
            closure = hol
            wk += 1
            i = bisect.bisect_left(ds, closure)
            if i < len(ds) and ds[i] == closure:
                continue  # 시장이 열렸다 → 규칙 탈락(폐장 아님)
            cl += 1
            if i == 0:
                continue
            j = i - 1  # 직전 거래일
            if (closure - ds[j]).days > GAP_MAX:
                continue
            if np.isnan(r[j]) or abs(r[j]) > RCLIP:
                continue
            pairs.append((j, nm))
        stat[nm] = dict(weekday=wk, closed=cl, rate=(cl / wk) if wk else None)
    pairs.sort()
    idx, rules = [], []
    for j, nm in pairs:
        if idx and idx[-1] == j:
            continue
        idx.append(j)
        rules.append(nm)
    return idx, np.array(rules), stat


def hac_se(v, L=HAC_L):
    n = len(v)
    x = v - v.mean()
    s = float(np.dot(x, x)) / n
    for l in range(1, L + 1):
        w = 1.0 - l / (L + 1.0)
        s += 2.0 * w * float(np.dot(x[l:], x[:-l])) / n
    return float(np.sqrt(max(s, 0.0) / n))


def rho1(v):
    x = v - v.mean()
    return float(np.dot(x[1:], x[:-1]) / np.dot(x, x))


def boot_p(v, base, seed, block=BLOCK, b=B, chunk=400):
    rng = np.random.default_rng(seed)
    n = len(v)
    nb = int(np.ceil(n / block))
    hit, left = 0, b
    span = np.arange(block)
    while left > 0:
        c = min(chunk, left)
        st = rng.integers(0, n, size=(c, nb))
        idx = (st[:, :, None] + span[None, None, :]) % n
        means = v[idx.reshape(c, -1)].mean(1)
        hit += int(np.sum(means - base <= 0))
        left -= c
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


def gate_drops(ds, r, w0, w1):
    _, _, stat = build(ds, r, w0, w1)
    return tuple(k for k, v in stat.items() if v["weekday"] and (v["rate"] or 0) < 0.90)


def window(ds, r, w0, w1):
    lo, hi = pd.Timestamp(w0).date(), pd.Timestamp(w1).date()
    eves, ev_rule, stat = build(ds, r, w0, w1)
    keep = np.array([lo <= ds[i] <= hi for i in eves])
    eves = [i for i, k in zip(eves, keep) if k]
    ev_rule = ev_rule[keep]
    ev_set = set(eves)
    valid = [i for i in range(1, len(ds))
             if lo <= ds[i] <= hi and not np.isnan(r[i]) and abs(r[i]) <= RCLIP
             and (i > 0 and lo <= ds[i - 1])]
    base = [i for i in valid if i not in ev_set]
    v = r[eves]
    b = float(np.mean(r[base]))
    f = float(v.mean() - b)
    sd = float(v.std(ddof=1))
    se = sd / np.sqrt(len(v))
    seh = hac_se(v)
    return dict(n=len(v), f=f, base=b, sd=sd, t=f / se, t_hac=f / seh,
                mde=MDEK * se, p_boot=boot_p(v, b, SEED), se_iid=se, se_hac=seh,
                se_ratio=seh / se, rho1=rho1(v), rules=stat, n_valid=len(valid),
                obs_sd=float(np.std(r[valid], ddof=1)),
                eves=eves, ev_rule=ev_rule, valid=valid)


def halves(ds, r, w, half):
    hs = pd.Timestamp(half).date()
    v = r[w["eves"]]
    d = np.array([ds[i] for i in w["eves"]])
    return dict(h1=float(v[d <= hs].mean()), h2=float(v[d > hs].mean()),
                n1=int((d <= hs).sum()), n2=int((d > hs).sum()))


def perm_p(r, eves, base, obs, seed, b=B_PERM):
    rng = np.random.default_rng(seed)
    pool = np.array(base)
    hit = 0
    for _ in range(b):
        pick = rng.choice(pool, size=len(eves), replace=False)
        if float(np.mean(r[pick]) - np.mean(r[base])) >= obs:
            hit += 1
    return float((1 + hit) / (b + 1))


def bh(df, w0, w1):
    m = (df["d"] >= w0) & (df["d"] <= w1)
    c = df.loc[m, "v"].values.astype(float)
    yrs = (df.loc[m, "d"].iloc[-1] - df.loc[m, "d"].iloc[0]).days / 365.25
    mult = float(c[-1] / c[0])
    return dict(bh_mult=mult, bh_cagr=float(mult ** (1 / yrs) - 1), n_years=float(yrs),
                bh_start=str(df.loc[m, "d"].iloc[0].date()),
                bh_end=str(df.loc[m, "d"].iloc[-1].date()))


def judge(o):
    w2 = o["windows"]["MOD2"]
    if w2["f"] < 10.0:
        return dict(verdict="판별 불가", why=f"유효성 관문 MOD2 f {w2['f']:.3f} < 10")
    w = o["windows"]["NEW"]
    if w["f"] >= DSTAR and w["p_holm"] < 0.05 and w["h1"] > 0 and w["h2"] > 0:
        return dict(verdict="있음", why="f ≥ δ*, p_holm < .05, 반쪽 둘 다 양수")
    if w["f"] <= 5.0 and w["p_main"] >= 0.05 and w["mde"] <= DSTAR:
        return dict(verdict="없음", why="f ≤ 5bp, p ≥ .05, MDE ≤ δ*")
    return dict(verdict="판별 불가", why="문턱 밖")


def df_raw():
    df = pd.read_csv(DJ, skiprows=5, header=None, names=["d", "v"])
    df["d"] = pd.to_datetime(df["d"], format="%m/%d/%Y")
    return df.dropna(subset=["v"]).sort_values("d").drop_duplicates("d").reset_index(drop=True)


def main():
    ds, r, sha = load_dj()
    df = df_raw()
    out = {"data": {"dja_sha256": sha, "n_obs": len(ds), "start": str(ds[0]), "end": str(ds[-1])},
           "windows": {}}
    drops = {w0: list(gate_drops(ds, r, w0, w1)) for w0, w1 in (NEW, MOD1, MOD2)}
    out["rule_gate_drops"] = drops
    for tag, (w0, w1) in (("NEW", NEW), ("MOD1", MOD1), ("MOD2", MOD2)):
        # (a) 문턱 미달 규칙은 결과 계산 전에 제외한다
        w = window(ds, r, w0, w1) if not drops[w0] else window_drop(ds, r, w0, w1, drops[w0])
        rec = {k: v for k, v in w.items() if k not in ("eves", "valid", "ev_rule")}
        mid = HALF if tag == "NEW" else str(pd.Timestamp(w0) + (pd.Timestamp(w1) - pd.Timestamp(w0)) / 2)[:10]
        rec.update(halves(ds, r, w, mid))
        pp = perm_p(r, w["eves"], [i for i in w["valid"] if i not in set(w["eves"])], w["f"], SEED2)
        rec.update(p_perm=pp, p_main=max(w["p_boot"], pp), start=w0, end=w1,
                   rules_dropped=drops[w0])
        ev = np.array(w["eves"])
        rec["by_rule"] = {k: dict(n=int(np.sum(w["ev_rule"] == k)),
                                  f=float(np.mean(r[ev[w["ev_rule"] == k]]) - w["base"]))
                          for k in sorted(set(w["ev_rule"]))}
        rec.update(bh(df, w0, w1))
        out["windows"][tag] = rec
    adj = holm(np.array([out["windows"]["NEW"]["p_main"], out["windows"]["MOD1"]["p_main"]]))
    out["windows"]["NEW"]["p_holm"] = float(adj[0])
    out["windows"]["MOD1"]["p_holm"] = float(adj[1])
    out["judge"] = judge(out)
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str))
    print(json.dumps(out, ensure_ascii=False, indent=1, default=str))


def window_drop(ds, r, w0, w1, drop):
    """drop 규칙을 뺀 창 계산(사전 고정 탈락 규칙용)."""
    lo, hi = pd.Timestamp(w0).date(), pd.Timestamp(w1).date()
    saved = rules_for
    globals()["rules_for"] = lambda y: [x for x in saved(y) if x[0] not in drop]
    try:
        return window(ds, r, w0, w1)
    finally:
        globals()["rules_for"] = saved


# ---------- 자기검정 ----------
def selftest():
    ds, r, sha = load_dj()
    res = {}
    drops = {w0: list(gate_drops(ds, r, w0, w1)) for w0, w1 in (NEW, MOD1, MOD2)}
    res["rule_gate_drops"] = drops
    w = window(ds, r, *NEW) if not drops[NEW[0]] else window_drop(ds, r, *NEW, drops[NEW[0]])
    d = np.array([ds[i] for i in w["eves"]])
    res["a_rule_rates"] = w["rules"]
    yrs = pd.Series([x.year for x in d]).value_counts().sort_index()
    res["b_per_year"] = {int(k): int(v) for k, v in yrs.items()}
    res["b_dup"] = int(len(d) - len(set(d)))
    res["b_in_1914_closure"] = int(sum(1 for x in d if date(1914, 7, 31) <= x <= date(1914, 12, 11)))
    res["b_min_per_year"] = int(yrs.min())
    res["b_max_per_year"] = int(yrs.max())
    h = halves(ds, r, w, HALF)
    tot = (h["n1"] * h["h1"] + h["n2"] * h["h2"]) / (h["n1"] + h["n2"])
    res["c_halves"] = dict(h, n=len(d), recomposed_mean=float(tot),
                           identity_diff=float(abs(tot - (w["f"] + w["base"]))))
    ev = w["eves"]
    base = [i for i in w["valid"] if i not in set(ev)]
    r2 = r.copy()
    r2[ev] = r2[ev] + 15.0
    b2 = float(np.mean(r2[base]))
    res["d_inject"] = dict(f=float(np.mean(r2[ev]) - b2), p=boot_p(r2[ev], b2, SEED3), n=len(ev))
    res["e_placebo_rate"] = perm_p(r, ev, base, w["f"], SEED2)
    b0 = float(np.mean(r[base]))
    res["f_seed_swap"] = dict(p_seed1=boot_p(r[ev], b0, SEED), p_seed4=boot_p(r[ev], b0, SEED4))
    w2 = window(ds, r, *NEW) if not drops[NEW[0]] else window_drop(ds, r, *NEW, drops[NEW[0]])
    res["g_rerun_diff"] = float(abs(w2["f"] - w["f"]))
    res["eves"] = [str(x) for x in d]
    (D / "selftest.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str))
    print(json.dumps({k: v for k, v in res.items() if k != "eves"}, ensure_ascii=False, indent=1, default=str))


# ---------- 민감도 (§5) ----------
def sens():
    ds, r, sha = load_dj()
    out = {}
    drops = {w0: list(gate_drops(ds, r, w0, w1)) for w0, w1 in (NEW, MOD1, MOD2)}
    for tag, w0, w1 in (("sub_1885_1896", "1885-05-02", "1896-10-06"),
                        ("sub_1896_1927", "1896-10-07", "1927-12-31")):
        w = window(ds, r, w0, w1)
        out[tag] = {k: v for k, v in w.items() if k not in ("eves", "valid", "ev_rule", "rules")}
    w = window(ds, r, *NEW) if not drops[NEW[0]] else window_drop(ds, r, *NEW, drops[NEW[0]])
    ev = np.array(w["eves"])
    base = [i for i in w["valid"] if i not in set(w["eves"])]
    # |r| 필터 끈 판본: 이미 필터 밖 관측은 휴장 전일에서도 빠져 있으므로
    # 같은 마스크에 필터 미적용 기준선을 다시 만든다
    lo, hi = pd.Timestamp(NEW[0]).date(), pd.Timestamp(NEW[1]).date()
    valid_all = [i for i in range(1, len(ds)) if lo <= ds[i] <= hi and not np.isnan(r[i])]
    base_all = [i for i in valid_all if i not in set(w["eves"])]
    out["no_clip"] = dict(n=len(ev), f=float(np.mean(r[ev]) - np.mean(r[base_all])))
    # e143 정의(gap >= 4)
    days = np.array([x.toordinal() for x in ds])
    gap = np.concatenate([[99], np.diff(days)])
    idx = np.where(gap >= 4)[0]
    idx = idx[idx > 0] - 1
    for tag, w0, w1 in (("gap4_1928_2019", "1928-01-01", "2019-12-24"),
                        ("gap4_1885_1927", "1885-05-02", "1927-12-31")):
        lo2, hi2 = pd.Timestamp(w0).date(), pd.Timestamp(w1).date()
        v = [i for i in range(1, len(ds)) if lo2 <= ds[i] <= hi2 and not np.isnan(r[i]) and abs(r[i]) <= RCLIP]
        evv = [i for i in idx if i in set(v)]
        bs = [i for i in v if i not in set(evv)]
        out[tag] = dict(n=len(evv), f=float(np.mean(r[evv]) - np.mean(r[bs])) if evv else None,
                        mde=(MDEK * float(np.std(r[evv], ddof=1)) / np.sqrt(len(evv))) if evv else None)
    # S&P 같은 규칙 파이프라인
    spd, spr, spsha = load_sp()
    for tag, w0, w1 in (("sp_rule_1928_2019", "1928-01-03", "2019-12-24"),
                        ("sp_rule_1953_2019", "1953-01-01", "2019-12-24")):
        ww = window(spd, spr, w0, w1)
        out[tag] = {k: v for k, v in ww.items() if k not in ("eves", "valid", "ev_rule", "rules")}
    out["sp_sha256"] = spsha
    # 1917~1918 제외
    keep = np.array([not (date(1917, 1, 1) <= x <= date(1918, 12, 31))
                     for x in [ds[i] for i in w["eves"]]])
    out["ex_1917_1918"] = dict(n=int(keep.sum()),
                               f=float(np.mean(r[ev[keep]]) - np.mean(r[base])))
    out["cost5"] = dict(f=float(w["f"] - 5.0))
    (D / "sensitivity.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str))
    print(json.dumps(out, ensure_ascii=False, indent=1, default=str))


def selftest2():
    """(b) 대체: 정의에서 유도한 연도별 기대 수와 항등 대조(독립 구현)."""
    ds, r, sha = load_dj()
    idx = pd.DatetimeIndex([pd.Timestamp(x) for x in ds])
    lo, hi = pd.Timestamp(NEW[0]).date(), pd.Timestamp(NEW[1]).date()
    exp = {}
    for y in range(lo.year, hi.year + 1):
        for nm, hol in rules_for(y):
            if hol < lo or hol > hi or hol.weekday() >= 5:
                continue
            if pd.Timestamp(hol) in idx:
                continue  # 시장이 열렸다
            j = idx.searchsorted(pd.Timestamp(hol)) - 1
            eve = ds[j]
            if (hol - eve).days > GAP_MAX:
                continue
            if np.isnan(r[j]) or abs(r[j]) > RCLIP:
                continue
            exp[eve.year] = exp.get(eve.year, 0) + 1
    w = window(ds, r, *NEW)
    obs = pd.Series([ds[i].year for i in w["eves"]]).value_counts().to_dict()
    diff = {int(y): (int(exp[y]), int(obs.get(y, 0))) for y in exp if int(exp[y]) != int(obs.get(y, 0))}
    out = dict(expected_per_year={int(k): int(v) for k, v in exp.items()},
               total_expected=int(sum(exp.values())), total_observed=len(w["eves"]),
               mismatches=diff, f=w["f"], n=w["n"])
    (D / "selftest_b2.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str))
    print(json.dumps({k: v for k, v in out.items() if k != "expected_per_year"},
                     ensure_ascii=False, indent=1, default=str))


if __name__ == "__main__":
    import sys
    cmd = sys.argv[1] if len(sys.argv) > 1 else "main"
    if cmd == "selftest":
        selftest()
    elif cmd == "sens":
        sens()
    elif cmd == "selftest2":
        selftest2()
    else:
        main()
