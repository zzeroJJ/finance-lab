import requests,re,io,zipfile,os,concurrent.futures as cf,pandas as pd
S=requests.Session()
def ls(prefix):
    out=[];marker=""
    while True:
        r=S.get("https://s3-ap-northeast-1.amazonaws.com/data.binance.vision",params=dict(prefix=prefix,marker=marker),timeout=30).text
        ks=re.findall(r"<Key>(.*?)</Key>",r);out+=ks
        if "<IsTruncated>true" not in r:break
        marker=ks[-1]
    return [k for k in out if k.endswith(".zip")]
def get(k):
    for _ in range(3):
        try:
            z=zipfile.ZipFile(io.BytesIO(S.get("https://data.binance.vision/"+k,timeout=60).content));return pd.read_csv(z.open(z.namelist()[0]),header=None)
        except Exception as e:err=e
    print("ERR",k,err);return None
def sym(s):
    for kind,pre,cols in[("kl",f"data/futures/um/monthly/klines/{s}/1d/",None),("fr",f"data/futures/um/monthly/fundingRate/{s}/",None)]:
        out=f"data/um/{kind}/{s}.csv"
        if os.path.exists(out):continue
        dfs=[x for x in (get(k) for k in ls(pre)) if x is not None]
        if not dfs:continue
        df=pd.concat(dfs);df=df[pd.to_numeric(df[0],errors="coerce").notna()]  # drop header rows
        df.to_csv(out,index=False,header=False)
    return s
syms=[s for s in open("um_symbols.txt").read().split() if s.endswith("USDT")]
print(len(syms))
with cf.ThreadPoolExecutor(24) as ex:
    for i,s in enumerate(ex.map(sym,syms)):
        if i%100==0:print(i,s,flush=True)
