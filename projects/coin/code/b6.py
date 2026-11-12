import sys,json,numpy as np,pandas as pd
from b1 import load_all,met,holm,dsr,A,sma
from b4 import judge,ens,band,sim,w18
from b5 import TR as TR5,r3
DEV=("2018-02-15","2022-12-31");DEV28=("2020-04-13","2022-12-31");HOLD=("2023-01-01","2100");END="2026-11-04"
TR=TR5+[1.41,0.93,1.31,0.95,1.03]
ASSETS={"XRP":"data/xrpusd_bitstamp_1d.csv","ADA":"data/adausd_coinbase_1d.csv","BCH":"data/bchusd_coinbase_1d.csv","XLM":"data/xlmusd_coinbase_1d.csv","ETC":"data/etcusd_coinbase_1d.csv","LINK":"data/linkusd_coinbase_1d.csv","DOGE":"data/dogeusd_coinbase_1d.csv"}
_D=None
def D_():
    global _D
    if _D is None:_D=load_all()
    return _D
def vol(c,L=30):return np.log(c).diff().rolling(L).std()*np.sqrt(A)
def raw18(c,tv=0.5,cap=1.5,L=30):return (tv/vol(c,L)).clip(upper=cap)*ens(c)
def hyb(c,f,w,fs=0.001,fm=1.0):
    w=w.fillna(0);wh=w.shift().fillna(0);r=c.pct_change().fillna(0);sp=w.clip(upper=1);ex=(w-1).clip(lower=0);exh=ex.shift().fillna(0)
    fr=f.where(f.notna(),0.10/A);fc=exh*fr
    return wh*r-(sp.diff().abs()*fs*fm+ex.diff().abs()*0.0005*fm).shift().fillna(0)-(fc.clip(lower=0)*fm+fc.clip(upper=0))
def w26(c,cap=1.5):return w18(c,cap=cap)
def stag(c,n=4):
    t=raw18(c);d=np.arange(len(t));tr=[t.where(d%n==k).ffill() for k in range(n)];w=sum(tr)/n;return w
def w29(c,cap=1.5):
    return band(sum((tv/vol(c,L)).clip(upper=cap) for L in(20,30,60) for tv in(.4,.5,.6))/9*ens(c))
def run(nm,fm=1.0,fs=0.001,**kw):
    D=D_();c=D["BTC"].close;f=D["fBTC"]
    if nm=="R0026":return hyb(c,f,w26(c,**kw),fs,fm)
    if nm=="R0029":return hyb(c,f,w29(c,**kw),fs,fm)
    if nm=="R0028":
        s=kw.get("s3",0.2);a=hyb(c,f,stag(c,kw.get("n",4)),fs,fm);x=r3(fm);i=a.index.intersection(x.index);return (1-s)*a.loc[i]+s*x.loc[i]-0.0005*fm*0.02
def get(nm,per,fm=1.0,**kw):
    r=run(nm,fm,**kw).loc[per[0]:per[1]];b=D_()["BTC"].close.pct_change().fillna(0).reindex(r.index);assert b.notna().all();return r,b
def asset(k,fee_mult=1.0):
    c=pd.read_csv(ASSETS[k],parse_dates=["date"],index_col="date").close;c=c.asfreq("D").ffill()
    s=c.index[0]+pd.Timedelta(days=200);w=w18(c);assert not w.loc[s:END].isna().any(),k
    r=sim(c,w,fee=0.001*fee_mult).loc[s:END];b=c.pct_change().fillna(0).loc[r.index];return r,b
N=["R0026","R0027","R0028","R0029"]
if __name__=="__main__":
    o={"R0027":{}};ps=[]
    # R0026
    for nm in["R0026"]:
        r,b=get(nm,DEV);x=judge(r,b);TR.append(x["strategy"]["sharpe"]);x["deflated"]=dsr(r,list(TR));o[nm]={"DEV":x,"DEV_cost2x":met(get(nm,DEV,2.0)[0])};ps.append(x["p_calmar"][1])
    R,B={},{}
    for k in ASSETS:
        r,b=asset(k);R[k],B[k]=r,b;x=judge(r,b);x["cost2x"]=met(asset(k,2.0)[0]);o["R0027"][k]=x
    Rd,Bd=pd.DataFrame(R),pd.DataFrame(B);pr=Rd.mean(1,skipna=True);pb=Bd.mean(1,skipna=True)
    x=judge(pr,pb);TR.append(x["strategy"]["sharpe"]);x["deflated"]=dsr(pr,list(TR));o["R0027"]["POOLED"]=x;ps.append(x["p_calmar"][1])
    nok=sum(o["R0027"][k]["verdict"]!="FAIL" for k in ASSETS)
    o["R0027"]["confirmation"]=("확인" if nok>=5 and x["verdict"]=="PASS-candidate" else ("부분 확인" if nok>=4 else "반증"))+f" ({nok}/7 구조 통과)"
    for nm in["R0028","R0029"]:
        per=DEV28 if nm=="R0028" else DEV;r,b=get(nm,per);x=judge(r,b);TR.append(x["strategy"]["sharpe"]);x["deflated"]=dsr(r,list(TR));o[nm]={"DEV":x,"DEV_cost2x":met(get(nm,per,2.0)[0])};ps.append(x["p_calmar"][1])
    h=holm(ps);o["R0026"]["DEV"]["holm_calmar"]=h[0];o["R0027"]["POOLED"]["holm_calmar"]=h[1];o["R0028"]["DEV"]["holm_calmar"]=h[2];o["R0029"]["DEV"]["holm_calmar"]=h[3]
    for nm in["R0026","R0028","R0029"]:
        if o[nm]["DEV"]["verdict"]!="FAIL":r,b=get(nm,HOLD);o[nm]["HOLD"]=judge(r,b);o[nm]["HOLD_cost2x"]=met(get(nm,HOLD,2.0)[0])
    json.dump(o,open("results_b6.json","w"),indent=1,default=float)
    for n,v in o.items():
        for p,x in v.items():
            if isinstance(x,str):print(n,p,x);continue
            if "strategy" in x:s,b=x["strategy"],x["bh"];print(n,p,x["verdict"],s["start"],s["end"],"CAGR %.3f/%.3f MDD %.3f/%.3f Cal %.3f/%.3f Sh %.2f/%.2f pCal %.3f"%(s["cagr"],b["cagr"],s["mdd"],b["mdd"],s["calmar"],b["calmar"],s["sharpe"],b["sharpe"],x["p_calmar"][1]),"holm",round(x.get("holm_calmar",-1),3),"dsr",round(x.get("deflated",{}).get("dsr",-1),2),("c2x cal %.3f"%x["cost2x"]["calmar"]) if "cost2x" in x else "")
            else:print(n,p,"CAGR %.3f MDD %.3f Cal %.3f"%(x["cagr"],x["mdd"],x["calmar"]))
