#!/usr/bin/env python3
"""목표 비중 장부 — C0·EQ3T·LB1 의 월별 목표 가중치와 마지막 결정일 표.

run.py 를 돌린 뒤 같은 폴더에서 `python weights.py` 로 실행한다.
새로 받지 않고 cache/raw 만 읽는다. 계산식은 projects/quant/knowledge/execution_spec.md §3.

  C0   = c0_books.monthly_books(0)["C0"]  (S, B; EY 켤 때 S 1.5)
  G    = 금 추세 카드: 12개월 초과수익 > 0 이면 금 1, 아니면 0
  T    = TSMOM: f=(1[1m>0]+1[3m>0]+1[12m>0])/3 x 역변동성 정규화
  EQ3T = 1/3 C0 + 1/3 G + 1/3 T,  LB1 = 1/2 C0 + 1/2 T
  배율 = 2.086 고정, 조달 2.0%/yr 가정 -> SGOV 가 음수면 차입

표와 파일의 칸 이름은 전부 티커다.
  SPY  미국 대형주(S&P500)   TLT  미국 10년 국채
  GLD  금                     DBC  원자재(S&P GSCI 근사)
  UUP  달러                   SGOV 현금(3개월물, 음수면 차입)

출력
  results/weights_monthly.csv   결정일 x 책 전체 이력
  results/weights_latest.csv    마지막 월말 결정일 한 장
  results/weights_latest.txt    표와 신호 상태
"""
from __future__ import annotations

import os
import re
import sys
import types
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE / "cache" / "raw"
OUT = HERE / "results"
LEV = 2.086
# 책별 배율. LB1 은 q074/q075 사양(T′ k, 배율 1.64)으로 2026-12-05 부터.
# 2026-12-13 YJK: 레버리지 총 상한 2배. 배율은 평균 gross가 2.0이 되는 값
LEV_BOOK = {"EQ3T": 1.761, "LB1": 1.61, "LB1A": 1.61, "LB1G": 1.61}
VOL_K_TGT, VOL_K_CAP = 0.08, 3.0
# q188(2026-12-10 채택) 총노출 상한. 1.64배에서 30% 증거금 하한을 지키는 값.
# 상한은 T 다리 k에만 걸고(수익도 k'로 같이 줄어 일관), C0·G는 건드리지 않는다.
GROSS_CAP = None   # q191(2026-12-11): 증거금 전제 철회로 상한 해제
COLS = ["SPX", "B10", "GOLD", "COM", "USD"]
TICK = {"SPX": "SPY", "B10": "TLT", "GOLD": "GLD", "COM": "DBC", "USD": "UUP", "CASH": "SGOV"}
SH = [TICK[c] for c in COLS] + [TICK["CASH"]]
KOR = {"SPY": "미국 대형주", "TLT": "미국 10년 국채", "GLD": "금",
       "DBC": "원자재", "UUP": "달러", "SGOV": "현금(음수면 차입)"}


def data_end() -> str:
    """자료의 마지막 날. run.py 와 같은 기준(sp500_tr)을 쓴다."""
    p = RAW / "sp500_tr_yahoo_1d.csv"
    if not p.exists():
        raise SystemExit("자료가 없다: " + str(p) + "  먼저 python run.py 를 돌린다.")
    d = pd.read_csv(p)
    col = "date" if "date" in d.columns else "observation_date"
    return str(pd.to_datetime(d[col]).max().date())


def load_lib(end: str):
    """c0_lib.py 의 RAW 를 바꾸고 END 는 환경변수로 넘겨 c0_lib 이라는 이름으로 올린다.

    대체 문자열을 lambda 로 넘긴다. 문자열을 바로 주면 백슬래시가 한 번 더
    해석돼 윈도우 경로가 \\f \\r 로 깨진다.
    c0_lib 이 END 를 os.environ 에서 읽도록 바뀌어(2026-12-02 q057) END 줄 치환은 없앴다.
    """
    os.environ["C0_END"] = end
    lib = HERE / "c0_lib.py"
    src = lib.read_text(encoding="utf-8")
    patched = re.sub(r"^RAW = .*$", lambda m: "RAW = Path(" + repr(str(RAW)) + ")", src, count=1, flags=re.M)
    if patched == src:
        raise SystemExit(str(lib) + " 의 RAW 줄을 찾지 못했다.")
    mod = types.ModuleType("c0_lib")
    mod.__file__ = str(lib)
    sys.modules["c0_lib"] = mod
    exec(compile(patched, str(lib), "exec"), mod.__dict__)
    return mod


