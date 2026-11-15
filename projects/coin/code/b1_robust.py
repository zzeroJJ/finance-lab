import json,numpy as np,pandas as pd,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
plt.rcParams["font.family"]=["Gothic A1","DejaVu Sans"];plt.rcParams["axes.unicode_minus"]=False
from b1 import *
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)
D=load_all();bt=D["BTC"].close.pct_change().fillna(0);rows=[]
def add(nm,tag,D_=D,fm=1.0,**kw):
    r,Wh,_=run(nm,D_,DEV,fee_mult=fm,**kw);b=D_["BTC"].close.pct_change().fillna(0).loc[r.index[0]:r.index[-1]];m,mb=met(r),met(b)
    rows.append(dict(strat=nm,var=tag,cagr=m["cagr"],sharpe=m["sharpe"],mdd=m["mdd"],calmar=m["calmar"],bh_calmar=mb["calmar"],bh_mdd=mb["mdd"],bh_cagr=mb["cagr"],
      c002_ex_p=bool(m["calmar"]>mb["calmar"] and abs(m["mdd"])<=0.7*abs(mb["mdd"]) and m["cagr"]>=0.6*mb["cagr"])))
for n in[150,200,250]:
    for q in[0.8,0.9,0.95]:add("R0005",f"SMA{n}/q{q}",n=n,q=q)
add("R0005","SMA만",use_b=False);add("R0005","변동성만",use_a=False);add("R0005","비용2배",fm=2.0);add("R0005","Coinbase",D_=load_all("coinbase"))
for gw in[0.25,0.5,1.0]:
    for n in[150,200,250]:add("R0006",f"금{gw}/SMA{n}",gw=gw,n=n)
add("R0006","금 없음(BTC SMA200 단독)",gold=False);add("R0006","비용2배",fm=2.0)
for mo in[30,60,90]:
    for n in[150,200,250]:add("R0007",f"mom{mo}/SMA{n}",mom=mo,n=n)
for wd in range(7):add("R0007",f"요일{wd}",wd=wd)
add("R0007","비용2배",fm=2.0)
g=pd.DataFrame(rows);g.to_csv("results_b1_grid.csv",index=False)
s={n:dict(n=int((g.strat==n).sum()),c002_ex_p_pass=int(g[g.strat==n].c002_ex_p.sum()),mdd_range=[g[g.strat==n].mdd.min(),g[g.strat==n].mdd.max()],calmar_range=[g[g.strat==n].calmar.min(),g[g.strat==n].calmar.max()],bh_calmar=g[g.strat==n].bh_calmar.iloc[0],bh_mdd=g[g.strat==n].bh_mdd.iloc[0]) for n in STRATS}
json.dump(s,open("results_b1_robust.json","w"),indent=1,default=float);print(json.dumps(s,indent=1,default=float))
print(g[g["var"].str.contains("만|없음|Coinbase|비용")].round(3).to_string())
# charts
f,axs=plt.subplots(2,1,figsize=(12,8),sharex=True)
b=None
for nm in STRATS:
    r,Wh,_=run(nm,D,DEV);eq=(1+r).cumprod();axs[0].plot(eq,label=nm);axs[1].plot((eq/eq.cummax()-1)*100,label=nm,lw=1)
    if b is None:b=bt.loc[r.index[0]:r.index[-1]];eb=0.999*(1+b).cumprod()
axs[0].plot(eb,label="BTC 바이앤홀드",c="k",alpha=.6);axs[0].set_yscale("log");axs[0].legend();axs[0].grid(alpha=.3);axs[0].set_title("배치 B1 자산곡선 (DEV 2018-03~2022-12, HOLD 미개방)")
axs[1].fill_between(eb.index,(eb/eb.cummax()-1)*100,0,color="gray",alpha=.3,label="BTC 바이앤홀드");axs[1].legend();axs[1].grid(alpha=.3);axs[1].set_title("낙폭 비교 (%)")
f.savefig(CH / "b1_equity_drawdown_dev.png",dpi=120,bbox_inches="tight")
f,a=plt.subplots(figsize=(12,6))
for i,nm in enumerate(STRATS):
    x=g[g.strat==nm];a.scatter(x.mdd*100,x.calmar,label=nm,alpha=.7)
a.scatter([g.bh_mdd.iloc[0]*100],[g.bh_calmar.iloc[0]],c="k",marker="*",s=200,label="BTC B&H");a.axvline(g.bh_mdd.iloc[0]*70,ls="--",c="r");a.text(g.bh_mdd.iloc[0]*70+1,a.get_ylim()[1]*0.9,"C002 MDD 한계(B&H의 70%)",color="r")
a.set_xlabel("MDD (%)");a.set_ylabel("Calmar");a.legend();a.grid(alpha=.3);a.set_title("B1 강건성: 변형별 MDD vs Calmar (DEV)");f.savefig(CH / "b1_robustness_scatter.png",dpi=120,bbox_inches="tight")
r,Wh,_=run("R0005",D,DEV);eq=(1+r).cumprod();dd=eq/eq.cummax()-1;print("R0005 mdd trough",dd.idxmin().date(),"peak",eq[:dd.idxmin()].idxmax().date())
