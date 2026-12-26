#!/usr/bin/env python3
"""C321~C330 지도 얇은 칸 배치 (2026-12-27). 사전등록: projects/coin/prereg.md 각 절."""
from __future__ import annotations
import json, sys, re
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
CACHE = Path("/home/rakazo/coin-frontier-data/cache/raw")
EXT = Path("/home/rakazo/shared/finance-lab-data/raw")
SEED = 20261214; BLOCK = 20; NBOOT = 2000; ANN = 365.25
START = pd.Timestamp("2018-08-17"); END = pd.Timestamp("2026-12-22")
DTHR, PTHR, MDECAP = 0.10, 0.05, 1.00
COST = 5e-4

px = pd.read_csv(CACHE / "spot_btcusdt_binance_1d.csv", parse_dates=["date"]).sort_values("date").reset_index(drop=True)
for c in ("open", "high", "low", "close", "volume"):
    px[c] = pd.to_numeric(px[c], errors="coerce")
cash = pd.read_csv(CACHE / "cash_DTB3.csv", parse_dates=["observation_date"]).rename(columns={"observation_date": "date"})
cash = cash.dropna().drop_duplicates("date").sort_values("date")
D = pd.merge_asof(px, cash, on="date", direction="backward", allow_exact_matches=False).dropna(subset=["DTB3"]).set_index("date")
D["r_btc"] = D["close"].pct_change()
D["r_cash"] = pd.to_numeric(D["DTB3"], errors="coerce") / 100.0 / 365.0
eth = pd.read_csv(CACHE / "spot_ethusdt_binance_1d.csv", parse_dates=["date"]).sort_values("date").set_index("date")
D["r_eth"] = pd.to_numeric(eth["close"], errors="coerce").reindex(D.index).pct_change()

def perf(x):
    eq = np.cumprod(1.0 + x)
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min())
    cagr = float(eq[-1] ** (1.0 / (len(x) / ANN)) - 1.0) if eq[-1] > 0 else -1.0
    return cagr, mdd, (cagr / abs(mdd) if mdd < 0 else np.nan)

def cal_of(x): return perf(x)[2]

def boot(a, b):
    rng = np.random.default_rng(SEED); n = len(a); nb = int(np.ceil(n / BLOCK)); d = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n, nb)
        ix = np.concatenate([(s + np.arange(BLOCK)) % n for s in st])[:n]
        d[i] = cal_of(a[ix]) - cal_of(b[ix])
    return float((d <= 0).mean()), float(d.std(ddof=1))

def eval_r(r, b, label, start=START, end=END):
    df = pd.DataFrame({"r": r, "b": b}).loc[(r.index >= start) & (r.index <= end)].dropna()
    ra, ba = df["r"].to_numpy(float), df["b"].to_numpy(float)
    ca, ma, ka = perf(ra); cb, mb, kb = perf(ba); f = ka - kb
    p, sd = boot(ra, ba); h = len(ra) // 2
    h1 = cal_of(ra[:h]) - cal_of(ba[:h]); h2 = cal_of(ra[h:]) - cal_of(ba[h:])
    out = dict(label=label, cagr=round(ca * 100, 4), mdd=round(ma * 100, 4), calmar=round(ka, 4),
               b0_cagr=round(cb * 100, 4), b0_mdd=round(mb * 100, 4), b0_calmar=round(kb, 4),
               f=round(float(f), 4), p=round(p, 4), mde=round(2.8 * sd, 4),
               half=[round(h1, 4), round(h2, 4)], n=int(len(ra)),
               start=str(df.index[0].date()), end=str(df.index[-1].date()))
    print(f"{label:14s} {ca*100:7.2f}% {ma*100:8.2f}% Cal {ka:.4f} (B0 {cb*100:6.2f}% {mb*100:7.2f}% {kb:.4f}) f {f:+.4f} p {p:.4f} MDE {2.8*sd:.4f} half {h1:+.3f}/{h2:+.3f} n {len(ra)}", flush=True)
    return out

