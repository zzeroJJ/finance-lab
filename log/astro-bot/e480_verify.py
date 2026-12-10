"""e480 독립 재계산 — 주 통계량, 길이 항등(사전등록 §7(e) 문구 오류 정정), 에피소드 비용 회계.

driver.py를 import하지 않고 pandas 없이 따로 읽어 다시 센다.
"""
import csv, json, math
from pathlib import Path
import numpy as np

ROOT = Path.home() / "bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab"
RAW = ROOT / "data/raw"
NAMES9_KEYS = None

# --- 마스크는 e458 driver의 정의를 그대로 쓰되, 여기서는 결과 CSV의 마스크일을 쓰지 않고
#     다시 만들 수 없으므로(단위 정의가 여러 파일에 흩어져 있다) e458 build를 부른다.
import importlib.util
def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m

E = imp("e458d", ROOT / "projects/astro/experiments/e458_phpre_book_marginal/driver.py")
dates, r_bp, m, rfb, sha_sp, miss = E.build()
names = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
U = np.zeros(len(dates), bool)
for k in names:
    U |= m[k]
prev = np.r_[False, U[:-1]]

# --- TR 수익 직접 읽기
tr = list(csv.DictReader(open(RAW / "sp500_tr_yahoo_1d.csv")))
d_tr = [row["date"] for row in tr[1:]]
c_tr = np.array([float(row["close"]) for row in tr])
r_tr = np.diff(np.log(c_tr)) * 1e4

pos = {d: i for i, d in enumerate(dates.astype("datetime64[D]").astype(str))}
sel = [i for i, d in enumerate(d_tr) if d >= "1988-01-05" and d <= "2026-10-22"]
y = np.array([r_tr[i] - rfb[pos[d_tr[i]]] for i in sel])
Ua = np.array([U[pos[d_tr[i]]] for i in sel])
Pa = np.array([prev[pos[d_tr[i]]] for i in sel])

cont = y[Ua & Pa]
fresh = y[Ua & ~Pa]
f = cont.mean() - fresh.mean()

# --- 길이 항등(정정): 에피소드 수 × 길이 합 = 마스크일 수
L = np.zeros(len(dates), int)
i = 0
while i < len(dates):
    if U[i]:
        j = i
        while j + 1 < len(dates) and U[j + 1]:
            j += 1
        L[i:j + 1] = j - i + 1
        i = j + 1
    else:
        i += 1
ep_days = sum(L[i] for i in np.where(U & ~prev)[0])
n_ep = int((Ua & ~Pa).sum())

# --- 에피소드 비용 회계: 에피소드 1회 = 0.4단위 왕복
dW = 0.4
ep_sum = []
for st in np.where(Ua & ~Pa)[0]:
    e = st
    tot = 0.0
    while e < len(Ua) and Ua[e]:
        tot += y[e]
        e += 1
    ep_sum.append(tot)
ep_sum = np.array(ep_sum)
out = dict(
    f_independent=float(f), n_cont=int(len(cont)), n_fresh=int(len(fresh)),
    mean_cont=float(cont.mean()), mean_fresh=float(fresh.mean()),
    episode_len_partition=int(ep_days), n_mask=int(U.sum()),
    n_episodes=int(n_ep),
    mean_episode_days=float(np.mean([sum(1 for _ in [])]) if False else 0.0),
    ep_premium_bp=float(dW * ep_sum.mean()),
    ep_days_mean=float(np.mean([np.sum(Ua[st:st + 8]) for st in np.where(Ua & ~Pa)[0]])),
)
# 에피소드 길이 평균(정확히): 마스크일 수 / 에피소드 수 (1988 창)
out["ep_days_mean"] = float(Ua.sum() / n_ep)
for c in (2.0, 5.0, 10.0):
    out[f"net_at_{int(c)}bp"] = float(dW * ep_sum.mean() - dW * 2 * c)
print(json.dumps(out, indent=1, ensure_ascii=False))
