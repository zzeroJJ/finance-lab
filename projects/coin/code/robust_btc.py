import json,numpy as np,pandas as pd,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
plt.rcParams["font.family"]=["Gothic A1","DejaVu Sans"];plt.rcParams["axes.unicode_minus"]=False
from r0001 import *
import sys;TAG=sys.argv[1];LO=TAG=="r0002";d=load();base=(7,30,90,180)
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)
def seg(res,s,e,dd=d):
    x=res.loc[s:e];x=x.loc[x.index[(x.wh!=0)][0]:] if s==DEV[0] else x
    m=met(x.ret);b=met(bh(dd).loc[x.index[0]:x.index[-1]],0.001);return m,b
rows=[]
for sc in[0.75,1.0,1.25]:
    lbs=tuple(int(round(k*sc)) for k in base)
    for vt in[0.3,0.5,0.7]:
        for cap in[2.0,3.0]:
            res=run(d,lbs=lbs,vt=vt,cap=cap,long_only=LO)
            for per,(s,e) in{"DEV":DEV,"HOLD":HOLD}.items():
                m,b=seg(res,s,e);rows.append(dict(scale=sc,lbs=str(lbs),vt=vt,cap=cap,per=per,cagr=m["cagr"],sharpe=m["sharpe"],mdd=m["mdd"],calmar=m["calmar"],bh_sharpe=b["sharpe"],bh_mdd=b["mdd"],liq=int(res.loc[s:e].liq.sum())))
g=pd.DataFrame(rows);g.to_csv(f"results_{TAG}_grid.csv",index=False)
extra={}
for name,kw,src in[("base",{},"binance"),("long_only",dict(long_only=True),"binance"),("coinbase",{},"coinbase")]:
    dd=load(src);res=run(dd,**kw)
    for per,(s,e) in{"DEV":DEV,"HOLD":HOLD}.items():
        m,b=seg(res,s,e,dd);extra[f"{name}_{per}"]=dict(cagr=m["cagr"],sharpe=m["sharpe"],mdd=m["mdd"],calmar=m["calmar"],bh_sharpe=b["sharpe"],bh_mdd=b["mdd"],liq=int(res.loc[s:e].liq.sum()))
st=[]
for s0 in pd.date_range("2017-09-01","2018-06-01",freq="MS"):
    dd=d.loc[s0:];res=run(dd,long_only=LO);m,b=seg(res,DEV[0],DEV[1],dd);mf=met(res.ret.loc[res.index[res.wh!=0][0]:])
    st.append(dict(data_start=str(s0.date()),dev_sharpe=m["sharpe"],dev_bh_sharpe=b["sharpe"],dev_mdd=m["mdd"],full_sharpe=mf["sharpe"],full_cagr=mf["cagr"],full_mdd=mf["mdd"]))
st=pd.DataFrame(st)
json.dump(dict(extra=extra,starts=st.to_dict("records"),grid_summary={p:dict(frac_sharpe_gt_bh=float((g[g.per==p].sharpe>g[g.per==p].bh_sharpe).mean()),sharpe_min=g[g.per==p].sharpe.min(),sharpe_med=g[g.per==p].sharpe.median(),sharpe_max=g[g.per==p].sharpe.max(),mdd_worst=g[g.per==p].mdd.min(),liq_total=int(g[g.per==p].liq.sum())) for p in["DEV","HOLD"]}),open(f"results_{TAG}_robust.json","w"),indent=1,default=float)
print(json.dumps(json.load(open(f"results_{TAG}_robust.json")),indent=1))
# charts
res=run(d,long_only=LO);bhr=bh(d);s0=res.index[res.wh!=0][0]
eq=(1+res.ret.loc[s0:]).cumprod();eb=0.999*(1+bhr.loc[s0:]).cumprod()
f,a=plt.subplots(figsize=(12,5));a.plot(eq,label=f"{TAG.upper()} 추세 앙상블");a.plot(eb,label="BTC 바이앤홀드",alpha=.8);a.axvline(pd.Timestamp("2023-01-01"),c="k",ls="--");a.text(pd.Timestamp("2023-02-01"),eq.max()*0.6,"HOLD →")
a.set_yscale("log");a.legend();a.grid(alpha=.3);a.set_title(f"{TAG.upper()} 자산곡선 vs 바이앤홀드 (로그, 테이커 0.05% + 실제 펀딩비)");f.savefig(CH / f"{TAG}_equity_vs_bh.png",dpi=120,bbox_inches="tight")
f,a=plt.subplots(figsize=(12,4));a.fill_between(eb.index,(eb/eb.cummax()-1)*100,0,alpha=.35,color="gray",label="바이앤홀드");a.plot((eq/eq.cummax()-1)*100,c="r",label=TAG.upper());a.axvline(pd.Timestamp("2023-01-01"),c="k",ls="--");a.legend();a.set_title("낙폭 비교 (%)");a.grid(alpha=.3);f.savefig(CH / f"{TAG}_drawdown_compare.png",dpi=120,bbox_inches="tight")
f,(a1,a2)=plt.subplots(2,1,figsize=(12,6),sharex=True);a1.plot(res.w.loc[s0:],lw=.7);a1.axhline(0,c="k",lw=.5);a1.set_title(f"{TAG.upper()} 포지션/레버리지 (w, +롱 −숏)");a1.grid(alpha=.3)
a2.semilogy(d.close.loc[s0:],c="orange");a2.set_title("BTCUSDT 가격 (로그)");f.savefig(CH / f"{TAG}_position.png",dpi=120,bbox_inches="tight")
f,axs=plt.subplots(1,4,figsize=(20,4.5),gridspec_kw=dict(wspace=0.35))
for ax,(per,cap) in zip(axs,[("DEV",2.0),("DEV",3.0),("HOLD",2.0),("HOLD",3.0)]):
    p=g[(g.per==per)&(g.cap==cap)].pivot(index="scale",columns="vt",values="sharpe");bs=g[(g.per==per)&(g.scale==1.0)].bh_sharpe.iloc[0]
    im=ax.imshow(p.values,cmap="RdYlGn",vmin=0,vmax=1.4);ax.set_xticks(range(3),[f"{int(v*100)}%" for v in p.columns]);ax.set_yticks(range(3),[f"×{v}" for v in p.index])
    for i in range(3):
        for j in range(3):ax.text(j,i,f"{p.values[i,j]:.2f}",ha="center",va="center")
    ax.set_title(f"{per} 캡 {cap:.0f}x Sharpe (B&H ×1.0 기준 {bs:.2f})");ax.set_xlabel("변동성 목표");ax.set_ylabel("lookback 배율")
f.colorbar(im,ax=axs,shrink=.8);f.savefig(CH / f"{TAG}_robustness_heatmap.png",dpi=120,bbox_inches="tight")
