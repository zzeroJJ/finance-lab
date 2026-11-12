import json,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from b1 import met,holm,dsr,A,sma
from b4 import judge,sim,band,ens
from b6 import D_,hyb,w29,vol
from b_common import spot,get_btc,HOLD,DEV33,tb
from tr_hist import TR0
DEV_ROT=("2018-03-05","2022-12-31");DEV_SOL=("2021-02-27","2022-12-31")

def sleeve_r29(c,fm=1.0):
    return sim(c,w29(c),fee=0.001*fm)

def sleeve_hyb(c,f,fm=1.0):
    return hyb(c,f,w29(c),fm=fm)

def rot_n(lb=20,fm=1.0,dead=0.0,sw_fee=0.001,pure=False,use_hyb=False):
    b,e=spot("btc"),spot("eth")
    if use_hyb:
        Db=D_(); fb,fe=Db["fBTC"],Db["fETH"]
        # ETH funding series exists as fETH
        rb=sleeve_hyb(b,fb,fm); re=sleeve_hyb(e,fe,fm)
    elif pure:
        rb,re=b.pct_change().fillna(0),e.pct_change().fillna(0)
    else:
        rb,re=sleeve_r29(b,fm),sleeve_r29(e,fm)
    rs=(e.pct_change(lb)-b.pct_change(lb)).shift(1)  # no look-ahead
    i=rb.index.intersection(re.index).intersection(rs.dropna().index)
    rs=rs.reindex(i); 
    if dead>0:
        ch=pd.Series(np.nan,index=i)
        ch[rs>dead]=1.0; ch[rs<-dead]=0.0; ch=ch.ffill().fillna(0.0)
    else:
        ch=(rs>0).astype(float)
    sw=ch.diff().abs().fillna(0)
    return ch*re.loc[i]+(1-ch)*rb.loc[i]-sw*sw_fee*fm

def rot3(fm=1.0,lb=20,sw_fee=0.001):
    keys=["btc","eth","sol"]; cs={k:spot(k) for k in keys}
    rets={k:sleeve_r29(cs[k],fm) for k in keys}
    mom=pd.DataFrame({k:cs[k].pct_change(lb).shift(1) for k in keys})
    i=rets["btc"].index
    for k in keys: i=i.intersection(rets[k].dropna().index).intersection(mom[k].dropna().index)
    mom=mom.reindex(i); choice=mom.idxmax(axis=1)
    out=pd.Series(0.0,index=i)
    for k in keys: out=out+rets[k].loc[i]*(choice==k)
    sw=(choice!=choice.shift()).astype(float).fillna(0)
    return out-sw*sw_fee*fm

def turtle_ch(c,n_ent=20,n_ex=10,fm=1.0,vol_tgt=False,use_hyb=False,gate_rs=False):
    hi=c.rolling(n_ent).max().shift(1); ex=c.rolling(n_ex).min().shift(1)
    pos=pd.Series(np.nan,c.index); pos[c>hi]=1.0; pos[c<ex]=0.0; pos=pos.ffill().fillna(0)
    if gate_rs:
        e=spot("eth").reindex(c.index).ffill(); rs=(e.pct_change(20)-c.pct_change(20)).shift(1)
        pos=pos.where(rs<=0,0.0)  # only when BTC favored
    if vol_tgt:
        w=band(sum((tv/vol(c,L)).clip(upper=1.5) for L in(20,30,60) for tv in(.4,.5,.6))/9*pos)
    else:
        w=band((0.5/vol(c,30)).clip(upper=1.5)*pos)
    if use_hyb:
        return hyb(c,D_()["fBTC"],w,fm=fm)
    return sim(c,w,fee=0.001*fm)

def bb_squeeze(c,fm=1.0):
    m=c.rolling(20).mean(); sd=c.rolling(20).std(); up=m+2*sd; bw=(4*sd)/m
    pct=bw.rolling(365,min_periods=180).rank(pct=True).shift(1)
    pos=pd.Series(np.nan,c.index)
    pos[(pct<0.20)&(c>up.shift(1))]=1.0
    pos[c<sma(c,20)]=0.0
    pos=pos.ffill().fillna(0)
    w=band((0.5/vol(c,30)).clip(upper=1.5)*pos)
    return sim(c,w,fee=0.001*fm)

