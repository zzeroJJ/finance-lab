#!/usr/bin/env python3
"""C0 최신 실행기. 자료 수집 -> 계산 -> 차트를 한 번에 한다.

사용:
    python3 projects/quant/code/c0_latest.py              # 최신 자료 받고 계산하고 차트
    python3 projects/quant/code/c0_latest.py --no-fetch    # 캐시만 써서 계산
    python3 projects/quant/code/c0_latest.py --fast        # 펀드 33종 생략(대략값)
    python3 projects/quant/code/c0_latest.py --out /tmp/c0.png --json /tmp/c0.json
    python3 c0_latest.py --doctor                   # 환경 점검(모드·원장·접속)

차트는 --out을 안 주면 projects/quant/code/charts/c0_latest_YYYYMMDD.png 로 간다(D-0063).
손으로 만드는 미리보기 그림은 --out /tmp/... 으로 저장소 밖에 둔다.

저장소 없이 한 폴더에서 돌린다. 이 파일 옆에 c0_lib.py와 states_asof.csv를 두면
자동으로 단독 폴더 모드가 된다(ROOT가 None). 그 모드에서는
    cache\raw\   받은 자료를 쌓고(없으면 만든다), charts\에 그림을 내고,
    states_asof.csv를 이 파일 옆에서 읽는다.
경로는 전부 이 파일 위치에서 잡으므로 어디서 실행해도 된다. 저장소 안 실행은 위 경로 그대로다.
states_asof.csv가 없으면 에러가 아니라 R468이 C0와 같은 숫자로 나오고 로그에 남는다.

받는 곳은 전부 키가 필요 없다.
  Yahoo Finance chart v8 : ^SP500TR, ^GSPC, GC=F, TLT, IEF, 펀드 33종 조정종가
  FRED 그래프 CSV        : DGS10, DTB3
  shillerdata.com        : ie_data.xls (Data 시트 -> 월별 CPI·CAPE·GS10)

계산은 q006 analyze.py를 그대로 불러 쓴다. RAW 경로와 END 상수만 실행 시점 값으로
바꿔 넣으므로 규칙은 커밋본과 같고 자료만 최신으로 갈린다.

주의
  - Shiller xls는 xlrd가 필요하다. 없으면 받지 않고 캐시를 그대로 쓴다.
  - Yahoo와 FRED는 비공식·무키 엔드포인트라 429나 HTTP/2 오류가 난다. 세 번 재시도하고,
    그래도 실패하면 그 계열은 캐시를 그대로 쓴다. 캐시도 없을 때만 멈춘다.
  - CPI가 두 달쯤 늦게 오므로 최근 두 달 인플레 분기는 잠정이다.
  - B1 연율화만 D-0055의 252거래일 기준을 따로 적는다(차트 발밑 각주).
"""
from __future__ import annotations

import argparse
import csv
import gzip
import io
import json
import os
import re
import sys
import time
import types
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

# 한국어 윈도우 콘솔(cp949)에서 특수문자로 죽지 않게 한다. 인코딩은 그대로 두고
# cp949 가 못 쓰는 글자만 ? 로 바꾼다. 파일 마지막에 닿는 출력도 안전하다.
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(errors="replace")
    except Exception:  # noqa: BLE001
        pass

try:
    import numpy as np
    import pandas as pd
except ImportError as exc:  # noqa: BLE001
    _py = Path(sys.executable)
    raise SystemExit(
        str(exc) + chr(10)
        + "이 파이썬(" + sys.version.split()[0] + ")에 필요한 패키지가 없다." + chr(10)
        + "  " + str(_py) + " -m pip install -r "
        + str(Path(__file__).resolve().with_name("requirements-c0.txt"))
    )


def _find_root(here: Path):
    """저장소 루트를 찾는다. 폴더 깊이가 달라도 c0_lib.py 자리를 먼저 본다. 없으면 None."""
    for cand in list(here.parents):
        if (cand / "projects/quant/code/c0_lib.py").exists():
            return cand
    return None


_HERE = Path(__file__).resolve()
_BASE = _HERE.parent
ROOT = _find_root(_HERE)          # 저장소 안이면 루트, 단독 폴더면 None
FLAT = ROOT is None               # 단독 폴더 모드: 스크립트 옆 cache/·charts/·states_asof.csv
CODE = _BASE if FLAT else ROOT / "projects/quant/code"
LIB = CODE / "c0_lib.py"
if not LIB.exists():
    LIB = _HERE.with_name("c0_lib.py")
