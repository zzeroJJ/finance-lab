import pandas as pd,numpy as np,json,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)
plt.rcParams["font.family"]=["Gothic A1","DejaVu Sans"];plt.rcParams["axes.unicode_minus"]=False
out={}
b=pd.read_csv("data/btcusdt_binance_1d.csv",parse_dates=["date"],index_col="date").astype(float)
c=pd.read_csv("data/btcusd_coinbase_1d.csv",parse_dates=["date"],index_col="date").astype(float)
# 1) cross-check
j=b.close.to_frame("bn").join(c.close.rename("cb"),how="inner");j["diff_pct"]=(j.bn/j.cb-1)*100
out["xcheck"]=dict(overlap=f"{j.index[0].date()}~{j.index[-1].date()}",n=len(j),mean_abs_diff_pct=j.diff_pct.abs().mean(),median_diff_pct=j.diff_pct.median(),
  max_abs=j.diff_pct.abs().max(),max_date=str(j.diff_pct.abs().idxmax().date()),days_gt1pct=int((j.diff_pct.abs()>1).sum()),
  diff_by_year=j.diff_pct.groupby(j.index.year).agg(["mean","max","min"]).round(3).to_dict("index"),
  ret_corr=j.pct_change().corr().iloc[0,1])
ye=j[["bn","cb"]].resample("YE").last()
yr=ye.pct_change().dropna()*100;yr.index=yr.index.year.astype(str);yr["gap_pp"]=yr.bn-yr.cb;out["xcheck"]["yearly_pct"]=yr.round(2).to_dict("index")
for s,col in[(b,"bn"),(c,"cb")]:
    out["xcheck"][f"2025_{col}"]=dict(close_2024_12_31=s.close["2024-12-31"],close_2025_12_31=s.close["2025-12-31"],ret=(s.close["2025-12-31"]/s.close["2024-12-31"]-1)*100)
# 2) intraday worst moves (from 1d hl, from 2017)
d=b.copy();d["pc"]=d.close.shift()
d["dn_open"]=d.low/d.open-1;d["up_open"]=d.high/d.open-1;d["dn_pc"]=d.low/d.pc-1;d["up_pc"]=d.high/d.pc-1
h=pd.read_csv("data/btcusdt_binance_1h.csv",parse_dates=["dt"],index_col="dt").astype(float)
h4=pd.read_csv("data/btcusdt_binance_4h.csv",parse_dates=["dt"],index_col="dt").astype(float)
w=lambda s:dict(val=round(s.min()*100,2),date=str(s.idxmin()))
W=lambda s:dict(val=round(s.max()*100,2),date=str(s.idxmax()))
out["worst"]=dict(day_low_vs_open=w(d.dn_open),day_low_vs_prevclose=w(d.dn_pc),day_high_vs_open=W(d.up_open),day_high_vs_prevclose=W(d.up_pc),
  h1_low_vs_open=w(h.low/h.open-1),h4_low_vs_open=w(h4.low/h4.open-1),h1_high_vs_open=W(h.high/h.open-1),h4_high_vs_open=W(h4.high/h4.open-1),
  close_to_close_worst_day=w(d.close.pct_change()),close_to_close_best_day=W(d.close.pct_change()))
out["worst"]["quantiles_day_low_vs_prevclose_pct"]={q:round(d.dn_pc.quantile(q)*100,2) for q in[.001,.01,.05]}
# liquidation: threshold adverse move = 1/L - 0.005
Ls=[1,2,3,5,10];liq={}
hi=d.high.values;lo=d.low.values;op=d.open.values;n=len(d)
for L in Ls:
    th=1/L-0.005
    r={"threshold_pct":round(th*100,2)}
    r["long_1d_from_open_days"]=int((d.dn_open<=-th).sum());r["short_1d_from_open_days"]=int((d.up_open>=th).sum())
    for H in[7,30,90,365]:  # entry at each day open, hold H days: liquidated?
        ll=[];ss=[]
        for i in range(0,n-H):
            e=op[i];ll.append(lo[i:i+H].min()<=e*(1-th));ss.append(hi[i:i+H].max()>=e*(1+th))
        r[f"long_hold{H}d_liq_pct"]=round(np.mean(ll)*100,1);r[f"short_hold{H}d_liq_pct"]=round(np.mean(ss)*100,1)
    liq[L]=r
