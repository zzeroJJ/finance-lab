"""Run one batch: strategies dict name->(fn, period)."""
import sys,json,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd,matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
plt.rcParams["font.family"]=["Gothic A1","DejaVu Sans"];plt.rcParams["axes.unicode_minus"]=False
from b_common import *
from tr_hist import TR0
from b6 import D_,hyb,w29
import strat_lib as S
from pathlib import Path as _Path
CH = _Path(__file__).resolve().parent / "charts"
CH.mkdir(parents=True, exist_ok=True)

BATCHES={
"B13":{
  "R0057":(lambda fm=1.0: S.fund_carry_xs(fm), DEV34),
  "R0058":(lambda fm=1.0: S.hyb(D_()["BTC"].close,D_()["fBTC"],S.mr5(D_()["BTC"].close),fm=fm), DEV33),
  "R0059":(lambda fm=1.0: S.pairs(fm), ("2021-02-27","2022-12-31")),
  "R0060":(lambda fm=1.0: S.season_month(D_()["BTC"].close,D_()["fBTC"]) if fm==1 else S.season_month(D_()["BTC"].close,D_()["fBTC"]), DEV33),  # cost2x imperfect
  "R0061":(lambda fm=1.0: S.donchian(D_()["BTC"].close,20,fm), DEV33),
},
}
# fix B13 properly below in expand

def expand():
  D=D_();c=D["BTC"].close;f=D["fBTC"]
  return {
  "B13":{
    "R0057":(lambda fm=1.0: S.fund_carry_xs(fm), DEV34),
    "R0058":(lambda fm=1.0: hyb(c,f,S.mr5(c),fm=fm), DEV33),
    "R0059":(lambda fm=1.0: S.pairs(fm), ("2021-02-27","2022-12-31")),
    "R0060":(lambda fm=1.0: hyb(c,f,w29(c)*pd.Series(np.where(c.index.month.isin([5,6,7,8,9]),0.5,1.0),c.index),fm=fm), DEV33),
    "R0061":(lambda fm=1.0: S.donchian(c,20,fm), DEV33),
  },
  "B14":{
    "R0062":(lambda fm=1.0: S.vol_switch(c,f,fm), DEV33),
    "R0063":(lambda fm=1.0: S.stable_flow(c,f,fm), DEV33),
    "R0064":(lambda fm=1.0: S.vol_surge(c,fm), DEV33),
    "R0065":(lambda fm=1.0: S.rsi_mr(c,fm), DEV33),
    "R0066":(lambda fm=1.0: S.dual_confirm(c,f,fm), DEV33),
  },
  "B15":{
    "R0067":(lambda fm=1.0: S.fund_trend(c,f,fm), DEV33),
    "R0068":(lambda fm=1.0: S.risk_parity(fm), ("2018-03-05","2022-12-31")),
    "R0069":(lambda fm=1.0: S.neg_fund_lev(c,f,fm), DEV33),
    "R0070":(lambda fm=1.0: S.sma50200(c,fm), DEV33),
    "R0071":(lambda fm=1.0: S.bbands(c,fm), DEV33),
  },
  "B16":{
    "R0072":(lambda fm=1.0: S.band04(c,f,fm), DEV33),
    "R0073":(lambda fm=1.0: S.no_lev(c,f,fm), DEV33),
    "R0074":(lambda fm=1.0: S.dd_throttle(c,f,fm), DEV33),
    "R0075":(lambda fm=1.0: S.vol_only(c,f,fm), DEV33),
    "R0076":(lambda fm=1.0: S.sma_only(c,f,fm), DEV33),
  },
  "B17":{
    "R0077":(lambda fm=1.0: S.basket4(fm), ("2021-04-10","2022-12-31")),
    "R0078":(lambda fm=1.0: S.inv_vol_bask(fm), ("2021-02-27","2022-12-31")),
    "R0079":(lambda fm=1.0: S.mom_crash(c,f,fm), DEV33),
    "R0080":(lambda fm=1.0: S.stable_dom(c,f,fm), DEV33),
    "R0081":(lambda fm=1.0: S.btc_vs_altsam(c,f,fm), ("2021-02-27","2022-12-31")),
  },
  "B18":{
    "R0082":(lambda fm=1.0: S.gap_fade(c,fm), DEV33),
    "R0083":(lambda fm=1.0: S.breakout20(c,fm), DEV33),
    "R0084":(lambda fm=1.0: S.turtle(c,fm), DEV33),
    "R0085":(lambda fm=1.0: S.carry_trend_blend(c,f,fm), DEV33),
    "R0086":(lambda fm=1.0: S.xs_value(fm), DEV34),
  },
  "B19":{
    "R0087":(lambda fm=1.0: S.weekly_sma(c,f,fm), DEV33),
    "R0088":(lambda fm=1.0: S.corr_reg(c,f,fm), DEV33),
    "R0089":(lambda fm=1.0: S.multifactor(c,f,fm), DEV33),
    "R0090":(lambda fm=1.0: S.cond_r3(fm), DEV34),
    "R0091":(lambda fm=1.0: S.dvol_fade(c,f,fm), DEV21),
  },
  "B20":{
    "R0092":(lambda fm=1.0: S.sol_only(fm), ("2021-02-27","2022-12-31")),
    "R0093":(lambda fm=1.0: S.low_vol_lev(c,f,fm), DEV33),
    "R0094":(lambda fm=1.0: S.stretch_fade(c,fm), DEV33),
    "R0095":(lambda fm=1.0: S.ensemble_best(fm), DEV34),
    "R0096":(lambda fm=1.0: hyb(c,f,w29(c)*pd.Series(np.where(c.index.weekday<4,1.0,0.75),c.index),fm=fm), DEV33),  # Mon-Thu full
  },
  "B21":{
    "R0097":(lambda fm=1.0: mix34(hyb(c,f,w29(c),fm=fm),S.fund_carry_xs(fm),0.3,fm), DEV34),
    "R0098":(lambda fm=1.0: 0.5*hyb(c,f,w29(c),fm=fm)+0.5*S.donchian(c,55,fm), DEV33),
    "R0099":(lambda fm=1.0: cash(hyb(c,f,S.w_band_th(c,0.3),fm=fm),S.w_band_th(c,0.3),c), DEV33),
    "R0100":(lambda fm=1.0: S.ensemble_best(fm), DEV34),
  },
  }

