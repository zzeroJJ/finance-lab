import json,sys,numpy as np,pandas as pd
from xs import *;from common import dsr
def carry_score(P,t,lb):
    F=P["fund"];w=F.loc[:t].iloc[-lb:];cnt=w.notna().sum()
    return (-w.sum()).where(cnt>=max(1,lb//2))  # high score = low funding -> long
def h2(q=0.90,win=7,ref=365,fee=0.0005,fund_mult=1.0):
    d=pd.read_csv("data/btcusdt_binance_1d.csv",parse_dates=["date"],index_col="date").astype(float)
    fr=pd.read_csv("data/btcusdt_funding.csv",parse_dates=["dt"]);fd=fr.groupby(fr.dt.dt.floor("D")).rate.sum().reindex(d.index)
    F=fd.rolling(win).sum();thr=F.rolling(ref,min_periods=180).quantile(q)
    w=pd.Series(np.where(thr.isna(),np.nan,np.where(F>thr,0.0,1.0)),d.index)
    r=d.close.pct_change().fillna(0);wh=w.shift();turn=w.diff().abs().fillna(0)
    cost=(wh*fd.fillna(0));cost=cost.clip(lower=0)*fund_mult+cost.clip(upper=0)
    ret=(wh*r-turn.shift().fillna(0)*fee*fund_mult-cost).loc[wh.dropna().index[0]:]
    perp=(r-fd.fillna(0)).loc[ret.index]  # 1x perp long benchmark
    return ret,wh.loc[ret.index],perp
if __name__=="__main__":
    TR=[0.8422352921768093,1.1415420982333664,0.8284982460659943]
    P=panels();bt=btc_bh();o={}
    r1=backtest(P,carry_score,lookback=7);x=r1.loc[:"2022-12-31"]
    o["H1_DEV"]=judge(x.ret,bt.loc[x.index[0]:x.index[-1]]);o["H1_DEV"]["stats"]=dict(avg_gross=x.gross.mean(),ann_turn=x.turn.sum()/(len(x)/A),ann_fund_pnl=-x.fund.sum()/(len(x)/A),liq=int(x.liq.sum()))
    r2,w2,perp=h2();y=r2.loc[:"2022-12-31"]
    o["H2_DEV"]=judge(y,bt.loc[y.index[0]:y.index[-1]]);o["H2_DEV"]["perp_1x"]=met(perp.loc[:"2022-12-31"]);o["H2_DEV"]["stats"]=dict(in_mkt=float(w2.loc[:"2022-12-31"].mean()),switches=int(w2.loc[:"2022-12-31"].diff().abs().sum()))
    o["holm_H1_H2"]=holm([o["H1_DEV"]["p_sharpe"][1],o["H2_DEV"]["p_sharpe"][1]])
    o["H1_DEV"]["deflated"]=dsr(x.ret,TR+[o["H1_DEV"]["strategy"]["sharpe"]])
    o["H2_DEV"]["deflated"]=dsr(y,TR+[o["H1_DEV"]["strategy"]["sharpe"],o["H2_DEV"]["strategy"]["sharpe"]])
    o["H1_DEV_cost2x"]=met(backtest(P,carry_score,lookback=7,fund_mult=2.0).ret.loc[:"2022-12-31"]);o["H2_DEV_cost2x"]=met(h2(fund_mult=2.0)[0].loc[:"2022-12-31"])
    if "--hold" in sys.argv:
        for h,(rr,extra) in{"H1":(r1.ret,None),"H2":(r2,None)}.items():
            if o[f"{h}_DEV"]["verdict"]!="FAIL":
                z=rr.loc["2023-01-01":];o[f"{h}_HOLD"]=judge(z,bt.loc["2023-01-01":z.index[-1]])
        if "H1_HOLD" in o:z=r1.loc["2023-01-01":];o["H1_HOLD"]["stats"]=dict(avg_gross=z.gross.mean(),ann_turn=z.turn.sum()/(len(z)/A),ann_fund_pnl=-z.fund.sum()/(len(z)/A),liq=int(z.liq.sum()))
        if "H2_HOLD" in o:o["H2_HOLD"]["perp_1x"]=met(perp.loc["2023-01-01":]);o["H2_HOLD"]["stats"]=dict(in_mkt=float(w2.loc["2023-01-01":].mean()))
    r1.to_csv("results_r0004_h1_daily.csv");json.dump(o,open("results_r0004.json","w"),indent=1,default=float)
    R=lambda d:{k:round(v,3) for k,v in d.items() if type(v) in(float,np.float64)}
    for k,v in o.items():
        if isinstance(v,dict) and "verdict" in v:print(k,v["verdict"],"S",R(v["strategy"]),"B",R(v["bh"]),"p",v["p_sharpe"][1],v["p_calmar"][1],v.get("stats"),v.get("deflated"))
        else:print(k,R(v) if isinstance(v,dict) else v)
