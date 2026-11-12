#!/usr/bin/env python3
"""C004 UM 슬리브 자료를 data.binance.vision 전체 유니버스로 받는다.

1) delimiter 목록으로 심볼을 얻는다.
2) 심볼마다 1d(또는 fundingRate) 파일 키를 나열하고 zip을 받아 CSV로 합친다.
   받은 zip은 이진 그대로 읽는다(get_bytes). 헤더 행은 숫자 변환으로 걸러낸다.
산출: data/raw/um/kl/<SYM>.csv (헤더 없음, 12열), data/raw/um/fr/<SYM>.csv
사용: ~/venv/bin/python data/fetch/fetch_um_vision3.py [kl|fr|both]
이 스크립트가 2026-11-12 C004 등록 자료(kl 1040, fr 971)를 만들었다.
같은 파일의 앞선 판(fetch_coin_c004.py의 UM 부분, REST 164종목)은 폐기했다.
"""
import concurrent.futures as cf
import io
import os
import re
import sys
import time
import zipfile

import pandas as pd
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(ROOT, "data", "raw")
BASE = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
CFG = {
    "kl": ("data/futures/um/monthly/klines/", "1d", os.path.join(RAW, "um", "kl")),
    "fr": ("data/futures/um/monthly/fundingRate/", None, os.path.join(RAW, "um", "fr")),
}
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0 finance-lab coin-bot C004"})


def get(url, params=None):
    for i in range(5):
        try:
            return S.get(url, params=params, timeout=90).text
        except Exception:  # noqa: BLE001
            time.sleep(1 + i)
    return ""


def get_bytes(url):
    for i in range(5):
        try:
            r = S.get(url, timeout=90)
            if r.status_code == 200:
                return r.content
        except Exception:  # noqa: BLE001
            pass
        time.sleep(1 + i)
    return b""


def symbols(kind):
    pre = CFG[kind][0]
    out, marker = [], ""
    while True:
        txt = get(BASE, {"prefix": pre, "delimiter": "/", "marker": marker, "max-keys": 1000})
        out += re.findall(r"<Prefix>(.*?)</Prefix>", txt)
        if "<IsTruncated>true" not in txt:
            break
        m = re.search(r"<NextMarker>(.*?)</NextMarker>", txt)
        marker = m.group(1) if m else out[-1]
    return [p[len(pre):].strip("/") for p in out if p.rstrip("/") != pre.rstrip("/")]


def keys(kind, sym):
    pre, interval, _ = CFG[kind]
    url = pre + sym + "/" + (interval + "/" if interval else "")
    out, marker = [], ""
    while True:
        txt = get(BASE, {"prefix": url, "marker": marker, "max-keys": 1000})
        out += re.findall(r"<Key>(.*?)</Key>", txt)
        if "<IsTruncated>true" not in txt:
            break
        m = re.search(r"<NextMarker>(.*?)</NextMarker>", txt)
        marker = m.group(1) if m else out[-1]
    return [k for k in out if k.endswith(".zip")]


def one(kind, sym):
    _, _, outdir = CFG[kind]
    out = os.path.join(outdir, sym + ".csv")
    if os.path.exists(out) and os.path.getsize(out) > 200:
        return sym, "cached"
    dfs = []
    for k in keys(kind, sym):
        raw = get_bytes(BASE + "/" + k)
        if not raw:
            continue
        try:
            z = zipfile.ZipFile(io.BytesIO(raw))
            dfs.append(pd.read_csv(z.open(z.namelist()[0]), header=None))
        except Exception:  # noqa: BLE001
            continue
    if not dfs:
        return sym, "empty"
    df = pd.concat(dfs)
    df = df[pd.to_numeric(df[0], errors="coerce").notna()].copy()
    df[0] = pd.to_numeric(df[0])
    df = df.drop_duplicates(0).sort_values(0)
    df.to_csv(out, index=False, header=False)
    return sym, len(df)


def main(kinds):
    for kind in kinds:
        os.makedirs(CFG[kind][2], exist_ok=True)
        syms = [s for s in symbols(kind) if not s.endswith("USDC")]
        print(kind, "symbols", len(syms), flush=True)
        t0, done = time.time(), 0
        with cf.ThreadPoolExecutor(96) as ex:
            for sym, st in ex.map(lambda s: one(kind, s), syms):
                done += 1
                if done % 50 == 0:
                    print(kind, done, "/", len(syms), sym, st, round(time.time() - t0, 1), "s", flush=True)
        print(kind, "done", done, round(time.time() - t0, 1), "s", flush=True)


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "both"
    main(["kl", "fr"] if arg == "both" else [arg])
