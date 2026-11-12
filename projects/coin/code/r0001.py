"""R0001 BTC multi-speed TS trend ensemble (prereg + A1). Usage: python r0001.py [--hold]"""
import sys,json,numpy as np,pandas as pd
A=365;DEV=("2017-08-17","2022-12-31");HOLD=("2023-01-01","2100-01-01")
def load(src="binance"):
    f={"binance":"data/btcusdt_binance_1d.csv","coinbase":"data/btcusd_coinbase_1d.csv"}[src]
    d=pd.read_csv(f,parse_dates=["date"],index_col="date").astype(float)
    if src=="coinbase":d=d.loc["2017-08-17":]
    fr=pd.read_csv("data/btcusdt_funding.csv",parse_dates=["dt"]);fr=fr.groupby(fr.dt.dt.floor("D")).rate.sum()
    d["fund"]=fr.reindex(d.index);return d
def run(d,lbs=(7,30,90,180),vt=0.5,cap=3.0,long_only=False,fee=0.0005,fund_mult=1.0,band=0.1):
    c=d.close;r=c.pct_change().fillna(0)
    S=sum(np.sign(c/c.shift(k)-1) for k in lbs)/len(lbs)
    if long_only:S=S.clip(lower=0)
    sig=np.log(c).diff().rolling(30).std()*np.sqrt(A)
    tgt=(S*vt/sig).clip(-cap,cap)
    ok=c.shift(max(lbs)).notna()&sig.notna();tgt[~ok]=np.nan
    w=np.zeros(len(c));prev=0.0;t=tgt.values
    for i in range(len(c)):
        if np.isnan(t[i]):w[i]=0;prev=0;continue
        if abs(t[i]-prev)>=band:prev=t[i]
        w[i]=prev
    w=pd.Series(w,c.index);wh=w.shift().fillna(0)  # held on day i (decided at close i-1)
    turn=w.diff().abs().fillna(w.abs())
    fund=np.where(d.fund.notna(),wh*d.fund.fillna(0),np.maximum(wh,0)*0.10/A)*fund_mult
    ret=wh*r-turn.shift().fillna(0)*fee*fund_mult-fund  # trade cost at execution (next bar)
    # liquidation: adverse intraday move from prior close vs 1/|w|-0.5%
    pc=c.shift();adv=np.where(wh>0,d.low/pc-1,np.where(wh<0,-(d.high/pc-1),0))
    th=1/wh.abs().replace(0,np.inf)-0.005;liq=(wh!=0)&(adv<=-th)
    ret[liq]=-1.0
    return pd.DataFrame(dict(ret=ret,w=w,wh=wh,S=S,liq=liq,turn=turn))
def bh(d,fee=0.001):
    r=d.close.pct_change().fillna(0);return r
def met(r,first_fee=0.0):
    r=r.copy();eq=(1-first_fee)*(1+r).cumprod();yrs=len(r)/A
    if (eq<=0).any():return dict(cagr=-1,vol=np.nan,sharpe=np.nan,sortino=np.nan,mdd=-1,calmar=np.nan,total=-1)
    dd=eq/eq.cummax()-1;cagr=eq.iloc[-1]**(1/yrs)-1;v=r.std()*np.sqrt(A)
    return dict(start=str(r.index[0].date()),end=str(r.index[-1].date()),total=eq.iloc[-1]-1,cagr=cagr,vol=v,sharpe=r.mean()*A/v,
      sortino=r.mean()*A/(np.sqrt((np.minimum(r,0)**2).mean())*np.sqrt(A)),mdd=dd.min(),calmar=cagr/abs(dd.min()))
def sh(x):return x.mean()/x.std()*np.sqrt(A)
def cal(x):
    eq=(1+x).cumprod();return (eq.iloc[-1]**(A/len(x))-1)/abs((eq/eq.cummax()-1).min())
def boot(a,b,stat,B=10000,bl=30,seed=1):
    rng=np.random.default_rng(seed);n=len(a);A_,B_=a.values,b.values;obs=stat(a)-stat(b);k=int(np.ceil(n/bl));out=np.empty(B)
    for j in range(B):
        st=rng.integers(0,n,k);idx=(st[:,None]+np.arange(bl)).ravel()[:n]%n
        out[j]=stat(pd.Series(A_[idx]))-stat(pd.Series(B_[idx]))
    return obs,float((out<=0).mean())
def holm(ps):
    o=np.argsort(ps);m=len(ps);adj=np.empty(m);run=0
    for i,k in enumerate(o):run=max(run,min(1,(m-i)*ps[k]));adj[k]=run
    return adj.tolist()
def evaluate(d,res,per):
    s,e=per;x=res.loc[s:e];first=x.index[(x.w!=0)|(x.wh!=0)][0] if per==DEV else x.index[0]
    sr=x.ret.loc[first:];br=bh(d).loc[first:e]
    lo=run(d,long_only=True,vt=0.5) # vol-target long-only benchmark (S=+1)
    d2=d.copy();lo=run_vt_long(d).loc[first:e]
    ms,mb,ml=met(sr),met(br,0.001),met(lo)
    p1=boot(sr,br,sh);p2=boot(sr,lo,sh);p3=boot(sr,br,cal)
    h=holm([p1[1],p2[1],p3[1]])
    sharpe_up=ms["sharpe"]>mb["sharpe"];risk=(ms["mdd"]>mb["mdd"]) or (ms["calmar"]>mb["calmar"])
    verdict="FAIL" if not(sharpe_up and risk) else ("PASS-candidate" if p1[1]<0.10 else "WATCH (undetermined)")
    return dict(strategy=ms,bh=mb,vt_long_only=ml,p_sharpe_vs_bh=p1,p_sharpe_vs_vtlong=p2,p_calmar_vs_bh=p3,holm=h,verdict=verdict,
      liq_days=int(x.liq.sum()),avg_abs_lev=float(x.wh.loc[first:].abs().mean()),max_abs_lev=float(x.wh.abs().max()),
      short_frac=float((x.wh.loc[first:]<0).mean()),long_frac=float((x.wh.loc[first:]>0).mean()),ann_turnover=float(x.turn.loc[first:].sum()/(len(sr)/A)))
def run_vt_long(d,vt=0.5,cap=3.0):
    d=d.copy();c=d.close;r=c.pct_change().fillna(0);sig=np.log(c).diff().rolling(30).std()*np.sqrt(A)
    w=(vt/sig).clip(0,cap).fillna(0);wh=w.shift().fillna(0);turn=w.diff().abs().fillna(0)
    fund=np.where(d.fund.notna(),wh*d.fund.fillna(0),wh*0.10/A)
    return wh*r-turn.shift().fillna(0)*0.0005-fund
if __name__=="__main__":
    d=load();res=run(d);out={"DEV":evaluate(d,res,DEV)}
    res2=run(d,fee=0.0005,fund_mult=2.0);out["DEV_cost2x"]=met(res2.loc[out["DEV"]["strategy"]["start"]:DEV[1]].ret)
    if "--hold" in sys.argv:
        out["HOLD"]=evaluate(d,res,HOLD);out["HOLD_cost2x"]=met(res2.loc[HOLD[0]:].ret)
    res.to_csv("results_r0001_daily.csv")
    json.dump(out,open("results_r0001.json","w"),indent=1,default=float);print(json.dumps(out,indent=1,default=float))