CACHE = Path(os.environ.get("C0_CACHE",
                            (CODE / "cache") if FLAT else (Path.home() / ".cache/finance-lab/c0-live")))
# R0468 as-of 결정일 상태 원장. R468 곡선의 신호 원천은 이 파일 하나다.
# D-0066: 운영 기본은 q008이 수리한 접합 원장(5,108행, 발동 873). q007 원장은 §16 재현 원천이라 안 덮는다.
_Q008 = (ROOT / "projects/quant/experiments/q008_asof_splice_repair/states_asof_q008.csv"
         if ROOT is not None else None)
_Q007 = (ROOT / "projects/quant/experiments/q007_r0468_clock_revalidation/states_asof.csv"
         if ROOT is not None else None)
_DEF_STATES = (CODE / "states_asof.csv") if FLAT else (
    _Q008 if (_Q008 is not None and _Q008.exists()) else _Q007)
STATES = Path(os.environ.get("C0_STATES", _DEF_STATES))
BAD = {(0, 2), (2, 2)}   # 원 정의: 생산 둔화·물가 상승(0,2) 과 가속·상승(2,2)
UA = {"User-Agent": "Mozilla/5.0 (finance-lab c0-latest)"}
COLS7 = ["date", "open", "high", "low", "close", "adjclose", "volume"]
# shillerdata.com 은 파일마다 UUID 경로를 붙인다. UUID 없는 짧은 주소는 옛 사본(2024-09)을
# 돌려주므로 페이지에서 현재 링크를 먼저 찾고, 실패할 때만 아래 링크를 쓴다.
SHILLER_PAGE = "https://shillerdata.com/"
SHILLER_URL = (
    "https://img1.wsimg.com/blobby/go/e5e77e0b-59d1-44d9-ab25-4763ac982e53/"
    "downloads/1449043e-a1ed-4e2e-8e9c-7b9a2a064493/ie_data.xls?ver=1791297298731"
)


def shiller_url() -> str:
    """shillerdata.com 페이지에서 현재 ie_data.xls 링크를 찾는다."""
    try:
        html = get(SHILLER_PAGE, timeout=25, tries=1).decode("utf-8", "replace")
        hits = re.findall(r"(?:https:)?(//img1\.wsimg\.com)?(/blobby/go/[^\s\"'<>]*?/ie_data\.xls[^\s\"'<>]*)", html)
        if hits:
            host, path = hits[0]
            return ("https:" + host + path) if host else ("https://img1.wsimg.com" + path)
    except Exception:  # noqa: BLE001
        pass
    return SHILLER_URL

# C0의 폭(B1 재진입) 신호에 쓰는 펀드 목록. fid_select_adjclose_20261113.csv.gz 헤더와 같다.
FID_TICKERS = [
    "FBIOX", "FBMPX", "FBSOX", "FDCPX", "FDFAX", "FDLSX", "FIDSX", "FNARX", "FPHAX", "FSAGX",
    "FSAVX", "FSCHX", "FSCPX", "FSCSX", "FSDAX", "FSDPX", "FSELX", "FSENX", "FSHCX", "FSHOX",
    "FSLBX", "FSLEX", "FSMEX", "FSPCX", "FSPHX", "FSPTX", "FSRBX", "FSRFX", "FSRPX", "FSTCX",
    "FSUTX", "FSVLX", "FWRLX",
]


def get(url: str, timeout: int = 40, tries: int = 3, headers=UA) -> bytes:
    """headers=None 이면 urllib 기본 User-Agent 로 보낸다.

    FRED 는 브라우저류 User-Agent 를 붙이면 응답을 주지 않고 매달린다(2026-11-15 확인,
    기본 UA 로는 0.2초). 그래서 fredgraph 는 headers=None 으로 부른다.
    """
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=headers or {})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(2 + 3 * i)
    raise last


