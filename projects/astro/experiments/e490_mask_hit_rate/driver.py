"""e490 — A9 마스크일 프리미엄은 분포 전체의 승률 이동인가, 소수 큰 날의 몫인가.

주 통계량 f = 100 * [P(y>0 | 마스크일) - P(y>0 | 비마스크일)], %p.
y = S&P500 로그 일수익(가격지수) - F-F RF, bp. 마스크 = A9 9마스크 유니온.
사용: python driver.py [power|main|sens|selftest]
power 모드는 SD·SE·MDE와 일수만 출력한다(주 통계량 점값 없음).
"""
import sys, json, importlib.util, hashlib, csv
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E458 = D.parent / "e458_phpre_book_marginal"
ROOT = D.resolve().parents[3]
TR_PATH = ROOT / "data" / "raw" / "sp500_tr_yahoo_1d.csv"

START = "1928-01-03"
END = "2026-10-22"
SPLIT = "2007-01-01"
DELTA = 2.25              # %p (승률 차), 검정력 점검 MDE 2.0203 뒤 잠금
SEED_B, SEED_P, SEED_S, SEED_T = 490001, 490002, 490003, 490004
B = 2000
BLOCK = 21
K_MDE = 2.8
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF",
          "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e458d", E458 / "driver.py")
union = E.union


def load_tr(path=TR_PATH):
    dt, cl = [], []
    with open(path) as f:
        for row in csv.DictReader(f):
            dt.append(row.get("date") or row["Date"])
            cl.append(float(row.get("close") or row["Close"]))
    dt = np.array(dt, dtype="datetime64[D]").astype("int64")
    r = np.diff(np.log(np.array(cl, float))) * 1e4
    sha = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    return dt[1:], r, sha


def raw():
    dates, r, m, rfb, sha_sp, miss = E.build()
    U = union(m, NAMES9)
    return dates, r, m, rfb, sha_sp, miss, U


def build(start=START, end=END, series="px", U=None):
    dates, r, m, rfb, sha_sp, miss, Uall = raw()
    if U is None:
        U = Uall
    if series == "tr":
        dt, r_tr, sha_tr = load_tr()
        pos = {int(d): i for i, d in enumerate(dates)}
        keep = np.array([int(d) in pos for d in dt])
        dt, r_tr = dt[keep], r_tr[keep]
        idx = np.array([pos[int(d)] for d in dt])
        dates, r, rfb, U = dt, r_tr, rfb[idx], U[idx]
        sha_sp = sha_sp + "+" + sha_tr
    lo = int(np.datetime64(start, "D").astype("int64"))
    hi = int(np.datetime64(end, "D").astype("int64"))
    sel = (dates >= lo) & (dates <= hi)
    dates, r, rfb, U = dates[sel], r[sel], rfb[sel], U[sel]
    y = r - rfb
    return dict(dt=dates, y=y, U=U, sha_sp=sha_sp, miss=int(np.sum(np.isnan(rfb))))


def hit(y, m):
    ok = np.isfinite(y)
    mm = m & ok
    if mm.sum() == 0:
        return np.nan
    return float(np.mean(y[mm] > 0.0))


def f_stat(y, a, b):
    ha, hb = hit(y, a), hit(y, b)
    if not np.isfinite(ha) or not np.isfinite(hb):
        return np.nan
    return 100.0 * (ha - hb)


def boot(dat, Bn=B, seed=SEED_B, block=BLOCK):
    y, U = dat["y"], dat["U"]
    a, b = U, ~U
    rng = np.random.default_rng(seed)
    n = len(y)
    nb = int(np.ceil(n / block))
    out = np.empty(Bn)
    for i in range(Bn):
        st = rng.integers(0, n, nb)
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out[i] = f_stat(y[ii], a[ii], b[ii])
    return out


def p_two(draws):
    d = draws[np.isfinite(draws)]
    return float(min(1.0, 2.0 * min(np.mean(d <= 0.0), np.mean(d >= 0.0))))


