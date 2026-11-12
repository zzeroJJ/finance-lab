import sys,json,numpy as np,pandas as pd
from b1 import load_all,simulate,judge_c002,sma,w_r0005,met,holm,dsr,A
DEV=("2019-01-01","2022-12-31");DEV8=("2020-03-01","2022-12-31");HOLD=("2023-01-01","2100")
TR=[0.842,1.142,0.828,1.087,0.630,0.392,0.367,0.665]
def stable(D,win=30,lag=1):
    s=pd.read_csv("data/stable_total_llama.csv",parse_dates=["date"],index_col="date").usd;s.index=s.index.normalize()
    s=s.reindex(D["idx"]).ffill();return (s/s.shift(win)-1).shift(lag-1)  # value known at close t (lag=1 -> use today's print at close)
def w_r0009(D,dd=0.20,re=50):
    c=D["BTC"].close;r=c.pct_change().fillna(0);m=sma(c,re);w=pd.Series(np.nan,c.index);on=True;eq=pk=1.0
    for i,t in enumerate(c.index):
        if pd.isna(m.iloc[i]):continue
        if on:
            eq*=1+r.iloc[i];pk=max(pk,eq)
            if eq/pk-1<=-dd:on=False
        elif c.iloc[i]>m.iloc[i]:on=True;eq=pk=1.0
        w.iloc[i]=float(on)
    return pd.DataFrame(dict(BTC=w))
def w_r0010(D,n=150,q=0.90):return w_r0005(D,n=n,q=q)
def w_r0011(D,wd=0):
    i=D["idx"];return pd.DataFrame(dict(BTC=pd.Series((i.weekday==(wd-1)%7).astype(float),i)))  # decided at close of prior day -> held during day wd
def w_r0012(D,win=30,lag=1):
    g=stable(D,win,lag);w=(g>0).astype(float);w[g.isna()]=np.nan;return pd.DataFrame(dict(BTC=w))
_P=None
def r_r0008(D,wl=0.5,N=10,fee_mult=1.0):
    global _P
    from xs import panels,backtest,mom_score
    if _P is None:_P=panels()
    L=backtest(_P,mom_score,N=N,legs="long",fund_mult=fee_mult).ret
    carry=D["fBTC"].fillna(0)  # short perp receives +funding
    carry=carry.clip(lower=0)+carry.clip(upper=0)*fee_mult
    r=(wl*L+(1-wl)*carry.reindex(L.index).fillna(0))
    r-=0.0005*fee_mult*0.02  # approx daily rebalance drift cost
    return r
WF={"R0009":w_r0009,"R0010":w_r0010,"R0011":w_r0011,"R0012":w_r0012}
NAMES=["R0008","R0009","R0010","R0011","R0012"]
def run(name,D,per,fee_mult=1.0,**kw):
    if name=="R0008":r=r_r0008(D,fee_mult=fee_mult,**kw);Wh=None
    else:
        W=WF[name](D,**kw)
        r,Wh,_=simulate(D,W.fillna(0),fund_mult=fee_mult)
        assert not W.loc[per[0]:per[1]].isna().any().any(),f"warmup not done {name} {kw}"
    s,e=per;return r.loc[s:e],(Wh.loc[s:e] if Wh is not None else None)
if __name__=="__main__":
    D=load_all();bt=D["BTC"].close.pct_change().fillna(0);o={}
    for nm in NAMES:
        per=DEV8 if nm=="R0008" else DEV;r,Wh=run(nm,D,per);b=bt.loc[r.index[0]:r.index[-1]]
        assert r.index[0]==b.index[0] and r.index[-1]==b.index[-1]
        o[nm]={"DEV":judge_c002(r,b)};TR.append(o[nm]["DEV"]["strategy"]["sharpe"]);o[nm]["DEV"]["deflated"]=dsr(r,list(TR))
        if Wh is not None:o[nm]["DEV"]["in_mkt"]=float((Wh.abs().sum(1)>0).mean())
        o[nm]["DEV_cost2x"]=met(run(nm,D,per,fee_mult=2.0)[0])
    h=holm([o[n]["DEV"]["p_calmar"][1] for n in NAMES])
    for i,n in enumerate(NAMES):o[n]["DEV"]["holm_calmar"]=h[i]
    if "--hold" in sys.argv:
        for nm in NAMES:
            if o[nm]["DEV"]["verdict"]!="FAIL":
                r,_=run(nm,D,HOLD);o[nm]["HOLD"]=judge_c002(r,bt.loc[r.index[0]:r.index[-1]]);o[nm]["HOLD_cost2x"]=met(run(nm,D,HOLD,fee_mult=2.0)[0])
    json.dump(o,open("results_b2.json","w"),indent=1,default=float)
    for n,v in o.items():
        for p in["DEV","HOLD"]:
            if p in v:x=v[p];s,b=x["strategy"],x["bh"];print(n,p,x["verdict"],s["start"],"CAGR %.3f/%.3f MDD %.3f/%.3f Cal %.3f/%.3f Sh %.2f/%.2f pCal %.3f"%(s["cagr"],b["cagr"],s["mdd"],b["mdd"],s["calmar"],b["calmar"],s["sharpe"],b["sharpe"],x["p_calmar"][1]),"holm",round(x.get("holm_calmar",0),3),"dsr",round(x.get("deflated",{}).get("dsr",0),2),"c2x cagr %.3f"%v[p+"_cost2x"]["cagr"])
