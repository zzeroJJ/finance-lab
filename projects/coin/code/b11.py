import json,numpy as np,pandas as pd
from b1 import met,holm,dsr,A
from b4 import judge,sim,ens,band
from b6 import D_,hyb,w29,vol
from b10 import TR as TR10,sok
HOLD=("2023-01-01","2026-11-03");DEV33=("2018-02-15","2022-12-31");DEV47=("2018-03-05","2022-12-31");DEV48=("2020-07-01","2022-12-31")
TR=list(TR10)+[1.14,1.19,1.50,1.53]
def spot(k):return pd.read_csv(f"data/{k}usdt_binance_1d.csv",parse_dates=["date"],index_col="date").close.astype(float).asfreq("D").ffill().loc[:"2026-11-03"]
def r47(fm=1.0):
    R={}
    for k in["btc","eth","sol"]:
        c=spot(k);s=c.index[0]+pd.Timedelta(days=200);R[k]=sim(c,w29(c),fee=0.001*fm).loc[s:]
    R=pd.DataFrame(R);n=R.notna().sum(1);return R.fillna(0).sum(1)/n-0.001*fm*0.02
_R={}
def r3L(fm,lb):
    if (fm,lb) not in _R:
        from xs import panels,backtest,mom_score;_R[(fm,lb)]=backtest(panels(),mom_score,lookback=lb,fund_mult=fm).ret
    return _R[(fm,lb)]
def tb():
    t=pd.read_csv("data/dtb3_fred.csv",parse_dates=["observation_date"],index_col="observation_date").DTB3;t=pd.to_numeric(t,errors="coerce").asfreq("D").ffill();return t/100/365
def w50(c,hi=0.7,lo=1.2):
    pc=vol(c,30).rolling(365,min_periods=180).rank(pct=True).shift(1);m=pd.Series(np.where(pc>0.8,hi,np.where(pc<0.2,lo,1.0)),c.index)
    return band(sum(((tv*m)/vol(c,L)).clip(upper=1.5) for L in(20,30,60) for tv in(.4,.5,.6))/9*ens(c))
def w51(c):w=w29(c);return w.where(c.index.weekday==6).ffill()
def run(nm,fm=1.0,**kw):
    D=D_();c=D["BTC"].close;f=D["fBTC"]
    if nm=="R0047":return r47(fm)
    if nm=="R0048":
        a=hyb(c,f,w29(c),fm=fm);x=r3L(fm,kw.get("lb",90));i=a.index.intersection(x.index);return 0.8*a.loc[i]+0.2*x.loc[i]-0.0005*fm*0.02
    if nm=="R0049":
        w=w29(c).fillna(0);y=tb().reindex(c.index).ffill();return hyb(c,f,w,fm=fm)+(1-w.clip(upper=1)).shift().fillna(0)*y
    if nm=="R0050":return hyb(c,f,w50(c,**kw),fm=fm)
    if nm=="R0051":return hyb(c,f,w51(c),fm=fm)
def get(nm,per,fm=1.0,**kw):
    r=run(nm,fm,**kw).loc[per[0]:per[1]];b=D_()["BTC"].close.pct_change().fillna(0).reindex(r.index);assert b.notna().all() and r.notna().all() and len(r)>300,nm;return r,b
P={"R0047":DEV47,"R0048":DEV48,"R0049":DEV33,"R0050":DEV33,"R0051":DEV33}
if __name__=="__main__":
    o={};ps=[]
    for nm,per in P.items():
        r,b=get(nm,per);x=judge(r,b);TR.append(x["strategy"]["sharpe"]);x["deflated"]=dsr(r,list(TR));o[nm]={"DEV":x,"DEV_cost2x":met(get(nm,per,2.0)[0])};ps.append(x["p_calmar"][1])
    for nm,h in zip(P,holm(ps)):o[nm]["DEV"]["holm_calmar"]=h
    for nm in P:
        if o[nm]["DEV"]["verdict"]!="FAIL":r,b=get(nm,HOLD);o[nm]["HOLD"]=judge(r,b);o[nm]["HOLD_cost2x"]=met(get(nm,HOLD,2.0)[0])
    D=D_();c=D["BTC"].close;f=D["fBTC"];z=hyb(c,f,w29(c))
    from b5 import r3
    a=z;x=r3(1.0);i=a.index.intersection(x.index);r34=0.8*a.loc[i]+0.2*x.loc[i]-0.0005*0.02
    o["ref"]={"R0029_DEV47":met(z.loc[DEV47[0]:DEV47[1]]),"R0034_DEV48":met(r34.loc[DEV48[0]:DEV48[1]]),"R0034_HOLD":met(r34.loc[HOLD[0]:HOLD[1]])}
    w=w29(c);o["diag"]={"R0051_turn_ratio":float(w51(c).diff().abs().sum()/w.diff().abs().sum())}
    json.dump(o,open("results_b11.json","w"),indent=1,default=float)
    for n,v in o.items():
        if n=="diag":print(n,v);continue
        for p,x in v.items():
            if "strategy" in x:s,b=x["strategy"],x["bh"];print(n,p,x["verdict"],s["start"],s["end"],"CAGR %.3f/%.3f MDD %.3f/%.3f Cal %.3f/%.3f Sh %.2f/%.2f pCal %.3f"%(s["cagr"],b["cagr"],s["mdd"],b["mdd"],s["calmar"],b["calmar"],s["sharpe"],b["sharpe"],x["p_calmar"][1]),"holm",round(x.get("holm_calmar",-1),3),"dsr",round(x.get("deflated",{}).get("dsr",-1),2))
            else:print(n,p,"CAGR %.3f MDD %.3f Cal %.3f Sh %.2f"%(x["cagr"],x["mdd"],x["calmar"],x["sharpe"]))
