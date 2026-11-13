"""d002: 예측 지표 조사 보조 계산. (A) 태양 흑점과 주가, (B) 신호별 이후 12개월 낙폭.

탐색적 기술 통계다. 등급 없음, 가설 검정 없음, 사전등록 대상 아님.
주가 원자료는 공유 저장소 data/raw, 흑점은 SILSO 월별 총흑점수(SILSO SN_ms_tot_V2.0.csv)를
/tmp/sunspot.csv 로 받아 쓴다. 받는 명령:
  curl -sS -o /tmp/sunspot.csv https://www.sidc.be/SILSO/DATA/SN_ms_tot_V2.0.csv
"""
import csv
import os
import statistics

RAW = os.path.join(os.path.dirname(__file__), "..", "..", "..", "data", "raw")
SUN = "/tmp/sunspot.csv"


def p(name):
    return os.path.join(RAW, name)


def ym(s):
    y, m = s[:7].split("-")
    return int(y) * 12 + int(m) - 1


def ym_str(k):
    return f"{k // 12:04d}-{k % 12 + 1:02d}"


def read_fred(path, col, monthly):
    out = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            v = r[col].strip()
            if v in ("", "."):
                continue
            out[ym(r["observation_date"])] = float(v)
    return out


def corr(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    sxx = sum((a - mx) ** 2 for a in xs) ** 0.5
    syy = sum((b - my) ** 2 for b in ys) ** 0.5
    return sxy / (sxx * syy) if sxx and syy else float("nan")


def main():
    # --- 주가 (Shiller 월별 명목, 실질) ---
    sp, cpi = {}, {}
    with open(p("shiller_ie_data_monthly.csv"), newline="") as f:
        for r in csv.DictReader(f):
            k = ym(r["month"])
            if r["sp_price"].strip():
                sp[k] = float(r["sp_price"])
            if r["cpi"].strip():
                cpi[k] = float(r["cpi"])
    real = {k: sp[k] / cpi[k] for k in sp if k in cpi}

    # --- 흑점 ---
    ssn = {}
    with open(SUN, newline="") as f:
        for r in csv.reader(f, delimiter=";"):
            if len(r) < 5:
                continue
            y, m, v = int(r[0]), int(r[1]), float(r[3])
            if v < 0:
                continue
            ssn[y * 12 + m - 1] = v

    # 13개월 중심 이동평균
    ks = sorted(ssn)
    sm = {}
    for i, k in enumerate(ks):
        if i >= 6 and i < len(ks) - 6:
            window = [ssn[ks[j]] for j in range(i - 6, i + 7)]
            sm[k] = sum(window) / 13

    print("== A. 태양 흑점과 주가 (SILSO 월별, Shiller 명목 월평균) ==")
    print(f"흑점 관측 {len(ssn):,}개월 {ym_str(min(ks))}~{ym_str(max(ks))}")
    print(f"13개월 평활 {len(sm):,}개월")

    # 월수익률
    ret = {}
    for k in sorted(sp):
        if k - 1 in sp and sp[k - 1] > 0:
            ret[k] = sp[k] / sp[k - 1] - 1
    both = [k for k in ret if k in ssn]
    both.sort()
    print(f"겹치는 달 {len(both):,}개 {ym_str(both[0])}~{ym_str(both[-1])}")

    for label, off in (("동월", 0), ("12개월 뒤", 12), ("24개월 뒤", 24)):
        xs = [ssn[k] for k in both if k + off in ret]
        ys = [ret[k + off] for k in both if k + off in ret]
        print(f"  상관(흑점 수준, {label} 월수익) r={corr(xs, ys):+.3f} (n={len(xs):,})")

    # 흑점 5분위별 연수익
    years = {}
    for k in both:
        years.setdefault(k // 12, []).append((ssn[k], ret[k]))
    yr_rows = []
    for y, rows in years.items():
        if len(rows) >= 10:
            yr_rows.append((sum(a for a, _ in rows) / len(rows), sum(b for _, b in rows)))
    yr_rows.sort()
    q = len(yr_rows) // 5
    print(f"  연 단위 {len(yr_rows)}개, 흑점 5분위별 평균 연수익:")
    for i in range(5):
        seg = yr_rows[i * q:(5 * q) if i == 4 else (i + 1) * q]
        print(f"    5분위{i+1} 흑점평균 {sum(a for a,b in seg)/len(seg):6.1f} -> 연수익 {sum(b for a,b in seg)/len(seg)*100:+6.2f}%")

    # 상승기/하강기
    rise, fall = [], []
    for k in both:
        if k in sm and k - 6 in sm:
            (rise if sm[k] > sm[k - 6] else fall).append(ret[k])
    print(f"  흑점 상승기 {len(rise):,}개월 평균 {statistics.mean(rise)*100:+.3f}%/월, "
          f"하강기 {len(fall):,}개월 {statistics.mean(fall)*100:+.3f}%/월")

    # 흑점 극대와 NBER 국면 시작
    usrec = read_fred(p("usrec_fred.csv"), "USREC", True)
    uk = sorted(usrec)
    starts = [k for i, k in enumerate(uk) if usrec[k] == 1 and (i == 0 or usrec[uk[i-1]] == 0)]
    peaks = []
    sk = sorted(sm)
    for i, k in enumerate(sk):
        if 96 <= i < len(sk) - 96:
            win = [sm[sk[j]] for j in range(i - 96, i + 97)]
            if sm[k] == max(win):
                if not peaks or k - peaks[-1] > 60:
                    peaks.append(k)
    peaks = [k for k in peaks if 1870 <= k // 12 <= 2026]
    print(f"  흑점 극대 {len(peaks)}회: {', '.join(ym_str(k) for k in peaks)}")
    near = [s for s in starts if s >= 1870]
    hit = [s for s in near if any(abs(s - pk) <= 12 for pk in peaks)]
    print(f"  1870년 이후 국면 시작 {len(near)}개 중 흑점 극대 ±12개월 안: {len(hit)}개")

    # --- B. 신호별 이후 12개월 낙폭 ---
    print()
    print("== B. 신호별 이후 12개월 주가 경로 (Shiller 명목 월평균) ==")
    dgs10 = read_fred(p("DGS10.csv"), "DGS10", False)
    dtb3 = read_fred(p("DTB3.csv"), "DTB3", False)
    t2 = read_fred(p("t10y2y_fred.csv"), "T10Y2Y", False)
    unrate = read_fred(p("unrate_fred.csv"), "UNRATE", True)
    baa = read_fred(p("baa10y_fred.csv"), "BAA10Y", False)

    def month_last(d):
        out = {}
        for k, v in sorted(d.items()):
            out[k // 12 * 12 + (k % 12)] = v
        return out

    def spread_3m10y():
        out = {}
        for k in dtb3:
            if k in dgs10:
                out[k] = dgs10[k] - dtb3[k]
        return out

    def fwd(k):
        """이후 12개월 수익과 최대 낙폭(월평균 기준)."""
        if k not in sp or sp[k] <= 0:
            return None
        path = [sp[j] / sp[k] - 1 for j in range(k + 1, k + 13) if j in sp]
        if len(path) < 12:
            return None
        return path[-1], min(path)

    def summarize(name, trig_dates, start=None):
        rows = []
        for k in trig_dates:
            if start and k < start:
                continue
            r = fwd(k)
            if r:
                rows.append(r)
        if not rows:
            print(f"  {name}: 표본 없음")
            return
        rets = [a for a, _ in rows]
        dds = [b for _, b in rows]
        print(f"  {name:34s} n={len(rows):4d}  12개월 수익 {statistics.mean(rets)*100:+6.2f}%  "
              f"최대낙폭 평균 {statistics.mean(dds)*100:+6.2f}%  최악 {min(dds)*100:+6.2f}%")

    base = [k for k in sorted(sp) if fwd(k) and k >= ym("1871-02")]
    rets = [fwd(k)[0] for k in base]
    dds = [fwd(k)[1] for k in base]
    print(f"  {'무조건부(1871~)':34s} n={len(base):4d}  12개월 수익 {statistics.mean(rets)*100:+6.2f}%  "
          f"최대낙폭 평균 {statistics.mean(dds)*100:+6.2f}%  최악 {min(dds)*100:+6.2f}%")

    def triggers(series, cond, key=fwd):
        out, last = [], -999
        for k in sorted(series):
            if cond(series, k) and k - last >= 6:
                out.append(k)
                last = k
        return out

    s3 = spread_3m10y()
    summarize("10Y-3M 역전(월말)", triggers(s3, lambda s, k: s[k] < 0), ym("1962-01"))
    summarize("10Y-2Y 역전(월말)", triggers(t2, lambda s, k: s[k] < 0), ym("1976-06"))
    summarize("SAHM 0.5pp", triggers(unrate, lambda s, k: k - 12 >= min(s) and
                                     s[k] >= min(s[j] for j in range(k - 12, k + 1) if j in s) + 0.5),
              ym("1949-01"))
    summarize("BAA10Y 12개월 최저 +0.8pp", triggers(baa, lambda s, k: k - 12 >= min(s) and
                                                    s[k] >= min(s[j] for j in range(k - 12, k + 1) if j in s) + 0.8),
              ym("1986-01"))

    def dd_trig(s, k, x):
        hi = max((s[j] for j in range(k - 12, k + 1) if j in s), default=None)
        return hi is not None and s[k] <= hi * (1 - x)

    for x in (0.10, 0.15, 0.20):
        summarize(f"직전 12개월 고점 -{int(x*100)}%", triggers(sp, lambda s, k, x=x: dd_trig(s, k, x)), ym("1871-01"))

    # 흑점 하강 국면
    summarize("흑점 12개월 하락 (평활)", triggers(sm, lambda s, k: k - 12 in s and s[k] < s[k - 12]), ym("1871-01"))

    # extremes
    print()
    print("== C. 하락률 규칙의 비용 구조 (1871~, 명목 월평균) ==")
    for x in (0.10, 0.15, 0.20):
        tr = triggers(sp, lambda s, k, x=x: dd_trig(s, k, x), )
        tr = [k for k in tr if k >= ym("1871-01")]
        n = len(tr)
        print(f"  -{int(x*100)}% 규칙 켜진 달 {n}개, 평균 {n/ (2026-1871) /12 * 12:.2f}회/년" if False else
              f"  -{int(x*100)}% 규칙: 켜진 달 {n}개 / {2026-1871}년 = {n/(2026-1871):.2f}회/년")


if __name__ == "__main__":
    main()