def p_null(dat, Bn=B, seed=SEED_P):
    """마스크 라벨을 같은 수만큼 무작위로 다시 붙인다(날짜 구조 파괴)."""
    y, U = dat["y"], dat["U"]
    k = int(U.sum())
    rng = np.random.default_rng(seed)
    out = np.empty(Bn)
    n = len(y)
    for i in range(Bn):
        ai = np.zeros(n, bool)
        ai[rng.choice(n, k, replace=False)] = True
        out[i] = f_stat(y, ai, ~ai)
    return out


def main():
    dat = build()
    y, dt, U = dat["y"], dat["dt"], dat["U"]
    a, b = U, ~U
    f = f_stat(y, a, b)
    draws = boot(dat)
    se = float(np.nanstd(draws, ddof=1))
    pb = p_two(draws)
    dn = p_null(dat)
    pn = float(np.mean(np.abs(dn[np.isfinite(dn)]) >= abs(f)))
    pm = max(pb, pn)
    sp = np.datetime64(SPLIT, "D").astype("int64")
    h1, h2 = dt < sp, dt >= sp
    f1, f2 = f_stat(y[h1], a[h1], b[h1]), f_stat(y[h2], a[h2], b[h2])
    out = dict(
        window=[START, END], n_days=int(len(y)), n_mask=int(a.sum()), n_nonmask=int(b.sum()),
        hit_mask=hit(y, a), hit_nonmask=hit(y, b),
        hit_mask_h=[hit(y[h1], a[h1]), hit(y[h2], a[h2])],
        hit_non_h=[hit(y[h1], b[h1]), hit(y[h2], b[h2])],
        mean_mask=float(np.nanmean(y[a])), mean_nonmask=float(np.nanmean(y[b])),
        median_mask=float(np.nanmedian(y[a])), median_nonmask=float(np.nanmedian(y[b])),
        sd_mask=float(np.nanstd(y[a], ddof=1)), sd_nonmask=float(np.nanstd(y[b], ddof=1)),
        f=f, se=se, mde=K_MDE * se, p_boot=pb, p_null=pn, p_main=pm,
        ci=[float(np.nanquantile(draws, .025)), float(np.nanquantile(draws, .975))],
        halves=[f1, f2], n_h=[int(h1.sum()), int(h2.sum())],
        rf_missing=dat["miss"], sha_sp=dat["sha_sp"],
    )
    return out


def sens():
    res = {}
    for st in ["1950-01-03", "1970-01-02", "1990-01-02", "2000-01-03", "2010-01-04"]:
        d = build(start=st)
        res[f"from_{st[:4]}"] = dict(f=f_stat(d["y"], d["U"], ~d["U"]),
                                     hit_mask=hit(d["y"], d["U"]),
                                     n_days=int(len(d["y"])), n_mask=int(d["U"].sum()))
    dtr = build(series="tr", start="1988-01-05")
    res["tr_1988"] = dict(f=f_stat(dtr["y"], dtr["U"], ~dtr["U"]),
                          hit_mask=hit(dtr["y"], dtr["U"]),
                          n_days=int(len(dtr["y"])), n_mask=int(dtr["U"].sum()))
    dr = boot(build(), Bn=2000, seed=SEED_S, block=63)
    res["block63"] = dict(f=f_stat(build()["y"], build()["U"], ~build()["U"]),
                          p=p_two(dr))
    dates, r, m, rfb, sha_sp, miss, Uall = raw()
    per = {}
    for k in NAMES9:
        d = build(U=union(m, [k]))
        per[k] = dict(f=f_stat(d["y"], d["U"], ~d["U"]), hit_mask=hit(d["y"], d["U"]),
                      n_mask=int(d["U"].sum()))
    res["by_mask"] = per
    # 겹침 수별 승률(서술)
    dat = build()
    y = dat["y"]
    cnt = np.zeros(len(y), int)
    for k in NAMES9:
        cnt += build(U=union(m, [k]))["U"].astype(int)
    by = {}
    for c in [1, 2, 3, 4]:
        mm = cnt == c
        if mm.sum():
            by[str(c)] = dict(hit=hit(y, mm), n=int(mm.sum()), mean=float(np.nanmean(y[mm])))
    res["by_count"] = by
    return res