PREREG_BLURBS={
"B13":"""# B13 사전등록 R0057–R0061 (#58–#62)
C003. forward 없음. HOLD 2023-01-01~.
- R0057 XS 펀딩 캐리(저펀딩 롱·고펀딩 숏), DEV34
- R0058 5일 급락 평균회귀 슬리브+R0029, DEV33
- R0059 SOL/BTC 페어(상대모멘텀), DEV 2021-02-27~
- R0060 계절성(5–9월 비중 0.5), DEV33
- R0061 돈치안 20일 돌파, DEV33
""",
"B14":"""# B14 사전등록 R0062–R0066 (#63–#67)
C003. forward 없음.
- R0062 고변동 평균회귀·저변동 추세 스위치
- R0063 스테이블코인 시총 감소 시 상한 0.5
- R0064 거래량 급증+20일 고점 돌파
- R0065 RSI 과매도+추세 필터
- R0066 ETH SMA150 확인 게이트
""",
"B15":"""# B15 사전등록 R0067–R0071 (#68–#72)
C003. forward 없음.
- R0067 펀딩 과열+약세 시 축소
- R0068 BTC/ETH 위험균형 추세
- R0069 펀딩 음수일 때만 레버리지
- R0070 SMA50/200
- R0071 볼린저 평균회귀
""",
"B16":"""# B16 사전등록 R0072–R0076 (#73–#77)
C003. forward 없음.
- R0072 R0029 밴드 0.4(저회전)
- R0073 레버리지 금지(상한 1)
- R0074 낙폭 −15% 후 반감
- R0075 변동성 타깃만(SMA 앙상블 제거)
- R0076 SMA 앙상블만(변동성 타깃 제거)
""",
"B17":"""# B17 사전등록 R0077–R0081 (#78–#82)
C003. forward 없음.
- R0077 BTC·ETH·SOL·AVAX 동일비중 R0029
- R0078 역변동성 바스켓+SMA 게이트
- R0079 3개월 연속 음수 후 축소
- R0080 스테이블 시총 30일 +2%면 위험선호
- R0081 BTC vs 알트 상대강도로 비중 조절
""",
"B18":"""# B18 사전등록 R0082–R0086 (#83–#87)
C003. forward 없음.
- R0082 갭 페이드
- R0083 20일 고점 돌파
- R0084 터틀 20/10
- R0085 캐리 30%+추세 70%
- R0086 XS 저변동 롱(밸류)
""",
"B19":"""# B19 사전등록 R0087–R0091 (#88–#92)
C003. forward 없음.
- R0087 주봉 SMA 게이트
- R0088 BTC–ETH 상관 과다 시 축소
- R0089 멀티팩터(모멘텀·변동성·펀딩)
- R0090 R0029 약세 시에만 R0003
- R0091 DVOL z>1.5 축소
""",
"B20":"""# B20 사전등록 R0092–R0096 (#93–#97)
C003. forward 없음.
- R0092 SOL 단독 R0029(외부 창)
- R0093 저변동 레짐에서만 레버리지
- R0094 SMA100 과열 페이드
- R0095 R0029+현금 & R0034+현금 평균(스누핑 주의)
- R0096 월–목 풀노출·금–일 0.75
""",
"B21":"""# B21 사전등록 R0097–R0100 (#98–#101)
C003. forward 없음. B9 신규 검증 구간은 2026-11 이후 데이터 부족으로 계획만 유지.
- R0097 R0029 70% + XS 펀딩캐리 30%
- R0098 R0029 50% + 돈치안55 50%
- R0099 밴드0.3 R0029 + 현금이자
- R0100 R0095와 동일 엔셈블 최종 확인(스누핑 명시)
""",
}

