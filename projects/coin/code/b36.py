import json,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
from b1 import met,holm,dsr
from b4 import judge
from b6 import D_
from b_common import get_btc,HOLD,DEV33
from b25 import r0052,attrib
from b32 import tw,gm,al
from b33 import px
from strat_lib import turtle
from tr_hist import TR0
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)

def off(cond,i): return gm(~cond.shift(1).fillna(False).astype(bool),i)

def fred(path,col,i):
    x=pd.read_csv(path,parse_dates=["observation_date"]).set_index("observation_date")[col]
    return al(pd.to_numeric(x,errors="coerce").dropna(),i)

def mult_for(nm,p=None):
    d=D_()["BTC"];c=d.close;i=c.index;H,L,V=d.high,d.low,d.volume.astype(float)
    if nm=="R0216":
        piv=((H+L+c)/3).shift(1); return gm((c>piv).shift(1),i)
    if nm=="R0217":
        lb=p or 10; roc=c.pct_change(lb)
        hh=(c>=c.rolling(20).max()); div=hh&(roc<roc.shift(lb))
        return off(div.fillna(False),i)
    if nm=="R0218":
        k=p or 3.0; vz=(V-V.rolling(20).mean())/V.rolling(20).std()
        return off(((vz>k)&(c.pct_change()>0)).fillna(False),i)
    if nm=="R0219":
        wom=(pd.Series(i.day,i)-1)//7+1; return gm(~(wom==3),i)
    if nm=="R0220":
        n=p or 100; g=px("data/gold_gcf_yahoo_1d.csv",i); r=g/c
        return gm((r<r.rolling(n).mean()).shift(1),i)
    if nm=="R0221":
        th=p or 2.0; e=px("data/ethusd_coinbase_1d.csv",i); r=e/c
        z=(r-r.rolling(20).mean())/r.rolling(20).std()
        return off((z>th).fillna(False),i)
    if nm=="R0222":
        th=p or 0.5; sk=c.pct_change().rolling(20).skew()
        return off((sk>th).fillna(False),i)
    if nm=="R0223":
        ie=fred("data/dtb3_fred.csv","DTB3",i)-fred("data/dfii10_fred.csv","DFII10",i)
        return off((ie.diff(20)>0).fillna(False),i)
    raise KeyError(nm)

def run(nm,fm=1.0,want_mult=False,p=None):
    c=D_()["BTC"].close;r,m=tw(c,mult_for(nm,p),fm)
    return (r,m) if want_mult else r

P={f"R0{k}":DEV33 for k in range(216,224)}
cal=lambda r,p:met(get_btc(r,p)[0])["calmar"]
GR={"R0217":[5,15],"R0218":[2.5,4.0],"R0220":[50,200],"R0221":[1.5,3.0],"R0222":[0.3,0.7]}

if __name__=="__main__":
    o={};ps=[];TR=list(TR0);c=D_()["BTC"].close
    assert len(TR)==216,len(TR)
    for nm,per in P.items():
        r,b=get_btc(run(nm),per);x=judge(r,b)
        s=float(x["strategy"]["sharpe"]);TR.append(0.0 if s!=s else s);x["deflated"]=dsr(r,list(TR))
        o[nm]={"DEV":x};ps.append(x["p_calmar"][1])
    for nm,h in zip(P,holm(ps)):o[nm]["DEV"]["holm_calmar"]=h
    b52=r0052();b52h=b52.loc[HOLD[0]:HOLD[1]];tt=turtle(c)
    for nm in P:
        r,m=run(nm,want_mult=True)
        o[nm]["HOLD"]=judge(*get_btc(r,HOLD))
        o[nm]["HOLD_cost2x"]=met(get_btc(run(nm,2.0),HOLD)[0])
        o[nm]["attrib"]=attrib(r,m,HOLD)
        o[nm]["corr_R0052"]=float(r.loc[HOLD[0]:HOLD[1]].corr(b52h))
        o[nm]["corr_turtle"]=float(r.loc[HOLD[0]:HOLD[1]].corr(tt.loc[HOLD[0]:HOLD[1]]))
        o[nm]["avg_mult"]=float(m.loc[HOLD[0]:HOLD[1]].mean())
    o["grid"]={nm:{str(v):(cal(run(nm,p=v),HOLD),cal(run(nm,p=v),DEV33)) for v in vs} for nm,vs in GR.items()}
    o["turtle_base"]=dict(HOLD=cal(tt,HOLD),DEV=cal(tt,DEV33))
    json.dump(o,open("results_b36.json","w"),indent=1,default=float)
    open("tr_hist.py","w").write("TR0="+repr([float(x) for x in TR])+"\n")
    for nm in P:
        x=o[nm]["HOLD"];s=x["strategy"];d=o[nm]["DEV"]
        print(nm,x["verdict"],"DEV Cal %.2f p %.3f holm %.2f | HOLD Cal %.2f Sh %.2f p %.3f 2x %.2f | off %.2f c52 %.2f cT %.2f on %.2f offR %.2f"%(
            d["strategy"]["calmar"],d["p_calmar"][1],d["holm_calmar"],s["calmar"],s["sharpe"],x["p_calmar"][1],
            o[nm]["HOLD_cost2x"]["calmar"],o[nm]["attrib"]["frac_off"],o[nm]["corr_R0052"],o[nm]["corr_turtle"],o[nm]["attrib"]["ret_on"],o[nm]["attrib"]["ret_off"]))
    print("grid",{k:{a:tuple(round(z,2) for z in b) for a,b in v.items()} for k,v in o["grid"].items()},"turtle",o["turtle_base"])
    fig,ax=plt.subplots(1,2,figsize=(16,5.5))
    ids=list(P);ax[0].bar(np.arange(8)-0.2,[o[n]["HOLD"]["strategy"]["calmar"] for n in ids],0.4,label="HOLD")
    ax[0].bar(np.arange(8)+0.2,[o[n]["DEV"]["strategy"]["calmar"] for n in ids],0.4,label="DEV")
    ax[0].set_xticks(range(8));ax[0].set_xticklabels(ids,rotation=30);ax[0].axhline(1.79,c='k',ls=':',label="turtle HOLD 1.79");ax[0].axhline(2.97,c='r',ls=':',label="R0152 2.97");ax[0].legend();ax[0].set_title("B36 Calmar")
    for nm in P: ax[1].plot((1+run(nm).loc[HOLD[0]:]).cumprod(),label=nm,lw=1)
    ax[1].plot((1+tt.loc[HOLD[0]:]).cumprod(),'k--',lw=2,label="turtle");ax[1].set_yscale("log");ax[1].legend(fontsize=7);ax[1].set_title("B36 HOLD equity")
    plt.tight_layout();plt.savefig(CH / "b36_overview.png",dpi=110);print("TR0 len",len(TR))
