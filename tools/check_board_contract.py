#!/usr/bin/env python3
"""보드 계약 검사 — 각 프로젝트가 낸 보드 파일이 서로 맞는지 본다 (2026-12-01).

계산은 하지 않는다. 이미 쓴 파일끼리 어긋난 곳만 찾는다. 프로젝트가 하나의
진입점으로 weights·equity·MDD 를 함께 내는지 확인하는 용도다.

  python tools/check_board_contract.py            # coin, quant 둘 다
  python tools/check_board_contract.py coin       # 하나만

검사 항목
  1 파일 다섯(coin)·네(quant)와 머리글 이름·순서
  2 weights_latest 의 decision_date 가 weights_monthly 의 최댓값인지
  3 gross 와 net 이 자산 칸에서 다시 센 값과 같은지 (코인·퀀트 규칙이 다르다)
  4 sleeve Σ|w_book| == alt_sleeve (coin)
  5 frontier 책 목록 == equity_daily 열
  6 frontier CAGR·MDD 를 equity_daily 에서 다시 계산해 비교 (허용 2e-4)
  7 equity_daily 끝 날짜와 frontier end 가 같은지
  8 equity_daily 열마다 끝을 보고 결정일보다 이르면 STALE 로 적는다 (오류 아님, 지연).
    1일 지연은 공표 지연으로 보고 ok 로 남긴다 (DTB3 는 하루 늦게 나온다)
  9 books.csv: 곡선 열·frontier 행·비중 장부가 그 목록과 같은지, 보드 사본이 정본과 같은지
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
WCOLS = ["decision_date", "asof", "applies_from", "book", "name", "leverage",
         "gross", "net"]
QASSETS = ["SPX", "B10", "GOLD", "COM", "USD", "CASH"]
CASSETS = ["BTC_spot", "BTC_perp", "ETH_spot", "alt_sleeve", "cash"]
FCOLS = ["book", "name", "kind", "cagr", "mdd", "calmar", "start", "end", "n_days"]
TOL_W = 2e-6
TOL_M = 2e-4

fails: list[str] = []
notes: list[str] = []


def fail(msg: str) -> None:
    fails.append(msg)
    print("  FAIL " + msg)


def note(msg: str) -> None:
    notes.append(msg)
    print("  NOTE " + msg)


def ok(msg: str) -> None:
    print("  ok   " + msg)


def head(path: Path) -> list[str]:
    with path.open(newline="", encoding="utf-8") as fh:
        return next(csv.reader(fh))


def read(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype={"decision_date": str, "asof": str,
                                    "applies_from": str, "book": str,
                                    "date": str})


def check_weights(df: pd.DataFrame, assets: list[str], proj: str, tag: str) -> None:
    """gross·net 규칙. 코인은 현금을 gross 에서 빼고, 퀀트는 현금까지 센다."""
    p = df[assets].astype(float)
    gross = df["gross"].astype(float)
    net = df["net"].astype(float)
    if proj == "coin":
        pos = p[[c for c in assets if c != "cash"]]
        g = pos.abs().sum(axis=1)
        total = p.sum(axis=1)
        bad = (g - gross).abs() > TOL_W
        if bad.any():
            fail(f"{tag} gross {gross[bad].tolist()} != Σ|자산| {g[bad].tolist()}")
        bad_t = (total - 1.0).abs() > TOL_W
        if bad_t.any():
            fail(f"{tag} 자산+현금 합 1 아님 {total[bad_t].round(6).tolist()}")
        if not (bad.any() or bad_t.any()):
            ok(f"{tag} gross·현금 합 규칙")
    else:
        g = p.abs().sum(axis=1)
        n = p.sum(axis=1)
        bad = (g - gross).abs() > TOL_W
        if bad.any():
            fail(f"{tag} gross {gross[bad].tolist()} != Σ|자산| {g[bad].tolist()}")
        bad_n = (n - net).abs() > TOL_W
        if bad_n.any():
            fail(f"{tag} net {net[bad_n].tolist()} != Σ자산 {n[bad_n].round(6).tolist()}")
        if not (bad.any() or bad_n.any()):
            ok(f"{tag} gross·net 규칙")


BCOLS = ["order", "book", "name", "kind", "color", "weights", "chart",
         "frontier", "source", "spec"]
BOARD = Path("/home/rakazo/finance-lab-board/meta")


def check_books(d: Path, proj: str, eq: pd.DataFrame, fr: pd.DataFrame, w: pd.DataFrame) -> None:
    """books.csv 한 장이 곡선·프론티어·비중 장부를 다 덮는지. 2026-12-01 정리 이후 규약."""
    bp = d / "books.csv"
    if not bp.is_file():
        fail(proj + ": books.csv 가 없다 (책 목록 정본)")
        return
    b = pd.read_csv(bp, dtype=str).fillna("")
    miss = [c for c in BCOLS if c not in b.columns]
    if miss:
        fail(proj + ": books.csv 에 %s 없음" % miss)
        return
    b["order"] = pd.to_numeric(b["order"])
    b = b.sort_values("order").reset_index(drop=True)
    for c in ("book", "name", "kind", "color", "source", "spec"):
        b[c] = b[c].astype(str).str.strip()
    names = [c for c in b["book"]]
    if len(set(names)) != len(names):
        fail(proj + ": books.csv 에 같은 book 이 두 번 있다 " + str(names))

    cols = [c for c in eq.columns if c != "date"]
    if cols != names:
        fail(proj + ": 곡선 열이 books.csv 차례와 다르다 %s 대 %s" % (cols, names))
    fb = list(fr["book"].astype(str))
    if fb != names:
        fail(proj + ": frontier 행이 books.csv 와 다르다 %s 대 %s" % (fb, names))
    stray = [x for x in w["book"].astype(str) if x not in names]
    if stray:
        fail(proj + ": weights_latest 에 books.csv 에 없는 책 %s" % stray)
    if b["color"].str.match(r"^#[0-9a-fA-F]{6}$").sum() != len(b):
        fail(proj + ": books.csv color 칸에 #rrggbb 가 아닌 값이 있다")
    if not set(b["kind"]).issubset({"strategy", "c0", "benchmark"}):
        fail(proj + ": books.csv kind 는 strategy/c0/benchmark 만 " + str(set(b["kind"])))
    if not set(b["source"]).issubset({"curve", "mix", "derived"}):
        fail(proj + ": books.csv source 는 curve/mix/derived 만 " + str(set(b["source"])))

    # 보드 사본이 정본과 같은지. 다르면 09:10 취합에서 복사를 빠뜨린 것이다.
    cp = BOARD / ("books_" + proj + ".csv")
    if BOARD.parent.is_dir():
        if not cp.is_file():
            fail(proj + ": 보드 사본이 없다 " + str(cp))
        elif cp.read_text(encoding="utf-8") != bp.read_text(encoding="utf-8"):
            fail(proj + ": 보드 사본이 정본과 다르다. 09:10 취합에서 복사가 빠졌다")
    ok(proj + ": books.csv %d권, 곡선·프론티어·비중 장부와 일치" % len(names))


def check(proj: str) -> None:
    bd = REPO / "projects" / proj / "knowledge" / "board"
    print(f"\n== {proj}  {bd.relative_to(REPO)}")
    need = ["weights_latest.csv", "weights_monthly.csv", "equity_daily.csv",
            "frontier.csv"] + (["sleeve_latest.csv"] if proj == "coin" else [])
    miss = [n for n in need if not (bd / n).is_file()]
    if miss:
        fail(f"없는 파일 {miss}")
        return
    assets = CASSETS if proj == "coin" else QASSETS
    for n in ("weights_latest.csv", "weights_monthly.csv"):
        got = head(bd / n)
        want = WCOLS + assets
        if got != want:
            fail(f"{n} 머리글 {got} != {want}")
        else:
            ok(f"{n} 머리글")
    fd = head(bd / "frontier.csv")
    if fd != FCOLS:
        fail(f"frontier.csv 머리글 {fd} != {FCOLS}")

    wl = read(bd / "weights_latest.csv")
    wm = read(bd / "weights_monthly.csv")
    if wl.empty or wm.empty:
        fail("weights 비었음")
        return
    dmax = str(wm["decision_date"].max())
    dlat = str(wl["decision_date"].max())
    if dlat != dmax:
        fail(f"weights_latest {dlat} != weights_monthly 최대 {dmax}")
    else:
        ok(f"결정일 {dlat} 최신")

    check_weights(wl, assets, proj, "latest")
    latest_keys = set(dlat + "|" + wl["book"].astype(str))
    keys = wm["decision_date"].astype(str) + "|" + wm["book"].astype(str)
    mrows = wm[keys.isin(latest_keys)]
    if len(mrows) != len(wl):
        fail(f"monthly 최신행 {len(mrows)} != latest {len(wl)}")
    else:
        check_weights(mrows, assets, proj, "monthly 최신행")

    if proj == "coin":
        sl = read(bd / "sleeve_latest.csv")
        w = sl["w_book"].astype(float)
        sig = float(w[w > 0].sum() + w[w < 0].sum())
        for df, tag in ((wl, "latest"), (mrows, "monthly 최신행")):
            net = float(df["net"].astype(float).iloc[0])
            if abs(net - sig) > 1e-5:
                fail(f"{tag} net {net:.6f} != 슬리브 방향 합 {sig:.6f}")
        if all("net" not in f for f in fails):
            ok(f"net == 슬리브 방향 합 {sig:.6f}")
        sw = float(sl["w_book"].astype(float).abs().sum())
        alt = float(wl["alt_sleeve"].astype(float).max())
        if abs(sw - alt) > 1e-5:
            fail(f"sleeve Σ|w_book| {sw:.6f} != alt_sleeve {alt:.6f}")
        else:
            ok(f"sleeve Σ|w_book| {sw:.6f} == alt_sleeve")
        if str(sl["date"].min())[:10] > str(wl["asof"].min())[:10]:
            note(f"sleeve date {sl['date'].min()} 가 asof {wl['asof'].min()} 보다 뒤")

    eq = read(bd / "equity_daily.csv").set_index("date")
    fr = read(bd / "frontier.csv")
    eqcols = list(eq.columns)
    if sorted(fr["book"].astype(str)) != sorted(eqcols):
        fail(f"frontier 책 {sorted(fr['book'])} != equity 열 {sorted(eqcols)}")
    else:
        ok(f"frontier 책 {len(fr)}개 == equity 열")

    # 연수 규약: 퀀트 frontier_csv 는 행수/252, 코인 export_board 는 (end-start).days/365.25
    # (+1 없음. 첫 행은 1.0 기준행이라 그날 수익이 없다. 2026-12-07 확정)
    verw = 252.0 if proj == "quant" else 365.25
    mism = 0
    for r in fr.itertuples():
        s = pd.to_numeric(eq[r.book], errors="coerce").dropna()
        if s.empty:
            fail(f"{r.book} 곡선 비었음")
            continue
        base, last = float(s.iloc[0]), float(s.iloc[-1])
        if proj == "quant":
            yrs = len(s) / 252.0
        else:
            yrs = (pd.Timestamp(s.index[-1]) - pd.Timestamp(s.index[0])).days / verw
        cagr = (last / base) ** (1.0 / yrs) - 1.0 if yrs > 0 else np.nan
        mdd = float((s / s.cummax() - 1.0).min())
        if abs(mdd) < 1e-5:
            mdd = 0.0
        if abs(cagr - float(r.cagr)) > TOL_M or abs(mdd - float(r.mdd)) > TOL_M:
            mism += 1
            fail(f"{r.book} frontier {r.cagr:.4f}/{r.mdd:.4f} != 곡선 "
                 f"{cagr:.4f}/{mdd:.4f}")
        if str(r.end)[:10] != str(s.index[-1])[:10]:
            mism += 1
            fail(f"{r.book} frontier end {r.end} != 곡선 끝 {s.index[-1]}")
    if not mism:
        ok("frontier CAGR·MDD·끝날짜가 곡선과 일치")

    check_books(bd, proj, eq, fr, wl)

    # 열별 곡선 끝. 파일 마지막 index 만 보면 늦은 열(BTC 코어 처럼 원자료가
    # 따로 도는 책)이 file 끝에 가려 안 드러난다.
    dec = dlat[:10]
    eqend = str(eq.index[-1])[:10]
    lag = []
    for c in eqcols:
        s = pd.to_numeric(eq[c], errors="coerce").dropna()
        if s.empty:
            continue
        e = str(s.index[-1])[:10]
        if e < dec:
            lag.append((c, e, (pd.Timestamp(dec) - pd.Timestamp(e)).days))
    # 1일 지연은 오류가 아니다. 현금 계열(DTB3)은 미 재무부 공표가 하루 늦어 09:05
    # 실행 시각에 그날 값이 아직 없다. 이걸 NOTE 로 세면 매일 NOTE 하나가 쌓여
    # 진짜 지연(R0131 4일, C032 31일)이 묻힌다. 1일은 ok 줄로만 남긴다.
    minor = [x for x in lag if x[2] <= 1]
    lag = [x for x in lag if x[2] > 1]
    if not lag and not minor:
        ok(f"모든 곡선 열이 결정일 {dec} 까지 옴 ({len(eqcols)}열)")
    elif not lag:
        for c, e, g in minor:
            ok(f"{c} 곡선 끝 {e}, 결정일 {dec} 보다 {g}일 이르다 (공표 지연 범위, 오류 아님)")
    elif len(lag) + len(minor) == len(eqcols):
        gap = (pd.Timestamp(dec) - pd.Timestamp(eqend)).days
        note(f"곡선 전체가 {eqend} 에서 끝난다, 결정일 {dec} 보다 {gap}일 이르다 (STALE)")
    else:
        for c, e, g in lag:
            note(f"{c} 곡선 끝 {e} 가 결정일 {dec} 보다 {g}일 이르다 (STALE)")
        for c, e, g in minor:
            ok(f"{c} 곡선 끝 {e}, 결정일 {dec} 보다 {g}일 이르다 (공표 지연 범위, 오류 아님)")


def main() -> int:
    projs = sys.argv[1:] or ["coin", "quant"]
    for p in projs:
        check(p)
    print("\n요약: FAIL %d, NOTE %d" % (len(fails), len(notes)))
    for f in fails:
        print("  - " + f)
    for n in notes:
        print("  · " + n)
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
