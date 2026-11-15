import json,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd,glob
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
    i=c.index; cb=c.shift(1); r=cb.pct_change()
    if nm=="R0168":
        dx=fred("data/dxy_fred.csv","DTWEXBGS",i).shift(1)
        corr=r.rolling(60).corr(dx.pct_change())
        return pd.Series(np.where((corr>0).fillna(False),0.5,1.0),i)
    if nm=="R0169":
        dv=pd.read_csv("data/dvol_btc.csv",parse_dates=["date"]).set_index("date")["close"]
        dv=al(dv,i).shift(1)
        rv=r.rolling(30).std()*np.sqrt(365)
        flag=(rv>dv/100).fillna(False).astype(int)
        run_=flag.groupby((flag==0).cumsum()).cumsum()
        return gm(~(run_>=5),i)
    if nm=="R0170":
        so=px("data/solusdt_binance_1d.csv",i).shift(1)
        return gm((so.pct_change(10)>cb.pct_change(10)).fillna(False),i)
    if nm=="R0171":
        v=pd.read_csv("data/btcusdt_binance_1d.csv",parse_dates=["date"]).set_index("date")["volume"]
        lv=np.log(al(v,i).rolling(20).mean()).shift(1)
        z=(lv-lv.rolling(60).mean())/lv.rolling(60).std()
        return ~(z<-1).fillna(False)  # allow series
    if nm=="R0172":
        lvl=cb.rolling(20).max().shift(1)
        bo=(cb>lvl)
        m=pd.Series(1.0,i); arr=cb.values; L=lvl.values; B=bo.values
        for k in range(len(i)):
            if B[k]:
                for f in range(k+1,min(k+4,len(i))):
                    if arr[f]<L[k]:
                        m.iloc[f+1:f+6]=0.0; break
        return m
    if nm=="R0173":
        d=fred("data/dfii10_fred.csv","DFII10",i).shift(1)
        return gm(~(d>1.5).fillna(False),i)
    if nm=="R0174":
        g=px("data/gold_gcf_yahoo_1d.csv",i).shift(1)
        sg=g.pct_change().rolling(20).std()
        z=(sg-sg.rolling(252).mean())/sg.rolling(252).std()
        return gm(~(z>1.5).fillna(False),i)
    if nm=="R0175":
        f=fund_d(i)
        return pd.Series(np.where((f>0).fillna(False),0.5,1.0),i)
    raise KeyError(nm)

def run(nm,fm=1.0,want_mult=False):
    c=D_()["BTC"].close
    m=mult_for(nm,c)
    if nm=="R0171":
        r,m=turtle_asia(c,m,fm)
    else:
        r,m=tw(c,m,fm)
    return (r,m) if want_mult else r

P={"R0168":DEV33,"R0169":("2021-05-01","2022-12-31"),"R0170":("2020-10-01","2022-12-31"),
"R0171":DEV33,"R0172":DEV33,"R0173":DEV33,"R0174":DEV33,"R0175":("2019-10-15","2022-12-31")}

if __name__=="__main__":
    o={};ps=[];TR=list(TR0);c=D_()["BTC"].close
    assert len(TR)==168,len(TR)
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
    json.dump(o,open("results_b30.json","w"),indent=1,default=float)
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
    ax[0].set_title("B30 R0168–R0171 HOLD"); ax[1].set_title("B30 R0172–R0175 HOLD")
    plt.tight_layout();plt.savefig(CH / "b30_overview.png",dpi=110)
    print("TR0 len",len(TR),"chart ok")
