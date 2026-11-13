#!/usr/bin/env python3
"""Dukascopy public datafeed -> M1 bid/ask OHLCV parquet (UTC).

Source: https://datafeed.dukascopy.com/datafeed/{INST}/{YYYY}/{MM0}/{DD}/{HH}h_ticks.bi5
(LZMA; 20-byte big-endian records >IIIff = ms-in-hour, ask, bid, askvol, bidvol; price = int / point)
Layout: <root>/<INST>/<YYYY>/<YYYY-MM-DD>.parquet  (one file per UTC day; empty file = no ticks that day)
Incremental: days whose file exists are skipped; the current UTC day is never written.
Polite: one request at a time, --delay seconds between requests, exponential backoff on 429/5xx.
"""
import argparse, datetime as dt, lzma, struct, sys, time, urllib.error, urllib.request
from pathlib import Path
import numpy as np, pandas as pd

POINT = {"USA500IDXUSD": 1000, "USATECHIDXUSD": 1000, "USA30IDXUSD": 1000, "DEUIDXEUR": 1000,
         "JPNIDXJPY": 1000, "XAUUSD": 1000, "BTCUSD": 10}
START = {"USA500IDXUSD": "2012-01-16", "USATECHIDXUSD": "2012-01-16", "USA30IDXUSD": "2012-01-16",
         "DEUIDXEUR": "2012-01-16", "JPNIDXJPY": "2012-01-16", "XAUUSD": "2008-01-01", "BTCUSD": "2017-05-08"}
URL = "https://datafeed.dukascopy.com/datafeed/{i}/{y:04d}/{m:02d}/{d:02d}/{h:02d}h_ticks.bi5"
UA = {"User-Agent": "Mozilla/5.0 (personal research downloader; low rate)"}
REC = np.dtype([("ms", ">u4"), ("ask", ">u4"), ("bid", ">u4"), ("av", ">f4"), ("bv", ">f4")])

def fetch(url, delay, tries=8):
    wait = 30
    for k in range(tries):
        time.sleep(delay)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return b""
            if e.code not in (429, 500, 502, 503, 504): raise
        except (urllib.error.URLError, TimeoutError, ConnectionError): pass
        print(f"  retry {k+1} in {wait}s: {url}", file=sys.stderr, flush=True); time.sleep(wait); wait = min(wait * 2, 900)
    raise RuntimeError("gave up: " + url)

def ticks_hour(inst, day, h, delay):
    raw = fetch(URL.format(i=inst, y=day.year, m=day.month - 1, d=day.day, h=h), delay)
    if not raw: return None
    a = np.frombuffer(lzma.decompress(raw), dtype=REC)
    if not len(a): return None
    p = POINT[inst]; t0 = pd.Timestamp(day, tz="UTC") + pd.Timedelta(hours=h)
    return pd.DataFrame({"ask": a["ask"] / p, "bid": a["bid"] / p, "av": a["av"].astype("f8"), "bv": a["bv"].astype("f8")},
                        index=t0 + pd.to_timedelta(a["ms"].astype("i8"), unit="ms"))

def to_m1(t):
    g = t.resample("1min"); out = {}
    for s in ("bid", "ask"):
        o = g[s].ohlc(); o.columns = [f"{s}_{c}" for c in o.columns]; out[s] = o
    df = pd.concat([out["bid"], out["ask"]], axis=1)
    df["bid_vol"] = g["bv"].sum(); df["ask_vol"] = g["av"].sum(); df["ticks"] = g["bid"].count()
    df = df[df["ticks"] > 0]; df.index.name = "time"; return df

COLS = ["bid_open","bid_high","bid_low","bid_close","ask_open","ask_high","ask_low","ask_close","bid_vol","ask_vol","ticks"]
def day_file(root, inst, day): return Path(root) / inst / f"{day.year:04d}" / f"{day.isoformat()}.parquet"

def do_day(root, inst, day, delay):
    parts = [x for x in (ticks_hour(inst, day, h, delay) for h in range(24)) if x is not None]
    df = to_m1(pd.concat(parts)) if parts else pd.DataFrame(columns=COLS, index=pd.DatetimeIndex([], tz="UTC", name="time")).astype("f8")
    f = day_file(root, inst, day); f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_suffix(".tmp"); df.to_parquet(tmp); tmp.replace(f); return len(df)

