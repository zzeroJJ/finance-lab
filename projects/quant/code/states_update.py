"""R468 상태 원장(states_asof.csv)을 갱신한다. ALFRED API 키 없이 돈다.

ALFRED 공개 다운로드(series/downloaddata)는 폼 POST 한 번으로 그 계열의
'리얼타임 구간별 관측'(realtime_start, realtime_end, observation_date, value) 전문을
zip CSV 로 준다. 키도 헤더도 필요 없다(헤더를 붙이면 응답이 멈추는 서버라 UA 를 보내지 않는다).

  python states_update.py              # 원장 받아 states_asof.csv 새로 씀
  python states_update.py --reuse      # cache/vintages 의 원장 재사용(네트워크 안 탐)
  python states_update.py --vintages cache/vintages --out states_asof.csv

전제: cache/raw 에 c0_latest.py 가 받은 자료가 있어야 한다(결정일 목록을 거기서 낸다).
      없으면 `python c0_latest.py` 를 먼저 한 번 돌린다.
"""
from __future__ import annotations

import argparse
import csv
import io
import os
import sys
import types
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

# 한국어 윈도우 콘솔(cp949)에서 특수문자로 죽지 않게 한다. 인코딩은 그대로 두고
# cp949 가 못 쓰는 글자만 ? 로 바꾼다. 파일 마지막에 닿는 출력도 안전하다.
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(errors="replace")
    except Exception:  # noqa: BLE001
        pass

try:
    import pandas as pd
    import numpy as np
except ImportError:
    raise SystemExit("pandas/numpy 가 없다. python -m pip install pandas numpy")

HERE = Path(__file__).resolve().parent
_here = Path(__file__).resolve()
ROOT = next((p for p in _here.parents if (p / "projects/quant/code/c0_lib.py").exists()), None)
CODE = HERE if ROOT is None else ROOT / "projects/quant/code"
LIB = CODE / "c0_lib.py"
LATEST = CODE / "c0_latest.py"
CACHE = Path(os.environ.get("C0_CACHE", str(CODE / "cache" if ROOT is None
                                       else Path.home() / ".cache/finance-lab/c0-live")))

SERIES = {
    "INDPRO": "indpro_alfred_vintages.csv",
    "CPIAUCSL": "cpiaucsl_alfred_vintages.csv",
}
PAGE = "https://alfred.stlouisfed.org/series/downloaddata?seid={sid}"
BAD = {(0, 2), (2, 2)}
COLS = ["decision_date", "month", "ind_mom", "cpi_mom", "g", "p", "state", "bad"]


