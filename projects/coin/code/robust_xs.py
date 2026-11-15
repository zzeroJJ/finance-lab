import sys,json,numpy as np,pandas as pd,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
plt.rcParams["font.family"]=["Gothic A1","DejaVu Sans"];plt.rcParams["axes.unicode_minus"]=False
from xs import *
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)
TAG=sys.argv[1];OPEN_HOLD="--hold" in sys.argv
if TAG=="r0003":SC=mom_score;LBS=[21,28,35];BASE=dict(lookback=28);NAME="알트 횡단면 모멘텀"
else:
    from r0004 import carry_score as SC;LBS=[3,7,14];BASE=dict(lookback=7);NAME="펀딩 캐리"
P=panels();bt=btc_bh()
def seg(res):
    out={}
    for per,(s,e) in{"DEV":("2000","2022-12-31"),"HOLD":("2023-01-01","2100")}.items():
        if per=="HOLD" and not OPEN_HOLD:continue
        x=res.loc[s:e].ret;m=met(x);out[per]=dict(sharpe=m["sharpe"],cagr=m["cagr"],mdd=m["mdd"],bh_sharpe=met(bt.loc[x.index[0]:x.index[-1]])["sharpe"])
    return out
rows=[]
def add(name,**kw):
    p={**BASE,**kw};r=seg(backtest(P,SC,**p))
    for per,v in r.items():rows.append(dict(name=name,per=per,**{k:str(v_) for k,v_ in kw.items()},**v))
for lb in LBS:
    for N in[5,10,15]:
        for tl in[30,50,100]:add("grid",lookback=lb,N=N,topliq=tl)
for wd in range(7):add("weekday",weekday=wd)
add("long_only",legs="long");add("short_only",legs="short");add("min_age30",min_age=30);add("min_age90",min_age=90);add("cost2x",fund_mult=2.0)
g=pd.DataFrame(rows);g.to_csv(f"results_{TAG}_grid.csv",index=False)
summ={}
for per in g.per.unique():
    x=g[(g.per==per)&(g.name=="grid")];summ[per]=dict(n=len(x),frac_sharpe_gt_bh=float((x.sharpe>x.bh_sharpe).mean()),sharpe_min=x.sharpe.min(),sharpe_med=x.sharpe.median(),sharpe_max=x.sharpe.max(),
      weekday_sharpe=g[(g.per==per)&(g.name=="weekday")].sharpe.round(3).tolist(),others={n:dict(sharpe=round(v.sharpe,3),cagr=round(v.cagr,3),mdd=round(v.mdd,3)) for n,v in g[(g.per==per)&g.name.isin(["long_only","short_only","min_age30","min_age90","cost2x"])].set_index("name").iterrows()},bh_sharpe=x.bh_sharpe.iloc[0])
json.dump(summ,open(f"results_{TAG}_robust.json","w"),indent=1,default=float);print(json.dumps(summ,indent=1,default=float))
# charts
res=backtest(P,SC,**BASE);end="2100" if OPEN_HOLD else "2022-12-31";res=res.loc[:end]
eq=(1+res.ret).cumprod();eb=0.999*(1+bt.loc[res.index[0]:res.index[-1]]).cumprod()
f,a=plt.subplots(figsize=(12,5));a.plot(eq,label=TAG.upper()+" "+NAME);a.plot(eb,label="BTC 바이앤홀드",alpha=.8)
if OPEN_HOLD:a.axvline(pd.Timestamp("2023-01-01"),c="k",ls="--")
a.set_yscale("log");a.legend();a.grid(alpha=.3);a.set_title(f"{TAG.upper()} 자산곡선 vs BTC 바이앤홀드 (로그, 테이커 0.05% + 실제 펀딩비)");f.savefig(CH / f"{TAG}_equity_vs_bh.png",dpi=120,bbox_inches="tight")
f,a=plt.subplots(figsize=(12,4));a.fill_between(eb.index,(eb/eb.cummax()-1)*100,0,alpha=.35,color="gray",label="BTC 바이앤홀드");a.plot((eq/eq.cummax()-1)*100,c="r",label=TAG.upper());a.legend();a.grid(alpha=.3);a.set_title("낙폭 비교 (%)");f.savefig(CH / f"{TAG}_drawdown_compare.png",dpi=120,bbox_inches="tight")
f,a=plt.subplots(figsize=(12,4));a.plot(res.gross,label="총 노출(gross)");a.plot(res.net,label="순 노출(net)");a.axhline(0,c="k",lw=.5);a.legend();a.grid(alpha=.3);a.set_title(f"{TAG.upper()} 레버리지/노출 추이");f.savefig(CH / f"{TAG}_position.png",dpi=120,bbox_inches="tight")
pers=[p for p in["DEV","HOLD"] if p in g.per.unique()];f,axs=plt.subplots(1,len(pers)*1,figsize=(7*len(pers),5),squeeze=False)
for ax,per in zip(axs[0],pers):
    x=g[(g.per==per)&(g.name=="grid")&(g.topliq=="50")].pivot(index="lookback",columns="N",values="sharpe");x.index=x.index.astype(int);x=x.sort_index();x=x[sorted(x.columns,key=int)]
    im=ax.imshow(x.values,cmap="RdYlGn",vmin=-0.5,vmax=1.5)
    ax.set_xticks(range(x.shape[1]),x.columns);ax.set_yticks(range(x.shape[0]),x.index);ax.set_xlabel("상/하위 N");ax.set_ylabel("lookback(일)")
    for i in range(x.shape[0]):
        for j in range(x.shape[1]):ax.text(j,i,f"{x.values[i,j]:.2f}",ha="center",va="center")
    ax.set_title(f"{per} Sharpe (유동성 상위 50, BTC B&H {summ[per]['bh_sharpe']:.2f})")
f.colorbar(im,ax=axs.ravel().tolist(),shrink=.8);f.savefig(CH / f"{TAG}_robustness_heatmap.png",dpi=120,bbox_inches="tight")
