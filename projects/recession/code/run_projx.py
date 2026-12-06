import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import projx as P

def clean(o):
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items() if not k.startswith("_")}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, np.ndarray):
        return clean(o.tolist())
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.integer):
        return int(o)
    return o

rows, series = [], {}

def rule_span(span):
    return lambda s: P.weights_ma(P.ma_f(s["price"], span))

def rule_band(span, band):
    return lambda s: P.weights_ma(P.ma_f(s["price"], span), band)

def rule_mix(a, b):
    def f(s):
        fa, fb = P.ma_f(s["price"], a), P.ma_f(s["price"], b)
        return P.weights_ma(np.nanmean(np.vstack([fa, fb]), axis=0))
    return f

def rule_min(a, b):
    def f(s):
        fa, fb = P.ma_f(s["price"], a), P.ma_f(s["price"], b)
        return P.weights_ma(np.minimum(fa, fb))
    return f

# ---------- 조합 5 ----------
cfg = [(93, "11개국 6개월 창 + 현금 금리", rule_span(6), 343000),
       (94, "6·10개월 창 앙상블", rule_mix(6, 10), 343001),
       (95, "6개월 창 + 청산 밴드 -2%", rule_band(6, 2.0), 343002),
       (96, "6·12개월 최솟값 게이트", rule_min(6, 12), 343003)]
for vid, name, rule, seed in cfg:
    panel = P.panel_account(P.country_pairs(rule))
    ev = P.panel_eval(panel, seed)
    ev.update(id=vid, name=name, batch="A")
    rows.append(ev); series[vid] = panel["r"]
    print("r%d %s | dsr %+.4f p %.4f h %+.4f/%+.4f sr %.4f b0 %.4f cdd %.4f expo %.3f | %s~%s n %d"
          % (vid, name, ev["dsr"], ev["p"], ev["half1"], ev["half2"], ev["sr"], ev["sr_b0"],
             ev["sr_cdd"], ev["expo"], ev["start"], ev["end"], ev["n"]))

ser = P.us()
idx = np.arange(10, len(ser["month"]))
r6 = P.account(ser, P.weights_ma(P.ma_f(ser["price"], 6)), idx)
r10 = P.account(ser, P.weights_ma(P.ma_f(ser["price"], 10)), idx)
r97 = 0.5 * r6 + 0.5 * r10
w97 = 0.5 * P.weights_ma(P.ma_f(ser["price"], 6))[idx] + 0.5 * P.weights_ma(P.ma_f(ser["price"], 10))[idx]
ev = P.evaluate(r97, ser, P.weights_ma(P.ma_f(ser["price"], 10)), idx, seed=343004)
ev.update(id=97, name="6·10개월 계좌 반반 혼합", batch="A", expo=float(w97.mean()))
rows.append(ev); series[97] = r97
print("r97 dsr %+.4f p %.4f sr %.4f b0 %.4f expo %.3f" % (ev["dsr"], ev["p"], ev["sr"], ev["sr_b0"], ev["expo"]))

# ---------- 논문 5 ----------
# r098 Faber 2007: 5자산, 자산별 10개월 SMA, 위면 1/5, 아래면 현금
px = {k: P.month_end(os.path.join(P.RAW, v)) for k, v in P.ETF5.items()}
allm = sorted(set.intersection(*[set(v) for v in px.values()]))
mon = np.array(allm); cashe = P.cash_vec(mon)
nA = len(allm)
expo = np.full(nA, np.nan)
r98 = np.full(nA, np.nan)
for i in range(10, nA - 1):
    on = 0
    acc = 0.0
    for k, s in px.items():
        hist = [s[x] for x in allm[: i + 1]]
        f = 100.0 * np.log(hist[-1] / np.mean(hist[-11:]))
        if f >= 0:
            on += 1
            acc += 0.2 * 100.0 * (s[allm[i + 1]] / s[allm[i]] - 1.0)
    expo[i] = on / 5.0
    r98[i + 1] = acc + (1 - expo[i]) * cashe[i + 1]
keep = np.arange(11, nA)
r98 = r98[keep]; expo = expo[keep]
bench5 = np.array([np.mean([100.0 * (px[k][allm[i]] / px[k][allm[i - 1]] - 1.0) for k in px])
                   for i in keep])
ev = P.evaluate_raw(r98, bench5, cashe[keep], mon[keep], seed=343005, block=60)
ev.update(id=98, name="Faber 10개월 SMA 5자산 배분", batch="B", expo=float(np.nanmean(expo)))
rows.append(ev); series[98] = r98
print("r98 %s | dsr %+.4f p %.4f sr %.4f b0 %.4f expo %.3f | %s~%s n %d"
      % (ev["name"], ev["dsr"], ev["p"], ev["sr"], ev["sr_b0"], ev["expo"], ev["start"], ev["end"], ev["n"]))

# r099 Zakamulin EMA10
w99 = P.weights_ma(P.ema_f(ser["price"], 10))
r99 = P.account(ser, w99, idx)
ev = P.evaluate(r99, ser, w99, idx, seed=343006)
ev.update(id=99, name="Zakamulin 10개월 EMA", batch="B")
rows.append(ev); series[99] = r99
print("r99 dsr %+.4f p %.4f sr %.4f b0 %.4f" % (ev["dsr"], ev["p"], ev["sr"], ev["sr_b0"]))

