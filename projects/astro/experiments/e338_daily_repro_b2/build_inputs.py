"""e338_daily_repro_b2 입력 재구성.

원 코드(ai-memory 25fcbdf)가 읽는 /tmp 경로에 파일을 놓는다. 코드는 고치지 않는다.
출처는 두 갈래다.

1) 등록 정본(공유 저장소 ~/shared/finance-lab-data/raw, data/manifest.yaml 등록분)
   - sp500_yahoo_1d            -> /tmp/e178/GSPC.csv        (열 이름만 대문자로)
   - global_index_bundle_1d_20261113 (e307_idx15) -> /tmp/e264/*.csv, /tmp/e179/*.csv
   - DGS10.csv, dgs30_fred.csv  -> /tmp/e330/*.csv
   - tlt_yahoo_1d, ief_yahoo_1d -> /tmp/e330/*.csv          (date,close -> Date,Close)
2) 같은 벤더 재수집(Yahoo chart API v8, 1d) -> /tmp/e179/*.csv, /tmp/e264/*.csv, /tmp/e332/*.csv
   원본은 2026-10-31 yfinance 수집분이고 지금은 없다. 새 빈티지임을 결과에 적는다.

사용: /home/rakazo/venv/bin/python build_inputs.py [--only yahoo|canon]
결과: build_log.json (파일별 행 수·첫 봉·끝 봉·sha256·출처)
"""
from __future__ import annotations

import argparse, hashlib, json, subprocess, time
from pathlib import Path

import pandas as pd

RAW = Path("/home/rakazo/shared/finance-lab-data/raw")
HERE = Path(__file__).resolve().parent
LOG = HERE / "build_log.json"

COLS7 = ["Date", "Open", "High", "Low", "Close", "Adj Close", "Volume"]

# 등록 정본 -> (원 코드 경로, 원 코드가 쓰는 열)
CANON = []
# e178 GSPC (e248 e249 e253 e267)
CANON.append(dict(src=RAW / "sp500_yahoo_1d.csv", dst=Path("/tmp/e178/GSPC.csv"),
                  rename={"date": "Date", "open": "Open", "high": "High", "low": "Low",
                          "close": "Close", "adjclose": "Adj Close", "volume": "Volume"},
                  who="e248 e249 e253 e267"))
# e264 13시장 중 11 (e264 e265)
for k, f in [("GDAXI", "gdaxi"), ("N225", "n225"), ("FTSE", "ftse"), ("GSPTSE", "gsptse"),
             ("AXJO", "axjo"), ("HSI", "hsi"), ("FCHI", "fchi"), ("AEX", "aex"),
             ("SSMI", "ssmi"), ("KS11", "ks11"), ("IBEX", "ibex")]:
    CANON.append(dict(src=RAW / "e307_idx15_20261113" / (f + ".csv"),
                      dst=Path("/tmp/e264") / (k + ".csv"), rename={}, who="e264 e265"))
# /tmp/e307 지수 13 (e311 e333). 원 /tmp/e307 은 ETF 21 + hashes.csv 만 남아 있었다
for k, f in [("gdaxi", "gdaxi"), ("fchi", "fchi"), ("aex", "aex"), ("ibex", "ibex"),
             ("ssmi", "ssmi"), ("axjo", "axjo"), ("gsptse", "gsptse"), ("n225", "n225"),
             ("ks11", "ks11"), ("bsesn", "bsesn"), ("twii", "twii"), ("hsi", "hsi"),
             ("sti", "sti")]:
    CANON.append(dict(src=RAW / "e307_idx15_20261113" / (f + ".csv"),
                      dst=Path("/tmp/e307") / (k + ".csv"), rename={}, who="e311 e333"))
# BFX 는 e264 는 /tmp/e264/BFX.csv 를, e305 e311 의 POOL 은 ext("/tmp/e179/BFX.csv") 를 읽는다.
# 1차 실행에서 이 복사를 빼먹어 e305 e311 이 FileNotFoundError 로 끝났다(자료 없음).
CANON.append(dict(src=Path("/tmp/e264/BFX.csv"), dst=Path("/tmp/e179/BFX.csv"), rename={}, who="e305 e311"))
# e179 4시장 (e264 e305 e311)
for k, f in [("BSESN", "bsesn"), ("BVSP", "bvsp"), ("STI", "sti"), ("TWII", "twii")]:
    CANON.append(dict(src=RAW / "e307_idx15_20261113" / (f + ".csv"),
                      dst=Path("/tmp/e179") / (k + ".csv"), rename={}, who="e264 e305 e311"))
# e330 4계열
CANON.append(dict(src=RAW / "DGS10.csv", dst=Path("/tmp/e330/DGS10.csv"), rename={}, who="e330"))
CANON.append(dict(src=RAW / "dgs30_fred.csv", dst=Path("/tmp/e330/DGS30.csv"), rename={}, who="e330"))
CANON.append(dict(src=RAW / "tlt_yahoo_1d.csv", dst=Path("/tmp/e330/TLT.csv"),
                  rename={"date": "Date", "open": "Open", "high": "High", "low": "Low",
                          "close": "Close", "adjclose": "Adj Close", "volume": "Volume"}, who="e330"))
