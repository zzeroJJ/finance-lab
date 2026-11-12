"""Strategy library R0057+ for broad exploration."""
import numpy as np,pandas as pd
from b1 import A,sma
from b4 import sim,ens,band
from b5 import r3
from b6 import D_,hyb,w29,vol
from b_common import tb,cash,spot,dvol,stable,mix34,HOLD,DEV33,DEV34,DEV21,DEV45
from xs import panels,backtest,mom_score

def w_band_th(c,th=0.4):
    return band(sum((tv/vol(c,L)).clip(upper=1.5) for L in(20,30,60) for tv in(.4,.5,.6))/9*ens(c),th=th)

def fund_carry_xs(fm=1.0):
    """Long low-funding short high-funding, weekly."""
    return backtest(panels(), lambda P,t,lb: -P["fund"].rolling(7,min_periods=3).mean().loc[t], lookback=7, fund_mult=fm, vt=0.3).ret

def mr5(c,n=5,th=-0.08):
    """Short-horizon mean reversion sleeve on top of R0029 when 5d ret < th and above SMA100."""
    base=w29(c);r=c.pct_change(n);on=(r<th)&(c>sma(c,100))
    sl=((0.5/vol(c,30)).clip(upper=1)*0.4).where(on,0)
    return (base+sl).clip(upper=1.5)

def pairs(fm=1.0):
    """Long SOL short BTC equal notional when SOL/BTC 20d mom >0, else reverse; overlay 0.5 gross."""
    b,s=spot("btc"),spot("sol");ratio=s/b;mom=ratio.pct_change(20)
    rb=b.pct_change().fillna(0);rs=s.pct_change().fillna(0)
    i=rb.index.intersection(rs.index).intersection(mom.dropna().index)
    sign=np.sign(mom.reindex(i).fillna(0)).replace(0,1).shift(1).fillna(0)  # no look-ahead
    ret=0.5*sign*(rs.loc[i]-rb.loc[i])
    turn=sign.diff().abs().fillna(0)*0.5
    return ret-turn.shift().fillna(0)*0.001*fm

def season_month(c,f):
    """Risk-on Oct-Apr (crypto winter May-Sep half size)."""
    w=w29(c);m=c.index.month;mult=pd.Series(np.where(m.isin([5,6,7,8,9]),0.5,1.0),c.index)
    return hyb(c,f,w*mult)

def donchian(c,n=20,fm=1.0):
    hi=c.rolling(n).max().shift(1);lo=c.rolling(n).min().shift(1)
    pos=pd.Series(np.nan,c.index);pos[c>hi]=1.0;pos[c<lo]=0.0;pos=pos.ffill().fillna(0)
    w=band((0.5/vol(c,30)).clip(upper=1.5)*pos)
    return sim(c,w,fee=0.001*fm)

def vol_switch(c,f,fm=1.0):
    """High vol (>80pct) use mean-rev sleeve weight, else R0029."""
    v=vol(c,30);pc=v.rolling(365,min_periods=180).rank(pct=True).shift(1)
    base=w29(c);r5=c.pct_change(5);mr=((0.5/vol(c,30)).clip(upper=1)*0.5).where((r5<-0.05)&(c>sma(c,100)),0)
    w=base.where(pc<=0.8,(base*0.5+mr).clip(upper=1.2))
    return hyb(c,f,w,fm=fm)

def stable_flow(c,f,fm=1.0):
    s=stable().reindex(c.index).ffill();chg=s.pct_change(14);w=w29(c)
    # grow stables → risk on (allow lev); shrink → cap 0.5
    w=w.where(chg.shift(1)>=-0.01,w.clip(upper=0.5))
    return hyb(c,f,w,fm=fm)

def vol_surge(c,fm=1.0):
    """Volume surge breakout: close>20d high and vol>2x 20d avg vol → enter R0029-like."""
    v=pd.read_csv("data/btcusdt_binance_1d.csv",parse_dates=["date"],index_col="date").volume.astype(float).reindex(c.index).ffill()
    on=(c>c.rolling(20).max().shift(1))&(v>2*v.rolling(20).mean().shift(1))
    pos=on.astype(float);pos=pos.where(c>sma(c,50),0).replace(0,np.nan).ffill(limit=10).fillna(0)
    w=band((0.5/vol(c,30)).clip(upper=1.5)*pos)
    return sim(c,w,fee=0.001*fm)

