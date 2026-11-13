"""d001: NBER 침체 국면을 기준선으로 삼아 (1) 국면별 주가 경로, (2) 신호별 포착 시점과 거짓 경보를 기술한다.

탐색적 기술 통계다. 등급 없음, 가설 검정 없음, 사전등록 대상 아님.
입력은 공유 저장소 data/raw 의 원자료만 쓴다. 출력은 표준출력.
"""
import csv
import os
import statistics
from datetime import date

RAW = os.path.join(os.path.dirname(__file__), "..", "..", "..", "data", "raw")


def p(name):
    return os.path.join(RAW, name)


def ym(s):
    y, m = s[:7].split("-")
    return int(y) * 12 + int(m) - 1


def ym_str(k):
    return f"{k // 12:04d}-{k % 12 + 1:02d}"


def read_fred_monthly(name, col):
    out = {}
    with open(p(name), newline="") as f:
        for r in csv.DictReader(f):
            v = r[col].strip()
            if v in ("", "."):
                continue
            out[ym(r["observation_date"])] = float(v)
    return out


def read_fred_daily(name, col):
    out = {}
    with open(p(name), newline="") as f:
        for r in csv.DictReader(f):
            v = r[col].strip()
            if v in ("", "."):
                continue
            d = r["observation_date"]
            out[date(int(d[:4]), int(d[5:7]), int(d[8:10]))] = float(v)
    return out


def read_ff_daily():
    rows = []
    with open(p("ff_factors_daily.csv"), newline="") as f:
        seen = False
        for r in csv.reader(f):
            if not r:
                continue
            if r[0].strip() == "":
                seen = True
                continue
            if not seen or len(r) < 5:
                continue
            try:
                d = r[0].strip()
                rows.append((date(int(d[:4]), int(d[4:6]), int(d[6:8])),
                             float(r[1]), float(r[4])))
            except ValueError:
                continue
    return rows


def read_shiller():
    out = {}
    with open(p("shiller_ie_data_monthly.csv"), newline="") as f:
        for r in csv.DictReader(f):
            try:
                out[ym(r["month"].strip())] = float(r["sp_price"])
            except (ValueError, KeyError):
                continue
    return out


# ---------- NBER 국면 ----------
usrec = read_fred_monthly("usrec_fred.csv", "USREC")
ks = sorted(usrec)
episodes = []
cur = None
for k in ks:
    if usrec[k] == 1 and cur is None:
        cur = k
    elif usrec[k] != 1 and cur is not None:
        episodes.append((cur, k - 1))
        cur = None
if cur is not None:
    episodes.append((cur, ks[-1]))
episodes = [(s, e) for s, e in episodes if e - s + 1 >= 2]
print("NBER 국면(2개월 이상):", len(episodes), ym_str(episodes[0][0]), "~", ym_str(episodes[-1][0]))

shiller = read_shiller()
ff = read_ff_daily()

tr = {}
for d, mktrf, rf in ff:
    k = d.year * 12 + d.month - 1
    tr[k] = tr.get(k, 1.0) * (1 + (mktrf + rf) / 100.0)
trk = sorted(tr)
print("총수익 지수:", ym_str(trk[0]), "~", ym_str(trk[-1]))

print("\n== 국면별 주가 경로 (Shiller 월별 주가) ==")
print("시작,종료,길이,고점월,하락률,고점→저점개월,저점-종료월,회복개월")
rows = []
for s, e in episodes:
    if s - 1 < min(shiller) or e + 12 > max(shiller):
        continue
    peak = s - 1
    base = shiller.get(peak)
    if base is None:
        continue
    win = [(k, shiller[k]) for k in range(s, min(e + 12, max(shiller)) + 1) if k in shiller]
    if not win:
        continue
    tk, tv = min(win, key=lambda x: x[1])
    rec = None
    for k in range(tk, min(tk + 60, max(shiller)) + 1):
        if k in shiller and shiller[k] >= base:
            rec = k - tk
            break
    rows.append((s, e, e - s + 1, peak, tv / base - 1, tk - peak, tk - e, rec))
    print(f"{ym_str(s)},{ym_str(e)},{e-s+1},{ym_str(peak)},{tv/base*100-100:.1f}%,{tk-peak},{tk-e:+d},{rec}")

dds = [r[4] for r in rows]
print(f"\n국면 {len(rows)}개, 평균 하락 {statistics.mean(dds)*100:.1f}%, 중앙 {statistics.median(dds)*100:.1f}%")
print(f"저점이 침체 종료 전: {sum(1 for r in rows if r[6] < 0)}/{len(rows)}")
print(f"고점→저점 개월 중앙: {statistics.median([r[5] for r in rows])}")

