import json,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
from b1 import met,holm,dsr
from b4 import judge,sim,band
from b6 import D_,vol
from b_common import get_btc,HOLD,DEV33
from b25 import turtle_w,r0052,attrib
from b26 import r52g
from strat_lib import turtle
from tr_hist import TR0
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)

def al(s,idx):
    return s.reindex(idx.union(s.index)).ffill().reindex(idx)

def gm(g,idx,off=0.5,on=1.0):
    return pd.Series(np.where(g.reindex(idx).fillna(False).astype(bool),on,off),idx)

def tw(c,mult,fm):
    mult=mult.reindex(c.index).fillna(1.0)
    return sim(c,band((turtle_w(c)*mult).clip(upper=1.5)),fee=0.001*fm),mult

def fund_d(path,idx):
    f=pd.read_csv(path,parse_dates=["dt"]).set_index("dt")["rate"]
    if f.index.tz is not None: f.index=f.index.tz_localize(None)
    return f.resample("D").mean().reindex(idx).shift(1)

def atr20(d):
    H,L,C=d.high,d.low,d.close
    tr=pd.concat([H-L,(H-C.shift(1)).abs(),(L-C.shift(1)).abs()],axis=1).max(axis=1)
    return tr.rolling(20).mean()

def turtle_entry_size(c,size_on_entry,fm=1.0):
    """Turtle 20/10; on entry set trade size from size_on_entry[t] (0..1), hold until exit."""
    size_on_entry=size_on_entry.reindex(c.index).fillna(0.5).astype(float)
    hi=c.rolling(20).max().shift(1); ex=c.rolling(10).min().shift(1)
    pos=pd.Series(0.0,c.index); state=0.0; sz=0.0
    mult=pd.Series(1.0,c.index)
    for t in c.index:
        if state>0 and c.loc[t]<ex.loc[t]:
            state=0.0; sz=0.0
        elif state==0.0 and c.loc[t]>hi.loc[t]:
            sz=float(size_on_entry.loc[t]); state=sz if sz>0 else 0.0
        pos.loc[t]=state; mult.loc[t]=sz if state>0 else float(size_on_entry.loc[t])
    w=band((0.5/vol(c,30)).clip(upper=1.5)*pos)
    return sim(c,w,fee=0.001*fm), mult

def turtle_entry_gate(c,allow,fm=1.0):
    """Turtle entry only when allow[t]; else stay flat (delay)."""
    allow=allow.reindex(c.index).fillna(False).astype(bool)
    hi=c.rolling(20).max().shift(1); ex=c.rolling(10).min().shift(1)
    pos=pd.Series(0.0,c.index); state=0.0
    for t in c.index:
        if state==1.0 and c.loc[t]<ex.loc[t]: state=0.0
        elif state==0.0 and c.loc[t]>hi.loc[t] and allow.loc[t]: state=1.0
        pos.loc[t]=state
    w=band((0.5/vol(c,30)).clip(upper=1.5)*pos)
    mult=pd.Series(np.where(allow,1.0,0.5),c.index)
    return sim(c,w,fee=0.001*fm), mult

def turtle_mae(c,d,fm=1.0,k=1.5,cut=0.25):
    """After entry, if MAE from entry > k*ATR20(entry-day prior) → size cut until exit."""
    hi=c.rolling(20).max().shift(1); ex=c.rolling(10).min().shift(1)
    a=atr20(d).shift(1)  # ATR known prior day
    H,L=d.high.reindex(c.index),d.low.reindex(c.index)
    pos=pd.Series(0.0,c.index); mult=pd.Series(1.0,c.index)
    state=0.0; entry_px=np.nan; atr_e=np.nan; cur_mult=1.0
    for t in c.index:
        if state==1.0:
            # update MAE using today's low (intra-day adverse); size applies to today's close pos
            if L.loc[t]==L.loc[t] and entry_px==entry_px:
                mae=(entry_px-float(L.loc[t]))/entry_px if entry_px else 0.0
                # ATR as fraction of price
                thr=k*float(atr_e)/entry_px if entry_px and atr_e==atr_e else np.inf
                if mae>thr: cur_mult=cut
            if c.loc[t]<ex.loc[t]:
                state=0.0; entry_px=np.nan; atr_e=np.nan; cur_mult=1.0
        elif state==0.0 and c.loc[t]>hi.loc[t]:
            state=1.0; entry_px=float(c.loc[t]); atr_e=float(a.loc[t]) if a.loc[t]==a.loc[t] else np.nan; cur_mult=1.0
        pos.loc[t]=state*cur_mult; mult.loc[t]=cur_mult if state>0 else 1.0
    w=band((0.5/vol(c,30)).clip(upper=1.5)*pos)
    return sim(c,w,fee=0.001*fm), mult

def h4_filter(idx):
    h=pd.read_csv("data/btcusdt_binance_4h.csv",parse_dates=["dt"]).set_index("dt")
    if h.index.tz is not None: h.index=h.index.tz_localize(None)
    sma=h.close.rolling(50).mean()
    on=h.close>sma
    # for daily D, last completed 4h before UTC0 = bar open D-4h (prev day 20:00)
    keys=pd.DatetimeIndex(idx) - pd.Timedelta(hours=4)
    s=on.reindex(keys)
    s.index=idx
    return s.astype("boolean")

