#!/usr/bin/env python3
"""일별 누적 자산지수 — 보드 그림용 (지시 12 후속, 2026-11-29).

보드가 읽는 파일
  projects/quant/knowledge/board/equity_daily.csv
  헤더: date + books.csv 의 book 을 order 순으로 (2026-12-01 정리, 고정 목록 없앰)
  date 는 YYYY-MM-DD 일별. 각 열은 그 책의 첫 행에서 1.0 으로 맞춘 누적 자산지수.

무엇을 계산하나
  새 백테스트가 아니다. q037/q052 와 같은 엔진, 같은 비용 규약으로 곡선만
  내보낸다. 일별 경로는 q054 가 쓴 그 기계를 그대로 재사용한다.
    B0   SPX TR 바이앤홀드          A.simulate, 월 목표 SPX 1.0
    B1   60/40 (SPX 0.6 + B10 0.4)  A.simulate, 월 리밸런스
    C0   c0_books(0) C0 카드        A.simulate 그대로(배율 1.0)
    EQ3T (1/3 C0 + 1/3 금 + 1/3 TSMOM) x 고정 2.086
    LB1  (1/2 C0 + 1/2 TSMOM x k)      x 고정 1.64
         k = 0.08 / T 다리 36개월 변동성, 상한 3 (q074 채택, YJK 2026-12-05).
         q075 에서 배율 1.88 은 시가 증거금 최저 26.06% 로 미달, 30% 를 지키는
         최대가 1.64 였다.
  회전 비용은 다섯 열 모두 0 이다(q054 규약). 월별 표는 5bp 를 물리는데 그 차이는
  CAGR 0.03%p 안쪽이다. 조달만 배율에 붙인다.
  EQ3T·LB1 의 일별 다리는 q054.daily_assets 가 만든다(금 월 gross x 일별 금,
  TSMOM 월 비중 x 일별 자산). 배율 고정이라 전환 비용은 0 이고, 조달은
  t-bill + 2.0%/년 x (L-1) 이다. q052/q054 의 "고정 2.086" 과 같은 규약.

창
  곡선 끝은 기본으로 지난달 마지막 거래일이다(2026-12-01 계약). c0_lib 의 일별
  패널 끝(2026-11-12)도 그 실행에만 환경변수로 늘린다. 실험 기본값은 그대로라
  q037/q052 를 다시 돌려도 값이 안 바뀐다.

검산
  창을 늘려도 q054 창 끝(2026-08-31)까지 잘라 낸 CAGR·MDD 가 q054 발표값과
  0.02%p 안쪽이어야 한다. 어긋나면 SystemExit 으로 멈춘다. 공표 곡선이 검증
  없이 길어지지 않게 하는 잠금장치다.

쓰는 법
  python projects/quant/code/equity_daily.py
  python projects/quant/code/equity_daily.py --hi 2026-08-31     # 검증 창 그대로
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "projects/quant/lib"))
sys.path.insert(0, str(REPO / "projects/quant/experiments/q051_turnover_cost"))

BP = 5.0
LO = "2004-01-01"
LEV = 2.086
# 책별 배율. LB1 은 q074/q075 사양(T′ k, 배율 1.64)으로 2026-12-05 부터.
# 2026-12-13 YJK: 레버리지 총 상한 2배. 평균 gross 2.0이 되는 배율
LEV_BY_BOOK = {"EQ3T": 1.761, "LB1": 1.61, "LB1A": 1.61, "LB1G": 1.61}
VOL_K_TGT, VOL_K_CAP = 0.08, 3.0
# q188(2026-12-10 채택) 총노출 상한. weights.py 와 같은 식으로 T 다리 k를 자른다.
GROSS_CAP = None   # q191(2026-12-11): 증거금 전제 철회로 상한 해제
BOOKS = REPO / "projects/quant/knowledge/board/books.csv"
BCOLS = ["order", "book", "name", "kind", "color", "weights", "chart",
         "frontier", "source", "spec"]
# 곡선을 만드는 다리. books.csv 의 mix spec 은 이 이름들을 가리킨다.
LEGS = ["B0", "B1", "C0", "C0A"]
_CACHE = None


def books() -> pd.DataFrame:
    """books.csv 를 order 순으로. 보드·프론티어와 같은 파일을 본다(2026-12-01 정리)."""
    global _CACHE
    if _CACHE is not None:
        return _CACHE
    if not BOOKS.is_file():
        raise SystemExit("책 목록이 없습니다: " + str(BOOKS))
    b = pd.read_csv(BOOKS, dtype=str).fillna("")
    miss = [c for c in BCOLS if c not in b.columns]
    if miss:
        raise SystemExit("books.csv 에 %s 가 없습니다" % miss)
    b = b[BCOLS].copy()
    b["order"] = pd.to_numeric(b["order"])
    b = b.sort_values("order").reset_index(drop=True)
    for c in ("book", "name", "kind", "color", "source", "spec"):
        b[c] = b[c].astype(str).str.strip()
    _CACHE = b
    return b


def head() -> list:
    return ["date"] + list(books()["book"])


def mix_spec(spec: str, book: str) -> dict:
    """'C0=1/3;G=1/3;T=1/3' 를 {다리: 비중} 으로. 1/3 같은 분수를 그대로 쓴다."""
    from fractions import Fraction
    out = {}
    for part in str(spec).split(";"):
        part = part.strip()
        if not part:
            continue
        if "=" not in part:
            raise SystemExit("%s: mix spec 을 못 읽겠습니다 %r" % (book, spec))
        k, v = part.split("=", 1)
        k = k.strip()
        if k not in LEGS + ["G", "T", "T_k"]:
            raise SystemExit("%s: 모르는 다리 %s" % (book, k))
        out[k] = float(Fraction(v.strip()))
    if not out:
        raise SystemExit("%s: mix spec 이 비었습니다" % book)
    return out
# 기준 구간(2026-08-31) 값. 집행 규약마다 다르다.
#   1 = 결정일 다음 거래일 종가 (q054 발표값, 2026-12-02 이전 정본)
#   0 = 결정일 종가 (MOC, 2026-12-02 이후 정본)
CHECK = {
    1: {"EQ3T": (15.33, -29.98), "LB1": (14.03, -29.82)},
    0: {"EQ3T": (14.02, -23.65), "LB1": (16.17, -24.48)},  # 2026-12-15 LB1 롱 평균 2.2배(1.61, 이전 1.47은 롱 2.00배)
}
TOL = 0.02
# q054 가 검증한 창 끝. 창을 늘려도 이 날까지의 구간은 같은 값을 내야 한다.
ANCHOR = "2026-08-31"
RAW = REPO / "data/raw"


def _prev_month_end(px: Path) -> str:
    """한국 날짜 기준 지난달 마지막 거래일. 자료가 거기까지 없으면 있는 마지막 날."""
    if not px.exists():
        return ANCHOR
    s = pd.to_datetime(pd.read_csv(px, usecols=["date"])["date"]).dropna().sort_values()
    today = pd.Timestamp.now(tz="Asia/Seoul").tz_localize(None).normalize()
    cut = today.replace(day=1) - pd.Timedelta(days=1)
    s = s[s <= cut]
    return ANCHOR if s.empty else str(s.iloc[-1].date())


# 곡선 끝은 지난달 마지막 거래일로 자동으로 잡는다(2026-12-01 보드 계약).
# c0_lib 의 일별 패널도 같은 날까지 늘리되, 실험 기본값(2026-11-12)은 건드리지 않고
# 이 실행에만 환경변수로 연장한다.
HI = os.environ.get("C0_END") or _prev_month_end(RAW / "sp500_tr_yahoo_1d.csv")
os.environ["C0_END"] = HI
os.environ.setdefault("C0_LIVE_TAIL", "1")
# 집행 시점. q057 이 다리별 불일치를 확인했고, YJK 가 MOC 집행 가능을 확인해
# 2026-12-02 부터 C0 도 결정일 종가 체결로 통일한다. 기존 규약은 C0_EXE_LAG=1.
os.environ.setdefault("C0_EXE_LAG", "0")
EXE_LAG = int(os.environ["C0_EXE_LAG"])

import c0_lib as A  # noqa: E402
import c0_books as Q6B  # noqa: E402
import sleeves as S  # noqa: E402


def load_q54():
    """q054 run.py 를 별도 이름으로 올린다. q054 폴더를 sys.path 에 넣으면
    그 안의 `import run as Q51` 이 자기 자신을 잡아 tsmom_weights 를 못 찾는다."""
    import importlib.util
    p = REPO / "projects/quant/experiments/q054_daily_brake/run.py"
    spec = importlib.util.spec_from_file_location("q54_daily_brake", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


SEC = REPO / "data/raw/sector_spdr_1d_20261113"
SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]


def breadth(cal: pd.DatetimeIndex) -> pd.Series:
    """q203 A 의 브레드스: 9개 SPDR 섹터 조정종가가 200일선 위인 비율."""
    out = []
    for c in SECTORS:
        px = pd.read_csv(SEC / (c + ".csv"), parse_dates=["date"]).set_index("date")["adjclose"]
        px = px.reindex(cal).ffill()
        ma = px.rolling(200, min_periods=200).mean()
        out.append((px > ma).astype(float).where(ma.notna()))
    return pd.concat(out, axis=1).mean(axis=1)


RATE_GATE = REPO / "data/raw/dgs1_fred_20261220.csv"
GATE_WIN, GATE_MINOBS, GATE_FFILL, GATE_K = 63, 252, 5, 0.50


def rate_gate(idx: pd.DatetimeIndex) -> np.ndarray:
    """q283 채택 1년물 금리 급등 게이트 f. DGS1 63거래일 차이 확장창 z(최소 252관측,
    ddof=0), f=clip(z,0,2)/2, 거래일 격자 ffill(limit=5), 결측 0. 하루 지연은 부르는 쪽에서 건다."""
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
    out = f.reindex(idx).ffill(limit=GATE_FFILL)
    return np.nan_to_num(out.to_numpy(float), nan=0.0)


def metrics(r: np.ndarray, tb: np.ndarray) -> tuple[float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return round(cagr, 2), round(mdd, 2)


def build(lo: str = LO, hi: str | None = None) -> tuple[pd.DataFrame, dict]:
    hi = HI if hi is None else str(hi)
    if hi > HI:
        raise SystemExit("곡선 끝 " + hi + " 이 일별 패널 끝 " + HI + " 보다 뒤다")
    Q54 = load_q54()  # q054 의 일별 기계(검증된 것). 폴더를 sys.path 에 넣지 않는다.

    b0 = Q6B.monthly_books(0)
    D0 = pd.DatetimeIndex(b0["m"]["D"])

    # B0 · B1 — q037 과 같은 방식(월 목표, 일별 수익, 편도 5bp)
    # 벤치마크는 기존 규약(결정일 다음 거래일 종가)을 유지한다. 60/40 의 월 리밸런싱
    # 시점을 하루 옮기면 B1 이 8.11 → 7.82 로 움직여 비교 기준이 바뀐다.
    os.environ["C0_EXE_LAG"] = "1"
    A.COST_BPS = 0.0
    b0r = A.simulate(Q6B.ASSETS[["SPX"]], pd.DataFrame([{"SPX": 1.0}] * len(D0), index=D0),
                     fin_mode="tb")["r"]
    b1r = A.simulate(Q6B.ASSETS[["SPX", "B10"]],
                     pd.DataFrame([{"SPX": 0.6, "B10": 0.4}] * len(D0), index=D0),
                     fin_mode="tb")["r"]

    # C0 · 슬리브 다리 — q054 규약(비용 0, 배율 경로에서 조달)
    # 여기서부터는 당일 종가 집행(q057 A안, MOC).
    os.environ["C0_EXE_LAG"] = str(EXE_LAG)
    A.COST_BPS = 0.0
    D = Q54.daily_assets(S.tb_month())
    idx = D["tb"].index
    c0 = A.simulate(Q6B.ASSETS[["SPX", "B10"]], b0["C0"], fin_mode="tb")["r"]
    c0.index = pd.DatetimeIndex(c0.index)

    sel = (idx >= lo) & (idx <= hi)
    idx = idx[sel]
    tb = D["tb"].reindex(idx).fillna(0.0).to_numpy(float)
    # T′ 다리: T 노출에 k 를 곱한다(k = 0.08 / 36개월 변동성, 상한 3, 한 달 지연).
    full = pd.DatetimeIndex(D["tb"].index)
    tb_f = D["tb"].reindex(full).fillna(0.0)
    tex_f = D["T"].reindex(full).ffill().fillna(0.0) - tb_f
    per_f = pd.PeriodIndex(full, freq="M")
    texm = tex_f.groupby(per_f).apply(lambda x: (1.0 + x).prod() - 1.0)
    vol36 = texm.rolling(36, min_periods=24).std() * np.sqrt(12.0)
    kk = (VOL_K_TGT / vol36).clip(upper=VOL_K_CAP)
    kk.index = pd.PeriodIndex(kk.index, freq="M")

    kd = kk.shift(1).reindex(per_f).ffill().fillna(1.0)
    Kv = pd.Series(np.asarray(kd, dtype=float), index=full)

    if GROSS_CAP is not None:
        # 총노출 상한(q188): 0.5*(S+B) + 0.5*k*Σ|wT| <= GROSS_CAP.
        # 결정일(월말) 값으로 k를 자르고 다음 달에 적용한다(k 자체와 같은 지연).
        Wt_m, _, _ = Q54.Q51.tsmom_weights(S.tb_month())
        Wt_m.index = pd.PeriodIndex(Wt_m.index, freq="M")
        gT_m = Wt_m.abs().sum(axis=1)
        c0m = b0["C0"].copy()
        c0m.index = pd.DatetimeIndex(c0m.index)
        gC0 = c0m[["SPX", "B10"]].abs().sum(axis=1)
        gC0_m = gC0.groupby(pd.PeriodIndex(gC0.index, freq="M")).last()
        kk_m = (VOL_K_TGT / vol36).clip(upper=VOL_K_CAP)          # 결정일 값, 지연 전
        lim_m = ((2.0 * GROSS_CAP - gC0_m.reindex(gT_m.index)) / gT_m.replace(0.0, np.nan))
        k_eff_m = np.minimum(kk_m.reindex(gT_m.index), lim_m)
        k_eff_m = k_eff_m.fillna(kk_m.reindex(gT_m.index))
        kd = k_eff_m.shift(1).reindex(per_f).ffill().fillna(1.0)
        Kv = pd.Series(np.asarray(kd, dtype=float), index=full)

    D["T_k"] = tb_f + Kv * tex_f

    C = {c: D[c].reindex(idx).ffill().fillna(0.0).to_numpy(float) for c in ("C0", "G", "T", "T_k")}

    legs = {"B0": b0r.reindex(idx).fillna(0.0).to_numpy(float),
            "B1": b1r.reindex(idx).fillna(0.0).to_numpy(float),
            "C0": c0.reindex(idx).ffill().fillna(0.0).to_numpy(float)}
    b = books()
    mixes = {r.book: mix_spec(r.spec, r.book)
             for r in b.itertuples() if r.source == "mix"}
    # LB1 은 보드 책에서 빠졌지만 LB1A 가 그 다리를 쓴다(2026-12-20). 안 보이게 계산만 한다.
    if "LB1" not in mixes and ("LB1A" in set(b["book"]) or "LB1G" in set(b["book"])):
        mixes["LB1"] = mix_spec("C0=1/2;T_k=1/2", "LB1")
    for bk in b.loc[b["source"] == "curve", "book"]:
        if bk not in legs:
            raise SystemExit("books.csv 의 %s 를 만드는 코드가 없습니다" % bk)
    diag: dict = {"window": [str(idx[0].date()), str(idx[-1].date())], "days": int(len(idx)), "books": {}}
    for nm, w in mixes.items():
        M = sum(w[c] * C[c] for c in w)
        lev = LEV_BY_BOOK.get(nm, LEV)
        saved = Q54.LEV_HI
        Q54.LEV_HI = lev
        r, _, _ = Q54.path(M, tb, np.ones(len(M)), "fixed")
        Q54.LEV_HI = saved
        legs[nm] = r
        cagr, mdd = metrics(r, tb)
        diag["books"][nm] = {"cagr": cagr, "mdd": mdd, "lev": lev, "days": int(len(r))}

    # LB1A (q203 A, 2026-12-20 보드 올림): LB1 + 1/2(C0' − C0).
    # C0' 는 주식 wS×f, 10년물 1−wS×f. 2026-12-21 YJK 지시로 정렬을 엔진
    # (c0_lib.simulate) 기준으로 고쳤다: 결정일 종가에 정한 목표 비중은 다음
    # 거래일 수익부터 적용한다. 그 전에는 결정일 당일 수익에 f 를 먼저 적용하는
    # 하루 앞섬이 있었고(q209 진단, 보드 15.55/−21.39 대 엔진 정렬 15.21/−23.39)
    # 그 값으로 이번 밤 게이트들을 쟀다.
    need_lb1a = "LB1A" in set(b["book"])
    need_lb1g = "LB1G" in set(b["book"])
    if need_lb1a or need_lb1g:
        cal = pd.DatetimeIndex(A.CAL)
        f_all = breadth(cal)
        dts = pd.DatetimeIndex(b0["C0"].index)
        f_dec = f_all.reindex(dts).ffill().fillna(0.5).to_numpy(float)
        wS_dec = b0["C0"]["SPX"].to_numpy(float)
        A.COST_BPS = 0.0
        tgt = pd.DataFrame({"SPX": wS_dec * f_dec,
                            "B10": np.clip(1.0 - wS_dec * f_dec, 0.0, None)}, index=dts)
        c0p = A.simulate(Q6B.ASSETS[["SPX", "B10"]], tgt, fin_mode="tb")["r"]
        c0p.index = pd.DatetimeIndex(c0p.index)
        r_c0a = np.array(c0p.reindex(idx).to_numpy(float), dtype=float)
        r_c0a[0] = 0.0
        legs["LB1A"] = legs["LB1"] + 0.5 * (r_c0a - legs["C0"])
        if need_lb1a:
            cagr, mdd = metrics(legs["LB1A"], tb)
            diag["books"]["LB1A"] = {"cagr": cagr, "mdd": mdd,
                                     "lev": LEV_BY_BOOK["LB1A"], "days": int(len(idx))}
        if need_lb1g:
            # LB1G (2026-12-22 YJK 지시): LB1A 에 1년물 금리 급등 게이트(q283, κ=0.50)를 얹는다.
            # q283 정의 그대로: 거래일 t 의 f 는 t-1 까지의 값(f_{t-1}), 배율 1-0.50 f.
            # 게이트를 켠 날의 줄어든 노출만큼은 현금(수익 0)으로 본다(q283·q292 계산과 같다).
            f_g = rate_gate(idx)
            f_prev = np.concatenate([[0.0], f_g[:-1]])
            legs["LB1G"] = legs["LB1A"] * (1.0 - GATE_K * f_prev)
            cagr, mdd = metrics(legs["LB1G"], tb)
            diag["books"]["LB1G"] = {"cagr": cagr, "mdd": mdd,
                                     "lev": LEV_BY_BOOK["LB1G"], "days": int(len(idx))}

    # 검산: q054 창 끝(2026-08-31)까지 잘라 낸 값이 발표값과 같아야 한다. 창을 늘려도
    # 이 구간은 그대로다. 어긋나면 여기서 멈춘다.
    k = int(idx.searchsorted(pd.Timestamp(ANCHOR), side="right")) - 1
    diag["anchor"] = {"date": ANCHOR, "checked": False, "max_abs_diff": None, "books": {}}
    if k >= 0:
        worst = 0.0
        for nm, ref in CHECK.get(EXE_LAG, {}).items():
            if nm not in legs:
                continue
            cagr, mdd = metrics(legs[nm][:k + 1], tb[:k + 1])
            d = max(abs(cagr - ref[0]), abs(mdd - ref[1]))
            worst = max(worst, d)
            diag["anchor"]["books"][nm] = {"cagr": cagr, "mdd": mdd,
                                           "ref": list(ref), "diff": round(d, 2)}
            if d > TOL:
                raise SystemExit(f"{nm} 기준 구간 검산 실패: {cagr}/{mdd} 대 q054"
                                 f" {ref[0]}/{ref[1]}")
        diag["anchor"]["checked"] = bool(CHECK.get(EXE_LAG))
        diag["anchor"]["exe_lag"] = EXE_LAG
        diag["anchor"]["max_abs_diff"] = round(worst, 2) if CHECK.get(EXE_LAG) else None

    # 각 열의 첫 행을 1.0 으로 맞춘 누적 자산지수
    out = pd.DataFrame(index=idx)
    for nm in b["book"]:
        r = legs[nm]
        eq = np.empty(len(r))
        eq[0] = 1.0
        eq[1:] = np.cumprod(1.0 + r[1:])
        out[nm] = eq
    for nm in b.loc[b["source"] == "curve", "book"]:
        diag["books"].setdefault(nm, {}).update(dict(zip(("cagr", "mdd"), metrics(legs[nm], tb))))
    return out, diag


def write(frame: pd.DataFrame, path: Path) -> None:
    d = frame.copy()
    h = head()
    d.insert(0, "date", d.index.strftime("%Y-%m-%d"))
    for c in h[1:]:
        d[c] = d[c].map(lambda v: ("%.6f" % float(v)))
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(d[h].to_csv(index=False), encoding="utf-8")
    tmp.replace(path)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lo", default=LO)
    ap.add_argument("--hi", default=None, help="곡선 끝. 기본은 지난달 마지막 거래일")
    ap.add_argument("--out", default=str(REPO / "projects/quant/knowledge/board"))
    a = ap.parse_args()
    frame, diag = build(a.lo, a.hi)
    path = Path(a.out) / "equity_daily.csv"
    write(frame, path)
    print("곡선", diag["window"][0], "~", diag["window"][1], diag["days"], "행")
    an = diag.get("anchor", {})
    if an.get("checked"):
        print("검산 %s 까지 q054 대조: 최대 차이 %s%%p (허용 %s)"
              % (an["date"], an["max_abs_diff"], TOL))
        for nm, v in an["books"].items():
            print("  %-4s %6.2f / %7.2f  대 q054 %6.2f / %7.2f  차이 %s"
                  % (nm, v["cagr"], v["mdd"], v["ref"][0], v["ref"][1], v["diff"]))
    else:
        print("검산 건너뜀: 곡선이 " + ANCHOR + " 에 못 미친다")
    for nm, v in diag["books"].items():
        print("  %-4s CAGR %6.2f  MDD %7.2f  배율 %s" % (nm, v.get("cagr", float("nan")),
                                                         v.get("mdd", float("nan")), v.get("lev", 1.0)))
    print("썼다:", path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
