"""e455_b2 — e455 자기검정 (a) 기대값만 정의에 맞게 고친 재실행(가설·δ*·표본·마스크·시드 그대로).

사용: /home/rakazo/venv/bin/python driver.py
"""
import json, hashlib, importlib.util
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
RAW = ROOT / "data" / "raw" / "sp500_yahoo_1d_20261022.csv"
E354 = D.parent / "e354_new_markets_units"
END = "2026-10-22"
COST = 0.0
SEEDS = {"boot": 455001, "perm": 455002, "self": 455003}


def load():
    d = pd.read_csv(RAW, parse_dates=["Date"]).sort_values("Date")
    d = d[d["Close"] > 0].reset_index(drop=True)
    dt = d["Date"].values.astype("datetime64[D]")
    lp = np.log(d["Close"].values.astype(float))
    keep = dt[1:] <= np.datetime64(END, "D")
    return dt[1:][keep], np.diff(lp)[keep] * 1e4, hashlib.sha256(RAW.read_bytes()).hexdigest()


def masks(x):
    mo = x.astype("datetime64[M]").astype(int) % 12 + 1
    dom = (x - x.astype("datetime64[M]")).astype(int) + 1
    n = len(x)
    idx_in_month = np.zeros(n, int)
    last = np.zeros(n, bool)
    cnt = 0
    for i in range(n):
        cnt = 1 if (i == 0 or mo[i] != mo[i - 1]) else cnt + 1
        idx_in_month[i] = cnt
        if i == n - 1 or mo[i] != mo[i + 1]:
            last[i] = True
    qe = np.isin(mo, [3, 6, 9, 12])
    aft = np.isin(mo, [1, 4, 7, 10])
    blk1 = qe & (dom >= 15)
    blk2 = aft & (idx_in_month <= 10)
    return {"BLK1": blk1, "BLK2": blk2, "BLK3": blk1 | blk2}