def yahoo_rows(ticker: str, start: int = 315532800) -> list[list]:
    url = (
        "https://query1.finance.yahoo.com/v8/finance/chart/"
        f"{urllib.parse.quote(ticker)}?period1={start}&period2=9999999999&interval=1d"
        "&events=div%2Csplit"
    )
    result = json.loads(get(url))["chart"]["result"][0]
    quote = result["indicators"]["quote"][0]
    adj = (result["indicators"].get("adjclose") or [{}])[0].get("adjclose") or []
    rows = []
    for i, stamp in enumerate(result["timestamp"]):
        close = quote["close"][i]
        if close is None:
            continue
        rows.append([
            datetime.fromtimestamp(stamp, timezone.utc).strftime("%Y-%m-%d"),
            quote["open"][i], quote["high"][i], quote["low"][i], close,
            adj[i] if i < len(adj) else "", quote["volume"][i],
        ])
    return rows


def write_csv(path: Path, header: list[str], rows: list[list]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(buf.getvalue(), encoding="utf-8")
    tmp.replace(path)
    return path


def fetch_yahoo(name: str, ticker: str, raw: Path) -> str:
    rows = yahoo_rows(ticker)
    write_csv(raw / f"{name}.csv", COLS7, rows)
    return f"{name}.csv {rows[0][0]}~{rows[-1][0]} {len(rows)}행"


def fetch_fred(name: str, series: str, raw: Path) -> str:
    text = get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}",
               timeout=20, tries=2, headers=None).decode("utf-8")
    rows = []
    for ln in text.splitlines()[1:]:
        parts = ln.split(",")
        if len(parts) >= 2 and parts[0].strip():
            rows.append([parts[0], parts[1]])
    if len(rows) < 100:
        raise ValueError(f"{series} 응답이 짧다 {len(rows)}행")
    write_csv(raw / f"{name}.csv", ["observation_date", series.lower()], rows)
    return f"{name}.csv {rows[0][0]}~{rows[-1][0]} {len(rows)}행"


def fetch_fid(raw: Path) -> str:
    series, alldates = {}, set()
    for ticker in FID_TICKERS:
        rows = yahoo_rows(ticker)
        series[ticker] = {r[0]: r[5] for r in rows if r[5] not in ("", None)}
        alldates |= set(series[ticker])
        print(f"    {ticker} {len(series[ticker])}", flush=True)
        time.sleep(0.2)   # 33건 연속 요청은 Yahoo 가 429 로 막는다
    dates = sorted(alldates)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["date"] + FID_TICKERS)
    for d in dates:
        w.writerow([d] + [f"{float(series[t][d]):.6f}" if d in series[t] else "" for t in FID_TICKERS])
    (raw / "fid_select_adjclose_20261113.csv.gz").write_bytes(
        gzip.compress(buf.getvalue().encode("utf-8"), mtime=0))
    return (f"fid_select_adjclose_20261113.csv.gz {dates[0]}~{dates[-1]} "
            f"{len(dates)}행 {len(FID_TICKERS)}종")


def fetch_shiller(raw: Path, refresh: bool) -> str:
    dst = raw / "shiller_ie_data_monthly.csv"
    if not refresh and dst.exists():
        return "shiller 캐시 유지"
    try:
        blob = get(shiller_url())
    except Exception as exc:  # noqa: BLE001
        return f"shiller 받기 실패({exc}) - 캐시 사용"
    xls = raw / "ie_data.xls"
    xls.write_bytes(blob)
    try:
        df = pd.read_excel(xls, sheet_name="Data", header=None)
    except ImportError:
        return "shiller: xlrd 없음 - 캐시 사용(pip install xlrd)"
    rows = []
    for _, r in df.iterrows():
        v = r[0]
        if not isinstance(v, float) or v != v or v < 1871:
            continue
        s = f"{v:.2f}"
        year, month = s.split(".")
        if not (1 <= int(month) <= 12):
            continue
        rows.append({
            "month": f"{year}-{int(month):02d}",
            "sp_price": pd.to_numeric(r[1], errors="coerce"),
            "cpi": pd.to_numeric(r[4], errors="coerce"),
            "gs10": pd.to_numeric(r[6], errors="coerce"),
            "cape": pd.to_numeric(r[12], errors="coerce"),
        })
    out = pd.DataFrame(rows).drop_duplicates("month").sort_values("month")
    out.to_csv(dst, index=False, float_format="%.10g")
    last = str(out["month"].iloc[-1])
    now = datetime.now(timezone.utc)
    lag = (now.year - int(last[:4])) * 12 + (now.month - int(last[5:]))
    warn = "" if lag <= 3 else f" - 주의: 마지막 달이 {lag}개월 전, 원본이 낡았을 수 있다"
    return (f"shiller_ie_data_monthly.csv {out['month'].iloc[0]}~"
            f"{last} {len(out)}행{warn}")