SEC = "sector_spdr_1d_20261113"
SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]


# 1년물 금리 급등 게이트(q283 채택, 2026-12-22 YJK 지시로 보드 LB1G). 결정일 값.
RATE_GATE = RAW / "dgs1_fred_20261220.csv"
GATE_WIN, GATE_MINOBS, GATE_FFILL, GATE_K = 63, 252, 5, 0.50


def rate_gate_dec(dates: pd.DatetimeIndex) -> pd.Series:
    """DGS1 63거래일 차이 확장창 z(최소 252관측, ddof=0), f=clip(z,0,2)/2.
    결정일까지 마지막 관측을 ffill(limit=5), 결측 0. 배율은 1-q283 κ f."""
    df = pd.read_csv(RATE_GATE)
    df["date"] = pd.to_datetime(df["observation_date"])
    df["value"] = pd.to_numeric(df["DGS1"], errors="coerce")
    df = df.dropna(subset=["value"]).drop_duplicates("date", keep="first").sort_values("date")
    sr = df.set_index("date")["value"].astype(float)
    x = sr - sr.shift(GATE_WIN)
    mu = x.expanding(min_periods=GATE_MINOBS).mean()
    sd = x.expanding(min_periods=GATE_MINOBS).std(ddof=0)
    z = ((x - mu) / sd.replace(0.0, np.nan)).dropna()
    f = np.clip(z, 0.0, 2.0) / 2.0
    return f.reindex(dates).ffill(limit=GATE_FFILL).fillna(0.0)


def breadth_dec(cal: pd.DatetimeIndex, dates: pd.DatetimeIndex) -> pd.Series:
    """q203 A 의 f: 9개 SPDR 섹터 조정종가가 200일선 위인 비율 (결정일 값)."""
    out = []
    for c in SECTORS:
        px = pd.read_csv(RAW / SEC / (c + ".csv"), parse_dates=["date"]).set_index("date")["adjclose"]
        px = px.reindex(cal).ffill()
        ma = px.rolling(200, min_periods=200).mean()
        out.append((px > ma).astype(float).where(ma.notna()))
    f_all = pd.concat(out, axis=1).mean(axis=1)
    return f_all.reindex(dates).ffill().fillna(0.5)