def gold_gate(c,f,fm=1.0):
    g=D_()["gold"].reindex(c.index).ffill()
    on=(g>sma(g,150)).shift(1).fillna(False)
    w=w29(c); w=w.where(on,w*0.5)
    return hyb(c,f,w,fm=fm)

def run(nm,fm=1.0,**kw):
    D=D_(); c=D["BTC"].close; f=D["fBTC"]
    if nm=="R0101": return rot_n(10,fm,**{k:kw[k] for k in kw if k in("dead","sw_fee")})
    if nm=="R0102": return rot_n(20,fm,**{k:kw[k] for k in kw if k in("dead","sw_fee")})
    if nm=="R0103": return rot_n(40,fm)
    if nm=="R0104": return rot_n(20,fm,dead=kw.get("dead",0.02))
    if nm=="R0105": return rot3(fm)
    if nm=="R0106": return rot_n(20,fm,pure=True)
    if nm=="R0107": return rot_n(20,fm,use_hyb=True)
    if nm=="R0108": return turtle_ch(c,55,20,fm)
    if nm=="R0109": return turtle_ch(c,10,5,fm)
    if nm=="R0110": return turtle_ch(c,20,10,fm,vol_tgt=True)
    if nm=="R0111": return turtle_ch(c,20,10,fm,use_hyb=True)
    if nm=="R0112": return turtle_ch(c,20,10,fm,gate_rs=True)
    if nm=="R0113": return bb_squeeze(c,fm)
    if nm=="R0114": return gold_gate(c,f,fm)
    raise KeyError(nm)

P={
 "R0101":DEV_ROT,"R0102":DEV_ROT,"R0103":DEV_ROT,"R0104":DEV_ROT,
 "R0105":DEV_SOL,"R0106":DEV_ROT,"R0107":DEV_ROT,
 "R0108":DEV33,"R0109":DEV33,"R0110":DEV33,"R0111":DEV33,"R0112":DEV33,
 "R0113":DEV33,"R0114":DEV_ROT,
}

if __name__=="__main__":
    o={}; ps=[]; TR=list(TR0)
    for nm,per in P.items():
        r,b=get_btc(run(nm),per); x=judge(r,b)
        s=float(x["strategy"]["sharpe"]); TR.append(0.0 if s!=s else s)
        x["deflated"]=dsr(r,list(TR))
        o[nm]={"DEV":x,"DEV_cost2x":met(get_btc(run(nm,2.0),per)[0])}
        ps.append(x["p_calmar"][1])
    for nm,h in zip(P,holm(ps)): o[nm]["DEV"]["holm_calmar"]=h
    for nm in P:
        if o[nm]["DEV"]["verdict"]!="FAIL":
            r,b=get_btc(run(nm),HOLD); o[nm]["HOLD"]=judge(r,b)
            o[nm]["HOLD_cost2x"]=met(get_btc(run(nm,2.0),HOLD)[0])
    # baselines for report
    from b12 import run as r12
    from strat_lib import turtle
    for label,fn,per in [("base_R0054_raw",lambda: r12("R0054"),HOLD),("base_R0084",lambda: turtle(D_()["BTC"].close),HOLD),
                         ("base_R0102",lambda: run("R0102"),HOLD)]:
        r,b=get_btc(fn(),per); o[label]=judge(r,b)
    json.dump(o,open("results_b22.json","w"),indent=1,default=float)
    open("tr_hist.py","w").write("TR0="+repr([float(x) for x in TR])+"\n")
    for n,v in o.items():
        if "strategy" in v:
            s=v["strategy"]; print(n,v["verdict"],"Cal %.3f Sh %.2f p %.3f"%(s["calmar"],s["sharpe"],v["p_calmar"][1]))
            continue
        for p,x in v.items():
            if "strategy" in x:
                s,b=x["strategy"],x["bh"]
                print(n,p,x["verdict"],"Cal %.3f/%.3f Sh %.2f/%.2f p %.3f holm %.3f CAGR %.3f MDD %.3f"%(s["calmar"],b["calmar"],s["sharpe"],b["sharpe"],x["p_calmar"][1],x.get("holm_calmar",-1),s["cagr"],s["mdd"]))
            else:
                print(n,p,"Cal %.3f"%x["calmar"])
