import requests,pandas as pd,time
# coinbase daily
rows=[];end=pd.Timestamp("2026-11-04",tz="UTC")
while True:
    st=end-pd.Timedelta(days=300)
    d=requests.get("https://api.exchange.coinbase.com/products/BTC-USD/candles",params=dict(granularity=86400,start=st.isoformat(),end=end.isoformat()),timeout=20,headers={"User-Agent":"x"}).json()
    if not d:break
    rows+=d;end=st;time.sleep(0.4)
c=pd.DataFrame(rows,columns="t low high open close volume".split()).drop_duplicates("t").sort_values("t")
c["date"]=pd.to_datetime(c.t,unit="s").dt.date;c=c[c.date<pd.Timestamp("2026-11-04").date()]
c[["date","open","high","low","close","volume"]].to_csv("data/btcusd_coinbase_1d.csv",index=False);print(len(c),c.date.iloc[0])
# binance 4h & 1h from 2019
for iv in["4h","1h"]:
    r=[];s=int(pd.Timestamp("2019-01-01",tz="UTC").timestamp()*1000)
    while True:
        d=requests.get("https://api.binance.com/api/v3/klines",params=dict(symbol="BTCUSDT",interval=iv,startTime=s,limit=1000),timeout=20).json()
        if not d:break
        r+=d;s=d[-1][0]+1
        if len(d)<1000:break
    df=pd.DataFrame([x[:6] for x in r],columns="ts open high low close volume".split());df["dt"]=pd.to_datetime(df.ts,unit="ms")
    df[["dt","open","high","low","close","volume"]].to_csv(f"data/btcusdt_binance_{iv}.csv",index=False);print(iv,len(df))
