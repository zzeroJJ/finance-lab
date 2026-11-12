import json,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from b1 import met,holm,dsr,A,sma
from b4 import judge,sim,band
from b6 import D_,hyb,w29,vol
from b_common import spot,get_btc,HOLD,DEV33,dvol
from strat_lib import turtle
from tr_hist import TR0

DEV21=("2021-03-24","2022-12-31"); DEV_ROT=("2018-03-05","2022-12-31"); DEV19=("2019-07-01","2022-12-31")

# FOMC dates 2018-2026 (scheduled announcements, pre-registered fixed list)
FOMC=pd.to_datetime([
"2018-01-31","2018-03-21","2018-05-02","2018-06-13","2018-08-01","2018-09-26","2018-11-08","2018-12-19",
"2019-01-30","2019-03-20","2019-05-01","2019-06-19","2019-07-31","2019-09-18","2019-10-30","2019-12-11",
"2020-01-29","2020-03-03","2020-03-15","2020-04-29","2020-06-10","2020-07-29","2020-09-16","2020-11-05","2020-12-16",
"2021-01-27","2021-03-17","2021-04-28","2021-06-16","2021-07-28","2021-09-22","2021-11-03","2021-12-15",
"2022-01-26","2022-03-16","2022-05-04","2022-06-15","2022-07-27","2022-09-21","2022-11-02","2022-12-14",
"2023-01-01","2023-02-01","2023-03-22","2023-05-03","2023-06-14","2023-07-26","2023-09-20","2023-11-01","2023-12-13",
"2024-01-31","2024-03-20","2024-05-01","2024-06-12","2024-07-31","2024-09-18","2024-11-07","2024-12-18",
"2025-01-29","2025-03-19","2025-05-07","2025-06-18","2025-07-30","2025-09-17","2025-10-29","2025-12-10",
"2026-01-28","2026-03-18","2026-04-29","2026-06-17","2026-07-29","2026-09-16","2026-10-28",
# fix bogus 2023-01-01/02-01 - use real
])
# correct early 2023
FOMC=pd.to_datetime([d for d in FOMC if d not in pd.to_datetime(["2023-01-01","2023-02-01"])]+["2023-02-01"])

def turtle_w(c):
    hi=c.rolling(20).max().shift(1); ex=c.rolling(10).min().shift(1)
    pos=pd.Series(np.nan,c.index); pos[c>hi]=1.0; pos[c<ex]=0.0; pos=pos.ffill().fillna(0)
    return band((0.5/vol(c,30)).clip(upper=1.5)*pos)

def apply_mult(c,w,mult,fm=1.0):
    return sim(c,band((w*mult).clip(upper=1.5)),fee=0.001*fm)

def r115(fm=1.0):
    c=D_()["BTC"].close; w=turtle_w(c); dv=dvol().reindex(c.index).ffill()
    rv=vol(c,30)*100; gap=dv-rv; z=(gap-gap.rolling(90).mean())/gap.rolling(90).std()
    mult=pd.Series(np.where(z.shift(1)>1.0,0.5,1.0),c.index)
    return apply_mult(c,w,mult,fm)

def r116(fm=1.0):
    c=D_()["BTC"].close; w=turtle_w(c)
    cb=pd.read_csv("data/btcusd_coinbase_1d.csv",parse_dates=["date"],index_col="date").close.astype(float)
    bn=pd.read_csv("data/btcusdt_binance_1d.csv",parse_dates=["date"],index_col="date").close.astype(float)
    prem=(cb.reindex(c.index).ffill()/bn.reindex(c.index).ffill()-1)
    z=(prem-prem.rolling(20).mean())/prem.rolling(20).std()
    mult=pd.Series(np.where(z.shift(1)>1.5,0.0,1.0),c.index)
    return apply_mult(c,w,mult,fm)

def r117(fm=1.0):
    c=D_()["BTC"].close; w=turtle_w(c)
    near=pd.Series(False,c.index)
    for d in FOMC:
        for k in range(-1,2):
            t=d+pd.Timedelta(days=k)
            if t in near.index: near.loc[t]=True
    # also mark if calendar day matches (reindex floor)
    idx=c.index.floor("D"); mask=pd.Series(False,c.index)
    fset=set(pd.DatetimeIndex(FOMC).strftime("%Y-%m-%d"))
    for i,t in enumerate(c.index):
        for k in (-1,0,1):
            if (t+pd.Timedelta(days=k)).strftime("%Y-%m-%d") in fset: mask.iloc[i]=True; break
    mult=pd.Series(np.where(mask,0.25,1.0),c.index)
    return apply_mult(c,w,mult,fm)