# ---------------- ALFRED 공개 다운로드 ----------------
def _get(url: str, data: bytes | None = None, timeout: int = 180) -> bytes:
    # UA 를 보내면 서버가 응답을 멈춘다. 요청은 헤더 없이 나간다.
    req = urllib.request.Request(url, data=data, method="POST" if data is not None else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def _form_fields(page: str) -> tuple[str, list[str]]:
    import re
    i = page.find("form_selected_vintage_dates")
    j = page.find("</select>", i)
    vints = re.findall(r'option value="([0-9]{4}-[0-9]{2}-[0-9]{2})"', page[i:j])
    span = re.findall(r'name="form\[obs_start_date\]"[^>]*value="([0-9-]+)"', page)
    span2 = re.findall(r'name="form\[obs_end_date\]"[^>]*value="([0-9-]+)"', page)
    start = span[0] if span else "1900-01-01"
    end = span2[0] if span2 else "9999-12-31"
    return start, end, vints


def fetch_ledger(sid: str, dest: Path, refresh: bool) -> Path:
    if dest.exists() and not refresh:
        print(f"  [cache] {dest.name}")
        return dest
    page = _get(PAGE.format(sid=sid)).decode("utf-8", "replace")
    start, end, vints = _form_fields(page)
    if not vints:
        raise SystemExit(sid + ": 빈티지 목록을 페이지에서 못 찾았다. ALFRED 화면이 바뀌었는지 확인 필요")
    pairs = [("form[obs_start_date]", start), ("form[obs_end_date]", end),
             ("form[units]", "lin"), ("form[file_type]", "1"),  # 1 = Observations by Real-Time Period
             ("form[file_format]", "csv"), ("form[download_data]", "")]
    pairs += [("form[selected_vintage_dates][]", v) for v in vints]
    blob = _get(PAGE.format(sid=sid), urllib.parse.urlencode(pairs).encode())
    if not blob.startswith(b"PK"):
        raise SystemExit(sid + ": zip 이 아니라 HTML 이 돌아왔다. 빈티지 선택이 비었을 가능성")
    z = zipfile.ZipFile(io.BytesIO(blob))
    name = [n for n in z.namelist() if n.endswith(".csv")][0]
    # 값은 ALFRED 가 준 문자열 그대로 쓴다(반올림하면 등록 원장과 어긋난다).
    d = pd.read_csv(z.open(name), dtype=str)
    d.columns = ["observation_date", "value", "realtime_start", "realtime_end"]
    d = d[["realtime_start", "realtime_end", "observation_date", "value"]]
    d["realtime_end"] = d["realtime_end"].fillna("9999-12-31")
    # 개정 없는 빈티지의 빈 값은 등록 원장과 같이 "." 로 남긴다(계산할 때 걸러진다).
    d["value"] = d["value"].fillna(".")
    dest.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(dest, index=False)
    print(f"  [ok] {sid} 빈티지 {len(vints)}개 -> {dest.name} {len(d)}행 "
          f"({d['realtime_start'].min()}~{d['realtime_start'].max()})")
    return dest


def load_vintages(fn: Path) -> pd.DataFrame:
    d = pd.read_csv(fn, dtype=str)
    d.columns = [c.strip().lower() for c in d.columns]
    d = d[d["value"].astype(str).str.strip().isin([".", "", "nan"]) == False].copy()  # noqa: E712
    d["value"] = d["value"].astype(float)
    # ALFRED 가 열린 빈티지에 쓰는 9999-12-31 은 nanosecond Timestamp 범위를 넘는다.
    # coerce 로 NaT 로 만든 뒤 Timestamp.max 로 채운다. 비교에서 그 값의 뜻은
    # "결정일보다 나중에 끝난다"뿐이라 결과에 영향이 없다. 다른 날짜가 걸리면 멈춘다.
    raw_end = d["realtime_end"].astype(str).str.strip()
    for c in ("realtime_start", "realtime_end", "observation_date"):
        d[c] = pd.to_datetime(d[c], format="%Y-%m-%d", errors="coerce")
    open_rows = d["realtime_end"].isna()
    if not (raw_end[open_rows] == "9999-12-31").all():
        raise SystemExit("realtime_end 에 9999-12-31 외에 읽히지 않는 날짜가 있다")
    d["realtime_end"] = d["realtime_end"].fillna(pd.Timestamp.max)
    if d["realtime_start"].isna().any() or d["observation_date"].isna().any():
        raise SystemExit("realtime_start·observation_date 에 읽히지 않는 날짜가 있다")
    return d.sort_values("realtime_start")


# ---------------- q007 과 같은 as-of 상태 ----------------
def asof_levels(d: pd.DataFrame, day: pd.Timestamp) -> pd.Series:
    """결정일 D 의 레벨 = realtime_start <= D 인 행 가운데 관측별 마지막 값.

    realtime_end 로 자르지 않는다(q008). ALFRED 는 1994-02-17 이전 CPIAUCSL 빈티지에
    최근 15~16개월만 보관하므로 realtime_end 필터를 쓰면 그 이전 결정일에서 관측이
    16~19개로 잘려 전년비를 못 만든다(1990-02-21: 230개 중 16개). 개정이 아직 원장에
    들어오지 않은 관측은 마지막으로 알려진 값을 쓴다. 모두 D 이전에 발표된 값이다.
    """
    first = d["realtime_start"].min()
    if day < first:
        sub = d[d["realtime_start"] == first]
        sub = sub[sub["observation_date"] <= day - pd.DateOffset(months=2)]
    else:
        sub = d[d["realtime_start"] <= day]
    if sub.empty:
        return pd.Series(dtype=float)
    sub = sub.sort_values("realtime_start").drop_duplicates("observation_date", keep="last")
    return sub.set_index("observation_date")["value"].sort_index()


def yoy_at(levels: pd.Series, obs: pd.Timestamp) -> float:
    back = obs - pd.DateOffset(months=12)
    if obs in levels.index and back in levels.index:
        return float(levels[obs] / levels[back] - 1.0)
    return np.nan


def mom_at(d: pd.DataFrame, day: pd.Timestamp) -> float:
    lv = asof_levels(d, day)
    if lv.empty:
        return np.nan
    latest = lv.index.max()
    now = yoy_at(lv, latest)
    six = yoy_at(lv, latest - pd.DateOffset(months=6))
    if not (np.isfinite(now) and np.isfinite(six)):
        return np.nan
    return now - six


def axis(m: float, lo: float, hi: float):
    if not np.isfinite(m):
        return None
    if m < lo:
        return 0
    if m > hi:
        return 2
    return 1


# ---------------- 결정일 목록 ----------------
def load_analyze(raw: Path, end: str):
    """c0_latest.py 와 같은 방식으로 c0_lib 를 RAW·END 만 바꿔 실행한다."""
    src = LIB.read_text(encoding="utf-8")
    import re
    patched = re.sub(r"^RAW = .*$", lambda m: "RAW = Path(" + repr(str(raw)) + ")", src, count=1, flags=re.M)
    patched = re.sub(r'^END = ".*"$', lambda m: 'END = "' + end + '"', patched, count=1, flags=re.M)
    if patched == src:
        raise SystemExit(str(LIB) + " 의 RAW·END 줄을 찾지 못했다")
    mod = types.ModuleType("c0_lib_statesupd")
    mod.__file__ = str(LIB)
    sys.modules["c0_lib_statesupd"] = mod
    exec(compile(patched, str(LIB), "exec"), mod.__dict__)
    return mod


def decision_dates(A) -> list:
    dates = []
    for k in A.KS:
        m, _ = A.monthly_view(k)
        T = A.c0_targets(m)
        dates.extend(pd.DatetimeIndex(T["D"]))
    return sorted({pd.Timestamp(d).normalize() for d in dates})


def main() -> int:
    ap = argparse.ArgumentParser(description="R468 상태 원장 갱신 (ALFRED 키 불필요)")
    ap.add_argument("--vintages", default=str(CACHE / "vintages"), help="빈티지 원장 폴더")
    ap.add_argument("--out", default=None, help="쓸 states_asof.csv 경로 (기본: 스크립트 옆)")
    ap.add_argument("--raw", default=None, help="가격 자료 폴더 (기본: cache/raw)")
    ap.add_argument("--end", default=None, help="계산 구간 끝 (기본: SPX 마지막 날)")
    ap.add_argument("--reuse", action="store_true", help="받아 둔 빈티지 원장 재사용")
    ap.add_argument("--refresh", action="store_true", help="빈티지 원장을 새로 받는다")
    args = ap.parse_args()

    vdir = Path(args.vintages).expanduser()
    print("ALFRED 빈티지 원장")
    paths = {}
    for sid, fn in SERIES.items():
        try:
            paths[sid] = fetch_ledger(sid, vdir / fn, refresh=not args.reuse)
        except Exception as exc:  # noqa: BLE001
            old = vdir / fn
            if old.exists():
                print(f"  [fail] {sid} {exc} -> 있는 원장을 쓴다 ({old.name})")
                paths[sid] = old
            else:
                raise SystemExit(f"{sid} 원장을 못 받았고 저장된 사본도 없다: {exc}") from exc
    INDPRO = load_vintages(paths["INDPRO"])
    CPI = load_vintages(paths["CPIAUCSL"])

    raw = Path(args.raw).expanduser() if args.raw else (CACHE / "raw")
    if not (raw / "sp500_tr_yahoo_1d.csv").exists():
        raise SystemExit("가격 자료가 없다. 먼저 한 번 `python c0_latest.py` 를 돌려 cache/raw 를 채운다")
    end = args.end
    if end is None:
        end = str(pd.to_datetime(pd.read_csv(raw / "sp500_tr_yahoo_1d.csv")["date"]).max().date())
    A = load_analyze(raw, end)
    dates = decision_dates(A)
    print(f"결정일 {len(dates)}개 ({dates[0].date()}~{dates[-1].date()}), 계산 구간 끝 {end}")

    rows = []
    for d in dates:
        g = axis(mom_at(INDPRO, d), -0.01, 0.01)
        p = axis(mom_at(CPI, d), -0.005, 0.005)
        if g is None or p is None:
            rows.append([str(d.date()), d.strftime("%Y-%m"), "", "", "", "", "", ""])
            continue
        mg = mom_at(INDPRO, d)
        mp = mom_at(CPI, d)
        rows.append([str(d.date()), d.strftime("%Y-%m"),
                     f"{mg:.6f}", f"{mp:.6f}", g, p, f"{g},{p}", 1 if (g, p) in BAD else 0])

    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(COLS)
    w.writerows(rows)
    dst = Path(args.out).expanduser() if args.out else (HERE / "states_asof.csv")
    dst.write_text(buf.getvalue(), encoding="utf-8")

    ok = [r for r in rows if r[6] != ""]
    trig = [r for r in ok if r[7] == 1]
    blank = [r[0] for r in rows if r[6] == ""]
    print(f"{dst.name} {len(rows)}행, 상태 있음 {len(ok)}, 발동 {len(trig)} "
          f"({len(trig) / len(ok) * 100:.1f}%), 범위 {rows[0][0]}~{rows[-1][0]}")
    if blank:
        runs, s = [], blank[0]
        prev = blank[0]
        for b in blank[1:]:
            if (pd.Timestamp(b) - pd.Timestamp(prev)).days > 10:
                runs.append(f"{s}~{prev}")
                s = b
            prev = b
        runs.append(f"{s}~{prev}")
        print("상태 빈 결정일 " + ", ".join(runs) + " (그 달은 배율 1.0)")
    last = ok[-1]
    print(f"최근 상태 {last[0]} ({last[1]}) g={last[4]} p={last[5]} "
          f"{'발동 0.5' if last[7] == 1 else '미발동 1.0'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