def prepare(raw: Path, fast: bool, refresh: bool, proxy: bool = False,
            lean: bool = False) -> list[str]:
    """analyze.py 가 기대하는 파일 이름으로 최신 자료를 캐시에 만든다.

    계열 하나가 실패하면 그 파일은 건드리지 않는다(캐시 유지). 캐시도 없으면 멈춘다.
    """
    raw.mkdir(parents=True, exist_ok=True)
    log = []
    jobs = [
        ("sp500_tr_yahoo_1d", "^SP500TR"),
        ("sp500_yahoo_1d", "^GSPC"),
        ("gold_gcf_yahoo_1d", "GC=F"),
        ("tlt_yahoo_1d", "TLT"),
        ("ief_yahoo_1d", "IEF"),
        ("gold_gcf_yahoo_1d_20261027", "GC=F"),
    ]
    if lean:   # 계산에 안 들어가는 금·TLT 는 받지 않는다(요청 2건 절약)
        jobs = [j for j in jobs if j[0] in ("sp500_tr_yahoo_1d", "sp500_yahoo_1d", "ief_yahoo_1d")]
    for name, ticker in jobs:
        print(f"  yahoo {ticker}", flush=True)
        try:
            log.append(fetch_yahoo(name, ticker, raw))
        except Exception as exc:  # noqa: BLE001
            if not (raw / f"{name}.csv").exists():
                raise SystemExit(f"{name} 를 받지 못했고 캐시도 없다: {exc}")
            log.append(f"{name}.csv 받기 실패({exc}) - 캐시 사용")
    for name, series, prox in (("fred_dgs10_20261113", "DGS10", "^TNX"),
                               ("dtb3_fred_20261113", "DTB3", "^IRX")):
        print(f"  fred {series}", flush=True)
        try:
            log.append(fetch_fred(name, series, raw))
        except Exception as exc:  # noqa: BLE001
            if proxy and series != "DTB3":
                rows = yahoo_rows("^TNX")
                write_csv(raw / f"{name}.csv", ["observation_date", "dgs10"],
                          [[r[0], r[4]] for r in rows])
                log.append(f"{name}.csv FRED 실패({exc}) - 야후 ^TNX 대체(프록시)")
                continue
            if proxy and series == "DTB3":
                rows = yahoo_rows("^IRX")
                write_csv(raw / f"{name}.csv", ["observation_date", "dtb3"],
                          [[r[0], r[4]] for r in rows])
                log.append(f"{name}.csv FRED 실패({exc}) - 야후 ^IRX 대체(프록시)")
                continue
            if not (raw / f"{name}.csv").exists():
                raise SystemExit(
                    f"{name} 를 받지 못했고 캐시도 없다: {exc}" + chr(10)
                    + "  FRED 가 막히면 --yield-proxy 로 야후 ^TNX·^IRX 를 쓸 수 있다(대략값).")
            log.append(f"{name}.csv 받기 실패({exc}) - 캐시 사용")
    if fast:
        stub = raw / "fid_select_adjclose_20261113.csv.gz"
        if not stub.exists():
            stub.write_bytes(gzip.compress(b"date\n", mtime=0))
        log.append("fid 생략(--fast)")
    else:
        print("  fid 33종", flush=True)
        try:
            log.append(fetch_fid(raw))
        except Exception as exc:  # noqa: BLE001
            if not (raw / "fid_select_adjclose_20261113.csv.gz").exists():
                raise SystemExit(f"fid 를 받지 못했고 캐시도 없다: {exc}")
            log.append(f"fid 받기 실패({exc}) - 캐시 사용")
    log.append(fetch_shiller(raw, refresh))
    need = ["shiller_ie_data_monthly.csv", "sp500_tr_yahoo_1d.csv", "sp500_yahoo_1d.csv",
            "fred_dgs10_20261113.csv", "dtb3_fred_20261113.csv", "ief_yahoo_1d.csv"]
    missing = [n for n in need if not (raw / n).exists()]
    if missing:
        raise SystemExit(
            "자료가 없다: " + ", ".join(missing)
            + "  Shiller 는 xlrd 가 필요하다: install xlrd")
    return log


