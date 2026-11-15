import json,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd,glob
import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
from b1 import met,holm,dsr
from b4 import judge,sim,band
from b6 import D_,vol
from b_common import get_btc,HOLD,DEV33
from b25 import turtle_w,r0052,attrib,chain
from b26 import r52g
from strat_lib import turtle
from tr_hist import TR0
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)

def al(s,idx):
    return s.reindex(idx.union(s.index)).ffill().reindex(idx)

def px(path,idx):
    s=pd.read_csv(path,parse_dates=["date"]).set_index("date")["close"]
    return al(s,idx)

def oi_s(idx):
    rows={}
    for f in sorted(glob.glob("data/oi/*.csv")):
        t=open(f).read().strip()
        if not t: continue
        p=t.split(","); rows[pd.Timestamp(p[0][:10])]=float(p[3])
    return pd.Series(rows).sort_index().reindex(idx).shift(1)

def fund_d(idx):
    f=pd.read_csv("data/btcusdt_funding.csv",parse_dates=["dt"]).set_index("dt")["rate"]
    return f.resample("D").mean().reindex(idx).shift(1)

def asia_range(idx):
    h=pd.read_csv("data/btcusdt_binance_1h.csv",parse_dates=["dt"]).set_index("dt")
    asia=h.between_time("00:00","07:59")
    def _rng(g):
        if len(g)==0: return np.nan
        return (g["high"].max()-g["low"].min())/float(g["close"].iloc[-1])
    ar=asia.groupby(asia.index.normalize()).apply(_rng)
    ar.index=pd.DatetimeIndex([pd.Timestamp(x).tz_localize(None) if getattr(x,"tzinfo",None) else pd.Timestamp(x) for x in ar.index])
    return ar.reindex(idx)  # calendar day Asia range (known after 08:00 that day)

def gm(g,idx,off=0.5,on=1.0):
    return pd.Series(np.where(g.reindex(idx).fillna(False).astype(bool),on,off),idx)

def tw(c,mult,fm):
    mult=mult.reindex(c.index).fillna(1.0)
    return sim(c,band((turtle_w(c)*mult).clip(upper=1.5)),fee=0.001*fm),mult

def turtle_asia(c,allow,fm=1.0):
    """Turtle 20/10 with entry blocked unless allow[t] True. allow must be known pre-close (no same-day Asia)."""
    allow=allow.reindex(c.index).fillna(False).astype(bool)
    hi=c.rolling(20).max().shift(1); ex=c.rolling(10).min().shift(1)
    pos=pd.Series(0.0,c.index); state=0.0
    for t in c.index:
        if state==1.0 and c.loc[t]<ex.loc[t]: state=0.0
        elif state==0.0 and c.loc[t]>hi.loc[t] and allow.loc[t]: state=1.0
        pos.loc[t]=state
    w=band((0.5/vol(c,30)).clip(upper=1.5)*pos)
    # mult proxy: 1 when in or allow, 0.5-ish for blocked-entry days while flat — report frac where allow False
    mult=pd.Series(np.where(allow,1.0,0.5),c.index)
    return sim(c,w,fee=0.001*fm), mult

def fred(path,col,idx):
    d=pd.read_csv(path,parse_dates=["observation_date"]).set_index("observation_date")[col]
    return al(pd.to_numeric(d,errors="coerce").dropna(),idx)

def mult_for(nm,c):
    i=c.index; d=D_()["BTC"]; H,L,C=d.high,d.low,d.close; cb=c.shift(1)
    if nm=="R0176":
        up=H.diff(); dn=-L.diff()
        pdm=pd.Series(np.where((up>dn)&(up>0),up,0.0),i); mdm=pd.Series(np.where((dn>up)&(dn>0),dn,0.0),i)
        tr=pd.concat([H-L,(H-C.shift(1)).abs(),(L-C.shift(1)).abs()],axis=1).max(axis=1)
        a=1/14; atr=tr.ewm(alpha=a).mean()
        pdi=100*pdm.ewm(alpha=a).mean()/atr; mdi=100*mdm.ewm(alpha=a).mean()/atr
        adx=(100*(pdi-mdi).abs()/(pdi+mdi)).ewm(alpha=a).mean().shift(1)
        return gm((adx>25).fillna(False),i)
    if nm=="R0177":
        er=(c-c.shift(20)).abs()/c.diff().abs().rolling(20).sum()
        return gm(~(er.shift(1)<0.3).fillna(False),i)
    if nm=="R0178":
        h=pd.read_csv("data/btcusdt_binance_1h.csv",parse_dates=["dt"]).set_index("dt")
        if h.index.tz is not None: h.index=h.index.tz_localize(None)
        lr=np.log(h.close).diff()
        day=lr.groupby(lr.index.normalize()).sum()
        asia=lr[lr.index.hour<8]; asia=asia.groupby(asia.index.normalize()).sum()
        sh=asia.rolling(10).sum().abs()/(asia.rolling(10).sum().abs()+(day-asia).rolling(10).sum().abs())
        sh=sh.reindex(i).shift(1)
        return gm(~(sh>0.7).fillna(False),i)
    if nm=="R0179":
        s=pd.read_csv("data/stable_total_llama.csv",parse_dates=["date"]).set_index("date")["usd"]
        s=al(s,i); v=s.diff(7).abs(); r=(v/v.rolling(90).mean()).shift(1)
        return gm(~(r>2).fillna(False),i)
    if nm=="R0180":
        df=chain("data/btc_difficulty.csv",1).reindex(i.union(chain("data/btc_difficulty.csv",1).index)).ffill().reindex(i)
        st=((df.pct_change(30)>0)&(cb.pct_change(30)<0)).fillna(False)
        return gm(~st,i)
    if nm=="R0181":
        rs={"BTC":cb.pct_change(20)}
        for k,f in [("ETH","ethusdt"),("SOL","solusdt"),("AVAX","avaxusdt")]:
            p=pd.read_csv(f"data/{f}_binance_1d.csv",parse_dates=["date"]).set_index("date")["close"].reindex(i)
            rs[k]=p.shift(1).pct_change(20)
        R=pd.DataFrame(rs); n=R.notna().sum(axis=1)
        last=(R["BTC"]<=R.min(axis=1))&(n>=2)
        return gm(~last.fillna(False),i)
    rng=(H-L); z=(rng/C - (rng/C).rolling(60).mean())/(rng/C).rolling(60).std()
    if nm=="R0182":
        f=(((H-C)/rng>0.7)&(z>1)).shift(1).fillna(False)
        return gm(~f.astype(bool),i)
    if nm=="R0183":
        f=(((C-L)/rng>0.7)&(z>1)).shift(1).fillna(False)
        return pd.Series(np.where(f.astype(bool),1.25,1.0),i)
    raise KeyError(nm)

