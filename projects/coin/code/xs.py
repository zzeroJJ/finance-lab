"""Cross-sectional engine on Binance USDT-M perps (incl. delisted) for R0003/R0004."""
import os,glob,re,numpy as np,pandas as pd
from r0001 import met,boot,sh,cal,holm,A
EXCL_RE=re.compile(r"^(USDC|BUSD|TUSD|FDUSD|USDP|DAI|EUR|GBP|AEUR|BTCDOM|DEFI|FOOTBALL|BLUEBIRD|USDE|RLUSD|PAXG|XAUT)USDT$")
def panels(cache="data/um/panels.pkl"):
    if os.path.exists(cache):return pd.read_pickle(cache)
    P={k:{} for k in["open","high","low","close","qv"]};F={}
    for f in glob.glob("data/um/kl/*.csv"):
        s=os.path.basename(f)[:-4]
        if "_" in s or EXCL_RE.match(s):continue
        d=pd.read_csv(f,header=None).drop_duplicates(0)
        idx=pd.to_datetime(d[0].astype("int64"),unit="ms").dt.floor("D")
        for k,c in zip(["open","high","low","close","qv"],[1,2,3,4,7]):P[k][s]=pd.Series(d[c].astype(float).values,idx)
    for f in glob.glob("data/um/fr/*.csv"):
        s=os.path.basename(f)[:-4]
        if s not in P["close"]:continue
        d=pd.read_csv(f,header=None);t=pd.to_numeric(d[0],errors="coerce");d=d[t.notna()]
        F[s]=pd.Series(d.iloc[:,-1].astype(float).values,pd.to_datetime(t[t.notna()].astype("int64"),unit="ms").dt.floor("D")).groupby(level=0).sum()
    out={k:pd.DataFrame(v).sort_index() for k,v in P.items()};out["fund"]=pd.DataFrame(F).reindex(out["close"].index)
    pd.to_pickle(out,cache);return out
def backtest(P,score_fn,lookback=28,N=10,topliq=50,min_age=60,weekday=6,vt=0.40,kcap=1.5,fee=0.0005,fund_mult=1.0,legs="both",start="2020-01-01",save_universe=None,aum=None,Y=0.5):
    C=P["close"];R=C.pct_change(fill_method=None);age=C.notna().cumsum();qv30=P["qv"].rolling(30,min_periods=20).mean()
    vol30=np.log(C).diff().rolling(30,min_periods=20).std()
    dates=C.index[(C.index>=pd.Timestamp(start))&(C.index.weekday==weekday)]
    W={};U=[]
    for t in dates:
        ok=(age.loc[t]>=min_age)&C.loc[t].notna()
        liq=qv30.loc[t][ok].dropna().nlargest(topliq).index
        sc=score_fn(P,t,lookback).reindex(liq).dropna()
        if len(sc)<2*N:continue
        sc=sc.sort_values();lo,hi=sc.index[:N],sc.index[-N:]
        w=pd.Series(0.0,index=C.columns)
        L,S=(hi,lo)  # default momentum: long high score, short low
        if legs in("both","long"):iv=1/vol30.loc[t,L];w[L]=iv/iv.sum()
        if legs in("both","short"):iv=1/vol30.loc[t,S];w[S]=-iv/iv.sum()
        W[t]=w;U.append(dict(date=t.date(),universe=" ".join(liq),long=" ".join(L),short=" ".join(S)))
    if save_universe:pd.DataFrame(U).to_csv(save_universe,index=False)
    Wd=pd.DataFrame(W).T.reindex(C.index).ffill().fillna(0)
    Wh=Wd.shift()  # weight decided at close t applies to bar t+1
    base=(Wh*R.fillna(0)).sum(1)
    # vol scale k at each rebalance using past 60d base returns
    k=pd.Series(np.nan,index=C.index)
    for t in W:
        h=base.loc[:t].iloc[-60:];s=h.std()*np.sqrt(A)
        k[t]=np.clip(vt/s,0,kcap) if len(h)>=60 and s>0 else 1.0
    k=k.ffill().fillna(0);Wf=Wd.mul(k,axis=0);Wh=Wf.shift().fillna(0)
    turn=Wf.diff().abs().sum(1).fillna(0)
    FP=Wh*P["fund"].fillna(0);fund=(FP.clip(lower=0)*fund_mult+FP.clip(upper=0)).sum(1)  # x2 only on paid funding
    ret=(Wh*R.fillna(0)).sum(1)-turn.shift().fillna(0)*fee*fund_mult-fund
    if aum:
        dW=Wf.diff().abs().fillna(0);imp=(Y*vol30*np.sqrt(dW*aum/qv30)*dW).fillna(0).sum(1);ret=ret-imp.shift().fillna(0)*fund_mult
    pc=C.shift();adv=(Wh.clip(lower=0)*(P["low"]/pc-1).fillna(0)).sum(1)+((-Wh.clip(upper=0))*(-(P["high"]/pc-1)).fillna(0)).sum(1)
    liq=adv<=-0.995;ret[liq]=-1
    first=Wh.abs().sum(1).gt(0).idxmax()
    return pd.DataFrame(dict(ret=ret,gross=Wh.abs().sum(1),net=Wh.sum(1),turn=turn,fund=fund,liq=liq)).loc[first:]
def mom_score(P,t,lb):return P["close"].loc[t]/P["close"].shift(lb).loc[t]-1
def ew_long(P,topliq=50,min_age=60,start="2020-01-01"):
    C=P["close"];R=C.pct_change(fill_method=None);age=C.notna().cumsum();qv30=P["qv"].rolling(30,min_periods=20).mean()
    W={}
    for t in C.index[(C.index>=pd.Timestamp(start))&(C.index.weekday==6)]:
        ok=(age.loc[t]>=min_age)&C.loc[t].notna();liq=qv30.loc[t][ok].dropna().nlargest(topliq).index
        if len(liq):W[t]=pd.Series(1/len(liq),index=liq)
    Wd=pd.DataFrame(W).T.fillna(0).reindex(C.index).ffill().fillna(0).shift().fillna(0)
    return ((Wd*R.reindex(columns=Wd.columns).fillna(0)).sum(1)-(Wd*P["fund"].reindex(columns=Wd.columns).fillna(0)).sum(1))
def btc_bh():
    d=pd.read_csv("data/btcusdt_binance_1d.csv",parse_dates=["date"],index_col="date");return d.close.astype(float).pct_change().fillna(0)
def judge(sr,br,cap_watch=False):
    ms,mb=met(sr),met(br,0.001);p1=boot(sr,br,sh);p2=boot(sr,br,cal)
    ok=ms["sharpe"]>mb["sharpe"] and (ms["mdd"]>mb["mdd"] or ms["calmar"]>mb["calmar"])
    v="FAIL" if not ok else ("PASS-candidate" if p1[1]<0.10 else "WATCH(미확정)")
    return dict(strategy=ms,bh=mb,p_sharpe=p1,p_calmar=p2,holm=holm([p1[1],p2[1]]),verdict=v)
