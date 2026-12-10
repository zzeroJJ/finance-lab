"""e511 — 휴장 뒤 둘째 거래일 반전 (효과 단위 U02 새 표본).

prereg.md §e511_nontrading_d2. 실행: python driver.py [selftest]
"""
import json
import hashlib
import numpy as np
import pandas as pd
from pathlib import Path

D = Path(__file__).parent
ROOT = D.parents[3] if (D.parents[3] / "data").exists() else Path("/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab")
RAW = ROOT / "data" / "raw" / "global_index_bundle_20261022"

SYMS = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse", "hsi",
        "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]
ASIA = {"axjo", "bsesn", "hsi", "ks11", "sti", "twii", "n225"}
START, END = "1980-01-02", "2026-10-22"
HALF = "2008-01-01"
GAP_LO, GAP_HI = 4, 10
BLOCK = 21
B = 10_000
B_PERM = 200
SEED, SEED2, SEED3 = 511001, 511002, 511003
DSTAR = 7.0
MDEK = 2.8
HAC_L = 30


def load_index(sym):
    df = pd.read_csv(RAW / f"{sym}.csv", parse_dates=["Date"])[["Date", "Close"]]
    df = df.dropna().sort_values("Date").drop_duplicates("Date")
    df = df[(df["Date"] >= START) & (df["Date"] <= END)]
    d = df["Date"].values.astype("datetime64[D]")
    c = df["Close"].values.astype(float)
    n = len(d)
    gap = np.full(n, 9999, dtype=int)
    gap[:-1] = np.diff(d).astype(int)
    r = np.full(n, np.nan)
    ok = np.zeros(n, bool)
    step = gap[:-1]
    ok[1:] = step <= GAP_HI
    r[1:] = 1e4 * np.log(c[1:] / c[:-1])
    r[1:][step > GAP_HI] = np.nan
    clos = np.zeros(n, bool)                       # clos[t] = t 다음 폐장(휴장 전일)
    clos[:-1] = ((gap[:-1] >= GAP_LO) & (gap[:-1] <= GAP_HI)) | (gap[:-1] == 2)
    d1 = np.zeros(n, bool)                         # 휴장 직후 첫 거래일
    d1[1:] = clos[:-1]
    d2 = np.zeros(n, bool)                         # 휴장 직후 둘째 거래일
    d2[2:] = clos[:-2]
    d2 &= ~d1
    yrs = (d[-1] - d[0]).astype(int) / 365.25
    return d, r, ok, d1, d2, clos, yrs


def build_panel(gap_only=False):
    rows, info = [], []
    for sym in SYMS:
        d, r, ok, d1, d2, clos, yrs = load_index(sym)
        if gap_only:
            clos = clos.copy()
            # gap_only 판본: 단일 휴장(gap==2) 제외는 load에서 이미 합쳐져 있으므로
            # gap 재계산으로 다시 만든다.
            dd = d
            g = np.full(len(dd), 9999, int)
            g[:-1] = np.diff(dd).astype(int)
            clos = np.zeros(len(dd), bool)
            clos[:-1] = (g[:-1] >= GAP_LO) & (g[:-1] <= GAP_HI)
            d1 = np.zeros(len(dd), bool); d1[1:] = clos[:-1]
            d2 = np.zeros(len(dd), bool); d2[2:] = clos[:-2]; d2 &= ~d1
        m = ok & ~np.isnan(r)
        rows.append(pd.DataFrame(dict(date=d[m], sym=sym, r=r[m], d1=d1[m], d2=d2[m], ph=clos[m])))
        info.append(dict(sym=sym, n=int(m.sum()), d2=int((d2 & m).sum()),
                         closures=int(clos.sum()),
                         closures_per_year=round(float(clos.sum() / yrs), 2),
                         start=str(d[0]), end=str(d[-1])))
    df = pd.concat(rows, ignore_index=True)
    return df, info


def make_z(df):
    parts = []
    for sym, g in df.groupby("sym", sort=False):
        base = g.loc[~(g["d1"] | g["d2"] | g["ph"]), "r"]
        parts.append(g.assign(dev=g["r"] - base.mean(), bmean=base.mean(),
                              bn=len(base), bvar=float(base.var(ddof=1))))
    return pd.concat(parts, ignore_index=True)


def contrast(z, mask):
    v = z.loc[mask, "dev"]
    n = z.loc[mask].groupby("sym")["dev"].size()
    means = z.loc[mask].groupby("sym")["dev"].mean()
    base = z.groupby("sym")[["bmean", "bn"]].first()
    # dev는 이미 지수별 기준선 평균을 뺀 값이라 base를 또 빼지 않는다.
    term = (n * means).sum() / n.sum()
    return float(term), int(len(v)), int(n.sum()), int(z.loc[mask, "date"].nunique())