def main() -> int:
    end = data_end()
    A = load_lib(end)
    import c0_books as Q6B
    import sleeves as S

    tb = S.tb_month()
    PIDX = S.PIDX

    b = Q6B.monthly_books(0)
    w_c0 = b["C0"].copy()
    w_c0.index = pd.DatetimeIndex(w_c0.index)

    gp = S.month_px(A.gold_d)
    exc12 = gp / gp.shift(12) - (1.0 + tb).cumprod() / (1.0 + tb).cumprod().shift(12)
    Wg = pd.Series(np.where(exc12 > 0, 1.0, 0.0), index=PIDX).where(exc12.notna()).fillna(0.0)

    cols = {
        "SPX": S.mret_daily(A.R_SPX),
        "B10": S.mret_daily(A.R_B10),
        "GOLD": S.month_ret(A.gold_d),
        "COM": S.month_ret(S.price("spgsci_yahoo_1d.csv")),
        "USD": S.month_ret(S.price("dxy_yahoo_1d.csv")),
    }
    EX = pd.DataFrame({k: v.reindex(PIDX) for k, v in cols.items()})
    for k in ("SPX", "B10", "GOLD"):
        EX[k] = EX[k] - tb.reindex(PIDX)
    EX = EX.dropna()
    f = pd.DataFrame(0.0, index=EX.index, columns=EX.columns)
    for h in (1, 3, 12):
        f += ((1.0 + EX).rolling(h, min_periods=h).apply(np.prod, raw=True) - 1.0 > 0).astype(float) / 3.0
    good = ((1.0 + EX).rolling(12, min_periods=12).apply(np.prod, raw=True)).notna().all(axis=1)
    iv = 1.0 / EX.rolling(12, min_periods=12).std()
    Wt = (f * iv.div(iv.sum(axis=1), axis=0))[good]

    # T′ 배율 k: T 다리 월 초과수익의 36개월 변동성 역수 x 목표 8%, 상한 3.
    # 결정일(월말)까지의 값만 쓰고 다음 달에 적용한다(지연 1개월).
    ex_all = EX.copy()
    for h in ("COM", "USD"):
        ex_all[h] = ex_all[h] - tb.reindex(EX.index)
    tex_m = (Wt * ex_all.loc[Wt.index]).sum(axis=1)
    vol36 = tex_m.rolling(36, min_periods=24).std() * np.sqrt(12.0)
    kser = (VOL_K_TGT / vol36).clip(upper=VOL_K_CAP).fillna(1.0)

    dts = pd.DatetimeIndex(w_c0.index)
    f_dec = breadth_dec(pd.DatetimeIndex(A.CAL), dts)
    gate_dec = rate_gate_dec(dts)

    rows = []
    for d in dts:
        pm = pd.Period(d, freq="M")
        if pm not in Wt.index:
            continue
        c0 = {"SPX": float(w_c0.loc[d, "SPX"]), "B10": float(w_c0.loc[d, "B10"]),
              "GOLD": 0.0, "COM": 0.0, "USD": 0.0}
        g = {"SPX": 0.0, "B10": 0.0, "GOLD": float(Wg.get(pm, 0.0)), "COM": 0.0, "USD": 0.0}
        t = {k: float(Wt.loc[pm, k]) for k in COLS}
        kv = float(kser.get(pm, 1.0))
        # 총노출 상한: 0.5*(S+B) + 0.5*k*Σ|wT| <= GROSS_CAP 이 되게 k를 자른다.
        g_c0 = float(sum(c0.values()))
        g_t = float(sum(abs(v) for v in t.values()))
        if GROSS_CAP is not None and g_t > 0 and 0.5 * (g_c0 + kv * g_t) > GROSS_CAP:
            kv = max(0.0, (2.0 * GROSS_CAP - g_c0) / g_t)
        lb1 = {k: 0.5 * c0[k] + 0.5 * kv * t[k] for k in COLS}
        complete = d.day >= 25

        def _mk(bw, lev):
            gm = sum(bw.values())
            o = {TICK[k]: bw[k] * lev for k in COLS}
            o[TICK["CASH"]] = 1.0 - gm * lev
            return gm, {k: round(v, 6) for k, v in o.items()}

        gm0, o0 = _mk(c0, 1.0)
        eq3t = {k: (c0[k] + g[k] + t[k]) / 3.0 for k in COLS}
        gmE, oE = _mk(eq3t, LEV_BOOK["EQ3T"])
        gm1, o1 = _mk(lb1, LEV_BOOK["LB1"])
        # LB1A (q203 A, 2026-12-20 보드 올림): LB1 + 1/2(C0' − C0),
        # C0' = 주식 wS×f, 10년물 1−wS×f. 겹침은 레버 안 걸린 1/2 다리라
        # 레버 뜬 LB1 행에 그대로 더한다.
        fs = float(f_dec.get(d, 0.5))
        c0a_assets = {"SPX": c0["SPX"] * fs, "B10": 1.0 - c0["SPX"] * fs}
        oa = {TICK[k]: c0a_assets.get(k, 0.0) for k in COLS}
        oa[TICK["CASH"]] = 1.0 - (oa[TICK["SPX"]] + oa[TICK["B10"]])
        oA = {k: o1[k] + 0.5 * (oa[k] - o0[k]) for k in SH}
        gmA = 0.5 * 1.0 + 0.5 * kv * g_t
        # LB1G (2026-12-22 YJK 지시): LB1A × 1년물 금리 급등 게이트(q283 κ=0.50).
        # 결정일 f 로 배율 g=1−0.50f 를 정해 다음 거래일부터 날마다 곱한다(곡선).
        # 월간 장부 행은 결정일 g 로 LB1A 목표 비중을 통째로 줄이고 남는 몫을 현금에 더한다.
        fg = float(gate_dec.get(d, 0.0))
        g = 1.0 - GATE_K * fg
        oG = {k: oA[k] * g for k in SH}
        oG[TICK["CASH"]] = oG[TICK["CASH"]] + (1.0 - g)
        gmG = g * gmA

        for bk, lev, gm, out in (("C0", 1.0, gm0, o0),
                                 ("EQ3T", LEV_BOOK["EQ3T"], gmE, oE),
                                 ("LB1G", LEV_BOOK["LB1G"], gmG, {k: round(v, 6) for k, v in oG.items()})):
            rows.append({"decision_date": d.strftime("%Y-%m-%d"),
                         "applies_from": (pm + 1).strftime("%Y-%m"),
                         "book": bk, "leverage": lev, "gross_mix": round(gm, 6),
                         "complete_month_end": complete,
                         **out})

    tbl = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    tbl.to_csv(OUT / "weights_monthly.csv", index=False)

    full = tbl[tbl["complete_month_end"]].reset_index(drop=True)
    last_date = full["decision_date"].max()
    last = full[full["decision_date"] == last_date].copy()
    last.to_csv(OUT / "weights_latest.csv", index=False)

    L = []
    L.append("목표 비중 장부  결정일 " + last_date + "  다음 달(" + str(last["applies_from"].iloc[0]) + ") 적용")
    L.append("배율 EQ3T %.3f · LB1G %.2f (LB1G = LB1A × (1−0.50 f_DGS1), LB1A = LB1 + 1/2(C0'−C0)), 조달 2.0%%/yr 가정"
                % (LEV_BOOK["EQ3T"], LEV_BOOK["LB1G"]))
    L.append("")
    L.append("책        " + "".join(f"{c:>9s}" for c in SH) + "   총노출")
    for _, r in last.iterrows():
        gross = sum(abs(r[c]) for c in SH[:-1])
        L.append(f"{r['book']:9s} " + "".join(f"{r[c] * 100:8.2f}%" for c in SH) + f"   {gross * 100:6.1f}%")
    L.append("")
    L.append("  ".join(f"{k} {KOR[k]}" for k in SH))
    L.append("")
    pmL = pd.Period(pd.Timestamp(last_date), freq="M")
    L.append("신호 상태")
    L.append("C0 분기: SPY %.2f / TLT %.2f" % (float(w_c0.loc[pd.Timestamp(last_date), "SPX"]),
                                              float(w_c0.loc[pd.Timestamp(last_date), "B10"])))
    L.append("금 추세: %s (12개월 초과수익 %+.2f%%)" % ("켜짐" if Wg.get(pmL, 0.0) > 0 else "꺼짐",
                                                 float(exc12.get(pmL, np.nan)) * 100))
    L.append("TSMOM 부호 f: " + " ".join("%s %.2f" % (TICK[k], float(f.loc[pmL, k])) for k in f.columns))
    L.append("TSMOM 가중:  " + " ".join("%s %.3f" % (TICK[k], float(Wt.loc[pmL, k])) for k in Wt.columns))
    L.append("")
    L.append("최근 6개 결정일 (EQ3T, %)")
    for d in sorted(full["decision_date"].unique())[-6:]:
        r = full[(full["decision_date"] == d) & (full["book"] == "EQ3T")].iloc[0]
        L.append(f"{d}  " + "  ".join(f"{c} {r[c] * 100:6.2f}" for c in SH))
    L.append("")
    res = OUT / "results.json"
    if res.exists():
        import json
        try:
            lc = json.loads(res.read_text(encoding="utf-8"))["operational"]["last_c0"]
            L.append("run.py 결과와 대조: run.py 결정일 " + lc["date"] +
                     " SPY %.2f TLT %.2f, 이 장부 SPY %.2f TLT %.2f"
                     % (lc["S"], lc["B"],
                        float(w_c0.loc[pd.Timestamp(last_date), "SPX"]),
                        float(w_c0.loc[pd.Timestamp(last_date), "B10"])))
        except Exception:  # noqa: BLE001
            pass
    L.append("C0 만 사전등록 판정을 통과한 실전 책이다. EQ3T 는 후보이고, LB1G 는 2026-12-22 YJK 지시로 보드에 올렸고, 1년물 금리 급등 게이트(q283)를 얹은 판이다.")
    L.append("배율 2.086 은 Sharpe 최대(1.00)가 아니라 CAGR 을 사는 선택이다.")

    (OUT / "weights_latest.txt").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    print("")
    print("저장 " + str(OUT / "weights_monthly.csv") + "  행 %d" % len(tbl))
    print("저장 " + str(OUT / "weights_latest.csv") + "  행 %d" % len(last))
    print("저장 " + str(OUT / "weights_latest.txt"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