def run_one(batch):
  import importlib, tr_hist
  importlib.reload(tr_hist)
  B=expand()[batch]; TR=list(tr_hist.TR0); o={}; ps=[]; P={}
  def make_run(fn):
    def run(nm,fm=1.0): return fn(fm)
    return run
  # build run dispatcher
  fns={nm:fn for nm,(fn,per) in B.items()}; pers={nm:per for nm,(fn,per) in B.items()}
  def run(nm,fm=1.0): return fns[nm](fm)
  for nm,per in pers.items():
    r,b=get_btc(run(nm),per); x=judge(r,b); s=float(x["strategy"]["sharpe"]); TR.append(0.0 if s!=s else s); x["deflated"]=dsr(r,list(TR))
    o[nm]={"DEV":x,"DEV_cost2x":met(get_btc(run(nm,2.0),per)[0])}; ps.append(x["p_calmar"][1])
  for nm,h in zip(pers,holm(ps)): o[nm]["DEV"]["holm_calmar"]=h
  for nm in pers:
    if o[nm]["DEV"]["verdict"]!="FAIL":
      r,b=get_btc(run(nm),HOLD); o[nm]["HOLD"]=judge(r,b); o[nm]["HOLD_cost2x"]=met(get_btc(run(nm,2.0),HOLD)[0])
  json.dump(o,open(f"results_{batch.lower()}.json","w"),indent=1,default=float)
  open("tr_hist.py","w").write("TR0="+repr([float(x) for x in TR])+"\n")
  # chart
  f,ax=plt.subplots(figsize=(12,6)); s0="2020-04-13"; D=D_();c=D["BTC"].close
  for nm in pers:
    try:
      z=run(nm); z=z.loc[max(pd.Timestamp(s0),z.index[0]):HOLD[1]]; ax.plot((1+z).cumprod(),label=nm,lw=1)
    except Exception as e: print("chart skip",nm,e)
  ax.plot((1+hyb(c,D["fBTC"],w29(c)).loc[s0:HOLD[1]]).cumprod(),ls=":",label="R0029")
  ax.plot((1+c.pct_change().fillna(0).loc[s0:HOLD[1]]).cumprod(),c="k",alpha=.5,label="B&H")
  ax.axvline(pd.Timestamp("2023-01-01"),c="r",ls="--"); ax.set_yscale("log"); ax.legend(fontsize=7); ax.grid(alpha=.3)
  ax.set_title(f"{batch} 누적 수익 (로그)"); f.tight_layout(); f.savefig(CH / f"{batch.lower()}_overview.png",dpi=110)
  # print
  for n,v in o.items():
    for p,x in v.items():
      if "strategy" in x:
        s,b=x["strategy"],x["bh"]
        print(n,p,x["verdict"],"Cal %.3f/%.3f Sh %.2f/%.2f p %.3f holm %.3f CAGR %.3f MDD %.3f"%(s["calmar"],b["calmar"],s["sharpe"],b["sharpe"],x["p_calmar"][1],x.get("holm_calmar",-1),s["cagr"],s["mdd"]))
      else: print(n,p,"Cal %.3f"%x["calmar"])
  return o

if __name__=="__main__":
  for b in sys.argv[1:]:
    print("===",b); run_one(b)
