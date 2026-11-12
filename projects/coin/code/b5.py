import sys,json,numpy as np,pandas as pd
from b1 import load_all,simulate,met,holm,dsr,A
from b4 import judge,w18,sim,bstamp,TR as TR4
DEV=("2018-02-15","2022-12-31");DEV23=("2020-04-13","2022-12-31");HOLD=("2023-01-01","2100")
TR=TR4+[1.58,1.35,1.80,1.66,1.30]
CONF={"ETH":("data/ethusd_coinbase_1d.csv",("2016-11-15","2026-11-04")),"LTC":("data/ltcusd_coinbase_1d.csv",("2017-02-15","2026-11-04")),"BTC2012":("data/btcusd_bitstamp_1d.csv",("2012-03-01","2012-12-31"))}
def conf(k,fee_mult=1.0,**kw):
    f,per=CONF[k];c=pd.read_csv(f,parse_dates=["date"],index_col="date").close;w=w18(c,**kw);assert not w.loc[per[0]:per[1]].isna().any()
    r=sim(c,w,fee=0.001*fee_mult).loc[per[0]:per[1]];b=c.pct_change().fillna(0).loc[r.index];return r,b
_D=None;_R3={}
def D_():
    global _D
    if _D is None:_D=load_all()
    return _D
def r3(fm):
    if fm not in _R3:
        from xs import panels,backtest,mom_score;_R3[fm]=backtest(panels(),mom_score,fund_mult=fm).ret
    return _R3[fm]
def W22(D,cap=1.5):return pd.DataFrame(dict(BTC=w18(D["BTC"].close,cap=cap)))
def run(nm,fm=1.0,**kw):
    D=D_()
    if nm=="R0022":r=simulate(D,W22(D,**kw).fillna(0),fund_mult=fm)[0]
    elif nm=="R0023":
        s=kw.get("s3",0.2);a=simulate(D,W22(D).fillna(0),fund_mult=fm)[0];x=r3(fm);i=a.index.intersection(x.index);r=(1-s)*a.loc[i]+s*x.loc[i]-0.0005*fm*0.02
    elif nm=="R0024":
        cap=kw.get("cap",1.5);W=pd.DataFrame(dict(BTC=0.5*w18(D["BTC"].close,cap=cap),ETH=0.5*w18(D["ETH"].close,cap=cap)));r=simulate(D,W.fillna(0),fund_mult=fm)[0]
    elif nm=="R0025":
        r,Wh,_=simulate(D,W22(D).fillna(0),fund_mult=fm);off=(1-Wh.BTC).clip(lower=0);f=D["fBTC"].fillna(0)
        r=r+off*(f.clip(lower=0)+f.clip(upper=0)*fm)-off.diff().abs().fillna(0)*0.0005*fm
    return r
def get(nm,per,fm=1.0,**kw):
    r=run(nm,fm,**kw).loc[per[0]:per[1]];b=D_()["BTC"].close.pct_change().fillna(0).reindex(r.index);assert b.notna().all();return r,b
N=["R0021","R0022","R0023","R0024","R0025"]
if __name__=="__main__":
    o={"R0021":{}}
    for k in CONF:
        r,b=conf(k);x=judge(r,b);x["cost2x"]=met(conf(k,fee_mult=2.0)[0]);o["R0021"][k]=x
        if k=="ETH":TR.append(x["strategy"]["sharpe"]);x["deflated"]=dsr(r,list(TR))
    ok=[o["R0021"][k]["verdict"]!="FAIL" for k in CONF];prim=o["R0021"]["ETH"]["verdict"]
    o["R0021"]["confirmation"]="확인" if prim=="PASS-candidate" and sum(ok)>=2 else ("부분 확인" if sum(ok)>=2 else "반증")
    ps=[o["R0021"]["ETH"]["p_calmar"][1]]
    for nm in N[1:]:
        per=DEV23 if nm=="R0023" else DEV;r,b=get(nm,per);x=judge(r,b);TR.append(x["strategy"]["sharpe"]);x["deflated"]=dsr(r,list(TR));o[nm]={"DEV":x,"DEV_cost2x":met(get(nm,per,2.0)[0])};ps.append(x["p_calmar"][1])
        if nm=="R0024":
            D=D_();bb=(0.5*D["BTC"].close.pct_change()+0.5*D["ETH"].close.pct_change()).fillna(0).reindex(r.index);x["bh_btceth_5050"]=met(bb)
    h=holm(ps);o["R0021"]["ETH"]["holm_calmar"]=h[0]
    for i,nm in enumerate(N[1:]):o[nm]["DEV"]["holm_calmar"]=h[i+1]
    for nm in N[1:]:
        if o[nm]["DEV"]["verdict"]!="FAIL":r,b=get(nm,HOLD);o[nm]["HOLD"]=judge(r,b);o[nm]["HOLD_cost2x"]=met(get(nm,HOLD,2.0)[0])
    json.dump(o,open("results_b5.json","w"),indent=1,default=float)
    for n,v in o.items():
        for p,x in v.items():
            if isinstance(x,str):print(n,p,x);continue
            if "strategy" in x:s,b=x["strategy"],x["bh"];print(n,p,x["verdict"],s["start"],s["end"],"CAGR %.3f/%.3f MDD %.3f/%.3f Cal %.3f/%.3f Sh %.2f/%.2f pCal %.3f"%(s["cagr"],b["cagr"],s["mdd"],b["mdd"],s["calmar"],b["calmar"],s["sharpe"],b["sharpe"],x["p_calmar"][1]),"holm",round(x.get("holm_calmar",-1),3),"dsr",round(x.get("deflated",{}).get("dsr",-1),2),"c2x cal %.3f"%x["cost2x"]["calmar"] if "cost2x" in x else "")
            else:print(n,p,"CAGR %.3f MDD %.3f Cal %.3f"%(x["cagr"],x["mdd"],x["calmar"]))
            if "bh_btceth_5050" in x:print("  BTC/ETH 5050 B&H",{k:round(x["bh_btceth_5050"][k],3) for k in["cagr","mdd","calmar"]})
