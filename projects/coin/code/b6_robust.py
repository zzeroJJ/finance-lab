import json,pandas as pd,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
plt.rcParams["font.family"]=["Gothic A1","DejaVu Sans"];plt.rcParams["axes.unicode_minus"]=False
from b6 import *
rows=[]
def rec(nm,tag,r,b):
    m,mb=met(r),met(b,0.001);rows.append(dict(strat=nm,var=tag,cagr=m["cagr"],mdd=m["mdd"],calmar=m["calmar"],bh_calmar=mb["calmar"],mdd_ratio=m["mdd"]/mb["mdd"],struct_ok=bool(m["calmar"]>mb["calmar"] and abs(m["mdd"])<=0.7*abs(mb["mdd"]) and m["cagr"]>=0.6*mb["cagr"])))
for nm,per in[("R0026",DEV),("R0028",DEV28),("R0029",DEV)]:rec(nm,"비용2배",*get(nm,per,2.0))
for fs in[.00075,.0015]:rec("R0026",f"현물수수료{fs}",*get("R0026",DEV,fs=fs))
for k in ASSETS:rec("R0027",k+"/비용2배",*asset(k,2.0))
for n in[2,4,7]:rec("R0028",f"트랜치{n}",*get("R0028",DEV28,n=n))
for s in[.1,.2,.3]:rec("R0028",f"R0003비중{s}",*get("R0028",DEV28,s3=s))
for cap in[1.0,2.0]:rec("R0029",f"cap{cap}",*get("R0029",DEV,cap=cap))
g=pd.DataFrame(rows);g.to_csv("results_b6_grid.csv",index=False);print(g.round(3).to_string());json.dump(g.to_dict("records"),open("results_b6_robust.json","w"),indent=1,default=float)
f,axs=plt.subplots(2,2,figsize=(14,9));axs=axs.ravel()
D=D_();bb=D["BTC"].close.pct_change().fillna(0)
for nm in["R0026","R0029"]:r=run(nm).loc[DEV[0]:];axs[0].plot((1+r).cumprod(),label=nm)
from b5 import run as run5
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)
r=run5("R0022").loc[DEV[0]:];axs[0].plot((1+r).cumprod(),label="R0022 (선물 전액, B5)",ls=":")
axs[0].plot((1+bb.loc[DEV[0]:]).cumprod(),c="k",alpha=.6,label="BTC B&H");axs[0].axvline(pd.Timestamp("2023-01-01"),c="r",ls="--");axs[0].set_yscale("log");axs[0].legend(fontsize=8);axs[0].grid(alpha=.3);axs[0].set_title("하이브리드 구현 vs 선물 전액 (빨간선=HOLD)")
r=run("R0028").loc[DEV28[0]:];axs[1].plot((1+r).cumprod(),label="R0028 메인 후보");axs[1].plot((1+bb.loc[DEV28[0]:r.index[-1]]).cumprod(),c="k",alpha=.6,label="BTC B&H");axs[1].axvline(pd.Timestamp("2023-01-01"),c="r",ls="--");axs[1].set_yscale("log");axs[1].legend();axs[1].grid(alpha=.3);axs[1].set_title("R0028: 80% R0018 하이브리드(분할) + 20% R0003")
R,B={},{}
for k in ASSETS:R[k],B[k]=asset(k)
pr=pd.DataFrame(R).mean(1);pb=pd.DataFrame(B).mean(1);axs[2].plot((1+pr).cumprod(),label="R0018 고정 규칙 (7개 균등)");axs[2].plot((1+pb).cumprod(),c="k",alpha=.6,label="7개 균등 B&H");axs[2].set_yscale("log");axs[2].legend();axs[2].grid(alpha=.3);axs[2].set_title("R0027 다자산 확인 (pooled)")
x=pd.DataFrame([dict(k=k,s=met(R[k])["mdd"]*100,b=met(B[k])["mdd"]*100) for k in ASSETS]).set_index("k");x.plot.bar(ax=axs[3]);axs[3].legend(["R0018","B&H"]);axs[3].set_title("자산별 MDD (%)");axs[3].grid(alpha=.3)
f.tight_layout();f.savefig(CH / "b6_overview.png",dpi=120)