print("\n== 실제 주가 고점 위치 (NBER 고점월 기준) ==")
offs = []
for s, e in episodes:
    peak = s - 1
    win = [(k, shiller[k]) for k in range(peak - 15, peak + 4) if k in shiller]
    if not win:
        continue
    hk, hv = max(win, key=lambda x: x[1])
    offs.append(hk - peak)
print(f"오프셋 중앙 {statistics.median(offs):+.1f}개월, 주가가 먼저 {sum(1 for o in offs if o < 0)}/{len(offs)}")

paid = []
for s_, e_ in episodes:
    peak = s_ - 1
    win = [(k, shiller[k]) for k in range(peak - 15, peak + 1) if k in shiller]
    if not win or peak not in shiller:
        continue
    hk, hv = max(win, key=lambda x: x[1])
    paid.append(shiller[peak] / hv - 1)
print(f"\n== 시작월까지 이미 지불한 하락: 국면 {len(paid)}개, 평균 {statistics.mean(paid)*100:.1f}%, 중앙 {statistics.median(paid)*100:.1f}%, -10% 이상 {sum(1 for v in paid if v <= -0.10)}/{len(paid)}")

print("\n== 월별 시장 총수익: 침체 vs 확장 ==")
inrec = {}
for s, e in episodes:
    for k in range(s, e + 1):
        inrec[k] = True
for label, want in (("침체", True), ("확장", False)):
    vals = [tr[k] - 1 for k in trk if inrec.get(k, False) == want]
    if vals:
        print(f"{label}: {len(vals)}개월, 평균 {statistics.mean(vals)*100:.2f}%/월, 중앙 {statistics.median(vals)*100:.2f}%, 음수 {sum(1 for v in vals if v < 0)/len(vals)*100:.0f}%")


def monthly_min(series):
    out = {}
    for k, v in series.items():
        kk = ym(k) if isinstance(k, str) else k.year * 12 + k.month - 1
        out[kk] = min(out.get(kk, 9e9), v)
    return out


def triggers(flags, blackout=6):
    out, last = [], None
    for k in sorted(flags):
        if flags[k] and (last is None or k - last >= blackout):
            out.append(k)
            last = k
    return out


def evaluate(name, trig, horizon=24, valid_from=None):
    starts = [s for s, e in episodes]
    hits, leads, fp = 0, [], 0
    for t in trig:
        if valid_from is not None and t < valid_from:
            continue
        nxt = [s for s in starts if t <= s <= t + horizon]
        if nxt:
            hits += 1
            leads.append(nxt[0] - t)
        else:
            fp += 1
    lo = valid_from if valid_from is not None else min(starts)
    base = [s for s in starts if lo <= s <= max(starts)]
    cov = sum(1 for s in base if any(s - horizon <= t <= s for t in trig))
    med = statistics.median(leads) if leads else float("nan")
    print(f"{name}: 트리거 {hits+fp}, 적중 {hits}, 거짓 {fp}, 표본 내 포착 {cov}/{len(base)}, 선행 중앙 {med:.0f}개월")


print("\n== 신호별 포착 (트리거 후 24개월 내 침체 시작) ==")
dgs10 = read_fred_daily("DGS10.csv", "DGS10")
dtb3 = read_fred_daily("dtb3_fred.csv", "DTB3")
spo = monthly_min({d: dgs10[d] - dtb3[d] for d in dgs10 if d in dtb3})
evaluate("10Y-3M 역전", triggers({k: v < 0 for k, v in spo.items()}), valid_from=ym("1962-01"))

t2o = monthly_min(read_fred_daily("t10y2y_fred.csv", "T10Y2Y"))
evaluate("10Y-2Y 역전", triggers({k: v < 0 for k, v in t2o.items()}), valid_from=ym("1976-06"))

un = read_fred_monthly("unrate_fred.csv", "UNRATE")
unk = sorted(un)
sahm = {}
for i, k in enumerate(unk):
    lo = min(un[x] for x in unk[max(0, i - 11):i + 1])
    sahm[k] = un[k] >= lo + 0.5
evaluate("SAHM(12개월 최저+0.5pp)", triggers(sahm), valid_from=ym("1949-01"))

shk = sorted(shiller)
for thr in (10, 20):
    sig = {}
    for i, k in enumerate(shk):
        hi = max(shiller[x] for x in shk[max(0, i - 12):i + 1])
        sig[k] = shiller[k] <= hi * (1 - thr / 100.0)
    evaluate(f"주가 12개월 고점 -{thr}%", triggers(sig), valid_from=ym("1871-03"))

baao = monthly_min(read_fred_daily("baa10y_fred.csv", "BAA10Y"))
baak = sorted(baao)
bsig = {}
for i, k in enumerate(baak):
    lo = min(baao[x] for x in baak[max(0, i - 11):i + 1])
    bsig[k] = baao[k] >= lo + 0.8
evaluate("BAA-10Y 12개월 최저+0.8pp", triggers(bsig), valid_from=ym("1986-02"))
