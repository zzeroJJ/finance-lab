import csv

RAW = "/home/rakazo/bots/cmwc4anx8tzpr80diwjofm5nm/finance-lab/data/raw/unrate_fred.csv"
rows = []
with open(RAW, encoding="utf-8") as f:
    for row in csv.DictReader(f):
        v = row["UNRATE"].strip()
        if v in ("", "."):
            rows.append((row["observation_date"], None))
        else:
            rows.append((row["observation_date"], float(v)))

lo, hi = "2005-09-01", "2007-09-01"
for i, (d, v) in enumerate(rows):
    if not (lo <= d <= hi):
        continue
    win = [x[1] for x in rows[i - 11:i + 1]]
    if any(w is None for w in win):
        print(d, v, "MA nan")
        continue
    ma = sum(win) / 12.0
    y = -100.0 * (v / ma - 1.0)
    print(d, v, round(ma, 3), round(y, 3))
