"""e491 — A9 마스크 6개가 S&P 이전 시대(1885~1927 다우)에서도 프리미엄을 내는가.

주 통계량 f = 10000 * [평균(r | 유니온) - 평균(r | 비유니온)], bp/일.
r = 다우 일별 로그수익(가격지수, 배당 없음), bp.
유니온 = TOM, SANTA, T7, WOM1xDOWF, WOM1xDOWW, WOM5xDOWW (PH_PRE·FOMC·REBOUND 제외).
사용: python driver.py [power|main|sens|selftest]
power 모드는 SD·SE·MDE와 일수만 출력한다(주 통계량 점값 없음).
"""
import sys, json, hashlib
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
DJ = Path.home() / "e111d" / "dja.csv"

START, END = "1885-05-02", "1927-12-31"
SPLIT = "1907-01-01"
GAPMAX = 10          # 달력일 간격이 이보다 크면 그 수익률은 결측(1914년 폐장 등)
RCLIP = 2500.0       # |r| > 25% 는 결측
BLOCK = 21
B = 2000
K_MDE = 2.8
SEED_B, SEED_P, SEED_S, SEED_T = 491001, 491002, 491003, 491004
NAMES = ["TOM", "SANTA", "T7", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW"]
DESC = ["PH_PRE", "REBOUND"]

# δ* 는 검정력 점검(SE·MDE만) 뒤 아래 값을 잠근다.
DELTA = 7.00          # bp/일, 검정력 점검(MDE 6.2401) 뒤 잠금. prereg.md e491 §3


def load_dj():
    df = pd.read_csv(DJ, skiprows=5, header=None, names=["d", "v"])
    df["d"] = pd.to_datetime(df["d"], format="%m/%d/%Y")
    df = df.dropna(subset=["v"]).sort_values("d").drop_duplicates("d").reset_index(drop=True)
    dt = df["d"].values.astype("datetime64[D]").astype("int64")
    c = df["v"].values.astype(float)
    r = np.full(len(c), np.nan)
    r[1:] = 1e4 * np.diff(np.log(c))
    gap = np.r_[9999, np.diff(dt)]
    r[gap > GAPMAX] = np.nan
    r[np.abs(r) > RCLIP] = np.nan
    sha = hashlib.sha256(DJ.read_bytes()).hexdigest()
    return dt, r, sha


def masks(dt, r):
    x = dt.astype("datetime64[D]")
    mon = x.astype("datetime64[M]")
    mo = mon.astype("int64") % 12 + 1
    dom = (x - mon).astype("int64") + 1
    dow = (dt + 3) % 7                       # 0=월
    wom = np.minimum((dom - 1) // 7 + 1, 5)
    out = {}
    out["T7"] = (mo == 7) & (dom <= 5)
    out["SANTA"] = ((mo == 12) & (dom >= 24)) | ((mo == 1) & (dom <= 2))
    last = np.zeros(len(dt), bool)
    for y in np.unique(x.astype("datetime64[Y]")):
        sel = x.astype("datetime64[Y]") == y
        for m in np.unique(mo[sel]):
            ii = np.where(sel & (mo == m))[0]
            last[ii[-1]] = True
    out["TOM"] = last | (dom <= 3)
    out["WOM1xDOWF"] = (wom == 1) & (dow == 4)
    out["WOM1xDOWW"] = (wom == 1) & (dow == 2)
    out["WOM5xDOWW"] = (wom == 5) & (dow == 2)
    sd = pd.Series(r).rolling(60, min_periods=40).std().values
    out["REBOUND"] = np.r_[False, r[:-1] < -4 * sd[:-1]]
    gap = np.r_[9999, np.diff(dt)]
    out["PH_PRE"] = np.r_[False, gap[1:] >= 4]
    return out


def build():
    dt, r, sha = load_dj()
    lo = int(np.datetime64(START, "D").astype("int64"))
    hi = int(np.datetime64(END, "D").astype("int64"))
    sel = (dt >= lo) & (dt <= hi)
    dt, r = dt[sel], r[sel]
    m = masks(dt, r)
    m = {k: v & np.isfinite(r) for k, v in m.items()}
    U = np.zeros(len(dt), bool)
    for k in NAMES:
        U |= m[k]
    return dict(dt=dt, r=r, m=m, U=U, sha=sha)


def f_stat(r, U):
    ok = np.isfinite(r)
    a, b = U & ok, (~U) & ok
    if a.sum() < 2 or b.sum() < 2:
        return np.nan
    return float(r[a].mean() - r[b].mean())


def boot(dat, U=None, Bn=B, seed=SEED_B, block=BLOCK):
    r = dat["r"]
    U = dat["U"] if U is None else U
    rng = np.random.default_rng(seed)
    n = len(r)
    nb = int(np.ceil(n / block))
    out = np.empty(Bn)
    for i in range(Bn):
        st = rng.integers(0, n, nb)
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out[i] = f_stat(r[ii], U[ii])
    return out


def p_boot(draws):
    """f* 분포가 0을 어디에 두는지로 내는 양측 p (e490과 같은 규약)."""
    d = draws[np.isfinite(draws)]
    return float(min(1.0, 2.0 * min(np.mean(d <= 0.0), np.mean(d >= 0.0))))


def p_null(dat, U=None, Bn=B, seed=SEED_P):
    r = dat["r"]
    U = dat["U"] if U is None else U
    k = int(U.sum())
    rng = np.random.default_rng(seed)
    n = len(r)
    out = np.empty(Bn)
    for i in range(Bn):
        ai = np.zeros(n, bool)
        ai[rng.choice(n, k, replace=False)] = True
        out[i] = f_stat(r, ai)
    return out


def p_two_from_null(draws, f):
    d = draws[np.isfinite(draws)]
    return float(min(1.0, 2.0 * min(np.mean(d <= f), np.mean(d >= f))))


def halves(dat, U=None, split=SPLIT):
    r = dat["r"]
    U = dat["U"] if U is None else U
    sp = int(np.datetime64(split, "D").astype("int64"))
    a, b = dat["dt"] < sp, dat["dt"] >= sp
    return f_stat(r[a], U[a]), f_stat(r[b], U[b]), int(a.sum()), int(b.sum())


def holm(ps):
    ps = np.asarray(ps, float)
    idx = np.argsort(ps)
    m = len(ps)
    adj = np.empty(m)
    run = 0.0
    for rank, i in enumerate(idx):
        val = min(1.0, (m - rank) * ps[i])
        run = max(run, val)
        adj[i] = run
    return adj


def power():
    dat = build()
    r, U = dat["r"], dat["U"]
    ok = np.isfinite(r)
    n1, n0 = int((U & ok).sum()), int((~U & ok).sum())
    sd1, sd0 = float(np.nanstd(r[U & ok], ddof=1)), float(np.nanstd(r[~U & ok], ddof=1))
    se = float(np.sqrt(sd1**2 / n1 + sd0**2 / n0))
    out = dict(n_obs=int(ok.sum()), n_mask=n1, n_non=n0, w_mask=round(100 * n1 / ok.sum(), 3),
               sd_mask=round(sd1, 3), sd_non=round(sd0, 3), se=round(se, 4),
               mde=round(K_MDE * se, 4))
    per = {k: int(v.sum()) for k, v in dat["m"].items()}
    print(json.dumps(dict(power=out, mask_days=per), indent=1))
    return out


def main(delta=None):
    dat = build()
    f = f_stat(dat["r"], dat["U"])
    bd = boot(dat)
    nd = p_null(dat)
    pb = p_boot(bd)
    pn = p_two_from_null(nd, f)
    se = float(np.nanstd(bd, ddof=1))
    h1, h2, n1, n2 = halves(dat)
    per = {}
    for k in NAMES:
        fk = f_stat(dat["r"], dat["m"][k])
        bk = boot(dat, U=dat["m"][k])
        nk = p_null(dat, U=dat["m"][k])
        per[k] = dict(n=int(dat["m"][k].sum()), f=round(fk, 4),
                      p_boot=round(p_boot(bk), 4),
                      p_null=round(p_two_from_null(nk, fk), 4),
                      mde=round(K_MDE * float(np.nanstd(bk, ddof=1)), 4))
    for k in DESC:
        fk = f_stat(dat["r"], dat["m"][k])
        per[k] = dict(n=int(dat["m"][k].sum()), f=round(fk, 4), desc=True)
    rows = [(k, per[k]["p_boot"], per[k]["p_null"]) for k in NAMES]
    pm = [max(a, b) for _, a, b in rows]
    adj = holm(pm)
    for (k, _, _), h in zip(rows, adj):
        per[k]["p_main"] = round(float(max(per[k]["p_boot"], per[k]["p_null"])), 4)
        per[k]["p_holm"] = round(float(h), 4)
    out = dict(f=round(f, 4), p_boot=round(pb, 4), p_null=round(pn, 4),
               p_main=round(max(pb, pn), 4), se=round(se, 4), mde=round(K_MDE * se, 4),
               half1=round(h1, 4), half2=round(h2, 4), n_half1=n1, n_half2=n2,
               n_obs=int(np.isfinite(dat["r"]).sum()), n_mask=int(dat["U"].sum()),
               w_mask=round(100 * dat["U"].sum() / np.isfinite(dat["r"]).sum(), 3),
               mean_mask=round(float(dat["r"][dat["U"]].mean()), 4),
               mean_non=round(float(dat["r"][~dat["U"] & np.isfinite(dat["r"])].mean()), 4),
               boot_med=round(float(np.nanmedian(bd)), 4), delta=delta, per=per,
               dj_sha256=dat["sha"],
               dates=[str(dat["dt"][0].astype("datetime64[D]")), str(dat["dt"][-1].astype("datetime64[D]"))])
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def sens():
    dat = build()
    res = {}
    variants = {
        "block63": dict(block=63),
        "clip1500": None,
        "noT7": dict(drop=["T7"]),
        "noWOM": dict(drop=["WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW"]),
        "noTOM": dict(drop=["TOM"]),
        "split1914": None,
    }
    for name, kw in variants.items():
        d2 = dict(dat)
        if name == "clip1500":
            r = dat["r"].copy()
            r[np.abs(r) > 1500] = np.nan
            d2["r"] = r
        if kw and kw.get("drop"):
            U = np.zeros(len(dat["r"]), bool)
            for k in NAMES:
                if k not in kw["drop"]:
                    U |= dat["m"][k]
            d2["U"] = U
        f = f_stat(d2["r"], d2["U"])
        bd = boot(d2, block=(kw or {}).get("block", BLOCK))
        nd = p_null(d2)
        h1, h2, _, _ = halves(d2, split="1914-01-01" if name == "split1914" else SPLIT)
        res[name] = dict(f=round(f, 4), p_boot=round(p_boot(bd), 4),
                         p_null=round(p_two_from_null(nd, f), 4),
                         se=round(float(np.nanstd(bd, ddof=1)), 4),
                         half1=round(h1, 4), half2=round(h2, 4),
                         n_mask=int(d2["U"].sum()))
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def selftest():
    dat = build()
    r, U = dat["r"], dat["U"]
    ok = np.isfinite(r)
    out = {}
    # (a) 유니온 회계
    manual = np.zeros(len(r), bool)
    for k in NAMES:
        manual |= dat["m"][k]
    out["a_union_identical"] = bool(np.array_equal(manual, U))
    out["a_counts"] = dict(union=int(U.sum()), sum_masks=int(sum(dat["m"][k].sum() for k in NAMES)))
    # (b) 독립 재계산(파이썬 루프)
    a = [r[i] for i in range(len(r)) if U[i] and ok[i]]
    b = [r[i] for i in range(len(r)) if (not U[i]) and ok[i]]
    f_loop = float(np.mean(a) - np.mean(b))
    out["b_f_loop"] = f_loop
    out["b_f_vec"] = f_stat(r, U)
    out["b_diff"] = abs(f_loop - f_stat(r, U))
    # (c) 주입
    r2 = r.copy()
    r2[U & ok] += 30.0
    out["c_inject_delta"] = round(f_stat(r2, U) - f_stat(r, U), 4)
    r3 = r.copy()
    out["c_noinject_delta"] = round(f_stat(r3, U) - f_stat(r, U), 4)
    # (d) 부호 반전
    out["d_flip_sum"] = round(f_stat(-r, U) + f_stat(r, U), 12)
    # (e) 두 집단 분할 합 = 전체
    out["e_split_sum"] = int((U & ok).sum() + (~U & ok).sum()) == int(ok.sum())
    # (f) 위약 오검출 40회(같은 수 라벨 무작위)
    rng = np.random.default_rng(SEED_T)
    k = int(U.sum())
    hits = 0
    for i in range(40):
        ai = np.zeros(len(r), bool)
        ai[rng.choice(len(r), k, replace=False)] = True
        bd = boot(dat, U=ai, Bn=400, seed=SEED_T + 1 + i)
        fi = f_stat(r, ai)
        if p_boot(bd) < 0.05:
            hits += 1
    out["f_false_pos"] = dict(hits=hits, of=40, rate=hits / 40)
    # (g) 부트스트랩 중앙값
    bd = boot(dat)
    out["g_boot_med"] = round(float(np.nanmedian(bd)), 4)
    out["g_f"] = round(f_stat(r, U), 4)
    out["g_gap"] = round(abs(float(np.nanmedian(bd)) - f_stat(r, U)), 4)
    # (h) 날짜 단조
    out["h_monotone"] = bool(np.all(np.diff(dat["dt"]) > 0))
    out["h_first"] = str(dat["dt"][0].astype("datetime64[D]"))
    out["h_last"] = str(dat["dt"][-1].astype("datetime64[D]"))
    out["h_nan_obs"] = int((~ok).sum())
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "power"
    if mode == "power":
        power()
    elif mode == "main":
        main(delta=DELTA)
    elif mode == "sens":
        sens()
    elif mode == "selftest":
        selftest()
