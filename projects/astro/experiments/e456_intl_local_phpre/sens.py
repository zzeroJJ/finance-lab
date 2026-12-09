"""e456 §5 강건성 판본(등급에 쓰지 않는다). 실행: python sens.py"""
import json
import numpy as np
import pandas as pd
import driver as d

HALF = d.HALF


def run(gap_lo=d.GAP_LO, gap_hi=d.GAP_HI, drop_years=(), syms=None, cost=0.0):
    df, info, _, _ = d.build_panel(gap_lo, gap_hi)
    if gap_lo == 2:
        df, info, _, _ = d.build_panel(4, gap_hi, single=True)
    if drop_years:
        y = pd.to_datetime(df["date"]).dt.year.values
        df = df[~np.isin(y, list(drop_years))].copy()
    if syms is not None:
        df = df[df["sym"].isin(syms)].copy()
    z, _ = d.contrasts(df)
    sel = z["loc"] & ~z["us"]
    if cost:
        zz = z.copy()
        zz.loc[sel, "d"] = zz.loc[sel, "d"] - cost
    else:
        zz = z
    st = d.judge_group(zz, sel, d.SEED)
    tf = d.judge_group(zz, z["us"] & ~z["loc"], d.SEED + 1)
    return dict(f_loc=round(st["f"], 3), n=st["n"], mde=round(st["mde"], 3),
                p=round(st["p_boot"], 4), half=[None if st["h1"] is None else round(st["h1"], 2),
                                                None if st["h2"] is None else round(st["h2"], 2)],
                f_usc=round(tf["f"], 3), n_usc=tf["n"])


def main():
    out = {}
    out["기준(gap 4~10)"] = run()
    out["gap 4~15"] = run(gap_hi=15)
    out["gap 2 포함"] = run(gap_lo=2)
    out["2008·2009 제외"] = run(drop_years=(2008, 2009))
    out["2020 제외"] = run(drop_years=(2020,))
    out["아시아 7지수"] = run(syms=sorted(d.ASIA))
    out["유럽·미주 8지수"] = run(syms=[s for s in d.SYMS if s not in d.ASIA])
    out["비용 5bp"] = run(cost=5.0)
    df, info, _, _ = d.build_panel()
    z, g = d.contrasts(df)
    per = []
    for sym, gg in z.groupby("sym", sort=False):
        b = gg.loc[~(gg["loc"] | gg["us"]), "r"].mean()
        lv = gg.loc[gg["loc"] & ~gg["us"], "r"]
        uv = gg.loc[gg["us"] & ~gg["loc"], "r"]
        per.append(dict(sym=sym, n=int(len(gg)), loc_n=int(len(lv)),
                        f_loc=None if len(lv) == 0 else round(float(lv.mean() - b), 2),
                        usc_n=int(len(uv)),
                        f_usc=None if len(uv) == 0 else round(float(uv.mean() - b), 2),
                        loc_share=round(float((gg["loc"] & ~gg["us"]).mean()) * 100, 2)))
    out["per_index"] = per
    out["groups"] = g
    (d.D / "sensitivity.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str))
    print(json.dumps({k: v for k, v in out.items() if k not in ("per_index", "groups")},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
