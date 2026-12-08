"""매도일 종가를 채운다. download.py 가 sale < d 로 걸러 매도일 봉을 빠뜨렸다."""
import csv, json, datetime as dt, time, urllib.error, urllib.request
from pathlib import Path
API = "https://www.deribit.com/api/v2/public/get_tradingview_chart_data"
HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "data/options_long.csv")))
keys = {}
for r in rows:
    keys[(r["sale_date"], r["expiry"], r["k"], r["instrument"], r["strike"])] = True
def ts(d):
    y, m, dd = map(int, d.split("-"))
    return int(dt.datetime(y, m, dd, tzinfo=dt.timezone.utc).timestamp() * 1000)
add = []
for (sale, expiry, k, inst, strike) in sorted(keys):
    url = f"{API}?instrument_name={inst}&start_timestamp={ts(sale)}&end_timestamp={ts(expiry)+86400000}&resolution=1D"
    for _ in range(3):
        try:
            with urllib.request.urlopen(url, timeout=25) as rr:
                d = json.load(rr)
            break
        except Exception:
            time.sleep(1.5)
    else:
        print("FAIL", inst); continue
    res = d.get("result", {})
    for t, c, v in zip(res.get("ticks", []), res.get("close", []), res.get("volume", [])):
        day = dt.datetime.utcfromtimestamp(t / 1000).strftime("%Y-%m-%d")
        if day == sale:
            add.append({"sale_date": sale, "expiry": expiry, "k": k, "instrument": inst,
                        "strike": strike, "date": day, "close_btc": c, "volume": v})
            break
    time.sleep(0.05)
cols = ["sale_date","expiry","k","instrument","strike","date","close_btc","volume"]
allrows = rows + add
allrows.sort(key=lambda r: (r["sale_date"], float(r["k"]), r["date"]))
with open(HERE / "data/options_long.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(allrows)
print("added", len(add), "total", len(allrows))
