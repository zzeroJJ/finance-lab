import json,pandas as pd,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
plt.rcParams["font.family"]=["Gothic A1","DejaVu Sans"];plt.rcParams["axes.unicode_minus"]=False
from b9 import *
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)
rows=[]
def rec(nm,tag,r,b,**ex):
    m,mb=met(r),met(b,0.001);rows.append(dict(strat=nm,var=tag,cagr=m["cagr"],mdd=m["mdd"],calmar=m["calmar"],bh_calmar=mb["calmar"],struct_ok=bool(m["calmar"]>mb["calmar"] and abs(m["mdd"])<=0.7*abs(mb["mdd"]) and m["cagr"]>=0.6*mb["cagr"]),**ex))
for s in[.1,.3]:rec("R0036",f"R0003비중{s}",*get("R0036",DEV34,s3=s))
for a in[1e5,1e7]:
    rec("R0037",f"AUM{a:.0e}",*get("R0037",DEV34,aum=a));rec("R0037",f"AUM{a:.0e}_HOLD",*get("R0037",HOLD,aum=a))
D=D_();c=D["BTC"].close
for L in[2,5]:
    rec("R0038",f"L{L}",*get("R0038",DEV33,L=L),nliq=hybm(c,D["BTC"].low,D["fBTC"],w29(c),L).attrs["nliq"])
for m in[.25,.75]:rec("R0041",f"주말배수{m}",*get("R0041",DEV33,m=m))
g=pd.DataFrame(rows);print(g.round(3).to_string());json.dump(g.to_dict("records"),open("results_b9_robust.json","w"),indent=1,default=float)
f,ax=plt.subplots(figsize=(12,6));s0=DEV34[0]
for nm in["R0036","R0037","R0039","R0040","R0041"]:z=run(nm).loc[s0:HOLD[1]];ax.plot((1+z).cumprod(),label=nm,lw=1.2)
z=hyb(c,D["fBTC"],w29(c)).loc[s0:HOLD[1]];ax.plot((1+z).cumprod(),ls=":",label="R0029 (기준)")
ax.plot((1+c.pct_change().fillna(0).loc[s0:HOLD[1]]).cumprod(),c="k",alpha=.6,label="BTC B&H")
ax.axvline(pd.Timestamp("2023-01-01"),c="r",ls="--");ax.text(pd.Timestamp("2023-02-01"),ax.get_ylim()[0]*1.2 if False else 1.0,"HOLD →",color="r")
ax.set_yscale("log");ax.grid(alpha=.3);ax.legend();ax.set_title("B9 누적 수익 (2020-04~, 로그) — R0036 재진입 결합·R0037 체결충격·R0039 증거금·R0040 4시간봉·R0041 주말절반")
f.tight_layout();f.savefig(CH / "b9_overview.png",dpi=120)
