import json,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
from b1 import met,holm,dsr,sma
from b4 import judge,sim,band
from b5 import r3
from b6 import D_,hyb,w29,vol
from b_common import get_btc,HOLD,DEV33,DEV34,tb,mix34
from b25 import chain,gate_rising,turtle_w,apply_gate_to_w,r0052,attrib
from strat_lib import turtle
from tr_hist import TR0
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)

def r52g(N=7,L=1,off=0.5,cash=True,fm=1.0):
    D=D_();c,f=D["BTC"].close,D["fBTC"]
    g=gate_rising(chain("data/btc_difficulty.csv",L),N)
    mult=pd.Series(np.where(g.reindex(c.index).fillna(False),1.0,off),c.index)
    w=w29(c);ww=w*mult;a=hyb(c,f,ww,fm=fm);x=r3(fm);m=mix34(a,x,0.2,fm)
    if cash:
        y=tb().reindex(m.index).ffill();u=(1-ww.clip(upper=1)).reindex(m.index).fillna(0)
        m=m+u.shift().fillna(0)*y
    return m,mult

def r0034(fm=1.0):
    D=D_();c,f=D["BTC"].close,D["fBTC"];return mix34(hyb(c,f,w29(c),fm=fm),r3(fm),0.2,fm)

def funding_gate(c):
    f=pd.read_csv("data/btcusdt_funding.csv",parse_dates=["dt"]).set_index("dt")["rate"]
    d=f.resample("D").mean().shift(1)
    z=(d-d.rolling(20).mean())/d.rolling(20).std()
    hot=(z>1.5)&(d>0)
    return ~(hot.reindex(c.index).fillna(False).astype(bool))

def gold_gate(c):
    g=pd.read_csv("data/gold_gcf_yahoo_1d.csv",parse_dates=["date"]).set_index("date")["close"]
    g=g.reindex(c.index.union(g.index)).ffill().reindex(c.index).shift(1)
    cb=c.shift(1)
    risk=(g>sma(g,100))&(g.pct_change(20)>cb.pct_change(20))
    return ~(risk.fillna(False).astype(bool))

SPEC={"R0136":dict(N=14),"R0137":dict(N=30),"R0138":dict(off=0.0),"R0139":dict(off=0.25),"R0140":dict(L=2)}
def run(nm,fm=1.0,want_mult=False):
    c=D_()["BTC"].close
    if nm in SPEC: r,m=r52g(fm=fm,**SPEC[nm])
    elif nm=="R0141": r,m=r52g(cash=False,fm=fm)
    elif nm in("R0142","R0143"):
        g=funding_gate(c) if nm=="R0142" else gold_gate(c)
        r,m=apply_gate_to_w(c,turtle_w(c),g,fm)
    return (r,m) if want_mult else r
FD=("2019-10-15","2022-12-31")
P={"R0136":DEV34,"R0137":DEV34,"R0138":DEV34,"R0139":DEV34,"R0140":DEV34,"R0141":DEV34,"R0142":FD,"R0143":DEV33}

