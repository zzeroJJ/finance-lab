"""e456 — 국제 지수의 자체 휴장 달력으로 잰 휴장 전일 효과.

prereg.md §e456_intl_local_phpre. 실행: python driver.py [selftest]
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
RAW = ROOT / "data" / "raw" / "global_index_bundle_20261022"

SYMS = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse", "hsi",
        "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]
ASIA = {"axjo", "bsesn", "hsi", "ks11", "sti", "twii", "n225"}
START = "1980-01-02"
END = "2026-10-22"
HALF = "2008-01-01"
GAP_LO, GAP_HI = 4, 10
BLOCK = 21
B = 10_000
B_PERM = 200
SEED = 456001
SEED2 = 456002
SEED3 = 456003
SEED4 = 456004
DSTAR = 8.0
MDEK = 2.8
HAC_L = 21


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def load_ph():
    """e364의 PH_PRE 마스크(미국 휴장 전일) 날짜 집합."""
    E = imp("e364d", E364 / "driver.py")
    dates, r, masks, sha = E.build()
    ph = masks["PH_PRE"]
    dn = (pd.to_datetime(dates, unit="D") if np.issubdtype(np.asarray(dates).dtype, np.integer)
          else pd.to_datetime(dates))
    return set(str(x) for x in dn[ph].date), int(ph.sum()), sha


def load_index(sym, gap_lo=GAP_LO, gap_hi=GAP_HI, single=False):
    df = pd.read_csv(RAW / f"{sym}.csv", parse_dates=["Date"])[["Date", "Close"]]
    df = df.dropna().sort_values("Date").drop_duplicates("Date")
    df = df[(df["Date"] >= START) & (df["Date"] <= END)]
    d = df["Date"].values.astype("datetime64[D]")
    c = df["Close"].values.astype(float)
    n = len(d)
    gap = np.full(n, 9999, dtype=int)
    if n > 1:
        gap[:-1] = np.diff(d).astype(int)
    r = np.full(n, np.nan)          # r[t] = 관측 t의 전일대비 로그수익 (bp)
    ok = np.zeros(n, bool)
    if n > 1:
        step = gap[:-1]
        ok[1:] = step <= gap_hi
        r[1:] = 1e4 * np.log(c[1:] / c[:-1])
        r[1:][step > gap_hi] = np.nan
    loc = np.zeros(n, bool)         # loc[t] = t 다음 폐장
    loc[:-1] = (gap[:-1] >= gap_lo) & (gap[:-1] <= gap_hi)
    if single:
        loc[:-1] |= gap[:-1] == 2
    return d, r, ok, loc


def series_block(n):
    return n


def boot_p(S, N, D_, seed, block=BLOCK, b=B, chunk=250):
    """원형 이동 블록 부트스트랩. f_b = sum(block S)/sum(block N), H0: f<=0 단측."""
    rng = np.random.default_rng(seed)
    Sd = np.concatenate([S, S])
    Nd = np.concatenate([N, N])
    CS = np.concatenate([[0.0], np.cumsum(Sd)])
    CN = np.concatenate([[0.0], np.cumsum(Nd)])
    nb = int(np.ceil(D_ / block))
    st = np.arange(block)
    fs = np.empty(b)
    done = 0
    while done < b:
        c = min(chunk, b - done)
        starts = rng.integers(0, D_, size=(c, nb))
        idx = (starts[:, :, None] + st[None, None, :]).reshape(c, -1)
        s = (CS[idx + block] - CS[idx]).sum(1)
        nn = (CN[idx + block] - CN[idx]).sum(1)
        fs[done:done + c] = s / nn
        done += c
    p = float((1 + np.sum(fs <= 0)) / (b + 1))
    return p, fs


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


def build_panel(gap_lo=GAP_LO, gap_hi=GAP_HI, single=False):
    ph_dates, ph_n, sha = load_ph()
    rows = []
    info = []
    for sym in SYMS:
        d, r, ok, loc = load_index(sym, gap_lo, gap_hi, single)
        us = np.array([str(x) in ph_dates for x in d], bool)
        yrs = (d[-1] - d[0]).astype(int) / 365.25
        clos = int(loc.sum())
        rate = clos / yrs
        for t in range(len(d)):
            if not ok[t] or np.isnan(r[t]):
                continue
            rows.append((d[t], sym, r[t], bool(loc[t]), bool(us[t])))
        info.append(dict(sym=sym, n=int(ok.sum()), start=str(d[0]), end=str(d[-1]),
                         years=round(float(yrs), 1), closures=clos,
                         closures_per_year=round(float(rate), 2),
                         valid=bool(2.0 <= rate <= 12.0)))
    df = pd.DataFrame(rows, columns=["date", "sym", "r", "loc", "us"])
    return df, info, ph_n, sha


def contrasts(df, col=None, gap_lo=GAP_LO, gap_hi=GAP_HI):
    """지수별 대조를 마스크 일수로 가중 평균한 f. BASE는 (loc|us)=False."""
    dfs = []
    for sym, g in df.groupby("sym", sort=False):
        base = g.loc[~(g["loc"] | g["us"]), "r"]
        bmean = float(base.mean())
        gg = g.assign(d=g["r"] - bmean)
        dfs.append(gg)
    z = pd.concat(dfs).reset_index(drop=True)
    out = {}
    for name, sel in (("LOC", z["loc"] & ~z["us"]),
                      ("USC", z["us"] & ~z["loc"]),
                      ("BOTH", z["loc"] & z["us"]),
                      ("USC_ALL", z["us"]),
                      ("LOC_ALL", z["loc"])):
        v = z.loc[sel, "d"]
        out[name] = dict(n=int(len(v)), f=float(v.mean()) if len(v) else None,
                         sd=float(v.std(ddof=1)) if len(v) > 1 else None,
                         n_dates=int(z.loc[sel, "date"].nunique()))
    return z, out


def date_vectors(z, sel):
    """날짜 위치별 S(합), N(건수)."""
    dates = np.sort(z["date"].unique())
    pos = np.searchsorted(dates, z["date"].values)
    D_ = len(dates)
    S = np.bincount(pos[sel.values], weights=z["d"].values[sel.values], minlength=D_)
    N = np.bincount(pos[sel.values], minlength=D_).astype(float)
    return S, N, D_, dates


def judge_group(z, sel, seed, block=BLOCK):
    S, N, D_, dates = date_vectors(z, sel)
    f = float(S.sum() / N.sum())
    p_boot, fs = boot_p(S, N, D_, seed, block)
    se = float(np.std(fs, ddof=1))
    mde = MDEK * se
    hs = np.datetime64(HALF, "D")
    m = z["date"].values[sel.values] < hs
    v = z["d"].values[sel.values]
    h1 = float(v[m].mean()) if m.any() else None
    h2 = float(v[~m].mean()) if (~m).any() else None
    if len(v) < 2:
        return dict(n=int(N.sum()), n_dates=int((N > 0).sum()), f=f, se_boot=float("nan"),
                    mde=float("nan"), p_boot=1.0, h1=h1, h2=h2, h1_n=int(m.sum()), h2_n=int((~m).sum()),
                    rho1=float("nan"), se_ratio=float("nan"), t_iid=float("nan"), fs=fs, dates=dates)
    dm = pd.Series(v).groupby(z["date"].values[sel.values]).mean().sort_index()
    dv = dm.values
    se_iid = float(dv.std(ddof=1) / np.sqrt(len(dv)))
    se_h = hac_se(dv)
    return dict(n=int(N.sum()), n_dates=int((N > 0).sum()), f=f, se_boot=se, mde=mde,
                p_boot=p_boot, h1=h1, h2=h2, h1_n=int(m.sum()), h2_n=int((~m).sum()),
                rho1=rho1(dv), se_ratio=float(se_h / se_iid),
                t_iid=float(f / (np.std(v, ddof=1) / np.sqrt(len(v)))), fs=fs, dates=dates)


def perm_p(z, sel_mask, n_sel, seed):
    """지수별로 같은 일수만큼 무작위 날짜를 뽑는 위약."""
    rng = np.random.default_rng(seed)
    per = []
    for sym, g in z.groupby("sym", sort=False):
        k = int(sel_mask.loc[g.index].sum())
        if k == 0:
            continue
        per.append((g.index.values, g["d"].values, k))
    hit = 0
    obs = abs(float(z.loc[sel_mask, "d"].mean()))
    for _ in range(B_PERM):
        tot = 0.0
        cnt = 0
        for idxs, dv, k in per:
            pick = rng.choice(len(idxs), size=k, replace=False)
            tot += dv[pick].sum()
            cnt += k
        if cnt == 0:
            continue
        if abs(tot / cnt) >= obs:
            hit += 1
    return float((1 + hit) / (B_PERM + 1))


def selftest(gap_lo=GAP_LO, gap_hi=GAP_HI, quiet=False):
    chk = {}
    df, info, ph_n, sha = build_panel(gap_lo, gap_hi)
    chk["a_ph_n"] = {"ok": ph_n == 575, "n": ph_n}
    z, out = contrasts(df, "loc", gap_lo, gap_hi)
    # (b) 무리 분할 합 = 유효 관측
    tot = out["LOC"]["n"] + out["USC"]["n"] + out["BOTH"]["n"]
    base = None
    base = int((~(z["loc"] | z["us"])).sum())
    chk["b_partition"] = {"ok": tot + base == len(z), "parts": tot, "base": base, "all": len(z)}
    # (c) 폐장 검출률
    bad = [i["sym"] for i in info if not i["valid"]]
    chk["c_closures"] = {"ok": len(bad) == 0, "bad": bad,
                         "rates": {i["sym"]: i["closures_per_year"] for i in info}}
    df2 = df[~df["sym"].isin(bad)].copy()
    z, out = contrasts(df2)
    sel_loc = z["loc"] & ~z["us"]
    st = judge_group(z, sel_loc, SEED)
    # (d) 주입
    zz = z.copy()
    zz.loc[sel_loc, "d"] = zz.loc[sel_loc, "d"] + DSTAR
    st_inj = judge_group(zz, sel_loc, SEED3)
    p_inj = st_inj["p_boot"]
    chk["d_inject"] = {"ok": p_inj < .05, "p": round(p_inj, 4), "f": round(st_inj["f"], 3)}
    # (e) 위약
    p_perm = perm_p(z, sel_loc, int(sel_loc.sum()), SEED2)
    chk["e_perm"] = {"ok": True, "p_perm": round(p_perm, 3)}
    # (f) 시드 교체
    p2 = judge_group(z, sel_loc, SEED4)["p_boot"]
    chk["f_seed"] = {"ok": (p2 < .05) == (st["p_boot"] < .05), "p": p2}
    # (g) 재실행
    st_again = judge_group(z, sel_loc, SEED)
    chk["g_det"] = {"ok": abs(st_again["f"] - st["f"]) < 1e-9, "f": st_again["f"]}
    ok = all(v["ok"] for v in chk.values())
    if not quiet:
        print(json.dumps(chk, ensure_ascii=False, indent=1, default=str))
    return ok, chk


def main():
    ok, chk = selftest(quiet=True)
    df, info, ph_n, sha = build_panel()
    bad = [i["sym"] for i in info if not i["valid"]]
    df2 = df[~df["sym"].isin(bad)].copy()
    z, out = contrasts(df2)
    sel_loc = z["loc"] & ~z["us"]
    sel_usc = z["us"] & ~z["loc"]
    res = {}
    res["LOC"] = judge_group(z, sel_loc, SEED)
    res["USC"] = judge_group(z, sel_usc, SEED + 1)
    p_perm = perm_p(z, sel_loc, int(sel_loc.sum()), SEED2)
    res["LOC"]["p_perm"] = p_perm
    res["LOC"]["p_main"] = max(res["LOC"]["p_boot"], p_perm)
    p_perm_u = perm_p(z, sel_usc, int(sel_usc.sum()), SEED2 + 1)
    res["USC"]["p_perm"] = p_perm_u
    res["USC"]["p_main"] = max(res["USC"]["p_boot"], p_perm_u)
    # Holm m=2
    ps = [res["LOC"]["p_main"], res["USC"]["p_main"]]
    order = np.argsort(ps)
    adj = np.empty(2)
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, (2 - rank) * ps[i])
        adj[i] = min(1.0, run)
    res["LOC"]["p_holm"] = float(adj[0])
    res["USC"]["p_holm"] = float(adj[1])

    # US 달력 전체 PH 재현(e334 PH_INTL 대조): BOTH 포함
    z_all = z
    base_all = float(z_all.loc[~(z_all["loc"] | z_all["us"]), "r"].mean()) if False else None
    f_us_all = float(z_all.loc[z_all["us"], "d"].mean())

    # 판정
    locv = res["LOC"]
    if locv["f"] >= DSTAR and locv["p_holm"] < .05 and (locv["h1"] or 0) >= 0 and (locv["h2"] or 0) >= 0:
        judge = "있음"
    elif locv["f"] < DSTAR and locv["mde"] <= DSTAR:
        judge = "없음"
    else:
        judge = "판별 불가"

    out = dict(
        exp="e456_intl_local_phpre",
        title="국제 지수의 자체 휴장 달력으로 잰 휴장 전일 효과",
        sample=dict(start=START, end=END, indices=len(info) - len(bad), excluded=bad),
        dstar=DSTAR, block=BLOCK, B=B, seeds=[SEED, SEED2, SEED3, SEED4],
        ph_n=ph_n, judge=judge,
        LOC={k: v for k, v in res["LOC"].items() if k not in ("fs", "dates")},
        USC={k: v for k, v in res["USC"].items() if k not in ("fs", "dates")},
        us_calendar_all_ph_f=f_us_all,
        groups=out, info=info, selftest=chk,
        selftest_ok=bool(ok),
        code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    )
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str))
    print(json.dumps({k: out[k] for k in ("judge", "LOC", "USC", "us_calendar_all_ph_f", "selftest_ok")},
                     ensure_ascii=False, indent=1, default=str))


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "selftest":
        selftest()
    else:
        main()
