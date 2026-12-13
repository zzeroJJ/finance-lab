"""r226 보조 진단(판정 밖): 청산 달과 모멘텀 크래시 달의 겹침."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))
import projx as P  # noqa: E402
import ma_robust as M  # noqa: E402
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location("r226_cash_leg", os.path.join(HERE, "cash_leg.py"))
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
daily_monthly, RAW, SPAN, START, END = _mod.daily_monthly, _mod.RAW, _mod.SPAN, _mod.START, _mod.END

s = P.us()
mon0 = np.array([int(m) for m in s["month"]])
w0 = M.weights_long(s, span=SPAN, delay=1)
mm = daily_monthly(os.path.join(RAW, "ff_momentum_daily.csv"), "Mom")
rf0 = np.array([float(v) for v in s["cash"]])
keep = [i for i, m in enumerate(mon0) if START <= m <= END and m in mm]
MON = mon0[keep]
W = np.array([float(v) for v in w0[keep]])
RF = rf0[keep]
FAC = np.array([mm[m] for m in MON]) + RF
cash = W < 0.5
order = np.argsort(FAC)
worst10 = set(order[:10].tolist())
worst20 = set(order[:20].tolist())
print("청산 달 %d/%d = %.3f" % (cash.sum(), len(MON), cash.mean()))
print("최악 팩터 10달 중 청산 %d, 20달 중 청산 %d" % (
    sum(1 for i in worst10 if cash[i]), sum(1 for i in worst20 if cash[i])))
print("최악 10달: %s" % [(P.ym(int(MON[i])), round(float(FAC[i]), 2)) for i in order[:10]])
print("팩터 sd 청산 %.3f 투자 %.3f / 평균 청산 %.3f 투자 %.3f" % (
    FAC[cash].std(ddof=1), FAC[~cash].std(ddof=1), FAC[cash].mean(), FAC[~cash].mean()))
print("청산 달 시장 평균 %.3f" % np.array([float(v) for v in s["x"]])[keep][cash].mean())