def load_analyze(raw: Path, end: str):
    """projects/quant/code/c0_lib.py 를 RAW·END 만 바꿔 실행해 모듈로 돌려준다."""
    src = LIB.read_text(encoding="utf-8")
    patched = re.sub(r"^RAW = .*$", lambda m: "RAW = Path(" + repr(str(raw)) + ")", src, count=1, flags=re.M)
    patched = re.sub(r'^END = ".*"$', lambda m: 'END = "' + end + '"', patched, count=1, flags=re.M)
    if patched == src or ('END = "' + end + '"') not in patched:
        raise SystemExit(str(LIB) + " 의 RAW·END 줄을 찾지 못했다. 스크립트를 고쳐야 한다.")
    mod = types.ModuleType("c0_lib_live")
    mod.__file__ = str(LIB)
    sys.modules["c0_lib_live"] = mod
    exec(compile(patched, str(LIB), "exec"), mod.__dict__)
    return mod


def load_states(path: Path) -> dict:
    """결정일 문자열 -> (생산, 물가) 상태. 원장이 없으면 빈 사전."""
    out: dict = {}
    if not path.exists():
        return out
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            s = (row.get("state") or "").strip()
            if not s:
                continue
            g, p = s.split(",")
            out[row["decision_date"]] = (int(g), int(p))
    return out


def cut_book(w: pd.DataFrame, states: dict) -> tuple[pd.DataFrame, list]:
    """R0468 9D CUT50. 발동 결정일이면 그 결정의 주식 절반을 10년물로 옮긴다.

    simulate 는 결정일 다음 거래일에 집행하므로, 상태를 본 달의 지시가 다음 달 몫이 된다.
    원장에 없는 결정일은 손대지 않고 목록으로 돌려준다(조용히 넘어가지 않는다).
    """
    w = w.copy()
    missing = []
    col = w.columns.get_loc("SPX")
    bcol = w.columns.get_loc("B10")
    for i, d in enumerate(w.index):
        key = str(pd.Timestamp(d).date())
        st = states.get(key)
        if st is None:
            missing.append(key)
            continue
        if st in BAD:
            s = float(w.iloc[i, col])
            w.iloc[i, col] = s * 0.5
            w.iloc[i, bcol] = float(w.iloc[i, bcol]) + s * 0.5
    return w, missing


def b1_canonical(spx: pd.Series, ief: pd.Series, cost: float = 0.0005) -> pd.Series:
    """D-0055 정본. 두 adjclose, 그 달 첫 공통 거래일 리밸런스, 회전분 5bp."""
    df = pd.DataFrame({"spx": spx, "ief": ief}).dropna()
    r = df.pct_change().fillna(0.0).to_numpy(float)
    first = df.groupby([df.index.year, df.index.month]).head(1).index
    reb = set(df.index.get_indexer(first))
    w = np.array([0.6, 0.4])
    h = np.zeros(2)
    out = np.zeros(len(df))
    for i in range(len(df)):
        fin = 1.0 - h.sum()
        val = h * (1.0 + r[i])
        tot = val.sum() + fin
        h = val / tot
        rr = tot - 1.0
        if i in reb:
            tr = float(np.abs(w - h).sum())
            rr = (1.0 + rr) * (1.0 - cost * tr) - 1.0
            h = w.copy()
        out[i] = rr
    return pd.Series(out, index=df.index)


def metrics252(r: pd.Series, start: str, end: str) -> dict:
    """D-0055 B1 규칙: 연율화 252거래일, MDD는 일별 경로."""
    x = r[(r.index >= start) & (r.index <= end)].fillna(0.0)
    eq = (1.0 + x).cumprod()
    yrs = (len(x) - 1) / 252.0
    return {"cagr": round(float(eq.iloc[-1] ** (1 / yrs) - 1) * 100, 2),
            "mdd": round(float((eq / eq.cummax() - 1.0).min()) * 100, 2)}


