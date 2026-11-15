import json,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
from b1 import met,holm,dsr
from b4 import judge,sim,band
from b6 import D_,vol,hyb
from b_common import get_btc,HOLD,DEV33
from b25 import turtle_w,r0052,attrib,w29,r3,mix34,tb
from b26 import r52g
from b32 import tw,gm,al,run as run32
from strat_lib import turtle
from tr_hist import TR0
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)

def ac_mult(c):
    lr=np.log(c).diff(); ac=lr.rolling(10).corr(lr.shift(1)).shift(1)
    m=pd.Series(1.0,c.index); m[ac<0]=0.5; return m

def r0192(fm=1.0):
    D=D_();c,f=D["BTC"].close,D["fBTC"];mult=ac_mult(c)
    w=w29(c);ww=w*mult;a=hyb(c,f,ww,fm=fm);x=r3(fm);m=mix34(a,x,0.2,fm)
    y=tb().reindex(m.index).ffill();u=(1-ww.clip(upper=1)).reindex(m.index).fillna(0)
    return m+u.shift().fillna(0)*y, mult

def hurst(x):
    y=x-x.mean();z=np.cumsum(y);R=z.max()-z.min();S=x.std()
    return np.log(R/S)/np.log(len(x)) if S>0 else np.nan

def ent(x):
    p=(x>0).mean()
    return 0.0 if p in (0,1) else -(p*np.log2(p)+(1-p)*np.log2(1-p))

def turtle_age(c,fm=1.0,age=15):
    hi=c.rolling(20).max().shift(1); ex=c.rolling(10).min().shift(1)
    pos=pd.Series(0.0,c.index);mult=pd.Series(1.0,c.index);st=0;n=0
    for t in c.index:
        if st and c.loc[t]<ex.loc[t]: st=0;n=0
        elif not st and c.loc[t]>hi.loc[t]: st=1;n=0
        elif st: n+=1
        mm=0.5 if (st and n>age) else 1.0
        pos.loc[t]=st*mm; mult.loc[t]=mm
    return sim(c,band((0.5/vol(c,30)).clip(upper=1.5)*pos),fee=0.001*fm),mult

def px(p,i):
    s=pd.read_csv(p,parse_dates=["date"]).set_index("date")["close"]
    if s.index.tz is not None: s.index=s.index.tz_localize(None)
    return al(s,i)

def mult_for(nm,c):
    i=c.index;d=D_()["BTC"];lr=np.log(c).diff()
    if nm=="R0193":
        h=lr.rolling(100).apply(hurst,raw=True).shift(1); return gm(~(h<0.5),i)
    if nm=="R0194":
        e=lr.rolling(20).apply(ent,raw=True).shift(1); return gm(~(e>0.97),i)
    if nm=="R0196":
        pk=np.sqrt((np.log(d.high/d.low)**2).rolling(20).mean()/(4*np.log(2)))
        cc=lr.rolling(20).std(); r=(pk/cc).shift(1); return gm(~(r>1.3),i)
    if nm=="R0197":
        return gm(~pd.Series(i.day<=2,i),i)
    if nm=="R0198":
        alts=[px(f"data/{a}usdt_binance_1d.csv",i).pct_change(20) for a in ["eth","sol","avax"]]
        s=(c.pct_change(20)-pd.concat(alts,axis=1).mean(axis=1)).shift(1); return gm(~(s<-0.05),i)
    if nm=="R0199":
        s=c.rolling(200).mean(); sl=(s/s.shift(50)-1).shift(1); return gm(~(sl<0),i)
    raise KeyError(nm)

def run(nm,fm=1.0,want_mult=False):
    c=D_()["BTC"].close
    if nm=="R0192": r,m=r0192(fm)
    elif nm=="R0195": r,m=turtle_age(c,fm)
    else: r,m=tw(c,mult_for(nm,c),fm)
    return (r,m) if want_mult else r

P={k:DEV33 for k in ["R0192","R0193","R0194","R0195","R0196","R0197"]}
P["R0198"]=("2020-10-01","2022-12-31");P["R0199"]=DEV33

if __name__=="__main__":
    o={};ps=[];TR=list(TR0);c=D_()["BTC"].close
    assert len(TR)==192,len(TR)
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
    r131,_=r52g();r189=run32("R0189")
    from b28 import run as run28
    bases={"turtle":tt,"R0052":b52,"R0189":r189,"R0131":r131,"R0152":run28("R0152")}
    o["base"]={k:dict(met(get_btc(v,HOLD)[0]),p=judge(*get_btc(v,HOLD))["p_calmar"][1],
                      dev=met(get_btc(v,DEV33)[0])["calmar"]) for k,v in bases.items()}
    o["R0052_cost2x"]=met(get_btc(r0052(2.0),HOLD)[0])
    json.dump(o,open("results_b33.json","w"),indent=1,default=float)
    open("tr_hist.py","w").write("TR0="+repr([float(x) for x in TR])+"\n")
    for nm in P:
        x=o[nm]["HOLD"];s=x["strategy"];d=o[nm]["DEV"]
        print(nm,x["verdict"],"DEV Cal %.2f p %.3f holm %.2f | HOLD Cal %.2f Sh %.2f p %.3f 2x %.2f | off %.2f avgm %.2f c52 %.2f cT %.2f"%(
            d["strategy"]["calmar"],d["p_calmar"][1],d["holm_calmar"],s["calmar"],s["sharpe"],x["p_calmar"][1],
            o[nm]["HOLD_cost2x"]["calmar"],o[nm]["attrib"]["frac_off"],o[nm]["avg_mult"],o[nm]["corr_R0052"],o[nm]["corr_turtle"]))
    print({k:(round(v["calmar"],2),round(v["sharpe"],2),round(v["p"],3),round(v["dev"],2)) for k,v in o["base"].items()},"R0052 2x",round(o["R0052_cost2x"]["calmar"],2))
    fig,ax=plt.subplots(1,2,figsize=(14,5.5));names=list(P)
    for k in ["R0052","R0189","R0131","R0152"]: ax[0].plot((1+bases[k].loc[HOLD[0]:]).cumprod(),label=k,lw=1)
    ax[0].plot((1+run("R0192").loc[HOLD[0]:]).cumprod(),'r',lw=2,label="R0192")
    for nm in names[1:]: ax[1].plot((1+run(nm).loc[HOLD[0]:]).cumprod(),label=nm,lw=1)
    ax[1].plot((1+tt.loc[HOLD[0]:]).cumprod(),'k--',lw=2,label="turtle")
    for a in ax:a.set_yscale("log");a.legend(fontsize=7)
    ax[0].set_title("B33 R0192 (R0052×autocorr) vs bases HOLD");ax[1].set_title("B33 R0193–R0199 HOLD")
    plt.tight_layout();plt.savefig(CH / "b33_overview.png",dpi=110);print("TR0 len",len(TR))
