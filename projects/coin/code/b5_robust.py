import json,pandas as pd,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
plt.rcParams["font.family"]=["Gothic A1","DejaVu Sans"];plt.rcParams["axes.unicode_minus"]=False
from b5 import *
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)
rows=[]
def rec(nm,tag,r,b):
    m,mb=met(r),met(b,0.001);rows.append(dict(strat=nm,var=tag,cagr=m["cagr"],mdd=m["mdd"],calmar=m["calmar"],bh_calmar=mb["calmar"],mdd_ratio=m["mdd"]/mb["mdd"],struct_ok=bool(m["calmar"]>mb["calmar"] and abs(m["mdd"])<=0.7*abs(mb["mdd"]) and m["cagr"]>=0.6*mb["cagr"])))
for k in CONF:
    rec("R0021",k+"/비용2배",*conf(k,fee_mult=2.0))
    for tv in[.4,.6]:rec("R0021",f"{k}/tv{tv}",*conf(k,tv=tv))
rec("R0022","비용2배",*get("R0022",DEV,2.0))
for cap in[1.0,2.0]:rec("R0022",f"cap{cap}",*get("R0022",DEV,cap=cap))
for s in[.1,.2,.3]:rec("R0023",f"R0003비중{s}",*get("R0023",DEV23,s3=s))
rec("R0023","비용2배",*get("R0023",DEV23,2.0))
for cap in[1.0,1.5]:rec("R0024",f"cap{cap}",*get("R0024",DEV,cap=cap))
rec("R0024","비용2배",*get("R0024",DEV,2.0));rec("R0025","비용2배",*get("R0025",DEV,2.0))
g=pd.DataFrame(rows);g.to_csv("results_b5_grid.csv",index=False);print(g.round(3).to_string())
json.dump(g.to_dict("records"),open("results_b5_robust.json","w"),indent=1,default=float)
f,axs=plt.subplots(2,2,figsize=(14,9));axs=axs.ravel()
for i,k in enumerate(["ETH","LTC"]):
    r,b=conf(k);axs[i].plot((1+r).cumprod(),label="R0018 고정 규칙");axs[i].plot((1+b).cumprod(),c="k",alpha=.6,label=f"{k} B&H");axs[i].set_yscale("log");axs[i].legend();axs[i].grid(alpha=.3);axs[i].set_title(f"R0021 확인 검정: {k} (Coinbase)")
r,b=conf("ETH");e=(1+r).cumprod();eb=(1+b).cumprod();axs[2].plot((e/e.cummax()-1)*100,label="R0018 on ETH");axs[2].fill_between(eb.index,(eb/eb.cummax()-1)*100,0,color="gray",alpha=.3,label="ETH B&H");axs[2].legend();axs[2].grid(alpha=.3);axs[2].set_title("ETH 낙폭 (%)")
for nm in N[1:]:r=run(nm).loc[DEV[0]:];axs[3].plot((1+r).cumprod()/(1+r).cumprod().loc[:"2020-04-13"].iloc[-1] if nm=="R0023" else (1+r).cumprod(),label=nm,lw=.9)
bb=D_()["BTC"].close.pct_change().fillna(0).loc[DEV[0]:];axs[3].plot((1+bb).cumprod(),c="k",alpha=.6,label="BTC B&H");axs[3].axvline(pd.Timestamp("2023-01-01"),c="r",ls="--");axs[3].set_yscale("log");axs[3].legend(fontsize=8);axs[3].grid(alpha=.3);axs[3].set_title("R0022–R0025 Binance 무기한 (빨간선=HOLD)")
f.tight_layout();f.savefig(CH / "b5_overview.png",dpi=120)
