import numpy as np,pandas as pd
from b_common import *
from tr_hist import TR0
def basis(c,f,w,fm=1.0):
    w=w.clip(upper=1).fillna(0);wh=w.shift().fillna(0);fr=f.where(f.notna(),0.10/A)
    # long spot short perp: earn funding when funding>0 on short; PnL ≈ funding - costs (price cancels)
    fund=wh*fr  # short perp receives when fr>0
    cost=(w.diff().abs()*0.001*fm+w.diff().abs()*0.0005*fm).shift().fillna(0)
    return fund-cost
def rot(fm=1.0):
    b,e=spot("btc"),spot("eth");rs=e.pct_change(20)-b.pct_change(20)
    rb=sim(b,w29(b),fee=0.001*fm);re=sim(e,w29(e),fee=0.001*fm)
    i=rb.index.intersection(re.index);ch=(rs.reindex(i)>0).astype(float);sw=ch.diff().abs().fillna(0)
    return ch*re.loc[i]+(1-ch)*rb.loc[i]-sw*0.001*fm
def w55(c,dv,z=1.0):
    w=w29(c);zs=(dv-dv.rolling(90).mean())/dv.rolling(90).std();return w.where(~(zs.shift(1)>z),w.clip(upper=1.0))
def run(nm,fm=1.0,**kw):
    D=D_();c=D["BTC"].close;f=D["fBTC"];w=w29(c)
    if nm=="R0052":
        a=hyb(c,f,w,fm=fm);x=r3(fm);m=mix34(a,x,0.2,fm);ww=w.reindex(m.index).fillna(0)
        y=tb().reindex(m.index).ffill();return m+(1-ww.clip(upper=1)).shift().fillna(0)*y
    if nm=="R0053":return basis(c,f,w,fm)
    if nm=="R0054":return rot(fm)
    if nm=="R0055":return hyb(c,f,w55(c,dvol().reindex(c.index).ffill(),kw.get("z",1.0)),fm=fm)
    if nm=="R0056":return cash(hyb(c,f,w,fm=fm),w,c)
P={"R0052":DEV34,"R0053":DEV33,"R0054":("2018-03-05","2022-12-31"),"R0055":DEV21,"R0056":DEV33}
if __name__=="__main__":
    o,TR=run_batch(P,run,TR0,"results_b12.json");open("tr_hist.py","w").write("TR0="+repr(TR)+"\n")
