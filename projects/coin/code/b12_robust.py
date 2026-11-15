import warnings;warnings.filterwarnings("ignore")
import json,pandas as pd,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
plt.rcParams["font.family"]=["Gothic A1","DejaVu Sans"];plt.rcParams["axes.unicode_minus"]=False
from b12 import *
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)
rows=[]
def rec(nm,tag,r,b):
    m,mb=met(r),met(b,0.001);rows.append(dict(strat=nm,var=tag,cagr=m["cagr"],mdd=m["mdd"],calmar=m["calmar"],bh_calmar=mb["calmar"],struct_ok=bool(m["calmar"]>mb["calmar"] and abs(m["mdd"])<=0.7*abs(mb["mdd"]) and (m["cagr"]>=0.6*mb["cagr"] if mb["cagr"]>0 else m["cagr"]>=mb["cagr"]))))
for z in[0.5,1.5]:rec("R0055",f"z{z}",*get_btc(run("R0055",z=z),DEV21))
g=pd.DataFrame(rows);json.dump(g.to_dict("records"),open("results_b12_robust.json","w"),indent=1,default=float);print(g.round(3))
D=D_();c=D["BTC"].close;f,ax=plt.subplots(figsize=(12,6));s0="2020-04-13"
for nm in P:
    try:z=run(nm).loc[s0:HOLD[1]];ax.plot((1+z).cumprod(),label=nm,lw=1.1)
    except:pass
ax.plot((1+hyb(c,D["fBTC"],w29(c)).loc[s0:HOLD[1]]).cumprod(),ls=":",label="R0029");ax.plot((1+c.pct_change().fillna(0).loc[s0:HOLD[1]]).cumprod(),c="k",alpha=.5,label="BTC B&H")
ax.axvline(pd.Timestamp("2023-01-01"),c="r",ls="--");ax.set_yscale("log");ax.legend(fontsize=8);ax.grid(alpha=.3);ax.set_title("B12 누적 수익 (로그)")
f.tight_layout();f.savefig(CH / "b12_overview.png",dpi=120)
