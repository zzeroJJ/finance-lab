"""e499 — 월중반(그 달 거래일 6~15위) 화·수요일 수익이 같은 요일의 다른 날보다 높은가.

사전등록: projects/astro/prereg.md §e499_midmonth_midweek (커밋 b4b556d)
f = mean(y | 화·수 ∧ 순위 6~15) − mean(y | 화·수 ∧ 순위 그 밖), bp/일
"""
import sys, json, hashlib
from pathlib import Path
import numpy as np
import pandas as pd

START = "1928-01-03"
END = "2026-10-22"
SPLIT = "1977-01-01"
DELTA = 6.60                      # 검정력 점검(MDE 6.5090 <= 6.60) 뒤 잠금
LO, HI = 6, 15                    # 월중반: 그 달 거래일 순위
K_MDE = 2.8
BLOCK = 21
B = 2000
SEED_B, SEED_P, SEED_W, SEED_INJ = 499001, 499002, 499003, 499100
DATA = Path("/home/rakazo/shared/finance-lab-data/raw/sp500_yahoo_1d_20261022.csv")
OUT = Path(__file__).resolve().parent


def build(lo=LO, hi=HI, cal=False):
    raw = pd.read_csv(DATA, parse_dates=["Date"]).sort_values("Date").reset_index(drop=True)
    sha = hashlib.sha256(DATA.read_bytes()).hexdigest()
    raw["yprev"] = raw["Close"].shift(1)
    raw["y"] = np.log(raw["Close"] / raw["yprev"]) * 1e4
    raw = raw[(raw["Date"] >= START) & (raw["Date"] <= END)].reset_index(drop=True)
    raw["dow"] = raw["Date"].dt.day_of_week          # 0=월 … 6=일
    raw["rank"] = raw.groupby(raw["Date"].dt.to_period("M")).cumcount() + 1
    if cal:
        mid = raw["Date"].dt.day.between(8, 22)
    else:
        mid = raw["rank"].between(lo, hi)
    member = raw["dow"].isin([1, 2])                 # 화·수
    U = (member & mid).values
    M = member.values
    keep = np.isfinite(raw["y"].values) & (raw["y"].notna().values)
    return dict(dates=raw["Date"].values.astype("datetime64[D]").astype(np.int64),
                y=raw["y"].values, U=U & keep, M=M & keep, keep=keep,
                rank=raw["rank"].values, dow=raw["dow"].values,
                sha=sha, rows=int(len(raw)))


def fstat(y, U, M):
    return float(y[U].mean() - y[M & ~U].mean())


def idx_blocks(rng, n, block=BLOCK, b=B):
    nb = int(np.ceil(n / block))
    out = []
    for _ in range(b):
        st = rng.integers(0, n - block + 1, nb)
        out.append(np.concatenate([np.arange(s, s + block) for s in st])[:n])
    return out


def boot(F, seed=SEED_B, block=BLOCK, b=B):
    y, U, M = F["y"], F["U"], F["M"]
    rng = np.random.default_rng(seed)
    return np.array([fstat(y[i], U[i], M[i]) for i in idx_blocks(rng, n=len(y), block=block, b=b)])


def null_perm(F, seed=SEED_P, b=B):
    """화·수 집합 안에서 월중반 라벨을 재배치한 귀무 분포."""
    y, U, M = F["y"], F["U"], F["M"]
    rng = np.random.default_rng(seed)
    mi = np.where(M)[0]
    k = int(U.sum())
    out = np.empty(b)
    for j in range(b):
        Uj = np.zeros(len(y), bool)
        Uj[rng.choice(mi, k, replace=False)] = True
        out[j] = fstat(y, Uj, M)
    return out


def power(lo=LO, hi=HI):
    F = build(lo, hi)
    y, U, M = F["y"], F["U"], F["M"]
    n1, n2 = int(U.sum()), int((M & ~U).sum())
    sd1 = float(y[U].std(ddof=1)); sd2 = float(y[M & ~U].std(ddof=1))
    pooled = float(np.sqrt(((n1 - 1) * sd1 ** 2 + (n2 - 1) * sd2 ** 2) / (n1 + n2 - 2)))
    se = pooled * np.sqrt(1 / n1 + 1 / n2)
    return dict(n=int(len(y)), n_tue_wed=int(M.sum()), n_mid=n1, n_nonmid=n2,
                sd=pooled, sd_mid=sd1, sd_nonmid=sd2, se_iid=float(se), mde=K_MDE * float(se),
                delta_star=DELTA)


