#!/usr/bin/env python3
"""C073 하루 안 세션 배분. 사전등록 projects/coin/prereg.md §C073, ba9b942.

세션: A = UTC 00:00~11:00 봉 12개, B = 12:00~23:00 봉 12개.
d_t = ln(1+r_B) - ln(1+r_A). z = (d - mu)/sd (직전 L일, 당일 제외). f = clip(z,-1,1).
e_A = 0.5(1-f), e_B = 0.5(1+f). 하루 수익 = e_A*r_A + e_B*r_B + 0.5*r_cash_day.
비용 = 5bp * 2|f|. 대조군 = 0.5*BTC + 0.5*현금.
"""
from __future__ import annotations
import csv, json, math
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = Path("/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw")
SHARED = Path("/home/rakazo/shared/finance-lab-data/raw")
WIN_START = "2022-01-02"
WIN_END = "2026-11-21"
HALF = "2024-06-16"
LS = [180, 365, 730]
COSTS = [0.0005, 0.0]
REP = 365

def load_hourly() -> pd.DataFrame:
    df = pd.read_csv(SHARED / "btcusdt_spot_1h.csv", parse_dates=["ts"])
    df["day"] = df["ts"].dt.date
    df["hour"] = df["ts"].dt.hour
    df = df[df["hour"].isin(range(24))]
    g = df.groupby("day")
    keep = g["hour"].nunique() == 24
    df = df[df["day"].isin(keep[keep].index)]
    df = df.sort_values("ts").reset_index(drop=True)
    df["ret"] = df["close"].pct_change()
    df.loc[df["hour"] == 0, "ret"] = np.nan          # 자정 봉 수익은 전날 23시에서
    return df

def session_returns(df: pd.DataFrame) -> pd.DataFrame:
    a = df[df["hour"].between(0, 11)]
    b = df[df["hour"].between(12, 23)]
    ra = a.groupby("day")["ret"].apply(lambda s: float(np.prod(1 + s.fillna(0)) - 1))
    rb = b.groupby("day")["ret"].apply(lambda s: float(np.prod(1 + s.fillna(0)) - 1))
    out = pd.DataFrame({"rA": ra, "rB": rb})
    out.index = pd.to_datetime(out.index)
    return out.dropna()

def cash_returns(idx) -> pd.Series:
    c = pd.read_csv(RAW / "cash_DTB3.csv")
    c.columns = ["date", "rate"]
    c["date"] = pd.to_datetime(c["date"])
    c = c.set_index("date")["rate"].astype(float)
    c = c.reindex(idx).ffill()
    return (c / 100.0) / 365.0

def stats(r: pd.Series) -> dict:
    lvl = (1 + r).cumprod()
    n = (r.index[-1] - r.index[0]).days
    cagr = float(lvl.iloc[-1] ** (365.25 / n) - 1)
    mdd = float((lvl / lvl.cummax() - 1).min())
    return dict(cagr=cagr, mdd=mdd, calmar=(cagr / abs(mdd) if mdd < -1e-9 else float("nan")),
                start=str(r.index[0].date()), end=str(r.index[-1].date()), n=int(len(r)))

def boot_p(rm: pd.Series, rc: pd.Series, block: int = 20, reps: int = 2000, seed: int = 73):
    d = (rm - rc).to_numpy()
    n = len(d)
    rng = np.random.default_rng(seed)
    nb = int(math.ceil(n / block))
    out = np.empty(reps)
    for i in range(reps):
        starts = rng.integers(0, n - block, size=nb)
        idx = np.concatenate([np.arange(s, s + block) for s in starts])[:n]
        rb = rc.to_numpy()[idx]
        db = d[idx]
        mb = rb + db
        sm, sc = stats_from_arr(mb), stats_from_arr(rb)
        out[i] = sm["calmar"] - sc["calmar"]
    return float(np.mean(out <= 0))

def stats_from_arr(a: np.ndarray) -> dict:
    lvl = np.cumprod(1 + a)
    n = len(a)
    cagr = lvl[-1] ** (365.25 / n) - 1
    mdd = float((lvl / np.maximum.accumulate(lvl) - 1).min())
    return dict(cagr=cagr, mdd=mdd, calmar=cagr / abs(mdd) if mdd < -1e-9 else float("nan"))