def verdict_of(m):
    if m["f"] >= DTHR and m["p"] < PTHR and m["half"][0] > 0 and m["half"][1] > 0 and m["mde"] <= MDECAP: return "통과"
    if m["f"] <= 0 or (m["half"][0] <= 0 and m["half"][1] <= 0): return "미달"
    return "판별 불가"

def from_ex(ex, label, cost=COST):
    turn = ex.diff().abs()
    r = ex * D["r_btc"] + (1.0 - ex) * D["r_cash"] - cost * turn
    m = eval_r(r, D["r_btc"], label)
    m["avg_e"] = round(float(ex.reindex(r.index).dropna().mean()), 4)
    return m

def from_sig(e_sig, label, cost=COST):
    return from_ex(e_sig.shift(1), label, cost)

def from_weights(W, label, cost=COST):
    turn = W.diff().abs().sum(axis=1).fillna(0.0)
    r = W["btc"].fillna(0) * D["r_btc"] + W["eth"].fillna(0) * D["r_eth"] + (1.0 - W.sum(axis=1)) * D["r_cash"] - cost * turn
    m = eval_r(r, D["r_btc"], label)
    m["avg_e"] = round(float(W.sum(axis=1).reindex(r.index).dropna().mean()), 4)
    return m

def write_book(cid, slug, title, v, main, sens, extra=None):
    d = EXP / slug; d.mkdir(exist_ok=True)
    (d / "result.json").write_text(json.dumps(dict(id=cid, prereg="ce738c96", verdict=v, main=main, sens=sens), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [f"# {title}", "", f"**판정: {v}**", "",
             f"- f {main['f']:+.4f}, p {main['p']:.4f}, MDE {main['mde']:.4f}, 반쪽 {main['half'][0]:+.4f}/{main['half'][1]:+.4f}",
             f"- 책 CAGR {main['cagr']:.2f}% / MDD {main['mdd']:.2f}% / Calmar {main['calmar']:.4f} 대 B0 {main['b0_cagr']:.2f}% / {main['b0_mdd']:.2f}% / {main['b0_calmar']:.4f}",
             f"- 창 {main['start']}~{main['end']} ({main['n']}일, 창 끝 {main['end']}), 평균 노출 {main.get('avg_e', float('nan')):.3f}",
             "- 민감도: " + ", ".join(f"{s['label']} {s['f']:+.4f}(p {s['p']:.4f})" for s in sens),
             "", f"- 사전등록: `projects/coin/prereg.md` §{cid}", "- 측정, 등급 없음. 새 자료 0."]
    if extra: lines += [""] + extra
    (d / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

def write_meas(cid, slug, title, body_lines, data):
    d = EXP / slug; d.mkdir(exist_ok=True)
    (d / "result.json").write_text(json.dumps(dict(id=cid, prereg="ce738c96", verdict="측정", data=data), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [f"# {title}", "", "**측정(등급 없음)**", ""] + body_lines + ["", f"- 사전등록: `projects/coin/prereg.md` §{cid}", "- 측정, 등급 없음. 새 자료 0."]
    (d / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

C = D["close"]

def main():
    summary = {}
    # C321 weekday only
    print("== C321", flush=True)
    wd = pd.Series(D.index.weekday, index=D.index)
    m = from_sig((wd < 5).astype(float), "주 칸"); v = verdict_of(m)
    wdk = pd.Series(pd.DatetimeIndex(D.index + pd.Timedelta(hours=9)).weekday, index=D.index)
    sens = [from_sig((wd >= 5).astype(float), "주말만 보유"), from_sig((wd < 5).astype(float), "비용 10bp", 1e-3), from_sig((wdk < 5).astype(float), "KST 요일")]
    write_book("C321", "C321_weekday_only", "C321 BTC 주말 청산(월~금 보유·토·일 현금) 전략 vs B0", v, m, sens); summary["C321"] = dict(verdict=v, main=m)

    # hourly session helpers
    h = pd.read_csv(EXT / "btcusdt_spot_1h.csv")
    h["ts"] = pd.to_datetime(h["ts"]); h["close"] = pd.to_numeric(h["close"], errors="coerce")
    h = h.dropna().sort_values("ts").set_index("ts")["close"]
    hd = h.index.normalize()

    def session(a, b):
        # buy at hour a UTC, sell at hour b UTC next day or same day (b>a same day else next day)
        idx = pd.DatetimeIndex(D.index)
        r = pd.Series(np.nan, index=idx)
        hv = h
        for t in idx:
            t1 = t + pd.Timedelta(hours=a)
            t2 = t + pd.Timedelta(hours=b) if b > a else t + pd.Timedelta(days=1, hours=b)
            if t1 in hv.index and t2 in hv.index:
                r.loc[t] = hv.loc[t2] / hv.loc[t1] - 1 - 10e-4
        return r

    # C322 US session 13->21
    print("== C322", flush=True)
    def run_sess(a, b, label, cost=10e-4, zero=False):
        r = session(a, b)
        if zero: r = r + cost
        return eval_r(r, D["r_btc"], label)
    m = run_sess(13, 21, "주 칸"); v = verdict_of(m)
    sens = [run_sess(14, 20, "14-20 UTC"), run_sess(0, 8, "00-08 UTC"), run_sess(13, 21, "비용 0", zero=True)]
    write_book("C322", "C322_us_session", "C322 BTC 미국 시간대(13:00~21:00 UTC) 보유 전략 vs B0", v, m, sens); summary["C322"] = dict(verdict=v, main=m)

    # C323 vol-target trend
    print("== C323", flush=True)
    def e323(target=0.40, sma=200):
        sig = D["r_btc"].rolling(20).std(ddof=0) * np.sqrt(365.25)
        lev = (target / sig).clip(0.0, 1.5)
        return pd.Series(np.where(C.rolling(sma).mean().isna(), np.nan, np.where(C > C.rolling(sma).mean(), lev, 0.0)), index=D.index)
    m = from_sig(e323(), "주 칸"); v = verdict_of(m)
    sens = [from_sig(e323(0.30), "목표 0.30"), from_sig(e323(sma=100), "SMA 100일"), from_sig(e323(), "비용 10bp", 1e-3)]
    write_book("C323", "C323_voltgt_trend", "C323 BTC 변동성 타깃 추세 전략(200일선×목표변동성 40%) vs B0", v, m, sens); summary["C323"] = dict(verdict=v, main=m)

    # C324 bubble percentile
    print("== C324", flush=True)
    dev = np.log(C / C.rolling(200).mean())
    def e324(win=1825, slope=1.0, floor=0.5):
        p = dev.rolling(win, min_periods=365).rank(pct=True)
        return (1.5 - slope * p).clip(floor, 1.5)
    m = from_sig(e324(), "주 칸"); v = verdict_of(m)
    sens = [from_sig(e324(1095), "창 1095일"), from_sig(e324(1825, 1.5, 0.25), "기울기 1.5"), from_sig(e324(), "비용 10bp", 1e-3)]
    write_book("C324", "C324_bubble_pct", "C324 BTC 200일선 괴리 백분위 과열 축소 전략 vs B0", v, m, sens); summary["C324"] = dict(verdict=v, main=m)

    # C325 FOMC pre
    print("== C325", flush=True)
    fomc = pd.read_csv(EXT / "fomc_dates_1936_2026_20261119" / "fomc_dates.csv", parse_dates=["date"])["date"]
    ix = pd.DatetimeIndex(D.index)
    def e325(win=(1, 0)):  # offsets back from meeting day (trading days)
        ex = pd.Series(0.0, index=ix)
        for dd in fomc:
            pos = ix.searchsorted(dd, side="right") - 1
            if pos < 0 or pos >= len(ix): continue
            for off in win:
                j = pos - off
                if 0 <= j < len(ix): ex.iloc[j] = 1.0
        return ex.shift(1)  # from_ex takes ex directly; keep convention: signal at t applies t+1
    # build ex via sig then shift? easier: define ex directly (applied on day)
    ex = pd.Series(0.0, index=ix)
    for dd in fomc:
        pos = ix.searchsorted(dd, side="right") - 1
        if 0 <= pos < len(ix):
            ex.iloc[pos] = 1.0
            if pos - 1 >= 0: ex.iloc[pos - 1] = 1.0
    m = from_ex(ex, "주 칸"); v = verdict_of(m)
    ex2 = pd.Series(0.0, index=ix)
    for dd in fomc:
        pos = ix.searchsorted(dd, side="right") - 1
        if 0 <= pos < len(ix):
            for j in (pos - 2, pos - 1, pos):
                if j >= 0: ex2.iloc[j] = 1.0
    ex3 = pd.Series(0.0, index=ix)
    for dd in fomc:
        pos = ix.searchsorted(dd, side="right") - 1
        if 0 <= pos < len(ix): ex3.iloc[pos - 1] = 1.0
    sens = [from_ex(ex2, "D−2~D"), from_ex(ex3, "D−1만"), from_ex(ex, "비용 10bp", 1e-3)]
    write_book("C325", "C325_fomc_pre", "C325 BTC FOMC 전일·당일 보유 전략 vs B0", v, m, sens); summary["C325"] = dict(verdict=v, main=m)

    # C326 BTC-ETH pair z
    print("== C326", flush=True)
    ratio = np.log(C / pd.to_numeric(eth["close"], errors="coerce").reindex(D.index))
    def w326(win=90, thr=2.0, exit_z=0.5):
        mu = ratio.rolling(win).mean(); sd = ratio.rolling(win).std(ddof=0)
        z = (ratio - mu) / sd
        pos = np.zeros(len(D)); cur = 0.0
        zv = z.to_numpy()
        for i in range(len(D)):
            if np.isnan(zv[i]):
                pos[i] = np.nan; continue
            if cur == 0.0:
                if zv[i] > thr: cur = -1.0  # short BTC long ETH
                elif zv[i] < -thr: cur = 1.0
            else:
                if abs(zv[i]) < exit_z: cur = 0.0
            pos[i] = cur
        pos = pd.Series(pos, index=D.index)
        W = pd.DataFrame({"btc": pos * 0.5, "eth": -pos * 0.5}).shift(1)
        return W
    m = from_weights(w326(), "주 칸"); v = verdict_of(m)
    sens = [from_weights(w326(60), "창 60일"), from_weights(w326(thr=1.5), "문턱 1.5"), from_weights(w326(), "비용 10bp", 1e-3)]
    write_book("C326", "C326_btc_eth_pair", "C326 BTC·ETH 90일 비율 z 평균회귀 페어 전략 vs B0", v, m, sens); summary["C326"] = dict(verdict=v, main=m)

    # C327 measurement: C261 signal by BTC trend regime
    print("== C327", flush=True)
    usdt = pd.read_csv(CACHE / "spot_usdtusd_coinbase_1d.csv", parse_dates=["date"]).sort_values("date").set_index("date")
    u = pd.to_numeric(usdt["close"], errors="coerce").reindex(D.index)
    z = (u - 1.0) * 100.0
    zz = (z - z.rolling(252, min_periods=126).mean()) / z.rolling(252, min_periods=126).std(ddof=0)
    y = 100.0 * (C.shift(-5) / C - 1.0)
    st = C > C.rolling(200).mean()
    fires = zz <= -0.5
    rows = []
    for name, mask in [("200일선 위", st), ("200일선 아래", ~st)]:
        mm = mask & zz.notna() & y.notna()
        a = y[mm & fires]; b = y[mm & ~fires]
        rows.append(dict(state=name, n_fire=int(len(a)), n_calm=int(len(b)),
                         mean_fire=round(float(a.mean()), 4), mean_calm=round(float(b.mean()), 4),
                         diff=round(float(a.mean() - b.mean()), 4)))
    print(rows, flush=True)
    write_meas("C327", "C327_ec1_usdt_regime", "C327 C261 USDT 페그 할인 신호의 BTC 추세 국면 의존 측정",
               [f"- {r['state']}: 발동 {r['n_fire']}일 평균 {r['mean_fire']:+.4f}% vs 비발동 {r['n_calm']}일 {r['mean_calm']:+.4f}%, 차이 {r['diff']:+.4f}%p" for r in rows], rows)

    # C328 ledger accounting
    print("== C328", flush=True)
    led = (Path("/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab") / "projects/coin/ledger.md").read_text(encoding="utf-8")
    lines = [l for l in led.split("\n") if re.match(r"^\| C\d{3} \|", l)]
    n_rows = len(lines) + 1
    passed = [l for l in lines if "**통과**" in l]
    nopas = [l for l in lines if "판별 불가" in l]
    fail = [l for l in lines if "미달" in l]
    # p<0.05 rows among rows with main p value
    ps = []
    for l in lines:
        mnp = re.search(r"p\s*([0-9.]+)", l)
        if mnp:
            try: ps.append(float(mnp.group(1)))
            except: pass
    sig05 = sum(1 for p in ps if p < 0.05)
    info = dict(n_ledger_rows=n_rows, passed=len(passed), undetermined=len(nopas), failed=len(fail),
                rows_with_p=len(ps), p_lt_05=sig05, expected_fp=round(0.05 * 716, 2))
    print(info, flush=True)
    write_meas("C328", "C328_eb1_fp_account", "C328 시행 위양성 회계 측정",
               [f"- 원장 시행 {716}건 기준(현재 원장 줄 {n_rows}). 통과 표시 {len(passed)}건, 판별 불가 {len(nopas)}건, 미달 {len(fail)}건.",
                f"- 원장 줄에서 p값을 읽은 행 {len(ps)}건 중 p<.05는 {sig05}건. 우연 기대치 0.05×716 = 35.8건.",
                "- 대부분 행은 판정 문구만 있어 p값이 없어, 통과 표시 건수를 우연 기대치와 비교한다."], info)

    # C329 option term structure
    print("== C329", flush=True)
    oc = sorted((CACHE / "opt_chain").glob("2026-12-*.csv"))
    recs = []
    for f in oc:
        df = pd.read_csv(f)
        for c in ("mark_iv", "underlying_price"):
            df[c] = pd.to_numeric(df[c], errors="coerce")
        df = df.dropna(subset=["mark_iv", "underlying_price"])
        if df.empty: continue
        S = df["underlying_price"].median()
        df["exp"] = df["instrument_name"].str.split("-").str[1]
        df["strike"] = pd.to_numeric(df["instrument_name"].str.split("-").str[2], errors="coerce")
        df["right"] = df["instrument_name"].str.split("-").str[3]
        exp = df.groupby("exp")
        atms = {}
        for e, g in exp:
            g2 = g.assign(dist=(g["strike"] - S).abs())
            k = g2["dist"].min()
            iv = g2[g2["dist"] == k]["mark_iv"].mean()
            atms[e] = iv
        exps = list(atms)
        if len(exps) >= 2:
            ivs = sorted(atms.items(), key=lambda kv: 0)
            vals = list(atms.values())
            recs.append(dict(date=f.stem, n_exp=len(atms), min_iv=round(min(vals), 2), max_iv=round(max(vals), 2), spread=round(max(vals) - min(vals), 2)))
    mean_sp = round(float(np.mean([r["spread"] for r in recs])), 2) if recs else None
    print(len(recs), mean_sp, recs[-1] if recs else None, flush=True)
    write_meas("C329", "C329_dc2_term_structure", "C329 BTC 옵션 체인 만기별 ATM IV 폭 측정",
               [f"- 스냅숏 {len(recs)}장, 만기별 ATM IV의 최대−최소 폭 평균 {mean_sp} IV포인트.",
                f"- 마지막 스냅숏 {recs[-1] if recs else '없음'}",
                "- 이력이 14일 남짓이라 시계열 전략 판정은 하지 않는다."], recs)

    # C330 overnight session 21->09
    print("== C330", flush=True)
    m = run_sess(21, 9, "주 칸"); v = verdict_of(m)
    sens = [run_sess(20, 8, "20-08 UTC"), run_sess(22, 10, "22-10 UTC"), run_sess(21, 9, "비용 0", zero=True)]
    write_book("C330", "C330_overnight_session", "C330 BTC 야간 시간대(21:00→익일 09:00 UTC) 보유 전략 vs B0", v, m, sens); summary["C330"] = dict(verdict=v, main=m)

    (HERE / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("done", sum(1 for x in summary.values() if x["verdict"] == "통과"), "통과", flush=True)


if __name__ == "__main__":
    main()
