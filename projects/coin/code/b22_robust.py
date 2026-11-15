import warnings;warnings.filterwarnings("ignore")
import json,pandas as pd,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
plt.rcParams["font.family"]=["Gothic A1","DejaVu Sans"];plt.rcParams["axes.unicode_minus"]=False
from b22 import *
rows=[]
def rec(nm,tag,r,b):
    m,mb=met(r),met(b,0.001)
    ok=bool(m["calmar"]>mb["calmar"] and abs(m["mdd"])<=0.7*abs(mb["mdd"]) and (m["cagr"]>=0.6*mb["cagr"] if mb["cagr"]>0 else m["cagr"]>=mb["cagr"]))
    rows.append(dict(strat=nm,var=tag,cagr=m["cagr"],mdd=m["mdd"],calmar=m["calmar"],bh_calmar=mb["calmar"],struct_ok=ok))
# rotation robustness on DEV_ROT
for lb in[60]: rec("rot",f"lb{lb}",*get_btc(rot_n(lb),DEV_ROT))
for d in[0.01,0.03]: rec("R0104",f"dead{d}",*get_btc(rot_n(20,dead=d),DEV_ROT))
for sf in[0.002,0.005]: rec("R0102",f"sw{sf}",*get_btc(rot_n(20,sw_fee=sf),DEV_ROT))
# turtle exit 15
D=D_();c=D["BTC"].close
rec("turtle","ex15",*get_btc(turtle_ch(c,20,15),DEV33))
rec("turtle","ent55_ex15",*get_btc(turtle_ch(c,55,15),DEV33))
g=pd.DataFrame(rows); print(g.round(3).to_string()); json.dump(g.to_dict("records"),open("results_b22_robust.json","w"),indent=1,default=float)
# chart
f,ax=plt.subplots(1,2,figsize=(14,5.5)); s0="2020-04-13"
from b12 import run as r12; from strat_lib import turtle
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)
for nm,lab,fn in [("R0054원본(룩어헤드)","R0054raw",lambda:r12("R0054")),("R0102수정","R0102",lambda:run("R0102")),("R0104데드밴드","R0104",lambda:run("R0104")),("R0103 lb40","R0103",lambda:run("R0103"))]:
    z=fn().loc[s0:HOLD[1]]; ax[0].plot((1+z).cumprod(),label=lab,lw=1.1)
ax[0].plot((1+c.pct_change().fillna(0).loc[s0:HOLD[1]]).cumprod(),c="k",alpha=.5,label="B&H")
ax[0].axvline(pd.Timestamp("2023-01-01"),c="r",ls="--"); ax[0].set_yscale("log"); ax[0].legend(fontsize=8); ax[0].grid(alpha=.3); ax[0].set_title("로테이션: 원본 vs 수정")
for nm in["R0084","R0110","R0111","R0112"]:
    z=(turtle(c) if nm=="R0084" else run(nm)).loc[s0:HOLD[1]]; ax[1].plot((1+z).cumprod(),label=nm,lw=1.1)
ax[1].plot((1+c.pct_change().fillna(0).loc[s0:HOLD[1]]).cumprod(),c="k",alpha=.5,label="B&H")
ax[1].axvline(pd.Timestamp("2023-01-01"),c="r",ls="--"); ax[1].set_yscale("log"); ax[1].legend(fontsize=8); ax[1].grid(alpha=.3); ax[1].set_title("터틀 변형")
f.tight_layout(); f.savefig(CH / "b22_overview.png",dpi=120); print("chart ok")
