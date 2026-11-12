import sys,json,numpy as np,pandas as pd
from r0001 import *;from common import dsr
TRIALS_DEV_SR=[0.8422352921768093]  # R0001 DEV
d=load()
def ev(res,per,dd=d):
    s,e=per;x=res.loc[s:e];first=x.index[x.wh!=0][0] if per==DEV else x.index[0]
    sr=x.ret.loc[first:];br=bh(dd).loc[first:e];ms,mb=met(sr),met(br,0.001)
    p1=boot(sr,br,sh);p2=boot(sr,br,cal);h=holm([p1[1],p2[1]])
    ok=ms["sharpe"]>mb["sharpe"] and (ms["mdd"]>mb["mdd"] or ms["calmar"]>mb["calmar"])
    v="FAIL" if not ok else ("WATCH(오염; PASS 조건 충족)" if p1[1]<0.10 else "WATCH(오염, 미확정)")
    return dict(strategy=ms,bh=mb,p_sharpe=p1,p_calmar=p2,holm=h,verdict=v,liq=int(x.liq.sum()),avg_lev=float(x.wh.loc[first:].mean()),max_lev=float(x.wh.max()),in_mkt=float((x.wh.loc[first:]>0).mean()),turnover=float(x.turn.loc[first:].sum()/(len(sr)/A))),sr
res=run(d,long_only=True);o={};o["DEV"],srd=ev(res,DEV)
o["DEV"]["deflated"]=dsr(srd,TRIALS_DEV_SR+[o["DEV"]["strategy"]["sharpe"]])
r2=run(d,long_only=True,fund_mult=2.0);o["DEV_cost2x"]=met(r2.loc[o["DEV"]["strategy"]["start"]:DEV[1]].ret)
if o["DEV"]["verdict"]!="FAIL":
    o["HOLD"],srh=ev(res,HOLD);o["HOLD_cost2x"]=met(r2.loc[HOLD[0]:].ret)
res.to_csv("results_r0002_daily.csv");json.dump(o,open("results_r0002.json","w"),indent=1,default=float)
for k in["DEV","HOLD"]:
    if k in o:print(k,o[k]["verdict"],{a:round(b,4) for a,b in o[k]["strategy"].items() if isinstance(b,float)},"BH",{a:round(b,4) for a,b in o[k]["bh"].items() if isinstance(b,float)},"p",o[k]["p_sharpe"],o[k]["p_calmar"],o[k]["holm"],"liq",o[k]["liq"],"lev",round(o[k]["avg_lev"],2),round(o[k]["max_lev"],2),"inmkt",round(o[k]["in_mkt"],2),"turn",round(o[k]["turnover"],1))
print(o["DEV"]["deflated"],o["DEV_cost2x"]["sharpe"],o.get("HOLD_cost2x",{}).get("sharpe"))
