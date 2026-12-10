"""e494 — A9 마스크일 프리미엄의 규모 축: 러셀2000(소형)이 S&P500(대형)보다 큰가.

주 통계량 f = mean(d | 마스크일) - mean(d | 비마스크일), bp/일.
d = 러셀2000 로그 일수익 - S&P500 로그 일수익(같은 날, 둘 다 가격지수라 RF는 차분에서 소거).
마스크 = A9 6마스크 유니온(T7·TOM·SANTA·WOM1xDOWF·WOM1xDOWW·WOM5xDOWW).
사용: python driver.py [power|main|sens|selftest]
power 모드는 SD·SE·MDE와 일수만 출력한다(주 통계량 점값 없음).
"""
import sys, json, importlib.util, hashlib, csv
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E458 = D.parent / "e458_phpre_book_marginal"
ROOT = D.resolve().parents[3]
RUT_PATH = ROOT / "data" / "raw" / "russell2000_yahoo_1d.csv"

START = "1987-09-11"
END = "2026-10-22"
SPLIT = "2007-01-01"
DELTA = None               # power 뒤 잠근다
SEED_B, SEED_P, SEED_S, SEED_T = 494001, 494002, 494003, 494004
B = 2000
BLOCK = 21
K_MDE = 2.8
NAMES6 = ["T7", "TOM", "SANTA", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW"]


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e458d", E458 / "driver.py")
union = E.union


def load_rut(path=RUT_PATH):
    dt, cl = [], []
    with open(path) as f:
        for row in csv.DictReader(f):
            dt.append(row["date"])
            cl.append(float(row["close"]))
    dt = np.array(dt, dtype="datetime64[D]")
    cl = np.array(cl, float)
    order = np.argsort(dt)
    dt, cl = dt[order], cl[order]
    assert np.all(np.diff(dt.astype(np.int64)) > 0), "RUT 날짜 중복/역순"
    r = np.diff(np.log(cl)) * 1e4
    sha = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    return dt[1:], r, sha


def raw():
    dates, r, m, rfb, sha_sp, miss = E.build()
    U = union(m, NAMES6)
    return dates, r, m, rfb, sha_sp, miss, U


def build(start=START, end=END):
    dates, r_sp, m, rfb, sha_sp, miss, Uall = raw()
    dt_r, r_rut, sha_rut = load_rut()
    lo0 = int(np.datetime64(start, "D").astype("int64"))
    hi0 = int(np.datetime64(end, "D").astype("int64"))
    dv0 = dates.astype("int64")
    n_sp_win = int(np.sum((dv0 >= lo0) & (dv0 <= hi0)))
    pos = {int(v): i for i, v in enumerate(dt_r.astype("int64"))}
    dv = dates.astype("int64")
    keep = np.array([int(v) in pos for v in dv])
    idx = np.array([pos[int(v)] for v in dv[keep]])
    dates, r_sp, U = dates[keep], r_sp[keep], Uall[keep]
    r_rut = r_rut[idx]
    lo = int(np.datetime64(start, "D").astype("int64"))
    hi = int(np.datetime64(end, "D").astype("int64"))
    sel = (dates >= lo) & (dates <= hi)
    dates, r_sp, r_rut, U = dates[sel], r_sp[sel], r_rut[sel], U[sel]
    d = r_rut - r_sp
    mall = {k: v[keep][sel] for k, v in m.items()}
    return dict(dt=dates, d=d, sp=r_sp, rut=r_rut, U=U, m=mall,
                sha=sha_sp + "+" + sha_rut, n_sp_win=n_sp_win,
                miss=int(np.sum(miss)) if np.ndim(miss) else int(miss))


def f_stat(d, U):
    return float(np.mean(d[U]) - np.mean(d[~U]))


def se_boot(d, U, B=B, block=BLOCK, seed=SEED_B):
    n = len(d)
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    out = np.empty(B)
    for i in range(B):
        starts = rng.integers(0, n, nb)
        ix = (starts[:, None] + np.arange(block)[None, :]).ravel() % n
        ix = ix[:n]
        dd, uu = d[ix], U[ix]
        out[i] = dd[uu].mean() - dd[~uu].mean()
    return float(np.std(out, ddof=1))


def p_boot(d, U, f_obs, B=B, block=BLOCK, seed=SEED_B):
    n = len(d)
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    ge = le = 0
    for i in range(B):
        starts = rng.integers(0, n, nb)
        ix = (starts[:, None] + np.arange(block)[None, :]).ravel() % n
        ix = ix[:n]
        dd, uu = d[ix], U[ix]
        f = dd[uu].mean() - dd[~uu].mean()
        if f >= 0:
            ge += 1
        if f <= 0:
            le += 1
    return float(min(1.0, 2 * min(ge, le) / B))


def p_null(d, U, f_obs, B=B, seed=SEED_P):
    n = len(d)
    rng = np.random.default_rng(seed)
    ge = 0
    for i in range(B):
        k = int(rng.integers(1, n))
        uu = np.roll(U, k)
        f = d[uu].mean() - d[~uu].mean()
        if abs(f) >= abs(f_obs):
            ge += 1
    return float((ge + 0) / B)


def power():
    X = build()
    d, U = X["d"], X["U"]
    ok = np.isfinite(d)
    d, U = d[ok], U[ok]
    se_i = np.sqrt(d[U].var(ddof=1) / U.sum() + d[~U].var(ddof=1) / (~U).sum())
    se_b = se_boot(d, U, B=400)
    mde = K_MDE * se_b
    print(json.dumps(dict(n=len(d), n_mask=int(U.sum()),
                          pct_mask=round(100 * U.mean(), 3),
                          sd_d=round(float(d.std(ddof=1)), 4),
                          sd_mask=round(float(d[U].std(ddof=1)), 4),
                          sd_non=round(float(d[~U].std(ddof=1)), 4),
                          se_iid=round(float(se_i), 4), se_boot=round(se_b, 4),
                          mde=round(float(mde), 4), k=K_MDE), indent=1))


def main(selftest=False):
    X = build()
    dt, d, U = X["dt"], X["d"], X["U"]
    ok = np.isfinite(d)
    dt, d, U = dt[ok], d[ok], U[ok]
    f = f_stat(d, U)
    n_mask, n_non = int(U.sum()), int((~U).sum())
    se = se_boot(d, U)
    pb = p_boot(d, U, f)
    pn = p_null(d, U, f)
    pm = max(pb, pn)
    split = int(np.datetime64(SPLIT, "D").astype("int64"))
    h1, h2 = dt < split, dt >= split
    f1 = f_stat(d[h1], U[h1])
    f2 = f_stat(d[h2], U[h2])
    # 같은 날 두 지수 각각의 마스크 프리미엄(서술)
    sp_m = float(X["sp"][ok][U].mean() - X["sp"][ok][~U].mean())
    rut_m = float(X["rut"][ok][U].mean() - X["rut"][ok][~U].mean())
    out = dict(exp="e494", f=round(f, 4), n=n_mask + n_non, n_mask=n_mask,
               n_non=n_non, pct_mask=round(100 * n_mask / (n_mask + n_non), 3),
               se=round(se, 4), mde=round(K_MDE * se, 4),
               p_boot=pb, p_null=pn, p_main=pm,
               ci=[round(f - 1.96 * se, 4), round(f + 1.96 * se, 4)],
               halves=dict(f1=round(f1, 4), f2=round(f2, 4),
                           n1=int(h1.sum()), n2=int(h2.sum()),
                           m1=int(U[h1].sum()), m2=int(U[h2].sum())),
               ded=dict(sp=round(sp_m, 4), rut=round(rut_m, 4)),
               window=[str(np.datetime64(int(dt[0]), "D")),
                       str(np.datetime64(int(dt[-1]), "D"))], sha=X["sha"])
    print(json.dumps(out, indent=1))
    (D / ("selftest_out.txt" if selftest else "main_out.json")).write_text(
        json.dumps(out, indent=1))




def sens():
    X = build()
    dt, d, U = X["dt"], X["d"], X["U"]
    ok = np.isfinite(d)
    dt, d, U = dt[ok], d[ok], U[ok]
    out = {}
    out["base"] = dict(f=round(f_stat(d, U), 4),
                       p_boot=p_boot(d, U, f_stat(d, U)),
                       p_null=p_null(d, U, f_stat(d, U)))
    out["block63"] = dict(f=round(f_stat(d, U), 4),
                          p_boot=p_boot(d, U, f_stat(d, U), block=63))
    # |d| > 500bp 절단
    keep = np.abs(d) <= 500
    out["trim500"] = dict(f=round(f_stat(d[keep], U[keep]), 4),
                          n=int(keep.sum()))
    # 하위 기간
    for lab, start in [("y1990", "1990-01-01"), ("y2000", "2000-01-01"),
                       ("y2010", "2010-01-01")]:
        lo = int(np.datetime64(start, "D").astype("int64"))
        k = dt >= lo
        out[lab] = dict(f=round(f_stat(d[k], U[k]), 4), n=int(k.sum()),
                        n_mask=int(U[k].sum()))
    # 사건 제외
    for lab, a, b in [("x1987", "1987-10-01", "1987-11-30"),
                      ("x2000", "2000-03-01", "2000-04-30"),
                      ("x2008", "2008-09-01", "2009-06-30")]:
        lo = int(np.datetime64(a, "D").astype("int64"))
        hi = int(np.datetime64(b, "D").astype("int64"))
        k = ~((dt >= lo) & (dt <= hi))
        out[lab] = dict(f=round(f_stat(d[k], U[k]), 4), n=int(k.sum()))
    # 마스크별(Holm m=6, 서술)
    per = {}
    for nm in NAMES6:
        m6 = X["m"][nm][ok]
        per[nm] = dict(f=round(f_stat(d, m6), 4), n=int(m6.sum()))
    out["per_mask"] = per
    # Holm m=6 (정규 근사 양측 p, 마스크별 iid SE)
    from math import erf, sqrt
    raw = {}
    for nm, v in per.items():
        m6 = X["m"][nm][ok]
        se6 = np.sqrt(d[m6].var(ddof=1) / m6.sum()
                      + d[~m6].var(ddof=1) / (~m6).sum())
        per[nm]["se"] = round(float(se6), 4)
        z = abs(v["f"]) / se6
        raw[nm] = 2 * (1 - 0.5 * (1 + erf(z / sqrt(2))))
    order = sorted(raw, key=lambda k: raw[k])
    m = len(order)
    adj = {}
    running = 0.0
    for i, nm in enumerate(order):
        val = min(1.0, raw[nm] * (m - i))
        running = max(running, val)
        adj[nm] = round(running, 4)
    out["per_mask_holm"] = adj
    # 같은 날 두 지수 각각의 마스크 프리미엄
    out["legs"] = dict(
        sp=round(float(X["sp"][ok][U].mean() - X["sp"][ok][~U].mean()), 4),
        rut=round(float(X["rut"][ok][U].mean() - X["rut"][ok][~U].mean()), 4))
    print(json.dumps(out, indent=1))
    (D / "sens_out.json").write_text(json.dumps(out, indent=1))


def dump(path="/tmp/e494_dump.csv"):
    X = build()
    dt, d, U = X["dt"], X["d"], X["U"]
    ok = np.isfinite(d)
    with open(path, "w") as f:
        f.write("date,d_bp,mask\n")
        for i in np.where(ok)[0]:
            f.write(f"{np.datetime64(int(dt[i]), 'D')},{d[i]:.10f},{int(U[i])}\n")
    print(path, int(ok.sum()), int(U[ok].sum()))


def selftest():
    X = build()
    dt, d, U = X["dt"], X["d"], X["U"]
    ok = np.isfinite(d)
    dt, d, U = dt[ok], d[ok], U[ok]
    res = {}
    # (a) 유니온 회계 항등
    dates, r, m, rfb, sha_sp, miss, Uall = raw()
    man = np.zeros(len(Uall), bool)
    for nm in NAMES6:
        man = man | m[nm]
    res["a_union"] = bool(np.array_equal(man, Uall))
    # (b) 독립 재계산: 수동 루프로 정렬부터 다시
    rut_d, rut_r, _ = load_rut()
    pos = {}
    for i, v in enumerate(rut_d.astype("int64")):
        pos[int(v)] = rut_r[i]
    dd = []
    mm = []
    for i, v in enumerate(dt.astype("int64")):
        if int(v) in pos:
            dd.append(pos[int(v)] - X["sp"][ok][i])
            mm.append(U[i])
    dd = np.array(dd)
    mm = np.array(mm, bool)
    f_loop = sum(dd[mm]) / mm.sum() - sum(dd[~mm]) / (~mm).sum()
    res["b_indep"] = dict(f_loop=float(f_loop), diff=float(abs(f_loop - f_stat(d, U))))
    # (c) 주입
    d2 = d.copy()
    d2[U] += 20.0
    res["c_inject"] = float(round(f_stat(d2, U) - f_stat(d, U), 6))
    # (d) 부호 반전
    res["d_sign"] = float(round(f_stat(-d, U) + f_stat(d, U), 12))
    # (e) 분할 합
    res["e_part"] = dict(total=len(d), mask=int(U.sum()), non=int((~U).sum()))
    # (f) 위약 오검출
    rng = np.random.default_rng(SEED_T)
    fp = 0
    for i in range(40):
        k = int(rng.integers(1, len(d)))
        uu = np.roll(U, k)
        f0 = f_stat(d, uu)
        if p_boot(d, uu, f0, B=400) < 0.05:
            fp += 1
    res["f_falsepos"] = f"{fp}/40"
    # (g) 부트스트랩 중앙값
    nb = int(np.ceil(len(d) / BLOCK))
    rngb = np.random.default_rng(SEED_B)
    med = []
    for i in range(B):
        starts = rngb.integers(0, len(d), nb)
        ix = (starts[:, None] + np.arange(BLOCK)[None, :]).ravel() % len(d)
        dd2, uu2 = d[ix[: len(d)]], U[ix[: len(d)]]
        med.append(dd2[uu2].mean() - dd2[~uu2].mean())
    res["g_bootmed"] = dict(median=float(np.median(med)),
                            diff=float(abs(np.median(med) - f_stat(d, U))))
    # (h) 날짜·결측
    res["h_dates"] = dict(monotone=bool(np.all(np.diff(dt.astype(np.int64)) > 0)),
                          first=str(np.datetime64(int(dt[0]), "D")),
                          last=str(np.datetime64(int(dt[-1]), "D")),
                          bad_d=int(np.sum(~np.isfinite(d))))
    # (i) 정렬
    rut_d2, _, _ = load_rut()
    common = sum(1 for v in dt.astype("int64") if int(v) in pos)
    res["i_align"] = dict(sp_days_in_window=X["n_sp_win"], aligned=int(len(dt)),
                          common=int(common),
                          dropped=int(X["n_sp_win"] - len(dt)))
    # 지속성(보고용)
    dm = d - d.mean()
    res["rho1"] = float(np.corrcoef(dm[:-1], dm[1:])[0, 1])
    print(json.dumps(res, indent=1))
    (D / "selftest_out.txt").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "power":
        power()
    elif mode == "sens":
        sens()
    elif mode == "dump":
        dump()
    elif mode == "selftest":
        selftest()
    else:
        main()