def main():
    F = build()
    y, U, M, ds = F["y"], F["U"], F["M"], F["dates"]
    f = fstat(y, U, M)
    fs = boot(F)
    se = float(np.nanstd(fs, ddof=1))
    se_iid = float(np.sqrt(y[U].var(ddof=1) / U.sum() + y[M & ~U].var(ddof=1) / (M & ~U).sum()))
    p_boot = float(min(1.0, 2 * min(float(np.mean(fs <= 0)), float(np.mean(fs >= 0)))))
    ns = null_perm(F)
    p_null = float(np.mean(np.abs(ns) >= abs(f)))
    p_main = max(p_boot, p_null)

    sp = np.datetime64(SPLIT, "D").astype("int64").item() if hasattr(np.datetime64(SPLIT, "D").astype("int64"), "item") else int(np.datetime64(SPLIT, "D").astype("int64"))
    f_h1 = fstat(y, U & (ds < sp), M & (ds < sp))
    f_h2 = fstat(y, U & (ds >= sp), M & (ds >= sp))

    # 지속성(D-0048)
    s = np.where(U, y, np.where(M & ~U, -y, np.nan))
    sv = s[np.isfinite(s)]
    rho1 = float(np.corrcoef(sv[:-1], sv[1:])[0, 1])
    sel = np.isfinite(s)
    X = s[sel]; n = len(X)
    yy = X - X.mean()
    L = 30
    g0 = float(np.dot(yy, yy) / n)
    g = g0
    for l in range(1, L + 1):
        g += 2 * (1 - l / (L + 1)) * float(np.dot(yy[l:], yy[:-l]) / n)
    se_iid_s = float(np.sqrt(g0 / n)); se_hac = float(np.sqrt(max(g, 0) / n))

    out = dict(experiment="e499_midmonth_midweek", start=START, end=END, split=SPLIT,
               n=int(len(y)), n_tue_wed=int(M.sum()), n_mid=int(U.sum()), n_nonmid=int((M & ~U).sum()),
               share_mid_of_tue_wed=float(U.sum() / M.sum()),
               mean_mid=float(y[U].mean()), mean_nonmid=float(y[M & ~U].mean()),
               f=f, se=se, se_iid=se_iid, mde=K_MDE * se, delta_star=DELTA,
               p_boot=p_boot, p_null=p_null, p_main=p_main,
               boot_lo=float(np.quantile(fs, .025)), boot_hi=float(np.quantile(fs, .975)),
               null_mean=float(ns.mean()), null_sd=float(ns.std(ddof=1)),
               f_h1=f_h1, n_h1=int((U & (ds < sp)).sum()), f_h2=f_h2, n_h2=int((U & (ds >= sp)).sum()),
               rho1=rho1, se_hac=se_hac, se_iid_strategy=se_iid_s, hac_ratio=se_hac / se_iid_s,
               sha_sp=F["sha"], rows=F["rows"])

    # 판정
    if f >= DELTA and p_main < .05 and f_h1 > 0 and f_h2 > 0:
        verdict = "규칙 1 (월중반 증폭 있음)"
    elif abs(f) < DELTA and K_MDE * se <= DELTA:
        verdict = "규칙 2 (증폭 없음)"
    elif f <= -DELTA and p_main < .05:
        verdict = "규칙 3 (반대 방향)"
    else:
        verdict = "판별 불가"
    out["verdict"] = verdict

    # 서술: 요일별·월중반 안 요일 분해
    desc = {}
    for name, sel_ in (("mid", U), ("nonmid", M & ~U)):
        desc[name] = {int(d): float(y[sel_ & (F["dow"] == d)].mean()) for d in (1, 2)}
    out["desc_weekday"] = desc

    (OUT / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps(out, ensure_ascii=False, indent=1))