def update(root, inst, start, end, delay):
    d = dt.date.fromisoformat(start); end = min(dt.date.fromisoformat(end) if end else dt.date.max, dt.datetime.now(dt.timezone.utc).date() - dt.timedelta(days=1))
    while d <= end:
        if not day_file(root, inst, d).exists():
            if d.weekday() == 5:  # Saturday: CFDs closed, write empty marker without requests
                do_day_empty(root, inst, d)
            else:
                n = do_day(root, inst, d, delay); print(f"{inst} {d} {n} rows", flush=True)
        d += dt.timedelta(days=1)

def do_day_empty(root, inst, day):
    f = day_file(root, inst, day); f.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(columns=COLS, index=pd.DatetimeIndex([], tz="UTC", name="time")).astype("f8").to_parquet(f)

def hours(root, inst, listfile, delay):
    """listfile: lines 'YYYY-MM-DD HH' (UTC). Each hour -> data_hours/<INST>/<YYYY>/<DATE>_<HH>.parquet (M1). Skips existing; logs and continues on failure."""
    base = Path(root).parent / "data_hours" / inst; ok = bad = 0
    for line in open(listfile):
        if not line.strip(): continue
        ds, hs = line.split(); day = dt.date.fromisoformat(ds); h = int(hs)
        f = base / ds[:4] / f"{ds}_{h:02d}.parquet"
        if f.exists() or day_file(root, inst, day).exists(): continue
        try: t = ticks_hour(inst, day, h, delay)
        except Exception as e: bad += 1; print("FAIL", ds, h, e, flush=True); continue
        df = to_m1(t) if t is not None else pd.DataFrame(columns=COLS, index=pd.DatetimeIndex([], tz="UTC", name="time")).astype("f8")
        f.parent.mkdir(parents=True, exist_ok=True); df.to_parquet(f); ok += 1; print("OK", ds, h, len(df), flush=True)
    print("done ok", ok, "fail", bad, flush=True)

def load(root, inst, start=None, end=None):
    fs = sorted((Path(root) / inst).glob("*/*.parquet"))
    if start: fs = [f for f in fs if f.stem >= start]
    if end: fs = [f for f in fs if f.stem <= end]
    return pd.concat([pd.read_parquet(f) for f in fs]).sort_index()

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["update", "selftest", "hours"])
    ap.add_argument("--root", default=str(Path.home() / "market-data/dukascopy/data"))
    ap.add_argument("--inst", nargs="+", default=["USA500IDXUSD"]); ap.add_argument("--start"); ap.add_argument("--end")
    ap.add_argument("--delay", type=float, default=1.0); ap.add_argument("--list"); a = ap.parse_args()
    if a.cmd == "selftest":
        ms = np.array([0, 30000, 61000, 119999]); p = np.array([4700000, 4701000, 4699000, 4702500])
        rec = np.zeros(4, REC); rec["ms"] = ms; rec["bid"] = p; rec["ask"] = p + 500; rec["bv"] = 1.0; rec["av"] = 2.0
        a2 = np.frombuffer(lzma.decompress(lzma.compress(rec.tobytes())), dtype=REC)
        t = pd.DataFrame({"ask": a2["ask"]/1000, "bid": a2["bid"]/1000, "av": a2["av"].astype("f8"), "bv": a2["bv"].astype("f8")},
                         index=pd.Timestamp("2024-01-03", tz="UTC") + pd.to_timedelta(a2["ms"].astype("i8"), unit="ms"))
        m = to_m1(t); assert len(m) == 2 and m.bid_open.iloc[0] == 4700 and m.bid_close.iloc[0] == 4701 and m.bid_high.iloc[1] == 4702.5
        assert m.bid_low.iloc[1] == 4699 and m.ticks.tolist() == [2, 2] and m.ask_close.iloc[1] == 4703 and m.bid_vol.iloc[0] == 2
        print("selftest OK"); sys.exit()
    if a.cmd == "hours": hours(a.root, a.inst[0], a.list, a.delay); sys.exit()
    for i in a.inst: update(a.root, i, a.start or START[i], a.end, a.delay)
