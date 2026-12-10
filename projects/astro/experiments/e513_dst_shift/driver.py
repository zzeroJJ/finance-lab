"""e513 — 서머타임 전환 직후 첫 거래일 수익이 같은 요일의 다른 날보다 낮은가.

효과 단위 U20 새 표본: e123(Kamstra-Kramer-Levi 서머타임 주말)을 표본 밖에서 다시 잰다.
새 표본 = S&P500 일별 1967-04-25~2026-10-22 (미국 연방 표준시각이 시작된 1967-04-30
전환부터). e123의 창과 겹치는 부분이 있으므로 PASS는 열지 않는다.

주 통계량 f = mean(y | 전환 직후 첫 거래일) − mean(y | 같은 요일의 다른 날), bp/일.
  y = 1e4·ln(C_t/C_{t-1}), 관측일 간격 10일 초과·|y|>25%는 결측.
  마스크는 달력(미국 서머타임 전환일)만으로 정해진다. 수익은 마스크 정의에 안 들어간다.

사전등록: projects/astro/prereg.md §e513_dst_shift.
사용: python3 driver.py [power|main|sens|selftest]
power 모드는 SD·SE·MDE와 개수만 출력한다(주 통계량 점값 없음).
"""
import sys, json
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
SP = ROOT / "data" / "raw" / "sp500_yahoo_1d_20261022.csv"
BUNDLE = ROOT / "data" / "raw" / "global_index_bundle_20261022"

START, END = "1967-04-25", "2026-10-22"
SPLIT = "1997-01-01"
GAPMAX = 10
RCLIP = 2500.0
BLOCKD = 21
B = 2000
NPL = 2000
K_MDE = 2.8
SEED_B, SEED_P, SEED_S = 513001, 513002, 513003

# δ* 는 검정력 점검(SD·SE·MDE만) 뒤 잠근다. prereg.md e513 §3.
DELTA = -30.00  # 검정력 점검 뒤 잠금(부호 없는 크기 30.00). main은 |f|로 판정한다

SYMS15 = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse", "hsi",
          "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]


# ---------- 미국 서머타임 전환일 ----------
def _nth_sun(year, month, n):
    """n번째 일요일(그 달)."""
    first = pd.Timestamp(year=year, month=month, day=1)
    off = (6 - first.dayofweek) % 7
    return first + pd.Timedelta(days=off + 7 * (n - 1))


def _last_sun(year, month):
    nxt = pd.Timestamp(year=year + (month == 12), month=(month % 12) + 1, day=1)
    last = nxt - pd.Timedelta(days=1)
    return last - pd.Timedelta(days=(last.dayofweek - 6) % 7)


def dst_transitions(y0=1967, y1=2026):
    """(일요일 전환일, 'spring'|'fall') 목록. 1974·1975는 에너지 위기 특례."""
    out = []
    for y in range(y0, y1 + 1):
        if y == 1974:
            sp, fa = pd.Timestamp(y, 1, 6), pd.Timestamp(y, 10, 27)
        elif y == 1975:
            sp, fa = pd.Timestamp(y, 2, 23), pd.Timestamp(y, 10, 26)
        elif y <= 1986:
            sp, fa = _last_sun(y, 4), _last_sun(y, 10)
        elif y <= 2006:
            sp, fa = _nth_sun(y, 4, 1), _last_sun(y, 10)
        else:
            sp, fa = _nth_sun(y, 3, 2), _nth_sun(y, 11, 1)
        out.append((sp, "spring"))
        out.append((fa, "fall"))
    return out


def sp_series(start=START, end=END):
    df = pd.read_csv(SP, parse_dates=["Date"])[["Date", "Close"]]
    df = df.dropna().sort_values("Date").drop_duplicates("Date")
    d = df["Date"].values.astype("datetime64[D]")
    c = df["Close"].values.astype(float)
    r = np.full(len(d), np.nan)
    step = np.r_[9999, np.diff(d).astype(int)]
    r[1:] = 1e4 * np.log(c[1:] / c[:-1])
    r[step > GAPMAX] = np.nan
    r[np.abs(r) > RCLIP] = np.nan
    ok = (d >= np.datetime64(start)) & (d <= np.datetime64(end)) & np.isfinite(r)
    return d[ok], r[ok]