# r100 다중 창 평균
p0 = ser["price"]
f1 = np.full(len(p0), np.nan); f1[1:] = 100.0 * np.log(p0[1:] / p0[:-1])
f100 = np.nanmean(np.vstack([f1] + [P.ma_f(p0, s) for s in (3, 6, 12)]), axis=0)
w100 = P.weights_ma(f100)
r100 = P.account(ser, w100, idx)
ev = P.evaluate(r100, ser, w100, idx, seed=343007)
ev.update(id=100, name="Levine·Pedersen 다중 창 평균", batch="B")
rows.append(ev); series[100] = r100
print("r100 dsr %+.4f p %.4f sr %.4f b0 %.4f" % (ev["dsr"], ev["p"], ev["sr"], ev["sr_b0"]))

# r101 Antonacci 듀얼 모멘텀: 상대 w∝max(0,z12), 절대 게이트 g=clip(0.5+0.5*zp,0,1)
zmap, smap = {}, {}
for cc in P.MONTHLY:
    s = P.country(cc)
    p_ = s["price"]
    z = np.full(len(p_), np.nan)
    for i in range(13, len(p_)):
        if i >= 24:
            sd = s["x"][i - 24:i].std(ddof=1)
            if sd > 0:
                z[i] = 100.0 * (p_[i] / p_[i - 12] - 1.0) / (sd * np.sqrt(12.0))
    smap[cc] = s
    zmap[cc] = dict(zip([int(x) for x in s["month"]], z))
allm = sorted(set.union(*[set(smap[c]["month"]) for c in P.MONTHLY]))
pm = {c: dict(zip([int(x) for x in smap[c]["month"]], smap[c]["price"])) for c in P.MONTHLY}
cm = {c: dict(zip([int(x) for x in smap[c]["month"]], smap[c]["cash"])) for c in P.MONTHLY}
rows101 = []
for m in allm:
    if m + 1 not in set().union(*[set(pm[c]) for c in pm]):
        continue
    live = [c for c in P.MONTHLY if m in zmap[c] and not np.isnan(zmap[c][m]) and (m + 1) in pm[c] and m in pm[c]]
    if len(live) < 5:
        continue
    vals = np.array([zmap[c][m] for c in live])
    zp = float(vals.mean())
    g = float(np.clip(0.5 + 0.5 * zp, 0.0, 1.0))
    pos = np.array([max(0.0, v) for v in vals]); tot = pos.sum()
    if tot <= 0:
        continue
    share = pos / tot
    xs = np.array([100.0 * (pm[c][m + 1] / pm[c][m] - 1.0) for c in live])
    cs = np.array([float(cm[c][m + 1]) for c in live])
    rows101.append((m + 1, g * float(np.dot(share, xs)) + (1 - g) * float(cs.mean()),
                    float(xs.mean()), float(cs.mean()), g, len(live)))
mon101 = np.array([x[0] for x in rows101])
r101 = np.array([x[1] for x in rows101]); x101 = np.array([x[2] for x in rows101])
c101 = np.array([x[3] for x in rows101]); g101 = np.array([x[4] for x in rows101])
ev = P.evaluate_raw(r101, x101, c101, mon101, seed=343008)
ev.update(id=101, name="Antonacci 듀얼 모멘텀(11개국)", batch="B", expo=float(g101.mean()))
rows.append(ev); series[101] = r101
print("r101 dsr %+.4f p %.4f sr %.4f b0 %.4f expo %.3f n %d" % (ev["dsr"], ev["p"], ev["sr"], ev["sr_b0"], ev["expo"], ev["n"]))

# r102 Kaminski·Lo: f_eff = f6 - 20*rho24
rho = P.autocorr(ser["x"], 24)
fe = P.ma_f(ser["price"], 6) - 20.0 * np.nan_to_num(rho, nan=0.0)
w102 = P.weights_ma(fe)
r102 = P.account(ser, w102, idx)
ev = P.evaluate(r102, ser, w102, idx, seed=343009)
ev.update(id=102, name="Kaminski·Lo 자기상관 조건 스톱", batch="B")
rows.append(ev); series[102] = r102
print("r102 dsr %+.4f p %.4f sr %.4f b0 %.4f" % (ev["dsr"], ev["p"], ev["sr"], ev["sr_b0"]))

adj = P.holm([r_["p"] for r_ in rows])
for r_, a in zip(rows, adj):
    r_["holm"] = float(a)
    ok = r_["dsr"] > 0 and r_["p"] < .05
    ok2 = ok and r_["half1"] > 0 and r_["half2"] > 0
    ok3 = ok2 and r_["sr"] > r_["sr_cdd"]
    r_["verdict"] = "정보 있음" if ok3 else ("미확정" if ok else "정보 없음")

# ESS: 서로 다른 길이를 견디도록 월 키로 맞춰 겹치는 구간의 상관을 쓴다
mkeys = {}
for vid, arr in series.items():
    mm = None
    for r_ in rows:
        if r_["id"] == vid:
            mm = None
    mkeys[vid] = arr
def ess_pairs(series, rows):
    from itertools import combinations
    import numpy as _np
    lens = {r_["id"]: r_["n"] for r_ in rows}
    cs = []
    for a, b in combinations(sorted(series), 2):
        va, vb = series[a], series[b]
        n = min(len(va), len(vb))
        cs.append(float(_np.corrcoef(va[-n:], vb[-n:])[0, 1]))
    m = len(cs)
    rbar = float(_np.mean(cs))
    return max(1.0, min(m, m / (1.0 + (m - 1.0) * max(0.0, rbar)))), rbar
e, rbar = ess_pairs(series, rows)
print("ESS(pairwise)", round(e, 2), "pairs", len(series) * (len(series) - 1) // 2, "mean corr", round(rbar, 4))
print({r_["id"]: (r_["verdict"], round(r_["holm"], 4)) for r_ in rows})
json.dump(clean({"rows": rows, "ess": e, "mean_corr": rbar}),
          open("log/recession-bot/projx_r093_r102.json", "w"), ensure_ascii=False, indent=1)
print("saved")
