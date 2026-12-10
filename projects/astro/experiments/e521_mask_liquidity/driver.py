"""e521 — A9 마스크일은 SPY 거래량이 두꺼운 날인가(비용 관문의 유동성 쪽 확인).

주 통계량 f = 마스크일 평균 y − 비마스크일 평균 y, y = 100*Δlog(SPY 거래량), %.
마스크 = A9 6마스크 유니온(T7·TOM·SANTA·WOM1xDOWF·WOM1xDOWW·WOM5xDOWW), SPY 거래일 달력.
창 1993-01-29~2026-10-22.

사용: python driver.py [power|main|sens|selftest]
  power 모드는 SD·SE·MDE·일수만 출력한다(주 통계량 점값 없음).
"""
import sys, json, hashlib
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
SPY = ROOT / "data" / "raw" / "spy_yahoo_1d.csv"

START, END = "1993-01-29", "2026-10-22"
HALF = "2010-01-01"
GAPMAX = 10
YCLIP = 300.0
DSTAR = 10.0
K_MDE = 2.80
BLOCKD = 21
B = 2000
SEED_B, SEED_S = 521001, 521002
NAMES6 = ["T7", "TOM", "SANTA", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW"]


def dnum(s):
    return int(np.datetime64(s, "D").astype(int))


def masks6(dates):
    x = dates.astype("datetime64[D]")
    mo = x.astype("datetime64[M]").astype(int) % 12 + 1
    dom = (x - x.astype("datetime64[M]")).astype(int) + 1
    dow = pd.to_datetime(pd.Series(dates), unit="D").dt.day_of_week.values
    wom = np.minimum((dom - 1) // 7 + 1, 5)
    n = len(dates)
    lastday = np.zeros(n, bool)
    lastday[n - 1] = True
    if n > 1:
        lastday[:-1] = mo[:-1] != mo[1:]
    return {
        "T7": (mo == 7) & (dom <= 5),
        "TOM": lastday | (dom <= 3),
        "SANTA": ((mo == 12) & (dom >= 24)) | ((mo == 1) & (dom <= 2)),
        "WOM1xDOWF": (wom == 1) & (dow == 4),
        "WOM1xDOWW": (wom == 1) & (dow == 2),
        "WOM5xDOWW": (wom == 5) & (dow == 2),
    }


def load():
    t = pd.read_csv(SPY, parse_dates=["date"])[["date", "close", "volume"]]
    t = t.dropna().sort_values("date").drop_duplicates("date")
    t = t[(t["volume"] > 0) & (t["close"] > 0)]
    d = t["date"].values.astype("datetime64[D]").astype("int64")
    c = t["close"].values.astype(float)
    v = t["volume"].values.astype(float)
    y = np.full(len(d), np.nan)
    gap = np.r_[9999, np.diff(d)]
    y[1:] = 100.0 * np.log(v[1:] / v[:-1])
    y[gap > GAPMAX] = np.nan
    y[np.abs(y) > YCLIP] = np.nan
    lo, hi = dnum(START), dnum(END)
    k = (d >= lo) & (d <= hi)
    return d[k], c[k], v[k], y[k], gap[k]


def build():
    d, c, v, y, gap = load()
    M = masks6(d)
    U = np.zeros(len(d), bool)
    for k in NAMES6:
        U |= M[k]
    return dict(d=d, c=c, v=v, y=y, gap=gap, M=M, U=U)


def diff(y, U):
    ok = np.isfinite(y)
    a, b = y[ok & U], y[ok & ~U]
    if len(a) < 30 or len(b) < 30:
        return np.nan
    return float(a.mean() - b.mean())


def se_hac(y, U, lags=5):
    ok = np.isfinite(y)
    yv = y[ok]
    uv = U[ok].astype(float)
    X = np.c_[np.ones(len(yv)), uv]
    XtX_inv = np.linalg.inv(X.T @ X)
    b = XtX_inv @ (X.T @ yv)
    e = yv - X @ b
    S = (X * e[:, None]).T @ (X * e[:, None])
    T = len(yv)
    for l in range(1, lags + 1):
        w = 1.0 - l / (lags + 1.0)
        Z = (X[l:] * e[l:, None]).T @ (X[:-l] * e[:-l, None])
        S = S + w * (Z + Z.T)
    V = XtX_inv @ S @ XtX_inv
    return float(np.sqrt(V[1, 1]))


def boot(y, U, b=B, block=BLOCKD, seed=SEED_B):
    n = len(y)
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    st = rng.integers(0, n - block + 1, (b, nb))
    out = np.empty(b)
    for i, row in enumerate(st):
        idx = np.concatenate([np.arange(s, s + block) for s in row])[:n]
        out[i] = diff(y[idx], U[idx])
    return out


def null_shift(y, U):
    n = len(U)
    out = np.empty(n - 1)
    for k in range(1, n):
        out[k - 1] = diff(y, np.roll(U, k))
    return out


def p_center(v, f):
    """0 중심 양측 p. 부트 분포는 평균을 빼서 중심화한다(사전등록 §3)."""
    v = v[np.isfinite(v)]
    v = v - v.mean()
    return float((np.abs(v) >= abs(f)).mean())


def fmt(x, k=4):
    return "nan" if not np.isfinite(x) else f"{x:+.{k}f}"


def power():
    G = build()
    y, U = G["y"], G["U"]
    ok = np.isfinite(y)
    b = boot(y, U, b=400)
    se = float(np.nanstd(b, ddof=1))
    out = dict(days=int(ok.sum()), mask_days=int((ok & U).sum()),
               share=round(100.0 * (ok & U).sum() / ok.sum(), 4),
               y_sd=round(float(np.nanstd(y)), 4), se_boot=round(se, 4),
               se_hac=round(se_hac(y, U), 4), mde=round(K_MDE * se, 4), dstar=DSTAR)
    print(json.dumps(out, ensure_ascii=False, indent=1))
    (D / "power_out.txt").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    return out


def main():
    G = build()
    y, U = G["y"], G["U"]
    ok = np.isfinite(y)
    f = diff(y, U)
    b = boot(y, U)
    se = float(np.nanstd(b, ddof=1))
    sh = null_shift(y, U)
    p_b = p_center(b, f)
    p_s = p_center(sh, f)
    p_main = max(p_b, p_s)
    half = dnum(HALF)
    f1 = diff(np.where(G["d"] < half, y, np.nan), U)
    f2 = diff(np.where(G["d"] >= half, y, np.nan), U)
    q = np.percentile(b[np.isfinite(b)], [2.5, 97.5])
    mde = K_MDE * se
    if f >= DSTAR and p_main < .05 and f1 > 0 and f2 > 0:
        rule = "1 두껍다"
    elif abs(f) < DSTAR and mde <= DSTAR:
        rule = "2 차이 없음"
    elif f <= -DSTAR and p_main < .05 and f1 < 0 and f2 < 0:
        rule = "3 얇다"
    elif mde > 2 * DSTAR:
        rule = "접음(MDE>40)"
    else:
        rule = "판별 불가"
    out = dict(f=round(f, 4), se_boot=round(se, 4), se_hac=round(se_hac(y, U), 4),
               mde=round(mde, 4), p_boot=round(p_b, 4), p_shift=round(p_s, 4),
               p_main=round(p_main, 4),
               ci=[round(float(q[0]), 4), round(float(q[1]), 4)],
               half=[round(f1, 4), round(f2, 4)], rule=rule,
               days=int(ok.sum()), mask_days=int((ok & U).sum()),
               share=round(100.0 * (ok & U).sum() / ok.sum(), 4),
               mean_mask=round(float(y[ok & U].mean()), 4),
               mean_other=round(float(y[ok & ~U].mean()), 4),
               sd_mask=round(float(y[ok & U].std(ddof=1)), 4),
               sd_other=round(float(y[ok & ~U].std(ddof=1)), 4),
               null_n=int(len(sh)), null_mean=round(float(np.nanmean(sh)), 4),
               null_sd=round(float(np.nanstd(sh, ddof=1)), 4),
               dstar=DSTAR, window=[START, END])
    print(json.dumps(out, ensure_ascii=False, indent=1))
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    return out


def sens():
    G = build()
    y, U, d = G["y"], G["U"], G["d"]
    ok = np.isfinite(y)
    rows = {}
    rows["f"] = round(diff(y, U), 4)
    # 요일 통제
    dow = pd.to_datetime(pd.Series(d), unit="D").dt.day_of_week.values
    X = np.c_[np.ones(ok.sum()), U[ok].astype(float),
              np.eye(5)[dow[ok]][:, 1:]]
    bb, *_ = np.linalg.lstsq(X, y[ok], rcond=None)
    rows["f_dow_ctrl"] = round(float(bb[1]), 4)
    # 연도 고정효과(수준 log 거래량)
    lv = np.log(G["v"])
    yr = d.astype("datetime64[D]").astype("datetime64[Y]").astype(int) - 1970
    yrs = np.unique(yr)
    YD = (yr[:, None] == yrs[None, :]).astype(float)[:, 1:]
    Xl = np.c_[np.ones(len(d)), U.astype(float), YD]
    bl, *_ = np.linalg.lstsq(Xl, lv, rcond=None)
    rows["level_yearfe_pct"] = round(float(100.0 * (np.exp(bl[1]) - 1.0)), 4)
    # 마스크 하나씩 뺀 유니온
    for k in NAMES6:
        UU = np.zeros(len(d), bool)
        for kk in NAMES6:
            if kk != k:
                UU |= G["M"][kk]
        rows["ex_" + k] = round(diff(y, UU), 4)
    # 마스크별 단독
    for k in NAMES6:
        rows["only_" + k] = round(diff(y, G["M"][k]), 4)
    # 기간
    for tag, st in (("post2000", "2000-01-01"), ("post2010", "2010-01-01"),
                    ("post2020", "2020-01-01")):
        rows[tag] = round(diff(np.where(d >= dnum(st), y, np.nan), U), 4)
    # 거래대금(달러) 기준
    dv = np.log(G["v"] * G["c"])
    ydv = np.full(len(d), np.nan)
    gap = G["gap"]
    ydv[1:] = 100.0 * np.diff(dv)
    ydv[gap > GAPMAX] = np.nan
    ydv[np.abs(ydv) > YCLIP] = np.nan
    rows["dollar_volume"] = round(diff(ydv, U), 4)
    # 에피소드 단위(연속 마스크일 묶음) 평균 차이, 날짜 군집 없이
    starts = np.r_[0, np.where(np.diff(U.astype(int)) == 1)[0] + 1]
    ends = np.r_[np.where(np.diff(U.astype(int)) == -1)[0], len(U) - 1]
    rows["episodes"] = int(len(starts))
    rows["episode_mean_len"] = round(float(np.mean(ends - starts + 1)), 4)
    # 상위/하위 분위
    rows["pct_mask"] = {p: round(float(np.percentile(y[ok & U], p)), 4)
                        for p in (10, 50, 90)}
    rows["pct_other"] = {p: round(float(np.percentile(y[ok & ~U], p)), 4)
                         for p in (10, 50, 90)}
    print(json.dumps(rows, ensure_ascii=False, indent=1))
    (D / "sens_out.txt").write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n")
    return rows


def selftest():
    Lg = []
    P = lambda s: (Lg.append(s), print(s))
    G = build()
    y, U, d = G["y"], G["U"], G["d"]
    ok = np.isfinite(y)
    # (a) e504 마스크일 수 재현(1993-01-29~2026-10-22: 1,877일)
    P("(a) 마스크일 %d (e504 1,877) / 창 안 거래일 %d" % ((ok & U).sum(), ok.sum()))
    # (b) 주입 +20%
    f0 = diff(y, U)
    y2 = np.where(U, y + 20.0, y)
    P("(b) +20%% 주입: f %+.4f -> %+.4f (회수 %+.4f)" % (f0, diff(y2, U), diff(y2, U) - f0))
    # (c) 회귀 대조
    uv = U[ok].astype(float)
    X = np.c_[np.ones(ok.sum()), uv]
    bcoef, *_ = np.linalg.lstsq(X, y[ok], rcond=None)
    P("(c) 차이 대 회귀계수: %+.6f / %+.6f (차 %.2e)" % (f0, bcoef[1], abs(f0 - bcoef[1])))
    # (d) 결정성
    P("(d) 두 실행 %+.6f / %+.6f" % (f0, diff(y, U)))
    # (e) 위약 위양성(마스크 원형 이동 500회, t 기준)
    se = float(np.nanstd(boot(y, U, b=300), ddof=1))
    rng = np.random.default_rng(SEED_S)
    fp = 0
    for i in range(200):
        k = int(rng.integers(60, len(U) - 60))
        fv = diff(y, np.roll(U, k))
        fp += abs(fv / se) > 1.96
    P("(e) 원형 이동 |t|>1.96: %d/200 (%.3f)" % (fp, fp / 200.0))
    # (f) 마스크 분포
    P("(f) 마스크 비율 %.4f%%, 마스크별 일수 %s"
      % (100.0 * (ok & U).sum() / ok.sum(),
         {k: int((ok & G["M"][k]).sum()) for k in NAMES6}))
    # (g) HAC 대 iid
    P("(g) SE_HAC %.4f / SE_iid %.4f 비 %.4f"
      % (se_hac(y, U), float(np.std(y[ok & U], ddof=1) ** 2 / (ok & U).sum() +
                             np.std(y[ok & ~U], ddof=1) ** 2 / (ok & ~U).sum()) ** .5,
         se_hac(y, U) / float(np.std(y[ok & U], ddof=1) ** 2 / (ok & U).sum() +
                              np.std(y[ok & ~U], ddof=1) ** 2 / (ok & ~U).sum()) ** .5))
    # (h) 반쪽 경계
    P("(h) 반쪽: <2010 %d, >=2010 %d" % ((d < dnum(HALF)).sum(), (d >= dnum(HALF)).sum()))
    # (i) 결측
    P("(i) SPY 파일 행 %d, 창 안 %d, 유효 %d, 결측 %d"
      % (len(pd.read_csv(SPY)), len(d), ok.sum(), int((~ok).sum())))
    # (j) 긴 공백 제거 수
    P("(j) 간격>%d일로 버린 행 %d, 최대 간격 %d"
      % (GAPMAX, int(np.sum(G["gap"] > GAPMAX)), int(np.max(G["gap"][G["gap"] < 9999]))))
    (D / "selftest.txt").write_text("\n".join(Lg) + "\n")


if __name__ == "__main__":
    m = sys.argv[1] if len(sys.argv) > 1 else "main"
    {"power": power, "main": main, "sens": sens, "selftest": selftest}[m]()
