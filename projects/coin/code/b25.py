import json,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from b1 import met,holm,dsr,A,sma
from b4 import judge,sim,band
from b5 import r3
from b6 import D_,hyb,w29,vol
from b_common import get_btc,HOLD,DEV33,tb,mix34
from b24 import load_chain,turtle_pos
from strat_lib import turtle
from tr_hist import TR0

DEV34=("2020-04-13","2022-12-31")

def chain(path,L=1):
    """Load on-chain series; shift by L days AFTER daily ffill so only info aged >=L days is used."""
    s=load_chain(path).astype(float)
    return s.shift(L)

def gate_rising(series,n=7):
    return (series.pct_change(n)>0).fillna(False)

def turtle_w(c):
    pos=turtle_pos(c)
    return band((0.5/vol(c,30)).clip(upper=1.5)*pos)

def apply_gate_to_w(c,w,gate_on,fm=1.0,half=0.5):
    mult=pd.Series(np.where(gate_on.reindex(c.index).fillna(False),1.0,half),c.index)
    return sim(c,band((w*mult).clip(upper=1.5)),fee=0.001*fm), mult

def r0029(fm=1.0):
    D=D_();return hyb(D["BTC"].close,D["fBTC"],w29(D["BTC"].close),fm=fm)

def r0052(fm=1.0):
    D=D_();c,f=D["BTC"].close,D["fBTC"];w=w29(c)
    a=hyb(c,f,w,fm=fm);x=r3(fm);m=mix34(a,x,0.2,fm)
    ww=w.reindex(m.index).fillna(0);y=tb().reindex(m.index).ffill()
    return m+(1-ww.clip(upper=1)).shift().fillna(0)*y

def run(nm,fm=1.0,**kw):
    D=D_();c=D["BTC"].close;f=D["fBTC"]
    if nm=="R0128":
        g=gate_rising(chain("data/btc_difficulty.csv",2),7); w=turtle_w(c); r,_=apply_gate_to_w(c,w,g,fm); return r
    if nm=="R0129":
        g=gate_rising(chain("data/btc_difficulty.csv",1),7); w=turtle_w(c); r,_=apply_gate_to_w(c,w,g,fm); return r
    if nm=="R0130":
        # hybrid: scale weights then hyb
        g=gate_rising(chain("data/btc_difficulty.csv",1),7)
        w=w29(c); mult=pd.Series(np.where(g.reindex(c.index).fillna(False),1.0,0.5),c.index)
        return hyb(c,f,w*mult,fm=fm)
    if nm=="R0131":
        base=r0052(fm); 
        # approximate gate by scaling daily returns when off - better: rebuild
        g=gate_rising(chain("data/btc_difficulty.csv",1),7)
        # R0052 is return stream; apply multiplicative exposure proxy via mixing with cash yield days
        # Proper: scale underlying components - use weight proxy from R0029 part only is hard.
        # Reconstruct: 0.8*hyb(w*m)+0.2*r3 with cash on unused of w*m
        w=w29(c); mult=pd.Series(np.where(g.reindex(c.index).fillna(False),1.0,0.5),c.index)
        ww=w*mult; a=hyb(c,f,ww,fm=fm); x=r3(fm); m=mix34(a,x,0.2,fm)
        y=tb().reindex(m.index).ffill(); unused=(1-ww.clip(upper=1)).reindex(m.index).fillna(0)
        return m+unused.shift().fillna(0)*y
    if nm=="R0132":
        g=gate_rising(chain("data/btc_hashrate.csv",1),7); w=turtle_w(c); r,_=apply_gate_to_w(c,w,g,fm); return r
    if nm=="R0133":
        d=chain("data/btc_difficulty.csv",1); g=(d>sma(d,150)).fillna(False)
        w=turtle_w(c); r,_=apply_gate_to_w(c,w,g,fm); return r
    if nm=="R0134":
        r=c.pct_change(); sk=r.rolling(60).skew().shift(1)
        g=~(sk<-0.5); w=turtle_w(c); r2,_=apply_gate_to_w(c,w,g.fillna(True),fm); return r2
    if nm=="R0135":
        o=D_()["BTC"].open; h=D_()["BTC"].high; l=D_()["BTC"].low
        rng=((h-l)/c).replace([np.inf,-np.inf],np.nan)
        z=(rng-rng.rolling(20).mean())/rng.rolling(20).std()
        hot=(z.shift(1)>1.5).fillna(False)
        pos=turtle_pos(c); entry=(pos==1)&(pos.shift(1)==0)
        pos2=pos.copy(); pos2[entry & hot]=0.0
        # after blocked entry, remain flat until a new entry opportunity when not hot
        # rebuild: start from 0, apply turtle logic with entry block
        pos3=pd.Series(0.0,c.index); state=0.0
        hi=c.rolling(20).max().shift(1); ex=c.rolling(10).min().shift(1)
        for t in c.index:
            if state==1 and c.loc[t]<ex.loc[t]: state=0.0
            elif state==0 and c.loc[t]>hi.loc[t] and not hot.loc[t]: state=1.0
            pos3.loc[t]=state
        w=band((0.5/vol(c,30)).clip(upper=1.5)*pos3)
        return sim(c,w,fee=0.001*fm)
    raise KeyError(nm)

