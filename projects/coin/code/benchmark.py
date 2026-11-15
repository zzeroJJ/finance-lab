"""BTC buy-and-hold benchmark. usage: python benchmark.py CSV LABEL [fee=0.001]"""
import sys,json,numpy as np,pandas as pd,matplotlib
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)
matplotlib.use("Agg");import matplotlib.pyplot as plt
plt.rcParams["font.family"]=["Gothic A1","DejaVu Sans"];plt.rcParams["axes.unicode_minus"]=False
A=365  # crypto trades 365d/yr
def metrics(px,fee=0.001):
    r=px.pct_change().fillna(0);eq=(1-fee)*(1+r).cumprod()
    yrs=(px.index[-1]-px.index[0]).days/365.25
    dd=eq/eq.cummax()-1;trough=dd.idxmin();peak=eq[:trough].idxmax()
    rec=eq[trough:][eq[trough:]>=eq[peak]];rec_d=rec.index[0] if len(rec) else None
    uw=(dd<0).astype(int);runs=uw.groupby((uw==0).cumsum()).sum()
    vol=r[1:].std()*np.sqrt(A);down=np.sqrt((np.minimum(r[1:],0)**2).mean())*np.sqrt(A)
    cagr=eq.iloc[-1]**(1/yrs)-1
    yearly=eq.resample("YE").last().pct_change();yearly.iloc[0]=eq.resample("YE").last().iloc[0]-1
    m=dict(start=str(px.index[0].date()),end=str(px.index[-1].date()),years=round(yrs,2),fee=fee,
      total_return=eq.iloc[-1]-1,cagr=cagr,ann_vol=vol,sharpe=r[1:].mean()*A/vol,sortino=r[1:].mean()*A/down,
      max_dd=dd.min(),mdd_peak=str(peak.date()),mdd_trough=str(trough.date()),mdd_recovery=str(rec_d.date()) if rec_d is not None else "not recovered",
      longest_underwater_days=int(runs.max()),calmar=cagr/abs(dd.min()),
      yearly={str(k.year):round(v,4) for k,v in yearly.items()})
    return m,eq,dd,r,yearly
def charts(lbl,eq,dd,r,yearly,out=CH):
    f,a=plt.subplots(figsize=(11,5));a.plot(eq);a.set_yscale("log");a.set_title(f"{lbl} 바이앤홀드 자산곡선 (로그, 수수료 0.1%)");a.grid(alpha=.3);f.savefig(f"{out}/{lbl}_equity_log.png",dpi=120,bbox_inches="tight")
    f,a=plt.subplots(figsize=(11,4));a.fill_between(dd.index,dd*100,0,color="r",alpha=.5);a.set_title(f"{lbl} 낙폭 (%)");a.grid(alpha=.3);f.savefig(f"{out}/{lbl}_drawdown.png",dpi=120,bbox_inches="tight")
    f,a=plt.subplots(figsize=(10,5));y=yearly*100;a.bar(y.index.year.astype(str),y,color=["g" if v>0 else "r" for v in y]);a.set_title(f"{lbl} 연도별 수익률 (%) (첫/마지막 해는 부분연도)")
    for i,v in enumerate(y):a.text(i,v,f"{v:.0f}%",ha="center",va="bottom" if v>0 else "top")
    f.savefig(f"{out}/{lbl}_yearly.png",dpi=120,bbox_inches="tight")
    f,(a1,a2)=plt.subplots(2,1,figsize=(11,7),sharex=True);(eq.pct_change(A)*100).plot(ax=a1);a1.axhline(0,c="k",lw=.5);a1.set_title("롤링 1년 수익률 (%)")
    (r.rolling(A).std()*np.sqrt(A)*100).plot(ax=a2,c="orange");a2.set_title("롤링 1년 연율화 변동성 (%)");f.suptitle(lbl);f.savefig(f"{out}/{lbl}_rolling_1y.png",dpi=120,bbox_inches="tight")
if __name__=="__main__":
    px=pd.read_csv(sys.argv[1],parse_dates=["date"],index_col="date")["close"].astype(float)
    m,*rest=metrics(px,float(sys.argv[3]) if len(sys.argv)>3 else 0.001);charts(sys.argv[2],*rest)
    print(json.dumps(m,indent=1,default=float));json.dump(m,open(f"{sys.argv[2]}_metrics.json","w"),indent=1,default=float)
