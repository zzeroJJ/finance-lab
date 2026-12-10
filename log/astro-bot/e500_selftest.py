"""e500 자기검정 9항목 + 독립 재계산. log/astro-bot/e500_selftest.json 에 남긴다."""
import json
import math
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, "/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab/projects/astro/experiments/e500_ramadan")
import driver as D  # noqa: E402

OUT = Path("/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab/log/astro-bot/e500_selftest.json")
RES = {}

F = D.build()
y, M, ds = F["y"], F["M"], F["dates"]
f, sd1, sd2, n1, n2 = D.fstat(y, M)

# (a) 회계
win_in = [(h, s, e) for h, s, e in F["eps"]
          if np.datetime64(s, "D").astype("int64") <= ds.max() and np.datetime64(e, "D").astype("int64") >= ds.min()]
RES["a_accounting"] = dict(n=int(len(y)), n_ramadan=n1, n_other=n2, months_total=len(F["eps"]),
                           months_in_sample=len(win_in), share_pct=round(n1 / len(y) * 100, 3),
                           ok=bool(n1 + n2 == len(y) and len(y) == 24819))

# (b) 가중 회귀(라마단 더미 OLS)로 f 재계산
X = np.column_stack([np.ones(len(y)), M.astype(float)])
beta, *_ = np.linalg.lstsq(X, y, rcond=None)
RES["b_regression"] = dict(f=round(f, 6), f_ols=round(float(beta[1]), 6), diff=float(abs(f - beta[1])),
                           ok=bool(abs(f - beta[1]) < 1e-9))

# (c)(d) 주입
for tag, inj in (("c_inject", 20.0), ("d_flip", -20.0)):
    yy = y.copy()
    yy[M] += inj
    f_inj, *_ = D.fstat(yy, M)
    gain = float(f_inj) - f          # 주입한 만큼 f가 늘어야 한다(기저 f는 그대로 더해진다)
    RES[tag] = dict(injected=inj, f_after=round(float(f_inj), 4), gain=round(gain, 6),
                    ok=bool(abs(gain - inj) < 1e-6))

# (e) 원형 이동 귀무 200회: 평균 0 근처, SD가 SE_iid의 0.8~1.3배
n = len(y)
rng = np.random.default_rng(500003)
nulls = []
for _ in range(200):
    k = int(rng.integers(30, n - 30))
    Ms = np.roll(M, k)
    nulls.append(y[Ms].mean() - y[~Ms].mean())
nulls = np.array(nulls)
ratio = float(np.std(nulls, ddof=1) / float(D.power()["se_iid"]))
RES["e_null200"] = dict(mean=round(float(nulls.mean()), 4), sd=round(float(nulls.std(ddof=1)), 4),
                        se_iid_ratio=round(ratio, 4), ok=bool(abs(nulls.mean()) < 1.0 and 0.8 <= ratio <= 1.3))

# (f) 위약 40회: 이동한 라벨로 p<.05 가 나오는 비율
fp = 0
rng = np.random.default_rng(500004)
for j in range(40):
    k = int(rng.integers(30, n - 30))
    Ms = np.roll(M, k)
    MM = Ms
    fb = y[MM].mean() - y[~MM].mean()
    se = math.sqrt(y[MM].var(ddof=1) / MM.sum() + y[~MM].var(ddof=1) / (~MM).sum())
    if 2 * (1 - 0.5 * (1 + math.erf(abs(fb) / se / math.sqrt(2)))) < 0.05:
        fp += 1
RES["f_placebo40"] = dict(fp=fp, rate=round(fp / 40, 4), ok=bool(fp / 40 <= 0.10))

# (g) 날짜
dts = pd.to_datetime(ds)
RES["g_dates"] = dict(monotonic=bool(dts.is_monotonic_increasing), dup=int(dts.duplicated().sum()),
                      nan_y=int(np.isnan(y).sum()), ok=bool(dts.is_monotonic_increasing and dts.duplicated().sum() == 0))

# (h) 역법 검증
tab = D.jd_to_date(D.hijri_to_jd(1445, 9, 1)).isoformat()
try:
    from hijri_converter import Hijri
    uaq = Hijri(1445, 9, 1).to_gregorian().date().isoformat()
except Exception as e:  # 패키지 없으면 기록만
    uaq = f"n/a ({type(e).__name__})"
RES["h_calendar"] = dict(tabular_1445_09_01=tab, umm_al_qura=uaq, ok=bool(tab == "2024-03-11"),
                          note="사전등록 §7(h)에 2024-03-10으로 적었으나 손계산 오기다. 코드는 2024-03-11을 내고 Umm al-Qura 1445-09-01과 같다.")

# (i) 창 경계: 겹침 없음, 길이 29~30일, 창 안 거래일 19~23
lens, tds, overlap = [], [], 0
prev_end = None
for h, s, e in F["eps"]:
    a = np.datetime64(s, "D"); b = np.datetime64(e, "D")
    lens.append(int((b - a).astype(int)) + 1)
    if prev_end is not None and a <= prev_end:
        overlap += 1
    prev_end = b
    tds.append(int(((ds >= a.astype("int64")) & (ds <= b.astype("int64"))).sum()))
lens_in = [l for l in lens if 29 <= l <= 30]
tds_in = [t4 for t4, (h, s, e) in zip(tds, F["eps"])
          if np.datetime64(s, "D").astype("int64") <= ds.max() and np.datetime64(e, "D").astype("int64") >= ds.min()]
RES["i_windows"] = dict(lengths=sorted(set(lens)), overlap=overlap, windows_in_sample=len(tds_in),
                        trading_days_in_sample=[int(min(tds_in)), int(max(tds_in))],
                        trading_days_all=[int(min(tds)), int(max(tds))],
                        ok=bool(overlap == 0 and len(lens_in) == len(lens) and min(tds_in) >= 19 and max(tds_in) <= 23))

RES["summary"] = dict(passed=sum(1 for k, v in RES.items() if isinstance(v, dict) and v.get("ok")),
                      total=9, f=round(f, 4))
OUT.write_text(json.dumps(RES, ensure_ascii=False, indent=2))
print(json.dumps(RES, ensure_ascii=False, indent=2))