if __name__=="__main__":
    o={};ps=[];TR=list(TR0);c=D_()["BTC"].close
    for nm,per in P.items():
        r,b=get_btc(run(nm),per);x=judge(r,b)
        s=float(x["strategy"]["sharpe"]);TR.append(0.0 if s!=s else s);x["deflated"]=dsr(r,list(TR))
        o[nm]={"DEV":x};ps.append(x["p_calmar"][1])
    for nm,h in zip(P,holm(ps)):o[nm]["DEV"]["holm_calmar"]=h
    b52=r0052();b52h=b52.loc[HOLD[0]:HOLD[1]]
    for nm in P:
        r,m=run(nm,want_mult=True);o[nm]["HOLD"]=judge(*get_btc(r,HOLD));o[nm]["HOLD_cost2x"]=met(get_btc(run(nm,2.0),HOLD)[0])
        o[nm]["attrib"]=attrib(r,m,HOLD);o[nm]["corr_R0052"]=float(r.loc[HOLD[0]:HOLD[1]].corr(b52h))
        o[nm]["avg_mult"]=float(m.loc[HOLD[0]:HOLD[1]].mean())
    o["base"]={k:met(get_btc(v,HOLD)[0]) for k,v in {"R0052":b52,"R0131":r52g()[0],"R0034":r0034(),"turtle":turtle(c)}.items()}
    for k in ["R0052","R0131","R0034","turtle"]:
        o["base"][k]["p"]=judge(*get_btc({"R0052":b52,"R0131":r52g()[0],"R0034":r0034(),"turtle":turtle(c)}[k],HOLD))["p_calmar"][1]
    grid=[]
    for L in[1,2]:
        for N in[3,7,14,30]:
            r,m=r52g(N,L);mm=met(r.loc[HOLD[0]:HOLD[1]])
            grid.append(dict(L=L,N=N,calmar=mm["calmar"],sharpe=mm["sharpe"],cagr=mm["cagr"],**attrib(r,m,HOLD)))
    og=[]
    for off in[0,0.25,0.5,0.75,1.0]:
        r,m=r52g(off=off);mm=met(r.loc[HOLD[0]:HOLD[1]]);og.append(dict(off=off,calmar=mm["calmar"],sharpe=mm["sharpe"],cagr=mm["cagr"],mdd=mm["mdd"]))
    ss=[];r131=r52g()[0]
    for d in[-90,-30,0,30,90]:
        st=(pd.Timestamp(HOLD[0])+pd.Timedelta(days=d)).strftime("%Y-%m-%d")
        a=met(r131.loc[st:HOLD[1]]);bb=met(b52.loc[st:HOLD[1]])
        ss.append(dict(shift=d,R0131=a["calmar"],R0052=bb["calmar"],R0131_sh=a["sharpe"],R0052_sh=bb["sharpe"]))
    o["grid"]=grid;o["offgrid"]=og;o["startshift"]=ss
    json.dump(o,open("results_b26.json","w"),indent=1,default=float)
    open("tr_hist.py","w").write("TR0="+repr([float(x) for x in TR])+"\n")
    for nm in P:
        x=o[nm]["HOLD"];s=x["strategy"];d=o[nm]["DEV"]
        print(nm,x["verdict"],"DEV Cal %.2f p %.3f holm %.2f | HOLD CAGR %.3f MDD %.3f Cal %.2f Sh %.2f p %.3f 2x %.2f | off %.2f on %.2f offr %.2f corr %.2f"%(d["strategy"]["calmar"],d["p_calmar"][1],d["holm_calmar"],s["cagr"],s["mdd"],s["calmar"],s["sharpe"],x["p_calmar"][1],o[nm]["HOLD_cost2x"]["calmar"],o[nm]["attrib"]["frac_off"],o[nm]["attrib"]["ret_on"],o[nm]["attrib"]["ret_off"],o[nm]["corr_R0052"]))
    print({k:(round(v["calmar"],2),round(v["sharpe"],2),round(v["p"],3)) for k,v in o["base"].items()})
    print(pd.DataFrame(grid).round(3).to_string());print(pd.DataFrame(og).round(3).to_string());print(pd.DataFrame(ss).round(3).to_string())
    # chart
    fig,ax=plt.subplots(2,2,figsize=(13,9))
    for nm in["R0136","R0137","R0138","R0139","R0140","R0141"]:
        ax[0,0].plot((1+run(nm).loc[HOLD[0]:]).cumprod(),label=nm,lw=1)
    ax[0,0].plot((1+r131.loc[HOLD[0]:]).cumprod(),'k',lw=2,label="R0131");ax[0,0].plot((1+b52h).cumprod(),'k--',label="R0052")
    ax[0,0].set_yscale("log");ax[0,0].legend(fontsize=7);ax[0,0].set_title("Track A HOLD equity")
    gd=pd.DataFrame(grid).pivot(index="L",columns="N",values="calmar");im=ax[0,1].imshow(gd,cmap="RdYlGn")
    for i in range(2):
        for j in range(4):ax[0,1].text(j,i,"%.2f"%gd.iloc[i,j],ha="center")
    ax[0,1].set_xticks(range(4));ax[0,1].set_xticklabels(gd.columns);ax[0,1].set_yticks([0,1]);ax[0,1].set_yticklabels(gd.index)
    ax[0,1].set_title("R0052xdiff HOLD Calmar (N x L), R0052=%.2f"%o["base"]["R0052"]["calmar"])
    od=pd.DataFrame(og);ax[1,0].plot(od.off,od.calmar,'o-',label="Calmar");ax[1,0].plot(od.off,od.sharpe,'s-',label="Sharpe");ax[1,0].legend();ax[1,0].set_title("off multiplier (N=7 L=1)")
    for nm in["R0142","R0143"]:ax[1,1].plot((1+run(nm).loc[HOLD[0]:]).cumprod(),label=nm)
    ax[1,1].plot((1+turtle(c).loc[HOLD[0]:]).cumprod(),'k--',label="turtle");ax[1,1].set_yscale("log");ax[1,1].legend();ax[1,1].set_title("Track B HOLD")
    plt.tight_layout();plt.savefig(CH / "b26_overview.png",dpi=110)