def build_mask(days, y0=1967, y1=2026):
    """전환일 직후 첫 거래일을 1로. (mask, meta)"""
    mask = np.zeros(len(days), dtype=bool)
    tr = []
    for t, kind in dst_transitions(y0, y1):
        pos = np.searchsorted(days, np.datetime64(t.date()), side="right")
        if pos >= len(days):
            continue
        if (days[pos] - np.datetime64(t.date())) > np.timedelta64(5, "D"):
            continue
        mask[pos] = True
        tr.append((str(t.date()), kind, str(days[pos]), int(days[pos].astype("int64"))))
    return mask, tr


def fraw(y, m, b):
    a, c = y[m], y[b]
    if len(a) < 2 or len(c) < 2:
        return np.nan
    return float(a.mean() - c.mean())


def block_weights(days, seed=SEED_B, n=B):
    t0 = days[0].astype("int64")
    blk = (days.astype("int64") - t0) // BLOCKD
    _, blk = np.unique(blk, return_inverse=True)
    nb = int(blk.max()) + 1
    parts = [np.where(blk == i)[0] for i in range(nb)]
    rng = np.random.default_rng(seed)
    W = np.zeros((n, len(days)))
    for i in range(n):
        pick = rng.integers(0, nb, nb)
        idx = np.concatenate([parts[p] for p in pick])
        W[i, idx] += 1.0
    return W


def f_weighted(y, m, b, W):
    ym = np.where(m, y, 0.0)
    yb = np.where(b, y, 0.0)
    ok = np.isfinite(y)
    n1 = W @ (m & ok).astype(float)
    n0 = W @ (b & ok).astype(float)
    s1 = W @ np.where(ok, ym, 0.0)
    s0 = W @ np.where(ok, yb, 0.0)
    with np.errstate(invalid="ignore", divide="ignore"):
        v = s1 / n1 - s0 / n0
    v[(n1 < 2) | (n0 < 2)] = np.nan
    return v


def boot_se(y, m, b, W):
    v = f_weighted(y, m, b, W)
    v = v[np.isfinite(v)]
    return float(np.std(v, ddof=1)), v


def placebos(y, m, b, seed=SEED_P, n=NPL):
    """같은 요일의 비마스크 날에서 마스크와 같은 수만큼 무작위로 뽑은 f 분포."""
    rng = np.random.default_rng(seed)
    k = int(m.sum())
    pool = np.where(b)[0]
    out = np.empty(n)
    mm = np.zeros(len(y), dtype=bool)
    for i in range(n):
        mm[:] = False
        mm[rng.choice(pool, size=k, replace=False)] = True
        out[i] = fraw(y, mm, b)
    return out


def load():
    d, y = sp_series()
    m, tr = build_mask(d)
    # 대조군 = 마스크가 놓인 요일의 다른 날 (거의 전부 월요일)
    dow = pd.DatetimeIndex(d).dayofweek.values
    keep = np.isin(dow, np.unique(dow[m]))
    b = keep & (~m)
    return dict(days=d, y=y, m=m, b=b, tr=tr,
                n_mask=int(m.sum()), n_base=int(b.sum()))


def power():
    dat = load()
    y, m, b = dat["y"], dat["m"], dat["b"]
    W = block_weights(dat["days"])
    se_b, _ = boot_se(y, m, b, W)
    sd = float(np.nanstd(y))
    n1, n0 = m.sum(), b.sum()
    se_iid = float(np.sqrt(sd ** 2 / n1 + sd ** 2 / n0))
    print(f"표본 {len(y)}일  마스크 {n1}  대조 {n0}")
    print(f"SD {sd:.4f}")
    print(f"iid SE {se_iid:.4f}")
    print(f"부트 SE {se_b:.4f}")
    print(f"MDE {K_MDE * se_b:.4f}")


