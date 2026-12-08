"""매도일 봉이 없는 사이클을 sale-3일부터 다시 받아 가장 가까운 이전 봉으로 채운다."""
import csv, json, datetime as dt, time, urllib.request
from pathlib import Path
API = "https://www.deribit.com/api/v2/public/get_tradingview_chart_data"
HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "data/options_long.csv")))
have = {}
for r in rows:
    have.setdefault((r["sale_date"], r["expiry"], r["k"]), set()).add(r["date"])
need = [(k, v) for k, v in have.items() if k[0] not in v]
print("missing sale rows:", len(need))
def ts(d):
    y, m, dd = map(int, d.split("-"))
    return int(dt.datetime(y, m, dd, tzinfo=dt.timezone.utc).timestamp() * 1000)
add = []
for (sale, expiry, k), _ in sorted(need):
    inst = next(r["instrument"] for r in rows
                if r["sale_date"] == sale and r["expiry"] == expiry and r["k"] == k)
    strike = next(r["strike"] for r in rows
                  if r["sale_date"] == sale and r["expiry"] == expiry and r["k"] == k)
    d0 = dt.date.fromisoformat(sale) - dt.timedelta(days=3)
    url = (f"{API}?instrument_name={inst}&start_timestamp={ts(str(d0))}"
           f"&end_timestamp={ts(expiry)+86400000}&resolution=1D")
    for _ in range(3):
        try:
            with urllib.request.urlopen(url, timeout=25) as rr:
                res = json.load(rr).get("result", {})
            break
        except Exception:
            time.sleep(1.5)
    else:
        print("FAIL", inst); continue
    pick = None
    for t, c, v in zip(res.get("ticks", []), res.get("close", []), res.get("volume", [])):
        day = dt.datetime.utcfromtimestamp(t / 1000).strftime("%Y-%m-%d")
        if day <= sale:
            pick = (day, c, v)
    if pick is None:
        print("NOBAR", inst); continue
    add.append({"sale_date": sale, "expiry": expiry, "k": k, "instrument": inst, "strike": strike,
                "date": sale, "close_btc": pick[1], "volume": pick[2]})
    print("filled", inst, "from", pick[0])
    time.sleep(0.05)
cols = ["sale_date","expiry","k","instrument","strike","date","close_btc","volume"]
allr = rows + add
allr.sort(key=lambda r: (r["sale_date"], float(r["k"]), r["date"]))
with open(HERE / "data/options_long.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(allr)
print("added", len(add), "total", len(allr))
