"""C005 진단: 현물 다리를 Binance 대신 Coinbase로 바꾸면 캐리 계열이 어떻게 달라지나.
등급에 쓰지 않는다. 등록 자료 btcusd_coinbase_1d(2026-11-14 등록)로 사후 진단만 한다.
사용: cwd=저장소 루트, uv run --with numpy --with pandas python3 <이 파일>
"""
import numpy as np
import pandas as pd

RAW = "data/raw"


def perp_klines(sym):
    d = pd.read_csv(f"{RAW}/um/kl/{sym}.csv", header=None)
    idx = pd.to_datetime(d[0].astype("int64"), unit="ms").dt.floor("D")
    return pd.Series(d[4].astype(float).values, idx).sort_index()


def perp_funding(sym):
    d = pd.read_csv(f"{RAW}/um/fr/{sym}.csv", header=None)
    t = pd.to_numeric(d[0], errors="coerce")
    d = d[t.notna()]
    idx = pd.to_datetime(t[t.notna()].astype("int64"), unit="ms").dt.floor("D")
    return pd.Series(d.iloc[:, -1].astype(float).values, idx).groupby(level=0).sum().sort_index()


def spot_binance(sym):
    d = pd.read_csv(f"{RAW}/{sym}_binance_1d.csv", parse_dates=["date"], index_col="date")
    return d.close.astype(float)


def spot_coinbase():
    d = pd.read_csv(f"{RAW}/btcusd_coinbase_1d.csv", parse_dates=["date"], index_col="date")
    return d.close.astype(float)


def main():
    START, END = "2020-01-01", "2026-10-31"
    p, f = perp_klines("BTCUSDT"), perp_funding("BTCUSDT")
    sb, sc = spot_binance("btcusdt"), spot_coinbase()

    out = {}
    for name, s in (("binance", sb), ("coinbase", sc)):
        df = pd.DataFrame({"spot": s, "perp": p}).dropna().loc[START:END]
        rs, rp = df.spot.pct_change(), df.perp.pct_change()
        df["fund"] = f.reindex(df.index).fillna(0.0)
        df["basis"] = df.perp / df.spot - 1
        df["carry"] = rs - rp + df.fund
        r = df.carry.dropna()
        out[name] = (r, df.basis)
        print(f"{name}: n={len(r)} mean_bp={r.mean()*1e4:.3f} sd_bp={r.std(ddof=1)*1e4:.3f} "
              f"basis_mean_bp={df.basis.mean()*1e4:.2f} basis_sd_bp={df.basis.std(ddof=1)*1e4:.2f}")

    j = pd.concat([out["binance"][0].rename("bin"), out["coinbase"][0].rename("cb")],
                  axis=1, sort=True).dropna()
    d = j.cb - j.bin
    print(f"carry overlap n={len(j)} corr={j.bin.corr(j.cb):.4f} "
          f"diff_mean_bp={d.mean()*1e4:.3f} diff_sd_bp={d.std(ddof=1)*1e4:.3f}")

    bb = pd.concat([out["binance"][1].rename("bin"), out["coinbase"][1].rename("cb")],
                   axis=1, sort=True).dropna()
    print(f"basis overlap n={len(bb)} mean bin={bb.bin.mean()*1e4:.2f}bp cb={bb.cb.mean()*1e4:.2f}bp "
          f"corr={bb.bin.corr(bb.cb):.4f}")

    sp = pd.concat([sb.rename("bin"), sc.rename("cb")], axis=1, sort=True).dropna().loc[START:END]
    spread = sp.bin / sp.cb - 1
    print(f"spot spread n={len(spread)} mean_bp={spread.mean()*1e4:.2f} "
          f"sd_bp={spread.std(ddof=1)*1e4:.2f} p99abs_bp={spread.abs().quantile(.99)*1e4:.2f}")


if __name__ == "__main__":
    main()
