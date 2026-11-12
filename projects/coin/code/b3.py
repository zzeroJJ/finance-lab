import sys,json,numpy as np,pandas as pd
from b1 import load_all,simulate,judge_c002,sma,w_r0005,met,holm,dsr,A
DEV=("2019-01-01","2022-12-31");HOLD=("2023-01-01","2100");OOS=("2013-01-01","2017-08-16");OOS_CB=("2016-03-01","2017-08-16")
TR=[0.842,1.142,0.828,1.087,0.630,0.392,0.367,0.665,1.34,0.70,1.04,0.59,0.90]
def volon(c,q):
    vol=np.log(c).diff().rolling(30).std()*np.sqrt(A);thr=vol.rolling(365,min_periods=180).quantile(q);return ~(vol>thr),thr
def w_r0013(D,band=0.02,wd=6,q=0.90,n=150):
    c=D["BTC"].close;m=sma(c,n);vo,thr=volon(c,q);w=pd.Series(np.nan,c.index);on=False
    for i,t in enumerate(c.index):
        if pd.isna(m.iloc[i]) or pd.isna(thr.iloc[i]):continue
        if t.weekday()==wd:
            if on and (c.iloc[i]<m.iloc[i]*(1-band) or not vo.iloc[i]):on=False
            elif (not on) and c.iloc[i]>m.iloc[i]*(1+band) and vo.iloc[i]:on=True
        w.iloc[i]=float(on)
    return w
def r_r0013(D,fee_mult=1.0,**kw):
    W=pd.DataFrame(dict(BTC=w_r0013(D,**kw)));r,Wh,t=simulate(D,W.fillna(0),fund_mult=fee_mult);return r,Wh,W
def r_r0014(D,fee_mult=1.0,cw=1.0):
    W=w_r0005(D,n=150,q=0.90);r,Wh,t=simulate(D,W.fillna(0),fund_mult=fee_mult)
    off=(1-Wh.BTC)*cw;f=D["fBTC"].fillna(0);carry=off*(f.clip(lower=0)+f.clip(upper=0)*fee_mult)
    ct=off.diff().abs().fillna(0)*0.0005*fee_mult
    return r+carry-ct,Wh,W
def r_r0015(px,fee=0.001,n=150,q=0.90):
    c=px.close;w=((c>sma(c,n))&volon(c,q)[0]).astype(float);w[sma(c,n).isna()|volon(c,q)[1].isna()]=np.nan
    wh=w.shift();r=wh.fillna(0)*c.pct_change().fillna(0)-w.diff().abs().shift().fillna(0)*fee;return r,wh,w
def bstamp():return pd.read_csv("data/btcusd_bitstamp_1d.csv",parse_dates=["date"],index_col="date")
def cbase():return pd.read_csv("data/btcusd_coinbase_1d.csv",parse_dates=["date"],index_col="date")
def ev(r,W,c,per):
    s,e=per;assert not W.loc[s:e].isna().any().any() if isinstance(W,pd.DataFrame) else not W.loc[s:e].isna().any(),"warmup"
    r=r.loc[s:e];b=c.pct_change().fillna(0).loc[r.index[0]:r.index[-1]];assert (r.index==b.index).all();return r,b
if __name__=="__main__":
    D=load_all();c=D["BTC"].close;o={}
    def tst(nm,r,b,lbl="DEV"):
        x=judge_c002(r,b);o.setdefault(nm,{})[lbl]=x;return x
    for nm,f in[("R0013",r_r0013),("R0014",r_r0014)]:
        r,Wh,W=f(D);rr,b=ev(r,W,c,DEV);x=tst(nm,rr,b);TR.append(x["strategy"]["sharpe"]);x["deflated"]=dsr(rr,list(TR))
        x["ann_turn"]=float(Wh.diff().abs().sum(1).loc[DEV[0]:DEV[1]].sum()/(len(rr)/A));o[nm]["DEV_cost2x"]=met(f(D,fee_mult=2.0)[0].loc[DEV[0]:DEV[1]])
    px=bstamp();r,wh,w=r_r0015(px);rr,b=ev(r,w,px.close,OOS);x=tst("R0015",rr,b,"OOS");TR.append(x["strategy"]["sharpe"]);x["deflated"]=dsr(rr,list(TR))
    x["ann_turn"]=float(w.diff().abs().loc[OOS[0]:OOS[1]].sum()/(len(rr)/A))
    v=x["checks"];x["oos_verdict"]="OOS 확인" if x["verdict"].startswith("PASS") else ("OOS 부분 확인" if x["verdict"]!="FAIL" else "OOS 반증")
    pc=cbase();r2,_,w2=r_r0015(pc);rr2,b2=ev(r2,w2,pc.close,OOS_CB);o["R0015"]["OOS_coinbase_ref"]=judge_c002(rr2,b2)
    o["R0015"]["OOS_fee2x"]=met(r_r0015(px,fee=0.002)[0].loc[OOS[0]:OOS[1]])
    ps=[o["R0013"]["DEV"]["p_calmar"][1],o["R0014"]["DEV"]["p_calmar"][1],o["R0015"]["OOS"]["p_calmar"][1]];h=holm(ps)
    for n,k,hv in zip(["R0013","R0014","R0015"],["DEV","DEV","OOS"],h):o[n][k]["holm_calmar"]=hv
    # R0010 reference turnover
    W10=w_r0005(D,n=150,q=0.90);o["R0010_ref_ann_turn_DEV"]=float(W10.BTC.diff().abs().loc[DEV[0]:DEV[1]].sum()/4)
    if "--hold" in sys.argv:
        for nm,f in[("R0013",r_r0013),("R0014",r_r0014)]:
            if o[nm]["DEV"]["verdict"]!="FAIL":
                r,Wh,W=f(D);rr,b=ev(r,W,c,HOLD);tst(nm,rr,b,"HOLD");o[nm]["HOLD_cost2x"]=met(f(D,fee_mult=2.0)[0].loc[HOLD[0]:])
    json.dump(o,open("results_b3.json","w"),indent=1,default=float)
    for n,v in o.items():
        if not isinstance(v,dict):print(n,v);continue
        for p,x in v.items():
            if "strategy" in x:s,b=x["strategy"],x["bh"];print(n,p,x["verdict"],x.get("oos_verdict",""),s["start"],s["end"],"CAGR %.3f/%.3f MDD %.3f/%.3f Cal %.3f/%.3f Sh %.2f/%.2f pCal %.3f"%(s["cagr"],b["cagr"],s["mdd"],b["mdd"],s["calmar"],b["calmar"],s["sharpe"],b["sharpe"],x["p_calmar"][1]),"holm",round(x.get("holm_calmar",-1),3),"dsr",round(x.get("deflated",{}).get("dsr",-1),2),"turn",round(x.get("ann_turn",-1),1))
            elif "cagr" in x:print(n,p,"CAGR %.3f MDD %.3f Cal %.3f"%(x["cagr"],x["mdd"],x["calmar"]))
