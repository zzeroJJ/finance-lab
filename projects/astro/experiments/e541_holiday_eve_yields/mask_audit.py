"""e541 마스크 감사 — 점값(f)을 계산하지 않는다. eve 정의가 의도대로 잡혔는지만 본다."""
import json

import numpy as np
import pandas as pd

ROOT = "/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab"
GAPMAX, MISSMAX = 10, 3


def mask(dates):
    d = np.asarray(dates).astype("datetime64[D]")
    miss = np.zeros(len(d), int)
    for i in range(len(d) - 1):
        g = np.arange(d[i] + np.timedelta64(1, "D"), d[i + 1], dtype="datetime64[D]")
        miss[i] = int(((g.astype(int) + 3) % 7 < 5).sum())
    gap = np.concatenate([[0], np.diff(d).astype(int)])
    eve = np.zeros(len(d), bool)
    ok = (gap >= 1) & (gap <= GAPMAX)
    eve[ok] = (miss[ok] >= 1) & (miss[ok] <= MISSMAX)
    return d, gap, miss, eve


df = pd.read_csv(f"{ROOT}/data/raw/DGS10.csv", parse_dates=["observation_date"])
df = df.dropna(subset=["DGS10"]).sort_values("observation_date").reset_index(drop=True)
d, gap, miss, eve = mask(df["observation_date"])
ok = (gap >= 1) & (gap <= GAPMAX)
keep = ok
eve_keep = eve & keep
nxt_obs = {}
for i in np.where(eve_keep)[0]:
    key = (pd.Timestamp(d[i + 1]).month, pd.Timestamp(d[i + 1]).day)
    nxt_obs[key] = nxt_obs.get(key, 0) + 1

sp = pd.read_csv(f"{ROOT}/data/raw/global_index_bundle_20261022/gspc.csv", parse_dates=[0])
sd = sp.iloc[:, 0]
sd = sd[(sd >= "1962-01-02") & (sd <= "2026-12-10")]
ds, gs, ms, es = mask(sd.to_numpy())

sp_set = set(pd.Timestamp(x).date() for x in ds[es])
dgs_set = set(pd.Timestamp(x).date() for x in d[eve_keep])
both = sp_set & dgs_set

out = dict(
    rows=int(keep.sum()), eve_rows=int(eve_keep.sum()),
    eve_pct=round(100.0 * eve_keep.sum() / keep.sum(), 4),
    gap_range=[int(gap[1:].max()), int(gap[1:].min())],
    miss_counts={int(k): int(v) for k, v in pd.Series(miss[eve_keep]).value_counts().sort_index().items()},
    non_eve_miss_zero=int(((miss == 0) & ok & ~eve).sum()),
    non_eve_miss_gt3=int(((miss > MISSMAX) & ok & ~eve).sum()),
    eve_dates_first=["1962-01-03"],
    first_eve=str(pd.Timestamp(d[np.where(eve_keep)[0][0]]).date()),
    next_day_top={f"{k[0]:02d}-{k[1]:02d}": v for k, v in sorted(nxt_obs.items(), key=lambda kv: -kv[1])[:8]},
    sp_eve_rows=int(es.sum()), dgs_eve_rows=int(eve_keep.sum()),
    sp_only=int(len(sp_set - dgs_set)), dgs_only=int(len(dgs_set - sp_set)),
    both=int(len(both)),
    sp_only_years=dict(sorted(pd.Series([x.year for x in (sp_set - dgs_set)]).value_counts().head(6).items())),
    dgs_only_years=dict(sorted(pd.Series([x.year for x in (dgs_set - sp_set)]).value_counts().head(6).items())),
    examples_sp_only=sorted(str(x) for x in (sp_set - dgs_set))[:6],
    examples_dgs_only=sorted(str(x) for x in (dgs_set - sp_set))[:6],
)
print(json.dumps(out, indent=1, ensure_ascii=False, default=str))
