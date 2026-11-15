import json,pandas as pd,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
plt.rcParams["font.family"]=["Gothic A1","DejaVu Sans"];plt.rcParams["axes.unicode_minus"]=False
from b2 import *
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)
D=load_all();bt=D["BTC"].close.pct_change().fillna(0);rows=[]
def add(nm,tag,D_=D,fm=1.0,**kw):
    per=DEV8 if nm=="R0008" else DEV;r,_=run(nm,D_,per,fee_mult=fm,**kw);b=D_["BTC"].close.pct_change().fillna(0).loc[r.index[0]:r.index[-1]];m,mb=met(r),met(b,0.001)
    rows.append(dict(strat=nm,var=tag,start=str(r.index[0].date()),cagr=m["cagr"],mdd=m["mdd"],calmar=m["calmar"],sharpe=m["sharpe"],bh_cagr=mb["cagr"],bh_mdd=mb["mdd"],bh_calmar=mb["calmar"],
      c002_ex_p=bool(m["calmar"]>mb["calmar"] and abs(m["mdd"])<=0.7*abs(mb["mdd"]) and m["cagr"]>=0.6*mb["cagr"])))
for wl in[.25,.5,.75]:
    for N in[5,10,20]:add("R0008",f"롱{wl}/N{N}",wl=wl,N=N)
add("R0008","비용2배",fm=2.0)
for d in[.15,.2,.3]:
    for re in[20,50,100]:add("R0009",f"DD{d}/SMA{re}",dd=d,re=re)
add("R0009","비용2배",fm=2.0)
for q in[.8,.9,.95]:
    for n in[130,150,170]:add("R0010",f"q{q}/SMA{n}",q=q,n=n)
add("R0010","비용2배",fm=2.0);add("R0010","Coinbase",D_=load_all("coinbase"))
for wd in range(7):add("R0011",f"요일{wd}",wd=wd)
add("R0011","비용2배",fm=2.0)
for w in[14,30,60]:
    for l in[1,3,7]:add("R0012",f"창{w}/지연{l}",win=w,lag=l)
add("R0012","비용2배",fm=2.0)
g=pd.DataFrame(rows);g.to_csv("results_b2_grid.csv",index=False)
s={n:dict(n=int((g.strat==n).sum()),pass_ex_p=int(g[g.strat==n].c002_ex_p.sum()),starts=sorted(set(g[g.strat==n].start)),mdd=[g[g.strat==n].mdd.min(),g[g.strat==n].mdd.max()],calmar=[g[g.strat==n].calmar.min(),g[g.strat==n].calmar.max()],cagr=[g[g.strat==n].cagr.min(),g[g.strat==n].cagr.max()]) for n in NAMES}
json.dump(s,open("results_b2_robust.json","w"),indent=1,default=float);print(json.dumps(s,default=float))
print(g[g.strat.isin(["R0011"])|g["var"].str.contains("비용|Coinbase")].round(3).to_string())
f,axs=plt.subplots(2,1,figsize=(12,8),sharex=True)
for nm in NAMES:
    r,_=run(nm,D,(DEV[0],"2026-12-31"));eq=(1+r).cumprod();axs[0].plot(eq,label=nm,lw=1.2 if nm in("R0008","R0010") else .7);axs[1].plot((eq/eq.cummax()-1)*100,lw=.8,label=nm)
b=bt.loc[DEV[0]:];eb=(1+b).cumprod();axs[0].plot(eb,c="k",alpha=.6,label="BTC 바이앤홀드");axs[0].set_yscale("log");axs[0].axvline(pd.Timestamp("2023-01-01"),c="r",ls="--");axs[0].text(pd.Timestamp("2023-02-01"),axs[0].get_ylim()[0]*1.5,"HOLD 시작",color="r")
axs[0].legend(fontsize=8);axs[0].grid(alpha=.3);axs[0].set_title("배치 B2 자산곡선 (2019~, 로그) — HOLD는 R0008·R0010만 정식 개방, 나머지는 참고")
axs[1].fill_between(eb.index,(eb/eb.cummax()-1)*100,0,color="gray",alpha=.3,label="BTC B&H");axs[1].legend(fontsize=8);axs[1].grid(alpha=.3);axs[1].set_title("낙폭 (%)")
f.savefig(CH / "b2_equity_drawdown.png",dpi=120,bbox_inches="tight")
f,a=plt.subplots(figsize=(12,6))
for nm in NAMES:x=g[g.strat==nm];a.scatter(x.mdd*100,x.calmar,label=nm,alpha=.7)
mb=g[g.strat=="R0009"].iloc[0];a.scatter([mb.bh_mdd*100],[mb.bh_calmar],c="k",marker="*",s=200,label="BTC B&H (2019~22)");a.axvline(mb.bh_mdd*70,ls="--",c="r");a.text(mb.bh_mdd*70+1,0.05,"C002 MDD 한계",color="r")
a.set_xlabel("MDD (%)");a.set_ylabel("Calmar");a.legend();a.grid(alpha=.3);a.set_title("B2 강건성: 변형별 MDD vs Calmar (DEV, 같은 창)");f.savefig(CH / "b2_robustness_scatter.png",dpi=120,bbox_inches="tight")
