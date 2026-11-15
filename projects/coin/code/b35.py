import json,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
from b1 import met,holm,dsr
from b4 import judge
from b6 import D_
from b_common import get_btc,HOLD,DEV33
from b25 import r0052,attrib
from b32 import tw,gm,al,fund_d
from b33 import px
from strat_lib import turtle
from tr_hist import TR0
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)
ALTS=["ethusd_coinbase","solusdt_binance","avaxusdt_binance","linkusd_coinbase","dotusdt_binance","adausd_coinbase",
      "xrpusd_coinbase","ltcusd_coinbase","dogeusd_coinbase","bchusd_coinbase","xlmusd_coinbase","etcusd_coinbase"]

def off(cond,i): return gm(~cond.shift(1).fillna(False).astype(bool),i)

def mult_for(nm,p=None):
    d=D_()["BTC"];c=d.close;i=c.index;lr=np.log(c).diff()
    if nm=="R0208":
        n=p or 20;tp=(d.high+d.low+c)/3;vw=(tp*d.volume).rolling(n).sum()/d.volume.rolling(n).sum()
        return gm((c>vw).shift(1),i)
    if nm=="R0209":
        th=p or 0.3;ab=[]
        for a in ALTS:
            s=px(f"data/{a}_1d.csv",i);s[s.index<pd.read_csv(f"data/{a}_1d.csv").date.min()]=np.nan
            ab.append(((s>s.rolling(50).mean()).where(s.rolling(50).count()==50)).astype(float).where(s.rolling(50).count()==50))
        A=pd.concat(ab,axis=1);br=A.mean(axis=1).where(A.notna().sum(axis=1)>=3)
        return off(br<th,i)
    if nm=="R0210":
        x=pd.read_csv("data/dxy_fred.csv",parse_dates=["observation_date"]).set_index("observation_date")["DTWEXBGS"]
        x=pd.to_numeric(x,errors="coerce").dropna();x=al(x,i)
        r20=x.pct_change(20);r60=x.pct_change(60)
        return off((r20>r60/3)&(r20>0),i)
    if nm=="R0211":
        th=p or 0.35;loc=((c-d.low)/(d.high-d.low).replace(0,np.nan)).rolling(10).mean()
        return off(loc<th,i)
    if nm=="R0212":
        k=p or 4;r=c.pct_change();sg=r.rolling(20).std().shift(1);j=(r.abs()>k*sg).astype(int)
        return off(j.rolling(3).max().fillna(0)>0,i)
    if nm=="R0213":
        th=p or 0.03;f=fund_d("data/btcusdt_funding.csv",i)*3
        return gm(~(f.rolling(30,min_periods=20).sum()>th),i)
    if nm=="R0214":
        dd=c/c.rolling(90).max()-1
        return gm((dd<-0.25).shift(1),i)
    if nm=="R0215":
        E=pd.concat([c.ewm(span=s,adjust=False).mean() for s in (8,21,55)],axis=1)
        cmp=(E.max(axis=1)-E.min(axis=1))/c<0.02
        return gm(cmp.rolling(10).max().shift(1)>0,i)

def run(nm,fm=1.0,want_mult=False,p=None):
    c=D_()["BTC"].close;r,m=tw(c,mult_for(nm,p),fm)
    return (r,m) if want_mult else r

P={f"R02{k}":DEV33 for k in range(8,16)};P={("R0"+str(208+j)):DEV33 for j in range(8)}
cal=lambda r,p:met(get_btc(r,p)[0])["calmar"]
GR={"R0208":[10,40],"R0209":[0.2,0.4],"R0211":[0.30,0.40],"R0212":[3,5],"R0213":[0.02,0.05]}

if __name__=="__main__":
    o={};ps=[];TR=list(TR0);c=D_()["BTC"].close
    assert len(TR)==208,len(TR)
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
    json.dump(o,open("results_b35.json","w"),indent=1,default=float)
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
    ax[0].set_xticks(range(8));ax[0].set_xticklabels(ids,rotation=30);ax[0].axhline(1.79,c='k',ls=':',label="turtle HOLD 1.79");ax[0].axhline(2.97,c='r',ls=':',label="R0152 2.97");ax[0].legend();ax[0].set_title("B35 Calmar")
    for nm in P: ax[1].plot((1+run(nm).loc[HOLD[0]:]).cumprod(),label=nm,lw=1)
    ax[1].plot((1+tt.loc[HOLD[0]:]).cumprod(),'k--',lw=2,label="turtle");ax[1].set_yscale("log");ax[1].legend(fontsize=7);ax[1].set_title("B35 HOLD equity")
    plt.tight_layout();plt.savefig(CH / "b35_overview.png",dpi=110);print("TR0 len",len(TR))
