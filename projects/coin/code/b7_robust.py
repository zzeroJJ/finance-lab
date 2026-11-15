import json,pandas as pd,numpy as np,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
plt.rcParams["font.family"]=["Gothic A1","DejaVu Sans"];plt.rcParams["axes.unicode_minus"]=False
from b7 import *
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)
rows=[]
def rec(nm,tag,r,b):
    m,mb=met(r),met(b,0.001);rows.append(dict(strat=nm,var=tag,cagr=m["cagr"],mdd=m["mdd"],calmar=m["calmar"],bh_cagr=mb["cagr"],bh_calmar=mb["calmar"],mdd_ratio=m["mdd"]/mb["mdd"],struct_ok=bool(m["calmar"]>mb["calmar"] and abs(m["mdd"])<=0.7*abs(mb["mdd"]) and m["cagr"]>=(0.6*mb["cagr"] if mb["cagr"]>0 else mb["cagr"]))))
rec("R0030","비용2배",*get("R0030",DEV30,2.0))
for nmA,a in[("BTC+ETH",["BTC","ETH"]),("알트만",[k for k in FILES if k not in("BTC","ETH")])]:r,b=basket(a);rec("R0030",nmA,r.loc[DEV30[0]:DEV30[1]].dropna(),b.loc[DEV30[0]:DEV30[1]].dropna())
for th in[60,70,80,100]:
    for m in[0,.5]:rec("R0031",f"DVOL>{th}→×{m}",*get("R0031",DEV31,th=th,mult=m))
rec("R0032","비용2배",*get("R0032",DEV32,2.0))
for cap in[1.75,2.5]:rec("R0032",f"cap{cap}",*get("R0032",DEV32,cap=cap))
g=pd.DataFrame(rows);g.to_csv("results_b7_grid.csv",index=False);print(g.round(3).to_string());json.dump(g.to_dict("records"),open("results_b7_robust.json","w"),indent=1,default=float)
# regime diagnostics (analysis only)
D=D_();c=D["BTC"].close;r=run("R0029").loc["2018-02-15":"2026-11-03"];b=c.pct_change().fillna(0).reindex(r.index)
yr=pd.DataFrame({"R0029":(1+r).groupby(r.index.year).prod()-1,"BTC B&H":(1+b).groupby(b.index.year).prod()-1})
ret90=(c/c.shift(90)-1).shift(1).reindex(r.index);reg=pd.cut(ret90,[-9,-.2,.2,99],labels=["하락(<-20%)","횡보","상승(>+20%)"])
v=np.log(c).diff().rolling(30).std().shift(1).reindex(r.index);vr=pd.qcut(v,3,labels=["저변동","중변동","고변동"])
def tab(g):return pd.DataFrame({"일수":r.groupby(g).size(),"R0029 연율":r.groupby(g).mean()*A,"B&H 연율":b.groupby(g).mean()*A})
diag={"연도별":yr.round(3),"90일 추세 레짐":tab(reg).round(3),"변동성 레짐":tab(vr).round(3)}
txt="\n\n".join(f"### {k}\n"+v.to_markdown() for k,v in diag.items());open("results/B7_regime_diag.md","w").write("# R0029 레짐 진단 (분석 전용, 시행 아님)\n- R0029 하이브리드 vs BTC B&H, 2018-02-15 ~ 2026-11-03. 레짐 분류는 전일 정보 기준이며, 수익률은 단순 평균을 연율화한 값입니다.\n\n"+txt+"\n");print(txt)
f,axs=plt.subplots(2,2,figsize=(14,9));axs=axs.ravel()
r0,b0=basket();x=r0.loc[DEV30[0]:];y=b0.loc[DEV30[0]:];axs[0].plot((1+x).cumprod(),label="R0030 바스켓");axs[0].plot((1+y).cumprod(),c="k",alpha=.6,label="균등 B&H 바스켓");axs[0].axvline(pd.Timestamp("2023-01-01"),c="r",ls="--");axs[0].set_yscale("log");axs[0].legend();axs[0].grid(alpha=.3);axs[0].set_title("R0030 다자산 R0029 바스켓 (10개)")
for nm in["R0029","R0031","R0032"]:z=run(nm).loc[DEV31[0]:];axs[1].plot((1+z).cumprod(),label=nm)
axs[1].plot((1+c.pct_change().fillna(0).loc[DEV31[0]:]).cumprod(),c="k",alpha=.6,label="BTC B&H");axs[1].axvline(pd.Timestamp("2023-01-01"),c="r",ls="--");axs[1].set_yscale("log");axs[1].legend();axs[1].grid(alpha=.3);axs[1].set_title("R0031(DVOL 오버레이)·R0032(상한 2.0) vs R0029, 2021-04~")
(yr*100).plot.bar(ax=axs[2]);axs[2].set_title("연도별 수익률 (%) — 레짐 진단");axs[2].grid(alpha=.3)
(tab(reg)[["R0029 연율","B&H 연율"]]*100).plot.bar(ax=axs[3]);axs[3].set_title("90일 추세 레짐별 연율 수익 (%)");axs[3].grid(alpha=.3);axs[3].tick_params(axis="x",rotation=0)
f.tight_layout();f.savefig(CH / "b7_overview.png",dpi=120)
