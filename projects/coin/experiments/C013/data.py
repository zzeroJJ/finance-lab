"""C011 자료 계층 — UM 무기한 가격(kl)과 펀딩(fr)에서 패널을 직접 만든다.

kl: 일봉 Binance klines 12열, fr: 펀딩 (ts_ms, interval_hours, rate) 헤더 없음.
상장폐지 종목도 kl·fr에 남아 있으면 포함한다(패널 고정 963종목 필터를 쓰지 않는다).
"""
import glob
import os
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = next(q for q in Path(__file__).resolve().parents
            if (q / "projects" / "coin").is_dir() and (q / "data" / "raw").exists())
RAW = ROOT / "data" / "raw" / "um"
CACHE = ROOT / "data" / "raw" / "um" / "c011_panel.pkl"


def _read_kl(path):
    d = pd.read_csv(path, header=None, usecols=[0, 4, 7], names=["ts", "close", "qv"])
    d["ts"] = pd.to_datetime(d["ts"], unit="ms").dt.normalize()
    return d.drop_duplicates("ts").set_index("ts").sort_index()


def _read_fr(path):
    d = pd.read_csv(path, header=None, usecols=[0, 2], names=["ts", "rate"])
    d["ts"] = pd.to_datetime(d["ts"], unit="ms").dt.normalize()
    return d.groupby("ts")["rate"].sum()


def build(force=False):
    if CACHE.exists() and not force:
        return pd.read_pickle(CACHE)
    kl = sorted(glob.glob(str(RAW / "kl" / "*.csv")))
    fr = sorted(glob.glob(str(RAW / "fr" / "*.csv")))
    sym_kl = {os.path.basename(p)[:-4]: p for p in kl}
    sym_fr = {os.path.basename(p)[:-4]: p for p in fr}
    syms = sorted(set(sym_kl) & set(sym_fr))
    close, qv, fund = {}, {}, {}
    for s in syms:
        k = _read_kl(sym_kl[s])
        close[s] = k["close"]
        qv[s] = k["qv"]
        fund[s] = _read_fr(sym_fr[s])
    C = pd.DataFrame(close).sort_index()
    Q = pd.DataFrame(qv).reindex(C.index)
    F = pd.DataFrame(fund).reindex(C.index)
    out = {"close": C, "qv": Q, "fund": F,
           "meta": dict(built_at=pd.Timestamp.now().isoformat(timespec="seconds"),
                        symbols=len(syms), kl=len(sym_kl), fr=len(sym_fr),
                        rows=len(C), start=str(C.index.min().date()), end=str(C.index.max().date()))}
    out["meta"]["cache"] = str(CACHE)
    out["meta"]["sha"] = __import__("hashlib").sha256(
        (str(C.shape) + str(C.index.min()) + str(C.index.max())).encode()).hexdigest()[:16]
    pd.to_pickle(out, CACHE)
    return out


if __name__ == "__main__":
    d = build(force=True)
    print(d["meta"])
    C = d["close"]
    print("price coverage by year (mean names/day):")
    for y, g in C.notna().groupby(C.index.year):
        print(" ", y, round(float(g.sum(1).mean()), 1))
    F = d["fund"]
    print("funding coverage by year (mean names/day):")
    for y, g in F.notna().groupby(F.index.year):
        print(" ", y, round(float(g.sum(1).mean()), 1))
