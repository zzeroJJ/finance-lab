"""e459 §5 강건성 — 비용 0bp·10bp 판본의 마스크별 f. 판정에 안 쓴다."""
import importlib.util
from pathlib import Path

D = Path(__file__).parent
s = importlib.util.spec_from_file_location("e459d", D / "driver.py")
E459 = importlib.util.module_from_spec(s)
s.loader.exec_module(E459)

build, union, gross, cagr, years_of = E459.build, E459.union, E459.gross, E459.cagr, E459.years_of
NAMES = E459.NAMES

dates, r, m, rfb, sha, miss = build()
yrs = years_of(dates)
U9 = union(m, NAMES)
out = {}
for cost in (0.0, 2.0, 10.0):
    g9, _ = gross(r, U9, rfb, cost=cost)
    c9 = cagr(g9, yrs)
    row = {}
    for k in NAMES:
        gk, _ = gross(r, union(m, [o for o in NAMES if o != k]), rfb, cost=cost)
        row[k] = (c9 - cagr(gk, yrs)) * 100.0
    out[cost] = row

print("cost  " + " ".join("%10s" % k for k in NAMES))
for cost in (0.0, 2.0, 10.0):
    print("%4.0fbp " % cost + " ".join("%+10.4f" % out[cost][k] for k in NAMES))