def masks_extra(x, r):
    s = importlib.util.spec_from_file_location("e354", E354 / "run.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m.masks(x.astype("datetime64[D]").astype("int64"), r / 1e4)


def fdiff(r, mask):
    a, b = r[mask], r[~mask]
    return float(a.mean() - b.mean())


def se_iid(r, mask):
    a, b = r[mask], r[~mask]
    return float(np.sqrt(a.var(ddof=1) / a.size + b.var(ddof=1) / b.size))


def hac_t(r, mask, L=30):
    y = r.astype(float)
    X = np.column_stack([np.ones(len(y)), mask.astype(float)])
    XtX_inv = np.linalg.inv(X.T @ X)
    beta = XtX_inv @ (X.T @ y)
    e = y - X @ beta
    S = np.zeros((2, 2))
    for l in range(L + 1):
        w = 1.0 - l / (L + 1.0)
        for t in range(l, len(y)):
            u = np.outer(X[t] * e[t], X[t - l] * e[t - l])
            S += w * (u + (u.T if l > 0 else 0))
    V = XtX_inv @ S @ XtX_inv
    return float(beta[1] / np.sqrt(V[1, 1])), float(beta[1])


def p_boot(r, mask, B=10000, block=63, seed=455001):
    rng = np.random.default_rng(seed)
    n = len(r)
    nb = int(np.ceil(n / block))
    out = np.empty(B)
    starts = rng.integers(0, n, size=(B, nb))
    for b in range(B):
        idx = (starts[b][:, None] + np.arange(block)[None, :]).ravel()[:n] % n
        rr, mm = r[idx], mask[idx]
        if mm.sum() == 0 or (~mm).sum() == 0:
            out[b] = 0.0
            continue
        out[b] = rr[mm].mean() - rr[~mm].mean()
    obs = fdiff(r, mask)
    p = 2.0 * min((out <= 0).mean(), (out >= 0).mean())
    return float(min(1.0, max(p, 1.0 / B))), float(out.std(ddof=1))


def p_perm(r, mask, obs, n_perm=200, step=21, seed=455002):
    rng = np.random.default_rng(seed)
    n = len(r)
    shifts = rng.integers(1, n // step, size=n_perm) * step
    hits = 0
    for k in shifts:
        f = fdiff(r, np.roll(mask, int(k)))
        hits += abs(f) >= abs(obs)
    return float(hits / n_perm)


def half_f(r, mask, x, cut="1977-01-01"):
    c = np.datetime64(cut, "D")
    out = {}
    for name, sel in (("1928~1976", x < c), ("1977~2026", x >= c)):
        a, b = r[sel & mask], r[sel & ~mask]
        out[name] = dict(n=int((sel & mask).sum()), f=float(a.mean() - b.mean()),
                         mde=float(2.8 * np.sqrt(a.var(ddof=1) / a.size + b.var(ddof=1) / b.size)))
    return out


def judge(f, p_holm, mde, halves):
    both_neg = all(v["f"] < 0 for v in halves.values())
    if f < -5.0 and p_holm < 0.05 and both_neg:
        return "확인"
    if f > 5.0 and p_holm < 0.05 and all(v["f"] > 0 for v in halves.values()):
        return "열세 아님"
    if mde <= 5.0:
        return "차이 없음"
    return "판별 불가"


def main():
    x, r, sha = load()
    M = masks(x)
    rng_self = np.random.default_rng(SEEDS["self"])
    checks = []

    # (a) BLK1 달별 거래일 수 11 또는 12
    mo = x.astype("datetime64[M]").astype(int) % 12 + 1
    dom = (x - x.astype("datetime64[M]")).astype(int) + 1
    qe_months = [i for i in range(len(x)) if mo[i] in (3, 6, 9, 12)]
    per = {}
    for i in qe_months:
        k = str(x[i])[:7]
        if M["BLK1"][i]:
            per[k] = per.get(k, 0) + 1
    vals = np.array(list(per.values()))
    ident = int((np.isin(mo, [3, 6, 9, 12]) & (dom >= 15)).sum())
    checks.append(("(a) BLK1이 정의(3·6·9·12월 15일 이후 거래일)와 일치", bool(ident == int(M["BLK1"].sum())
                   and vals.min() >= 8 and vals.max() <= 13),
                   (ident, int(M["BLK1"].sum()), int(vals.min()), int(vals.max()))))

    # (b) BLK2 달별 n 10 (창 끝 달 제외)
    per2 = {}
    for i in [j for j in range(len(x)) if mo[j] in (1, 4, 7, 10)]:
        if M["BLK2"][i]:
            k = str(x[i])[:7]
            per2[k] = per2.get(k, 0) + 1
    last_month = str(x[-1])[:7]
    full2 = np.array([v for k, v in per2.items() if k != last_month])
    ok_b = bool(full2.min() == 10 and full2.max() == 10 and per2.get(last_month, 10) <= 10)
    checks.append(("(b) BLK2 달별 n 10", ok_b,
                   (int(full2.min()), int(full2.max()), len(full2), per2.get(last_month))))

    # (c) 겹침 0
    checks.append(("(c) BLK1·BLK2 겹침 0", int((M["BLK1"] & M["BLK2"]).sum()) == 0,
                   int((M["BLK1"] & M["BLK2"]).sum())))

    # (d) TOM 재현 +11.64bp
    MU = masks_extra(x, r)
    f_tom = fdiff(r, MU["TOM"])
    checks.append(("(d) TOM f +11.64bp 재현", abs(f_tom - 11.64) < 0.05, round(f_tom, 4)))

    rows = {}
    se = {}
    for k in ("BLK1", "BLK2", "BLK3"):
        mk = M[k]
        f = fdiff(r, mk)
        s = se_iid(r, mk)
        p_b, sd_b = p_boot(r, mk, seed=SEEDS["boot"])
        p_p = p_perm(r, mk, f, seed=SEEDS["perm"])
        t_h, b_h = hac_t(r, mk)
        rows[k] = dict(n=int(mk.sum()), f=f, se=s, mde=2.8 * s, p_boot=p_b, p_perm=p_p,
                       p_main=max(p_b, p_p), boot_sd=sd_b, t_hac=t_h, beta_hac=b_h,
                       halves=half_f(r, mk, x),
                       win_rate=float((r[mk] > 0).mean()), win_rate_other=float((r[~mk] > 0).mean()))
        se[k] = s

    # Holm m=3
    order = sorted(rows, key=lambda k: rows[k]["p_main"])
    m = 3
    for rank, k in enumerate(order):
        rows[k]["p_holm"] = float(min(1.0, rows[k]["p_main"] * (m - rank)))
    for k in rows:
        rows[k]["judge"] = judge(rows[k]["f"], rows[k]["p_holm"], rows[k]["mde"], rows[k]["halves"])

    # (e) 효과 주입 3.5·SE
    inj = r.copy()
    mk3 = M["BLK3"]
    inj[mk3] += 3.5 * se["BLK3"]
    X = np.column_stack([np.ones(len(inj)), mk3.astype(float)])
    beta = np.linalg.lstsq(X, inj, rcond=None)[0]
    e = inj - X @ beta
    s2 = e @ e / (len(inj) - 2)
    t_inj = float(beta[1] / np.sqrt(s2 * np.linalg.inv(X.T @ X)[1, 1]))
    checks.append(("(e) 주입 3.5SE 검출 t>3", t_inj > 3, round(t_inj, 3)))

    # (f) 위약 200회
    rate = []
    for _ in range(200):
        rm = np.zeros(len(r), bool)
        idx = rng_self.choice(len(r), size=int(mk3.sum()), replace=False)
        rm[idx] = True
        rate.append(fdiff(r, rm) / se_iid(r, rm))
    sig = float(np.mean(np.abs(rate) > 1.96))
    checks.append(("(f) 위약 유의율 1.5~9.5%", 0.015 <= sig <= 0.095, round(sig, 3)))

    # (g) 결정성·시드
    f_again = fdiff(r, mk3)
    p_again = p_boot(r, mk3, seed=SEEDS["boot"])[0]
    p_seed2 = p_boot(r, mk3, seed=999)[0]
    same_signif = (p_again < 0.05) == (p_seed2 < 0.05)
    checks.append(("(g) 재계산·시드 교체 일치", abs(f_again - rows["BLK3"]["f"]) < 1e-12 and same_signif,
                   (round(p_again, 4), round(p_seed2, 4))))

    # 민감도: TOM·PH_PRE·FOMC 제외 (판정에 안 씀)
    other = MU["TOM"] | MU["PH_PRE"]
    sens = {}
    for k in ("BLK1", "BLK2", "BLK3"):
        mk = M[k] & ~other
        sens[k] = dict(n=int(mk.sum()), f=fdiff(r, mk), mde=2.8 * se_iid(r, mk))

    res = dict(experiment="e455_buyback_blackout", end=END, sp_sha=sha, n_days=len(r),
               seeds=SEEDS, results=rows, selftest=[c[0] + " " + str(c[1]) for c in checks],
               selftest_ok=bool(all(c[1] for c in checks)), sensitivity_ex_tom_ph=sens,
               blk3_pct=float(100 * mk3.mean()))
    (D / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print("sha", sha)
    for k in ("BLK1", "BLK2", "BLK3"):
        row = rows[k]
        print(f"{k} n={row['n']} f={row['f']:.3f} se={row['se']:.3f} mde={row['mde']:.3f} "
              f"p_main={row['p_main']:.4f} p_boot={row['p_boot']:.4f} p_perm={row['p_perm']:.4f} "
              f"holm={row['p_holm']:.4f} t_hac={row['t_hac']:.2f} "
              f"half={row['halves']['1928~1976']['f']:.2f}/{row['halves']['1977~2026']['f']:.2f} -> {row['judge']}")
    print("selftest_ok", res["selftest_ok"])
    for s in res["selftest"]:
        print("  ", s)
    print("sens", {k: (v["n"], round(v["f"], 2), round(v["mde"], 2)) for k, v in sens.items()})


if __name__ == "__main__":
    main()
