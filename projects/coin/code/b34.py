import json,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
from b1 import met,holm,dsr
from b4 import judge,sim,band
from b6 import D_,vol,hyb
from b_common import get_btc,HOLD,DEV33
from b25 import turtle_w,r0052,attrib,w29,r3,mix34,tb,r0029
from b32 import tw,gm,al,atr20,run as run32
from b33 import px
from strat_lib import turtle
from tr_hist import TR0
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)

def acm(c,N=10,off=0.5):
    lr=np.log(c).diff(); ac=lr.rolling(N).corr(lr.shift(1)).shift(1)
    m=pd.Series(1.0,c.index); m[ac<0]=off; return m

def r52ac(N=10,off=0.5,fm=1.0):
    D=D_();c,f=D["BTC"].close,D["fBTC"];mult=acm(c,N,off)
    w=w29(c);ww=w*mult;a=hyb(c,f,ww,fm=fm);x=r3(fm);m=mix34(a,x,0.2,fm)
    y=tb().reindex(m.index).ffill();u=(1-ww.clip(upper=1)).reindex(m.index).fillna(0)
    return m+u.shift().fillna(0)*y, mult

def r29ac(N=10,off=0.5,fm=1.0):
    D=D_();c,f=D["BTC"].close,D["fBTC"];mult=acm(c,N,off)
    return hyb(c,f,w29(c)*mult,fm=fm),mult

def chand(fm=1.0,k=3.0):
    d=D_()["BTC"];c=d.close;a=atr20(d).shift(1)
    hi=c.rolling(20).max().shift(1);ex=c.rolling(10).min().shift(1)
    pos=pd.Series(0.0,c.index);st=0;pk=0.0;m=pd.Series(1.0,c.index)
    for t in c.index:
        x=c.loc[t]
        if st:
            pk=max(pk,x)
            if x<ex.loc[t] or (a.loc[t]==a.loc[t] and x<pk-k*a.loc[t]): st=0;m.loc[t]=0.5
        elif x>hi.loc[t]: st=1;pk=x
        pos.loc[t]=st
    return sim(c,band((0.5/vol(c,30)).clip(upper=1.5)*pos),fee=0.001*fm),m

def gold_mult(c):
    g=px("data/gold_gcf_yahoo_1d.csv",c.index).pct_change()
    rc=c.pct_change().rolling(20).corr(g).shift(1)
    return gm(~(rc>0.5),c.index)

def run(nm,fm=1.0,want_mult=False):
    c=D_()["BTC"].close
    if nm=="R0200": r,m=tw(c,acm(c,5),fm)
    elif nm=="R0201": r,m=tw(c,acm(c,20),fm)
    elif nm=="R0202": r,m=r52ac(5,fm=fm)
    elif nm=="R0203": r,m=r52ac(20,fm=fm)
    elif nm=="R0204": r,m=r52ac(10,0.0,fm)
    elif nm=="R0205": r,m=r29ac(10,fm=fm)
    elif nm=="R0206": r,m=chand(fm)
    elif nm=="R0207": r,m=tw(c,gold_mult(c),fm)
    return (r,m) if want_mult else r

P={k:DEV33 for k in ["R0200","R0201","R0202","R0203","R0204","R0205","R0206","R0207"]}
cal=lambda r,p:met(get_btc(r,p)[0])["calmar"]