def run(nm,fm=1.0,want_mult=False):
    c=D_()["BTC"].close
    m=mult_for(nm,c)
    r,m=tw(c,m,fm)
    return (r,m) if want_mult else r

P={"R0176":DEV33,"R0177":DEV33,"R0178":DEV33,"R0179":("2018-03-01","2022-12-31"),"R0180":DEV33,"R0181":("2020-10-01","2022-12-31"),"R0182":DEV33,"R0183":DEV33}

if __name__=="__main__":
    o={};ps=[];TR=list(TR0);c=D_()["BTC"].close
    assert len(TR)==176,len(TR)
    for nm,per in P.items():
        r,b=get_btc(run(nm),per);x=judge(r,b)
        s=float(x["strategy"]["sharpe"]);TR.append(0.0 if s!=s else s);x["deflated"]=dsr(r,list(TR))
        o[nm]={"DEV":x};ps.append(x["p_calmar"][1])
    for nm,h in zip(P,holm(ps)):o[nm]["DEV"]["holm_calmar"]=h
    b52=r0052();b52h=b52.loc[HOLD[0]:HOLD[1]]
    r131,m131=r52g();r131h=r131.loc[HOLD[0]:HOLD[1]]
    # R0152 for baseline
    from b28 import run as run28
    r152=run28("R0152"); r152h=r152.loc[HOLD[0]:HOLD[1]]
    tt=turtle(c)
    for nm in P:
        r,m=run(nm,want_mult=True)
        o[nm]["HOLD"]=judge(*get_btc(r,HOLD))
        o[nm]["HOLD_cost2x"]=met(get_btc(run(nm,2.0),HOLD)[0])
        o[nm]["attrib"]=attrib(r,m,HOLD)
        o[nm]["corr_R0052"]=float(r.loc[HOLD[0]:HOLD[1]].corr(b52h))
        o[nm]["corr_turtle"]=float(r.loc[HOLD[0]:HOLD[1]].corr(tt.loc[HOLD[0]:HOLD[1]]))
        o[nm]["avg_mult"]=float(m.loc[HOLD[0]:HOLD[1]].mean())
    bases={"turtle":tt,"R0052":b52,"R0131":r131,"R0152":r152}
    from b27 import mult_for as m27,tw as tw27
    m148=m27("R0148",c); r148,_=tw27(c,m148,1.0)
    bases["R0148"]=r148
    o["base"]={k:dict(met(get_btc(v,HOLD)[0]),p=judge(*get_btc(v,HOLD))["p_calmar"][1]) for k,v in bases.items()}
    json.dump(o,open("results_b31.json","w"),indent=1,default=float)
    open("tr_hist.py","w").write("TR0="+repr([float(x) for x in TR])+"\n")
    for nm in P:
        x=o[nm]["HOLD"];s=x["strategy"];d=o[nm]["DEV"]
        print(nm,x["verdict"],
              "DEV Cal %.2f p %.3f holm %.2f | HOLD CAGR %.3f MDD %.3f Cal %.2f Sh %.2f p %.3f 2x %.2f | off %.2f avgm %.2f corr52 %.2f corrT %.2f"%(
                  d["strategy"]["calmar"],d["p_calmar"][1],d["holm_calmar"],
                  s["cagr"],s["mdd"],s["calmar"],s["sharpe"],x["p_calmar"][1],
                  o[nm]["HOLD_cost2x"]["calmar"],o[nm]["attrib"]["frac_off"],
                  o[nm]["avg_mult"],o[nm]["corr_R0052"],o[nm]["corr_turtle"]))
    print({k:(round(v["calmar"],2),round(v["sharpe"],2),round(v["p"],3)) for k,v in o["base"].items()})
    fig,ax=plt.subplots(1,2,figsize=(14,5.5))
    names=list(P)
    for nm in names[:4]:
        ax[0].plot((1+run(nm).loc[HOLD[0]:]).cumprod(),label=nm,lw=1)
    for nm in names[4:]:
        ax[1].plot((1+run(nm).loc[HOLD[0]:]).cumprod(),label=nm,lw=1)
    for a in ax:
        a.plot((1+tt.loc[HOLD[0]:]).cumprod(),'k--',lw=2,label="turtle")
        a.plot((1+b52h).cumprod(),'k:',lw=1.2,label="R0052")
        a.set_yscale("log");a.legend(fontsize=7)
    ax[0].set_title("B31 R0176–R0179 HOLD"); ax[1].set_title("B31 R0180–R0183 HOLD")
    plt.tight_layout();plt.savefig(CH / "b31_overview.png",dpi=110)
    print("TR0 len",len(TR),"chart ok")
