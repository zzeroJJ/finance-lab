"""e382 — 200일선 위아래 조건부 계절성. 사전등록 prereg.md §e382_conditional_trend."""
import sys, json, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E364 = D.parent / "e364_seasonal_portfolio"
BLOCK, B, SEED = 63, 10_000, 382001
MDEK = 2.49


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def boot_p(v, seed, block=BLOCK, b=B, chunk=400):
    rng = np.random.default_rng(seed)
    n = len(v)
    block = max(5, min(block, n // 10))
    nb = int(np.ceil(n / block))
    hit, left = 0, b
    span = np.arange(block)
    while left > 0:
        c = min(chunk, left)
        st = rng.integers(0, n, size=(c, nb))
        idx = ((st[:, :, None] + span[None, None, :]) % n).reshape(c, -1)[:, :n]
        hit += int(np.sum(v[idx].mean(1) <= 0))
        left -= c
    return float((1 + hit) / (b + 1))


def holm(ps):
    m = len(ps)
    order = np.argsort(ps)
    adj = np.empty(m)
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, (m - rank) * ps[i])
        adj[i] = min(1.0, run)
    return adj


def main():
    E = imp("e364d", E364 / "driver.py")
    dates, r, m, sha = E.build()
    U = E.union(m)
    # 종가 계열을 따로 읽지 않고 로그수익 누적에서 복원한다
    close = np.concatenate([[1.0], np.exp(np.cumsum(r / 1e4))])
    # close[t] 는 t일 종가. r[t] = log(close[t]/close[t-1])
    ma200 = np.full(len(close), np.nan)
    ma200[199:] = np.convolve(close, np.ones(200) / 200.0, mode="valid")
    up = np.zeros(len(r), bool)
    valid = np.zeros(len(r), bool)
    for t in range(200, len(r)):
        valid[t] = True
        up[t] = close[t - 1] > ma200[t - 1]

    MU = U & valid
    rows = []
    for label, sel in (("상승", MU & up), ("하락", MU & ~up)):
        v = r[sel]
        f = float(v.mean())
        sd = float(v.std(ddof=1))
        rows.append(dict(regime=label, n=len(v), f=f, sd=sd, t=f / (sd / np.sqrt(len(v))),
                         mde=MDEK * sd / np.sqrt(len(v)), p=boot_p(v, SEED + len(rows))))
    adj = holm([z["p"] for z in rows])
    for z, a in zip(rows, adj):
        z["holm"] = float(a)

    chk = {}
    # 미래정보 검출: 라벨을 하루 앞당기면 달라져야 한다
    up2 = np.zeros(len(r), bool)
    up2[1:] = up[:-1]
    chk["lag_shift"] = {"ok": int((up & valid & ~up2).sum()) > 0, "diff": int((up & valid & ~up2).sum())}
    chk["coverage"] = {"ok": int(valid.sum()) == len(r) - 200, "valid": int(valid.sum())}
    chk["sum_regimes"] = {"ok": int((MU & up).sum() + (MU & ~up).sum()) == int(MU.sum())}

    below = [z for z in rows if z["regime"] == "하락"][0]
    above = [z for z in rows if z["regime"] == "상승"][0]
    if below["f"] < 0 and below["holm"] < 0.05:
        judge = "하락장 역효과"
    elif above["f"] > 0 and below["f"] > 0:
        judge = "추세 무관"
    else:
        judge = "미확정"
    chk["all_ok"] = bool(all(z.get("ok", True) for z in chk.values() if isinstance(z, dict)))

    out = dict(prereg="6605cfe", n_days=int(len(r)), rows=rows, selftest=chk, judge=judge)
    for z in rows:
        print("%s n %d  f %.2f  t %.2f  p %.4f  Holm %.4f  MDE %.2f" % (
            z["regime"], z["n"], z["f"], z["t"], z["p"], z["holm"], z["mde"]))
    print("U 전체 f %.2f" % r[U & valid].mean())
    print("자기검정:", chk)
    print("판정:", judge)
    if "--selftest" not in sys.argv:
        (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1,
                                                  default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
