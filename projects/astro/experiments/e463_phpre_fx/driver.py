"""e463 — 휴장 전일 달러 방향(외환시장으로 확산하는가). 사전등록 prereg.md §e463.

사용: python driver.py [selftest]
"""
import sys, json, hashlib
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
RAW = D.parents[3] / "data" / "raw"
END = "2026-10-22"
START_FX = "1971-01-04"
PAIRS = {"jpy": ("dexjpus", -1.0), "gbp": ("dexusuk", +1.0),
         "cad": ("dexcaus", -1.0), "chf": ("dexszus", -1.0),
         "eur": ("dexuseu", +1.0)}
COMP4 = ["jpy", "gbp", "cad", "chf"]
COMP5 = ["jpy", "gbp", "cad", "chf", "eur"]
DSTAR = 7.0
MDEK = 2.8
B_BOOT = 10_000
BLOCK = 21
HAC_L = 30
HALF2 = "1999-01-04"      # 둘째 반쪽 첫 거래일
RECENT = "1990-01-02"
SEEDS = dict(boot=463001, perm=463002, inject=463003, alt=463004)


def dnum(s):
    return int(np.datetime64(s, "D").astype("int64"))


def load_sp():
    p = RAW / "sp500_yahoo_1d_20261022.csv"
    t = pd.read_csv(p, parse_dates=["Date"]).dropna(subset=["Close"])
    t = t[t["Close"] > 0].sort_values("Date").drop_duplicates("Date")
    d = t["Date"].values.astype("datetime64[D]").astype("int64")
    c = t["Close"].values.astype(float)
    keep = d <= dnum(END)
    return d[keep], c[keep], hashlib.sha256(p.read_bytes()).hexdigest()


def ph_mask(d):
    gap = np.concatenate([[99], np.diff(d)])
    m = np.zeros(len(d), bool)
    idx = np.where(gap >= 4)[0]
    idx = idx[idx > 0] - 1
    m[idx] = True
    return m, gap


def load_fx():
    out, sha = {}, {}
    for k, (fid, sign) in PAIRS.items():
        p = RAW / (fid + "_fred_1d.csv")
        t = pd.read_csv(p, parse_dates=[0])
        t.columns = ["date", "v"]
        t = t.dropna()
        s = pd.Series(t["v"].values.astype(float),
                      index=t["date"].values.astype("datetime64[D]").astype("int64"))
        s = s[~s.index.duplicated()]
        out[k] = s
        sha[fid] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out, sha


def build():
    d, c, sha_sp = load_sp()
    ph, gap = ph_mask(d)
    r_sp = 1e4 * np.diff(np.log(c))
    fx, sha_fx = load_fx()
    cols = {}
    for k, (fid, sign) in PAIRS.items():
        v = np.array([fx[k].get(x, np.nan) for x in d], float)
        r = np.diff(np.log(v)) * sign      # sign: 외국통화 강세 = +
        cols[k] = 1e4 * r          # bp = 1e4·ln
    df = pd.DataFrame(cols, index=d[1:])
    m = ph[1:]
    gap_r = gap[1:]
    return dict(d=d[1:], r_sp=r_sp, m=m, gap=gap_r, df=df,
                sha_sp=sha_sp, sha_fx=sha_fx)


def comp_series(df, keys):
    x = df[keys].mean(axis=1, skipna=False)
    return x


def sample(d, m, x, start, end=None):
    ok = (d >= dnum(start)) & (~np.isnan(x.values))
    if end:
        ok &= d <= dnum(end)
    return ok & m, ok & ~m, ok


def hac_se(y, X, L=HAC_L):
    XtX_inv = np.linalg.inv(X.T @ X)
    b = XtX_inv @ X.T @ y
    u = y - X @ b
    s = X * u[:, None]
    T = len(y)
    Om = np.zeros((2, 2))
    for l in range(0, L + 1):
        w = 1.0 - l / (L + 1.0)
        A = s[l:].T @ s[:T - l] if l > 0 else s.T @ s
        Om += w * (A + (A.T if l > 0 else 0.0))
    V = XtX_inv @ Om @ XtX_inv
    return float(np.sqrt(V[1, 1])), b


def fstat(xv, mv):
    a, b = xv[mv], xv[~mv]
    f = a.mean() - b.mean()
    se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    return f, se, len(a), len(b)


def boot_p(xv, mv, seed):
    rng = np.random.default_rng(seed)
    T = len(xv)
    idx = rng.integers(0, T, B_BOOT * 4)
    # stationary block bootstrap: 블록 길이 BLOCK, 시작 위치를 이어 붙인다
    starts = rng.integers(0, T, B_BOOT)
    fs = np.empty(B_BOOT)
    offs = np.arange(BLOCK)
    for b in range(B_BOOT):
        ii = (starts[b] + np.tile(offs, 4))[:T] % T
        xb, mb = xv[ii], mv[ii]
        if mb.all() or (~mb).all():
            fs[b] = 0.0
            continue
        fs[b] = xb[mb].mean() - xb[~mb].mean()
    f0, _, _, _ = fstat(xv, mv)
    c = fs - fs.mean()
    return float(np.mean(np.abs(c) >= abs(f0))), fs