def r118(fm=1.0):
    b,e=spot("btc"),spot("eth")
    lb=np.log(b); le=np.log(e)
    # rolling beta
    cov=lb.pct_change().rolling(60).cov(le.pct_change()); var=lb.pct_change().rolling(60).var()
    beta=(cov/var).clip(-5,5)
    # residual on log levels with rolling beta: use spread of returns residual
    resid=(le.pct_change()-beta.shift(1)*lb.pct_change())
    z=(resid.rolling(60).mean()/resid.rolling(60).std())  # wrong - want z of cumulative residual
    # better: spread = le - beta_hat * lb, z-score
    spread=le-beta.shift(1)*lb
    z=((spread-spread.rolling(60).mean())/spread.rolling(60).std()).shift(1)
    i=b.index.intersection(e.index)
    pos=pd.Series(0.0,i)
    pos[z.reindex(i)<-1.5]=1.0   # long ETH short BTC
    pos[z.reindex(i)>1.5]=-1.0
    rb,re=b.pct_change().fillna(0),e.pct_change().fillna(0)
    ret=0.5*pos.shift().fillna(0)*(re-rb)  # wait pos already shifted via z; apply pos to next day
    # z is already shift(1); use pos without extra shift in returns - decide at close t-1, earn t
    ret=0.5*pos.fillna(0)*(re.reindex(i)-rb.reindex(i))
    # actually pos from z.shift(1) means info through t-1; same-day return is OK (weight from prior close)
    turn=pos.diff().abs().fillna(0)*0.5
    return ret-turn.shift().fillna(0)*0.001*fm

def r119(fm=1.0):
    c=D_()["BTC"].close; w=turtle_w(c)
    h=pd.read_csv("data/btcusdt_binance_1h.csv",parse_dates=["dt"],index_col="dt").astype(float)
    r=h.close.pct_change()
    # Asia 00-07 UTC, US 13-20 UTC previous calendar day
    asia=r.between_time("00:00","07:59").groupby(lambda t:t.floor("D")).sum()
    us=r.between_time("13:00","20:59").groupby(lambda t:t.floor("D")).sum()
    ok=((asia>0)&(us>0)).shift(1).reindex(c.index).fillna(False)  # both sessions up yesterday
    mult=pd.Series(np.where(ok,1.0,0.0),c.index)
    return apply_mult(c,w,mult,fm)

def r120(fm=1.0):
    c=D_()["BTC"].close; w=turtle_w(c)
    d=pd.read_csv("data/dxy_fred.csv",parse_dates=["observation_date"],index_col="observation_date").iloc[:,0]
    d=pd.to_numeric(d,errors="coerce").asfreq("D").ffill().reindex(c.index).ffill()
    weak=d>sma(d,100)  # dollar strong
    mult=pd.Series(np.where(weak.shift(1).fillna(False),0.5,1.0),c.index)
    return apply_mult(c,w,mult,fm)

def r121(fm=1.0):
    c=D_()["BTC"].close; w=turtle_w(c)
    y=pd.read_csv("data/dfii10_fred.csv",parse_dates=["observation_date"],index_col="observation_date").iloc[:,0]
    y=pd.to_numeric(y,errors="coerce").asfreq("D").ffill().reindex(c.index).ffill()
    chg=y.diff(20)
    mult=pd.Series(np.where(chg.shift(1)>0.15,0.5,1.0),c.index)
    return apply_mult(c,w,mult,fm)

RUN={"R0115":r115,"R0116":r116,"R0117":r117,"R0118":r118,"R0119":r119,"R0120":r120,"R0121":r121}
P={"R0115":DEV21,"R0116":DEV33,"R0117":DEV33,"R0118":DEV_ROT,"R0119":DEV19,"R0120":DEV33,"R0121":DEV33}

if __name__=="__main__":
    o={};ps=[];TR=list(TR0)
    for nm,per in P.items():
        r,b=get_btc(RUN[nm](),per);x=judge(r,b)
        s=float(x["strategy"]["sharpe"]);TR.append(0.0 if s!=s else s);x["deflated"]=dsr(r,list(TR))
        o[nm]={"DEV":x,"DEV_cost2x":met(get_btc(RUN[nm](2.0),per)[0])};ps.append(x["p_calmar"][1])
    for nm,h in zip(P,holm(ps)):o[nm]["DEV"]["holm_calmar"]=h
    for nm in P:
        if o[nm]["DEV"]["verdict"]!="FAIL":
            r,b=get_btc(RUN[nm](),HOLD);o[nm]["HOLD"]=judge(r,b);o[nm]["HOLD_cost2x"]=met(get_btc(RUN[nm](2.0),HOLD)[0])
    # turtle baseline
    r,b=get_btc(turtle(D_()["BTC"].close),HOLD);o["base_R0084"]=judge(r,b)
    json.dump(o,open("results_b23.json","w"),indent=1,default=float)
    open("tr_hist.py","w").write("TR0="+repr([float(x) for x in TR])+"\n")
    for n,v in o.items():
        if "strategy" in v:
            s=v["strategy"];print(n,v["verdict"],"Cal %.3f Sh %.2f p %.3f"%(s["calmar"],s["sharpe"],v["p_calmar"][1]));continue
        for p,x in v.items():
            if "strategy" in x:
                s=x["strategy"];print(n,p,x["verdict"],"Cal %.3f/%.3f Sh %.2f p %.3f holm %.3f CAGR %.3f MDD %.3f"%(s["calmar"],x["bh"]["calmar"],s["sharpe"],x["p_calmar"][1],x.get("holm_calmar",-1),s["cagr"],s["mdd"]))
            else:print(n,p,"Cal %.3f"%x["calmar"])
