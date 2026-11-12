import sys,json,numpy as np,pandas as pd
from r0001 import met,boot,sh,cal,holm,A;from common import dsr
def load_all(btc_src="binance"):
    def kl(f):return pd.read_csv(f,parse_dates=["date"],index_col="date").astype(float)
    b=kl("data/btcusdt_binance_1d.csv" if btc_src=="binance" else "data/btcusd_coinbase_1d.csv").loc["2017-08-17":];e=kl("data/ethusdt_binance_1d.csv").reindex(b.index)
    g=pd.read_csv("data/gold_gcf_yahoo_1d.csv",parse_dates=["date"],index_col="date").close
    def fund(f):
        x=pd.read_csv(f,parse_dates=["dt"]);return x.groupby(x.dt.dt.floor("D")).rate.sum().reindex(b.index)
    return dict(idx=b.index,BTC=b,ETH=e,gold_td=g,gold=g.reindex(b.index.union(g.index)).ffill().reindex(b.index),
                fBTC=fund("data/btcusdt_funding.csv"),fETH=fund("data/ethusdt_funding.csv"))
def simulate(D,W,fee=0.0005,fund_mult=1.0):
    """W: DataFrame cols subset of BTC,ETH,GOLD = target weights decided at close t."""
    idx=D["idx"];ret=pd.Series(0.0,idx);W=W.reindex(idx).fillna(0);Wh=W.shift().fillna(0)
    turn=W.diff().abs().sum(1).fillna(W.abs().sum(1))
    liq=pd.Series(False,idx)
    for a in W.columns:
        if a=="GOLD":r=D["gold"].pct_change().fillna(0);ret+=Wh[a]*r;continue
        px=D[a];r=px.close.pct_change().fillna(0);ret+=Wh[a]*r
        f=D["f"+a];fc=np.where(f.notna(),Wh[a]*f.fillna(0),Wh[a].clip(lower=0)*0.10/A);fc=pd.Series(fc,idx);ret-=fc.clip(lower=0)*fund_mult+fc.clip(upper=0)
        adv=np.where(Wh[a]>0,px.low/px.close.shift()-1,0);th=1/Wh[a].abs().replace(0,np.inf)-0.005;liq|=(Wh[a]>0)&(adv<=-th)
    ret-=turn.shift().fillna(0)*fee*fund_mult;ret[liq]=-1
    return ret,Wh,turn
def judge_c002(sr,br):
    ms,mb=met(sr),met(br,0.001);pc=boot(sr,br,cal);ps=boot(sr,br,sh)
    c1=ms["calmar"]>mb["calmar"];c2=abs(ms["mdd"])<=0.7*abs(mb["mdd"]);c3=ms["cagr"]>=(0.6*mb["cagr"] if mb["cagr"]>0 else mb["cagr"])
    v="FAIL" if not(c1 and c2 and c3) else ("PASS-candidate(WATCH 상한)" if pc[1]<0.10 else "WATCH(미확정)")
    return dict(strategy=ms,bh=mb,p_calmar=pc,p_sharpe=ps,checks=dict(calmar_gt=c1,mdd_le_70pct=c2,cagr_ge_60pct=c3,mdd_ratio=ms["mdd"]/mb["mdd"],cagr_ratio=ms["cagr"]/mb["cagr"] if mb["cagr"] else None),verdict=v)
def sma(s,n):return s.rolling(n).mean()
def w_r0005(D,n=200,q=0.90,use_a=True,use_b=True):
    c=D["BTC"].close;vol=np.log(c).diff().rolling(30).std()*np.sqrt(A);thr=vol.rolling(365,min_periods=180).quantile(q)
    on=pd.Series(True,c.index)
    if use_a:on&=c>sma(c,n)
    if use_b:on&=~(vol>thr)
    w=on.astype(float);w[sma(c,n).isna()]=np.nan;return pd.DataFrame(dict(BTC=w))
