import sys,json,numpy as np,pandas as pd
from b1 import load_all,judge_c002,sma,met,holm,dsr,A
from b3 import bstamp,volon,r_r0014
DEV=("2013-01-01","2022-12-31");HOLD=("2023-01-01","2026-11-04");DEV20=("2020-04-13","2022-12-31")
TR=[0.842,1.142,0.828,1.087,0.630,0.392,0.367,0.665,1.34,0.70,1.04,0.59,0.90,0.69,1.08,1.84]
HALV=pd.to_datetime(["2012-11-28","2016-07-09","2020-05-11","2024-04-20"])
def judge(sr,br):
    x=judge_c002(sr,br);c=x["checks"];ok=c["calmar_gt"] and c["mdd_le_70pct"] and c["cagr_ge_60pct"]
    x["verdict"]="FAIL" if not ok else ("PASS-candidate" if x["p_calmar"][1]<0.20 else "WATCH");return x
def ens(c,ns=(130,140,150,160,170)):
    m=[(c>sma(c,n)).astype(float).where(sma(c,n).notna()) for n in ns];return sum(m)/len(m)
def vol(c):return np.log(c).diff().rolling(30).std()*np.sqrt(A)
def band(w,th=0.2):
    o=w.copy();cur=np.nan
    for i,v in enumerate(w.values):
        if np.isnan(v):o.iloc[i]=np.nan;continue
        if np.isnan(cur) or abs(v-cur)>=th or (v==0 and cur!=0):cur=v
        o.iloc[i]=cur
    return o
def w16(c,ns=(130,140,150,160,170),q=0.90):
    vo,thr=volon(c,q);w=ens(c,ns)*vo.astype(float);w[thr.isna()]=np.nan;return band(w)
def w17(c,tv=0.5,cap=1.5):return band((tv/vol(c)).clip(upper=cap))
def w18(c,tv=0.5,cap=1.5):return band(((tv/vol(c)).clip(upper=cap))*ens(c))
def w19(c,pre=180,hold=540):
    w=pd.Series(0.0,c.index)
    for h in HALV:w[(c.index>=h-pd.Timedelta(days=pre))&(c.index<=h+pd.Timedelta(days=hold))]=1.0
    return w
def sim(c,w,fee=0.001,borrow=0.10):
    wh=w.shift();r=c.pct_change().fillna(0)
    return wh.fillna(0)*r-w.diff().abs().shift().fillna(0)*fee-(wh.fillna(0)-1).clip(lower=0)*borrow/A
_R3=None
def r20(wl=0.5,fee_mult=1.0):
    global _R3
    from xs import panels,backtest,mom_score
    if _R3 is None or fee_mult!=1.0:
        x=backtest(panels(),mom_score,fund_mult=fee_mult).ret
        if fee_mult==1.0:_R3=x
    else:x=_R3
    D=load_all();a=r_r0014(D,fee_mult=fee_mult)[0];i=x.index.intersection(a.index)
    return wl*a.loc[i]+(1-wl)*x.loc[i]-0.0005*fee_mult*0.02,D["BTC"].close
F={"R0016":w16,"R0017":w17,"R0018":w18,"R0019":w19}
def get(nm,per,fee_mult=1.0,**kw):
    if nm=="R0020":r,c=r20(fee_mult=fee_mult,**kw)
    else:
        c=bstamp().close;w=F[nm](c,**kw);assert not w.loc[per[0]:per[1]].isna().any(),"warmup "+nm;r=sim(c,w,fee=0.001*fee_mult)
    r=r.loc[per[0]:per[1]];b=c.pct_change().fillna(0).reindex(r.index);assert b.notna().all() and len(b)==len(r);return r,b
N=["R0016","R0017","R0018","R0019","R0020"]
if __name__=="__main__":
    o={}
    for nm in N:
        per=DEV20 if nm=="R0020" else DEV;r,b=get(nm,per);x=judge(r,b);TR.append(x["strategy"]["sharpe"]);x["deflated"]=dsr(r,list(TR));o[nm]={"DEV":x,"DEV_cost2x":met(get(nm,per,fee_mult=2.0)[0])}
    h=holm([o[n]["DEV"]["p_calmar"][1] for n in N])
    for i,n in enumerate(N):o[n]["DEV"]["holm_calmar"]=h[i]
    for nm in N:
        if o[nm]["DEV"]["verdict"]!="FAIL":r,b=get(nm,HOLD);o[nm]["HOLD"]=judge(r,b);o[nm]["HOLD_cost2x"]=met(get(nm,HOLD,fee_mult=2.0)[0])
    json.dump(o,open("results_b4.json","w"),indent=1,default=float)
    for n,v in o.items():
        for p,x in v.items():
            if "strategy" in x:s,b=x["strategy"],x["bh"];print(n,p,x["verdict"],s["start"],s["end"],"CAGR %.3f/%.3f MDD %.3f/%.3f Cal %.3f/%.3f Sh %.2f/%.2f pCal %.3f"%(s["cagr"],b["cagr"],s["mdd"],b["mdd"],s["calmar"],b["calmar"],s["sharpe"],b["sharpe"],x["p_calmar"][1]),"holm",round(x.get("holm_calmar",-1),3),"dsr",round(x.get("deflated",{}).get("dsr",-1),2))
            else:print(n,p,"CAGR %.3f MDD %.3f Cal %.3f"%(x["cagr"],x["mdd"],x["calmar"]))
