"""e550 판정 밖 기술값: 재개장 둘째 세션의 시가 갭(달력일당). 주 판정에 쓰지 않는다."""
import numpy as np, pandas as pd, json
import driver as dv

rows = []
for sym in dv.SYMS:
    raw = pd.read_csv(dv.RAW / f"{sym}.csv", parse_dates=["Date"])[["Date", "Open", "Close"]]
    raw = raw.dropna(subset=["Date"]).sort_values("Date").drop_duplicates("Date")
    raw = raw[(raw["Date"] >= dv.START) & (raw["Date"] <= dv.END)]
    d = raw["Date"].values.astype("datetime64[D]")
    o = raw["Open"].values.astype(float); c = raw["Close"].values.astype(float)
    n = len(d)
    gap = np.full(n, 9999, dtype=int); gap[1:] = np.diff(d).astype(int)
    ok = (o > 0) & (c > 0) & (gap <= dv.GAP_HI)
    reopen = (((gap >= dv.GAP_LO) & (gap <= dv.GAP_HI)) | (gap == 2)) & ok
    prev = np.zeros(n, dtype=bool); prev[1:] = reopen[:-1]
    mask = prev & ok & ~reopen
    y = np.full(n, np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        y[:] = 100.0 * np.log(o / np.roll(c, 1)) / gap
    y[~ok] = np.nan
    m = ~np.isnan(y)
    yr = d[m].astype("datetime64[Y]").astype(int) + 1970
    rows.append(pd.DataFrame(dict(date=d[m], sym=sym, y=y[m], mask=mask[m],
                                  cell=pd.factorize(yr)[0] + dv.SYMS.index(sym) * 1000)))
df = pd.concat(rows, ignore_index=True)
f, per_m, det = dv.main_f(df)
print(json.dumps(dict(mode="gap_note", f_bp=round(f * 100, 4), rows=len(df), mask=int(df["mask"].sum()),
                      mask_a=round(float(df.loc[df["mask"], "y"].mean()), 4),
                      mask_b=round(float(df.loc[~df["mask"], "y"].mean()), 4),
                      cells=len(det)), ensure_ascii=False, indent=1))
