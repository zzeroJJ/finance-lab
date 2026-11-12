import sys,json,numpy as np,pandas as pd
from b1 import met,holm,dsr,A,sma
from b4 import judge,sim
from b5 import r3
from b6 import D_,hyb,w29,vol
from b7 import basket,FILES,TR as TR7
HOLD=("2023-01-01","2026-11-03");DEV33=("2018-02-15","2022-12-31");DEV34=("2020-04-13","2022-12-31");DEV35=("2017-03-01","2022-12-31")
TR=TR7+[1.73,-0.90,1.22]
def w33(c,n=20,th=-0.20):
    base=w29(c);r90=c/c.shift(90)-1;on=(r90<th)&(c>sma(c,n));sl=((0.5/vol(c,30)).clip(upper=1.0)*0.5).where(on,0.0)
    w=(base+sl).clip(upper=1.5);w[base.isna()]=np.nan;return w
def run(nm,fm=1.0,**kw):
    D=D_();c=D["BTC"].close;f=D["fBTC"]
    if nm=="R0033":return hyb(c,f,w33(c,**kw),fm=fm)
    if nm=="R0034":
        s=kw.get("s3",0.2);a=hyb(c,f,w29(c),fm=fm);x=r3(fm);i=a.index.intersection(x.index);return (1-s)*a.loc[i]+s*x.loc[i]-0.0005*fm*0.02
def cbbtc():return pd.read_csv(FILES["BTC"],parse_dates=["date"],index_col="date").close.asfreq("D").ffill()
def r35(fm=1.0,bw=0.6):
    c=cbbtc();a=sim(c,w29(c),fee=0.001*fm);bk,_=basket(fee_mult=fm);i=bk.dropna().index;return bw*a.reindex(i)+(1-bw)*bk.loc[i]-0.001*fm*0.02,c
def get(nm,per,fm=1.0,**kw):
    if nm=="R0035":r,c=r35(fm,**kw)
    else:r=run(nm,fm,**kw);c=D_()["BTC"].close
    r=r.loc[per[0]:per[1]];b=c.pct_change().fillna(0).reindex(r.index);assert b.notna().all() and r.notna().all();return r,b
P={"R0033":DEV33,"R0034":DEV34,"R0035":DEV35}
if __name__=="__main__":
    o={};ps=[]
    for nm,per in P.items():
        r,b=get(nm,per);x=judge(r,b);TR.append(x["strategy"]["sharpe"]);x["deflated"]=dsr(r,list(TR));o[nm]={"DEV":x,"DEV_cost2x":met(get(nm,per,2.0)[0])};ps.append(x["p_calmar"][1])
    for nm,h in zip(P,holm(ps)):o[nm]["DEV"]["holm_calmar"]=h
    for nm in P:
        if o[nm]["DEV"]["verdict"]!="FAIL":r,b=get(nm,HOLD);o[nm]["HOLD"]=judge(r,b);o[nm]["HOLD_cost2x"]=met(get(nm,HOLD,2.0)[0])
    # reference: R0029 same windows
    from b7 import run as run7
    ref=run7("R0029");o["ref_R0029"]={k:met(ref.loc[a:b]) for k,(a,b) in {"DEV33":DEV33,"HOLD":HOLD}.items()}
    json.dump(o,open("results_b8.json","w"),indent=1,default=float)
    for n,v in o.items():
        for p,x in v.items():
            if "strategy" in x:s,b=x["strategy"],x["bh"];print(n,p,x["verdict"],s["start"],s["end"],"CAGR %.3f/%.3f MDD %.3f/%.3f Cal %.3f/%.3f Sh %.2f/%.2f pCal %.3f"%(s["cagr"],b["cagr"],s["mdd"],b["mdd"],s["calmar"],b["calmar"],s["sharpe"],b["sharpe"],x["p_calmar"][1]),"holm",round(x.get("holm_calmar",-1),3),"dsr",round(x.get("deflated",{}).get("dsr",-1),2))
            else:print(n,p,"CAGR %.3f MDD %.3f Cal %.3f"%(x["cagr"],x["mdd"],x["calmar"]))