if __name__=="__main__":
    o={};ps=[];TR=list(TR0);c=D_()["BTC"].close
    assert len(TR)==200,len(TR)
    for nm,per in P.items():
        r,b=get_btc(run(nm),per);x=judge(r,b)
        s=float(x["strategy"]["sharpe"]);TR.append(0.0 if s!=s else s);x["deflated"]=dsr(r,list(TR))
        o[nm]={"DEV":x};ps.append(x["p_calmar"][1])
    for nm,h in zip(P,holm(ps)):o[nm]["DEV"]["holm_calmar"]=h
    b52=r0052();b52h=b52.loc[HOLD[0]:HOLD[1]];tt=turtle(c);r29=r0029()
    for nm in P:
        r,m=run(nm,want_mult=True)
        o[nm]["HOLD"]=judge(*get_btc(r,HOLD))
        o[nm]["HOLD_cost2x"]=met(get_btc(run(nm,2.0),HOLD)[0])
        o[nm]["attrib"]=attrib(r,m,HOLD)
        o[nm]["corr_R0052"]=float(r.loc[HOLD[0]:HOLD[1]].corr(b52h))
        o[nm]["corr_turtle"]=float(r.loc[HOLD[0]:HOLD[1]].corr(tt.loc[HOLD[0]:HOLD[1]]))
        o[nm]["avg_mult"]=float(m.loc[HOLD[0]:HOLD[1]].mean())
    # diagnostics
    g={}
    for N in [5,10,20,40]:
        rt,_=tw(c,acm(c,N),1.0);r5,_=r52ac(N)
        g[N]={"turtle":(cal(rt,HOLD),cal(rt,DEV33)),"R0052":(cal(r5,HOLD),cal(r5,DEV33))}
    o["grid_N"]=g
    o["grid_off"]={f:(cal(r52ac(10,f)[0],HOLD),cal(r52ac(10,f)[0],DEV33)) for f in [0,0.25,0.5,0.75,1.0]}
    r192,m192=r52ac(10);o["R0192_attrib"]=attrib(r192,m192,HOLD);o["R0192_corr52"]=float(r192.loc[HOLD[0]:].corr(b52h))
    r189=run32("R0189");from b28 import run as run28;from b26 import r52g
    r131,_=r52g();r152=run28("R0152")
    cand={"R0192":r192,"R0189":r189,"R0131":r131,"R0152":r152,"R0052":b52,"turtle":tt}
    st={}
    for dd in [-90,-30,0,30,90]:
        s0=(pd.Timestamp(HOLD[0])+pd.Timedelta(days=dd)).strftime("%Y-%m-%d")
        v={k:cal(x,(s0,HOLD[1])) for k,x in cand.items()}
        st[dd]={"cal":v,"rank_R0192":sorted(v,key=v.get,reverse=True).index("R0192")+1}
    o["start_stab"]=st
    o["R0029_base"]=dict(HOLD=cal(r29,HOLD),DEV=cal(r29,DEV33))
    json.dump(o,open("results_b34.json","w"),indent=1,default=float)
    open("tr_hist.py","w").write("TR0="+repr([float(x) for x in TR])+"\n")
    for nm in P:
        x=o[nm]["HOLD"];s=x["strategy"];d=o[nm]["DEV"]
        print(nm,x["verdict"],"DEV Cal %.2f p %.3f holm %.2f | HOLD Cal %.2f Sh %.2f p %.3f 2x %.2f | off %.2f avgm %.2f c52 %.2f cT %.2f on %.2f offR %.2f"%(
            d["strategy"]["calmar"],d["p_calmar"][1],d["holm_calmar"],s["calmar"],s["sharpe"],x["p_calmar"][1],
            o[nm]["HOLD_cost2x"]["calmar"],o[nm]["attrib"]["frac_off"],o[nm]["avg_mult"],o[nm]["corr_R0052"],o[nm]["corr_turtle"],o[nm]["attrib"]["ret_on"],o[nm]["attrib"]["ret_off"]))
    print("gridN",{k:{a:tuple(round(z,2) for z in b) for a,b in v.items()} for k,v in g.items()})
    print("gridoff",{k:tuple(round(z,2) for z in v) for k,v in o["grid_off"].items()})
    print("R0192 attrib",o["R0192_attrib"],"R0029",o["R0029_base"])
    print("stab",{k:(v["rank_R0192"],{a:round(b,2) for a,b in v["cal"].items()}) for k,v in st.items()})
    fig,ax=plt.subplots(1,3,figsize=(18,5.5))
    Ns=[5,10,20,40];ax[0].plot(Ns,[g[n]["turtle"][0] for n in Ns],'o-',label="turtle×ac HOLD");ax[0].plot(Ns,[g[n]["R0052"][0] for n in Ns],'s-',label="R0052×ac HOLD")
    ax[0].plot(Ns,[g[n]["R0052"][1] for n in Ns],'s--',label="R0052×ac DEV");ax[0].plot(Ns,[g[n]["turtle"][1] for n in Ns],'o--',label="turtle×ac DEV")
    ax[0].axhline(1.79,c='gray',ls=':');ax[0].axhline(1.67,c='gray',ls='-.');ax[0].set_xscale("log");ax[0].set_xticks(Ns);ax[0].set_xticklabels(Ns);ax[0].set_title("autocorr window N vs Calmar");ax[0].legend(fontsize=7)
    fs=list(o["grid_off"]);ax[1].plot(fs,[o["grid_off"][f][0] for f in fs],'o-',label="HOLD");ax[1].plot(fs,[o["grid_off"][f][1] for f in fs],'s--',label="DEV");ax[1].set_title("R0052×ac10 off multiplier");ax[1].legend()
    for nm in P: ax[2].plot((1+run(nm).loc[HOLD[0]:]).cumprod(),label=nm,lw=1)
    ax[2].plot((1+r192.loc[HOLD[0]:]).cumprod(),'r',lw=2,label="R0192");ax[2].plot((1+tt.loc[HOLD[0]:]).cumprod(),'k--',lw=2,label="turtle")
    ax[2].set_yscale("log");ax[2].legend(fontsize=7);ax[2].set_title("B34 R0200–R0207 HOLD")
    plt.tight_layout();plt.savefig(CH / "b34_overview.png",dpi=110);print("TR0 len",len(TR))
