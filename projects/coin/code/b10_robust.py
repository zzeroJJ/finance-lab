import json,pandas as pd,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
plt.rcParams["font.family"]=["Gothic A1","DejaVu Sans"];plt.rcParams["axes.unicode_minus"]=False
from b10 import *
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)
rows=[]
def rec(nm,tag,r,b):m,mb=met(r),met(b,0.001);rows.append(dict(strat=nm,var=tag,cagr=m["cagr"],mdd=m["mdd"],calmar=m["calmar"],bh_calmar=mb["calmar"],struct_ok=bool(m["calmar"]>mb["calmar"] and abs(m["mdd"])<=0.7*abs(mb["mdd"]) and m["cagr"]>=0.6*mb["cagr"])))
for k in[.75,1.5]:rec("R0042",f"k{k}",*get("R0042",DEV33,k=k))
for t in[.2,.5]:rec("R0044",f"th{t}",*get("R0044",DEV33,th=t))
for t in[.1,.3]:rec("R0045",f"th{t}",*get("R0045",DEV45,th=t))
g=pd.DataFrame(rows);print(g.round(3).to_string());json.dump(g.to_dict("records"),open("results_b10_robust.json","w"),indent=1,default=float)
o=json.load(open("results_b10.json"));f,ax=plt.subplots(1,2,figsize=(15,5.5))
D=D_();c=D["BTC"].close;s0=DEV34[0]
for nm in["R0042","R0044","R0045","R0046"]:z=run(nm).loc[s0:HOLD[1]];ax[0].plot((1+z).cumprod(),label=nm,lw=1.1)
z=hyb(c,D["fBTC"],w29(c)).loc[s0:HOLD[1]];ax[0].plot((1+z).cumprod(),ls=":",label="R0029 (기준)");ax[0].plot((1+c.pct_change().fillna(0).loc[s0:HOLD[1]]).cumprod(),c="k",alpha=.6,label="BTC B&H")
ax[0].axvline(pd.Timestamp("2023-01-01"),c="r",ls="--");ax[0].set_yscale("log");ax[0].legend();ax[0].grid(alpha=.3);ax[0].set_title("B10 BTC 변형 누적 수익 (로그, 빨간선=HOLD 시작)")
X=o["R0043"];ks=list(X);import numpy as np;x=np.arange(len(ks))
ax[1].bar(x-.2,[X[k]["strategy"]["calmar"] for k in ks],.4,label="R0029 규칙");ax[1].bar(x+.2,[X[k]["bh"]["calmar"] for k in ks],.4,label="B&H",color="gray")
for i,k in enumerate(ks):ax[1].text(i,max(X[k]["strategy"]["calmar"],X[k]["bh"]["calmar"])+.05,"✓" if X[k]["struct_ok"] else "✗",ha="center",color="g" if X[k]["struct_ok"] else "r")
ax[1].set_xticks(x,ks);ax[1].axhline(0,c="k",lw=.5);ax[1].legend();ax[1].set_title(f"R0043 외부 검증: Calmar (구조 통과 {o['R0043_npass']}/10)")
f.tight_layout();f.savefig(CH / "b10_overview.png",dpi=120)