def perm_p(xv, mv, seed, reps=1000):
    rng = np.random.default_rng(seed)
    n1 = int(mv.sum())
    fs = np.empty(reps)
    T = len(xv)
    for i in range(reps):
        j = rng.choice(T, n1, replace=False)
        mm = np.zeros(T, bool)
        mm[j] = True
        fs[i] = xv[mm].mean() - xv[~mm].mean()
    return fs


def judge(f, se, p_holm, halves):
    if f >= DSTAR and p_holm < .05 and min(halves) > 0:
        return "있음", "휴장 전일 달러 약세(위험선호 확산)"
    if f <= -DSTAR and p_holm < .05 and max(halves) < 0:
        return "반대", "휴장 전일 달러 강세"
    if f + 1.96 * se < DSTAR:
        return "없음", "δ* 이상의 달러 약세를 배제(주식 고유)"
    return "판별 불가", ""


def run():
    b = build()
    d, m, df = b["d"], b["m"], b["df"]
    res = {"experiment": "e463_phpre_fx", "window_end": END}

    # 주 표본: comp4, 1971-01-04~2026-10-22
    x = comp_series(df, COMP4).values
    s, sub = "1971-01-04", None
    ok = (d >= dnum(s))
    msk = m.copy()
    msk[~ok] = False
    keep = ok & ~np.isnan(x)
    xv, mv = x[keep], m[keep]
    f, se_i, n1, n0 = fstat(xv, mv)
    X = np.column_stack([np.ones(len(xv)), mv.astype(float)])
    se_h, bb = hac_se(xv, X)
    t_i, t_h = f / se_i, f / se_h
    from math import erf, sqrt
    def p2(t):
        return 2 * (1 - 0.5 * (1 + erf(abs(t) / sqrt(2))))
    p_hac = p2(t_h)
    p_boot, fs = boot_p(xv, mv, SEEDS["boot"])
    p_main = max(p_hac, p_boot)
    se_use = se_h if p_hac >= p_boot else se_i
    mde = MDEK * se_use
    # 반쪽
    h1 = (d[keep] < dnum(HALF2))
    f1, se1, a1, b1 = fstat(xv[h1], mv[h1])
    f2, se2, a2, b2 = fstat(xv[~h1], mv[~h1])
    # 지속성
    rho1 = float(np.corrcoef(xv[:-1], xv[1:])[0, 1])
    res["main"] = dict(pairs=COMP4, start=s, n_total=int(len(xv)), n_ph=int(n1), n_other=int(n0),
                       first=str(pd.Timestamp(int(d[keep][0]), unit="D").date()),
                       last=str(pd.Timestamp(int(d[keep][-1]), unit="D").date()),
                       sd_bp=round(float(xv.std(ddof=1)), 3),
                       f=round(float(f), 3), se_iid=round(float(se_i), 3), se_hac=round(float(se_h), 3),
                       t_iid=round(float(t_i), 3), t_hac=round(float(t_h), 3),
                       p_hac=round(float(p_hac), 4), p_boot=round(float(p_boot), 4),
                       p_main=round(float(p_main), 4), mde=round(float(mde), 3),
                       rho1=round(rho1, 4), se_ratio=round(float(se_h / se_i), 3),
                       halves=dict(f1=round(float(f1), 3), n1=int(a1 + b1), f2=round(float(f2), 3), n2=int(a2 + b2),
                                   boundary=HALF2))
    # 보조(등급 밖)
    sens = {}
    def add_sens(name, keys, start, end=None, mask_extra=None):
        xx = comp_series(df, keys).values
        o = (d >= dnum(start)) & ~np.isnan(xx)
        if end:
            o &= d <= dnum(end)
        mm = m.copy()
        if mask_extra is not None:
            mm = mm & mask_extra
        ff, ss, na, nb = fstat(xx[o], m[o])
        sens[name] = dict(f=round(float(ff), 3), n_ph=int(na), n_other=int(nb),
                          t=round(float(ff / ss), 3), se=round(float(ss), 3))
    add_sens("comp5_1999", COMP5, "1999-01-04")
    for k in PAIRS:
        add_sens("pair_" + k, [k], START_FX)
    add_sens("comp4_1990", COMP4, RECENT)
    # gap 4~10만
    ga_all = np.append(b["gap"][1:], 0)
    m2 = m & (ga_all <= 10)
    xv2, mv2 = x[keep], m2[keep]
    f2b, se2b, n2a, n2o = fstat(xv2, mv2)
    sens["comp4_gap4to10"] = dict(f=round(float(f2b), 3), n_ph=int(n2a), n_other=int(n2o),
                                  t=round(float(f2b / se2b), 3), se=round(float(se2b), 3))
    # SANTA 겹침 제외
    xd = d[keep]
    mon = (xd.astype("datetime64[M]").astype("int64") % 12) + 1
    dom = (xd - xd.astype("datetime64[M]").astype("int64")) + 1
    santa = ((mon == 12) & (dom >= 24)) | ((mon == 1) & (dom <= 2))
    keep2 = ~santa
    f3, se3, n3a, n3b = fstat(xv[keep2], mv[keep2])
    sens["comp4_no_santa"] = dict(f=round(float(f3), 3), n_ph=int(n3a), n_other=int(n3b),
                                  t=round(float(f3 / se3), 3), se=round(float(se3), 3))
    # 참고: 같은 창 S&P
    xsp = b["r_sp"][keep]
    fsp, sesp, nsp1, nsp0 = fstat(xsp, mv)
    res["sp_reference"] = dict(f=round(float(fsp), 3), n_ph=int(nsp1), n_other=int(nsp0),
                               t=round(float(fsp / sesp), 3))
    res["sens"] = sens
    p_holm = min(1.0, p_main * 1)
    verdict, note = judge(f, se_use, p_holm, [f1, f2])
    res["judge"] = dict(verdict=verdict, note=note, p_holm=round(float(p_holm), 4),
                        dstar=DSTAR, mde=round(float(mde), 3), n_tests=1)
    res["data"] = dict(sp500_yahoo_1d_20261022=b["sha_sp"][:12],
                       **{k: v[:12] for k, v in b["sha_fx"].items()})
    res["seeds"] = SEEDS
    res["env"] = "Debian trixie, Python 3.11.2 /home/rakazo/venv, numpy·pandas. LLM 안 씀"
    res["code_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    return res


def selftest():
    b = build()
    d, m, df = b["d"], b["m"], b["df"]
    x = comp_series(df, COMP4).values
    ok = d >= dnum(START_FX)
    keep = ok & ~np.isnan(x)
    xv, mv = x[keep], m[keep]
    out = {}
    f, se, n1, n0 = fstat(xv, mv)
    # (a) 마스크 항등: 간격 ≥ 4인 날 수에서 FX 결측일을 뺀 값이 마스크 일수와 같다
    g_after = np.append(b["gap"][1:], 0)    # 각 수익일 다음에 오는 휴장 간격(마지막 날은 다음이 없다)
    n_gap4 = int(((g_after >= 4) & ok).sum())
    n_miss_ph = int(np.isnan(x[ok & (g_after >= 4)]).sum())
    out["(a) n_ph"] = [int(n1), n_gap4, n_miss_ph, n_gap4 - n_miss_ph == int(n1)]
    # (b) 주입: PH 일에 +7bp
    xi = xv.copy()
    xi[mv] += DSTAR
    fi, sei, _, _ = fstat(xi, mv)
    out["(b) inject"] = [round(float(fi - f), 4), abs(fi - f - DSTAR) < 0.5]
    # (c) 귀무: 마스크 순열 200회 평균
    fp = perm_p(xv, mv, SEEDS["perm"], reps=200)
    out["(c) perm"] = [round(float(fp.mean()), 4), round(float(fp.std(ddof=1)), 4),
                       bool(abs(fp.mean()) < 2 * se)]
    # (d) 반쪽 분할: n 합이 전체와 같다
    h1 = d[keep] < dnum(HALF2)
    f1, _, a1, b1 = fstat(xv[h1], mv[h1])
    f2, _, a2, b2 = fstat(xv[~h1], mv[~h1])
    out["(d) halves"] = [int(a1 + b1 + a2 + b2), int(len(xv)), int(a1 + b1 + a2 + b2) == len(xv)]
    # (e) 부트 p: 귀무 마스크(순열)에서 p 크다
    mm = np.zeros(len(xv), bool)
    rng = np.random.default_rng(SEEDS["alt"])
    mm[rng.choice(len(xv), int(mv.sum()), replace=False)] = True
    pn, _ = boot_p(xv, mm, SEEDS["alt"])
    out["(e) boot_null"] = [round(float(pn), 4), bool(pn > 0.10)]
    # (f) 결측: PH_PRE일 FX 결측 0
    miss = int(np.isnan(x[ok & m]).sum())
    out["(f) ph_missing"] = [miss, miss == 0]
    # (g) 재현: 같은 계산 두 번
    f_again, _, _, _ = fstat(xv, mv)
    out["(g) repeat"] = [round(float(abs(f_again - f)), 12), abs(f_again - f) < 1e-9]
    return out


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "selftest":
        st = selftest()
        print(json.dumps(st, ensure_ascii=False, indent=1, default=bool))
        okall = all(v[-1] for v in st.values())
        print("SELFTEST", "PASS" if okall else "FAIL")
        sys.exit(0 if okall else 1)
    res = run()
    (D / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(json.dumps(res["main"], ensure_ascii=False, indent=1))
    print("judge", res["judge"])
    print("sp_reference", res["sp_reference"])
    for k, v in res["sens"].items():
        print(k, v)
