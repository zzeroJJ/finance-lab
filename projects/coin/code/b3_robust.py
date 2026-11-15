import json,pandas as pd,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
plt.rcParams["font.family"]=["Gothic A1","DejaVu Sans"];plt.rcParams["axes.unicode_minus"]=False
from b3 import *
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)
D=load_all();c=D["BTC"].close;px=bstamp();rows=[]
def add(nm,tag,r,W,cl,per):
    rr,b=ev(r,W,cl,per);m,mb=met(rr),met(b,0.001)
    rows.append(dict(strat=nm,var=tag,start=str(rr.index[0].date()),cagr=m["cagr"],mdd=m["mdd"],calmar=m["calmar"],bh_cagr=mb["cagr"],bh_mdd=mb["mdd"],bh_calmar=mb["calmar"],mdd_ratio=m["mdd"]/mb["mdd"],
      c002_ex_p=bool(m["calmar"]>mb["calmar"] and abs(m["mdd"])<=0.7*abs(mb["mdd"]) and m["cagr"]>=0.6*mb["cagr"])))
for bd in[0,.01,.02,.03]:
    for wd in[6,2]:r,_,W=r_r0013(D,band=bd,wd=wd);add("R0013",f"밴드{bd}/요일{wd}",r,W,c,DEV)
r,_,W=r_r0013(D,fee_mult=2.0);add("R0013","비용2배",r,W,c,DEV)
for cw in[.5,1.0]:r,_,W=r_r0014(D,cw=cw);add("R0014",f"캐리{cw}",r,W,c,DEV)
r,_,W=r_r0014(D,fee_mult=2.0);add("R0014","비용2배",r,W,c,DEV)
for n in[130,150,170]:
    for q in[.8,.9,.95]:r,_,w=r_r0015(px,n=n,q=q);add("R0015",f"SMA{n}/q{q}",r,w,px.close,OOS)
r,_,w=r_r0015(px,fee=0.002);add("R0015","수수료0.2%",r,w,px.close,OOS)
for y in["2014-01-01","2015-01-01"]:r,_,w=r_r0015(px);add("R0015",f"시작{y[:4]}",r,w,px.close,(y,OOS[1]))
g=pd.DataFrame(rows);g.to_csv("results_b3_grid.csv",index=False);print(g.round(3).to_string())
json.dump({n:dict(n=int((g.strat==n).sum()),pass_ex_p=int(g[g.strat==n].c002_ex_p.sum())) for n in["R0013","R0014","R0015"]},open("results_b3_robust.json","w"),indent=1)
f,axs=plt.subplots(2,1,figsize=(12,8))
for nm,fn in[("R0010",lambda:r_r0014(D,cw=0.0)),("R0013",lambda:r_r0013(D)),("R0014",lambda:r_r0014(D))]:
    r=fn()[0].loc[DEV[0]:];axs[0].plot((1+r).cumprod(),label=nm)
axs[0].plot((1+c.pct_change().fillna(0).loc[DEV[0]:]).cumprod(),c="k",alpha=.6,label="BTC B&H");axs[0].axvline(pd.Timestamp("2023-01-01"),c="r",ls="--");axs[0].set_yscale("log");axs[0].legend();axs[0].grid(alpha=.3);axs[0].set_title("B3: R0010 변형 자산곡선 (2019~, 로그, 빨간선=HOLD 시작)")
r,_,w=r_r0015(px);r=r.loc[OOS[0]:OOS[1]];b=px.close.pct_change().fillna(0).loc[r.index[0]:r.index[-1]]
axs[1].plot((1+r).cumprod(),label="R0015 (R0010 고정 규칙)");axs[1].plot((1+b).cumprod(),c="k",alpha=.6,label="BTC B&H (Bitstamp)");axs[1].set_yscale("log");axs[1].legend();axs[1].grid(alpha=.3);axs[1].set_title("R0015 OOS 2013-01~2017-08 (Bitstamp) — OOS 반증")
f.tight_layout();f.savefig(CH / "b3_equity.png",dpi=120)
f,a=plt.subplots(figsize=(11,5));e=(1+r).cumprod();eb=(1+b).cumprod();a.plot((e/e.cummax()-1)*100,label="R0015");a.fill_between(eb.index,(eb/eb.cummax()-1)*100,0,color="gray",alpha=.3,label="B&H");a.legend();a.grid(alpha=.3);a.set_title("R0015 OOS 낙폭 (%)");f.savefig(CH / "b3_oos_drawdown.png",dpi=120,bbox_inches="tight")