def mult_for(nm,c):
    i=c.index; d=D_()["BTC"]; H,L,C=d.high,d.low,d.close
    if nm=="R0184":
        width=((H-L)/C)  # wrong: need 20d high-low
        # Donchian channel width
        dh=H.rolling(20).max(); dl=L.rolling(20).min()
        w=(dh-dl)/C
        pct=w.rolling(60).apply(lambda x: pd.Series(x).rank(pct=True).iloc[-1],raw=False).shift(1)
        sq=(pct<0.20).fillna(False)
        # size on entry: 1.0 if squeeze else 0.5 — handled in run via turtle_entry_size
        return gm(sq,i,off=0.5,on=1.0)  # proxy; actual uses entry-size path
    if nm=="R0185":
        v=d.volume.astype(float)
        vsma=v.rolling(20).mean().shift(1)
        allow=(v>vsma).fillna(False)  # same-day vol vs prior SMA
        return gm(allow,i)  # proxy mult for attrib
    if nm=="R0186":
        f=h4_filter(i)
        return gm(f.fillna(False).astype(bool),i)
    if nm=="R0187":
        bf=fund_d("data/btcusdt_funding.csv",i)
        ef=fund_d("data/ethusdt_funding.csv",i)
        crowded=((ef<0)&(bf>0)).fillna(False).astype(bool)
        return gm(~crowded,i)
    if nm=="R0188":
        t=pd.read_csv("data/dtb3_fred.csv",parse_dates=["observation_date"]).set_index("observation_date")["DTB3"]
        t=al(pd.to_numeric(t,errors="coerce").dropna(),i).shift(1)
        rise=(t.diff(20)>0.25).fillna(False).astype(bool)
        return gm(~rise,i)
    if nm=="R0189":
        lr=np.log(c).diff()
        # 10d autocorr of daily log returns: corr(r_t, r_{t-1}) over window 10
        ac=lr.rolling(10).corr(lr.shift(1)).shift(1)
        m=pd.Series(1.0,i)
        m[ac<0]=0.5
        # >0.15 → 1.0 already; else 1.0
        return m
    if nm=="R0190":
        return pd.Series(1.0,i)  # state machine path
    if nm=="R0191":
        s=pd.read_csv("data/stable_total_llama.csv",parse_dates=["date"]).set_index("date")["usd"]
        s=al(s,i)
        sma90=s.rolling(90).mean()
        # shift introduces NaN→float; cast before invert
        drain=(sma90.diff(20)<0).shift(1).fillna(False).astype(bool)
        return gm(~drain,i)
    raise KeyError(nm)

def run(nm,fm=1.0,want_mult=False):
    c=D_()["BTC"].close; d=D_()["BTC"]
    if nm=="R0184":
        H,L,C=d.high,d.low,d.close
        w=(H.rolling(20).max()-L.rolling(20).min())/C
        pct=w.rolling(60).apply(lambda x: pd.Series(x).rank(pct=True).iloc[-1],raw=False).shift(1)
        sq=(pct<0.20).fillna(False)
        size=pd.Series(np.where(sq,1.0,0.5),c.index)
        r,m=turtle_entry_size(c,size,fm)
        return (r,m) if want_mult else r
    if nm=="R0185":
        v=d.volume.astype(float)
        allow=(v>v.rolling(20).mean().shift(1)).fillna(False)
        r,m=turtle_entry_gate(c,allow,fm)
        return (r,m) if want_mult else r
    if nm=="R0190":
        r,m=turtle_mae(c,d,fm)
        return (r,m) if want_mult else r
    m=mult_for(nm,c)
    r,m=tw(c,m,fm)
    return (r,m) if want_mult else r

P={"R0184":DEV33,"R0185":DEV33,"R0186":("2019-03-01","2022-12-31"),
   "R0187":("2019-12-01","2022-12-31"),"R0188":DEV33,"R0189":DEV33,
   "R0190":DEV33,"R0191":("2018-03-01","2022-12-31")}

if __name__=="__main__":
    o={};ps=[];TR=list(TR0);c=D_()["BTC"].close
    assert len(TR)==184,len(TR)
    for nm,per in P.items():
        r,b=get_btc(run(nm),per);x=judge(r,b)
        s=float(x["strategy"]["sharpe"]);TR.append(0.0 if s!=s else s);x["deflated"]=dsr(r,list(TR))
        o[nm]={"DEV":x};ps.append(x["p_calmar"][1])
    for nm,h in zip(P,holm(ps)):o[nm]["DEV"]["holm_calmar"]=h
    b52=r0052();b52h=b52.loc[HOLD[0]:HOLD[1]]
    r131,_=r52g();r131h=r131.loc[HOLD[0]:HOLD[1]]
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
    json.dump(o,open("results_b32.json","w"),indent=1,default=float)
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
    ax[0].set_title("B32 R0184–R0187 HOLD"); ax[1].set_title("B32 R0188–R0191 HOLD")
    plt.tight_layout();plt.savefig(CH / "b32_overview.png",dpi=110)
    print("TR0 len",len(TR),"chart ok")