def rsi_mr(c,fm=1.0):
    d=c.diff();up=d.clip(lower=0).rolling(14).mean();dn=(-d.clip(upper=0)).rolling(14).mean();rsi=100-100/(1+up/dn.replace(0,np.nan))
    on=(rsi.shift(1)<30)&(c>sma(c,200));w=((0.5/vol(c,30)).clip(upper=1.0)).where(on,0)
    # also hold trend R0029 when rsi not oversold
    w=w.where(w>0,w29(c)*0.5)
    return sim(c,band(w),fee=0.001*fm)

def dual_confirm(c,f,fm=1.0):
    """BTC R0029 only when ETH also above its SMA150."""
    e=D_()["ETH"].close.reindex(c.index).ffill();w=w29(c);w=w.where(e>sma(e,150),w.clip(upper=0.5))
    return hyb(c,f,w,fm=fm)

def fund_trend(c,f,fm=1.0):
    """R0029 but shrink when 7d funding ann > 20% AND price below SMA50 (crowded long)."""
    w=w29(c);fa=f.rolling(7,min_periods=1).mean()*A;bad=(fa.shift(1)>0.20)&(c<sma(c,50))
    return hyb(c,f,w.where(~bad,w*0.5),fm=fm)

def risk_parity(fm=1.0):
    b,e=spot("btc"),spot("eth");vb=vol(b,30);ve=vol(e,30)
    wb=(1/vb)/(1/vb+1/ve);we=1-wb
    rb=sim(b,band(wb*1.0*ens(b)),fee=0.001*fm);re=sim(e,band(we*ens(e)),fee=0.001*fm)
    i=rb.dropna().index.intersection(re.dropna().index)
    return 0.5*(rb.loc[i]+re.loc[i])  # after individual sim already sized; simplify equal blend of two trend books

def neg_fund_lev(c,f,fm=1.0):
    """Allow leverage (w>1) only when funding negative (shorts pay longs)."""
    w=w29(c);fa=f.fillna(0.10/A);w=w.where(fa.shift(1)<0,w.clip(upper=1.0))
    return hyb(c,f,w,fm=fm)

def sma50200(c,fm=1.0):
    on=(sma(c,50)>sma(c,200)).astype(float);w=band((0.5/vol(c,30)).clip(upper=1.5)*on.where(sma(c,200).notna()))
    return sim(c,w,fee=0.001*fm)

def bbands(c,fm=1.0):
    m=c.rolling(20).mean();sd=c.rolling(20).std();z=(c-m)/sd
    # fade: buy z<-2 if above SMA200, exit z>0
    pos=pd.Series(np.nan,c.index);pos[(z.shift(1)<-2)&(c>sma(c,200))]=1.0;pos[z.shift(1)>0]=0.0
    pos=pos.ffill().fillna(0);w=band((0.5/vol(c,30)).clip(upper=1)*pos)
    return sim(c,w,fee=0.001*fm)

def band04(c,f,fm=1.0):return hyb(c,f,w_band_th(c,0.4),fm=fm)
def no_lev(c,f,fm=1.0):return hyb(c,f,w29(c).clip(upper=1.0),fm=fm)

def dd_throttle(c,f,fm=1.0):
    r=hyb(c,f,w29(c),fm=fm);eq=(1+r).cumprod();dd=eq/eq.cummax()-1
    # scale future weights - approximate by scaling returns after DD (imperfect but pre-declared)
    scale=pd.Series(np.where(dd.shift(1)<-0.15,0.5,1.0),r.index)
    # rebuild with scaled weights
    w=w29(c)*scale.reindex(c.index).fillna(1);return hyb(c,f,w,fm=fm)

def vol_only(c,f,fm=1.0):
    w=band(sum((tv/vol(c,L)).clip(upper=1.5) for L in(20,30,60) for tv in(.4,.5,.6))/9)
    return hyb(c,f,w,fm=fm)

def sma_only(c,f,fm=1.0):return hyb(c,f,band(ens(c)*1.0),fm=fm)

