import json,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from b1 import met,holm,dsr,A,sma
from b4 import judge,sim,band
from b6 import D_,vol
from b_common import get_btc,HOLD,DEV33,spot
from strat_lib import turtle
from tr_hist import TR0

DEV_ROT=("2018-03-05","2022-12-31")

def turtle_pos(c):
    hi=c.rolling(20).max().shift(1); ex=c.rolling(10).min().shift(1)
    pos=pd.Series(np.nan,c.index); pos[c>hi]=1.0; pos[c<ex]=0.0; return pos.ffill().fillna(0)

def dvol_down(c,L=30):
    r=c.pct_change(); rd=r.clip(upper=0)
    return rd.rolling(L).std()*np.sqrt(A)

def load_chain(path):
    # blockchain.info: "date,value" without header sometimes
    raw=open(path).read().strip().splitlines()
    rows=[]
    for line in raw:
        if not line or line.lower().startswith("timestamp"): continue
        a,b=line.split(",")[:2]
        rows.append((pd.Timestamp(a),float(b)))
    s=pd.Series({t:v for t,v in rows}).sort_index()
    s=s[~s.index.duplicated(keep="last")].asfreq("D").ffill()
    return s

def r122(fm=1.0):
    c=D_()["BTC"].close; pos=turtle_pos(c)
    w=band(((0.5/dvol_down(c)).clip(upper=1.5)*pos))
    return sim(c,w,fee=0.001*fm)

def r123(fm=1.0):
    c=D_()["BTC"].close
    v=pd.read_csv("data/btcusdt_binance_1d.csv",parse_dates=["date"],index_col="date").volume.astype(float).reindex(c.index).ffill()
    r=c.pct_change(); sig=vol(c,30)/np.sqrt(A)  # daily sigma
    panic=(r.shift(1)<-2*sig.shift(1))&(v.shift(1)>2*v.rolling(20).mean().shift(1))
    # hold 1 day: weight = panic.astype float (signal known at t-1 close for day t via shift already on r,v)
    w=panic.astype(float)
    return sim(c,w,fee=0.001*fm)

def r124(fm=1.0):
    c=D_()["BTC"].close; e=spot("eth").reindex(c.index).ffill()
    lead=(e.pct_change()-c.pct_change()).shift(1)>0
    pos=turtle_pos(c); w=band((0.5/vol(c,30)).clip(upper=1.5)*pos)
    mult=pd.Series(np.where(lead.fillna(False),1.0,0.5),c.index)
    return sim(c,band((w*mult).clip(upper=1.5)),fee=0.001*fm)

def r125(fm=1.0):
    c=D_()["BTC"].close; h=load_chain("data/btc_hashrate.csv").reindex(c.index).ffill()
    on=(sma(h,30)>sma(h,150)).shift(1).fillna(False)
    pos=turtle_pos(c); w=band((0.5/vol(c,30)).clip(upper=1.5)*pos)
    mult=pd.Series(np.where(on,1.0,0.5),c.index)
    return sim(c,band((w*mult).clip(upper=1.5)),fee=0.001*fm)

def r126(fm=1.0):
    c=D_()["BTC"].close; d=load_chain("data/btc_difficulty.csv").reindex(c.index).ffill()
    up=(d.pct_change(7).shift(1)>0).fillna(False)
    pos=turtle_pos(c); w=band((0.5/vol(c,30)).clip(upper=1.5)*pos)
    mult=pd.Series(np.where(up,1.0,0.5),c.index)
    return sim(c,band((w*mult).clip(upper=1.5)),fee=0.001*fm)

def r127(fm=1.0):
    c=D_()["BTC"].close; r=c.pct_change(); sig=vol(c,30)/np.sqrt(A)
    panic=(r.shift(1)<-2*sig.shift(1))
    pos=turtle_pos(c)
    # block new entries the day after panic: if panic and previous pos was 0, stay 0; if already in, keep turtle exit rules
    raw=pos.copy()
    # entry is when pos goes 0->1; suppress entry on panic days
    entry=(pos==1)&(pos.shift(1)==0)
    pos2=pos.copy(); pos2[entry & panic]=0.0
    # after suppressed entry, need ffill from last valid - actually set to 0 until next real entry
    # simpler: pos2 = pos where not (entry&panic) else 0, then if we zeroed an entry, stay flat until exit would have happened - messy
    # cleaner: multiply weights by 0 on panic day only for that day (skip one day of exposure after crash)
    w=band((0.5/vol(c,30)).clip(upper=1.5)*pos)
    mult=pd.Series(np.where(panic,0.0,1.0),c.index)
    return sim(c,band(w*mult),fee=0.001*fm)

RUN={"R0122":r122,"R0123":r123,"R0124":r124,"R0125":r125,"R0126":r126,"R0127":r127}
P={"R0122":DEV33,"R0123":DEV33,"R0124":DEV_ROT,"R0125":DEV33,"R0126":DEV33,"R0127":DEV33}

if __name__=="__main__":
    o={};ps=[];TR=list(TR0)
    for nm,per in P.items():
        r,b=get_btc(RUN[nm](),per);x=judge(r,b)
        s=float(x["strategy"]["sharpe"]);TR.append(0.0 if s!=s else s);x["deflated"]=dsr(r,list(TR))
        o[nm]={"DEV":x,"DEV_cost2x":met(get_btc(RUN[nm](2.0),per)[0])};ps.append(x["p_calmar"][1])
    for nm,h in zip(P,holm(ps)):o[nm]["DEV"]["holm_calmar"]=h
    for nm in P:
        if o[nm]["DEV"]["verdict"]!="FAIL":
            r,b=get_btc(RUN[nm](),HOLD);o[nm]["HOLD"]=judge(r,b);o[nm]["HOLD_cost2x"]=met(get_btc(RUN[nm](2.0),HOLD)[0])
    r,b=get_btc(turtle(D_()["BTC"].close),HOLD);o["base_R0084"]=judge(r,b)
    json.dump(o,open("results_b24.json","w"),indent=1,default=float)
    open("tr_hist.py","w").write("TR0="+repr([float(x) for x in TR])+"\n")
    for n,v in o.items():
        if "strategy" in v:
            s=v["strategy"];print(n,v["verdict"],"Cal %.3f Sh %.2f p %.3f"%(s["calmar"],s["sharpe"],v["p_calmar"][1]));continue
        for p,x in v.items():
            if "strategy" in x:
                s=x["strategy"];print(n,p,x["verdict"],"Cal %.3f/%.3f Sh %.2f p %.3f holm %.3f CAGR %.3f MDD %.3f"%(s["calmar"],x["bh"]["calmar"],s["sharpe"],x["p_calmar"][1],x.get("holm_calmar",-1),s["cagr"],s["mdd"]))
            else:print(n,p,"Cal %.3f"%x["calmar"])
