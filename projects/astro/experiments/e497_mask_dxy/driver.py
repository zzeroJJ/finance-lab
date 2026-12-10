"""e497 — A9 마스크일 프리미엄의 통화 다리: 달러지수(DXY)가 마스크일에 움직이는가.

주 통계량 f = mean(y | 마스크일) - mean(y | 비마스크일), y = DXY 일별 로그수익(bp).
마스크 = A9 6마스크 유니온(T7·TOM·SANTA·WOM1xDOWF·WOM1xDOWW·WOM5xDOWW), S&P 거래일 달력.
판정은 양측(|f|). 자료 dxy_yahoo_1d(1971-01-04~), 창 끝 2026-10-22.

사용: python driver.py [power|main|sens|permask|selftest]
power 모드는 SD·SE·MDE·일수만 출력한다(주 통계량 점값 없음).
"""
import sys, json, importlib.util, hashlib
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
E458 = D.parent / "e458_phpre_book_marginal"
RAW = D.parents[3] / "data" / "raw"
START = "1971-01-04"
END = "2026-10-22"
SPLIT = "1998-01-02"
NAMES6 = ["T7", "TOM", "SANTA", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW"]
DELTA = 3.00          # 검정력 점검(MDE 2.8340 <= 3.00) 뒤 잠금
SEED_B, SEED_P, SEED_S = 497001, 497002, 497003
B = 2000
BLOCK = 21
K_MDE = 2.8


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e458d", E458 / "driver.py")


def build():
    dates, _r, m, _rf, sha_sp, _miss = E.build()
    f = RAW / "dxy_yahoo_1d.csv"
    raw = pd.read_csv(f, parse_dates=["date"]).sort_values("date")
    dxd = raw["date"].values.astype("datetime64[D]").astype("int64")
    dxc = raw["close"].values.astype(float)
    v = np.full(len(dates), np.nan)
    pos = np.searchsorted(dxd, dates)
    posc = np.minimum(pos, len(dxd) - 1)
    have = (pos < len(dxd)) & (dxd[posc] == dates)
    v[have] = dxc[posc[have]]
    y = np.full(len(dates), np.nan)
    ok = np.isfinite(v[1:]) & np.isfinite(v[:-1])
    y[1:][ok] = np.log(v[1:][ok] / v[:-1][ok]) * 1e4
    U = np.zeros(len(dates), bool)
    for k in NAMES6:
        U |= m[k]
    lo = int(np.datetime64(START, "D").astype(int))
    hi = int(np.datetime64(END, "D").astype(int))
    win = (dates >= lo) & (dates <= hi)
    keep = np.isfinite(y) & win
    return dict(dates=dates[keep], y=y[keep], U=U[keep],
                n_cal=int(len(dates)), donly=int(win.sum()),
                mask_cal=int(U.sum()), mask_win=int((U & win).sum()),
                mask_miss=int((U & win & ~np.isfinite(y)).sum()),
                dxy_miss=int((~np.isfinite(v)).sum()),
                dx_end=str(raw["date"].iloc[-1].date()),
                dx_rows=int(len(raw)), sha_sp=sha_sp,
                sha_dx=hashlib.sha256(f.read_bytes()).hexdigest())


def fstat(y, U):
    return float(y[U].mean() - y[~U].mean())


def idx_blocks(rng, n, block=BLOCK, b=B):
    nb = int(np.ceil(n / block))
    out = []
    for _ in range(b):
        st = rng.integers(0, n - block + 1, nb)
        out.append(np.concatenate([np.arange(s, s + block) for s in st])[:n])
    return out


def boot(F, seed=SEED_B, block=BLOCK, b=B):
    y, U, n = F["y"], F["U"], len(F["y"])
    rng = np.random.default_rng(seed)
    fs = np.array([fstat(y[i], U[i]) for i in idx_blocks(rng, n, block, b)])
    return fs


def null_shift(F, seed=SEED_P, b=B, block=BLOCK):
    """마스크를 원형 이동한 귀무 분포(달력 구조 보존, 수익 정렬 파괴)."""
    y, U, n = F["y"], F["U"], len(F["y"])
    rng = np.random.default_rng(seed)
    ks = rng.integers(1, n, b)
    return np.array([fstat(y, np.roll(U, int(k))) for k in ks])


def power(F):
    y, U = F["y"], F["U"]
    se_iid = float(np.sqrt(y[U].var(ddof=1) / U.sum() + y[~U].var(ddof=1) / (~U).sum()))
    fs = boot(F, b=200)
    se = float(np.nanstd(fs, ddof=1))
    return dict(sd_mask=float(y[U].std(ddof=1)), sd_non=float(y[~U].std(ddof=1)),
                se_iid=se_iid, se_block=se, mde=K_MDE * se,
                n=int(len(y)), mask=int(U.sum()), mask_share=float(U.mean()),
                donly=F["donly"], mask_win=F["mask_win"], mask_miss=F["mask_miss"],
                dxy_miss=F["dxy_miss"], dxy_end=F["dx_end"], dxy_rows=F["dx_rows"])


def main():
    F = build()
    y, U, ds = F["y"], F["U"], F["dates"]
    n = len(y)
    f = fstat(y, U)
    fs = boot(F)
    se = float(np.nanstd(fs, ddof=1))
    lo_ = float(np.mean(fs <= 0))
    hi_ = float(np.mean(fs >= 0))
    p_boot = float(min(1.0, 2 * min(lo_, hi_)))
    ns = null_shift(F)
    p_null = float(np.mean(np.abs(ns) >= abs(f)))
    p_main = max(p_boot, p_null)

    split = int(np.datetime64(SPLIT, "D").astype(int))
    h1 = U & (ds < split)
    h2 = U & (ds >= split)
    f_h1 = float(y[h1].mean() - y[~U & (ds < split)].mean())
    f_h2 = float(y[h2].mean() - y[~U & (ds >= split)].mean())

    out = dict(experiment="e497_mask_dxy", start=START, end=END, split=SPLIT,
               n=n, mask=int(U.sum()), mask_share=float(U.mean()),
               mask_miss=F["mask_miss"], dxy_miss=F["dxy_miss"],
               dxy_end=F["dx_end"], dxy_rows=F["dx_rows"],
               mean_mask=float(y[U].mean()), mean_non=float(y[~U].mean()),
               f=f, se=se, se_iid=float(np.sqrt(y[U].var(ddof=1) / U.sum() + y[~U].var(ddof=1) / (~U).sum())),
               mde=K_MDE * se, p_boot=p_boot, p_null=p_null, p_main=p_main,
               boot_lo=float(np.quantile(fs, .025)), boot_hi=float(np.quantile(fs, .975)),
               f_h1=f_h1, n_h1=int(h1.sum()), f_h2=f_h2, n_h2=int(h2.sum()),
               delta_star=DELTA, sha_sp=F["sha_sp"], sha_dx=F["sha_dx"])
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out


def selftest(F=None):
    F = F or build()
    y, U, ds = F["y"], F["U"], F["dates"]
    st = {}
    st["(a) mask in use / in window / missing"] = [int(U.sum()), F["mask_win"], F["mask_miss"]]
    # (b) 주입 회수
    d = 3.0
    y2 = np.where(U, y + d, y)
    st["(b) inject 3.0 recovered"] = fstat(y2, U) - fstat(y, U)
    # (c) 부호 반전
    st["(c) sign flip"] = fstat(-y, U) + fstat(y, U)
    # (d) 반쪽 일수 합
    split = int(np.datetime64(SPLIT, "D").astype(int))
    st["(d) split days"] = [int((U & (ds < split)).sum()) + int((U & (ds >= split)).sum()), int(U.sum())]
    # (e) 독립 재계산(인덱스 루프)
    s1 = c1 = s0 = c0 = 0.0
    for i2 in range(len(y)):
        if U[i2]:
            s1 += y[i2]; c1 += 1
        else:
            s0 += y[i2]; c0 += 1
    st["(e) independent f diff"] = abs((s1 / c1 - s0 / c0) - fstat(y, U))
    # (f) 귀무 마스크 점검
    ns = null_shift(F, b=200)
    st["(f) null mean/sd"] = [float(ns.mean()), float(ns.std(ddof=1))]
    # (g) 부트스트랩 중앙값이 점값 근처인가
    fs = boot(F, b=400)
    st["(g) boot median - f"] = float(np.median(fs) - fstat(y, U))
    # (h) 날짜 단조·중복·결측률
    st["(h) monotone, dup, miss_rate"] = [bool(np.all(np.diff(ds) > 0)), int(len(np.unique(ds)) != len(ds)),
                                           round(float(1 - len(ds) / F["donly"]), 5)]
    return st


def _quick(F, **kw):
    fs = boot(F, b=400, **kw)
    return fstat(F["y"], F["U"]), float(np.nanstd(fs, ddof=1))


def sens():
    F = build()
    out = {"base": _quick(F)}
    out["block63"] = _quick(F, block=63)
    F2 = build()
    keep = F2["dates"] >= int(np.datetime64("1990-01-01", "D").astype(int))
    F2 = {k: (F2[k][keep] if k in ("dates", "y", "U") else F2[k]) for k in F2}
    out["since1990"] = _quick(F2)
    keep2 = (F["dates"] < int(np.datetime64("2000-01-01", "D").astype(int)))
    F3 = {k: (F[k][keep2] if k in ("dates", "y", "U") else F[k]) for k in F}
    out["pre2000"] = _quick(F3)
    keep3 = ~keep2
    F4 = {k: (F[k][keep3] if k in ("dates", "y", "U") else F[k]) for k in F}
    out["since2000"] = _quick(F4)
    excl = np.zeros(len(F["dates"]), bool)
    for a, z in (("1985-09-01", "1985-09-30"), ("1987-10-01", "1987-10-31"),
                 ("2008-09-01", "2009-06-30"), ("2020-03-01", "2020-04-30")):
        excl |= (F["dates"] >= int(np.datetime64(a, "D").astype(int))) & \
                (F["dates"] <= int(np.datetime64(z, "D").astype(int)))
    keep4 = ~excl
    F5 = {k: (F[k][keep4] if k in ("dates", "y", "U") else F[k]) for k in F}
    out["crisis_out"] = _quick(F5)
    return out


def permask():
    dates, _r, m, _rf, _sha, _miss = E.build()
    F = build()
    idx = np.searchsorted(dates.astype("datetime64[D]"), F["dates"].astype("datetime64[D]"))
    rows = {}
    for name in NAMES6:
        F2 = dict(F)
        F2["U"] = m[name][idx]
        f, se = _quick(F2)
        rows[name] = dict(f=f, se=se, n=int(F2["U"].sum()))
    return rows


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "power":
        F0 = build()
        print(json.dumps(dict(power(F0), **{k: F0[k] for k in
              ("donly", "mask_win", "mask_miss", "mask_cal")}), ensure_ascii=False, indent=1))
    elif mode == "main":
        main()
    elif mode == "sens":
        print(json.dumps(sens(), ensure_ascii=False, indent=1))
    elif mode == "permask":
        print(json.dumps(permask(), ensure_ascii=False, indent=1))
    elif mode == "selftest":
        print(json.dumps(selftest(), ensure_ascii=False, indent=1))
    elif mode == "ctx":
        dates, r, m, _rf, sha, _miss = E.build()
        print(json.dumps({"date_range": [str(dates.astype('datetime64[D]')[0]), str(dates.astype('datetime64[D]')[-1])]}, ensure_ascii=False))
    else:
        raise SystemExit(f"unknown mode {mode}")