def run_cell(sess: pd.DataFrame, cash: pd.Series, L: int, cost: float) -> dict:
    d = np.log1p(sess["rB"]) - np.log1p(sess["rA"])
    # 선견 금지: 오늘 노출은 직전일까지 완결된 d 로만 정한다. d_t 자신을 쓰면
    # 그날 어느 세션이 좋았는지 미리 아는 셈이 되어 CAGR 이 수백 %로 부풀었다(2026-12-08 1차 실행).
    prev = d.shift(1)
    mu = prev.rolling(L).mean()
    sd = prev.rolling(L).std()
    z = (prev - mu) / sd
    f = z.clip(-1, 1).fillna(0.0)
    eA = 0.5 * (1 - f)
    eB = 0.5 * (1 + f)
    turn = 2 * f.abs()
    rM = eA * sess["rA"] + eB * sess["rB"] + 0.5 * cash - turn * cost
    rC = 0.5 * ((1 + sess["rA"]) * (1 + sess["rB"]) - 1) + 0.5 * cash
    win = (rM.index >= WIN_START) & (rM.index <= WIN_END)
    rm, rc = rM[win], rC[win]
    sM, sC = stats(rm), stats(rc)
    h1 = (rm.index < HALF); h2 = (rm.index >= HALF)
    dm1 = stats(rm[h1])["calmar"] - stats(rc[h1])["calmar"]
    dm2 = stats(rm[h2])["calmar"] - stats(rc[h2])["calmar"]
    p = boot_p(rm, rc)
    return dict(L=L, cost_bp=round(cost * 1e4, 1), M=sM, C=sC,
                dcalmar=sM["calmar"] - sC["calmar"], dmdds=sM["mdd"] - sC["mdd"],
                dcagr=sM["cagr"] - sC["cagr"], p=p, half=[dm1, dm2],
                mean_f=float(f[win].mean()), mean_abs_f=float(f[win].abs().mean()),
                avg_turn=float(turn[win].mean()),
                f_pos_share=float((f[win] > 0).mean()))

def posthoc(sess: pd.DataFrame, cash: pd.Series) -> dict:
    """사후 진단. 판정 칸이 아니다(격자 6칸은 잠근 그대로)."""
    win = (sess.index >= WIN_START) & (sess.index <= WIN_END)
    rd = (1 + sess.rA) * (1 + sess.rB) - 1
    out = {}
    for name, r in (("A_only", sess.rA), ("B_only", sess.rB),
                    ("B0", rd), ("half_half", 0.5 * rd)):
        s = stats(r[win])
        out[name] = dict(cagr=round(s["cagr"] * 100, 4), mdd=round(s["mdd"] * 100, 4),
                         calmar=round(s["calmar"], 6))
    out["session_means_bp"] = dict(
        A=round(float(sess.rA[win].mean()) * 1e4, 3),
        B=round(float(sess.rB[win].mean()) * 1e4, 3),
        n=int(win.sum()))
    return out


def main() -> int:
    df = load_hourly()
    sess = session_returns(df)
    cash = cash_returns(sess.index)
    rows = [run_cell(sess, cash, L, c) for L in LS for c in COSTS]
    res = dict(prereg="ba9b942", window=[WIN_START, WIN_END], half_split=HALF,
               data=dict(file="btcusdt_spot_1h.csv", bars=int(len(df)),
                         days=int(sess.shape[0]), first=str(sess.index[0].date()),
                         last=str(sess.index[-1].date())),
               cells=rows, posthoc_not_a_cell=posthoc(sess, cash))
    (HERE / "result.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print(f"표본 {sess.index[0].date()} ~ {sess.index[-1].date()}  {len(sess)}일")
    print(f"{'L':>4} {'cost':>5} {'CAGR%':>7} {'MDD%':>7} {'Calmar':>7} {'dCalmar':>8} {'p':>6} {'반쪽':>16} {'|f|':>5} {'turn':>5}")
    for r in rows:
        print(f"{r['L']:>4} {r['cost_bp']:>5} {r['M']['cagr']*100:>7.2f} {r['M']['mdd']*100:>7.2f} "
              f"{r['M']['calmar']:>7.4f} {r['dcalmar']:>+8.4f} {r['p']:>6.3f} "
              f"{r['half'][0]:>+7.3f}/{r['half'][1]:>+7.3f} {r['mean_abs_f']:>5.3f} {r['avg_turn']:>5.3f}")
    c0 = rows[0]["C"]
    print(f"대조군(0.5 BTC + 0.5 현금) {c0['start']}~{c0['end']}  CAGR {c0['cagr']*100:.2f}%  MDD {c0['mdd']*100:.2f}%  Calmar {c0['calmar']:.4f}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