def basket4(fm=1.0):
    R=[]
    for k in["btc","eth","sol","avax"]:
        c=spot(k);s=c.index[0]+pd.Timedelta(days=200);R.append(sim(c,w29(c),fee=0.001*fm).loc[s:].rename(k))
    R=pd.concat(R,axis=1);n=R.notna().sum(1);return R.fillna(0).sum(1)/n-0.001*fm*0.02

def inv_vol_bask(fm=1.0):
    cs={k:spot(k) for k in["btc","eth","sol"]}
    vs={k:1/vol(cs[k],30) for k in cs};V=pd.DataFrame(vs);W=V.div(V.sum(1),axis=0)
    rets=pd.DataFrame({k:cs[k].pct_change() for k in cs})
    # apply R0029 filter per asset as binary
    on=pd.DataFrame({k:(cs[k]>sma(cs[k],150)).astype(float) for k in cs})
    W2=(W*on).div((W*on).sum(1).replace(0,np.nan),axis=0).fillna(0)
    r=(W2.shift().fillna(0)*rets.fillna(0)).sum(1)
    turn=W2.diff().abs().sum(1).fillna(0)
    return r-turn.shift().fillna(0)*0.001*fm

def mom_crash(c,f,fm=1.0):
    """Skip risk after 3 consecutive down months."""
    m=(1+c.pct_change()).resample("ME").prod()-1
    bad=(m<0)&(m.shift(1)<0)&(m.shift(2)<0)
    bad_d=bad.reindex(c.index,method="ffill").fillna(False)
    bad=bad_d.shift(1).fillna(False).astype(bool); w=w29(c).where(~bad,0.3)
    return hyb(c,f,w,fm=fm)

def stable_dom(c,f,fm=1.0):
    """When stablecoin mcap 30d growth high, risk on."""
    s=stable().reindex(c.index).ffill();g=s.pct_change(30);w=w29(c)
    w=w.where(g.shift(1)>0.02,w*0.7)
    return hyb(c,f,w,fm=fm)

def btc_vs_altsam(c,f,fm=1.0):
    """If BTC 20d > equal-weight ETH+SOL 20d, overweight BTC R0029 else 0.5."""
    e,s=spot("eth"),spot("sol");alt=0.5*(e.pct_change(20)+s.pct_change(20).reindex(e.index).fillna(0))
    bt=c.pct_change(20);w=w29(c);w=w.where(bt.shift(1)>=alt.reindex(c.index).shift(1),w.clip(upper=0.7))
    return hyb(c,f,w,fm=fm)

def gap_fade(c,fm=1.0):
    o=D_()["BTC"].open.reindex(c.index).ffill();gap=(o/c.shift()-1).fillna(0)
    pos=pd.Series(0.0,c.index);pos[gap<-0.03]=1.0
    # signal at close of gap day already happens; apply next day via sim's shift in weights
    pos=pos.replace(0,np.nan).ffill(limit=3).fillna(0)
    w=band(((0.4/vol(c,30)).clip(upper=1)*pos).replace(0,np.nan))
    w=w.fillna(0); 
    if w.sum()==0: w[:]=0.0
    return sim(c,w,fee=0.001*fm)

def breakout20(c,fm=1.0):
    hi=c.rolling(20).max().shift(1);on=(c>hi).astype(float);on=on.where(c>sma(c,100),0)
    w=band((0.5/vol(c,30)).clip(upper=1.5)*on.replace(0,np.nan).ffill(limit=15).fillna(0))
    return sim(c,w,fee=0.001*fm)

def turtle(c,fm=1.0):
    hi=c.rolling(20).max().shift(1);exit_=c.rolling(10).min().shift(1)
    pos=pd.Series(np.nan,c.index);pos[c>hi]=1.0;pos[c<exit_]=0.0;pos=pos.ffill().fillna(0)
    w=band((0.5/vol(c,30)).clip(upper=1.5)*pos)
    return sim(c,w,fee=0.001*fm)

def carry_trend_blend(c,f,fm=1.0):
    from b12 import basis
    t=hyb(c,f,w29(c),fm=fm);ca=basis(c,f,w29(c),fm)
    i=t.index.intersection(ca.index);return 0.7*t.loc[i]+0.3*ca.loc[i]