def main():
    dat = load()
    assert DELTA is not None, "δ* 잠금 전 실행 금지"
    y, m, b = dat["y"], dat["m"], dat["b"]
    f = fraw(y, m, b)
    W = block_weights(dat["days"])
    se_b, v = boot_se(y, m, b, W)
    p_boot = float(np.mean(np.abs(v - f) >= abs(f)))
    pl = placebos(y, m, b)
    pl = pl[np.isfinite(pl)]
    p_perm = float(np.mean(np.abs(pl) >= abs(f)))
    p_main = max(p_boot, p_perm)
    cut = np.datetime64(SPLIT)
    h1 = fraw(y[dat["days"] < cut], m[dat["days"] < cut], b[dat["days"] < cut])
    h2 = fraw(y[dat["days"] >= cut], m[dat["days"] >= cut], b[dat["days"] >= cut])
    lo, hi = np.percentile(v, [2.5, 97.5])
    res = dict(f=f, se=se_b, mde=K_MDE * se_b, delta=DELTA, p_boot=p_boot,
               p_perm=p_perm, p_main=p_main, ci=[float(lo), float(hi)],
               h1=float(h1), h2=float(h2), n_mask=int(m.sum()), n_base=int(b.sum()),
               n_days=int(len(y)), sd=float(np.nanstd(y)), split=SPLIT,
               start=str(dat["days"][0]), end=str(dat["days"][-1]),
               up=float(np.mean(y[m] > 0)), upb=float(np.mean(y[b] > 0)))
    if f <= -abs(DELTA) and p_main < .05 and h1 < 0 and h2 < 0:
        lab = "규칙 1 (전환 직후 수익 낮음)"
    elif abs(f) < abs(DELTA) and K_MDE * se_b <= abs(DELTA):
        lab = "규칙 2 (없음)"
    elif f >= abs(DELTA) and p_main < .05 and h1 > 0 and h2 > 0:
        lab = "규칙 4 (부호 반대)"
    else:
        lab = "규칙 3 (판별 불가)"
    res["label"] = lab
    for k, v_ in res.items():
        print(f"{k}: {v_}")
    (D / "result.json").write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n")


def sens():
    dat = load()
    y, m, b, days = dat["y"], dat["m"], dat["b"], dat["days"]
    kind = np.zeros(len(days), dtype=object)
    for t, kd, day, _ in dat["tr"]:
        kind[days.astype(str) == day] = kd
    rows = []
    rows.append(("spring", fraw(y, m & (kind == "spring"), b)))
    rows.append(("fall", fraw(y, m & (kind == "fall"), b)))
    for st in ("1980-01-01", "1990-01-01", "2000-01-01"):
        k = days >= np.datetime64(st)
        rows.append((f"from {st}", fraw(y[k], m[k], b[k])))
    k = ~np.isin(days.astype(str), [x[2] for x in dat["tr"] if x[0][:4] in ("1974", "1975")])
    rows.append(("1974-75 제외", fraw(y[k], m[k], b[k])))
    for d0, d1 in (("1967-04-25", "1986-12-31"), ("1987-01-01", "2006-12-31"),
                   ("2007-01-01", "2026-10-22")):
        k = (days >= np.datetime64(d0)) & (days <= np.datetime64(d1))
        rows.append((f"{d0}~{d1}", fraw(y[k], m[k], b[k])))
    # 대조군을 요일 전체로 넓힌 판(보고용)
    rows.append(("대조=비마스크 전 요일", fraw(y, m, ~m)))
    # 위약
    pl = placebos(y, m, b)
    pl = pl[np.isfinite(pl)]
    rows.append(("위약 중앙값", float(np.median(pl))))
    rows.append(("위약 5%", float(np.percentile(pl, 5))))
    # 절대 수준
    rows.append(("마스크 평균 bp", float(np.mean(y[m]))))
    rows.append(("대조 평균 bp", float(np.mean(y[b]))))
    rows.append(("마스크 양(+) 비율", float(np.mean(y[m] > 0))))
    rows.append(("대조 양(+) 비율", float(np.mean(y[b] > 0))))
    # 비미국 15지수(미국 전환일을 그대로 얹음, 확인용·등급 밖)
    for s in SYMS15:
        p = BUNDLE / f"{s}.csv"
        if not p.exists():
            continue
        df = pd.read_csv(p, parse_dates=["Date"])[["Date", "Close"]]
        df = df.dropna().sort_values("Date").drop_duplicates("Date")
        d = df["Date"].values.astype("datetime64[D]")
        c = df["Close"].values.astype(float)
        r = np.full(len(d), np.nan)
        step = np.r_[9999, np.diff(d).astype(int)]
        r[1:] = 1e4 * np.log(c[1:] / c[:-1])
        r[step > GAPMAX] = np.nan
        r[np.abs(r) > RCLIP] = np.nan
        ok = (d >= np.datetime64("1980-01-02")) & (d <= np.datetime64(END)) & np.isfinite(r)
        d, r = d[ok], r[ok]
        mm, _ = build_mask(d)
        bb = (~mm) & np.isin(pd.DatetimeIndex(d).dayofweek.values,
                             np.unique(pd.DatetimeIndex(d).dayofweek.values[mm]))
        rows.append((f"15지수 {s}", fraw(r, mm, bb)))
    for k_, v_ in rows:
        print(f"{k_}: {v_}")