def run(args) -> dict:
    raw = Path(args.raw).expanduser() if args.raw else (CACHE / "raw")
    fetched = []
    if not args.no_fetch:
        print(f"자료 받기 -> {raw}")
        fetched = prepare(raw, args.fast, args.refresh, args.yield_proxy, lean=FLAT)
        for line in fetched:
            print("  [ok]", line)

    end = args.end
    if end is None:
        d = pd.read_csv(raw / "sp500_tr_yahoo_1d.csv")
        end = str(pd.to_datetime(d["date"]).max().date())
    print(f"계산 구간 끝 {end}")

    A = load_analyze(raw, end)
    assets = pd.DataFrame({"SPX": A.R_SPX, "B10": A.R_B10})

    per = {"C0": {}, "R468": {}, "B0": {}}
    states_path = Path(args.states).expanduser() if getattr(args, "states", None) else STATES
    print("R468 원장   " + str(states_path) + ("" if states_path.exists() else "  없음"))
    if not states_path.exists():
        print("  원장이 없으면 R468 곡선이 C0 와 같은 숫자가 된다. states_asof.csv 를 이 폴더에 둔다.")
    states = load_states(states_path)
    _nb = sum(1 for v in states.values() if v in BAD)
    if states:
        print("  원장 %s: 결정일 %d개, 발동 %d개(%.1f%%)"
              % (states_path.name, len(states), _nb, 100.0 * _nb / len(states)))
    miss_all: list = []
    last = None
    for k in A.KS:
        m, _ = A.monthly_view(k)
        T = A.c0_targets(m)
        # 진행 중인 달은 결정일이 월말이 아니므로 뺀다(집행일도 아직 없다).
        if str(T.index[-1])[:7] == end[:7]:
            T = T.iloc[:-1]
        w = pd.DataFrame({"SPX": T["S"].to_numpy(), "B10": T["B"].to_numpy()},
                         index=pd.DatetimeIndex(T["D"]))
        w = w[~w.index.duplicated(keep="last")]
        per["C0"][k] = A.simulate(assets, w)["r"]
        wq, miss = cut_book(w, states)
        miss_all.extend(miss)
        per["R468"][k] = A.simulate(assets, wq)["r"]
        per["B0"][k] = A.simulate(assets[["SPX"]],
                                  pd.DataFrame({"SPX": 1.0}, index=w.index))["r"]
        if k == 0:
            last = {"month": str(T.index[-1]), "date": str(T["D"].iloc[-1].date()),
                    "S": float(T["S"].iloc[-1]), "B": float(T["B"].iloc[-1]),
                    "branch": str(T["branch"].iloc[-1])}

    if last is not None:
        st = states.get(last["date"])
        last["state"] = list(st) if st else None
        last["multiplier"] = 0.5 if st in BAD else 1.0

    series = {nm: pd.concat(d.values(), axis=1).mean(axis=1) for nm, d in per.items()}
    series["B1"] = b1_canonical(A._col("sp500_tr_yahoo_1d.csv"),
                                A._col("ief_yahoo_1d.csv", "adjclose"))

    books = {nm: A.metrics(s) for nm, s in series.items()}
    books["B1"]["cagr_252"] = metrics252(series["B1"], A.MAIN_START, end)["cagr"]
    sh = pd.read_csv(raw / "shiller_ie_data_monthly.csv")
    out = {"end": end, "start": A.MAIN_START, "fetched": fetched, "books": books,
           "last_c0": last, "raw": str(raw),
           "built": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "shiller_last": str(sh["month"].iloc[-1]),
           "missing_assets": list(getattr(A, "MISSING", [])),
           "fid_last": None,
           "r468": {"states_file": _rel(states_path) if states_path.exists() else None,
                    "n_states": len(states), "bad": sorted(BAD),
                    "missing_dates": sorted(set(miss_all))}}
    try:
        fid = pd.read_csv(raw / "fid_select_adjclose_20261113.csv.gz")
        out["fid_last"] = str(fid["date"].iloc[-1])
    except Exception:  # noqa: BLE001
        pass
    return {"out": out, "series": series, "A": A}