def meta_avg(fm=1.0):
    D=D_();c=D["BTC"].close;f=D["fBTC"];w=w29(c)
    a=cash(hyb(c,f,w,fm=fm),w,c)
    x=r3(fm);m=mix34(hyb(c,f,w,fm=fm),x,0.2,fm);ww=w.reindex(m.index).fillna(0)
    y=tb().reindex(m.index).ffill();b=m+(1-ww.clip(upper=1)).shift().fillna(0)*y
    i=a.index.intersection(b.index);return 0.5*a.loc[i]+0.5*b.loc[i]

def cond_r3(fm=1.0):
    """R0003 sleeve only when R0029 weight < 0.5, else pure R0029."""
    D=D_();c=D["BTC"].close;f=D["fBTC"];w=w29(c)
    a=hyb(c,f,w,fm=fm);x=r3(fm);i=a.index.intersection(x.index)
    s=pd.Series(np.where(w.reindex(i).shift().fillna(0)<0.5,0.3,0.0),i)
    return (1-s)*a.loc[i]+s*x.loc[i]-0.0005*fm*0.02

def dvol_fade(c,f,fm=1.0):
    """When DVOL z>1.5, cut to 0.5 (vol scare)."""
    dv=dvol().reindex(c.index).ffill();z=(dv-dv.rolling(90).mean())/dv.rolling(90).std()
    w=w29(c).where(~(z.shift(1)>1.5),w29(c)*0.5)
    return hyb(c,f,w,fm=fm)

def sol_only(fm=1.0):
    c=spot("sol");s=c.index[0]+pd.Timedelta(days=200);return sim(c,w29(c),fee=0.001*fm).loc[s:]

def low_vol_lev(c,f,fm=1.0):
    v=vol(c,30);pc=v.rolling(365,min_periods=180).rank(pct=True).shift(1)
    w=w29(c);w=w.where(pc<0.3,w.clip(upper=1.0))  # only leverage in low vol
    # when low vol, allow up to 1.5 already in w29; when not, cap 1
    return hyb(c,f,w,fm=fm)

def stretch_fade(c,fm=1.0):
    """Fade when price > 2 sigma above SMA100."""
    m=sma(c,100);sd=c.rolling(100).std();z=(c-m)/sd
    pos=pd.Series(1.0,c.index);pos[z.shift(1)>2]=0.0;pos[z.shift(1)<0]=1.0
    # combine with trend
    pos=pos.where(c>sma(c,200),0);w=band((0.5/vol(c,30)).clip(upper=1.2)*pos)
    return sim(c,w,fee=0.001*fm)

def multifactor(c,f,fm=1.0):
    """Score: mom20 + (-vol z) + (-funding z), map to weight."""
    mom=c.pct_change(20);vz=(vol(c,30)-vol(c,30).rolling(90).mean())/vol(c,30).rolling(90).std()
    fz=(f.fillna(0)-f.fillna(0).rolling(90).mean())/f.fillna(0).rolling(90).std().replace(0,np.nan)
    sc=mom.rank(pct=True)-vz.rank(pct=True)*0.5-fz.reindex(c.index).rank(pct=True)*0.3
    w=band((sc.clip(0,1)*1.5).where(c>sma(c,100),0))
    return hyb(c,f,w.fillna(0),fm=fm)

def ensemble_best(fm=1.0):
    """Equal weight R0029+cash, R0034+cash — snooping caveat in prereg."""
    return meta_avg(fm)

def xs_value(fm=1.0):
    """Long low-vol names among top liq (anti-mom value)."""
    return backtest(panels(), lambda P,t,lb: -P["close"].pct_change(30).rolling(1).mean().loc[t]*0 - (np.log(P["close"]).diff().rolling(30).std().loc[t]), lookback=30, fund_mult=fm, legs="long").ret

def weekly_sma(c,f,fm=1.0):
    """Daily R0029 gated by weekly SMA30 (≈150d)."""
    w=w29(c);wk=c.resample("W-SUN").last();ws=sma(wk,30);gate=(wk>ws).reindex(c.index,method="ffill")
    return hyb(c,f,w.where(gate.fillna(False),0.0),fm=fm)

def corr_reg(c,f,fm=1.0):
    e=D_()["ETH"].close.reindex(c.index).ffill()
    corr=c.pct_change().rolling(60).corr(e.pct_change())
    w=w29(c).where(corr.shift(1)<0.85,w29(c)*0.7)
    return hyb(c,f,w,fm=fm)