out["liquidation"]=liq
# leveraged B&H daily rebalance, funding 10%/yr on notional, 5bp on rebalance turnover; intraday wipe if low/prevclose <= -th
ret=d.close.pct_change().fillna(0).values;dnpc=d.dn_pc.fillna(0).values;upc=d.up_pc.fillna(0).values
eqs={};lev={}
for L in[1,2,3,5,-1,-2,-3]:
    a=abs(L);th=1/a-0.005;e=1.0;curve=[];dead=None
    for i in range(n):
        if e>0:
            adverse=dnpc[i] if L>0 else -upc[i]
            if a>1 and adverse<=-th: e=0;dead=str(d.index[i].date())
            else:
                g=L*ret[i]-a*0.10/365*(1 if L>0 else 0)  # short receives ~0 funding (conservative: assume 0)
                # rebalance turnover: post-move exposure drift
                drift=abs(L*(1+ret[i])/(1+g)-L) if 1+g>0 else 0
                e*=(1+g);e*=1-0.0005*drift if a!=1 else 1
        curve.append(e)
    s=pd.Series(curve,d.index);eqs[L]=s;yrs=(s.index[-1]-s.index[0]).days/365.25
    dd=(s/s.cummax()-1)
    lev[L]=dict(final_multiple=round(s.iloc[-1],3),cagr=round((s.iloc[-1]**(1/yrs)-1)*100,2) if s.iloc[-1]>0 else -100,mdd=round(dd.min()*100,2),liquidated_on=dead)
out["lev_bh"]=lev
json.dump(out,open("leverage_results.json","w"),indent=1,default=float);print(json.dumps(out,indent=1,default=float))
# charts
f,a=plt.subplots(figsize=(11,5))
for L in[1,2,3,5]:a.plot(eqs[L].clip(lower=1e-3),label=f"{L}x 롱")
a.set_yscale("log");a.legend();a.grid(alpha=.3);a.set_title("BTCUSDT 레버리지 바이앤홀드 (일일 리밸런싱, 펀딩 10%/년, 5bp, 장중 청산 반영)");f.savefig(CH / "lev_bh_equity_log.png",dpi=120,bbox_inches="tight")
f,a=plt.subplots(figsize=(11,5));x=np.arange(len(Ls))
for k,(H,lab) in enumerate([(7,"7일"),(30,"30일"),(90,"90일"),(365,"1년")]):
    a.bar(x+k*0.2-0.3,[liq[L][f"long_hold{H}d_liq_pct"] for L in Ls],0.2,label=f"롱 보유 {lab}")
a.set_xticks(x,[f"{L}x" for L in Ls]);a.set_ylabel("청산 발생 비율 (%)");a.legend();a.set_title("보유기간별 롱 청산 확률 (매일 시가 진입 기준, 2017-08~)");a.grid(alpha=.3,axis="y");f.savefig(CH / "liq_prob_long.png",dpi=120,bbox_inches="tight")
f,a=plt.subplots(figsize=(11,5))
for k,(H,lab) in enumerate([(7,"7일"),(30,"30일"),(90,"90일"),(365,"1년")]):
    a.bar(x+k*0.2-0.3,[liq[L][f"short_hold{H}d_liq_pct"] for L in Ls],0.2,label=f"숏 보유 {lab}")
a.set_xticks(x,[f"{L}x" for L in Ls]);a.set_ylabel("청산 발생 비율 (%)");a.legend();a.set_title("보유기간별 숏 청산 확률 (매일 시가 진입 기준, 2017-08~)");a.grid(alpha=.3,axis="y");f.savefig(CH / "liq_prob_short.png",dpi=120,bbox_inches="tight")
f,a=plt.subplots(figsize=(11,5));a.hist(d.dn_pc.dropna()*100,bins=120,color="r",alpha=.6,label="저가/전일종가")
a.hist(d.up_pc.dropna()*100,bins=120,color="g",alpha=.6,label="고가/전일종가")
for L in[2,3,5]:a.axvline(-(100/L-.5),ls="--",c="k");a.axvline(100/L-.5,ls="--",c="k");a.text(-(100/L-.5),5,f"{L}x",rotation=90)
a.set_yscale("log");a.legend();a.set_title("일중 최대 역행폭 분포 vs 청산선 (BTCUSDT 일봉)");f.savefig(CH / "intraday_moves_hist.png",dpi=120,bbox_inches="tight")
f,a=plt.subplots(figsize=(11,4));a.plot(j.diff_pct);a.set_title("Binance BTCUSDT vs Coinbase BTC-USD 일종가 차이 (%)");a.grid(alpha=.3);f.savefig(CH / "xcheck_binance_coinbase.png",dpi=120,bbox_inches="tight")