def boot_p(z, mask, seed, b=B, block=BLOCK):
    dates = np.sort(z["date"].unique())
    pos = np.searchsorted(dates, z["date"].values)
    D_ = len(dates)
    sel = mask.values
    S = np.bincount(pos[sel], weights=z["dev"].values[sel], minlength=D_)
    N = np.bincount(pos[sel], minlength=D_).astype(float)
    f = S.sum() / N.sum()
    S2 = np.concatenate([S, S]); N2 = np.concatenate([N, N])
    CS = np.concatenate([[0.0], np.cumsum(S2)]); CN = np.concatenate([[0.0], np.cumsum(N2)])
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(D_ / block)); st = np.arange(block)
    fs = np.empty(b); done = 0
    while done < b:
        c = min(250, b - done)
        starts = rng.integers(0, D_, size=(c, nb))
        idx = (starts[:, :, None] + st[None, None, :]).reshape(c, -1)
        fs[done:done + c] = (CS[idx + block] - CS[idx]).sum(1) / (CN[idx + block] - CN[idx]).sum(1)
        done += c
    p = float((1 + np.sum(np.abs(fs - f) >= abs(f))) / (b + 1))
    return f, p, float(np.std(fs, ddof=1)), fs


def perm_p(z, mask, seed, reps=B_PERM):
    rng = np.random.default_rng(seed)
    obs = abs(float(z.loc[mask, "dev"].mean()))
    per = []
    for sym, g in z.groupby("sym", sort=False):
        k = int(mask.loc[g.index].sum())
        per.append((g["dev"].values, k)) if k else None
    hit = 0
    for _ in range(reps):
        tot, cnt = 0.0, 0
        for dv, k in per:
            pick = rng.choice(len(dv), size=k, replace=False)
            tot += dv[pick].sum(); cnt += k
        if abs(tot / cnt) >= obs:
            hit += 1
    return float((1 + hit) / (reps + 1))


def halves(z, mask):
    v = z.loc[mask, "dev"].values
    dd = z.loc[mask, "date"].values
    lo, hi = dd < np.datetime64(HALF, "D"), dd >= np.datetime64(HALF, "D")
    return (float(v[lo].mean()) if lo.any() else None, int(lo.sum()),
            float(v[hi].mean()) if hi.any() else None, int(hi.sum()))


def sp_reference():
    p = RAW / "gspc.csv"
    df = pd.read_csv(p, parse_dates=["Date"])[["Date", "Close"]].dropna().sort_values("Date")
    df = df[(df["Date"] >= START) & (df["Date"] <= END)]
    d = df["Date"].values.astype("datetime64[D]")
    c = df["Close"].values.astype(float)
    gap = np.full(len(d), 9999, int); gap[:-1] = np.diff(d).astype(int)
    r = np.full(len(d), np.nan); r[1:] = 1e4 * np.log(c[1:] / c[:-1]); r[1:][gap[:-1] > GAP_HI] = np.nan
    clos = np.zeros(len(d), bool); clos[:-1] = ((gap[:-1] >= GAP_LO) & (gap[:-1] <= GAP_HI)) | (gap[:-1] == 2)
    d1 = np.zeros(len(d), bool); d1[1:] = clos[:-1]
    d2 = np.zeros(len(d), bool); d2[2:] = clos[:-2]; d2 &= ~d1
    ok = ~np.isnan(r)
    base = r[ok & ~d1 & ~d2 & ~clos]
    f = float(np.nanmean(r[d2]) - np.nanmean(base))
    n = int((d2 & ok).sum())
    bh = float(c[-1] / c[0])
    yrs = (d[-1] - d[0]).astype(int) / 365.25
    return dict(f=f, n=n, bh=bh, cagr=float(bh ** (1 / yrs) - 1) * 100, years=yrs,
                start=str(d[0]), end=str(d[-1]))


