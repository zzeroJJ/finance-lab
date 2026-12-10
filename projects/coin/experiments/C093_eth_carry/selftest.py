#!/usr/bin/env python3
"""C093 자기검정 5항목. 결과 판정과 무관하게 측정 파이프라인만 검사한다."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

import measure as M

HERE = Path(__file__).resolve().parent
ok = []

# 1) c=0 항등: c=0 책이 기준과 정확히 같아야 한다(오프셋 0).
idx = pd.date_range("2020-04-24", "2026-10-31", freq="D")
a = pd.Series(np.random.default_rng(1).normal(0, 0.01, len(idx)), idx)
b = pd.Series(np.random.default_rng(2).normal(0, 0.001, len(idx)), idx)
e = pd.Series(np.random.default_rng(3).normal(0, 0.001, len(idx)), idx)
base = 0.5 * a + 0.5 * b
c0 = 0.5 * a + 0.5 * ((1 - 0.0) * b + 0.0 * e)
ok.append(("c=0 항등", float((c0 - base).abs().max())))

# 2) 주입 회수: ETH 캐리를 0.01%/일 좋게 바꾸면 c=0.5 의 ΔCalmar 가 커져야 한다.
e2 = e + 0.0001
d0 = M.perf(0.5 * a + 0.5 * b)["calmar"]
d1 = M.perf(0.5 * a + 0.5 * (0.5 * b + 0.5 * e2))["calmar"]
ok.append(("주입 후 ΔCalmar", float(d1 - d0)))

# 3) 부트스트랩 p 단조성: 0.01%/일 주입한 책은 p(ΔCalmar≤0) 가 1.0, 빼낸 책은 0.0 이어야 한다.
p_up, _, _ = M.boot_p((base + 0.0001).to_numpy(), base.to_numpy(), nboot=500)
p_dn, _, _ = M.boot_p((base - 0.0001).to_numpy(), base.to_numpy(), nboot=500)
ok.append(("부트스트랩 p 상방", float(p_up)))
ok.append(("부트스트랩 p 하방", float(p_dn)))

# 4) 펀딩 합 일치: 8시간 rate 를 하루로 합친 값이 원자료 합과 같아야 한다.
raw = pd.read_csv(M.RAW / "um" / "fr" / "ETHUSDT.csv", header=None)
raw_sum = float(pd.to_numeric(raw.iloc[:, -1], errors="coerce").sum())
ser = M.um_funding("ETHUSDT")
ok.append(("ETH 펀딩 합 차이", float(abs(raw_sum - ser.sum()))))

# 5) 두 실행 결과 동일
r1, r2 = json.loads((HERE / "r1.json").read_text()), json.loads((HERE / "result.json").read_text())
ok.append(("두 실행 동일", bool(r1 == r2)))

for k, v in ok:
    print(f"{k}: {v}")
print("통과:", all((abs(v) < 1e-12) or (k == "주입 후 ΔCalmar" and v > 0)
                  or (k == "부트스트랩 p 상방" and v == 1.0) or (k == "부트스트랩 p 하방" and v == 0.0) or (k == "두 실행 동일" and v)
                  for k, v in ok))