def chart(series: dict, out: dict, dst: Path) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams["font.family"] = ["Noto Sans CJK KR", "Noto Serif CJK KR", "Malgun Gothic", "AppleGothic", "Apple SD Gothic Neo", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    start, end = out["start"], out["end"]
    cols = {"C0": "#111111", "R468": "#d62728", "B1": "#1f77b4", "B0": "#8c8c8c"}
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(11.5, 8.2), sharex=True,
                                  gridspec_kw={"height_ratios": [3, 1]}, dpi=160)
    for nm in ("C0", "R468", "B1", "B0"):
        r = series[nm]
        x = r[(r.index >= start) & (r.index <= end)].fillna(0.0)
        eq = (1.0 + x).cumprod()
        b = out["books"][nm]
        lab = f"{nm}  CAGR {b['cagr']:.2f}%  MDD {b['mdd']:.2f}%  Sharpe {b['sharpe']:.2f}"
        lw = 1.9 if nm == "C0" else (1.6 if nm == "R468" else 1.4)
        z = 3 if nm == "C0" else (2.5 if nm == "R468" else 2)
        ax.plot(eq.index, eq.to_numpy(), color=cols[nm], lw=lw, label=lab, zorder=z)
        ax2.plot(eq.index, (eq / eq.cummax() - 1.0).to_numpy() * 100.0,
                 color=cols[nm], lw=1.3 if nm == "C0" else 1.0)

    ax.set_yscale("log")
    ax.set_ylabel("자산곡선 (2004-01-02 = 1, 로그)")
    ax2.set_ylabel("고점 대비 %")
    ax.grid(alpha=0.25, lw=0.6)
    ax2.grid(alpha=0.25, lw=0.6)
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    ax.set_title(
        f"C0 + R468 대 바이앤홀드, 최신 자료 {end} 까지\n"
        f"{start}~{end}, 11 오프셋 평균, 비용 5bp, 월 1회 결정",
        fontsize=11, loc="left")
    lc = out["last_c0"]
    st_txt = ""
    if lc.get("state"):
        st_txt = (f"  |  R468 상태 {lc['state'][0]},{lc['state'][1]}"
                  f" 주식 배율 {lc['multiplier']:.2f}")
    fig.text(0.01, 0.052,
             f"최근 결정일 {lc['date']} ({lc['month']})  분기 {lc['branch']}  "
             f"C0 배분 주식 {lc['S']:.2f} / 채권 {lc['B']:.2f}" + st_txt,
             fontsize=9, color="#333333")
    fig.text(0.01, 0.005,
             f"계산 {out['built']}  Shiller CPI {out['shiller_last']} 까지  "
             f"B1 정본 연율화(252일) {out['books']['B1']['cagr_252']:.2f}%  "
             f"R468 상태 원장 {Path(out['r468']['states_file'] or '-').name}",
             fontsize=7.3, color="#666666")
    ax2.set_xlabel("연도")
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    dst.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(dst)
    plt.close(fig)
    return dst


def _rel(p: Path) -> str:
    """결과 JSON 에 넣을 경로. 저장소 안이면 상대, 단독 폴더면 절대."""
    try:
        return str(p.resolve().relative_to(ROOT)) if ROOT is not None else str(p)
    except Exception:  # noqa: BLE001
        return str(p)


def _default_chart_dir() -> Path:
    """공용 코드가 만드는 그림 자리(D-0063). experiments/<id>/ 소속 그림은 --out으로 준다."""
    if FLAT:
        return _HERE.parent / "charts"          # 단독 폴더: D:/finance-lab/charts
    d = ROOT / "projects/quant/code/charts"
    return d if (ROOT / "projects/quant").is_dir() else Path.cwd() / "charts"


