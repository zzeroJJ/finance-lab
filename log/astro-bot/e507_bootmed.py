import sys, json, numpy as np, pandas as pd
EXP="/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab/projects/astro/experiments/e507_tom_crossasset"
sys.path.insert(0,EXP); import driver as D
dates=D.sp_dates(); df=D.add_mask(D.build_panel(dates),dates)
f0=D.f_stat(df)[0]
rng=np.random.default_rng(D.SEED_BOOT); nd=len(dates); per={d:g for d,g in df.groupby("date")}
nb=int(np.ceil(nd/D.BLOCK)); out=np.empty(D.B_BOOT)
for b in range(D.B_BOOT):
    st=rng.integers(0,nd,size=nb); picks=[]
    for s in st:
        picks.extend(dates[(np.arange(D.BLOCK)+s)%nd])
    picks=picks[:nd]
    d2=pd.concat([per[d] for d in picks if d in per],ignore_index=True)
    out[b]=D.f_stat(d2)[0]
h1=df[df["date"]<D.HALF]; h2=df[df["date"]>=D.HALF]
res={"boot_median":float(np.median(out)),"boot_mean":float(out.mean()),"f0":float(f0),
     "h1_rows":int(len(h1)),"h2_rows":int(len(h2)),
     "h1_mask":int(h1["mask"].sum()),"h2_mask":int(h2["mask"].sum())}
json.dump(res,open(EXP+"/boot.json","w"),indent=1); print(json.dumps(res,indent=1))
