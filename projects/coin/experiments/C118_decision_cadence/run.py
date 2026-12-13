#!/usr/bin/env python3
"""C118 코어 결정 주기(주별 대 일별) 장부.

사전등록 projects/coin/prereg.md §C118 (커밋 15c39d3).
f = 100 x (CAGR 주별 - CAGR 일별)  [%p]
동등 이상 = f >= -1.00 and dMDD >= -1.00%p and 반쪽 둘 다 >= -2.00%p
열등      = f <= -3.00 or 반쪽 둘 다 <= -1.00 or dMDD <= -3.00%p
MDE > 3.00%p 이면 판별 불가. 민감도 3칸(20bp, 격주, 21거래일)은 판정 밖.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ENG = ROOT / "projects" / "coin" / "code" / "v8"
sys.path.insert(0, str(ENG))
import config as C  # noqa: E402
import sleeve as S  # noqa: E402

START = pd.Timestamp("2012-02-04")
END = pd.Timestamp("2026-12-12")
FEE = C.FEE
SEED = 20261214
NBOOT = 2000
BLOCK = 20


def perf(r: pd.Series) -> dict:
    r = pd.Series(r).dropna().astype(float)
    eq = (1 + r).cumprod()
    years = len(r) / C.ANN
    cagr = float(eq.iloc[-1] ** (1 / years) - 1)
    mdd = float((eq / eq.cummax() - 1).min())
    return dict(cagr=cagr, mdd=mdd, calmar=cagr / abs(mdd) if mdd else float("nan"),
                n=len(r), start=str(r.index[0].date()), end=str(r.index[-1].date()))


def cagr_arr(x: np.ndarray) -> float:
    eq = float(np.prod(1.0 + x))
    return eq ** (365.0 / len(x)) - 1.0


def book(target: pd.Series, ret: pd.Series, fee: float) -> tuple[pd.Series, pd.Series]:
    held = target.shift(1)
    cost = held.diff().abs().fillna(0) * fee
    r = (held * ret - cost).loc[START:END]
    return held.loc[START:END], r


def cadence(target: pd.Series, mask: pd.Series) -> pd.Series:
    return target.where(mask).ffill()


def main() -> int:
    raw = pd.read_csv(ENG / "cache" / "raw" / "btc_usd_ext_1d.csv", parse_dates=["date"],
                      index_col="date")
    c = raw["close"].astype(float).sort_index()
    ret = c.pct_change(fill_method=None)
    gate = S.diff_gate(c.index)
    target = S.w29(c) * pd.Series(np.where(gate, 1.0, 0.5), c.index)

    idx = target.index
    monday = pd.Series(idx.day_of_week == 0, idx)
    # 격주: 짝수 주 번호의 월요일만
    week = pd.Series(((idx - pd.Timestamp("2011-01-03")).days // 7), idx)
    biweek = monday & (week % 2 == 0)
    # 21거래일: 거래일 번호가 21의 배수인 날
    tnum = pd.Series(np.arange(len(idx)), idx)
    d21 = (tnum % 21 == 0)

    out: dict = {"id": "C118", "prereg": "15c39d3",
                 "window": [str(START.date()), str(END.date())], "checks": {}, "sens": {}}

    hd, rd = book(target, ret, FEE)
    hw, rw = book(cadence(target, monday), ret, FEE)
    # 주별 책은 w29 가 처음 유효해진 금요일(2012-02-03) 뒤 첫 월요일부터 값이 있다.
    # 짝지은 비교를 위해 두 책을 같은 날짜 교집합으로 자른다(3일 짧아짐, 문턱 불변).
    common = rd.dropna().index.intersection(rw.dropna().index)
    rd_full = rd
    rd, rw = rd.loc[common], rw.loc[common]
    pd_daily, pd_weekly = perf(rd), perf(rw)
    pd_daily_full = perf(rd_full)["cagr"]
    mdd_daily_full = perf(rd_full)["mdd"]

    f = (pd_weekly["cagr"] - pd_daily["cagr"]) * 100.0
    dmdd = (pd_weekly["mdd"] - pd_daily["mdd"]) * 100.0

    mid = len(rd) // 2
    h1 = (perf(rw.iloc[:mid])["cagr"] - perf(rd.iloc[:mid])["cagr"]) * 100.0
    h2 = (perf(rw.iloc[mid:])["cagr"] - perf(rd.iloc[mid:])["cagr"]) * 100.0

    # 짝지은 20일 블록 부트스트랩
    a = rd.to_numpy(float)
    b = rw.to_numpy(float)
    n = len(a)
    nblk = int(np.ceil(n / BLOCK))
    rng = np.random.default_rng(SEED)
    diffs = np.empty(NBOOT)
    for i in range(NBOOT):
        starts = rng.integers(0, n, nblk)
        pos = (starts[:, None] + np.arange(BLOCK)[None, :]).ravel()[:n]
        pos = pos[pos < n]
        diffs[i] = (cagr_arr(b[pos]) - cagr_arr(a[pos])) * 100.0
    sd = float(diffs.std(ddof=1))
    mde = 2.8 * sd
    p_boot = float((diffs <= 0).mean())
    ci90 = [float(np.percentile(diffs, 5)), float(np.percentile(diffs, 95))]

    if mde > 3.00:
        verdict = "판별 불가"
    elif f >= -1.00 and dmdd >= -1.00 and h1 >= -2.00 and h2 >= -2.00:
        verdict = "동등 이상"
    elif f <= -3.00 or (h1 <= -1.00 and h2 <= -1.00) or dmdd <= -3.00:
        verdict = "열등"
    else:
        verdict = "판별 불가"

    out.update(f_pct=round(f, 4), dmdd_pct=round(dmdd, 4), mde=round(mde, 4),
               p_boot=round(p_boot, 4), ci90=[round(x, 4) for x in ci90],
               halves={"split": str(rd.index[mid].date()),
                       "f_first": round(h1, 4), "f_second": round(h2, 4)},
               verdict=verdict, daily=pd_daily, weekly=pd_weekly)

    # 회전 장부
    for name, h, r in (("daily", hd, rd), ("weekly", hw, rw)):
        turn = float(h.diff().abs().sum())
        cost = float((h.diff().abs().fillna(0) * FEE).sum())
        d = {"turnover_units": round(turn, 4),
             "change_days": int((h.diff().abs() > 0).sum()),
             "cum_cost_pct": round(cost * 100, 4),
             "avg_held": round(float(h.mean()), 6)}
        if name == "weekly":
            d["decision_days"] = int((cadence(target, monday).diff().abs() > 0).sum())
        out.setdefault("turnover", {})[name] = d

    # 민감도 3칸(판정 밖)
    for key, mask, fee in (("fee20bp", monday, 0.0020),
                           ("biweekly", biweek, FEE),
                           ("d21", d21, FEE)):
        _, r = book(cadence(target, mask), ret, fee)
        _, rd_alt = book(target, ret, fee)
        out["sens"][key] = {"cagr": round(perf(r)["cagr"] * 100, 4),
                            "mdd": round(perf(r)["mdd"] * 100, 4),
                            "f_pct": round((perf(r)["cagr"] - perf(rd_alt)["cagr"]) * 100, 4)}

    # B0 같은 창
    b0 = (ret.loc[START:END])
    out["b0"] = perf(b0)

    # 자기검정
    allmask = pd.Series(True, idx)
    h_all, r_all = book(cadence(target, allmask), ret, FEE)
    out["checks"]["mask_off_maxdiff"] = float(np.nanmax(np.abs(r_all.loc[rd.index] - rd)))
    _, _, _, r_eng = S.core_series()
    cb = pd.read_csv(ENG / "cache" / "raw" / "spot_btcusdt_binance_1d.csv",
                     parse_dates=["date"], index_col="date").close.astype(float).sort_index()
    gb = S.diff_gate(cb.index)
    tb = S.w29(cb) * pd.Series(np.where(gb, 1.0, 0.5), cb.index)
    rb = (tb.shift(1) * cb.pct_change(fill_method=None)
          - tb.shift(1).diff().abs().fillna(0) * FEE)
    ov = rb.loc["2020-01-01":END]
    re_ = r_eng.loc[ov.index]
    out["checks"]["engine_2020plus_maxdiff"] = float(np.nanmax(np.abs(ov - re_)))
    out["checks"]["book_full_c114"] = {"cagr": round(pd_daily_full * 100, 4),
                                       "mdd": round(mdd_daily_full * 100, 4)}
    out["checks"]["monday_count"] = int(monday.loc[START:END].sum())
    out["checks"]["n_days"] = int(len(rd))
    out["checks"]["first_day"] = str(rd.index[0].date())
    out["checks"]["last_day"] = str(rd.index[-1].date())
    # 주별 갱신일 수 = 창 안 월요일에 target 이 바뀌는 수(게이트·w29 변동 반영)
    out["checks"]["weekly_target_changes"] = out["turnover"]["weekly"]["decision_days"]

    payload = json.dumps(out, ensure_ascii=False, indent=2)
    (HERE / "result.json").write_text(payload, encoding="utf-8")
    print(payload)
    print("md5", hashlib.md5(payload.encode()).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