def sens():
    res = {}
    base = build()
    def add(key, F, block=BLOCK):
        y, U, M = F["y"], F["U"], F["M"]
        f = fstat(y, U, M)
        fs = boot(F, block=block, b=500)
        p = float(min(1.0, 2 * min(float(np.mean(fs <= 0)), float(np.mean(fs >= 0)))))
        res[key] = dict(n=int(M.sum()), n_mid=int(U.sum()), f=f, p_boot=p,
                        se=float(np.nanstd(fs, ddof=1)))
    add("base", base)
    for lo, hi in ((5, 15), (6, 14), (11, 20)):
        add(f"rank_{lo}_{hi}", build(lo, hi))
    add("calday_8_22", build(cal=True))
    for d, nm in ((1, "tue"), (2, "wed")):
        F = build()
        F["M"] = F["M"] & (F["dow"] == d)
        F["U"] = F["U"] & (F["dow"] == d)
        add(f"{nm}_only", F)
    for yr in (1960, 1990, 2000):
        F = build()
        cut = int(np.datetime64(f"{yr}-01-01", "D").astype("int64"))
        k = F["dates"] >= cut
        F["y"] = np.where(k, F["y"], np.nan)
        F["U"] &= k; F["M"] &= k
        add(f"since_{yr}", F, block=21)
    # 위기 제외
    F = build()
    cris = [("1929-10-24", "1929-11-13"), ("1987-10-14", "1987-10-20"),
            ("2008-09-01", "2009-06-30"), ("2020-03-01", "2020-04-30")]
    bad = np.zeros(len(F["y"]), bool)
    for a, b in cris:
        lo = int(np.datetime64(a, "D").astype("int64")); hi = int(np.datetime64(b, "D").astype("int64"))
        bad |= (F["dates"] >= lo) & (F["dates"] <= hi)
    F["M"] &= ~bad; F["U"] &= ~bad
    add("no_crisis", F)
    add("block_63", base, block=63)
    # 원수익
    raw = pd.read_csv(DATA, parse_dates=["Date"]).sort_values("Date").reset_index(drop=True)
    raw["y"] = raw["Close"].pct_change() * 1e4
    raw = raw[(raw["Date"] >= START) & (raw["Date"] <= END)].reset_index(drop=True)
    raw["dow"] = raw["Date"].dt.day_of_week
    raw["rank"] = raw.groupby(raw["Date"].dt.to_period("M")).cumcount() + 1
    yv = raw["y"].values
    Mv = (raw["dow"].isin([1, 2])).values & np.isfinite(yv)
    Uv = Mv & raw["rank"].between(LO, HI).values
    F2 = dict(y=yv, U=Uv, M=Mv, dates=F["dates"])
    add("raw_return", F2)
    (OUT / "sens.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(json.dumps(res, ensure_ascii=False, indent=1))


def selftest():
    st = {}
    F = build()
    y, U, M, ds = F["y"], F["U"], F["M"], F["dates"]
    f = fstat(y, U, M)
    # (a) 회계
    st["a_accounting"] = dict(n=int(len(y)), tue_wed=int(M.sum()), mid=int(U.sum()),
                              first=str(np.datetime64(int(ds[0]), "D")), last=str(np.datetime64(int(ds[-1]), "D")),
                              dup_dates=int(len(ds) - len(np.unique(ds))),
                              monotone=bool(np.all(np.diff(ds) > 0)))
    # (b) 다른 경로: 가중 회귀(OLS with intercept, 지시변수)
    X = np.column_stack([np.ones(int(M.sum())), U[M].astype(float)])
    XtX = X.T @ X
    beta = np.linalg.solve(XtX, X.T @ y[M])
    st["b_ols_check"] = dict(f_ols=float(beta[1]), diff=float(abs(beta[1] - f)))
    # (c)(d) 주입
    for inj, nm in ((20.0, "c_inject_20"), (-20.0, "d_inject_m20")):
        y2 = y.copy(); y2[U] += inj
        st[nm] = dict(f=float(fstat(y2, U, M)), expected=float(f + inj))
    # (e) 라벨 재배치 귀무 200회
    ns = null_perm(F, seed=SEED_W + 7, b=200)
    se_iid = float(np.sqrt(y[U].var(ddof=1) / U.sum() + y[M & ~U].var(ddof=1) / (M & ~U).sum()))
    st["e_null200"] = dict(mean=float(ns.mean()), sd=float(ns.std(ddof=1)),
                           ratio_to_se_iid=float(ns.std(ddof=1) / se_iid))
    # (f) 위약 40회: 요일 안에서 라벨 무작위 → p<.05 비율
    rng = np.random.default_rng(SEED_W)
    mi = np.where(M)[0]; k = int(U.sum()); hits = 0
    for j in range(40):
        Uj = np.zeros(len(y), bool); Uj[rng.choice(mi, k, replace=False)] = True
        yy = y.copy()
        # 라벨과 무관하게 수익은 고정, 귀무 분포 f로 p 근사
        f0 = fstat(yy, Uj, M)
        ns2 = null_perm(dict(y=y, U=Uj, M=M, dates=ds), seed=SEED_W + 100 + j, b=200)
        p = float(np.mean(np.abs(ns2) >= abs(f0)))
        hits += int(p < .05)
    st["f_placebo40"] = dict(hits=int(hits), rate=hits / 40)
    # (g) 결측·중복
    st["g_missing"] = dict(nan_y=int(np.isnan(y).sum()), dup=int(len(ds) - len(np.unique(ds))))
    # (h) 경계: 순위 1~15 / 16~말일 크기
    Fh = build(1, 15); st["h_bound_1_15"] = dict(n_mid=int(Fh["U"].sum()), n_nonmid=int((Fh["M"] & ~Fh["U"]).sum()))
    Fl = build(16, 31); st["h_bound_16_end"] = dict(n_mid=int(Fl["U"].sum()), n_nonmid=int((Fl["M"] & ~Fl["U"]).sum()))
    # (i) 월 경계에서 순위가 1로 리셋
    raw = pd.read_csv(DATA, parse_dates=["Date"]).sort_values("Date").reset_index(drop=True)
    raw = raw[(raw["Date"] >= START) & (raw["Date"] <= END)].reset_index(drop=True)
    raw["rank"] = raw.groupby(raw["Date"].dt.to_period("M")).cumcount() + 1
    firstdays = raw.groupby(raw["Date"].dt.to_period("M")).head(1)
    st["i_month_reset"] = dict(months=int(raw["Date"].dt.to_period("M").nunique()),
                               first_rank_all_1=bool((firstdays["rank"] == 1).all()),
                               max_rank=int(raw["rank"].max()))
    (OUT / "selftest.json").write_text(json.dumps(st, ensure_ascii=False, indent=1))
    print(json.dumps(st, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    {"main": main, "power": lambda: print(json.dumps(power(), ensure_ascii=False, indent=1)),
     "sens": sens, "selftest": selftest}[mode]()
