import requests,pandas as pd,time
r=[];s=0
while True:
    d=requests.get("https://api.binance.com/api/v3/klines",params=dict(symbol="BTCUSDT",interval="1d",startTime=s,limit=1000),timeout=20).json()
    if not d:break
    r+=d;s=d[-1][0]+86400000
    if len(d)<1000:break
df=pd.DataFrame([x[:6] for x in r],columns="ts open high low close volume".split())
df["date"]=pd.to_datetime(df.ts,unit="ms").dt.date;df=df[df.date<pd.Timestamp.utcnow().date()]
df[["date","open","high","low","close","volume"]].to_csv("data/btcusdt_binance_1d.csv",index=False);print(len(df),df.date.iloc[0],df.date.iloc[-1])
r=[];to=None
while True:
    p=dict(market="KRW-BTC",count=200)
    if to:p["to"]=to
    d=requests.get("https://api.upbit.com/v1/candles/days",params=p,timeout=20).json()
    if not d:break
    r+=d;to=d[-1]["candle_date_time_utc"]+"Z";time.sleep(0.15)
    if len(d)<200:break
u=pd.DataFrame(r).drop_duplicates("candle_date_time_utc").sort_values("candle_date_time_utc")
u=u.rename(columns=dict(candle_date_time_utc="date",opening_price="open",high_price="high",low_price="low",trade_price="close",candle_acc_trade_volume="volume"))
u["date"]=u.date.str[:10];u=u[u.date<str(pd.Timestamp.utcnow().date())]
u[["date","open","high","low","close","volume"]].to_csv("data/btckrw_upbit_1d.csv",index=False);print(len(u),u.date.iloc[0],u.date.iloc[-1])
