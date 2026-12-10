"""e506 독립 점검 — 더미 OLS(lstsq)로 f를 다시 풀고 잔차 지속성·HAC/iid 비를 낸다.

driver.py의 시장 평균 제거 + 2x2 풀이와 다른 경로(풀 더미 최소제곱)로 같은 계수를 얻는지 본다.
판정에는 쓰지 않는다(보고용). 사용: python e506_verify.py
"""
import sys, json
from pathlib import Path
import numpy as np

EXP = Path(__file__).resolve().parents[2] / "projects" / "astro" / "experiments" / "e506_intl_spillover"
sys.path.insert(0, str(EXP))
import driver as D  # noqa: E402


def main():
    dat = D.build()
    n = len(dat["y"])
    K = dat["K"]
    Xd = np.zeros((n, K + 2))
    Xd[np.arange(n), dat["mk"]] = 1.0
    Xd[:, K] = dat["x"]
    Xd[:, K + 1] = dat["U"][dat["ui"]].astype(float)
    beta, *_ = np.linalg.lstsq(Xd, dat["y"], rcond=None)
    resid = dat["y"] - Xd @ beta
    f_lstsq = float(beta[K + 1])
    f_drv = float(D.fit(dat, np.arange(n), dat["U"][dat["ui"]])[0])

    # 잔차 rho1(미국 날짜 순, 시장 안에서)
    order = np.lexsort((dat["ui"], dat["mk"]))
    e = resid[order]
    rho1 = float(np.corrcoef(e[:-1], e[1:])[0, 1])

    # 마스크 계수 하나만 남긴 부분회귀 잔차 u로 iid·HAC SE
    Xn = Xd[:, :K + 1]
    coef_u, *_ = np.linalg.lstsq(Xn, Xd[:, K + 1], rcond=None)
    u = Xd[:, K + 1] - Xn @ coef_u
    uu = float(u @ u)
    s2 = float(resid @ resid) / (n - K - 2)
    se_iid = float(np.sqrt(s2 / uu))
    # HAC (Newey-West, L=30) — 점수 u*e의 자기공분산 합
    g = (u * resid)[order]
    L = 30
    acc = float(g @ g)
    for k in range(1, L + 1):
        w = 1.0 - k / (L + 1.0)
        acc += 2.0 * w * float(g[k:] @ g[:-k])
    se_hac = float(np.sqrt(max(acc, 0.0) / uu ** 2))
    out = dict(f_driver=round(f_drv, 4), f_lstsq=round(f_lstsq, 10),
               diff=float(abs(f_lstsq - f_drv)), resid_rho1=round(rho1, 4),
               se_iid=round(se_iid, 4), se_hac=round(se_hac, 4),
               hac_iid_ratio=round(se_hac / se_iid, 4))
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
