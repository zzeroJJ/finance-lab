import json,numpy as np,pandas as pd
from b1 import met,holm,dsr,A,sma
from b4 import judge,ens,band
from b5 import r3
from b6 import D_,hyb,w29,vol
from b8 import w33,TR as TR8
HOLD=("2023-01-01","2026-11-03");DEV33=("2018-02-15","2022-12-31");DEV34=("2020-04-13","2022-12-31");DEV40=("2019-07-01","2022-12-31")
TR=list(TR8)
_R={}
def r3i(fm,aum):
    k=(fm,aum)
    if k not in _R:
        from xs import panels,backtest,mom_score;_R[k]=backtest(panels(),mom_score,fund_mult=fm,aum=aum).ret
    return _R[k]
def mix(a,x,s=0.2,fm=1.0):i=a.index.intersection(x.index);return (1-s)*a.loc[i]+s*x.loc[i]-0.0005*fm*0.02
def hybm(c,lo,f,w,L=3,fm=1.0):
    w=w.fillna(0);p=(w-1).clip(lower=0)/(1-1/L);s=w-p;sh,ph=s.shift().fillna(0),p.shift().fillna(0)
    r=c.pct_change().fillna(0);dd=lo/c.shift()-1;liq=(dd<=-(1/L-0.005))&(ph>0)
    pp=(ph*r).where(~liq,-ph/L-0.005*ph-0.0005*ph);fr=f.where(f.notna(),0.10/A);fc=ph*fr
    cost=(s.diff().abs()*0.001*fm+p.diff().abs()*0.0005*fm).shift().fillna(0)
    out=sh*r+pp-cost-(fc.clip(lower=0)*fm+fc.clip(upper=0));out.attrs["nliq"]=int(liq.sum());return out
def r40(fm=1.0):
    d=pd.read_csv("data/btcusdt_binance_4h.csv",parse_dates=["dt"],index_col="dt").astype(float);c=d.close;A6=A*6
    v=lambda L:np.log(c).diff().rolling(L*6).std()*np.sqrt(A6)
    w=band(sum((tv/v(L)).clip(upper=1.5) for L in(20,30,60) for tv in(.4,.5,.6))/9*ens(c,tuple(n*6 for n in(130,140,150,160,170))))
    w=w.fillna(0);wh=w.shift().fillna(0);r=c.pct_change().fillna(0);sp=w.clip(upper=1);ex=(w-1).clip(lower=0)
    f=D_()["fBTC"];fd=f.reindex(c.index.floor("D")).values;fr=pd.Series(np.where(np.isnan(fd),0.10/A,fd)/6,c.index);fc=ex.shift().fillna(0)*fr
    r4=wh*r-(sp.diff().abs()*0.001*fm+ex.diff().abs()*0.0005*fm).shift().fillna(0)-(fc.clip(lower=0)*fm+fc.clip(upper=0))
    return (1+r4).groupby(r4.index.floor("D")).prod()-1
def w41(c,m=0.5):w=w29(c);return w*np.where(np.isin(c.index.weekday,[4,5]),m,1.0)
def run(nm,fm=1.0,**kw):
    D=D_();c=D["BTC"].close;f=D["fBTC"];lo=D["BTC"].low
    if nm=="R0036":return mix(hyb(c,f,w33(c),fm=fm),r3(fm),kw.get("s3",0.2),fm)
    if nm=="R0037":return mix(hyb(c,f,w29(c),fm=fm),r3i(fm,kw.get("aum",1e6)),0.2,fm)
    if nm=="R0038":return hybm(c,lo,f,w29(c),kw.get("L",3),fm)
    if nm=="R0039":return mix(hybm(c,lo,f,w29(c),kw.get("L",3),fm),r3(fm),0.2,fm)
    if nm=="R0040":return r40(fm)
    if nm=="R0041":return hyb(c,f,pd.Series(w41(c,kw.get("m",0.5)),c.index),fm=fm)
def get(nm,per,fm=1.0,**kw):
    r=run(nm,fm,**kw).loc[per[0]:per[1]];b=D_()["BTC"].close.pct_change().fillna(0).reindex(r.index);assert b.notna().all() and r.notna().all() and len(r)>300,nm;return r,b
P={"R0036":DEV34,"R0037":DEV34,"R0038":DEV33,"R0039":DEV34,"R0040":DEV40,"R0041":DEV33}
if __name__=="__main__":
    o={};ps=[]
    for nm,per in P.items():
        r,b=get(nm,per);x=judge(r,b);TR.append(x["strategy"]["sharpe"]);x["deflated"]=dsr(r,list(TR));o[nm]={"DEV":x,"DEV_cost2x":met(get(nm,per,2.0)[0])};ps.append(x["p_calmar"][1])
    for nm,h in zip(P,holm(ps)):o[nm]["DEV"]["holm_calmar"]=h
    for nm in P:
        if o[nm]["DEV"]["verdict"]!="FAIL":r,b=get(nm,HOLD);o[nm]["HOLD"]=judge(r,b);o[nm]["HOLD_cost2x"]=met(get(nm,HOLD,2.0)[0])
    D=D_();c=D["BTC"].close;f=D["fBTC"]
    o["ref"]={"R0029_DEV40":met(hyb(c,f,w29(c)).loc[DEV40[0]:DEV40[1]]),"R0034_DEV34":met(run("R0037",aum=None).loc[DEV34[0]:DEV34[1]]) if False else None,
              "R0029_HOLD":met(hyb(c,f,w29(c)).loc[HOLD[0]:HOLD[1]]),"R0038_nliq_all":hybm(c,D["BTC"].low,f,w29(c)).attrs["nliq"]}
    json.dump(o,open("results_b9.json","w"),indent=1,default=float)
    for n,v in o.items():
        if n=="ref":print(v);continue
        for p,x in v.items():
            if "strategy" in x:s,b=x["strategy"],x["bh"];print(n,p,x["verdict"],s["start"],s["end"],"CAGR %.3f/%.3f MDD %.3f/%.3f Cal %.3f/%.3f Sh %.2f/%.2f pCal %.3f"%(s["cagr"],b["cagr"],s["mdd"],b["mdd"],s["calmar"],b["calmar"],s["sharpe"],b["sharpe"],x["p_calmar"][1]),"holm",round(x.get("holm_calmar",-1),3),"dsr",round(x.get("deflated",{}).get("dsr",-1),2))
            else:print(n,p,"CAGR %.3f MDD %.3f Cal %.3f"%(x["cagr"],x["mdd"],x["calmar"]))