def selftest():
    st = {}
    dat = build()
    y, U = dat["y"], dat["U"]
    a, b = U, ~U
    st["a_partition"] = bool(int((a & b).sum()) == 0 and a.sum() > 0 and b.sum() > 0)
    st["a_counts"] = dict(n=int(len(y)), mask=int(a.sum()), nonmask=int(b.sum()))
    # 독립 재계산
    c1 = c2 = 0
    for i in range(len(y)):
        if not np.isfinite(y[i]):
            continue
        if a[i] and y[i] > 0:
            c1 += 1
        elif b[i] and y[i] > 0:
            c2 += 1
    f_ind = 100.0 * (c1 / a.sum() - c2 / b.sum())
    st["b_independent"] = dict(f_ind=float(f_ind), diff=float(abs(f_ind - f_stat(y, a, b))))
    # 주입: 마스크일에 +30bp
    y3 = y.copy()
    y3[a] += 30.0
    st["c_inject"] = dict(delta=float(f_stat(y3, a, b) - f_stat(y, a, b)))
    # 부호 반전 항등: f(-y) = -f(y)
    st["d_sign"] = float(abs(f_stat(-y, a, b) + f_stat(y, a, b)))
    # 승률 회계: 전체 승률 = 가중평균
    h_all = float(np.mean(y[np.isfinite(y)] > 0))
    w = a.sum() / (a.sum() + b.sum())
    st["e_weighted"] = dict(all=h_all, wavg=float(w * hit(y, a) + (1 - w) * hit(y, b)),
                            diff=float(abs(h_all - (w * hit(y, a) + (1 - w) * hit(y, b)))))
    # 위약 오검출
    rng = np.random.default_rng(SEED_P)
    n = len(y)
    k = int(a.sum())
    fp = 0
    for _ in range(40):
        ai = np.zeros(n, bool)
        ai[rng.choice(n, k, replace=False)] = True
        pv = p_two(boot(dict(y=y, U=ai), Bn=400, seed=SEED_T + 1))
        fp += int(pv < .05)
    st["f_perm_false"] = dict(fp=fp, draws=40)
    # 부트스트랩 중앙값
    dr = boot(dat, Bn=2000, seed=SEED_T)
    st["h_boot_median"] = dict(point=f_stat(y, a, b), median=float(np.nanmedian(dr)),
                               gap=float(abs(np.nanmedian(dr) - f_stat(y, a, b))))
    st["i_dates"] = dict(monotone=bool(np.all(np.diff(dat["dt"]) > 0)),
                         first=str(dat["dt"][0].astype("datetime64[D]")),
                         last=str(dat["dt"][-1].astype("datetime64[D]")))
    return st


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "power":
        dat = build()
        y, U = dat["y"], dat["U"]
        dr = boot(dat, Bn=2000, seed=SEED_B)
        se = float(np.nanstd(dr, ddof=1))
        print(json.dumps(dict(n_days=int(len(y)), n_mask=int(U.sum()), n_nonmask=int((~U).sum()),
                              sd_mask=float(np.nanstd(y[U], ddof=1)),
                              sd_nonmask=float(np.nanstd(y[~U], ddof=1)),
                              se=se, mde=K_MDE * se), indent=1))
    elif mode == "selftest":
        print(json.dumps(selftest(), indent=1))
    elif mode == "sens":
        print(json.dumps(sens(), indent=1))
    else:
        print(json.dumps(main(), indent=1))