def w_r0006(D,n=200,gw=0.5,gold=True):
    c=D["BTC"].close;b=(c>sma(c,n)).astype(float);b[sma(c,n).isna()]=np.nan
    g=D["gold_td"];gs=(g>sma(g,n)).astype(float);gs[sma(g,n).isna()]=np.nan;gs=gs.reindex(D["idx"].union(gs.index)).ffill().reindex(D["idx"])*gw
    return pd.DataFrame(dict(BTC=b,GOLD=gs if gold else 0*gs))
def w_r0007(D,mom=60,n=200,wd=6):
    cb,ce=D["BTC"].close,D["ETH"].close;W=pd.DataFrame(np.nan,index=D["idx"],columns=["BTC","ETH"])
    for t in D["idx"][D["idx"].weekday==wd]:
        if pd.isna(sma(cb,n).loc[t]) or pd.isna(sma(ce,n).loc[t]):continue
        cand={a:c.loc[t]/c.shift(mom).loc[t]-1 for a,c in[("BTC",cb),("ETH",ce)] if c.loc[t]>sma(c,n).loc[t]}
        W.loc[t]=0.0
        if cand:W.loc[t,max(cand,key=cand.get)]=1.0
    return W.ffill()
STRATS={"R0005":w_r0005,"R0006":w_r0006,"R0007":w_r0007}
def run(name,D,per,fee_mult=1.0,**kw):
    W=STRATS[name](D,**kw);first=W.dropna(how="any").index[0];W=W.fillna(0)
    r,Wh,turn=simulate(D,W,fund_mult=fee_mult);s,e=per;s=max(pd.Timestamp(s),first+pd.Timedelta(days=1))
    return r.loc[s:e],Wh.loc[s:e],turn.loc[s:e]
DEV=("2017-08-17","2022-12-31");HOLD=("2023-01-01","2100")
if __name__=="__main__":
    D=load_all();bt=D["BTC"].close.pct_change().fillna(0);TR=[0.842,1.142,0.828,1.087,0.630];o={}
    for nm in STRATS:
        r,Wh,turn=run(nm,D,DEV);o[nm]={"DEV":judge_c002(r,bt.loc[r.index[0]:r.index[-1]])}
        o[nm]["DEV"]["stats"]=dict(avg_gross=Wh.abs().sum(1).mean(),in_mkt=float((Wh.abs().sum(1)>0).mean()),ann_turn=turn.sum()/(len(r)/A))
        TR.append(o[nm]["DEV"]["strategy"]["sharpe"]);o[nm]["DEV"]["deflated"]=dsr(r,list(TR))
        o[nm]["DEV_cost2x"]=met(run(nm,D,DEV,fee_mult=2.0)[0])
    h=holm([o[n]["DEV"]["p_calmar"][1] for n in STRATS])
    for i,n in enumerate(STRATS):o[n]["DEV"]["holm_calmar"]=h[i]
    if "--hold" in sys.argv:
        for nm in STRATS:
            if o[nm]["DEV"]["verdict"]!="FAIL":
                r,Wh,turn=run(nm,D,HOLD);o[nm]["HOLD"]=judge_c002(r,bt.loc[r.index[0]:r.index[-1]]);o[nm]["HOLD"]["stats"]=dict(avg_gross=Wh.abs().sum(1).mean(),in_mkt=float((Wh.abs().sum(1)>0).mean()))
                o[nm]["HOLD_cost2x"]=met(run(nm,D,HOLD,fee_mult=2.0)[0])
    json.dump(o,open("results_b1.json","w"),indent=1,default=float)
    R=lambda d:{k:(round(v,3) if isinstance(v,float) else v) for k,v in d.items()}
    for n,v in o.items():
        for p in["DEV","HOLD"]:
            if p in v:x=v[p];print(n,p,x["verdict"],"S",R(x["strategy"]),"\n   B",R(x["bh"]),"\n   pCal",x["p_calmar"][1],"pSh",x["p_sharpe"][1],R(x["checks"]),R(x["stats"]),x.get("deflated"),x.get("holm_calmar"))
