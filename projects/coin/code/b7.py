import sys,json,numpy as np,pandas as pd
from b1 import met,holm,dsr,A
from b4 import judge,sim,ens
from b6 import D_,hyb,w29,TR as TR6
HOLD=("2023-01-01","2026-11-04");DEV30=("2017-03-01","2022-12-31");DEV31=("2021-04-01","2022-12-31");DEV32=("2018-02-15","2022-12-31")
TR=TR6+[1.15,0.80,1.50,1.19]
FILES={"BTC":"data/btcusd_coinbase_1d.csv","ETH":"data/ethusd_coinbase_1d.csv","LTC":"data/ltcusd_coinbase_1d.csv","XRP":"data/xrpusd_bitstamp_1d.csv","BCH":"data/bchusd_coinbase_1d.csv","XLM":"data/xlmusd_coinbase_1d.csv","ETC":"data/etcusd_coinbase_1d.csv","LINK":"data/linkusd_coinbase_1d.csv","ADA":"data/adausd_coinbase_1d.csv","DOGE":"data/dogeusd_coinbase_1d.csv"}
def basket(assets=None,fee_mult=1.0):
    R,B={},{}
    for k in assets or FILES:
        c=pd.read_csv(FILES[k],parse_dates=["date"],index_col="date").close.asfreq("D").ffill();s=c.index[0]+pd.Timedelta(days=200)
        w=w29(c);assert not w.loc[s:].isna().any(),k;R[k]=sim(c,w,fee=0.001*fee_mult).loc[s:];B[k]=c.pct_change().loc[s:]
    R,B=pd.DataFrame(R),pd.DataFrame(B);act=B.notna();return R.where(act).mean(1),B.where(act).mean(1)
def dvol():
    d=pd.read_csv("data/dvol_btc.csv",parse_dates=["date"],index_col="date").close;return d
def w31(c,th=80,mult=0.5):
    w=w29(c);d=dvol().reindex(c.index).ffill();m=pd.Series(np.where(d>th,mult,1.0),c.index);m[d.isna()]=np.nan;return w*m
def run(nm,fm=1.0,**kw):
    D=D_();c=D["BTC"].close;f=D["fBTC"]
    if nm=="R0031":return hyb(c,f,w31(c,**kw),fm=fm)
    if nm=="R0032":return hyb(c,f,w29(c,cap=kw.get("cap",2.0)),fm=fm)
    if nm=="R0029":return hyb(c,f,w29(c),fm=fm)
def get(nm,per,fm=1.0,**kw):
    if nm=="R0030":r,b=basket(fee_mult=fm,**kw);r,b=r.loc[per[0]:per[1]],b.loc[per[0]:per[1]];return r,b
    r=run(nm,fm,**kw).loc[per[0]:per[1]];b=D_()["BTC"].close.pct_change().fillna(0).reindex(r.index);assert b.notna().all();return r,b
P={"R0030":DEV30,"R0031":DEV31,"R0032":DEV32}
if __name__=="__main__":
    o={};ps=[]
    for nm,per in P.items():
        r,b=get(nm,per);x=judge(r,b);TR.append(x["strategy"]["sharpe"]);x["deflated"]=dsr(r,list(TR));o[nm]={"DEV":x,"DEV_cost2x":met(get(nm,per,2.0)[0])};ps.append(x["p_calmar"][1])
        if nm=="R0030":o[nm]["DEV"]["btc_bh"]=met(pd.read_csv(FILES["BTC"],parse_dates=["date"],index_col="date").close.asfreq("D").ffill().pct_change().reindex(r.index).fillna(0))
        if nm=="R0031":o[nm]["DEV"]["base_R0029"]=met(get("R0029",per)[0])
        if nm=="R0032":o[nm]["DEV"]["worst_day"]=float(r.min())
    for i,(nm,h) in enumerate(zip(P,holm(ps))):o[nm]["DEV"]["holm_calmar"]=h
    for nm in P:
        if o[nm]["DEV"]["verdict"]!="FAIL":
            r,b=get(nm,HOLD);o[nm]["HOLD"]=judge(r,b);o[nm]["HOLD_cost2x"]=met(get(nm,HOLD,2.0)[0])
            if nm=="R0031":o[nm]["HOLD"]["base_R0029"]=met(get("R0029",HOLD)[0])
            if nm=="R0030":o[nm]["HOLD"]["btc_bh"]=met(pd.read_csv(FILES["BTC"],parse_dates=["date"],index_col="date").close.asfreq("D").ffill().pct_change().reindex(r.index).fillna(0))
    json.dump(o,open("results_b7.json","w"),indent=1,default=float)
    for n,v in o.items():
        for p,x in v.items():
            if "strategy" in x:
                s,b=x["strategy"],x["bh"];print(n,p,x["verdict"],s["start"],s["end"],"CAGR %.3f/%.3f MDD %.3f/%.3f Cal %.3f/%.3f Sh %.2f/%.2f pCal %.3f"%(s["cagr"],b["cagr"],s["mdd"],b["mdd"],s["calmar"],b["calmar"],s["sharpe"],b["sharpe"],x["p_calmar"][1]),"holm",round(x.get("holm_calmar",-1),3),"dsr",round(x.get("deflated",{}).get("dsr",-1),2))
                for k in["btc_bh","base_R0029"]:
                    if k in x:print("   ",k,"CAGR %.3f MDD %.3f Cal %.3f"%(x[k]["cagr"],x[k]["mdd"],x[k]["calmar"]))
                if "worst_day" in x:print("    worst day",round(x["worst_day"],3))
            else:print(n,p,"CAGR %.3f MDD %.3f Cal %.3f"%(x["cagr"],x["mdd"],x["calmar"]))