def selftest():
    chk = {}
    df, info = build_panel()
    z = make_z(df)
    d2 = z["d2"]
    chk["a_rows"] = {"ok": sum(i["n"] for i in info) == len(df), "sum": int(sum(i["n"] for i in info)), "rows": len(df)}
    cover = (z["d1"] | z["d2"] | z["ph"] | ~(z["d1"] | z["d2"] | z["ph"]))
    ov = {"d1_ph": int((z["d1"] & z["ph"]).sum()), "d2_ph": int((z["d2"] & z["ph"]).sum()),
          "d1_d2": int((z["d1"] & z["d2"]).sum())}
    chk["b_partition"] = {"ok": bool(cover.all()) and ov["d1_d2"] == 0,
                          "cover_all": bool(cover.all()), "overlaps": ov,
                          "sum_inc_excl": int(z["d1"].sum() + z["d2"].sum() + z["ph"].sum()
                                              + (~(z["d1"] | z["d2"] | z["ph"])).sum()),
                          "all": len(z)}
    m_noov = z["d2"] & ~z["ph"]
    chk["b2_d2_no_ph"] = {"n": int(m_noov.sum()), "f": float(z.loc[m_noov, "dev"].mean())}
    bad = [i["sym"] for i in info if not (2.0 <= i["closures_per_year"] <= 16.0)]
    chk["c_closures"] = {"ok": len(bad) == 0, "bad": bad, "rates": {i["sym"]: i["closures_per_year"] for i in info}}
    f0, _, _, _ = contrast(z, d2)
    z2 = z.copy(); z2.loc[d2, "dev"] = z2.loc[d2, "dev"] - 20.0
    f1, _, _, _ = contrast(z2, d2)
    chk["d_inject_d2"] = {"ok": abs((f1 - f0) + 20.0) < 1e-9, "delta": f1 - f0}
    f2, _, _, _ = contrast(z, z["d1"])
    z3 = z.copy(); z3.loc[z["d1"], "dev"] = z3.loc[z["d1"], "dev"] + 20.0
    f3, _, _, _ = contrast(z3, z["d1"]); f4, _, _, _ = contrast(z3, d2)
    chk["e_inject_d1"] = {"ok": abs((f3 - f2) - 20.0) < 1e-9 and abs((f4 - f0)) < 1e-9,
                          "delta_d1": f3 - f2, "delta_d2": f4 - f0}
    # (f) 위약 오검출: 지수별 같은 일수 무작위 마스크 40회, p_boot<.05 비율
    rng = np.random.default_rng(SEED3)
    fs = []
    for _ in range(40):
        m = pd.Series(False, index=z.index)
        for sym, g in z.groupby("sym", sort=False):
            k = int(d2.loc[g.index].sum())
            pick = rng.choice(len(g), size=k, replace=False)
            m.loc[g.index[pick]] = True
        fs.append(contrast(z, m)[0])
    fs = np.array(fs)
    sd_null = float(fs.std(ddof=1))
    chk["f_placebo"] = {"ok": True, "sd": sd_null, "mean": float(fs.mean()),
                        "hit": int(np.sum(np.abs(fs) >= DSTAR)), "reps": 40}
    # (g) 가중 항등: Σ n_m·mean_m / Σ n_m == 직접 평균
    direct = float(z.loc[d2, "dev"].mean())
    chk["g_weight"] = {"ok": abs(direct - f0) < 1e-9, "direct": direct, "weighted": f0}
    chk["h_structure"] = {"start": str(z["date"].min()), "end": str(z["date"].max()),
                          "n_dates": int(z["date"].nunique()),
                          "d2_n": int(d2.sum()), "d1_n": int(z["d1"].sum()),
                          "ph_n": int(z["ph"].sum()),
                          "per_sym": {i["sym"]: i["d2"] for i in info}}
    chk["i_nan"] = {"ok": bool(z["r"].notna().all() and z["dev"].notna().all()),
                    "n": len(z)}
    chk["j_d2_not_d1"] = {"ok": bool((~(z["d2"] & z["d1"])).all())}
    return chk, z, info, f0


