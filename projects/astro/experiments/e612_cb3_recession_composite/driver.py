"""e612 — Cb3 경기침체 예측 종합: 다음 12개월 안에 침체가 오는 달은 기간스프레드·실업률 변화·청구 변화의 종합 점수가 높은가.

S = (−z(T10Y2Y) + z(Δ12 UNRATE) + z(Δ12 ln ICSA)) / 3 (확장창 z, 직전 60개월 이상).
f = mean(S | 12개월 안 침체 있음) − mean(S | 없음), SD 단위.
자료: t10y2y_fred.csv (1976-06~), unrate_fred.csv (1948-01~), icsa_fred.csv (1967-01~), usrec_fred.csv.
겹침(12개월)을 반영해 12개월 블록 부트로 SE를 낸다.

사용: python driver.py [power|main|sens|selftest]
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
RAW = ROOT / "data/raw"
TN = RAW / "t10y2y_fred.csv"
UN = RAW / "unrate_fred.csv"
IC = RAW / "icsa_fred.csv"
REC = RAW / "usrec_fred.csv"

START, END = "1981-06", "2025-11"
HALF = "2003-07"
DELTA = 0.50
K_MDE, BLOCK, B = 2.8, 12, 2000
SEED_B = 612001


def monthly_last(path, col):
    d = pd.read_csv(path)
    d["d"] = pd.to_datetime(d["observation_date"])
    d = d.dropna(subset=[col]).sort_values("d")
    d["m"] = d["d"].dt.to_period("M")
    return d.groupby("m")[col].last()


def expanding_z(s, min_obs=60):
    prev = s.shift(1).expanding(min_periods=min_obs)
    mu = prev.mean()
    sd = prev.std(ddof=1)
    return (s - mu) / sd


def load():
    tn = monthly_last(TN, "T10Y2Y")
    un = monthly_last(UN, "UNRATE")
    ic = monthly_last(IC, "ICSA")
    rec = monthly_last(REC, "USREC")
    idx = pd.period_range(min(tn.index[0], un.index[0], ic.index[0]), max(tn.index[-1], un.index[-1], ic.index[-1], rec.index[-1]), freq="M")
    df = pd.DataFrame(index=idx)
    df["T10Y2Y"] = tn
    df["UNRATE"] = un
    df["ICSA"] = ic
    df["USREC"] = rec
    df["du12"] = (df["UNRATE"] - df["UNRATE"].shift(12)) * 100.0
    df["dcl12"] = 100.0 * np.log(df["ICSA"] / df["ICSA"].shift(12))
    df["z_spread"] = expanding_z(df["T10Y2Y"] * 100.0)
    df["z_du"] = expanding_z(df["du12"])
    df["z_claims"] = expanding_z(df["dcl12"])
    df["S"] = (-df["z_spread"] + df["z_du"] + df["z_claims"]) / 3.0
    # 12개월 앞 침체 존재 여부 (t+1 .. t+12)
    r = df["USREC"].to_numpy()
    n = len(r)
    lab = np.zeros(n)
    for i in range(n):
        if i + 1 <= n - 1 and not np.isnan(r[i + 1:min(i + 12, n - 1) + 1]).any():
            lab[i] = float(np.nanmax(r[i + 1:min(i + 12, n - 1) + 1]) > 0.5)
        else:
            lab[i] = np.nan
    df["rec12"] = lab
    d = df.reset_index().rename(columns={"index": "m"})
    d["m_str"] = d["m"].astype(str)
    d = d[(d["m_str"] >= START) & (d["m_str"] <= END)]
    d = d.dropna(subset=["S", "rec12"]).copy()
    d["rec12"] = d["rec12"] > 0.5
    return d.reset_index(drop=True)


def f_stat(d):
    lab = d["rec12"].astype(bool)
    a = d.loc[lab, "S"]
    b = d.loc[~lab, "S"]
    return float(a.mean() - b.mean()), len(a), len(b)


def boot(d, n, nb, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(nb):
        st = rng.integers(0, n, int(np.ceil(n / block)))
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out.append(f_stat(d.iloc[ii])[0])
    return np.array(out)


def main(mode="main"):
    d = load()
    n = len(d)
    if mode == "power":
        v = boot(d, n, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        print(json.dumps({"experiment": "e612_cb3_recession_composite", "rows": n,
                          "dates": [str(d.m_str.iloc[0]), str(d.m_str.iloc[-1])],
                          "rec_months": int(d["rec12"].sum()), "share": round(float(d["rec12"].mean()), 3),
                          "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
                          "delta": DELTA, "feasible": bool(K_MDE * se <= DELTA)}, indent=1))
        return
    if mode == "selftest":
        # (a) 장난감 f
        td = pd.DataFrame({"S": [2.0] * 3 + [0.0] * 7, "rec12": [True] * 3 + [False] * 7})
        f_toy = f_stat(td)[0]
        # (b) 직접 재계산 일치
        f0 = f_stat(d)[0]
        fd = float(d.loc[d["rec12"], "S"].mean() - d.loc[~d["rec12"], "S"].mean())
        # (c) z 평균 확인 (확장창, 첫 표본 근처)
        print(json.dumps({"toy_f": f_toy, "rows": n, "first": str(d.m_str.iloc[0]), "last": str(d.m_str.iloc[-1]),
                          "rec": int(d["rec12"].sum()), "f": round(f0, 6), "f_direct": round(fd, 6),
                          "code_match": abs(f0 - fd) < 1e-12,
                          "S_mean": round(float(d.S.mean()), 4), "S_sd": round(float(d.S.std(ddof=1)), 4),
                          "seed": SEED_B, "block": BLOCK}, indent=1))
        return
    f, n1, n0 = f_stat(d)
    v = boot(d, n, B, SEED_B)
    se = float(v.std(ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    h = (d["m_str"] < HALF).to_numpy()
    h1 = f_stat(d[h])[0]; h2 = f_stat(d[~h])[0]
    res = {"experiment": "e612_cb3_recession_composite", "rows": n, "f": round(f, 4),
           "se": round(se, 4), "mde": round(K_MDE * se, 4), "delta": DELTA, "p": p,
           "ci": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)],
           "half1": round(h1, 4), "half2": round(h2, 4), "n_rec": n1, "n_other": n0,
           "mean_rec": round(float(d.loc[d["rec12"], "S"].mean()), 4),
           "mean_other": round(float(d.loc[~d["rec12"], "S"].mean()), 4),
           "dates": [str(d.m_str.iloc[0]), str(d.m_str.iloc[-1])]}
    res["verdict"] = ("규칙 1 — 침체 앞 12개월 종합 점수 높다" if f >= DELTA and p < .05 and h1 > 0 and h2 > 0
                      else "규칙 2 — 차이 없음" if abs(f) < DELTA and K_MDE * se <= DELTA
                      else "규칙 3 — 반대" if f <= -DELTA and p < .05 and h1 < 0 and h2 < 0
                      else "규칙 4 — 그 밖")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "sens":
        out = {"block24": float(boot(d, n, 1200, SEED_B, 24).std(ddof=1)),
               "block63": float(boot(d, n, 1200, SEED_B, 63).std(ddof=1)),
               "seed2_se": float(boot(d, n, 1200, SEED_B + 1).std(ddof=1)),
               "seed2_p": float((np.sum(np.abs(boot(d, n, 1200, SEED_B + 1) - f) >= abs(f)) + 1) / 1201)}
        # 변형: 기간스프레드 단독·실업률 단독·청구 단독 z 평균차
        variants = {}
        for col in ["z_spread", "z_du", "z_claims"]:
            variants[col] = round(float(d.loc[d["rec12"], col].mean() - d.loc[~d["rec12"], col].mean()), 4)
        out["single_z"] = variants
        (D / "sens_out.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
