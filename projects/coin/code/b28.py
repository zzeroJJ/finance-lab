import json,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
from b1 import met,holm,dsr,sma
from b4 import judge,sim,band
from b5 import r3
from b6 import D_,hyb,w29,vol
from b_common import get_btc,HOLD,DEV33,DEV34,tb,mix34
from b25 import chain,gate_rising,turtle_w,apply_gate_to_w,r0052,attrib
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

def stable_s(idx):
    s=pd.read_csv("data/stable_total_llama.csv",parse_dates=["date"]).set_index("date")["usd"]
    return al(s,idx).shift(1)

def fund_d(idx):
    f=pd.read_csv("data/btcusdt_funding.csv",parse_dates=["dt"]).set_index("dt")["rate"]
    return f.resample("D").mean().reindex(idx).shift(1)

def dxy_s(idx):
    s=pd.read_csv("data/dxy_fred.csv",parse_dates=["observation_date"]).set_index("observation_date")["DTWEXBGS"]
    return al(pd.to_numeric(s,errors="coerce"),idx).shift(1)

def dvol_s(idx):
    s=pd.read_csv("data/dvol_btc.csv",parse_dates=["date"]).set_index("date")["close"]
    return al(s,idx).shift(1)

def gm(g,idx,off=0.5,on=1.0):
    return pd.Series(np.where(g.reindex(idx).fillna(False).astype(bool),on,off),idx)

def tw(c,mult,fm):
    mult=mult.reindex(c.index).fillna(1.0)
    return sim(c,band((turtle_w(c)*mult).clip(upper=1.5)),fee=0.001*fm),mult

def r52_mult(mult,fm=1.0):
    """R0052 construction with arbitrary weight multiplier (product of gates)."""
    D=D_();c,f=D["BTC"].close,D["fBTC"]
    w=w29(c);ww=w*mult.reindex(c.index).fillna(1.0)
    a=hyb(c,f,ww,fm=fm);x=r3(fm);m=mix34(a,x,0.2,fm)
    y=tb().reindex(m.index).ffill();u=(1-ww.clip(upper=1)).reindex(m.index).fillna(0)
    return m+u.shift().fillna(0)*y

def mult_for(nm,c):
    i=c.index;cb=c.shift(1)
    if nm=="R0152":
        # A: difficulty rising Δ7 L=1 → on else ×0.5
        gA=gate_rising(chain("data/btc_difficulty.csv",1),7)
        mA=gm(gA,i,off=0.5)
        # B: BTC 60d > gold 60d (shift1) → on else ×0.5
        g=px("data/gold_gcf_yahoo_1d.csv",i).shift(1)
        gB=cb.pct_change(60)>g.pct_change(60)
        mB=gm(gB.fillna(False),i,off=0.5)
        return mA*mB  # independent product: 1.0 / 0.5 / 0.25
    if nm=="R0153":
        # (P/SMA200-1) z60 > 1.5 → ×0.5 (euphoria)
        p=cb; sm=sma(p,200); dist=(p/sm-1)
        z=(dist-dist.rolling(60).mean())/dist.rolling(60).std()
        return gm(~(z>1.5).fillna(False),i)
    if nm=="R0154":
        st=stable_s(i); a=st.pct_change(7).diff(7)
        return gm(~(a<0).fillna(False),i)  # accel<0 → off ×0.5
    if nm=="R0155":
        e=px("data/ethusdt_binance_1d.csv",i).shift(1)
        ratio=e/cb; on=ratio<sma(ratio,50)
        return gm(on.fillna(False),i)
    if nm=="R0156":
        dv=dvol_s(i)
        pct=dv.rolling(252,min_periods=60).apply(lambda x: pd.Series(x).rank(pct=True).iloc[-1],raw=False)
        hot=(pct>0.80).fillna(False)
        return gm(~hot,i)
    if nm=="R0157":
        # flat next day after crash+volume spike (observed at t-1)
        r=cb.pct_change(); sig=r.rolling(20).std()
        crash=r<-2*sig
        volu=D_()["BTC"].volume.astype(float).reindex(i).ffill()
        vz=(volu-volu.rolling(60).mean())/volu.rolling(60).std()
        vz=vz.shift(1)  # volume known end of day; align with cb which is already shift1 price
        # cb is c.shift(1); r from cb is return ending t-1 using prices through t-1
        # volume at t-1: use volume.shift(1) relative to calendar day t
        flat=(crash.fillna(False)) & ((vz>2).fillna(False))
        # stay flat → mult 0
        return gm(~flat,i,off=0.0,on=1.0)
    if nm=="R0158":
        f=fund_d(i)
        pos=(f>0).astype(float)
        streak=pos.groupby((pos!=pos.shift()).cumsum()).cumsum()
        hot=(streak>=5).fillna(False)
        return gm(~hot,i)
    if nm=="R0159":
        dx=dxy_s(i); surge=dx.pct_change(5)>0.015
        return gm(~surge.fillna(False),i)
    raise KeyError(nm)

def run(nm,fm=1.0,want_mult=False):
    c=D_()["BTC"].close; m=mult_for(nm,c)
    if nm=="R0152":
        r=r52_mult(m,fm)
    else:
        r,_=tw(c,m,fm)
    return (r,m) if want_mult else r