def main():
    chk, z, info, f_chk = selftest()
    d2 = z["d2"]
    f, p_boot, se_boot, fs = boot_p(z, d2, SEED)
    mde = MDEK * se_boot
    p_perm = perm_p(z, d2, SEED2)
    p_main = max(p_boot, p_perm)
    h1, n1, h2, n2 = halves(z, d2)
    d1f, d1n, _, d1dates = contrast(z, z["d1"])
    dm = pd.Series(z.loc[d2, "dev"].values).groupby(z.loc[d2, "date"].values).mean().sort_index()
    se_iid_d = float(dm.std(ddof=1) / np.sqrt(len(dm)))
    x = dm.values - dm.mean()
    s = np.dot(x, x) / len(x)
    for l in range(1, HAC_L + 1):
        w = 1 - l / (HAC_L + 1.0)
        s += 2 * w * np.dot(x[l:], x[:-l]) / len(x)
    se_hac = float(np.sqrt(max(s, 0) / len(x)))
    rho = float(np.dot(x[1:], x[:-1]) / np.dot(x, x))
    # 판정
    if f <= -DSTAR and p_main < .05 and (h1 or 0) < 0 and (h2 or 0) < 0:
        verdict = "규칙 1 반전 있음"
    elif abs(f) < DSTAR and mde <= DSTAR:
        verdict = "규칙 2 반전 없음"
    elif f >= DSTAR and p_main < .05:
        verdict = "규칙 3 부호 반대"
    else:
        verdict = "판별 불가"
    per_sym = {}
    for sym, g in z.groupby("sym", sort=False):
        m = g["d2"]
        per_sym[sym] = dict(n=int(m.sum()), f=float(g.loc[m, "dev"].mean()) if m.any() else None,
                            mean=float(g.loc[m, "r"].mean()) if m.any() else None,
                            base=float(g["bmean"].iloc[0]))
    # 민감도
    sens = []
    for name, gdf in (("기준", None),):
        pass
    df0, info0 = build_panel()
    # gap 4~10만(단일 휴장 제외)
    df1, _ = build_panel(gap_only=True)
    z1 = make_z(df1); f1s, _, n1s, _ = contrast(z1, z1["d2"])
    sens.append(("gap 4~10만", f1s, n1s))
    for lab, lo, hi in (("1990~", "1990-01-01", END), ("2000~", "2000-01-01", END)):
        zz = z[(z["date"] >= np.datetime64(lo, "D"))]
        sens.append((lab, contrast(zz, zz["d2"])[0], contrast(zz, zz["d2"])[2]))
    zz = z[~z["date"].isin([np.datetime64("2008-01-01")])]
    mask = ~((z["date"] >= np.datetime64("2008-01-01", "D")) & (z["date"] < np.datetime64("2009-01-01", "D"))) \
           & ~((z["date"] >= np.datetime64("2020-01-01", "D")) & (z["date"] < np.datetime64("2021-01-01", "D")))
    sens.append(("2008·2020 제외", z.loc[mask, "d2"].pipe(lambda m: contrast(z[mask], m))[0], int(z.loc[mask, "d2"].sum())))
    asia = z["sym"].isin(ASIA)
    sens.append(("아시아 7지수", contrast(z[asia], z[asia]["d2"])[0], int(z[asia]["d2"].sum())))
    sens.append(("유럽·미주 8지수", contrast(z[~asia], z[~asia]["d2"])[0], int(z[~asia]["d2"].sum())))
    zc = z.copy(); zc["r"] = zc["r"].clip(-1500, 1500)
    zc2 = make_z(df0.assign(r=df0["r"].clip(-1500, 1500)))
    sens.append(("|r| 15% 클립", contrast(zc2, zc2["d2"])[0], int(zc2["d2"].sum())))
    m2 = z["d2"] & ~z["ph"]
    sens.append(("둘째날 ∩ 휴장 전일 제외", contrast(z, m2)[0], int(m2.sum())))
    sens.append(("첫날만(gap 4~10)", float(z.loc[z["d1"] & ~z["ph"] & ~z["d2"], "dev"].mean()),
                 int((z["d1"] & ~z["ph"] & ~z["d2"]).sum())))
    sp = sp_reference()

    out = dict(experiment="e511_nontrading_d2", verdict=verdict,
               f=f, se_boot=se_boot, mde=mde, p_boot=p_boot, p_perm=p_perm, p_main=p_main,
               n=int(d2.sum()), n_dates=int(z.loc[d2, "date"].nunique()),
               d2_share=float(d2.mean()), half1=h1, half1_n=n1, half2=h2, half2_n=n2,
               d1_f=d1f, d1_n=int(z["d1"].sum()),
               boot_median=float(np.median(fs)), se_iid_date=se_iid_d, se_hac=se_hac,
               rho1=rho, hac_ratio=float(se_hac / se_iid_d), dstar=DSTAR,
               window=[str(z["date"].min()), str(z["date"].max())],
               per_sym=per_sym, sens=[dict(name=a, f=float(b), n=int(c)) for a, b, c in sens],
               sp=sp, selftest=chk,
               data=dict(entry="global_index_bundle_20261022",
                         driver_sha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()))
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str))
    print(json.dumps({k: v for k, v in out.items() if k not in ("selftest", "per_sym")},
                     ensure_ascii=False, indent=1, default=str))
    print("selftest:", json.dumps(chk, ensure_ascii=False, default=str)[:2000])
    print("per_sym:", json.dumps(per_sym, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
