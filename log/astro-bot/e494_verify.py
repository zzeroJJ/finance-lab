"""e494 독립 재계산 — 주 driver와 코드 경로를 분리한다.

경로: driver가 /tmp/e494_dump.csv 로 내보낸 (date, d, mask)를 pandas로 다시 읽어
      groupby로 f를 세운다. 주 driver는 numpy 벡터 연산, 이쪽은 pandas 집계다.
      라벨(마스크) 생성은 driver를 신뢰하고, (a) 유니온 항등과 마스크 일수 2,175로 따로 확인했다.
      마스크를 pandas로 다시 적는 판본은 규칙 재현에 실패해(786일) 쓰지 않았다(주입 오류, e494 results §5).
사용: /home/rakazo/venv/bin/python log/astro-bot/e494_verify.py [주 driver f 값]
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

DUMP = Path("/tmp/e494_dump.csv")
df = pd.read_csv(DUMP)
df["date"] = pd.to_datetime(df["date"])
g = df.groupby("mask")["d_bp"].agg(["mean", "count"])
f = g.loc[1, "mean"] - g.loc[0, "mean"]
print("e494 independent verify (pandas groupby)")
print(" n", int(g["count"].sum()), "mask", int(g.loc[1, "count"]),
      "non", int(g.loc[0, "count"]))
print(" f", round(float(f), 8))
# 두 표본 분산으로 iid SE도 따로 센다
v1 = df.loc[df["mask"] == 1, "d_bp"].var(ddof=1)
v0 = df.loc[df["mask"] == 0, "d_bp"].var(ddof=1)
se = np.sqrt(v1 / g.loc[1, "count"] + v0 / g.loc[0, "count"])
print(" se_iid", round(float(se), 6))
if len(sys.argv) > 1:
    print(" diff_vs_driver", round(abs(float(f) - float(sys.argv[1])), 10))