P={"R0128":DEV33,"R0129":DEV33,"R0130":DEV33,"R0131":DEV34,"R0132":DEV33,"R0133":DEV33,"R0134":DEV33,"R0135":DEV33}

def attrib(ret,mult,per):
    r=ret.loc[per[0]:per[1]]; m=mult.reindex(r.index).fillna(1.0)
    on=m>0.75; off=~on
    return dict(frac_off=float((~on).mean()), ret_on=float(r[on].sum()) if on.any() else 0.0,
                ret_off=float(r[off].sum()) if off.any() else 0.0,
                n_on=int(on.sum()), n_off=int(off.sum()))

if __name__=="__main__":
    o={};ps=[];TR=list(TR0)
    for nm,per in P.items():
        r,b=get_btc(run(nm),per);x=judge(r,b)
        s=float(x["strategy"]["sharpe"]);TR.append(0.0 if s!=s else s);x["deflated"]=dsr(r,list(TR))
        o[nm]={"DEV":x,"DEV_cost2x":met(get_btc(run(nm,2.0),per)[0])};ps.append(x["p_calmar"][1])
    for nm,h in zip(P,holm(ps)):o[nm]["DEV"]["holm_calmar"]=h
    for nm in P:
        if o[nm]["DEV"]["verdict"]!="FAIL":
            r,b=get_btc(run(nm),HOLD);o[nm]["HOLD"]=judge(r,b);o[nm]["HOLD_cost2x"]=met(get_btc(run(nm,2.0),HOLD)[0])
    # baselines + attribution + HOLD grid
    c=D_()["BTC"].close
    o["base_R0084"]=judge(*get_btc(turtle(c),HOLD))
    o["base_R0029"]=judge(*get_btc(r0029(),HOLD))
    o["base_R0052"]=judge(*get_btc(r0052(),HOLD))
    grid=[]
    for L in[1,2]:
      for n in[3,7,14,30]:
        g=gate_rising(chain("data/btc_difficulty.csv",L),n)
        w=turtle_w(c); r,mult=apply_gate_to_w(c,w,g)
        for phase,per in[("DEV",DEV33),("HOLD",HOLD)]:
          rr=r.loc[per[0]:per[1]]; m=met(rr); a=attrib(r,mult,per)
          grid.append(dict(L=L,n=n,phase=phase,calmar=m["calmar"],sharpe=m["sharpe"],cagr=m["cagr"],mdd=m["mdd"],**a))
    o["grid"]=grid
    # attribution for main HOLD strategies with gates
    for nm,L,n,kind in[("R0128",2,7,"diff"),("R0129",1,7,"diff"),("R0132",1,7,"hash")]:
      path="data/btc_difficulty.csv" if kind=="diff" else "data/btc_hashrate.csv"
      g=gate_rising(chain(path,L),n); w=turtle_w(c); r,mult=apply_gate_to_w(c,w,g)
      o.setdefault("attrib",{})[nm]=attrib(r,mult,HOLD)
    json.dump(o,open("results_b25.json","w"),indent=1,default=float)
    open("tr_hist.py","w").write("TR0="+repr([float(x) for x in TR])+"\n")
    for n,v in o.items():
      if n in("grid","attrib"): continue
      if "strategy" in v:
        s=v["strategy"]; print(n,v["verdict"],"Cal %.3f Sh %.2f p %.3f"%(s["calmar"],s["sharpe"],v["p_calmar"][1])); continue
      for p,x in v.items():
        if "strategy" in x:
          s=x["strategy"]; print(n,p,x["verdict"],"Cal %.3f/%.3f Sh %.2f p %.3f holm %.3f CAGR %.3f MDD %.3f"%(s["calmar"],x["bh"]["calmar"],s["sharpe"],x["p_calmar"][1],x.get("holm_calmar",-1),s["cagr"],s["mdd"]))
        else: print(n,p,"Cal %.3f"%x["calmar"])
    print("ATTR",o["attrib"])
    print(pd.DataFrame(grid).query("phase=='HOLD'")[["L","n","calmar","sharpe","frac_off","ret_on","ret_off"]].round(3).to_string())