CANON.append(dict(src=RAW / "ief_yahoo_1d.csv", dst=Path("/tmp/e330/IEF.csv"),
                  rename={"date": "Date", "open": "Open", "high": "High", "low": "Low",
                          "close": "Close", "adjclose": "Adj Close", "volume": "Volume"}, who="e330"))

# Yahoo 재수집 (원본 파일명 -> 티커)
YH = []
for k, t in [("000001_SS", "000001.SS"), ("ATX", "^ATX"), ("FTSEMIB_MI", "FTSEMIB.MI"),
             ("ISEQ", "^ISEQ"), ("JKSE", "^JKSE"), ("KLSE", "^KLSE"), ("MXX", "^MXX"),
             ("NZ50", "^NZ50"), ("OMX", "^OMX"), ("OMXC25", "^OMXC25"),
             ("OSEBX_OL", "OSEBX.OL"), ("XU100_IS", "XU100.IS")]:
    YH.append(dict(dst=Path("/tmp/e179") / (k + ".csv"), ticker=t, who="e264 e305 e311"))
for k, t in [("STOXX50E", "^STOXX50E"), ("BFX", "^BFX")]:
    YH.append(dict(dst=Path("/tmp/e264") / (k + ".csv"), ticker=t, who="e264"))
for k in ["QQQ", "DIA", "IWM", "MDY", "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]:
    YH.append(dict(dst=Path("/tmp/e332") / (k + ".csv"), ticker=k, who="e333"))

P1 = 315532800          # 1980-01-01 UTC. 원 수집창과 맞추기 위한 하한
P2 = int(time.time()) + 86400


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def note(p: Path) -> dict:
    head = p.read_text().splitlines()
    return dict(path=str(p), rows=len(head) - 1, header=head[0], first=head[1].split(",")[0] if len(head) > 1 else None,
                last=head[-1].split(",")[0] if len(head) > 1 else None, sha256=sha(p))


def do_canon(log):
    for c in CANON:
        df = pd.read_csv(c["src"])
        if c["rename"]:
            df = df.rename(columns=c["rename"])
        c["dst"].parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(c["dst"], index=False)
        e = note(c["dst"])
        e.update(source="canon:" + c["src"].name, src_sha256=sha(c["src"]), who=c["who"])
        log.append(e)
        print("canon", c["dst"], e["rows"], e["first"], e["last"], e["sha256"][:12], flush=True)


def fetch(ticker: str) -> pd.DataFrame:
    import io, json as js, urllib.parse
    url = ("https://query1.finance.yahoo.com/v8/finance/chart/"
           + urllib.parse.quote(ticker, safe="")
           + f"?period1={P1}&period2={P2}&interval=1d")
    for attempt in range(3):
        r = subprocess.run(["curl", "-s", "-m", "40", "-A", "Mozilla/5.0", url],
                           capture_output=True, text=True)
        try:
            j = js.loads(r.stdout)
            res = j["chart"]["result"][0]
            break
        except Exception:
            time.sleep(3 + 4 * attempt)
    else:
        raise RuntimeError("fetch failed " + ticker)
    q = res["indicators"]["quote"][0]
    adj = res["indicators"].get("adjclose", [{}])[0].get("adjclose")
    df = pd.DataFrame({
        "Date": pd.to_datetime(res["timestamp"], unit="s", utc=True).tz_convert(None).normalize(),
        "Open": q["open"], "High": q["high"], "Low": q["low"], "Close": q["close"],
        "Adj Close": adj if adj else q["close"], "Volume": q["volume"],
    })
    df = df.dropna(subset=["Open", "Close"])
    return df[df["Close"] > 0].reset_index(drop=True)


def do_yahoo(log):
    for c in YH:
        df = fetch(c["ticker"])
        c["dst"].parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(c["dst"], index=False, date_format="%Y-%m-%d")
        e = note(c["dst"])
        e.update(source="yahoo-chart:" + c["ticker"], who=c["who"], vintage="2026-11-16")
        log.append(e)
        print("yahoo", c["dst"], c["ticker"], e["rows"], e["first"], e["last"], e["sha256"][:12], flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", choices=["yahoo", "canon"])
    a = ap.parse_args()
    log = []
    if LOG.exists():
        log = json.loads(LOG.read_text())
    if a.only in (None, "canon"):
        do_canon(log)
    if a.only in (None, "yahoo"):
        do_yahoo(log)
    LOG.write_text(json.dumps(log, ensure_ascii=False, indent=1))
    print("wrote", LOG, len(log), "entries")


if __name__ == "__main__":
    main()
