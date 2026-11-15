import json,warnings;warnings.filterwarnings("ignore")
import pandas as pd,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
plt.rcParams["font.family"]=["Gothic A1","DejaVu Sans"];plt.rcParams["axes.unicode_minus"]=False
from b11 import *
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)
rows=[]
def rec(nm,tag,r,b):m,mb=met(r),met(b,0.001);rows.append(dict(strat=nm,var=tag,cagr=m["cagr"],mdd=m["mdd"],calmar=m["calmar"],bh_calmar=mb["calmar"],struct_ok=bool(m["calmar"]>mb["calmar"] and abs(m["mdd"])<=0.7*abs(mb["mdd"]) and m["cagr"]>=0.6*mb["cagr"])))
for lb in[60,120]:rec("R0048",f"lb{lb}",*get("R0048",DEV48,lb=lb))
for hi,lo in[(.5,1.5),(.85,1.1)]:rec("R0050",f"{hi}/{lo}",*get("R0050",DEV33,hi=hi,lo=lo))
g=pd.DataFrame(rows);print(g.round(3).to_string());json.dump(g.to_dict("records"),open("results_b11_robust.json","w"),indent=1,default=float)
D=D_();c=D["BTC"].close;s0=DEV47[0];f,ax=plt.subplots(figsize=(12,6))
for nm in P:z=run(nm).loc[s0:HOLD[1]];ax.plot((1+z).cumprod(),label=nm,lw=1.1)
z=hyb(c,D["fBTC"],w29(c)).loc[s0:HOLD[1]];ax.plot((1+z).cumprod(),ls=":",label="R0029 (기준)");ax.plot((1+c.pct_change().fillna(0).loc[s0:HOLD[1]]).cumprod(),c="k",alpha=.6,label="BTC B&H")
ax.axvline(pd.Timestamp("2023-01-01"),c="r",ls="--");ax.set_yscale("log");ax.grid(alpha=.3);ax.legend();ax.set_title("B11 누적 수익 (로그, 빨간선=HOLD 시작; R0048은 2020-07~)")
f.tight_layout();f.savefig(CH / "b11_overview.png",dpi=120)
