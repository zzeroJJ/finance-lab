"""e489 — 마스크 에피소드가 끝난 다음 날에도 프리미엄이 남는가(청산 하루 늦춤 비용).

주 통계량 f = 평균(y_{t+1} | t = 에피소드 마지막 날) − 평균(y_{t+1} | t = 비마스크일), bp/일.
y = S&P500 로그 일수익(가격지수) − F-F RF, bp. t+1 은 정의상 비마스크일이다.
사용: python driver.py [power|main|selftest|sens]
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
DELTA = 7.50              # bp/일 (power MDE <= 7.50, 결과 보기 전 잠금)
SEED_B, SEED_P, SEED_S, SEED_T = 489001, 489002, 489003, 489004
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


def runs(U):
    out = []
    i, n = 0, len(U)
    while i < n:
        if U[i]:
            j = i
            while j + 1 < n and U[j + 1]:
                j += 1
            out.append((i, j))
            i = j + 1
        else:
            i += 1
    return out


def raw():
    dates, r, m, rfb, sha_sp, miss = E.build()
    U = union(m, NAMES9)
    return dates, r, m, rfb, sha_sp, miss, U


def build(start=START, end=END, series="px", U=None, drop_last=True):
    dates, r, m, rfb, sha_sp, miss, Uall = raw()
    if U is None:
        U = Uall
    if series == "tr":
        dt, r_tr, sha_tr = load_tr()
        pos = {int(d): i for i, d in enumerate(dates)}
        keep = np.array([int(d) in pos for d in dt])
        dt, r_tr = dt[keep], r_tr[keep]
        idx = np.array([pos[int(d)] for d in dt])
        dates2, r2, U2, rfb2 = dt, r_tr, U[idx], rfb[idx]
        sha_sp = sha_sp + "+" + sha_tr
    else:
        dates2, r2, U2, rfb2 = dates, r, U, rfb
    lo = int(np.datetime64(start, "D").astype("int64"))
    hi = int(np.datetime64(end, "D").astype("int64"))
    sel = (dates2 >= lo) & (dates2 <= hi)
    dt, r2, U2, rfb2 = dates2[sel], r2[sel], U2[sel], rfb2[sel]
    y = r2 - rfb2
    tgt = np.r_[y[1:], np.nan]          # z[t] = y[t+1]
    eplast = np.zeros(len(U2), bool)    # 에피소드 마지막 날(표본 안에서)
    for s, e in runs(U2):
        eplast[e] = True
    if drop_last:
        eplast[-1] = False
        y, tgt = y[:-1], tgt[:-1]
        dt, U2, eplast = dt[:-1], U2[:-1], eplast[:-1]
    return dict(dt=dt, y=y, z=tgt, U=U2, eplast=eplast, sha_sp=sha_sp,
                miss=int(np.sum(np.isnan(rfb2))))


def groups(dat):
    a = dat["eplast"]
    b = ~dat["U"]
    return a, b


def f_stat(z, a, b):
    if a.sum() == 0 or b.sum() == 0:
        return np.nan
    ok = np.isfinite(z)
    a, b = a & ok, b & ok
    return float(z[a].mean() - z[b].mean())


def boot(dat, Bn=B, seed=SEED_B, block=BLOCK):
    z = dat["z"]
    a, b = groups(dat)
    ok = np.isfinite(z)
    rng = np.random.default_rng(seed)
    n = len(z)
    nb = int(np.ceil(n / block))
    out = np.empty(Bn)
    for i in range(Bn):
        st = rng.integers(0, n, nb)
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out[i] = f_stat(z[ii], a[ii], b[ii])
    return out


def p_two(draws):
    d = draws[np.isfinite(draws)]
    return float(min(1.0, 2.0 * min(np.mean(d <= 0.0), np.mean(d >= 0.0))))


def p_null(dat, Bn=B, seed=SEED_P):
    """에피소드 마지막 라벨을 비마스크일 가운데 같은 수만큼 무작위로 다시 붙인다."""
    z = dat["z"]
    a, b = groups(dat)
    k = int(a.sum())
    posb = np.where(b)[0]
    rng = np.random.default_rng(seed)
    out = np.empty(Bn)
    for i in range(Bn):
        pick = rng.choice(posb, k, replace=False)
        ai = np.zeros(len(z), bool)
        ai[pick] = True
        out[i] = f_stat(z, ai, b & ~ai)
    return out


def main():
    dat = build()
    z, dt = dat["z"], dat["dt"]
    a, b = groups(dat)
    f = f_stat(z, a, b)
    draws = boot(dat)
    se = float(np.nanstd(draws, ddof=1))
    pb = p_two(draws)
    dn = p_null(dat)
    pn = float(np.mean(np.abs(dn[np.isfinite(dn)]) >= abs(f)))
    pm = max(pb, pn)
    sp = np.datetime64(SPLIT, "D").astype("int64")
    h1, h2 = dt < sp, dt >= sp
    a1, b1 = groups(dict(eplast=a & h1, U=dat["U"][h1]))
    a2, b2 = groups(dict(eplast=a & h2, U=dat["U"][h2]))
    f1 = f_stat(z[h1], a1, b1)
    f2 = f_stat(z[h2], a2, b2)
    out = dict(
        window=[START, END], n_days=int(len(z)), n_mask=int(dat["U"].sum()),
        n_ep_last=int(a.sum()), n_nonmask=int(b.sum()),
        mean_post=float(np.nanmean(z[a])), mean_nonmask=float(np.nanmean(z[b])),
        sd_post=float(np.nanstd(z[a], ddof=1)), sd_nonmask=float(np.nanstd(z[b], ddof=1)),
        f=f, se=se, mde=K_MDE * se, p_boot=pb, p_null=pn, p_main=pm,
        ci=[float(np.nanquantile(draws, .025)), float(np.nanquantile(draws, .975))],
        halves=[f1, f2], n_h=[int(h1.sum()), int(h2.sum())],
        n_ep_h=[int((a & h1).sum()), int((a & h2).sum())],
        rf_missing=dat["miss"], sha_sp=dat["sha_sp"],
    )
    return out


def book_cagr_mdd(dat, mask, cost_bp=2.0):
    """마스크일 주식 1.00, 그 밖 0.00 노출 북(회전 비용 cost_bp/단위)."""
    e = mask.astype(float)
    dw = np.abs(np.diff(np.r_[0.0, e]))
    g = e * dat["y"] + (1.0 - e) * dat["y"] * 0.0 - cost_bp * dw
    yrs = (dat["dt"][-1] - dat["dt"][0]) / 365.25
    cagr = float(np.exp(np.sum(g / 1e4) / yrs) - 1.0) * 100.0
    cum = np.exp(np.cumsum(g / 1e4))
    mdd = float((cum / np.maximum.accumulate(cum) - 1.0).min()) * 100.0
    return dict(cagr=cagr, mdd=mdd, turns=float(np.abs(np.diff(np.r_[0.0, e])).sum()))


def sens():
    res = {}
    dat = build()
    z, a, b = dat["z"], *groups(dat)
    dr = boot(dat, Bn=2000, seed=SEED_S, block=63)
    res["block63"] = dict(f=f_stat(z, a, b), p=p_two(dr), se=float(np.nanstd(dr, ddof=1)))
    dr2 = boot(dat, Bn=2000, seed=SEED_S + 7)
    res["seed_alt"] = dict(f=f_stat(z, a, b), p=p_two(dr2))
    # 에피소드 마지막 날 중 다음 5일 창에 다른 마스크일이 없는 경우와 있는 경우로 나눠 본다(서술)
    U = dat["U"]
    pure5, mixed5 = [], []
    idx = np.where(a)[0]
    for i in idx:
        w = U[i + 1:i + 6]
        (pure5 if not w.any() else mixed5).append(i)
    def cum5(ids):
        vals = []
        for i in ids:
            seg = np.nancumsum(dat["z"][i:i + 5])
            seg = seg - np.r_[0, seg[:-1]]
            vals.append(np.nansum(dat["z"][i:i + 5]))
        return float(np.mean(vals)) if vals else float("nan"), len(vals)
    base_ids = np.where(b)[0]
    base_ids = base_ids[base_ids < len(z) - 5]
    m5_base, n5_base = cum5(list(base_ids))
    m5_pure, n5_pure = cum5(pure5)
    m5_mixed, n5_mixed = cum5(mixed5)
    m5_all, n5_all = cum5(list(idx))
    res["fwd5"] = dict(base=m5_base, n_base=n5_base, post_all=m5_all, n_all=n5_all,
                       post_pure=m5_pure, n_pure=n5_pure,
                       post_mixed=m5_mixed, n_mixed=n5_mixed)
    # 하위 기간
    for st in ["2000-01-01", "2010-01-01", "2014-01-01"]:
        d = build(start=st)
        aa, bb = groups(d)
        res[f"from_{st[:4]}"] = dict(f=f_stat(d["z"], aa, bb), n_post=int(aa.sum()))
    # 총수익 계열
    dtr = build(series="tr", start="1988-01-05")
    at, bt = groups(dtr)
    res["tr_1988"] = dict(f=f_stat(dtr["z"], at, bt), n_post=int(at.sum()),
                          n_days=int(len(dtr["z"])))
    # 마스크별 에피소드 마지막 날의 다음 날 평균(서술)
    dates, r, m, rfb, sha_sp, miss, Uall = raw()
    pos = {int(d): i for i, d in enumerate(dates)}
    full = build()
    per = {}
    for k in NAMES9:
        Uk = union(m, [k])
        dk = build(U=Uk)
        ak, bk = groups(dk)
        per[k] = dict(f=f_stat(dk["z"], ak, bk), n_post=int(ak.sum()))
    res["by_mask"] = per
    # 청산 하루 늦춤: 마스크일 + 다음 날 0.40 노출
    d0 = build()
    U0 = d0["U"]
    m_main = U0
    m_late = U0 | np.r_[False, U0[:-1]]        # 에피소드 다음 날까지 들고 감
    # 북 회계는 마스크일 1.00 노출 기준 단위 노출 북(e485와 같은 서술 규격)
    res["book"] = dict(full=book_cagr_mdd(d0, m_main), late_exit=book_cagr_mdd(d0, m_late))
    yv = d0["y"] - d0["y"].mean()
    res["persist"] = dict(rho1=float(np.corrcoef(yv[:-1], yv[1:])[0, 1]))
    ev = d0["z"][np.isfinite(d0["z"])]
    ev = ev - ev.mean()
    res["persist_z"] = dict(rho1=float(np.corrcoef(ev[:-1], ev[1:])[0, 1]))
    return res


def selftest():
    st = {}
    dat = build()
    z, a, b, U = dat["z"], *groups(dat), dat["U"]
    st["a_partition"] = bool(int((a & b).sum()) == 0 and int(a.sum()) > 0 and int(b.sum()) > 0)
    st["a_no_mask_overlap"] = bool(int((a & U).sum()) == 0)   # 에피소드 마지막 날은 마스크일이므로 False가 정상
    # 독립 재계산(파이썬 루프)
    s1 = n1 = s2 = n2 = 0.0
    for i in range(len(z)):
        if not np.isfinite(z[i]):
            continue
        if a[i]:
            s1 += z[i]; n1 += 1
        elif b[i]:
            s2 += z[i]; n2 += 1
    f_ind = s1 / n1 - s2 / n2
    st["b_independent"] = dict(f_ind=float(f_ind), diff=float(abs(f_ind - f_stat(z, a, b))))
    # 주입
    z3 = z.copy()
    z3[a] += 30.0
    st["c_inject"] = dict(delta=float(f_stat(z3, a, b) - f_stat(z, a, b)))
    # 상수 이동 불변
    st["d_constant"] = float(abs(f_stat(z + 7.0, a, b) - f_stat(z, a, b)))
    # 에피소드 회계
    R = runs(dat["U"])
    st["e_episodes"] = dict(n_ep=int(len(R)),
                            len_sum=int(sum(e - s + 1 for s, e in R)),
                            n_mask=int(dat["U"].sum()),
                            n_ep_last=int(a.sum()))
    # t+1 매핑이 단조이고 표본 안인지
    st["g_dates"] = dict(monotone=bool(np.all(np.diff(dat["dt"]) > 0)),
                         last= str(dat["dt"][-1].astype("datetime64[D]")),
                         post_mask_days=int((a & U).sum()))
    # 위약 오검출
    rng = np.random.default_rng(SEED_P)
    posb = np.where(b)[0]
    k = int(a.sum())
    fp = 0
    for _ in range(40):
        pick = rng.choice(posb, k, replace=False)
        ai = np.zeros(len(z), bool)
        ai[pick] = True
        pv = p_two(boot(dict(z=z, U=U, eplast=ai), Bn=400, seed=SEED_T + 1))
        fp += int(pv < .05)
    st["f_perm_false"] = dict(fp=fp, draws=40)
    # 부트스트랩 중앙값
    dr = boot(dat, Bn=2000, seed=SEED_T)
    st["h_boot_median"] = dict(point=f_stat(z, a, b), median=float(np.nanmedian(dr)),
                               gap=float(abs(np.nanmedian(dr) - f_stat(z, a, b))))
    return st


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "power":
        dat = build()
        z, a, b = dat["z"], *groups(dat)
        dr = boot(dat, Bn=2000, seed=SEED_B)
        se = float(np.nanstd(dr, ddof=1))
        print(json.dumps(dict(n_days=int(len(z)), n_mask=int(dat["U"].sum()),
                              n_ep_last=int(a.sum()), n_nonmask=int(b.sum()),
                              sd_post=float(np.nanstd(z[a], ddof=1)),
                              sd_nonmask=float(np.nanstd(z[b], ddof=1)),
                              se=se, mde=K_MDE * se), indent=1))
    elif mode == "selftest":
        print(json.dumps(selftest(), indent=1))
    elif mode == "sens":
        print(json.dumps(sens(), indent=1))
    else:
        print(json.dumps(main(), indent=1))
