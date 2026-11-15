import json,pandas as pd,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
plt.rcParams["font.family"]=["Gothic A1","DejaVu Sans"];plt.rcParams["axes.unicode_minus"]=False
from b8 import *
rows=[]
def rec(nm,tag,r,b):
    m,mb=met(r),met(b,0.001);rows.append(dict(strat=nm,var=tag,cagr=m["cagr"],mdd=m["mdd"],calmar=m["calmar"],bh_calmar=mb["calmar"],mdd_ratio=m["mdd"]/mb["mdd"],struct_ok=bool(m["calmar"]>mb["calmar"] and abs(m["mdd"])<=0.7*abs(mb["mdd"]) and m["cagr"]>=0.6*mb["cagr"])))
for n in[10,20,50]:
    for th in[-.15,-.2,-.3]:rec("R0033",f"SMA{n}/r90<{th}",*get("R0033",DEV33,n=n,th=th))
for nm,per in P.items():rec(nm,"비용2배",*get(nm,per,2.0))
for s in[.1,.2,.3]:rec("R0034",f"R0003비중{s}",*get("R0034",DEV34,s3=s))
for bw in[.5,.6,.7]:rec("R0035",f"BTC비중{bw}",*get("R0035",DEV35,bw=bw))
g=pd.DataFrame(rows);g.to_csv("results_b8_grid.csv",index=False);print(g.round(3).to_string());json.dump(g.to_dict("records"),open("results_b8_robust.json","w"),indent=1,default=float)
from b7 import run as run7
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)
f,axs=plt.subplots(1,2,figsize=(15,5.5));c=D_()["BTC"].close
for nm in["R0033","R0034"]:z=run(nm).loc[DEV34[0]:];axs[0].plot((1+z).cumprod(),label=nm)
z=run7("R0029").loc[DEV34[0]:];axs[0].plot((1+z).cumprod(),label="R0029 (기준)",ls=":");axs[0].plot((1+c.pct_change().fillna(0).loc[DEV34[0]:]).cumprod(),c="k",alpha=.6,label="BTC B&H")
axs[0].axvline(pd.Timestamp("2023-01-01"),c="r",ls="--");axs[0].set_yscale("log");axs[0].legend();axs[0].grid(alpha=.3);axs[0].set_title("R0033(빠른 재진입)·R0034(R0029+R0003) 2020-04~")
r,cb=r35();r=r.loc[DEV35[0]:HOLD[1]];axs[1].plot((1+r).cumprod(),label="R0035 (60% R0029 BTC + 40% 바스켓)");axs[1].plot((1+cb.pct_change().fillna(0).loc[r.index]).cumprod(),c="k",alpha=.6,label="BTC B&H (Coinbase)");axs[1].axvline(pd.Timestamp("2023-01-01"),c="r",ls="--");axs[1].set_yscale("log");axs[1].legend();axs[1].grid(alpha=.3);axs[1].set_title("R0035 BTC 가중 바스켓")
f.tight_layout();f.savefig(CH / "b8_overview.png",dpi=120)