P={
    "R0152":DEV34,
    "R0153":DEV33,
    "R0154":DEV33,
    "R0155":DEV33,
    "R0156":("2021-03-24","2022-12-31"),
    "R0157":DEV33,
    "R0158":("2019-10-15","2022-12-31"),
    "R0159":DEV33,
}

if __name__=="__main__":
    o={};ps=[];TR=list(TR0);c=D_()["BTC"].close
    assert len(TR)==152,len(TR)
    for nm,per in P.items():
        r,b=get_btc(run(nm),per);x=judge(r,b)
        s=float(x["strategy"]["sharpe"]);TR.append(0.0 if s!=s else s);x["deflated"]=dsr(r,list(TR))
        o[nm]={"DEV":x};ps.append(x["p_calmar"][1])
    for nm,h in zip(P,holm(ps)):o[nm]["DEV"]["holm_calmar"]=h
    b52=r0052();b52h=b52.loc[HOLD[0]:HOLD[1]]
    r131,m131=r52g();r131h=r131.loc[HOLD[0]:HOLD[1]]
    tt=turtle(c)
    for nm in P:
        r,m=run(nm,want_mult=True)
        o[nm]["HOLD"]=judge(*get_btc(r,HOLD))
        o[nm]["HOLD_cost2x"]=met(get_btc(run(nm,2.0),HOLD)[0])
        o[nm]["attrib"]=attrib(r,m,HOLD)
        o[nm]["corr_R0052"]=float(r.loc[HOLD[0]:HOLD[1]].corr(b52h))
        o[nm]["corr_R0131"]=float(r.loc[HOLD[0]:HOLD[1]].corr(r131h))
        o[nm]["avg_mult"]=float(m.loc[HOLD[0]:HOLD[1]].mean())
        # gate state fractions for R0152
        if nm=="R0152":
            mh=m.loc[HOLD[0]:HOLD[1]]
            o[nm]["mult_hist"]={
                "frac_1.0":float((mh>0.9).mean()),
                "frac_0.5":float(((mh>0.4)&(mh<0.6)).mean()),
                "frac_0.25":float((mh<0.3).mean()),
            }
            # DEV attribution already in HOLD; also DEV metrics vs R0131
            o[nm]["corr_R0131_DEV"]=float(r.loc[DEV34[0]:DEV34[1]].corr(r131.loc[DEV34[0]:DEV34[1]]))
    bases={"R0052":b52,"R0131":r131,"turtle":tt,"R0148":None}
    # rebuild R0148 for baseline table
    from b27 import mult_for as m27,tw as tw27
    m148=m27("R0148",c); r148,_=tw27(c,m148,1.0)
    bases["R0148"]=r148
    o["base"]={k:dict(met(get_btc(v,HOLD)[0]),p=judge(*get_btc(v,HOLD))["p_calmar"][1]) for k,v in bases.items()}
    json.dump(o,open("results_b28.json","w"),indent=1,default=float)
    open("tr_hist.py","w").write("TR0="+repr([float(x) for x in TR])+"\n")
    for nm in P:
        x=o[nm]["HOLD"];s=x["strategy"];d=o[nm]["DEV"]
        print(nm,x["verdict"],
              "DEV Cal %.2f p %.3f holm %.2f | HOLD CAGR %.3f MDD %.3f Cal %.2f Sh %.2f p %.3f 2x %.2f | off %.2f avgm %.2f corr52 %.2f corr131 %.2f"%(
                  d["strategy"]["calmar"],d["p_calmar"][1],d["holm_calmar"],
                  s["cagr"],s["mdd"],s["calmar"],s["sharpe"],x["p_calmar"][1],
                  o[nm]["HOLD_cost2x"]["calmar"],o[nm]["attrib"]["frac_off"],
                  o[nm]["avg_mult"],o[nm]["corr_R0052"],o[nm]["corr_R0131"]))
        if nm=="R0152": print("  mult_hist",o[nm]["mult_hist"])
    print({k:(round(v["calmar"],2),round(v["sharpe"],2),round(v["p"],3)) for k,v in o["base"].items()})
    # chart
    fig,ax=plt.subplots(1,2,figsize=(14,5.5))
    for nm in P:
        a=ax[0] if nm=="R0152" else ax[1]
        a.plot((1+run(nm).loc[HOLD[0]:]).cumprod(),label=nm,lw=1.2 if nm=="R0152" else 1)
    ax[0].plot((1+r131h).cumprod(),'k',lw=2,label="R0131")
    ax[0].plot((1+b52h).cumprod(),'k--',label="R0052")
    ax[0].plot((1+r148.loc[HOLD[0]:]).cumprod(),'b--',lw=1,label="R0148")
    ax[1].plot((1+tt.loc[HOLD[0]:]).cumprod(),'k--',lw=2,label="turtle")
    for a,t in zip(ax,["R0152 stack vs R0131/R0052/R0148 HOLD","Broad turtle overlays HOLD"]):
        a.set_yscale("log");a.legend(fontsize=7);a.set_title(t)
    plt.tight_layout();plt.savefig(CH / "b28_overview.png",dpi=110)
    print("TR0 len",len(TR),"chart ok")
