"""C011 p_boot 정정 — 중심을 0으로 옮긴 귀무 부트스트랩.

`run.boot_sr`은 표본을 그대로 재표집해 분포가 표본 SR에 중심을 두었다. 그래서
P(boot >= obs)가 0.5 근처로 눌리고, 반대로 p_main은 부풀었다. 여기서는 수익에서
평균을 빼고 블록 재표집해 귀무 분포를 만들고 관측 SR과 비교한다.
"""
import numpy as np
import pandas as pd

ANN = 365.0
BLOCK = 21
B = 10000
SEED = 20261117

d = pd.read_csv("/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/"
                "projects/coin/experiments/C011/book_daily.csv", index_col=0, parse_dates=True)
r = d["net"].to_numpy(float)
obs = r.mean() / r.std(ddof=1) * np.sqrt(ANN)
x = r - r.mean()
n = len(x)
rng = np.random.default_rng(SEED)
out = np.empty(B)
for b in range(B):
    st = rng.integers(0, n, int(np.ceil(n / BLOCK)))
    idx = ((st[:, None] + np.arange(BLOCK)[None, :]) % n).ravel()[:n]
    s = x[idx]
    out[b] = s.mean() / s.std(ddof=1) * np.sqrt(ANN)
p = float((out >= obs).mean())
print(f"obs SR {obs:+.4f}  null-boot p {p:.4f}  q95 {np.quantile(out, .95):+.3f}  "
      f"q99 {np.quantile(out, .99):+.3f}  n {n}")
# 승법 중심(표본 SR 근처) 버전도 같은 자리에서 재현해 두 값의 차이를 남긴다
rng = np.random.default_rng(SEED)
old = np.empty(B)
for b in range(B):
    st = rng.integers(0, n, int(np.ceil(n / BLOCK)))
    idx = ((st[:, None] + np.arange(BLOCK)[None, :]) % n).ravel()[:n]
    s = r[idx]
    old[b] = s.mean() / s.std(ddof=1) * np.sqrt(ANN)
print(f"이전 방식(중심 안 옮김) p {(old >= obs).mean():.4f}  평균 {old.mean():+.4f}")
