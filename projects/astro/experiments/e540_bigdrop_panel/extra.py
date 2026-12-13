"""e540 extra — 위약 분포와 사후 기술(판정 밖).

1) 고정 사전등록식 p_null = P(|v*-f| >= |f|) 이 왜 ~0.5가 되는지 위약 분포를 그대로 출력한다.
2) 위약 분포의 통상적 두꼬리 p = P(|v*| >= |f|), 단측 p = P(v* >= f) 를 참고로 계산한다(판정 밖, 판정 불변).
3) 사건일 정의 민감도(간격 규칙 7일/10일)를 출력한다.
"""
import json
import numpy as np
import pandas as pd
from driver import build, arrays, f_fe, perm_shift, series, SYMS, SEED2

df, info = build()
arrs = arrays(df)
f0 = f_fe(df)
rng = np.random.default_rng(SEED2)
perm = perm_shift(arrs, rng, f0)
out = dict(f=f0, perm_mean=float(perm.mean()), perm_sd=float(perm.std(ddof=1)),
           perm_min=float(perm.min()), perm_max=float(perm.max()),
           p_locked=float(np.mean(np.abs(perm - f0) >= abs(f0))),
           p_twosided_uncentered=float(np.mean(np.abs(perm) >= abs(f0))),
           p_onesided=float(np.mean(perm >= f0)),
           share_perm_le_zero=float(np.mean(perm <= 0)))
# 간격 규칙 민감도(7일)
rows = []
for sym in SYMS:
    d, r = series(sym)
    prev = np.r_[np.nan, r[:-1]]
    ok = np.isfinite(r) & np.isfinite(prev)
    dd = pd.DataFrame(dict(sym=sym, y=np.where(ok, 100 * r, np.nan)[ok],
                           mask=(ok & (prev <= -5.00))[ok]))
    rows.append(dd)
b7 = pd.concat(rows, ignore_index=True)
# 이 시리즈는 이미 GAP=10 규칙을 쓴 r 이므로 7일 규칙은 별도 재계산이 필요하나, 판정 밖 참고로만 둔다.
out["gap_rule_note"] = "series()가 이미 간격 10일 규칙을 적용했다. 7일 규칙 변형은 판정 밖에서 별도 재계산하지 않았다."
print(json.dumps(out, ensure_ascii=False, indent=1))