def doctor(args) -> int:
    """환경 자체 점검. 계산은 하지 않는다."""
    import platform

    raw = Path(args.raw).expanduser() if args.raw else (CACHE / "raw")
    print("python      " + platform.python_version() + "  " +
          platform.system() + " " + platform.machine())
    print("실행 파일   " + sys.executable)
    for name in ("pandas", "numpy", "matplotlib", "xlrd"):
        try:
            mod = __import__(name)
            print("%-11s %s" % (name, getattr(mod, "__version__", "?")))
        except Exception as exc:  # noqa: BLE001
            print("%-11s 없음  %s" % (name, type(exc).__name__))
    print("모드        " + ("단독 폴더(저장소 밖)" if FLAT else "저장소"))
    print("스크립트    " + str(_HERE))
    print("기준 폴더   " + str(CODE))
    if not FLAT:
        print("저장소 루트 " + str(ROOT))
    print("R468 원장   " + ("있음  " if STATES.exists() else "없음  ") + str(STATES))
    print("c0_lib.py   " + ("있음  " if LIB.exists() else "없음  ") + str(LIB))
    print("캐시        " + str(raw) + ("  있음" if raw.exists() else "  없음"))
    if raw.exists():
        files = [q for q in raw.glob("*") if q.is_file()]
        mb = sum(q.stat().st_size for q in files) / 1e6
        print("            파일 %d개 %.1fMB" % (len(files), mb))
    print("차트 자리   " + str(_default_chart_dir()))
    for label, url in (
        ("yahoo", "https://query1.finance.yahoo.com/v8/finance/chart/%5EGSPC?range=5d&interval=1d"),
        ("fred", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3"),
        ("shiller", shiller_url()),
    ):
        t0 = time.time()
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=10) as resp:
                resp.read(1)
            print("%-11s 연결됨 %.1fs" % (label, time.time() - t0))
        except Exception as exc:  # noqa: BLE001
            print("%-11s 실패 %s: %s" % (label, type(exc).__name__, str(exc)[:70]))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=None, help="자료 캐시 폴더(기본 ~/.cache/finance-lab/c0-live/raw)")
    ap.add_argument("--out", default=None, help="차트 PNG 경로")
    ap.add_argument("--json", default=None, help="결과 JSON 경로")
    ap.add_argument("--end", default=None, help="계산 구간 끝(기본: 받은 자료의 마지막 날)")
    ap.add_argument("--no-fetch", action="store_true", help="이미 받은 자료만 쓴다")
    ap.add_argument("--refresh", action="store_true", help="Shiller 캐시도 새로 받는다")
    ap.add_argument("--fast", action="store_true", help="펀드 33종 생략(폭 신호 대략값)")
    ap.add_argument("--yield-proxy", action="store_true", dest="yield_proxy",
                    help="FRED 금리가 막힐 때 야후 ^TNX·^IRX 로 대체(대략값)")
    ap.add_argument("--no-chart", action="store_true")
    ap.add_argument("--states", default=None, help="R468 상태 원장 CSV 경로(기본: 스크립트 옆)")
    ap.add_argument("--doctor", action="store_true",
                    help="계산 없이 환경만 점검한다(파이썬·패키지·경로·네트워크)")
    args = ap.parse_args()
    if args.doctor:
        return doctor(args)

    res = run(args)
    out = res["out"]
    for nm in ("C0", "R468", "B1", "B0"):
        b = out["books"][nm]
        print(f"{nm:4s} CAGR {b['cagr']:6.2f}%  MDD {b['mdd']:7.2f}%  Sharpe {b['sharpe']:.3f}")
    lc = out["last_c0"]
    print(f"최근 결정일 {lc['date']} ({lc['month']}) 분기 {lc['branch']} "
          f"주식 {lc['S']:.2f} / 채권 {lc['B']:.2f}")
    if lc.get("state"):
        print(f"R468 상태 {lc['state'][0]},{lc['state'][1]} "
              f"→ 다음 달 주식 배율 {lc['multiplier']:.2f}")
    else:
        print("R468 상태 없음 - 상태 원장에 이 결정일이 없다")
    if out["r468"]["missing_dates"]:
        print("R468 신호 없는 결정일 %d개(원장에 없거나 상태가 빈 달, 배율 1.0로 계산): %s"
              % (len(out["r468"]["missing_dates"]), ", ".join(out["r468"]["missing_dates"][-6:])))
        if out["r468"]["states_file"] is None:
            print("  원장 파일이 아예 없다. states_asof.csv 를 이 파일 옆에 두면 R468 곡선이 C0 와 달라진다.")
    print(f"자료: Shiller CPI {out['shiller_last']} 까지, fid {out['fid_last']} 까지")
    if out.get("missing_assets"):
        print("읽지 않은 자료(계산에 안 들어감): " + ", ".join(out["missing_assets"]))
    if args.json:
        p = Path(args.json).expanduser()
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
        print("json", p)
    if not args.no_chart:
        dst = Path(args.out).expanduser() if args.out else (
            _default_chart_dir() / f"c0_latest_{out['end'].replace('-', '')}.png")
        print("chart", chart(res["series"], out, dst))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
