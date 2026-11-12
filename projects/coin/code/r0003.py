import json,sys,numpy as np,pandas as pd
from xs import *;from common import dsr
P=panels();C=P["close"];print("symbols",C.shape[1],"range",C.index[0].date(),C.index[-1].date(),"delisted(ended before 2026-10)",int((C.apply(lambda s:s.last_valid_index())<pd.Timestamp("2026-10-01")).sum()))
TRIALS=[0.8422352921768093,1.1415420982333664]
res=backtest(P,mom_score,save_universe="results/r0003_universe.csv");bt=btc_bh()
o={};x=res.loc[:"2022-12-31"];sr=x.ret;o["DEV"]=judge(sr,bt.loc[sr.index[0]:sr.index[-1]])
ew=ew_long(P).loc[sr.index[0]:"2022-12-31"];o["DEV"]["ew_long"]=met(ew)
o["DEV"]["deflated"]=dsr(sr,TRIALS+[o["DEV"]["strategy"]["sharpe"]])
o["DEV"]["stats"]=dict(avg_gross=x.gross.mean(),max_gross=x.gross.max(),avg_net=x.net.mean(),ann_turn=x.turn.sum()/(len(x)/A),ann_fund_pnl=-x.fund.sum()/(len(x)/A),liq=int(x.liq.sum()))
r2=backtest(P,mom_score,fund_mult=2.0);o["DEV_cost2x"]=met(r2.ret.loc[:"2022-12-31"])
if o["DEV"]["verdict"]!="FAIL" and "--hold" in sys.argv:
    y=res.loc["2023-01-01":];o["HOLD"]=judge(y.ret,bt.loc["2023-01-01":y.index[-1]]);o["HOLD"]["ew_long"]=met(ew_long(P).loc["2023-01-01":])
    o["HOLD"]["stats"]=dict(avg_gross=y.gross.mean(),ann_turn=y.turn.sum()/(len(y)/A),ann_fund_pnl=-y.fund.sum()/(len(y)/A),liq=int(y.liq.sum()));o["HOLD_cost2x"]=met(r2.ret.loc["2023-01-01":])
res.to_csv("results_r0003_daily.csv");json.dump(o,open("results_r0003.json","w"),indent=1,default=float)
print(json.dumps(o,indent=1,default=float))
