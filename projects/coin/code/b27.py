import json,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd,glob
import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
from b1 import met,holm,dsr
from b4 import judge,sim,band
from b5 import r3
from b6 import D_,hyb,w29
from b_common import get_btc,HOLD,DEV33,DEV34,tb,mix34
from b25 import turtle_w,r0052,attrib
from b26 import r52g
from strat_lib import turtle
from tr_hist import TR0
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)

def al(s,idx):return s.reindex(idx.union(s.index)).ffill().reindex(idx)
def stable(idx):
    s=pd.read_csv("data/stable_total_llama.csv",parse_dates=["date"]).set_index("date")["usd"]
    return al(s,idx).shift(1)
def oi(idx):
    rows=[open(f).read().strip().split(",") for f in sorted(glob.glob("data/oi/*.csv")) if open(f).read().strip()]
    s=pd.Series({pd.Timestamp(r[0][:10]):float(r[3]) for r in rows})
    return s.reindex(idx).shift(1)  # metric at 23:55 of day t-1
def fund(p,idx):
    f=pd.read_csv(p,parse_dates=["dt"]).set_index("dt")["rate"];return f.resample("D").mean().reindex(idx)
def px(p,idx):
    s=pd.read_csv(p,parse_dates=["date"]).set_index("date")["close"];return al(s,idx)
def tw(c,mult,fm):
    mult=mult.reindex(c.index).fillna(1.0);return sim(c,band((turtle_w(c)*mult).clip(upper=1.5)),fee=0.001*fm),mult
def gm(g,idx,off=0.5):return pd.Series(np.where(g.reindex(idx).fillna(False).astype(bool),1.0,off),idx)

def mult_for(nm,c):
    i=c.index;cb=c.shift(1)
    if nm in("R0144","R0145"): return gm(stable(i).pct_change(7)>0,i)
    if nm=="R0146":
        o=oi(i);crowd=(o.pct_change(5)>0.10)&(cb.pct_change(5)>0);return gm(~crowd,i)
    if nm=="R0147":
        o=oi(i);fl=(o.pct_change(1)<-0.05)&(cb.pct_change(1)<0)
        return pd.Series(np.where(fl.fillna(False),1.5,1.0),i)
    if nm=="R0148":
        g=px("data/gold_gcf_yahoo_1d.csv",i).shift(1);return gm(cb.pct_change(60)>g.pct_change(60),i)
    if nm=="R0149":
        d=(fund("data/ethusdt_funding.csv",i)-fund("data/btcusdt_funding.csv",i)).shift(1)
        z=(d-d.rolling(20).mean())/d.rolling(20).std();return gm(~(z>1.5),i)
    if nm=="R0150":
        r=np.log(cb).diff();return gm(~(r.rolling(10).std()/r.rolling(60).std()>1.5),i)
    if nm=="R0151":
        e=px("data/ethusdt_binance_1d.csv",i).shift(1);s=px("data/solusdt_binance_1d.csv",i).shift(1)
        return gm((e.pct_change(20)>0)|(s.pct_change(20)>0),i)

def r52x(mult,fm=1.0):
    D=D_();c,f=D["BTC"].close,D["fBTC"];w=w29(c);ww=w*mult.reindex(c.index).fillna(1.0)
    m=mix34(hyb(c,f,ww,fm=fm),r3(fm),0.2,fm);y=tb().reindex(m.index).ffill();u=(1-ww.clip(upper=1)).reindex(m.index).fillna(0)
    return m+u.shift().fillna(0)*y

def run(nm,fm=1.0,want_mult=False):
    c=D_()["BTC"].close;m=mult_for(nm,c)
    r=r52x(m,fm) if nm=="R0145" else tw(c,m,fm)[0]
    return (r,m) if want_mult else r
OD=("2020-09-15","2022-12-31")
P={"R0144":DEV33,"R0145":DEV34,"R0146":OD,"R0147":OD,"R0148":DEV33,"R0149":("2019-12-20","2022-12-31"),"R0150":DEV33,"R0151":DEV33}

