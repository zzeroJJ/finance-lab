import json,pandas as pd,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
plt.rcParams["font.family"]=["Gothic A1","DejaVu Sans"];plt.rcParams["axes.unicode_minus"]=False
from b4 import *
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)
rows=[]
def add(nm,tag,fm=1.0,**kw):
    per=DEV20 if nm=="R0020" else DEV;r,b=get(nm,per,fee_mult=fm,**kw);m,mb=met(r),met(b,0.001)
    rows.append(dict(strat=nm,var=tag,cagr=m["cagr"],mdd=m["mdd"],calmar=m["calmar"],sharpe=m["sharpe"],bh_cagr=mb["cagr"],bh_mdd=mb["mdd"],bh_calmar=mb["calmar"],mdd_ratio=m["mdd"]/mb["mdd"],
      struct_ok=bool(m["calmar"]>mb["calmar"] and abs(m["mdd"])<=0.7*abs(mb["mdd"]) and m["cagr"]>=0.6*mb["cagr"])))
for nsn,ns in[("100-200",(100,125,150,175,200)),("130-170",(130,140,150,160,170)),("150",(150,))]:
    for q in[.8,.9,.95]:add("R0016",f"SMA{nsn}/q{q}",ns=ns,q=q)
add("R0016","비용2배",fm=2.0)
for nm in["R0017","R0018"]:
    for tv in[.4,.5,.6]:
        for cap in[1.0,1.5,2.0]:add(nm,f"tv{tv}/cap{cap}",tv=tv,cap=cap)
    add(nm,"비용2배",fm=2.0)
for pre in[360,180,0]:
    for h in[365,540,730]:add("R0019",f"진입-{pre}/보유{h}",pre=pre,hold=h)
for wl in[.3,.5,.7]:add("R0020",f"R0014비중{wl}",wl=wl)
add("R0020","비용2배",fm=2.0)
g=pd.DataFrame(rows);g.to_csv("results_b4_grid.csv",index=False);print(g.round(3).to_string())
json.dump({n:dict(n=int((g.strat==n).sum()),struct_ok=int(g[g.strat==n].struct_ok.sum()),mdd_ratio=[g[g.strat==n].mdd_ratio.min(),g[g.strat==n].mdd_ratio.max()]) for n in N},open("results_b4_robust.json","w"),indent=1,default=float)
f,axs=plt.subplots(3,1,figsize=(12,12))
for nm in["R0016","R0017","R0018","R0019"]:
    r,b=get(nm,(DEV[0],HOLD[1]));axs[0].plot((1+r).cumprod(),label=nm,lw=1.5 if nm=="R0018" else .8)
axs[0].plot((1+b).cumprod(),c="k",alpha=.6,label="BTC B&H (Bitstamp)");axs[0].axvline(pd.Timestamp("2023-01-01"),c="r",ls="--");axs[0].set_yscale("log");axs[0].legend();axs[0].grid(alpha=.3);axs[0].set_title("B4 장기 BTC 전략 2013~2026 (로그, 빨간선=HOLD 시작, HOLD는 R0018만 정식)")
r,b=get("R0018",(DEV[0],HOLD[1]));e=(1+r).cumprod();eb=(1+b).cumprod();axs[1].plot((e/e.cummax()-1)*100,label="R0018");axs[1].fill_between(eb.index,(eb/eb.cummax()-1)*100,0,color="gray",alpha=.3,label="B&H");axs[1].legend();axs[1].grid(alpha=.3);axs[1].set_title("R0018 낙폭 (%)")
r,b=get("R0020",(DEV20[0],"2026-12-31"));axs[2].plot((1+r).cumprod(),label="R0020 (50% R0014 + 50% R0003)");axs[2].plot((1+b).cumprod(),c="k",alpha=.6,label="BTC B&H (Binance)");axs[2].axvline(pd.Timestamp("2023-01-01"),c="r",ls="--");axs[2].set_yscale("log");axs[2].legend();axs[2].grid(alpha=.3);axs[2].set_title("R0020 슬리브 앙상블")
f.tight_layout();f.savefig(CH / "b4_equity.png",dpi=120)
c=bstamp().close;w=w18(c).loc[HOLD[0]:];f,a=plt.subplots(figsize=(12,4));a.plot(w18(c).loc["2013":],lw=.7);a.set_title("R0018 BTC 비중 (변동성 타깃 × SMA 앙상블)");a.grid(alpha=.3);f.savefig(CH / "b4_r0018_weight.png",dpi=120,bbox_inches="tight")
