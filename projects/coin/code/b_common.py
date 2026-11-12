import json,numpy as np,pandas as pd
from b1 import met,holm,dsr,A,sma
from b4 import judge,sim,ens,band
from b5 import r3
from b6 import D_,hyb,w29,vol,raw18
from tr_hist import TR0
HOLD=("2023-01-01","2026-11-03");DEV33=("2018-02-15","2022-12-31");DEV34=("2020-04-13","2022-12-31")
DEV21=("2021-03-24","2022-12-31");DEV45=("2020-10-01","2022-12-31");DEV48=("2020-07-01","2022-12-31")
def tb():
    t=pd.read_csv("data/dtb3_fred.csv",parse_dates=["observation_date"],index_col="observation_date").DTB3
    return pd.to_numeric(t,errors="coerce").asfreq("D").ffill()/100/365
def cash(hyb_r,w,c):
    y=tb().reindex(c.index).ffill();return hyb_r+(1-w.fillna(0).clip(upper=1)).shift().fillna(0)*y
def spot(k):
    return pd.read_csv(f"data/{k.lower()}usdt_binance_1d.csv",parse_dates=["date"],index_col="date").close.astype(float).asfreq("D").ffill().loc[:"2026-11-03"]
def dvol():
    return pd.read_csv("data/dvol_btc.csv",parse_dates=["date"],index_col="date").close.asfreq("D").ffill()
def stable():
    return pd.read_csv("data/stable_total_llama.csv",parse_dates=["date"],index_col="date").usd.asfreq("D").ffill()
def mix34(a,x,s=0.2,fm=1.0):
    i=a.index.intersection(x.index);return (1-s)*a.loc[i]+s*x.loc[i]-0.0005*fm*0.02
def get_btc(r,per):
    b=D_()["BTC"].close.pct_change().fillna(0).reindex(r.index);r=r.loc[per[0]:per[1]];b=b.loc[r.index]
    assert b.notna().all() and r.notna().all() and len(r)>200;return r,b
def run_batch(P,run,tr,out_path):
    o={};ps=[];TR=list(tr)
    for nm,per in P.items():
        r,b=get_btc(run(nm),per);x=judge(r,b);TR.append(float(x["strategy"]["sharpe"]));x["deflated"]=dsr(r,list(TR));o[nm]={"DEV":x,"DEV_cost2x":met(get_btc(run(nm,2.0),per)[0])}
        ps.append(x["p_calmar"][1])
    for nm,h in zip(P,holm(ps)):o[nm]["DEV"]["holm_calmar"]=h
    for nm in P:
        if o[nm]["DEV"]["verdict"]!="FAIL":
            r,b=get_btc(run(nm),HOLD);o[nm]["HOLD"]=judge(r,b);o[nm]["HOLD_cost2x"]=met(get_btc(run(nm,2.0),HOLD)[0])
    json.dump(o,open(out_path,"w"),indent=1,default=float)
    for n,v in o.items():
        for p,x in v.items():
            if "strategy" in x:
                s,b=x["strategy"],x["bh"]
                print(n,p,x["verdict"],"CAGR %.3f/%.3f MDD %.3f/%.3f Cal %.3f/%.3f Sh %.2f/%.2f p %.3f holm %.3f dsr %.2f"%(s["cagr"],b["cagr"],s["mdd"],b["mdd"],s["calmar"],b["calmar"],s["sharpe"],b["sharpe"],x["p_calmar"][1],x.get("holm_calmar",-1),x.get("deflated",{}).get("dsr",-1)))
            else:print(n,p,"Cal %.3f"%x["calmar"])
    return o,TR