if __name__=="__main__":
    o={};ps=[];TR=list(TR0);c=D_()["BTC"].close
    for nm,per in P.items():
        r,b=get_btc(run(nm),per);x=judge(r,b)
        s=float(x["strategy"]["sharpe"]);TR.append(0.0 if s!=s else s);x["deflated"]=dsr(r,list(TR))
        o[nm]={"DEV":x};ps.append(x["p_calmar"][1])
    for nm,h in zip(P,holm(ps)):o[nm]["DEV"]["holm_calmar"]=h
    b52=r0052();b52h=b52.loc[HOLD[0]:HOLD[1]];tt=turtle(c)
    for nm in P:
        r,m=run(nm,want_mult=True);o[nm]["HOLD"]=judge(*get_btc(r,HOLD));o[nm]["HOLD_cost2x"]=met(get_btc(run(nm,2.0),HOLD)[0])
        mb=(m<1)
        o[nm]["attrib"]=attrib(r,m,HOLD) if nm!="R0147" else dict(frac_off=float((m.loc[HOLD[0]:HOLD[1]]>1).mean()),ret_on=0,ret_off=0)
        o[nm]["corr_R0052"]=float(r.loc[HOLD[0]:HOLD[1]].corr(b52h));o[nm]["avg_mult"]=float(m.loc[HOLD[0]:HOLD[1]].mean())
    bases={"R0052":b52,"R0131":r52g()[0],"turtle":tt}
    o["base"]={k:dict(met(get_btc(v,HOLD)[0]),p=judge(*get_btc(v,HOLD))["p_calmar"][1]) for k,v in bases.items()}
    # diag: stable gate vs difficulty gate agreement
    ms=mult_for("R0144",c).loc[HOLD[0]:HOLD[1]];md=r52g(want:=None) if False else r52g()[1].loc[HOLD[0]:HOLD[1]]
    o["diag"]=dict(stable_off=float((ms<1).mean()),diff_off=float((md<1).mean()),agree=float(((ms<1)==(md<1)).mean()))
    json.dump(o,open("results_b27.json","w"),indent=1,default=float)
    open("tr_hist.py","w").write("TR0="+repr([float(x) for x in TR])+"\n")
    for nm in P:
        x=o[nm]["HOLD"];s=x["strategy"];d=o[nm]["DEV"]
        print(nm,x["verdict"],"DEV Cal %.2f p %.3f holm %.2f | HOLD CAGR %.3f MDD %.3f Cal %.2f Sh %.2f p %.3f 2x %.2f | off %.2f avgm %.2f corr %.2f"%(d["strategy"]["calmar"],d["p_calmar"][1],d["holm_calmar"],s["cagr"],s["mdd"],s["calmar"],s["sharpe"],x["p_calmar"][1],o[nm]["HOLD_cost2x"]["calmar"],o[nm]["attrib"]["frac_off"],o[nm]["avg_mult"],o[nm]["corr_R0052"]))
    print({k:(round(v["calmar"],2),round(v["sharpe"],2),round(v["p"],3)) for k,v in o["base"].items()},o["diag"])
    fig,ax=plt.subplots(1,2,figsize=(14,5.5))
    for nm in P:
        a=ax[1] if nm=="R0145" else ax[0];a.plot((1+run(nm).loc[HOLD[0]:]).cumprod(),label=nm,lw=1)
    ax[0].plot((1+tt.loc[HOLD[0]:]).cumprod(),'k--',lw=2,label="turtle");ax[1].plot((1+b52h).cumprod(),'k--',label="R0052");ax[1].plot((1+bases["R0131"].loc[HOLD[0]:]).cumprod(),'k',lw=2,label="R0131")
    for a,t in zip(ax,["turtle overlays HOLD","R0052 overlays HOLD"]):a.set_yscale("log");a.legend(fontsize=7);a.set_title(t)
    plt.tight_layout();plt.savefig(CH / "b27_overview.png",dpi=110)
