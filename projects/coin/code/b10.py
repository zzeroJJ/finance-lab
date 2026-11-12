import json,glob,numpy as np,pandas as pd
from b1 import met,holm,dsr,A,sma
from b4 import judge,sim
from b5 import r3
from b6 import D_,hyb,w29,vol
from b8 import TR as TR8
from b9 import mix
HOLD=("2023-01-01","2026-11-03");DEV33=("2018-02-15","2022-12-31");DEV34=("2020-04-13","2022-12-31");DEV45=("2020-10-01","2022-12-31")
TR=list(TR8)+[1.54,1.51,1.18,1.56,0.95,1.13]
ALTS=["SOL","AVAX","NEAR","DOT","ATOM","UNI","FIL","AAVE","APT","MATIC"]
def w42(c,k=1.0):
    base=w29(c);lr=np.log(c/c.shift(90));s90=vol(c,90)*np.sqrt(90/365);on=(lr<-k*s90)&(c>sma(c,20))
    sl=((0.5/vol(c,30)).clip(upper=1.0)*0.5).where(on,0.0);w=(base+sl).clip(upper=1.5);w[base.isna()]=np.nan;return w
def w44(c,f,th=0.30):
    w=w29(c);fa=f.rolling(7,min_periods=1).mean()*A;return w.where(~(fa>th)|(w<=1),1.0)
def oi():
    rows=[l.strip().split(",") for p in sorted(glob.glob("data/oi/*.csv")) for l in open(p) if l.strip()]
    s=pd.Series([float(r[2]) for r in rows],pd.to_datetime([r[0] for r in rows]).floor("D"));return s.groupby(level=0).last().asfreq("D").ffill()
def w45(c,th=0.20):
    w=w29(c);o=oi().reindex(c.index);g=o/o.shift(14)-1;return w.where(~(g>th),w.clip(upper=1.0))
def run(nm,fm=1.0,**kw):
    D=D_();c=D["BTC"].close;f=D["fBTC"]
    if nm=="R0042":return hyb(c,f,w42(c,kw.get("k",1.0)),fm=fm)
    if nm=="R0044":return hyb(c,f,w44(c,f,kw.get("th",0.30)),fm=fm)
    if nm=="R0045":return hyb(c,f,w45(c,kw.get("th",0.20)),fm=fm)
    if nm=="R0046":
        a=hyb(c,f,w29(c),fm=fm);x=r3(fm);i=a.index.intersection(x.index);w=w29(c).shift().reindex(i)
        s=pd.Series(np.where(w<0.5,0.3,np.where(w<1,0.2,0.1)),i);ds=s.diff().abs().fillna(0)
        return (1-s)*a.loc[i]+s*x.loc[i]-0.0005*fm*0.02-ds*0.001*fm
def get(nm,per,fm=1.0,**kw):
    r=run(nm,fm,**kw).loc[per[0]:per[1]];b=D_()["BTC"].close.pct_change().fillna(0).reindex(r.index);assert b.notna().all() and r.notna().all() and len(r)>300,nm;return r,b
def alt(k,fm=1.0):
    c=pd.read_csv(f"data/{k.lower()}usdt_binance_1d.csv",parse_dates=["date"],index_col="date").close.astype(float).asfreq("D").ffill()
    c=c.loc[:"2026-11-03"];s=c.index[0]+pd.Timedelta(days=200);w=w29(c);assert not w.loc[s:].isna().any(),k
    r=sim(c,w,fee=0.001*fm).loc[s:];b=c.pct_change().fillna(0).loc[r.index];return r,b
P={"R0042":DEV33,"R0044":DEV33,"R0045":DEV45,"R0046":DEV34}
def sok(x):s,b=x["strategy"],x["bh"];return bool(s["calmar"]>b["calmar"] and abs(s["mdd"])<=0.7*abs(b["mdd"]) and (s["cagr"]>=0.6*b["cagr"] if b["cagr"]>0 else s["cagr"]>=b["cagr"]))
if __name__=="__main__":
    o={};ps=[]
    for nm,per in P.items():
        r,b=get(nm,per);x=judge(r,b);TR.append(x["strategy"]["sharpe"]);x["deflated"]=dsr(r,list(TR));o[nm]={"DEV":x,"DEV_cost2x":met(get(nm,per,2.0)[0])};ps.append(x["p_calmar"][1])
    for nm,h in zip(P,holm(ps)):o[nm]["DEV"]["holm_calmar"]=h
    for nm in P:
        if o[nm]["DEV"]["verdict"]!="FAIL":r,b=get(nm,HOLD);o[nm]["HOLD"]=judge(r,b);o[nm]["HOLD_cost2x"]=met(get(nm,HOLD,2.0)[0])
    o["R0043"]={}
    for k in ALTS:
        r,b=alt(k);x=judge(r,b);x["struct_ok"]=sok(x);x["cost2x"]=met(alt(k,2.0)[0]);o["R0043"][k]=x
    o["R0043_npass"]=sum(o["R0043"][k]["struct_ok"] for k in ALTS)
    D=D_();c=D["BTC"].close;f=D["fBTC"];o["ref"]={"R0029_DEV45":met(hyb(c,f,w29(c)).loc[DEV45[0]:DEV45[1]]),"R0029_DEV33":met(hyb(c,f,w29(c)).loc[DEV33[0]:DEV33[1]])}
    w=w29(c);o["diag"]={"R0042_on_days":int((w42(c)-w).gt(0.01).sum()),"R0044_off_days":int((w44(c,f)<w-0.01).sum()),"R0045_cap_days":int((w45(c)<w-0.01).sum())}
    json.dump(o,open("results_b10.json","w"),indent=1,default=float)
    for n,v in o.items():
        if n in("ref","diag","R0043_npass"):print(n,v);continue
        for p,x in v.items():
            if "strategy" in x:s,b=x["strategy"],x["bh"];print(n,p,x["verdict"],x.get("struct_ok",""),s["start"],s["end"],"CAGR %.3f/%.3f MDD %.3f/%.3f Cal %.3f/%.3f Sh %.2f/%.2f pCal %.3f"%(s["cagr"],b["cagr"],s["mdd"],b["mdd"],s["calmar"],b["calmar"],s["sharpe"],b["sharpe"],x["p_calmar"][1]),"holm",round(x.get("holm_calmar",-1),3),"dsr",round(x.get("deflated",{}).get("dsr",-1),2),"c2x %.3f"%x["cost2x"]["calmar"] if "cost2x" in x else "")
            else:print(n,p,"CAGR %.3f MDD %.3f Cal %.3f"%(x["cagr"],x["mdd"],x["calmar"]))