def selftest():
    rng = np.random.default_rng(SEED_S)
    out = []
    # (a) 손계산
    y = np.array([10.0, 50.0, -30.0, 20.0, 5.0, 0.0])
    m = np.array([True, True, False, False, False, False])
    b = np.array([False, False, True, True, True, True])
    out.append(("a 손계산", abs(fraw(y, m, b) - (30.0 - (-30 + 20 + 5 + 0) / 4)) < 1e-9, fraw(y, m, b)))
    # (e) 마스크 구조
    dat = load()
    days, tr = dat["days"], dat["tr"]
    kinds = [x[1] for x in tr]
    sp_n, fa_n = kinds.count("spring"), kinds.count("fall")
    lag_ok = all(0 < (np.datetime64(x[2]) - np.datetime64(x[0])).astype(int) <= 5 for x in tr)
    dowm = pd.DatetimeIndex(days[dat["m"]]).dayofweek.values
    out.append((f"e 전환 {len(tr)} (봄 {sp_n}·가을 {fa_n}), 간격≤5일 {lag_ok}, 마스크 요일 {sorted(set(dowm.tolist()))}",
                lag_ok and len(tr) == dat["m"].sum() and sp_n >= 55 and fa_n >= 55, None))
    # (f) 마스크 비중
    dow = pd.DatetimeIndex(days).dayofweek.values
    mon = np.isin(dow, list(set(dowm.tolist())))
    share = dat["m"].sum() / mon.sum()
    out.append(("f 같은요일 중 마스크 비중", 0.02 < share < 0.08, round(float(share), 5)))
    # (b) 백색잡음
    yy = rng.normal(0, 100, len(days))
    mm = np.zeros(len(days), dtype=bool)
    mm[rng.choice(np.where(dat["b"])[0], size=dat["m"].sum(), replace=False)] = True
    W = block_weights(days, seed=SEED_B)
    v = f_weighted(yy, mm, dat["b"], W)
    se = float(np.nanstd(v))
    out.append(("b 백색잡음 |f| ≤ 3SE", abs(fraw(yy, mm, dat["b"])) <= 3 * se,
                (round(float(fraw(yy, mm, dat["b"])), 3), round(se, 3))))
    # (c) 주입
    yi = dat["y"].copy()
    yi[dat["m"]] += 20.0
    fi = fraw(yi, dat["m"], dat["b"])
    dfi = fi - fraw(dat["y"], dat["m"], dat["b"])
    out.append(("c 주입 +20 회수(차)", abs(dfi - 20.0) < 1e-9, round(float(dfi), 6)))
    # (d) 결정성
    W2 = block_weights(days, seed=SEED_B)
    out.append(("d 부트 결정성", np.array_equal(W, W2), None))
    # (g) 위약 분포
    pl = placebos(dat["y"], dat["m"], dat["b"], n=200)
    pl = pl[np.isfinite(pl)]
    out.append(("g 위약 중앙값 ±3bp, SD>0", abs(np.median(pl)) < 3.0 and np.std(pl) > 0,
                (round(float(np.median(pl)), 4), round(float(np.std(pl)), 4))))
    # (h) 전환일 목록 표본 검사
    chk = {"1967-04-30": "spring", "1974-01-06": "spring", "1987-04-05": "spring",
           "2007-03-11": "spring", "2007-11-04": "fall", "2026-03-08": "spring"}
    got = {x[0]: x[1] for x in tr}
    ok_h = all(got.get(k) == v_ for k, v_ in chk.items())
    out.append(("h 전환일 6건 대조", ok_h, {k: got.get(k) for k in chk}))
    npass = sum(1 for x in out if x[1])
    for name, ok, val in out:
        print(("PASS " if ok else "FAIL ") + name + ("" if val is None else f" :: {val}"))
    print(f"자기검정 {npass}/{len(out)}")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "power"
    {"power": power, "main": main, "sens": sens, "selftest": selftest}[mode]()
